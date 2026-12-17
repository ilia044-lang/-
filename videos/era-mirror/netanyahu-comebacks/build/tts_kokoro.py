#!/usr/bin/env python3.13
"""Kokoro (onnx) narration: one WAV per script line -> assets/audio/vo_en/sXX_NN.wav (24 kHz mono PCM16).
Usage: tts_kokoro.py [scene ids...]   (env VOICE, SPEED). Lines already rendered with the same text are skipped."""
import json, os, sys, hashlib, numpy as np, soundfile as sf
from pathlib import Path
from kokoro_onnx import Kokoro
ROOT = Path(__file__).resolve().parent.parent
VOICE, SPEED = os.environ.get("VOICE", "am_michael"), float(os.environ.get("SPEED", "0.95"))
SAY = {"Ra'am": "Ra-am", "Eisenkot": "Eisen-kot", "1999": "nineteen ninety-nine", "1996": "nineteen ninety-six", "2001": "two thousand one", "2002": "two thousand two", "2003": "two thousand three", "2005": "two thousand five", "2006": "two thousand six", "2009": "two thousand nine", "2013": "twenty thirteen", "2015": "twenty fifteen", "2019": "twenty nineteen", "2020": "twenty twenty", "2021": "twenty twenty-one", "2022": "twenty twenty-two", "2026": "twenty twenty-six", "120": "one hundred and twenty"}
out = ROOT / "assets/audio/vo_en"; out.mkdir(parents=True, exist_ok=True)
man_p = out / "manifest.json"; man = json.load(open(man_p)) if man_p.exists() else {}
k = Kokoro("/home/user/models/kokoro-v1.0.onnx", "/home/user/models/voices-v1.0.bin")
for sc in json.load(open(ROOT / os.environ.get("SCRIPT", "script/script.json")))["scenes"]:
    if sys.argv[1:] and sc["id"] not in sys.argv[1:]: continue
    for i, line in enumerate(sc["lines"], 1):
        spoken = line
        for a, b in SAY.items(): spoken = spoken.replace(a, b)
        key = hashlib.md5(f"{VOICE}|{SPEED}|{spoken}".encode()).hexdigest()
        f = out / f"{sc['id']}_{i:02d}.wav"
        if f.exists() and man.get(f.name) == key: continue
        a, sr = k.create(spoken, voice=VOICE, speed=SPEED, lang="en-us")
        idx = np.where(np.abs(a) > 0.01)[0]; a = a[max(0, idx[0] - 600): idx[-1] + 2400]
        sf.write(str(f), a, 24000, subtype="PCM_16"); man[f.name] = key
        print(f.name, round(len(a) / 24000, 2), flush=True)
json.dump(man, open(man_p, "w"), indent=0)
print("DONE")
