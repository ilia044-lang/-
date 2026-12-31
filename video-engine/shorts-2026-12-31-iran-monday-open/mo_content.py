# ================= DATA =================
# History: Yahoo daily closes (hist.json; futures re-dated to their trading session). Today: Yahoo live quotes (live.json).
NAVY = (8, 13, 26); PANEL = (16, 23, 38); GRID = (40, 50, 72); MUTED = (150, 160, 182); WHITE = (245, 246, 250)
GOLD = (236, 190, 92); XRED = (232, 70, 70); SKY = (110, 170, 255); OIL = (240, 140, 60)
import datetime as _dt, bisect as _bs
HI = json.load(open(os.path.join(HERE, "hist.json"))); I = {k: dict(v) for k, v in HI.items()}; K = {k: sorted(v) for k, v in I.items()}
def on(sym, d):
    ks = K[sym]; return I[sym][ks[_bs.bisect_right(ks, d) - 1]]
def pct(sym, a, b): return (on(sym, b) / on(sym, a) - 1) * 100
LV = json.load(open(os.path.join(HERE, "live.json")))
_ET = _dt.timezone(_dt.timedelta(hours=-5))
OIL_T = (LV["CL=F"]["price"] / LV["CL=F"]["prev"] - 1) * 100; OIL_P = LV["CL=F"]["price"]
TNX_T = LV["^TNX"]["price"]; TNX_PREV = LV["^TNX"]["prev"]; SPX_T = (LV["^GSPC"]["price"] / LV["^GSPC"]["prev"] - 1) * 100
_lt = _dt.datetime.fromtimestamp(max(v["t"] for v in LV.values()), _ET); _h = _lt.hour % 12 or 12
LIVE_TXT = f"DEC 31, {_h}:{_lt.minute:02d} {'A.M.' if _lt.hour < 12 else 'P.M.'} ET"
# First trading day after each weekend strike (Friday close -> Monday close)
M25 = ("2025-06-20", "2025-06-23"); M26 = ("2026-02-27", "2026-03-02")
H25 = {"OIL": -7.2, "S&P 500": pct("^GSPC", *M25), "HOMEBUILDERS": pct("ITB", *M25), "10-YR (BP)": (on("^TNX", M25[1]) - on("^TNX", M25[0])) * 100}   # oil: AP, Jun 23 2025
H26 = {"OIL": pct("CL=F", *M26), "S&P 500": pct("^GSPC", *M26), "HOMEBUILDERS": pct("ITB", *M26), "10-YR (BP)": (on("^TNX", M26[1]) - on("^TNX", M26[0])) * 100}
W0, WL = "2026-02-27", "2026-03-30"
MONTH = [("HOMEBUILDERS", "ITB", pct("ITB", W0, WL)), ("SMALL CAPS", "IWM", pct("IWM", W0, WL)), ("TECH", "QQQ", pct("QQQ", W0, WL)), ("ENERGY", "XLE", pct("XLE", W0, WL))]
T26 = on("^TNX", W0); T25 = on("^TNX", M25[0])
assert 0.9 < H25["S&P 500"] < 1.1 and 0 < H26["S&P 500"] < 0.1 and 6 < H26["OIL"] < 6.6 and -3 < H26["HOMEBUILDERS"] < -2
assert [round(x[2]) for x in MONTH] == [-18, -8, -8, 11] and round(T26, 2) == 3.96 and round(T25, 2) == 4.38
assert TNX_T > 5 and OIL_T > 0
_OW = {4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight"}
OIL_SAY = _OW[round(OIL_T)]; TNX_R = round(TNX_T, 1); TNX_SAY = "five" if round(TNX_R * 10) % 10 == 0 else "five point " + {1: "one", 2: "two", 3: "three", 4: "four"}[round(TNX_R * 10) % 10]
ASOF_LINE = f"TODAY: {LIVE_TXT} · HISTORY: YAHOO CLOSES"
DISCLAIMER = "EDUCATIONAL, NOT FINANCIAL ADVICE"; CAPW = 4; CAPSIZE = 66

def report():
    print(f"today oil {OIL_P} {OIL_T:+.1f}% | 10y {TNX_PREV}->{TNX_T} | spx {SPX_T:+.2f}% | {LIVE_TXT}")
    print("Jun 23 2025", {k: round(v, 2) for k, v in H25.items()}); print("Mar 2 2026", {k: round(v, 2) for k, v in H26.items()})
    print("month", [(a, round(c, 1)) for a, b, c in MONTH], "10y then", round(T25, 2), round(T26, 2))

CAPFIX = [("S and P", "S&P"), ("twenty twenty-five", "2025"), ("twenty twenty-six", "2026"), (OIL_SAY + " percent", f"{round(OIL_T)}%"),
          (TNX_SAY + " percent", f"{TNX_R:g}%"), ("ten-year", "10-year"), ("seven percent", "7%"), ("rose one", "rose 1%"), ("six percent", "6%"),
          ("fell two", "fell 2%"), ("four percent", "4%"), ("eighteen percent", "18%"), ("eleven", "11%")]

# ================= SCRIPT =================
LINES = [
 (0, "If the US strikes Iran again this weekend, how could Wall Street open on Monday?", None),
 (1, f"Today, on just a report of new strikes, oil jumped {OIL_SAY} percent, and the ten-year yield hit {TNX_SAY} percent.", f"TODAY: OIL {{+{OIL_T:.1f}%}}"),
 (2, "History has two Mondays. June twenty twenty-five: oil fell seven percent, and stocks rose one.", "MONDAY 1: {S&P +1%}"),
 (3, "March twenty twenty-six: oil jumped six percent. Stocks were flat. Homebuilders fell two.", "MONDAY 2: {OIL +6%}"),
 (4, "What's different now? Back then, the ten-year was under four and a half percent. Today it's above five.", f"10-YEAR: {{{TNX_T:.2f}%}}"),
 (5, "So if a strike pushes oil up, yields can rise with it. That squeezes what runs on cheap money.", "THE {SQUEEZE}"),
 (5, "In the month after the last strikes, homebuilders fell eighteen percent. Small caps and tech, eight. Energy rose eleven.", "THE {SQUEEZE}"),
 (6, "That's a scenario, not a forecast. Nothing has happened yet. Would you hedge before the weekend, or wait for Monday? Tell me below. Not financial advice.", "HEDGE OR {WAIT}?"),
 (7, "Subscribe for the next one.", None),
]
SRC = {1: "YAHOO LIVE QUOTES · NEWS: CNBC, QUARTZ (DEC 31)", 2: "HISTORY · OIL: AP · S&P, ITB, 10-YR: YAHOO CLOSES JUN 20 → 23, 2025",
       3: "HISTORY · YAHOO CLOSES FEB 27 → MAR 2, 2026", 4: "YAHOO FINANCE · 10-YEAR TREASURY YIELD", 5: "HISTORY · YAHOO CLOSES FEB 27 → MAR 30, 2026 (ITB, IWM, QQQ, XLE)", 6: None}
PH_DIR = os.path.join(HERE, "photos")
WST = "PHOTO: AJAY SURESH · CC BY 4.0"; NYSE = "PHOTO: JEFFREY ZELDMAN · CC BY 2.0"
PHOTOS = {0: ("nyse.jpg", NYSE, 0.6), 1: ("wallst.jpg", WST, 0.80), 2: ("nyse.jpg", NYSE, 0.80), 3: ("wallst.jpg", WST, 0.80),
          4: ("nyse.jpg", NYSE, 0.80), 5: ("wallst.jpg", WST, 0.80), 6: ("nyse.jpg", NYSE, 0.72)}
COVER_OPT = os.environ.get("COVER", "M1")
FINAL = "iran_strike_monday_open_short.mp4"; COVER = f"cover_monday_{COVER_OPT}.png"
SUB_PILL = "SUBSCRIBE"
