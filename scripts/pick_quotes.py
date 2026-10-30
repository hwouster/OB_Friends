#!/usr/bin/env python3
"""Pick quote-worthy lines per character per episode for the wiki pages."""
import json, re, os
DATA = os.environ.get("CHAR_DATA", "/tmp/char_data.json")
d = json.load(open(DATA))
# normalise keys to lowercase (dump wrote original casing)
d = {k.lower(): v for k, v in d.items()}
MAIN = ["chandler","monica","joey","ross","rachel","phoebe"]
SIDE = ["aurora","angela","janice","woman","director","alan","bob","all"]

# markers of linguistically interesting lines
GOLD = re.compile(
    r"\b(gonna|wanna|gotta|kinda|sorta|y'know|y'think|whadd|c'mon|lemme|gimme|"
    r"out of my league|butt double|kook|suds|rambunctious|Blarrglarrghh|Chand-lrr|"
    r"your shot|no suds|horribly|Oh my God|my God|fired|espresso|latte|"
    r"all the good stuff|maintained|monogamy|I'm two guys|runs the lips|"
    r"count the change|I suppose|dunno|I guess|hold on|fan out|act(?:ed)? too much|"
    r"rambunctious|croissant|gelatin|democracy|phoney|Is it|Here's the thing|"
    r"across the hall|coincidence|freaky|Barbie|thumb|sonogram|Yiddish|Hebrew)\b",
    re.IGNORECASE)

def score(t):
    s = 0
    if GOLD.search(t): s += 3
    if re.search(r"[A-Z]{3,}", t): s += 1              # emphasis caps
    if 40 <= len(t) <= 150: s += 2                    # good card length
    if len(t) < 25: s -= 1
    if t.count("...") or t.count("—"): s += 1          # halting / comedic
    return s

for who in MAIN + SIDE:
    eps = d.get(who)
    if not eps: continue
    print(f"\n{'='*70}\n### {who.upper()}\n{'='*70}")
    for ep in sorted(eps):
        cands = sorted(eps[ep], key=score, reverse=True)[:6]
        print(f"\n-- {ep} ({len(eps[ep])} lines) --")
        for c in cands:
            if score(c) >= 3:
                print(f"   ★ {' '.join(c.split())[:150]}")
