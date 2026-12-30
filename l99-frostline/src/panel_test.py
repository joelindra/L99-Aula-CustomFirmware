"""Independent record-level checks. No MCU emulation, Windows updater launch or hardware access."""

import json
import struct
import zipfile

import numpy as np
import panel_build as c
from native_art import rgb565, unpack565
from PIL import Image
from scene import lake
from verify_native import crc_reference, decode_lt, rgba

unpack = struct.unpack_from
check = c.require


def readseq(d, i):
    table = unpack("<I", d, 40)[0]
    p, count = unpack("<II", d, table + 8 * i)
    start = p + 16 * count
    out = []
    for j in range(count):
        off, extra, w, h, n = unpack("<IIHHI", d, p + 16 * j)
        size = n & 0xFFFFFF
        check(
            off == start and not extra and size > 0 and off + size <= 0x5C008E,
            "Frame bounds",
        )
        raw = d[off : off + size]
        if n >> 24 == 3:
            x = decode_lt(raw, w, h)
        elif n >> 24 == 0:
            x = np.frombuffer(raw, "<u2").reshape(h, w)
        else:
            check(n >> 24 == 2 and len(raw) == 2 * w * h, "Invalid frame")
            x = np.frombuffer(raw, "<u2").reshape(h, w)
        out.append(x)
        start += size
    return out, p, start


def parse(d, page, touch=False):
    table = unpack("<I", d, 8)[0]
    offset, n = unpack("<IH", d, table + 12 * page + 6 * int(touch))
    check(
        offset >= table + 12 * unpack("<I", d, 12)[0] and offset + n <= len(d),
        "Table bounds",
    )
    result = []
    raw = memoryview(d)[offset : offset + n]
    while len(raw):
        hdr = 3 if touch else 5
        size = hdr + raw[hdr - 1]
        check(hdr <= size <= len(raw), "Widget bounds")
        result.append(bytes(raw[:size]))
        raw = raw[size:]
    return result


def rect(r):
    return unpack("<4H", r, 3)


def target(r):
    return unpack("<H", r, 17 if r[0] == 1 else 15)[0]


def writes(r, offset):
    return [(k, v) for k, v in struct.iter_unpack("<HH", r[offset:]) if k != 65535]


class Model:
    def __init__(self, d):
        self.d = d
        self.page = 1
        self.reg = {i: unpack(">H", d, 0x11DD0 + i * 2)[0] for i in range(0x380, 0x386)}

    def update(self, changes):
        for k, v in changes:
            if k == 0x7000:
                self.page = v
            else:
                check(k in self.reg, "Unexpected RAM write")
                self.reg[k] = v

    def tap(self, x, y):
        for r in parse(self.d, self.page, True):
            l, t, a, b = rect(r)
            if l <= x <= a and t <= y <= b:
                if r[0] == 11:
                    self.update(writes(r, 17))
                if target(r) != 65535:
                    self.page = target(r)
                return r
        return None

    def finish(self):
        item = next(r for r in parse(self.d, self.page) if r[0] == 5)
        reg = unpack("<H", item, 5)[0]
        check(self.reg[reg] == unpack("<H", item, 24)[0] and item[23] == 3, "Play once")
        self.update(writes(item, 26))

    def wait(self, seconds):
        for r in parse(self.d, self.page):
            if r[0] != 16:
                continue
            preset, count, enable = unpack("<3H", r, 5)
            check(r[17:21] == bytes([0, 1, 0, 0]), "Timer mode")
            if self.reg[enable] == 1:
                self.reg[count] += seconds
                if self.reg[count] >= self.reg[preset]:
                    self.reg[enable] = 0
                    self.update(writes(r, 21))


