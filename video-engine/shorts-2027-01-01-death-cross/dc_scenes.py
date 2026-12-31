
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

N_SHOW = 260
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
    # the real S&P 500 50-day and 200-day averages, last ~year, crossing on Dec 29
    n0 = len(G) - N_SHOW; box = (70, 420, VW - 140, 520); a50 = list(G50[n0:]); a200 = list(G200[n0:])
    lo = min(min(a50), min(a200)) * 0.985; hi = max(max(a50), max(a200)) * 1.01
    _, Y, P2, _ = line_chart(im, a200, box, 1, 0, 1, lo, hi, SKY, 10)
    X, Y, P5, _ = line_chart(im, a50, box, 1, 0, 1, lo, hi, GOLD, 10)
    i = ix[CROSS_D] - n0; xmark(im, X(i), Y(G50[ix[CROSS_D]]), XRED, 26)
    d = ImageDraw.Draw(im); d.text((box[0], box[1] + box[3] + 24), "50-DAY", font=BARX(40), fill=GOLD); d.text((box[0] + 150, box[1] + box[3] + 24), "200-DAY", font=BARX(40), fill=SKY)
    d.text((box[0] + box[2], box[1] + box[3] + 24), "S&P 500", font=BARX(40), fill=MUTED, anchor="ra")
    n = np.random.default_rng(3).normal(0, 6, (VH, VW)).clip(-16, 16)
    im = Image.fromarray((np.asarray(im.convert("RGB"), np.float32) + n[..., None]).clip(0, 255).astype(np.uint8)).convert("RGBA")
    X0 = 76; d = ImageDraw.Draw(im)
    d.rectangle((X0, 236, X0 + 46, 242), fill=XRED)
    w_ = etext(im, (X0 + 64, 252), "MARKET MIND", BAR(44), WHITE, track=6); etext(im, (X0 + 64 + w_ + 26, 252), "WEEKLY BRIEF", BAR(44), MUTED, track=6)
    if opt == "D1":
        etext(im, (X0 - 6, 1370), "DEATH", ANTON(300), WHITE)
        etext(im, (X0 - 6, 1660), "CROSS", ANTON(300), XRED)
        d.rectangle((X0, 1712, X0 + 120, 1718), fill=GOLD)
        etext(im, (X0, 1800), "S&P 500 + DOW · SAME DAY · DEC 29", BAR(54), WHITE, track=5)
    elif opt == "D2":
        etext(im, (X0, 1150), "AFTER A DEATH CROSS", BAR(56), MUTED, track=6)
        etext(im, (X0 - 8, 1440), "+30%", ANTON(290), GREEN)
        etext(im, (X0 - 8, 1700), "OR −41%?", ANTON(250), XRED)
        d.rectangle((X0, 1750, X0 + 120, 1756), fill=GOLD)
        etext(im, (X0, 1830), "S&P 500 · ONE YEAR LATER", BAR(52), WHITE, track=5)
    else:
        etext(im, (X0 - 8, 1420), "Sell", SERIF(280, 900), WHITE)
        etext(im, (X0 - 8, 1660), "or hold?", SERIFI(240, 800), GOLD)
        d.rectangle((X0, 1720, X0 + 120, 1726), fill=XRED)
        etext(im, (X0, 1810), "S&P 500 DEATH CROSS · DEC 29", BAR(52), WHITE, track=5)
    _c[k] = im; return im

