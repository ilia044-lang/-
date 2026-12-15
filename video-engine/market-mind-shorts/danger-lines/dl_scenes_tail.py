def spark(b, lvl, name, w, h, above=False, unit=""):
    lo = min(min(x["l"] for x in b), lvl); hi = max(max(x["h"] for x in b), lvl); pad = (hi - lo) * 0.08; lo -= pad; hi += pad
    im = rrect(w, h, 22, PANEL + (236,)); d = ImageDraw.Draw(im)
    Y = lambda v: (40 if h < 150 else 60) + (h - (52 if h < 150 else 78)) * (1 - (v - lo) / (hi - lo)); n = len(b); step = (w - 36) / n
    yd = Y(lvl); r0, r1 = ((40 if h < 150 else 60), yd) if above else (yd, h - 18)
    if r1 > r0: d.rectangle([18, r0, w - 18, r1], fill=RED + (40,))
    for i, x in enumerate(b):
        col = GREEN if x["c"] >= x["o"] else RED; xc = 18 + step * (i + 0.5)
        d.line([(xc, Y(x["h"])), (xc, Y(x["l"]))], fill=col, width=1)
        y0, y1 = sorted((Y(x["o"]), Y(x["c"]))); d.rectangle([xc - step * 0.32, y0, xc + step * 0.32, max(y1, y0 + 1)], fill=col)
    d.text((14, 8), name, font=font("black", 26 if h < 150 else 32), fill=WHITE)
    return im, yd

TILES = [("SPY", "SPY", SPY_LO1, False), ("QQQ", "QQQ", QQQ_LO1, False), ("BTC-USD", "BTC", BTC_LO, False),
         ("CL=F", "WTI", OIL_AUG, False), ("GC=F", "GOLD", GLD_LO1, False), ("^TNX", "10Y", TNX_LINE, True)]
