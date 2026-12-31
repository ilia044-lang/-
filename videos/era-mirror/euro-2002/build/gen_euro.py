#!/usr/bin/env python3
"""Era Mirror Short: "308 Million People Changed Their Money Overnight" (1080x1920, 30 fps).
Real footage of the 2002 euro cash changeover from the European Commission's Audiovisual Service
(I-038290, I-038629, I-038635, I-038837; (c) European Union, 2002, CC BY 4.0). Minutes 20:33 to 24:15 of I-038290
(broadcast-only rights) and shots with a broadcaster logo (TVE, Maastricht feed) are not used.
Usage: python3 build/gen_euro.py [--stills t1,t2,...] [--timing-only]"""
import json, subprocess, wave, sys, math, argparse
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
W, H, FPS = 1080, 1920, 30
VID, FD = ROOT / "assets/video", ROOT / "assets/fonts"
OUTD = ROOT / "out"; OUTD.mkdir(exist_ok=True)
CREAM, AMBER, RED, CYAN, GOLD, BLUE = (242, 236, 221), (214, 150, 66), (232, 65, 44), (110, 210, 235), (255, 204, 0), (30, 60, 160)
def fnt(name, size): return ImageFont.truetype(str(FD / name), size)
ANTON = lambda s: fnt("Anton-Regular.ttf", s)
PLAY = lambda s: fnt("PlayfairDisplay.ttf", s)
PLAYI = lambda s: fnt("PlayfairDisplay-Italic.ttf", s)
MONO = lambda s: fnt("IBMPlexMono-Bold.ttf", s)

# ------------------------------------------------------------------ timing from the VO
LEAD = 0.12
GAPS = {1: 0.25, 2: 0.25, 3: 0.22, 4: 0.15, 5: 0.28, 6: 0.22, 7: 0.22, 8: 0.28, 9: 0.30, 10: 0.30}
lines = json.load(open(ROOT / "script/script.json"))["scenes"][0]["lines"]
words = json.load(open(ROOT / "build/words.json"))
def wdur(p):
    with wave.open(str(p)) as w: return w.getnframes() / w.getframerate()
T, t = [], LEAD
for i in range(1, len(lines) + 1):
    d = wdur(ROOT / f"assets/audio/vo/eu_{i:02d}.wav")
    T.append((t, t + d)); t += d + GAPS.get(i, 0.2)
END_TAIL = 0.15
TOTAL = T[-1][1] + END_TAIL
NF = int(round(TOTAL * FPS))
L = lambda i: T[i - 1][0]
E = lambda i: T[i - 1][1]
def wt(i, k, edge=0):
    w = words[f"eu_{i:02d}"][k]
    return L(i) + w[1 + edge]
def find(i, word, nth=0):
    norm = lambda x: x.lower().strip(".,'’“”")
    ks = [k for k, w in enumerate(words[f"eu_{i:02d}"]) if norm(w[0]) == word.lower()]
    if len(ks) <= nth: ks = [k for k, w in enumerate(words[f"eu_{i:02d}"]) if norm(w[0]).startswith(word.lower())]
    return ks[nth]
def at(i, word, off=0.0, nth=0): return wt(i, find(i, word, nth)) + off

# ------------------------------------------------------------------ sources (640x480, 25 fps SD)
CROP = "624:464:8:8"
_dec = {}
def decode(src, t0, dur, speed=1.0):
    key = (src, t0, dur, speed)
    if key in _dec: return _dec[key]
    vf = f"yadif=0:-1:1,crop={CROP},setpts=(PTS-STARTPTS)/{speed},fps={FPS}"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0}", "-t", f"{dur + 0.3}", "-i", str(VID / f"{src}.mp4"),
                          "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, 464, 624, 3)
    _dec[key] = a
    return a
def clipframe(src, t0, dur, lt, speed=1.0):
    a = decode(src, t0, dur, speed)
    return a[min(len(a) - 1, max(0, int(lt * FPS)))]

# ------------------------------------------------------------------ grading: warm = 2002 (the past), cyan = now
def past(fr, gain=1.0):
    g = fr.mean(axis=2, keepdims=True)
    x = 0.78 * fr + 0.22 * g
    x = (x - 128) * 1.08 + 128
    return np.clip(x * np.array((1.05, 0.99, 0.88), np.float32) * gain, 0, 255)
