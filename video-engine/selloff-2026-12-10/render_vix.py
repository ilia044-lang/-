"""Sell-off / VIX Short (Dec 10 2026). Usage:
  python3 render_vix.py all | scene <k> | preview <g> out.png | cuts
"""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from engine import *

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "data.json")))
TL = json.load(open(os.path.join(HERE, "timeline.json")))
HIST = json.load(open(os.path.join(HERE, "hist.json")))
SRC = os.path.join(HERE, "src")
L = D["levels"]

# ---------------- timeline ----------------
COVER = 4.0; LEAD = 0.15; TURN = 7          # line index of the turn (history)
def build_cuts():
    cuts = [0.0, COVER]; starts = []
    for i, ln in enumerate(TL["lines"]):
        s = cuts[-1] + LEAD; starts.append(s); e = s + ln["dur"]
        pad = 1.1 if i == TURN - 1 else 0.3
        cuts.append(math.ceil((e + pad) / 0.5) * 0.5)
    cuts[-1] += 1.0
    return cuts, starts
CUTS, STARTS = build_cuts(); END = CUTS[-1]
def cap(i, k): c = TL["lines"][i]["caps"][k]; return STARTS[i] + c["a"], STARTS[i] + c["b"]
def S0(i): return CUTS[i + 1]          # scene start of line i
def S1(i): return CUTS[i + 2]

def et(utc_hm):
    h, m = map(int, utc_hm.split(":")); h = (h - 5) % 24
    return f"{(h - 1) % 12 + 1}:{m:02d} {'PM' if h >= 12 else 'AM'} ET"
ASOF = et(D["SPX"]["time_utc"])
def p2(k): return D[k]["pct"]
TICK = [("S&P 500", f"{D['SPX']['last']:,.0f}", p2("SPX")), ("NASDAQ 100", f"{D['NDX']['last']:,.0f}", p2("NDX")),
        ("DOW", f"{D['DJI']['last']:,.0f}", p2("DJI")), ("VIX", f"{D['VIX']['last']:.2f}", p2("VIX")),
        ("NVIDIA", f"${D['NVDA']['last']:.2f}", p2("NVDA")), ("BITCOIN", f"${D['BTC']['last']:,.0f}", p2("BTC")),
        ("10Y YIELD", f"{D['TNX']['last']:.2f}%", D["TNX"]["chg"] * 100, "bp"), ("GOLD", f"${D['GOLD']['last']:,.0f}", p2("GOLD"))]
STAMP = f"Yahoo Finance · day change · as of {ASOF} · Dec 10"

_c = {}
def m3():
    if "m3" not in _c: _c["m3"] = MPL3D(1080, 900)
    return _c["m3"]

def paper(pdf, page, clip, Z=2.0):
    key = (pdf, page, clip)
    if key not in _c:
        import fitz
        pg = fitz.open(os.path.join(SRC, pdf))[page]; r = fitz.Rect(*clip)
        pix = pg.get_pixmap(matrix=fitz.Matrix(Z, Z), clip=r)
        _c[key] = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    return _c[key]

def paper_card(g, pdf, page, clip, boxes_list, width, rot=-1.3, Z=2.0):
    """boxes_list: [(boxes, t_start)], boxes in PDF points. Sweep 0.5 s."""
    im = paper(pdf, page, clip, Z).copy()
    hl = Image.new("RGB", im.size, (255, 255, 255)); d = ImageDraw.Draw(hl)
    for boxes, ts in boxes_list:
        total = sum(b[2] - b[0] for b in boxes); p = eio(prog(g, ts, 0.5)) * total
        for (x0, y0, x1, y1) in boxes:
            seg = min(max(p, 0), x1 - x0); p -= (x1 - x0)
            if seg <= 0: continue
            X0 = (x0 - clip[0]) * Z - 4
            d.rectangle([X0, (y0 - clip[1]) * Z - 3, X0 + seg * Z + 8, (y1 - clip[1]) * Z + 4], fill=(255, 214, 60))
    im = Image.fromarray((np.asarray(im, np.float32) * np.asarray(hl, np.float32) / 255).astype(np.uint8))
    s = width / im.width
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS).convert("RGBA")
    return im.rotate(rot, resample=Image.BICUBIC, expand=True)

