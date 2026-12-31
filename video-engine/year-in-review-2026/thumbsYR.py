"""5 E-set covers for 2026 year in review. Trump or Xi face, editorial typography.
Fonts (OFL, Google Fonts): Anton, Barlow Condensed, Playfair Display. Writes covers/cover_E*_1080.png,
thumbnail_E*.png (1280x720), phone_E*.png (168x94) and prev/coversE_sheet.jpg."""
import sys; sys.argv = ["x"]
import render_yr as R
from render_yr import *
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

def base(accent, spot=(0.73, 0.38), face="trump", fh=1120, bgk="nyse"):
    b = R.photo_bg(bgk, 0, 0, 1, dark=0.78, blur=10, tint=NAVY, left=False).convert("RGB")
    b = ImageEnhance.Color(b).enhance(0.35).convert("RGBA")
    # soft light behind the head, so the face separates without a coloured rim
    yy, xx = np.mgrid[0:H, 0:W]; d = np.sqrt(((xx - spot[0] * W) / 620.0) ** 2 + ((yy - spot[1] * H) / 520.0) ** 2)
    a = np.clip(1 - d, 0, 1) ** 1.6 * 0.30
    glow = Image.new("RGBA", (W, H), (120, 140, 175, 0)); glow.putalpha(Image.fromarray((a * 255).astype(np.uint8))); b.alpha_composite(glow)
    b.alpha_composite(R.hgrad(0, 1150, 0.92, 0.0, col=NAVY))
    if face is None:
        lu = None
    else:
        lu = R.cutout(face, fh, fade=0)
    if lu is not None:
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
    rule(b, 86, 92, 46, accent, 6); text(b, (148, 104), "MARKET MIND", BAR(40), WHITE, track=5)
    text(b, (148 + width("MARKET MIND", BAR(40), 5) + 26, 104), "2026 IN REVIEW", BAR(40), MUTE, track=5)
    return b

def save(b, name):
    b = b.convert("RGB"); b.save(os.path.join(OUT, f"cover_{name}_1080.png"))
    b.resize((1280, 720), Image.LANCZOS).save(os.path.join(OUT, f"thumbnail_{name}.png"))
    b.resize((168, 94), Image.LANCZOS).save(os.path.join(OUT, f"phone_{name}.png"))
X = 86



import yr_data as YD
M = YD.MISS_HIGH
def bars18(b, x0, y0, w, h, hl_green=True):
    d = ImageDraw.Draw(b); lo, hi = 6600, 8200; n = len(YD.TARGETS); bw = w / n
    def yy(v): return y0 + h - (v - lo) / (hi - lo) * h
    for k, (nm, v) in enumerate(YD.TARGETS):
        col = (RED if v > YD.SPX else G)
        d.rounded_rectangle((x0 + k * bw + 5, yy(v), x0 + (k + 1) * bw - 5, y0 + h), 6, fill=col)
    ya = yy(YD.SPX); d.rectangle((x0 - 20, ya - 3, x0 + w + 20, ya + 3), fill=WHITE)
    text(b, (x0 + w + 20, ya - 16), f"S&P {YD.SPX:,.0f}", BARX(48), WHITE, anchor="rs")

