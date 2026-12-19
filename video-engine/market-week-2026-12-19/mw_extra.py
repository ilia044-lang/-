# Visual pass v2 (Dec 19): identification badges, people cards, news cards.
# exec'd after mw_body.py. Same script, voice and timing: only adds overlays.
_IDX, _INST, _AG = BLUE, HONEY, (150, 160, 185)
def chip(code, bg, h=46):
    k = ("chip", code, bg, h)
    if k in _c: return _c[k]
    f = font("black", int(h * 0.48)); tw = text_size(code, f)[0]
    im = rrect(tw + 28, h, 10, bg + (255,)); d = ImageDraw.Draw(im)
    d.text(((tw + 28) / 2, h / 2), code, font=f, fill=INK if bg != _AG else (12, 16, 28), anchor="mm")
    _c[k] = im; return im
def badge(spec, h=46):
    kind, v = spec
    return logo(v, h) if kind == "logo" else chip(v, kind, h)
LABEL_BADGE = [("S&P 500 · CLOSE", (_IDX, "SPX")), ("VIX · THE FEAR GAUGE", (_IDX, "VIX")), ("SECTOR ETFS", (_IDX, "SMH")),
               ("10-YEAR TREASURY YIELD", (_IDX, "US10Y")), ("NVIDIA · DAILY CLOSE", ("logo", "NVDA")), ("LENNAR · DAILY CLOSE", (_IDX, "LEN")),
               ("MICRON · QUARTERLY", ("logo", "MU")), ("EUROPEAN CENTRAL BANK", (_INST, "ECB")), ("BANK OF ENGLAND", (_INST, "BoE")),
               ("BANK OF JAPAN", (_INST, "BoJ")), ("FEDERAL RESERVE", (_INST, "FED")), ("INITIAL JOBLESS CLAIMS", (_AG, "DOL")),
               ("PRODUCER PRICES", (_AG, "BLS")), ("CORE PCE", (_AG, "BEA")), ("NASDAQ 100 · CHANGES", (_IDX, "NDX")),
               ("SANTA CLAUS WINDOW", (_IDX, "SPX"))]
_label0 = label
def label(base, s, x, y, size=34, col=MUTED, fname="xbold", anchor="la"):
    if anchor == "la":
        for key, spec in LABEL_BADGE:
            if s.startswith(key):
                if key == "EUROPEAN CENTRAL BANK": size = 30
                b = badge(spec, int(size * 1.35)); alpha_paste(base, b, (int(x), int(y + size * 0.62 - b.height / 2)))
                return _label0(base, s, x + b.width + 14, y, size, col, fname, anchor)
    return _label0(base, s, x, y, size, col, fname, anchor)
TILE_BADGE = {"S&P 500": "SPX", "NASDAQ 100": "NDX", "DOW": "DJI", "RUSSELL 2000": "RUT"}
_tile0 = tile
def tile(lab, val, col, sub=None, w=400, h=230, sym=None):
    im = _tile0(lab, val, col, sub, w, h, sym)
    if lab in TILE_BADGE and not sym:
        k = ("tileb", lab, val, col, sub, w, h)
        if k not in _c:
            im = im.copy(); b = chip(TILE_BADGE[lab], _IDX, 44); alpha_paste(im, b, (w - b.width - 26, 30)); _c[k] = im
        im = _c[k]
    return im
def person_card(name, role, code, col, w=640):
    k = ("pcard", name, role, code, w)
    if k in _c: return _c[k]
    h = 150; im = rrect(w, h, 22, (14, 20, 36, 238)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 22, outline=col + (255,), width=3)
    d.ellipse([22, 20, 132, 130], fill=col + (255,)); d.text((77, 75), code, font=font("black", 34), fill=INK, anchor="mm")
    d.text((156, 30), name, font=font("black", 40), fill=IVORY)
    fr = font("xbold", 24); yy = 84
    for ln in role.split("\n"): d.text((158, yy), ln, font=fr, fill=MUTED); yy += 30
    _c[k] = im; return im
