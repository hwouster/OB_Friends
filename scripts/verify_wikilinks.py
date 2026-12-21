#!/usr/bin/env python3
"""Find dead [[wikilinks]] across the whole vault, Obsidian-style.

A link resolves if a file exists whose basename OR whose vault-relative path
(viawikilink) matches the target. Run from anywhere:

    python3 scripts/verify_wikilinks.py
    python3 scripts/verify_wikilinks.py --verbose

Exit code 1 if any dead link is found.
"""
import argparse
import glob
import os
import re
import sys

V = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINK_RX = re.compile(r"\[\[([^\]|]+)(?:\|[^\]]*)?\]\]")

# Third-party / tooling directories must never take part in vault checks.
# node_modules in particular ships .md files with wikilink-like syntax that
# produces phantom "dead link" reports.
EXCLUDE_DIRS = {"node_modules", ".git", ".obsidian", "dist", "build", "__pycache__"}


def _strip_code(txt: str) -> str:
    """Blank out inline-code spans and fenced code blocks.

    Obsidian does not resolve a wikilink that sits inside backticks, and
    neither should this checker. Without this, any page that *documents*
    wikilink syntax (e.g. log.md quoting a third-party README's `[[.ch.]]`)
    is reported as a dead link — a false positive that masks real ones.
    """
    # fenced blocks (``` ... ```), including an unterminated trailing fence
    txt = re.sub(r"```.*?```", lambda m: " " * len(m.group(0)), txt, flags=re.S)
    txt = re.sub(r"```.*$", lambda m: " " * len(m.group(0)), txt, flags=re.S)
    # inline code spans
    txt = re.sub(r"`[^`\n]*`", lambda m: " " * len(m.group(0)), txt)
    return txt


def _md_files():
    for p in glob.glob(os.path.join(V, "**", "*.md"), recursive=True):
        rel = os.path.relpath(p, V).replace(os.sep, "/")
        parts = rel.split("/")
        if any(part in EXCLUDE_DIRS for part in parts):
            continue
        yield p, rel


def resolve_table():
    names, rels = set(), set()
    for p, rel in _md_files():
        stem = os.path.splitext(os.path.basename(rel))[0]
        names.add(stem.lower())
        rels.add(rel[:-3].lower())
    return names, rels


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verbose", action="store_true", help="list every file's link count")
    args = ap.parse_args()

    names, rels = resolve_table()
    dead = {}
    per_file = []

    for p, rel in sorted(_md_files()):
        txt = open(p, encoding="utf-8", errors="replace").read()
        links = [m.strip() for m in LINK_RX.findall(_strip_code(txt))]
        eps = sorted({l for l in links if re.fullmatch(r"s\d\de\d\d", l)})
        per_file.append((rel, len(links), eps))
        for l in links:
            if l.lower() not in names and l.lower() not in rels:
                dead.setdefault(rel, set()).add(l)

    total = sum(len(v) for v in dead.values())
    print(f"markdown files : {len(per_file)}")
    print(f"dead wikilinks : {total}")
    for f, ls in dead.items():
        print(f"  {f}: {sorted(ls)}")

    if args.verbose:
        print("\nper-file link coverage")
        for rel, n, eps in per_file:
            if "/raw/" in rel:
                continue
            print(f"  {rel:52s} links={n:3d} episodes={len(eps)}")

    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())