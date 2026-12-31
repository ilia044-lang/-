"""2026 Year in Review long video, 16:9 1920x1080. Usage:
  python3 render_lf.py all | scene <k> | preview <g> out.png | cuts
"""
import os, sys, json, math, datetime
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from engine import *

TL = json.load(open(os.path.join(HERE, "timeline.json")))
HIST = json.load(open(os.path.join(HERE, "..", "hist.json")))
SRC = os.path.join(HERE, "src"); RAW = os.path.join(HERE, "raw")
LOGOS = os.path.join(HERE, "logos"); IMG = "/tmp/claude-0/s/007244205771/scratchpad/img/raw"; AIRAW = "/tmp/claude-0/s/007244205771/scratchpad/ai/raw"; PH26 = "/tmp/claude-0/s/007244205771/scratchpad/mw26/ph"; MED = os.path.join(HERE, "..", "media")
OHLC = {}

# ---------------- timeline ----------------
from lines import CHAPTERS
LEAD = 0.15; TURN = 3
LEADX = {k: 1.9 for k in CHAPTERS}
TIGHT = {1, 2}                      # hook montage: tighter cut timing
HARD = set()                           # no hard cuts / white flashes (Ilia: jumps between screens are annoying)
COVER = 1.8                            # thumbnail shown as the first 1.8 s (Ilia can't upload a custom thumbnail)
def build_cuts():
    cuts = [COVER]; starts = []
    for i, ln in enumerate(TL["lines"]):
        s = cuts[-1] + (0.3 if i == 0 else LEADX.get(i, LEAD)); starts.append(s); e = s + ln["dur"]
        pad = 1.1 if i == TURN - 1 else (0.12 if i + 1 in TIGHT else 0.3)
        grid = 0.25 if i + 1 in TIGHT else 0.5
        cuts.append(math.ceil((e + pad) / grid) * grid)
    cuts[-1] += 2.0
    return cuts, starts
CUTS, STARTS = build_cuts(); END = CUTS[-1]
def cap(i, k): c = TL["lines"][i]["caps"][k]; return STARTS[i] + c["a"], STARTS[i] + c["b"]
def S0(i): return CUTS[i]
def S1(i): return CUTS[i + 1]
def at_frac(i, frac): return STARTS[i] + TL["lines"][i]["dur"] * frac
def at_word(i, word):
    txt = TL["lines"][i]["text"]; j = txt.find(word)
    if j < 0: print("AT_WORD MISS", i, word, file=sys.stderr)
    return at_frac(i, max(0, j) / len(txt))