def focal_chart(t, w=1000, h=560):
    """The cover's one focal element: the chart the close is about, with its red line glowing (A: cracked, price under it)."""
    sym, lvl, nm = ("QQQ", QQQ_FLOOR, "QQQ") if COVER_MODE == "B" else ("SPY", SPY_LO1, "SPY")
    key = ("focal", COVER_MODE)
    if key not in _c:
        b = bars(sym, "2026-11-12"); lo = min(min(x["l"] for x in b), lvl); hi = max(x["h"] for x in b); rg = hi - lo; lo -= rg * 0.1; hi += rg * 0.06
        im = rrect(w, h, 30, PANEL + (240,)); d = ImageDraw.Draw(im)
        ImageDraw.Draw(im).rounded_rectangle([0, 0, w - 1, h - 1], 30, outline=(48, 60, 88, 255), width=2)
        bx = (36, 90, w - 290, h - 130); n = len(b); step = bx[2] / n
        X = lambda i: bx[0] + step * (i + 0.5); Y = lambda v: bx[1] + bx[3] * (1 - (v - lo) / (hi - lo)); yd = Y(lvl)
        glow = Image.new("RGBA", im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
        if COVER_MODE == "A":                                   # cracked line: jagged gap right where price went through
            xc = X(n - 1); pts = []; x = bx[0]
            while x < bx[0] + bx[2] + 60:
                pts.append((x, yd + (math.sin(x * 0.9) * 5 if abs(x - xc) < 70 else 0))); x += 6
            for k_ in range(len(pts) - 1):
                if abs(pts[k_][0] - xc) > 16: gd.line([pts[k_], pts[k_ + 1]], fill=RED + (255,), width=34)
        else: gd.line([(bx[0], yd), (bx[0] + bx[2] + 60, yd)], fill=RED + (255,), width=34)
        gb = glow.filter(ImageFilter.GaussianBlur(16)); im.alpha_composite(gb); im.alpha_composite(gb)
        d = ImageDraw.Draw(im)
        for i, x in enumerate(b):
            col = GREEN if x["c"] >= x["o"] else RED; xc_ = X(i); bw = step * 0.66
            d.line([(xc_, Y(x["h"])), (xc_, Y(x["l"]))], fill=col, width=3)
            y0, y1 = sorted((Y(x["o"]), Y(x["c"]))); d.rectangle([xc_ - bw / 2, y0, xc_ + bw / 2, max(y1, y0 + 3)], fill=col)
        if COVER_MODE == "A":
            for k_ in range(len(pts) - 1):
                if abs(pts[k_][0] - X(n - 1)) > 16: d.line([pts[k_], pts[k_ + 1]], fill=RED, width=6)
        else:
            x = bx[0]
            while x < bx[0] + bx[2] + 60: d.line([(x, yd), (min(bx[0] + bx[2] + 60, x + 18), yd)], fill=RED, width=6); x += 30
        d.text((36, 26), f"{nm} · DAILY", font=font("black", 34), fill=WHITE)
        lp = pill_img(f"{fmt_p(lvl)}", RED, WHITE, size=34); im.alpha_composite(lp, (int(w - lp.width - 18), int(yd - lp.height / 2)))
        cl = last(sym); cp = pill_img(f"CLOSE {fmt_p(cl)}", GREEN if cl >= lvl else RED, INK if cl >= lvl else WHITE, size=34)
        im.alpha_composite(cp, (int(w - cp.width - 18), int(min(Y(cl), yd - 56) - cp.height / 2 if cl >= lvl else max(Y(cl), yd + 56) - cp.height / 2)))
        if COVER_MODE == "A":                                   # red arrow down at the break
            ax = X(n - 1) - 80; d.polygon([(ax - 34, yd + 40), (ax + 34, yd + 40), (ax, yd + 100)], fill=RED); d.rectangle([ax - 12, yd - 20, ax + 12, yd + 42], fill=RED)
        _c[key] = im
    return _c[key]

def sc0(t):        # hook = cover frame: one focal chart that matches the close + the 6 lines snapping in
    im = photo_bg(0, t)
    if COVER_SUB:
        sub = big_num(COVER_SUB, 150, RED); alpha_paste(im, sub, ((VW - sub.width) / 2, 420))
    fc = focal_chart(t); z = 1 + 0.025 * clamp(t / 3)
    f2 = scaled(fc, z); paste_with_shadow(im, f2, ((VW - f2.width) / 2, 600 - (f2.height - fc.height) / 2), blur=24, off=(0, 14), op=0.7)
    w, h = 158, 104
    for k, (sym, nm, lvl, ab) in enumerate(TILES):                   # 6 small charts: their red lines snap in one after another
        key = ("tile", k)
        if key not in _c: _c[key] = spark(bars(sym, "2026-10-20"), lvl, nm, w, h, ab)
        tile, yd = _c[key]; x = 33 + k * 172; y = 1190
        q = prog(t, 0.12 + 0.11 * k, 0.28); tl = tile.copy(); dd = ImageDraw.Draw(tl); wd = (w - 36) * (eo(q) if t > 0.01 else 1); xx = 18
        while xx < 18 + wd: dd.line([(xx, yd), (min(18 + wd, xx + 8), yd)], fill=RED, width=3); xx += 14
        t2 = scaled(tl, 1 + 0.08 * math.sin(math.pi * q) if t > 0.01 else 1)
        paste_with_shadow(im, t2, (x - (t2.width - w) / 2, y - (t2.height - h) / 2), blur=10, off=(0, 6), op=0.6)
    return im

def sc1(t):        # rates: 10-year yield, lower highs, the 5.10% line, the Dec 9 hike
    im = photo_bg(1, t); alpha_paste(im, panel(PW, PH), (PX, PY)); a = scene_start(1)
    alpha_paste(im, small("US 10-YEAR TREASURY YIELD · DAILY", 26, MUTED, "black"), (PX + 30, PY + 30))
    b = bars("^TNX", "2026-07-01"); ys = [x["c"] for x in b]; ds = [x["d"] for x in b]
    lo, hi = min(ys), max(max(x["h"] for x in b), TNX_LINE)
    tk = pill_img(f"10Y  {ys[-1]:.2f}%", (30, 38, 58), WHITE, size=30); alpha_paste(im, tk, (PX + PW - tk.width - 24, PY + 22))
    box = (PX + 40, PY + 120, PW - 170, PH - 200)
    pts = line_chart(im, None, ys, box, clamp((t - a + 0.3) / 1.3), BLUE, w=6, ymin=lo, ymax=hi, labels=False)
    d = ImageDraw.Draw(im); f = font("semi", 24)
    def Yv(v): return ymap(v, ys, box, lo, hi)
    for v in (4.6, 4.8, 5.0, 5.2, 5.4):
        if lo - 0.05 < v < hi + 0.05: d.text((box[0] + box[2] + 14, Yv(v) - 13), f"{v:.1f}%", font=f, fill=MUTED)
    for lbl, dd in (("JUL", "2026-07-01"), ("AUG", "2026-08-03"), ("SEP", "2026-09-01"), ("OCT", "2026-10-01"), ("NOV", "2026-11-02"), ("DEC", "2026-12-01")):
        if dd in ds: d.text((pts[ds.index(dd)][0], box[1] + box[3] + 18), lbl, font=f, fill=MUTED, anchor="ma")
    th = at_word(2, "hiked")
    if t >= th - 0.05:                     # the Dec 9 hike marker
        q = prog(t, th, 0.35); x = pts[ds.index("2026-12-09")][0]
        d.line([(x, box[1] + box[3] * (1 - eo(q))), (x, box[1] + box[3])], fill=HONEY, width=4)
        tg = pill_img("FED HIKE · DEC 9", HONEY, INK, size=26); alpha_paste(im, tg, (x - tg.width + 10, box[1] + box[3] - 46), min(1, q * 3))
        fc = pill_img("FED FUNDS 4.00%–4.25%", RED, WHITE, size=30); alpha_paste(im, scaled(fc, lerp(0.6, 1, back(prog(t, th + 0.3, 0.3)))), (PX + 30, PY + 70), min(1, prog(t, th + 0.3, 0.2) * 3))
    tl = at_word(3, "Above")
    if t >= tl - 0.05:                     # lower highs into the 5.10% line
        q = eo(prog(t, tl - 0.6, 0.5)); P = [(pts[ds.index(dd_)][0], Yv(v)) for dd_, v in TNX_HI]
        for k, (x, y) in enumerate(P):
            if q * 3 > k:
                r = 9; d.ellipse([x - r, y - r, x + r, y + r], fill=HONEY, outline=INK, width=2)
        if q > 0.3: d.line(P[:1 + int(q * 2.99)], fill=HONEY, width=4)
        p = eo(prog(t, tl, 0.45)); yd = Yv(TNX_LINE)
        ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(ov).rectangle([box[0], box[1], box[0] + box[2] * p, yd], fill=RED + (34,)); im.alpha_composite(ov)
        dashed(im, box[0], box[0] + box[2] * p, yd, RED + (255,), w=6, dash=22)
        q2 = prog(t, tl + 0.25, 0.3); tg = pill_img("ABOVE 5.10% = PRESSURE", RED, WHITE, size=32)
        paste_with_shadow(im, scaled(tg, lerp(0.6, 1, back(q2))), (box[0] + box[2] - tg.width + 6, yd + 14), alpha=min(1, q2 * 3), blur=10, off=(0, 5))
    if 1 in NEWS:
        n0 = a - 0.05; n1 = a + 1.7
        if n0 <= t < n1:
            card = news_card(1); p = eo(prog(t, n0, 0.35)); out = clamp((n1 - t) / 0.3)
            paste_with_shadow(im, card, ((VW - card.width) / 2, PY + 110 + (1 - p) * -60), alpha=min(p * 2, out), blur=20, off=(0, 10), op=0.6)
    return im

RECAP = [("SPY", "$686.75", "BELOW"), ("QQQ", "$606.23", "BELOW"), ("BTC", "$40,864", "BELOW"), ("WTI OIL", "$74.24", "BELOW"),
         ("GOLD", "$3,425", "BELOW"), ("10Y YIELD", "5.10%", "ABOVE")]
def recap_times():
    a = scene_start(7); return [a + 0.3 + 0.32 * k for k in range(len(RECAP))]
def sc7(t):        # the six numbers on one screen
    im = photo_bg(7, t); alpha_paste(im, panel(PW, PH), (PX, PY))
    alpha_paste(im, small("DAILY CLOSE BEYOND THE LINE = BE CAREFUL", 26, MUTED, "black"), (PX + 34, PY + 26))
    for k, ((nm, v, side), tk) in enumerate(zip(RECAP, recap_times())):
        if t < tk - 0.02: continue
        p = eo(prog(t, tk, 0.3)); y = PY + 78 + k * 112
        row_ = rrect(PW - 60, 100, 20, (24, 31, 50, 245)); d = ImageDraw.Draw(row_)
        d.text((28, 24), nm, font=font("black", 48), fill=WHITE)
        d.text((360, 38), side, font=font("black", 26), fill=(150, 160, 182))
        val = big_num(v, 70, RED); alpha_paste(row_, val, (PW - 60 - val.width - 24, (100 - val.height) / 2))
        alpha_paste(im, row_, (PX + 30 + (1 - p) * 120, y), p)
    return im

SCENES = [sc0, sc1, sc_asset(2), sc_asset(3), sc_asset(4), sc_asset(5), sc_asset(6), sc7]

def riser(d=0.9):
    sr = 44100; n = int(d * sr); tt_ = np.arange(n) / sr; rng = np.random.default_rng(7)
    noise = rng.standard_normal(n); out = np.zeros(n); y = 0.0
    for i in range(n):                                   # one-pole low-pass that opens up = rising "whoosh"
        a = 0.02 + 0.5 * (i / n) ** 2; y += a * (noise[i] - y); out[i] = y
    tone = np.sin(2 * np.pi * (180 * tt_ + 260 * tt_ ** 2 / d)) * 0.25
    env = (tt_ / d) ** 2.2 * np.clip((d - tt_) / 0.04, 0, 1)
    return (out * 0.8 + tone) * env * 0.16

def extra_fx(Amod):
    fx = [(at_word(3, "Above") - 0.85, riser(0.9), 0.9)]
    for k in range(6): fx.append((0.12 + 0.11 * k, Amod.tick(), 1.0))                       # hook: lines snap in
    for sc in range(2, 7):
        td = trig(sc, A[sc]["danger"][2]); fx.append((td - 0.85, riser(0.9), 0.9))       # subtle riser into each line
        for tg in [A[sc]["band"][3]] + [m[3] for m in A[sc]["marks"]]:
            t0 = trig(sc, tg) + 0.2
            for k in range(3): fx.append((t0 + k * 0.045, Amod.tick(), 1.0))           # tick on numbers
    for tk in recap_times():
        for k in range(3): fx.append((tk + k * 0.045, Amod.tick(), 1.2))
    return fx
