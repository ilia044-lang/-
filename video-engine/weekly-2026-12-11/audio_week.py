"""Soft score + gentle melodic transitions + light foley + voice for the weekly brief.
All synthesized here (no licensing). Electric-piano bed with a sparse melody and reverb;
each scene change gets a quiet 3-note chime instead of a whoosh. Writes mix.wav."""
import os, sys
import numpy as np, soundfile as sf
from scipy.signal import lfilter, fftconvolve
sys.argv = [sys.argv[0]]
from render_week import CUTS, STARTS, TL, cap as cap_abs, END, TURN

SR = 44100; N = int(END * SR) + 3 * SR
rng = np.random.default_rng(11)
def tt(d): return np.arange(int(d * SR)) / SR
def put(buf, x, at, g=1.0):
    i = int(at * SR)
    if i < 0: x = x[-i:]; i = 0
    j = min(len(buf), i + len(x)); buf[i:j] += x[:j - i] * g
def lp(x, a): return lfilter([a], [1, a - 1], x)
def note(m): return 440 * 2 ** ((m - 69) / 12)

def epiano(m, d=1.6, vel=1.0):
    """FM electric piano: warm, bell-ish attack that mellows."""
    t = tt(d); f = note(m)
    idx = 1.3 * np.exp(-t * 3.0) + 0.15
    x = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t))
    x += 0.25 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 4)
    env = np.minimum(1, t / 0.006) * np.exp(-t * 1.6) * (1 + 0.04 * np.sin(2 * np.pi * 5 * t))
    rel = np.minimum(1, (d - t) / 0.15)
    return x * env * rel * 0.22 * vel
def bell(m, d=1.8, vel=1.0):
    t = tt(d); f = note(m)
    x = np.sin(2 * np.pi * f * t + 0.8 * np.exp(-t * 2) * np.sin(2 * np.pi * 3.5 * f * t))
    return x * np.minimum(1, t / 0.003) * np.exp(-t * 2.6) * 0.2 * vel
def pad(ms, d):
    t = tt(d); x = sum(np.sin(2 * np.pi * note(m) * t + 0.3 * np.sin(2 * np.pi * 0.25 * t)) for m in ms) / len(ms)
    return lp(x, 0.2) * np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.8) * 0.10
def sub(m, d):
    t = tt(d); return np.sin(2 * np.pi * note(m) * t) * np.minimum(1, t / 0.05) * np.exp(-t * 0.9) * 0.18
def air(d=0.6):
    x = lp(lp(rng.standard_normal(int(d * SR)), 0.03), 0.03); t = tt(d)
    return x * np.sin(np.pi * t / d) ** 2 * 0.5
def tick(): t = tt(0.02); return np.sin(2 * np.pi * 1500 * t) * np.exp(-t * 300) * 0.05
def pop(): t = tt(0.12); return np.sin(2 * np.pi * (520 + 400 * np.exp(-t * 40)) * t) * np.exp(-t * 32) * 0.12
def soft_thump(): t = tt(0.3); return np.sin(2 * np.pi * (70 + 60 * np.exp(-t * 30)) * t) * np.exp(-t * 12) * 0.3
def reverb(x, secs=2.2, wet=0.32):
    t = tt(secs); ir = rng.standard_normal(len(t)) * np.exp(-t * 3.2); ir = lp(ir, 0.35); ir /= np.sqrt(np.sum(ir ** 2))
    y = fftconvolve(x, ir)[: len(x)]
    return x * (1 - wet) + y * wet * 0.9

PROG = [(57, [57, 60, 64, 67]), (53, [53, 57, 60, 64]), (48, [48, 52, 55, 59]), (55, [55, 59, 62, 65])]   # Am7 Fmaj7 Cmaj7 G7
def chord_at(t): return PROG[int(t / 2.0) % 4]

