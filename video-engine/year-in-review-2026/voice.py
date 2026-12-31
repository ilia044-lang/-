"""Voice all lines; reuse cached wavs for unchanged text (cache keyed by text). Writes timeline.json."""
import os, sys, json, hashlib, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import importlib, lines; importlib.reload(lines); from lines import LINES
sys.path.insert(0, "/root/.claude/plugins/synced/4bbde522-2b2a-4e75-b3f8-94c689943c66_42285a9a-13d4-4633-a317-bc2a2f726c55/trading-tiktok-video/skills/trading-tiktok-video/scripts")
import vidlib
vidlib.SK = os.path.join(HERE, "..", "..", "kokoro")
SPEED = float(os.environ.get("SPEED", "1.05"))
def say(x): return (x.replace("S&P 500", "S and P five hundred").replace("S&P", "S and P").replace("CEO", "C E O").replace("BofA", "Bank of America"))
texts = [say(" ".join(fr for fr, _ in L)) for L in LINES]
VO = os.path.join(HERE, "vo"); os.makedirs(VO, exist_ok=True)
cache = json.load(open(os.path.join(VO, "cache.json"))) if os.path.exists(os.path.join(VO, "cache.json")) else {}
need = [k for k, t in enumerate(texts) if hashlib.md5(t.encode()).hexdigest() not in cache]
print("voicing", need)
if need:
    res = vidlib.tts([texts[k] for k in need], prefix="tmp", voice="am_michael", speed=SPEED, outdir=VO)
    for k, (p, d) in zip(need, res):
        h = hashlib.md5(texts[k].encode()).hexdigest(); q = os.path.join(VO, f"l_{h[:10]}.wav"); shutil.move(p, q); cache[h] = [q, d]
json.dump(cache, open(os.path.join(VO, "cache.json"), "w"))
tl = {"lines": []}
for L, txt in zip(LINES, texts):
    p, d = cache[hashlib.md5(txt.encode()).hexdigest()]
    tot = sum(len(f) for f, _ in L); acc = 0; caps = []
    for f, cap in L:
        caps.append({"a": acc / tot * d, "b": (acc + len(f)) / tot * d, "cap": cap}); acc += len(f)
    tl["lines"].append({"wav": p, "dur": d, "text": txt, "caps": caps})
print("TOTAL VO", round(sum(l["dur"] for l in tl["lines"]), 1))
json.dump(tl, open(os.path.join(HERE, "timeline.json"), "w"), indent=1)
