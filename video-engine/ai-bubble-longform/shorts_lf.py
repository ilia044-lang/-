"""3 vertical Shorts (1080x1920) cut from the AI-bubble long video.
The 16:9 scenes are re-timed to new narration (Kokoro am_michael, speed 1.2) and placed as a card
in a vertical layout: big headline on top, card in the middle, spoken subtitles below, Shorts UI zones kept clear.
Usage: python3 shorts_lf.py voice | render <n> | audio <n> | preview <n> <t> out.png | all
"""
import os, sys, json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
_argv = sys.argv; sys.argv = ["x"]
import render_lf as R
sys.argv = _argv
from engine import font, text_size, head3d_img, pill_img, _cap_chunk_img, parse_cap, scaled, paste_with_shadow, alpha_paste, \
    rrect, back, prog, eo, eio, clamp, lerp, HONEY, INK, RED, GREEN, BLUE, FPS
from lines import LINES

VW, VH = 1080, 1920
TL = R.TL; ST = R.STARTS
OUT = os.path.join(HERE, "shorts"); os.makedirs(OUT, exist_ok=True)

def caps_seg(k, k0, k1, text=None):
    cs = TL["lines"][k]["caps"]; ga = ST[k] + cs[k0]["a"]; gb = ST[k] + cs[k1]["b"]
    heads = [((cs[j]["a"] - cs[k0]["a"]) / (gb - ga), cs[j]["cap"]) for j in range(k0, k1 + 1) if cs[j]["cap"].strip()]
    txt = text or " ".join(LINES[k][j][0] for j in range(k0, k1 + 1))
    return dict(k=k, text=txt, rng=(ga, gb), heads=heads)
def line_rng(k): return (ST[k], ST[k] + TL["lines"][k]["dur"])

END1 = "So why is the S&P 500 barely down? The full breakdown is in the video linked below."
SHORTS = {
 1: dict(slug="short1_ceo_came_back", segs=[
     dict(k=0, text="You'd think the CEO coming back would save Nvidia. Watch what happened next.", rng=(ST[0] + 0.62, ST[0] + TL["lines"][0]["dur"]),
          heads=[(0, "CEO CAME {BACK}. | STOCK {SAVED}?")]),
     caps_seg(13, 0, 1),
     dict(k=16, text="On November twentieth, Nvidia fell fourteen percent. Its worst day since the DeepSeek scare.",
          rng=caps_seg(16, 0, 0)["rng"], heads=[(0, "NOV 20: | NVIDIA {−14%}")]),
     caps_seg(17, 0, 1),
     caps_seg(18, 0, 1),
     dict(k=None, text=END1, heads=[(0, "S&P 500 | BARELY {DOWN}?")])]),
 2: dict(slug="short2_hidden_crash", segs=[
     dict(k=4, text="Your S&P 500 is hiding a seventy-eight percent crash. Here's where.", rng=(ST[4] + 3.4, ST[4] + TL["lines"][4]["dur"]),
          heads=[(0, "YOUR S&P 500 IS | HIDING A {CRASH}")]),
     caps_seg(7, 0, 2),
     caps_seg(8, 0, 0),
     caps_seg(11, 0, 1),
     dict(k=None, text="So is this two thousand, or nineteen ninety-eight? I ran the numbers in the full video, linked below.",
          heads=[(0, "2000 OR {1998}?")])]),
 3: dict(slug="short3_the_1998_trap", segs=[
     dict(k=4, text="If you think Nvidia's crash means the top is in, you need to see nineteen ninety-eight.",
          rng=caps_seg(4, 1, 1)["rng"], heads=[(0, "NVIDIA {−47%}. | TOP IS {IN}?")]),
     caps_seg(41, 0, 0),
     caps_seg(42, 0, 1),
     caps_seg(43, 0, 0),
     caps_seg(44, 0, 2),
     caps_seg(45, 0, 0),
     dict(k=None, text="So which one is this? The three signals I'm watching are in the full video, linked below.",
          heads=[(0, "WHICH ONE {IS THIS}?")])]),
}
TITLES = {1: "NVIDIA'S CEO CAME BACK", 2: "THE HIDDEN AI CRASH", 3: "THE 1998 TRAP"}
GAP = 0.32; FIRST = 0.15; TAIL = 1.6

def say(x): return x.replace("S&P 500", "S and P five hundred").replace("S&P", "S and P")

