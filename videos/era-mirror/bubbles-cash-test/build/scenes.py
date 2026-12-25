"""Scene functions for "Bubbles Don't Pop When They're Expensive". Each gets a gen.Scene and lays out its shots on the
narration timing (sc.l(i) = line i starts, sc.e(i) = line i ends, sc.nxt(i) = next line starts).
All documents are code-built recreations (invented masthead "WEEKLY MARKETS", generic "BOND RESEARCH"), labelled as such.
Numbers on screen are the fact-checked ones in research/factcheck.md."""
import math, random
from gen import NAVY, CREAM, AMBER, RED, GREY, DATA, CARD, esc

# ------------------------------------------------------------------ shared pieces
LIST_ROWS = [("drkoop.com", "3"), ("MyPoints.com", "4"), ("Egghead.com", "4.4"), ("FTD.com", "~6"), ("PurchasePro.com", "10.2"),
             ("eToys", "11"), ("CDnow", "< 12"), ("Secure Computing", "< 12"), ("Medscape", "< 12"), ("Peapod", "< 12"),
             ("Pilot Network Services", "~10"), ("Amazon.com", "~10")]


def page_html(sc, pid, x=410, y=60, w=1100, h=1500, rot=-1.2, head="Burning Up", deck="Warning: Internet companies are running out of cash, fast",
              date="MARCH 20, 2000", masthead="WEEKLY MARKETS", extra=""):
    """Code-built magazine page (recreation). Body copy is drawn as grey lines, not readable invented text."""
    lines = []
    yy = 640
    random.seed(len(head))
    for col in range(3):
        for k in range(22):
            lw = 300 - (random.random() * 50 if k % 7 == 6 else 0)
            lines.append(f'<div class="ab" style="left:{70 + col * 330}px;top:{yy + k * 34}px;width:{lw:.0f}px;height:12px;background:rgba(27,26,23,.18)"></div>')
    return (f'<div id="{pid}" class="page" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;transform:rotate({rot}deg)">'
            f'<div class="ab" style="left:70px;top:46px;width:{w - 140}px;font-family:Playfair Display;font-weight:900;font-size:64px;letter-spacing:.06em;text-align:center">{esc(masthead)}</div>'
            f'<div class="ab" style="left:70px;top:132px;width:{w - 140}px;height:3px;background:#1b1a17"></div>'
            f'<div class="ab" style="left:70px;top:146px;width:{w - 140}px;font-family:Barlow Condensed;font-weight:600;font-size:26px;letter-spacing:.2em;display:flex;justify-content:space-between"><span>{esc(date)}</span><span>THE COVER STORY</span></div>'
            f'<div class="ab" style="left:70px;top:196px;width:{w - 140}px;height:1px;background:#1b1a17"></div>'
            f'<div id="{pid}-h" class="ab" style="left:70px;top:250px;width:{w - 140}px;font-family:Playfair Display;font-weight:900;font-size:150px;line-height:1">{esc(head)}</div>'
            f'<div id="{pid}-d" class="ab" style="left:70px;top:440px;width:{w - 160}px;font-family:Playfair Display;font-style:italic;font-size:44px;line-height:1.2;color:#3b382f">{esc(deck)}</div>'
            f'{"".join(lines)}{extra}</div>')


def recon_chip(text="RECREATION"):
    return f'<div class="ab lab" style="right:84px;top:60px;font-size:24px;padding:8px 14px;border:2px solid rgba(239,230,210,.6);color:{CREAM};background:rgba(12,16,24,.55)">{esc(text)}</div>'


def racks_html(sc, rid, lit=AMBER, n=7, rows=15):
    """Code-built B-roll: a row of server racks seen from the aisle, LEDs blinking."""
    out = [f'<div class="ab" style="inset:0;background:linear-gradient(180deg,#05070b 0%,#0b111b 60%,#131c2a 100%)"></div>']
    leds, racks = [], []
    for r in range(n):
        units = []
        for u in range(rows):
            ls = []
            for k in range(4):
                lid = f"{rid}-l{r}-{u}-{k}"
                on = (r * 7 + u * 3 + k) % 4 != 0
                col = lit if (r + u + k) % 6 == 0 else "#5fd496"
                ls.append(f'<span id="{lid}" style="display:inline-block;width:8px;height:8px;border-radius:50%;margin-left:9px;background:{col};box-shadow:0 0 6px {col};opacity:{0.95 if on else 0.18}"></span>')
                if (r * 3 + u * 2 + k) % 7 == 0:
                    leds.append(lid)
            units.append(f'<div style="height:44px;margin-bottom:6px;background:linear-gradient(180deg,#1d2635,#141b27);border:1px solid #2a3546;display:flex;align-items:center;justify-content:space-between;padding:0 12px">'
                         f'<span style="width:90px;height:6px;background:#0a0f17"></span><span>{"".join(ls)}</span></div>')
        racks.append(f'<div style="width:236px;margin:0 9px;padding:12px;background:#0d131d;border:2px solid #222c3b">{"".join(units)}</div>')
    out.append(f'<div class="ab" style="left:-80px;top:60px;width:2080px;display:flex;justify-content:center;transform:perspective(1600px) rotateX(6deg)">{"".join(racks)}</div>')
    out.append('<div class="ab" style="inset:0;background:radial-gradient(ellipse at 50% 45%,rgba(12,16,24,.15) 25%,rgba(5,7,11,.8) 85%)"></div>')
    return "".join(out), leds


def blink(sc, leds, t0, t1):
    for k, lid in enumerate(leds):
        start = t0 + (k * 0.37) % 1.3
        reps = max(1, int((t1 - start) / 0.5))
        sc.js.append(f'tl.fromTo("#{lid}",{{opacity:0.95}},{{opacity:0.12,duration:0.25,repeat:{reps},yoyo:true,ease:"steps(1)"}},{start:.3f});')


def bars(sc, items, x, y, w, h, t0, step=0.6, vmax=None, unit="", gap=60, label_size=34, val_size=96, dur=0.9):
    """Vertical bars. items: [(label, value, color, value_text, hatched)]."""
    vmax = vmax or max(v for _, v, *_ in items)
    bw = (w - gap * (len(items) - 1)) / len(items)
    out = []
    for k, (lab, v, col, vt, hatch) in enumerate(items):
        bid = sc.uid("bar")
        bh = h * v / vmax
        bx = x + k * (bw + gap)
        fill = f"repeating-linear-gradient(45deg,{col} 0 14px,rgba(0,0,0,0) 14px 26px)" if hatch else col
        border = f"border:3px solid {col};" if hatch else ""
        out.append(f'<div id="{bid}" class="ab" style="left:{bx:.0f}px;top:{y + h - bh:.0f}px;width:{bw:.0f}px;height:{bh:.0f}px;background:{fill};{border}transform-origin:50% 100%"></div>')
        sc.tw(bid, t0 + k * step, dur, "{scaleY:0}", {"scaleY": 1}, "power3.out")
        out.append(sc.text(vt, bx - 40, y + h - bh - val_size * 1.15, val_size, "anton cr", bw + 80, "center", t0 + k * step + dur * 0.6))
        out.append(sc.text(lab, bx - 60, y + h + 22, label_size, "lab gy", bw + 120, "center", t0 + k * step))
    out.append(f'<div class="ab" style="left:{x - 30}px;top:{y + h}px;width:{w + 60}px;height:3px;background:rgba(239,230,210,.5)"></div>')
    return "".join(out)


def flow_html(sc, fid, a, b, loan, order, t0, cx=960, cy=560, r=300):
    """Circular money loop: A --loan--> B --order--> A. Returns html and ids of the two labels for swapping."""
    ids = {k: f"{fid}-{k}" for k in ("a", "b", "loan", "order", "arc1", "arc2")}
    ax, bx = cx - r, cx + r
    svg = (f'<svg class="ab" style="left:0;top:0" width="1920" height="1080" viewBox="0 0 1920 1080"><defs>'
           f'<marker id="{fid}-ar" markerWidth="12" markerHeight="12" refX="6" refY="6" orient="auto"><path d="M0,0 L12,6 L0,12 z" fill="{AMBER}"/></marker></defs>'
           f'<path id="{ids["arc1"]}" d="M{ax + 40},{cy - 120} C{ax + 120},{cy - 330} {bx - 120},{cy - 330} {bx - 40},{cy - 120}" fill="none" stroke="{AMBER}" stroke-width="6" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" opacity="0" marker-end="url(#{fid}-ar)"/>'
           f'<path id="{ids["arc2"]}" d="M{bx - 40},{cy + 120} C{bx - 120},{cy + 330} {ax + 120},{cy + 330} {ax + 40},{cy + 120}" fill="none" stroke="{CREAM}" stroke-width="6" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" opacity="0" marker-end="url(#{fid}-ar)"/></svg>')
    box = lambda i, x, s: (f'<div id="{i}" class="ab anton cr" style="left:{x - 230}px;top:{cy - 70}px;width:460px;height:140px;border:4px solid {CREAM};display:flex;align-items:center;justify-content:center;font-size:62px;background:{NAVY}">{esc(s)}</div>')
    html = (svg + box(ids["a"], ax, a) + box(ids["b"], bx, b)
            + f'<div id="{ids["loan"]}" class="ab lab am" style="left:{cx - 400}px;top:{cy - 330}px;width:800px;text-align:center;font-size:44px">{esc(loan)}</div>'
            + f'<div id="{ids["order"]}" class="ab lab cr" style="left:{cx - 400}px;top:{cy + 270}px;width:800px;text-align:center;font-size:44px">{esc(order)}</div>')
    return html, ids


def flow_draw(sc, pid, t, dur=1.0):
    sc.js.append(f'tl.set("#{pid}",{{opacity:1}},{t:.3f});')
    sc.draw(pid, t, dur)


def odo_line(sc, prefix, num, suffix, t, size, cls="anton am"):
    wid = sc.uid("ow")
    sc.js.append(f'tl.fromTo("#{wid}",{{opacity:0}},{{opacity:1,duration:0.25}},{max(0, t - 0.2):.3f});')
    return f'<span id="{wid}" class="{cls}" style="font-size:{size}px;display:inline-block">{esc(prefix)}{sc.odo(num, t)}{esc(suffix)}</span>'


