# ================= DATA (Yahoo daily closes: hist.json Nov-Dec 2026, longhist ^GSPC since 1950) =================
NAVY = (8, 13, 26); PANEL = (16, 23, 38); GRID = (40, 50, 72); MUTED = (150, 160, 182); WHITE = (245, 246, 250)
GOLD = (236, 190, 92); XRED = (232, 70, 70)
HI = json.load(open(os.path.join(HERE, "hist.json")))
def ser(sym): return [(r[0], r[4]) for r in HI[sym]]
def close_on(sym, d): return [c for dd, c in ser(sym) if dd == d][0]
LONG = [(r[0], r[1]) for r in json.load(open(os.path.join(HERE, "..", "mw26", "v2", "longhist.json")))["^GSPC"]]
def santa_windows():
    """Santa window per year Y: last 5 sessions of Dec Y + first 2 of Jan Y+1, measured from the close before it."""
    out = {}
    for y in range(1950, 2026):
        dec = [i for i, (d, c) in enumerate(LONG) if d.startswith(f"{y}-12")]; jan = [i for i, (d, c) in enumerate(LONG) if d.startswith(f"{y + 1}-01")]
        if len(dec) < 6 or len(jan) < 2: continue
        i0 = dec[-6]; i1 = jan[1]; out[y] = (LONG[i1][1] / LONG[i0][1] - 1) * 100
    return out
SW = santa_windows(); UP = sum(v > 0 for v in SW.values()); NW = len(SW); AVG = sum(SW.values()) / NW
assert (UP, NW) == (58, 76) and round(AVG, 1) in (1.2, 1.3)
assert SW[2023] < 0 and SW[2024] < 0 and SW[2025] < 0 and SW[2022] > 0          # 3 misses in a row, 2022 was up
D23, D24 = "2026-12-23", "2026-12-24"
SPX = close_on("^GSPC", D24); DAY1 = (SPX / close_on("^GSPC", D23) - 1) * 100
REC_D, REC = max([r for r in LONG if r[0] < D24], key=lambda r: r[1])
OFF_REC = (SPX / REC - 1) * 100; TNX = close_on("^TNX", D24)
assert round(SPX) == 7431 and round(DAY1, 1) == 0.7 and REC_D == "2026-10-06" and round(OFF_REC) == -5 and 4.95 <= TNX <= 5.05
ASOF_LINE = "PRICES: DEC 24, 2026 CLOSE (LAST SESSION)"
DISCLAIMER = "EDUCATIONAL, NOT FINANCIAL ADVICE"; CAPW = 4; CAPSIZE = 66

def report():
    print(f"Santa: up {UP}/{NW}, avg {AVG:+.2f}% | 2023 {SW[2023]:+.2f} 2024 {SW[2024]:+.2f} 2025 {SW[2025]:+.2f}")
    print(f"SPX Dec24 {SPX:,.2f} day1 {DAY1:+.2f}% | record {REC:,.2f} {REC_D} -> {OFF_REC:+.2f}% | 10y {TNX:.2f}%")

CAPFIX = [("nineteen fifty", "1950"), ("S and P", "S&P"), ("fifty-eight times out of seventy-six", "58 times out of 76"),
          ("twenty twenty-three", "2023"), ("twenty twenty-four", "2024"), ("twenty twenty-five", "2025"), ("twenty twenty-six", "2026"),
          ("seven tenths of a percent", "0.7%"), ("seven thousand four hundred thirty-one", "7,431"), ("five percent", "5%"),
          ("two-, five- and seven-year", "2-, 5- and 7-year"), ("ten-year", "10-year"), ("two p.m. Eastern", "2 p.m. ET"), ("twelve to zero", "12 to 0"),
          ("Six sessions", "6 sessions"), ("three years", "3 years")]

# ================= SCRIPT =================
LINES = [
 (0, "Santa has missed three years in a row. Year four started Thursday.", None),
 (1, "The Santa Claus rally is the last five trading days of the year, plus the first two of January.", "THE {SANTA} WINDOW"),
 (2, "Since nineteen fifty, the S and P rose in that window fifty-eight times out of seventy-six.", "UP {58} OF 76 YEARS"),
 (2, "Then it missed twenty twenty-three, twenty twenty-four, and twenty twenty-five.", "{3} MISSES IN A ROW"),
 (3, "Day one was Christmas Eve. The S and P rose seven tenths of a percent, to seven thousand four hundred thirty-one.", "DAY 1: {+0.7%}"),
 (3, "That's still about five percent below its October record.", "{−5%} FROM THE RECORD"),
 (4, "Six sessions left. Monday and Tuesday, the Treasury sells two-, five- and seven-year notes.", "{6} SESSIONS LEFT"),
 (4, "With the ten-year near five percent, weak demand could push yields higher.", "10-YEAR AT {5%}"),
 (5, "Wednesday at two p.m. Eastern: minutes from the Fed meeting that hiked rates twelve to zero.", "WEDNESDAY: {FED MINUTES}"),
 (5, "Thursday is the last session of twenty twenty-six, a full day for stocks. Friday is New Year's Day. Markets are closed.", "FRIDAY: {CLOSED}"),
 (6, "Will Santa show up this time? Tell me below. Not financial advice.", "WILL {SANTA} SHOW UP?"),
 (7, "Subscribe so you don't miss it.", None),
]
SRC = {1: "NYSE HOLIDAY CALENDAR · STOCK TRADER'S ALMANAC", 2: "MY CALCULATION · S&P 500 DAILY CLOSES SINCE 1950 (YAHOO FINANCE)",
       3: "YAHOO FINANCE · S&P 500 DAILY CLOSES", 4: "U.S. TREASURY AUCTION SCHEDULE · YAHOO FINANCE (^TNX)",
       5: "FEDERAL RESERVE CALENDAR · NYSE HOLIDAYS", 6: None}
PH_DIR = os.path.join(HERE, "photos")
TREE = "PHOTO: PRANEETH THALLA · CC BY-SA 4.0"; NYSE = "PHOTO: JEFFREY ZELDMAN · CC BY 2.0"; WST = "PHOTO: AJAY SURESH · CC BY 4.0"
FED = "PHOTO: FEDERAL RESERVE BUILDING · PUBLIC DOMAIN"
PHOTOS = {0: ("tree.jpg", TREE, 0.55), 1: ("tree.jpg", TREE, 0.78), 2: ("nyse.jpg", NYSE, 0.76), 3: ("wallst.jpg", WST, 0.76),
          4: ("wallst.jpg", WST, 0.80), 5: ("eccles.jpg", FED, 0.74), 6: ("tree.jpg", TREE, 0.68)}
COVER_OPT = os.environ.get("COVER", "W1")
FINAL = "week_ahead_dec28_santa_short.mp4"; COVER = f"cover_week_ahead_{COVER_OPT}.png"
SUB_PILL = "SUBSCRIBE"
