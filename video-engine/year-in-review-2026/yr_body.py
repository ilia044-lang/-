# ---- 2026 year in review: scenes (exec'd inside render_yr.py) ----
exec(open(os.path.join(HERE, "yr_generic.py")).read())
import yr_data as YD
from yr_data import pc
import datetime as _dt
ASOF_TXT = "DATA AS OF " + _dt.date.fromisoformat(YD.ASOF).strftime("%b %d, %Y").upper() + " CLOSE"
CAPY = 850
def ser(sym, d0="2025-12-31", d1="2099"): return [(d, c) for d, c in HIST[sym] if d0 <= d <= d1]
SRC_Y = "YAHOO FINANCE DAILY CLOSES · OWN CALCULATION"

# ---------- video B-roll: frames pre-extracted by `render_yr.py prep` ----------
FR = os.path.join(MED, "frames")
VIDS = {"b2": ("b2_epicfury.webm", "B-2 takeoff, Operation Epic Fury: U.S. Air Force · Public domain", 2),
        "b2r": ("b2_return.webm", "B-2 Spirit: SrA Devan Halstead, U.S. Air Force · Public domain", 3),
        "warshv": ("warsh_sworn.webm", "Warsh sworn in, May 22, 2026: The White House · Public domain", 1),
        "pump": ("pumpjack.webm", "Pumpjack: TurnOnTheNight · CC BY-SA 4.0", 2),
        "dcv": ("datacenter_airship.webm", "Utah Data Center: Electronic Frontier Foundation · CC BY 4.0", 2)}
def vid_ok(k): return os.path.isdir(os.path.join(FR, k)) and len(os.listdir(os.path.join(FR, k))) > 30
def prep():
    for k, (f, _, ss_) in VIDS.items():
        src = os.path.join(MED, f); out = os.path.join(FR, k)
        if not os.path.exists(src) or vid_ok(k): continue
        os.makedirs(out, exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(ss_), "-t", "14", "-i", src, "-vf", f"fps=30,scale={int(W*1.08)}:{int(H*1.08)}:force_original_aspect_ratio=increase,crop={int(W*1.08)}:{int(H*1.08)}",
                        "-q:v", "3", os.path.join(out, "%04d.jpg")]); print("frames", k, len(os.listdir(out)))
def vid_bg(k, g, t0, dark=0.5, tint=(8, 12, 26), left=True, fallback="nyse"):
    if not vid_ok(k): return photo_bg(fallback, g, t0, t0 + 8, dark=dark, tint=tint, left=left), PH[fallback][1]
    fs = sorted(os.listdir(os.path.join(FR, k))); n = len(fs); j = int(max(0, g - t0) * 30) % (2 * n - 2); j = j if j < n else 2 * n - 2 - j
    big = Image.open(os.path.join(FR, k, fs[j])).convert("RGB"); z = 1 + 0.04 * clamp((g - t0) / 8)
    cx, cy = big.width / 2, big.height / 2; hw, hh = min(cx, W / (2 * z)), min(cy, H / (2 * z)); im = big.resize((W, H), Image.BILINEAR, box=(cx - hw, cy - hh, cx + hw, cy + hh))
    im = Image.blend(im, Image.new("RGB", (W, H), tint), dark).convert("RGBA")
    im.alpha_composite(grad_mask(0, 180, 0.0, 0.6, top=True)); im.alpha_composite(grad_mask(640, 1080, 0.0, 0.8))
    if left: im.alpha_composite(hgrad(0, 1100, 0.7, 0.0))
    return im.convert("RGB"), VIDS[k][1]

def bg(i, key, g, dark=0.6, blur=0, left=True, fy=0.5):
    if key.startswith("@"):
        vk, _, fb = key[1:].partition("|")
        if vid_ok(vk) or not fb: return vid_bg(vk, g, S0(i), dark=dark, left=left)
        key = fb
    k = ph_or(*key.split(","))
    return fade_bg(k, g, i, dark=dark, blur=blur, left=left, fy=fy), PH[k][1]

# ---------- target bars (18 Reuters targets) ----------
def targets_viz(base, g, t0, show_actual=None, hl=(), x0=150, y0=250, w=1620, h=540, title="YEAR-END 2026 S&P 500 TARGETS · REUTERS, DEC 24, 2025"):
    d = ImageDraw.Draw(base); lo, hi_ = 6600, 8300
    pan = rrect(w + 60, h + 120, 24, (12, 18, 32, 232)); alpha_paste(base, pan, (x0 - 30, y0 - 70))
    label(base, title, x0, y0 - 52, 26, MUTED, "black")
    def yy(v): return y0 + h - (v - lo) / (hi_ - lo) * (h - 40)
    for v in (7000, 7500, 8000):
        d.line([(x0 + 70, yy(v)), (x0 + w, yy(v))], fill=(60, 72, 100), width=1); d.text((x0, yy(v) - 14), f"{v:,}", font=font("semi", 22), fill=MUTED)
    n = len(YD.TARGETS); bw = (w - 110) / n
    for k, (nm, v) in enumerate(YD.TARGETS):
        p = eo(prog(g, t0 + k * 0.06, 0.45))
        if p <= 0: continue
        x = x0 + 90 + k * bw; top = yy(lo + (v - lo) * p)
        col = (90, 104, 136)
        if show_actual is not None and g >= show_actual: col = RED if v > YD.SPX else GREEN
        if nm in hl: col = HONEY if show_actual is None or g < show_actual else col
        d.rounded_rectangle([x + 6, top, x + bw - 6, yy(lo)], 6, fill=col)
        lab = Image.new("RGBA", (300, 44), (0, 0, 0, 0)); ImageDraw.Draw(lab).text((0, 6), nm.upper(), font=font("black", 26), fill=(10, 14, 26) if col != (90, 104, 136) else IVORY)
        lab = lab.rotate(90, expand=True, resample=Image.BICUBIC).crop((0, 0, 44, 300))
        hh = int(min(300, yy(lo) - top - 16))
        if hh > 40: alpha_paste(base, lab.crop((0, 300 - hh, 44, 300)), (x + bw / 2 - 20, yy(lo) - hh - 12), min(1, p * 2))
        if p >= 1 and (nm in hl or v in (7100, 8100)): d.text((x + bw / 2, top - 30), f"{v:,}", font=font("black", 22), fill=IVORY, anchor="ma")
    if show_actual is not None and g >= show_actual:
        p = eo(prog(g, show_actual, 0.6)); ya = yy(YD.SPX); xa = x0 + 70 + (w - 70) * p
        d.line([(x0 + 70, ya), (xa, ya)], fill=HONEY, width=6)
        if p > 0.9: alpha_paste(base, pill_img(f"S&P 500 CLOSE · {YD.SPX:,.0f}", HONEY, INK, size=28), (x0 + 200, ya - 64))
    return yy

