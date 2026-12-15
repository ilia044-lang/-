#!/usr/bin/env python3.13
"""Original synthesized sound for the Boston 1773 Short (no third-party audio): harbor water, crate hits, splash, low cello-like drone."""
import numpy as np, soundfile as sf
from pathlib import Path
SR = 48000; OUT = Path(__file__).resolve().parent.parent / "assets/audio/sfx"; OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(1773)
def lp(x, fc):
    a = 1 - np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); s = 0.0
    for i, v in enumerate(x): s += a * (v - s); y[i] = s
    return y
def save(n, a, peak=0.8):
    a = a / (np.max(np.abs(a)) + 1e-9) * peak
    if a.ndim == 1: a = np.stack([a, a], 1)
    sf.write(str(OUT / n), a.astype(np.float32), SR)
t = lambda d: np.arange(int(d * SR)) / SR
# harbor water: slow-swelling filtered noise with small laps
T = t(60); n = rng.standard_normal(len(T))
w = lp(lp(n, 900), 1400) * (0.55 + 0.45 * np.sin(2 * np.pi * 0.11 * T) ** 2)
laps = np.zeros(len(T))
for k in rng.uniform(0, 59, 70):
    i = int(k * SR); L = int(0.25 * SR); laps[i:i + L] += lp(rng.standard_normal(L), 2500)[:len(laps[i:i + L])] * np.hanning(L)[:len(laps[i:i + L])] * 0.6
save("water.wav", np.stack([w + laps, np.roll(w, 5000) + np.roll(laps, 3000)], 1))
# wooden crate hit: knock + crack
K = t(0.6); knock = np.sin(2 * np.pi * 110 * K) * np.exp(-K * 18) + 0.5 * np.sin(2 * np.pi * 240 * K) * np.exp(-K * 30)
crack = lp(rng.standard_normal(len(K)), 3500) * np.exp(-K * 25)
save("crate.wav", knock + 0.8 * crack)
# splash: noise burst with falling brightness
P = t(1.4); env = np.exp(-P * 4) * (1 - np.exp(-P * 60))
sp = lp(rng.standard_normal(len(P)), 1800) * env + 0.4 * lp(rng.standard_normal(len(P)), 600) * np.exp(-P * 2)
save("splash.wav", sp)
# cello-like drone (D2 + A2 + D3), slow bow swells, gentle vibrato, high-cut
D = t(40); out = np.zeros(len(D))
for f, g in ((73.42, 1.0), (110.0, 0.55), (146.83, 0.35)):
    ph = 2 * np.pi * f * D + 0.004 * f * np.sin(2 * np.pi * 5.2 * D) / 5.2
    out += g * (np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph) + 0.12 * np.sin(4 * ph))
out *= 0.75 + 0.25 * np.sin(2 * np.pi * 0.09 * D)
save("cello.wav", lp(out, 1600) * np.minimum(1, D / 2.0))
# one low cello note (2.5 s)
N = t(2.5); ph = 2 * np.pi * 55 * N
note = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)) * np.minimum(1, N / 0.4) * np.exp(-np.maximum(0, N - 1.2) * 1.5)
save("cello_note.wav", lp(note, 1400))
print("ok")
