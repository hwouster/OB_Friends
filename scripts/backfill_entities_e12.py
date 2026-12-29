#!/usr/bin/env python3
"""Backfill the S01E12 side characters into the character pages.

E12's side characters (Carol 12 lines, Paolo 7, Susan 5) already have their
own pages, but `minor-characters.md` -- the index for characters who do NOT
qualify for their own page -- was never given its E12 rows.

S01E12's remaining one-line speakers are:
    Phoebe's Assistant  2 lines   -> index (below the 4-line threshold)
    Customer            1 line    -> index
    Guys / Girls        1 line    -> index (group lines)

Usage:
    python3 scripts/backfill_entities_e12.py --dry-run
    python3 scripts/backfill_entities_e12.py
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extract_concept_examples import (  # noqa: E402
    load_transcript, load_blob, verify_against_transcript, clean_line,
    strip_stage, STAGE,
)

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
EP = "s01e12"
MINOR = os.path.join(ROOT, "entities", "characters", "minor-characters.md")

# name -> (line count, one-line description)
ROWS = [
    ("Phoebe's Assistant", 2,
     '*"Oh, here comes your 3:00. I don\'t mean to sound unprofessional, but, yum"* '
     '— 按摩店的行程通知 + 一句輕浮的評論'),
    ("Customer", 1,
     '*"Hey, can we get some cappuccino over here?"* — 咖啡店場景的推動者'),
    ("Guys", 1,
     '*"Oooooo...."* — 群體反應（E12 的彩蛋場合）'),
    ("Girls", 1,
     '*"Yes, you\'re having a boy!"* — 揭曉性的一句群體驚呼'),
    ("Joey and Chandler", 6,
     '*"Hey Phoebe!"* / *"What is it?"* / *"Shut-out!!"* — 兩人合體的台詞示範'),
    ("Rachel and Phoebe", 1,
     '*"I\'m so sorry! No I\'m sorry! No I\'m sorry!"* — 互相道歉的喜劇節奏'),
]


def quote_line(speaker, needle):
    """Return the verbatim line by `speaker` containing `needle`."""
    blob = load_blob(os.path.join(ROOT, "raw", "transcripts", f"{EP}.md"))
    needle_l = needle.lower()
    for sp, text in load_transcript(EP):
        if sp != speaker:
            continue
        text = clean_line(text)
        text = strip_stage(text)
        if STAGE.match(text):
            continue
        if needle_l not in text.lower():
            continue
        if verify_against_transcript(text, blob) == "FAIL":
            continue
        return text
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    rows = []
    for name, count, desc in ROWS:
        # verify the quoted part of the description really is in the transcript
        m = re.search(r'\*"(.*?)"\*', desc, re.S)
        if m:
            needle = m.group(1)
            real = quote_line(name, needle.replace("\\'", "'"))
            if real is None:
                print(f"   [MISS] {name}: {needle!r}")
                continue
            desc = desc.replace(f'*"{needle}"*', f'*"{real}"*')
        rows.append((name, count, desc))

    if args.dry_run:
        for name, count, desc in rows:
            print(f"| [[{EP}]] | **{name}** | {count} | {desc} |")
        return

    with open(MINOR, encoding="utf-8") as f:
        txt = f.read()

    if f"[[{EP}]]" in txt:
        print("   [-- ] minor-characters.md: E12 rows already present")
        return

    block = "\n".join(
        f"| [[{EP}]] | **{name}** | {count} | {desc} |"
        for name, count, desc in rows)

    # insert at the end of the 逐集配角一览 table
    marker = "## 「All」—— 群戲台詞的獨立價值"
    if marker not in txt:
        marker = "## 相关连结"
    if marker not in txt:
        print("   [-- ] no anchor found")
        return
    head, tail = txt.split(marker, 1)
    head = head.rstrip("\n")
    new = f"{head}\n{block}\n\n{marker}{tail}"

    # keep the frontmatter's appears_in list current
    new = re.sub(r"appears_in: \[([^\]]*)\]",
                 lambda mm: "appears_in: [" + mm.group(1).rstrip()
                 + f", {EP}]",
                 new, count=1)
    new = re.sub(r"updated: \d{4}-\d{2}-\d{2}", "updated: 2026-12-22", new,
                 count=1)

    with open(MINOR, "w", encoding="utf-8") as f:
        f.write(new)
    print(f"   [OK ] minor-characters.md: {len(rows)} E12 rows inserted")


if __name__ == "__main__":
    main()
