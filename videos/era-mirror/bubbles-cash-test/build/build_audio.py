#!/usr/bin/env python3
"""Audio for "Bubbles Don't Pop When They're Expensive": narration placed on build/timeline.json, three music cues
(plus the music box under the Prince quote), effects from timeline fx, true digital silence at every [beat],
music ducked 12 dB under the voice, two-pass loudnorm to -16 LUFS integrated, true peak -1.5 dBTP.
All music and effects are Soundza (assets/audio/SOUNDZA-LICENSE.txt). Output: hf/assets/audio/mix.wav + build/audio_report.json"""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
from pathlib import Path
from scipy.signal import resample_poly
from scipy.ndimage import uniform_filter1d

ROOT = Path(__file__).resolve().parent.parent
SR = 48000
TL = json.load(open(ROOT / "build/timeline.json"))
SC = {s["id"]: s for s in TL["scenes"]}
T = TL["total"]
N = int(T * SR) + 1
SCRIPT = json.load(open(ROOT / "script/script.json", encoding="utf-8"))
A = ROOT / "assets/audio"
db = lambda x: 10 ** (x / 20)


def load(p, t0=0.0, dur=None, mono=False):
    x, sr = sf.read(p, always_2d=True, dtype="float64")
    if sr != SR:
        x = resample_poly(x, SR, sr, axis=0)
    if x.shape[1] == 1:
        x = np.repeat(x, 2, 1)
    x = x[int(t0 * SR):] if dur is None else x[int(t0 * SR):int((t0 + dur) * SR)]
    if mono:
        x = np.repeat(x.mean(1, keepdims=True), 2, 1)
    return x


def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)


