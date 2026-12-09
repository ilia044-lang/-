"""Fed Dec 9 2026 Short — scenes. Usage:
  python3 render_fed.py all            # render every scene in parallel, write scenes/*.mp4 + cuts.json
  python3 render_fed.py scene <i>      # one scene
  python3 render_fed.py preview <g> out.png   # one frame at global time g
"""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from engine import *

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "data.json")))
TL = json.load(open(os.path.join(HERE, "timeline.json")))
SRC = os.path.join(HERE, "src")

# ---------------- timeline: cuts on a 0.5 s grid ----------------
COVER = 4.0
LEAD = 0.15
def build_cuts():
    cuts = [0.0, COVER]; starts = []
    for i, L in enumerate(TL["lines"]):
        s = cuts[-1] + LEAD; starts.append(s); e = s + L["dur"]
        pad = 1.15 if i == 3 else 0.3          # the held silence before the turn
        cuts.append(math.ceil((e + pad) / 0.5) * 0.5)
    cuts[-1] += 1.0                             # breathing room on the last scene
    return cuts, starts
CUTS, STARTS = build_cuts()
END = CUTS[-1]
def cap_abs(i, k): c = TL["lines"][i]["caps"][k]; return STARTS[i] + c["a"], STARTS[i] + c["b"]

# ---------------- data helpers ----------------
def et_label(utc_hm):
    h, m = map(int, utc_hm.split(":")); h = (h - 5) % 24
    return f"{(h - 1) % 12 + 1}:{m:02d} {'PM' if h >= 12 else 'AM'} ET"
ASOF = et_label(max(D["SPX"]["time_utc"], D["BTC"]["time_utc"]))
TICK = [("S&P 500", f"{D['SPX']['last']:,.0f}", D["SPX"]["day_pct"]),
        ("NASDAQ 100", f"{D['NDX']['last']:,.0f}", D["NDX"]["day_pct"]),
        ("BITCOIN", f"${D['BTC']['last']:,.0f}", D["BTC"]["day_pct"]),
        ("10Y YIELD", f"{D['TNX']['last']:.2f}%", (D["TNX"]["last"] - D["TNX"]["prev"]) * 100, "bp"),
        ("DOLLAR DXY", f"{D['DXY']['last']:.2f}", D["DXY"]["day_pct"]),
        ("GOLD", f"${D['GOLD']['last']:,.0f}", D["GOLD"]["day_pct"]),
        ("VIX", f"{D['VIX']['last']:.2f}", D["VIX"]["day_pct"])]
STAMP = f"Yahoo Finance · day change · as of {ASOF} · Dec 9"

