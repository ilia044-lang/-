
# ================= DATA =================
NAVY = (6, 15, 18); PANEL = (13, 25, 29); GRID = (30, 46, 50); MUTED = (150, 168, 170); WHITE = (246, 243, 236)
GOLD = (236, 190, 92); XRED = (226, 66, 66)
LV = json.load(open(os.path.join(HERE, "live.json")))
DAILY = LV["daily"]; LIVE = LV["live"]
def close_on(sym, d): return [c for dd, c in DAILY[sym] if dd == d][0]
def pct(sym): v = LIVE[sym]; return (v["price"] / v["prev"] - 1) * 100
SPX_NOW = LIVE["^GSPC"]["price"]; NDX_NOW = LIVE["^NDX"]["price"]; TNX_NOW = LIVE["^TNX"]["price"]
SPX_CH, NDX_CH, TNX_CH = pct("^GSPC"), pct("^NDX"), pct("^TNX")
LOW_D = "2026-12-15"; MON_D = "2026-12-21"
SPX_LOW = close_on("^GSPC", LOW_D); SPX_MON = close_on("^GSPC", MON_D); RUN = (SPX_MON / SPX_LOW - 1) * 100
_t = LIVE["^GSPC"]["t"]; _h, _m = int(_t[11:13]), int(_t[14:16])
ASOF_HM = f"{(_h - 1) % 12 + 1}:{_m:02d} {'PM' if _h >= 12 else 'AM'} ET"
ASOF_LINE = f"LIVE · DEC 22, 2026 · {ASOF_HM}"
# checks: the story rests on these
assert round(SPX_LOW, 2) == 6893.46 and round(SPX_MON, 2) == 7349.16 and round(RUN, 1) == 6.6
_s = [c for d, c in DAILY["^GSPC"] if "2026-12-15" <= d <= MON_D]
assert all(b > a for a, b in zip(_s, _s[1:])) and len(_s) == 5            # four straight up closes Dec 16-21
assert min(c for d, c in DAILY["^GSPC"] if "2026-12-01" <= d <= MON_D) == SPX_LOW
assert LIVE["^GSPC"]["t"][:10] == "2026-12-22"
DISCLAIMER = "EDUCATIONAL, NOT FINANCIAL ADVICE"; CAPW = 4; CAPSIZE = 66

def report():
    print(f"SPX now {SPX_NOW:,.2f} ({SPX_CH:+.2f}%) | NDX {NDX_NOW:,.2f} ({NDX_CH:+.2f}%) | 10y {TNX_NOW:.2f}% ({TNX_CH:+.2f}%) | {ASOF_LINE}")
    print(f"low {SPX_LOW:,.2f} -> Mon {SPX_MON:,.2f} = {RUN:+.2f}%")

def r1(x): return f"{abs(x):.1f}".rstrip("0").rstrip(".")
SPOK_SPX = {0.6: "six tenths", 0.7: "seven tenths", 0.8: "eight tenths", 0.5: "half a percent", 0.9: "nine tenths"}[round(abs(SPX_CH), 1)]
SPOK_NDX = "almost two" if 1.65 <= abs(NDX_CH) < 2 else {1.5: "one and a half", 1.6: "one point six"}.get(round(abs(NDX_CH), 1), r1(NDX_CH))
assert SPX_CH < 0 and NDX_CH < 0 and round(TNX_NOW) == 5

CAPFIX = [("nineteen fifty", "1950"), ("S and P 500", "S&P 500"), ("S and P", "S&P"), ("one point three percent", "1.3%"),
          ("six point six percent", "6.6%"), ("December fifteenth", "Dec 15"), ("eight thirty Eastern", "8:30 a.m. Eastern"),
          ("P C E", "PCE"), ("two tenths of a percent", "0.2%"), ("Three tenths", "0.3%"), ("down seven tenths", "down 0.7%"), ("down six tenths", "down 0.6%"), ("down eight tenths", "down 0.8%"),
          ("Nasdaq 100 almost two", "Nasdaq 100 almost 2%"),
          ("ten-year", "10-year"), ("five percent", "5%"), ("three years in four", "3 years in 4")]

# ================= SCRIPT =================
LINES = [
 (0, "Wall Street's most famous week hasn't even started.", None),
 (1, "The Santa Claus rally: the year's last five trading days, plus the first two of January.", "THE {SANTA CLAUS} RALLY"),
 (1, "This year, it starts Thursday.", "IT STARTS {THURSDAY}"),
 (2, "Since nineteen fifty, it has averaged one point three percent, and it's been up about three years in four.", "{+1.3%} ON AVERAGE"),
 (2, "If it fails, an old rhyme warns: bears may come to Broad and Wall.", "IF SANTA {FAILS}…"),
 (3, "Did we miss it? No. That was the warm-up: four up days, six point six percent off the December fifteenth low.", "MISSED IT? {NO.}"),
 (4, f"Today, a breather: the S and P down {SPOK_SPX}, the Nasdaq 100 {SPOK_NDX}, the ten-year at five percent.", "TODAY: {A BREATHER}"),
 (4, "And sentiment still reads fear.", "STILL {FEAR}"),
 (5, "Tomorrow at eight thirty Eastern: core P C E, the Fed's favorite inflation gauge.", "TOMORROW: {CORE PCE}"),
 (5, "Three tenths or hotter: the case for a January hike grows, yields climb, and Santa gets a headwind.", "{HOT} = HEADWIND"),
 (5, "Cooler, and the Fed can wait. The door stays open.", "{COOL} = DOOR OPEN"),
 (6, "Will Santa show up? Tell me below. Not financial advice.", "WILL {SANTA} SHOW UP?"),
 (7, "Subscribe so you don't miss it.", None),
]
SRC = {1: "NYSE HOLIDAY CALENDAR · STOCK TRADER'S ALMANAC", 2: "STOCK TRADER'S ALMANAC (S&P 500, SINCE 1950)",
       3: "YAHOO FINANCE · S&P 500 DAILY CLOSES", 4: "YAHOO FINANCE (LIVE) · CNN FEAR & GREED VIA BENZINGA",
       5: "BEA · MOTLEY FOOL · ADMIRALS (BANK FORECASTS)", 6: None}
PH_DIR = os.path.join(HERE, "photos")
TREE = "PHOTO: PRANEETH THALLA · CC BY-SA 4.0"
PHOTOS = {0: ("tree.jpg", TREE, 0.55), 1: ("tree.jpg", TREE, 0.78), 2: ("nyse.jpg", "PHOTO: JEFFREY ZELDMAN · CC BY 2.0", 0.74),
          3: ("wallst.jpg", "PHOTO: AJAY SURESH · CC BY 4.0", 0.74), 4: ("nyse.jpg", "PHOTO: JEFFREY ZELDMAN · CC BY 2.0", 0.76),
          5: ("wallst.jpg", "PHOTO: AJAY SURESH · CC BY 4.0", 0.78), 6: ("tree.jpg", TREE, 0.66)}
COVER_OPT = os.environ.get("COVER", "C1")
FINAL = f"santa_rally_dec22_short.mp4"; COVER = f"cover_santa_{COVER_OPT}.png"
SUB_PILL = "SUBSCRIBE"
