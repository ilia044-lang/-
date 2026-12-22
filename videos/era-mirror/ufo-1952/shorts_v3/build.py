#!/usr/bin/env python3
"""UFO 1952 Shorts v3: two 9:16 Shorts cut from the final fixed film (after the 3 review fixes).

Picture: the film's own shots (master render), each in a 4:3 window (left / centre / right, so the film's
on-screen words stay whole) or the full 16:9 frame ('F'), over a blurred copy of the same shot.
Sound: slices of the film's final mix (VO, real 1952 audio, Soundza effects, music), joined with
equal-power crossfades in the narration gaps. Picture and sound cut at different points (J and L cuts).
Frame 1 is the designed cover; the last 2.5 s are the same cover with the spoken subscribe line and a
SUBSCRIBE pill, so the loop lands on the frame it started from.

Usage: build.py [a] [b]   (needs the film master and mix from the session scratchpad; see MASTER/MIX)
"""
import json, os, re, subprocess, sys, html
from pathlib import Path
import numpy as np, soundfile as sf

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SCR = Path(os.environ.get("UFO_SCRATCH", "/tmp/claude-0/s/299680304074/scratchpad/ufo"))
MASTER = SCR / "master/ufo_v2_full_master.mp4"
MIX = SCR / "aud2/mix.wav"
CLICK = ROOT / "assets/audio/sfx_real/soundza-switch-click.wav"
SRT = ROOT / "out/subtitles_en.srt"
OUT = ROOT / "out"
WORK = SCR / "shorts_v3"
W, H, FPS = 1080, 1920, 30
FY = 350                     # top of the 1080x810 film window
COVER_HOLD = 0.5             # frame 1 = cover, held this long
AMBER, CREAM, GROUND = "#e6a94e", "#f3efe6", "#0a0b0e"
SUB = (554.50, 557.00)       # "Subscribe to Era Mirror." (s14.2) with the film's end-screen bed

SHORTS = {
    "a": dict(
        out="ufo_short_v3a",
        audio=[(141.60, 147.80), (102.60, 141.72), (147.70, 151.20), SUB],
        # picture EDL: (film t0, film t1, window). Each piece sits inside one film shot.
        # Under "His supervisor, Harry Barnes" the framed 1958 photo (with its "Photographed in 1958" label)
        # replaces the film's close crop of it, so no face reads as Barnes.
        edl=[(141.48, 145.53, "C"), (145.53, 147.95, "C"),
             (102.87, 111.80, "C"), (111.80, 126.80, "R"), (108.40, 111.33, "C"), (129.73, 137.90, "C"), (137.90, 141.89, "R"),
             (147.97, 151.30, "R"), (SUB[0], SUB[1], "C")],
        band1="JULY 1952 · WASHINGTON, D.C.",
        band2=[(0, 999, "RADAR AND MAP GRAPHICS ARE RECONSTRUCTIONS")],
        cover=dict(img="a_wh.jpg", pos="50% 40%", year="JULY 1952", title=["OVER THE", "WHITE HOUSE"], size=200),
    ),
    "b": dict(
        out="ufo_short_v3b",
        audio=[(327.80, 332.05), (342.60, 364.10), (405.95, 416.00), (439.35, 454.30), SUB],
        edl=[(327.80, 330.10, "L2"), (330.10, 331.65, "C"),
             (342.93, 347.93, "C"), (347.93, 350.87, "C"), (350.87, 352.57, "C"), (352.57, 360.63, "L"), (360.63, 364.67, "C"),
             (406.30, 410.73, "F"), (410.73, 416.16, "L"),
             (439.67, 454.80, "C"), (SUB[0], SUB[0] + 2.67, "C")],
        band1="THE PENTAGON'S ANSWER · JULY 1952",
        # band line 2 keyed to the film time of the sound under it
        band2=[(327.0, 342.70, "TUESDAY, JULY 29, 1952"),
               (342.70, 352.30, "REAL 1952 AUDIO · PENTAGON PRESS CONFERENCE"),
               (352.30, 364.20, "THE INVERSION EXPLANATION"),
               (405.0, 455.0, "CAPT. EDWARD RUPPELT · HEAD OF PROJECT BLUE BOOK")],
        cover=dict(img="b_samford.jpg", pos="50% 30%", year="1952", title=["THEY SAID:", "WEATHER"], size=230),
    ),
}

def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode: sys.exit(f"FAILED: {' '.join(map(str, cmd))[:300]}\n{r.stderr[-2000:]}")
    return r

