#!/usr/bin/env python3
"""Convert a fangj/friends season/NNNN.html page into readable markdown.

    python3 scripts/clean_transcript.py raw.html raw/transcripts/s01e07.md

Why this exists: the repo HTML mixes <br>, <p>, <h1> and nested <font> tags,
and a naive tag strip wrecks the line breaks that speaker labels depend on.

Note the source URL shape — the files live under season/, not the repo root:
    https://raw.githubusercontent.com/fangj/friends/master/season/0107.html
"""
import html
import re
import sys


def clean(raw: str) -> str:
    m = re.search(r"<body[^>]*>(.*)</body>", raw, re.S | re.I)
    body = m.group(1) if m else raw

    body = re.sub(r"<\s*br\s*/?\s*>", "\n", body, flags=re.I)
    body = re.sub(r"</\s*p\s*>", "\n", body, flags=re.I)
    body = re.sub(r"<\s*p\s*/?\s*>", "", body, flags=re.I)
    body = re.sub(r"<\s*hr\s*/?\s*>", "\n---\n", body, flags=re.I)
    body = re.sub(r"<h1[^>]*>(.*?)</h1>", r"\n# \1\n", body, flags=re.S | re.I)
    body = re.sub(r"<[^>]+>", "", body)
    body = html.unescape(body)

    body = body.replace("\r\n", "\n").replace("\r", "\n")
    body = re.sub(r"[ \t]+\n", "\n", body)
    body = re.sub(r"\n{3,}", "\n\n", body)
    return body.strip() + "\n"


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 1
    src, dst = sys.argv[1], sys.argv[2]
    out = clean(open(src, encoding="utf-8", errors="replace").read())
    with open(dst, "w", encoding="utf-8") as f:
        f.write(out)
    print(f"wrote {dst}: {len(out)} chars, {out.count(chr(10)) + 1} lines")
    return 0


if __name__ == "__main__":
    sys.exit(main())