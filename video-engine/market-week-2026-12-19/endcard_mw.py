"""20 s clean end screen: bar-wipe from the last scene into a calm background with only the wordmark on top.
The middle and lower area stay empty for YouTube end-screen elements. Writes scenes/zz_endcard.mp4"""
import sys; sys.argv = ["x"]
import os, render_mw as R
from render_mw import *
EXTRA = 20.0
last = R.scene_img(len(R.SCENES) - 1, R.END - 1 / FPS).convert("RGB")
bg = R.photo_bg("nyse", 0, 0, 1, dark=0.78, blur=10, tint=(8, 10, 20), left=False).convert("RGB")
wm = head3d_img("MARKET MIND", size=110, top=(255, 214, 90), bot=(255, 150, 20), side=(120, 60, 0), depth=10)
paste_with_shadow(bg, wm, ((W - wm.width) / 2, 70))
sub = pill_img("THANKS FOR WATCHING", HONEY, INK, size=34); paste_with_shadow(bg, sub, ((W - sub.width) / 2, 70 + wm.height + 18))
out = os.path.join(R.HERE, "scenes", "zz_endcard.mp4"); w = Writer(out)
for f in range(int(EXTRA * FPS)):
    t = f / FPS; z = 1 + 0.03 * R.eio(min(1, t / EXTRA)); cw, ch = R.W / z, R.H / z
    im = bg.resize((R.W, R.H), Image.BILINEAR, box=((R.W - cw) / 2, (R.H - ch) / 2, (R.W + cw) / 2, (R.H + ch) / 2))
    w.add(R.tr_bar(last, im, t / 0.8) if t < 0.8 else im)
w.close(); bg.save(os.path.join(R.HERE, "prev", "endcard.png")); print(out)
