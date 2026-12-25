"""Market Mind Short (1080x1920): Weekly Brief Dec 25, 2026. The 331-0 chip export bill, chip stocks, Trump has not signed.
Usage: python3 chip.py report | voice | preview <t> out.png | render | audio | cover
Data: Yahoo Finance daily closes (hist.json via fetch.py)."""
import os, sys, json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); AI = os.path.join(HERE, "..", "ai"); sys.path.insert(0, AI)
from engine import font, text_size, head3d_img, pill_img, _cap_chunk_img, parse_cap, scaled, paste_with_shadow, alpha_paste, \
    rrect, back, prog, eo, eio, clamp, lerp, mix, HONEY, INK, RED, GREEN, BLUE, FPS

VW, VH = 1080, 1920
NAVY = (10, 14, 26); PANEL = (17, 23, 38); GRID = (40, 50, 72); MUTED = (150, 160, 182); WHITE = (245, 246, 250)


# ================= DATA (Yahoo daily closes, hist.json via fetch.py) =================
GOLD = (236, 190, 92); XRED = (232, 70, 70)
HI = json.load(open(os.path.join(HERE, "hist.json")))
def close_on(sym, d): return [c for dd, c in HI[sym] if dd == d][0]
MON, TUE, WED = "2026-12-21", "2026-12-22", "2026-12-23"
def ch(sym, d0, d1): return (close_on(sym, d1) / close_on(sym, d0) - 1) * 100
NV_TUE, NV_WED = ch("NVDA", MON, TUE), ch("NVDA", TUE, WED)
CD_TUE, CD_WED = ch("CDNS", MON, TUE), ch("CDNS", TUE, WED)
KL_TUE, KL_WED = ch("KLAC", MON, TUE), ch("KLAC", TUE, WED)
NV_BACK = (close_on("NVDA", WED) - close_on("NVDA", TUE)) / (close_on("NVDA", MON) - close_on("NVDA", TUE)) * 100
assert round(NV_TUE, 1) == -4.6 and round(NV_WED, 1) == 4.4 and round(CD_TUE, 1) == -13.9 and abs(CD_WED) < 0.5
assert NV_BACK > 85                                                    # "won back almost all of it" (90%)
ASOF_LINE = "PRICES: DEC 23, 2026 CLOSE · BILL STATUS: DEC 25"
DISCLAIMER = "EDUCATIONAL, NOT FINANCIAL ADVICE"; CAPW = 4; CAPSIZE = 66

def report():
    print(f"NVDA Tue {NV_TUE:+.2f}% Wed {NV_WED:+.2f}% (won back {NV_BACK:.0f}%) | CDNS Tue {CD_TUE:+.2f}% Wed {CD_WED:+.2f}% | KLAC Tue {KL_TUE:+.2f}% Wed {KL_WED:+.2f}%")

CAPFIX = [("Three hundred thirty-one to zero", "331 to 0"), ("four point six percent", "4.6%"), ("almost fourteen percent", "almost 14%"),
          ("two thousand eight", "2008"), ("four point four percent", "4.4%"), ("thirty percent", "30%")]

# ================= SCRIPT (from the channel session's script, approved by Ilia Dec 24; changes listed in UPLOAD.md) =================
LINES = [
 (0, "Three hundred thirty-one to zero. Not one member of Congress voted no.", None),
 (1, "Monday, the House sent Trump a bill that blocks top AI chips from China, and tightens rules on the machines that make them.", "THE {CHIP BILL}"),
 (2, "Tuesday, chip stocks paid. Nvidia fell four point six percent.", "TUESDAY: {SELL-OFF}"),
 (2, "Cadence, the software chips are designed on, lost almost fourteen percent. Its worst day since two thousand eight.", "CADENCE {−13.9%}"),
 (3, "Wednesday, Nvidia won back almost all of it. Cadence didn't.", "WEDNESDAY: {SPLIT}"),
 (4, "Why? Nvidia's forecast already assumes zero China data center sales.", "NVIDIA'S CHINA FORECAST: {$0}"),
 (4, "Toolmaker KLA gets about thirty percent of its revenue from China.", "KLA: {~30%} FROM CHINA"),
 (5, "The twist: Trump warned it could cause a large-scale trade war. Then he flipped.", "THEN HE {FLIPPED}"),
 (5, "On Christmas Eve he said, I won't veto it. We can live with it.", "HE'LL {SIGN} IT"),
 (6, "Would you sign it? Tell me below. Not financial advice.", "WOULD YOU {SIGN} IT?"),
 (6, "The full week is in Saturday's Market Week.", "WOULD YOU {SIGN} IT?"),
 (7, "Subscribe so you catch it.", None),
]
SRC = {1: "CNBC · TECH TIMES · CHIP DISPATCH (DEC 21-23)", 2: "YAHOO FINANCE · DAILY CLOSES", 3: "YAHOO FINANCE · DAILY CLOSES",
       4: "NVIDIA Q3 FY27 OUTLOOK (NOV 2026) · KLA FY2026 10-K", 5: "NBC VIA UPI · ABC NEWS (DEC 24) · WSJ VIA CNBC", 6: None}
PH_DIR = os.path.join(HERE, "photos")
PHOTOS = {0: ("capitol.jpg", "PHOTO: MARTIN FALBISONER · CC BY-SA 3.0", 0.55), 1: ("capitol.jpg", "PHOTO: MARTIN FALBISONER · CC BY-SA 3.0", 0.74),
          2: ("nasdaq.jpg", "PHOTO: NIELSONCAETANOSALMERON · CC BY 4.0", 0.76), 3: ("wallst.jpg", "PHOTO: AJAY SURESH · CC BY 4.0", 0.78),
          4: ("dc.jpg", "PHOTO: SWILSONMC · CC BY-SA 3.0", 0.76), 5: ("capitol.jpg", "PHOTO: MARTIN FALBISONER · CC BY-SA 3.0", 0.80),
          6: ("capitol.jpg", "PHOTO: MARTIN FALBISONER · CC BY-SA 3.0", 0.70)}
COVER_OPT = os.environ.get("COVER", "K1")
FINAL = "chip_vote_331_0_dec25_short.mp4"; COVER = f"cover_chip_{COVER_OPT}.png"
SUB_PILL = "SUBSCRIBE"

