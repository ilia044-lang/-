#!/usr/bin/env python3
"""Sound for the euro 2002 Short: VO lines placed on the timing from gen_euro.py, the channel's Shorts pad
(warm-reflective-pad.wav, own synth) 11 LU under the voice, and code-synthesized low hits and air swells
(no projector or noise bed: Ilia found it annoying, lesson 20). The original footage sound is not used. Everything here is generated, so no licence is needed. Output: build/mix.wav (48 kHz, -14 LUFS)."""
import json, subprocess, wave, re, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(__file__).resolve().parent.parent
SR = 48000
tim = json.load(open(ROOT / "build/timing.json"))
T, TOTAL = tim["T"], tim["TOTAL"]
N = int(TOTAL * SR) + SR // 10
B = ROOT / "build"

def read(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()
def write(p, x):
    x = np.clip(x, -1, 1); a = (x * 32767).astype(np.int16)
    with wave.open(str(p), "w") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(a.tobytes())
def lufs(p):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(p), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
def gain_to(x, p, target):
    write(p, x); g = 10 ** ((target - lufs(p)) / 20); x = x * g; write(p, x); return x

# voice
vo = np.zeros(N, np.float32)
for i, (a, b) in enumerate(T, 1):
    s = read(ROOT / f"assets/audio/vo/eu_{i:02d}.wav"); k = int(a * SR); vo[k:k + len(s)] += s[:N - k]
vo = gain_to(vo, B / "st_vo.wav", -16.0)

# pad bed, looped with crossfade
pad = read(ROOT / "assets/audio/sfx/warm-reflective-pad.wav")
bed = np.zeros(N, np.float32); k = 0; xf = SR
while k < N:
    seg = pad[:min(len(pad), N - k)].copy()
    if k > 0: seg[:xf] *= np.linspace(0, 1, xf)
    if k + len(seg) < N: seg[-xf:] *= np.linspace(1, 0, xf)
    bed[k:k + len(seg)] += seg; k += len(pad) - xf
fade = np.ones(N, np.float32); fade[:int(0.4 * SR)] = np.linspace(0, 1, int(0.4 * SR)); fade[-int(0.6 * SR):] = np.linspace(1, 0, int(0.6 * SR))
bed = gain_to(bed * fade, B / "st_pad.wav", -27.0)

rng = np.random.default_rng(5)

# hits and one swell
def hit(at, f0=55, dur=0.9, amp=1.0):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = f0 * (1 + 0.8 * np.exp(-tt * 18))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 5.5) * amp
    s += rng.normal(0, 1, n) * np.exp(-tt * 60) * 0.25 * amp
    k = int(at * SR); fx[k:k + n] += s[:max(0, N - k)].astype(np.float32)
def swell(at, dur=0.8, amp=0.5):
    n = int(dur * SR); noise = rng.normal(0, 1, n).astype(np.float32)
    noise = np.convolve(noise, np.ones(30) / 30, mode="same")
    e = np.sin(np.linspace(0, np.pi, n)) ** 2
    k = int((at - dur * 0.7) * SR); fx[max(0, k):k + n] += (noise * e * amp)[:max(0, N - max(0, k))][: len(fx[max(0, k):k + n])]
fx = np.zeros(N, np.float32)
ev = json.load(open(B / "events.json"))
for k, h in enumerate(ev["hits"]):
    hit(h, 48 if k == 0 else 58, 1.2 if k == 0 else 0.8, 1.0 if k == 0 else 0.8)
for sw in ev["swells"]:
    swell(sw, 0.8, 0.5)
fx = gain_to(fx, B / "st_fx.wav", -24.0)

mix = vo + bed + fx * 0.9
write(B / "st_mix_raw.wav", mix)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(B / "st_mix_raw.wav"), "-af",
                "loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000", "-ar", "48000", str(B / "mix.wav")], check=True)
print("mix ok", round(lufs(B / "mix.wav"), 2), "LUFS")
for p in B.glob("st_*.wav"): p.unlink()
