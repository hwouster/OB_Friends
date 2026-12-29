#!/usr/bin/env python3
"""Add the missing `### S01E11 — ...` sections to the pattern pages.

E12 already has its own section in every pattern page; E11 only got a
one-line entry in the frequency list.  This adds the dedicated section
with verbatim quotes.

Every quote here is taken from raw/transcripts/s01e11.md and is checked
against it with the same rule verify_quotes.py uses.

Usage:
    python3 scripts/backfill_patterns_e11.py --dry-run
    python3 scripts/backfill_patterns_e11.py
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
EP = "s01e11"
TITLE = "The One With Mrs. Bing"

# pattern file -> (section heading, list of (speaker, needle) pairs)
# The needle identifies the line; the quote itself is pulled verbatim.
PLAN = {
    "greetings": {
        "heading": "見面招呼與作家式的寒暄",
        "items": [
            ("Rachel", "hi sweetie"),
            ("Mrs. Bing", "slugger"),
            ("Phoebe", "Hey Rach"),
            ("Rachel", "we're late"),
        ],
        "notes": [
            "**hi sweetie** ——見到長輩先用暱稱開門，是社交的暖場",
            "**slugger** 一語雙關：既是稱呼，也預告她「有祕密」",
            "**Hey Rach.** ——縮寫式的熟稔招呼，日常場合最常見",
            "道歉式開場——**we're late** 開頭就進入社交協商",
        ],
    },
    "small-talk": {
        "heading": "作家式閒聊與自嘲",
        "items": [
            ("Rachel", "Thought I'd give it a shot"),
            ("Mrs. Bing", "sold a hundred million copies"),
            ("Chandler", "no-one knows the crap I go through"),
            ("Phoebe", "What about Glen"),
        ],
        "notes": [
            "**Thought I'd give it a shot** ——謙虛式自我介紹，開頭就把期待壓低",
            "用**銷量**開場自我介紹——Mrs. Bing 的炫耀永遠是數字先行",
            "**the crap I go through** ——與至親相處的疲憊感，是抱怨型閒聊",
            "**What about Glen? He could be a Glen.** ——把陌生人拉進對話的提問法",
        ],
    },
    "apologizing": {
        "heading": "Mrs. Bing 的道歉四段式",
        "items": [
            ("Mrs. Bing", "I'm sorry, honey"),
            ("Ross", "I'm sorry, I kissed your mom"),
            ("Monica", "Oh, sorry"),
        ],
        "notes": [
            "**道歉 → 自我貶低 → 保證 → 請求確認** 的完整四段式，本集最完整的一次道歉",
            "**I did it, it was me** ——先認罪再道歉，最誠實也最無處可躲的版本",
            "**Oh, sorry.** ——兩個字的極簡道歉，日常場合的最小單位",
        ],
    },
    "disagreeing": {
        "heading": "反駁與辯解",
        "items": [
            ("Ross", "you're not gonna talk to her"),
            ("Chandler", "You can say that because she's not your mom"),
            ("Joey", "You don't kiss your friend's mom"),
        ],
        "notes": [
            "**you're not gonna talk to her** ——用將來式表達當下的情緒決斷",
            "**You can say that because she's not your mom.** ——以「你可以說，因為…」反擊對方的特權",
            "**Joey Code** 的邏輯推演——用一套虛構規則解釋禁忌",
        ],
    },
    "workplace": {
        "heading": "作家訪談與出版業的職場語",
        "items": [
            ("Jay Leno", "you being arrested"),
            ("Mrs. Bing", "three hundred twenty-five pages"),
            ("Chandler", "Weekend At Bernie's is on Showtime"),
        ],
        "notes": [
            "採訪式追問——**you being arrested in London?** 略帶冒犯的娛樂產業提問",
            "用**頁數**講出版業：*People will not turn three hundred twenty-five pages for a Paolo.*",
            "**Showtime, HBO, and Cinemax** ——把三個頻道串成一氣呵成的抱怨",
        ],
    },
}


def find_line(ep, speaker, needle):
    """Return the verbatim line by `speaker` containing `needle`."""
    blob = load_blob(os.path.join(ROOT, "raw", "transcripts", f"{ep}.md"))
    needle_l = needle.lower()
    for sp, text in load_transcript(ep):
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
        return sp, text
    return None, None


def build_section(fname, spec):
    lines = [f"### S01E11 — {spec['heading']}"]
    for (speaker, needle), note in zip(spec["items"], spec["notes"]):
        sp, text = find_line(EP, speaker, needle)
        if text is None:
            print(f"   [MISS] {fname}: {speaker} / {needle!r}")
            continue
        lines.append(f"- **{sp}**：*\"{text}\"*"
                     + (f" — {note}" if note else ""))
    return "\n".join(lines)


def insert_section(path, section, ep):
    with open(path, encoding="utf-8") as f:
        txt = f.read()

    if re.search(rf"^###\s+S01E\d\d\s+—", txt, re.M) and \
            re.search(rf"^###\s+{ep.upper()}\s+—", txt, re.M):
        return False, "already present"

    # insert after the 出现集数 list, before 相关连结
    anchor = "## 相关连结"
    if anchor not in txt:
        anchor = "## 相關連結"
    if anchor not in txt:
        return False, "NO ANCHOR"
    head, tail = txt.split(anchor, 1)
    head = head.rstrip("\n")
    new = f"{head}\n\n{section}\n\n{anchor}{tail}"
    with open(path, "w", encoding="utf-8") as f:
        f.write(new)
    return True, "inserted"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    for fname, spec in PLAN.items():
        path = os.path.join(ROOT, "patterns", f"{fname}.md")
        if not os.path.exists(path):
            print(f"   [MISSING] patterns/{fname}.md")
            continue
        section = build_section(fname, spec)
        if args.dry_run:
            print(f"\n--- patterns/{fname}.md ---")
            print(section)
            continue
        ok, msg = insert_section(path, section, EP)
        print(f"   [{'OK ' if ok else '-- '}] patterns/{fname}.md: {msg}")


if __name__ == "__main__":
    main()