OUT = os.path.join(HERE, "build"); os.makedirs(OUT, exist_ok=True)
GAP = 0.18; FIRST = 0.12; TAIL = 1.4
def say(x): return x

def voice():
    sys.path.insert(0, "/root/.claude/plugins/synced/4bbde522-2b2a-4e75-b3f8-94c689943c66_42285a9a-13d4-4633-a317-bc2a2f726c55/trading-tiktok-video/skills/trading-tiktok-video/scripts")
    import vidlib; vidlib.SK = os.path.join(AI, "..", "kokoro")
    res = vidlib.tts([say(t) for _, t, _ in LINES], prefix="k", voice="am_michael", speed=1.25, outdir=OUT)
    t = FIRST; segs = []
    for (sc, txt, hd), (p, d) in zip(LINES, res):
        segs.append(dict(t0=t, dur=d, wav=p, scene=sc)); t += d + GAP
    end = t - GAP + (0.45 if LINES[-1][2] is None else TAIL)
    json.dump(dict(segs=segs, end=end), open(os.path.join(OUT, "timeline.json"), "w"), indent=1)
    print("END", round(end, 1))

TL = json.load(open(os.path.join(OUT, "timeline.json"))) if os.path.exists(os.path.join(OUT, "timeline.json")) else None
if TL:
    for _s, _l in zip(TL["segs"], LINES): _s["scene"] = _l[0]       # scene map follows LINES (voice unchanged)
def seg_at(t):
    j = 0
    for i, s in enumerate(TL["segs"]):
        if t >= s["t0"] - (GAP if i else 99): j = i
    return j
def scene_start(sc):
    return min(s["t0"] for s in TL["segs"] if s["scene"] == sc)
def scene_end(sc):
    nxt = [s["t0"] for s in TL["segs"] if s["scene"] == sc + 1]
    return (nxt[0] - GAP) if nxt else TL["end"]
def at_word(j, word):
    s = TL["segs"][j]; txt = LINES[j][1]; k = txt.find(word); return s["t0"] + s["dur"] * max(0, k) / len(txt)

# ---------------- drawing helpers ----------------
_c = {}
def bg():
    if "bg" not in _c:
        a = np.zeros((VH, VW, 3), np.float32); y = np.linspace(0, 1, VH)[:, None, None]
        a[:] = np.array(NAVY, np.float32) * (1 - y * 0.35) + np.array((4, 6, 12), np.float32) * (y * 0.35)
        im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
        for x in range(0, VW, 60): d.line([(x, 0), (x, VH)], fill=(16, 21, 36))
        for yy in range(0, VH, 60): d.line([(0, yy), (VW, yy)], fill=(16, 21, 36))
        _c["bg"] = im
    return _c["bg"].copy()
def _photo_base(fn):
    key = ("pb", fn)
    if key not in _c:
        im = Image.open(os.path.join(PH_DIR, fn)).convert("RGB"); W, H = int(VW * 1.18), int(VH * 1.18)
        sc_ = max(W / im.width, H / im.height); im = im.resize((int(im.width * sc_ + 1), int(im.height * sc_ + 1)), Image.LANCZOS)
        l, tp = (im.width - W) // 2, (im.height - H) // 2; _c[key] = im.crop((l, tp, l + W, tp + H))
    return _c[key]
def photo_bg(sc, t):
    fn, cred, dark = PHOTOS[sc]; base = _photo_base(fn)
    a, b = scene_start(sc) - GAP, scene_end(sc); p = clamp((t - a) / max(0.5, b - a + 0.6))
    z = lerp(1.0, 1.12, p) if sc % 2 == 0 else lerp(1.12, 1.0, p)          # slow push in / pull out
    W, H = int(VW * 1.18 / z), int(VH * 1.18 / z); cx, cy = base.width / 2 + (sc % 3 - 1) * 30 * p, base.height / 2
    crop = base.crop((int(cx - W / 2), int(cy - H / 2), int(cx - W / 2) + W, int(cy - H / 2) + H)).resize((VW, VH), Image.BILINEAR)
    if sc != 0 and sc != 6: crop = crop.filter(ImageFilter.GaussianBlur(3))
    k = "grad%.2f" % dark
    if k not in _c:
        y = np.linspace(0, 1, VH)[:, None]; al = np.clip(dark + 0.25 * (np.abs(y - 0.45) * 2) ** 1.5, 0, 0.97)
        g = np.zeros((VH, VW, 4), np.uint8); g[..., :3] = NAVY; g[..., 3] = (np.repeat(al, VW, 1) * 255).astype(np.uint8)
        _c[k] = Image.fromarray(g, "RGBA")
    im = crop.convert("RGBA"); im.alpha_composite(_c[k])
    cr = small(cred, 20, (200, 206, 220)); alpha_paste(im, cr, (VW - cr.width - 36, 214), 0.85)
    return im
def small(text, size=26, col=MUTED, f="semi"):
    fo = font(f, size); w, h, b = text_size(text, fo)
    im = Image.new("RGBA", (w + 6, h + 10), (0, 0, 0, 0)); ImageDraw.Draw(im).text((3 - b[0], 5 - b[1]), text, font=fo, fill=col); return im
def headline_img(cap, size=100):
    key = ("h", cap, size)
    if key in _c: return _c[key]
    ims = []
    for ch in parse_cap(cap):
        im = _cap_chunk_img(tuple(ch), size)
        if im.width > 1010: im = scaled(im, 1010 / im.width)
        ims.append(im)
    h = sum(im.height - 4 for im in ims) + 8; out = Image.new("RGBA", (VW, h), (0, 0, 0, 0)); y = 0
    for im in ims: out.alpha_composite(im, (int((VW - im.width) / 2), int(y))); y += im.height - 4
    _c[key] = out; return out
