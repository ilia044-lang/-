# ================= SCENES =================
PX, PY, PW, PH = 30, 590, 1020, 760
CREAM = (250, 246, 236)

def fmt_p(v, big=False):
    return f"${v:,.0f}" if big else f"${v:,.2f}"

# one config per asset scene; trig = (line offset inside the scene, word that fires it)
A = {
 1: dict(sym="SPY", name="SPY", d0="2026-10-27", big=False, last=close_on("SPY", "2026-12-14"),
         band=(SPY_LO1, SPY_LO2, "SUPPORT 686–695", (2, "Support")), danger=(SPY_LO1, "BREAK = DANGER · $686.75", (3, "close")),
         lines=[([("2026-12-02", high_on("SPY", "2026-12-02")), ("2026-12-09", high_on("SPY", "2026-12-09")), ("2026-12-11", high_on("SPY", "2026-12-11"))], "LOWER HIGHS", (1, "Lower"))],
         marks=[("2026-11-20", SPY_LO1, "NOV 20 LOW", (0, "November"))]),
 2: dict(sym="QQQ", name="QQQ", d0="2026-10-27", big=False, last=close_on("QQQ", "2026-12-14"),
         floor=(631.7, "2026-11-24", ["2026-11-24", "2026-12-10", "2026-12-11", "2026-12-14"], "FLOOR 631.70", (0, "three")),
         band=(QQQ_LO1, QQQ_LO2, "SUPPORT 606–608", (2, "real")), danger=(QQQ_LO1, "BREAK = DANGER · $606.23", (3, "Close")),
         lines=[([("2026-12-03", high_on("QQQ", "2026-12-03")), ("2026-12-10", high_on("QQQ", "2026-12-10")), ("2026-12-14", high_on("QQQ", "2026-12-14"))], "DESCENDING TRIANGLE", (1, "Flat"))],
         marks=[]),
 3: dict(sym="BTC-USD", name="BTC", d0="2026-11-12", big=True, last=BTC_LAST,
         box=("2026-12-06", "2026-12-14", BTC_LO2, BTC_HI, "RANGE · NO CLEAN PATTERN", (1, "clean")),
         band=(BTC_LO, BTC_LO2, "SUPPORT ZONE", (2, "Support")), danger=(BTC_LO, "BREAK = DANGER · $40,864", (3, "Close")),
         lines=[], marks=[("2026-12-05", BTC_LO, "DEC 5 · $40,864", (0, "wicked")), ("2026-12-09", BTC_HI, "STALLED · $51,023", (1, "stalled"))]),
 4: dict(sym="CL=F", name="WTI", d0="2026-07-27", big=False, last=close_on("CL=F", "2026-12-14"),
         floor=(low_on("CL=F", "2026-11-24"), "2026-11-20", [], "OLD FLOOR ≈ $80 → NOW A CEILING", (1, "floor")),
         band=(OIL_AUG, OIL_DEC, "SUPPORT $74–76", (2, "Support")), danger=(OIL_AUG, "BREAK = DANGER · $74.24", (3, "Close")),
         lines=[], marks=[("2026-12-11", low_on("CL=F", "2026-12-11"), "DEC 11 · −5.8%", (0, "six")), ("2026-08-05", OIL_AUG, "AUG 5 LOW", (2, "August"))]),
 5: dict(sym="GC=F", name="GOLD", d0="2026-10-20", big=True, last=GLD_LAST,
         band=(GLD_LO1, GLD_LO2, "SUPPORT ZONE", (2, "Support")), danger=(GLD_LO1, "BREAK = DANGER · $3,425", (3, "Close")),
         lines=[([("2026-11-25", GLD_LO1), ("2026-12-02", low_on("GC=F", "2026-12-02")), ("2026-12-11", low_on("GC=F", "2026-12-11"))], "HIGHER LOWS", (1, "higher"))],
         marks=[]),
}
for _k, _c in A.items(): _c["bars"] = bars(_c["sym"], _c["d0"])

def trig(sc, tg):
    k, word = tg; j0 = min(i for i, l in enumerate(LINES) if l[0] == sc); return at_word(j0 + k, word)

