#!/usr/bin/env python3
"""Era Mirror, "Bubbles Don't Pop When They're Expensive": two 9:16 Shorts cut from the finished film.

Picture: the film's own shots (master render), in a 1600x1080 centre window over a blurred copy of the same shot.
Sound: slices of the film's final mix joined with equal-power crossfades in the narration gaps, then the
spoken line "Subscribe to Era Mirror for the full story." (same Chatterbox narrator, shorts/audio/subscribe_line.wav)
over the film's end-screen music. Frame 1 is the designed cover; the last ~2.5 s show the same cover with the
subscribe line and a SUBSCRIBE pill, so the loop lands on the frame it started from. No end screen.
Captions are the film's own (output/bubbles-cash-test.en.srt). Facts: only lines already in the film.
Usage: build.py [a] [b]   (needs the film master in the session scratchpad; see MASTER)"""
import json, os, re, subprocess, sys, html
from pathlib import Path
import numpy as np, soundfile as sf

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SCR = Path(os.environ.get("BUB_SCRATCH", "/tmp/claude-0/s/299680304074/scratchpad/bub"))
MASTER = SCR / "out/bubbles_cash_test_master.mp4"
MIX = ROOT / "hf/assets/audio/mix.wav"
SUBLINE = HERE / "audio/subscribe_line.wav"
CLICK = ROOT / "assets/audio/sfx/soundza-switch-click.wav"
SRT = ROOT / "output/bubbles-cash-test.en.srt"
FONTS_DIR = ROOT / "hf/assets/fonts"
OUT = HERE
WORK = SCR / "shorts"
W, H, FPS = 1080, 1920, 30
FY = 350
COVER_HOLD = 0.5
NAVY, CREAM, GOLD, RED = "#0C1018", "#EDE6D6", "#D9A441", "#E0402E"
SUB_LEN = 2.5            # subscribe tail length (line is sped up to fit)
END_MUSIC = 940.0        # film time inside the end screen (music only) used under the subscribe line

SHORTS = {
    "a": dict(
        out="bubbles_short_a_burning_up",
        audio=[(1.25, 20.30), (158.40, 162.85), (186.05, 203.85), (232.15, 239.85)],
        # picture skips the 5-frame tails of the previous film shots (cuts at 186.20 and 232.30)
        edl=[(1.25, 20.30), (158.40, 163.00), (186.27, 203.92), (232.37, 240.07)],
        band1="MARCH 20, 2000 \u00b7 \u201cBURNING UP\u201d",
        band2=[(0, 160, "MAGAZINE PAGE AND LIST ARE RECREATIONS"), (160, 230, "RESEARCH: PEGASUS RESEARCH INTERNATIONAL"),
               (230, 999, "NASDAQ COMPOSITE \u00b7 SOURCE: FRED")],
        cover="a",
    ),
    "b": dict(
        out="bubbles_short_b_vendor_financing",
        audio=[(365.75, 370.05), (370.05, 387.40), (415.55, 436.40)],
        # picture: hold the Lucent loop 0.15 s longer so the Cisco shot (hard cut at 415.65) never flashes
        edl=[(365.75, 370.05), (370.05, 387.55), (415.80, 436.50)],
        band1="VENDOR FINANCING \u00b7 2000 AND NOW",
        band2=[(0, 400, "LUCENT \u00b7 ANNUAL REPORTS, FY2000 TO FY2002"), (400, 999, "NVIDIA AND OPENAI \u00b7 ANNOUNCED SEPT 22, 2025")],
        cover="b",
    ),
}


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode: sys.exit(f"FAILED: {' '.join(map(str, cmd))[:300]}\n{r.stderr[-2000:]}")
    return r


def srt_cues():
    out = []
    for blk in re.split(r"\n\s*\n", SRT.read_text().strip()):
        ls = blk.strip().splitlines()
        g = list(map(int, re.match(r"(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)", ls[1]).groups()))
        out.append((g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000, g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000, " ".join(ls[2:])))
    return out


