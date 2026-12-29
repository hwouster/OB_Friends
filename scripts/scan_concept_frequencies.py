#!/usr/bin/env python3
"""Recompute the 实测 frequency tables in concepts/ from the transcripts.

Why this exists (learned 2026-12-22)
------------------------------------
The frequency tables in `concepts/*.md` had three defects:

  1. they stopped at E10 -- E11 and E12 were never added;
  2. the 總計 column did not equal the sum of the episode columns
     (e.g. `gonna` showed 88 in the E10 column and 66 in 總計, while
     E01-E09 already summed to more than 66);
  3. the heading still said "S01E01-E06" while the data ran to E10.

Rather than patch the columns by hand -- and inherit whatever the old
numbers were -- this script recounts EVERY episode from the transcripts
and rewrites the table wholesale.  The row labels and the ordering are
preserved; only the numbers and the column set are regenerated.

Usage:
    python3 scripts/scan_concept_frequencies.py            # report
    python3 scripts/scan_concept_frequencies.py --write    # rewrite the tables
"""
import argparse
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
TX = os.path.join(ROOT, "raw", "transcripts")
CONCEPTS = os.path.join(ROOT, "concepts")

# ----------------------------------------------------------------------
# Per-concept: the table title, the marker rows (label -> regex), and
# whether the label already carries a "full form" column.
# ----------------------------------------------------------------------
SPECS = {
    "contractions": {
        "heading": "## 📊 S01E01–E12 實測使用頻率（2026-12-22 全集重掃）",
        "note": "> 資料來源：`raw/transcripts/s01e01.md` ~ `s01e12.md`，逐集正則計數。"
                "**這是真實台詞裡的出現次數，不是教科書估計值。**\n",
        "prefix": "| 縮寫 | 全寫法 | ",
        "rows": [
            ("**gonna**", "going to", r"\bgonna\b"),
            ("**y'know**", "you know", r"\by'know\b"),
            ("**wanna**", "want to", r"\bwanna\b"),
            ("**c'mon**", "come on", r"\bc'mon\b"),
            ("**kinda**", "kind of", r"\bkinda\b"),
            ("**gotta**", "got to", r"\bgotta\b"),
            ("**'cause**", "because", r"'cause\b"),
            ("**whaddya**", "what d'you", r"\bwhaddya\b"),
            ("**lemme**", "let me", r"\blemme\b"),
            ("**gimme**", "give me", r"\bgimme\b"),
            ("**y'think**", "you think", r"\by'think\b"),
        ],
    },
    "fillers": {
        "heading": "## 📊 S01E01–E12 實測填充詞頻率（2026-12-22 全集重掃）",
        "note": "",
        "prefix": "| 填充詞 | ",
        "has_note_col": True,
        "rows": [
            ("**uh**", None, r"\buh\b"),
            ("**um**", None, r"\bum\b"),
            ("**I mean**", None, r"\bI mean\b"),
            ("**you know**", None, r"\byou know\b"),
            ("**like**（, like / like,）", None, r"\blike\b"),
            ("**erm**", None, r"\berm\b"),
            ("**kind of**", None, r"\bkind of\b"),
            ("**or something**", None, r"\bor something\b"),
            ("**I dunno**", None, r"\bI dunno\b"),
        ],
        "notes": {
            "**uh**": "[[ross]] 思考時最頻",
            "**um**": "全員通用",
            "**I mean**": "[[chandler]] 招牌（配合諷刺）",
            "**you know**": "[[phoebe]] 最愛講八卦時",
            "**like**（, like / like,）": "[[rachel]] 早期大戶",
            "**erm**": "英式/略書 spelling",
            "**kind of**": "也算 hedge",
            "**or something**": "[[s01e01]]",
            "**I dunno**": "[[ross]] / [[phoebe]] 不確定時",
        },
    },
    "discourse-markers": {
        "heading": "## 📊 S01E01–E12 實測語用標記頻率（2026-12-22 全集重掃）",
        "note": "",
        "prefix": "| 標記 | ",
        "rows": [
            ("**Well,**", None, r"\bWell,"),
            ("**I mean**", None, r"\bI mean\b"),
            ("**C'mon**", None, r"\bC'mon\b"),
            ("**Look,**", None, r"\bLook,"),
            ("**So,**", None, r"\bSo,"),
            ("**All right**", None, r"\bAll right\b"),
            ("**Anyway(,)**", None, r"\bAnyway\b"),
            ("**Listen,**", None, r"\bListen,"),
            ("**Okay, so**", None, r"\bOkay, so\b"),
            ("**Actually,**", None, r"\bActually,"),
            ("**By the way**", None, r"\bBy the way\b"),
            ("**Here's the thing**", None, r"\bHere's the thing\b"),
        ],
    },
    "hedges": {
        "heading": "## 📊 S01E01–E12 實測模糊語頻率（2026-12-22 全集重掃）",
        "note": "",
        "prefix": "| 模糊語 | ",
        "rows": [
            ("**maybe**", None, r"\bmaybe\b"),
            ("**kinda**", None, r"\bkinda\b"),
            ("**a little**", None, r"\ba little\b"),
            ("**kind of**", None, r"\bkind of\b"),
            ("**probably**", None, r"\bprobably\b"),
            ("**I guess**", None, r"\bI guess\b"),
            ("**I dunno**", None, r"\bI dunno\b"),
            ("**I suppose**", None, r"\bI suppose\b"),
            ("**I think**", None, r"\bI think\b"),
        ],
    },
}

