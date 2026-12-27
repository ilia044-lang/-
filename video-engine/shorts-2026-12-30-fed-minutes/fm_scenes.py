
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


def warsh(h):
    k = ("warsh", h)
    if k in _c: return _c[k]
    w = Image.open(os.path.join(PH_DIR, "warsh_cut.png")).convert("RGBA"); bb = w.getbbox(); w = w.crop(bb)
    w = w.resize((int(w.width * h / w.height), h), Image.LANCZOS); _c[k] = w; return w

def cover_img(opt):
    k = ("cover", opt)
    if k in _c: return _c[k]
    ph = Image.open(os.path.join(PH_DIR, "eccles.jpg")).convert("RGB")
    s_ = max(VW / ph.width, 1250 / ph.height); ph = ph.resize((int(ph.width * s_) + 1, int(ph.height * s_) + 1), Image.LANCZOS)
    x0 = (ph.width - VW) // 2; ph = ph.crop((x0, 0, x0 + VW, 1250))
    ph = ImageEnhance.Color(ph).enhance(0.45); ph = ImageEnhance.Brightness(ph).enhance(0.5)
    im = Image.new("RGB", (VW, VH), NAVY); im.paste(ph, (0, 0)); im = im.convert("RGBA")
    y = np.linspace(0, 1, VH)[:, None]
    a = np.clip((y - 0.22) / 0.40, 0, 1) ** 1.1 * 0.98 + np.clip((0.2 - y) / 0.2, 0, 1) * 0.85
    g = np.zeros((VH, VW, 4), np.uint8); g[..., :3] = NAVY; g[..., 3] = (np.clip(np.repeat(a, VW, 1), 0, 1) * 255).astype(np.uint8)
    im.alpha_composite(Image.fromarray(g, "RGBA"))
    wr = warsh(1010); im.alpha_composite(wr, (VW - wr.width + 70, 1190 - wr.height))
    fade = np.zeros((VH, VW, 4), np.uint8); fade[..., :3] = NAVY; yy = np.arange(VH)[:, None]
    fade[..., 3] = (np.clip((yy - 1000) / 190, 0, 1) * 255).astype(np.uint8).repeat(VW, 1); im.alpha_composite(Image.fromarray(fade, "RGBA"))
    n = np.random.default_rng(3).normal(0, 6, (VH, VW)).clip(-16, 16)
    im = Image.fromarray((np.asarray(im.convert("RGB"), np.float32) + n[..., None]).clip(0, 255).astype(np.uint8)).convert("RGBA")
    X = 76; d = ImageDraw.Draw(im)
    d.rectangle((X, 236, X + 46, 242), fill=GOLD)
    w_ = etext(im, (X + 64, 252), "MARKET MIND", BAR(44), WHITE, track=6); etext(im, (X + 64 + w_ + 26, 252), "FED MINUTES", BAR(44), MUTED, track=6)
    etext(im, (X, 330), "DEC 30", BARX(70), WHITE, track=4)
    if opt == "F1":
        etext(im, (X - 6, 1450), "HIKE", ANTON(300), WHITE)
        etext(im, (X - 6, 1720), "AGAIN?", ANTON(270), XRED)
        d.rectangle((X, 1760, X + 120, 1766), fill=GOLD)
    elif opt == "F2":
        etext(im, (X - 10, 1560), f"{ODDS}%", ANTON(420), GOLD)
        d.rectangle((X, 1610, X + 120, 1616), fill=XRED)
        etext(im, (X, 1700), "ODDS OF A JANUARY HIKE", BAR(60), WHITE, track=5)
    else:
        etext(im, (X - 8, 1480), "Third", SERIF(260, 900), WHITE)
        etext(im, (X - 8, 1710), "hike?", SERIFI(250, 800), GOLD)
        d.rectangle((X, 1760, X + 120, 1766), fill=XRED)
    etext(im, (X, 1858), "PHOTOS: KEVIN WARSH, ECCLES BUILDING · FEDERAL RESERVE · PUBLIC DOMAIN", BAR(26), (120, 130, 150), track=3)
    if DRAFT: etext(im, (VW - 300, 1760), "DRAFT", BARX(70), XRED, track=6)
    _c[k] = im; return im