def ledger(w, h, accent=HONEY, lit=1.0):
    im = rrect(w, h, 22, (21, 25, 36, 245)); d = ImageDraw.Draw(im)
    for y in range(54, h, 54): d.line([(20, y), (w - 20, y)], fill=(255, 255, 255, 14), width=1)
    d.line([(62, 10), (62, h - 10)], fill=(255, 74, 61, 80), width=2); d.line([(70, 10), (70, h - 10)], fill=(255, 74, 61, 80), width=2)
    if lit > 0: d.rounded_rectangle([0, 0, w - 1, h - 1], 22, outline=accent + (int(255 * lit),), width=5)
    return im

def overlays(base, g, i, src=None, src_t=None, cred=None):
    bug(base, g, topic="MARKET SELL-OFF", sub="DEC 10 · 2026")
    if src: source_tag(base, g, src_t if src_t is not None else S0(i) + 0.05, src)
    if cred: credit(base, cred)
    caps = TL["lines"][i]["caps"]
    for k, c in enumerate(caps):
        a, b = STARTS[i] + c["a"], STARTS[i] + c["b"]
        end = (STARTS[i] + caps[k + 1]["a"] - 0.06) if k + 1 < len(caps) else max(b + 0.25, S1(i) - 0.02)
        caption(base, g, a - 0.05, end, c["cap"], y=1215, size=76, maxw=930)
    ticker(base, g, TICK, STAMP)

def warsh(h):
    k = ("w", h)
    if k not in _c:
        im = Image.open(os.path.join(SRC, "warsh_cut.png")).convert("RGBA"); im = im.crop(im.getbbox())
        _c[k] = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
    return _c[k]

def rim_paste(base, im, xy, col=HONEY):
    a = im.getchannel("A"); rim = Image.new("RGBA", im.size, col + (0,))
    rim.putalpha(a.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(8)))
    alpha_paste(base, rim, xy); alpha_paste(base, im, xy)

def candles3d(ax, closes, n_show, t, red_glow=True):
    n = len(closes); lo, hi = min(closes), max(closes); sc = 3.0 / (hi - lo)
    for k in range(min(n_show, n)):
        if k == 0: continue
        o, c = closes[k - 1], closes[k]
        z0 = (min(o, c) - lo) * sc; hgt = max(abs(c - o) * sc, 0.02)
        col = (0.13, 0.77, 0.37) if c >= o else (1.0, 0.29, 0.24)
        ax.bar3d(k, 0, z0, 0.6, 0.6, hgt, color=col, shade=True, edgecolor=(0, 0, 0, 0))
        ax.plot([k + 0.3, k + 0.3], [0.3, 0.3], [z0 - 0.06, z0 + hgt + 0.06], color=col, lw=1)
    ax.set_xlim(0, n); ax.set_ylim(-2, 3); ax.set_zlim(-0.2, 3.3)

# ---------------- scenes ----------------
def sc_cover(g):
    base = bg_navy().copy()
    ax = m3().clear(); cl = [b for a, b in D["SPX"]["daily"]][-28:]
    candles3d(ax, cl, 99, 1); ax.view_init(elev=18, azim=-62)
    ax.set_box_aspect((3.4, 1.0, 1.7), zoom=1.45)
    ch = m3().image(); ch = ImageEnhance.Brightness(ch).enhance(0.9)
    alpha_paste(base, ch, (0, 560), 0.85)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse([-200, 700, W + 200, 1500], fill=(255, 40, 30, 110))
    alpha_paste(base, glow.filter(ImageFilter.GaussianBlur(120)), (0, 0))
    wc = warsh(760); rim_paste(base, wc, (W - wc.width + 120, 1500 - wc.height), col=RED)
    alpha_paste(base, grad_mask(1380, 1920, 0.0, 0.95), (0, 0))
    pill(base, "MARKET SELL-OFF · DEC 10", W / 2, 110, -1, 1, bg=RED, fg=WHITE, size=40, ha="center", pop=False)
    head3d(base, "WHY STOCKS", W / 2, 190, -1, 1, size=150, top=(255, 255, 255), bot=(200, 210, 230), side=(40, 50, 80), depth=14)
    head3d(base, "ARE FALLING", W / 2, 360, -1, 1, size=150, top=(255, 130, 110), bot=(230, 40, 30), side=(90, 10, 5), depth=14)
    counter(base, 50, 610, 10, 0, D["VIX"]["pct"], D["VIX"]["pct"], dec=0, size=150, suffix="%", sign=True, block=HONEY)
    pill(base, "FEAR INDEX (VIX)", 56, 805, -1, 1, bg=INK, fg=HONEY, size=40, pop=False)
    # Warsh exact words bubble
    q = "“...not terribly focused\non the equity markets”"
    f = font("black", 38); lines = q.split("\n"); wq = max(text_size(x, f)[0] for x in lines) + 50
    bub = rrect(wq, 60 * len(lines) + 70, 22, (250, 250, 248, 255)); d = ImageDraw.Draw(bub)
    for k, x in enumerate(lines): d.text((25, 18 + k * 50), x, font=f, fill=INK)
    d.text((25, 18 + len(lines) * 50 + 6), "— FED CHAIR WARSH, DEC 9", font=font("semi", 24), fill=(90, 90, 90))
    paste_with_shadow(base, bub, (40, 930))
    pill(base, "CRASH OR SETUP?", W / 2, 1420, -1, 1, bg=HONEY, fg=INK, size=64, ha="center", pop=False)
    credit(base, "Photo: Federal Reserve · Public domain", y=1530)
    return base

