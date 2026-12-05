# Sorcery Blade – English Translation Patch (work in progress)

Work-in-progress English translation patch for **Sorcery Blade** (ソーサリーブレイド), a Kemco WiiWare RPG released only in Japan.

## What's translated

- All dialogue and story scripts (108 scripts, ~1,150 strings)
- NPC dialogue and area names on the town, dungeon and base maps
- Items, equipment, materials, skills, status effects and enemy names (`excel.bin`)
- Menus and system text (`string.bin`), save and error messages, the save-data banner
- Wii Menu channel: English name and channel banner (the katakana reading is removed from the logo)
- The HOME Menu, network error screens and wrist-strap screen (the game's own English versions)

## Not translated yet

- Textures that contain Japanese lettering (title screen, menu graphics, logos)
- Text layout has only been checked on the boot screens; long item descriptions may need line-break tuning

## How to apply

You need the clean Japanese WAD:

| | |
|---|---|
| File | `Sorcery Blade (Japan) (WiiWare).wad` |
| Size | 38,304,512 bytes |
| MD5 | `13f1033923ff201e38e6ea4a6d1a29c2` |
| SHA-1 | `983f14f3af64f0f43512afda97fcdf4d487410d9` |

```
xdelta3 -d -s "Sorcery Blade (Japan) (WiiWare).wad" Sorcery_Blade_EN.xdelta sorcery_blade_en.wad
```

The patched WAD is region free and its TMD is fakesigned, so install it with a WAD manager on an IOS with signature checks patched out, or open it in Dolphin. The title ID is unchanged.

## Building from source

The `tools/` folder rebuilds the patched WAD and the xdelta from the clean WAD. No game data is included.

You need Python 3 with Pillow and NumPy, [Wiimms SZS Tools](https://szs.wiimm.de/) (`wszst`, `wimgt`), [Sharpii](https://github.com/TheShadowEevee/Sharpii-NetCore) and `xdelta3` on your `PATH`.

```
tools/setup.sh "Sorcery Blade (Japan) (WiiWare).wad"
tools/make_patch.sh
```

`setup.sh` unpacks the WAD into `work/`; `make_patch.sh` writes `out/sorcery_blade_en.wad` and `out/Sorcery_Blade_EN.xdelta`. Set `PYTHON` to use a specific interpreter.

| File | What it does |
|---|---|
| `tools/script_en.txt` | Story/event script translations (`### script` / `index=text`) |
| `tools/map_en.txt` | Map strings, by unique-string index |
| `tools/excel_en.txt` | Items, equipment, skills, statuses, enemies |
| `tools/ui_en.txt` | `string.bin` menu and system text |
| `tools/spec.py` | DOL strings (save/error messages) and the save banner |
| `tools/build.py` | Applies every translation and recompresses |
| `tools/scriptfmt.py`, `tools/lz.py` | Script string-table format; Nintendo LZ10/LZ11 |
| `tools/dol.py`, `tools/dolstr.py` | Patch / list Shift-JIS strings in the main DOL |
| `tools/channel.py`, `tools/homemenu.py` | Channel banner and HOME Menu |
| `tools/regionfree.py` | Region free and fakesigned TMD |

No game data is included in this repository; you need your own copy of the game.

Copyright (c) 2026 quatric


---

## Contact

- Discord: https://discord.gg/GDsUqK498S
