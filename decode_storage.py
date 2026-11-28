#!/usr/bin/env python3
"""
decode_storage.py — recover the constants a minecraft2shell face writes into
FreeType's persistent glyfStorage.

Encoding, verified against all 144 faces:

    storage[i] = (a << 16) | b          with a, b pushed as two PUSHW immediates

Reading that 32-bit cell back as little-endian bytes yields either

    ANSI     : 4 single-byte chars  ("calc" / ".exe" / "WinE" / "xec\\0")
    UTF-16LE : 2 wide chars         ("ke" / "rn" / "el" / "32" / ".d" / "ll")

This script does pattern matching rather than stack emulation. Every constant
that survives into the bytecode is recoverable this way; cells built from
runtime `GC` values are simply not listed.

Usage:
    python decode_storage.py deferred-000.ttf
    python decode_storage.py deferred-000.ttf --raw
"""
import argparse
import re
import struct
import sys

from fontTools.ttLib import TTFont


def tokenize(asm):
    """Flatten the assembly into ('N', int) / ('O', opcode) tokens."""
    toks = []
    for line in asm:
        text = line.strip()
        if text.startswith(("PUSHB", "PUSHW")):
            continue
        if re.fullmatch(r"-?\d+", text):
            toks.append(("N", int(text)))
            continue
        m = re.match(r"([A-Z0-9_]+)", text)
        if m:
            toks.append(("O", m.group(1)))
    return toks


def extract_pairs(toks):
    """
    Find every node of the shape

        PUSHW idx, PUSHW a, PUSHW 16384, MUL, PUSHW 16384, MUL,
        PUSHW b, ADD, WS

    and return [(idx, a, b), ...].

    The two MULs by 16384 are the original author's 64-bit address arithmetic.
    For string cells the meaningful packing is (a << 16) | b, which is what we
    reassemble here.
    """
    out = []
    n = len(toks)
    for i in range(n - 8):
        if (
            toks[i][0] == "N"
            and toks[i + 1][0] == "N"
            and toks[i + 2] == ("N", 16384)
            and toks[i + 3] == ("O", "MUL")
            and toks[i + 4] == ("N", 16384)
            and toks[i + 5] == ("O", "MUL")
            and toks[i + 6][0] == "N"
            and toks[i + 7] == ("O", "ADD")
            and toks[i + 8] == ("O", "WS")
        ):
            out.append((toks[i][1], toks[i + 1][1], toks[i + 6][1]))
    return out


def cell_bytes(a, b):
    value = ((a & 0xFFFF) << 16) | (b & 0xFFFF)
    return struct.pack("<I", value)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("font")
    ap.add_argument("--raw", action="store_true", help="also show every cell")
    args = ap.parse_args()

    font = TTFont(args.font)
    pairs = extract_pairs(tokenize(font["fpgm"].program.getAssembly()))

    print(f"# {args.font}")
    print(f"# constant cells recovered: {len(pairs)}")
    print()

    if args.raw:
        for idx, a, b in pairs:
            cell = cell_bytes(a, b)
            ansi = "".join(chr(c) if 32 <= c < 127 else "." for c in cell)
            print(f"[{idx:6d}] a={a:6d} b={b:6d}  bytes={cell.hex()}  ansi='{ansi}'")
        print()

    # group consecutive indices, decode each run both ways
    pairs.sort()
    runs = []
    cur = []
    prev = None
    for item in pairs:
        if prev is not None and item[0] != prev + 1:
            runs.append(cur)
            cur = []
        cur.append(item)
        prev = item[0]
    if cur:
        runs.append(cur)

    print("=== runs (ANSI / UTF-16LE) ===")
    for run in runs:
        raw = b"".join(cell_bytes(a, b) for _i, a, b in run)
        ansi = "".join(chr(c) if 32 <= c < 127 else "." for c in raw)
        try:
            wide = raw.decode("utf-16-le", "replace")
            wide = "".join(c if c.isprintable() else "." for c in wide)
        except Exception:
            wide = ""
        start = run[0][0]
        ansi_hits = sum(1 for c in raw if 32 <= c < 127)
        wide_hits = sum(1 for c in wide if c.isprintable() and c != ".")

        if ansi_hits >= 3 or wide_hits >= 3:
            print(f"[{start:6d}] ANSI: {ansi}")
            if wide_hits >= 3:
                print(f"          UTF16: {wide}")


if __name__ == "__main__":
    main()