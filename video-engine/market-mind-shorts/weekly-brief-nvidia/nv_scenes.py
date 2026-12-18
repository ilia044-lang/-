# ================= SCENES =================
PX, PY, PW, PH = 30, 590, 1020, 760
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

# ---- 0: hook = cover (frame 1): NVIDIA -50% +16% over the V (record -> low -> Thu close) ----
def nv_line(w, h, col=RED):
    key = ("nvline", w, h)
    if key in _c: return _c[key]
    b = bars("NVDA", "2026-09-15", STORY); ys = [x["c"] for x in b]; ds = [x["d"] for x in b]
    im = rrect(w, h, 30, PANEL + (236,)); ImageDraw.Draw(im).rounded_rectangle([0, 0, w - 1, h - 1], 30, outline=(90, 40, 48, 255), width=3)
    box = (40, 110, w - 80, h - 150); lo, hi = min(ys), max(ys)
    pts = line_chart(im, None, ys, box, 1.0, col, w=9, ymin=lo, ymax=hi, labels=False)
    d = ImageDraw.Draw(im); i0 = ds.index(REC_D)
    for (x, y), lab, c_, up in ((pts[i0], f"OCT 6 · ${REC:.2f}", (60, 72, 100), True), (pts[-1], f"DEC 15 · ${LOWC:.2f}", RED, False)):
        d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=WHITE, outline=c_, width=5)
        pl = pill_img(lab, c_, WHITE, size=30); px = min(max(10, x - pl.width / 2), w - pl.width - 10)
        im.alpha_composite(pl, (int(x + 26), int(y - pl.height / 2 - 6)) if up else (int(w - pl.width - 16), int(y - pl.height - 26)))
    d.text((40, 20), "NVDA · DAILY CLOSE", font=font("black", 30), fill=WHITE)
    _c[key] = im; return im

def nv_v(w, h):
    """NVDA daily close, Oct 6 record -> LATEST: red fall to Dec 15, green bounce to the last close."""
    key = ("nvv", w, h)
    if key in _c: return _c[key]
    b = bars("NVDA", REC_D, LATEST); ys = [x["c"] for x in b]; ds = [x["d"] for x in b]
    assert ds[0] == REC_D and abs(ys[0] - REC) < 0.01 and abs(ys[-1] - LAT_C) < 0.01
    il = ds.index(STORY); assert abs(ys[il] - LOWC) < 0.01 and min(ys) == ys[il]
    im = rrect(w, h, 30, PANEL + (236,)); ImageDraw.Draw(im).rounded_rectangle([0, 0, w - 1, h - 1], 30, outline=(60, 74, 104, 255), width=3)
    box = (50, 150, w - 110, h - 250); lo, hi = min(ys), max(ys)
    x0, y0, bw, bh = box; pad = (hi - lo) * 0.12; L, H = lo - pad, hi + pad
    P = [(x0 + bw * j / (len(ys) - 1), y0 + bh * (1 - (v - L) / (H - L))) for j, v in enumerate(ys)]
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.polygon(P[:il + 1] + [(P[il][0], y0 + bh), (P[0][0], y0 + bh)], fill=RED + (46,))
    d.polygon(P[il:] + [(P[-1][0], y0 + bh), (P[il][0], y0 + bh)], fill=GREEN + (70,))
    d.line(P[:il + 1], fill=RED + (255,), width=10, joint="curve")
    d.line(P[il:], fill=GREEN + (255,), width=14, joint="curve")
    im.alpha_composite(lay); d = ImageDraw.Draw(im)
    f = font("semi", 26)
    gl = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse([P[-1][0] - 40, P[-1][1] - 40, P[-1][0] + 40, P[-1][1] + 40], fill=GREEN + (150,))
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(14))); d = ImageDraw.Draw(im)
    for (x, y), c_, r in ((P[0], (230, 236, 248), 12), (P[il], RED, 13), (P[-1], GREEN, 17)):
        d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE, outline=c_, width=6)
    pl = pill_img(f"OCT 6 · RECORD ${REC:.0f}", (60, 72, 100), WHITE, size=30); im.alpha_composite(pl, (int(P[0][0] + 26), int(P[0][1] - pl.height / 2)))
    pl = pill_img(f"DEC 15 · ${LOWC:.2f}", RED, WHITE, size=30); im.alpha_composite(pl, (int(P[il][0] - pl.width + 30), int(P[il][1] + 28)))
    pl = pill_img(f"DEC 17 · ${LAT_C:.2f}", GREEN, INK, size=38); py_ = int(P[-1][1] - 190)
    d.line([(P[-1][0], P[-1][1] - 20), (P[-1][0], py_ + pl.height)], fill=GREEN, width=5)
    im.alpha_composite(pl, (int(min(P[-1][0] - pl.width / 2, w - pl.width - 16)), py_))
    d.text((44, 26), "NVDA · DAILY CLOSE", font=font("black", 30), fill=WHITE)
    _c[key] = im; return im

