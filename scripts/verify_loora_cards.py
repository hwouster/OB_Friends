#!/usr/bin/env python3
"""Strict verifier for the Loora Anki card file.

This mirrors the Obsidian_to_Anki plugin's ACTUAL parse order
(main.js, class Note / AbstractNote):

    constructor():
        split_text  = text.split("\n")
        identifier  = getIdentifier()   # pops LAST line if it matches /ID: (\d+)/
        tags        = getTags()         # pops LAST line if it starts with "Tags: "
        note_type   = split_text[0]    # EXACT string lookup in fields_dict
        field_names = fields_dict[note_type]

    getFields(): each line is matched against field_names with
        line.startsWith(field + ":")
        — a line that matches NO field continues the CURRENT field.

Consequences this verifier enforces:

  * block first line must be EXACTLY the note type name
  * a `tags:` line is NOT a field (English9Qs has no 'tags' field) — it would
    silently become part of the previous field's text
  * Anki tags come from a trailing "Tags: ..." line, which the plugin POPS
  * `<!--ID: ...-->` on a NEW card makes the plugin try to UPDATE a
    non-existent note -> silent skip

The "how much did it verify" line is printed, so a vacuous pass is visible.
"""
import re, sys

P = sys.argv[1] if len(sys.argv) > 1 else \
    "/mnt/e/Languages/English/Loora/Loora-Spoken-English-Anki.md"
NOTE_TYPES = {"English9Qs", "9Qs"}
# English9Qs field order, from the live Note Type + plugin fields_dict
ENGLISH9QS_FIELDS = [
    "title", "topic", "difficulty", "pronunciation", "content", "example",
    "Context", "Obsidian Link", "Q1", "A1", "t1", "Q2", "A2", "t2",
    "Q3", "A3", "t3", "Q4", "A4", "t4", "Q5", "A5", "t5",
    "Q6", "A6", "t6", "Q7", "A7", "t7", "Q8", "A8", "t8",
    "Q9", "A9", "t9", "audio", "source url",
]
REQUIRED = ["title", "topic", "difficulty", "pronunciation", "content",
            "example", "Context", "Obsidian Link"]
AUTO_FILLED = {"Context", "Obsidian Link"}
ID_RE = re.compile(r"(?:<!--)?ID: (\d+)")

text = open(P, encoding="utf-8").read()
blocks = re.findall(r"^START\n(.*?)^END\s*$", text, re.S | re.M)

errors, warns = [], []
print("=" * 74)
print(f"FILE  : {P}")
print(f"blocks: {len(blocks)}")
print("=" * 74)

if not blocks:
    print("FATAL: no START/END blocks found")
    sys.exit(1)


def plugin_split(block):
    """Reproduce the plugin's line handling exactly.

    The plugin does `this.text = note_text.trim()` (main.js, AbstractNote
    constructor) before splitting into lines — so trailing blank lines are
    removed and the LAST non-empty line is what getTags() inspects.
    """
    lines = block.strip().split("\n")
    # getIdentifier(): pops the last line if it has an ID
    identifier = None
    if lines and ID_RE.search(lines[-1]):
        m = ID_RE.search(lines[-1])
        identifier = int(m.group(1))
        lines.pop()
    # getTags(): pops the last line if it starts with "Tags: "
    tags = []
    if lines and lines[-1].startswith("Tags: "):
        tags = lines.pop()[len("Tags: "):].split(" ")
    return lines, identifier, tags