def srt_cues():
    txt = SRT.read_text()
    out = []
    for blk in re.split(r"\n\s*\n", txt.strip()):
        ls = blk.strip().splitlines()
        m = re.match(r"(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)", ls[1])
        g = list(map(int, m.groups()))
        t0 = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000; t1 = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        out.append((t0, t1, " ".join(ls[2:])))
    return out

FONTS = '<link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=IBM+Plex+Mono:wght@500;700&family=IBM+Plex+Sans+Condensed:wght@600&display=block" rel="stylesheet">'

def page(body, bg="transparent"):
    return (f'<!doctype html><html><head><meta charset="utf-8">{FONTS}<style>*{{margin:0;padding:0}}'
            f'body{{width:{W}px;height:{H}px;position:relative;overflow:hidden;background:{bg}}}</style></head><body>{body}</body></html>')

def cover_html(c):
    t = "".join(f'<div>{html.escape(x)}</div>' for x in c["title"])
    return page(
        f'<img src="{HERE / "src" / c["img"]}" style="position:absolute;left:0;top:180px;width:1080px;height:900px;object-fit:cover;object-position:{c["pos"]};filter:sepia(.22) saturate(.9) contrast(1.08)">'
        f'<div style="position:absolute;left:0;top:0;width:1080px;height:260px;background:linear-gradient(180deg,{GROUND} 55%,rgba(10,11,14,0))"></div>'
        f'<div style="position:absolute;left:0;top:820px;width:1080px;height:560px;background:linear-gradient(180deg,rgba(10,11,14,0) 0%,rgba(10,11,14,.94) 30%,{GROUND} 100%)"></div>'
        f'<div style="position:absolute;left:0;top:1380px;width:1080px;height:540px;background:{GROUND}"></div>'
        f'<div style="position:absolute;left:56px;top:196px;font-family:\'Bebas Neue\';font-size:112px;line-height:.9;color:{CREAM};text-shadow:0 6px 28px rgba(0,0,0,.95)">{html.escape(c["year"])}</div>'
        f'<div style="position:absolute;left:56px;top:930px;font-family:\'Bebas Neue\';font-size:{c["size"]}px;line-height:.88;color:{AMBER};text-shadow:0 6px 28px rgba(0,0,0,.95)">{t}</div>'
        f'<div style="position:absolute;right:52px;top:1338px;font-family:\'IBM Plex Mono\';font-weight:700;font-size:24px;letter-spacing:.18em;color:rgba(243,239,230,.55)">ERA MIRROR</div>',
        bg=GROUND)

def band_html(l1, l2):
    return page(
        f'<div style="position:absolute;left:0;top:150px;width:1080px;height:200px;background:linear-gradient(180deg,rgba(10,11,14,.0),rgba(10,11,14,.55) 30%,rgba(10,11,14,.55) 80%,rgba(10,11,14,0))"></div>'
        f'<div style="position:absolute;left:60px;top:196px;width:960px;font-family:\'Bebas Neue\';font-size:74px;line-height:1;color:{AMBER};text-shadow:0 4px 18px #000">{html.escape(l1)}</div>'
        f'<div style="position:absolute;left:62px;top:278px;width:960px;font-family:\'IBM Plex Mono\';font-weight:500;font-size:24px;letter-spacing:.08em;color:rgba(243,239,230,.82);text-shadow:0 2px 10px #000">{html.escape(l2)}</div>')

def cap_html(text):
    return page(
        f'<div style="position:absolute;left:60px;top:1182px;width:960px;text-align:center;font-family:\'IBM Plex Sans Condensed\';font-weight:600;font-size:50px;line-height:1.32;color:{CREAM};text-shadow:0 2px 6px #000">'
        f'<span style="background:rgba(10,11,14,.78);padding:4px 16px;border-radius:10px;-webkit-box-decoration-break:clone;box-decoration-break:clone">{html.escape(text)}</span></div>')

def pill_html():
    return page(f'<div style="position:absolute;left:0;top:1408px;width:1080px;text-align:center"><span style="display:inline-block;padding:18px 46px 16px;border-radius:52px;background:{AMBER};color:{GROUND};font-family:\'IBM Plex Mono\';font-weight:700;font-size:42px;letter-spacing:.14em;box-shadow:0 0 0 3px {CREAM}">SUBSCRIBE</span></div>')

