import unittest
from PIL import Image, ImageChops, ImageStat
from common import ROOT, ROLES, SIZES, png


class AnimationTests(unittest.TestCase):
    def test_three_required_animations_and_static_fallbacks(self):
        self.assertEqual({r["id"] for r in ROLES if r.get("animation")}, {"busy", "background", "progress"})
        for role in ROLES:
            if role.get("animation"):
                self.assertEqual(role["animation"]["frames"], 20)
                self.assertEqual(role["animation"]["delay_ms"], 50)
                for size in SIZES:
                    folder = ROOT / "build/png" / role["id"] / str(size)
                    self.assertEqual(len(list(folder.glob("*.png"))), 20)

    def test_seam_and_no_identical_consecutive_frames(self):
        from render import render
        for role in ROLES:
            if not role.get("animation"):
                continue
            frames = [png(role, 64, i) for i in range(20)]
            differences = [sum(ImageStat.Stat(ImageChops.difference(frames[i], frames[(i + 1) % 20])).mean) for i in range(20)]
            self.assertGreater(min(differences), 0)
            self.assertLessEqual(differences[-1], max(differences[:-1]) * 1.25)
            self.assertGreaterEqual(differences[-1], min(differences[:-1]) * .75)
            repeat = render(role, 64, 20)
            self.assertLess(sum(ImageStat.Stat(ImageChops.difference(frames[0], repeat)).mean), .01)

    def test_background_pointer_pixels_stationary(self):
        role = next(r for r in ROLES if r["id"] == "background")
        region = (0, 0, 128, 60)
        initial = png(role, 128).crop(region).tobytes()
        for frame in range(20):
            self.assertEqual(png(role, 128, frame).crop(region).tobytes(), initial)

    def test_apng_frame_count_duration_loop_and_nonempty_frames(self):
        for role in ROLES:
            if not role.get("animation"):
                continue
            with Image.open(ROOT / "previews/animated" / f'{role["id"]}.png') as image:
                self.assertEqual(image.n_frames, 20)
                self.assertEqual(image.info["loop"], 0)
                for frame in range(image.n_frames):
                    image.seek(frame)
                    self.assertEqual(image.info["duration"], 50.0)
                    self.assertIsNotNone(image.convert("RGBA").getchannel("A").getbbox())
