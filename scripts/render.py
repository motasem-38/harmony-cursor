"""Render each resolution from its SVG, using the installed librsvg renderer."""
import json
import math
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SVG = "{http://www.w3.org/2000/svg}"
ET.register_namespace("", "http://www.w3.org/2000/svg")


def load_manifest():
    return json.loads((ROOT / "manifest.json").read_text())


def hotspot(role, size):
    # SVG coordinates lie on pixel-cell boundaries; containing-cell centers are nearest.
    return tuple(min(size - 1, int(v * size / 100)) for v in role["hotspot"])


def svg_bytes(role, size, frame=0):
    tree = ET.fromstring((ROOT / "source/svg" / f'{role["id"]}.svg').read_bytes())
    tree.set("width", str(size))
    tree.set("height", str(size))
    animation = role.get("animation")
    if animation:
        x, y = animation["center"]
        node = next(n for n in tree.iter() if n.get("id") == "activity")
        node.set("transform", f'rotate({360 * frame / animation["frames"]} {x} {y})')
    optical = json.loads((ROOT / "source/optical.json").read_text())
    minimum = optical["minimum_outline_pixels"].get(str(size), 0)
    badge_minimum = optical["minimum_badge_keyline_pixels"].get(str(size), 0) * 100 / size
    palette = load_manifest()["palette"]
    for group in tree.iter():
        if group.get("data-keyline") == "hook":
            group.set("stroke-width", str(max(8.5, 5.5 + 2 * badge_minimum)))
        elif group.get("data-keyline") == "dot":
            group.set("r", str(max(4.7, 3.2 + badge_minimum)))
        if group.get("stroke") == palette["outline"] and group.get("stroke-width"):
            group.set("stroke-width", str(max(float(group.get("stroke-width")), minimum * 100 / size)))
        # Hand strokes live in a scaled local coordinate system; compound all scale() terms.
        if group.get("transform", "").endswith("scale(.42)"):
            factor = math.prod(
                float(re.split(r"[\s,]+", m.group(1).strip())[0])
                for m in re.finditer(r"scale\(([^)]+)\)", group.get("transform", ""))
            )
            for node in group.iter():
                if node.get("stroke") == palette["outline"] and node.get("stroke-width"):
                    node.set("stroke-width", str(max(float(node.get("stroke-width")), minimum * 100 / size / factor)))
    return ET.tostring(tree, encoding="utf-8")


def render(role, size, frame=0):
    import gi
    gi.require_version("Rsvg", "2.0")
    from gi.repository import Rsvg
    # Supersampling is per target vector render, never upscaling a small raster.
    # Apply optical correction at the target size before the supersampled render.
    data = ET.fromstring(svg_bytes(role, size, frame))
    data.set("width", str(size * 4))
    data.set("height", str(size * 4))
    handle = Rsvg.Handle.new_from_data(ET.tostring(data))
    pix = handle.get_pixbuf()
    if pix is None:
        raise ValueError(f'Failed to render {role["id"]} at {size}')
    mode = "RGBA" if pix.get_has_alpha() else "RGB"
    image = Image.frombytes(mode, (pix.get_width(), pix.get_height()), bytes(pix.get_pixels()),
                            "raw", mode, pix.get_rowstride()).convert("RGBA")
    image = image.resize((size, size), Image.Resampling.LANCZOS)
    image.paste((0, 0, 0, 0), mask=image.getchannel("A").point(lambda alpha: 255 if alpha == 0 else 0))
    return image


def render_all():
    manifest = load_manifest()
    for role in manifest["cursors"]:
        for size in sorted(set(manifest["sizes"] + manifest["macos_sizes"])):
            count = role.get("animation", {}).get("frames", 1)
            folder = ROOT / "build/png" / role["id"] / str(size)
            folder.mkdir(parents=True, exist_ok=True)
            for frame in range(count):
                render(role, size, frame).save(folder / f"{frame:02}.png", compress_level=9)
            if size <= 24:
                folder = ROOT / "build/optical-svg" / str(size)
                folder.mkdir(parents=True, exist_ok=True)
                (folder / f'{role["id"]}.svg').write_bytes(svg_bytes(role, size))


def image_for(role, size, frame=0):
    with Image.open(ROOT / "build/png" / role["id"] / str(size) / f"{frame:02}.png") as image:
        return image.convert("RGBA")


if __name__ == "__main__":
    render_all()
