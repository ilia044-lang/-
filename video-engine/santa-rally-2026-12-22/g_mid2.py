BTC_OR = (247, 147, 26)

def candles(im, b, box, t_draw=1.0, lo=None, hi=None, hl=None, wick=3):
    """Candles in box (x,y,w,h). Returns (X(i), Y(v)). hl = {index: outline colour}."""
    x0, y0, bw, bh = box; n = len(b)
    lo = min(x["l"] for x in b) if lo is None else lo; hi = max(x["h"] for x in b) if hi is None else hi
    step = bw / n; X = lambda i: x0 + step * (i + 0.5); Y = lambda v: y0 + bh * (1 - (v - lo) / (hi - lo))
    d = ImageDraw.Draw(im); m = int(math.ceil(n * clamp(t_draw)))
    for i, x in enumerate(b[:m]):
        col = GREEN if x["c"] >= x["o"] else RED; xc = X(i); w_ = step * 0.64
        d.line([(xc, Y(x["h"])), (xc, Y(x["l"]))], fill=col, width=wick)
        ya, yb = sorted((Y(x["o"]), Y(x["c"]))); d.rectangle([xc - w_ / 2, ya, xc + w_ / 2, max(yb, ya + 3)], fill=col)
        if hl and i in hl: d.rectangle([xc - w_ / 2 - 9, Y(x["h"]) - 9, xc + w_ / 2 + 9, Y(x["l"]) + 9], outline=hl[i], width=5)
    return X, Y

def axis(im, Y, vals, x, fmt="${:.0f}"):
    d = ImageDraw.Draw(im); f = font("semi", 24)
    for v in vals: d.text((x, Y(v) - 13), fmt.format(v), font=f, fill=MUTED)

def month_labels(im, ds, X, y, marks):
    d = ImageDraw.Draw(im); f = font("semi", 24)
    for lbl, dd in marks:
        if dd in ds: d.text((X(ds.index(dd)), y), lbl, font=f, fill=MUTED, anchor="ma")

def pop_pill(im, text, bgc, fg, xy, t, t0, size=32, anchor="l"):
    if t < t0 - 0.02: return None
    p = prog(t, t0, 0.3); pl = pill_img(text, bgc, fg, size=size); s = scaled(pl, lerp(0.6, 1, back(p)))
    x = xy[0] - (s.width if anchor == "r" else s.width / 2 if anchor == "c" else 0)
    paste_with_shadow(im, s, (x, xy[1] - (s.height - pl.height) / 2), alpha=min(1, p * 3), blur=8, off=(0, 4))
    return pl

