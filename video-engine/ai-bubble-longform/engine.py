"""Long-form engine — 16:9 1920x1080, PIL compositor + matplotlib 3D layers.
Look: dark navy channel identity, extruded 3D headlines, 3D charts, cards swinging in, live ticker.
Lemo-Opuscar Caption-News touches: chunk-slam captions with one yellow keyword, channel bug +
source tag, rolling fixed-cell counters, document highlighter sweeps, white flash on the turn,
split screen, lit grid, cuts on a 0.5 s grid.
"""
import os, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

W, H, FPS = 1920, 1080, 30
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.environ.get("FONTS", os.path.join(HERE, "..", "fonts"))

# ---- palette: channel navy + Lemo honey/red accents ----
BG = (11, 18, 32); BG2 = (17, 28, 51); GRID = (28, 39, 64)
WHITE = (248, 250, 252); IVORY = (247, 245, 239); MUTED = (148, 163, 184); GREY = (94, 92, 85)
HONEY = (255, 194, 26); RED = (255, 74, 61); GREEN = (34, 197, 94); BLUE = (56, 189, 248)
INK = (14, 14, 12); ORANGE = (251, 146, 60)

def hexc(c): return "#%02x%02x%02x" % c

@functools.lru_cache(None)
def font(name, size):
    path = {"black": "Inter-Black.otf", "xbold": "Inter-ExtraBold.otf", "semi": "Inter-SemiBold.otf",
            "anton": "Anton.ttf"}[name]
    return ImageFont.truetype(os.path.join(FONTS, path), size)

# ---- easing ----
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return 3 * x * x - 2 * x * x * x
def back(x, s=1.6):
    x = clamp(x); x -= 1; return x * x * ((s + 1) * x + s) + 1
def prog(t, a, d): return clamp((t - a) / d) if d > 0 else float(t >= a)
def win(t, a, b, d=0.2): return min(prog(t, a, d), clamp((b - t) / d))
def lerp(a, b, x): return a + (b - a) * x
def mix(c1, c2, x): return tuple(int(lerp(a, b, x)) for a, b in zip(c1, c2))

# ---- canvas helpers ----
def new_frame(color=BG):
    return Image.new("RGB", (W, H), color)

def vgrad(w, h, top, bot):
    a = np.linspace(0, 1, h)[:, None, None]
    arr = (np.array(top)[None, None, :] * (1 - a) + np.array(bot)[None, None, :] * a)
    return Image.fromarray(np.repeat(arr, w, axis=1).astype(np.uint8))

@functools.lru_cache(None)
def bg_navy():
    im = vgrad(W, H, (13, 22, 40), (6, 10, 20))
    # faint grid + radial glow
    d = ImageDraw.Draw(im)
    for y in range(0, H, 60): d.line([(0, y), (W, y)], fill=(20, 30, 52), width=1)
    for x in range(0, W, 60): d.line([(x, 0), (x, H)], fill=(18, 27, 47), width=1)
    return im

def alpha_paste(base, img, xy, alpha=1.0):
    """Paste RGBA img onto RGB base at xy with extra alpha multiplier."""
    if img.mode != "RGBA": img = img.convert("RGBA")
    if alpha < 1.0:
        a = img.getchannel("A").point(lambda v: int(v * alpha)); img = img.copy(); img.putalpha(a)
    base.paste(img, (int(xy[0]), int(xy[1])), img)

def shadow_of(img, blur=18, off=(0, 14), op=0.55):
    a = img.getchannel("A").point(lambda v: int(v * op))
    pad = blur * 3
    sh = Image.new("RGBA", (img.width + pad * 2, img.height + pad * 2), (0, 0, 0, 0))
    blk = Image.new("RGBA", img.size, (0, 0, 0, 255)); blk.putalpha(a)
    sh.paste(blk, (pad, pad), blk)
    return sh.filter(ImageFilter.GaussianBlur(blur)), (off[0] - pad, off[1] - pad)

def paste_with_shadow(base, img, xy, alpha=1.0, blur=18, off=(0, 14), op=0.55):
    sh, (dx, dy) = shadow_of(img, blur, off, op)
    alpha_paste(base, sh, (xy[0] + dx, xy[1] + dy), alpha)
    alpha_paste(base, img, xy, alpha)

def text_size(s, f):
    b = f.getbbox(s); return b[2] - b[0], b[3] - b[1], b

def rrect(w, h, r, fill, outline=None, width=0):
    im = Image.new("RGBA", (int(w), int(h)), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=fill, outline=outline, width=width)
    return im

