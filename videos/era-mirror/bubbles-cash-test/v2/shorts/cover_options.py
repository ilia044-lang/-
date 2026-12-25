#!/usr/bin/env python3
"""Two click-first cover options per Bubbles v2 Short (A1/A2, B1/B2) + a side-by-side preview sheet.
Real image fills the frame, at most 3 big words, one contrast colour, one focal point. Every claim is from the film.
Usage: cover_options.py   (writes shorts/cover_options/*.jpg)"""
import html, os, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "shorts"))
import build as b1
SCR = Path(os.environ.get("BUB_SCRATCH", "/tmp/claude-0/s/299680304074/scratchpad/bub"))
V2 = SCR / "v2"; WORK = SCR / "cover_options"; OUT = HERE / "cover_options"
W, H = 1080, 1920
CREAM, RED, GOLD = "#F2ECDD", "#E8412C", "#F2B33D"
b1.WORK = WORK


def hero(src, fx, fy, top_dark=0.88, sat=0.85, zoom=1.0, name="x", span=0.48):
    im = Image.open(src).convert("RGB")
    sc = max(W / im.width, H / im.height) * zoom
    im = im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)
    x0 = int((im.width - W) * fx); y0 = int((im.height - H) * fy)
    im = im.crop((x0, y0, x0 + W, y0 + H))
    if sc > 1.25: im = im.filter(ImageFilter.UnsharpMask(2, 70, 2))
    a = np.asarray(im).astype(np.float32) / 255
    g = a.mean(axis=2, keepdims=True); a = g + (a - g) * sat
    a = np.clip((a - 0.5) * 1.12 + 0.5, 0, 1)                       # a little contrast
    y = np.linspace(0, 1, H)[:, None, None]
    shade = 1 - top_dark * np.clip(1 - y / span, 0, 1) ** 0.8 - 0.7 * np.clip((y - 0.80) / 0.12, 0, 1)
    a = np.clip(a * shade, 0, 1)
    f = WORK / f"{name}_bg.png"; Image.fromarray((a * 255).astype(np.uint8)).save(f); return f


def card(src, crop, hls, name):
    cd = Image.open(src).convert("RGB").crop(crop); ar = np.asarray(cd).astype(np.float32)
    for x, y, w, h in hls:
        x, y = int(x - crop[0]), int(y - crop[1]); ar[y:y + h, x:x + int(w)] *= np.array([1.0, 0.85, 0.32])
    f = WORK / f"{name}_card.png"; Image.fromarray(ar.clip(0, 255).astype(np.uint8)).save(f); return f, cd.size


ab = b1.ab
LAB = "font-family:'Barlow Condensed';font-weight:800;letter-spacing:.14em"
img = lambda f, st: f'<img src="file://{f}" style="position:absolute;{st}">'
mark = ab(f"right:80px;top:120px;{LAB};font-size:30px;letter-spacing:.24em;color:rgba(242,236,221,.75)", "ERA MIRROR")
strip = lambda t: f'<span style="background:rgba(12,16,24,.78);padding:6px 14px;-webkit-box-decoration-break:clone;box-decoration-break:clone">{t}</span>'
credit = lambda t: ab(f"left:80px;top:1530px;width:920px;font-family:'Barlow Condensed';font-weight:600;font-size:20px;line-height:1.7;letter-spacing:.08em;color:rgba(242,236,221,.75)", strip(html.escape(t)))


def opt_a1():
    bg = hero(V2 / "loc/2011630168.jpg", 0.85, 0.5, name="a1")
    return (img(bg, "left:0;top:0;width:1080px;height:1920px") + mark
            + ab(f"left:76px;top:190px;{LAB};font-size:44px;color:{CREAM}", "AMAZON, MARCH 2000")
            + ab(f"left:66px;top:250px;font-family:Anton;font-size:250px;line-height:.92;color:{RED}", "10<br>MONTHS")
            + ab(f"left:76px;top:745px;width:900px;{LAB};font-size:46px;line-height:1.45;color:{CREAM}", strip("OF CASH LEFT, BY BARRON'S COUNT"))
            + credit("PHOTO: NYSE TRADING FLOOR, CAROL M. HIGHSMITH, LIBRARY OF CONGRESS \u00b7 FIGURE: BARRON'S, MARCH 20, 2000"))


