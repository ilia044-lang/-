#!/usr/bin/env python3
"""Era Mirror Short: "The First Movie Panic Never Happened" (1080x1920, 30 fps).
Real Lumière films (public domain, archive.org copies), the 1896 Brispot poster,
code-drawn type. Frames are composed in numpy/PIL and piped to ffmpeg.
Usage: python3 build/gen_lumiere.py [--from S --to S] [--stills t1,t2,...]
Needs: assets/audio/vo/lu_NN.wav (tts_chatterbox.py) and build/words.json (align.py)."""
import json, subprocess, wave, sys, math, argparse
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
W, H, FPS = 1080, 1920, 30
VID, IMGD, FD = ROOT / "assets/video", ROOT / "assets/images", ROOT / "assets/fonts"
OUTD = ROOT / "out"; OUTD.mkdir(exist_ok=True)
CREAM, AMBER, RED, CYAN, INK = (242, 236, 221), (214, 150, 66), (232, 65, 44), (110, 210, 235), (14, 15, 18)

def fnt(name, size): return ImageFont.truetype(str(FD / name), size)
ANTON = lambda s: fnt("Anton-Regular.ttf", s)
PLAY = lambda s: fnt("PlayfairDisplay.ttf", s)
PLAYI = lambda s: fnt("PlayfairDisplay-Italic.ttf", s)
MONO = lambda s: fnt("IBMPlexMono-Bold.ttf", s)
MONOR = lambda s: fnt("IBMPlexMono-Regular.ttf", s)

# ------------------------------------------------------------------ timing from the VO
LEAD = 0.12
GAPS = {1: 0.30, 2: 0.22, 3: 0.18, 4: 0.20, 5: 0.28, 6: 0.30, 7: 0.22, 8: 0.30, 9: 0.35}
lines = json.load(open(ROOT / "script/script.json"))["scenes"][0]["lines"]
words = json.load(open(ROOT / "build/words.json"))
def wdur(p):
    with wave.open(str(p)) as w: return w.getnframes() / w.getframerate()
T, t = [], LEAD
for i in range(1, len(lines) + 1):
    d = wdur(ROOT / f"assets/audio/vo/lu_{i:02d}.wav")
    T.append((t, t + d)); t += d + GAPS.get(i, 0.2)
END_TAIL = 0.55
TOTAL = T[-1][1] + END_TAIL
NF = int(round(TOTAL * FPS))
L = lambda i: T[i - 1][0]
E = lambda i: T[i - 1][1]
def wt(i, k, edge=0):
    """absolute time of word k (0-based, negative ok) in line i"""
    w = words[f"lu_{i:02d}"][k]
    return L(i) + w[1 + edge]
def find(i, word, nth=0):
    norm = lambda x: x.lower().strip(".,'’“”")
    ks = [k for k, w in enumerate(words[f"lu_{i:02d}"]) if norm(w[0]) == word.lower()]
    if len(ks) <= nth: ks = [k for k, w in enumerate(words[f"lu_{i:02d}"]) if norm(w[0]).startswith(word.lower())]
    return ks[nth]

# ------------------------------------------------------------------ sources
CROPS = {"train": "1320:990:300:46", "sortie": "372:278:6:5", "forgerons": "620:464:10:8",
         "arroseur": "624:468:8:6", "peche": "890:668:27:26"}
FILES = {"train": "train.mkv", "sortie": "sortie.mp4", "forgerons": "forgerons.mp4", "arroseur": "arroseur.mp4", "peche": "peche.mp4"}
_dec = {}
def decode(src, t0, dur, speed=1.0):
    key = (src, t0, dur, speed)
    if key in _dec: return _dec[key]
    cw, ch = [int(x) for x in CROPS[src].split(":")[:2]]
    vf = f"crop={CROPS[src]},setpts=(PTS-STARTPTS)/{speed},fps={FPS},format=gray"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0}", "-t", f"{dur + 0.2}", "-i", str(VID / FILES[src]),
                          "-vf", vf, "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, ch, cw)
    _dec[key] = a
    return a
