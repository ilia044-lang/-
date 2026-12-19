# ---- Market Week Dec 19 2026: all scenes (exec'd inside render_mw.py, shares its namespace) ----
from lines import CHAPTERS
CHSUB = {3: "DEC 14–18, 2026", 10: "ECB · BOE · BOJ · FED", 18: "AND WHY", 29: "DEC 21–25 · SHORT WEEK", 37: "WHAT I'M WATCHING"}
CHPH = {3: "nyse", 10: "eccles", 18: "nasdaq", 29: "tree", 37: "wallst"}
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
def wk(sym): return (close(sym, "2026-12-18") / close(sym, "2026-12-11") - 1) * 100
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

# ================= COLD OPEN =================
SPW = ser("SPX", "2026-12-08", "2026-12-18")
def sc0(g):
    i = 0; base = fade_bg("nyse", g, i, dark=0.66, blur=3, fy=0.35)
    t1 = cap(i, 1)[0]
    label(base, "S&P 500 · CLOSE", 110, 230, 40, HONEY, "black")
    if g < t1 - 0.1:
        label(base, "TUESDAY, DEC 15", 110, 290, 44, IVORY, "black")
        counter(base, 100, 350, g, STARTS[i] + 0.2, 7066.17, 6893.46, dec=2, size=165, dur=1.6, col0=IVORY, col1=RED)
    else:
        label(base, "FRIDAY, DEC 18", 110, 290, 44, IVORY, "black")
        counter(base, 100, 350, g, t1 - 0.05, 6893.46, 7301.33, dec=2, size=165, dur=1.7, col0=IVORY, col1=GREEN)
    ch = LChart("sp_open", SPW, box=(1130, 250, 1820, 640), yticks=[6900, 7100, 7300], xlab=[("DEC 8", "2026-12-08"), ("DEC 15", "2026-12-15"), ("DEC 18", "2026-12-18")])
    lay, P = ch.render(g, STARTS[i] + 0.1, 3.2, col=BLUE, fill_from=6800)
    dot_label(lay, ch.pt("2026-12-15"), "TUE 6,893", RED, dy=46, g=g, t0=STARTS[i] + 1.6, xmax=1850)
    dot_label(lay, ch.pt("2026-12-18"), "FRI 7,301", GREEN, dx=-90, dy=-74, g=g, t0=t1, xmax=1850)
    base = compose(base, lay)
    overlays(base, g, i, src="YAHOO FINANCE · DAILY CLOSES", cred=PH["nyse"][1], cap_y=CAPY)
    return base
