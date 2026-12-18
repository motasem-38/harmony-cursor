"""Strict inspection parsers, independent of the producer's encoders."""
import json
import struct
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
MANIFEST = json.loads((ROOT / "manifest.json").read_text())
ROLES = MANIFEST["cursors"]
SIZES = MANIFEST["sizes"]
WIN = ROOT / "dist/windows/Harmony-Cursor-Windows"
LINUX = ROOT / "dist/linux/Harmony-Cursor-Dark"
MAC = ROOT / "dist/macos/Harmony-Cursor-macOS"


def expected_hotspot(role, size):
    return tuple(int(v * size / 100) for v in role["hotspot"])


def png(role, size, frame=0):
    with Image.open(ROOT / "build/png" / role["id"] / str(size) / f"{frame:02}.png") as image:
        return image.convert("RGBA")


def parse_cur(data):
    reserved, kind, count = struct.unpack_from("<HHH", data)
    assert reserved == 0 and kind == 2 and 0 < count <= 256
    directory_end = 6 + 16 * count
    assert directory_end <= len(data)
    images = []
    previous_end = directory_end
    for index in range(count):
        w, h, colors, reserved, x, y, length, offset = struct.unpack_from("<BBBBHHII", data, 6 + 16 * index)
        w, h = w or 256, h or 256
        assert colors == reserved == 0
        assert 0 <= x < w and 0 <= y < h
        assert offset == previous_end and offset + length <= len(data)
        header, dw, dh, planes, depth, compression, pixel_len = struct.unpack_from("<IiiHHII", data, offset)
        assert header == 40 and dw == w and dh == 2 * h and planes == 1 and depth == 32 and compression == 0
        assert pixel_len == w * h * 4
        mask_stride = ((w + 31) // 32) * 4
        assert length == 40 + pixel_len + mask_stride * h
        image = Image.frombytes("RGBA", (w, h), data[offset + 40:offset + 40 + pixel_len], "raw", "BGRA")
        image = image.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        mask = data[offset + 40 + pixel_len:offset + length]
        images.append({"size": w, "image": image, "hotspot": (x, y), "mask": mask, "mask_stride": mask_stride})
        previous_end = offset + length
    assert previous_end == len(data)
    return images


def chunks(data, start, end):
    output = []
    offset = start
    while offset < end:
        assert offset + 8 <= end
        tag, length = struct.unpack_from("<4sI", data, offset)
        first, last = offset + 8, offset + 8 + length
        assert last <= end
        output.append((tag, data[first:last]))
        if length % 2:
            assert last < end and data[last] == 0
        offset = last + length % 2
    assert offset == end
    return output


def parse_ani(data):
    assert data[:4] == b"RIFF" and data[8:12] == b"ACON"
    assert struct.unpack_from("<I", data, 4)[0] == len(data) - 8
    values = dict(chunks(data, 12, len(data)))
    header = struct.unpack("<9I", values[b"anih"])
    assert header[0] == 36 and header[8] == 3 and header[3:7] == (0, 0, 32, 1)
    sequence = struct.unpack(f"<{header[2]}I", values[b"seq "])
    rates = struct.unpack(f"<{header[2]}I", values[b"rate"])
    assert all(frame < header[1] for frame in sequence) and min(rates) > 0
    frames = values[b"LIST"]
    assert frames[:4] == b"fram"
    frame_chunks = chunks(frames, 4, len(frames))
    assert len(frame_chunks) == header[1] and all(tag == b"icon" for tag, _ in frame_chunks)
    return {"header": header, "sequence": sequence, "rates": rates,
            "frames": [parse_cur(value) for _, value in frame_chunks]}


def parse_xcursor(data):
    magic, header, version, count = struct.unpack_from("<4I", data)
    assert magic == 0x72756358 and header == 16 and version == 0x10000 and 0 < count <= 10000
    previous_end = 16 + 12 * count
    assert previous_end <= len(data)
    images = []
    for index in range(count):
        kind, nominal, offset = struct.unpack_from("<3I", data, 16 + 12 * index)
        assert kind == 0xfffd0002 and offset == previous_end
        length, kind2, nominal2, version, w, h, x, y, delay = struct.unpack_from("<9I", data, offset)
        assert (length, kind2, nominal2, version) == (36, kind, nominal, 1)
        assert 0 < w <= 0x7fff and 0 < h <= 0x7fff and x < w and y < h
        previous_end = offset + 36 + w * h * 4
        assert previous_end <= len(data)
        pixels = data[offset + 36:previous_end]
        image = Image.frombytes("RGBA", (w, h), pixels, "raw", "BGRA")
        images.append({"size": nominal, "image": image, "hotspot": (x, y), "delay": delay, "pixels": pixels})
    assert previous_end == len(data)
    return images
