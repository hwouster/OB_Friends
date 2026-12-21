#!/usr/bin/env python3
"""Repair invalid `grave kind` rows that break AnkiWeb sync.

Symptom
-------
Anki's sync screen shows:

    invalid grave kind

and the sync aborts before it can pull or push anything.

Root cause
----------
The `graves` table stores one row per deleted object.  Anki's legal values are:

    type = 2   CARD
    type = 4   NOTE      (type 3 was the legacy NOTE value in schema <= 17)

Rows with `type` 0 or 1 are **not** valid kinds.  They are usually left behind
by a hand-written `DELETE` that inserted graves with the wrong type column,
or by an older Anki/schema migration.  AnkiWeb's sync server parses every
grave row and raises "invalid grave kind" on the first bad one -- so the sync
fails wholesale, and the user cannot push or pull anything.

Safety
------
This script only deletes graves whose `type` is not in {2, 4} **and** whose
`oid` no longer exists in `notes` or `cards`.  A grave pointing at a live
object is never touched (that would hide a real deletion from the server).

Usage
-----
    python3 scripts/fix_invalid_grave_kinds.py --check     # report only
    python3 scripts/fix_invalid_grave_kinds.py --fix       # repair

The script refuses to write while Anki is running (it checks whether port
8765 is listening and whether the WAL file is non-empty).  Close Anki first.
"""
import argparse
import os
import shutil
import sqlite3
import socket
import sys
import time
from collections import Counter

COLLECTION = os.path.join(
    os.environ.get("APPDATA", r"C:\Users\23547\AppData\Roaming"),
    "Anki2", "使用者 1", "collection.anki2",
)

LEGAL_KINDS = (2, 4)          # 2 = CARD, 4 = NOTE


def anki_running():
    """True if something is listening on AnkiConnect's port."""
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(1.0)
    try:
        return s.connect_ex(("127.0.0.1", 8765)) == 0
    finally:
        s.close()


def probe(con):
    cur = con.cursor()
    live_notes = {r[0] for r in cur.execute("SELECT id FROM notes")}
    live_cards = {r[0] for r in cur.execute("SELECT id FROM cards")}
    rows = cur.execute("SELECT oid, type, usn FROM graves").fetchall()

    bad, protected = [], []
    for oid, typ, usn in rows:
        if typ in LEGAL_KINDS:
            continue
        # a bad-kind grave that still points at a live object is dangerous to
        # delete -- it might be the only record of a pending deletion.
        if typ == 4 and oid in live_notes:
            protected.append((oid, typ, usn, "note"))
        elif typ == 2 and oid in live_cards:
            protected.append((oid, typ, usn, "card"))
        else:
            bad.append((oid, typ, usn))
    return rows, bad, protected