# Y1 the hook number
b = base(RED, face=None)
text(b, (X - 6, 560), f"{M} OF 18", ANTON(300), WHITE)
text(b, (X - 6, 900), "MISSED", ANTON(300), RED)
bars18(b, 1180, 300, 640, 560)
text(b, (1180, 940), "2026 S&P 500 TARGETS", BAR(48), MUTE, track=4)
save(b, "Y1")
# Y2 editorial
b = base(RED, face=None)
text(b, (X - 6, 520), "Wrong", SERIF(260, 900), WHITE)
text(b, (X - 6, 800), "again?", SERIFI(260, 800), RED)
rule(b, X, 870, 120, RED, 6); text(b, (X, 960), f"{M} OF 18 BANK TARGETS  \u00b7  2026", BAR(56), WHITE, track=4)
bars18(b, 1180, 300, 640, 560)
save(b, "Y2")
# Y3 Warsh
b = base(RED, face="warsh", fh=1060)
text(b, (X, 330), "THEY PROMISED A CUT", BAR(56), MUTE, track=5)
text(b, (X - 6, 720), "2 HIKES", ANTON(330), RED)
rule(b, X, 800, 300, RED, 6); text(b, (X, 900), "2026, SCORED", BAR(72), WHITE, track=6)
save(b, "Y3")
# Y4 Huang
b = base(RED, face="huang", fh=1080)
lg = R.logo("NVDA", 92); paste_with_shadow(b, lg, (X, 270))
text(b, (X + 116, 340), "NVIDIA \u00b7 FROM PEAK", BAR(60), WHITE, track=5)
text(b, (X - 6, 740), f"{YD.NVDA_DD:.0f}%".replace("-", "\u2212"), ANTON(380), RED)
text(b, (X, 930), "2026 RECAP", ANTON(150), WHITE)
save(b, "Y4")
# Y5 2027
b = base(G, face=None)
text(b, (X, 330), "WALL STREET'S NEXT TARGETS", BAR(56), MUTE, track=5)
text(b, (X - 6, 780), "2027?", ANTON(440), WHITE)
rule(b, X, 850, 300, G, 6); text(b, (X, 950), "0 SAY DOWN. AGAIN.", BAR(72), G, track=6)
save(b, "Y5")
# Y6 recap + preview: 2026 scored, 2027 next
YEL = (255, 200, 40)
b = base(RED, face=None)
text(b, (X - 6, 430), "2026", ANTON(300), WHITE)
pw = width(f"{M} OF 18 BANKS MISSED", BARX(76), 3)
ImageDraw.Draw(b).rounded_rectangle((X, 470, X + pw + 48, 566), 14, fill=RED)
text(b, (X + 24, 546), f"{M} OF 18 BANKS MISSED", BARX(76), WHITE, track=3)
text(b, (X, 680), "WHAT'S NEXT:", BARX(64), MUTE, track=5)
text(b, (X - 6, 990), "2027?", ANTON(300), YEL)
bars18(b, 1180, 300, 640, 560)
text(b, (1180, 940), "2026 S&P 500 TARGETS", BAR(48), MUTE, track=4)
save(b, "Y6")
# Y7 Y1 + big recap/preview band
b = base(RED, face=None)
ImageDraw.Draw(b).rectangle((0, 150, W, 262), fill=YEL)
text(b, (X, 236), "2026 RECAP  \u00b7  2027 PREVIEW", BARX(92), NAVY, track=4)
text(b, (X - 6, 600), f"{M} OF 18", ANTON(280), WHITE)
text(b, (X - 6, 920), "MISSED", ANTON(280), RED)
bars18(b, 1180, 360, 640, 520)
text(b, (1180, 960), "2026 S&P 500 TARGETS", BAR(48), MUTE, track=4)
save(b, "Y7")
sheet = Image.new("RGB", (2 * 980 + 60, 3 * 620 + 40), (24, 26, 32)); d = ImageDraw.Draw(sheet)
for k, n in enumerate(["Y1", "Y6", "Y7", "Y2", "Y3", "Y5"]):
    cx, cy = 20 + (k % 2) * 1000, 20 + (k // 2) * 620
    sheet.paste(Image.open(os.path.join(OUT, f"cover_{n}_1080.png")).resize((960, 540), Image.LANCZOS), (cx, cy))
    sheet.paste(Image.open(os.path.join(OUT, f"phone_{n}.png")), (cx + 960 - 168 - 10, cy + 540 - 94 - 10))
    d.text((cx, cy + 548), n, font=BARX(48), fill=(255, 255, 255))
sheet.save(os.path.join(OUT, "contact_sheet_Y.jpg"), quality=90); print("ok")
