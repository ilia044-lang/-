#!/usr/bin/env python3
"""Boston 1773 Short (1080x1920, 30 fps) from the management-channel brief. Real public-domain prints only,
code-drawn type and two ink graphics. Usage: gen_boston.py  -> hf_bt/ (HyperFrames project) + audio stems."""
import json, html, wave, array, subprocess, shutil, os, re
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent
HF = ROOT / "hf_bt"
esc = html.escape
INK, PARCH, AMBER, RED, SLATE, STEEL, NIGHT = "#0E0F12", "#E8DCC2", "#C8893B", "#8C2F1F", "#3B4A54", "#8FB3D9", "#0B0F14"
SR = 24000
LEAD, GAP, SIL = 0.10, 0.20, 0.70
lines = json.load(open(ROOT / "script/shorts.json"))["scenes"][0]["lines"]

def mono(p):
    with wave.open(str(p)) as w: a = array.array("h"); a.frombytes(w.readframes(w.getnframes())); return a
def wd(p):
    with wave.open(str(p)) as w: return w.getnframes() / w.getframerate()
T, t = [], LEAD
for i, ln in enumerate(lines, 1):
    d = wd(ROOT / f"assets/audio/vo_en/bt_{i:02d}.wav")
    T.append((t, t + d)); t += d + GAP
    if i == 5: t += SIL
TOTAL = t - GAP + 0.6
L = lambda i: T[i - 1][0]
E = lambda i: T[i - 1][1]
SIL_T = E(5) + GAP  # the one real silence (water only)

IMG = {}
for slug in ("currier_1846_pic", "cooper_1789_pic", "revere_1768_pic", "east_india_house_pic"):
    p = ROOT / f"assets/images/{slug}.jpg"
    if p.exists(): IMG[slug] = Image.open(p).size

h, js, z = [], [], [0]
def r(x): return f"{x:.3f}"

def place(slug, cx, cy, zoom=1.0, filt=""):
    W, H = IMG[slug]
    s = max(1080 / W, 1920 / H) * zoom
    w, hh = W * s, H * s
    left = min(0, max(1080 - w, 540 - cx * w)); top = min(0, max(1920 - hh, 960 - cy * hh))
    return f'<img src="assets/img/{slug}.jpg" alt="" style="position:absolute;left:{left:.0f}px;top:{top:.0f}px;width:{w:.0f}px;height:{hh:.0f}px;{filt}">'

BAND = ('<div style="position:absolute;left:0;top:0;width:1080px;height:760px;background:linear-gradient(180deg,rgba(14,15,18,.80) 0%,rgba(14,15,18,.55) 55%,rgba(14,15,18,0) 100%)"></div>'
        '<div style="position:absolute;left:0;top:1060px;width:1080px;height:520px;background:linear-gradient(180deg,rgba(14,15,18,0) 0%,rgba(14,15,18,.62) 35%,rgba(14,15,18,.62) 70%,rgba(14,15,18,0) 100%)"></div>')
PARCH_SPANS = []
def etched(slug, cx, cy, zoom=1.0, op=0.20):
    """a real print, greyed and faint, printed into the parchment"""
    return (f'<div style="position:absolute;left:0;top:0;width:1080px;height:1920px;background:{PARCH}"></div>'
            f'<div style="position:absolute;inset:0;opacity:{op};mix-blend-mode:multiply">{place(slug, cx, cy, zoom, "filter:grayscale(1) contrast(1.15)")}</div>')
def shot(t0, t1, inner, move=None, cut=True, band=True):
    """move = (from_scale, to_scale, dx_from, dx_to, delay) on the image layer; hard cut in, held under the next shot."""
    t0, t1 = round(t0 * 30) / 30, round(t1 * 30) / 30
    z[0] += 1; sid = f"sh{z[0]}"
    h.append(f'<div class="clip" id="{sid}" data-start="{r(t0)}" data-duration="{r(t1 - t0 + 0.04)}" data-track-index="{z[0]}" style="position:absolute;left:0;top:0;width:1080px;height:1920px;overflow:hidden;z-index:{z[0]}"><div id="{sid}-img" style="position:absolute;left:0;top:0;width:1080px;height:1920px">{inner[0]}</div>{BAND if band else ""}{inner[1]}</div>')
    if not band: PARCH_SPANS.append((t0, t1))
    if move:
        s0, s1, x0, x1, dl = move
        js.append(f'tl.fromTo("#{sid}-img",{{scale:{s0},x:{x0}}},{{scale:{s1},x:{x1},duration:{r(max(0.3, t1 - t0 - dl))},ease:"sine.inOut"}},{r(t0 + dl)});')
    return sid

