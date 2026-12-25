#!/usr/bin/env python3
"""Bubbles v2 compositor.

Rebuilds the picture of the v1 film from real material per edl.py, keeping v1 audio, VO, mix and
timing frame for frame. Output: picture-only segments, joined, then muxed with the v1 master audio.

  python3 compose.py            # render every segment (4 workers) and join
  python3 compose.py --only 12  # re-render one segment index
  python3 compose.py --share    # print the real-material share only
"""
import json, os, subprocess, sys, math
import numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edl import EDL, BG

FPS, W, H = 30, 1920, 1080
SC = os.environ.get("BUB_SCRATCH", "/tmp/claude-0/s/299680304074/scratchpad/bub")
V2 = f"{SC}/v2"
MASTER = f"{SC}/out/bubbles_cash_test_master.mp4"
PROJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONTS = f"{PROJ}/hf/assets/fonts"
IMG = f"{PROJ}/hf/assets/img"
SEG = f"{V2}/seg"
TOTAL = 28642
YEL = (245, 184, 0)

VIDEOS = {"qts": f"{V2}/raw/qts_dc_2026.mp4", "tmo": f"{V2}/raw/tmobile_dc_2026.mp4",
          "hear08": f"{V2}/raw/lehman_081006.mp4", "fsc08": f"{V2}/raw/bernanke_080226.mp4"}
SD = {"hear08", "fsc08"}
STILLS = {"loc_nyse_a": f"{V2}/loc/2011634218.jpg", "loc_nyse_b": f"{V2}/loc/2011630168.jpg",
          "loc_nyse_c": f"{V2}/loc/2011632435.jpg", "loc_wallst": f"{V2}/loc/2011630646.jpg",
          "loc_bull": f"{V2}/loc/2011630801.jpg", "loc_lowman": f"{V2}/loc/2011631170.jpg",
          "loc_dusk": f"{V2}/loc/2011632074.jpg", "loc_teton": f"{V2}/loc/2011636226.jpg",
          "loc_teton2": f"{V2}/loc/2017688072.jpg", "loc_fedhall": f"{V2}/loc/2010630629.jpg",
          "fed_ec": f"{V2}/fed/ec_05.jpg", "gs_3732": f"{IMG}/gs_3732.jpg"}
FRED = {"fred_nasdaq": "nasdaq_1995_2003", "fred_fedfunds": "fedfunds_1998_2008",
        "fred_dgs10": "dgs10_2025_2026", "fred_sp500": "sp500_2026"}
PAGES = json.load(open(f"{V2}/pages/pages.json"))


def font(name, size): return ImageFont.truetype(f"{FONTS}/{name}", size)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def lerp(a, b, t): return a + (b - a) * t


# ---------------------------------------------------------------- frame sources
def video_frames(name, t_in, n, z0, z1, cx, cy):
    path = VIDEOS[name]
    SW, SH = int(W * 1.1) // 2 * 2, int(H * 1.1) // 2 * 2
    pre = "hqdn3d=2:2:4:4," if name in SD else ""
    post = ",unsharp=5:5:0.7" if name in SD else ""
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                               capture_output=True, text=True).stdout)
    t_in = t_in % max(1.0, dur - n / FPS - 1)
    vf = f"fps={FPS},{pre}scale={SW}:{SH}:force_original_aspect_ratio=increase:flags=lanczos,crop={SW}:{SH}{post}"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{t_in:.3f}", "-i", path, "-frames:v", str(n), "-vf", vf,
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    last = None
    for i in range(n):
        buf = p.stdout.read(SW * SH * 3)
        if len(buf) == SW * SH * 3:
            last = Image.frombuffer("RGB", (SW, SH), buf, "raw", "RGB", 0, 1)
        z = lerp(z0, z1, ease(i / max(1, n - 1)))
        bw, bh = SW / z, SH / z
        x0 = min(max(cx * SW - bw / 2, 0), SW - bw); y0 = min(max(cy * SH - bh / 2, 0), SH - bh)
        yield np.asarray(last.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + bw, y0 + bh)))
    p.stdout.close(); p.wait()


_still_cache = {}