def opt_a2():
    bg = hero(V2 / "loc/2011632435.jpg", 0.5, 0.6, sat=0.6, name="a2")
    cf, (cw, ch) = card(V2 / "pages/barrons_head.png", (0, 0, 1262, 330), [(16, 16, 326, 72), (16, 164, 1094, 52)], "a2")
    w = 1000; h = round(ch * w / cw)
    return (img(bg, "left:0;top:0;width:1080px;height:1920px") + mark
            + ab(f"left:76px;top:190px;{LAB};font-size:44px;color:{CREAM}", "MARCH 20, 2000 \u00b7 207 DOT-COMS")
            + ab(f"left:66px;top:250px;font-family:Anton;font-size:230px;line-height:.95;color:{CREAM}", "THE <span style='color:" + RED + "'>LIST</span>")
            + img(cf, f"left:40px;top:640px;width:{w}px;height:{h}px;transform:rotate(-3deg);box-shadow:0 30px 70px rgba(0,0,0,.75)")
            + credit("PAGE: BARRON'S, MARCH 20, 2000 (COPY HOSTED BY NYU STERN) \u00b7 PHOTO: NYSE, CAROL M. HIGHSMITH, LIBRARY OF CONGRESS"))


def opt_b1():
    src = WORK / "b1_src.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "211", "-i", str(V2 / "raw/tmobile_dc_2026.mp4"), "-frames:v", "1", str(src)], check=True)
    bg = hero(src, 0.47, 0.5, name="b1")
    return (img(bg, "left:0;top:0;width:1080px;height:1920px") + mark
            + ab(f"left:76px;top:190px;{LAB};font-size:44px;color:{CREAM}", "NVIDIA \u2192 OPENAI \u00b7 UP TO")
            + ab(f"left:60px;top:240px;font-family:Anton;font-size:330px;line-height:1;color:{GOLD}", "$100B")
            + ab(f"left:76px;top:600px;width:900px;{LAB};font-size:46px;line-height:1.45;color:{CREAM}", strip("TO ONE OF ITS BIGGEST CUSTOMERS"))
            + credit("DATA CENTER, AURORA, COLORADO, 2026: FRANCISCO SOTO (PUBLIC DOMAIN) \u00b7 NVIDIA AND OPENAI, ANNOUNCED SEPT 22, 2025"))


def opt_b2():
    bg = hero(V2 / "loc/2011630801.jpg", 0.62, 0.5, name="b2")
    return (img(bg, "left:0;top:0;width:1080px;height:1920px") + mark
            + ab(f"left:76px;top:190px;{LAB};font-size:44px;color:{CREAM}", "LUCENT 2000 \u00b7 NVIDIA 2025")
            + ab(f"left:66px;top:245px;font-family:Anton;font-size:220px;line-height:.95;color:{CREAM}", "LENT.")
            + ab(f"left:66px;top:450px;font-family:Anton;font-size:220px;line-height:.95;color:{RED}", "INVESTED.")
            + ab(f"left:76px;top:680px;width:900px;{LAB};font-size:42px;line-height:1.45;color:{CREAM}", strip("BOTH FUNDED THEIR OWN CUSTOMERS"))
            + credit("PHOTO: CHARGING BULL, NEW YORK, CAROL M. HIGHSMITH, LIBRARY OF CONGRESS"))


if __name__ == "__main__":
    WORK.mkdir(parents=True, exist_ok=True); OUT.mkdir(parents=True, exist_ok=True)
    jobs = []
    for k, fn in [("A1", opt_a1), ("A2", opt_a2), ("B1", opt_b1), ("B2", opt_b2)]:
        f = WORK / f"{k}.html"; f.write_text(b1.page(fn(), bg="#0C1018"))
        jobs.append({"html": str(f), "out": str(OUT / f"bubbles_v2_short_{k.lower()}_cover.jpg"), "opaque": True})
    b1.shoot(jobs)
    ims = [Image.open(j["out"]).convert("RGB") for j in jobs]
    sheet = Image.new("RGB", (4 * 540 + 5 * 30, 960 + 60), (24, 26, 30))
    for i, im in enumerate(ims): sheet.paste(im.resize((540, 960), Image.LANCZOS), (30 + i * 570, 30))
    sheet.save(OUT / "cover_options_preview.jpg", quality=92)
    print([j["out"] for j in jobs])