def stock_chip(sym):
    return logo(sym, 56) if os.path.exists(os.path.join(LOGOS, sym + ".png")) else chip(sym, _IDX, 50)

# ================= COLD OPEN =================
def sc0(g):
    i = 0; base = navy(g)
    targets_viz(base, g, STARTS[i] + 0.1, show_actual=cap(i, 1)[0] - 0.3)
    t1 = cap(i, 1)[0]
    if g >= t1 + 0.6: slam(base, stamp_img(f"{YD.MISS_HIGH} OF 18", "MISSED THE S&P 500 IN 2026", RED, size=150), 860, 330, g, t1 + 0.6, rot=-4)
    overlays(base, g, i, src="REUTERS · YAHOO FINANCE", cap_y=CAPY + 40)
    return base
def flipcard(base, x, y, a, b, colb, g, t0, tf, w=520, h=300, lab=""):
    p = prog(g, t0, 0.4)
    if p <= 0: return
    f = clamp((g - tf) / 0.35); show_b = f >= 0.5; sx = abs(math.cos(f * math.pi)) if 0 < f < 1 else 1
    card = ledger(w, h, colb if show_b else (120, 130, 160)); d = ImageDraw.Draw(card)
    d.text((30, 26), lab, font=font("black", 30), fill=MUTED)
    txt = b if show_b else a; col = colb if show_b else IVORY; fs = 110
    while d.textlength(txt, font=font("black", fs)) > w - 60: fs -= 6
    d.text((w / 2, h / 2 + 30), txt, font=font("black", fs), fill=col, anchor="mm")
    if show_b: d.text((w - 30, 30), "REALITY", font=font("black", 24), fill=colb, anchor="ra")
    else: d.text((w - 30, 30), "FORECAST", font=font("black", 24), fill=MUTED, anchor="ra")
    c2 = card.resize((max(4, int(w * sx)), h), Image.BILINEAR)
    paste_with_shadow(base, c2, (x + (w - c2.width) / 2, y + lerp(40, 0, eo(p))), alpha=min(1, p * 3))
def sc1(g):
    i = 1; base, cr = bg(i, "wallst", g, dark=0.7, blur=3, left=False)
    flipcard(base, 150, 260, "RATE CUTS", "2 HIKES", RED, g, STARTS[i], at_word(i, "hiked"), lab="FED")
    flipcard(base, 700, 260, "$58 OIL", pc(YD.WTI_Y, 0), RED, g, at_word(i, "Cheap"), at_word(i, "jumped"), lab="OIL")
    flipcard(base, 1250, 260, "$150K BTC", f"${YD.BTC/1000:.0f}K", RED, g, at_word(i, "Bitcoin"), at_word(i, "under"), lab="BITCOIN")
    overlays(base, g, i, cred=cr, cap_y=CAPY)
    return base
def sc2(g):
    i = 2; base, cr = bg(i, "nyse", g, dark=0.72, blur=4, left=False)
    items = [("THE CALLS", "called"), ("5 SHOCKS", "five shocks"), ("SCORECARD", "scorecard"), ("2027 + DATES", "watch")]
    for k, (s, wd_) in enumerate(items):
        t0 = at_word(i, wd_) - 0.2; p = eo(prog(g, t0, 0.4))
        if p <= 0: continue
        card = ledger(380, 200, HONEY if k == 3 else None); d = ImageDraw.Draw(card)
        d.text((30, 26), f"{k+1:02d}", font=font("black", 56), fill=HONEY); d.text((30, 116), s, font=font("black", 40), fill=IVORY)
        paste_with_shadow(base, card, (150 + k * 410, 300 + lerp(60, 0, p)), alpha=min(1, p * 3))
    overlays(base, g, i, cred=cr, cap_y=CAPY)
    return base
# ================= THE CALLS =================
def sc3(g):
    i = 3; base, cr = bg(i, "nyse", g, dark=0.62)
    news2(base, "REUTERS", "DEC 24, 2025", "What to expect in 2026: brokerage forecasts for S&P 500", 120, 230, g, STARTS[i] + 0.3, w=980, accent=(255, 128, 0), kind="FACTBOX")
    t1 = cap(i, 1)[0]
    if g >= t1 - 0.1 or g >= S0(i) + 4: pop_in(base, tile("S&P 500", "6,845", IVORY, "CLOSE · DEC 31, 2025", w=520, h=250), 1240, 260, g, min(t1, S0(i) + 4))
    overlays(base, g, i, src="REUTERS VIA BNN BLOOMBERG", cred=cr, cap_y=CAPY)
    return base
def sc4(g):
    i = 4; base = navy(g)
    targets_viz(base, g, STARTS[i] + 0.1, hl=("Goldman", "Morgan Stanley", "Deutsche") if g >= at_word(i, "Goldman") else ())
    if g >= at_word(i, "Not one"): slam(base, stamp_img("0 OF 18", "EXPECTED A DOWN YEAR", HONEY, size=110), 600, 300, g, at_word(i, "Not one"), rot=-4)
    overlays(base, g, i, src="REUTERS, DEC 24, 2025", cap_y=CAPY + 40)
    return base