# ---------------- assets ----------------
_cache = {}
def photo():
    if "ph" not in _cache:
        im = Image.open(os.path.join(SRC, "eccles.jpg")).convert("RGB")
        hh = 2120; s = hh / im.height; im = im.resize((int(im.width * s), hh), Image.LANCZOS)
        cx = int(im.width * 0.494); ww = int(W * 1.1)
        im = im.crop((cx - ww // 2, 0, cx + ww // 2, hh))
        im = ImageEnhance.Contrast(im).enhance(1.07); im = ImageEnhance.Color(im).enhance(0.92)
        im = ImageEnhance.Brightness(im).enhance(0.8)
        _cache["ph"] = im
    return _cache["ph"]

def photo_bg(t, dur, push=(1.0, 1.05), blur=0, dark=0.0):
    im = photo(); s = lerp(push[0], push[1], t / max(dur, 0.01))
    w2, h2 = int(W * s), int(H * s)
    base = im.resize((int(im.width * w2 / W * W / im.width * im.width / W) if False else int(im.width * s / 1.1 * 1.0), int(im.height * s / 1.1 * 1.0)), Image.BILINEAR) if False else None
    # crop a W/s x H/s window around centre, resize to W x H
    cw, ch = im.width / s / 1.1 * 1.0, im.height / s / 1.1 * 1.0
    cw = W / (W * 1.1 / im.width) / s; ch = cw * H / W
    x0 = (im.width - cw) / 2; y0 = max(0, (im.height - ch) * 0.55)
    fr = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BILINEAR)
    if blur: fr = fr.filter(ImageFilter.GaussianBlur(blur))
    if dark: fr = Image.blend(fr, Image.new("RGB", fr.size, (5, 8, 16)), dark)
    return fr

def paper():
    if "paper" not in _cache:
        import fitz
        doc = fitz.open(os.path.join(SRC, "stmt.pdf")); pg = doc[0]
        Z = 2.0; clip = fitz.Rect(54, 117.8, 546, 466)
        pix = pg.get_pixmap(matrix=fitz.Matrix(Z, Z), clip=clip)
        im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        _cache["paper"] = (im, Z, clip)
    return _cache["paper"]

HL = {  # PDF point boxes (x0, y0, x1, y1) — from pdf word bboxes
    "vote": [(72.0, 188.7, 94.0, 202.0)],
    "raise": [(238.7, 216.3, 475.5, 229.6), (72.0, 243.9, 273.3, 257.2)],
    "infl": [(108.0, 409.5, 236.3, 422.8)],
    "stab": [(284.7, 437.1, 489.3, 450.4)],
}
def paper_frame(t, dur, highlights, push=(1.0, 1.05), width=1000):
    """highlights: list of (key, t_start). Sweep 0.4 s. Returns RGBA paper card (tilted)."""
    im, Z, clip = paper(); im = im.copy()
    hl = Image.new("RGB", im.size, (255, 255, 255)); d = ImageDraw.Draw(hl)
    for key, ts in highlights:
        boxes = HL[key]; total = sum(b[2] - b[0] for b in boxes)
        p = eio(prog(t, ts, 0.45)) * total
        for (x0, y0, x1, y1) in boxes:
            seg = min(max(p, 0), x1 - x0); p -= (x1 - x0)
            if seg <= 0: continue
            X0 = (x0 - clip.x0) * Z - 4; Y0 = (y0 - clip.y0) * Z - 3; Y1 = (y1 - clip.y0) * Z + 4
            d.rectangle([X0, Y0, X0 + seg * Z + 8, Y1], fill=(255, 214, 60))
    arr = (np.asarray(im, np.float32) * np.asarray(hl, np.float32) / 255).astype(np.uint8)
    im = Image.fromarray(arr)
    s = lerp(push[0], push[1], eio(t / max(dur, 0.01))) * width / im.width
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS).convert("RGBA")
    im = im.rotate(-1.4, resample=Image.BICUBIC, expand=True)
    return im, s

def desk():
    if "desk" not in _cache:
        im = vgrad(W, H, (30, 28, 26), (10, 10, 10))
        v = Image.new("L", (W, H), 0); ImageDraw.Draw(v).ellipse([-300, 200, W + 300, H - 200], fill=255)
        v = v.filter(ImageFilter.GaussianBlur(200))
        im = Image.composite(im, Image.new("RGB", (W, H), (6, 6, 6)), v)
        _cache["desk"] = im
    return _cache["desk"].copy()

def ledger(w, h, accent=HONEY, lit=1.0):
    im = rrect(w, h, 22, (21, 25, 36, 245))
    d = ImageDraw.Draw(im)
    for y in range(54, h, 54): d.line([(20, y), (w - 20, y)], fill=(255, 255, 255, 14), width=1)
    d.line([(62, 10), (62, h - 10)], fill=(255, 74, 61, 80), width=2); d.line([(70, 10), (70, h - 10)], fill=(255, 74, 61, 80), width=2)
    if lit > 0:
        d.rounded_rectangle([0, 0, w - 1, h - 1], 22, outline=accent + (int(255 * lit),), width=5)
    return im

# ---------------- common overlay ----------------
def overlays(base, g, i, src=None, src_t=None, cred=None):
    bug(base, g)
    if src: source_tag(base, g, src_t if src_t is not None else CUTS[i + 1] + 0.05, src)
    if cred: credit(base, cred)
    for k, c in enumerate(TL["lines"][i]["caps"]):
        a, b = STARTS[i] + c["a"], STARTS[i] + c["b"]
        nxt = STARTS[i] + TL["lines"][i]["caps"][k + 1]["a"] if k + 1 < len(TL["lines"][i]["caps"]) else CUTS[i + 2] - 0.02
        caption(base, g, a - 0.05, (nxt - 0.06) if k + 1 < len(TL["lines"][i]["caps"]) else max(b + 0.25, nxt), c["cap"], y=1215, size=76, maxw=930)
    ticker(base, g, TICK, STAMP)

# ---------------- scenes (i = line index; scene spans CUTS[i+1]..CUTS[i+2]) ----------------
M3 = None
def m3():
    global M3
    if M3 is None: M3 = MPL3D(1080, 940)
    return M3

