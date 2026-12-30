"""Pixel graphics for the LT animation records. No device I/O."""

import math
import struct

import numpy as np
from art import glyphs
from native_art import rgb565, runs_for_palette
from PIL import Image, ImageDraw, ImageFont

BG = "#060f26"
INK = "#0e2145"
CYAN = "#83e7ff"
WHITE = "#efffff"
EDGE = "#35608a"
TIMES = [0, 5, 10, 15, 30, 60, 120, 300]
TILES = [
    (16 + 148 * (i % 2), 126 + 62 * (i // 2), 155 + 148 * (i % 2), 177 + 62 * (i // 2))
    for i in range(8)
]


def lt(pix, w, h):
    pix = pix.reshape(-1)
    assert len(pix) == w * h
    borders = np.r_[0, np.flatnonzero(pix[1:] != pix[:-1]) + 1, len(pix)]
    n = int(np.sum((np.diff(borders) + 255) // 256)) * 2
    assert n <= 65534
    packed = runs_for_palette(pix, n)
    assert len(packed) == 512 + n
    return struct.pack("<2sHHBBIHH", b"LT", w, h, 1, 3, 528 + n, n, 256) + packed


def encode(im):
    x = rgb565(im)
    if len(np.unique(x)) > 256:
        im = im.convert("RGB").quantize(128, dither=Image.Dither.NONE)
        x = rgb565(im)
    return lt(x, *im.size)


def label(g, x, y, text, size=16, color=WHITE):
    f = ImageFont.truetype("C:/Windows/Fonts/seguisb.ttf", size)
    g.fontmode = "1"
    g.text((x, y), text, font=f, fill=color, anchor="mm")


def grip(amount):
    im = Image.new("RGB", (320, 30), BG)
    g = ImageDraw.Draw(im)
    g.line((22, 15, 115, 15), fill=EDGE)
    g.line((204, 15, 217, 15), fill=EDGE)
    g.rounded_rectangle((126, 3, 193, 26), radius=11, fill=INK, outline=EDGE)
    dy = round(3 - 6 * amount)
    g.line([(153, 15 - dy), (160, 15 + dy), (167, 15 - dy)], fill=CYAN, width=2)
    g.rounded_rectangle((225, 3, 301, 26), radius=10, fill=INK, outline=EDGE)
    label(g, 263, 14, "TIMER", 12, CYAN)
    return im


def banner(j):
    t = 2 * math.pi * j / 32
    im = Image.new("RGB", (320, 94), BG)
    g = ImageDraw.Draw(im)
    for y in range(0, 94, 4):
        g.rectangle((0, y, 319, y + 3), fill=(6 + int(y / 8), 15 + y // 2, 38 + y))
    for i in range(18):
        x = (i * 137 + 31) % 315
        y = 4 + (i * 11) % 56
        size = round(1 + math.cos(t * 2 + 0.56 * i))
        if size:
            g.line((x - size, y, x + size, y), fill=CYAN)
            g.line((x, y - size, x, y + size), fill=WHITE)
    for x, h in [
        (0, 36),
        (42, 45),
        (81, 18),
        (126, 11),
        (209, 17),
        (258, 27),
        (309, 44),
    ]:
        g.polygon([(x - h, 93), (x, 93 - h), (x + h, 93)], fill="#174b94")
        g.polygon([(x, 93 - h), (x - 5, 93), (x + h, 93)], fill="#0e275f")
        if h > 25:
            g.polygon(
                [(x, 93 - h), (x - 10, 103 - h), (x, 99 - h), (x + 10, 103 - h)],
                fill="#8cbfff",
            )
    for i, c in enumerate("Anonre"):
        x0 = 72 + i * 30
        y0 = 19 + round(2 * math.sin(t * 2 - i * 0.7))
        for v, row in enumerate(glyphs[c]):
            for u, on in enumerate(row):
                if on == "0":
                    continue
                x = x0 + u * 5
                y = y0 + v * 5
                col = [
                    "#ffffff",
                    "#ffffff",
                    "#e1ffff",
                    "#d3faff",
                    "#abeaff",
                    "#89dfff",
                    "#75cfff",
                ][v]
                if abs(x - ((j * 8) % 256 + 32)) < 9:
                    col = WHITE
                g.rectangle((x + 1, y + 6, x + 5, y + 10), fill="#050e27")
                g.rectangle((x, y + 5, x + 4, y + 8), fill="#326ad3")
                g.rectangle((x, y, x + 4, y + 4), fill=col)
    g.line((117, 74, 202, 74), fill=EDGE, width=2)
    x = 159 + round(39 * math.sin(t))
    g.line((x - 3, 74, x + 3, 74), fill=CYAN, width=2)
    return im


def panel(key_art, j, phase):
    f = 1 if phase == "folded" else [0, 0.08, 0.27, 0.56, 0.78, 0.91, 0.98, 1][j]
    if phase == "expand":
        f = 1 - f
    im = Image.new("RGB", (320, 124), BG)
    im.paste(grip(f), (0, 0))
    if f < 1:
        y = 31 + round(95 * f)
        im.paste(key_art, (16, y), key_art)
    if f > 0:
        y = 30 + round((1 - f) * 94)
        im.paste(banner(j if phase == "folded" else 0), (0, y))
    return im


def settings():
    im = Image.new("RGB", (320, 480), BG)
    g = ImageDraw.Draw(im)
    label(g, 160, 34, "ANONRE", 13, CYAN)
    label(g, 160, 67, "Fold timer", 26)
    label(g, 160, 99, "Seconds after folding the panel", 14, "#a5c9ed")
    for n, box in zip(TIMES, TILES):
        x, y, r, b = box
        g.rounded_rectangle(box, 10, fill=INK, outline=EDGE)
        label(
            g,
            (x + r) // 2,
            (y + b) // 2,
            "Off" if not n else (f"{n} s" if n < 60 else f"{n // 60} min"),
            19,
            CYAN,
        )
    label(g, 108, 390, "Delay in seconds", 14)
    g.rounded_rectangle((16, 421, 303, 466), 10, fill="#17407a", outline=EDGE)
    label(g, 160, 442, "Back to home", 16)
    return im


def screens(source, limit):
    # Import an existing animation. Keep whole source frames without truncating the loop.
    with Image.open(source) as im:
        assert im.size == (320, 480) and 2 <= im.n_frames <= 200
        frames = []
        elapsed = 0
        for i in range(im.n_frames):
            im.seek(i)
            elapsed += im.info.get("duration", 100)
            frames.append(im.convert("RGB"))
    cache = {}
    for n in [20, 16, 12, 10, 8, 6, 5, 4, 3, 2]:
        if n > len(frames):
            continue
        ids = [len(frames) * i // n for i in range(n)]
        total = 0
        result = []
        for i in ids:
            if i not in cache:
                cache[i] = encode(frames[i])
            total += 16 + len(cache[i])
            if total > limit:
                break
            result.append(cache[i])
        if len(result) == n:
            delay = max(1, min(255, round(elapsed / 10 / n)))
            return result, delay, ids
    raise ValueError("GIF exceeds LT budget")