def sc0(g, i=0):  # hook
    t = g - S0(i); dur = S1(i) - S0(i)
    base = bg_navy().copy()
    ax = m3().clear(); cl = [b for a, b in D["SPX"]["daily"]][-28:]
    n_show = int(lerp(14, len(cl), eo(t / 2.5)))
    candles3d(ax, cl, n_show, t); ax.view_init(elev=lerp(24, 14, t / dur), azim=lerp(-70, -50, t / dur))
    ax.set_box_aspect((3.4, 1.0, 1.7), zoom=1.45)
    alpha_paste(base, m3().image(), (0, 520), 0.95)
    pill(base, "DOW JONES · TODAY", W / 2, 300, S0(i), g, bg=INK, fg=HONEY, size=34, ha="center")
    counter(base, W / 2, 370, g, S0(i) + 0.04, 0, D["DJI"]["chg"], dec=0, size=190, block=RED, ha="center")
    a1, _ = cap(i, 1)
    if g >= a1:
        pill(base, "VIX · FEAR INDEX", 70, 640, a1, g, bg=INK, fg=HONEY, size=30)
        counter(base, 70, 700, g, a1 + 0.05, D["VIX"]["prev"], D["VIX"]["last"], dec=2, size=120, block=HONEY)
        pill(base, f"▲{D['VIX']['pct']:.0f}%", 560, 730, a1 + 0.5, g, bg=RED, fg=WHITE, size=60)
    overlays(base, g, i, src=f"Yahoo Finance · as of {ASOF}", src_t=S0(i) + 0.3)
    return base

def sc1(g, i=1):  # three hits grid
    base = bg_navy().copy()
    rows = [("1", "INFLATION", "CPI confirms: no reason to stop"), ("2", "AI", "$45B data center paused"), ("3", "THE FED", "\"not terribly focused\" on stocks")]
    for k, (n, ttl, sub) in enumerate(rows):
        ta = S0(i) - 0.1 + 0.12 * k; p = eo(prog(g, ta, 0.3))
        if p <= 0: continue
        card = ledger(960, 240, accent=RED, lit=prog(g, ta + 0.25, 0.2)); d = ImageDraw.Draw(card)
        d.rounded_rectangle([96, 40, 176, 120], 12, fill=RED); d.text((120, 46), n, font=font("black", 60), fill=WHITE)
        d.text((206, 30), ttl, font=font("black", 92), fill=IVORY)
        d.text((100, 156), sub, font=font("xbold", 38), fill=MUTED)
        alpha_paste(base, card, (60, lerp(1300, 300 + k * 270, p)), alpha=p)
    overlays(base, g, i)
    return base

