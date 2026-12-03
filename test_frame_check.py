"""Offline tests for frame_check and the generator's framed-page fallback (T-khanh-e31).

  venv/bin/python -m unittest test_frame_check
"""
import json
import os
import random
import tempfile
import unittest
from unittest import mock

from PIL import Image, ImageDraw

import frame_check as fc

W, H = 360, 640


def scene(w=W, h=H, seed=1):
    """A busy, coloured picture with no light border."""
    rnd = random.Random(seed)
    im = Image.new("RGB", (w, h), (90, 120, 160))
    d = ImageDraw.Draw(im)
    for _ in range(300):
        x, y = rnd.randrange(w), rnd.randrange(h)
        d.rectangle((x, y, x + rnd.randrange(8, 40), y + rnd.randrange(8, 40)),
                    fill=(rnd.randrange(30, 200), rnd.randrange(30, 200), rnd.randrange(30, 200)))
    return im


def save(im, d, name):
    p = os.path.join(d, name)
    im.save(p)
    return p


class FrameCheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def test_full_bleed_scene_is_not_framed(self):
        p = save(scene(), self.d, "page_1.png")
        self.assertFalse(fc.looks_framed(p))
        self.assertEqual(fc.fill_card(p), "not-framed")

    def test_picture_on_white_page_is_framed_and_filled(self):
        page = Image.new("RGB", (W, H), (250, 249, 245))
        page.paste(scene(270, 300), (45, 170))
        p = save(page, self.d, "page_2.png")
        self.assertTrue(fc.looks_framed(p))
        self.assertEqual(fc.fill_card(p), "filled")
        self.assertFalse(fc.looks_framed(p))
        self.assertEqual(Image.open(p).size, (W, H))
        self.assertTrue(os.path.exists(os.path.join(self.d, "page_2.framed.png")))

    def test_spot_drawing_is_left_for_a_redraw(self):
        page = Image.new("RGB", (W, H), (252, 252, 252))
        ImageDraw.Draw(page).ellipse((60, 180, 300, 460), fill=(200, 90, 60))
        p = save(page, self.d, "page_3.png")
        self.assertTrue(fc.looks_framed(p))
        self.assertEqual(fc.fill_card(p), "vignette")
        self.assertFalse(os.path.exists(os.path.join(self.d, "page_3.framed.png")))

    def test_snow_on_two_sides_is_not_framed(self):
        im = scene()
        d = ImageDraw.Draw(im)
        d.rectangle((0, H - 120, W, H), fill=(245, 246, 250))   # snow along the bottom
        d.rectangle((0, 0, W, 60), fill=(240, 242, 248))        # pale sky along the top
        p = save(im, self.d, "page_4.png")
        self.assertEqual(fc.framed_sides(p), 2)
        self.assertFalse(fc.looks_framed(p))

    def test_cli_reports_and_exits_nonzero(self):
        os.makedirs(os.path.join(self.d, "images"))
        page = Image.new("RGB", (W, H), (250, 250, 250))
        page.paste(scene(270, 300), (45, 170))
        save(page, os.path.join(self.d, "images"), "page_1.png")
        save(scene(), os.path.join(self.d, "images"), "page_2.png")
        self.assertEqual(fc.main([self.d]), 1)
        self.assertEqual(fc.main([self.d, "--fix"]), 0)
        self.assertEqual(fc.main([self.d]), 0)


class GeneratorFallbackTest(unittest.TestCase):
    """generate_image_fullbleed redraws a framed picture, then fills it if it is still framed."""

    def test_still_framed_after_redraws_is_filled_and_noted(self):
        import story_generator as sg
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "page_5.png")
            calls = []

            def fake_generate(prompt, path, *a, **k):
                calls.append(path)
                page = Image.new("RGB", (W, H), (250, 249, 245))
                page.paste(scene(270, 300, seed=len(calls)), (45, 170))
                page.save(path)
                return True

            with mock.patch.object(sg, "generate_image", fake_generate):
                self.assertTrue(sg.generate_image_fullbleed("p", out, aspect_ratio="9:16"))
            self.assertEqual(len(calls), 3)                     # first try + 2 redraws
            self.assertFalse(fc.looks_framed(out))
            notes = json.load(open(os.path.join(d, "framed_pages.json")))
            self.assertEqual(notes, {"page_5.png": "filled"})

    def test_clean_picture_is_drawn_once(self):
        import story_generator as sg
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "page_6.png")
            calls = []

            def fake_generate(prompt, path, *a, **k):
                calls.append(path)
                scene().save(path)
                return True

            with mock.patch.object(sg, "generate_image", fake_generate):
                sg.generate_image_fullbleed("p", out, aspect_ratio="9:16")
            self.assertEqual(len(calls), 1)
            self.assertFalse(os.path.exists(os.path.join(d, "framed_pages.json")))


if __name__ == "__main__":
    unittest.main()
