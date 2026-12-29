#!/usr/bin/env python3
"""Validate that every markdown table in the vault has a consistent shape.

A markdown table whose rows disagree on the number of cells renders
broken in Obsidian: the extra cells either spill into a phantom column
or the row is silently truncated.  This happens when a backfill appends
a row with a different number of `|` than the table header.

The check:
  * a table starts at a `| ... |` line whose NEXT line is a separator
    (`|---|---|`)
  * every row of the table must have the same number of `|` as the
    header row
  * the separator row must have the same count as the header

Usage:
    python3 scripts/verify_table_shapes.py            # vault-wide
    python3 scripts/verify_table_shapes.py concepts/  # one dir
"""
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SEP = re.compile(r"^\|[-:| \t]+\|$")


def cells(line):
    """Number of cells in a markdown row (between the outer pipes)."""
    return line.strip().strip("|").count("|") + 1


def check_file(path):
    problems = []
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()

    i = 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("|") and i + 1 < len(lines) and SEP.match(lines[i + 1]):
            hdr = cells(ln)
            sep = cells(lines[i + 1])
            if hdr != sep:
                problems.append((i + 2, f"separator has {sep} cells, header has {hdr}"))
            j = i + 2
            while j < len(lines) and lines[j].startswith("|"):
                c = cells(lines[j])
                if c != hdr:
                    problems.append((j + 1, f"row has {c} cells, header has {hdr}"))
                j += 1
            i = j
        else:
            i += 1
    return problems


def main():
    targets = sys.argv[1:] or [".", "concepts", "patterns", "episodes",
                                "entities", "index.md", "log.md"]
    files = []
    for t in targets:
        p = t if os.path.isabs(t) else os.path.join(ROOT, t)
        if os.path.isfile(p):
            files.append(p)
            continue
        for dirpath, dirnames, filenames in os.walk(p):
            dirnames[:] = [d for d in dirnames
                           if d not in {".git", ".obsidian", "node_modules",
                                        "__pycache__", ".anki-probe"}]
            for fn in filenames:
                if fn.endswith(".md"):
                    files.append(os.path.join(dirpath, fn))

    files = sorted(set(files))
    total = 0
    for path in files:
        try:
            problems = check_file(path)
        except (OSError, UnicodeDecodeError):
            continue
        rel = os.path.relpath(path, ROOT)
        for lineno, msg in problems:
            print(f"   {rel}:{lineno}  {msg}")
            total += 1

    print(f"\nmarkdown files : {len(files)}")
    print(f"table problems : {total}")
    return 0 if total == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
