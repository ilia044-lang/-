"""Market Mind Short (1080x1920): KRE fell 10 days in a row, first time since launch (2006).
Usage: python3 kre.py voice | preview <t> out.png | render | audio | cover
Data: Yahoo Finance daily closes (hist.json, KREd). All numbers recomputed here from that file."""
import os, sys, json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); AI = os.path.join(HERE, "..", "ai"); sys.path.insert(0, AI)
from engine import font, text_size, head3d_img, pill_img, _cap_chunk_img, parse_cap, scaled, paste_with_shadow, alpha_paste, \
    rrect, back, prog, eo, eio, clamp, lerp, mix, HONEY, INK, RED, GREEN, BLUE, FPS

VW, VH = 1080, 1920
NAVY = (10, 14, 26); PANEL = (17, 23, 38); GRID = (40, 50, 72); MUTED = (150, 160, 182); WHITE = (245, 246, 250)

# ---------------- data ----------------
K = json.load(open(os.path.join(HERE, "hist.json")))["KREd"]
D = [d for d, _ in K]; C = [v for _, v in K]; IDX = {d: i for i, d in enumerate(D)}
def streaks(minlen=8):
    out = []; run = 0
    for i in range(1, len(C)):
        if C[i] < C[i - 1]: run += 1
        else:
            if run >= minlen: out.append((run, i - run, i - 1))
            run = 0
    if run >= minlen: out.append((run, len(C) - run, len(C) - 1))
    return out
