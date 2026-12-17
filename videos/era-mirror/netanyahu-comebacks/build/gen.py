#!/usr/bin/env python3
"""Era Mirror generator, "Netanyahu Lost Power Twice" (brief 17.12.2026).
script.json + narration WAVs -> HyperFrames project (hf/index.html + hf/compositions/*.html).
Four treatments only (brief section 7): archive photo with a slow push-in and an amber date stamp, document graphic,
flat vote counters / seat bars, and the 3-step timeline. Hard cuts; picture changes 0.4 s after the narration of a new
scene starts (L-cut); about 1 s of silence after each exit. Every time on screen comes from the real narration timing."""
import json, html, sys, wave, re
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
HF = ROOT / "hf"
IMG = HF / "assets" / "img"
ONLY = sys.argv[1:]
LINE_GAP, SCENE_GAP, LEAD, TAIL = 0.30, 0.80, 0.35, 19.0
JL = 0.4                       # picture lags the new scene's narration (L-cut)
PAUSE = {("n01", 5): 0.4, ("n05", 6): 0.5, ("n05", 8): 1.1, ("n09", 4): 1.1, ("n10", 5): 1.1, ("n11", 8): 0.6}
AMBER, CYAN, RED, INK, GROUND, PAPER, GREY = "#e6a94e", "#56c8f5", "#ff4b3a", "#f3efe6", "#0a0b0e", "#ece3cf", "#7d7f86"

script = json.load(open(ROOT / "script/script.json", encoding="utf-8"))
credits = json.load(open(ROOT / "assets/credits.json"))

def wav_dur(p):
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()

timeline, t = [], LEAD
for sc in script["scenes"]:
    L, E, t0 = [], [], (t if timeline else 0.0)
    for i, line in enumerate(sc["lines"], 1):
        d = wav_dur(ROOT / f"assets/audio/vo_en/{sc['id']}_{i:02d}.wav")
        L.append(t - t0); E.append(t - t0 + d); t += d + LINE_GAP + PAUSE.get((sc["id"], i), 0)
    t += SCENE_GAP - LINE_GAP
    timeline.append({"id": sc["id"], "start": t0, "dur": t - t0, "L": L, "E": E})
timeline[-1]["dur"] += TAIL
TOTAL = timeline[-1]["start"] + timeline[-1]["dur"]
TL = {x["id"]: x for x in timeline}
json.dump({"total": TOTAL, "scenes": timeline}, open(ROOT / "build/timeline.json", "w"), indent=1)

def r2(x):
    return f"{x:.3f}"

esc = html.escape
_imgsize = {}
def imsize(slug):
    if slug not in _imgsize:
        p = IMG / f"{slug}_g.jpg"
        _imgsize[slug] = Image.open(p).size if p.exists() else None
    return _imgsize[slug]

