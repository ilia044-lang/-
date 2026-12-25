# ================= CH: IF CHINA HITS BACK =================
LH = json.load(open(os.path.join(HERE, "v2", "longhist.json")))
def lh_ser(sym, d0, d1): return [(r[0], r[1]) for r in LH[sym] if d0 <= r[0] <= d1]
def lh_chg(sym, d0, d1):
    D = LH[sym]; dd = [r[0] for r in D]; c = [r[1] for r in D]
    i1 = max(k for k, x in enumerate(dd) if x <= d1); i0 = max(k for k, x in enumerate(dd) if x < d0)
    return (c[i1] / c[i0] - 1) * 100
def sc25(g):
    i = 25; base = fade_bg("g20", g, i, dark=0.72, blur=3, fy=0.4)
    slide_in(base, portrait_card("trump", "DONALD TRUMP", "SIGNS THE BILL", w=420, h=540, fy=0.1), 200, 200, g, S0(i) + 1.9)
    slide_in(base, portrait_card("xi", "XI JINPING", "HITS BACK?", w=420, h=540, fy=0.1, col=RED), 1300, 200, g, S0(i) + 2.2)
    if g >= at_word(i, "two recent") - 0.1:
        c = ledger(560, 300, HONEY); d = ImageDraw.Draw(c); d.text((280, 60), "2 RECENT TESTS", font=font("black", 50), fill=IVORY, anchor="mm")
        for k, (y, t) in enumerate([("JUL 2023", "GALLIUM · GERMANIUM"), ("OCT 2025", "RARE EARTHS")]):
            d.text((40, 130 + k * 80), y, font=font("black", 44), fill=HONEY); d.text((250, 140 + k * 80), t, font=font("xbold", 30), fill=IVORY)
        pop_in(base, c, 680, 320, g, at_word(i, "two recent") - 0.1)
    overlays(base, g, i, cred=PH["trump"][1] + "  ·  " + PH["xi"][1] + "  ·  " + PH["g20"][1], cap_y=CAPY)
    return base
def sc26(g):
    i = 26; base = navy(g); t1 = cap(i, 1)[0]
    news2(base, "NPR", "Jul 4, 2023", "China imposes export controls on two metals used in semiconductors and solar panels", 130, 170, g, STARTS[i] + 0.1, w=1000, accent=BLUE, kind="2023")
    sub = "JUN 30 → JUL 5, 2023"
    pop_in(base, tile("S&P 500", pct(lh_chg("^GSPC", "2023-07-03", "2023-07-05")), MUTED, sub, w=520, h=250), 130, 500, g, at_word(i, "barely moved") - 0.1)
    pop_in(base, logo_tile("SOXX", "CHIP INDEX", pct(lh_chg("^SOX", "2023-07-03", "2023-07-05")), RED, "SOX · " + sub, w=560, h=250) if False else tile("CHIP INDEX", pct(lh_chg("^SOX", "2023-07-03", "2023-07-05")), RED, "SOX · " + sub, w=560, h=250), 690, 500, g, at_word(i, "chip index") - 0.1)
    if g >= t1 - 0.1: pop_in(base, logo_tile("MP", "MP MATERIALS", pct(lh_chg("MP", "2023-07-03", "2023-07-05")), GREEN, sub, w=560, h=250), 1290, 500, g, t1 - 0.1)
    overlays(base, g, i, src="NPR · MOFCOM (JUL 3, 2023) · YAHOO FINANCE", cap_y=CAPY)
    return base
MPOCT = lh_ser("MP", "2025-09-15", "2025-10-31")
def sc27(g):
    i = 27; base = navy(g); t1, t2 = cap(i, 1)[0], cap(i, 2)[0]
    if g < t2 - 0.15:
        news2(base, "FORTUNE", "Oct 10, 2025", "Trump's new China tariff sparks wide sell-off, wiping 2.7% off the S&P 500", 130, 170, g, STARTS[i] + 0.1, w=1100, accent=RED, kind="2025")
        if g >= t1 - 0.1:
            day = ("2025-10-10", "2025-10-10")
            for k, (lab, sym, wd) in enumerate([("S&P 500", "^GSPC", "S and P fell"), ("CHIP INDEX", "^SOX", "chip index"), ("AMD", "AMD", "AMD"), ("NVIDIA", "NVDA", "AMD")]):
                v = lh_chg(sym, *day); t0 = at_word(i, wd) - 0.1 + (0.4 if k == 3 else 0)
                im = logo_tile(sym, lab, pct(v), RED, "FRI OCT 10, 2025", w=400, h=240) if sym in ("AMD", "NVDA") else tile(lab, pct(v), RED, "FRI OCT 10, 2025", w=400, h=240)
                pop_in(base, im, 130 + k * 430, 500, g, t0)
    else:
        ch = LChart("mpoct", MPOCT, box=(240, 230, 1680, 660), yr=(105, 45), yticks=[50, 70, 90], yfmt=lambda v: f"${v:.0f}", xlab=[("SEP 15", "2025-09-15"), ("OCT 9", "2025-10-09"), ("OCT 31", "2025-10-31")])
        lay, P = ch.render(g, t2 - 0.15, 1.4, col=GREEN, fill_from=45)
        alpha_paste(lay, logo("MP", 64), (240, 168)); label(lay, "MP MATERIALS · DAILY CLOSE · 2025", 320, 180, 32, IVORY, "black")
        dot_label(lay, ch.pt("2025-10-10"), f"OCT 10 {pct(lh_chg('MP', '2025-10-10', '2025-10-10'))}", GREEN, dx=-80, dy=-120, g=g, t0=t2 + 0.6, xmax=1850)
        dot_label(lay, ch.pt("2025-10-14"), f"OCT 9–14 {pct(lh_chg('MP', '2025-10-09', '2025-10-14'))}", GREEN, dx=60, dy=-60, g=g, t0=at_word(i, "forty percent"), xmax=1850)
        base = compose(base, lay)
    overlays(base, g, i, src="FORTUNE · AXIOS (OCT 10, 2025) · YAHOO FINANCE", cap_y=CAPY)
    return base
