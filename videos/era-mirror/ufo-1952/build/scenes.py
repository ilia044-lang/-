"""Shot lists for "UFOs Over the White House, 1952". Each function receives a Scene (see gen.py):
sc.l(i) = start of line i, sc.e(i) = end of line i, sc.end(i) = start of the next line.
Eras: "a" amber = 1952, "c" cyan = 2026, "n" neutral. Radar shots are green and labelled RECONSTRUCTION."""
import html, json
from pathlib import Path
esc = html.escape
ROOT = Path(__file__).resolve().parent.parent
SCRIPT_LINES = [s["id"] for s in json.load(open(ROOT / "script/script.json"))["scenes"]]
P = {"wh": (38.8977, -77.0365), "cap": (38.8899, -77.0091), "dca": (38.8512, -77.0402), "adw": (38.8108, -76.8670),
     "riv": (38.9630, -76.9310), "hern": (38.9696, -77.3861)}


def B(lat, lon, t=0.3, **k):
    d = {"lat": lat, "lon": lon, "t": t}; d.update(k); return d


def stamp(sc, text, t, x, y, era, size=150):
    return sc.block(sc.label(text, 0, 0, size, f"serif {era}", 1600), t, x, y)


def title(sc, t0, t1, text, sub=None, era="n", size=110, color="n"):
    ex = sc.words(text, t0 + 0.15, t0 + 0.15 + min(1.6, (t1 - t0) * 0.45), 160, 400 if sub else 440, 1600, size, cls=f"serif {color}", align="center")
    if sub:
        ex += sc.block(sc.label(sub, 0, 0, 34, f"mono {era}", 1600, "center"), t0 + 0.9, 160, 400 + size * 1.3 + 30)
    return sc.clip(t0, t1, '<div class="fill"></div>' + ex)


