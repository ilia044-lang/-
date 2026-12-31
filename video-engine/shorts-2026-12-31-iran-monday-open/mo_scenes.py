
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



def line_chart(im, ser, box, t, t0, dur, lo, hi, col, w=7):
    """ser: list of y values (nan allowed). Draws progressively. Returns X, Y, P (full point list) and m (drawn count)."""
    bx, by, bw, bh = box; n = len(ser)
    X = lambda i: bx + bw * i / (n - 1); Y = lambda v: by + bh * (1 - (v - lo) / (hi - lo))
    P = [(X(i), Y(v)) for i, v in enumerate(ser) if v == v]; m = max(2, int(len(P) * clamp((t - t0) / dur)))
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).line(P[:m], fill=col + (255,), width=w, joint="curve"); im.alpha_composite(lay)
    return X, Y, P, m

def grid(im, box, Y, vals, fmt):
    bx, by, bw, bh = box; d = ImageDraw.Draw(im)
    for v in vals: d.line([(bx, Y(v)), (bx + bw, Y(v))], fill=GRID, width=1); d.text((bx + bw + 14, Y(v) - 13), fmt(v), font=font("semi", 24), fill=MUTED)

def xmark(im, x, y, col, r=16):
    d = ImageDraw.Draw(im); d.ellipse([x - r - 6, y - r - 6, x + r + 6, y + r + 6], fill=NAVY, outline=col, width=5)
    d.line([(x - r * 0.55, y - r * 0.55), (x + r * 0.55, y + r * 0.55)], fill=col, width=5); d.line([(x - r * 0.55, y + r * 0.55), (x + r * 0.55, y - r * 0.55)], fill=col, width=5)


def tag(im, txt, col, xy):
    p = pill_img(txt, col, INK if col != XRED else WHITE, size=26); alpha_paste(im, p, xy); return p

