import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lines import LINES
sys.path.insert(0, "/root/.claude/plugins/synced/4bbde522-2b2a-4e75-b3f8-94c689943c66_42285a9a-13d4-4633-a317-bc2a2f726c55/trading-tiktok-video/skills/trading-tiktok-video/scripts")
import vidlib; vidlib.SK = os.path.join(HERE, "..", "kokoro")
SPEED = float(os.environ.get("SPEED", "1.1"))
def say(x): return x.replace("S&P 500", "S and P five hundred").replace("S&P", "S and P").replace("ETF", "E T F").replace("VIX", "V I X").replace("GDP", "G D P")
k = int(sys.argv[1]); L = LINES[k]; txt = say(" ".join(f for f, _ in L))
os.makedirs(os.path.join(HERE, "vo_fix"), exist_ok=True)
(p, d), = vidlib.tts([txt], prefix=f"fix{k}_", voice="am_michael", speed=SPEED, outdir=os.path.join(HERE, "vo_fix"))
tl = json.load(open(os.path.join(HERE, "timeline.json")))
tot = sum(len(f) for f, _ in L); acc = 0; caps = []
for f, cap in L: caps.append({"a": acc / tot * d, "b": (acc + len(f)) / tot * d, "cap": cap}); acc += len(f)
print("old", tl["lines"][k]["dur"], "new", d)
tl["lines"][k] = {"wav": p, "dur": d, "text": txt, "caps": caps}
json.dump(tl, open(os.path.join(HERE, "timeline.json"), "w"), indent=1)
