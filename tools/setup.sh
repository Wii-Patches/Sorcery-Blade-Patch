#!/bin/sh
# Unpack the clean Japanese WAD into work/ (run once before make_patch.sh).
# usage: tools/setup.sh "Sorcery Blade (Japan) (WiiWare).wad"
set -e
T=$(cd "$(dirname "$0")" && pwd); W=$T/../work; PY=${PYTHON:-python3}
[ -f "$1" ] || { echo "usage: $0 <clean Japanese WAD>"; exit 1; }
SUM=$( (md5 -q "$1" 2>/dev/null || md5sum "$1") | cut -c1-32)
[ "$SUM" = 13f1033923ff201e38e6ea4a6d1a29c2 ] || echo "warning: WAD MD5 is $SUM, expected 13f1033923ff201e38e6ea4a6d1a29c2"
rm -rf "$W"; mkdir -p "$W"
cp "$1" "$W/clean.wad"
Sharpii WAD -u "$W/clean.wad" "$W/wad" >/dev/null
wszst x "$W/wad/00000002.app" -d "$W/orig2" -q -o        # content 2 (game data), kept pristine
"$PY" -I "$T/lz.py" d "$W/wad/00000001.app" "$W/main.dol"  # content 1 = LZ11-compressed DOL
echo "work/ is ready; now run tools/make_patch.sh"
