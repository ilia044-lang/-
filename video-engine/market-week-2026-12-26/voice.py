import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lines import LINES
sys.path.insert(0, "/root/.claude/plugins/synced/4bbde522-2b2a-4e75-b3f8-94c689943c66_42285a9a-13d4-4633-a317-bc2a2f726c55/trading-tiktok-video/skills/trading-tiktok-video/scripts")
import vidlib
vidlib.SK = os.path.join(HERE, "..", "kokoro")
SPEED = float(os.environ.get("SPEED", "1.05"))
def say(x): return x.replace("S&P 500", "S and P five hundred").replace("S&P", "S and P").replace("ETF", "E T F").replace("VIX", "V I X").replace("GDP", "G D P").replace("CEO", "C E O").replace("MP Materials", "M P Materials")
texts = [say(" ".join(fr for fr, _ in L)) for L in LINES]
res = vidlib.tts(texts, prefix="line", voice="am_michael", speed=SPEED, outdir=os.path.join(HERE, "vo"))
tl = {"lines": []}
for (p, d), L, txt in zip(res, LINES, texts):
    tot = sum(len(f) for f, _ in L); acc = 0; caps = []
    for f, cap in L:
        caps.append({"a": acc / tot * d, "b": (acc + len(f)) / tot * d, "cap": cap}); acc += len(f)
    tl["lines"].append({"wav": p, "dur": d, "text": txt, "caps": caps})
    print(f"{d:5.2f}s  {txt[:100]}")
print("TOTAL VO", round(sum(l["dur"] for l in tl["lines"]), 1))
json.dump(tl, open(os.path.join(HERE, "timeline.json"), "w"), indent=1)
