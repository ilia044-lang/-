#!/usr/bin/env python3.13
"""Grade every source image into hf/assets/img: <slug>_g.jpg and <slug>_bg.jpg (blurred, darkened backdrop).
CROPS makes named crops (fractions of the source) so a face can carry a full frame; crops never add anything."""
import sys
from pathlib import Path
from PIL import Image, ImageOps, ImageFilter, ImageEnhance
ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "assets/images", ROOT / "hf/assets/img"
OUT.mkdir(parents=True, exist_ok=True)
CROPS = {
    "bibi_1996_lunch": ("clinton_bibi_1996", (0.56, 0.08, 1.0, 0.86)),
    "bibi_1996_cabinet": ("knesset_1996_swearing", (0.0, 0.22, 1.0, 0.80)),
    "bibi_2009_oval": ("obama_bibi_2009c", (0.52, 0.18, 1.0, 0.84)),
    "bibi_2009_door": ("obama_bibi_2009a", (0.22, 0.20, 0.78, 0.92)),
    "peres_bibi_2013": ("obama_peres_bibi_2013", (0.26, 0.0, 1.0, 1.0)),
    "peres_2009_oval": ("obama_peres_2009", (0.28, 0.30, 0.72, 0.74)),
    "barak_clinton_1999": ("barak_1999", (0.0, 0.0, 0.62, 1.0)),
    "sharon_2001_pent": ("sharon_2001", (0.0, 0.05, 0.62, 1.0)),
}
BW = ("sabena", "truman")
MODERN = ("eisenkot", "knesset_hall", "obama", "bibi_2009", "peres_", "bibi_2013")
def load(name):
    im = Image.open(SRC / f"{name}.jpg")
    return im.convert("RGB")
jobs = {p.stem: (p.stem, None) for p in SRC.glob("*.jpg")}
jobs.update(CROPS)
for slug, (base, box) in sorted(jobs.items()):
    if (OUT / f"{slug}_g.jpg").exists() and "--force" not in sys.argv: continue
    im = load(base)
    if box:
        W, H = im.size; im = im.crop((int(box[0] * W), int(box[1] * H), int(box[2] * W), int(box[3] * H)))
    if max(im.size) > 2200: im.thumbnail((2200, 2200), Image.LANCZOS)
    if slug.startswith(BW):
        gr = ImageOps.autocontrast(ImageOps.grayscale(im), cutoff=0.5)
        g = ImageOps.colorize(gr, black="#0d0b09", mid="#8a7d68", white="#f4ecdb")
    elif slug.startswith(MODERN):
        g = ImageEnhance.Color(im).enhance(0.78); g = ImageEnhance.Contrast(g).enhance(1.05)
        r, gg, b = g.split(); b = b.point(lambda v: min(255, int(v * 1.03 + 2))); r = r.point(lambda v: int(v * 0.98))
        g = Image.merge("RGB", (r, gg, b))
    else:  # the 1990s and 2000s: a touch warm
        g = ImageEnhance.Color(im).enhance(0.8); g = ImageEnhance.Contrast(g).enhance(1.05)
        r, gg, b = g.split(); r = r.point(lambda v: min(255, int(v * 1.03 + 3))); b = b.point(lambda v: int(v * 0.94))
        g = Image.merge("RGB", (r, gg, b))
    g.save(OUT / f"{slug}_g.jpg", quality=90)
    bg = g.resize((640, max(1, int(640 * g.size[1] / g.size[0])))).filter(ImageFilter.GaussianBlur(14))
    ImageEnhance.Brightness(bg).enhance(0.42).save(OUT / f"{slug}_bg.jpg", quality=82)
    print(slug, g.size)
