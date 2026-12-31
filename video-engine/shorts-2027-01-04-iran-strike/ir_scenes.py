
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


def idx_series(sym, a, b, base):
    ds = [d for d in K["^GSPC"] if a <= d <= b]; return ds, [(on(sym, d) / on(sym, base) - 1) * 100 for d in ds]

def cover_img(opt):
    k = ("cover", opt)
    if k in _c: return _c[k]
    ph = Image.open(os.path.join(PH_DIR, "wallst.jpg")).convert("RGB")
    s_ = max(VW / ph.width, 1200 / ph.height); ph = ph.resize((int(ph.width * s_) + 1, int(ph.height * s_) + 1), Image.LANCZOS)
    x0 = (ph.width - VW) // 2; ph = ph.crop((x0, 0, x0 + VW, 1200))
    ph = ImageEnhance.Color(ph).enhance(0.45); ph = ImageEnhance.Brightness(ph).enhance(0.5)
    im = Image.new("RGB", (VW, VH), NAVY); im.paste(ph, (0, 0)); im = im.convert("RGBA")
    y = np.linspace(0, 1, VH)[:, None]
    a = np.clip((y - 0.2) / 0.36, 0, 1) ** 1.1 * 0.98 + np.clip((0.2 - y) / 0.2, 0, 1) * 0.85 + 0.25
    g = np.zeros((VH, VW, 4), np.uint8); g[..., :3] = NAVY; g[..., 3] = (np.clip(np.repeat(a, VW, 1), 0, 1) * 255).astype(np.uint8)
    im.alpha_composite(Image.fromarray(g, "RGBA"))
    box = (70, 400, VW - 140, 560); ds, so = idx_series("CL=F", "2026-02-02", "2026-05-29", W0); _, sg = idx_series("^GSPC", "2026-02-02", "2026-05-29", W0)
    X, Y, P, _ = line_chart(im, so, box, 1, 0, 1, -20, 75, OIL, 10); line_chart(im, sg, box, 1, 0, 1, -20, 75, WHITE, 10)
    xs = X(ds.index(W0)); d = ImageDraw.Draw(im)
    for yy in range(box[1], box[1] + box[3], 22): d.line([(xs, yy), (xs, yy + 11)], fill=XRED, width=4)
    d.text((box[0], box[1] + box[3] + 24), "OIL", font=BARX(40), fill=OIL); d.text((box[0] + 90, box[1] + box[3] + 24), "S&P 500", font=BARX(40), fill=WHITE)
    d.text((box[0] + box[2], box[1] + box[3] + 24), "2026 · IRAN WAR", font=BARX(40), fill=MUTED, anchor="ra")
    n = np.random.default_rng(3).normal(0, 6, (VH, VW)).clip(-16, 16)
    im = Image.fromarray((np.asarray(im.convert("RGB"), np.float32) + n[..., None]).clip(0, 255).astype(np.uint8)).convert("RGBA")
    X0 = 76; d = ImageDraw.Draw(im)
    d.rectangle((X0, 236, X0 + 46, 242), fill=OIL)
    w_ = etext(im, (X0 + 64, 252), "MARKET MIND", BAR(44), WHITE, track=6); etext(im, (X0 + 64 + w_ + 26, 252), "WAR AND STOCKS", BAR(44), MUTED, track=6)
    if opt == "I1":
        etext(im, (X0 - 6, 1370), "BEFORE", ANTON(300), WHITE)
        etext(im, (X0 - 6, 1660), "YOU SELL", ANTON(270), XRED)
        d.rectangle((X0, 1712, X0 + 120, 1718), fill=GOLD)
        etext(im, (X0, 1800), "IRAN · OIL · STOCKS · 4 WARS", BAR(54), WHITE, track=5)
    elif opt == "I2":
        etext(im, (X0, 1150), "THE LAST IRAN WAR", BAR(56), MUTED, track=6)
        etext(im, (X0 - 8, 1440), f"OIL +{OIL_M:.1f}%", ANTON(215), OIL)
        d.rectangle((X0, 1500, X0 + 120, 1506), fill=GOLD)
        etext(im, (X0, 1600), "THEN STOCKS HIT A RECORD", BARX(78), WHITE, track=3)
    else:
        etext(im, (X0 - 8, 1420), "Sell the", SERIF(250, 900), WHITE)
        etext(im, (X0 - 8, 1660), "war?", SERIFI(260, 800), OIL)
        d.rectangle((X0, 1720, X0 + 120, 1726), fill=XRED)
        etext(im, (X0, 1810), "WHAT STOCKS DID THE LAST 4 TIMES", BAR(52), WHITE, track=4)
    _c[k] = im; return im