def card(sc, t0, t1, header, lines, era="a", recon=False, w=1100, src=None, size=34):
    n = len(lines)
    step = max(0.5, (t1 - t0 - 1.2) / max(1, n))
    rows = [(txt, t0 + 0.5 + i * step, (t0 + 0.9 + i * step) if "[[" in txt else None) for i, txt in enumerate(lines)]
    html_, pid = sc.paper(header, rows, (1920 - w) // 2, 200, w, size=size)
    sc.tilt(pid, t0, t1 + 0.3, rot=(-4, 3), sc=(0.97, 1.02), rx=(3, -1))
    sid = sc.clip(t0, t1, '<div class="fill"></div>' + html_)
    if recon:
        sc.over(t0 + 0.3, t1, '<div class="recon">RECONSTRUCTION</div>')
    if src:
        sc.src(t0 + 0.4, t1, src)
    return sid


def headline(sc, t0, t1, text, note, era="a"):
    """A newspaper headline set in type (wording as quoted by Ruppelt), not a scan."""
    hid = sc.uid("h")
    sc.js.append(f'tl.fromTo("#{hid}",{{opacity:0,scale:1.15,rotation:-3}},{{opacity:1,scale:1,rotation:-1.2,duration:0.5,ease:"expo.out"}},{t0 + 0.2:.3f});')
    sc.js.append(f'tl.to("#{hid}",{{scale:1.04,duration:{t1 - t0:.2f},ease:"none"}},{t0 + 0.7:.3f});')
    ex = (f'<div id="{hid}" style="position:absolute;left:210px;top:250px;width:1500px;padding:56px 70px;background:#ece3cf;color:#141210;box-shadow:0 50px 120px rgba(0,0,0,.7)">'
          f'<div style="font-family:\'Playfair Display\',serif;font-weight:700;font-size:96px;line-height:1.02;text-transform:uppercase;letter-spacing:-.01em">{esc(text)}</div></div>')
    ex += sc.block(sc.label(note, 0, 0, 24, f"mono {era}", 1500), t0 + 0.8, 216, 880)
    return sc.clip(t0, t1, '<div class="fill"></div>' + ex)


def quote(sc, t0, t1, who, text, era="a", size=60, src=None):
    ex = sc.block(sc.label(who, 0, 0, 30, f"mono {era}", 1500), t0 + 0.2, 216, 250)
    ex += sc.words("“" + text + "”", t0 + 0.4, t0 + 0.4 + min(3.5, (t1 - t0) * 0.6), 210, 310, 1500, size, cls="serif n", lh=1.18)
    sid = sc.clip(t0, t1, '<div class="fill"></div>' + ex)
    if src:
        sc.src(t0 + 0.4, t1, src)
    return sid


def big(sc, t0, t1, frm, to, suf, label, era="a", sub=None, dur=1.6, comma=True):
    ex = sc.counter(t0 + 0.3, frm, to, 160, 300, 260, f"serif {era}", 1600, "center", dur=dur, suf=suf, comma=comma)
    ex += sc.block(sc.label(label, 0, 0, 40, "mono n", 1600, "center"), t0 + 0.8, 160, 640)
    if sub:
        ex += sc.block(sc.label(sub, 0, 0, 28, "mono dim", 1600, "center"), t0 + 1.2, 160, 710)
    return sc.clip(t0, t1, '<div class="fill"></div>' + ex)


def orb(sc, t0, t1, top, text, sub):
    gid = sc.uid("g")
    sc.js.append(f'tl.fromTo("#{gid}",{{opacity:0,scale:0.5}},{{opacity:1,scale:1.15,duration:{t1 - t0:.2f},ease:"sine.out"}},{t0:.3f});')
    ex = (f'<div id="{gid}" style="position:absolute;left:810px;top:150px;width:300px;height:300px;border-radius:50%;'
          f'background:radial-gradient(circle,#fff1c9 0%,#ffb04a 22%,rgba(255,120,30,.45) 45%,rgba(10,11,14,0) 72%);filter:blur(2px)"></div>')
    ex += sc.block(sc.label(top, 0, 0, 30, "mono a", 1600, "center"), t0 + 0.3, 160, 520)
    ex += sc.block(sc.label(text, 0, 0, 84, "serif n", 1600, "center"), t0 + 0.6, 160, 580)
    ex += sc.block(sc.label(sub, 0, 0, 26, "mono dim", 1600, "center"), t0 + 1.0, 160, 710)
    sid = sc.clip(t0, t1, '<div class="fill"></div>' + ex)
    sc.over(t0 + 0.3, t1, '<div class="recon">ILLUSTRATION</div>')
    return sid


def inversion(sc, t0, t1):
    """Simple diagram: warm layer over cool air bends the radar beam back to the ground."""
    pid = sc.uid("i")
    sc.js.append(f'tl.fromTo("#{pid}",{{strokeDashoffset:1400}},{{strokeDashoffset:0,duration:{min(3.0, t1 - t0 - 0.5):.2f},ease:"power1.inOut"}},{t0 + 0.4:.3f});')
    svg = (f'<svg style="position:absolute;left:0;top:0" width="1920" height="1080">'
           f'<rect x="0" y="300" width="1920" height="160" fill="rgba(230,169,78,.18)"/><rect x="0" y="460" width="1920" height="360" fill="rgba(86,200,245,.10)"/>'
           f'<rect x="0" y="820" width="1920" height="12" fill="rgba(243,239,230,.5)"/>'
           f'<path id="{pid}" d="M 240 800 Q 900 300 1560 800" fill="none" stroke="#7dff9a" stroke-width="6" stroke-dasharray="1400" stroke-dashoffset="1400"/>'
           f'<rect x="215" y="760" width="50" height="60" fill="#7dff9a"/><rect x="1530" y="790" width="60" height="30" fill="rgba(243,239,230,.8)"/></svg>')
    ex = svg + sc.label("WARM AIR", 1560, 360, 32, "mono a", 300) + sc.label("COOL AIR", 1560, 600, 32, "mono c", 300)
    ex += sc.label("RADAR", 170, 860, 28, "mono n", 300) + sc.label("A TARGET ON THE GROUND", 1300, 860, 28, "mono n", 600)
    sid = sc.clip(t0, t1, '<div class="fill"></div>' + ex)
    sc.over(t0 + 0.3, t1, '<div class="recon">DIAGRAM</div>')
    return sid


def film(sc, t0, t1, start, label, sub, era="a", rate=1.0):
    """The 1952 NARA film (public domain) as a tilted print."""
    ex = sc.block(sc.label(label, 0, 0, 30, f"mono {era}", 1400), t0 + 0.3, 260, 960)
    ex += sc.block(sc.label(sub, 0, 0, 22, "mono dim", 1400), t0 + 0.6, 260, 1000)
    return sc.vid(t0, t1, "samford.mp4", media_start=start, rate=rate, mode="card", era=era, extra=ex,
                  credit="U.S. Air Force film, 31 July 1952 · National Archives 25738 · Public domain", grade=False)


def s01(sc):
    l, e, end = sc.l, sc.e, sc.end
    blips = [B(*P["wh"], 0.6), B(38.905, -77.02, 1.0, to=(38.893, -77.03, 3)), B(38.88, -76.99, 1.4, to=(38.89, -77.0, 3))]
    ex = stamp(sc, "JULY 1952", 0.0, 110, 120, "a", 120)
    sc.radar(0, end(1), blips, extra=ex, miles=8, labels=("WHITE HOUSE", "CAPITOL", "NATIONAL AIRPORT"))
    ex = sc.block(sc.label("DEPARTMENT OF WAR · RELEASE 09", 0, 0, 30, "mono c", 1000), l(2) + 0.2, 160, 250)
    ex += sc.block(sc.label("11 DECEMBER 2026", 0, 0, 110, "serif n", 1400), l(2) + 0.5, 150, 300)
    ex += sc.counter(l(2) + 1.6, 0, 58, 160, 520, 220, "serif c", 600, dur=1.4)
    ex += sc.block(sc.label("FILES ON THE WASHINGTON SIGHTINGS", 0, 0, 34, "mono n", 1200), l(2) + 2.2, 168, 780)
    sc.clip(l(2), end(2), '<div class="fill"></div>' + ex)
    seven = [B(38.80 + 0.012 * i, -76.84 + 0.01 * (i % 3), 0.2 + 0.25 * i) for i in range(7)]
    mid = l(3) + (end(3) - l(3)) * 0.55
    sc.radar(l(3), mid, seven, miles=20, extra=stamp(sc, "7", l(3) + 0.3, 140, 160, "a", 200))
    sc.plate(mid, end(3), "f94_night", side="center", era="a", name="LOCKHEED F-94 STARFIRE", sub="An interceptor at night, 1953. The type sent over Washington")
    film(sc, l(4), end(4), 40, "MAJ. GEN. JOHN SAMFORD", "Air Force director of intelligence, 1952")
    headline(sc, l(5), end(5), "Air Force debunks saucers as just natural phenomena", "THE NEXT MORNING'S HEADLINES, AS QUOTED BY EDWARD RUPPELT")
    ex = sc.block(sc.label("CAPT. EDWARD J. RUPPELT", 0, 0, 34, "mono a", 900), l(6) + 0.4, 116, 300)
    ex += sc.block(sc.label("HEAD OF PROJECT BLUE BOOK", 0, 0, 64, "serif n", 820), l(6) + 0.7, 110, 350)
    sc.plate(l(6), end(6), "ruppelt", side="right", era="a", extra=ex, name="RUPPELT AT THE 'UNKNOWN SIGHTINGS 1952' MAP", sub="Wright-Patterson AFB, March 1953")
    ex = sc.words("What was on that screen?", l(7) + 0.2, l(7) + 1.4, 160, 380, 1600, 110, cls="serif n", align="center")
    ex += sc.block(sc.label("THE ANSWER THEY GAVE · THE FILE THEY KEPT", 0, 0, 36, "mono a", 1600, "center"), e(7) - 2.2, 160, 600)
    sc.clip(l(7), sc.dur, '<div class="fill"></div>' + ex)


def s02(sc):
    l, e, end = sc.l, sc.e, sc.end
    card(sc, l(1), end(1), "DEPARTMENT OF WAR · WAR.GOV/UFO", ["Program: PURSUE", "[[Release 09 · 11 December 2026]]", "First release: 8 May 2026"], era="c", src="CBS News · Interesting Engineering, 11 Dec 2026")
    ex = sc.counter(l(2) + 0.3, 0, 81, 260, 300, 240, "serif n", 600, "center", dur=1.2)
    ex += sc.block(sc.label("FILES IN THE RELEASE", 0, 0, 32, "mono n", 700, "center"), l(2) + 0.8, 210, 600)
    ex += sc.counter(l(2) + 2.2, 0, 58, 1060, 300, 240, "serif c", 600, "center", dur=1.2)
    ex += sc.block(sc.label("ABOUT WASHINGTON, 1952", 0, 0, 32, "mono c", 700, "center"), l(2) + 2.6, 1010, 600)
    sc.clip(l(2), end(2), '<div class="fill"></div>' + ex)
    card(sc, l(3), end(3), "WHAT IS INSIDE", ["18 Project Blue Book case files", "Air Force intelligence reports", "[[Recordings of the July 29, 1952 press conference]]"], era="c")
    ex = sc.words("Unresolved.", l(4) + 0.2, l(4) + 0.9, 160, 400, 1600, 150, cls="serif c", align="center")
    ex += sc.block(sc.label("THE DEPARTMENT'S OWN WORD FOR THESE CASES", 0, 0, 34, "mono n", 1600, "center"), l(4) + 1.0, 160, 620)
    sc.clip(l(4), end(4), '<div class="fill"></div>' + ex)
    ex = stamp(sc, "74 YEARS", l(5) + 0.3, 110, 160, "a", 120)
    sc.plate(l(5), sc.dur, "map_usgs_1951", side="right", era="a", extra=ex, name="WASHINGTON, 1951", sub="U.S. Geological Survey map", tilt=(4, -2))


def s03(sc):
    l, e, end = sc.l, sc.e, sc.end
    ex = stamp(sc, "1952", l(1) + 0.2, 110, 150, "a", 150)
    ex += sc.block(sc.label("KOREA · THE COLD WAR · RECORD UFO REPORTS", 0, 0, 30, "mono a", 820), l(1) + 1.0, 116, 340)
    sc.plate(l(1), end(1), "f94_d", side="right", era="a", extra=ex, name="F-94 INTERCEPTORS", sub="U.S. Air Force air defense, early 1950s")
    ex = sc.block(sc.label("JULY 10 TO 16", 0, 0, 34, "mono a", 800), l(2) + 0.3, 116, 300)
    ex += sc.block(sc.label("AIRLINE CREWS REPORT LIGHTS", 0, 0, 60, "serif n", 780), l(2) + 0.6, 110, 350)
    sc.plate(l(2), end(2), "dca_atc_1958", side="right", era="a", extra=ex, name="WASHINGTON NATIONAL AIRPORT TOWER", sub="Photo: June 1958")
    card(sc, l(3), end(3), "CIA · INTERNAL DISCUSSION, 1952", ["Officials wondered whether the reports", "might reflect", "[[“midsummer madness”]]"], era="a", src="Gerald Haines, CIA's Role in the Study of UFOs, CIA, 1997")
    title(sc, l(4), sc.dur, "Saturday, July 19, 1952", "WASHINGTON, D.C.", era="a")


def s04(sc):
    l, e, end = sc.l, sc.e, sc.end
    ex = stamp(sc, "11:40 PM", l(1) + 0.2, 110, 150, "a", 140)
    sc.plate(l(1), end(1), "dca_1941", side="right", era="a", extra=ex, name="WASHINGTON NATIONAL AIRPORT, CONTROL TOWER", sub="Photo: 1941")
    ex = sc.block(sc.label("ED NUGENT", 0, 0, 34, "mono a", 900), l(2) + 0.3, 116, 300)
    ex += sc.block(sc.label("ALONE AT THE SCOPE", 0, 0, 72, "serif n", 820), l(2) + 0.6, 110, 350)
    sc.plate(l(2), end(2), "ppi_1945", side="right", era="a", extra=ex, name="A RADAR SCOPE OF THE ERA", sub="Bell Telephone Magazine, 1945")
    seven = [B(38.795 + 0.01 * i, -76.85 + 0.012 * (i % 3), 0.2 + 0.3 * i) for i in range(7)]
    sc.radar(l(3), end(3), seven, miles=20, extra=stamp(sc, "7 TARGETS", l(3) + 0.4, 110, 140, "a", 70))
    drift = [B(38.80, -76.86, 0.1, to=(38.82, -76.92, 3.0)), B(38.81, -76.85, 0.1, to=(38.83, -76.91, 3.0)),
             B(38.79, -76.84, 0.1, to=(39.10, -76.30, 1.2), ease="power3.in", **{"out": 4.6}), B(38.82, -76.87, 0.1, to=(38.40, -76.40, 1.2), ease="power3.in", **{"out": 4.7})]
    sc.radar(l(4), end(4), drift, miles=20, extra=sc.block(sc.label("100 MPH · THEN GONE", 0, 0, 34, "mono a", 900), l(4) + 0.5, 116, 160))
    card(sc, l(5), end(5), "ARTC RADAR ROOM · WASHINGTON NATIONAL", ["Senior controller called in", "Technician checks the set:", "[[working normally]]"], era="a", recon=True)
    sc.radar(l(6), end(6), [B(38.83, -76.95, 0.3), B(38.86, -76.97, 0.6), B(38.82, -76.90, 0.9)], miles=20,
             labels=("WHITE HOUSE", "CAPITOL", "NATIONAL AIRPORT", "ANDREWS AFB", "BOLLING AFB"), extra=sc.block(sc.label("3 RADARS · SAME TARGETS", 0, 0, 34, "mono a", 900), l(6) + 0.4, 116, 160))
    cross = [B(38.91, -77.06, 0.2, to=(38.893, -77.03, 2.5)), B(38.87, -76.99, 0.5, to=(38.889, -77.012, 2.5))]
    sc.radar(l(7), end(7), cross, miles=6, labels=("WHITE HOUSE", "CAPITOL", "NATIONAL AIRPORT"),
             extra=sc.block(sc.label("RESTRICTED AIRSPACE", 0, 0, 34, "mono r", 900), l(7) + 0.6, 116, 160))
    big(sc, l(8), sc.dur, 0, 7000, " MPH", "ONE TARGET, AS CLOCKED THAT NIGHT", era="a", sub="Source: Edward Ruppelt, The Report on Unidentified Flying Objects")


def s05(sc):
    l, e, end = sc.l, sc.e, sc.end
    title(sc, l(1), end(1), "Then the pilots see lights.", None, size=96)
    quote(sc, l(2), end(2), "CAPITAL AIRLINES PILOT · OVER THE RADIO", "There's one, off to the right, and there it goes.", size=70, src="As recorded by Edward Ruppelt, 1956")
    sc.radar(l(3), end(3), [B(38.87, -77.06, 0.2, out=e(3) - l(3) - 0.6)], miles=6, labels=("WHITE HOUSE", "NATIONAL AIRPORT"))
    orb(sc, l(4), end(4), "ANDREWS AFB TOWER", "A huge, fiery orange sphere", "THEIR WORDS THAT NIGHT")
    title(sc, l(5), end(5), "Send interceptors.", "AGAIN · AND AGAIN", era="a", size=110)
    ex = stamp(sc, "DAWN", l(6) + 0.3, 110, 150, "a", 150)
    sc.plate(l(6), sc.dur, "f94_a", side="right", era="a", extra=ex, name="LOCKHEED F-94 STARFIRE", sub="San Diego Air & Space Museum")


def s06(sc):
    l, e, end = sc.l, sc.e, sc.end
    ex = sc.block(sc.label("MONDAY, JULY 21", 0, 0, 34, "mono a", 900), l(1) + 0.3, 116, 300)
    ex += sc.block(sc.label("THE MAN IN CHARGE", 0, 0, 72, "serif n", 820), l(1) + 0.6, 110, 350)
    sc.plate(l(1), end(1), "ruppelt", side="right", era="a", extra=ex, name="CAPT. EDWARD J. RUPPELT", sub="Project Blue Book, 1953")
    headline(sc, l(2), end(2), "Interceptors chase flying saucers over Washington, D.C.", "THE HEADLINE HE READ, AS HE QUOTED IT")
    title(sc, l(3), end(3), "“No comment.”", "THE PENTAGON TO REPORTERS", era="a", size=130)
    card(sc, l(4), end(4), "RUPPELT'S REQUESTS · JULY 21", ["Staff car: [[denied]]", "Only for senior colonels and generals"], era="a")
    card(sc, l(5), end(5), "RUPPELT'S REQUESTS · JULY 21", ["Staff car: denied", "Rental car: [[denied]]", "Advice: take the bus"], era="a")
    big(sc, l(6), end(6), 0, 5, ":00 PM", "THE FINANCE OFFICE CLOSES", era="a", dur=0.8)
    quote(sc, l(7), sc.dur, "EDWARD RUPPELT, 5:01 PM", "If saucers were buzzing Pennsylvania Avenue in formation I couldn't care less.", size=60, src="The Report on Unidentified Flying Objects, 1956")


def s07(sc):
    l, e, end = sc.l, sc.e, sc.end
    title(sc, l(1), end(1), "Saturday, July 26 · 10:30 PM", "ONE WEEK LATER", era="a", size=96)
    arc = [B(38.95, -77.33, 0.2), B(38.98, -77.20, 0.5), B(38.99, -77.05, 0.8), B(38.96, -76.95, 1.1), B(38.90, -76.88, 1.4), B(38.83, -76.86, 1.7)]
    sc.radar(l(2), end(2), arc, miles=20, labels=("WHITE HOUSE", "NATIONAL AIRPORT", "ANDREWS AFB", "HERNDON"), extra=sc.block(sc.label("AN ARC AROUND THE CITY", 0, 0, 34, "mono a", 900), l(2) + 0.4, 116, 160))
    marks = "".join(f'<div style="position:absolute;left:{sc.rxy(b["lat"], b["lon"])[0] - 16:.0f}px;top:{sc.rxy(b["lat"], b["lon"])[1] - 16:.0f}px;width:32px;height:32px;border:3px solid #e6a94e"></div>' for b in arc)
    sc.radar(l(3), end(3), arc, miles=20, labels=("NATIONAL AIRPORT", "ANDREWS AFB", "HERNDON"), extra=sc.block(marks, l(3) + 0.8) + sc.block(sc.label("A PLASTIC MARKER ON EVERY BLIP", 0, 0, 34, "mono a", 900), l(3) + 0.4, 116, 160))
    card(sc, l(4), end(4), "ARTC RADAR ROOM · JULY 26", ["Air Force intelligence officers: present", "Jets called in", "[[Reporters: asked to leave]]"], era="a", recon=True)
    ex = sc.block(sc.label("MIDNIGHT", 0, 0, 34, "mono a", 900), l(5) + 0.3, 116, 300)
    ex += sc.block(sc.label("FROM NEW CASTLE, DELAWARE", 0, 0, 64, "serif n", 820), l(5) + 0.6, 110, 350)
    sc.plate(l(5), end(5), "f94_b", side="right", era="a", extra=ex, name="LOCKHEED F-94B STARFIRES, 1952", sub="U.S. Air Force")
    sc.radar(l(6), end(6), [dict(b, out=1.4) for b in arc], miles=20, labels=("NATIONAL AIRPORT", "ANDREWS AFB"), extra=sc.block(sc.label("THE JETS ARRIVE", 0, 0, 34, "mono a", 900), l(6) + 0.3, 116, 160))
    sc.radar(l(7), sc.dur, [dict(b, t=0.4 + 0.2 * i) for i, b in enumerate(arc)], miles=20, labels=("NATIONAL AIRPORT", "ANDREWS AFB"), extra=sc.block(sc.label("THE JETS LEAVE", 0, 0, 34, "mono a", 900), l(7) + 0.3, 116, 160))


def s08(sc):
    l, e, end = sc.l, sc.e, sc.end
    jet = B(38.99, -76.95, 0.2, to=(38.86, -76.95, 5))
    sc.radar(l(1), end(1), [jet, B(38.88, -76.93, 0.3), B(38.85, -76.98, 0.5), B(38.83, -76.92, 0.7)], miles=20, labels=("NATIONAL AIRPORT", "ANDREWS AFB"))
    ex = sc.block(sc.label("LT. WILLIAM PATTERSON", 0, 0, 34, "mono a", 900), l(2) + 0.3, 116, 300)
    ex += sc.block(sc.label("FULL THROTTLE", 0, 0, 80, "serif n", 820), l(2) + 0.6, 110, 350)
    sc.plate(l(2), end(2), "f94_c", side="right", era="a", extra=ex, name="LOCKHEED F-94B STARFIRE", sub="The type he flew. U.S. Air Force photo")
    quote(sc, l(3), end(3), "LT. WILLIAM PATTERSON, F-94 PILOT, TO REPORTERS", "I saw several bright lights. I was at my maximum speed, but even then I had no closing speed.", size=56, src="Quoted in Ruppelt, 1956")
    sc.radar(l(4), sc.dur, [], miles=20, labels=("NATIONAL AIRPORT", "ANDREWS AFB"), extra=stamp(sc, "SUNRISE", l(4) + 0.6, 110, 140, "a", 90))


def s08b(sc):
    l, e, end = sc.l, sc.e, sc.end
    title(sc, l(1), end(1), "Langley, Virginia", "THE SAME NIGHT · ABOUT 130 MILES SOUTH", era="a", size=110)
    ex = sc.words("Lock-on.", l(2) + 0.2, l(2) + 0.6, 160, 340, 1600, 120, cls="serif n", align="center")
    ex += sc.block(sc.label("BROKEN", 0, 0, 120, "serif r", 1600, "center"), l(2) + 1.6, 160, 500)
    sc.clip(l(2), end(2), '<div class="fill"></div>' + ex)
    big(sc, l(3), sc.dur, 0, 2600, " MPH", "LANGLEY RADAR ESTIMATE · NOT WASHINGTON", era="c", sub="Release 09, December 2026")


def s09(sc):
    l, e, end = sc.l, sc.e, sc.end
    title(sc, l(1), end(1), "10:00 AM", "AIR FORCE INTELLIGENCE · THE PENTAGON", era="a", size=150)
    ex = sc.block(sc.label("THE WHITE HOUSE CALLS", 0, 0, 34, "mono a", 900), l(2) + 0.3, 116, 300)
    ex += sc.block(sc.label("AT TRUMAN'S REQUEST", 0, 0, 70, "serif n", 820), l(2) + 0.6, 110, 350)
    sc.plate(l(2), end(2), "truman_dca", side="right", era="a", extra=ex, name="PRESIDENT HARRY S. TRUMAN", sub="Washington National Airport, November 1950")
    quote(sc, l(3), sc.dur, "RUPPELT TO THE PRESIDENT'S AIR AIDE", "The radar target could have been caused by weather but we had no proof.", size=60, src="The Report on Unidentified Flying Objects, 1956")


def s10(sc):
    l, e, end = sc.l, sc.e, sc.end
    title(sc, l(1), end(1), "Tuesday, July 29 · 4:00 PM", "THE PENTAGON", era="a", size=100)
    ex = sc.block(sc.label("MAJ. GEN. JOHN SAMFORD", 0, 0, 34, "mono a", 900), l(2) + 0.3, 116, 300)
    ex += sc.block(sc.label("THE LARGEST AIR FORCE PRESS CONFERENCE SINCE WORLD WAR II", 0, 0, 52, "serif n", 820), l(2) + 0.6, 110, 350)
    sc.plate(l(2), end(2), "samford_portrait2", side="right", era="a", extra=ex, name="SAMFORD, DIRECTOR OF INTELLIGENCE", sub="Photo: 1956")
    card(sc, l(3), end(3), "THE RADAR QUESTIONS GO TO", ["Capt. Roy James, radar specialist", "[[Arrived in Washington that morning]]"], era="a")
    inversion(sc, l(4), end(4))
    headline(sc, l(5), end(5), "Air Force debunks saucers as just natural phenomena", "JULY 30, 1952 · AS QUOTED BY EDWARD RUPPELT")
    film(sc, l(6), end(6), 21, "THE SAME WEEK, ON FILM", "Samford's filmed statement, 31 July 1952")
    # real audio from the 1952 film: show the film itself with his words as captions
    ex7 = sc.block(sc.label("“…credible observers of relatively incredible things.”", 0, 0, 44, "serif n", 1500, "center"), l(7) + 5.5, 210, 960)
    sc.vid(l(7), end(7), "samford.mp4", media_start=114.5, mode="full", era="a", grade=False, push=(1.0, 1.06),
           credit="U.S. Air Force film, 31 July 1952 · National Archives 25738 · Public domain",
           extra=sc.block(sc.label("MAJ. GEN. JOHN SAMFORD · HIS OWN VOICE, 1952", 0, 0, 28, "mono a", 1200), l(7) + 0.4, 116, 70) + ex7)
    ex8 = sc.block(sc.label("“…in no way connected with any secret development by any department of the United States.”", 0, 0, 40, "serif n", 1500, "center"), l(8) + 1.5, 210, 930)
    sc.vid(l(8), end(8), "samford.mp4", media_start=199.8, mode="full", era="a", grade=False, push=(1.04, 1.1),
           credit="U.S. Air Force film, 31 July 1952 · National Archives 25738 · Public domain",
           extra=sc.block(sc.label("MAJ. GEN. JOHN SAMFORD · 1952", 0, 0, 28, "mono a", 1200), l(8) + 0.3, 116, 70) + ex8)
    film(sc, l(9), sc.dur, 252, "DONALD KEYHOE · AUTHOR, FLYING SAUCERS ARE REAL", "His claim: they come from another planet. Same reel, 1952")


def s11(sc):
    l, e, end = sc.l, sc.e, sc.end
    title(sc, l(1), end(1), "Here is the turn.", None, size=120)
    card(sc, l(2), end(2), "RUPPELT · THE REPORT ON UNIDENTIFIED FLYING OBJECTS, 1956", ["The press took “inversion” as the answer.", "Inside the files, both Washington sightings:", "[[still carried as unknowns]]"], era="a", w=1300)
    card(sc, l(3), end(3), "REASON FOR DOUBT · 1", ["The Andrews tower crew, questioned later:", "[[“merely a star”]]"], era="a")
    card(sc, l(4), end(4), "REASON FOR DOUBT · 2", ["A radar “UFO” an airliner was sent to find:", "[[the Wilson Line moonlight steamboat to Mount Vernon]]"], era="a", w=1300)
    ex = sc.block(sc.label("INVERSIONS IN WASHINGTON", 0, 0, 34, "mono n", 760, "center"), l(5) + 0.4, 160, 300)
    ex += sc.block(sc.label("Almost every night", 0, 0, 80, "serif c", 760, "center"), l(5) + 0.9, 160, 360)
    ex += sc.block(sc.label("SOLID-LOOKING TARGETS", 0, 0, 34, "mono n", 760, "center"), l(5) + 2.4, 1000, 300)
    ex += sc.block(sc.label("A few nights", 0, 0, 80, "serif a", 760, "center"), l(5) + 2.9, 1000, 360)
    ex += sc.block(sc.label("JUNE TO AUGUST 1952 · RUPPELT'S CHECK", 0, 0, 28, "mono dim", 1600, "center"), l(5) + 3.5, 160, 560)
    sc.clip(l(5), end(5), '<div class="fill"></div>' + ex)
    quote(sc, l(6), sc.dur, "EDWARD RUPPELT, 1956", "So the Washington National Airport Sightings are still unknowns.", size=66)


def s12(sc):
    l, e, end = sc.l, sc.e, sc.end
    title(sc, l(1), end(1), "Not a deeper investigation.", None, size=100)
    card(sc, l(2), end(2), "THE ROBERTSON PANEL · JANUARY 1953", ["Scientists convened by the CIA", "Recommendation to the National Security Council:", "[[debunk UFO reports]]"], era="a", src="Gerald Haines, CIA, 1997")
    ex = stamp(sc, "17 DEC 1969", l(3) + 0.3, 160, 250, "a", 150)
    ex += sc.block(sc.label("PROJECT BLUE BOOK SHUT DOWN", 0, 0, 40, "mono n", 1600), l(3) + 1.0, 168, 470)
    ex += sc.counter(l(3) + 2.4, 0, 57, 160, 580, 160, "serif c", 600, dur=1.2)
    ex += sc.block(sc.label("YEARS AGO THIS WEEK", 0, 0, 34, "mono c", 900), l(3) + 2.8, 168, 790)
    sc.clip(l(3), sc.dur, '<div class="fill"></div>' + ex)


def s13(sc):
    l, e, end = sc.l, sc.e, sc.end
    card(sc, l(1), end(1), "WAR.GOV/UFO · RELEASE 09", ["Washington, 1952: 58 files", "[[Open to anyone]]"], era="c")
    ex = sc.block(sc.label("1952", 0, 0, 34, "mono a", 700, "center"), l(2) + 0.3, 200, 330)
    ex += sc.block(sc.label("Weather", 0, 0, 110, "serif a", 700, "center"), l(2) + 0.6, 200, 390)
    ex += sc.block(sc.label("2026", 0, 0, 34, "mono c", 700, "center"), l(2) + 1.6, 1020, 330)
    ex += sc.block(sc.label("Unresolved", 0, 0, 110, "serif c", 700, "center"), l(2) + 1.9, 1020, 390)
    sc.clip(l(2), end(2), '<div class="fill"></div><div class="bar" style="left:958px;top:280px;width:4px;height:360px;background:#f3efe6"></div>' + ex)
    card(sc, l(3), end(3), "AARO + FBI · 2026 MEMO", ["Two federal personnel", "A smoke-like object near a sensitive site", "[[“warrants further investigation”]]"], era="c", src="CBS News, 11 Dec 2026")
    card(sc, l(4), end(4), "A 1952 FILE IN THE RELEASE", ["A consultant's idea: use the saucer scare", "to worry the Soviets", "[[Air Force intelligence: rejected]]"], era="a", src="As reported by CBS News, 11 Dec 2026")
    ex = sc.block(sc.label("1952", 0, 0, 34, "mono a", 700, "center"), l(5) + 0.3, 200, 330)
    ex += sc.block(sc.label("A press conference", 0, 0, 72, "serif a", 700, "center"), l(5) + 0.6, 200, 390)
    ex += sc.block(sc.label("2026", 0, 0, 34, "mono c", 700, "center"), l(5) + 1.8, 1020, 330)
    ex += sc.block(sc.label("A file", 0, 0, 72, "serif c", 700, "center"), l(5) + 2.1, 1020, 390)
    sc.clip(l(5), end(5), '<div class="fill"></div><div class="bar" style="left:958px;top:280px;width:4px;height:360px;background:#f3efe6"></div>' + ex)
    blips = [B(38.95, -77.33, 0.3), B(38.99, -77.05, 0.8), B(38.83, -76.86, 1.3), B(*P["wh"], 1.8)]
    sc.radar(l(6), sc.dur, blips, miles=20, labels=("WHITE HOUSE", "CAPITOL", "NATIONAL AIRPORT", "ANDREWS AFB"),
             extra=sc.block(sc.label("READ THE RECORD YOURSELF", 0, 0, 40, "mono c", 1200), e(6) - 2.5, 116, 160))


def s14(sc):
    l = sc.l
    ex = sc.words("The night the Cold War ended.", l(1) + 0.3, l(1) + 1.8, 160, 160, 1600, 66, cls="serif n", align="center")
    ex += sc.block(sc.label("WATCH NEXT", 0, 0, 28, "mono a", 600, "center"), l(1) + 1.2, 660, 360)
    ex += '<div style="position:absolute;left:660px;top:410px;width:600px;height:340px;border:2px solid rgba(243,239,230,.5)"></div>'
    sc.clip(0, sc.dur, '<div class="fill"></div>' + ex)


def auto(sc):
    title(sc, 0, sc.dur, sc.id, None)


ERAS = {"s01": "a", "s02": "c", "s03": "a", "s04": "a", "s05": "a", "s06": "a", "s07": "a", "s08": "a", "s08b": "a", "s09": "a", "s10": "a", "s11": "a", "s12": "a", "s13": "c", "s14": "n"}
SCENES = {sid: (ERAS.get(sid, "n"), globals().get(sid, auto)) for sid in SCRIPT_LINES}
SFX = {"s01": lambda sc: [("thump", 0.05), ("boom", sc.l(2)), ("thump", sc.l(4)), ("whoosh", sc.l(7))],
       "s04": lambda sc: [("thump", sc.l(8) + 0.3)], "s10": lambda sc: [("boom", sc.l(5) + 0.2)], "s11": lambda sc: [("boom", sc.l(1) + 0.1)]}
