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


def s01(sc):
    l, e, end = sc.l, sc.e, sc.end
    # 1: the Knesset, 2026. Slow push in, no votes yet.
    cam = [{"t": 0, "p": [0, 14, 26], "l": [0, 1, -2]}, {"t": end(1) + 0.3, "p": [0, 8.5, 16], "l": [0, 1.2, -3]}]
    ex = sc.words("Before you judge Gadi Eisenkot", 0.25, e(1) * 0.45, 96, 120, 1500, 72, cls="serif n")
    ex += sc.block(sc.label("JERUSALEM · THE KNESSET", 0, 0, 30, "mono c", 900), 0.6, 100, 230)
    sc.three(0, end(1), "knesset", cam, extra=ex)
    sc.recon(0.6, end(1))
    # 2: 10 December 1976, the jets land at sunset
    cam = [{"t": 0, "p": [9, 3.2, 34], "l": [0, 3, -60]}, {"t": end(2) - l(2) + 0.3, "p": [6, 2.0, 26], "l": [-1, 2.2, -10]}]
    d2 = end(2) - l(2)
    ex = stamp(sc, "10 DEC 1976", l(2) + 0.2, 96, 110, "a", 132)
    ex += sc.block(sc.label("FRIDAY · THE SABBATH IS COMING", 0, 0, 34, "mono a", 1200), l(2) + 3.6, 100, 290)
    sc.three(l(2), end(2), "runway", cam, opts=f'{{fn:function(t){{return {{land:t/{d2 * 0.9:.2f},sun:t/{d2:.2f}}};}}}}', extra=ex)
    sc.recon(l(2) + 0.3, end(2))
    sc.hud(l(2) + 0.4, end(2), "Israel · first F-15s arrive", "a")
    # 3: Rabin's government falls apart
    ex = sc.block(sc.label("YITZHAK RABIN", 0, 0, 34, "mono a", 1600, "center"), l(3) + 0.2, 160, 300)
    ex += sc.words("The general who won the Six Day War", l(3) + 0.6, l(3) + 3.0, 160, 370, 1600, 70, cls="serif n", align="center")
    ex += sc.block(sc.label("GOVERNMENT DISSOLVED", 0, 0, 120, "serif r", 1600, "center"), e(3) - 1.1, 160, 600)
    ex += sc.block(sc.label("DECEMBER 1976", 0, 0, 30, "mono dim", 1600, "center"), e(3) - 0.7, 160, 770)
    sc.clip(l(3), end(3), '<div class="fill"></div>' + ex)
    # 4: fifty years later, to the day: 58 to 50
    cam = [{"t": 0, "p": [-14, 9, 14], "l": [0, 1, -2]}, {"t": end(4) - l(4) + 0.3, "p": [12, 7, 15], "l": [0, 1, -3]}]
    d4 = end(4) - l(4)
    t_vote = (l(4) + 2.6) - l(4)
    ex = stamp(sc, "10 DEC 2026", l(4) + 0.2, 96, 110, "c", 132)
    ex += sc.block(sc.label("FIFTY YEARS LATER · TO THE DAY", 0, 0, 32, "mono c", 1200), l(4) + 1.0, 100, 290)
    ex += sc.counter(l(4) + t_vote, 0, 58, 96, 760, 190, "serif c", 600, dur=2.2)
    ex += sc.block(sc.label("FOR", 0, 0, 34, "mono c", 400), l(4) + t_vote + 0.4, 100, 990)
    ex += sc.counter(l(4) + t_vote + 0.6, 0, 50, 1430, 760, 190, "serif r", 400, dur=2.0)
    ex += sc.block(sc.label("AGAINST", 0, 0, 34, "mono r", 400), l(4) + t_vote + 1.0, 1436, 990)
    sc.three(l(4), end(4), "knesset", cam, opts=f'{{fn:function(t){{var k=Math.max(0,Math.min(1,(t-{t_vote:.2f})/2.2));return {{yes:58*k,no:50*Math.max(0,Math.min(1,(t-{t_vote + 0.6:.2f})/2.0))}};}}}}', extra=ex)
    sc.hud(l(4) + 0.4, end(4), "Israel's 15th prime minister", "c")
    # 5: only twice before
    ex = sc.words("Only twice before", l(5) + 0.1, l(5) + 1.2, 160, 170, 1600, 96, cls="serif n", align="center")
    ex += card3d(sc, l(5) + 1.4, 420, 400, 480, 460, "1974", "RABIN", "a", "FORMER CHIEF OF STAFF")
    ex += card3d(sc, l(5) + 1.9, 1020, 400, 480, 460, "1999", "BARAK", "a", "FORMER CHIEF OF STAFF")
    sc.clip(l(5), end(5), '<div class="fill"></div>' + ex)
    # 6: neither finished
    ex = sc.counter(l(6) + 0.2, 2, 0, 160, 230, 400, "serif r", 1600, align="center", dur=1.2)
    ex += sc.block(sc.label("FULL TERMS SERVED", 0, 0, 50, "mono n", 1600, "center"), l(6) + 1.0, 160, 760)
    sc.clip(l(6), end(6), '<div class="fill"></div>' + ex)
    # 7: the song sheet / twenty months
    mid = (l(7) + e(7)) / 2
    ex = sc.block(sc.label("1995", 0, 0, 40, "mono a", 700), l(7) + 0.2, 150, 230)
    ex += sc.words("A song sheet, folded in his pocket.", l(7) + 0.4, mid - 0.3, 150, 300, 720, 70, cls="serif n")
    ex += sc.block(sc.label("2001", 0, 0, 40, "mono a", 700), mid, 1050, 230)
    ex += sc.counter(mid + 0.2, 0, 20, 1050, 290, 260, "serif a", 720, dur=1.4)
    ex += sc.block(sc.label("MONTHS", 0, 0, 50, "mono n", 700), mid + 0.8, 1060, 600)
    bar = sc.uid("m")
    sc.js.append(f'tl.fromTo("#{bar}",{{scaleY:0}},{{scaleY:1,duration:0.7,ease:"expo.out"}},{mid - 0.2:.3f});')
    ex += f'<div id="{bar}" class="bar" style="left:958px;top:200px;width:4px;height:640px;background:#f3efe6"></div>'
    sc.clip(l(7), end(7), '<div class="fill"></div>' + ex)
    # 8: what does it mean for the third?
    ex = card3d(sc, l(8) + 0.1, 170, 300, 460, 440, "1974", "RABIN", "a", "?")
    ex += card3d(sc, l(8) + 0.4, 730, 300, 460, 440, "1999", "BARAK", "a", "?")
    ex += card3d(sc, e(8) - 1.6, 1290, 300, 460, 440, "2026", "EISENKOT", "c", "?")
    ex += sc.words("What happened to the first two?", l(8) + 0.2, l(8) + 1.8, 160, 110, 1600, 60, cls="serif n", align="center")
    ex += sc.block(sc.label("AND WHAT DOES IT MEAN FOR THE THIRD?", 0, 0, 36, "mono c", 1600, "center"), e(8) - 1.2, 160, 830)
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
