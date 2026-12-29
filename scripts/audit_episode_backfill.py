#!/usr/bin/env python3
"""Audit how completely each episode is backfilled into concepts/ and entities/.

The question is NOT "does the page mention s01e11" -- a bare frequency line
is not a backfill.  The question is:

  * does the episode have its OWN section (or table row) with REAL example
    sentences / lines / quotes, and
  * do the six main characters each have a row for it?

Usage:  python3 scripts/audit_episode_backfill.py [s01e11 s01e12 ...]
"""
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

MAIN6 = ["chandler", "monica", "joey", "ross", "phoebe", "rachel"]

# A backfill line is "real" when it carries a quoted transcript line.
QUOTE = re.compile(r'"[^"]{8,}"')


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def has_own_section(txt, ep):
    """A dedicated section for the episode.

    Two conventions are in use in this vault:
      * patterns/  -> a markdown heading:  '### S01E12 — ...'
      * concepts/  -> a bold episode tag: '**[[s01e12]]** — ...'
    """
    if re.search(rf"^#{{2,4}}\s*[^\n]*{ep.upper()}[^\n]*$", txt, re.M):
        return True
    if re.search(rf"^\*\*\[\[{ep}\]\]\*\* — ", txt, re.M):
        return True
    return False


def episode_lines(txt, ep):
    """Return the text of lines mentioning the episode."""
    return [ln for ln in txt.splitlines() if ep.lower() in ln.lower()]


def real_quote_lines(txt, ep):
    """Lines that mention the episode AND carry a quoted transcript line."""
    return [ln for ln in episode_lines(txt, ep) if QUOTE.search(ln)]


def main():
    eps = sys.argv[1:] or ["s01e11", "s01e12"]
    concepts = sorted(os.path.join(ROOT, "concepts", f)
                      for f in os.listdir(os.path.join(ROOT, "concepts"))
                      if f.endswith(".md"))
    patterns = sorted(os.path.join(ROOT, "patterns", f)
                       for f in os.listdir(os.path.join(ROOT, "patterns"))
                       if f.endswith(".md"))
    chars = os.path.join(ROOT, "entities", "characters")

    for ep in eps:
        print("=" * 72)
        print(f"  {ep.upper()}")
        print("=" * 72)

        print("\n-- concepts/ --")
        for p in concepts:
            txt = read(p)
            sec = has_own_section(txt, ep)
            rq = real_quote_lines(txt, ep)
            n = len(episode_lines(txt, ep))
            if n == 0:
                continue
            status = "OK " if (sec or rq) else "GAP"
            print(f"   [{status}] {os.path.basename(p):26} lines={n:<3} "
                  f"own_section={'Y' if sec else 'n'} real_quotes={len(rq)}")

        print("\n-- patterns/ --")
        for p in patterns:
            txt = read(p)
            sec = has_own_section(txt, ep)
            rq = real_quote_lines(txt, ep)
            n = len(episode_lines(txt, ep))
            if n == 0:
                continue
            status = "OK " if (sec or rq) else "GAP"
            print(f"   [{status}] {os.path.basename(p):26} lines={n:<3} "
                  f"own_section={'Y' if sec else 'n'} real_quotes={len(rq)}")

        print("\n-- entities/characters/ (6 main) --")
        for name in MAIN6:
            p = os.path.join(chars, f"{name}.md")
            if not os.path.exists(p):
                print(f"   [MISSING FILE] {name}.md")
                continue
            txt = read(p)
            rq = real_quote_lines(txt, ep)
            n = len(episode_lines(txt, ep))
            status = "OK " if rq else "GAP"
            print(f"   [{status}] {name:22} lines={n:<3} real_quotes={len(rq)}")

        print("\n-- entities/characters/ (side characters mentioned) --")
        for f in sorted(os.listdir(chars)):
            if not f.endswith(".md"):
                continue
            base = f[:-3]
            if base in MAIN6 or base == "minor-characters":
                continue
            txt = read(os.path.join(chars, f))
            n = len(episode_lines(txt, ep))
            if n:
                rq = real_quote_lines(txt, ep)
                status = "OK " if rq else "GAP"
                print(f"   [{status}] {base:22} lines={n:<3} real_quotes={len(rq)}")

        mc = os.path.join(chars, "minor-characters.md")
        if os.path.exists(mc):
            txt = read(mc)
            n = len(episode_lines(txt, ep))
            rq = real_quote_lines(txt, ep)
            status = "OK " if rq else "GAP"
            print(f"   [{status}] {'minor-characters':22} lines={n:<3} "
                  f"real_quotes={len(rq)}")
        print()


if __name__ == "__main__":
    main()
