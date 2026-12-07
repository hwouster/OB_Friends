#!/usr/bin/env python3
"""Transcribe a conversation recording with faster-whisper, emitting word timings.

    python3 transcribe_conversation.py AUDIO.wav OUT.json [model] [language]

Designed for analysing the learner's own recorded conversation (language-app
session, role-play, call). Emits word-level timestamps AND word probabilities
(the `p` field is a usable proxy for "the ASR was unsure here").

Run it as a BACKGROUND process — on CPU, `medium` takes minutes for a 10-minute
file and will blow past the execute_code timeout:

    terminal(background=True, notify_on_complete=True)

Usage notes:
  * Audio must be 16 kHz mono PCM WAV. Convert first:
        ffmpeg -y -v error -i in.m4a -ac 1 -ar 16000 -c:a pcm_s16le /tmp/audio.wav
  * model: base (fast, ~1 min per 10 min audio) | medium (accurate nouns, ~7x slower)
  * Do `base` first for structure, then `medium` for the wording you will quote.
"""
import json
import sys
import time

from faster_whisper import WhisperModel

WAV = sys.argv[1]
OUT = sys.argv[2]
SIZE = sys.argv[3] if len(sys.argv) > 3 else "base"
LANG = sys.argv[4] if len(sys.argv) > 4 else "en"

t0 = time.time()
model = WhisperModel(SIZE, device="cpu", compute_type="int8")
print(f"[{time.time()-t0:.1f}s] model '{SIZE}' loaded", flush=True)

segments, info = model.transcribe(
    WAV,
    language=LANG,
    beam_size=5,
    vad_filter=True,
    vad_parameters=dict(min_silence_duration_ms=400),
    word_timestamps=True,
    # Prevents Whisper from hallucinating continuations of earlier
    # hallucinated text; noticeably reduces runaway repetition.
    condition_on_previous_text=False,
)
print(f"[{time.time()-t0:.1f}s] lang={info.language} "
      f"dur={info.duration:.1f}s", flush=True)

out = []
for s in segments:
    out.append({
        "start": round(s.start, 2),
        "end": round(s.end, 2),
        "text": s.text.strip(),
        "words": [
            {"w": w.word, "s": round(w.start, 2), "e": round(w.end, 2),
             "p": round(w.probability, 3)}
            for w in (s.words or [])
        ],
    })
    print(f"[{s.start:7.2f}->{s.end:7.2f}] {s.text.strip()}", flush=True)

json.dump(
    {"info": {"language": info.language, "duration": info.duration,
              "model": SIZE},
     "segments": out},
    open(OUT, "w", encoding="utf-8"),
    ensure_ascii=False,
    indent=1,
)
print(f"[{time.time()-t0:.1f}s] DONE -> {OUT} ({len(out)} segments)", flush=True)