def sc0(t):
    c = cover_img(COVER_OPT)
    if t <= 1 / FPS: return c.copy()
    z = 1 + 0.025 * eio(clamp(t / 3.5)); w, h = int(VW / z), int(VH / z)
    return c.crop(((VW - w) // 2, (VH - h) // 2, (VW - w) // 2 + w, (VH - h) // 2 + h)).resize((VW, VH), Image.BILINEAR)

import datetime as _dt
def _dn(s): return _dt.date.fromisoformat(s).toordinal()

# ---------- 1: the rate path ----------
def sc1(t):
    im = photo_bg(1, t); a = scene_start(1); alpha_paste(im, panel(PW, PH), (PX, PY))
    alpha_paste(im, small("FED FUNDS TARGET · UPPER BOUND", 26, MUTED, "black"), (PX + 30, PY + 28))
    bx, by, bw, bh = PX + 40, PY + 170, PW - 200, PH - 270; d0, d1 = _dn("2022-01-01"), _dn("2027-03-01"); lo, hi = 0, 6
    X = lambda s: bx + bw * (_dn(s) - d0) / (d1 - d0); Y = lambda v: by + bh * (1 - (v - lo) / (hi - lo)); d = ImageDraw.Draw(im)
    for v in (0, 2, 4, 6): d.line([(bx, Y(v)), (bx + bw, Y(v))], fill=GRID, width=1); d.text((bx + bw + 14, Y(v) - 13), f"{v}%", font=font("semi", 24), fill=MUTED)
    for yr in range(2022, 2028): x = X(f"{yr}-01-01"); d.text((x + 6, by + bh + 12), str(yr), font=font("semi", 24), fill=MUTED)
    P = [(X("2022-01-01"), Y(0.25))]
    for s, l, h in RATES: P += [(X(s), P[-1][1]), (X(s), Y(h))]
    P.append((X("2026-12-30"), Y(4.25)))
    m = max(2, int(len(P) * clamp((t - a + 0.1) / 1.5)))
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).line(P[:m], fill=GOLD + (255,), width=7); im.alpha_composite(lay)
    ts = at_word(1, "second") - 0.1
    if t >= ts:
        for s, lab, k in (("2026-09-17", "SEP +0.25", 0), ("2026-12-10", "DEC 9 +0.25 → 4.25%", 1)):
            x, y = X(s), Y([h for ss, l, h in RATES if ss == s][0]); d = ImageDraw.Draw(im); d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=WHITE, outline=GREEN, width=6)
            pop_pill(im, lab, GREEN, INK, (x - 20, y - 64 - k * 70), t, ts + k * 0.35, 28, "r")
    tv = at_word(1, "twelve") - 0.1
    if t >= tv: pop_pill(im, "VOTE 12–0", (40, 56, 70), WHITE, (bx + 30, Y(5.5) - 10), t, tv, 34, "l")
    return im

# ---------- 2: the dots ----------
def sc2(t):
    im = photo_bg(2, t); a = scene_start(2); alpha_paste(im, panel(PW, PH), (PX, PY))
    alpha_paste(im, small("FED OFFICIALS' MEDIAN RATE FOR END-2027", 26, MUTED, "black"), (PX + 30, PY + 28))
    base = PY + PH - 120; sc_ = 72
    for k, (lab, v, col, tk) in enumerate((("DEC 9", DOT27_DEC, GOLD, a), ("SEPTEMBER", DOT27_SEP, (150, 160, 182), at_word(2, "September") - 0.1))):
        p = eo(prog(t, tk, 0.6))
        if p <= 0: continue
        x = PX + 120 + k * 430; h = v * sc_ * p; d = ImageDraw.Draw(im)
        d.rounded_rectangle([x, base - h, x + 300, base], 18, fill=col)
        nb = big_num(f"{v:.1f}%", 96, col); alpha_paste(im, nb, (x + (300 - nb.width) / 2, base - h - nb.height - 14))
        s = small(lab, 30, WHITE, "black"); alpha_paste(im, s, (x + (300 - s.width) / 2, base + 24))
    tm = at_word(2, "September") + 0.6
    if t >= tm: pop_pill(im, "+0.5 = TWO MORE HIKES", XRED, WHITE, (PX + PW - 40, PY + 96), t, tm, 34, "r")
    return im

# ---------- 3/4: minutes quote cards ----------
def wrap(txt, fnt, maxw):
    out, line = [], ""
    for w_ in txt.split():
        tt = (line + " " + w_).strip()
        if ewidth(tt, fnt) > maxw and line: out.append(line); line = w_
        else: line = tt
    return out + [line]

def quote_card(f, p):
    c = rrect(PW, 640, 26, (246, 243, 234, 255)); dc = ImageDraw.Draw(c)
    dc.rectangle((0, 0, PW, 10), fill=(26, 52, 96)); dc.text((40, 38), "MINUTES OF THE FEDERAL OPEN MARKET COMMITTEE", font=font("black", 26), fill=(26, 52, 96))
    dc.text((40, 76), "DECEMBER 8–9, 2026 · RELEASED DEC 30", font=font("semi", 24), fill=(110, 116, 130))
    dc.line([(40, 120), (PW - 40, 120)], fill=(200, 196, 186), width=2)
    etext(c, (30, 250), "\u201c", SERIF(150, 900), (190, 160, 90))
    fnt = SERIF(50, 600); y = 230; hl = f.get("hl", "")
    for ln in wrap(f["quote"], fnt, PW - 170)[:6]:
        if hl and hl in f["quote"]:
            pass
        etext(c, (110, y), ln, fnt, (20, 24, 34)); y += 68
    if hl:
        # underline the highlighted phrase where it lands
        y = 230
        for ln in wrap(f["quote"], fnt, PW - 170)[:6]:
            for part in [hl] if hl in ln else []:
                x0 = 110 + ewidth(ln[:ln.index(part)], fnt); dc.rectangle([x0, y + 10, x0 + ewidth(part, fnt), y + 18], fill=GOLD)
            y += 68
    dc.text((40, 590), f["kicker"], font=font("black", 24), fill=(190, 50, 50))
    return c

