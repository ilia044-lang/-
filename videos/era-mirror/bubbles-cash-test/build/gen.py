#!/usr/bin/env python3
"""Era Mirror: "Bubbles Don't Pop When They're Expensive". script.json + per-line narration WAVs -> HyperFrames project (hf/).
Every on-screen time comes from the real narration timing, so a new voice take re-syncs the film.
Look (production plan): navy #0C1018, cream #EFE6D2, amber #FFB000 (cash / fuel), red #E0402E (losses), grey #8C96A5.
Anton for big numbers and chapter titles, Playfair Display for quotes and headlines, Barlow Condensed for labels.
Usage: python3 build/gen.py [scene ids]   (ids = style test of only those chapters)"""
import json, html, sys, wave, math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HF = ROOT / "hf"
VO = ROOT / "assets/audio/vo"
ONLY = sys.argv[1:]
LEAD, CARD, LINE_GAP, SCENE_GAP, END_SCREEN = 1.4, 2.8, 0.34, 0.9, 20.0
# extra air (s) before a line, on top of the script's [beat] pauses
EXTRA = {("c1", 9): 1.0, ("c2", 11): 0.4, ("c2", 12): 0.3, ("c2", 15): 0.9, ("c3", 8): 0.3, ("c3", 9): 0.3, ("c4", 13): 0.3, ("c4", 14): 0.9,
         ("c5", 10): 0.5, ("c5", 11): 0.6, ("c6", 21): 0.2, ("c7", 10): 0.5, ("c7", 20): 0.6}
TITLE_HOLD = 3.6   # cold open: title card after the last line
NAVY, CREAM, AMBER, RED, GREY = "#0C1018", "#EFE6D2", "#FFB000", "#E0402E", "#8C96A5"

script = json.load(open(ROOT / "script/script.json", encoding="utf-8"))
DATA = json.load(open(ROOT / "assets/data/chart_data.json"))

def wav_dur(p):
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()

# ---------------------------------------------------------------- timing
timeline, t, missing = [], 0.0, 0
for k, sc in enumerate(script["scenes"]):
    t0 = t
    t += LEAD if k == 0 else CARD
    L, E = [], []
    for i, line in enumerate(sc["lines"], 1):
        t += line["pause"] + EXTRA.get((sc["id"], i), 0.0)
        p = VO / f"{sc['id']}_{i:02d}.wav"
        if p.exists():
            d = wav_dur(p)
        else:
            d = max(0.8, len(line["say"]) / 15.0); missing += 1
        L.append(t - t0); E.append(t - t0 + d); t += d + LINE_GAP
    t += SCENE_GAP - LINE_GAP
    if k == 0:
        t += TITLE_HOLD
    if k == len(script["scenes"]) - 1:
        t = t0 + E[-1] + END_SCREEN
    timeline.append({"id": sc["id"], "title": sc["title"], "start": round(t0, 3), "dur": round(t - t0, 3), "L": L, "E": E})
TOTAL = timeline[-1]["start"] + timeline[-1]["dur"]
TL = {x["id"]: x for x in timeline}

def r2(x):
    return f"{x:.3f}"

esc = html.escape

FONTS = """
@font-face { font-family:'Anton'; src:url('assets/fonts/Anton-Regular.ttf'); }
@font-face { font-family:'Barlow Condensed'; src:url('assets/fonts/BarlowCondensed-SemiBold.ttf'); font-weight:600; }
@font-face { font-family:'Barlow Condensed'; src:url('assets/fonts/BarlowCondensed-ExtraBold.ttf'); font-weight:800; }
@font-face { font-family:'Playfair Display'; src:url('assets/fonts/PlayfairDisplay.ttf'); font-weight:400 900; font-style:normal; }
@font-face { font-family:'Playfair Display'; src:url('assets/fonts/PlayfairDisplay-Italic.ttf'); font-weight:400 900; font-style:italic; }
"""