_c = {}
# ---------------- photos ----------------
def _p(n): return os.path.join(IMG, n)
PH = {"nyse": (_p("nyse.jpg"), "NYSE: Jeffrey Zeldman · CC BY 2.0"), "wallst": (_p("wallst.jpg"), "Wall St: Ajay Suresh · CC BY 4.0"),
      "nasdaq": (_p("nasdaq.jpg"), "Nasdaq Tower: Nielsoncaetanosalmeron · CC BY 4.0"), "eccles": (_p("eccles.jpg"), "Federal Reserve: Public domain"),
      "boe": (_p("boe.jpg"), "Bank of England: acediscovery · CC BY 4.0"), "boj": (_p("boj.jpg"), "Bank of Japan: Wiiii · CC BY-SA 3.0"),
      "capitol": (_p("capitol.jpg"), "US Capitol: Martin Falbisoner · CC BY-SA 3.0"), "nvda": (_p("nvda.jpg"), "Nvidia HQ: Coolcaesar · CC BY-SA 4.0"),
      "micron": (_p("micron.png"), "Micron: Malaysia Skyline · CC BY 4.0"), "oraclehq": (os.path.join(AIRAW, "oraclehq.jpg"), "Oracle HQ: Håkan Dahlström · CC BY 2.0"),
      "tree": (_p("tree.jpg"), "Rockefeller Center tree: Praneeth Thalla · CC BY-SA 4.0"), "market": (_p("market.jpg"), "Supermarket: NYC Guru · CC BY-SA 4.0"),
      "times": (_p("times.jpg"), "Times Square: Terabass · CC BY-SA 3.0"), "dc": (_p("dc.jpg"), "Utah Data Center: Swilsonmc · CC BY-SA 3.0"),
      "rig": (_p("rig.jpg"), "Oil platform: Peter Bond · CC BY-SA 2.0"),
      "g20": (os.path.join(PH26, "g20_family.jpg"), "G20 Miami, Dec 14, 2026: The White House · Public domain"),
      "g20p": (os.path.join(PH26, "g20_presser.jpg"), "G20 Miami, Dec 15, 2026: The White House · Public domain"),
      "trump": (os.path.join(PH26, "trump.jpg"), "Donald Trump: Daniel Torok, The White House · Public domain"),
      "xi": (os.path.join(PH26, "xi.jpg"), "Xi Jinping: Daniel Torok/The White House · Public domain"),
      "hormuz": (_p("hormuz.jpg"), "Strait of Hormuz: NASA · Public domain"), "tanker": (_p("tanker.jpg"), "Oil tanker: Wikimedia Commons · Public domain"),
      "huangp": (os.path.join(AIRAW, "huang.jpg"), "Jensen Huang: Anderseidesvik · CC BY-SA 4.0"), "nvcampus": (os.path.join(AIRAW, "nvcampus.jpg"), "Nvidia campus: Coolcaesar · CC BY-SA 4.0"),
      "refinery": (os.path.join(MED, "refinery_night.jpg"), "Preemraff refinery: W.carter · CC0"), "pumpjack": (os.path.join(MED, "pumpjack_permian.jpg"), "Permian pumpjack: Quintin Soloviev · CC BY 4.0"),
      "warsh3": (os.path.join(MED, "warsh_sworn3.jpg"), "Warsh sworn in, May 22, 2026: The White House · Public domain"), "warsh5": (os.path.join(MED, "warsh_sworn5.jpg"), "Warsh sworn in, May 22, 2026: The White House · Public domain"),
      "f35": (os.path.join(MED, "f35.jpg"), "F-35A: U.S. Air Force · Public domain"), "hormuz2": (os.path.join(MED, "hormuz_modis.jpg"), "Strait of Hormuz: NASA GSFC (MODIS) · Public domain"),
      "eccles3": (os.path.join(MED, "eccles2026.jpg"), "Eccles Building, June 2026: G. Edward Johnson · CC BY 4.0"), "refinery2": (os.path.join(MED, "refinery_fog.jpg"), "Preemraff refinery: W.carter · CC0"), "pumpjack2": (os.path.join(MED, "pumpjack_brunei.jpg"), "Pumpjack: DeltaSquad833 · CC BY-SA 4.0"),
      "epic_kc135": (os.path.join(MED, "epic_kc135.jpg"), "KC-135 refuels B-52H, Operation Epic Fury: U.S. Air Force · Public domain"), "epic_lincoln": (os.path.join(MED, "epic_lincoln.jpg"), "USS Abraham Lincoln, Operation Epic Fury: NAVCENT · Public domain"), "nyse_floor": (os.path.join(MED, "nyse_floor.jpg"), "NYSE floor: UKinUSA · CC BY-SA 2.0"), "nyse_floor2": (os.path.join(MED, "nyse_floor2.jpg"), "NYSE floor: UKinUSA · CC BY-SA 2.0"), "moderna_hq": (os.path.join(MED, "moderna_hq.jpg"), "Moderna HQ: Ajay Suresh · CC BY 4.0"), "tanker2": (os.path.join(MED, "tanker2.jpg"), "Oil tanker: Jon DiNisio · CC BY-SA 4.0"), "hormuz_navy": (os.path.join(MED, "hormuz_navy.jpg"), "Strait of Hormuz: U.S. Navy/Elliot Schaudt · Public domain"), "carrier_hormuz": (os.path.join(MED, "carrier_hormuz.jpg"), "Strait of Hormuz: U.S. Navy/Janae Chambers · Public domain"), "treasury": (os.path.join(MED, "treasury.jpg"), "U.S. Treasury: Olivier Duquesne · CC BY-SA 2.0"), "datacenter": (os.path.join(MED, "datacenter.jpg"), "Data center: Unnerving duck · CC BY-SA 4.0"), "oracle_site": (os.path.join(MED, "oracle_site.jpg"), "Oracle facility: M.O. Stevens · CC BY-SA 3.0"), 
      "eccles2": (os.path.join(MED, "eccles_pd.jpg"), "Eccles Building: Federal Reserve · Public domain")}
