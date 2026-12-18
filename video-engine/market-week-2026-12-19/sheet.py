import sys; frac = float(sys.argv[1]) if len(sys.argv) > 1 else 0.7; out = sys.argv[2] if len(sys.argv) > 2 else "prev/sheet"
sys.argv = ["x"]
import render_mw as R
from PIL import Image, ImageDraw
from multiprocessing import Pool
def one(k):
    g = R.CUTS[k] + (R.CUTS[k + 1] - R.CUTS[k]) * frac
    try: im = R.frame(g)
    except Exception as e:
        import traceback; traceback.print_exc(); im = Image.new("RGB", (R.W, R.H), (120, 0, 0))
    im = im.resize((480, 270)); ImageDraw.Draw(im).text((8, 8), f"{k} @{g:.1f}", fill=(255, 255, 0)); return im
if __name__ == "__main__":
    with Pool(4) as p: ims = p.map(one, range(len(R.SCENES)))
    for s in range(0, len(ims), 20):
        sh = Image.new("RGB", (480 * 4, 270 * 5))
        for j, im in enumerate(ims[s:s + 20]): sh.paste(im, ((j % 4) * 480, (j // 4) * 270))
        sh.save(f"{out}{s // 20}.jpg", quality=85)
    print("ok")