def sc2(g, i=2):  # CPI
    base = bg_navy().copy()
    a1, _ = cap(i, 1); a2, _ = cap(i, 2); a3, _ = cap(i, 3)
    head3d(base, "NOVEMBER CPI", W / 2, 290, S0(i) + 0.05, g, size=100, top=(255, 255, 255), bot=(190, 205, 230), side=(30, 40, 70), depth=9)
    rows = [("YEARLY", 3.7, "%", RED), ("CORE YEARLY", 2.9, "%", HONEY), ("MONTHLY", -0.1, "%", GREEN)]
    for k, (nm, v, suf, col) in enumerate(rows):
        ta = a1 + k * 0.35
        if g < ta - 0.2: continue
        y = 420 + k * 125; p = eo(prog(g, ta - 0.2, 0.2))
        card = ledger(960, 115, accent=col, lit=prog(g, ta, 0.3))
        ImageDraw.Draw(card).text((100, 30), nm, font=font("black", 50), fill=IVORY)
        alpha_paste(base, card, (lerp(W, 60, p), y))
        if p >= 1: counter(base, W - 110, y + 8, g, ta, 0, v, dec=1, size=86, suffix=suf, sign=(v < 0), col1=col, ha="right", dur=0.35)
    if g >= a1 + 1.2:
        p = prog(g, a1 + 1.2, 0.14)
        im = pill_img("✓ AS EXPECTED", GREEN, INK, size=50).rotate(-5, expand=True, resample=Image.BICUBIC)
        im = scaled(im, lerp(1.6, 1, back(p))); paste_with_shadow(base, im, (W / 2 - im.width / 2, 840 - im.height / 2), alpha=min(1, p * 4))
    if g >= a3 - 0.1:
        pill(base, "ODDS OF A JANUARY HIKE", W / 2, 925, a3 - 0.1, g, bg=INK, fg=HONEY, size=34, ha="center")
        counter(base, W / 2, 980, g, a3, 0, 80, dec=0, size=130, prefix="~", suffix="%", block=RED, ha="center")
    overlays(base, g, i, src="BLS Nov CPI via CNBC/AP · odds: CME FedWatch via CNBC", src_t=a1)
    return base

def sc3(g, i=3):  # AI
    t = g - S0(i); dur = S1(i) - S0(i)
    base = bg_navy().copy()
    a1, _ = cap(i, 1); a2, _ = cap(i, 2)
    card = news_card("Bloomberg", "Dec 9, 2026", "Nscale Pauses Work on Anthropic Data Hub After Cash Crunch", accent=RED, kind="NEWS")
    card_swing(base, card, W / 2, 520, g, a1 - 0.2, dur=0.45, tilt=-2)
    if g < a1 - 0.2:
        head3d(base, "THE AI TRADE", W / 2, 420, S0(i) + 0.05, g, size=130, top=(255, 255, 255), bot=(190, 205, 230), side=(30, 40, 70), depth=11)
    if g >= a2 - 0.1:
        for k, (nm, key) in enumerate([("NVIDIA", "NVDA"), ("CHIP ETF (SMH)", "SMH")]):
            ta = a2 + k * 0.4; x = 60 + k * 490; y = 860
            p = eo(prog(g, ta - 0.1, 0.18))
            c2 = ledger(470, 170, accent=RED, lit=prog(g, ta, 0.3))
            ImageDraw.Draw(c2).text((90, 18), nm + " · TODAY", font=font("black", 26), fill=MUTED)
            alpha_paste(base, c2, (lerp(W, x, p), y))
            if p >= 1: counter(base, x + 90, y + 58, g, ta, 0, D[key]["pct"], dec=2, size=80, suffix="%", sign=True, col1=RED)
    overlays(base, g, i, src="Bloomberg, Dec 9 · prices: Yahoo Finance", src_t=a1, cred="Headline: Bloomberg")
    return base

def sc4(g, i=4):  # Warsh quote — the document says it
    base = desk_bg()
    a1, _ = cap(i, 1)
    clip = (62, 176, 532, 228)
    boxes = [(244.0, 182.9, 517.0, 196.2), (72.0, 210.5, 177.3, 223.8)]
    card = paper_card(g, "presconf.pdf", 8, clip, [(boxes, a1 + 0.6)], width=lerp(1010, 1060, eio((g - S0(i)) / 8)), Z=3.0)
    paste_with_shadow(base, card, (W / 2 - card.width / 2, 330), blur=26, off=(0, 24), op=0.7)
    wc = warsh(640); rim_paste(base, wc, (W - wc.width + 60, 1500 - wc.height))
    if g >= a1 + 1.0:   # the exact words, big
        p = eo(prog(g, a1 + 1.0, 0.25))
        q = ["\u201cI wouldn't describe", "myself as terribly", "focused on the", "equity markets", "per se.\u201d"]
        f = font("black", 50); qc = rrect(600, 70 + 62 * len(q), 22, (250, 250, 248, 255)); d = ImageDraw.Draw(qc)
        d.rectangle([0, 0, 12, qc.height], fill=HONEY)
        for k, ln in enumerate(q): d.text((40, 30 + k * 62), ln, font=f, fill=INK)
        paste_with_shadow(base, qc, (lerp(-620, 50, p), 560), alpha=p)
    pill(base, "CHAIR WARSH · PRESS CONFERENCE · DEC 9", 50, 300 - 4 + 190, S0(i) + 0.2, g, bg=INK, fg=HONEY, size=28)
    legibility(base, 1120, 1700, top=True)
    overlays(base, g, i, src="Fed transcript · Dec 9 press conference · p. 9", src_t=S0(i) + 0.1, cred="Photo: Federal Reserve · Public domain")
    return base

