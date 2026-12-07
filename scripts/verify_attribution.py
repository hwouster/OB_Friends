#!/usr/bin/env python3
"""Verify that every quoted line in the vault is attributed to the RIGHT speaker.

Why this exists
---------------
`verify_quotes.py` matches a quote's *wording* against the transcript. It cannot
tell you WHO said it. On S01E07 the quote

    "I looked all over the building and I couldn't find the kitty anywhere."

matched the transcript verbatim, so the wording check passed — but the speaker was
**Phoebe**, and the page credited it to **Rachel**. Same class of bug on S01E08:

    "You know what I love? Her Sweet 'n' Los."

was credited to Ross, but the transcript says "Oh, you know what I **loved**?".
That one was caught by the wording check; the attribution one was not caught by
anything until it was checked by hand.

Usage
-----
    python3 scripts/verify_attribution.py --glob "episodes/*.md"
    python3 scripts/verify_attribution.py --glob "concepts/*.md,patterns/*.md"
    python3 scripts/verify_attribution.py --glob "*.md" --all-episodes

Options
-------
    --glob      comma-separated file globs relative to the vault root
    --episode   restrict the transcript corpus to one episode id (e.g. s01e07)
    --all       check every quoted string, not just backfill/episode sections
    --verbose   print every checked quote, not just the mismatches

Exit codes
----------
    0  no attribution mismatches
    1  one or more mismatches
"""
from __future__ import annotations
import argparse
import glob
import os
import re
import sys

V = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TX = os.path.join(V, "raw", "transcripts")

# Speaker label patterns across the transcript formats seen in the wild:
#   "Name: text"                 (plain)
#   "**Name:** text"              (bold, colon inside)
#   "**Name: text**"              (bold, colon outside)
#   "> **Name: text**"            (blockquote + bold)
# Titles with a period (Mr. / Mrs. / Dr. / Ms.) MUST be allowed — a class
# `[A-Z][A-Za-z' ]{1,22}` silently drops every one of them.
SPEAKER_RE = re.compile(r"^(?:\*\*)?([A-Z][A-Za-z'. ]{1,24}):(?:\*\*)?\s*(.*)$")
NON_DIALOGUE = re.compile(r"^(Written by|Transcribed by|With Help From|Directed by)")
QUOTE_RE = re.compile(r'"([^"]{12,400})"')
# `[[wikilink]]` or "Name: ..." or "Name，" inside a bracketed reference
CLAIM_RE = re.compile(r"\[\[?([A-Z][A-Za-z'. ]{1,24}?)\]?[,，]?")
# Names that are page titles, not speakers
NOT_SPEAKERS = {
    "All", "Yes", "No", "OK", "FILE", "Friends", "START", "END", "English9Qs",
    "Note", "Context", "Obsidian", "Pattern", "Concept", "Topic",
}


def norm(s: str) -> str:
    """Normalise for matching: drop punctuation, collapse whitespace, lowercase."""
    s = (s.replace("’", "'").replace("‘", "'")
          .replace("“", '"').replace("”", '"'))
    s = re.sub(r"[^\w\s']", " ", s)
    return re.sub(r"\s+", " ", s).strip().lower()


def load_speakers(episode: str | None = None) -> dict[str, list[tuple[str, str]]]:
    """Return {episode_id: [(speaker, line_text), ...]} for the whole corpus.

    Continuation lines (a speaker's sentence wrapped onto the next line) are
    attached to the same speaker, so a quote that spans a line break still
    resolves to the right name.
    """
    pattern = os.path.join(TX, f"{episode}.md") if episode else os.path.join(TX, "s??e??.md")
    out: dict[str, list[tuple[str, str]]] = {}
    for path in sorted(glob.glob(pattern)):
        ep = os.path.splitext(os.path.basename(path))[0]
        arr: list[tuple[str, str]] = []
        cur: str | None = None
        for raw in open(path, encoding="utf-8", errors="replace"):
            ln = re.sub(r"^>\s?", "", raw.rstrip())
            if not ln.strip():
                continue
            m = SPEAKER_RE.match(ln)
            if m and not NON_DIALOGUE.match(m.group(1)):
                cur = m.group(1).strip()
                arr.append((cur, m.group(2)))
            elif (cur and not ln.startswith(("[", "(", "#", "-", "*", "="))
                  and not NON_DIALOGUE.match(ln)):
                arr.append((cur, ln.strip()))
        out[ep] = arr
    return out


def build_probe(text: str, words: int = 5) -> str:
    """Take the first N normalised words of a quote as the matching probe."""
    toks = norm(text).split()
    return " ".join(toks[:words])


def check_file(path: str, speakers: dict, verbose: bool = False) -> list[tuple]:
    """Return a list of (claimed_speaker, actual_speakers, quote) mismatches."""
    mismatches: list[tuple] = []
    try:
        text = open(path, encoding="utf-8").read()
    except OSError:
        return mismatches
    for lineno, line in enumerate(text.split("\n"), 1):
        for quote in QUOTE_RE.findall(line):
            if "|" in quote or "]]" in quote or "[[" in quote:
                continue
            probe = build_probe(quote)
            if len(probe.split()) < 3:
                continue
            actual: set[str] = set()
            for arr in speakers.values():
                for who, said in arr:
                    if probe in norm(said):
                        actual.add(who)
            if not actual:
                continue  # quote not found verbatim anywhere — verify_quotes.py's job
            for cm in CLAIM_RE.finditer(line):
                claimed = cm.group(1).strip()
                if claimed in NOT_SPEAKERS or len(claimed) < 3:
                    continue
                if claimed not in actual:
                    mismatches.append(
                        (os.path.relpath(path, V), lineno, claimed,
                         sorted(actual), " ".join(quote.split())[:70])
                    )
                break  # one claim per line is enough
            if verbose:
                print(f"  {os.path.basename(path)}:{lineno} -> {sorted(actual)}")
    return mismatches


def main() -> int:
    ap = argparse.ArgumentParser(description="Check quote attribution against transcripts")
    ap.add_argument("--glob", default="episodes/*.md",
                    help="comma-separated file globs relative to the vault root")
    ap.add_argument("--episode", default=None,
                    help="restrict the transcript corpus to one episode id")
    ap.add_argument("--all", action="store_true",
                    help="check every quoted string, not just backfill sections")
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()

    if not os.path.isdir(TX):
        print(f"no transcripts found in {TX}", file=sys.stderr)
        return 1

    speakers = load_speakers(args.episode)
    targets: list[str] = []
    for g in args.glob.split(","):
        targets += sorted(glob.glob(os.path.join(V, g.strip())))

    print(f"transcripts loaded : {len(speakers)} ({', '.join(sorted(speakers))})")
    print(f"files to check     : {len(targets)}")

    mismatches: list[tuple] = []
    checked = 0
    for path in targets:
        m = check_file(path, speakers, verbose=args.verbose)
        checked += len(m)
        mismatches += m

    print(f"attribution mismatches : {len(mismatches)}")
    for f, ln, claimed, actual, q in mismatches:
        print(f"  ### {f}:{ln}")
        print(f"      claimed: {claimed!r}  actual: {actual}")
        print(f"      quote:   {q}")
    if mismatches:
        print("\nA mismatch means the page credits the wrong speaker. "
              "Fix the page — do not \"fix\" the transcript.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
