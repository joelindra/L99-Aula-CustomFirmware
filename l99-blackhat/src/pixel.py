"""Original Blackhat 2.5D pixel artwork. No installed fonts needed."""

from math import cos, sin, tau

from art import glyphs
from graphics import TILES, TIMES
from PIL import Image, ImageDraw

K = "#000000"
B = "#03090c"
D = "#09151c"
S = "#112930"
M = "#205056"
E = "#248979"
J = "#16c483"
G = "#44ff97"
W = "#d6ffdf"
C = "#74fbe8"
V = "#8172df"
P = "#c6baff"
A = "#ffac51"
R = "#b75338"
F = "#384567"


def canvas(w, h, c=K):
    return Image.new("RGB", (w, h), c)


def zoom(im, f=2):
    return im.resize((im.width * f, im.height * f), Image.Resampling.NEAREST)


def ink(im):
    d = ImageDraw.Draw(im)

    def box(col, x, y, w, h):
        if w > 0 and h > 0:
            d.rectangle((x, y, x + w - 1, y + h - 1), fill=col)

    def poly(col, *xy):
        d.polygon(xy, fill=col)

    def line(col, *xy):
        d.line(xy, fill=col)

    return box, poly, line


def logo(im, x, y, n, shine=-100):
    b, _, _ = ink(im)
    for i, ch in enumerate("Anonre"):
        for v, row in reversed(list(enumerate(glyphs[ch]))):
            for u, k in enumerate(row):
                if k == "0":
                    continue
                a = x + (6 * i + u) * n
                z = y + v * n
                b(E, a, z + n, n, n)
                b(
                    W
                    if abs(a - shine) < n * 2
                    else [W, W, "#b9ffd3", "#96ffbb", G, G, J][v],
                    a,
                    z,
                    n,
                    n,
                )


def operator(im, x, y, t):
    # Original silhouette, brim, ribbed respirator and turned-up collar.
    b, p, l = ink(im)

    def q(col, *pts):
        p(col, *[v + (x if i % 2 == 0 else y) for i, v in enumerate(pts)])

    def h(col, a, c, w, z):
        b(col, x + a, y + c, w, z)

    def edge(col, *pts):
        l(col, *[v + (x if i % 2 == 0 else y) for i, v in enumerate(pts)])

    q(
        B,
        -36,
        48,
        -33,
        36,
        -21,
        31,
        -24,
        21,
        -13,
        25,
        13,
        25,
        25,
        21,
        22,
        32,
        34,
        36,
        38,
        48,
    )
    q(S, -36, 48, -32, 37, -16, 29, -6, 41, -5, 48)
    q(F, 35, 48, 32, 37, 17, 30, 9, 42, 7, 48)
    q(D, 31, 40, 15, 34, 8, 48, 36, 48)
    q(E, -24, 22, -13, 25, 0, 45, -16, 36)
    q(S, -22, 25, -15, 27, -5, 39, -16, 34)
    q(V, 24, 22, 10, 26, 0, 45, 17, 35)
    q(D, 22, 25, 13, 28, 6, 39, 16, 34)
    q(B, -17, 14, 16, 13, 14, 27, 5, 35, -4, 35, -14, 27)
    q(M, -16, 17, -13, 18, -11, 26, -3, 34, -13, 28)
    q(F, 16, 17, 13, 18, 12, 27, 3, 34, 14, 28)
    q(S, -9, 29, -2, 25, 4, 25, 10, 29, 4, 35, -4, 35)
    for z in range(3):
        h(E, -4 + z, 28 + 2 * z, 9 - 2 * z, 1)
    for s in (-1, 1):
        eye = 1 if 0.94 < t < 0.99 else 3
        q(E, 2 * s, 22, 12 * s, 19, 10 * s, 24, 4 * s, 25)
        q(G, 2 * s, 22, 11 * s, 20, 10 * s, 20 + eye, 4 * s, 22 + eye)
        h(W, 6 * s - 1, 22, 3, min(2, eye))
        h(G, 17 * s - 1, 37, 2, 2)
        edge(E if s < 0 else V, 21 * s, 33, 32 * s, 37, 36 * s, 46)
    # Fedora crown with indented top, band and asymmetrical facets.
    q(M, -19, 13, -14, 0, -8, -2, 1, 0, 12, -2, 17, 3, 19, 13)
    q(S, -17, 12, -13, 1, -4, 1, 1, 3, 12, 0, 15, 6, 16, 13)
    q(B, -12, 11, -10, 4, -1, 6, 11, 2, 15, 12)
    q(E, -18, 12, -15, 1, -10, -1, -13, 2, -15, 10)
    edge(C, -16, 5, -14, 0, -9, -1)
    edge(V, 7, -1, 13, -2, 17, 3, 19, 12)
    q(J, -18, 10, 0, 12, 18, 9, 19, 13, 0, 16, -18, 14)
    q(E, 0, 12, 18, 9, 19, 13, 0, 16)
    h(A, 10, 10, 4, 4)
    h(W, 10, 10, 2, 1)
    h(B, 11, 11, 2, 2)
    q(S, -30, 11, -17, 12, 0, 15, 18, 12, 30, 9, 26, 16, 3, 20, -20, 18, -28, 15)
    q(B, -29, 12, -5, 16, 6, 16, 28, 11, 24, 15, 2, 19, -21, 17)
    edge(G, -30, 11, -19, 12, -2, 15, 8, 14)
    edge(P, 16, 12, 30, 9, 26, 15)
    edge(J, -26, 16, -17, 18, -9, 18)


