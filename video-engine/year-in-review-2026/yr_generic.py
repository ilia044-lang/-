# ---- 2026 year in review: shared pieces (exec'd inside render_mw.py, shares its namespace) ----
from lines import CHAPTERS
CHSUB = {3: "DEC 2025 · 18 TARGETS", 7: "WAR · FED · BONDS · AI · HAVENS", 19: "EVERY CALL, CHECKED", 28: "SECTORS · STOCKS · INDEXES", 31: "DATES · RISKS · TARGETS"}
CHPH = {3: "nyse", 7: "carrier_hormuz", 19: "treasury", 28: "times", 31: "eccles3"}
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