def clipframe(src, t0, dur, speed, lt):
    a = decode(src, t0, dur, speed)
    return a[min(len(a) - 1, max(0, int(lt * FPS)))]

POSTER = np.asarray(Image.open(IMGD / "brispot.jpg").convert("RGB")).astype(np.float32)
# The Indianapolis Journal, 13 Dec 1896, p. 14 (Library of Congress, Chronicling America; public domain): column crop
PRESS = Image.open(IMGD / "indianapolis_journal_1896-12-13_p14.jpg").convert("L").crop((215, 150, 1400, 850))

# ------------------------------------------------------------------ grading
def duo(g, lo=(16, 13, 10), hi=(246, 232, 205), gamma=1.0, gain=1.0):
    """grey -> warm duotone (amber = the past)"""
    x = np.clip(g.astype(np.float32) / 255.0 * gain, 0, 1) ** gamma
    lo, hi = np.array(lo, np.float32), np.array(hi, np.float32)
    return lo + x[..., None] * (hi - lo)
def duo_now(g): return duo(g, lo=(4, 14, 20), hi=(190, 236, 248))

rng = np.random.default_rng(3)
GRAIN = [rng.normal(0, 5.0, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]
def grain(fr, n):
    g = GRAIN[n % 6]
    g = np.repeat(np.repeat(g, 2, 0), 2, 1)
    return fr + g[..., None]

yy = np.linspace(0, 1, H)[:, None, None]
TOPBAND = (1 - 0.72 * np.clip(1 - yy / 0.36, 0, 1) ** 1.3)          # dark under titles (rule 18)
CAPBAND = (1 - 0.55 * np.exp(-((yy - 0.745) / 0.085) ** 2))          # soft band behind captions
FULLMASK = (TOPBAND * CAPBAND).astype(np.float32)

def cover_fit(img, cx, cy, zoom=1.0):
    """crop a HxW region from a 2D/3D array (cover fit), centred at fractional (cx, cy)"""
    ih, iw = img.shape[:2]
    s = max(W / iw, H / ih) * zoom
    cw, ch = W / s, H / s
    cw, ch = min(cw, iw), min(ch, ih)
    x0 = max(0.0, min(cx * iw - cw / 2, iw - cw)); y0 = max(0.0, min(cy * ih - ch / 2, ih - ch))
    pil = Image.fromarray(img.astype(np.uint8))
    return np.asarray(pil.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))).astype(np.float32)

