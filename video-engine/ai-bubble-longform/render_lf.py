"""Long-form AI-bubble video, 16:9 1920x1080. Usage:
  python3 render_lf.py all | scene <k> | preview <g> out.png | cuts
"""
import os, sys, json, math, datetime
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from engine import *

TL = json.load(open(os.path.join(HERE, "timeline.json")))
HIST = json.load(open(os.path.join(HERE, "hist.json")))
SRC = os.path.join(HERE, "src"); RAW = os.path.join(HERE, "raw")
LOGOS = os.path.join(HERE, "..", "week", "logos"); IMG = os.path.join(HERE, "..", "img", "raw")

# ---------------- timeline ----------------
LEAD = 0.15; TURN = 5
LEADX = {13: 1.9, 25: 1.9, 33: 1.9, 52: 1.9, 6: 0.6, 39: 0.6, 46: 0.6}
TIGHT = {1, 2, 3}                      # hook montage: tighter cut timing
HARD = set()                           # no hard cuts / white flashes (Ilia: jumps between screens are annoying)
COVER = 1.8                            # thumbnail shown as the first 1.8 s (Ilia can't upload a custom thumbnail)
def build_cuts():
    cuts = [COVER]; starts = []
    for i, ln in enumerate(TL["lines"]):
        s = cuts[-1] + (0.3 if i == 0 else LEADX.get(i, LEAD)); starts.append(s); e = s + ln["dur"]
        pad = 1.1 if i == TURN - 1 else (0.12 if i + 1 in TIGHT else 0.3)
        grid = 0.25 if i + 1 in TIGHT else 0.5
        cuts.append(math.ceil((e + pad) / grid) * grid)
    cuts[-1] += 2.0
    return cuts, starts
CUTS, STARTS = build_cuts(); END = CUTS[-1]
def cap(i, k): c = TL["lines"][i]["caps"][k]; return STARTS[i] + c["a"], STARTS[i] + c["b"]
def S0(i): return CUTS[i]
def S1(i): return CUTS[i + 1]
def at_frac(i, frac): return STARTS[i] + TL["lines"][i]["dur"] * frac
def at_word(i, word):
    txt = TL["lines"][i]["text"]; j = txt.find(word)
    return at_frac(i, max(0, j) / len(txt))

_c = {}
# ---------------- photos ----------------
PH = {"nvcampus": (os.path.join(RAW, "nvcampus.jpg"), "Nvidia campus: Dicklyon · CC BY-SA 4.0"),
      "pp": (os.path.join(RAW, "pointpleasant.jpg"), "Point Pleasant, Mason County WV: Brian M. Powell · CC BY-SA 3.0"),
      "nasdaq": (os.path.join(IMG, "nasdaq.jpg"), "Nasdaq Tower: Nielsoncaetanosalmeron · CC BY 4.0"),
      "dc": (os.path.join(IMG, "dc.jpg"), "Utah Data Center: Swilsonmc · CC BY-SA 3.0"),
      "oraclehq": (os.path.join(RAW, "oraclehq.jpg"), "Oracle HQ: Håkan Dahlström · CC BY 2.0")}
CRED = {"huang": "Jensen Huang: Anderseidesvik · CC BY-SA 4.0", "kress": "Colette Kress: SiliconANGLE theCUBE · CC BY 4.0"}
def photo(key):
    k = ("ph", key)
    if k not in _c: _c[k] = ImageOps.exif_transpose(Image.open(PH[key][0])).convert("RGB")
    return _c[k]
def cover_fit(im, w, h, fx=0.5, fy=0.5):
    s = max(w / im.width, h / im.height); im2 = im.resize((max(w, int(im.width * s + 0.5)), max(h, int(im.height * s + 0.5))), Image.LANCZOS)
    x = int((im2.width - w) * fx); y = int((im2.height - h) * fy)
    return im2.crop((x, y, x + w, y + h))
@functools.lru_cache(None)
def hgrad(x0, x1, a0, a1, col=(4, 7, 14)):
    a = np.clip((np.arange(W) - x0) / max(1, x1 - x0), 0, 1); a = (a0 + (a1 - a0) * a) * 255
    im = Image.new("RGBA", (W, H), col + (0,)); im.putalpha(Image.fromarray(np.repeat(a[None, :], H, 0).astype(np.uint8)))
    return im
