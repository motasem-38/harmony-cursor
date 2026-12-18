import json
import math
import re
import unittest
import xml.etree.ElementTree as ET
from PIL import Image
from common import ROOT, MANIFEST, ROLES, SIZES, png


class VisualIntegrityTests(unittest.TestCase):
    def test_complete_reference_and_supplemental_masters(self):
        self.assertEqual(sum(r["reference"] for r in ROLES), 18)
        self.assertEqual(len(ROLES), 26)
        self.assertEqual(len(set(r["id"] for r in ROLES)), 26)
        self.assertEqual({p.stem for p in (ROOT / "source/svg").glob("*.svg")}, {r["id"] for r in ROLES})

    def test_svg_palette_bounds_and_no_external_resources(self):
        palette = set(MANIFEST["palette"].values()) | {"none"}
        for role in ROLES:
            tree = ET.parse(ROOT / "source/svg" / f'{role["id"]}.svg').getroot()
            self.assertEqual(tree.get("viewBox"), "0 0 100 100")
            self.assertEqual(tree.get("width"), "100")
            for node in tree.iter():
                self.assertNotIn(node.tag.rsplit("}", 1)[-1], ("image", "script", "foreignObject"))
                for key in ("fill", "stroke"):
                    if node.get(key):
                        self.assertIn(node.get(key), palette)

    def test_every_render_is_rgba_nonempty_and_transparent(self):
        for role in ROLES:
            for size in SIZES:
                count = role.get("animation", {}).get("frames", 1)
                for frame in range(count):
                    image = png(role, size, frame)
                    self.assertEqual(image.size, (size, size))
                    self.assertEqual(image.mode, "RGBA")
                    self.assertEqual(image.getchannel("A").getextrema(), (0, 255))
                    self.assertIsNotNone(image.getchannel("A").getbbox())
                    if size >= 64:
                        bounds = image.getchannel("A").point(lambda alpha: 255 if alpha > 8 else 0).getbbox()
                        self.assertTrue(bounds[0] > 0 and bounds[1] > 0 and bounds[2] < size and bounds[3] < size,
                                        (role["id"], size, frame, bounds))

    def test_no_rgb_in_fully_transparent_pixels(self):
        for role in ROLES:
            image = png(role, 32)
            self.assertTrue(all(a or (r == g == b == 0) for r, g, b, a in image.getdata()))

    def test_optical_minimum_hand_outline(self):
        from render import svg_bytes
        optical = json.loads((ROOT / "source/optical.json").read_text())["minimum_outline_pixels"]
        def walk(node, scale):
            factor = math.prod(
                float(re.split(r"[\s,]+", m.group(1).strip())[0])
                for m in re.finditer(r"scale\(([^)]+)\)", node.get("transform", ""))
            )
            current = scale * factor
            if node.get("stroke") == MANIFEST["palette"]["outline"] and node.get("stroke-width"):
                yield float(node.get("stroke-width")) * current
            for child in node:
                yield from walk(child, current)
        for role in ROLES:
            if role["id"] not in ("grab", "grabbing", "link"):
                continue
            for size_str, minimum in optical.items():
                size = int(size_str)
                widths = list(walk(ET.fromstring(svg_bytes(role, size)), 1.0))
                self.assertTrue(widths, (role["id"], size))
                for effective_units in widths:
                    self.assertGreaterEqual(effective_units * size / 100, minimum - 1e-6, (role["id"], size))

    def test_previews_exist(self):
        self.assertTrue((ROOT / "previews/overview/Harmony-Cursor-Preview.png").is_file())
        for role in ROLES:
            self.assertTrue((ROOT / "previews/individual" / role["id"] / "hotspot.png").is_file())
        self.assertGreaterEqual(len(list((ROOT / "previews/actual-size").glob("*.png"))), 8)

    def test_color_and_contour_metric_self_checks(self):
        from previews import lab, contour_distance
        self.assertEqual(lab((0, 0, 0)), (0, 0, 0))
        white = lab((255, 255, 255))
        self.assertAlmostEqual(white[0], 100, places=3)
        self.assertAlmostEqual(white[1], 0, places=3)
        a, b = Image.new("L", (8, 8)), Image.new("L", (8, 8))
        a.putpixel((1, 1), 255)
        b.putpixel((4, 1), 255)
        self.assertEqual(contour_distance(a, a), 0)
        self.assertEqual(contour_distance(a, b), 3)

    def test_help_small_size_contrast_keyline(self):
        from render import svg_bytes
        role = next(r for r in ROLES if r["id"] == "help")
        tree = ET.fromstring(svg_bytes(role, 16))
        hook = next(n for n in tree.iter() if n.get("data-keyline") == "hook")
        dot = next(n for n in tree.iter() if n.get("data-keyline") == "dot")
        self.assertGreaterEqual((float(hook.get("stroke-width")) - 5.5) / 2 * .16, .5)
        self.assertGreaterEqual((float(dot.get("r")) - 3.2) * .16, .5)