def warsh_cut():
    if "wc" not in _cache:
        im = Image.open(os.path.join(SRC, "warsh_cut.png")).convert("RGBA")
        im = im.crop(im.getbbox())
        s = 1230 / im.height; im = im.resize((int(im.width * s), 1230), Image.LANCZOS)
        im = ImageEnhance.Contrast(im).enhance(1.08)
        _cache["wc"] = im
    return _cache["wc"]

def sc_cover(g):
    base = photo_bg(1.0, 1.0, push=(1.08, 1.08), blur=6, dark=0.62)
    # hot glow behind the subject + speed rays
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(glow)
    for k in range(26):
        a = math.radians(k * 360 / 26); r = 1500
        cx, cy = W / 2, 980
        d.polygon([(cx, cy), (cx + r * math.cos(a), cy + r * math.sin(a)), (cx + r * math.cos(a + 0.09), cy + r * math.sin(a + 0.09))], fill=(255, 90, 40, 26))
    d.ellipse([W / 2 - 520, 560, W / 2 + 520, 1500], fill=(255, 70, 40, 150))
    glow = glow.filter(ImageFilter.GaussianBlur(70))
    alpha_paste(base, glow, (0, 0))
    # subject with honey rim light
    wc = warsh_cut(); x0, y0 = int(W / 2 - wc.width / 2) + 10, 610
    a = wc.getchannel("A")
    rim = Image.new("RGBA", wc.size, HONEY + (0,)); rim.putalpha(a.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(9)))
    alpha_paste(base, rim, (x0, y0)); alpha_paste(base, wc, (x0, y0))
    # bottom fade so the lower UI area stays clean
    alpha_paste(base, grad_mask(1350, 1920, 0.0, 0.95), (0, 0))
    alpha_paste(base, grad_mask(0, 620, 0.0, 0.9, top=True), (0, 0))
    # headline
    pill(base, "BREAKING · DEC 9", W / 2, 120, -1, 1, bg=RED, fg=WHITE, size=40, ha="center", pop=False)
    head3d(base, "THE FED JUST SIGNALED", W / 2, 205, -1, 1, size=96, top=(255, 255, 255), bot=(205, 215, 235), side=(40, 50, 80), depth=10)
    head3d(base, "2 MORE HIKES", W / 2, 325, -1, 1, size=178, top=(255, 232, 120), bot=(255, 150, 10), side=(120, 50, 0), depth=18)
    # rate block + arrow (left), market chip (right)
    counter(base, 50, 1240, 10, 0, 4.25, 4.25, dec=2, size=120, suffix="%", block=HONEY)
    dd = ImageDraw.Draw(base); ax_, ay = 545, 1236
    dd.polygon([(ax_, ay), (ax_ + 50, ay + 66), (ax_ + 20, ay + 66), (ax_ + 20, ay + 150), (ax_ - 20, ay + 150), (ax_ - 20, ay + 66), (ax_ - 50, ay + 66)], fill=RED)
    pill(base, "STOCKS ▼  BITCOIN ▼", W - 50, 1146, -1, 1, bg=INK, fg=RED, size=44, ha="right", pop=False)
    pill(base, "FED CHAIR KEVIN WARSH", 50, 1158, -1, 1, bg=IVORY, fg=INK, size=30, pop=False)
    pill(base, "WHAT IT MEANS FOR YOUR MONEY", W / 2, 1420, -1, 1, bg=RED, fg=WHITE, size=50, ha="center", pop=False)
    credit(base, "Photos: Federal Reserve · Public domain", y=1500)
    return base

def sc0(g, i=0):  # hook: photo + rolling 4.25 on frame 4 + 12-0
    t = g - CUTS[1]; dur = CUTS[2] - CUTS[1]
    base = photo_bg(t, dur, push=(1.04, 1.1), dark=0.2)
    legibility(base, 950, 1650)
    pill(base, "FED FUNDS RATE · TOP OF RANGE", W / 2, 470, CUTS[1] + 0.0, g, bg=INK, fg=HONEY, size=34, ha="center")
    counter(base, W / 2, 545, g, CUTS[1] + 0.04, 4.00, 4.25, dec=2, size=200, suffix="%", block=HONEY, ha="center")
    a, _ = cap_abs(0, 1)
    p = prog(g, a, 0.14)
    if p > 0:
        im = pill_img("VOTE 12–0", RED, WHITE, size=64, padx=30, pady=16)
        im = scaled(im, lerp(1.6, 1.0, back(p))).rotate(-6, expand=True, resample=Image.BICUBIC)
        paste_with_shadow(base, im, (W / 2 - im.width / 2, 860), alpha=min(1, p * 4))
    overlays(base, g, 0, src="federalreserve.gov · FOMC statement · Dec 9, 2026", src_t=CUTS[1] + 0.3,
             cred="Photo: Federal Reserve · Public domain")
    return base

