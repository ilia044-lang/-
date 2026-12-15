# ================= DATA (Yahoo daily OHLC via refresh.py; LAST = the close the video is stamped with) =================
H = json.load(open(os.path.join(HERE, "hist_dl.json")))
LAST = "2026-12-15"
ASOF = "DEC 15, 2026"; DISCLAIMER = "EDUCATIONAL, NOT FINANCIAL ADVICE"; CAPW = 4; CAPSIZE = 70
def bars(sym, d0, d1=LAST):
    return [dict(d=r[0], o=r[1], h=r[2], l=r[3], c=r[4]) for r in H[sym] if d0 <= r[0] <= d1 and r[4]]
def row(sym, d): return [r for r in H[sym] if r[0] == d][0]
def low_on(sym, d): return row(sym, d)[3]
def high_on(sym, d): return row(sym, d)[2]
def close_on(sym, d): return row(sym, d)[4]
def last(sym): return [r for r in H[sym] if r[0] <= LAST][-1][4]

# levels = real daily swing points (see LEVEL NOTES in the publish text)
SPY_LO1, SPY_LO2 = low_on("SPY", "2026-11-20"), low_on("SPY", "2026-11-25")              # 686.75 / 695.45
QQQ_LO1, QQQ_LO2 = low_on("QQQ", "2026-11-20"), low_on("QQQ", "2026-11-25")              # 606.23 / 607.74
BTC_LO, BTC_LO2 = low_on("BTC-USD", "2026-12-05"), low_on("BTC-USD", "2026-12-06")        # 40,864 / 42,901
OIL_AUG, OIL_DEC = low_on("CL=F", "2026-08-05"), low_on("CL=F", "2026-12-11")            # 74.24 / 75.68
GLD_LO1, GLD_LO2 = low_on("GC=F", "2026-11-25"), low_on("GC=F", "2026-11-20")            # 3425.2 / 3502.9
TNX_HI = [("2026-10-07", high_on("^TNX", "2026-10-07")), ("2026-11-13", high_on("^TNX", "2026-11-13")), ("2026-12-03", high_on("^TNX", "2026-12-03"))]
TNX_LINE = 5.10                                                                           # Dec 3 high 5.097, rounded
SPY_ABOVE = (last("SPY") / SPY_LO1 - 1) * 100
BTC_SINCE_HIKE = (last("BTC-USD") / close_on("BTC-USD", "2026-12-09") - 1) * 100
def report():
    print("LAST", LAST, {s: round(last(s), 3) for s in H})
    print("SPY above 686.75: %.2f%%" % SPY_ABOVE, "| BTC since Dec 9 close: %.1f%%" % BTC_SINCE_HIKE)
    print("QQQ lows Dec10-LAST:", [(r[0], round(r[3], 2)) for r in H["QQQ"] if "2026-12-10" <= r[0] <= LAST])
    print("SPY lowest close since:", [r[0] for r in H["SPY"] if r[0] < LAST and r[4] < last("SPY")][-1:])
    print("10Y highs:", [(d, round(v, 3)) for d, v in TNX_HI], "10Y Dec 3 close", round(close_on("^TNX", "2026-12-03"), 3), "last", round(last("^TNX"), 3))
    print("gold Dec 7 -> last: %.1f%%" % ((last("GC=F") / close_on("GC=F", "2026-12-07") - 1) * 100), "SPY Dec 3 -> last: %.1f%%" % ((last("SPY") / close_on("SPY", "2026-12-03") - 1) * 100))
    for s, lv in (("SPY", SPY_LO1), ("QQQ", QQQ_LO1), ("BTC-USD", BTC_LO), ("CL=F", OIL_AUG), ("GC=F", GLD_LO1)):
        print(f"  {s}: last {last(s):,.2f}  line {lv:,.2f}  above by {(last(s) / lv - 1) * 100:.1f}%  min close since Nov 20: {min(r[4] for r in H[s] if '2026-11-20' <= r[0] <= LAST):,.2f}")

# ---- cover / hook follow what the close actually shows (Ilia, Dec 15: dramatic only if there is a real break) ----
QQQ_FLOOR = 631.7
COVER_MODE = os.environ.get("FORCE_MODE") or ("A" if last("SPY") < SPY_LO1 else "B" if last("QQQ") < QQQ_FLOOR else "C")
if COVER_MODE == "A":
    HEAD0, COVER_SUB = "SPY {BROKE}", "CRASH NEXT?"
    HOOK = ("SPY just closed below its danger line.", "Crash next? Six lines to watch.")
elif COVER_MODE == "B":
    HEAD0, COVER_SUB = "QQQ {CRACKED}", "SPY NEXT?"
    HOOK = ("QQQ just closed under its floor.", "SPY next? It's zero point three percent away.")
else:
    HEAD0, COVER_SUB = "{%.1f%%} FROM | THE EDGE" % SPY_ABOVE, None
    HOOK = ("S and P: less than one percent above its danger line.", "Six lines to watch.")

