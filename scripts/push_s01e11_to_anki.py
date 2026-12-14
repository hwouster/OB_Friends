#!/usr/bin/env python3
"""Create the S01E11 Anki notes directly via AnkiConnect.

Why this exists: the Obsidian_to_Anki plugin normally creates notes when the
user scans the vault inside Obsidian.  That requires the Obsidian GUI, which
the agent cannot drive.  This script reproduces the plugin's parse order on
the SAME source file the plugin would read, so the notes land identically:

    trim() -> pop <!--ID: --> -> pop trailing "Tags: " line -> parse fields

Field semantics copied from a shipped note (verified against Anki via
notesInfo): the 37-field English9Qs note type only ever populates
title/content/Context/Obsidian Link/Q1/A1/t1/topic/difficulty/pronunciation/
example.  The extra Q2..Q9 groups live INSIDE the A1 field, separated by
"💡 同义" / "⚠️ 反义" markers -- exactly as the shipped S01E01-E10 notes do.

    python3 scripts/push_s01e11_to_anki.py --dry-run
    python3 scripts/push_s01e11_to_anki.py
"""
import argparse
import json
import os
import re
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
VAULT = os.path.dirname(HERE)
EPISODE = os.path.join(VAULT, "episodes", "s01e11.md")

NOTE_TYPE = "English9Qs"
DECK = "Default"
TAG_PREFIX = "Friends::S01E11"
PLUGIN_TAG = "Obsidian_to_Anki"

# Fields the plugin actually populates (verified against live Anki).
FIELDS = [
    "title", "content", "Context", "Obsidian Link", "Q1", "A1", "t1",
    "topic", "difficulty", "pronunciation", "example",
]

ANKI_URL = "http://127.0.0.1:8765"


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


def parse_blocks(text):
    """Reproduce the plugin's parse order for each START...END block."""
    cards = []
    for raw in re.findall(r"START\n(.*?)\nEND", text, re.S):
        lines = [ln for ln in raw.split("\n") if ln.strip()]

        # 1. first line = note type name (exact string lookup)
        note_type = lines[0].strip()
        if note_type != NOTE_TYPE:
            raise ValueError(f"note type mismatch: {note_type!r}")

        fields = {}
        tags = []
        body = lines[1:]

        # 2. trailing "Tags: " line -> tags (split on SPACE, trimmed)
        if body and body[-1].strip().startswith("Tags:"):
            tags_line = body.pop().strip()
            tags = [t for t in tags_line[len("Tags:"):].strip().split(" ") if t]

        # 3. remaining lines -> fields, continuation lines append
        for ln in body:
            m = re.match(r"^([A-Za-z][A-Za-z0-9 ]*):(.*)$", ln)
            if m:
                fields[m.group(1).strip()] = m.group(2).strip()
            elif ln.strip() and fields:
                key = list(fields)[-1]
                fields[key] = fields[key] + "\n" + ln.strip()
        cards.append({"fields": fields, "tags": tags})
    return cards


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    text = open(EPISODE, encoding="utf-8").read()
    cards = parse_blocks(text)
    print(f"parsed {len(cards)} blocks from {os.path.basename(EPISODE)}")

    if args.dry_run:
        for i, c in enumerate(cards, 1):
            missing = [f for f in ("Q1", "A1", "t1", "title") if not c["fields"].get(f)]
            print(f"  card {i:2d}: tags={c['tags']} "
                  f"Q1len={len(c['fields'].get('Q1',''))} "
                  f"A1len={len(c['fields'].get('A1',''))} "
                  f"t1={c['fields'].get('t1','?')} "
                  f"{'MISSING:' + ','.join(missing) if missing else 'ok'}")
        return 0

    # --- guard: never double-create ---
    existing = anki("findNotes", query=f'tag:"{TAG_PREFIX}"')
    if existing:
        print(f"ABORT: {len(existing)} notes already tagged {TAG_PREFIX}")
        print("Delete them first (user's call) then re-run.")
        return 1

    created = []
    for i, c in enumerate(cards, 1):
        note = {
            "deckName": DECK,
            "modelName": NOTE_TYPE,
            "tags": c["tags"] or [TAG_PREFIX, PLUGIN_TAG],
            "fields": {f: c["fields"].get(f, "") for f in FIELDS},
            "options": {"allowDuplicate": False},
        }
        nid = anki("addNote", note=note)
        if not nid:
            print(f"  card {i}: FAILED to create")
            return 1
        created.append(nid)
        print(f"  card {i:2d}: noteId={nid} t1={c['fields'].get('t1','')}")

    # --- verify ---
    after = anki("findNotes", query=f'tag:"{TAG_PREFIX}"')
    print(f"\nnotes with tag {TAG_PREFIX}: {len(after)} (created {len(created)})")

    if after:
        infos = anki("notesInfo", notes=after[:1])
        n = infos[0]
        f = n["fields"]
        populated = [k for k in FIELDS if f.get(k, {}).get("value", "").strip()]
        print(f"sample noteId={n['noteId']} model={n['modelName']} tags={n['tags']}")
        print(f"populated fields: {populated}")
        print(f"Q1: {f['Q1']['value'][:70]}")
        print(f"A1: {f['A1']['value'][:70]}")
        print(f"t1: {f['t1']['value']}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