CSS = FONTS + f"""
#root {{ position:absolute; inset:0; background:{NAVY}; overflow:hidden; color:{CREAM}; font-family:'Barlow Condensed',sans-serif; }}
.shot, .ov {{ position:absolute; left:0; top:0; width:1920px; height:1080px; overflow:hidden; }}
.in {{ position:absolute; left:0; top:0; width:1920px; height:1080px; }}
.bg {{ position:absolute; inset:0; background:radial-gradient(ellipse at 50% 40%, #151b28 0%, {NAVY} 70%); }}
.black {{ position:absolute; inset:0; background:#000; }}
.ab {{ position:absolute; }}
.anton {{ font-family:'Anton',sans-serif; font-weight:400; letter-spacing:.01em; line-height:1; }}
.serif {{ font-family:'Playfair Display',serif; font-weight:700; }}
.ital {{ font-family:'Playfair Display',serif; font-style:italic; font-weight:500; }}
.lab {{ font-family:'Barlow Condensed',sans-serif; font-weight:600; letter-spacing:.12em; text-transform:uppercase; }}
.labx {{ font-family:'Barlow Condensed',sans-serif; font-weight:800; letter-spacing:.08em; text-transform:uppercase; }}
.cr {{ color:{CREAM}; }} .am {{ color:{AMBER}; }} .rd {{ color:{RED}; }} .gy {{ color:{GREY}; }} .nv {{ color:{NAVY}; }}
.w {{ display:inline-block; white-space:pre; }}
.odo {{ display:inline-flex; align-items:flex-start; overflow:hidden; height:1em; line-height:1; vertical-align:top; }}
.odo .col {{ display:flex; flex-direction:column; flex-shrink:0; align-self:flex-start; }}
.odo .col span, .odo .st {{ display:block; height:1em; line-height:1; }}
.chip {{ position:absolute; left:84px; bottom:54px; font-size:24px; letter-spacing:.1em; color:{GREY}; text-transform:uppercase; font-weight:600; }}
.chip b {{ color:{CREAM}; font-weight:800; }}
.photo-cr {{ position:absolute; right:84px; bottom:54px; font-size:22px; letter-spacing:.08em; color:rgba(239,230,210,.6); text-transform:uppercase; font-weight:600; }}
.scan {{ position:absolute; inset:0; background:repeating-linear-gradient(0deg, rgba(0,0,0,.05) 0px, rgba(0,0,0,.05) 2px, rgba(0,0,0,0) 2px, rgba(0,0,0,0) 4px); pointer-events:none; }}
.page {{ position:absolute; background:#EDE4CF; color:#1b1a17; box-shadow:0 60px 120px rgba(0,0,0,.6); font-family:'Playfair Display',serif; }}
.rule {{ position:absolute; background:rgba(239,230,210,.25); height:2px; }}
"""

TINT = {"2000": "rgba(255,170,70,.07)", "2005": "rgba(70,130,210,.08)", "2026": "rgba(0,0,0,0)", "lift": "rgba(255,240,210,.035)"}