# ------------------------------------------------------------------ COLD OPEN
def c0(sc):
    l, e, nx = sc.l, sc.e, sc.nxt
    # 0: black, typewriter date
    sc.shot(0, 2.6, '<div class="black"></div>' + sc.typed("MARCH 20, 2000", 0.35, 0, 500, 64, "lab cr", cps=11, w=1920, align="center"), tint=False)
    sc.fx("room", 0.0)
    # magazine page, push in on BURNING UP
    pid = sc.uid("pg")
    inner = '<div class="bg"></div>' + page_html(sc, pid) + recon_chip()
    t_list = l(2) + 0.2
    sc.shot(2.6, t_list, inner, fade=0.25)
    sc.tw(pid, 2.6, t_list - 2.6, "{scale:0.62,y:-120}", {"scale": 0.9, "y": 10}, "sine.inOut")
    sc.fx("paper", 2.6)
    # list of 12 companies, months blank, then fill in amber; Amazon last
    rows = []
    top = 150
    rh = 62
    hdr = (sc.text("COMPANY", 300, top - 70, 30, "lab gy") + sc.text("MONTHS OF CASH LEFT", 1180, top - 70, 30, "lab gy", 460, "right"))
    t_fill = l(3) + 1.6
    for k, (name, m) in enumerate(LIST_ROWS):
        y = top + k * rh
        tr = t_list + 0.15 + k * 0.28
        last = name == "Amazon.com"
        rows.append(sc.text(name, 300, y, 44, "serif " + ("am" if last else "cr"), 840, t=tr, dur=0.25, dy=0))
        rows.append(f'<div class="ab" style="left:300px;top:{y + rh - 10}px;width:1340px;height:1px;background:rgba(239,230,210,.14)"></div>')
        tf = t_fill + k * 0.42 if not last else e(3) + 0.1
        rows.append(sc.text(m, 1340, y - 4, 52, "anton am", 300, "right", t=tf, dur=0.3, dy=10))
        sc.fx("tick", tr, 0.6)
    sc.fx("boom", e(3) + 0.1, 0.55)
    sc.shot(t_list, l(4) - 0.1, '<div class="bg"></div>' + hdr + "".join(rows) + recon_chip(), fade=0.2)
    # Nasdaq 1995 -> peak
    svg, pth, mp = sc.chart(DATA["nasdaq_95_00"], 220, 230, 1480, 620, 500, 5400)
    px, py = mp("2000-03-10", 5048.62)
    lab_t = l(4) + 3.0
    inner = ('<div class="bg"></div>' + sc.text("NASDAQ COMPOSITE", 220, 120, 34, "lab gy")
             + sc.text("1995", 210, 880, 30, "lab gy") + sc.text("2000", 1650, 880, 30, "lab gy") + svg
             + f'<div id="{sc.uid("dot")}" class="ab" style="left:{px - 14:.0f}px;top:{py - 14:.0f}px;width:28px;height:28px;border-radius:50%;background:{AMBER}"></div>'
             + sc.text("5,048.62", px - 620, py - 30, 96, "anton cr", 560, "right", t=lab_t)
             + sc.text("MARCH 10, 2000 \u00b7 NOT TOPPED UNTIL 2015", px - 1020, py + 80, 34, "lab am", 960, "right", t=lab_t + 0.5))
    sc.shot(l(4) - 0.1, l(5) - 0.3, inner)
    sc.draw(pth, l(4) + 0.1, 2.8, "power1.in")
    sc.fx("music_a", l(4))
    # data centre aisle, counter
    rh_html, leds = racks_html(sc, sc.uid("rk"))
    cnt = sc.uid("cnt")
    inner = (f'<div id="{cnt}-r" class="ab" style="inset:0">{rh_html}</div>'
             + f'<div class="ab" style="left:0;top:340px;width:1920px;text-align:center">{odo_line(sc, "$", "700", " BILLION+", l(5) + 3.2, 190)}</div>'
             + sc.text("A YEAR \u00b7 AI DATA CENTERS, 2026", 0, 580, 44, "lab cr", 1920, "center", t=l(5) + 4.2))
    sc.shot(l(5) - 0.3, l(6), inner, push=(1.0, 1.05), tint=False)
    blink(sc, leds, l(5) - 0.3, l(6) + 0.3)
    sc.chip(l(5) + 3.2, l(6), "2026 company capex guidance (Microsoft, Amazon, Alphabet, Meta)")
    sc.fx("hum", l(5) - 0.8)
    # fuel gauge drifting to E
    g, nid = sc.gauge(960, 700, 430, "free cash flow \u00b7 biggest AI spenders")
    inner = '<div class="bg"></div>' + g + sc.text("2027", 1400, 330, 80, "anton rd", 300, t=l(6) + 2.6) + sc.text("FORECAST", 1404, 420, 30, "lab gy", 300, t=l(6) + 2.8)
    sc.shot(l(6), l(7), inner, tint=False)
    sc.needle(nid, 960, 700, l(6) + 0.3, max(2.5, e(6) - l(6) - 0.5), 60, -78)
    sc.fx("needle", l(6) + 0.4)
    # split: 2000 page | 2026 racks, the question
    pid2 = sc.uid("pg")
    rk2, leds2 = racks_html(sc, sc.uid("rk"))
    inner = (f'<div class="ab" style="left:0;top:0;width:960px;height:1080px;overflow:hidden;background:#151b28">'
             f'<div class="ab" style="left:-480px;top:0;width:1920px;height:1080px;transform:scale(.8)">{page_html(sc, pid2)}</div>'
             f'<div class="ab" style="inset:0;background:rgba(255,170,70,.08)"></div><div class="scan"></div></div>'
             f'<div class="ab" style="left:960px;top:0;width:960px;height:1080px;overflow:hidden"><div class="ab" style="left:-480px;top:0;width:1920px;height:1080px">{rk2}</div></div>'
             f'<div class="ab" style="left:957px;top:0;width:6px;height:1080px;background:{NAVY}"></div>'
             + sc.text("2000", 84, 70, 64, "anton cr") + sc.text("2026", 1740, 70, 64, "anton cr")
             + '<div class="ab" style="left:0;top:700px;width:1920px;height:380px;background:linear-gradient(180deg,rgba(12,16,24,0) 0%,rgba(12,16,24,.92) 45%)"></div>'
             + sc.words("So is this the top? Or is all of it just noise?", l(7), e(7), 260, 860, 1400, 72, "serif cr", "center"))
    sc.shot(l(7), l(8), inner, tint=False)
    blink(sc, leds2, l(7), l(8))
    # timeline of who saw it: early by years / right to the week
    tl_id = sc.uid("tl")
    X = lambda yr: 200 + (yr - 1995) * 1520 / 14
    marks = [(1996.93, "1996", "EARLY BY YEARS", GREY), (2000.21, "MARCH 2000", "RIGHT ALMOST TO THE WEEK", AMBER), (2005.6, "2005", "", GREY), (2008.7, "2008", "", RED)]
    m_html = []
    for k, (yr, a, b, col) in enumerate(marks):
        tt = l(8) + 0.6 + k * 0.9
        mid = sc.uid("mk")
        m_html.append(f'<div id="{mid}" class="ab" style="left:{X(yr) - 12:.0f}px;top:528px;width:24px;height:24px;border-radius:50%;background:{col}"></div>')
        sc.show(mid, tt, 0.4, 0)
        m_html.append(sc.text(a, X(yr) - 200, 460, 40, "anton cr", 400, "center", t=tt))
        if b:
            m_html.append(sc.text(b, X(yr) - 260, 590, 34, "lab " + ("am" if col == AMBER else "gy"), 520, "center", t=e(8) - 2.6 + k * 1.2))
    inner = ('<div class="bg"></div>' + f'<div id="{tl_id}" class="ab" style="left:200px;top:539px;width:1520px;height:3px;background:rgba(239,230,210,.5);transform-origin:0 50%"></div>' + "".join(m_html))
    sc.shot(l(8), l(9) - 0.2, inner)
    sc.tw(tl_id, l(8), 1.2, "{scaleX:0}", {"scaleX": 1}, "power2.out")
    # black, one idea
    ln = sc.uid("ln")
    sc.shot(l(9) - 0.2, l(10), f'<div class="black"></div><div id="{ln}" class="ab" style="left:760px;top:539px;width:400px;height:3px;background:{AMBER};transform-origin:50% 50%"></div>', tint=False)
    sc.tw(ln, l(9), 1.6, "{scaleX:0}", {"scaleX": 1}, "power2.out")
    sc.fx("music_out", l(9) - 0.2)
    # title card
    a, b = sc.uid("t1"), sc.uid("t2")
    inner = (f'<div class="black"></div>'
             f'<div id="{a}" class="ab anton cr" style="left:0;top:300px;width:1920px;text-align:center;font-size:118px;line-height:1.05">BUBBLES DON\u2019T POP<br>WHEN THEY\u2019RE EXPENSIVE.</div>'
             f'<div id="{b}" class="ab anton am" style="left:0;top:620px;width:1920px;text-align:center;font-size:96px">THEY POP WHEN THE CASH RUNS OUT.</div>')
    sc.shot(l(10), sc.dur, inner, tint=False, hold=0)
    sc.show(a, l(10) + 0.1, 0.7, 14)
    t2 = l(10) + (e(10) - l(10)) * 0.48
    sc.show(b, t2, 0.6, 14)
    sc.fx("boom", t2, 0.9)


# ------------------------------------------------------------------ CH 1  1996
def c1(sc):
    l, e = sc.l, sc.e
    sc.chapter("1996", "THE WARNING THAT CAME TOO EARLY")
    sc.fx("music_b", CARD)
    # Greenspan photo + date card
    sc.photo(l(1) - 0.3, l(2) + 3.0, "gs_3710", focus="55% 30%", credit="Photo: Federal Reserve Board, Oct 2000",
             extra=sc.text("DECEMBER 5, 1996 \u00b7 WASHINGTON", 84, 70, 46, "lab cr", t=l(1)))
    sc.photo(l(2) + 3.0, l(3), "gs_3732", focus="45% 30%", push=(1.06, 1.0), drift=(-20, 20), credit="Photo: Federal Reserve Board, Oct 2000",
             extra=f'<div class="ab" style="left:84px;top:860px">{sc.namecard("ALAN GREENSPAN", "CHAIRMAN, FEDERAL RESERVE", 0, 0, l(2) + 3.3, size=78)}</div>')
    # speech text page, highlight
    pid = sc.uid("sp")
    random.seed(5)
    lines = "".join(f'<div class="ab" style="left:90px;top:{330 + k * 44}px;width:{random.randint(760, 900)}px;height:14px;background:rgba(27,26,23,.16)"></div>' for k in range(16))
    hl = sc.uid("hl")
    page = (f'<div id="{pid}" class="page" style="left:440px;top:80px;width:1040px;height:1300px">'
            f'<div class="ab" style="left:90px;top:80px;width:860px;font-family:Barlow Condensed;font-weight:600;font-size:28px;letter-spacing:.14em">REMARKS BY CHAIRMAN ALAN GREENSPAN</div>'
            f'<div class="ab" style="left:90px;top:130px;width:860px;font-family:Playfair Display;font-weight:700;font-size:46px;line-height:1.15">The Challenge of Central Banking in a Democratic Society</div>'
            f'<div class="ab" style="left:90px;top:262px;width:860px;font-family:Barlow Condensed;font-weight:600;font-size:26px;letter-spacing:.1em;color:#5a5346">AMERICAN ENTERPRISE INSTITUTE \u00b7 DECEMBER 5, 1996</div>'
            f'{lines}<div id="{hl}" class="ab" style="left:84px;top:{330 + 11 * 44 - 12}px;width:880px;height:38px;background:rgba(255,176,0,.55);transform-origin:0 50%"></div></div>')
    sc.shot(l(3), l(4), '<div class="bg"></div>' + page + recon_chip("TEXT OF THE SPEECH \u00b7 FEDERALRESERVE.GOV"))
    sc.tw(pid, l(3), l(4) - l(3) + 0.3, "{y:60,scale:.96}", {"y": -120, "scale": 1.02}, "sine.inOut")
    sc.tw(hl, e(3) - 0.6, 0.6, "{scaleX:0}", {"scaleX": 1}, "power2.out")
    sc.fx("paper", l(3))
    # the quote
    q = sc.words("\u201cHow do we know when irrational exuberance has unduly escalated asset values?\u201d", l(4) + 0.1, e(4) - 0.2, 260, 330, 1400, 84, "ital cr", "center", hi=("irrational", "exuberance"))
    sc.shot(l(4), l(5), '<div class="bg"></div>' + q + sc.text("ALAN GREENSPAN \u00b7 DECEMBER 5, 1996", 0, 760, 34, "lab gy", 1920, "center", t=e(4) - 0.4))
    # world markets next morning
    tk = []
    for k, (city, idx, pct) in enumerate([("TOKYO", "NIKKEI", "\u22123.2%"), ("FRANKFURT", "DAX", "\u22124.0%"), ("LONDON", "FTSE 100", "\u22122.2%")]):
        x = 150 + k * 560
        tt = l(5) + 1.2 + k * 0.7
        tk.append(sc.text(city, x, 340, 40, "lab gy", 480, t=tt))
        tk.append(sc.text(idx, x, 395, 64, "anton cr", 480, t=tt))
        tk.append(sc.text(pct, x, 480, 150, "anton rd", 480, t=tt + 0.3))
        sc.fx("tick", tt, 0.5)
    sc.shot(l(5), l(6), '<div class="bg"></div>' + sc.text("THE NEXT MORNING \u00b7 DECEMBER 6, 1996", 150, 200, 40, "lab am") + "".join(tk)
            + sc.text("FTSE: CLOSE. FELL ABOUT 4% DURING THE DAY", 150, 720, 28, "lab gy", t=l(5) + 3.5))
    sc.chip(l(5) + 1.2, l(6), "Contemporary market reports, Dec 6, 1996")
    # back to Greenspan, close
    sc.photo(l(6), l(7), "gs_3710", focus="58% 26%", push=(1.12, 1.18), credit="Photo: Federal Reserve Board, Oct 2000",
             extra=sc.text("STOCKS TOO EXPENSIVE?", 84, 860, 76, "anton cr", t=l(6) + 2.0), dim=0.15)
    # He was right / And it didn't matter (hold silence)
    a = sc.text("HE WAS RIGHT.", 0, 380, 150, "anton cr", 1920, "center", t=l(7) + 0.1)
    b = sc.text("IT DIDN\u2019T MATTER.", 0, 580, 150, "anton rd", 1920, "center", t=l(8) + 0.1)
    sc.shot(l(7), l(9) - 0.2, '<div class="bg"></div>' + a + b)
    sc.fx("music_dip", l(8))
    # Dow 6,437 -> 10,787 (dated points, no invented curve)
    inner = ('<div class="bg"></div>' + sc.text("DOW JONES INDUSTRIAL AVERAGE", 220, 120, 34, "lab gy")
             + bars(sc, [("DEC 5, 1996", 6437, GREY, "6,437", False), ("END OF 2000", 10787, AMBER, "10,787", False)], 520, 300, 880, 560, l(9) + 0.3, step=1.6, val_size=88)
             + sc.text("+68%", 1450, 330, 140, "anton am", 400, t=l(9) + 3.0))
    sc.shot(l(9) - 0.2, l(10), inner)
    sc.chip(l(9) + 0.3, l(10), "Dow closing levels, Dec 5, 1996 and Dec 29, 2000")
    # years go by (sideways = time passing)
    yrs = sc.uid("yr")
    strip = "".join(f'<div class="ab anton {"am" if y == 2000 else "cr"}" style="left:{k * 1100}px;top:0;width:1100px;text-align:center;font-size:300px">{y}</div>' for k, y in enumerate(range(1996, 2001)))
    sc.shot(l(10), l(11), f'<div class="bg"></div><div id="{yrs}" class="ab" style="left:410px;top:340px;width:5500px;height:340px">{strip}</div>'
            + sc.text("THE PARTY WENT ON", 0, 760, 44, "lab gy", 1920, "center", t=l(10) + 1.0))
    sc.tw(yrs, l(10), l(11) - l(10) + 0.2, "{x:0}", {"x": -4400}, "power1.inOut")
    # "Expensive" can last a long time
    br = sc.uid("lb")
    inner = ('<div class="bg"></div>' + sc.text("\u201cEXPENSIVE\u201d", 0, 330, 170, "anton cr", 1920, "center", t=l(11) + 1.6)
             + f'<div id="{br}" class="ab" style="left:300px;top:600px;width:1320px;height:16px;background:{AMBER};transform-origin:0 50%"></div>'
             + sc.text("1996", 300, 640, 40, "lab gy", t=l(11) + 2.0) + sc.text("2000", 1460, 640, 40, "lab gy", 160, "right", t=e(11) - 0.4))
    sc.shot(l(11), l(12), inner)
    sc.tw(br, l(11) + 2.0, max(1.5, e(11) - l(11) - 2.2), "{scaleX:0}", {"scaleX": 1}, "none")
    # new money loop
    fh, ids = flow_html(sc, sc.uid("fl"), "NEW MONEY", "PRICE \u2191", "BUYS IN", "LOOKS LIKE PROOF", l(12))
    sc.shot(l(12), l(13), '<div class="bg"></div>' + fh)
    for k, key in enumerate(("a", "b")):
        sc.show(ids[key], l(12) + 0.2 + k * 0.6, 0.5)
    flow_draw(sc, ids["arc1"], l(12) + 1.0, 1.0)
    sc.show(ids["loan"], l(12) + 1.4, 0.4)
    flow_draw(sc, ids["arc2"], l(12) + 2.2, 1.0)
    sc.show(ids["order"], l(12) + 2.6, 0.4)
    # question
    sc.shot(l(13), sc.dur, '<div class="bg"></div>' + sc.words("So if price wasn\u2019t the signal, what was?", l(13) + 0.1, e(13), 260, 440, 1400, 96, "serif cr", "center", hi=("signal",)))


