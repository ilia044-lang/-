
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


def bars_rows(im, x0, y0, w, rows, t, starts, rowh=118, cover=False, durs=None):
    """JPM scenario bars. rows: (label, value, ann). starts: reveal time per row."""
    vmax = JPM[0][1]; d = ImageDraw.Draw(im)
    for k, (lab, v, ann) in enumerate(rows):
        p = 1 if cover else eio(prog(t, starts[k], (durs or [0.7] * 9)[k]))
        if t < starts[k] - 0.02 and not cover: continue
        y = y0 + k * rowh; col = GREEN if k == 0 else (XRED if v < 10000 else GOLD)
        d = ImageDraw.Draw(im); d.text((x0, y), lab, font=BARX(38) if cover else font("black", 30), fill=WHITE if k == 0 else (214, 220, 232))
        vv = 10000 + (v - 10000) * p; bw = (w - 230) * vv / vmax; d.rounded_rectangle([x0, y + 46, x0 + max(14, bw), y + 46 + 44], 10, fill=col)
        val = f"${vv:,.0f}"; d.text((x0 + max(14, bw) + 18, y + 40), val, font=ANTON(52) if cover else font("black", 46), fill=col)
    x10 = x0 + (w - 230) * 10000 / vmax; d = ImageDraw.Draw(im)
    for yy in range(int(y0 + 40), int(y0 + rowh * len(rows) - 20), 18): d.line([(x10, yy), (x10, yy + 9)], fill=(200, 206, 220), width=3)
    return x10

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
    bars_rows(im, 76, 400, VW - 152, [(l, v, a_) for l, v, a_ in JPM[:2]], 0, [0, 0], 150, cover=True)
    n = np.random.default_rng(3).normal(0, 6, (VH, VW)).clip(-16, 16)
    im = Image.fromarray((np.asarray(im.convert("RGB"), np.float32) + n[..., None]).clip(0, 255).astype(np.uint8)).convert("RGBA")
    X0 = 76; d = ImageDraw.Draw(im)
    d.rectangle((X0, 236, X0 + 46, 242), fill=GOLD)
    w_ = etext(im, (X0 + 64, 252), "MARKET MIND", BAR(44), WHITE, track=6); etext(im, (X0 + 64 + w_ + 26, 252), "S&P 500 · 2006–2025", BAR(44), MUTED, track=6)
    if opt == "T1":
        etext(im, (X0 - 6, 1330), "MISS", ANTON(300), WHITE)
        etext(im, (X0 - 6, 1630), "10 DAYS", ANTON(300), XRED)
        d.rectangle((X0, 1682, X0 + 120, 1688), fill=GOLD)
        etext(im, (X0, 1770), "$10,000 IN THE S&P 500 · J.P. MORGAN DATA", BAR(48), WHITE, track=4)
    elif opt == "T2":
        etext(im, (X0 - 6, 1330), "LESS THAN", ANTON(230), WHITE)
        etext(im, (X0 - 6, 1630), "HALF", ANTON(330), GOLD)
        d.rectangle((X0, 1682, X0 + 120, 1688), fill=XRED)
        etext(im, (X0, 1770), "MISS THE 10 BEST DAYS · 2006–2025", BAR(52), WHITE, track=5)
    else:
        etext(im, (X0 - 8, 1400), "Don't", SERIF(280, 900), WHITE)
        etext(im, (X0 - 8, 1640), "blink.", SERIFI(260, 800), GOLD)
        d.rectangle((X0, 1700, X0 + 120, 1706), fill=XRED)
        etext(im, (X0, 1790), "THE 10 BEST DAYS IN 20 YEARS", BAR(52), WHITE, track=5)
    _c[k] = im; return im