EXPO = [("MOST EXPOSED", "CHIP TOOLS + CHIPMAKERS", RED, ["KLAC", "LRCX", "AMAT", "NVDA", "AMD", "ASML"], "Most exposed"),
        ("OTHER SIDE", "U.S. RARE EARTH MINERS", GREEN, ["MP", "USAR"], "other side"),
        ("LESS DIRECT", "SERVICES SOLD AT HOME", BLUE, ["VZ", "V"], "Less direct")]
def sc28(g):
    i = 28; base = navy(g)
    for k, (h, sub, col, syms, wd) in enumerate(EXPO):
        c = ledger(540, 560, col); d = ImageDraw.Draw(c)
        d.text((34, 32), h, font=font("black", 48), fill=col); d.text((34, 96), sub, font=font("xbold", 26), fill=IVORY)
        for j, sy in enumerate(syms):
            x, y = 34 + (j % 3) * 160, 170 + (j // 3) * 170
            alpha_paste(c, logo(sy, 120), (x + 10, y)); d.text((x + 70, y + 136), sy, font=font("black", 24), fill=MUTED, anchor="mm")
        if k == 2: d.text((34, 380), "TELECOM · PAYMENTS", font=font("black", 30), fill=MUTED)
        card_swing(base, c, 330 + k * 630, 500, g, at_word(i, wd) - 0.2, dur=0.55, from_angle=70, tilt=0)
    overlays(base, g, i, src="MY FRAMEWORK · EDUCATION ONLY", cap_y=CAPY + 20)
    return base
def sc29(g):
    i = 29; base = navy(g)
    for k, (head, a, b, col, wd) in enumerate([("IF CHINA ONLY TALKS", "LIKE JUL 2023", "SELLING COULD FADE", GREEN, "If China only"), ("IF IT LIMITS RARE EARTHS", "LIKE OCT 2025", "HIT SPREADS PAST CHIPS", RED, "If it limits")]):
        c = ledger(800, 400, col); d = ImageDraw.Draw(c)
        d.text((40, 40), head, font=font("black", 48), fill=IVORY); d.text((40, 110), a, font=font("xbold", 32), fill=MUTED)
        d.rounded_rectangle([40, 180, 760, 184], 2, fill=col); d.text((40, 230), b, font=font("black", 52), fill=col)
        card_swing(base, c, 520 + k * 880, 450, g, at_word(i, wd) - 0.15, dur=0.55, from_angle=-70 if k == 0 else 70, tilt=0)
    pill(base, "SCENARIOS · NOT PREDICTIONS", W / 2, 700, at_word(i, "These are"), g, bg=IVORY, fg=INK, size=38, ha="center")
    overlays(base, g, i, cap_y=CAPY + 20)
    return base

# ================= WEEK AHEAD: calendar =================
CAL = [("MON", "DEC 28", "OPEN", "9:30–4:00 ET", (24, 64, 44)), ("TUE", "DEC 29", "OPEN", "9:30–4:00 ET", (24, 64, 44)), ("WED", "DEC 30", "OPEN", "9:30–4:00 ET", (24, 64, 44)),
       ("THU", "DEC 31", "OPEN", "BONDS CLOSE 2 PM", (24, 64, 44)), ("FRI", "JAN 1", "CLOSED", "NEW YEAR'S DAY", (100, 32, 32))]
def sc30(g):
    i = 30; base = fade_bg("tree", g, i, dark=0.76, blur=6, fy=0.3, left=False); t1 = cap(i, 1)[0]
    label(base, "U.S. STOCK MARKET · NEXT WEEK", 130, 175, 36, IVORY, "black")
    for k, (a, b, st, sub, col) in enumerate(CAL):
        t0 = S0(i) + 1.9 + k * 0.12 if k < 4 else t1 - 0.1
        p = eo(prog(g, t0, 0.4))
        if p <= 0: continue
        hot = (k == 3 and g >= at_word(i, "bond market")) or (k == 4)
        c = rrect(320, 300, 20, col + (248,)); d = ImageDraw.Draw(c)
        d.text((24, 20), a, font=font("black", 60), fill=WHITE); d.text((296, 40), b, font=font("xbold", 30), fill=(210, 220, 230), anchor="ra")
        d.text((24, 120), st, font=font("black", 66), fill=GREEN if st == "OPEN" else (255, 140, 130))
        d.text((24, 226), sub, font=font("black", 28 if len(sub) < 15 else 25), fill=HONEY if hot else (200, 210, 220))
        paste_with_shadow(base, c, (130 + k * 340, 240 + lerp(40, 0, p) - (14 if hot else 0)), alpha=min(1, p * 3), blur=14, off=(0, 8), op=0.5)
    if g >= at_word(i, "January fourth") - 0.1: pill(base, "BACK MONDAY, JAN 4, 2027", 130, 600, at_word(i, "January fourth") - 0.1, g, bg=HONEY, fg=INK, size=40)
    overlays(base, g, i, src="NYSE HOLIDAY CALENDAR · SIFMA (BOND MARKET)", cred=PH["tree"][1], cap_y=CAPY)
    return base
