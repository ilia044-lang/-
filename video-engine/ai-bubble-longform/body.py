# ---- body scenes 6..53 (exec'd inside render_lf.py, shares its namespace) ----
from lines import CHAPTERS
CHNUM = {6: 1, 13: 2, 25: 3, 33: 4, 39: 5, 46: 6, 52: 7}
CHSUB = {6: "IS IT ALREADY POPPING?", 13: "NOV 12 → DEC 11", 25: "IS THE MONEY REAL?", 33: "WHAT THE BEARS SKIP",
         39: "BUBBLE TOP, OR ONE MORE LEG UP?", 46: "THREE SIGNALS", 52: "1998 OR 2000?"}
CHPH = {6: "wallst", 13: "nvcampus", 25: "dc", 33: "nasdaq", 39: "tse", 46: "nyse", 52: None}
PH.update({"wallst": (os.path.join(IMG, "wallst.jpg"), "Wall St: Ajay Suresh · CC BY 4.0"),
           "nyse": (os.path.join(IMG, "nyse.jpg"), "NYSE: Jeffrey Zeldman · CC BY 2.0"),
           "eccles": (os.path.join(IMG, "eccles.jpg"), "Federal Reserve: Public domain"),
           "micron": (os.path.join(IMG, "micron.png"), "Micron: Malaysia Skyline · CC BY 4.0"),
           "tse": (os.path.join(RAW, "tse.jpg"), "Tokyo Stock Exchange: Kakidai · CC BY-SA 4.0")})
CRED.update({"huang16": "Jensen Huang: NVIDIA Taiwan · CC BY 2.0", "hocktan": "Hock Tan: Greg Bezat · CC BY-SA 4.0",
             "ellison": "Larry Ellison: Oracle Corporate Communications · CC BY 2.0",
             "chambers": "John Chambers: Michael Wuertenberg / World Economic Forum · CC BY-SA 2.0"})
CHAPCARD = {13, 25, 33, 52}          # chapter card held, then dissolves into the scene
def chap_of(i): return max(k for k in CHAPTERS if k <= i)

def chap_card_img(k):
    if ("chap", k) in _c: return _c[("chap", k)]
    base = photo_bg(CHPH[k], 0, 0, 1, dark=0.68, blur=5, left=False) if CHPH[k] else navy(0)
    base = base.convert("RGBA"); base.alpha_composite(grad_mask(300, 1080, 0.0, 0.6)); base = base.convert("RGB")
    num = head3d_img(f"{CHNUM[k]:02d}", size=230, top=(255, 214, 90), bot=(255, 150, 20), side=(120, 60, 0), depth=16)
    alpha_paste(base, num, (W / 2 - num.width / 2, 150))
    t = head3d_img(CHAPTERS[k], size=150, top=(255, 255, 255), bot=(200, 210, 230), side=(40, 50, 80), depth=14)
    if t.width > 1700: t = scaled(t, 1700 / t.width)
    paste_with_shadow(base, t, (W / 2 - t.width / 2, 470))
    p = pill_img(CHSUB[k], HONEY, INK, size=46); paste_with_shadow(base, p, (W / 2 - p.width / 2, 720))
    _c[("chap", k)] = base; return base
def chap_scene(g, i, k):
    z = 1 + 0.04 * clamp((g - S0(i)) / max(1, S1(i) - S0(i)))
    card = chap_card_img(k); cw, ch = W / z, H / z
    base = card.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
    return base
def chap_mix(k, g, cur):
    hold = 1.5; t = g - CUTS[k]
    if t >= hold + 0.45: return cur
    card = chap_scene(g, k, k)
    if t < hold: return card
    return Image.blend(card.convert("RGB"), cur.convert("RGB"), eio((t - hold) / 0.45))

# ---- generic pieces ----
def ledger(w, h, accent=None, fill=(19, 25, 40, 240), r=22):
    im = rrect(w, h, r, fill)
    if accent: ImageDraw.Draw(im).rounded_rectangle([0, 0, w - 1, h - 1], r, outline=accent + (255,), width=5)
    return im
def txt(im, xy, s, size, col, fname="black"):
    ImageDraw.Draw(im).text(xy, s, font=font(fname, size), fill=col)
def card_img(lines, w=None, accent=HONEY, pad=36, fill=(19, 25, 40, 240)):
    """lines: list of (text, size, color, fname)."""
    ws = [text_size(s, font(fn, sz))[0] for s, sz, c, fn in lines]
    hs = [font(fn, sz).getmetrics() for s, sz, c, fn in lines]
    w = w or max(ws) + pad * 2; h = sum(a + b for a, b in hs) + pad * 2 + 10 * (len(lines) - 1)
    im = ledger(w, h, accent, fill); y = pad
    for (s, sz, c, fn), (a, b) in zip(lines, hs):
        txt(im, (pad, y), s, sz, c, fn); y += a + b + 10
    return im