def sc5(g):
    i = 5; base, cr = bg(i, "eccles2,eccles", g, dark=0.62)
    pop_in(base, tile("FED PROJECTION", "1 CUT", HONEY, "SEP · DEC 10, 2025", w=480, h=250), 140, 250, g, STARTS[i] + 0.2)
    t1 = cap(i, 1)[0]
    pop_in(base, tile("BRENT FORECASTS", "$55–65", IVORY, "JPM · EIA · CITI · BARCLAYS", w=520, h=250), 690, 250, g, t1)
    pop_in(base, tile("10-YEAR FORECASTS", "~4%", IVORY, "UBS · DB · HSBC · JPM", w=480, h=250), 1280, 250, g, at_word(i, "ten-year"))
    overlays(base, g, i, src="FED SEP · BANK OUTLOOKS, DEC 2025", cred=cr, cap_y=CAPY)
    return base
def sc6(g):
    i = 6; base, cr = bg(i, "times", g, dark=0.66)
    t1 = cap(i, 1)[0]
    if g < t1 + 0.2:
        pop_in(base, tile("JPMORGAN · GOLD", "$5,055", HONEY, "BY Q4 2026 · OCT 23, 2025", w=600, h=260), 200, 250, g, STARTS[i] + 0.2)
        pop_in(base, tile("STANDARD CHARTERED · BTC", "$150K", HONEY, "END-2026 · DEC 2025", w=640, h=260), 1000, 250, g, at_word(i, "Standard"))
    else:
        bigtxt(base, "THEN CAME", W / 2, 230, 110, IVORY, g, t1 + 0.1, ha="center")
        bigtxt(base, "FEBRUARY", W / 2, 400, 200, RED, g, at_word(i, "February") - 0.05, ha="center")
    overlays(base, g, i, src="KITCO · THE BLOCK", cred=cr, cap_y=CAPY)
    return base
# ================= FIVE SHOCKS =================
def shock_tag(base, n, g, t0, txt):
    p = eo(prog(g, t0, 0.35))
    if p <= 0: return
    im = pill_img(f"SHOCK {n} / 5 · {txt}", RED, WHITE, size=34); alpha_paste(base, im, (lerp(-im.width, 120, p), 180))
def sc7(g):
    i = 7; base, cr = bg(i, "epic_kc135,f35", g, dark=0.45)
    shock_tag(base, 1, g, S0(i) + 1.6, "WAR")
    slam(base, stamp_img("FEB 28", "U.S. + ISRAEL STRIKE IRAN", RED, size=150), 560, 400, g, at_word(i, "February") + 0.2, rot=-3)
    t1 = cap(i, 1)[0]
    if g >= t1 - 0.2:
        m = portrait(ph_or("hormuz2", "hormuz"), 620, 440, 0.5, 0.5); paste_with_shadow(base, m, (1180, 220), alpha=eo(prog(g, t1, 0.4)))
        if g >= at_word(i, "nearly"): alpha_paste(base, pill_img("HORMUZ: ~1/5 OF WORLD OIL", HONEY, INK, size=30), (1200, 680))
    overlays(base, g, i, src="NPR · AP", cred=cr + ("  |  " + PH[ph_or("hormuz2", "hormuz")][1] if g >= t1 else ""), cap_y=CAPY)
    return base
def indexed(sym, d0, d1):
    s = ser(sym, d0, d1); b = s[0][1]; return [(d, v / b * 100) for d, v in s]
_W8 = LChart("war", indexed("CL=F", "2026-02-20", "2026-04-30"), box=(150, 300, 1060, 760), yr=(170, 85), yticks=[100, 125, 150], yfmt=lambda v: f"{v-100:+.0f}%",
             xlab=[("FEB 27", "2026-02-27"), ("MAR 30", "2026-03-30"), ("APR 15", "2026-04-15")])
_S8 = indexed("^GSPC", "2026-02-20", "2026-04-30")
def sc8(g):
    i = 8; base, cr = bg(i, "@pump|pumpjack", g, dark=0.7)
    lay, P = _W8.render(g, STARTS[i] + 0.1, 3.0, col=ORANGE)
    lc2 = LChart("war", _S8, box=_W8.box, yr=_W8.yr); P2 = lc2.pts(max(2, int(len(_S8) * eio(prog(g, STARTS[i] + 0.1, 3.0)) + 0.999))); draw_line(lay, P2, IVORY, w=5)
    dot_label(lay, _W8.pt("2026-03-30"), "OIL +53.5%", ORANGE, dy=-90, g=g, t0=at_word(i, "fifty-three"))
    dot_label(lay, lc2.pt("2026-03-30"), "S&P −7.8%", IVORY, dy=60, g=g, t0=at_word(i, "fell almost"))
    if g >= at_word(i, "April"): dot_label(lay, lc2.pt("2026-04-15"), "APR 15 RECORD", GREEN, dy=-140, g=g, t0=at_word(i, "April"))
    if g >= at_word(i, "reopened"): dot_label(lay, _W8.pt("2026-04-17"), "HORMUZ OPEN · OIL −11%", HONEY, dy=-80, dx=-120, g=g, t0=at_word(i, "reopened"))
    base = compose(base, lay)
    label(base, "OIL (WTI) VS S&P 500 · INDEXED TO FEB 27", 150, 246, 26, MUTED, "black")
    te = at_word(i, "Energy")
    if g >= te - 0.2:
        hbars(base, g, [("XLE", "ENERGY", 10.8), ("QQQ", "TECH", -8.1), ("ITA", "DEFENSE", -13.5)], [te, at_word(i, "Tech fell"), at_word(i, "defense")], x0=1100, y0=320, bw=620, rh=90, scale=20, title="FEB 27 → MAR 30")
    overlays(base, g, i, src=SRC_Y + " · AP", cred=cr, cap_y=CAPY + 30)
    return base