def sc1(g, i=1):  # 3D rate path bars
    t = g - CUTS[2]; dur = CUTS[3] - CUTS[2]
    base = bg_navy().copy()
    ax = m3().clear()
    labels = ["BEFORE\nSEP", "SEP 16", "OCT 28", "DEC 9"]; vals = [3.75, 4.00, 4.00, 4.25]
    floor_grid(ax, -0.5, 4.0, -0.5, 1.2, 0.5)
    for k, v in enumerate(vals):
        p = eo(prog(t, 0.15 + k * 0.22, 0.5))
        h = (v - 3.0) * p
        col = HONEY if k == 3 else (0.35, 0.45, 0.65)
        col = tuple(c / 255 for c in col) if isinstance(col[0], int) else col
        bar3d_solid(ax, k - 0.3 + 0.1, 0, 0.6, 0.6, h, col)
        if p > 0.95:
            ax.text(k + 0.1, 0.3, h + 0.12, f"{v:.2f}%", color=hexc(HONEY) if k == 3 else "white",
                    fontsize=24 if k == 3 else 18, fontweight="bold", ha="center")
        ax.text(k + 0.1, -0.55, -0.05, labels[k], color="#9fb0c8", fontsize=18, ha="center", va="top")
    ax.set_xlim(-0.5, 3.6); ax.set_ylim(-0.6, 1.4); ax.set_zlim(0, 1.6)
    ax.view_init(elev=lerp(22, 16, t / dur), azim=lerp(-72, -58, t / dur))
    try: ax.set_box_aspect((4.1, 2.0, 2.4))
    except Exception: pass
    alpha_paste(base, m3().image(), (0, 300))
    head3d(base, "RATE PATH 2026", W / 2, 300, CUTS[2] + 0.05, g, size=96, top=(255, 255, 255), bot=(190, 205, 230), side=(30, 40, 70), depth=9)
    pill(base, "UPPER BOUND OF THE TARGET RANGE", W / 2, 445, CUTS[2] + 0.2, g, bg=BG2, fg=MUTED, size=26, ha="center", pop=False)
    overlays(base, g, 1, src="federalreserve.gov · FOMC statements, Sep–Dec 2026", src_t=CUTS[2] + 0.1)
    return base

def sc2(g, i=2):  # the document says it
    t = g - CUTS[3]; dur = CUTS[4] - CUTS[3]
    base = desk()
    a1, _ = cap_abs(2, 1); a2, _ = cap_abs(2, 2)
    card, s = paper_frame(g, 1, [("raise", CUTS[3] + 0.1), ("infl", a1), ("stab", a2)], push=(1.0, 1.0), width=lerp(900, 945, eio(t / dur)))
    paste_with_shadow(base, card, (W / 2 - card.width / 2, 330), blur=26, off=(0, 24), op=0.7)
    # pop the key phrase as a block beside the paper
    if g >= a1 + 0.45: pill(base, "INFLATION: ELEVATED", 60, 1095, a1 + 0.45, g, bg=RED, fg=WHITE, size=40)
    legibility(base, 1120, 1700, top=True)
    overlays(base, g, 2, src="FOMC statement · Dec 9, 2026", src_t=CUTS[3] + 0.05)
    return base

def sc3(g, i=3):  # text-only beat, then held silence
    t = g - CUTS[4]
    base = Image.new("RGB", (W, H), (6, 9, 16))
    s = 1 + 0.03 * t
    v = Image.new("L", (W, H), 0); ImageDraw.Draw(v).ellipse([-200, 400, W + 200, 1500], fill=70)
    base.paste(Image.new("RGB", (W, H), (30, 40, 70)), (0, 0), v.filter(ImageFilter.GaussianBlur(160)))
    bug(base, g)
    a, b = cap_abs(3, 0)
    caption(base, g, a - 0.05, CUTS[5], "BUT TODAY'S HIKE | IS {NOT} | THE REAL STORY", y=720, size=104, maxw=980)
    ticker(base, g, TICK, STAMP)
    return base

