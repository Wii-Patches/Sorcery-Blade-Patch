"""Field script (decompressed) = u32 code size, bytecode, then op 0x1a: u16 count, count x (u16 len, bytes),
then a trailing u16.  Strings are referenced by index from the bytecode, so only the table is rebuilt."""

import struct


def parse(d):
    """-> (offset of the 0x1a op, [bytes], trailing u16)"""
    for p in range(len(d) - 4):
        if d[p] != 0x1A:
            continue
        n = struct.unpack(">H", d[p + 1 : p + 3])[0]
        q = p + 3
        ss = []
        ok = True
        for _ in range(n):
            if q + 2 > len(d):
                ok = False
                break
            l = struct.unpack(">H", d[q : q + 2])[0]
            q += 2
            if q + l > len(d):
                ok = False
                break
            ss.append(d[q : q + l])
            q += l
        if ok and q + 2 == len(d):
            return p, ss, d[q:]
    raise ValueError("no string table")


def build(d, strs):
    p, old, tail = parse(d)
    out = bytearray(d[:p]) + b"\x1a" + struct.pack(">H", len(strs))
    for s in strs:
        out += struct.pack(">H", len(s)) + s
    return bytes(out) + tail
