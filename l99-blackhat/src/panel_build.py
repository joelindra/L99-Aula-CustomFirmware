"""Generate the R2 page and touch records using the original L99 V2.3 data."""

import struct

import build_native as base
from graphics import TILES, TIMES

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


def align(n):
    return (n + 3) & ~3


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


# The tested R2 layout places all added records after the sprite data.
EVENTS = 0x5A4998
EVENTS_SHA256 = "e28b6b97469b2acc99a4ee5a3e8131f9716e41d7700f0781b6c02d46044c237c"


def layout(stock):
    """Make the page layout in memory. The final 8 animations are filled by Blackhat."""
    data = bytearray(NEW_BG - ANIM)
    table = bytearray(stock[PAGES : PAGES + 360] + bytes(60))
    cursor = EVENTS - ANIM
    for page, views in pages(stock, 10).items():
        for kind, records_on_page in enumerate(views):
            blob = b"".join(records_on_page)
            require(cursor + len(blob) <= len(data), "Event overflow")
            put("<IH", table, 12 * page + 6 * kind, ANIM + cursor, len(blob))
            data[cursor : cursor + len(blob)] = blob
            cursor = align(cursor + len(blob))
    require(
        base.sha(table + data[EVENTS - ANIM :]) == EVENTS_SHA256,
        "Unexpected R2 event data",
    )
    # Keep pages 0–29, then use the home background on the five new pages.
    # The generator replaces the entry for the timer menu with its own bitmap.
    backgrounds = stock[BG : BG + 360] + stock[BG + 12 : BG + 24] * 5
    return rewrite(stock, (table, data + backgrounds))
