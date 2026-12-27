#!/usr/bin/env python3
"""Word timings for the captions: faster-whisper word timestamps on each VO line, mapped back onto the script words
(so the captions show the script's spelling: 1895, Lumière, Loiperdinger). Run with the chatterbox venv.
Output: build/words.json  {line_key: [[word, start, end], ...]} with times relative to the line's own WAV."""
import json, re, difflib
from pathlib import Path
from faster_whisper import WhisperModel
from num2words import num2words

ROOT = Path(__file__).resolve().parent.parent
VO = ROOT / "assets/audio/vo"
lines = json.load(open(ROOT / "script/script.json"))["scenes"][0]["lines"]

def subwords(tok):
    t = tok.lower().strip(".,;:!?\"'’“”")
    t = t.replace("’", "'")
    if re.fullmatch(r"\d{4}", t): t = num2words(int(t), to="year")
    elif re.fullmatch(r"\d+(st|nd|rd|th)?", t): t = num2words(int(re.sub(r"\D", "", t)), to="ordinal" if not t.isdigit() else "cardinal")
    t = t.replace("-", " ")
    return [w for w in re.sub(r"[^a-z' ]+", " ", t).split() if w]

asr = WhisperModel("small", device="cpu", compute_type="int8")
out = {}
for i, ln in enumerate(lines, 1):
    key = f"lu_{i:02d}"
    segs, _ = asr.transcribe(str(VO / f"{key}.wav"), language="en", word_timestamps=True)
    heard = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
    hn = []  # normalized heard words with index
    for j, (w, a, b) in enumerate(heard):
        for sw in subwords(w): hn.append((sw, a, b))
    toks = ln["text"].split()
    sn = [(sw, k) for k, tok in enumerate(toks) for sw in subwords(tok)]
    sm = difflib.SequenceMatcher(None, [x[0] for x in sn], [x[0] for x in hn], autojunk=False)
    st = [None] * len(toks); en = [None] * len(toks)
    for a, b, n in sm.get_matching_blocks():
        for d in range(n):
            k = sn[a + d][1]; _, s0, e0 = hn[b + d]
            st[k] = s0 if st[k] is None else min(st[k], s0)
            en[k] = e0 if en[k] is None else max(en[k], e0)
    # fill gaps by interpolation between known neighbours
    total = heard[-1][2] if heard else 1.0
    known = [k for k in range(len(toks)) if st[k] is not None]
    for k in range(len(toks)):
        if st[k] is None:
            prev = max([q for q in known if q < k], default=None); nxt = min([q for q in known if q > k], default=None)
            a = en[prev] if prev is not None else 0.0
            b = st[nxt] if nxt is not None else total
            span = [q for q in range(len(toks)) if (prev is None or q > prev) and (nxt is None or q < nxt)]
            pos = span.index(k); step = (b - a) / len(span)
            st[k], en[k] = a + pos * step, a + (pos + 1) * step
    out[key] = [[toks[k], round(st[k], 3), round(en[k], 3)] for k in range(len(toks))]
    print(key, " ".join(w for w, *_ in heard))
json.dump(out, open(ROOT / "build/words.json", "w"), indent=0, ensure_ascii=False)
print("ok")