def scaled(img, s):
    if abs(s - 1) < 1e-3: return img
    return img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.LANCZOS)

# ---- 3D extruded headline (channel identity) ----
@functools.lru_cache(256)
def head3d_img(text, size=120, top=(255, 214, 90), bot=(255, 150, 20), side=(120, 60, 0),
               depth=12, fname="anton", stroke=0):
    f = font(fname, size)
    w, h, b = text_size(text, f)
    pad = depth + 20
    mask = Image.new("L", (w + pad * 2, h + pad * 2), 0)
    ImageDraw.Draw(mask).text((pad - b[0], pad - b[1]), text, font=f, fill=255)
    out = Image.new("RGBA", mask.size, (0, 0, 0, 0))
    for k in range(depth, 0, -1):
        shade = mix(side, (0, 0, 0), k / depth * 0.5)
        layer = Image.new("RGBA", mask.size, shade + (255,))
        m = ImageChops.offset(mask, int(k * 0.5), k)
        out.paste(layer, (0, 0), m)
    g = vgrad(mask.width, mask.height, top, bot).convert("RGBA")
    out.paste(g, (0, 0), mask)
    # thin highlight edge on top
    edge = ImageChops.subtract(mask, ImageChops.offset(mask, 0, 2)).point(lambda v: int(v * 0.6))
    out.paste(Image.new("RGBA", mask.size, (255, 255, 255, 255)), (0, 0), edge)
    return out

def head3d(base, text, cx, y, t0, t, **kw):
    """Slam-in extruded headline centred at cx, top y. Scale 1.3->1 with back ease."""
    p = prog(t, t0, 0.16)
    if p <= 0: return
    img = head3d_img(text, **kw)
    s = lerp(1.3, 1.0, back(p))
    im = scaled(img, s)
    paste_with_shadow(base, im, (cx - im.width / 2, y - (im.height - img.height) / 2), alpha=min(1, p * 4))

# ---- pill / tags ----
def pill_img(text, bg, fg, size=34, fname="black", padx=22, pady=12, r=14):
    f = font(fname, size); w, h, b = text_size(text, f)
    im = rrect(w + padx * 2, h + pady * 2, r, bg + (255,))
    ImageDraw.Draw(im).text((padx - b[0], pady - b[1]), text, font=f, fill=fg)
    return im

def pill(base, text, x, y, t0, t, bg=HONEY, fg=INK, size=34, ha="left", pop=True, alpha=1.0):
    p = prog(t, t0, 0.18)
    if p <= 0: return None
    im = pill_img(text, bg, fg, size)
    s = lerp(0.6, 1.0, back(p)) if pop else 1.0
    im2 = scaled(im, s)
    xx = x - im2.width / 2 if ha == "center" else (x - im2.width if ha == "right" else x)
    paste_with_shadow(base, im2, (xx, y + (im.height - im2.height) / 2), alpha=min(1, p * 3) * alpha, blur=10, off=(0, 6), op=0.45)
    return im.size

# ---- channel bug + source tag (Caption News) ----
def bug(base, t, topic="FED DECISION", sub="DEC 9 · 2026"):
    f1 = font("black", 30); f2 = font("semi", 24)
    w1, h1, b1 = text_size(topic, f1)
    blk = rrect(w1 + 36, 54, 6, HONEY + (255,))
    ImageDraw.Draw(blk).text((18 - b1[0], (54 - h1) / 2 - b1[1]), topic, font=f1, fill=INK)
    alpha_paste(base, blk, (56, 44))
    d = ImageDraw.Draw(base)
    d.text((56 + blk.width + 16, 44 + 14), sub, font=f2, fill=IVORY)

def source_tag(base, t, t0, label):
    p = eo(prog(t, t0, 0.2))
    if p <= 0: return
    f1 = font("black", 22); f2 = font("semi", 22)
    a = "SOURCE"; wa, ha, ba = text_size(a, f1); wb, hb, bb = text_size(label, f2)
    im = Image.new("RGBA", (wa + wb + 60, 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, wa + 24, 39], 5, fill=IVORY + (255,))
    d.text((12 - ba[0], 20 - ha / 2 - ba[1]), a, font=f1, fill=INK)
    d.rounded_rectangle([wa + 24, 0, wa + wb + 56, 39], 5, fill=(20, 22, 26, 235))
    d.text((wa + 40 - bb[0], 20 - hb / 2 - bb[1]), label, font=f2, fill=IVORY)
    x = lerp(-im.width, 56, p)
    alpha_paste(base, im, (x, 112))

