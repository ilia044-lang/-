# ================= DATA (Yahoo daily closes: hist.json; weekly.json since 2019) =================
NAVY = (8, 13, 26); PANEL = (16, 23, 38); GRID = (40, 50, 72); MUTED = (150, 160, 182); WHITE = (245, 246, 250)
GOLD = (236, 190, 92); XRED = (232, 70, 70)
HI = json.load(open(os.path.join(HERE, "hist.json"))); WK = json.load(open(os.path.join(HERE, "weekly.json")))
LOGOS = os.path.join(HERE, "logos")
def ser(sym): return [(r[0], r[4]) for r in HI[sym]]
M = ser("MRNA"); B_D, BASE = [r for r in M if r[0] <= "2025-12-31"][-1]; NOW_D, NOW = M[-1]
YTD = (NOW / BASE - 1) * 100; K = 1000 * NOW / BASE
Y26 = [r for r in M if r[0] >= "2026-01-01"]
DCH = [(Y26[0][0], (Y26[0][1] / BASE - 1) * 100)] + [(Y26[i][0], (Y26[i][1] / Y26[i - 1][1] - 1) * 100) for i in range(1, len(Y26))]
BIG = [d for d in DCH if abs(d[1]) > 10]
def close_on(sym, d): return [c for dd, c in ser(sym) if dd == d][0]
J18, J19, J20 = close_on("MRNA", "2026-08-18"), close_on("MRNA", "2026-08-19"), close_on("MRNA", "2026-08-20")
AUG19, AUG20 = (J19 / J18 - 1) * 100, (J20 / J19 - 1) * 100
WK = [r for r in WK if r[0] <= NOW_D] + ([[NOW_D, NOW]] if WK[-1][0] < NOW_D else []); WK[-1] = [WK[-1][0], NOW]   # last point = latest daily close
PK_D, PK = max(WK, key=lambda r: r[1]); OFF_PK = (NOW / PK - 1) * 100
G = ser("^GSPC"); SPX_YTD = (G[-1][1] / [r for r in G if r[0] <= "2025-12-31"][-1][1] - 1) * 100
TSLA20 = 743.4                                        # TSLA close 2019-12-31 27.89 -> 2020-12-31 235.22 (split-adjusted, Yahoo)
assert B_D == "2025-12-31" and round(BASE, 2) == 29.49 and YTD > 300 and NOW_D == G[-1][0]
assert round(AUG19) == 177 and round(AUG20) == -24 and len(BIG) >= 16 and PK_D.startswith("2021-08") and -60 < OFF_PK < -40   # "about half"
assert 5 < SPX_YTD < 12
import datetime as _dt
_ND = _dt.date.fromisoformat(NOW_D); ASOF = _ND.strftime("%b %d").upper().replace(" 0", " "); DAYNAME = _ND.strftime("%A")
N_BIG = len(BIG); OFF_PK_I = round(OFF_PK)
ASOF_LINE = f"PRICES: {ASOF}, 2026 CLOSE"
DISCLAIMER = "EDUCATIONAL, NOT FINANCIAL ADVICE"; CAPW = 4; CAPSIZE = 66

def report():
    print(f"MRNA {B_D} {BASE:.2f} -> {NOW_D} {NOW:.2f} = {YTD:+.1f}% | $1000 -> ${K:,.0f} | Aug19 {AUG19:+.1f}% Aug20 {AUG20:+.1f}% | >10% days {len(BIG)}")
    print(f"peak {PK_D} {PK:.2f} -> {OFF_PK:+.1f}% | SPX YTD {SPX_YTD:+.2f}%")

