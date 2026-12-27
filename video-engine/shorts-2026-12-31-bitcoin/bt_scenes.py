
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


def coin(size):
    k = ("coin", size)
    if k in _c: return _c[k]
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 0, size - 1, size - 1], fill=ORANGE + (255,)); d.ellipse([size * 0.06, size * 0.06, size * 0.94, size * 0.94], outline=(255, 190, 110, 255), width=max(3, size // 60))
    f = ANTON(int(size * 0.62)); bw = ewidth("B", f); cx = size / 2
    for dx in (-0.09, 0.07):
        x = cx + dx * size; d.rectangle([x - size * 0.022, size * 0.16, x + size * 0.022, size * 0.84], fill=WHITE)
    etext(im, (cx - bw / 2, size * 0.80), "B", f, WHITE)
    im = im.rotate(-12, resample=Image.BICUBIC); _c[k] = im; return im

def cover_img(opt):
    k = ("cover", opt)
    if k in _c: return _c[k]
    ph = Image.open(os.path.join(PH_DIR, "wallst.jpg")).convert("RGB")
    s_ = max(VW / ph.width, 1200 / ph.height); ph = ph.resize((int(ph.width * s_) + 1, int(ph.height * s_) + 1), Image.LANCZOS)
    x0 = (ph.width - VW) // 2; ph = ph.crop((x0, 0, x0 + VW, 1200))
    ph = ImageEnhance.Color(ph).enhance(0.5); ph = ImageEnhance.Brightness(ph).enhance(0.55)
    im = Image.new("RGB", (VW, VH), NAVY); im.paste(ph, (0, 0)); im = im.convert("RGBA")
    y = np.linspace(0, 1, VH)[:, None]
    a = np.clip((y - 0.22) / 0.36, 0, 1) ** 1.1 * 0.98 + np.clip((0.2 - y) / 0.2, 0, 1) * 0.85
    g = np.zeros((VH, VW, 4), np.uint8); g[..., :3] = NAVY; g[..., 3] = (np.clip(np.repeat(a, VW, 1), 0, 1) * 255).astype(np.uint8)
    im.alpha_composite(Image.fromarray(g, "RGBA"))
    cn = coin(620); im.alpha_composite(cn, (VW - 520, 360))
    n = np.random.default_rng(3).normal(0, 6, (VH, VW)).clip(-16, 16)
    im = Image.fromarray((np.asarray(im.convert("RGB"), np.float32) + n[..., None]).clip(0, 255).astype(np.uint8)).convert("RGBA")
    X = 76; d = ImageDraw.Draw(im)
    d.rectangle((X, 236, X + 46, 242), fill=ORANGE)
    w_ = etext(im, (X + 64, 252), "MARKET MIND", BAR(44), WHITE, track=6); etext(im, (X + 64 + w_ + 26, 252), "BITCOIN 2026", BAR(44), MUTED, track=6)
    if opt == "B1":
        etext(im, (X - 6, 1300), "TWO RED", ANTON(250), WHITE)
        etext(im, (X - 6, 1580), "YEARS?", ANTON(280), XRED)
        d.rectangle((X, 1630, X + 120, 1636), fill=ORANGE)
        etext(im, (X, 1720), f"BITCOIN · 2025 {Y25:.0f}% · 2026 {BYTD:.0f}%".replace("-", "−"), BAR(54), WHITE, track=5)
    elif opt == "B2":
        etext(im, (X, 1080), "BITCOIN IN 2026", BAR(56), MUTED, track=6)
        etext(im, (X - 10, 1440), f"{BYTD:.0f}%".replace("-", "−"), ANTON(380), XRED)
        d.rectangle((X, 1500, X + 120, 1506), fill=GOLD)
        etext(im, (X, 1600), f"S&P 500: +{GYTD:.1f}%", BARX(90), GOLD, track=4)
    else:
        etext(im, (X - 8, 1360), "Never", SERIF(250, 900), WHITE)
        etext(im, (X - 8, 1590), "before.", SERIFI(230, 800), ORANGE)
        d.rectangle((X, 1650, X + 120, 1656), fill=XRED)
        etext(im, (X, 1740), "BITCOIN · 2 LOSING YEARS IN A ROW", BAR(52), WHITE, track=4)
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


# ---------- 1: the year in one line ----------
def sc1(t):
    im = photo_bg(1, t); a = scene_start(1); alpha_paste(im, panel(PW, PH), (PX, PY))
    im.alpha_composite(scaled(coin(110), 0.9), (PX + 24, PY + 22)); d = ImageDraw.Draw(im)
    d.text((PX + 140, PY + 36), "BITCOIN", font=font("black", 44), fill=WHITE); d.text((PX + 140, PY + 90), "BTC-USD · 2026 · DAILY CLOSE", font=font("semi", 26), fill=MUTED)
    rows = [("2025-12-31", B0)] + [r for r in B if r[0] >= "2026-01-01"]; box = (PX + 40, PY + 250, PW - 210, PH - 330)
    X, Y, P, m = chart_box(im, rows, box, t, a + 0.1, ORANGE, 1.6, 35000, 102000, (40000, 60000, 80000, 100000), "${:,.0f}")
    q = clamp(m / len(P)); v = (rows[m - 1][1] / B0 - 1) * 100
    nb = big_num(f"{v:+.0f}%".replace("-", "−"), 120, XRED if v < 0 else GREEN); alpha_paste(im, nb, (PX + PW - nb.width - 30, PY + 24))
    x, y = P[0]; ImageDraw.Draw(im).ellipse([x - 12, y - 12, x + 12, y + 12], fill=WHITE, outline=ORANGE, width=6)
    pop_pill(im, f"JAN 1 · ${B0:,.0f}", ORANGE, INK, (x + 4, y + 30), t, a + 0.3, 28, "l")
    if m >= len(P):
        x, y = P[-1]; ImageDraw.Draw(im).ellipse([x - 12, y - 12, x + 12, y + 12], fill=WHITE, outline=XRED, width=6)
        pop_pill(im, f"{ASOF_TXT} · ${BNOW:,.0f}", XRED, WHITE, (x - 20, y - 76), t, a + 1.7, 28, "r")
    return im

# ---------- 2: same year, two lines ----------
def sc2(t):
    im = photo_bg(2, t); a = scene_start(2); alpha_paste(im, panel(PW, PH), (PX, PY))
    alpha_paste(im, small("2026 · % CHANGE FROM JAN 1", 26, MUTED, "black"), (PX + 30, PY + 28))
    bx, by, bw, bh = PX + 40, PY + 200, PW - 210, PH - 300; lo, hi = -55, 25
    D0 = "2025-12-31"; days = sorted(set(d for d, _ in B if d >= D0)); n = len(days)
    Xd = lambda dd: bx + bw * days.index(dd) / (n - 1); Y = lambda v: by + bh * (1 - (v - lo) / (hi - lo)); d = ImageDraw.Draw(im)
    for v in (-40, -20, 0, 20):
        d.line([(bx, Y(v)), (bx + bw, Y(v))], fill=GRID if v else (90, 100, 124), width=1 if v else 2); d.text((bx + bw + 14, Y(v) - 13), f"{v:+d}%" if v else "0%", font=font("semi", 24), fill=MUTED)
    t4 = TL["segs"][4]["t0"] - 0.1
    if t >= t4:
        p = eo(prog(t, t4, 0.4)); x0 = Xd("2026-09-30")
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([x0, by - 10, x0 + (bx + bw - x0) * p, by + bh + 10], fill=XRED + (40,)); im.alpha_composite(sh)
        d = ImageDraw.Draw(im); d.text((x0 + 12, by + 6), "SINCE OCT 1", font=font("black", 24), fill=XRED)
    q = clamp((t - a + 0.1) / 1.5)
    for sym, rows, base, col, w in (("SPX", [r for r in G if r[0] >= D0 and r[0] in days], G0, GOLD, 8), ("BTC", [r for r in B if r[0] >= D0], B0, ORANGE, 8)):
        P = [(Xd(dd), Y((c / base - 1) * 100)) for dd, c in rows]
        if sym == "SPX": P = [(Xd(D0), Y(0))] + P
        m = max(2, int(len(P) * q)); lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).line(P[:m], fill=col + (255,), width=w, joint="curve"); im.alpha_composite(lay)
        if m >= len(P):
            x, y = P[-1]; v = (rows[-1][1] / base - 1) * 100; d = ImageDraw.Draw(im); d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=WHITE, outline=col, width=6)
            lab = ("S&P 500 " if sym == "SPX" else "BITCOIN ") + f"{v:+.1f}%".replace("-", "−")
            tk = a + 1.5 if sym == "BTC" else at_word(3, "S and P") - 0.1
            if t >= tk: pop_pill(im, lab, col, INK, (x - 16, y - 70 if sym == "SPX" else y + 30), t, tk, 30, "r")
    return im