def badge(im, cx, top, idx):
    # Small individual neon objects on faceted plinths. Local grid is 26 x 26.
    a = canvas(26, 26)
    b, p, l = ink(a)
    g = ImageDraw.Draw(a)
    p(S, 0, 18, 12, 13, 25, 18, 25, 21, 13, 25, 0, 21)
    p(M, 0, 18, 12, 13, 25, 18, 13, 22)
    p(D, 2, 18, 12, 14, 23, 18, 13, 21)
    l(J, 0, 18, 12, 22, 19, 20)
    l(E, 0, 21, 12, 25, 24, 21)
    b(A, 19, 22, 2, 1)
    if idx == 0:
        for z, color in [(2, E), (0, G)]:
            g.ellipse((5, 2 + z, 19, 16 + z), color)
            for x, y, w, h in [
                (10, 0, 5, 4),
                (10, 15, 5, 4),
                (3, 7, 4, 5),
                (18, 7, 4, 5),
                (5, 2, 4, 4),
                (16, 2, 4, 4),
                (5, 13, 4, 4),
                (16, 13, 4, 4),
            ]:
                b(color, x, y + z, w, h)
            g.ellipse((8, 5 + z, 16, 13 + z), B)
        g.ellipse((10, 7, 14, 11), M)
        b(C, 11, 8, 3, 3)
        b(W, 5, 2, 4, 1)
        b(W, 3, 7, 2, 3)
        b(W, 10, 0, 5, 2)
    elif idx in (1, 3, 6):
        if idx == 6:
            p(V, 5, 3, 20, 0, 20, 12, 5, 15)
            l(P, 5, 4, 20, 1)
        if idx == 1:
            b(E, 10, 13, 6, 4)
            b(C, 8, 17, 10, 1)
        y = [0, 1, 0, 2, 0, 0, 4][idx]
        col = [G, C, G, G, G, G, P][idx]
        b(M, 3, y + 1, 21, 13)
        b(col, 2, y, 21, 13)
        b(D, 3, y + 1, 19, 11)
        b(W, 2, y, 9, 1)
        if idx == 1:
            l(G, 6, 4, 9, 7, 6, 10)
            b(G, 11, 10, 5, 1)
            b(A, 17, 9, 2, 2)
        if idx == 3:
            p(G, 10, 5, 10, 12, 16, 8)
            b(W, 10, 5, 1, 7)
            for u in (3, 20):
                for v in range(4):
                    b(E, u, 3 + 3 * v, 2, 2)
        if idx == 6:
            p(E, 4, 15, 10, 9, 13, 12, 16, 10, 21, 15)
            l(G, 4, 15, 10, 9, 13, 12, 16, 10)
            b(A, 16, 6, 3, 3)
    elif idx == 2:
        for u, v in [(1, 3), (22, 3), (0, 11), (23, 11), (12, 0)]:
            b(A, u, v, 2, 2)
        g.ellipse((5, 1, 20, 14), R)
        g.ellipse((6, 1, 19, 13), A)
        b(A, 9, 11, 8, 4)
        b(W, 9, 3, 5, 2)
        b(W, 8, 5, 2, 4)
        l(R, 11, 13, 11, 9, 9, 7)
        l(R, 14, 13, 14, 9, 16, 7)
        b(C, 9, 15, 8, 2)
        b(E, 10, 18, 6, 1)
    elif idx == 4:
        p(E, 8, 3, 22, 0, 22, 15, 19, 15, 19, 6, 10, 8, 10, 17, 8, 17)
        p(G, 7, 3, 21, 0, 21, 4, 7, 7)
        b(G, 7, 4, 2, 12)
        b(G, 19, 4, 2, 10)
        for u, v in [(2, 13), (14, 11)]:
            g.ellipse((u, v, u + 7, v + 5), J)
            b(W, u + 2, v, 4, 2)
    elif idx == 5:
        for x, h in [(3, 6), (8, 11), (13, 8), (18, 15)]:
            b(E, x + 1, 18 - h, 4, h)
            b(J, x, 17 - h, 3, h)
            b(C, x, 17 - h, 3, 2)
        l(A, 1, 8, 9, 1, 14, 5, 20, 0)
    elif idx in (7, 8):
        b(E, 6, 2, 15, 17)
        b(C if idx == 7 else G, 4, 0, 16, 18)
        b(S, 5, 1, 14, 16)
        if idx == 7:
            for u in (6, 10, 14):
                for v in (3, 8, 13):
                    b(W if u != 14 else A, u, v, 3, 3)
        else:
            b(G, 6, 2, 12, 4)
            b(E, 11, 3, 5, 2)
            for u in (6, 10, 14):
                for v in (8, 11, 14):
                    b(A if u == 14 else W, u, v, 3, 2)
    else:
        g.rounded_rectangle((6, 1, 20, 19), 7, E)
        g.rounded_rectangle((5, 0, 19, 17), 6, G)
        g.rounded_rectangle((6, 1, 18, 16), 5, S)
        b(G, 6, 7, 13, 1)
        b(G, 12, 1, 1, 6)
        b(W, 11, 3, 3, 3)
        l(J, 2, 3, 1, 6, 1, 10)
        l(C, 22, 6, 22, 10, 21, 13)
    im.paste(zoom(a), (cx - 26, top))


