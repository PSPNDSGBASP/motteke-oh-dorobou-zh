#!/usr/bin/env python3
"""IPS encoder / applier for the Motteke Chinese patches.

The clean Japanese dump is a 12 Mbit HiROM image (1,572,864 bytes); the
localized dumps are 16 Mbit (2,097,152 bytes) because the translation engine
and the 16x16 glyph bank live in an expanded ROM bank. IPS expresses that as
RLE records that grow the file, so one patch per language is enough.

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
    """Build an IPS patch that turns base into target."""
    records = bytearray()
    n_base = len(base)
    i = 0
    n = len(target)
    while i < n:
        # Can we copy a run from the base at the same offset? IPS stores the
        # run length in two bytes, so a copy record never exceeds 0xFFFF.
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
    header = b"PATCH" + _be24(len(records)) + _be24(n)
    return header + bytes(records)


def apply_ips(base: bytes, patch: bytes) -> bytes:
    """Apply an IPS patch to base.

    A copy record's payload lives in the INPUT file at the record's offset,
    so the applier has to read base -- not the patch body. RLE records carry
    a repeat count and one value byte.
    """
    if patch[:5] != b"PATCH":
        raise ValueError("not an IPS patch")
    rec_len = int.from_bytes(patch[5:8], "big")
    trg_len = int.from_bytes(patch[8:11], "big")
    body = patch[11:11 + rec_len]
    size_out = trg_len if trg_len else len(base)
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
            if offset + count > size_out:
                raise ValueError("RLE record past end of output")
            out[offset:offset + count] = value * count
        else:
            if offset + size > len(base):
                raise ValueError("copy record past end of input")
            out[offset:offset + size] = base[offset:offset + size]
            pos += size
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
        # Round-trip: the patch must reproduce the target exactly.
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
        back = apply_ips(base, patch)
        ok = back == target
        print("verify: %s (patch->target byte-identical: %s)" % (
            "OK" if ok else "FAIL", ok))
        return 0 if ok else 1
    print("unknown command %r" % cmd)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