def sc4(g, i=4):  # dot plot — the turn
    t = g - CUTS[5]; dur = CUTS[6] - CUTS[5]
    base = bg_navy().copy()
    ax = m3().clear()
    yrs = ["2026", "2027", "2028", "2029", "LONG\nRUN"]; sep = [4.1, 4.1, 3.9, 3.6, 3.2]; dec = [4.1, 4.6, 4.1, 3.6, 3.4]
    a1, _ = cap_abs(4, 1); a2, _ = cap_abs(4, 2); a3, _ = cap_abs(4, 3)
    floor_grid(ax, -0.5, 5.0, -0.5, 1.5, 0.5)
    for k in range(5):
        ps = eo(prog(g, a1 + k * 0.12, 0.45)); pd = eo(prog(g, a2 + k * 0.12, 0.45))
        bar3d_solid(ax, k - 0.05, 0.55, 0.4, 0.4, (sep[k] - 2.5) * ps, (0.36, 0.36, 0.42), alpha=0.9)
        colr = (1.0, 0.29, 0.24) if k == 1 else tuple(c / 255 for c in HONEY)
        bar3d_solid(ax, k - 0.05, 0.0, 0.4, 0.4, (dec[k] - 2.5) * pd, colr)
        ax.text(k + 0.15, -0.65, -0.05, yrs[k], color="#9fb0c8", fontsize=19, ha="center", va="top")
        if pd > 0.95 and k == 1:
            ax.text(k + 0.15, 0.2, (dec[k] - 2.5) + 0.22, "4.6%", color="#ff4a3d", fontsize=30, fontweight="bold", ha="center")
    ax.set_xlim(-0.5, 4.8); ax.set_ylim(-0.7, 1.5); ax.set_zlim(0, 2.6)
    ax.view_init(elev=lerp(24, 15, t / dur), azim=lerp(-66, -52, t / dur))
    try: ax.set_box_aspect((5.3, 2.2, 2.7))
    except Exception: pass
    alpha_paste(base, m3().image(), (0, 330))
    head3d(base, "THE DOT PLOT", W / 2, 290, CUTS[5] + 0.05, g, size=104, top=(255, 255, 255), bot=(190, 205, 230), side=(30, 40, 70), depth=9)
    # legend
    if g > a1: pill(base, "SEPTEMBER", 70, 470, a1, g, bg=(92, 92, 105), fg=WHITE, size=28)
    if g > a2: pill(base, "DECEMBER (TODAY)", 330, 470, a2, g, bg=HONEY, fg=INK, size=28)
    # rolling 4.1 -> 4.6 block
    counter(base, W - 60, 560, g, a2, 4.1, 4.6, dec=1, size=120, suffix="%", block=HONEY, ha="right")
    if g >= a3:
        p = prog(g, a3, 0.14)
        im = head3d_img("+2 HIKES IN 2027", size=88, top=(255, 130, 110), bot=(230, 40, 30), side=(90, 10, 5), depth=10)
        im = scaled(im, lerp(1.5, 1.0, back(p))).rotate(4, expand=True, resample=Image.BICUBIC)
        paste_with_shadow(base, im, (W / 2 - im.width / 2, 1010), alpha=min(1, p * 4))
    overlays(base, g, 4, src="Fed SEP · median fed funds · Dec 9, 2026", src_t=a1 - 0.1)
    return flash(base, g, CUTS[5], 0.1)

def sc5(g, i=5):  # ledger split: growth vs inflation
    t = g - CUTS[6]
    base = bg_navy().copy()
    a0, _ = cap_abs(5, 0); a1, _ = cap_abs(5, 1)
    for k, (title, sub, v0, v1, col, ta) in enumerate([
            ("GROWTH 2026", "SEPT FORECAST: 2.3%", 2.3, 2.9, GREEN, a0),
            ("INFLATION 2026", "PCE · GOAL: 2.0%", 2.0, 3.7, RED, a1)]):
        y = 330 + k * 420
        p = eo(prog(g, ta - 0.25 + 0.0, 0.18))
        if p <= 0: continue
        card = ledger(960, 380, accent=col, lit=prog(g, ta, 0.3))
        d = ImageDraw.Draw(card)
        d.text((100, 36), title, font=font("black", 54), fill=IVORY)
        d.text((100, 110), sub, font=font("semi", 30), fill=MUTED)
        x = lerp(W, 60, p)
        alpha_paste(base, card, (x, y))
        if p >= 1: counter(base, 160, y + 170, g, ta + 0.05, v0, v1, dec=1, size=150, suffix="%", col1=col)
    overlays(base, g, 5, src="Fed Summary of Economic Projections · Dec 9, 2026", src_t=a0)
    return base