def chart_geom(c):
    b = c["bars"]; lo = min(min(x["l"] for x in b), c["danger"][0]); hi = max(x["h"] for x in b)
    rng_ = hi - lo; lo -= rng_ * 0.17; hi += rng_ * 0.07
    box = (PX + 34, PY + 118, PW - 190, PH - 190)
    n = len(b); step = box[2] / n
    X = lambda i: box[0] + step * (i + 0.5)
    Y = lambda v: box[1] + box[3] * (1 - (v - lo) / (hi - lo))
    idx = {x["d"]: i for i, x in enumerate(b)}
    return box, step, X, Y, idx, lo, hi

def news_card(sc):
    key = ("news", sc)
    if key in _c: return _c[key]
    src, date, hl = NEWS[sc]; w = 960
    f = font("xbold", 44); words = hl.split(); lines = []; cur = ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if text_size(t, f)[0] > w - 80 and cur: lines.append(cur); cur = wd
        else: cur = t
    lines.append(cur); h = 96 + 56 * len(lines) + 26
    im = rrect(w, h, 20, CREAM + (255,)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 12, h], fill=RED); d.ellipse([40, 38, 56, 54], fill=RED)
    d.text((68, 30), f"{src} · {date}", font=font("black", 26), fill=(90, 90, 96))
    for k, ln in enumerate(lines): d.text((40, 84 + 56 * k), ln, font=f, fill=(16, 18, 24))
    _c[key] = im; return im