def photo_bg(key, g, t0, t1, dark=0.55, fx=0.5, fy=0.5, tint=(8, 12, 26), z=(1.0, 1.08), blur=0, left=True):
    k = ("bg", key, dark, fx, fy, tint, blur)
    if k not in _c:
        big = cover_fit(photo(key), int(W * 1.1), int(H * 1.1), fx, fy)
        big = ImageEnhance.Color(big).enhance(0.85)
        if blur: big = big.filter(ImageFilter.GaussianBlur(blur))
        _c[k] = Image.blend(big, Image.new("RGB", big.size, tint), dark)
    big = _c[k]; p = clamp((g - t0) / max(0.1, t1 - t0))
    zz = lerp(z[0], z[1], eio(p)); cx, cy = big.width / 2, big.height / 2
    box = (cx - W / (2 * zz), cy - H / (2 * zz), cx + W / (2 * zz), cy + H / (2 * zz))
    im = big.resize((W, H), Image.BILINEAR, box=box).convert("RGBA")
    im.alpha_composite(grad_mask(0, 180, 0.0, 0.6, top=True)); im.alpha_composite(grad_mask(640, 1080, 0.0, 0.8))
    if left: im.alpha_composite(hgrad(0, 1100, 0.7, 0.0))
    return im.convert("RGB")
def navy(g):
    base = bg_navy().copy()
    return base
def rim_paste(base, im, xy, col=HONEY, a=1.0):
    al = im.getchannel("A"); rim = Image.new("RGBA", im.size, col + (0,))
    rim.putalpha(al.filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * 0.8 * a)))
    alpha_paste(base, rim, xy); alpha_paste(base, im, xy, a)
def cutout(name, h, fade=220, lfade=0):
    k = ("cut", name, h, lfade)
    if k not in _c:
        im = Image.open(os.path.join(SRC, name + "_cut.png")).convert("RGBA"); im = im.crop(im.getbbox())
        im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
        if fade:
            a = np.asarray(im.getchannel("A"), np.float32); fd = np.clip((h - np.arange(h)) / float(fade), 0, 1)[:, None]
            if lfade: fd = fd * np.clip(np.arange(im.width) / float(lfade), 0, 1)[None, :]
            im.putalpha(Image.fromarray((a * fd).astype(np.uint8)))
        _c[k] = im
    return _c[k]
def logo(sym, s=96):
    k = ("logo", sym, s)
    if k not in _c:
        chip = rrect(s, s, int(s * 0.2), (255, 255, 255, 255))
        p = os.path.join(LOGOS, sym + ".png")
        if os.path.exists(p):
            im = Image.open(p).convert("RGBA"); a = im.getchannel("A")
            bb = ImageOps.invert(im.convert("L")).point(lambda v: 255 if v > 18 else 0).getbbox() if a.getextrema()[0] == 255 else a.getbbox()
            if bb: im = im.crop(bb)
            im.thumbnail((int(s * 0.78), int(s * 0.78)), Image.LANCZOS)
            alpha_paste(chip, im, ((s - im.width) // 2, (s - im.height) // 2))
        else:
            f = font("black", int(s * 0.26)); tw, th_, bb = text_size(sym, f)
            ImageDraw.Draw(chip).text(((s - tw) / 2 - bb[0], (s - th_) / 2 - bb[1]), sym, font=f, fill=(0, 70, 160))
        _c[k] = chip
    return _c[k]

# ---------------- stamps ----------------
def stamp_img(text, sub, col, size=120):
    k = ("stamp", text, sub, col, size)
    if k in _c: return _c[k]
    f = font("black", size); fs = font("xbold", int(size * 0.34))
    tw, th_, b = text_size(text, f); sw, sh, sb = text_size(sub, fs)
    w = max(tw, sw) + 90; h = th_ + sh + 110
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 4, w - 5, h - 5], 18, fill=(10, 12, 20, 150), outline=col + (255,), width=9)
    d.rounded_rectangle([20, 20, w - 21, h - 21], 10, outline=col + (170,), width=3)
    d.text(((w - tw) / 2 - b[0], 40 - b[1]), text, font=f, fill=col)
    d.text(((w - sw) / 2 - sb[0], 40 + th_ + 26 - sb[1]), sub, font=fs, fill=IVORY)
    _c[k] = im; return im
def slam(base, im, cx, cy, g, t0, rot=-5, dur=0.22):
    p = prog(g, t0, dur)
    if p <= 0: return
    s = lerp(1.7, 1.0, eo(p)) if p < 1 else 1.0
    im2 = scaled(im, s).rotate(rot, expand=True, resample=Image.BICUBIC)
    sh = (1 - prog(g, t0 + dur, 0.25)) * 6 * math.sin(g * 90) if p >= 1 else 0
    paste_with_shadow(base, im2, (cx - im2.width / 2 + sh, cy - im2.height / 2), alpha=min(1, p * 2.5), blur=20, off=(0, 14), op=0.6)