# ------------------------------------------------------------------ CH 2  THE LIST
def c2(sc):
    l, e = sc.l, sc.e
    sc.chapter("2000", "THE LIST")
    pid = sc.uid("pg")
    inner = '<div class="bg"></div>' + page_html(sc, pid) + recon_chip("RECREATION \u00b7 BARRON\u2019S, MARCH 20, 2000")
    sc.shot(l(1) - 0.3, l(3), inner, fade=0.3)
    sc.tw(pid, l(1) - 0.3, l(3) - l(1) + 0.5, "{scale:.6,y:-160}", {"scale": 1.25, "y": 180, "x": 0}, "sine.inOut")
    sc.fx("paper", l(1))
    # byline + Greg Kyle
    inner = ('<div class="bg"></div>' + sc.namecard("JACK WILLOUGHBY", "REPORTER, BARRON\u2019S", 260, 300, l(3) + 0.2, color=CREAM)
             + sc.namecard("GREG KYLE", "FOUNDER, PEGASUS RESEARCH INTERNATIONAL", 260, 590, l(3) + 2.2))
    sc.shot(l(3), l(4), inner)
    # stock prices ignored
    random.seed(11)
    tick = "   ".join(f"{n} {random.randint(10, 160)} {random.choice(['\u25b2', '\u25bc'])}{random.randint(1, 9)}" for n in ["AMZN", "YHOO", "EBAY", "CMGI", "ETYS", "PCLN", "DRKP", "QCOM", "JDSU", "CSCO"])
    t1, t2 = sc.uid("tp"), sc.uid("x")
    inner = (f'<div class="bg"></div><div id="{t1}" class="ab lab gy" style="left:0;top:470px;white-space:nowrap;font-size:84px">{esc(tick)} {esc(tick)}</div>'
             f'<div id="{t2}" class="ab" style="left:120px;top:518px;width:1680px;height:10px;background:{RED};transform-origin:0 50%"></div>'
             + sc.text("STOCK PRICES: IGNORED", 0, 680, 60, "anton cr", 1920, "center", t=e(4) - 1.4))
    sc.shot(l(4), l(5), inner, tint=True)
    sc.tw(t1, l(4), l(5) - l(4) + 0.2, "{x:0}", {"x": -1800}, "none")
    sc.tw(t2, e(4) - 1.8, 0.5, "{scaleX:0}", {"scaleX": 1}, "power2.out")
    sc.chip(l(4), l(5), "Illustration: ticker symbols with sample prices")
    # formula
    fm = (sc.text("CASH IN THE BANK", 140, 300, 72, "anton cr", 560, "center", t=l(5) + 0.4)
          + sc.text("\u00f7", 700, 290, 90, "anton gy", 120, "center", t=l(5) + 1.4)
          + sc.text("MONEY LOST EACH MONTH", 820, 300, 72, "anton rd", 620, "center", t=l(5) + 1.6)
          + sc.text("=", 1440, 290, 90, "anton gy", 100, "center", t=l(5) + 2.8)
          + sc.text("MONTHS", 1540, 300, 72, "anton am", 300, "center", t=l(5) + 3.0))
    ex = ""
    for k, (n, m) in enumerate([("drkoop.com", "3"), ("PurchasePro.com", "10.2"), ("eToys", "11")]):
        y = 560 + k * 110
        tt = e(5) - 2.2 + k * 0.5
        ex += sc.text(n, 300, y, 54, "serif cr", 900, t=tt) + sc.text(m + " MONTHS", 1100, y, 60, "anton am", 520, "right", t=tt + 0.2)
    sc.shot(l(5), l(6), '<div class="bg"></div>' + fm + ex)
    # grid of 207, 74% red, 51 amber
    cells = []
    gid = sc.uid("gd")
    red_n, amb = 153, set(range(0, 207, 4))  # 52 marked; take 51
    amb = set(sorted(amb)[:51])
    order = list(range(207))
    random.seed(207)
    random.shuffle(order)
    reds = set(order[:red_n]) | amb
    for k in range(207):
        x = 330 + (k % 23) * 55
        y = 250 + (k // 23) * 55
        cid = f"{gid}-{k}"
        cells.append(f'<div id="{cid}" class="ab" style="left:{x}px;top:{y}px;width:44px;height:44px;background:rgba(239,230,210,.22)"></div>')
    inner = ('<div class="bg"></div>' + "".join(cells) + sc.text("207 INTERNET COMPANIES", 330, 160, 40, "lab gy")
             + sc.text("74% BURNING CASH", 330, 770, 60, "anton rd", 900, t=l(6) + 2.4)
             + sc.text("51 OUT OF CASH WITHIN A YEAR", 330, 850, 60, "anton am", 1200, t=l(7) + 0.6))
    sc.shot(l(6), l(8), inner)
    ri = 0
    for k in order[:red_n + 60]:
        if k in reds and k not in amb:
            sc.js.append(f'tl.to("#{gid}-{k}",{{background:"{RED}",duration:0.15}},{l(6) + 1.0 + ri * 0.009:.3f});')
            ri += 1
    for j, k in enumerate(sorted(amb)):
        sc.js.append(f'tl.to("#{gid}-{k}",{{background:"{AMBER}",duration:0.15}},{l(7) + 0.3 + j * 0.02:.3f});')
    sc.chip(l(6), l(8), "Pegasus Research International for Barron\u2019s, Mar 20, 2000")
    # Amazon gauge at 10 months
    g, nid = sc.gauge(960, 720, 440, "months of cash left", ticks=("0", "6", "12", "18", "24"))
    inner = '<div class="bg"></div>' + g + sc.text("AMAZON.COM", 0, 150, 110, "anton am", 1920, "center", t=l(8) + 0.4) + sc.text("~10 MONTHS", 0, 830, 90, "anton cr", 1920, "center", t=e(8) - 1.0)
    sc.shot(l(8), l(9), inner)
    sc.needle(nid, 960, 720, l(8) + 1.0, 2.6, 90, -90 + 180 * 10 / 24, "power3.out")
    sc.fx("needle", l(8) + 1.0)
    # opening question + answer on the page
    pid2 = sc.uid("pg")
    q = sc.words("\u201cWhen will the Internet Bubble burst?\u201d", l(9) + 0.3, e(9), 160, 300, 1600, 110, "ital cr", "center")
    sc.shot(l(9), l(10), '<div class="bg"></div>' + q + sc.text("THE OPENING LINE, MARCH 20, 2000", 0, 560, 34, "lab gy", 1920, "center", t=e(9) - 0.3))
    a = sc.words("\u201cFor scores of \u2019Net upstarts, that unpleasant popping sound is likely to be heard before the end of this year.\u201d", l(10) + 1.4, e(10) - 0.3, 200, 330, 1520, 66, "ital cr", "center", hi=("popping", "sound"))
    sc.shot(l(10), l(11) - 0.1, '<div class="bg"></div>' + a)
    sc.shot(l(11) - 0.1, l(12), '<div class="black"></div>' + sc.text("IT WAS.", 0, 480, 110, "anton cr", 1920, "center", t=l(11)), tint=False)
    # Pets.com 9 months
    br = sc.uid("pb")
    inner = ('<div class="bg"></div>' + sc.text("PETS.COM", 0, 260, 140, "anton cr", 1920, "center", t=l(12) + 0.1)
             + f'<div class="ab" style="left:360px;top:560px;width:1200px;height:24px;background:rgba(239,230,210,.15)"></div>'
             + f'<div id="{br}" class="ab" style="left:360px;top:560px;width:1200px;height:24px;background:{AMBER};transform-origin:0 50%"></div>'
             + sc.text("IPO \u00b7 FEB 2000", 360, 610, 44, "lab cr", 600) + sc.text("SHUT DOWN \u00b7 NOV 2000", 960, 610, 44, "lab rd", 600, "right", t=e(12) - 1.2)
             + sc.text("9 MONTHS", 0, 720, 80, "anton am", 1920, "center", t=e(12) - 0.8))
    sc.shot(l(12), l(13), inner)
    sc.tw(br, l(12) + 1.4, max(1.5, e(12) - l(12) - 2.2), "{scaleX:0}", {"scaleX": 1}, "none")
    # tombstones
    dead = [("PETS.COM", "2000"), ("BOO.COM", "2000"), ("ETOYS", "2001"), ("WEBVAN", "2001"), ("KOZMO.COM", "2001"), ("DRKOOP.COM", "2001")]
    ts = ""
    for k, (n, yv) in enumerate(dead):
        x = 210 + (k % 3) * 520
        y = 280 + (k // 3) * 300
        tt = l(13) + 0.3 + k * 0.45
        ts += sc.el(f'<div class="anton cr" style="font-size:66px">{esc(n)}</div><div class="lab gy" style="font-size:34px;margin-top:10px">CLOSED OR BANKRUPT \u00b7 {yv}</div>', x, y, 480, "", "", tt)
        sc.fx("tick", tt, 0.4)
    sc.shot(l(13), l(14), '<div class="bg"></div>' + ts)
    # Nasdaq falls 78%, in silence
    svg, pth, mp = sc.chart(DATA["nasdaq_00_02"], 220, 200, 1480, 640, 800, 5400, color=RED)
    px, py = mp("2002-10-09", 1114.11)
    inner = ('<div class="bg"></div>' + sc.text("NASDAQ COMPOSITE", 220, 110, 34, "lab gy") + sc.text("MAR 2000", 210, 880, 30, "lab gy") + sc.text("OCT 2002", 1580, 880, 30, "lab gy") + svg
             + sc.text("\u221278%", 900, 230, 200, "anton rd", 600, "right", t=l(14) + 3.0))
    sc.shot(l(14), l(15), inner)
    sc.draw(pth, l(14) + 0.2, 3.0, "power2.in")
    sc.fx("music_out", l(14))
    # Greenspan vs Pegasus
    inner = ('<div class="bg"></div>' + f'<div class="ab" style="left:957px;top:180px;width:6px;height:720px;background:rgba(239,230,210,.2)"></div>'
             + sc.text("GREENSPAN", 120, 260, 96, "anton cr", 720, "center", t=l(15) + 0.2) + sc.text("LOOKED AT PRICE", 120, 400, 48, "lab gy", 720, "center", t=l(15) + 0.6)
             + sc.text("EARLY BY 3 YEARS", 120, 520, 72, "anton gy", 720, "center", t=l(15) + 1.4)
             + sc.text("PEGASUS", 1080, 260, 96, "anton am", 720, "center", t=l(15) + 2.6) + sc.text("LOOKED AT CASH", 1080, 400, 48, "lab gy", 720, "center", t=l(15) + 3.0)
             + sc.text("RIGHT WITHIN WEEKS", 1080, 520, 72, "anton am", 720, "center", t=l(15) + 3.8))
    sc.shot(l(15), l(16), inner)
    # the twist: Amazon row glows
    rows = ""
    for k, (name, m) in enumerate(LIST_ROWS):
        y = 150 + k * 62
        last = name == "Amazon.com"
        rid = sc.uid("rw")
        rows += f'<div id="{rid}" class="ab" style="left:300px;top:{y}px;width:1340px;height:56px">' + f'<div class="ab serif {"am" if last else "cr"}" style="left:0;top:0;font-size:44px">{esc(name)}</div><div class="ab anton am" style="right:0;top:-4px;font-size:52px">{esc(m)}</div></div>'
        if not last:
            sc.to(rid, l(16) + 0.8, 1.0, {"opacity": 0.18})
    sc.shot(l(16), sc.dur, '<div class="bg"></div>' + rows + sc.text("A TWIST", 1500, 60, 44, "lab am", 300, t=e(16) - 1.0) + recon_chip(), push=(1.0, 1.04))
    sc.fx("music_b", l(16))


# ------------------------------------------------------------------ CH 3  RAVI SURIA
def c3(sc):
    l, e = sc.l, sc.e
    sc.chapter("2000", "THE MAN WHO SAID AMAZON WOULD RUN OUT OF CASH")
    pid = sc.uid("bc")
    cover = (f'<div id="{pid}" class="page" style="left:1000px;top:90px;width:800px;height:1040px;background:#e9e6dc">'
             f'<div class="ab" style="left:60px;top:60px;width:680px;height:14px;background:#22324a"></div>'
             f'<div class="ab" style="left:60px;top:110px;font-family:Barlow Condensed;font-weight:800;font-size:46px;letter-spacing:.2em;color:#22324a">BOND RESEARCH</div>'
             f'<div class="ab" style="left:60px;top:200px;width:680px;font-family:Playfair Display;font-weight:700;font-size:64px;line-height:1.1">Amazon.com: credit analysis</div>'
             f'<div class="ab" style="left:60px;top:400px;font-family:Barlow Condensed;font-weight:600;font-size:34px;letter-spacing:.12em;color:#5a5346">JUNE 23, 2000 \u00b7 28 PAGES</div>'
             f'<div id="{pid}-q" class="ab" style="left:60px;top:520px;width:680px;font-family:Playfair Display;font-style:italic;font-size:54px;line-height:1.2;color:#9b2a1c;opacity:0">\u201cextremely weak and deteriorating\u201d</div>'
             + "".join(f'<div class="ab" style="left:60px;top:{760 + k * 40}px;width:{600 - (k % 3) * 60}px;height:12px;background:rgba(27,26,23,.16)"></div>' for k in range(6)) + '</div>')
    sc.shot(l(1) - 0.3, l(4), '<div class="bg"></div>' + cover + recon_chip("RECREATION \u00b7 LEHMAN BROTHERS REPORT, JUNE 23, 2000"), fade=0.3)
    sc.tw(pid, l(1) - 0.3, l(4) - l(1) + 0.5, "{y:40,scale:.92}", {"y": -40, "scale": 1.02}, "sine.inOut")
    sc.fx("paper", l(1))
    sc.over(l(2), l(3), sc.namecard("RAVI SURIA", "CONVERTIBLE BOND ANALYST, LEHMAN BROTHERS", 120, 440, l(2) + 0.1))
    sc.js.append(f'tl.to("#{pid}-q",{{opacity:1,duration:0.6}},{e(3) - 1.6:.3f});')
    sc.fx("type", e(3) - 1.6)
    # 95 cents per dollar, 13 quarters
    cols = ""
    for k in range(13):
        x = 250 + k * 110
        b1, b2 = sc.uid("q"), sc.uid("q")
        cols += (f'<div class="ab" style="left:{x}px;top:{340}px;width:70px;height:400px;border:2px solid rgba(239,230,210,.4)"></div>'
                 f'<div id="{b2}" class="ab" style="left:{x}px;top:{340 + 400 * 0.05:.0f}px;width:70px;height:{400 * 0.95:.0f}px;background:{AMBER};transform-origin:50% 100%"></div>')
        sc.tw(b2, l(4) + 1.2 + k * 0.18, 0.5, "{scaleY:0}", {"scaleY": 1}, "power2.out")
    inner = ('<div class="bg"></div>' + cols + sc.text("$1 OF SALES", 1700, 330, 30, "lab gy", 200) + sc.text("95\u00a2 RAISED", 1700, 380, 30, "lab am", 200)
             + sc.text("13 STRAIGHT QUARTERS", 250, 790, 54, "anton cr", 1400, t=l(4) + 2.6)
             + sc.text("OUTSIDE FINANCING RAISED PER DOLLAR OF REVENUE", 250, 870, 32, "lab gy", 1400, t=l(4) + 3.0))
    sc.shot(l(4), l(5), inner)
    sc.shot(l(5), l(6), '<div class="bg"></div>' + sc.text("KEPT ALIVE", 0, 360, 170, "anton cr", 1920, "center", t=l(5) + 0.6) + sc.text("BY LENDERS", 0, 560, 170, "anton am", 1920, "center", t=l(5) + 1.4))
    # -19%
    sc.shot(l(6), l(7), '<div class="bg"></div>' + sc.text("AMAZON STOCK \u00b7 JUNE 23, 2000", 0, 260, 44, "lab gy", 1920, "center", t=l(6))
            + sc.text("\u221219%", 0, 360, 300, "anton rd", 1920, "center", t=l(6) + 1.0) + sc.text("AT THE CLOSE", 0, 720, 40, "lab gy", 1920, "center", t=l(6) + 1.4))
    sc.fx("tick", l(6) + 1.0)
    # pure hogwash
    q = sc.words("\u201cpure hogwash\u201d", l(7) + 1.4, l(7) + 2.4, 0, 260, 1920, 150, "ital cr", "center")
    inner = ('<div class="bg"></div>' + q + sc.text("AMAZON SPOKESMAN", 0, 480, 40, "lab gy", 1920, "center", t=l(7) + 2.4)
             + f'<div class="ab" style="left:0;top:620px;width:1920px;text-align:center">{odo_line(sc, "$", "1", " BILLION+", e(7) - 2.0, 120, "anton am")}</div>'
             + sc.text("IN THE BANK, THE COMPANY SAID", 0, 770, 36, "lab gy", 1920, "center", t=e(7) - 1.4))
    sc.shot(l(7), l(8), inner)
    sc.shot(l(8), l(9), '<div class="bg"></div>' + sc.text("WHO WAS RIGHT?", 0, 450, 130, "anton cr", 1920, "center", t=l(8)))
    # both: split, tombstones left, Amazon right
    dead = ["PETS.COM", "WEBVAN", "ETOYS", "KOZMO.COM", "BOO.COM", "DRKOOP.COM", "THEGLOBE.COM", "GOVWORKS.COM"]
    ts = ""
    for k, n in enumerate(dead):
        tt = l(10) + 0.2 + k * 0.4
        ts += sc.text(n, 100, 230 + k * 80, 52, "anton gy", 760, t=tt)
    up = sc.uid("up")
    rise = (f'<svg class="ab" style="left:0;top:0" width="1920" height="1080"><path id="{up}" d="M1060,860 L1200,820 L1320,840 L1440,700 L1560,620 L1680,420 L1800,260" fill="none" stroke="{AMBER}" stroke-width="8" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg>')
    inner = ('<div class="bg"></div>' + f'<div class="ab" style="left:957px;top:120px;width:6px;height:840px;background:rgba(239,230,210,.2)"></div>'
             + sc.text("BOTH.", 0, 70, 90, "anton cr", 1920, "center", t=l(9) + 0.1) + ts
             + sc.text("THE BUBBLE: WIPED OUT", 100, 900, 44, "lab rd", 760, t=l(10) + 1.5)
             + sc.text("AMAZON", 1060, 240, 110, "anton am", 760, t=l(11) + 0.2) + rise + sc.text("CUT COSTS \u00b7 RAISED CASH \u00b7 SURVIVED", 1060, 900, 40, "lab am", 800, t=l(11) + 1.2))
    sc.shot(l(9), l(12), inner)
    sc.draw(up, l(11) + 0.4, 2.2)
    sc.chip(l(11) + 0.4, l(12), "Illustrative line, not a price chart")
    # AWS Q3 2026
    rk, leds = racks_html(sc, sc.uid("rk"))
    inner = (f'<div class="ab" style="inset:0;opacity:.55">{rk}</div>' + sc.text("AMAZON WEB SERVICES \u00b7 Q3 2026", 0, 300, 48, "lab cr", 1920, "center", t=l(12) + 1.4)
             + f'<div class="ab" style="left:0;top:400px;width:1920px;text-align:center">{odo_line(sc, "$", "46", " BILLION", l(12) + 2.2, 200, "anton am")}</div>'
             + sc.text("REVENUE IN ONE QUARTER", 0, 650, 40, "lab gy", 1920, "center", t=l(12) + 3.0))
    sc.shot(l(12), l(13) - 0.3, inner, tint=False)
    blink(sc, leds, l(12), l(13))
    sc.chip(l(12) + 2.2, l(13) - 0.3, "Amazon Q3 2026 results")
    # bubble real / technology real
    sc.shot(l(13) - 0.3, l(14), '<div class="bg"></div>' + sc.text("A BUBBLE CAN BE REAL.", 0, 360, 110, "anton cr", 1920, "center", t=l(13) + 1.8)
            + sc.text("THE TECHNOLOGY CAN BE REAL.", 0, 520, 110, "anton am", 1920, "center", t=l(13) + 3.0))
    s1 = sc.uid("st")
    inner = ('<div class="bg"></div>' + sc.text("THE INTERNET CHANGED EVERYTHING.", 0, 360, 84, "anton cr", 1920, "center", t=l(14) + 0.2)
             + sc.text("IT DIDN\u2019T SAVE MOST OF THE COMPANIES SELLING IT.", 0, 520, 66, "anton gy", 1920, "center", t=l(14) + 2.2))
    sc.shot(l(14), l(15), inner)
    g, nid = sc.gauge(960, 760, 420, "")
    sc.shot(l(15), sc.dur, '<div class="bg"></div>' + g + sc.text("WHO RUNS OUT OF CASH FIRST", 0, 160, 80, "anton am", 1920, "center", t=l(15) + 0.4))
    sc.needle(nid, 960, 760, l(15) + 0.2, 2.8, 20, -84)
    sc.fx("needle", l(15) + 0.3)


# ------------------------------------------------------------------ CH 4  FIBER
CITIES = {"NEW YORK": (-74.0, 40.7), "LONDON": (-0.1, 51.5), "LOS ANGELES": (-118.2, 34.1), "TOKYO": (139.7, 35.7), "SINGAPORE": (103.8, 1.35),
          "SYDNEY": (151.2, -33.9), "SAO PAULO": (-46.6, -23.5), "MUMBAI": (72.9, 19.1), "PARIS": (2.35, 48.9), "HONG KONG": (114.2, 22.3)}
LINKS = [("NEW YORK", "LONDON", 1), ("TOKYO", "SYDNEY", 0), ("LONDON", "MUMBAI", 0), ("MUMBAI", "SINGAPORE", 0), ("SINGAPORE", "HONG KONG", 1),
         ("HONG KONG", "TOKYO", 0), ("SAO PAULO", "LONDON", 0), ("NEW YORK", "SAO PAULO", 0), ("PARIS", "NEW YORK", 0), ("SINGAPORE", "SYDNEY", 0), ("LOS ANGELES", "NEW YORK", 1)]


def c4(sc):
    l, e = sc.l, sc.e
    sc.chapter("2000", "THE FIBER NOBODY USED")
    # city dots on an equirectangular grid (real positions), cables drawing, most stay dark
    P = lambda lon, lat: (960 + lon * 4.9, 540 - lat * 5.6)
    grid = "".join(f'<line x1="{P(lon, 80)[0]:.0f}" y1="{P(lon, 80)[1]:.0f}" x2="{P(lon, -60)[0]:.0f}" y2="{P(lon, -60)[1]:.0f}" stroke="rgba(239,230,210,.05)"/>' for lon in range(-180, 181, 30))
    grid += "".join(f'<line x1="{P(-180, lat)[0]:.0f}" y1="{P(-180, lat)[1]:.0f}" x2="{P(180, lat)[0]:.0f}" y2="{P(180, lat)[1]:.0f}" stroke="rgba(239,230,210,.05)"/>' for lat in range(-60, 81, 20))
    paths, dots, labs = [], [], []
    for k, (a, b, lit) in enumerate(LINKS):
        (x1, y1), (x2, y2) = P(*CITIES[a]), P(*CITIES[b])
        if abs(x2 - x1) > 900:  # Pacific: route the other way round the frame edge looks wrong, keep it as a long arc
            pass
        mx, my = (x1 + x2) / 2, min(y1, y2) - 90 - abs(x2 - x1) * 0.08
        pid = sc.uid("fb")
        paths.append(f'<path id="{pid}" d="M{x1:.0f},{y1:.0f} Q{mx:.0f},{my:.0f} {x2:.0f},{y2:.0f}" fill="none" stroke="{AMBER if lit else "rgba(239,230,210,.28)"}" stroke-width="{4 if lit else 3}" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>')
        sc.draw(pid, l(1) + 0.5 + k * 0.45, 1.6)
    for n, (lon, lat) in CITIES.items():
        x, y = P(lon, lat)
        dots.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="9" fill="{CREAM}"/>')
        labs.append(f'<text x="{x + 14:.0f}" y="{y - 12:.0f}" fill="{GREY}" font-family="Barlow Condensed" font-weight="600" font-size="24" letter-spacing="2">{n}</text>')
    svg = f'<svg class="ab" style="left:0;top:0" width="1920" height="1080">{grid}{"".join(paths)}{"".join(dots)}{"".join(labs)}</svg>'
    sc.shot(l(1) - 0.3, l(3), '<div class="bg"></div>' + svg + sc.text("UNDERSEA AND LONG-HAUL FIBER, LATE 1990S", 84, 70, 40, "lab cr", t=l(2))
            + sc.text("LIT  \u25ac", 84, 950, 30, "lab am", t=e(2) - 2) + sc.text("UNUSED (\u201cDARK\u201d)  \u25ac", 260, 950, 30, "lab gy", 600, t=e(2) - 1.6), push=(1.0, 1.05))
    sc.chip(e(2) - 1.6, l(3), "Illustration: city positions real, routes schematic")
    # money loop: equipment maker <-> customer
    fh, ids = flow_html(sc, sc.uid("fl"), "EQUIPMENT MAKER", "CUSTOMER", "LOAN", "ORDERS", l(3))
    neg = sc.uid("ng")
    inner = ('<div class="bg"></div>' + fh
             + f'<div id="{neg}" class="ab anton rd" style="left:760px;top:930px;width:1060px;text-align:center;font-size:90px;opacity:0">\u2212$3.5B WRITTEN OFF</div>'
             + f'<div class="ab" style="left:0;top:30px;width:1920px;text-align:center">{odo_line(sc, "$", "8.1", "B", l(5) + 2.4, 110)}</div>'
             + sc.text("CUSTOMER FINANCING COMMITMENTS", 0, 150, 32, "lab gy", 1920, "center", t=l(5) + 2.8))
    sc.shot(l(3), l(7), inner)
    sc.show(ids["a"], l(3) + 0.2, 0.5)
    sc.show(ids["b"], l(3) + 1.0, 0.5)
    flow_draw(sc, ids["arc1"], l(4) + 0.2, 1.0)
    sc.show(ids["loan"], l(4) + 0.6, 0.4)
    flow_draw(sc, ids["arc2"], l(4) + 1.4, 1.0)
    sc.show(ids["order"], l(4) + 1.8, 0.4)
    sc.js.append(f'tl.to("#{ids["a"]}",{{opacity:0,duration:0.2}},{l(5) + 0.3:.3f}); tl.set("#{ids["a"]}",{{textContent:"LUCENT"}},{l(5) + 0.5:.3f}); tl.to("#{ids["a"]}",{{opacity:1,duration:0.3}},{l(5) + 0.5:.3f});')
    sc.to(ids["b"], l(6) + 1.2, 1.2, {"opacity": 0.12})
    sc.to(ids["arc2"], l(6) + 1.2, 1.2, {"opacity": 0.12})
    sc.js.append(f'tl.to("#{neg}",{{opacity:1,duration:0.5}},{l(6) + 2.6:.3f});')
    sc.chip(l(5) + 2.4, l(8), "Lucent annual reports, FY2000 to FY2002")
    sc.shot(l(7), l(8), '<div class="bg"></div>' + sc.text("LUCENT", 0, 230, 120, "anton cr", 1920, "center", t=l(7))
            + sc.text("REVENUE, 2000 TO 2002", 400, 470, 50, "lab gy", 700, "right", t=l(7) + 0.4) + sc.text("\u221257%", 1140, 410, 150, "anton rd", 500, t=l(7) + 1.0)
            + sc.text("2006: MERGED INTO ALCATEL", 0, 760, 60, "anton gy", 1920, "center", t=e(7) - 1.6))
    # Cisco
    v = sc.uid("cs")
    inner = ('<div class="bg"></div>' + sc.text("CISCO \u00b7 MARCH 2000", 0, 180, 50, "lab gy", 1920, "center", t=l(8))
             + f'<div class="ab" style="left:0;top:270px;width:1920px;text-align:center">{odo_line(sc, "$", "555", " BILLION", l(8) + 2.6, 170, "anton cr")}</div>'
             + sc.text("#1 MOST VALUABLE COMPANY ON EARTH", 0, 490, 50, "lab am", 1920, "center", t=e(8) - 1.4)
             + sc.text(">150\u00d7 EARNINGS", 300, 680, 110, "anton am", 700, "center", t=l(9) + 0.4)
             + sc.text("\u221287% BY OCT 2002", 960, 680, 110, "anton rd", 760, "center", t=e(9) - 1.6))
    sc.shot(l(8), l(10), inner)
    # the rhyme: same loop, Nvidia / OpenAI
    fh, ids = flow_html(sc, sc.uid("fl"), "EQUIPMENT MAKER", "CUSTOMER", "UP TO $100 BILLION", "CHIP ORDERS", l(10))
    inner = '<div class="bg"></div>' + fh + sc.text("SEPT 2025 \u00b7 LETTER OF INTENT", 0, 900, 40, "lab gy", 1920, "center", t=l(11) + 3.0)
    sc.shot(l(10), l(13), inner, tint=False)
    sc.show(ids["a"], l(10) + 0.2, 0.4)
    sc.show(ids["b"], l(10) + 0.5, 0.4)
    sc.js.append(f'tl.to(["#{ids["a"]}","#{ids["b"]}"],{{opacity:0,duration:0.25}},{l(11) + 1.0:.3f}); tl.set("#{ids["a"]}",{{textContent:"NVIDIA"}},{l(11) + 1.25:.3f}); tl.set("#{ids["b"]}",{{textContent:"OPENAI"}},{l(11) + 1.25:.3f}); tl.to(["#{ids["a"]}","#{ids["b"]}"],{{opacity:1,duration:0.35}},{l(11) + 1.3:.3f});')
    flow_draw(sc, ids["arc1"], l(11) + 2.2, 1.0)
    sc.show(ids["loan"], l(11) + 2.6, 0.4)
    flow_draw(sc, ids["arc2"], l(12) + 0.3, 1.0)
    sc.show(ids["order"], l(12) + 0.7, 0.4)
    sc.chip(l(11) + 2.6, l(13), "Nvidia and OpenAI announcement, Sept 22, 2025")
    sc.shot(l(13), l(14), '<div class="black"></div>', tint=False)
    sc.shot(l(14), sc.dur, '<div class="bg"></div>' + sc.words("The next bubble wasn\u2019t about cash.", l(14) + 1.4, l(14) + 3.4, 200, 380, 1520, 90, "serif cr", "center")
            + sc.words("It was about something you couldn\u2019t see.", l(14) + 3.6, e(14), 200, 520, 1520, 90, "serif am", "center"))


# ------------------------------------------------------------------ CH 5  2005
def mountains(sc):
    return (f'<svg class="ab" style="left:0;top:0" width="1920" height="1080"><defs><linearGradient id="{sc.id}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b1424"/><stop offset="1" stop-color="#1d2c44"/></linearGradient></defs>'
            f'<rect width="1920" height="1080" fill="url(#{sc.id}-sky)"/>'
            f'<path d="M0,760 L260,560 L420,640 L640,380 L760,470 L900,300 L1010,420 L1180,330 L1350,520 L1520,450 L1700,600 L1920,520 L1920,1080 L0,1080 Z" fill="#26354d"/>'
            f'<path d="M0,860 L300,700 L560,780 L820,660 L1100,760 L1380,680 L1640,780 L1920,700 L1920,1080 L0,1080 Z" fill="#141e2e"/></svg>')


def c5(sc):
    l, e = sc.l, sc.e
    sc.chapter("2005", "THE SPEECH THEY LAUGHED AT")
    sc.shot(l(1) - 0.3, l(2) + 2.5, mountains(sc) + sc.text("JACKSON HOLE, WYOMING", 84, 120, 70, "anton cr", t=l(1)) + sc.text("AUGUST 2005", 88, 210, 44, "lab am", t=l(1) + 0.6)
            + sc.text("THEME: \u201cTHE GREENSPAN ERA: LESSONS FOR THE FUTURE\u201d", 88, 960, 34, "lab gy", t=l(2) + 1.0), push=(1.0, 1.05))
    sc.chip(l(2) + 1.0, l(2) + 2.5, "Kansas City Fed symposium program, 2005")
    sc.portrait(l(2) + 2.5, l(3), "gs_2004", side="right", focus="50% 20%", credit="Photo: Federal Reserve Board, Dec 2004",
                extra=sc.text("A FAREWELL FOR", 140, 380, 44, "lab gy", t=l(2) + 2.8) + sc.text("ALAN GREENSPAN", 140, 440, 96, "anton cr", 900, t=l(2) + 3.0))
    # mood
    ms = ""
    for k, (a, col) in enumerate([("THE MOOD IS WARM", CREAM), ("THE ECONOMY IS GROWING", CREAM), ("HOUSE PRICES: UP FOR YEARS", AMBER)]):
        ms += sc.text(a, 0, 300 + k * 170, 96, "anton " + ("am" if col == AMBER else "cr"), 1920, "center", t=l(3) + 0.2 + k * 1.3)
    sc.shot(l(3), l(4), '<div class="bg"></div>' + ms)
    # Rajan
    title = sc.words("\u201cHas Financial Development Made the World Riskier?\u201d", e(4) - 3.0, e(4) - 0.2, 200, 620, 1520, 78, "ital cr", "center")
    sc.shot(l(4), l(5), '<div class="bg"></div>' + sc.namecard("RAGHURAM RAJAN", "CHIEF ECONOMIST, INTERNATIONAL MONETARY FUND", 260, 260, l(4) + 0.6) + title)
    # rare risk block, sliced and scattered
    blk = sc.uid("rk")
    pieces = ""
    random.seed(9)
    for k in range(12):
        pid = f"{blk}-{k}"
        pieces += f'<div id="{pid}" class="ab" style="left:{760 + (k % 4) * 100}px;top:{360 + (k // 4) * 120}px;width:96px;height:116px;background:{AMBER}"></div>'
        tx, ty = random.randint(-760, 760), random.randint(-300, 330)
        sc.js.append(f'tl.to("#{pid}",{{x:{tx},y:{ty},rotation:{random.randint(-20, 20)},duration:1.4,ease:"power2.inOut"}},{l(6) + 0.6 + k * 0.08:.3f});')
        sc.js.append(f'tl.to("#{pid}",{{background:"#3b4352",duration:0.9}},{e(6) - 1.6 + k * 0.05:.3f});')
    inner = ('<div class="bg"></div>' + pieces + sc.text("RARE, BIG RISKS", 0, 220, 70, "anton am", 1920, "center", t=l(5) + 0.6)
             + sc.text("PAID TO TAKE THEM", 0, 800, 50, "lab cr", 1920, "center", t=l(5) + 2.4)
             + sc.text("WHO IS HOLDING IT?", 0, 880, 70, "anton cr", 1920, "center", t=e(6) - 1.2))
    sc.shot(l(5), l(7), inner)
    # Summers
    q = sc.words("\u201cslightly Luddite premise\u201d", l(7) + 3.0, l(7) + 4.2, 200, 560, 1520, 90, "ital cr", "center")
    q2 = sc.words("\u201clargely misguided\u201d", e(7) - 1.4, e(7) - 0.3, 200, 700, 1520, 90, "ital am", "center")
    sc.shot(l(7), l(8) - 0.3, '<div class="bg"></div>' + sc.namecard("LARRY SUMMERS", "FORMER TREASURY SECRETARY", 260, 230, l(7) + 0.8, color=CREAM) + q + q2)
    sc.chip(l(7) + 3.0, l(8) - 0.3, "Kansas City Fed, 2005 symposium proceedings")
    # Prince, music box
    q = sc.words("\u201cAs long as the music is playing, you\u2019ve got to get up and dance.\u201d", l(9) + 0.2, e(9) - 0.2, 200, 520, 1520, 84, "ital cr", "center", hi=("music",))
    sc.shot(l(8) - 0.3, l(10) - 0.1, '<div class="bg"></div>' + sc.text("JULY 2007", 84, 90, 60, "anton am", t=l(8))
            + sc.namecard("CHUCK PRINCE", "CEO, CITIGROUP", 260, 230, l(8) + 2.0, color=CREAM) + q)
    sc.chip(l(9), l(10) - 0.1, "Financial Times interview, July 2007")
    sc.fx("musicbox_in", l(8) + 1.8)
    sc.fx("musicbox_stop", l(10) - 0.1)
    sc.shot(l(10) - 0.1, l(11), '<div class="black"></div>' + sc.text("14 MONTHS LATER", 0, 490, 70, "lab gy", 1920, "center", t=e(10) - 0.6), tint=False)
    # Lehman, S&P -57%
    inner = ('<div class="bg"></div>' + sc.namecard("LEHMAN BROTHERS", "COLLAPSED \u00b7 SEPTEMBER 15, 2008", 200, 140, l(11) + 0.2, color=RED, size=80)
             + bars(sc, [("OCT 9, 2007", 1565, GREY, "1,565", False), ("MAR 9, 2009", 677, RED, "677", False)], 560, 420, 800, 420, e(11) - 3.2, step=1.0, val_size=80)
             + sc.text("S&P 500  \u221257%", 1400, 560, 90, "anton rd", 500, t=e(11) - 1.0))
    sc.shot(l(11), l(12), inner)
    sc.fx("boom", l(11) + 0.2, 0.5)
    sc.chip(l(11) + 0.2, l(12), "S&P 500 closing levels")
    # 2000 stock vs 2008 debt
    left = "".join(f'<div class="ab" style="left:{180 + (k % 5) * 120}px;top:{380 + (k // 5) * 90}px;width:110px;height:80px;background:{CREAM};opacity:.85"></div>' for k in range(20))
    right = "".join(f'<div class="ab" style="left:{1100 + (k % 5) * 120}px;top:{380 + (k // 5) * 90}px;width:110px;height:80px;border:2px dashed {GREY}"></div>' for k in range(20))
    rid = sc.uid("rt")
    inner = ('<div class="bg"></div>' + f'<div class="ab" style="left:957px;top:160px;width:6px;height:780px;background:rgba(239,230,210,.2)"></div>'
             + sc.text("2000: STOCK", 120, 220, 96, "anton cr", 720, "center", t=l(12) + 0.4) + sc.el(left, 0, 0, None, "", "", l(12) + 1.0)
             + sc.text("IN PLAIN SIGHT", 120, 820, 44, "lab gy", 720, "center", t=l(12) + 2.4)
             + sc.text("2008: DEBT", 1040, 220, 96, "anton rd", 720, "center", t=l(13) + 0.3) + sc.el(right, 0, 0, None, "", "", l(13) + 1.0, eid=rid)
             + sc.text("OFF THE BOOKS", 1040, 820, 44, "lab gy", 720, "center", t=l(13) + 2.4))
    sc.shot(l(12), l(15), inner)
    # Fed funds 1998-2009 with two climbs and crash markers, empty 2026 panel
    svg, pth, mp = sc.chart(DATA["fedfunds_98_09"], 160, 260, 1100, 520, 0, 7, color=AMBER)
    x1, y1 = mp("2000-03-01", 5.85)
    x2, y2 = mp("2008-09-01", 2.0)
    mk = (f'<div class="ab" style="left:{x1 - 2:.0f}px;top:240px;width:4px;height:560px;background:rgba(224,64,46,.7)"></div>'
          f'<div class="ab" style="left:{x2 - 2:.0f}px;top:240px;width:4px;height:560px;background:rgba(224,64,46,.7)"></div>')
    inner = ('<div class="bg"></div>' + sc.text("FEDERAL FUNDS RATE", 160, 140, 40, "lab gy") + svg + mk
             + sc.text("NASDAQ PEAK", x1 - 120, 810, 26, "lab rd", 240, "center", t=l(16) + 1.5) + sc.text("LEHMAN", x2 - 120, 810, 26, "lab rd", 240, "center", t=l(16) + 3.0)
             + sc.text("4.75 \u2192 6.5%", x1 - 330, 200, 50, "anton am", 300, "right", t=l(16) + 2.0)
             + sc.text("1 \u2192 5.25%", x2 - 330, 300, 50, "anton am", 300, "right", t=l(16) + 4.2)
             + sc.text("1998", 150, 850, 28, "lab gy") + sc.text("2009", 1190, 850, 28, "lab gy")
             + f'<div class="ab" style="left:1380px;top:260px;width:380px;height:520px;border:3px dashed rgba(239,230,210,.35)"></div>'
             + sc.text("2026", 1380, 400, 110, "anton gy", 380, "center", t=l(17) + 0.4) + sc.text("?", 1380, 540, 120, "anton am", 380, "center", t=e(17) - 0.8))
    sc.shot(l(15), sc.dur, inner)
    sc.draw(pth, l(16) + 0.3, 4.5, "none")
    sc.chip(l(16), sc.dur, "Federal Reserve, via FRED (FEDFUNDS, monthly)")


# ------------------------------------------------------------------ CH 6  2026
def c6(sc):
    l, e = sc.l, sc.e
    sc.chapter("2026", "THE CASH TEST")
    sc.fx("music_c", CARD - 0.2)
    rk, leds = racks_html(sc, sc.uid("rk"))
    names = "".join(sc.text(n, 160 + k * 330, 820, 46, "labx cr", 320, "center", t=l(2) + 1.0 + k * 0.6) for k, n in enumerate(["MICROSOFT", "AMAZON", "ALPHABET", "META", "ORACLE"]))
    inner = (f'<div class="ab" style="inset:0">{rk}</div><div class="ab" style="inset:0;background:rgba(12,16,24,.45)"></div>' + names
             + f'<div class="ab" style="left:0;top:330px;width:1920px;text-align:center">{odo_line(sc, "$", "700", " BILLION+", e(2) - 2.6, 190)}</div>'
             + sc.text("TO SPEND ON AI IN 2026", 0, 570, 44, "lab cr", 1920, "center", t=e(2) - 1.6))
    sc.shot(l(1) - 0.3, l(3), inner, push=(1.0, 1.05), tint=False)
    blink(sc, leds, l(1) - 0.3, l(3) + 0.3)
    sc.chip(e(2) - 2.6, l(3), "Company guidance, 2026; about $800B including Oracle")
    sc.fx("hum", l(1) - 0.6, 0.6)
    # % of GDP bars
    items = [("TELECOM PEAK \u00b7 2000", 1.2, GREY, "1.2%", False), ("AI \u00b7 2026", 2.4, AMBER, "2.4%", False), ("AI \u00b7 2027 FORECAST", 3.3, AMBER, "3.3%", True)]
    inner = ('<div class="bg"></div>' + sc.text("CAPITAL SPENDING AS A SHARE OF U.S. GDP", 300, 150, 40, "lab gy")
             + bars(sc, [(a, v, c, vt, h) for a, v, c, vt, h in items], 260, 300, 1400, 520, l(3) + 0.6, step=2.4, vmax=3.3)
             + sc.text("2\u00d7", 1700, 420, 120, "anton am", 200, t=l(4) + 0.4))
    sc.shot(l(3), l(5), inner, tint=False)
    sc.chip(l(4) + 1.0, l(5), "Apollo; telecom-era comparison; 2027 = analyst consensus")
    # flashback to the list
    pid = sc.uid("pg")
    sc.shot(l(5), l(6), '<div class="bg"></div>' + f'<div class="ab" style="inset:0;transform:scale(.9)">{page_html(sc, pid)}</div><div class="ab" style="inset:0;background:rgba(255,170,70,.08)"></div><div class="scan"></div>' + recon_chip(), tint=False)
    sc.tw(pid, l(5), l(6) - l(5) + 0.2, "{scale:.7,y:-60}", {"scale": 0.78, "y": -40}, "none")
    sc.fx("paper", l(5))
    # the big gauge: free cash flow
    g, nid = sc.gauge(960, 760, 480, "hyperscaler free cash flow")
    inner = ('<div class="bg"></div>' + g + sc.text("PAID FROM PROFITS", 0, 120, 90, "anton cr", 1920, "center", t=l(6) + 0.5, eid=f"{sc.id}-pfp")
             + sc.text("\u201cTHIS ISN\u2019T 2000\u201d", 0, 230, 54, "lab gy", 1920, "center", t=l(7) + 0.3, eid=f"{sc.id}-ti2")
             )
    amz = sc.uid("am")
    inner += (f'<div id="{amz}" class="ab" style="left:0;top:110px;width:1920px;text-align:center;opacity:0"><span class="anton cr" style="font-size:80px">AMAZON FREE CASH FLOW  </span>'
              f'<span class="anton am" style="font-size:80px">+$14.8B</span><span class="anton gy" style="font-size:80px"> \u2192 </span><span class="anton rd" style="font-size:80px">\u2212$42.4B</span></div>')
    alp = sc.text("ALPHABET, LAST QUARTER: \u2212$9.1B", 0, 220, 60, "anton rd", 1920, "center", t=l(9) + 0.3)
    yr = sc.text("2027: THE GROUP, NEGATIVE (FORECAST)", 0, 960, 46, "lab am", 1920, "center", t=e(9) - 2.0)
    sc.shot(l(6), l(10), inner + alp + yr, tint=False)
    sc.needle(nid, 960, 760, l(6) + 0.2, 1.2, 0, 80, "power2.out")
    sc.hide(f"{sc.id}-pfp", l(8) + 1.0); sc.hide(f"{sc.id}-ti2", l(8) + 1.0)
    sc.js.append(f'tl.to("#{amz}",{{opacity:1,duration:0.5}},{l(8) + 1.4:.3f});')
    sc.needle(nid, 960, 760, l(8) + 1.4, 2.2, 80, 10)
    sc.needle(nid, 960, 760, l(9) + 0.6, 3.0, 10, -80)
    sc.fx("needle", l(8) + 1.4)
    sc.fx("needle", l(9) + 0.6)
    sc.chip(l(8) + 1.4, l(10), "Company filings, trailing 12 months to Q3 2026; analyst forecasts")
    # off-balance-sheet diagram
    D = lambda i, x, y, w, s, col=CREAM, dash=False: (f'<div id="{i}" class="ab anton" style="left:{x}px;top:{y}px;width:{w}px;height:130px;border:4px {"dashed" if dash else "solid"} {col};color:{col};display:flex;align-items:center;justify-content:center;font-size:52px;background:{NAVY};opacity:0">{esc(s)}</div>')
    a, b, c, st = sc.uid("d"), sc.uid("d"), sc.uid("d"), sc.uid("st")
    line1, line2, line3 = sc.uid("ln"), sc.uid("ln"), sc.uid("ln")
    svg = (f'<svg class="ab" style="left:0;top:0" width="1920" height="1080">'
           f'<path id="{line1}" d="M560,430 L860,430" stroke="{GREY}" stroke-width="5" stroke-dasharray="14 12" fill="none" opacity="0"/>'
           f'<path id="{line2}" d="M1500,700 L1300,520" stroke="{AMBER}" stroke-width="5" fill="none" opacity="0"/>'
           f'<path id="{line3}" d="M860,520 C700,640 560,600 420,500" stroke="{CREAM}" stroke-width="5" fill="none" opacity="0"/></svg>')
    inner = ('<div class="bg"></div>' + svg + D(a, 120, 360, 440, "BIG TECH") + D(b, 860, 360, 560, "DATA CENTER CO.", AMBER, True) + D(c, 1300, 700, 520, "PRIVATE LENDERS", GREY)
             + sc.text("LEASE, MANY YEARS", 380, 640, 36, "lab cr", 500, t=l(11) + 4.0)
             + sc.text("NOT ON THE BALANCE SHEET", 860, 280, 36, "lab gy", 600, t=l(11) + 1.2)
             + f'<div id="{st}" class="ab anton rd" style="left:520px;top:780px;width:880px;text-align:center;font-size:120px;border:8px solid {RED};padding:10px 0;opacity:0;transform:rotate(-4deg)">SHADOW BORROWING</div>'
             + sc.text("BANK FOR INTERNATIONAL SETTLEMENTS \u00b7 MARCH 2026", 0, 960, 36, "lab gy", 1920, "center", t=l(12) + 1.0))
    sc.shot(l(10), l(14) - 0.3, inner, tint=False)
    for k, (i, tt) in enumerate([(a, l(10) + 0.4), (b, l(11) + 0.6), (c, l(11) + 2.2)]):
        sc.js.append(f'tl.to("#{i}",{{opacity:1,duration:0.45}},{tt:.3f});')
    for i, tt in [(line1, l(11) + 1.0), (line2, l(11) + 2.6), (line3, l(11) + 3.6)]:
        sc.js.append(f'tl.to("#{i}",{{opacity:1,duration:0.45}},{tt:.3f});')
    sc.js.append(f'tl.fromTo("#{st}",{{opacity:0,scale:1.25}},{{opacity:1,scale:1,duration:0.35,ease:"power3.out"}},{l(13) + 0.05:.3f});')
    sc.fx("stamp", l(13) + 0.05)
    # OpenAI: revenue vs plan, loss, commitments
    pl, rv = sc.uid("pl"), sc.uid("rv")
    inner = ('<div class="bg"></div>' + sc.text("OPENAI", 160, 120, 90, "anton cr")
             + sc.text("ANNUALIZED REVENUE \u00b7 END OF NOVEMBER 2026", 160, 230, 36, "lab gy")
             + f'<div id="{pl}" class="ab" style="left:160px;top:330px;width:1400px;height:110px;border:3px dashed rgba(239,230,210,.45);transform-origin:0 50%"></div>'
             + f'<div id="{rv}" class="ab" style="left:160px;top:330px;width:1120px;height:110px;background:{AMBER};transform-origin:0 50%"></div>'
             + sc.text("~$50B", 180, 350, 70, "anton nv", 400, t=l(14) + 2.6)
             + sc.text("OWN PLAN", 1580, 360, 36, "lab gy", 300, t=l(15) + 1.0)
             + sc.text("~20% BELOW PLAN", 1240, 470, 50, "anton rd", 500, t=l(15) + 1.8)
             + sc.text("Q3 ADJUSTED OPERATING LOSS", 160, 620, 40, "lab gy", 900, t=l(16) + 0.4) + sc.text("~$11B", 160, 670, 130, "anton rd", 600, t=l(16) + 1.4)
             + sc.text("COMPUTE COMMITMENTS TO 2030", 1000, 620, 40, "lab gy", 800, t=l(17) + 0.4)
             + f'<div class="ab" style="left:1000px;top:670px">{odo_line(sc, "~$", "750", "B", l(17) + 1.6, 130, "anton am")}</div>')
    sc.shot(l(14) - 0.3, l(18), inner, tint=False)
    sc.tw(rv, l(14) + 1.6, 1.2, "{scaleX:0}", {"scaleX": 1}, "power3.out")
    sc.tw(pl, l(15) + 0.6, 0.8, "{scaleX:0,opacity:0}", {"scaleX": 1, "opacity": 1}, "power2.out")
    sc.chip(l(14) + 1.6, l(18), "The Wall Street Journal, from company documents")
    # Warsh + Fed funds 2024-2026 + 10y
    sc.photo(l(18), l(19), "warsh_fomc", focus="60% 35%", push=(1.0, 1.05), credit="Photo: Federal Reserve Board, Dec 9, 2026",
             extra=sc.namecard("KEVIN WARSH", "CHAIRMAN, FEDERAL RESERVE", 84, 820, l(18) + 1.0, size=70))
    svg, pth, mp = sc.chart(DATA["fedfunds_24_26"], 200, 330, 1100, 420, 3.0, 5.6, color=AMBER)
    inner = ('<div class="bg"></div>' + sc.text("FEDERAL FUNDS RATE, 2024 TO 2026", 200, 210, 40, "lab gy") + svg
             + sc.text("2024", 190, 770, 28, "lab gy") + sc.text("DEC 2026", 1200, 770, 28, "lab gy")
             + sc.text("HIKES: SEPT + DEC 2026", 200, 850, 40, "lab am", 900, t=l(19) - 0.2)
             + sc.text("4.00\u20134.25%", 1080, 260, 64, "anton am", 500, t=l(19) - 0.6)
             + sc.el('<div class="lab gy" style="font-size:34px">10-YEAR TREASURY \u00b7 OCT 5</div><div class="anton cr" style="font-size:150px;margin-top:6px">5.31%</div><div class="lab am" style="font-size:36px">HIGHEST SINCE 2002</div>', 1380, 420, 520, "", "", l(19) + 1.6))
    sc.shot(l(19) - 1.0, l(20), inner, tint=False)
    sc.draw(pth, l(19) - 1.0, 1.6, "power1.inOut")
    sc.chip(l(19) - 1.0, l(20), "FRED: DFF, DGS10")
    # recap cards
    cards = ""
    for k, (a_, b_, col) in enumerate([("CASH", "TURNING NEGATIVE", AMBER), ("DEBT", "MOVING OFF THE BOOKS", RED), ("CUSTOMER", "MISSING ITS PLAN", AMBER), ("RATES", "GOING UP", RED)]):
        x = 110 + k * 440
        tt = l(20) + 0.1 + k * (e(20) - l(20) - 0.4) / 4
        cards += sc.el(f'<div class="anton" style="font-size:96px;color:{col}">{a_}</div><div class="lab cr" style="font-size:34px;margin-top:14px">{b_}</div>', x, 380, 400, "", f"border-top:6px solid {col};padding-top:26px", tt)
    sc.shot(l(20), l(21), '<div class="bg"></div>' + cards, tint=False)
    sc.shot(l(21), sc.dur, '<div class="bg"></div>' + sc.text("2000", 300, 380, 260, "anton cr", 600, "center", t=l(21) + 1.6) + sc.text("+", 860, 400, 200, "anton gy", 200, "center", t=l(21) + 2.2)
            + sc.text("2008", 1060, 380, 260, "anton rd", 600, "center", t=l(21) + 2.6) + sc.text("AT THE SAME TIME?", 0, 760, 60, "lab am", 1920, "center", t=e(21) - 0.8), tint=False)


# ------------------------------------------------------------------ CH 7  WHAT'S DIFFERENT
def c7(sc):
    l, e = sc.l, sc.e
    sc.chapter("2026", "WHAT\u2019S DIFFERENT, AND WHAT TO WATCH")
    sc.fx("music_d", CARD - 0.2)
    sc.shot(l(1) - 0.3, l(2), '<div class="bg"></div>' + sc.text("THE OTHER HALF", 0, 440, 150, "anton cr", 1920, "center", t=l(1) + 1.0))
    # P/E bars
    inner = ('<div class="bg"></div>' + sc.text("PRICE / EARNINGS", 300, 90, 40, "lab gy")
             + bars(sc, [("CISCO \u00b7 MARCH 2000", 150, GREY, ">150\u00d7", False), ("NVIDIA \u00b7 DEC 10, 2026", 8.7, AMBER, "UNDER 9\u00d7", False)], 420, 330, 1080, 500, l(2) + 1.6, step=l(3) - l(2) + 0.4, vmax=150)
             + sc.text("CISCO: PAST EARNINGS \u00b7 NVIDIA: NEXT YEAR\u2019S EXPECTED EARNINGS", 0, 950, 30, "lab gy", 1920, "center", t=l(3) + 1.0))
    sc.shot(l(2), l(4), inner, tint=False)
    sc.chip(l(3) + 1.0, l(4), "Forward P/E from analyst estimates (TIKR; 24/7 Wall St.), Dec 2026")
    inner = ('<div class="bg"></div>' + sc.text("GOOGLE CLOUD", 200, 300, 60, "lab gy", 700, "center", t=l(4) + 0.6) + sc.text("+103%", 200, 380, 220, "anton am", 700, "center", t=l(4) + 1.2)
             + sc.text("AWS", 1020, 300, 60, "lab gy", 700, "center", t=e(4) - 1.6) + sc.text("+39%", 1020, 380, 220, "anton am", 700, "center", t=e(4) - 1.2)
             + sc.text("YEAR OVER YEAR \u00b7 Q3 2026", 0, 700, 40, "lab gy", 1920, "center", t=l(4) + 1.4))
    sc.shot(l(4), l(5), inner, tint=False)
    sc.shot(l(5), l(6), '<div class="bg"></div>' + sc.text("NOT STARTUPS WITH 10 MONTHS OF CASH", 0, 380, 90, "anton cr", 1920, "center", t=l(5) + 0.4)
            + sc.text("AMONG THE MOST PROFITABLE COMPANIES EVER", 0, 540, 60, "lab am", 1920, "center", t=e(5) - 1.8), tint=False)
    # CAPE
    inner = ('<div class="bg"></div>' + sc.text("SHILLER CAPE RATIO", 300, 140, 40, "lab gy")
             + bars(sc, [("DEC 1999", 44.2, GREY, "44.2", False), ("DEC 2026", 38.3, AMBER, "38.3", False)], 560, 260, 800, 560, l(6) + 1.2, step=max(1.4, (e(6) - l(6)) * 0.45), vmax=44.2))
    sc.shot(l(6), l(7), inner, tint=False)
    sc.chip(l(6) + 1.2, l(7), "Shiller CAPE (Robert Shiller data)")
    pid = sc.uid("pp")
    paper = (f'<div id="{pid}" class="page" style="left:560px;top:120px;width:800px;height:1000px;background:#f1efe9">'
             f'<div class="ab" style="left:60px;top:70px;font-family:Barlow Condensed;font-weight:600;font-size:28px;letter-spacing:.14em;color:#5a5346">FEDERAL RESERVE STAFF WORKING PAPER</div>'
             f'<div class="ab" style="left:60px;top:150px;width:680px;font-family:Playfair Display;font-weight:700;font-size:76px;line-height:1.1">The CAPE That Cried Wolf</div>'
             + "".join(f'<div class="ab" style="left:60px;top:{430 + k * 40}px;width:{640 - (k % 4) * 50}px;height:12px;background:rgba(27,26,23,.15)"></div>' for k in range(12)) + '</div>')
    sc.shot(l(7), l(8), '<div class="bg"></div>' + paper + recon_chip("RECREATION \u00b7 TITLE PAGE"), tint=False)
    sc.tw(pid, l(7), l(8) - l(7) + 0.3, "{y:30,scale:.94}", {"y": -30, "scale": 1.0}, "sine.inOut")
    sc.shot(l(8), l(9), '<div class="bg"></div>' + sc.text("HEADLINE NUMBER", 0, 330, 70, "lab gy", 1920, "center", t=l(8) + 0.6)
            + sc.text("OVERSTATES HOW EXPENSIVE", 0, 430, 110, "anton cr", 1920, "center", t=l(8) + 1.4) + sc.text("STILL EXPENSIVE.", 0, 620, 110, "anton am", 1920, "center", t=e(8) - 1.0), tint=False)
    # S&P Oct-Dec 2026
    svg, pth, mp = sc.chart(DATA["sp_25_26"], 200, 250, 1500, 560, 6700, 8000, color=CREAM, sw=5)
    xp, yp = mp("2026-10-06", 7818.93)
    xl, yl = mp("2026-12-15", 6893.46)
    inner = ('<div class="bg"></div>' + sc.text("S&P 500, JULY TO DECEMBER 2026", 200, 140, 40, "lab gy") + svg
             + sc.text("RECORD \u00b7 OCT 6", xp - 200, yp - 80, 32, "lab cr", 400, "center", t=l(9) + 1.6)
             + sc.text("\u221211.8%", xl - 520, yl + 10, 120, "anton rd", 480, "right", t=l(9) + 3.2) + sc.text("DEC 15", xl - 60, yl + 40, 30, "lab rd", 200, t=l(9) + 3.2)
             + sc.text("FED HIKE \u00b7 DEC 9", mp("2026-12-09", 7258)[0] - 300, 870, 30, "lab am", 300, "right", t=l(9) + 2.2))
    sc.shot(l(9), l(10), inner, tint=False)
    sc.draw(pth, l(9) + 0.2, 4.0, "none")
    sc.chip(l(9), l(10), "FRED: SP500")
    sc.shot(l(10), l(11), '<div class="bg"></div>' + sc.text("MY HONEST READ", 0, 470, 120, "anton cr", 1920, "center", t=l(10)), tint=False)
    # verdict rings
    core, edge = sc.uid("cr"), sc.uid("ed")
    inner = ('<div class="bg"></div>'
             + f'<div id="{edge}" class="ab" style="left:560px;top:140px;width:800px;height:800px;border-radius:50%;border:26px solid {AMBER};opacity:0"></div>'
             + f'<div id="{core}" class="ab" style="left:760px;top:340px;width:400px;height:400px;border-radius:50%;background:{CREAM};opacity:0"></div>'
             + sc.text("NOT 2008", 0, 70, 70, "anton cr", 1920, "center", t=l(11) + 0.6)
             + sc.text("CORE", 760, 470, 70, "anton nv", 400, "center", t=l(12) + 0.6) + sc.text("BIG PROFITS", 760, 560, 34, "lab nv", 400, "center", t=l(12) + 1.0)
             + sc.text("EDGE", 1400, 200, 80, "anton am", 400, t=l(13) + 0.4)
             + sc.text("CHIP RENTERS", 1400, 320, 44, "lab cr", 500, t=l(13) + 2.4)
             + sc.text("PRIVATE LENDERS", 1400, 390, 44, "lab cr", 500, t=l(14) + 0.3)
             + sc.text("CASH-HUNGRY CUSTOMERS", 1400, 460, 44, "lab cr", 500, t=l(14) + 2.4)
             + sc.text("WHOEVER RUNS OUT OF CASH FIRST", 0, 960, 56, "anton am", 1920, "center", t=e(15) - 1.6))
    sc.shot(l(11), l(16), inner, tint=False)
    sc.js.append(f'tl.to("#{core}",{{opacity:1,duration:0.6}},{l(12) + 0.3:.3f}); tl.to("#{edge}",{{opacity:1,duration:0.6}},{l(13) + 0.2:.3f});')
    sc.js.append(f'tl.to("#{edge}",{{opacity:0.45,duration:0.18,repeat:5,yoyo:true,ease:"steps(1)"}},{l(15) + 0.6:.3f});')
    # three gauges
    gs = ""
    for k, (lab, li) in enumerate([("FREE CASH FLOW", 17), ("WHO\u2019S LENDING", 18), ("WEAKEST CUSTOMER", 19)]):
        cx = 360 + k * 600
        g, nid = sc.gauge(cx, 640, 240, "")
        gid = sc.uid("gg")
        gs += f'<div id="{gid}" class="ab" style="inset:0;opacity:0">{g}</div>' + sc.text(lab, cx - 280, 720, 44, "labx cr", 560, "center", t=l(li) + 0.3)
        sc.js.append(f'tl.to("#{gid}",{{opacity:1,duration:0.5}},{l(li) + 0.1:.3f});')
        sc.needle(nid, cx, 640, l(li) + 0.4, 2.4, 70, -30 - k * 15)
        sc.fx("needle", l(li) + 0.5, 0.7)
    inner = '<div class="bg"></div>' + sc.text("WATCH 3 THINGS", 0, 120, 100, "anton am", 1920, "center", t=l(16) + 0.3) + gs
    sc.shot(l(16), l(20), inner, tint=False)
    # callback: Greenspan quote / Greg Kyle with calculator
    calc = (f'<svg class="ab" style="left:1300px;top:420px" width="300" height="400"><rect x="10" y="10" width="280" height="380" rx="24" fill="none" stroke="{AMBER}" stroke-width="8"/>'
            f'<rect x="44" y="44" width="212" height="80" fill="none" stroke="{AMBER}" stroke-width="6"/>'
            + "".join(f'<rect x="{44 + (k % 3) * 76}" y="{150 + (k // 3) * 76}" width="56" height="56" rx="8" fill="{AMBER}" opacity=".8"/>' for k in range(9)) + '</svg>')
    inner = ('<div class="bg"></div>' + sc.words("\u201cHow do we know when irrational exuberance has unduly escalated asset values?\u201d", l(20) + 0.3, l(20) + 2.8, 200, 160, 1520, 58, "ital gy", "center")
             + sc.text("GREENSPAN, 1996", 0, 330, 32, "lab gy", 1920, "center", t=l(20) + 2.6)
             + sc.namecard("GREG KYLE", "PEGASUS RESEARCH, 2000", 260, 560, l(20) + 4.0) + sc.el(calc, 0, 0, None, "", "", l(20) + 4.6))
    sc.shot(l(20), l(21), inner)
    pid = sc.uid("pg")
    q = sc.words("Not \u201cis it expensive?\u201d But \u201chow long until the money runs out?\u201d", l(21) + 0.1, e(21) - 0.2, 160, 760, 1600, 66, "serif cr", "center", hi=("how", "long", "until", "the", "money", "runs", "out?\u201d", "out"))
    sc.shot(l(21), l(22) - 0.3, '<div class="bg"></div>' + f'<div class="ab" style="inset:0;opacity:.75">{page_html(sc, pid)}</div><div class="ab" style="inset:0;background:linear-gradient(180deg,rgba(12,16,24,0) 40%,rgba(12,16,24,.95) 70%)"></div>' + q)
    sc.tw(pid, l(21), l(22) - l(21), "{scale:.9,y:-200}", {"scale": 1.15, "y": 0}, "sine.inOut")
    # final line over black
    sc.shot(l(22) - 0.3, l(23), '<div class="black"></div>' + sc.words("History doesn\u2019t tell you the date.", l(22) + 0.1, l(22) + 1.8, 0, 420, 1920, 80, "serif cr", "center")
            + sc.words("It tells you where to look.", l(22) + 2.0, e(22), 0, 540, 1920, 80, "serif am", "center"), tint=False)
    # subscribe line, then 20 s end screen: music only, space for 2 videos + subscribe
    pill = sc.uid("pl")
    inner = ('<div class="black"></div>' + sc.text("ERA MIRROR", 0, 470, 110, "anton cr", 1920, "center", t=l(23) + 0.2)
             + f'<div id="{pill}" class="ab labx" style="left:1500px;top:900px;font-size:40px;padding:14px 30px;border-radius:40px;background:{AMBER};color:{NAVY};opacity:0">SUBSCRIBE</div>')
    sc.shot(l(23), e(23) + 1.2, inner, tint=False)
    sc.js.append(f'tl.to("#{pill}",{{opacity:1,duration:0.6,ease:"power1.out"}},{e(23) - 2.2:.3f});')
    sc.fx("click", e(23) - 2.2, 0.6)
    es = ('<div class="ab" style="inset:0;background:radial-gradient(ellipse at 50% 40%,#151b28 0%,#0C1018 70%)"></div>'
          + sc.text("NEXT ON ERA MIRROR", 0, 120, 44, "lab gy", 1920, "center", t=e(23) + 1.4))
    sc.shot(e(23) + 1.2, sc.dur, es, tint=False, hold=0)


SCENES = {"c0": ("2000", c0), "c1": ("2000", c1), "c2": ("2000", c2), "c3": ("2000", c3), "c4": ("2000", c4), "c5": ("2005", c5), "c6": ("2026", c6), "c7": ("lift", c7)}
