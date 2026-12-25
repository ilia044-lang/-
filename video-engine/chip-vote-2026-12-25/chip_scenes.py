
# ================= SCENES =================
from PIL import ImageFont, ImageEnhance
PX, PY, PW, PH = 30, 590, 1020, 760
FE = os.path.join(HERE, "..", "mw", "fonts_e"); LOGOS = os.path.join(HERE, "..", "mw", "logos")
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
    for ch_ in s: d.text((x, y), ch_, font=f, fill=fill, anchor=anchor); x += d.textlength(ch_, font=f) + track
    return x - xy[0] - track
def ewidth(s, f, track=0): return ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(s, font=f) + track * (len(s) - 1)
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
def trump_crop(w, h, fy=0.18, zoom=1.0):
    k = ("trump", w, h, fy, zoom)
    if k not in _c:
        im = Image.open(os.path.join(PH_DIR, "trump.jpg")).convert("RGB"); s_ = max(w / im.width, h / im.height) * zoom
        im = im.resize((int(im.width * s_) + 1, int(im.height * s_) + 1), Image.LANCZOS)
        x0 = (im.width - w) // 2; y0 = int((im.height - h) * fy); _c[k] = im.crop((x0, y0, x0 + w, y0 + h))
    return _c[k]
TRUMP_CRED = "PHOTO: DANIEL TOROK, THE WHITE HOUSE · PUBLIC DOMAIN"

# ---------- designed cover (frame 1 + separate file): navy E-set, Trump portrait top, type below ----------
def cover_img(opt):
    k = ("cover", opt)
    if k in _c: return _c[k]
    im = Image.new("RGBA", (VW, VH), NAVY + (255,))
    ph = trump_crop(VW, 1180, fy=0.10, zoom=1.0).convert("RGBA")
    ph = Image.fromarray(np.asarray(ImageEnhance.Brightness(ph).enhance(0.92)))
    im.alpha_composite(ph, (0, 0))
    y = np.linspace(0, 1, VH)[:, None]
    a = np.clip((y - 0.36) / 0.26, 0, 1) ** 1.2 + np.clip((0.2 - y) / 0.2, 0, 1) * 0.92
    g = np.zeros((VH, VW, 4), np.uint8); g[..., :3] = NAVY; g[..., 3] = (np.clip(np.repeat(a, VW, 1), 0, 1) * 255).astype(np.uint8)
    im.alpha_composite(Image.fromarray(g, "RGBA"))
    n = np.random.default_rng(5).normal(0, 6, (VH, VW)).clip(-16, 16)
    im = Image.fromarray((np.asarray(im.convert("RGB"), np.float32) + n[..., None]).clip(0, 255).astype(np.uint8)).convert("RGBA")
    X = 76; d = ImageDraw.Draw(im)
    d.rectangle((X, 236, X + 46, 242), fill=XRED)
    w_ = etext(im, (X + 64, 252), "MARKET MIND", BAR(44), WHITE, track=6); etext(im, (X + 64 + w_ + 26, 252), "WEEKLY BRIEF", BAR(44), MUTED, track=6)
    if opt == "K1":
        etext(im, (X - 8, 1430), "331\u20130", ANTON(330), WHITE)
        d.rectangle((X, 1484, X + 120, 1490), fill=XRED)
        etext(im, (X, 1580), "WILL HE SIGN?", BARX(96), GOLD, track=4)
    elif opt == "K2":
        etext(im, (X, 1190), "331\u20130 IN CONGRESS", BAR(56), MUTED, track=6)
        etext(im, (X - 8, 1400), "Will he", SERIF(200, 900), WHITE)
        etext(im, (X - 8, 1600), "sign it?", SERIFI(200, 800), XRED)
    else:
        lg = logo("CDNS", 120, 0.86); im.alpha_composite(lg, (X, 1100))
        etext(im, (X + 146, 1180), "CADENCE · ONE DAY", BAR(56), WHITE, track=6)
        etext(im, (X - 10, 1500), "\u221213.9%", ANTON(330), XRED)
        d.rectangle((X, 1552, X + 120, 1558), fill=GOLD)
        etext(im, (X, 1640), "WORST DAY SINCE 2008", BAR(58), WHITE, track=5)
    _c[k] = im; return im