def desk_bg():
    if "desk" not in _c:
        im = vgrad(W, H, (30, 28, 26), (10, 10, 10))
        v = Image.new("L", (W, H), 0); ImageDraw.Draw(v).ellipse([-300, 200, W + 300, H - 200], fill=255)
        _c["desk"] = Image.composite(im, Image.new("RGB", (W, H), (6, 6, 6)), v.filter(ImageFilter.GaussianBlur(200)))
    return _c["desk"].copy()

def sc5(g, i=5):  # VIX term structure
    t = g - S0(i); dur = S1(i) - S0(i)
    base = bg_navy().copy()
    a1, _ = cap(i, 1); a2, _ = cap(i, 2)
    ax = m3().clear()
    names = ["9-DAY", "30-DAY\n(VIX)", "3-MONTH"]; keys = ["VIX9D", "VIX", "VIX3M"]
    floor_grid(ax, -0.5, 3.0, -0.5, 1.2, 0.5)
    for k, key in enumerate(keys):
        p = eo(prog(g, S0(i) + 0.1 + k * 0.15, 0.5))
        v = D[key]["last"]; pv = D[key]["prev"]
        hot = g >= a2 and k == 0
        col = (1.0, 0.29, 0.24) if hot else tuple(c / 255 for c in HONEY)
        bar3d_solid(ax, k - 0.3, 0.1, 0.6, 0.6, (v - 10) / 10 * p, col)
        bar3d_solid(ax, k - 0.3, 0.8, 0.6, 0.3, (pv - 10) / 10 * p, (0.36, 0.36, 0.42), alpha=0.7)
        if p > 0.95:
            ax.text(k, 0.4, (v - 10) / 10 + 0.15, f"{v:.1f}", color="#ff4a3d" if hot else "white", fontsize=26, fontweight="bold", ha="center")
        ax.text(k, -0.6, -0.05, names[k], color="#9fb0c8", fontsize=18, ha="center", va="top")
    ax.set_xlim(-0.6, 2.6); ax.set_ylim(-0.6, 1.3); ax.set_zlim(0, 2.0)
    ax.view_init(elev=lerp(20, 14, t / dur), azim=lerp(-70, -56, t / dur))
    try: ax.set_box_aspect((3.2, 1.9, 2.2))
    except Exception: pass
    alpha_paste(base, m3().image(), (0, 300))
    head3d(base, "THE FEAR INDEX", W / 2, 285, S0(i) + 0.05, g, size=100, top=(255, 255, 255), bot=(190, 205, 230), side=(30, 40, 70), depth=9)
    pill(base, "TODAY", 70, 430, S0(i) + 0.3, g, bg=HONEY, fg=INK, size=26); pill(base, "YESTERDAY", 220, 430, S0(i) + 0.3, g, bg=(92, 92, 105), fg=WHITE, size=26)
    if g >= a1:
        pill(base, "EXPECTED S&P MOVE PER DAY", W - 60, 1000, a1, g, bg=INK, fg=HONEY, size=28, ha="right")
        counter(base, W - 60, 1048, g, a1 + 0.05, 0, D["SPX"]["implied_daily"], dec=1, size=110, prefix="±", suffix="%", block=HONEY, ha="right")
    overlays(base, g, i, src="Cboe VIX indexes via Yahoo Finance · ±move = VIX ÷ √252", src_t=S0(i) + 0.1)
    return base

