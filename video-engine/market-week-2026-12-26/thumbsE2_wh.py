"""5 designed cover options (E1-E5) for Market Week Dec 26. Trump or Xi face, editorial typography.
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

def base(accent, spot=(0.73, 0.38), face="trump", fh=1120, bgk="capitol"):
    b = R.photo_bg(bgk, 0, 0, 1, dark=0.78, blur=10, tint=NAVY, left=False).convert("RGB")
    b = ImageEnhance.Color(b).enhance(0.35).convert("RGBA")
    # soft light behind the head, so the face separates without a coloured rim
    yy, xx = np.mgrid[0:H, 0:W]; d = np.sqrt(((xx - spot[0] * W) / 620.0) ** 2 + ((yy - spot[1] * H) / 520.0) ** 2)
    a = np.clip(1 - d, 0, 1) ** 1.6 * 0.30
    glow = Image.new("RGBA", (W, H), (120, 140, 175, 0)); glow.putalpha(Image.fromarray((a * 255).astype(np.uint8))); b.alpha_composite(glow)
    b.alpha_composite(R.hgrad(0, 1150, 0.92, 0.0, col=NAVY))
    lu = R.cutout(face, fh, fade=0)
    lu = lu.copy(); fw = int(lu.width * 0.22)
    ramp = np.ones((lu.height, lu.width), np.float32); ramp[:, :fw] = (np.linspace(0, 1, fw) ** 1.4)[None, :]
    al = np.asarray(lu.getchannel("A"), np.float32) * ramp; lu.putalpha(Image.fromarray(al.astype(np.uint8)))
    x0, y0 = min(1990, 1880 + lu.width // 6) - lu.width, H - lu.height + 60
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
    text(b, (148 + width("MARKET WEEK", BAR(40), 5) + 26, 104), "DEC 26", BAR(40), MUTE, track=5)
    return b

def save(b, name):
    b = b.convert("RGB"); b.save(os.path.join(OUT, f"cover_{name}_1080.png"))
    b.resize((1280, 720), Image.LANCZOS).save(os.path.join(OUT, f"thumbnail_{name}.png"))
    b.resize((168, 94), Image.LANCZOS).save(os.path.join(OUT, f"phone_{name}.png"))
X = 86



# E2  Xi (official White House photo, Busan, Oct 30 2025), China's move
b = base(RED, face="xi_wh", fh=1040)
text(b, (X - 6, 520), "China's", SERIF(240, 900), WHITE)
text(b, (X - 6, 790), "move?", SERIFI(250, 800), RED)
rule(b, X, 860, 120, RED, 6); text(b, (X, 950), "RARE EARTHS  \u00b7  7 OF 17 LICENSED", BAR(56), WHITE, track=4)
save(b, "E2")

im = Image.open(os.path.join(OUT, "cover_E2_1080.png")); ph = Image.open(os.path.join(OUT, "phone_E2.png"))
sh = Image.new("RGB", (980, 600), (24, 26, 32)); sh.paste(im.resize((960, 540), Image.LANCZOS), (10, 10)); sh.paste(ph, (10 + 960 - 168 - 10, 10 + 540 - 94 - 10))
sh.save(os.path.join(OUT, "E2_new_preview.jpg"), quality=90); print("ok")
