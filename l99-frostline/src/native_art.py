"""RGB565 conversions and palette compression for the L99."""

import itertools
import struct

import numpy as np


def rgb565(im):
    r, g, b = np.asarray(im.convert("RGB"), dtype=np.uint16).reshape(-1, 3).T
    return (r >> 3) << 11 | (g >> 2) << 5 | (b >> 3)


def unpack565(x):
    return np.stack(
        [((x >> s) & m) * 255 // m for s, m in ((11, 31), (5, 63), (0, 31))], -1
    ).astype("uint8")


def runs_for_palette(x, byte_count):
    p = np.r_[0, 1 + np.flatnonzero(x[1:] != x[:-1]), len(x)]
    runs = []
    for j, end in itertools.pairwise(p):
        while j < end:
            length = min(256, end - j)
            runs.append((int(length), int(x[j])))
            j += length
    budget = byte_count // 2
    if len(runs) > budget:
        raise ValueError((len(runs), budget))
    while len(runs) < budget:
        shorter = []
        extra = budget - len(runs)
        for count, v in runs:
            if extra and count >= 2:
                shorter.append((count // 2, v))
                count -= count // 2
                extra -= 1
            shorter.append((count, v))
        runs = shorter
    palette = list(dict.fromkeys(v for count, v in runs))
    indices = {v: j for j, v in enumerate(palette)}
    return struct.pack("<256H", *(palette + [0] * (256 - len(palette)))) + bytes(
        z for count, v in runs for z in [count - 1, indices[v]]
    )
