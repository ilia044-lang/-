#!/usr/bin/env python3.13
"""Full-film audio for UFO 1952 v2 (s01-s14): narration with the real 1952 bites, music bed, effects, mastered to -14 LUFS.
Effects are real recordings from Soundza (assets/audio/sfx_real, license in SOUNDZA-LICENSE.txt) where one exists;
the radar ping stays synthesized (no recorded radar-scope ping found). No music and no effects under the 1952 voices.
fx events: s01-s04 from the plan in commit 0ab3ce2, s05-s09 from 7525210 (the plans the part 1-2 picture was built from),
s10-s14 from the current build/audio_plan_v2.json (gen_v2.py s10 s11 s12 s13 s14).
Usage: build_audio_full.py <out_dir>"""
import json, subprocess, sys
import numpy as np, soundfile as sf
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
SR = 48000
TL = json.load(open(ROOT / "build/timeline.json")); SC = {s["id"]: s for s in TL["scenes"]}; T = TL["total"]
REPO = ROOT.relative_to(subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=ROOT, capture_output=True, text=True).stdout.strip())
def plan(rev):
    return json.loads(subprocess.run(["git", "show", f"{rev}:{REPO}/build/audio_plan_v2.json"], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
p12, p2, p3 = plan("0ab3ce2"), plan("7525210"), json.load(open(ROOT / "build/audio_plan_v2.json"))
assert p3["only"][0] == "s10" and p2["only"][0] == "s05"
ev = [e for e in p12["fx"] if e["t"] < SC["s05"]["start"]]
ev += [dict(e, t=e["t"] + SC["s05"]["start"]) for e in p2["fx"]]
ev += [dict(e, t=e["t"] + SC["s10"]["start"]) for e in p3["fx"]]
# the real 1952 voices: s01 line 1 (B1), s10 lines 3, 6, 8, 9
BITES = [(SC["s01"]["start"] + SC["s01"]["L"][0], SC["s01"]["start"] + SC["s01"]["E"][0])]
BITES += [(SC["s10"]["start"] + SC["s10"]["L"][i - 1], SC["s10"]["start"] + SC["s10"]["E"][i - 1]) for i in (3, 6, 8, 9)]
def in_bite(t, pad=0.25):
    return any(a - pad <= t <= b + pad for a, b in BITES)

R = ROOT / "assets/audio/sfx_real"; S = ROOT / "assets/audio/sfx"
def load(p, t0=0.0, dur=None, fade=0.05):
    x, sr = sf.read(p, always_2d=True)
    x = x.mean(1)
    if sr != SR:
        import scipy.signal as ss
        x = ss.resample_poly(x, SR, sr)
    x = x[int(t0 * SR):] if dur is None else x[int(t0 * SR):int((t0 + dur) * SR)]
    n = len(x); f = min(int(fade * SR), n // 2)
    if f: x[:min(int(0.004 * SR), n)] *= np.linspace(0, 1, min(int(0.004 * SR), n)); x[-f:] *= np.linspace(1, 0, f)
    return x / (np.max(np.abs(x)) + 1e-9) * 0.9
def loudest(p, win=0.5):
    x, sr = sf.read(p, always_2d=True); x = x.mean(1); w = int(win * sr)
    e = np.convolve(x ** 2, np.ones(w), "valid"); return int(np.argmax(e)) / sr + win / 2
def onset(p, thr=0.2):
    x, sr = sf.read(p, always_2d=True); x = np.abs(x.mean(1)); return int(np.argmax(x > thr * x.max())) / sr
def ping(f=1180, d=0.18):
    n = int(1.6 * SR); t = np.arange(n) / SR; e = np.minimum(1, t / 0.003) * np.exp(-t / d)
    p = np.sin(2 * np.pi * f * t) * e
    if f == 1180: p[int(0.22 * SR):] += 0.25 * p[:n - int(0.22 * SR)]
    return p / np.max(np.abs(p)) * 0.9
jpk = loudest(R / "soundza-jet-flyby-chicago-air-show.wav"); ron = onset(R / "soundza-old-phone-ring.wav")
# kind: (samples, lead seconds, volume, source note)
K = {"ping": (ping(), 0.0, 0.30, "synth"), "ping_low": (ping(720, 0.25), 0.0, 0.28, "synth"),
     "page": (load(R / "soundza-paper-page-turn.wav"), 0.35, 0.30, "Soundza: Paper Page Turn"),
     "rustle": (load(R / "soundza-newspaper-page-turn.wav"), 0.1, 0.30, "Soundza: Newspaper Page Turn"),
     "jet": (load(R / "soundza-jet-flyby-chicago-air-show.wav", max(0, jpk - 2.2), 4.0, 0.6), 1.6, 0.26, "Soundza: Jet Flyby Chicago Air Show"),
     "tick": (load(R / "soundza-ticking-clock.wav", 0, 1.3, 0.2), 0.0, 0.45, "Soundza: Ticking Clock"),
     "shutter": (load(R / "soundza-camera-shutter-click.wav"), 0.0, 0.32, "Soundza: Camera Shutter Click"),
     "key": (load(R / "soundza-typewriter-typing.wav", 0, 1.4, 0.2), 0.0, 0.30, "Soundza: Typewriter Typing"),
     "static": (load(R / "soundza-radio-static-transition.wav", 0, 1.4, 0.3), 0.0, 0.18, "Soundza: Radio Static Transition"),
     "ring": (load(R / "soundza-old-phone-ring.wav", max(0, ron - 0.02), 2.4, 0.4), 0.0, 0.22, "Soundza: Old Phone Ring"),
     "hiss": (load(R / "soundza-warm-tape-hiss.wav", 5, 0.55, 0.3), 0.0, 0.45, "Soundza: Warm Tape Hiss (wet paper)"),
     "click": (load(R / "soundza-switch-click.wav"), 0.1, 0.35, "Soundza: Switch Click"),
     "crickets": (load(R / "soundza-night-field-cricket-ambience.wav", 3, 6, 1.5), 0.0, 0.35, "Soundza: Night Field Cricket Ambience"),
     "whoosh": (load(S / "short-whoosh-transition.wav"), 0.4, 0.14, "assets/audio/sfx"),
     "hit": (load(S / "deep-boom-hit.wav"), 0.02, 0.45, "assets/audio/sfx"),
     "sting": (load(S / "deep-bass-thump.wav"), 0.06, 0.45, "assets/audio/sfx")}
for k, a in (("crickets", 0.6), ("hiss", 0.2)):  # beds: soft attack
    x = K[k][0]; a = int(a * SR); x[:a] *= np.linspace(0, 1, a)
N = int(T * SR) + SR
bus = np.zeros(N); used, dropped, skipped = {}, [], {}
for e in sorted(ev, key=lambda e: e["t"]):
    if e["kind"] == "silence": continue
    if e["kind"] not in K: skipped[e["kind"]] = skipped.get(e["kind"], 0) + 1; continue
    x, lead, vol, _ = K[e["kind"]]
    t0 = e["t"] - lead
    if in_bite(e["t"]) or any(a < t0 + len(x) / SR and t0 < b for a, b in BITES):
        dropped.append((e["kind"], round(e["t"], 2))); continue
    i = max(0, int(t0 * SR)); n = min(len(x), N - i); bus[i:i + n] += vol * x[:n]
    used[e["kind"]] = used.get(e["kind"], 0) + 1
sf.write(OUT / "sfx.wav", np.stack([bus, bus], 1)[:int(T * SR)], SR, subtype="FLOAT")
# music: dark underscore, gated to silence under every 1952 voice, ducked at the "silence" markers
sil = [e["t"] for e in ev if e["kind"] == "silence"]
gate = "".join(f"*if(between(t,{a - 0.4:.2f},{b + 0.4:.2f}),0,1)" for a, b in BITES) + "".join(f"*if(between(t,{s - 0.05:.2f},{s + 0.55:.2f}),0.08,1)" for s in sil)
first = BITES[0][1] + 0.4
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-stream_loop", "-1", "-i", str(S / "dark-suspense-underscore-2.wav"),
                "-filter_complex", f"[0:a]atrim=0:{T:.2f},asetpts=N/SR/TB,loudnorm=I=-30:TP=-3:LRA=7,volume='1{gate}':eval=frame,afade=t=in:st={first:.2f}:d=1.5,afade=t=out:st={T - 3:.2f}:d=3[o]",
                "-map", "[o]", "-ar", "48000", "-ac", "2", str(OUT / "music.wav")], check=True)
subprocess.run(["python3", str(ROOT / "build/build_vo.py"), "en", str(OUT / "vo.wav")], check=True)
# mix and master: two-pass loudnorm to -14 LUFS integrated, true peak -1.5 dB
mix = ["-i", str(OUT / "vo.wav"), "-i", str(OUT / "music.wav"), "-i", str(OUT / "sfx.wav"), "-filter_complex"]
pre = "[0:a][1:a][2:a]amix=inputs=3:normalize=0:duration=first"
m = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(OUT / "vo.wav"), "-i", str(OUT / "music.wav"), "-i", str(OUT / "sfx.wav"), "-filter_complex",
                    pre + ",loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
ln = f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *mix, pre + "," + ln + ",aresample=48000[o]", "-map", "[o]", "-ac", "2", "-c:a", "pcm_s16le", str(OUT / "mix.wav")], check=True)
json.dump({"total": T, "bites": BITES, "used": used, "dropped_under_bites": dropped, "skipped_kinds": skipped,
           "sources": {k: v[3] for k, v in K.items()}}, open(OUT / "audio_report.json", "w"), indent=1)
print("used", used, "\nskipped", skipped, "\ndropped", dropped)
