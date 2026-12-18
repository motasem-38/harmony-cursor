"""Build Windows CUR/ANI, Linux Xcursor and Mousecape assets. No installation."""
import io
import json
import plistlib
import shutil
import struct
from pathlib import Path

from PIL import Image
from render import ROOT, hotspot, image_for, load_manifest, render_all


def dib(image):
    width, height = image.size
    pixels = image.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes("raw", "BGRA")
    stride = ((width + 31) // 32) * 4
    mask = bytearray(stride * height)
    alpha = image.getchannel("A")
    for y in range(height):
        for x in range(width):
            if alpha.getpixel((x, height - y - 1)) == 0:
                mask[y * stride + x // 8] |= 1 << (7 - x % 8)
    return struct.pack("<IiiHHIIiiII", 40, width, height * 2, 1, 32, 0,
                       len(pixels), 0, 0, 0, 0) + pixels + mask


def cur(role, sizes, frame=0):
    images = [dib(image_for(role, size, frame)) for size in sizes]
    output = bytearray(struct.pack("<HHH", 0, 2, len(images)))
    offset = 6 + 16 * len(images)
    for size, data in zip(sizes, images):
        x, y = hotspot(role, size)
        output += struct.pack("<BBBBHHII", size % 256, size % 256, 0, 0, x, y, len(data), offset)
        offset += len(data)
    return bytes(output) + b"".join(images)


def riff_chunk(name, data):
    return name + struct.pack("<I", len(data)) + data + b"\0" * (len(data) % 2)


def ani(role, sizes):
    animation = role["animation"]
    count = animation["frames"]
    jiffies = round(animation["delay_ms"] * 60 / 1000)
    header = struct.pack("<9I", 36, count, count, 0, 0, 32, 1, jiffies, 3)
    frames = b"fram" + b"".join(riff_chunk(b"icon", cur(role, sizes, frame)) for frame in range(count))
    body = b"ACON" + riff_chunk(b"anih", header)
    body += riff_chunk(b"rate", struct.pack(f"<{count}I", *([jiffies] * count)))
    body += riff_chunk(b"seq ", struct.pack(f"<{count}I", *range(count)))
    body += riff_chunk(b"LIST", frames)
    return b"RIFF" + struct.pack("<I", len(body)) + body


def xcursor(role, sizes):
    animation = role.get("animation", {})
    count = animation.get("frames", 1)
    frames = [(size, frame) for size in sizes for frame in range(count)]
    header_size = 16 + 12 * len(frames)
    toc, chunks = [], []
    offset = header_size
    for size, frame in frames:
        image = image_for(role, size, frame)
        x, y = hotspot(role, size)
        # Xcursor stores premultiplied ARGB, encoded as little-endian 32-bit values.
        pixels = bytearray()
        for r, g, b, a in image.getdata():
            pixels += struct.pack("<I", (a << 24) | (((r * a + 127) // 255) << 16)
                                  | (((g * a + 127) // 255) << 8) | ((b * a + 127) // 255))
        chunk = struct.pack("<9I", 36, 0xfffd0002, size, 1, size, size, x, y,
                            animation.get("delay_ms", 0)) + pixels
        toc.append(struct.pack("<3I", 0xfffd0002, size, offset))
        chunks.append(chunk)
        offset += len(chunk)
    return struct.pack("<4I", 0x72756358, 16, 0x10000, len(frames)) + b"".join(toc) + b"".join(chunks)


def cape_cursor(role, animated):
    frames = role.get("animation", {}).get("frames", 1) if animated else 1
    representations = []
    for size in load_manifest()["macos_sizes"]:
        image = Image.new("RGBA", (size, size * frames))
        for frame in range(frames):
            image.paste(image_for(role, size, frame), (0, size * frame))
        stream = io.BytesIO()
        image.save(stream, format="PNG", compress_level=9)
        representations.append(stream.getvalue())
    # Cape hotspots are fractional logical points, shared by all Retina representations.
    x, y = (value * 32 / 100 for value in role["hotspot"])
    return {"FrameCount": frames, "FrameDuration": role["animation"]["delay_ms"] / 1000 if animated and role.get("animation") else 1.0,
            "HotSpotX": x, "HotSpotY": y, "PointsWide": 32.0, "PointsHigh": 32.0,
            "Representations": representations}


def build_platforms():
    manifest = load_manifest()
    sizes = manifest["sizes"]
    windows = ROOT / "dist/windows/Harmony-Cursor-Windows"
    linux = ROOT / "dist/linux/Harmony-Cursor-Dark"
    mac = ROOT / "dist/macos/Harmony-Cursor-macOS"
    for folder in (windows, linux / "cursors", mac):
        folder.mkdir(parents=True, exist_ok=True)
    for role in manifest["cursors"]:
        png = mac / "png" / role["id"]
        png.mkdir(parents=True, exist_ok=True)
        for size in manifest["macos_sizes"]:
            shutil.copyfile(ROOT / "build/png" / role["id"] / str(size) / "00.png", png / f"{size}.png")
        (windows / f'{role["id"]}.cur').write_bytes(cur(role, sizes))
        if role.get("animation"):
            (windows / f'{role["id"]}.ani').write_bytes(ani(role, sizes))
        canonical = f'harmony-{role["id"]}'
        path = linux / "cursors" / canonical
        path.write_bytes(xcursor(role, sizes))
        for alias in role["linux"]:
            if alias == canonical:
                continue
            link = linux / "cursors" / alias
            if link.is_symlink():
                link.unlink()
            elif link.exists():
                raise FileExistsError(f"Refusing to replace non-symlink {link}")
            link.symlink_to(canonical)
    (linux / "index.theme").write_text("[Icon Theme]\nName=Harmony Cursor — Dark\nComment=Reference-derived rounded dark cursors\nInherits=breeze_cursors,Adwaita\n")
    by_id = {role["id"]: role for role in manifest["cursors"]}
    for variant, animated in ((None, True), (None, False), ("background", True), ("progress", True), ("wait", False)):
        cursors = {}
        for role in manifest["cursors"]:
            for name in role.get("macos", []):
                if name in cursors:
                    raise ValueError(f"Duplicate macOS mapping {name}")
                artwork = by_id[variant] if variant and role["id"] == "busy" else role
                cursors[name] = cape_cursor(artwork, animated)
        suffix = {"background": "Background", "progress": "Progress", "wait": "Hourglass"}.get(variant, "" if animated else "Static")
        cape = {"Author": "Harmony Cursor contributors", "CapeName": "Harmony Cursor — Dark" + (f" ({suffix})" if suffix else ""),
                "CapeVersion": 1.0, "Cloud": False, "HiDPI": True, "MinimumVersion": 2.0, "Version": 2.0,
                "Identifier": "org.harmonycursor.dark" + (f".{suffix.lower()}" if suffix else ""), "Cursors": cursors}
        name = "Harmony-Cursor-Dark" + (f"-{suffix}" if suffix else "") + ".cape"
        (mac / name).write_bytes(plistlib.dumps(cape, fmt=plistlib.FMT_XML, sort_keys=True))
    for folder, doc in ((windows, "windows"), (linux, "linux"), (mac, "macos")):
        shutil.copyfile(ROOT / "docs" / f"installation-{doc}.md", folder / "INSTALL.md")
        shutil.copyfile(ROOT / "LICENSE", folder / "LICENSE")
        shutil.copyfile(ROOT / "THIRD_PARTY_NOTICES.md", folder / "THIRD_PARTY_NOTICES.md")
        shutil.copyfile(ROOT / "manifest.json", folder / "manifest.json")
    inf = (ROOT / "source/windows/install.inf").read_text(encoding="utf-8")
    (windows / "install.inf").write_bytes(b"\xff\xfe" + inf.replace("\n", "\r\n").encode("utf-16-le"))
    files = [f'{r["id"]}.cur' for r in manifest["cursors"]]
    files += [f'{r["id"]}.ani' for r in manifest["cursors"] if r.get("animation")]
    mapped = {r["windows"]: r for r in manifest["cursors"] if r.get("windows")}
    scheme = [r["id"] + (".ani" if r.get("animation") else ".cur")
              for r in (mapped[key] for key in manifest["windows_scheme_order"])]
    script = (ROOT / "source/windows/Register-Scheme.ps1.in").read_text()
    script = script.replace("@@FILES@@", "@(" + ",".join(f"'{name}'" for name in files) + ")")
    script = script.replace("@@ROLES@@", "@(" + ",".join(f"'{name}'" for name in scheme) + ")")
    (windows / "Register-Scheme.ps1").write_text(script, encoding="utf-8-sig")


if __name__ == "__main__":
    render_all()
    build_platforms()
    print("Built Windows, Linux and macOS assets; nothing installed.")
