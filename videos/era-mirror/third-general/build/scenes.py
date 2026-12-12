"""Shot lists for "The Third General". Each function receives a Scene (see gen.py):
sc.l(i) = start of line i, sc.e(i) = end of line i, sc.end(i) = start of the next line.
Eras: "a" amber = the past (1974 to 2001), "c" cyan = now (2026), "n" neutral."""
import html
esc = html.escape


def fade_out(sc, inner, t):
    bid = sc.uid("f")
    sc.js.append(f'tl.fromTo("#{bid}",{{opacity:1}},{{opacity:0,duration:0.3,ease:"power2.in"}},{t:.3f});')
    return f'<div id="{bid}" style="position:absolute;left:0;top:0">{inner}</div>'


def stamp(sc, text, t, x, y, era, size=150):
    """Big date stamp that drops in."""
    return sc.block(sc.label(text, 0, 0, size, f"serif {era}", 1600), t, x, y)


def card3d(sc, t, x, y, w, h, top, big, era, sub=""):
    """A tilted 3D card that flips in (used for the leaders' record)."""
    cid = sc.uid("k")
    sc.js.append(f'tl.fromTo("#{cid}",{{rotationY:-80,opacity:0,transformPerspective:1400}},{{rotationY:-6,opacity:1,duration:0.8,ease:"expo.out"}},{t:.3f});')
    col = {"a": "#e6a94e", "c": "#56c8f5", "n": "#f3efe6", "r": "#ff4b3a"}[era]
    return (f'<div id="{cid}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border:2px solid {col};'
            f'background:linear-gradient(160deg,rgba(255,255,255,.07),rgba(10,11,14,.92));box-shadow:0 40px 90px rgba(0,0,0,.6)">'
            f'<div class="tx mono {era}" style="left:36px;top:34px;width:{w - 72}px;font-size:30px">{esc(top)}</div>'
            f'<div class="tx serif n" style="left:36px;top:{h * 0.34:.0f}px;width:{w - 72}px;font-size:{min(120, w * 0.3):.0f}px">{esc(big)}</div>'
            f'<div class="tx mono dim" style="left:36px;top:{h - 90}px;width:{w - 72}px;font-size:26px">{esc(sub)}</div></div>')


def photo_card(sc, slug, t, x, y, w, h, era, label="", sub="", rot=(-5, 3), focus="50% 30%"):
    """A real photo as a tilted print with a label underneath (used side by side)."""
    from gen import credits
    pid = sc.uid("q")
    sc.js.append(f'tl.fromTo("#{pid}",{{opacity:0,y:40,rotationY:{rot[0] * 2},transformPerspective:1500}},{{opacity:1,y:0,rotationY:{rot[0]},duration:0.7,ease:"expo.out"}},{t:.3f});')
    sc.js.append(f'tl.to("#{pid}",{{rotationY:{rot[1]},scale:1.03,duration:6,ease:"sine.inOut"}},{t + 0.7:.3f});')
    cr = credits.get(slug, {})
    lab = (f'<div class="tx mono {era}" style="left:0;top:{h + 22}px;width:{w + 200}px;font-size:28px">{esc(label)}'
           + (f'<div class="dim" style="font-size:22px;margin-top:4px;letter-spacing:.03em;text-transform:none;font-weight:400">{esc(sub)}</div>' if sub else "")
           + (f'<div class="dim" style="font-size:16px;margin-top:6px;letter-spacing:.03em;text-transform:none;font-weight:400">{esc(cr.get("artist", ""))} · {esc(cr.get("license", ""))}</div>' if cr else "") + "</div>")
    return (f'<div id="{pid}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px">'
            f'<div class="pcard" style="left:0;top:0;width:{w}px;height:{h}px"><img src="assets/img/{slug}_g.jpg" alt="" style="object-position:{focus}"></div>{lab}</div>')