def sc0(t):
    im = photo_bg(0, t)
    nm = big_num("NVIDIA", 130, WHITE); alpha_paste(im, nm, ((VW - nm.width) / 2, 250))
    z = 1 + 0.03 * clamp(t / 3)
    dn = big_num(f"{DROP:.0f}%".replace("-", "−"), 230, RED); up = big_num(f"+{BOUNCE:.0f}%", 230, GREEN)
    gap = 50; k = min(1, 990 / (dn.width + up.width + gap)) * z; dn, up = scaled(dn, k), scaled(up, k); gap *= k
    x0 = (VW - dn.width - up.width - gap) / 2
    paste_with_shadow(im, dn, (x0, 430), blur=26, off=(0, 16), op=0.8)
    paste_with_shadow(im, up, (x0 + dn.width + gap, 430), blur=26, off=(0, 16), op=0.8)
    ch = nv_v(1020, 640); paste_with_shadow(im, ch, ((VW - ch.width) / 2, 740), blur=24, off=(0, 12), op=0.7)
    return im

# ---- 1: record -> Dec 15, drawn from data ----
def sc1(t):
    im = photo_bg(1, t); alpha_paste(im, panel(PW, PH), (PX, PY)); a = scene_start(1)
    b = bars("NVDA", "2026-09-15", STORY); ys = [x["c"] for x in b]; ds = [x["d"] for x in b]
    alpha_paste(im, small("NVIDIA (NVDA) · DAILY CLOSE", 26, MUTED, "black"), (PX + 30, PY + 28))
    box = (PX + 40, PY + 110, PW - 170, PH - 220); lo, hi = min(ys), max(ys)
    pts = line_chart(im, None, ys, box, clamp((t - a + 0.2) / 2.2), RED, w=7, ymin=lo, ymax=hi, labels=False)
    Y = lambda v: ymap(v, ys, box, lo, hi); axis(im, Y, (120, 160, 200, 240), box[0] + box[2] + 18)
    month_labels(im, ds, lambda i: pts[i][0], box[1] + box[3] + 18, (("SEP 15", "2026-09-15"), ("OCT", "2026-10-01"), ("NOV", "2026-11-02"), ("DEC", "2026-12-01")))
    i0 = ds.index(REC_D); x, y = pts[i0]
    if t >= at_word(1, "October") - 0.05:
        dashed(im, box[0], box[0] + box[2], Y(REC), (230, 236, 248, 200), w=3)
        pop_pill(im, f"OCT 6 · RECORD ${REC:.2f}", HONEY, INK, (x + 20, y - 70), t, at_word(1, "October"), 32)
    tt = at_word(1, "This Tuesday")
    if t >= tt - 0.05:
        x2, y2 = pts[-1]; pop_pill(im, f"DEC 15 · ${LOWC:.2f}", RED, WHITE, (x2 + 10, y2 + 24), t, tt, 32, "r")
    th = TL["segs"][2]["t0"]
    if t >= th - 0.05:
        p = prog(t, th, 0.35); n = big_num(f"{DROP:.0f}%".replace("-", "−"), 140, WHITE)
        paste_with_shadow(im, scaled(n, lerp(1.4, 1, back(p))), (PX + 60, PY + 300), alpha=min(1, p * 3), blur=14, off=(0, 6), op=0.8)
        s = small(f"≈ ${LOST_T:.1f} TRILLION OF MARKET VALUE", 30, WHITE, "black"); paste_with_shadow(im, s, (PX + 66, PY + 300 + n.height + 6), alpha=min(1, p * 3), blur=8, off=(0, 3), op=0.9)
    return im