def ph_ok(k): return k in PH and os.path.exists(PH[k][0])
def ph_or(*keys):
    for k in keys:
        if ph_ok(k): return k
    return "nyse"
CRED = {"huang": "Jensen Huang: Anderseidesvik · CC BY-SA 4.0", "lutnick": "Howard Lutnick: Daniel Torok, The White House · Public domain",
        "warsh": "Kevin Warsh: Federal Reserve · Public domain", "dario": "Dario Amodei: TechCrunch · CC BY 2.0"}
def photo(key):
    k = ("ph", key)
    if k not in _c: _c[k] = ImageOps.exif_transpose(Image.open(PH[key][0])).convert("RGB")
    return _c[k]
def cover_fit(im, w, h, fx=0.5, fy=0.5):
    s = max(w / im.width, h / im.height); im2 = im.resize((max(w, int(im.width * s + 0.5)), max(h, int(im.height * s + 0.5))), Image.LANCZOS)
    x = int((im2.width - w) * fx); y = int((im2.height - h) * fy)
    return im2.crop((x, y, x + w, y + h))
@functools.lru_cache(None)
def hgrad(x0, x1, a0, a1, col=(4, 7, 14)):
    a = np.clip((np.arange(W) - x0) / max(1, x1 - x0), 0, 1); a = (a0 + (a1 - a0) * a) * 255
    im = Image.new("RGBA", (W, H), col + (0,)); im.putalpha(Image.fromarray(np.repeat(a[None, :], H, 0).astype(np.uint8)))
    return im
def photo_bg(key, g, t0, t1, dark=0.55, fx=0.5, fy=0.5, tint=(8, 12, 26), z=(1.0, 1.08), blur=0, left=True):
    k = ("bg", key, dark, fx, fy, tint, blur)
    if k not in _c:
        big = cover_fit(photo(key), int(W * 1.1), int(H * 1.1), fx, fy)
        big = ImageEnhance.Color(big).enhance(0.85)
        if blur: big = big.filter(ImageFilter.GaussianBlur(blur))
        _c[k] = Image.blend(big, Image.new("RGB", big.size, tint), dark)
    big = _c[k]; p = clamp((g - t0) / max(0.1, t1 - t0))
    zz = lerp(z[0], z[1], eio(p)); cx, cy = big.width / 2, big.height / 2
    box = (cx - W / (2 * zz), cy - H / (2 * zz), cx + W / (2 * zz), cy + H / (2 * zz))
    im = big.resize((W, H), Image.BILINEAR, box=box).convert("RGBA")
    im.alpha_composite(grad_mask(0, 180, 0.0, 0.6, top=True)); im.alpha_composite(grad_mask(640, 1080, 0.0, 0.8))
    if left: im.alpha_composite(hgrad(0, 1100, 0.7, 0.0))
    return im.convert("RGB")
def navy(g):
    base = bg_navy().copy()
    return base
def rim_paste(base, im, xy, col=HONEY, a=1.0):
    al = im.getchannel("A"); rim = Image.new("RGBA", im.size, col + (0,))
    rim.putalpha(al.filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * 0.8 * a)))
    alpha_paste(base, rim, xy); alpha_paste(base, im, xy, a)
def cutout(name, h, fade=220, lfade=0):
    k = ("cut", name, h, lfade)
    if k not in _c:
        im = Image.open(os.path.join(SRC, name + "_cut.png")).convert("RGBA"); im = im.crop(im.getbbox())
        im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
        if fade:
            a = np.asarray(im.getchannel("A"), np.float32); fd = np.clip((h - np.arange(h)) / float(fade), 0, 1)[:, None]
            if lfade: fd = fd * np.clip(np.arange(im.width) / float(lfade), 0, 1)[None, :]
            im.putalpha(Image.fromarray((a * fd).astype(np.uint8)))
        _c[k] = im
    return _c[k]