def now(fr, gain=1.0):
    g = fr.mean(axis=2, keepdims=True)
    x = 0.35 * fr + 0.65 * g
    return np.clip(x * np.array((0.70, 1.0, 1.12), np.float32) * gain, 0, 255)

rng = np.random.default_rng(5)
GRAIN = [rng.normal(0, 4.0, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]
def grain(fr, n):
    g = np.repeat(np.repeat(GRAIN[n % 6], 2, 0), 2, 1)
    return fr + g[..., None]
yy = np.linspace(0, 1, H)[:, None, None]
TOPBAND = (1 - 0.70 * np.clip(1 - yy / 0.34, 0, 1) ** 1.3)
CAPBAND = (1 - 0.55 * np.exp(-((yy - 0.745) / 0.085) ** 2))
FULLMASK = (TOPBAND * CAPBAND).astype(np.float32)
LOWBAND = (1 - 0.62 * np.exp(-((yy - 0.60) / 0.13) ** 2)).astype(np.float32)   # hook/cover: dark behind the low headline

def cover_fit(img, cx, cy, zoom=1.0):
    ih, iw = img.shape[:2]
    s = max(W / iw, H / ih) * zoom
    cw, ch = min(W / s, iw), min(H / s, ih)
    x0 = max(0.0, min(cx * iw - cw / 2, iw - cw)); y0 = max(0.0, min(cy * ih - ch / 2, ih - ch))
    return np.asarray(Image.fromarray(img.astype(np.uint8)).resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))).astype(np.float32)

def full(src, t0, dur, cx=0.5, cy=0.5, z0=1.0, z1=1.06, grade=None, gain=1.0, speed=1.0):
    grade = grade or past
    def fn(t, lt):
        f = clipframe(src, t0, dur, lt, speed)
        return grade(cover_fit(f, cx, cy, lerp(z0, z1, min(1, lt / max(0.1, dur)))), gain)
    return fn

def framed(src, t0, dur, top=600, width=1000, grade=None, speed=1.0, z=1.0):
    grade = grade or past
    def fn(t, lt):
        f = clipframe(src, t0, dur, lt, speed)
        small = Image.fromarray(f).resize((78, 58), Image.BILINEAR).filter(ImageFilter.GaussianBlur(2))
        back = grade(cover_fit(np.asarray(small).astype(np.float32), 0.5, 0.5, 1.0), 0.32)
        hh = int(round(width * 464 / 624))
        zz = z + 0.03 * min(1, lt / max(0.1, dur))
        cw, ch = 624 / zz, 464 / zz
        film = np.asarray(Image.fromarray(f).resize((width, hh), Image.BICUBIC, box=((624 - cw) / 2, (464 - ch) / 2, (624 + cw) / 2, (464 + ch) / 2))).astype(np.float32)
        x0 = (W - width) // 2
        back[top - 9: top + hh + 18, x0 - 9: x0 + width + 9] *= 0.45
        back[top:top + hh, x0:x0 + width] = grade(film)
        return back
    return fn

def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def fade(t, t0, d=0.25): return ease((t - t0) / d)
def lerp(a, b, x): return a + (b - a) * x

# ------------------------------------------------------------------ text layers (cached RGBA patches)
_tc = {}
def text_patch(txt, font, fill=CREAM, stroke=0, stroke_fill=(0, 0, 0), shadow=True, spacing=0):
    key = (txt, font.path, font.size, fill, stroke, shadow, spacing)
    if key in _tc: return _tc[key]
    d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    if spacing:
        widths = [d0.textlength(c, font=font) + spacing for c in txt]; tw = int(sum(widths))
    else:
        tw = int(d0.textlength(txt, font=font))
    asc, desc = font.getmetrics()
    pad = 30
    im = Image.new("RGBA", (tw + 2 * pad, asc + desc + 2 * pad), (0, 0, 0, 0))
    def draw(dr, col, off=(0, 0)):
        x = pad + off[0]
        if spacing:
            for c, wd in zip(txt, widths):
                dr.text((x, pad + off[1]), c, font=font, fill=col, stroke_width=stroke, stroke_fill=stroke_fill); x += wd
        else:
            dr.text((x, pad + off[1]), txt, font=font, fill=col, stroke_width=stroke, stroke_fill=stroke_fill)
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); draw(ImageDraw.Draw(sh), (0, 0, 0, 200), (0, 4))
        sh = sh.filter(ImageFilter.GaussianBlur(9)); im = Image.alpha_composite(im, sh)
    draw(ImageDraw.Draw(im), fill + (255,))
    a = np.asarray(im).astype(np.float32)
    _tc[key] = (a, pad, tw)
    return _tc[key]

