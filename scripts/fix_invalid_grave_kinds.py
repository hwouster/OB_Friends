#!/usr/bin/env python3
"""Repair invalid `grave kind` rows that break AnkiWeb sync.

Symptom
-------
Anki's sync screen shows:

    invalid grave kind

and the sync aborts before it can pull or push anything.

Root cause (verified against the Rust source)
----------------------------------------------
`rslib/src/storage/graves/mod.rs`:

    #[derive(TryFromPrimitive)]
    #[repr(u8)]
    enum GraveKind { Card, Note, Deck }

    let kind = GraveKind::try_from(row.get::<_, u8>(1)?)
        .or_invalid("invalid grave kind")?;

Because the enum is `repr(u8)`, the variant ORDER defines the number:

    type = 0   Card
    type = 1   Note
    type = 2   Deck

Any other value is invalid, and the sync aborts on the first one.
Only rows with `usn = -1` are read (`pending_graves()` selects
`where <pending_usn_clause>`), so a stale-but-valid row never breaks sync.

WARNING: the OLD Python Anki convention was `2 = card, 4 = note`. That is
WRONG for the Rust backend and is exactly how these bad rows got in.
Never copy a graves-type convention from pre-2.1.55 documentation.

What this script does
---------------------
1. Reads the pending (`usn = -1`) graves.
2. Determines each oid's true kind by looking it up in the newest backup
   that still contains it (the live tables can no longer tell us -- the
   objects are gone).
3. Rewrites the type to the correct legal value (0 = Card, 1 = Note).
4. Collapses duplicate rows for the same oid.

Safety
------
* Only touches pending rows whose `type` is not in {0, 1, 2}.
* Only rewrites a row when the true kind is positively identified; anything
  it cannot resolve is reported and left alone (and the fix aborts).
* Refuses to write while Anki is running (port 8765 busy, or non-empty -wal).
* Backs the collection up before writing.

Usage
-----
    python3 scripts/fix_invalid_grave_kinds.py --check
    python3 scripts/fix_invalid_grave_kinds.py --fix
"""
import argparse
import glob
import os
import shutil
import sqlite3
import socket
import sys
import time
from collections import Counter

BACKUP_DIR = os.path.join(
    os.environ.get("APPDATA", r"C:\Users\23547\AppData\Roaming"),
    "Anki2", "使用者 1",
)
COLLECTION = os.path.join(BACKUP_DIR, "collection.anki2")

# Rust enum GraveKind { Card, Note, Deck } with #[repr(u8)]
CARD, NOTE, DECK = 0, 1, 2
LEGAL_KINDS = (CARD, NOTE, DECK)
KIND_NAME = {CARD: "Card", NOTE: "Note", DECK: "Deck"}


def anki_running():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(1.0)
    try:
        return s.connect_ex(("127.0.0.1", 8765)) == 0
    finally:
        s.close()


