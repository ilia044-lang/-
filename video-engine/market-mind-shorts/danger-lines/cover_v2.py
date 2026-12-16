"""Cover v2 for the '6 lines to watch' Short (mode B, Dec 15 close). Usage: python3 cover_v2.py OUT.jpg PREVIEW.png"""
import sys, os, math
sys.argv = [sys.argv[0]] + sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dl
from dl import *                       # helpers, colours, data
from PIL import Image, ImageDraw, ImageFilter
assert dl.COVER_MODE == "B", "cover v2 is only true when QQQ closed under its floor and SPY did not"

AMBER = (255, 176, 32); BTC_OR = (247, 147, 26); GOLDC = (226, 182, 60); OILC = (64, 190, 170); TNXC = (90, 150, 255)
W_, H_ = 1080, 1920

def fit(im, maxw):
    return scaled(im, maxw / im.width) if im.width > maxw else im

def qqq_chart(w=1040, h=600):
    b = bars("QQQ", "2026-11-12"); lvl = QQQ_FLOOR
    lo = min(min(x["l"] for x in b), lvl); hi = max(x["h"] for x in b); rg = hi - lo; lo -= rg * 0.16; hi += rg * 0.05
    im = rrect(w, h, 34, PANEL + (245,)); ImageDraw.Draw(im).rounded_rectangle([0, 0, w - 1, h - 1], 34, outline=(90, 40, 48, 255), width=4)
    bx = (34, 96, w - 390, h - 150); n = len(b); step = bx[2] / n
    X = lambda i: bx[0] + step * (i + 0.5); Y = lambda v: bx[1] + bx[3] * (1 - (v - lo) / (hi - lo)); yd = Y(lvl)
    xc = X(n - 1); xe = w - 20
    pts = []; x = bx[0]
    while x < xe:                                            # crack in the floor right where the last candle went through
        pts.append((x, yd + (0))); x += 5
    seg = lambda p, q: abs(p[0] - xc) > 14 and abs(q[0] - xc) > 14
    glow = Image.new("RGBA", im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    for k in range(len(pts) - 1):
        if seg(pts[k], pts[k + 1]): gd.line([pts[k], pts[k + 1]], fill=RED + (255,), width=56)
    gb = glow.filter(ImageFilter.GaussianBlur(22)); im.alpha_composite(gb); im.alpha_composite(gb)
    d = ImageDraw.Draw(im)
    for i, x in enumerate(b):
        col = GREEN if x["c"] >= x["o"] else RED; xx = X(i); bw = step * 0.66
        d.line([(xx, Y(x["h"])), (xx, Y(x["l"]))], fill=col, width=4)
        y0, y1 = sorted((Y(x["o"]), Y(x["c"]))); d.rectangle([xx - bw / 2, y0, xx + bw / 2, max(y1, y0 + 4)], fill=col)
    for k in range(len(pts) - 1):
        if seg(pts[k], pts[k + 1]): d.line([pts[k], pts[k + 1]], fill=(255, 90, 90), width=12)
    # red arrow down through the break
    ax = xc - 26; ay = Y(last("QQQ")) + 40
    d.rectangle([ax - 13, ay, ax + 13, ay + 46], fill=RED); d.polygon([(ax - 32, ay + 44), (ax + 32, ay + 44), (ax, ay + 104)], fill=RED)
    d.text((34, 24), "QQQ · DAILY", font=font("black", 40), fill=WHITE)
    lp = pill_img("FLOOR $631.70", (40, 46, 66), WHITE, size=34); im.alpha_composite(lp, (int(w - lp.width - 16), int(yd - lp.height - 18)))
    cp = pill_img(f"CLOSE {fmt_p(last('QQQ'))}", RED, WHITE, size=40); im.alpha_composite(cp, (int(w - cp.width - 16), int(yd + 26)))
    return im

def btc_icon(s):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 0, s - 1, s - 1], fill=BTC_OR + (255,))
    f = font("black", int(s * 0.72)); tw, th, bb = text_size("B", f)
    cx, cy = s / 2, s / 2; d.text((cx - tw / 2 - bb[0], cy - th / 2 - bb[1]), "B", font=f, fill=WHITE)
    for dx in (-s * 0.07, s * 0.09):                       # the two bars that make B into the bitcoin sign
        d.rectangle([cx + dx - s * 0.035, cy - th / 2 - s * 0.11, cx + dx + s * 0.035, cy + th / 2 + s * 0.11], fill=WHITE)
    d.text((cx - tw / 2 - bb[0], cy - th / 2 - bb[1]), "B", font=f, fill=WHITE)
    return im.rotate(-12, resample=Image.BICUBIC)

