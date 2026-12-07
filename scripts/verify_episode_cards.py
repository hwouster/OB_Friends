#!/usr/bin/env python3
"""
verify_episode_cards.py — Static self-verification for a Friends-style
episode page (15 START...END blocks).

Run after writing episodes/sSSNN.md to catch the most common failures BEFORE
the user runs the Obsidian-to-Anki scan (which is much slower to debug):

  python3 scripts/verify_episode_cards.py /path/to/episodes/s01e06.md

Checks performed:
1. START/END count = 15 (configurable via --expected-cards)
2. NO stray <!--ID: NNN--> comments (see below — IDs must NOT be agent-written)
3. Every card has all required fields:
   English9Qs, topic:, difficulty:, pronunciation:, content:,
   example:, Q1:, A1:, Q2:, A2:, 💡 同义:, ⚠️ 反义:, t1:
3b. The FIRST LINE of each block is exactly a valid note type name
    (e.g. "English9Qs" — NOT "|English9Qs"). The plugin reads the note
    type from line 1; a stray character makes it silently skip the card.
3c. The last line of each block is a normal field (warning)
4. difficulty values fall in the documented CEFR set (A1/A2/B1/B2/C1/C2)
5. Exactly one `FILE TAGS:` line at the top of the page (Anki deck routing)
6. The [说话人，场景] speaker-scene reference appears in A1/A2 (warning)

Exit codes:
  0 — all checks passed
  1 — one or more checks failed (details printed to stderr)

CRITICAL — why check #2 INVERTS the old rule (learned 2026-10-22):

An earlier version of this script REQUIRED 15 unique `<!--ID: NNN-->`
comments. That is WRONG and actively harmful. The Obsidian_to_Anki plugin
uses `<!--ID: N-->` as a link back to an EXISTING Anki note; the plugin
writes those comments ITSELF after a successful addNote. If the agent
stamps IDs onto a brand-new episode page, the plugin enters "update
mode", calls updateNoteFields on note IDs that don't exist, AnkiConnect
tolerates the unknown IDs silently, the scan reports "All done!", and the
user gets ZERO cards. Console shows one red warning per block:
    ⚠ Note with id 1791177811975 in file episodes/s01e06.md does not exist in Anki!

So the correct invariant is the OPPOSITE: a freshly authored episode page
must contain ZERO IDs. The plugin adds them on the next scan. See pitfall
#18 in SKILL.md.

Similarly, check #6 looks for the [说话人，场景] reference in `example:`,
but the established convention (and the S01E01-S01E05 shipped pages) puts
the speaker-scene reference in the `A1:`/`A2:` multi-line answer, with
`example:` carrying the verbatim dialogue. Matching E05 is what matters.
"""
from __future__ import annotations
import argparse
import json
import re
import sys
from pathlib import Path


REQUIRED_FIELDS = [
    "English9Qs", "topic:", "difficulty:", "pronunciation:", "content:",
    "example:", "Q1:", "A1:", "Q2:", "A2:", "💡 同义:", "⚠️ 反义:", "t1:",
]
VALID_CEFR = {"A1", "A2", "B1", "B2", "C1", "C2"}
SPEAKER_REF_RE = (
    r"\[[^\]]*[，,][^\]]*\]"  # [说话人，场景] — comma-separated (canonical)
    r"|\[[^\]]*[、][^\]]*\]"  # [服务员、医生、朋友通用] — ideographic-comma list
    r"|\[[^\]]*[，,]\s[^\]]*\]"
    # Chinese word-order variant: [Joey 在 Monica 家客廳...] / [Chandler 被摸大腿後的反擊]
    # No comma — speaker name followed by a scene phrase. Note: no trailing \b,
    # because \b does not fire at a CJK/ASCII boundary in Python's re.
    r"|\[[A-Z][a-zA-Z'. ]{0,20}[\s]*[\u4e00-\u9fff][^\]]*\]"
)
SPEAKER_REF_RE = re.compile(SPEAKER_REF_RE)
ID_RE = re.compile(r"<!--ID:\s*(\d+)\s*-->")


def parse_blocks(content: str) -> list[tuple[int, int, str]]:
    """Return list of (start_line, end_line, block_text) for each START...END pair."""
    lines = content.split("\n")
    blocks: list[tuple[int, int, str]] = []
    start_idx: int | None = None
    for i, line in enumerate(lines, 1):
        if line.strip() == "START":
            start_idx = i
        elif line.strip() == "END" and start_idx is not None:
            block_text = "\n".join(lines[start_idx - 1:i])
            blocks.append((start_idx, i, block_text))
            start_idx = None
    return blocks