def slab_h(w, h, col, d=12):
    w = max(2, int(w)); im = Image.new("RGBA", (w + d, h + d), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    dr.polygon([(0, d), (w, d), (w + d, 0), (d, 0)], fill=mix(col, (255, 255, 255), 0.3) + (255,))
    dr.polygon([(w, d), (w + d, 0), (w + d, h), (w, h + d)], fill=mix(col, (0, 0, 0), 0.45) + (255,))
    dr.rectangle([0, d, w, h + d], fill=col + (255,))
    return im
def slab_v(w, h, col, d=16):
    h = max(2, int(h)); im = Image.new("RGBA", (w + d, h + d), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    dr.polygon([(0, d), (w, d), (w + d, 0), (d, 0)], fill=mix(col, (255, 255, 255), 0.35) + (255,))
    dr.polygon([(w, d), (w + d, 0), (w + d, h), (w, h + d)], fill=mix(col, (0, 0, 0), 0.45) + (255,))
    dr.rectangle([0, d, w, h + d], fill=col + (255,))
    return im
def vbar(base, x, ybase, w, hmax, frac, col, label, val, g, t0, dur=0.7, ghost=False, lab_col=IVORY):
    p = eo(prog(g, t0, dur))
    if p <= 0: return
    h = hmax * frac * p
    if ghost:
        im = Image.new("RGBA", (w, int(max(2, h))), (0, 0, 0, 0)); ImageDraw.Draw(im).rectangle([0, 0, w - 1, int(h) - 1], outline=col + (220,), width=4)
        for yy in range(0, int(h), 22): ImageDraw.Draw(im).line([(0, yy), (w, yy + 12)], fill=col + (60,), width=2)
        alpha_paste(base, im, (x, ybase - h))
    else:
        im = slab_v(w, h, col); paste_with_shadow(base, im, (x, ybase - h - 16), blur=16, off=(0, 10), op=0.5)
    f = font("black", 54); tw = text_size(val, f)[0]
    ImageDraw.Draw(base).text((x + w / 2 - tw / 2, ybase - h - 90), val, font=f, fill=col if not ghost else IVORY)
    f2 = font("xbold", 30); lw = text_size(label, f2)[0]
    ImageDraw.Draw(base).text((x + w / 2 - lw / 2, ybase + 18), label, font=f2, fill=lab_col)

def hbar_rows(base, g, rows, y0=150, rowh=80, x0=560, maxw=1000, maxv=80, bh=54, chip=60):
    """rows: (sym, name, val, t0, col, highlight)"""
    d = ImageDraw.Draw(base)
    for k, (sym, name, v, t0, col, hl) in enumerate(rows):
        p = prog(g, t0, 0.55)
        if p <= 0: continue
        y = y0 + k * rowh; a = min(1, p * 3)
        if hl:
            glow = rrect(W - 120, rowh - 8, 16, BLUE + (int(40 + 25 * math.sin(g * 5)),)); alpha_paste(base, glow, (60, y - 8))
        if sym and not sym.startswith("#"): alpha_paste(base, logo(sym, chip), (90, y + (bh - chip) / 2 + 6), a)
        else:
            lab = sym[1:] if sym else "S&P"; fz = font("black", int(chip * 0.34)); tw, th_, bb = text_size(lab, fz)
            c = rrect(chip, chip, 12, (255, 255, 255, 255)); ImageDraw.Draw(c).text(((chip - tw) / 2 - bb[0], (chip - th_) / 2 - bb[1]), lab, font=fz, fill=(0, 60, 140)); alpha_paste(base, c, (90, y + (bh - chip) / 2 + 6), a)
        d.text((90 + chip + 25, y + 10), name, font=font("xbold", 38), fill=IVORY if not hl else BLUE)
        w = maxw * abs(v) / maxv * eo(p)
        sl = slab_h(w, bh, col); paste_with_shadow(base, sl, (x0, y), alpha=a, blur=10, off=(0, 6), op=0.45)
        s = f"−{abs(v) * eo(p):.1f}%"; d.text((x0 + w + 30, y + 4), s, font=font("black", 50), fill=col if not hl else BLUE)

# ---- generic line chart ----
def series(sym, d0, d1="9999", step=1):
    v = [(d, c) for d, c in HIST[sym] if d0 <= d <= d1]
    return v[::step] if step > 1 else v
class LChart:
    def __init__(self, key, S, box=(640, 150, 1840, 900), yr=None, yticks=None, yfmt=None, xmode="year", xstep=1, log=False):
        self.key, self.S, self.box, self.log = key, S, box, log
        vs = [v for _, v in S]; lo, hi = min(vs), max(vs)
        if yr is None:
            sp = hi - lo; yr = (hi + sp * 0.08, max(0, lo - sp * 0.08))
        self.yr = yr; self.yticks = yticks or []; self.yfmt = yfmt or (lambda v: f"{v:,.0f}")
        self.xmode, self.xstep = xmode, xstep; self.n = len(S)
    def fy(self, v):
        if self.log: return math.log(max(v, 1e-6))
        return v
    def x(self, j): x0, y0, x1, y1 = self.box; return x0 + 80 + (x1 - x0 - 100) * j / (self.n - 1)
    def y(self, v):
        x0, y0, x1, y1 = self.box; a, b = self.fy(self.yr[0]), self.fy(self.yr[1])
        return y0 + (y1 - y0) * (a - self.fy(v)) / (a - b)
    def j(self, date):
        for k, (d, _) in enumerate(self.S):
            if d >= date: return k
        return self.n - 1
    def pt(self, date): k = self.j(date); return self.x(k), self.y(self.S[k][1])
    def pts(self, k): return [(self.x(j), self.y(v)) for j, (_, v) in enumerate(self.S[:k])]
    def static(self):
        k = ("lc", self.key)
        if k in _c: return _c[k]
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x0, y0, x1, y1 = self.box
        d.rounded_rectangle([x0 - 30, y0 - 50, x1 + 30, y1 + 70], 24, fill=(14, 20, 36, 225), outline=(40, 52, 80, 255), width=2)
        f = font("semi", 24)
        for v in self.yticks:
            y = self.y(v); d.line([(x0 + 70, y), (x1, y)], fill=(255, 255, 255, 24), width=1); d.text((x0 + 4, y - 14), self.yfmt(v), font=f, fill=MUTED)
        last = None
        for j, (dt, _) in enumerate(self.S):
            key = dt[:4] if self.xmode == "year" else dt[:7]
            if key != last:
                last = key
                if self.xmode == "year" and (int(dt[:4]) % self.xstep or (j == 0 and int(dt[5:7]) > 6)): continue
                if self.xmode == "month" and self.n > 200 and dt[5:7] not in ("01", "07"): continue
                lab = dt[:4] if self.xmode == "year" else datetime.date.fromisoformat(dt).strftime("%b" + (" %y" if self.n > 200 else "")).upper()
                xx = self.x(j); d.line([(xx, y1), (xx, y1 + 10)], fill=(255, 255, 255, 50), width=2)
                d.text((xx - 4, y1 + 18), lab, font=font("xbold", 24), fill=MUTED)
        _c[k] = im; return im
    def render(self, base, g, t0, dur, col=HONEY, upto=None, start=0, fill_from=None, ease=eio):
        """draw S[start:k]; k grows with time. returns (layer RGBA, current end point)."""
        lay = self.static().copy()
        end = self.n if upto is None else self.j(upto) + 1
        p = ease(prog(g, t0, dur)); k = max(start + 2, int(start + (end - start) * p))
        P = self.pts(k)
        if fill_from is not None and len(P) > 2:
            yb = self.y(fill_from); poly = P + [(P[-1][0], yb), (P[0][0], yb)]
            fl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(fl).polygon(poly, fill=col + (50,)); lay.alpha_composite(fl)
        draw_line(lay, P, col, w=6)
        return lay, P[-1]
def dot_label(lay, xy, text, col, dx=0, dy=-70, fg=None, size=26, g=None, t0=None):
    if g is not None and g < t0: return
    p = 1 if g is None else prog(g, t0, 0.25)
    x, y = xy; d = ImageDraw.Draw(lay); r = 10
    d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE, outline=col, width=4)
    tg = scaled(pill_img(text, col, fg or (INK if col in (HONEY, GREEN, BLUE, IVORY) else WHITE), size=size), lerp(0.6, 1, back(p)))
    xx = min(1840 - tg.width, max(660, x - tg.width / 2 + dx))
    d.line([(x, y), (xx + tg.width / 2, y + dy + tg.height / 2)], fill=col + (180,), width=2)
    paste_with_shadow(lay, tg, (xx, y + dy), alpha=min(1, p * 3), blur=8, off=(0, 4), op=0.5)
def compose(base, lay):
    base = base.convert("RGBA"); base.alpha_composite(lay); return base.convert("RGB")

# ================= CH1 THE HIDDEN CRASH =================
def sc6(g):
    i = 6; base = chap_scene(g, i, 6); overlays(base, g, i, bugon=False, caps=False); return base
ROWS7 = [("CRWV", "COREWEAVE", -77.8, RED), ("ORCL", "ORACLE", -70.4, RED), ("NVDA", "NVIDIA", -46.7, RED),
         ("GOOGL", "ALPHABET", -33.2, RED), ("MSFT", "MICROSOFT", -20.9, (255, 120, 90))]
def sc7_8(g, i):
    base = navy(g); d = ImageDraw.Draw(base)
    d.text((90, 100 + 20), "FROM EACH STOCK'S PEAK", font=font("xbold", 30), fill=MUTED)
    ts = [cap(7, 0)[0], cap(7, 1)[0], cap(7, 2)[0], cap(7, 3)[0], at_word(7, "Microsoft")]
    rows = [(s, n, v, ts[k], c, False) for k, (s, n, v, c) in enumerate(ROWS7)]
    t8 = S0(8)
    rows += [("META", "META", -13.0, t8 + 0.2, (255, 150, 110), False), ("AMZN", "AMAZON", -11.1, t8 + 0.5, (255, 150, 110), False),
             (None, "S&P 500", -9.6, cap(8, 0)[0] + 1.0, BLUE, g >= cap(8, 0)[0] + 1.4)]
    hbar_rows(base, g, rows, y0=170, rowh=80)
    overlays(base, g, i, src="YAHOO FINANCE · CLOSE DEC 11, 2026", src_t=S0(7) + 0.1, cap_y=850, cap_w=1100)
    return base
def sc7(g): return sc7_8(g, 7)
def sc8(g): return sc7_8(g, 8)
def sc9(g):
    i = 9; base = photo_bg("micron", g, S0(i), S1(i), dark=0.72, blur=6, left=False)
    d = ImageDraw.Draw(base); t0 = cap(i, 1)[0]
    pill(base, "CHIP STOCKS · FROM JUNE 2026 PEAKS", 90, 150, S0(i) + 0.3, g, bg=HONEY, fg=INK, size=36)
    rows = [("MU", "MICRON", -37.6, t0, RED, False), ("AVGO", "BROADCOM", -27.2, at_word(i, "Broadcom"), RED, False),
            ("#SMH", "CHIP ETF (SMH)", -36.2, at_word(i, "semiconductor"), RED, False)]
    rows = [(s, n, v, t, c, h) for s, n, v, t, c, h in rows]
    hbar_rows(base, g, rows, y0=290, rowh=130, x0=640, maxw=1000, maxv=50, bh=70, chip=80)
    if g >= at_word(i, "semiconductor"):   # replace S&P text chip with SMH label
        pass
    overlays(base, g, i, src="YAHOO FINANCE · CLOSE DEC 11, 2026", cred=PH["micron"][1], cap_y=800)
    return base
NVL = [(d, c) for d, c in HIST["NVDAmax"] if "2022-09-01" <= d < "2026-09-21"] + [(d, c) for d, c in HIST["NVDA"] if d >= "2026-09-21"]
LC10 = LChart("nvlong", NVL, yr=(260, 0), yticks=[0, 50, 100, 150, 200, 250], yfmt=lambda v: f"${v:.0f}")
def sc10(g):
    i = 10; base = navy(g); t0 = cap(i, 1)[0]
    lay, endp = LC10.render(base, g, t0 - 0.2, 4.5, col=GREEN, upto="2026-10-06")
    if g >= cap(i, 2)[0]:
        lay, endp = LC10.render(base, g, cap(i, 2)[0], 1.8, col=GREEN, start=0)
        a, b = LC10.pts(LC10.j("2026-10-06") + 1)[-1], None
    dot_label(lay, LC10.pt("2022-10-10"), "$11 · OCT 2022", GREEN, dy=-80, g=g, t0=t0)
    dot_label(lay, LC10.pt("2026-10-06"), "$239 · OCT 6, 2026", HONEY, dx=-160, dy=-30, g=g, t0=t0 + 3.6)
    if g >= cap(i, 2)[0] + 1.6: dot_label(lay, LC10.pt("2026-12-11"), "$127.53", RED, dx=-40, dy=60, g=g, t0=cap(i, 2)[0] + 1.6)
    base = compose(base, lay)
    d = ImageDraw.Draw(base)
    if g >= t0:
        d.text((90, 200), "NVIDIA SINCE OCT 2022", font=font("xbold", 32), fill=GREEN)
        if g < cap(i, 2)[0]: counter(base, 84, 250, g, t0, 1, 21.3, dec=0, prefix="×", size=170, dur=4.2, col1=GREEN)
        else: counter(base, 84, 250, g, cap(i, 2)[0], 21.3, 11.4, dec=0, prefix="×", size=170, dur=1.8, col0=GREEN, col1=HONEY)
    overlays(base, g, i, src="YAHOO FINANCE · SPLIT-ADJUSTED · WEEKLY TO SEP, DAILY AFTER", cap_y=760, cap_w=540)
    return base
TOP7 = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA"]
def pie3d(frac, R=(560, 330), depth=46, col=HONEY, rest=(52, 64, 92), explode=24):
    w, h = R; im = Image.new("RGBA", (w + 80, h + depth + 80), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    a0 = -90; a1 = -90 + 360 * frac
    for z in range(depth, -1, -2):
        top = z == 0
        for (s, e, c, ex) in ((a1, a0 + 360, rest, 0), (a0, a1, col, explode)):
            if e - s < 0.5: continue
            mid = math.radians((s + e) / 2); ox, oy = ex * math.cos(mid), ex * math.sin(mid) * h / w
            cc = c if top else mix(c, (0, 0, 0), 0.45)
            d.pieslice([40 + ox, 40 + oy + z, 40 + w + ox, 40 + h + oy + z], s, e, fill=cc + (255,))
    return im
def sc11(g):
    i = 11; base = navy(g); t1 = cap(i, 1)[0]
    p = eo(prog(g, S0(i) + 0.3, 1.0)); frac = 0.337 * eo(prog(g, t1, 1.2))
    pie = pie3d(max(0.001, frac)); pie = scaled(pie, lerp(0.85, 1, p))
    paste_with_shadow(base, pie, (1180 - pie.width / 2, 520 - pie.height / 2), alpha=min(1, p * 2), blur=30, off=(0, 24), op=0.6)
    d = ImageDraw.Draw(base)
    if g >= S0(i) + 0.4:
        d.text((90, 190), "THE S&P 500", font=font("black", 84), fill=IVORY)
        d.text((92, 300), "= 500 COMPANIES", font=font("xbold", 46), fill=MUTED)
    if g >= t1:
        counter(base, 84, 400, g, t1, 0, 33.7, dec=1, suffix="%", size=150, dur=1.2, col1=HONEY)
        d.text((92, 580), "THE 7 BIGGEST TECH STOCKS", font=font("xbold", 38), fill=HONEY)
        for k, s in enumerate(TOP7):
            pq = prog(g, t1 + 0.4 + k * 0.12, 0.25)
            if pq > 0: alpha_paste(base, logo(s, 84), (92 + k * 100, 650 + lerp(30, 0, eo(pq))), min(1, pq * 3))
    overlays(base, g, i, src="STOCK ANALYSIS VIA MOTLEY FOOL · NOV 2026", cap_y=820, cap_w=900)
    return base
TL12 = [("OCT 6", "THE TOP", HONEY), ("NOV 5", "NASDAQ −5.5%", RED), ("NOV 12", "CEO RESIGNS", RED), ("NOV 19", "ANTHROPIC IPO", BLUE),
        ("NOV 20", "NVIDIA −14%", RED), ("NOV 23", "CEO BACK +31%", GREEN), ("DEC 9", "DATA CENTER PAUSED", RED), ("DEC 11", "COREWEAVE OUT", RED)]
def sc12(g):
    i = 12; base = navy(g); sp = 430
    focus = 0.0
    t1, t2 = cap(i, 1)[0], cap(i, 2)[0]
    if g >= t1: focus = lerp(0, 1, eio(prog(g, t1, 0.8)))
    if g >= t2: focus = lerp(1, 7, eio(prog(g, t2, max(1.0, S1(i) - t2 - 0.3))))
    cx = W / 2; ry = 560; d = ImageDraw.Draw(base)
    d.line([(0, ry), (W, ry)], fill=(60, 74, 110), width=6)
    for k, (dt, lab, col) in enumerate(TL12):
        x = cx + (k - focus) * sp
        if x < -300 or x > W + 300: continue
        dist = abs(k - focus); s = max(0.55, 1 - 0.22 * dist); a = max(0.25, 1 - 0.35 * dist)
        reveal = g >= (S0(i) + 0.3 if k == 0 else (t1 if k == 1 else t2 + (k - 2) * 0.25))
        if not reveal: continue
        d.ellipse([x - 16, ry - 16, x + 16, ry + 16], fill=col, outline=WHITE, width=4)
        card = card_img([(dt, 40, col, "black"), (lab, 34, IVORY, "xbold")], accent=col if dist < 0.5 else None)
        card = scaled(card, s); yy = ry - 60 - card.height if k % 2 == 0 else ry + 60
        paste_with_shadow(base, card, (x - card.width / 2, yy), alpha=a, blur=18, off=(0, 12), op=0.5)
    overlays(base, g, i, src="YAHOO FINANCE · SEC · COMPANY STATEMENTS", cap_y=880, cap_w=1100)
    return base

# ================= CH2 THIRTY DAYS =================
def doc_card(title, lines, w=720, stamp=None):
    h = 120 + 64 * len(lines) + 40; im = rrect(w, h, 18, (250, 250, 246, 255)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, 16], fill=(30, 40, 70)); d.text((40, 44), title, font=font("black", 40), fill=INK)
    for k, s in enumerate(lines): d.text((40, 120 + k * 64), s, font=font("semi", 36), fill=(60, 60, 60))
    return im
def sc13(g):
    i = 13; base = photo_bg("nvcampus", g, S0(i), S1(i), dark=0.62, blur=4, fy=0.35, tint=(6, 14, 10))
    hu = cutout("huang16", 860, fade=260, lfade=60); s = lerp(1.0, 1.04, eio(clamp((g - S0(i)) / 10)))
    im = scaled(hu, s); rim_paste(base, im, (1580 - im.width / 2, H - im.height + 20), col=(150, 200, 120), a=0.5)
    alpha_paste(base, grad_mask(860, 1080, 0.0, 0.9), (0, 0))
    t0 = STARTS[i]
    dc_ = doc_card("SEC FORM 8-K · NVIDIA", ["Current report", "CEO transition", "November 2026"], w=640)
    card_swing(base, dc_, 450, 380, g, t0 + 0.3, dur=0.6, from_angle=65, tilt=-3)
    if g >= at_word(i, "resigned"): slam(base, stamp_img("RESIGNED", "NOV 12, 2026", RED, size=84), 520, 470, g, at_word(i, "resigned") - 0.05, rot=-8)
    pill(base, "CO-FOUNDER · CEO FOR 33 YEARS", 90, 660, at_word(i, "co-founded"), g, bg=IVORY, fg=INK, size=36)
    pill(base, "NO REASON GIVEN", 90, 740, cap(i, 1)[0], g, bg=RED, fg=WHITE, size=40)
    overlays(base, g, i, src="NVIDIA SEC FILING (8-K) · NOV 2026", src_t=t0, cred=CRED["huang16"] + " · " + PH["nvcampus"][1], cap_y=860, cap_w=1000)
    return base
def sc14(g):
    i = 14; base = photo_bg("nvcampus", g, S0(i), S1(i), dark=0.66, blur=6, fy=0.6, tint=(6, 10, 20))
    kr = cutout("kress", 900, fade=260); im = scaled(kr, lerp(1.0, 1.04, eio(clamp((g - S0(i)) / 8))))
    rim_paste(base, im, (1560 - im.width / 2, H - im.height + 20), col=BLUE, a=0.5)
    alpha_paste(base, grad_mask(860, 1080, 0.0, 0.9), (0, 0))
    pop_in(base, card_img([("BOARD OF DIRECTORS", 34, MUTED, "xbold"), ("INDEPENDENT", 64, IVORY, "black"), ("INQUIRY", 64, IVORY, "black")], accent=HONEY), 90, 200, g, STARTS[i] + 0.3)
    pill(base, "COLETTE KRESS · CFO → INTERIM CEO", 90, 560, at_word(i, "Colette"), g, bg=BLUE, fg=INK, size=40)
    overlays(base, g, i, src="NVIDIA SEC FILING (8-K) · NOV 2026", cred=CRED["kress"], cap_y=820, cap_w=1000)
    return base
def sc15(g):
    i = 15; base = photo_bg("nasdaq", g, S0(i), S1(i) + 1, dark=0.62, fy=0.3, tint=(6, 18, 36), blur=5)
    lg = logo("ANT", 210); pop_in(base, lg, 90, 230, g, S0(i) + 0.1)
    t0 = cap(i, 1)[0]
    pill(base, "NOV 19, 2026", 340, 222, S0(i) + 0.3, g, bg=(30, 36, 52), fg=IVORY, size=34)
    pill(base, "LARGEST IPO EVER", 340, 300, at_word(i, "biggest") - 0.1, g, bg=HONEY, fg=INK, size=60)
    if g >= t0:
        pill(base, "IPO PRICE → FIRST TRADE", 90, 480, t0, g, bg=IVORY, fg=INK, size=32)
        counter(base, 85, 540, g, t0 + 0.6, 83.00, 111.50, dec=2, size=170, prefix="$", dur=1.4, col0=IVORY, col1=GREEN)
    overlays(base, g, i, src="NPR · FOX BUSINESS · NOV 19, 2026", cred=PH["nasdaq"][1], cap_y=860)
    return base
NVD = series("NVDA", "2026-10-01")
LC16 = LChart("nvd", NVD, yr=(250, 110), yticks=[120, 160, 200, 240], yfmt=lambda v: f"${v:.0f}", xmode="month")
def sc16(g):
    i = 16; base = navy(g)
    lay, endp = LC16.render(base, g, S0(i) + 0.2, 2.2, col=RED, upto="2026-11-20")
    dot_label(lay, LC16.pt("2026-11-12"), "NOV 12 · CEO RESIGNS", RED, dx=-120, dy=-90, g=g, t0=S0(i) + 1.4)
    dot_label(lay, LC16.pt("2026-11-20"), "NOV 20 · −14.0% · WORST DAY SINCE DEEPSEEK (JAN 2025)", RED, dx=-330, dy=50, g=g, t0=STARTS[i] + 0.6, size=24)
    base = compose(base, lay)
    d = ImageDraw.Draw(base); d.text((90, 200), "NVIDIA · NOV 20", font=font("xbold", 32), fill=RED)
    counter(base, 84, 250, g, STARTS[i] + 0.6, 0, -14.0, dec=1, suffix="%", size=150, dur=0.8, col1=RED)
    if g >= cap(i, 1)[0]:
        d.text((90, 460), "S&P 500 · THAT WEEK", font=font("xbold", 32), fill=BLUE)
        counter(base, 84, 510, g, cap(i, 1)[0], 0, -8.6, dec=1, suffix="%", size=130, dur=0.8, col1=BLUE)
    overlays(base, g, i, src="YAHOO FINANCE · DAILY CLOSES", cap_y=760, cap_w=540)
    return base
def sc17(g):
    i = 17; base = photo_bg("nvcampus", g, S0(i), S1(i), dark=0.55, blur=4, fy=0.35, tint=(6, 20, 12))
    hu = cutout("huang", 1000, fade=300, lfade=200); im = scaled(hu, lerp(1.0, 1.05, eio(clamp((g - S0(i)) / 10))))
    rim_paste(base, im, (1650 - im.width / 2, H - im.height + 30), col=(150, 220, 120), a=0.6)
    alpha_paste(base, grad_mask(860, 1080, 0.0, 0.9), (0, 0))
    slam(base, stamp_img("REINSTATED", "NOV 23, 2026", GREEN, size=100), 520, 300, g, at_word(i, "brought") - 0.1, rot=-4)
    if g >= cap(i, 1)[0]:
        ImageDraw.Draw(base).text((90, 470), "NVIDIA · ONE DAY", font=font("xbold", 30), fill=GREEN)
        counter(base, 84, 510, g, cap(i, 1)[0], 0, 31.5, dec=1, prefix="+", suffix="%", size=130, dur=0.8, col1=GREEN)
    pill(base, "S&P +4.7% · BEST DAY SINCE APR 2025", 90, 680, at_word(i, "best day"), g, bg=BLUE, fg=INK, size=34)
    pill(base, "BOARD INQUIRY STILL OPEN", 90, 760, cap(i, 2)[0], g, bg=IVORY, fg=INK, size=34)
    overlays(base, g, i, src="NVIDIA 8-K · CNBC · AXIOS · NOV 23, 2026", cred=CRED["huang"], cap_y=860, cap_w=1000)
    return base
def sc18(g):
    i = 18; base = navy(g)
    lay, endp = LC16.render(base, g, S0(i) + 0.2, 3.2, col=RED, ease=eo)
    yl = LC16.y(125.53); dd = ImageDraw.Draw(lay)
    if g >= S0(i) + 0.6:
        for xx in range(int(LC16.x(LC16.j("2026-11-20"))), 1840, 22): dd.line([(xx, yl), (xx + 12, yl)], fill=HONEY + (200,), width=3)
        dot_label(lay, LC16.pt("2026-11-20"), "NOV 20 LOW · $125.53", HONEY, dx=-200, dy=50, g=g, t0=S0(i) + 0.6)
    dot_label(lay, LC16.pt("2026-11-23"), "CEO BACK · $165.05", GREEN, dx=0, dy=-90, g=g, t0=S0(i) + 1.0)
    if g >= S0(i) + 3.3: dot_label(lay, LC16.pt("2026-12-11"), "DEC 11 · $127.53", RED, dx=-100, dy=-100, g=g, t0=S0(i) + 3.3)
    base = compose(base, lay)
    ImageDraw.Draw(base).text((90, 200), "SINCE HUANG CAME BACK", font=font("xbold", 32), fill=RED)
    counter(base, 84, 250, g, S0(i) + 1.0, 0, -22.7, dec=1, suffix="%", size=150, dur=2.6, col1=RED)
    overlays(base, g, i, src="YAHOO FINANCE · DAILY CLOSES", cap_y=760, cap_w=540)
    return base
def sc19(g):
    i = 19; base = photo_bg("pp", g, S0(i), S1(i), dark=0.6, fy=0.45, tint=(10, 12, 24), z=(1.0, 1.06))
    pop_in(base, pin_card(), 90, 170, g, S0(i) + 0.3)
    pill(base, "BEHIND A $45B ANTHROPIC DEAL", 90, 450, at_word(i, "forty-five"), g, bg=HONEY, fg=INK, size=34)
    if g >= cap(i, 1)[0]:
        nc = news_card("NSCALE", "DEC 9, 2026", 'Financing "not yet secured"; expects to close in Q1 2027', accent=RED, kind="STATEMENT", w=900)
        card_swing(base, nc, 1380, 600, g, cap(i, 1)[0], dur=0.6, from_angle=-60, tilt=2)
    overlays(base, g, i, src="NSCALE VIA BLOOMBERG / ITV · DEC 9–10", cred=PH["pp"][1], cap_y=860)
    return base
NDXG = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "AVGO", "TSLA", "MU", "CRWV", "ALNY", "DXCM", "MCHP", "ODFL"]
def sc20(g):
    i = 20; base = navy(g); t0 = at_word(i, "CoreWeave")
    ImageDraw.Draw(base).text((150, 150), "NASDAQ 100", font=font("black", 72), fill=IVORY)
    pill(base, "ANNUAL RESHUFFLE · EFFECTIVE DEC 21", 150, 250, S0(i) + 0.3, g, bg=IVORY, fg=INK, size=32)
    for k, s in enumerate(NDXG):
        x = 150 + (k % 7) * 240; y = 380 + (k // 7) * 240
        p = prog(g, S0(i) + 0.2 + k * 0.05, 0.3)
        if p <= 0: continue
        lg = logo(s, 170)
        if s == "CRWV" and g >= t0:
            q = prog(g, t0 + 0.4, 0.9)
            ring = rrect(186, 186, 40, RED + (255,)); alpha_paste(base, ring, (x - 8, y - 8 + 300 * eio(q)), 1 - q)
            alpha_paste(base, lg, (x, y + 300 * eio(q)), 1 - q)
            if q > 0.2: pill(base, "OUT", x + 40, y + 60, t0 + 0.6, g, bg=RED, fg=WHITE, size=40)
        else: alpha_paste(base, lg, (x, y + lerp(30, 0, eo(p))), min(1, p * 3))
    overlays(base, g, i, src="NASDAQ · DEC 11, 2026", cap_y=880, cap_w=1300)
    return base
NODES = {"lend": (290, 360, "LENDERS", "LOANS · INVESTORS"), "neo": (960, 360, "NEOCLOUDS", "COREWEAVE · NSCALE"),
         "nvda": (1640, 360, "NVIDIA", "CHIPS"), "labs": (960, 760, "AI LABS", "ANTHROPIC · OPENAI")}
def node_card(key, lit, col=HONEY):
    x, y, a, b = NODES[key]
    return card_img([(a, 44, col if lit else MUTED, "black"), (b, 26, IVORY if lit else MUTED, "xbold")], accent=col if lit else None)
def arrow(lay, p0, p1, col, g, t0, label=None, dashed=False, flow=True):
    if g < t0: return
    p = eo(prog(g, t0, 0.6)); x0, y0 = p0; x1, y1 = p1; xe, ye = lerp(x0, x1, p), lerp(y0, y1, p)
    d = ImageDraw.Draw(lay)
    if dashed:
        n = int(math.hypot(xe - x0, ye - y0) / 30)
        for k in range(n):
            a = k / max(1, n); b = (k + 0.55) / max(1, n)
            d.line([(lerp(x0, xe, a), lerp(y0, ye, a)), (lerp(x0, xe, b), lerp(y0, ye, b))], fill=col + (255,), width=8)
    else: d.line([(x0, y0), (xe, ye)], fill=col + (255,), width=8)
    ang = math.atan2(y1 - y0, x1 - x0)
    if p >= 1:
        hx, hy = x1, y1; d.polygon([(hx, hy), (hx - 34 * math.cos(ang - 0.4), hy - 34 * math.sin(ang - 0.4)), (hx - 34 * math.cos(ang + 0.4), hy - 34 * math.sin(ang + 0.4))], fill=col + (255,))
        if flow:
            for k in range(3):
                f = ((g * 0.6 + k / 3) % 1); fx, fy = lerp(x0, x1, f), lerp(y0, y1, f)
                d.ellipse([fx - 9, fy - 9, fx + 9, fy + 9], fill=WHITE)
    if label:
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2; tg = pill_img(label, col, INK if col != RED else WHITE, size=26)
        if abs(y1 - y0) > abs(x1 - x0): alpha_paste(lay, tg, (mx + 24, my - tg.height / 2), min(1, p * 2))
        else: alpha_paste(lay, tg, (mx - tg.width / 2, my + 26), min(1, p * 2))
def flow_scene(g, i, phase):
    base = navy(g); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    t = [STARTS[21] + 0.3, at_word(21, "borrow"), at_word(21, "buy Nvidia"), at_word(21, "rent them")]
    bad = phase == 2 and g >= STARTS[22] + 0.3
    if g >= t[1] or phase == 2: arrow(lay, (500, 360), (770, 360), RED if bad else GREEN, g, t[1] if phase == 1 else -1, "FINANCING HARDER" if bad else "LOANS", dashed=bad, flow=not bad)
    if g >= t[2] or phase == 2: arrow(lay, (1150, 360), (1520, 360), (120, 130, 150) if bad and g >= STARTS[22] + 1.6 else GREEN, g, t[2] if phase == 1 else -1, "FEWER ORDERS" if bad and g >= STARTS[22] + 1.6 else "CHIP ORDERS", flow=not bad)
    if g >= t[3] or phase == 2: arrow(lay, (960, 450), (960, 670), GREEN, g, t[3] if phase == 1 else -1, "RENTS COMPUTE")
    base = compose(base, lay)
    for k, key in enumerate(["neo", "lend", "nvda", "labs"]):
        tt = [t[0], t[1] - 0.2, t[2] - 0.2, t[3] - 0.2][k]
        if phase == 2: tt = -1
        p = prog(g, tt, 0.35)
        if p <= 0: continue
        col = RED if (bad and key == "lend") else HONEY
        c = node_card(key, True, col); x, y = NODES[key][:2]
        paste_with_shadow(base, scaled(c, lerp(0.8, 1, back(p))), (x - c.width / 2, y - c.height / 2), alpha=min(1, p * 3), blur=20, off=(0, 14), op=0.55)
    if phase == 2 and g >= cap(22, 1)[0]:
        pill(base, "THE ENGINE OF THE BOOM", W / 2, 150, cap(22, 1)[0], g, bg=HONEY, fg=INK, size=44, ha="center")
    overlays(base, g, i, src="EXPLAINER · SIMPLIFIED", cap_y=880, cap_w=1300)
    return base
def sc21(g): return flow_scene(g, 21, 1)
def sc22(g): return flow_scene(g, 22, 2)
def sc23(g):
    i = 23; base = photo_bg("pp", g, S0(i), S1(i), dark=0.72, blur=6, tint=(10, 12, 24))
    c1 = card_img([("NSCALE", 34, MUTED, "xbold"), ("DROPPED", 40, IVORY, "black"), ("$1.65B", 110, RED, "black"), ("ANYSCALE ACQUISITION", 34, IVORY, "xbold")], accent=RED)
    c2 = card_img([("ANTHROPIC CONTRACT", 34, MUTED, "xbold"), ("CAN WALK AWAY", 70, HONEY, "black"), ("if Nscale misses financing", 34, IVORY, "semi"), ("or delivery deadlines", 34, IVORY, "semi")], accent=HONEY)
    card_swing(base, c1, 480, 420, g, STARTS[i] + 0.3, dur=0.6, from_angle=60, tilt=-2)
    card_swing(base, c2, 1380, 420, g, cap(i, 1)[0], dur=0.6, from_angle=-60, tilt=2)
    overlays(base, g, i, src="NSCALE · BLOOMBERG · DEC 2026", cred=PH["pp"][1], cap_y=860)
    return base
def sc24(g):
    i = 24; base = photo_bg("dc", g, S0(i), S1(i), dark=0.65, blur=3, tint=(14, 10, 20), left=False)
    head3d(base, "IS THE MONEY", W / 2, 300, S0(i) + 0.2, g, size=150, top=(255, 255, 255), bot=(200, 210, 230), side=(40, 50, 80), depth=14)
    head3d(base, "RUNNING OUT?", W / 2, 490, S0(i) + 0.6, g, size=150, top=(255, 130, 110), bot=(230, 40, 30), side=(90, 10, 5), depth=14)
    overlays(base, g, i, cred=PH["dc"][1] + " (illustrative)", caps=False)
    return base

# ================= CH3 FOLLOW THE MONEY =================
def sc25(g):
    i = 25; base = navy(g); t0 = STARTS[i]
    for k, s in enumerate(["AMZN", "MSFT", "GOOGL", "META"]):
        p = prog(g, at_word(i, ["Amazon", "Microsoft", "Google", "Meta"][k]) - 0.1, 0.3)
        if p > 0: alpha_paste(base, logo(s, 110), (90 + k * 130, 180 + lerp(30, 0, eo(p))), min(1, p * 3))
    if g >= at_word(i, "seven hundred"):
        counter(base, 84, 330, g, at_word(i, "seven hundred"), 0, 720, dec=0, prefix="$", suffix="B+", size=190, dur=1.6, col1=HONEY)
        ImageDraw.Draw(base).text((92, 540), "CAPITAL SPENDING · 2026", font=font("xbold", 38), fill=MUTED)
    tb = cap(i, 1)[0]
    vbar(base, 1150, 860, 220, 600, 1 / 3, (110, 125, 155), "TWO YEARS AGO", "≈ ⅓", g, tb, ghost=False)
    vbar(base, 1480, 860, 220, 600, 1.0, HONEY, "2026", "$720B+", g, at_word(i, "seven hundred"), dur=1.6)
    overlays(base, g, i, src="NYT VIA YAHOO · FT · DEC 2026", src_t=t0, cap_y=760, cap_w=900)
    return base
def fcf_bar(base, x, zero, val, lab, sub, g, t0, sym):
    p = eo(prog(g, t0, 0.8))
    if p <= 0: return
    alpha_paste(base, logo(sym, 120), (x + 40, 180), min(1, p * 3))
    h = 46 * abs(val) * p; sl = slab_v(200, h, RED)
    paste_with_shadow(base, sl, (x, zero - 16), blur=14, off=(0, 8), op=0.5)
    d = ImageDraw.Draw(base); d.text((x - 10, zero + h + 20), f"−${abs(val) * p:.1f}B", font=font("black", 60), fill=RED)
    d.text((x - 10, 330), lab, font=font("xbold", 30), fill=IVORY)
    if p >= 1: pill(base, sub, x - 10, zero + h + 110, t0 + 0.8, g, bg=IVORY, fg=INK, size=28)
def sc26(g):
    i = 26; base = navy(g); zero = 430; d = ImageDraw.Draw(base)
    d.line([(800, zero), (1840, zero)], fill=(255, 255, 255, 120), width=3); d.text((800, zero - 44), "FREE CASH FLOW = 0", font=font("xbold", 26), fill=MUTED)
    d.text((90, 180), "Q3 2026", font=font("black", 80), fill=IVORY); d.text((92, 290), "FREE CASH FLOW", font=font("xbold", 44), fill=RED)
    fcf_bar(base, 950, zero, 9.1, "ALPHABET", "2ND RED QUARTER IN A ROW", g, cap(i, 1)[0] + 0.5, "GOOGL")
    fcf_bar(base, 1450, zero, 2.1, "META", "FIRST SINCE 2012", g, cap(i, 2)[0], "META")
    overlays(base, g, i, src="COMPANY Q3 REPORTS VIA REUTERS / LSEG", cap_y=800, cap_w=700)
    return base
def sc27(g):
    i = 27; base = navy(g)
    c1 = card_img([("ALPHABET · Q3 CAPEX", 34, MUTED, "xbold"), ("$51.4B", 120, HONEY, "black"), ("RECORD · STOCK −10% THAT DAY", 34, RED, "black")], w=760, accent=HONEY)
    c2 = card_img([("META · CAPEX", 34, MUTED, "xbold"), ("$34.9B", 120, HONEY, "black"), ("+80% FROM A YEAR EARLIER", 34, IVORY, "black")], w=760, accent=HONEY)
    card_swing(base, c1, 520, 400, g, STARTS[i] + 0.2, dur=0.6, from_angle=60)
    card_swing(base, c2, 1400, 400, g, cap(i, 1)[0], dur=0.6, from_angle=-60)
    if g >= STARTS[i] + 0.2: alpha_paste(base, logo("GOOGL", 90), (150, 190))
    if g >= cap(i, 1)[0]: alpha_paste(base, logo("META", 90), (1030, 190))
    overlays(base, g, i, src="COMPANY REPORTS · Q3 2026", cap_y=820, cap_w=1300)
    return base
def sc28(g):
    i = 28; base = navy(g); t0 = cap(i, 1)[0]
    head3d(base, "DEBT", 400, 200, at_word(i, "Debt") - 0.1, g, size=170, top=(255, 130, 110), bot=(230, 40, 30), side=(90, 10, 5), depth=14)
    vbar(base, 1150, 880, 230, 640, 130 / 680, (110, 125, 155), "ALL OF 2023", "$130B", g, t0 + 1.0)
    vbar(base, 1500, 880, 230, 640, 1.0, RED, "2026 (TO OCT)", "$680B+", g, at_word(i, "six hundred") - 0.1, dur=1.6)
    if g >= at_word(i, "five times"): pill(base, "≈ 5×", 1170, 480, at_word(i, "five times"), g, bg=RED, fg=WHITE, size=56)
    if g >= cap(i, 2)[0]:
        pop_in(base, card_img([("FEDERAL RESERVE", 30, MUTED, "xbold"), ("FINANCIAL STABILITY", 44, IVORY, "black"), ("REPORT · NOV 13, 2026", 44, IVORY, "black")], accent=BLUE), 90, 470, g, cap(i, 2)[0])
    overlays(base, g, i, src="FED FINANCIAL STABILITY REPORT · NOV 2026", src_t=t0, cap_y=820, cap_w=900)
    return base
def gauge(pct, size=520, col=RED, base_pct=None):
    im = Image.new("RGBA", (size, size // 2 + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = size // 2 - 20; c = (size // 2, size // 2)
    bb = [c[0] - r, c[1] - r, c[0] + r, c[1] + r]
    d.arc(bb, 180, 360, fill=(50, 60, 85), width=46)
    if base_pct: d.arc(bb, 180, 180 + 180 * base_pct, fill=(110, 125, 155), width=46)
    d.arc(bb, 180, 180 + 180 * pct, fill=col, width=46)
    a = math.radians(180 + 180 * pct); d.line([c, (c[0] + (r - 60) * math.cos(a), c[1] + (r - 60) * math.sin(a))], fill=WHITE, width=10)
    d.ellipse([c[0] - 18, c[1] - 18, c[0] + 18, c[1] + 18], fill=WHITE)
    return im
def sc29(g):
    i = 29; base = photo_bg("eccles", g, S0(i), S1(i), dark=0.66, tint=(8, 12, 26))
    t0 = STARTS[i] + 0.4; pv = lerp(0.5, 0.87, eio(prog(g, at_word(i, "eighty-seven"), 1.2)))
    if g < at_word(i, "spring"): pass
    ga = gauge(pv, base_pct=0.5 if g >= at_word(i, "spring") else None); paste_with_shadow(base, ga, (1200, 300), blur=20, off=(0, 12), op=0.5)
    counter(base, 84, 230, g, at_word(i, "eighty-seven"), 50, 87, dec=0, suffix="%", size=220, dur=1.2, col1=RED)
    d = ImageDraw.Draw(base)
    if g >= at_word(i, "eighty-seven"): d.text((92, 480), "OF FED CONTACTS: AI IS A TOP RISK", font=font("xbold", 40), fill=IVORY)
    pill(base, "SPRING 2026: 50%", 92, 560, at_word(i, "spring"), g, bg=(110, 125, 155), fg=INK, size=40)
    overlays(base, g, i, src="FED FINANCIAL STABILITY REPORT · NOV 2026", cred=PH["eccles"][1], cap_y=820, cap_w=1000)
    return base
def slices(base, x, y, w, h, n, col, g, t0, label):
    d = ImageDraw.Draw(base); d.text((x, y - 50), label, font=font("xbold", 32), fill=IVORY)
    for k in range(n):
        p = prog(g, t0 + k * 0.12, 0.25)
        if p <= 0: continue
        sw = w / n - 10; sl = slab_v(int(sw), h * eo(p), col, d=10)
        alpha_paste(base, sl, (x + k * (w / n), y + h - h * eo(p) - 10))
        d.text((x + k * (w / n) + sw / 2 - 12, y + h + 12), f"Y{k + 1}", font=font("xbold", 24), fill=MUTED)
def sc30(g):
    i = 30; base = navy(g)
    slices(base, 120, 230, 900, 110, 6, BLUE, g, at_word(i, "spread"), "CHIP COST SPREAD OVER 6 YEARS → SMALL YEARLY COST")
    slices(base, 120, 520, 900, 220, 3, RED, g, at_word(i, "spread") + 1.6, "IF CHIPS AGE FASTER → BIGGER YEARLY COST")
    if g >= cap(i, 1)[0]:
        c = card_img([("MICHAEL BURRY'S ESTIMATE", 32, MUTED, "xbold"), ("$176B", 130, RED, "black"), ("OF PROFITS OVERSTATED, 2026–28", 32, IVORY, "black"), ("COMPANIES DISPUTE THIS", 30, HONEY, "xbold")], accent=RED)
        card_swing(base, c, 1450, 430, g, cap(i, 1)[0], dur=0.6, from_angle=-60)
    overlays(base, g, i, src="FORTUNE · BURRY (HIS CLAIM) · EXPLAINER SIMPLIFIED", cap_y=860, cap_w=1000)
    return base
def sc31(g):
    i = 31; base = photo_bg("eccles", g, S0(i), S1(i), dark=0.6, tint=(8, 12, 26), z=(1.06, 1.0))
    pop_in(base, card_img([("FED · DEC 9, 2026", 34, MUTED, "xbold"), ("RATE HIKE", 70, RED, "black"), ("4.00–4.25%", 110, IVORY, "black")], accent=RED), 90, 190, g, STARTS[i] + 1.4)
    pill(base, "+2 MORE HIKES PENCILED IN FOR 2027", 90, 640, at_word(i, "penciled"), g, bg=HONEY, fg=INK, size=40)
    pill(base, "CHAIR KEVIN WARSH", 90, 730, at_word(i, "penciled") + 0.4, g, bg=INK, fg=IVORY, size=32)
    overlays(base, g, i, src="FEDERAL RESERVE · DEC 9, 2026", cred=PH["eccles"][1], cap_y=850)
    return base
def sc32(g):
    i = 32; base = navy(g)
    p = eo(prog(g, S0(i) + 0.2, 0.6)); lw = int(W / 2 * p)
    if lw > 2: alpha_paste(base, Image.new("RGBA", (lw, H), (120, 20, 20, 150)), (0, 0))
    head3d(base, "SPENDING", 480, 300, S0(i) + 0.4, g, size=110, top=(255, 130, 110), bot=(230, 40, 30), side=(90, 10, 5), depth=10)
    head3d(base, "DEBT · RATES", 480, 450, S0(i) + 0.6, g, size=90, top=(255, 130, 110), bot=(230, 40, 30), side=(90, 10, 5), depth=9)
    tb = at_word(i, "Here's")
    if g >= tb:
        q = eo(prog(g, tb, 0.6)); alpha_paste(base, Image.new("RGBA", (int(W / 2 * q) + 1, H), (20, 110, 50, 150)), (W - int(W / 2 * q) - 1, 0))
        head3d(base, "THE OTHER", 1440, 300, tb + 0.3, g, size=110, top=(200, 255, 220), bot=(34, 197, 94), side=(10, 70, 30), depth=10)
        head3d(base, "HALF", 1440, 450, tb + 0.5, g, size=110, top=(200, 255, 220), bot=(34, 197, 94), side=(10, 70, 30), depth=10)
    overlays(base, g, i, cap_y=820, cap_w=1300)
    return base

# ================= CH4 THE BULL CASE =================
def sc33(g):
    i = 33; base = navy(g); t1 = cap(i, 1)[0]
    alpha_paste(base, logo("NVDA", 110), (90, 180))
    d = ImageDraw.Draw(base); d.text((220, 200), "NVIDIA QUARTERLY REVENUE", font=font("black", 50), fill=IVORY)
    vbar(base, 760, 900, 240, 540, 57.0 / 130, (110, 125, 155), "YEAR AGO", "≈ $57B", g, t1)
    vbar(base, 1110, 900, 240, 540, 115.8 / 130, GREEN, "LAST QUARTER", "$115.8B", g, t1 + 0.5, dur=1.2)
    vbar(base, 1460, 900, 240, 540, 1.0, GREEN, "NEXT Q · GUIDE", "$130B", g, at_word(i, "guided"), ghost=True)
    if g >= at_word(i, "double"): pill(base, "+103%", 1130, 250, at_word(i, "double"), g, bg=GREEN, fg=INK, size=52)
    overlays(base, g, i, src="NVIDIA Q3 FY27 RESULTS · NOV 17, 2026", src_t=STARTS[i], cap_y=760, cap_w=600)
    return base
def sc34(g):
    i = 34; base = photo_bg("nasdaq", g, S0(i), S1(i), dark=0.72, blur=8, tint=(10, 10, 24))
    ht = cutout("hocktan", 880, fade=260); im = scaled(ht, lerp(1.0, 1.04, eio(clamp((g - S0(i)) / 10))))
    rim_paste(base, im, (1600 - im.width / 2, H - im.height + 20), col=(255, 120, 120), a=0.5)
    alpha_paste(base, grad_mask(860, 1080, 0.0, 0.9), (0, 0))
    alpha_paste(base, logo("AVGO", 100), (90, 170)); ImageDraw.Draw(base).text((210, 190), "BROADCOM · DEC 9", font=font("black", 50), fill=IVORY)
    ta = at_word(i, "two hundred and forty-five")
    counter(base, 84, 300, g, ta, 0, 245, dec=0, prefix="+", suffix="%", size=170, dur=1.0, col1=GREEN)
    pill(base, "AI CHIP SALES $22.3B", 92, 510, at_word(i, "twenty-two"), g, bg=IVORY, fg=INK, size=40)
    pill(base, "NEXT YEAR'S AI OUTLOOK: $115B → $125B", 92, 600, at_word(i, "raised"), g, bg=GREEN, fg=INK, size=40)
    overlays(base, g, i, src="BROADCOM FQ4 RESULTS · DEC 9, 2026", cred=CRED["hocktan"], cap_y=860, cap_w=1000)
    return base
def sc35(g):
    i = 35; base = navy(g)
    pop_in(base, logo("ANT", 180), 90, 190, g, STARTS[i] + 0.1)
    if g >= at_word(i, "thirty-three"):
        counter(base, 300, 190, g, at_word(i, "thirty-three"), 0, 33.2, dec=1, prefix="$", suffix="B", size=170, dur=1.0, col1=HONEY)
        ImageDraw.Draw(base).text((305, 390), "REVENUE · FIRST 9 MONTHS OF 2026", font=font("xbold", 40), fill=IVORY)
    pill(base, "+1,206% · SECONDARY REPORTS OF FILINGS", 92, 480, at_word(i, "twelve"), g, bg=GREEN, fg=INK, size=38)
    disc = card_img([("DISCLOSURE", 28, HONEY, "black"), ("This video was produced with help from Claude, made by Anthropic.", 32, IVORY, "semi")], accent=HONEY)
    pop_in(base, disc, 90, 640, g, STARTS[i] + 0.6)
    overlays(base, g, i, src="ANTHROPIC FILINGS VIA NEWS REPORTS", cap_y=860, cap_w=1100)
    return base
ANTS = series("ANT", "2026-11-19")
LC36 = LChart("ant", ANTS, yr=(132, 76), yticks=[80, 100, 120], yfmt=lambda v: f"${v:.0f}", xmode="month")
def sc36(g):
    i = 36; base = navy(g)
    lay, endp = LC36.render(base, g, S0(i) + 0.3, 3.0, col=GREEN)
    yl = LC36.y(83); dd = ImageDraw.Draw(lay)
    for xx in range(720, 1840, 22): dd.line([(xx, yl), (xx + 12, yl)], fill=HONEY + (200,), width=3)
    tg = pill_img("IPO PRICE $83", HONEY, INK, size=24); alpha_paste(lay, tg, (1840 - tg.width, yl + 10))
    dot_label(lay, LC36.pt("2026-11-19"), "DAY 1 CLOSE · $97.17", IVORY, dx=80, dy=-90, g=g, t0=at_word(i, "first day"))
    if g >= at_word(i, "finished"): dot_label(lay, LC36.pt("2026-12-11"), "DEC 11 · $121.64", GREEN, dx=-120, dy=60, g=g, t0=at_word(i, "finished"))
    base = compose(base, lay)
    alpha_paste(base, logo("ANT", 100), (90, 180))
    if g >= cap(i, 1)[0]:
        ImageDraw.Draw(base).text((90, 320), "VS IPO PRICE", font=font("xbold", 32), fill=GREEN)
        counter(base, 84, 370, g, cap(i, 1)[0], 0, 46.6, dec=1, prefix="+", suffix="%", size=150, dur=1.0, col1=GREEN)
        pill(base, "NVIDIA SAME MONTH: −12.6%", 90, 560, cap(i, 1)[0] + 1.0, g, bg=RED, fg=WHITE, size=30)
    overlays(base, g, i, src="YAHOO FINANCE · DAILY CLOSES", cap_y=760, cap_w=540)
    return base
def hbar_simple(base, x, y, w, frac, col, label, val, g, t0, h=90):
    p = eo(prog(g, t0, 0.9))
    if p <= 0: return
    d = ImageDraw.Draw(base); d.text((x, y - 48), label, font=font("xbold", 34), fill=IVORY)
    sl = slab_h(w * frac * p, h, col); paste_with_shadow(base, sl, (x, y), blur=12, off=(0, 8), op=0.5)
    d.text((x + w * frac * p + 40, y + 6), val, font=font("black", 64), fill=col)
def sc37(g):
    i = 37; base = navy(g)
    ImageDraw.Draw(base).text((120, 160), "NASDAQ 100 · PRICE / EARNINGS", font=font("black", 56), fill=IVORY)
    hbar_simple(base, 120, 340, 1300, 1.0, RED, "END OF 1999 (TRAILING)", "~104×", g, at_word(i, "a hundred and four") - 0.3)
    hbar_simple(base, 120, 570, 1300, 21 / 104, GREEN, "TODAY (FORWARD, ANALYST ESTIMATES)", "~19–23×", g, cap(i, 1)[0] + 0.3)
    if g >= at_word(i, "Different"): pill(base, "DIFFERENT MEASURES · NOT LIKE-FOR-LIKE", 120, 720, at_word(i, "Different"), g, bg=IVORY, fg=INK, size=32)
    overlays(base, g, i, src="HISTORICAL DATA · ANALYST ESTIMATES · DEC 2026", cap_y=850, cap_w=1300)
    return base
def sc38(g):
    i = 38; base = navy(g)
    ImageDraw.Draw(base).text((120, 160), "SHILLER CAPE · WHOLE S&P 500", font=font("black", 56), fill=IVORY)
    vbar(base, 760, 900, 240, 560, 18 / 44.2, (110, 125, 155), "LONG-RUN AVG", "~18", g, at_word(i, "Shiller"))
    vbar(base, 1110, 900, 240, 560, 40 / 44.2, HONEY, "TODAY", "≈ 40", g, at_word(i, "around forty") - 0.3)
    vbar(base, 1460, 900, 240, 560, 1.0, RED, "1999 RECORD", "44.2", g, cap(i, 1)[0])
    overlays(base, g, i, src="MORNINGSTAR · MOTLEY FOOL · DEC 2026", cap_y=760, cap_w=600)
    return base

# ================= CH5 2000 OR 1998? =================
def sc39(g):
    i = 39; base = chap_scene(g, i, 39); overlays(base, g, i, bugon=False, caps=True, cap_y=880, cap_w=1300); return base
IX40 = series("IXICd", "1995-01-01", "2015-06-30", step=4)
LC40 = LChart("ix", IX40, yr=(5600, 0), yticks=[1000, 2000, 3000, 4000, 5000], xmode="year", xstep=5)
SEPIA = (12, 16, 26)
def era_bg(g):
    base = navy(g); return Image.blend(base, Image.new("RGB", (W, H), (40, 30, 18)), 0.35)
def sc40(g):
    i = 40; base = era_bg(g)
    lay, endp = LC40.render(base, g, at_word(i, "January") - 0.2, max(2.5, cap(i, 1)[0] - at_word(i, "January")), col=HONEY, upto="2000-03-10")
    dot_label(lay, LC40.pt("1995-01-03"), "743 · JAN 1995", HONEY, dx=120, dy=-90, g=g, t0=at_word(i, "seven hundred"))
    if g >= at_word(i, "five thousand"): dot_label(lay, LC40.pt("2000-03-10"), "5,048 · MAR 2000", HONEY, dx=-240, dy=-10, g=g, t0=at_word(i, "five thousand"))
    base = compose(base, lay)
    ImageDraw.Draw(base).text((90, 200), "NASDAQ 1995 → 2000", font=font("xbold", 34), fill=HONEY)
    counter(base, 84, 250, g, at_word(i, "January"), 743, 5048, dec=0, size=140, dur=max(2.5, cap(i, 1)[0] - at_word(i, "January")), col1=HONEY)
    if g >= cap(i, 1)[0]: pill(base, "×6.8", 90, 450, cap(i, 1)[0], g, bg=HONEY, fg=INK, size=70)
    overlays(base, g, i, src="YAHOO FINANCE · NASDAQ COMPOSITE", cap_y=760, cap_w=540)
    return base
def sc41(g):
    i = 41; base = era_bg(g)
    lay, endp = LC40.render(base, g, S0(i) + 0.2, 4.5, col=HONEY, ease=lambda x: x)
    pk = LC40.pt("2000-03-10"); dd = ImageDraw.Draw(lay)
    for xx in range(int(pk[0]), int(endp[0]), 22): dd.line([(xx, pk[1]), (xx + 12, pk[1])], fill=RED + (160,), width=3)
    dot_label(lay, pk, "PEAK · MAR 2000", HONEY, dx=-200, dy=-10, g=g, t0=S0(i) + 0.3)
    if g >= at_word(i, "seventy-eight"): dot_label(lay, LC40.pt("2002-10-09"), "−78% · OCT 2002", RED, dx=60, dy=40, g=g, t0=at_word(i, "seventy-eight"))
    if g >= at_word(i, "fifteen"): dot_label(lay, LC40.pt("2015-04-23"), "BACK · APR 2015", GREEN, dx=-160, dy=-90, g=g, t0=at_word(i, "fifteen"))
    base = compose(base, lay)
    ImageDraw.Draw(base).text((90, 200), "PEAK TO BOTTOM", font=font("xbold", 34), fill=RED)
    counter(base, 84, 250, g, at_word(i, "seventy-eight"), 0, -77.9, dec=0, suffix="%", size=150, dur=1.0, col1=RED)
    if g >= at_word(i, "fifteen"): pill(base, "15 YEARS TO RECOVER", 90, 450, at_word(i, "fifteen"), g, bg=IVORY, fg=INK, size=40)
    overlays(base, g, i, src="YAHOO FINANCE · NASDAQ COMPOSITE", cap_y=760, cap_w=540)
    return base
CS = series("CSCOd", "1995-01-01", step=6)
LC42 = LChart("csco", CS, box=(700, 150, 1840, 900), yr=(125, 0), yticks=[20, 40, 60, 80, 100, 120], yfmt=lambda v: f"${v:.0f}", xmode="year", xstep=5)
def sc42(g):
    i = 42; base = era_bg(g)
    lay, endp = LC42.render(base, g, cap(i, 1)[0] - 0.4, 3.6, col=BLUE, ease=lambda x: x)
    if g >= at_word(i, "eighty-nine"): dot_label(lay, LC42.pt("2002-10-08"), "−89%", RED, dx=80, dy=-80, g=g, t0=at_word(i, "eighty-nine"))
    dot_label(lay, LC42.pt("2000-03-27"), "MAR 2000 · $80.06", HONEY, dx=120, dy=-20, g=g, t0=cap(i, 1)[0])
    if g >= at_word(i, "last December"): dot_label(lay, LC42.pt("2025-12-10"), "DEC 10, 2025 · BACK", GREEN, dx=-220, dy=-80, g=g, t0=at_word(i, "last December"))
    base = compose(base, lay)
    ch = cutout("chambers", 640, fade=200, lfade=0); rim_paste(base, ch, (330 - ch.width / 2, H - ch.height - 60), col=BLUE, a=0.5)
    alpha_paste(base, grad_mask(900, 1080, 0.0, 0.9), (0, 0))
    pill(base, "CISCO · CEO JOHN CHAMBERS", 60, 170, S0(i) + 0.3, g, bg=BLUE, fg=INK, size=32)
    if g >= at_word(i, "Twenty-six"): pill(base, "26 YEARS", 60, 250, at_word(i, "Twenty-six"), g, bg=HONEY, fg=INK, size=64)
    overlays(base, g, i, src="YAHOO FINANCE · CSCO (SPLIT-ADJUSTED)", cred=CRED["chambers"] + " (2010)", cap_y=780, cap_w=600)
    return base
NK = series("N225d", "1985-01-01", step=6)
LC43 = LChart("nk", NK, box=(700, 150, 1840, 900), yr=(70000, 0), yticks=[10000, 30000, 50000, 70000], yfmt=lambda v: f"{v / 1000:.0f}K", xmode="year", xstep=5)
def sc43(g):
    i = 43; base = photo_bg("tse", g, S0(i), S1(i), dark=0.72, blur=4, tint=(30, 22, 14))
    lay, endp = LC43.render(base, g, S0(i) + 0.3, 3.5, col=(255, 120, 150), ease=lambda x: x)
    dot_label(lay, LC43.pt("1989-12-29"), "DEC 1989 · 38,916", HONEY, dx=200, dy=-40, g=g, t0=S0(i) + 0.8)
    if g >= at_word(i, "eighty-two"): dot_label(lay, LC43.pt("2009-03-10"), "−82% · 2009", RED, dx=0, dy=-110, g=g, t0=at_word(i, "eighty-two"))
    if g >= at_word(i, "thirty-four"): dot_label(lay, LC43.pt("2024-02-22"), "FEB 2024 · BACK", GREEN, dx=-200, dy=-60, g=g, t0=at_word(i, "thirty-four"))
    base = compose(base, lay)
    ImageDraw.Draw(base).text((90, 200), "JAPAN · NIKKEI 225", font=font("xbold", 34), fill=(255, 140, 160))
    counter(base, 84, 250, g, at_word(i, "eighty-two"), 0, -81.9, dec=0, suffix="%", size=150, dur=1.0, col1=RED)
    if g >= at_word(i, "thirty-four"): pill(base, "34 YEARS", 90, 450, at_word(i, "thirty-four"), g, bg=IVORY, fg=INK, size=56)
    overlays(base, g, i, src="YAHOO FINANCE · ^N225", cred=PH["tse"][1], cap_y=760, cap_w=540)
    return base
IX98 = series("IXICd", "1998-01-01", "2000-03-31")
LC44 = LChart("ix98", IX98, yr=(5400, 1000), yticks=[2000, 3000, 4000, 5000], xmode="month")
def sc44(g):
    i = 44; base = era_bg(g); t1, t2 = cap(i, 1)[0], cap(i, 2)[0]
    if g < t1:
        head3d(base, "BUT…", W / 2, 360, S0(i) + 0.3, g, size=220, top=(255, 214, 90), bot=(255, 150, 20), side=(120, 60, 0), depth=16)
    else:
        lay, endp = LC44.render(base, g, t1, max(1.0, t2 - t1 - 0.3), col=HONEY, upto="1998-10-08")
        if g >= t2: lay, endp = LC44.render(base, g, t2, 2.2, col=HONEY, ease=eo)
        dot_label(lay, LC44.pt("1998-07-20"), "JUL 1998 · 2,014", HONEY, dx=-60, dy=-90, g=g, t0=t1 + 0.4)
        if g >= t2 - 0.6: dot_label(lay, LC44.pt("1998-10-08"), "−29.5% · OCT 8", RED, dx=140, dy=20, g=g, t0=t2 - 0.6)
        if g >= t2 + 2.1: dot_label(lay, LC44.pt("2000-03-10"), "+256% · MAR 2000", GREEN, dx=-260, dy=0, g=g, t0=t2 + 2.1)
        base = compose(base, lay)
        ImageDraw.Draw(base).text((90, 200), "NASDAQ 1998", font=font("xbold", 34), fill=HONEY)
        if g < t2: counter(base, 84, 250, g, t1 + 0.4, 0, -29.5, dec=1, suffix="%", size=120, dur=1.5, col1=RED)
        else: counter(base, 84, 250, g, t2, 0, 256, dec=0, prefix="+", suffix="%", size=120, dur=2.2, col1=GREEN)
    overlays(base, g, i, src="YAHOO FINANCE · NASDAQ COMPOSITE", cap_y=760, cap_w=540)
    return base
def sc45(g):
    i = 45; base = navy(g)
    c1 = card_img([("1998", 140, GREEN, "black"), ("RALLY FIRST", 50, IVORY, "black"), ("+256% before the crash", 34, MUTED, "semi")], w=620, accent=GREEN)
    c2 = card_img([("2000", 140, RED, "black"), ("CRASH", 50, IVORY, "black"), ("−78%, 15 years back", 34, MUTED, "semi")], w=620, accent=RED)
    card_swing(base, c1, 560, 420, g, S0(i) + 0.3, dur=0.6, from_angle=60)
    card_swing(base, c2, 1360, 420, g, S0(i) + 0.7, dur=0.6, from_angle=-60)
    if g >= at_word(i, "The money"): pill(base, "THE MONEY DECIDES", W / 2, 700, at_word(i, "The money"), g, bg=HONEY, fg=INK, size=56, ha="center")
    overlays(base, g, i, cap_y=850, cap_w=1300)
    return base

# ================= CH6 WHAT TO WATCH =================
def sc46(g):
    i = 46; base = chap_scene(g, i, 46); overlays(base, g, i, bugon=False, caps=False); return base
SIG = [("1", "THE MONEY"), ("2", "THE CASH"), ("3", "THE DEMAND")]
def lamps(base, g, lit):
    for k, (n, t) in enumerate(SIG):
        x = 160 + k * 560; on = k < lit
        c = card_img([(f"{n} · {t}", 46, (INK if on else MUTED), "black")], w=500, fill=(HONEY + (255,)) if on else (19, 25, 40, 240), accent=None if on else (60, 74, 110))
        alpha_paste(base, c, (x, 150))
def sc47(g):
    i = 47; base = navy(g); lamps(base, g, 1)
    pop_in(base, pin_card(), 160, 380, g, STARTS[i] + 0.8)
    c = card_img([("NSCALE FINANCING", 34, MUTED, "xbold"), ("Q1 2027?", 110, HONEY, "black")], accent=HONEY)
    pop_in(base, c, 960, 360, g, at_word(i, "first quarter") - 0.2)
    overlays(base, g, i, cap_y=850, cap_w=1300)
    return base
def sc48(g):
    i = 48; base = navy(g); lamps(base, g, 2)
    for k, s in enumerate(["AMZN", "MSFT", "GOOGL", "META"]):
        pq = prog(g, STARTS[i] + 0.6 + k * 0.12, 0.3)
        if pq > 0: alpha_paste(base, logo(s, 130), (160 + k * 170, 380 + lerp(30, 0, eo(pq))), min(1, pq * 3))
    pill(base, "NEXT EARNINGS · FROM LATE JANUARY", 160, 560, at_word(i, "late January"), g, bg=IVORY, fg=INK, size=40)
    c = card_img([("WATCH", 32, MUTED, "xbold"), ("CAPEX", 80, RED, "black"), ("vs CASH FLOW", 60, IVORY, "black")], accent=RED)
    pop_in(base, c, 1150, 360, g, at_word(i, "spending") - 0.2)
    overlays(base, g, i, cap_y=850, cap_w=1300)
    return base
def cal_card(day, date, name, sym):
    im = rrect(520, 330, 24, (250, 250, 246, 255)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, 519, 80], 24, fill=RED); d.rectangle([0, 50, 519, 80], fill=RED)
    d.text((30, 14), day, font=font("black", 46), fill=WHITE); d.text((30, 100), date, font=font("black", 90), fill=INK)
    d.text((30, 230), name, font=font("black", 50), fill=INK)
    alpha_paste(im, logo(sym, 110), (380, 200)); return im
def sc49(g):
    i = 49; base = navy(g); lamps(base, g, 3)
    card_swing(base, cal_card("MONDAY", "DEC 14", "ORACLE", "ORCL"), 460, 560, g, at_word(i, "Oracle") - 0.2, dur=0.6, from_angle=60)
    card_swing(base, cal_card("THURSDAY", "DEC 17", "MICRON", "MU"), 1060, 560, g, at_word(i, "Micron") - 0.2, dur=0.6, from_angle=-60)
    overlays(base, g, i, cap_y=850, cap_w=1300)
    return base
def sc50(g):
    i = 50; base = photo_bg("oraclehq", g, S0(i), S1(i), dark=0.7, blur=5, tint=(20, 8, 8), left=False)
    el = cutout("ellison", 760, fade=240); rim_paste(base, el, (1500 - el.width / 2, H - el.height), col=RED, a=0.5)
    alpha_paste(base, grad_mask(860, 1080, 0.0, 0.9), (0, 0))
    pop_in(base, card_img([("MICRON", 40, BLUE, "black"), ("memory inside AI servers", 34, IVORY, "semi")], accent=BLUE), 90, 200, g, STARTS[i] + 0.2)
    pop_in(base, card_img([("ORACLE", 40, RED, "black"), ("builds AI data centers", 34, IVORY, "semi")], accent=RED), 90, 400, g, at_word(i, "Oracle"))
    pill(base, "AN EARLY READ ON AI DEMAND", 90, 620, at_word(i, "early read"), g, bg=HONEY, fg=INK, size=40)
    overlays(base, g, i, cred=CRED["ellison"] + " · " + PH["oraclehq"][1], cap_y=850, cap_w=1000)
    return base
def sc51(g):
    i = 51; base = photo_bg("nasdaq", g, S0(i), S1(i), dark=0.72, blur=6, tint=(6, 18, 36), left=False)
    ImageDraw.Draw(base).text((W / 2 - text_size("NASDAQ 100 · DEC 21", font("black", 70))[0] / 2, 150), "NASDAQ 100 · DEC 21", font=font("black", 70), fill=IVORY)
    to, ti = at_word(i, "CoreWeave"), at_word(i, "Anthropic")
    p = eio(prog(g, to, 1.0)); lg = logo("CRWV", 240)
    alpha_paste(base, rrect(260, 260, 50, RED + (255,)), (lerp(560, 120, p) - 10, 390), 1 - 0.6 * p); alpha_paste(base, lg, (lerp(560, 120, p), 400), 1 - 0.6 * p)
    if g >= to: pill(base, "OUT", lerp(560, 120, p) + 70, 680, to + 0.3, g, bg=RED, fg=WHITE, size=50)
    if g >= ti:
        q = eio(prog(g, ti, 1.0)); alpha_paste(base, rrect(260, 260, 50, GREEN + (255,)), (lerp(1800, 1120, q) - 10, 390)); alpha_paste(base, logo("ANT", 240), (lerp(1800, 1120, q), 400))
        pill(base, "IN", lerp(1800, 1120, q) + 90, 680, ti + 0.3, g, bg=GREEN, fg=INK, size=50)
    overlays(base, g, i, src="NASDAQ · DEC 11, 2026", cred=PH["nasdaq"][1], cap_y=850, cap_w=1300)
    return base

# ================= CH7 MY TAKE + CLOSE =================
def sc52(g):
    i = 52; base = chart_frame(1e9)
    t1 = cap(i, 1)[0]
    if g >= t1:
        im = pill_img("2000?", RED, WHITE, size=70).rotate(-4, expand=True, resample=Image.BICUBIC)
        paste_with_shadow(base, scaled(im, lerp(0.6, 1, back(prog(g, at_word(i, "two thousand"), 0.3)))), (90, 660), alpha=min(1, prog(g, at_word(i, "two thousand"), 0.3) * 3))
        if g >= at_word(i, "nineteen"):
            im2 = pill_img("1998?", GREEN, INK, size=70).rotate(3, expand=True, resample=Image.BICUBIC)
            paste_with_shadow(base, scaled(im2, lerp(0.6, 1, back(prog(g, at_word(i, "nineteen"), 0.3)))), (350, 660), alpha=min(1, prog(g, at_word(i, "nineteen"), 0.3) * 3))
    overlays(base, g, i, src="YAHOO FINANCE · DAILY CLOSES TO DEC 11", src_t=S0(i) + 1.6, cap_y=850, cap_w=560)
    return base
def sc53(g):
    i = 53; base = navy(g); t2 = cap(i, 1)[0]; t3 = cap(i, 2)[0]
    for j, (txt_, col, fg, x) in enumerate([("1998", GREEN, INK, 620), ("2000", RED, WHITE, 1300)]):
        p = prog(g, S0(i) + 0.3 + j * 0.3, 0.3)
        if p <= 0: continue
        im = pill_img(txt_, col, fg, size=170, padx=60, pady=30).rotate(-3 if j else 3, expand=True, resample=Image.BICUBIC)
        im = scaled(im, lerp(0.6, 1, back(p))); paste_with_shadow(base, im, (x - im.width / 2, 250), alpha=min(1, p * 3))
    pill(base, "TELL ME IN THE COMMENTS ↓", W / 2, 560, at_word(i, "comments") - 0.3, g, bg=WHITE, fg=INK, size=48, ha="center")
    pill(base, "NOT FINANCIAL ADVICE", W / 2, 680, t2 - 0.1, g, bg=RED, fg=WHITE, size=44, ha="center")
    if g >= t3:
        p = prog(g, t3, 0.3)
        im = scaled(head3d_img("WEEKLY MARKET BRIEF", size=96, top=(255, 232, 120), bot=(255, 150, 10), side=(120, 50, 0), depth=10), lerp(1.3, 1, back(p)))
        paste_with_shadow(base, im, (W / 2 - im.width / 2, 790), alpha=min(1, p * 4))
        pill(base, "EVERY WEEKEND · 3 SIGNALS TRACKED", W / 2, 950, t3 + 0.6, g, bg=IVORY, fg=INK, size=34, ha="center")
    overlays(base, g, i, caps=False)
    return base

BODY = [sc6, sc7, sc8, sc9, sc10, sc11, sc12, sc13, sc14, sc15, sc16, sc17, sc18, sc19, sc20, sc21, sc22, sc23, sc24,
        sc25, sc26, sc27, sc28, sc29, sc30, sc31, sc32, sc33, sc34, sc35, sc36, sc37, sc38, sc39, sc40, sc41, sc42,
        sc43, sc44, sc45, sc46, sc47, sc48, sc49, sc50, sc51, sc52, sc53]