# ---------- 3: what hit it ----------
def sc3(t):
    im = photo_bg(3, t)
    cards = [(5, "Fed", "THE FED HIKED · TWICE", "SEP 16 → 3.75%–4%  ·  DEC 9 → 4%–4.25%", "FIRST HIKES SINCE 2023", GOLD),
             (6, "Money", "MONEY LEFT BITCOIN FUNDS", "SPOT BITCOIN ETF OUTFLOWS INTO YEAR-END", "BUYERS STEPPED BACK", (120, 170, 255)),
             (6, "scare", "AN ENCRYPTION SCARE", "\u201cBitcoin Tumbles Below $42,000 on", "AI-Driven Encryption Fears\u201d · BLOOMBERG", XRED)]
    for k, (j, wd, big, l1, l2, col) in enumerate(cards):
        tk = at_word(j, wd) - 0.15; p = eo(prog(t, tk, 0.4))
        if p <= 0: continue
        c = rrect(PW, 250, 26, (16, 22, 36, 246)); dc = ImageDraw.Draw(c); dc.rounded_rectangle([0, 0, PW - 1, 249], 26, outline=col + (255,), width=4)
        dc.rectangle((0, 30, 10, 220), fill=col); c.alpha_composite(pill_img(str(k + 1), col, INK, size=34), (34, 26))
        dc.text((100, 30), big, font=font("black", 46), fill=WHITE)
        dc.text((36, 120), l1, font=font("semi", 32), fill=(214, 220, 232)); dc.text((36, 172), l2, font=font("black", 28), fill=col)
        paste_with_shadow(im, c, (PX + (1 - p) * 120, PY - 40 + k * 280), alpha=p, blur=14, off=(0, 8))
    return im

