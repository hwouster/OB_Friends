#!/usr/bin/env python3
"""Investigate which objects the invalid graves refer to, by reading BACKUPS.

The live collection no longer contains the deleted notes, so the `notes` and
`cards` tables cannot tell us whether a grave oid was a card or a note.
Older backups still do.

    python3 scripts/inspect_grave_origins.py
"""
import glob
import os
import re
import sqlite3

BACKUP_DIR = os.path.join(
    os.environ.get("APPDATA", r"C:\Users\23547\AppData\Roaming"),
    "Anki2", "使用者 1",
)

LIVE = os.path.join(BACKUP_DIR, "collection.anki2")


def grave_oids(path):
    con = sqlite3.connect(path)
    try:
        rows = con.execute(
            "SELECT oid, type FROM graves WHERE usn=-1").fetchall()
    except sqlite3.DatabaseError:
        con.close()
        return None
    con.close()
    return rows


def main():
    # which oids do we care about?
    live_rows = grave_oids(LIVE) or []
    target = sorted({oid for oid, _ in live_rows})
    print(f"live collection pending graves: {len(live_rows)} rows, "
          f"{len(target)} distinct oids")
    print()

    backups = sorted(
        glob.glob(os.path.join(BACKUP_DIR, "collection.anki2.bak*")),
        key=os.path.getmtime,
        reverse=True,
    )
    print(f"found {len(backups)} backups")

    # For each backup, look up every target oid in notes and cards.
    # The OLDEST backup that still contains an oid is the one that recorded
    # its deletion -- so it can tell us what the object was.
    verdict = {}
    for b in backups:
        con = sqlite3.connect(b)
        try:
            for oid in target:
                if oid in verdict:
                    continue
                inN = con.execute(
                    "SELECT count(*) FROM notes WHERE id=?", (oid,)).fetchone()[0]
                inC = con.execute(
                    "SELECT count(*) FROM cards WHERE id=?", (oid,)).fetchone()[0]
                if inN:
                    verdict[oid] = ("Note", os.path.basename(b))
                elif inC:
                    verdict[oid] = ("Card", os.path.basename(b))
        except sqlite3.DatabaseError:
            pass
        con.close()

    print("\n=== verdict per oid ===")
    notes = [o for o, (k, _) in verdict.items() if k == "Note"]
    cards = [o for o, (k, _) in verdict.items() if k == "Card"]
    unknown = [o for o in target if o not in verdict]

    for oid in target:
        if oid in verdict:
            kind, src = verdict[oid]
            print(f"   {oid}  -> {kind:5} (found in {src})")
        else:
            print(f"   {oid}  -> UNKNOWN (already gone in every backup)")

    print(f"\n  Note-kind oids : {len(notes)}")
    print(f"  Card-kind oids : {len(cards)}")
    print(f"  Unknown        : {len(unknown)}")

    print("\n=== mapping to write ===")
    print("  old type=2 (written as CARD) -> new type=0 (Card)")
    print("  old type=4 (written as NOTE) -> new type=1 (Note)")
    print()
    for oid in target:
        cur_type = next((t for o, t in live_rows if o == oid), None)
        kind = verdict.get(oid, ("?", "?"))[0]
        new = {"Card": 0, "Note": 1}.get(kind)
        print(f"   oid={oid}  type {cur_type} -> {new}"
              f"   ({kind})")


if __name__ == "__main__":
    main()
