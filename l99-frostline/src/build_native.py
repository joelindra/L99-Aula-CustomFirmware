"""Build a local experimental resource-only variant of the user's own L99 screen package.
No subprocesses, installer execution or device access. The input ZIP is read-only.
"""

import hashlib
import struct
import zipfile
import zlib
from pathlib import Path

D = Path(__file__).resolve().parents[2] / "inputs"
INPUT = D / "L99-Keyboard-Reset-Firmware-Update-V2.3.zip"

NAME = "L99-Frostline-Anonre-V23-EXPERIMENTAL"
SOURCE_HASH = "d603381874776c6b3dc7d81319e7fbcd075fbb94c1dc774d055833ae29f186c4"
EXE_HASH = "8d52849afefeadf3a5d28a5e226f2c7a372a9376e1286f35c286d9b820d1ae84"
BLOCKS = (0, 0x5B10000, 0x65455EC, 0x6F7ABD8)
LENGTH = 0xA355EC
MASK = 0xFFFFFFFF


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def source():
    require(sha(INPUT.read_bytes()) == SOURCE_HASH, "Unexpected source ZIP")
    with zipfile.ZipFile(INPUT) as z:
        require(z.testzip() is None, "Input archive failed CRC")
        candidates = [
            p
            for p in z.infolist()
            if p.file_size == 194946048 and p.filename.lower().endswith(".exe")
        ]
        require(len(candidates) == 1, "No unique display updater")
        exe = z.read(candidates[0])
    require(sha(exe) == EXE_HASH, "Wrong updater")
    return exe


def virtual_location(exe, name):
    key = (name + "\0").encode("utf-16le")
    p = exe.index(key) + len(key)
    off, n = struct.unpack_from("<QQ", exe, p + 42)
    require(n == struct.unpack_from("<Q", exe, p + 3)[0], name)
    return off, n


def flash_bounds(exe):
    base = exe.index(b"[FLASH]\r\n") - virtual_location(exe, "Flash.ini")[0]
    p, n = virtual_location(exe, "UartTFT-II_Flash.bin")
    require((base + p, n) == (66965940, 127599044), "Wrong resource bounds")
    return base + p, base + p + n


def ui_crc(block):
    # UI_Editor-II flash block. File length & two CRC fields occupy 12 bytes.
    return zlib.crc32(block[:372] + b"\xff" * 12 + block[384:], MASK) ^ MASK


def check_header(block):
    n, value, inv = struct.unpack_from("<III", block, 372)
    require(
        len(block) == n and value ^ inv == MASK and value == ui_crc(block),
        "Invalid UI block length or CRC",
    )
    return f"{value:08x}"


def slot(block, idx, secondary):
    if idx >= 2000:
        p = 0x5C008E + 12 * (idx - 2000)
    else:
        p = 0x622A84 + 12 * (idx + 569 * secondary)
    pos, w, h, t = struct.unpack_from("<IHHI", block, p)
    return pos, w, h, t & 0xFFFFFF, t >> 24