def blit(fr, patch, x, y, alpha=1.0, anchor="l"):
    a, pad, tw = patch
    if anchor == "c": x = x - tw / 2
    elif anchor == "r": x = x - tw
    x, y = int(round(x - pad)), int(round(y - pad))
    ph, pw = a.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + pw), min(H, y + ph)
    if x1 <= x0 or y1 <= y0 or alpha <= 0: return
    p = a[y0 - y:y1 - y, x0 - x:x1 - x]
    al = p[..., 3:4] / 255.0 * alpha
    fr[y0:y1, x0:x1] = fr[y0:y1, x0:x1] * (1 - al) + p[..., :3] * al

def rect(fr, x0, y0, x1, y1, col, alpha=1.0):
    x0, y0, x1, y1 = [int(round(v)) for v in (max(0, x0), max(0, y0), min(W, x1), min(H, y1))]
    if x1 > x0 and y1 > y0:
        fr[y0:y1, x0:x1] = fr[y0:y1, x0:x1] * (1 - alpha) + np.array(col, np.float32) * alpha

def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def fade(t, t0, d=0.25): return ease((t - t0) / d)
def lerp(a, b, x): return a + (b - a) * x

# ------------------------------------------------------------------ captions
CAP_Y = 1395
def caption_chunks():
    out = []
    for i in range(1, len(lines)):
        ws = words[f"eu_{i:02d}"]; cur = []
        for k, (w, a, b) in enumerate(ws):
            cur.append((w, a, b))
            brk = w.endswith((".", ",", "?")) or len(cur) >= 3 or (len(" ".join(x[0] for x in cur)) > 15)
            if brk or k == len(ws) - 1:
                out.append((L(i) + cur[0][1], L(i) + cur[-1][2], [x[0] for x in cur])); cur = []
    res = []
    for j, (a, b, ws) in enumerate(out):
        nxt = out[j + 1][0] if j + 1 < len(out) else b + 0.4
        res.append((a, min(nxt, b + 0.5), ws))
    return res
CAPS = caption_chunks()
def hot(w):
    x = w.strip(".,").lower()
    if any(c.isdigit() for c in x) or x in ("twenty-five", "twelve", "overnight", "midnight", "billion", "moon", "half", "week", "legal", "tender", "today"): return GOLD
    return CREAM
SKIP = []
def draw_caption(fr, t, mode):
    if mode == "off": return
    for a, b, ws in CAPS:
        if a <= t < b:
            if [w.lower() for w in ws] in SKIP: return
            f = ANTON(92)
            parts = [text_patch(w.upper(), f, hot(w), stroke=5) for w in ws]
            space = 26
            total = sum(p[2] for p in parts) + space * (len(parts) - 1)
            s = min(1.0, 980 / max(1, total))
            if s < 1.0:
                f = ANTON(int(92 * s)); parts = [text_patch(w.upper(), f, hot(w), stroke=5) for w in ws]
                total = sum(p[2] for p in parts) + space * (len(parts) - 1)
            x = (W - total) / 2
            y = CAP_Y + (1 - ease((t - a) / 0.09)) * 14
            for p in parts:
                blit(fr, p, x, y, 1.0); x += p[2] + space
            return

def label(fr, txt, y, col=AMBER, size=34, x=None, alpha=1.0, anchor="c"):
    blit(fr, text_patch(txt, MONO(size), col, spacing=3), W / 2 if x is None else x, y, alpha, anchor)
def big(fr, txt, y, col=CREAM, size=170, alpha=1.0, pop_t=None, t=0):
    s = 1.0
    if pop_t is not None: s = 1 + 0.18 * (1 - ease((t - pop_t) / 0.14))
    blit(fr, text_patch(txt, ANTON(int(size * s)), col), W / 2, y - (s - 1) * size * 0.4, alpha, "c")
