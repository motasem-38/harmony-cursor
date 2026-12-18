import ctypes
from ctypes.util import find_library
import os
import struct
import unittest
from unittest.mock import patch
from PIL import Image
from common import LINUX, ROLES, SIZES, expected_hotspot, parse_xcursor, png


class NativeImage(ctypes.Structure):
    _fields_ = [(name, ctypes.c_uint) for name in ("version", "size", "width", "height", "xhot", "yhot", "delay")] + [("pixels", ctypes.POINTER(ctypes.c_uint32))]


class NativeImages(ctypes.Structure):
    _fields_ = [("nimage", ctypes.c_int), ("images", ctypes.POINTER(ctypes.POINTER(NativeImage))), ("name", ctypes.c_char_p)]


class LinuxTests(unittest.TestCase):
    def test_headers_sizes_frames_hotspots_delays(self):
        for role in ROLES:
            items = parse_xcursor((LINUX / "cursors" / f'harmony-{role["id"]}').read_bytes())
            count = role.get("animation", {}).get("frames", 1)
            self.assertEqual(len(items), len(SIZES) * count)
            for index, item in enumerate(items):
                self.assertEqual(item["size"], SIZES[index // count])
                self.assertEqual(item["image"].size, (item["size"], item["size"]))
                self.assertEqual(item["hotspot"], expected_hotspot(role, item["size"]))
                self.assertEqual(item["delay"], 50 if count > 1 else 0)

    def test_every_pixel_premultiplication(self):
        for role in ROLES:
            items = parse_xcursor((LINUX / "cursors" / f'harmony-{role["id"]}').read_bytes())
            count = role.get("animation", {}).get("frames", 1)
            for index, item in enumerate(items):
                original = png(role, item["size"], index % count)
                expected = bytearray()
                for r, g, b, a in original.getdata():
                    expected.extend(((b * a + 127) // 255, (g * a + 127) // 255, (r * a + 127) // 255, a))
                self.assertEqual(item["pixels"], bytes(expected))

    def test_known_half_alpha_pixel_fixture(self):
        from build import xcursor
        image = Image.new("RGBA", (2, 2), (200, 50, 100, 128))
        with patch("build.image_for", return_value=image):
            data = xcursor({"id": "test", "hotspot": [0, 0]}, [2])
        self.assertEqual(struct.unpack_from("<I", data, 64)[0], 0x80641932)

    def test_aliases_unique_safe_and_semantic(self):
        aliases = [name for role in ROLES for name in role["linux"]]
        self.assertEqual(len(aliases), len(set(aliases)))
        for role in ROLES:
            target = LINUX / "cursors" / f'harmony-{role["id"]}'
            for alias in role["linux"]:
                link = LINUX / "cursors" / alias
                if alias == target.name:
                    self.assertTrue(link.is_file() and not link.is_symlink())
                    continue
                self.assertTrue(link.is_symlink())
                self.assertEqual(os.readlink(link), target.name)
                self.assertEqual(link.resolve(), target.resolve())
        self.assertEqual(os.readlink(LINUX / "cursors/pointer"), "harmony-link")
        self.assertEqual(os.readlink(LINUX / "cursors/default"), "harmony-pointer")
        self.assertEqual(os.readlink(LINUX / "cursors/dnd-move"), "harmony-move")

    def test_index_theme(self):
        text = (LINUX / "index.theme").read_text()
        self.assertTrue(text.startswith("[Icon Theme]"))
        self.assertIn("Name=Harmony Cursor", text)
        self.assertIn("Inherits=", text)

    @unittest.skipUnless(find_library("Xcursor"), "native libXcursor unavailable")
    def test_native_libxcursor_all_26_files(self):
        library = ctypes.CDLL(find_library("Xcursor"))
        library.XcursorFilenameLoadAllImages.argtypes = [ctypes.c_char_p]
        library.XcursorFilenameLoadAllImages.restype = ctypes.POINTER(NativeImages)
        library.XcursorImagesDestroy.argtypes = [ctypes.POINTER(NativeImages)]
        for role in ROLES:
            native = library.XcursorFilenameLoadAllImages(os.fsencode(LINUX / "cursors" / f'harmony-{role["id"]}'))
            self.assertTrue(native, role["id"])
            try:
                count = role.get("animation", {}).get("frames", 1)
                self.assertEqual(native.contents.nimage, len(SIZES) * count)
                for index in range(native.contents.nimage):
                    image = native.contents.images[index].contents
                    size = SIZES[index // count]
                    self.assertEqual((image.size, image.width, image.height), (size, size, size))
                    self.assertEqual((image.xhot, image.yhot), expected_hotspot(role, size))
                    self.assertEqual(image.delay, 50 if count > 1 else 0)
            finally:
                library.XcursorImagesDestroy(native)
