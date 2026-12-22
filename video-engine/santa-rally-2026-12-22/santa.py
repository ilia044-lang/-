"""Market Mind Short (1080x1920): the Santa Claus rally, live market read Dec 22, 2026, core PCE preview.
Usage: python3 santa.py report | voice | preview <t> out.png | render | audio | cover
Data: Yahoo Finance (live.json via fetch.py)."""
import os, sys, json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); AI = os.path.join(HERE, "..", "ai"); sys.path.insert(0, AI)
from engine import font, text_size, head3d_img, pill_img, _cap_chunk_img, parse_cap, scaled, paste_with_shadow, alpha_paste, \
    rrect, back, prog, eo, eio, clamp, lerp, mix, HONEY, INK, RED, GREEN, BLUE, FPS

VW, VH = 1080, 1920
NAVY = (10, 14, 26); PANEL = (17, 23, 38); GRID = (40, 50, 72); MUTED = (150, 160, 182); WHITE = (245, 246, 250)


# ================= DATA =================
NAVY = (6, 15, 18); PANEL = (13, 25, 29); GRID = (30, 46, 50); MUTED = (150, 168, 170); WHITE = (246, 243, 236)
GOLD = (236, 190, 92); XRED = (226, 66, 66)
LV = json.load(open(os.path.join(HERE, "live.json")))
DAILY = LV["daily"]; LIVE = LV["live"]
def close_on(sym, d): return [c for dd, c in DAILY[sym] if dd == d][0]
def pct(sym): v = LIVE[sym]; return (v["price"] / v["prev"] - 1) * 100
SPX_NOW = LIVE["^GSPC"]["price"]; NDX_NOW = LIVE["^NDX"]["price"]; TNX_NOW = LIVE["^TNX"]["price"]
SPX_CH, NDX_CH, TNX_CH = pct("^GSPC"), pct("^NDX"), pct("^TNX")
LOW_D = "2026-12-15"; MON_D = "2026-12-21"
SPX_LOW = close_on("^GSPC", LOW_D); SPX_MON = close_on("^GSPC", MON_D); RUN = (SPX_MON / SPX_LOW - 1) * 100
_t = LIVE["^GSPC"]["t"]; _h, _m = int(_t[11:13]), int(_t[14:16])
ASOF_HM = f"{(_h - 1) % 12 + 1}:{_m:02d} {'PM' if _h >= 12 else 'AM'} ET"
ASOF_LINE = f"LIVE · DEC 22, 2026 · {ASOF_HM}"
# checks: the story rests on these
assert round(SPX_LOW, 2) == 6893.46 and round(SPX_MON, 2) == 7349.16 and round(RUN, 1) == 6.6
_s = [c for d, c in DAILY["^GSPC"] if "2026-12-15" <= d <= MON_D]
assert all(b > a for a, b in zip(_s, _s[1:])) and len(_s) == 5            # four straight up closes Dec 16-21
assert min(c for d, c in DAILY["^GSPC"] if "2026-12-01" <= d <= MON_D) == SPX_LOW
assert LIVE["^GSPC"]["t"][:10] == "2026-12-22"
DISCLAIMER = "EDUCATIONAL, NOT FINANCIAL ADVICE"; CAPW = 4; CAPSIZE = 66

def report():
    print(f"SPX now {SPX_NOW:,.2f} ({SPX_CH:+.2f}%) | NDX {NDX_NOW:,.2f} ({NDX_CH:+.2f}%) | 10y {TNX_NOW:.2f}% ({TNX_CH:+.2f}%) | {ASOF_LINE}")
    print(f"low {SPX_LOW:,.2f} -> Mon {SPX_MON:,.2f} = {RUN:+.2f}%")

def r1(x): return f"{abs(x):.1f}".rstrip("0").rstrip(".")
SPOK_SPX = {0.6: "six tenths", 0.7: "seven tenths", 0.8: "eight tenths", 0.5: "half a percent", 0.9: "nine tenths"}[round(abs(SPX_CH), 1)]
SPOK_NDX = "almost two" if 1.65 <= abs(NDX_CH) < 2 else {1.5: "one and a half", 1.6: "one point six"}.get(round(abs(NDX_CH), 1), r1(NDX_CH))
assert SPX_CH < 0 and NDX_CH < 0 and round(TNX_NOW) == 5

