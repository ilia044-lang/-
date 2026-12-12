"""Weekly market brief Short (week of Dec 7-11, 2026). Usage:
  python3 render_week.py all | scene <k> | preview <g> out.png | cuts | chap <k> out.png
"""
import os, sys, json, math, datetime
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageOps
from engine import *

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "data.json")))
TL = json.load(open(os.path.join(HERE, "timeline.json")))
SRC = os.path.join(HERE, "src"); LOGOS = os.path.join(HERE, "logos")
L = D["levels"]

# ---------------- timeline ----------------
COVER = 3.0; LEAD = 0.15; TURN = 10
CHAP = {4: 1.3, 6: 1.3, 8: 1.3, 10: 1.3}        # scene index -> seconds the cover-like chapter card is held
def build_cuts():
    cuts = [0.0, COVER]; starts = []
    for i, ln in enumerate(TL["lines"]):
        s = cuts[-1] + LEAD; starts.append(s); e = s + ln["dur"]
        pad = 1.1 if i == TURN - 1 else 0.3
        cuts.append(math.ceil((e + pad) / 0.5) * 0.5)
    cuts[-1] += 1.0
    return cuts, starts
CUTS, STARTS = build_cuts(); END = CUTS[-1]
def cap(i, k): c = TL["lines"][i]["caps"][k]; return STARTS[i] + c["a"], STARTS[i] + c["b"]
def S0(i): return CUTS[i + 1]
def S1(i): return CUTS[i + 2]

def wk(k): return D[k]["wk"]
def sg(v, dec=1):
    s = f"{v:+.{dec}f}%"
    return s[1:] if float(s[1:-1]) == 0 else s.replace("-", "−")
TICK = [("S&P 500", f"{D['SPX']['w1']:,.0f}", wk("SPX")), ("NASDAQ 100", f"{D['NDX']['w1']:,.0f}", wk("NDX")),
        ("DOW", f"{D['DJI']['w1']:,.0f}", wk("DJI")), ("RUSSELL 2000", f"{D['RUT']['w1']:,.0f}", wk("RUT")),
        ("VIX", f"{D['VIX']['w1']:.2f}", wk("VIX")), ("10Y YIELD", f"{D['TNX']['w1']:.2f}%", (D["TNX"]["w1"] - D["TNX"]["w0"]) * 100, "bp"),
        ("BRENT", f"${D['BRENT']['w1']:.2f}", wk("BRENT")), ("GOLD", f"${D['GOLD']['w1']:,.0f}", wk("GOLD")),
        ("BITCOIN", f"${D['BTC']['w1']:,.0f}", wk("BTC")), ("NVIDIA", "", wk("NVDA")), ("BROADCOM", "", wk("AVGO")),
        ("META", "", wk("META")), ("TESLA", "", wk("TSLA"))]
TICK = [(a, b, c, *rest) if b else (a, "WEEK", c) for a, b, c, *rest in TICK]
STAMP = "Yahoo Finance · weekly change · Fri Dec 11 close"

_c = {}

# ---------------- licensed photos ----------------
IMG = os.path.join(HERE, "..", "img", "raw")
PH = {"nyse": ("nyse.jpg", "NYSE: Jeffrey Zeldman · CC BY 2.0"), "wallst": ("wallst.jpg", "Wall St: Ajay Suresh · CC BY 4.0"),
      "market": ("market.jpg", "Photo: NYC Guru · CC BY-SA 4.0"), "dc": ("dc.jpg", "Utah Data Center: Swilsonmc · CC BY-SA 3.0"),
      "nvda": ("nvda.jpg", "Nvidia HQ: Coolcaesar · CC BY-SA 4.0"), "tanker": ("tanker.jpg", "Supertanker: Wikimedia Commons · Public domain"),
      "hormuz": ("hormuz.jpg", "Strait of Hormuz: NASA · Public domain"), "micron": ("micron.png", "Micron: Malaysia Skyline · CC BY 4.0"),
      "tree": ("tree.jpg", "Photo: Praneeth Thalla · CC BY-SA 4.0"), "eccles": ("eccles.jpg", "Federal Reserve: Public domain"),
      "capitol": ("capitol.jpg", "US Capitol: Martin Falbisoner · CC BY-SA 3.0"),
      "eisenkot": ("eisenkot.jpg", "Gadi Eisenkot: Yahav Trudler · CC BY-SA 3.0"),
      "boe": ("boe.jpg", "Bank of England: acediscovery · CC BY 4.0"), "boj": ("boj.jpg", "Bank of Japan: Wiiii · CC BY-SA 3.0"),
      "nasdaq": ("nasdaq.jpg", "Nasdaq Tower: Nielsoncaetanosalmeron · CC BY 4.0")}
def photo(key):
    k = ("ph", key)
    if k not in _c: _c[k] = ImageOps.exif_transpose(Image.open(os.path.join(IMG, PH[key][0]))).convert("RGB")
    return _c[k]
def cover_fit(im, w, h, fx=0.5, fy=0.5):
    s = max(w / im.width, h / im.height); im2 = im.resize((max(w, int(im.width * s + 0.5)), max(h, int(im.height * s + 0.5))), Image.LANCZOS)
    x = int((im2.width - w) * fx); y = int((im2.height - h) * fy)
    return im2.crop((x, y, x + w, y + h))
def photo_bg(key, g, t0, t1, dark=0.6, fx=0.5, fy=0.5, tint=(8, 12, 26), z=(1.0, 1.10)):
    k = ("bg", key, dark, fx, fy, tint)
    if k not in _c:
        big = cover_fit(photo(key), int(W * 1.12), int(H * 1.12), fx, fy)
        big = ImageEnhance.Color(big).enhance(0.85)
        _c[k] = Image.blend(big, Image.new("RGB", big.size, tint), dark)
    big = _c[k]; p = min(1, max(0, (g - t0) / max(0.1, t1 - t0)))
    zz = lerp(z[0], z[1], eio(p)); cx, cy = big.width / 2, big.height / 2
    box = (cx - W / (2 * zz), cy - H / (2 * zz), cx + W / (2 * zz), cy + H / (2 * zz))
    im = big.resize((W, H), Image.BILINEAR, box=box).convert("RGBA")
    im.alpha_composite(grad_mask(0, 420, 0.0, 0.7, top=True)); im.alpha_composite(grad_mask(1100, 1920, 0.0, 0.85))
    return im.convert("RGB")
def photo_card(key, w, h, fx=0.5, fy=0.5, border=10, label=None):
    k = ("card", key, w, h, fx, fy, label)
    if k not in _c:
        ph = cover_fit(photo(key), w, h, fx, fy)
        card = rrect(w + 2 * border, h + 2 * border, 18, (250, 250, 248, 255))
        m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], 12, fill=255)
        card.paste(ph, (border, border), m)
        if label:
            f = font("black", 30); tw, th_, bb = text_size(label, f)
            tag = rrect(tw + 28, th_ + 20, 8, (12, 14, 20, 225)); ImageDraw.Draw(tag).text((14 - bb[0], 10 - bb[1]), label, font=f, fill=IVORY)
            alpha_paste(card, tag, (border + 14, border + h - tag.height - 14))
        _c[k] = card
    return _c[k]
