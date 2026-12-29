#!/usr/bin/env python3
"""Move misplaced episode rows into the correct 逐集紀錄 table.

A backfill appended the S01E12 row to the END of the FILE, which happened
to be a different table -- the 2-column "口語特色" bullet list -- so the row
landed in the wrong table and broke its shape.

This script finds any `| [[s01eNN]] | ...` row that sits in a table whose
header is NOT the 逐集紀錄 header, removes it, and re-inserts it at the end
of the 逐集紀錄 table (the table whose header is `| 集 | 主線 | 代表台詞 | 口語特色 |`).

Usage:
    python3 scripts/fix_episode_row_placement.py --dry-run
    python3 scripts/fix_episode_row_placement.py
"""
import argparse
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
CHARS = os.path.join(ROOT, "entities", "characters")

EPISODE_HEADER = "| 集 | 主線 | 代表台詞 | 口語特色 |"
SEP = re.compile(r"^\|[-:| \t]+\|$")
EP_ROW = re.compile(r"^\|\s*\[\[s\d\de\d\d\]\]")


def cells(line):
    return line.strip().strip("|").count("|") + 1


def find_tables(lines):
    """Return [(start, end, ncols)] for every markdown table."""
    out = []
    i = 0
    while i < len(lines):
        if lines[i].startswith("|") and i + 1 < len(lines) and SEP.match(lines[i + 1]):
            hdr = cells(lines[i])
            j = i + 2
            while j < len(lines) and lines[j].startswith("|"):
                j += 1
            out.append((i, j - 1, hdr))
            i = j
        else:
            i += 1
    return out


def process(path, dry):
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()

    # locate the 逐集紀錄 table
    target = None
    for i, ln in enumerate(lines):
        if ln.strip() == EPISODE_HEADER:
            j = i + 2
            while j < len(lines) and lines[j].startswith("|"):
                j += 1
            target = (i, j - 1)
            break
    if target is None:
        return []

    moves = []
    for (s, e, ncols) in find_tables(lines):
        if s == target[0]:
            continue
        for k in range(s, e + 1):
            if EP_ROW.match(lines[k]):
                moves.append((k, lines[k], ncols))

    if not moves:
        return []

    name = os.path.basename(path)
    for lineno, row, ncols in moves:
        print(f"   {name}:{lineno+1}  misplaced row in a {ncols}-col table -> "
              f"moving to 逐集紀錄")
        if dry:
            continue
        lines.pop(lineno)
        # recompute the target after the pop
        for i, ln in enumerate(lines):
            if ln.strip() == EPISODE_HEADER:
                j = i + 2
                while j < len(lines) and lines[j].startswith("|"):
                    j += 1
                lines.insert(j, row)
                break
    if not dry:
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    return moves


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    total = 0
    for fn in sorted(os.listdir(CHARS)):
        if not fn.endswith(".md"):
            continue
        path = os.path.join(CHARS, fn)
        total += len(process(path, args.dry_run))

    print(f"\nrows moved: {total}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