def draw_chart(im, sc, t):
    c = A[sc]; a = scene_start(sc); b = c["bars"]; box, step, X, Y, idx, lo, hi = chart_geom(c)
    alpha_paste(im, panel(PW, PH), (PX, PY))
    alpha_paste(im, small(f"{c['name']} · DAILY CANDLES", 26, MUTED, "black"), (PX + 30, PY + 30))
    # ticker (top right corner): last close + 1-day change
    prev = b[-2]["c"]; ch = (c["last"] / prev - 1) * 100
    tk = pill_img(f"{c['name']}  {fmt_p(c['last'], c['big'])}", (30, 38, 58), WHITE, size=30)
    cp = pill_img(f"{'▲' if ch >= 0 else '▼'} {abs(ch):.1f}%", GREEN if ch >= 0 else RED, WHITE if ch < 0 else INK, size=30)
    alpha_paste(im, tk, (PX + PW - tk.width - cp.width - 34, PY + 22)); alpha_paste(im, cp, (PX + PW - cp.width - 24, PY + 22))
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    # grid + right axis
    f = font("semi", 24)
    raw = (hi - lo) / 5; e = 10 ** math.floor(math.log10(raw)); stp = min((m_ * e for m_ in (1, 2, 2.5, 5, 10) if m_ * e >= raw))
    v = math.ceil(lo / stp) * stp
    while v < hi:
        y = Y(v); d.line([(box[0], y), (box[0] + box[2], y)], fill=GRID + (255,), width=1)
        d.text((box[0] + box[2] + 12, y - 13), f"{v:,.0f}" if stp >= 1 else f"{v:,.1f}", font=f, fill=MUTED); v += stp
    for i, x in enumerate(b):
        if x["d"][8:] <= "07" and (i == 0 or b[i - 1]["d"][5:7] != x["d"][5:7]):
            d.text((X(i), box[1] + box[3] + 18), ["", "JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"][int(x["d"][5:7])], font=f, fill=MUTED, anchor="ma")
    # support band (under candles)
    if "band" in c:
        b0, b1, lbl, tg = c["band"]; tb = trig(sc, tg)
        if t >= tb - 0.05:
            p = eo(prog(t, tb, 0.45)); y0, y1 = Y(b1), Y(b0)
            if y1 - y0 < 14: m = (y0 + y1) / 2; y0, y1 = m - 7, m + 7
            xr = box[0] + box[2] * p
            d.rectangle([box[0], y0, xr, y1], fill=GREEN + (70,)); d.line([(box[0], y0), (xr, y0)], fill=GREEN + (230,), width=3)
            d.line([(box[0], y1), (xr, y1)], fill=GREEN + (230,), width=3)
    # danger zone tint + line
    dv, dl, dtg = c["danger"]; td = trig(sc, dtg); yd = Y(dv)
    if t >= td - 0.05:
        p = eo(prog(t, td, 0.45)); pulse = 0.5 + 0.5 * math.sin((t - td) * 5.0)
        d.rectangle([box[0], yd, box[0] + box[2] * p, box[1] + box[3]], fill=RED + (int(28 + 22 * pulse * (p >= 1)),))
    # candles (progressive reveal)
    m = len(b) * eo(prog(t, a - 0.1, 1.3)); bw = max(3, step * 0.64)
    for i, x in enumerate(b):
        if i >= m: break
        col = GREEN if x["c"] >= x["o"] else RED; xc = X(i)
        d.line([(xc, Y(x["h"])), (xc, Y(x["l"]))], fill=col + (255,), width=max(2, int(bw * 0.18)))
        y0, y1 = sorted((Y(x["o"]), Y(x["c"]))); d.rectangle([xc - bw / 2, y0, xc + bw / 2, max(y1, y0 + 2)], fill=col + (255,))
    im.alpha_composite(lay); d = ImageDraw.Draw(im)
    # flat floor (QQQ) / broken floor (oil)
    if "floor" in c:
        fv, fd, touches, lbl, tg = c["floor"]; tf = trig(sc, tg)
        if t >= tf - 0.05:
            p = eo(prog(t, tf, 0.5)); x0 = X(idx[fd]) - step; x1 = box[0] + box[2]; y = Y(fv)
            dashed(im, x0, x0 + (x1 - x0) * p, y, HONEY + (255,), w=4)
            for k, td_ in enumerate(touches):
                q = prog(t, tf + 0.25 + 0.18 * k, 0.25)
                if q > 0:
                    r = lerp(3, 11, back(q)); xx = X(idx[td_]); d.ellipse([xx - r, y - r, xx + r, y + r], outline=HONEY, width=4)
            tg_ = pill_img(lbl, HONEY, INK, size=26); alpha_paste(im, tg_, (min(box[0] + box[2] - tg_.width, x0 - 10), y - 50), min(1, p * 3))
    # pattern lines through real swing points
    for pts, lbl, tg in c["lines"]:
        tl = trig(sc, tg)
        if t >= tl - 0.05:
            p = eo(prog(t, tl, 0.6)); P = [(X(idx[dd]), Y(v)) for dd, v in pts]
            if sc == 2:                                       # extend the lower-highs line to the floor (triangle apex side)
                (x0, y0), (x1, y1) = P[0], P[-1]; P = [P[0], (box[0] + box[2], y0 + (y1 - y0) * (box[0] + box[2] - x0) / (x1 - x0))]
            segs = list(zip(P[:-1], P[1:])); tot = sum(math.dist(u, v) for u, v in segs); left = tot * p; out = [P[0]]
            for u, v in segs:
                L = math.dist(u, v)
                if left >= L: out.append(v); left -= L
                else: out.append((u[0] + (v[0] - u[0]) * left / L, u[1] + (v[1] - u[1]) * left / L)); break
            d.line(out, fill=HONEY + (255,), width=5, joint="curve")
            for dd, v in pts:
                xx, yy = X(idx[dd]), Y(v); q = prog(t, tl + 0.4, 0.25); r = lerp(2, 9, back(q))
                if q > 0: d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=HONEY, outline=INK, width=2)
            tg_ = pill_img(lbl, HONEY, INK, size=26); xx, yy = P[0]
            alpha_paste(im, tg_, (min(box[0] + box[2] - tg_.width, max(box[0], xx - 30)), yy - 52 if sc != 5 else yy + 18), min(1, p * 3))
    # range box (BTC)
    if "box" in c:
        d0_, d1_, v0, v1, lbl, tg = c["box"]; tb = trig(sc, tg)
        if t >= tb - 0.05:
            p = eo(prog(t, tb, 0.45)); x0, x1 = X(idx[d0_]) - step * 0.6, X(idx[d1_]) + step * 0.6; y0, y1 = Y(v1), Y(v0)
            ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
            od.rounded_rectangle([x0, y0, x0 + (x1 - x0) * p, y1], 10, fill=HONEY + (34,), outline=HONEY + (255,), width=4); im.alpha_composite(ov)
            tg_ = pill_img(lbl, HONEY, INK, size=28); alpha_paste(im, tg_, (box[0] + 10, box[1] + 6), min(1, p * 3))
    # markers on real lows / highs
    for dd, v, lbl, tg in c["marks"]:
        tm = trig(sc, tg)
        if t >= tm - 0.05:
            q = prog(t, tm, 0.3); xx, yy = X(idx[dd]), Y(v); r = lerp(3, 13, back(q))
            d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=WHITE, outline=RED if v < c["last"] else GREEN, width=4)
            tg_ = pill_img(lbl, (30, 38, 58), WHITE, size=26); below = v < c["last"]
            xx2 = min(box[0] + box[2] - tg_.width, max(box[0], xx - tg_.width / 2))
            alpha_paste(im, scaled(tg_, lerp(0.6, 1, back(q))), (xx2, yy + 22 if below else yy - 62), min(1, q * 3))
    # band label + danger line on top
    if "band" in c:
        b0, b1, lbl, tg = c["band"]; tb = trig(sc, tg)
        if t >= tb:
            q = prog(t, tb + 0.2, 0.3); tg_ = pill_img(lbl, GREEN, INK, size=28)
            alpha_paste(im, scaled(tg_, lerp(0.6, 1, back(q))), (box[0] + 14, Y(b1) - 54 if sc != 1 else Y(b1) - 54), min(1, q * 3))
    if t >= td - 0.05:
        p = eo(prog(t, td, 0.45)); dashed(im, box[0], box[0] + box[2] * p, yd, RED + (255,), w=6, dash=22)
        q = prog(t, td + 0.25, 0.3); tg_ = pill_img(dl, RED, WHITE, size=32)
        paste_with_shadow(im, scaled(tg_, lerp(0.6, 1, back(q))), (box[0] + box[2] - tg_.width + 6, yd + 14), alpha=min(1, q * 3), blur=10, off=(0, 5))
    # news headline card at the start of the segment
    if sc in NEWS:
        n0 = a - 0.05; n1 = a + 2.0
        if n0 <= t < n1:
            card = news_card(sc); p = eo(prog(t, n0, 0.35)); out = clamp((n1 - t) / 0.3)
            paste_with_shadow(im, card, ((VW - card.width) / 2, PY + 110 + (1 - p) * -60), alpha=min(p * 2, out), blur=20, off=(0, 10), op=0.6)
    return im

