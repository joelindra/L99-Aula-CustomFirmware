"""A 32-frame lake scene, drawn on a two-pixel grid for compact native playback."""

import math

from art import cat, mark
from PIL import Image, ImageDraw


def lake(i):
    t = i * math.pi / 16
    im = Image.new("RGB", (160, 240))
    g = ImageDraw.Draw(im)
    for y in range(240):
        coeff = min(y, 240 - y)
        g.line((0, y, 159, y), fill=(4 + coeff // 10, 11 + coeff // 2, 34 + coeff))
    for j in range(30):
        x = (41 * j + 12) % 159
        y = (j * 17 + 5) % 96
        if 11 < y < 44:
            continue
        g.point((x, y), fill="#6ca9ff")
        if math.cos(t * 2 + j) > 0.68:
            g.line((x - 1, y, x + 1, y), fill="#beffff")
            g.line((x, y - 1, x, y + 1), fill="#edfff9")
    for r, c in [(28, "#277bc2"), (26, "#429bda"), (24, "#92dbf8"), (22, "#fdf3c3")]:
        g.ellipse((100 - r, 76 - r, 100 + r, 76 + r), fill=c)
    for j in range(5):
        y = 66 + j * 10
        x = 86 + round(12 * math.cos(j + t))
        g.line((x, y, x + 33, y), fill="#ffe4ad")
    for j in range(4):
        x = round(23 + 12 * math.sin(t + j))
        y = 51 + 8 * j
        g.rectangle((x, y, x + 25, y + 1), fill="#387bb8")
        g.line((x + 6, y - 1, x + 40, y - 1), fill="#65aadf")
    for x, h in [(9, 48), (48, 64), (80, 28), (140, 69), (168, 37)]:
        y = 136 - h
        g.polygon([(x - h, 136), (x, y), (x + h, 136)], fill="#2f6dc0")
        g.polygon([(x, y), (x - 6, 136), (x + h, 136)], fill="#12356f")
        g.polygon(
            [
                (x - 19, y + 19),
                (x, y),
                (x + 18, y + 18),
                (x + 5, y + 12),
                (x, y + 19),
                (x - 7, y + 12),
            ],
            fill="#92d6ff",
        )
        g.line((x - 13, y + 13, x, y, x + 8, y + 8), fill="#e9ffff", width=2)
    for y in range(128, 240):
        k = max(0, 239 - y)
        g.line((0, y, 159, y), fill=(6 + k // 13, 15 + k // 2, 35 + k))
    for j in range(25):
        y = 132 + j * 4
        w = round((27 - j) * (0.65 + 0.15 * math.sin(j + t * 2)))
        x = 100 + round(math.cos(j + t) * 8)
        g.line((x - w, y, x + w, y), fill="#97ecff" if j % 3 else "#fff4c6")
    for j in range(17):
        x = (j * 67 + round(4 * math.sin(j + t))) % 145
        y = 135 + (j * 19) % 91
        g.line((x, y, x + 12, y), fill="#497cbd")
    for x, y, h in [
        (0, 151, 52),
        (12, 148, 33),
        (155, 144, 49),
        (145, 151, 31),
        (132, 144, 23),
    ]:
        for k in range(3):
            w = h // 5 + 2 * k
            u = y - h + k * h // 4
            g.polygon(
                [(x - w, u + h // 2), (x, u), (x + w, u + h // 2)], fill="#071734"
            )
            g.line(
                (x - w // 2, u + h // 4, x, u, x + 3, u + 6), fill="#79b9ee", width=1
            )
    g.polygon([(0, 151), (48, 151), (90, 164), (68, 176), (0, 181)], fill="#07132b")
    g.polygon([(0, 145), (49, 145), (90, 163), (61, 168), (0, 162)], fill="#4a97d9")
    g.polygon([(0, 144), (49, 144), (88, 162), (61, 164), (0, 159)], fill="#cefbff")
    pet = cat(t, "idle")
    im.paste(pet, (17, 120), pet)
    mark(im, t, 80, 26, 3)
    return im.resize((320, 480), Image.Resampling.NEAREST)
