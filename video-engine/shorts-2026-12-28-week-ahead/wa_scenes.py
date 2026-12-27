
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
    w_ = etext(im, (X + 64, 252), "MARKET MIND", BAR(44), WHITE, track=6); etext(im, (X + 64 + w_ + 26, 252), "DEC 28", BAR(44), MUTED, track=6)
    if opt == "W1":
        etext(im, (X - 6, 1180), "FOURTH", ANTON(270), WHITE)
        etext(im, (X - 6, 1470), "MISS?", ANTON(300), GOLD)
        ImageDraw.Draw(im).rectangle((X, 1520, X + 120, 1526), fill=XRED)
        etext(im, (X, 1600), "SANTA RALLY · 2023  2024  2025 FAILED", BAR(50), WHITE, track=4)
    elif opt == "W2":
        etext(im, (X, 1010), "SANTA RALLY · DAY 1 OF 7", BAR(52), WHITE, track=5)
        etext(im, (X - 10, 1400), "+0.7%", ANTON(330), GOLD)
        ImageDraw.Draw(im).rectangle((X, 1450, X + 120, 1456), fill=GOLD)
        etext(im, (X, 1530), "AFTER 3 MISSES IN A ROW", BAR(54), MUTED, track=5)
    else:
        etext(im, (X - 8, 1230), "Santa", SERIF(260, 900), WHITE)
        etext(im, (X - 8, 1460), "again?", SERIFI(220, 800), XRED)
        ImageDraw.Draw(im).rectangle((X, 1520, X + 120, 1526), fill=GOLD)
        etext(im, (X, 1600), "3 MISSES · 6 SESSIONS LEFT", BAR(54), WHITE, track=5)
    _c[k] = im; return im