def sc0(t):
    c = cover_img(COVER_OPT)
    if t <= 1 / FPS: return c.copy()
    z = 1 + 0.025 * eio(clamp(t / 3.5)); w, h = int(VW / z), int(VH / z)
    return c.crop(((VW - w) // 2, (VH - h) // 2, (VW - w) // 2 + w, (VH - h) // 2 + h)).resize((VW, VH), Image.BILINEAR)

# ---------- 1: the JPM table as bars ----------
def sc1(t):
    im = photo_bg(1, t); a = scene_start(1); alpha_paste(im, panel(PW, PH), (PX, PY))
    alpha_paste(im, small("$10,000 IN THE S&P 500 · JAN 2, 2006 – DEC 31, 2025", 26, MUTED, "black"), (PX + 30, PY + 28))
    st = [at_word(1, "Ten thousand"), at_word(2, "Miss") , at_word(3, "Miss twenty"), at_word(3, "Miss twenty") + 0.25, at_word(3, "Miss forty")]
    x10 = bars_rows(im, PX + 30, PY + 90, PW - 60, [(l, v, a_) for l, v, a_ in JPM], t, st, 124, durs=[at_word(1, "eighty") - at_word(1, "Ten thousand"), 1.2, 0.7, 0.7, 0.7])
    if t >= at_word(3, "lost") - 0.1:
        pop_pill(im, "BELOW $10,000", XRED, WHITE, (PX + PW - 30, PY + 90 + 4 * 124 + 6), t, at_word(3, "lost") - 0.1, 26, "r")
    d = ImageDraw.Draw(im); d.text((x10, PY + PH - 50), "START $10,000", font=font("semi", 22), fill=(200, 206, 220), anchor="ma")
    return im

def day_bars(im, sc, a_d, b_d, hl, t, a, cap, lo, hi, vals):
    alpha_paste(im, panel(PW, PH), (PX, PY)); alpha_paste(im, small(cap, 26, MUTED, "black"), (PX + 30, PY + 28))
    ds = [d for d in sorted(R) if a_d <= d <= b_d]; n = len(ds); bx, by, bw, bh = PX + 40, PY + 210, PW - 170, PH - 320
    Y = lambda v: by + bh * (1 - (v - lo) / (hi - lo)); gx = bw / n; d = ImageDraw.Draw(im)
    for v in vals:
        d.line([(bx, Y(v)), (bx + bw, Y(v))], fill=GRID if v else (90, 100, 124), width=1 if v else 2); d.text((bx + bw + 14, Y(v) - 13), f"{v:+d}%" if v else "0%", font=font("semi", 24), fill=MUTED)
    X = {}
    for k, dd in enumerate(ds):
        p = eo(prog(t, a + k * 0.025, 0.25)); r = R[dd] * p; x = bx + k * gx + gx * 0.15; w = gx * 0.7; X[dd] = x + w / 2
        on = dd in hl; col = (GREEN if r > 0 else XRED) if on else ((70, 150, 110) if r > 0 else (150, 70, 80))
        if p > 0: d.rectangle([x, min(Y(0), Y(r)), x + w, max(Y(0), Y(r))], fill=col)
    for k, dd in enumerate(ds[::5]): d.text((X[dd], by + bh + 14), f"{int(dd[5:7])}/{int(dd[8:])}", font=font("semi", 22), fill=MUTED, anchor="ma")
    for dd, tk in hl.items():
        r = R[dd]; pop_pill(im, f"{_MOS[int(dd[5:7]) - 1]} {int(dd[8:])} · {r:+.1f}%".replace("-", "−"), GREEN if r > 0 else XRED, INK if r > 0 else WHITE,
                            (X[dd], Y(r) + (-62 if r > 0 else 16)), t, tk, 28, "c")
_MOS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()

# ---------- 2: March 2020 ----------
def sc2(t):
    im = photo_bg(2, t); a = scene_start(2)
    day_bars(im, 2, "2020-02-24", "2020-04-09", {"2020-03-12": at_word(5, "down") - 0.1, "2020-03-13": at_word(5, "next") - 0.1}, t, a, "S&P 500 · DAILY % CHANGE · FEB–APR 2020", -14, 12, (-12, -6, 0, 6, 12))
    return im

# ---------- 3: October 2008 ----------
def sc3(t):
    im = photo_bg(3, t); a = scene_start(3)
    day_bars(im, 3, "2008-09-22", "2008-11-07", {"2008-10-09": at_word(6, "Down") - 0.1, "2008-10-13": at_word(6, "Up eleven") - 0.1}, t, a, "S&P 500 · DAILY % CHANGE · SEP–NOV 2008", -12, 14, (-12, -6, 0, 6, 12))
    return im

# ---------- 4: 20 years of best and worst days ----------
def sc4(t):
    im = photo_bg(4, t); a = scene_start(4); alpha_paste(im, panel(PW, PH), (PX, PY))
    alpha_paste(im, small("THE 10 BEST AND 10 WORST DAYS · S&P 500 · 2006–2025", 26, MUTED, "black"), (PX + 30, PY + 28))
    bx, by, bw, bh = PX + 50, PY + 300, PW - 100, PH - 400; d0, d1 = _dt.date(2006, 1, 1), _dt.date(2026, 1, 1)
    X = lambda dd: bx + bw * (_D(dd) - d0).days / (d1 - d0).days; Y = lambda v: by + bh / 2 - v / 13 * (bh / 2); d = ImageDraw.Draw(im)
    d.line([(bx, Y(0)), (bx + bw, Y(0))], fill=(90, 100, 124), width=2)
    for yr in (2006, 2010, 2015, 2020, 2025): x = X(f"{yr}-01-01"); d.line([(x, Y(0) - 8), (x, Y(0) + 8)], fill=MUTED, width=2); d.text((x, by + bh + 16), str(yr), font=font("semi", 24), fill=MUTED, anchor="ma")
    for k, dd in enumerate(sorted(BEST + WORST)):
        p = eo(prog(t, a + 0.1 + k * 0.04, 0.3)); r = R[dd]; x = X(dd); col = GREEN if r > 0 else XRED
        if p > 0:
            lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
            dl.line([(x, Y(0)), (x, Y(r * p))], fill=col + (200,), width=6); dl.ellipse([x - 10, Y(r * p) - 10, x + 10, Y(r * p) + 10], fill=col + (255,)); im.alpha_composite(lay)
    tq = a + 1.2
    for lab, a_, b_ in (("2008–09", "2008-09-20", "2009-03-31"), ("2020", "2020-03-01", "2020-04-15")):
        q = eo(prog(t, tq, 0.4))
        if q > 0:
            x0, x1 = X(a_) - 20, X(b_) + 20; ImageDraw.Draw(im).rounded_rectangle([x0, by - 10, x1, by + bh + 4], 16, outline=GOLD + (int(255 * q),), width=4)
            pop_pill(im, lab, GOLD, INK, ((x0 + x1) / 2, by - 66), t, tq, 26, "c")
    nb = big_num("6 OF 10", 84, GOLD); alpha_paste(im, nb, (PX + 30, PY + 66), eo(prog(t, a + 1.0, 0.3)))
    s_ = small("BEST DAYS WITHIN 2 WEEKS OF A WORST DAY", 24, (214, 220, 232), "black"); alpha_paste(im, s_, (PX + 50 + nb.width, PY + 104), eo(prog(t, a + 1.0, 0.3)))
    return im

# ---------- 5: the question ----------
def sc5(t):
    im = photo_bg(5, t); a = scene_start(5)
    for k, (txt, sub, col) in enumerate((("SOLD", "AND MISSED IT", XRED), ("HELD", "THROUGH IT", GREEN))):
        tk = a + 0.1 + k * 0.25; p = eo(prog(t, tk, 0.35)); cc = panel(470, 260, 26)
        nm = big_num(txt, 120, col); alpha_paste(cc, nm, ((470 - nm.width) / 2, 90))
        s = small(sub, 30, MUTED, "black"); alpha_paste(cc, s, ((470 - s.width) / 2, 36))
        if t >= tk - 0.05: paste_with_shadow(im, cc, (PX + k * 550, PY + 120 + (1 - p) * 60), alpha=p, blur=18, off=(0, 12))
    tq = at_word(9, "Tell")
    if t >= tq: pop_pill(im, "TELL ME BELOW ↓", GOLD, INK, (VW / 2, PY + 470), t, tq, 46, "c")
    tn = at_word(9, "Not financial")
    if t >= tn: alpha_paste(im, small("NOT FINANCIAL ADVICE", 30, (214, 220, 232), "black"), (VW / 2 - 175, PY + 600), eo(prog(t, tn, 0.3)))
    return im

SCENES = [sc0, sc1, sc2, sc3, sc4, sc5]
