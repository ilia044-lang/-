#!/usr/bin/env python3
"""Bubbles v2 Shorts: true full-frame vertical 1080x1920, rebuilt from the v2 edit.

Same narration slices, captions source, cover-first-frame and subscribe tail as v1 (shorts/build.py is reused for
sound, overlays and encoding). What changes is the picture: every piece is rendered vertically from the v2 EDL.
  R shots (real video, photos, real pages, FRED charts) fill the 9:16 frame.
  RT / G shots: the v1 number graphic sits as a centred band over real footage that fills the frame (no black).
Captions are larger and centred. Cover B is corrected: Nvidia invested in OpenAI, it did not lend.
Usage: build_shorts_v2.py [a] [b]"""
import html, os, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "shorts")); sys.path.insert(0, str(HERE.parent / "build"))
import build as b1          # v1 Shorts builder (sound, overlays, encode)
import compose as C         # v2 compositor (sources, keying)
from edl import EDL

VW, VH, FPS = 1080, 1920, 30
GY = 420                    # top of the v1 graphic band (1600x1080 centre crop -> 1080x729)
b1.OUT = HERE
b1.WORK = Path(os.environ.get("BUB_SCRATCH", "/tmp/claude-0/s/299680304074/scratchpad/bub")) / "shorts_v2"
b1.SHORTS["a"].update(out="bubbles_v2_short_a_burning_up", band2=[
    (0, 6.4, "BARRON'S, MARCH 20, 2000 \u00b7 COPY HOSTED BY NYU STERN"), (6.4, 21, "MAGAZINE CARD AND LIST ARE RECREATIONS"),
    (150, 230, "BARRON'S \u00b7 RESEARCH: PEGASUS RESEARCH INTERNATIONAL"), (230, 999, "NASDAQ COMPOSITE \u00b7 SOURCE: FRED")])
b1.SHORTS["b"].update(out="bubbles_v2_short_b_vendor_financing", band2=[
    (0, 400, "LUCENT \u00b7 ANNUAL REPORTS, FY2000 TO FY2002"), (400, 420.8, "NVIDIA AND OPENAI \u00b7 ANNOUNCED SEPT 22, 2025"),
    (420.8, 426.4, "CNN BUSINESS, SEPTEMBER 24, 2025"), (426.4, 432, "CNN BUSINESS, OCTOBER 7, 2025"),
    (432, 999, "NVIDIA AND OPENAI \u00b7 ANNOUNCED SEPT 22, 2025")])

_cover_v1 = b1.cover_html


def cover_html(k):
    if k != "b": return _cover_v1(k)
    ab, GOLD, CREAM = b1.ab, b1.GOLD, b1.CREAM
    lab = "font-family:'Barlow Condensed';font-weight:600;letter-spacing:.16em"
    rows = [("LUCENT, 2000", "LENT ITS CUSTOMERS ABOUT $8.1B", CREAM),
            ("NVIDIA, 2025", "PLEDGED UP TO $100B TO OPENAI, ONE OF ITS BIGGEST CUSTOMERS", GOLD)]
    rr = "".join(ab(f"left:110px;top:{1230 + i * 190}px;width:860px;border-top:2px solid rgba(237,230,214,.22);padding-top:18px",
                    f'<div style="font-family:Anton;font-size:56px;color:{c}">{html.escape(a)}</div>'
                    f'<div style="{lab};font-size:34px;line-height:1.2;color:rgba(237,230,214,.85);margin-top:6px">{html.escape(b)}</div>')
                 for i, (a, b, c) in enumerate(rows))
    body = (ab(f"left:110px;top:250px;{lab};font-size:40px;color:{GOLD}", "2000 \u00b7 AND IN 2025")
            + ab(f"left:104px;top:320px;width:900px;font-family:Anton;font-size:168px;line-height:1;color:{CREAM}", "LUCENT<br>LENT.")
            + ab(f"left:104px;top:670px;width:900px;font-family:Anton;font-size:168px;line-height:1;color:{GOLD}", "NVIDIA<br>INVESTED.")
            + ab(f"left:110px;top:1030px;width:880px;font-family:'Playfair Display';font-style:italic;font-size:64px;line-height:1.12;color:{CREAM}",
                 "Two ways to fund your own customers.")
            + rr + ab(f"right:96px;top:150px;{lab};font-weight:800;font-size:30px;letter-spacing:.22em;color:rgba(237,230,214,.55)", "ERA MIRROR"))
    return b1.page(body, bg=b1.NAVY)


def cap_html(text, top=1240):
    """Big centred captions (v1 Shorts were 54 px)."""
    return b1.page(b1.ab(f"left:50px;top:{top}px;width:980px;text-align:center;font-family:'Barlow Condensed';font-weight:800;font-size:66px;line-height:1.22;color:{b1.CREAM}",
                         f'<span style="background:rgba(12,16,24,.80);padding:4px 20px;border-radius:12px;-webkit-box-decoration-break:clone;box-decoration-break:clone">{html.escape(text)}</span>'))


