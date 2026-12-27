# ================= DATA =================
# Fed target range steps: federalreserve.gov/monetarypolicy/openmarket.htm (effective dates). SEP: Dec 9, 2026 projection table.
# Findings from the Dec 8-9 minutes (released Dec 30, 2 p.m. ET) and the post-release market moves come from fill.json.
NAVY = (8, 13, 26); PANEL = (16, 23, 38); GRID = (40, 50, 72); MUTED = (150, 160, 182); WHITE = (245, 246, 250)
GOLD = (236, 190, 92); XRED = (232, 70, 70)
RATES = json.load(open(os.path.join(HERE, "rates.json")))
assert RATES[-1] == ["2026-12-10", 4.0, 4.25] and RATES[-2] == ["2026-09-17", 3.75, 4.0] and RATES[-3][0] == "2025-12-11"
DOT27_SEP, DOT27_DEC = 4.1, 4.6                     # median end-2027 fed funds, Sep vs Dec SEP
NEXT_MTG = "JAN 26–27"
_FP = os.path.join(HERE, "fill.json")
FILL = json.load(open(_FP)) if os.path.exists(_FP) else None
DRAFT = FILL is None or FILL.get("draft", True)
F = FILL or {
    "draft": True, "odds": 85, "odds_src": "CME FEDWATCH · DEC 25 (RE-CHECK DEC 30)", "odds_said": "eighty-five",
    "findings": [
        {"say": "Finding one goes here, in plain words, from the minutes.", "head": "FINDING {ONE}", "kicker": "THE MINUTES SAY",
         "quote": "Exact quote from the minutes goes here, a short line.", "hl": "short line"},
        {"say": "Finding two goes here, in plain words.", "head": "FINDING {TWO}", "kicker": "THE MINUTES SAY",
         "quote": "Second exact quote from the minutes, also short.", "hl": "also short"},
    ],
    "moves_say": "After the release, stocks and yields moved. Numbers go here.",
    "moves": [["S&P 500", "SPX", -0.0, "%"], ["10-YEAR YIELD", "TNX", 0.00, "pt"], ["BITCOIN", "BTC", -0.0, "%"]],
    "moves_window": "2:00–2:30 P.M. ET", "moves_head": "THE {REACTION}",
}
ODDS = F["odds"]
ASOF_LINE = "FED MINUTES: DEC 30, 2026, 2 P.M. ET" + ("  ·  DRAFT" if DRAFT else "")
DISCLAIMER = "EDUCATIONAL, NOT FINANCIAL ADVICE"; CAPW = 4; CAPSIZE = 66

def report():
    print("DRAFT" if DRAFT else "FINAL", "| odds", ODDS, "|", F["odds_src"])
    for f in F["findings"]: print(" -", f["quote"])
    print(" moves", F["moves"])

CAPFIX = [("twenty twenty-seven", "2027"), ("four to four and a quarter percent", "4%–4.25%"), ("four point six", "4.6%"),
          ("four point one", "4.1%"), (F["odds_said"] + " percent", f"{ODDS}%"), ("twelve to zero", "12–0"), ("S and P", "S&P"),
          ("January twenty-seventh", "Jan 27"), ("December ninth", "Dec 9")]

# ================= SCRIPT =================
f1, f2 = F["findings"][:2]
LINES = [
 (0, f"The Fed's minutes are out, and traders now see a {F['odds_said']} percent chance of another hike in January.", None),
 (1, "On December ninth, the Fed hiked for the second time since September, twelve to zero, to four to four and a quarter percent.", "{2} HIKES SINCE SEPTEMBER"),
 (2, "Officials now see rates at four point six by the end of twenty twenty-seven. In September, they said four point one.", "2027 RATE: {4.6%}"),
 (3, f1["say"], f1["head"]),
 (4, f2["say"], f2["head"]),
 (5, F["moves_say"], F["moves_head"]),
 (6, f"Next decision: January twenty-seventh. Markets price {F['odds_said']} percent for a hike.", f"JAN HIKE: {{{ODDS}%}}"),
 (7, "Will the Fed hike again? Tell me below. Not financial advice.", "HIKE {AGAIN}?"),
 (8, "Subscribe for the next one.", None),
]
SRC = {1: "FEDERAL RESERVE · FOMC STATEMENTS, TARGET RANGE HISTORY", 2: "FEDERAL RESERVE · SUMMARY OF ECONOMIC PROJECTIONS, SEP 16 AND DEC 9, 2026",
       3: "FEDERAL RESERVE · FOMC MINUTES, DEC 8–9, 2026", 4: "FEDERAL RESERVE · FOMC MINUTES, DEC 8–9, 2026",
       5: "YAHOO FINANCE · INTRADAY, DEC 30, 2026", 6: F["odds_src"], 7: None}
PH_DIR = os.path.join(HERE, "photos")
FED = "PHOTO: FEDERAL RESERVE BUILDING · PUBLIC DOMAIN"; WST = "PHOTO: AJAY SURESH · CC BY 4.0"; NYSE = "PHOTO: JEFFREY ZELDMAN · CC BY 2.0"
PHOTOS = {0: ("eccles.jpg", FED, 0.6), 1: ("eccles.jpg", FED, 0.80), 2: ("eccles.jpg", FED, 0.80), 3: ("eccles.jpg", FED, 0.82),
          4: ("eccles.jpg", FED, 0.82), 5: ("nyse.jpg", NYSE, 0.80), 6: ("wallst.jpg", WST, 0.80), 7: ("eccles.jpg", FED, 0.72)}
COVER_OPT = os.environ.get("COVER", "F1")
FINAL = "fed_minutes_jan_hike_odds_short.mp4"; COVER = f"cover_fedmin_{COVER_OPT}.png"
SUB_PILL = "SUBSCRIBE"
