#!/usr/bin/env python3.13
"""Warm, soft music bed for Shorts (original, synthesized): slow major-key chord pad, no drums, no noise.
Writes assets/audio/sfx/warm-reflective-pad.wav (48 kHz stereo, 64 s)."""
import numpy as np, soundfile as sf
from pathlib import Path
SR = 48000; OUT = Path(__file__).resolve().parent.parent / "assets/audio/sfx"
n2f = lambda m: 440.0 * 2 ** ((m - 69) / 12)
# D - Bm - G - A, 8 s each, voiced in the mid register
chords = [[50, 57, 62, 66, 69], [47, 54, 59, 62, 66], [43, 50, 55, 59, 62], [45, 52, 57, 61, 64]]
seg, total = 8.0, 64.0
T = np.arange(int(total * SR)) / SR
L = np.zeros_like(T); R = np.zeros_like(T)
for ci in range(int(total / seg) + 1):
    t0 = ci * seg - 2.0                       # 2 s overlap for smooth crossfades
    m = (T >= t0) & (T < t0 + seg + 4.0)
    tt = T[m] - t0; d = seg + 4.0
    env = np.sin(np.pi * np.clip(tt / d, 0, 1)) ** 2   # raised-cosine swell
    for k, note in enumerate(chords[ci % 4]):
        f = n2f(note)
        for det, pan in ((-0.12, 0.7), (0.12, 0.3)):   # two slightly detuned voices
            ph = 2 * np.pi * (f + det) * tt + k
            v = np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.05 * np.sin(3 * ph)
            v *= env * (0.85 + 0.15 * np.sin(2 * np.pi * (0.1 + 0.03 * k) * tt))
            w = 1.0 / (1 + 0.35 * k)                    # top notes softer
            L[m] += v * w * pan; R[m] += v * w * (1 - pan)
# gentle high-cut so nothing is bright or hissy
def lp(x, fc):
    a = 1 - np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); s = 0.0
    for i, v in enumerate(x): s += a * (v - s); y[i] = s
    return y
L, R = lp(L, 2200), lp(R, 2200)
fade = np.minimum(1, np.minimum(T / 1.5, (total - T) / 2.0))
st = np.stack([L * fade, R * fade], 1); st = st / np.max(np.abs(st)) * 0.8
sf.write(str(OUT / "warm-reflective-pad.wav"), st.astype(np.float32), SR)
print("warm pad written")