def name_plate(name, role, col=HONEY, w=600):
    k = ("plate", name, role, w)
    if k in _c: return _c[k]
    im = rrect(w, 104, 14, (10, 14, 26, 232)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 10, 103], fill=col + (255,))
    d.text((30, 14), name, font=font("black", 38), fill=IVORY); d.text((31, 62), role, font=font("xbold", 24), fill=col)
    _c[k] = im; return im
def slide_in(base, im, x, y, g, t0, t1=None, dur=0.45):
    if g < t0 or (t1 is not None and g >= t1): return
    p = ss(prog(g, t0, dur)); a = p
    if t1 is not None: a = min(a, clamp((t1 - g) / 0.25))
    paste_with_shadow(base, im, (x + (1 - p) * 40, y), alpha=a, blur=14, off=(0, 10), op=0.5)

def _x11(base, g):
    i = 11; slide_in(base, person_card("CHRISTINE LAGARDE", "PRESIDENT\nEUROPEAN CENTRAL BANK", "ECB", HONEY), 1000, 640, g, STARTS[i] + 0.6)
def _x12(base, g):
    i = 12; slide_in(base, person_card("ANDREW BAILEY", "GOVERNOR, BANK OF ENGLAND\nVOTED TO HOLD", "BoE", HONEY), 110, 560, g, at_word(i, "held at") - 0.1)
def _x13(base, g):
    i = 13; t2 = cap(i, 1)[0]
    slide_in(base, person_card("KAZUO UEDA", "GOVERNOR\nBANK OF JAPAN", "BoJ", HONEY), 110, 610, g, STARTS[i] + 0.7, t2 - 0.1)
    slide_in(base, news_card("BANK OF JAPAN", "Dec 18, 2026", "Policy rate raised to about 1.5%", accent=RED, kind="STATEMENT", w=760),
             1060, 230, g, at_word(i, "by a seven") - 0.2, t2 - 0.1)
    slide_in(base, name_plate("KEVIN WARSH", "CHAIR, FEDERAL RESERVE"), 1240, 820, g, t2 + 0.5)
def _x7(base, g):
    i = 7
    for k, (code, x, t0) in enumerate([("BTC", 130, STARTS[i] + 0.3), ("GOLD", 1030, at_word(i, "Gold"))]):
        if g >= t0 + 0.3: b = chip(code, _AG if code == "GOLD" else (247, 147, 26), 50); alpha_paste(base, b, (x + 760 - b.width - 34, 246))
def _x19(base, g):
    i = 19; t2 = cap(i, 4)[0]
    slide_in(base, name_plate("HOWARD LUTNICK", "US COMMERCE SECRETARY"), 1240, 820, g, t2 + 0.6)
def _x21(base, g):
    i = 21; slide_in(base, name_plate("JENSEN HUANG", "CEO, NVIDIA", col=GREEN), 1240, 820, g, STARTS[i] + 0.8)
def _x30(base, g):
    i = 30; slide_in(base, news_card("NASDAQ", "Dec 11, 2026", "Annual Nasdaq-100 reconstitution: five in, five out", accent=BLUE, kind="NOTICE", w=640),
                     1200, 330, g, STARTS[i] + 0.9)
def _x31(base, g):
    i = 31
    for k, (code, wd) in enumerate([("PAYX", "Paychex"), ("KBH", "KB Home")]):
        if g >= at_word(i, wd) + 0.3: c = chip(code, _IDX, 54); alpha_paste(base, c, (1786 - c.width, 380 + (k + 1) * 116 + 21))
XTRA = {31: _x31, 7: _x7, 11: _x11, 12: _x12, 13: _x13, 19: _x19, 21: _x21, 30: _x30}
def _wrap(k, f):
    def h(g):
        base = f(g)
        if k in XTRA: XTRA[k](base, g)
        return base
    return h
BODY = [_wrap(k, f) for k, f in enumerate(BODY)]
