"""Independent check of every narration line: Whisper transcript vs the script, extra trailing words, long inner silences.
Run with the chatterbox venv python. Writes build/vo_verify.json."""
import json, re, difflib
from pathlib import Path
import numpy as np, soundfile as sf
from faster_whisper import WhisperModel
from num2words import num2words
ROOT = Path(__file__).resolve().parent.parent
S = json.load(open(ROOT / "script/script.json", encoding="utf-8"))
def _num(m):
    t = m.group(0).replace(",", "")
    try:
        if "." in t: return num2words(float(t))
        n = int(t); return num2words(n, to="year") if 1900 <= n <= 2099 else num2words(n)
    except Exception: return t
def norm(s):
    s = s.lower().replace("&", " and ").replace("%", " percent").replace("$", "")
    s = re.sub(r"(\d+)(st|nd|rd|th)\b", r"\1", s)
    s = re.sub(r"\d[\d,]*(\.\d+)?", _num, s).replace("-", " ")
    return [w for w in re.sub(r"[^a-z ]+", " ", s).split() if w != "and"]
m = WhisperModel("small", device="cpu", compute_type="int8")
out = {}
for sc in S["scenes"]:
    for i, l in enumerate(sc["lines"], 1):
        k = f"{sc['id']}_{i:02d}"; f = ROOT / f"assets/audio/vo/{k}.wav"
        segs, _ = m.transcribe(str(f), word_timestamps=True, language="en")
        words = [w for s in segs for w in s.words]
        heard = "".join(w.word for w in words).strip()
        best = max(difflib.SequenceMatcher(None, norm(heard), norm(t)).ratio() for t in (l["say"], l["text"]))
        extra = len(norm(heard)) - len(norm(l["say"]))
        gaps = [round(b.start - a.end, 2) for a, b in zip(words, words[1:]) if b.start - a.end > 0.9]
        x, sr = sf.read(f); dur = len(x) / sr
        tail = round(dur - words[-1].end, 2) if words else None
        flag = best < 0.9 or extra >= 2 or gaps or (tail is not None and tail > 1.2)
        out[k] = dict(score=round(best, 3), extra_words=extra, long_gaps=gaps, tail=tail, dur=round(dur, 2), heard=heard, flag=bool(flag))
        if flag: print(k, out[k], "\n   SAY:", l["say"])
json.dump(out, open(ROOT / "build/vo_verify.json", "w"), indent=1)
print("flagged", sum(v["flag"] for v in out.values()), "of", len(out))
