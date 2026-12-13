# ================= SCENES =================
PX, PY, PW, PH = 30, 590, 1020, 760

def sc0(t):        # hook = cover frame: 303M over the Nasdaq tower
    im = photo_bg(0, t)
    num = big_num("303M", 330, HONEY); s_ = 1 + 0.03 * clamp(t / 3)
    n2 = scaled(num, s_); paste_with_shadow(im, n2, ((VW - n2.width) / 2, 600 - (n2.height - num.height) / 2), blur=34, off=(0, 22), op=0.75)
    dd = big_num("SHARES UNLOCK", 104, WHITE); alpha_paste(im, dd, ((VW - dd.width) / 2, 960))
    tag = pill_img("ANTHROPIC (ANT) · TUESDAY DEC 15", RED, WHITE, size=46); alpha_paste(im, tag, ((VW - tag.width) / 2, 1110))
    t1 = TL["segs"][1]["t0"]
    if t >= t1 - 0.1:
        for k, lb in enumerate(("MON · ORACLE", "TUE · ANT", "THU · MICRON", "FRI · WITCHING")):
            p = prog(t, t1 + k * 0.22, 0.3); c = pill_img(lb, (30, 38, 58), WHITE, size=40)
            x = 60 + (k % 2) * 490; y = 1215 + (k // 2) * 86
            paste_with_shadow(im, scaled(c, lerp(0.6, 1, back(p))), (x + (470 - c.width) / 2, y), alpha=min(1, p * 3), blur=8, off=(0, 4))
    return im

def sc1(t):        # S&P 500: week drop, distance from high, correction line
    im = photo_bg(1, t); alpha_paste(im, panel(PW, PH), (PX, PY)); a = scene_start(1)
    alpha_paste(im, small("S&P 500 · DAILY CLOSE", 26, MUTED, "black"), (PX + 30, PY + 28))
    box = (PX + 130, PY + 110, PW - 190, PH - 200); lo = min(SC + [CORR]); hi = max(SC)
    i_w = SD.index("2026-12-04"); i_h = SD.index(HI_D)
    pts = line_chart(im, None, SC, box, clamp((t - a + 0.6) / 1.5), BLUE, w=6, hi=(i_w + 1, len(SC), RED), ymin=lo, ymax=hi, lab="{:,.0f}")
    d = ImageDraw.Draw(im); f = font("semi", 24)
    for lbl, dd in (("SEP", "2026-09-01"), ("OCT", "2026-10-01"), ("NOV", "2026-11-02"), ("DEC", "2026-12-01")):
        if dd in SD: d.text((pts[SD.index(dd)][0], PY + PH - 70), lbl, font=f, fill=MUTED, anchor="ma")
    t3 = TL["segs"][3]["t0"]
    if t >= t3 - 0.1:          # the October high
        p = prog(t, t3, 0.3); x, y = pts[i_h]; r = lerp(4, 14, back(p)); d.ellipse([x - r, y - r, x + r, y + r], fill=HONEY, outline=WHITE, width=3)
        tg = pill_img(f"OCT 6 HIGH · {HI_C:,.0f}", HONEY, INK, size=28); alpha_paste(im, scaled(tg, lerp(0.6, 1, back(p))), (x - 40, y - 64), min(1, p * 3))
    t4 = TL["segs"][4]["t0"]
    if t >= t4 - 0.1:          # correction line = 10% below the high
        p = prog(t, t4, 0.5); y = ymap(CORR, SC, box, lo, hi); dashed(im, box[0], box[0] + box[2] * eo(p), y, RED + (255,), w=4)
        tg = pill_img(f"−10% LINE = {CORR:,.0f}", RED, WHITE, size=28); alpha_paste(im, tg, (box[0] + 10, y - 50), min(1, p * 3))
        tn = at_word(4, "November")
        if t >= tn:
            q = prog(t, tn, 0.3); x, y2 = pts[SD.index(NOV_LO[0])]; r = lerp(4, 13, back(q))
            ImageDraw.Draw(im).ellipse([x - r, y2 - r, x + r, y2 + r], fill=RED, outline=WHITE, width=3)
            tg = pill_img(f"NOV 20 · {NOV_LO[1]:,.0f}", RED, WHITE, size=28); alpha_paste(im, scaled(tg, lerp(0.6, 1, back(q))), (x - tg.width / 2, y2 + 20), min(1, q * 3))
    tl = TL["segs"][2]["t0"] + 1.2
    if t >= tl:
        p = prog(t, tl, 0.3); x, y = pts[-1]; tg = pill_img(f"DEC 11 · {LAST:,.0f}", RED, WHITE, size=28)
        paste_with_shadow(im, scaled(tg, lerp(0.6, 1, back(p))), (x - tg.width + 10, y - 66), alpha=min(1, p * 3), blur=8, off=(0, 4))
    return im

def sc2(t):        # the Fed hike card over the Eccles building
    im = photo_bg(2, t); a = scene_start(2)
    p = eo(prog(t, a, 0.4)); c = panel(860, 420, 34)
    n = big_num("RATE HIKE", 120, RED); alpha_paste(c, n, ((860 - n.width) / 2, 50))
    s1 = small("FED FUNDS: 4.00%–4.25%", 52, WHITE, "black"); alpha_paste(c, s1, ((860 - s1.width) / 2, 220))
    s2 = small("WEDNESDAY, DEC 9 · VOTE 12–0", 36, MUTED, "black"); alpha_paste(c, s2, ((860 - s2.width) / 2, 300))
    paste_with_shadow(im, c, ((VW - 860) / 2, PY + 120 + (1 - p) * 80), alpha=p, blur=20, off=(0, 14))
    return im

def day_scene(sc, t, active, draw_body):
    im = photo_bg(sc, t); a = scene_start(sc)
    week_strip(im, active, PY - 10, t, a)
    alpha_paste(im, panel(PW, PH - 120), (PX, PY + 120)); draw_body(im, t, a, (PX, PY + 120, PW, PH - 120))
    return im

def chart_body(ds, cs, label, tag_txt, tag_col, mark=None):
    def body(im, t, a, bx):
        x0, y0, w, h = bx; alpha_paste(im, small(label, 26, MUTED, "black"), (x0 + 30, y0 + 26))
        box = (x0 + 110, y0 + 90, w - 170, h - 170)
        pts = line_chart(im, None, cs, box, clamp((t - a + 0.3) / 1.2), RED if cs[-1] < cs[0] else GREEN, w=6)
        d = ImageDraw.Draw(im); f = font("semi", 24); seen = set()
        for j, dd in enumerate(ds):
            m = dd[:7]
            if m not in seen and (j == 0 or dd[8:] <= "07"): seen.add(m); d.text((pts[j][0], y0 + h - 64), MON[int(dd[5:7])], font=f, fill=MUTED, anchor="ma")
        if mark:
            yv, lb = mark; y = ymap(yv, cs, box); dashed(im, box[0], box[0] + box[2], y, (230, 236, 248, 200), w=3)
            alpha_paste(im, small(lb, 26, WHITE, "black"), (box[0] + 8, y + 8))
        tt = a + 0.9
        if t >= tt:
            p = prog(t, tt, 0.3); tg = big_num(tag_txt, 96, tag_col)
            paste_with_shadow(im, scaled(tg, lerp(0.6, 1, back(p))), (x0 + w - tg.width - 50, y0 + 70), alpha=min(1, p * 3))
    return body

MON = ["", "JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
def sc3(t): return day_scene(3, t, 0, chart_body(OD, OC, "ORACLE (ORCL) · REPORTS AFTER THE CLOSE", f"{ORCL_CH:.0f}%".replace("-", "−"), RED))
def sc4(t): return day_scene(4, t, 1, chart_body(AD, AC, "ANTHROPIC (ANT) · SINCE THE NOV 19 IPO", "UP TO 303M", HONEY, mark=(83.0, "IPO PRICE $83")))
def sc5(t):
    def body(im, t, a, bx):
        x0, y0, w, h = bx
        for k, (lb, ds, cs) in enumerate((("MICRON (MU)", MD, MC), ("NIKE (NKE)", ND, NC))):
            p = eo(prog(t, a + k * 0.25, 0.35)); cw = (w - 60) // 2
            c = panel(cw, h - 60, 24); alpha_paste(c, small(lb, 34, WHITE, "black"), (24, 22))
            line_chart(c, None, cs, (24, 110, cw - 48, h - 300), clamp((t - a - k * 0.25) / 1.0), RED if cs[-1] < cs[0] else GREEN, w=5, labels=False, fill=False)
            ch = (cs[-1] / cs[0] - 1) * 100; n = big_num(f"{ch:+.0f}%".replace("-", "−"), 80, RED if ch < 0 else GREEN)
            alpha_paste(c, n, (24, h - 60 - 170)); alpha_paste(c, small("SINCE JUN 1 · REPORTS THU", 24, MUTED, "black"), (24, h - 60 - 60))
            paste_with_shadow(im, c, (x0 + 20 + k * (cw + 20), y0 + 30 + (1 - p) * 50), alpha=p, blur=14, off=(0, 8))
    return day_scene(5, t, 3, body)
def sc6(t):
    def body(im, t, a, bx):
        x0, y0, w, h = bx; t2 = TL["segs"][10]["t0"]
        n = big_num("FRI · DEC 18", 110, HONEY); alpha_paste(im, n, ((VW - n.width) / 2, y0 + 40))
        s = small("LAST QUARTERLY EXPIRATION OF 2026", 38, WHITE, "black"); alpha_paste(im, s, ((VW - s.width) / 2, y0 + 170))
        for k, lb in enumerate(("STOCK OPTIONS", "INDEX OPTIONS", "INDEX FUTURES")):
            tk = at_word(10, lb.split()[0].capitalize() if k == 0 else ("index options" if k == 1 else "index futures"))
            if t < tk - 0.05: continue
            p = prog(t, tk - 0.05, 0.3); c = pill_img(lb + "  ✓", (40, 52, 80), WHITE, size=44)
            paste_with_shadow(im, scaled(c, lerp(0.6, 1, back(p))), ((VW - c.width) / 2, y0 + 270 + k * 100), alpha=min(1, p * 3), blur=8, off=(0, 4))
    return day_scene(6, t, 4, body)

def sc7(t):        # question: four options
    im = photo_bg(7, t); a = scene_start(7)
    for k, (lb, sub, col) in enumerate((("ORACLE", "MON", RED), ("ANT UNLOCK", "TUE", HONEY), ("MICRON", "THU", BLUE), ("WITCHING", "FRI", GREEN))):
        p = eo(prog(t, a + 0.1 + k * 0.18, 0.35)); c = panel(480, 200, 26)
        n = big_num(lb, 64, col)
        if n.width > 440: n = scaled(n, 440 / n.width)
        alpha_paste(c, n, ((480 - n.width) / 2, 80)); s = small(sub, 32, MUTED, "black"); alpha_paste(c, s, ((480 - s.width) / 2, 26))
        paste_with_shadow(im, c, (PX + 10 + (k % 2) * 520, PY + 20 + (k // 2) * 230 + (1 - p) * 50), alpha=p, blur=16, off=(0, 10))
    tq = at_word(11, "Tell")
    if t >= tq:
        p = prog(t, tq, 0.3); c = pill_img("TELL ME IN THE COMMENTS ↓", HONEY, INK, size=50)
        paste_with_shadow(im, scaled(c, lerp(0.6, 1, back(p))), ((VW - c.width) / 2, PY + 520), alpha=min(1, p * 3))
    tn = TL["segs"][12]["t0"] - 0.1
    if t >= tn:
        c = small("NOT FINANCIAL ADVICE · EDUCATIONAL ONLY", 32, WHITE, "black"); alpha_paste(im, c, ((VW - c.width) / 2, PY + 640), min(1, (t - tn) / 0.2))
    return im
SCENES = [sc0, sc1, sc2, sc3, sc4, sc5, sc6, sc7]
