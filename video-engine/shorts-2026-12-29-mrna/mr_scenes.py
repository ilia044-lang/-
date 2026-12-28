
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

def logo(sym, s=110, pad=0.80):
    k = ("logo", sym, s)
    if k not in _c:
        c = rrect(s, s, int(s * 0.2), (255, 255, 255, 255)); im = Image.open(os.path.join(LOGOS, sym + ".png")).convert("RGBA")
        bb = im.getchannel("A").getbbox()
        if im.getchannel("A").getextrema()[0] == 255:
            from PIL import ImageOps
            bb = ImageOps.invert(im.convert("L")).point(lambda v: 255 if v > 18 else 0).getbbox()
        im = im.crop(bb); im.thumbnail((int(s * pad), int(s * pad)), Image.LANCZOS)
        c.alpha_composite(im, ((s - im.width) // 2, (s - im.height) // 2)); _c[k] = c
    return _c[k]

# ---------- designed cover (frame 1 + separate file): navy E-set, Nasdaq photo top, type below ----------
def cover_img(opt):
    k = ("cover", opt)
    if k in _c: return _c[k]
    ph = Image.open(os.path.join(PH_DIR, "nasdaq.jpg")).convert("RGB")
    s_ = max(VW / ph.width, 1240 / ph.height); ph = ph.resize((int(ph.width * s_) + 1, int(ph.height * s_) + 1), Image.LANCZOS)
    x0 = (ph.width - VW) // 2; ph = ph.crop((x0, 0, x0 + VW, 1240))
    ph = ImageEnhance.Color(ph).enhance(0.75); ph = ImageEnhance.Brightness(ph).enhance(0.72)
    im = Image.new("RGB", (VW, VH), NAVY); im.paste(ph, (0, 0)); im = im.convert("RGBA")
    y = np.linspace(0, 1, VH)[:, None]
    a = np.clip((y - 0.24) / 0.38, 0, 1) ** 1.1 * 0.98 + np.clip((0.2 - y) / 0.2, 0, 1) * 0.85
    g = np.zeros((VH, VW, 4), np.uint8); g[..., :3] = NAVY; g[..., 3] = (np.clip(np.repeat(a, VW, 1), 0, 1) * 255).astype(np.uint8)
    im.alpha_composite(Image.fromarray(g, "RGBA"))
    n = np.random.default_rng(3).normal(0, 6, (VH, VW)).clip(-16, 16)
    im = Image.fromarray((np.asarray(im.convert("RGB"), np.float32) + n[..., None]).clip(0, 255).astype(np.uint8)).convert("RGBA")
    X = 76; d = ImageDraw.Draw(im)
    d.rectangle((X, 236, X + 46, 242), fill=GOLD)
    w_ = etext(im, (X + 64, 252), "MARKET MIND", BAR(44), WHITE, track=6); etext(im, (X + 64 + w_ + 26, 252), "STOCK OF 2026", BAR(44), MUTED, track=6)
    lg = logo("MRNA", 130, 0.9); im.alpha_composite(lg, (X, 1000))
    etext(im, (X + 160, 1060), "MODERNA", BARX(64), WHITE, track=6); etext(im, (X + 160, 1112), "MRNA · NASDAQ", BAR(40), MUTED, track=5)
    if opt == "M1":
        _m = round(K / 1000, 1); etext(im, (X - 10, 1470), (f"{_m:.0f}X" if _m == int(_m) else f"{_m:.1f}X"), ANTON(380), GOLD)
        d.rectangle((X, 1530, X + 120, 1536), fill=XRED)
        etext(im, (X, 1620), f"$1,000 TO ${K:,.0f} IN ONE YEAR", BAR(56), WHITE, track=5)
    elif opt == "M2":
        etext(im, (X - 8, 1400), "Too", SERIF(240, 900), WHITE)
        etext(im, (X - 8, 1620), "late?", SERIFI(240, 800), XRED)
        d.rectangle((X, 1676, X + 120, 1682), fill=GOLD)
        etext(im, (X, 1760), "S&P 500'S BEST STOCK OF 2026", BAR(54), WHITE, track=5)
    else:
        etext(im, (X - 8, 1380), "ONE DAY:", BARX(100), WHITE, track=4)
        etext(im, (X - 10, 1690), "+177%", ANTON(300), GREEN)
        d.rectangle((X, 1736, X + 120, 1742), fill=GOLD)
        etext(im, (X, 1810), "AUG 19 · CANCER VACCINE", BAR(54), WHITE, track=5)
    _c[k] = im; return im

def sc0(t):
    c = cover_img(COVER_OPT)
    if t <= 1 / FPS: return c.copy()
    z = 1 + 0.025 * eio(clamp(t / 3.5)); w, h = int(VW / z), int(VH / z)
    return c.crop(((VW - w) // 2, (VH - h) // 2, (VW - w) // 2 + w, (VH - h) // 2 + h)).resize((VW, VH), Image.BILINEAR)

def chart_box(im, rows, box, t, t0, col=GREEN, dur=1.4, lo=None, hi=None, grid=(), fmt="${:.0f}", w=7):
    bx, by, bw, bh = box; ys = [v for _, v in rows]; lo = min(ys) * 0.95 if lo is None else lo; hi = max(ys) * 1.04 if hi is None else hi
    X = lambda i: bx + bw * i / (len(ys) - 1); Y = lambda v: by + bh * (1 - (v - lo) / (hi - lo)); d = ImageDraw.Draw(im)
    for v in grid: d.line([(bx, Y(v)), (bx + bw, Y(v))], fill=GRID, width=1); d.text((bx + bw + 14, Y(v) - 13), fmt.format(v), font=font("semi", 24), fill=MUTED)
    P = [(X(i), Y(v)) for i, v in enumerate(ys)]; m = max(2, int(len(P) * clamp((t - t0) / dur)))
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).line(P[:m], fill=col + (255,), width=w, joint="curve"); im.alpha_composite(lay)
    return X, Y, P, m

# ---------- 1: $1,000 -> $8.5k, the year on a chart ----------
def sc1(t):
    im = photo_bg(1, t); a = scene_start(1); alpha_paste(im, panel(PW, PH), (PX, PY))
    im.alpha_composite(logo("MRNA", 96), (PX + 30, PY + 30))
    d = ImageDraw.Draw(im); d.text((PX + 146, PY + 36), "MODERNA", font=font("black", 44), fill=WHITE); d.text((PX + 146, PY + 90), "MRNA · 2026 · DAILY CLOSE", font=font("semi", 26), fill=MUTED)
    q = eo(prog(t, a, 1.6)); v = 1000 + (K - 1000) * q
    nb = big_num(f"${v:,.0f}", 120, GREEN); alpha_paste(im, nb, (PX + PW - nb.width - 30, PY + 24))
    alpha_paste(im, small("FROM $1,000 ON JAN 1", 26, MUTED, "black"), (PX + PW - 300, PY + 24 + nb.height))
    rows = [(B_D, BASE)] + Y26; box = (PX + 40, PY + 250, PW - 200, PH - 330)
    X, Y, P, m = chart_box(im, rows, box, t, a + 0.1, GREEN, 1.6, 0, 290, (0, 100, 200))
    t2 = TL["segs"][2]["t0"] - 0.1
    if t >= t2:
        x, y = P[0]; ImageDraw.Draw(im).ellipse([x - 12, y - 12, x + 12, y + 12], fill=WHITE, outline=XRED, width=6)
        pop_pill(im, f"DEC 31 · ${BASE:.2f}", XRED, WHITE, (x + 4, y - 70), t, t2, 28, "l")
        x, y = P[-1]; ImageDraw.Draw(im).ellipse([x - 12, y - 12, x + 12, y + 12], fill=WHITE, outline=GREEN, width=6)
        pop_pill(im, f"{ASOF} · ${NOW:.2f}", GREEN, INK, (x - 20, y + 36), t, at_word(2, "closed"), 28, "r")
    return im

# ---------- 2: Aug 19 news card + the jump ----------
def sc2(t):
    im = photo_bg(2, t); a = scene_start(2)
    p = eo(prog(t, a - 0.1, 0.45)); c = rrect(PW, 330, 26, (246, 244, 238, 255)); dc = ImageDraw.Draw(c)
    dc.rectangle((0, 0, PW, 10), fill=(232, 70, 70))
    dc.text((40, 40), "AXIOS", font=font("black", 34), fill=(20, 24, 34)); dc.text((PW - 40, 44), "Aug 19, 2026", font=font("semi", 28), fill=(110, 116, 130), anchor="ra")
    etext(c, (40, 150), "Moderna and Merck shares soar", SERIF(52, 800), (20, 24, 34)); etext(c, (40, 216), "on mRNA cancer vaccine", SERIF(52, 800), (20, 24, 34))
    dc.text((40, 262), "PHASE 3 MELANOMA TRIAL MET ITS MAIN GOAL", font=font("black", 26), fill=(190, 50, 50))
    c.alpha_composite(logo("MRNA", 70), (PW - 190, 230)); c.alpha_composite(logo("MRK", 70), (PW - 110, 230))
    paste_with_shadow(im, c, (PX, PY - 60 + (1 - p) * 60), alpha=p, blur=16, off=(0, 10))
    t4 = TL["segs"][4]["t0"] - 0.15
    if t >= t4 - 0.6:
        q = eo(prog(t, t4 - 0.6, 0.45)); cp = panel(PW, 470); xx, yy = PX, PY + 300 + (1 - q) * 50
        rows = [r for r in M if "2026-08-06" <= r[0] <= "2026-09-02"]
        alpha_paste(cp, small("MRNA · DAILY CLOSE · AUG 2026", 26, MUTED, "black"), (30, 24))
        X, Y, P, m = chart_box(cp, rows, (40, 110, PW - 200, 300), t, t4, (220, 226, 236), 0.9, 40, 200, (50, 100, 150))
        ds = [r[0] for r in rows]; i19 = ds.index("2026-08-19"); i20 = ds.index("2026-08-20"); dd = ImageDraw.Draw(cp)
        if m > i19:
            dd.line([P[i19 - 1], P[i19]], fill=GREEN, width=12); x, y = P[i19]; dd.ellipse([x - 12, y - 12, x + 12, y + 12], fill=WHITE, outline=GREEN, width=6)
            alpha_paste(cp, pill_img(f"AUG 19 {AUG19:+.0f}%", GREEN, INK, size=32), (x - 250, y - 20), min(1, (t - t4 - 0.3) * 4))
        tn = at_word(4, "next day")
        if t >= tn and m > i20:
            dd.line([P[i19], P[i20]], fill=XRED, width=12); x, y = P[i20]; dd.ellipse([x - 12, y - 12, x + 12, y + 12], fill=WHITE, outline=XRED, width=6)
            alpha_paste(cp, pill_img(f"AUG 20 {AUG20:.0f}%".replace("-", "−"), XRED, WHITE, size=32), (x + 20, y + 10), min(1, (t - tn) * 4))
        paste_with_shadow(im, cp, (xx, yy), alpha=q, blur=16, off=(0, 10))
    return im

# ---------- 3: the swings, then the 2021 peak ----------
def sc3(t):
    im = photo_bg(3, t); a = scene_start(3); alpha_paste(im, panel(PW, PH), (PX, PY))
    t6 = TL["segs"][6]["t0"] - 0.1; sw = eo(prog(t, t6, 0.5))
    if sw < 1:
        lay = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.text((30, 28), "MRNA · DAILY MOVE · 2026", font=font("black", 26), fill=MUTED)
        bx, by, bw, bh = 40, 260, PW - 150, 420; zero = by + bh / 2; sc_ = bh / 2 / 40
        for v in (10, -10):
            y = zero - v * sc_
            for xx in range(bx, bx + bw, 20): d.line([(xx, y), (xx + 10, y)], fill=GOLD + (200,), width=3)
            d.text((bx + bw + 12, y - 14), f"{v:+d}%", font=font("semi", 24), fill=GOLD)
        d.line([(bx, zero), (bx + bw, zero)], fill=GRID + (255,), width=2)
        n = len(DCH); q = clamp((t - a + 0.1) / 1.2); cnt = 0
        for i, (dd_, v) in enumerate(DCH[: int(n * q)]):
            x = bx + bw * i / n; big = abs(v) > 10; cnt += big; vv = max(-40, min(40, v))
            col = (GREEN if v > 0 else XRED) if big else (90, 100, 120)
            d.line([(x, zero), (x, zero - vv * sc_)], fill=col + (255,), width=3 if not big else 5)
        if DCH[int(n * q) - 1][1] if q > 0 else False: pass
        d.text((bx + bw * DCH.index([x for x in DCH if x[0] == "2026-08-19"][0]) / n + 10, by - 6), "+177% ↑", font=font("black", 26), fill=GREEN)
        nb = big_num(str(cnt), 130, GOLD); lay.alpha_composite(nb, (PW - nb.width - 40, 60))
        d.text((PW - 40, 70 + nb.height), "DAYS ±10%+", font=font("black", 28), fill=WHITE, anchor="ra")
        alpha_paste(im, lay, (PX, PY - sw * 80), 1 - sw)
    if sw > 0:
        lay = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.text((30, 28), "MRNA · WEEKLY CLOSE · 2019–2026", font=font("black", 26), fill=MUTED)
        rows = [r for r in WK if r[0] >= "2019-06-01"]
        X, Y, P, m = chart_box(lay, rows, (40, 230, PW - 200, 420), t, t6 + 0.1, (206, 212, 222), 1.2, 0, 520, (0, 250, 500))
        ds = [r[0] for r in rows]; ip = ds.index(PK_D)
        if m > ip:
            x, y = P[ip]; d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=GOLD)
            alpha_paste(lay, pill_img(f"AUG 2021 PEAK · ${PK:.0f}", GOLD, INK, size=28), (x + 18, y - 20))
        if m >= len(P):
            x, y = P[-1]; d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=WHITE, outline=GREEN, width=6)
            alpha_paste(lay, pill_img(f"NOW ${NOW:.0f} · {OFF_PK:.0f}%".replace("-", "−"), XRED, WHITE, size=30), (x - 330, y - 80))
        alpha_paste(im, lay, (PX, PY + (1 - sw) * 80), sw)
    return im

# ---------- 4: for scale ----------
def sc4(t):
    im = photo_bg(4, t); a = scene_start(4)
    rows = [("MRNA", "MODERNA · 2026", YTD, GREEN, "Moderna"), ("TSLA", "TESLA · 2020", TSLA20, (200, 206, 220), "Tesla"), (None, "S&P 500 · 2026", SPX_YTD, GOLD, "Eight")]
    for k, (sym, name, v, col, wd) in enumerate(rows):
        tk = (a - 0.05) if k == 0 else at_word(7, wd if k == 2 else "Tesla") - 0.1
        if k == 0: tk = a
        p = eo(prog(t, tk, 0.4))
        if p <= 0: continue
        c = rrect(PW, 230, 24, (16, 22, 36, 246)); dc = ImageDraw.Draw(c); dc.rounded_rectangle([0, 0, PW - 1, 229], 24, outline=(60, 72, 100, 255), width=2)
        if sym: c.alpha_composite(logo(sym, 86), (30, 26))
        else: c.alpha_composite(pill_img("SPX", (40, 56, 70), WHITE, size=34), (30, 46))
        dc.text((140, 46), name, font=font("black", 36), fill=WHITE)
        g = eo(prog(t, tk + 0.05, 0.5)); bw = (PW - 70) * max(0.012, v / 800) * g
        dc.rounded_rectangle([30, 140, 30 + bw, 196], 14, fill=col)
        nb = big_num(f"+{v * g:.0f}%" if v > 50 else f"+{v * g:.1f}%", 72, col); c.alpha_composite(nb, (PW - nb.width - 30, 30))
        paste_with_shadow(im, c, (PX + (1 - p) * 90, PY - 20 + k * 270), alpha=p, blur=14, off=(0, 8))
    return im

# ---------- 6: the question ----------
def sc5(t):
    im = photo_bg(5, t); a = scene_start(5)
    for k, (txt, sub, col) in enumerate((("BUY", "AFTER +%d%%" % YTD_I, GREEN), ("WAIT", "FOR A PULLBACK", GOLD))):
        tk = a + 0.1 + k * 0.25; p = eo(prog(t, tk, 0.35)); c = panel(470, 300, 26)
        nm = big_num(txt, 130, col); alpha_paste(c, nm, ((470 - nm.width) / 2, 90))
        s = small(sub, 30, MUTED, "black"); alpha_paste(c, s, ((470 - s.width) / 2, 36))
        if t >= tk - 0.05: paste_with_shadow(im, c, (PX + k * 550, PY + 60 + (1 - p) * 60), alpha=p, blur=18, off=(0, 12))
    tq = at_word(8, "Tell")
    if t >= tq: pop_pill(im, "TELL ME BELOW ↓", GOLD, INK, (VW / 2, PY + 430), t, tq, 50, "c")
    tn = at_word(8, "Not")
    if t >= tn:
        c = small("NOT FINANCIAL ADVICE · EDUCATIONAL ONLY", 32, WHITE, "black"); alpha_paste(im, c, ((VW - c.width) / 2, PY + 560), min(1, (t - tn) / 0.2))
    return im

SCENES = [sc0, sc1, sc2, sc3, sc4, sc5]
