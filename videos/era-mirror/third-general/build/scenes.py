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


def title(sc, t0, t1, text, sub=None, era="n", size=110, color="n"):
    ex = sc.words(text, t0 + 0.15, t0 + 0.15 + min(1.6, (t1 - t0) * 0.45), 160, 400 if sub else 440, 1600, size, cls=f"serif {color}", align="center")
    if sub:
        ex += sc.block(sc.label(sub, 0, 0, 34, f"mono {era}", 1600, "center"), t0 + 0.9, 160, 400 + size * 1.3 + 30)
    return sc.clip(t0, t1, '<div class="fill"></div>' + ex)


def card(sc, t0, t1, header, lines, era="a", recon=False, w=1100):
    """Typeset document / news card on paper, lines arrive in turn."""
    n = len(lines)
    rows = [(txt, t0 + 0.5 + i * max(0.5, (t1 - t0 - 1.2) / max(1, n)), (t0 + 0.9 + i * max(0.5, (t1 - t0 - 1.2) / max(1, n))) if "[[" in txt else None) for i, txt in enumerate(lines)]
    html_, pid = sc.paper(header, rows, (1920 - w) // 2, 200, w, size=34)
    sc.tilt(pid, t0, t1 + 0.3, rot=(-4, 3), sc=(0.97, 1.02), rx=(3, -1))
    sid = sc.clip(t0, t1, '<div class="fill"></div>' + html_)
    if recon:
        sc.over(t0 + 0.3, t1, '<div class="recon">RECONSTRUCTION</div>')
    return sid


def candle(sc, t0, t1, top, big, sub):
    gid = sc.uid("g")
    sc.js.append(f'tl.fromTo("#{gid}",{{opacity:0,scale:0.8}},{{opacity:1,scale:1.05,duration:{t1 - t0:.2f},ease:"sine.out"}},{t0:.3f});')
    ex = (f'<div id="{gid}" style="position:absolute;left:760px;top:180px;width:400px;height:400px;border-radius:50%;'
          f'background:radial-gradient(circle,rgba(255,200,120,.55) 0%,rgba(255,170,80,.18) 35%,rgba(10,11,14,0) 70%)"></div>'
          f'<div style="position:absolute;left:952px;top:330px;width:16px;height:120px;background:#efe6d2;border-radius:4px"></div>'
          f'<div style="position:absolute;left:950px;top:296px;width:20px;height:36px;background:radial-gradient(ellipse at 50% 70%,#fff3c4,#ffb347 60%,rgba(255,150,60,0) 75%);border-radius:50% 50% 45% 45%"></div>')
    ex += sc.block(sc.label(top, 0, 0, 34, "mono a", 1600, "center"), t0 + 0.4, 160, 560)
    ex += sc.block(sc.label(big, 0, 0, 78, "serif n", 1600, "center"), t0 + 0.8, 160, 620)
    ex += sc.block(sc.label(sub, 0, 0, 30, "mono dim", 1600, "center"), t0 + 1.2, 160, 740)
    return sc.clip(t0, t1, '<div class="fill"></div>' + ex)


def split2(sc, t0, t1, left, right, lab_l, lab_r, extra="", words3=None):
    ex = photo_card(sc, left, t0 + 0.1, 170, 230, 620, 500, "a", lab_l, rot=(7, 3))
    ex += photo_card(sc, right, t0 + 0.4, 1130, 230, 620, 500, "c", lab_r, rot=(-7, -3))
    bar = sc.uid("m")
    sc.js.append(f'tl.fromTo("#{bar}",{{scaleY:0}},{{scaleY:1,duration:0.7,ease:"expo.out"}},{t0 + 0.2:.3f});')
    ex += f'<div id="{bar}" class="bar" style="left:958px;top:180px;width:4px;height:640px;background:#f3efe6"></div>'
    if words3:
        for i, w in enumerate(words3):
            ex += sc.block(sc.label(w, 0, 0, 44, "mono n", 1600, "center"), t0 + 0.8 + i * ((t1 - t0 - 1.2) / len(words3)), 160, 860 + 0 * i)
    return sc.clip(t0, t1, '<div class="fill"></div>' + ex + extra)


def s02(sc):
    l, e, end = sc.l, sc.e, sc.end
    ex = sc.block(sc.label("CHIEF OF STAFF", 0, 0, 34, "mono c", 900), l(1) + 0.4, 116, 300)
    ex += sc.block(sc.label("2015 TO 2019", 0, 0, 110, "serif n", 900), l(1) + 0.8, 110, 360)
    sc.plate(l(1), end(1), "eisenkot_cos", side="right", era="c", extra=ex, name="LT. GEN. GADI EISENKOT", sub="IDF chief of staff")
    candle(sc, l(2), end(2), "7 DECEMBER 2023 · GAZA", "Gal Eisenkot, 25", "HIS SON")
    ex = sc.block(sc.label("SEPTEMBER 2025", 0, 0, 30, "mono c", 900), l(3) + 0.3, 116, 250)
    ex += sc.block(sc.label("A NEW PARTY: YASHAR", 0, 0, 64, "serif n", 900), l(3) + 0.6, 110, 300)
    ex += sc.block(sc.label("27 OCTOBER 2026", 0, 0, 30, "mono c", 900), l(3) + 2.4, 116, 480)
    ex += sc.block(sc.label("NO ONE WINS A MAJORITY", 0, 0, 64, "serif n", 900), l(3) + 2.7, 110, 530)
    sc.plate(l(3), end(3), "eisenkot_2020", side="right", era="c", extra=ex, name="GADI EISENKOT", sub="November 2020")
    ex = sc.block(sc.label("10 DECEMBER 2026", 0, 0, 30, "mono c", 900), l(4) + 0.3, 116, 280)
    ex += sc.block(sc.label("15TH PRIME MINISTER", 0, 0, 80, "serif n", 900), l(4) + 0.7, 110, 330)
    ex += sc.block(sc.label("A MINORITY GOVERNMENT", 0, 0, 40, "mono r", 900), e(4) - 1.4, 116, 470)
    sc.plate(l(4), end(4), "eisenkot_portrait", side="right", era="c", extra=ex, focus="50% 25%")
    ex = '<div style="position:absolute;left:0;top:640px;width:1920px;height:440px;background:linear-gradient(rgba(10,11,14,0),rgba(10,11,14,.88))"></div>'
    ex += sc.counter(l(5) + 0.4, 0, 58, 300, 740, 180, "serif c", 500, dur=1.2)
    ex += sc.block(sc.label("FOR HIS GOVERNMENT", 0, 0, 28, "mono c", 600), l(5) + 0.8, 306, 950)
    ex += sc.block(sc.label("61", 0, 0, 180, "serif n", 500), l(5) + 1.4, 1250, 740)
    ex += sc.block(sc.label("A MAJORITY OF 120", 0, 0, 28, "mono n", 600), l(5) + 1.6, 1256, 950)
    sc.plate(l(5), end(5), "knesset_hall", side="center", era="c", extra=ex, boxw=1250, boxh=640)
    title(sc, l(6), end(6), "A state commission of inquiry", "INTO OCTOBER 7 · HIS FIRST PROMISE", era="c", size=90)
    title(sc, l(7), sc.dur, "It has happened before.", None, size=110)


def s03(sc):
    l, e, end = sc.l, sc.e, sc.end
    title(sc, l(1), end(1), "The first 48 hours", "10 TO 12 DECEMBER 2026", era="c")
    card(sc, l(2), end(2), "THE NEW COALITION", ["Five parties: secular to ultra-Orthodox", "[[Outside support: Ra'am, an Arab-led party]]"], era="c")
    card(sc, l(3), end(3), "BENJAMIN NETANYAHU · OPPOSITION LEADER", ["“A daily struggle against this", "[[evil, leftist and dangerous government]]", "to topple it.”"], era="c")
    card(sc, l(4), end(4), "PRESIDENT DONALD TRUMP", ["On Gadi Eisenkot:", "[[“I think he'll be excellent.”]]"], era="c")
    card(sc, l(5), end(5), "THE KNESSET · DAY ONE", ["Bill for a state commission of inquiry", "into October 7:", "[[passes its first vote]]"], era="c")
    ex = sc.words("Three fronts.", l(6) + 0.2, l(6) + 1.0, 160, 260, 1600, 110, cls="serif n", align="center")
    for i, w in enumerate(["HIS COALITION", "THE OPPOSITION", "THE PAST"]):
        ex += sc.block(sc.label(w, 0, 0, 46, "mono c" if i < 2 else "mono a", 1600, "center"), l(6) + 1.6 + i * 0.9, 160, 480 + i * 90)
    sc.clip(l(6), sc.dur, '<div class="fill"></div>' + ex)
    sc.src(l(2) + 0.4, sc.dur, "Times of Israel · AP · Al Jazeera · Israel Hayom")


def s04(sc):
    l, e, end = sc.l, sc.e, sc.end
    ex = stamp(sc, "OCTOBER 1973", l(1) + 0.2, 110, 180, "a", 100)
    ex += sc.block(sc.label("THE YOM KIPPUR WAR", 0, 0, 32, "mono a", 900), l(1) + 1.0, 116, 320)
    sc.plate(l(1), end(1), "ykw_1973", side="right", era="a", extra=ex)
    card(sc, l(2), end(2), "THE AGRANAT COMMISSION · 1 APRIL 1974", ["Interim report on the", "[[Yom Kippur War]]"], era="a", recon=True)
    ex = sc.block(sc.label("11 APRIL 1974", 0, 0, 30, "mono a", 900), l(3) + 0.3, 116, 300)
    ex += sc.block(sc.label("GOLDA MEIR RESIGNS", 0, 0, 74, "serif n", 900), l(3) + 0.6, 110, 350)
    sc.plate(l(3), end(3), "golda_katzir_1974", side="right", era="a", extra=ex, name="GOLDA MEIR WITH PRESIDENT EPHRAIM KATZIR", sub="January 1974")
    ex = sc.block(sc.label("3 JUNE 1974", 0, 0, 30, "mono a", 900), l(4) + 0.3, 116, 300)
    ex += sc.block(sc.label("YITZHAK RABIN", 0, 0, 84, "serif n", 900), l(4) + 0.6, 110, 350)
    ex += sc.block(sc.label("PRIME MINISTER", 0, 0, 40, "mono a", 900), l(4) + 1.2, 116, 470)
    sc.plate(l(4), end(4), "rabin_1974_ford", side="right", era="a", extra=ex, focus="50% 20%")
    split2(sc, l(5), end(5), "golda_katzir_1974", "eisenkot_portrait", "1974", "2026", words3=["SURPRISE · INQUIRY · A LEADER STEPS ASIDE · A GENERAL"])
    split2(sc, l(6), sc.dur, "rabin_1974_ford", "eisenkot_portrait", "RABIN · 1974", "EISENKOT · 2026")


def s05(sc):
    l, e, end = sc.l, sc.e, sc.end
    ex = stamp(sc, "1967", l(1) + 0.2, 110, 200, "a", 160)
    sc.plate(l(1), end(1), "rabin_negev_1967", side="right", era="a", extra=ex, name="CHIEF OF STAFF RABIN, PM LEVI ESHKOL", sub="The Negev, May 1967")
    ex = sc.block(sc.label("THE SIX DAY WAR", 0, 0, 74, "serif n", 900), l(2) + 0.4, 110, 330)
    ex += sc.block(sc.label("JUNE 1967", 0, 0, 32, "mono a", 900), l(2) + 0.8, 116, 450)
    sc.plate(l(2), end(2), "rabin_soldiers_1967", side="right", era="a", extra=ex, name="RABIN WITH SOLDIERS", sub="30 May 1967")
    ex = ""
    for i, w in enumerate(["SINAI", "GAZA", "THE WEST BANK", "EAST JERUSALEM", "THE GOLAN HEIGHTS"]):
        ex += sc.block(sc.label(w, 0, 0, 56, "serif n", 900), l(3) + 0.6 + i * 0.75, 110, 230 + i * 100)
    sc.plate(l(3), end(3), "rabin_oldcity_1967", side="right", era="a", extra=ex, name="DAYAN, RABIN AND NARKISS", sub="The Old City of Jerusalem, 7 June 1967")
    ex = sc.block(sc.label("MOUNT SCOPUS · JUNE 1967", 0, 0, 30, "mono a", 900), l(4) + 0.3, 116, 300)
    ex += sc.block(sc.label("AN HONORARY DOCTORATE", 0, 0, 70, "serif n", 900), l(4) + 0.6, 110, 350)
    sc.plate(l(4), end(4), "rabin_scopus_1967", side="right", era="a", extra=ex, name="RABIN SPEAKING ON MOUNT SCOPUS", sub="28 June 1967")
    title(sc, l(5), end(5), "Why honor a soldier?", "THE QUESTION HE OPENED WITH", era="a")
    ex = sc.block(sc.label("SEVEN YEARS LATER", 0, 0, 34, "mono a", 900), l(6) + 0.3, 116, 330)
    ex += sc.block(sc.label("PRIME MINISTER", 0, 0, 90, "serif n", 900), l(6) + 0.7, 110, 390)
    sc.plate(l(6), end(6), "rabin_1974_ford", side="right", era="a", extra=ex, focus="50% 20%")
    title(sc, l(7), sc.dur, "So how did it go?", None, size=110)


def s06(sc):
    l, e, end = sc.l, sc.e, sc.end
    title(sc, l(1), end(1), "It did not go well.", None, size=110)
    ex = sc.block(sc.label("A SHAKEN ARMY", 0, 0, 52, "serif n", 900), l(2) + 0.6, 110, 260)
    ex += sc.block(sc.label("A BROKEN ECONOMY", 0, 0, 52, "serif n", 900), l(2) + 1.6, 110, 350)
    ex += sc.block(sc.label("A PARTY AT WAR WITH ITSELF", 0, 0, 52, "serif n", 900), l(2) + 2.6, 110, 440)
    sc.plate(l(2), end(2), "rabin_ford_1975", side="right", era="a", extra=ex, name="RABIN WITH PRESIDENT GERALD FORD", sub="Washington, January 1976")
    ex = stamp(sc, "10 DEC 1976", l(3) + 0.2, 110, 120, "a", 120)
    ex += sc.block(sc.label("THE FIRST F-15s ARRIVE", 0, 0, 32, "mono a", 900), l(3) + 1.0, 116, 280)
    sc.vid(l(3), end(3), "iaf_flyby.mp4", media_start=4, era="a", extra=ex, credit="Israeli Air Force F-15s · flyby footage, 2021 · IDF Spokesperson's Unit · CC BY-SA 3.0")
    ex = sc.block(sc.label("A CEREMONY", 0, 0, 74, "serif n", 900), l(4) + 0.3, 110, 300)
    ex += sc.block(sc.label("TOO CLOSE TO THE SABBATH", 0, 0, 34, "mono a", 900), l(4) + 1.2, 116, 420)
    sc.plate(l(4), end(4), "f15_display_1970s", side="right", era="a", extra=ex, name="ISRAELI AIR FORCE F-15 ON DISPLAY", sub="photo: July 1979")
    ex = sc.block(sc.label("THE RELIGIOUS PARTY MAFDAL", 0, 0, 32, "mono a", 900), l(5) + 0.3, 116, 300)
    ex += sc.block(sc.label("REFUSES TO BACK HIM", 0, 0, 70, "serif n", 900), l(5) + 0.8, 110, 350)
    sc.plate(l(5), end(5), "rabin_mafdal_1976", side="right", era="a", extra=ex, name="RABIN WITH MAFDAL LEADERS", sub="May 1976")
    title(sc, l(6), end(6), "Government dissolved", "EARLY ELECTIONS · MAY 1977", era="a", size=100, color="r")
    ex = sc.words("A few planes and a sunset.", l(7) + 0.2, e(7), 110, 330, 760, 70, cls="serif n")
    sc.plate(l(7), sc.dur, "f15_sunset", side="right", era="a", extra=ex, name="ISRAELI AIR FORCE F-15", sub="photo: 2019")


def s07(sc):
    l, e, end = sc.l, sc.e, sc.end
    card(sc, l(1), end(2), "WASHINGTON, D.C. · BANK ACCOUNT", ["Holders: Yitzhak and Leah Rabin", "Opened: his years as ambassador", "[[Illegal under Israeli currency law]]"], era="a", recon=True)
    ex = sc.block(sc.label("APRIL 1977", 0, 0, 30, "mono a", 900), l(3) + 0.3, 116, 280)
    ex += sc.block(sc.label("HE STEPS DOWN", 0, 0, 84, "serif n", 900), e(3) - 1.6, 110, 330)
    sc.plate(l(3), end(3), "rabin_carter_1977", side="right", era="a", extra=ex, name="RABIN AT THE WHITE HOUSE", sub="March 1977, weeks before")
    title(sc, l(4), end(4), "Labor loses power", "MAY 1977 · FOR THE FIRST TIME SINCE 1948", era="a", size=100)
    title(sc, l(5), sc.dur, "But that is not the end of Rabin.", None, size=80)


def s08(sc):
    l, e, end = sc.l, sc.e, sc.end
    ex = stamp(sc, "1992", l(1) + 0.2, 110, 150, "a", 150)
    sc.plate(l(1), end(1), "rabin_92a", side="right", era="a", extra=ex, name="RABIN CASTS HIS VOTE", sub="Election day, 23 June 1992")
    ex = sc.block(sc.label("THE SOLDIER OF 1967", 0, 0, 30, "mono a", 900), l(2) + 0.3, 116, 300)
    sc.plate(l(2), end(2), "rabin_92b", side="right", era="a", extra=ex, name="YITZHAK RABIN", sub="23 June 1992")
    ex = stamp(sc, "13 SEP 1993", l(3) + 0.2, 110, 120, "a", 110)
    ex += sc.block(sc.label("THE WHITE HOUSE · THE OSLO ACCORDS", 0, 0, 30, "mono a", 1200), l(3) + 0.9, 116, 270)
    mid = (l(3) + end(3)) / 2
    sc.vid(l(3), mid, "oslo_sign.mp4", media_start=2, era="a", extra=ex, credit="William J. Clinton Presidential Library · Public domain")
    sc.plate(mid, end(3), "oslo_handshake", side="center", era="a", name="RABIN, CLINTON AND ARAFAT", sub="13 September 1993")
    ex = stamp(sc, "26 OCT 1994", l(4) + 0.2, 110, 120, "a", 110)
    ex += sc.block(sc.label("PEACE TREATY WITH JORDAN", 0, 0, 32, "mono a", 1000), l(4) + 0.9, 116, 270)
    sc.plate(l(4), end(4), "jordan_treaty", side="right", era="a", extra=ex, name="CLINTON, RABIN AND KING HUSSEIN", sub="The Arava, 26 October 1994")
    ex = sc.block(sc.label("THE NOBEL PEACE PRIZE", 0, 0, 64, "serif n", 900), l(5) + 0.4, 110, 330)
    ex += sc.block(sc.label("OSLO · 10 DECEMBER 1994", 0, 0, 30, "mono a", 900), l(5) + 0.9, 116, 430)
    sc.plate(l(5), end(5), "nobel_1994", side="right", era="a", extra=ex)
    title(sc, l(6), end(6), "The generals made the biggest moves toward peace.", None, size=74)
    ex = sc.words("Hated by some of their own people.", l(7) + 0.2, e(7), 110, 330, 760, 64, cls="serif n")
    sc.plate(l(7), sc.dur, "likud_protest_1995", side="right", era="a", extra=ex, name="A PROTEST AGAINST RABIN", sub="Tel Aviv, March 1995")


def s09(sc):
    l, e, end = sc.l, sc.e, sc.end
    ex = stamp(sc, "4 NOV 1995", l(1) + 0.2, 110, 150, "a", 120)
    ex += sc.block(sc.label("A PEACE RALLY · TEL AVIV", 0, 0, 32, "mono a", 900), l(1) + 1.0, 116, 300)
    sc.plate(l(1), end(1), "rabin_1995_dh", side="right", era="a", extra=ex, name="RABIN ON STAGE", sub="4 November 1995")
    pid = sc.uid("w")
    sc.js.append(f'tl.fromTo("#{pid}",{{rotation:-8,y:60,opacity:0}},{{rotation:-3,y:0,opacity:1,duration:1.0,ease:"expo.out"}},{l(2) + 0.3:.3f});')
    sc.js.append(f'tl.to("#{pid}",{{scaleY:0.5,y:120,duration:0.9,ease:"power2.inOut"}},{e(2) - 1.6:.3f});')
    ex = (f'<div id="{pid}" style="position:absolute;left:660px;top:200px;width:600px;height:680px;background:#efe6d2;box-shadow:0 40px 90px rgba(0,0,0,.7)">'
          f'<div class="tx serif" style="left:0;top:80px;width:600px;font-size:54px;text-align:center;color:#1c1a16">Song for Peace</div>'
          + "".join(f'<div style="position:absolute;left:90px;top:{220 + i * 46}px;width:{420 - (i % 3) * 60}px;height:10px;background:rgba(28,26,22,.18)"></div>' for i in range(9)) + '</div>')
    sc.clip(l(2), end(2), '<div class="fill"></div>' + ex)
    sc.over(l(2) + 0.3, end(2), '<div class="recon">RECONSTRUCTION</div>')
    title(sc, l(3), end(3), "A few minutes later", "4 NOVEMBER 1995", era="a", size=90)
    ex = sc.words("Yitzhak Rabin was seventy-three.", l(4) + 0.2, e(4), 110, 330, 760, 66, cls="serif n")
    sc.plate(l(4), end(4), "rabin_couple_1995", side="right", era="a", extra=ex, name="YITZHAK AND LEAH RABIN", sub="September 1995")
    title(sc, l(5), end(5), "Song for Peace", "THE PAPER IN HIS POCKET", era="a", size=100)
    ex = sc.counter(l(6) + 0.3, 1, 0, 160, 260, 360, "serif r", 1600, align="center", dur=0.8)
    ex += sc.block(sc.label("TERMS FINISHED BY THE FIRST GENERAL", 0, 0, 40, "mono n", 1600, "center"), l(6) + 1.0, 160, 720)
    sc.clip(l(6), sc.dur, '<div class="fill"></div>' + ex)


def s10(sc):
    l, e, end = sc.l, sc.e, sc.end
    ex = sc.words("Israel tries a general again.", l(1) + 0.2, e(1), 110, 330, 760, 66, cls="serif n")
    sc.plate(l(1), end(1), "barak_portrait_1999", side="right", era="a", extra=ex, focus="50% 20%")
    ex = sc.block(sc.label("EHUD BARAK", 0, 0, 90, "serif n", 900), l(2) + 0.3, 110, 300)
    ex += sc.block(sc.label("ONE OF THE MOST DECORATED SOLDIERS IN ISRAEL'S HISTORY", 0, 0, 28, "mono a", 760), l(2) + 1.0, 116, 430)
    sc.plate(l(2), end(2), "barak_cos", side="right", era="a", extra=ex, name="LT. GEN. EHUD BARAK", sub="IDF chief of staff")
    ex = stamp(sc, "MAY 1972", l(3) + 0.2, 110, 150, "a", 120)
    ex += sc.block(sc.label("SABENA FLIGHT 571 · LOD AIRPORT", 0, 0, 30, "mono a", 900), l(3) + 1.0, 116, 300)
    sc.plate(l(3), end(3), "sabena_1", side="right", era="a", extra=ex, name="THE HIJACKED SABENA AIRLINER", sub="Lod, 9 May 1972")
    ex = sc.block(sc.label("DRESSED AS MECHANICS", 0, 0, 70, "serif n", 900), l(4) + 0.4, 110, 330)
    sc.plate(l(4), end(4), "sabena_2", side="right", era="a", extra=ex, name="SABENA FLIGHT 571", sub="9 May 1972")
    ex = sc.counter(l(5) + 0.3, 0, 10, 110, 260, 240, "serif a", 600, dur=1.2)
    ex += sc.block(sc.label("MINUTES", 0, 0, 44, "mono n", 600), l(5) + 0.9, 120, 520)
    sc.plate(l(5), end(5), "sabena_4", side="right", era="a", extra=ex, name="AFTER THE RESCUE", sub="9 May 1972")
    title(sc, l(6), sc.dur, "Under his command: a young Benjamin Netanyahu.", "SAYERET MATKAL · 1972", era="a", size=70)


def s11(sc):
    l, e, end = sc.l, sc.e, sc.end
    ex = stamp(sc, "JULY 1999", l(1) + 0.2, 110, 150, "a", 110)
    ex += sc.block(sc.label("PRIME MINISTER EHUD BARAK", 0, 0, 30, "mono a", 900), l(1) + 0.9, 116, 290)
    sc.vid(l(1), end(1), "barak_clinton_1999.mp4", media_start=2, era="a", extra=ex, credit="With President Clinton, July 1999 · Clinton Presidential Library · Public domain")
    ex = stamp(sc, "24 MAY 2000", l(2) + 0.2, 160, 280, "a", 120)
    ex += sc.block(sc.label("OUT OF SOUTHERN LEBANON", 0, 0, 60, "serif n", 1600), l(2) + 1.0, 166, 450)
    ex += sc.counter(l(2) + 1.8, 0, 18, 166, 560, 160, "serif a", 600, dur=1.2)
    ex += sc.block(sc.label("YEARS", 0, 0, 40, "mono n", 600), l(2) + 2.4, 400, 640)
    sc.clip(l(2), end(2), '<div class="fill"></div>' + ex)
    ex = stamp(sc, "JULY 2000", l(3) + 0.2, 110, 150, "a", 110)
    ex += sc.block(sc.label("CAMP DAVID", 0, 0, 30, "mono a", 900), l(3) + 0.9, 116, 290)
    sc.vid(l(3), end(4), "campdavid.mp4", media_start=4, era="a", extra=ex, credit="Camp David, July 2000 · Clinton Presidential Library · Public domain")
    sc.over(l(4) + 0.1, end(4), sc.block(sc.label("NO DEAL", 0, 0, 150, "serif r", 1600, "center"), l(4) + 0.1, 160, 420))
    title(sc, l(5), end(5), "A new wave of violence", "AUTUMN 2000 · THE COALITION FALLS APART", era="a", size=90)
    ex = sc.block(sc.label("9 DECEMBER 2000", 0, 0, 30, "mono a", 900), l(6) + 0.3, 116, 300)
    ex += sc.block(sc.label("BARAK RESIGNS", 0, 0, 84, "serif n", 900), l(6) + 0.6, 110, 350)
    sc.plate(l(6), end(6), "barak_portrait_1999", side="right", era="a", extra=ex, focus="50% 20%")
    ex = sc.block(sc.label("6 FEBRUARY 2001", 0, 0, 34, "mono a", 1600, "center"), l(7) + 0.2, 160, 200)
    ex += sc.counter(l(7) + 0.6, 0, 62, 300, 330, 220, "serif n", 600, suf="%", dur=1.6)
    ex += sc.block(sc.label("SHARON", 0, 0, 44, "mono n", 600), l(7) + 1.0, 310, 600)
    ex += sc.counter(l(7) + 0.9, 0, 38, 1150, 330, 220, "serif a", 600, suf="%", dur=1.6)
    ex += sc.block(sc.label("BARAK", 0, 0, 44, "mono a", 600), l(7) + 1.3, 1160, 600)
    sc.clip(l(7), end(7), '<div class="fill"></div>' + ex)
    ex = sc.counter(l(8) + 0.2, 0, 20, 160, 230, 400, "serif a", 1600, align="center", dur=1.4)
    ex += sc.block(sc.label("MONTHS", 0, 0, 56, "mono n", 1600, "center"), l(8) + 1.0, 160, 760)
    sc.clip(l(8), sc.dur, '<div class="fill"></div>' + ex)


def s12(sc):
    l, e, end = sc.l, sc.e, sc.end
    ex = sc.words("One more general.", l(1) + 0.2, e(1), 110, 330, 760, 76, cls="serif n")
    sc.plate(l(1), end(1), "sharon_bush_2005", side="right", era="a", extra=ex, name="PRIME MINISTER ARIEL SHARON", sub="With President George W. Bush")
    ex = sc.block(sc.label("ARIEL SHARON", 0, 0, 84, "serif n", 900), l(2) + 0.3, 110, 280)
    ex += sc.block(sc.label("NEVER CHIEF OF STAFF", 0, 0, 44, "mono r", 900), e(2) - 2.2, 116, 400)
    ex += sc.block(sc.label("THE ARMY PASSED HIM OVER", 0, 0, 30, "mono dim", 900), e(2) - 1.4, 116, 470)
    sc.plate(l(2), end(2), "sharon_bush_2005", side="left", era="a", extra=ex.replace("left:110px", "left:1010px").replace("left:116px", "left:1016px"))
    title(sc, l(3), end(3), "Out of Gaza", "AUGUST TO SEPTEMBER 2005 · EVERY SETTLER, EVERY SOLDIER", era="a", size=110)
    title(sc, l(4), sc.dur, "4 January 2006", "A MASSIVE STROKE · HE NEVER FINISHED HIS TERM", era="a", size=100)


def s13(sc):
    l, e, end = sc.l, sc.e, sc.end
    title(sc, l(1), end(1), "So here is the record.", None, size=100)
    t = l(2)
    ex = photo_card(sc, "rabin_1974_ford", t + 0.2, 110, 200, 330, 420, "a", "RABIN · 1974", "RESIGNED", rot=(6, 3), focus="50% 20%")
    ex += photo_card(sc, "rabin_couple_1995", t + 1.4, 520, 260, 420, 300, "a", "RABIN · 1992", "ASSASSINATED", rot=(3, 1))
    ex += photo_card(sc, "barak_portrait_1999", t + 2.6, 1020, 200, 330, 420, "a", "BARAK · 1999", "RESIGNED", rot=(-3, -1), focus="50% 20%")
    ex += photo_card(sc, "sharon_bush_2005", e(2) - 2.0, 1430, 260, 420, 300, "a", "SHARON · 2001", "STROKE", rot=(-6, -3))
    sc.clip(l(2), end(2), '<div class="fill"></div>' + ex)
    title(sc, l(3), end(3), "Not a lost war. Politics.", "COALITIONS · PEACE MOVES THAT SPLIT THE COUNTRY", era="a", size=90)
    title(sc, l(4), end(4), "A general commands. A prime minister persuades.", None, size=74)
    ex = sc.words("He starts with no majority at all.", l(5) + 0.2, e(5), 110, 330, 760, 66, cls="serif n")
    sc.plate(l(5), sc.dur, "eisenkot_portrait", side="right", era="c", extra=ex, focus="50% 25%")


def s14(sc):
    l, e, end = sc.l, sc.e, sc.end
    split2(sc, l(1), end(1), "rabin_1974_ford", "eisenkot_portrait", "RABIN · 1974", "EISENKOT · 2026", words3=["A SURPRISE ATTACK · AN INQUIRY"])
    split2(sc, l(2), end(2), "barak_portrait_1999", "eisenkot_portrait", "BARAK · 1999", "EISENKOT · 2026", words3=["BIG HOPES · A FRAGILE COALITION"])
    ex = sc.words("Will the third general break the pattern?", l(3) + 0.2, l(3) + 2.4, 160, 300, 1600, 76, cls="serif n", align="center")
    ex += sc.block(sc.label("58 VOTES · A FEW HUNDRED DAYS", 0, 0, 40, "mono c", 1600, "center"), e(3) - 2.0, 160, 640)
    sc.clip(l(3), sc.dur, '<div class="fill"></div>' + ex)


def s15(sc):
    l = sc.l
    ex = sc.words("Israel's last two surprise attacks, side by side.", l(1) + 0.2, l(1) + 2.0, 160, 160, 1600, 60, cls="serif n", align="center")
    ex += sc.block(sc.label("1973 VS 2023", 0, 0, 120, "serif a", 900, "center"), l(1) + 1.0, 140, 460)
    ex += '<div style="position:absolute;left:150px;top:620px;width:880px;height:300px;border:2px solid rgba(243,239,230,.35)"></div>'
    ex += sc.block(sc.label("WATCH NEXT", 0, 0, 30, "mono n", 900, "center"), l(1) + 1.4, 140, 660)
    sc.clip(l(1), sc.dur, '<div class="fill"></div>' + ex)


def auto(sc):
    """Placeholder until a scene gets its own shot list: each line's text arrives as kinetic type."""
    for i in range(1, len(sc.L) + 1):
        ex = sc.words(SCRIPT_LINES[sc.id][i - 1], sc.l(i) + 0.1, sc.e(i) - 0.2, 160, 380, 1600, 58, cls="serif n", align="center")
        sc.clip(sc.l(i), sc.end(i), '<div class="fill"></div>' + ex)


import json as _json
from pathlib import Path as _P
_S = _json.load(open(_P(__file__).resolve().parent.parent / "script/script.json"))
SCRIPT_LINES = {s["id"]: s["lines"] for s in _S["scenes"]}
ERAS = {"s01": "a", "s02": "c", "s03": "c", "s04": "a", "s05": "a", "s06": "a", "s07": "a", "s08": "a", "s09": "a", "s10": "a", "s11": "a", "s12": "a", "s13": "n", "s14": "c", "s15": "n"}
SCENES = {sid: (ERAS[sid], globals().get(sid, auto)) for sid in SCRIPT_LINES}
SFX = {"s01": lambda sc: [("boom", sc.l(2)), ("thump", sc.l(4) + 2.6), ("boom", sc.l(6) + 0.2), ("whoosh", sc.l(8))]}
