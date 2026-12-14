#!/usr/bin/env python3
"""Thai speech -> text with word times, plus silences, for every clip given.

Usage: transcribe.py clip1.MOV clip2.MOV ... [--model large-v3] [--out transcripts.json]
Whisper makes Thai spelling mistakes: always correct the words against the script
and ask the person about any word you are not sure of.
"""
import argparse, json, re, subprocess, numpy as np
from faster_whisper import WhisperModel

ap = argparse.ArgumentParser()
ap.add_argument("files", nargs="+"); ap.add_argument("--model", default="large-v3")
ap.add_argument("--out", default="transcripts.json"); ap.add_argument("--lang", default="th")
a = ap.parse_args()
m = WhisperModel(a.model, device="cpu", compute_type="int8")
res = {}
for f in a.files:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-map", "0:a:0", "-ac", "1", "-ar", "16000",
                          "-f", "s16le", "-"], capture_output=True).stdout
    audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768
    segs, _ = m.transcribe(audio, language=a.lang, word_timestamps=True, beam_size=5)
    out = []
    for s in segs:
        out.append({"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip(),
                    "words": [[round(w.start, 2), round(w.end, 2), w.word] for w in s.words]})
    sd = subprocess.run(["ffmpeg", "-v", "info", "-i", f, "-map", "0:a:0", "-af", "silencedetect=noise=-35dB:d=0.25",
                         "-f", "null", "-"], capture_output=True, text=True).stderr
    sil = re.findall(r"silence_(start|end): ([0-9.]+)", sd)
    res[f] = {"segments": out, "silences": [[k, float(v)] for k, v in sil]}
    print(f"== {f}")
    for s in out:
        print(f"  {s['start']:6.2f}-{s['end']:6.2f} {s['text']}")
        print("     " + "".join(f"{w[2]}[{w[0]}]" for w in s["words"]))
    print("  silences:", " ".join(f"{'S' if k == 'start' else 'E'}{v}" for k, v in res[f]["silences"]))
json.dump(res, open(a.out, "w"), ensure_ascii=False, indent=1)