CAPFIX = [("nineteen fifty", "1950"), ("S and P 500", "S&P 500"), ("S and P", "S&P"), ("one point three percent", "1.3%"),
          ("six point six percent", "6.6%"), ("December fifteenth", "Dec 15"), ("eight thirty Eastern", "8:30 a.m. Eastern"),
          ("P C E", "PCE"), ("two tenths of a percent", "0.2%"), ("Three tenths", "0.3%"), ("down seven tenths", "down 0.7%"), ("down six tenths", "down 0.6%"), ("down eight tenths", "down 0.8%"),
          ("Nasdaq 100 almost two", "Nasdaq 100 almost 2%"),
          ("ten-year", "10-year"), ("five percent", "5%"), ("three years in four", "3 years in 4")]

# ================= SCRIPT =================
LINES = [
 (0, "Wall Street's most famous week hasn't even started.", None),
 (1, "The Santa Claus rally: the year's last five trading days, plus the first two of January.", "THE {SANTA CLAUS} RALLY"),
 (1, "This year, it starts Thursday.", "IT STARTS {THURSDAY}"),
 (2, "Since nineteen fifty, it has averaged one point three percent, and it's been up about three years in four.", "{+1.3%} ON AVERAGE"),
 (2, "If it fails, an old rhyme warns: bears may come to Broad and Wall.", "IF SANTA {FAILS}…"),
 (3, "Did we miss it? No. That was the warm-up: four up days, six point six percent off the December fifteenth low.", "MISSED IT? {NO.}"),
 (4, f"Today, a breather: the S and P down {SPOK_SPX}, the Nasdaq 100 {SPOK_NDX}, the ten-year at five percent.", "TODAY: {A BREATHER}"),
 (4, "And sentiment still reads fear.", "STILL {FEAR}"),
 (5, "Tomorrow at eight thirty Eastern: core P C E, the Fed's favorite inflation gauge.", "TOMORROW: {CORE PCE}"),
 (5, "Three tenths or hotter: the case for a January hike grows, yields climb, and Santa gets a headwind.", "{HOT} = HEADWIND"),
 (5, "Cooler, and the Fed can wait. The door stays open.", "{COOL} = DOOR OPEN"),
 (6, "Will Santa show up? Tell me below. Not financial advice.", "WILL {SANTA} SHOW UP?"),
 (7, "Subscribe so you don't miss it.", None),
]
SRC = {1: "NYSE HOLIDAY CALENDAR · STOCK TRADER'S ALMANAC", 2: "STOCK TRADER'S ALMANAC (S&P 500, SINCE 1950)",
       3: "YAHOO FINANCE · S&P 500 DAILY CLOSES", 4: "YAHOO FINANCE (LIVE) · CNN FEAR & GREED VIA BENZINGA",
       5: "BEA · MOTLEY FOOL · ADMIRALS (BANK FORECASTS)", 6: None}
PH_DIR = os.path.join(HERE, "photos")
TREE = "PHOTO: PRANEETH THALLA · CC BY-SA 4.0"
PHOTOS = {0: ("tree.jpg", TREE, 0.55), 1: ("tree.jpg", TREE, 0.78), 2: ("nyse.jpg", "PHOTO: JEFFREY ZELDMAN · CC BY 2.0", 0.74),
          3: ("wallst.jpg", "PHOTO: AJAY SURESH · CC BY 4.0", 0.74), 4: ("nyse.jpg", "PHOTO: JEFFREY ZELDMAN · CC BY 2.0", 0.76),
          5: ("wallst.jpg", "PHOTO: AJAY SURESH · CC BY 4.0", 0.78), 6: ("tree.jpg", TREE, 0.66)}
COVER_OPT = os.environ.get("COVER", "C1")
FINAL = f"santa_rally_dec22_short.mp4"; COVER = f"cover_santa_{COVER_OPT}.png"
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
PX, PY, PW, PH = 30, 590, 1020, 760
from PIL import ImageFont, ImageEnhance
FE = os.path.join(HERE, "..", "mw", "fonts_e")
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
    for ch in s: d.text((x, y), ch, font=f, fill=fill, anchor=anchor); x += d.textlength(ch, font=f) + track
    return x - xy[0] - track