def sc9(g):
    i = 9; base = navy(g)
    S = ser("^GSPC", "2026-02-20", "2026-06-15"); lc = LChart("s9", S, box=(200, 300, 1720, 760), yticks=[6400, 6800, 7200], xlab=[("FEB 28", "2026-02-27"), ("MAR 30", "2026-03-30"), ("APR 15", "2026-04-15"), ("JUN", "2026-06-01")])
    lay, P = lc.render(g, STARTS[i], 2.2, col=GREEN, fill_from=6200)
    dot_label(lay, lc.pt("2026-02-27"), "WAR STARTS", RED, dy=-110, g=g, t0=STARTS[i] + 0.3)
    dot_label(lay, lc.pt("2026-04-15"), "NEW HIGH · 6 WEEKS LATER", GREEN, dy=-100, g=g, t0=at_word(i, "new high"))
    base = compose(base, lay); label(base, "S&P 500 · FEB → JUN 2026", 200, 246, 26, MUTED, "black")
    overlays(base, g, i, src=SRC_Y, cap_y=CAPY + 30)
    return base
def rate_steps(base, g, t0, x0=980, y0=230, w=820, h=470):
    alpha_paste(base, rrect(w + 40, h + 100, 24, (12, 18, 32, 232)), (x0 - 20, y0 - 60)); label(base, "FED FUNDS TARGET (UPPER BOUND)", x0 + 10, y0 - 44, 24, MUTED, "black")
    steps = [("JAN–AUG", 3.75, IVORY), ("SEP 16", 4.00, RED), ("DEC 9", 4.25, RED)]; d = ImageDraw.Draw(base)
    for k, (lab, v, col) in enumerate(steps):
        p = eo(prog(g, t0 + k * 0.5, 0.45))
        if p <= 0: continue
        x = x0 + 30 + k * (w / 3); top = y0 + h - (v - 3.0) / 1.5 * (h - 60) * p
        d.rounded_rectangle([x, top, x + w / 3 - 60, y0 + h], 10, fill=col); d.text((x + (w / 3 - 60) / 2, top - 46), f"{v:.2f}%", font=font("black", 36), fill=col, anchor="ma")
        d.text((x + (w / 3 - 60) / 2, y0 + h + 10), lab, font=font("xbold", 24), fill=MUTED, anchor="ma")
def sc10(g):
    i = 10; base, cr = bg(i, "@warshv|warsh3", g, dark=0.42)
    shock_tag(base, 2, g, S0(i) + 0.2, "THE FED")
    if g >= at_word(i, "Warsh"): slide_in(base, name_plate("KEVIN WARSH", "FED CHAIR · SWORN IN MAY 22, 2026", HONEY, w=640), 120, 620, g, at_word(i, "Warsh"))
    t1 = cap(i, 1)[0]
    if g >= at_word(i, "September") - 0.6: rate_steps(base, g, at_word(i, "September") - 0.3)
    overlays(base, g, i, src="FEDERAL RESERVE · AXIOS · FOX BUSINESS", cred=cr, cap_y=CAPY + 40)
    return base
def sc11(g):
    i = 11; base, cr = bg(i, "eccles2,eccles", g, dark=0.66)
    flipcard(base, 240, 280, "1 CUT", "2 HIKES", RED, g, STARTS[i], at_word(i, "brought"), w=640, h=320, lab="2026")
    pop_in(base, tile("FED FUNDS NOW", "4.00–4.25%", HONEY, "AFTER DEC 9, 2026", w=640, h=320), 1040, 280, g, at_word(i, "now sits"))
    overlays(base, g, i, src="FEDERAL RESERVE", cred=cr, cap_y=CAPY)
    return base
_T12 = LChart("tnx", ser("^TNX"), box=(150, 300, 1760, 760), yticks=[4.0, 4.5, 5.0, 5.5], yfmt=lambda v: f"{v:.1f}%",
              xlab=[("JAN", "2026-01-02"), ("APR", "2026-04-01"), ("JUL", "2026-07-01"), ("OCT", "2026-10-01"), ("DEC", "2026-12-01")])
def sc12(g):
    i = 12; base = navy(g)
    lay, P = _T12.render(g, STARTS[i] + 0.3, 4.0, col=BLUE, fill_from=3.7)
    dot_label(lay, _T12.pt("2026-01-02"), f"START {YD.TNX0:.2f}%", IVORY, dy=-90, dx=60, g=g, t0=STARTS[i] + 0.5)
    dot_label(lay, _T12.pt(YD.TNX_HI[0]), f"OCT {YD.TNX_HI[1]:.2f}%", RED, dy=-90, g=g, t0=at_word(i, "touched"))
    dot_label(lay, _T12.pt(YD.ASOF), f"END {YD.TNX:.2f}%", HONEY, dy=70, dx=-120, g=g, t0=at_word(i, "ends"))
    base = compose(base, lay); label(base, "10-YEAR TREASURY YIELD · 2026", 150, 246, 26, MUTED, "black"); shock_tag(base, 3, g, S0(i) + 0.2, "BONDS")
    overlays(base, g, i, src=SRC_Y, cap_y=CAPY + 30)
    return base
def sc13(g):
    i = 13; base, cr = bg(i, "datacenter,dc", g, dark=0.7, blur=3)
    bigtxt(base, "HIGHER YIELDS", W / 2, 240, 120, BLUE, g, STARTS[i] + 0.1, ha="center")
    bigtxt(base, "=", W / 2, 390, 100, IVORY, g, STARTS[i] + 0.5, ha="center")
    bigtxt(base, "LOWER VALUATIONS", W / 2, 500, 120, RED, g, at_word(i, "worth less"), ha="center")
    if g >= at_word(i, "shock number four"): alpha_paste(base, pill_img("NEXT: SHOCK 4 · THE AI CRASH", HONEY, INK, size=34), (W / 2 - 280, 700))
    overlays(base, g, i, cred=cr, cap_y=CAPY + 40)
    return base
_S14 = LChart("spx", ser("^GSPC"), box=(150, 300, 1760, 760), yr=(8250, 6200), yticks=[6500, 7000, 7500, 8000],
              xlab=[("JAN", "2026-01-02"), ("APR", "2026-04-01"), ("JUL", "2026-07-01"), ("OCT", "2026-10-01"), ("DEC", "2026-12-01")])
