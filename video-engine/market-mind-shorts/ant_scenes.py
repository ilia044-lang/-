# ================= SCENES =================
PX, PY, PW, PH = 30, 590, 1020, 760

def sc0(t):        # hook = cover: $36.9B over the Nasdaq tower
    im = photo_bg(0, t)
    num = big_num(f"${VAL:.1f}B", 300, HONEY); s_ = 1 + 0.03 * clamp(t / 3)
    n2 = scaled(num, s_); paste_with_shadow(im, n2, ((VW - n2.width) / 2, 600 - (n2.height - num.height) / 2), blur=34, off=(0, 22), op=0.75)
    dd = big_num("CAN BE SOLD", 112, WHITE); alpha_paste(im, dd, ((VW - dd.width) / 2, 940))
    tag = pill_img("ANTHROPIC (ANT) · TUESDAY DEC 15", RED, WHITE, size=46); alpha_paste(im, tag, ((VW - tag.width) / 2, 1100))
    s = small("UP TO 303M SHARES × $121.64 (DEC 11 CLOSE)", 32, WHITE, "black"); alpha_paste(im, s, ((VW - s.width) / 2, 1190))
    return im

def sc1(t):        # 303 squares = 303M shares
    im = photo_bg(1, t); alpha_paste(im, panel(PW, PH), (PX, PY)); a = scene_start(1)
    cols, sz, gp = 21, 38, 8; x0 = PX + (PW - (cols * (sz + gp) - gp)) / 2; y0 = PY + 60
    span = max(0.6, TL["segs"][1]["dur"] - 0.6)
    n = int(303 * clamp((t - a + 0.2) / span))
    for k in range(303):
        if k >= n: break
        r, c = divmod(k, cols); col = HONEY
        alpha_paste(im, rrect(sz, sz, 6, col + (255,)), (x0 + c * (sz + gp), y0 + r * (sz + gp)))
    cnt = big_num(f"{n}M", 120, HONEY); alpha_paste(im, cnt, ((VW - cnt.width) / 2, PY + PH - 170))
    return im

def sc2(t):        # ANT since IPO vs the $83 IPO price
    im = photo_bg(2, t); alpha_paste(im, panel(PW, PH), (PX, PY)); a = scene_start(2)
    alpha_paste(im, small("ANTHROPIC (ANT) · DAILY CLOSE", 26, MUTED, "black"), (PX + 30, PY + 28))
    box = (PX + 120, PY + 110, PW - 180, PH - 210); lo = min(AC + [IPO])
    pts = line_chart(im, None, AC, box, clamp((t - a + 0.4) / 1.6), GREEN, w=7, ymin=lo)
    y = ymap(IPO, AC, box, lo); dashed(im, box[0], box[0] + box[2], y, (230, 236, 248, 220), w=3)
    alpha_paste(im, pill_img("IPO PRICE $83", (60, 72, 100), WHITE, size=28), (box[0] + 8, y + 10))
    d = ImageDraw.Draw(im); f = font("semi", 24)
    for lbl, dd in (("NOV 19", "2026-11-19"), ("DEC 1", "2026-12-01"), ("DEC 11", AD[-1])):
        if dd in AD: d.text((pts[AD.index(dd)][0], PY + PH - 76), lbl, font=f, fill=MUTED, anchor="ma")
    t3 = TL["segs"][3]["t0"]
    if t >= t3:
        p = prog(t, t3, 0.3); x, yy = pts[-1]; tg = pill_img(f"DEC 11 · ${LAST:.2f}", GREEN, INK, size=30)
        paste_with_shadow(im, scaled(tg, lerp(0.6, 1, back(p))), (x - tg.width + 10, yy - 70), alpha=min(1, p * 3), blur=8, off=(0, 4))
    tu = at_word(3, "Up")
    if t >= tu:
        p = prog(t, tu, 0.3); n = big_num(f"+{UP:.0f}%", 130, GREEN)
        paste_with_shadow(im, scaled(n, lerp(1.4, 1, back(p))), (PX + 160, PY + 80), alpha=min(1, p * 3))
    return im