def sc0(t):
    c = cover_img(COVER_OPT)
    if t <= 1 / FPS: return c.copy()
    z = 1 + 0.025 * eio(clamp(t / 3.5)); w, h = int(VW / z), int(VH / z)
    return c.crop(((VW - w) // 2, (VH - h) // 2, (VW - w) // 2 + w, (VH - h) // 2 + h)).resize((VW, VH), Image.BILINEAR)

# ---------- 1: the vote, as a news card ----------
def sc1(t):
    im = photo_bg(1, t); a = scene_start(1); s1 = TL["segs"][1]
    p = eo(prog(t, a - 0.1, 0.45)); c = rrect(PW, PH, 30, (14, 19, 32, 246)); d = ImageDraw.Draw(c)
    d.rounded_rectangle([0, 0, PW - 1, PH - 1], 30, outline=(60, 72, 100, 255), width=2)
    c.alpha_composite(pill_img("U.S. HOUSE · MON DEC 21", XRED, WHITE, size=30), (40, 36))
    etext(c, (40, 190), "Export Controls", SERIF(72, 800), WHITE); etext(c, (40, 272), "Modernization Act", SERIF(72, 800), WHITE)
    # the tally bar: grows 0 -> 331, NO stays empty
    q = eo(prog(t, a + 0.2, 1.2)); yes = int(331 * q)
    etext(c, (40, 420), f"{yes}", ANTON(130), (84, 214, 132)); wy = ewidth(f"{331}", ANTON(130))
    etext(c, (40 + wy + 20, 400), "YES", BARX(52), MUTED, track=4)
    etext(c, (PW - 220, 420), "0", ANTON(130), XRED); etext(c, (PW - 150, 400), "NO", BARX(52), MUTED, track=4)
    d.rounded_rectangle([40, 450, PW - 40, 482], 16, fill=(36, 44, 64)); d.rounded_rectangle([40, 450, 40 + (PW - 80) * q, 482], 16, fill=(84, 214, 132))
    etext(c, (40, 520), "101 MEMBERS DID NOT VOTE", BAR(32), MUTED, track=3)
    rows = [("blocks", "TOP AI CHIPS TO CHINA: LICENSES DENIED"), ("machines", "CHIPMAKING TOOLS: TIGHTER CONTROLS")]
    for k, (wd, txt) in enumerate(rows):
        tk = at_word(1, wd) - 0.1
        if t < tk: continue
        r = eo(prog(t, tk, 0.35)); y = 570 + k * 64
        d.rectangle((40, y + 8, 48, y + 44), fill=GOLD); etext(c, (66 + (1 - r) * 40, y + 40), txt, BARX(40), WHITE, track=2)
    paste_with_shadow(im, c, (PX, PY + (1 - p) * 60), alpha=p, blur=18, off=(0, 10))
    return im

# ---------- 2: Tuesday's damage ----------
def stock_card(sym, name, frm, to, chg, w=PW, extra=None):
    c = rrect(w, 300, 26, (16, 22, 36, 246)); d = ImageDraw.Draw(c); d.rounded_rectangle([0, 0, w - 1, 299], 26, outline=(60, 72, 100, 255), width=2)
    c.alpha_composite(logo(sym, 110), (36, 36))
    d.text((170, 44), name, font=font("black", 46), fill=WHITE); d.text((170, 104), f"{sym} · TUE DEC 22", font=font("semi", 28), fill=MUTED)
    d.text((40, 196), f"${frm:,.2f} → ${to:,.2f}", font=font("semi", 34), fill=(200, 206, 220))
    n = big_num(f"{chg:+.1f}%".replace("-", "−"), 150, XRED); c.alpha_composite(n, (w - n.width - 30, 110))
    if extra: c.alpha_composite(pill_img(extra, GOLD, INK, size=28), (40, 244))
    return c
def sc2(t):
    im = photo_bg(2, t); a = scene_start(2); t3 = TL["segs"][3]["t0"] - 0.1
    c1 = stock_card("NVDA", "NVIDIA", close_on("NVDA", MON), close_on("NVDA", TUE), NV_TUE)
    p = eo(prog(t, a, 0.4)); paste_with_shadow(im, c1, (PX + (1 - p) * 80, PY + 20), alpha=p, blur=16, off=(0, 8))
    if t >= t3:
        c2 = stock_card("CDNS", "CADENCE", close_on("CDNS", MON), close_on("CDNS", TUE), CD_TUE, extra=None)
        p2 = eo(prog(t, t3, 0.4)); paste_with_shadow(im, c2, (PX + (1 - p2) * 80, PY + 360), alpha=p2, blur=16, off=(0, 8))
        tw = at_word(3, "worst")
        if t >= tw - 0.05: pop_pill(im, "WORST DAY SINCE 2008", GOLD, INK, (VW / 2, PY + 690), t, tw, 40, "c")
    return im

# ---------- 3: Wednesday, the split (both rebased to Monday's close) ----------
def sc3(t):
    im = photo_bg(3, t); alpha_paste(im, panel(PW, PH), (PX, PY)); a = scene_start(3)
    alpha_paste(im, small("% CHANGE FROM MONDAY'S CLOSE (DEC 21)", 26, MUTED, "black"), (PX + 30, PY + 28))
    days = ["2026-12-17", "2026-12-18", MON, TUE, WED]; lab = ["THU", "FRI", "MON", "TUE", "WED"]
    box = (PX + 90, PY + 120, PW - 400, PH - 230); bx, by, bw, bh = box; lo, hi = -16, 4
    X = lambda i: bx + bw * i / (len(days) - 1); Y = lambda v: by + bh * (1 - (v - lo) / (hi - lo))
    d = ImageDraw.Draw(im); f = font("semi", 26)
    for v in (0, -5, -10, -15):
        d.line([(bx, Y(v)), (bx + bw, Y(v))], fill=(70, 82, 110) if v == 0 else GRID, width=3 if v == 0 else 1)
        d.text((bx - 14, Y(v) - 14), f"{v:+d}%" if v else "0%", font=f, fill=MUTED, anchor="ra")
    for i, l_ in enumerate(lab): d.text((X(i), by + bh + 18), l_, font=f, fill=WHITE if l_ in ("TUE", "WED") else MUTED, anchor="ma")
    m = clamp((t - a + 0.1) / 1.4) * (len(days) - 1)
    for sym, col in (("CDNS", XRED), ("NVDA", (84, 214, 132))):
        base = close_on(sym, MON); P = [(X(i), Y((close_on(sym, dd) / base - 1) * 100)) for i, dd in enumerate(days)]
        k = int(m); fr = m - k; Q = P[:k + 1] + ([(lerp(P[k][0], P[k + 1][0], fr), lerp(P[k][1], P[k + 1][1], fr))] if k + 1 < len(P) else [])
        if len(Q) > 1: d.line(Q, fill=col, width=11, joint="curve")
        x, y = Q[-1]; d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=WHITE, outline=col, width=6)
        if m >= len(days) - 1.01:
            v = (close_on(sym, WED) / base - 1) * 100; lg = logo(sym, 70); alpha_paste(im, lg, (x + 26, y - 36))
            pl = pill_img(f"{v:+.1f}%".replace("-", "−"), col, WHITE if sym == "CDNS" else INK, size=34); alpha_paste(im, pl, (x + 104, y - pl.height / 2))
    tw = at_word(4, "won back")
    if t >= tw: pop_pill(im, f"NVDA WED {NV_WED:+.1f}%", (84, 214, 132), INK, (PX + 40, PY + 74), t, tw, 32)
    tc = at_word(4, "Cadence")
    if t >= tc: pop_pill(im, f"CDNS WED {CD_WED:+.1f}%", (60, 72, 100), WHITE, (PX + 420, PY + 74), t, tc, 32)
    return im

# ---------- 4: why: Nvidia's $0 vs KLA's China share ----------
def sc4(t):
    im = photo_bg(4, t); a = scene_start(4); t6 = TL["segs"][6]["t0"] - 0.1
    c = rrect(PW, 340, 26, (16, 22, 36, 246)); d = ImageDraw.Draw(c); d.rounded_rectangle([0, 0, PW - 1, 339], 26, outline=(60, 72, 100, 255), width=2)
    c.alpha_composite(logo("NVDA", 96), (36, 34)); d.text((150, 46), "NVIDIA OUTLOOK", font=font("black", 40), fill=WHITE); d.text((150, 96), "CFO COLETTE KRESS · NOV 2026", font=font("semi", 26), fill=MUTED)
    n = big_num("$0", 170, GOLD); c.alpha_composite(n, (PW - n.width - 40, 26))
    etext(c, (40, 230), "\u201cno China data center compute", SERIFI(50, 600), WHITE); etext(c, (40, 296), "revenue in our forward outlook\u201d", SERIFI(50, 600), WHITE)
    p = eo(prog(t, a, 0.4)); paste_with_shadow(im, c, (PX, PY + (1 - p) * 60), alpha=p, blur=16, off=(0, 8))
    if t >= t6:
        k = rrect(PW, 360, 26, (16, 22, 36, 246)); dk = ImageDraw.Draw(k); dk.rounded_rectangle([0, 0, PW - 1, 359], 26, outline=(60, 72, 100, 255), width=2)
        k.alpha_composite(logo("KLAC", 96), (36, 34)); dk.text((150, 46), "KLA", font=font("black", 40), fill=WHITE); dk.text((150, 96), "CHIPMAKING EQUIPMENT", font=font("semi", 26), fill=MUTED)
        q = eo(prog(t, t6 + 0.3, 0.9)); R = 120; cx, cy = PW - 200, 190
        dk.ellipse([cx - R, cy - R, cx + R, cy + R], outline=(40, 50, 72), width=34)
        if q > 0: dk.arc([cx - R, cy - R, cx + R, cy + R], -90, -90 + 360 * 0.30 * q, fill=XRED, width=34)
        nm = big_num(f"{round(30 * q)}%", 74, WHITE); k.alpha_composite(nm, (int(cx - nm.width / 2), int(cy - nm.height / 2)))
        dk.text((40, 200), "REVENUE FROM CHINA", font=font("black", 40), fill=WHITE); dk.text((40, 252), "FISCAL 2026 · ABOUT 30%", font=font("semi", 30), fill=MUTED)
        dk.text((40, 300), f"TUE {KL_TUE:+.1f}%  ·  WED {KL_WED:+.1f}%".replace("-", "−"), font=font("semi", 28), fill=(200, 206, 220))
        p2 = eo(prog(t, t6, 0.4)); paste_with_shadow(im, k, (PX, PY + 380 + (1 - p2) * 60), alpha=p2, blur=16, off=(0, 8))
    return im

# ---------- 5: the twist: not signed ----------
def sc5(t):
    im = photo_bg(5, t); a = scene_start(5); t8 = TL["segs"][8]["t0"] - 0.1
    pw, ph = 470, 560; por = trump_crop(pw, ph, fy=0.12, zoom=1.0).convert("RGBA"); m = rrect(pw, ph, 26, (255, 255, 255, 255)); por.putalpha(m.getchannel("A"))
    p = eo(prog(t, a, 0.45)); paste_with_shadow(im, por, (PX, PY + (1 - p) * 50), alpha=p, blur=18, off=(0, 10))
    alpha_paste(im, small(TRUMP_CRED, 18, (200, 206, 220)), (PX + 4, PY + ph + 8), p)
    x2 = PX + pw + 30; w2 = PW - pw - 30
    tq = at_word(7, "warned"); t8 = TL["segs"][8]["t0"] - 0.1
    if t >= tq - 0.05:
        q = eo(prog(t, tq, 0.4)); c = rrect(w2, 330, 22, (16, 22, 36, 246)); dc = ImageDraw.Draw(c)
        new = t >= t8
        dc.rectangle((30, 40, 90, 46), fill=(84, 214, 132) if new else GOLD)
        lines_ = ["\u201cI won't veto it.", "We can live", "with it.\u201d"] if new else ["\u201clikely cause a", "large-scale trade", "war, and worse\u201d"]
        r = eo(prog(t, t8, 0.35)) if new else 1
        for j, ln in enumerate(lines_): etext(c, (30 + (1 - r) * 30, 120 + j * 62), ln, SERIFI(50, 700), WHITE)
        dc.text((30, 290), "TRUMP TO NBC · DEC 24" if new else "TRUMP TO THE WSJ", font=font("semi", 24), fill=MUTED)
        paste_with_shadow(im, c, (x2, PY + 230 + (1 - q) * 40), alpha=q, blur=14, off=(0, 8))
    ts = at_word(7, "flipped")
    if t >= ts - 0.05:
        q = back(prog(t, ts, 0.35)); st = pill_img("WILL SIGN", (84, 214, 132), INK, size=56); s_ = scaled(st, lerp(1.4, 1, q))
        alpha_paste(im, s_, (x2 + (w2 - s_.width) / 2, PY + 40 + (st.height - s_.height) / 2), min(1, q * 3))
        sm = small("NOT SIGNED YET · DEC 25", 26, MUTED, "black"); alpha_paste(im, sm, (x2 + (w2 - sm.width) / 2, PY + 150), min(1, q * 3))
    if t >= t8:
        y = PY + 600
        steps = [("TUE DEC 22", "\u201cWE'LL SEE\u201d", (60, 72, 100)), ("THEN", "\u201cTRADE WAR\u201d", (60, 72, 100)), ("THU DEC 24", "\u201cI'LL SIGN IT\u201d", (46, 150, 92))]
        for j, (h1, h2, col) in enumerate(steps):
            qq = eo(prog(t, t8 + j * 0.35, 0.35))
            if qq <= 0: continue
            c = rrect(318, 150, 20, col + (245,)); dc = ImageDraw.Draw(c)
            dc.text((159, 30), h1, font=font("black", 30), fill=WHITE, anchor="ma"); dc.text((159, 86), h2, font=font("semi", 28), fill=(236, 240, 248), anchor="ma")
            paste_with_shadow(im, c, (PX + j * 351, y + (1 - qq) * 40), alpha=qq, blur=12, off=(0, 6))
    return im

# ---------- 6: the question ----------
def sc6(t):
    im = photo_bg(6, t); a = scene_start(6)
    for k, (txt, sub, col) in enumerate((("SIGN", "YES", (84, 214, 132)), ("VETO", "NO", XRED))):
        tk = a + 0.1 + k * 0.25; p = eo(prog(t, tk, 0.35)); c = panel(470, 300, 26)
        nm = big_num(txt, 120, col); nm = scaled(nm, min(1, 420 / nm.width)); alpha_paste(c, nm, ((470 - nm.width) / 2, 100))
        s = small(sub, 34, MUTED, "black"); alpha_paste(c, s, ((470 - s.width) / 2, 36))
        if t >= tk - 0.05: paste_with_shadow(im, c, (PX + k * 550, PY + 60 + (1 - p) * 60), alpha=p, blur=18, off=(0, 12))
    tq = at_word(9, "Tell")
    if t >= tq: pop_pill(im, "TELL ME BELOW ↓", GOLD, INK, (VW / 2, PY + 430), t, tq, 50, "c")
    tn = at_word(9, "Not")
    if t >= tn:
        c = small("NOT FINANCIAL ADVICE · EDUCATIONAL ONLY", 32, WHITE, "black"); alpha_paste(im, c, ((VW - c.width) / 2, PY + 560), min(1, (t - tn) / 0.2))
    tm = TL["segs"][10]["t0"]
    if t >= tm - 0.05: pop_pill(im, "MARKET WEEK · SAT DEC 26", (40, 50, 76), WHITE, (VW / 2, PY + 640), t, tm, 40, "c")
    return im

SCENES = [sc0, sc1, sc2, sc3, sc4, sc5, sc6]