def voice():
    sys.path.insert(0, "/root/.claude/plugins/synced/4bbde522-2b2a-4e75-b3f8-94c689943c66_42285a9a-13d4-4633-a317-bc2a2f726c55/trading-tiktok-video/skills/trading-tiktok-video/scripts")
    import vidlib; vidlib.SK = os.path.join(HERE, "..", "kokoro")
    tl = {}
    for n, S in SHORTS.items():
        res = vidlib.tts([say(s["text"]) for s in S["segs"]], prefix=f"s{n}_", voice="am_michael", speed=1.2, outdir=OUT)
        t = FIRST; segs = []
        for s, (p, d) in zip(S["segs"], res):
            segs.append(dict(t0=t, dur=d, wav=p)); t += d + GAP
        tl[n] = dict(segs=segs, end=t - GAP + TAIL)
        print(n, round(tl[n]["end"], 1), "s")
    json.dump(tl, open(os.path.join(OUT, "timeline.json"), "w"), indent=1)

def TLS(n): return json.load(open(os.path.join(OUT, "timeline.json")))[str(n)]

# ---------- capture of scene source/credit (the 16:9 overlays are switched off) ----------
META = {}
def _ov(base, g, i, src=None, src_t=None, cred=None, **kw):
    META["src"] = src; META["cred"] = cred
R.overlays = _ov

# ---------- vertical pieces ----------
_cache = {}
def cover_img():
    if "cov" not in _cache: _cache["cov"] = Image.open(os.path.join(HERE, "cover_1080.png")).convert("RGB")
    return _cache["cov"]
def headline_img(cap):
    key = ("h", cap)
    if key in _cache: return _cache[key]
    chunks = parse_cap(cap); ims = []
    for ch in chunks:
        im = _cap_chunk_img(tuple(ch), 100)
        if im.width > 1000: im = scaled(im, 1000 / im.width)
        ims.append(im)
    h = sum(im.height - 4 for im in ims) + 8; out = Image.new("RGBA", (VW, h), (0, 0, 0, 0)); y = 0
    for im in ims: out.alpha_composite(im, (int((VW - im.width) / 2), int(y))); y += im.height - 4
    _cache[key] = out; return out
def sub_chunks(text, dur, maxw=7):
    words = text.split(); chunks = []; cur = []
    for w in words:
        cur.append(w)
        if len(cur) >= maxw or w[-1] in ".?!,": chunks.append(" ".join(cur)); cur = []
    if cur: chunks.append(" ".join(cur))
    tot = sum(len(c) + 1 for c in chunks); acc = 0; out = []
    for c in chunks: out.append((acc / tot * dur, (acc + len(c) + 1) / tot * dur, c)); acc += len(c) + 1
    return out
def sub_img(text):
    key = ("s", text)
    if key in _cache: return _cache[key]
    f = font("black", 58); words = text.split(); lines = []; cur = ""
    for w in words:
        t = (cur + " " + w).strip()
        if text_size(t, f)[0] > 840 and cur: lines.append(cur); cur = w
        else: cur = t
    lines.append(cur)
    lh = 74; im = Image.new("RGBA", (VW, lh * len(lines) + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for j, ln in enumerate(lines):
        w, h, b = text_size(ln, f); x = (VW - w) / 2 - b[0]
        d.text((x, 8 + j * lh - b[1]), ln, font=f, fill=(255, 255, 255), stroke_width=7, stroke_fill=(8, 10, 18))
    _cache[key] = im; return im
def small_line(text, size=26, col=(175, 185, 205)):
    f = font("semi", size); w, h, b = text_size(text, f)
    im = Image.new("RGBA", (w + 4, h + 8), (0, 0, 0, 0)); ImageDraw.Draw(im).text((2 - b[0], 4 - b[1]), text, font=f, fill=col)
    return im
def rounded(im, r=28):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], r, fill=255)
    out = im.convert("RGBA"); out.putalpha(m); return out

