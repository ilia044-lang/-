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
    end = t - GAP + (0.45 if LINES[-1][2] is None else TAIL)
    json.dump(dict(segs=segs, end=end), open(os.path.join(OUT, "timeline.json"), "w"), indent=1)
    print("END", round(end, 1))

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
def sub_chunks(text, dur, maxw=None):
    maxw = maxw or globals().get("CAPW", 6)
    for _a, _b in CAPFIX: text = text.replace(_a, _b)          # chunk the caption text, not the spoken text
    words = text.split(); phrases = []; cur = []
    for w in words:
        cur.append(w)
        if w[-1] in ".?!,": phrases.append(cur); cur = []
    if cur: phrases.append(cur)
    chunks = []
    for ph in phrases:                                   # balanced split: no 1-2 word orphans
        k = -(-len(ph) // maxw); n = len(ph)
        for i in range(k): chunks.append(" ".join(ph[round(i * n / k):round((i + 1) * n / k)]))
    tot = sum(len(c) + 1 for c in chunks); acc = 0; out = []
    for c in chunks: out.append((acc / tot * dur, (acc + len(c) + 1) / tot * dur, c)); acc += len(c) + 1
    return out
def sub_img(text):
    key = ("s", text)
    if key in _c: return _c[key]
    for _a, _b in CAPFIX: text = text.replace(_a, _b)
    f = font("black", globals().get("CAPSIZE", 60)); words = text.split(); lines = []; cur = ""
    for w in words:
        t = (cur + " " + w).strip()
        if text_size(t, f)[0] > 860 and cur: lines.append(cur); cur = w
        else: cur = t
    lines.append(cur); lh = int(globals().get("CAPSIZE", 60) * 1.27)
    im = Image.new("RGBA", (VW, lh * len(lines) + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for j, ln in enumerate(lines):
        w, h, b = text_size(ln, f); d.text(((VW - w) / 2 - b[0], 8 + j * lh - b[1]), ln, font=f, fill=WHITE, stroke_width=7, stroke_fill=(6, 8, 16))
    _c[key] = im; return im
def panel(w, h, r=30):
    im = rrect(w, h, r, PANEL + (228,)); ImageDraw.Draw(im).rounded_rectangle([0, 0, w - 1, h - 1], r, outline=(48, 60, 88, 255), width=2); return im
def big_num(text, size, col):
    return head3d_img(text, size=size, top=tuple(min(255, c + 40) for c in col), bot=col, side=tuple(c // 3 for c in col), depth=14)

PX, PY, PW, PH = 30, 590, 1020, 760        # main visual panel

def line_chart(base, xs, ys, box, t_draw, col, w=8, hi=None, dots=False, ymin=None, ymax=None, labels=True, fill=True, lab="${:.0f}"):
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
            d.line([(x0, y), (x0 + bw, y)], fill=GRID + (255,), width=1); d.text((x0 - 8, y - 14), lab.format(v), font=f, fill=MUTED, anchor="ra")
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


def ymap(v, ys, box, ymin=None, ymax=None):
    x0, y0, bw, bh = box; lo = min(ys) if ymin is None else ymin; hi_v = max(ys) if ymax is None else ymax; pad = (hi_v - lo) * 0.12
    lo -= pad; hi_v += pad; return y0 + bh * (1 - (v - lo) / (hi_v - lo))
def dashed(im, x0, x1, y, col, w=3, dash=18):
    d = ImageDraw.Draw(im); x = x0
    while x < x1: d.line([(x, y), (min(x1, x + dash), y)], fill=col, width=w); x += dash * 2
DAYS = ["MON", "TUE", "WED", "THU", "FRI"]
def week_strip(im, active, y, t, t0, dates=("DEC 14", "DEC 15", "DEC 16", "DEC 17", "DEC 18")):
    w = 178; gap = 14; x0 = (VW - (5 * w + 4 * gap)) / 2
    for k in range(5):
        on = k == active; c = rrect(w, 104, 18, (HONEY if on else (30, 38, 58)) + (255 if on else 235,))
        d = ImageDraw.Draw(c); f1 = font("black", 40); f2 = font("semi", 22)
        d.text((w / 2, 18), DAYS[k], font=f1, fill=INK if on else (150, 160, 182), anchor="ma")
        d.text((w / 2, 68), dates[k], font=f2, fill=INK if on else (110, 120, 142), anchor="ma")
        p = 1.0 if not on else back(prog(t, t0, 0.3))
        cc = scaled(c, lerp(0.85, 1.06, p)) if on else c
        alpha_paste(im, cc, (x0 + k * (w + gap) + (w - cc.width) / 2, y + (104 - cc.height) / 2))