def ewidth(s, f, track=0): return ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(s, font=f) + track * (len(s) - 1)
def etext_img(s, f, fill, track=0):
    w = int(ewidth(s, f, track)) + 20; bb = f.getbbox("Ag|"); h = bb[3] - bb[1] + 30
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); etext(im, (6, 10 - bb[1]), s, f, fill, track, "la"); return im

# ---------- designed cover (frame 1 + separate file), E-set language, vertical ----------
def cover_img(opt):
    k = ("cover", opt)
    if k in _c: return _c[k]
    ph = Image.open(os.path.join(PH_DIR, "tree.jpg")).convert("RGB")
    s_ = max(VW / ph.width, 1240 / ph.height); ph = ph.resize((int(ph.width * s_) + 1, int(ph.height * s_) + 1), Image.LANCZOS)
    x0 = (ph.width - VW) // 2; ph = ph.crop((x0, 0, x0 + VW, 1240))
    from PIL import ImageEnhance
    ph = ImageEnhance.Color(ph).enhance(0.8); ph = ImageEnhance.Brightness(ph).enhance(0.78)
    im = Image.new("RGB", (VW, VH), NAVY); im.paste(ph, (0, 0)); im = im.convert("RGBA")
    y = np.linspace(0, 1, VH)[:, None]
    a = np.clip((y - 0.26) / 0.40, 0, 1) ** 1.1 * 0.98 + np.clip((0.2 - y) / 0.2, 0, 1) * 0.85
    g = np.zeros((VH, VW, 4), np.uint8); g[..., :3] = NAVY; g[..., 3] = (np.repeat(a, VW, 1) * 255).astype(np.uint8)
    im.alpha_composite(Image.fromarray(g, "RGBA"))
    n = np.random.default_rng(3).normal(0, 6, (VH, VW)).clip(-16, 16)
    im = Image.fromarray((np.asarray(im.convert("RGB"), np.float32) + n[..., None]).clip(0, 255).astype(np.uint8)).convert("RGBA")
    X = 76
    ImageDraw.Draw(im).rectangle((X, 236, X + 46, 242), fill=GOLD)
    w_ = etext(im, (X + 64, 252), "MARKET MIND", BAR(44), WHITE, track=6); etext(im, (X + 64 + w_ + 26, 252), "DEC 22", BAR(44), MUTED, track=6)
    if opt == "C1":
        etext(im, (X - 6, 1180), "MISSED", ANTON(250), WHITE)
        etext(im, (X - 6, 1470), "SANTA?", ANTON(300), GOLD)
        ImageDraw.Draw(im).rectangle((X, 1520, X + 120, 1526), fill=XRED)
        etext(im, (X, 1600), "WALL STREET'S FAVORITE WEEK", BAR(54), WHITE, track=5)
    elif opt == "C2":
        etext(im, (X, 1010), "THE SANTA RALLY · SINCE 1950", BAR(52), WHITE, track=5)
        etext(im, (X - 10, 1400), "+1.3%", ANTON(400), GOLD)
        ImageDraw.Draw(im).rectangle((X, 1450, X + 120, 1456), fill=GOLD)
        etext(im, (X, 1530), "IN 7 DAYS. STARTS THURSDAY.", BAR(54), MUTED, track=5)
    else:
        etext(im, (X - 8, 1230), "Santa", SERIF(260, 900), WHITE)
        etext(im, (X - 8, 1460), "or bears?", SERIFI(200, 800), XRED)
        ImageDraw.Draw(im).rectangle((X, 1520, X + 120, 1526), fill=GOLD)
        etext(im, (X, 1600), "THE 7 DAYS THAT DECIDE IT", BAR(54), WHITE, track=5)
    _c[k] = im; return im