def sc_quote(j):
    def sc(t):
        im = photo_bg(j, t); a = scene_start(j); f = F["findings"][j - 3]
        p = eo(prog(t, a - 0.1, 0.5)); c = quote_card(f, p)
        paste_with_shadow(im, c, (PX, PY - 20 + (1 - p) * 70), alpha=p, blur=18, off=(0, 12))
        return im
    return sc
sc3 = sc_quote(3); sc4 = sc_quote(4)

# ---------- 5: market reaction ----------
def sc5(t):
    im = photo_bg(5, t); a = scene_start(5)
    alpha_paste(im, small("MOVE " + F["moves_window"] + " · DEC 30", 30, WHITE, "black"), (PX + 10, PY - 40))
    for k, (name, sym, v, unit) in enumerate(F["moves"]):
        tk = a + k * 0.3; p = eo(prog(t, tk, 0.4))
        if p <= 0: continue
        c = rrect(PW, 200, 24, (16, 22, 36, 246)); dc = ImageDraw.Draw(c); dc.rounded_rectangle([0, 0, PW - 1, 199], 24, outline=(60, 72, 100, 255), width=2)
        c.alpha_composite(pill_img(sym, (40, 56, 70), WHITE, size=34), (30, 70)); dc.text((200, 76), name, font=font("black", 40), fill=WHITE)
        good = v > 0 if unit == "%" else v < 0; col = GREEN if good else XRED
        txt = (f"{v:+.2f}%" if unit == "%" else f"{v:+.2f} PT").replace("-", "−")
        nb = big_num(txt, 84, col); c.alpha_composite(nb, (PW - nb.width - 30, (200 - nb.height) // 2))
        paste_with_shadow(im, c, (PX + (1 - p) * 90, PY + 30 + k * 240), alpha=p, blur=14, off=(0, 8))
    return im

# ---------- 6: January odds ----------
def sc6(t):
    im = photo_bg(6, t); a = scene_start(6); alpha_paste(im, panel(PW, 640), (PX, PY))
    alpha_paste(im, small("FOMC DECISION · " + NEXT_MTG + ", 2027", 28, MUTED, "black"), (PX + 30, PY + 30))
    q = eo(prog(t, a, 1.0)); nb = big_num(f"{ODDS * q:.0f}%", 230, GOLD); alpha_paste(im, nb, (PX + 30, PY + 90))
    alpha_paste(im, small("ODDS OF A 25 BP HIKE", 34, WHITE, "black"), (PX + 40, PY + 100 + nb.height))
    bx, by, bw = PX + 40, PY + 470, PW - 80; d = ImageDraw.Draw(im)
    d.rounded_rectangle([bx, by, bx + bw, by + 80], 20, fill=(60, 70, 92)); d.rounded_rectangle([bx, by, bx + bw * ODDS / 100 * q, by + 80], 20, fill=GOLD)
    d.text((bx + 24, by + 22), "HIKE → 4.25%–4.50%", font=font("black", 32), fill=INK)
    d.text((bx + bw - 24, by + 22), f"HOLD {100 - ODDS}%", font=font("black", 32), fill=WHITE, anchor="ra")
    return im

# ---------- 7: the question ----------
def sc7(t):
    im = photo_bg(7, t); a = scene_start(7)
    for k, (txt, sub, col) in enumerate((("HIKE", "IN JANUARY", XRED), ("HOLD", "WAIT AND SEE", GREEN))):
        tk = a + k * 0.25; p = eo(prog(t, tk, 0.35)); cc = panel(470, 300, 26)
        nm = big_num(txt, 130, col); alpha_paste(cc, nm, ((470 - nm.width) / 2, 100))
        s = small(sub, 30, MUTED, "black"); alpha_paste(cc, s, ((470 - s.width) / 2, 40))
        if t >= tk - 0.05: paste_with_shadow(im, cc, (PX + k * 550, PY + 60 + (1 - p) * 60), alpha=p, blur=18, off=(0, 12))
    tq = at_word(7, "Tell")
    if t >= tq: pop_pill(im, "TELL ME BELOW ↓", GOLD, INK, (VW / 2, PY + 470), t, tq, 46, "c")
    tn = at_word(7, "Not")
    if t >= tn:
        s = small("NOT FINANCIAL ADVICE · EDUCATIONAL ONLY", 30, WHITE, "black"); alpha_paste(im, s, ((VW - s.width) / 2, PY + 570), min(1, (t - tn) / 0.2))
    return im

SCENES = [sc0, sc1, sc2, sc3, sc4, sc5, sc6, sc7]
