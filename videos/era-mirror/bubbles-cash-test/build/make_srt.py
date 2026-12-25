#!/usr/bin/env python3
"""English captions (SRT) from script.json "text" on the narration timing in build/timeline.json.
Long lines are split at sentence or comma breaks into cues of at most 2 x 42 characters, timed by character share."""
import json, re, textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TL = {s["id"]: s for s in json.load(open(ROOT / "build/timeline.json"))["scenes"]}
SCRIPT = json.load(open(ROOT / "script/script.json", encoding="utf-8"))
MAX = 74


def chunks(text):
    parts = re.split(r"(?<=[.?!])\s+", text.strip())
    out = []
    for p in parts:
        while len(p) > MAX:
            cut = max(p.rfind(", ", 0, MAX), p.rfind("; ", 0, MAX))
            if cut < 20:
                cut = p.rfind(" ", 0, MAX)
            out.append(p[:cut + 1].strip()); p = p[cut + 1:].strip()
        if out and len(out[-1]) + len(p) + 1 <= 42:
            out[-1] += " " + p
        else:
            out.append(p)
    return out


def ts(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


cues = []
for sc in SCRIPT["scenes"]:
    s = TL[sc["id"]]
    for i, line in enumerate(sc["lines"]):
        a, b = s["start"] + s["L"][i], s["start"] + s["E"][i]
        cs = chunks(line["text"])
        tot = sum(len(c) for c in cs)
        t = a
        for c in cs:
            d = (b - a) * len(c) / tot
            cues.append((t, t + d, "\n".join(textwrap.wrap(c, 42))))
            t += d
srt = "\n".join(f"{k}\n{ts(a)} --> {ts(max(b, a + 0.8))}\n{c}\n" for k, (a, b, c) in enumerate(cues, 1))
assert "\u2014" not in srt and "\u2013" not in srt, "long dash in captions"
(ROOT / "output").mkdir(exist_ok=True)
(ROOT / "output/bubbles-cash-test.en.srt").write_text(srt, encoding="utf-8")
print(len(cues), "cues")