def chart_levels(g, i, w=1000, h=640):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    daily = D["SPX"]["daily"][-125:]; ys = [b for a, b in daily]; xs = list(range(len(ys)))
    if "fig2" not in _c:
        f = plt.figure(figsize=(w / 100, h / 100), dpi=100); f.patch.set_alpha(0); _c["fig2"] = f
    fig = _c["fig2"]; fig.clf(); ax = fig.add_axes([0.02, 0.06, 0.8, 0.9]); ax.set_facecolor((0, 0, 0, 0))
    for s in ax.spines.values(): s.set_visible(False)
    ax.set_xticks([]); ax.set_yticks([])
    n = max(2, int(len(xs) * eo(prog(g, S0(i) + 0.05, 1.4))))
    lo, hi = 6750, 7950
    for k in range(6, 0, -1): ax.plot([x + k * 0.35 for x in xs[:n]], [y - k * 6 for y in ys[:n]], color=(0.1, 0.15, 0.3), lw=4)
    ax.fill_between(xs[:n], ys[:n], lo, color=(0.22, 0.74, 0.97, 0.10)); ax.plot(xs[:n], ys[:n], color="#38bdf8", lw=4)
    levels = [(L["record"], "#22c55e", f"RECORD {L['record']:,.0f}", S0(i) + 0.1), (L["ma200"], "#94a3b8", f"200-DAY {L['ma200']:,.0f}", S0(i) + 0.4),
              (L["correction"], "#ffc21a", f"−10%  {L['correction']:,.0f}", cap(i, 1)[0]), (L["nov_low"], "#ff4a3d", f"NOV LOW {L['nov_low']:,.0f}", cap(i, 2)[0])]
    for v, col, lab, ta in levels:
        p = eo(prog(g, ta, 0.4))
        if p <= 0: continue
        ax.plot([0, len(xs) * p], [v, v], color=col, lw=3 if col == "#ffc21a" else 2, ls=(0, (5, 3)))
        if p > 0.9: ax.text(len(xs) + 1, v, lab, color=col, fontsize=17, fontweight="bold", va="center")
    if n >= len(xs): ax.plot(xs[-1], ys[-1], "o", color="#ff4a3d", ms=16)
    ax.set_xlim(-1, len(xs) + 1); ax.set_ylim(lo, hi); ax.set_clip_on(False)
    fig.canvas.draw()
    return Image.fromarray(np.asarray(fig.canvas.buffer_rgba()).copy(), "RGBA")

def sc6(g, i=6):  # levels
    base = bg_navy().copy()
    alpha_paste(base, chart_levels(g, i), (30, 330))
    pill(base, "S&P 500 · 6 MONTHS", 60, 290, S0(i), g, bg=BG2, fg=IVORY, size=28, pop=False)
    counter(base, W - 60, 980, g, S0(i) + 0.3, 0, D["SPX"]["from_record"], dec=1, size=110, suffix="%", sign=True, block=RED, ha="right")
    overlays(base, g, i, src=f"Yahoo Finance daily closes · as of {ASOF}", src_t=S0(i) + 0.1)
    return base

def sc7(g, i=7):  # history — the turn
    t = g - S0(i)
    base = bg_navy().copy()
    a1, _ = cap(i, 1); a2, _ = cap(i, 2); a3, _ = cap(i, 3)
    head3d(base, "37 VIX SPIKES SINCE 1990", W / 2, 285, S0(i) + 0.1, g, size=80, top=(255, 255, 255), bot=(190, 205, 230), side=(30, 40, 70), depth=8)
    # 3D bars: S&P return 1 month after each spike (chronological)
    ax = m3().clear()
    r = [e["r1m"] for e in HIST if e["r1m"] is not None]
    for k, v in enumerate(r):
        p = eo(prog(g, a1 - 0.3 + k * 0.03, 0.35))
        if p <= 0: continue
        col = (0.13, 0.77, 0.37) if v >= 0 else (1.0, 0.29, 0.24)
        z = v / 10 * p
        ax.bar3d(k, 0, min(0, z), 0.7, 0.7, max(abs(z), 0.01), color=col, shade=True, edgecolor=(0, 0, 0, 0))
    ax.plot([0, len(r)], [0.35, 0.35], [0, 0], color="white", lw=1.2)
    ax.set_xlim(0, len(r)); ax.set_ylim(-3, 4); ax.set_zlim(-2.5, 1.2)
    ax.view_init(elev=14, azim=lerp(-80, -68, eio(t / 10)))
    ax.set_box_aspect((4.2, 1.2, 2.0), zoom=1.35)
    alpha_paste(base, m3().image(), (0, 330), 1.0)
    if g >= a1: pill(base, "S&P 1 MONTH AFTER EACH SPIKE", W / 2, 420, a1, g, bg=BG2, fg=MUTED, size=26, ha="center", pop=False)
    for k, (lab, v, col, ta) in enumerate([("1 MONTH: UP", 51, HONEY, a1 + 1.2), ("6 MONTHS: UP", 64, GREEN, a2)]):
        if g < ta: continue
        x = 60 + k * 490; y = 900
        c2 = ledger(470, 170, accent=col, lit=1); ImageDraw.Draw(c2).text((90, 18), lab, font=font("black", 28), fill=MUTED)
        alpha_paste(base, c2, (x, y)); counter(base, x + 90, y + 58, g, ta + 0.05, 0, v, dec=0, size=84, suffix="%", col1=col)
    if g >= a3:
        p = prog(g, a3, 0.14)
        im = head3d_img("44% FELL 10% MORE FIRST", size=70, top=(255, 130, 110), bot=(230, 40, 30), side=(90, 10, 5), depth=8)
        im = scaled(im, lerp(1.5, 1, back(p))).rotate(3, expand=True, resample=Image.BICUBIC)
        paste_with_shadow(base, im, (W / 2 - im.width / 2, 1085), alpha=min(1, p * 4))
    overlays(base, g, i, src="Analysis of Yahoo Finance daily data, S&P 500 & VIX, 1990–2026", src_t=a1)
    return flash(base, g, S0(i), 0.1)

