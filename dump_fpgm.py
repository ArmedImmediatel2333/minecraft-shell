#!/usr/bin/env python3
"""
dump_fpgm.py — print the hinting programs of a TrueType face as assembly.

Usage:
    python dump_fpgm.py deferred-000.ttf > face000.asm
"""
import sys

from fontTools.ttLib import TTFont


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: dump_fpgm.py <font.ttf>")

    font = TTFont(sys.argv[1])

    print(f"# file: {sys.argv[1]}")
    print(f"# tables: {sorted(font.keys())}")
    for key in ("maxp",):
        if key in font:
            tbl = font[key]
            for attr in ("numGlyphs", "maxStackElements", "maxZones"):
                if hasattr(tbl, attr):
                    print(f"# {key}.{attr} = {getattr(tbl, attr)}")
    print()

    for key in ("fpgm", "prep"):
        if key not in font:
            continue
        prog = font[key].program
        asm = prog.getAssembly()
        print(f"=== {key}  ({len(asm)} instructions) ===")
        for i, line in enumerate(asm):
            print(f"{i:6d}  {line}")
        print()

    for name in font.getGlyphOrder():
        glyph = font["glyf"][name]
        prog = getattr(glyph, "program", None)
        if prog is None:
            continue
        asm = prog.getAssembly()
        if not asm:
            continue
        print(f"=== glyph {name}  ({len(asm)} instructions) ===")
        for i, line in enumerate(asm):
            print(f"{i:6d}  {line}")
        print()


if __name__ == "__main__":
    main()