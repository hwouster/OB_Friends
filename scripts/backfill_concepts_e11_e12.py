#!/usr/bin/env python3
"""Backfill real example sentences for S01E11 / S01E12 into concepts/.

The episodes' frequency lines existed, but the concept pages carried NO
real example sentences -- the deliverable contract requires a real quote,
not just a count.

This script:
  1. extracts verbatim quotes from raw/transcripts/<ep>.md
  2. verifies each one with the same rule verify_quotes.py uses
  3. inserts a dedicated `**[[s01eNN]]** — ...` section into each concept page
  4. is idempotent: a page that already has the section is left alone

Usage:
    python3 scripts/backfill_concepts_e11_e12.py --dry-run
    python3 scripts/backfill_concepts_e11_e12.py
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

# ---------------------------------------------------------------------------
# Per-episode concept plan: concept file -> (episode, section title, notes)
# Each concept gets the phenomena that episode actually shows.
# ---------------------------------------------------------------------------

PLAN = {
    "s01e11": {
        "title": "The One With Mrs. Bing",
        "concepts": {
            "contractions": {
                "head": "y'know ×17（本集最高）— 幾乎每一句都在用",
                "picks": [
                    ("y'know", 4),
                    ("c'mon", 2),
                    ("gimme", 1),
                ],
            },
            "fillers": {
                "head": "y'know ×17、Uh ×6、I mean ×4 — Mrs. Bing 的作家式口語",
                "picks": [
                    (r"\bI mean\b", 2),
                    (r"\bwell\b", 2),
                    (r"\bactually\b", 2),
                ],
            },
            "discourse-markers": {
                "head": "anyway / so / I mean — 對話轉場的主力",
                "picks": [
                    (r"\banyway\b", 2),
                    (r"\bso\b", 3),
                ],
            },
            "hedges": {
                "head": "kinda ×4、sorta — 把話說軟的緩衝詞",
                "picks": [
                    (r"\bkinda\b", 2),
                    (r"\bsorta\b", 2),
                    (r"\bmaybe\b", 2),
                ],
            },
            "phrasal-verbs": {
                "head": "look at ×3、grow up ×3、talk to ×2 — 本集片語動詞回升",
                "picks": [
                    (r"\bgrow up\b", 2),
                    (r"\blook at\b", 2),
                    (r"\bcome out of\b", 1),
                    (r"\bgo through\b", 1),
                ],
            },
            "slangs": {
                "head": "Joey Code、secondary character、complication — 本集自創語",
                "picks": [
                    (r"Bizarro World", 2),
                    (r"\bcode\b", 2),
                    (r"\bslugger\b", 1),
                ],
            },
            "cultural-references": {
                "head": "Weekend At Bernie's、Showtime/HBO/Cinemax、Paolo",
                "picks": [
                    (r"Weekend At Bernie's", 1),
                    (r"\bHBO\b", 1),
                    (r"\bPaolo\b", 2),
                ],
            },
        },
    },
    "s01e12": {
        "title": "The One With the Booze",
        "concepts": {
            "contractions": {
                "head": "don't ×18、it's ×15、you're ×11 — 最高頻的三個縮寫",
                "picks": [
                    ("don't", 3),
                    ("it's", 2),
                    ("you're gonna", 1),
                ],
            },
            "fillers": {
                "head": "um ×12、uh ×6、like ×9 — Phoebe 緊張時的 um 連發",
                "picks": [
                    (r"\bum\b", 3),
                    (r"\buh\b", 2),
                    (r"\blike\b", 2),
                ],
            },
            "discourse-markers": {
                "head": "so、well、okay — 轉場與思考停頓",
                "picks": [
                    (r"\bso\b", 3),
                    (r"\bwell\b", 2),
                    (r"\bokay\b", 2),
                ],
            },
            "hedges": {
                "head": "I guess、sort of、maybe — 委婉表態",
                "picks": [
                    (r"\bI guess\b", 2),
                    (r"\bsort of\b", 2),
                    (r"\bmaybe\b", 2),
                ],
            },
            "phrasal-verbs": {
                "head": "move out ×3、split it、make out of、heat up",
                "picks": [
                    (r"\bmove out\b", 2),
                    (r"\bsplit it\b", 1),
                    (r"\bmake out of\b", 1),
                    (r"\bheat up\b", 1),
                ],
            },
            "slangs": {
                "head": "lesbian、pig、booze — 本集用語",
                "picks": [
                    (r"\blesbian\b", 1),
                    (r"\bpig\b", 2),
                    (r"\bbooze\b", 1),
                ],
            },
            "cultural-references": {
                "head": "Buon Giorno、Lasagna、Massage Parlor",
                "picks": [
                    (r"Buon Giorno", 1),
                    (r"\blasagna\b", 1),
                    (r"[Mm]assage [Pp]arlor", 1),
                ],
            },
        },
    },
}

SECTION_RE = re.compile(
    rf"^\*\*\[\[s01e\d\d\]\]\*\* — ", re.M)


def quote(speaker, text):
    """Render a quote the way the vault does: *Speaker: "text"*.

    A transcript line can itself contain double quotes -- e.g. Joey quoting
    his mother:  No, no. He said "When are you gonna grow up...".
    Those inner quotes would terminate the markdown italic-quote early, so
    they are converted to the typographic curly form, which is what the
    rest of the vault already uses and which `verify_quotes.py` normalises
    away anyway.
    """
    text = text.replace('"', "”")
    return f'{speaker}: *"{text}"*'


def build_section(ep, spec, plan_ep):
    """Return the markdown block for one concept page."""
    title = plan_ep["title"]
    lines = [f"**[[{ep}]]** — {title}"]

    used = []
    first = True
    for pat, want in spec["picks"]:
        got = pick_lines(ep, pat, want, used)
        if not got:
            continue
        label = pat.strip("\\b")
        body = " / ".join(quote(sp, tx) for sp, tx in got)
        if first:
            # The head line carries the frequency counts; the first pick
            # carries the examples.  Merge them, but drop the head's own
            # restatement of the label so the phenomenon is not named twice.
            head = spec["head"]
            if head.startswith(label):
                head = head[len(label):].lstrip(" —-")
            lines.append(f"- **{label}** — {head} — {body}")
            first = False
        else:
            lines.append(f"- **{label}** — {body}")

    if first:
        # no example could be extracted -- keep the frequency note only
        lines.append(f"- {spec['head']}")

    return "\n".join(lines)


def pick_lines(ep, pat, want, used):
    """Grab `want` verbatim lines matching `pat`, skipping ones already used."""
    blob = load_blob(os.path.join(ROOT, "raw", "transcripts", f"{ep}.md"))
    rx = re.compile(pat, re.I) if any(c in pat for c in r"\\^$.*[]()|") \
        else re.compile(re.escape(pat), re.I)
    out = []
    for speaker, text in load_transcript(ep):
        text = clean_line(text)
        text = strip_stage(text)
        if STAGE.match(text):
            continue
        if len(text.split()) < 4:
            continue
        if not rx.search(text):
            continue
        if text in used:
            continue
        if verify_against_transcript(text, blob) == "FAIL":
            continue
        out.append((speaker, text))
        used.append(text)
        if len(out) >= want:
            break
    return out


def insert_section(path, section, ep):
    """Insert `section` into the page, right before the 出现集数 block.

    That anchor exists in every concept page and keeps the frequency list
    at the bottom, which is the established convention.
    """
    with open(path, encoding="utf-8") as f:
        txt = f.read()

    if re.search(rf"^\*\*\[\[{ep}\]\]\*\* — ", txt, re.M):
        return False, "already present"

    anchor = "## 出现集数"
    if anchor not in txt:
        anchor = "## 出現集數"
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

    changed = 0
    for ep, plan_ep in PLAN.items():
        print("=" * 70)
        print(f"  {ep.upper()} — {plan_ep['title']}")
        print("=" * 70)
        for concept, spec in plan_ep["concepts"].items():
            path = os.path.join(ROOT, "concepts", f"{concept}.md")
            if not os.path.exists(path):
                print(f"   [MISSING] concepts/{concept}.md")
                continue
            section = build_section(ep, spec, plan_ep)
            if args.dry_run:
                print(f"\n--- concepts/{concept}.md ---")
                print(section)
                continue
            ok, msg = insert_section(path, section, ep)
            print(f"   [{'OK ' if ok else '-- '}] concepts/{concept}.md: {msg}")
            changed += 1 if ok else 0
        print()

    if args.dry_run:
        print("(dry run -- nothing written)")
    else:
        print(f"pages updated: {changed}")


if __name__ == "__main__":
    main()
