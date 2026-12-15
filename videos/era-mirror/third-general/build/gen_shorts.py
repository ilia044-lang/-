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
GAP, LEAD, TAIL = 0.22, 0.12, 0.6

SHORTS = {
    "sha": {
        "title": "The jets that toppled a government",
        "hook_text": ("A FEW JETS AND A SUNSET", "TOPPLED A GOVERNMENT?"), "hook_size": 92, "hook_dur": 2.9,
        "beats": [
            ("sha_01", "A few fighter jets helped bring down a government.", {"v": "full", "slug": "f15_sunset", "era": "a", "tag": "ISRAELI AIR FORCE", "cred": "F-15, 2019 · Davidi Vardi, PikiWiki · CC BY 2.5", "origin": "50% 50%"}),
            ("sha_02", "December 10, 1976.", {"v": "bigtext", "big": "1976", "sub": "10 DECEMBER · ISRAEL", "era": "a", "tag": "FIFTY YEARS AGO", "size": 330}),
            ("sha_03", "Israel's first F-15s arrive from America. A huge day for the air force.", {"v": "photo", "slug": "f15_display_1970s", "era": "a", "tag": "THE FIRST F-15s", "name": "ISRAELI AIR FORCE F-15 · PHOTO: 1979", "cred": "National Library of Israel, Dan Hadani / IPPA collection · CC BY 4.0"}),
            ("sha_04", "There is a ceremony. And it runs too close to the start of the Sabbath.", {"v": "bigtext", "big": "FRIDAY", "sub": "SUNSET · THE SABBATH BEGINS", "era": "a", "tag": "THE CEREMONY", "size": 220}),
            ("sha_05", "A religious party in Rabin's coalition calls it a desecration. When a no-confidence vote comes, its ministers won't back him.", {"v": "photo", "slug": "rabin_mafdal_1976", "era": "a", "tag": "THE COALITION", "name": "RABIN AT A RELIGIOUS PARTY EVENT · MAY 1976", "cred": "National Library of Israel, Dan Hadani / IPPA collection · CC BY 4.0", "pos": "70% 40%"}),
            ("sha_06", "So Rabin dissolves his own government.", {"v": "paper", "era": "a", "tag": "WHAT CAME NEXT", "head": "ISRAEL · 1976 TO 1977", "lines": ["December 1976: government dissolved.", "May 1977: early elections.", "Labor: out of power, for the first time."]}),
            ("sha_07", "Months later, his party loses power for the first time in Israel's history.", None),
            ("sha_08", "Fifty years later, to the day, Israel swore in another former army chief.", {"v": "big", "big": "50", "sub": "YEARS · TO THE DAY", "era": "c", "tag": "10 DEC 1976 → 10 DEC 2026", "delay": 0.3}),
            ("sha_09", "Gadi Eisenkot. Fifty-eight votes to fifty. One lost vote can bring his government down.", [
                {"v": "photo", "slug": "eisenkot_portrait", "era": "c", "tag": "10 DECEMBER 2026", "name": "GADI EISENKOT · PRIME MINISTER", "cred": "Yahav Trudler · CC BY-SA 3.0", "pos": "55% 30%"},
                {"off": 1.3, "v": "bigtext", "big": "58 TO 50", "sub": "KNESSET CONFIDENCE VOTE", "era": "c", "tag": "10 DECEMBER 2026", "size": 190},
                {"off": 3.4, "v": "full", "slug": "eisenkot_portrait", "era": "c", "tag": "ONE VOTE", "cred": "Yahav Trudler · CC BY-SA 3.0", "origin": "55% 28%", "push": 1.05}]),
            ("sha_10", "Subscribe to Era Mirror.", {"v": "full", "slug": "f15_sunset", "era": "a", "tag": "ISRAELI AIR FORCE", "cred": "F-15, 2019 · Davidi Vardi, PikiWiki · CC BY 2.5", "origin": "50% 50%", "rev": True, "pill": True, "cap1": True}),
        ],
    },
    "shb": {
        "title": "His soldier became his rival",
        "hook_text": ("HIS SOLDIER", "BECAME HIS RIVAL"), "hook_size": 110, "hook_dur": 3.4,
        "beats": [
            ("shb_01", "This hijacked plane links two Israeli prime ministers.", {"v": "full", "slug": "sabena_2", "era": "a", "tag": "LOD AIRPORT", "cred": "Ron Ilan, IDF Spokesperson's Unit · CC BY-SA 3.0", "origin": "40% 30%"}),
            ("shb_02", "May 1972.", {"v": "bigtext", "big": "1972", "sub": "SABENA FLIGHT 571 · ISRAEL", "era": "a", "tag": "THE HIJACKING", "size": 330}),
            ("shb_03", "Hijackers force a Sabena airliner down near Tel Aviv. Commandos rush it, dressed as aircraft mechanics.", {"v": "photo", "slug": "sabena_4", "era": "a", "tag": "9 MAY 1972", "name": "LOD AIRPORT · THE RESCUE", "cred": "Ron Ilan, IDF Spokesperson's Unit · CC BY-SA 3.0"}),
            ("shb_04", "Their commander is Ehud Barak. In about ten minutes, the plane is retaken.", {"v": "photo", "slug": "barak_cos", "era": "a", "tag": "THE COMMANDER", "name": "EHUD BARAK · LATER IDF CHIEF OF STAFF", "cred": "IDF Spokesperson's Unit photographer · CC BY-SA 3.0"}),
            ("shb_05", "One of the officers under his command that day is a young Benjamin Netanyahu.", {"v": "paper", "era": "a", "tag": "THE TWIST", "head": "SABENA RAID · 9 MAY 1972", "lines": ["Commander: Ehud Barak.", "One of his officers: Benjamin Netanyahu."]}),
            ("shb_06", "Twenty-seven years later, they meet again. In the race for prime minister.", {"v": "split", "a": "barak_portrait_1999", "b": "knesset_1996_swearing", "posb": "28% 30%", "cols": ["#e6a94e", "#e6a94e"], "na": "BARAK · 1999", "nb": "NETANYAHU · 1996", "era": "a", "tag": "MAY 1999 · BARAK VS NETANYAHU", "cred": "Government Press Office (Israel) · CC BY-SA 3.0 | National Library of Israel, Dan Hadani / IPPA · CC BY 4.0"}),
            ("shb_07", "The commander wins. Fifty-six percent to forty-four.", {"v": "big", "big": "56", "sub": "PERCENT", "era": "a", "tag": "17 MAY 1999", "delay": 0.2}),
            ("shb_08", "Today, Netanyahu leads the opposition again. Facing another former army chief.", [
                {"v": "photo", "slug": "knesset_hall", "era": "c", "tag": "THE KNESSET · TODAY", "name": "NETANYAHU: OPPOSITION LEADER", "cred": "Knesset hall · Beit HaShalom, Wikimedia Commons · attribution"},
                {"off": 3.0, "v": "photo", "slug": "eisenkot_cos", "era": "c", "tag": "DECEMBER 2026", "name": "EISENKOT · IDF CHIEF OF STAFF 2015 TO 2019", "cred": "U.S. Embassy Tel Aviv, 2016 · CC BY 2.0", "pos": "50% 25%"}]),
            ("shb_09", "Subscribe to Era Mirror.", {"v": "full", "slug": "sabena_2", "era": "a", "tag": "LOD AIRPORT", "cred": "Ron Ilan, IDF Spokesperson's Unit · CC BY-SA 3.0", "origin": "40% 30%", "rev": True, "pill": True, "cap1": True}),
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
    hf = ROOT / f"hf_{key}"
    (hf / "compositions").mkdir(parents=True, exist_ok=True); (hf / "assets/audio").mkdir(parents=True, exist_ok=True)
    if (hf / "lib").exists(): shutil.rmtree(hf / "lib")
    shutil.copytree(ROOT / "hf/lib", hf / "lib")
    if not (hf / "assets/img").exists(): os.symlink(ROOT / "hf/assets/img", hf / "assets/img")
    for f in ("hyperframes.json", "package.json", "meta.json"): shutil.copy(ROOT.parent / "flag-1991/hf" / f, hf / f)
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
    segs = []  # a beat may carry a list of visuals; "off" starts one that many seconds into its line
    for bi, (wid, text, vis) in enumerate(S["beats"]):
        if vis is None: continue
        for v in (vis if isinstance(vis, list) else [vis]):
            segs.append((0 if not segs else T[bi][0] + v.get("off", 0) - 0.1, v))
    for i, (t0, vis) in enumerate(segs):
        t1 = segs[i + 1][0] if i + 1 < len(segs) else total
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
            s0, s1 = (1.04, 1.0) if vis.get("rev") else (1.0, vis.get("push", 1.12))  # "rev" ends on the opening frame so the loop is seamless
            js.append(f'tl.fromTo("#{uid}",{{scale:{s0},transformOrigin:"{vis.get("origin", "46% 50%")}"}},{{scale:{s1},duration:{t1 - t0:.3f},ease:"none"}},{t0:.3f});')
        elif vis["v"] == "bigtext":
            inner = f'<div class="fill"></div><div class="hook" id="{uid}" style="top:430px;font-size:{vis.get("size", 300)}px;color:{ERA[era]}">{esc(vis["big"])}</div><div class="name" id="{uid}-s" style="top:820px;font-size:46px;color:{INK}">{esc(vis["sub"])}</div>{tag}{bar}'
            js.append(f'tl.fromTo("#{uid}",{{opacity:0,scale:1.25,filter:"blur(12px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.55,ease:"power3.out"}},{t0 + 0.05:.3f});')
            js.append(f'tl.fromTo("#{uid}-s",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.4,ease:"power2.out"}},{t0 + 0.45:.3f});')
        if vis.get("cred"):
            inner += f'<div class="cred" data-layout-ignore>{esc(vis["cred"])}</div>'
        if vis.get("pill"):
            inner += f'<div id="{uid}-pill" style="position:absolute;left:0;top:1350px;width:1080px;text-align:center"><span style="display:inline-block;padding:16px 40px 14px;border-radius:48px;background:{AMBER};color:{GROUND};font-family:\'IBM Plex Mono\',monospace;font-weight:700;font-size:40px;letter-spacing:.14em">SUBSCRIBE</span></div>'
            js.append(f'tl.fromTo("#{uid}-pill",{{opacity:0,y:16}},{{opacity:1,y:0,duration:0.3,ease:"power2.out"}},{t0 + 0.25:.3f});')
        clip(t0, t1, inner)
    # hook text: on frame 0, different words from the spoken line
    a, b = S["hook_text"]
    z[0] += 1
    h.append(f'<div id="{key}-hook" class="clip" data-start="0" data-duration="{S["hook_dur"] + 0.3:.2f}" data-track-index="{z[0]}" style="position:absolute;left:0;top:0;width:1080px;height:1920px;z-index:400"><div id="{key}-hook-in" style="position:absolute;left:0;top:0;width:1080px;height:1920px"><div class="hook" style="top:300px;font-size:{S["hook_size"]}px;line-height:1.05;color:{INK};text-shadow:0 4px 30px rgba(0,0,0,.9)">{esc(a)}<br><span style="color:{AMBER}">{esc(b)}</span></div></div></div>')
    js.append(f'tl.fromTo("#{key}-hook-in",{{opacity:1}},{{opacity:0,duration:0.25,ease:"power2.in"}},{S["hook_dur"]:.2f});')
    # captions: one group at a time, inside the safe band
    for bi, (wid, text, vis) in enumerate(S["beats"]):
        t0, t1 = T[bi]
        gs = [text.replace("Era Mirror", "Era\u00a0Mirror")] if (vis or {}) and not isinstance(vis, list) and vis.get("cap1") else groups(text)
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