# ---- 2: the Dec 9 SEC filing, quoted ----
def quote_card(kicker, quote, foot, w=940):
    f = font("black", 36); lines = []; cur = ""
    for wd in quote.split():
        tt = (cur + " " + wd).strip()
        if text_size(tt, f)[0] > w - 90 and cur: lines.append(cur); cur = wd
        else: cur = tt
    lines.append(cur); h = 110 + 48 * len(lines) + 56
    im = rrect(w, h, 26, (245, 243, 236, 255)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 14, h], fill=RED); d.text((44, 30), kicker, font=font("black", 26), fill=(150, 40, 40))
    for k, ln in enumerate(lines): d.text((44, 78 + 48 * k), ln, font=f, fill=(20, 24, 34))
    d.text((44, h - 52), foot, font=font("semi", 24), fill=(100, 108, 124)); return im

def sc2(t):
    im = photo_bg(2, t); a = scene_start(2)
    hd = pill_img("FORM 10-Q · FILED DEC 9, 2026 · SEC EDGAR", (30, 38, 58), WHITE, size=30); alpha_paste(im, hd, ((VW - hd.width) / 2, PY - 10))
    t1 = at_word(3, "independent"); t2 = TL["segs"][4]["t0"]
    c1 = quote_card("BOARD INVESTIGATION", "“commenced an independent investigation of Jen-Hsun Huang” … also covers “Ajay K. Puri, our former Executive Vice President”", "NVIDIA FORM 10-Q · DEC 9, 2026")
    c2 = quote_card("EXPORT CONTROLS", "“potential fines and penalties … are reasonably possible and could be material”", "NVIDIA FORM 10-Q · DEC 9, 2026")
    for c, t0, y in ((c1, t1, PY + 50), (c2, t2, PY + 66 + c1.height)):
        if t < t0 - 0.05: continue
        p = eo(prog(t, t0 - 0.05, 0.4))
        paste_with_shadow(im, c, ((VW - c.width) / 2, y + (1 - p) * 60), alpha=p, blur=20, off=(0, 10), op=0.6)
    if t < t1 - 0.05:                                       # before the quote lands: the filing title card
        c0 = quote_card("NVIDIA · SEC FILING", "Quarterly report, filed late on December 9, 2026", "SEC EDGAR · ACCESSION 0001045810-26-000101")
        p = eo(prog(t, a, 0.4)); fo = clamp((t1 - t) / 0.2)
        paste_with_shadow(im, c0, ((VW - c0.width) / 2, PY + 70 + (1 - p) * 60), alpha=p * fo, blur=20, off=(0, 10), op=0.6)
        steps = (("NOV 8", "BOARD OPENS INVESTIGATION"), ("NOV 11", "HUANG RESIGNS AS CEO"), ("NOV 22", "BOARD REINSTATES HUANG"))
        for k, (dd, txt) in enumerate(steps):                # what the same filing lays out, one step at a time
            tk = a + 1.2 + k * 1.3
            if t < tk - 0.02: continue
            q = eo(prog(t, tk, 0.35)); y = PY + 350 + k * 122
            row = rrect(940, 104, 20, (24, 31, 50, 240)); dr = ImageDraw.Draw(row)
            dr.rounded_rectangle([0, 0, 939, 103], 20, outline=(70, 82, 112, 255), width=2)
            dl_ = pill_img(dd, RED if k == 1 else HONEY, WHITE if k == 1 else INK, size=34); row.alpha_composite(dl_, (22, int((104 - dl_.height) / 2)))
            dr.text((44 + dl_.width, 34), txt, font=font("black", 32), fill=WHITE)
            paste_with_shadow(im, row, ((VW - 940) / 2 + (1 - q) * 80, y), alpha=q * fo, blur=12, off=(0, 6), op=0.6)
    return im

