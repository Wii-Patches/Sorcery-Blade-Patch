"""Rebuild WAD content 0 (the Wii Menu channel banner): English channel name and English logo on the
banner and icon.  Usage: channel.py <original 00000000.app> <output 00000000.app> <work dir>"""

import hashlib, os, shutil, struct, subprocess, sys
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lz  # noqa: E402
from PIL import ImageFilter

NAME = "Sorcery Blade"
LANGS = (0, 1)  # Japanese and English name slots of the IMET header


def run(*a):
    subprocess.run(a, check=True, cwd=os.path.dirname(os.path.abspath(__file__)) + "/../work/build")


def imd5(path_dir, dest):
    """U8-pack a .d dir, LZ77-compress it and wrap it in an IMD5 header; return the uncompressed size"""
    u8 = dest + ".u8"
    run("wszst", "create", path_dir, "--u8", "-q", "-o", "-d", u8)
    raw = open(u8, "rb").read()
    data = b"LZ77" + lz.compress10(raw)
    open(dest, "wb").write(b"IMD5" + struct.pack(">I", len(data)) + b"\0" * 8 + hashlib.md5(data).digest() + data)
    os.remove(u8)
    return len(raw)


def retexture(tpl, fn):
    png = tpl + ".png"
    fmt = open(tpl, "rb").read()[0x18:0x1C].hex()
    run("wimgt", "decode", "-q", "-o", tpl, "-d", png)
    fn(Image.open(png).convert("RGBA")).save(png)
    run("wimgt", "encode", "-q", "-o", "-x", "TPL." + {"0000000e": "CMPR", "00000005": "RGB5A3"}[fmt], png, "-d", tpl)
    os.remove(png)


def erase_kana(im):
    """The banner logo is already English; wipe the katakana reading under it (dark strokes on a light
    background: a grayscale max filter removes them, a light blur hides the seams)."""
    box = (110, 116, 500, 143)
    r = im.crop(box).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1.2))
    im.paste(r, box[:2])
    return im


def main(src, dst, wd):
    d = bytearray(open(src, "rb").read())
    assert d[0x80:0x84] == b"IMET"
    shutil.rmtree(wd, ignore_errors=True)
    os.makedirs(wd)
    open(os.path.join(wd, "meta.u8"), "wb").write(d[0x640:])
    x = os.path.join(wd, "x")
    run("wszst", "x", "-q", "-o", os.path.join(wd, "meta.u8"), "-d", x)
    m = os.path.join(x, "meta")
    btpl = os.path.join(m, "banner.bin.d/arc/timg/banner_l.tpl")
    retexture(btpl, erase_kana)
    sizes = {}
    for n in ("icon", "banner"):
        f = os.path.join(m, n + ".bin")
        sizes[n] = imd5(f + ".d", f)
        shutil.rmtree(f + ".d", ignore_errors=True)  # wszst may already have consumed it
    sizes["sound"] = struct.unpack(">I", d[0x94:0x98])[0]  # sound.bin is stored uncompressed, unchanged
    run("wszst", "create", x, "--u8", "-q", "-o", "-d", os.path.join(wd, "meta_new.u8"))
    hdr = bytearray(d[:0x640])
    hdr[0x8C:0x98] = struct.pack(">3I", sizes["icon"], sizes["banner"], sizes["sound"])
    for lang in LANGS:
        o = 0x9C + lang * 0x54
        hdr[o : o + 0x54] = NAME.encode("utf-16-be").ljust(0x54, b"\0")
    # the original header's MD5 field is all zero, so it is left that way
    open(dst, "wb").write(bytes(hdr) + open(os.path.join(wd, "meta_new.u8"), "rb").read())


if __name__ == "__main__":
    main(*map(os.path.abspath, sys.argv[1:4]))
