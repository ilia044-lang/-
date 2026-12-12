"""VO + captions for the weekly market brief (week of Dec 7-11, 2026). Writes vo/*.wav + timeline.json."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "data.json")))
ONES = "zero one two three four five six seven eight nine".split()
def wdec(x, dec=1):
    a, b = f"{abs(x):.{dec}f}".split(".")
    return f"{ONES[int(a)] if int(a) < 10 else a} point {' '.join(ONES[int(c)] for c in b)}"
def sgn(x, dec=1): return (f"{x:+.{dec}f}%").replace("-", "−")
w = lambda k: D[k]["wk"]
LINES = [
 [(f"The S and P just lost {wdec(w('SPX'))} percent in a week.", f"S&P {{{sgn(w('SPX'))}}} | THIS WEEK"),
  ("Its second big drop in three weeks.", "2ND BIG DROP | IN {3 WEEKS}"),
  (f"Oil crashed {round(abs(w('BRENT')))} percent. And Anthropic is joining the Nasdaq 100.", "ANTHROPIC | JOINS {NASDAQ 100}"),
  ("Here's your week, and what's next.", "YOUR WEEK + {WHAT'S NEXT}")],
 [("Scoreboard.", "THE {SCOREBOARD}"),
  (f"The Dow fell {wdec(w('DJI'))} percent. Small caps, {wdec(w('RUT'))}. The Nasdaq 100, {wdec(w('NDX'))}.", f"SMALL CAPS | {{{sgn(w('RUT'))}}}"),
  (f"The VIX ended at {round(D['VIX']['w1'])}, and bitcoin was the odd one out, up {wdec(w('BTC'))} percent.", f"BITCOIN | {{{sgn(w('BTC'))}}}")],
 [("How it happened.", "HOW IT {HAPPENED}"),
  ("Wednesday: the Fed hiked again, and penciled in two more.", "WED: FED {HIKES}"),
  ("Thursday: sticky inflation, and a paused AI data center. The Dow lost almost sixteen hundred points.", "THU: DOW {−1,587}"),
  ("Friday: chips bounced, but the Dow still slipped.", "FRI: CHIPS {BOUNCE}")],
 [("The giants split.", "THE GIANTS {SPLIT}"),
  (f"Broadcom jumped {wdec(w('AVGO'))} percent after earnings, and Meta almost ten.", f"BROADCOM {{{sgn(w('AVGO'))}}} | META {{{sgn(w('META'))}}}"),
  (f"But Nvidia lost {round(abs(w('NVDA')))}, Alphabet almost {round(abs(w('GOOGL')))}, and Tesla {round(abs(w('TSLA')))} percent.", f"TESLA | {{{sgn(w('TSLA'))}}}")],
 [("Almost every sector fell.", "ALMOST {EVERYTHING} | FELL"),
  (f"Energy was worst, down {wdec(w('XLE'))} percent.", f"ENERGY | {{{sgn(w('XLE'))}}}"),
  ("Only communication services rose.", "ONLY ONE | SECTOR {UP}")],
 [("Now, the big story: geopolitics.", "THE BIG STORY: | {GEOPOLITICS}"),
  ("On Thursday, the House voted, by just five votes, to pull US forces out of the Iran war unless Congress approves. It still needs the Senate.", "HOUSE VOTE | {213–208}"),
  ("The same day, Israel got a new prime minister: Gadi Eisenkot replaced Benjamin Netanyahu.", "ISRAEL: | NEW PM {EISENKOT}"),
  (f"Oil read it as de-escalation. Brent fell {wdec(w('BRENT'))} percent this week.", f"BRENT OIL | {{{sgn(w('BRENT'))}}}")],
 [("The Fed hiked to four, to four and a quarter percent.", "FED: {4.00–4.25%}"),
  (f"But the ten-year yield actually fell, to {wdec(D['TNX']['w1'], 2)} percent.", f"10-YEAR | {{{D['TNX']['w1']:.2f}%}}")],
 [("Next: the Q Q Q shake-up.", "THE {QQQ} | SHAKE-UP"),
  ("On December twenty-first, five companies join the Nasdaq 100: Anthropic, General Motors, Hilton, Kimberly-Clark and Medline.", "5 {IN} | DEC 21"),
  ("Five are out: CoreWeave, Alnylam, DexCom, Microchip and Old Dominion.", "5 {OUT}"),
  ("Index funds must buy the new names and sell the old ones, so expect huge volume on December eighteenth.", "HUGE VOLUME | {FRI DEC 18}")],
 [("The next two weeks are packed.", "NEXT {2 WEEKS}"),
  ("Monday: Oracle earnings. Tuesday: producer prices. Wednesday: retail sales.", "ORACLE · PPI | {RETAIL SALES}"),
  ("Thursday is the big one: the Bank of England, the ECB and the Bank of Japan all decide. All three are expected to hike.", "3 CENTRAL BANKS | {HIKE?}"),
  ("Then Micron and Nike report.", "MICRON · NIKE | {EARNINGS}")],
 [("Friday the eighteenth: quad witching, the biggest options expiry of the quarter, plus the rebalance.", "DEC 18 | QUAD {WITCHING}"),
  ("On the twenty-third: the Fed's favorite inflation gauge, PCE, and GDP.", "DEC 23 | {PCE} + GDP"),
  ("Christmas Eve is a half day, and the Santa window opens.", "DEC 24 | {SANTA} WINDOW")],
 [("So, what now?", "SO, | WHAT {NOW}?"),
  ("The S and P closed at seven thousand sixty-six, just above the correction line.", "CORRECTION LINE | {7,037}"),
  ("Hold it, and a Santa rally is in play: that window was up in seventy-six percent of years since 1950.", "SANTA WINDOW | {76%} UP"),
  ("Lose it, and the November low near sixty-nine hundred is next.", "NOV LOW | {6,910}")],
 [("My take: cheaper oil could save December, but I want the VIX back under twenty first.", "MY TAKE: | VIX {< 20}"),
  ("Crash, or Santa rally? Tell me in the comments.", "CRASH OR | {SANTA RALLY}?"),
  ("Not financial advice. Follow for next week's brief.", "NOT ADVICE | {FOLLOW}")],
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
        print(f"{d:5.2f}s  {txt[:110]}")
    print("TOTAL VO", round(sum(l["dur"] for l in tl["lines"]), 1))
    json.dump(tl, open(os.path.join(HERE, "timeline.json"), "w"), indent=1)
if __name__ == "__main__":
    main()