FONTS = "".join(f"@font-face{{font-family:'{n}';src:url('file://{FONTS_DIR / f}');{x}}}" for n, f, x in [
    ("Anton", "Anton-Regular.ttf", ""), ("Barlow Condensed", "BarlowCondensed-SemiBold.ttf", "font-weight:600;"),
    ("Barlow Condensed", "BarlowCondensed-ExtraBold.ttf", "font-weight:800;"), ("Playfair Display", "PlayfairDisplay.ttf", "font-weight:400 900;"),
    ("Playfair Display", "PlayfairDisplay-Italic.ttf", "font-style:italic;font-weight:400 900;")])


def page(body, bg="transparent"):
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{FONTS}*{{margin:0;padding:0}}'
            f'body{{width:{W}px;height:{H}px;position:relative;overflow:hidden;background:{bg}}}</style></head><body>{body}</body></html>')


def ab(style, inner=""):
    return f'<div style="position:absolute;{style}">{inner}</div>'


def cover_html(k):
    """Flat typographic covers: navy ground, Anton / Playfair, cream #EDE6D6 and matte gold #D9A441. No stroke, shadow or glow."""
    lab = "font-family:'Barlow Condensed';font-weight:600;letter-spacing:.16em"
    if k == "a":
        rows = [("drkoop.com", "3"), ("eToys", "11"), ("PurchasePro.com", "10.2"), ("Amazon.com", "10")]
        rr = "".join(ab(f"left:110px;top:{1190 + i * 92}px;width:860px;height:80px;border-bottom:2px solid rgba(237,230,214,.18)",
                        ab(f"left:0;top:6px;font-family:'Playfair Display';font-size:52px;color:{GOLD if n == 'Amazon.com' else CREAM}", html.escape(n))
                        + ab(f"right:0;top:-4px;font-family:Anton;font-size:64px;color:{GOLD}", m)) for i, (n, m) in enumerate(rows))
        body = (ab(f"left:110px;top:250px;{lab};font-size:40px;color:{GOLD}", "MARCH 20, 2000")
                + ab(f"left:104px;top:320px;width:900px;font-family:Anton;font-size:190px;line-height:.98;color:{CREAM}", "207<br>DOT-COMS.")
                + ab(f"left:110px;top:745px;width:880px;font-family:'Playfair Display';font-style:italic;font-size:76px;line-height:1.12;color:{GOLD}",
                     "How many months until the cash ran out?")
                + ab(f"left:110px;top:1120px;width:860px;{lab};font-size:28px;color:rgba(237,230,214,.6);display:flex;justify-content:space-between",
                     "<span>COMPANY</span><span>MONTHS OF CASH LEFT</span>") + rr)
    else:
        arc = (f'<svg style="position:absolute;left:0;top:0" width="1080" height="1920">'
               f'<path d="M300,1270 C380,1120 700,1120 780,1270" fill="none" stroke="{GOLD}" stroke-width="8"/>'
               f'<path d="M780,1430 C700,1580 380,1580 300,1430" fill="none" stroke="{CREAM}" stroke-width="8"/>'
               f'<path d="M780,1270 l-30,-8 l16,26 z" fill="{GOLD}"/><path d="M300,1430 l30,8 l-16,-26 z" fill="{CREAM}"/></svg>')
        box = lambda x, t: ab(f"left:{x - 150}px;top:1290px;width:300px;height:120px;border:5px solid {CREAM};display:flex;align-items:center;justify-content:center;"
                              f"font-family:Anton;font-size:54px;color:{CREAM}", t)
        body = (ab(f"left:110px;top:250px;{lab};font-size:40px;color:{GOLD}", "2000 \u00b7 AND AGAIN IN 2025")
                + ab(f"left:104px;top:320px;width:900px;font-family:Anton;font-size:150px;line-height:1;color:{CREAM}", "THEY LENT<br>THEIR<br>CUSTOMERS<br>THE MONEY")
                + ab(f"left:110px;top:935px;width:880px;font-family:'Playfair Display';font-style:italic;font-size:70px;line-height:1.12;color:{GOLD}",
                     "to buy their own gear.")
                + arc + box(220, "MAKER") + box(860, "BUYER")
                + ab(f"left:0;top:1080px;width:1080px;text-align:center;{lab};font-size:36px;color:{GOLD}", "LOAN")
                + ab(f"left:0;top:1580px;width:1080px;text-align:center;{lab};font-size:36px;color:{CREAM}", "ORDERS"))
    body += ab(f"right:96px;top:150px;{lab};font-weight:800;font-size:30px;letter-spacing:.22em;color:rgba(237,230,214,.55)", "ERA MIRROR")
    return page(body, bg=NAVY)