def sc0(t):
    c = cover_img(COVER_OPT)
    if t <= 1 / FPS: return c.copy()
    z = 1 + 0.025 * eio(clamp(t / 2.4)); w, h = int(VW / z), int(VH / z)
    return c.crop(((VW - w) // 2, (VH - h) // 2, (VW - w) // 2 + w, (VH - h) // 2 + h)).resize((VW, VH), Image.BILINEAR)


# ---------- 1: the window on the calendar ----------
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
    l1 = TL["segs"][1]
    for r, row in enumerate(CAL):
        for c_, (dd, mo) in enumerate(row):
            ta = a - 0.1 + (r * 5 + c_) * 0.025; p = eo(prog(t, ta, 0.3))
            if p <= 0: continue
            k = WIN.index((r, c_)) if (r, c_) in WIN else -1
            tk = l1["t0"] + 0.3 + k * (l1["dur"] - 0.6) / 7
            on = k >= 0 and t >= tk
            done = (r, c_) == (0, 3)
            col = (GREEN if done and on else GOLD) if on else ((22, 30, 46) if (r, c_) not in CLOSED else (16, 21, 32))
            cell = rrect(cw, ch, 18, col + (255,)); dr = ImageDraw.Draw(cell)
            fg = INK if on else (WHITE if (r, c_) not in CLOSED else (88, 96, 112))
            dr.text((cw / 2, 30), dd, font=font("black", 64), fill=fg, anchor="ma")
            if mo: dr.text((14, 10), mo, font=font("black", 22), fill=INK if on else MUTED)
            sub = "CLOSED" if (r, c_) in CLOSED else ("+0.7%" if done else "")
            if sub: dr.text((cw / 2, 116), sub, font=font("black", 28), fill=INK if on else MUTED, anchor="ma")
            if on: dr.text((cw - 14, 10), str(k + 1), font=font("black", 26), fill=INK, anchor="ra")
            cc = scaled(cell, lerp(0.8, 1.0, p))
            if on: cc = scaled(cell, lerp(1.12, 1.0, eo(prog(t, tk, 0.25))))
            alpha_paste(im, cc, (x0 + c_ * (cw + gx) + (cw - cc.width) / 2, y0 + r * (ch + gy) + (ch - cc.height) / 2), min(1, p * 1.5))
    if t >= l1["t0"] + l1["dur"] * 0.55:
        p = eo(prog(t, l1["t0"] + l1["dur"] * 0.55, 0.4))
        s = small("7 TRADING DAYS · DEC 24 → JAN 5", 34, GOLD, "black"); alpha_paste(im, s, ((VW - s.width) / 2, y0 + 3 * (ch + gy) + 24 + (1 - p) * 20), p)
    return im

# ---------- 2: 76 windows as dots, then the 3 misses ----------
def sc2(t):
    im = photo_bg(2, t); a = scene_start(2); alpha_paste(im, panel(PW, PH), (PX, PY))
    alpha_paste(im, small("S&P 500 IN THE SANTA WINDOW · 1950–2025", 26, MUTED, "black"), (PX + 30, PY + 28))
    yrs = sorted(SW); tm = TL["segs"][3]["t0"] - 0.1; foc = eo(prog(t, tm, 0.5))
    cols, R, gx = 10, 30, 92; x0 = PX + (PW - (cols - 1) * gx) / 2; y0 = PY + 260
    n_up = 0
    for k, y in enumerate(yrs):
        tk = a + 0.15 + k * 0.022; p = eo(prog(t, tk, 0.18))
        if p <= 0: continue
        up = SW[y] > 0; n_up += up
        cx, cy = x0 + (k % cols) * gx, y0 + (k // cols) * 62
        last3 = y >= 2023
        col = GREEN if up else XRED
        al = 1 - 0.7 * foc if not last3 else 1
        rr = R * p * (1 + (0.35 * foc if last3 else 0))
        dot = Image.new("RGBA", (int(2 * rr + 12), int(2 * rr + 12)), (0, 0, 0, 0)); dd = ImageDraw.Draw(dot)
        dd.ellipse([6, 6, 6 + 2 * rr, 6 + 2 * rr], fill=col + (255,))
        if last3 and foc > 0: dd.ellipse([1, 1, 2 * rr + 10, 2 * rr + 10], outline=WHITE + (int(255 * foc),), width=4)
        alpha_paste(im, dot, (cx - rr - 6, cy - rr - 6), al)
    d = ImageDraw.Draw(im)
    for k, y in enumerate((1950, 1960, 1970, 1980, 1990, 2000, 2010, 2020)):
        d.text((x0 - 62, y0 + k * 62 - 14), f"'{str(y)[2:]}", font=font("semi", 24), fill=MUTED)
    nb = big_num(f"{n_up}", 150, GREEN); alpha_paste(im, nb, (PX + 40, PY + 70), 1 - 0.75 * foc)
    alpha_paste(im, small(f"UP / {NW} YEARS", 40, WHITE, "black"), (PX + 60 + nb.width, PY + 120), 1 - 0.75 * foc)
    alpha_paste(im, small(f"AVG {AVG:+.1f}%", 34, GOLD, "black"), (PX + 62 + nb.width, PY + 170), 1 - 0.75 * foc)
    if foc > 0:
        for k, y in enumerate((2023, 2024, 2025)):
            tk = at_word(3, str(["twenty twenty-three", "twenty twenty-four", "twenty twenty-five"][k])) - 0.05; p = back(prog(t, tk, 0.35))
            if p <= 0: continue
            c = rrect(300, 170, 22, (40, 18, 22, 246)); dc = ImageDraw.Draw(c); dc.rounded_rectangle([0, 0, 299, 169], 22, outline=XRED + (255,), width=4)
            dc.text((150, 22), str(y), font=font("black", 40), fill=WHITE, anchor="ma")
            dc.text((150, 82), f"{SW[y]:+.1f}%".replace("-", "−"), font=font("black", 62), fill=XRED, anchor="ma")
            s = scaled(c, lerp(0.7, 1, p)); paste_with_shadow(im, s, (PX + 30 + k * 330 + (300 - s.width) / 2, PY + 70 + (170 - s.height) / 2), alpha=min(1, p * 2), blur=14, off=(0, 8))
    return im

# ---------- 3: S&P chart, day 1 and the record ----------
def sc3(t):
    im = photo_bg(3, t); alpha_paste(im, panel(PW, PH), (PX, PY)); a = scene_start(3)
    rows = [(d, c) for d, c in LONG if "2026-09-01" <= d <= D24]; ys = [c for d, c in rows]; ds = [d for d, c in rows]
    FUT = 7; n = len(ys) + FUT
    alpha_paste(im, small("S&P 500 · DAILY CLOSE", 26, MUTED, "black"), (PX + 30, PY + 28))
    box = (PX + 40, PY + 250, PW - 200, PH - 340); bx, by, bw, bh = box
    lo, hi = min(ys) * 0.99, REC * 1.012
    X = lambda i: bx + bw * i / (n - 1); Y = lambda v: by + bh * (1 - (v - lo) / (hi - lo))
    d = ImageDraw.Draw(im); f = font("semi", 24)
    for v in (7000, 7400, 7800):
        d.line([(bx, Y(v)), (bx + bw, Y(v))], fill=GRID, width=1); d.text((bx + bw + 16, Y(v) - 13), f"{v:,}", font=f, fill=MUTED)
    w0, w1 = X(len(ys) - 1.5), X(n - 1) + 14
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([w0, by - 20, w1, by + bh + 10], fill=GOLD + (34,))
    ImageDraw.Draw(sh).line([(w0, by - 20), (w0, by + bh + 10)], fill=GOLD + (200,), width=3); im.alpha_composite(sh); d = ImageDraw.Draw(im)
    d.text(((w0 + w1) / 2, by + bh - 60), "SANTA", font=font("black", 24), fill=GOLD, anchor="ma")
    P = [(X(i), Y(v)) for i, v in enumerate(ys)]; m = max(2, int(len(P) * clamp((t - a + 0.2) / 1.5)))
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).line(P[:m], fill=(206, 212, 222, 255), width=7, joint="curve")
    if m >= len(P): ImageDraw.Draw(lay).line(P[-2:], fill=GREEN + (255,), width=12)
    im.alpha_composite(lay); d = ImageDraw.Draw(im)
    for lbl, dd in (("SEP", "2026-09-01"), ("OCT", "2026-10-01"), ("NOV", "2026-11-02"), ("DEC", "2026-12-01")):
        if dd in ds: d.text((X(ds.index(dd)), by + bh + 20), lbl, font=f, fill=MUTED, anchor="ma")
    d.text((X(n - 1), by + bh + 20), "JAN 5", font=f, fill=GOLD, anchor="ma")
    if m >= len(P):
        x, y = P[-1]; d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=WHITE, outline=GREEN, width=6)
        pop_pill(im, f"DEC 24 · {SPX:,.0f}", GREEN, INK, (x - 26, y + 40), t, a + 1.4, 28, "r")
    tw = at_word(4, "rose") 
    if t >= tw - 0.05:
        p = back(prog(t, tw, 0.35)); nb = big_num(f"+{DAY1:.1f}%", 120, GREEN); s = scaled(nb, lerp(1.3, 1, p))
        paste_with_shadow(im, s, (PX + 40, PY + 78 + (nb.height - s.height) / 2), alpha=min(1, p * 3), blur=12, off=(0, 6), op=0.7)
        alpha_paste(im, small("DAY 1 OF 7", 30, WHITE, "black"), (PX + 46 + nb.width + 24, PY + 112), min(1, p * 3))
        alpha_paste(im, small("CHRISTMAS EVE · HALF DAY", 26, MUTED, "black"), (PX + 46 + nb.width + 24, PY + 152), min(1, p * 3))
    tr = TL["segs"][5]["t0"] - 0.05
    if t >= tr:
        p = eo(prog(t, tr, 0.5)); ir = ds.index(REC_D); xr = X(ir); yr = Y(REC)
        dashed(im, bx, bx + bw * p, yr, (236, 190, 92, 230), w=4, dash=16)
        d.ellipse([xr - 12, yr - 12, xr + 12, yr + 12], fill=GOLD)
        pop_pill(im, f"RECORD {REC:,.0f} · OCT 6", GOLD, INK, (xr + 20, yr - 66), t, tr + 0.1, 28, "l")
        x, y = P[-1]; ImageDraw.Draw(im).line([(x - 30, yr + 8), (x - 30, y - 18)], fill=XRED, width=5)
        pop_pill(im, f"{OFF_REC:.1f}%".replace("-", "−"), XRED, WHITE, (x - 44, (yr + y) / 2 - 24), t, tr + 0.3, 32, "r")
    return im

# ---------- 4: Treasury auctions + 10-year yield ----------
def sc4(t):
    im = photo_bg(4, t); a = scene_start(4)
    for k, (day, ten, dt_) in enumerate((("MON", "2-YEAR", "DEC 28"), ("MON", "5-YEAR", "DEC 28"), ("TUE", "7-YEAR", "DEC 29"))):
        tk = at_word(6, ["two-", "five-", "seven-"][k]) - 0.1; p = back(prog(t, tk, 0.35))
        if p <= 0: continue
        w = 320; c = rrect(w, 250, 24, (18, 26, 42, 246)); dc = ImageDraw.Draw(c); dc.rounded_rectangle([0, 0, w - 1, 249], 24, outline=(70, 84, 110, 255), width=2)
        pl = pill_img(f"{day} · {dt_}", GOLD, INK, size=28); c.alpha_composite(pl, ((w - pl.width) // 2, 22))
        dc.text((w / 2, 96), ten, font=font("black", 56), fill=WHITE, anchor="ma"); dc.text((w / 2, 172), "NOTE AUCTION", font=font("black", 26), fill=MUTED, anchor="ma")
        s = scaled(c, lerp(0.7, 1, p)); paste_with_shadow(im, s, (PX + 10 + k * 340 + (w - s.width) / 2, PY - 30 + (250 - s.height) / 2), alpha=min(1, p * 2), blur=14, off=(0, 8))
    ty = TL["segs"][7]["t0"] - 0.1
    if t >= a + 0.6:
        p = eo(prog(t, a + 0.6, 0.45)); c = panel(PW, 470); cx0, cy0 = PX, PY + 260 + (1 - p) * 50
        rows = [(d_, v) for d_, v in ser("^TNX") if d_ >= "2026-11-02"]; ys = [v for _, v in rows]
        alpha_paste(c, small("10-YEAR TREASURY YIELD · DAILY", 26, MUTED, "black"), (30, 26))
        bx, by, bw, bh = 40, 110, PW - 200, 300; lo, hi = 4.7, 5.12
        X = lambda i: bx + bw * i / (len(ys) - 1); Y = lambda v: by + bh * (1 - (v - lo) / (hi - lo))
        dc = ImageDraw.Draw(c)
        for v in (4.8, 4.9, 5.0, 5.1):
            dc.line([(bx, Y(v)), (bx + bw, Y(v))], fill=GRID, width=1); dc.text((bx + bw + 16, Y(v) - 13), f"{v:.1f}%", font=font("semi", 24), fill=MUTED)
        m = max(2, int(len(ys) * clamp((t - a - 0.7) / 1.2))); P = [(X(i), Y(v)) for i, v in enumerate(ys)]
        dc.line(P[:m], fill=GOLD, width=7, joint="curve")
        if t >= ty:
            q = eo(prog(t, ty, 0.4)); y5 = Y(5.0)
            for xx in range(int(bx), int(bx + bw * q), 22): dc.line([(xx, y5), (xx + 12, y5)], fill=XRED, width=4)
            x, y = P[-1]; dc.ellipse([x - 12, y - 12, x + 12, y + 12], fill=WHITE, outline=XRED, width=6)
            alpha_paste(c, pill_img(f"{TNX:.2f}% · DEC 24", XRED, WHITE, size=30), (x - 250, y - 70), q)
        paste_with_shadow(im, c, (cx0, cy0), alpha=p, blur=16, off=(0, 10))
    return im

# ---------- 5: Wed / Thu / Fri ----------
def sc5(t):
    im = photo_bg(5, t)
    items = [(8, "Wednesday", "WED · DEC 30", "FED MINUTES", "2:00 PM ET · DEC 8–9 MEETING", "HIKED TO 4%–4.25% · VOTE 12–0", GOLD),
             (9, "Thursday", "THU · DEC 31", "LAST SESSION OF 2026", "FULL DAY FOR STOCKS", "BOND MARKET CLOSES 2 PM ET", (120, 170, 255)),
             (9, "Friday", "FRI · JAN 1", "MARKETS CLOSED", "NEW YEAR'S DAY", "BACK MONDAY, JAN 4", XRED)]
    for k, (j, w_, day, big, l1, l2, col) in enumerate(items):
        tk = at_word(j, w_) - 0.1; p = eo(prog(t, tk, 0.4))
        if p <= 0: continue
        c = rrect(PW, 230, 26, (16, 22, 36, 246)); dc = ImageDraw.Draw(c); dc.rounded_rectangle([0, 0, PW - 1, 229], 26, outline=col + (255,), width=4)
        dc.rectangle((0, 30, 10, 200), fill=col)
        pl = pill_img(day, col, INK, size=30); c.alpha_composite(pl, (36, 26))
        dc.text((36, 86), big, font=font("black", 58), fill=WHITE)
        dc.text((36, 160), l1 + "  ·  " + l2, font=font("semi", 28), fill=MUTED)
        paste_with_shadow(im, c, (PX + (1 - p) * 120, PY - 40 + k * 260), alpha=p, blur=14, off=(0, 8))
    return im

def donut(size, frac, col, w=30):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([w / 2, w / 2, size - w / 2, size - w / 2], outline=(34, 48, 52, 255), width=w)
    if frac > 0: d.arc([w / 2, w / 2, size - w / 2, size - w / 2], -90, -90 + 360 * frac, fill=col + (255,), width=w)
    return im
# ---------- 6: the question ----------
def sc6(t):
    im = photo_bg(6, t); a = scene_start(6)
    for k, (txt, sub, col) in enumerate((("YES", "SANTA RALLY", GREEN), ("NO", "BEARS", XRED))):
        tk = a + 0.1 + k * 0.25; p = eo(prog(t, tk, 0.35)); c = panel(470, 300, 26)
        nm = big_num(txt, 130, col); alpha_paste(c, nm, ((470 - nm.width) / 2, 90))
        s = small(sub, 30, MUTED, "black"); alpha_paste(c, s, ((470 - s.width) / 2, 36))
        if t >= tk - 0.05: paste_with_shadow(im, c, (PX + k * 550, PY + 60 + (1 - p) * 60), alpha=p, blur=18, off=(0, 12))
    tq = at_word(10, "Tell")
    if t >= tq: pop_pill(im, "TELL ME BELOW ↓", GOLD, INK, (VW / 2, PY + 430), t, tq, 50, "c")
    tn = at_word(10, "Not")
    if t >= tn:
        c = small("NOT FINANCIAL ADVICE · EDUCATIONAL ONLY", 32, WHITE, "black"); alpha_paste(im, c, ((VW - c.width) / 2, PY + 560), min(1, (t - tn) / 0.2))
    return im

SCENES = [sc0, sc1, sc2, sc3, sc4, sc5, sc6]