# ---------------- overlays ----------------
def tracker(base, i):
    from lines import CHAPTERS
    c = max(k for k in CHAPTERS if k <= i); n = {6: 1, 13: 2, 25: 3, 33: 4, 39: 5, 46: 6, 52: 7}[c]
    f1 = font("black", 26); f2 = font("xbold", 24); a = f"{n}/7"; b = CHAPTERS[c]
    wa = text_size(a, f1)[0]; wb = text_size(b, f2)[0]
    im = rrect(wa + wb + 64, 48, 8, (8, 12, 22, 210)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, wa + 28, 47], 8, fill=HONEY); d.text((14, 9), a, font=f1, fill=INK); d.text((wa + 44, 11), b, font=f2, fill=IVORY)
    alpha_paste(base, im, (W - im.width - 40, 44))
def overlays(base, g, i, src=None, src_t=None, cred=None, caps=True, cap_y=800, cap_w=1000, bugon=True):
    if bugon: bug(base, g, topic="AI BUBBLE?", sub="DATA AS OF DEC 11, 2026")
    if bugon and i >= 6: tracker(base, i)
    if src: source_tag(base, g, src_t if src_t is not None else S0(i) + 0.1, src)
    if cred: credit(base, cred, y=H - 52)
    if caps:
        cs = TL["lines"][i]["caps"]
        for k, c in enumerate(cs):
            if not c["cap"].strip(): continue
            a, b = STARTS[i] + c["a"], STARTS[i] + c["b"]
            end = (STARTS[i] + cs[k + 1]["a"] - 0.06) if k + 1 < len(cs) else max(b + 0.25, S1(i) - 0.02)
            caption(base, g, a - 0.05, end, c["cap"], y=cap_y, size=66, maxw=cap_w)

# ---------------- scenes ----------------
def sc0(g):      # Huang: quit -> came back
    i = 0; base = photo_bg("nvcampus", g, S0(i), S1(i) + 1, dark=0.6, blur=4, fy=0.35, tint=(6, 14, 10))
    hu = cutout("huang", 1010, fade=300, lfade=200)
    s = lerp(1.0, 1.05, eio(clamp((g - S0(i)) / 4.5)))
    im = scaled(hu, s); x = 1660 - im.width / 2; y = H - im.height + 30
    rim_paste(base, im, (x, y), col=(150, 200, 120), a=0.55 * min(1, (g - S0(i)) / 0.25 + 0.2))
    alpha_paste(base, grad_mask(860, 1080, 0.0, 0.9), (0, 0))
    tf = at_word(i, "came") - 0.05
    if g < tf:
        slam(base, stamp_img("RESIGNED", "NOV 12, 2026", RED), 560, 380, g, STARTS[i] + 0.35)
    else:
        p = prog(g, tf, 0.24)
        st = stamp_img("RESIGNED", "NOV 12, 2026", RED) if p < 0.5 else stamp_img("REINSTATED", "NOV 23, 2026", GREEN)
        sx = abs(1 - 2 * p) if p < 1 else 1
        im2 = st.resize((max(2, int(st.width * max(0.02, sx))), st.height), Image.BICUBIC).rotate(-5 if p < 0.5 else -3, expand=True, resample=Image.BICUBIC)
        paste_with_shadow(base, im2, (560 - im2.width / 2, 380 - im2.height / 2), blur=20, off=(0, 14), op=0.6)
        pill(base, "11 DAYS", 560, 590, tf + 0.5, g, bg=HONEY, fg=INK, size=48, ha="center")
    overlays(base, g, i, src="SEC 8-K FILINGS · NVIDIA", cred=CRED["huang"] + " · " + PH["nvcampus"][1])
    return base

def pin_card():
    k = ("pincard",)
    if k in _c: return _c[k]
    w, h = 620, 230; im = rrect(w, h, 22, (250, 250, 248, 245)); d = ImageDraw.Draw(im)
    d.ellipse([34, 44, 104, 114], fill=RED); d.polygon([(40, 96), (98, 96), (69, 150)], fill=RED); d.ellipse([56, 66, 82, 92], fill=WHITE)
    d.text((132, 40), "MASON COUNTY", font=font("black", 50), fill=INK)
    d.text((132, 102), "WEST VIRGINIA", font=font("xbold", 34), fill=(60, 60, 60))
    d.rounded_rectangle([34, 162, w - 34, 206], 8, fill=INK)
    d.text((52, 167), "NSCALE · 8 GW AI CAMPUS", font=font("black", 28), fill=HONEY)
    _c[k] = im; return im
