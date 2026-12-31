# ================= DATA (Yahoo daily closes; futures re-dated by UTC+8h so the date is the trading session) =================
NAVY = (8, 13, 26); PANEL = (16, 23, 38); GRID = (40, 50, 72); MUTED = (150, 160, 182); WHITE = (245, 246, 250)
GOLD = (236, 190, 92); XRED = (232, 70, 70); SKY = (110, 170, 255); OIL = (240, 140, 60)
import datetime as _dt, bisect as _bs
HI = json.load(open(os.path.join(HERE, "hist.json"))); I = {k: dict(v) for k, v in HI.items()}; K = {k: sorted(v) for k, v in I.items()}
def on(sym, d):
    ks = K[sym]; return I[sym][ks[_bs.bisect_right(ks, d) - 1]]
def pct(sym, a, b): return (on(sym, b) / on(sym, a) - 1) * 100
W0, WL = "2026-02-27", "2026-03-30"          # last close before the Feb 28 strikes; the S&P's war low
REC_OLD = max(c for d, c in I["^GSPC"].items() if d < "2026-02-28"); REC_D = next(d for d in K["^GSPC"] if d > W0 and I["^GSPC"][d] > REC_OLD)
OIL_M = pct("CL=F", W0, WL); SPX_M = pct("^GSPC", W0, WL); TNX0, TNX1 = on("^TNX", W0), on("^TNX", WL); DXY_M = pct("DX-Y.NYB", W0, WL)
SECT = [("ENERGY", "XLE", pct("XLE", W0, WL)), ("TECH", "QQQ", pct("QQQ", W0, WL)), ("EMERGING MKTS", "EEM", pct("EEM", W0, WL)), ("DEFENSE", "ITA", pct("ITA", W0, WL))]
LMT_M = pct("LMT", W0, WL)
EP = [("1990", "IRAQ INVADES KUWAIT", "1990-08-01", "1990-11-01"), ("2003", "IRAQ WAR BEGINS", "2003-03-19", "2003-06-19"),
      ("2025", "US STRIKES IRAN", "2025-06-20", "2025-09-22"), ("2026", "US-ISRAEL STRIKE IRAN", W0, "2026-05-29")]
EP3 = [(y, lab, pct("^GSPC", a, b)) for y, lab, a, b in EP]
REOPEN = pct("CL=F", "2026-04-16", "2026-04-17")
assert REC_D == "2026-04-15" and 53 < OIL_M < 54 and -8.3 < SPX_M < -7.5 and round(TNX0, 2) == 3.96 and round(TNX1, 2) == 4.34 and 2 < DXY_M < 3
assert [round(x[2]) for x in SECT] == [11, -8, -13, -14] and -12 < REOPEN < -11 and [round(x[2]) for x in EP3] == [-14, 14, 12, 10]
_ETN = _dt.datetime.now(_dt.timezone(_dt.timedelta(hours=-5)))
_CUT = _ETN.date().isoformat() if (_ETN.hour, _ETN.minute) >= (16, 5) else (_ETN.date() - _dt.timedelta(days=1)).isoformat()
NOW_D = [d for d in K["^GSPC"] if d <= _CUT][-1]
TNX_NOW = on("^TNX", NOW_D); OIL_NOW = on("CL=F", NOW_D); DXY_NOW = on("DX-Y.NYB", NOW_D)
_MO = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
_OW = {60: "sixty", 65: "sixty-five", 70: "seventy", 75: "seventy-five", 80: "eighty", 85: "eighty-five", 90: "ninety", 95: "ninety-five", 100: "a hundred"}
OIL5 = int(round(OIL_NOW / 5) * 5); OIL_SAY = _OW[OIL5]
assert TNX_NOW > 5
ASOF_LINE = f"YAHOO FINANCE CLOSES · TODAY: {_MO[int(NOW_D[5:7]) - 1]} {int(NOW_D[8:])} CLOSE"
DISCLAIMER = "EDUCATIONAL, NOT FINANCIAL ADVICE"; CAPW = 4; CAPSIZE = 66

def report():
    print(f"war: oil {OIL_M:+.1f}% spx {SPX_M:+.1f}% 10y {TNX0:.2f}->{TNX1:.2f} dxy {DXY_M:+.1f}% | record {REC_D} | reopen oil {REOPEN:+.1f}%")
    print("sectors", [(a, round(c, 1)) for a, b, c in SECT], "LMT", round(LMT_M, 1)); print("3m", [(y, round(r, 1)) for y, l, r in EP3])
    print("now", NOW_D, f"10y {TNX_NOW:.2f} oil {OIL_NOW:.2f} dxy {DXY_NOW:.2f}")

