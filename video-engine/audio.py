"""Score + foley + voice mix for the Fed Short (all synthesized here = no licensing).
120 BPM pulse (cuts sit on its half-beat grid), hard stop into silence before the turn,
low hit + cymbal on the turn, foley for every graphic action. Writes mix.wav."""
import os, sys, json
import numpy as np, soundfile as sf
sys.argv = [sys.argv[0]]
from render_fed import CUTS, STARTS, TL, cap_abs, END

SR = 44100; N = int(END * SR) + SR
rng = np.random.default_rng(7)
def tt(d): return np.arange(int(d * SR)) / SR
def env(d, a=0.005, r=None):
    t = tt(d); e = np.minimum(1, t / a) if a else np.ones_like(t)
    return e * (np.exp(-t / r) if r else 1)
def put(buf, x, at, g=1.0):
    i = int(at * SR)
    if i < 0: x = x[-i:]; i = 0
    j = min(len(buf), i + len(x)); buf[i:j] += x[:j - i] * g
from scipy.signal import lfilter
def lp(x, a):  # one-pole lowpass
    return lfilter([a], [1, a - 1], x)
def note(m): return 440 * 2 ** ((m - 69) / 12)

# ---------- instruments ----------
def kick(): t = tt(0.35); f = 50 + 90 * np.exp(-t * 30); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
def hat(): x = rng.standard_normal(int(0.05 * SR)); x = x - lp(x, 0.3); return x * np.exp(-tt(0.05) * 70) * 0.35
def snare(): x = rng.standard_normal(int(0.2 * SR)); t = tt(0.2); return (x * 0.6 + np.sin(2 * np.pi * 190 * t)) * np.exp(-t * 18) * 0.5
def bass(m, d): t = tt(d); f = note(m); x = np.sign(np.sin(2 * np.pi * f * t)) * 0.4 + np.sin(2 * np.pi * f * t); return lp(x * env(d, 0.005, d * 0.5), 0.08) * 0.5
def pluck(m, d=0.25): t = tt(d); f = note(m); return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 14) * 0.18
def pad(ms, d): t = tt(d); x = sum(np.sin(2 * np.pi * note(m) * t + np.sin(2 * np.pi * 0.3 * t)) for m in ms) / len(ms); e = np.minimum(1, t / 0.3) * np.minimum(1, (d - t) / 0.4); return x * e * 0.12

# ---------- foley ----------
def whoosh(d=0.35):
    x = rng.standard_normal(int(d * SR)); t = tt(d)
    y = x - lp(x, 0.05); y = lp(y, 0.35)
    return y * np.sin(np.pi * t / d) ** 2 * 0.35
def slam(): t = tt(0.25); return (np.sin(2 * np.pi * (60 + 120 * np.exp(-t * 40)) * t) * np.exp(-t * 16) * 0.8 + rng.standard_normal(len(t)) * np.exp(-t * 120) * 0.3)
def click(): t = tt(0.03); return rng.standard_normal(len(t)) * np.exp(-t * 300) * 0.25
def tick(): t = tt(0.02); return np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 300) * 0.18
def pop(): t = tt(0.12); return np.sin(2 * np.pi * (500 + 900 * np.exp(-t * 40)) * t) * np.exp(-t * 30) * 0.35
def squeak(d=0.45): t = tt(d); x = rng.standard_normal(len(t)); y = x - lp(x, 0.4); return y * 0.06 * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.1)
def boom(): t = tt(1.6); return (np.sin(2 * np.pi * (38 + 40 * np.exp(-t * 6)) * t) * np.exp(-t * 2.2) * 1.0)
def cymbal(d=2.0): x = rng.standard_normal(int(d * SR)); y = x - lp(x, 0.5); t = tt(d); return y * np.exp(-t * 1.6) * 0.18
def brass(ms, d=0.5): t = tt(d); x = sum(np.sign(np.sin(2 * np.pi * note(m) * t)) for m in ms) / len(ms); return lp(x, 0.12) * np.exp(-t * 4) * 0.25