def intraday_img(t, dur, key="SPX", w=1000, h=560):
    """2D-with-depth intraday chart (matplotlib) with the 2:00 PM decision line."""
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    ser = D[key]["series"]
    xs = list(range(len(ser))); ys = [c for _, c in ser]
    dec_i = next(i for i, (hm, _) in enumerate(ser) if hm >= "19:00")
    fig = _cache.get("fig2")
    if fig is None:
        fig = plt.figure(figsize=(w / 100, h / 100), dpi=100); fig.patch.set_alpha(0); _cache["fig2"] = fig
    fig.clf(); ax = fig.add_axes([0.02, 0.1, 0.96, 0.85]); ax.set_facecolor((0, 0, 0, 0))
    for s in ax.spines.values(): s.set_visible(False)
    ax.set_xticks([]); ax.set_yticks([])
    n = max(2, int(len(xs) * eo(prog(t, 0.1, 1.2))))
    lo, hi = min(ys), max(ys); pad = (hi - lo) * 0.12
    # depth layers (fake 3D extrusion)
    for k in range(6, 0, -1):
        ax.plot([x + k * 0.25 for x in xs[:n]], [y - k * (hi - lo) * 0.008 for y in ys[:n]], color=(0.1, 0.15, 0.3), lw=4)
    ax.fill_between(xs[:n], ys[:n], lo - pad, color=(0.22, 0.74, 0.97, 0.12))
    ax.plot(xs[:n], ys[:n], color="#38bdf8", lw=4)
    ax.axvline(dec_i, color="#ffc21a", lw=3, ls=(0, (4, 3)))
    ax.text(dec_i - 1, hi + pad * 0.4, "FED 2:00 PM", color="#ffc21a", fontsize=20, fontweight="bold", ha="right")
    if n >= len(xs): ax.plot(xs[-1], ys[-1], "o", color="#ff4a3d", ms=14)
    ax.set_xlim(-1, len(xs) + 2); ax.set_ylim(lo - pad, hi + pad * 1.6)
    ax.text(0, lo - pad * 0.6, "9:30 AM", color="#94a3b8", fontsize=14)
    fig.canvas.draw()
    return Image.fromarray(np.asarray(fig.canvas.buffer_rgba()).copy(), "RGBA")

