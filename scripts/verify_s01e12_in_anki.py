#!/usr/bin/env python3
"""Verify S01E12 cards landed in Anki: counts per episode, no duplicate slugs,
fields populated. Read-only — makes no changes to the collection.

    python3 scripts/verify_s01e12_in_anki.py
"""
import json
import os
import re
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
VAULT = os.path.dirname(HERE)
ANKI_URL = "http://127.0.0.1:8765"
EPISODES = [f"s01e{i:02d}" for i in range(1, 13)]


def anki(action, **params):
    payload = {"action": action, "version": 6}
    payload.update(params)
    payload["params"] = dict(params)
    req = urllib.request.Request(
        ANKI_URL, data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        out = json.loads(resp.read().decode())
    if out.get("error"):
        raise RuntimeError(f"AnkiConnect error on {action}: {out['error']}")
    return out.get("result")


def main():
    print(f"AnkiConnect version : {anki('version')}")
    print()

    total = 0
    all_slugs = []
    print(f"{'episode':12s} {'notes':>6s} {'cards':>6s}   status")
    print("-" * 52)
    for ep in EPISODES:
        tag = f"Friends::{ep.upper()}"
        notes = anki("findNotes", query=f'tag:"{tag}"')
        n = len(notes)
        cards = 0
        if notes:
            infos = anki("notesInfo", notes=notes)
            for note in infos:
                cards += len(note.get("cards") or [])
                f = note.get("fields", {})
                t1 = (f.get("t1", {}) or {}).get("value", "")
                if t1:
                    all_slugs.append(t1)
        total += n
        ok = "OK" if n == 15 and cards == 15 else "CHECK"
        print(f"{ep:12s} {n:6d} {cards:6d}   {ok}")

    print("-" * 52)
    print(f"{'TOTAL':12s} {total:6d}")

    # duplicate slug check across the whole Friends corpus
    dupes = [s for s in set(all_slugs) if all_slugs.count(s) > 1]
    print(f"unique t1 slugs   : {len(set(all_slugs))} of {len(all_slugs)}")
    print(f"duplicate slugs   : {dupes if dupes else 'NONE'}")

    # field-population check on the newest episode
    notes = anki("findNotes", query='tag:"Friends::S01E12"')
    print(f"\nS01E12 field check ({len(notes)} notes)")
    required = ["title", "content", "Q1", "A1", "t1", "topic", "difficulty",
                "pronunciation", "example"]
    bad = []
    for note in anki("notesInfo", notes=notes):
        f = note.get("fields", {})
        missing = [k for k in required
                   if not (f.get(k, {}) or {}).get("value", "").strip()]
        if missing:
            bad.append((note["noteId"], missing))
        # also confirm the inline Q2 group survived inside A1
        a1 = (f.get("A1", {}) or {}).get("value", "")
        if "▸ Q2" not in a1:
            bad.append((note["noteId"], ["inline Q2 group missing from A1"]))
    if bad:
        print("  PROBLEMS:")
        for nid, m in bad:
            print(f"    note {nid}: {m}")
    else:
        print("  all notes: 9 required fields populated + inline Q2 group intact ✓")

    # deck + model distribution
    decks = anki("deckNames")
    models = anki("modelNames")
    print(f"\ndecks in collection: {len(decks)}")
    print(f"note types         : {len(models)} (English9Qs present: "
          f"{'English9Qs' in models})")

    ok = total == 180 and not dupes and not bad
    print(f"\n{'ALL CHECKS PASSED' if ok else 'CHECK FAILED'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
