#!/usr/bin/env python3.13
"""Music bed + effects for the v2 re-edit, from build/audio_plan_v2.json (written by gen_v2.py).
Brief section 8: one file per effect kind, used every time; no music under the real 1952 voices; short silences at the type cards.
Effects are synthesized here (no stock library reachable from this environment) or taken from assets/audio/sfx."""
import json, subprocess
import numpy as np, soundfile as sf
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
P = json.load(open(ROOT / "build/audio_plan_v2.json"))
T = P["total"]; SR = 48000
OUT = ROOT / "hf_v2/assets/audio"; FXD = ROOT / "assets/audio/sfx_v2"; FXD.mkdir(exist_ok=True)
rng = np.random.default_rng(3)
def env(n, a=0.005, d=0.4):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)
def save(name, x):
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.9
    sf.write(FXD / f"{name}.wav", np.stack([x, x], 1), SR)
def bp_noise(n, lo, hi):
    X = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR)
    X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, n)
# radar ping: sine with a faint second reflection
n = int(1.6 * SR); t = np.arange(n) / SR
p = np.sin(2 * np.pi * 1180 * t) * env(n, 0.003, 0.18); p[int(0.22 * SR):] += 0.25 * p[:n - int(0.22 * SR)]
save("ping", p)
save("ping_low", np.sin(2 * np.pi * 720 * t) * env(n, 0.004, 0.25))
# paper rustle / page turn: band noise with a soft envelope
n = int(0.7 * SR); save("rustle", bp_noise(n, 1500, 7000) * np.hanning(n) ** 0.6)
save("page", bp_noise(n, 800, 5000) * np.hanning(n) ** 1.5)
# jet pass: low band noise swelling and fading, 2.6 s
n = int(2.6 * SR); j = bp_noise(n, 80, 1800) * np.sin(np.linspace(0, np.pi, n)) ** 2
save("jet", j)
# clock tick, camera shutter, hit
n = int(0.08 * SR); save("tick", bp_noise(n, 2000, 9000) * env(n, 0.0005, 0.01))
n = int(0.12 * SR); save("shutter", bp_noise(n, 1500, 8000) * env(n, 0.0005, 0.02))
# radio static: crackle bursts in band noise, 1.4 s
n = int(1.4 * SR); st = bp_noise(n, 600, 4500) * 0.5 * np.hanning(n) ** 0.3
cr = np.zeros(n); idx = rng.integers(0, n - 200, 60); cr[idx] = rng.uniform(-1, 1, 60); st += np.convolve(cr, np.hanning(120), "same")
save("static", st)
# telephone ring: 440+480 Hz, 1 s on
n = int(1.1 * SR); t = np.arange(n) / SR; rg = (np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 480 * t)) * (np.sin(2 * np.pi * 20 * t) > 0) * np.minimum(1, (n - np.arange(n)) / (0.05 * SR))
save("ring", rg)
"""Each effect kind is exactly one file in assets/audio/sfx_v2 (or sfx/): replace that file to swap the sound everywhere."""
FILES = {"ping": ("ping.wav", 0.0, 0.32), "ping_low": ("ping_low.wav", 0.0, 0.3), "rustle": ("rustle.wav", 0.0, 0.22), "page": ("page.wav", 0.0, 0.22),
         "jet": ("jet.wav", 0.3, 0.30), "tick": ("tick.wav", 0.0, 0.35), "shutter": ("shutter.wav", 0.0, 0.3),
         "key": ("../sfx/mechanical-key-press.wav", 0.09, 0.40), "whoosh": ("../sfx/short-whoosh-transition.wav", 0.4, 0.14),
         "hit": ("../sfx/deep-boom-hit.wav", 0.02, 0.45), "sting": ("../sfx/deep-bass-thump.wav", 0.06, 0.45), "static": ("static.wav", 0.0, 0.22), "ring": ("ring.wav", 0.0, 0.25)}
ev = sorted([e for e in P["fx"] if e["kind"] in FILES], key=lambda e: e["t"])
ins, filt, labels = [], [], []
for i, e in enumerate(ev):
    f, lead, vol = FILES[e["kind"]]
    ins += ["-i", str(FXD / f)]
    d = max(0, int((e["t"] - lead + 0.033) * 1000))
    filt.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,volume={vol},adelay={d}|{d}[s{i}]"); labels.append(f"[s{i}]")
filt.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0,apad=whole_dur={T:.2f},atrim=0:{T:.2f},alimiter=limit=0.7[o]")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", ";".join(filt), "-map", "[o]", "-ar", "48000", "-ac", "2", str(OUT / "sfx.wav")], check=True)
# music: dark underscore, silent under the 1952 bite (0 to bite end) and for 0.5 s at each "silence" marker; swell into the title
bite_end = 5.6 if (not P.get("only") or "s01" in P["only"]) else 0.0  # the 1952 bite opens s01 only
sil = [e["t"] for e in P["fx"] if e["kind"] == "silence"]
gate = f"if(lt(t,{bite_end}),0,1)" + "".join(f"*if(between(t,{s - 0.05:.2f},{s + 0.55:.2f}),0.08,1)" for s in sil)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-stream_loop", "-1", "-i", str(ROOT / "assets/audio/sfx/dark-suspense-underscore-2.wav"),
                "-filter_complex", f"[0:a]atrim=0:{T:.2f},loudnorm=I=-30:TP=-3:LRA=7,volume='{gate}':eval=frame,afade=t=in:st={bite_end}:d=1.5,afade=t=out:st={T - 3:.2f}:d=3[o]",
                "-map", "[o]", "-ar", "48000", "-ac", "2", str(OUT / "music.wav")], check=True)
print("sfx events:", len(ev), "| silences:", sil)
