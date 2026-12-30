"""Offline display-resource compiler, specific to the owner's previously validated V2.3 archive."""

import json
import struct
import zipfile
from pathlib import Path

import build_native as base
import numpy as np
from graphics import TILES, TIMES, encode, grip, lt, panel, screens, settings
from scene import lake
from verify_native import rgba

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
TITLE = "Frostline-L99-Panel-R2-LAB"
INPUT_HASH = "b387ba632e06242261398e4b7da3ab5498839f0565f59ea376f26cc3175d19db"
SOURCE = None
PAGES = 0x21DD0
RAM = 0x11DD0
ANIM = 0x34551C
BG = 0x5C008E
NEW_BG = BG - 60
LOOP, IN, OUT, PRESET, COUNT, ENABLE = range(0x380, 0x386)
GOTO = 0x7000
DURATION = 10
require = base.require
pack = struct.pack
read = struct.unpack_from
put = struct.pack_into


def previous():
    r1 = base.D / (base.NAME + ".zip")
    require(
        r1.is_file() and base.INPUT.is_file(),
        "Missing AULA V2.3 or R1. See inputs/README.md.",
    )
    require(
        base.sha(r1.read_bytes())
        == "49ca8a5094b8208479b74d5d3a3412766eb9bb19e818eecd47e9c2a825772409",
        "Unexpected R1 archive",
    )
    with zipfile.ZipFile(r1) as z:
        exe = z.read(base.NAME + ".exe")
    require(base.sha(exe) == INPUT_HASH, "Different base theme")
    orig = base.source()
    l, r = base.flash_bounds(exe)
    require(exe[:l] == orig[:l] and exe[r:] == orig[r:], "Unexpected code changes")
    return exe


def records(bank, page, controls=False):
    p, n = read("<IH", bank, PAGES + 12 * page + 6 * int(controls))
    i = 2 if controls else 4
    end = p + n
    res = []
    while p < end:
        length = bank[p + i] + 1 + i
        res.append(bank[p : p + length])
        p += length
    require(p == end, "Bad length")
    return res


def button(area, page):
    return pack("<BBB8H", 1, 128, 16, *area, 32, 65535, 65535, page)


def actions(pairs):
    require(len(pairs) <= 8, "Too many register pairs")
    return b"".join(pack("<HH", x, y) for x, y in pairs) + b"\xff" * (
        4 * (8 - len(pairs))
    )


def multi(rect, pairs, target=65535):
    # Same pageGoto field as the date and time screen's Back button.
    return (
        pack("<BBB4H", 11, 128, 46, *rect)
        + b"\xff" * 4
        + pack("<H", target)
        + actions(pairs)
    )


def gif(number, delay, reg=LOOP, end=None):
    mode = 3 if end else 32
    rect = (
        (0, 0, 320, 480) if number == 7 else (0, 352, 320, 30 if number == 3 else 124)
    )
    return pack(
        "<BBHB6HBBHHBH",
        5,
        0,
        65535,
        53,
        reg,
        *rect,
        number,
        1,
        delay,
        10,
        100,
        mode,
        11,
    ) + actions(end or [])


def timer():
    # Local incrementing counter. Hidden. Leaves alarm registers 9..14 untouched.
    return pack(
        "<BBHB6H4B", 16, 0, 65535, 48, PRESET, COUNT, ENABLE, 0, 0, 50, 0, 1, 0, 0
    ) + actions([(GOTO, 34)])