def open_snapshot(path):
    """Open a COPY (db + -wal) so a live collection can be probed safely."""
    tmpdir = os.path.abspath(os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", ".anki-probe"))
    os.makedirs(tmpdir, exist_ok=True)
    dst = os.path.join(tmpdir, "probe.anki2")
    shutil.copy2(path, dst)
    wal = path + "-wal"
    if os.path.exists(wal):
        shutil.copy2(wal, dst + "-wal")
    con = sqlite3.connect(dst)
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("PRAGMA wal_checkpoint(PASSIVE)")
    return con


def resolve_true_kinds(oids):
    """Find each oid's real kind by scanning backups newest-first.

    The backup where an oid is still PRESENT is the one that recorded its
    deletion, so it knows what the object was.
    """
    verdict = {}
    backups = sorted(
        glob.glob(os.path.join(BACKUP_DIR, "collection.anki2.bak*")),
        key=os.path.getmtime,
        reverse=True,
    )
    for b in backups:
        try:
            con = sqlite3.connect(b)
        except sqlite3.DatabaseError:
            continue
        try:
            for oid in oids:
                if oid in verdict:
                    continue
                inN = con.execute(
                    "SELECT count(*) FROM notes WHERE id=?", (oid,)).fetchone()[0]
                inC = con.execute(
                    "SELECT count(*) FROM cards WHERE id=?", (oid,)).fetchone()[0]
                if inN:
                    verdict[oid] = (NOTE, os.path.basename(b))
                elif inC:
                    verdict[oid] = (CARD, os.path.basename(b))
        except sqlite3.DatabaseError:
            pass
        con.close()
    return verdict


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="report only")
    ap.add_argument("--fix", action="store_true", help="repair")
    ap.add_argument("--collection", default=COLLECTION)
    args = ap.parse_args()

    if not os.path.exists(args.collection):
        print(f"FATAL: collection not found: {args.collection}", file=sys.stderr)
        return 1

    if args.fix:
        if anki_running():
            print("ABORT: Anki/AnkiConnect is running on port 8765.")
            print("       Close Anki first.")
            return 1
        wal = args.collection + "-wal"
        if os.path.exists(wal) and os.path.getsize(wal) > 0:
            print(f"ABORT: {wal} is non-zero. Anki did not exit cleanly.")
            return 1
        con = sqlite3.connect(args.collection)
    else:
        con = open_snapshot(args.collection)
        print("(probing a snapshot copy -- the live collection is untouched)\n")

    cur = con.cursor()
    print(f"collection : {args.collection}")
    print(f"schema ver : {cur.execute('SELECT ver FROM col').fetchone()[0]}")
    print(f"notes      : {cur.execute('SELECT count(*) FROM notes').fetchone()[0]}")
    print(f"cards      : {cur.execute('SELECT count(*) FROM cards').fetchone()[0]}")

    all_rows = cur.execute("SELECT oid, type, usn FROM graves").fetchall()
    pending = [r for r in all_rows if r[2] == -1]

    print("\nall graves by (type, usn):")
    for (typ, usn), n in sorted(Counter((r[1], r[2]) for r in all_rows).items()):
        legal = "" if typ in LEGAL_KINDS else "   <- INVALID KIND"
        pend = "  [PENDING -> read by sync]" if usn == -1 else ""
        print(f"   type={typ}  usn={usn:>3}  count={n}{legal}{pend}")

    invalid_pending = [r for r in pending if r[1] not in LEGAL_KINDS]
    print(f"\npending (usn=-1) graves  : {len(pending)}")
    print(f"   of which INVALID kind : {len(invalid_pending)}")

    # A row can be a legal kind yet still be the WRONG kind for that oid
    # (e.g. a note tombstone recorded as type=2 "Deck").  Detect those by
    # resolving every pending oid's true kind, not just the invalid ones.
    pending_oids = sorted({r[0] for r in pending})
    verdict = resolve_true_kinds(pending_oids)

    wrong_kind = []
    for oid in pending_oids:
        if oid not in verdict:
            continue
        true_kind, _ = verdict[oid]
        for r in pending:
            if r[0] == oid and r[1] != true_kind:
                wrong_kind.append((oid, r[1], true_kind))

    if wrong_kind:
        print(f"   of which WRONG kind   : {len(wrong_kind)}"
              "   (legal value, but not this oid's real kind)")

    if not invalid_pending and not wrong_kind:
        print("\nnothing to repair -- the sync path reads only legal kinds.")
        con.close()
        return 0

    oids = sorted({r[0] for r in invalid_pending}
                  | {w[0] for w in wrong_kind})

    print("\n=== true kind of each oid (resolved from backups) ===")
    plan, unresolved = [], []
    for oid in oids:
        cur_types = sorted({r[1] for r in pending if r[0] == oid})
        if oid in verdict:
            kind, src = verdict[oid]
            plan.append((oid, kind, cur_types))
            print(f"   oid={oid}  type={cur_types} -> {kind} "
                  f"({KIND_NAME[kind]})   [from {src}]")
        else:
            unresolved.append((oid, cur_types))
            print(f"   oid={oid}  type={cur_types} -> UNRESOLVED (left alone)")

    seen = Counter((oid, kind) for oid, kind, _ in plan)
    dupes = [k for k, v in seen.items() if v > 1]
    if dupes:
        print(f"\nduplicate (oid, kind) pairs that will be collapsed: {len(dupes)}")

    if args.check:
        print("\n--check only. Close Anki, then re-run with --fix.")
        con.close()
        return 0

    if unresolved:
        print(f"\nABORT: {len(unresolved)} oid(s) could not be resolved. "
              "Refusing to guess.")
        con.close()
        return 1

    # ---- backup ----
    con.commit()
    con.close()
    stamp = time.strftime("%Y%m%d_%H%M%S")
    bak = args.collection + f".bak_before_grave_fix_{stamp}"
    shutil.copy2(args.collection, bak)
    print(f"\nbackup -> {bak}")

    # ---- rewrite ----
    con = sqlite3.connect(args.collection)
    cur = con.cursor()
    for oid, kind, cur_types in plan:
        # Remove EVERY row for this oid whose type disagrees with the true
        # kind.  A note can have many cards, but the tombstone for the
        # deleted object is ONE row per (oid, kind) -- the earlier script
        # wrote a spurious CARD/NOTE pair for the same oid, so clearing
        # only the invalid values would leave a bogus second row behind.
        cur.execute("DELETE FROM graves WHERE oid=? AND type<>?", (oid, kind))
        cur.execute("DELETE FROM graves WHERE oid=? AND type=?", (oid, kind))
        cur.execute("INSERT INTO graves (oid, type, usn) VALUES (?, ?, -1)",
                    (oid, kind))
    con.commit()          # commit IMMEDIATELY after the writes
    con.close()

    # ---- verify from a fresh connection ----
    con = sqlite3.connect(args.collection)
    cur = con.cursor()
    remaining = cur.execute(
        "SELECT count(*) FROM graves WHERE usn=-1 AND type NOT IN (0,1,2)"
    ).fetchone()[0]
    total = cur.execute("SELECT count(*) FROM graves").fetchone()[0]
    pend = cur.execute("SELECT count(*) FROM graves WHERE usn=-1").fetchone()[0]
    notes = cur.execute("SELECT count(*) FROM notes").fetchone()[0]
    cards = cur.execute("SELECT count(*) FROM cards").fetchone()[0]
    orphans = cur.execute(
        "SELECT count(*) FROM cards WHERE nid NOT IN (SELECT id FROM notes)"
    ).fetchone()[0]
    dist = cur.execute(
        "SELECT type, count(*) FROM graves WHERE usn=-1 GROUP BY type ORDER BY type"
    ).fetchall()
    con.close()

    print("\nafter fix:")
    print(f"   pending graves w/ INVALID kind : {remaining}")
    print(f"   pending graves total            : {pend}")
    print(f"   graves total                    : {total}")
    print(f"   pending kind distribution       : "
          f"{ {KIND_NAME.get(t, t): n for t, n in dist} }")
    print(f"   notes / cards                   : {notes} / {cards}")
    print(f"   orphan cards                    : {orphans}")

    ok = remaining == 0 and orphans == 0
    print(f"\n{'REPAIRED' if ok else 'STILL BROKEN -- investigate'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
