#!/usr/bin/env python3
"""Vertical Shorts (1080x1920), built from scratch rather than cropped from the long film.
Words stay inside the platform-safe band (168-1330 px). Usage: gen_short.py [s1|s2]"""
import json, html, sys, wave, shutil, subprocess, array, tempfile, os
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
AMBER, CYAN, RED, INK, GROUND = "#e6a94e", "#56c8f5", "#ff4b3a", "#f3efe6", "#0a0b0e"
ERA = {"a": AMBER, "c": CYAN, "n": INK}
esc = html.escape
VO = ROOT / "assets/audio/vo_en"
GAP, LEAD, TAIL = 0.22, 0.12, 1.4

PL = {"WHITE HOUSE": (38.8977, -77.0365), "CAPITOL": (38.8899, -77.0091), "NATIONAL AIRPORT": (38.8512, -77.0402), "ANDREWS AFB": (38.8108, -76.8670)}
SEVEN = [{"lat": 38.795 + 0.01 * i, "lon": -76.85 + 0.012 * (i % 3), "t": 0.2 + 0.25 * i} for i in range(7)]
SHORTS = {
    "ua": {
        "title": "Radar over the White House",
        "hook_text": ("JULY 1952", "RADAR OVER THE WHITE HOUSE"), "hook_size": 92, "hook_dur": 2.4,
        "beats": [
            ("ua_01", "", {"v": "radar", "era": "a", "tag": "WASHINGTON · RECONSTRUCTION", "miles": 8, "blips": [{"lat": 38.8977, "lon": -77.0365, "t": 0.5}, {"lat": 38.905, "lon": -77.02, "t": 1.0, "to": (38.893, -77.03, 3)}]}),
            ("ua_02", "", {"v": "radar", "era": "a", "tag": "19 JULY 1952 · 11:40 PM", "miles": 20, "blips": SEVEN[:5] + [dict(SEVEN[5], to=(39.10, -76.30, 1.2), out=4.6), dict(SEVEN[6], to=(38.40, -76.40, 1.2), out=4.7)], "labels": ("NATIONAL AIRPORT", "ANDREWS AFB")}),
            ("ua_03", "", {"v": "radar", "era": "a", "tag": "RESTRICTED AIRSPACE", "miles": 6, "blips": [{"lat": 38.91, "lon": -77.06, "t": 0.2, "to": (38.893, -77.03, 2.5)}, {"lat": 38.87, "lon": -76.99, "t": 0.5, "to": (38.889, -77.012, 2.5)}]}),
            ("ua_04", "", {"v": "photo", "slug": "f94_night", "era": "a", "tag": "INTERCEPTORS", "name": "LOCKHEED F-94 STARFIRE", "cred": "U.S. Air Force · Public domain"}),
            ("ua_05", "", {"v": "film", "start": 40, "era": "a", "tag": "MAJ. GEN. JOHN SAMFORD · 1952", "cred": "U.S. Air Force film · National Archives · Public domain"}),
            ("ua_06", "", {"v": "photo", "slug": "ruppelt", "era": "a", "tag": "PROJECT BLUE BOOK", "name": "CAPT. EDWARD RUPPELT, 1953", "note": "HIS BOOK, 1956: “STILL UNKNOWNS”", "cred": "Wikimedia Commons · Public domain"}),
            ("ua_07", "", {"v": "paper", "era": "c", "tag": "11 DECEMBER 2026", "head": "WAR.GOV/UFO · RELEASE 09", "lines": ["58 files on Washington, 1952", "Status: unresolved", "Open to anyone"]}),
        ],
    },
    "ub": {
        "title": "No cab fare",
        "hook_text": ("THE UFO INVESTIGATOR", "WHO GOT NO CAB FARE"), "hook_size": 92, "hook_dur": 2.4,
        "beats": [
            ("ub_01", "", {"v": "photo", "slug": "ruppelt", "era": "a", "tag": "JULY 1952", "name": "CAPT. EDWARD J. RUPPELT", "cred": "Wikimedia Commons · Public domain"}),
            ("ub_02", "", {"v": "radar", "era": "a", "tag": "WASHINGTON · RECONSTRUCTION", "miles": 8, "blips": [{"lat": 38.8977, "lon": -77.0365, "t": 0.3}, {"lat": 38.905, "lon": -77.02, "t": 0.7, "to": (38.893, -77.03, 3)}]}),
            ("ub_03", "", {"v": "paper", "era": "a", "tag": "MONDAY, 21 JULY 1952", "head": "THE HEADLINE HE READ, AS HE QUOTED IT", "lines": ["INTERCEPTORS CHASE FLYING", "SAUCERS OVER WASHINGTON, D.C."]}),
            ("ub_04", "", {"v": "paper", "era": "a", "tag": "HIS REQUESTS", "head": "PENTAGON · 21 JULY 1952", "lines": ["Staff car: denied", "Rental car: denied", "Advice: take the bus"]}),
            ("ub_05", "", {"v": "bigtext", "big": "5:01", "sub": "PM · HE GIVES UP", "era": "a", "tag": "THE FINANCE OFFICE CLOSED AT 5", "size": 300}),
            ("ub_06", "", {"v": "paper", "era": "a", "tag": "EDWARD RUPPELT, 1956", "head": "THE REPORT ON UNIDENTIFIED FLYING OBJECTS", "lines": ["“If saucers were buzzing", "Pennsylvania Avenue in formation", "I couldn't care less.”"]}),
            ("ub_07", "", {"v": "paper", "era": "c", "tag": "11 DECEMBER 2026", "head": "WAR.GOV/UFO · RELEASE 09", "lines": ["58 files on Washington, 1952", "Full story: on the channel"]}),
        ],
    },
}

