# ================= DATA =================
# Scenario values: J.P. Morgan Asset Management, Guide to Retirement 2026, GTR 41 (S&P 500 TR, $10,000, Jan 2, 2006 - Dec 31, 2025).
# Daily moves: Yahoo ^GSPC daily closes (price only), my own calculation; the best/worst-day ranking matches JPM's slide.
NAVY = (8, 13, 26); PANEL = (16, 23, 38); GRID = (40, 50, 72); MUTED = (150, 160, 182); WHITE = (245, 246, 250)
GOLD = (236, 190, 92); XRED = (232, 70, 70); SKY = (110, 170, 255)
import datetime as _dt
JPM = [("FULLY INVESTED", 80619, 11.0), ("MISSED 10 BEST DAYS", 35866, 6.6), ("MISSED 20", 21177, 3.8), ("MISSED 30", 13826, 1.6), ("MISSED 40", 9462, -0.3)]
G = [(d, c) for d, c in json.load(open(os.path.join(HERE, "hist_gspc.json")))["^GSPC"] if d <= "2025-12-31"]
R = {G[i][0]: (G[i][1] / G[i - 1][1] - 1) * 100 for i in range(1, len(G)) if G[i][0] >= "2006-01-03"}
BEST = sorted(sorted(R, key=lambda d: -R[d])[:10]); WORST = sorted(sorted(R, key=lambda d: R[d])[:10])
_D = _dt.date.fromisoformat
NEAR = [d for d in BEST if any(abs((_D(d) - _D(w)).days) <= 14 for w in WORST)]
assert len(NEAR) == 6 and BEST[0] == "2008-10-13" and "2020-03-13" in BEST and "2020-03-12" in WORST
assert round(R["2020-03-12"], 1) == -9.5 and round(R["2020-03-13"], 1) == 9.3 and round(R["2008-10-09"], 1) == -7.6 and round(R["2008-10-13"], 1) == 11.6
assert max(R.values()) == R["2008-10-13"]
KEEP = JPM[1][1] / JPM[0][1] * 100; assert 44 < KEEP < 45          # "less than half"
ASOF_LINE = "J.P. MORGAN · DATA TO DEC 31, 2025"
DISCLAIMER = "EDUCATIONAL, NOT FINANCIAL ADVICE"; CAPW = 4; CAPSIZE = 66

def report():
    print("best:", [(d, round(R[d], 2)) for d in BEST]); print("worst:", [(d, round(R[d], 2)) for d in WORST])
    print("near:", NEAR, "| keep %.1f%%" % KEEP)

CAPFIX = [("S and P", "S&P"), ("ten thousand dollars", "$10,000"), ("two thousand six", "2006"), ("twenty twenty-five", "2025"),
          ("eighty thousand six hundred", "$80,600"), ("thirty-five thousand nine hundred", "$35,900"), ("twenty-one thousand", "$21,000"),
          ("March twelfth, twenty twenty", "March 12, 2020"), ("nine and a half percent", "9.5%"), ("nine point three", "9.3%"),
          ("October two thousand eight", "October 2008"), ("seven point six", "7.6%"), ("eleven point six", "11.6%"),
          ("the ninth", "Oct 9"), ("the thirteenth", "Oct 13"), ("Miss ten", "Miss 10"), ("ten best", "10 best"), ("ten worst", "10 worst"),
          ("Miss twenty", "Miss 20"), ("Miss forty", "Miss 40"), ("twenty years", "20 years"), ("Six of", "6 of"), ("just ten days", "just 10 days"), ("missed just", "missed just")]

# ================= SCRIPT =================
LINES = [
 (0, "If you missed just ten days in the market, you ended up with less than half.", None),
 (1, "J.P. Morgan ran it. Ten thousand dollars in the S and P 500 from two thousand six to the end of twenty twenty-five grew to eighty thousand six hundred.", "$10,000 → {$80,619}"),
 (1, "Miss the ten best days in those twenty years, and it's thirty-five thousand nine hundred.", "MISS 10 DAYS: {$35,866}"),
 (1, "Miss twenty, it's twenty-one thousand. Miss forty, and you lost money.", "MISS 40: {A LOSS}"),
 (2, "Here's the catch. Most of the best days came right next to the worst ones.", "THE {CATCH}"),
 (2, "March twelfth, twenty twenty: down nine and a half percent. The next day: up nine point three.", "MARCH 2020"),
 (3, "October two thousand eight. Down seven point six on the ninth. Up eleven point six on the thirteenth, the best day in twenty years.", "OCTOBER 2008"),
 (4, "Six of the ten best days came within two weeks of the ten worst.", "{6} OF THE 10 BEST"),
 (4, "Sell in a panic, and you usually miss the bounce too.", "{6} OF THE 10 BEST"),
 (5, "Have you ever sold on a bad day and missed the rebound? Tell me below. Not financial advice.", "SOLD ON A {BAD} DAY?"),
 (6, "Subscribe for the next one.", None),
]
SRC = {1: "J.P. MORGAN GUIDE TO RETIREMENT 2026 · S&P 500 TOTAL RETURN",
       2: "YAHOO FINANCE · S&P 500 DAILY % CHANGE", 3: "YAHOO FINANCE · S&P 500 DAILY % CHANGE",
       4: "J.P. MORGAN · YAHOO FINANCE S&P 500 DAILY CLOSES", 5: None}
PH_DIR = os.path.join(HERE, "photos")
WST = "PHOTO: AJAY SURESH · CC BY 4.0"; NYSE = "PHOTO: JEFFREY ZELDMAN · CC BY 2.0"
PHOTOS = {0: ("nyse.jpg", NYSE, 0.6), 1: ("wallst.jpg", WST, 0.80), 2: ("nyse.jpg", NYSE, 0.80), 3: ("wallst.jpg", WST, 0.80),
          4: ("nyse.jpg", NYSE, 0.80), 5: ("wallst.jpg", WST, 0.72)}
COVER_OPT = os.environ.get("COVER", "T2")
FINAL = "missing_10_best_days_short.mp4"; COVER = f"cover_tenbest_{COVER_OPT}.png"
SUB_PILL = "SUBSCRIBE"