def sc6(g, i=6):  # market reaction
    t = g - CUTS[7]; dur = CUTS[8] - CUTS[7]
    a0, _ = cap_abs(6, 0); a1, _ = cap_abs(6, 1); a2, _ = cap_abs(6, 2); a3, _ = cap_abs(6, 3)
    if g < a1 - 0.1:   # shot A: the headline card
        base = photo_bg(t, dur, push=(1.12, 1.16), blur=8, dark=0.55)
        card = news_card("CNBC", "Dec 9, 2026", "Fed approves rate hike, signals two more coming in 2027 despite Trump's protests", accent=RED, kind="LIVE")
        card_swing(base, card, W / 2, 640, g, CUTS[7] + 0.0, dur=0.45, tilt=-2)
        legibility(base, 1000, 1700)
        overlays(base, g, 6, cred="Headline: CNBC, Dec 9, 2026")
        return base
    base = bg_navy().copy()
    tt = g - (a1 - 0.1)
    chart = intraday_img(tt, 3, "SPX")
    alpha_paste(base, chart, (40, 280))
    pill(base, "S&P 500 · TODAY · 5-MIN", 60, 290, a1 - 0.1, g, bg=BG2, fg=IVORY, size=28, pop=False)
    tiles = [("S&P 500", D["SPX"]["react_pct"], 2, "%", True, a1),
             ("BITCOIN", D["BTC"]["react_pct"], 2, "%", True, a2),
             ("10Y YIELD", D["TNX"]["last"], 2, "%", False, a3),
             ("DOLLAR", D["DXY"]["react_pct"], 2, "%", True, a3 + 0.5)]
    for k, (nm, v, dec, suf, sg, ta) in enumerate(tiles):
        if g < ta - 0.05: continue
        x = 60 + (k % 2) * 490; y = 860 + (k // 2) * 175
        p = eo(prog(g, ta - 0.05, 0.18))
        card = ledger(470, 160, accent=(RED if (sg and v < 0) else HONEY), lit=prog(g, ta, 0.3))
        ImageDraw.Draw(card).text((90, 16), nm + (" · SINCE 2PM" if sg else " · NOW"), font=font("black", 24), fill=MUTED)
        alpha_paste(base, card, (lerp(W, x, p), y))
        if p >= 1:
            col = (GREEN if v >= 0 else RED) if sg else HONEY
            if nm == "DOLLAR": col = GREEN
            counter(base, x + 90, y + 52, g, ta + 0.03, 0, v, dec=dec, size=78, suffix=suf, sign=sg, col1=col, dur=0.4)
    overlays(base, g, 6, src=f"Yahoo Finance · since 2:00 PM ET · as of {ASOF}", src_t=a1)
    return base

def sc7(g, i=7):  # lit grid: tech / crypto / cash
    base = bg_navy().copy()
    a0, _ = cap_abs(7, 0)
    trig = [cap_abs(7, k)[0] for k in (1, 2, 3)]
    rows = [("1", "TECH", f"NASDAQ 100  {D['NDX']['react_pct']:+.2f}% since 2PM".replace("-", "−"), RED),
            ("2", "CRYPTO", f"BITCOIN  {D['BTC']['react_pct']:+.2f}% since 2PM".replace("-", "−"), RED),
            ("3", "CASH", f"3-MONTH T-BILL  {D['IRX']['last']:.2f}% YIELD", GREEN)]
    for k, (n, ttl, sub, col) in enumerate(rows):
        ta = a0 + 0.1 * k
        p = eo(prog(g, ta, 0.3))
        if p <= 0: continue
        lit = prog(g, trig[k], 0.15)
        card = ledger(960, 250, accent=HONEY, lit=lit)
        d = ImageDraw.Draw(card)
        d.rounded_rectangle([96, 40, 176, 120], 12, fill=HONEY if lit > 0 else (60, 64, 78))
        d.text((122, 46), n, font=font("black", 60), fill=INK)
        d.text((206, 36), ttl, font=font("black", 92), fill=HONEY if lit > 0 else (120, 125, 140))
        d.text((100, 160), sub, font=font("xbold", 36), fill=(col if lit > 0 else (90, 95, 110)))
        y = lerp(1300, 300 + k * 280, p)
        alpha_paste(base, card, (60, y), alpha=p)
    overlays(base, g, 7, src=f"Yahoo Finance · as of {ASOF}", src_t=trig[0])
    return base

def sc8(g, i=8):  # split screen: two paths
    t = g - CUTS[9]
    base = bg_navy().copy()
    a0, _ = cap_abs(8, 0); a1, _ = cap_abs(8, 1); a2, _ = cap_abs(8, 2)
    top = (280, 680); bot = (720, 1120)
    p0 = eo(prog(g, CUTS[9], 0.3))
    for (y0, y1), col, ta, t1, t2, t3 in [(top, GREEN, a1, "IF INFLATION COOLS", "2027 hikes may never come", "STOCKS CAN RALLY"),
                                          (bot, RED, a2, "IF IT STICKS", "5% yields stay", "PRESSURE STAYS ON")]:
        lit = prog(g, ta, 0.2)
        dim = 0.35 + 0.65 * lit
        panel = Image.new("RGBA", (W - 80, y1 - y0), mix((14, 22, 40), col, 0.18 * lit) + (255,))
        d = ImageDraw.Draw(panel)
        d.rounded_rectangle([0, 0, panel.width - 1, panel.height - 1], 20, outline=col + (int(255 * lit),), width=6)
        d.text((44, 40), t1, font=font("black", 70), fill=mix((90, 95, 110), col, lit))
        d.text((44, 140), t2, font=font("semi", 40), fill=mix((90, 95, 110), IVORY, lit))
        if lit > 0.5:
            f = font("black", 84); d.rounded_rectangle([40, 230, 70 + text_size(t3, f)[0], 340], 10, fill=col)
            d.text((54, 236), t3, font=f, fill=INK if col == GREEN else WHITE)
        rp = panel.copy(); rp.putalpha(Image.eval(panel.getchannel("A"), lambda v: int(v * p0)))
        alpha_paste(base, rp, (40, y0))
    # yellow divider drops first
    d = ImageDraw.Draw(base); wdt = int(W * eo(prog(g, CUTS[9] - 0.1, 0.25)))
    d.rectangle([W / 2 - wdt / 2, 697, W / 2 + wdt / 2, 703], fill=HONEY)
    if g > a0: pill(base, "TWO PATHS", W / 2, 676, a0, g, bg=HONEY, fg=INK, size=34, ha="center")
    overlays(base, g, 8)
    return base

def sc9(g, i=9):  # plan + CTA
    base = bg_navy().copy()
    a0, _ = cap_abs(9, 0); a1, _ = cap_abs(9, 1); a2, _ = cap_abs(9, 2)
    head3d(base, "MY PLAN", W / 2, 290, CUTS[10] + 0.05, g, size=120, top=(255, 230, 120), bot=(255, 160, 20), side=(110, 55, 0), depth=12)
    dur0 = TL["lines"][9]["caps"][0]["b"] - TL["lines"][9]["caps"][0]["a"]
    for k, s in enumerate(["SMALLER SIZE", "TIGHTER STOPS", "WATCH THE NEXT CPI"]):
        ta = a0 + k * dur0 / 3
        p = prog(g, ta, 0.2)
        if p <= 0: continue
        card = ledger(900, 120, accent=HONEY, lit=1)
        d = ImageDraw.Draw(card)
        d.rounded_rectangle([90, 26, 158, 94], 12, fill=HONEY); d.text((104, 22), "✓", font=font("black", 60), fill=INK)
        d.text((190, 26), s, font=font("black", 62), fill=IVORY)
        alpha_paste(base, card, (lerp(W, 90, eo(p)), 470 + k * 150))
    if g > a1:
        pill(base, "NOT FINANCIAL ADVICE", W / 2, 960, a1, g, bg=RED, fg=WHITE, size=44, ha="center")
    if g > a2:
        p = prog(g, a2, 0.16)
        im = head3d_img("TAP FOLLOW", size=110, top=(255, 255, 255), bot=(200, 210, 230), side=(40, 50, 80), depth=10, fname="black")
        im = scaled(im, lerp(1.4, 1, back(p)))
        paste_with_shadow(base, im, (W / 2 - im.width / 2, 1060), alpha=min(1, p * 4))
    overlays(base, g, 9)
    return base

SCENES = [sc_cover, sc0, sc1, sc2, sc3, sc4, sc5, sc6, sc7, sc8, sc9]

def frame(g):
    for k in range(len(SCENES)):
        if CUTS[k] <= g < CUTS[k + 1] or k == len(SCENES) - 1:
            return SCENES[k](g)

def render_scene(k):
    os.makedirs(os.path.join(HERE, "scenes"), exist_ok=True)
    out = os.path.join(HERE, "scenes", f"s{k:02d}.mp4")
    f0 = round(CUTS[k] * FPS); f1 = round(CUTS[k + 1] * FPS)
    wr = Writer(out)
    if k == 0:
        im = sc_cover(0)
        for f in range(f0, f1): wr.add(im)
    else:
        # soft dissolve from the previous scene (the turn keeps its hard cut + white flash)
        dz = 0.0 if k == 5 else (0.2 if k == 1 else 0.35)
        for f in range(f0, f1):
            g = f / FPS; cur = SCENES[k](g)
            p = (g - CUTS[k]) / dz if dz else 1
            if p < 1:
                prev = SCENES[k - 1](g if k > 1 else 0)
                cur = Image.blend(prev.convert("RGB"), cur.convert("RGB"), eio(p))
            wr.add(cur)
    wr.close(); return out

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "preview":
        frame(float(sys.argv[2])).save(sys.argv[3])
    elif cmd == "scene":
        print(render_scene(int(sys.argv[2])))
    elif cmd == "cuts":
        print(json.dumps({"cuts": CUTS, "starts": STARTS, "end": END}))
    elif cmd == "all":
        from multiprocessing import Pool
        with Pool(4) as pool:
            for r in pool.imap_unordered(render_scene, sorted(range(len(SCENES)), key=lambda k: -(CUTS[k + 1] - CUTS[k]))): print(r, flush=True)
        json.dump({"cuts": CUTS, "starts": STARTS, "end": END}, open(os.path.join(HERE, "cuts.json"), "w"))
