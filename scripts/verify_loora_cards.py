#!/usr/bin/env python3
"""Strict verifier for the Loora Anki card file.

Parses exactly the way the Obsidian_to_Anki plugin parses:

  * the block's FIRST line (after START) must be EXACTLY the note type name
  * a field's value continues until the next `field:` line or END
  * `<!--ID: -->` on a NEW card makes the plugin try to UPDATE a
    non-existent note -> silent skip
  * the Note Type has Q1..Q9 / A1..A9 / t1..t9; only Q1/A1/t1 are live, the
    extra pairs live INSIDE the A1 field as `▸ Qn:` / `↳ An:` groups
    (this is the Friends-vault convention)

The check "how much did it verify" is printed, so a vacuous pass is visible.
"""
import re, sys

P = sys.argv[1] if len(sys.argv) > 1 else \
    "/mnt/e/Languages/English/Loora/Loora-Spoken-English-Anki.md"
NOTE_TYPES = {"English9Qs", "9Qs"}
REQUIRED = ["title", "topic", "difficulty", "pronunciation", "content",
            "example", "Context", "Obsidian Link"]
FIELD_RE = re.compile(r"^([A-Za-z][A-Za-z0-9 ]*):\s?(.*)$")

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

for bi, b in enumerate(blocks, 1):
    lines = b.split("\n")

    # --- CHECK: exact note type on the first line of the block body ---
    note_type = lines[0].strip()
    if note_type not in NOTE_TYPES:
        errors.append(f"block {bi}: note type is {note_type!r} (MUST be exactly {NOTE_TYPES})")
        continue

    # --- parse fields the way the plugin does ---
    fields, order, cur, buf = {}, [], None, []
    for ln in lines[1:]:
        m = FIELD_RE.match(ln)
        if m:
            if cur is not None:
                fields[cur] = "\n".join(buf).strip("\n")
            cur, buf = m.group(1), [m.group(2)]
            order.append(cur)
        elif cur is not None:
            buf.append(ln)
    if cur is not None:
        fields[cur] = "\n".join(buf).strip("\n")

    title = fields.get("title", "?")
    label = f"block {bi} [{title[:44]}]"

    # --- required head fields ---
    # Context / Obsidian Link are AUTO-FILLED by the plugin (Add Context /
    # Add File Link toggles), so an empty value is expected — warn, don't fail.
    AUTO_FILLED = {"Context", "Obsidian Link"}
    for f in REQUIRED:
        if f not in fields:
            errors.append(f"{label}: missing field '{f}'")
        elif not fields[f].strip():
            if f in AUTO_FILLED:
                warns.append(f"{label}: '{f}' empty (plugin fills this)")
            else:
                errors.append(f"{label}: field '{f}' is EMPTY")

    # --- live pair Q1 / A1 / t1 ---
    for f in ("Q1", "A1", "t1"):
        if f not in fields:
            errors.append(f"{label}: missing live field '{f}'")
        elif not fields[f].strip():
            errors.append(f"{label}: live field '{f}' is EMPTY")

    # --- inline Q/A groups inside A1 ---
    inline_q = re.findall(r"^▸ Q(\d):", fields.get("A1", ""), re.M)
    inline_a = re.findall(r"^↳ A(\d):", fields.get("A1", ""), re.M)
    if inline_q != inline_a:
        errors.append(f"{label}: inline Q/A mismatch Q={inline_q} A={inline_a}")
    nums = [int(x) for x in inline_q]
    if nums and nums != list(range(2, 2 + len(nums))):
        errors.append(f"{label}: inline Q numbers not sequential from 2: {nums}")
    if len(inline_q) < 1:
        warns.append(f"{label}: A1 has no inline Q2+ groups")

    # --- every inline group must carry 同义 + 反义 markers ---
    a1 = fields.get("A1", "")
    n_syn = a1.count("💡 同义:")
    n_ant = a1.count("⚠️ 反义:")
    want = len(inline_q) + 1
    if n_syn != want:
        errors.append(f"{label}: expected {want} synonym markers, found {n_syn}")
    if n_ant != want:
        errors.append(f"{label}: expected {want} antonym markers, found {n_ant}")

    # --- no <!--ID: --> on a NEW card ---
    if "<!--ID:" in b:
        errors.append(f"{label}: has <!--ID: --> — plugin will try to UPDATE a "
                      "non-existent note (silent skip)")

    # --- t1 must be a slug ---
    t1 = fields.get("t1", "")
    if t1 and not re.match(r"^[a-z0-9-]+$", t1.strip()):
        warns.append(f"{label}: t1 not slug-like: {t1!r}")

    # --- difficulty CEFR ---
    d = fields.get("difficulty", "")
    if d and not re.match(r"^[ABC][12](-[ABC][12])?$", d.strip()):
        warns.append(f"{label}: difficulty {d!r} not CEFR-like")

    # --- pronunciation IPA form ---
    pr = fields.get("pronunciation", "")
    if pr and not (pr.strip().startswith("/") and pr.strip().endswith("/")):
        warns.append(f"{label}: pronunciation not /.../ form: {pr!r}")

    # --- topic non-empty ---
    if not fields.get("topic", "").strip():
        errors.append(f"{label}: topic empty")

    print(f"  block {bi:2d}: {len(fields):2d} fields, {len(inline_q)+1} Q/A groups  | {title[:52]}")

print("=" * 74)
n_groups = sum(len(re.findall(r"^▸ Q(\d):", b, re.M)) + 1 for b in blocks)
print(f"COVERAGE: {len(blocks)} blocks, {n_groups} Q/A groups total")
print(f"ERRORS  : {len(errors)}")
for e in errors:
    print(f"  ✗ {e}")
print(f"WARNINGS: {len(warns)}")
for w in warns:
    print(f"  ⚠ {w}")
print("=" * 74)

if errors:
    print("FAIL")
    sys.exit(1)
print("ALL CHECKS PASSED")
sys.exit(0)