def label(text, y, color=PARCH, size=34, font="'IBM Plex Sans'", weight=600, extra=""):
    return f'<div style="position:absolute;left:90px;top:{y}px;width:840px;font-family:{font};font-weight:{weight};font-size:{size}px;letter-spacing:.08em;color:{color};text-shadow:0 2px 14px rgba(0,0,0,.85);{extra}">{text}</div>'

def caslon(text, y, size=92, color=PARCH, idd=""):
    return f'<div {idd} style="position:absolute;left:90px;top:{y}px;width:900px;font-family:\'Libre Caslon Display\',serif;font-size:{size}px;line-height:1.02;color:{color};text-shadow:0 4px 24px rgba(0,0,0,.9)">{text}</div>'

def amber(s):  # numbers in amber, everything else cream
    return re.sub(r"\b((?:\d[\d,\.]*|forty-five|three|ten)(?:\s(?:tons|pence|percent))?)\b", lambda m: f'<span style="color:{AMBER}">{m.group(1)}</span>', esc(s, quote=False))

# ---------------------------------------------------------------- shots
cur = "currier_1846_pic"
# 1 + 13: tight on a floating chest (lower right of the print, away from the disguised figures)
S1 = (0.865, 0.84, 3.0)
mid1 = L(1) + 1.05
shot(0, mid1, (place(cur, *S1), caslon("THIS TEA GOT<br>CHEAPER.", 300)), move=(1.0, 1.015, 0, 0, 0))
shot(mid1, L(2) - 0.15, (place(cur, 0.36, 0.80, 1.3), caslon("THIS TEA GOT<br>CHEAPER.", 300) + caslon("THEY DUMPED<br>IT ANYWAY.", 520)), move=(1.03, 1.0, 0, 0, 0))
js.append(f'tl.fromTo("#sh2-img",{{scale:1.03}},{{scale:1.0,duration:0.27,ease:"power2.out"}},{r(mid1)});')
# 3 Boston (after Revere, 1768), drift right to left; J-cut water starts under shot 2
s3a = L(2) - 0.15; s3b = L(2) + (E(2) - L(2)) * 0.45
shot(s3a, s3b, (place("revere_1768_pic", 0.45, 0.45, 1.1), label("BOSTON · 16 DEC 1773", 250, PARCH, 36) + label("After Paul Revere, 1768 · Leventhal Map Center, BPL · CC BY 2.0", 1440, "rgba(232,220,194,.5)", 18, extra="letter-spacing:.02em")), move=(1.03, 1.03, 20, -20, 0))
# 4 Cooper 1789: static 1 s then 4% pull out
if "cooper_1789_pic" in IMG:
    # full frame on the men tipping chests over the rail (plain upscale of the LOC print)
    shot(s3b, L(3) - 0.1, (place("cooper_1789_pic", 0.70, 0.62, 1.0), ""), move=(1.04, 1.0, 0, 0, 1.0))
else:
    shot(s3b, L(3) - 0.1, (place(cur, 0.80, 0.68, 1.35), ""), move=(1.04, 1.0, 0, 0, 1.0))
# 5 Tea Act, typeset from the statute's title (text reset, not a scan)
s5b = L(3) + (E(3) - L(3)) * 0.5
act = (etched("east_india_house_pic", 0.42, 0.5, 1.0, 0.22) +
       f'<div style="position:absolute;left:150px;top:400px;width:780px;height:760px;background:radial-gradient(ellipse at 50% 50%,rgba(232,220,194,.92) 45%,rgba(232,220,194,0) 72%)"></div>'
       f'<div style="position:absolute;left:110px;top:430px;width:860px;font-family:\'Libre Caslon Display\',serif;color:#2a2219;text-align:center">'
       f'<div style="font-size:40px;letter-spacing:.12em">ANNO DECIMO TERTIO</div><div style="font-size:34px;margin:10px 0 36px">GEORGII III. REGIS.</div>'
       f'<div style="font-size:30px;letter-spacing:.1em">CAP. XLIV.</div><div style="height:2px;background:#2a2219;margin:26px 120px"></div>'
       f'<div style="font-size:48px;line-height:1.2">An Act to allow a drawback of the duties of customs on the exportation of tea to any of His Majesty\'s colonies or plantations in America…</div></div>')