def framed(g, top=560, width=1000, now=False, bg=None):
    """film framed like a projection, on a blurred dark copy of itself"""
    gh, gw = g.shape
    small = Image.fromarray(g).resize((W // 8, H // 8), Image.BILINEAR, box=_cover_box(gw, gh))
    small = small.filter(ImageFilter.GaussianBlur(3))
    back = np.asarray(small.resize((W, H), Image.BILINEAR)).astype(np.float32) * 0.30
    fr = (duo_now if now else duo)(back)
    hh = int(round(width * gh / gw))
    film = np.asarray(Image.fromarray(g).resize((width, hh), Image.BICUBIC))
    x0 = (W - width) // 2
    sh = 18  # shadow
    fr[top - sh // 2: top + hh + sh, x0 - sh // 2: x0 + width + sh // 2] *= 0.45
    fr[top:top + hh, x0:x0 + width] = (duo_now if now else duo)(film)
    return fr, (x0, top, width, hh)
def _cover_box(gw, gh):
    s = max(W / gw, H / gh); cw, ch = W / s, H / s
    cw, ch = min(cw, gw), min(ch, gh)
    return (max(0.0, (gw - cw) / 2), max(0.0, (gh - ch) / 2), min(gw, (gw + cw) / 2), min(gh, (gh + ch) / 2))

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
    for i in range(1, len(lines)):           # no captions on the subscribe line (the pill says it)
        ws = words[f"lu_{i:02d}"]; cur = []
        for k, (w, a, b) in enumerate(ws):
            cur.append((w, a, b))
            brk = w.endswith((".", ",", "?")) or len(cur) >= 3 or (len(" ".join(x[0] for x in cur)) > 15)
            if brk or k == len(ws) - 1:
                out.append((L(i) + cur[0][1], L(i) + cur[-1][2], [x[0] for x in cur])); cur = []
    # hold each chunk until the next one (or a short tail)
    res = []
    for j, (a, b, ws) in enumerate(out):
        nxt = out[j + 1][0] if j + 1 < len(out) else b + 0.4
        res.append((a, min(nxt, b + 0.5), ws))
    return res
CAPS = caption_chunks()
HOT = {"1895": AMBER, "1895.": AMBER, "1895,": AMBER, "1896.": AMBER, "1896,": AMBER, "1896": AMBER, "28,": AMBER,
       "ten": AMBER, "Nothing.": RED, "never": RED, "train.": RED, "No": RED, "century,": AMBER}
def draw_caption(fr, t, mode):
    if mode == "off": return
    for a, b, ws in CAPS:
        if a <= t < b:
            if [w.lower() for w in ws] in (['nothing.'], ['no', 'train.']): return
            f = ANTON(92)
            parts = [text_patch(w.upper(), f, HOT.get(w, CREAM), stroke=5) for w in ws]
            space = 26
            total = sum(p[2] for p in parts) + space * (len(parts) - 1)
            x = (W - total) / 2
            pop = 1.0
            y = CAP_Y + (1 - ease((t - a) / 0.09)) * 14
            for p in parts:
                blit(fr, p, x, y, pop); x += p[2] + space
            return

# ------------------------------------------------------------------ shots
def train_cx(st):
    """horizontal centre (fraction of the cropped frame) that keeps the locomotive in a 9:16 window"""
    keys = [(0, 0.80), (6, 0.78), (8, 0.74), (9, 0.66), (10, 0.58), (10.8, 0.48), (11.5, 0.36), (12.5, 0.30), (14, 0.36), (50, 0.5)]
    for (a, ca), (b, cb) in zip(keys, keys[1:]):
        if a <= st <= b: return lerp(ca, cb, (st - a) / (b - a))
    return 0.5

def train_full(t0src, dur, speed, lt, zoom0=1.0, zoom1=1.06, gain=1.0, cy=0.5):
    g = clipframe("train", t0src, dur, speed, lt)
    st = t0src + lt * speed
    fr = cover_fit(g, train_cx(st), cy, lerp(zoom0, zoom1, lt / max(0.01, dur / speed)))
    return duo(fr[..., 0] if fr.ndim == 3 else fr, gain=gain)

def poster(cx, cy, zoom, dim=1.0):
    fr = cover_fit(POSTER, cx, cy, zoom)
    g = fr.mean(axis=2)
    warm = 0.55 * fr + 0.45 * duo(g)  # keep a little of the lithograph colour, pulled toward the film grade
    return warm * dim

def label(fr, txt, y, col=AMBER, size=34, x=None, alpha=1.0, anchor="c"):
    blit(fr, text_patch(txt, MONO(size), col, spacing=3), W / 2 if x is None else x, y, alpha, anchor)

def headline_hook(fr, alpha=1.0):
    blit(fr, text_patch("IT NEVER", ANTON(210), CREAM, stroke=0), W / 2, 150, alpha, "c")
    blit(fr, text_patch("HAPPENED.", ANTON(210), RED, stroke=0), W / 2, 395, alpha, "c")

PROGRAM = ["Workers Leaving the Factory", "Horse Trick Riders", "Fishing for Goldfish", "The Photographers' Congress",
           "The Blacksmiths", "The Gardener", "Baby's Breakfast", "Jumping Onto the Blanket", "Cordeliers Square, Lyon", "The Sea"]
def program_card(t, t_in, stamp_t=None, all_on=False):
    fr = np.zeros((H, W, 3), np.float32) + np.array((24, 20, 15), np.float32)
    fr = grain(fr, int(t * FPS) // 2)
    label(fr, "GRAND CAFÉ · 14 BD DES CAPUCINES · PARIS", 250, CREAM, 30)
    label(fr, "28 DECEMBER 1895 · THE PROGRAM", 305, AMBER, 34)
    rect(fr, 120, 380, 960, 383, AMBER, 0.6)
    for k, name in enumerate(PROGRAM):
        ti = t_in + k * 0.11
        a = 1.0 if all_on else fade(t, ti, 0.18)
        y = 430 + k * 92 + (1 - a) * 18
        blit(fr, text_patch(f"{k + 1:02d}", MONO(36), AMBER), 130, y + 12, a)
        blit(fr, text_patch(name, PLAY(50), CREAM), 220, y, a)
    rect(fr, 120, 1365, 960, 1368, AMBER, 0.6)
    if stamp_t is not None and t >= stamp_t:
        s = 1.0 + 0.6 * (1 - ease((t - stamp_t) / 0.12))
        st = text_patch("NO TRAIN", ANTON(int(190 * s)), RED, shadow=False)
        a, pad, tw = st
        im = Image.fromarray(a.astype(np.uint8)).rotate(8, expand=True, resample=Image.BICUBIC)
        blit(fr, (np.asarray(im).astype(np.float32), 0, im.width), W / 2 - im.width / 2, 860 - im.height / 2, 0.92)
    return fr

def press(t, lt, t_hi):
    fr = np.zeros((H, W, 3), np.float32) + np.array((22, 19, 14), np.float32)
    z = 1.0 + 0.05 * min(1, lt / 3)
    w = int(1000 * z); hh = int(PRESS.height * w / PRESS.width)
    img = np.asarray(PRESS.resize((w, hh), Image.BICUBIC)).astype(np.float32)
    x0, y0 = (W - w) // 2, 690 - (hh - int(PRESS.height * 1000 / PRESS.width)) // 2
    fr[y0 - 14:y0 + hh + 14, x0 - 14:x0 + w + 14] *= 0.4
    fr[y0:y0 + hh, x0:x0 + w] = duo(img, lo=(28, 24, 18), hi=(238, 228, 206))
    a = fade(t, t_hi, 0.25)
    if a > 0:  # amber marker under "to amaze and delight the audience every"
        sy = hh / PRESS.height
        r0, r1 = y0 + int((470 - 150) * sy), y0 + int((540 - 150) * sy)
        c0, c1 = x0 + int(20 * sy), x0 + int((20 + 960 * ease((t - t_hi) / 0.5)) * sy)
        reg = fr[r0:r1, c0:c1]
        fr[r0:r1, c0:c1] = reg * (1 - 0.55 * a) + reg * np.array(AMBER, np.float32) / 255 * 1.25 * 0.55 * a
    label(fr, "THE INDIANAPOLIS JOURNAL · 13 DEC 1896", y0 + hh + 34, AMBER, 28)
    return fr

def checklist(fr, t, items):
    for k, (txt, t0) in enumerate(items):
        a = fade(t, t0, 0.15)
        if a <= 0: continue
        y = 330 + k * 110
        rect(fr, 90, y - 10, 990, y + 80, (10, 9, 8), 0.72 * a)
        blit(fr, text_patch(txt, MONO(44), CREAM, spacing=2), 120, y + 6, a)
        blit(fr, text_patch("NO RECORD", MONO(40), RED, spacing=2), 960, y + 8, fade(t, t0 + 0.25, 0.12), "r")

QUOTE = ["“…the", "locomotive", "appears", "small", "at", "first,", "then", "immense,", "as", "if", "it", "were", "going", "to", "crush", "the", "audience.”"]
def quote(fr, t, t_show, t_amber=None, t_drop=None):
    f = PLAYI(70); sp = 22; x0, y, maxw = 90, 240, 900
    d0 = ImageDraw.Draw(Image.new("RGB", (4, 4)))
    x = x0; row = 0
    for k, w in enumerate(QUOTE):
        wd = d0.textlength(w, font=f)
        if x + wd > x0 + maxw: x = x0; row += 1
        is_asif = k in (8, 9)
        col = AMBER if (is_asif and t_amber is not None and t >= t_amber) else CREAM
        a = fade(t, t_show + k * 0.05, 0.2)
        dy = 0
        if is_asif and t_drop is not None and t >= t_drop:
            p = ease((t - t_drop) / 0.9); a *= 1 - p; dy = 160 * p * p
            col = RED
        blit(fr, text_patch(w, f, col), x, y + row * 96 + dy, a)
        x += wd + sp
    label(fr, "FÉLIX REGNAULT · L'ILLUSTRATION · 30 MAY 1896", y + (row + 1) * 96 + 30, AMBER, 28, alpha=fade(t, t_show + 0.6, 0.3))

def phone(fr, box, t, t0):
    x0, y0, w, h = box
    for k in range(4):  # cyan rounded frame (generic player, no brand)
        rect(fr, x0 - 12 + k, y0 - 12 + k, x0 + w + 12 - k, y0 - 9 + k, CYAN, 0.9)
        rect(fr, x0 - 12 + k, y0 + h + 9 - k, x0 + w + 12 - k, y0 + h + 12 - k, CYAN, 0.9)
    rect(fr, x0 - 12, y0 - 12, x0 - 8, y0 + h + 12, CYAN, 0.9); rect(fr, x0 + w + 8, y0 - 12, x0 + w + 12, y0 + h + 12, CYAN, 0.9)
    p = min(1, (t - t0) / 3.0)
    rect(fr, x0, y0 + h - 10, x0 + w, y0 + h - 4, (40, 60, 70), 0.9)
    rect(fr, x0, y0 + h - 10, x0 + w * p, y0 + h - 4, CYAN, 1.0)

def subscribe(fr, t, t0):
    a = fade(t, t0, 0.2)
    s = 1 + 0.08 * (1 - ease((t - t0) / 0.25))
    pw, ph = 640 * s, 140 * s
    rect(fr, W / 2 - pw / 2, 880 - ph / 2, W / 2 + pw / 2, 880 + ph / 2, RED, a)
    blit(fr, text_patch("SUBSCRIBE", ANTON(int(96 * s)), (255, 255, 255), shadow=False), W / 2, 880 - 74 * s, a, "c")
    blit(fr, text_patch("FOR MORE HISTORY", MONO(40), CREAM, spacing=4), W / 2, 990, fade(t, t0 + 0.15, 0.2), "c")
    blit(fr, text_patch("ERA MIRROR", PLAY(52), AMBER), W / 2, 1090, fade(t, t0 + 0.3, 0.2), "c")

# ------------------------------------------------------------------ the edit (times derived from the VO)
HOOK = (10.8, 1.75, 0.42)
def build_edl():
    e = []
    def add(a, b, fn, cap="on", full=False): e.append((a, b, fn, cap, full))
    # 1  hook: locomotive coming at us, headline = cover
    add(0, L(2) - 0.05, lambda t, lt: train_full(*HOOK, lt, 1.08, 1.24, cy=0.42), full=True)
    # 2  the story: whole approach, then the poster crowd at the door
    a2 = wt(2, find(2, "audience")) - 0.12
    add(L(2) - 0.05, a2, lambda t, lt: train_full(6.2, 6.0, 1.15, lt, 1.0, 1.04), full=True)
    add(a2, L(3) - 0.10, lambda t, lt: poster(0.30, lerp(0.58, 0.55, lt / 2), lerp(1.55, 1.70, lt / 2.5)), full=True)
    # 3  the real date and room: Cinématographe, then the ten-film program
    a3 = wt(3, find(3, "showed")) - 0.05
    add(L(3) - 0.10, a3, lambda t, lt: poster(0.62, 0.30, lerp(1.0, 1.07, lt / 3), 0.9), full=True)
    t_prog = a3
    add(a3, L(4) - 0.08, lambda t, lt: program_card(t, t_prog + 0.15), cap="on")
    # 4  three of the ten films (framed, J-cut on the words)
    a4b = wt(4, find(4, "Blacksmiths")) - 0.08
    a4c = wt(4, find(4, "gardener")) - 0.12
    add(L(4) - 0.08, a4b, lambda t, lt: framed(clipframe("sortie", 4.0, 4.0, 1.0, lt))[0])
    add(a4b, a4c, lambda t, lt: framed(clipframe("forgerons", 27.0, 4.0, 1.0, lt))[0])
    add(a4c, L(5) - 0.06, lambda t, lt: framed(clipframe("arroseur", 17.3, 4.0, 1.0, lt))[0])
    # 5  "No train." stamp on the program; then the train film, framed, January 1896
    a5 = wt(5, find(5, "It")) - 0.10
    t_stamp = L(5) + 0.05
    add(L(5) - 0.06, a5, lambda t, lt: program_card(t, 0, stamp_t=t_stamp, all_on=True))
    add(a5, L(6) - 0.05, lambda t, lt: framed(clipframe("train", 7.5, 5.0, 1.0, lt))[0])
    # 6  Loiperdinger looks: poster policeman, checklist of empty archives, NOTHING
    c_pol = wt(6, find(6, "Police")); c_news = wt(6, find(6, "Newspapers")); c_let = wt(6, find(6, "letters")) - 0.25
    c_not = wt(6, find(6, "Nothing")) - 0.05
    add(L(6) - 0.05, c_pol - 0.15, lambda t, lt: poster(0.66, lerp(0.86, 0.82, lt / 3), lerp(1.55, 1.68, lt / 3), 0.85), full=True)
    add(c_pol - 0.15, c_news - 0.12, lambda t, lt: poster(0.42, lerp(0.74, 0.72, lt / 2), lerp(2.05, 2.15, lt / 2), 0.55), full=True)
    add(c_news - 0.12, c_not, lambda t, lt: press(t, lt, c_news + 0.35))
    add(c_not, L(7) - 0.05, lambda t, lt: poster(0.42, 0.70, 2.25, 0.30), full=True)
    # 7-8  the phrase over the locomotive, slowed; "as if" drops away while the clip is retold, harder each time
    add(L(7) - 0.05, L(8) - 0.05, lambda t, lt: train_full(8.6, 3.6, 0.42, lt, 1.0, 1.08, gain=0.62), full=True)
    d8 = E(8) - L(8) + GAPS[8]
    def retell(t, lt):
        n = int(lt / (d8 / 3)); llt = lt - n * d8 / 3
        g = clipframe("train", 9.4, 2.2, 1.0, llt)
        fr = cover_fit(g, train_cx(9.4 + llt), 0.5, 1.0 + 0.06 * n)
        x = fr[..., 0] if fr.ndim == 3 else fr
        x = np.clip((x - 128) * (1 + 0.35 * n) + 128, 0, 255)
        return duo(x, gain=0.62)
    add(L(8) - 0.05, L(9) - 0.05, retell, full=True)
    # 9  now (cyan) vs 1895 (amber): a clip in a player, a father and baby laughing, the poster crowd + counter
    b9 = wt(9, find(9, "The")) - 0.10; c9 = wt(9, find(9, "We", 1)) - 0.10
    add(L(9) - 0.05, b9, lambda t, lt: framed(clipframe("train", 9.0, 3.5, 1.0, lt), top=600, width=900, now=True)[0])
    add(b9, c9, lambda t, lt: framed(clipframe("peche", 30.0, 4.0, 1.0, lt))[0])
    add(c9, L(10) - 0.05, lambda t, lt: poster(0.5, lerp(0.62, 0.52, lt / 4), lerp(1.55, 1.05, ease(lt / 4)), 0.9), full=True)
    # 10 subscribe ending (~2.3 s)
    add(L(10) - 0.05, TOTAL + 0.1, lambda t, lt: duo(cover_fit(clipframe("train", 30.0, 3.0, 1.0, lt), 0.55, 0.5, 1.0), gain=0.5), cap="off", full=True)
    return e
EDL = build_edl()

def overlays(fr, t):
    """titles and labels on top of the shot, by time"""
    if t < L(2) - 0.05:
        headline_hook(fr)
        label(fr, "ARRIVAL OF A TRAIN · LUMIÈRE", 1700, CREAM, 28, alpha=fade(t, 0.6))
    elif t < wt(2, find(2, "audience")) - 0.12:
        label(fr, "PARIS · 1895 · THE STORY", 300, AMBER, 40, alpha=fade(t, L(2)))
    elif t < L(3) - 0.10:
        label(fr, "POSTER, 1896 · HENRI BRISPOT", 300, AMBER, 36)
    elif t < wt(3, find(3, "showed")) - 0.05:
        rect(fr, 0, 760, W, 1080, (14, 12, 10), 0.55 * fade(t, L(3)))
        blit(fr, text_patch("28 DEC 1895", ANTON(150), CREAM), W / 2, 790, fade(t, L(3)), "c")
        label(fr, "LUMIÈRE · GRAND CAFÉ, PARIS", 1010, AMBER, 34, alpha=fade(t, L(3) + 0.2))
    elif L(4) - 0.08 <= t < L(5) - 0.06:
        a4b = wt(4, find(4, "Blacksmiths")) - 0.08; a4c = wt(4, find(4, "gardener")) - 0.12
        lab = ("NO. 01 · WORKERS LEAVING THE FACTORY" if t < a4b else "NO. 05 · THE BLACKSMITHS" if t < a4c else "NO. 06 · THE GARDENER")
        label(fr, lab, 470, AMBER, 32)
        blit(fr, text_patch("ON THE PROGRAM", PLAY(76), CREAM), W / 2, 300, 1, "c")
    elif wt(5, find(5, "It")) - 0.10 <= t < L(6) - 0.05:
        blit(fr, text_patch("JANUARY 1896", ANTON(140), CREAM), W / 2, 250, fade(t, wt(5, find(5, "January")) - 0.1), "c")
        label(fr, "THE TRAIN FILM FIRST APPEARS", 470, AMBER, 32, alpha=fade(t, wt(5, find(5, "It"))))
    elif L(6) - 0.05 <= t < L(7) - 0.05:
        c_pol = wt(6, find(6, "Police")); c_news = wt(6, find(6, "Newspapers")); c_let = wt(6, find(6, "letters")) - 0.25
        c_not = wt(6, find(6, "Nothing")) - 0.05
        if t < c_pol - 0.15:
            a = fade(t, L(6) + 0.3)
            blit(fr, text_patch("MARTIN LOIPERDINGER", PLAY(70), CREAM), W / 2, 230, a, "c")
            label(fr, "FILM HISTORIAN · STUDY PUBLISHED 2004", 345, AMBER, 30, alpha=a)
        elif t < c_not:
            checklist(fr, t, [("POLICE FILES", c_pol), ("NEWSPAPERS", c_news), ("LUMIÈRE LETTERS", c_let)])
        else:
            s = 1 + 0.25 * (1 - ease((t - c_not) / 0.15))
            blit(fr, text_patch("NOTHING.", ANTON(int(220 * s)), RED), W / 2, 700 - 60 * s, 1, "c")
    elif L(7) - 0.05 <= t < L(9) - 0.05:
        t_show = wt(7, find(7, "as")) - 0.9
        quote(fr, t, t_show, t_amber=L(8) - 0.05, t_drop=wt(8, find(8, "falls")) - 0.35)
        if t < t_show:
            label(fr, "WHAT HE FOUND: ONE PHRASE", 300, AMBER, 36, alpha=fade(t, L(7)))
    elif L(9) - 0.05 <= t < L(10) - 0.05:
        b9 = wt(9, find(9, "The")) - 0.10; c9 = wt(9, find(9, "We", 1)) - 0.10
        if t < b9:
            blit(fr, text_patch("NOW", ANTON(150), CYAN), W / 2, 260, 1, "c")
            label(fr, "FAKE VIDEOS · REAL WORRY", 470, CYAN, 32)
        elif t < c9:
            blit(fr, text_patch("1895", ANTON(150), AMBER), W / 2, 260, 1, "c")
            label(fr, "THE FIRST AUDIENCES · NOT FOOLED", 470, AMBER, 32)
        else:
            yr = int(lerp(1896, 2026, ease((t - c9) / max(0.5, L(10) - c9 - 0.4))))
            blit(fr, text_patch(f"1896 → {yr}", ANTON(130), CREAM), W / 2, 230, 1, "c")
            label(fr, "THE STORY WE BELIEVED", 420, AMBER, 34)
    if t >= L(10) - 0.05:
        subscribe(fr, t, L(10) - 0.05)

def render_frame(n):
    t = n / FPS
    for a, b, fn, cap, full in EDL:
        if a <= t < b: break
    fr = fn(t, t - a)
    if full: fr = fr * FULLMASK
    if t < L(9) - 0.05 and not (L(9) - 0.05 <= t):
        pass
    # phone frame on the "now" shot
    b9 = wt(9, find(9, "The")) - 0.10
    if L(9) - 0.05 <= t < b9:
        box = (90, 600, 900, int(900 * 990 / 1320)); phone(fr, box, t, L(9) - 0.05)
    overlays(fr, t)
    draw_caption(fr, t, cap)
    flick = 1.0 + 0.012 * math.sin(n * 2.1) + 0.008 * math.sin(n * 0.37)
    fr = grain(fr * flick, n)
    return np.clip(fr, 0, 255).astype(np.uint8)

def cover_image():
    """the coverframe: locomotive filling the frame + max 3 words, one strong colour"""
    fr = train_full(*HOOK, 0.0, 1.08, 1.24, cy=0.42) * FULLMASK
    headline_hook(fr)
    return np.clip(grain(fr, 0), 0, 255).astype(np.uint8)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", default="")
    ap.add_argument("--out", default=str(OUTD / "lumiere_video.mp4"))
    ap.add_argument("--timing-only", action="store_true")
    a = ap.parse_args()
    cov = cover_image()
    Image.fromarray(cov).save(OUTD / "coverframe.png")
    Image.fromarray(cov).convert("RGB").save(OUTD / "cover.jpg", quality=92)
    if a.stills:
        sd = OUTD / "stills"; sd.mkdir(exist_ok=True)
        for s in a.stills.split(","):
            Image.fromarray(render_frame(int(float(s) * FPS))).save(sd / f"t{float(s):06.2f}.jpg", quality=85)
        print("stills ok"); sys.exit()
    json.dump({"T": T, "TOTAL": TOTAL, "edl": [(round(x[0], 3), round(x[1], 3)) for x in EDL]}, open(ROOT / "build/timing.json", "w"))
    json.dump({"stamp": L(5) + 0.05, "nothing": wt(6, find(6, "Nothing")) - 0.05, "program": wt(3, find(3, "showed")) - 0.05,
               "drop": wt(8, find(8, "falls")) - 0.35, "subscribe": L(10) - 0.05}, open(ROOT / "build/events.json", "w"))
    if "--timing-only" in sys.argv: sys.exit()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", a.out], stdin=subprocess.PIPE)
    for n in range(NF):
        fr = cov if n == 0 else render_frame(n)
        p.stdin.write(fr.tobytes())
        if n % 150 == 0: print(f"{n}/{NF}", flush=True)
    p.stdin.close(); p.wait()
    print("video ok", NF, "frames", round(TOTAL, 2), "s")
