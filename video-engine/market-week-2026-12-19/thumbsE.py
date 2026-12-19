"""5 designed cover options (E1-E5) for Market Week Dec 19. Lutnick face in all, editorial typography.
Fonts (OFL, Google Fonts): Anton, Barlow Condensed, Playfair Display. Writes covers/cover_E*_1080.png,
thumbnail_E*.png (1280x720), phone_E*.png (168x94) and prev/coversE_sheet.jpg."""
import sys; sys.argv = ["x"]
import render_mw as R
from render_mw import *
OUT = os.path.join(R.HERE, "covers"); FD = os.path.join(R.HERE, "fonts_e")
def F(name, size, wght=None):
    f = ImageFont.truetype(os.path.join(FD, name), size)
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f
ANTON = lambda s: F("Anton-Regular.ttf", s)
BAR = lambda s: F("BarlowCondensed-SemiBold.ttf", s)
BARX = lambda s: F("BarlowCondensed-ExtraBold.ttf", s)
SERIF = lambda s, w=800: F("PlayfairDisplay%5Bwght%5D.ttf", s, w)
SERIFI = lambda s, w=700: F("PlayfairDisplay-Italic%5Bwght%5D.ttf", s, w)
WHITE = (244, 241, 234); MUTE = (150, 160, 178); G = (46, 230, 124); RED = (255, 72, 72); NAVY = (7, 11, 22)

def text(b, xy, s, f, fill, track=0, anchor="ls"):
    d = ImageDraw.Draw(b)
    if not track: d.text(xy, s, font=f, fill=fill, anchor=anchor); return d.textlength(s, font=f)
    x, y = xy
    for ch in s: d.text((x, y), ch, font=f, fill=fill, anchor=anchor); x += d.textlength(ch, font=f) + track
    return x - xy[0] - track
def width(s, f, track=0): return ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(s, font=f) + track * (len(s) - 1)
def rule(b, x, y, w, col, t=4): ImageDraw.Draw(b).rectangle((x, y, x + w, y + t), fill=col)

def base(accent, spot=(0.73, 0.38)):
    b = R.photo_bg("capitol", 0, 0, 1, dark=0.78, blur=10, tint=NAVY, left=False).convert("RGB")
    b = ImageEnhance.Color(b).enhance(0.35).convert("RGBA")
    # soft light behind the head, so the face separates without a coloured rim
    yy, xx = np.mgrid[0:H, 0:W]; d = np.sqrt(((xx - spot[0] * W) / 620.0) ** 2 + ((yy - spot[1] * H) / 520.0) ** 2)
    a = np.clip(1 - d, 0, 1) ** 1.6 * 0.30
    glow = Image.new("RGBA", (W, H), (120, 140, 175, 0)); glow.putalpha(Image.fromarray((a * 255).astype(np.uint8))); b.alpha_composite(glow)
    b.alpha_composite(R.hgrad(0, 1150, 0.92, 0.0, col=NAVY))
    lu = R.cutout("lutnick", 1120, fade=0)
    x0, y0 = 1990 - lu.width, H - lu.height + 60
    sh = Image.new("RGBA", lu.size, (0, 0, 0, 0)); sh.putalpha(lu.getchannel("A").filter(ImageFilter.GaussianBlur(28)).point(lambda v: int(v * 0.55)))
    alpha_paste(b, sh, (x0 - 30, y0 + 10)); alpha_paste(b, lu, (x0, y0))
    # bottom fade, vignette, grain
    b.alpha_composite(R.grad_mask(880, 1080, 0.0, 0.55))
    vg = np.clip((np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2) - 0.75) * 1.2, 0, 0.5)
    v = Image.new("RGBA", (W, H), (0, 0, 0, 0)); v.putalpha(Image.fromarray((vg * 255).astype(np.uint8))); b.alpha_composite(v)
    n = (np.random.default_rng(7).normal(0, 7, (H, W))).clip(-20, 20)
    arr = np.asarray(b.convert("RGB"), np.float32) + n[..., None]; b = Image.fromarray(arr.clip(0, 255).astype(np.uint8)).convert("RGBA")
    # masthead
    rule(b, 86, 92, 46, accent, 6); text(b, (148, 104), "MARKET WEEK", BAR(40), WHITE, track=5)
    text(b, (148 + width("MARKET WEEK", BAR(40), 5) + 26, 104), "DEC 19", BAR(40), MUTE, track=5)
    return b