CAPFIX = [("S and P", "S&P"), ("less than one percent", "less than 1%"), ("Six lines", "6 lines"), ("December ninth", "Dec 9"), ("twenty twenty-seven", "2027"),
          ("four point eight four", "4.84%"), ("five point one", "5.1%"), ("November twentieth", "Nov 20"), ("December third", "Dec 3"),
          ("six eighty-six", "686"), ("six thirty-one point seven", "631.70"), ("six oh six", "606"), ("ten percent", "10%"), ("zero point three percent", "0.3%"), ("six twenty-six", "626.53"), ("three days", "3 days"),
          ("forty thousand eight hundred sixty-four", "$40,864"), ("almost six percent", "almost 6%"), ("four-month low", "4-month low"), ("seventy-four", "$74"),
          ("November twenty-fifth", "Nov 25"), ("thirty-four twenty-five", "$3,425"), ("Six numbers", "6 numbers"), ("three days", "3 days")]

# ================= SCRIPT (numbers checked against report() at the LAST close) =================
LINES = [
 (0, HOOK[0], HEAD0),
 (0, HOOK[1], HEAD0),
 (1, "Rates first. The Fed hiked December ninth, and signaled more.", "FIRST: | {RATES}"),
 (1, "Ten-year yield: four point eight four. Above five point one? Pressure on everything.", "10-YEAR: ABOVE | {5.10%} = PRESSURE"),
 (2, "SPY: lowest close since April.", "SPY: LOWEST CLOSE | SINCE {APRIL}"),
 (2, "Yields have fallen since December third. Stocks dropped anyway.", "SPY: NOT JUST | {RATES}"),
 (2, "Support: six eighty-six. Close below it? Be careful.", "SPY: WATCH | {686.75}"),
 (3, "QQQ held six thirty-one point seven three days. Today it broke.", "QQQ: FLOOR 631.70 | {BROKE}"),
 (3, "Tech feels rates first. Lower highs, then the floor gave way.", "QQQ: TRIANGLE | {BROKE DOWN}"),
 (3, "Next real support: six oh six. Below that? Be careful.", "QQQ: NEXT LINE | {606.23}"),
 (4, "Bitcoin is down ten percent since the Fed hiked.", "BTC: {−10%} | SINCE THE HIKE"),
 (4, "Tighter money hits risk first. No clean pattern.", "BTC: {NO CLEAN} PATTERN"),
 (4, "Below forty thousand eight hundred sixty-four? Be careful.", "BTC: WATCH | {$40,864}"),
 (5, "Oil fell almost six percent Friday, to a four-month low.", "OIL: {−5.8%} | IN ONE DAY"),
 (5, "That's supply and peace talks, not rates.", "OIL: {NOT} A RATES STORY"),
 (5, "Support: seventy-four. Below that? Be careful.", "OIL: WATCH | {$74.24}"),
 (6, "Falling yields usually help gold. It still slipped.", "GOLD: YIELDS FELL, | GOLD {SLIPPED}"),
 (6, "But higher lows since November twenty-fifth.", "GOLD: {HIGHER LOWS}"),
 (6, "Below thirty-four twenty-five? Be careful.", "GOLD: WATCH | {$3,425}"),
 (7, "Six numbers. Write them down.", "WRITE THESE | {6 NUMBERS} DOWN"),
 (7, "Lines to watch, not predictions. Not financial advice.", "WRITE THESE | {6 NUMBERS} DOWN"),
 (8, "Follow Market Mind for the next breakdown.", None),
]
SRC = {0: None, 1: "FRED / YAHOO ^TNX · 10-YEAR TREASURY YIELD · FEDERAL RESERVE DEC 9, 2026", 2: "YAHOO FINANCE · SPY DAILY OHLC",
       3: "YAHOO FINANCE · QQQ DAILY OHLC", 4: "YAHOO FINANCE · BTC-USD DAILY OHLC", 5: "YAHOO FINANCE · WTI FRONT MONTH (CL=F)",
       6: "YAHOO FINANCE · GOLD FUTURES (GC=F)", 7: "LEVELS: DAILY LOWS / HIGHS FROM THE CHARTS ABOVE"}
PH_DIR = os.path.join(HERE, "photos")
PHOTOS = {0: ("wallst.jpg", "PHOTO: AJAY SURESH · CC BY 4.0", 0.46), 1: ("eccles.jpg", "PHOTO: FEDERAL RESERVE BUILDING · PUBLIC DOMAIN", 0.68),
          2: ("nyse.jpg", "PHOTO: JEFFREY ZELDMAN · CC BY 2.0", 0.68), 3: ("nasdaq.jpg", "PHOTO: NIELSONCAETANOSALMERON · CC BY 4.0", 0.66),
          4: ("btc.jpg", "PHOTO: DIGICLOUDMEDIA · CC BY 2.0", 0.74), 5: ("oil.jpg", "PHOTO: ROY LUCK · CC BY 2.0", 0.66),
          6: ("gold.jpg", "PHOTO: DIGITALMONEYWORLD · CC BY 2.0", 0.62), 7: ("wallst.jpg", "PHOTO: AJAY SURESH · CC BY 4.0", 0.72)}
NEWS = {1: ("FEDERAL RESERVE", "DEC 9, 2026", "Fed raises its target range to 4.00%–4.25%"),
        4: ("COINSTATS", "DEC 11, 2026", "Bitcoin price drops 4.4% to $45,685 as Fed projects two more 2027 hikes"),
        5: ("GULF NEWS", "DEC 2026", "Oil crashes up to 6% as peace hopes, shifting politics shake energy markets")}
FINAL = "danger_lines_dec16_short.mp4"; COVER = "cover_danger_lines_dec16.png"; SUB_PILL = "SUBSCRIBE"