def sc8(g, i=8):  # credit split
    base = bg_navy().copy()
    a1, _ = cap(i, 1); a2, _ = cap(i, 2)
    p0 = eo(prog(g, S0(i), 0.3))
    for (y0, y1), nm, key, col, ta in [((300, 680), "STOCKS (S&P 500)", "SPX", RED, S0(i) + 0.1), ((720, 1100), "JUNK BONDS (HYG)", "HYG", HONEY, a1)]:
        lit = prog(g, ta, 0.2)
        panel = Image.new("RGBA", (W - 80, y1 - y0), mix((14, 22, 40), col, 0.15 * lit) + (int(255 * p0),))
        d = ImageDraw.Draw(panel); d.rounded_rectangle([0, 0, panel.width - 1, panel.height - 1], 20, outline=col + (int(255 * lit),), width=6)
        d.text((44, 40), nm + " · TODAY", font=font("black", 50), fill=mix((90, 95, 110), IVORY, lit))
        alpha_paste(base, panel, (40, y0))
        if lit > 0: counter(base, 84, y0 + 140, g, ta + 0.05, 0, D[key]["pct"], dec=2, size=150, suffix="%", sign=True, col1=col)
    d = ImageDraw.Draw(base); wd = int(W * eo(prog(g, S0(i) - 0.1, 0.25))); d.rectangle([W / 2 - wd / 2, 697, W / 2 + wd / 2, 703], fill=HONEY)
    if g >= a2: pill(base, "THE ALARM TO WATCH", W / 2, 676, a2, g, bg=RED, fg=WHITE, size=34, ha="center")
    overlays(base, g, i, src=f"Yahoo Finance · HYG = high-yield bond ETF · as of {ASOF}", src_t=a1)
    return base

def sc9(g, i=9):  # calendar
    base = bg_navy().copy()
    trig = [cap(i, k)[0] for k in (1, 2, 3, 4)]
    head3d(base, "WHAT'S NEXT", W / 2, 280, S0(i) + 0.05, g, size=110, top=(255, 232, 120), bot=(255, 150, 10), side=(120, 50, 0), depth=11)
    items = [("DEC", "17", "MICRON EARNINGS", "the next big AI test"), ("DEC", "18", "OPTIONS EXPIRY", "quarterly 'quad witching'"),
             ("DEC 24", "JAN 5", "SANTA WINDOW", "up 76% of years since 1950*"), ("JAN", "27", "FED DECISION", "~80% odds of a hike")]
    for k, (m, dday, ttl, sub) in enumerate(items):
        ta = S0(i) + 0.3 + 0.1 * k; p = eo(prog(g, ta, 0.3))
        if p <= 0: continue
        lit = prog(g, trig[k], 0.15)
        card = ledger(960, 175, accent=HONEY, lit=lit); d = ImageDraw.Draw(card)
        d.rounded_rectangle([90, 18, 270, 157], 14, fill=(250, 250, 248)); d.rectangle([90, 18, 270, 62], fill=RED)
        fm = font("black", 28 if len(m) > 3 else 32); wm = text_size(m, fm)[0]; d.text((180 - wm / 2, 24), m, font=fm, fill=WHITE)
        fd = font("black", 58 if len(dday) > 2 else 74); wdd = text_size(dday, fd)[0]; d.text((180 - wdd / 2, 70), dday, font=fd, fill=INK)
        d.text((300, 30), ttl, font=font("black", 56), fill=HONEY if lit > 0 else (130, 135, 150))
        d.text((302, 104), sub, font=font("xbold", 32), fill=IVORY if lit > 0 else (90, 95, 110))
        alpha_paste(base, card, (lerp(W, 60, p), 420 + k * 190), alpha=p)
    f = font("semi", 20); ImageDraw.Draw(base).text((64, 1185), "*last 5 trading days of Dec + first 2 of Jan, S&P 500, 1950–2025 (our calculation)", font=f, fill=MUTED)
    overlays(base, g, i, src="Micron IR · Fed calendar · CME FedWatch via CNBC", src_t=trig[0])
    return base

