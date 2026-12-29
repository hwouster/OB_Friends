#!/usr/bin/env python3
"""Repair malformed markdown table rows across the vault.

Two defects are fixed:

1. **Rows with an extra cell.** A row like

       | [[s01e09]] | *"Hey, Monica, I got a question."* | [[joey]] | ★ 招呼 + ... |

   has 4 cells where the header has 3.  The stray `|` splits one cell into
   two.  The fix is to merge the extra cell into the previous one with a
   space, which preserves every word and restores the table shape.

2. **Exact duplicate rows.** Two identical rows (e.g. the same quote
   listed twice) are collapsed to one.

Usage:
    python3 scripts/fix_table_rows.py --dry-run
    python3 scripts/fix_table_rows.py
"""
import argparse
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SEP = re.compile(r"^\|[-:| \t]+\|$")


def cells(line):
    return line.strip().strip("|").count("|") + 1


def split_row(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def build_row(cs):
    return "| " + " | ".join(cs) + " |"


def _has_code_pipe(row):
    """True if a `|` sits inside a code span -- splitting there would corrupt
    the command (shell pipes, regex alternation)."""
    for m in re.finditer(r"`[^`]*`", row):
        if "|" in m.group(0):
            return True
    # a fenced code block cannot appear inside a table row, but a bare
    # `cmd | cmd` outside backticks is also unsafe to split
    if row.count("`") % 2 == 0 and "|" in row:
        # no inline code at all -> the extra pipes are real cell separators
        if not re.search(r"`[^`]*`", row):
            return False
    return False


def fix_file(path, dry):
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()

    changes = []
    i = 0
    out = []
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("|") and i + 1 < len(lines) and SEP.match(lines[i + 1]):
            hdr = cells(ln)
            # A row whose cells contain code spans with a literal `|` (shell
            # pipes, regex alternation) will not split cleanly -- skip those
            # rows rather than corrupt the command inside them.
            out.append(ln)
            out.append(lines[i + 1])
            j = i + 2
            seen = set()
            while j < len(lines) and lines[j].startswith("|"):
                row = lines[j]
                c = cells(row)
                if c != hdr and _has_code_pipe(row):
                    changes.append((j + 1, f"{c} cells -> {hdr} SKIPPED "
                                             "(contains a `|` inside code)",
                                    row, None))
                    out.append(row)
                    j += 1
                    continue
                if c < hdr:
                    # The row is MISSING cells (e.g. a 3-column header with
                    # 2-cell rows).  Pad it with empty cells -- never merge,
                    # because the cells carry distinct meanings.
                    cs = split_row(row)
                    fixed = cs + [""] * (hdr - c)
                    new = build_row(fixed)
                    changes.append((j + 1, f"{c} cells -> {hdr} (padded)",
                                    row, new))
                    row = new
                elif c > hdr:
                    cs = split_row(row)
                    # merge the extra cells into the last one
                    fixed = cs[:hdr - 1] + [" ".join(cs[hdr - 1:])]
                    new = build_row(fixed)
                    changes.append((j + 1, f"{c} cells -> {hdr} (merged)",
                                    row, new))
                    row = new
                key = row.strip()
                if key in seen:
                    changes.append((j + 1, "duplicate row removed", row, None))
                    j += 1
                    continue
                seen.add(key)
                out.append(row)
                j += 1
            i = j
            continue
        out.append(ln)
        i += 1

    if changes and not dry:
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(out) + "\n")
    return changes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    total = 0
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames
                       if d not in {".git", ".obsidian", "node_modules",
                                    "__pycache__", ".anki-probe"}]
        for fn in sorted(filenames):
            if not fn.endswith(".md"):
                continue
            path = os.path.join(dirpath, fn)
            rel = os.path.relpath(path, ROOT)
            for lineno, what, old, new in fix_file(path, args.dry_run):
                print(f"   {rel}:{lineno}  {what}")
                if new:
                    print(f"      - {old[:110]}")
                    print(f"      + {new[:110]}")
                total += 1

    print(f"\nrows fixed: {total}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