CARD_W = 1040; CARD_H = int(CARD_W * 9 / 16); CARD_X = (VW - CARD_W) // 2; CARD_Y = 610
def bg_from(card16):
    small = card16.resize((96, 54), Image.BILINEAR).filter(ImageFilter.GaussianBlur(3))
    big = small.resize((VH * 16 // 9, VH), Image.BILINEAR)
    x0 = (big.width - VW) // 2; bg = big.crop((x0, 0, x0 + VW, VH))
    a = np.asarray(bg, np.float32) * 0.32 + np.array((6, 9, 18), np.float32) * 0.68
    return Image.fromarray(a.astype(np.uint8))

def card16_at(n, segs, j, t):
    """16:9 picture for segment j at short-time t (k=None -> cover end card)."""
    S = SHORTS[n]["segs"][j]; sg = segs[j]
    if S["k"] is None:
        META["src"] = None; META["cred"] = "Thumbnail photo: Jensen Huang, Anderseidesvik · CC BY-SA 4.0"
        z = 1 + 0.04 * clamp((t - sg["t0"]) / 4); cw, ch = 1920 / z, 1080 / z
        return cover_img().resize((1920, 1080), Image.BILINEAR, box=((1920 - cw) / 2, (1080 - ch) / 2, (1920 + cw) / 2, (1080 + ch) / 2))
    ga, gb = S["rng"]; k = S["k"]
    g = ga + (t - sg["t0"]) * (gb - ga) / sg["dur"]
    g = min(max(g, R.CUTS[k] + 0.01), R.CUTS[k + 1] + 0.6)
    return R.SCENES[k](g).convert("RGB")

def seg_index(segs, t):
    j = 0
    for i, s in enumerate(segs):
        if t >= s["t0"] - (GAP if i else 99): j = i
    return j

def frame(n, t):
    segs = TLS_CACHE[n]["segs"]; j = seg_index(segs, t); sg = segs[j]
    cur = card16_at(n, segs, j, t)
    src, cred = META.get("src"), META.get("cred")
    # card transition from the previous segment (designed moves, no dissolve)
    tin = sg["t0"] - GAP
    if j > 0 and t < tin + 0.55:
        prev = card16_at(n, segs, j - 1, t)
        kind = R.tr_push if j % 2 else R.tr_sheet
        if SHORTS[n]["segs"][j]["k"] is None: kind = R.tr_bar
        cur = kind(prev, cur, (t - tin) / 0.55)
    base = bg_from(cur).convert("RGBA")
    # top brand strip
    tag = pill_img("AI BUBBLE?", HONEY, INK, size=30); alpha_paste(base, tag, (60, 188))
    alpha_paste(base, small_line("DATA AS OF DEC 11, 2026 · FROM THE FULL VIDEO", 24), (60 + tag.width + 16, 198))
    # headline: the cap fragment active now, pops in (frame 0 is already complete = cover frame)
    S = SHORTS[n]["segs"][j]; heads = S["heads"]; d = sg["dur"]
    hk = 0
    for q, (fr, cap) in enumerate(heads):
        if t >= sg["t0"] + fr * d - 0.05: hk = q
    if j > 0 and t < sg["t0"]: hk = 0
    ha = sg["t0"] + heads[hk][0] * d - 0.05
    if j == 0 and hk == 0: ha = -1
    if j > 0 and hk == 0: ha = sg["t0"] - GAP + 0.1
    p = prog(t, ha, 0.2); him = headline_img(heads[hk][1])
    if p > 0:
        s = lerp(1.25, 1.0, back(p)); im = scaled(him, s)
        paste_with_shadow(base, im, ((VW - im.width) / 2, 290 + (him.height - im.height) / 2), alpha=min(1, p * 4), blur=14, off=(0, 8), op=0.5)
    # card with shadow
    card = rounded(cur.resize((CARD_W, CARD_H), Image.LANCZOS), 30)
    paste_with_shadow(base, card, (CARD_X, CARD_Y), blur=26, off=(0, 18), op=0.6)
    yb = CARD_Y + CARD_H + 16
    if src: alpha_paste(base, small_line("SOURCE: " + src, 24), (CARD_X + 6, yb)); yb += 34
    if cred: alpha_paste(base, small_line(cred, 21, (140, 150, 170)), (CARD_X + 6, yb))
    # spoken subtitles
    for a, b, c in sub_chunks(SHORTS[n]["segs"][j]["text"], d):
        if sg["t0"] + a - 0.04 <= t < sg["t0"] + b + (GAP if b >= d - 0.01 else 0):
            alpha_paste(base, sub_img(c), (0, 1300), min(1, (t - sg["t0"] - a + 0.04) / 0.08))
    # end card extras
    if S["k"] is None and t >= sg["t0"] + 0.3:
        pp = prog(t, sg["t0"] + 0.3, 0.25)
        im = pill_img("FULL VIDEO  ↓  LINKED BELOW", HONEY, INK, size=46)
        paste_with_shadow(base, scaled(im, lerp(0.7, 1, back(pp))), ((VW - im.width) / 2, 1500), alpha=min(1, pp * 3))
        alpha_paste(base, small_line("Not financial advice. Educational content only.", 26), (VW / 2 - 300, 1590))
    return base.convert("RGB")

TLS_CACHE = {}
def load(n): TLS_CACHE[n] = TLS(n)

class VWriter:
    def __init__(self, path):
        self.p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{VW}x{VH}",
                                   "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", path],
                                  stdin=subprocess.PIPE)
    def add(self, im): self.p.stdin.write(im.tobytes())
    def close(self): self.p.stdin.close(); self.p.wait()

