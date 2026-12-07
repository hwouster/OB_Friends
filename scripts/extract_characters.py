#!/usr/bin/env python3
"""Robust speaker-line extractor handling all 6 raw transcript formats."""
import re, glob, json, os
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
TX = os.path.join(os.path.dirname(HERE), "raw", "transcripts")
OUT = os.environ.get("CHAR_DATA_OUT", "/tmp/char_data.json")
MAIN = {"chandler","monica","joey","ross","rachel","phoebe"}
SPEAKERS = {
 "chandler","monica","joey","ross","rachel","phoebe",
 "aurora","angela","janice","woman","director","bob","all",
 "the guys","bernice","alan","rick","ethan","andrew","pacino","estelle",
 # S01E07 (The One With the Blackout) — new speakers
 "jill","paolo","mr. heckles","mr. adams","woman","monica's mom","the power company",
 "gil","the guy","voice","two more people","the woman","the man",
 # S01E08 (The One Where Nana Dies Twice) — new speakers
 "shelley","aunt lillian","lowell","mrs. geller","mr. geller","nurse","andrea",
 "brian","dorothy","bernie spellman","susan sallidor",
 # S01E09 (The One Where Underdog Gets Away) — new speakers
 "terry","guy","girl","susan","carol","director","mrs. geller","mr. heckles",
 # S01E10 (The One With the Monkey) — new speakers
 "max","david","scientist guy","fun bobby","bobby","sandy","janice","dick clark",
 "marcel","fun bobby's grandfather","the party guests",
}

# formats seen in the vault:
#  E01:  > **Monica: text**        (blockquote + bold)
#  E02:  Monica: text               (plain, possibly wrapped)
#  E03:  Monica: text
#  E04:  **Monica:** text            (bold name, colon inside)
#  E05:  Monica: text
#  E06:  Monica: text
PATTERNS = [
    re.compile(r"^>\s*\*\*([A-Z][A-Za-z' .]{1,22}):\s*(.+?)\*\*\s*$"),   # E01
    re.compile(r"^\*\*([A-Z][A-Za-z' .]{1,22}):\*\*\s*(.+)$"),            # E04
    re.compile(r"^\*\*([A-Z][A-Za-z' .]{1,22}):\s*(.+?)\*\*\s*$"),        # E04 alt
    re.compile(r"^([A-Z][A-Za-z' .]{1,22}):\s*(.+)$"),                    # plain
]

def parse(path):
    out = []
    for raw in open(path, encoding="utf-8", errors="replace"):
        ln = raw.rstrip()
        if not ln.strip():
            continue
        for rx in PATTERNS:
            m = rx.match(ln)
            if m:
                name = m.group(1).strip().lower()
                if name in SPEAKERS:
                    out.append((m.group(1).strip(), m.group(2).strip()))
                break
    return out

data = defaultdict(lambda: defaultdict(list))
for p in sorted(glob.glob(f"{TX}/s01e*.md")):
    ep = "s01e" + re.search(r"s01e(\d+)", p).group(1)
    lines = parse(p)
    n = 0
    for who, text in lines:
        data[who][ep].append(text); n += 1
    print(f"{ep}: {n} speaker lines, {len(set(w for w,_ in lines))} speakers")

print("\n=== PER-CHARACTER PER-EPISODE COUNTS ===")
for who in sorted(data, key=lambda k: -sum(len(v) for v in data[k].values())):
    tag = "MAIN" if who in MAIN else "side"
    dist = " ".join(f"{ep[-2:]}:{len(data[who][ep]):3d}" for ep in sorted(data[who]))
    print(f"{tag} {who:12s} tot={sum(len(v) for v in data[who].values()):4d}  {dist}")

json.dump({k: dict(v) for k, v in data.items()},
          open(OUT, "w"), ensure_ascii=False, indent=1)
print(f"\nwrote {OUT}")