def sc_asset(sc):
    def f(t): return draw_chart(photo_bg(sc, t), sc, t)
    return f

def spark(c, w, h):
    b = c["bars"]; lo = min(min(x["l"] for x in b), c["danger"][0]); hi = max(x["h"] for x in b); pad = (hi - lo) * 0.08; lo -= pad; hi += pad
    im = rrect(w, h, 22, PANEL + (236,)); d = ImageDraw.Draw(im)
    Y = lambda v: 64 + (h - 84) * (1 - (v - lo) / (hi - lo)); n = len(b); step = (w - 36) / n
    yd = Y(c["danger"][0]); d.rectangle([18, yd, w - 18, h - 20], fill=RED + (40,))
    for i, x in enumerate(b):
        col = GREEN if x["c"] >= x["o"] else RED; xc = 18 + step * (i + 0.5)
        d.line([(xc, Y(x["h"])), (xc, Y(x["l"]))], fill=col, width=1)
        y0, y1 = sorted((Y(x["o"]), Y(x["c"]))); d.rectangle([xc - step * 0.32, y0, xc + step * 0.32, max(y1, y0 + 1)], fill=col)
    xx = 18
    while xx < w - 18: d.line([(xx, yd), (min(w - 18, xx + 10), yd)], fill=RED, width=3); xx += 20
    d.text((20, 14), c["name"], font=font("black", 34), fill=WHITE)
    return im

