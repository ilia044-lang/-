# ================= DATA (Yahoo: ^GSPC since 1950, ^DJI since 1992; daily closes) =================
NAVY = (8, 13, 26); PANEL = (16, 23, 38); GRID = (40, 50, 72); MUTED = (150, 160, 182); WHITE = (245, 246, 250)
GOLD = (236, 190, 92); XRED = (232, 70, 70); SKY = (110, 170, 255)
import datetime as _dt
_ETN = _dt.datetime.now(_dt.timezone(_dt.timedelta(hours=-5))); _CUT = _ETN.date().isoformat() if (_ETN.hour, _ETN.minute) >= (16, 5) else (_ETN.date() - _dt.timedelta(days=1)).isoformat()
HI = json.load(open(os.path.join(HERE, "hist.json")))
G = [(d, c) for d, c in HI["^GSPC"] if d <= _CUT]; DJ = [(d, c) for d, c in HI["^DJI"] if d <= _CUT]
def mas(rows):
    c = np.array([v for _, v in rows]); cs = np.concatenate([[0], np.cumsum(c)])
    m50 = np.full(len(c), np.nan); m200 = np.full(len(c), np.nan)
    m50[49:] = (cs[50:] - cs[:-50]) / 50; m200[199:] = (cs[200:] - cs[:-200]) / 200
    return m50, m200
def deaths(rows, m50, m200):
    return [i for i in range(200, len(rows)) if m50[i - 1] >= m200[i - 1] and m50[i] < m200[i]]
G50, G200 = mas(G); D50, D200 = mas(DJ)
GD = deaths(G, G50, G200); DD = deaths(DJ, D50, D200)
GDd = [G[i][0] for i in GD]; DDd = [DJ[i][0] for i in DD]
SAME = sorted(set(GDd) & set(DDd)); CROSS_D = "2026-12-29"
assert SAME == [CROSS_D] and DJ[0][0] <= "1992-01-31", SAME       # the only same-day pair in the Dow's Yahoo history
ix = {d: i for i, (d, _) in enumerate(G)}
def year_after(d):
    i = ix[d]; return (G[i + 252][0], (G[i + 252][1] / G[i][1] - 1) * 100) if i + 252 < len(G) else None
HIST = [(d, year_after(d)) for d in GDd if "1980-01-01" <= d < CROSS_D]
HIST = [(d, r[1]) for d, r in HIST if r]
N_HIST = len(HIST); N_UP = sum(1 for _, r in HIST if r > 0)
A25 = "2025-04-14"; D07 = "2007-12-21"
A25_END, A25_R = year_after(A25); D07_END, D07_R = year_after(D07)
assert A25 in GDd and D07 in GDd and N_HIST == 22 and N_UP == 18 and 29.5 <= A25_R < 30.6 and -41.5 < D07_R <= -40.5, (N_HIST, N_UP, A25_R, D07_R)
LAST_D, GNOW = G[-1]
_MO = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
def mdy(d): return f"{_MO[int(d[5:7]) - 1]} {int(d[8:])}, {d[:4]}"
ASOF_LINE = f"S&P 500 · DOW: {_MO[int(LAST_D[5:7]) - 1]} {int(LAST_D[8:])} CLOSE"
DISCLAIMER = "EDUCATIONAL, NOT FINANCIAL ADVICE"; CAPW = 4; CAPSIZE = 66

def report():
    print("cut", _CUT, "| last", LAST_D, round(GNOW, 2), "| same-day crosses:", SAME)
    i = ix[CROSS_D]; print(f"Dec 29: S&P 50d {G50[i]:.1f} 200d {G200[i]:.1f} | Dow 50d {D50[DJ.index((CROSS_D, dict(DJ)[CROSS_D]))]:.0f}")
    print(f"Apr 14 2025 -> {A25_END}: {A25_R:+.1f}% | Dec 21 2007 -> {D07_END}: {D07_R:+.1f}% | since 1980: {N_UP}/{N_HIST} higher")
    print("losers:", [(d, round(r, 1)) for d, r in HIST if r <= 0])

CAPFIX = [("S and P", "S&P"), ("nineteen ninety-three", "1993"), ("fifty-day", "50-day"), ("two-hundred-day", "200-day"),
          ("twenty twenty-five", "2025"), ("thirty percent", "30%"), ("two thousand seven", "2007"), ("forty-one percent", "41%"),
          ("twenty-two", "22"), ("nineteen eighty", "1980"), ("in eighteen", "in 18")]

# ================= SCRIPT =================
LINES = [
 (0, "On Tuesday, the S and P 500 and the Dow flashed a death cross on the same day.", None),
 (1, "In daily data back to nineteen ninety-three, that never happened before.", "SAME DAY. {FIRST} TIME."),
 (2, "A death cross is when the fifty-day average drops below the two-hundred-day.", "50-DAY {BELOW} 200-DAY"),
 (2, "Sounds scary. Headlines love it.", "50-DAY {BELOW} 200-DAY"),
 (3, "The last one came in April twenty twenty-five. A year later, the S and P was up about thirty percent.", "APRIL 2025: {+30%}"),
 (4, "The one in December two thousand seven? A year later, the index was down forty-one percent.", "DEC 2007: {−41%}"),
 (4, "Same signal. Opposite endings.", "SAME {SIGNAL}"),
 (5, "We counted twenty-two death crosses since nineteen eighty with a full year after. The S and P was higher a year later in eighteen.", "{18} OF 22 HIGHER"),
 (5, "So the signal alone won't tell you where the market goes. What it can do is scare you out at the worst time.", "{18} OF 22 HIGHER"),
 (6, "Would you sell on a death cross, or hold? Tell me in the comments. Not financial advice.", "SELL OR {HOLD}?"),
 (7, "Subscribe. Every Friday.", None),
]
SRC = {1: "MARKET MIND CALCULATION · YAHOO FINANCE DAILY CLOSES", 2: "YAHOO FINANCE · S&P 500 DAILY CLOSES · 50- AND 200-DAY AVERAGES",
       3: "YAHOO FINANCE · S&P 500 · 252 TRADING DAYS AFTER THE CROSS", 4: "YAHOO FINANCE · S&P 500 · 252 TRADING DAYS AFTER THE CROSS",
       5: "MARKET MIND COUNT · S&P 500 DAILY CLOSES, 1980–2026", 6: None}
PH_DIR = os.path.join(HERE, "photos")
WST = "PHOTO: AJAY SURESH · CC BY 4.0"; NYSE = "PHOTO: JEFFREY ZELDMAN · CC BY 2.0"
PHOTOS = {0: ("wallst.jpg", WST, 0.6), 1: ("nyse.jpg", NYSE, 0.80), 2: ("wallst.jpg", WST, 0.80), 3: ("nyse.jpg", NYSE, 0.80),
          4: ("wallst.jpg", WST, 0.80), 5: ("nyse.jpg", NYSE, 0.80), 6: ("wallst.jpg", WST, 0.72)}
COVER_OPT = os.environ.get("COVER", "D3")
FINAL = "sp500_death_cross_short.mp4"; COVER = f"cover_dcross_{COVER_OPT}.png"
SUB_PILL = "SUBSCRIBE"
