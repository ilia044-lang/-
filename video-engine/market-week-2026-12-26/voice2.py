"""Re-voice only changed lines; reuse wavs of lines whose text is unchanged (v1 timeline). Writes timeline.json."""
import os, sys, json, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lines import LINES
sys.path.insert(0, "/root/.claude/plugins/synced/4bbde522-2b2a-4e75-b3f8-94c689943c66_42285a9a-13d4-4633-a317-bc2a2f726c55/trading-tiktok-video/skills/trading-tiktok-video/scripts")
import vidlib
vidlib.SK = os.path.join(HERE, "..", "kokoro")
SPEED = float(os.environ.get("SPEED", "1.05"))
def say(x): return x.replace("S&P 500", "S and P five hundred").replace("S&P", "S and P").replace("ETF", "E T F").replace("VIX", "V I X").replace("GDP", "G D P").replace("CEO", "C E O").replace("MP Materials", "M P Materials")
texts = [say(" ".join(fr for fr, _ in L)) for L in LINES]
old = {l["text"]: l for l in json.load(open(os.path.join(HERE, "v2", "timeline_v1.json")))["lines"]}
os.makedirs(os.path.join(HERE, "vo2"), exist_ok=True)
for f in os.listdir(os.path.join(HERE, "vo")): shutil.copy(os.path.join(HERE, "vo", f), os.path.join(HERE, "vo2", "old_" + f))
need = [k for k, t in enumerate(texts) if t not in old]
print("new lines:", need)
res = dict(zip(need, vidlib.tts([texts[k] for k in need], prefix="new", voice="am_michael", speed=SPEED, outdir=os.path.join(HERE, "vo2")))) if need else {}
tl = {"lines": []}
for k, (L, txt) in enumerate(zip(LINES, texts)):
    if k in res: p, d = res[k]
    else:
        o = old[txt]; p = os.path.join(HERE, "vo2", "old_" + os.path.basename(o["wav"])); d = o["dur"]
    tot = sum(len(f) for f, _ in L); acc = 0; caps = []
    for f, cap in L:
        caps.append({"a": acc / tot * d, "b": (acc + len(f)) / tot * d, "cap": cap}); acc += len(f)
    tl["lines"].append({"wav": p, "dur": d, "text": txt, "caps": caps})
    print(f"{k:2d} {d:5.2f}s {'NEW' if k in res else '   '} {txt[:90]}")
print("TOTAL VO", round(sum(l["dur"] for l in tl["lines"]), 1))
json.dump(tl, open(os.path.join(HERE, "timeline.json"), "w"), indent=1)
