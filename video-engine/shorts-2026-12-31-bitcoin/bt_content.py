# ================= DATA (Yahoo: BTC-USD daily, UTC dates; ^GSPC daily) =================
NAVY = (8, 13, 26); PANEL = (16, 23, 38); GRID = (40, 50, 72); MUTED = (150, 160, 182); WHITE = (245, 246, 250)
GOLD = (236, 190, 92); XRED = (232, 70, 70); ORANGE = (247, 147, 26)
HI = json.load(open(os.path.join(HERE, "hist.json"))); LB = json.load(open(os.path.join(HERE, "btc_long.json")))
import datetime as _dt; _TODAY = _dt.datetime.now(_dt.timezone.utc).date().isoformat()
B = [(r[0], r[4]) for r in HI["BTC"] if r[0] < _TODAY]; BL = {r[0]: r[3] for r in HI["BTC"]}; G = [(r[0], r[4]) for r in HI["SPX"]]
B0 = [c for d, c in B if d == "2025-12-31"][0]; G0 = [c for d, c in G if d <= "2025-12-31"][-1]
NOW_D, BNOW = B[-1]; G_D, GNOW = G[-1]
BYTD = (BNOW / B0 - 1) * 100; GYTD = (GNOW / G0 - 1) * 100
Q0 = [c for d, c in B if d == "2026-09-30"][0]; BQ4 = (BNOW / Q0 - 1) * 100
LOW_D = min((d for d in BL if d >= "2026-01-01"), key=lambda d: BL[d]); LOW = BL[LOW_D]
Y24 = [c for d, c in LB if d == "2024-12-31"][0]; Y25 = (B0 / Y24 - 1) * 100
assert round(B0) == 87509 and BYTD < -35 and round(GYTD, 1) == 8.6 and Y25 < 0 and LOW_D == "2026-12-05" and round(LOW) == 40864
assert BNOW < B0                                       # 2026 still a losing year as of NOW_D
_MO = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
ASOF_TXT = f"{_MO[int(NOW_D[5:7]) - 1]} {int(NOW_D[8:])}"
ASOF_LINE = f"BTC: {ASOF_TXT}, 2026 (UTC CLOSE) · S&P 500: DEC 24 CLOSE"
DISCLAIMER = "EDUCATIONAL, NOT FINANCIAL ADVICE"; CAPW = 4; CAPSIZE = 66

def report():
    print(f"BTC {B0:,.0f} (2025-12-31) -> {BNOW:,.0f} ({NOW_D}) = {BYTD:+.1f}% | 2025 {Y25:+.1f}% | Q4 {BQ4:+.1f}% | low {LOW:,.0f} {LOW_D}")
    print(f"SPX {G0:,.2f} -> {GNOW:,.2f} ({G_D}) = {GYTD:+.2f}%")

_U = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
_T = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
def words(n):
    n = int(n)
    if n < 20: return _U[n]
    if n < 100: return _T[n // 10] + ("" if n % 10 == 0 else "-" + _U[n % 10])
    if n < 1000: return _U[n // 100] + " hundred" + ("" if n % 100 == 0 else " " + words(n % 100))
    return words(n // 1000) + " thousand" + ("" if n % 1000 == 0 else " " + words(n % 1000))
BY_I = round(abs(BYTD)); NOWK = round(BNOW / 1000); Q4_I = round(abs(BQ4))
NEAR = "near" if abs(BNOW / 1000 - NOWK) < 0.35 else ("just over" if BNOW / 1000 > NOWK else "just under")
CAPFIX = [("twenty twenty-six", "2026"), ("twenty twenty-three", "2023"), ("eighty-seven thousand five hundred dollars", "$87,500"),
          (words(NOWK) + " thousand", f"${NOWK},000"), (words(BY_I) + " percent", f"{BY_I}%"), ("S and P", "S&P"), ("eight and a half percent", "8.6%"),
          (words(Q4_I) + " percent", f"{Q4_I}%"), ("October first", "Oct 1"), ("forty-one thousand", "$41,000"), ("December fifth", "Dec 5"), ("artificial intelligence", "AI")]

# ================= SCRIPT =================
LINES = [
 (0, "Bitcoin is about to do something it has never done: lose money two years in a row.", None),
 (1, f"It started twenty twenty-six at eighty-seven thousand five hundred dollars. Now it's {NEAR} {words(NOWK)} thousand.", f"$87,509 → {{${BNOW:,.0f}}}"),
 (1, f"That's down {words(BY_I)} percent.", f"BITCOIN {{−{BY_I}%}}"),
 (2, "Same year, the S and P 500 is up eight and a half percent.", f"S&P 500 {{+{GYTD:.1f}%}}"),
 (2, f"And since October first alone, Bitcoin has lost {words(Q4_I)} percent.", f"SINCE OCT 1: {{−{Q4_I}%}}"),
 (3, "What hit it? The Fed hiked in September and again in December, its first hikes since twenty twenty-three.", "WHAT {HIT} IT?"),
 (3, "Money left Bitcoin funds. And in December, a scare that artificial intelligence could crack its encryption.", "WHAT {HIT} IT?"),
 (4, "The low came on December fifth: under forty-one thousand.", f"LOW: {{${LOW:,.0f}}}"),
 (5, "Two red years in a row, or a January bounce? Tell me below. Not financial advice.", "{2} RED YEARS?"),
 (6, "Subscribe for the next one.", None),
]
SRC = {1: "YAHOO FINANCE · BTC-USD DAILY CLOSES (UTC)", 2: "YAHOO FINANCE · BTC-USD AND S&P 500 DAILY CLOSES",
       3: "FEDERAL RESERVE (SEP 16, DEC 9) · DECRYPT · BLOOMBERG", 4: "YAHOO FINANCE · BTC-USD DAILY LOW", 5: None}
PH_DIR = os.path.join(HERE, "photos")
WST = "PHOTO: AJAY SURESH · CC BY 4.0"; NYSE = "PHOTO: JEFFREY ZELDMAN · CC BY 2.0"; FED = "PHOTO: FEDERAL RESERVE BUILDING · PUBLIC DOMAIN"
PHOTOS = {0: ("wallst.jpg", WST, 0.6), 1: ("wallst.jpg", WST, 0.80), 2: ("nyse.jpg", NYSE, 0.80), 3: ("eccles.jpg", FED, 0.78),
          4: ("wallst.jpg", WST, 0.80), 5: ("nyse.jpg", NYSE, 0.70)}
COVER_OPT = os.environ.get("COVER", "B1")
FINAL = "bitcoin_vs_sp500_2026_short.mp4"; COVER = f"cover_btc_{COVER_OPT}.png"
SUB_PILL = "SUBSCRIBE"