def save(b, name):
    b = b.convert("RGB"); b.save(os.path.join(OUT, f"cover_{name}_1080.png"))
    b.resize((1280, 720), Image.LANCZOS).save(os.path.join(OUT, f"thumbnail_{name}.png"))
    b.resize((168, 94), Image.LANCZOS).save(os.path.join(OUT, f"phone_{name}.png"))
X = 86

# E1  the video's own question
b = base(RED)
text(b, (X, 470), "BOTTOM", ANTON(330), WHITE)
text(b, (X + 6, 560), "OR", BARX(96), MUTE, track=8)
text(b, (X, 930), "TRAP?", ANTON(380), RED)
save(b, "E1")

# E2  newspaper quote
b = base(G)
text(b, (X, 330), "HOWARD LUTNICK TO THE SENATE", BAR(44), MUTE, track=4)
rule(b, X, 362, 640, (90, 100, 120), 2)
text(b, (X - 8, 600), "\u201cWhack-", SERIF(250, 900), WHITE)
text(b, (X + 40, 850), "a-mole.\u201d", SERIF(250, 900), WHITE)
lg = R.logo("NVDA", 92); paste_with_shadow(b, lg, (X, 925))
text(b, (X + 116, 995), "NVDA", BARX(70), WHITE, track=2); text(b, (X + 116 + width("NVDA", BARX(70), 2) + 18, 995), "+11.8%", BARX(70), G, track=2)
save(b, "E2")

# E3  one number
b = base(G)
lg = R.logo("NVDA", 96); paste_with_shadow(b, lg, (X, 300))
text(b, (X + 122, 372), "NVIDIA \u00b7 THURSDAY", BAR(62), WHITE, track=5)
text(b, (X - 6, 790), "+11.8%", ANTON(400), G)
rule(b, X, 850, 300, G, 6); text(b, (X, 940), "IN ONE DAY", BAR(62), MUTE, track=8)
save(b, "E3")

# E4  the round trip
b = base(G)
lg = R.logo("NVDA", 88); paste_with_shadow(b, lg, (X, 250))
text(b, (X + 110, 318), "NVIDIA", BAR(62), WHITE, track=6)
text(b, (X - 4, 600), "\u221250%", ANTON(260), RED); text(b, (X + width("\u221250%", ANTON(260)) + 26, 600), "70 DAYS", BAR(56), MUTE, track=5)
text(b, (X - 4, 930), "+18%", ANTON(330), G); text(b, (X + width("+18%", ANTON(330)) + 26, 930), "3 DAYS", BAR(56), MUTE, track=5)
save(b, "E4")

# E5  serif question
b = base(G)
text(b, (X - 6, 530), "What", SERIF(250, 900), WHITE)
text(b, (X - 6, 790), "changed?", SERIFI(240, 800), G)
rule(b, X, 860, 120, G, 6); text(b, (X, 950), "S&P 500  +5.9%  IN 3 DAYS", BAR(60), WHITE, track=4)
save(b, "E5")

# contact sheet: each cover large + its phone-size test
sheet = Image.new("RGB", (2 * 980 + 60, 3 * 620 + 40), (24, 26, 32)); d = ImageDraw.Draw(sheet)
for k, n in enumerate(["E1", "E2", "E3", "E4", "E5"]):
    cx, cy = 20 + (k % 2) * 1000, 20 + (k // 2) * 620
    sheet.paste(Image.open(os.path.join(OUT, f"cover_{n}_1080.png")).resize((960, 540), Image.LANCZOS), (cx, cy))
    sheet.paste(Image.open(os.path.join(OUT, f"phone_{n}.png")), (cx + 960 - 168 - 10, cy + 540 - 94 - 10))
    d.text((cx, cy + 548), n, font=BARX(48), fill=(255, 255, 255))
sheet.save(os.path.join(OUT, "contact_sheet_E.jpg"), quality=90); print("ok")