shot(L(3) - 0.1, s5b, (act, label("TEA ACT · 10 MAY 1773", 250, RED, 36) + label("Title of 13 Geo. III c. 44, reset in type", 1440, "rgba(14,15,18,.55)", 20, extra="text-shadow:none;letter-spacing:.02em")), move=(1.0, 1.05, 0, 0, 0), band=False)
# 6 East India House: static, 2% push in the last second
shot(s5b, L(4) - 0.1, (place("east_india_house_pic", 0.42, 0.5, 1.0), label("EAST INDIA COMPANY · 1772 CRISIS", 250, "#e8b8a8", 36, extra=f"background:{RED};padding:8px 14px;width:auto;display:inline-block;color:{PARCH}") + label("East India House, London · engraving, 1802 · Yale Center for British Art · CC0", 1440, "rgba(232,220,194,.55)", 18, extra="letter-spacing:.02em")), move=(1.0, 1.02, 0, 0, max(0.2, L(4) - s5b - 1.1)))
# 7 ink graphic: two price lines, no prices
g = (f'<div style="position:absolute;left:0;top:0;width:1080px;height:1920px;background:{PARCH}"></div>'
     f'<svg style="position:absolute;left:0;top:0" width="1080" height="1920">'
     f'<path id="ink1" d="M 120 640 C 400 630, 700 650, 960 640" stroke="#2a2219" stroke-width="6" fill="none" stroke-dasharray="900" stroke-dashoffset="900"/>'
     f'<path id="ink2" d="M 120 900 C 400 905, 700 895, 960 900" stroke="#2a2219" stroke-width="6" fill="none" stroke-dasharray="900" stroke-dashoffset="900"/>'
     f'<path id="ink3" d="M 900 670 L 900 860 M 880 835 L 900 870 L 920 835" stroke="{AMBER}" stroke-width="6" fill="none"/></svg>'
     f'<div style="position:absolute;left:120px;top:570px;font-family:\'IBM Plex Sans\';font-weight:600;font-size:34px;letter-spacing:.06em;color:#2a2219">SMUGGLED DUTCH TEA</div>'
     f'<div style="position:absolute;left:120px;top:930px;width:700px;font-family:\'IBM Plex Sans\';font-weight:600;font-size:34px;letter-spacing:.06em;color:#2a2219">COMPANY TEA AFTER THE TEA ACT</div>'
     f'<div id="ink4" style="position:absolute;left:520px;top:735px;font-family:\'Libre Caslon Display\';font-size:64px;color:{AMBER}">CHEAPER</div>')
CH = L(5) - 0.1 - 3.1  # chart start: ~3.1 s hold, lands just before "and undercut the smugglers"
shot(L(4) - 0.1, CH, (place("revere_1768_pic", 0.80, 0.88, 2.2), ""), move=(1.0, 1.04, 0, -30, 0))
shot(CH, L(5) - 0.1, (g, ""), None, band=False)
js.append(f'tl.to("#ink1",{{strokeDashoffset:0,duration:0.5,ease:"power1.inOut"}},{r(CH + 0.1)});tl.to("#ink2",{{strokeDashoffset:0,duration:0.5,ease:"power1.inOut"}},{r(CH + 0.4)});tl.fromTo("#ink3,#ink4",{{opacity:0}},{{opacity:1,duration:0.25}},{r(CH + 0.9)});')
# 8 "3d" card over the duty idea (background: the reset Act, desaturated)
s8b = L(5) + (E(5) - L(5)) * 0.55
card = (etched("cooper_1789_pic", 0.62, 0.62, 1.0, 0.20) +
        f'<div style="position:absolute;left:140px;top:460px;width:800px;height:520px;background:radial-gradient(ellipse at 50% 50%,rgba(232,220,194,.9) 40%,rgba(232,220,194,0) 72%)"></div>'
        f'<div style="position:absolute;left:0;top:520px;width:1080px;text-align:center;font-family:\'Libre Caslon Display\';font-size:220px;color:{AMBER}">3d</div>'
        f'<div style="position:absolute;left:0;top:800px;width:1080px;text-align:center;font-family:\'IBM Plex Sans\';font-weight:600;font-size:44px;color:#2a2219">per pound · a tax set in London</div>')