def logo(sym, s=96):
    k = ("logo", sym, s)
    if k not in _c:
        chip = rrect(s, s, int(s * 0.2), (255, 255, 255, 255))
        p = os.path.join(LOGOS, sym + ".png")
        if os.path.exists(p):
            im = Image.open(p).convert("RGBA"); a = im.getchannel("A")
            bb = ImageOps.invert(im.convert("L")).point(lambda v: 255 if v > 18 else 0).getbbox() if a.getextrema()[0] == 255 else a.getbbox()
            if bb: im = im.crop(bb)
            im.thumbnail((int(s * 0.78), int(s * 0.78)), Image.LANCZOS)
            alpha_paste(chip, im, ((s - im.width) // 2, (s - im.height) // 2))
        else:
            f = font("black", int(s * 0.26)); tw, th_, bb = text_size(sym, f)
            ImageDraw.Draw(chip).text(((s - tw) / 2 - bb[0], (s - th_) / 2 - bb[1]), sym, font=f, fill=(0, 70, 160))
        _c[k] = chip
    return _c[k]

# ---------------- stamps ----------------
def stamp_img(text, sub, col, size=120):
    k = ("stamp", text, sub, col, size)
    if k in _c: return _c[k]
    f = font("black", size); fs = font("xbold", int(size * 0.34))
    tw, th_, b = text_size(text, f); sw, sh, sb = text_size(sub, fs)
    w = max(tw, sw) + 90; h = th_ + sh + 110
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 4, w - 5, h - 5], 18, fill=(10, 12, 20, 150), outline=col + (255,), width=9)
    d.rounded_rectangle([20, 20, w - 21, h - 21], 10, outline=col + (170,), width=3)
    d.text(((w - tw) / 2 - b[0], 40 - b[1]), text, font=f, fill=col)
    d.text(((w - sw) / 2 - sb[0], 40 + th_ + 26 - sb[1]), sub, font=fs, fill=IVORY)
    _c[k] = im; return im
def slam(base, im, cx, cy, g, t0, rot=-5, dur=0.22):
    p = prog(g, t0, dur)
    if p <= 0: return
    s = lerp(1.7, 1.0, eo(p)) if p < 1 else 1.0
    im2 = scaled(im, s).rotate(rot, expand=True, resample=Image.BICUBIC)
    sh = (1 - prog(g, t0 + dur, 0.25)) * 6 * math.sin(g * 90) if p >= 1 else 0
    paste_with_shadow(base, im2, (cx - im2.width / 2 + sh, cy - im2.height / 2), alpha=min(1, p * 2.5), blur=20, off=(0, 14), op=0.6)

# ---------------- overlays ----------------
def tracker(base, i):
    from lines import CHAPTERS
    c = max(k for k in CHAPTERS if k <= i); n = sorted(CHAPTERS).index(c) + 1
    f1 = font("black", 26); f2 = font("xbold", 24); a = f"{n}/{len(CHAPTERS)}"; b = CHAPTERS[c]
    wa = text_size(a, f1)[0]; wb = text_size(b, f2)[0]
    im = rrect(wa + wb + 64, 48, 8, (8, 12, 22, 210)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, wa + 28, 47], 8, fill=HONEY); d.text((14, 9), a, font=f1, fill=INK); d.text((wa + 44, 11), b, font=f2, fill=IVORY)
    alpha_paste(base, im, (W - im.width - 40, 44))
def overlays(base, g, i, src=None, src_t=None, cred=None, caps=True, cap_y=800, cap_w=1000, bugon=True):
    if bugon: bug(base, g, topic="2026 IN REVIEW", sub=ASOF_TXT)
    if bugon and i >= 3: tracker(base, i)
    if src: source_tag(base, g, src_t if src_t is not None else S0(i) + 0.1, src)
    if cred: credit(base, cred, y=H - 52)
    if caps:
        cs = TL["lines"][i]["caps"]
        for k, c in enumerate(cs):
            if not c["cap"].strip(): continue
            a, b = STARTS[i] + c["a"], STARTS[i] + c["b"]
            end = (STARTS[i] + cs[k + 1]["a"] - 0.06) if k + 1 < len(cs) else max(b + 0.25, S1(i) - 0.02)
            caption(base, g, a - 0.05, end, c["cap"], y=cap_y, size=66, maxw=cap_w)