def sc1(g):      # $45B data center stalled
    i = 1; base = photo_bg("pp", g, S0(i), S1(i) + 1, dark=0.5, fy=0.45, tint=(10, 12, 24), z=(1.06, 1.0))
    counter(base, 90, 250, g, S0(i) + 0.05, 0, 45, dec=0, size=230, prefix="$", suffix="B", dur=0.6, col1=HONEY)
    slam(base, stamp_img("PAUSED", "DEC 9, 2026", RED, size=104), 380, 640, g, at_word(i, "stalled") - 0.1, rot=-6)
    pop_in(base, pin_card(), 1180, 300, g, S0(i) + 0.35, rot=2)
    overlays(base, g, i, src="NSCALE STATEMENT VIA BLOOMBERG · DEC 9–10", cred=PH["pp"][1], cap_y=860)
    return base
def pop_in(base, card, x, y, g, t0, dur=0.35, rot=0.0):
    p = prog(g, t0, dur)
    if p <= 0: return
    im = scaled(card, lerp(0.8, 1.0, back(p))) if p < 1 else card
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    paste_with_shadow(base, im, (x + (card.width - im.width) / 2, y + (card.height - im.height) / 2 + lerp(40, 0, eo(p))), alpha=min(1, p * 3), blur=24, off=(0, 18), op=0.6)

def sc2(g):      # Anthropic IPO
    i = 2; base = photo_bg("nasdaq", g, S0(i), S1(i) + 1, dark=0.62, fy=0.3, tint=(6, 18, 36), blur=5)
    lg = logo("ANT", 210); pop_in(base, lg, 90, 230, g, S0(i) + 0.05)
    t0 = S0(i) + 0.45
    lab = "IPO PRICE" if g < t0 + 0.9 else "FIRST TRADE"
    if g >= S0(i) + 0.1: pill(base, lab, 340, 222, S0(i) + 0.1, g, bg=IVORY, fg=INK, size=34)
    if g >= S0(i) + 0.1:
        counter(base, 335, 280, g, t0 + 0.9, 83.00, 111.50, dec=2, size=170, prefix="$", dur=0.7, col0=IVORY, col1=GREEN) if g >= t0 + 0.9 \
            else counter(base, 335, 280, g, t0 - 0.3, 0, 83.00, dec=2, size=170, prefix="$", dur=0.4, col1=IVORY)
    pill(base, "LARGEST IPO EVER", 90, 520, at_word(i, "biggest") - 0.1, g, bg=HONEY, fg=INK, size=56)
    pill(base, "NOV 19, 2026", 90, 620, at_word(i, "biggest") + 0.3, g, bg=(30, 36, 52), fg=IVORY, size=36)
    overlays(base, g, i, src="NPR · FOX BUSINESS · NOV 19", cred=PH["nasdaq"][1], cap_y=860)
    return base

# ---- the split chart (scenes 3-4) ----
def pct_series(sym, d0="2026-09-01", peak="2026-10-06"):
    v = [(d, c) for d, c in HIST[sym] if d >= d0]; pk = dict(HIST[sym])[peak]
    return [(d, (c / pk - 1) * 100) for d, c in v]
SP = pct_series("GSPC"); NV = pct_series("NVDA")
CH = (790, 150, 1840, 900)      # chart box
YR = (8, -56)
def ch_xy(j, n, v, box=CH):
    x0, y0, x1, y1 = box; x0 += 80
    return x0 + (x1 - x0) * j / (n - 1), y0 + (y1 - y0) * (YR[0] - v) / (YR[0] - YR[1])
def chart_static():
    if "chs" in _c: return _c["chs"]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = CH
    d.rounded_rectangle([x0 - 40, y0 - 60, x1 + 30, y1 + 70], 24, fill=(14, 20, 36, 220), outline=(40, 52, 80, 255), width=2)
    f = font("semi", 24)
    for v in range(0, -60, -10):
        _, y = ch_xy(0, 2, v)
        d.line([(x0, y), (x1, y)], fill=(255, 255, 255, 60 if v == 0 else 22), width=2 if v == 0 else 1)
        d.text((x0 + 8, y - 32), f"{v}%" if v else "0%", font=f, fill=MUTED)
    n = len(SP); dates = [d_ for d_, _ in SP]
    for j, d_ in enumerate(dates):
        if j and d_[5:7] != dates[j - 1][5:7] or j == 0:
            x, _ = ch_xy(j, n, 0)
            d.text((x + 6, y1 + 18), datetime.date.fromisoformat(d_).strftime("%b").upper(), font=font("xbold", 24), fill=MUTED)
            d.line([(x, y1), (x, y1 + 12)], fill=(255, 255, 255, 50), width=2)
    jp = dates.index("2026-10-06"); x, y = ch_xy(jp, n, 0)
    d.line([(x, y0 - 20), (x, y1)], fill=HONEY + (90,), width=2)
    pk = pill_img("OCT 6 PEAK", HONEY, INK, size=24); alpha_paste(im, pk, (x - pk.width / 2, y0 - 50))
    _c["chs"] = im; return im
