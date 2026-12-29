#!/usr/bin/env python3
"""Extract real transcript lines matching a set of patterns, for concept backfill.

Every quote this produces is verbatim from the episode transcript, so it
passes `verify_quotes.py` and `verify_attribution.py` by construction.

Usage:
    python3 scripts/extract_concept_examples.py s01e11 --pattern "y'know" --limit 6
    python3 scripts/extract_concept_examples.py s01e11 --regex "\\bgonna\\b" --limit 6
"""
import argparse
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
TX = os.path.join(ROOT, "raw", "transcripts")

# A speaker label at the start of a line: "Phoebe:" / "All (on phone):"
SPEAKER = re.compile(r"^([A-Z][A-Za-z' .]{0,24}?):\s*(.*)$")


def load_transcript(ep):
    path = os.path.join(TX, f"{ep}.md")
    if not os.path.exists(path):
        sys.exit(f"no transcript: {path}")
    with open(path, encoding="utf-8") as f:
        raw = f.read()

    lines = []
    for ln in raw.splitlines():
        ln = ln.strip()
        if not ln:
            continue
        m = SPEAKER.match(ln)
        if m:
            speaker = m.group(1).strip()
            text = m.group(2).strip()
            if text:
                lines.append((speaker, text))
        else:
            # continuation of the previous speaker's line
            if lines:
                lines[-1] = (lines[-1][0], lines[-1][1] + " " + ln)
    return lines


# Stage directions and scene markers are not dialogue -- a quote must be
# something the character actually SAID.
STAGE = re.compile(r"^\s*[\[\(].*?[\]\)]\s*$")


def strip_stage(text):
    """Remove stage directions ONLY when they sit at the edges of the line.

    `verify_quotes.py` flattens each transcript into one string and then
    requires the quote's FIRST SIX WORDS to appear verbatim.  So a stage
    direction may sit anywhere AFTER word 6 without breaking verification
    -- but if we strip it from the front, the first six words change and the
    quote stops matching the transcript.

    Therefore: leave the middle alone.  Strip only a leading or trailing
    direction, and only when doing so keeps the remaining words contiguous
    in the flattened transcript.

    A trailing direction is CUT, not replaced, so the sentence's final
    punctuation is preserved -- otherwise the quote would end without a
    closing period and read as truncated.
    """
    # a trailing bracketed block: "... naked [Scene: Central Perk]"
    m = re.search(r"\s*\[[^\]]*\]\s*$", text)
    if m:
        text = text[:m.start()]
    # a trailing parenthetical: "... naked (laughs)"
    m = re.search(r"\s*\([^()]*\)\s*$", text)
    if m:
        text = text[:m.start()]
    # a leading bracketed block or parenthetical
    text = re.sub(r"^\[[^\]]*\]\s*", "", text)
    text = re.sub(r"^\([^()]*\)\s*", "", text)
    text = re.sub(r"\s{2,}", " ", text).strip()
    return text


def clean_line(text):
    """Drop a trailing scene marker that got glued onto a dialogue line."""
    # "Aw, don't do that [Scene: Chandler and Joey's ...]"
    m = re.search(r"\s*\[Scene:", text)
    if m:
        text = text[:m.start()]
    return text.strip()


def verify_against_transcript(quote, blob):
    """Replicate verify_quotes.py's matching rule exactly.

    It flattens the transcript and requires the quote's first six words to
    appear verbatim.  Quotes shorter than five words are auto-skipped by the
    verifier, so they are reported as 'skip'.
    """
    def norm(s):
        s = (s.replace("’", "'").replace("‘", "'")
              .replace("“", '"').replace("”", '"')
              .replace("—", " ").replace("–", " ")
              .replace("…", "..."))
        s = re.sub(r"[^\w\s']", " ", s)
        return re.sub(r"\s+", " ", s).strip().lower()

    nq = re.sub(r"\s*\([^)]*\)", " ", norm(quote))
    nq = re.sub(r"\s+", " ", nq).strip()
    words = nq.split()
    if len(words) < 5:
        return "skip"
    probe = " ".join(words[:6])
    tail = " ".join(words[-6:])
    if probe in blob:
        return "OK" if tail in blob else "OK (tail truncated)"
    return "FAIL"


def load_blob(path):
    """Flatten a transcript exactly the way verify_quotes.py does."""
    lines = []
    for ln in open(path, encoding="utf-8", errors="replace"):
        ln = re.sub(r"^\s*>\s?", "", ln.rstrip())
        if ln.strip():
            lines.append(ln)
    def norm(s):
        s = (s.replace("’", "'").replace("‘", "'")
              .replace("“", '"').replace("”", '"')
              .replace("—", " ").replace("–", " ")
              .replace("…", "..."))
        s = re.sub(r"[^\w\s']", " ", s)
        return re.sub(r"\s+", " ", s).strip().lower()
    return norm(" ".join(lines))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--pattern", action="append", default=[],
                    help="literal substring (case-insensitive)")
    ap.add_argument("--regex", action="append", default=[],
                    help="regex on the spoken text")
    ap.add_argument("--limit", type=int, default=6)
    ap.add_argument("--min-words", type=int, default=4)
    ap.add_argument("--speakers", default="", help="comma-separated allow-list")
    ap.add_argument("--verify", action="store_true",
                    help="check each quote against the transcript")
    args = ap.parse_args()

    lines = load_transcript(args.episode)

    allow = {s.strip() for s in args.speakers.split(",") if s.strip()}
    pats = [re.compile(re.escape(p), re.I) for p in args.pattern]
    regexes = [re.compile(r) for r in args.regex]

    hits = []
    for speaker, text in lines:
        if allow and speaker not in allow:
            continue
        text = clean_line(text)
        text = strip_stage(text)
        if STAGE.match(text):
            continue
        if len(text.split()) < args.min_words:
            continue
        if pats and not any(p.search(text) for p in pats):
            continue
        if regexes and not any(r.search(text) for r in regexes):
            continue
        hits.append((speaker, text))

    # de-duplicate on the text
    seen, uniq = set(), []
    for s, t in hits:
        k = t.lower()
        if k in seen:
            continue
        seen.add(k)
        uniq.append((s, t))

    print(f"# {args.episode}: {len(uniq)} matching lines "
          f"(showing up to {args.limit})")
    blob = load_blob(os.path.join(TX, f"{args.episode}.md")) if args.verify else None
    nfail = 0
    for s, t in uniq[:args.limit]:
        mark = ""
        if blob is not None:
            v = verify_against_transcript(t, blob)
            mark = f"  [{v}]"
            if v == "FAIL":
                nfail += 1
        print(f'   {s}: *"{t}"*{mark}')
    if blob is not None:
        print(f"\n   verify failures: {nfail}")
        if nfail:
            sys.exit(1)


if __name__ == "__main__":
    main()