shot(L(5) - 0.1, s8b, (card, ""), move=(1.0, 1.02, 0, 0, 0), band=False)
# 9 crowd at the wharf: 5% pull out, picture held still through the silence
shot(s8b, L(6) - 0.1, (place(cur, 0.17, 0.78, 1.5), ""), move=(1.05, 1.0, 0, 0, 0))
# 10 Boston wharves (Revere), drift left to right
shot(L(6) - 0.1, L(7) - 0.13, (place("revere_1768_pic", 0.30, 0.55, 1.4), label("MOST TEA HERE WAS SMUGGLED", 250, PARCH, 36)), move=(1.03, 1.03, -20, 20, 0))
# 11/12 dip to black (4 frames), split: 1773 above, 2025 typed below
dip = L(7) - 0.13
z[0] += 1
h.append(f'<div class="clip" data-start="{r(dip)}" data-duration="{r(0.134)}" data-track-index="{z[0]}" style="position:absolute;inset:0;background:{NIGHT};z-index:{z[0]}"></div>')
top = (f'<div style="position:absolute;left:0;top:0;width:1080px;height:960px;overflow:hidden">{place("east_india_house_pic", 0.42, 0.45, 0.62, "filter:saturate(.8)")}</div>'
       f'<div style="position:absolute;left:0;top:960px;width:1080px;height:960px;background:{NIGHT}"></div>')
typed = ["AUG 2025", "U.S. GOVERNMENT TAKES", "~10% OF INTEL"]
spans = "".join(f'<div id="ty{k}" style="font-family:\'IBM Plex Mono\';font-weight:600;font-size:44px;color:{STEEL};height:52px;white-space:pre"></div>' for k in range(3))
over = (f'<div style="position:absolute;left:90px;top:200px;font-family:\'Libre Caslon Display\';font-size:110px;line-height:1;color:{RED};background:{PARCH};padding:10px 22px 4px">1773</div>'
        f'<div style="position:absolute;left:90px;top:975px;font-family:\'IBM Plex Mono\';font-weight:600;font-size:30px;color:{STEEL};opacity:.7">2025</div>'
        f'<div style="position:absolute;left:90px;top:1015px">{spans}</div>')
shot(dip + 0.134, L(8) - 0.1, (top, over), None)
tt = L(7) + 3.2
for k, s in enumerate(typed):
    js.append(f'(function(){{var el=document.getElementById("ty{k}"),s={json.dumps(s)},o={{n:0}};tl.fromTo(o,{{n:0}},{{n:s.length,duration:{len(s) / 3.5 / 30 * 1:.3f},ease:"none",onUpdate:function(){{el.textContent=s.slice(0,Math.round(o.n));}}}},{r(tt + k * 1.1)});}})();')
# 13 back to shot 1 crop (loop) + subscribe pill at the very end
end_inner = caslon("", 300)
pill = (f'<div id="pill" style="position:absolute;left:90px;top:1420px;padding:12px 26px;border-radius:40px;background:{PARCH};color:{INK};font-family:\'IBM Plex Sans\';font-weight:600;font-size:34px;letter-spacing:.06em;opacity:0">SUBSCRIBE</div>')
shot(L(8) - 0.1, TOTAL, (place(cur, *S1), pill), move=(1.0, 1.015, 0, 0, 0))
js.append(f'tl.fromTo("#pill",{{opacity:0}},{{opacity:1,duration:0.25}},{r(L(9))});')