def band_html(l1, l2):
    return page(
        ab("left:0;top:150px;width:1080px;height:200px;background:linear-gradient(180deg,rgba(12,16,24,0),rgba(12,16,24,.7) 30%,rgba(12,16,24,.7) 80%,rgba(12,16,24,0))")
        + ab(f"left:60px;top:192px;width:960px;font-family:Anton;font-size:66px;line-height:1.05;color:{GOLD}", html.escape(l1))
        + ab(f"left:62px;top:278px;width:960px;font-family:'Barlow Condensed';font-weight:600;font-size:28px;letter-spacing:.12em;color:rgba(237,230,214,.85)", html.escape(l2)))


def cap_html(text, top=1186):
    return page(ab(f"left:60px;top:{top}px;width:960px;text-align:center;font-family:'Barlow Condensed';font-weight:600;font-size:54px;line-height:1.3;color:{CREAM}",
                   f'<span style="background:rgba(12,16,24,.82);padding:4px 18px;border-radius:10px;-webkit-box-decoration-break:clone;box-decoration-break:clone">{html.escape(text)}</span>'))


def pill_html():
    return page(ab("left:0;top:1650px;width:1080px;text-align:center",
                   f'<span style="display:inline-block;padding:16px 46px 14px;border-radius:52px;background:{GOLD};color:{NAVY};font-family:\'Barlow Condensed\';font-weight:800;font-size:46px;letter-spacing:.16em">SUBSCRIBE</span>'))


def shoot(jobs):
    (WORK / "jobs.json").write_text(json.dumps(jobs))
    js = WORK / "shoot.js"
    js.write_text("""const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const jobs=JSON.parse(fs.readFileSync(process.argv[2]));const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
for(const j of jobs){await p.goto('file://'+j.html,{waitUntil:'load'});await p.evaluate(()=>document.fonts.ready);
await p.waitForTimeout(150);await p.screenshot({path:j.out,omitBackground:!j.opaque,type:j.out.endsWith('.jpg')?'jpeg':'png',...(j.out.endsWith('.jpg')?{quality:93}:{})});}
await b.close();})();""")
    run(["node", str(js), str(WORK / "jobs.json")], cwd=str(WORK))