def pop_card(base, card, x, y, g, t0, dur=0.35, rot=0.0):
    p = prog(g, t0, dur)
    if p <= 0: return
    im = scaled(card, lerp(0.85, 1.0, back(p))) if p < 1 else card
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    paste_with_shadow(base, im, (x + (card.width - im.width) / 2, y + (card.height - im.height) / 2 + lerp(40, 0, eo(p))), alpha=min(1, p * 3), blur=24, off=(0, 18), op=0.6)
def m3():
    if "m3" not in _c: _c["m3"] = MPL3D(1080, 900)
    return _c["m3"]
def ledger(w, h, accent=HONEY, lit=1.0):
    im = rrect(w, h, 22, (21, 25, 36, 245)); d = ImageDraw.Draw(im)
    for y in range(54, h, 54): d.line([(20, y), (w - 20, y)], fill=(255, 255, 255, 14), width=1)
    if lit > 0: d.rounded_rectangle([0, 0, w - 1, h - 1], 22, outline=accent + (int(255 * lit),), width=5)
    return im
def rim_paste(base, im, xy, col=HONEY):
    a = im.getchannel("A"); rim = Image.new("RGBA", im.size, col + (0,))
    rim.putalpha(a.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(8)))
    alpha_paste(base, rim, xy); alpha_paste(base, im, xy)
def cutout(name, h, fade=260):
    k = ("cut", name, h)
    if k not in _c:
        im = Image.open(os.path.join(SRC, name + "_cut.png")).convert("RGBA"); im = im.crop(im.getbbox())
        im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
        if fade:
            a = np.asarray(im.getchannel("A"), np.float32); fd = np.clip((h - np.arange(h)) / float(fade), 0, 1)[:, None]
            im.putalpha(Image.fromarray((a * fd).astype(np.uint8)))
        _c[k] = im
    return _c[k]