def sc0(t):
    c = cover_img(COVER_OPT)
    if t <= 1 / FPS: return c.copy()
    z = 1 + 0.025 * eio(clamp(t / 2.4)); w, h = int(VW / z), int(VH / z)
    return c.crop(((VW - w) // 2, (VH - h) // 2, (VW - w) // 2 + w, (VH - h) // 2 + h)).resize((VW, VH), Image.BILINEAR)

# ---------- 1: the calendar ----------
CAL = [[("21", "DEC"), ("22", ""), ("23", ""), ("24", ""), ("25", "")],
       [("28", ""), ("29", ""), ("30", ""), ("31", ""), ("1", "JAN")],
       [("4", ""), ("5", ""), ("6", ""), ("7", ""), ("8", "")]]
WIN = [(0, 3), (1, 0), (1, 1), (1, 2), (1, 3), (2, 0), (2, 1)]
CLOSED = [(0, 4), (1, 4)]
def sc1(t):
    im = photo_bg(1, t); alpha_paste(im, panel(PW, PH), (PX, PY)); a = scene_start(1)
    alpha_paste(im, small("DEC 2026 → JAN 2027 · TRADING DAYS", 26, MUTED, "black"), (PX + 30, PY + 28))
    cw, ch, gx, gy = 182, 168, 14, 16; x0 = PX + (PW - (5 * cw + 4 * gx)) / 2; y0 = PY + 150
    d0 = ImageDraw.Draw(im)
    for c_, dn in enumerate(["MON", "TUE", "WED", "THU", "FRI"]):
        d0.text((x0 + c_ * (cw + gx) + cw / 2, y0 - 50), dn, font=font("black", 28), fill=MUTED, anchor="ma")
    l1 = TL["segs"][1]; t2 = TL["segs"][2]["t0"]
    for r, row in enumerate(CAL):
        for c_, (dd, mo) in enumerate(row):
            ta = a - 0.1 + (r * 5 + c_) * 0.025; p = eo(prog(t, ta, 0.3))
            if p <= 0: continue
            k = WIN.index((r, c_)) if (r, c_) in WIN else -1
            on = k >= 0 and t >= l1["t0"] + 0.3 + k * (l1["dur"] - 0.6) / 7
            col = GOLD if on else ((22, 34, 38) if (r, c_) not in CLOSED else (18, 24, 27))
            cell = rrect(cw, ch, 18, col + (255,)); dr = ImageDraw.Draw(cell)
            fg = INK if on else (WHITE if (r, c_) not in CLOSED else (88, 100, 104))
            dr.text((cw / 2, 30), dd, font=font("black", 64), fill=fg, anchor="ma")
            if mo: dr.text((14, 10), mo, font=font("black", 22), fill=INK if on else MUTED)
            sub = "CLOSED" if (r, c_) in CLOSED else ("½ DAY" if (r, c_) == (0, 3) else "")
            if (r, c_) == (0, 1): sub = "TODAY"
            if (r, c_) == (0, 2): sub = "PCE"
            if sub:
                scol = INK if on else (XRED if sub == "PCE" else (WHITE if sub == "TODAY" else MUTED))
                dr.text((cw / 2, 116), sub, font=font("black", 26), fill=scol, anchor="ma")
            if on:
                dr.text((cw - 14, 10), str(k + 1), font=font("black", 26), fill=INK, anchor="ra")
            if (r, c_) == (0, 1): dr.rounded_rectangle([1, 1, cw - 2, ch - 2], 18, outline=WHITE, width=4)
            cc = scaled(cell, lerp(0.8, 1.0, p))
            if on and k >= 0:
                tk = l1["t0"] + 0.3 + k * (l1["dur"] - 0.6) / 7; cc = scaled(cell, lerp(1.12, 1.0, eo(prog(t, tk, 0.25))))
            alpha_paste(im, cc, (x0 + c_ * (cw + gx) + (cw - cc.width) / 2, y0 + r * (ch + gy) + (ch - cc.height) / 2), min(1, p * 1.5))
    # Thursday start marker
    if t >= t2 - 0.1:
        p = back(prog(t, t2, 0.35)); cx = x0 + 3 * (cw + gx) + cw / 2
        pl = pill_img("STARTS HERE", XRED, WHITE, size=30); s = scaled(pl, lerp(0.6, 1, p))
        alpha_paste(im, s, (cx - s.width / 2, y0 - 120 + (1 - p) * 20), min(1, p * 2))
        ring = Image.new("RGBA", (cw + 30, ch + 30), (0, 0, 0, 0)); ImageDraw.Draw(ring).rounded_rectangle([3, 3, cw + 26, ch + 26], 24, outline=XRED + (255,), width=7)
        alpha_paste(im, ring, (x0 + 3 * (cw + gx) - 15, y0 - 15), min(1, p * 2))
    if t >= l1["t0"] + l1["dur"] * 0.6:
        p = eo(prog(t, l1["t0"] + l1["dur"] * 0.6, 0.4))
        s = small("7 TRADING DAYS · DEC 24 → JAN 5", 34, GOLD, "black"); alpha_paste(im, s, ((VW - s.width) / 2, y0 + 3 * (ch + gy) + 24 + (1 - p) * 20), p)
    return im

# ---------- 2: the stat + the rhyme ----------
def donut(size, frac, col, w=30):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([w / 2, w / 2, size - w / 2, size - w / 2], outline=(34, 48, 52, 255), width=w)
    if frac > 0: d.arc([w / 2, w / 2, size - w / 2, size - w / 2], -90, -90 + 360 * frac, fill=col + (255,), width=w)
    return im
def sc2(t):
    im = photo_bg(2, t); a = scene_start(2); tq = TL["segs"][4]["t0"] - 0.1
    up = eo(prog(t, tq, 0.5))                                    # stats lift away when the rhyme arrives
    if up < 1:
        c = panel(PW, 600); p = clamp((t - a) / 1.3); v = 1.3 * eo(p)
        n = big_num(f"+{v:.1f}%", 230, GOLD); alpha_paste(c, n, (60, 70))
        alpha_paste(c, small("AVERAGE S&P 500 GAIN", 36, WHITE, "black"), (70, 80 + n.height))
        alpha_paste(c, small("IN THE 7 DAYS · SINCE 1950", 30, MUTED, "black"), (70, 130 + n.height))
        tf = at_word(3, "three years"); f = eo(prog(t, tf, 0.9)) * 0.76
        dn = donut(300, f, GREEN, 34); alpha_paste(c, dn, (PW - 350, 70))
        if t >= tf - 0.05:
            nm = big_num(f"{round(f * 100)}%", 86, WHITE); alpha_paste(c, nm, (PW - 200 - nm.width / 2, 220 - nm.height / 2))
            alpha_paste(c, small("OF YEARS UP", 30, MUTED, "black"), (PW - 340, 400))
        paste_with_shadow(im, c, (PX, PY - up * 260), alpha=1 - up, blur=18, off=(0, 10))
    if t >= tq:
        p = eo(prog(t, tq, 0.55)); qw = 980; q = rrect(qw, 640, 30, (16, 22, 26, 244)); dq = ImageDraw.Draw(q)
        dq.rounded_rectangle([0, 0, qw - 1, 639], 30, outline=(80, 70, 50, 255), width=2)
        dq.rectangle((60, 70, 140, 76), fill=GOLD)
        etext(q, (60, 140), "THE OLD RHYME", BAR(40), GOLD, track=6)
        f = SERIFI(78, 600)
        for k, ln in enumerate(["\u201cIf Santa Claus should", "fail to call, bears may", "come to Broad and Wall.\u201d"]):
            etext(q, (56, 270 + k * 104), ln, f, WHITE)
        etext(q, (60, 590), "YALE HIRSCH · STOCK TRADER'S ALMANAC", BAR(34), MUTED, track=4)
        paste_with_shadow(im, q, ((VW - qw) / 2, PY + 20 + (1 - p) * 140), alpha=p, blur=20, off=(0, 12))
    return im

# ---------- 3: S&P chart, the warm-up, the window ahead ----------
def sc3(t):
    im = photo_bg(3, t); alpha_paste(im, panel(PW, PH), (PX, PY)); a = scene_start(3)
    rows = [(d, c) for d, c in DAILY["^GSPC"] if "2026-11-16" <= d <= MON_D]; ds = [r[0] for r in rows]; ys = [r[1] for r in rows]
    ys_all = ys + [SPX_NOW]; FUT = 7; n = len(ys_all) + FUT
    alpha_paste(im, small("S&P 500 · DAILY CLOSE", 26, MUTED, "black"), (PX + 30, PY + 28))
    box = (PX + 40, PY + 260, PW - 190, PH - 350); bx, by, bw, bh = box
    lo, hi = min(ys_all) * 0.992, max(ys_all) * 1.01
    X = lambda i: bx + bw * i / (n - 1); Y = lambda v: by + bh * (1 - (v - lo) / (hi - lo))
    d = ImageDraw.Draw(im); f = font("semi", 24)
    for v in (6900, 7100, 7300):
        d.line([(bx, Y(v)), (bx + bw, Y(v))], fill=GRID, width=1); d.text((bx + bw + 16, Y(v) - 13), f"{v:,}", font=f, fill=MUTED)
    # the window ahead (Dec 24 .. Jan 5): starts one slot after "now" (Dec 23 is PCE day)
    w0, w1 = X(len(ys_all) + 0.5), X(n - 1) + 14
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([w0, by - 20, w1, by + bh + 10], fill=GOLD + (36,))
    ImageDraw.Draw(sh).line([(w0, by - 20), (w0, by + bh + 10)], fill=GOLD + (200,), width=3); im.alpha_composite(sh); d = ImageDraw.Draw(im)
    d.text(((w0 + w1) / 2, by - 4), "SANTA", font=font("black", 26), fill=GOLD, anchor="ma"); d.text(((w0 + w1) / 2, by + 26), "WINDOW", font=font("black", 26), fill=GOLD, anchor="ma")
    il = ds.index(LOW_D); P = [(X(i), Y(v)) for i, v in enumerate(ys)]
    m = max(2, int(len(P) * clamp((t - a + 0.2) / 1.6)))
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    seg_a = P[:min(m, il + 1)]
    if len(seg_a) > 1: dl.line(seg_a, fill=(200, 206, 214, 255), width=7, joint="curve")
    if m > il + 1: dl.line(P[il:m], fill=GREEN + (255,), width=12, joint="curve")
    im.alpha_composite(lay); d = ImageDraw.Draw(im)
    for lbl, dd in (("NOV 16", "2026-11-16"), ("DEC 1", "2026-12-01"), ("DEC 15", LOW_D)):
        d.text((X(ds.index(dd)), by + bh + 20), lbl, font=f, fill=MUTED, anchor="ma")
    d.text((X(n - 1), by + bh + 20), "JAN 5", font=f, fill=GOLD, anchor="ma")
    if m >= il + 1:
        x, y = P[il]; d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=WHITE, outline=XRED, width=6)
        pop_pill(im, f"DEC 15 · {SPX_LOW:,.0f}", XRED, WHITE, (x - 40, y + 30), t, a + 1.0, 28, "c")
    if m >= len(P):
        x, y = P[-1]; d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=WHITE, outline=GREEN, width=6)
        pop_pill(im, f"MON · {SPX_MON:,.0f}", GREEN, INK, (x - 26, y - 34), t, a + 1.5, 28, "r")
        tn = a + 1.8
        if t >= tn:
            xn, yn = X(len(ys)), Y(SPX_NOW); dashed(im, x, xn, y, (230, 210, 160, 200), w=3, dash=8)
            d.line([(x, y), (xn, yn)], fill=(230, 210, 160), width=4); d.ellipse([xn - 10, yn - 10, xn + 10, yn + 10], fill=GOLD)
            pop_pill(im, f"NOW {SPX_NOW:,.0f}", (60, 72, 80), WHITE, (xn + 10, yn + 44), t, tn, 26, "r")
    tw = at_word(5, "four up")
    if t >= tw - 0.05:
        p = back(prog(t, tw, 0.35)); nb = big_num(f"+{RUN:.1f}%", 120, GREEN); s = scaled(nb, lerp(1.3, 1, p))
        paste_with_shadow(im, s, (PX + 40, PY + 78 + (nb.height - s.height) / 2), alpha=min(1, p * 3), blur=12, off=(0, 6), op=0.7)
        alpha_paste(im, small("4 STRAIGHT UP DAYS", 30, WHITE, "black"), (PX + 46 + nb.width + 24, PY + 112), min(1, p * 3))
        alpha_paste(im, small("FROM THE DEC 15 LOW", 26, MUTED, "black"), (PX + 46 + nb.width + 24, PY + 152), min(1, p * 3))
    return im