def credit(base, text, y=None):
    f = font("semi", 19); w, h, b = text_size(text, f)
    im = rrect(w + 24, h + 16, 6, (0, 0, 0, 128))
    ImageDraw.Draw(im).text((12 - b[0], 8 - b[1]), text, font=f, fill=(230, 230, 230))
    alpha_paste(base, im, (W - im.width - 40, y if y is not None else 44))

# ---- rolling number with fixed-width digit cells ----
def num_img(s, size, color, fname="black"):
    f = font(fname, size)
    cell = max(text_size(c, f)[0] for c in "0123456789")
    chars = []
    for ch in s:
        cw = cell if ch.isdigit() else text_size(ch, f)[0] + (6 if ch in "%." else 4)
        if ch == " ": cw = size // 4
        chars.append((ch, cw))
    tw = sum(c[1] for c in chars); asc, desc = f.getmetrics()
    im = Image.new("RGBA", (tw + 8, asc + desc), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 4
    for ch, cw in chars:
        if ch != " ":
            cwid = text_size(ch, f)[0]
            d.text((x + (cw - cwid) / 2 - f.getbbox(ch)[0], 0), ch, font=f, fill=color)
        x += cw
    return im

def fmt_num(v, dec, prefix="", suffix="", sign=False, comma=True):
    s = f"{abs(v):,.{dec}f}" if comma else f"{abs(v):.{dec}f}"
    sg = ("+" if v >= 0 else "−") if sign else ("−" if v < 0 else "")
    return f"{sg}{prefix}{s}{suffix}"

def counter(base, x, y, t, t0, v0, v1, dec=2, size=120, prefix="", suffix="", sign=False,
            dur=0.45, col0=IVORY, col1=HONEY, block=None, ha="left", fname="black"):
    """Counter rolls v0->v1 (ease-out) and turns colour when it lands. block=(bg) draws a block behind."""
    p = prog(t, t0, dur)
    if t < t0: return None
    v = lerp(v0, v1, eo(p)); landed = p >= 1
    s = fmt_num(v, dec, prefix, suffix, sign)
    col = col1 if landed else col0
    if block is not None:
        col = INK if landed or True else col
    im = num_img(s, size, col, fname)
    if block is not None:
        full = im.width + 40
        bw = max(2, int(full * eo(prog(t, t0 - 0.06, 0.12))))
        bl = rrect(full, im.height + 10, 8, block + (255,))
        bl.alpha_composite(im, (20, 6))
        im = bl.crop((0, 0, bw, bl.height)) if bw < full else bl
    xx = x - im.width / 2 if ha == "center" else (x - im.width if ha == "right" else x)
    pop = 1 + 0.08 * (1 - eo(prog(t, t0 + dur, 0.2))) if landed else 1
    im2 = scaled(im, pop)
    paste_with_shadow(base, im2, (xx - (im2.width - im.width) / 2, y - (im2.height - im.height) / 2), blur=14, off=(0, 8), op=0.5)
    return im.size

# ---- captions: chunk slam + one yellow keyword ----
def _cap_chunk_img(words, size):
    """words: list of (word, is_key). Returns RGBA of the chunk with yellow block behind key."""
    f = font("black", size)
    sp = size * 0.28
    ws = [(w, k, text_size(w, f)) for w, k in words]
    tw = sum(x[2][0] for x in ws) + sp * (len(ws) - 1) + 40
    asc, desc = f.getmetrics(); hh = asc + desc + 16
    im = Image.new("RGBA", (int(tw) + 10, hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x = 14
    for w, k, (ww, wh, b) in ws:
        if k:
            d.rounded_rectangle([x - 10, 6, x + ww + 10, hh - 4], 8, fill=HONEY + (255,))
        x += ww + sp
    x = 14
    shadow = Image.new("RGBA", im.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(shadow)
    for w, k, (ww, wh, b) in ws:
        if not k: ds.text((x - b[0] + 3, 8 + 4), w, font=f, fill=(0, 0, 0, 200))
        d2 = d
        d2.text((x - b[0], 8), w, font=f, fill=INK if k else IVORY)
        x += ww + sp
    shadow = shadow.filter(ImageFilter.GaussianBlur(6))
    shadow.alpha_composite(im)
    return shadow

def parse_cap(s):
    """'THE FED {HIKED} AGAIN | TWELVE TO ZERO' -> list of chunks, each list of (word, key)."""
    chunks = []
    for part in s.split("|"):
        words = []
        for w in part.strip().split():
            k = w.startswith("{") or w.endswith("}") or ("{" in w)
            words.append((w.replace("{", "").replace("}", ""), k))
        chunks.append(words)
    return chunks

def caption(base, t, t0, t1, text, y=760, size=64, maxw=1100):
    """Chunks slam 0.12 s apart, each on its own line, left aligned at x=60."""
    if not (t0 <= t < t1): return
    chunks = parse_cap(text)
    out = 1 - eo(prog(t, t1 - 0.12, 0.12))
    yy = y
    for i, ch in enumerate(chunks):
        p = prog(t, t0 + i * 0.12, 0.13)
        if p <= 0: break
        im = _cap_chunk_img(tuple(ch), size)
        if im.width > maxw: im = scaled(im, maxw / im.width)
        s = lerp(1.3, 1.0, back(p))
        im2 = scaled(im, s)
        x = 64 - (im2.width - im.width) * 0.15
        alpha_paste(base, im2, (x, yy - (im2.height - im.height) / 2), min(1, p * 6) * out)
        yy += im.height - 6

# ---- bottom/top gradients for legibility ----
@functools.lru_cache(None)
def grad_mask(y0, y1, a0, a1, top=False):
    a = np.zeros((H, W), np.float32)
    ys = np.arange(H)[:, None]
    g = np.clip((ys - y0) / max(1, (y1 - y0)), 0, 1)
    a[:] = (a0 + (a1 - a0) * g) * 255 if not top else (a1 + (a0 - a1) * g) * 255
    if top: a[ys[:, 0] > y1, :] = 0
    im = Image.new("RGBA", (W, H), (4, 7, 14, 0)); im.putalpha(Image.fromarray(a.astype(np.uint8)))
    return im

def legibility(base, y0=560, y1=1080, top=True):
    alpha_paste(base, grad_mask(y0, y1, 0.0, 0.86), (0, 0))
    if top: alpha_paste(base, grad_mask(0, 200, 0.0, 0.6, top=True), (0, 0))

# ---- white flash ----
def flash(base, t, t0, dur=0.08):
    if t0 <= t < t0 + dur:
        a = 1 - (t - t0) / dur
        return Image.blend(base, Image.new("RGB", base.size, (255, 255, 255)), a * 0.9)
    return base

# ---- perspective warp (card swinging in) ----
def _coeffs(src, dst):
    A = []; B = []
    for (x, y), (X, Y) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -X * x, -X * y]); A.append([0, 0, 0, x, y, 1, -Y * x, -Y * y]); B += [X, Y]
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()

def card_swing(base, card, cx, cy, t, t0, dur=0.5, from_angle=70, scale=1.0, alpha=1.0, tilt=-2.0):
    """Card rotates around its vertical axis from from_angle to ~0 (with tilt deg) and settles."""
    p = prog(t, t0, dur)
    if p <= 0: return
    ang = math.radians(lerp(from_angle, 0, back(p, 1.2)))
    w, h = card.width * scale, card.height * scale
    f = 1800.0
    pts = []
    for (x, y) in [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]:
        X = x * math.cos(ang); Z = x * math.sin(ang)
        k = f / (f + Z)
        rx, ry = X * k, y * k
        tr = math.radians(tilt)
        rx, ry = rx * math.cos(tr) - ry * math.sin(tr), rx * math.sin(tr) + ry * math.cos(tr)
        pts.append((rx, ry))
    minx = min(p_[0] for p_ in pts); miny = min(p_[1] for p_ in pts)
    maxx = max(p_[0] for p_ in pts); maxy = max(p_[1] for p_ in pts)
    ow, oh = int(maxx - minx) + 2, int(maxy - miny) + 2
    dst = [(x - minx, y - miny) for x, y in pts]
    src = [(0, 0), (card.width, 0), (card.width, card.height), (0, card.height)]
    co = _coeffs(src, dst)
    warped = card.transform((ow, oh), Image.PERSPECTIVE, co, Image.BICUBIC)
    paste_with_shadow(base, warped, (cx + minx, cy + miny), alpha=min(1, p * 3) * alpha, blur=22, off=(0, 20), op=0.6)

# ---- news card ----
def news_card(outlet, when, headline, accent=RED, kind="NEWS", w=900):
    fH = font("black", 46); fO = font("black", 30); fS = font("semi", 24)
    # wrap headline
    words = headline.split(); lines = []; cur = ""
    for wd in words:
        tst = (cur + " " + wd).strip()
        if text_size(tst, fH)[0] > w - 80: lines.append(cur); cur = wd
        else: cur = tst
    lines.append(cur)
    lh = 58; h = 140 + lh * len(lines) + 30
    im = rrect(w, h, 26, (250, 250, 248, 255))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, 22], 0, fill=accent)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 26, outline=(220, 220, 220), width=2)
    d.text((40, 48), outlet, font=fO, fill=INK)
    ow = text_size(outlet, fO)[0]
    d.rounded_rectangle([40 + ow + 18, 50, 40 + ow + 18 + text_size(kind, fS)[0] + 24, 86], 6, fill=accent)
    d.text((40 + ow + 30, 54), kind, font=fS, fill=WHITE)
    d.text((w - 40 - text_size(when, fS)[0], 56), when, font=fS, fill=(110, 110, 110))
    for i, ln in enumerate(lines):
        d.text((40, 112 + i * lh), ln, font=fH, fill=INK)
    return im

