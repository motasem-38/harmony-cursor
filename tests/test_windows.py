import re
import struct
import unittest
from PIL import Image
from common import MANIFEST, ROLES, SIZES, WIN, expected_hotspot, parse_ani, parse_cur, png


class WindowsTests(unittest.TestCase):
    def test_all_cur_headers_offsets_pixels_and_sizes(self):
        for role in ROLES:
            images = parse_cur((WIN / f'{role["id"]}.cur').read_bytes())
            self.assertEqual([i["size"] for i in images], SIZES)
            for item in images:
                with self.subTest(role=role["id"], size=item["size"]):
                    self.assertEqual(item["hotspot"], expected_hotspot(role, item["size"]))
                    self.assertEqual(item["image"].tobytes(), png(role, item["size"]).tobytes())

    def test_and_masks_bottom_up_and_padding(self):
        for role in ROLES:
            for item in parse_cur((WIN / f'{role["id"]}.cur').read_bytes()):
                size, mask, stride = item["size"], item["mask"], item["mask_stride"]
                alpha = item["image"].getchannel("A")
                for y in range(size):
                    for x in range(size):
                        bit = mask[(size - 1 - y) * stride + x // 8] >> (7 - x % 8) & 1
                        self.assertEqual(bit, int(alpha.getpixel((x, y)) == 0))

    def test_known_dib_orientation_color_and_mask_fixture(self):
        from build import dib
        image = Image.new("RGBA", (2, 2))
        image.putdata([(200, 50, 100, 128), (1, 2, 3, 255), (0, 0, 0, 0), (255, 0, 0, 255)])
        data = dib(image)
        self.assertEqual(data[40:48], bytes([0, 0, 0, 0, 0, 0, 255, 255]))
        self.assertEqual(data[48:52], bytes([100, 50, 200, 128]))
        self.assertEqual(data[56:], bytes([128, 0, 0, 0, 0, 0, 0, 0]))

    def test_ani_structure_all_frames_and_resolutions(self):
        for role in ROLES:
            if not role.get("animation"):
                continue
            animation = parse_ani((WIN / f'{role["id"]}.ani').read_bytes())
            self.assertEqual(animation["header"][1:3], (20, 20))
            self.assertEqual(animation["rates"], (3,) * 20)
            self.assertEqual(animation["sequence"], tuple(range(20)))
            for frame, images in enumerate(animation["frames"]):
                self.assertEqual([i["size"] for i in images], SIZES)
                for item in images:
                    self.assertEqual(item["hotspot"], expected_hotspot(role, item["size"]))
                    self.assertEqual(item["image"].tobytes(), png(role, item["size"], frame).tobytes())

    def test_inf_all_paths_and_positional_scheme(self):
        inf = (WIN / "install.inf").read_text(encoding="utf-16")
        self.assertIn('CursorFiles=16412,"Harmony-Cursor-Dark"', inf)
        self.assertNotIn("HKLM", inf)
        self.assertNotIn("RunPreSetupCommands", inf)
        self.assertNotIn("0x00010000", inf)
        files = re.findall(r"^([a-z-]+\.(?:cur|ani)),,,0x00000010$", inf, re.M)
        self.assertEqual(len(files), 29)
        self.assertTrue(all((WIN / name).is_file() for name in files))
        mapping = {r["windows"]: r for r in ROLES if r.get("windows")}
        expected = [mapping[key]["id"] + (".ani" if mapping[key].get("animation") else ".cur")
                    for key in MANIFEST["windows_scheme_order"]]
        registry_line = next(line for line in inf.splitlines() if line.startswith("HKCU,"))
        found = re.findall(r"Harmony-Cursor-Dark\\([a-z-]+\.(?:cur|ani))", registry_line)
        self.assertEqual(found, expected)
        self.assertEqual(len(expected), 17)

    def test_user_installer_does_not_activate_or_overwrite(self):
        script = (WIN / "Register-Scheme.ps1").read_text(encoding="utf-8-sig")
        self.assertIn("$env:LOCALAPPDATA", script)
        self.assertIn("Destination exists; nothing changed", script)
        self.assertIn("Scheme exists; nothing changed", script)
        self.assertNotIn("SPI_SETCURSORS", script)
        self.assertNotIn("HKEY_LOCAL_MACHINE", script)
        self.assertNotIn("New-Item -Path $registry -Force", script)
        self.assertIn("if (!(Test-Path -LiteralPath $registry))", script)
        self.assertIn("catch {", script)
        self.assertIn("if ($createdDestination)", script)
        self.assertIn("Remove-Item -LiteralPath (Join-Path $destination $file)", script)
        self.assertIn("foreach ($file in $copiedFiles)", script)
        self.assertIn("[System.IO.File]::Copy", script)
        self.assertIn("$destination $file), $false)", script)
        self.assertIn("[System.IO.Directory]::Delete($destination, $false)", script)
        self.assertNotIn("-Recurse", script)
        self.assertNotIn("Remove-ItemProperty", script)
        self.assertNotIn("Set-ExecutionPolicy", script)
