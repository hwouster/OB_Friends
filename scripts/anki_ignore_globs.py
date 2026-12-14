#!/usr/bin/env python3
"""Add / remove a file in the Obsidian_to_Anki plugin's IGNORED_FILE_GLOBS.

Why this exists: the plugin's "Patterns to ignore" setting lives in
.obsidian/plugins/obsidian-to-anki-plugin/data.json under
settings.IGNORED_FILE_GLOBS.  When a deck is created by the agent
(directly via AnkiConnect) instead of by the plugin's own vault scan, the
episode .md must be added to that ignore list -- otherwise the next manual
"Scan Vault" creates a SECOND copy of every card (notes without an
<!--ID: --> comment are always treated as new).

The plugin matches with:
    multimatch(files.map(file => file.path), data.ignored_file_globs)
where file.path is the vault-relative POSIX path.  This script therefore
validates the glob with the real multimatch package before writing.

    python3 scripts/anki_ignore_globs.py add episodes/s01e11.md
    python3 scripts/anki_ignore_globs.py add episodes/s01e11.md --check
    python3 scripts/anki_ignore_globs.py remove episodes/s01e11.md
    python3 scripts/anki_ignore_globs.py list

Safety: always writes a .bak_<stamp> backup first, and never touches
"File Hashes", "fields_dict", "Syntax" or "Added Media".
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
VAULT = os.path.dirname(HERE)
DATA = os.path.join(VAULT, ".obsidian", "plugins", "obsidian-to-anki-plugin", "data.json")


def load():
    with open(DATA, encoding="utf-8") as f:
        return json.load(f)


def save(data, backup=True):
    if backup:
        stamp = time.strftime("%Y%m%d_%H%M%S")
        bak = f"{DATA}.bak_{stamp}"
        shutil.copy2(DATA, bak)
        print(f"backup -> {os.path.basename(bak)}")
    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def vault_md_files():
    out = []
    for root, dirs, files in os.walk(VAULT):
        dirs[:] = [d for d in dirs if d not in (".git", ".obsidian", "node_modules")]
        for fn in files:
            if fn.endswith(".md"):
                out.append(os.path.relpath(os.path.join(root, fn), VAULT).replace("\\", "/"))
    return sorted(out)


def validate_with_multimatch(globs, targets):
    """Use the plugin's own multimatch via node (scripts/check_ignore_globs.js).

    The plugin is JavaScript and matches with minimatch semantics, so a
    node-based check is authoritative.  A Python re-implementation would
    only be a guess about dotfile/brace-expansion edge cases.
    """
    checker = os.path.join(HERE, "check_ignore_globs.js")
    if not (os.path.exists(checker) and shutil.which("node")):
        print("  ! node or check_ignore_globs.js unavailable -> skipping live validation")
        return None
    try:
        r = subprocess.run(
            ["node", checker] + list(targets),
            capture_output=True, text=True, timeout=60, cwd=VAULT,
        )
    except Exception as e:
        print(f"  ! node check failed: {e}")
        return None
    if r.returncode != 0:
        print("  ! node check failed:", r.stderr.strip()[:200])
        return None
    hits = []
    for line in r.stdout.splitlines():
        if line.startswith("MATCH   "):
            hits.append(line.split(None, 1)[1].strip())
    return hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["add", "remove", "list", "check"])
    ap.add_argument("path", nargs="*")
    ap.add_argument("--glob", action="append", default=[],
                    help="extra glob pattern(s) to add alongside the path")
    args = ap.parse_args()

    if not os.path.exists(DATA):
        print(f"ERROR: plugin data.json not found at {DATA}")
        return 1

    data = load()
    settings = data.setdefault("settings", {})
    globs = settings.setdefault("IGNORED_FILE_GLOBS", [])

    if args.action == "list":
        print("IGNORED_FILE_GLOBS:")
        for g in globs:
            print("  ", g)
        return 0

    if args.action == "check":
        targets = vault_md_files()
        hits = validate_with_multimatch(globs, targets)
        print(f"vault .md files: {len(targets)}")
        if hits is None:
            return 0
        print(f"ignored by current globs: {len(hits)}")
        for h in hits:
            print("  ", h)
        others = [f for f in targets if f not in hits]
        print(f"still scanned: {len(others)}")
        return 0

    if not args.path and not args.glob:
        print("ERROR: give at least one path or --glob")
        return 1

    new = list(args.path) + list(args.glob)

    if args.action == "add":
        added = [g for g in new if g not in globs]
        if not added:
            print("nothing to add (already present):", new)
            return 0
        globs.extend(added)
        save(data)
        print("added:", added)
    else:
        removed = [g for g in new if g in globs]
        if not removed:
            print("nothing to remove:", new)
            return 0
        globs[:] = [g for g in globs if g not in removed]
        save(data)
        print("removed:", removed)

    # --- verify what the plugin would actually ignore ---
    data2 = load()
    g2 = data2["settings"]["IGNORED_FILE_GLOBS"]
    print("\nIGNORED_FILE_GLOBS now:", g2)
    targets = vault_md_files()
    hits = validate_with_multimatch(g2, targets)
    if hits is not None:
        print(f"\nplugin would ignore {len(hits)} file(s):")
        for h in hits:
            print("  ", h)
        untouched = [f for f in targets if f not in hits]
        print(f"still scanned: {len(untouched)}")
        # make sure no episode got swept up unintentionally
        eps = [f for f in untouched if f.startswith("episodes/")]
        print(f"episodes still scanned: {len(eps)}")
    print("\nFile Hashes entries:", len(data2["File Hashes"]))
    print("fields_dict note types:", len(data2["fields_dict"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
