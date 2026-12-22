"""Shot lists for the UFO 1952 re-edit (brief v2, videos/era-mirror/ufo-1952/re-edit-brief.md).
Built on the Scene API in gen_v2.py: sc.l(i) start of line i, sc.e(i) end of line i, sc.end(i) start of the next line.
Hard cuts by default. Every reconstruction is labelled. Real archive only: PD/CC0 films, NARA and CIA documents."""
import html, json, math
import wave as wavmod
from pathlib import Path
from PIL import Image
esc = html.escape
ROOT = Path(__file__).resolve().parent.parent
HF = ROOT / "hf_v2"
AMBER, CREAM, STEEL, NIGHT, RED = "#e6a94e", "#f3efe6", "#8FB3D9", "#0B0F14", "#ff4b3a"
CLIPCRED = {l.split("\t")[0]: l.rstrip("\n").split("\t")[4] for l in open(ROOT / "build/clips_v2.tsv")}
_sz = {}
def size(fn):
    if fn not in _sz: _sz[fn] = Image.open(HF / "assets/img" / fn).size
    return _sz[fn]
def r(x): return f"{x:.3f}"

# ---------------------------------------------------------------- primitives
def still(sc, t0, t1, fn, cx=0.5, cy=0.5, zoom=1.0, push=(1.0, 1.04), dx=(0, 0), cred=None, tint="rgba(230,169,78,.08)", extra="", filt="grayscale(1) contrast(1.08)"):
    """T1 archive still, full frame, one slow push (never push + parallax)."""
    W, H = size(fn); s = max(1920 / W, 1080 / H) * zoom; w, h = W * s, H * s
    left = min(0, max(1920 - w, 960 - cx * w)); top = min(0, max(1080 - h, 540 - cy * h))
    iid = sc.uid("i")
    cr = f'<div class="cred">{esc(cred)}</div>' if cred else ""
    inner = (f'<div id="{iid}" style="position:absolute;left:0;top:0;width:1920px;height:1080px;transform-origin:{(960 - left) / w * 100:.1f}% {(540 - top) / h * 100:.1f}%">'
             f'<img src="assets/img/{fn}" style="position:absolute;left:{left:.0f}px;top:{top:.0f}px;width:{w:.0f}px;height:{h:.0f}px;filter:{filt}"></div>'
             f'<div class="flood" style="background:{tint}"></div><div class="shade" style="opacity:.55"></div>{cr}{extra}')
    sid = sc.clip(t0, t1, inner)
    sc.js.append(f'tl.fromTo("#{iid}",{{scale:{push[0]},x:{dx[0]}}},{{scale:{push[1]},x:{dx[1]},duration:{r(t1 - t0 + 0.15)},ease:"sine.inOut"}},{r(t0)});')
    return sid

def film(sc, t0, t1, name, ms=0.0, push=(1.0, 1.04), era="a", extra=""):
    """T5 archive film at native speed (no ramps), with its credit."""
    return sc.vid(t0, t1, f"{name}.mp4", media_start=ms, era=era, credit=CLIPCRED.get(name), push=push, extra=extra)

def card(sc, t0, t1, text, size=124, sub=None, color=CREAM, font="'Playfair Display',serif", weight=700):
    """Type card on black: kept for the five biggest lines only."""
    cid = sc.uid("k")
    sb = f'<div class="tx mono" style="left:160px;top:640px;width:1600px;text-align:center;font-size:26px;color:rgba(243,239,230,.6)">{esc(sub)}</div>' if sub else ""
    inner = (f'<div style="position:absolute;inset:0;background:#050505"></div>'
             f'<div id="{cid}" class="tx" style="left:160px;top:{540 - size * 0.62:.0f}px;width:1600px;text-align:center;font-family:{font};font-weight:{weight};font-size:{size}px;color:{color}">{esc(text)}</div>{sb}')
    sid = sc.clip(t0, t1, inner)
    sc.js.append(f'tl.fromTo("#{cid}",{{opacity:0,y:8}},{{opacity:1,y:0,duration:0.45,ease:"power2.out"}},{r(t0 + 0.12)});')
    return sid

def typecard(sc, t0, t1, text, size=64, color=AMBER):
    """Courier type-on card (time stamps)."""
    cid = sc.uid("k")
    inner = (f'<div style="position:absolute;inset:0;background:#050505"></div>'
             f'<div id="{cid}" class="tx" style="left:160px;top:{540 - size * 0.6:.0f}px;width:1600px;text-align:center;font-family:\'Courier Prime\',monospace;font-weight:700;font-size:{size}px;color:{color};white-space:pre"></div>')
    sid = sc.clip(t0, t1, inner)
    sc.js.append(f'(function(){{var el=document.getElementById("{cid}"),s={json.dumps(text)},o={{n:0}};tl.fromTo(o,{{n:0}},{{n:s.length,duration:{min(1.6, len(text) / 18):.2f},ease:"none",onUpdate:function(){{el.textContent=s.slice(0,Math.round(o.n));}}}},{r(t0 + 0.1)});}})();')
    return sid

def lower(sc, t0, t1, l1, l2=None, era=AMBER):
    """Lower-third: speaker, date, source."""
    sub = f'<div style="font-size:22px;letter-spacing:.06em;color:rgba(243,239,230,.75);font-weight:400;text-transform:none;margin-top:6px">{esc(l2)}</div>' if l2 else ""
    sc.over(t0, t1, f'<div class="tx mono" style="left:96px;top:{870 if l2 else 900}px;width:1300px;font-size:28px;color:{CREAM};padding:12px 18px 12px 22px;border-left:6px solid {era};background:rgba(8,9,12,.72);width:auto;display:inline-block">{esc(l1)}{sub}</div>')