def draw_line(layer, pts, col, w=7):
    if len(pts) < 2: return
    S = 2; big = Image.new("RGBA", (W * S // 2 * 2 // 2, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    sh = [(x + 5, y + 9) for x, y in pts]
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(glow)
    dg.line(pts, fill=col + (150,), width=w + 14, joint="curve"); glow = glow.filter(ImageFilter.GaussianBlur(10))
    depth = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(depth)
    dd.line(sh, fill=mix(col, (0, 0, 0), 0.6) + (230,), width=w + 2, joint="curve")
    layer.alpha_composite(glow); layer.alpha_composite(depth)
    d.line(pts, fill=col + (255,), width=w, joint="curve")
def chart_frame(g):
    base = navy(g); n = len(SP)
    zz = lerp(1.0, 1.035, eio(clamp((g - S0(3)) / (S1(4) - S0(3)))))
    lay = chart_static().copy()
    pa = eo(prog(g, S0(3) + 0.25, 2.4)); pb = eio(prog(g, S0(4) + 0.3, 2.6))
    ka = max(2, int(pa * n)); kb = max(2, int(pb * n)) if g >= S0(4) + 0.3 else 0
    A = [ch_xy(j, n, v) for j, (_, v) in enumerate(SP[:ka])]
    B = [ch_xy(j, n, v) for j, (_, v) in enumerate(NV[:kb])] if kb else []
    if B:   # red gap fill between the lines
        m = min(len(A), len(B)); poly = A[:m] + B[:m][::-1]
        fill = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(fill).polygon(poly, fill=RED + (int(70 * pb),)); lay.alpha_composite(fill)
    draw_line(lay, A, BLUE);
    if B: draw_line(lay, B, RED)
    f = font("black", 30)
    for P, col, lab, show in ((A, BLUE, "S&P 500", pa > 0.05), (B, RED, "NVIDIA", bool(B))):
        if not show or not P: continue
        x, y = P[-1]; d = ImageDraw.Draw(lay)
        d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=col + (255,), outline=WHITE, width=3)
        tag = pill_img(lab, col, INK if col == BLUE else WHITE, size=26); alpha_paste(lay, tag, (x - tag.width - 22, y - 60))
    if B and g >= S0(4) + 3.0:   # teaser markers for chapter 3
        dates = [d_ for d_, _ in NV]
        for k, (dt, lab, col, dy) in enumerate([("2026-11-12", "NOV 12 · CEO QUITS", RED, -70), ("2026-11-20", "NOV 20 · −14%", RED, 34), ("2026-11-23", "NOV 23 · CEO BACK +31%", GREEN, -84)]):
            t0 = S0(4) + 3.1 + k * 0.9; p = prog(g, t0, 0.25)
            if p <= 0: continue
            j = dates.index(dt); x, y = ch_xy(j, len(NV), NV[j][1]); d = ImageDraw.Draw(lay)
            r = 9 + 6 * (1 - eo(p)); d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE, outline=col, width=4)
            tg = scaled(pill_img(lab, col, WHITE if col == RED else INK, size=24), lerp(0.6, 1, back(p)))
            xx = (x - tg.width - 40) if k == 0 else min(CH[2] - tg.width, max(CH[0], x - tg.width / 2 - (120 if k == 1 else 0)))
            if k == 0: dy = -tg.height / 2
            d.line([(x, y), (xx + tg.width / 2, y + dy + tg.height / 2)], fill=col + (200,), width=2)
            paste_with_shadow(lay, tg, (xx, y + dy), alpha=min(1, p * 3), blur=8, off=(0, 4), op=0.5)
    if zz > 1:
        cw, chh = W / zz, H / zz; cx, cy = 1300, 560
        lay = lay.resize((W, H), Image.BILINEAR, box=(cx - cw * (cx / W), cy - chh * (cy / H), cx + cw * (1 - cx / W), cy + chh * (1 - cy / H)))
    base = base.convert("RGBA"); base.alpha_composite(lay); base = base.convert("RGB")
    # left column: counters
    if g >= S0(3) + 0.2:
        d = ImageDraw.Draw(base); d.text((90, 175), "S&P 500 FROM PEAK", font=font("xbold", 34), fill=BLUE)
        counter(base, 84, 220, g, S0(3) + 0.3, 0, SP[-1][1], dec=1, suffix="%", size=132, dur=2.3, col0=IVORY, col1=BLUE)
    if g >= S0(4) + 0.3:
        d = ImageDraw.Draw(base); d.text((90, 430), "NVIDIA FROM PEAK", font=font("xbold", 34), fill=RED)
        counter(base, 84, 475, g, S0(4) + 0.35, 0, NV[-1][1], dec=1, suffix="%", size=132, dur=2.5, col0=IVORY, col1=RED)
    return base
