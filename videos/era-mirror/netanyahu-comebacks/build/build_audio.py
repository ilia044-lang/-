#!/usr/bin/env python3.13
"""Narration, score and effects for the film (brief section 5), from build/timeline.json + build/audio_plan.json.
- vo_en.wav: each line at its own start time, -16 LUFS. Also out/subtitles_en.srt.
- music.wav: original synthesized score. A low steady pulse over a dark drone; it changes key at each exit and
  drops out for about a second after each exit (the pauses in gen.PAUSE). No triumphant cue on any comeback.
- sfx.wav: one low thud on each exit result. No whooshes, glitches or risers."""
import json, subprocess, tempfile, os, re
from pathlib import Path
import numpy as np, soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "hf/assets/audio"; OUT.mkdir(parents=True, exist_ok=True)
T = json.load(open(ROOT / "build/timeline.json"))
P = json.load(open(ROOT / "build/audio_plan.json"))
S = {s["id"]: s for s in T["scenes"]}
SCRIPT = {x["id"]: x for x in json.load(open(ROOT / "script/script.json", encoding="utf-8"))["scenes"]}
TOTAL = T["total"]; SR = 48000
N = int(TOTAL * SR) + SR

def at(sid, i, which="L"):
    return S[sid]["start"] + S[sid][which][i - 1]

# ------------------------------------------------------------------ narration
vo = np.zeros(N, np.float32); subs = []
for sid, s in S.items():
    for i in range(1, len(s["L"]) + 1):
        a, sr = sf.read(ROOT / f"assets/audio/vo_en/{sid}_{i:02d}.wav", dtype="float32")
        if a.ndim > 1: a = a.mean(1)
        a = np.interp(np.arange(int(len(a) * SR / sr)) * sr / SR, np.arange(len(a)), a).astype(np.float32)
        i0 = int(at(sid, i) * SR); vo[i0:i0 + len(a)] += a[:N - i0]
        subs.append((at(sid, i), at(sid, i) + len(a) / SR, SCRIPT[sid]["lines"][i - 1]))
raw = tempfile.mktemp(suffix=".wav"); sf.write(raw, vo, SR)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", "highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=9", "-ar", "48000", "-ac", "2", str(OUT / "vo_en.wav")], check=True)
os.remove(raw)

def ts(x):
    ms = int(round(x * 1000)); return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
srt = ROOT / "out/subtitles_en.srt"; srt.parent.mkdir(exist_ok=True)
with open(srt, "w", encoding="utf-8") as fh:
    n = 0
    for a, b, text in subs:
        parts = [p for p in re.split(r"(?<=[.!?:,;])\s+", text) if p]
        cues, cur = [], ""
        for p in parts:
            if cur and len(cur) + len(p) + 1 > 84: cues.append(cur); cur = p
            else: cur = (cur + " " + p).strip()
        if cur: cues.append(cur)
        tot = sum(len(c) for c in cues); t0 = a
        for c in cues:
            t1 = t0 + (b - a) * len(c) / tot; n += 1
            fh.write(f"{n}\n{ts(t0)} --> {ts(t1 - 0.04)}\n{c}\n\n"); t0 = t1

# ------------------------------------------------------------------ score
EXIT = [at("n05", 3) + 0.3, at("n09", 1) + 0.3, at("n10", 5) + 0.3]           # the three results on screen
SILENT = [(S["n05"]["E"][7] + S["n05"]["start"], at("n05", 9)), (S["n09"]["E"][3] + S["n09"]["start"], at("n09", 5)),
          (S["n10"]["E"][4] + S["n10"]["start"], at("n10", 6))]                   # the pause after each exit
ROOTS = [38, 36, 34, 33]          # D, then C, B flat, A: one step down at each exit, never up
n2f = lambda m: 440.0 * 2 ** ((m - 69) / 12)
t = np.arange(N) / SR
key = np.searchsorted(np.array(EXIT), t)       # 0..3
f_root = np.array([n2f(r) for r in ROOTS])[key]
# smooth the key change over 0.25 s so it glides, not clicks
k = int(0.25 * SR); f_root = np.convolve(f_root, np.ones(k) / k, mode="same")
ph = 2 * np.pi * np.cumsum(f_root) / SR
drone = 0.5 * np.sin(ph) + 0.22 * np.sin(1.5 * ph) + 0.16 * np.sin(2 * ph + 0.3) + 0.08 * np.sin(3 * ph + 1.1) + 0.05 * np.sin(4 * ph)
drone *= 0.75 + 0.25 * np.sin(2 * np.pi * 0.05 * t)
BPM = 66; beat = 60 / BPM
pulse = np.zeros(N, np.float32)
tb = np.arange(0, TOTAL, beat)
for b in tb:                                      # a soft, low heartbeat: root an octave down, fast decay
    i0 = int(b * SR); L = int(0.55 * SR); tt = np.arange(L) / SR
    f = f_root[min(i0, N - 1)]
    env = np.exp(-tt * 7.5) * (1 - np.exp(-tt * 300))
    ph2 = 2 * np.pi * f * tt * (1 + 0.6 * np.exp(-tt * 30)); seg = ((np.sin(ph2) + 0.3 * np.sin(2 * ph2)) * env).astype(np.float32)
    pulse[i0:i0 + L] += seg[:N - i0] * 0.9
mus = 0.55 * drone + pulse
# envelope: fade in, out over the end screen, and drop out for each post-exit silence
env = np.clip(t / 3.0, 0, 1) * np.clip((TOTAL - t) / 6.0, 0, 1)
for a, b in SILENT:
    a1 = a + 0.05; env *= 1 - np.clip((t - (a1 - 0.25)) / 0.25, 0, 1) * np.clip((b + 0.6 - t) / 0.6, 0, 1)
mus = mus * env
def lp(x, fc):                                    # one-pole low-pass, keeps it dark
    from scipy.signal import lfilter
    a = 1 - np.exp(-2 * np.pi * fc / SR); return lfilter([a], [1, a - 1], x)
mus = lp(lp(mus, 900), 900)
st = np.stack([mus, np.roll(mus, int(0.012 * SR))], 1).astype(np.float32)
raw = tempfile.mktemp(suffix=".wav"); sf.write(raw, st / (np.abs(st).max() + 1e-9) * 0.7, SR)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", "loudnorm=I=-30:TP=-6:LRA=6", "-ar", "48000", "-ac", "2", str(OUT / "music.wav")], check=True)
os.remove(raw)

# ------------------------------------------------------------------ effects
fx = np.zeros(N, np.float32)
for e in P["fx"]:
    if e["kind"] != "thud": continue
    i0 = int((e["t"] + 0.033) * SR); L = int(1.2 * SR); tt = np.arange(L) / SR
    f = 52 * (1 + 0.5 * np.exp(-tt * 12))
    seg = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 3.2) * (1 - np.exp(-tt * 400))
    fx[i0:i0 + L] += (seg * 0.35).astype(np.float32)[:N - i0]
sf.write(OUT / "sfx.wav", np.stack([fx, fx], 1), SR)
print("vo, music, sfx written. exits at", [round(x, 2) for x in EXIT], "silences", [(round(a, 2), round(b, 2)) for a, b in SILENT])