# ---------- 4: live board + sentiment ----------
def tick_row(sym, name, val, ch, w=960):
    r = rrect(w, 132, 22, (20, 30, 34, 245)); dr = ImageDraw.Draw(r); dr.rounded_rectangle([0, 0, w - 1, 131], 22, outline=(54, 70, 74, 255), width=2)
    b = pill_img(sym, (40, 56, 60), WHITE, size=30); r.alpha_composite(b, (24, 24))
    dr.text((24, 84), name, font=font("semi", 26), fill=MUTED)
    dr.text((w - 300, 66), val, font=font("black", 60), fill=WHITE, anchor="rm")
    col = XRED if ch < -0.05 else (GREEN if ch > 0.05 else MUTED)
    if sym == "10Y" and abs(ch) < 0.5: col = MUTED
    cp = pill_img("FLAT" if col == MUTED else f"{ch:+.2f}%".replace("-", "−"), col, WHITE if col != MUTED else INK, size=40); r.alpha_composite(cp, (w - 24 - cp.width, int((132 - cp.height) / 2)))
    return r
def gauge(w, h, val):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx, cy, R = w / 2, h - 30, min(w / 2 - 20, h - 50)
    cols = [(196, 52, 52), (226, 120, 70), (150, 156, 160), (120, 190, 110), (40, 170, 100)]; bands = [0, 25, 45, 55, 75, 100]
    for k in range(5):
        a0 = 180 + bands[k] * 1.8; a1 = 180 + bands[k + 1] * 1.8
        d.arc([cx - R, cy - R, cx + R, cy + R], a0 + 0.8, a1 - 0.8, fill=cols[k] + (255,), width=46)
    ang = math.radians(180 + val * 1.8); x2, y2 = cx + (R - 60) * math.cos(ang), cy + (R - 60) * math.sin(ang)
    d.line([(cx, cy), (x2, y2)], fill=WHITE, width=10); d.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill=WHITE)
    f = font("black", 24)
    if False: d.text((cx - R + 10, cy + 6), "EXTREME FEAR", font=f, fill=MUTED, anchor="la")
    if False: d.text((cx + R - 10, cy + 6), "EXTREME GREED", font=f, fill=MUTED, anchor="ra")
    return im
