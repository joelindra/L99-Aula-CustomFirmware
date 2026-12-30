"""Build and read back the bilingual Blackhat skin as data. Never launches an EXE."""

import argparse
import json
import struct
import zipfile
from pathlib import Path

import build_native as base
import numpy as np
import panel_build as r2
import pixel as art
from graphics import encode
from native_art import rgb565, unpack565
from panel_test import exercise, readseq
from PIL import Image
from verify_native import crc_reference, decode_lt, rgba

HERE = Path(__file__).resolve().parents[1]
TITLE = "Frostline-L99-Blackhat-R2-LAB"
BUILD = HERE / "build"
PRE = HERE / "previews"
ARCHIVE = BUILD / (TITLE + ".zip")
check = base.require
ANIM = r2.ANIM
BG = r2.NEW_BG
LIMIT = BG + 420
check(LIMIT == r2.BG + 360, "Background layout")
read = struct.unpack_from
put = struct.pack_into


def lut(argb):
    # Retain the native alpha, text shapes and distinct warm warning states.
    v = np.arange(65536, dtype=np.int32)
    if argb:
        r, g, b = [((v >> s) & 15) * 17 for s in (8, 4, 0)]
    else:
        r, g, b = [((v >> s) & m) * 255 // m for s, m in [(11, 31), (5, 63), (0, 31)]]
    hi = np.maximum(np.maximum(r, g), b)
    lo = np.minimum(np.minimum(r, g), b)
    y = (3 * r + 6 * g + b) // 10

    def curve(vals):
        return np.interp(y, [0, 34, 68, 110, 154, 208, 255], vals)

    rr = curve([0, 9, 16, 30, 51, 101, 219])
    gg = curve([0, 26, 52, 95, 164, 226, 255])
    bb = curve([0, 30, 57, 93, 133, 176, 234])
    sat = (hi - lo > 46) & (hi > 85)
    warm = sat & (r > g + 35) & (r > b + 10)
    purple = sat & (b > r + 20) & (b > g + 35)
    rr = np.where(warm, hi, np.where(purple, hi * 0.48, np.where(sat, hi * 0.10, rr)))
    gg = np.where(
        warm, hi * 0.61, np.where(purple, hi * 0.52, np.where(sat, hi * 0.82, gg))
    )
    bb = np.where(warm, hi * 0.23, np.where(purple, hi, np.where(sat, hi * 0.56, bb)))
    rr, gg, bb = [c.astype(np.int32) for c in (rr, gg, bb)]
    if argb:
        mapped = (v & 0xF000) | ((rr >> 4) << 8) | ((gg >> 4) << 4) | (bb >> 4)
        mapped = np.where(v < 4096, v, mapped)
    else:
        mapped = ((rr >> 3) << 11) | ((gg >> 2) << 5) | (bb >> 3)
    return mapped.astype("<u2")


LUT16 = lut(False)
LUT4 = lut(True)


def argb_bytes(im):
    a = np.asarray(im.convert("RGBA"), dtype="<u2") >> 4
    return (
        ((a[:, :, 3] << 12) | (a[:, :, 0] << 8) | (a[:, :, 1] << 4) | a[:, :, 2])
        .astype("<u2")
        .tobytes()
    )


def decode_palette(raw, w, h, paint=False):
    # LT uses 24-bit packet lengths and both indexed and run-length groups.
    tag, width, height, groups, kind, size = read("<2sHHBBI", raw, 0)
    check(
        (tag, width, height, kind) == (b"LT", w, h, 3) and 0 <= len(raw) - size <= 1,
        "LT dimensions",
    )
    cursor = 12 + groups * 516
    out = bytearray(raw)
    pixels = []
    for j in range(groups):
        idx = 12 + j * 516
        header = read("<I", raw, idx)[0]
        length = header & 0xFFFFFF
        mode = header >> 24
        check(mode in (0, 1) and cursor + length <= size, "LT packet")
        pal = np.frombuffer(raw, "<u2", 256, idx + 4)
        if paint:
            out[idx + 4 : idx + 516] = LUT16[pal].tobytes()
        data = np.frombuffer(raw, "u1", length, cursor)
        if mode:
            check(length % 2 == 0, "LT pairs")
            values = np.repeat(pal[data[1::2]], data[::2].astype("int32") + 1)
        else:
            values = pal[data]
        pixels.append(values)
        cursor += length
    check(cursor == size and sum(map(len, pixels)) == w * h, "LT length")
    return bytes(out) if paint else np.concatenate(pixels).reshape(h, w)


def slots(d, lang):
    a = {}
    for k in range(569):
        p, w, h, n, t = base.slot(d, k, lang)
        # Bank 2–4 slot 73 is a zero-dimensional record that also has type 3.
        is_lt = t == 3 and w > 0 and h > 0 and d[p : p + 2] == b"LT"
        if n and 0 < p <= len(d) - n and (is_lt or (t in (0, 2) and n == w * h * 2)):
            check(p >= 0x625FDC and w > 0 and h > 0, "Icon bounds")
            a[k] = (p, w, h, n, t)
    check(len(a) == 357, "Unexpected asset count")
    return a


# Preserve battery warnings, RGB effect swatches and graph keys with their real colors.
SEMANTIC = {*range(14, 21), *range(140, 193, 2), 315, 316, 2019}


def skin(original, k, spec):
    p, w, h, n, t = spec
    raw = original[p : p + n]
    if k in SEMANTIC:
        return raw
    if k == 0:
        check((w, h) in [(287, 272), (283, 271)] and t == 2, "Home size")
        return argb_bytes(art.home(rgba(raw, w, h)))
    if k == 560:
        check((w, h, t) == (287, 67, 2), "Audio size")
        return argb_bytes(art.audio())
    if t == 3:
        return decode_palette(raw, w, h, True)
    check(t in (0, 2), "Unsupported format")
    return (LUT4 if t == 2 else LUT16)[np.frombuffer(raw, "<u2")].tobytes()


def static_plan(stock):
    entries = {}
    languages = []
    for slot in (0, 1):
        table = slots(stock, slot)
        language = {287: "EN", 283: "ZH"}[table[0][1]]
        languages.append(language)
        for k, spec in table.items():
            p = spec[0]
            if p in entries:
                check(entries[p] == (k, spec), "Conflicting aliases")
            else:
                entries[p] = (k, spec)
    check(sorted(languages) == ["EN", "ZH"], "Missing locale")
    for k in range(2000, 2030):
        spec = base.slot(stock, k, 0)
        if spec[4] == 3:
            entries[spec[0]] = (k, spec)
    last = LIMIT
    for pos, (_, spec) in sorted(entries.items()):
        check(last <= pos and pos + spec[3] <= base.LENGTH, "Overlapping entries")
        last = pos + spec[3]
    return languages, entries


def spin(j):
    a = Image.new("RGBA", (28, 28))
    b, _, _ = art.ink(a)
    for i in range(8):
        k = (j - i) % 8
        x, y = [
            (12, 1),
            (20, 4),
            (23, 12),
            (20, 20),
            (12, 23),
            (4, 20),
            (1, 12),
            (4, 4),
        ][k]
        b([art.W, art.G, art.J, art.E, art.M, art.M, art.S, art.S][i], x, y, 4, 4)
    return a


def frame(i, j):
    if i == 0:
        return art.boot(j)
    if i == 1:
        return spin(j)
    if i == 2:
        return art.globe(j)
    if i == 3:
        return art.grip(0)
    if i == 7:
        return art.city(j)
    return art.lower(j, ["fold", "folded", "expand"][i - 4])


COUNTS = [76, 8, 50, 2, 8, 32, 8, 32]


def motion(ref):
    # Leave R2's page tables and event program byte-for-byte in place.
    pages = [
        read("<IH", ref, r2.PAGES + 12 * i + 6 * t) for i in range(35) for t in (0, 1)
    ]
    end = min(p for p, n in pages if n and p >= ANIM)
    check(
        ANIM < end < BG
        and all(p + n <= ANIM or (end <= p <= p + n <= BG) for p, n in pages if n),
        "Page boundary",
    )
    data = bytearray(end - ANIM)
    pos = 64
    for i, count in enumerate(COUNTS):
        put("<II", data, i * 8, pos + ANIM, count)
        table = pos
        pos += count * 16
        for j in range(count):
            im = frame(i, j)
            blob = argb_bytes(im) if i == 1 else encode(im)
            kind = 2 if i == 1 else 3
            put(
                "<IIHHI",
                data,
                table + 16 * j,
                pos + ANIM,
                0,
                *im.size,
                (kind << 24) | len(blob),
            )
            check(pos + len(blob) <= len(data), "Animation overflow")
            data[pos : pos + len(blob)] = blob
            pos += len(blob)
    pos = r2.align(pos)
    blob = encode(art.timer())
    check(pos + len(blob) <= len(data), "Timer overflow")
    data[pos : pos + len(blob)] = blob
    return (
        bytes(data),
        struct.pack("<IHHI", pos + ANIM, 320, 480, (3 << 24) | len(blob)),
        len(data) - pos - len(blob),
    )


def make_bank(stock, ref, resources, index):
    base.check_header(stock)
    base.check_header(ref)
    languages, entries = static_plan(stock)
    check(languages == (["EN", "ZH"] if not index else ["ZH", "EN"]), "Language order")
    block = bytearray(ref)
    data, timer, _ = resources
    block[ANIM : ANIM + len(data)] = data
    block[BG + 33 * 12 : BG + 34 * 12] = timer
    for p, (k, spec) in entries.items():
        blob = skin(stock, k, spec)
        check(len(blob) == spec[3], "Static resource size")
        block[p : p + len(blob)] = blob
    value = base.ui_crc(block)
    put("<II", block, 376, value, value ^ 0xFFFFFFFF)
    check(len(block) == base.LENGTH, "Bank size")
    return bytes(block)


def image_of(raw):
    return Image.fromarray(unpack565(raw))


def icon(d, k, lang):
    p, w, h, n, t = base.slot(d, k, lang)
    blob = d[p : p + n]
    if t == 2:
        return rgba(blob, w, h)
    return image_of(
        decode_palette(blob, w, h)
        if t == 3
        else np.frombuffer(blob, "<u2").reshape(h, w)
    ).convert("RGBA")


def show(d, lang, mode="home"):
    page = art.canvas(320, 480)

    def paste(k, x, y):
        item = icon(d, k, lang)
        check(x + item.width <= 320 and y + item.height <= 480, "Preview crop")
        page.paste(item, (x, y), item)

    if mode == "timer":
        pos, w, h, m = read("<IHHI", d, BG + 33 * 12)
        page = image_of(decode_lt(d[pos : pos + (m & 0xFFFFFF)], w, h))
        for i, v in enumerate([0, 1, 0]):
            paste(30 + v, 209 + 11 * i, 382)
        return page
    for k, x, y in [
        (7, 84, 10),
        (9, 109, 10),
        (5, 135, 10),
        (3, 160, 10),
        (1, 186, 10),
        (21, 256, 14),
        (18, 277, 11),
    ]:
        paste(k, x, y)
    for text, x in [("09:41", 10), ("86", 232)]:
        for ch in text:
            k = 40 if ch == ":" else 30 + int(ch)
            paste(k, x, 11)
            x += base.slot(d, k, lang)[1]
    if mode == "home":
        paste(0, 19, 80)
    elif mode == "menu":
        paste(65, 13, 76)
        paste(567, 137, 42)
        paste(119, 10, 28)
    else:
        paste(64, 10, 28)
        paste(104, 114, 43)
        paste(102 if mode == "first" else 103, 15, 94)
    return page


def gif(frames, name, duration):
    frames[0].save(
        PRE / (name + ".gif"),
        save_all=True,
        append_images=frames[1:],
        duration=duration,
        loop=0,
        optimize=False,
        disposal=1,
    )


def previews(d, seq):
    PRE.mkdir(exist_ok=True)
    # Read-back sprite sheets for the offline browser preview.
    strips = art.canvas(320, 124 * 48)
    for idx, raw in enumerate(seq[4] + seq[5] + seq[6]):
        strips.paste(image_of(raw), (0, 124 * idx))
    strips.save(PRE / "Strips.png")
    city = art.canvas(320, 480 * len(seq[7]))
    for idx, raw in enumerate(seq[7]):
        city.paste(image_of(raw), (0, 480 * idx))
    city.save(PRE / "City.png")
    digits = art.canvas(110, 17)
    for i in range(10):
        digit = icon(d, 30 + i, 0)
        check(digit.size == (11, 17), "Timer digit dimensions")
        digits.paste(digit, (i * 11, 0), digit)
    digits.save(PRE / "Digits.png")
    for l, code in enumerate(["EN", "ZH"]):
        bg = show(d, l)

        def panel(f, bg=bg):
            img = bg.copy()
            img.paste(image_of(f), (0, 352))
            return img

        opened = panel(seq[3][0])
        control = icon(d, 560, l)
        opened.paste(control, (16, 383), control)
        opened.save(PRE / f"Home-{code}.png")
        folded = [panel(f) for f in seq[5]]
        folded[0].save(PRE / f"Folded-{code}.png")
        gif(
            [opened] + [panel(f) for f in seq[4]] + folded + [panel(f) for f in seq[6]],
            "Panel-" + code,
            [1100] + [50] * 8 + [100] * 32 + [50] * 8,
        )
        show(d, l, "menu").save(PRE / f"Menu-{code}.png")
        show(d, l, "first" if not l else "second").save(PRE / f"Language-{code}.png")
    show(d, 0).crop((165, 270, 301, 350)).save(PRE / "Logo.png")
    show(d, 0, "timer").save(PRE / "Timer.png")
    gif([image_of(f) for f in seq[7]], "Blackhat", 100)
    gif([image_of(f) for f in seq[0]], "Boot", 10)
    gif([image_of(f) for f in seq[2]], "Globe", 50)


def test_bank(d, stock, ref, index, preview):
    check(base.check_header(d) == f"{crc_reference(d):08x}", "Independent CRC")
    check(read("<4I", d, 32) == (BG, 35, ANIM, 8), "UI header")
    check(read("<II", d, 8) == (r2.PAGES, 35), "Page count")
    for page in range(35):
        for touch in (False, True):
            check(
                r2.records(d, page, touch) == r2.records(ref, page, touch),
                ("R2 events", index, page),
            )
            if page < 30:
                orig = r2.records(stock, page, touch)
                check(
                    r2.records(d, page, touch)[: len(orig)] == orig,
                    ("Original events", index, page),
                )
    exercise(d)
    seq = []
    cursor = ANIM + 64
    for i, count in enumerate(COUNTS):
        frames, start, stop = readseq(d, i)
        check(len(frames) == count and start == cursor, ("Animation count", i))
        for j, raw in enumerate(frames):
            im = frame(i, j)
            expected = np.frombuffer(argb_bytes(im), "<u2") if i == 1 else rgb565(im)
            check(
                raw.shape == im.size[::-1] and np.array_equal(raw.ravel(), expected),
                ("Pixels", i, j),
            )
        seq.append(frames)
        cursor = stop
    pos, w, h, t = read("<IHHI", d, BG + 33 * 12)
    check((w, h, t >> 24) == (320, 480, 3) and pos == r2.align(cursor), "Timer entry")
    stop = pos + (t & 0xFFFFFF)
    check(
        np.array_equal(decode_lt(d[pos:stop], w, h).ravel(), rgb565(art.timer())),
        "Timer pixels",
    )
    end = min(
        p
        for p, n in (read("<IH", d, r2.PAGES + 6 * i) for i in range(70))
        if n and p >= ANIM
    )
    check(stop <= end < BG and not any(d[stop:end]), "Page collision")
    check(d[:376] == ref[:376] and d[384:ANIM] == ref[384:ANIM], "Header or RAM change")
    check(
        d[end : BG + 33 * 12] == ref[end : BG + 33 * 12]
        and d[BG + 34 * 12 : LIMIT] == ref[BG + 34 * 12 : LIMIT],
        "Background changes",
    )
    check(d[0x622A84:0x625FDC] == stock[0x622A84:0x625FDC], "Locale indices changed")
    langs, entries = static_plan(stock)
    check(langs == (["EN", "ZH"] if index == 0 else ["ZH", "EN"]), "Order")
    cursor = LIMIT
    for p, (k, spec) in sorted(entries.items()):
        _, w, h, n, t = spec
        raw = stock[p : p + n]
        changed = d[p : p + n]
        check(d[cursor:p] == stock[cursor:p], ("Write outside resource", p))
        if k in SEMANTIC:
            check(raw == changed, ("Semantic colors", k))
        elif t == 3:
            x = decode_palette(raw, w, h)
            check(
                np.array_equal(decode_palette(changed, w, h), LUT16[x]),
                ("Menu pixels", k),
            )
        elif k not in (0, 560):
            values = np.frombuffer(raw, "<u2")
            painted = np.frombuffer(changed, "<u2")
            check(
                np.array_equal(painted, (LUT4 if t == 2 else LUT16)[values]),
                ("Wrong translation", k),
            )
            if t == 2:
                check(np.array_equal(values >> 12, painted >> 12), ("Glyph opacity", k))
        cursor = p + n
    check(d[cursor:] == stock[cursor:], "Trailing assets")
    for l, language in enumerate(langs):
        local = slots(d, l)
        check(local == slots(stock, l), "Locale entries")
        screen = icon(d, 0, l)
        original = icon(stock, 0, l)
        expected = art.canvas(136, 80)
        expected.paste(art.emblem(), (2, 3))
        rendered = show(d, l).crop((165, 270, 301, 350))
        check(
            np.array_equal(np.asarray(rendered) // 16, np.asarray(expected) // 16),
            ("Logo only", language),
        )
        check(
            screen.tobytes()
            == rgba(argb_bytes(art.home(original)), *original.size).tobytes(),
            "Home mismatch",
        )
        for y, z in [(53, 89), (153, 189), (253, original.height)]:
            area = (0, y, 146 if y > 200 else original.width, z)
            check(
                screen.getchannel("A").crop(area).tobytes()
                == original.getchannel("A").crop(area).tobytes(),
                ("Cropped glyph", language),
            )
        check(
            icon(d, 560, l).tobytes()
            == rgba(argb_bytes(art.audio()), 287, 67).tobytes(),
            "Audio control",
        )
        for k in (102, 103):
            check(
                icon(d, k, l).getchannel("A").tobytes()
                == icon(stock, k, l).getchannel("A").tobytes(),
                "Language selector",
            )
        for k in (0, 65, 102, 103, 560):
            check(local[k] == base.slot(ref, k, l), "Locale offset")
        check(local[0][1] == (287 if language == "EN" else 283), "Language width")
    if preview:
        previews(d, seq)
    return {
        "number": index + 1,
        "locales": langs,
        "assets_per_language": 357,
        "unique_slots_with_backdrops": len(entries),
        "free_before_pages": end - stop,
        "crc32": base.check_header(d),
    }


def inspect(exe, stock, preview=False):
    start, end = base.flash_bounds(stock)
    check(
        len(exe) == len(stock) == 194946048 and base.flash_bounds(exe) == (start, end),
        "Unexpected EXE size",
    )
    cursor = 0
    audits = []
    for index, u in enumerate(base.BLOCKS):
        p = start + u
        check(exe[cursor:p] == stock[cursor:p], "Outside display UI")
        cursor = p + base.LENGTH
        result = test_bank(
            exe[p:cursor],
            stock[p:cursor],
            r2.layout(stock[p:cursor]),
            index,
            preview and not index,
        )
        audits.append(result)
        print("PASS", result, flush=True)
    check(
        exe[cursor:] == stock[cursor:] and cursor == end,
        "End of package",
    )
    return {
        "package": TITLE,
        "exe_sha256": base.sha(exe),
        "source_sha256": base.sha(stock),
        "r2_event_sha256": r2.EVENTS_SHA256,
        "test": "offline only",
        "physical_test": False,
        "frame_counts": COUNTS,
        "timer_seconds": [0, 5, 10, 15, 30, 60, 120, 300],
        "banks": audits,
    }


def build(stock):
    start, _ = base.flash_bounds(stock)
    exe = bytearray(stock)
    resources = motion(r2.layout(stock[start : start + base.LENGTH]))
    for index, u in enumerate(base.BLOCKS):
        p = start + u
        exe[p : p + base.LENGTH] = make_bank(
            stock[p : p + base.LENGTH],
            r2.layout(stock[p : p + base.LENGTH]),
            resources,
            index,
        )
    return exe


def read_archive(path):
    with zipfile.ZipFile(path) as z:
        check(
            z.namelist() == ["READ-FIRST.txt", TITLE + ".sha256", TITLE + ".exe"]
            or (
                z.namelist() == ["BACA-DULU.txt", TITLE + ".sha256", TITLE + ".exe"]
                and base.sha(path.read_bytes())
                == "cd689514c9ee40a4c847c8cf8bfa9b361c97ebe3d1f97272b1942775fce31b93"
            ),
            "Unexpected ZIP contents",
        )
        check(z.testzip() is None, "ZIP CRC")
        exe = z.read(TITLE + ".exe")
        check(
            base.sha(exe) == z.read(TITLE + ".sha256").decode().split()[0], "EXE digest"
        )
        return exe


def package(exe):
    # Fixed metadata for repeatable builds, using an isolated output folder.
    BUILD.mkdir(exist_ok=True)
    tmp = ARCHIVE.with_suffix(".zip.part")
    with zipfile.ZipFile(tmp, "w") as z:
        for entry, payload in [
            (
                "READ-FIRST.txt",
                # The original package used LF internally and one CRLF at the end.
                (HERE / "docs" / "READ-FIRST.md")
                .read_text(encoding="utf8")
                .rstrip("\n")
                .encode("utf8")
                + b"\r\n",
            ),
            (TITLE + ".sha256", (base.sha(exe) + "  " + TITLE + ".exe\n").encode()),
            (TITLE + ".exe", exe),
        ]:
            info = zipfile.ZipInfo(entry, (2026, 12, 31, 0, 0, 0))
            info.create_system = 0
            z.writestr(
                info, payload, compress_type=zipfile.ZIP_DEFLATED, compresslevel=6
            )
    check(read_archive(tmp) == exe, "Package mismatch")
    tmp.replace(ARCHIVE)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--check",
        action="store_true",
        help="Verify the stored Blackhat ZIP without rebuilding",
    )
    ap.add_argument(
        "--source", type=Path, default=base.INPUT, help="Path to the original V2.3 ZIP"
    )
    args = ap.parse_args()
    if not args.source.is_file():
        ap.error(
            f"Missing {args.source}. See the repository inputs/README.md for the required archive."
        )
    stock = base.source(args.source)
    path = BUILD / "verification.json"
    if args.check:
        if not ARCHIVE.is_file():
            ap.error(f"Missing {ARCHIVE}. Build the local archive first.")
        report = inspect(read_archive(ARCHIVE), stock)
        report["zip_sha256"] = base.sha(ARCHIVE.read_bytes())
        if path.is_file():
            check(
                report == json.loads(path.read_text(encoding="utf8")),
                "Archive differs from local report",
            )
    else:
        exe = build(stock)
        report = inspect(exe, stock, True)
        package(exe)
        report["zip_sha256"] = base.sha(ARCHIVE.read_bytes())
        path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")
    reference = json.loads(
        (HERE / "docs" / "verification.json").read_text(encoding="utf8")
    )
    for name in ("zip_sha256", "exe_sha256"):
        expected = {reference[name]}
        if name == "zip_sha256":
            expected.add(reference["english_zip_sha256"])
        status = "MATCH" if report[name] in expected else "DIFFERENT"
        print(f"{status} vs reference Blackhat {name}: {report[name]}")
    if args.check:
        check(
            report["exe_sha256"] == reference["exe_sha256"],
            "Not the reference Blackhat EXE",
        )


if __name__ == "__main__":
    main()