CSS = f"""
#root {{ position:absolute; inset:0; background:{GROUND}; overflow:hidden; font-family:'IBM Plex Mono',monospace; color:{INK}; }}
.shot {{ position:absolute; left:0; top:0; width:1920px; height:1080px; overflow:hidden; background:{GROUND}; }}
.in {{ position:absolute; left:0; top:0; width:1920px; height:1080px; }}
.fill {{ position:absolute; left:0; top:0; width:1920px; height:1080px; background:radial-gradient(ellipse at 30% 20%, #1c1f26 0%, #111318 40%, {GROUND} 80%); }}
.pbg {{ position:absolute; left:-120px; top:-70px; width:2160px; height:1220px; object-fit:cover; }}
.full {{ position:absolute; left:0; top:0; width:1920px; height:1080px; object-fit:cover; }}
.shade {{ position:absolute; left:0; top:0; width:1920px; height:1080px; background:radial-gradient(ellipse at 50% 45%, rgba(10,11,14,0) 35%, rgba(10,11,14,.78) 100%); }}
.low {{ position:absolute; left:0; top:640px; width:1920px; height:440px; background:linear-gradient(rgba(10,11,14,0),rgba(10,11,14,.86)); }}
.left {{ position:absolute; left:0; top:0; width:1100px; height:1080px; background:linear-gradient(90deg,rgba(10,11,14,.9),rgba(10,11,14,.55) 60%,rgba(10,11,14,0)); }}
.inset {{ position:absolute; box-shadow:0 30px 80px rgba(0,0,0,.6); background:#111; overflow:hidden; }}
.inset img {{ display:block; width:100%; height:100%; object-fit:cover; }}
.tx {{ position:absolute; line-height:1.12; }}
.tx .w {{ display:inline-block; white-space:pre; }}
.serif {{ font-family:'Playfair Display',serif; font-weight:700; letter-spacing:-.01em; }}
.mono {{ font-family:'IBM Plex Mono',monospace; font-weight:700; letter-spacing:.08em; text-transform:uppercase; }}
.a {{ color:{AMBER}; }} .c {{ color:{CYAN}; }} .n {{ color:{INK}; }} .r {{ color:{RED}; }} .g {{ color:{GREY}; }} .dim {{ color:rgba(243,239,230,.62); }}
.stamp {{ position:absolute; left:96px; top:952px; font-family:'IBM Plex Mono',monospace; font-weight:700; font-size:34px; letter-spacing:.14em; color:{AMBER}; padding:8px 16px 7px; border-left:6px solid {AMBER}; background:rgba(10,11,14,.7); }}
.who {{ position:absolute; left:96px; top:884px; font-family:'IBM Plex Mono',monospace; font-weight:700; font-size:26px; letter-spacing:.1em; text-transform:uppercase; color:{INK}; padding:6px 16px; background:rgba(10,11,14,.6); }}
.cred {{ position:absolute; right:60px; top:44px; font-size:16px; letter-spacing:.04em; color:rgba(243,239,230,.58); padding:5px 9px; background:rgba(10,11,14,.55); text-align:right; }}
.src {{ position:absolute; right:60px; top:1004px; font-size:20px; letter-spacing:.05em; color:rgba(243,239,230,.7); padding:6px 12px; background:rgba(10,11,14,.6); }}
.paper {{ position:absolute; background:{PAPER}; color:#1c1a16; box-shadow:0 50px 110px rgba(0,0,0,.7); padding:60px 70px; font-family:'IBM Plex Mono',monospace; font-weight:400; font-size:30px; line-height:1.5; }}
.paper .ph {{ font-size:28px; letter-spacing:.12em; text-transform:uppercase; color:#5a5346; border-bottom:2px solid #5a5346; padding-bottom:14px; margin-bottom:26px; font-weight:700; }}
.paper .pl {{ margin-bottom:12px; }}
.paper .q {{ font-family:'Playfair Display',serif; font-weight:700; font-size:58px; line-height:1.22; }}
.paper .hl {{ background-image:linear-gradient(rgba(230,169,78,.55),rgba(230,169,78,.55)); background-repeat:no-repeat; background-position:0 62%; background-size:0% 80%; font-weight:700; }}
.paper .ps {{ font-size:24px; color:#5a5346; letter-spacing:.06em; margin-top:22px; }}
.bar {{ position:absolute; transform-origin:0 50%; }}
"""


