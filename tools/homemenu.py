"""HOME Menu: show English on a Japanese console.
home.csv / home_nosave.csv are UTF-16 tables of quoted fields, 7 per row (JPN ENG GER FRA SPA ITA NED);
copy the English field into the Japanese one.  Usage: homemenu.py <extracted content-3 dir>"""

import os, re, shutil, sys

FIELD = re.compile(r'"((?:[^"]|"")*)"')


def english_csv(path):
    t = open(path, "rb").read().decode("utf-16")
    ms = list(FIELD.finditer(t))
    cols = 1  # columns per row: fields joined by tabs before the first line break
    while cols < len(ms) and t[ms[cols - 1].end() : ms[cols].start()].strip(" ") == "\t":
        cols += 1
    assert len(ms) % cols == 0, (path, len(ms), cols)
    out, pos = [], 0
    for k, m in enumerate(ms):
        out.append(t[pos : m.start()])
        out.append(m.group(0) if k % cols else '"%s"' % ms[k + 1].group(1))
        pos = m.end()
    out.append(t[pos:])
    open(path, "wb").write(b"\xfe\xff" + "".join(out).encode("utf-16-be"))  # big-endian with BOM, as shipped


if __name__ == "__main__":
    root = sys.argv[1]
    for hb in ("HomeButton2", "HomeButton3"):
        d = os.path.join(root, hb)
        for n in ("home.csv", "home_nosave.csv", "network.csv"):
            if os.path.exists(os.path.join(d, n)):
                english_csv(os.path.join(d, n))
        if os.path.exists(os.path.join(d, "LZ77_homeBtn_ENG.arc")):
            shutil.copy(os.path.join(d, "LZ77_homeBtn_ENG.arc"), os.path.join(d, "LZ77_homeBtn.arc"))