def still_base(name):
    if name not in _still_cache:
        im = Image.open(STILLS[name]).convert("RGB")
        k = max(W * 1.25 / im.width, H * 1.25 / im.height)
        _still_cache[name] = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    return _still_cache[name]


def still_frames(name, n, z0, z1, a, b):
    im = still_base(name)
    SW, SH = im.size
    base_w = min(SW, SH * W / H)  # widest 16:9 box that fits
    for i in range(n):
        t = ease(i / max(1, n - 1))
        z = lerp(z0, z1, t)
        bw = base_w / z / 1.0
        bw = min(bw, base_w); bh = bw * H / W
        cx = lerp(a[0], b[0], t) * SW; cy = lerp(a[1], b[1], t) * SH
        x0 = min(max(cx - bw / 2, 0), SW - bw); y0 = min(max(cy - bh / 2, 0), SH - bh)
        yield np.asarray(im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + bw, y0 + bh)))


def page_canvas(name):
    if name in FRED:
        # FRED chart recoloured dark to match the film (colours only; data and axes untouched)
        arr = 255 - np.asarray(Image.open(f"{V2}/fred/{FRED[name]}.png").convert("RGB")).astype(np.int16)
        im = Image.fromarray(np.clip(arr * 0.92 + 16, 0, 255).astype(np.uint8)); hl = []
    else:
        im = Image.open(f"{V2}/pages/{name}.png").convert("RGB"); hl = PAGES[name]["hl"]
    m = int(im.width * 0.10)
    cw, ch = im.width + 2 * m, im.height + 2 * m
    cw = max(cw, int(ch * W / H)); ch = max(ch, int(cw * H / W))
    bg = Image.new("RGB", (cw, ch), (18, 20, 24))
    # soft radial light behind the card
    g = Image.new("L", (cw // 8, ch // 8), 0); d = ImageDraw.Draw(g)
    d.ellipse([cw // 32, ch // 32, cw // 8 - cw // 32, ch // 8 - ch // 32], fill=60)
    g = g.filter(ImageFilter.GaussianBlur(cw // 60)).resize((cw, ch), Image.BILINEAR)
    bg = Image.composite(Image.new("RGB", (cw, ch), (52, 56, 64)), bg, g)
    ox, oy = (cw - im.width) // 2, (ch - im.height) // 2
    if H > W:   # vertical: blurred, darkened copy of the same page behind the card instead of flat dark
        sc = max(cw / im.width, ch / im.height)
        cov = im.resize((int(im.width * sc) + 2, int(im.height * sc) + 2), Image.BILINEAR)
        cov = cov.crop(((cov.width - cw) // 2, (cov.height - ch) // 2, (cov.width - cw) // 2 + cw, (cov.height - ch) // 2 + ch))
        bg = Image.fromarray((np.asarray(cov.filter(ImageFilter.GaussianBlur(cw // 40))).astype(np.float32) * 0.28).astype(np.uint8))
    sh = Image.new("L", (cw, ch), 0); ImageDraw.Draw(sh).rectangle([ox + 12, oy + 22, ox + im.width + 12, oy + im.height + 22], fill=170)
    sh = sh.filter(ImageFilter.GaussianBlur(28))
    bg = Image.composite(Image.new("RGB", (cw, ch), (0, 0, 0)), bg, sh)
    bg.paste(im, (ox, oy))
    return bg, (ox, oy), im.size, hl


def page_frames(name, n, focus, hls):
    cv, (ox, oy), (pw, ph), hl = page_canvas(name)
    CW, CH = cv.size
    start = (0.0, 0.0, float(CW))  # x0, y0, width of the camera box
    if isinstance(focus, tuple):
        fx0, fy0, fw, fh = focus
    elif focus:
        rs = [r for gi in focus for r in (hl[gi] or [])]
        xs0 = min(r[0] for r in rs); ys0 = min(r[1] for r in rs)
        xs1 = max(r[0] + r[2] for r in rs); ys1 = max(r[1] + r[3] for r in rs)
        fx0, fy0, fw, fh = xs0, ys0, xs1 - xs0, ys1 - ys0
    else:
        fx0, fy0, fw, fh = 0, 0, pw, ph
    pad = 0.18
    bw = max(fw * (1 + 2 * pad), fh * (1 + 2 * pad) * W / H, pw * (0.85 if name in FRED else 0.5))
    bw = min(bw, CW)
    cx, cy = ox + fx0 + fw / 2, oy + fy0 + fh / 2
    end = (cx - bw / 2, cy - bw * H / W / 2, bw)
    if H > W:   # vertical Shorts: the page fills the frame width and scrolls from its top to the focus
        bw = min(pw * 1.04, CW); end = (ox + pw / 2 - bw / 2, cy - bw * H / W / 2, bw); start = (end[0], oy - 30, bw)
    for i in range(n):
        t = ease(i / max(1, 0.7 * n))
        drift = 1 + 0.035 * (i / max(1, n - 1))
        x0, y0, w = (lerp(start[k], end[k], t) for k in range(3))
        w2 = w / drift; x0 += (w - w2) / 2; y0 += (w - w2) * H / W / 2; w = w2
        h = w * H / W
        x0 = max(0.0, min(x0, CW - w)); y0 = max(0.0, min(y0, CH - h)); w = min(w, CW - x0); h = min(h, CH - y0)
        fr = np.array(cv.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h)))
        s = W / w
        for gi, t0 in hls:
            rects = hl[gi] if gi < len(hl) else None
            if not rects: continue
            prog = (i / n - t0) / (0.7 * FPS / n)
            if prog <= 0: continue
            total = sum(r[2] for r in rects); done = min(prog, 1) * total
            for r in rects:
                if done <= 0: break
                ww = min(r[2], done); done -= r[2]
                X0 = int((ox + r[0] - 4 - x0) * s); X1 = int((ox + r[0] + ww + 4 - x0) * s)
                Y0 = int((oy + r[1] + r[3] * 0.05 - y0) * s); Y1 = int((oy + r[1] + r[3] * 1.02 - y0) * s)
                X0, X1 = max(X0, 0), min(X1, W); Y0, Y1 = max(Y0, 0), min(Y1, H)
                if X1 > X0 and Y1 > Y0:
                    reg = fr[Y0:Y1, X0:X1].astype(np.float32)
                    fr[Y0:Y1, X0:X1] = (reg * np.array([1.0, 0.86, 0.36], np.float32)).astype(np.uint8)
        yield fr


def src_frames(spec, n):
    k = spec[0]
    if k == "video":
        _, name, t, z0, z1, cx, cy = spec; return video_frames(name, t, n, z0, z1, cx, cy)
    if k == "still":
        _, name, z0, z1, a, b = spec; return still_frames(name, n, z0, z1, a, b)
    if k == "page":
        _, name, focus, hls = spec; return page_frames(name, n, focus, hls)
    raise ValueError(spec)


def v1_frames(f0, n):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{f0 / FPS - 1 / (4 * FPS):.4f}", "-i", MASTER, "-frames:v", str(n),
                          "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    last = None
    for _ in range(n):
        buf = p.stdout.read(1920 * 1080 * 3)   # the v1 master is always 1920x1080
        if len(buf) == 1920 * 1080 * 3: last = np.frombuffer(buf, np.uint8).reshape(1080, 1920, 3)
        yield last
    p.stdout.close(); p.wait()


# ---------------------------------------------------------------- overlays
def make_overlay(o):
    """Static RGBA overlay for a real shot: source chip, lower-third label, big number, kicker."""
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    if o.get("num") or o.get("label") or o.get("kicker"):
        g = Image.new("L", (W, H), 0); gd = ImageDraw.Draw(g)
        if o.get("label"):
            for y in range(H - 330, H): gd.line([(0, y), (W, y)], fill=int(150 * ((y - (H - 330)) / 330) ** 1.4))
        if o.get("num"):
            for x in range(0, 1150): gd.line([(x, 0), (x, H)], fill=max(g.getpixel((x, 540)), int(165 * (1 - x / 1150) ** 1.3)))
        if o.get("kicker"):
            for y in range(0, 260): gd.line([(0, y), (W, y)], fill=max(g.getpixel((0, y)), int(140 * (1 - y / 260) ** 1.3)))
        ov = Image.composite(Image.new("RGBA", (W, H), (0, 0, 0, 255)), ov, g); ov.putalpha(g)
        d = ImageDraw.Draw(ov)
    if o.get("num"):
        big, cap = o["num"]
        fb = font("Anton-Regular.ttf", 150 if len(big) < 10 else 118)
        d.text((112, 360), big, font=fb, fill=YEL + (255,))
        bb = d.textbbox((112, 360), big, font=fb)
        d.text((116, bb[3] + 26), cap, font=font("BarlowCondensed-SemiBold.ttf", 40), fill=(240, 240, 240, 255))
    if o.get("label"):
        t, s = o["label"]
        ft = font("BarlowCondensed-ExtraBold.ttf", 52); fs = font("BarlowCondensed-SemiBold.ttf", 30)
        d.rectangle([96, 902, 104, 990], fill=YEL + (255,))
        d.text((124, 896), t, font=ft, fill=(255, 255, 255, 255))
        d.text((126, 958), s, font=fs, fill=(215, 215, 215, 255))
    if o.get("kicker"):
        fk = font("BarlowCondensed-SemiBold.ttf", 38)
        d.rectangle([96, 86, 104, 128], fill=YEL + (255,))
        d.text((122, 82), o["kicker"], font=fk, fill=(255, 255, 255, 255))
    if o.get("chip"):
        fc = font("BarlowCondensed-SemiBold.ttf", 25)
        txt = o["chip"]
        bb = d.textbbox((0, 0), txt, font=fc); tw, th = bb[2] - bb[0], bb[3] - bb[1]
        x1, y1 = W - 56, H - 46; x0, y0 = x1 - tw - 28, y1 - th - 20
        chip = Image.new("RGBA", (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(chip)
        cd.rounded_rectangle([x0, y0, x1, y1], radius=8, fill=(10, 12, 16, 150))
        cd.text((x0 + 14 - bb[0], y0 + 10 - bb[1]), txt, font=fc, fill=(235, 235, 235, 235))
        ov = Image.alpha_composite(ov, chip)
    a = np.asarray(ov).astype(np.float32)
    bbox = ov.getbbox()
    return a, bbox


def apply_overlay(fr, ov, k):
    a, bbox = ov
    if not bbox or k <= 0: return fr
    x0, y0, x1, y1 = bbox
    reg = fr[y0:y1, x0:x1].astype(np.float32)
    al = a[y0:y1, x0:x1, 3:4] / 255.0 * k
    out = fr.copy()
    out[y0:y1, x0:x1] = (reg * (1 - al) + a[y0:y1, x0:x1, :3] * al).astype(np.uint8)
    return out


# ---------------------------------------------------------------- keyed graphics
VIG = None


def vignette():
    global VIG
    if VIG is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        VIG = (1 - 0.28 * np.clip(r - 0.45, 0, 1) ** 1.5)[..., None].astype(np.float32)
    return VIG


def key_over(a, plate, mode, dim=0.62):
    """Key the v1 graphic (light on dark) over a real plate."""
    af = a.astype(np.float32)
    L = af @ np.array([0.299, 0.587, 0.114], np.float32)
    al = np.clip((L - 40.0) / 45.0, 0, 1)
    small = Image.fromarray((al * 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BILINEAR)
    shadow = np.asarray(small.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR)).astype(np.float32) / 255.0
    if mode == "G":
        ps = Image.fromarray(plate).resize((W // 6, H // 6), Image.BILINEAR).filter(ImageFilter.GaussianBlur(7))
        p = np.asarray(ps.resize((W, H), Image.BILINEAR)).astype(np.float32)
        gray = p.mean(axis=2, keepdims=True); p = (p * 0.55 + gray * 0.45) * 0.36
    else:
        p = plate.astype(np.float32) * dim
    p = p * (1 - 0.6 * np.clip(shadow * 1.6, 0, 1))[..., None] * vignette()
    al = al[..., None]
    return np.clip(p * (1 - al) + af * al, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- segments
def build_segments():
    segs, t = [], 0.0
    edl = sorted(EDL, key=lambda e: e[0])
    for (t0, t1, kind, prm) in edl:
        assert t0 >= t - 1e-6, (t0, t)
        if t0 > t + 1e-6: segs.append((t, t0, "RT", {"dim": 0.5}))
        segs.append((t0, t1, kind, prm)); t = t1
    out = []
    for i, (t0, t1, kind, prm) in enumerate(segs):
        f0 = round(t0 * FPS); f1 = TOTAL if i == len(segs) - 1 else round(t1 * FPS)
        out.append(dict(i=i, f0=f0, f1=f1, kind=kind, prm=prm))
    return out


def default_bg(t, n):
    spec = [b for (ts, b) in BG if ts <= t + 1e-6][-1]
    start = [ts for (ts, b) in BG if ts <= t + 1e-6][-1]
    if spec[0] == "video":
        return ("video", spec[1], spec[2] + (t - start), 1.0, 1.04, .5, .5)
    return ("still", spec[1], 1.06, 1.14, (.45, .5), (.55, .5))


def render(seg):
    i, f0, f1, kind, prm = seg["i"], seg["f0"], seg["f1"], seg["kind"], seg["prm"]
    n = f1 - f0
    out = f"{SEG}/s{i:03d}.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p",
                            "-threads", "2", "-g", "60", out], stdin=subprocess.PIPE)
    if kind == "V":
        gen = v1_frames(f0, n)
    elif kind == "R":
        ov = make_overlay(prm)
        src = src_frames(prm["src"], n)
        vg = vignette()
        def gen_r():
            for j, fr in enumerate(src):
                fr = (fr.astype(np.float32) * vg).astype(np.uint8)
                yield apply_overlay(fr, ov, ease((j - 6) / 9))
        gen = gen_r()
    else:  # G or RT
        bg = prm.get("bg") or default_bg(f0 / FPS, n)
        ov = make_overlay({"chip": prm["chip"]}) if (kind == "RT" and prm.get("chip")) else None
        def gen_k():
            for j, (a, p) in enumerate(zip(v1_frames(f0, n), src_frames(bg, n))):
                fr = key_over(a, p, kind, prm.get("dim", 0.62))
                yield apply_overlay(fr, ov, ease((j - 6) / 9)) if ov else fr
        gen = gen_k()
    cnt = 0
    for fr in gen:
        enc.stdin.write(np.ascontiguousarray(fr, dtype=np.uint8).tobytes()); cnt += 1
    enc.stdin.close(); enc.wait()
    assert cnt == n, (i, cnt, n)
    return i, n


def share(segs):
    tot = sum(s["f1"] - s["f0"] for s in segs)
    by = {}
    for s in segs: by[s["kind"]] = by.get(s["kind"], 0) + s["f1"] - s["f0"]
    v_real = sum(s["f1"] - s["f0"] for s in segs if s["kind"] == "V" and s["f0"] < 934 * FPS)
    r = by.get("R", 0); rt = by.get("RT", 0)
    pure = sum(s["f1"] - s["f0"] for s in segs if s["kind"] == "R" and not s["prm"].get("num"))
    print(f"real with nothing but a label/source chip on it: {(pure + v_real) / tot * 100:.1f}%")
    print(f"total {tot / FPS:.1f}s | R {r / FPS:.1f}s | RT {rt / FPS:.1f}s | V real photo {v_real / FPS:.1f}s | "
          f"G {by.get('G', 0) / FPS:.1f}s | end screen {(by.get('V', 0) - v_real) / FPS:.1f}s")
    print(f"real full frame (R + V photo): {(r + v_real) / tot * 100:.1f}% | incl. real shot under text (RT): {(r + rt + v_real) / tot * 100:.1f}%")


if __name__ == "__main__":
    segs = build_segments()
    if "--share" in sys.argv:
        share(segs); sys.exit()
    os.makedirs(SEG, exist_ok=True)
    todo = segs
    if "--only" in sys.argv:
        ids = [int(x) for x in sys.argv[sys.argv.index("--only") + 1].split(",")]
        todo = [s for s in segs if s["i"] in ids]
    elif "--missing" in sys.argv:
        todo = [s for s in segs if not os.path.exists(f"{SEG}/s{s['i']:03d}.mp4")]
    todo = sorted(todo, key=lambda s: -(s["f1"] - s["f0"]))
    with Pool(int(os.environ.get("WORKERS", "4"))) as pool:
        for i, n in pool.imap_unordered(render, todo):
            print(f"seg {i:03d} {n} frames", flush=True)
    share(segs)
    json.dump(segs, open(f"{SEG}/segments.json", "w"), indent=0, default=str)
