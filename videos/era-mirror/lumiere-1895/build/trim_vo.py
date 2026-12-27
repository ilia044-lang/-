#!/usr/bin/env python3
"""Trim leading/trailing silence of each VO line (from vo_raw/ to vo/); lu_04 is also cut after "soaked"
and lu_10 after "history" (both takes had a stray syllable at the end, found by whisper word timestamps)."""
import wave, numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
CUT = {"lu_04": 4.05, "lu_10": 1.85}
for p in sorted((ROOT / "assets/audio/vo_raw").glob("lu_*.wav")):
    with wave.open(str(p)) as w: sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)
    if p.stem in CUT: a = a[:int(CUT[p.stem] * sr)]
    win = int(0.02 * sr); e = np.sqrt(np.convolve(a ** 2, np.ones(win) / win, mode="same"))
    on = np.where(e > 32767 * 10 ** (-42 / 20))[0]
    s0, s1 = max(0, on[0] - int(0.05 * sr)), min(len(a), on[-1] + int(0.12 * sr))
    b = a[s0:s1]; f = int(0.03 * sr); b[-f:] *= np.linspace(1, 0, f); b[:int(0.005*sr)] *= np.linspace(0, 1, int(0.005*sr))
    with wave.open(str(ROOT / "assets/audio/vo" / p.name), "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(b.astype(np.int16).tobytes())
    print(p.stem, round(len(a) / sr, 2), "->", round(len(b) / sr, 2))