# ---- live ticker ----
def ticker(base, t, items, stamp, y=1022):
    band_h = 58
    band = Image.new("RGBA", (W, band_h), (5, 9, 18, 235))
    d = ImageDraw.Draw(band)
    d.line([(0, 0), (W, 0)], fill=HONEY + (255,), width=3)
    f = font("xbold", 30); fl = font("black", 24)
    # scrolling strip
    segs = []
    for it in items:
        name, val, chg = it[:3]; unit = it[3] if len(it) > 3 else "%"
        col = GREEN if chg >= 0 else RED
        arrow = "▲" if chg >= 0 else "▼"
        segs.append((name + " ", IVORY)); segs.append((val + " ", (200, 210, 225)))
        segs.append((f"{arrow}{abs(chg):.0f}bp    " if unit == "bp" else f"{arrow}{abs(chg):.2f}%    ", col))
    total = sum(text_size(s, f)[0] + 8 for s, _ in segs)
    off = (t * 110) % total
    x = 200 - off
    while x < W:
        for s, c in segs:
            ww = text_size(s, f)[0] + 8
            if x + ww > 150 and x < W: d.text((x, 12), s, font=f, fill=c)
            x += ww
    # LIVE badge
    d.rectangle([0, 3, 178, band_h], fill=(5, 9, 18, 255))
    blink = 0.5 + 0.5 * math.cos(t * 2 * math.pi * 1.2)
    d.rounded_rectangle([16, 10, 110, 48], 6, fill=RED)
    d.ellipse([26, 23, 38, 35], fill=(255, 255, 255, int(120 + 135 * blink)))
    d.text((44, 14), "LIVE", font=fl, fill=WHITE)
    alpha_paste(base, band, (0, y))
    fs = font("semi", 20)
    d2 = ImageDraw.Draw(base)
    d2.text((W - 24 - text_size(stamp, fs)[0], y - 30), stamp, font=fs, fill=MUTED)