def sc14(g):
    i = 14; base, cr = bg(i, "nyse", g, dark=0.8, blur=5, left=False)
    lay = _S14.static().copy(); d = ImageDraw.Draw(lay)
    tb = at_word(i, "At that moment")
    for nm, v in YD.TARGETS:
        if g >= tb: d.line([(_S14.box[0] + 90, _S14.y(v)), (_S14.box[2], _S14.y(v))], fill=(RED if v > YD.SPX_HI[1] else GREEN) + (90,), width=2)
    lay, P = _S14.render(g, STARTS[i] + 0.1, 3.0, col=HONEY, lay=lay)
    dot_label(lay, _S14.pt("2026-10-06"), "OCT 6 · 7,819 RECORD", GREEN, dy=-80, g=g, t0=at_word(i, "October sixth") + 0.6)
    base = compose(base, lay); label(base, "S&P 500 · 2026 · LINES = THE 18 TARGETS", 150, 246, 26, MUTED, "black"); shock_tag(base, 4, g, S0(i) + 0.2, "THE AI CRASH")
    if g >= tb + 0.6: slam(base, stamp_img(f"{YD.BEAT_OCT} OF 18", "TARGETS BEATEN · OCT 6", GREEN, size=96), 1150, 640, g, tb + 0.6, rot=-3)
    overlays(base, g, i, src=SRC_Y + " · REUTERS", cred=cr, cap_y=CAPY + 30)
    return base
_S15 = LChart("s15", ser("^GSPC", "2026-09-15"), box=(150, 300, 1760, 760), yticks=[6800, 7200, 7600], xlab=[("OCT", "2026-10-01"), ("NOV", "2026-11-02"), ("DEC", "2026-12-01")])
def sc15(g):
    i = 15; base, cr = bg(i, "datacenter,nvda", g, dark=0.72)
    lay, P = _S15.render(g, STARTS[i] + 0.1, 3.0, col=HONEY)
    dot_label(lay, _S15.pt("2026-11-05"), "NOV 5 · −4.4%", RED, dy=-100, g=g, t0=at_word(i, "November fifth"))
    dot_label(lay, _S15.pt("2026-11-20"), "NOV 20 · −3.7%", RED, dy=20, dx=170, g=g, t0=at_word(i, "twentieth"))
    base = compose(base, lay); label(base, "S&P 500 · SEP 15 → DEC 31", 150, 246, 26, MUTED, "black")
    overlays(base, g, i, src=SRC_Y + " · AP · NPR", cred=cr, cap_y=CAPY + 30)
    return base
def sc16(g):
    i = 16; base, cr = bg(i, "nvcampus" if ph_ok("nvcampus") else "nvda", g, dark=0.66)
    try:
        cut = cutout("huang", 640, fade=200); rim_paste(base, cut, (1240, H - cut.height - 120)); cr = cr + "  |  " + CRED["huang"]
    except Exception: pass
    for k, (dt, txt, col, wd_) in enumerate([("NOV 12", "RESIGNS", RED, "resigned"), ("NOV 23", "BACK AS CEO", GREEN, "back in")]):
        t0 = at_word(i, wd_) - 0.1
        if g >= t0: pop_in(base, tile(dt, txt, col, "JENSEN HUANG · NVIDIA", w=480, h=230), 140 + k * 520, 240, g, t0)
    t1 = cap(i, 1)[0]
    if g >= t1: pop_in(base, tile("S&P 500 · NOV 23", "+4.7%", GREEN, "BEST DAY OF 2026", w=560, h=230), 140, 520, g, t1 + 0.3)
    overlays(base, g, i, src="TECHCRUNCH · NVIDIA · YAHOO FINANCE", cred=cr, cap_y=CAPY)
    return base
_N17 = LChart("nvda", ser("NVDA", "2026-07-01"), box=(150, 300, 1160, 760), yticks=[120, 160, 200, 240], yfmt=lambda v: f"${v:.0f}", xlab=[("JUL", "2026-07-01"), ("OCT", "2026-10-01"), ("DEC", "2026-12-01")])
def sc17(g):
    i = 17; base, cr = bg(i, "nvda", g, dark=0.76, blur=4)
    lay, P = _N17.render(g, STARTS[i], 2.2, col=GREEN)
    dot_label(lay, _N17.pt(YD.NVDA_PEAK[0]), f"OCT PEAK ${YD.NVDA_PEAK[1]:.0f}", GREEN, dy=-80, g=g, t0=STARTS[i] + 1.2)
    base = compose(base, lay); label(base, "NVIDIA (NVDA)", 150, 246, 26, MUTED, "black")
    pop_in(base, tile("S&P 500 FROM PEAK", f"{YD.DD[0]:.1f}%", RED, "OCT 6 → DEC 15", w=560, h=230, sym=None), 1260, 240, g, STARTS[i] + 0.4)
    pop_in(base, logo_tile("NVDA", "NVIDIA", f"{YD.NVDA_DD:.0f}%", RED, "FROM OCT PEAK", w=560, h=230), 1260, 500, g, at_word(i, "Nvidia"))
    overlays(base, g, i, src=SRC_Y, cred=cr, cap_y=CAPY + 30)
    return base