def chip(name, status, bg, fg, sub_fg, accent=None, icon=None, w=330, h=128):
    im = rrect(w, h, 26, bg + (250,)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 26, outline=(accent or bg) + (255,), width=5)
    x = 22
    if icon is not None: im.alpha_composite(icon, (x, int((h - icon.height) / 2) - 14)); x += icon.width + 12
    elif accent: d.rounded_rectangle([18, 20, 30, h - 20], 6, fill=accent); x = 46
    f = font("black", 68); tw, th, bb = text_size(name, f)
    d.text((x - bb[0], 12 - bb[1]), name, font=f, fill=fg)
    f2 = font("black", 27); d.text((x + 2, h - 40), status, font=f2, fill=sub_fg)
    return im

def make():
    im = photo_bg(0, 0.0)
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.rectangle([0, 0, W_, H_], fill=(6, 8, 16, 120))
    red = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(red).ellipse([-200, 520, W_ + 200, 1380], fill=(200, 20, 30, 120))
    ov.alpha_composite(red.filter(ImageFilter.GaussianBlur(120))); im.alpha_composite(ov)
    tag = pill_img("MARKET MIND", HONEY, INK, size=34); alpha_paste(im, tag, (40, 150))
    alpha_paste(im, small("DATA AS OF DEC 15, 2026 CLOSE", 28, WHITE), (40 + tag.width + 16, 160))
    alpha_paste(im, small("EDUCATIONAL, NOT FINANCIAL ADVICE", 22, (210, 214, 226)), (42, 210), 0.9)
    # 1. QQQ CRACKED
    q = big_num("QQQ", 190, WHITE); c = big_num("CRACKED", 190, RED)
    row = Image.new("RGBA", (q.width + c.width + 10, max(q.height, c.height)), (0, 0, 0, 0)); row.alpha_composite(q, (0, 0)); row.alpha_composite(c, (q.width + 10, 0))
    row = fit(row, 1040); paste_with_shadow(im, row, ((W_ - row.width) / 2, 262), blur=18, off=(0, 10), op=0.8)
    # 2. SPY NEXT?
    s = fit(big_num("SPY NEXT?", 170, AMBER), 1000); paste_with_shadow(im, s, ((W_ - s.width) / 2, 262 + row.height - 6), blur=18, off=(0, 10), op=0.8)
    # 3. the chart
    ch = qqq_chart(); y_ch = 262 + row.height + s.height + 10
    paste_with_shadow(im, ch, ((W_ - ch.width) / 2, y_ch), blur=30, off=(0, 16), op=0.8)
    # 4. the six lines as ticker chips
    spy_gap = (last("SPY") / SPY_LO1 - 1) * 100
    chips = [chip("QQQ", "BROKE $631.70", RED, WHITE, WHITE),
             chip("SPY", f"{spy_gap:.2f}% ABOVE $686", AMBER, INK, INK),
             chip("BTC", "LINE $40,864", (22, 28, 46), WHITE, (255, 200, 140), BTC_OR, icon=btc_icon(64)),
             chip("OIL", "LINE $74.24", (22, 28, 46), WHITE, (180, 240, 228), OILC),
             chip("GOLD", "LINE $3,425", (22, 28, 46), WHITE, (250, 226, 160), GOLDC),
             chip("10Y", "LINE 5.10%", (22, 28, 46), WHITE, (190, 210, 255), TNXC)]
    y0 = y_ch + ch.height + 34
    for k, cp in enumerate(chips):
        x = 30 + (k % 3) * (cp.width + 15); y = y0 + (k // 3) * (cp.height + 16)
        paste_with_shadow(im, cp, (x, y), blur=12, off=(0, 6), op=0.7)
    cr = small("PHOTO: AJAY SURESH · CC BY 4.0", 20, (200, 206, 220)); alpha_paste(im, cr, (W_ - cr.width - 36, 214), 0.85)
    print("chips end y =", y0 + 2 * 128 + 16, "chart y =", y_ch)
    return im.convert("RGB")

if __name__ == "__main__":
    out, prev = sys.argv[1], sys.argv[2]
    im = make(); im.save(out, quality=93)
    im.resize((200, int(200 * im.height / im.width)), Image.LANCZOS).save(prev)
    print("ok", out, prev)