def sc4(t):
    im = photo_bg(4, t); a = scene_start(4)
    alpha_paste(im, pill_img("● LIVE · " + ASOF_HM, XRED, WHITE, size=30), (PX + 30, PY - 10))
    rows = [("SPX", "S&P 500", f"{SPX_NOW:,.2f}", SPX_CH, "S and P"), ("NDX", "NASDAQ 100", f"{NDX_NOW:,.0f}", NDX_CH, "Nasdaq"),
            ("10Y", "10-YEAR TREASURY YIELD", f"{TNX_NOW:.2f}%", TNX_CH, "ten-year")]
    tf = TL["segs"][7]["t0"] - 0.1; lift = eo(prog(t, tf, 0.45))
    for k, (s, nme, v, ch, word) in enumerate(rows):
        tk = at_word(6, word) - 0.15; p = eo(prog(t, tk, 0.35))
        if p <= 0: continue
        r = tick_row(s, nme, v, ch); sc_ = lerp(1, 0.8, lift)
        rr = scaled(r, sc_); y = PY + lerp(70, 40, lift) + k * lerp(150, 116, lift)
        paste_with_shadow(im, rr, ((VW - rr.width) / 2 + (1 - p) * 90, y), alpha=p, blur=12, off=(0, 6), op=0.6)
    if t >= tf:
        p = eo(prog(t, tf, 0.45)); g = gauge(560, 300, 40 * eo(prog(t, tf + 0.2, 0.9)))
        c = panel(PW, 360); alpha_paste(c, g, ((PW - 560) / 2, 16))
        lb = pill_img("FEAR", (226, 120, 70), INK, size=44); alpha_paste(c, lb, (PW - lb.width - 40, 40))
        s_ = small("CNN FEAR & GREED ≈ 40 · MON CLOSE", 28, MUTED, "black"); alpha_paste(c, s_, ((PW - s_.width) / 2, 314))
        paste_with_shadow(im, c, (PX, PY + 400 + (1 - p) * 60), alpha=p, blur=16, off=(0, 10))
    return im

