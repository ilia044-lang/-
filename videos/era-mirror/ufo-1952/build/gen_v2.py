#!/usr/bin/env python3
"""Era Mirror generator v2 (UFO 1952 re-edit, brief v2): hard cuts, no colour wipes, T3 radar, global 16 mm grain.
Based on gen.py. script.json + narration WAVs -> HyperFrames project (hf/index.html + hf/compositions/*.html).
Every on-screen time is derived from the real narration timing, so re-running after a new voice take re-syncs the film."""
import json, html, os, sys, wave, array, math, re
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
HF = ROOT / "hf_v2"
IMG = HF / "assets" / "img"
ONLY = sys.argv[1:]  # optional scene ids to build (style tests)
LINE_GAP, SCENE_GAP, LEAD, TAIL = 0.30, 0.75, 0.35, 0.8
# part 3: room around the real 1952 voices (brief §7 "let the voices breathe"), a beat before "Now open the file",
# and the end screen: s14 line 2 ("Subscribe") lands in the last 2.3 s, the 20 s before it stay clear (brief §3 s14).
PAUSE = {("s10", 3): 0.45, ("s10", 4): 0.35, ("s10", 6): 0.5, ("s10", 7): 0.35, ("s10", 8): 0.45, ("s10", 9): 0.35, ("s10", 10): 0.35,
         ("s11", 1): 0.5, ("s11", 2): 0.35, ("s13", 5): 0.5, ("s14", 2): 18.4}
SR = 24000
AMBER, CYAN, RED, INK, GROUND, PAPER = "#e6a94e", "#56c8f5", "#ff4b3a", "#f3efe6", "#0a0b0e", "#ece3cf"
ERA = {"a": AMBER, "c": CYAN, "n": INK}

script = json.load(open(ROOT / "script/script.json", encoding="utf-8"))
credits = json.load(open(ROOT / "assets/credits.json")) if (ROOT / "assets/credits.json").exists() else {}

# ---------------------------------------------------------------- timing
def wav_dur(p):
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()

timeline, t = [], LEAD
missing = 0
for sc in script["scenes"]:
    L, E, t0 = [], [], (t if timeline else 0.0)
    for i, line in enumerate(sc["lines"], 1):
        t += PAUSE.get((sc["id"], i), 0.0)
        p = ROOT / f"assets/audio/vo_en/{sc['id']}_{i:02d}.wav"
        if p.exists():
            d = wav_dur(p)
        else:
            d = max(0.7, len(line) / 15.5); missing += 1
        L.append(t - t0); E.append(t - t0 + d); t += d + LINE_GAP
    t += SCENE_GAP - LINE_GAP
    timeline.append({"id": sc["id"], "start": t0, "dur": t - t0, "L": L, "E": E})