def sc10(g, i=10):  # plan + CTA
    base = bg_navy().copy()
    a1, _ = cap(i, 1); a2, _ = cap(i, 2)
    head3d(base, "MY PLAN", W / 2, 285, S0(i) + 0.05, g, size=120, top=(255, 232, 120), bot=(255, 160, 20), side=(110, 55, 0), depth=12)
    rows = [("✓", "SMALLER SIZE", S0(i) + 0.4, HONEY), ("1", f"S&P {L['correction']:,.0f} LINE", a1, RED), ("2", "VIX BACK UNDER 20", a1 + 1.2, GREEN)]
    for k, (ic, s, ta, col) in enumerate(rows):
        p = prog(g, ta, 0.2)
        if p <= 0: continue
        card = ledger(900, 120, accent=col, lit=1); d = ImageDraw.Draw(card)
        d.rounded_rectangle([90, 26, 158, 94], 12, fill=col); d.text((106, 22), ic, font=font("black", 58), fill=INK)
        d.text((190, 26), s, font=font("black", 60), fill=IVORY)
        alpha_paste(base, card, (lerp(W, 90, eo(p)), 470 + k * 150))
    if g > a2:
        pill(base, "NOT FINANCIAL ADVICE", W / 2, 960, a2, g, bg=RED, fg=WHITE, size=44, ha="center")
        p = prog(g, a2 + 0.6, 0.16)
        if p > 0:
            im = scaled(head3d_img("TAP FOLLOW", size=110, top=(255, 255, 255), bot=(200, 210, 230), side=(40, 50, 80), depth=10, fname="black"), lerp(1.4, 1, back(p)))
            paste_with_shadow(base, im, (W / 2 - im.width / 2, 1050), alpha=min(1, p * 4))
    overlays(base, g, i)
    return base

SCENES = [sc_cover, sc0, sc1, sc2, sc3, sc4, sc5, sc6, sc7, sc8, sc9, sc10]

def frame(g):
    for k in range(len(SCENES)):
        if CUTS[k] <= g < CUTS[k + 1] or k == len(SCENES) - 1: return SCENES[k](g)

def render_scene(k):
    os.makedirs(os.path.join(HERE, "scenes"), exist_ok=True)
    out = os.path.join(HERE, "scenes", f"s{k:02d}.mp4"); f0 = round(CUTS[k] * FPS); f1 = round(CUTS[k + 1] * FPS)
    wr = Writer(out)
    if k == 0:
        im = sc_cover(0)
        for f in range(f0, f1): wr.add(im)
    else:
        dz = 0.0 if k == TURN + 1 else (0.2 if k == 1 else 0.35)
        for f in range(f0, f1):
            g = f / FPS; cur = SCENES[k](g); p = (g - CUTS[k]) / dz if dz else 1
            if p < 1: cur = Image.blend(SCENES[k - 1](g if k > 1 else 0).convert("RGB"), cur.convert("RGB"), eio(p))
            wr.add(cur)
    wr.close(); return out

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "preview": frame(float(sys.argv[2])).save(sys.argv[3])
    elif cmd == "scene": print(render_scene(int(sys.argv[2])))
    elif cmd == "cuts": print(json.dumps({"cuts": CUTS, "starts": STARTS, "end": END}))
    elif cmd == "all":
        from multiprocessing import Pool
        with Pool(4) as pool:
            for r in pool.imap_unordered(render_scene, sorted(range(len(SCENES)), key=lambda k: -(CUTS[k + 1] - CUTS[k]))): print(r, flush=True)