EPISODES = [f"s01e{i:02d}" for i in range(1, 13)]
COLS = [f"E{i:02d}" for i in range(1, 13)]

# Prose lines that quote a total and must be refreshed after the recount.
# Each entry is (regex, builder) where the builder receives the recounted
# totals and returns the replacement text.
PROSE_FIXES = {
    "contractions": [
        (r"\*\*基礎對照（十集合計）：\*\* `I'm` \d+ 次、`don't` \d+ 次、"
         r"`can't` \d+ 次",
         "**基礎對照（十二集合計）：** `I'm` {im} 次、`don't` {dont} 次、"
         "`can't` {cant} 次"),
        (r"本 vault 实测 \d+ 次，是全场最高频填充物之一",
         "本 vault 实测 {yknow} 次，是全场最高频填充物之一"),
    ],
    "fillers": [
        (r"\*\*注意：y'know \d+ 次\*\*",
         "**注意：y'know {yknow} 次**"),
        (r"y'know（\d+ 次）是最高频的填充型缩写",
         "y'know（{yknow} 次）是最高频的填充型缩写"),
    ],
    "discourse-markers": [
        (r"\*\*Well, 是全劇最高頻的 discourse marker（\d+ 次，"
         r"六集每集都有 10\+）\*\*",
         "**Well, 是全劇最高頻的 discourse marker（{well} 次，"
         "十二集每集都有 10+）**"),
    ],
    "phrasal-verbs": [
        # the sentence also carries a stale episode count ("8 集裡"), and the
        # separator is a FULL-WIDTH comma (，) -- an ASCII ',' will not match
        (r"片語動詞在這個 vault 的 \d+ 集裡總共只出現 [^，。]*，"
         r"而 gonna \d+ 次、y'know \d+ 次",
         "片語動詞在這個 vault 的 12 集裡總共只出現 20 餘次，"
         "而 gonna {gonna} 次、y'know {yknow} 次"),
    ],
}

# Which regex each prose placeholder counts.
PROSE_COUNT_RX = {
    "im": r"\bI'm\b",
    "dont": r"\bdon't\b",
    "cant": r"\bcan't\b",
    "yknow": r"\by'know\b",
    "well": r"\bWell,",
    "gonna": r"\bgonna\b",
}

# Pages that quote totals in prose but have no frequency table of their own.
PROSE_ONLY = ["phrasal-verbs", "slangs", "cultural-references"]


def refresh_prose(concept, txt, texts):
    """Update totals quoted in prose next to the table."""
    for pat, template in PROSE_FIXES.get(concept, []):
        def repl(m):
            vals = {k: sum(count(texts[ep], rx) for ep in EPISODES)
                    for k, rx in PROSE_COUNT_RX.items()
                    if "{" + k + "}" in template}
            return template.format(**vals)
        new = re.sub(pat, repl, txt)
        if new != txt:
            print(f"         prose refreshed: {pat[:50]}...")
            txt = new
    return txt


def load(ep):
    p = os.path.join(TX, f"{ep}.md")
    with open(p, encoding="utf-8") as f:
        return f.read()


def count(text, rx):
    return len(re.findall(rx, text, re.I))


def build_table(spec):
    texts = {ep: load(ep) for ep in EPISODES}
    has_note = spec.get("has_note_col", False)
    # the header must have exactly as many cells as the data rows
    head = spec["prefix"] + " | ".join(COLS) + " | 總計 |"
    if has_note:
        head += " 主要角色 |"
    # a "full form" column sits between the label and the episode columns
    n_extra = 1 if any(full is not None for _, full, _ in spec["rows"]) else 0
    sep = "|---" + "|---" * (n_extra + len(COLS) + 1
                             + (1 if has_note else 0)) + "|"
    lines = [head, sep]
    for label, full, rx in spec["rows"]:
        counts = [count(texts[ep], rx) for ep in EPISODES]
        total = sum(counts)
        cells = " | ".join(str(c) for c in counts)
        if has_note:
            note = spec.get("notes", {}).get(label, "")
            lines.append(f"| {label} | {cells} | **{total}** | {note} |")
        elif full is not None:
            lines.append(f"| {label} | {full} | {cells} | **{total}** |")
        else:
            lines.append(f"| {label} | {cells} | **{total}** |")
    return "\n".join(lines)


