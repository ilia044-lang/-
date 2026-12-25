"""Covers E2b / E2c: Trump and Xi handshake, official White House photo (Daniel Torok, Busan, Oct 30 2025,
public domain). Same E-set language as thumbsE26.py: navy, Playfair/Anton/Barlow, flat type, masthead."""
import sys, os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "thumbsE26.py")).read()
exec(src.split("# E1  the spine")[0])
PHOTO = os.path.join(R.HERE, "..", "wh_xi", "P20251029DT-2198.jpg")

def hand_base(accent, sc=0.80, ox=110, oy=-40):
    b = Image.new("RGBA", (W, H), NAVY + (255,))
    p = Image.open(PHOTO).convert("RGB"); p = p.resize((int(p.width * sc), int(p.height * sc)), Image.LANCZOS)
    p = ImageEnhance.Color(p).enhance(0.9); p = ImageEnhance.Brightness(p).enhance(0.92).convert("RGBA")
    b.alpha_composite(p, (ox, oy)) if ox >= 0 else b.alpha_composite(p.crop((-ox, 0, p.width, p.height)), (0, oy))
    xx = np.arange(W, dtype=np.float32)
    a = np.clip((1060 - xx) / 420.0, 0, 1) ** 1.25 * 0.97          # navy over the left, under the type
    m = Image.new("RGBA", (W, H), NAVY + (0,)); m.putalpha(Image.fromarray(np.repeat((a * 255).astype(np.uint8)[None, :], H, 0))); b.alpha_composite(m)
    b.alpha_composite(R.grad_mask(860, 1080, 0.0, 0.6))
    yy, xg = np.mgrid[0:H, 0:W]
    vg = np.clip((np.sqrt(((xg - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2) - 0.78) * 1.2, 0, 0.45)
    v = Image.new("RGBA", (W, H), (0, 0, 0, 0)); v.putalpha(Image.fromarray((vg * 255).astype(np.uint8))); b.alpha_composite(v)
    n = (np.random.default_rng(7).normal(0, 6, (H, W))).clip(-18, 18)
    b = Image.fromarray((np.asarray(b.convert("RGB"), np.float32) + n[..., None]).clip(0, 255).astype(np.uint8)).convert("RGBA")
    rule(b, 86, 92, 46, accent, 6); text(b, (148, 104), "MARKET WEEK", BAR(40), WHITE, track=5)
    text(b, (148 + width("MARKET WEEK", BAR(40), 5) + 26, 104), "DEC 26", BAR(40), MUTE, track=5)
    return b

b = hand_base(RED)
text(b, (X - 6, 520), "China's", SERIF(220, 900), WHITE)
text(b, (X - 6, 770), "move?", SERIFI(235, 800), RED)
rule(b, X, 850, 120, RED, 6); text(b, (X, 940), "RARE EARTHS  \u00b7  7 OF 17 LICENSED", BAR(54), WHITE, track=4)
save(b, "E2b")

b = hand_base(RED)
text(b, (X, 520), "TRUCE", ANTON(270), WHITE)
text(b, (X, 820), "OR TRAP?", ANTON(205), RED)
rule(b, X, 880, 120, RED, 6); text(b, (X, 965), "CHIP BILL 331-0  \u00b7  RARE EARTHS", BAR(54), WHITE, track=4)
save(b, "E2c")

sh = Image.new("RGB", (980, 1200), (24, 26, 32))
for k, n in enumerate(["E2b", "E2c"]):
    im = Image.open(os.path.join(OUT, f"cover_{n}_1080.png")); ph = Image.open(os.path.join(OUT, f"phone_{n}.png"))
    sh.paste(im.resize((960, 540), Image.LANCZOS), (10, 10 + k * 595)); sh.paste(ph, (10 + 960 - 178, 10 + k * 595 + 540 - 104))
sh.save(os.path.join(OUT, "E2bc_preview.jpg"), quality=90); print("ok")