# ---------- 5: tomorrow's core PCE, two branches ----------
def sc5(t):
    im = photo_bg(5, t); a = scene_start(5)
    top = panel(PW, 250); dt_ = ImageDraw.Draw(top)
    alpha_paste(top, pill_img("WED DEC 23 · 8:30 AM ET", GOLD, INK, size=32), (30, 26))
    dt_.text((30, 100), "CORE PCE · NOVEMBER", font=font("black", 52), fill=WHITE)
    dt_.text((30, 172), "FORECASTS ≈ +0.2% M/M  ·  OCT WAS +0.3%", font=font("semi", 32), fill=MUTED)
    p0 = eo(prog(t, a - 0.1, 0.4)); paste_with_shadow(im, top, (PX, PY - 40 + (1 - p0) * 40), alpha=p0, blur=14, off=(0, 8))
    cx = VW / 2; yb = PY + 220
    for k, (li, title, big, col, lines) in enumerate(((9, "HOTTER", "≥ 0.3%", XRED, ["JAN HIKE CASE ↑", "YIELDS ↑", "HEADWIND FOR SANTA"]),
                                                       (10, "COOLER", "< 0.2%", GREEN, ["FED CAN WAIT", "PRESSURE EASES", "DOOR STAYS OPEN"]))):
        tk = TL["segs"][li]["t0"] - 0.1; p = eo(prog(t, tk, 0.45))
        if p <= 0: continue
        x = PX + k * (PW / 2 + 10); w = PW / 2 - 10; xc = x + w / 2
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        ex = lerp(cx, xc, p); dl.line([(cx, yb), (cx, yb + 40), (ex, yb + 40), (ex, yb + 40 + 50 * p)], fill=col + (255,), width=6, joint="curve")
        im.alpha_composite(lay)
        c = rrect(int(w), 400, 26, (18, 26, 30, 246)); dc = ImageDraw.Draw(c); dc.rounded_rectangle([0, 0, int(w) - 1, 399], 26, outline=col + (255,), width=4)
        dc.text((w / 2, 30), title, font=font("black", 40), fill=col, anchor="ma")
        nb = big_num(big, 96, col); nb = scaled(nb, min(1, (w - 40) / nb.width)); alpha_paste(c, nb, ((w - nb.width) / 2, 86))
        for j, ln in enumerate(lines): dc.text((w / 2, 228 + j * 54), ln, font=font("black", 32), fill=WHITE, anchor="ma")
        paste_with_shadow(im, c, (x, yb + 90 + (1 - p) * 60), alpha=p, blur=16, off=(0, 10))
    if t >= TL["segs"][9]["t0"]:
        s = small("SCENARIOS, NOT PREDICTIONS", 28, MUTED, "black"); alpha_paste(im, s, ((VW - s.width) / 2, yb + 500))
    return im