class Scene:
    def __init__(self, sid, era):
        tl = TL[sid]
        self.id, self.era, self.dur, self.L, self.E = sid, era, tl["dur"], tl["L"], tl["E"]
        self.h, self.js, self.n, self.z, self.sfx = [], [], 0, 1, []

    # ---- timing
    def l(self, i):
        return self.L[i - 1]

    def e(self, i):
        return self.E[i - 1]

    def nxt(self, i):
        return self.L[i] if i < len(self.L) else self.dur

    def uid(self, p="e"):
        self.n += 1
        return f"{self.id}-{p}{self.n}"

    def fx(self, kind, t, gain=1.0):
        self.sfx.append((kind, round(t, 3), gain))

    # ---- clips
    def shot(self, t0, t1, inner, fade=0.0, hold=0.2, push=None, tint=True):
        """Full-frame shot; stays `hold` s under the next one so a cut never shows the ground. push=(s0,s1) slow push-in."""
        cid = self.uid("s")
        t1 = min(self.dur, t1 + hold)
        self.z += 1
        scan = '<div class="scan"></div>' if (tint and self.era == "2000") else ""
        tnt = f'<div class="ab" style="inset:0;background:{TINT[self.era]}"></div>' if tint else ""
        self.h.append(f'<div id="{cid}" class="clip shot" data-start="{r2(t0)}" data-duration="{r2(t1 - t0)}" data-track-index="{self.z}" style="z-index:{self.z}">'
                      f'<div class="in" id="{cid}-in">{inner}</div>{tnt}{scan}</div>')
        if fade:
            self.js.append(f'tl.fromTo("#{cid}-in",{{opacity:0}},{{opacity:1,duration:{fade},ease:"power1.out"}},{r2(t0)});')
        if push:
            self.js.append(f'tl.fromTo("#{cid}-in",{{scale:{push[0]}}},{{scale:{push[1]},duration:{r2(t1 - t0)},ease:"none"}},{r2(t0)});')
        return cid

    def over(self, t0, t1, inner, fade=0.3, out=0.25):
        cid = self.uid("o")
        t1 = min(self.dur, t1)
        self.z += 1
        self.h.append(f'<div id="{cid}" class="clip ov" data-start="{r2(t0)}" data-duration="{r2(t1 - t0)}" data-track-index="{self.z}" style="z-index:{400 + self.z}">'
                      f'<div class="in" id="{cid}-in">{inner}</div></div>')
        self.js.append(f'tl.fromTo("#{cid}-in",{{opacity:0}},{{opacity:1,duration:{fade},ease:"power1.out"}},{r2(t0)});')
        if out and t1 < self.dur - 0.05:
            self.js.append(f'tl.to("#{cid}-in",{{opacity:0,duration:{out},ease:"power1.in"}},{r2(t1 - out)});')
        return cid

    # ---- tween helpers
    def show(self, el, t, dur=0.5, y=18, x=0):
        self.js.append(f'tl.fromTo("#{el}",{{opacity:0,y:{y},x:{x}}},{{opacity:1,y:0,x:0,duration:{dur},ease:"power2.out"}},{r2(t)});')

    def hide(self, el, t, dur=0.4):
        self.js.append(f'tl.to("#{el}",{{opacity:0,duration:{dur},ease:"power1.in"}},{r2(t)});')

    def tw(self, el, t, dur, frm, to, ease="power2.inOut"):
        self.js.append(f'tl.fromTo("#{el}",{frm},{dict_js(to, dur, ease)},{r2(t)});')

    def to(self, el, t, dur, to, ease="power2.inOut"):
        self.js.append(f'tl.to("#{el}",{dict_js(to, dur, ease)},{r2(t)});')

    def draw(self, el, t, dur, ease="power1.inOut"):
        self.js.append(f'tl.fromTo("#{el}",{{attr:{{"stroke-dashoffset":1}}}},{{attr:{{"stroke-dashoffset":0}},duration:{r2(dur)},ease:"{ease}"}},{r2(t)});')

    # ---- elements (return html)
    def el(self, inner, x, y, w=None, cls="", style="", t=None, dur=0.5, dy=18, eid=None):
        eid = eid or self.uid("x")
        ws = f"width:{w}px;" if w else ""
        if t is not None:
            self.show(eid, t, dur, dy)
        return f'<div id="{eid}" class="ab {cls}" style="left:{x}px;top:{y}px;{ws}{style}">{inner}</div>'

    def text(self, s, x, y, size, cls="lab cr", w=None, align="left", t=None, dur=0.5, dy=18, style="", eid=None):
        return self.el(esc(s), x, y, w, cls, f"font-size:{size}px;text-align:{align};{style}", t, dur, dy, eid)

    def words(self, s, t0, t1, x, y, w, size, cls="serif cr", align="left", hi=(), hicls="am", lh=1.15):
        tid = self.uid("t")
        ws = s.split(" ")
        step = max(0.06, (t1 - t0) / max(1, len(ws)))
        spans = []
        for i, wd in enumerate(ws):
            key = wd.strip('.,?!:;"\u201c\u201d\u2019\'').lower()
            c = f"w {hicls}" if key in hi else "w"
            spans.append(f'<span class="{c}" id="{tid}-{i}">{esc(wd)}{" " if i < len(ws) - 1 else ""}</span>')
            self.js.append(f'tl.fromTo("#{tid}-{i}",{{opacity:0,y:10}},{{opacity:1,y:0,duration:0.32,ease:"power2.out"}},{r2(t0 + i * step)});')
        return f'<div id="{tid}" class="ab {cls}" style="left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;text-align:{align};line-height:{lh}">{"".join(spans)}</div>'

    def typed(self, s, t0, x, y, size, cls="lab cr", cps=14, w=None, align="left", tick=True):
        """Typewriter: characters appear one by one (cps chars/s)."""
        tid = self.uid("ty")
        spans = []
        for i, ch in enumerate(s):
            spans.append(f'<span id="{tid}-{i}" style="opacity:0">{esc(ch)}</span>')
            self.js.append(f'tl.set("#{tid}-{i}",{{opacity:1}},{r2(t0 + i / cps)});')
        if tick:
            self.fx("type", t0, 1.0)
        ws = f"width:{w}px;" if w else ""
        return f'<div id="{tid}" class="ab {cls}" style="left:{x}px;top:{y}px;{ws}font-size:{size}px;text-align:{align};white-space:pre">{"".join(spans)}</div>'

    def odo(self, s, t0, dur=1.6, eid=None):
        """Rolling counter: every digit rolls up to its value; other characters are fixed."""
        eid = eid or self.uid("od")
        cols, k = [], 0
        digits = [c for c in s if c.isdigit()]
        nd = len(digits)
        di = 0
        for ch in s:
            if ch.isdigit():
                d = int(ch)
                turns = 1 + (di >= nd - 2)  # the last digits spin more
                strip = "".join(f"<span>{n % 10}</span>" for n in range(10 * (turns + 1)))
                cid = f"{eid}-c{k}"
                cols.append(f'<span class="col" id="{cid}">{strip}</span>')
                target = d + 10 * turns
                self.js.append(f'tl.fromTo("#{cid}",{{yPercent:0}},{{yPercent:{-100 * target / (10 * (turns + 1)):.4f},duration:{r2(dur * (0.75 + 0.25 * di / max(1, nd)))},ease:"power3.out"}},{r2(t0)});')
                k += 1; di += 1
            else:
                cols.append(f'<span class="st">{esc(ch)}</span>')
        self.js.append(f'tl.fromTo("#{eid}",{{opacity:0}},{{opacity:1,duration:0.25}},{r2(max(0, t0 - 0.2))});')
        return f'<span class="odo" id="{eid}">{"".join(cols)}</span>'

    def chip(self, t0, t1, s):
        self.over(t0, t1, f'<div class="chip"><b>SOURCE</b> \u00b7 {esc(s)}</div>')

    def photo(self, t0, t1, slug, focus="50% 40%", push=(1.0, 1.06), credit="Photo: Federal Reserve Board", drift=(0, 0), extra="", dim=0.0):
        """Full-frame archival photo with a slow push-in (3-6%)."""
        pid = self.uid("ph")
        inner = (f'<img id="{pid}" class="ab" src="assets/img/{slug}.jpg" alt="" style="left:-40px;top:-30px;width:2000px;height:1140px;object-fit:cover;object-position:{focus}">'
                 f'<div class="ab" style="inset:0;background:linear-gradient(180deg,rgba(12,16,24,0) 55%,rgba(12,16,24,.85) 100%)"></div>'
                 + (f'<div class="ab" style="inset:0;background:rgba(12,16,24,{dim})"></div>' if dim else "")
                 + (f'<div class="photo-cr">{esc(credit)}</div>' if credit else "") + extra)
        cid = self.shot(t0, t1, inner)
        self.js.append(f'tl.fromTo("#{pid}",{{scale:{push[0]},x:{drift[0]}}},{{scale:{push[1]},x:{drift[1]},duration:{r2(t1 - t0 + 0.3)},ease:"none"}},{r2(t0)});')
        return cid

    def portrait(self, t0, t1, slug, side="right", focus="50% 30%", credit="Photo: Federal Reserve Board", extra=""):
        """Tall portrait as a print on navy, slow push."""
        pid = self.uid("pt")
        x = 1060 if side == "right" else 140
        inner = (f'<div class="bg"></div><img class="ab" src="assets/img/{slug}_bg.jpg" alt="" style="inset:0;width:1920px;height:1080px;object-fit:cover;opacity:.55">'
                 f'<div id="{pid}" class="ab" style="left:{x}px;top:110px;width:700px;height:860px;overflow:hidden;box-shadow:0 50px 100px rgba(0,0,0,.6)">'
                 f'<img src="assets/img/{slug}.jpg" alt="" style="width:100%;height:100%;object-fit:cover;object-position:{focus}"></div>'
                 f'<div class="photo-cr">{esc(credit)}</div>{extra}')
        cid = self.shot(t0, t1, inner)
        self.js.append(f'tl.fromTo("#{pid}",{{scale:1.0}},{{scale:1.05,duration:{r2(t1 - t0 + 0.3)},ease:"none"}},{r2(t0)});')
        return cid

    def namecard(self, name, role, x, y, t, color=AMBER, size=86, w=1400):
        nid = self.uid("nc")
        bar = self.uid("nb")
        self.js.append(f'tl.fromTo("#{bar}",{{scaleY:0}},{{scaleY:1,duration:0.45,ease:"power2.out"}},{r2(t)});')
        self.show(f"{nid}-n", t + 0.15, 0.55, 0, -24)
        self.show(f"{nid}-r", t + 0.4, 0.5, 0, -18)
        return (f'<div class="ab" style="left:{x}px;top:{y}px;width:{w}px">'
                f'<div id="{bar}" class="ab" style="left:0;top:4px;width:8px;height:{size * 1.95:.0f}px;background:{color};transform-origin:50% 0"></div>'
                f'<div id="{nid}-n" class="ab anton cr" style="left:36px;top:0;font-size:{size}px;white-space:nowrap">{esc(name)}</div>'
                f'<div id="{nid}-r" class="ab lab gy" style="left:40px;top:{size * 1.18:.0f}px;font-size:{int(size * 0.42)}px;white-space:nowrap">{esc(role)}</div></div>')

    def chapter(self, num, title):
        """Chapter card on black, 0 .. CARD."""
        a, b = self.uid("cn"), self.uid("ct")
        inner = (f'<div class="black"></div>'
                 f'<div id="{a}" class="ab anton am" style="left:0;top:330px;width:1920px;text-align:center;font-size:210px">{esc(num)}</div>'
                 f'<div id="{b}" class="ab lab cr" style="left:0;top:600px;width:1920px;text-align:center;font-size:54px;letter-spacing:.2em">{esc(title)}</div>')
        self.shot(0, CARD - 0.05, inner, tint=False, hold=0.1)
        self.show(a, 0.15, 0.7, 20)
        self.show(b, 0.55, 0.7, 14)
        self.to(a, CARD - 0.55, 0.45, {"opacity": 0}, "power1.in")
        self.to(b, CARD - 0.55, 0.45, {"opacity": 0}, "power1.in")
        self.fx("card", 0.1, 1.0)

    # ---- charts
    def chart(self, pts, x, y, w, h, ymin, ymax, color=AMBER, sw=6, log=False, eid=None, xdom=None):
        """SVG line from [(date, value)]; returns (html, path_id, mapper)."""
        eid = eid or self.uid("ch")
        def tnum(d):
            yy, mm, dd = (int(v) for v in d.split("-"))
            return yy + (mm - 1) / 12 + (dd - 1) / 365
        x0, x1 = xdom or (tnum(pts[0][0]), tnum(pts[-1][0]))
        f = (lambda v: math.log(v)) if log else (lambda v: v)
        def mp(d, v):
            return (x + (tnum(d) - x0) / (x1 - x0) * w, y + h - (f(v) - f(ymin)) / (f(ymax) - f(ymin)) * h)
        path = "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in (mp(d, v) for d, v in pts))
        svg = (f'<svg class="ab" style="left:0;top:0" width="1920" height="1080" viewBox="0 0 1920 1080">'
               f'<path id="{eid}" d="{path}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg>')
        return svg, eid, mp

    def gauge(self, cx, cy, r, label, eid=None, ticks=("E", "", "", "", "F")):
        """Fuel gauge: half circle, amber needle. Returns (html, needle_id). Needle angle: -90 = E (left), +90 = F (right)."""
        eid = eid or self.uid("g")
        parts = [f'<path d="M{cx - r},{cy} A{r},{r} 0 0 1 {cx + r},{cy}" fill="none" stroke="rgba(239,230,210,.22)" stroke-width="{r * 0.11:.0f}"/>',
                 f'<path d="M{cx - r},{cy} A{r},{r} 0 0 1 {cx - r * math.cos(math.radians(30)):.1f},{cy - r * math.sin(math.radians(30)):.1f}" fill="none" stroke="{RED}" stroke-width="{r * 0.11:.0f}" opacity=".85"/>']
        for k in range(9):
            a = math.radians(180 - k * 22.5)
            r1, r2_ = r * 0.78, r * (0.66 if k % 2 == 0 else 0.72)
            parts.append(f'<line x1="{cx + r1 * math.cos(a):.1f}" y1="{cy - r1 * math.sin(a):.1f}" x2="{cx + r2_ * math.cos(a):.1f}" y2="{cy - r2_ * math.sin(a):.1f}" stroke="{CREAM}" stroke-width="{max(3, r * 0.018):.0f}" opacity=".75"/>')
        for k, tkn in enumerate(ticks):
            if not tkn:
                continue
            a = math.radians(180 - k * 45)
            rr = r * 0.5
            parts.append(f'<text x="{cx + rr * math.cos(a):.1f}" y="{cy - rr * math.sin(a) + r * 0.06:.1f}" fill="{CREAM}" font-family="Anton" font-size="{r * 0.17:.0f}" text-anchor="middle">{esc(tkn)}</text>')
        parts.append(f'<g id="{eid}"><line x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy - r * 0.86:.0f}" stroke="{AMBER}" stroke-width="{max(6, r * 0.035):.0f}" stroke-linecap="round"/></g>')
        parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r * 0.07:.0f}" fill="{AMBER}"/>')
        lab = f'<text x="{cx}" y="{cy + r * 0.26:.0f}" fill="{GREY}" font-family="Barlow Condensed" font-weight="600" font-size="{r * 0.12:.0f}" letter-spacing="4" text-anchor="middle">{esc(label.upper())}</text>' if label else ""
        return f'<svg class="ab" style="left:0;top:0" width="1920" height="1080" viewBox="0 0 1920 1080">{"".join(parts)}{lab}</svg>', eid

    def needle(self, nid, cx, cy, t, dur, a0, a1, ease="power2.inOut"):
        self.js.append(f'tl.fromTo("#{nid}",{{rotation:{a0},svgOrigin:"{cx} {cy}"}},{{rotation:{a1},svgOrigin:"{cx} {cy}",duration:{r2(dur)},ease:"{ease}"}},{r2(t)});')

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


