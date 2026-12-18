"""Opt-in, process-local Linux native smoke tests. Never changes a theme."""
import argparse
import ctypes
from ctypes.util import find_library
import json
import os
import subprocess
from pathlib import Path

from render import ROOT, hotspot, load_manifest


def settings():
    result = {}
    for key, command in {
        "kde_theme": ["kreadconfig6", "--file", "kcminputrc", "--group", "Mouse", "--key", "cursorTheme"],
        "kde_size": ["kreadconfig6", "--file", "kcminputrc", "--group", "Mouse", "--key", "cursorSize"],
        "gnome_theme": ["gsettings", "get", "org.gnome.desktop.interface", "cursor-theme"]
    }.items():
        try:
            output = subprocess.run(command, capture_output=True, text=True, check=True)
            result[key] = output.stdout.strip()
        except (OSError, subprocess.CalledProcessError):
            result[key] = "NOT AVAILABLE"
    return result


def x11_server():
    x11 = ctypes.CDLL(find_library("X11"))
    xc = ctypes.CDLL(find_library("Xcursor"))
    x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
    x11.XOpenDisplay.restype = ctypes.c_void_p
    x11.XCloseDisplay.argtypes = [ctypes.c_void_p]
    x11.XSync.argtypes = [ctypes.c_void_p, ctypes.c_int]
    x11.XFreeCursor.argtypes = [ctypes.c_void_p, ctypes.c_ulong]
    xc.XcursorFilenameLoadImages.argtypes = [ctypes.c_char_p, ctypes.c_int]
    xc.XcursorFilenameLoadImages.restype = ctypes.c_void_p
    xc.XcursorImagesLoadCursor.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    xc.XcursorImagesLoadCursor.restype = ctypes.c_ulong
    xc.XcursorImagesDestroy.argtypes = [ctypes.c_void_p]
    errors = []
    callback_type = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p)
    callback = callback_type(lambda display, event: errors.append("X11 protocol error") or 0)
    x11.XSetErrorHandler.argtypes = [callback_type]
    x11.XSetErrorHandler(callback)
    display = x11.XOpenDisplay(None)
    if not display:
        return {"status": "NOT TESTED", "reason": "No X11/Xwayland display connection"}
    count = 0
    try:
        manifest = load_manifest()
        for role in manifest["cursors"]:
            for size in manifest["sizes"]:
                filename = ROOT / "dist/linux/Harmony-Cursor-Dark/cursors" / f'harmony-{role["id"]}'
                images = xc.XcursorFilenameLoadImages(os.fsencode(filename), size)
                assert images, (role["id"], size)
                cursor = 0
                try:
                    cursor = xc.XcursorImagesLoadCursor(display, images)
                    assert cursor, (role["id"], size)
                    x11.XSync(display, 0)
                    assert not errors, (role["id"], size, errors)
                    count += 1
                finally:
                    if cursor:
                        x11.XFreeCursor(display, cursor)
                    xc.XcursorImagesDestroy(images)
        x11.XSync(display, 0)
        assert not errors, errors
        return {"status": "PASS", "cursor_objects_created_and_freed": count,
                "scope": "Real X11/Xwayland server accepted static/animated cursor objects; no global cursor or window was changed"}
    finally:
        x11.XCloseDisplay(display)


def gtk_window(backend):
    import gi
    gi.require_version("Gtk", "4.0")
    from gi.repository import Gtk, Gdk, GLib
    report = {"status": "NOT TESTED", "physical_hover_click_and_hotspot_accuracy": "NOT TESTED"}
    app = Gtk.Application(application_id=f"org.harmonycursor.QA.{backend}")
    keepalive = []

    def activate(application):
        window = Gtk.ApplicationWindow(application=application, title=f"Harmony Cursor QA — isolated {backend}")
        grid = Gtk.Grid(column_spacing=8, row_spacing=8, margin_top=12, margin_bottom=12, margin_start=12, margin_end=12)
        window.set_child(grid)
        manifest = load_manifest()
        for index, role in enumerate(manifest["cursors"]):
            button = Gtk.Button(label=role["label"])
            for size in (32, 48, 64):
                texture = Gdk.Texture.new_from_filename(str(ROOT / "build/png" / role["id"] / str(size) / "00.png"))
                x, y = hotspot(role, size)
                cursor = Gdk.Cursor.new_from_texture(texture, x, y, None)
                assert cursor is not None and cursor.get_hotspot_x() == x and cursor.get_hotspot_y() == y
                keepalive.extend((texture, cursor))
                if size == 32:
                    button.set_cursor(cursor)
                    assert button.get_cursor() == cursor
            grid.attach(button, index % 4, index // 4, 1, 1)
        window.present()

        def finish():
            display = Gdk.Display.get_default()
            assert display is not None
            report.update(status="PASS", display_type=type(display).__name__, display_name=display.get_name(),
                          texture_cursor_objects=78, assigned_widgets=26,
                          scope="GTK4 accepted texture cursors/hotspots and presented an isolated window; not whole-desktop theme activation or animation playback")
            window.close()
            application.quit()
            return False

        GLib.timeout_add(1500, finish)

    app.connect("activate", activate)
    app.run([])
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--backend", choices=("wayland", "x11"), required=True)
    args = parser.parse_args()
    os.environ["GDK_BACKEND"] = args.backend
    before = settings()
    report = {"backend": args.backend, "gtk": gtk_window(args.backend)}
    if args.backend == "x11":
        report["xcursor_server"] = x11_server()
    report["theme_settings_unchanged"] = before == settings()
    assert report["theme_settings_unchanged"], "Unexpected cursor setting change"
    report["physical_click_hotspots"] = "NOT TESTED; Wayland pointer automation is unavailable; no synthetic semantic click is counted as a physical pointer test"
    (ROOT / "build" / f"smoke-{args.backend}.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
