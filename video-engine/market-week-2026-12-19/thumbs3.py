"""3 cover options for Market Week Dec 19. Writes cover_A/B/C_1080.png + 1280x720 + 168x94 phone tests."""
import sys; sys.argv = ["x"]
import render_mw as R
from render_mw import *
OUT = os.path.join(R.HERE, "covers"); os.makedirs(OUT, exist_ok=True)

def outline_text(base, s, x, y, size, fill, stroke=(0, 0, 0), sw=10, fname="black", anchor="la"):
    d = ImageDraw.Draw(base); f = font(fname, size)
    d.text((x + 6, y + 10), s, font=f, fill=(0, 0, 0), anchor=anchor, stroke_width=sw, stroke_fill=(0, 0, 0))
    d.text((x, y), s, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=stroke)
def arrow(base, x, y, w, h, col, up=True):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    sh = w * 0.34; hd = h * 0.45
    if up: P = [(x + w / 2, y), (x + w, y + hd), (x + w / 2 + sh / 2, y + hd), (x + w / 2 + sh / 2, y + h), (x + w / 2 - sh / 2, y + h), (x + w / 2 - sh / 2, y + hd), (x, y + hd)]
    else: P = [(x + w / 2, y + h), (x + w, y + h - hd), (x + w / 2 + sh / 2, y + h - hd), (x + w / 2 + sh / 2, y), (x + w / 2 - sh / 2, y), (x + w / 2 - sh / 2, y + h - hd), (x, y + h - hd)]
    d.polygon([(px + 8, py + 12) for px, py in P], fill=(0, 0, 0, 150)); d.polygon(P, fill=col + (255,), outline=(0, 0, 0, 255), width=8)
    base.alpha_composite(lay)
def save(base, name):
    base = base.convert("RGB"); base.save(os.path.join(OUT, f"cover_{name}_1080.png"))
    base.resize((1280, 720), Image.LANCZOS).save(os.path.join(OUT, f"thumbnail_{name}.png"))
    base.resize((168, 94), Image.LANCZOS).save(os.path.join(OUT, f"phone_{name}.png"))

# ---- A: face + logo + number (the outlier pattern: emotional face, one number, one question)
b = R.photo_bg("nvda", 0, 0, 1, dark=0.55, blur=6, tint=(6, 20, 10), left=False).convert("RGBA")
b.alpha_composite(R.hgrad(0, 1100, 0.85, 0.0))
hu = R.cutout("huang", 1010, fade=0); R.rim_paste(b, hu, (1960 - hu.width, H - hu.height + 20), col=(120, 255, 140), a=0.9)
arrow(b, 60, 90, 210, 350, GREEN)
outline_text(b, "+18%", 290, 40, 320, (120, 255, 150))
lg = R.logo("NVDA", 170); paste_with_shadow(b, lg, (80, 560))
outline_text(b, "TRAP?", 290, 520, 250, (255, 214, 70))
save(b, "A")

# ---- B: conflict split, rates up (red) vs stocks up (green), one big question word
b = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(b)
L = R.photo_bg("eccles", 0, 0, 1, dark=0.55, blur=4, tint=(40, 4, 4), left=False).convert("RGBA").crop((0, 0, W // 2, H))
Rr = R.photo_bg("nyse", 0, 0, 1, dark=0.55, blur=4, tint=(4, 36, 12), left=False).convert("RGBA").crop((W // 2, 0, W, H))
red = Image.new("RGBA", (W // 2, H), (200, 30, 30, 110)); grn = Image.new("RGBA", (W // 2, H), (20, 170, 70, 110))
L.alpha_composite(red); Rr.alpha_composite(grn); b.paste(L, (0, 0)); b.paste(Rr, (W // 2, 0))
d = ImageDraw.Draw(b); d.polygon([(W / 2 - 40, 0), (W / 2 + 40, 0), (W / 2 + 10, H), (W / 2 - 70, H)], fill=(10, 10, 14, 255))
outline_text(b, "RATES", 480, 110, 210, (255, 255, 255), anchor="ma"); arrow(b, 370, 370, 220, 330, RED)
outline_text(b, "STOCKS", 1440, 110, 210, (255, 255, 255), anchor="ma"); arrow(b, 1330, 370, 220, 330, GREEN)
qb = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dq = ImageDraw.Draw(qb)
dq.rounded_rectangle([W / 2 - 330, 760, W / 2 + 330, 1010], 30, fill=(255, 214, 70, 255), outline=(0, 0, 0, 255), width=10)
b.alpha_composite(qb); ImageDraw.Draw(b).text((W / 2, 885), "TRAP?", font=font("black", 190), fill=INK, anchor="mm")
save(b, "B")

# ---- C: "market alert" pattern: face + real place + lower-third banner with one question
b = R.photo_bg("nyse", 0, 0, 1, dark=0.45, blur=3, tint=(10, 12, 24), left=False).convert("RGBA")
b.alpha_composite(R.hgrad(0, 1000, 0.6, 0.0))
# red-to-green V from real S&P closes, Dec 1 -> Dec 18, behind the face
S = [(dd, v) for dd, v in R.ser("SPX", "2026-12-01")]; vs = [v for _, v in S]; lo, hi = min(vs), max(vs); n = len(vs)
P = [(60 + 980 * j / (n - 1), 640 - 460 * (v - lo) / (hi - lo)) for j, v in enumerate(vs)]; k = vs.index(lo)
lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); R.draw_line(lay, P[:k + 1], RED, w=22); R.draw_line(lay, P[k:], GREEN, w=22); b = R.compose(b, lay).convert("RGBA")
hu = R.cutout("huang", 1080, fade=0); R.rim_paste(b, hu, (1930 - hu.width, H - hu.height - 150), col=(255, 214, 70), a=0.7)
ban = Image.new("RGBA", (W, H), (0, 0, 0, 0)); db = ImageDraw.Draw(ban)
db.rectangle([0, 790, W, 1010], fill=(200, 24, 30, 255)); db.rectangle([0, 790, 400, 1010], fill=(255, 214, 70, 255))
db.rectangle([0, 1010, W, 1080], fill=(12, 14, 22, 255))
b.alpha_composite(ban); d = ImageDraw.Draw(b)
d.text((200, 900), "+5.9%", font=font("black", 120), fill=INK, anchor="mm")
d.text((450, 900), "THE BOTTOM?", font=font("black", 170), fill=WHITE, anchor="lm")
d.text((40, 1045), "MARKET WEEK · DEC 19", font=font("black", 40), fill=(255, 214, 70), anchor="lm")
save(b, "C")
print("ok")