def sc3(g):
    base = chart_frame(g); overlays(base, g, 3, src="YAHOO FINANCE · DAILY CLOSES TO DEC 11", cap_y=740, cap_w=600); return base
def sc4(g):
    base = chart_frame(g); overlays(base, g, 4, src="YAHOO FINANCE · DAILY CLOSES TO DEC 11", src_t=S0(3) + 0.1, cap_y=740, cap_w=600); return base

# ---- the turn: what I pulled + three questions ----
IX = [(d, c) for d, c in HIST["IXICd"] if "1995-01-01" <= d <= "2002-12-31"]
def bubble_ghost():
    if "ghost" in _c: return _c["ghost"]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    vs = [c for _, c in IX]; mx = max(vs); n = len(vs)
    pts = [(80 + 1760 * j / (n - 1), 1000 - 760 * v / mx) for j, v in enumerate(vs)][::3]
    d.line(pts, fill=HONEY + (55,), width=5, joint="curve")
    d.text((90, 960), "NASDAQ 1995–2002", font=font("xbold", 26), fill=HONEY + (70,))
    _c["ghost"] = im; return im
def qcard(num, title, sub, lit=0.0):
    w, h = 1240, 156; im = rrect(w, h, 24, (19, 25, 40, 240)); d = ImageDraw.Draw(im)
    if lit > 0: d.rounded_rectangle([0, 0, w - 1, h - 1], 24, outline=HONEY + (int(255 * lit),), width=6)
    d.rounded_rectangle([28, 28, 128, 128], 18, fill=HONEY); n_ = font("black", 72); tw, th_, b = text_size(num, n_)
    d.text((78 - tw / 2 - b[0], 78 - th_ / 2 - b[1]), num, font=n_, fill=INK)
    d.text((166, 26), title, font=font("black", 60), fill=IVORY)
    d.text((168, 100), sub, font=font("semi", 32), fill=MUTED)
    return im
CHIPS = [("PRICES", "20 STOCKS · DAILY", BLUE), ("SPENDING", "$720B+ CAPEX", HONEY), ("DEBT", "$680B AI DEBT", RED), ("BUBBLES", "1989 · 2000", GREEN)]
def sc5(g):
    i = 5; base = navy(g).convert("RGBA")
    gp = eio(prog(g, S0(i), S1(i) - S0(i))); gh = bubble_ghost()
    cw = int(80 + 1760 * gp); base.alpha_composite(gh.crop((0, 0, max(1, cw), H)), (0, 0)) if cw > 1 else None
    base = base.convert("RGB")
    a1 = cap(i, 1)[0]; qa, qb = cap(i, 2)
    seg = "Is it already popping? Is the money real?"
    tq = [qa, qa + (qb - qa) * seg.find("Is the money") / len(seg), cap(i, 3)[0]]
    t_last = cap(i, 4)[0]
    if g < a1 + 0.4:   # chips
        out = eo(prog(g, a1, 0.4))
        for k, (a, b, col) in enumerate(CHIPS):
            t0 = STARTS[i] + [0.0, 0.9, 1.7, 2.6][k]
            p = prog(g, t0, 0.3)
            if p <= 0: continue
            card = rrect(400, 230, 24, (19, 25, 40, 245)); d = ImageDraw.Draw(card)
            d.rounded_rectangle([0, 0, 399, 229], 24, outline=col + (255,), width=5)
            d.text((32, 36), a, font=font("black", 64), fill=col); d.text((34, 130), b, font=font("xbold", 34), fill=IVORY)
            x = 90 + k * 445; y = 330 + lerp(60, 0, back(p)) - out * 900
            paste_with_shadow(base, card, (x, y), alpha=min(1, p * 3) * (1 - out), blur=22, off=(0, 16), op=0.6)
    else:
        rows = [("1", "THE HIDDEN CRASH", "Is it already popping?"), ("2", "FOLLOW THE MONEY", "Is the money real?"), ("3", "2000 OR 1998?", "Bubble top, or one more leg up?")]
        for k, (nm, ti, sb) in enumerate(rows):
            t0 = max(a1 + 0.45 + k * 0.25, tq[k] - 0.1) if k else a1 + 0.45
            lit = 0.0
            if k == 2 and g >= t_last: lit = 0.6 + 0.4 * math.sin((g - t_last) * 5)
            card = qcard(nm, ti, sb, lit)
            card_swing(base, card, 340 + card.width / 2, 250 + k * 200 + card.height / 2, g, t0, dur=0.55, from_angle=-75, tilt=0)
        if g >= t_last:
            p = prog(g, t_last + 0.1, 0.25)
            im = pill_img("MATTERS MOST", HONEY, INK, size=40).rotate(-4, expand=True, resample=Image.BICUBIC)
            paste_with_shadow(base, scaled(im, lerp(0.6, 1, back(p))), (1430, 645), alpha=min(1, p * 3))
    overlays(base, g, i, cap_y=850, cap_w=1300)
    return base

