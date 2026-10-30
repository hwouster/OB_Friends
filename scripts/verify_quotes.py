#!/usr/bin/env python3
"""Verify every quoted dialogue line in entities/characters/*.md and patterns/*.md
actually exists in raw/transcripts/.

Run from the vault root:   python3 scripts/verify_quotes.py

Handles the three things that make naive verification fail:
  - transcripts wrap one sentence across several lines
  - stage directions are injected mid-sentence
  - table rows make a naive r'"([^"]+)"' capture fragments across `|` cells

Usage:
  python3 scripts/verify_quotes.py              # only sections added by backfill
  python3 scripts/verify_quotes.py --all        # every quoted string in the files
"""
import argparse
import glob
import os
import re
import sys

V = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TX = os.path.join(V, "raw", "transcripts")
BACKFILL_MARK = re.compile(r"📊|逐集紀錄|實測")


def norm(s: str) -> str:
    s = (s.replace("’", "'").replace("‘", "'")
          .replace("“", '"').replace("”", '"')
          .replace("—", " ").replace("–", " ")
          .replace("…", "..."))
    s = re.sub(r"[^\w\s']", " ", s)
    return re.sub(r"\s+", " ", s).strip().lower()


def load_blob(path: str) -> str:
    """Flatten a transcript so wrapped speaker lines form one searchable string."""
    lines = []
    for ln in open(path, encoding="utf-8", errors="replace"):
        ln = re.sub(r"^\s*>\s?", "", ln.rstrip())
        if ln.strip():
            lines.append(ln)
    return norm(" ".join(lines))


def load_blobs():
    blobs = {}
    for p in sorted(glob.glob(os.path.join(TX, "s??e??.md"))):
        ep = os.path.splitext(os.path.basename(p))[0]
        blobs[ep] = load_blob(p)
    if not blobs:
        sys.exit(f"no transcripts found in {TX}")
    return blobs


def verify(quote: str, blobs) -> tuple[bool, str]:
    """A quote is real if its first 6 words appear verbatim in some episode.

    The 6-word window tolerates a truncated tail and a mid-sentence stage
    direction, but still catches paraphrase or invention.
    """
    nq = re.sub(r"\s*\([^)]*\)", " ", norm(quote))
    nq = re.sub(r"\s+", " ", nq).strip()
    words = nq.split()
    if len(words) < 5:
        return True, "skip"
    probe = " ".join(words[:6])
    tail = " ".join(words[-6:])
    for ep, blob in blobs.items():
        if probe in blob:
            return True, ep if tail in blob else f"{ep} (tail truncated)"
    return False, ""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true",
                    help="check every quoted string, not just backfill sections")
    ap.add_argument("--glob", default="entities/characters/*.md",
                    help="comma-separated file globs relative to vault root")
    args = ap.parse_args()

    blobs = load_blobs()
    targets = []
    for g in args.glob.split(","):
        targets += sorted(glob.glob(os.path.join(V, g.strip())))

    quote_rx = re.compile(r'"([^"]{12,400})"')
    ok, failures = 0, []

    for path in targets:
        txt = open(path, encoding="utf-8").read()
        if args.all:
            sections = [("(all)", txt)]
        else:
            parts = re.split(r"(?m)^(#{2,3} .*?(?:" + BACKFILL_MARK.pattern +
                              r").*)$", txt)
            sections = [(parts[i], parts[i + 1] if i + 1 < len(parts) else "")
                        for i in range(1, len(parts), 2)]
        for head, body in sections:
            for line in body.split("\n"):
                for q in quote_rx.findall(line):
                    # Table rows give cross-cell false positives: a quoted run
                    # containing "|" or starting mid-cell cannot be real dialogue.
                    if not args.all and ("|" in q or "]]" in q or "[[" in q):
                        continue
                    good, ep = verify(q, blobs)
                    if good:
                        ok += 1
                    else:
                        failures.append((os.path.relpath(path, V),
                                         head.strip()[:40], " ".join(q.split())[:100]))

    print(f"episodes scanned : {len(blobs)} ({', '.join(sorted(blobs))})")
    print(f"quotes verified  : {ok}")
    print(f"quotes FAILED    : {len(failures)}")
    for f, h, q in failures:
        print(f"  ### {f} | {h}\n      {q}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())