CREDIT = "FOOTAGE © EUROPEAN UNION, 2002 · CC BY 4.0"
def subscribe(fr, t, t0):
    a = fade(t, t0, 0.2)
    s = 1 + 0.08 * (1 - ease((t - t0) / 0.25))
    pw, ph = 640 * s, 140 * s
    rect(fr, W / 2 - pw / 2, 880 - ph / 2, W / 2 + pw / 2, 880 + ph / 2, RED, a)
    blit(fr, text_patch("SUBSCRIBE", ANTON(int(96 * s)), (255, 255, 255), shadow=False), W / 2, 880 - 74 * s, a, "c")
    blit(fr, text_patch("FOR MORE HISTORY", MONO(40), CREAM, spacing=4), W / 2, 990, fade(t, t0 + 0.15, 0.2), "c")
    blit(fr, text_patch("ERA MIRROR", PLAY(52), AMBER), W / 2, 1090, fade(t, t0 + 0.3, 0.2), "c")


# ------------------------------------------------------------------ designed graphics (no AI images)
STARS = [(float(x), float(y), float(s)) for x, y, s in np.random.default_rng(11).uniform((0, 0, 0.4), (W, H, 1.0), (160, 3))]
def moon_trip(t, lt, dur):
    """Earth at the bottom, Moon at the top, a line of banknotes going up and back 2.5 times"""
    fr = np.zeros((H, W, 3), np.float32) + np.array((6, 9, 18), np.float32)
    im = Image.fromarray(fr.astype(np.uint8)); d = ImageDraw.Draw(im)
    for x, y, s in STARS: d.ellipse((x - s, y - s, x + s, y + s), fill=(200, 205, 220))
    ex, ey, mx, my = W / 2, 1180, W / 2, 330
    d.ellipse((ex - 120, ey - 120, ex + 120, ey + 120), fill=(40, 90, 170)); d.ellipse((ex - 120, ey - 120, ex + 120, ey + 120), outline=(120, 190, 240), width=4)
    d.ellipse((mx - 55, my - 55, mx + 55, my + 55), fill=(205, 200, 190))
    p = 2.5 * ease(lt / max(0.1, dur - 0.5))            # trips done (0..2.5), one trip = up or down? one trip = up AND back
    legs = p * 2                                          # number of one-way legs (0..5)
    x_off = [-44, 44, -22, 22, 0, 0]
    for k in range(int(math.ceil(legs))):
        frac = min(1.0, legs - k)
        up = (k % 2 == 0)
        y0, y1 = (ey - 125, my + 60) if up else (my + 60, ey - 125)
        yb = y0 + (y1 - y0) * frac
        xx = ex + x_off[k]
        d.line((xx, y0, xx, yb), fill=(255, 204, 0), width=12)
    im = np.asarray(im).astype(np.float32)
    return im
def counter(fr, t, t0, dur, value, fmt, y, col=GOLD, size=150):
    v = value * ease((t - t0) / dur)
    big(fr, fmt(v), y, col, size, alpha=fade(t, t0 - 0.1, 0.2))

# ------------------------------------------------------------------ the edit (times derived from the VO)
HOOK = ("I-038290", 1592.9, 0.44, 0.42, 1.04)  # boy holding his first euro notes, Brussels, night of 31.12.2001
def hook_frame(lt, z1=1.10):
    src, t0, cx, cy, z0 = HOOK
    return past(cover_fit(clipframe(src, t0, 1.2, lt, speed=0.34), lerp(0.36, 0.26, min(1, lt / 3.6)), cy, lerp(z0, z1, min(1, lt / 3.6)))) * LOWBAND
def headline(fr):
    big(fr, "308 MILLION", 960, CREAM, 200)
    big(fr, "OVERNIGHT.", 1190, GOLD, 200)