def pages(d, pace):
    orig = records(d, 1)
    keys = records(d, 1, True)
    require(
        len(orig) == 11 and len(keys) == 14 and read("<H", orig[-1], 11)[0] == 560,
        "Unexpected home",
    )
    top = orig[:-1]
    timer_key = button((218, 352, 311, 381), 33)
    cancel = button((0, 0, 319, 60), 1)
    close = multi((100, 352, 216, 381), [(IN, 11), (COUNT, 0)], 30)
    expand = multi((100, 352, 216, 381), [(OUT, 11)], 32)
    strip = multi((0, 382, 319, 479), [(OUT, 11)], 32)
    # Graphic Number Display based on register 6 on the stock header.
    digits = bytearray(next(v for v in orig if v[0] == 4))
    put("<H", digits, 5, PRESET)
    put("<HH", digits, 8, 209, 382)
    choices = [
        multi(rect, [(PRESET, n), (COUNT, 0), (ENABLE, int(bool(n)))])
        for rect, n in zip(TILES, TIMES)
    ]
    return {
        0: (records(d, 0), records(d, 0, True)),
        1: (orig + [gif(3, 80)], keys + [close, timer_key]),
        30: (top + [gif(4, 5, IN, [(COUNT, 0), (GOTO, 31)])], [cancel]),
        31: (top + [gif(5, 10), timer()], keys[:10] + [expand, timer_key, strip]),
        32: (top + [gif(6, 5, OUT, [(GOTO, 1)])], [cancel]),
        33: ([bytes(digits)], choices + [button((12, 414, 307, 474), 1)]),
        34: ([gif(7, pace)], [multi((0, 0, 319, 479), [(COUNT, 0), (ENABLE, 1)], 31)]),
    }


def sequences(d):
    result = []
    for idx in range(3):
        p, n = read("<II", d, ANIM + 8 * idx)
        seq = []
        for j in range(n):
            pos, unused, w, h, t = read("<IIHHI", d, p + 16 * j)
            require(unused == 0, "Reserved bits")
            data = d[pos : pos + (t & 0xFFFFFF)]
            if idx == 2:
                require((w, h, t >> 24) == (200, 113, 0), "Unexpected frame")
                data = lt(np.frombuffer(data, "<u2"), w, h)
            seq.append((w, h, 3 if idx == 2 else t >> 24, data))
        result.append(seq)
    p, w, h, n, k = base.slot(d, 560, 0)
    require((w, h, k, n) == (287, 67, 2, 38458), "Unexpected volume bar")
    key_im = rgba(d[p : p + n], w, h)
    tiles = [(320, 30, 3, encode(grip(0))) for _ in range(2)]
    result.append(tiles)
    for name, count in [("fold", 8), ("folded", 32), ("expand", 8)]:
        result.append(
            [(320, 124, 3, encode(panel(key_im, j, name))) for j in range(count)]
        )
    return result


def align(n):
    return (n + 3) & ~3


def cost(seq):
    return 16 * len(seq) + sum(len(v[3]) for v in seq)


def make_resources(d, gif_path):
    seq = sequences(d)
    art = encode(settings())
    reserve = len(art) + 8 * 8 + sum(cost(s) for s in seq)
    reserve += sum(sum(map(len, draw + touch)) for draw, touch in pages(d, 1).values())
    if gif_path is None:
        ids = list(range(32))
        slides = [encode(lake(j)) for j in ids]
        delay = 10
    else:
        slides, delay, ids = screens(gif_path, NEW_BG - ANIM - reserve - 160)
    seq.append([(320, 480, 3, p) for p in slides])
    data = bytearray(NEW_BG - ANIM)
    cursor = 8 * len(seq)
    for i, s in enumerate(seq):
        put("<II", data, i * 8, ANIM + cursor, len(s))
        table = cursor
        cursor += 16 * len(s)
        for j, (w, h, k, blob) in enumerate(s):
            put(
                "<IIHHI",
                data,
                table + 16 * j,
                ANIM + cursor,
                0,
                w,
                h,
                len(blob) | (k << 24),
            )
            data[cursor : cursor + len(blob)] = blob
            cursor += len(blob)
    cursor = align(cursor)
    setting_pos = ANIM + cursor
    data[cursor : cursor + len(art)] = art
    cursor = align(cursor + len(art))
    newpages = pages(d, delay)
    table = bytearray(d[PAGES : PAGES + 30 * 12] + bytes(60))
    for idx, (draw, touch) in newpages.items():
        for sub, items in enumerate((draw, touch)):
            sb = b"".join(items)
            put("<IH", table, 12 * idx + 6 * sub, ANIM + cursor, len(sb))
            data[cursor : cursor + len(sb)] = sb
            cursor = align(cursor + len(sb))
    require(cursor <= len(data) == NEW_BG - ANIM, "Out of space")
    backgrounds = bytearray(d[BG : BG + 360])
    for idx in range(30, 35):
        if idx == 33:
            backgrounds += pack("<IHHI", setting_pos, 320, 480, len(art) | (3 << 24))
        else:
            backgrounds += d[BG + 12 : BG + 24]
    require(NEW_BG + len(backgrounds) == BG + 360, "Background count")
    return (table, data + backgrounds), {
        "free_bytes": len(data) - cursor,
        "gif_frame_ids": ids,
        "gif_interval_ms": 10 * delay,
        "frame_counts": [len(s) for s in seq],
    }