def check(
    name: str, ok: bool, detail: str = "",
    errors: list[str] | None = None, warnings: list[str] | None = None,
) -> bool:
    marker = "✓" if ok else "✗"
    print(f"  {marker} {name}" + (f"  ({detail})" if detail else ""))
    if not ok and errors is not None:
        errors.append(detail or name)
    return ok


def find_plugin_fields_dict(episode_path: Path) -> dict | None:
    """Read the Obsidian_to_Anki plugin's live `fields_dict` if we can find it.

    The plugin resolves a card's note type by looking the block's first line up
    in this table by EXACT string. Reading the plugin's own config lets the
    verifier cross-check against the real thing instead of a hardcoded list.

    Looks for `<vault>/.obsidian/plugins/obsidian-to-anki-plugin/data.json`,
    walking up from the episode file. Returns None when not found (the caller
    downgrades that to a warning).
    """
    here = episode_path.resolve()
    for parent in here.parents:
        cand = parent / ".obsidian" / "plugins" / "obsidian-to-anki-plugin" / "data.json"
        if cand.is_file():
            try:
                data = json.loads(cand.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                return None
            fd = data.get("fields_dict")
            if isinstance(fd, dict) and fd:
                return fd
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description="Self-verify a Friends episode page")
    ap.add_argument("path", type=Path, help="episodes/sSSNN.md file")
    ap.add_argument(
        "--expected-cards", type=int, default=15,
        help="Expected number of START...END blocks (default: 15)",
    )
    ap.add_argument(
        "--allow-ids", action="store_true",
        help="Permit <!--ID: N--> comments (only for pages being RE-edited, not new ones)",
    )
    args = ap.parse_args()

    if not args.path.exists():
        print(f"FAIL: {args.path} not found", file=sys.stderr)
        return 1

    content = args.path.read_text(encoding="utf-8")
    blocks = parse_blocks(content)

    errors: list[str] = []
    warnings: list[str] = []

    print(f"\nVerifying {args.path.name}  ({len(blocks)} blocks found)")
    print("-" * 60)

    # 1. START/END count
    check(
        f"START...END count = {args.expected_cards}",
        len(blocks) == args.expected_cards,
        f"got {len(blocks)}", errors,
    )

    # 2. NO agent-written IDs (the inverse of the old, broken rule)
    ids = ID_RE.findall(content)
    if args.allow_ids:
        dupes = len(ids) - len(set(ids))
        check(
            "IDs unique (--allow-ids)",
            dupes == 0,
            f"{len(ids)} IDs, {len(set(ids))} unique", errors,
        )
    else:
        check(
            "No stray <!--ID: N--> comments (new episode must have ZERO)",
            len(ids) == 0,
            f"{len(ids)} found — plugin will enter UPDATE mode and create 0 cards!"
            if ids else "0 IDs — correct, plugin will CREATE notes", errors,
        )

    # 3. Required fields per block
    for i, (_, _, block) in enumerate(blocks, 1):
        missing = [f for f in REQUIRED_FIELDS if f not in block]
        if missing:
            check(f"Card {i}: has all required fields", False,
                  f"missing: {missing}", errors)
        else:
            check(f"Card {i}: has all required fields", True)

    # 3b. The FIRST LINE of each block must be a valid note type name.
    #     (learned 2026-12-07 — this is why 30 cards silently vanished)
    #
    #     The Obsidian_to_Anki plugin reads the note type from the block's
    #     first line (`getNoteType()` returns `split_text[0]`) and looks it up
    #     in its `fields_dict`. A stray character — e.g. "|English9Qs" instead
    #     of "English9Qs" — makes the lookup miss, the plugin sets
    #     `no_note_type = true` and returns NOTE_TYPE_ERROR, and the scan
    #     **silently skips every affected card** while still reporting
    #     "All done!". Zero cards created, zero errors shown.
    #
    #     NOTE: "English9Qs" appears in REQUIRED_FIELDS as a substring check,
    #     so "|English9Qs" passes that check. This check is the only thing
    #     that catches it.
    VALID_NOTE_TYPES = {"English9Qs", "9Qs"}
    bad_types = []
    for i, (_, _, block) in enumerate(blocks, 1):
        # block_text starts with the literal "START" line, so the note type is
        # the next non-empty line. Be tolerant of leading blank lines.
        blines = [ln for ln in block.split("\n") if ln.strip()]
        first = blines[1].strip() if len(blines) > 1 and blines[0].strip() == "START" else (
            blines[0].strip() if blines else "")
        if first not in VALID_NOTE_TYPES:
            bad_types.append(f"card {i}: {first!r}")
    check(
        "First line of every block is a valid note type name",
        not bad_types,
        "; ".join(bad_types[:4]) + (f" (+{len(bad_types)-4} more)" if len(bad_types) > 4 else "")
        if bad_types
        else "English9Qs (plugin reads note type from line 1)",
        errors,
    )

    # 3b-2. Cross-check against the PLUGIN'S OWN fields_dict when available.
    #      The plugin looks the first line up by EXACT string in this table;
    #      a miss means NOTE_TYPE_ERROR and the card is silently skipped.
    #      Reading the plugin's live config catches note types this script
    #      doesn't know about (and vice-versa).
    plugin_cfg = find_plugin_fields_dict(args.path)
    if plugin_cfg is not None:
        unknown = []
        for i, (_, _, block) in enumerate(blocks, 1):
            blines = [ln for ln in block.split("\n") if ln.strip()]
            first = blines[1].strip() if len(blines) > 1 and blines[0].strip() == "START" else (
                blines[0].strip() if blines else "")
            if first not in plugin_cfg:
                unknown.append(f"card {i}: {first!r}")
        check(
            "Every note type exists in the plugin's fields_dict (live config)",
            not unknown,
            "; ".join(unknown[:4]) + (f" (+{len(unknown)-4} more)" if len(unknown) > 4 else "")
            if unknown
            else f"{len(plugin_cfg)} note types known to the plugin",
            errors,
        )
    else:
        check(
            "Plugin fields_dict cross-check (warning)",
            True,
            "plugin data.json not found next to the episode — skipped",
            warnings,
        )

    # 3c. The plugin pops the LAST line of a block for the `Tags:` prefix and
    #     the `<!--ID: N-->` identifier. A trailing `t1:` line is fine, but a
    #     stray trailing `|` or empty line shifts what the plugin sees.
    #     (warning only — the note-type check above is the fatal one.)
    weird_last = []
    for i, (_, _, block) in enumerate(blocks, 1):
        blines = [ln for ln in block.split("\n") if ln.strip()]
        last = blines[-1].strip() if blines else ""
        if not last or last.startswith("|"):
            weird_last.append(f"card {i}: {last!r}")
    check(
        "Last line of every block is a normal field (warning)",
        not weird_last,
        "; ".join(weird_last) if weird_last else "",
        warnings,
    )

    # 4. CEFR values
    in_block_diff = []
    for _, _, block in blocks:
        m = re.search(r"^difficulty:\s*(\S+)", block, re.MULTILINE)
        if m:
            in_block_diff.append(m.group(1))
    bad = [d for d in in_block_diff if d not in VALID_CEFR]
    from collections import Counter
    dist = Counter(in_block_diff)
    check(
        "All card difficulties are valid CEFR (A1-C2)",
        not bad and len(in_block_diff) == len(blocks),
        f"invalid: {bad}" if bad
        else f"distribution: {dict(sorted(dist.items()))}",
        errors,
    )

    # 5. FILE TAGS line (Anki deck routing via Obsidian tags)
    tag_lines = re.findall(r"^FILE TAGS:\s*(.+?)$", content, re.MULTILINE)
    check(
        "Exactly one FILE TAGS: line present",
        len(tag_lines) == 1,
        f"{len(tag_lines)} found" if len(tag_lines) != 1
        else f"→ {tag_lines[0]}",
        errors,
    )

    # 6. Speaker+scene reference in A1/A2 (the established convention)
    missing_ref = []
    for i, (_, _, b) in enumerate(blocks, 1):
        answers = "\n".join(
            re.findall(r"^A[12]:\s*(.+?)(?=\n[A-Z0-9#✅⚠💡]|\n\n|\Z)",
                       b, re.MULTILINE | re.DOTALL)
        )
        if not SPEAKER_REF_RE.search(answers):
            missing_ref.append(i)
    check(
        "A1/A2 answers carry a [说话人，场景] reference (warning)",
        not missing_ref,
        f"missing in cards: {missing_ref}" if missing_ref else "",
        warnings,
    )

    print("-" * 60)
    if errors:
        print(f"\nFAIL: {len(errors)} error(s)", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1
    if warnings:
        print(f"\nPASS with {len(warnings)} warning(s):")
        for w in warnings:
            print(f"  ! {w}")
    else:
        print("\nALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