class Scene:
    def __init__(self, sid, era, first):
        self.id, self.era, self.first = sid, era, first
        tl = TL[sid]
        sh = 0 if first else JL
        self.dur = tl["dur"] + (JL if first else 0)  # hosts are contiguous: scene k>0 starts JL late, so the first one runs JL longer
        self.L = [max(0.0, x - sh) for x in tl["L"]]
        self.E = [x - sh for x in tl["E"]]
        self.h, self.js, self.n, self.z = [], [], 0, 1

    def uid(self, p="e"):
        self.n += 1
        return f"{self.id}-{p}{self.n}"

    def l(self, i):
        return self.L[i - 1]

    def e(self, i):
        return self.E[min(i, len(self.E)) - 1]

    def end(self, i):
        return self.L[i] if i < len(self.L) else self.dur

    # ------------------------------------------------------------------ primitives
    def clip(self, t0, t1, inner, hold=0.12):
        cid = self.uid("s")
        t1 = min(self.dur, t1 + hold)
        self.z += 1
        self.h.append(f'<div id="{cid}" class="clip shot" data-start="{r2(t0)}" data-duration="{r2(t1 - t0)}" data-track-index="{self.z}" style="z-index:{self.z}"><div class="in" id="{cid}-in">{inner}</div></div>')
        return cid

    def over(self, t0, t1, inner, fade=0.25):
        cid = self.uid("o")
        self.z += 1
        t1 = min(self.dur, t1)
        self.h.append(f'<div id="{cid}" class="clip" data-start="{r2(t0)}" data-duration="{r2(t1 - t0)}" data-track-index="{self.z}" style="position:absolute;left:0;top:0;width:1920px;height:1080px;z-index:{500 + self.z}"><div id="{cid}-in" style="position:absolute;left:0;top:0;width:1920px;height:1080px">{inner}</div></div>')
        self.js.append(f'tl.fromTo("#{cid}-in",{{opacity:0}},{{opacity:1,duration:{fade},ease:"power2.out"}},{r2(t0)});')
        return cid

    def words(self, text, t0, t1, x, y, w, size, cls="serif n", align="left", lh=1.12, hi=None, hicls="a"):
        tid = self.uid("t")
        ws = text.split(" ")
        spans = []
        for i, wd in enumerate(ws):
            c = f' class="w {hicls}"' if hi and wd.strip('.,?!:"').lower() in hi else ' class="w"'
            spans.append(f'<span{c} id="{tid}-{i}">{esc(wd)}{" " if i < len(ws) - 1 else ""}</span>')
        step = max(0.04, (t1 - t0) / max(1, len(ws)))
        for i in range(len(ws)):
            self.js.append(f'tl.fromTo("#{tid}-{i}",{{opacity:0}},{{opacity:1,duration:0.18,ease:"power2.out"}},{r2(t0 + i * step)});')
        return f'<div id="{tid}" class="tx {cls}" style="left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;text-align:{align};line-height:{lh}">{"".join(spans)}</div>'

    def label(self, text, x, y, size=26, cls="mono n", w=1200, align="left"):
        return f'<div class="tx {cls}" style="left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;text-align:{align}">{esc(text)}</div>'

    def block(self, inner, t, x=0, y=0, dy=18):
        bid = self.uid("b")
        self.js.append(f'tl.fromTo("#{bid}",{{opacity:0,y:{dy}}},{{opacity:1,y:0,duration:0.45,ease:"expo.out"}},{r2(t)});')
        return f'<div id="{bid}" style="position:absolute;left:{x}px;top:{y}px">{inner}</div>'

    def counter(self, t, frm, to, x, y, size, cls="serif n", w=700, align="left", dur=1.4, pre="", suf="", dec=0, comma=True):
        cid = self.uid("n")
        fmt = f'v.toFixed({dec})' if not comma else f'Number(v.toFixed({dec})).toLocaleString("en-US",{{minimumFractionDigits:{dec},maximumFractionDigits:{dec}}})'
        self.js.append(f'(function(){{var el=document.getElementById("{cid}"),o={{v:{frm}}};var f=function(){{var v=o.v;el.textContent={json.dumps(pre)}+{fmt}+{json.dumps(suf)};}};tl.fromTo(o,{{v:{frm}}},{{v:{to},duration:{dur},ease:"power3.out",onUpdate:f}},{r2(t)});f();}})();')
        return f'<div id="{cid}" class="tx {cls}" style="left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;text-align:{align};font-variant-numeric:tabular-nums">{esc(pre)}{frm}{esc(suf)}</div>'

    # ------------------------------------------------------------------ treatment 1: archive photo
    def photo(self, t0, t1, slug, date=None, who=None, focus="50% 35%", extra="", push=(1.0, 1.035), mode=None, dim=None, src=None):
        """Full-frame archive photo, slow push-in (2-4 %), amber date stamp bottom-left, credit top-right.
        Wide images fill the frame (object-position = focus); tall ones sit centred over their own blurred copy."""
        size = imsize(slug)
        if not size:
            print("  ! missing image", slug)
            return self.clip(t0, t1, '<div class="fill"></div>' + extra)
        ar = size[0] / size[1]
        mode = mode or ("full" if ar >= 1.25 else "contain")
        pid = self.uid("p")
        d = t1 - t0 + 0.2
        if mode == "full":
            pic = f'<img class="full" id="{pid}" src="assets/img/{slug}_g.jpg" alt="" style="object-position:{focus}">'
        else:
            h = 1080; w = h * ar
            if w > 1500: w = 1500; h = w / ar
            pic = (f'<img class="pbg" src="assets/img/{slug}_bg.jpg" alt="">'
                   f'<div id="{pid}" style="position:absolute;left:{(1920 - w) / 2:.0f}px;top:{(1080 - h) / 2:.0f}px;width:{w:.0f}px;height:{h:.0f}px;box-shadow:0 0 120px rgba(0,0,0,.7)">'
                   f'<img src="assets/img/{slug}_g.jpg" alt="" style="display:block;width:100%;height:100%;object-fit:cover"></div>')
        self.js.append(f'tl.fromTo("#{pid}",{{scale:{push[0]}}},{{scale:{push[1]},duration:{r2(d)},ease:"none"}},{r2(t0)});')
        c = credits.get(slug)
        cr = f'<div class="cred">{esc(c["credit"][:70])} · {esc(c["license"])}</div>' if c else ""
        lay = '<div class="shade"></div><div class="low"></div>'
        if dim:
            lay += f'<div class="{dim}"></div>'
        tag = (f'<div class="who">{esc(who)}</div>' if who else "") + (f'<div class="stamp">{esc(date)}</div>' if date else "")
        s = f'<div class="src">SOURCE · {esc(src)}</div>' if src else ""
        return self.clip(t0, t1, pic + lay + extra + tag + cr + s)

    # ------------------------------------------------------------------ treatment 2: document
    def doc(self, t0, t1, header, rows, w=1300, x=None, y=200, quote=False, foot=None, bg=None, size=42):
        """Real words or numbers on paper. rows: list of (text with [[highlight]], appear_t, highlight_t or None)."""
        pid = self.uid("d")
        out = [f'<div class="ph">{esc(header)}</div>']
        for i, (text, ta, th) in enumerate(rows):
            lid = f"{pid}-l{i}"
            parts = re.split(r"\[\[(.+?)\]\]", text)
            body = ""
            for j, part in enumerate(parts):
                if j % 2 == 0:
                    body += esc(part)
                else:
                    body += f'<span class="hl" id="{lid}-h{j}">{esc(part)}</span>'
                    if th is not None:
                        self.js.append(f'tl.fromTo("#{lid}-h{j}",{{backgroundSize:"0% 80%"}},{{backgroundSize:"100% 80%",duration:0.5,ease:"power2.out"}},{r2(th)});')
            out.append(f'<div class="pl{" q" if quote else ""}" id="{lid}">{body}</div>')
            self.js.append(f'tl.fromTo("#{lid}",{{opacity:0}},{{opacity:1,duration:0.25,ease:"power2.out"}},{r2(ta)});')
        if foot:
            out.append(f'<div class="ps">{esc(foot)}</div>')
        x = (1920 - w) // 2 if x is None else x
        self.js.append(f'tl.fromTo("#{pid}",{{y:24,rotation:-0.6}},{{y:-10,rotation:0.4,duration:{r2(t1 - t0 + 0.2)},ease:"sine.inOut"}},{r2(t0)});')
        back = (f'<img class="pbg" src="assets/img/{bg}_bg.jpg" alt=""><div class="shade"></div>' if bg else '<div class="fill"></div>')
        return self.clip(t0, t1, back + f'<div class="paper" id="{pid}" style="left:{x}px;top:{y}px;width:{w}px;font-size:{size}px">{"".join(out)}</div>')

    # ------------------------------------------------------------------ treatment 3: counters and bars
    def vote(self, t0, t1, head, left, right, dec=0, suf="", bg=None, foot=None, hold_note=None):
        """Two numbers count up side by side, then hold. left/right = (label, value, colour class)."""
        ex = (f'<img class="pbg" src="assets/img/{bg}_bg.jpg" alt=""><div class="shade"></div>' if bg else '<div class="fill"></div>')
        ex += self.block(self.label(head, 0, 0, 34, "mono dim", 1600, "center"), t0 + 0.05, 160, 210)
        tc = t0 + 0.35
        for k, (lab, val, col) in enumerate((left, right)):
            x = 260 if k == 0 else 1000
            ex += self.counter(tc + 0.15 * k, 0, val, x, 360, 210, f"serif {col}", 660, "center", dur=1.5, suf=suf, dec=dec)
            ex += self.block(self.label(lab, 0, 0, 36, f"mono {col}", 660, "center"), tc + 0.3 + 0.15 * k, x, 640)
        ex += f'<div style="position:absolute;left:958px;top:380px;width:4px;height:300px;background:rgba(243,239,230,.25)"></div>'
        if foot:
            ex += self.block(self.label(foot, 0, 0, 30, "mono n", 1600, "center"), tc + 1.9, 160, 790)
        return self.clip(t0, t1, ex)

    def bars(self, t0, t1, head, items, vmax=None, foot=None, bg=None, line=None, step=0.35):
        """Flat horizontal seat bars. items = (label, value, colour hex). Numbers count, then hold."""
        vmax = vmax or max(v for _, v, _ in items)
        ex = (f'<img class="pbg" src="assets/img/{bg}_bg.jpg" alt=""><div class="shade"></div>' if bg else '<div class="fill"></div>')
        ex += self.block(self.label(head, 0, 0, 34, "mono dim", 1600), t0 + 0.05, 200, 190)
        n = len(items); gap = min(150, 560 / n)
        for i, (lab, v, col) in enumerate(items):
            y = 290 + i * gap; ti = t0 + 0.35 + i * step
            bid = self.uid("r")
            wpx = 1100 * v / vmax
            ex += self.block(self.label(lab, 0, 0, 32, "mono n", 360), ti, 200, y + 14)
            ex += f'<div id="{bid}" class="bar" style="left:580px;top:{y}px;width:{wpx:.0f}px;height:{gap * 0.56:.0f}px;background:{col}"></div>'
            self.js.append(f'tl.fromTo("#{bid}",{{scaleX:0}},{{scaleX:1,duration:1.1,ease:"power3.out"}},{r2(ti)});')
            ex += self.block(self.counter(ti, 0, v, 600 + wpx, y - 8, gap * 0.56 + 6, "serif n", 300, dur=1.1), ti, 0, 0, dy=0)
        if line:
            lx = 580 + 1100 * line[0] / vmax
            ex += self.block(f'<div style="position:absolute;left:0;top:0;width:0;height:{n * gap + 30:.0f}px;border-left:3px dashed rgba(243,239,230,.55)"></div>'
                             + self.label(line[1], 12, -44, 26, "mono n", 500), t0 + 0.4 + n * step, lx, 280)
        if foot:
            ex += self.block(self.label(foot, 0, 0, 30, "mono a", 1600), t0 + 0.6 + n * step, 200, 300 + n * gap + 30)
        return self.clip(t0, t1, ex)

    # ------------------------------------------------------------------ treatment 4: the 3-step timeline
    def spine(self, t0, t1, states, subs=("", "", ""), head=None, cue=None, bg=None):
        """The film's spine: 1999 · 2021 · 2026, always in the same place.
        states: per node 'dark' | 'lit' | 'on' (lights up at cue[i]) | 'blink'. subs: text under each node.
        cue: per node the time it lights (for 'on') or its sub appears."""
        cue = cue or [t0 + 0.4 + 0.5 * i for i in range(3)]
        ex = (f'<img class="pbg" src="assets/img/{bg}_bg.jpg" alt=""><div class="shade"></div><div style="position:absolute;inset:0;background:rgba(10,11,14,.55)"></div>' if bg else '<div class="fill"></div>')
        if head:
            ex += self.block(self.label(head, 0, 0, 34, "mono dim", 1600, "center"), t0 + 0.05, 160, 250)
        ex += '<div style="position:absolute;left:330px;top:538px;width:1260px;height:4px;background:rgba(243,239,230,.22)"></div>'
        for i, (yr, stt) in enumerate(zip(("1999", "2021", "2026"), states)):
            x = 420 + i * 540
            nid = self.uid("k")
            ex += (f'<div id="{nid}" style="position:absolute;left:{x - 34}px;top:506px;width:68px;height:68px;border-radius:50%;'
                   f'border:4px solid {AMBER};background:{GROUND}"></div>')
            ex += self.label(yr, x - 200, 400, 76, "serif n", 400, "center")
            ex += self.label("EXIT " + str(i + 1), x - 200, 360, 24, "mono dim", 400, "center")
            if stt in ("lit",):
                self.js.append(f'tl.set("#{nid}",{{background:"{AMBER}",boxShadow:"0 0 40px rgba(230,169,78,.7)"}},{r2(t0)});')
            elif stt == "on":
                self.js.append(f'tl.fromTo("#{nid}",{{background:"{GROUND}",boxShadow:"0 0 0 rgba(230,169,78,0)"}},{{background:"{AMBER}",boxShadow:"0 0 40px rgba(230,169,78,.7)",duration:0.35,ease:"power2.out"}},{r2(cue[i])});')
            elif stt == "blink":
                self.js.append(f'tl.fromTo("#{nid}",{{background:"{GROUND}"}},{{background:"{AMBER}",duration:0.45,ease:"sine.inOut",repeat:{max(1, int((t1 - cue[i]) / 0.45))},yoyo:true}},{r2(cue[i])});')
            if subs[i]:
                ex += self.block(self.label(subs[i], 0, 0, 34, "mono a" if subs[i] != "?" else "mono n", 400, "center"), cue[i] + 0.15, x - 200, 610)
        return self.clip(t0, t1, ex)

    def build(self):
        body = "\n    ".join(self.h)
        code = "\n      ".join(self.js)
        return f"""<template>
  <style>{CSS}</style>
  <div id="root" data-composition-id="{self.id}" data-width="1920" data-height="1080">
    {body}
  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
      {code}
      window.__timelines["{self.id}"] = tl;
    }})();
  </script>
</template>
"""