exec(open(os.path.join(HERE, "body.py")).read())
SCENES = [sc0, sc1, sc2, sc3, sc4, sc5] + BODY
assert len(SCENES) == len(TL["lines"]), (len(SCENES), len(TL["lines"]))

# ---------------- cover + transitions (no dissolves, no flashes: designed moves) ----------------
COVER_IMG = Image.open(os.path.join(HERE, "cover_1080.png")).convert("RGB")
def sc_cover(g):
    z = 1 + 0.025 * eio(clamp(g / (COVER + 0.8))); cw, ch = W / z, H / z
    return COVER_IMG.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))

def ss(x): x = clamp(x); return x * x * x * (x * (6 * x - 15) + 10)     # smootherstep
def _a(im): return np.asarray(im.convert("RGB"), dtype=np.float32)
def _im(a): return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
_YY, _XX = np.mgrid[0:H, 0:W].astype(np.float32)
_DIAG = _XX + (_YY - H / 2) * 0.32
_HON = np.array(HONEY, np.float32); _INKC = np.array((10, 14, 24), np.float32)

def tr_push(a, b, p):
    """cover-push: new scene slides over from the right with a soft shadow; old drifts left (parallax) and dims."""
    e = ss(p); A = _a(a); B = _a(b); off = int(round(W * (1 - e))); drift = int(round(W * 0.28 * e))
    out = np.empty_like(A); out[:, : W - drift] = A[:, drift:]; out[:, W - drift:] = A[:, -1:]
    out *= (1 - 0.45 * e)
    if off > 0:   # shadow cast to the left of the incoming edge
        sw = 90; x0 = max(0, off - sw)
        sh = np.linspace(1, 0.45, off - x0, dtype=np.float32)[None, :, None]; out[:, x0:off] *= sh
    out[:, off:] = B[:, : W - off]
    if 0 < off < W - 4: out[:, off:off + 4] = out[:, off:off + 4] * 0.3 + _HON * 0.7
    return _im(out)

