# ---- Market Week Dec 26 2026: all scenes (exec'd inside render_mw.py, shares its namespace) ----
from lines import CHAPTERS
CHSUB = {3: "DEC 21–24, 2026", 10: "THE CHIP BILL · THE TRUCE", 21: "NVDA · KLA · ASML · SMH", 25: "2 REAL PRECEDENTS · 2023 · 2025", 30: "DEC 28 – JAN 1", 36: "4 SETUPS · EDUCATION ONLY", 43: "WHAT I'M WATCHING"}
CHPH = {3: "nyse", 10: "capitol", 21: "nvda", 25: "g20", 30: "tree", 36: "wallst", 43: "times"}
CHAPCARD = set(CHAPTERS)
def chap_of(i): return max(k for k in CHAPTERS if k <= i)
def chap_card_img(k):
    if ("chap", k) in _c: return _c[("chap", k)]
    base = photo_bg(CHPH[k], 0, 0, 1, dark=0.68, blur=5, left=False)
    base = base.convert("RGBA"); base.alpha_composite(grad_mask(300, 1080, 0.0, 0.6)); base = base.convert("RGB")
    n = sorted(CHAPTERS).index(k) + 1
    num = head3d_img(f"{n:02d}", size=230, top=(255, 214, 90), bot=(255, 150, 20), side=(120, 60, 0), depth=16)
    alpha_paste(base, num, (W / 2 - num.width / 2, 150))
    t = head3d_img(CHAPTERS[k], size=150, top=(255, 255, 255), bot=(200, 210, 230), side=(40, 50, 80), depth=14)
    if t.width > 1700: t = scaled(t, 1700 / t.width)
    paste_with_shadow(base, t, (W / 2 - t.width / 2, 470))
    p = pill_img(CHSUB[k], HONEY, INK, size=46); paste_with_shadow(base, p, (W / 2 - p.width / 2, 720))
    _c[("chap", k)] = base; return base
def chap_mix(k, g, cur):
    hold = 1.5; t = g - CUTS[k]
    if t >= hold + 0.75: return cur
    z = 1 + 0.04 * clamp(t / (hold + 0.75)); card = chap_card_img(k); cw, ch = W / z, H / z
    card = card.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
    if t < hold: return card
    return tr_sheet(card, cur, (t - hold) / 0.75)

# ---------------- generic pieces ----------------
def ledger(w, h, accent=None, fill=(19, 25, 40, 240), r=22):
    im = rrect(w, h, r, fill)
    if accent: ImageDraw.Draw(im).rounded_rectangle([0, 0, w - 1, h - 1], r, outline=accent + (255,), width=5)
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
def compose(base, lay):
    base = base.convert("RGBA"); base.alpha_composite(lay); return base.convert("RGB")
def draw_line(layer, pts, col, w=7):
    if len(pts) < 2: return
    d = ImageDraw.Draw(layer); sh = [(x + 5, y + 9) for x, y in pts]
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).line(pts, fill=col + (150,), width=w + 14, joint="curve")
    layer.alpha_composite(glow.filter(ImageFilter.GaussianBlur(10)))
    dep = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(dep).line(sh, fill=mix(col, (0, 0, 0), 0.6) + (230,), width=w + 2, joint="curve")
    layer.alpha_composite(dep); d.line(pts, fill=col + (255,), width=w, joint="curve")
def pct(v, dec=1): return ("+" if v >= 0 else "−") + f"{abs(v):.{dec}f}%"
def ser(sym, d0="0000", d1="9999"): return [(d, c) for d, c in HIST[sym] if d0 <= d <= d1]
def close(sym, d): return dict(HIST[sym])[d]
def wk(sym): return (close(sym, "2026-12-24") / close(sym, "2026-12-18") - 1) * 100
CAPY = 850

class LChart:
    def __init__(self, key, S, box=(640, 170, 1840, 760), yr=None, yticks=None, yfmt=None, xlab=None, panel=True):
        self.key, self.S, self.box, self.panel = key, S, box, panel
        vs = [v for _, v in S]; lo, hi = min(vs), max(vs)
        if yr is None: sp = hi - lo; yr = (hi + sp * 0.1, lo - sp * 0.1)
        self.yr = yr; self.yticks = yticks or []; self.yfmt = yfmt or (lambda v: f"{v:,.0f}"); self.n = len(S); self.xlab = xlab or []
    def x(self, j): x0, y0, x1, y1 = self.box; return x0 + 90 + (x1 - x0 - 110) * j / max(1, self.n - 1)
    def y(self, v): x0, y0, x1, y1 = self.box; a, b = self.yr; return y0 + (y1 - y0) * (a - v) / (a - b)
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
        if self.panel: d.rounded_rectangle([x0 - 30, y0 - 50, x1 + 30, y1 + 70], 24, fill=(14, 20, 36, 228), outline=(40, 52, 80, 255), width=2)
        f = font("semi", 24)
        for v in self.yticks:
            y = self.y(v); d.line([(x0 + 80, y), (x1, y)], fill=(255, 255, 255, 26), width=1); d.text((x0 + 4, y - 14), self.yfmt(v), font=f, fill=MUTED)
        for lab, dt in self.xlab:
            xx = self.x(self.j(dt)); d.line([(xx, y1), (xx, y1 + 10)], fill=(255, 255, 255, 50), width=2)
            d.text((xx, y1 + 20), lab, font=font("xbold", 24), fill=MUTED, anchor="ma")
        _c[k] = im; return im
    def render(self, g, t0, dur, col=HONEY, fill_from=None, w=6, ease=eio, lay=None):
        lay = lay or self.static().copy(); p = ease(prog(g, t0, dur)); k = max(2, int(self.n * p + 0.999))
        P = self.pts(min(self.n, k))
        if fill_from is not None and len(P) > 2:
            yb = self.y(fill_from); fl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(fl).polygon(P + [(P[-1][0], yb), (P[0][0], yb)], fill=col + (46,)); lay.alpha_composite(fl)
        draw_line(lay, P, col, w=w); return lay, P
def dot_label(lay, xy, text, col, dx=0, dy=-70, fg=None, size=26, g=None, t0=None, xmin=40, xmax=1880):
    if g is not None and g < t0: return
    p = 1 if g is None else prog(g, t0, 0.25)
    x, y = xy; d = ImageDraw.Draw(lay); r = 10
    d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE, outline=col, width=4)
    tg = scaled(pill_img(text, col, fg or (INK if col in (HONEY, GREEN, BLUE, IVORY) else WHITE), size=size), lerp(0.6, 1, back(p)))
    xx = min(xmax - tg.width, max(xmin, x - tg.width / 2 + dx))
    d.line([(x, y), (xx + tg.width / 2, y + dy + tg.height / 2)], fill=col + (180,), width=2)
    paste_with_shadow(lay, tg, (xx, y + dy), alpha=min(1, p * 3), blur=8, off=(0, 4), op=0.5)
def pop_in(base, card, x, y, g, t0, dur=0.35, rot=0.0):
    p = prog(g, t0, dur)
    if p <= 0: return
    im = scaled(card, lerp(0.8, 1.0, back(p))) if p < 1 else card
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    paste_with_shadow(base, im, (x + (card.width - im.width) / 2, y + (card.height - im.height) / 2 + lerp(40, 0, eo(p))), alpha=min(1, p * 3), blur=24, off=(0, 18), op=0.6)
def tile(label, val, col, sub=None, w=400, h=230, sym=None):
    k = ("tile", label, val, col, sub, w, h, sym)
    if k in _c: return _c[k]
    im = ledger(w, h, col); d = ImageDraw.Draw(im); x = 30
    if sym: alpha_paste(im, logo(sym, 70), (28, 26)); x = 116
    d.text((x, 34), label, font=font("black", 40 if len(label) < 12 else 32), fill=IVORY)
    fs = 96
    while fs > 50 and (d.textlength(val, font=font("black", fs)) > w - 56 or (sub and 98 + fs * 0.95 > h - 52)): fs -= 4
    d.text((28, 98), val, font=font("black", fs), fill=col)
    if sub: d.text((30, h - 46), sub, font=font("semi", 24), fill=MUTED)
    _c[k] = im; return im
def quote_card(kicker, quote, foot, w=900, accent=HONEY):
    k = ("q", kicker, quote, foot, w)
    if k in _c: return _c[k]
    f = font("black", 46); lines = []; cur = ""
    for wd in quote.split():
        t = (cur + " " + wd).strip()
        if text_size(t, f)[0] > w - 110 and cur: lines.append(cur); cur = wd
        else: cur = t
    lines.append(cur); h = 130 + 60 * len(lines) + 60
    im = rrect(w, h, 24, (246, 244, 237, 250)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 14, h], fill=accent); d.text((50, 34), kicker, font=font("black", 28), fill=mix(accent, (0, 0, 0), 0.35))
    for j, ln in enumerate(lines): d.text((50, 90 + 60 * j), ln, font=f, fill=(20, 24, 34))
    d.text((50, h - 56), foot, font=font("semi", 26), fill=(100, 108, 124))
    _c[k] = im; return im
