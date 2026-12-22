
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