_G18 = LChart("gold", ser("GC=F"), box=(150, 310, 900, 760), yticks=[3600, 4400, 5200], yfmt=lambda v: f"${v:,.0f}", xlab=[("JAN", "2026-01-02"), ("JUL", "2026-07-01"), ("DEC", "2026-12-01")])
_B18 = LChart("btc", ser("BTC-USD"), box=(1010, 310, 1760, 760), yticks=[50000, 70000, 90000], yfmt=lambda v: f"${v/1000:.0f}K", xlab=[("JAN", "2026-01-02"), ("JUL", "2026-07-01"), ("DEC", "2026-12-01")])
def sc18(g):
    i = 18; base = navy(g)
    lay0 = _G18.static().copy(); lay0.alpha_composite(_B18.static()); lay, _ = _G18.render(g, STARTS[i] + 0.3, 2.0, col=HONEY, lay=lay0); lay, _ = _B18.render(g, at_word(i, "Bitcoin"), 2.0, col=ORANGE, lay=lay)
    dot_label(lay, _G18.pt(YD.GOLD_HI[0]), "JAN RECORD", HONEY, dy=70, dx=80, g=g, t0=STARTS[i] + 1.2)
    base = compose(base, lay); label(base, f"GOLD {pc(YD.GOLD_Y, 0)} · 2026", 150, 246, 28, HONEY, "black"); label(base, f"BITCOIN {pc(YD.BTC_Y, 0)} · 2026", 1010, 246, 28, ORANGE, "black"); shock_tag(base, 5, g, S0(i) + 0.2, "SAFE HAVENS")
    t2 = at_word(i, "dollar")
    if g >= t2 - 0.2: slam(base, stamp_img(f"DOLLAR {pc(YD.DXY_Y, 0)}", "WHAT WORKED · DXY 2026", GREEN, size=96), W / 2, 520, g, t2, rot=-3)
    overlays(base, g, i, src=SRC_Y, cap_y=CAPY + 30)
    return base
# ================= THE SCORECARD =================
def sc19(g):
    i = 19; base, cr = bg(i, "wallst", g, dark=0.7, blur=4)
    if ph_ok("nyse_floor"):
        fr = portrait("nyse_floor", 760, 500, 0.5, 0.4); paste_with_shadow(base, fr, (1040 + lerp(60, 0, eo(prog(g, S0(i) + 0.3, 0.5))), 250), alpha=eo(prog(g, S0(i) + 0.3, 0.5))); cr = PH["nyse_floor"][1] + "  |  " + cr
    t1 = cap(i, 1)[0]
    if g >= t1:
        label(base, "S&P 500 · DEC 31, 2026", 150, 250, 34, MUTED, "black")
        counter(base, 150, 300, g, at_word(i, "ends"), 6845.5, YD.SPX, dec=0, size=200, col1=HONEY)
        counter(base, 160, 540, g, at_word(i, "up"), 0, YD.SPX_Y, dec=1, size=120, suffix="%", sign=True, col1=GREEN)
    overlays(base, g, i, src=SRC_Y, cred=cr, cap_y=CAPY)
    return base
def sc20(g):
    i = 20; base = navy(g); t1 = cap(i, 1)[0]
    if g < t1 + 0.2:
        targets_viz(base, g, S0(i) - 2, show_actual=S0(i) - 1, hl=("BofA",))
    else:
        bf, cr = bg(i, "nyse", g, dark=0.75, blur=6); base = bf
        pop_in(base, quote_card("BANK OF AMERICA · SAVITA SUBRAMANIAN · DEC 2025", "\u201cA year where we see some significant multiple compression.\u201d", "TARGET 7,100 · THE ONLY ONE BELOW THE CLOSE", w=1100), 120, 240, g, t1)
        pop_in(base, logo_tile("NVDA", "NVIDIA", f"{YD.NVDA_DD:.0f}%", RED, "OCT PEAK → LOW", w=520, h=230), 1290, 300, g, at_word(i, "Ask Nvidia"))
    overlays(base, g, i, src="REUTERS · CNBC (DEC 15–22, 2025)", cap_y=CAPY + 40)
    return base
SCORE = [("S&P 500 TARGETS", f"7,100–8,100", f"{YD.SPX:,.0f}", False, 20), ("RATE CUTS", "1 CUT", "2 HIKES", False, 21), ("OIL (BRENT)", "$55–65", f"${YD.BRENT:.0f}", False, 22),
         ("10-YEAR", "3.75–4.35%", f"{YD.TNX:.2f}%", False, 23), ("GOLD (JPM)", "$5,055", f"${YD.GOLD:,.0f}", False, 24), ("BITCOIN (STANCHART)", "$150K", f"${YD.BTC/1000:.0f}K", False, 25),
         ("RECESSION (JPM 35%)", "RISK", "NONE", True, 26)]
def scoreboard(base, g, i, x0=130, y0=190, rh=78, w=1660):
    d = ImageDraw.Draw(base); alpha_paste(base, rrect(w + 40, rh * len(SCORE) + 110, 22, (10, 15, 28, 236)), (x0 - 20, y0 - 20))
    for lab, x in (("CALL", x0 + 20), ("FORECAST", x0 + 720), ("REALITY", x0 + 1100)): d.text((x, y0), lab, font=font("black", 26), fill=MUTED)
    for k, (nm, f, r, ok, sc) in enumerate(SCORE):
        if sc > i: continue
        t0 = S0(sc) + 0.4 if sc == i else -1; p = eo(prog(g, t0, 0.4)) if sc == i else 1
        y = y0 + 50 + k * rh; a = min(1, p * 2)
        row = rrect(w, rh - 10, 12, (24, 32, 52, 255) if sc == i else (17, 24, 40, 255)); dd = ImageDraw.Draw(row)
        dd.text((20, 14), nm, font=font("black", 36), fill=IVORY); dd.text((720, 14), f, font=font("xbold", 36), fill=MUTED); dd.text((1100, 14), r, font=font("black", 36), fill=GREEN if ok else RED)
        alpha_paste(base, row, (x0 + lerp(60, 0, p), y), a)
        tm = at_word(sc, "Miss") if "Miss" in TL["lines"][sc]["text"] else (at_word(sc, "right") if ok else S0(sc) + 1)
        if sc < i or g >= tm:
            q = 1 if sc < i else eo(prog(g, tm, 0.25)); mk = stamp_img("✓" if ok else "✗", "", GREEN if ok else RED, size=50)
            alpha_paste(base, scaled(mk, lerp(1.6, 0.8, q)), (x0 + w - 150, y - 12), min(1, q * 2))
SCBG = {21: "eccles2,eccles", 22: "tanker2,refinery", 23: "treasury,eccles", 24: "times", 25: "nasdaq", 26: "wallst"}
def mk_score(i):
    def f(g):
        base, cr = bg(i, SCBG[i], g, dark=0.8, blur=6, left=False); scoreboard(base, g, i)
        overlays(base, g, i, src=["FED", "EIA · BANK OUTLOOKS", "BANK OUTLOOKS", "KITCO", "THE BLOCK", "JPMORGAN OUTLOOK, DEC 2025"][i - 21], cred=cr, cap_y=CAPY + 40)
        return base
    return f