def build_edl():
    e = []
    def add(a, b, fn, cap="on", fullm=True): e.append((a, b, fn, cap, fullm))
    # 1  hook: the boy with new notes, then a child at a cash machine, then the night street
    b1 = at(1, "brand", -0.10); c1 = at(1, "overnight", -0.15)
    add(0, b1, lambda t, lt: hook_frame(lt), cap="off")
    add(b1, c1, full("I-038290", 1606.0, 2.5, 0.55, 0.45, 1.05, 1.12))
    add(c1, L(2) - 0.05, full("I-038290", 1561.0, 2.0, 0.40, 0.5, 1.0, 1.06))
    # 2  the old money, one coin graphic per currency on the word; map; the Athens midnight clock
    cur = [("francs", 144.0), ("marks", 124.4), ("lire", 173.2), ("pesetas", 167.0), ("drachmas", 157.4)]
    ts = [L(2) - 0.05] + [at(2, w, -0.08) for w in ("German", "Italian", "Spanish", "Greek")] + [at(2, "Twelve", -0.08), at(2, "One", -0.10), L(3) - 0.05]
    for k, (w, s) in enumerate(cur):
        add(ts[k], ts[k + 1], framed("I-038837", s, 1.6, top=560, width=1000, z=1.05))
    add(ts[5], ts[6], framed("I-038837", 108.5, 2.5, top=560, width=1000))
    add(ts[6], ts[7], full("I-038629", 32.0, 3.0, 0.5, 0.40, 1.05, 1.12))
    # 3  the ECB's giant euro sign in Frankfurt at midnight, with its own words
    add(L(3) - 0.05, L(4) - 0.05, full("I-038629", 610.5, 4.5, 0.5, 0.42, 1.0, 1.08, gain=0.75))
    # 4  money counted by hand; counter of notes printed
    add(L(4) - 0.05, L(5) - 0.05, full("I-038290", 2177.0, 4.0, 0.42, 0.62, 1.15, 1.25, gain=0.55))
    # 5  to the Moon and back
    d5 = E(5) - L(5) + GAPS[5]
    add(L(5) - 0.05, L(6) - 0.05, lambda t, lt: moon_trip(t, lt, d5), fullm=False)
    # 6  first day: a Luxembourg cash machine pays out a 50 euro note
    add(L(6) - 0.05, L(7) - 0.05, full("I-038635", 222.6, 4.0, 0.58, 0.55, 1.05, 1.14, gain=0.8))
    # 7  ATM menu in euros, a finger presses
    add(L(7) - 0.05, L(8) - 0.05, full("I-038635", 218.0, 4.0, 0.42, 0.55, 1.0, 1.08, gain=0.8))
    # 8  paying in euros: cafe coins, then the cash drawer
    b8 = at(8, "half", -0.25)
    add(L(8) - 0.05, b8, full("I-038290", 1876.8, 2.5, 0.40, 0.55, 1.05, 1.12))
    add(b8, L(9) - 0.05, full("I-038290", 2112.3, 3.0, 0.45, 0.5, 1.0, 1.06))
    # 9  dual prices at a market; then old francs handed in at a bank counter
    b9 = at(9, "On", -0.10)
    add(L(9) - 0.05, b9, full("I-038837", 104.2, 3.4, 0.52, 0.5, 1.0, 1.08))
    add(b9, L(10) - 0.05, full("I-038290", 2193.0, 4.0, 0.42, 0.55, 1.05, 1.12))
    # 10 now (cyan): the euro area map
    add(L(10) - 0.05, L(11) - 0.05, framed("I-038837", 109.0, 3.0, top=560, width=1000, grade=now))
    # 11 subscribe over the Helsinki new-year crowd (~2.4 s)
    add(L(11) - 0.05, TOTAL + 0.1, full("I-038629", 168.0, 3.0, 0.5, 0.5, 1.0, 1.05, gain=0.5), cap="off")
    return e
EDL = build_edl()

