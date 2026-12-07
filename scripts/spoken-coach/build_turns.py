#!/usr/bin/env python3
"""Merge a transcript + a pitch diarization into speaker-attributed dialogue turns,
and compute fluency metrics for the target speaker.

    python3 build_turns.py TRANSCRIPT.json DIARIZATION.json OUT.json \
                         [--target M|F] [--name "Sean"]

Inputs
------
TRANSCRIPT.json    from transcribe_conversation.py  (words: w/s/e/p)
DIARIZATION.json   from diarize_by_pitch.py         (segments: s/e/spk/f0)

Output
------
OUT.json:
  {
    "info": {...},
    "turns": [ {n, spk, s, e, dur, gap_before, text, words:[...]}, ... ],
    "metrics": { ... per-target-speaker fluency metrics ... }
  }

Why the gap matters
-------------------
A long pause is only a *stall* if the SAME speaker continues after it. Long pauses
are usually the learner waiting for the other person to answer. Counting those as
hesitation produces nonsense metrics — on a fluent learner it read "59 wpm" when
the real figure was ~150.

So: `gap_before` is recorded on every turn, and `stalls` only counts gaps that
occur INSIDE a turn (same speaker continuing), never the gap before a turn starts.
"""

import argparse
import json
import re
from collections import Counter

ap = argparse.ArgumentParser()
ap.add_argument("transcript")
ap.add_argument("diarization")
ap.add_argument("out")
ap.add_argument("--target", default="M", choices=["M", "F"])
ap.add_argument("--name", default="learner")
ap.add_argument("--gap", type=float, default=0.7,
                help="seconds of silence that split two turns of the same speaker")
ap.add_argument("--pause", type=float, default=0.45,
                help="seconds of silence inside a turn that counts as a stall")
args = ap.parse_args()

tx = json.load(open(args.transcript, encoding="utf-8"))
dia = json.load(open(args.diarization, encoding="utf-8"))
segs = dia["segments"]


def speaker_for(s, e):
    """Majority vote of the diarized segments overlapping [s,e]."""
    votes = {"M": 0.0, "F": 0.0}
    for r in segs:
        ov = min(e, r["e"]) - max(s, r["s"])
        if ov > 0 and r["spk"] in votes:
            votes[r["spk"]] += ov
    if abs(votes["M"] - votes["F"]) < 0.05:
        return "?"
    return "M" if votes["M"] > votes["F"] else "F"


# ---- flatten words, tag each with a speaker ---------------------------
words = []
for s in tx["segments"]:
    for w in (s.get("words") or []):
        words.append({
            "w": w["w"].strip(),
            "s": w["s"], "e": w["e"], "p": w["p"],
            "spk": speaker_for(w["s"], w["e"]),
        })
words.sort(key=lambda x: x["s"])

# ---- group into turns -------------------------------------------------
turns = []
cur = None
for w in words:
    if cur and (w["spk"] != cur["spk"] or w["s"] - cur["e"] > args.gap):
        turns.append(cur)
        cur = None
    if cur is None:
        cur = {"spk": w["spk"], "s": w["s"], "e": w["e"], "words": []}
    cur["e"] = w["e"]
    cur["words"].append(w)
if cur:
    turns.append(cur)

for i, t in enumerate(turns):
    t["n"] = i + 1
    t["dur"] = round(t["e"] - t["s"], 2)
    t["gap_before"] = round(t["s"] - (turns[i - 1]["e"] if i else 0), 2)
    t["text"] = " ".join(x["w"] for x in t["words"] if x["w"])
    t["words"] = [{"w": x["w"], "s": x["s"], "e": x["e"], "p": x["p"]} for x in t["words"]]

# contiguous runs: words separated by > 0.5 s start a new run
def _runs(turn_words, boundary=0.5):
    """Split one turn's word list into runs separated by > boundary seconds."""
    out = []
    ws = list(turn_words)
    if not ws:
        return out
    cur = [ws[0]]
    for a, b in zip(ws, ws[1:]):
        if b["s"] - a["e"] <= boundary:
            cur.append(b)
        else:
            out.append(cur)
            cur = [b]
    out.append(cur)
    return out


def _mean_run_length(learner_turns):
    lens = [len(r) for t in learner_turns for r in _runs(t["words"])]
    return sum(lens) / len(lens) if lens else 0.0


def _single_word_runs(learner_turns):
    return sum(1 for t in learner_turns for r in _runs(t["words"]) if len(r) == 1)


# ---- fluency metrics for the target speaker ---------------------------
mine = [t for t in turns if t["spk"] == args.target]
W = [x for t in mine for x in t["words"]]
spoken = sum(x["e"] - x["s"] for x in W)
lex = [x["w"] for x in W if re.search(r"[A-Za-z']", x["w"])]

# stalls: silence INSIDE a turn (same speaker continues)
stalls = []
for t in mine:
    for a, b in zip(t["words"], t["words"][1:]):
        g = b["s"] - a["e"]
        if g > args.pause:
            stalls.append({"at": round(a["e"], 2), "gap": round(g, 2),
                           "after": a["w"], "before": b["w"]})

# immediate repetitions (stalls)
reps = []
for t in mine:
    for a, b in zip(t["words"], t["words"][1:]):
        if (a["w"].lower().strip(".,") == b["w"].lower().strip(".,")
                and a["w"].strip(".,").isalpha()):
            reps.append({"at": round(a["s"], 2), "word": a["w"]})