HOOK = os.environ.get("HOOK", "A")
H0 = {"A": "Before you sell on the next Iran strike, know this: in twenty twenty-six, stocks fell eight percent, then hit a record by mid-April.",
      "B": "The US just struck Iran again. Before you sell, know this: last time, stocks fell eight percent, then hit a record by mid-April."}[HOOK]
CAPFIX = [("S and P", "S&P"), ("twenty twenty-six", "2026"), ("twenty twenty-five", "2025"), ("two thousand three", "2003"), ("nineteen ninety", "1990"),
          ("fifty-three and a half percent", "53.5%"), ("eight percent", "8%"), ("February twenty-eighth", "Feb 28"), ("April fifteenth", "April 15"), ("April seventeenth", "April 17"),
          ("four point three", "4.3%"), ("four percent", "4%"), ("two percent", "2%"), ("eleven percent", "11%"), ("thirteen and a half percent", "13.5%"),
          ("eleven", "11"), ("thirteen", "13"), ("down eight", "down 8%"), ("falls eight", "falls 8%"), ("fell eight", "fell 8%"), ("seven percent", "7%"), ("fourteen percent", "14%"), ("down fourteen", "down 14%"),
          ("Three of four", "3 of 4"), ("five percent", "5%"), (OIL_SAY + " dollars", f"${OIL5}"), ("ten-year", "10-year")]

# ================= SCRIPT =================
LINES = [
 (0, H0, None),
 (1, "February twenty-eighth, twenty twenty-six: the US and Israel strike Iran. In one month, oil jumps fifty-three and a half percent.", "OIL {+53.5%}"),
 (1, "The S and P falls eight. Then, on April fifteenth, it closes at a record.", "THEN A {RECORD}"),
 (2, "Here's the chain. Oil up. The ten-year yield up, from under four percent to four point three. The dollar, up two percent.", "THE {CHAIN}"),
 (3, "Who won? Energy, up eleven percent. Tech and emerging markets fell.", "WHO {WON}?"),
 (3, "And defense, the obvious bet? Down thirteen and a half percent.", "DEFENSE {−13.5%}"),
 (4, "When Iran reopened the Strait of Hormuz on April seventeenth, oil dropped eleven percent in a day.", "HORMUZ {REOPENS}"),
 (5, "June twenty twenty-five: the day after the US hit Iran's nuclear sites, oil fell seven percent.", "3 OF 4 {HIGHER}"),
 (5, "Two thousand three, Iraq: stocks up fourteen percent in three months. Nineteen ninety, Kuwait: down fourteen.", "3 OF 4 {HIGHER}"),
 (5, "Three of four times, the S and P was higher three months later.", "3 OF 4 {HIGHER}"),
 (6, "With the ten-year above five percent, would you sell on the next strike, or buy the dip? Tell me below. Not financial advice.", "SELL OR {BUY}?"),
 (7, "Subscribe for the next one.", None),
]
SRC = {1: "YAHOO FINANCE · WTI CRUDE FUTURES AND S&P 500 DAILY CLOSES", 2: "YAHOO FINANCE · FEB 27 → MAR 30, 2026 CLOSES",
       3: "YAHOO FINANCE · ETF CLOSES FEB 27 → MAR 30, 2026 (XLE, QQQ, EEM, ITA)", 4: "YAHOO FINANCE · WTI · NEWS: AP, BNN BLOOMBERG (APR 17, 2026)",
       5: "YAHOO FINANCE · S&P 500, 3 MONTHS AFTER · OIL JUN 23, 2025: REUTERS", 6: None}
PH_DIR = os.path.join(HERE, "photos")
WST = "PHOTO: AJAY SURESH · CC BY 4.0"; NYSE = "PHOTO: JEFFREY ZELDMAN · CC BY 2.0"
PHOTOS = {0: ("wallst.jpg", WST, 0.6), 1: ("nyse.jpg", NYSE, 0.80), 2: ("wallst.jpg", WST, 0.80), 3: ("nyse.jpg", NYSE, 0.80),
          4: ("wallst.jpg", WST, 0.80), 5: ("nyse.jpg", NYSE, 0.80), 6: ("wallst.jpg", WST, 0.72)}
COVER_OPT = os.environ.get("COVER", "I1")
FINAL = "stocks_if_us_strikes_iran_short.mp4" if HOOK == "A" else "stocks_us_strikes_iran_again_short.mp4"; COVER = f"cover_iran_{COVER_OPT}.png"
SUB_PILL = "SUBSCRIBE"