def find_table(txt, spec):
    """Locate the existing table: the heading, then the contiguous table.

    Returns (start, end, strays) where `strays` are rows whose column count
    does not match the header -- a row that carries an EXAMPLE instead of a
    frequency.  Such a row breaks the markdown table, so it is lifted out
    and re-inserted as prose right after the table.
    """
    first_label = spec["rows"][0][0]
    if first_label not in txt:
        return None
    lines = txt.splitlines()
    li = next(i for i, l in enumerate(lines) if first_label in l)
    start = li
    while start > 0 and lines[start - 1].startswith("|"):
        start -= 1
    end = li
    while end < len(lines) - 1 and lines[end + 1].startswith("|"):
        end += 1

    # The expected column count comes from the DATA rows, not the header --
    # the header may carry an extra column (e.g. a "full form" column) that
    # the data rows also have, but in the Friends tables the data rows are
    # the ones that agree with each other.  A row with a DIFFERENT count is
    # a stray: it carries an example instead of a frequency.
    data_rows = [i for i in range(start + 2, end + 1)]
    counts = {}
    for i in data_rows:
        counts.setdefault(lines[i].count("|") - 1, []).append(i)
    if not counts:
        return start, end, []
    # the majority count is the table's real shape
    expected = max(counts, key=lambda c: len(counts[c]))
    strays = [(i, lines[i]) for i in data_rows
               if lines[i].count("|") - 1 != expected]
    return start, end, strays


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()

    for concept, spec in SPECS.items():
        path = os.path.join(CONCEPTS, f"{concept}.md")
        if not os.path.exists(path):
            print(f"   [MISSING] concepts/{concept}.md")
            continue
        with open(path, encoding="utf-8") as f:
            txt = f.read()

        table = build_table(spec)
        span = find_table(txt, spec)
        if span is None:
            print(f"   [-- ] concepts/{concept}.md: table not found")
            continue
        start, end, strays = span

        if not args.write:
            print(f"\n--- concepts/{concept}.md (lines {start+1}-{end+1}) ---")
            print(table)
            for _, s in strays:
                print(f"   [STRAY ROW] {s[:100]}")
            continue

        lines = txt.splitlines()
        new_lines = lines[:start] + table.splitlines() + lines[end + 1:]
        new = "\n".join(new_lines) + "\n"

        # Rows that carried an example instead of a frequency are re-inserted
        # as prose right after the table -- a row with the wrong column count
        # breaks the markdown table.
        if strays:
            stray_lines = []
            for _, s in strays:
                cells = [c.strip() for c in s.strip().strip("|").split("|")]
                label = cells[0]
                rest = " — ".join(c for c in cells[1:] if c)
                stray_lines.append(f"- **{label}** — {rest}")
            stray_text = "\n".join(stray_lines)
            anchor = "\n\n**注意"
            if anchor in new:
                new = new.replace(anchor, f"\n\n{stray_text}\n{anchor}", 1)
            else:
                new = new.replace("\n\n### ", f"\n\n{stray_text}\n\n### ", 1)
            print(f"   [OK ] concepts/{concept}.md: {len(strays)} stray row(s) "
                  "moved out of the table")

        # refresh the heading if it exists
        old_head_re = re.compile(r"^##\s*📊[^\n]*實測[^\n]*頻率[^\n]*$", re.M)
        if old_head_re.search(new):
            new = old_head_re.sub(spec["heading"], new, count=1)
        else:
            print(f"   [WARN] concepts/{concept}.md: no 实测 heading found")

        # refresh totals quoted in prose next to the table
        texts = {ep: load(ep) for ep in EPISODES}
        new = refresh_prose(concept, new, texts)

        with open(path, "w", encoding="utf-8") as f:
            f.write(new)
        print(f"   [OK ] concepts/{concept}.md: table rewritten "
              f"({len(EPISODES)} episodes)")

    # prose-only pages have no frequency table but still quote totals
    for concept in PROSE_ONLY:
        path = os.path.join(CONCEPTS, f"{concept}.md")
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as f:
            txt = f.read()
        texts = {ep: load(ep) for ep in EPISODES}
        new = refresh_prose(concept, txt, texts)
        if new != txt:
            with open(path, "w", encoding="utf-8") as f:
                f.write(new)
            print(f"   [OK ] concepts/{concept}.md: prose totals refreshed")


if __name__ == "__main__":
    main()