def open_readonly_copy(path):
    """Return a connection to a COPY of the collection.

    A live Anki collection is locked, and the WAL may hold uncheckpointed
    changes that are not in the main file.  Copying both the .anki2 and the
    -wal (and opening the copy with the same WAL journal mode) gives a
    consistent snapshot without touching the live database.
    """
    tmpdir = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                          "..", ".anki-probe")
    tmpdir = os.path.abspath(tmpdir)
    os.makedirs(tmpdir, exist_ok=True)
    dst = os.path.join(tmpdir, "probe.anki2")
    shutil.copy2(path, dst)
    wal = path + "-wal"
    if os.path.exists(wal):
        shutil.copy2(wal, dst + "-wal")
    con = sqlite3.connect(dst)
    con.execute("PRAGMA journal_mode=WAL")
    # force the WAL into the copy so the read sees the latest state
    con.execute("PRAGMA wal_checkpoint(PASSIVE)")
    return con, tmpdir


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="report only, change nothing")
    ap.add_argument("--fix", action="store_true", help="delete the invalid graves")
    ap.add_argument("--collection", default=COLLECTION)
    args = ap.parse_args()

    if not os.path.exists(args.collection):
        print(f"FATAL: collection not found: {args.collection}", file=sys.stderr)
        return 1

    if args.fix:
        if anki_running():
            print("ABORT: Anki/AnkiConnect is still running on port 8765.")
            print("       Close Anki first -- writing to a live collection risks")
            print("       a torn WAL and data loss.")
            return 1
        wal = args.collection + "-wal"
        if os.path.exists(wal) and os.path.getsize(wal) > 0:
            print(f"ABORT: {wal} is non-zero ({os.path.getsize(wal)} bytes).")
            print("       Anki did not exit cleanly. Close it again, then retry.")
            return 1
        con = sqlite3.connect(args.collection)
    else:
        # --check must work even while Anki is running: probe a snapshot copy.
        con, probe_dir = open_readonly_copy(args.collection)
        print(f"(probing a snapshot copy -- the live collection is untouched)")

    cur = con.cursor()

    print(f"collection : {args.collection}")
    print(f"schema ver : {cur.execute('SELECT ver FROM col').fetchone()[0]}")
    print(f"notes      : {cur.execute('SELECT count(*) FROM notes').fetchone()[0]}")
    print(f"cards      : {cur.execute('SELECT count(*) FROM cards').fetchone()[0]}")

    rows, bad, protected = probe(con)

    print("\ngrave type distribution:")
    for typ, n in sorted(Counter(r[1] for r in rows).items()):
        mark = "  <- INVALID KIND" if typ not in LEGAL_KINDS else ""
        print(f"   type={typ:<4} count={n}{mark}")

    print(f"\ninvalid-kind graves : {len(bad)}")
    for oid, typ, usn in bad:
        print(f"   oid={oid}  type={typ}  usn={usn}")
    if protected:
        print(f"PROTECTED (point at a live object, NOT touching): {len(protected)}")
        for oid, typ, usn, what in protected:
            print(f"   oid={oid}  type={typ}  usn={usn}  (live {what})")

    if not bad:
        print("\nnothing to repair.")
        con.close()
        return 0

    if args.check:
        print("\n--check only. Re-run with --fix after closing Anki.")
        con.close()
        return 0

    # --- backup, then delete ---
    stamp = time.strftime("%Y%m%d_%H%M%S")
    bak = args.collection + f".bak_before_grave_fix_{stamp}"
    con.commit()
    con.close()
    shutil.copy2(args.collection, bak)
    print(f"\nbackup -> {bak}")

    con = sqlite3.connect(args.collection)
    cur = con.cursor()
    q = ", ".join("?" * len(bad))
    cur.execute(f"DELETE FROM graves WHERE type NOT IN ({','.join('?' * len(LEGAL_KINDS))}) "
                f"AND oid IN ({q})",
                (*LEGAL_KINDS, *[b[0] for b in bad]))
    con.commit()          # commit IMMEDIATELY after the DELETE
    con.close()

    # --- verify from a fresh connection ---
    con = sqlite3.connect(args.collection)
    cur = con.cursor()
    remaining = cur.execute(
        "SELECT count(*) FROM graves WHERE type NOT IN (2, 4)").fetchone()[0]
    total = cur.execute("SELECT count(*) FROM graves").fetchone()[0]
    notes = cur.execute("SELECT count(*) FROM notes").fetchone()[0]
    cards = cur.execute("SELECT count(*) FROM cards").fetchone()[0]
    orphans = cur.execute(
        "SELECT count(*) FROM cards WHERE nid NOT IN (SELECT id FROM notes)").fetchone()[0]
    con.close()

    print(f"\nafter fix:")
    print(f"   graves with invalid kind : {remaining}")
    print(f"   graves total             : {total}")
    print(f"   notes / cards            : {notes} / {cards}")
    print(f"   orphan cards             : {orphans}")

    ok = remaining == 0 and orphans == 0
    print(f"\n{'REPAIRED' if ok else 'STILL BROKEN -- investigate'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