def rewrite(d, resources):
    base.check_header(d)
    require(
        read("<II", d, 8) == (PAGES, 30) and read("<4I", d, 32) == (BG, 30, ANIM, 3),
        "Bank metadata",
    )
    require(
        d[RAM + LOOP * 2 : RAM + LOOP * 2 + 12] == bytes(12),
        "RAM initialization overlaps existing values",
    )
    table, data = resources
    s = bytearray(d)
    put("<I", s, 12, 35)
    put("<4I", s, 32, NEW_BG, 35, ANIM, 8)
    put(">6H", s, RAM + LOOP * 2, 10, 11, 11, DURATION, 0, 1)
    s[PAGES : PAGES + len(table)] = table
    s[ANIM : BG + 360] = data
    c = base.ui_crc(s)
    put("<II", s, 376, c, c ^ 0xFFFFFFFF)
    base.check_header(s)
    return bytes(s)


def compile_panel(src=SOURCE):
    exe = previous()
    start, end = base.flash_bounds(exe)
    require(
        start + base.BLOCKS[-1] + base.LENGTH == end, "Unexpected resource boundary"
    )
    out = bytearray(exe)
    reference = exe[start : start + base.LENGTH]
    resources, report = make_resources(reference, src)
    report.update(
        status="LAB / offline build",
        input_exe=base.sha(exe),
        media_hash=base.sha(src.read_bytes()) if src else "lake",
        crc=[],
    )
    for addr in base.BLOCKS:
        p = start + addr
        bank = exe[p : p + base.LENGTH]
        require(
            bank[0x11DD0 : BG + 360] == reference[0x11DD0 : BG + 360], "Layout mismatch"
        )
        alt = rewrite(bank, resources)
        out[p : p + base.LENGTH] = alt
        report["crc"].append(base.check_header(alt))
    require(len(exe) == len(out), "Package length")
    report["exe_sha256"] = base.sha(out)
    return bytes(out), report


if __name__ == "__main__":
    from panel_test import validate

    BUILD.mkdir(exist_ok=True)
    out, report = compile_panel()
    print(report, flush=True)
    require(
        report["exe_sha256"]
        == json.loads((ROOT / "docs" / "verification.json").read_text(encoding="utf8"))[
            "exe_sha256"
        ],
        "EXE differs from tested Frostline R2. Check inputs, fonts and dependencies.",
    )
    validate(out, report, True)
    (BUILD / "verification.json").write_text(
        json.dumps(report, indent=2), encoding="utf8"
    )
    guide = ROOT / "docs" / "READ-FIRST.md"
    require(guide.is_file(), "Missing package guide")
    # Reproduce the original ZIP metadata and normalize the guide across checkouts.
    target = BUILD / (TITLE + ".zip")
    tmp = target.with_suffix(".zip.part")
    with zipfile.ZipFile(tmp, "w") as z:
        for name, payload, second, attrs in [
            (
                "READ-FIRST.txt",
                guide.read_text(encoding="utf8").rstrip("\n").encode() + b"\r\n",
                34,
                0o100666 << 16,
            ),
            (
                TITLE + ".sha256",
                report["exe_sha256"] + "  " + TITLE + ".exe\n",
                46,
                0o600 << 16,
            ),
            (TITLE + ".exe", out, 46, 0o600 << 16),
        ]:
            info = zipfile.ZipInfo(name, (2026, 12, 31, 2, 38, second))
            info.create_system = 0
            info.external_attr = attrs
            z.writestr(
                info, payload, compress_type=zipfile.ZIP_DEFLATED, compresslevel=6
            )
    with zipfile.ZipFile(tmp) as z:
        require(z.testzip() is None and z.read(TITLE + ".exe") == out, "ZIP readback")
    tmp.replace(target)
    print("ZIP SHA-256", base.sha(target.read_bytes()))
