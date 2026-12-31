"""Market Week mix: Kokoro voice + Soundza "Upbeat Tech Startup Background 2" (bars 16-78 looped, ducked),
non-tonal air whooshes at cuts, soft pops on captions. No synthesized e-piano or bells. Writes mix.wav."""
import os, sys
import numpy as np, soundfile as sf
from scipy.signal import lfilter
sys.argv = ["x"]
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render_yr as R
from lines import CHAPTERS
TRACK = os.path.join("/tmp/claude-0/s/007244205771/scratchpad", "ai", "music", "soundza-upbeat-tech-startup-background-2.wav")
SR = 44100; BAR = 4 * 60 / 115.0; EXTRA = 20.0
rng = np.random.default_rng(7)
def tt(d): return np.arange(int(d * SR)) / SR
def lp(x, a): return lfilter([a], [1, a - 1], x)
def put(buf, x, at, g=1.0):
    i = int(at * SR)
    if i < 0: x = x[-i:]; i = 0
    j = min(len(buf), i + len(x))
    if j > i: buf[i:j] += x[:j - i] * g
def air(d=0.7):
    x = lp(lp(rng.standard_normal(int(d * SR)), 0.03), 0.03); t = tt(d); return x * np.sin(np.pi * t / d) ** 2 * 0.5
def pop(): t = tt(0.12); return np.sin(2 * np.pi * (520 + 400 * np.exp(-t * 40)) * t) * np.exp(-t * 32) * 0.12
def read_mono(p):
    x, sr = sf.read(p); x = x.mean(1) if x.ndim > 1 else x
    if sr != SR: x = np.interp(np.arange(int(len(x) * SR / sr)) / SR, np.arange(len(x)) / sr, x)
    return x
def music_bed(length, head_bars=16):
    m, sr = sf.read(TRACK); assert sr == SR
    b = lambda n: int(round(n * BAR * SR)); L0, L1, xf = b(16), b(78), b(2)
    body = m[L0:L1 + xf].copy(); loop = L1 - L0; fade = np.linspace(0, 1, xf)[:, None]
    out = np.zeros((length + len(body), 2)); head = m[b(16 - head_bars):L0]; out[:len(head)] = head; pos = len(head); first = True
    while pos < length:
        seg = body.copy()
        if not first: seg[:xf] *= fade
        seg[-xf:] *= (1 - fade); out[pos:pos + len(seg)] += seg; pos += loop; first = False
    return out[:length]
def main():
    end = R.END + EXTRA; N = int(end * SR); vo = np.zeros(N); fx = np.zeros(N)
    for i, L in enumerate(R.TL["lines"]): put(vo, read_mono(L["wav"]), R.STARTS[i])
    for at, kind, gn in R.cues():
        if kind == "pop": put(fx, pop(), at, gn)
    for i, c in enumerate(R.CUTS[:-1]): put(fx, air(0.7), c - 0.4, 0.45 if i in CHAPTERS else 0.3)
    put(fx, air(0.7), R.END - 0.4, 0.45)
    vo *= 0.9 / (np.abs(vo).max() + 1e-9); vrms = np.sqrt(np.mean(vo[np.abs(vo) > 1e-4] ** 2)) + 1e-9
    mus = music_bed(N); mus *= vrms * 0.188 / (np.sqrt(np.mean(mus ** 2)) + 1e-9)
    venv = np.convolve(np.abs(vo), np.ones(2205) / 2205, mode="same")
    duck = 1 - 0.5 * np.clip(venv / (venv.max() * 0.15 + 1e-9), 0, 1); duck = np.convolve(duck, np.ones(8820) / 8820, mode="same")
    mus *= duck[:, None]; fi = int(1.0 * SR); mus[:fi] *= np.linspace(0, 1, fi)[:, None]
    fo = int(4.0 * SR); mus[-fo:] *= np.linspace(1, 0, fo)[:, None]
    out = (vo + fx * 0.5)[:, None] * np.ones((1, 2)) + mus; out = out / (np.abs(out).max() + 1e-9) * 0.95
    sf.write(os.path.join(HERE, "mix.wav"), out.astype(np.float32), SR)
    # music level relative to voice
    act = venv > venv.max() * 0.05
    print("end", round(end, 2), "music/voice dB (speech)", round(20 * np.log10(np.sqrt(np.mean(mus[act] ** 2)) / vrms), 1), "overall", round(20 * np.log10(np.sqrt(np.mean(mus ** 2)) / vrms), 1))
main()
