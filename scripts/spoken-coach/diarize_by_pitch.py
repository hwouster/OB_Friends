#!/usr/bin/env python3
"""Diarize a conversation by pitch (F0) — no diarization model required.

    python3 diarize_by_pitch.py AUDIO.wav OUT.json [threshold_hz]

Splits the recording into speech segments, estimates each segment's median F0 by
autocorrelation, and labels segments MALE / FEMALE by a threshold chosen from the
observed F0 histogram.

Why this exists: whisper gives word timings but not speaker identity, and you need
speaker identity to give per-turn language advice to the right person. A small
speaker-diarization model would be overkill for a two-person conversation — pitch
alone separates a male/female pair cleanly, because the F0 distribution is bimodal
with a wide empty gap between the modes.

Method:
  1. 20 ms frames -> RMS in dB
  2. noise floor = 10th percentile, speech peak = 95th percentile
  3. threshold = floor + 0.18 * (peak - floor)
  4. merge voiced frames separated by < 0.35 s, drop segments < 0.4 s
  5. per segment: median F0 over voiced 40 ms frames (20 ms hop)
  6. threshold F0 at the value you pass (default 170 Hz)

IMPORTANT: after running, PRINT the F0 histogram and check that the threshold sits
in an empty gap. If it does not, pick a different threshold — a hardcoded one
breaks on a different voice pair (e.g. a child, or a low-voiced woman).

Also print each segment's speaker so you can sanity-check against the transcript
semantics (e.g. "Hello, Sean" should come from the other speaker).
"""
import json
import sys
import wave

import numpy as np

WAV = sys.argv[1]
OUT = sys.argv[2]
THRESH = float(sys.argv[3]) if len(sys.argv) > 3 else 170.0

w = wave.open(WAV, "rb")
SR = w.getframerate()
RAW = w.readframes(w.getnframes())
w.close()
A = np.frombuffer(RAW, dtype=np.int16).astype(np.float32) / 32768.0
DUR = len(A) / SR

# ---- 1. speech activity -------------------------------------------------
FRAME = int(0.02 * SR)
NFR = len(A) // FRAME
E = np.array([np.sqrt((A[i * FRAME:(i + 1) * FRAME] ** 2).mean()) for i in range(NFR)])
DB = 20 * np.log10(E + 1e-9)
floor = float(np.percentile(DB, 10))
peak = float(np.percentile(DB, 95))
thresh_db = floor + (peak - floor) * 0.18
voiced = DB > thresh_db

spans = []
i = 0
while i < NFR:
    if voiced[i]:
        j = i
        while j < NFR and voiced[j]:
            j += 1
        spans.append((i * FRAME / SR, j * FRAME / SR))
        i = j
    else:
        i += 1

merged = []
for s, e in spans:
    if merged and s - merged[-1][1] < 0.35:
        merged[-1] = (merged[-1][0], e)
    else:
        merged.append((s, e))
merged = [(s, e) for s, e in merged if e - s >= 0.4]


# ---- 2. pitch per segment ----------------------------------------------
def f0_track(x, sr):
    fr, hop = int(0.04 * sr), int(0.02 * sr)
    f0s = []
    for i in range(0, len(x) - fr, hop):
        win = x[i:i + fr] - x[i:i + fr].mean()
        if np.sqrt((win ** 2).mean()) < 0.010:
            continue
        c = np.correlate(win, win, mode="full")[fr - 1:]
        lo, hi = sr // 400, sr // 70
        if hi >= len(c):
            hi = len(c) - 1
        s = c[lo:hi]
        if len(s) == 0:
            continue
        j = int(np.argmax(s))
        if s[j] <= 0.32 * c[0]:
            continue
        f0s.append(sr / (lo + j))
    return f0s


rows = []
for i, (s, e) in enumerate(merged):
    xi = A[int(s * SR):int(e * SR)]
    f0s = f0_track(xi, SR)
    med = float(np.median(f0s)) if len(f0s) >= 4 else None
    cen = None
    if len(xi) > 800:
        sp = np.abs(np.fft.rfft(xi * np.hanning(len(xi))))
        fr = np.fft.rfftfreq(len(xi), 1 / SR)
        cen = float((sp * fr).sum() / (sp.sum() + 1e-9))
    rows.append({
        "i": i, "s": round(s, 2), "e": round(e, 2), "dur": round(e - s, 2),
        "f0": round(med, 1) if med else None,
        "f0n": len(f0s),
        "cen": round(cen) if cen else None,
        "spk": ("M" if med and med < THRESH else
                "F" if med else "?"),
    })

f0s = [r["f0"] for r in rows if r["f0"]]
print(f"duration        : {DUR:.1f}s")
print(f"noise floor     : {floor:.1f} dB")
print(f"speech peak     : {peak:.1f} dB")
print(f"SNR             : {peak - floor:.1f} dB")
print(f"speech segments : {len(rows)}  (with pitch: {len(f0s)})")
print(f"threshold       : {THRESH} Hz")
print()
print("F0 histogram — the threshold must sit in an EMPTY gap:")
edges = [0, 90, 110, 130, 150, 170, 190, 210, 240, 280, 330, 450]
for lo, hi in zip(edges, edges[1:]):
    n = len([f for f in f0s if lo <= f < hi])
    bar = "#" * n
    mark = "  <-- threshold" if lo == THRESH else ""
    print(f"  [{lo:3d},{hi:3d}) {n:3d} {bar}{mark}")
print()
from collections import Counter
print("speaker split:", dict(Counter(r["spk"] for r in rows)))
print()
print("timeline:")
for r in rows:
    f = f"{r['f0']:6.1f}" if r["f0"] else "   ---"
    print(f"  {r['i']:3d} {r['s']:7.2f}-{r['e']:7.2f} ({r['dur']:5.2f}s) "
          f"{r['spk']} F0={f}")

json.dump({
    "audio": WAV, "duration": DUR, "sr": SR,
    "noise_floor_db": floor, "peak_db": peak, "snr_db": peak - floor,
    "threshold_hz": THRESH, "segments": rows,
}, open(OUT, "w", encoding="utf-8"), indent=1)
print(f"\nwrote {OUT}")