# ---------------- scenes ----------------
EXTRA_CUES = []
exec(open(os.path.join(HERE, "yr_body.py")).read())
SCENES = BODY
assert len(SCENES) == len(TL["lines"]), (len(SCENES), len(TL["lines"]))

# ---------------- cover + transitions (no dissolves, no flashes: designed moves) ----------------
COVER_IMG = Image.open(os.path.join(HERE, "cover_1080.png")).convert("RGB") if os.path.exists(os.path.join(HERE, "cover_1080.png")) else Image.new("RGB", (W, H))
def sc_cover(g):
    z = 1 + 0.025 * eio(clamp(g / (COVER + 0.8))); cw, ch = W / z, H / z
    return COVER_IMG.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))

def ss(x): x = clamp(x); return x * x * x * (x * (6 * x - 15) + 10)     # smootherstep
def _a(im): return np.asarray(im.convert("RGB"), dtype=np.float32)
def _im(a): return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
_YY, _XX = np.mgrid[0:H, 0:W].astype(np.float32)
_DIAG = _XX + (_YY - H / 2) * 0.32
_HON = np.array(HONEY, np.float32); _INKC = np.array((10, 14, 24), np.float32)

def tr_push(a, b, p):
    """cover-push: new scene slides over from the right with a soft shadow; old drifts left (parallax) and dims."""
    e = ss(p); A = _a(a); B = _a(b); off = int(round(W * (1 - e))); drift = int(round(W * 0.28 * e))
    out = np.empty_like(A); out[:, : W - drift] = A[:, drift:]; out[:, W - drift:] = A[:, -1:]
    out *= (1 - 0.45 * e)
    if off > 0:   # shadow cast to the left of the incoming edge
        sw = 90; x0 = max(0, off - sw)
        sh = np.linspace(1, 0.45, off - x0, dtype=np.float32)[None, :, None]; out[:, x0:off] *= sh
    out[:, off:] = B[:, : W - off]
    if 0 < off < W - 4: out[:, off:off + 4] = out[:, off:off + 4] * 0.3 + _HON * 0.7
    return _im(out)