def sc1(g):
    i = 0 + 1; base = fade_bg("wallst", g, i, dark=0.66, blur=4, fy=0.4, z=(1.06, 1.0))
    slam(base, stamp_img("+5.9%", "3 TRADING DAYS · TUE → FRI", GREEN, size=170), 560, 360, g, STARTS[i] + 0.1, rot=-4)
    pill(base, "FASTEST 3-DAY RUN SINCE APRIL 2025", 160, 600, at_word(i, "The fastest") - 0.05, g, bg=HONEY, fg=INK, size=40)
    t2 = cap(i, 1)[0]
    for k, (nm, v, col, sub) in enumerate([("ECB", "2.75%", RED, "RAISED · DEC 17"), ("BOJ", "1.5%", RED, "RAISED · DEC 18"), ("BOE", "5–4", HONEY, "HELD · 4 VOTED HIKE")]):
        pop_in(base, tile(nm, v, col, sub, w=330, h=230), 1180 + (k % 2) * 360 + (180 if k == 2 else 0), 190 + (k // 2) * 260, g, t2 + 0.3 + k * 0.45)
    overlays(base, g, i, src="YAHOO FINANCE · ECB · BANK OF JAPAN · BANK OF ENGLAND", cred=PH["wallst"][1], cap_y=CAPY)
    return base
def sc2(g):
    i = 2; base = navy(g); t2 = cap(i, 1)[0]
    if g < t2 + 0.2:
        for k, (s, col, x, rot) in enumerate([("BOTTOM?", GREEN, 520, -3), ("TRAP?", RED, 1400, 3)]):
            t0 = STARTS[i] + (0.0 if k == 0 else at_word(i, "or is") - STARTS[i])
            card = ledger(700, 300, col); im = head3d_img(s, size=130, top=mix(col, (255, 255, 255), 0.3), bot=col, side=mix(col, (0, 0, 0), 0.6), depth=12)
            alpha_paste(card, im, ((700 - im.width) / 2, (300 - im.height) / 2))
            card_swing(base, card, x, 420, g, t0, dur=0.5, from_angle=-70 if k == 0 else 70, tilt=rot)
    else:
        rows = [("1", "THE SCOREBOARD", "Indexes, sectors, the V"), ("2", "THE RATE WALL", "Four central banks, one jobs number"), ("3", "WHO MOVED", "Nvidia, Micron, Oracle, Anthropic"), ("4", "THE WEEK AHEAD", "Day by day · Wednesday 8:30 ET")]
        for k, (n, a, b) in enumerate(rows):
            card = rrect(1240, 130, 22, (19, 25, 40, 240)); d = ImageDraw.Draw(card)
            d.rounded_rectangle([24, 22, 110, 108], 16, fill=HONEY); d.text((67, 65), n, font=font("black", 60), fill=INK, anchor="mm")
            d.text((140, 18), a, font=font("black", 52), fill=IVORY); d.text((142, 80), b, font=font("semi", 30), fill=MUTED)
            if k == 3 and g >= at_word(i, "the one morning"):
                d.rounded_rectangle([0, 0, 1239, 129], 22, outline=HONEY + (int(160 + 90 * math.sin(g * 6)),), width=6)
            card_swing(base, card, 340 + 620, 170 + k * 152 + 65, g, t2 + 0.25 + k * 0.32, dur=0.5, from_angle=-70, tilt=0)
    overlays(base, g, i, cap_y=CAPY)
    return base

# ================= CH1 THE SCOREBOARD =================
def sc3(g):
    i = 3; base = fade_bg("nyse", g, i, dark=0.72, blur=6, fy=0.4, left=False); t1 = cap(i, 1)[0]
    pop_in(base, tile("S&P 500", pct(wk("SPX")), GREEN, "7,066 → 7,301", w=560, h=270), 230, 230, g, t1 + 0.1)
    pop_in(base, tile("NASDAQ 100", pct(wk("NDX")), GREEN, "BEST WEEK SINCE NOV 27", w=560, h=270), 1130, 230, g, at_word(i, "The Nasdaq 100"))
    overlays(base, g, i, src="YAHOO FINANCE · FRI DEC 11 → FRI DEC 18 CLOSE", cred=PH["nyse"][1], cap_y=CAPY)
    return base
def sc4(g):
    i = 4; base = fade_bg("nyse", g, i, dark=0.72, blur=6, fy=0.4, left=False, z=(1.07, 1.0))
    pop_in(base, tile("DOW", pct(wk("DJI")), GREEN, "49,574.63", w=420, h=250), 140, 190, g, STARTS[i] + 0.05)
    pop_in(base, tile("RUSSELL 2000", pct(wk("RUT")), GREEN, "SMALL CAPS", w=420, h=250), 140, 470, g, at_word(i, "Small caps"))
    t2 = cap(i, 1)[0]
    if g >= t2 - 0.1:
        card = ledger(1080, 560, BLUE); pop_in(base, card, 700, 170, g, t2 - 0.1)
        if g >= t2 + 0.1:
            label(base, "VIX · THE FEAR GAUGE", 760, 210, 40, BLUE, "black")
            counter(base, 760, 290, g, at_word(i, "fell from") , 23.25, 17.22, dec=2, size=220, dur=1.4, col0=RED, col1=GREEN)
            pill(base, "−26% IN ONE WEEK", 770, 560, at_word(i, "A twenty-six"), g, bg=GREEN, fg=INK, size=48)
    overlays(base, g, i, src="YAHOO FINANCE · WEEKLY CHANGE", cred=PH["nyse"][1], cap_y=CAPY)
    return base
SPD = ser("SPX", "2026-11-02", "2026-12-18")
def sc5(g):
    i = 5; base = navy(g)
    ch = LChart("sp_week", SPD, box=(150, 230, 1800, 720), yticks=[6800, 7000, 7200, 7400], xlab=[("NOV 2", "2026-11-02"), ("NOV 23", "2026-11-23"), ("DEC 1", "2026-12-01")])
    lay, P = ch.render(g, S0(i) + 0.1, 1.8, col=BLUE, fill_from=6700)
    jw = ch.j("2026-12-11")
    if g >= cap(i, 1)[0] - 0.2:
        x0 = ch.x(jw); hl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(hl).rectangle([x0 - 10, 130, ch.x(ch.n - 1) + 24, 800], fill=HONEY + (int(34 * prog(g, cap(i, 1)[0] - 0.2, 0.4)),)); lay.alpha_composite(hl)
    dot_label(lay, ch.pt("2026-12-15"), "TUE 6,893 · LOWEST SINCE APR 13", RED, dx=-330, dy=30, g=g, t0=at_word(i, "Tuesday's close"))
    dot_label(lay, ch.pt("2026-12-17"), "THU +3.2% · 2ND BEST DAY OF 2026", GREEN, dx=-330, dy=-110, g=g, t0=at_word(i, "Thursday, it ripped"))
    dot_label(lay, ch.pt("2026-12-18"), "FRI 7,301", GREEN, dx=-60, dy=-70, g=g, t0=at_word(i, "Friday added"))
    base = compose(base, lay)
    overlays(base, g, i, src="YAHOO FINANCE · S&P 500 DAILY CLOSE · CNBC", cap_y=CAPY)
    return base
SECT = [("SMH", "CHIPS (SMH)"), ("XLK", "TECHNOLOGY"), ("XLU", "UTILITIES"), ("XLC", "COMMUNICATION"), ("XLE", "ENERGY"), ("XLY", "CONSUMER DISC."),
        ("XLRE", "REAL ESTATE"), ("XLI", "INDUSTRIALS"), ("XLF", "FINANCIALS"), ("XLP", "STAPLES"), ("XLV", "HEALTH CARE"), ("XLB", "MATERIALS")]
def sc6(g):
    i = 6; base = navy(g); rows = sorted([(wk(s), s, n) for s, n in SECT], reverse=True)
    label(base, "SECTOR ETFS · WEEK OF DEC 14–18", 110, 165, 36, IVORY, "black")
    zero = 1000; sc_ = 60; t3 = cap(i, 1)[0]
    d = ImageDraw.Draw(base); d.line([(zero, 225), (zero, 820)], fill=(255, 255, 255, 80), width=2)
    for k, (v, s, n) in enumerate(rows):
        y = 232 + k * 46; t0 = S0(i) + 0.2 + k * 0.08; p = eo(prog(g, t0, 0.6))
        if p <= 0: continue
        col = GREEN if v >= 0 else RED
        dim = (g >= t3 and v >= 0)
        if v < 0 and g >= t3: d.rounded_rectangle([90, y - 4, 1830, y + 40], 10, fill=(80, 20, 20))
        d.text((zero - 130, y), n, font=font("xbold", 30), fill=MUTED if dim else IVORY, anchor="ra")
        w = abs(v) * sc_ * p; x = zero if v >= 0 else zero - w
        d.rectangle([x, y + 2, x + w, y + 36], fill=mix(col, (30, 30, 40), 0.55) if dim else col)
        d.text((zero + w + 18 if v >= 0 else zero + 18, y), pct(v), font=font("black", 30), fill=col)
    overlays(base, g, i, src="YAHOO FINANCE · SPDR SECTOR ETFS + VANECK SMH", cap_y=CAPY)
    return base
def spark(sym, d0, w=520, h=170, col=GREEN):
    S = ser(sym, d0); vs = [v for _, v in S]; lo, hi = min(vs), max(vs)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); P = [(10 + (w - 20) * j / (len(vs) - 1), h - 10 - (h - 20) * (v - lo) / (hi - lo)) for j, v in enumerate(vs)]
    ImageDraw.Draw(im).line(P, fill=col + (255,), width=6, joint="curve"); return im
def sc7(g):
    i = 7; base = navy(g)
    for k, (sym, nm, val, sub) in enumerate([("BTC", "BITCOIN", pct(wk("BTC")), "≈ $45,510"), ("GOLD", "GOLD", pct(wk("GOLD")), "$3,669 / OZ")]):
        t0 = (STARTS[i] + 0.3) if k == 0 else at_word(i, "Gold")
        card = ledger(760, 470, RED); d = ImageDraw.Draw(card)
        d.text((40, 36), nm, font=font("black", 56), fill=IVORY); d.text((40, 120), val, font=font("black", 140), fill=RED)
        d.text((44, 300), sub + " · WEEK", font=font("xbold", 32), fill=MUTED)
        alpha_paste(card, spark(sym, "2026-12-01", 640, 90, RED), (50, 350))
        pop_in(base, card, 130 + k * 900, 210, g, t0)
    overlays(base, g, i, src="YAHOO FINANCE · BTC-USD · GOLD FUTURES", cap_y=CAPY)
    return base
SPY26 = ser("SPX10", "2025-12-31", "2026-12-18")
def sc8(g):
    i = 8; base = navy(g); t1 = cap(i, 1)[0]
    ch = LChart("sp_ytd", SPY26, box=(150, 220, 1800, 730), yticks=[6000, 6600, 7200, 7800], xlab=[("JAN", "2026-01-02"), ("APR", "2026-04-01"), ("JUL", "2026-07-01"), ("OCT", "2026-10-01"), ("DEC", "2026-12-01")])
    lay, P = ch.render(g, S0(i) + 0.1, 1.6, col=BLUE, fill_from=5600)
    xr, yr = ch.pt("2026-10-06"); xe, ye = ch.pt("2026-12-18")
    if g >= t1:
        d = ImageDraw.Draw(lay); x = 240
        while x < 1790: d.line([(x, yr), (min(1790, x + 20), yr)], fill=HONEY + (200,), width=3); x += 40
        dot_label(lay, (xr, yr), "RECORD 7,818.93 · OCT 6", HONEY, dx=-200, dy=-70, g=g, t0=t1)
        p = eo(prog(g, t1 + 0.6, 0.5)); d.line([(xe + 30, yr), (xe + 30, yr + (ye - yr) * p)], fill=RED + (255,), width=6)
        if p > 0.9: dot_label(lay, (xe, ye), "−6.6%", RED, dx=-120, dy=30, size=34, g=g, t0=t1 + 1.0)
    if g >= at_word(i, "For the year"):
        x0, y0 = ch.pt("2025-12-31"); dot_label(lay, (x0, y0), "2026: +6.7%", GREEN, dx=120, dy=60, size=34, g=g, t0=at_word(i, "For the year"))
    base = compose(base, lay)
    overlays(base, g, i, src="YAHOO FINANCE · S&P 500 DAILY CLOSE 2026", cap_y=CAPY)
    return base
def sc9(g):
    i = 9; base = navy(g); t1 = cap(i, 1)[0]; t2 = cap(i, 2)[0]
    bigtxt(base, "MY READ", 110, 150, 90, HONEY, g, STARTS[i])
    steps = [("1", "BET ON A DROP", "Sell borrowed shares", RED), ("2", "PRICE TURNS UP", "Losses grow fast", HONEY), ("3", "BUY BACK IN A HURRY", "Buying pushes it higher", GREEN)]
    if g < t2:
        for k, (n, a, b, col) in enumerate(steps):
            card = ledger(520, 300, col); d = ImageDraw.Draw(card)
            d.text((36, 30), n, font=font("black", 90), fill=col); d.text((36, 150), a, font=font("black", 40), fill=IVORY); d.text((38, 210), b, font=font("semi", 30), fill=MUTED)
            pop_in(base, card, 110 + k * 590, 330, g, t1 + 0.2 + k * 0.9)
            if k and g >= t1 + 0.2 + k * 0.9: label(base, "→", 110 + k * 590 - 50, 440, 70, IVORY, "black")
    else:
        for k, (a, col) in enumerate([("CAN MARK A BOTTOM", GREEN), ("SHOWS UP IN RALLIES THAT FAIL", RED)]):
            pill(base, a, 120, 340 + k * 130, t2 + 0.1 + k * 0.9, g, bg=col, fg=INK, size=56)
        pill(base, "NEXT WEEK TELLS US", 120, 640, at_word(i, "Next week can") - 0.05, g, bg=HONEY, fg=INK, size=56)
    overlays(base, g, i, cap_y=CAPY)
    return base

# ================= CH2 THE RATE WALL =================
def bank_tile(nm, rate, chg, col, sub):
    card = ledger(400, 300, col); d = ImageDraw.Draw(card)
    d.text((32, 28), nm, font=font("black", 54), fill=IVORY); d.text((32, 100), rate, font=font("black", 96), fill=col)
    d.text((34, 212), chg, font=font("black", 34), fill=col); d.text((34, 254), sub, font=font("semi", 24), fill=MUTED); return card
BANKS = [("FED", "4.25%", "▲ HIKE · DEC 9", RED, "RANGE 4.00–4.25%"), ("ECB", "2.75%", "▲ HIKE · DEC 17", RED, "DEPOSIT RATE"),
         ("BOE", "4.00%", "■ HOLD · 5–4", HONEY, "4 VOTED TO HIKE"), ("BOJ", "1.50%", "▲ HIKE · DEC 18", RED, "VOTE 7–2")]
def sc10(g):
    i = 10; base = fade_bg("eccles", g, i, dark=0.72, blur=5, left=False)
    for k, b in enumerate(BANKS): pop_in(base, bank_tile(*b), 110 + k * 440, 260, g, STARTS[i] + 0.4 + k * 0.35)
    overlays(base, g, i, src="FEDERAL RESERVE · ECB · BANK OF ENGLAND · BANK OF JAPAN", cred=PH["eccles"][1], cap_y=CAPY)
    return base
def sc11(g):
    i = 11; base = navy(g); t2 = cap(i, 1)[0]
    label(base, "EUROPEAN CENTRAL BANK · DEPOSIT RATE", 110, 180, 38, IVORY, "black")
    counter(base, 100, 230, g, at_word(i, "to two point") - 0.2, 2.50, 2.75, dec=2, size=190, suffix="%", dur=0.8, col0=IVORY, col1=RED)
    pill(base, "+0.25 · EFFECTIVE DEC 23", 112, 500, at_word(i, "by a quarter") - 0.1, g, bg=RED, fg=WHITE, size=40)
    pop_in(base, quote_card("ECB PRESS RELEASE · DEC 17, 2026", "\u201cThe energy shock that started in March has proved more persistent over recent months.\u201d", "Governing Council, monetary policy decisions", w=860, accent=RED), 960, 200, g, t2 - 0.1, rot=1.5)
    overlays(base, g, i, src="ECB MONETARY POLICY DECISIONS · DEC 17, 2026", cap_y=CAPY)
    return base
def sc12(g):
    i = 12; base = fade_bg("boe", g, i, dark=0.6, blur=2, fy=0.45)
    label(base, "BANK OF ENGLAND · BANK RATE", 110, 170, 38, IVORY, "black")
    bigtxt(base, "4.00%", 110, 220, 170, HONEY, g, STARTS[i] + 0.2)
    tv = at_word(i, "But the vote")
    if g >= tv - 0.1:
        d = ImageDraw.Draw(base); label(base, "THE VOTE", 1090, 200, 38, IVORY, "black")
        for k in range(9):
            p = eo(prog(g, tv + k * 0.12, 0.3)); col = HONEY if k < 5 else RED
            x = 1100 + (k % 5) * 140; y = 280 + (k // 5) * 170; r = 52 * p
            if p > 0: d.ellipse([x + 52 - r, y + 52 - r, x + 52 + r, y + 52 + r], fill=col, outline=WHITE, width=4)
        label(base, "5 HOLD", 1100, 640, 44, HONEY, "black"); label(base, "4 HIKE", 1420, 640, 44, RED, "black") if g >= tv + 1.0 else None
    overlays(base, g, i, src="BANK OF ENGLAND MONETARY POLICY SUMMARY · DEC 17, 2026", cred=PH["boe"][1], cap_y=CAPY)
    return base
def sc13(g):
    i = 13; t2 = cap(i, 1)[0]
    if g < t2 - 0.05:
        base = fade_bg("boj", g, i, dark=0.6, blur=2, fy=0.45)
        label(base, "BANK OF JAPAN · POLICY RATE", 110, 170, 38, IVORY, "black")
        counter(base, 100, 230, g, STARTS[i] + 0.6, 1.25, 1.50, dec=2, size=220, suffix="%", dur=0.8, col0=IVORY, col1=RED)
        pill(base, "VOTE 7–2 · EFFECTIVE DEC 21", 112, 500, at_word(i, "by a seven"), g, bg=RED, fg=WHITE, size=40)
        overlays(base, g, i, src="BANK OF JAPAN STATEMENT · DEC 18, 2026", cred=PH["boj"][1], cap_y=CAPY)
        return base
    base = fade_bg("eccles", g, i, dark=0.66, blur=4, fy=0.4)
    wa = cutout("warsh", 900, fade=260); s = lerp(1.0, 1.04, eio(clamp((g - t2) / 4)))
    im = scaled(wa, s); rim_paste(base, im, (1500 - im.width / 2, H - im.height + 30), col=(140, 180, 255), a=0.5)
    label(base, "FEDERAL RESERVE · DEC 9", 110, 200, 38, IVORY, "black")
    counter(base, 100, 260, g, t2 + 0.2, 4.00, 4.25, dec=2, size=200, suffix="%", dur=0.6, col0=IVORY, col1=RED)
    pill(base, "RANGE 4.00–4.25% · CHAIR KEVIN WARSH", 112, 510, t2 + 0.6, g, bg=HONEY, fg=INK, size=36)
    overlays(base, g, i, src="FEDERAL RESERVE · FOMC STATEMENT DEC 9, 2026", cred=CRED["warsh"] + " · " + PH["eccles"][1], cap_y=CAPY, cap_w=900)
    return base
def sc14(g):
    i = 14; base = navy(g)
    label(base, "PRODUCER PRICES · FINAL DEMAND · NOVEMBER", 110, 185, 38, IVORY, "black")
    for k, (lab, v, col, t0) in enumerate([("MONTH", "−0.1%", GREEN, at_word(i, "dipped")), ("VS A YEAR AGO", "+5.7%", RED, at_word(i, "but they're"))]):
        card = ledger(760, 420, col); d = ImageDraw.Draw(card); d.text((40, 40), lab, font=font("black", 48), fill=IVORY); d.text((40, 140), v, font=font("black", 200), fill=col)
        pop_in(base, card, 110 + k * 880, 260, g, t0 - 0.1)
    overlays(base, g, i, src="BUREAU OF LABOR STATISTICS · PPI, DEC 15, 2026", cap_y=CAPY)
    return base
def sc15(g):
    i = 15; base = fade_bg("market", g, i, dark=0.7, blur=5)
    t2 = cap(i, 1)[0]
    label(base, "INITIAL JOBLESS CLAIMS · WEEK ENDING DEC 12", 110, 180, 38, IVORY, "black")
    if g >= t2 - 0.1:
        counter(base, 100, 250, g, at_word(i, "one hundred eighty-one") - 0.2, 195, 181, dec=0, size=260, suffix="K", dur=0.9, col0=IVORY, col1=HONEY)
        pill(base, "PREVIOUS WEEK: 195K", 112, 560, t2 + 0.4, g, bg=(30, 36, 52), fg=IVORY, size=36)
        pill(base, "CNBC: TIES LOWEST SINCE 1969", 112, 640, at_word(i, "CNBC"), g, bg=HONEY, fg=INK, size=44)
    overlays(base, g, i, src="US DEPARTMENT OF LABOR · DEC 17, 2026 · CNBC", cred=PH["market"][1], cap_y=CAPY)
    return base
TNXS = ser("TNX", "2026-09-01", "2026-12-18")
def sc16(g):
    i = 16; base = navy(g); t2 = cap(i, 1)[0]
    ch = LChart("tnx", TNXS, box=(150, 230, 1300, 730), yr=(5.12, 4.15), yticks=[4.25, 4.5, 4.75, 5.0], yfmt=lambda v: f"{v:.2f}%", xlab=[("SEP", "2026-09-01"), ("OCT", "2026-10-01"), ("NOV", "2026-11-02"), ("DEC", "2026-12-01")])
    lay, P = ch.render(g, S0(i) + 0.1, 1.8, col=RED, fill_from=4.15)
    y5 = ch.y(5.0); d = ImageDraw.Draw(lay); x = 240
    while x < 1290: d.line([(x, y5), (min(1290, x + 20), y5)], fill=HONEY + (210,), width=3); x += 40
    dot_label(lay, ch.pt("2026-12-18"), "4.98%", RED, dx=-60, dy=50, size=34, g=g, t0=at_word(i, "four point nine eight"))
    if g >= t2: dot_label(lay, ch.pt("2026-12-08"), "DEC 8 · 5.00%", HONEY, dx=-260, dy=-60, g=g, t0=t2)
    base = compose(base, lay)
    label(base, "10-YEAR TREASURY YIELD", 140, 185, 30, MUTED, "black")
    if g >= at_word(i, "And oil"):
        card = ledger(470, 330, HONEY); dd = ImageDraw.Draw(card); dd.text((30, 26), "OIL · WTI", font=font("black", 44), fill=IVORY)
        dd.text((30, 96), "$80.97", font=font("black", 104), fill=HONEY); dd.text((32, 230), pct(wk("WTI")) + " THIS WEEK", font=font("black", 40), fill=RED)
        pop_in(base, card, 1380, 260, g, at_word(i, "And oil"))
    overlays(base, g, i, src="YAHOO FINANCE · ^TNX · CL=F", cap_y=CAPY)
    return base
def sc17(g):
    i = 17; base = navy(g); t1 = cap(i, 1)[0]; t2 = cap(i, 2)[0]
    if g < t2 - 0.05:
        for k, (a, b, col) in enumerate([("10-YEAR TREASURY", "~5%", GREEN), ("STOCKS", "?", HONEY)]):
            card = ledger(620, 380, col); d = ImageDraw.Draw(card); d.text((40, 36), a, font=font("black", 50), fill=IVORY)
            d.text((40, 130), b, font=font("black", 170), fill=col)
            d.text((42, 322), "NO RISK, HELD TO MATURITY" if k == 0 else "HAVE TO BEAT THAT", font=font("xbold", 28), fill=MUTED)
            pop_in(base, card, 230 + k * 840, 230, g, t1 + k * 0.8)
        if g >= t1 + 0.8: label(base, "VS", 960, 400, 80, IVORY, "black", "ma")
    else:
        S1_ = ser("SPX", "2026-12-11", "2026-12-18"); S2_ = ser("TNX", "2026-12-11", "2026-12-18")
        n = len(S1_); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); p = eio(prog(g, t2 + 0.1, 1.4)); k = max(2, int(n * p + 0.99))
        for S_, col, y0, y1, lab in ((S1_, BLUE, 260, 700, "S&P 500"), (S2_, RED, 260, 700, "10-YEAR YIELD")):
            vs = [v for _, v in S_]; lo, hi = min(vs), max(vs)
            P = [(260 + 1400 * j / (n - 1), y1 - (y1 - y0) * (v - lo) / (hi - lo)) for j, v in enumerate(vs)][:k]
            draw_line(lay, P, col, w=8)
            if p >= 1: tg = pill_img(lab, col, INK if col == BLUE else WHITE, size=30); alpha_paste(lay, tg, (P[-1][0] - tg.width + 20, P[-1][1] + (24 if col == BLUE else -tg.height - 24)))
        base = compose(base, lay)
        label(base, "DEC 11 → DEC 18 · BOTH UP", 260, 170, 40, IVORY, "black")
        if g >= at_word(i, "That's the part"): pill(base, "THE PART I DON'T TRUST YET", 260, 730, at_word(i, "That's the part"), g, bg=RED, fg=WHITE, size=44)
    overlays(base, g, i, src="YAHOO FINANCE" if g >= t2 else None, cap_y=CAPY)
    return base

# ================= CH3 WHO MOVED =================
MOVERS = [("CRWV", "COREWEAVE"), ("ANT", "ANTHROPIC"), ("ORCL", "ORACLE"), ("NVDA", "NVIDIA"), ("MU", "MICRON"), ("NKE", "NIKE"), ("LEN", "LENNAR")]
def sc18(g):
    i = 18; base = navy(g)
    label(base, "BIGGEST MOVES WE COVER · WEEK OF DEC 14–18", 110, 175, 36, IVORY, "black")
    zero = 760; sc_ = 20
    for k, (s, n) in enumerate(MOVERS):
        v = wk(s); y = 220 + k * 82; p = eo(prog(g, S0(i) + 0.15 + k * 0.1, 0.6))
        if p <= 0: continue
        alpha_paste(base, logo(s, 64), (110, y - 4), min(1, p * 3)); label(base, n, 200, y + 8, 38, IVORY, "black")
        col = GREEN if v >= 0 else RED; w = abs(v) * sc_ * p
        sl = slab_h(w, 50, col); x = zero if v >= 0 else zero - w
        paste_with_shadow(base, sl, (zero + 200 if v >= 0 else zero + 200 - w - 12, y), blur=8, off=(0, 5), op=0.4)
        label(base, pct(v), (zero + 200 + w + 26) if v >= 0 else (zero + 230), y + 2, 44, col, "black")
    overlays(base, g, i, src="YAHOO FINANCE · FRI → FRI CLOSE", cap_y=CAPY)
    return base
NVW = ser("NVDA", "2026-11-30", "2026-12-18")
NVO = ser("NVDA", "2026-10-01", "2026-12-18")
def sc19(g):
    i = 19; t2 = cap(i, 4)[0]
    if g < t2 - 0.05:
        base = navy(g); tb = cap(i, 2)[0]
        ch = LChart("nvo", NVO, box=(150, 230, 1800, 730), yr=(255, 105), yticks=[120, 160, 200, 240], yfmt=lambda v: f"${v:.0f}",
                    xlab=[("OCT 6", "2026-10-06"), ("NOV 2", "2026-11-02"), ("DEC 1", "2026-12-01"), ("DEC 15", "2026-12-15")])
        lay = ch.static().copy(); k15 = ch.j("2026-12-15"); n = ch.n
        pa = eio(prog(g, S0(i) + 0.2, max(1.0, at_word(i, "one nineteen") - S0(i) - 0.2)))
        PA = ch.pts(n)[:max(2, int(1 + k15 * pa + 0.999))]
        draw_line(lay, PA, RED, w=7)
        pb = eio(prog(g, at_word(i, "Wednesday") - 0.1, at_word(i, "to one forty-one") - at_word(i, "Wednesday") + 0.3))
        if pb > 0:
            PB = ch.pts(n)[k15:]; m = max(2, int(1 + (len(PB) - 1) * pb + 0.999)); draw_line(lay, PB[:m], GREEN, w=8)
        dot_label(lay, ch.pt("2026-10-06"), "RECORD $239.24 · OCT 6", HONEY, dx=210, dy=-40, g=g, t0=at_word(i, "record") - 0.1)
        dot_label(lay, ch.pt("2026-12-15"), "DEC 15 · $119.22", RED, dx=-230, dy=50, g=g, t0=at_word(i, "one nineteen"))
        if g >= at_word(i, "Wednesday") - 0.2:
            box = ledger(520, 250, GREEN); d = ImageDraw.Draw(box)
            for r, (w_, tx, wd) in enumerate([("WED", "+3.4%", "Wednesday"), ("THU", "+11.8%", "Thursday"), ("FRI", "+2.5%  $141.22", "Friday")]):
                if g >= at_word(i, wd) - 0.05:
                    d.text((30, 30 + r * 68), w_, font=font("black", 40), fill=IVORY); d.text((130, 30 + r * 68), tx, font=font("black", 40), fill=GREEN)
            alpha_paste(lay, box, (1270, 250))
        base = compose(base, lay); label(base, "NVIDIA · DAILY CLOSE", 140, 185, 30, MUTED, "black")
        if cap(i, 1)[0] - 0.1 <= g < tb - 0.1:
            slam(base, stamp_img("−50%", "$2.9 TRILLION · 70 DAYS", RED, size=150), 560, 590, g, cap(i, 1)[0] - 0.05, rot=-4)
        if g >= cap(i, 3)[0] - 0.1:
            slam(base, stamp_img("+18%", "OFF THE LOW · 3 DAYS", GREEN, size=150), 560, 590, g, cap(i, 3)[0] - 0.05, rot=-4)
        overlays(base, g, i, src="YAHOO FINANCE · NVDA DAILY CLOSES · NVIDIA 10-Q (SHARE COUNT)", cap_y=CAPY)
        return base
    base = fade_bg("capitol", g, i, dark=0.6, blur=4, fy=0.4)
    lu = cutout("lutnick", 960, fade=260); s = lerp(1.0, 1.04, eio(clamp((g - t2) / 6)))
    im = scaled(lu, s); rim_paste(base, im, (1480 - im.width / 2, H - im.height + 40), col=(150, 190, 255), a=0.5)
    alpha_paste(base, grad_mask(800, 1080, 0.0, 0.85), (0, 0))
    label(base, "SENATE BANKING COMMITTEE · DEC 17", 110, 190, 36, HONEY, "black")
    bigtxt(base, "3+ HOURS", 100, 240, 150, IVORY, g, at_word(i, "more than three hours"))
    pill(base, "ON NVIDIA CHIPS SMUGGLED INTO CHINA", 112, 460, at_word(i, "answering"), g, bg=RED, fg=WHITE, size=38)
    overlays(base, g, i, src="YAHOO FINANCE · CNBC · DEC 17", cred=CRED["lutnick"] + " · " + PH["capitol"][1], cap_y=CAPY, cap_w=900)
    return base
def sc20(g):
    i = 20; base = fade_bg("capitol", g, i, dark=0.75, blur=8, fy=0.4, left=False); t2 = cap(i, 1)[0]
    lu = cutout("lutnick", 820, fade=240); rim_paste(base, lu, (1640 - lu.width / 2, H - lu.height + 40), col=(150, 190, 255), a=0.4)
    pop_in(base, quote_card("HOWARD LUTNICK · SENATE HEARING", "Smuggling is \u201ccertain.\u201d Enforcement is like \u201cwhack-a-mole.\u201d", "As reported by Yahoo Finance, Dec 17, 2026", w=980, accent=HONEY), 110, 170, g, STARTS[i] + 0.1, rot=-1.2)
    if g >= t2:
        nc = news_card("YAHOO FINANCE", "Dec 17, 2026", "Anthropic in talks to buy about $17 billion of Nvidia chips", accent=GREEN, kind="REPORT", w=980)
        pop_in(base, nc, 110, 500 if nc.height < 300 else 470, g, at_word(i, "Yahoo Finance also") , rot=1.0)
    overlays(base, g, i, src="YAHOO FINANCE LIVE BLOG · DEC 17", cred=CRED["lutnick"], cap_y=CAPY, cap_w=900)
    return base
def sc21(g):
    i = 21; base = fade_bg("nvda", g, i, dark=0.66, blur=4, fy=0.5)
    hu = cutout("huang", 960, fade=280, lfade=160); rim_paste(base, hu, (1560 - hu.width / 2, H - hu.height + 40), col=(150, 220, 120), a=0.45)
    alpha_paste(base, grad_mask(800, 1080, 0.0, 0.85), (0, 0))
    pop_in(base, quote_card("NVIDIA BOARD · LETTER TO SEN. CORY BOOKER", "The board had \u201cno other choice\u201d but to reinstate Jensen Huang as CEO.", "As reported by Yahoo Finance, Dec 18, 2026", w=980, accent=GREEN), 110, 200, g, at_word(i, "In a letter") - 0.1, rot=-1)
    overlays(base, g, i, src="YAHOO FINANCE · DEC 18", cred=CRED["huang"] + " · " + PH["nvda"][1], cap_y=CAPY, cap_w=900)
    return base
NVR = ser("NVDA", "2026-09-01", "2026-12-18")
def sc22(g):
    i = 22; base = navy(g)
    ch = LChart("nvr", NVR, box=(150, 230, 1800, 730), yticks=[120, 160, 200, 240], yfmt=lambda v: f"${v:.0f}", xlab=[("SEP", "2026-09-01"), ("OCT", "2026-10-01"), ("NOV", "2026-11-02"), ("DEC", "2026-12-01")])
    lay, P = ch.render(g, S0(i) + 0.1, 1.5, col=GREEN, fill_from=100)
    xr, yr = ch.pt("2026-10-06"); xe, ye = ch.pt("2026-12-18"); d = ImageDraw.Draw(lay); x = 240
    while x < 1790: d.line([(x, yr), (min(1790, x + 20), yr)], fill=HONEY + (200,), width=3); x += 40
    dot_label(lay, (xr, yr), "RECORD $239.24 · OCT 6", HONEY, dx=160, dy=-70, g=g, t0=S0(i) + 0.8)
    p = eo(prog(g, at_word(i, "forty-one percent") - 0.3, 0.5))
    if p > 0: d.line([(xe + 30, yr), (xe + 30, yr + (ye - yr) * p)], fill=RED + (255,), width=6)
    if p >= 1: dot_label(lay, (xe, ye), "$141.22 · −41%", RED, dx=-170, dy=40, size=34)
    base = compose(base, lay); label(base, "NVIDIA · DAILY CLOSE", 140, 185, 30, MUTED, "black")
    pill(base, "WON BACK 18% OF THE DROP", 230, 600, at_word(i, "won back") - 0.05, g, bg=HONEY, fg=INK, size=36)
    overlays(base, g, i, src="YAHOO FINANCE · NVDA", cap_y=CAPY)
    return base
def sc23(g):
    i = 23; base = fade_bg("micron", g, i, dark=0.72, blur=6, left=False); t2 = cap(i, 1)[0]; t3 = cap(i, 2)[0]
    label(base, "MICRON · QUARTERLY REVENUE ($ BILLIONS)", 110, 180, 36, IVORY, "black")
    bars = [("YEAR AGO", 13.643, MUTED, False, at_word(i, "up from") - 0.2), ("PRIOR QTR", 54.229, BLUE, False, t2 + 0.4), ("FQ1 · NOW", 63.613, GREEN, False, at_word(i, "sixty-three")), ("FQ2 GUIDE", 68.0, HONEY, True, at_word(i, "Next quarter"))]
    for k, (lab, v, col, ghost, t0) in enumerate(bars):
        p = eo(prog(g, t0, 0.7))
        if p <= 0: continue
        h = 480 * v / 70 * p; x = 170 + k * 300; yb = 760
        if ghost:
            im = Image.new("RGBA", (180, int(max(2, h))), (0, 0, 0, 0)); ImageDraw.Draw(im).rectangle([0, 0, 179, int(h) - 1], outline=col + (230,), width=5); alpha_paste(base, im, (x, yb - h))
        else: paste_with_shadow(base, slab_v(180, h, col), (x, yb - h - 16), blur=14, off=(0, 8), op=0.5)
        label(base, f"${v:.1f}B", x + 90, yb - h - 74, 46, col if col != MUTED else IVORY, "black", "ma"); label(base, lab, x + 90, yb + 16, 28, MUTED, "xbold", "ma")
    if g >= t3 - 0.1: slam(base, stamp_img("−6.2%", "MICRON STOCK · FRI DEC 18", RED, size=130), 1530, 430, g, t3 - 0.05, rot=-5)
    overlays(base, g, i, src="MICRON 8-K, DEC 17, 2026 · YAHOO FINANCE", cred=PH["micron"][1], cap_y=CAPY)
    return base
def sc24(g):
    i = 24; base = navy(g); t0 = STARTS[i]
    bigtxt(base, "THE LESSON", 110, 140, 90, HONEY, g, t0)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for k, (lab, y, col, ta) in enumerate([("THE FORECAST", 650, MUTED, at_word(i, "not just the forecast")), ("THE RESULT", 520, GREEN, at_word(i, "good news")), ("THE HOPE", 360, RED, at_word(i, "beat the hope"))]):
        p = eo(prog(g, ta - 0.2, 0.5))
        if p <= 0: continue
        x1 = 260 + 1300 * p; d.line([(260, y), (x1, y)], fill=col + (255,), width=8)
        tg = pill_img(lab, col, INK if col != RED else WHITE, size=36); alpha_paste(lay, tg, (x1 - tg.width, y - tg.height - 14))
    base = compose(base, lay)
    overlays(base, g, i, cap_y=CAPY)
    return base
def sc25(g):
    i = 25; base = fade_bg("oraclehq", g, i, dark=0.66, blur=4, fy=0.45); t2 = cap(i, 1)[0]
    pop_in(base, tile("CLOUD INFRASTRUCTURE", "+146%", GREEN, "$10.0B · FISCAL Q2 2027", w=720, h=280, sym="ORCL"), 110, 180, g, STARTS[i] + 0.3)
    if g >= t2:
        pop_in(base, tile("BACKLOG (RPO)", "$638B", HONEY, "UP $115B FROM A YEAR AGO", w=560, h=280), 110, 500, g, t2)
        pop_in(base, tile("STOCK · WEEK", pct(wk("ORCL")), GREEN, "$97.18 → $120.46", w=560, h=280), 720, 500, g, at_word(i, "The stock gained"))
    overlays(base, g, i, src="ORACLE 8-K, DEC 14, 2026 · YAHOO FINANCE", cred=PH["oraclehq"][1], cap_y=CAPY, cap_w=1300)
    return base
def sc26(g):
    i = 26; base = fade_bg("nasdaq", g, i, dark=0.66, blur=4, fy=0.3); t2 = cap(i, 1)[0]
    c1 = tile("ANTHROPIC", pct(wk("ANT")), GREEN, "JOINS NASDAQ 100 · MON DEC 21", w=760, h=280, sym="ANT"); pop_in(base, c1, 110, 200, g, STARTS[i] + 0.2)
    if g >= t2 - 0.1:
        c2 = tile("COREWEAVE", pct(wk("CRWV")), GREEN, "LEAVES NASDAQ 100 · MON DEC 21", w=760, h=280, sym="CRWV"); pop_in(base, c2, 990, 200, g, t2)
        pill(base, "ON ITS WAY OUT", 1010, 500, at_word(i, "rallied"), g, bg=RED, fg=WHITE, size=40)
    pill(base, "IN", 130, 500, STARTS[i] + 0.8, g, bg=GREEN, fg=INK, size=40)
    overlays(base, g, i, src="NASDAQ RECONSTITUTION NOTICE, DEC 11 · YAHOO FINANCE", cred=PH["nasdaq"][1], cap_y=CAPY)
    return base
LENS = ser("LEN", "2026-11-30", "2026-12-18")
def sc27(g):
    i = 27; t2 = cap(i, 1)[0]; t3 = cap(i, 2)[0]; t4 = cap(i, 3)[0]
    if g < t4 - 0.05:
        base = navy(g)
        ch = LChart("len", LENS, box=(150, 240, 1150, 730), yticks=[65, 70, 75], yfmt=lambda v: f"${v:.0f}", xlab=[("DEC 1", "2026-12-01"), ("DEC 11", "2026-12-11"), ("DEC 18", "2026-12-18")])
        lay, P = ch.render(g, t2 - 0.1, 1.4, col=RED, fill_from=60)
        if g >= t2 + 1.0: dot_label(lay, ch.pt("2026-12-18"), "LENNAR · WEEK −15.7%", RED, dx=-200, dy=40, size=32)
        base = compose(base, lay); label(base, "LENNAR · DAILY CLOSE", 140, 190, 30, MUTED, "black")
        if g >= t3 - 0.1:
            card = ledger(560, 340, RED); d = ImageDraw.Draw(card); d.text((32, 30), "HOUSING STARTS", font=font("black", 44), fill=IVORY)
            d.text((32, 100), "−7.1%", font=font("black", 130), fill=RED); d.text((34, 270), "NOVEMBER · 1.19M ANNUAL RATE", font=font("xbold", 26), fill=MUTED)
            pop_in(base, card, 1260, 250, g, t3)
        overlays(base, g, i, src="YAHOO FINANCE · CNBC (CENSUS DATA, DEC 17)", cap_y=CAPY)
        return base
    base = fade_bg("market", g, i, dark=0.62, blur=3)
    pop_in(base, tile("NIKE · FRIDAY", "−6.5%", RED, "REVENUE −11% · REPORTED DEC 17", w=760, h=290, sym="NKE"), 110, 220, g, t4)
    overlays(base, g, i, src="YAHOO FINANCE · DEC 18", cred=PH["market"][1], cap_y=CAPY)
    return base
def sc28(g):
    i = 28; base = navy(g); t0 = STARTS[i]
    for k, (hd, items, col, t) in enumerate([("BOUNCING", [("CHIPS (SMH)", pct(wk("SMH"))), ("NVIDIA", pct(wk("NVDA"))), ("ORACLE", pct(wk("ORCL")))], GREEN, at_word(i, "Chips and")),
                                              ("STRUGGLING", [("LENNAR", pct(wk("LEN"))), ("NIKE", pct(wk("NKE"))), ("HOUSING STARTS", "−7.1%")], RED, at_word(i, "Housing and"))]):
        card = ledger(800, 560, col); d = ImageDraw.Draw(card); d.text((40, 30), hd, font=font("black", 72), fill=col)
        for j, (a, b) in enumerate(items):
            d.text((40, 160 + j * 120), a, font=font("black", 46), fill=IVORY); d.text((760, 160 + j * 120), b, font=font("black", 52), fill=col, anchor="ra")
        card_swing(base, card, 520 + k * 880, 470, g, t - 0.15, dur=0.55, from_angle=-70 if k == 0 else 70, tilt=0)
    overlays(base, g, i, src="YAHOO FINANCE · WEEK OF DEC 14–18", cap_y=CAPY)
    return base

# ================= CH4 THE WEEK AHEAD =================
DAYS = [("MON", "DEC 21", "FULL DAY"), ("TUE", "DEC 22", "FULL DAY"), ("WED", "DEC 23", "FULL DAY"), ("THU", "DEC 24", "CLOSES 1 PM ET"), ("FRI", "DEC 25", "CLOSED")]
def week_strip(base, g, active, t0, y=150, sub=True):
    w = 330; gap = 22; x0 = (W - (5 * w + 4 * gap)) / 2
    for k, (a, b, c) in enumerate(DAYS):
        p = eo(prog(g, t0 + k * 0.08, 0.4))
        if p <= 0: continue
        on = (k == active); col = HONEY if on else ((90, 40, 40) if k == 4 else (30, 38, 58))
        card = rrect(w, 150, 18, col + (245,)); d = ImageDraw.Draw(card)
        d.text((24, 16), a, font=font("black", 56), fill=INK if on else IVORY); d.text((w - 24, 30), b, font=font("xbold", 30), fill=INK if on else MUTED, anchor="ra")
        if sub: d.text((24, 98), c, font=font("xbold", 26), fill=INK if on else (RED if k >= 3 else MUTED))
        paste_with_shadow(base, card, (x0 + k * (w + gap), y + lerp(-40, 0, p) - (12 if on else 0)), alpha=min(1, p * 3), blur=14, off=(0, 8), op=0.5)
def agenda(base, g, rows, y0=380):
    for k, (tm, what, col, t0) in enumerate(rows):
        p = eo(prog(g, t0, 0.35))
        if p <= 0: continue
        card = rrect(1700, 96, 16, (19, 25, 40, 240)); d = ImageDraw.Draw(card)
        d.rounded_rectangle([0, 0, 300, 95], 16, fill=col); d.text((150, 48), tm, font=font("black", 40 if len(tm) < 9 else 32), fill=INK, anchor="mm")
        d.text((340, 22), what, font=font("black", 46), fill=IVORY)
        paste_with_shadow(base, card, (110 + lerp(60, 0, p), y0 + k * 116), alpha=min(1, p * 3), blur=12, off=(0, 6), op=0.5)
def sc29(g):
    i = 29; base = fade_bg("tree", g, i, dark=0.72, blur=6, fy=0.3, left=False)
    week_strip(base, g, -1, STARTS[i] + 0.1, y=200)
    bigtxt(base, "3½ TRADING DAYS", W / 2, 440, 130, HONEY, g, at_word(i, "three and a half") - 0.1, ha="center")
    overlays(base, g, i, src="NYSE HOLIDAY CALENDAR", cred=PH["tree"][1], cap_y=CAPY)
    return base
NDX_IN = ["ANT", "GM", "HLT", "KMB", "MDLN"]; NDX_OUT = ["CRWV", "ALNY", "DXCM", "MCHP", "ODFL"]
def sc30(g):
    i = 30; base = navy(g); week_strip(base, g, 0, S0(i), sub=False); t2 = cap(i, 1)[0]
    label(base, "NASDAQ 100 · CHANGES EFFECTIVE BEFORE THE OPEN", 110, 340, 34, IVORY, "black")
    pill(base, "IN", 110, 410, STARTS[i] + 1.2, g, bg=GREEN, fg=INK, size=46)
    for k, s in enumerate(NDX_IN): pop_in(base, logo(s, 130), 260 + k * 170, 400, g, at_word(i, "Anthropic") + k * 0.3)
    if g >= t2 - 0.1:
        pill(base, "OUT", 110, 600, t2 - 0.1, g, bg=RED, fg=WHITE, size=46)
        for k, s in enumerate(NDX_OUT): pop_in(base, logo(s, 130), 260 + k * 170, 590, g, t2 + k * 0.3)
    overlays(base, g, i, src="NASDAQ ANNUAL RECONSTITUTION, DEC 11, 2026", cap_y=CAPY)
    return base
def sc31(g):
    i = 31; base = navy(g); week_strip(base, g, 1, S0(i), sub=False)
    agenda(base, g, [("10:00 ET", "CONSUMER CONFIDENCE · CONFERENCE BOARD", BLUE, at_word(i, "consumer confidence") - 0.1),
                     ("BEFORE OPEN", "PAYCHEX EARNINGS", HONEY, at_word(i, "Paychex")), ("AFTER CLOSE", "KB HOME EARNINGS · HOUSING TEST", RED, at_word(i, "KB Home"))])
    overlays(base, g, i, src="CONFERENCE BOARD · COMPANY CALENDARS", cap_y=CAPY)
    return base
def sc32(g):
    i = 32; base = navy(g); week_strip(base, g, 2, S0(i), sub=False)
    agenda(base, g, [("8:30 ET", "Q3 GDP · THIRD ESTIMATE", HONEY, at_word(i, "Third-quarter")),
                     ("8:30 ET", "NOV INCOME & SPENDING · PCE INFLATION", HONEY, at_word(i, "November income")),
                     ("8:30 ET", "DURABLE GOODS ORDERS · NOV", HONEY, at_word(i, "durable goods")),
                     ("10:00 ET", "NEW HOME SALES · NOV", BLUE, at_word(i, "new home sales"))], y0=360)
    overlays(base, g, i, src="BEA · CENSUS BUREAU RELEASE SCHEDULES", cap_y=CAPY)
    return base
def gauge_img(val, mx=0.5, size=560):
    im = Image.new("RGBA", (size, size // 2 + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = (size / 2, size / 2); r = size / 2 - 20
    for k in range(60):
        a0 = 180 + 180 * k / 60; a1 = 180 + 180 * (k + 1) / 60; col = mix(GREEN, RED, k / 59)
        d.arc([c[0] - r, c[1] - r, c[0] + r, c[1] + r], a0, a1 + 0.5, fill=col, width=46)
    a = math.radians(180 + 180 * clamp(val / mx)); d.line([c, (c[0] + (r - 40) * math.cos(a), c[1] + (r - 40) * math.sin(a))], fill=WHITE, width=10)
    d.ellipse([c[0] - 22, c[1] - 22, c[0] + 22, c[1] + 22], fill=WHITE)
    d.text((10, c[1] + 16), "0.0%", font=font("xbold", 26), fill=MUTED); d.text((size - 10, c[1] + 16), f"{mx:.1f}%", font=font("xbold", 26), fill=MUTED, anchor="ra")
    return im
def sc33(g):
    i = 33; base = navy(g); t2 = cap(i, 1)[0]
    label(base, "CORE PCE · NOVEMBER · MONTH OVER MONTH", 110, 185, 36, IVORY, "black")
    v = 0.2 * eo(prog(g, at_word(i, "two tenths") - 0.2, 1.0)); gi = gauge_img(v); alpha_paste(base, gi, (180, 260))
    label(base, f"+{v:.1f}%", 460, 600, 90, HONEY, "black", "ma"); label(base, "OXFORD ECONOMICS FORECAST", 460, 710, 28, MUTED, "xbold", "ma")
    if g >= t2 - 0.1:
        card = ledger(820, 420, RED); d = ImageDraw.Draw(card)
        d.text((40, 36), "IF IT RUNS HOT", font=font("black", 56), fill=RED); d.text((40, 130), "Backs the 2 hikes the Fed", font=font("xbold", 44), fill=IVORY)
        d.text((40, 190), "penciled in for 2027", font=font("xbold", 44), fill=IVORY); d.text((40, 300), "FED PROJECTIONS · DEC 9", font=font("semi", 28), fill=MUTED)
        pop_in(base, card, 980, 240, g, t2)
    overlays(base, g, i, src="NEWSQUAWK (OXFORD ECONOMICS) · FED SEP, DEC 9", cap_y=CAPY)
    return base
def sc34(g):
    i = 34; base = fade_bg("tree", g, i, dark=0.6, blur=3, fy=0.35)
    week_strip(base, g, 3 if g < at_word(i, "Friday, Christmas") else 4, S0(i), y=170)
    pop_in(base, tile("THU · CHRISTMAS EVE", "1 PM ET", HONEY, "STOCKS CLOSE EARLY · BONDS 2 PM", w=640, h=280), 220, 400, g, at_word(i, "stocks close early") - 0.3)
    pop_in(base, tile("FRI · CHRISTMAS", "CLOSED", RED, "STOCKS AND BONDS", w=640, h=280), 1060, 400, g, at_word(i, "Friday, Christmas"))
    overlays(base, g, i, src="NYSE · SIFMA HOLIDAY SCHEDULES", cred=PH["tree"][1], cap_y=CAPY)
    return base
def sc35(g):
    i = 35; base = fade_bg("tree", g, i, dark=0.7, blur=5, fy=0.35, left=False); t2 = cap(i, 1)[0]
    label(base, "SANTA CLAUS WINDOW", 110, 180, 40, HONEY, "black")
    days = ["DEC 24", "DEC 28", "DEC 29", "DEC 30", "DEC 31", "JAN 4", "JAN 5"]
    for k, dd in enumerate(days):
        p = eo(prog(g, STARTS[i] + 0.6 + k * 0.15, 0.3))
        if p <= 0: continue
        card = rrect(220, 110, 16, ((40, 70, 50) if k < 5 else (40, 50, 80)) + (240,)); dr = ImageDraw.Draw(card)
        dr.text((110, 55), dd, font=font("black", 40), fill=IVORY, anchor="mm")
        alpha_paste(base, card, (110 + k * 245, 240 + lerp(30, 0, p)), min(1, p * 3))
    label(base, "LAST 5 TRADING DAYS", 110 + 2 * 245 + 110, 370, 26, MUTED, "xbold", "ma"); label(base, "FIRST 2 OF 2027", 110 + 5.5 * 245 + 110, 370, 26, MUTED, "xbold", "ma")
    if g >= t2 - 0.1:
        bigtxt(base, "76%", 110, 430, 200, GREEN, g, at_word(i, "seventy-six") - 0.2)
        label(base, "OF YEARS, S&P 500 UP IN THE WINDOW", 640, 500, 44, IVORY, "black"); label(base, "1950–2025 · OUR CALCULATION FROM DAILY CLOSES", 640, 570, 28, MUTED, "xbold")
    overlays(base, g, i, src="S&P 500 DAILY CLOSES 1950–2025 · OUR CALCULATION", cred=PH["tree"][1], cap_y=CAPY)
    return base
def sc36(g):
    i = 36; base = fade_bg("eccles", g, i, dark=0.66, blur=3)
    card = ledger(900, 360, MUTED); d = ImageDraw.Draw(card)
    d.text((40, 34), "FED CALENDAR · DEC 21–25", font=font("black", 44), fill=IVORY)
    d.text((40, 120), "NO SPEECHES", font=font("black", 110), fill=HONEY); d.text((42, 270), "SCHEDULED", font=font("black", 50), fill=IVORY)
    pop_in(base, card, 110, 220, g, STARTS[i] + 0.2, rot=-1)
    pill(base, "WEDNESDAY'S DATA HAS THE STAGE", 112, 640, at_word(i, "So Wednesday"), g, bg=HONEY, fg=INK, size=42)
    overlays(base, g, i, src="FEDERALRESERVE.GOV CALENDAR", cred=PH["eccles"][1], cap_y=CAPY)
    return base

# ================= CH5 MY PLAN + CLOSE =================
def sc37(g):
    i = 37; base = navy(g); t2 = cap(i, 1)[0]; t3 = cap(i, 2)[0]
    if g < t3 - 0.05:
        bigtxt(base, "NOT CHASING", 110, 150, 120, HONEY, g, STARTS[i] + 0.1)
        if g >= t2 - 0.1:
            for k, (a, b, col) in enumerate([("CORE PCE", "WED 8:30 ET", HONEY), ("10-YEAR YIELD", "NOW 4.98%", RED)]):
                card = ledger(760, 260, col); d = ImageDraw.Draw(card); d.text((40, 36), a, font=font("black", 70), fill=col); d.text((42, 150), b, font=font("black", 48), fill=IVORY)
                pop_in(base, card, 110 + k * 880, 400, g, at_word(i, "Core P C E" if k == 0 else "the ten-year") - 0.1)
    else:
        for k, (hd, l1, l2, col, t) in enumerate([("PROBLEM", "PCE RUNS HOT", "10-YEAR ABOVE 5%", RED, t3), ("ROOM TO RUN", "INFLATION COOLS", "YIELDS SLIP", GREEN, at_word(i, "If inflation cools"))]):
            card = ledger(800, 520, col); d = ImageDraw.Draw(card); d.text((40, 34), "IF", font=font("black", 50), fill=MUTED)
            d.text((40, 110), "+ " + l1, font=font("black", 52), fill=IVORY); d.text((40, 190), "+ " + l2, font=font("black", 52), fill=IVORY)
            d.text((40, 300), "= " + hd, font=font("black", 84), fill=col)
            card_swing(base, card, 520 + k * 880, 450, g, t - 0.1, dur=0.55, from_angle=-70 if k == 0 else 70, tilt=0)
    overlays(base, g, i, cap_y=CAPY)
    return base
def sc38(g):
    i = 38; base = fade_bg("wallst", g, i, dark=0.7, blur=5, z=(1.0, 1.05))
    for k, (s, col, x) in enumerate([("BOTTOM?", GREEN, 520), ("TRAP?", RED, 1400)]):
        card = ledger(700, 300, col); im = head3d_img(s, size=130, top=mix(col, (255, 255, 255), 0.3), bot=col, side=mix(col, (0, 0, 0), 0.6), depth=12)
        alpha_paste(card, im, ((700 - im.width) / 2, (300 - im.height) / 2))
        card_swing(base, card, x, 380, g, STARTS[i] + k * 0.6, dur=0.5, from_angle=-70 if k == 0 else 70, tilt=0)
    pill(base, "ONE WORD IN THE COMMENTS", W / 2, 600, at_word(i, "Tell me"), g, bg=HONEY, fg=INK, size=46, ha="center")
    pill(base, "NOT FINANCIAL ADVICE · EDUCATION ONLY", W / 2, 700, at_word(i, "This is not"), g, bg=IVORY, fg=INK, size=34, ha="center")
    overlays(base, g, i, cred=PH["wallst"][1], cap_y=CAPY)
    return base
def sc39(g):
    i = 39; base = fade_bg("nyse", g, i, dark=0.72, blur=6, fy=0.4, left=False)
    p = prog(g, STARTS[i], 0.3)
    wm = head3d_img("MARKET MIND", size=170, top=(255, 214, 90), bot=(255, 150, 20), side=(120, 60, 0), depth=16)
    paste_with_shadow(base, scaled(wm, lerp(1.2, 1, back(p))), (W / 2 - wm.width / 2, 330), alpha=min(1, p * 3))
    q = prog(g, STARTS[i] + 0.5, 0.3); sb = pill_img("SUBSCRIBE", GREEN, INK, size=64)
    if q > 0: paste_with_shadow(base, scaled(sb, lerp(0.6, 1, back(q))), (W / 2 - sb.width / 2, 600), alpha=min(1, q * 3))
    label(base, "A WEEKLY MARKET BREAKDOWN · EVERY SATURDAY", W / 2, 760, 34, IVORY, "black", "ma")
    overlays(base, g, i, caps=False, cred=PH["nyse"][1])
    return base

BODY = [globals()[f"sc{k}"] for k in range(40)]
