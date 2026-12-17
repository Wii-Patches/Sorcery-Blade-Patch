"""Patch strings in the main DOL.

Each entry: (file_offset, english).  Strings that fit their original slot (string + NUL padding)
are written in place.  Longer ones are moved into slack freed by shorter translations and every
32-bit pointer to them in the data sections is updated.  The save-banner title (UTF-16) is moved
the same way but via its lis/addi pair.
"""

import struct


class Dol:
    def __init__(self, data):
        self.d = bytearray(data)
        offs = struct.unpack(">18I", data[0:72])
        addrs = struct.unpack(">18I", data[0x48:0x90])
        sizes = struct.unpack(">18I", data[0x90:0xD8])
        self.secs = [(o, a, s, i >= 7) for i, (o, a, s) in enumerate(zip(offs, addrs, sizes)) if s]
        self.pool = []  # free (start, end) file ranges

    def o2a(self, off):
        for o, a, s, _ in self.secs:
            if o <= off < o + s:
                return a + off - o
        raise ValueError(hex(off))

    def slot(self, off, wide=False):
        """the string, its terminator and alignment padding up to the next 4-byte boundary
        (zeros further on may be real data, so they are never claimed)"""
        d = self.d
        step = 2 if wide else 1
        e = off
        while d[e : e + step] != b"\0" * step:
            e += step
        e += step
        lim = e + (-e) % 4
        while e < lim and d[e] == 0:
            e += 1
        return e - off

    def pointers_to(self, addr):
        want = struct.pack(">I", addr)
        hits = []
        for o, a, s, is_data in self.secs:
            if not is_data:
                continue
            i = self.d.find(want, o, o + s)
            while i != -1:
                if i % 4 == 0:
                    hits.append(i)
                i = self.d.find(want, i + 1, o + s)
        return hits

    def alloc(self, n, align):
        for k, (s, e) in enumerate(self.pool):
            s2 = s + (-s) % align
            if s2 + n <= e:
                self.pool[k] = (s2 + n, e)
                return s2
        raise SystemExit(f"DOL string pool exhausted ({n} bytes needed)")

    def put(self, off, text, wide=False, enc="cp932", cap=None):
        raw = text.encode("utf-16-be" if wide else enc) + (b"\0\0" if wide else b"\0")
        n = cap or self.slot(off, wide)  # cap: explicit slot size for fixed-stride string arrays
        if len(raw) <= n:
            self.d[off : off + n] = raw + b"\0" * (n - len(raw))
            # keep a little padding before reusing the tail
            free = off + len(raw) + 1
            if off + n - free >= 4:
                self.pool.append((free, off + n))
            return None
        return (off, raw, n)

    def relocate(self, off, raw, n, wide):
        old = self.o2a(off)
        ptrs = self.pointers_to(old)
        new_off = self.alloc(len(raw), 4)
        self.d[new_off : new_off + len(raw)] = raw
        self.d[off : off + n] = b"\0" * n
        new = self.o2a(new_off)
        if ptrs:
            for p in ptrs:
                self.d[p : p + 4] = struct.pack(">I", new)
            return f"moved {off:#x} -> {new_off:#x} ({len(ptrs)} pointers)"
        # lis rX,hi / addi rY,rX,lo
        lo = old & 0xFFFF
        for i in range(0, len(self.d) - 4, 4):
            w = struct.unpack(">I", self.d[i : i + 4])[0]
            if w >> 26 == 14 and w & 0xFFFF == lo:
                ra = (w >> 16) & 31
                for j in range(i - 4, i - 64, -4):
                    v = struct.unpack(">I", self.d[j : j + 4])[0]
                    if v >> 26 == 15 and (v >> 21) & 31 == ra and v & 0xFFFF == ((old + 0x8000) >> 16) & 0xFFFF:
                        self.d[j : j + 4] = struct.pack(">I", (v & 0xFFFF0000) | (((new + 0x8000) >> 16) & 0xFFFF))
                        self.d[i : i + 4] = struct.pack(">I", (w & 0xFFFF0000) | (new & 0xFFFF))
                        return f"moved {off:#x} -> {new_off:#x} (lis/addi at {j:#x})"
        raise SystemExit(f"no reference found for string at {off:#x}")

    def banner(self, off, title, sub, field=32):
        """Save-banner title/subtitle: UTF-16 strings 0x14 apart that the code reaches as base and base+20
        (lis/addi, then addi rX,rBase,20).  Move both to fresh slots 'field' bytes apart and patch the code."""
        old = self.o2a(off)
        lo = old & 0xFFFF
        new_off = self.alloc(2 * field, 4)
        self.d[new_off : new_off + 2 * field] = b"\0" * (2 * field)
        for k, t in enumerate((title, sub)):
            raw = t.encode("utf-16-be")
            assert len(raw) + 2 <= field, t
            self.d[new_off + k * field : new_off + k * field + len(raw)] = raw
        self.d[off : off + 0x14 + 26] = b"\0" * (0x14 + 26)
        new = self.o2a(new_off)
        for i in range(0, len(self.d) - 4, 4):
            w = struct.unpack(">I", self.d[i : i + 4])[0]
            if w >> 26 != 14 or w & 0xFFFF != lo:
                continue
            ra = (w >> 16) & 31
            rd = (w >> 21) & 31
            for j in range(i - 4, i - 64, -4):
                v = struct.unpack(">I", self.d[j : j + 4])[0]
                if v >> 26 == 15 and (v >> 21) & 31 == ra and v & 0xFFFF == ((old + 0x8000) >> 16) & 0xFFFF:
                    break
            else:
                continue
            for k in range(i + 4, i + 64, 4):
                u = struct.unpack(">I", self.d[k : k + 4])[0]
                if u >> 26 == 14 and (u >> 16) & 31 == rd and u & 0xFFFF == 0x14:
                    self.d[j : j + 4] = struct.pack(">I", (v & 0xFFFF0000) | (((new + 0x8000) >> 16) & 0xFFFF))
                    self.d[i : i + 4] = struct.pack(">I", (w & 0xFFFF0000) | (new & 0xFFFF))
                    self.d[k : k + 4] = struct.pack(">I", (u & 0xFFFF0000) | field)
                    return f"banner moved {off:#x} -> {new_off:#x}"
        raise SystemExit("banner reference not found")


def patch(data, entries, wide_entries=(), banner=None):
    dol = Dol(data)
    later = []
    log = []
    for off, text, *cap in entries:
        r = dol.put(off, text, cap=cap[0] if cap else None)
        if r:
            later.append(r + (False,))
    for off, text, *cap in wide_entries:
        r = dol.put(off, text, wide=True, cap=cap[0] if cap else None)
        if r:
            later.append(r + (True,))
    for off, raw, n, wide in later:
        log.append(dol.relocate(off, raw, n, wide))
    if banner:
        log.append(dol.banner(*banner))
    return bytes(dol.d), log
