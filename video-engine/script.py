"""Script + voice for the Fed-day Short. Builds lines from data.json so spoken numbers = on-screen numbers.
Each line = list of (spoken fragment, caption). Caption chunks split by '|', one {keyword}.
Writes vo/line{i}.wav and timeline.json."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "data.json")))

ONES = "zero one two three four five six seven eight nine".split()
def words_dec(x, dec=1):
    s = f"{abs(x):.{dec}f}"; a, b = s.split(".")
    return f"{ONES[int(a)] if int(a) < 10 else a} point {' '.join(ONES[int(c)] for c in b)}"

spx = D["SPX"]["react_pct"]; ndx = D["NDX"]["react_pct"]; btc = D["BTC"]["react_pct"]
tnx = D["TNX"]["last"]; dxy = D["DXY"]["react_pct"]; irx = D["IRX"]["last"]
spx_w = words_dec(spx, 1); btc_w = words_dec(btc, 1)
spx_c = f"{spx:+.1f}%".replace("-", "−"); btc_c = f"{btc:+.1f}%".replace("-", "−")
tnx_spoken = "right at five percent" if abs(tnx - 5.0) < 0.03 else f"at {words_dec(tnx, 2)} percent"
spx_dir = "fell" if spx < 0 else "rose"; btc_dir = "dropped" if btc < 0 else "rose"
dxy_txt = "And the dollar jumped." if dxy > 0.2 else ("And the dollar slipped." if dxy < -0.2 else "The dollar barely moved.")

LINES = [
  # 0 hook
  [("The Fed just raised rates again.", "THE FED JUST | {HIKED} AGAIN"),
   ("Twelve to zero.", "VOTE: {12–0}")],
  # 1
  [("The new range: four to four and a quarter percent.", "NEW RANGE | {4%–4.25%}"),
   ("The second hike this year.", "{2ND} HIKE | OF 2026")],
  # 2 document
  [("And the statement is blunt.", "THE STATEMENT | IS {BLUNT}"),
   ("Inflation remains elevated.", "\"INFLATION REMAINS | {ELEVATED}\""),
   ("The Committee will deliver price stability.", "\"WILL DELIVER | PRICE {STABILITY}\"")],
  # 3 turn setup
  [("But today's hike is not the real story.", "BUT TODAY'S HIKE | IS {NOT} THE STORY")],
  # 4 dot plot (after silence + flash)
  [("This is.", "{THIS} IS."),
   ("In September, Fed officials saw rates at four point one percent by the end of twenty twenty-seven.", "SEPTEMBER: | 2027 RATE {4.1%}"),
   ("Today: four point six.", "TODAY: | {4.6%}"),
   ("That's two more hikes.", "= {TWO} MORE | HIKES")],
  # 5 SEP
  [("Why? Growth was revised up to two point nine percent,", "GROWTH | UP TO {2.9%}"),
   ("and inflation is still running at three point seven.", "INFLATION | STILL {3.7%}")],
  # 6 market
  [("Wall Street got the message in minutes.", "WALL STREET | GOT IT IN {MINUTES}"),
   (f"The S and P {spx_dir} {spx_w} percent.", f"S&P 500 | {{{spx_c}}}"),
   (f"Bitcoin {btc_dir} {btc_w} percent.", f"BITCOIN | {{{btc_c}}}"),
   (f"The ten-year yield is {tnx_spoken}. {dxy_txt}", f"10-YEAR | AT {{{tnx:.2f}%}}")],
  # 7 what it means
  [("So what does this mean for us? Three things.", "WHAT IT MEANS | FOR {US}"),
   ("One: expensive tech stocks feel high rates first.", "1. {TECH} FEELS IT | FIRST"),
   ("Two: crypto loses easy money.", "2. {CRYPTO} LOSES | EASY MONEY"),
   ("Three: cash finally pays you to wait.", f"3. {{CASH}} PAYS | ~{irx:.2f}%")],
  # 8 scenarios
  [("From here, two paths.", "{TWO} PATHS"),
   ("If the next inflation reports cool down, those hikes may never happen, and stocks can rally.", "INFLATION COOLS | → {RALLY}"),
   ("If they don't, five percent yields keep the pressure on.", "IT STICKS | → {PRESSURE}")],
  # 9 plan + CTA
  [("My plan: smaller size, tighter stops, and eyes on the next CPI.", "MY PLAN: | {SMALLER} SIZE"),
   ("This is not financial advice.", "NOT FINANCIAL | {ADVICE}"),
   ("Follow for the next move.", "{FOLLOW} | FOR THE NEXT MOVE")],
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
        tot = sum(len(fr) for fr, _ in L); acc = 0; caps = []
        for fr, cap in L:
            caps.append({"a": acc / tot * d, "b": (acc + len(fr)) / tot * d, "cap": cap}); acc += len(fr)
        tl["lines"].append({"wav": p, "dur": d, "text": txt, "caps": caps})
        print(f"{d:5.2f}s  {txt}")
    json.dump(tl, open(os.path.join(HERE, "timeline.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
