"""Remix the audio of the long video and the 3 Shorts with Ilia's chosen track
(Soundza "Upbeat Tech Startup Background 2", AI-generated, royalty-free). Video streams are copied, not re-rendered.
The old synthesized e-piano bed and the melodic bells are gone; non-tonal whooshes + foley stay.
Usage: python3 music_mix.py long | short <n> | all"""
import os, sys, json, subprocess
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
TRACK = os.path.join(HERE, "music", "soundza-upbeat-tech-startup-background-2.wav")
SR = 44100
BAR = 4 * 60 / 115.0

def read_mono(p):
    x, sr = sf.read(p); x = x.mean(1) if x.ndim > 1 else x
    if sr != SR: x = np.interp(np.arange(int(len(x) * SR / sr)) / SR, np.arange(len(x)) / sr, x)
    return x

def music_bed(length, head_bars=16):
    """intro once (bars 0..head_bars), then the main groove (bars 16..78) looped with a 2-bar crossfade.
    The track's own outro (from ~167 s) and silent tail are never used, so the loop has no dip."""
    m, sr = sf.read(TRACK); assert sr == SR
    b = lambda n: int(round(n * BAR * SR))
    L0, L1, xf = b(16), b(78), b(2)
    body = m[L0:L1 + xf].copy(); loop = L1 - L0
    fade = np.linspace(0, 1, xf)[:, None]
    out = np.zeros((length + len(body), 2))
    head = m[b(16 - head_bars):L0]; out[:len(head)] = head; pos = len(head); first = True
    while pos < length:
        seg = body.copy()
        if not first: seg[:xf] *= fade
        seg[-xf:] *= (1 - fade)
        out[pos:pos + len(seg)] += seg; pos += loop; first = False
    return out[:length]

def mix(end, voice, fx, cuts, out_wav, music_gain=0.22, duck_depth=0.5, fade_in=1.0, head_bars=16):
    import audio_lf as A
    N = int(end * SR)
    vo = np.zeros(N); fxb = np.zeros(N)
    for p, t0 in voice: A.put(vo, read_mono(p), t0)
    for t0, x, g in fx: A.put(fxb, x, t0, g)
    for c, strong in cuts: A.put(fxb, A.air(0.7), c - 0.4, 0.45 if strong else 0.3)
    vo *= 0.9 / (np.abs(vo).max() + 1e-9)
    vrms = np.sqrt(np.mean(vo[np.abs(vo) > 1e-4] ** 2)) + 1e-9
    mus = music_bed(N, head_bars); mrms = np.sqrt(np.mean(mus ** 2)) + 1e-9
    mus *= vrms * music_gain / mrms
    venv = np.convolve(np.abs(vo), np.ones(2205) / 2205, mode="same")
    duck = 1 - duck_depth * np.clip(venv / (venv.max() * 0.15 + 1e-9), 0, 1)
    duck = np.convolve(duck, np.ones(8820) / 8820, mode="same")
    mus *= duck[:, None]
    fi = int(fade_in * SR); mus[:fi] *= np.linspace(0, 1, fi)[:, None]
    fo = int(3.0 * SR); mus[-fo:] *= np.linspace(1, 0, fo)[:, None]
    out = (vo + fxb * 0.5)[:, None] * np.ones((1, 2)) + mus
    out = out / (np.abs(out).max() + 1e-9) * 0.95
    sf.write(out_wav, out.astype(np.float32), SR)

def mux(video, wav, out):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", "-shortest", out], check=True)

def do_long():
    sys.argv = ["x"]; import render_lf as R; import audio_lf as A
    from lines import CHAPTERS
    voice = [(L["wav"], R.STARTS[i]) for i, L in enumerate(R.TL["lines"])]
    fx = []
    for at, kind, gn in R.cues():
        if kind == "ticks":
            for k in range(9 if gn == 1 else 14): fx.append((at + 0.04 + k * 0.045, A.tick(), 1))
        else: fx.append((at, {"pop": A.pop, "thump": A.soft_thump}[kind](), gn))
    cuts = [(c, i in CHAPTERS) for i, c in enumerate(R.CUTS[:-1])]
    EXTRA = 15.0                     # end card = thumbnail (YouTube picks one auto-thumbnail from the last ~2.5%)
    cuts.append((R.END, True))
    wav = os.path.join(HERE, "mix_music.wav"); mix(R.END + EXTRA, voice, fx, cuts, wav)
    src = os.path.join(HERE, "ai_bubble_dec2026_v2_oldmusic.mp4")
    if not os.path.exists(src): os.rename(os.path.join(HERE, "ai_bubble_dec2026.mp4"), src)
    vid = os.path.join(HERE, "scenes", "with_endcard.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-i", os.path.join(HERE, "scenes", "endcard.mp4"),
                    "-filter_complex", "[0:v][1:v]concat=n=2:v=1:a=0[v]", "-map", "[v]", "-c:v", "libx264", "-preset", "medium",
                    "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30", vid], check=True)
    mux(vid, wav, os.path.join(HERE, "ai_bubble_dec2026.mp4"))

def do_short(n):
    sys.argv = ["x"]; import shorts_lf as S; import audio_lf as A
    T = S.TLS(n); voice = []; fx = []; cuts = []
    for j, sg in enumerate(T["segs"]):
        voice.append((sg["wav"], sg["t0"]))
        if j: cuts.append((sg["t0"] - S.GAP, S.SHORTS[n]["segs"][j]["k"] is None))
        for fr, cap in S.SHORTS[n]["segs"][j]["heads"]: fx.append((sg["t0"] + fr * sg["dur"] - 0.05, A.pop(), 0.4))
    wav = os.path.join(S.OUT, f"s{n}_mix_music.wav"); mix(T["end"], voice, fx, cuts, wav, fade_in=0.3, head_bars=0)
    mux(os.path.join(S.OUT, f"s{n}_video.mp4"), wav, os.path.join(HERE, f"ai_{S.SHORTS[n]['slug']}.mp4"))

if __name__ == "__main__":
    c = sys.argv[1]
    if c == "long": do_long()
    elif c == "short": do_short(int(sys.argv[2]))
    elif c == "all":
        do_long()
        for n in (1, 2, 3): do_short(n)
