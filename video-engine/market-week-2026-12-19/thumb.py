import sys; sys.argv = ["x"]
import render_mw as R
from render_mw import *
base = R.photo_bg("nyse", 0, 0, 1, dark=0.70, blur=7, tint=(8, 10, 20), left=False)
base = base.convert("RGBA"); base.alpha_composite(R.hgrad(0, 1250, 0.9, 0.25)); base = base.convert("RGB")
t1 = head3d_img("+5.9%", size=330, top=(140, 255, 170), bot=(40, 200, 90), side=(5, 70, 30), depth=18)
t2 = head3d_img("BOTTOM?", size=210, top=(255, 255, 255), bot=(210, 218, 235), side=(40, 50, 80), depth=14)
paste_with_shadow(base, t1, (40, 40)); paste_with_shadow(base, t2, (60, 430))
# mini S&P V from real closes, Dec 1 -> Dec 18
S = [(d, v) for d, v in R.ser("SPX", "2026-12-01")]
vs = [v for _, v in S]; lo, hi = min(vs), max(vs); n = len(vs)
x0, x1, y0, y1 = 1160, 1840, 300, 900
P = [(x0 + (x1 - x0) * j / (n - 1), y1 - (y1 - y0) * (v - lo) / (hi - lo)) for j, v in enumerate(vs)]
k = vs.index(lo)
lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
R.draw_line(lay, P[:k + 1], RED, w=18); R.draw_line(lay, P[k:], GREEN, w=18)
d = ImageDraw.Draw(lay); x, y = P[-1]; d.ellipse([x - 22, y - 22, x + 22, y + 22], fill=GREEN + (255,))
x, y = P[k]; d.ellipse([x - 22, y - 22, x + 22, y + 22], fill=RED + (255,))
base = R.compose(base, lay)
im = pill_img("3 DAYS", GREEN, INK, size=64); paste_with_shadow(base, im, (P[-1][0] - im.width + 30, P[-1][1] - im.height - 40))
print(S[0], S[k], S[-1])
base.save("cover_1080.png"); base.resize((1280, 720), Image.LANCZOS).save("thumbnail_market_week_dec19.png")
base.resize((320, 180), Image.LANCZOS).save("prev/thumb_small.png")