CSS = f"""
#root {{ position:absolute; inset:0; background:{GROUND}; overflow:hidden; font-family:'IBM Plex Mono',monospace; color:{INK}; }}
.shot, .in {{ position:absolute; left:0; top:0; width:1080px; height:1920px; overflow:hidden; }}
.fill {{ position:absolute; left:0; top:0; width:1080px; height:1920px; background:radial-gradient(ellipse at 30% 20%, #22252e 0%, #111318 40%, {GROUND} 80%); }}
.cv {{ position:absolute; left:0; top:0; width:1080px; height:1920px; }}
.shade {{ position:absolute; left:0; top:0; width:1080px; height:1920px; background:linear-gradient(180deg, rgba(10,11,14,.55) 0%, rgba(10,11,14,0) 22%, rgba(10,11,14,0) 50%, rgba(10,11,14,.72) 68%, rgba(10,11,14,.94) 100%); }}
.pbg {{ position:absolute; left:-200px; top:-100px; width:1480px; height:2120px; object-fit:cover; }}
.pcard {{ position:absolute; box-shadow:0 40px 90px rgba(0,0,0,.7), 0 0 0 10px #efe8d8; background:#111; }}
.pcard img {{ display:block; width:100%; height:100%; object-fit:cover; }}
.tag {{ position:absolute; left:64px; top:196px; font-size:30px; font-weight:700; letter-spacing:.12em; padding:10px 16px 9px; border-left:6px solid currentColor; background:rgba(10,11,14,.78); }}
.recon {{ position:absolute; left:64px; top:262px; font-size:28px; font-weight:700; letter-spacing:.14em; padding:6px 12px; color:rgba(243,239,230,.85); background:rgba(10,11,14,.7); }}
.cap {{ position:absolute; left:64px; top:1090px; width:952px; font-family:'Playfair Display',serif; font-weight:700; font-size:88px; line-height:1.08; text-align:center; text-shadow:0 4px 24px rgba(0,0,0,.95), 0 0 6px rgba(0,0,0,.9); }}
.cap .w {{ display:inline-block; white-space:pre; }}
.hook {{ position:absolute; left:64px; top:560px; width:952px; text-align:center; font-family:'Playfair Display',serif; font-weight:700; line-height:1.0; }}
.name {{ position:absolute; left:64px; width:952px; text-align:center; font-size:30px; font-weight:700; letter-spacing:.1em; }}
.paper {{ position:absolute; left:90px; top:330px; width:900px; background:#ece3cf; color:#1c1a16; box-shadow:0 50px 110px rgba(0,0,0,.7); padding:56px 60px; font-size:40px; line-height:1.45; }}
.paper .ph {{ font-size:28px; letter-spacing:.1em; color:#5a5346; border-bottom:2px solid #5a5346; padding-bottom:14px; margin-bottom:26px; font-weight:700; }}
.paper .pl {{ margin-bottom:18px; font-weight:700; }}
.cred {{ position:absolute; left:64px; top:1846px; width:952px; text-align:center; font-size:20px; color:rgba(243,239,230,.55); letter-spacing:.04em; }}
.bar {{ position:absolute; left:0; top:1880px; width:1080px; height:40px; }}
"""