def tr_sheet(a, b, p):
    """new scene rises like a sheet over the old one, which recedes (scale down + dim)."""
    e = ss(p); s_ = 1 - 0.07 * e
    base = a.convert("RGB").resize((int(W * s_), int(H * s_)), Image.BILINEAR)
    bg = Image.new("RGB", (W, H), (6, 9, 16)); bg.paste(base, ((W - base.width) // 2, (H - base.height) // 2))
    out = _a(bg) * (1 - 0.5 * e); y = int(round(H * (1 - e)))
    if y < H:
        sh = 70; y0 = max(0, y - sh)
        out[y0:y] *= np.linspace(1, 0.4, y - y0, dtype=np.float32)[:, None, None]
        out[y:] = _a(b)[: H - y]
        r = int(40 * (1 - e))
        if r > 1 and y < H - r:   # rounded top corners
            yy, xx = np.mgrid[0:r, 0:r].astype(np.float32)
            m = (np.hypot(r - xx, r - yy) > r)[:, :, None]
            for xs in (slice(0, r), slice(W - r, W)):
                blk = out[y:y + r, xs]; src = np.asarray(bg, np.float32)[y:y + r, xs] * (1 - 0.5 * e)
                mm = m if xs.start == 0 else m[:, ::-1]
                out[y:y + r, xs] = np.where(mm, src, blk)
    return _im(out)

def tr_slats(a, b, p, n=4):
    """vertical slats: alternate columns slide in from top and bottom, staggered, honey leading edge."""
    A = _a(a) * (1 - 0.35 * ss(p)); B = _a(b); out = A.copy(); cw = W / n; st = 0.1
    for j in range(n):
        x0, x1 = int(round(j * cw)), int(round((j + 1) * cw))
        e = ss((p - j * st) / (1 - (n - 1) * st))
        if e <= 0: continue
        h = int(round(H * e))
        if j % 2 == 0:
            out[:h, x0:x1] = B[H - h:, x0:x1]
            if h < H: out[max(0, h - 4):h, x0:x1] = _HON
        else:
            out[H - h:, x0:x1] = B[:h, x0:x1]
            if h < H: out[H - h:H - h + 4, x0:x1] = _HON
    return _im(out)

def tr_bar(a, b, p, band=150, ink=22):
    """chapter wipe: a diagonal honey band sweeps across and carries the new scene in behind it."""
    pos = lerp(-band - ink - 420, W + 420 + band, ss(p))
    m_all = np.clip((pos - _DIAG) / 2.0, 0, 1)[:, :, None]
    m_ink = np.clip((pos - band - _DIAG) / 2.0, 0, 1)[:, :, None]
    m_b = np.clip((pos - band - ink - _DIAG) / 2.0, 0, 1)[:, :, None]
    out = _a(a) * (1 - m_all) + _HON * (m_all - m_ink) + _INKC * (m_ink - m_b) + _a(b) * m_b
    return _im(out)

TR = {"push": (tr_push, 0.55), "sheet": (tr_sheet, 0.65), "slats": (tr_slats, 0.75), "bar": (tr_bar, 0.8)}
def trans_kind(k):
    if k == 0 or k in CHAPTERS: return "bar"            # cover -> hook, and every new chapter
    if k in TIGHT or k == 4: return "push"               # hook montage
    if k == TURN: return "slats"
    return ("push", "sheet", "push")[(k - chap_of(k)) % 3]
def tr_dur(k):
    kind = trans_kind(k); d = TR[kind][1]
    return 0.45 if (k in TIGHT and kind == "push") else d
def scene_img(k, g):
    if k < 0: return sc_cover(g)
    im = SCENES[k](g)
    return chap_mix(k, g, im) if k in CHAPCARD else im

def frame(g):
    if g < CUTS[0]: return sc_cover(g)
    for k in range(len(SCENES)):
        if CUTS[k] <= g < CUTS[k + 1] or k == len(SCENES) - 1:
            cur = scene_img(k, g); dz = tr_dur(k); p = (g - CUTS[k]) / dz
            if p < 1: cur = TR[trans_kind(k)][0](scene_img(k - 1, g), cur, p)
            return cur

def render_scene(k):
    os.makedirs(os.path.join(HERE, "scenes"), exist_ok=True)
    if k == -1:
        out = os.path.join(HERE, "scenes", "cover.mp4"); wr = Writer(out)
        for f in range(0, round(CUTS[0] * FPS)): wr.add(sc_cover(f / FPS))
        wr.close(); return out
    out = os.path.join(HERE, "scenes", f"s{k:02d}.mp4"); f0 = round(CUTS[k] * FPS); f1 = round(CUTS[k + 1] * FPS)
    wr = Writer(out)
    for f in range(f0, f1): wr.add(frame(f / FPS))
    wr.close(); return out

# foley cues for the audio script: (time, kind, gain)
def cues():
    E = []
    for i in range(len(TL["lines"])):
        for k, c in enumerate(TL["lines"][i]["caps"]):
            if c["cap"].strip(): E.append((STARTS[i] + c["a"], "pop", 0.45))
    E += [x for x in EXTRA_CUES]
    return E

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "preview": frame(float(sys.argv[2])).save(sys.argv[3])
    elif cmd == "scene": print(render_scene(int(sys.argv[2])))
    elif cmd == "prep": prep()
    elif cmd == "cuts": print(json.dumps({"cuts": CUTS, "starts": STARTS, "end": END}))
    elif cmd == "all":
        from multiprocessing import Pool
        with Pool(4) as pool:
            for r in pool.imap_unordered(render_scene, [-1] + sorted(range(len(SCENES)), key=lambda k: -(CUTS[k + 1] - CUTS[k]))): print(r, flush=True)