def render_chunk(args):
    n, f0, f1 = args; load(n)
    out = os.path.join(OUT, f"s{n}_part{f0:05d}.mp4"); w = VWriter(out)
    for f in range(f0, f1): w.add(frame(n, f / FPS))
    w.close(); return out

def render(n):
    from multiprocessing import Pool
    load(n); nf = round(TLS_CACHE[n]["end"] * FPS); step = 240
    jobs = [(n, a, min(nf, a + step)) for a in range(0, nf, step)]
    with Pool(4) as pool: parts = sorted(pool.map(render_chunk, jobs))
    lst = os.path.join(OUT, f"s{n}_list.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", os.path.join(OUT, f"s{n}_video.mp4")], check=True)
    for p in parts: os.remove(p)

def audio(n):
    import soundfile as sf
    sys.argv = ["x"]; import audio_lf as A
    load(n); T = TLS_CACHE[n]; SR = A.SR; N = int(T["end"] * SR) + SR
    music = np.zeros(N); chime = np.zeros(N); fx = np.zeros(N); vo = np.zeros(N)
    PROG = [(57, [57, 60, 64, 67]), (53, [53, 57, 60, 64]), (48, [48, 52, 55, 59]), (55, [55, 59, 62, 65])]
    t = 0.0; bar = 0
    while t < T["end"]:
        root, ch = PROG[int(t / 2.0) % 4]
        for q, m in enumerate(ch[:3]): A.put(music, A.epiano(m + 12, 1.9, 0.75 if q else 0.9), t + q * 0.09)
        A.put(music, A.epiano(ch[1] + 12, 1.0, 0.45), t + 1.0); A.put(music, A.sub(root - 12, 2.0), t)
        if bar % 2 == 0: A.put(music, A.pad([m + 12 for m in ch[:3]], 4.0), t)
        bar += 1; t += 2.0
    music = A.reverb(music, 2.4, 0.35)
    for j, sg in enumerate(T["segs"]):
        x, sr = sf.read(sg["wav"]); x = x.mean(1) if x.ndim > 1 else x
        if sr != SR: x = np.interp(np.arange(int(len(x) * SR / sr)) / SR, np.arange(len(x)) / sr, x)
        A.put(vo, x, sg["t0"])
        if j:
            c = sg["t0"] - GAP; root, ch = PROG[int(c / 2.0) % 4]
            A.put(chime, A.bell(ch[2] + 24, 1.4, 0.45), c - 0.05); A.put(chime, A.air(0.6), c - 0.3, 0.3)
        for fr, cap in SHORTS[n]["segs"][j]["heads"]:
            A.put(fx, A.pop(), sg["t0"] + fr * sg["dur"] - 0.05, 0.4)
    chime = A.reverb(chime, 2.0, 0.45)
    venv = np.convolve(np.abs(vo), np.ones(2205) / 2205, mode="same")
    duck = 1 - 0.45 * np.clip(venv / (venv.max() * 0.15 + 1e-9), 0, 1); duck = np.convolve(duck, np.ones(8820) / 8820, mode="same")
    music *= duck
    nm = lambda a: a / (np.abs(a).max() + 1e-9)
    out = nm(vo) * 0.9 + nm(music) * 0.10 + nm(chime) * 0.08 + fx * 0.5
    out = out[: int(T["end"] * SR)]; fade = int(1.0 * SR); out[-fade:] *= np.linspace(1, 0, fade)
    out = np.tanh(out * 1.05) * 0.9
    p = os.path.join(OUT, f"s{n}_mix.wav"); sf.write(p, out.astype(np.float32), SR)
    final = os.path.join(HERE, f"ai_{SHORTS[n]['slug']}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(OUT, f"s{n}_video.mp4"), "-i", p, "-map", "0:v", "-map", "1:a",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", "-shortest", final], check=True)
    print(final)

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "voice": voice()
    elif cmd == "preview":
        n = int(sys.argv[2]); load(n); frame(n, float(sys.argv[3])).save(sys.argv[4])
    elif cmd == "render": render(int(sys.argv[2]))
    elif cmd == "audio": audio(int(sys.argv[2]))
    elif cmd == "all":
        for n in SHORTS: render(n); audio(n)