def wav_dur(p):
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()

def groups(text, n=3):
    ws = text.split(" ")
    out, cur = [], []
    for w in ws:
        cur.append(w)
        if len(cur) >= n or w[-1] in ".?!,":
            if len(cur) >= 2 or w[-1] in ".?!":
                out.append(" ".join(cur)); cur = []
    if cur:
        out.append(" ".join(cur))
    return out

def build(key):
    S = SHORTS[key]
    _txt = {s['id']: s['lines'] for s in json.load(open(ROOT / 'script/shorts.json'))['scenes']}[key]
    S['beats'] = [(w, t or _txt[n], v) for n, (w, t, v) in enumerate(S['beats'])]
    hf = ROOT / f"hf_{key}"
    (hf / "compositions").mkdir(parents=True, exist_ok=True); (hf / "assets/audio").mkdir(parents=True, exist_ok=True)
    if (hf / "lib").exists(): shutil.rmtree(hf / "lib")
    shutil.copytree(ROOT.parent / "third-general/hf/lib", hf / "lib")
    if not (hf / "assets/img").exists(): os.symlink(ROOT / "hf/assets/img", hf / "assets/img")
    for f in ("hyperframes.json", "package.json", "meta.json"): shutil.copy(ROOT.parent / "flag-1991/hf" / f, hf / f)
    if not (hf / "assets/vid").exists() and (ROOT / "hf/assets/vid").exists(): os.symlink(ROOT / "hf/assets/vid", hf / "assets/vid")
    (hf / "compositions").mkdir(parents=True, exist_ok=True)
    (hf / "assets/audio").mkdir(parents=True, exist_ok=True)
    # timing
    t, T = LEAD, []
    for wid, text, vis in S["beats"]:
        p = VO / f"{wid}.wav"
        d = wav_dur(p) if p.exists() else max(0.7, len(text) / 15.5)
        T.append((t, t + d)); t += d + GAP
    total = t - GAP + TAIL
    h, js, z = [], [], [1]
    def clip(t0, t1, inner, fade=0.2):
        z[0] += 1; cid = f"{key}-c{z[0]}"
        t1 = min(total, t1 + 0.25)
        h.append(f'<div id="{cid}" class="clip shot" data-start="{t0:.3f}" data-duration="{t1 - t0:.3f}" data-track-index="{z[0]}" style="z-index:{z[0]}"><div class="in" id="{cid}-in">{inner}</div></div>')
        if fade and t0 > 0.05:
            js.append(f'tl.fromTo("#{cid}-in",{{opacity:0}},{{opacity:1,duration:{fade},ease:"power2.out"}},{t0:.3f});')
        return cid
    # visual shots: a beat with vis=None keeps the previous visual
    i = 0
    while i < len(S["beats"]):
        wid, text, vis = S["beats"][i]
        j = i + 1
        while j < len(S["beats"]) and S["beats"][j][2] is None:
            j += 1
        t0 = 0 if i == 0 else T[i][0] - 0.1
        t1 = (T[j][0] - 0.1) if j < len(S["beats"]) else total
        d = t1 - t0 + 0.3
        era = vis["era"]
        tag = f'<div class="tag" style="color:{ERA[era]}">{esc(vis["tag"])}</div>' + ('<div class="recon">3D RECONSTRUCTION</div>' if vis.get("recon") else "")
        bar = f'<div class="bar" style="background:{ERA[era]}" data-layout-ignore></div>'
        uid = f"{key}-v{i}"
        if vis["v"] == "three":
            cam = [dict(c) for c in vis["cam"]]; cam[-1]["t"] = d
            inner = f'<canvas class="cv" id="{uid}" width="810" height="1440"></canvas><div class="shade"></div>{tag}{bar}'
            js.append(f'(function(){{var dr=EM3D.{vis["kind"]}(document.getElementById("{uid}")),st={{t:0}},o={{cam:{json.dumps(cam)}}};var f=function(){{dr(st.t,o);}};tl.fromTo(st,{{t:0}},{{t:{d:.3f},duration:{d:.3f},ease:"none",onUpdate:f}},{t0:.3f});st.t=0;f();}})();')
        elif vis["v"] == "photo":
            w_, h_ = Image.open(ROOT / f"hf/assets/img/{vis['slug']}_g.jpg").size
            ph = 700; pw = min(880, ph * w_ / h_); ph = min(ph, pw * h_ / w_) if pw == 880 else ph
            x, y = (1080 - pw) / 2, 300
            nm = f'<div class="name" style="top:{y + ph + 28:.0f}px;color:{ERA[era]}">{esc(vis.get("name", ""))}</div>'
            if vis.get("note"):
                nm += f'<div class="name" style="top:1340px;font-size:28px;color:rgba(243,239,230,.8)" data-layout-allow-caption-zone>{esc(vis["note"])}</div>'
            inner = f'<img class="pbg" id="{uid}-bg" src="assets/img/{vis["slug"]}_bg.jpg" alt=""><div class="shade"></div><div class="pcard" id="{uid}" style="left:{x:.0f}px;top:{y}px;width:{pw:.0f}px;height:{ph:.0f}px"><img src="assets/img/{vis["slug"]}_g.jpg" alt="" style="object-position:{vis.get("pos", "50% 25%")}"></div>{nm}{tag}{bar}'
            js.append(f'tl.fromTo("#{uid}",{{rotationY:-6,scale:0.97,transformPerspective:1400}},{{rotationY:5,scale:1.05,duration:{d:.3f},ease:"sine.inOut"}},{t0:.3f});')
            js.append(f'tl.fromTo("#{uid}-bg",{{x:-30,scale:1.04}},{{x:30,scale:1.1,duration:{d:.3f},ease:"none"}},{t0:.3f});')
        elif vis["v"] == "big":
            inner = f'<div class="fill"></div><div class="hook" id="{uid}" style="top:380px;font-size:420px;color:{ERA[era]}">0</div><div class="name" style="top:860px;font-size:60px;color:{INK}">{esc(vis["sub"])}</div>{tag}{bar}'
            js.append(f'(function(){{var el=document.getElementById("{uid}"),o={{v:0}};var f=function(){{el.textContent=Math.round(o.v);}};tl.fromTo(o,{{v:0}},{{v:{vis["big"]},duration:1.5,ease:"power3.out",onUpdate:f}},{t0 + vis.get("delay", 1.4):.3f});f();}})();')
        elif vis["v"] == "paper":
            lines = "".join(f'<div class="pl" id="{uid}-l{k}">{esc(l)}</div>' for k, l in enumerate(vis["lines"]))
            inner = f'<div class="fill"></div><div class="paper" id="{uid}"><div class="ph">{esc(vis["head"])}</div>{lines}</div>{tag}{bar}'
            n = len(vis["lines"])
            for k in range(n):
                js.append(f'tl.fromTo("#{uid}-l{k}",{{opacity:0}},{{opacity:1,duration:0.25}},{t0 + 0.3 + k * (t1 - t0 - 1.5) / n:.3f});')
            js.append(f'tl.fromTo("#{uid}",{{rotationX:10,rotationY:-6,scale:0.95,transformPerspective:1500}},{{rotationX:0,rotationY:3,scale:1.02,duration:{d:.3f},ease:"sine.inOut"}},{t0:.3f});')
        elif vis["v"] == "doc":
            w_, h_ = Image.open(ROOT / f"hf/assets/img/{vis['slug']}_g.jpg").size
            pw = 900; ph = pw * h_ / w_
            fx, fy = vis["focus"]
            bars = ""
            for k, (bx, by, bw, bh) in enumerate(vis["boxes"]):
                bars += f'<div id="{uid}-h{k}" style="position:absolute;left:{bx}%;top:{by}%;width:{bw}%;height:{bh}%;background:rgba(255,75,58,.45);mix-blend-mode:multiply"></div>'
                js.append(f'tl.fromTo("#{uid}-h{k}",{{scaleX:0,transformOrigin:"0% 50%"}},{{scaleX:1,duration:0.6,ease:"power2.out"}},{t0 + 1.6 + k * vis.get("gap", 0.8):.3f});')
            zf = 1.3
            dx, dy = 540 - (90 + pw / 2) - (fx - 50) / 100 * pw * zf, 640 - (90 + ph / 2) - (fy - 50) / 100 * ph * zf
            inner = f'<div class="fill" style="background:#14130f"></div><div id="{uid}" style="position:absolute;left:90px;top:90px;width:{pw}px;height:{ph:.0f}px;transform-origin:50% 50%;box-shadow:0 50px 120px rgba(0,0,0,.75)"><img src="assets/img/{vis["slug"]}_g.jpg" alt="" style="display:block;width:100%;height:100%">{bars}</div><div class="shade" style="background:linear-gradient(180deg, rgba(10,11,14,.6) 0%, rgba(10,11,14,0) 20%, rgba(10,11,14,0) 50%, rgba(10,11,14,.95) 56%, rgba(10,11,14,.98) 100%)"></div>{tag}{bar}'
            js.append(f'tl.fromTo("#{uid}",{{scale:0.9,x:0,y:60,rotationX:12,transformPerspective:1600}},{{scale:{zf},x:{dx:.0f},y:{dy:.0f},rotationX:0,duration:2.0,ease:"power2.inOut"}},{t0:.3f});')
        elif vis["v"] == "chart":
            data = [(1971, 3.3), (1972, 3.4), (1973, 8.7), (1974, 12.3), (1975, 6.9), (1976, 4.9), (1977, 6.7), (1978, 9.0), (1979, 13.3), (1980, 12.5), (1981, 8.9), (1982, 3.8), (1983, 3.8)]
            X0, X1, Y0, Y1, top = 120, 960, 980, 420, 16.0
            px = lambda yr: X0 + (yr - 1971) * (X1 - X0) / 12
            py = lambda v: Y0 - v * (Y0 - Y1) / top
            pts = " ".join(f"{px(y):.0f},{py(v):.0f}" for y, v in data)
            grid = "".join(f'<div style="position:absolute;left:{X0}px;top:{py(g):.0f}px;width:{X1 - X0}px;height:1px;background:rgba(243,239,230,.15)"></div><div class="name" style="left:20px;width:90px;text-align:right;top:{py(g) - 16:.0f}px;font-size:24px;color:rgba(243,239,230,.6)">{g}%</div>' for g in (0, 5, 10, 15))
            yrs = "".join(f'<div class="name" style="left:{px(y) - 60:.0f}px;width:120px;top:{Y0 + 14}px;font-size:24px;color:rgba(243,239,230,.6)">{y}</div>' for y in (1972, 1974, 1980, 1982))
            svg = f'<svg style="position:absolute;left:0;top:0" width="1080" height="1920"><polyline id="{uid}-l" points="{pts}" fill="none" stroke="{AMBER}" stroke-width="8" stroke-linejoin="round" stroke-dasharray="2400" stroke-dashoffset="2400"/></svg>'
            labs = (f'<div class="name" id="{uid}-a" style="left:{px(1974) - 150:.0f}px;width:300px;top:{py(12.3) - 64:.0f}px;font-size:34px;color:{INK}">12.3% · 1974</div>'
                    f'<div class="name" id="{uid}-b" style="left:{px(1980) - 210:.0f}px;width:420px;top:{py(13.3) - 110:.0f}px;font-size:30px;color:{INK}">PEAK: 14.8% · MARCH 1980</div>'
                    f'<div class="name" id="{uid}-c" style="left:{px(1972) - 100:.0f}px;width:200px;top:{py(3.4) + 24:.0f}px;font-size:26px;color:{AMBER}">ELECTION</div>')
            inner = f'<div class="fill"></div>{grid}{yrs}{svg}{labs}{tag}{bar}'
            js.append(f'tl.fromTo("#{uid}-l",{{strokeDashoffset:2400}},{{strokeDashoffset:0,duration:{min(4.5, d - 1):.2f},ease:"power1.inOut"}},{t0 + 0.3:.3f});')
            for k, dl in (("c", 0.5), ("a", 1.9), ("b", 3.6)):
                js.append(f'tl.fromTo("#{uid}-{k}",{{opacity:0,y:16}},{{opacity:1,y:0,duration:0.4}},{t0 + dl:.3f});')
        elif vis["v"] == "radar":
            R, cx, cy, mi = 440, 540, 760, vis.get("miles", 20)
            c0 = PL["NATIONAL AIRPORT"]
            def rxy(la, lo):
                return cx + (lo - c0[1]) * 53.8 * R / mi, cy - (la - c0[0]) * 69.0 * R / mi
            G = "#7dff9a"
            rings = "".join(f'<div style="position:absolute;left:{cx - R * f:.0f}px;top:{cy - R * f:.0f}px;width:{2 * R * f:.0f}px;height:{2 * R * f:.0f}px;border-radius:50%;border:2px solid rgba(125,255,154,{.35 if f == 1 else .16})"></div>' for f in (0.25, 0.5, 0.75, 1.0))
            sweep = f'<div id="{uid}-sw" style="position:absolute;left:{cx - R}px;top:{cy - R}px;width:{2 * R}px;height:{2 * R}px;border-radius:50%;background:conic-gradient(from 0deg, rgba(125,255,154,.55) 0deg, rgba(125,255,154,.16) 14deg, rgba(125,255,154,0) 70deg, rgba(125,255,154,0) 360deg)"></div>'
            js.append(f'tl.fromTo("#{uid}-sw",{{rotation:0}},{{rotation:{90 * d:.1f},duration:{d:.3f},ease:"none"}},{t0:.3f});')
            labs = ""
            for nm in vis.get("labels", ("WHITE HOUSE", "CAPITOL", "NATIONAL AIRPORT")):
                x, y = rxy(*PL[nm])
                ox = -190 if nm == "WHITE HOUSE" else 16
                labs += f'<div style="position:absolute;left:{x - 7:.0f}px;top:{y - 7:.0f}px;width:14px;height:14px;border:2px solid rgba(243,239,230,.9);transform:rotate(45deg)"></div><div style="position:absolute;left:{x + ox:.0f}px;top:{y - 14:.0f}px;width:400px;font-size:24px;font-weight:700;letter-spacing:.06em;color:rgba(243,239,230,.92)">{esc(nm)}</div>'
            bl = ""
            for k, b in enumerate(vis.get("blips", [])):
                x, y = rxy(b["lat"], b["lon"]); bid = f"{uid}-b{k}"
                bl += f'<div id="{bid}" style="position:absolute;left:{x - 20:.0f}px;top:{y - 20:.0f}px;width:40px;height:40px;border-radius:50%;background:radial-gradient(circle,#eaffef 0%,{G} 22%,rgba(125,255,154,.5) 45%,rgba(125,255,154,0) 72%);opacity:0"></div>'
                ta = t0 + b.get("t", 0.3)
                js.append(f'tl.fromTo("#{bid}",{{opacity:0,scale:0.4}},{{opacity:1,scale:1,duration:0.35}},{ta:.3f});')
                if "to" in b:
                    x2, y2 = rxy(b["to"][0], b["to"][1])
                    js.append(f'tl.to("#{bid}",{{x:{x2 - x:.0f},y:{y2 - y:.0f},duration:{b["to"][2]},ease:"power2.in"}},{ta + 0.35:.3f});')
                if "out" in b:
                    js.append(f'tl.to("#{bid}",{{opacity:0,duration:0.25}},{t0 + b["out"]:.3f});')
            inner = (f'<div class="fill" style="background:radial-gradient(ellipse at 50% 40%, #0b2416 0%, #04120a 55%, #020805 100%)"></div>'
                     f'<div style="position:absolute;left:{cx - R}px;top:{cy - R}px;width:{2 * R}px;height:{2 * R}px;border-radius:50%;background:radial-gradient(circle,rgba(20,60,30,.55),rgba(4,18,10,.9));box-shadow:0 0 0 14px #101410, 0 0 0 16px rgba(125,255,154,.25)"></div>'
                     f'<div style="position:absolute;inset:0;clip-path:circle({R}px at {cx}px {cy}px)">{rings}{sweep}</div>{labs}{bl}'
                     f'<div style="position:absolute;inset:0;background:repeating-linear-gradient(0deg,rgba(0,0,0,.12) 0 2px,rgba(0,0,0,0) 2px 4px)"></div>'
                     f'<div style="position:absolute;right:48px;top:200px;font-size:24px;font-weight:700;letter-spacing:.14em;padding:6px 12px;border:2px solid rgba(243,239,230,.7);color:{INK}">RECONSTRUCTION</div>{tag}{bar}')
        elif vis["v"] == "film":
            inner = (f'<video id="{uid}" class="clip" src="assets/vid/samford.mp4" muted playsinline data-start="{t0:.3f}" data-duration="{d:.3f}" data-media-start="{vis["start"]:.2f}" data-track-index="{200 + i}" '
                     f'style="position:absolute;left:0;top:300px;width:1080px;height:810px;object-fit:cover;filter:contrast(1.08)"></video><div class="shade"></div>{tag}{bar}')
            js.append(f'tl.fromTo("#{uid}",{{scale:1.0}},{{scale:1.08,duration:{d:.3f},ease:"none"}},{t0:.3f});')
        elif vis["v"] == "split":
            cards = ""
            cols = vis.get("cols", [AMBER, CYAN])
            for k, (slug, col, yy, op) in enumerate(((vis["a"], cols[0], 330, vis.get("posa", "50% 22%")), (vis["b"], cols[1], 700, vis.get("posb", "50% 22%")))):
                cards += f'<div class="pcard" id="{uid}-{k}" style="left:{140 + k * 320}px;top:{yy - k * 330}px;width:440px;height:560px;box-shadow:0 40px 90px rgba(0,0,0,.7), 0 0 0 8px {col}"><img src="assets/img/{slug}_g.jpg" alt="" style="object-position:{op}"></div>'
                js.append(f'tl.fromTo("#{uid}-{k}",{{rotationY:{8 - 16 * k},scale:0.95,transformPerspective:1400}},{{rotationY:{2 - 4 * k},scale:1.02,duration:{d:.3f},ease:"sine.inOut"}},{t0:.3f});')
            if vis.get("na"):
                cards += f'<div class="name" style="top:905px;left:140px;width:440px;text-align:left;color:{cols[0]}">{esc(vis["na"])}</div>'
                cards += f'<div class="name" style="top:945px;left:460px;width:480px;text-align:right;color:{cols[1]}">{esc(vis["nb"])}</div>'
            inner = f'<div class="fill"></div>{cards}{tag}{bar}'
        elif vis["v"] == "full":
            inner = f'<img id="{uid}" src="assets/img/{vis["slug"]}_g.jpg" alt="" style="position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover;object-position:{vis.get("origin", "50% 50%")}"><div class="shade" style="background:linear-gradient(180deg, rgba(10,11,14,.35) 0%, rgba(10,11,14,0) 30%, rgba(10,11,14,0) 52%, rgba(10,11,14,.6) 70%, rgba(10,11,14,.9) 100%)"></div>{tag}{bar}'
            js.append(f'tl.fromTo("#{uid}",{{scale:1.0,transformOrigin:"{vis.get("origin", "46% 50%")}"}},{{scale:1.12,duration:{d:.3f},ease:"none"}},{t0:.3f});')
        elif vis["v"] == "bigtext":
            inner = f'<div class="fill"></div><div class="hook" id="{uid}" style="top:430px;font-size:{vis.get("size", 300)}px;color:{ERA[era]}">{esc(vis["big"])}</div><div class="name" id="{uid}-s" style="top:820px;font-size:46px;color:{INK}">{esc(vis["sub"])}</div>{tag}{bar}'
            js.append(f'tl.fromTo("#{uid}",{{opacity:0,scale:1.25,filter:"blur(12px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.55,ease:"power3.out"}},{t0 + 0.05:.3f});')
            js.append(f'tl.fromTo("#{uid}-s",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.4,ease:"power2.out"}},{t0 + 0.45:.3f});')
        if vis.get("cred"):
            inner += f'<div class="cred" data-layout-ignore>{esc(vis["cred"])}</div>'
        clip(t0, t1, inner)
        i = j
    # hook text: on frame 0, different words from the spoken line
    a, b = S["hook_text"]
    z[0] += 1
    h.append(f'<div id="{key}-hook" class="clip" data-start="0" data-duration="{S["hook_dur"] + 0.3:.2f}" data-track-index="{z[0]}" style="position:absolute;left:0;top:0;width:1080px;height:1920px;z-index:400"><div id="{key}-hook-in" style="position:absolute;left:0;top:0;width:1080px;height:1920px"><div style="position:absolute;left:0;top:0;width:1080px;height:820px;background:linear-gradient(180deg,rgba(8,9,12,.92) 0%,rgba(8,9,12,.85) 60%,rgba(8,9,12,0) 100%)"></div><div class="hook" style="top:300px;font-size:{S["hook_size"]}px;line-height:1.05;color:{INK};text-shadow:0 4px 30px rgba(0,0,0,.9)">{esc(a)}<br><span style="color:{AMBER}">{esc(b)}</span></div></div></div>')
    js.append(f'tl.fromTo("#{key}-hook-in",{{opacity:1}},{{opacity:0,duration:0.25,ease:"power2.in"}},{S["hook_dur"]:.2f});')
    # captions: one group at a time, inside the safe band
    for bi, (wid, text, vis) in enumerate(S["beats"]):
        t0, t1 = T[bi]
        gs = groups(text)
        tot = sum(len(g) for g in gs)
        cur = t0
        for gi, g in enumerate(gs):
            gd = (t1 - t0) * len(g) / tot
            st, en = max(cur, S["hook_dur"] + 0.05 if bi == 0 else 0), cur + gd + (0.12 if gi == len(gs) - 1 else 0)
            cur += gd
            if en - st < 0.2:
                continue
            gid = f"{key}-g{bi}-{gi}"
            z[0] += 1
            col = INK
            size = 88
            h.append(f'<div id="{gid}" class="clip" data-start="{st:.3f}" data-duration="{en - st:.3f}" data-track-index="{z[0]}" style="position:absolute;left:0;top:0;width:1080px;height:1920px;z-index:500"><div class="cap" id="{gid}-in" style="color:{col};font-size:{size}px">{esc(g)}</div></div>')
            js.append(f'tl.fromTo("#{gid}-in",{{opacity:0,scale:0.94}},{{opacity:1,scale:1,duration:0.12,ease:"power2.out"}},{st:.3f});')
    body, code = "\n    ".join(h), "\n      ".join(js)
    (hf / "compositions" / f"{key}.html").write_text(f"""<template>
  <style>{CSS}</style>
  <div id="root" data-composition-id="{key}" data-width="1080" data-height="1920">
    {body}
  </div>
  <script src="lib/em3d.js"></script>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
      {code}
      window.__timelines["{key}"] = tl;
    }})();
  </script>
</template>
""", encoding="utf-8")
    # audio: narration laid on the short's own timeline + a slice of the music bed
    SR = 24000
    buf = array.array("h", bytes(2 * int(total * SR) + 2))
    for (wid, text, vis), (t0, t1) in zip(S["beats"], T):
        p = VO / f"{wid}.wav"
        if not p.exists(): continue
        with wave.open(str(p)) as w:
            a = array.array("h"); a.frombytes(w.readframes(w.getnframes()))
        i0 = int(t0 * SR)
        for k in range(min(len(a), len(buf) - i0)):
            buf[i0 + k] = max(-32768, min(32767, buf[i0 + k] + a[k]))
    raw = tempfile.mktemp(suffix=".wav")
    with wave.open(raw, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(buf.tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", "highpass=f=70,loudnorm=I=-15:TP=-1.5:LRA=9", "-ar", "48000", "-ac", "2", str(hf / "assets/audio/vo.wav")], check=True)
    bed = "warm-reflective-pad.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "0", "-i", str(ROOT / "assets/audio/sfx" / bed), "-t", f"{total:.2f}", "-af", f"loudnorm=I=-27:TP=-3,afade=t=in:d=0.4,afade=t=out:st={total - 1.5:.2f}:d=1.5", "-ar", "48000", "-ac", "2", str(hf / "assets/audio/music.wav")], check=True)
    (hf / "index.html").write_text(f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="lib/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: {GROUND}; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total:.3f}" data-width="1080" data-height="1920">
      <div id="{key}" data-composition-id="{key}" data-composition-src="compositions/{key}.html" data-start="0" data-duration="{total:.3f}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920"></div>
      <audio id="vo" class="clip" src="assets/audio/vo.wav" data-start="0" data-duration="{total:.3f}" data-track-index="40" data-volume="1"></audio>
      <audio id="music" class="clip" src="assets/audio/music.wav" data-start="0" data-duration="{total:.3f}" data-track-index="41" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
""", encoding="utf-8")
    print(key, f"{total:.1f}s", "missing audio:", [w for w, _, _ in S["beats"] if not (VO / f"{w}.wav").exists()])

for k in (sys.argv[1:] or list(SHORTS)):
    build(k)