def main():
    music = np.zeros(N); fx = np.zeros(N); vo = np.zeros(N)
    beat = 0.5
    turn_silence = (STARTS[3] + TL["lines"][3]["dur"] + 0.05, CUTS[5])
    prog = [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [48, 52, 55]), (55, [55, 59, 62])]   # Am F C G
    b = 0; t = COVER0 = 0.0
    while t < END - 0.5:
        in_sil = turn_silence[0] <= t < turn_silence[1]
        bar = int(t / 2.0); root, chord = prog[bar % 4]
        half = t >= CUTS[5] and t < CUTS[6]   # half-time feel right after the turn
        if not in_sil:
            if (b % 4 == 0) or (not half and b % 2 == 0): put(music, kick(), t, 0.8)
            put(music, hat(), t + 0.25, 0.6)
            if b % 4 == 2 and t > CUTS[1]: put(music, snare(), t, 0.35)
            put(music, bass(root - 12, 0.24), t, 0.7); put(music, bass(root - 12, 0.2), t + 0.25, 0.5)
            if t >= CUTS[1]:
                for k, m in enumerate([0, 7, 12, 7]): put(music, pluck(root + 12 + m, 0.2), t + k * 0.125, 0.5)
            if b % 4 == 0: put(music, pad([m + 12 for m in chord], 2.0), t, 1.0)
        b += 1; t += beat
    # ---------- foley events ----------
    E = []
    for c in CUTS[2:-1]: E.append((c - 0.12, whoosh(), 0.8))
    E.append((CUTS[1], boom(), 0.7)); E.append((CUTS[1], slam(), 0.6))
    for k in range(10): E.append((CUTS[1] + 0.04 + k * 0.045, tick(), 1))
    E.append((CUTS[1] + 0.49, slam(), 0.5)); E.append((CUTS[1] + 0.49, brass([69, 72, 76]), 1))
    E.append((cap_abs(0, 1)[0], slam(), 0.8))
    # caption chunk slams (light)
    for i, L in enumerate(TL["lines"]):
        for k, c in enumerate(L["caps"]):
            a = STARTS[i] + c["a"] - 0.05
            for j in range(len(c["cap"].split("|"))): E.append((a + j * 0.12, click(), 0.6))
    # document highlighter
    E += [(CUTS[3] + 0.1, squeak(), 1), (cap_abs(2, 1)[0], squeak(), 1), (cap_abs(2, 2)[0], squeak(), 1)]
    # the turn
    E += [(CUTS[5], boom(), 1.0), (CUTS[5], cymbal(), 1.0), (CUTS[5], brass([57, 64, 69, 73]), 1.2)]
    for k in range(10): E.append((cap_abs(4, 2)[0] + k * 0.045, tick(), 1))
    E.append((cap_abs(4, 3)[0], slam(), 0.9)); E.append((cap_abs(4, 3)[0], brass([62, 65, 69], 0.4), 1))
    for a in (cap_abs(5, 0)[0], cap_abs(5, 1)[0]):
        E.append((a - 0.25, whoosh(0.25), 0.7))
        for k in range(10): E.append((a + 0.05 + k * 0.045, tick(), 1))
    E.append((CUTS[7], whoosh(0.45), 1.0))
    for a in (cap_abs(6, 1)[0], cap_abs(6, 2)[0], cap_abs(6, 3)[0], cap_abs(6, 3)[0] + 0.5):
        E.append((a - 0.05, whoosh(0.2), 0.6))
        for k in range(9): E.append((a + 0.03 + k * 0.045, tick(), 1))
    for k in (1, 2, 3): E.append((cap_abs(7, k)[0], pop(), 1))
    E += [(CUTS[9] - 0.1, whoosh(0.3), 0.8), (cap_abs(8, 1)[0], pop(), 1), (cap_abs(8, 2)[0], pop(), 1)]
    d0 = TL["lines"][9]["caps"][0]["b"] - TL["lines"][9]["caps"][0]["a"]
    for k in range(3): E.append((cap_abs(9, 0)[0] + k * d0 / 3, pop(), 0.9))
    E.append((cap_abs(9, 2)[0], slam(), 0.7))
    for at, x, g in E: put(fx, x, at, g)
    # ---------- voice ----------
    for i, L in enumerate(TL["lines"]):
        x, sr = sf.read(L["wav"]);
        if x.ndim > 1: x = x.mean(1)
        if sr != SR: x = np.interp(np.arange(int(len(x) * SR / sr)) / SR, np.arange(len(x)) / sr, x)
        put(vo, x, STARTS[i], 1.0)
    # duck music under voice
    venv = np.convolve(np.abs(vo), np.ones(2205) / 2205, mode="same")
    duck = 1 - 0.55 * np.clip(venv / (venv.max() * 0.15 + 1e-9), 0, 1)
    duck = np.convolve(duck, np.ones(4410) / 4410, mode="same")
    music *= duck
    # cover: music only softly, fades in
    music[: int(CUTS[1] * SR)] *= np.linspace(0.3, 1, int(CUTS[1] * SR))
    out = vo / (np.abs(vo).max() + 1e-9) * 0.9 + music * 0.18 / (np.abs(music).max() + 1e-9) * 2.2 + fx * 0.35
    fade = int(1.2 * SR); out[-fade:] *= np.linspace(1, 0, fade)
    out = out[: int(END * SR)]
    out = np.tanh(out * 1.1) * 0.89
    sf.write(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mix.wav"), out.astype(np.float32), SR)
    print("mix.wav", len(out) / SR)

if __name__ == "__main__":
    main()
