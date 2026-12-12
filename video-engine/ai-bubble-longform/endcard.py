"""15 s end card = our thumbnail (so YouTube's end-of-video auto-thumbnail candidate is the cover).
Bar-wipe in from the last scene; slow push-in. Writes scenes/endcard.mp4"""
import sys; sys.argv = ["x"]
import os, render_lf as R
from engine import Writer, FPS
from PIL import Image
EXTRA = 15.0
last = R.scene_img(len(R.SCENES) - 1, R.END - 1 / FPS).convert("RGB")
out = os.path.join(R.HERE, "scenes", "endcard.mp4"); w = Writer(out)
for f in range(int(EXTRA * FPS)):
    t = f / FPS
    z = 1 + 0.03 * R.eio(min(1, t / EXTRA)); cw, ch = R.W / z, R.H / z
    cov = R.COVER_IMG.resize((R.W, R.H), Image.BILINEAR, box=((R.W - cw) / 2, (R.H - ch) / 2, (R.W + cw) / 2, (R.H + ch) / 2))
    im = R.tr_bar(last, cov, t / 0.8) if t < 0.8 else cov
    w.add(im)
w.close(); print(out)