def overlays(fr, t):
    if t < at(1, "brand", -0.10):
        headline(fr)
        label(fr, CREDIT, 1840, CREAM, 22, alpha=0.8)
    elif t < L(2) - 0.05:
        label(fr, "31 DEC 2001 · MIDNIGHT", 300, GOLD, 40, alpha=fade(t, at(1, "brand", -0.1)))
    elif t < L(3) - 0.05:
        if t < at(2, "Twelve", -0.08):
            label(fr, "THE OLD MONEY", 300, GOLD, 40)
        elif t < at(2, "One", -0.10):
            big(fr, "12", 190, GOLD, 220, pop_t=at(2, "Twelve", -0.08), t=t)
            label(fr, "COUNTRIES · ONE CURRENCY", 470, CREAM, 34)
        else:
            label(fr, "ATHENS · 1 JAN 2002 · 00:00", 300, GOLD, 38)
    elif t < L(4) - 0.05:
        a = fade(t, L(3) + 0.3, 0.3)
        blit(fr, text_patch("“the world’s largest", PLAYI(78), CREAM), W / 2, 150, a, "c")
        blit(fr, text_patch("ever monetary changeover”", PLAYI(78), CREAM), W / 2, 250, a, "c")
        label(fr, "EUROPEAN CENTRAL BANK", 395, GOLD, 34, alpha=fade(t, L(3) + 0.6))
        label(fr, "FRANKFURT · NEW YEAR 2002", 1700, CREAM, 26, alpha=fade(t, L(3) + 0.6))
    elif t < L(5) - 0.05:
        counter(fr, t, at(4, "almost", -0.1), 1.6, 14.89, lambda v: f"{v:.2f} BILLION" if v < 14.885 else "14.89 BILLION", 190, GOLD, 140)
        label(fr, "BANKNOTES PRINTED BY 1 JAN 2002", 420, CREAM, 32)
    elif t < L(6) - 0.05:
        d5 = E(5) - L(5) + GAPS[5]
        p = 2.5 * ease((t - L(5) + 0.05) / max(0.1, d5 - 0.5))
        blit(fr, text_patch(f"×{p:.1f}", ANTON(170), GOLD), W / 2 + 250, 600, 1, "c")
        label(fr, "MOON", 230, CREAM, 30)
        label(fr, "EARTH · MOON · EARTH", 1590, CREAM, 34)
        label(fr, "IF THE NOTES WERE LAID END TO END (ECB)", 1650, CREAM, 24)
    elif t < L(7) - 0.05:
        counter(fr, t, at(6, "6.4", -0.1), 1.2, 6.4, lambda v: f"{v:.1f} BILLION", 190, GOLD, 150)
        label(fr, "NOTES PUT OUT ON 1 JAN 2002", 420, CREAM, 32)
        label(fr, "LUXEMBOURG", 1700, CREAM, 26)
    elif t < L(8) - 0.05:
        counter(fr, t, at(7, "96", -0.1), 1.0, 96, lambda v: f"{v:.0f}%", 190, GOLD, 220)
        label(fr, "OF CASH MACHINES PAYING EUROS", 470, CREAM, 32)
        label(fr, "BY 3 JAN 2002", 525, GOLD, 32)
    elif t < L(9) - 0.05:
        big(fr, "MORE THAN HALF", 190, GOLD, 150, alpha=fade(t, at(8, "half", -0.4)), pop_t=at(8, "half", -0.4), t=t)
        label(fr, "OF CASH PAYMENTS IN EUROS", 420, CREAM, 32, alpha=fade(t, at(8, "half", -0.3)))
        label(fr, "WITHIN ONE WEEK", 300, GOLD, 40, alpha=1 - fade(t, at(8, "half", -0.4), 0.15))
    elif t < L(10) - 0.05:
        b9 = at(9, "On", -0.10)
        if t < b9:
            label(fr, "10 BELGIAN FRANCS = €0.25", 300, GOLD, 40)
            label(fr, "TWO PRICES, TWO CURRENCIES", 360, CREAM, 30)
        else:
            s = 1 + 0.5 * (1 - ease((t - b9) / 0.12))
            st = text_patch("1 MARCH 2002", ANTON(int(150 * s)), RED, shadow=False)
            a, pad, tw = st
            im = Image.fromarray(a.astype(np.uint8)).rotate(6, expand=True, resample=Image.BICUBIC)
            blit(fr, (np.asarray(im).astype(np.float32), 0, im.width), W / 2 - im.width / 2, 300 - im.height / 2, 0.95)
            label(fr, "OLD CURRENCIES: NO LONGER LEGAL TENDER", 470, CREAM, 28, alpha=fade(t, b9 + 0.3))
    elif t < L(11) - 0.05:
        n = int(round(lerp(12, 21, ease((t - L(10) - 0.2) / 1.0))))
        big(fr, f"{n}", 170, CYAN, 230)
        label(fr, "COUNTRIES USE THE EURO TODAY", 470, CYAN, 34)
        label(fr, "MAP: THE FIRST 12, 2002", 1330, CREAM, 26)
    if t >= L(11) - 0.05:
        subscribe(fr, t, L(11) - 0.05)
        label(fr, CREDIT, 1840, CREAM, 22, alpha=0.8)