ST = streaks(8)
assert [s[0] for s in ST] == [8, 8, 8, 8, 10], ST
CUR = ST[-1]; PAST = ST[:4]
P0, P1 = C[CUR[1] - 1], C[CUR[2]]                      # close before the streak, last close
assert round(P0, 2) == 70.35 and round(P1, 2) == 62.54
PCT = (P1 / P0 - 1) * 100                               # -11.1
AFTER = [(C[min(len(C) - 1, e + 21)] / C[e] - 1) * 100 for _, s, e in PAST]   # 21 trading days later
assert all(a < 0 for a in AFTER)
MON = ["", "JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
def lab(d): return f"{MON[int(d[5:7])]} {d[:4]}"
CASES = [("OCT 2007", PAST[0]), ("JAN 2016", PAST[1]), ("OCT 2018", PAST[2]), ("APR 2022", PAST[3])]

# ---------------- script ----------------
LINES = [
 (0, "If you own bank stocks, this has never happened before.", "KRE: {FIRST TIME} | EVER"),
 (1, "The regional bank E T F, K R E, closed lower ten trading days in a row.", "KRE · REGIONAL BANKS | {10} RED CLOSES"),
 (1, "From seventy thirty-five, to sixty-two fifty-four. Down eleven percent.", "$70.35 → {$62.54} | {−11.1%}"),
 (2, "Since K R E launched in two thousand six, its longest losing streak was eight days.", "SINCE 2006: | LONGEST WAS {8 DAYS}"),
 (2, "This one is ten.", "THIS ONE: {10 DAYS}"),
 (3, "Those eight-day streaks happened four times. Two thousand seven, twenty sixteen, twenty eighteen, and twenty twenty-two.", "{4} TIMES BEFORE"),
 (4, "A month after every one of them, K R E was lower.", "A MONTH LATER: | {LOWER} EVERY TIME"),
 (5, "But four cases is a small sample. It's a pattern, not a promise.", "4 CASES = | {SMALL SAMPLE}"),
 (6, "So, is this the bottom, or just the start? Tell me in the comments.", "THE BOTTOM, OR | {JUST THE START}?"),
 (6, "Not financial advice.", "THE BOTTOM, OR | {JUST THE START}?"),
]
SRC = {0: None, 1: "YAHOO FINANCE · DAILY CLOSES TO DEC 11, 2026", 2: "YAHOO FINANCE · KRE DAILY CLOSES SINCE JUN 2006 · THESTREET",
       3: "YAHOO FINANCE · KRE DAILY CLOSES, JUN 2006 TO DEC 11, 2026", 4: "YAHOO FINANCE · 21 TRADING DAYS AFTER EACH STREAK",
       5: "YAHOO FINANCE · KRE DAILY CLOSES SINCE JUN 2006", 6: None}
# photo per scene: (file, credit, darkness 0..1, zoom direction)
PH_DIR = os.path.join(HERE, "photos")
PHOTOS = {0: ("key1.jpg", "PHOTO: JIKATU · CC BY-SA 2.0", 0.42), 1: ("regions2.jpg", "PHOTO: CAPCASE · CC BY 2.0", 0.64),
          2: ("nyse.jpg", "PHOTO: JEFFREY ZELDMAN · CC BY 2.0", 0.64), 3: ("wallst.jpg", "PHOTO: AJAY SURESH · CC BY 4.0", 0.66),
          4: ("key2.jpg", "PHOTO: D COETZEE · CC0", 0.66), 5: ("nyse.jpg", "PHOTO: JEFFREY ZELDMAN · CC BY 2.0", 0.66),
          6: ("regions2.jpg", "PHOTO: CAPCASE · CC BY 2.0", 0.62)}
OUT = os.path.join(HERE, "build"); os.makedirs(OUT, exist_ok=True)
GAP = 0.22; FIRST = 0.12; TAIL = 1.4
def say(x): return x

def voice():
    sys.path.insert(0, "/root/.claude/plugins/synced/4bbde522-2b2a-4e75-b3f8-94c689943c66_42285a9a-13d4-4633-a317-bc2a2f726c55/trading-tiktok-video/skills/trading-tiktok-video/scripts")
    import vidlib; vidlib.SK = os.path.join(AI, "..", "kokoro")
    res = vidlib.tts([say(t) for _, t, _ in LINES], prefix="k", voice="am_michael", speed=1.2, outdir=OUT)
    t = FIRST; segs = []
    for (sc, txt, hd), (p, d) in zip(LINES, res):
        segs.append(dict(t0=t, dur=d, wav=p, scene=sc)); t += d + GAP
    json.dump(dict(segs=segs, end=t - GAP + TAIL), open(os.path.join(OUT, "timeline.json"), "w"), indent=1)
    print("END", round(t - GAP + TAIL, 1))

TL = json.load(open(os.path.join(OUT, "timeline.json"))) if os.path.exists(os.path.join(OUT, "timeline.json")) else None
if TL:
    for _s, _l in zip(TL["segs"], LINES): _s["scene"] = _l[0]       # scene map follows LINES (voice unchanged)
def seg_at(t):
    j = 0
    for i, s in enumerate(TL["segs"]):
        if t >= s["t0"] - (GAP if i else 99): j = i
    return j
def scene_start(sc):
    return min(s["t0"] for s in TL["segs"] if s["scene"] == sc)
def scene_end(sc):
    nxt = [s["t0"] for s in TL["segs"] if s["scene"] == sc + 1]
    return (nxt[0] - GAP) if nxt else TL["end"]
def at_word(j, word):
    s = TL["segs"][j]; txt = LINES[j][1]; k = txt.find(word); return s["t0"] + s["dur"] * max(0, k) / len(txt)

# ---------------- drawing helpers ----------------
_c = {}
def bg():
    if "bg" not in _c:
        a = np.zeros((VH, VW, 3), np.float32); y = np.linspace(0, 1, VH)[:, None, None]
        a[:] = np.array(NAVY, np.float32) * (1 - y * 0.35) + np.array((4, 6, 12), np.float32) * (y * 0.35)
        im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
        for x in range(0, VW, 60): d.line([(x, 0), (x, VH)], fill=(16, 21, 36))
        for yy in range(0, VH, 60): d.line([(0, yy), (VW, yy)], fill=(16, 21, 36))
        _c["bg"] = im
    return _c["bg"].copy()
def _photo_base(fn):
    key = ("pb", fn)
    if key not in _c:
        im = Image.open(os.path.join(PH_DIR, fn)).convert("RGB"); W, H = int(VW * 1.18), int(VH * 1.18)
        sc_ = max(W / im.width, H / im.height); im = im.resize((int(im.width * sc_ + 1), int(im.height * sc_ + 1)), Image.LANCZOS)
        l, tp = (im.width - W) // 2, (im.height - H) // 2; _c[key] = im.crop((l, tp, l + W, tp + H))
    return _c[key]
def photo_bg(sc, t):
    fn, cred, dark = PHOTOS[sc]; base = _photo_base(fn)
    a, b = scene_start(sc) - GAP, scene_end(sc); p = clamp((t - a) / max(0.5, b - a + 0.6))
    z = lerp(1.0, 1.12, p) if sc % 2 == 0 else lerp(1.12, 1.0, p)          # slow push in / pull out
    W, H = int(VW * 1.18 / z), int(VH * 1.18 / z); cx, cy = base.width / 2 + (sc % 3 - 1) * 30 * p, base.height / 2
    crop = base.crop((int(cx - W / 2), int(cy - H / 2), int(cx - W / 2) + W, int(cy - H / 2) + H)).resize((VW, VH), Image.BILINEAR)
    if sc != 0 and sc != 6: crop = crop.filter(ImageFilter.GaussianBlur(3))
    k = "grad%.2f" % dark
    if k not in _c:
        y = np.linspace(0, 1, VH)[:, None]; al = np.clip(dark + 0.25 * (np.abs(y - 0.45) * 2) ** 1.5, 0, 0.97)
        g = np.zeros((VH, VW, 4), np.uint8); g[..., :3] = NAVY; g[..., 3] = (np.repeat(al, VW, 1) * 255).astype(np.uint8)
        _c[k] = Image.fromarray(g, "RGBA")
    im = crop.convert("RGBA"); im.alpha_composite(_c[k])
    cr = small(cred, 20, (200, 206, 220)); alpha_paste(im, cr, (VW - cr.width - 36, 214), 0.85)
    return im
def small(text, size=26, col=MUTED, f="semi"):
    fo = font(f, size); w, h, b = text_size(text, fo)
    im = Image.new("RGBA", (w + 6, h + 10), (0, 0, 0, 0)); ImageDraw.Draw(im).text((3 - b[0], 5 - b[1]), text, font=fo, fill=col); return im
def headline_img(cap, size=100):
    key = ("h", cap, size)
    if key in _c: return _c[key]
    ims = []
    for ch in parse_cap(cap):
        im = _cap_chunk_img(tuple(ch), size)
        if im.width > 1010: im = scaled(im, 1010 / im.width)
        ims.append(im)
    h = sum(im.height - 4 for im in ims) + 8; out = Image.new("RGBA", (VW, h), (0, 0, 0, 0)); y = 0
    for im in ims: out.alpha_composite(im, (int((VW - im.width) / 2), int(y))); y += im.height - 4
    _c[key] = out; return out
def sub_chunks(text, dur, maxw=6):
    words = text.split(); chunks = []; cur = []
    for w in words:
        cur.append(w)
        if len(cur) >= maxw or w[-1] in ".?!,": chunks.append(" ".join(cur)); cur = []
    if cur: chunks.append(" ".join(cur))
    tot = sum(len(c) + 1 for c in chunks); acc = 0; out = []
    for c in chunks: out.append((acc / tot * dur, (acc + len(c) + 1) / tot * dur, c)); acc += len(c) + 1
    return out
def sub_img(text):
    key = ("s", text)
    if key in _c: return _c[key]
    text = text.replace("E T F", "ETF").replace("K R E", "KRE")
    f = font("black", 60); words = text.split(); lines = []; cur = ""
    for w in words:
        t = (cur + " " + w).strip()
        if text_size(t, f)[0] > 860 and cur: lines.append(cur); cur = w
        else: cur = t
    lines.append(cur); lh = 76
    im = Image.new("RGBA", (VW, lh * len(lines) + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for j, ln in enumerate(lines):
        w, h, b = text_size(ln, f); d.text(((VW - w) / 2 - b[0], 8 + j * lh - b[1]), ln, font=f, fill=WHITE, stroke_width=7, stroke_fill=(6, 8, 16))
    _c[key] = im; return im
def panel(w, h, r=30):
    im = rrect(w, h, r, PANEL + (228,)); ImageDraw.Draw(im).rounded_rectangle([0, 0, w - 1, h - 1], r, outline=(48, 60, 88, 255), width=2); return im
def big_num(text, size, col):
    return head3d_img(text, size=size, top=tuple(min(255, c + 40) for c in col), bot=col, side=tuple(c // 3 for c in col), depth=14)

PX, PY, PW, PH = 30, 590, 1020, 760        # main visual panel

def line_chart(base, xs, ys, box, t_draw, col, w=8, hi=None, dots=False, ymin=None, ymax=None, labels=True, fill=True):
    """Draw a progressive line chart into box (x,y,w,h). hi=(i0,i1,colour) highlights a span."""
    x0, y0, bw, bh = box; n = len(ys)
    lo = min(ys) if ymin is None else ymin; hi_v = max(ys) if ymax is None else ymax; pad = (hi_v - lo) * 0.12
    lo -= pad; hi_v += pad
    pts = [(x0 + bw * j / (n - 1), y0 + bh * (1 - (v - lo) / (hi_v - lo))) for j, v in enumerate(ys)]
    lay = Image.new("RGBA", base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if labels:
        f = font("semi", 24)
        for k in range(4):
            v = lo + pad + (hi_v - lo - 2 * pad) * k / 3; y = y0 + bh * (1 - (v - lo) / (hi_v - lo))
            d.line([(x0, y), (x0 + bw, y)], fill=GRID + (255,), width=1); d.text((x0 - 8, y - 14), f"${v:.0f}", font=f, fill=MUTED, anchor="ra")
    m = max(2, int(n * clamp(t_draw)))
    p = pts[:m]
    if fill and len(p) > 1:
        d.polygon(p + [(p[-1][0], y0 + bh), (p[0][0], y0 + bh)], fill=col + (40,))
    d.line(p, fill=col + (255,), width=w, joint="curve")
    if hi:
        i0, i1, hc = hi
        if m > i0:
            q = pts[max(0, i0 - 1):min(m, i1 + 1)]
            if len(q) > 1: d.line(q, fill=hc + (255,), width=w + 3, joint="curve")
    base.alpha_composite(lay)
    return pts

# ---------------- scenes ----------------
def sc0(t):        # hook = cover frame: bank towers photo, giant 10
    im = photo_bg(0, t)
    red = Image.new("RGBA", (VW, 900), RED + (0,)); ar = np.zeros((900, VW), np.uint8); ar[:] = (np.linspace(0, 70, 900)[:, None]).astype(np.uint8)
    red.putalpha(Image.fromarray(ar)); im.alpha_composite(red, (0, VH - 900))
    num = big_num("10", 560, RED); s_ = 1 + 0.03 * clamp(t / 4)
    n2 = scaled(num, s_); paste_with_shadow(im, n2, ((VW - n2.width) / 2, 575 - (n2.height - num.height) / 2), blur=34, off=(0, 22), op=0.75)
    dd = big_num("DAYS IN A ROW", 112, WHITE); alpha_paste(im, dd, ((VW - dd.width) / 2, 1130))
    tag = pill_img("KRE · REGIONAL BANKS ETF", HONEY, INK, size=46); alpha_paste(im, tag, ((VW - tag.width) / 2, 1290))
    return im

def chart_series():
    i0 = IDX["2026-09-01"]; return D[i0:], C[i0:], CUR[1] - i0, CUR[2] - i0
def sc1(t):        # chart: streak drawn in red, counter, price tags
    im = photo_bg(1, t); alpha_paste(im, panel(PW, PH), (PX, PY))
    ds, ys, s0, s1 = chart_series(); a = scene_start(1)
    box = (PX + 110, PY + 110, PW - 160, PH - 190)
    td = clamp((t - a + 0.6) / 1.6)
    pts = line_chart(im, ds, ys, box, td, BLUE, w=7, hi=(s0, s1 + 1, RED))
    f = font("semi", 24); d = ImageDraw.Draw(im)
    for lbl, dd in (("SEP", "2026-09-01"), ("OCT", "2026-10-01"), ("NOV", "2026-11-02"), ("DEC", "2026-12-01")):
        j = max(0, IDX.get(dd, IDX[min(D, key=lambda x: abs(IDX[x] - IDX[dd]) if dd in IDX else 0)]) - IDX["2026-09-01"]) if dd in IDX else None
        if j is not None: d.text((pts[j][0], PY + PH - 60), lbl, font=f, fill=MUTED, anchor="ma")
    alpha_paste(im, small("KRE · DAILY CLOSE", 26, MUTED, "black"), (PX + 30, PY + 28))
    # streak counter: one red dot per down day, synced to the second line
    j2 = 2; tc0 = TL["segs"][1]["t0"] + 0.3; tc1 = TL["segs"][1]["t0"] + TL["segs"][1]["dur"]
    nd = int(clamp((t - tc0) / max(0.1, tc1 - tc0)) * 10 + 0.0001) if t >= tc0 else 0
    for k in range(10):
        x = PX + PW - 60 - (9 - k) * 44; y = PY + 36
        col = RED if k < nd else (50, 60, 84); ImageDraw.Draw(im).ellipse([x - 15, y - 15 + 14, x + 15, y + 15 + 14], fill=col)
    if nd: alpha_paste(im, small(f"{nd} IN A ROW", 30, RED, "black"), (PX + PW - 60 - 9 * 44 - 10, PY + 70))
    # price tags at the second line
    ta = TL["segs"][j2]["t0"]
    if t >= ta - 0.1:
        pa = prog(t, ta, 0.25); tg = pill_img("NOV 27 · $70.35", (60, 72, 100), WHITE, size=30)
        x, y = pts[s0 - 1]; paste_with_shadow(im, scaled(tg, lerp(0.6, 1, back(pa))), (x - tg.width + 20, y - 80), alpha=min(1, pa * 3), blur=8, off=(0, 4))
    tb = at_word(j2, "sixty")
    if t >= tb - 0.1:
        pb = prog(t, tb, 0.25); tg = pill_img("DEC 11 · $62.54", RED, WHITE, size=30)
        x, y = pts[-1]; paste_with_shadow(im, scaled(tg, lerp(0.6, 1, back(pb))), (x - tg.width + 10, y + 26), alpha=min(1, pb * 3), blur=8, off=(0, 4))
    return im

def sc2(t):        # streak-length bars: 4 x 8 days vs 10 days
    im = photo_bg(2, t); alpha_paste(im, panel(PW, PH), (PX, PY))
    alpha_paste(im, small("LONGEST LOSING STREAKS · KRE SINCE 2006", 26, MUTED, "black"), (PX + 30, PY + 28))
    rows = [(lab(D[e]), 8, (90, 104, 136)) for _, s, e in PAST] + [("DEC 2026", 10, RED)]
    a = scene_start(2); tnow = at_word(4, "ten")
    for k, (lb, n, col) in enumerate(rows):
        t0 = a + 0.3 + k * 0.45 if k < 4 else tnow - 0.05
        p = eo(prog(t, t0, 0.5))
        if p <= 0: continue
        y = PY + 120 + k * 118; x0 = PX + 250; full = PW - 400; wv = full * n / 10 * p
        alpha_paste(im, small(lb, 36, WHITE if k == 4 else MUTED, "black"), (PX + 30, y + 14))
        if wv > 4: alpha_paste(im, rrect(int(wv), 76, 10, col + (255,)), (x0, y))
        for q in range(1, int(n * p) + 1):
            xx = x0 + full * q / 10 - 4; ImageDraw.Draw(im).line([(xx, y + 6), (xx, y + 70)], fill=(255, 255, 255, 60), width=2)
        alpha_paste(im, small(f"{n} DAYS", 38, RED if k == 4 else WHITE, "black"), (x0 + wv + 16, y + 14))
    if t >= tnow + 0.5:
        pp = prog(t, tnow + 0.5, 0.25); st = pill_img("FIRST TIME EVER", HONEY, INK, size=44).rotate(-3, expand=True, resample=Image.BICUBIC)
        paste_with_shadow(im, scaled(st, lerp(0.6, 1, back(pp))), (PX + PW - st.width - 40, PY + PH - st.height - 20), alpha=min(1, pp * 3))
    return im

def mini(case_i, w, h, t_draw):
    lb, (n, s, e) = CASES[case_i]; i0 = max(0, s - 8); i1 = min(len(C) - 1, e + 21)
    ys = C[i0:i1 + 1]; im = panel(w, h, 22)
    box = (24, 70, w - 48, h - 150); lay = im
    pts = line_chart(lay, None, ys, box, t_draw, BLUE, w=5, hi=(s - i0, e - i0 + 1, RED), labels=False, fill=False)
    if t_draw > 0.99:
        x, y = pts[e - i0]; ImageDraw.Draw(lay).line([(x, 66), (x, h - 80)], fill=(255, 255, 255, 70), width=2)
    alpha_paste(lay, small(lb, 30, WHITE, "black"), (22, 18))
    return lay, pts, e - i0
HSTEP = 3
def sc3(t):        # 20 years of KRE: the four 8-day streaks pop on the year words, then today
    im = photo_bg(3, t); alpha_paste(im, panel(PW, PH), (PX, PY)); a = scene_start(3)
    alpha_paste(im, small("KRE · DAILY CLOSE · 2006 TO 2026", 26, MUTED, "black"), (PX + 30, PY + 28))
    ys = C[::HSTEP]; box = (PX + 110, PY + 120, PW - 170, PH - 220)
    pts = line_chart(im, None, ys, box, clamp((t - a + 0.5) / 1.5), BLUE, w=4)
    f = font("semi", 24); d = ImageDraw.Draw(im)
    for yr in ("2008", "2012", "2016", "2020", "2024"):
        i = next(k for k, dd in enumerate(D) if dd[:4] == yr) // HSTEP; d.text((pts[min(i, len(pts) - 1)][0], PY + PH - 84), yr, font=f, fill=MUTED, anchor="ma")
    words = ["Two thousand", "twenty sixteen", "twenty eighteen", "twenty twenty"]
    for k, (lb, (n, s0, e0)) in enumerate(CASES + [("DEC 2026", CUR)]):
        tk = at_word(5, words[k]) if k < 4 else at_word(5, "twenty twenty") + 0.15
        if t < tk - 0.05: continue
        p = prog(t, tk - 0.05, 0.3); x, y = pts[min(e0 // HSTEP, len(pts) - 1)]; col = RED if k < 4 else HONEY
        r = lerp(4, 18, back(p)); d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=WHITE, width=3)
        tg = pill_img(lb if k < 4 else "NOW · 10 DAYS", col, WHITE if k < 4 else INK, size=26)
        ty = y + 34 if k % 2 == 0 else y - 34 - tg.height
        if k == 4: ty = y + 34
        tx = clamp((x - tg.width / 2 - PX) / (PW - tg.width - 20)) * (PW - tg.width - 20) + PX + 10
        paste_with_shadow(im, scaled(tg, lerp(0.6, 1, back(p))), (tx, ty), alpha=min(1, p * 3), blur=8, off=(0, 4))
    return im

def sc4(t):        # four past cases, month-after result
    im = photo_bg(4, t); a = scene_start(4) - 0.35; tl = a + 1.05
    w, h = 495, 370
    for k in range(4):
        t0 = a + k * 0.16
        if t < t0: continue
        p = eo(prog(t, t0, 0.35)); x = PX + (k % 2) * (w + 30); y = PY + (k // 2) * (h + 20)
        card, pts, ie = mini(k, w, h, clamp((t - t0) / 0.8) if t < tl else 1.0)
        if t >= tl + k * 0.3:
            pr = prog(t, tl + k * 0.3, 0.25); v = AFTER[k]
            tg = pill_img(f"MONTH LATER {v:.1f}%".replace("-", "−"), RED, WHITE, size=30)
            alpha_paste(card, scaled(tg, lerp(0.7, 1, back(pr))), (w - tg.width - 18, h - tg.height - 18), min(1, pr * 3))
        paste_with_shadow(im, card, (x, y + (1 - p) * 60), alpha=p, blur=16, off=(0, 10))
    return im

def sc5(t):        # small sample: count-ups give the scale
    im = photo_bg(5, t); alpha_paste(im, panel(PW, PH), (PX, PY)); a = scene_start(5)
    rows = [(2026 - 2006, "YEARS OF KRE", WHITE), (len(C), "TRADING DAYS", WHITE), (4, "CASES LIKE THIS", RED)]
    for k, (v, lb, col) in enumerate(rows):
        t0 = a + 0.1 + k * 0.55; p = prog(t, t0, 0.6)
        if p <= 0: continue
        n = int(round(v * eo(p))); y = PY + 70 + k * 190
        num = big_num(f"{n:,}", 120, col if k == 2 else (230, 236, 248)); alpha_paste(im, num, (PX + 60, y), min(1, p * 3))
        alpha_paste(im, small(lb, 44, MUTED if k < 2 else RED, "black"), (PX + 90 + num.width, y + 50), min(1, p * 3))
    tp = at_word(7, "pattern")
    if t >= tp:
        p = prog(t, tp, 0.3); c = pill_img("A PATTERN, NOT A PROMISE", HONEY, INK, size=52)
        paste_with_shadow(im, scaled(c, lerp(0.6, 1, back(p))), ((VW - c.width) / 2, PY + PH - 150), alpha=min(1, p * 3))
    return im

def sc6(t):        # question end card
    im = photo_bg(6, t); a = scene_start(6)
    for k, (txt, col) in enumerate((("THE BOTTOM", GREEN), ("JUST THE START", RED))):
        p = eo(prog(t, a + 0.2 + k * 0.35, 0.35)); c = panel(470, 300, 26)
        n = big_num("BOTTOM?" if k == 0 else "START?", 92, col)
        if n.width > 430: n = scaled(n, 430 / n.width)
        alpha_paste(c, n, ((470 - n.width) / 2, 95)); s = small("THE" if k == 0 else "OR JUST THE", 34, MUTED, "black")
        alpha_paste(c, s, ((470 - s.width) / 2, 40))
        paste_with_shadow(im, c, (PX + k * 550, PY + 60 + (1 - p) * 60), alpha=p, blur=18, off=(0, 12))
    tq = at_word(8, "Tell")
    if t >= tq:
        p = prog(t, tq, 0.3); c = pill_img("TELL ME IN THE COMMENTS ↓", HONEY, INK, size=50)
        paste_with_shadow(im, scaled(c, lerp(0.6, 1, back(p))), ((VW - c.width) / 2, PY + 460), alpha=min(1, p * 3))
    tn = TL["segs"][9]["t0"] - 0.1
    if t >= tn:
        c = small("NOT FINANCIAL ADVICE · EDUCATIONAL ONLY", 32, WHITE, "black"); alpha_paste(im, c, ((VW - c.width) / 2, PY + 590), min(1, (t - tn) / 0.2))
    return im
SCENES = [sc0, sc1, sc2, sc3, sc4, sc5, sc6]

# ---------------- transitions (vertical, designed; no dissolves) ----------------
def ss(x): x = clamp(x); return x * x * x * (x * (6 * x - 15) + 10)
_YY, _XX = np.mgrid[0:VH, 0:VW].astype(np.float32); _DIAG = _XX + (_YY - VH / 2) * 0.32
_HON = np.array(HONEY, np.float32); _INKC = np.array((10, 14, 24), np.float32)
def tr_push(a, b, p):
    e = ss(p); A = np.asarray(a.convert("RGB"), np.float32); B = np.asarray(b.convert("RGB"), np.float32)
    off = int(round(VW * (1 - e))); drift = int(round(VW * 0.28 * e)); out = np.empty_like(A)
    out[:, : VW - drift] = A[:, drift:]; out[:, VW - drift:] = A[:, -1:]; out *= (1 - 0.45 * e)
    if off > 0:
        x0 = max(0, off - 80); out[:, x0:off] *= np.linspace(1, 0.45, off - x0, dtype=np.float32)[None, :, None]
    out[:, off:] = B[:, : VW - off]
    if 0 < off < VW - 4: out[:, off:off + 4] = out[:, off:off + 4] * 0.3 + _HON * 0.7
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
def tr_bar(a, b, p, band=150, ink=22):
    pos = lerp(-band - ink - 700, VW + 700 + band, ss(p))
    m_all = np.clip((pos - _DIAG) / 2, 0, 1)[:, :, None]; m_ink = np.clip((pos - band - _DIAG) / 2, 0, 1)[:, :, None]
    m_b = np.clip((pos - band - ink - _DIAG) / 2, 0, 1)[:, :, None]
    A = np.asarray(a.convert("RGB"), np.float32); B = np.asarray(b.convert("RGB"), np.float32)
    out = A * (1 - m_all) + _HON * (m_all - m_ink) + _INKC * (m_ink - m_b) + B * m_b
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
TRS = {1: (tr_push, 0.5), 2: (tr_bar, 0.6), 3: (tr_push, 0.5), 4: (tr_push, 0.5), 5: (tr_push, 0.5), 6: (tr_bar, 0.6)}

def chrome(im, t, j, sc):
    # brand + date (top), headline, source, subtitles
    tag = pill_img("MARKET MIND", HONEY, INK, size=30); alpha_paste(im, tag, (40, 160))
    alpha_paste(im, small("DATA AS OF DEC 11, 2026 CLOSE", 26), (40 + tag.width + 16, 170))
    s = TL["segs"][j]; hd = LINES[j][2]
    ha = -1 if j == 0 else s["t0"] - GAP + 0.05
    if j > 0 and LINES[j - 1][2] == hd: ha = -1
    p = prog(t, ha, 0.2); him = headline_img(hd)
    sc_ = lerp(1.25, 1.0, back(p)) if ha >= 0 else 1.0; h2 = scaled(him, sc_)
    paste_with_shadow(im, h2, ((VW - h2.width) / 2, 290 + (him.height - h2.height) / 2), alpha=min(1, p * 4) if ha >= 0 else 1, blur=14, off=(0, 8), op=0.5)
    if SRC.get(sc): alpha_paste(im, small("SOURCE: " + SRC[sc], 24), (PX + 6, PY + PH + 14))
    for a, b, c in sub_chunks(LINES[j][1], s["dur"]):
        if s["t0"] + a - 0.04 <= t < s["t0"] + b - (0.04 if b < s["dur"] - 0.01 else -GAP):
            alpha_paste(im, sub_img(c), (0, 1410 if sc else 1420), min(1, (t - s["t0"] - a + 0.04) / 0.08) if t > 0.1 else 1)
    return im

def frame(t):
    j = seg_at(t); sc = TL["segs"][j]["scene"]
    def full(sc_, tt):
        jj = max(i for i, s in enumerate(TL["segs"]) if s["scene"] == sc_ and (s["t0"] - GAP <= tt or i == min(k for k, q in enumerate(TL["segs"]) if q["scene"] == sc_)))
        return chrome(SCENES[sc_](tt), tt, jj if TL["segs"][jj]["scene"] == sc_ else j, sc_).convert("RGB")
    cur = chrome(SCENES[sc](t), t, j, sc).convert("RGB")
    t_in = scene_start(sc) - GAP
    if sc > 0 and t < t_in + TRS[sc][1]:
        prev = full(sc - 1, t); cur = TRS[sc][0](prev, cur, (t - t_in) / TRS[sc][1])
    return cur

class VWriter:
    def __init__(self, path):
        self.p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{VW}x{VH}", "-r", str(FPS),
                                   "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    def add(self, im): self.p.stdin.write(im.tobytes())
    def close(self): self.p.stdin.close(); self.p.wait()
def chunk(args):
    f0, f1 = args; out = os.path.join(OUT, f"part{f0:05d}.mp4"); w = VWriter(out)
    for f in range(f0, f1): w.add(frame(f / FPS))
    w.close(); return out
def render():
    from multiprocessing import Pool
    nf = round(TL["end"] * FPS); jobs = [(a, min(nf, a + 150)) for a in range(0, nf, 150)]
    with Pool(4) as pool: parts = sorted(pool.map(chunk, jobs))
    lst = os.path.join(OUT, "list.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", os.path.join(OUT, "video.mp4")], check=True)
    for p in parts: os.remove(p)

def audio():
    sys.argv = ["x"]; sys.path.insert(0, AI)
    import music_mix as M, audio_lf as A
    voice = [(s["wav"], s["t0"]) for s in TL["segs"]]
    fx = []; cuts = []
    for j, s in enumerate(TL["segs"]):
        for a, b, c in sub_chunks(LINES[j][1], s["dur"]): fx.append((s["t0"] + a, A.pop(), 0.3))
        if j and s["scene"] != TL["segs"][j - 1]["scene"]: cuts.append((s["t0"] - GAP, s["scene"] in (2, 6)))
    wav = os.path.join(OUT, "mix.wav"); M.mix(TL["end"], voice, fx, cuts, wav, fade_in=0.2, head_bars=0)
    final = os.path.join(HERE, "kre_10_day_streak_short.mp4"); M.mux(os.path.join(OUT, "video.mp4"), wav, final); print(final)

def cover():
    frame(0.0).save(os.path.join(HERE, "cover_kre_short.png")); print("cover ok")

if __name__ == "__main__":
    c = sys.argv[1]
    if c == "voice": voice()
    elif c == "preview": frame(float(sys.argv[2])).save(sys.argv[3])
    elif c == "render": render()
    elif c == "audio": audio()
    elif c == "cover": cover()