_U = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
_T = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
def words(n):
    n = int(n)
    if n < 20: return _U[n]
    if n < 100: return _T[n // 10] + ("" if n % 10 == 0 else "-" + _U[n % 10])
    if n < 1000: return _U[n // 100] + " hundred" + ("" if n % 100 == 0 else " " + words(n % 100))
    return words(n // 1000) + " thousand" + ("" if n % 1000 == 0 else " " + words(n % 1000))
SPX_R = round(SPX_YTD, 1)
SPX_SAY = "eight and a half" if round(SPX_YTD, 1) == 8.5 else (words(int(SPX_R)) if round(SPX_R * 10) % 10 == 0 else f"{words(int(SPX_R))} point {words(round(SPX_R * 10) % 10)}")
YTD_I = round(YTD); K_R = int(round(K / 100) * 100); NOW_I = round(NOW)
CAPFIX = [(words(K_R) + " dollars", f"${K_R:,}"), (words(YTD_I) + " percent", f"{YTD_I}%"), ("twenty twenty-six", "2026"), ("twenty twenty-one", "2021"),
          ("twenty twenty", "2020"), ("S and P", "S&P"), ("under thirty dollars", "under $30"), (words(NOW_I), f"${NOW_I}"),
          ("August nineteenth", "Aug 19"), ("one hundred seventy-seven percent", "177%"), (words(N_BIG).capitalize() + " times", f"{N_BIG} times"), ("ten percent", "10%"),
          ("seven hundred forty-three percent", "743%"), (SPX_SAY, "8.5%" if SPX_SAY == "eight and a half" else f"{SPX_R:g}%"), ("A thousand dollars", "$1,000")]

# ================= SCRIPT =================
LINES = [
 (0, f"A thousand dollars in this stock on January first is now worth about {words(K_R)} dollars.", None),
 (1, f"Moderna is up {words(YTD_I)} percent in twenty twenty-six. The best stock in the S and P 500 this year.", f"MRNA {{+{YTD_I}%}}"),
 (1, f"It ended last year under thirty dollars. {DAYNAME} it closed at {words(NOW_I)}.", f"$29 → {{${NOW_I}}}"),
 (2, "Most of it came in one day. August nineteenth: its cancer vaccine, built with Merck, passed a late-stage melanoma trial.", "AUG 19: {CANCER VACCINE}"),
 (2, "The stock jumped one hundred seventy-seven percent. The next day, it gave back almost a quarter.", "{+177%} IN ONE DAY"),
 (3, f"{words(N_BIG).capitalize()} times this year, it moved more than ten percent in a day.", f"{{{N_BIG}}} DAYS OVER 10%"),
 (3, "And it's still about half of its twenty twenty-one peak.", f"STILL {{−{abs(OFF_PK_I)}%}} FROM 2021"),
 (4, "For scale: Tesla's whole twenty twenty run was seven hundred forty-three percent. The S and P this year? " + SPX_SAY.capitalize() + ".", "TESLA 2020: {+743%}"),
 (5, "Would you buy it after a run like this? Tell me below. Not financial advice.", "WOULD YOU {BUY} NOW?"),
 (6, "Subscribe for the next one.", None),
]
SRC = {1: "YAHOO FINANCE · MRNA DAILY CLOSES · S&P 500 RANKING: YAHOO FINANCE, FINBOLD", 2: "AXIOS · PBS NEWSHOUR (AUG 19, 2026) · YAHOO FINANCE",
       3: "YAHOO FINANCE · DAILY AND WEEKLY CLOSES", 4: "YAHOO FINANCE · TSLA 2020, MRNA AND S&P 500 2026", 5: None}
PH_DIR = os.path.join(HERE, "photos")
NAS = "PHOTO: NIELSONCAETANOSALMERON · CC BY 4.0"; WST = "PHOTO: AJAY SURESH · CC BY 4.0"; NYSE = "PHOTO: JEFFREY ZELDMAN · CC BY 2.0"
PHOTOS = {0: ("nasdaq.jpg", NAS, 0.55), 1: ("nasdaq.jpg", NAS, 0.78), 2: ("wallst.jpg", WST, 0.78), 3: ("nyse.jpg", NYSE, 0.78),
          4: ("wallst.jpg", WST, 0.80), 5: ("nasdaq.jpg", NAS, 0.68)}
COVER_OPT = os.environ.get("COVER", "M1")
FINAL = "mrna_best_sp500_stock_2026_short.mp4"; COVER = f"cover_mrna_{COVER_OPT}.png"
SUB_PILL = "SUBSCRIBE"
