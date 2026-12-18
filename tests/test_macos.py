import io
import plistlib
import unittest
from PIL import Image
from common import MAC, MANIFEST, ROLES, png


class MacFormatTests(unittest.TestCase):
    def test_required_root_schema(self):
        for path in MAC.glob("*.cape"):
            data = plistlib.loads(path.read_bytes())
            self.assertEqual(data["Version"], 2.0)
            self.assertEqual(data["MinimumVersion"], 2.0)
            self.assertTrue(data["Identifier"].startswith("org.harmonycursor.dark"))
            self.assertNotIn("CapeIdentifier", data)
            self.assertTrue(data["HiDPI"])
            self.assertFalse(data["Cloud"])
            self.assertTrue(data["Cursors"])
        self.assertEqual(len(list(MAC.glob("*.cape"))), 5)

    def test_role_identifiers_and_no_duplicate_mapping(self):
        expected = {name for role in ROLES for name in role["macos"]}
        self.assertEqual(len(expected), sum(len(r["macos"]) for r in ROLES))
        for path in MAC.glob("*.cape"):
            data = plistlib.loads(path.read_bytes())
            self.assertEqual(set(data["Cursors"]), expected)
            self.assertIn("com.apple.coregraphics.Arrow", expected)
            self.assertIn("com.apple.cursor.13", expected)
            self.assertIn("com.apple.coregraphics.IBeamXOR", expected)

    def test_representations_frame_strips_pixels_and_logical_hotspots(self):
        for path in MAC.glob("*.cape"):
            data = plistlib.loads(path.read_bytes())
            animated = "Static" not in path.name and "Hourglass" not in path.name
            variant = next((role for suffix, role in (("Background", "background"), ("Progress", "progress"), ("Hourglass", "wait")) if suffix in path.name), None)
            for role in ROLES:
                for name in role["macos"]:
                    cursor = data["Cursors"][name]
                    artwork = next(r for r in ROLES if r["id"] == variant) if variant and role["id"] == "busy" else role
                    count = artwork.get("animation", {}).get("frames", 1) if animated else 1
                    self.assertEqual(cursor["FrameCount"], count)
                    self.assertEqual(cursor["FrameDuration"], .05 if count > 1 else 1.0)
                    self.assertEqual((cursor["PointsWide"], cursor["PointsHigh"]), (32.0, 32.0))
                    self.assertEqual(cursor["HotSpotX"], artwork["hotspot"][0] * 32 / 100)
                    self.assertEqual(cursor["HotSpotY"], artwork["hotspot"][1] * 32 / 100)
                    self.assertEqual(len(cursor["Representations"]), len(MANIFEST["macos_sizes"]))
                    for size, raw in zip(MANIFEST["macos_sizes"], cursor["Representations"]):
                        self.assertIsInstance(raw, bytes)
                        with Image.open(io.BytesIO(raw)) as image:
                            self.assertEqual(image.format, "PNG")
                            self.assertEqual(image.size, (size, size * count))
                            image = image.convert("RGBA")
                            for frame in range(count):
                                crop = image.crop((0, size * frame, size, size * (frame + 1)))
                                self.assertEqual(crop.tobytes(), png(artwork, size, frame).tobytes())

    def test_all_reference_states_have_loose_retina_assets(self):
        for role in ROLES:
            for size in MANIFEST["macos_sizes"]:
                path = MAC / "png" / role["id"] / f'{size}.png'
                with Image.open(path) as image:
                    self.assertEqual(image.size, (size, size))
                    self.assertEqual(image.convert("RGBA").tobytes(), png(role, size).tobytes())
                    self.assertEqual(image.convert("RGBA").getchannel("A").getextrema(), (0, 255))