def cover_img(opt):
    k = ("cover", opt)
    if k in _c: return _c[k]
    ph = Image.open(os.path.join(PH_DIR, "nyse.jpg")).convert("RGB")
    s_ = max(VW / ph.width, 1200 / ph.height); ph = ph.resize((int(ph.width * s_) + 1, int(ph.height * s_) + 1), Image.LANCZOS)
    x0 = (ph.width - VW) // 2; ph = ph.crop((x0, 0, x0 + VW, 1200))
    ph = ImageEnhance.Color(ph).enhance(0.45); ph = ImageEnhance.Brightness(ph).enhance(0.5)
    im = Image.new("RGB", (VW, VH), NAVY); im.paste(ph, (0, 0)); im = im.convert("RGBA")
    y = np.linspace(0, 1, VH)[:, None]
    a = np.clip((y - 0.2) / 0.36, 0, 1) ** 1.1 * 0.98 + np.clip((0.2 - y) / 0.2, 0, 1) * 0.85 + 0.3
    g = np.zeros((VH, VW, 4), np.uint8); g[..., :3] = NAVY; g[..., 3] = (np.clip(np.repeat(a, VW, 1), 0, 1) * 255).astype(np.uint8)
    im.alpha_composite(Image.fromarray(g, "RGBA"))
    X0 = 76; rows = [("OIL TODAY", f"+{OIL_T:.1f}%", OIL), ("10-YEAR YIELD", f"{TNX_T:.2f}%", SKY), ("S&P 500 TODAY", f"{SPX_T:.1f}%".replace("-", "−"), XRED)]
    for k, (lab, v, col) in enumerate(rows):
        yy = 430 + k * 190; etext(im, (X0, yy + 40), lab, BAR(44), MUTED, track=5); etext(im, (X0, yy + 160), v, ANTON(130), col)
    n = np.random.default_rng(3).normal(0, 6, (VH, VW)).clip(-16, 16)
    im = Image.fromarray((np.asarray(im.convert("RGB"), np.float32) + n[..., None]).clip(0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im); d.rectangle((X0, 236, X0 + 46, 242), fill=OIL)
    w_ = etext(im, (X0 + 64, 252), "MARKET MIND", BAR(44), WHITE, track=6); etext(im, (X0 + 64 + w_ + 26, 252), "IRAN · DEC 31", BAR(44), MUTED, track=6)
    if opt == "M1":
        etext(im, (X0 - 6, 1440), "MONDAY", ANTON(270), WHITE)
        etext(im, (X0 - 6, 1700), "OPEN?", ANTON(270), XRED)
        d.rectangle((X0, 1750, X0 + 120, 1756), fill=GOLD)
        etext(im, (X0, 1835), "IF THE US STRIKES IRAN THIS WEEKEND", BAR(50), WHITE, track=4)
    elif opt == "M2":
        etext(im, (X0, 1230), "IF THE US STRIKES IRAN", BAR(56), MUTED, track=6)
        etext(im, (X0 - 6, 1560), "BONDS", ANTON(290), SKY)
        etext(im, (X0 - 6, 1780), "FIRST?", ANTON(210), WHITE)
        etext(im, (X0, 1860), "THE 10-YEAR IS ABOVE 5%", BAR(50), WHITE, track=4)
    else:
        etext(im, (X0 - 8, 1500), "Hedge", SERIF(270, 900), WHITE)
        etext(im, (X0 - 8, 1730), "or wait?", SERIFI(230, 800), GOLD)
        d.rectangle((X0, 1780, X0 + 120, 1786), fill=XRED)
        etext(im, (X0, 1860), "IRAN STRIKE RISK · MONDAY OPEN", BAR(50), WHITE, track=4)
    _c[k] = im; return im

def sc0(t):
    c = cover_img(COVER_OPT)
    if t <= 1 / FPS: return c.copy()
    z = 1 + 0.025 * eio(clamp(t / 3.5)); w, h = int(VW / z), int(VH / z)
    return c.crop(((VW - w) // 2, (VH - h) // 2, (VW - w) // 2 + w, (VH - h) // 2 + h)).resize((VW, VH), Image.BILINEAR)

# ---------- 1: today ----------
def sc1(t):
    im = photo_bg(1, t); a = scene_start(1)
    vals = [("OIL · WTI", f"${OIL_P:.2f}", f"+{OIL_T:.1f}%", OIL, "oil"), ("10-YEAR", f"{TNX_T:.2f}%", f"+{(TNX_T - TNX_PREV) * 100:.0f} BP", SKY, "ten-year"), ("S&P 500", f"{LV['^GSPC']['price']:,.0f}", f"{SPX_T:.1f}%".replace("-", "−"), XRED, "Today")]
    for k, (lab, v, ch, col, wd) in enumerate(vals):
        tk = at_word(1, wd) - 0.15 if wd != "Today" else a + 0.1; p = eo(prog(t, tk, 0.4))
        if p <= 0: continue
        c = rrect(PW, 200, 26, (16, 22, 36, 246)); dc = ImageDraw.Draw(c); dc.rounded_rectangle([0, 0, PW - 1, 199], 26, outline=col + (255,), width=4)
        dc.rectangle((0, 30, 10, 170), fill=col); dc.text((40, 28), lab, font=font("black", 32), fill=MUTED); dc.text((40, 84), v, font=font("black", 66), fill=WHITE)
        nb = big_num(ch, 80, col); alpha_paste(c, nb, (PW - nb.width - 30, 60))
        paste_with_shadow(im, c, (PX + (1 - p) * 120, PY - 40 + k * 235), alpha=p, blur=14, off=(0, 8))
    pop_pill(im, "A REPORT, NOT A STRIKE (NYT, UNCONFIRMED)", GOLD, INK, (VW / 2, PY + 700), t, at_word(1, "report") - 0.1, 28, "c")
    return im

def monday_bars(im, sc, H, cap, when, t, a):
    alpha_paste(im, panel(PW, PH), (PX, PY)); tag(im, "HISTORY", (200, 206, 220), (PX + 30, PY + 26))
    alpha_paste(im, small(cap, 26, MUTED, "black"), (PX + 190, PY + 34))
    zx = PX + 560; sc_ = 38; keys = ["OIL", "S&P 500", "HOMEBUILDERS", "10-YR (BP)"]
    for k, key in enumerate(keys):
        tk = when[k]; p = eo(prog(t, tk, 0.4))
        if p <= 0: continue
        r = H[key]; y = PY + 120 + k * 150; d = ImageDraw.Draw(im)
        d.text((PX + 30, y + 22), key.replace(" (BP)", ""), font=font("black", 34), fill=WHITE)
        if key.startswith("10"):
            txt = f"{r:+.0f} BP"; col = SKY; w = r * 4 * p
        else:
            txt = f"{r:+.1f}%".replace("-", "−"); col = (OIL if key == "OIL" else (GREEN if r > 0 else XRED)); w = r * sc_ * p
        d.rounded_rectangle([min(zx, zx + w), y + 10, max(zx, zx + w) + (4 if abs(w) < 4 else 0), y + 90], 12, fill=col)
        nb = big_num(txt, 56, col); alpha_paste(im, nb, ((zx + max(w, 0) + 18) if r > 0 else (zx + 18), y + 14))
    ImageDraw.Draw(im).line([(zx, PY + 110), (zx, PY + PH - 50)], fill=(90, 100, 124), width=2)

# ---------- 2: Monday 1 ----------
def sc2(t):
    im = photo_bg(2, t); a = scene_start(2); w0 = at_word(2, "oil fell") - 0.15; w1 = at_word(2, "stocks rose") - 0.15
    monday_bars(im, 2, H25, "MON JUN 23, 2025 · VS FRIDAY CLOSE", [w0, w1, w1 + 0.3, w1 + 0.5], t, a); return im

# ---------- 3: Monday 2 ----------
def sc3(t):
    im = photo_bg(3, t); a = scene_start(3)
    monday_bars(im, 3, H26, "MON MAR 2, 2026 · VS FRIDAY CLOSE", [at_word(3, "oil") - 0.15, at_word(3, "Stocks") - 0.15, at_word(3, "Homebuilders") - 0.15, at_word(3, "Homebuilders") + 0.4], t, a); return im

# ---------- 4: the 10-year then and now ----------
def sc4(t):
    im = photo_bg(4, t); a = scene_start(4); alpha_paste(im, panel(PW, PH), (PX, PY))
    alpha_paste(im, small("10-YEAR TREASURY YIELD", 26, MUTED, "black"), (PX + 30, PY + 28))
    bars = [("BEFORE JUN 2025", T25, (200, 206, 220), at_word(4, "Back")), ("BEFORE FEB 2026", T26, (200, 206, 220), at_word(4, "Back") + 0.3), ("TODAY", TNX_T, XRED, at_word(4, "Today") - 0.1)]
    by = PY + PH - 120; hs = 150; bw = 220; gap = (PW - 3 * bw) / 4
    for k, (lab, v, col, tk) in enumerate(bars):
        p = eo(prog(t, tk, 0.5)); x = PX + gap + k * (bw + gap); h = (v - 2.5) * hs * p; d = ImageDraw.Draw(im)
        if p > 0:
            d.rounded_rectangle([x, by - h, x + bw, by], 14, fill=col); nb = big_num(f"{v * min(1, p + 0.0001):.2f}%" if p >= 1 else f"{2.5 + (v - 2.5) * p:.2f}%", 60, col)
            alpha_paste(im, nb, (x + (bw - nb.width) / 2, by - h - 80))
        d.text((x + bw / 2, by + 20), lab, font=font("black", 26), fill=WHITE if k == 2 else MUTED, anchor="ma")
    return im

# ---------- 5: the squeeze ----------
def sc5(t):
    im = photo_bg(5, t); a = scene_start(5)
    chips = [("OIL ↑", OIL, "oil up"), ("YIELDS ↑", SKY, "yields"), ("CHEAP-MONEY STOCKS ↓", XRED, "squeezes")]
    x = PX
    for k, (txt, col, wd) in enumerate(chips):
        tk = at_word(5, wd) - 0.15; p = eo(prog(t, tk, 0.3)); pl = pill_img(txt, col, INK if col != XRED else WHITE, size=34)
        if p > 0: alpha_paste(im, pl, (x, PY - 30 + (1 - p) * 30), p)
        x += pl.width + 24
    alpha_paste(im, panel(PW, 600), (PX, PY + 90)); tag(im, "HISTORY", (200, 206, 220), (PX + 30, PY + 112))
    alpha_paste(im, small("LAST TIME · FEB 27 → MAR 30, 2026", 26, MUTED, "black"), (PX + 190, PY + 120))
    zx = PX + 560; sc_ = 14; ws = ["homebuilders", "Small caps", "tech", "Energy"]
    for k, (lab, sym, r) in enumerate(MONTH):
        tk = at_word(6, ws[k]) - 0.15; p = eo(prog(t, tk, 0.4))
        if p <= 0: continue
        y = PY + 190 + k * 120; col = GREEN if r > 0 else XRED; d = ImageDraw.Draw(im)
        d.text((PX + 30, y + 8), lab, font=font("black", 32), fill=WHITE); d.text((PX + 30, y + 50), sym, font=font("semi", 24), fill=MUTED)
        w = r * sc_ * p; d.rounded_rectangle([min(zx, zx + w), y, max(zx, zx + w), y + 80], 12, fill=col)
        nb = big_num(f"{r * p:+.1f}%".replace("-", "−"), 54, col); alpha_paste(im, nb, ((zx + w + 18) if r > 0 else (zx + 18), y + 10))
    ImageDraw.Draw(im).line([(zx, PY + 180), (zx, PY + 670)], fill=(90, 100, 124), width=2)
    return im

# ---------- 6: the question ----------
def sc6(t):
    im = photo_bg(6, t); a = scene_start(6)
    pop_pill(im, "SCENARIO, NOT A FORECAST", GOLD, INK, (VW / 2, PY - 20), t, a + 0.05, 40, "c")
    for k, (txt, col) in enumerate((("HEDGE", SKY), ("WAIT", GREEN))):
        tk = at_word(7, "Would") - 0.1 + k * 0.25; p = eo(prog(t, tk, 0.35)); cc = panel(470, 230, 26)
        nm = big_num(txt, 120, col); alpha_paste(cc, nm, ((470 - nm.width) / 2, (230 - nm.height) / 2))
        if t >= tk - 0.05: paste_with_shadow(im, cc, (PX + k * 550, PY + 140 + (1 - p) * 60), alpha=p, blur=18, off=(0, 12))
    tq = at_word(7, "Tell")
    if t >= tq: pop_pill(im, "TELL ME BELOW ↓", GOLD, INK, (VW / 2, PY + 470), t, tq, 46, "c")
    tn = at_word(7, "Not financial")
    if t >= tn: alpha_paste(im, small("NOT FINANCIAL ADVICE", 30, (214, 220, 232), "black"), (VW / 2 - 175, PY + 600), eo(prog(t, tn, 0.3)))
    return im

SCENES = [sc0, sc1, sc2, sc3, sc4, sc5, sc6]