def emblem():
    """Isolated hat and respirator. No caption, panel or laptop."""
    im = canvas(66, 37)
    operator(im, 33, 2, 0)
    b, _p, l = ink(im)
    # Trim the shoulders and taper the lower mask to the chin.
    for y in range(22, 37):
        half = max(2, min(15, 39 - y))
        b(K, 0, y, 33 - half, 1)
        b(K, 34 + half, y, 32 - half, 1)
    l(E, 18, 22, 20, 28, 24, 32, 30, 36)
    l(V, 48, 22, 46, 28, 42, 32, 36, 36)
    b(J, 30, 36, 7, 1)
    return zoom(im)


def home(original):
    im = canvas(*original.size)
    for i in range(10):
        badge(im, [30, 104, 178, 251][i % 4], 100 * (i // 4), i)
    # This space between the final two icon rows and the fold grip has no touch target.
    im.paste(emblem(), (148, 193))
    # Black between objects follows the existing background. Keep the text alpha exact.
    out = im.convert("RGBA")
    out.putalpha(im.convert("L").point(lambda z: 255 if z else 0))
    for y, end in ((53, 89), (153, 189), (253, im.height)):
        width = im.width if y < 200 else 146
        area = (0, y, width, end)
        label = Image.new("RGBA", (width, end - y), "#ddffee")
        label.putalpha(original.getchannel("A").crop(area))
        out.paste(label, area)
    return out


def audio():
    im = canvas(287, 67)
    b, p, _l = ink(im)
    for idx, x in enumerate((43, 112, 180, 243)):
        w = 54 if idx != 3 else 50
        z = x - w // 2

        def tile(col, y, h, z=z, w=w):
            p(
                col,
                z + 5,
                y,
                z + w - 6,
                y,
                z + w - 1,
                y + 5,
                z + w - 1,
                y + h - 6,
                z + w - 6,
                y + h - 1,
                z + 5,
                y + h - 1,
                z,
                y + h - 6,
                z,
                y + 5,
            )

        tile(M, 12, 50)
        tile(E if idx != 3 else R, 7, 50)
        tile(D, 9, 46)
        b(G if idx != 3 else A, z + 6, 7, 20, 2)
        b(S, z + 4, 46, w - 8, 5)
        col = A if idx == 3 else G
        if idx < 3:
            p(col, x - 15, 27, x - 10, 27, x - 3, 21, x - 3, 41, x - 10, 35, x - 15, 35)
            b(W, x - 15, 27, 3, 9)
            if idx == 1:
                for i in range(10):
                    b(A, x + 3 + i, 26 + i, 3, 3)
                    b(A, x + 3 + i, 35 - i, 3, 3)
            else:
                b(W, x + 2, 30, 13, 3)
                if idx == 2:
                    b(W, x + 7, 25, 3, 13)
        else:
            draw = ImageDraw.Draw(im)
            draw.ellipse((x - 10, 22, x + 10, 42), outline=A, width=3)
            b(W, x - 1, 26, 2, 8)
            b(W, x, 32, 6, 2)
            for s in (-1, 1):
                for k in range(6):
                    b(A, x + s * (7 + k) - 1, 18 + k, 3, 4)
                b(A, x + s * 7 - 1, 40, 3, 4)
    return im


def watch(im, x, y, c=G, cross=False):
    d = ImageDraw.Draw(im)
    b, _, _l = ink(im)
    d.ellipse((x - 8, y - 7, x + 8, y + 9), outline=c, width=2)
    b(c, x - 3, y - 11, 7, 2)
    b(c, x - 1, y - 10, 3, 3)
    b(c, x - 1, y - 4, 2, 6)
    b(c, x, y, 5, 2)
    if cross:
        d.line((x - 10, y + 10, x + 10, y - 10), B, width=6)
        d.line((x - 10, y + 10, x + 10, y - 10), A, width=3)


def grip(f):
    im = canvas(320, 30)
    b, p, _l = ink(im)
    for x, w in [(22, 74), (223, 74)]:
        b(S, x, 14, w, 2)
    for j in range(5):
        b([M, E, J, G, W][j], 22 + 8 * j, 12, 5, 6)
    for j in range(3):
        b(E, 70 + j * 6, 14, 3, 2)
    for x, w in [(107, 106), (224, 78)]:
        p(
            M,
            x,
            7,
            x + 5,
            2,
            x + w - 5,
            2,
            x + w,
            7,
            x + w,
            22,
            x + w - 5,
            27,
            x + 5,
            27,
            x,
            22,
        )
        b(D, x + 2, 7, w - 3, 16)
        b(D, x + 5, 4, w - 9, 22)
        b(E, x + 7, 2, 17, 1)
    for i in range(2):
        d = round(4 - 8 * f)
        cy = 11 + 7 * i
        ImageDraw.Draw(im).line(
            (148, cy - d, 160, cy + d, 172, cy - d), [J, W][i], width=2
        )
    watch(im, 263, 15, A)
    return im


def rain(im, t, w, h, columns=17):
    b, _, _ = ink(im)
    for i in range(columns):
        x = (i * 37 + 4) % w
        y = (round(t * h * (1 + i % 2)) + i * 53) % h
        for j, c in enumerate((J, E, M, S, D)):
            z = (y - 6 * j) % h
            if (i + j) % 3:
                b(c, x, z, 1, 3)
                b(c, x - 1, z, 1, 1)
            else:
                b(c, x, z, 3, 3)
                b(B, x + 1, z + 1, 1, 1)


def banner(j):
    t = j / 32
    im = canvas(160, 47, B)
    b, _p, l = ink(im)
    rain(im, t, 160, 47, 18)
    for i in range(13):
        x = (i * 29) % 160
        h = 2 + i % 6
        b(S, x, 46 - h, 9, h)
        b(E, x, 46 - h, 8, 1)
        b(J, x + 3, 48 - h, 1, 1)
    b(B, 37, 9, 86, 26)
    logo(im, 45, 14, 2, 34 + round(t * 96))
    for x, s in [(34, -1), (125, 1)]:
        for k in range(3):
            a = x + s * (k * 5 + round(2 * sin(t * tau)))
            l([G, J, E][k], a, 16, a - s * 4, 21, a, 26)
    b(E, 47, 35, 67, 1)
    b(G, 77 + round(30 * sin(t * tau)), 34, 7, 2)
    return zoom(im)


def lower(j, phase):
    f = [0, 0.08, 0.27, 0.56, 0.78, 0.91, 0.98, 1][j] if phase != "folded" else 1
    if phase == "expand":
        f = 1 - f
    im = canvas(320, 124)
    im.paste(grip(f), (0, 0))
    if f < 1:
        layer = canvas(320, 94)
        layer.paste(audio(), (16, 1 - round(f * 94)))
        im.paste(layer, (0, 30))
    if f > 0:
        h = round(94 * f)
        im.paste(
            banner(j if phase == "folded" else 0).crop((0, 0, 320, h)), (0, 124 - h)
        )
    return im


digits = [
    "75557",
    "26227",
    "71747",
    "71717",
    "55711",
    "74717",
    "74757",
    "71111",
    "75757",
    "75717",
]


def number(im, x, y, num):
    b, _p, _l = ink(im)
    code = str(num)
    for j, ch in enumerate(code):
        for v, k in enumerate(digits[int(ch)]):
            for u in range(3):
                if int(k) & (4 >> u):
                    b(W, x - len(code) * 8 + j * 16 + u * 4 - 6, y - 10 + v * 4, 4, 4)
    for i, z in enumerate([7, 4, 7, 1, 7]):
        for u in range(3):
            if z & (4 >> u):
                b(G, x + 8 * len(code) + u * 2 - 3, y + i * 2, 2, 2)


def timer():
    im = canvas(320, 480)
    b, p, _l = ink(im)
    mark = canvas(160, 56)
    rain(mark, 0.375, 160, 56, 24)
    operator(mark, 80, 4, 0.5)
    im.paste(zoom(mark), (0, 0))
    b(S, 15, 111, 290, 2)
    b(J, 124, 111, 72, 2)
    for n, (x, y, r, z) in zip(TIMES, TILES):
        c = E if n else R
        p(
            c,
            x + 6,
            y,
            r - 6,
            y,
            r,
            y + 6,
            r,
            z - 6,
            r - 6,
            z,
            x + 6,
            z,
            x,
            z - 6,
            x,
            y + 6,
        )
        b(D, x + 2, y + 6, r - x - 3, z - y - 11)
        b(D, x + 6, y + 2, r - x - 11, z - y - 5)
        b(G if n else A, x + 8, y, 22, 2)
        if n:
            number(im, (x + r) // 2, y + 26, n)
        else:
            watch(im, (x + r) // 2, y + 26, W, True)
    watch(im, 87, 391, A)
    b(S, 110, 390, 80, 2)
    b(J, 114, 389, 22, 3)
    for i, z in enumerate([7, 4, 7, 1, 7]):
        for u in range(3):
            if z & (4 >> u):
                b(G, 247 + u * 2, 387 + i * 2, 2, 2)
    b(M, 16, 421, 288, 47)
    b(D, 18, 423, 284, 43)
    b(G, 126, 421, 68, 2)
    p(
        G,
        148,
        442,
        160,
        432,
        172,
        442,
        169,
        442,
        169,
        454,
        163,
        454,
        163,
        446,
        157,
        446,
        157,
        454,
        151,
        454,
        151,
        442,
    )
    ImageDraw.Draw(im).line(
        (133, 437, 133, 449, 110, 449, 116, 443, 110, 449, 116, 455), fill=C, width=2
    )
    return im


def skyline(im, t, base=140):
    b, _p, _l = ink(im)
    for i in range(12):
        b((3, 10 + 2 * i, 17 + 2 * i), 0, base - 120 + i * 10, 160, 10)
    # Sunset with a scan-line cutout.
    for y in range(-27, 28):
        u = round((27**2 - y * y) ** 0.5)
        if y < 2 or y % 4:
            b([P, V, F][(y + 27) // 19], 111 - u, base - 73 + y, 2 * u + 1, 1)
    for k in range(2):
        for i in range(-1, 16):
            x = i * 13 + round((k + 1) * 1.5 * sin(t * tau))
            h = 15 + (37 * i + 17 * k) % 52
            y = base - h + 10 * k
            b([M, S][k], x, y, 11, h)
            b([S, D][k], x + 7, y + 2, 5, h)
            b([E, M][k], x + 1, y - 1, 3, 1)
            b(M, x + 4, y - 6, 1, 7)
            if i % 3 == 0:
                b(A, x + 4, y - 7, 1, 1)
            for row in range(h // 5):
                if (row * i) % 4:
                    b([E, V, J, F][(i + row) % 4], x + 1, y + 3 + 4 * row, 4, 1)
                if row % 2:
                    b(M, x + 9, y + 3 + 4 * row, 1, 2)
    b(B, 0, base, 160, 50)


def city(j):
    t = j / 32
    theta = t * tau
    im = canvas(160, 240, B)
    b, p, l = ink(im)
    skyline(im, t, 132)
    rain(im, t, 160, 150, 19)
    # Window mullions, skyline and shaded interior
    for x in (9, 46, 146):
        b(B, x, 0, 4, 132)
        b(S, x, 0, 1, 132)
    b(S, 0, 16, 160, 2)
    b(B, 0, 18, 160, 4)
    for i in range(5):
        b(M, 0, i * 3, 160, 1)
    b(E, 0, 131, 160, 2)
    b(D, 0, 133, 160, 3)
    for i in range(6):
        y = 142 + i * 9
        b(S, 0, y, 160, 1)
        l(S, 80, y, 0, y + i * 4)
    # Side screens with moving diagnostics
    for side in (0, 1):
        x = 4 if not side else 119
        y = 91 + side * 8
        b(M, x + 12, y + 35, 5, 16)
        b(S, x + 1, y + 51, 28, 2)
        b(M, x, y, 36, 39)
        b(B, x + 1, y + 1, 34, 37)
        b(S, x + 2, y + 2, 32, 5)
        for a in range(3):
            b([A, G, V][a], x + 3 + 3 * a, y + 3, 2, 2)
        for row in range(7):
            n = (row + int(16 * t)) % 8
            b([J, E, M][n % 3], x + 4, y + 10 + row * 3, 4 + n, 1)
            b([E, V][row % 2], x + 17, y + 10 + row * 3, 3 + 11 - n, 1)
        b(G, x + 4, y + 32, round(8 + 4 * sin(theta)), 2)
    # Desk with isometric receding edges
    p(S, 0, 155, 159, 155, 159, 194, 0, 194)
    for i in range(-5, 6):
        l(M, 80 + i * 16, 155, 80 + i * 27, 194)
    for y in [157, 163, 172, 186]:
        b(M, 0, y, 160, 1)
    b(E, 0, 194, 160, 1)
    b(S, 0, 195, 160, 4)
    # Hood and hat, visor, tapping hands
    actor = canvas(80, 52, "#010101")
    operator(actor, 40, 3, t)
    actor = zoom(actor)
    im.paste(
        actor,
        (0, 62 + round(2 * sin(theta))),
        actor.convert("L").point(lambda v: 0 if v == 1 else 255),
    )
    for x, s in [(10, 1), (150, -1)]:
        p(D, x, 154, x + s * 21, 136, x + s * 28, 155, x + s * 13, 165, x, 163)
        p(M, x, 154, x + s * 21, 136, x + s * 17, 146, x + s * 5, 160)
        l(E, x, 154, x + s * 18, 136)
        for i in range(4):
            y = 158 + round(1.8 * sin(4 * theta + i + s))
            b(J if i == 0 else E, x + s * (20 + i * 3), y, 3, 6)
    # Laptop and glowing terminal prompt
    p(B, 35, 133, 125, 133, 116, 177, 44, 177)
    p(M, 37, 134, 123, 134, 115, 175, 45, 175)
    p(D, 39, 136, 121, 136, 113, 173, 47, 173)
    b(E, 41, 134, 78, 1)
    b(G, 41, 134, 18, 1)
    p(S, 40, 137, 109, 137, 46, 151)
    l(G, 70, 149, 76, 155, 70, 161)
    l(G, 69, 149, 75, 155, 69, 161)
    if j % 16 < 11:
        b(W, 79, 159, 10, 2)
    b(B, 39, 176, 82, 4)
    b(M, 40, 176, 80, 2)
    b(G, 95, 177, 12, 1)
    b(A, 109, 177, 3, 1)
    # Coffee and steam
    b(D, 128, 162, 16, 19)
    b(M, 130, 163, 13, 17)
    b(C, 129, 162, 15, 2)
    b(A, 134, 169, 4, 5)
    l(E, 144, 166, 148, 166, 148, 174, 144, 174)
    for i in range(3):
        z = (j // 2 + i * 5) % 16
        b([E, M, S][z // 6], 134 + round(2 * sin(theta * 2 + i)), 159 - z, 3, 2)
    for i in range(3):
        b([J, E, M][i], 12 + 4 * i, 202, 2, 2)
        b([J, E, M][i], 146 - 4 * i, 202, 2, 2)
    logo(im, 45, 207, 2, 28 + round(t * 104))
    b(M, 47, 228, 66, 1)
    b(G, 50 + round(28 * (1 - cos(theta))), 227, 6, 2)
    return zoom(im)


def boot(j):
    im = canvas(160, 240)
    b, _p, _l = ink(im)
    t = j / 76
    rain(im, t, 160, 182, 13)
    h = max(1, round(55 * min(1, j / 17)))
    a = canvas(80, 55)
    operator(a, 40, 3, t)
    im.paste(zoom(a).crop((0, 0, 160, 2 * h)), (0, 46))
    if j > 12:
        logo(im, 45, 167, 2, round((j - 12) * 2))
    b(S, 42, 196, 76, 2)
    b(G, 42, 196, j + 1, 2)
    if j < 12:
        b(G, 0, 44 + h * 2, 160, 1)
    return zoom(im)


def globe(j):
    im = canvas(200, 113)
    b, _p, _l = ink(im)
    t = j / 50
    for i in range(13):
        a = round(70 * sin(i * tau / 13 + t * tau))
        z = round(15 * cos(i * tau / 13 + t * tau))
        b(E if z < 0 else G, 100 + a, 55 + z, 2, 2)
    for i in range(15):
        ang = tau * i / 15
        b(M, 99 + round(47 * sin(ang)), 55 + round(47 * cos(ang)), 2, 2)
    for v in range(-7, 8):
        y = round(40 * sin(v * tau / 32))
        r = round(40 * cos(v * tau / 32))
        for u in range(28):
            a = tau * (u / 28 + t)
            x = round(r * sin(a))
            z = cos(a)
            if z < 0 and (u + v) % 2:
                continue
            col = [S, M, E, J, G][min(4, round(2 + z * 2))]
            b(col, 99 + x, 55 + y, 2, 2)
            if z > 0 and (u + 2 * v) % 7 == 0:
                b(W, 99 + x, 55 + y, 3, 2)
    return im