# ---------------------------------------------------------------- captions (break only at a sentence or clause end; hard cut)
CAP = {
    2: ["Boston, December sixteenth, 1773.", "About forty-five tons of tea went into the harbor."],
    3: ["That May, London had passed the Tea Act.", "The East India Company was in trouble,", "with warehouses full of tea nobody bought."],
    4: ["So Parliament gave it a break.", "Its tea could sail straight to America", "and undercut the smugglers."],
    5: ["Then why riot?", "The cheap tea still carried a tax,", "three pence a pound.", "Buy it, and you've accepted their right to tax you."],
    6: ["And the Boston merchants who sold smuggled Dutch tea", "were about to lose their business."],
    7: ["A giant company in trouble,", "and a government propping it up.", "In 2025, Washington bought nearly ten percent of Intel,", "and the argument came right back."],
    8: ["Was it ever about the price?"],
    9: ["Subscribe for more history."],
}
FPS = 30
fr = lambda x: round(x * FPS) / FPS
def pauses(i):
    """mid-points of the quiet stretches (>=90 ms) inside a VO line, in seconds from its start"""
    a = mono(ROOT / f"assets/audio/vo_en/bt_{i:02d}.wav"); win = int(SR * 0.01); out_, run = [], 0
    for k in range(0, len(a) - win, win):
        e = max(abs(v) for v in a[k:k + win])
        if e < 600: run += 1
        else:
            if run >= 9: out_.append((k / SR) - run * 0.005)
            run = 0
    return out_
cues = []
for i in range(2, len(lines) + 1):
    cs = CAP[i]; assert " ".join(cs) == lines[i - 1], (i, lines[i - 1])
    t0, t1 = T[i - 1]; tot = sum(len(c) for c in cs); ps = pauses(i); acc = 0; b = [t0]
    for c in cs[:-1]:
        acc += len(c) + 1; est = t0 + (t1 - t0) * acc / (tot + len(cs) - 1)
        near = [t0 + p for p in ps if abs(t0 + p - est) < 0.6]
        b.append(min(near, key=lambda x: abs(x - est)) if near else est)
    b.append(t1)
    for k, c in enumerate(cs): cues.append([b[k], b[k + 1], c])
for k in range(len(cues) - 1):  # hold each caption until the next one, unless the gap is the silence or longer
    if cues[k + 1][0] - cues[k][1] < 0.5: cues[k][1] = cues[k + 1][0]
edges = sorted({fr(x) for sp in PARCH_SPANS for x in sp})
pieces = []
for a, b_, c in cues:  # a caption that runs across a parchment/print cut changes colour exactly on that cut
    a, b_ = fr(a), fr(b_); cuts = [a] + [e for e in edges if a < e < b_] + [b_]
    pieces += [(cuts[k], cuts[k + 1], c) for k in range(len(cuts) - 1)]
for a, b_, c in pieces:
    z[0] += 1
    onp = any(fr(x) <= (a + b_) / 2 < fr(y) for x, y in PARCH_SPANS)
    col, sh = ("#1f1a14", "none") if onp else (PARCH, "0 3px 18px rgba(0,0,0,.95),0 0 4px rgba(0,0,0,.9)")
    h.append(f'<div class="clip" data-start="{r(a)}" data-duration="{r(b_ - a)}" data-track-index="{z[0]}" style="position:absolute;left:90px;top:1180px;width:840px;z-index:900;font-family:\'IBM Plex Sans\';font-weight:600;font-size:54px;line-height:1.18;color:{col};text-shadow:{sh}">{amber(c)}</div>')
json.dump([[round(a, 3), round(b_, 3), c] for a, b_, c in cues], open(ROOT / "build/captions.json", "w"), indent=0)

# grain + vignette + mark
noise = ROOT / "hf_bt/assets/img/grain.png"
HF.mkdir(exist_ok=True); (HF / "assets/img").mkdir(parents=True, exist_ok=True); (HF / "assets/audio").mkdir(parents=True, exist_ok=True)
import random
random.seed(7)
gi = Image.new("L", (256, 256)); gi.putdata([random.randint(0, 255) for _ in range(256 * 256)]); gi.save(noise)
glob_over = (f'<div id="grain" style="position:absolute;left:-40px;top:-40px;width:1160px;height:2000px;background:url(assets/img/grain.png);opacity:.035;mix-blend-mode:overlay;z-index:950"></div>'
             f'<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 45%,rgba(0,0,0,0) 60%,rgba(0,0,0,.10) 100%);z-index:951"></div>'
             f'<div style="position:absolute;left:30px;top:190px;font-family:\'IBM Plex Sans\';font-weight:600;font-size:30px;letter-spacing:.14em;color:{PARCH};opacity:.45;z-index:952">ERA MIRROR</div>')
js.append(f'tl.to("#grain",{{x:37,y:-23,duration:{r(TOTAL)},ease:"steps({int(TOTAL * 15)})"}},0);')