# ---------- 6: the question ----------
def sc6(t):
    im = photo_bg(6, t); a = scene_start(6)
    for k, (txt, sub, col) in enumerate((("YES", "SANTA RALLY", GREEN), ("NO", "BEARS", XRED))):
        tk = a + 0.1 + k * 0.25; p = eo(prog(t, tk, 0.35)); c = panel(470, 300, 26)
        nm = big_num(txt, 130, col); alpha_paste(c, nm, ((470 - nm.width) / 2, 90))
        s = small(sub, 30, MUTED, "black"); alpha_paste(c, s, ((470 - s.width) / 2, 36))
        if t >= tk - 0.05: paste_with_shadow(im, c, (PX + k * 550, PY + 60 + (1 - p) * 60), alpha=p, blur=18, off=(0, 12))
    tq = at_word(11, "Tell")
    if t >= tq: pop_pill(im, "TELL ME BELOW ↓", GOLD, INK, (VW / 2, PY + 430), t, tq, 50, "c")
    tn = at_word(11, "Not")
    if t >= tn:
        c = small("NOT FINANCIAL ADVICE · EDUCATIONAL ONLY", 32, WHITE, "black"); alpha_paste(im, c, ((VW - c.width) / 2, PY + 560), min(1, (t - tn) / 0.2))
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
    tag = pill_img("MARKET MIND", GOLD, INK, size=30); alpha_paste(im, tag, (40, 160))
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
