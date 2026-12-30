"""Pixel primitives, lettering and cat sprite used by R2."""

from math import cos, pi, sin, sqrt

from PIL import Image, ImageDraw


def mix(a, b, t):
    return tuple(
        round((1 - t) * x + t * y) for x, y in zip(bytes.fromhex(a), bytes.fromhex(b))
    )


def col(c):
    return "#" + c if type(c) == str else c


def begin(im):
    global g
    g = ImageDraw.Draw(im)


def pt(x, y, c):
    g.point((round(x), round(y)), col(c))


def box(x, y, w, h, c):
    if w > 0 and h > 0:
        g.rectangle(
            (round(x), round(y), round(x) + round(w) - 1, round(y) + round(h) - 1),
            col(c),
        )


def line(c, *coords, width=1):
    g.line(tuple(map(round, coords)), col(c), width)


def poly(c, *coords):
    g.polygon(tuple(map(round, coords)), col(c))


def orb(x, y, r, c):
    for j in range(-r, r + 1):
        l = round(sqrt(r * r - j * j))
        box(x - l, y + j, l * 2 + 1, 1, c)


def sparkle(x, y, r, c="dcfcff"):
    box(x - r, y, 2 * r + 1, 1, c)
    box(x, y - r, 1, r * 2 + 1, c)


glyphs = {
    "A": ["01110", "11011", "11011", "11111", "11011", "11011", "11011"],
    "n": ["00000", "00000", "11110", "11011", "11011", "11011", "11011"],
    "o": ["00000", "00000", "01110", "11011", "11011", "11011", "01110"],
    "r": ["00000", "00000", "11011", "11111", "11000", "11000", "11000"],
    "e": ["00000", "00000", "01110", "11011", "11111", "11000", "01111"],
}


def mark(im, t, cx=80, cy=24, scale=2):
    begin(im)
    x0 = cx - 35 * scale // 2
    for j, letter in enumerate("Anonre"):
        x = x0 + 6 * j * scale
        y = cy - round(3.5 * scale) + round(sin(t * 2 - j * 0.59))
        rows = glyphs[letter]
        for ox, oy, color in [
            (1, 4, "080d28"),
            (0, 3, "1e3582"),
            (0, 2, "3576cb"),
            (0, 1, "57b2f9"),
            (0, 0, None),
        ]:
            for v, row in enumerate(rows):
                for u, bit in enumerate(row):
                    if bit == "1":
                        a = x + scale * u
                        b = y + scale * v
                        c = color or (
                            "8dfff7"
                            if abs(a - ((t / 2 / pi * 2) % 1 * 178 - 14)) < 5
                            else [
                                "ffffff",
                                "ffffff",
                                "efffff",
                                "defdff",
                                "c2f4ff",
                                "8fe1ff",
                                "7bcaff",
                            ][v]
                        )
                        box(a + ox, b + oy, scale, scale, c)
    for j in range(2):
        x = cx + (-1 if j == 0 else 1) * (35 * scale // 2 + 8)
        sparkle(
            x, cy + round(sin(t * 3 + j) * 3), 1 + int(cos(t * 4 + j) > 0), "ffe58e"
        )


def cat(t, m):
    im = Image.new("RGBA", (60, 36))
    begin(im)
    for i in range(5):
        box(7 + i * 2, 29 + i, 45 - 4 * i, 1, "23579a" if i < 3 else "102e60")
    box(10, 29, 37, 1, "88eeff")
    y = 27 + (int(sin(t * 3) > 0.1) if m != "sleep" else 1)
    x = 27 + int(3 * sin(t)) if m == "run" else 27
    dk = "0a152e"
    white = "fbffff"
    ice = "91d5fc"
    for u in range(16):
        yy = y - 4 - int(u * 0.4 + 3 * sin(t * 2 + 0.2 * u))
        box(x + 6 + u, yy - 2, 4, 5, dk)
        box(x + 6 + u, yy - 1, 3, 3, white if u > 11 else ice)
    box(x - 9, y - 10, 18, 11, dk)
    box(x - 8, y - 9, 16, 9, ice)
    for i in [-6, 3]:
        j = i + int(sin(t * 8 + i) * 3) if m == "run" else i
        box(x + j, y - 2, 5, 4, dk)
        box(x + j + 1, y - 2, 3, 3, white)
    y -= 5 if m == "sleep" else 10
    for u in [-11, 4]:
        poly(dk, x + u, y - 7, x + u + 1, y - 16, x + u + 8, y - 10)
        poly(ice, x + u + 1, y - 7, x + u + 2, y - 14, x + u + 7, y - 9)
        box(x + u + 3, y - 11, 2, 3, "f491ab")
    box(x - 11, y - 9, 23, 12, dk)
    box(x - 9, y - 11, 19, 15, dk)
    box(x - 10, y - 8, 21, 10, white)
    box(x - 8, y - 10, 17, 13, white)
    for u in [-5, 0, 5]:
        box(x + u - 1, y - 10, 2, 3, ice)
    for u in [-6, 4]:
        box(
            x + u,
            y - 5 if m != "sleep" else y - 3,
            3,
            1 if sin(t * 2) > 0.94 or m == "sleep" else 4,
            dk,
        )
        if m != "sleep" and sin(t * 2) <= 0.94:
            pt(x + u, y - 5, "559efa")
        box(x + u - 1, y, 4, 1, "ffacc1")
    line(dk, x - 1, y - 2, x, y - 1, x + 1, y - 2)
    box(x - 7, y + 3, 16, 2, "fb555e")
    box(x + 4, y + 5, 3, 3, "ffaf65")
    for i in range(9):
        box(x + 8 + i, y + 3 + round(sin(t * 3 + i * 0.52)), 1, 2, "fe6c69")
    if m == "sleep":
        for i in range(2):
            a = 42 + i * 6
            b = 9 - i * 5 + round(sin(t * 2))
            line(ice, a, b, a + 3, b, a, b + 3, a + 3, b + 3)
    if m == "love":
        poly("ff617b", 39, 5, 41, 3, 43, 5, 45, 3, 47, 5, 43, 10)
    if m == "low":
        box(42, 5, 10, 6, "ff8165")
        box(43, 6, 8, 4, dk)
        box(43, 6, 2, 4, "ff8165")
    return im