def fade(x, a=0.01, b=0.05):
    x = x.copy(); n = len(x)
    ia, ib = min(int(a * SR), n // 2), min(int(b * SR), n // 2)
    if ia: x[:ia] *= np.linspace(0, 1, ia)[:, None]
    if ib: x[-ib:] *= np.linspace(1, 0, ib)[:, None]
    return x


def add(bus, x, t, g=1.0):
    i = int(round(t * SR))
    if i >= len(bus): return
    if i < 0: x, i = x[-i:], 0
    n = min(len(x), len(bus) - i)
    bus[i:i + n] += g * x[:n]


def abs_t(sid, k, which="L"):
    return SC[sid]["start"] + SC[sid][which][k - 1]


# ---------------------------------------------------------------- voice
vo = np.zeros((N, 2)); speech = []
for sc in SCRIPT["scenes"]:
    for i, _ in enumerate(sc["lines"], 1):
        p = A / f"vo/{sc['id']}_{i:02d}.wav"
        if not p.exists():
            if os.environ.get("ALLOW_MISSING"): continue
            sys.exit(f"missing narration {p.name}")
        x = load(p, mono=True)
        x = fade(x * db(-20 - rms_db(x)), 0.005, 0.03)
        t = abs_t(sc["id"], i)
        add(vo, x, t)
        speech.append((t, t + len(x) / SR))

# beats: true silence in the gap before every line that carries a [beat] pause
beats = []
for sc in SCRIPT["scenes"]:
    for i, line in enumerate(sc["lines"], 1):
        if line["pause"] > 0 and i > 1:
            beats.append((abs_t(sc["id"], i - 1, "E") + 0.06, abs_t(sc["id"], i) - 0.02))

# ---------------------------------------------------------------- music
fxl = TL["fx"]
first = lambda kind, sid=None: next(e["t"] for e in fxl if e["kind"] == kind and (sid is None or e["scene"] == sid))
P = A / "music/soundza-deep-blue-ambient-piano.flac"
H = A / "music/soundza-hopeful-documentary-score-2.flac"
D = A / "music/soundza-dark-hypnotic-electronic-pulse-1.flac"
M = A / "music/soundza-music-box-waltz-2.flac"
end_c = lambda sid: SC[sid]["start"] + SC[sid]["dur"]
c0_out = first("music_out", "c0"); c2_out = first("music_out", "c2")
mb_in, mb_stop = first("musicbox_in"), first("musicbox_stop")
cues = [  # (track, start, end, offset in file, fade in, fade out, level dB at idle)
    (P, first("music_a", "c0"), c0_out + 1.2, 0.0, 2.0, 1.2, -25),
    (P, SC["c1"]["start"] + 2.0, c2_out + 1.0, 45.0, 2.5, 1.0, -26),
    (H, first("music_b", "c2"), end_c("c3") + 0.4, 0.0, 2.0, 1.8, -27),
    (P, SC["c4"]["start"] + 2.0, abs_t("c4", 13) + 0.2, 120.0, 2.5, 1.2, -26),
    (P, SC["c5"]["start"] + 2.0, mb_in + 0.6, 30.0, 2.5, 1.5, -27),
    (M, mb_in, mb_stop, 0.0, 1.0, 0.0, -27),  # stops dead on the cut
    (P, abs_t("c5", 12), end_c("c5") + 0.3, 200.0, 2.0, 1.5, -27),
    (D, first("music_c", "c6"), end_c("c6") + 0.3, 0.0, 1.5, 1.8, -26),
    (H, first("music_d", "c7"), T, 20.0, 2.5, 3.5, -26),
]
music = np.zeros((N, 2)); cue_rep = []
for trk, t0, t1, off, fi, fo, lvl in cues:
    src = load(trk)
    need = int((t1 - t0) * SR) + 1
    seg = src[int(off * SR):]
    while len(seg) < need:  # loop (pulse track is loopable; others only if a cue outruns the file)
        seg = np.concatenate([seg, src])
    seg = seg[:need]
    seg = seg * db(lvl - rms_db(src[int(off * SR):int(off * SR) + 60 * SR]))
    seg = fade(seg, fi, fo) if fo else fade(seg, fi, 0.004)
    add(music, seg, t0)
    cue_rep.append({"track": trk.name, "start": round(t0, 2), "end": round(t1, 2), "offset": off, "level_db": lvl})

# duck 12 dB under the voice (smoothed over 0.25 s), lift a little in the end screen
t = np.arange(N) / SR
duck = np.ones(N)
for a, b in speech:
    duck[int((a - 0.12) * SR):int((b + 0.25) * SR)] = db(-12)
duck = uniform_filter1d(duck, int(0.25 * SR))
end_vo = speech[-1][1]
duck[t > end_vo + 0.8] = np.minimum(1.6, duck[t > end_vo + 0.8] * 1.6)
music *= duck[:, None]

# Chapter 1: "And it didn't matter." music drops out for the beat
dip = first("music_dip", "c1")
g = np.ones(N); a, b = int((dip - 0.15) * SR), int((abs_t("c1", 9) + 0.5) * SR)
g[a:b] = 0
music *= uniform_filter1d(g, int(0.12 * SR))[:, None]

# ---------------------------------------------------------------- effects
S = A / "sfx"
box = load(S / "soundza-deep-boom-hit.wav", mono=True)
K = {
    "type": (fade(load(S / "soundza-typewriter-typing.wav", 0.0, 1.5, mono=True), 0.005, 0.2), -27),
    "paper": (fade(load(S / "soundza-paper-page-turn.wav", mono=True), 0.005, 0.1), -26),
    "card": (fade(load(S / "soundza-newspaper-page-turn.wav", mono=True), 0.005, 0.1), -29),
    "tick": (fade(load(S / "soundza-daisy-wheel-printer.flac", 1.0, 0.22, mono=True), 0.003, 0.05), -31),
    "needle": (fade(load(S / "soundza-ticking-clock.wav", 0.0, 0.35, mono=True), 0.003, 0.08), -30),
    "click": (fade(load(S / "soundza-switch-click.wav", mono=True), 0.002, 0.05), -28),
    "boom": (fade(box, 0.002, 0.3), -21),
    "stamp": (fade(box[: int(1.2 * SR)], 0.002, 0.2), -25),
}
sfx = np.zeros((N, 2)); used, skipped = {}, {}
for e in sorted(fxl, key=lambda e: e["t"]):
    k = e["kind"]
    if k in K:
        x, lvl = K[k]
        add(sfx, x * db(lvl - rms_db(x[: int(0.5 * SR)])), e["t"] - (0.05 if k == "boom" else 0), e.get("gain", 1.0))
        used[k] = used.get(k, 0) + 1
    elif k == "hum":
        end = abs_t("c0", 6) + 0.3 if e["scene"] == "c0" else abs_t("c6", 3) + 0.2
        x = load(S / "soundza-server-room-ambience.flac", 5.0, end - e["t"])
        add(sfx, fade(x * db(-31 - rms_db(x)), 1.2, 1.0), e["t"], e.get("gain", 1.0))
        used[k] = used.get(k, 0) + 1
    elif not k.startswith("music") and k not in ("room",):
        skipped[k] = skipped.get(k, 0) + 1

# ---------------------------------------------------------------- beats: everything off
bed = music + sfx
for a, b in beats:
    bed[int(a * SR):int(b * SR)] = 0
    vo[int(a * SR):int(b * SR)] = 0
mixd = vo + bed
pre = ROOT / "build/_premix.wav"
sf.write(pre, mixd.astype(np.float32), SR, subtype="FLOAT")

# ---------------------------------------------------------------- master: two-pass loudnorm
LN = "loudnorm=I=-16:TP=-1.5:LRA=11"
m = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(pre), "-af", LN + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
ln = f"{LN}:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
out = ROOT / "hf/assets/audio/mix.wav"; out.parent.mkdir(parents=True, exist_ok=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(pre), "-af", ln + ",aresample=48000", "-ac", "2", "-c:a", "pcm_s16le", str(out)], check=True)
pre.unlink()
# verify loudness and the silences
m2 = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(out), "-af", LN + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
j2 = json.loads(m2[m2.rindex("{"):m2.rindex("}") + 1])
y, _ = sf.read(out)
sil = [{"from": round(a, 2), "to": round(b, 2), "max_abs": float(np.abs(y[int(a * SR) + 240:int(b * SR) - 240]).max())} for a, b in beats]
rep = {"total": T, "integrated_lufs": float(j2["input_i"]), "true_peak": float(j2["input_tp"]), "lra": float(j2["input_lra"]),
       "beats_silence": sil, "music_cues": cue_rep, "fx_used": used, "fx_skipped": skipped}
json.dump(rep, open(ROOT / "build/audio_report.json", "w"), indent=1)
print(json.dumps({k: rep[k] for k in ("integrated_lufs", "true_peak", "lra", "fx_used", "fx_skipped")}), "\nbeats", sil)