def sub_chunks(text, dur, maxw=None):
    maxw = maxw or globals().get("CAPW", 6)
    for _a, _b in CAPFIX: text = text.replace(_a, _b)          # chunk the caption text, not the spoken text
    words = text.split(); phrases = []; cur = []
    for w in words:
        cur.append(w)
        if w[-1] in ".?!,": phrases.append(cur); cur = []
    if cur: phrases.append(cur)
    chunks = []
    for ph in phrases:                                   # balanced split: no 1-2 word orphans
        k = -(-len(ph) // maxw); n = len(ph)
        for i in range(k): chunks.append(" ".join(ph[round(i * n / k):round((i + 1) * n / k)]))
    tot = sum(len(c) + 1 for c in chunks); acc = 0; out = []
    for c in chunks: out.append((acc / tot * dur, (acc + len(c) + 1) / tot * dur, c)); acc += len(c) + 1
    return out
def sub_img(text):
    key = ("s", text)
    if key in _c: return _c[key]
    for _a, _b in CAPFIX: text = text.replace(_a, _b)
    f = font("black", globals().get("CAPSIZE", 60)); words = text.split(); lines = []; cur = ""
    for w in words:
        t = (cur + " " + w).strip()
        if text_size(t, f)[0] > 860 and cur: lines.append(cur); cur = w
        else: cur = t
    lines.append(cur); lh = int(globals().get("CAPSIZE", 60) * 1.27)
    im = Image.new("RGBA", (VW, lh * len(lines) + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for j, ln in enumerate(lines):
        w, h, b = text_size(ln, f); d.text(((VW - w) / 2 - b[0], 8 + j * lh - b[1]), ln, font=f, fill=WHITE, stroke_width=7, stroke_fill=(6, 8, 16))
    _c[key] = im; return im
def panel(w, h, r=30):
    im = rrect(w, h, r, PANEL + (228,)); ImageDraw.Draw(im).rounded_rectangle([0, 0, w - 1, h - 1], r, outline=(48, 60, 88, 255), width=2); return im
def big_num(text, size, col):
    return head3d_img(text, size=size, top=tuple(min(255, c + 40) for c in col), bot=col, side=tuple(c // 3 for c in col), depth=14)

PX, PY, PW, PH = 30, 590, 1020, 760        # main visual panel

def line_chart(base, xs, ys, box, t_draw, col, w=8, hi=None, dots=False, ymin=None, ymax=None, labels=True, fill=True, lab="${:.0f}"):
    """Draw a progressive line chart into box (x,y,w,h). hi=(i0,i1,colour) highlights a span."""
    x0, y0, bw, bh = box; n = len(ys)
    lo = min(ys) if ymin is None else ymin; hi_v = max(ys) if ymax is None else ymax; pad = (hi_v - lo) * 0.12
    lo -= pad; hi_v += pad
    pts = [(x0 + bw * j / (n - 1), y0 + bh * (1 - (v - lo) / (hi_v - lo))) for j, v in enumerate(ys)]
    lay = Image.new("RGBA", base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if labels:
        f = font("semi", 24)
        for k in range(4):
            v = lo + pad + (hi_v - lo - 2 * pad) * k / 3; y = y0 + bh * (1 - (v - lo) / (hi_v - lo))
            d.line([(x0, y), (x0 + bw, y)], fill=GRID + (255,), width=1); d.text((x0 - 8, y - 14), lab.format(v), font=f, fill=MUTED, anchor="ra")
    m = max(2, int(n * clamp(t_draw)))
    p = pts[:m]
    if fill and len(p) > 1:
        d.polygon(p + [(p[-1][0], y0 + bh), (p[0][0], y0 + bh)], fill=col + (40,))
    d.line(p, fill=col + (255,), width=w, joint="curve")
    if hi:
        i0, i1, hc = hi
        if m > i0:
            q = pts[max(0, i0 - 1):min(m, i1 + 1)]
            if len(q) > 1: d.line(q, fill=hc + (255,), width=w + 3, joint="curve")
    base.alpha_composite(lay)
    return pts


def ymap(v, ys, box, ymin=None, ymax=None):
    x0, y0, bw, bh = box; lo = min(ys) if ymin is None else ymin; hi_v = max(ys) if ymax is None else ymax; pad = (hi_v - lo) * 0.12
    lo -= pad; hi_v += pad; return y0 + bh * (1 - (v - lo) / (hi_v - lo))
def dashed(im, x0, x1, y, col, w=3, dash=18):
    d = ImageDraw.Draw(im); x = x0
    while x < x1: d.line([(x, y), (min(x1, x + dash), y)], fill=col, width=w); x += dash * 2
DAYS = ["MON", "TUE", "WED", "THU", "FRI"]
def week_strip(im, active, y, t, t0, dates=("DEC 14", "DEC 15", "DEC 16", "DEC 17", "DEC 18")):
    w = 178; gap = 14; x0 = (VW - (5 * w + 4 * gap)) / 2
    for k in range(5):
        on = k == active; c = rrect(w, 104, 18, (HONEY if on else (30, 38, 58)) + (255 if on else 235,))
        d = ImageDraw.Draw(c); f1 = font("black", 40); f2 = font("semi", 22)
        d.text((w / 2, 18), DAYS[k], font=f1, fill=INK if on else (150, 160, 182), anchor="ma")
        d.text((w / 2, 68), dates[k], font=f2, fill=INK if on else (110, 120, 142), anchor="ma")
        p = 1.0 if not on else back(prog(t, t0, 0.3))
        cc = scaled(c, lerp(0.85, 1.06, p)) if on else c
        alpha_paste(im, cc, (x0 + k * (w + gap) + (w - cc.width) / 2, y + (104 - cc.height) / 2))


BTC_OR = (247, 147, 26)

def candles(im, b, box, t_draw=1.0, lo=None, hi=None, hl=None, wick=3):
    """Candles in box (x,y,w,h). Returns (X(i), Y(v)). hl = {index: outline colour}."""
    x0, y0, bw, bh = box; n = len(b)
    lo = min(x["l"] for x in b) if lo is None else lo; hi = max(x["h"] for x in b) if hi is None else hi
    step = bw / n; X = lambda i: x0 + step * (i + 0.5); Y = lambda v: y0 + bh * (1 - (v - lo) / (hi - lo))
    d = ImageDraw.Draw(im); m = int(math.ceil(n * clamp(t_draw)))
    for i, x in enumerate(b[:m]):
        col = GREEN if x["c"] >= x["o"] else RED; xc = X(i); w_ = step * 0.64
        d.line([(xc, Y(x["h"])), (xc, Y(x["l"]))], fill=col, width=wick)
        ya, yb = sorted((Y(x["o"]), Y(x["c"]))); d.rectangle([xc - w_ / 2, ya, xc + w_ / 2, max(yb, ya + 3)], fill=col)
        if hl and i in hl: d.rectangle([xc - w_ / 2 - 9, Y(x["h"]) - 9, xc + w_ / 2 + 9, Y(x["l"]) + 9], outline=hl[i], width=5)
    return X, Y

def axis(im, Y, vals, x, fmt="${:.0f}"):
    d = ImageDraw.Draw(im); f = font("semi", 24)
    for v in vals: d.text((x, Y(v) - 13), fmt.format(v), font=f, fill=MUTED)

def month_labels(im, ds, X, y, marks):
    d = ImageDraw.Draw(im); f = font("semi", 24)
    for lbl, dd in marks:
        if dd in ds: d.text((X(ds.index(dd)), y), lbl, font=f, fill=MUTED, anchor="ma")

def pop_pill(im, text, bgc, fg, xy, t, t0, size=32, anchor="l"):
    if t < t0 - 0.02: return None
    p = prog(t, t0, 0.3); pl = pill_img(text, bgc, fg, size=size); s = scaled(pl, lerp(0.6, 1, back(p)))
    x = xy[0] - (s.width if anchor == "r" else s.width / 2 if anchor == "c" else 0)
    paste_with_shadow(im, s, (x, xy[1] - (s.height - pl.height) / 2), alpha=min(1, p * 3), blur=8, off=(0, 4))
    return pl



# ================= SCENES =================
from PIL import ImageFont, ImageEnhance
PX, PY, PW, PH = 30, 590, 1020, 760
FE = os.path.join(HERE, "..", "mw", "fonts_e"); LOGOS = os.path.join(HERE, "..", "mw", "logos")
def EF(name, size, wght=None):
    k = ("ef", name, size, wght)
    if k not in _c:
        f = ImageFont.truetype(os.path.join(FE, name), size)
        if wght:
            try: f.set_variation_by_axes([wght])
            except Exception: pass
        _c[k] = f
    return _c[k]
ANTON = lambda s: EF("Anton-Regular.ttf", s)
BAR = lambda s: EF("BarlowCondensed-SemiBold.ttf", s)
BARX = lambda s: EF("BarlowCondensed-ExtraBold.ttf", s)
SERIF = lambda s, w=900: EF("PlayfairDisplay%5Bwght%5D.ttf", s, w)
SERIFI = lambda s, w=700: EF("PlayfairDisplay-Italic%5Bwght%5D.ttf", s, w)
def etext(im, xy, s, f, fill, track=0, anchor="ls"):
    d = ImageDraw.Draw(im); x, y = xy
    if not track: d.text(xy, s, font=f, fill=fill, anchor=anchor); return d.textlength(s, font=f)
    for ch_ in s: d.text((x, y), ch_, font=f, fill=fill, anchor=anchor); x += d.textlength(ch_, font=f) + track
    return x - xy[0] - track
def ewidth(s, f, track=0): return ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(s, font=f) + track * (len(s) - 1)
def logo(sym, s=110, pad=0.80):
    k = ("logo", sym, s)
    if k not in _c:
        c = rrect(s, s, int(s * 0.2), (255, 255, 255, 255)); im = Image.open(os.path.join(LOGOS, sym + ".png")).convert("RGBA")
        bb = im.getchannel("A").getbbox()
        if im.getchannel("A").getextrema()[0] == 255:
            from PIL import ImageOps
            bb = ImageOps.invert(im.convert("L")).point(lambda v: 255 if v > 18 else 0).getbbox()
        im = im.crop(bb); im.thumbnail((int(s * pad), int(s * pad)), Image.LANCZOS)
        c.alpha_composite(im, ((s - im.width) // 2, (s - im.height) // 2)); _c[k] = c
    return _c[k]
def trump_crop(w, h, fy=0.18, zoom=1.0):
    k = ("trump", w, h, fy, zoom)
    if k not in _c:
        im = Image.open(os.path.join(PH_DIR, "trump.jpg")).convert("RGB"); s_ = max(w / im.width, h / im.height) * zoom
        im = im.resize((int(im.width * s_) + 1, int(im.height * s_) + 1), Image.LANCZOS)
        x0 = (im.width - w) // 2; y0 = int((im.height - h) * fy); _c[k] = im.crop((x0, y0, x0 + w, y0 + h))
    return _c[k]
TRUMP_CRED = "PHOTO: DANIEL TOROK, THE WHITE HOUSE · PUBLIC DOMAIN"

# ---------- designed cover (frame 1 + separate file): navy E-set, Trump portrait top, type below ----------
def cover_img(opt):
    k = ("cover", opt)
    if k in _c: return _c[k]
    im = Image.new("RGBA", (VW, VH), NAVY + (255,))
    ph = trump_crop(VW, 1180, fy=0.10, zoom=1.0).convert("RGBA")
    ph = Image.fromarray(np.asarray(ImageEnhance.Brightness(ph).enhance(0.92)))
    im.alpha_composite(ph, (0, 0))
    y = np.linspace(0, 1, VH)[:, None]
    a = np.clip((y - 0.36) / 0.26, 0, 1) ** 1.2 + np.clip((0.2 - y) / 0.2, 0, 1) * 0.92
    g = np.zeros((VH, VW, 4), np.uint8); g[..., :3] = NAVY; g[..., 3] = (np.clip(np.repeat(a, VW, 1), 0, 1) * 255).astype(np.uint8)
    im.alpha_composite(Image.fromarray(g, "RGBA"))
    n = np.random.default_rng(5).normal(0, 6, (VH, VW)).clip(-16, 16)
    im = Image.fromarray((np.asarray(im.convert("RGB"), np.float32) + n[..., None]).clip(0, 255).astype(np.uint8)).convert("RGBA")
    X = 76; d = ImageDraw.Draw(im)
    d.rectangle((X, 236, X + 46, 242), fill=XRED)
    w_ = etext(im, (X + 64, 252), "MARKET MIND", BAR(44), WHITE, track=6); etext(im, (X + 64 + w_ + 26, 252), "WEEKLY BRIEF", BAR(44), MUTED, track=6)
    if opt == "K1":
        etext(im, (X - 8, 1430), "331\u20130", ANTON(330), WHITE)
        d.rectangle((X, 1484, X + 120, 1490), fill=XRED)
        etext(im, (X, 1580), "WILL HE SIGN?", BARX(96), GOLD, track=4)
    elif opt == "K2":
        etext(im, (X, 1190), "331\u20130 IN CONGRESS", BAR(56), MUTED, track=6)
        etext(im, (X - 8, 1400), "Will he", SERIF(200, 900), WHITE)
        etext(im, (X - 8, 1600), "sign it?", SERIFI(200, 800), XRED)
    else:
        lg = logo("CDNS", 120, 0.86); im.alpha_composite(lg, (X, 1100))
        etext(im, (X + 146, 1180), "CADENCE · ONE DAY", BAR(56), WHITE, track=6)
        etext(im, (X - 10, 1500), "\u221213.9%", ANTON(330), XRED)
        d.rectangle((X, 1552, X + 120, 1558), fill=GOLD)
        etext(im, (X, 1640), "WORST DAY SINCE 2008", BAR(58), WHITE, track=5)
    _c[k] = im; return im

def sc0(t):
    c = cover_img(COVER_OPT)
    if t <= 1 / FPS: return c.copy()
    z = 1 + 0.025 * eio(clamp(t / 3.5)); w, h = int(VW / z), int(VH / z)
    return c.crop(((VW - w) // 2, (VH - h) // 2, (VW - w) // 2 + w, (VH - h) // 2 + h)).resize((VW, VH), Image.BILINEAR)

# ---------- 1: the vote, as a news card ----------
def sc1(t):
    im = photo_bg(1, t); a = scene_start(1); s1 = TL["segs"][1]
    p = eo(prog(t, a - 0.1, 0.45)); c = rrect(PW, PH, 30, (14, 19, 32, 246)); d = ImageDraw.Draw(c)
    d.rounded_rectangle([0, 0, PW - 1, PH - 1], 30, outline=(60, 72, 100, 255), width=2)
    c.alpha_composite(pill_img("U.S. HOUSE · MON DEC 21", XRED, WHITE, size=30), (40, 36))
    etext(c, (40, 190), "Export Controls", SERIF(72, 800), WHITE); etext(c, (40, 272), "Modernization Act", SERIF(72, 800), WHITE)
    # the tally bar: grows 0 -> 331, NO stays empty
    q = eo(prog(t, a + 0.2, 1.2)); yes = int(331 * q)
    etext(c, (40, 420), f"{yes}", ANTON(130), (84, 214, 132)); wy = ewidth(f"{331}", ANTON(130))
    etext(c, (40 + wy + 20, 400), "YES", BARX(52), MUTED, track=4)
    etext(c, (PW - 220, 420), "0", ANTON(130), XRED); etext(c, (PW - 150, 400), "NO", BARX(52), MUTED, track=4)
    d.rounded_rectangle([40, 450, PW - 40, 482], 16, fill=(36, 44, 64)); d.rounded_rectangle([40, 450, 40 + (PW - 80) * q, 482], 16, fill=(84, 214, 132))
    etext(c, (40, 520), "101 MEMBERS DID NOT VOTE", BAR(32), MUTED, track=3)
    rows = [("blocks", "TOP AI CHIPS TO CHINA: LICENSES DENIED"), ("machines", "CHIPMAKING TOOLS: TIGHTER CONTROLS")]
    for k, (wd, txt) in enumerate(rows):
        tk = at_word(1, wd) - 0.1
        if t < tk: continue
        r = eo(prog(t, tk, 0.35)); y = 570 + k * 64
        d.rectangle((40, y + 8, 48, y + 44), fill=GOLD); etext(c, (66 + (1 - r) * 40, y + 40), txt, BARX(40), WHITE, track=2)
    paste_with_shadow(im, c, (PX, PY + (1 - p) * 60), alpha=p, blur=18, off=(0, 10))
    return im

# ---------- 2: Tuesday's damage ----------
def stock_card(sym, name, frm, to, chg, w=PW, extra=None):
    c = rrect(w, 300, 26, (16, 22, 36, 246)); d = ImageDraw.Draw(c); d.rounded_rectangle([0, 0, w - 1, 299], 26, outline=(60, 72, 100, 255), width=2)
    c.alpha_composite(logo(sym, 110), (36, 36))
    d.text((170, 44), name, font=font("black", 46), fill=WHITE); d.text((170, 104), f"{sym} · TUE DEC 22", font=font("semi", 28), fill=MUTED)
    d.text((40, 196), f"${frm:,.2f} → ${to:,.2f}", font=font("semi", 34), fill=(200, 206, 220))
    n = big_num(f"{chg:+.1f}%".replace("-", "−"), 150, XRED); c.alpha_composite(n, (w - n.width - 30, 110))
    if extra: c.alpha_composite(pill_img(extra, GOLD, INK, size=28), (40, 244))
    return c
def sc2(t):
    im = photo_bg(2, t); a = scene_start(2); t3 = TL["segs"][3]["t0"] - 0.1
    c1 = stock_card("NVDA", "NVIDIA", close_on("NVDA", MON), close_on("NVDA", TUE), NV_TUE)
    p = eo(prog(t, a, 0.4)); paste_with_shadow(im, c1, (PX + (1 - p) * 80, PY + 20), alpha=p, blur=16, off=(0, 8))
    if t >= t3:
        c2 = stock_card("CDNS", "CADENCE", close_on("CDNS", MON), close_on("CDNS", TUE), CD_TUE, extra=None)
        p2 = eo(prog(t, t3, 0.4)); paste_with_shadow(im, c2, (PX + (1 - p2) * 80, PY + 360), alpha=p2, blur=16, off=(0, 8))
        tw = at_word(3, "worst")
        if t >= tw - 0.05: pop_pill(im, "WORST DAY SINCE 2008", GOLD, INK, (VW / 2, PY + 690), t, tw, 40, "c")
    return im

# ---------- 3: Wednesday, the split (both rebased to Monday's close) ----------
def sc3(t):
    im = photo_bg(3, t); alpha_paste(im, panel(PW, PH), (PX, PY)); a = scene_start(3)
    alpha_paste(im, small("% CHANGE FROM MONDAY'S CLOSE (DEC 21)", 26, MUTED, "black"), (PX + 30, PY + 28))
    days = ["2026-12-17", "2026-12-18", MON, TUE, WED]; lab = ["THU", "FRI", "MON", "TUE", "WED"]
    box = (PX + 90, PY + 120, PW - 400, PH - 230); bx, by, bw, bh = box; lo, hi = -16, 4
    X = lambda i: bx + bw * i / (len(days) - 1); Y = lambda v: by + bh * (1 - (v - lo) / (hi - lo))
    d = ImageDraw.Draw(im); f = font("semi", 26)
    for v in (0, -5, -10, -15):
        d.line([(bx, Y(v)), (bx + bw, Y(v))], fill=(70, 82, 110) if v == 0 else GRID, width=3 if v == 0 else 1)
        d.text((bx - 14, Y(v) - 14), f"{v:+d}%" if v else "0%", font=f, fill=MUTED, anchor="ra")
    for i, l_ in enumerate(lab): d.text((X(i), by + bh + 18), l_, font=f, fill=WHITE if l_ in ("TUE", "WED") else MUTED, anchor="ma")
    m = clamp((t - a + 0.1) / 1.4) * (len(days) - 1)
    for sym, col in (("CDNS", XRED), ("NVDA", (84, 214, 132))):
        base = close_on(sym, MON); P = [(X(i), Y((close_on(sym, dd) / base - 1) * 100)) for i, dd in enumerate(days)]
        k = int(m); fr = m - k; Q = P[:k + 1] + ([(lerp(P[k][0], P[k + 1][0], fr), lerp(P[k][1], P[k + 1][1], fr))] if k + 1 < len(P) else [])
        if len(Q) > 1: d.line(Q, fill=col, width=11, joint="curve")
        x, y = Q[-1]; d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=WHITE, outline=col, width=6)
        if m >= len(days) - 1.01:
            v = (close_on(sym, WED) / base - 1) * 100; lg = logo(sym, 70); alpha_paste(im, lg, (x + 26, y - 36))
            pl = pill_img(f"{v:+.1f}%".replace("-", "−"), col, WHITE if sym == "CDNS" else INK, size=34); alpha_paste(im, pl, (x + 104, y - pl.height / 2))
    tw = at_word(4, "won back")
    if t >= tw: pop_pill(im, f"NVDA WED {NV_WED:+.1f}%", (84, 214, 132), INK, (PX + 40, PY + 74), t, tw, 32)
    tc = at_word(4, "Cadence")
    if t >= tc: pop_pill(im, f"CDNS WED {CD_WED:+.1f}%", (60, 72, 100), WHITE, (PX + 420, PY + 74), t, tc, 32)
    return im

# ---------- 4: why: Nvidia's $0 vs KLA's China share ----------
def sc4(t):
    im = photo_bg(4, t); a = scene_start(4); t6 = TL["segs"][6]["t0"] - 0.1
    c = rrect(PW, 340, 26, (16, 22, 36, 246)); d = ImageDraw.Draw(c); d.rounded_rectangle([0, 0, PW - 1, 339], 26, outline=(60, 72, 100, 255), width=2)
    c.alpha_composite(logo("NVDA", 96), (36, 34)); d.text((150, 46), "NVIDIA OUTLOOK", font=font("black", 40), fill=WHITE); d.text((150, 96), "CFO COLETTE KRESS · NOV 2026", font=font("semi", 26), fill=MUTED)
    n = big_num("$0", 170, GOLD); c.alpha_composite(n, (PW - n.width - 40, 26))
    etext(c, (40, 230), "\u201cno China data center compute", SERIFI(50, 600), WHITE); etext(c, (40, 296), "revenue in our forward outlook\u201d", SERIFI(50, 600), WHITE)
    p = eo(prog(t, a, 0.4)); paste_with_shadow(im, c, (PX, PY + (1 - p) * 60), alpha=p, blur=16, off=(0, 8))
    if t >= t6:
        k = rrect(PW, 360, 26, (16, 22, 36, 246)); dk = ImageDraw.Draw(k); dk.rounded_rectangle([0, 0, PW - 1, 359], 26, outline=(60, 72, 100, 255), width=2)
        k.alpha_composite(logo("KLAC", 96), (36, 34)); dk.text((150, 46), "KLA", font=font("black", 40), fill=WHITE); dk.text((150, 96), "CHIPMAKING EQUIPMENT", font=font("semi", 26), fill=MUTED)
        q = eo(prog(t, t6 + 0.3, 0.9)); R = 120; cx, cy = PW - 200, 190
        dk.ellipse([cx - R, cy - R, cx + R, cy + R], outline=(40, 50, 72), width=34)
        if q > 0: dk.arc([cx - R, cy - R, cx + R, cy + R], -90, -90 + 360 * 0.30 * q, fill=XRED, width=34)
        nm = big_num(f"{round(30 * q)}%", 74, WHITE); k.alpha_composite(nm, (int(cx - nm.width / 2), int(cy - nm.height / 2)))
        dk.text((40, 200), "REVENUE FROM CHINA", font=font("black", 40), fill=WHITE); dk.text((40, 252), "FISCAL 2026 · ABOUT 30%", font=font("semi", 30), fill=MUTED)
        dk.text((40, 300), f"TUE {KL_TUE:+.1f}%  ·  WED {KL_WED:+.1f}%".replace("-", "−"), font=font("semi", 28), fill=(200, 206, 220))
        p2 = eo(prog(t, t6, 0.4)); paste_with_shadow(im, k, (PX, PY + 380 + (1 - p2) * 60), alpha=p2, blur=16, off=(0, 8))
    return im

# ---------- 5: the twist: not signed ----------
def sc5(t):
    im = photo_bg(5, t); a = scene_start(5); t8 = TL["segs"][8]["t0"] - 0.1
    pw, ph = 470, 560; por = trump_crop(pw, ph, fy=0.12, zoom=1.0).convert("RGBA"); m = rrect(pw, ph, 26, (255, 255, 255, 255)); por.putalpha(m.getchannel("A"))
    p = eo(prog(t, a, 0.45)); paste_with_shadow(im, por, (PX, PY + (1 - p) * 50), alpha=p, blur=18, off=(0, 10))
    alpha_paste(im, small(TRUMP_CRED, 18, (200, 206, 220)), (PX + 4, PY + ph + 8), p)
    x2 = PX + pw + 30; w2 = PW - pw - 30
    tq = at_word(7, "warned"); t8 = TL["segs"][8]["t0"] - 0.1
    if t >= tq - 0.05:
        q = eo(prog(t, tq, 0.4)); c = rrect(w2, 330, 22, (16, 22, 36, 246)); dc = ImageDraw.Draw(c)
        new = t >= t8
        dc.rectangle((30, 40, 90, 46), fill=(84, 214, 132) if new else GOLD)
        lines_ = ["\u201cI won't veto it.", "We can live", "with it.\u201d"] if new else ["\u201clikely cause a", "large-scale trade", "war, and worse\u201d"]
        r = eo(prog(t, t8, 0.35)) if new else 1
        for j, ln in enumerate(lines_): etext(c, (30 + (1 - r) * 30, 120 + j * 62), ln, SERIFI(50, 700), WHITE)
        dc.text((30, 290), "TRUMP TO NBC · DEC 24" if new else "TRUMP TO THE WSJ", font=font("semi", 24), fill=MUTED)
        paste_with_shadow(im, c, (x2, PY + 230 + (1 - q) * 40), alpha=q, blur=14, off=(0, 8))
    ts = at_word(7, "flipped")
    if t >= ts - 0.05:
        q = back(prog(t, ts, 0.35)); st = pill_img("WILL SIGN", (84, 214, 132), INK, size=56); s_ = scaled(st, lerp(1.4, 1, q))
        alpha_paste(im, s_, (x2 + (w2 - s_.width) / 2, PY + 40 + (st.height - s_.height) / 2), min(1, q * 3))
        sm = small("NOT SIGNED YET · DEC 25", 26, MUTED, "black"); alpha_paste(im, sm, (x2 + (w2 - sm.width) / 2, PY + 150), min(1, q * 3))
    if t >= t8:
        y = PY + 600
        steps = [("TUE DEC 22", "\u201cWE'LL SEE\u201d", (60, 72, 100)), ("THEN", "\u201cTRADE WAR\u201d", (60, 72, 100)), ("THU DEC 24", "\u201cI'LL SIGN IT\u201d", (46, 150, 92))]
        for j, (h1, h2, col) in enumerate(steps):
            qq = eo(prog(t, t8 + j * 0.35, 0.35))
            if qq <= 0: continue
            c = rrect(318, 150, 20, col + (245,)); dc = ImageDraw.Draw(c)
            dc.text((159, 30), h1, font=font("black", 30), fill=WHITE, anchor="ma"); dc.text((159, 86), h2, font=font("semi", 28), fill=(236, 240, 248), anchor="ma")
            paste_with_shadow(im, c, (PX + j * 351, y + (1 - qq) * 40), alpha=qq, blur=12, off=(0, 6))
    return im

# ---------- 6: the question ----------
def sc6(t):
    im = photo_bg(6, t); a = scene_start(6)
    for k, (txt, sub, col) in enumerate((("SIGN", "YES", (84, 214, 132)), ("VETO", "NO", XRED))):
        tk = a + 0.1 + k * 0.25; p = eo(prog(t, tk, 0.35)); c = panel(470, 300, 26)
        nm = big_num(txt, 120, col); nm = scaled(nm, min(1, 420 / nm.width)); alpha_paste(c, nm, ((470 - nm.width) / 2, 100))
        s = small(sub, 34, MUTED, "black"); alpha_paste(c, s, ((470 - s.width) / 2, 36))
        if t >= tk - 0.05: paste_with_shadow(im, c, (PX + k * 550, PY + 60 + (1 - p) * 60), alpha=p, blur=18, off=(0, 12))
    tq = at_word(9, "Tell")
    if t >= tq: pop_pill(im, "TELL ME BELOW ↓", GOLD, INK, (VW / 2, PY + 430), t, tq, 50, "c")
    tn = at_word(9, "Not")
    if t >= tn:
        c = small("NOT FINANCIAL ADVICE · EDUCATIONAL ONLY", 32, WHITE, "black"); alpha_paste(im, c, ((VW - c.width) / 2, PY + 560), min(1, (t - tn) / 0.2))
    tm = TL["segs"][10]["t0"]
    if t >= tm - 0.05: pop_pill(im, "MARKET WEEK · SAT DEC 26", (40, 50, 76), WHITE, (VW / 2, PY + 640), t, tm, 40, "c")
    return im

SCENES = [sc0, sc1, sc2, sc3, sc4, sc5, sc6]

# ---------------- transitions (vertical, designed; no dissolves) ----------------
def ss(x): x = clamp(x); return x * x * x * (x * (6 * x - 15) + 10)
_YY, _XX = np.mgrid[0:VH, 0:VW].astype(np.float32); _DIAG = _XX + (_YY - VH / 2) * 0.32
_HON = np.array(HONEY, np.float32); _INKC = np.array((10, 14, 24), np.float32)
def tr_push(a, b, p):
    e = ss(p); A = np.asarray(a.convert("RGB"), np.float32); B = np.asarray(b.convert("RGB"), np.float32)
    off = int(round(VW * (1 - e))); drift = int(round(VW * 0.28 * e)); out = np.empty_like(A)
    out[:, : VW - drift] = A[:, drift:]; out[:, VW - drift:] = A[:, -1:]; out *= (1 - 0.45 * e)
    if off > 0:
        x0 = max(0, off - 80); out[:, x0:off] *= np.linspace(1, 0.45, off - x0, dtype=np.float32)[None, :, None]
    out[:, off:] = B[:, : VW - off]
    if 0 < off < VW - 4: out[:, off:off + 4] = out[:, off:off + 4] * 0.3 + _HON * 0.7
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
def tr_bar(a, b, p, band=150, ink=22):
    pos = lerp(-band - ink - 700, VW + 700 + band, ss(p))
    m_all = np.clip((pos - _DIAG) / 2, 0, 1)[:, :, None]; m_ink = np.clip((pos - band - _DIAG) / 2, 0, 1)[:, :, None]
    m_b = np.clip((pos - band - ink - _DIAG) / 2, 0, 1)[:, :, None]
    A = np.asarray(a.convert("RGB"), np.float32); B = np.asarray(b.convert("RGB"), np.float32)
    out = A * (1 - m_all) + _HON * (m_all - m_ink) + _INKC * (m_ink - m_b) + B * m_b
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


# ---------------- subscribe ending (channel rule since Dec 13, 2026) ----------------
def sc_sub(t):
    """Last ~2.5 s: Market Mind wordmark + Subscribe pill over the hook background, so the loop flows back to frame 0."""
    im = photo_bg(0, 0.0); s = TL["segs"][-1]; a = s["t0"] - 0.05; e = TL["end"]
    fade_out = clamp((e - t) / 0.22)                                    # elements leave before the loop point
    p = ss(clamp((t - a) / (7 / FPS)))                                   # 7-frame slide + fade in
    sc_a = 0.5 * min(p, fade_out)
    if sc_a > 0.01:
        scrim = Image.new("RGBA", (VW, VH), NAVY + (int(255 * sc_a),)); im.alpha_composite(scrim)
    wm = big_num("MARKET MIND", 120, WHITE); y0 = 700
    alpha_paste(im, wm, ((VW - wm.width) / 2, y0 + (1 - p) * 34), p * fade_out)
    q = ss(clamp((t - a - 0.12) / (7 / FPS)))
    pill = pill_img(SUB_PILL, GREEN, INK, size=54)
    alpha_paste(im, pill, ((VW - pill.width) / 2, y0 + wm.height + 40 + (1 - q) * 34), q * fade_out)
    return im

if LINES[-1][2] is None and sc_sub not in SCENES: SCENES = SCENES + [sc_sub]

def chrome(im, t, j, sc):
    if sc == 0: return im
    # brand + date (top), headline, source, subtitles
    tag = pill_img("MARKET MIND", HONEY, INK, size=30); alpha_paste(im, tag, (40, 160))
    alpha_paste(im, small(ASOF_LINE, 26), (40 + tag.width + 16, 170))
    if globals().get("DISCLAIMER"): alpha_paste(im, small(DISCLAIMER, 20, (200, 206, 220)), (42, 214), 0.85)
    s = TL["segs"][j]; hd = LINES[j][2]
    if hd is None:
        for a, b, c in sub_chunks(LINES[j][1], s["dur"]):
            if s["t0"] + a - 0.04 <= t < s["t0"] + b - (0.04 if b < s["dur"] - 0.01 else -0.3):
                alpha_paste(im, sub_img(c), (0, 1410), min(1, (t - s["t0"] - a + 0.04) / 0.08))
        return im
    ha = -1 if j == 0 else s["t0"] - GAP + 0.05
    if j > 0 and LINES[j - 1][2] == hd: ha = -1
    p = prog(t, ha, 0.2); him = headline_img(hd)
    sc_ = lerp(1.25, 1.0, back(p)) if ha >= 0 else 1.0; h2 = scaled(him, sc_)
    paste_with_shadow(im, h2, ((VW - h2.width) / 2, 290 + (him.height - h2.height) / 2), alpha=min(1, p * 4) if ha >= 0 else 1, blur=14, off=(0, 8), op=0.5)
    if SRC.get(sc): alpha_paste(im, small("SOURCE: " + SRC[sc], 24), (PX + 6, PY + PH + 14))
    for a, b, c in sub_chunks(LINES[j][1], s["dur"]):
        if s["t0"] + a - 0.04 <= t < s["t0"] + b - (0.04 if b < s["dur"] - 0.01 else -GAP):
            alpha_paste(im, sub_img(c), (0, 1410 if sc else 1420), min(1, (t - s["t0"] - a + 0.04) / 0.08) if t > 0.1 else 1)
    return im

def frame(t):
    j = seg_at(t); sc = TL["segs"][j]["scene"]
    def full(sc_, tt):
        jj = max(i for i, s in enumerate(TL["segs"]) if s["scene"] == sc_ and (s["t0"] - GAP <= tt or i == min(k for k, q in enumerate(TL["segs"]) if q["scene"] == sc_)))
        return chrome(SCENES[sc_](tt), tt, jj if TL["segs"][jj]["scene"] == sc_ else j, sc_).convert("RGB")
    cur = chrome(SCENES[sc](t), t, j, sc).convert("RGB")
    t_in = scene_start(sc) - GAP
    if sc > 0 and t < t_in + TRS[sc][1]:
        prev = full(sc - 1, t); cur = TRS[sc][0](prev, cur, (t - t_in) / TRS[sc][1])
    return cur

class VWriter:
    def __init__(self, path):
        self.p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{VW}x{VH}", "-r", str(FPS),
                                   "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    def add(self, im): self.p.stdin.write(im.tobytes())
    def close(self): self.p.stdin.close(); self.p.wait()
def chunk(args):
    f0, f1 = args; out = os.path.join(OUT, f"part{f0:05d}.mp4"); w = VWriter(out)
    for f in range(f0, f1): w.add(frame(f / FPS))
    w.close(); return out
def render():
    from multiprocessing import Pool
    nf = round(TL["end"] * FPS); jobs = [(a, min(nf, a + 150)) for a in range(0, nf, 150)]
    with Pool(4) as pool: parts = sorted(pool.map(chunk, jobs))
    lst = os.path.join(OUT, "list.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", os.path.join(OUT, "video.mp4")], check=True)
    for p in parts: os.remove(p)

def audio():
    sys.argv = ["x"]; sys.path.insert(0, AI)
    import music_mix as M, audio_lf as A
    voice = [(s["wav"], s["t0"]) for s in TL["segs"]]
    fx = []; cuts = []
    for j, s in enumerate(TL["segs"]):
        for a, b, c in sub_chunks(LINES[j][1], s["dur"]): fx.append((s["t0"] + a, A.pop(), 0.3))
        if j and s["scene"] != TL["segs"][j - 1]["scene"]: cuts.append((s["t0"] - GAP, TRS[s["scene"]][0] is tr_bar))
    if "extra_fx" in globals(): fx += extra_fx(A)
    wav = os.path.join(OUT, "mix.wav"); M.mix(TL["end"], voice, fx, cuts, wav, fade_in=0.2, head_bars=0)
    final = os.path.join(HERE, FINAL); M.mux(os.path.join(OUT, "video.mp4"), wav, final); print(final)

def cover():
    frame(0.0).save(os.path.join(HERE, COVER)); print("cover ok")

TRS = {1: (tr_push, 0.5), 2: (tr_bar, 0.6), 3: (tr_push, 0.5), 4: (tr_bar, 0.6), 5: (tr_push, 0.5), 6: (tr_bar, 0.6), 7: (tr_push, 0.4)}
if __name__ == "__main__":
    if sys.argv[1] == "report": report(); sys.exit()
    c = sys.argv[1]
    if c == "voice": voice()
    elif c == "preview": frame(float(sys.argv[2])).save(sys.argv[3])
    elif c == "render": render()
    elif c == "audio": audio()
    elif c == "cover": cover()