def build(key):
    S = SHORTS[key]; wd = WORK / key; wd.mkdir(parents=True, exist_ok=True)
    starts, t = [], 0.0
    for a0, a1 in S["audio"]: starts.append(t); t += a1 - a0
    sub_start = t; total = t + SUB_LEN
    assert abs(sum(b - a for a, b in S["edl"]) - sub_start) < 0.02
    assert 40 <= total <= 55, total
    jobs, ov = [], []

    def add(name, htm, t0, t1, opaque=False):
        f = wd / f"{name}.html"; f.write_text(htm); o = wd / f"{name}.png"
        jobs.append({"html": str(f), "out": str(o), "opaque": opaque}); ov.append((str(o), t0, t1))
    segs = []
    for (a0, a1), s0 in zip(S["audio"], starts):
        for b0, b1, txt in S["band2"]:
            lo, hi = max(a0, b0), min(a1, b1)
            if hi > lo: segs.append([s0 + lo - a0, s0 + hi - a0, txt])
    merged = []
    for s in sorted(segs):
        if merged and merged[-1][2] == s[2] and s[0] - merged[-1][1] < 0.05: merged[-1][1] = s[1]
        else: merged.append(s)
    for i, (t0, t1, txt) in enumerate(merged):
        add(f"band{i}", band_html(S["band1"], txt), max(t0, COVER_HOLD), min(t1, sub_start))
    caps = []
    for (a0, a1), s0 in zip(S["audio"], starts):
        for c0, c1, txt in srt_cues():
            if c0 >= a0 - 0.05 and c1 <= a1 + 0.3:
                caps.append((s0 + c0 - a0, min(s0 + c1 - a0, s0 + a1 - a0), txt))
    for i, (t0, t1, txt) in enumerate(caps):
        add(f"cap{i:02d}", cap_html(txt), max(t0, COVER_HOLD), min(t1, sub_start))
    caps.append((sub_start, total, "Subscribe to Era Mirror for the full story."))
    add("capsub", cap_html("Subscribe to Era Mirror for the full story.", 1770), sub_start + 0.05, total)
    cov = wd / "cover.html"; cov.write_text(cover_html(S["cover"]))
    jobs.append({"html": str(cov), "out": str(wd / "cover.png"), "opaque": True})
    jobs.append({"html": str(cov), "out": str(OUT / f"{S['out']}_cover.jpg"), "opaque": True})
    pill = wd / "pill.html"; pill.write_text(pill_html())
    jobs.append({"html": str(pill), "out": str(wd / "pill.png"), "opaque": False})
    shoot(jobs)
    # picture pieces: 4:3 centre window over a blurred copy of the same frame
    pieces = []
    for i, (f0, f1) in enumerate(S["edl"]):
        n = round((f1 - f0) * FPS); p = wd / f"p{i:02d}_{f0:.2f}_{f1:.2f}.mp4"; pieces.append(p)
        if p.exists(): continue
        fc = (f"[0:v]fps={FPS},split[a][b];[a]scale=3414:1920,crop=1080:1920,boxblur=36:2,eq=brightness=-0.32:saturation=0.5[bg];"
              f"[b]crop=1600:1080:160:0,scale=1080:729:flags=lanczos[fg];[bg][fg]overlay=0:{FY},format=yuv420p")
        run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{f0:.3f}", "-i", str(MASTER), "-filter_complex", fc, "-frames:v", str(n),
             "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", str(p)])
    # the subscribe tail: the cover (overlaid below) over a still of the last frame
    tail = wd / "tail.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(wd / "cover.png"), "-frames:v", str(round(SUB_LEN * FPS)), "-r", str(FPS),
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", str(tail)])
    lst = wd / "pieces.txt"; lst.write_text("".join(f"file '{p}'\n" for p in pieces + [tail]))
    base = wd / "base.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(base)])
    inputs = ["-i", str(base)]
    for o, _, _ in ov: inputs += ["-loop", "1", "-i", o]
    inputs += ["-loop", "1", "-i", str(wd / "cover.png"), "-loop", "1", "-i", str(wd / "pill.png")]
    fc, last = [], "0:v"
    for k, (o, t0, t1) in enumerate(ov, start=1):
        fc.append(f"[{last}][{k}:v]overlay=0:0:enable='between(t,{t0:.3f},{t1 - 0.001:.3f})'[v{k}]"); last = f"v{k}"
    ci, pi = len(ov) + 1, len(ov) + 2
    fc.append(f"[{last}][{ci}:v]overlay=0:0:enable='lt(t,{COVER_HOLD})'[vc]")
    pill_t = sub_start + 0.30
    fc.append(f"[{pi}:v]format=rgba,fade=in:st={pill_t:.3f}:d=0.25:alpha=1[pl];[vc][pl]overlay=0:0:enable='gte(t,{pill_t:.3f})',format=yuv420p[vout]")
    comp = wd / "comp.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(fc), "-map", "[vout]", "-t", f"{total:.3f}",
         "-r", str(FPS), "-c:v", "libx264", "-preset", "medium", "-crf", "12", str(comp)])
    # sound
    mix, sr = sf.read(str(MIX), always_2d=True)
    XF = 0.12; nx = int(XF * sr); outlen = int(round(total * sr)) + 1
    acc = np.zeros((outlen, 2))
    ramp = np.sin(np.linspace(0, np.pi / 2, nx))[:, None]
    for (a0, a1), s0 in list(zip(S["audio"], starts)) + [((END_MUSIC, END_MUSIC + SUB_LEN), sub_start)]:
        seg = mix[int(round((a0 - XF / 2) * sr)):int(round((a1 + XF / 2) * sr))].copy()
        seg[:nx] *= ramp; seg[-nx:] *= ramp[::-1]
        o = int(round((s0 - XF / 2) * sr)); lo = max(o, 0); seg = seg[lo - o:]
        hi = min(lo + len(seg), outlen); acc[lo:hi] += seg[:hi - lo]
    # subscribe line, sped up to fit SUB_LEN - 0.3 s (pitch kept), from sub_start + 0.08
    sl = wd / "subline.wav"; d = sf.info(str(SUBLINE)).duration
    tempo = max(1.0, d / (SUB_LEN - 0.35))
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(SUBLINE), "-af", f"atempo={tempo:.3f},aresample={sr}", "-ac", "2", str(sl)])
    line, _ = sf.read(str(sl), always_2d=True)
    ref = mix[int(186.5 * sr):int(192 * sr)]
    line *= np.sqrt(np.mean(ref ** 2)) / (np.sqrt(np.mean(line ** 2)) + 1e-9)   # match the film's narration level
    i0 = int(round((sub_start + 0.08) * sr)); n = min(len(line), outlen - i0); acc[i0:i0 + n] += line[:n]
    c48 = wd / "click48.wav"
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(CLICK), "-ar", str(sr), "-ac", "2", str(c48)])
    click, _ = sf.read(str(c48), always_2d=True)
    ci0 = int(round(pill_t * sr)); cl = click[: max(0, min(len(click), outlen - ci0))] * 0.3; acc[ci0:ci0 + len(cl)] += cl
    fi, fo = int(0.06 * sr), int(0.25 * sr)
    acc[:fi] *= np.linspace(0, 1, fi)[:, None]; acc[-fo:] *= np.linspace(1, 0, fo)[:, None]
    wav = wd / "audio.wav"; sf.write(str(wav), acc[: int(round(total * sr))], sr, subtype="PCM_24")
    r = run(["ffmpeg", "-hide_banner", "-i", str(wav), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"])
    m = json.loads(r.stderr[r.stderr.rindex("{"):])
    wn = wd / "audio_n.wav"
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-af",
         f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000",
         "-c:a", "pcm_s24le", str(wn)])
    abr = 128_000; vbr = int((8.9 * 8 * 1024 * 1024) / total - abr); pl = wd / "x264"
    for ps in (1, 2):
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(comp), "-c:v", "libx264", "-preset", "slow", "-b:v", str(vbr),
               "-maxrate", str(int(vbr * 1.6)), "-bufsize", str(int(vbr * 2)), "-pix_fmt", "yuv420p", "-pass", str(ps), "-passlogfile", str(pl)]
        if ps == 1: run(cmd + ["-an", "-f", "null", "/dev/null"])
        else: vid = wd / "v.mp4"; run(cmd + ["-an", str(vid)])
    final = OUT / f"{S['out']}.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(vid), "-i", str(wn), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
         "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", str(final)])
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(final), "-frames:v", "1", "-q:v", "2", str(OUT / f"{S['out']}_coverframe.jpg")])
    info = dict(file=final.name, seconds=round(total, 2), mb=round(final.stat().st_size / 2**20, 2), video_kbps=vbr // 1000,
                captions=len(caps), bands=merged, sub_start=round(sub_start, 2), subscribe_tempo=round(tempo, 3))
    (wd / "info.json").write_text(json.dumps(info, indent=1))
    print(json.dumps(info))


if __name__ == "__main__":
    WORK.mkdir(parents=True, exist_ok=True)
    for k in (sys.argv[1:] or ["a", "b"]): build(k)
