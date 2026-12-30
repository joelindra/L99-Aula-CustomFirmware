"""Read and verify display records independently of the encoder."""

import struct

import numpy as np
from build_native import require
from PIL import Image


def crc_reference(block):
    table = []
    for x in range(256):
        for _ in range(8):
            x = (x >> 1) ^ (0xEDB88320 if x & 1 else 0)
        table.append(x)
    x = 0
    for part in (block[:372], b"\xff" * 12, block[384:]):
        for b in part:
            x = (x >> 8) ^ table[(x ^ b) & 255]
    return x


def decode_lt(blob, w, h):
    require(struct.unpack_from("<2sHH", blob) == (b"LT", w, h), "LT dimensions")
    g = blob[6]
    require(
        blob[7] == 3 and struct.unpack_from("<I", blob, 8)[0] == len(blob), "LT size"
    )
    pos = 12 + g * 516
    runs = []
    for i in range(g):
        count, n = struct.unpack_from("<HH", blob, 12 + i * 516)
        require(n == 256 and not count % 2 and pos + count <= len(blob), "LT palette")
        pal = np.frombuffer(blob, "<u2", n, 16 + i * 516)
        r = np.frombuffer(blob, "u1", count, pos)
        runs.append(np.repeat(pal[r[1::2]], r[::2].astype("int32") + 1))
        pos += count
    require(pos == len(blob), "LT tail")
    return np.concatenate(runs).reshape(h, w)


def rgba(raw, w, h):
    arr = np.frombuffer(raw, "<u2").reshape(h, w)
    return Image.fromarray(
        np.stack([((arr >> k) & 15) * 17 for k in [8, 4, 0, 12]], -1).astype("uint8")
    )
