# Validated build environment

2026-11-21 build host: Fedora Linux 45, KDE Plasma, Wayland `wayland-1`,
Xwayland display `:0`, x86-64; kernel 7.3.4-300.fc45, glibc 2.44.

Installed RPMs inspected with `rpm -q`:

| Package | Version |
|---|---|
| Python | 3.15.2-1.fc45 |
| Pillow | 12.3.0-7.fc45 |
| PyGObject | 3.58.1-6.fc45 |
| Pycairo | 1.28.0-8.fc45 |
| librsvg2 | 2.63.2-2.fc45 |
| GTK4 | 4.24.1-1.fc45 |
| libXcursor | 1.2.3-5.fc45 |
| Inter fonts | 4.1-4.fc45 |

No package install, sudo, downloaded executable, cursor manager, runtime helper
or theme activation was performed. The exported data needs no Python at runtime.

Reproduce byte-identical pixels using the same renderer/Pillow/font versions;
updated renderers can legitimately change antialiasing. The current APIs emit
deprecation warnings for Pillow getdata and librsvg get_pixbuf; they work in
this validated stack. Revalidate a future stack, especially Pillow 14, before
claiming byte-identical output. This is not a promise of all future library
versions or a Windows/macOS build-host port.
