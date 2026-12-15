#!/usr/bin/env python3.13
"""Real newspaper page region from LOC (Chronicling America / IIIF) + exact word boxes from its ALTO OCR.
Usage: newspaper.py <name> <alto.xml> <iiif-id> <anchor phrase> [<highlight phrase> ...]
Writes hf_v2/assets/img/<name>.jpg (the article region) and build/news/<name>.json (region + highlight boxes in image px)."""
import sys, re, json, urllib.request, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
UA = {'User-Agent': 'EraMirrorDoc/1.0 (https://github.com/ilia044-lang)'}
name, alto_fn, iid, anchor, *hls = sys.argv[1:]
a = open(alto_fn, encoding='utf-8').read()
pw = float(re.search(r'<Page[^>]*WIDTH="([\d.]+)"', a).group(1))
info = json.loads(urllib.request.urlopen(urllib.request.Request(f'https://tile.loc.gov/image-services/iiif/{iid}/info.json', headers=UA), timeout=90).read())
k = info['width'] / pw  # ALTO units -> full-res pixels
words = [(m.group(1), float(m.group(2)), float(m.group(3)), float(m.group(4)), float(m.group(5)))
         for m in re.finditer(r'<String[^>]*?CONTENT="([^"]*)"[^>]*?HPOS="([\d.]+)"[^>]*?VPOS="([\d.]+)"[^>]*?WIDTH="([\d.]+)"[^>]*?HEIGHT="([\d.]+)"', a)]
if not words:  # attribute order differs in some files
    for m in re.finditer(r'<String([^>]*)/?>', a):
        g = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1)))
        if 'CONTENT' in g: words.append((g['CONTENT'], float(g['HPOS']), float(g['VPOS']), float(g['WIDTH']), float(g['HEIGHT'])))
toks = [w[0] for w in words]
def find(phrase):
    p = phrase.split()
    for i in range(len(toks) - len(p) + 1):
        if all(re.sub(r'\W', '', toks[i + j]).lower() == re.sub(r'\W', '', p[j]).lower() for j in range(len(p))): return i, i + len(p)
    raise SystemExit(f'phrase not found: {phrase}')
# region: the column block around the anchor, plus the highlighted phrases
spans = [find(anchor)] + [find(h) for h in hls]
xs = [words[i][1] for s in spans for i in range(*s)] + [words[i][1] + words[i][3] for s in spans for i in range(*s)]
ys = [words[i][2] for s in spans for i in range(*s)] + [words[i][2] + words[i][4] for s in spans for i in range(*s)]
x0, x1, y0, y1 = (min(xs) - 260) * k, (max(xs) + 260) * k, (min(ys) - 300) * k, (max(ys) + 420) * k
x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(info['width'], x1), min(info['height'], y1)
w, h = int(x1 - x0), int(y1 - y0)
scale = min(1.0, 2600 / max(w, h))
url = f'https://tile.loc.gov/image-services/iiif/{iid}/{int(x0)},{int(y0)},{w},{h}/pct:{scale * 100:.1f}/0/default.jpg'
for t in range(4):
    try:
        img = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read(); break
    except Exception as e:
        err = e; time.sleep(6)
else: raise SystemExit(f'image failed: {err}')
(ROOT / 'hf_v2/assets/img' / f'{name}.jpg').write_bytes(img)
def box(s):
    i0, i1 = s; groups = []
    for i in range(i0, i1):  # words on the same printed line overlap vertically
        t, X, Y, W, H = words[i]
        for g in groups:
            gy0 = min(b[1] for b in g); gy1 = max(b[1] + b[3] for b in g)
            if min(gy1, Y + H) - max(gy0, Y) > 0.5 * H: g.append((X, Y, W, H)); break
        else: groups.append([(X, Y, W, H)])
    out = []
    for L in groups:
        X0 = min(b[0] for b in L); X1 = max(b[0] + b[2] for b in L); Y0 = min(b[1] for b in L); Y1 = max(b[1] + b[3] for b in L)
        out.append([round((X0 * k - x0) * scale), round((Y0 * k - y0) * scale), round((X1 - X0) * k * scale), round((Y1 - Y0) * k * scale)])
    return out
(ROOT / 'build/news').mkdir(exist_ok=True)
json.dump({'url': url, 'size': [round(w * scale), round(h * scale)], 'anchor': box(spans[0]), 'hl': [box(s) for s in spans[1:]],
           'phrases': [anchor] + hls}, open(ROOT / f'build/news/{name}.json', 'w'), indent=1)
print(name, round(w * scale), round(h * scale), 'boxes', [len(box(s)) for s in spans])