def sc3(t):        # past unlock days
    im = photo_bg(3, t); alpha_paste(im, panel(PW, PH), (PX, PY))
    alpha_paste(im, small("STOCK MOVE ON LOCKUP-EXPIRATION DAY", 26, MUTED, "black"), (PX + 30, PY + 28))
    starts = [TL["segs"][5]["t0"], TL["segs"][6]["t0"], at_word(6, "Rivian"), TL["segs"][7]["t0"] + 0.6]
    zx = PX + PW / 2; scale = (PW / 2 - 200) / 21
    ImageDraw.Draw(im).line([(zx, PY + 90), (zx, PY + PH - 60)], fill=(230, 236, 248, 160), width=2)
    for k, ((nm, when, a_, b_), ch) in enumerate(zip(PAST, PCH)):
        if t < starts[k] - 0.05:
            q = prog(t, scene_start(3) + 0.3 + k * 0.25, 0.3); y = PY + 110 + k * 150
            lb = small(f"{nm} · {when}", 32, (120, 130, 152), "black"); qm = small("?", 44, (120, 130, 152), "black")
            alpha_paste(im, lb, (zx + 20 if ch < 0 else zx - lb.width - 20, y + 4), q)
            alpha_paste(im, qm, (zx - 60 if ch < 0 else zx + 30, y + 50), q); continue
        p = eo(prog(t, starts[k] - 0.05, 0.45)); y = PY + 110 + k * 150; w = abs(ch) * scale * p; col = RED if ch < 0 else GREEN
        if w > 3:
            bar = rrect(int(w), 70, 10, col + (255,)); alpha_paste(im, bar, (zx - w if ch < 0 else zx, y + 40))
        lb = small(f"{nm} · {when}", 32, WHITE, "black")
        alpha_paste(im, lb, (zx + 20 if ch < 0 else zx - lb.width - 20, y + 4))
        v = small(f"{ch:+.1f}%".replace("-", "−"), 44, col, "black")
        alpha_paste(im, v, (zx - w - v.width - 14 if ch < 0 else zx + w + 14, y + 50), min(1, p * 2))
    return im

def sc4(t):        # ceiling, not a forecast
    im = photo_bg(4, t); alpha_paste(im, panel(PW, PH), (PX, PY)); a = scene_start(4)
    p = eo(prog(t, a, 0.5)); x0 = PX + 120; w = PW - 240; y = PY + 200
    alpha_paste(im, rrect(w, 90, 16, (50, 60, 84, 255)), (x0, y))
    alpha_paste(im, small("ALLOWED TO SELL: UP TO 303M", 36, WHITE, "black"), (x0 + 24, y + 22))
    ImageDraw.Draw(im).line([(x0 + w, y - 30), (x0 + w, y + 120)], fill=HONEY + (255,), width=6)
    alpha_paste(im, small("CEILING", 30, HONEY, "black"), (x0 + w - 130, y - 70))
    y2 = PY + 380; tq = at_word(8, "Nobody")
    alpha_paste(im, rrect(w, 90, 16, (30, 38, 58, 255)), (x0, y2))
    q = prog(t, tq, 0.4); ww = int(w * 0.5 * (1 - abs(math.sin(t * 2.2)) * 0.6) * q)
    if ww > 6: alpha_paste(im, rrect(ww, 90, 16, (240, 140, 60, 255)), (x0, y2))
    alpha_paste(im, small("ACTUALLY SOLD: UNKNOWN", 36, WHITE, "black"), (x0 + 24, y2 + 22))
    if t >= tq:
        c = pill_img("NOBODY HAS TO SELL", HONEY, INK, size=50)
        paste_with_shadow(im, scaled(c, lerp(0.6, 1, back(prog(t, tq, 0.3)))), ((VW - c.width) / 2, PY + 560), alpha=min(1, q * 3))
    return im

def sc5(t):        # question end card
    im = photo_bg(5, t); a = scene_start(5)
    for k, (txt, col) in enumerate((("SELL", RED), ("HOLD", GREEN))):
        p = eo(prog(t, a + 0.2 + k * 0.35, 0.35)); c = panel(470, 300, 26)
        n = big_num(txt + "?", 120, col); alpha_paste(c, n, ((470 - n.width) / 2, 80))
        s = small("EARLY HOLDERS", 30, MUTED, "black"); alpha_paste(c, s, ((470 - s.width) / 2, 34))
        paste_with_shadow(im, c, (PX + k * 550, PY + 60 + (1 - p) * 60), alpha=p, blur=18, off=(0, 12))
    tq = at_word(9, "Tell")
    if t >= tq:
        p = prog(t, tq, 0.3); c = pill_img("TELL ME IN THE COMMENTS ↓", HONEY, INK, size=50)
        paste_with_shadow(im, scaled(c, lerp(0.6, 1, back(p))), ((VW - c.width) / 2, PY + 460), alpha=min(1, p * 3))
    tn = TL["segs"][10]["t0"] - 0.1
    if t >= tn:
        c = small("NOT FINANCIAL ADVICE · EDUCATIONAL ONLY", 32, WHITE, "black"); alpha_paste(im, c, ((VW - c.width) / 2, PY + 590), min(1, (t - tn) / 0.2))
    return im
SCENES = [sc0, sc1, sc2, sc3, sc4, sc5]