def dict_js(to, dur, ease):
    items = ",".join(f"{k}:{json.dumps(v) if isinstance(v, str) else v}" for k, v in to.items())
    return f'{{{items},duration:{r2(dur)},ease:"{ease}"}}'


def main():
    from scenes import SCENES
    (HF / "compositions").mkdir(parents=True, exist_ok=True)
    order = [s["id"] for s in script["scenes"]]
    hosts, fx = [], []
    for sid in order:
        if ONLY and sid not in ONLY:
            continue
        era, fn = SCENES[sid]
        sc = Scene(sid, era)
        fn(sc)
        for kind, tt, g in sc.sfx:
            fx.append({"kind": kind, "t": round(TL[sid]["start"] + tt, 3), "gain": g, "scene": sid})
        (HF / "compositions" / f"{sid}.html").write_text(sc.build(), encoding="utf-8")
        hosts.append((sid, TL[sid]["start"], TL[sid]["dur"]))
        print(f"{sid} {TL[sid]['start']:7.2f} +{TL[sid]['dur']:6.2f}  clips={sc.z}")
    off = hosts[0][1] if ONLY else 0
    total = (hosts[-1][1] + hosts[-1][2] - off) if ONLY else TOTAL
    host_html = "\n      ".join(
        f'<div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{r2(st - off)}" data-duration="{r2(du)}" data-track-index="{k + 1}" data-width="1920" data-height="1080" style="z-index:{k + 1}"></div>'
        for k, (sid, st, du) in enumerate(hosts))
    audio = ""
    mix = HF / "assets/audio/mix.wav"
    if mix.exists():
        if ONLY:
            audio = f'\n      <audio id="mix" class="clip" src="assets/audio/mix.wav" data-start="0" data-media-start="{r2(off)}" data-duration="{r2(total)}" data-track-index="40" data-volume="1"></audio>'
        else:
            audio = f'\n      <audio id="mix" class="clip" src="assets/audio/mix.wav" data-start="0" data-duration="{r2(total)}" data-track-index="40" data-volume="1"></audio>'
    (HF / "index.html").write_text(f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="lib/gsap.min.js"></script>
    <style>
      {FONTS}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: {NAVY}; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{r2(total)}" data-width="1920" data-height="1080">
      {host_html}{audio}
      <div id="grain" style="position:absolute;left:-60px;top:-60px;width:2040px;height:1200px;background:url(assets/img/grain.png);opacity:.045;mix-blend-mode:overlay;z-index:990;pointer-events:none"></div>
      <div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 46%,rgba(0,0,0,0) 60%,rgba(0,0,0,.28) 100%);z-index:991;pointer-events:none"></div>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      (function(){{ var tl = gsap.timeline({{ paused: true }}); tl.to("#grain",{{x:43,y:-29,duration:{r2(total)},ease:"steps({int(total * 12)})"}},0); window.__timelines["main"] = tl; }})();
    </script>
  </body>
</html>
""", encoding="utf-8")
    plan = {"total": TOTAL, "scenes": timeline, "fx": fx}
    if not ONLY:
        json.dump(plan, open(ROOT / "build/timeline.json", "w"), indent=1)
    print(f"total {total:.1f}s ({total / 60:.2f} min)  estimated lines: {missing}")


if __name__ == "__main__":
    main()