# ---------- 4: the low ----------
def sc4(t):
    im = photo_bg(4, t); a = scene_start(4); alpha_paste(im, panel(PW, PH), (PX, PY))
    alpha_paste(im, small("BTC-USD · DAILY CLOSE AND LOW · OCT–DEC 2026", 26, MUTED, "black"), (PX + 30, PY + 28))
    rows = [r for r in B if r[0] >= "2026-10-01"]; box = (PX + 40, PY + 200, PW - 220, PH - 300)
    X, Y, P, m = chart_box(im, rows, box, t, a - 0.1, ORANGE, 1.0, 38000, 95000, (40000, 60000, 80000), "${:,.0f}")
    ds = [r[0] for r in rows]; il = ds.index(LOW_D); x = X(il); yl = Y(LOW); d = ImageDraw.Draw(im)
    if m > il:
        d.line([(x, P[il][1]), (x, yl)], fill=XRED, width=4); d.ellipse([x - 13, yl - 13, x + 13, yl + 13], fill=WHITE, outline=XRED, width=6)
        pop_pill(im, f"DEC 5 LOW · ${LOW:,.0f}", XRED, WHITE, (x + 22, yl + 4), t, at_word(7, "under") - 0.1, 32, "l")
    return im

# ---------- 5: the question, over the yearly record ----------
def sc5(t):
    im = photo_bg(5, t); a = scene_start(5)
    yrs = list(range(2015, 2027)); ye = {}
    for d_, c in LB: ye[d_[:4]] = c
    ye["2026"] = BNOW
    c = panel(PW, 430); dc = ImageDraw.Draw(c); dc.text((30, 24), "BITCOIN BY CALENDAR YEAR", font=font("black", 26), fill=MUTED)
    zero = 250; bw = 62; gx = (PW - 80) / len(yrs)
    for k, y in enumerate(yrs):
        r = (ye[str(y)] / ye[str(y - 1)] - 1) * 100; p = eo(prog(t, a + k * 0.06, 0.35)); h = max(-1, min(1, r / 160)) * 150 * p
        x = 40 + k * gx + (gx - bw) / 2; col = GREEN if r > 0 else XRED
        dc.rectangle([x, min(zero, zero - h), x + bw, max(zero, zero - h)], fill=col)
        dc.text((x + bw / 2, 400), f"'{str(y)[2:]}", font=font("semi", 24), fill=MUTED if y < 2025 else WHITE, anchor="mm")
        if y >= 2025: dc.text((x + bw / 2, zero - h + (16 if h < 0 else -34)), f"{r:.0f}%".replace("-", "−"), font=font("black", 26), fill=XRED, anchor="ma")
    dc.line([(40, zero), (PW - 40, zero)], fill=(90, 100, 124), width=2)
    q = eo(prog(t, a + 0.9, 0.4)); xb = 40 + 10 * gx; dc.rounded_rectangle([xb - 4, 120, xb + 2 * gx + 4, 380], 14, outline=WHITE + (int(255 * q),), width=4)
    paste_with_shadow(im, c, (PX, PY - 60), alpha=eo(prog(t, a - 0.1, 0.3)), blur=16, off=(0, 10))
    for k, (txt, sub, col) in enumerate((("2 RED", "YEARS IN A ROW", XRED), ("BOUNCE", "IN JANUARY", GREEN))):
        tk = a + 0.3 + k * 0.25; p = eo(prog(t, tk, 0.35)); cc = panel(470, 260, 26)
        nm = big_num(txt, 100, col); alpha_paste(cc, nm, ((470 - nm.width) / 2, 90))
        s = small(sub, 30, MUTED, "black"); alpha_paste(cc, s, ((470 - s.width) / 2, 36))
        if t >= tk - 0.05: paste_with_shadow(im, cc, (PX + k * 550, PY + 410 + (1 - p) * 60), alpha=p, blur=18, off=(0, 12))
    tq = at_word(8, "Tell")
    if t >= tq: pop_pill(im, "TELL ME BELOW ↓", GOLD, INK, (VW / 2, PY + 720), t, tq, 46, "c")
    tn = at_word(8, "Not")
    if t >= tn:
        s = small("NOT FINANCIAL ADVICE · EDUCATIONAL ONLY", 30, WHITE, "black"); alpha_paste(im, s, ((VW - s.width) / 2, PY + 820), min(1, (t - tn) / 0.2))
    return im

SCENES = [sc0, sc1, sc2, sc3, sc4, sc5]