# end card: the last line ("Subscribe to Era Mirror.") sits in the final ~2.3 s
timeline[-1]["dur"] = timeline[-1]["E"][-1] + 0.67
TOTAL = timeline[-1]["start"] + timeline[-1]["dur"]
TL = {x["id"]: x for x in timeline}
json.dump({"total": TOTAL, "scenes": timeline, "estimated_lines": missing}, open(ROOT / "build/timeline.json", "w"), indent=1)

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
.shot {{ position:absolute; left:0; top:0; width:1920px; height:1080px; overflow:hidden; }}
.in {{ position:absolute; left:0; top:0; width:1920px; height:1080px; }}
.fill {{ position:absolute; left:0; top:0; width:1920px; height:1080px; background:radial-gradient(ellipse at 28% 18%, #20232b 0%, #111318 38%, {GROUND} 78%); }}
.pbg {{ position:absolute; left:-120px; top:-70px; width:2160px; height:1220px; object-fit:cover; }}
.shade {{ position:absolute; left:0; top:0; width:1920px; height:1080px; background:radial-gradient(ellipse at 50% 45%, rgba(10,11,14,0) 30%, rgba(10,11,14,.82) 100%); }}
.pcard {{ position:absolute; box-shadow:0 40px 90px rgba(0,0,0,.65), 0 0 0 10px #efe8d8, 0 0 0 11px rgba(0,0,0,.4); background:#111; }}
.pcard img {{ display:block; width:100%; height:100%; object-fit:cover; }}
.cv {{ position:absolute; left:0; top:0; width:1920px; height:1080px; }}
.tx {{ position:absolute; line-height:1.12; }}
.tx .w {{ display:inline-block; white-space:pre; }}
.serif {{ font-family:'Playfair Display',serif; font-weight:700; letter-spacing:-.01em; }}
.mono {{ font-family:'IBM Plex Mono',monospace; font-weight:700; letter-spacing:.08em; text-transform:uppercase; }}
.a {{ color:{AMBER}; }} .c {{ color:{CYAN}; }} .n {{ color:{INK}; }} .r {{ color:{RED}; }} .dim {{ color:rgba(243,239,230,.62); }}
.hud {{ position:absolute; left:96px; top:64px; font-size:28px; font-weight:700; letter-spacing:.14em; text-transform:uppercase; padding:10px 18px 9px; border-left:6px solid currentColor; background:rgba(10,11,14,.72); }}
.src {{ position:absolute; left:96px; top:980px; font-size:28px; letter-spacing:.06em; color:rgba(243,239,230,.78); padding:8px 14px; background:rgba(10,11,14,.72); }}
.src b {{ color:{INK}; font-weight:700; }}
.cred {{ position:absolute; right:96px; top:70px; font-size:17px; letter-spacing:.04em; color:rgba(243,239,230,.6); padding:6px 10px; background:rgba(10,11,14,.6); text-align:right; }}
.recon {{ position:absolute; right:96px; top:64px; font-size:28px; font-weight:700; letter-spacing:.16em; padding:9px 16px 8px; border:2px solid rgba(243,239,230,.7); color:{INK}; background:rgba(10,11,14,.6); }}
.recon2 {{ position:absolute; left:96px; bottom:60px; font-size:20px; font-weight:700; letter-spacing:.18em; padding:6px 12px; border:1.5px solid rgba(243,239,230,.55); color:rgba(243,239,230,.8); background:rgba(5,10,7,.6); text-transform:uppercase; }}
.flood {{ position:absolute; left:0; top:0; width:1920px; height:1080px; }}
.paper {{ position:absolute; background:{PAPER}; color:#1c1a16; box-shadow:0 50px 110px rgba(0,0,0,.7); padding:64px 72px; font-family:'IBM Plex Mono',monospace; font-weight:400; font-size:30px; line-height:1.5; }}
.paper .ph {{ font-size:28px; letter-spacing:.12em; text-transform:uppercase; color:#5a5346; border-bottom:2px solid #5a5346; padding-bottom:14px; margin-bottom:26px; font-weight:700; }}
.paper .pl {{ margin-bottom:14px; }}
.paper .hl {{ background-image:linear-gradient(rgba(255,75,58,.42),rgba(255,75,58,.42)); background-repeat:no-repeat; background-position:0 60%; background-size:0% 78%; font-weight:700; }}
.row {{ position:absolute; left:160px; width:1600px; height:108px; }}
.row .k {{ position:absolute; left:0; top:0; width:330px; font-size:28px; line-height:1.25; letter-spacing:.1em; color:rgba(243,239,230,.6); text-transform:uppercase; font-weight:700; padding-top:8px; }}
.row .l, .row .rr {{ position:absolute; top:0; width:610px; font-family:'Playfair Display',serif; font-weight:700; font-size:44px; line-height:1.14; }}
.row .l {{ left:360px; color:{AMBER}; }} .row .rr {{ left:1010px; color:{CYAN}; }}
.rule {{ position:absolute; height:2px; background:rgba(243,239,230,.28); }}
.bar {{ position:absolute; }}
.sil {{ position:absolute; }}
"""

class Scene:
    def __init__(self, sid, era, nxt_era):
        self.id, self.era, self.nxt = sid, era, nxt_era
        tl = TL[sid]
        self.dur, self.L, self.E = tl["dur"], tl["L"], tl["E"]
        self.h, self.js, self.n, self.z = [], [], 0, 1
    def uid(self, p="e"):
        self.n += 1
        return f"{self.id}-{p}{self.n}"
    def l(self, i):
        return self.L[i - 1]
    def e(self, i):
        return self.E[min(i, len(self.E)) - 1]
    def end(self, i):
        """time the next line starts (or scene end)"""
        return self.L[i] if i < len(self.L) else self.dur
    # ---- primitives
    def clip(self, t0, t1, inner, fade=0.0, cls="shot", hold=0.15):
        """A full-frame shot. It stays `hold` seconds under the next shot so cuts never show the ground."""
        cid = self.uid("s")
        t1 = min(self.dur, t1 + hold)
        self.z += 1
        self.h.append(f'<div id="{cid}" class="clip {cls}" data-start="{r2(t0)}" data-duration="{r2(t1 - t0)}" data-track-index="{self.z}" style="z-index:{self.z}"><div class="in" id="{cid}-in">{inner}</div></div>')
        if fade and not (self.id == "s01" and t0 < 0.05):
            self.js.append(f'tl.fromTo("#{cid}-in",{{opacity:0}},{{opacity:1,duration:{fade},ease:"power2.out"}},{r2(t0)});')
        return cid
    def over(self, t0, t1, inner, fade=0.25):
        """An overlay element (HUD, source chip, label): not full-frame."""
        cid = self.uid("o")
        self.z += 1
        t1 = min(self.dur, t1)
        self.h.append(f'<div id="{cid}" class="clip" data-start="{r2(t0)}" data-duration="{r2(t1 - t0)}" data-track-index="{self.z}" style="position:absolute;left:0;top:0;width:1920px;height:1080px;z-index:{500 + self.z}"><div id="{cid}-in" style="position:absolute;left:0;top:0;width:1920px;height:1080px">{inner}</div></div>')
        self.js.append(f'tl.fromTo("#{cid}-in",{{opacity:0}},{{opacity:1,duration:{fade},ease:"power2.out"}},{r2(t0)});')
        if t1 < self.dur - 0.05:
            self.js.append(f'tl.to("#{cid}-in",{{opacity:0,duration:0.18,ease:"power2.in"}},{r2(t1 - 0.19)});')
        return cid
    def hud(self, t0, t1, text, era=None):
        self.over(t0, t1, f'<div class="hud {era or self.era}">{esc(text)}</div>')
    def src(self, t0, t1, text):
        self.over(t0, t1, f'<div class="src" data-layout-allow-caption-zone><b>SOURCE</b> · {esc(text)}</div>')
    def recon(self, t0, t1):
        self.over(t0, t1, '<div class="recon">3D RECONSTRUCTION</div>')

    def words(self, text, t0, t1, x, y, w, size, cls="serif n", align="left", stagger=None, lh=1.12, hold_to=None, hi=None, hicls="a"):
        """Text block whose words arrive between t0 and t1 (spoken pace). Returns html; tweens are queued."""
        tid = self.uid("t")
        ws = text.split(" ")
        spans = []
        for i, wd in enumerate(ws):
            c = f' class="w {hicls}"' if hi and wd.strip('.,?!"“”').lower() in hi else ' class="w"'
            spans.append(f'<span{c} id="{tid}-{i}">{esc(wd)}{" " if i < len(ws) - 1 else ""}</span>')
        step = stagger if stagger else max(0.05, (t1 - t0) / max(1, len(ws)))
        for i in range(len(ws)):
            self.js.append(f'tl.fromTo("#{tid}-{i}",{{opacity:0,filter:"blur(8px)"}},{{opacity:1,filter:"blur(0px)",duration:0.2,ease:"power2.out"}},{r2(t0 + i * step)});')
        return f'<div id="{tid}" class="tx {cls}" style="left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;text-align:{align};line-height:{lh}">{"".join(spans)}</div>'

    def label(self, text, x, y, size=26, cls="mono n", w=1200, align="left"):
        return f'<div class="tx {cls}" style="left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;text-align:{align}">{esc(text)}</div>'

    def pop(self, sel_id, t, y=26, dur=0.5):
        self.js.append(f'tl.fromTo("#{sel_id}",{{opacity:0,y:{y}}},{{opacity:1,y:0,duration:{dur},ease:"expo.out"}},{r2(t)});')

    def block(self, inner, t, x=0, y=0):
        """wrap html so it appears at t"""
        bid = self.uid("b")
        self.pop(bid, t)
        return f'<div id="{bid}" style="position:absolute;left:{x}px;top:{y}px">{inner}</div>'

    # ---- shots
    def plate(self, t0, t1, slug, side="center", name=None, sub=None, era=None, extra="", tilt=(-5, 4), boxw=None, boxh=None, credit=True, focus="50% 30%"):
        """Archive photo as a tilted print floating over its own blurred copy (2.5D parallax)."""
        era = era or self.era
        size = imsize(slug)
        if not size:
            print("  ! missing image", slug)
            return self.clip(t0, t1, f'<div class="fill"></div>{extra}')
        bw = boxw or (1500 if side == "center" else 820)
        bh = boxh or (800 if side == "center" else 800)
        ar = size[0] / size[1]
        w, h = (bw, bw / ar) if bw / ar <= bh else (bh * ar, bh)
        if h < bh * 0.72 and side != "center":  # very wide image in a tall slot: crop to fill a bit
            h = bh * 0.72; w = min(bw, h * ar)
        x = {"center": (1920 - w) / 2, "left": 120 + (bw - w) / 2, "right": 1920 - 120 - bw + (bw - w) / 2}[side]
        y = (1080 - h) / 2 - 20
        cid = self.uid("p")
        d = t1 - t0 + 0.3
        lab = ""
        if name:
            lx = x if side != "center" else x
            lab = f'<div class="tx mono {era}" style="left:{lx:.0f}px;top:{y + h + 26:.0f}px;width:{max(w, 700):.0f}px;font-size:30px">{esc(name)}' + (f'<div class="dim" style="font-size:28px;margin-top:6px;letter-spacing:.04em;font-weight:400;text-transform:none">{esc(sub)}</div>' if sub else "") + "</div>"
        cr = ""
        if credit and slug in credits:
            c = credits[slug]
            who = c["artist"].replace("Unknown authorUnknown author", "Unknown author")[:60] or c["credit"][:60]
            cr = f'<div class="cred" data-layout-ignore>{esc(who)} · {esc(c["license"])}</div>'
        inner = (f'<img class="pbg" id="{cid}-bg" src="assets/img/{slug}_bg.jpg" alt=""><div class="shade"></div>'
                 f'<div class="pcard" id="{cid}" style="left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px"><img src="assets/img/{slug}_g.jpg" alt="" style="object-position:{focus}"></div>{lab}{cr}{extra}')
        sid = self.clip(t0, t1, inner)
        self.js.append(f'tl.fromTo("#{cid}-bg",{{x:-36,scale:1.04}},{{x:36,scale:1.1,duration:{r2(d)},ease:"none"}},{r2(t0)});')
        self.js.append(f'tl.fromTo("#{cid}",{{rotationY:{tilt[0]},rotationX:1.5,scale:0.985,transformPerspective:1500}},{{rotationY:{tilt[1]},rotationX:-1,scale:1.045,duration:{r2(d)},ease:"sine.inOut"}},{r2(t0)});')
        return sid

    def vid(self, t0, t1, src, media_start=0.0, rate=1.0, mode="full", era=None, extra="", credit=None, grade=True, push=(1.0, 1.08)):
        """Archival footage (muted b-roll). mode 'full' = full frame with a slow push-in; 'card' = tilted 3D print like plate()."""
        era = era or self.era
        vid_id = self.uid("v")
        tint = {"a": "rgba(230,169,78,.10)", "c": "rgba(86,200,245,.08)", "n": "rgba(0,0,0,0)"}[era]
        cr = f'<div class="cred" data-layout-ignore>{esc(credit)}</div>' if credit else ""
        filt = "filter:contrast(1.06) saturate(.85);" if grade else ""
        common = (f'class="clip" src="assets/vid/{src}" muted playsinline data-start="{r2(t0)}" data-duration="{r2(t1 - t0 + 0.3)}" '
                  f'data-media-start="{media_start:.2f}" data-playback-rate="{rate}" data-track-index="{self.z + 100}"')
        if mode == "full":
            inner = (f'<video id="{vid_id}" {common} style="position:absolute;left:0;top:0;width:1920px;height:1080px;object-fit:cover;{filt}"></video>'
                     f'<div class="flood" style="background:{tint}"></div><div class="shade" style="opacity:.7"></div>'
                     + ('<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(8,9,12,.82) 0%,rgba(8,9,12,.45) 24%,rgba(8,9,12,0) 42%)"></div>' if extra else '')
                     + f'{cr}{extra}')
            sid = self.clip(t0, t1, inner)
            self.js.append(f'tl.fromTo("#{vid_id}",{{scale:{push[0]}}},{{scale:{push[1]},duration:{r2(t1 - t0 + 0.3)},ease:"none"}},{r2(t0)});')
        else:
            inner = (f'<div class="fill"></div><div class="pcard" id="{vid_id}-c" style="left:260px;top:150px;width:1400px;height:788px">'
                     f'<video id="{vid_id}" {common} style="position:absolute;left:0;top:0;width:1400px;height:788px;object-fit:cover;{filt}"></video></div>{cr}{extra}')
            sid = self.clip(t0, t1, inner)
            self.tilt(f"{vid_id}-c", t0, t1 + 0.3, rot=(-6, 4), sc=(0.96, 1.03), rx=(2, -1))
        return sid

    # ---- radar scope (reconstruction): centred on Washington National, real coordinates
    PLACES = {"WHITE HOUSE": (38.8977, -77.0365), "CAPITOL": (38.8899, -77.0091), "NATIONAL AIRPORT": (38.8512, -77.0402),
              "ANDREWS AFB": (38.8108, -76.8670), "RIVERDALE": (38.9630, -76.9310), "HERNDON": (38.9696, -77.3861),
              "BOLLING AFB": (38.8430, -77.0160)}
    DC_EDGE = [(38.9955, -77.0410), (38.8930, -76.9094), (38.7916, -77.0390), (38.8467, -77.0350), (38.8790, -77.0450), (38.9001, -77.0680), (38.9346, -77.1197), (38.9955, -77.0410)]
    def rxy(self, lat, lon, R=430, miles=20, cx=960, cy=540):
        c = self.PLACES["NATIONAL AIRPORT"]
        dx = (lon - c[1]) * 53.8; dy = (lat - c[0]) * 69.0
        k = R / miles
        return cx + dx * k, cy - dy * k
    def radar(self, t0, t1, blips=(), labels=("WHITE HOUSE", "CAPITOL", "NATIONAL AIRPORT", "ANDREWS AFB"), miles=20, extra="", period=4.0, zoom=(1.0, 1.06), clock=None, focus=None, lock=None, ease="sine.inOut"):
        """v2: focus=(lat,lon) puts the camera move on that point (push on a blip / pull back from it).
        lock=(lat,lon,t_on,t_break or None): amber lock-on brackets over a point, optionally breaking."""
        """Green PPI scope. blips: dicts {lat,lon,t (sec from t0), out (optional), to:(lat,lon,dur) optional}."""
        R, cx, cy = 430, 960, 540
        rid = self.uid("r")
        G = "#39FF7A"
        rings = "".join(f'<div style="position:absolute;left:{cx - R * f:.0f}px;top:{cy - R * f:.0f}px;width:{2 * R * f:.0f}px;height:{2 * R * f:.0f}px;border-radius:50%;border:1.5px solid rgba(57,255,122,{.35 if f == 1 else .16})"></div>' for f in (0.25, 0.5, 0.75, 1.0))
        cross = (f'<div style="position:absolute;left:{cx - R}px;top:{cy}px;width:{2 * R}px;height:1px;background:rgba(57,255,122,.14)"></div>'
                 f'<div style="position:absolute;left:{cx}px;top:{cy - R}px;width:1px;height:{2 * R}px;background:rgba(57,255,122,.14)"></div>')
        pts = " ".join(f"{self.rxy(a, b, R, miles)[0]:.1f},{self.rxy(a, b, R, miles)[1]:.1f}" for a, b in self.DC_EDGE)
        edge = f'<svg style="position:absolute;left:0;top:0" width="1920" height="1080"><polygon points="{pts}" fill="rgba(57,255,122,.05)" stroke="rgba(57,255,122,.38)" stroke-width="2" stroke-dasharray="6 6"/></svg>'
        labs = ""
        OFF = {"CAPITOL": (14, 8), "WHITE HOUSE": (-180, -30), "BOLLING AFB": (14, 6), "NATIONAL AIRPORT": (16, -8)}
        for nm in labels:
            x, y = self.rxy(*self.PLACES[nm], R, miles)
            ox, oy = OFF.get(nm, (14, -14))
            if miles <= 8 and nm == "WHITE HOUSE": ox, oy = (-176, -14)
            labs += (f'<div style="position:absolute;left:{x - 6:.0f}px;top:{y - 6:.0f}px;width:12px;height:12px;border:2px solid rgba(243,239,230,.9);transform:rotate(45deg)"></div>'
                     f'<div class="tx mono" style="left:{x + ox:.0f}px;top:{y + oy:.0f}px;width:400px;font-size:21px;color:rgba(243,239,230,.9);text-shadow:0 0 6px #000">{esc(nm)}</div>')
        mi = f'<div class="tx mono" style="left:{cx + R - 120}px;top:{cy + 6}px;width:200px;font-size:16px;color:rgba(57,255,122,.6)">{miles} MI</div>'
        sweep = (f'<div id="{rid}-sw" style="position:absolute;left:{cx - R}px;top:{cy - R}px;width:{2 * R}px;height:{2 * R}px;border-radius:50%;'
                 f'background:conic-gradient(from 0deg, rgba(57,255,122,.55) 0deg, rgba(57,255,122,.16) 14deg, rgba(57,255,122,0) 70deg, rgba(57,255,122,0) 360deg)"></div>')
        d = t1 - t0 + 0.3
        self.js.append(f'tl.fromTo("#{rid}-sw",{{rotation:0}},{{rotation:{360 * d / period:.1f},duration:{r2(d)},ease:"none"}},{r2(t0)});')
        bl = ""
        for i, b in enumerate(blips):
            x, y = self.rxy(b["lat"], b["lon"], R, miles)
            bid = f"{rid}-b{i}"
            bl += (f'<div id="{bid}" style="position:absolute;left:{x - 17:.0f}px;top:{y - 17:.0f}px;width:34px;height:34px;opacity:0">'
                   f'<div id="{bid}-c" style="position:absolute;inset:0;border-radius:50%;background:radial-gradient(circle,#eaffef 0%,{G} 22%,rgba(57,255,122,.5) 45%,rgba(57,255,122,0) 72%)"></div></div>')
            self.js.append(f'tl.fromTo("#{bid}-c",{{opacity:1}},{{opacity:0.45,duration:{period * 0.9:.2f},ease:"power1.in",repeat:{int(d / period) + 1},repeatDelay:{period * 0.1:.2f}}},{r2(t0 + b.get("t", 0.3))});')
            ta = t0 + b.get("t", 0.3)
            self.js.append(f'tl.fromTo("#{bid}",{{opacity:0,scale:0.4}},{{opacity:1,scale:1,duration:0.35,ease:"power2.out"}},{r2(ta)});')
            if "to" in b:
                x2, y2 = self.rxy(b["to"][0], b["to"][1], R, miles)
                self.js.append(f'tl.to("#{bid}",{{x:{x2 - x:.0f},y:{y2 - y:.0f},duration:{b["to"][2]},ease:"{b.get("ease", "none")}"}},{r2(ta + 0.35)});')
            if "out" in b:
                self.js.append(f'tl.to("#{bid}",{{opacity:0,duration:0.25}},{r2(t0 + b["out"])});')
        gid = self.uid("g")
        inner = (f'<div class="fill" style="background:#050A07"></div>'
                 f'<div id="{gid}" style="position:absolute;left:0;top:0;width:1920px;height:1080px">'
                 f'<div style="position:absolute;left:{cx - R}px;top:{cy - R}px;width:{2 * R}px;height:{2 * R}px;border-radius:50%;background:radial-gradient(circle,rgba(20,60,30,.55),rgba(4,18,10,.9));box-shadow:0 0 0 14px #101410, 0 0 0 16px rgba(57,255,122,.25), 0 30px 120px rgba(0,0,0,.8)"></div>'
                 f'<div style="position:absolute;left:0;top:0;width:1920px;height:1080px;clip-path:circle({R}px at {cx}px {cy}px)">{rings}{cross}{edge}{sweep}</div>{labs}{mi}{bl}</div>'
                 f'<div style="position:absolute;inset:0;background:repeating-linear-gradient(0deg,rgba(0,0,0,.12) 0 2px,rgba(0,0,0,0) 2px 4px);pointer-events:none"></div>'
                 f'<div class="recon2">RECONSTRUCTION</div>{extra}')
        sid = self.clip(t0, t1, inner)
        if focus:
            fx_, fy_ = self.rxy(focus[0], focus[1], R, miles); org = f"{fx_ / 19.2:.1f}% {fy_ / 10.8:.1f}%"
        else:
            org = "50% 50%"
        self.js.append(f'tl.fromTo("#{gid}",{{scale:{zoom[0]},transformOrigin:"{org}"}},{{scale:{zoom[1]},duration:{r2(d)},ease:"{ease}"}},{r2(t0)});')
        if lock:
            lx, ly = self.rxy(lock[0], lock[1], R, miles); lid = self.uid("L")
            br = "".join(f'<div style="position:absolute;{a}:0;{b}:0;width:22px;height:22px;border-{a}:4px solid #e6a94e;border-{b}:4px solid #e6a94e"></div>' for a, b in (("top", "left"), ("top", "right"), ("bottom", "left"), ("bottom", "right")))
            inner = inner.replace(f'<div id="{gid}" style="position:absolute;left:0;top:0;width:1920px;height:1080px">',
                                  f'<div id="{gid}" style="position:absolute;left:0;top:0;width:1920px;height:1080px"><div id="{lid}" style="position:absolute;left:{lx - 45:.0f}px;top:{ly - 45:.0f}px;width:90px;height:90px;opacity:0">{br}</div>', 1)
            self.h[-1] = self.h[-1].replace(f'<div id="{gid}" style="position:absolute;left:0;top:0;width:1920px;height:1080px">',
                                            f'<div id="{gid}" style="position:absolute;left:0;top:0;width:1920px;height:1080px"><div id="{lid}" style="position:absolute;left:{lx - 45:.0f}px;top:{ly - 45:.0f}px;width:90px;height:90px;opacity:0">{br}</div>', 1)
            self.js.append(f'tl.fromTo("#{lid}",{{opacity:0,scale:2.2}},{{opacity:1,scale:1,duration:0.35,ease:"power3.out"}},{r2(t0 + lock[2])});')
            if lock[3] is not None:
                self.js.append(f'tl.to("#{lid}",{{opacity:0,scale:1.6,duration:0.12,ease:"power1.in",repeat:3,yoyo:true}},{r2(t0 + lock[3])});tl.set("#{lid}",{{opacity:0}},{r2(t0 + lock[3] + 0.5)});')
        return sid

    def three(self, t0, t1, kind, cam, opts="{}", extra="", hold=0.3):
        cid = self.uid("c")
        d = t1 - t0 + hold
        sid = self.clip(t0, t1, f'<canvas class="cv" id="{cid}" width="1440" height="810"></canvas><div class="shade" style="opacity:.75"></div>{extra}', hold=hold)
        self.js.append(f'(function(){{var dr=EM3D.{kind}(document.getElementById("{cid}")),st={{t:0}},o=Object.assign({{cam:{json.dumps(cam)}}},{opts});var f=function(){{dr(st.t,o.fn?Object.assign({{}},o,o.fn(st.t)):o);}};tl.fromTo(st,{{t:0}},{{t:{r2(d)},duration:{r2(d)},ease:"none",onUpdate:f}},{r2(t0)});st.t=0;f();}})();')
        return sid

    def counter(self, t, frm, to, x, y, size, cls="serif n", w=1400, align="left", dur=1.4, pre="", suf="", dec=0, comma=True):
        cid = self.uid("n")
        fmt = f'v.toFixed({dec})' if not comma else f'Number(v.toFixed({dec})).toLocaleString("en-US",{{minimumFractionDigits:{dec},maximumFractionDigits:{dec}}})'
        self.js.append(f'(function(){{var el=document.getElementById("{cid}"),o={{v:{frm}}};var f=function(){{var v=o.v;el.textContent={json.dumps(pre)}+{fmt}+{json.dumps(suf)};}};tl.fromTo(o,{{v:{frm}}},{{v:{to},duration:{dur},ease:"power3.out",onUpdate:f}},{r2(t)});f();}})();')
        return f'<div id="{cid}" class="tx {cls}" style="left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;text-align:{align};font-variant-numeric:tabular-nums">{esc(pre)}{frm}{esc(suf)}</div>'

    def paper(self, header, lines, x, y, w, rot=(-2, 5), size=30, t_in=None):
        """Typeset excerpt on paper. lines: list of (text_with_[[highlight]], appear_t, highlight_t or None)"""
        pid = self.uid("d")
        out = [f'<div class="ph">{esc(header)}</div>']
        for i, (text, ta, th) in enumerate(lines):
            lid = f"{pid}-l{i}"
            if "[[" in text:
                parts = re.split(r"\[\[(.+?)\]\]", text)
                body = ""
                for j, part in enumerate(parts):
                    if j % 2 == 0:
                        body += esc(part)
                    else:
                        body += f'<span class="hl" id="{lid}-h{j}">{esc(part)}</span>'
                        if th is not None:
                            self.js.append(f'tl.fromTo("#{lid}-h{j}",{{backgroundSize:"0% 78%"}},{{backgroundSize:"100% 78%",duration:0.55,ease:"power2.out"}},{r2(th + (j // 2) * 1.3)});')
            else:
                body = esc(text)
            out.append(f'<div class="pl" id="{lid}">{body}</div>')
            self.js.append(f'tl.fromTo("#{lid}",{{opacity:0}},{{opacity:1,duration:0.25,ease:"power2.out"}},{r2(ta)});')
        return f'<div class="paper" id="{pid}" style="left:{x}px;top:{y}px;width:{w}px;font-size:{size}px">{"".join(out)}</div>', pid

    def tilt(self, el_id, t0, t1, rot=(-3, 4), sc=(0.97, 1.03), rx=(3, 0)):
        self.js.append(f'tl.fromTo("#{el_id}",{{rotationY:{rot[0]},rotationX:{rx[0]},scale:{sc[0]},transformPerspective:1600}},{{rotationY:{rot[1]},rotationX:{rx[1]},scale:{sc[1]},duration:{r2(t1 - t0)},ease:"sine.inOut"}},{r2(t0)});')

    def silhouette(self, x, y, h, era):
        """A generic figure outline. Used where no freely licensed photo exists; never a likeness."""
        col = ERA[era]
        w = h * 0.72
        return (f'<svg class="sil" style="left:{x}px;top:{y}px" width="{w:.0f}" height="{h:.0f}" viewBox="0 0 72 100">'
                f'<rect x="1" y="1" width="70" height="98" fill="rgba(243,239,230,.05)" stroke="{col}" stroke-width="0.6"/>'
                f'<circle cx="36" cy="36" r="15" fill="rgba(243,239,230,.2)"/><path d="M8 99 C8 70 22 58 36 58 C50 58 64 70 64 99 Z" fill="rgba(243,239,230,.2)"/></svg>')

    def build(self):
        flood_in = f'<div id="{self.id}-fi" class="flood" style="background:{ERA[self.era]};z-index:900" data-layout-ignore></div>'
        flood_out = f'<div id="{self.id}-fo" class="flood" style="background:{ERA[self.nxt]};z-index:901" data-layout-ignore></div>' if self.nxt else ""
        first = self.id == "s01"
        if first:
            flood_in = f'<div id="{self.id}-fi" class="flood" style="background:{ERA[self.era]};z-index:900;opacity:0" data-layout-ignore></div>'
        js = [] if first else [f'tl.fromTo("#{self.id}-fi",{{scaleX:1,transformOrigin:"100% 50%"}},{{scaleX:0,duration:0.5,ease:"expo.out"}},0);']
        if self.nxt:
            js.append(f'tl.fromTo("#{self.id}-fo",{{scaleX:0,transformOrigin:"0% 50%"}},{{scaleX:1,duration:0.3,ease:"power3.in"}},{r2(self.dur - 0.3)});')
        else:
            js.append(f'tl.set("#{self.id}-fi",{{opacity:0}},{r2(self.dur)});')
        flood_in = flood_out = ""; js = []
        body = "\n    ".join(self.h)
        code = "\n      ".join(self.js + js)
        return f"""<template>
  <style>{CSS}</style>
  <div id="root" data-composition-id="{self.id}" data-width="1920" data-height="1080">
    {body}
    {flood_in}{flood_out}
  </div>
  <script src="lib/em3d.js"></script>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
      {code}
      window.__timelines["{self.id}"] = tl;
    }})();
  </script>
</template>
"""

from scenes_v2 import SCENES, SFX  # noqa: E402  (scene functions use the Scene API above)

def main():
    (HF / "compositions").mkdir(exist_ok=True)
    order = [s["id"] for s in script["scenes"]]
    hosts = []
    fx = []
    for i, sid in enumerate(order):
        if ONLY and sid not in ONLY:
            continue
        era, fn = SCENES[sid]
        nxt = SCENES.get(order[i + 1], ("a",))[0] if i + 1 < len(order) else None
        sc = Scene(sid, era, nxt if not ONLY else None)
        fn(sc)
        for kind, tt in SFX.get(sid, lambda s: [])(sc):
            fx.append({"kind": kind, "t": round(TL[sid]["start"] + tt, 3)})
        fx.append({"kind": "whoosh", "t": round(TL[sid]["start"], 3)} if i else {"kind": "none", "t": 0})
        (HF / "compositions" / f"{sid}.html").write_text(sc.build(), encoding="utf-8")
        hosts.append((sid, TL[sid]["start"], TL[sid]["dur"]))
        print(f"{sid} {TL[sid]['start']:7.2f} +{TL[sid]['dur']:6.2f}  shots={sc.z}")
    off = hosts[0][1] if ONLY else 0
    total = (hosts[-1][1] + hosts[-1][2] - off) if ONLY else TOTAL
    host_html = "\n      ".join(
        f'<div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{r2(st - off)}" data-duration="{r2(du)}" data-track-index="{k + 1}" data-track-kind="graphics" data-width="1920" data-height="1080" style="z-index:{k + 1}"></div>'
        for k, (sid, st, du) in enumerate(hosts))
    audio = ""
    if (HF / "assets/audio/vo_en.wav").exists() and not ONLY:
        audio += f'\n      <audio id="vo" class="clip" src="assets/audio/vo_en.wav" data-start="0" data-duration="{r2(total)}" data-track-index="40" data-volume="1"></audio>'
    if (HF / "assets/audio/vo_test.wav").exists() and ONLY:  # v2: s01-s04 cut
        audio += f'\n      <audio id="vo" class="clip" src="assets/audio/vo_test.wav" data-start="0" data-duration="{r2(total)}" data-track-index="40" data-volume="1"></audio>'
    if (HF / "assets/audio/music.wav").exists():
        audio += f'\n      <audio id="music" class="clip" src="assets/audio/music.wav" data-start="0" data-duration="{r2(total)}" data-track-index="41" data-volume="1"></audio>'
    if (HF / "assets/audio/sfx.wav").exists():
        audio += f'\n      <audio id="sfx" class="clip" src="assets/audio/sfx.wav" data-start="0" data-duration="{r2(total)}" data-track-index="42" data-volume="1"></audio>'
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
      <div id="grain" style="position:absolute;left:-60px;top:-60px;width:2040px;height:1200px;background:url(assets/img/grain.png);opacity:.07;mix-blend-mode:overlay;z-index:990;pointer-events:none"></div>
      <div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 46%,rgba(0,0,0,0) 58%,rgba(0,0,0,.32) 100%);z-index:991;pointer-events:none"></div>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      (function(){{ var tl = gsap.timeline({{ paused: true }}); tl.to("#grain",{{x:43,y:-29,duration:{r2(total)},ease:"steps({int(total * 12)})"}},0); window.__timelines["main"] = tl; }})();
    </script>
  </body>
</html>
""", encoding="utf-8")
    json.dump({"total": total, "only": ONLY, "eras": [{"id": s, "era": SCENES[s][0], "start": TL[s]["start"] - off, "dur": TL[s]["dur"]} for s, _, _ in [(h[0], 0, 0) for h in hosts]], "fx": [dict(e, t=round(e["t"] - off, 3)) for e in fx]}, open(ROOT / "build/audio_plan_v2.json", "w"), indent=1)
    if not ONLY:
        json.dump({"total": TOTAL, "eras": [{"id": s, "era": SCENES[s][0], "start": TL[s]["start"], "dur": TL[s]["dur"]} for s in order], "fx": fx}, open(ROOT / "build/audio_plan.json", "w"), indent=1)
    print(f"total {total:.1f}s  ({total / 60:.2f} min)  estimated lines: {missing}")

if __name__ == "__main__":
    main()
