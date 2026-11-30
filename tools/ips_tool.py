#!/usr/bin/env python3
"""IPS encoder / applier for the Motteke Chinese patches.

The clean Japanese dump is a 12 Mbit HiROM image (1,572,864 bytes); the
localized dumps are 16 Mbit (2,097,152 bytes) because the translation engine
and the 16x16 glyph bank live in an expanded ROM bank.

The published .ips files use the standard IPS layout:

    "PATCH"
    repeated records:
        3 bytes  offset  (24-bit big-endian, absolute address in the ROM)
        2 bytes  length
        length bytes of data   (length == 0 -> RLE: 2 bytes count + 1 byte value)
    "EOF"

That is what ROM Patcher JS, Flips, Lunar IPS and friends expect, so they
can apply the patches directly.

Usage:
    ips_tool.py encode <base.sfc> <target.sfc> <out.ips>
    ips_tool.py apply  <base.sfc> <in.ips> <out.sfc>
    ips_tool.py verify <base.sfc> <target.sfc> <in.ips>
"""
import hashlib
import sys


def crc32(data: bytes) -> int:
    import zlib
    return zlib.crc32(data) & 0xFFFFFFFF


def md5(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


def sha1(data: bytes) -> str:
    return hashlib.sha1(data).hexdigest()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _be24(n: int) -> bytes:
    return bytes(((n >> 16) & 0xFF, (n >> 8) & 0xFF, n & 0xFF))


def _be16(n: int) -> bytes:
    return bytes(((n >> 8) & 0xFF, n & 0xFF))


def encode(base: bytes, target: bytes) -> bytes:
    """Build a standard IPS patch that turns base into target."""
    records = bytearray()
    n_base = len(base)
    i = 0
    n = len(target)
    while i < n:
        # Copy a run straight from the base if the bytes are identical.
        run = 0
        while (i + run < n and i + run < n_base and base[i + run] == target[i + run]
               and run < 0xFFFF):
            run += 1
        if run >= 4:
            records += _be24(i) + _be16(run) + base[i:i + run]
            i += run
            continue
        # Otherwise: RLE. Group consecutive equal bytes of the target.
        value = target[i]
        rle = 1
        while i + rle < n and target[i + rle] == value and rle < 0xFFFF:
            rle += 1
        records += _be24(i) + _be16(0) + _be16(rle) + bytes([value])
        i += rle
    return b"PATCH" + bytes(records) + b"EOF"


def apply_ips(base: bytes, patch: bytes) -> bytes:
    """Apply an IPS patch to base.

    Handles the standard layout ("PATCH" + records + "EOF") and also the older
    11-byte-header variant this project used before (which stored the record
    length and the target length right after the magic).
    """
    if patch[:5] != b"PATCH":
        raise ValueError("not an IPS patch")
    legacy = False
    if not patch.endswith(b"EOF"):
        rec_len = int.from_bytes(patch[5:8], "big")
        trg_len = int.from_bytes(patch[8:11], "big")
        if len(patch) != 11 + rec_len:
            raise ValueError("unsupported IPS variant")
        body = patch[11:]
        size_out = trg_len or len(base)
        legacy = True
    else:
        body = patch[5:-3]
        size_out = 0
    out = bytearray(size_out)
    pos = 0
    while pos < len(body):
        offset = int.from_bytes(body[pos:pos + 3], "big")
        size = int.from_bytes(body[pos + 3:pos + 5], "big")
        pos += 5
        if size == 0:
            count = int.from_bytes(body[pos:pos + 2], "big")
            pos += 2
            value = body[pos:pos + 1]
            pos += 1
        else:
            count = size
            value = body[pos:pos + size]
            pos += size
        end = offset + count
        if end > size_out:
            out.extend(b"\x00" * (end - size_out))
            size_out = end
        out[offset:end] = value * count if size == 0 else value
    return bytes(out)


def digests(data: bytes) -> dict:
    return {
        "size": len(data),
        "crc32": "%08x" % crc32(data),
        "md5": md5(data),
        "sha1": sha1(data),
        "sha256": sha256(data),
    }


def report(tag: str, data: bytes) -> None:
    d = digests(data)
    print("%-10s size=%d crc32=%s md5=%s sha1=%s sha256=%s" % (
        tag, d["size"], d["crc32"], d["md5"], d["sha1"], d["sha256"]))


def main(argv) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    cmd = argv[1]
    if cmd == "encode":
        base = open(argv[2], "rb").read()
        target = open(argv[3], "rb").read()
        patch = encode(base, target)
        open(argv[4], "wb").write(patch)
        report("base", base)
        report("target", target)
        report("patch", patch)
        back = apply_ips(base, patch)
        print("roundtrip: %s" % ("OK" if back == target else "MISMATCH"))
        return 0 if back == target else 1
    if cmd == "apply":
        base = open(argv[2], "rb").read()
        patch = open(argv[3], "rb").read()
        out = apply_ips(base, patch)
        open(argv[4], "wb").write(out)
        report("output", out)
        return 0
    if cmd == "verify":
        base = open(argv[2], "rb").read()
        target = open(argv[3], "rb").read()
        patch = open(argv[4], "rb").read()
        out = apply_ips(base, patch)
        ok = out == target
        print("verify: %s" % ("OK" if ok else "MISMATCH"))
        return 0 if ok else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
