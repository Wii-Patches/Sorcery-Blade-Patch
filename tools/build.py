"""Apply every translation to the unpacked game data and write work/build/ (x2 = content 2 tree, 00000001.app = DOL)."""

import os, re, shutil, struct, sys

T = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(T, "..", "work")
B = os.path.join(W, "build")
sys.path.insert(0, T)
import lz, scriptfmt, dol, spec


def load_kv(path, keyed):
    """tools/*_en.txt: '### name' headers (if keyed) and 'index=text' lines; text keeps the game's literal \\n \\r escapes."""
    out, cur = {}, None
    for l in open(path, encoding="utf8"):
        l = l.rstrip("\n")
        if keyed and l.startswith("### "):
            cur = l[4:]
            continue
        m = re.match(r"(\d+)=(.*)$", l)
        if m:
            out[(cur, int(m.group(1)))] = m.group(2)
    return out


def enc(s):
    return s.encode("cp932")


def scripts(x2):
    tr = load_kv(os.path.join(T, "script_en.txt"), True)
    d = os.path.join(x2, "field/script")
    n = 0
    for f in sorted(os.listdir(d)):
        p = os.path.join(d, f)
        if not f.endswith(".bin") or not os.path.isfile(p):
            continue
        raw = lz.decompress(open(p, "rb").read())
        _, strs, _ = scriptfmt.parse(raw)
        new = [enc(tr[(f[:-4], i)]) if (f[:-4], i) in tr else s for i, s in enumerate(strs)]
        n += sum(a != b for a, b in zip(strs, new))
        open(p, "wb").write(lz.compress11(scriptfmt.build(raw, new)))
    return n


def ui_strings(x2):
    """string.bin: u16le count, then count x (u16le length, cp932 text)"""
    tr = load_kv(os.path.join(T, "ui_en.txt"), False)
    p = os.path.join(x2, "string.bin")
    d = lz.decompress(open(p, "rb").read())
    n = struct.unpack("<H", d[:2])[0]
    q = 2
    out = bytearray(d[:2])
    for i in range(n):
        l = struct.unpack("<H", d[q : q + 2])[0]
        s = d[q + 2 : q + 2 + l]
        q += 2 + l
        if (None, i) in tr:
            s = enc(tr[(None, i)])
        out += struct.pack("<H", len(s)) + s
    assert q == len(d)
    open(p, "wb").write(lz.compress11(bytes(out)))
    return len(tr)


def excel(x2):
    """excel.bin: record stream with inline u16le-length cp932 strings (no offsets); every Japanese/ASCII-word string is
    found by a deterministic scan and replaced by its scan index from excel_en.txt."""
    tr = load_kv(os.path.join(T, "excel_en.txt"), False)
    p = os.path.join(x2, "excel.bin")
    d = lz.decompress(open(p, "rb").read())
    out = bytearray()
    i = last = n = 0
    while i < len(d) - 2:
        L = struct.unpack_from("<H", d, i)[0]
        if 1 <= L <= 200 and i + 2 + L <= len(d):
            try:
                s = d[i + 2 : i + 2 + L].decode("cp932")
            except UnicodeDecodeError:
                i += 1
                continue
            if (
                s
                and all(c >= " " for c in s)
                and (any(ord(c) > 127 for c in s) or (L >= 3 and s.isascii() and s[0].isalpha()))
            ):
                out += d[last:i]
                new = enc(tr[(None, n)]) if (None, n) in tr else d[i + 2 : i + 2 + L]
                out += struct.pack("<H", len(new)) + new
                i += 2 + L
                last = i
                n += 1
                continue
        i += 1
    out += d[last:]
    open(p, "wb").write(lz.compress11(bytes(out)))
    return n


def maps(x2):
    """field/map/*.bin: serialized object streams with inline u32be-length cp932 strings (no offsets). Strings are found by a
    deterministic scan and replaced by unique-string index (first-occurrence order over sorted files) from map_en.txt."""
    tr = load_kv(os.path.join(T, "map_en.txt"), False)
    d = os.path.join(x2, "field/map")
    fs = [f for f in sorted(os.listdir(d)) if f.endswith(".bin")]

    def scan(b):
        r = []
        i = 0
        while i < len(b) - 4:
            if b[i] == 0 and b[i + 1] == 0 and b[i + 2] < 2:
                L = struct.unpack_from(">I", b, i)[0]
                if 1 <= L <= 400 and i + 4 + L <= len(b):
                    try:
                        s = b[i + 4 : i + 4 + L].decode("cp932")
                    except UnicodeDecodeError:
                        i += 1
                        continue
                    if any(ord(c) > 127 for c in s) and all(c >= " " for c in s):
                        r.append((i, L))
                        i += 4 + L
                        continue
            i += 1
        return r

    uid = {}
    n = 0
    for f in fs:
        p = os.path.join(d, f)
        b = lz.decompress(open(p, "rb").read())
        out = bytearray()
        last = 0
        for i, L in scan(b):
            old = b[i + 4 : i + 4 + L]
            u = uid.setdefault(old, len(uid))
            if (None, u) in tr:
                new = enc(tr[(None, u)])
                out += b[last:i] + struct.pack(">I", len(new)) + new
                last = i + 4 + L
                n += 1
        out += b[last:]
        open(p, "wb").write(lz.compress11(bytes(out)))
    return n


def main_dol():
    d = open(os.path.join(W, "main.dol"), "rb").read()
    new, log = dol.patch(d, spec.DOL, (), spec.DOL_BANNER)
    for l in log:
        print(" ", l)
    open(os.path.join(B, "00000001.app"), "wb").write(lz.compress11(new))


if __name__ == "__main__":
    shutil.rmtree(B, ignore_errors=True)
    os.makedirs(B)
    x2 = os.path.join(B, "x2")
    shutil.copytree(os.path.join(W, "orig2"), x2, symlinks=True)
    print("script strings changed:", scripts(x2))
    print("ui strings:", ui_strings(x2))
    print("excel strings:", excel(x2))
    print("map strings:", maps(x2))
    main_dol()