for bi, b in enumerate(blocks, 1):
    lines, identifier, tags = plugin_split(b)

    # --- exact note type on the first line ---
    note_type = lines[0].strip()
    if note_type not in NOTE_TYPES:
        errors.append(f"block {bi}: note type is {note_type!r} (MUST be exactly {NOTE_TYPES})")
        continue

    # --- parse fields the way the plugin does ---
    fields, order, cur = {}, [], None
    for ln in lines[1:]:
        matched = None
        for f in ENGLISH9QS_FIELDS:
            if ln.startswith(f + ":"):
                matched = f
                break
        if matched:
            cur = matched
            fields.setdefault(cur, "")
            order.append(cur)
            fields[cur] += ln[len(matched) + 1:] + "\n"
        else:
            # not a field -> continues the current field
            if cur is None:
                errors.append(f"block {bi}: line before any field: {ln[:50]!r}")
            else:
                fields[cur] += ln + "\n"
    for f in order:
        fields[f] = fields[f].strip("\n")

    title = fields.get("title", "?")
    label = f"block {bi} [{title[:44]}]"

    # --- required head fields ---
    for f in REQUIRED:
        if f not in fields:
            errors.append(f"{label}: missing field '{f}'")
        elif not fields[f].strip():
            if f in AUTO_FILLED:
                warns.append(f"{label}: '{f}' empty (plugin fills this)")
            else:
                errors.append(f"{label}: field '{f}' is EMPTY")

    # --- live pair ---
    for f in ("Q1", "A1", "t1"):
        if f not in fields:
            errors.append(f"{label}: missing live field '{f}'")
        elif not fields[f].strip():
            errors.append(f"{label}: live field '{f}' is EMPTY")

    # --- inline Q/A groups inside A1 ---
    a1 = fields.get("A1", "")
    inline_q = re.findall(r"^▸ Q(\d):", a1, re.M)
    inline_a = re.findall(r"^↳ A(\d):", a1, re.M)
    if inline_q != inline_a:
        errors.append(f"{label}: inline Q/A mismatch Q={inline_q} A={inline_a}")
    nums = [int(x) for x in inline_q]
    if nums and nums != list(range(2, 2 + len(nums))):
        errors.append(f"{label}: inline Q numbers not sequential from 2: {nums}")
    if len(inline_q) < 1:
        warns.append(f"{label}: A1 has no inline Q2+ groups")

    n_syn, n_ant = a1.count("💡 同义:"), a1.count("⚠️ 反义:")
    want = len(inline_q) + 1
    if n_syn != want:
        errors.append(f"{label}: expected {want} synonym markers, found {n_syn}")
    if n_ant != want:
        errors.append(f"{label}: expected {want} antonym markers, found {n_ant}")

    # --- no <!--ID: --> on a NEW card ---
    if identifier is not None:
        errors.append(f"{label}: has ID {identifier} — plugin will try to UPDATE a "
                      "non-existent note (silent skip)")

    # --- Anki tags must come from the trailing 'Tags: ' line ---
    if not tags:
        errors.append(f"{label}: no 'Tags: ' line — Anki card would have no tags")
    else:
        tset = set(tags)
        if "Obsidian_to_Anki" not in tset:
            errors.append(f"{label}: missing Obsidian_to_Anki tag, got {tags}")
        # the plugin splits on spaces -> a tag containing a space would be
        # torn into two broken tags.  Catch that here.
        for t in tags:
            if " " in t:
                errors.append(f"{label}: Anki tag {t!r} contains a space — "
                              "the plugin splits tags on spaces")
        struct = [t for t in tags if t.startswith("Loora::")]
        if not struct:
            errors.append(f"{label}: no Loora:: structured tag, got {tags}")
        else:
            code = struct[0].rsplit("::", 1)[-1]
            if not re.match(r"^[AB]\d{1,2}$", code):
                errors.append(f"{label}: tag code {code!r} should look like A01 / B05")
            m = re.search(r"Loora ([AB]\d+)", title)
            if m and m.group(1) != code:
                errors.append(f"{label}: tag code {code!r} != title code {m.group(1)!r}")

    # --- t1 slug ---
    t1 = fields.get("t1", "")
    if t1 and not re.match(r"^[a-z0-9-]+$", t1.strip()):
        warns.append(f"{label}: t1 not slug-like: {t1!r}")

    # --- difficulty CEFR ---
    d = fields.get("difficulty", "")
    if d and not re.match(r"^[ABC][12](-[ABC][12])?$", d.strip()):
        warns.append(f"{label}: difficulty {d!r} not CEFR-like")

    # --- pronunciation IPA ---
    pr = fields.get("pronunciation", "")
    if pr and not (pr.strip().startswith("/") and pr.strip().endswith("/")):
        warns.append(f"{label}: pronunciation not /.../ form: {pr!r}")

    print(f"  block {bi:2d}: {len(fields):2d} fields, {len(inline_q)+1} Q/A groups, "
          f"tags={tags}")

print("=" * 74)
n_groups = sum(len(re.findall(r"^▸ Q(\d):", b, re.M)) + 1 for b in blocks)
print(f"COVERAGE: {len(blocks)} blocks, {n_groups} Q/A groups total")
print(f"ERRORS  : {len(errors)}")
for e in errors:
    print(f"  x {e}")
print(f"WARNINGS: {len(warns)}")
for w in warns[:6]:
    print(f"  ! {w}")
if len(warns) > 6:
    print(f"  ... and {len(warns)-6} more warnings")
print("=" * 74)

if errors:
    print("FAIL")
    sys.exit(1)
print("ALL CHECKS PASSED")
sys.exit(0)