def render_frame(n):
    t = n / FPS
    for a, b, fn, cap, fullm in EDL:
        if a <= t < b: break
    fr = fn(t, t - a)
    if fullm: fr = fr * FULLMASK
    overlays(fr, t)
    draw_caption(fr, t, cap)
    fr = grain(fr, n)
    return np.clip(fr, 0, 255).astype(np.uint8)

def cover_image():
    fr = hook_frame(0.0) * FULLMASK
    headline(fr)
    label(fr, CREDIT, 1840, CREAM, 22, alpha=0.8)
    return np.clip(grain(fr, 0), 0, 255).astype(np.uint8)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", default="")
    ap.add_argument("--out", default=str(OUTD / "euro_video.mp4"))
    ap.add_argument("--timing-only", action="store_true")
    a = ap.parse_args()
    cov = cover_image()
    Image.fromarray(cov).save(OUTD / "coverframe.png")
    Image.fromarray(cov).convert("RGB").save(OUTD / "cover.jpg", quality=92)
    json.dump({"T": T, "TOTAL": TOTAL, "edl": [(round(x[0], 3), round(x[1], 3)) for x in EDL]}, open(ROOT / "build/timing.json", "w"))
    # sound cues for build_audio.py: (library file, start time, gain dB[, max length s]); times are cut points
    # minus each file's lead-in (Soundza sync_ms), so the transient lands on the cut
    c2 = [at(2, w, -0.08) for w in ("German", "Italian", "Spanish", "Greek")]
    b8, b9 = at(8, "half", -0.25), at(9, "On", -0.10)
    cues = [("firework", 0.25, -20), ("boom", 0.0, -9),
            ("whoosh_short", at(1, "overnight", -0.10) - 0.23, -13),
            ("whoosh_cinematic", L(2) - 0.15, -10)] + [("whoosh_chop", t, -17) for t in c2] + [
            ("clock", at(2, "Twelve", -0.08), -13, L(3) - at(2, "Twelve", -0.08)),
            ("boom", at(2, "Twelve", -0.08), -13),
            ("riser", L(3) - 0.05 - 1.95, -15),
            ("firework", L(3) - 0.05, -13), ("cheer", L(3) + 0.15, -17),
            ("whoosh_short", L(4) - 0.28, -13), ("boom", L(4) - 0.05, -10),
            ("whoosh_cinematic", L(5) - 0.15, -10),
            ("whoosh_short", L(6) - 0.28, -14),
            ("boom", L(7) - 0.05, -12),
            ("coins", L(8) - 0.13, -9), ("whoosh_chop", b8, -17),
            ("whoosh_chop", L(9) - 0.05, -15),
            ("whoosh_short", b9 - 0.23, -15), ("stamp", b9 + 0.12 - 0.108, -6),
            ("riser", L(10) - 0.05 - 1.95, -14), ("boom", L(10) - 0.05, -10),
            ("whoosh_cinematic", L(11) - 0.15, -11)]
    json.dump({"cues": cues, "subscribe": L(11) - 0.05}, open(ROOT / "build/events.json", "w"))
    if a.timing_only: sys.exit()
    if a.stills:
        sd = OUTD / "stills"; sd.mkdir(exist_ok=True)
        for s in a.stills.split(","):
            Image.fromarray(render_frame(int(float(s) * FPS))).save(sd / f"t{float(s):06.2f}.jpg", quality=85)
        print("stills ok"); sys.exit()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-pix_fmt", "yuv420p", a.out], stdin=subprocess.PIPE)
    for n in range(NF):
        fr = cov if n == 0 else render_frame(n)
        p.stdin.write(fr.tobytes())
        if n % 150 == 0: print(f"{n}/{NF}", flush=True)
    p.stdin.close(); p.wait()
    print("video ok", NF, "frames", round(TOTAL, 2), "s")
