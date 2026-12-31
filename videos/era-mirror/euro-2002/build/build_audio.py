#!/usr/bin/env python3
"""Sound for the euro 2002 Short (v2, stereo): VO lines placed on the timing from gen_euro.py; a human-composed piano bed
("At the End of Hope", Soundza, royalty-free) ducked under the voice; recorded library sound effects (Soundza:
whooshes, boom, mechanical clock, distant firework, crowd, coins, rubber stamp) on the cuts listed in build/events.json.
No synthesized sounds (Ilia, 31.12: the code-made pad and hits "give away that Claude made it"). Original footage sound
is not used. Output: build/mix.wav (48 kHz stereo, -14 LUFS)."""
import json, subprocess, re
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent
SR = 48000
LIB = ROOT / "assets/audio/sfx/lib"
tim = json.load(open(ROOT / "build/timing.json"))
T, TOTAL = tim["T"], tim["TOTAL"]
N = int(TOTAL * SR) + SR // 10
B = ROOT / "build"

def read(p, ss=0.0, t=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(ss)] + (["-t", str(t)] if t else []) + ["-i", str(p), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def write(p, x):
    a = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-", str(p)], input=a.tobytes(), check=True)
def lufs(p):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(p), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
def gain_to(x, p, target):
    write(p, x); x = x * 10 ** ((target - lufs(p)) / 20); return x
def ramp(n, a, b): return np.linspace(a, b, n, dtype=np.float32)[:, None]

# voice (mono lines, centred)
vo = np.zeros((N, 2), np.float32)
for i, (a, b) in enumerate(T, 1):
    s = read(ROOT / f"assets/audio/vo/eu_{i:02d}.wav"); k = int(a * SR); n = min(len(s), N - k); vo[k:k + n] += s[:n]
vo = gain_to(vo, B / "st_vo.wav", -16.0)

# music bed: human piano piece from 3 s in, fade in/out, ducked ~5 dB while the narrator talks
mus = read(LIB / "music_end_of_hope.wav", ss=3.0, t=TOTAL + 0.2)[:N]
mus = np.pad(mus, ((0, N - len(mus)), (0, 0)))
fi, fo = int(1.0 * SR), int(1.4 * SR)
mus[:fi] *= ramp(fi, 0, 1); mus[-fo:] *= ramp(fo, 1, 0)
env = np.abs(vo).max(1); w = int(0.25 * SR)
act = np.convolve((env > 0.02).astype(np.float32), np.ones(w) / w, mode="same")   # voice activity, 250 ms smoothing
duck = 10 ** (-5.0 * np.clip(act * 1.6, 0, 1) / 20)
mus *= duck[:, None]
mus = gain_to(mus, B / "st_mus.wav", -27.0)

# library sound effects on the cuts
fx = np.zeros((N, 2), np.float32)
ev = json.load(open(B / "events.json"))
cache = {}
for c in ev["cues"]:
    name, at, g = c[0], c[1], c[2]
    if name not in cache: cache[name] = read(LIB / f"{name}.wav")
    s = cache[name].copy()
    if len(c) > 3:   # trimmed cue (clock): cut to length with a 0.25 s fade
        s = s[:int(c[3] * SR)]; f = min(len(s), int(0.25 * SR)); s[-f:] *= ramp(f, 1, 0)
    k = int(max(0.0, at) * SR); n = min(len(s), N - k)
    fx[k:k + n] += s[:n] * 10 ** (g / 20)

mix = vo + mus + fx
write(B / "st_mix_raw.wav", mix)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(B / "st_mix_raw.wav"), "-af",
                "loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000", "-ar", "48000", "-ac", "2", str(B / "mix.wav")], check=True)
print("mix ok", round(lufs(B / "mix.wav"), 2), "LUFS")
for p in B.glob("st_*.wav"): p.unlink()
