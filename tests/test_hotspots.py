import json
import math
import unittest
import xml.etree.ElementTree as ET
from common import ROOT, ROLES, SIZES, WIN, LINUX, expected_hotspot, parse_ani, parse_cur, parse_xcursor, png


class HotspotTests(unittest.TestCase):
    def test_manifest_matches_svg_metadata(self):
        for role in ROLES:
            root = ET.parse(ROOT / "source/svg" / f'{role["id"]}.svg').getroot()
            metadata = json.loads(root.find("{http://www.w3.org/2000/svg}metadata").text)
            self.assertEqual(metadata["role"], role["id"])
            self.assertEqual(metadata["hotspot"], role["hotspot"])
            self.assertEqual(metadata["reference"], role["reference"])
            self.assertEqual(metadata.get("animation"), role.get("animation"))

    def test_all_scaled_hotspots_in_bounds_with_half_pixel_accuracy(self):
        for role in ROLES:
            for size in SIZES:
                for coordinate, raw in zip(expected_hotspot(role, size), role["hotspot"]):
                    self.assertTrue(math.isfinite(raw) and 0 <= coordinate < size)
                    self.assertLessEqual(abs(coordinate + .5 - raw * size / 100), .500001)

    def test_clicking_tip_hotspots_on_visible_ink(self):
        for role in ROLES:
            if role["id"] not in ("pointer", "help", "background", "link", "alternate", "handwriting", "location", "person", "context-menu", "copy", "alias"):
                continue
            for size in SIZES:
                x, y = expected_hotspot(role, size)
                self.assertGreaterEqual(png(role, size).getpixel((x, y))[3], 32, (role["id"], size, x, y))

    def test_native_animation_hotspots_never_drift(self):
        for role in ROLES:
            if not role.get("animation"):
                continue
            windows = parse_ani((WIN / f'{role["id"]}.ani').read_bytes())
            linux = parse_xcursor((LINUX / "cursors" / f'harmony-{role["id"]}').read_bytes())
            for frame in windows["frames"]:
                self.assertEqual([i["hotspot"] for i in frame], [expected_hotspot(role, size) for size in SIZES])
            for item in linux:
                self.assertEqual(item["hotspot"], expected_hotspot(role, item["size"]))