def wave(sc, t0, t1, wav, y=760, h=150, x=260, w=1400, color=AMBER, label=None, bg=None, full=False):
    """Code-built waveform of a real 1952 recording (1950s meter style), drawn on in sync with the audio."""
    with wave_open(wav) as wv:
        import array
        a = array.array("h"); a.frombytes(wv.readframes(wv.getnframes()))
    n = 96; step = max(1, len(a) // n)
    vals = [math.sqrt(sum(v * v for v in a[i * step:(i + 1) * step:8]) / max(1, len(a[i * step:(i + 1) * step:8]))) for i in range(n)]
    mx = max(vals) or 1
    bw = w / n
    bars = "".join(f'<div style="position:absolute;left:{i * bw:.1f}px;top:{(h - max(4, h * v / mx)) / 2:.1f}px;width:{bw * 0.55:.1f}px;height:{max(4, h * v / mx):.1f}px;background:{color};border-radius:2px"></div>' for i, v in enumerate(vals))
    wid = sc.uid("w")
    lab = f'<div class="tx mono" style="left:{x}px;top:{y - 52}px;width:{w}px;font-size:22px;color:{color}">{esc(label)}</div>' if label else ""
    base = (f'<div style="position:absolute;left:{x}px;top:{y + h / 2}px;width:{w}px;height:1px;background:rgba(243,239,230,.25)"></div>'
            f'<div id="{wid}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;clip-path:inset(0 100% 0 0)">{bars}</div>'
            f'<div id="{wid}-ph" style="position:absolute;left:{x}px;top:{y - 10}px;width:2px;height:{h + 20}px;background:{CREAM};opacity:.8"></div>{lab}')
    inner = (f'<div style="position:absolute;inset:0;background:{bg}"></div>' if bg else "") + base
    sid = sc.clip(t0, t1, inner) if full else sc.over(t0, t1, inner)
    return sid, wid

def wave_open(p):
    return wavmod.open(str(p))

def wave_sync(sc, wid, a0, dur, x=260, w=1400):
    sc.js.append(f'tl.fromTo("#{wid}",{{clipPath:"inset(0 100% 0 0)"}},{{clipPath:"inset(0 0% 0 0)",duration:{r(dur)},ease:"none"}},{r(a0)});')
    sc.js.append(f'tl.fromTo("#{wid}-ph",{{x:0}},{{x:{w},duration:{r(dur)},ease:"none"}},{r(a0)});')

def doc(sc, t0, t1, fn, r0, r1, hls=(), cred=None, era_tint="rgba(230,169,78,.05)", extra=""):
    """T2 real document page. Camera drifts from rect r0 to r1 (x,y,w,h in page px); amber highlighter sweeps (x,y,w,h,t)."""
    W, H = size(fn); did = sc.uid("d")
    def cam(rc):
        x, y, w, h = rc; s = min(1500 / w, 900 / h); return s, 960 - (x + w / 2) * s, 540 - (y + h / 2) * s
    s0, x0, y0 = cam(r0); s1, x1, y1 = cam(r1)
    hl = ""
    for k, (hx, hy, hw, hh, ht) in enumerate(hls):
        hl += f'<div id="{did}-h{k}" style="position:absolute;left:{hx}px;top:{hy}px;width:{hw}px;height:{hh}px;background:rgba(230,169,78,.5);mix-blend-mode:multiply;transform-origin:0 50%;transform:scaleX(0)"></div>'
        sc.js.append(f'tl.to("#{did}-h{k}",{{scaleX:1,duration:0.4,ease:"power1.inOut"}},{r(t0 + ht)});')
    cr = f'<div class="cred">{esc(cred)}</div>' if cred else ""
    inner = (f'<div style="position:absolute;inset:0;background:#0d0c0a"></div>'
             f'<div id="{did}" style="position:absolute;left:0;top:0;width:{W}px;height:{H}px;transform-origin:0 0;box-shadow:0 40px 120px rgba(0,0,0,.8)">'
             f'<img src="assets/img/{fn}" style="position:absolute;left:0;top:0;width:{W}px;height:{H}px;filter:sepia(.18) contrast(1.05)">{hl}</div>'
             f'<div class="flood" style="background:{era_tint}"></div><div class="shade" style="opacity:.6"></div>{cr}{extra}')
    sid = sc.clip(t0, t1, inner)
    sc.js.append(f'tl.fromTo("#{did}",{{x:{x0:.1f},y:{y0:.1f},scale:{s0:.4f}}},{{x:{x1:.1f},y:{y1:.1f},scale:{s1:.4f},duration:{r(t1 - t0 + 0.15)},ease:"sine.inOut"}},{r(t0)});')
    return sid

def filelist(sc, t0, t1, rows, head="DEPARTMENT OF WAR · UAP RECORDS · RELEASE 09", hi=None):
    """2026: the release's real file names scrolling, steel blue on night."""
    fid = sc.uid("f")
    items = "".join(f'<div id="{fid}-r{k}" style="height:74px;font-size:34px;letter-spacing:.06em;color:{STEEL if k != hi else AMBER};border-bottom:1px solid rgba(143,179,217,.18);padding-top:18px">{esc(t)}</div>' for k, t in enumerate(rows))
    inner = (f'<div style="position:absolute;inset:0;background:{NIGHT}"></div>'
             f'<div class="tx mono" style="left:260px;top:150px;width:1400px;font-size:24px;color:rgba(143,179,217,.7)">{esc(head)}</div>'
             f'<div style="position:absolute;left:260px;top:220px;width:1400px;height:700px;overflow:hidden"><div id="{fid}" class="mono" style="position:absolute;left:0;top:0;width:1400px">{items}</div></div>')
    sid = sc.clip(t0, t1, inner)
    sc.js.append(f'tl.fromTo("#{fid}",{{y:0}},{{y:{-74 * max(0, len(rows) - 8)},duration:{r(t1 - t0 + 0.15)},ease:"sine.inOut"}},{r(t0)});')
    return sid

# vector map (T4) for areas the 1951 USGS sheet does not cover: real coordinates, equirectangular
POTOMAC = [(38.9290, -77.1170), (38.9100, -77.0900), (38.9030, -77.0690), (38.8960, -77.0640), (38.8870, -77.0560), (38.8770, -77.0450),
           (38.8650, -77.0390), (38.8540, -77.0360), (38.8400, -77.0380), (38.8200, -77.0390), (38.8000, -77.0400), (38.7900, -77.0350)]
POTOMAC_LOW = [(38.7900, -77.0350), (38.7000, -77.1000), (38.5600, -77.2500), (38.4000, -77.2600), (38.3000, -77.0400), (38.2000, -76.8000), (38.0500, -76.4500), (37.9800, -76.2500)]
BAY_WEST = [(39.5500, -76.1000), (39.3000, -76.4000), (39.1000, -76.4300), (38.9500, -76.4500), (38.6000, -76.5000), (38.3000, -76.4000), (37.9800, -76.2500), (37.6000, -76.3000), (37.2500, -76.3000), (37.0000, -76.2800)]
BAY_EAST = [(39.5000, -75.9800), (39.0000, -76.2000), (38.6000, -76.2500), (38.2000, -75.9500), (37.6000, -75.8000), (37.1000, -75.9500)]
ANACOSTIA = [(38.8570, -77.0215), (38.8660, -77.0020), (38.8760, -76.9790), (38.8920, -76.9620), (38.9100, -76.9450)]
DC_EDGE = [(38.9955, -77.0410), (38.8930, -76.9094), (38.7916, -77.0390), (38.8467, -77.0350), (38.8790, -77.0450), (38.9001, -77.0680), (38.9346, -77.1197), (38.9955, -77.0410)]
PLACES = {"WHITE HOUSE": (38.8977, -77.0365), "CAPITOL": (38.8899, -77.0091), "NATIONAL AIRPORT": (38.8512, -77.0402),
          "ANDREWS AFB": (38.8108, -76.8670), "PENTAGON": (38.8719, -77.0563)}
def vmap(sc, t0, t1, center=(38.875, -77.0), mpp=0.02, labels=("WHITE HOUSE", "CAPITOL", "NATIONAL AIRPORT"), push=(1.0, 1.06), dx=(0, 0), extra_fn=None):
    """mpp = miles per pixel at scale 1."""
    def xy(lat, lon): return 960 + (lon - center[1]) * 53.8 / mpp, 540 - (lat - center[0]) * 69.0 / mpp
    pl = lambda pts: " ".join(f"{xy(a, b)[0]:.1f},{xy(a, b)[1]:.1f}" for a, b in pts)
    mid = sc.uid("m")
    svg = (f'<svg style="position:absolute;left:0;top:0" width="1920" height="1080">'
           f'<polygon points="{pl(DC_EDGE)}" fill="rgba(230,169,78,.05)" stroke="rgba(243,239,230,.35)" stroke-width="2" stroke-dasharray="8 6"/>'
           f'<polyline points="{pl(POTOMAC)}" fill="none" stroke="rgba(120,150,170,.55)" stroke-width="16" stroke-linejoin="round"/>'
           f'<polyline points="{pl(ANACOSTIA)}" fill="none" stroke="rgba(120,150,170,.45)" stroke-width="9" stroke-linejoin="round"/>'
           f'<polyline points="{pl(POTOMAC_LOW)}" fill="none" stroke="rgba(120,150,170,.5)" stroke-width="12" stroke-linejoin="round"/>'
           f'<polyline points="{pl(BAY_WEST)}" fill="none" stroke="rgba(120,150,170,.5)" stroke-width="5" stroke-linejoin="round"/>'
           f'<polyline points="{pl(BAY_EAST)}" fill="none" stroke="rgba(120,150,170,.4)" stroke-width="5" stroke-linejoin="round"/>'
           f'<text x="{xy(38.55, -76.30)[0]:.0f}" y="{xy(38.55, -76.30)[1]:.0f}" fill="rgba(143,179,217,.6)" font-family="Courier Prime, monospace" font-size="24" font-weight="700">CHESAPEAKE BAY</text></svg>')
    labs = ""
    for nm in labels:
        x, y = xy(*PLACES[nm])
        labs += (f'<div style="position:absolute;left:{x - 7:.0f}px;top:{y - 7:.0f}px;width:14px;height:14px;border:2px solid {CREAM};transform:rotate(45deg)"></div>'
                 f'<div class="tx" style="left:{x + 18:.0f}px;top:{y - 16:.0f}px;width:420px;font-family:\'Courier Prime\',monospace;font-weight:700;font-size:26px;color:{CREAM}">{esc(nm.title())}</div>')
    ex = extra_fn(xy, mid) if extra_fn else ""
    inner = (f'<div style="position:absolute;inset:0;background:#16130f"></div>'
             f'<div id="{mid}" style="position:absolute;left:0;top:0;width:1920px;height:1080px">{svg}{labs}{ex}</div>'
             f'<div class="tx mono" style="right:96px;left:auto;top:980px;width:auto;font-size:18px;color:rgba(243,239,230,.45)">MAP · REAL POSITIONS, SIMPLIFIED SHORELINE</div><div class="shade" style="opacity:.5"></div>')
    sid = sc.clip(t0, t1, inner)
    sc.js.append(f'tl.fromTo("#{mid}",{{scale:{push[0]},x:{dx[0]}}},{{scale:{push[1]},x:{dx[1]},duration:{r(t1 - t0 + 0.15)},ease:"sine.inOut"}},{r(t0)});')
    return sid, xy, mid

USGS = "map_usgs_1951_full.jpg"
USGS_PT = {"WH": (1267, 1793), "CAP": (1602, 1913)}
def onpage(sc, html_):
    """Put overlay html inside the last doc() page wrapper so it moves with the document camera."""
    key = 'filter:sepia(.18) contrast(1.05)">'
    assert key in sc.h[-1]
    sc.h[-1] = sc.h[-1].replace(key, key + html_, 1)
def blip(x, y, s=40, g="#39FF7A", rgb="57,255,122"):
    return f'<div style="position:absolute;left:{x - s / 2:.0f}px;top:{y - s / 2:.0f}px;width:{s}px;height:{s}px;border-radius:50%;background:radial-gradient(circle,#eaffef 0%,{g} 30%,rgba({rgb},.35) 55%,rgba({rgb},0) 75%)"></div>'

# ---------------------------------------------------------------- scenes
VO = ROOT / "assets/audio/vo_en"
FX = {}
def fx(sc, kind, t): FX.setdefault(sc.id, []).append((kind, t))

def s01(sc):
    l, e, end = sc.l, sc.e, sc.end
    # 1-2: the real 1952 voice opens the film over a drawn waveform, then Samford's portrait
    a0 = l(1)
    w_sid, wid = wave(sc, 0, l(1) + 1.3, VO / "s01_01.wav", y=470, h=140, label="U.S. AIR FORCE RECORDING · JULY 29, 1952", bg="#050505", full=True)
    wave_sync(sc, wid, a0, e(1) - a0)
    still(sc, l(1) + 1.3, end(1), "samford_portrait_g.jpg", cx=0.5, cy=0.33, zoom=1.0, push=(1.0, 1.04), cred="H. A. Skelton, U.S. Air Force · Public domain")
    _, wid2 = wave(sc, l(1) + 1.3, end(1), VO / "s01_01.wav", y=930, h=70, x=96, w=620)
    wave_sync(sc, wid2, a0, e(1) - a0, x=96, w=620)
    lower(sc, l(1) + 1.5, end(1), "Maj. Gen. John A. Samford", "Pentagon press conference · July 29, 1952 · U.S. Air Force recording")
    fx(sc, "hiss", 0.0)
    # 4-5: line 2 "July 1952. Something showed up on radar over the White House."
    m = l(2) + (e(2) - l(2)) * 0.5
    sc.radar(l(2), m, blips=[{"lat": 38.905 + 0.006 * math.sin(k), "lon": -77.045 + 0.012 * k, "t": 0.25 + 0.12 * k} for k in range(7)], miles=12, zoom=(1.7, 1.0), focus=(38.905, -77.01), ease="power2.inOut")
    fx(sc, "ping", l(2) + 0.3)
    film(sc, m, end(2), "wh", 0.0, push=(1.0, 1.03))
    # 6-8: line 3 the release, the files, the recordings
    d3 = end(3) - l(3); a, b = l(3) + d3 * 0.30, l(3) + d3 * 0.62
    doc(sc, l(3), a, "doc_d1_p1.jpg", (380, 40, 300, 170), (330, 30, 380, 210), hls=[(424, 68, 112, 24, 0.5)], cred="Memorandum for Record, 26 July 1952 · Project Blue Book · National Archives")
    fx(sc, "rustle", l(3))
    filelist(sc, a, b, ["DOW-UAP-PR159  ·  HISTORICAL FILM OF REPORTED UFOS, UTAH, 1952", "DOW-UAP-PR160  ·  PRESENTATION BY CAPT. EDWARD J. RUPPELT, 1952",
                        "DOW-UAP-PR171  ·  GENERAL SAMFORD PRESS CONFERENCE, PART 1", "DOW-UAP-PR172  ·  GENERAL SAMFORD PRESS CONFERENCE, PART 2",
                        "DOW-UAP-PR173  ·  GENERAL SAMFORD PRESS CONFERENCE, PART 3", "DOW-UAP-D214", "DOW-UAP-D215", "DOW-UAP-D265", "DOW-UAP-D267"], hi=2)
    fx(sc, "key", a + 0.1)
    _, wid3 = wave(sc, b, end(3), VO / "s01_01.wav", y=470, h=140, color=STEEL, label="1952 RECORDING · RELEASED DECEMBER 2026", bg=NIGHT, full=True)
    wave_sync(sc, wid3, b + 0.1, end(3) - b - 0.2)
    # 9-10: line 4 seven targets / over the White House / jets scrambled
    d4 = end(4) - l(4); a = l(4) + d4 * 0.62
    doc(sc, l(4), a, USGS, (1080, 1660, 700, 400), (1150, 1720, 460, 260), hls=[], cred="U.S. Geological Survey, Washington West, 1951 · Public domain",
        extra=f'<div class="recon2">RECONSTRUCTION</div>')
    wx, wy = USGS_PT["WH"]
    onpage(sc, "".join(blip(wx - 120 + 42 * k, wy - 60 + 26 * math.sin(k * 1.7), 38) for k in range(7)))
    fx(sc, "ping", l(4) + 0.4)
    still(sc, a, end(4), "f94_a_g.jpg", cx=0.5, cy=0.5, zoom=1.0, push=(1.0, 1.05), dx=(0, -30), cred="Lockheed F-94 · San Diego Air & Space Museum · Public domain")
    fx(sc, "jet", a)
    # 11-12: line 5 the biggest press conference since WWII
    d5 = end(5) - l(5); a = l(5) + d5 * 0.5
    film(sc, l(5), a, "pentagon", 0.0, push=(1.0, 1.0))
    still(sc, a, end(5), "samford_portrait2_g.jpg", cx=0.5, cy=0.3, push=(1.0, 1.05), cred="E. W. Weinberger, U.S. Air Force · Public domain")
    fx(sc, "shutter", a + 0.1); fx(sc, "shutter", a + 0.5)
    # 13: CARD "The weather."
    card(sc, l(6), end(6), "The weather.")
    fx(sc, "silence", l(6))
    # 14-15: line 7 Ruppelt and his book
    d7 = end(7) - l(7); a = l(7) + d7 * 0.55
    sc.plate(l(7), end(7), "ruppelt", side="center", name="CAPT. EDWARD J. RUPPELT", sub="Head of Project Blue Book, 1951 to 1953", era="a", tilt=(-4, 3), focus="50% 30%")
    lower(sc, a, end(7), "The Report on Unidentified Flying Objects", "Edward J. Ruppelt · Doubleday, 1956")
    fx(sc, "key", a + 0.1); fx(sc, "key", a + 0.32); fx(sc, "key", a + 0.55)
    # 16-17: line 8 the open loop, then the title
    sc.radar(l(8), e(8) + 0.1, blips=[{"lat": 38.899, "lon": -77.03, "t": 0.2}], miles=4, labels=("WHITE HOUSE", "CAPITOL"), zoom=(1.0, 1.35), focus=(38.899, -77.03), lock=(38.899, -77.03, 1.2, None))
    fx(sc, "ping", l(8) + 0.25); fx(sc, "drone_up", l(8))
    tid = sc.uid("t")
    sc.clip(e(8) + 0.1, sc.dur, f'<div style="position:absolute;inset:0;background:#050505"></div><div id="{tid}" class="tx" style="left:160px;top:430px;width:1600px;text-align:center;font-family:\'Bebas Neue\',sans-serif;font-size:150px;letter-spacing:.04em;color:{AMBER}">UFOs Over Washington · 1952</div>')
    sc.js.append(f'tl.fromTo("#{tid}",{{opacity:0,scale:1.03}},{{opacity:1,scale:1,duration:0.6,ease:"power2.out"}},{r(e(8) + 0.15)});')
    fx(sc, "sting", e(8) + 0.1)

def s02(sc):
    l, e, end = sc.l, sc.e, sc.end
    # 18-19: line 1 the release date, then a real page
    a = l(1) + (end(1) - l(1)) * 0.42
    filelist(sc, 0, a, ["DOW-UAP-PR171", "DOW-UAP-PR172", "DOW-UAP-PR173", "DOW-UAP-D214", "DOW-UAP-D215", "DOW-UAP-D265", "DOW-UAP-D267", "DOW-UAP-PR159", "DOW-UAP-PR160"], head="RELEASE 09 · POSTED ONLINE")
    sc.over(0.2, a, f'<div class="tx mono" style="left:260px;top:880px;width:1400px;font-size:64px;color:{CREAM};letter-spacing:.04em">December 11, 2026</div>')
    fx(sc, "burn", 0.0)
    doc(sc, a, end(1), "doc_d1_p3.jpg", (40, 60, 640, 360), (60, 80, 560, 300), cred="Memorandum for Record, 26 July 1952 · National Archives", era_tint="rgba(143,179,217,.06)")
    fx(sc, "page", a)
    # 20-22: line 2 81 files, 58 about Washington; radar logs, pilot reports, press conference on tape
    d = end(2) - l(2); a, b = l(2) + d * 0.36, l(2) + d * 0.72
    cid = sc.uid("q")
    c1 = sc.counter(l(2) + 0.15, 0, 81, 160, 300, 260, cls="serif n", w=1600, align="center", dur=1.1)
    c2 = f'<div id="{cid}" class="tx mono" style="left:160px;top:660px;width:1600px;text-align:center;font-size:44px;color:{AMBER};opacity:0">58 ABOUT WASHINGTON, 1952</div>'
    sc.clip(l(2), a, f'<div style="position:absolute;inset:0;background:{NIGHT}"></div>{c1}{c2}<div class="tx mono" style="left:160px;top:580px;width:1600px;text-align:center;font-size:30px;color:rgba(143,179,217,.8)">FILES IN RELEASE 09</div>')
    sc.js.append(f'tl.to("#{cid}",{{opacity:1,duration:0.3}},{r(l(2) + 1.4)});')
    doc(sc, a, b, "doc_d1_p3.jpg", (40, 60, 640, 120), (60, 70, 560, 110), hls=[(70, 104, 520, 24, 0.3)], cred="Memorandum for Record, 26 July 1952 · National Archives")
    _, wid = wave(sc, b, end(2), ROOT / "assets/audio/bites/B1_samford_credible.wav", y=470, h=140, color=STEEL, label="PRESS CONFERENCE · ON TAPE", bg=NIGHT, full=True)
    wave_sync(sc, wid, b, end(2) - b)
    # 24: line 3 "unresolved"
    card(sc, l(3), end(3), "Unresolved.", sub="The Department's own word for these cases")
    # 25-26: line 4 back 74 years, three miles from the heart of Washington
    a = l(4) + (end(4) - l(4)) * 0.55
    def ruler(xy, mid):
        x1, y1 = xy(*PLACES["NATIONAL AIRPORT"]); x2, y2 = xy(38.8895, -77.0353)  # National Mall, the heart of the city
        L = math.hypot(x2 - x1, y2 - y1); ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
        return (f'<div id="{mid}-ru" style="position:absolute;left:{x1:.0f}px;top:{y1:.0f}px;width:{L:.0f}px;height:4px;background:{AMBER};transform-origin:0 50%;transform:rotate({ang:.1f}deg) scaleX(0)"></div>'
                f'<div id="{mid}-rl" class="tx" style="left:{(x1 + x2) / 2 + 30:.0f}px;top:{(y1 + y2) / 2 - 20:.0f}px;width:300px;font-family:\'Courier Prime\',monospace;font-weight:700;font-size:34px;color:{AMBER};opacity:0">≈ 3 MILES</div>')
    _, xy, mid = vmap(sc, l(4), a, center=(38.872, -77.035), mpp=0.006, labels=("WHITE HOUSE", "CAPITOL", "NATIONAL AIRPORT", "PENTAGON"), push=(1.12, 1.0), extra_fn=ruler)
    sc.js.append(f'tl.to("#{mid}-ru",{{scaleX:1,rotation:"+=0",duration:0.8,ease:"power2.inOut"}},{r(l(4) + 0.8)});tl.to("#{mid}-rl",{{opacity:1,duration:0.3}},{r(l(4) + 1.5)});')
    still(sc, a, sc.dur, "dca_1941_g.jpg", cx=0.5, cy=0.5, push=(1.0, 1.05), cred="Washington National Airport, 1941 · FSA/OWI, Library of Congress · Public domain")
    fx(sc, "airport", a - 0.6)

def s03(sc):
    l, e, end = sc.l, sc.e, sc.end
    d = end(1) - l(1); a, b = l(1) + d * 0.36, l(1) + d * 0.66
    film(sc, 0, a, "korea", 0.0, push=(1.0, 1.03))
    film(sc, a, b, "tank", 0.0, push=(1.0, 1.02))
    film(sc, b, end(1), "b47", 0.5, push=(1.0, 1.03))
    fx(sc, "jet", b + 0.3)
    d = end(2) - l(2); a = l(2) + d * 0.5
    film(sc, l(2), a, "cockpit2", 0.0, push=(1.0, 1.03))
    film(sc, a, end(2), "streetcar", 0.0, push=(1.0, 1.04))
    # 33: "midsummer madness", on the real page of Haines's 1997 CIA study
    doc(sc, l(3), end(3), "doc_haines_p2.png", (300, 400, 640, 300), (420, 470, 420, 180), hls=[(560, 522, 118, 22, 0.9), (458, 548, 80, 20, 1.25)],
        cred="Gerald K. Haines, CIA's Role in the Study of UFOs, 1947-90 (CIA, 1997)",
        extra=f'<div class="tx mono" style="left:96px;top:930px;width:1300px;font-size:26px;color:{CREAM};padding:10px 16px;border-left:6px solid {AMBER};background:rgba(8,9,12,.72);width:auto;display:inline-block">Gerald Haines, CIA historian, 1997</div>')
    fx(sc, "page", l(3))
    film(sc, l(4), sc.dur, "penn", 0.0, push=(1.0, 1.0))
    fx(sc, "crickets", l(4))

def s04(sc):
    l, e, end = sc.l, sc.e, sc.end
    # 36: the time stamp, then the airport
    a = l(1) + (end(1) - l(1)) * 0.55
    typecard(sc, 0, a, "July 19, 1952 · 11:40 p.m.", size=70)
    fx(sc, "tick", 0.2)
    film(sc, a, end(1), "airport", 0.0, push=(1.0, 1.04))
    # 38-40: Nugent at the long-range radar
    d = end(2) - l(2); a = l(2) + d * 0.5
    sc.plate(l(2), a, "dca_atc_1958", side="center", name="WASHINGTON NATIONAL AIR ROUTE TRAFFIC CONTROL", sub="Photographed in 1958 · Warren K. Leffler, Library of Congress", era="a", tilt=(-3, 3))
    sc.radar(a, end(2), blips=[], miles=20, zoom=(1.45, 1.0), focus=(38.8512, -77.0402), ease="power2.out")
    # 40-41: seven targets fade in one by one, counter
    bl = [{"lat": 38.82 + 0.01 * (k % 3), "lon": -76.86 + 0.012 * k, "t": 0.3 + 0.45 * k} for k in range(7)]
    sid = sc.radar(l(3), end(3), blips=bl, miles=20, zoom=(1.0, 1.4), focus=(38.83, -76.82))
    cid = sc.uid("q")
    sc.over(l(3) + 0.3, end(3), sc.counter(l(3) + 0.3, 0, 7, 1500, 120, 150, cls="serif a", w=300, align="right", dur=3.0))
    for k in range(7): fx(sc, "ping", l(3) + 0.3 + 0.45 * k)
    # 42-43: ~100 mph, then two streak off
    d = end(4) - l(4); a = l(4) + d * 0.55
    sc.radar(l(4), a, blips=[{"lat": 38.82 + 0.01 * (k % 3), "lon": -76.86 + 0.012 * k, "t": 0.05, "to": (38.84 + 0.01 * (k % 3), -76.92 + 0.012 * k, 3.0)} for k in range(7)], miles=20, zoom=(1.4, 1.55), focus=(38.84, -76.90),
             extra=f'<div class="tx" style="left:1420px;top:140px;width:420px;font-family:\'Courier Prime\',monospace;font-weight:700;font-size:44px;color:{AMBER}">≈ 100 MPH</div>')
    sc.radar(a, end(4), blips=[{"lat": 38.83, "lon": -76.95, "t": 0.0, "to": (39.05, -77.35, 0.9), "ease": "power2.in"}, {"lat": 38.82, "lon": -76.90, "t": 0.0, "to": (38.70, -76.55, 0.9), "ease": "power2.in"}]
             + [{"lat": 38.84 + 0.01 * (k % 3), "lon": -76.92 + 0.012 * k, "t": 0.0} for k in range(2, 7)], miles=20, zoom=(1.5, 1.0), focus=(38.84, -76.90), ease="power3.out")
    fx(sc, "whoosh", a + 0.35)
    # 44-45: supervisor Barnes has a technician check the set
    d = end(5) - l(5); a = l(5) + d * 0.5
    still(sc, l(5), a, "dca_atc_1958_g.jpg", cx=0.62, cy=0.45, zoom=1.6, push=(1.0, 1.05), cred="Washington National ATC, 1958 · Warren K. Leffler, Library of Congress · Public domain")
    film(sc, a, end(5), "tech", 0.0, push=(1.0, 1.03))
    # 46-49: the tower, a light in the sky, Andrews across the river
    d = end(6) - l(6); a, b = l(6) + d * 0.3, l(6) + d * 0.62
    film(sc, l(6), a, "cockpit", 0.5, push=(1.0, 1.04))
    sky = sc.uid("y")
    sc.clip(a, b, f'<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 120%,#1b1a24 0%,#07080c 60%,#030305 100%)"></div>'
                  f'<div id="{sky}" style="position:absolute;left:1180px;top:330px;width:18px;height:18px;border-radius:50%;background:#fff3d6;box-shadow:0 0 30px 12px rgba(255,214,150,.55)"></div><div class="recon2">RECONSTRUCTION</div>')
    sc.js.append(f'tl.fromTo("#{sky}",{{opacity:0.2,scale:0.6}},{{opacity:1,scale:1.15,duration:{r(b - a)},ease:"sine.inOut"}},{r(a)});')
    def andrews(xy, mid):
        x1, y1 = xy(*PLACES["NATIONAL AIRPORT"]); x2, y2 = xy(*PLACES["ANDREWS AFB"])
        L = math.hypot(x2 - x1, y2 - y1); ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
        return (f'<div id="{mid}-ln" style="position:absolute;left:{x1:.0f}px;top:{y1:.0f}px;width:{L:.0f}px;height:3px;background:repeating-linear-gradient(90deg,{AMBER} 0 18px,rgba(0,0,0,0) 18px 30px);transform-origin:0 50%;transform:rotate({ang:.1f}deg) scaleX(0)"></div>'
                f'<div id="{mid}-ad" style="position:absolute;left:{x2 - 40:.0f}px;top:{y2 - 40:.0f}px;width:80px;height:80px;border-radius:50%;border:4px solid {AMBER};opacity:0"></div>')
    _, xy, mid = vmap(sc, b, end(6), center=(38.845, -76.96), mpp=0.012, labels=("WHITE HOUSE", "NATIONAL AIRPORT", "ANDREWS AFB"), push=(1.0, 1.0), dx=(30, -30), extra_fn=andrews)
    sc.js.append(f'tl.to("#{mid}-ln",{{scaleX:1,duration:0.9,ease:"power2.inOut"}},{r(b + 0.2)});tl.fromTo("#{mid}-ad",{{opacity:0,scale:0.5}},{{opacity:1,scale:1,duration:0.4}},{r(b + 1.0)});')
    fx(sc, "ping_low", b + 1.0)
    # 50-51: the restricted airspace over the White House and the Capitol, on the 1951 sheet
    d = end(7) - l(7); a = l(7) + d * 0.6
    wx, wy = USGS_PT["WH"]; cx, cy = USGS_PT["CAP"]
    box = f'<div id="{sc.id}-rb" style="position:absolute;left:{wx - 90}px;top:{wy - 120}px;width:{cx - wx + 190}px;height:{cy - wy + 200}px;border:6px solid {RED};background:rgba(255,75,58,.14)"></div>'
    blips = "".join(blip(x, y) for x, y in ((wx + 40, wy - 30), (wx + 160, wy + 50), (cx - 60, cy - 50)))
    sid = doc(sc, l(7), a, USGS, (1050, 1600, 800, 450), (1180, 1700, 520, 290), cred="U.S. Geological Survey, Washington West, 1951 · Public domain",
              extra='<div class="recon2">RECONSTRUCTION</div>')
    onpage(sc, box + blips)
    sc.js.append(f'tl.fromTo("#{sc.id}-rb",{{opacity:0}},{{opacity:1,duration:0.4}},{r(l(7) + 1.0)});')
    film(sc, a, end(7), "wh", 3.0, push=(1.02, 1.06))
    # 52-53: 7,000 mph, then one blip jumps across
    a = l(8) + (end(8) - l(8)) * 0.6
    c = sc.counter(l(8) + 0.1, 0, 7000, 1180, 330, 150, cls="serif a", w=640, align="right", dur=1.3)
    sc.radar(l(8), sc.dur, blips=[{"lat": 38.95, "lon": -77.25, "t": a - l(8), "to": (38.75, -76.80, 0.35), "ease": "power3.in"}], miles=20, zoom=(1.0, 1.25), focus=(38.95, -77.25), lock=(38.95, -77.25, max(0.2, a - l(8) - 0.6), a - l(8) + 0.05),
             extra=f'{c}<div class="tx mono" style="left:1180px;top:500px;width:640px;text-align:right;font-size:30px;color:{CREAM}">MPH · RADAR ESTIMATE</div>')
    fx(sc, "hit", a + 0.3); fx(sc, "silence", a + 0.5)


# ---------------------------------------------------------------- part 2 helpers
PLACES.update({"LANGLEY AFB": (37.0832, -76.3605), "NEW CASTLE, DEL.": (39.6780, -75.6060)})
NEWSCRED = {"news_0728_p20": "Evening Star, Washington, 28 July 1952 · Library of Congress, Chronicling America · Public domain",
            "news_0730_p1": "Evening Star, Washington, 30 July 1952 · Library of Congress, Chronicling America · Public domain",
            "news_0729_p1": "Evening Star, Washington, 29 July 1952 · Library of Congress, Chronicling America · Public domain"}
def news(sc, t0, t1, name, idx, t_hl=0.45, push=True):
    """T2 on a real 1952 newspaper page: camera on the exact lines, amber highlighter on the words the narrator says."""
    d = json.load(open(ROOT / f"build/news/{name}.json")); W, H = d["size"]
    bx = d["hl"][idx] if idx is not None else d["anchor"]
    x0 = min(b[0] for b in bx); y0 = min(b[1] for b in bx); x1 = max(b[0] + b[2] for b in bx); y1 = max(b[1] + b[3] for b in bx)
    cy = (y0 + y1) / 2
    r0 = (30, min(max(0, cy - 150), H - 300), W - 60, 300); r1 = (50, min(max(0, cy - 105), H - 210), W - 100, 210)
    hls = [(b[0] - 3, b[1] - 3, b[2] + 6, b[3] + 6, t_hl + 0.3 * k) for k, b in enumerate(bx)] if idx is not None else []
    return doc(sc, t0, t1, f"{name}.jpg", r0, r1 if push else r0, hls=hls, cred=NEWSCRED.get(name))

def quote(sc, t0, t1, fn, text, attrib, cx=0.5, cy=0.5, zoom=1.0, size=58):
    """A real still, darkened, with the quote typed on in Courier and its attribution."""
    qid = sc.uid("q")
    ex = (f'<div style="position:absolute;inset:0;background:rgba(5,5,6,.62)"></div>'
          f'<div id="{qid}" class="tx" style="left:200px;top:{430 - size}px;width:1520px;font-family:\'Courier Prime\',monospace;font-weight:700;font-size:{size}px;line-height:1.25;color:{CREAM};white-space:pre-wrap"></div>'
          f'<div class="tx mono" style="left:200px;top:760px;width:1520px;font-size:26px;color:{AMBER}">{esc(attrib)}</div>')
    sid = still(sc, t0, t1, fn, cx, cy, zoom, push=(1.0, 1.03), extra=ex)
    sc.js.append(f'(function(){{var el=document.getElementById("{qid}"),s={json.dumps(text)},o={{n:0}};tl.fromTo(o,{{n:0}},{{n:s.length,duration:{min(t1 - t0 - 0.6, len(text) / 22):.2f},ease:"none",onUpdate:function(){{el.textContent=s.slice(0,Math.round(o.n));}}}},{r(t0 + 0.15)});}})();')
    return sid

def sky(sc, t0, t1, lights=((1180, 330, 18, "#fff3d6"),), grow=1.15, orange=False, quote_txt=None, attrib=None, push=None):
    """Night sky with light points (RECONSTRUCTION)."""
    pts = ""; ids = []
    for k, (x, y, sz, col) in enumerate(lights):
        lid = sc.uid("y"); ids.append(lid)
        glow = "rgba(255,140,40,.75)" if orange else "rgba(255,214,150,.55)"
        pts += f'<div id="{lid}" style="position:absolute;left:{x - sz / 2}px;top:{y - sz / 2}px;width:{sz}px;height:{sz}px;border-radius:50%;background:{col};box-shadow:0 0 {sz * 2}px {sz * 0.8}px {glow}"></div>'
    q = (f'<div class="tx" style="left:160px;top:760px;width:1600px;font-family:\'Courier Prime\',monospace;font-weight:700;font-size:54px;color:{CREAM}">{esc(quote_txt)}</div>'
         f'<div class="tx mono" style="left:160px;top:840px;width:1600px;font-size:24px;color:{AMBER}">{esc(attrib)}</div>') if quote_txt else ""
    wid = sc.uid("sw")
    sid = sc.clip(t0, t1, f'<div id="{wid}" style="position:absolute;inset:0;transform-origin:50% 92%"><div style="position:absolute;inset:-60px;background:radial-gradient(ellipse at 50% 120%,#1b1a24 0%,#07080c 60%,#030305 100%)"></div>{pts}</div>{q}<div class="recon2">RECONSTRUCTION</div>')
    if push:
        sc.js.append(f'tl.fromTo("#{wid}",{{scale:{push[0]}}},{{scale:{push[1]},duration:{r(t1 - t0)},ease:"none"}},{r(t0)});')
    for lid in ids:
        sc.js.append(f'tl.fromTo("#{lid}",{{opacity:0.25,scale:0.6}},{{opacity:1,scale:{grow},duration:{r(t1 - t0)},ease:"sine.inOut"}},{r(t0)});')
    return sid

def clock(sc, t0, t1, name, ms, text, push=(1.0, 1.04)):
    """Archive film with a big Courier time stamp (instead of a card on black)."""
    return film(sc, t0, t1, name, ms, push=push, extra=f'<div class="tx" style="left:120px;top:120px;width:1700px;white-space:nowrap;font-family:\'Courier Prime\',monospace;font-weight:700;font-size:120px;color:{AMBER};text-shadow:0 4px 30px #000">{esc(text)}</div>')

def dc_arc(n=12, r=0.07):
    return [{"lat": 38.895 + r * math.sin(2 * math.pi * k / n) * 0.8, "lon": -77.02 + r * math.cos(2 * math.pi * k / n), "t": 0.15 + 0.08 * k} for k in range(n)]

# ---------------------------------------------------------------- part 2 scenes
def s05(sc):
    l, e, end = sc.l, sc.e, sc.end
    a = l(1) + (end(1) - l(1)) * 0.5
    film(sc, 0, a, "f9_taxi", 0.0, push=(1.0, 1.03))
    sky(sc, a, end(1))
    quote(sc, l(2), end(2), "dca_1941_g.jpg", "“There's one, off to the right...\nand there it goes.”", "CAPITAL AIRLINES PILOT, JULY 20, 1952 · AS REPORTED BY EDWARD RUPPELT", cx=0.5, cy=0.4, zoom=1.2)
    fx(sc, "static", l(2) + 0.2)
    sc.radar(l(3), end(3), blips=[{"lat": 38.90, "lon": -77.0, "t": 0.1, "out": end(3) - l(3) - 0.9}, {"lat": 38.88, "lon": -77.08, "t": 0.1}], miles=12, zoom=(1.0, 1.5), focus=(38.90, -77.0), lock=(38.90, -77.0, 0.6, end(3) - l(3) - 1.0))
    fx(sc, "ping", l(3) + 0.2)
    sky(sc, l(4), end(4), lights=((960, 360, 46, "#ffb35c"),), grow=1.35, orange=True, quote_txt="“a huge fiery-orange sphere”", attrib="ANDREWS AFB TOWER CREW · AS REPORTED BY EDWARD RUPPELT")
    a = l(5) + (end(5) - l(5)) * 0.5
    still(sc, l(5), a, "f94_b_g.jpg", 0.5, 0.5, push=(1.0, 1.05), cred="F-94B, 59th Fighter-Interceptor Squadron, 1952 · U.S. Air Force · Public domain")
    still(sc, a, end(5), "f94_d_g.jpg", 0.5, 0.5, push=(1.06, 1.0), cred="F-94Bs in formation · U.S. Air Force · Public domain")
    fx(sc, "ring", l(5) + 0.4); fx(sc, "ring", l(5) + 1.6); fx(sc, "ring", l(5) + 2.6)
    a = l(6) + (end(6) - l(6)) * 0.45
    still(sc, l(6), a, "f94_c_g.jpg", 0.5, 0.5, push=(1.0, 1.04), cred="F-94B, 61st Fighter-Interceptor Squadron · U.S. Air Force · Public domain", tint="rgba(255,170,90,.14)")
    sc.radar(a, sc.dur, blips=[], miles=20, zoom=(1.3, 1.0), focus=(38.8977, -77.0365), ease="power2.out")
    fx(sc, "jet", l(6))

def s06(sc):
    l, e, end = sc.l, sc.e, sc.end
    a = l(1) + (end(1) - l(1)) * 0.45
    film(sc, 0, a, "f9_apron", 0.0, push=(1.0, 1.04))
    doc(sc, a, end(1), "doc_d1_p1.jpg", (60, 120, 620, 260), (110, 150, 520, 170), hls=[(150, 183, 450, 26, 0.4)], cred="Memorandum for Record, 26 July 1952 · Project Blue Book · National Archives")
    fx(sc, "rustle", a)
    a = l(2) + (end(2) - l(2)) * 0.5
    sc.plate(l(2), a, "ruppelt", side="center", name="CAPT. EDWARD J. RUPPELT", sub="Project Blue Book", era="a", tilt=(3, -3), focus="50% 25%")
    film(sc, a, end(2), "f9_reporters", 0.0, push=(1.0, 1.04))
    film(sc, l(3), end(3), "penn", 0.5, push=(1.0, 1.05))
    clock(sc, l(4), end(4), "pentagon", 2.5, "5:00 P.M.")
    fx(sc, "tick", l(4) + 0.2)
    d = end(5) - l(5); a, b = l(5) + d * 0.28, l(5) + d * 0.75
    still(sc, l(5), a, "ruppelt_g.jpg", 0.5, 0.3, zoom=1.5, push=(1.0, 1.05), cred="Capt. Edward J. Ruppelt · Public domain",
          extra=f'<div class="tx" style="left:120px;top:120px;width:900px;font-family:\'Courier Prime\',monospace;font-weight:700;font-size:120px;color:{AMBER};text-shadow:0 4px 30px #000">5:01 P.M.</div>')
    film(sc, a, b, "penn", 3.0, push=(1.04, 1.0), extra=f'<div class="tx" style="left:160px;top:700px;width:1600px;font-family:\'Courier Prime\',monospace;font-weight:700;font-size:46px;color:{CREAM};text-shadow:0 3px 20px #000">“...if saucers were buzzing Pennsylvania Avenue\nin formation I couldn\'t care less.”</div><div class="tx mono" style="left:160px;top:830px;width:1600px;font-size:24px;color:{AMBER}">EDWARD RUPPELT, THE REPORT ON UNIDENTIFIED FLYING OBJECTS, 1956</div>')
    film(sc, b, sc.dur, "f9_props", 0.0, push=(1.0, 1.04))
    fx(sc, "jet", b + 0.2)

def s07(sc):
    l, e, end = sc.l, sc.e, sc.end
    typecard(sc, 0, end(1), "July 26, 1952 · Saturday night", size=70)
    fx(sc, "tick", 0.2)
    a = l(2) + (end(2) - l(2)) * 0.55
    sc.radar(l(2), a, blips=dc_arc(), miles=12, zoom=(1.6, 1.0), focus=(38.895, -77.02), ease="power2.inOut")
    fx(sc, "ping", l(2) + 0.3)
    news(sc, a, end(2), "news_0728_p20", 1, t_hl=0.3)
    mk = "".join(f'<div style="position:absolute;left:{x}px;top:{y}px;width:14px;height:14px;border-radius:50%;border:3px solid #f3efe6;opacity:.9"></div>' for x, y in ((1010, 420), (1120, 500), (880, 600), (1060, 640), (930, 470)))
    sc.radar(l(3), end(3), blips=dc_arc(), miles=12, zoom=(1.0, 1.5), focus=(38.92, -77.0), extra=f'<div class="tx mono" style="left:1300px;top:130px;width:520px;font-size:24px;color:{CREAM}">PLASTIC MARKERS BESIDE EACH TARGET</div>')
    d = end(4) - l(4); a, b = l(4) + d * 0.33, l(4) + d * 0.7
    still(sc, l(4), a, "dca_atc_1958_g.jpg", 0.25, 0.45, zoom=1.5, push=(1.0, 1.06), cred="Washington National ATC, 1958 · Warren K. Leffler, Library of Congress · Public domain")
    doc(sc, a, b, "doc_d1_p3.jpg", (40, 470, 640, 150), (60, 490, 560, 110), hls=[(108, 510, 480, 24, 0.3), (72, 538, 250, 24, 0.6)], cred="Memorandum for Record, 26 July 1952 · National Archives")
    film(sc, b, end(4), "f9_press", 0.0, push=(1.0, 1.04))
    fx(sc, "shutter", b + 0.3)
    a = l(5) + (end(5) - l(5)) * 0.5
    def nc(xy, mid):
        x1, y1 = xy(*PLACES["NEW CASTLE, DEL."]); x2, y2 = xy(*PLACES["WHITE HOUSE"])
        L = math.hypot(x2 - x1, y2 - y1); ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
        return (f'<div id="{mid}-ln" style="position:absolute;left:{x1:.0f}px;top:{y1:.0f}px;width:{L:.0f}px;height:4px;background:repeating-linear-gradient(90deg,{AMBER} 0 22px,rgba(0,0,0,0) 22px 34px);transform-origin:0 50%;transform:rotate({ang:.1f}deg) scaleX(0)"></div>'
                f'<div class="tx" style="left:{x1 - 60:.0f}px;top:{y1 - 70:.0f}px;width:500px;font-family:\'Courier Prime\',monospace;font-weight:700;font-size:28px;color:{AMBER}">2 × F-94</div>')
    _, xy, mid = vmap(sc, l(5), a, center=(39.28, -76.4), mpp=0.11, labels=("WHITE HOUSE", "NEW CASTLE, DEL.", "ANDREWS AFB"), push=(1.0, 1.0), dx=(-20, 20), extra_fn=nc)
    sc.js.append(f'tl.to("#{mid}-ln",{{scaleX:1,duration:{r(a - l(5) - 0.4)},ease:"power1.inOut"}},{r(l(5) + 0.2)});')
    fx(sc, "jet", l(5) + 0.3)
    news(sc, a, end(5), "news_0728_p20", 2, t_hl=0.3)
    jets = [{"lat": 39.15, "lon": -76.75, "t": 0.0, "to": (38.92, -77.0, 2.2)}, {"lat": 39.17, "lon": -76.70, "t": 0.0, "to": (38.94, -76.98, 2.2)}]
    tg = [dict(b, out=1.4 + 0.12 * k) for k, b in enumerate(dc_arc())]
    sc.radar(l(6), end(6), blips=tg + jets, miles=20, zoom=(1.0, 1.25), focus=(38.93, -76.95), extra=f'<div class="tx mono" style="left:1300px;top:130px;width:520px;font-size:24px;color:{AMBER}">JETS INBOUND FROM THE NORTH-EAST</div>')
    sc.radar(l(7), sc.dur, blips=dc_arc(), miles=12, zoom=(1.0, 1.3), focus=(38.895, -77.02), lock=(38.895 + 0.056, -77.02, 0.5, None))
    fx(sc, "ping", l(7) + 0.2)

def s08(sc):
    l, e, end = sc.l, sc.e, sc.end
    a = l(1) + (end(1) - l(1)) * 0.5
    still(sc, 0, a, "f94_d_g.jpg", 0.5, 0.5, zoom=1.3, push=(1.0, 1.06), dx=(30, -30), cred="F-94B formation · U.S. Air Force · Public domain")
    sc.radar(a, end(1), blips=dc_arc(), miles=12, zoom=(1.2, 1.4), focus=(38.895, -77.02))
    a = l(2) + (end(2) - l(2)) * 0.55
    news(sc, l(2), a, "news_0728_p20", 3, t_hl=0.4)
    still(sc, a, end(2), "f94_night_g.jpg", 0.5, 0.5, push=(1.0, 1.06), cred="F-94B with afterburner, Korea, 1953 · U.S. Air Force · Public domain")
    fx(sc, "jet", a)
    a = l(3) + (end(3) - l(3)) * 0.6
    sky(sc, l(3), a, lights=((420, 300, 14, "#fff3d6"), (1500, 260, 12, "#fff3d6"), (980, 200, 16, "#fff3d6"), (1700, 640, 10, "#fff3d6")), grow=1.2,
        quote_txt="“I saw several bright lights.”", attrib="LT. WILLIAM PATTERSON, TO REPORTERS · AS REPORTED BY EDWARD RUPPELT")
    still(sc, a, end(3), "f94_a_g.jpg", 0.6, 0.5, zoom=1.4, push=(1.0, 1.08), cred="Lockheed F-94 · San Diego Air & Space Museum · Public domain")
    a = l(4) + (end(4) - l(4)) * 0.68
    quote(sc, l(4), a, "dca_atc_1958_g.jpg", "“I see them now and they're all around me.\nWhat should I do?”", "THE RADIO, AS AL CHOP LATER RECALLED IT · NOBODY ANSWERED", cx=0.5, cy=0.45, zoom=1.15, size=54)
    fx(sc, "static", l(4) + 0.6)
    still(sc, a, end(4), "dca_atc_1958_g.jpg", 0.75, 0.6, zoom=2.0, push=(1.0, 1.05), cred="Washington National ATC, 1958 · Warren K. Leffler, Library of Congress · Public domain")
    fx(sc, "silence", a)
    sc.radar(l(5), sc.dur, blips=[], miles=12, zoom=(1.35, 1.0), focus=(38.895, -77.02), ease="power2.out",
             extra='<div class="flood" style="background:linear-gradient(0deg,rgba(255,150,70,.16),rgba(0,0,0,0) 60%)"></div>')

def s08b(sc):
    l, e, end = sc.l, sc.e, sc.end
    def lang(xy, mid):
        x1, y1 = xy(*PLACES["WHITE HOUSE"]); x2, y2 = xy(*PLACES["LANGLEY AFB"])
        L = math.hypot(x2 - x1, y2 - y1); ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
        return (f'<div id="{mid}-ln" style="position:absolute;left:{x1:.0f}px;top:{y1:.0f}px;width:{L:.0f}px;height:3px;background:repeating-linear-gradient(90deg,{CREAM} 0 18px,rgba(0,0,0,0) 18px 30px);transform-origin:0 50%;transform:rotate({ang:.1f}deg) scaleX(0)"></div>'
                f'<div class="tx" style="left:{(x1 + x2) / 2 + 40:.0f}px;top:{(y1 + y2) / 2 - 20:.0f}px;width:400px;font-family:\'Courier Prime\',monospace;font-weight:700;font-size:32px;color:{CREAM}">≈ 130 MILES</div>')
    _, xy, mid = vmap(sc, 0, end(1), center=(38.0, -76.75), mpp=0.16, labels=("WHITE HOUSE", "LANGLEY AFB"), push=(1.0, 1.15), extra_fn=lang)
    sc.js.append(f'tl.to("#{mid}-ln",{{scaleX:1,duration:1.6,ease:"power1.inOut"}},0.3);')
    fx(sc, "ring", 2.0)
    a = l(2) + (end(2) - l(2)) * 0.4
    still(sc, l(2), a, "f94_c_g.jpg", 0.45, 0.5, zoom=1.3, push=(1.0, 1.05), cred="F-94B · U.S. Air Force · Public domain")
    sc.radar(a, end(2), blips=[{"lat": 38.95, "lon": -76.95, "t": 0.1, "to": (38.85, -77.2, 1.6)}], miles=20, labels=("NATIONAL AIRPORT",), zoom=(1.2, 1.45), focus=(38.9, -77.05), lock=(38.95, -76.95, 0.3, 1.1))
    fx(sc, "ping", a + 0.3)
    c = sc.counter(l(3) + 0.3, 0, 2600, 1180, 330, 150, cls="serif a", w=640, align="right", dur=1.4)
    sc.radar(l(3), sc.dur, blips=[{"lat": 38.9, "lon": -77.1, "t": 0.2, "to": (38.8, -76.9, 1.2)}], miles=20, labels=(), zoom=(1.0, 1.2), focus=(38.85, -77.0),
             extra=f'{c}<div class="tx mono" style="left:1180px;top:500px;width:640px;text-align:right;font-size:30px;color:{CREAM}">MPH · LANGLEY, VIRGINIA</div><div class="tx mono" style="left:1180px;top:545px;width:640px;text-align:right;font-size:22px;color:rgba(243,239,230,.6)">RADAR ESTIMATE IN THE RELEASED FILE</div>')

def s09(sc):
    l, e, end = sc.l, sc.e, sc.end
    typecard(sc, 0, end(1), "July 28, 1952 · 10:00 a.m.", size=70)
    fx(sc, "ring", 0.6); fx(sc, "ring", 1.8)
    a = l(2) + (end(2) - l(2)) * 0.4
    film(sc, l(2), a, "truman", 0.0, push=(1.0, 1.04))
    doc(sc, a, end(2), "doc_d1_p4.jpg", (40, 150, 660, 130), (60, 170, 600, 90), hls=[(70, 188, 640, 26, 0.3), (70, 216, 470, 26, 0.7)], cred="Memorandum for Record, 26 July 1952 (item 7) · National Archives")
    a = l(3) + (end(3) - l(3)) * 0.42
    still(sc, l(3), a, "ruppelt_g.jpg", 0.5, 0.32, zoom=1.4, push=(1.06, 1.0), cred="Capt. Edward J. Ruppelt · Public domain")
    news(sc, a, sc.dur, "news_0728_p20", 4, t_hl=0.35)

# ---------------------------------------------------------------- part 3 scenes
BITES = ROOT / "assets/audio/bites"
REC = "U.S. AIR FORCE RECORDING"
def bite(sc, t0, t1, i, l1, l2, under):
    """A real 1952 voice: the picture underneath (list of callables), amber waveform strip bottom third, lower-third. No SFX here."""
    _, wid = wave(sc, t0, t1, VO / f"{sc.id}_{i:02d}.wav", y=735, h=90, x=1080, w=740)
    wave_sync(sc, wid, sc.l(i), sc.e(i) - sc.l(i), x=1080, w=740)
    lower(sc, t0 + 0.2, t1, l1, l2)

def quote_film(sc, t0, t1, name, ms, text, attrib, size=54, top=380):
    """Archive film, darkened, with a quote typed on in Courier and its attribution."""
    qid = sc.uid("q")
    ex = (f'<div style="position:absolute;inset:0;background:rgba(5,5,6,.6)"></div>'
          f'<div id="{qid}" class="tx" style="left:200px;top:{top}px;width:1520px;font-family:\'Courier Prime\',monospace;font-weight:700;font-size:{size}px;line-height:1.25;color:{CREAM};white-space:pre-wrap"></div>'
          f'<div class="tx mono" style="left:200px;top:{top + 330}px;width:1520px;font-size:26px;color:{AMBER}">{esc(attrib)}</div>')
    sid = film(sc, t0, t1, name, ms, push=(1.0, 1.03), extra=ex)
    sc.js.append(f'(function(){{var el=document.getElementById("{qid}"),s={json.dumps(text)},o={{n:0}};tl.fromTo(o,{{n:0}},{{n:s.length,duration:{min(t1 - t0 - 0.6, len(text) / 22):.2f},ease:"none",onUpdate:function(){{el.textContent=s.slice(0,Math.round(o.n));}}}},{r(t0 + 0.15)});}})();')
    return sid

def inversion(sc, t0, t1):
    """Diagram: warm air over cool air bends the radar beam back to the ground (labelled DIAGRAM)."""
    did = sc.uid("g")
    svg = (f'<svg style="position:absolute;left:0;top:0" width="1920" height="1080">'
           f'<rect x="0" y="250" width="1920" height="260" fill="rgba(230,169,78,.16)"/>'
           f'<rect x="0" y="510" width="1920" height="380" fill="rgba(143,179,217,.12)"/>'
           f'<line x1="0" y1="890" x2="1920" y2="890" stroke="rgba(243,239,230,.5)" stroke-width="3"/>'
           f'<path id="{did}-b" d="M 300 860 C 700 600, 1050 470, 1300 560 S 1620 820, 1700 890" fill="none" stroke="#39FF7A" stroke-width="6" stroke-linecap="round" stroke-dasharray="1700" stroke-dashoffset="1700"/>'
           f'<path d="M 270 890 L 300 846 L 330 890 Z" fill="{CREAM}"/>'
           f'<circle id="{did}-p" cx="1700" cy="884" r="16" fill="#eaffef" opacity="0"/></svg>')
    lab = (f'<div class="tx mono" style="left:120px;top:290px;width:800px;font-size:34px;color:{AMBER}">WARM AIR</div>'
           f'<div class="tx mono" style="left:120px;top:560px;width:800px;font-size:34px;color:{STEEL}">COOL AIR</div>'
           f'<div class="tx mono" style="left:200px;top:910px;width:600px;font-size:22px;color:rgba(243,239,230,.7)">RADAR</div>'
           f'<div class="tx mono" style="left:1520px;top:910px;width:400px;font-size:22px;color:rgba(243,239,230,.7)">GROUND</div>'
           f'<div class="recon2">DIAGRAM</div>')
    sid = sc.clip(t0, t1, f'<div style="position:absolute;inset:0;background:#0b0c0f"></div>{svg}{lab}')
    sc.js.append(f'tl.to("#{did}-b",{{strokeDashoffset:0,duration:{r(min(2.6, t1 - t0 - 0.8))},ease:"power1.inOut"}},{r(t0 + 0.3)});')
    sc.js.append(f'tl.to("#{did}-p",{{opacity:1,duration:0.3}},{r(t0 + min(2.9, t1 - t0 - 0.5))});')
    return sid

def calendar(sc, t0, t1):
    """July 1952 (Tue 1 July). Every night shaded: Ruppelt, an inversion almost every summer night. Green blips on the nights he lists radar targets."""
    blips = {19, 23, 26, 27, 29}
    cells = ""
    for d in range(1, 32):
        k = d + 1  # 1 July 1952 was a Tuesday (column 2 of a Sunday-first week)
        x = 300 + (k % 7) * 190; y = 260 + (k // 7) * 120
        cid = f"{sc.id}-cal{d}"
        cells += (f'<div style="position:absolute;left:{x}px;top:{y}px;width:176px;height:106px;border:1px solid rgba(243,239,230,.18);background:rgba(230,169,78,.10)"></div>'
                  f'<div class="tx mono" style="left:{x + 10}px;top:{y + 8}px;width:60px;font-size:24px;color:{CREAM}">{d}</div>')
        if d in blips:
            cells += f'<div id="{cid}" style="position:absolute;left:{x + 120}px;top:{y + 52}px;opacity:0">{blip(0, 0, 44)}</div>'
            sc.js.append(f'tl.to("#{cid}",{{opacity:1,duration:0.25}},{r(t0 + 1.3 + 0.25 * sorted(blips).index(d))});')
    head = "".join(f'<div class="tx mono" style="left:{300 + i * 190 + 10}px;top:220px;width:170px;font-size:20px;color:rgba(243,239,230,.55)">{w}</div>' for i, w in enumerate(("SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT")))
    leg = (f'<div class="tx mono" style="left:300px;top:110px;width:1400px;font-size:44px;color:{CREAM}">JULY 1952</div>'
           f'<div class="tx mono" style="left:300px;top:930px;width:1400px;font-size:22px;color:{AMBER}">SHADED: AN INVERSION ALMOST EVERY NIGHT · GREEN: NIGHTS WITH TARGETS OVER WASHINGTON</div>'
           f'<div class="tx mono" style="left:300px;top:968px;width:1400px;font-size:18px;color:rgba(243,239,230,.6)">AFTER EDWARD RUPPELT, THE REPORT ON UNIDENTIFIED FLYING OBJECTS, 1956</div>')
    gid = sc.uid("cal")
    sid = sc.clip(t0, t1, f'<div style="position:absolute;inset:0;background:#0d0c0a"></div><div id="{gid}" style="position:absolute;inset:0">{head}{cells}{leg}</div>')
    sc.js.append(f'tl.fromTo("#{gid}",{{scale:1.0}},{{scale:1.04,duration:{r(t1 - t0 + 0.15)},ease:"sine.inOut"}},{r(t0)});')
    return sid

def memo2026(sc, t0, t1, rows, hi):
    """2026: what the release says, set as a plain file card (steel on night), the quoted words in amber."""
    fid = sc.uid("m")
    body = "".join(f'<div id="{fid}-r{k}" style="font-size:40px;line-height:1.35;color:{AMBER if k == hi else STEEL};margin-bottom:22px;opacity:0">{esc(t)}</div>' for k, t in enumerate(rows))
    inner = (f'<div style="position:absolute;inset:0;background:{NIGHT}"></div>'
             f'<div class="tx mono" style="left:260px;top:150px;width:1400px;font-size:24px;color:rgba(143,179,217,.7)">RELEASE 09 · 2026 · AS REPORTED</div>'
             f'<div id="{fid}" class="mono" style="position:absolute;left:260px;top:240px;width:1400px">{body}</div>')
    sid = sc.clip(t0, t1, inner)
    for k in range(len(rows)):
        sc.js.append(f'tl.to("#{fid}-r{k}",{{opacity:1,duration:0.3}},{r(t0 + 0.2 + k * (t1 - t0 - 0.8) / len(rows))});')
    sc.js.append(f'tl.fromTo("#{fid}",{{y:10}},{{y:-10,duration:{r(t1 - t0)},ease:"sine.inOut"}},{r(t0)});')
    return sid

def s10(sc):
    l, e, end = sc.l, sc.e, sc.end
    a = l(1) + (end(1) - l(1)) * 0.5
    clock(sc, 0, a, "pentagon", 0.0, "JULY 29 · 4:00 P.M.", push=(1.0, 1.04))
    sc.over(0.3, a, f'<div class="tx mono" style="left:120px;top:270px;width:900px;font-size:30px;color:{CREAM};text-shadow:0 3px 18px #000">ROOM 3E-869, THE PENTAGON</div>')
    fx(sc, "tick", 0.3)
    film(sc, a, end(1), "aerial", 0.0, push=(1.0, 1.04))
    a = l(2) + (end(2) - l(2)) * 0.5
    still(sc, l(2), a, "samford_portrait_g.jpg", 0.5, 0.33, push=(1.0, 1.05), cred="H. A. Skelton, U.S. Air Force · Public domain")
    fx(sc, "shutter", l(2) + 0.3); fx(sc, "shutter", l(2) + 0.7)
    film(sc, a, end(2), "studio", 0.0, push=(1.0, 1.03))
    fx(sc, "hiss", end(2) - 0.6)
    # B2: the inversion answer, real voice (speaker not confirmed on the tape: no name)
    a = l(3) + (end(3) - l(3)) * 0.52
    news(sc, end(2), a, "news_0729_p1", None)
    sc.over(end(2) + 0.2, a, f'<div class="tx mono" style="left:96px;top:930px;width:auto;font-size:24px;color:{CREAM};padding:10px 16px;border-left:6px solid {AMBER};background:rgba(8,9,12,.72);display:inline-block">EVENING STAR, WASHINGTON · JULY 29, 1952</div>')
    film(sc, a, end(3), "balloon", 0.0, push=(1.04, 1.0))
    bite(sc, end(2), end(3), 3, "Pentagon press conference · July 29, 1952", "Answer on radar and temperature inversions · U.S. Air Force recording", None)
    inversion(sc, l(4), end(4))
    # the headline: Ruppelt's words for it, then the real Evening Star line
    a = l(5) + (end(5) - l(5)) * 0.42
    quote_film(sc, l(5), a, "wxmap", 0.5, "“AIR FORCE DEBUNKS SAUCERS\nAS JUST NATURAL PHENOMENA”", "THE HEADLINES, AS EDWARD RUPPELT RECALLED THEM", size=56)
    news(sc, a, end(5), "news_0730_p1", 0, t_hl=0.25)
    sc.over(a + 0.2, end(5), f'<div class="tx mono" style="left:96px;top:930px;width:auto;font-size:24px;color:{CREAM};padding:10px 16px;border-left:6px solid {AMBER};background:rgba(8,9,12,.72);display:inline-block">EVENING STAR, WASHINGTON · JULY 30, 1952 · FRONT PAGE</div>')
    fx(sc, "page", a)
    # B3: Ramey on scrambles
    a = l(6) + (end(6) - l(6)) * 0.5
    still(sc, end(5), a, "f94_d_g.jpg", 0.5, 0.5, push=(1.0, 1.05), cred="F-94Bs in formation · U.S. Air Force · Public domain")
    still(sc, a, end(6), "f94_b_g.jpg", 0.5, 0.5, push=(1.0, 1.05), cred="F-94B, 59th Fighter-Interceptor Squadron, 1952 · U.S. Air Force · Public domain")
    bite(sc, end(5), end(6), 6, "Maj. Gen. Roger M. Ramey · Director of Operations, U.S. Air Force", "Pentagon press conference · July 29, 1952 · U.S. Air Force recording", None)
    film(sc, l(7), end(7), "f1_wide", 4.0, push=(1.0, 1.04))  # from reel 0:20: the reel's own model-disc shot (0:13-0:18) is left out
    # F1: Samford on camera, his own sound, picture in sync with the voice
    ms8 = 118.12 - 104.0
    film(sc, end(7), end(8), "f1_close", ms8 - (l(8) - end(7)), push=(1.0, 1.03))
    lower(sc, end(7) + 0.2, end(8), "Maj. Gen. John A. Samford · Director of Intelligence", "Air Force film · July 31, 1952 · National Archives")
    ms9 = 201.36 - 176.0
    film(sc, end(8), end(9), "f1_wide2", ms9 - (l(9) - end(8)), push=(1.0, 1.05))
    sc.over(l(9) + 0.3, end(9), f'<div class="tx" style="left:200px;top:870px;width:1520px;text-align:center;font-family:\'Courier Prime\',monospace;font-weight:700;font-size:38px;color:{CREAM};text-shadow:0 3px 16px #000">“...in no way connected with any secret development<br>by any department of the United States.”</div>')
    film(sc, end(9), sc.dur, "f1_keyhoe", 2.0, push=(1.0, 1.05))
    lower(sc, l(10) + (end(10) - l(10)) * 0.35, sc.dur, "Donald Keyhoe · author", "His claim, on the record · same Air Force reel, July 31, 1952")

def s11(sc):
    l, e, end = sc.l, sc.e, sc.end
    doc(sc, 0, end(1), "doc_d1_p1.jpg", (40, 20, 660, 420), (80, 40, 560, 300), cred="Memorandum for Record, 26 July 1952 · Project Blue Book · National Archives")
    fx(sc, "page", 0.1); fx(sc, "silence", 0.2)
    a = l(2) + (end(2) - l(2)) * 0.45
    still(sc, l(2), a, "ruppelt_g.jpg", 0.5, 0.3, zoom=1.3, push=(1.0, 1.05), cred="Capt. Edward J. Ruppelt · Public domain")
    quote(sc, a, end(2), "dca_atc_1958_g.jpg", "“...today the twin sightings\nare still carried as unknowns.”", "EDWARD RUPPELT, THE REPORT ON UNIDENTIFIED FLYING OBJECTS, 1956", cx=0.5, cy=0.45, zoom=1.2)
    fx(sc, "key", a + 0.15)
    sky(sc, l(3), end(3), lights=((960, 330, 22, "#fff3d6"),), grow=1.1, push=(1.0, 1.22), quote_txt="“...merely a star.”", attrib="ANDREWS TOWER CREW, LATER · AS REPORTED BY EDWARD RUPPELT")
    a = l(4) + (end(4) - l(4)) * 0.4
    film(sc, l(4), a, "potomac", 0.0, push=(1.0, 1.04))
    quote_film(sc, a, end(4), "potomac", 4.0, "“...the Wilson Lines moonlight\nsteamboat trip to Mount Vernon.”", "AN AIRLINE PILOT, AS QUOTED BY EDWARD RUPPELT")
    quote(sc, l(5), end(5), "dca_atc_1958_g.jpg", "“...they weren't convinced the UFO's\npicked up on radars were weather targets.”", "EDWARD RUPPELT, ON LT. HOLCOMB AND MAJ. DEWEY FOURNET", cx=0.3, cy=0.5, zoom=1.5, size=50)
    calendar(sc, l(6), end(6))
    card(sc, l(7), sc.dur, "Still unknowns.", sub="Edward Ruppelt, The Report on Unidentified Flying Objects, 1956")

def s12(sc):
    l, e, end = sc.l, sc.e, sc.end
    film(sc, 0, end(1), "aerial", 3.0, push=(1.06, 1.0))
    a = l(2) + (end(2) - l(2)) * 0.35
    film(sc, l(2), a, "teletype", 0.5, push=(1.0, 1.05))
    fx(sc, "key", l(2) + 0.2)
    quote_film(sc, a, end(2), "studio", 4.0, "“...the panel recommended that\nthe National Security Council\ndebunk UFO reports...”", "GERALD K. HAINES, CIA'S ROLE IN THE STUDY OF UFOS, 1947-90 (CIA, 1997)", size=52, top=330)
    # 1969 on its own: a neutral 1947 Washington wide shot, darkened; the 1952 memo stays only where the narration is about 1952
    film(sc, l(3), sc.dur, "dc_wide", 0.0, push=(1.0, 1.05),
         extra=f'<div style="position:absolute;inset:0;background:rgba(5,5,6,.62)"></div><div class="tx" style="left:120px;top:120px;width:1700px;white-space:nowrap;font-family:\'Courier Prime\',monospace;font-weight:700;font-size:110px;color:{AMBER};text-shadow:0 4px 30px #000">DEC. 17, 1969</div><div class="tx mono" style="left:124px;top:260px;width:1200px;font-size:30px;color:{CREAM}">PROJECT BLUE BOOK CLOSES</div>')
    fx(sc, "hit", l(3) + 0.1)

def s13(sc):
    l, e, end = sc.l, sc.e, sc.end
    filelist(sc, 0, end(1), ["DOW-UAP-PR171  ·  GENERAL SAMFORD PRESS CONFERENCE, PART 1", "DOW-UAP-PR172  ·  GENERAL SAMFORD PRESS CONFERENCE, PART 2",
                             "DOW-UAP-PR173  ·  GENERAL SAMFORD PRESS CONFERENCE, PART 3", "DOW-UAP-PR160  ·  PRESENTATION BY CAPT. EDWARD J. RUPPELT, 1952",
                             "DOW-UAP-PR159  ·  HISTORICAL FILM OF REPORTED UFOS, UTAH, 1952", "DOW-UAP-D214", "DOW-UAP-D215", "DOW-UAP-D265", "DOW-UAP-D267", "RELEASE 09 · ONLINE"], head="DEPARTMENT OF WAR · UAP RECORDS · PUBLIC")
    fx(sc, "burn", 0.0); fx(sc, "key", 0.4)
    # split: 1952 headline (amber) / 2026 word (steel)
    sid = sc.uid("sp")
    d = json.load(open(ROOT / "build/news/news_0730_p1.json")); W, H = d["size"]
    sc.clip(l(2), end(2), f'<div style="position:absolute;left:0;top:0;width:960px;height:1080px;background:#0d0c0a;overflow:hidden"><img id="{sid}" src="assets/img/news_0730_p1.jpg" style="position:absolute;left:{480 - W * 0.6:.0f}px;top:{540 - H * 0.62:.0f}px;width:{W * 1.2:.0f}px;height:{H * 1.2:.0f}px;filter:sepia(.25) contrast(1.05)"></div>'
            f'<div class="tx mono" style="left:60px;top:960px;width:860px;font-size:22px;color:{AMBER}">1952 · EVENING STAR</div>'
            f'<div style="position:absolute;left:960px;top:0;width:960px;height:1080px;background:{NIGHT}"></div>'
            f'<div class="tx" style="left:1040px;top:470px;width:820px;font-family:\'Playfair Display\',serif;font-weight:700;font-size:96px;color:{STEEL}">Unresolved.</div>'
            f'<div class="tx mono" style="left:1040px;top:960px;width:820px;font-size:22px;color:{STEEL}">2026 · THE RELEASED FILES</div>'
            f'<div style="position:absolute;left:958px;top:0;width:4px;height:1080px;background:rgba(243,239,230,.4)"></div>')
    sc.js.append(f'tl.fromTo("#{sid}",{{x:-14}},{{x:14,duration:{r(end(2) - l(2))},ease:"sine.inOut"}},{r(l(2))});')
    memo2026(sc, l(3), end(3), ["A 2026 MEMO", "TWO FEDERAL WORKERS · AN INVESTIGATION WITH THE FBI", "A SMOKE-LIKE OBJECT NEAR A SENSITIVE SITE", "“WARRANTS FURTHER INVESTIGATION”"], hi=3)
    quote_film(sc, l(4), end(4), "coldwar", 0.5, "“Why not make our potential enemy\ngenuinely worried?”", "A 1952 ADVISER, AS REPORTED BY CBS NEWS · THE IDEA WAS TURNED DOWN")
    # the ending, cut on the narrator's sentences (word times from the line itself)
    t5 = l(5); w = lambda x: t5 + x
    film(sc, t5, w(3.6), "f1_wide", 6.0, push=(1.0, 1.04))
    filelist(sc, w(3.6), w(7.3), ["DOW-UAP-PR171", "DOW-UAP-PR172", "DOW-UAP-PR173", "DOW-UAP-D214", "DOW-UAP-D215", "DOW-UAP-D265", "DOW-UAP-D267"], head="2026 · THE FILE")
    still(sc, w(7.3), w(9.4), "dca_atc_1958_g.jpg", 0.5, 0.5, zoom=1.0, push=(1.0, 1.06), cred="Washington National ATC, 1958 · Warren K. Leffler, Library of Congress · Public domain", tint="rgba(5,5,6,.35)")
    sc.radar(w(9.4), w(12.85), blips=[{"lat": 38.899, "lon": -77.03, "t": 0.3}], miles=8, labels=("WHITE HOUSE", "CAPITOL"), zoom=(1.0, 1.12), focus=(38.899, -77.03), period=6.0)
    fx(sc, "ping", w(9.7))
    card(sc, w(12.85), sc.dur, "You can read the record yourself.", size=86, sub="war.gov/UFO")

def s14(sc):
    l, e, end = sc.l, sc.e, sc.end
    t0 = e(1) + 0.4
    still(sc, 0, t0, "f94_a_g.jpg", 0.5, 0.5, push=(1.0, 1.05), cred="Lockheed F-94 · San Diego Air & Space Museum · Public domain")
    # end screen: left two-thirds clear for YouTube elements; a dim F-94 on the right third; subscribe pill in the last 2.3 s
    pid = sc.uid("pill"); iid = sc.uid("es")
    sc.clip(t0, sc.dur, f'<div style="position:absolute;inset:0;background:#08090c"></div>'
            f'<div style="position:absolute;left:1280px;top:0;width:640px;height:1080px;overflow:hidden;opacity:.3"><img id="{iid}" src="assets/img/f94_night_g.jpg" style="position:absolute;left:-300px;top:0;width:1300px;height:1080px;object-fit:cover"></div>'
            f'<div id="{pid}" class="tx mono" style="left:1420px;top:930px;width:auto;font-size:30px;color:#14110c;background:{AMBER};padding:14px 30px;border-radius:40px;opacity:0;box-shadow:0 0 0 3px {CREAM}">SUBSCRIBE</div>')
    sc.js.append(f'tl.fromTo("#{iid}",{{scale:1.0}},{{scale:1.06,duration:{r(sc.dur - t0)},ease:"none"}},{r(t0)});')
    sc.js.append(f'tl.fromTo("#{pid}",{{opacity:0,scale:0.85}},{{opacity:1,scale:1,duration:0.3,ease:"back.out(2)"}},{r(l(2))});')
    fx(sc, "click", l(2) + 0.25)

# s01 is amber (1952) in the plan, s02 steel (2026), s03/s04 amber
SCENES = {"s01": ("a", s01), "s02": ("c", s02), "s03": ("a", s03), "s04": ("a", s04), "s05": ("a", s05), "s06": ("a", s06), "s07": ("a", s07), "s08": ("a", s08), "s08b": ("a", s08b), "s09": ("a", s09),
          "s10": ("a", s10), "s11": ("a", s11), "s12": ("a", s12), "s13": ("c", s13), "s14": ("a", s14)}
SFX = {k: (lambda sc, k=k: [ev for ev in FX.get(k, [])]) for k in SCENES}