def label(base, s, x, y, size=34, col=MUTED, fname="xbold", anchor="la"): ImageDraw.Draw(base).text((x, y), s, font=font(fname, size), fill=col, anchor=anchor)
def bigtxt(base, s, x, y, size, col, g, t0, ha="left", shadow=True):
    p = prog(g, t0, 0.3)
    if p <= 0: return
    im = head3d_img(s, size=size, top=mix(col, (255, 255, 255), 0.25), bot=col, side=mix(col, (0, 0, 0), 0.65), depth=max(6, size // 14))
    im2 = scaled(im, lerp(1.3, 1.0, back(p)))
    xx = x - (im2.width / 2 if ha == "center" else (im2.width if ha == "right" else 0))
    paste_with_shadow(base, im2, (xx, y + (im.height - im2.height) / 2), alpha=min(1, p * 3), blur=18, off=(0, 12), op=0.55)
    return im
def fade_bg(key, g, i, dark=0.6, blur=4, fy=0.5, tint=(8, 12, 26), z=(1.0, 1.07), left=True):
    return photo_bg(key, g, S0(i), S1(i) + 0.8, dark=dark, blur=blur, fy=fy, tint=tint, z=z, left=left)
def nfmt(v): return f"{v:,.0f}"

# ---- helpers from the v2 visual pass ----
def chip(code, bg, h=46):
    k = ("chip", code, bg, h)
    if k in _c: return _c[k]
    f = font("black", int(h * 0.48)); tw = text_size(code, f)[0]
    im = rrect(tw + 28, h, 10, bg + (255,)); d = ImageDraw.Draw(im)
    d.text(((tw + 28) / 2, h / 2), code, font=f, fill=INK if bg != _AG else (12, 16, 28), anchor="mm")
    _c[k] = im; return im
def badge(spec, h=46):
    kind, v = spec
    return logo(v, h) if kind == "logo" else chip(v, kind, h)
_IDX, _INST, _AG = BLUE, HONEY, (150, 160, 185)
LABEL_BADGE = [("S&P 500", (_IDX, "SPX")), ("VIX", (_IDX, "VIX")), ("10-YEAR TREASURY", (_IDX, "US10Y")), ("CORE PCE", (_AG, "BEA")), ("DOW", (_IDX, "DJI")), ("SMH", (_IDX, "SMH")), ("CME FEDWATCH", (_INST, "FED")), ("FED", (_INST, "FED"))]
_label0 = label
def label(base, s, x, y, size=34, col=MUTED, fname="xbold", anchor="la"):
    if anchor == "la":
        for key, spec in LABEL_BADGE:
            if s.startswith(key):
                if key == "EUROPEAN CENTRAL BANK": size = 30
                b = badge(spec, int(size * 1.35)); alpha_paste(base, b, (int(x), int(y + size * 0.62 - b.height / 2)))
                return _label0(base, s, x + b.width + 14, y, size, col, fname, anchor)
    return _label0(base, s, x, y, size, col, fname, anchor)
TILE_BADGE = {"S&P 500": "SPX", "NASDAQ 100": "NDX", "DOW": "DJI", "RUSSELL 2000": "RUT", "NASDAQ": "COMP", "BITCOIN": "BTC", "GOLD": "GC", "OIL · WTI": "CL"}
_tile0 = tile
def tile(lab, val, col, sub=None, w=400, h=230, sym=None):
    im = _tile0(lab, val, col, sub, w, h, sym)
    if lab in TILE_BADGE and not sym:
        k = ("tileb", lab, val, col, sub, w, h)
        if k not in _c:
            im = im.copy(); b = chip(TILE_BADGE[lab], _IDX, 44); alpha_paste(im, b, (w - b.width - 26, 30)); _c[k] = im
        im = _c[k]
    return im
def person_card(name, role, code, col, w=640):
    k = ("pcard", name, role, code, w)
    if k in _c: return _c[k]
    h = 150; im = rrect(w, h, 22, (14, 20, 36, 238)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 22, outline=col + (255,), width=3)
    d.ellipse([22, 20, 132, 130], fill=col + (255,)); d.text((77, 75), code, font=font("black", 34), fill=INK, anchor="mm")
    d.text((156, 30), name, font=font("black", 40), fill=IVORY)
    fr = font("xbold", 24); yy = 84
    for ln in role.split("\n"): d.text((158, yy), ln, font=fr, fill=MUTED); yy += 30
    _c[k] = im; return im
def name_plate(name, role, col=HONEY, w=600):
    k = ("plate", name, role, w)
    if k in _c: return _c[k]
    im = rrect(w, 104, 14, (10, 14, 26, 232)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 10, 103], fill=col + (255,))
    d.text((30, 14), name, font=font("black", 38), fill=IVORY); d.text((31, 62), role, font=font("xbold", 24), fill=col)
    _c[k] = im; return im
def slide_in(base, im, x, y, g, t0, t1=None, dur=0.45):
    if g < t0 or (t1 is not None and g >= t1): return
    p = ss(prog(g, t0, dur)); a = p
    if t1 is not None: a = min(a, clamp((t1 - g) / 0.25))
    paste_with_shadow(base, im, (x + (1 - p) * 40, y), alpha=a, blur=14, off=(0, 10), op=0.5)


# =====================================================================================
# ============ Market Week Dec 26: new pieces ============
CAPY = 850
D0, D1 = "2026-12-18", "2026-12-24"
def wkp(sym): return wk(sym)
def portrait(key, w, h, fx=0.5, fy=0.2, zoom=1.0):
    k = ("por", key, w, h, fx, fy, zoom)
    if k not in _c:
        im = photo(key); s_ = max(w / im.width, h / im.height) * zoom
        im2 = im.resize((int(im.width * s_) + 1, int(im.height * s_) + 1), Image.LANCZOS)
        x = int((im2.width - w) * fx); y = int((im2.height - h) * fy); c = im2.crop((x, y, x + w, y + h)).convert("RGBA")
        m = rrect(w, h, 26, (255, 255, 255, 255)); c.putalpha(m.getchannel("A"))
        d = ImageDraw.Draw(c); d.rounded_rectangle([0, 0, w - 1, h - 1], 26, outline=(255, 255, 255, 60), width=3)
        _c[k] = c
    return _c[k]
def portrait_card(key, name, role, w=440, h=540, col=HONEY, fy=0.15, zoom=1.0, fx=0.5):
    k = ("pc", key, name, role, w, h, fy, zoom, fx)
    if k in _c: return _c[k]
    im = portrait(key, w, h, fx, fy, zoom).copy()
    g = Image.new("RGBA", (w, h), (0, 0, 0, 0)); a = np.clip((np.arange(h) - h * 0.62) / (h * 0.38), 0, 1) * 235
    g.putalpha(Image.fromarray(np.repeat(a[:, None], w, 1).astype(np.uint8))); im.alpha_composite(g)
    d = ImageDraw.Draw(im); d.rectangle([24, h - 118, 32, h - 30], fill=col)
    d.text((48, h - 120), name, font=font("black", 38), fill=WHITE); d.text((49, h - 72), role, font=font("xbold", 24), fill=col)
    m = rrect(w, h, 26, (255, 255, 255, 255)); im.putalpha(ImageChops.multiply(im.getchannel("A"), m.getchannel("A")))
    _c[k] = im; return im
def logo_tile(sym, name, val, col, sub=None, w=520, h=230):
    k = ("lt", sym, name, val, col, sub, w, h)
    if k in _c: return _c[k]
    im = ledger(w, h, col); d = ImageDraw.Draw(im); alpha_paste(im, logo(sym, 84), (26, 26))
    d.text((130, 30), name, font=font("black", 40), fill=IVORY); d.text((131, 78), sym, font=font("xbold", 24), fill=MUTED)
    fs = 92 if h >= 230 else 70
    while fs > 48 and d.textlength(val, font=font("black", fs)) > w - 56: fs -= 4
    d.text((26, 120 if h >= 230 else 112), val, font=font("black", fs), fill=col)
    if sub: d.text((w - 26, h - 44), sub, font=font("xbold", 24), fill=MUTED, anchor="ra")
    _c[k] = im; return im
def hbars(base, g, rows, t0s, x0=170, y0=230, bw=1100, rh=62, scale=15.0, title=None):
    """rows: (sym, name, val%) ; bars from a zero axis; negative left (red), positive right (green)."""
    zero = x0 + 360 + (bw - 360) * (scale / (scale * 2 if any(v > 0 for _, _, v in rows) and any(v < 0 for _, _, v in rows) else scale)) if False else None
    neg = any(v < 0 for _, _, v in rows); pos = any(v > 0 for _, _, v in rows)
    axis = x0 + 380 + ((bw - 380) * 0.62 if neg and pos else ((bw - 380) if neg else 0))
    span = (bw - 380) * (0.62 if neg and pos else 1.0)
    d = ImageDraw.Draw(base)
    if title: label(base, title, x0, y0 - 70, 34, IVORY, "black")
    d.line([(axis, y0 - 14), (axis, y0 + rh * len(rows))], fill=(255, 255, 255, 90), width=2)
    for k, (sym, nm, v) in enumerate(rows):
        p = eo(prog(g, t0s[k], 0.5))
        if p <= 0: continue
        y = y0 + k * rh; col = GREEN if v >= 0 else RED
        alpha_paste(base, logo(sym, 48), (x0, y + 2), min(1, p * 3)) if os.path.exists(os.path.join(LOGOS, sym + ".png")) else alpha_paste(base, chip(sym, _IDX, 44), (x0, y + 4), min(1, p * 3))
        d.text((x0 + 64, y + 8), nm, font=font("black", 32), fill=IVORY)
        L = span * min(1, abs(v) / scale) * p
        if v >= 0: d.rounded_rectangle([axis, y + 6, axis + max(4, L), y + rh - 14], 8, fill=col)
        else: d.rounded_rectangle([axis - max(4, L), y + 6, axis, y + rh - 14], 8, fill=col)
        tx = axis + L + 14 if v >= 0 else axis - L - 14
        d.text((tx, y + 6), pct(v * p if p < 1 else v), font=font("black", 36), fill=col, anchor="la" if v >= 0 else "ra")
def news2(base, outlet, when, head, x, y, g, t0, w=900, accent=RED, kind="NEWS", t1=None):
    slide_in(base, news_card(outlet, when, head, accent=accent, kind=kind, w=w), x, y, g, t0, t1)
def day_strip(base, g, days, active, t0, y=150, w=300, gap=20):
    n = len(days); x0 = (W - (n * w + (n - 1) * gap)) / 2
    for k, (a, b, c, colk) in enumerate(days):
        p = eo(prog(g, t0 + k * 0.08, 0.4))
        if p <= 0: continue
        on = (k == active); col = HONEY if on else (colk or (30, 38, 58))
        card = rrect(w, 150, 18, col + (245,)); dd = ImageDraw.Draw(card)
        dd.text((22, 16), a, font=font("black", 54), fill=INK if on else IVORY); dd.text((w - 22, 30), b, font=font("xbold", 28), fill=INK if on else MUTED, anchor="ra")
        if c: dd.text((22, 100), c, font=font("xbold", 24), fill=INK if on else MUTED)
        paste_with_shadow(base, card, (x0 + k * (w + gap), y + lerp(-40, 0, p) - (12 if on else 0)), alpha=min(1, p * 3), blur=14, off=(0, 8), op=0.5)

# ---------- candlestick breakout chart ----------
class CChart:
    def __init__(self, sym, d0, box=(150, 200, 1520, 640), vbox_h=150, yr=None, yticks=None, d1="2026-12-24"):
        self.sym = sym; self.R = [r for r in OHLC[sym] if d0 <= r[0] <= d1]; self.n = len(self.R); self.box = box; self.vh = vbox_h
        lo = min(r[3] for r in self.R); hi = max(r[2] for r in self.R); sp = hi - lo
        self.yr = yr or (hi + sp * 0.08, lo - sp * 0.08); self.yticks = yticks or []
        self.vmax = max(r[5] for r in self.R)
    def x(self, j): x0, y0, x1, y1 = self.box; return x0 + 100 + (x1 - x0 - 120) * (j + 0.5) / self.n
    def y(self, v): x0, y0, x1, y1 = self.box; a, b = self.yr; return y0 + (y1 - y0) * (a - v) / (a - b)
    def j(self, date):
        for k, r in enumerate(self.R):
            if r[0] >= date: return k
        return self.n - 1
    def avgvol(self, j, n=50):
        allr = OHLC[self.sym]; gi = [k for k, r in enumerate(allr) if r[0] == self.R[j][0]][0]
        return sum(r[5] for r in allr[gi - n:gi]) / n
    def static(self):
        k = ("cc", self.sym, self.R[0][0], self.box)
        if k in _c: return _c[k]
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x0, y0, x1, y1 = self.box
        d.rounded_rectangle([x0 - 30, y0 - 60, x1 + 30, y1 + self.vh + 70], 24, fill=(12, 18, 32, 236), outline=(40, 52, 80, 255), width=2)
        for v in self.yticks:
            yy = self.y(v); d.line([(x0 + 90, yy), (x1, yy)], fill=(255, 255, 255, 24), width=1); d.text((x0 + 4, yy - 14), f"${v:,.0f}", font=font("semi", 24), fill=MUTED)
        last_m = None
        for j, r in enumerate(self.R):
            m = r[0][:7]
            if m != last_m:
                xx = self.x(j); d.line([(xx, y1 + self.vh + 8), (xx, y1 + self.vh + 18)], fill=(255, 255, 255, 60), width=2)
                d.text((xx + 6, y1 + self.vh + 14), datetime.date.fromisoformat(r[0]).strftime("%b").upper(), font=font("xbold", 22), fill=MUTED)
                last_m = m
        _c[k] = im; return im
    def candles(self, lay, upto, hl=None):
        d = ImageDraw.Draw(lay); x0, y0, x1, y1 = self.box; cw = max(2, (x1 - x0 - 120) / self.n * 0.62)
        for j in range(min(upto, self.n)):
            dd, o, h, l, c, v = self.R[j]; col = GREEN if c >= o else RED; xx = self.x(j)
            d.line([(xx, self.y(h)), (xx, self.y(l))], fill=col + (230,), width=2)
            yt, yb = sorted([self.y(o), self.y(c)]); d.rectangle([xx - cw / 2, yt, xx + cw / 2, max(yt + 2, yb)], fill=col + (255,))
            vh = self.vh * 0.92 * v / self.vmax; vc = (hl.get(j, col) if hl else col)
            d.rectangle([xx - cw / 2, y1 + self.vh - vh + 4, xx + cw / 2, y1 + self.vh + 4], fill=vc + ((255,) if hl and j in hl else (110,)))
    def render(self, g, t0, dur=2.0, hl=None):
        lay = self.static().copy(); k = int(self.n * eio(prog(g, t0, dur)) + 0.999); self.candles(lay, max(1, k), hl); return lay, k
    def hline(self, lay, v, col, g, t0, text=None, dash=False, j0=0, j1=None, w=4, side="right"):
        p = eo(prog(g, t0, 0.5))
        if p <= 0: return
        j1 = self.n - 1 if j1 is None else j1; xa = self.x(j0) - 10; xb = lerp(xa, self.x(j1) + 30, p); yy = self.y(v); d = ImageDraw.Draw(lay)
        if dash:
            x = xa
            while x < xb: d.line([(x, yy), (min(xb, x + 22), yy)], fill=col + (255,), width=w); x += 36
        else: d.line([(xa, yy), (xb, yy)], fill=col + (255,), width=w)
        if text and p > 0.6:
            tg = pill_img(text, col, INK if col in (HONEY, GREEN, BLUE, IVORY) else WHITE, size=26)
            xx = xb + 12 if side == "right" else xa - tg.width - 12
            alpha_paste(lay, tg, (min(W - tg.width - 20, xx), yy - tg.height / 2), min(1, (p - 0.6) * 3))
    def mark(self, lay, date, which, text, col, g, t0, dy=-80, dx=0):
        j = self.j(date); r = self.R[j]; v = {"h": r[2], "l": r[3], "c": r[4]}[which]
        dot_label(lay, (self.x(j), self.y(v)), text, col, dx=dx, dy=dy, g=g, t0=t0, xmax=1880)
    def vmark(self, lay, date, text, col, g, t0):
        if g < t0: return
        j = self.j(date); x0, y0, x1, y1 = self.box; r = self.R[j]; vh = self.vh * 0.92 * r[5] / self.vmax
        tg = pill_img(text, col, INK if col in (HONEY, GREEN) else WHITE, size=26); p = prog(g, t0, 0.25)
        alpha_paste(lay, tg, (min(x1 + 20 - tg.width, self.x(j) - tg.width / 2), y1 + self.vh - vh - tg.height - 8), min(1, p * 3))

# ================= COLD OPEN =================
def sc0(g):
    i = 0; base = fade_bg("capitol", g, i, dark=0.6, blur=2, fy=0.45)
    slam(base, stamp_img("331–0", "HOUSE VOTE · MON DEC 21", HONEY, size=210), 560, 400, g, STARTS[i] + 0.15, rot=-3)
    t1 = cap(i, 1)[0]
    if g >= t1 - 0.1:
        pop_in(base, logo_tile("CDNS", "CADENCE", "−13.9%", RED, "TUE DEC 22 · ONE DAY", w=600, h=250), 1200, 230, g, at_word(i, "Cadence") - 0.1)
        pop_in(base, logo_tile("NVDA", "NVIDIA", pct((close("NVDA", "2026-12-22") / close("NVDA", "2026-12-21") - 1) * 100), RED, "TUE DEC 22", w=600, h=250), 1200, 510, g, at_word(i, "Cadence") + 0.4)
    overlays(base, g, i, src="CNBC · TECH TIMES · YAHOO FINANCE", cred=PH["capitol"][1], cap_y=CAPY)
    return base
def sc1(g):
    i = 1; base = fade_bg("nyse", g, i, dark=0.66, blur=3, fy=0.35); t1 = cap(i, 1)[0]
    if g < t1 - 0.15:
        pop_in(base, tile("DOW", "50,539", GREEN, "BACK ABOVE 50,000 · DEC 23", w=640, h=270), 150, 220, g, STARTS[i] + 0.1)
        pop_in(base, tile("S&P 500", "7,431", GREEN, "BEST CLOSE SINCE NOV 13", w=640, h=270), 150, 520, g, at_word(i, "The S and P"))
    else:
        slide_in(base, portrait_card("trump", "DONALD TRUMP", "PRESIDENT · TO NBC, DEC 24", w=430, h=560, fy=0.1), 130, 190, g, t1 - 0.1)
        pill(base, "\u201cI'M GOING TO SIGN IT\u201d", 600, 240, at_word(i, "he'll sign") - 0.1, g, bg=HONEY, fg=INK, size=40)
        slide_in(base, portrait_card("xi", "XI JINPING", "PRESIDENT OF CHINA", w=430, h=560, fy=0.1, col=RED), 1360, 190, g, at_word(i, "China") - 0.1)
        pill(base, "RARE EARTHS?", 1330, 640, at_word(i, "rare earths") - 0.1, g, bg=RED, fg=WHITE, size=44, ha="right")
    overlays(base, g, i, src="YAHOO FINANCE · NBC NEWS VIA UPI · REUTERS", cred=(PH["nyse"][1] if g < t1 else PH["trump"][1] + "  ·  " + PH["xi"][1]), cap_y=CAPY)
    return base
def sc2(g):
    i = 2; base = navy(g); t2 = cap(i, 1)[0]
    if g < t2 + 0.2:
        card = ledger(1100, 320, RED); im = head3d_img("CHIP WAR 2.0?", size=150, top=(255, 140, 130), bot=RED, side=(110, 20, 10), depth=14)
        alpha_paste(card, im, ((1100 - im.width) / 2, (320 - im.height) / 2)); card_swing(base, card, W / 2, 420, g, STARTS[i] + 0.1, dur=0.6, from_angle=-70, tilt=0)
    else:
        rows = [("1", "THE SCOREBOARD", "A short week, a split market"), ("2", "TRUMP VS CHINA", "331–0, the truce, the signature"), ("3", "THE WEEK AHEAD", "Fed minutes · Dec 30 · 2 PM ET"), ("4", "BREAKOUT WATCH", "CSCO · ANET · V · VZ")]
        for k, (n, a, b) in enumerate(rows):
            card = rrect(1240, 130, 22, (19, 25, 40, 240)); d = ImageDraw.Draw(card)
            d.rounded_rectangle([24, 22, 110, 108], 16, fill=HONEY); d.text((67, 65), n, font=font("black", 60), fill=INK, anchor="mm")
            d.text((140, 18), a, font=font("black", 52), fill=IVORY); d.text((142, 80), b, font=font("semi", 30), fill=MUTED)
            card_swing(base, card, 960, 170 + k * 152 + 65, g, t2 + 0.25 + k * 0.32, dur=0.5, from_angle=-70, tilt=0)
    overlays(base, g, i, cap_y=CAPY)
    return base

# ================= CH1 THE SCOREBOARD =================
def sc3(g):
    i = 3; base = fade_bg("nyse", g, i, dark=0.72, blur=6, fy=0.4, left=False)
    pop_in(base, tile("S&P 500", pct(wk("SPX")), GREEN, "7,301 → 7,431", w=520, h=270), 130, 250, g, at_word(i, "The S and P"))
    pop_in(base, tile("DOW", pct(wk("DJI")), GREEN, "49,575 → 50,539", w=520, h=270), 700, 250, g, at_word(i, "The Dow"))
    pop_in(base, tile("NASDAQ", pct(wk("COMP")), GREEN, "COMPOSITE · 25,187", w=520, h=270), 1270, 250, g, at_word(i, "The Nasdaq"))
    pill(base, "3½ SESSIONS · THU HALF DAY", 130, 580, STARTS[i] + 0.4, g, bg=HONEY, fg=INK, size=36)
    overlays(base, g, i, src="YAHOO FINANCE · FRI DEC 18 → THU DEC 24 CLOSE", cred=PH["nyse"][1], cap_y=CAPY)
    return base
SPX6 = ser("SPX", "2026-06-01", D1)
def sc4(g):
    i = 4; base = navy(g); t1 = cap(i, 1)[0]
    card = ledger(560, 470, BLUE); pop_in(base, card, 100, 180, g, STARTS[i])
    if g >= STARTS[i] + 0.2:
        label(base, "VIX · FEAR GAUGE", 140, 215, 36, BLUE, "black")
        counter(base, 140, 290, g, at_word(i, "The V I X") , 17.39, 14.82, dec=2, size=170, dur=1.4, col0=IVORY, col1=GREEN)
        pill(base, "LOWEST CLOSE SINCE SEP 22", 140, 520, at_word(i, "lowest close"), g, bg=GREEN, fg=INK, size=32)
    if g >= t1 - 0.2:
        S = SPX6; ma = []
        allc = [c for d, c in HIST["SPX"]]; alld = [d for d, c in HIST["SPX"]]
        ch = LChart("spx6", S, box=(760, 200, 1820, 660), yr=(7900, 6400), yticks=[6600, 7000, 7400, 7800], xlab=[("JUN", "2026-06-01"), ("AUG", "2026-08-03"), ("OCT", "2026-10-01"), ("DEC", "2026-12-01")])
        lay, P = ch.render(g, t1 - 0.2, 1.6, col=BLUE, fill_from=6400)
        d = ImageDraw.Draw(lay); yy = ch.y(7818.93); x0 = ch.x(0)
        x = x0
        while x < ch.x(ch.n - 1): d.line([(x, yy), (x + 18, yy)], fill=HONEY + (255,), width=3); x += 30
        if g >= t1 + 0.8: alpha_paste(lay, pill_img("RECORD 7,819 · OCT 6", HONEY, INK, size=24), (x0 + 10, yy - 46))
        # 200-day average
        H200 = json.load(open(os.path.join(HERE, "hist5y.json")))["^GSPC"]; hc = [c for d_, c in H200]; hd = [d_ for d_, c in H200]
        mpts = []
        for j, (dd, _) in enumerate(S):
            gi = hd.index(dd) if dd in hd else None
            if gi and gi >= 200: mpts.append((ch.x(j), ch.y(sum(hc[gi - 199:gi + 1]) / 200)))
        kk = int(len(mpts) * eio(prog(g, t1 + 0.4, 1.2)))
        if kk > 1: d.line(mpts[:kk], fill=(200, 200, 220, 200), width=3)
        if kk == len(mpts): alpha_paste(lay, pill_img("200-DAY AVG", (60, 70, 100), WHITE, size=22), (mpts[-1][0] - 170, mpts[-1][1] + 14))
        dot_label(lay, ch.pt(D1), "7,431", GREEN, dx=-60, dy=-80, g=g, t0=t1 + 1.2, xmax=1850)
        base = compose(base, lay)
    overlays(base, g, i, src="YAHOO FINANCE · CBOE", cap_y=CAPY)
    return base
CHIPROWS = [("SOX", "SEMICONDUCTOR INDEX", wk("SOX")), ("CDNS", "CADENCE", wk("CDNS")), ("SNPS", "SYNOPSYS", wk("SNPS")), ("AMAT", "APPLIED MATERIALS", wk("AMAT")),
            ("KLAC", "KLA", wk("KLAC")), ("LRCX", "LAM RESEARCH", wk("LRCX")), ("ASML", "ASML", wk("ASML")), ("NVDA", "NVIDIA", wk("NVDA"))]
def sc5(g):
    i = 5; base = navy(g)
    if g < cap(i, 1)[0] - 0.1:
        bigtxt(base, "NOT A CHIP RALLY", W / 2, 330, 140, RED, g, STARTS[i] + 0.1, ha="center")
        pill(base, "IT WAS THE OPPOSITE", W / 2, 560, at_word(i, "It was the opposite"), g, bg=IVORY, fg=INK, size=44, ha="center")
    else:
        t1, t2, t3 = cap(i, 1)[0], cap(i, 2)[0], cap(i, 3)[0]
        ts = [t1, t2 + 0.3, at_word(i, "Synopsys"), t3 + 0.2, at_word(i, "KLA"), at_word(i, "and Lam"), t3 + 1.2, t3 + 1.4]
        hbars(base, g, CHIPROWS, ts, x0=230, y0=230, bw=1460, rh=70, scale=15, title="WEEKLY CHANGE · DEC 18 → DEC 24")
    overlays(base, g, i, src="YAHOO FINANCE · WEEKLY CHANGE", cap_y=CAPY)
    return base
BIGROWS = [("AMZN", "AMAZON", wk("AMZN")), ("GOOGL", "ALPHABET", wk("GOOGL")), ("META", "META", wk("META")), ("MSFT", "MICROSOFT", wk("MSFT")), ("AAPL", "APPLE", wk("AAPL"))]
SECT = [("XLC", "COMM. SERVICES", wk("XLC")), ("XLE", "ENERGY", wk("XLE")), ("XLI", "INDUSTRIALS", wk("XLI")), ("XLF", "FINANCIALS", wk("XLF")), ("XLP", "STAPLES", wk("XLP")), ("XLK", "TECH", wk("XLK"))]
def sc6(g):
    i = 6; base = navy(g); t1 = cap(i, 1)[0]
    if g < t1 - 0.1:
        ts = [at_word(i, "Amazon"), at_word(i, "Alphabet"), at_word(i, "Meta"), at_word(i, "Microsoft"), at_word(i, "Microsoft") + 0.4]
        hbars(base, g, BIGROWS, ts, x0=330, y0=250, bw=1260, rh=84, scale=5, title="THE GIANTS · WEEKLY CHANGE")
    else:
        hbars(base, g, SECT, [t1 + k * 0.18 for k in range(len(SECT))], x0=330, y0=250, bw=1260, rh=76, scale=5, title="SECTOR ETFS · WEEKLY CHANGE")
    overlays(base, g, i, src="YAHOO FINANCE · WEEKLY CHANGE", cap_y=CAPY)
    return base
def sc7(g):
    i = 7; base = fade_bg("rig", g, i, dark=0.72, blur=5, left=False)
    pop_in(base, tile("BITCOIN", pct(wk("BTC")), GREEN, f"${close('BTC', D1):,.0f} · DEC 24", w=520, h=270), 130, 250, g, at_word(i, "Bitcoin"))
    pop_in(base, tile("GOLD", pct(wk("GOLD")), RED, f"${close('GOLD', D1):,.0f} / OZ", w=520, h=270), 700, 250, g, at_word(i, "Gold"))
    pop_in(base, tile("OIL · WTI", pct(wk("WTI")), HONEY, f"${close('WTI', D1):.2f}", w=520, h=270), 1270, 250, g, at_word(i, "Oil"))
    overlays(base, g, i, src="YAHOO FINANCE · FUTURES AND SPOT", cred=PH["rig"][1], cap_y=CAPY)
    return base
TNX = ser("TNX", "2026-06-01", D1)
def sc8(g):
    i = 8; base = navy(g)
    ch = LChart("tnx", TNX, box=(240, 230, 1680, 680), yr=(5.4, 4.0), yticks=[4.2, 4.6, 5.0, 5.4], yfmt=lambda v: f"{v:.1f}%", xlab=[("JUN", "2026-06-01"), ("AUG", "2026-08-03"), ("OCT", "2026-10-01"), ("DEC", "2026-12-01")])
    lay, P = ch.render(g, STARTS[i] + 0.1, 2.0, col=RED, fill_from=4.0)
    label(lay, "10-YEAR TREASURY YIELD", 240, 180, 32, IVORY, "black")
    d = ImageDraw.Draw(lay); yy = ch.y(5.0); x = ch.x(0)
    while x < ch.x(ch.n - 1): d.line([(x, yy), (x + 18, yy)], fill=HONEY + (220,), width=3); x += 30
    dot_label(lay, ch.pt(D1), "5.03%", RED, dx=-40, dy=-84, g=g, t0=at_word(i, "five point"), xmax=1850)
    base = compose(base, lay)
    overlays(base, g, i, src="YAHOO FINANCE · ^TNX DAILY CLOSE", cap_y=CAPY)
    return base
def sc9(g):
    i = 9; base = navy(g); t1, t2 = cap(i, 1)[0], cap(i, 2)[0]
    label(base, "CORE PCE · NOVEMBER · RELEASED DEC 23", 130, 172, 34, IVORY, "black")
    pop_in(base, tile("MONTH", "+0.2%", HONEY, "AS EXPECTED", w=480, h=260), 130, 230, g, STARTS[i] + 0.3)
    pop_in(base, tile("YEAR", "3.4%", RED, "HIGHEST SINCE NOV 2023", w=480, h=260), 650, 230, g, t1)
    if g >= t2 - 0.1:
        card = ledger(620, 470, RED); pop_in(base, card, 1200, 200, g, t2 - 0.1)
        if g >= t2 + 0.1:
            label(base, "CME FEDWATCH · JAN 27", 1240, 235, 32, IVORY, "black")
            counter(base, 1240, 300, g, t2 + 0.2, 0, 85, dec=0, size=200, suffix="%", dur=1.2, col0=IVORY, col1=RED)
            pill(base, "ODDS OF A RATE HIKE", 1240, 560, t2 + 0.8, g, bg=RED, fg=WHITE, size=36)
        alpha_paste(base, cutout("warsh", 470, fade=170), (690, 600 - 470 + 230)) if False else None
    overlays(base, g, i, src="BEA · CME FEDWATCH VIA YAHOO FINANCE / FXSTREET", cap_y=CAPY)
    return base

# ================= CH2 TRUMP VS CHINA =================
TL_DAYS = [("SUN", "DEC 20", "SENATE ✓", None), ("MON", "DEC 21", "HOUSE 331–0", None), ("TUE", "DEC 22", "CHINA · CHIPS ↓", (90, 40, 40)), ("WED", "DEC 23", "TRUCE · PCE", None), ("THU", "DEC 24", "\u201cI'LL SIGN\u201d", None)]
def sc10(g):
    i = 10; base = fade_bg("capitol", g, i, dark=0.7, blur=4, fy=0.45, left=False)
    day_strip(base, g, TL_DAYS, -1, S0(i) + 1.9, y=300, w=320)
    overlays(base, g, i, cred=PH["capitol"][1], cap_y=CAPY)
    return base
BILLS = ["MATCH ACT", "CHIP SECURITY ACT", "AI OVERWATCH ACT", "BLADE ACT", "ECRA PENALTY INCREASE ACT"]
def sc11(g):
    i = 11; base = fade_bg("capitol", g, i, dark=0.74, blur=6, fy=0.45, z=(1.05, 1.0)); t1 = cap(i, 1)[0]
    doc = rrect(820, 560, 20, (246, 244, 237, 250)); d = ImageDraw.Draw(doc)
    d.rectangle([0, 0, 819, 18], fill=(30, 60, 120)); d.text((40, 50), "S.6088 · 119TH CONGRESS", font=font("xbold", 26), fill=(90, 96, 110))
    d.text((40, 96), "Export Controls", font=font("black", 58), fill=(20, 24, 34)); d.text((40, 162), "Modernization Act of 2026", font=font("black", 50), fill=(20, 24, 34))
    for k, b in enumerate(BILLS):
        d.rounded_rectangle([40, 250 + k * 58, 60 + d.textlength(b, font=font("black", 28)) + 20, 296 + k * 58], 8, fill=(30, 60, 120)); d.text((60, 258 + k * 58), b, font=font("black", 28), fill=WHITE)
    card_swing(base, doc, 560, 470, g, STARTS[i] + 0.1, dur=0.6, from_angle=-60, tilt=-2)
    rows = [("TOP AI CHIPS TO CHINA: LICENSES DENIED", "blocks"), ("SMUGGLING CRACKDOWN", "smuggling"), ("HIGHER PENALTIES", "penalties"), ("ALLIES MATCH LIMITS ON CHIP TOOLS", "allies")]
    for k, (txt, wd) in enumerate(rows):
        t0 = at_word(i, wd) - 0.1
        if g < t0: continue
        c = rrect(760, 92, 16, (14, 20, 36, 236)); dc = ImageDraw.Draw(c); dc.rectangle([0, 0, 10, 91], fill=HONEY); dc.text((34, 26), txt, font=font("black", 32 if len(txt) < 30 else 28), fill=IVORY)
        slide_in(base, c, 1050, 230 + k * 112, g, t0)
    overlays(base, g, i, src="CONGRESS.GOV · CNBC · CHINA COMMERCE MINISTRY (LIST OF BILLS)", cred=PH["capitol"][1], cap_y=CAPY)
    return base
def sc12(g):
    i = 12; base = fade_bg("capitol", g, i, dark=0.66, blur=3, fy=0.45)
    a = ledger(700, 300, BLUE); d = ImageDraw.Draw(a); d.text((36, 30), "SENATE · SUN DEC 20", font=font("black", 40), fill=IVORY)
    d.text((36, 110), "PASSED", font=font("black", 96), fill=GREEN); d.text((38, 226), "UNANIMOUS CONSENT · NO OBJECTION", font=font("xbold", 26), fill=MUTED)
    pop_in(base, a, 140, 220, g, STARTS[i] + 0.2)
    if g >= at_word(i, "On Monday") - 0.1:
        b = ledger(860, 300, HONEY); pop_in(base, b, 900, 220, g, at_word(i, "On Monday") - 0.1)
        if g >= at_word(i, "On Monday") + 0.1:
            label(base, "HOUSE · MON DEC 21", 940, 252, 40, IVORY, "black")
            counter(base, 940, 320, g, at_word(i, "three hundred"), 0, 331, dec=0, size=130, dur=1.1, col0=IVORY, col1=GREEN)
            label(base, "YEA", 1220, 360, 44, GREEN, "black")
            counter(base, 1400, 320, g, at_word(i, "three hundred") + 0.6, 0, 0, dec=0, size=130, dur=0.3, col0=IVORY, col1=RED)
            label(base, "NAY", 1500, 360, 44, RED, "black")
    overlays(base, g, i, src="CNBC · TECH TIMES · CHIP DISPATCH", cred=PH["capitol"][1], cap_y=CAPY)
    return base
def sc13(g):
    i = 13; base = navy(g)
    slide_in(base, portrait_card("xi", "XI JINPING", "PRESIDENT OF CHINA", w=440, h=580, fy=0.1, col=RED), 120, 170, g, STARTS[i] + 0.1)
    news2(base, "CHINA · MINISTRY OF COMMERCE", "Tue Dec 22, 2026", "China will take countermeasures if the U.S. continues on this course", 640, 190, g, STARTS[i] + 0.4, w=1160, accent=RED, kind="STATEMENT")
    q = quote_card("THE MINISTRY'S WORDS", "\u201cOverstretching the concept of national security\u201d", "MOFCOM SPOKESPERSON · DEC 22", w=1160, accent=RED)
    pop_in(base, q, 640, 470, g, at_word(i, "overstretching") - 0.2)
    overlays(base, g, i, src="CHINA DAILY · WASHINGTON TIMES · STOCKANALYSIS (DEC 22)", cred=PH["xi"][1], cap_y=CAPY)
    return base
def sc14(g):
    i = 14; base = navy(g); t1 = cap(i, 1)[0]
    slide_in(base, portrait_card("trump", "DONALD TRUMP", "PRESIDENT", w=440, h=580, fy=0.1), 120, 170, g, STARTS[i] + 0.1)
    if g < t1 - 0.1:
        pop_in(base, quote_card("ASKED IF HE'D SIGN · TUE DEC 22", "\u201cWe'll see, I'm looking at it now.\u201d", "VIA ABC NEWS", w=1160, accent=HONEY), 640, 260, g, at_word(i, "we'll see") - 0.3)
    else:
        pop_in(base, quote_card("TO THE WALL STREET JOURNAL", "\u201cCould drive these stocks down very substantially\u201d", "VIA ABC NEWS · DEC 22", w=1160, accent=HONEY), 640, 180, g, t1 - 0.05)
        pop_in(base, quote_card("IN A TEXT MESSAGE", "\u201cLikely cause a large-scale trade war, and worse\u201d", "VIA NBC NEWS / CNBC", w=1160, accent=RED), 640, 500, g, at_word(i, "in a text") - 0.1)
    overlays(base, g, i, src="ABC NEWS · NBC NEWS · CNBC", cred=PH["trump"][1], cap_y=CAPY)
    return base
TUE = [("NVDA", "NVIDIA"), ("CDNS", "CADENCE"), ("LRCX", "LAM RESEARCH"), ("AMAT", "APPLIED MAT."), ("KLAC", "KLA")]
def tue(sym): return (close(sym, "2026-12-22") / close(sym, "2026-12-21") - 1) * 100
def sc15(g):
    i = 15; base = fade_bg("nasdaq", g, i, dark=0.74, blur=6, left=False); t1 = cap(i, 1)[0]
    label(base, "TUESDAY DEC 22 · ONE-DAY CHANGE", 130, 172, 36, IVORY, "black")
    pop_in(base, logo_tile("NVDA", "NVIDIA", pct(tue("NVDA")), RED, "141.44 → 134.93", w=800, h=250), 130, 230, g, at_word(i, "Nvidia"))
    pop_in(base, logo_tile("CDNS", "CADENCE", pct(tue("CDNS")), RED, "WORST DAY SINCE 2008", w=800, h=250), 990, 230, g, at_word(i, "Cadence"))
    for k, sym in enumerate(["LRCX", "AMAT", "KLAC"]):
        nm = dict(TUE)[sym]
        pop_in(base, logo_tile(sym, nm, pct(tue(sym)), RED, None, w=520, h=210), 130 + k * 560, 520, g, t1 + k * 0.3)
    overlays(base, g, i, src="YAHOO FINANCE · DAILY CLOSES", cred=PH["nasdaq"][1], cap_y=CAPY)
    return base
REE = ["Sc", "Y", "La", "Ce", "Pr", "Nd", "Pm", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"]
REE_LIC = {"Sm", "Gd", "Tb", "Dy", "Lu", "Sc", "Y"}
def sc16(g):
    i = 16; base = navy(g); t1 = cap(i, 1)[0]
    if g < t1 - 0.1:
        news2(base, "REUTERS · EXCLUSIVE", "Wed Dec 23, 2026", "China weighs broader rare earth export curbs in showdown over U.S. chip bill, sources say", 330, 240, g, STARTS[i] + 0.1, w=1260, accent=RED, kind="EXCLUSIVE")
        pill(base, "POSSIBLE OUTRIGHT BAN · NOT CONFIRMED BY BEIJING", W / 2, 640, at_word(i, "outright"), g, bg=RED, fg=WHITE, size=36, ha="center")
    else:
        label(base, "THE 17 RARE EARTH ELEMENTS", 160, 172, 38, IVORY, "black")
        for k, el in enumerate(REE):
            on = el in REE_LIC; t0 = t1 + 0.05 * k; p = eo(prog(g, t0, 0.3))
            if p <= 0: continue
            c = rrect(176, 176, 18, (RED if (on and g >= at_word(i, "seven of")) else (30, 40, 62)) + (245,)); dc = ImageDraw.Draw(c)
            dc.text((88, 80), el, font=font("black", 72), fill=WHITE, anchor="mm"); dc.text((88, 150), str([21, 39, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71][k]), font=font("xbold", 22), fill=(220, 225, 235), anchor="mm")
            paste_with_shadow(base, c, (160 + (k % 9) * 182, 230 + (k // 9) * 196 + lerp(30, 0, p)), alpha=min(1, p * 3), blur=10, off=(0, 6), op=0.4)
        pill(base, "RED = CHINA EXPORT LICENSE REQUIRED", 1060, 470 + 196, at_word(i, "seven of"), g, bg=RED, fg=WHITE, size=32)
    overlays(base, g, i, src="REUTERS VIA BNN BLOOMBERG / JAPAN TIMES · CHINA MOFCOM (APR 2025 LIST)", cap_y=CAPY)
    return base
def sc17(g):
    i = 17; base = navy(g)
    for k, (sym, nm, col, t0) in enumerate([("MP", "MP MATERIALS", GREEN, at_word(i, "Materials")), ("USAR", "USA RARE EARTH", GREEN, at_word(i, "Rare Earth"))]):
        S = ser(sym, "2026-11-30", D1); vs = [v for _, v in S]; lo, hi = min(vs), max(vs)
        ch = LChart("ree" + sym, S, box=(130 + k * 880, 260, 130 + k * 880 + 760, 640), yr=(hi * 1.06, lo * 0.94), yticks=[], xlab=[("DEC 1", "2026-12-01"), ("DEC 18", D0), ("DEC 24", D1)])
        if g >= t0 - 0.2:
            lay, P = ch.render(g, t0 - 0.2, 1.3, col=col, fill_from=lo * 0.94)
            alpha_paste(lay, logo(sym, 70), (130 + k * 880 + 20, 210)); ImageDraw.Draw(lay).text((130 + k * 880 + 110, 226), nm, font=font("black", 36), fill=IVORY)
            dot_label(lay, ch.pt(D1), f"WEEK {pct(wk(sym))}", GREEN, dx=-90, dy=-84, g=g, t0=t0 + 1.0, xmax=130 + k * 880 + 800)
            base = compose(base, lay)
    overlays(base, g, i, src="YAHOO FINANCE · REUTERS VIA U.S. NEWS (DEC 23)", cap_y=CAPY)
    return base
def sc18(g):
    i = 18; base = fade_bg("g20", g, i, dark=0.7, blur=3, fy=0.4); t1 = cap(i, 1)[0]
    slide_in(base, person_card("SCOTT BESSENT", "TREASURY SECRETARY", "SB", HONEY, w=640), 130, 220, g, at_word(i, "Scott Bessent") - 0.1)
    slide_in(base, person_card("JAMIESON GREER", "U.S. TRADE REPRESENTATIVE", "JG", HONEY, w=640), 130, 400, g, at_word(i, "Jamieson") - 0.1)
    slam(base, stamp_img("+6 MONTHS", "U.S.–CHINA TRADE TRUCE · DEC 23", GREEN, size=120), 1340, 330, g, at_word(i, "extended") , rot=-3)
    if g >= t1 - 0.1:
        c = ledger(900, 200, HONEY); d = ImageDraw.Draw(c)
        d.text((40, 30), "EXPIRES", font=font("black", 34), fill=MUTED)
        old = "JAN 10, 2027"; new = "JUL 10, 2027"
        d.text((40, 90), old, font=font("black", 50), fill=(120, 130, 150)); wo = d.textlength(old, font=font("black", 50))
        if g >= at_word(i, "Now it runs"): d.line([(40, 120), (40 + wo, 120)], fill=RED, width=7); d.text((70 + wo, 86), "→ " + new, font=font("black", 58), fill=GREEN)
        pop_in(base, c, 900, 560, g, t1 - 0.1)
    overlays(base, g, i, src="AL JAZEERA · YAHOO FINANCE · CNBC (DEC 23)", cred=PH["g20"][1], cap_y=CAPY)
    return base
DJW = ser("DJI", "2026-11-30", D1)
def sc19(g):
    i = 19; base = navy(g); t1 = cap(i, 1)[0]
    c = ledger(760, 470, HONEY); d = ImageDraw.Draw(c); d.text((40, 34), "THE BUSAN TRUCE", font=font("black", 46), fill=IVORY)
    for k, (txt, col) in enumerate([("CAPS TARIFFS", GREEN), ("CRITICAL MINERALS KEEP FLOWING", GREEN), ("SECOND EXTENSION THIS YEAR", HONEY)]):
        d.rounded_rectangle([40, 130 + k * 96, 54, 196 + k * 96], 4, fill=col); d.text((76, 140 + k * 96), txt, font=font("black", 36), fill=IVORY)
    d.text((40, 420), "BEIJING: IT \u201cMEETS THE EXPECTATIONS\u201d", font=font("xbold", 26), fill=MUTED)
    pop_in(base, c, 110, 190, g, STARTS[i] + 0.1)
    if g >= t1 - 0.2:
        ch = LChart("djw", DJW, box=(960, 230, 1800, 640), yr=(51400, 47600), yticks=[48000, 49000, 50000, 51000], xlab=[("DEC 1", "2026-12-01"), ("DEC 23", "2026-12-23")])
        lay, P = ch.render(g, t1 - 0.2, 1.4, col=GREEN, fill_from=47600)
        dd = ImageDraw.Draw(lay); yy = ch.y(50000); x = ch.x(0)
        while x < ch.x(ch.n - 1): dd.line([(x, yy), (x + 18, yy)], fill=HONEY + (220,), width=3); x += 30
        dot_label(lay, ch.pt("2026-12-23"), "DEC 23 · 50,106", GREEN, dx=-120, dy=-90, g=g, t0=t1 + 1.0, xmax=1850)
        label(lay, "DOW · DAILY CLOSE", 960, 168, 32, IVORY, "black")
        base = compose(base, lay)
    overlays(base, g, i, src="YAHOO FINANCE · CNBC · AL JAZEERA", cap_y=CAPY)
    return base
def sc20(g):
    i = 20; base = fade_bg("g20p", g, i, dark=0.72, blur=4, fy=0.3); t1 = cap(i, 1)[0]
    slide_in(base, portrait_card("trump", "DONALD TRUMP", "TO NBC NEWS · THU DEC 24", w=460, h=600, fy=0.1), 1320, 160, g, STARTS[i] + 0.1)
    q = quote_card("CHRISTMAS EVE · BY PHONE FROM FLORIDA", "\u201cI'm going to sign it. I won't veto it. We can live with it.\u201d", "NBC NEWS VIA UPI · DEC 24", w=1080, accent=HONEY)
    pop_in(base, q, 130, 200, g, at_word(i, "I'm going") - 0.2)
    if g >= t1 - 0.1:
        slam(base, stamp_img("NOT SIGNED YET", "AS OF FRI DEC 25", RED, size=96), 560, 620, g, t1, rot=-3)
        pill(base, "\u201cA LOT OF THE DETAILS ARE UP TO THE PRESIDENT\u201d", 130, 780, at_word(i, "details"), g, bg=IVORY, fg=INK, size=30)
    overlays(base, g, i, src="NBC NEWS VIA UPI · ABC NEWS · THE HILL", cred=PH["trump"][1] + "  ·  " + PH["g20p"][1], cap_y=900 if g >= t1 else CAPY)
    return base

# ================= CH3 WHAT A SIGNATURE MEANS =================
def sc21(g):
    i = 21; base = navy(g)
    for k, (sym, nm) in enumerate([("NVDA", "NVIDIA"), ("KLAC", "KLA"), ("ASML", "ASML"), ("SMH", "CHIP ETF")]):
        c = ledger(380, 380, (60, 72, 100)); d = ImageDraw.Draw(c)
        alpha_paste(c, logo(sym, 180) if os.path.exists(os.path.join(LOGOS, sym + ".png")) else chip(sym, _IDX, 120), (100, 60) if sym != "SMH" else (110, 90))
        d.text((190, 300), nm, font=font("black", 40), fill=IVORY, anchor="mm")
        card_swing(base, c, 330 + k * 420, 450, g, STARTS[i] + 2.2 + k * 0.25, dur=0.5, from_angle=70, tilt=0)
    overlays(base, g, i, cap_y=CAPY)
    return base
NVW = ser("NVDA", "2026-12-01", D1)
def sc22(g):
    i = 22; base = navy(g); t1 = cap(i, 1)[0]
    c = ledger(700, 470, GREEN); d = ImageDraw.Draw(c); alpha_paste(c, logo("NVDA", 90), (36, 34))
    d.text((150, 44), "NVIDIA OUTLOOK", font=font("black", 40), fill=IVORY); d.text((150, 94), "Q4 FISCAL 2027 · NOV 2026", font=font("xbold", 24), fill=MUTED)
    d.text((36, 150), "$0", font=font("black", 170), fill=HONEY); d.text((330, 205), "CHINA DATA CENTER", font=font("black", 32), fill=IVORY); d.text((330, 250), "COMPUTE REVENUE", font=font("black", 32), fill=IVORY)
    d.text((36, 380), "\u201cno China data center compute revenue", font=font("semi", 26), fill=MUTED); d.text((36, 414), "in our forward outlook\u201d · CFO COLETTE KRESS", font=font("semi", 26), fill=MUTED)
    pop_in(base, c, 110, 190, g, STARTS[i] + 0.2)
    if g >= t1 - 0.2:
        ch = LChart("nvw", NVW, box=(940, 230, 1800, 640), yr=(162, 112), yticks=[120, 135, 150], yfmt=lambda v: f"${v:.0f}", xlab=[("DEC 1", "2026-12-01"), ("DEC 22", "2026-12-22")])
        lay, P = ch.render(g, t1 - 0.2, 1.4, col=GREEN, fill_from=112)
        dot_label(lay, ch.pt("2026-12-22"), "TUE −4.6%", RED, dy=50, g=g, t0=t1 + 0.6, xmax=1850)
        dot_label(lay, ch.pt("2026-12-23"), "WED +4.4%", GREEN, dx=-60, dy=-90, g=g, t0=at_word(i, "won back"), xmax=1850)
        label(lay, "NVIDIA · DAILY CLOSE", 940, 168, 32, IVORY, "black")
        base = compose(base, lay)
        pill(base, f"WEEK {pct(wk('NVDA'))}", 1800, 700, at_word(i, "ended the week"), g, bg=GREEN, fg=INK, size=36, ha="right")
    overlays(base, g, i, src="NVIDIA Q3 FY27 EARNINGS CALL · YAHOO FINANCE", cap_y=CAPY)
    return base
def donut(pctv, size=360, col=RED, p=1.0):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im); wdt = 54
    d.ellipse([0, 0, size - 1, size - 1], outline=(40, 50, 72, 255), width=wdt)
    if p > 0: d.arc([0, 0, size - 1, size - 1], -90, -90 + 360 * pctv / 100 * p, fill=col + (255,), width=wdt)
    t = f"{round(pctv * p)}%"; d.text((size / 2, size / 2), t, font=font("black", 96), fill=WHITE, anchor="mm")
    return im
def sc23(g):
    i = 23; base = navy(g); t1 = cap(i, 1)[0]
    c = ledger(760, 470, RED); d = ImageDraw.Draw(c); alpha_paste(c, logo("KLAC", 90), (36, 34))
    d.text((150, 44), "KLA", font=font("black", 44), fill=IVORY); d.text((150, 96), "CHIPMAKING EQUIPMENT", font=font("xbold", 24), fill=MUTED)
    d.text((36, 210), "REVENUE", font=font("black", 40), fill=IVORY); d.text((36, 260), "FROM CHINA", font=font("black", 40), fill=IVORY); d.text((36, 330), "FISCAL 2026 · ~30%", font=font("xbold", 26), fill=MUTED)
    alpha_paste(c, donut(30, 300, RED, eo(prog(g, STARTS[i] + 0.6, 1.0))), (420, 140))
    pop_in(base, c, 110, 190, g, STARTS[i] + 0.1)
    if g >= at_word(i, "A S M L") - 0.1: pop_in(base, logo_tile("ASML", "ASML", pct(wk("ASML")), RED, "NETHERLANDS · WEEK", w=860, h=220), 950, 190, g, at_word(i, "A S M L") - 0.1)
    if g >= t1 - 0.1:
        pop_in(base, quote_card("DUTCH PRIME MINISTER ROB JETTEN, AS REPORTED", "\u201cA bad, bad bill\u201d", "SAID HE TOLD TRUMP · VIA REUTERS-SOURCED REPORTS", w=860, accent=RED), 950, 440, g, t1 - 0.1)
        pop_in(base, logo_tile("AMD", "AMD", pct(wk("AMD")), RED, "WEEK", w=420, h=200), 110, 690, g, at_word(i, "A M D")) if False else None
    overlays(base, g, i, src="KLA FY2026 10-K (VIA SEC-API, ZACKS) · YAHOO FINANCE", cap_y=CAPY)
    return base
def rebase(sym, d0, dz, d1=D1):
    S = ser(sym, d0, d1); z = close(sym, dz); return [(d, (c / z - 1) * 100) for d, c in S]
def sc24(g):
    i = 24; base = navy(g); t1 = cap(i, 1)[0]
    A = rebase("SMH", D0, D0); B = rebase("SPX", D0, D0)
    ch = LChart("smhspx", A, box=(240, 230, 1600, 660), yr=(4, -7), yticks=[-6, -4, -2, 0, 2, 4], yfmt=lambda v: f"{v:+.0f}%", xlab=[("FRI 18", D0), ("MON 21", "2026-12-21"), ("TUE 22", "2026-12-22"), ("WED 23", "2026-12-23"), ("THU 24", D1)])
    lay, P = ch.render(g, STARTS[i] + 0.1, 1.6, col=RED)
    label(lay, "% CHANGE SINCE FRI DEC 18 CLOSE", 240, 180, 32, IVORY, "black")
    chB = LChart("smhspx", B, box=(240, 230, 1600, 660), yr=(4, -7)); PB = chB.pts(max(2, int(chB.n * eio(prog(g, STARTS[i] + 0.4, 1.6)) + 0.999))); draw_line(lay, PB, BLUE, w=6)
    if g >= STARTS[i] + 2.0:
        alpha_paste(lay, chip("SMH", RED, 44), (1640, ch.y(A[-1][1]) - 22)); alpha_paste(lay, pill_img(pct(A[-1][1]), RED, WHITE, size=30), (1720, ch.y(A[-1][1]) - 24))
        alpha_paste(lay, chip("SPX", BLUE, 44), (1640, chB.y(B[-1][1]) - 22)); alpha_paste(lay, pill_img(pct(B[-1][1]), BLUE, INK, size=30), (1720, chB.y(B[-1][1]) - 24))
    if g >= at_word(i, "That gap") - 0.1:
        x = ch.x(ch.n - 1) + 30; d = ImageDraw.Draw(lay); y0, y1 = chB.y(B[-1][1]), ch.y(A[-1][1])
        d.line([(x, y0), (x, y1)], fill=HONEY + (255,), width=5); d.line([(x - 12, y0), (x + 12, y0)], fill=HONEY + (255,), width=5); d.line([(x - 12, y1), (x + 12, y1)], fill=HONEY + (255,), width=5)
    base = compose(base, lay)
    if g >= at_word(i, "The real risk"): pill(base, "THE REAL RISK: CHINA'S NEXT MOVE", 240, 750, at_word(i, "The real risk"), g, bg=HONEY, fg=INK, size=38)
    overlays(base, g, i, src="YAHOO FINANCE · DAILY CLOSES", cap_y=CAPY)
    return base
def old_sc25(g):
    i = 25; base = navy(g)
    for k, (head, sub, col, wd) in enumerate([("IF CHINA ONLY TALKS", "BEATEN-DOWN TOOLMAKERS · ROOM TO BOUNCE", GREEN, "If China"), ("IF RARE EARTHS ARE LIMITED", "SELLING COULD SPREAD · PAST CHIP STOCKS", RED, "If Beijing")]):
        c = ledger(800, 420, col); d = ImageDraw.Draw(c)
        d.text((40, 40), head, font=font("black", 50), fill=IVORY); d.rounded_rectangle([40, 150, 760, 154], 2, fill=col)
        fs_ = 44
        while d.textlength(sub.split(" · ")[0], font=font("black", fs_)) > 720: fs_ -= 2
        d.text((40, 190), sub.split(" · ")[0], font=font("black", fs_), fill=col)
        if " · " in sub: d.text((40, 260), sub.split(" · ")[1], font=font("black", 44), fill=col)
        card_swing(base, c, 520 + k * 880, 450, g, at_word(i, wd) - 0.15, dur=0.55, from_angle=-70 if k == 0 else 70, tilt=0)
    pill(base, "MY FRAMEWORK · NOT A FORECAST", W / 2, 170, STARTS[i] + 0.2, g, bg=IVORY, fg=INK, size=34, ha="center")
    overlays(base, g, i, cap_y=CAPY)
    return base

# ================= CH4 THE WEEK AHEAD =================
WEEK = [("MON", "DEC 28", "FULL DAY", None), ("TUE", "DEC 29", "FULL DAY", None), ("WED", "DEC 30", "FULL DAY", None), ("THU", "DEC 31", "LAST DAY OF 2026", None), ("FRI", "JAN 1", "CLOSED", (90, 40, 40))]
def agenda(base, g, rows, y0=380):
    for k, (tm, what, col, t0) in enumerate(rows):
        p = eo(prog(g, t0, 0.35))
        if p <= 0: continue
        card = rrect(1700, 96, 16, (19, 25, 40, 240)); d = ImageDraw.Draw(card)
        d.rounded_rectangle([0, 0, 300, 95], 16, fill=col); d.text((150, 48), tm, font=font("black", 40 if len(tm) < 9 else 32), fill=INK, anchor="mm")
        d.text((340, 22), what, font=font("black", 46 if len(what) < 44 else 38), fill=IVORY)
        paste_with_shadow(base, card, (110 + lerp(60, 0, p), y0 + k * 116), alpha=min(1, p * 3), blur=12, off=(0, 6), op=0.5)
# ================= CH: IF CHINA HITS BACK =================
LH = json.load(open(os.path.join(HERE, "v2", "longhist.json")))
def lh_ser(sym, d0, d1): return [(r[0], r[1]) for r in LH[sym] if d0 <= r[0] <= d1]
def lh_chg(sym, d0, d1):
    D = LH[sym]; dd = [r[0] for r in D]; c = [r[1] for r in D]
    i1 = max(k for k, x in enumerate(dd) if x <= d1); i0 = max(k for k, x in enumerate(dd) if x < d0)
    return (c[i1] / c[i0] - 1) * 100
def sc25(g):
    i = 25; base = fade_bg("g20", g, i, dark=0.72, blur=3, fy=0.4)
    slide_in(base, portrait_card("trump", "DONALD TRUMP", "SIGNS THE BILL", w=420, h=540, fy=0.1), 200, 200, g, S0(i) + 1.9)
    slide_in(base, portrait_card("xi", "XI JINPING", "HITS BACK?", w=420, h=540, fy=0.1, col=RED), 1300, 200, g, S0(i) + 2.2)
    if g >= at_word(i, "two recent") - 0.1:
        c = ledger(600, 300, HONEY); d = ImageDraw.Draw(c); d.text((300, 60), "2 RECENT TESTS", font=font("black", 50), fill=IVORY, anchor="mm")
        for k, (y, t) in enumerate([("JUL 2023", "GALLIUM · GERMANIUM"), ("OCT 2025", "RARE EARTHS")]):
            d.text((36, 130 + k * 80), y, font=font("black", 40), fill=HONEY); d.text((250, 138 + k * 80), t, font=font("xbold", 28), fill=IVORY)
        pop_in(base, c, 660, 320, g, at_word(i, "two recent") - 0.1)
    overlays(base, g, i, cred=PH["trump"][1] + "  ·  " + PH["xi"][1] + "  ·  " + PH["g20"][1], cap_y=CAPY)
    return base
def sc26(g):
    i = 26; base = navy(g); t1 = cap(i, 1)[0]
    news2(base, "NPR", "Jul 4, 2023", "China imposes export controls on two metals used in semiconductors and solar panels", 130, 170, g, STARTS[i] + 0.1, w=1000, accent=BLUE, kind="2023")
    sub = "JUN 30 → JUL 5, 2023"
    pop_in(base, tile("S&P 500", pct(lh_chg("^GSPC", "2023-07-03", "2023-07-05")), MUTED, sub, w=520, h=250), 130, 540, g, at_word(i, "barely moved") - 0.1)
    pop_in(base, logo_tile("SOXX", "CHIP INDEX", pct(lh_chg("^SOX", "2023-07-03", "2023-07-05")), RED, "SOX · " + sub, w=560, h=250) if False else tile("CHIP INDEX", pct(lh_chg("^SOX", "2023-07-03", "2023-07-05")), RED, "SOX · " + sub, w=560, h=250), 690, 540, g, at_word(i, "chip index") - 0.1)
    if g >= t1 - 0.1: pop_in(base, logo_tile("MP", "MP MATERIALS", pct(lh_chg("MP", "2023-07-03", "2023-07-05")), GREEN, None, w=560, h=250), 1290, 540, g, t1 - 0.1)
    overlays(base, g, i, src="NPR · MOFCOM (JUL 3, 2023) · YAHOO FINANCE", cap_y=CAPY)
    return base
MPOCT = lh_ser("MP", "2025-09-15", "2025-10-31")
def sc27(g):
    i = 27; base = navy(g); t1, t2 = cap(i, 1)[0], cap(i, 2)[0]
    if g < t2 - 0.15:
        news2(base, "FORTUNE", "Oct 10, 2025", "Trump's new China tariff sparks wide sell-off, wiping 2.7% off the S&P 500", 130, 170, g, STARTS[i] + 0.1, w=1100, accent=RED, kind="2025")
        if g >= t1 - 0.1:
            day = ("2025-10-10", "2025-10-10")
            for k, (lab, sym, wd) in enumerate([("S&P 500", "^GSPC", "S and P fell"), ("CHIP INDEX", "^SOX", "chip index"), ("AMD", "AMD", "AMD"), ("NVIDIA", "NVDA", "AMD")]):
                v = lh_chg(sym, *day); t0 = at_word(i, wd) - 0.1 + (0.4 if k == 3 else 0)
                im = logo_tile(sym, lab, pct(v), RED, "FRI OCT 10, 2025", w=400, h=240) if sym in ("AMD", "NVDA") else tile(lab, pct(v), RED, "FRI OCT 10, 2025", w=400, h=240)
                pop_in(base, im, 130 + k * 430, 500, g, t0)
    else:
        ch = LChart("mpoct", MPOCT, box=(240, 230, 1680, 660), yr=(105, 45), yticks=[50, 70, 90], yfmt=lambda v: f"${v:.0f}", xlab=[("SEP 15", "2025-09-15"), ("OCT 9", "2025-10-09"), ("OCT 31", "2025-10-31")])
        lay, P = ch.render(g, t2 - 0.15, 1.4, col=GREEN, fill_from=45)
        alpha_paste(lay, logo("MP", 64), (240, 168)); label(lay, "MP MATERIALS · DAILY CLOSE · 2025", 320, 180, 32, IVORY, "black")
        dot_label(lay, ch.pt("2025-10-10"), f"OCT 10 {pct(lh_chg('MP', '2025-10-10', '2025-10-10'))}", GREEN, dx=-80, dy=-120, g=g, t0=t2 + 0.6, xmax=1850)
        dot_label(lay, ch.pt("2025-10-14"), f"OCT 9–14 {pct(lh_chg('MP', '2025-10-09', '2025-10-14'))}", GREEN, dx=60, dy=-60, g=g, t0=at_word(i, "forty percent"), xmax=1850)
        base = compose(base, lay)
    overlays(base, g, i, src="FORTUNE · AXIOS (OCT 10, 2025) · YAHOO FINANCE", cap_y=CAPY)
    return base
EXPO = [("MOST EXPOSED", "CHIP TOOLS + CHIPMAKERS", RED, ["KLAC", "LRCX", "AMAT", "NVDA", "AMD", "ASML"], "Most exposed"),
        ("OTHER SIDE", "U.S. RARE EARTH MINERS", GREEN, ["MP", "USAR"], "other side"),
        ("LESS DIRECT", "SERVICES SOLD AT HOME", BLUE, ["VZ", "V"], "Less direct")]
def sc28(g):
    i = 28; base = navy(g)
    for k, (h, sub, col, syms, wd) in enumerate(EXPO):
        c = ledger(540, 560, col); d = ImageDraw.Draw(c)
        d.text((34, 32), h, font=font("black", 48), fill=col); d.text((34, 96), sub, font=font("xbold", 26), fill=IVORY)
        for j, sy in enumerate(syms):
            x, y = 34 + (j % 3) * 160, 170 + (j // 3) * 170
            alpha_paste(c, logo(sy, 120), (x + 10, y)); d.text((x + 70, y + 136), sy, font=font("black", 24), fill=MUTED, anchor="mm")
        if k == 2: d.text((34, 380), "TELECOM · PAYMENTS", font=font("black", 30), fill=MUTED)
        card_swing(base, c, 330 + k * 630, 500, g, at_word(i, wd) - 0.2, dur=0.55, from_angle=70, tilt=0)
    overlays(base, g, i, src="MY FRAMEWORK · EDUCATION ONLY", cap_y=CAPY + 20)
    return base
def sc29(g):
    i = 29; base = navy(g)
    for k, (head, a, b, col, wd) in enumerate([("IF CHINA ONLY TALKS", "LIKE JUL 2023", "SELLING COULD FADE", GREEN, "If China only"), ("IF IT LIMITS RARE EARTHS", "LIKE OCT 2025", "HIT SPREADS PAST CHIPS", RED, "If it limits")]):
        c = ledger(800, 400, col); d = ImageDraw.Draw(c)
        d.text((40, 40), head, font=font("black", 48), fill=IVORY); d.text((40, 110), a, font=font("xbold", 32), fill=MUTED)
        d.rounded_rectangle([40, 180, 760, 184], 2, fill=col); d.text((40, 230), b, font=font("black", 52), fill=col)
        card_swing(base, c, 520 + k * 880, 450, g, at_word(i, wd) - 0.15, dur=0.55, from_angle=-70 if k == 0 else 70, tilt=0)
    pill(base, "SCENARIOS · NOT PREDICTIONS", W / 2, 700, at_word(i, "These are"), g, bg=IVORY, fg=INK, size=38, ha="center")
    overlays(base, g, i, cap_y=CAPY + 20)
    return base

# ================= WEEK AHEAD: calendar =================
CAL = [("MON", "DEC 28", "OPEN", "9:30–4:00 ET", (24, 64, 44)), ("TUE", "DEC 29", "OPEN", "9:30–4:00 ET", (24, 64, 44)), ("WED", "DEC 30", "OPEN", "9:30–4:00 ET", (24, 64, 44)),
       ("THU", "DEC 31", "OPEN", "BONDS CLOSE 2 PM", (24, 64, 44)), ("FRI", "JAN 1", "CLOSED", "NEW YEAR'S DAY", (100, 32, 32))]
def sc30(g):
    i = 30; base = fade_bg("tree", g, i, dark=0.76, blur=6, fy=0.3, left=False); t1 = cap(i, 1)[0]
    label(base, "U.S. STOCK MARKET · NEXT WEEK", 130, 175, 36, IVORY, "black")
    for k, (a, b, st, sub, col) in enumerate(CAL):
        t0 = S0(i) + 1.9 + k * 0.12 if k < 4 else t1 - 0.1
        p = eo(prog(g, t0, 0.4))
        if p <= 0: continue
        hot = (k == 3 and g >= at_word(i, "bond market")) or (k == 4)
        c = rrect(320, 300, 20, col + (248,)); d = ImageDraw.Draw(c)
        d.text((24, 20), a, font=font("black", 60), fill=WHITE); d.text((296, 40), b, font=font("xbold", 30), fill=(210, 220, 230), anchor="ra")
        d.text((24, 120), st, font=font("black", 66), fill=GREEN if st == "OPEN" else (255, 140, 130))
        d.text((24, 226), sub, font=font("black", 28 if len(sub) < 15 else 25), fill=HONEY if hot else (200, 210, 220))
        paste_with_shadow(base, c, (130 + k * 340, 240 + lerp(40, 0, p) - (14 if hot else 0)), alpha=min(1, p * 3), blur=14, off=(0, 8), op=0.5)
    if g >= at_word(i, "January fourth") - 0.1: pill(base, "BACK MONDAY, JAN 4, 2027", 130, 600, at_word(i, "January fourth") - 0.1, g, bg=HONEY, fg=INK, size=40)
    overlays(base, g, i, src="NYSE HOLIDAY CALENDAR · SIFMA (BOND MARKET)", cred=PH["tree"][1], cap_y=CAPY)
    return base

def sc31(g):
    i = 31; base = navy(g); t1 = cap(i, 1)[0]
    day_strip(base, g, WEEK, 0 if g < at_word(i, "Tuesday") else (1 if g < t1 else 2), S0(i), y=185, w=320)
    agenda(base, g, [("MON 8:30", "ADVANCE GOODS TRADE BALANCE · INVENTORIES", BLUE, at_word(i, "Monday")),
                     ("TUE 9:00", "CASE-SHILLER HOME PRICES · 20-CITY EST. 2.4% Y/Y", BLUE, at_word(i, "Tuesday")),
                     ("WED 2 PM", "FOMC MINUTES · DEC 8–9 MEETING (THE HIKE)", HONEY, t1 + 0.3)], y0=400)
    overlays(base, g, i, src="FEDERAL RESERVE CALENDAR · SCHAEFFER'S · FXSTREET", cap_y=CAPY)
    return base
def sc32(g):
    i = 32; base = navy(g); t1 = cap(i, 1)[0]
    if g < t1 - 0.1:
        im = cutout("warsh", 640, fade=200); alpha_paste(base, im, (W - im.width - 80, H - im.height))
        name_plate_img = name_plate("KEVIN WARSH", "CHAIR, FEDERAL RESERVE"); slide_in(base, name_plate_img, 1160, 700, g, STARTS[i] + 0.3)
        c = ledger(900, 360, RED); d = ImageDraw.Draw(c); d.text((40, 36), "FED MINUTES · WED DEC 30", font=font("black", 40), fill=IVORY)
        d.text((40, 120), "HAWKISH TONE", font=font("black", 72), fill=RED); d.text((40, 220), "→ JAN 27 HIKE · 10-YEAR > 5%", font=font("black", 44), fill=IVORY)
        pop_in(base, c, 120, 230, g, at_word(i, "A hawkish") - 0.2)
    else:
        day_strip(base, g, WEEK, 3, t1 - 0.3, y=185, w=320)
        agenda(base, g, [("THU 8:30", "JOBLESS CLAIMS · EST. 185K (FROM 181K)", BLUE, at_word(i, "Thursday")),
                         ("THU", "LAST TRADING DAY OF 2026", HONEY, at_word(i, "last trading"))], y0=420)
    overlays(base, g, i, src="FEDERAL RESERVE · SCHAEFFER'S", cred="Kevin Warsh: Federal Reserve · Public domain" if g < t1 else None, cap_y=CAPY)
    return base
def sc33(g):
    i = 33; base = navy(g); t1 = cap(i, 1)[0]
    pop_in(base, tile("S&P 500 EARNINGS", "NONE", MUTED, "DEC 28 – DEC 31", w=560, h=250), 200, 200, g, STARTS[i] + 0.2)
    pop_in(base, tile("FED SPEAKERS", "NONE", MUTED, "ON THE FED CALENDAR", w=560, h=250), 800, 200, g, at_word(i, "no Fed"))
    pill(base, "THIN VOLUME = BIGGER MOVES ON HEADLINES", 200, 490, at_word(i, "Thin volume"), g, bg=HONEY, fg=INK, size=36)
    if g >= t1 - 0.1:
        for k, (txt, col, wd) in enumerate([("TRUMP'S SIGNATURE", HONEY, "Trump's signature"), ("BEIJING'S REPLY", RED, "Beijing's reply")]):
            pill(base, txt, 200 + k * 760, 600, at_word(i, wd) - 0.1, g, bg=col, fg=INK if col == HONEY else WHITE, size=56)
    overlays(base, g, i, src="SCHAEFFER'S · FEDERAL RESERVE CALENDAR", cap_y=CAPY)
    return base
SANTA = [("THU", "DEC 24", 0.71), ("MON", "DEC 28", None), ("TUE", "DEC 29", None), ("WED", "DEC 30", None), ("THU", "DEC 31", None), ("MON", "JAN 4", None), ("TUE", "JAN 5", None)]
def santa_hist():
    D = LH["^GSPC"]; d = [r[0] for r in D]; c = [r[1] for r in D]; out = []
    for Y in range(1950, 2026):
        dec = [k for k, x in enumerate(d) if x.startswith(f"{Y}-12")]; jan = [k for k, x in enumerate(d) if x.startswith(f"{Y+1}-01")]
        out.append((Y, (c[jan[1]] / c[dec[-5] - 1] - 1) * 100))
    return out
SH = santa_hist(); SH_UP = sum(1 for _, r in SH if r > 0); SH_AVG = sum(r for _, r in SH) / len(SH)
assert (SH_UP, len(SH)) == (58, 76), (SH_UP, len(SH))
def santa_cells(base, g, t0, y=250, sz=220):
    for k, (a, b, v) in enumerate(SANTA):
        p = eo(prog(g, t0 + k * 0.12, 0.35))
        if p <= 0: continue
        col = GREEN if v is not None else (30, 38, 58)
        c = rrect(sz, sz, 18, col + (245,)); d = ImageDraw.Draw(c); f = sz / 220
        d.text((sz / 2, 46 * f), a, font=font("black", int(44 * f)), fill=INK if v else IVORY, anchor="mm"); d.text((sz / 2, 104 * f), b, font=font("black", int(40 * f)), fill=INK if v else MUTED, anchor="mm")
        d.text((sz / 2, 170 * f), (pct(v) if v is not None else "?"), font=font("black", int(40 * f)), fill=INK if v else (90, 100, 130), anchor="mm")
        paste_with_shadow(base, c, (130 + k * (sz + 20), y + lerp(30, 0, p)), alpha=min(1, p * 3), blur=12, off=(0, 8), op=0.5)
def sc34(g):
    i = 34; base = fade_bg("tree", g, i, dark=0.72, blur=5, fy=0.3, left=False); t1 = cap(i, 1)[0]
    label(base, "SANTA CLAUS WINDOW · LAST 5 SESSIONS + FIRST 2", 130, 175, 36, IVORY, "black")
    santa_cells(base, g, STARTS[i] + 0.3, y=240, sz=200)
    if g >= t1 - 0.1:
        c = ledger(1000, 230, GREEN); d = ImageDraw.Draw(c)
        d.text((40, 30), "S&P 500 · 1950–2025", font=font("black", 34), fill=MUTED)
        d.text((40, 84), f"UP {SH_UP} OF {len(SH)} YEARS", font=font("black", 76), fill=GREEN)
        d.text((960, 40), f"AVG {pct(SH_AVG)}", font=font("black", 40), fill=IVORY, anchor="ra")
        pop_in(base, c, 130, 500, g, t1 - 0.1)
    overlays(base, g, i, src="OUR CALCULATION FROM S&P 500 DAILY CLOSES (YAHOO FINANCE)", cred=PH["tree"][1], cap_y=CAPY)
    return base
def sc35(g):
    i = 35; base = navy(g); t1 = cap(i, 1)[0]
    rows = SH[-12:]; x0, y0, bw, gap, hmax = 150, 300, 52, 12, 260; zero = y0 + 150
    d = ImageDraw.Draw(base); label(base, "SANTA WINDOW RETURN · S&P 500", 130, 175, 34, IVORY, "black")
    d.line([(x0 - 10, zero), (x0 + len(rows) * (bw + gap), zero)], fill=(255, 255, 255, 120), width=2)
    for k, (Y, r) in enumerate(rows):
        p = eo(prog(g, STARTS[i] + 0.2 + k * 0.07, 0.4))
        if p <= 0: continue
        x = x0 + k * (bw + gap); h = r * 45 * p; col = GREEN if r > 0 else RED
        d.rectangle([x, min(zero, zero - h), x + bw, max(zero, zero - h)], fill=col)
        d.text((x + bw / 2, zero - h - (30 if r > 0 else -8)), f"{r:+.1f}", font=font("black", 22), fill=col, anchor="ma")
        d.text((x + bw / 2, zero + 190), f"'{str(Y)[2:]}", font=font("xbold", 24), fill=MUTED, anchor="ma")
    if g >= at_word(i, "in a row"):
        xa = x0 + 9 * (bw + gap) - 8; xb = x0 + 12 * (bw + gap) - gap + 8
        d.rounded_rectangle([xa, zero - 40, xb, zero + 230], 12, outline=RED, width=5)
        alpha_paste(base, pill_img("3 MISSES IN A ROW", RED, WHITE, size=26), (xa - 60, zero - 96))
    if g >= at_word(i, "if Santa") - 0.2:
        q = quote_card("THE OLD WALL STREET LINE", "\u201cIf Santa Claus should fail to call, bears may come to Broad and Wall.\u201d", "STOCK TRADER'S ALMANAC", w=820, accent=HONEY)
        pop_in(base, q, 1000, 200, g, at_word(i, "if Santa") - 0.2)
    if g >= at_word(i, "still gained") - 0.1:
        c = ledger(820, 150, GREEN); dd = ImageDraw.Draw(c); dd.text((40, 26), "THE NEXT YEAR, IT DIDN'T HOLD", font=font("black", 30), fill=MUTED)
        dd.text((40, 72), "2024 +23.3%   ·   2025 +16.4%", font=font("black", 50), fill=GREEN)
        pop_in(base, c, 1000, 520, g, at_word(i, "still gained") - 0.1)
    if g >= t1 - 0.1: pill(base, "THIS YEAR SO FAR: +0.7% (DEC 23 → DEC 24)", 130, 720, t1, g, bg=GREEN, fg=INK, size=34)
    overlays(base, g, i, src="OUR CALCULATION FROM S&P 500 DAILY CLOSES · STOCK TRADER'S ALMANAC", cap_y=CAPY + 20)
    return base

# ================= CH5 BREAKOUT WATCH =================
def sc36(g):
    i = 36; base = fade_bg("wallst", g, i, dark=0.74, blur=6, left=False); t1 = cap(i, 1)[0]
    slam(base, stamp_img("EDUCATION", "NOT A BUY LIST · NOT ADVICE", HONEY, size=120), 520, 380, g, S0(i) + 2.0, rot=-3)
    for k, (txt, wd) in enumerate([("1  RESISTANCE LINE", "resistance"), ("2  BREAKOUT CLOSE", "breakout,"), ("3  VOLUME", "volume"), ("4  THE LEVEL THAT SAYS I'M WRONG", "I'm wrong")]):
        t0 = at_word(i, wd) - 0.1
        if g < t0: continue
        c = rrect(820, 96, 16, (14, 20, 36, 236)); dc = ImageDraw.Draw(c); dc.rectangle([0, 0, 10, 95], fill=HONEY); dc.text((34, 26), txt, font=font("black", 38), fill=IVORY)
        slide_in(base, c, 1000, 220 + k * 118, g, t0)
    overlays(base, g, i, cred=PH["wallst"][1], cap_y=CAPY)
    return base
def bo_head(base, sym, name, n, sub):
    alpha_paste(base, logo(sym, 64), (130, 160)); label(base, f"#{n}  {name}", 210, 158, 40, IVORY, "black"); label(base, sub, 212, 206, 22, MUTED, "xbold")
CS = CChart("CSCO", "2026-05-01", box=(150, 300, 1500, 640), vbox_h=130, yticks=[90, 100, 110, 120, 130])
def sc37(g):
    i = 37; base = navy(g); t1 = cap(i, 1)[0]
    bo_head(base, "CSCO", "CISCO", 1, "DAILY · MAY → DEC 24, 2026 · CUP + BREAKOUT")
    lay, k = CS.render(g, STARTS[i] + 0.1, 2.4)
    CS.hline(lay, 130.37, HONEY, g, at_word(i, "topped out") + 0.2, "JUNE HIGH $130.37", dash=False, j0=CS.j("2026-06-04"))
    CS.mark(lay, "2026-11-20", "l", "NOV 20 · $89.99 (−31%)", RED, g, at_word(i, "to ninety"), dy=40)
    if g >= t1: CS.mark(lay, "2026-12-18", "c", "DEC 18 CLOSE $130.97", GREEN, g, at_word(i, "closed above") , dy=-110, dx=-160)
    base = compose(base, lay)
    overlays(base, g, i, src="YAHOO FINANCE · DAILY OHLCV · TRADINGKEY (RECORD CLOSE)", cap_y=CAPY + 20)
    return base
def sc38(g):
    i = 38; base = navy(g); t1 = cap(i, 1)[0]
    bo_head(base, "CSCO", "CISCO", 1, "VOLUME CONFIRMS · HOLD ABOVE THE OLD HIGH")
    j18 = CS.j("2026-12-18"); lay, k = CS.render(g, -10, 0.1, hl={j18: HONEY})
    CS.hline(lay, 130.37, HONEY, g, -10, "OLD HIGH $130.37", j0=CS.j("2026-06-04"))
    CS.vmark(lay, "2026-12-18", f"84M · {84.0/22.3:.1f}× AVG", HONEY, g, at_word(i, "Eighty-four"))
    if g >= t1: CS.hline(lay, 129.0, RED, g, at_word(i, "below about"), "WRONG BELOW ~$129", dash=True, j0=CS.j("2026-11-01"), side="left")
    base = compose(base, lay)
    overlays(base, g, i, src="YAHOO FINANCE · 50-DAY AVERAGE VOLUME", cap_y=CAPY + 20)
    return base
AN = CChart("ANET", "2026-08-01", box=(150, 300, 1500, 640), vbox_h=130, yticks=[160, 180, 200, 220])
def sc39(g):
    i = 39; base = navy(g); t1 = cap(i, 1)[0]
    bo_head(base, "ANET", "ARISTA NETWORKS", 2, "DAILY · AUG → DEC 24, 2026 · BASE BREAKOUT")
    j17, j18 = AN.j("2026-12-17"), AN.j("2026-12-18")
    lay, k = AN.render(g, STARTS[i] + 0.1, 2.0, hl={j18: HONEY} if g >= at_word(i, "followed through") else None)
    AN.hline(lay, 217.41, HONEY, g, at_word(i, "October high"), "OCT 9 HIGH $217.41", j0=AN.j("2026-10-09"))
    AN.mark(lay, "2026-12-17", "c", "DEC 17 CLOSE $219.67", GREEN, g, at_word(i, "closed above"), dy=110, dx=-230)
    AN.vmark(lay, "2026-12-18", "1.9× AVG", HONEY, g, at_word(i, "followed through") + 0.3)
    if g >= t1:
        d = ImageDraw.Draw(lay); x = AN.x(AN.n - 1) + 40; ya, yb = AN.y(217.41), AN.y(234.54)
        d.line([(x, ya), (x, yb)], fill=RED + (255,), width=5); alpha_paste(lay, pill_img("+8% ABOVE BREAKOUT", RED, WHITE, size=26), (x - 330, yb - 62))
        if g >= at_word(i, "textbook"):
            band = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(band).rectangle([AN.x(AN.j("2026-10-01")), AN.y(220), AN.x(AN.n - 1) + 20, AN.y(217)], fill=GREEN + (90,)); lay.alpha_composite(band)
            alpha_paste(lay, pill_img("PULLBACK ZONE $217–220", GREEN, INK, size=26), (AN.x(AN.j("2026-08-20")), AN.y(220) - 50))
    base = compose(base, lay)
    overlays(base, g, i, src="YAHOO FINANCE · DAILY OHLCV", cap_y=CAPY + 20)
    return base
VV = CChart("V", "2026-09-01", box=(150, 300, 1500, 640), vbox_h=130, yticks=[360, 380, 400, 420, 440])
def sc40(g):
    i = 40; base = navy(g); t1 = cap(i, 1)[0]
    bo_head(base, "V", "VISA", 3, "DAILY · SEP → DEC 24, 2026")
    jl = VV.n - 1; lay, k = VV.render(g, STARTS[i] + 0.1, 2.0, hl={jl: RED} if g >= t1 else None)
    VV.hline(lay, 442.23, HONEY, g, at_word(i, "November high"), "NOV 5 HIGH $442.23", j0=VV.j("2026-11-05"))
    VV.mark(lay, D1, "c", "DEC 24 $447.41", GREEN, g, at_word(i, "Christmas Eve"), dy=-100, dx=-160)
    VV.vmark(lay, D1, "0.3× AVG · HALF DAY", RED, g, at_word(i, "less than a third"))
    if g >= at_word(i, "I want"): pill(lay, "CONFIRM: STRONG CLOSE > $442 ON REAL VOLUME", 150, 180 + 520, at_word(i, "I want"), g, bg=HONEY, fg=INK, size=28) if False else None
    base = compose(base, lay)
    if g >= at_word(i, "I want"): pill(base, "CONFIRM: STRONG CLOSE > $442 ON REAL VOLUME", 1530, 168, at_word(i, "I want"), g, bg=HONEY, fg=INK, size=28, ha="right")
    overlays(base, g, i, src="YAHOO FINANCE · DAILY OHLCV", cap_y=CAPY + 20)
    return base
VZC = CChart("VZ", "2026-07-01", box=(150, 300, 1500, 640), vbox_h=130, yticks=[42, 45, 48, 51])
VZLOWS = [("2026-10-09", 40.81), ("2026-10-26", 42.47), ("2026-11-19", 45.08), ("2026-12-16", 47.22)]
def sc41(g):
    i = 41; base = navy(g); t1 = cap(i, 1)[0]
    bo_head(base, "VZ", "VERIZON", 4, "DAILY · JUL → DEC 24, 2026")
    lay, k = VZC.render(g, STARTS[i] + 0.1, 2.0)
    VZC.hline(lay, 51.67, HONEY, g, at_word(i, "September high"), "SEP 15 HIGH $51.67", j0=VZC.j("2026-09-15"))
    VZC.mark(lay, D1, "c", "THU $51.29", IVORY, g, at_word(i, "Thursday"), dy=60, dx=-120)
    if g >= t1:
        pts = [(VZC.x(VZC.j(d_)), VZC.y(v)) for d_, v in VZLOWS]; kk = int(len(pts) * eio(prog(g, t1, 1.2)) + 0.999)
        d = ImageDraw.Draw(lay)
        if kk > 1: d.line(pts[:kk], fill=GREEN + (255,), width=4)
        for x_, y_ in pts[:kk]: d.ellipse([x_ - 9, y_ - 9, x_ + 9, y_ + 9], fill=WHITE, outline=GREEN, width=4)
        if kk == len(pts): alpha_paste(lay, pill_img("HIGHER LOWS", GREEN, INK, size=26), (pts[1][0], pts[1][1] + 20))
        VZC.hline(lay, 48.50, RED, g, at_word(i, "Below the December"), "FAILS BELOW ~$48.50", dash=True, j0=VZC.j("2026-11-15"))
    base = compose(base, lay)
    if g >= at_word(i, "would trigger"): pill(base, "TRIGGER: CLOSE > $51.67 ON STRONG VOLUME", 1530, 168, at_word(i, "would trigger"), g, bg=HONEY, fg=INK, size=28, ha="right")
    overlays(base, g, i, src="YAHOO FINANCE · DAILY OHLCV", cap_y=CAPY + 20)
    return base
def sc42(g):
    i = 42; base = navy(g)
    for k, (sym, nm, tag, col) in enumerate([("CSCO", "CISCO", "AI NETWORKING", BLUE), ("ANET", "ARISTA", "AI NETWORKING", BLUE), ("V", "VISA", "PAYMENTS", GREEN), ("VZ", "VERIZON", "TELECOM", HONEY)]):
        c = ledger(380, 400, col); d = ImageDraw.Draw(c); alpha_paste(c, logo(sym, 170), (105, 50))
        d.text((190, 270), nm, font=font("black", 44), fill=IVORY, anchor="mm"); d.text((190, 330), tag, font=font("black", 30), fill=col, anchor="mm")
        card_swing(base, c, 330 + k * 420, 430, g, at_word(i, ["Networking", "Networking", "payments", "telecom"][k]) - 0.2 + (0.25 if k == 1 else 0), dur=0.5, from_angle=70, tilt=0)
    if g >= at_word(i, "None of them"): pill(base, "NONE LIVES OR DIES ON CHINA CHIP SALES", W / 2, 700, at_word(i, "None of them"), g, bg=RED, fg=WHITE, size=40, ha="center")
    overlays(base, g, i, cap_y=CAPY + 30)
    return base

# ================= CLOSE =================
def sc43(g):
    i = 43; base = fade_bg("times", g, i, dark=0.72, blur=5, left=False); t1 = cap(i, 1)[0]
    for k, (n, txt, sub, col, wd) in enumerate([("1", "THE SIGNATURE", "TRUMP · ANY DAY", HONEY, "The signature"), ("2", "BEIJING'S ANSWER", "RARE EARTHS", RED, "Beijing's answer"), ("3", "THE 10-YEAR", "AT 5%", BLUE, "the ten-year")]):
        c = ledger(520, 300, col); d = ImageDraw.Draw(c); d.rounded_rectangle([30, 30, 110, 110], 14, fill=col); d.text((70, 70), n, font=font("black", 56), fill=INK, anchor="mm")
        d.text((30, 140), txt, font=font("black", 46), fill=IVORY); d.text((30, 210), sub, font=font("black", 38), fill=col)
        card_swing(base, c, 400 + k * 560, 400, g, at_word(i, wd) - 0.15, dur=0.5, from_angle=70, tilt=0)
    if g >= t1:
        pill(base, "CHINA TALKS + YIELDS COOL → SELLOFF LOOKS OVERDONE", 130, 620, t1 + 0.1, g, bg=GREEN, fg=INK, size=34)
        pill(base, "RARE EARTHS CUT → OUT OF STOCKS THAT NEED THEM", 130, 700, at_word(i, "If rare earths"), g, bg=RED, fg=WHITE, size=34)
    overlays(base, g, i, cred=PH["times"][1], cap_y=CAPY + 20)
    return base
def sc44(g):
    i = 44; base = navy(g); t1 = cap(i, 1)[0]
    pill(base, "WILL CHINA HIT BACK WITH RARE EARTHS?", W / 2, 160, STARTS[i] + 0.1, g, bg=IVORY, fg=INK, size=44, ha="center")
    for k, (s, col, x) in enumerate([("YES", RED, 520), ("NO", GREEN, 1400)]):
        card = ledger(700, 300, col); im = head3d_img(s, size=150, top=mix(col, (255, 255, 255), 0.3), bot=col, side=mix(col, (0, 0, 0), 0.6), depth=12)
        alpha_paste(card, im, ((700 - im.width) / 2, (300 - im.height) / 2)); card_swing(base, card, x, 440, g, STARTS[i] + 0.4 + k * 0.3, dur=0.5, from_angle=-70 if k == 0 else 70, tilt=0)
    if g >= t1: pill(base, "COMMENT BELOW ↓   ·   NOT FINANCIAL ADVICE", W / 2, 660, t1, g, bg=HONEY, fg=INK, size=38, ha="center")
    overlays(base, g, i, cap_y=CAPY)
    return base
def sc45(g):
    i = 45; base = fade_bg("nyse", g, i, dark=0.78, blur=8, left=False)
    wm = head3d_img("MARKET MIND", size=140, top=(255, 214, 90), bot=(255, 150, 20), side=(120, 60, 0), depth=12)
    p = eo(prog(g, STARTS[i] + 0.1, 0.5)); paste_with_shadow(base, wm, ((W - wm.width) / 2, 300 + lerp(40, 0, p)), alpha=p)
    pill(base, "SUBSCRIBE · WEEKLY MARKET BREAKDOWN", W / 2, 520, at_word(i, "Subscribe") + 0.2, g, bg=RED, fg=WHITE, size=44, ha="center")
    overlays(base, g, i, caps=False)
    return base
BODY = [globals()[f"sc{k}"] for k in range(46)]