# ---- 3: the Nov 23 +31% candle, now erased ----
def sc3(t):
    im = photo_bg(3, t); alpha_paste(im, panel(PW, PH), (PX, PY)); a = scene_start(3)
    b = bars("NVDA", "2026-11-03", STORY); ds = [x["d"] for x in b]; i23 = ds.index("2026-11-23")
    alpha_paste(im, small("NVDA · DAILY CANDLES", 26, MUTED, "black"), (PX + 30, PY + 28))
    box = (PX + 40, PY + 140, PW - 190, PH - 250); lo = min(x["l"] for x in b) * 0.96; hi = max(x["h"] for x in b) * 1.02
    X, Y = candles(im, b, box, clamp((t - a + 0.3) / 1.0), lo, hi, {i23: HONEY})
    axis(im, Y, (120, 140, 160, 180), box[0] + box[2] + 22)
    month_labels(im, ds, X, box[1] + box[3] + 20, (("NOV 3", "2026-11-03"), ("NOV 23", "2026-11-23")))
    pop_pill(im, f"NOV 23 · +{JUMP:.1f}%", HONEY, INK, (X(i23), Y(b[i23]["h"]) - 70), t, a + 0.5, 34, "c")
    pop_pill(im, "1ST SESSION AFTER HUANG WAS REINSTATED", (30, 38, 58), WHITE, (VW / 2, PY + 74), t, a + 0.9, 26, "c")
    te = at_word(5, "every")
    if t >= te - 0.05:
        p = eo(prog(t, te, 0.5)); yv = Y(PRE_JUMP); dashed(im, box[0], box[0] + box[2] * p, yv, RED + (255,), w=5, dash=20)
        pop_pill(im, f"BEFORE THE JUMP ${PRE_JUMP:.2f}", RED, WHITE, (box[0] + 10, yv + 14), t, te + 0.2, 28)
        xl, yl = X(len(b) - 1), Y(b[-1]["c"])
        pop_pill(im, f"TUE DEC 15 · ${LOWC:.2f}", (60, 72, 100), WHITE, (xl + 30, yl + 40), t, te + 0.45, 28, "r")
    return im

# ---- 4: your index fund owns it + the Dow's 2026 gain gone ----
def chip(txt, bgc, fg, size=64):
    return pill_img(txt, bgc, fg, size=size)