def sc0(t):
    c = cover_img(COVER_OPT)
    if t <= 1 / FPS: return c.copy()
    z = 1 + 0.025 * eio(clamp(t / 3.5)); w, h = int(VW / z), int(VH / z)
    return c.crop(((VW - w) // 2, (VH - h) // 2, (VW - w) // 2 + w, (VH - h) // 2 + h)).resize((VW, VH), Image.BILINEAR)

def ma_panel(im, rows, m50, m200, name, sub, y0, h, t, t0, fmt):
    alpha_paste(im, panel(PW, h), (PX, y0)); d = ImageDraw.Draw(im)
    d.text((PX + 30, y0 + 24), name, font=font("black", 40), fill=WHITE); d.text((PX + 30, y0 + 74), sub, font=font("semi", 24), fill=MUTED)
    n0 = len(rows) - 140; a50 = list(m50[n0:]); a200 = list(m200[n0:]); box = (PX + 40, y0 + 120, PW - 220, h - 150)
    lo = min(min(a50), min(a200)) * 0.995; hi = max(max(a50), max(a200)) * 1.004
    line_chart(im, a200, box, t, t0, 1.0, lo, hi, SKY, 6); X, Y, P, m = line_chart(im, a50, box, t, t0, 1.0, lo, hi, GOLD, 6)
    grid(im, box, Y, [], fmt)
    i = [d_ for d_, _ in rows].index(CROSS_D) - n0
    if m >= len(P):
        xmark(im, X(i), Y(m50[i + n0]), XRED, 14)
        pop_pill(im, "DEATH CROSS · DEC 29", XRED, WHITE, (X(i) - 30, y0 + 30), t, t0 + 1.0, 28, "r")

# ---------- 1: two indexes, same day ----------
def sc1(t):
    im = photo_bg(1, t); a = scene_start(1)
    ma_panel(im, G, G50, G200, "S&P 500", "50-DAY VS 200-DAY AVERAGE", PY - 40, 380, t, a + 0.05, lambda v: f"{v:,.0f}")
    ma_panel(im, DJ, D50, D200, "DOW JONES", "50-DAY VS 200-DAY AVERAGE", PY + 370, 380, t, a + 0.35, lambda v: f"{v:,.0f}")
    return im

# ---------- 2: what it is ----------
def sc2(t):
    im = photo_bg(2, t); a = scene_start(2); alpha_paste(im, panel(PW, PH), (PX, PY))
    alpha_paste(im, small("S&P 500 · 2026 · DAILY CLOSE AND AVERAGES", 26, MUTED, "black"), (PX + 30, PY + 28))
    n0 = ix[[d for d, _ in G if d >= "2026-01-01"][0]]; box = (PX + 40, PY + 200, PW - 220, PH - 300)
    pr = [c for _, c in G[n0:]]; a50 = list(G50[n0:]); a200 = list(G200[n0:])
    lo, hi = 6400, 7800
    X, Y, P, m = line_chart(im, pr, box, t, a - 0.1, 1.2, lo, hi, (120, 130, 150), 3)
    grid(im, box, Y, (6600, 7000, 7400, 7800), lambda v: f"{v:,.0f}")
    t5 = at_word(2, "fifty") - 0.1; t2 = at_word(2, "two-hundred") - 0.1
    line_chart(im, a50, box, t, t5, 0.9, lo, hi, GOLD, 8); line_chart(im, a200, box, t, t2, 0.9, lo, hi, SKY, 8)
    if t >= t5: pop_pill(im, "50-DAY", GOLD, INK, (PX + 40, PY + 110), t, t5, 30, "l")
    if t >= t2: pop_pill(im, "200-DAY", SKY, INK, (PX + 220, PY + 110), t, t2, 30, "l")
    i = ix[CROSS_D] - n0; tx = t2 + 0.8
    if t >= tx:
        xmark(im, X(i), Y(G50[ix[CROSS_D]]), XRED, 16)
        pop_pill(im, "DEC 29 · DEATH CROSS", XRED, WHITE, (X(i) - 10, Y(G50[ix[CROSS_D]]) + 40), t, tx, 30, "r")
    return im

def after_panel(im, sc, d0, r_end, col, t, a, cap):
    alpha_paste(im, panel(PW, PH), (PX, PY)); i = ix[d0]; rows = G[i:i + 253]
    ser = [(c / rows[0][1] - 1) * 100 for _, c in rows]
    alpha_paste(im, small(cap, 26, MUTED, "black"), (PX + 30, PY + 28))
    lo, hi = (-10, 42) if r_end > 0 else (-50, 10); box = (PX + 40, PY + 230, PW - 220, PH - 330)
    vals = (0, 10, 20, 30) if r_end > 0 else (-40, -30, -20, -10, 0)
    X, Y, P, m = line_chart(im, ser, box, t, a + 0.05, 1.6, lo, hi, col, 8)
    grid(im, box, Y, vals, lambda v: f"{v:+d}%" if v else "0%")
    d = ImageDraw.Draw(im); d.line([(box[0], Y(0)), (box[0] + box[2], Y(0))], fill=(90, 100, 124), width=2)
    xmark(im, P[0][0], P[0][1], XRED, 14)
    pop_pill(im, f"{mdy(d0).upper()} · DEATH CROSS", XRED, WHITE, (P[0][0] + 6, P[0][1] + (40 if r_end > 0 else -84)), t, a + 0.2, 28, "l")
    v = ser[min(m, len(ser)) - 1]; nb = big_num(f"{v:+.0f}%".replace("-", "−"), 120, col); alpha_paste(im, nb, (PX + PW - nb.width - 30, PY + 70))
    if m >= len(P):
        x, y = P[-1]; d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=WHITE, outline=col, width=6)
        pop_pill(im, f"1 YEAR LATER · {r_end:+.1f}%".replace("-", "−"), col, INK if r_end > 0 else WHITE, (x - 16, y + 34 if r_end < 0 else y + 120), t, a + 1.7, 28, "r")

# ---------- 3: April 2025 ----------
def sc3(t):
    im = photo_bg(3, t); a = scene_start(3)
    after_panel(im, 3, A25, A25_R, GREEN, t, at_word(4, "A year") - 0.3, "S&P 500 · % CHANGE AFTER THE APR 2025 CROSS"); return im

# ---------- 4: December 2007 ----------
def sc4(t):
    im = photo_bg(4, t); a = scene_start(4)
    after_panel(im, 4, D07, D07_R, XRED, t, at_word(5, "A year") - 0.3, "S&P 500 · % CHANGE AFTER THE DEC 2007 CROSS"); return im

# ---------- 5: every cross since 1980 ----------
def sc5(t):
    im = photo_bg(5, t); a = scene_start(5); alpha_paste(im, panel(PW, PH), (PX, PY))
    alpha_paste(im, small("S&P 500 · 1 YEAR AFTER EACH DEATH CROSS SINCE 1980", 26, MUTED, "black"), (PX + 30, PY + 28))
    n = len(HIST); bx, by, bw, bh = PX + 40, PY + 200, PW - 160, PH - 320; lo, hi = -45, 60
    Y = lambda v: by + bh * (1 - (v - lo) / (hi - lo)); gx = bw / n; d = ImageDraw.Draw(im)
    for v in (-40, -20, 0, 20, 40):
        d.line([(bx, Y(v)), (bx + bw, Y(v))], fill=GRID if v else (90, 100, 124), width=1 if v else 2)
        if v < 40: d.text((bx + bw + 14, Y(v) - 13), f"{v:+d}%" if v else "0%", font=font("semi", 24), fill=MUTED)
    up = 0
    for k, (d0, r) in enumerate(HIST):
        p = eo(prog(t, a + 0.1 + k * 0.05, 0.3)); x = bx + k * gx + gx * 0.18; w = gx * 0.64; col = GREEN if r > 0 else XRED
        if p <= 0: continue
        h = Y(r * p); d.rectangle([x, min(Y(0), h), x + w, max(Y(0), h)], fill=col)
        up += (r > 0 and p > 0.9)
        if k % 3 == 0 or d0 in (A25, D07): d.text((x + w / 2, by + bh + 14), "'" + d0[2:4], font=font("semi", 22), fill=WHITE if d0 in (A25, D07) else MUTED, anchor="ma")
    for d0, r, col in ((D07, D07_R, XRED), (A25, A25_R, GREEN)):
        k = [h_[0] for h_ in HIST].index(d0); x = bx + k * gx + gx / 2
        pop_pill(im, f"{r:+.0f}%".replace("-", "−"), col, INK if r > 0 else WHITE, (x, Y(r) + (-60 if r > 0 else 20)), t, a + 1.4, 26, "c")
    nb = big_num(f"{up} OF {n} HIGHER", 64, GREEN); alpha_paste(im, nb, (PX + 30, PY + 70))
    return im

# ---------- 6: the question ----------
def sc6(t):
    im = photo_bg(6, t); a = scene_start(6)
    for k, (txt, sub, col) in enumerate((("SELL", "ON THE CROSS", XRED), ("HOLD", "THROUGH IT", GREEN))):
        tk = a + 0.1 + k * 0.25; p = eo(prog(t, tk, 0.35)); cc = panel(470, 260, 26)
        nm = big_num(txt, 120, col); alpha_paste(cc, nm, ((470 - nm.width) / 2, 90))
        s = small(sub, 30, MUTED, "black"); alpha_paste(cc, s, ((470 - s.width) / 2, 36))
        if t >= tk - 0.05: paste_with_shadow(im, cc, (PX + k * 550, PY + 120 + (1 - p) * 60), alpha=p, blur=18, off=(0, 12))
    tq = at_word(9, "Tell")
    if t >= tq: pop_pill(im, "TELL ME BELOW ↓", GOLD, INK, (VW / 2, PY + 470), t, tq, 46, "c")
    tn = at_word(9, "Not financial")
    if t >= tn: alpha_paste(im, small("NOT FINANCIAL ADVICE", 30, (214, 220, 232), "black"), (VW / 2 - 175, PY + 600), eo(prog(t, tn, 0.3)))
    return im

SCENES = [sc0, sc1, sc2, sc3, sc4, sc5, sc6]