for _i in range(21, 27): globals()[f"sc{_i}"] = mk_score(_i)
def sc27(g):
    i = 27; base, cr = bg(i, "capitol", g, dark=0.66)
    for k, (s, col, ph) in enumerate([("A WAR", RED, "war"), ("A NEW FED CHAIR", HONEY, "new Fed"), ("A CEO WHO QUIT", BLUE, "quits")]):
        t0 = at_word(i, ph) - 0.15; p = eo(prog(g, t0, 0.4))
        if p <= 0: continue
        card = ledger(500, 200, col); dd = ImageDraw.Draw(card); dd.text((250, 100), s, font=font("black", 46), fill=col, anchor="mm")
        card_swing(base, card, 400 + k * 560, 380, g, t0, dur=0.5, from_angle=60, tilt=0)
    if g >= cap(i, 1)[0]: alpha_paste(base, pill_img("NO ONE FORECASTS THESE", IVORY, INK, size=40), (W / 2 - 260, 600))
    overlays(base, g, i, cred=cr, cap_y=CAPY)
    return base
# ================= WINNERS & LOSERS =================
def sc28(g):
    i = 28; base, cr = bg(i, "@pump|refinery", g, dark=0.78)
    rows = [(s, n, v) for s, n, v in YD.SECTORS]
    hbars(base, g, rows, [STARTS[i] + 0.3 + k * 0.18 for k in range(len(rows))], x0=170, y0=250, bw=1450, rh=50, scale=56, title="S&P 500 SECTORS · 2026 (SPDR ETFs)")
    overlays(base, g, i, src=SRC_Y, cred=cr, cap_y=CAPY + 40)
    return base
def sc29(g):
    i = 29; t1 = cap(i, 1)[0]
    base, cr = bg(i, "moderna_hq,f35" if g < t1 else "oracle_site,nvda", g, dark=0.72)
    if g < t1:
        rows = [("MRNA", "MODERNA", YD.STK["MRNA"]), ("LMT", "LOCKHEED MARTIN", YD.STK["LMT"]), ("AAPL", "APPLE", YD.STK["AAPL"])]
        hbars(base, g, rows, [at_word(i, "Moderna"), at_word(i, "Lockheed"), at_word(i, "Apple")], x0=170, y0=280, bw=1500, rh=110, scale=60, title="WINNERS · 2026")
        if g >= at_word(i, "Moderna") + 0.5: alpha_paste(base, pill_img(f"MRNA {pc(YD.STK['MRNA'], 0)} · BAR CAPPED", ORANGE, INK, size=28), (1260, 220))
    else:
        rows = [("ORCL", "ORACLE", YD.STK["ORCL"]), ("NVDA", "NVIDIA", YD.STK["NVDA"]), ("CRWV", "COREWEAVE", YD.STK["CRWV"])]
        hbars(base, g, rows, [at_word(i, "Oracle"), at_word(i, "Nvidia"), at_word(i, "CoreWeave")], x0=170, y0=280, bw=1500, rh=110, scale=60, title="LOSERS · 2026")
    overlays(base, g, i, src=SRC_Y, cred=cr, cap_y=CAPY + 30)
    return base
def sc30(g):
    i = 30; base, cr = bg(i, "nasdaq", g, dark=0.64)
    for k, (lab, v, wd_) in enumerate([("NASDAQ", YD.NDQ_Y, "Nasdaq"), ("DOW", YD.DOW_Y, "Dow"), ("RUSSELL 2000", YD.RUT_Y, "small caps")]):
        pop_in(base, tile(lab, pc(v), GREEN if v >= 0 else RED, "FULL YEAR 2026", w=500, h=240), 140 + k * 560, 240, g, at_word(i, wd_) - 0.1)
    t1 = cap(i, 1)[0]
    if g >= t1: pop_in(base, tile("BOUGHT THE OCT 6 HIGH?", f"{(YD.SPX / YD.SPX_HI[1] - 1) * 100:.1f}%", RED, "S&P 500 · OCT 6 → DEC 31", w=760, h=230), 580, 520, g, t1 + 0.4)
    overlays(base, g, i, src=SRC_Y, cred=cr, cap_y=CAPY + 30)
    return base
# ================= 2027 =================
def sc31(g):
    i = 31; base = navy(g); d = ImageDraw.Draw(base); x0, y0, w, h = 170, 240, 1580, 470; lo, hi_ = 7000, 9200
    alpha_paste(base, rrect(w + 60, h + 140, 24, (12, 18, 32, 232)), (x0 - 30, y0 - 80)); label(base, "YEAR-END 2027 S&P 500 TARGETS", x0, y0 - 60, 28, MUTED, "black")
    def yy(v): return y0 + h - (v - lo) / (hi_ - lo) * h
    bw = w / len(YD.T27)
    for k, (nm, v) in enumerate(YD.T27):
        p = eo(prog(g, STARTS[i] + 0.3 + k * 0.25, 0.45))
        if p <= 0: continue
        x = x0 + k * bw; top = yy(lo + (v - lo) * p); col = HONEY if nm in ("JPMorgan", "Yardeni") else (110, 124, 160)
        if nm in ("Goldman", "Morgan Stanley") and g >= cap(i, 1)[0]: col = BLUE
        d.rounded_rectangle([x + 18, top, x + bw - 18, yy(lo)], 10, fill=col); d.text((x + bw / 2, top - 44), f"{v:,}", font=font("black", 34), fill=IVORY, anchor="ma")
        d.text((x + bw / 2, yy(lo) + 12), nm.upper(), font=font("xbold", 22), fill=MUTED, anchor="ma")
    ya = yy(YD.SPX); d.line([(x0, ya), (x0 + w, ya)], fill=WHITE, width=3); d.text((x0 + 10, ya - 34), f"S&P TODAY {YD.SPX:,.0f}", font=font("black", 24), fill=WHITE, anchor="la")
    if g >= at_word(i, "Not one"): slam(base, stamp_img("0 SAY DOWN", "SOUND FAMILIAR?", RED, size=90), 640, 380, g, at_word(i, "Not one"), rot=-4)
    overlays(base, g, i, src="BLOOMBERG VIA INVESTING.COM · FA MAG · INVESTINGLIVE", cap_y=CAPY + 40)
    return base