# ---------------- company logos on white chips ----------------
def logo(sym, s=96):
    k = ("logo", sym, s)
    if k not in _c:
        chip = rrect(s, s, int(s * 0.2), (255, 255, 255, 255))
        p = os.path.join(LOGOS, sym + ".png")
        if os.path.exists(p):
            im = Image.open(p)
            im = im.convert("RGBA")
            a = im.getchannel("A")
            if a.getextrema()[0] == 255:   # opaque: crop the white margin
                bb = ImageOps.invert(im.convert("L")).point(lambda v: 255 if v > 18 else 0).getbbox()
            else: bb = a.getbbox()
            if bb: im = im.crop(bb)
            im.thumbnail((int(s * 0.78), int(s * 0.78)), Image.LANCZOS)
            alpha_paste(chip, im, ((s - im.width) // 2, (s - im.height) // 2))
        else:
            f = font("black", int(s * 0.26)); tw, th_, bb = text_size(sym, f)
            ImageDraw.Draw(chip).text(((s - tw) / 2 - bb[0], (s - th_) / 2 - bb[1]), sym, font=f, fill=(0, 70, 160))
        _c[k] = chip
    return _c[k]

def slab(length, h, col, depth=14):
    """Extruded 3D bar (front + top + side faces)."""
    length = max(2, int(length))
    im = Image.new("RGBA", (length + depth + 2, h + depth + 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    top = mix(col, (255, 255, 255), 0.35); side = mix(col, (0, 0, 0), 0.45)
    d.polygon([(0, depth), (depth, 0), (length + depth, 0), (length, depth)], fill=top + (255,))
    d.polygon([(length, depth), (length + depth, 0), (length + depth, h), (length, h + depth)], fill=side + (255,))
    d.rectangle([0, depth, length, depth + h], fill=col + (255,))
    return im

def vslab(bw, h, col, depth=14):
    h = max(2, int(h)); bw = int(bw)
    im = Image.new("RGBA", (bw + depth + 2, h + depth + 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    top = mix(col, (255, 255, 255), 0.35); side = mix(col, (0, 0, 0), 0.45)
    d.polygon([(0, depth), (depth, 0), (bw + depth, 0), (bw, depth)], fill=top + (255,))
    d.polygon([(bw, depth), (bw + depth, 0), (bw + depth, h), (bw, h + depth)], fill=side + (255,))
    d.rectangle([0, depth, bw, depth + h], fill=col + (255,))
    return im

def vbars(base, g, vals, labels, x0, step, bw, y_zero, scale, t0, hot=None, dec=1, vsize=30, lsize=22):
    d = ImageDraw.Draw(base)
    d.line([(x0 - 30, y_zero), (x0 + step * (len(vals) - 1) + bw + 40, y_zero)], fill=(200, 210, 230), width=3)
    for k, v in enumerate(vals):
        p = eo(prog(g, t0 + k * 0.07, 0.45))
        if p <= 0: continue
        lit = hot(k, v) if hot else 1.0
        col = GREEN if v >= 0 else RED
        if lit < 1: col = mix((70, 76, 92), col, 0.3 + 0.7 * lit)
        h = abs(v) * scale * p; x = x0 + k * step
        im = vslab(bw, h, col)
        y = y_zero - h - 14 if v >= 0 else y_zero - 14
        alpha_paste(base, im, (x, y))
        if p > 0.7:
            s = sg(v, dec); f = font("black", vsize if lit < 1 else int(vsize * 1.15)); tw = text_size(s, f)[0]
            ty = y_zero - h - vsize * 1.5 - 8 if v >= 0 else y_zero + h + 10
            d.text((x + bw / 2 - tw / 2, ty), s, font=f, fill=(HONEY if lit >= 1 and hot else col) if lit >= 1 else (150, 156, 170))
        f2 = font("black", lsize); lab = labels[k]; tw = text_size(lab, f2)[0]
        ly = y_zero + 12 if v >= 0 else y_zero - lsize - 16
        d.text((x + bw / 2 - tw / 2, ly), lab, font=f2, fill=MUTED if lit < 1 else IVORY)

def overlays(base, g, i, src=None, src_t=None, cred=None, caps=True):
    bug(base, g, topic="WEEKLY MARKET BRIEF", sub="DEC 7–11 · 2026")
    if src: source_tag(base, g, src_t if src_t is not None else S0(i) + 0.05, src)
    if cred: credit(base, cred, y=1588)
    if caps:
        cs = TL["lines"][i]["caps"]
        for k, c in enumerate(cs):
            a, b = STARTS[i] + c["a"], STARTS[i] + c["b"]
            end = (STARTS[i] + cs[k + 1]["a"] - 0.06) if k + 1 < len(cs) else max(b + 0.25, S1(i) - 0.02)
            caption(base, g, a - 0.05, end, c["cap"], y=1215, size=76, maxw=930)
    ticker(base, g, TICK, STAMP)

def series_badge(base, y=70):
    f = font("black", 34); txt = "WEEKLY MARKET BRIEF"; tw, th_, bb = text_size(txt, f)
    im = rrect(tw + 120, th_ + 30, 12, (255, 255, 255, 255)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, 76, im.height - 1], 12, fill=RED); d.rectangle([60, 0, 76, im.height - 1], fill=RED)
    d.text((22, (im.height - th_) / 2 - bb[1] - 2), "▶", font=font("black", 30), fill=WHITE)
    d.text((96 - bb[0], 15 - bb[1]), txt, font=f, fill=INK)
    paste_with_shadow(base, im, (W / 2 - im.width / 2, y))

def weekly_spx(n=10):
    wkm = {}
    for d, c in D["SPX"]["daily"]:
        y, w_, _ = datetime.date.fromisoformat(d).isocalendar(); wkm[(y, w_)] = (d, c)
    ks = sorted(wkm)
    out = [(wkm[b][0], (wkm[b][1] / wkm[a][1] - 1) * 100) for a, b in zip(ks[:-1], ks[1:])]
    return out[-n:]
WEEKS = weekly_spx(10)
MON = ["", "JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]

# ================= COVER & CHAPTER CARDS =================
def sc_cover(g):
    base = photo_bg("nasdaq", 0, 0, 1, dark=0.55, fy=0.35, tint=(50, 6, 6))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse([-200, 800, W + 200, 1800], fill=(255, 30, 20, 110))
    alpha_paste(base, glow.filter(ImageFilter.GaussianBlur(140)), (0, 0))
    ek = cutout("eisenkot", 740); rim_paste(base, ek, (-80, 1660 - ek.height), col=BLUE)
    dc = cutout("dario", 800); rim_paste(base, dc, (W - dc.width + 190, 1700 - dc.height), col=HONEY)
    alpha_paste(base, grad_mask(1450, 1920, 0.0, 0.97), (0, 0))
    alpha_paste(base, grad_mask(0, 700, 0.0, 0.85, top=True), (0, 0))
    series_badge(base, 60)
    head3d(base, f"S&P {sg(wk('SPX'))}", W / 2, 150, -1, 1, size=165, top=(255, 130, 110), bot=(230, 40, 30), side=(90, 10, 5), depth=15)
    head3d(base, "THIS WEEK", W / 2, 350, -1, 1, size=90, top=(255, 255, 255), bot=(200, 210, 230), side=(40, 50, 80), depth=10)
    chip = pill_img("ANTHROPIC → NASDAQ 100", HONEY, INK, size=56)
    paste_with_shadow(base, chip, (W / 2 - chip.width / 2, 515))
    a = pill_img(f"OIL {sg(wk('BRENT'))}", GREEN, INK, size=46).rotate(-3, expand=True, resample=Image.BICUBIC)
    b = pill_img("WAR VOTE 213–208", RED, WHITE, size=46).rotate(2, expand=True, resample=Image.BICUBIC)
    paste_with_shadow(base, a, (70, 640)); paste_with_shadow(base, b, (W - 70 - b.width, 640))
    pill(base, "ISRAEL'S NEW PM", 40, LBL_EK, -1, 1, bg=BLUE, fg=INK, size=30, pop=False)
    pill(base, "ANTHROPIC CEO", W - 40, LBL_DA, -1, 1, bg=HONEY, fg=INK, size=30, ha="right", pop=False)
    head3d(base, "WHAT'S NEXT?", W / 2, 1610, -1, 1, size=112, top=(255, 232, 120), bot=(255, 150, 10), side=(120, 50, 0), depth=11)
    credit(base, "Photos: TechCrunch CC BY 2.0 · Yahav Trudler CC BY-SA 3.0", y=1790)
    credit(base, "Nasdaq Tower: Nielsoncaetanosalmeron CC BY 4.0", y=1830)
    return base
LBL_EK, LBL_DA = 1250, 1460

def chap_card(k):
    if ("chap", k) in _c: return _c[("chap", k)]
    if k == 4:     # the giants
        base = photo_bg("nvda", 0, 0, 1, dark=0.62, fy=0.5, tint=(20, 8, 30))
        series_badge(base, 70)
        head3d(base, "WINNERS", W / 2, 190, -1, 1, size=150, top=(200, 255, 220), bot=(34, 197, 94), side=(10, 70, 30), depth=14)
        head3d(base, "& LOSERS", W / 2, 360, -1, 1, size=150, top=(255, 130, 110), bot=(230, 40, 30), side=(90, 10, 5), depth=14)
        for j, (sym, col, y) in enumerate([("AVGO", GREEN, 620), ("META", GREEN, 620), ("NVDA", RED, 1010), ("TSLA", RED, 1010)]):
            x = 90 + (j % 2) * 480
            lg = logo(sym, 190); paste_with_shadow(base, lg, (x, y), blur=24, off=(0, 16), op=0.6)
            im = pill_img(sg(wk(sym)), col, INK if col == GREEN else WHITE, size=64)
            paste_with_shadow(base, im, (x + 200, y + 95 - im.height / 2))
        head3d(base, "WHO WON THE WEEK?", W / 2, 1420, -1, 1, size=84, top=(255, 232, 120), bot=(255, 150, 10), side=(120, 50, 0), depth=9)
        credit(base, PH["nvda"][1], y=1600)
    elif k == 6:   # geopolitics
        base = photo_bg("capitol", 0, 0, 1, dark=0.55, fy=0.4, tint=(10, 14, 40))
        alpha_paste(base, grad_mask(900, 1920, 0.0, 0.9), (0, 0))
        ek = cutout("eisenkot", 980); rim_paste(base, ek, (W / 2 - ek.width / 2 + 160, 1560 - ek.height), col=BLUE)
        alpha_paste(base, grad_mask(1250, 1920, 0.0, 0.95), (0, 0))
        series_badge(base, 70)
        head3d(base, "WAR VOTE", W / 2, 190, -1, 1, size=160, top=(255, 130, 110), bot=(230, 40, 30), side=(90, 10, 5), depth=15)
        head3d(base, "+ NEW PM", W / 2, 370, -1, 1, size=150, top=(255, 255, 255), bot=(190, 210, 240), side=(30, 45, 90), depth=14)
        a = pill_img("HOUSE: 213–208", RED, WHITE, size=54).rotate(-3, expand=True, resample=Image.BICUBIC)
        b = pill_img("ISRAEL: EISENKOT IN", BLUE, INK, size=54).rotate(2, expand=True, resample=Image.BICUBIC)
        c = pill_img(f"OIL {sg(wk('BRENT'))}", GREEN, INK, size=54).rotate(-2, expand=True, resample=Image.BICUBIC)
        paste_with_shadow(base, a, (40, 640)); paste_with_shadow(base, c, (40, 780)); paste_with_shadow(base, b, (W / 2 - b.width / 2, 1330))
        credit(base, "Capitol: Martin Falbisoner CC BY-SA 3.0 · Eisenkot: Yahav Trudler CC BY-SA 3.0", y=1600)
    elif k == 8:   # QQQ
        base = photo_bg("nasdaq", 0, 0, 1, dark=0.55, fy=0.35, tint=(6, 20, 40))
        dc = cutout("dario", 950); rim_paste(base, dc, (W - dc.width + 230, 1540 - dc.height), col=GREEN)
        alpha_paste(base, grad_mask(1250, 1920, 0.0, 0.95), (0, 0)); alpha_paste(base, grad_mask(0, 600, 0.0, 0.8, top=True), (0, 0))
        series_badge(base, 70)
        head3d(base, "NASDAQ 100", W / 2, 180, -1, 1, size=150, top=(255, 255, 255), bot=(190, 210, 240), side=(30, 45, 90), depth=14)
        head3d(base, "SHAKE-UP", W / 2, 350, -1, 1, size=140, top=(255, 232, 120), bot=(255, 150, 10), side=(120, 50, 0), depth=13)
        for j, (sym, txt, col, y) in enumerate([("ANT", "IN", GREEN, 620), ("CRWV", "OUT", RED, 880)]):
            paste_with_shadow(base, logo(sym, 200), (60, y), blur=24, off=(0, 16), op=0.6)
            im = pill_img(txt, col, INK if col == GREEN else WHITE, size=90).rotate(-4 + 8 * j, expand=True, resample=Image.BICUBIC)
            paste_with_shadow(base, im, (280, y + 100 - im.height / 2))
        b = pill_img("5 IN · 5 OUT · DEC 21", HONEY, INK, size=56)
        paste_with_shadow(base, b, (W / 2 - b.width / 2, 1330))
        credit(base, "Photos: TechCrunch CC BY 2.0 · Nasdaq Tower: Nielsoncaetanosalmeron CC BY 4.0", y=1600)
    else:          # next two weeks
        base = photo_bg("eccles", 0, 0, 1, dark=0.6, fy=0.5, tint=(30, 18, 4))
        wc = cutout("warsh", 900, fade=0); alpha_paste(base, grad_mask(1300, 1920, 0.0, 0.9), (0, 0))
        rim_paste(base, wc, (W - wc.width + 200, 1520 - wc.height))
        alpha_paste(base, grad_mask(1250, 1920, 0.0, 0.95), (0, 0))
        series_badge(base, 70)
        head3d(base, "NEXT", W / 2, 190, -1, 1, size=170, top=(255, 232, 120), bot=(255, 150, 10), side=(120, 50, 0), depth=15)
        head3d(base, "2 WEEKS", W / 2, 380, -1, 1, size=170, top=(255, 255, 255), bot=(200, 210, 230), side=(40, 50, 80), depth=15)
        for j, key in enumerate(["wallst", "eccles", "tree"]):
            paste_with_shadow(base, photo_card(key, 150, 150, 0.5, 0.5, border=6), (60, 640 + j * 190), blur=20)
        for j, (txt, col) in enumerate([("QUAD WITCHING", HONEY), ("PCE INFLATION", RED), ("SANTA RALLY?", GREEN)]):
            im = pill_img(txt, col, INK if col != RED else WHITE, size=52)
            paste_with_shadow(base, im, (240, 680 + j * 190))
        credit(base, "Fed photos: PD · Wall St: A. Suresh CC BY 4.0 · Tree: P. Thalla CC BY-SA 4.0", y=1600)
    _c[("chap", k)] = base
    return base

# ================= SCENES =================
def sc0(g, i=0):   # hook: weekly S&P bars
    base = photo_bg("nyse", g, S0(i), S1(i), dark=0.72, fy=0.3, tint=(30, 8, 10), z=(1.04, 1.16))
    vals = [v for d, v in WEEKS]; labs = []
    for d, v in WEEKS:
        dd = datetime.date.fromisoformat(d); labs.append(f"{MON[dd.month]} {dd.day}")
    n = len(vals)
    def hot(k, v): return 1.0 if (k == n - 1 or v < -8) else 0.45
    vbars(base, g, vals, labs, 62, 98, 66, 840, 29, S0(i) + 0.1, hot=hot, vsize=26, lsize=19)
    pill(base, "S&P 500 · WEEKLY CHANGE", W / 2, 290, S0(i), g, bg=INK, fg=HONEY, size=32, ha="center")
    counter(base, W / 2, 350, g, S0(i) + 0.04, 0, wk("SPX"), dec=2, size=170, suffix="%", sign=True, block=RED, ha="center")
    a1, _ = cap(i, 1); a2, _ = cap(i, 2); a3, _ = cap(i, 3)
    if a1 <= g < a2 - 0.1: pill(base, "2ND BIG DROP IN 3 WEEKS", W / 2, 565, a1, g, bg=RED, fg=WHITE, size=40, ha="center")
    if a2 - 0.1 <= g < a3:
        p = prog(g, a2 - 0.1, 0.3)
        chip = pill_img("ANTHROPIC → NASDAQ 100", HONEY, INK, size=46)
        paste_with_shadow(base, chip, (W / 2 - chip.width / 2, lerp(600, 560, eo(p))), alpha=min(1, p * 3))
    if g >= a3: pill(base, "+ THE NEXT 2 WEEKS", W / 2, 565, a3, g, bg=WHITE, fg=INK, size=44, ha="center")
    overlays(base, g, i, src="Yahoo Finance · S&P 500 weekly closes", src_t=S0(i) + 0.3, cred=PH["nyse"][1])
    return base

SCORE = [("S&P 500", "SPX", "{:,.0f}"), ("NASDAQ 100", "NDX", "{:,.0f}"), ("DOW", "DJI", "{:,.0f}"),
         ("SMALL CAPS", "RUT", "{:,.0f}"), ("VIX", "VIX", "{:.2f}"), ("10Y YIELD", "TNX", "{:.2f}%"),
         ("BRENT OIL", "BRENT", "${:.2f}"), ("GOLD", "GOLD", "${:,.0f}"), ("BITCOIN", "BTC", "${:,.0f}")]
def sc1(g, i=1):   # scoreboard grid
    base = bg_navy().copy()
    head3d(base, "THE SCOREBOARD", W / 2, 280, S0(i) + 0.05, g, size=96, top=(255, 255, 255), bot=(190, 205, 230), side=(30, 40, 70), depth=9)
    a1, _ = cap(i, 1); a2, _ = cap(i, 2)
    hot = {"RUT": a1, "BTC": a2}
    tw_, th = 316, 236
    for k, (nm, key, fm) in enumerate(SCORE):
        r, c = divmod(k, 3); x = 50 + c * (tw_ + 16); y = 420 + r * (th + 18)
        ta = S0(i) + 0.15 + k * 0.06; p = eo(prog(g, ta, 0.3))
        if p <= 0: continue
        v = wk(key) if key != "TNX" else (D["TNX"]["w1"] - D["TNX"]["w0"]) * 100
        up = v >= 0; col = GREEN if up else RED
        if key == "VIX": col = RED if up else GREEN       # rising fear = bad
        lit = prog(g, hot[key], 0.2) if key in hot else 0
        tile = rrect(tw_, th, 20, mix((20, 26, 40), col, 0.10 + 0.25 * lit) + (245,)); d = ImageDraw.Draw(tile)
        d.rounded_rectangle([0, 0, tw_ - 1, th - 1], 20, outline=col + (int(110 + 145 * lit),), width=4 + int(3 * lit))
        d.text((24, 22), nm, font=font("black", 32), fill=MUTED if lit == 0 else IVORY)
        d.text((24, 70), fm.format(D[key]["w1"]), font=font("xbold", 36), fill=IVORY)
        s = (f"{'▲' if up else '▼'}{abs(v):.0f}bp") if key == "TNX" else f"{'▲' if up else '▼'}{abs(v):.1f}%"
        d.text((24, 128), s, font=font("black", 70), fill=col)
        im = scaled(tile, lerp(0.8, 1.0, back(p)) * (1 + 0.05 * lit))
        alpha_paste(base, im, (x + (tw_ - im.width) / 2, y + (th - im.height) / 2), alpha=min(1, p * 2))
    overlays(base, g, i, src="Yahoo Finance · Fri Dec 4 → Fri Dec 11 closes", src_t=S0(i) + 0.3)
    return base

DAYS = ["MON", "TUE", "WED", "THU", "FRI"]
def spx_daily():
    prev = D["SPX"]["w0"]; out = []
    for d, c in D["SPX"]["days"]: out.append((c / prev - 1) * 100); prev = c
    return out
SPXD = spx_daily()
def sc2(g, i=2):   # how it happened: day by day
    base = photo_bg("wallst", g, S0(i), S1(i), dark=0.8, fx=0.55)
    a1, _ = cap(i, 1); a2, _ = cap(i, 2); a3, _ = cap(i, 3)
    hl = 2 if a1 <= g < a2 else (3 if a2 <= g < a3 else (4 if g >= a3 else -1))
    def hot(k, v): return 1.0 if hl < 0 or k == hl else 0.35
    vbars(base, g, SPXD, DAYS, 110, 180, 120, 870, 92, S0(i) + 0.1, hot=hot, dec=2, vsize=34, lsize=30)
    head3d(base, "S&P 500 · DAY BY DAY", W / 2, 285, S0(i) + 0.05, g, size=78, top=(255, 255, 255), bot=(190, 205, 230), side=(30, 40, 70), depth=8)
    if a1 <= g < a2:
        pop_card(base, photo_card("eccles", 420, 230, 0.5, 0.5, label="FED HIKES · WED"), 40, 420, g, a1)
        pill(base, "4.00–4.25%", 520, 470, a1 + 0.3, g, bg=HONEY, fg=INK, size=56)
        pill(base, "+2 MORE HIKES IN 2027?", 520, 570, a1 + 0.6, g, bg=INK, fg=IVORY, size=34)
    elif a2 <= g < a3:
        pop_card(base, photo_card("dc", 420, 230, 0.5, 0.45, label="AI DATA CENTER PAUSED"), 40, 420, g, a2)
        pill(base, "DOW · THURSDAY", 520, 445, a2 + 0.2, g, bg=INK, fg=HONEY, size=30)
        dj = D["DJI"]["days"]; counter(base, 520, 505, g, a2 + 0.3, 0, dj[3][1] - dj[2][1], dec=0, size=110, block=RED)
    elif g >= a3:
        pill(base, "NASDAQ +1.1%", 60, 440, a3, g, bg=GREEN, fg=INK, size=52)
        pill(base, "MICRON +6% · META +6%", 60, 535, a3 + 0.3, g, bg=INK, fg=IVORY, size=36)
        pill(base, "DOW −0.3%", W - 60, 440, a3 + 0.5, g, bg=RED, fg=WHITE, size=52, ha="right")
    cred = PH["eccles"][1] if a1 <= g < a2 else (PH["dc"][1] if a2 <= g < a3 else PH["wallst"][1])
    overlays(base, g, i, src="Fed statement Dec 9 · Bloomberg Dec 9 · CNBC · Yahoo Finance", src_t=a1, cred=cred)
    return base

GIANTS = [("AVGO", "BROADCOM"), ("META", "META"), ("AMZN", "AMAZON"), ("AAPL", "APPLE"), ("MSFT", "MICROSOFT"),
          ("GOOGL", "ALPHABET"), ("NVDA", "NVIDIA"), ("TSLA", "TESLA")]
def bar_rows(base, g, rows, x_zero, y0, rh, scale, t0, hot=None, lsize=80, nsize=34):
    """rows: [(sym or None, name, value)] → logo chip + name + extruded bar from x_zero."""
    for k, (sym, nm, v) in enumerate(rows):
        ta = t0 + k * 0.08; p = eo(prog(g, ta, 0.45))
        if p <= 0: continue
        y = y0 + k * rh; col = GREEN if v >= 0 else RED
        lit = hot(k, v) if hot else 1.0
        if lit < 1: col = mix((70, 76, 92), col, 0.35 + 0.65 * lit)
        if sym:
            lg = logo(sym, lsize); alpha_paste(base, lg, (40, y + (rh - lg.height) / 2 - 6), alpha=min(1, p * 2))
            tx = 40 + lsize + 16
        else: tx = 40
        f = font("black", nsize); d = ImageDraw.Draw(base)
        d.text((tx, y + rh / 2 - nsize * 0.62 - 6), nm, font=f, fill=IVORY if lit > 0.5 else (140, 146, 160))
        ln = abs(v) * scale * p; bh = int(rh * 0.46)
        bar = slab(ln, bh, col, depth=12)
        bx = x_zero if v >= 0 else x_zero - ln
        alpha_paste(base, bar, (bx, y + (rh - bh) / 2 - 12))
        if p > 0.6:
            s = sg(v); fv = font("black", 40); sw = text_size(s, fv)[0]
            vx = x_zero + ln + 24 if v >= 0 else x_zero + 22
            d.text((vx, y + rh / 2 - 30), s, font=fv, fill=col)
def sc3(g, i=3):   # the giants split
    base = photo_bg("nvda", g, S0(i), S1(i), dark=0.85, fy=0.5)
    a1, _ = cap(i, 1); a2, _ = cap(i, 2)
    head3d(base, "THE GIANTS SPLIT", W / 2, 285, S0(i) + 0.05, g, size=92, top=(255, 255, 255), bot=(190, 205, 230), side=(30, 40, 70), depth=9)
    rows = sorted([(s, n, wk(s)) for s, n in GIANTS], key=lambda r: -r[2])
    def hot(k, v):
        if g < a1: return 1.0
        if g < a2: return 1.0 if v > 5 else 0.25
        return 1.0 if v < -5 else 0.25
    x_zero = 690; d = ImageDraw.Draw(base); d.line([(x_zero, 415), (x_zero, 1165)], fill=(255, 255, 255, 120), width=3)
    bar_rows(base, g, rows, x_zero, 420, 93, 19, S0(i) + 0.2, hot=hot, lsize=78, nsize=34)
    overlays(base, g, i, src="Yahoo Finance · week Dec 7–11 · Broadcom earnings Dec 10", src_t=S0(i) + 0.3, cred=PH["nvda"][1])
    return base

SECT = [("XLC", "COMM. SERVICES"), ("XLRE", "REAL ESTATE"), ("XLK", "TECHNOLOGY"), ("XLV", "HEALTH CARE"), ("XLP", "STAPLES"),
        ("XLF", "FINANCIALS"), ("XLY", "DISCRETIONARY"), ("XLI", "INDUSTRIALS"), ("XLB", "MATERIALS"), ("XLU", "UTILITIES"), ("XLE", "ENERGY")]
def sc4(g, i=4):   # sectors
    base = bg_navy().copy()
    a1, _ = cap(i, 1); a2, _ = cap(i, 2)
    head3d(base, "11 SECTORS", W / 2, 280, S0(i) + 0.05, g, size=100, top=(255, 255, 255), bot=(190, 205, 230), side=(30, 40, 70), depth=9)
    rows = sorted([(None, n, wk(s)) for s, n in SECT], key=lambda r: -r[2])
    def hot(k, v):
        if g >= a2: return 1.0 if v > 0 else 0.3
        if g >= a1: return 1.0 if k == len(rows) - 1 else 0.3
        return 1.0
    x_zero = 720; ImageDraw.Draw(base).line([(x_zero, 405), (x_zero, 1170)], fill=(255, 255, 255, 120), width=3)
    bar_rows(base, g, rows, x_zero, 410, 69, 40, S0(i) + 0.1, hot=hot, nsize=32)
    overlays(base, g, i, src="Yahoo Finance · SPDR sector ETFs, weekly change", src_t=S0(i) + 0.3)
    return base

def sc5(g, i=5):   # geopolitics
    a1, _ = cap(i, 1); a2, _ = cap(i, 2); a3, _ = cap(i, 3)
    if g < a2 - 0.15:
        base = photo_bg("capitol", g, S0(i), a2, dark=0.7, fy=0.4)
        head3d(base, "GEOPOLITICS", W / 2, 285, S0(i) + 0.05, g, size=110, top=(255, 255, 255), bot=(190, 205, 230), side=(30, 40, 70), depth=10)
        if g >= a1 - 0.2:
            card = news_card("CBS News", "Dec 10, 2026", "House passes Iran war powers resolution, 213–208", accent=RED, kind="VOTE", w=920)
            card_swing(base, card, W / 2, 560, g, a1 - 0.2, dur=0.45, tilt=-2)
            pill(base, "YES 213", 100, 790, a1 + 0.8, g, bg=GREEN, fg=INK, size=70)
            pill(base, "NO 208", W - 100, 790, a1 + 1.0, g, bg=RED, fg=WHITE, size=70, ha="right")
            pill(base, "NEXT: THE SENATE", W / 2, 960, a1 + 5.5, g, bg=HONEY, fg=INK, size=44, ha="center")
            pill(base, "SENATE REJECTED THE LAST ONE (NOV)", W / 2, 1050, a1 + 6.4, g, bg=INK, fg=IVORY, size=30, ha="center")
        cred = PH["capitol"][1]; src = "CBS News · Stars and Stripes · Dec 10"
    elif g < a3 - 0.15:
        base = photo_bg("capitol", g, a2, a3, dark=0.9, fy=0.4, tint=(8, 14, 34))
        ek = cutout("eisenkot", 820); p = eo(prog(g, a2 - 0.15, 0.4))
        rim_paste(base, ek, (int(lerp(W, W - ek.width + 110, p)), 1200 - ek.height), col=BLUE)
        alpha_paste(base, grad_mask(1050, 1920, 0.0, 0.9), (0, 0))
        head3d(base, "ISRAEL", 300, 300, a2 - 0.1, g, size=110, top=(255, 255, 255), bot=(190, 210, 240), side=(30, 45, 90), depth=10)
        pill(base, "NEW PRIME MINISTER", 60, 450, a2 + 0.2, g, bg=BLUE, fg=INK, size=40)
        pill(base, "GADI EISENKOT", 60, 530, a2 + 0.5, g, bg=WHITE, fg=INK, size=52)
        pill(base, "KNESSET VOTE 58–50", 60, 650, a2 + 1.2, g, bg=INK, fg=HONEY, size=40)
        pill(base, "NETANYAHU → OPPOSITION", 60, 740, a2 + 2.2, g, bg=INK, fg=IVORY, size=34)
        cred = PH["eisenkot"][1]; src = "ABC News · UPI · Dec 10"
    else:
        base = photo_bg("hormuz", g, a3, S1(i), dark=0.55, fx=0.55, fy=0.45, z=(1.0, 1.15))
        head3d(base, "OIL", W / 2, 285, a3 - 0.1, g, size=130, top=(200, 255, 220), bot=(34, 197, 94), side=(10, 70, 30), depth=12)
        pop_card(base, photo_card("tanker", 960, 300, 0.5, 0.6, label="BRENT CRUDE · WEEK"), 50, 470, g, a3)
        if g >= a3 + 0.3:
            counter(base, W - 80, 640, g, a3 + 0.3, 0, wk("BRENT"), dec=1, size=120, suffix="%", sign=True, block=GREEN, ha="right")
        pill(base, "LOWEST SINCE AUGUST", W / 2, 860, a3 + 0.9, g, bg=GREEN, fg=INK, size=48, ha="center")
        pill(base, f"BRENT ${D['BRENT']['w1']:.2f}", W / 2, 960, a3 + 1.3, g, bg=INK, fg=IVORY, size=40, ha="center")
        cred = "Tanker: Wikimedia Commons (PD) · Hormuz: NASA (PD)"; src = "Yahoo Finance · Brent futures · Fri close"
    overlays(base, g, i, src=src, src_t=a1, cred=cred)
    return base

def sc6(g, i=6):   # Fed + yields
    base = photo_bg("eccles", g, S0(i), S1(i), dark=0.8)
    a1, _ = cap(i, 1)
    wc = cutout("warsh", 700, fade=200); rim_paste(base, wc, (W - wc.width + 90, 1190 - wc.height))
    head3d(base, "THE FED", 290, 290, S0(i) + 0.05, g, size=110, top=(255, 232, 120), bot=(255, 160, 20), side=(110, 55, 0), depth=10)
    pill(base, "FED FUNDS RATE", 60, 440, S0(i) + 0.2, g, bg=INK, fg=HONEY, size=32)
    pill(base, "4.00–4.25%", 60, 500, S0(i) + 0.4, g, bg=HONEY, fg=INK, size=80)
    pill(base, "CHAIR KEVIN WARSH", 60, 640, S0(i) + 1.0, g, bg=INK, fg=IVORY, size=30)
    if g >= a1 - 0.1:
        pill(base, "10-YEAR YIELD", 60, 760, a1 - 0.1, g, bg=INK, fg=HONEY, size=32)
        counter(base, 60, 820, g, a1, D["TNX"]["w0"], D["TNX"]["w1"], dec=2, size=120, suffix="%", block=GREEN)
        pill(base, f"▼{abs(D['TNX']['w1'] - D['TNX']['w0']) * 100:.0f}bp THIS WEEK", 60, 990, a1 + 0.6, g, bg=GREEN, fg=INK, size=40)
    overlays(base, g, i, src="Federal Reserve Dec 9 · Yahoo Finance (^TNX)", src_t=S0(i) + 0.1, cred="Photos: Federal Reserve · Public domain")
    return base

QIN = [("ANT", "ANTHROPIC"), ("GM", "GENERAL MOTORS"), ("HLT", "HILTON"), ("KMB", "KIMBERLY-CLARK"), ("MDLN", "MEDLINE")]
QOUT = [("CRWV", "COREWEAVE"), ("ALNY", "ALNYLAM"), ("DXCM", "DEXCOM"), ("MCHP", "MICROCHIP"), ("ODFL", "OLD DOMINION")]
def sc7(g, i=7):   # QQQ shake-up
    base = photo_bg("nasdaq", g, S0(i), S1(i), dark=0.84, fy=0.35)
    a1, _ = cap(i, 1); a2, _ = cap(i, 2); a3, _ = cap(i, 3)
    head3d(base, "NASDAQ-100 SHAKE-UP", W / 2, 285, S0(i) + 0.05, g, size=78, top=(255, 255, 255), bot=(190, 205, 230), side=(30, 40, 70), depth=8)
    for col_i, (lst, ta, col, lab) in enumerate([(QIN, a1, GREEN, "5 IN"), (QOUT, a2, RED, "5 OUT")]):
        x = 36 + col_i * 516; cw = 492
        if g < ta - 0.2: continue
        pill(base, lab, x + cw / 2, 385, ta - 0.2, g, bg=col, fg=INK if col == GREEN else WHITE, size=46, ha="center")
        for k, (sym, nm) in enumerate(lst):
            tk = ta + 0.3 + k * 0.45 if col_i == 0 else ta + 0.2 + k * 0.3
            p = eo(prog(g, tk, 0.3))
            if p <= 0: continue
            y = 462 + k * 128
            row = rrect(cw, 118, 18, (16, 22, 36, 235)); d = ImageDraw.Draw(row)
            d.rounded_rectangle([0, 0, cw - 1, 117], 18, outline=col + (200,), width=3)
            alpha_paste(row, logo(sym, 90), (14, 14))
            fn = font("black", 34 if len(nm) < 13 else 29); d.text((120, 18), nm, font=fn, fill=IVORY)
            v = wk(sym); d.text((120, 66), f"{sym if sym != 'ANT' else 'ANT'} · week {sg(v)}", font=font("xbold", 26), fill=GREEN if v >= 0 else RED)
            alpha_paste(base, row, (lerp(x - 60 if col_i == 0 else x + 60, x, p), y), alpha=p)
    if g >= a3 - 0.1:
        pill(base, "EFFECTIVE MON DEC 21", W / 2, 1118, a3 - 0.1, g, bg=HONEY, fg=INK, size=40, ha="center")
    cred = PH["nasdaq"][1]
    overlays(base, g, i, src="Nasdaq press release · Dec 11, 2026", src_t=a1, cred=cred)
    return base

def cal_row(base, g, y, ta, lit, m, dday, ttl, sub, thumbs=(), logos_=()):
    p = eo(prog(g, ta, 0.3))
    if p <= 0: return
    card = ledger(980, 146, accent=HONEY, lit=lit); d = ImageDraw.Draw(card)
    d.rounded_rectangle([22, 14, 172, 132], 14, fill=(250, 250, 248)); d.rectangle([22, 14, 172, 52], fill=RED)
    fm = font("black", 28); wm = text_size(m, fm)[0]; d.text((97 - wm / 2, 18), m, font=fm, fill=WHITE)
    fd = font("black", 62); wdd = text_size(dday, fd)[0]; d.text((97 - wdd / 2, 56), dday, font=fd, fill=INK)
    d.text((196, 26), ttl, font=font("black", 40 if len(ttl) < 20 else 34), fill=HONEY if lit > 0 else (130, 135, 150))
    d.text((198, 88), sub, font=font("xbold", 28), fill=IVORY if lit > 0 else (90, 95, 110))
    x = 960
    for key in thumbs:
        th_ = cover_fit(photo(key), 150, 118, 0.5, 0.5)
        if lit <= 0: th_ = ImageEnhance.Brightness(ImageEnhance.Color(th_).enhance(0.2)).enhance(0.5)
        x -= 160; mm = Image.new("L", th_.size, 0); ImageDraw.Draw(mm).rounded_rectangle([0, 0, 149, 117], 12, fill=255); card.paste(th_, (x, 14), mm)
    for sym in logos_:
        lg = logo(sym, 100)
        if lit <= 0: lg = ImageEnhance.Brightness(lg).enhance(0.5)
        x -= 112; alpha_paste(card, lg, (x, 23))
    alpha_paste(base, card, (lerp(W, 50, p), y), alpha=p)

def sc8(g, i=8):   # next week
    base = bg_navy().copy()
    a1, _ = cap(i, 1); a2, _ = cap(i, 2); a3, _ = cap(i, 3)
    head3d(base, "NEXT WEEK", W / 2, 270, S0(i) + 0.05, g, size=100, top=(255, 232, 120), bot=(255, 150, 10), side=(120, 50, 0), depth=10)
    rows = [("MON", "14", "ORACLE EARNINGS", "after the close · AI cloud test", (), ("ORCL",), a1),
            ("TUE", "15", "PPI INFLATION", "8:30 AM ET", (), (), a1 + 1.3),
            ("WED", "16", "RETAIL SALES", "8:30 AM ET · + flash PMIs", ("market",), (), a1 + 2.4),
            ("THU", "17", "BoE · ECB · BoJ", "all expected to HIKE", ("boj", "boe"), (), a2),
            ("THU", "17", "MICRON · NIKE", "earnings after the close", (), ("NKE", "MU"), a3)]
    for k, (m, dday, ttl, sub, th_, lg, trig) in enumerate(rows):
        cal_row(base, g, 400 + k * 156, S0(i) + 0.25 + 0.08 * k, prog(g, trig, 0.15), m, dday, ttl, sub, th_, lg)
    overlays(base, g, i, src="investingLive · StockTitan earnings calendar · central bank calendars", src_t=a1,
             cred="Photos: Wiiii CC BY-SA 3.0 · acediscovery CC BY 4.0 · NYC Guru CC BY-SA 4.0")
    return base

def sc9(g, i=9):   # week after
    base = bg_navy().copy()
    a1, _ = cap(i, 1); a2, _ = cap(i, 2)
    head3d(base, "THE WEEK AFTER", W / 2, 270, S0(i) + 0.05, g, size=92, top=(255, 232, 120), bot=(255, 150, 10), side=(120, 50, 0), depth=10)
    rows = [("FRI", "18", "QUAD WITCHING", "+ Nasdaq-100 rebalance trades", ("wallst",), (), S0(i) + 0.1),
            ("WED", "23", "PCE + GDP", "the Fed's inflation gauge · 8:30", ("eccles",), (), a1),
            ("THU", "24", "HALF DAY", "NYSE closes 1 PM · Santa window", ("tree",), (), a2),
            ("FRI", "25", "MARKETS CLOSED", "Christmas", (), (), a2 + 1.0)]
    for k, (m, dday, ttl, sub, th_, lg, trig) in enumerate(rows):
        cal_row(base, g, 410 + k * 175, S0(i) + 0.15 + 0.08 * k, prog(g, trig, 0.15), m, dday, ttl, sub, th_, lg)
    overlays(base, g, i, src="Cboe · BEA schedule · NYSE holiday calendar", src_t=S0(i) + 0.2,
             cred="Photos: A. Suresh CC BY 4.0 · Fed PD · P. Thalla CC BY-SA 4.0")
    return base

def chart_levels(g, i, w=1000, h=640):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    daily = D["SPX"]["daily"][-125:]; ys = [b for a, b in daily]; xs = list(range(len(ys)))
    if "fig2" not in _c:
        f = plt.figure(figsize=(w / 100, h / 100), dpi=100); f.patch.set_alpha(0); _c["fig2"] = f
    fig = _c["fig2"]; fig.clf(); ax = fig.add_axes([0.02, 0.06, 0.78, 0.9]); ax.set_facecolor((0, 0, 0, 0))
    for s in ax.spines.values(): s.set_visible(False)
    ax.set_xticks([]); ax.set_yticks([])
    n = max(2, int(len(xs) * eo(prog(g, S0(i) + 0.05, 1.4))))
    lo, hi = 6750, 7950
    for k in range(6, 0, -1): ax.plot([x + k * 0.35 for x in xs[:n]], [y - k * 6 for y in ys[:n]], color=(0.1, 0.15, 0.3), lw=4)
    ax.fill_between(xs[:n], ys[:n], lo, color=(0.22, 0.74, 0.97, 0.10)); ax.plot(xs[:n], ys[:n], color="#38bdf8", lw=4)
    levels = [(L["record"], "#22c55e", f"RECORD {L['record']:,.0f}", S0(i) + 0.1), (L["ma200"], "#94a3b8", f"200-DAY {L['ma200']:,.0f}", S0(i) + 0.4),
              (L["correction"], "#ffc21a", f"−10%  {L['correction']:,.0f}", cap(i, 1)[0]), (L["nov_low"], "#ff4a3d", f"NOV LOW {L['nov_low']:,.0f}", cap(i, 3)[0])]
    for v, col, lab, ta in levels:
        p = eo(prog(g, ta, 0.4))
        if p <= 0: continue
        ax.plot([0, len(xs) * p], [v, v], color=col, lw=3 if col == "#ffc21a" else 2, ls=(0, (5, 3)))
        if p > 0.9: ax.text(len(xs) + 1, v, lab, color=col, fontsize=17, fontweight="bold", va="center")
    if n >= len(xs): ax.plot(xs[-1], ys[-1], "o", color="#ff4a3d", ms=16)
    ax.set_xlim(-1, len(xs) + 1); ax.set_ylim(lo, hi)
    fig.canvas.draw()
    return Image.fromarray(np.asarray(fig.canvas.buffer_rgba()).copy(), "RGBA")

def sc10(g, i=10):   # the turn: levels + Santa
    base = photo_bg("nyse", g, S0(i), S1(i), dark=0.85, fy=0.3)
    a1, _ = cap(i, 1); a2, _ = cap(i, 2); a3, _ = cap(i, 3)
    head3d(base, "SO, WHAT NOW?", W / 2, 270, S0(i) + 0.05, g, size=100, top=(255, 255, 255), bot=(190, 205, 230), side=(30, 40, 70), depth=9)
    alpha_paste(base, chart_levels(g, i), (30, 420))
    pill(base, "S&P 500 · 6 MONTHS", 60, 400, S0(i) + 0.2, g, bg=BG2, fg=IVORY, size=28, pop=False)
    pill(base, f"CLOSE {D['SPX']['w1']:,.0f}", 60, 1010, a1, g, bg=INK, fg=IVORY, size=40)
    pill(base, f"{(D['SPX']['w1'] / L['correction'] - 1) * 100:.1f}% ABOVE THE LINE", 60, 1080, a1 + 0.8, g, bg=HONEY, fg=INK, size=36)
    if g >= a2:
        p = prog(g, a2, 0.16)
        card = ledger(400, 230, accent=GREEN, lit=1); dd = ImageDraw.Draw(card)
        dd.text((28, 20), "SANTA WINDOW", font=font("black", 32), fill=MUTED); dd.text((28, 186), "of years up since 1950*", font=font("semi", 24), fill=MUTED)
        im = scaled(card, lerp(0.8, 1, back(p))); alpha_paste(base, im, (W - 440 + (400 - im.width) / 2, 925 + (230 - im.height) / 2), alpha=min(1, p * 3))
        if p >= 1: counter(base, W - 412, 975, g, a2 + 0.16, 0, 76, dec=0, size=96, suffix="%", col1=GREEN)
        ImageDraw.Draw(base).text((60, 1172), "*last 5 trading days of Dec + first 2 of Jan, S&P 500, 1950–2025 (our calculation)", font=font("semi", 19), fill=MUTED)
    overlays(base, g, i, src="Yahoo Finance daily closes · through Fri Dec 11", src_t=S0(i) + 0.1, cred=PH["nyse"][1])
    return flash(base, g, S0(i), 0.1)

def sc11(g, i=11):   # take + CTA
    base = photo_bg("wallst", g, S0(i), S1(i), dark=0.82, fx=0.55)
    a1, _ = cap(i, 1); a2, _ = cap(i, 2)
    head3d(base, "MY TAKE", W / 2, 270, S0(i) + 0.05, g, size=110, top=(255, 232, 120), bot=(255, 160, 20), side=(110, 55, 0), depth=11)
    rows = [("+", "CHEAPER OIL HELPS", S0(i) + 0.6, GREEN), ("!", "VIX UNDER 20 FIRST", S0(i) + 2.6, HONEY)]
    for k, (ic, s, ta, col) in enumerate(rows):
        p = prog(g, ta, 0.2)
        if p <= 0: continue
        card = ledger(940, 120, accent=col, lit=1); d = ImageDraw.Draw(card)
        d.rounded_rectangle([24, 26, 92, 94], 12, fill=col); d.text((42, 20), ic, font=font("black", 58), fill=INK)
        d.text((122, 26), s, font=font("black", 58), fill=IVORY)
        alpha_paste(base, card, (lerp(W, 70, eo(p)), 420 + k * 140))
    if g >= a1 - 0.1:
        p = prog(g, a1 - 0.1, 0.25)
        for j, (txt, col, fg, x) in enumerate([("CRASH?", RED, WHITE, 280), ("SANTA RALLY?", GREEN, INK, 760)]):
            im = pill_img(txt, col, fg, size=64).rotate(-3 if j == 0 else 3, expand=True, resample=Image.BICUBIC)
            im = scaled(im, lerp(0.6, 1, back(prog(g, a1 - 0.1 + 0.25 * j, 0.25))))
            paste_with_shadow(base, im, (x - im.width / 2, 760), alpha=min(1, p * 3))
        pill(base, "VOTE IN THE COMMENTS ↓", W / 2, 900, a1 + 0.6, g, bg=WHITE, fg=INK, size=40, ha="center")
    if g >= a2:
        pill(base, "NOT FINANCIAL ADVICE", W / 2, 990, a2, g, bg=RED, fg=WHITE, size=40, ha="center")
        p = prog(g, a2 + 0.5, 0.16)
        if p > 0:
            im = scaled(head3d_img("FOLLOW FOR NEXT WEEK", size=72, top=(255, 255, 255), bot=(200, 210, 230), side=(40, 50, 80), depth=8), lerp(1.4, 1, back(p)))
            paste_with_shadow(base, im, (W / 2 - im.width / 2, 1075), alpha=min(1, p * 4))
    overlays(base, g, i, cred=PH["wallst"][1])
    return base

SCENES = [sc_cover, sc0, sc1, sc2, sc3, sc4, sc5, sc6, sc7, sc8, sc9, sc10, sc11]

def chap_mix(k, g, cur):
    """Hold the cover-like chapter card at the start of scene k, then dissolve into the scene."""
    hold = CHAP[k]; t = g - CUTS[k]
    if t >= hold + 0.35: return cur
    card = chap_card(k)
    zz = 1 + 0.03 * min(1, t / hold)
    if zz > 1:
        cw, ch = W / zz, H / zz; card = card.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
    card = card.copy(); ticker(card, g, TICK, STAMP)
    if t < hold: return card
    return Image.blend(card.convert("RGB"), cur.convert("RGB"), eio((t - hold) / 0.35))

def frame(g):
    for k in range(len(SCENES)):
        if CUTS[k] <= g < CUTS[k + 1] or k == len(SCENES) - 1:
            im = SCENES[k](g)
            return chap_mix(k, g, im) if k in CHAP else im

def render_scene(k):
    os.makedirs(os.path.join(HERE, "scenes"), exist_ok=True)
    out = os.path.join(HERE, "scenes", f"s{k:02d}.mp4"); f0 = round(CUTS[k] * FPS); f1 = round(CUTS[k + 1] * FPS)
    wr = Writer(out)
    if k == 0:
        im = sc_cover(0)
        for f in range(f0, f1): wr.add(im)
    else:
        dz = 0.0 if k == TURN + 1 else (0.2 if k == 1 else 0.45)
        for f in range(f0, f1):
            g = f / FPS; cur = SCENES[k](g)
            if k in CHAP: cur = chap_mix(k, g, cur)
            p = (g - CUTS[k]) / dz if dz else 1
            if p < 1:
                prev = SCENES[k - 1](g if k > 1 else 0)
                if k - 1 in CHAP: prev = chap_mix(k - 1, g, prev)
                cur = Image.blend(prev.convert("RGB"), cur.convert("RGB"), eio(p))
            wr.add(cur)
    wr.close(); return out

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "preview": frame(float(sys.argv[2])).save(sys.argv[3])
    elif cmd == "chap": chap_card(int(sys.argv[2])).save(sys.argv[3])
    elif cmd == "scene": print(render_scene(int(sys.argv[2])))
    elif cmd == "cuts": print(json.dumps({"cuts": CUTS, "starts": STARTS, "end": END, "chap_pct": {k: round(CUTS[k] / END * 100, 1) for k in CHAP}}))
    elif cmd == "all":
        from multiprocessing import Pool
        with Pool(4) as pool:
            for r in pool.imap_unordered(render_scene, sorted(range(len(SCENES)), key=lambda k: -(CUTS[k + 1] - CUTS[k]))): print(r, flush=True)
