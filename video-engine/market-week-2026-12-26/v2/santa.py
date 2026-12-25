def santa_hist():
    D = LH["^GSPC"]; d = [r[0] for r in D]; c = [r[1] for r in D]; out = []
    for Y in range(1950, 2026):
        dec = [k for k, x in enumerate(d) if x.startswith(f"{Y}-12")]; jan = [k for k, x in enumerate(d) if x.startswith(f"{Y+1}-01")]
        out.append((Y, (c[jan[1]] / c[dec[-5] - 1] - 1) * 100))
    return out
SH = santa_hist(); SH_UP = sum(1 for _, r in SH if r > 0); SH_AVG = sum(r for _, r in SH) / len(SH)
assert (SH_UP, len(SH)) == (58, 76), (SH_UP, len(SH))
def santa_cells(base, g, t0, y=250, sz=220):
    for k, (a, b, v) in enumerate(SANTA):
        p = eo(prog(g, t0 + k * 0.12, 0.35))
        if p <= 0: continue
        col = GREEN if v is not None else (30, 38, 58)
        c = rrect(sz, sz, 18, col + (245,)); d = ImageDraw.Draw(c); f = sz / 220
        d.text((sz / 2, 46 * f), a, font=font("black", int(44 * f)), fill=INK if v else IVORY, anchor="mm"); d.text((sz / 2, 104 * f), b, font=font("black", int(40 * f)), fill=INK if v else MUTED, anchor="mm")
        d.text((sz / 2, 170 * f), (pct(v) if v is not None else "?"), font=font("black", int(40 * f)), fill=INK if v else (90, 100, 130), anchor="mm")
        paste_with_shadow(base, c, (130 + k * (sz + 20), y + lerp(30, 0, p)), alpha=min(1, p * 3), blur=12, off=(0, 8), op=0.5)
def sc34(g):
    i = 34; base = fade_bg("tree", g, i, dark=0.72, blur=5, fy=0.3, left=False); t1 = cap(i, 1)[0]
    label(base, "SANTA CLAUS WINDOW · LAST 5 SESSIONS + FIRST 2", 130, 175, 36, IVORY, "black")
    santa_cells(base, g, STARTS[i] + 0.3, y=240, sz=200)
    if g >= t1 - 0.1:
        c = ledger(1000, 230, GREEN); d = ImageDraw.Draw(c)
        d.text((40, 30), "S&P 500 · 1950–2025", font=font("black", 34), fill=MUTED)
        d.text((40, 84), f"UP {SH_UP} OF {len(SH)} YEARS", font=font("black", 76), fill=GREEN)
        d.text((960, 40), f"AVG {pct(SH_AVG)}", font=font("black", 40), fill=IVORY, anchor="ra")
        pop_in(base, c, 130, 500, g, t1 - 0.1)
    overlays(base, g, i, src="OUR CALCULATION FROM S&P 500 DAILY CLOSES (YAHOO FINANCE)", cred=PH["tree"][1], cap_y=CAPY)
    return base
def sc35(g):
    i = 35; base = navy(g); t1 = cap(i, 1)[0]
    rows = SH[-12:]; x0, y0, bw, gap, hmax = 150, 300, 58, 14, 260; zero = y0 + 170
    d = ImageDraw.Draw(base); label(base, "SANTA WINDOW RETURN · S&P 500", 130, 175, 34, IVORY, "black")
    d.line([(x0 - 10, zero), (x0 + len(rows) * (bw + gap), zero)], fill=(255, 255, 255, 120), width=2)
    for k, (Y, r) in enumerate(rows):
        p = eo(prog(g, STARTS[i] + 0.2 + k * 0.07, 0.4))
        if p <= 0: continue
        x = x0 + k * (bw + gap); h = r / 2.0 * 120 * p; col = GREEN if r > 0 else RED
        d.rectangle([x, min(zero, zero - h), x + bw, max(zero, zero - h)], fill=col)
        d.text((x + bw / 2, zero - h - (30 if r > 0 else -8)), f"{r:+.1f}", font=font("black", 22), fill=col, anchor="ma")
        d.text((x + bw / 2, zero + 150), f"'{str(Y)[2:]}", font=font("xbold", 24), fill=MUTED, anchor="ma")
    if g >= at_word(i, "in a row"):
        xa = x0 + 9 * (bw + gap) - 8; xb = x0 + 12 * (bw + gap) - gap + 8
        d.rounded_rectangle([xa, zero - 60, xb, zero + 120], 12, outline=RED, width=5)
        alpha_paste(base, pill_img("3 MISSES IN A ROW", RED, WHITE, size=26), (xa - 40, zero - 112))
    if g >= at_word(i, "if Santa") - 0.2:
        q = quote_card("THE OLD WALL STREET LINE", "\u201cIf Santa Claus should fail to call, bears may come to Broad and Wall.\u201d", "STOCK TRADER'S ALMANAC", w=820, accent=HONEY)
        pop_in(base, q, 1000, 200, g, at_word(i, "if Santa") - 0.2)
    if g >= at_word(i, "still gained") - 0.1:
        c = ledger(820, 150, GREEN); dd = ImageDraw.Draw(c); dd.text((40, 26), "THE NEXT YEAR, IT DIDN'T HOLD", font=font("black", 30), fill=MUTED)
        dd.text((40, 72), "2024 +23.3%   ·   2025 +16.4%", font=font("black", 50), fill=GREEN)
        pop_in(base, c, 1000, 520, g, at_word(i, "still gained") - 0.1)
    if g >= t1 - 0.1: pill(base, "THIS YEAR SO FAR: +0.7% (DEC 23 → DEC 24)", 130, 720, t1, g, bg=GREEN, fg=INK, size=34)
    overlays(base, g, i, src="OUR CALCULATION FROM S&P 500 DAILY CLOSES · STOCK TRADER'S ALMANAC", cap_y=CAPY + 20)
    return base