def sc4(t):
    im = photo_bg(4, t); alpha_paste(im, panel(PW, PH), (PX, PY)); a = scene_start(4); t7 = TL["segs"][7]["t0"]
    if t < t7 - 0.05:                                       # QQQ + SPY top-5 weights (State Street holdings file, dated)
        tq = at_word(6, "QQQ"); ts_ = at_word(6, "S and P"); tn = at_word(6, "you own")
        q = eo(prog(t, a - 0.1, 0.35))
        c = pill_img("QQQ", (40, 50, 76), WHITE, size=56); alpha_paste(im, c, (PX + 34, PY + 40 + (1 - q) * 20), q)
        alpha_paste(im, small("TRACKS THE NASDAQ-100. NVIDIA IS ONE OF THE 100.", 28, WHITE, "black"), (PX + 50 + c.width, PY + 62), q * (1 if t >= tq - 0.1 else 0.55))
        alpha_paste(im, small("SPY (S&P 500 FUND) · TOP 5 HOLDINGS BY WEIGHT", 26, MUTED, "black"), (PX + 34, PY + 170), q)
        x0 = PX + 230; wmax = PW - 400; y0 = PY + 225
        for k, (tk, wt) in enumerate(SPY_TOP5):
            p = eo(prog(t, a + 0.1 + k * 0.12, 0.5)); y = y0 + k * 92; nv_ = tk == "NVDA"
            col = GREEN if (nv_ and t >= tn - 0.1) else ((80, 92, 124) if not nv_ else HONEY)
            dr = ImageDraw.Draw(im); dr.text((PX + 40, y + 10), tk, font=font("black", 44), fill=WHITE if nv_ else (200, 206, 220))
            w_ = max(6, int(wmax * wt / SPY_TOP5[0][1] * p)); alpha_paste(im, rrect(w_, 60, 12, col + (255,)), (x0, y + 6))
            alpha_paste(im, small(f"{wt:.2f}%", 36, WHITE, "black"), (x0 + w_ + 14, y + 12), p)
        if t >= tn - 0.1:
            pop_pill(im, "NVDA = #3 HOLDING IN SPY", GREEN, INK, (VW / 2, PY + 700), t, tn, 40, "c")
        alpha_paste(im, small("SOURCE: STATE STREET SPY HOLDINGS, AS OF DEC 15, 2026", 24), (PX + 6, PY + PH + 14))
        return im
    b = bars("^DJI", "2025-12-31", STORY); ys = [x["c"] for x in b]; ds = [x["d"] for x in b]
    alpha_paste(im, small("DOW JONES INDUSTRIAL AVERAGE · DAILY CLOSE, 2026", 26, MUTED, "black"), (PX + 30, PY + 28))
    box = (PX + 40, PY + 110, PW - 190, PH - 220); lo, hi = min(ys), max(ys)
    pts = line_chart(im, None, ys, box, clamp((t - t7 + 0.4) / 1.4), BLUE, w=6, ymin=lo, ymax=hi, labels=False)
    Y = lambda v: ymap(v, ys, box, lo, hi); axis(im, Y, (44000, 46000, 48000, 50000), box[0] + box[2] + 16, "{:,.0f}")
    month_labels(im, ds, lambda i: pts[i][0], box[1] + box[3] + 18, (("JAN", "2026-01-02"), ("APR", "2026-04-01"), ("JUL", "2026-07-01"), ("OCT", "2026-10-01")))
    dashed(im, box[0], box[0] + box[2], Y(DJI25), (230, 236, 248, 220), w=3)
    alpha_paste(im, small("SOURCE: YAHOO FINANCE · DOW JONES (^DJI) DAILY CLOSES", 24), (PX + 6, PY + PH + 14))
    alpha_paste(im, pill_img(f"2025 CLOSE {DJI25:,.0f}", (60, 72, 100), WHITE, size=26), (box[0] + 8, Y(DJI25) + 10))
    tw = at_word(7, "wiped")
    if t >= tw - 0.05:
        x, y = pts[-1]; pop_pill(im, f"DEC 15 · {DJI_ST:,.2f}", RED, WHITE, (x + 10, y + 24), t, tw, 30, "r")
        p = prog(t, tw + 0.2, 0.3); n = big_num(f"{DJI_YTD:.1f}% YTD".replace("-", "−"), 96, RED)
        paste_with_shadow(im, scaled(n, lerp(1.3, 1, back(p))), (PX + 60, PY + 90), alpha=min(1, p * 3))
    return im