def exercise(d):
    for p in (1, 30, 31, 32, 33, 34):
        map_ = np.zeros((480, 320), np.uint8)
        for r in parse(d, p, True):
            l, t, x, y = rect(r)
            check(0 <= l <= x < 320 and 0 <= t <= y < 480, "Touch bounds")
            map_[t : y + 1, l : x + 1] += 1
            check(target(r) in [*range(35), 65535], "Bad target")
        check(map_.max() == 1, "Overlapping buttons")
        for r in parse(d, p):
            if r[0] == 5:
                reg, x, y, w, h, i = unpack("<6H", r, 5)
                check(
                    (
                        x + w <= 320
                        and y + h <= 480
                        and r[17] == 1
                        and r[18] > 0
                        and i < 8
                    ),
                    "Clip",
                )
                seq = unpack("<I", d, 40)[0]
                p0, n = unpack("<II", d, seq + i * 8)
                check(
                    all(unpack("<HH", d, p0 + 16 * f + 8) == (w, h) for f in range(n)),
                    "Wrong size",
                )
                if i in (4, 6):
                    check(n * r[18] == 40, "Transition length")
                else:
                    check(reg == 0x380 and r[23] == 32 and not writes(r, 26), "Loop")
    for idx, seconds in enumerate((0, 5, 10, 15, 30, 60, 120, 300)):
        m = Model(d)
        check(m.reg[0x383] == 10, "Default timer")
        m.tap(262, 368)
        check(m.page == 33, "Timer button")
        m.tap(80 + 148 * (idx % 2), 150 + 62 * (idx // 2))
        check(m.reg[0x383] == seconds and m.reg[0x385] == bool(seconds), "Delay")
        m.tap(160, 445)
        check(m.page == 1, "Back")
        for rep in range(3):
            m.tap(160, 366)
            check(m.page == 30 and m.reg[0x384] == 0, "Fold")
            for x in (60, 126, 193, 260):
                check(not m.tap(x, 419), "Early fold tap")
            m.finish()
            check(m.page == 31, "Folded")
            if seconds:
                m.wait(seconds - 1)
                check(m.page == 31, "Too early")
                m.wait(1)
                check(m.page == 34, "Timeout")
                m.tap(125, 420)
                check(m.page == 31 and m.reg[0x384] == 0, "Wake only")
                m.wait(1)
                check(m.page == 31, "Latching")
            else:
                m.wait(86400)
                check(m.page == 31, "Off")
            m.tap(159, 367 if rep == 1 else 441)
            check(m.page == 32, "Expand")
            for x in (60, 126, 193, 260):
                check(not m.tap(x, 419), "Early expand tap")
            m.finish()
            check(m.page == 1, "Home")
        for x, v in [(60, 34), (126, 35), (193, 36), (260, 0xF120)]:
            m = Model(d)
            check(unpack("<H", m.tap(x, 420), 11)[0] == v, "Button mapping")
    for x, y in [(100, 352), (216, 381), (160, 366)]:
        m = Model(d)
        m.tap(x, y)
        check(m.page == 30, "Hitbox")
    for x, y in [(99, 352), (217, 381), (160, 351), (160, 382)]:
        m = Model(d)
        check(m.tap(x, y) is None, "Guard area")
    for x in (60, 126, 193, 260):
        m = Model(d)
        m.tap(161, 364)
        m.finish()
        m.tap(x, 420)
        check(m.page == 32, "Folded button leak")
    m = Model(d)
    m.tap(159, 367)
    m.finish()
    m.tap(262, 368)
    check(m.page == 33, "Folded timer")


def render(d, seq, settings):
    im = Image.new("RGB", (320, 480), "#060f26")

    def icon(k, x, y):
        o, w, h, n, fmt = c.base.slot(d, k, 0)
        check(fmt == 2 and x + w <= 320 and y + h <= 480, "Icon")
        obj = rgba(d[o : o + n], w, h)
        im.paste(obj, (x, y), obj)

    for k, x, y in [
        (0, 19, 80),
        (7, 84, 10),
        (9, 109, 10),
        (5, 135, 10),
        (3, 160, 10),
        (1, 186, 10),
        (21, 256, 14),
        (18, 277, 11),
    ]:
        icon(k, x, y)
    for text, x in [("09:41", 10), ("86", 232)]:
        for ch in text:
            k = 40 if ch == ":" else 30 + int(ch)
            icon(k, x, 11)
            x += c.base.slot(d, k, 0)[1]

    def image(x):
        return Image.fromarray(unpack565(x))

    def paste(x):
        screen = im.copy()
        screen.paste(image(x), (0, 352))
        return screen

    opened = paste(seq[3][0])
    im = opened
    icon(560, 16, 383)
    opened.save(c.BUILD / "Home-EN.png")
    im = Image.new("RGB", (320, 480), "#060f26")
    im.paste(opened.crop((0, 0, 320, 352)))
    folded = [paste(f) for f in seq[5]]
    folded[3].save(c.BUILD / "Folded-EN.png")
    anim = [opened] + [paste(f) for f in seq[4]] + folded + [paste(f) for f in seq[6]]
    anim[0].save(
        c.BUILD / "Panel.gif",
        save_all=True,
        append_images=anim[1:],
        duration=[1300] + [50] * 8 + [100] * 32 + [50] * 8,
        loop=0,
        disposal=1,
        optimize=False,
    )
    # Browser sprites use the frame order from the display tables.
    strip = Image.new("RGB", (320, 124 * 48))
    for idx, raw in enumerate(seq[4] + seq[5] + seq[6]):
        strip.paste(image(raw), (0, 124 * idx))
    strip.save(c.BUILD / "Strips.png")
    digits = Image.new("RGB", (110, 17), "#060f26")
    for idx in range(10):
        o, w, h, n, fmt = c.base.slot(d, 30 + idx, 0)
        check((w, h, fmt) == (11, 17, 2), "Timer glyph")
        symbol = rgba(d[o : o + n], w, h)
        digits.paste(symbol, (11 * idx, 0), symbol)
    digits.save(c.BUILD / "Digits.png")
    lake_frames = [image(x) for x in seq[7]]
    lake = Image.new("RGB", (320, 480 * len(lake_frames)))
    for idx, frame in enumerate(lake_frames):
        lake.paste(frame, (0, 480 * idx))
    lake.save(c.BUILD / "Lake.png")
    lake_frames[0].save(
        c.BUILD / "Lake.gif",
        save_all=True,
        append_images=lake_frames[1:],
        duration=100,
        loop=0,
        optimize=False,
    )
    im = image(settings)
    for i, k in enumerate([30, 31, 30]):
        icon(k, 209 + 11 * i, 382)
    im.save(c.BUILD / "Timer.png")


def validate(exe, report, preview=False):
    check(c.base.sha(exe) == report["exe_sha256"], "Wrong EXE")
    old = c.previous()
    check(len(exe) == len(old) == 194946048, "Length")
    end = 0
    seen = set()
    for index, u in enumerate((0, 95485952, 106190316, 116894680)):
        off = 66965940 + u
        check(exe[end:off] == old[end:off], "Outside banks")
        end = off + 10704364
        d = exe[off:end]
        ref = old[off:end]
        check(
            c.base.check_header(d) == report["crc"][index],
            "Bank checksum",
        )
        digest = c.base.sha(d)
        if digest in seen:
            continue
        seen.add(digest)
        check(crc_reference(d) == unpack("<I", d, 376)[0], "CRC")
        last = 0
        for lo, hi in [
            (12, 16),
            (32, 48),
            (376, 384),
            (0x124D0, 0x124DC),
            (0x21DD0, 0x21DD0 + 420),
            (0x34551C, 0x5C008E + 360),
        ]:
            check(d[last:lo] == ref[last:lo], ("Unexpected change", hex(last)))
            last = hi
        check(d[last:] == ref[last:], "Static data")
        check(unpack("<II", d, 8) == (0x21DD0, 35), "Pages")
        bg, count, anim, n = unpack("<4I", d, 32)
        check((bg, count, anim, n) == (0x5C008E - 60, 35, 0x34551C, 8), "Index")
        check(d[bg : bg + 360] == ref[0x5C008E : 0x5C008E + 360], "Background index")
        for p in range(30):
            for t in (False, True):
                a = parse(d, p, t)
                b = parse(ref, p, t)
                check(
                    a[: len(b)] == b and (p == 1 or len(a) == len(b)),
                    "Legacy widget changed",
                )
        check(parse(d, 31, True)[:10] == parse(d, 1, True)[:10], "Shortcuts")
        seq = []
        nextpos = anim + 64
        for i in range(8):
            frames, start, nextend = readseq(d, i)
            check(
                start == nextpos and len(frames) == report["frame_counts"][i],
                "Animation table",
            )
            nextpos = nextend
            if i < 3:
                stock = readseq(ref, i)[0]
                check(
                    len(stock) == len(frames)
                    and all(np.array_equal(x, y) for x, y in zip(frames, stock)),
                    "Stock animation pixels",
                )
            if i == 7 and report["media_hash"] == "lake":
                check(
                    len(frames) == 32
                    and all(
                        np.array_equal(x.ravel(), rgb565(lake(j)))
                        for j, x in enumerate(frames)
                    ),
                    "Scene",
                )
            seq.append(frames)
        po, w, h, t = unpack("<IHHI", d, bg + 33 * 12)
        check(po >= nextpos and (w, h, t >> 24) == (320, 480, 3), "Settings")
        nextpos = po + (t & 0xFFFFFF)
        settings = decode_lt(d[po:nextpos], w, h)
        for p in (0, 1, 30, 31, 32, 33, 34):
            for touch in (0, 1):
                loc, num = unpack("<IH", d, 0x21DD0 + p * 12 + touch * 6)
                check(nextpos <= loc < loc + num <= bg, "Relocated page")
                nextpos = loc + num
        exercise(d)
        if preview and not u:
            render(d, seq, settings)
    check(len(seen) == 2 and exe[end:] == old[end:], "Trailing data")
    print(
        "PASS: all 4 banks, 134 original animation frames, all 8 delays, 24 cycles per layout, hitboxes and transition guards."
    )


if __name__ == "__main__":
    archive = c.BUILD / (c.TITLE + ".zip")
    if not archive.is_file():
        raise SystemExit(
            "Build Frostline first with python l99-frostline/src/panel_build.py"
        )
    with zipfile.ZipFile(archive) as z:
        check(z.testzip() is None, "ZIP readback")
        data = z.read(c.TITLE + ".exe")
        check(
            c.base.sha(data) == z.read(c.TITLE + ".sha256").decode().split()[0],
            "Digest",
        )
    validate(
        data,
        json.loads((c.ROOT / "docs" / "verification.json").read_text(encoding="utf8")),
    )