for slug in IMG:
    shutil.copy(ROOT / f"assets/images/{slug}.jpg", HF / f"assets/img/{slug}.jpg")
if (HF / "lib").exists(): shutil.rmtree(HF / "lib")
shutil.copytree(ROOT.parent / "third-general/hf/lib", HF / "lib")
for f in ("hyperframes.json", "package.json", "meta.json"): shutil.copy(ROOT.parent / "flag-1991/hf" / f, HF / f)

# ---------------------------------------------------------------- audio stems
buf = array.array("h", bytes(2 * int(TOTAL * SR) + 2))
for i in range(1, len(lines) + 1):
    a = mono(ROOT / f"assets/audio/vo_en/bt_{i:02d}.wav"); i0 = int(T[i - 1][0] * SR)
    for k in range(min(len(a), len(buf) - i0)): buf[i0 + k] = a[k]
tmp = HF / "assets/audio/vo_raw.wav"
with wave.open(str(tmp), "w") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(buf.tobytes())
FX = ROOT / "assets/audio/sfx"
cello_out, cello_back = E(5) + 0.02, SIL_T + 0.3
note_t = L(7) + 1.0
filt = (f"[1:a]atrim=0:{TOTAL:.2f},loudnorm=I=-30:TP=-6,afade=t=in:st=0:d=0.3[wa];"
        f"[2:a]atrim=0:{TOTAL:.2f},asetpts=PTS-STARTPTS,volume='if(lt(t,{L(3) - 0.2:.2f}),0,if(lt(t,{cello_out:.2f}),1,if(lt(t,{cello_back:.2f}),0,if(lt(t,{dip:.2f}),1,0))))':eval=frame,loudnorm=I=-26:TP=-6,adelay=0|0[ce];"
        f"[3:a]adelay={int(note_t * 1000)}|{int(note_t * 1000)},volume=0.5[no];"
        f"[4:a]adelay={int(1.05 * 1000)}|{int(1.05 * 1000)},volume=0.6[sp];"
        f"[5:a]adelay={int((s3b + 0.8) * 1000)}|{int((s3b + 0.8) * 1000)},pan=stereo|c0=0.9*c0|c1=0.4*c1,volume=0.55[c1];"
        f"[5:a]adelay={int((s3b + 2.1) * 1000)}|{int((s3b + 2.1) * 1000)},pan=stereo|c0=0.4*c0|c1=0.9*c1,volume=0.55[c2];"
        f"[5:a]adelay=0|0,volume=0.5[c0];"
        f"[0:a]loudnorm=I=-15:TP=-2,aformat=channel_layouts=stereo[vo];"
        f"[vo][wa][ce][no][sp][c0][c1][c2]amix=inputs=8:normalize=0:duration=first,loudnorm=I=-14:TP=-1:LRA=9[o]")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp), "-stream_loop", "-1", "-i", str(FX / "water.wav"), "-stream_loop", "-1", "-i", str(FX / "cello.wav"),
                "-i", str(FX / "cello_note.wav"), "-i", str(FX / "splash.wav"), "-i", str(FX / "crate.wav"),
                "-filter_complex", filt, "-map", "[o]", "-t", f"{TOTAL:.2f}", "-ar", "48000", "-ac", "2", str(HF / "assets/audio/mix.wav")], check=True)
tmp.unlink()

body = "\n".join(h)
(HF / "index.html").write_text(f"""<!doctype html>
<html lang="en"><head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<script src="lib/gsap.min.js"></script>
<style>* {{ margin:0; padding:0; box-sizing:border-box; }} html, body {{ width:1080px; height:1920px; overflow:hidden; background:{INK}; }}</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{r(TOTAL)}" data-width="1080" data-height="1920" style="position:absolute;inset:0;overflow:hidden;background:{INK}">
{body}
{glob_over}
<audio id="mix" class="clip" src="assets/audio/mix.wav" data-start="0" data-duration="{r(TOTAL)}" data-track-index="400" data-volume="1"></audio>
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
window.__timelines["main"] = tl;
</script>
</body></html>
""", encoding="utf-8")
json.dump({"total": TOTAL, "lines": T, "silence_at": SIL_T}, open(ROOT / "build/timeline.json", "w"), indent=1)
print(f"bt {TOTAL:.1f}s · silence at {SIL_T:.1f}s · cooper={'cooper_1789_pic' in IMG}")