def tr_sheet(a, b, p):
    """new scene rises like a sheet over the old one, which recedes (scale down + dim)."""
    e = ss(p); s_ = 1 - 0.07 * e
    base = a.convert("RGB").resize((int(W * s_), int(H * s_)), Image.BILINEAR)
    bg = Image.new("RGB", (W, H), (6, 9, 16)); bg.paste(base, ((W - base.width) // 2, (H - base.height) // 2))
    out = _a(bg) * (1 - 0.5 * e); y = int(round(H * (1 - e)))
    if y < H:
        sh = 70; y0 = max(0, y - sh)
        out[y0:y] *= np.linspace(1, 0.4, y - y0, dtype=np.float32)[:, None, None]
        out[y:] = _a(b)[: H - y]
        r = int(40 * (1 - e))
        if r > 1 and y < H - r:   # rounded top corners
            yy, xx = np.mgrid[0:r, 0:r].astype(np.float32)
            m = (np.hypot(r - xx, r - yy) > r)[:, :, None]
            for xs in (slice(0, r), slice(W - r, W)):
                blk = out[y:y + r, xs]; src = np.asarray(bg, np.float32)[y:y + r, xs] * (1 - 0.5 * e)
                mm = m if xs.start == 0 else m[:, ::-1]
                out[y:y + r, xs] = np.where(mm, src, blk)
    return _im(out)

def tr_slats(a, b, p, n=4):
    """vertical slats: alternate columns slide in from top and bottom, staggered, honey leading edge."""
    A = _a(a) * (1 - 0.35 * ss(p)); B = _a(b); out = A.copy(); cw = W / n; st = 0.1
    for j in range(n):
        x0, x1 = int(round(j * cw)), int(round((j + 1) * cw))
        e = ss((p - j * st) / (1 - (n - 1) * st))
        if e <= 0: continue
        h = int(round(H * e))
        if j % 2 == 0:
            out[:h, x0:x1] = B[H - h:, x0:x1]
            if h < H: out[max(0, h - 4):h, x0:x1] = _HON
        else:
            out[H - h:, x0:x1] = B[:h, x0:x1]
            if h < H: out[H - h:H - h + 4, x0:x1] = _HON
    return _im(out)

def tr_bar(a, b, p, band=150, ink=22):
    """chapter wipe: a diagonal honey band sweeps across and carries the new scene in behind it."""
    pos = lerp(-band - ink - 420, W + 420 + band, ss(p))
    m_all = np.clip((pos - _DIAG) / 2.0, 0, 1)[:, :, None]
    m_ink = np.clip((pos - band - _DIAG) / 2.0, 0, 1)[:, :, None]
    m_b = np.clip((pos - band - ink - _DIAG) / 2.0, 0, 1)[:, :, None]
    out = _a(a) * (1 - m_all) + _HON * (m_all - m_ink) + _INKC * (m_ink - m_b) + _a(b) * m_b
    return _im(out)

TR = {"push": (tr_push, 0.55), "sheet": (tr_sheet, 0.65), "slats": (tr_slats, 0.75), "bar": (tr_bar, 0.8)}
def trans_kind(k):
    if k == 0 or k in CHAPTERS: return "bar"            # cover -> hook, and every new chapter
    if k in TIGHT or k == 4: return "push"               # hook montage
    if k == TURN: return "slats"
    return ("push", "sheet", "push")[(k - chap_of(k)) % 3]
def tr_dur(k):
    kind = trans_kind(k); d = TR[kind][1]
    return 0.45 if (k in TIGHT and kind == "push") else d
def scene_img(k, g):
    if k < 0: return sc_cover(g)
    im = SCENES[k](g)
    return chap_mix(k, g, im) if k in CHAPCARD else im

def frame(g):
    if g < CUTS[0]: return sc_cover(g)
    for k in range(len(SCENES)):
        if CUTS[k] <= g < CUTS[k + 1] or k == len(SCENES) - 1:
            cur = scene_img(k, g); dz = tr_dur(k); p = (g - CUTS[k]) / dz
            if p < 1: cur = TR[trans_kind(k)][0](scene_img(k - 1, g), cur, p)
            return cur

def render_scene(k):
    os.makedirs(os.path.join(HERE, "scenes"), exist_ok=True)
    if k == -1:
        out = os.path.join(HERE, "scenes", "cover.mp4"); wr = Writer(out)
        for f in range(0, round(CUTS[0] * FPS)): wr.add(sc_cover(f / FPS))
        wr.close(); return out
    out = os.path.join(HERE, "scenes", f"s{k:02d}.mp4"); f0 = round(CUTS[k] * FPS); f1 = round(CUTS[k + 1] * FPS)
    wr = Writer(out)
    for f in range(f0, f1): wr.add(frame(f / FPS))
    wr.close(); return out

# foley cues for the audio script: (time, kind, gain)
def cues():
    E = []
    E.append((STARTS[0] + 0.35, "thump", 0.9)); tf = at_word(0, "came") - 0.05
    E.append((tf, "pop", 1.0)); E.append((tf + 0.5, "pop", 0.7))
    E.append((S0(1) + 0.05, "ticks", 1)); E.append((at_word(1, "stalled") - 0.1, "thump", 0.9)); E.append((S0(1) + 0.35, "pop", 0.7))
    E.append((S0(2) + 0.05, "pop", 0.7)); E.append((S0(2) + 1.35, "ticks", 1)); E.append((at_word(2, "biggest") - 0.1, "pop", 0.9))
    E.append((S0(3) + 0.3, "ticks", 2)); E.append((S0(4) + 0.35, "ticks", 2)); E.append((S0(4) + 2.9, "thump", 0.7))
    for k in range(3): E.append((S0(4) + 3.1 + k * 0.9, "pop", 0.8))
    for k in range(4): E.append((STARTS[5] + [0.0, 0.9, 1.7, 2.6][k], "pop", 0.7))
    E.append((cap(5, 4)[0] + 0.1, "pop", 0.9))
    for i in range(6, len(TL["lines"])):
        for k, c in enumerate(TL["lines"][i]["caps"]):
            if c["cap"].strip(): E.append((STARTS[i] + c["a"], "pop", 0.45))
    return E

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "preview": frame(float(sys.argv[2])).save(sys.argv[3])
    elif cmd == "scene": print(render_scene(int(sys.argv[2])))
    elif cmd == "cuts": print(json.dumps({"cuts": CUTS, "starts": STARTS, "end": END}))
    elif cmd == "all":
        from multiprocessing import Pool
        with Pool(4) as pool:
            for r in pool.imap_unordered(render_scene, [-1] + sorted(range(len(SCENES)), key=lambda k: -(CUTS[k + 1] - CUTS[k]))): print(r, flush=True)