def datecard(base, x, y, day, mon, what, col, g, t0):
    p = eo(prog(g, t0, 0.4))
    if p <= 0: return
    c = ledger(440, 300, col); d = ImageDraw.Draw(c); d.text((30, 20), mon, font=font("black", 36), fill=col); d.text((30, 64), day, font=font("black", 130), fill=IVORY)
    d.text((30, 236), what, font=font("black", 34), fill=IVORY); card_swing(base, c, x + 220, y + 150, g, t0, dur=0.5, from_angle=70, tilt=0)
def sc32(g):
    i = 32; base, cr = bg(i, "nyse", g, dark=0.7, blur=3)
    datecard(base, 150, 240, "8", "FRI · JAN", "JOBS REPORT", HONEY, g, at_word(i, "January eighth") - 0.2)
    datecard(base, 740, 240, "13", "WED · JAN", "CPI INFLATION", HONEY, g, at_word(i, "January thirteenth") - 0.2)
    datecard(base, 1330, 240, "MID", "JAN", "BANK EARNINGS", BLUE, g, at_word(i, "Mid-January") - 0.2)
    overlays(base, g, i, src="BLS 2027 SCHEDULE", cred=cr, cap_y=CAPY)
    return base
def sc33(g):
    i = 33; base, cr = bg(i, "eccles2,eccles", g, dark=0.62)
    datecard(base, 150, 240, "26–27", "TUE–WED · JAN", "FIRST FED MEETING", RED, g, STARTS[i] + 0.2)
    if g >= at_word(i, "December"): pop_in(base, tile("FED MEDIAN · END-2027", "4.6%", RED, "DEC 9, 2026 PROJECTIONS · = 2 MORE HIKES", w=700, h=260), 1100, 260, g, at_word(i, "December"))
    overlays(base, g, i, src="FEDERAL RESERVE", cred=cr, cap_y=CAPY)
    return base
def sc34(g):
    i = 34; t1 = cap(i, 1)[0]
    if g < t1: base, cr = bg(i, "@b2r|carrier_hormuz,f35", g, dark=0.5)
    else: base, cr = bg(i, "datacenter,dc", g, dark=0.6)
    risks = [("1", "IRAN", "NEW STRIKES? UNCONFIRMED", RED, STARTS[i] + 0.4), ("2", "10-YEAR > 5%", f"NOW {YD.TNX:.2f}%", BLUE, at_word(i, "Two")), ("3", "AI SPENDING", "NVDA −50% FROM PEAK", HONEY, at_word(i, "Three:"))]
    for k, (n, a, b, col, t0) in enumerate(risks):
        p = eo(prog(g, t0, 0.4))
        if p <= 0: continue
        c = ledger(520, 230, col); d = ImageDraw.Draw(c); d.text((30, 20), f"RISK {n}", font=font("black", 30), fill=col); d.text((30, 70), a, font=font("black", 56), fill=IVORY); d.text((30, 170), b, font=font("xbold", 26), fill=MUTED)
        paste_with_shadow(base, c, (130 + k * 570, 260 + lerp(50, 0, p)), alpha=min(1, p * 3))
    overlays(base, g, i, src="CNBC · QUARTZ (DEC 31, 2026)", cred=cr, cap_y=CAPY)
    return base
def sc35(g):
    i = 35; base, cr = bg(i, "times", g, dark=0.7, blur=3)
    bigtxt(base, "A LIST,", 150, 200, 130, IVORY, g, at_word(i, "As a list"))
    bigtxt(base, "NOT A NUMBER", 150, 350, 130, HONEY, g, at_word(i, "As a list") + 0.3)
    for k, (s, wd_) in enumerate([("OIL HOLDS", "oil"), ("RATES HOLD", "rates"), ("AI HOLDS", "AI break")]):
        t0 = at_word(i, wd_) - 0.1
        if g >= t0: pop_in(base, tile(f"IF {s.split()[0]} BREAKS", "TARGET BREAKS", RED, None, w=600, h=160), 1180, 200 + k * 185, g, t0)
    overlays(base, g, i, cred=cr, cap_y=CAPY)
    return base
def sc36(g):
    i = 36; base, cr = bg(i, "nyse", g, dark=0.72, blur=5, left=False)
    pill(base, "WHICH 2026 CALL SURPRISED YOU MOST?", W / 2, 200, STARTS[i] + 0.1, g, bg=IVORY, fg=INK, size=50, ha="center")
    if g >= at_word(i, "comments"): pill(base, "COMMENT BELOW ↓", W / 2, 320, at_word(i, "comments"), g, bg=HONEY, fg=INK, size=44, ha="center")
    if g >= at_word(i, "educational"): pill(base, "EDUCATIONAL · NOT FINANCIAL ADVICE", W / 2, 420, at_word(i, "educational"), g, bg=(40, 48, 70), fg=WHITE, size=34, ha="center")
    if g >= at_word(i, "subscribe"):
        wm = head3d_img("MARKET MIND", size=120, top=(255, 214, 90), bot=(255, 150, 20), side=(120, 60, 0), depth=12); p = eo(prog(g, at_word(i, "subscribe"), 0.5))
        paste_with_shadow(base, wm, ((W - wm.width) / 2, 520 + lerp(40, 0, p)), alpha=p)
        pill(base, "SUBSCRIBE · MARKET WEEK EVERY SATURDAY", W / 2, 700, at_word(i, "subscribe") + 0.3, g, bg=RED, fg=WHITE, size=40, ha="center")
    overlays(base, g, i, cred=cr, caps=False)
    return base
BODY = [globals()[f"sc{k}"] for k in range(37)]