def main():
    music = np.zeros(N); chime = np.zeros(N); fx = np.zeros(N); vo = np.zeros(N)
    TC = CUTS[TURN + 1]
    sil = (STARTS[TURN - 1] + TL["lines"][TURN - 1]["dur"] + 0.05, TC)
    # --- bed: e-piano chords (broken, gentle), pad, sub, sparse melody
    MEL = [[76, 74, 72], [72, 69], [76, 79, 76], [74, 71]]
    bar = 0; t = 0.0
    while t < END - 1.0:
        root, ch = chord_at(t)
        if not (sil[0] - 0.3 <= t < sil[1]):
            for k, m in enumerate(ch):
                put(music, epiano(m + 12, 1.9, 0.75 if k else 0.9), t + k * 0.09)
            put(music, epiano(ch[1] + 12, 1.0, 0.45), t + 1.0); put(music, epiano(ch[2] + 12, 1.0, 0.4), t + 1.5)
            put(music, sub(root - 12, 2.0), t, 1.0)
            if bar % 2 == 0: put(music, pad([m + 12 for m in ch[:3]], 4.0), t)
            if bar % 2 == 1 and t > CUTS[1]:
                for k, m in enumerate(MEL[(bar // 2) % 4]): put(music, bell(m + 12, 1.4, 0.55), t + 0.25 + k * 0.5)
        bar += 1; t += 2.0
    music = reverb(music, 2.4, 0.35)
    # --- transitions: quiet ascending 3-note chime from the current chord + soft air
    for c in CUTS[1:-1]:
        root, ch = chord_at(c)
        if c == TC:   # the turn: low warm chord after the silence, then a bright chime
            for m in (root - 12, root - 5, root): put(chime, epiano(m + 12, 2.6, 0.7), c)
            for k, m in enumerate([ch[0] + 24, ch[2] + 24, ch[0] + 36]): put(chime, bell(m, 2.0, 0.9), c + 0.12 + k * 0.11)
            continue
        for k, m in enumerate([ch[0] + 24, ch[1] + 24, ch[2] + 24]): put(chime, bell(m, 1.6, 0.8), c - 0.18 + k * 0.08)
        put(chime, air(0.7), c - 0.45, 0.35)
    chime = reverb(chime, 2.0, 0.45)
    # --- light foley for on-screen actions
    E = []
    def ticks(a, n=9):
        for k in range(n): E.append((a + 0.04 + k * 0.045, tick(), 1))
    E.append((CUTS[1], soft_thump(), 1)); ticks(CUTS[1] + 0.05)
    for k in range(10): E.append((CUTS[1] + 0.1 + k * 0.07 + 0.25, tick(), 2))
    for k in (1, 2, 3): E.append((cap_abs(0, k)[0], pop(), 0.9))
    for k in range(9): E.append((CUTS[2] + 0.15 + k * 0.06 + 0.15, pop(), 0.5))
    for k in (1, 2): E.append((cap_abs(1, k)[0], pop(), 0.8))
    for k in range(5): E.append((CUTS[3] + 0.1 + k * 0.1 + 0.2, tick(), 2))
    for k in (1, 2, 3): E.append((cap_abs(2, k)[0], pop(), 0.9))
    E.append((cap_abs(2, 2)[0] + 0.3, soft_thump(), 0.8)); ticks(cap_abs(2, 2)[0] + 0.3)
    E.append((CUTS[4], soft_thump(), 0.7))
    for k in range(8): E.append((CUTS[4] + 1.5 + k * 0.08, tick(), 2))
    for k in (1, 2): E.append((cap_abs(3, k)[0], pop(), 0.9))
    for k in range(11): E.append((CUTS[5] + 0.1 + k * 0.08 + 0.2, tick(), 2))
    for k in (1, 2): E.append((cap_abs(4, k)[0], pop(), 0.8))
    E.append((CUTS[6], soft_thump(), 0.7))
    for k in (1, 2, 3): E.append((cap_abs(5, k)[0], pop(), 0.9))
    ticks(cap_abs(5, 3)[0] + 0.3)
    E.append((CUTS[7] + 0.4, pop(), 0.8)); E.append((cap_abs(6, 1)[0], pop(), 0.8)); ticks(cap_abs(6, 1)[0])
    E.append((CUTS[8], soft_thump(), 0.7))
    for k in range(5): E.append((cap_abs(7, 1)[0] + 0.3 + k * 0.45, pop(), 0.6))
    for k in range(5): E.append((cap_abs(7, 2)[0] + 0.2 + k * 0.3, pop(), 0.6))
    E.append((cap_abs(7, 3)[0], soft_thump(), 0.8))
    for k in (1, 2, 3): E.append((cap_abs(8, k)[0], pop(), 0.9))
    for k in (1, 2): E.append((cap_abs(9, k)[0], pop(), 0.9))
    E.append((CUTS[10], soft_thump(), 0.7))
    for k in (1, 2, 3): E.append((cap_abs(10, k)[0], pop(), 1))
    for k in (1, 2): E.append((cap_abs(11, k)[0], pop(), 1))
    for at, x, g in E: put(fx, x, at, g)
    # --- voice
    for i, Ln in enumerate(TL["lines"]):
        x, sr = sf.read(Ln["wav"])
        if x.ndim > 1: x = x.mean(1)
        if sr != SR: x = np.interp(np.arange(int(len(x) * SR / sr)) / SR, np.arange(len(x)) / sr, x)
        put(vo, x, STARTS[i], 1.0)
    venv = np.convolve(np.abs(vo), np.ones(2205) / 2205, mode="same")
    duck = 1 - 0.45 * np.clip(venv / (venv.max() * 0.15 + 1e-9), 0, 1)
    duck = np.convolve(duck, np.ones(8820) / 8820, mode="same")
    music *= duck
    music[: int(CUTS[1] * SR)] *= np.linspace(0.4, 1, int(CUTS[1] * SR))
    nm = lambda a: a / (np.abs(a).max() + 1e-9)
    out = nm(vo) * 0.9 + nm(music) * 0.10 + nm(chime) * 0.08 + fx * 0.5
    out = out[: int(END * SR)]
    fade = int(1.5 * SR); out[-fade:] *= np.linspace(1, 0, fade)
    out = np.tanh(out * 1.05) * 0.9
    sf.write(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mix.wav"), out.astype(np.float32), SR)
    # music-only preview for checking the score
    sf.write(os.path.join(os.path.dirname(os.path.abspath(__file__)), "prev", "music_only.wav"), (nm(music[: int(END * SR)]) * 0.5 + nm(chime[: int(END * SR)]) * 0.6).astype(np.float32), SR)
    print("mix.wav", len(out) / SR)

if __name__ == "__main__":
    main()