from scenes import SCENES, SFX  # noqa: E402


def main():
    (HF / "compositions").mkdir(parents=True, exist_ok=True)
    order = [s["id"] for s in script["scenes"]]
    hosts, fx = [], []
    for i, sid in enumerate(order):
        if ONLY and sid not in ONLY:
            continue
        era, fn = SCENES[sid]
        first = i == 0
        sc = Scene(sid, era, first)
        fn(sc)
        sh = 0 if first else JL
        for kind, tt in SFX.get(sid, lambda s: [])(sc):
            fx.append({"kind": kind, "t": round(TL[sid]["start"] + sh + tt, 3)})
        (HF / "compositions" / f"{sid}.html").write_text(sc.build(), encoding="utf-8")
        hosts.append((sid, TL[sid]["start"] + sh, sc.dur))
        print(f"{sid} {TL[sid]['start'] + sh:7.2f} +{TL[sid]['dur']:6.2f}  shots={sc.z}")
    off = hosts[0][1] if ONLY else 0
    total = (hosts[-1][1] + hosts[-1][2] - off) if ONLY else TOTAL
    host_html = "\n      ".join(
        f'<div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{r2(st - off)}" data-duration="{r2(min(du, total - (st - off)))}" data-track-index="{k + 1}" data-track-kind="graphics" data-width="1920" data-height="1080" style="z-index:{k + 1}"></div>'
        for k, (sid, st, du) in enumerate(hosts))
    audio = ""
    for nm, tr in (("vo_en", 40), ("music", 41), ("sfx", 42)):
        f = ("vo_test" if (ONLY and nm == "vo_en") else nm)
        if (HF / f"assets/audio/{f}.wav").exists():
            audio += f'\n      <audio id="{nm}" class="clip" src="assets/audio/{f}.wav" data-start="0" data-duration="{r2(total)}" data-track-index="{tr}" data-volume="1"></audio>'
    (HF / "index.html").write_text(f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="lib/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: {GROUND}; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{r2(total)}" data-width="1920" data-height="1080">
      {host_html}{audio}
      <div id="grain" style="position:absolute;left:-60px;top:-60px;width:2040px;height:1200px;background:url(assets/img/grain.png);opacity:.06;mix-blend-mode:overlay;z-index:990;pointer-events:none"></div>
      <div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 46%,rgba(0,0,0,0) 60%,rgba(0,0,0,.28) 100%);z-index:991;pointer-events:none"></div>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      (function(){{ var tl = gsap.timeline({{ paused: true }}); tl.to("#grain",{{x:43,y:-29,duration:{r2(total)},ease:"steps({int(total * 12)})"}},0); window.__timelines["main"] = tl; }})();
    </script>
  </body>
</html>
""", encoding="utf-8")
    json.dump({"total": total, "off": off, "only": ONLY, "scenes": [{"id": s, "start": st - off, "dur": du} for s, st, du in hosts], "fx": [dict(e, t=round(e["t"] - off, 3)) for e in fx]},
              open(ROOT / "build/audio_plan.json", "w"), indent=1)
    print(f"total {total:.1f}s  ({total / 60:.2f} min)")


if __name__ == "__main__":
    main()
