"""Pixel graphics for the LT animation records. No device I/O."""

import struct

import numpy as np
from build_native import require
from native_art import rgb565, runs_for_palette
from PIL import Image

TIMES = [0, 5, 10, 15, 30, 60, 120, 300]
TILES = [
    (16 + 148 * (i % 2), 126 + 62 * (i // 2), 155 + 148 * (i % 2), 177 + 62 * (i // 2))
    for i in range(8)
]


def lt(pix, w, h):
    pix = pix.reshape(-1)
    require(len(pix) == w * h, "Frame dimensions")
    borders = np.r_[0, np.flatnonzero(pix[1:] != pix[:-1]) + 1, len(pix)]
    n = int(np.sum((np.diff(borders) + 255) // 256)) * 2
    require(n <= 65534, "LT frame too large")
    packed = runs_for_palette(pix, n)
    require(len(packed) == 512 + n, "LT encoding")
    return struct.pack("<2sHHBBIHH", b"LT", w, h, 1, 3, 528 + n, n, 256) + packed


def encode(im):
    x = rgb565(im)
    if len(np.unique(x)) > 256:
        im = im.convert("RGB").quantize(128, dither=Image.Dither.NONE)
        x = rgb565(im)
    return lt(x, *im.size)