def shoot(jobs):
    (WORK / "jobs.json").write_text(json.dumps(jobs))
    js = WORK / "shoot.js"
    js.write_text("""const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const jobs=JSON.parse(fs.readFileSync(process.argv[2]));const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
for(const j of jobs){await p.goto('file://'+j.html,{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
await p.waitForTimeout(150);await p.screenshot({path:j.out,omitBackground:!j.opaque,type:j.out.endsWith('.jpg')?'jpeg':'png',...(j.out.endsWith('.jpg')?{quality:92}:{})});}
await b.close();})();""")
    run(["node", str(js), str(WORK / "jobs.json")], cwd=str(WORK))

def window(mode):
    if mode == "F": return "scale=1080:608:flags=lanczos", FY + 101
    x = {"L": 0, "L2": 70, "C": 240, "R": 480}[mode]
    return f"crop=1440:1080:{x}:0,scale=1080:810:flags=lanczos", FY

def build(key):
    S = SHORTS[key]; wd = WORK / key; wd.mkdir(parents=True, exist_ok=True)
    # ---- timeline
    starts, t = [], 0.0
    for a0, a1 in S["audio"]: starts.append(t); t += a1 - a0
    total = t
    edl_total = sum(b - a for a, b, _ in S["edl"])
    assert abs(edl_total - total) < 0.02, (key, edl_total, total)
    sub_start = starts[-1]
    end_cover = total - (S["edl"][-1][1] - S["edl"][-1][0])   # cover from the first frame of the last piece
    # ---- overlays
    jobs, ov = [], []
    def add(name, htm, t0, t1, opaque=False):
        f = wd / f"{name}.html"; f.write_text(htm); o = wd / f"{name}.png"
        jobs.append({"html": str(f), "out": str(o), "opaque": opaque}); ov.append((str(o), t0, t1))
    # band: one image per line-2 change
    segs = []
    for (a0, a1), s0 in zip(S["audio"][:-1], starts):
        for b0, b1, txt in S["band2"]:
            lo, hi = max(a0, b0), min(a1, b1)
            if hi > lo: segs.append([s0 + lo - a0, s0 + hi - a0, txt])
    merged = []
    for s in sorted(segs):
        if merged and merged[-1][2] == s[2] and s[0] - merged[-1][1] < 0.05: merged[-1][1] = s[1]
        else: merged.append(s)
    for i, (t0, t1, txt) in enumerate(merged):
        add(f"band{i}", band_html(S["band1"], txt), t0, min(t1, end_cover))
    # captions from the film's own subtitle file
    cues = srt_cues(); caps = []
    for (a0, a1), s0 in zip(S["audio"][:-1], starts):
        for c0, c1, txt in cues:
            if c0 >= a0 - 0.05 and c1 <= a1 + 0.3:
                caps.append((s0 + c0 - a0, min(s0 + c1 - a0, s0 + a1 - a0), txt))
    for i, (t0, t1, txt) in enumerate(caps):
        add(f"cap{i:02d}", cap_html(txt), max(t0, COVER_HOLD), min(t1, end_cover))
    cov = wd / "cover.html"; cov.write_text(cover_html(S["cover"]))
    jobs.append({"html": str(cov), "out": str(wd / "cover.png"), "opaque": True})
    jobs.append({"html": str(cov), "out": str(OUT / f"{S['out']}_cover.jpg"), "opaque": True})
    pill = wd / "pill.html"; pill.write_text(pill_html())
    jobs.append({"html": str(pill), "out": str(wd / "pill.png"), "opaque": False})
    shoot(jobs)
    # ---- picture pieces
    pieces = []
    for i, (f0, f1, mode) in enumerate(S["edl"]):
        n = round((f1 - f0) * FPS); vf, y = window(mode)
        p = wd / f"p{i:02d}_{f0:.2f}_{f1:.2f}_{mode}.mp4"
        pieces.append(p)
        if p.exists(): continue
        fc = (f"[0:v]fps={FPS},split[a][b];[a]scale=3414:1920,crop=1080:1920,boxblur=36:2,eq=brightness=-0.20:saturation=0.55[bg];"
              f"[b]{vf}[fg];[bg][fg]overlay=0:{y},format=yuv420p")
        run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{f0:.3f}", "-i", str(MASTER), "-filter_complex", fc, "-frames:v", str(n),
             "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", str(p)])
    lst = wd / "pieces.txt"; lst.write_text("".join(f"file '{p}'\n" for p in pieces))
    base = wd / "base.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(base)])
    # ---- overlays onto the picture
    inputs = ["-i", str(base)]
    for o, _, _ in ov: inputs += ["-loop", "1", "-i", o]
    inputs += ["-loop", "1", "-i", str(wd / "cover.png"), "-loop", "1", "-i", str(wd / "pill.png")]
    fc, last = [], "0:v"
    for k, (o, t0, t1) in enumerate(ov, start=1):
        fc.append(f"[{last}][{k}:v]overlay=0:0:enable='between(t,{t0:.3f},{t1 - 0.001:.3f})'[v{k}]"); last = f"v{k}"
    ci, pi = len(ov) + 1, len(ov) + 2
    fc.append(f"[{last}][{ci}:v]overlay=0:0:enable='lt(t,{COVER_HOLD})+gte(t,{end_cover:.3f})'[vc]")
    pill_t = sub_start + 0.30
    fc.append(f"[{pi}:v]format=rgba,fade=in:st={pill_t:.3f}:d=0.25:alpha=1[pl];[vc][pl]overlay=0:0:enable='gte(t,{pill_t:.3f})',format=yuv420p[vout]")
    comp = wd / "comp.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(fc), "-map", "[vout]", "-t", f"{total:.3f}",
         "-r", str(FPS), "-c:v", "libx264", "-preset", "medium", "-crf", "12", str(comp)])
    # ---- sound: film mix slices, equal-power crossfades in the narration gaps
    mix, sr = sf.read(str(MIX), always_2d=True)
    XF = 0.12; nx = int(XF * sr)
    outlen = int(round(total * sr)) + 1
    acc = np.zeros((outlen, mix.shape[1]))
    for (a0, a1), s0 in zip(S["audio"], starts):
        i0 = int(round((a0 - XF / 2) * sr)); i1 = int(round((a1 + XF / 2) * sr))
        seg = mix[i0:i1].copy()
        ramp = np.sin(np.linspace(0, np.pi / 2, nx))[:, None]
        seg[:nx] *= ramp; seg[-nx:] *= ramp[::-1]
        o = int(round((s0 - XF / 2) * sr))
        lo = max(o, 0); seg = seg[lo - o:]
        hi = min(lo + len(seg), outlen); acc[lo:hi] += seg[:hi - lo]
    c48 = wd / "click48.wav"
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(CLICK), "-ar", str(sr), "-ac", str(mix.shape[1]), str(c48)])
    click, _ = sf.read(str(c48), always_2d=True)
    ci0 = int(round(pill_t * sr)); cl = click[: max(0, min(len(click), outlen - ci0))] * 0.35
    acc[ci0:ci0 + len(cl)] += cl[:, :acc.shape[1]] if cl.shape[1] >= acc.shape[1] else np.repeat(cl, acc.shape[1], axis=1)
    fi, fo = int(0.06 * sr), int(0.30 * sr)
    acc[:fi] *= np.linspace(0, 1, fi)[:, None]; acc[-fo:] *= np.linspace(1, 0, fo)[:, None]   # loop-safe: silence at both ends
    wav = wd / "audio.wav"; sf.write(str(wav), acc[: int(round(total * sr))], sr, subtype="PCM_24")
    # loudness to -14 LUFS / -1.5 dBTP (two pass)
    r = run(["ffmpeg", "-hide_banner", "-i", str(wav), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"])
    m = json.loads(r.stderr[r.stderr.rindex("{"):])
    wn = wd / "audio_n.wav"
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-af",
         f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000",
         "-c:a", "pcm_s24le", str(wn)])
    # ---- web encode, aiming under 10 MB
    abr = 128_000
    vbr = int((8.9 * 8 * 1024 * 1024) / total - abr)
    pl = wd / "x264"
    for ps in (1, 2):
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(comp), "-c:v", "libx264", "-preset", "slow", "-tune", "film", "-b:v", str(vbr),
               "-maxrate", str(int(vbr * 1.6)), "-bufsize", str(int(vbr * 2)), "-pix_fmt", "yuv420p", "-pass", str(ps), "-passlogfile", str(pl)]
        if ps == 1: run(cmd + ["-an", "-f", "null", "/dev/null"])
        else:
            vid = wd / "v.mp4"; run(cmd + ["-an", str(vid)])
    final = OUT / f"{S['out']}.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(vid), "-i", str(wn), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
         "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", str(final)])
    info = dict(file=final.name, seconds=round(total, 2), bytes=final.stat().st_size, video_kbps=vbr // 1000,
                captions=len(caps), bands=merged, sub_start=round(sub_start, 2), end_cover=round(end_cover, 2))
    (wd / "info.json").write_text(json.dumps(info, indent=1))
    print(json.dumps(info))

if __name__ == "__main__":
    WORK.mkdir(parents=True, exist_ok=True)
    for k in (sys.argv[1:] or ["a", "b"]): build(k)