def sc0(t):
    c = cover_img(COVER_OPT)
    if t <= 1 / FPS: return c.copy()
    z = 1 + 0.025 * eio(clamp(t / 3.5)); w, h = int(VW / z), int(VH / z)
    return c.crop(((VW - w) // 2, (VH - h) // 2, (VW - w) // 2 + w, (VH - h) // 2 + h)).resize((VW, VH), Image.BILINEAR)

# ---------- 1: oil vs stocks, 2026 ----------
def sc1(t):
    im = photo_bg(1, t); a = scene_start(1); alpha_paste(im, panel(PW, PH), (PX, PY))
    alpha_paste(im, small("% CHANGE FROM FEB 27, 2026 CLOSE · OIL (WTI) AND S&P 500", 26, MUTED, "black"), (PX + 30, PY + 28))
    box = (PX + 40, PY + 200, PW - 220, PH - 300); ds, so = idx_series("CL=F", "2026-02-02", "2026-05-29", W0); _, sg = idx_series("^GSPC", "2026-02-02", "2026-05-29", W0)
    X, Y, P, m = line_chart(im, so, box, t, a, 1.8, -20, 75, OIL, 7); grid(im, box, Y, (-20, 0, 25, 50, 75), lambda v: f"{v:+d}%" if v else "0%")
    X, Y, Pg, mg = line_chart(im, sg, box, t, a, 1.8, -20, 75, WHITE, 7)
    d = ImageDraw.Draw(im); xs = X(ds.index(W0))
    for yy in range(box[1], box[1] + box[3], 22): d.line([(xs, yy), (xs, yy + 11)], fill=XRED, width=3)
    pop_pill(im, "FEB 28 · STRIKES", XRED, WHITE, (xs + 8, PY + 110), t, a + 0.2, 26, "l")
    io = ds.index(WL); tk = at_word(1, "oil jumped") - 0.1
    if m > io: pop_pill(im, f"OIL +{OIL_M:.1f}%", OIL, INK, (X(io) + 6, Y(so[io]) - 70), t, max(tk, a + 1.3), 28, "c")
    if mg > io: pop_pill(im, f"MAR 30 · S&P {SPX_M:.1f}%".replace("-", "−"), (200, 206, 220), INK, (X(io), Y(sg[io]) + 24), t, at_word(2, "fell") - 0.1, 26, "c")
    ir = ds.index(REC_D)
    if mg > ir: pop_pill(im, "APR 15 · RECORD", GREEN, INK, (X(ir) + 10, Y(sg[ir]) + 30), t, at_word(2, "April") - 0.1, 26, "l")
    return im

# ---------- 2: the chain ----------
def sc2(t):
    im = photo_bg(2, t)
    rows = [("Oil up", "OIL · WTI", f"${on('CL=F', W0):.0f} → ${on('CL=F', WL):.0f}", f"+{OIL_M:.1f}%", OIL),
            ("ten-year", "10-YEAR YIELD", f"{TNX0:.2f}% → {TNX1:.2f}%", f"+{(TNX1 - TNX0) * 100:.0f} BP", SKY),
            ("dollar", "US DOLLAR INDEX", f"{on('DX-Y.NYB', W0):.1f} → {on('DX-Y.NYB', WL):.1f}", f"+{DXY_M:.1f}%", GOLD)]
    for k, (wd, lab, val, ch, col) in enumerate(rows):
        tk = at_word(3, wd) - 0.15; p = eo(prog(t, tk, 0.4))
        if p <= 0: continue
        c = rrect(PW, 210, 26, (16, 22, 36, 246)); dc = ImageDraw.Draw(c); dc.rounded_rectangle([0, 0, PW - 1, 209], 26, outline=col + (255,), width=4)
        dc.rectangle((0, 30, 10, 180), fill=col); dc.text((40, 30), lab, font=font("black", 34), fill=MUTED); dc.text((40, 92), val, font=font("black", 64), fill=WHITE)
        nb = big_num(ch, 76, col); alpha_paste(c, nb, (PW - nb.width - 30, 70))
        paste_with_shadow(im, c, (PX + (1 - p) * 120, PY - 40 + k * 260), alpha=p, blur=14, off=(0, 8))
        if k: alpha_paste(im, small("↓", 44, (200, 206, 220), "black"), (VW / 2 - 12, PY - 40 + k * 260 - 50), p)
    alpha_paste(im, small("FEB 27 → MAR 30, 2026", 26, (214, 220, 232), "black"), (PX + 6, PY + 740))
    return im

# ---------- 3: winners and losers ----------
def sc3(t):
    im = photo_bg(3, t); a = scene_start(3); alpha_paste(im, panel(PW, PH), (PX, PY))
    alpha_paste(im, small("FEB 27 → MAR 30, 2026 · % CHANGE", 26, MUTED, "black"), (PX + 30, PY + 28))
    zx = PX + 560; sc_ = 15
    words = ["Energy", "Tech", "emerging", "defense"]; d = ImageDraw.Draw(im)
    d.line([(zx, PY + 110), (zx, PY + PH - 60)], fill=(90, 100, 124), width=2)
    for k, (lab, sym, r) in enumerate(SECT):
        j = 4 if k < 3 else 5; tk = at_word(j, words[k]) - 0.15 + (0.25 if k == 2 else 0) - (0.3 if k == 2 else 0); p = eo(prog(t, tk, 0.4))
        if p <= 0: continue
        y = PY + 130 + k * 150; col = GREEN if r > 0 else XRED; hl = k == 3 and t >= tk
        d = ImageDraw.Draw(im); d.text((PX + 30, y + 10), lab, font=font("black", 36), fill=WHITE); d.text((PX + 30, y + 58), sym, font=font("semi", 26), fill=MUTED)
        w = r * sc_ * p; d.rounded_rectangle([min(zx, zx + w), y, max(zx, zx + w), y + 90], 12, fill=col)
        nb = big_num(f"{r * p:+.1f}%".replace("-", "−"), 58, col); alpha_paste(im, nb, ((zx + w + 18) if r > 0 else (zx + 18), y + 12))
        if hl: ImageDraw.Draw(im).rounded_rectangle([PX + 14, y - 14, PX + PW - 14, y + 104], 18, outline=GOLD, width=4)
    if t >= at_word(5, "Down") - 0.1:
        pop_pill(im, f"LOCKHEED MARTIN {LMT_M:.0f}%".replace("-", "−"), XRED, WHITE, (PX + PW - 30, PY + PH - 70), t, at_word(5, "Down") - 0.1, 26, "r")
    return im

# ---------- 4: Hormuz reopens ----------
def sc4(t):
    im = photo_bg(4, t); a = scene_start(4); alpha_paste(im, panel(PW, PH), (PX, PY))
    alpha_paste(im, small("OIL (WTI) · DAILY CLOSE · MAR 23 – MAY 8, 2026", 26, MUTED, "black"), (PX + 30, PY + 28))
    ds = [d for d in K["^GSPC"] if "2026-03-23" <= d <= "2026-05-08"]; so = [on("CL=F", d) for d in ds]; box = (PX + 40, PY + 200, PW - 220, PH - 300)
    X, Y, P, m = line_chart(im, so, box, t, a - 0.1, 1.2, 70, 120, OIL, 8); grid(im, box, Y, (80, 100, 120), lambda v: f"${v:.0f}")
    i = ds.index("2026-04-17")
    if m > i:
        x, y = P[i]; ImageDraw.Draw(im).ellipse([x - 12, y - 12, x + 12, y + 12], fill=WHITE, outline=XRED, width=6)
        pop_pill(im, f"APR 17 · {REOPEN:.1f}%".replace("-", "−"), XRED, WHITE, (x + 20, y + 20), t, at_word(6, "oil dropped") - 0.1, 30, "l")
    return im

# ---------- 5: four wars, three months later ----------
def sc5(t):
    im = photo_bg(5, t); a = scene_start(5); alpha_paste(im, panel(PW, PH), (PX, PY))
    alpha_paste(im, small("S&P 500 · 3 MONTHS AFTER THE FIRST STRIKE", 26, MUTED, "black"), (PX + 30, PY + 28))
    order = [2, 1, 0, 3]; starts = [at_word(7, "June"), at_word(8, "Two thousand"), at_word(8, "Nineteen"), at_word(9, "Three of")]
    zx = PX + 620; sc_ = 16
    for n, k in enumerate(order):
        y, lab, r = EP3[k]; tk = starts[n] - 0.15; p = eo(prog(t, tk, 0.4))
        if p <= 0: continue
        yy = PY + 110 + k * 150; col = GREEN if r > 0 else XRED; d = ImageDraw.Draw(im)
        d.text((PX + 30, yy + 6), y, font=ANTON(64), fill=WHITE); d.text((PX + 170, yy + 22), lab, font=font("black", 26), fill=MUTED)
        w = r * sc_ * p; d.rounded_rectangle([min(zx, zx + w), yy + 76, max(zx, zx + w), yy + 124], 10, fill=col)
        nb = big_num(f"{r * p:+.0f}%".replace("-", "−"), 46, col); alpha_paste(im, nb, ((zx + w + 14) if r > 0 else (zx + 14), yy + 70))
    ImageDraw.Draw(im).line([(zx, PY + 170), (zx, PY + PH - 50)], fill=(90, 100, 124), width=2)
    if t >= at_word(7, "oil fell") - 0.1:
        pop_pill(im, "OIL −7% NEXT DAY", OIL, INK, (PX + PW - 30, PY + 110 + 2 * 150 + 10), t, at_word(7, "oil fell") - 0.1, 24, "r")
    return im

# ---------- 6: today + the question ----------
def sc6(t):
    im = photo_bg(6, t); a = scene_start(6)
    vals = [("10-YEAR", f"{TNX_NOW:.2f}%", SKY), ("OIL · WTI", f"${OIL_NOW:.0f}", OIL), ("DOLLAR", f"{DXY_NOW:.0f}", GOLD)]
    for k, (lab, v, col) in enumerate(vals):
        p = eo(prog(t, a + 0.1 + k * 0.15, 0.35)); cc = panel(320, 200, 24)
        s = small(lab, 28, MUTED, "black"); alpha_paste(cc, s, ((320 - s.width) / 2, 30)); nm = big_num(v, 80, col); alpha_paste(cc, nm, ((320 - nm.width) / 2, 80))
        paste_with_shadow(im, cc, (PX + k * 350, PY - 40 + (1 - p) * 50), alpha=p, blur=14, off=(0, 10))
    alpha_paste(im, small("TODAY · " + ASOF_LINE.split("TODAY: ")[1], 24, (214, 220, 232), "black"), (PX + 6, PY + 175))
    for k, (txt, col) in enumerate((("SELL", XRED), ("BUY THE DIP", GREEN))):
        tk = at_word(10, "would") - 0.1 + k * 0.25; p = eo(prog(t, tk, 0.35)); cc = panel(470, 200, 26)
        nm = big_num(txt, 84 if k else 110, col); alpha_paste(cc, nm, ((470 - nm.width) / 2, (200 - nm.height) / 2))
        if t >= tk - 0.05: paste_with_shadow(im, cc, (PX + k * 550, PY + 250 + (1 - p) * 60), alpha=p, blur=18, off=(0, 12))
    tq = at_word(10, "Tell")
    if t >= tq: pop_pill(im, "TELL ME BELOW ↓", GOLD, INK, (VW / 2, PY + 520), t, tq, 46, "c")
    tn = at_word(10, "Not financial")
    if t >= tn: alpha_paste(im, small("NOT FINANCIAL ADVICE", 30, (214, 220, 232), "black"), (VW / 2 - 175, PY + 640), eo(prog(t, tn, 0.3)))
    return im

SCENES = [sc0, sc1, sc2, sc3, sc4, sc5, sc6]