# fillers
FILLERS = {
    "uh": r"\buh\b", "um": r"\bum\b", "you know": r"\byou know\b",
    "like": r"^like$", "actually": r"\bactually\b", "sort of": r"\bsort of\b",
    "kind of": r"\bkind of\b", "I mean": r"\bi mean\b", "well": r"^well$",
    "so": r"^so$", "just": r"\bjust\b", "really": r"\breally\b",
    "maybe": r"\bmaybe\b",
}
fillers = {}
for k, rx in FILLERS.items():
    hits = [x for x in W if re.search(rx, x["w"], re.I)]
    if hits:
        fillers[k] = {"count": len(hits), "at": [round(h["s"], 2) for h in hits]}

# openings
opens = [t["text"].strip() for t in mine
         if re.match(r"^(yes|no|uh|um|sure|okay|right)\b", t["text"].strip(), re.I)]

# low-confidence words = ASR was unsure -> likely unclear pronunciation
lowconf = [{"w": x["w"], "at": round(x["s"], 2), "p": x["p"]}
           for x in W if x["p"] < 0.5]

# vocabulary-level flags (each fires on a specific, fixable pattern)
PATTERNS = {
    "past-missing (hear→heard)": r"\bi hear about\b",
    "past-missing (tried→try)":   r"\bi sometimes tried\b",
    "subject-verb (were→was)":    r"\bsomething were\b",
    "will-for-present":            r"\bwill be (perfection|perfect|great|good)\b",
    "missing 'with' (mixed tea)": r"\bcoffee mixed tea\b",
    "bare 'where use'":           r"\bwhere use\b",
    "no-notes-aroma":             r"\bno notes\b",
    "the-one-I-like-most-about":  r"\bthe one i like most about\b",
    "pair-the-X":                 r"\bpair the\b",
    "fridays-brand":              r"\bat friday's\b",
}
flags = {}
for k, rx in PATTERNS.items():
    hits = [{"at": round(x["s"], 2), "w": x["w"]}
            for x in W if re.search(rx, x["w"], re.I)]
    if hits:
        flags[k] = hits

metrics = {
    "name": args.name,
    "target_speaker": args.target,
    "turns": len(mine),
    "total_turns": len(turns),
    "word_count": len(lex),
    "spoken_seconds": round(spoken, 1),
    "wpm": round(len(lex) / (spoken / 60)) if spoken else 0,
    # The headline metric: separates "hesitant" from "word-by-word translation".
    # Native English ≈ 0.30–0.35 s per word.
    "mean_word_duration": round(spoken / len(lex), 3) if lex else 0,
    # How many words the learner produces per unbroken run (gap ≤ 0.5 s).
    # Native ≈ 5–8 words. Short runs + high mean_word_duration = translation mode.
    "mean_run_length": round(_mean_run_length(mine), 2),
    "single_word_runs": _single_word_runs(mine),
    "mean_turn_seconds": round(spoken / len(mine), 2) if mine else 0,
    "mean_gap_before_seconds": round(
        sum(t["gap_before"] for t in mine) / len(mine), 2) if mine else 0,
    "internal_stalls": len(stalls),
    "stall_detail": stalls,
    "repetitions": reps,
    "fillers": fillers,
    "filler_total": sum(f["count"] for f in fillers.values()),
    "opens_with_yes_no": len(opens),
    "openings": opens,
    "low_confidence_words": lowconf,
    "pattern_flags": flags,
    "speaker_split": dict(Counter(t["spk"] for t in turns)),
}

out = {
    "info": {
        "transcript": args.transcript,
        "diarization": args.diarization,
        "duration": tx.get("info", {}).get("duration"),
        "asr_model": tx.get("info", {}).get("model"),
        "f0_threshold_hz": dia.get("threshold_hz"),
        "snr_db": round(dia.get("snr_db", 0), 1),
    },
    "turns": turns,
    "metrics": metrics,
}
json.dump(out, open(args.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---- human-readable summary ------------------------------------------
m = metrics
print(f"=== {m['name']} ({args.target}) — {m['turns']}/{m['total_turns']} turns ===")
print(f"  words            : {m['word_count']}  ({m['spoken_seconds']}s spoken)")
print(f"  WPM              : {m['wpm']}   (native conversation 140-160)")
print(f"  mean word dur    : {m['mean_word_duration']}s  (native 0.30-0.35s)"
      f"  {'<-- ' + str(round(m['mean_word_duration']/0.33, 2)) + 'x native' if m['mean_word_duration'] > 0.55 else ''}")
print(f"  mean run length  : {m['mean_run_length']} words  (native 5-8)"
      f"   {m['single_word_runs']} single-word runs")
print(f"  mean turn length : {m['mean_turn_seconds']}s")
print(f"  mean gap before  : {m['mean_gap_before_seconds']}s")
print(f"  internal stalls  : {m['internal_stalls']}  (> {args.pause}s inside a turn)")
print(f"  repetitions      : {len(m['repetitions'])}")
print(f"  fillers          : {m['filler_total']}  {({k: v['count'] for k, v in m['fillers'].items()})}")
print(f"  opens w/ yes/no  : {m['opens_with_yes_no']}")
print(f"  speaker split    : {m['speaker_split']}")
if m["pattern_flags"]:
    print("  pattern flags:")
    for k, v in m["pattern_flags"].items():
        print(f"    {k}: {len(v)}  {[h['at'] for h in v]}")
if m["low_confidence_words"]:
    print(f"  low-confidence (ASR unsure): "
          f"{[x['w'] for x in m['low_confidence_words']]}")
print(f"\nwrote {args.out}")
