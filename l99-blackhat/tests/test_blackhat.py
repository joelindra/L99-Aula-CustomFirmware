"""Checks that run without the AULA archive, browser, or keyboard."""

import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import build_blackhat as theme
import build_native
from graphics import TILES, TIMES, encode
from native_art import rgb565
from verify_native import decode_lt


class BlackhatTests(unittest.TestCase):
    def test_reject_unrecognized_input(self):
        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder) / "example.zip"
            archive.write_bytes(b"incorrect input")
            with self.assertRaisesRegex(ValueError, "Unexpected source ZIP"):
                build_native.source(archive)

    def test_home_logo_for_both_languages(self):
        with Image.open(ROOT / "previews" / "Logo.png") as expected:
            for lang in ("EN", "ZH"):
                with Image.open(ROOT / "previews" / f"Home-{lang}.png") as screen:
                    self.assertEqual(screen.size, (320, 480))
                    np.testing.assert_array_equal(
                        screen.crop((165, 270, 301, 350)), expected
                    )

    def test_timer_touch_areas(self):
        self.assertEqual(TIMES, [0, 5, 10, 15, 30, 60, 120, 300])
        self.assertEqual(len(TILES), len(TIMES))
        touched = np.zeros((480, 320), dtype=bool)
        for x, y, right, bottom in TILES:
            self.assertTrue(0 <= x < right < 320 and 0 <= y < bottom < 414)
            area = touched[y : bottom + 1, x : right + 1]
            self.assertFalse(area.any())
            area[:] = True

    def test_round_trip_all_animations(self):
        for i, count in enumerate(theme.COUNTS):
            for j in range(count):
                with self.subTest(sequence=i, frame=j):
                    im = theme.frame(i, j)
                    if i == 1:
                        raw = theme.argb_bytes(im)
                        image = theme.rgba(raw, *im.size)
                        np.testing.assert_array_equal(
                            np.asarray(image) // 16, np.asarray(im) // 16
                        )
                    else:
                        raw = decode_lt(encode(im), *im.size)
                        np.testing.assert_array_equal(raw.ravel(), rgb565(im))

    def test_browser_sprites_match_renderer(self):
        for file, sequences in (("City.png", [7]), ("Strips.png", [4, 5, 6])):
            with Image.open(ROOT / "previews" / file) as sheet:
                y = 0
                for i in sequences:
                    for j in range(theme.COUNTS[i]):
                        frame = theme.frame(i, j)
                        part = sheet.crop((0, y, sheet.width, y + frame.height))
                        expected = theme.image_of(
                            rgb565(frame).reshape(frame.height, frame.width)
                        )
                        np.testing.assert_array_equal(part, expected)
                        y += frame.height
                self.assertEqual(y, sheet.height)


if __name__ == "__main__":
    unittest.main()
