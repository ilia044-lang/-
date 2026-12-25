import sys, traceback; sys.argv = ["x"]
import render_mw as R
from PIL import Image, ImageDraw
frac = float(sys.argv[1]) if len(sys.argv) > 1 else 0.75
import os
fr = float(os.environ.get("FRAC", "0.75")); only = os.environ.get("ONLY")
idx = [int(x) for x in only.split(",")] if only else list(range(len(R.SCENES)))
ims = []
for i in idx:
    t = R.STARTS[i] + R.TL["lines"][i]["dur"] * fr
    try: im = R.frame(t).convert("RGB")
    except Exception as e:
        traceback.print_exc(); im = Image.new("RGB", (1920, 1080), (120, 0, 0)); ImageDraw.Draw(im).text((50, 50), f"ERR {i}: {e}", fill=(255, 255, 255))
    ims.append((i, im.resize((480, 270))))
cols = 4; rows = (len(ims) + cols - 1) // cols
s = Image.new("RGB", (cols * 480, rows * 290), (20, 20, 20)); d = ImageDraw.Draw(s)
for k, (i, im) in enumerate(ims):
    x, y = (k % cols) * 480, (k // cols) * 290; s.paste(im, (x, y)); d.text((x + 6, y + 272), f"scene {i}", fill=(255, 255, 0))
s.save(os.environ.get("OUT", "prev/sheet.jpg"), quality=85)