# ---- 5: the bounce (SWAP: LATEST) ----
def sc5(t):        # the turn: Wed +3.4%, Thu +11.8%; the Nov 23 jump as the precedent
    im = photo_bg(5, t); alpha_paste(im, panel(PW, PH), (PX, PY)); a = scene_start(5)
    b = bars("NVDA", "2026-11-17"); ds = [x["d"] for x in b]; n = len(b); i23 = ds.index("2026-11-23")
    alpha_paste(im, small("NVDA · DAILY CANDLES", 26, MUTED, "black"), (PX + 30, PY + 28))
    box = (PX + 40, PY + 270, PW - 190, PH - 360); lo = min(x["l"] for x in b) * 0.97; hi = max(x["h"] for x in b) * 1.02
    t10 = TL["segs"][10]["t0"]
    hl = {n - 2: GREEN, n - 1: GREEN}
    if t >= at_word(10, "November") - 0.05: hl[i23] = HONEY
    X, Y = candles(im, b, box, clamp((t - a + 0.3) / 0.8), lo, hi, hl, wick=4)
    axis(im, Y, (120, 140, 160), box[0] + box[2] + 22)
    month_labels(im, ds, X, box[1] + box[3] + 20, (("NOV 17", "2026-11-17"), ("NOV 23", "2026-11-23"), ("DEC 1", "2026-12-01")))
    yl = Y(LOWC); dashed(im, box[0], box[0] + box[2], yl, (230, 236, 248, 160), w=3)
    alpha_paste(im, pill_img(f"DEC 15 LOW CLOSE ${LOWC:.2f}", (60, 72, 100), WHITE, size=26), (box[0] + 8, yl + 12))
    tw = at_word(8, "Wednesday"); tt = at_word(8, "Thursday")
    pop_pill(im, f"WED +{WED_CH:.1f}%", GREEN, INK, (X(n - 2) - 20, Y(b[-2]["l"]) + 60), t, tw, 28, "r")
    pop_pill(im, f"THU +{LAT_CH:.1f}% · ${LAT_C:.2f}", GREEN, INK, (PX + PW - 30, PY + 180), t, tt, 32, "r")
    if t >= tt: ImageDraw.Draw(im).line([(X(n - 1), PY + 230), (X(n - 1), Y(b[-1]["h"]) - 12)], fill=GREEN, width=4)
    t9 = TL["segs"][9]["t0"]
    if t >= t9 - 0.05 and t < t10 - 0.05:
        p = back(prog(t, t9, 0.3)); c = big_num(f"+{BOUNCE:.0f}% IN 2 DAYS", 76, GREEN); s_ = scaled(c, lerp(0.6, 1, p))
        paste_with_shadow(im, s_, (PX + 50, PY + 74), alpha=min(1, prog(t, t9, 0.2) * 3), blur=10, off=(0, 5))
        ts2 = at_word(9, "Still")
        if t >= ts2 - 0.05: pop_pill(im, f"STILL {FROM_REC:.0f}% FROM THE RECORD".replace("-", "−"), RED, WHITE, (PX + 54, PY + 196), t, ts2, 30)
    if t >= t10 - 0.05:
        tj = at_word(10, "November")
        if t >= tj - 0.05:
            pop_pill(im, f"LAST JUMP: NOV 23 +{JUMP:.1f}%", HONEY, INK, (X(i23) + 34, Y(b[i23]["h"]) + 6), t, tj, 28, "l")
        th = at_word(10, "didn't hold")
        if t >= th - 0.05: pop_pill(im, "NEXT DAY: DOWN. BY DEC 15: ALL GONE", (40, 50, 76), WHITE, (PX + 54, PY + 82), t, th, 28)
        tq = at_word(10, "Will")
        if t >= tq - 0.05:
            p = back(prog(t, tq, 0.3)); c = big_num("AND THIS ONE?", 76, HONEY); s_ = scaled(c, lerp(0.6, 1, p))
            paste_with_shadow(im, s_, (PX + 50, PY + 136), alpha=min(1, prog(t, tq, 0.2) * 3), blur=10, off=(0, 5))
    return im

# ---- 6: the question + Saturday pointer ----
def sc6(t):
    im = photo_bg(6, t); a = scene_start(6)
    for k, (txt, col) in enumerate((("BUY?", GREEN), ("STAY AWAY?", RED))):
        tk = a + 0.2 if k == 0 else at_word(11, "stay")
        p = eo(prog(t, tk, 0.35)); c = panel(470, 300, 26)
        nm = big_num(txt, 92 if k else 120, col); nm = scaled(nm, min(1, 430 / nm.width)); alpha_paste(c, nm, ((470 - nm.width) / 2, 110))
        s = small("AFTER THE BOUNCE", 28, MUTED, "black"); alpha_paste(c, s, ((470 - s.width) / 2, 40))
        if t >= tk - 0.05: paste_with_shadow(im, c, (PX + k * 550, PY + 60 + (1 - p) * 60), alpha=p, blur=18, off=(0, 12))
    tq = at_word(11, "Tell")
    if t >= tq: pop_pill(im, "TELL ME BELOW ↓", HONEY, INK, (VW / 2, PY + 430), t, tq, 50, "c")
    tn = TL["segs"][12]["t0"] - 0.1
    if t >= tn:
        c = small("NOT FINANCIAL ADVICE · EDUCATIONAL ONLY", 32, WHITE, "black"); alpha_paste(im, c, ((VW - c.width) / 2, PY + 560), min(1, (t - tn) / 0.2))
    ts = TL["segs"][13]["t0"]
    if t >= ts - 0.05: pop_pill(im, "MARKET WEEK · SATURDAY, DEC 19", (40, 50, 76), WHITE, (VW / 2, PY + 640), t, ts, 40, "c")
    return im

SCENES = [sc0, sc1, sc2, sc3, sc4, sc5, sc6]