def sc0(t):        # hook = cover frame: 5 mini charts + the scariest number
    im = photo_bg(0, t); j1 = TL["segs"][1]["t0"]; j2 = TL["segs"][2]["t0"]
    pos = [(1, 40, 470), (2, 380, 470), (3, 720, 470), (4, 210, 700), (5, 550, 700)]
    for k, (sc, x, y) in enumerate(pos):
        key = ("spark", sc)
        if key not in _c: _c[key] = spark(A[sc], 320, 214)
        s = _c[key]; hl = sc == 3 and t >= j1 - 0.05
        z = 1 + (0.08 * back(prog(t, j1, 0.3)) if hl else 0) + 0.04 * max(0, math.sin((t - j2 - k * 0.12) * 9)) * (0 < t - j2 - k * 0.12 < 0.35)
        s2 = scaled(s, z)
        if hl:
            ring = rrect(s2.width + 12, s2.height + 12, 26, RED + (255,)); alpha_paste(im, ring, (x - 6 - (s2.width - s.width) / 2, y - 6 - (s2.height - s.height) / 2))
        paste_with_shadow(im, s2, (x - (s2.width - s.width) / 2, y - (s2.height - s.height) / 2), blur=14, off=(0, 8), op=0.6)
    num = big_num("BTC −64%", 210, RED); s_ = 1 + 0.03 * clamp(t / 3) + (0.05 * math.sin(clamp((t - j1) / 0.4) * math.pi) if t > j1 else 0)
    n2 = scaled(num, s_); paste_with_shadow(im, n2, ((VW - n2.width) / 2, 960 - (n2.height - num.height) / 2), blur=30, off=(0, 18), op=0.7)
    tag = pill_img("FROM ITS OCT 2025 PEAK · AS OF DEC 14", (30, 38, 58), WHITE, size=34); alpha_paste(im, tag, ((VW - tag.width) / 2, 1215))
    return im

RECAP = [("SPY", SPY_LO1, False), ("QQQ", QQQ_LO1, False), ("BTC", BTC_LO, True), ("WTI OIL", OIL_AUG, False), ("GOLD", GLD_LO1, True)]
def recap_times():
    a = scene_start(6); return [a + 0.35 + 0.42 * k for k in range(len(RECAP))]
def sc6(t):        # the five numbers on one screen
    im = photo_bg(6, t); alpha_paste(im, panel(PW, PH), (PX, PY))
    alpha_paste(im, small("DAILY CLOSE BELOW = DANGER", 28, MUTED, "black"), (PX + 34, PY + 30))
    for k, ((nm, v, big), tk) in enumerate(zip(RECAP, recap_times())):
        if t < tk - 0.02: continue
        p = eo(prog(t, tk, 0.35)); y = PY + 96 + k * 128
        row = rrect(PW - 60, 112, 20, (24, 31, 50, 245)); d = ImageDraw.Draw(row)
        d.text((30, 26), nm, font=font("black", 54), fill=WHITE)
        val = big_num(fmt_p(v, big) if nm != "SPY" else "$686.75", 76, RED); alpha_paste(row, val, (PW - 60 - val.width - 26, (112 - val.height) / 2))
        alpha_paste(im, row, (PX + 30 + (1 - p) * 120, y), p)
    return im

SCENES = [sc0, sc_asset(1), sc_asset(2), sc_asset(3), sc_asset(4), sc_asset(5), sc6]

def riser(d=0.9):
    sr = 44100; n = int(d * sr); tt_ = np.arange(n) / sr; rng = np.random.default_rng(7)
    noise = rng.standard_normal(n); out = np.zeros(n); y = 0.0
    for i in range(n):                                   # one-pole low-pass that opens up = rising "whoosh"
        a = 0.02 + 0.5 * (i / n) ** 2; y += a * (noise[i] - y); out[i] = y
    tone = np.sin(2 * np.pi * (180 * tt_ + 260 * tt_ ** 2 / d)) * 0.25
    env = (tt_ / d) ** 2.2 * np.clip((d - tt_) / 0.04, 0, 1)
    return (out * 0.8 + tone) * env * 0.16

def extra_fx(Amod):
    fx = []
    for sc in range(1, 6):
        td = trig(sc, A[sc]["danger"][2]); fx.append((td - 0.85, riser(0.9), 0.9))       # subtle riser into each break line
        for tg in [A[sc]["band"][3]] + [m[3] for m in A[sc]["marks"]]:
            t0 = trig(sc, tg) + 0.2
            for k in range(3): fx.append((t0 + k * 0.045, Amod.tick(), 1.0))           # tick on numbers
    for tk in recap_times():
        for k in range(3): fx.append((tk + k * 0.045, Amod.tick(), 1.2))
    return fx