# ---- matplotlib 3D layer ----
class MPL3D:
    def __init__(self, w=1080, h=1000, dpi=100):
        import matplotlib; matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        self.plt = plt
        self.fig = plt.figure(figsize=(w / dpi, h / dpi), dpi=dpi)
        self.fig.patch.set_alpha(0)
        self.ax = self.fig.add_axes([0, 0, 1, 1], projection="3d")
        self.w, self.h = w, h

    def clear(self):
        ax = self.ax; ax.cla(); ax.set_facecolor((0, 0, 0, 0))
        ax.xaxis.set_pane_color((0, 0, 0, 0)); ax.yaxis.set_pane_color((0, 0, 0, 0)); ax.zaxis.set_pane_color((0, 0, 0, 0))
        ax.grid(False); ax.set_axis_off()
        return ax

    def image(self):
        self.fig.canvas.draw()
        buf = np.asarray(self.fig.canvas.buffer_rgba())
        return Image.fromarray(buf.copy(), "RGBA")

def bar3d_solid(ax, x, y, dx, dy, h, color, alpha=1.0, edge=None):
    ax.bar3d(x, y, 0, dx, dy, max(h, 1e-3), color=color, alpha=alpha, shade=True,
             edgecolor=edge if edge else (0, 0, 0, 0), linewidth=0.4)

def floor_grid(ax, x0, x1, y0, y1, step=1.0, color=(0.25, 0.33, 0.5, 0.5)):
    for x in np.arange(x0, x1 + 1e-6, step): ax.plot([x, x], [y0, y1], [0, 0], color=color, lw=0.8)
    for y in np.arange(y0, y1 + 1e-6, step): ax.plot([x0, x1], [y, y], [0, 0], color=color, lw=0.8)

# ---- video writer (raw pipe) ----
class Writer:
    def __init__(self, path, fps=FPS):
        self.p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                                   "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                                   "-crf", "17", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    def add(self, im): self.p.stdin.write(im.convert("RGB").tobytes())
    def close(self): self.p.stdin.close(); self.p.wait()