def s01(sc):
    l, e, end = sc.l, sc.e, sc.end
    # 1: Eisenkot, June 2026 portrait
    ex = sc.words("Before you judge Gadi Eisenkot", 0.2, e(1) * 0.5, 110, 330, 760, 76, cls="serif n")
    ex += sc.block(sc.label("ISRAEL'S NEW PRIME MINISTER", 0, 0, 30, "mono c", 800), 0.7, 116, 600)
    sc.plate(0, end(1), "eisenkot_portrait", side="right", era="c", extra=ex, tilt=(-4, 3), focus="50% 25%")
    # 2: 10 December 1976, the F-15 arrives
    mid = l(2) + (end(2) - l(2)) * 0.5
    ex = stamp(sc, "10 DEC 1976", l(2) + 0.2, 110, 150, "a", 132)
    ex += sc.block(sc.label("THE FIRST F-15s ARRIVE IN ISRAEL", 0, 0, 32, "mono a", 900), l(2) + 1.0, 116, 330)
    sc.plate(l(2), mid, "f15_sunset", side="right", era="a", extra=ex, tilt=(5, -2), name="ISRAELI AIR FORCE F-15", sub="photo: 2019")
    ex = sc.block(sc.label("FRIDAY", 0, 0, 132, "serif a", 900), mid + 0.2, 110, 150)
    ex += sc.block(sc.label("THE SABBATH IS COMING", 0, 0, 32, "mono a", 900), mid + 0.8, 116, 330)
    sc.plate(mid, end(2), "f15_display_1970s", side="right", era="a", extra=ex, tilt=(-5, 2), name="ISRAELI AIR FORCE F-15 ON DISPLAY", sub="photo: July 1979")
    sc.hud(l(2) + 0.4, end(2), "Israel · December 1976", "a")
    # 3: Rabin's government falls apart
    ex = sc.block(sc.label("GOVERNMENT", 0, 0, 110, "serif r", 900), e(3) - 1.4, 110, 300)
    ex += sc.block(sc.label("DISSOLVED", 0, 0, 110, "serif r", 900), e(3) - 1.1, 110, 430)
    ex += sc.block(sc.label("DECEMBER 1976", 0, 0, 32, "mono dim", 900), e(3) - 0.8, 116, 590)
    sc.plate(l(3), end(3), "rabin_mafdal_1976", side="right", era="a", extra=ex, name="PRIME MINISTER YITZHAK RABIN", sub="With the religious party Mafdal, May 1976")
    # 4: fifty years later, to the day: 58 to 50
    t_vote = l(4) + 2.6
    ex = stamp(sc, "10 DEC 2026", l(4) + 0.2, 110, 30, "c", 96)
    ex += sc.block(sc.label("FIFTY YEARS LATER · TO THE DAY", 0, 0, 30, "mono c", 1200), l(4) + 1.0, 116, 150)
    ex += '<div style="position:absolute;left:0;top:640px;width:1920px;height:440px;background:linear-gradient(rgba(10,11,14,0),rgba(10,11,14,.85))"></div>'
    ex += sc.counter(t_vote, 0, 58, 110, 760, 200, "serif c", 600, dur=2.2)
    ex += sc.block(sc.label("FOR", 0, 0, 34, "mono c", 400), t_vote + 0.4, 116, 1000)
    ex += sc.counter(t_vote + 0.6, 0, 50, 1520, 760, 200, "serif r", 400, dur=2.0)
    ex += sc.block(sc.label("AGAINST", 0, 0, 34, "mono r", 400), t_vote + 1.0, 1526, 1000)
    sc.plate(l(4), end(4), "knesset_hall", side="center", era="c", extra=ex, tilt=(-3, 3), boxw=1250, boxh=640)
    # 5: only twice before
    ex = sc.words("Only twice before", l(5) + 0.1, l(5) + 1.2, 160, 90, 1600, 84, cls="serif n", align="center")
    ex += photo_card(sc, "rabin_1974_ford", l(5) + 1.3, 420, 220, 380, 500, "a", "YITZHAK RABIN · 1974", "Former chief of staff", rot=(6, 2), focus="50% 20%")
    ex += photo_card(sc, "barak_portrait_1999", l(5) + 1.8, 1100, 220, 380, 500, "a", "EHUD BARAK · 1999", "Former chief of staff", rot=(-6, -2), focus="50% 20%")
    sc.clip(l(5), end(5), '<div class="fill"></div>' + ex)
    # 6: neither finished
    ex = sc.counter(l(6) + 0.2, 2, 0, 160, 230, 400, "serif r", 1600, align="center", dur=1.2)
    ex += sc.block(sc.label("FULL TERMS SERVED", 0, 0, 50, "mono n", 1600, "center"), l(6) + 1.0, 160, 760)
    sc.clip(l(6), end(6), '<div class="fill"></div>' + ex)
    # 7: the rally / the 20 months
    mid = (l(7) + e(7)) / 2
    ex = sc.words("Murdered with a song sheet in his pocket.", l(7) + 0.3, mid - 0.2, 110, 130, 760, 60, cls="serif n")
    ex += sc.block(sc.label("TEL AVIV · 4 NOVEMBER 1995", 0, 0, 28, "mono a", 900), l(7) + 0.6, 116, 330)
    sc.plate(l(7), mid, "rabin_1995_dh", side="right", era="a", extra=ex, name="RABIN AT THE PEACE RALLY", sub="The same evening")
    ex = sc.counter(mid + 0.3, 0, 20, 1420, 560, 260, "serif a", 460, dur=1.4)
    ex += sc.block(sc.label("MONTHS", 0, 0, 52, "mono n", 460), mid + 0.9, 1430, 860)
    ex += sc.block(sc.label("EHUD BARAK · 1999 TO 2001", 0, 0, 26, "mono a", 460), mid + 1.1, 1430, 950)
    sc.vid(mid, end(7), "campdavid.mp4", media_start=6, era="a", extra=ex, credit="Camp David, July 2000 · William J. Clinton Presidential Library · Public domain")
    # 8: three portraits
    ex = sc.words("What happened to the first two?", l(8) + 0.2, l(8) + 1.8, 160, 70, 1600, 60, cls="serif n", align="center")
    ex += photo_card(sc, "rabin_1974_ford", l(8) + 0.1, 250, 220, 330, 430, "a", "RABIN · 1974", rot=(6, 3), focus="50% 20%")
    ex += photo_card(sc, "barak_portrait_1999", l(8) + 0.4, 770, 220, 330, 430, "a", "BARAK · 1999", rot=(0, 0), focus="50% 20%")
    ex += photo_card(sc, "eisenkot_portrait", e(8) - 1.8, 1240, 250, 540, 360, "c", "EISENKOT · 2026", rot=(-6, -3), focus="50% 25%")
    ex += sc.block(sc.label("AND WHAT DOES IT MEAN FOR THE THIRD?", 0, 0, 36, "mono c", 1600, "center"), e(8) - 1.2, 160, 900)
    sc.clip(l(8), sc.dur, '<div class="fill"></div>' + ex)


def auto(sc):
    """Placeholder until a scene gets its own shot list: each line's text arrives as kinetic type."""
    for i in range(1, len(sc.L) + 1):
        ex = sc.words(SCRIPT_LINES[sc.id][i - 1], sc.l(i) + 0.1, sc.e(i) - 0.2, 160, 380, 1600, 58, cls="serif n", align="center")
        sc.clip(sc.l(i), sc.end(i), '<div class="fill"></div>' + ex)


import json as _json
from pathlib import Path as _P
_S = _json.load(open(_P(__file__).resolve().parent.parent / "script/script.json"))
SCRIPT_LINES = {s["id"]: s["lines"] for s in _S["scenes"]}
ERAS = {"s01": "a", "s02": "c", "s03": "c", "s04": "a", "s05": "a", "s06": "a", "s07": "a", "s08": "a", "s09": "a", "s10": "n", "s11": "c", "s12": "n"}
SCENES = {sid: (ERAS[sid], s01 if sid == "s01" else auto) for sid in SCRIPT_LINES}
SFX = {"s01": lambda sc: [("boom", sc.l(2)), ("thump", sc.l(4) + 2.6), ("boom", sc.l(6) + 0.2), ("whoosh", sc.l(8))]}