b1.cover_html, b1.cap_html = cover_html, cap_html


def vertical():
    C.W, C.H, C.VIG = VW, VH, None


def segs_for(f0, f1):
    """v2 EDL segments covering film time [f0,f1); slivers under 0.2 s join their neighbour."""
    segs = C.build_segments()
    out = []
    for s in segs:
        a, b = max(s["f0"], f0), min(s["f1"], f1)
        if b > a: out.append(dict(s, a=a, b=b))
    merged = []
    for s in out:
        if s["b"] - s["a"] < 6 and merged: merged[-1]["b"] = s["b"]
        else: merged.append(s)
    if len(merged) > 1 and merged[0]["b"] - merged[0]["a"] < 6:
        merged[1]["a"] = merged[0]["a"]; merged.pop(0)
    return merged


def num_overlay(num):
    big, cap = num
    ov = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    g = Image.new("L", (VW, VH), 0); gd = ImageDraw.Draw(g)
    for y in range(380, 1000): gd.line([(0, y), (VW, y)], fill=int(150 * np.sin(np.pi * (y - 380) / 620)))
    ov = Image.composite(Image.new("RGBA", (VW, VH), (0, 0, 0, 255)), ov, g); ov.putalpha(g); d = ImageDraw.Draw(ov)
    fb = C.font("Anton-Regular.ttf", 170 if len(big) < 8 else 128)
    bb = d.textbbox((0, 0), big, font=fb); d.text(((VW - bb[2]) / 2, 520), big, font=fb, fill=C.YEL + (255,))
    fc = C.font("BarlowCondensed-SemiBold.ttf", 44); cb = d.textbbox((0, 0), cap, font=fc)
    d.text(((VW - cb[2]) / 2, 520 + bb[3] + 30), cap, font=fc, fill=(240, 240, 240, 255))
    return np.asarray(ov).astype(np.float32), ov.getbbox()


def piece_frames(s):
    """Vertical frames for film frames [s.a, s.b) of v2 segment s."""
    skip, n = s["a"] - s["f0"], s["b"] - s["a"]
    n_full = max(s["f1"] - s["f0"], skip + n)   # a merged sliver can run past the segment's own end
    kind, prm = s["kind"], s["prm"]
    if kind == "R":
        ov = num_overlay(prm["num"]) if prm.get("num") else None
        for j, fr in enumerate(C.src_frames(prm["src"], n_full)):
            if j < skip: continue
            if j >= skip + n: break
            fr = (fr.astype(np.float32) * C.vignette()).astype(np.uint8)
            yield C.apply_overlay(fr, ov, 1.0) if ov else fr
        return
    if kind == "V":
        spec = ("still", "loc_dusk", 1.0, 1.08, (.5, .5), (.5, .5)); mode = "RT"
    else:
        spec = prm.get("bg") or C.default_bg(s["f0"] / FPS, n_full); mode = kind
    plates = C.src_frames(spec, n_full)
    v1 = C.v1_frames(s["a"], n)
    for j, p in enumerate(plates):
        if j < skip: continue
        if j >= skip + n: break
        a = next(v1)
        g = np.asarray(Image.fromarray(np.ascontiguousarray(a[:, 160:1760])).resize((1080, 729), Image.LANCZOS))
        # key the band over the vertical plate: build a 1080x1920 "v1" canvas that is dark outside the band
        canvas = np.full((VH, VW, 3), 20, np.uint8); canvas[GY:GY + 729] = g
        yield C.key_over(canvas, p, "G" if mode == "G" else "RT", prm.get("dim", 0.5))


def render_piece(key, i, f0s, f1s, path):
    vertical(); tmp = path.with_name(path.stem + ".part.mp4")
    f0, f1 = round(f0s * FPS), round(f0s * FPS) + round((f1s - f0s) * FPS)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{VW}x{VH}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE)
    cnt = 0
    for s in segs_for(f0, f1):
        for fr in piece_frames(s):
            enc.stdin.write(np.ascontiguousarray(fr).tobytes()); cnt += 1
    enc.stdin.close(); enc.wait()
    assert cnt == f1 - f0, (key, i, cnt, f1 - f0)
    tmp.rename(path)
    return [(s["kind"], s["a"] / FPS, s["b"] / FPS) for s in segs_for(f0, f1)]


if __name__ == "__main__":
    b1.WORK.mkdir(parents=True, exist_ok=True)
    for k in (sys.argv[1:] or ["a", "b"]):
        S = b1.SHORTS[k]; wd = b1.WORK / k; wd.mkdir(parents=True, exist_ok=True)
        for i, (f0, f1) in enumerate(S["edl"]):
            p = wd / f"p{i:02d}_{f0:.2f}_{f1:.2f}.mp4"
            if not p.exists(): print(k, i, render_piece(k, i, f0, f1, p), flush=True)
        b1.build(k)   # sees the vertical pieces already in place and builds overlays, sound and the final encode
