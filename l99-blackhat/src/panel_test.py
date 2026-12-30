"""Independent record-level checks. No MCU emulation, Windows updater launch or hardware access."""

import struct

import numpy as np
from build_native import require as check
from verify_native import decode_lt

unpack = struct.unpack_from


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
