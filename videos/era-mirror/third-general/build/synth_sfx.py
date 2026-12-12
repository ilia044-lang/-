#!/usr/bin/env python3.13
"""Original synthesized music beds and sound effects (no third-party audio). Writes assets/audio/sfx/*.wav, 48 kHz stereo."""
import numpy as np, soundfile as sf
from pathlib import Path
SR = 48000; OUT = Path(__file__).resolve().parent.parent / "assets/audio/sfx"; OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(7)
def save(name, a):
    a = a / (np.max(np.abs(a)) + 1e-9) * 0.9
    if a.ndim == 1: a = np.stack([a, a], 1)
    sf.write(str(OUT / name), a.astype(np.float32), SR)
def lp(x, a):  # one-pole low pass, a in (0,1)
    y = np.empty_like(x); s = 0.0
    for i, v in enumerate(x): s += a * (v - s); y[i] = s
    return y
t = lambda d: np.arange(int(d * SR)) / SR
# pad A: slow minor drone (past)
d = 60; T = t(d)
f = [55.0, 65.41, 82.41, 110.0]
padA = sum(np.sin(2 * np.pi * fr * T + np.sin(2 * np.pi * 0.07 * T + k)) * (0.5 + 0.5 * np.sin(2 * np.pi * (0.03 + k * 0.01) * T)) for k, fr in enumerate(f))
padA += 0.25 * lp(rng.standard_normal(len(T)), 0.01)
L = padA * (1 + 0.1 * np.sin(2 * np.pi * 0.05 * T)); R = np.roll(padA, 900)
save("dark-suspense-underscore-2.wav", np.stack([L, R], 1))
# pad B: pulse (now)
pulse = np.zeros(len(T)); beat = int(SR * 60 / 76)
kick = np.sin(2 * np.pi * 48 * t(0.35)) * np.exp(-t(0.35) * 9)
for i in range(0, len(T) - len(kick), beat): pulse[i:i + len(kick)] += kick
dr = sum(np.sin(2 * np.pi * fr * T) * 0.4 for fr in (58.27, 87.31, 116.54)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.04 * T))
save("dark-suspense-underscore-3.wav", np.stack([pulse * 0.9 + dr, np.roll(pulse * 0.9 + dr, 600)], 1))
# transitions: a soft, low "air" swell instead of a hissy whoosh (Ilia found the whoosh annoying)
for name, dur in (("cinematic-whoosh.wav", 1.0), ("short-whoosh-transition.wav", 0.8)):
    n = int(dur * SR); x = lp(lp(rng.standard_normal(n), 0.02), 0.05)
    env = np.sin(np.pi * np.linspace(0, 1, n)) ** 3
    tone = np.sin(2 * np.pi * 82 * np.arange(n) / SR) * 0.35
    save(name, (x * 4 + tone) * env)
# boom: falling sine + noise
B = t(2.2); save("deep-boom-hit.wav", np.sin(2 * np.pi * (70 * np.exp(-B * 1.4) + 30) * B) * np.exp(-B * 2.2) + 0.2 * lp(rng.standard_normal(len(B)), 0.05) * np.exp(-B * 6))
H = t(0.6); save("deep-bass-thump.wav", np.sin(2 * np.pi * 52 * H) * np.exp(-H * 8))
K = t(0.08); save("mechanical-key-press.wav", rng.standard_normal(len(K)) * np.exp(-K * 80))
print("sfx written")
