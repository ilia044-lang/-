"""VO + captions for the sell-off Short, built from data.json. Writes vo/*.wav + timeline.json."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "data.json")))
ONES = "zero one two three four five six seven eight nine".split()
def wdec(x, dec=1):
    a, b = f"{abs(x):.{dec}f}".split(".")
    return f"{ONES[int(a)] if int(a) < 10 else a} point {' '.join(ONES[int(c)] for c in b)}"
def sgn(x, dec=1): return (f"{x:+.{dec}f}%").replace("-", "−")

dow = abs(D["DJI"]["chg"])
vixp = D["VIX"]["pct"]; vix = D["VIX"]["last"]; imp = D["SPX"]["implied_daily"]
nv = D["NVDA"]["pct"]; fr = D["SPX"]["from_record"]; hyg = D["HYG"]["pct"]; cat = D["CAT"]["pct"]
toc = D["SPX"]["to_correction"]; nvh = D["NVDA"]["from_high"]
inv = D["VIX9D"]["last"] > D["VIX3M"]["last"]
br = D["BRENT"]["pct"]; es = D["ES"]["pct"]
NUMW = {5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten", 11: "eleven", 12: "twelve"}
br_word = (f"more than {NUMW[int(abs(br))]}" if abs(br) - int(abs(br)) < 0.6 else f"almost {NUMW[int(abs(br)) + 1]}")
fut_word = "flat" if abs(es) < 0.25 else (f"{'up' if es > 0 else 'down'} {wdec(es)} percent")
def thousands(x):
    return f"{int(x) // 1000:,} thousand {int(x) % 1000}" if int(x) % 1000 else f"{int(x)//1000} thousand"
LINES = [
 [(f"Yesterday the Dow lost {dow:,.0f} points.", f"DOW | {{−{dow:,.0f}}} POINTS"),
  (f"The fear index jumped {round(vixp)} percent.", f"FEAR INDEX | {{{sgn(vixp,0)}}}"),
  (f"And the S and P closed {'less than ten' if toc < 10 else round(toc)} points from a correction.", f"S&P {{{toc:.1f} POINTS}} | FROM A CORRECTION"),
  ("So is a crash coming, or is this a setup?", "CRASH | OR {SETUP}?")],
 [("Three hits landed at once.", "{THREE} HITS | AT ONCE")],
 [("One: inflation.", "1. {INFLATION}"),
  ("November prices came in exactly as expected. Three point seven percent a year.", "CPI {3.7%} | AS EXPECTED"),
  ("And that's the problem. It gives the Fed no reason to stop.", "NO REASON | TO {STOP}"),
  ("Traders priced about an eighty percent chance of another hike in January.", "JANUARY HIKE | {~80%} ODDS")],
 [("Two: AI.", "2. {AI}"),
  ("A forty-five billion dollar data center for Anthropic was put on pause, while the builder hunts for financing.", "$45B DATA CENTER | {PAUSED}"),
  (f"Nvidia fell {wdec(nv)} percent. It's now down almost half from its October high.", f"NVIDIA {{{sgn(nvh, 0)}}} | FROM HIGH"),
  (f"And Caterpillar, which supplies power gear for that project, dropped {wdec(cat)} percent.", f"CATERPILLAR | {{{sgn(cat)}}}")],
 [("Three: don't expect the Fed to save stocks.", "3. NO FED | {RESCUE}"),
  ("On Wednesday Warsh said, quote: I wouldn't describe myself as terribly focused on the equity markets.", "WARSH ON | THE {STOCK MARKET}")],
 [("Now, the VIX.", "THE {VIX}"),
  (f"It closed at {wdec(vix)}. Options are pricing moves of about {wdec(imp)} percent a day.", f"±{{{imp:.1f}%}} | A DAY"),
  (("And the nine-day VIX is above the three-month. Traders are paying the most for protection right now.", "SHORT-TERM FEAR | {ABOVE} 3-MONTH") if inv else
   ("Short-term fear is still below three-month fear, so this is not panic yet.", "NOT {PANIC} | YET"))],
 [(f"The S and P is {wdec(fr)} percent below its October record.", f"S&P {{{sgn(fr)}}} | FROM RECORD"),
  ("A correction starts at seven thousand thirty-seven.", "CORRECTION LINE | {7,037}"),
  ("Below that, the November low near six thousand nine hundred.", "NOV LOW | {6,910}")],
 [("So, is a crash coming? History says: it's a coin flip.", "CRASH? | A {COIN FLIP}"),
  ("Since 1990, the VIX had thirty-seven fresh spikes above twenty-five. One month later, stocks were up only half the time.", "1 MONTH LATER | {51%} UP"),
  ("Six months later, sixty-four percent.", "6 MONTHS LATER | {64%} UP"),
  ("But in nearly half of them, the market first fell another ten percent.", "44% FELL | {10%} MORE FIRST")],
 [("The alarm to watch is credit.", "WATCH {CREDIT}"),
  (f"Junk bonds slipped {'half a' if abs(hyg + 0.5) < 0.06 else wdec(hyg)} percent.", f"JUNK BONDS | {{{sgn(hyg)}}}"),
  ("If they start breaking, a scare becomes a crisis.", "SCARE → | {CRISIS}")],
 [("But this morning brought a possible surprise.", "A {SURPRISE} | THIS MORNING"),
  (f"Oil is down {br_word} percent, to its lowest since August, on hopes the Iran war is winding down.", f"OIL {{{sgn(br)}}} | LOWEST SINCE AUGUST"),
  ("Cheaper oil cools inflation. That's exactly what the Fed wants to see.", "CHEAPER OIL | = {COOLER} INFLATION"),
  (f"Stock futures are {fut_word}.", "FUTURES | {FLAT}" if fut_word == "flat" else f"FUTURES | {{{sgn(es)}}}")],
 [("What else is coming?", "WHAT'S {NEXT}?"),
  ("December seventeenth: Micron earnings, the next big AI test.", "DEC 17 | {MICRON}"),
  ("December eighteenth: a huge options expiration.", "DEC 18 | OPTIONS {EXPIRY}"),
  ("Then the Santa window. Since 1950, it was up seventy-six percent of the time.", "SANTA WINDOW | {76%} UP"),
  ("And January twenty-seventh: the next Fed decision.", "JAN 27 | {FED}")],
 [("My plan: smaller size, and two lines on my screen.", "MY PLAN | {SMALLER} SIZE"),
  ("Seven thousand thirty-seven on the S and P, and the VIX back under twenty.", "S&P {7,037} | VIX < 20"),
  ("Not financial advice. Follow for the next move.", "NOT ADVICE | {FOLLOW}")],
]
def main():
    sys.path.insert(0, "/root/.claude/plugins/synced/4bbde522-2b2a-4e75-b3f8-94c689943c66_42285a9a-13d4-4633-a317-bc2a2f726c55/trading-tiktok-video/skills/trading-tiktok-video/scripts")
    import vidlib
    vidlib.SK = os.path.join(HERE, "..", "kokoro")
    os.makedirs(os.path.join(HERE, "vo"), exist_ok=True)
    texts = [" ".join(fr for fr, _ in L) for L in LINES]
    res = vidlib.tts(texts, prefix="line", voice="am_michael", speed=1.2, outdir=os.path.join(HERE, "vo"))
    tl = {"lines": []}
    for (p, d), L, txt in zip(res, LINES, texts):
        tot = sum(len(f) for f, _ in L); acc = 0; caps = []
        for f, cap in L:
            caps.append({"a": acc / tot * d, "b": (acc + len(f)) / tot * d, "cap": cap}); acc += len(f)
        tl["lines"].append({"wav": p, "dur": d, "text": txt, "caps": caps})
        print(f"{d:5.2f}s  {txt}")
    json.dump(tl, open(os.path.join(HERE, "timeline.json"), "w"), indent=1)
if __name__ == "__main__":
    main()
