# ================= DATA (Yahoo daily OHLC -> hist_nv.json via fetch_nv.py) =================
H = json.load(open(os.path.join(HERE, "hist_nv.json")))
def bars(sym, d0, d1=None):
    d1 = d1 or LATEST
    return [dict(d=r[0], o=r[1], h=r[2], l=r[3], c=r[4]) for r in H[sym] if d0 <= r[0] <= d1 and r[4]]
def close_on(sym, d): return [r for r in H[sym] if r[0] == d][0][4]
def prev_close(sym, d): return [r for r in H[sym] if r[0] < d][-1][4]

# The story is anchored on the Dec 15 close; LATEST is the newest close used for the "bounce" line (SWAP on Friday).
STORY = "2026-12-15"
LATEST = os.environ.get("LATEST", "2026-12-17")
REC_D = "2026-10-06"; REC = close_on("NVDA", REC_D); LOWC = close_on("NVDA", STORY)
SHARES = 24.0e9                                                       # 10-Q cover (Dec 9, 2026): ~24.0B shares as of Dec 7
DROP = (LOWC / REC - 1) * 100; LOST_T = (REC - LOWC) * SHARES / 1e12
JUMP = (close_on("NVDA", "2026-11-23") / close_on("NVDA", "2026-11-20") - 1) * 100; PRE_JUMP = close_on("NVDA", "2026-11-20")
DJI25 = close_on("^DJI", "2025-12-31"); DJI_ST = close_on("^DJI", STORY); DJI_YTD = (DJI_ST / DJI25 - 1) * 100
LAT_C = close_on("NVDA", LATEST); LAT_CH = (LAT_C / prev_close("NVDA", LATEST) - 1) * 100
assert round(REC, 2) == 239.24 and round(LOWC, 2) == 119.22 and round(DROP) == -50 and round(LOST_T, 1) == 2.9
assert round(JUMP) == 31 and round(DJI_ST, 2) == 47713.51 and round(DJI_YTD, 1) == -0.7
assert close_on("^DJI", "2026-12-14") > DJI25                         # the 2026 gain existed the day before
assert close_on("NVDA", STORY) < PRE_JUMP                            # "by Tuesday, every cent of it was gone" (Dec 15 close)
WED_CH = (close_on("NVDA", "2026-12-16") / LOWC - 1) * 100
BOUNCE = (LAT_C / LOWC - 1) * 100; FROM_REC = (LAT_C / REC - 1) * 100
NOV24_DOWN = close_on("NVDA", "2026-11-24") < close_on("NVDA", "2026-11-23")   # the Nov 23 jump did not hold
assert min(r[4] for r in H["NVDA"] if REC_D <= r[0] <= LATEST) == LOWC, "Dec 15 is no longer the lowest close"

# ---- SWAP block: the only lines that change on Friday morning (set LATEST, then rewrite these to match the data) ----
DAYNAME = {"2026-12-16": "Wednesday", "2026-12-17": "Thursday"}[LATEST]
SWAP_LINE = "Then it turned. Wednesday, up three point four percent. Thursday, up almost twelve."   # Dec 16 +3.4%, Dec 17 +11.75%
SWAP_HEAD = "THURSDAY: {+11.8%}"
assert LATEST == "2026-12-17" and round(WED_CH, 1) == 3.4 and round(LAT_CH, 2) == 11.75 and round(LAT_C, 2) == 137.77
assert round(BOUNCE, 1) == 15.6 and round(FROM_REC) == -42 and NOV24_DOWN
ASOF = {"2026-12-16": "DEC 16, 2026", "2026-12-17": "DEC 17, 2026"}[LATEST]
# SPY holdings file (State Street, "Holdings: As of 15-Dec-2026"), top 5 by weight
SPY_TOP5 = [("AAPL", 8.023515), ("MSFT", 5.260891), ("NVDA", 4.84112), ("AMZN", 4.1313), ("AVGO", 2.793791)]
DISCLAIMER = "EDUCATIONAL, NOT FINANCIAL ADVICE"; CAPW = 4; CAPSIZE = 70

def report():
    print(f"record {REC_D} {REC:.2f} | story close {STORY} {LOWC:.2f} | drop {DROP:.2f}% | lost ${LOST_T:.2f}T | days {(__import__('datetime').date(2026,12,15)-__import__('datetime').date(2026,10,6)).days}")
    print(f"Nov 23 jump {JUMP:.2f}% from {PRE_JUMP:.2f} | Dow {DJI_ST:,.2f} vs 2025 close {DJI25:,.2f} = {DJI_YTD:.2f}%")
    print(f"LATEST {LATEST} close {LAT_C:.2f} ({LAT_CH:+.2f}%), still under pre-jump {PRE_JUMP:.2f}: {LAT_C < PRE_JUMP}")

CAPFIX = [("two point nine trillion dollars", "$2.9 trillion"), ("seventy days", "70 days"), ("October sixth", "October 6"),
          ("two thirty-nine", "$239"), ("one nineteen", "$119"), ("December ninth", "December 9"), ("thirty-one percent", "31%"),
          ("November twenty-third", "November 23"), ("S and P 500", "S&P 500"), ("twenty twenty-six", "2026"),
          ("three point four percent", "3.4%"), ("up almost twelve", "up almost 12%"), ("almost sixteen percent", "almost 16%"),
          ("forty-two percent", "42%")]

# ================= SCRIPT (from the channels manager; changes after the checks are listed in UPLOAD.md) =================
LINES = [
 (0, "Nvidia just lost two point nine trillion dollars. In seventy days.", None),
 (1, "October sixth, a record close at two thirty-nine. This Tuesday, one nineteen.", "RECORD {$239} → {$119}"),
 (1, "Half the company, gone.", "HALF THE VALUE, | {GONE}"),
 (2, "And it's not just AI fear. In its own December ninth filing, Nvidia said its board is running an independent investigation into CEO Jensen Huang and a former top executive.", "NVIDIA'S OWN | {SEC FILING}"),
 (2, "It also warned that export-control fines could be material.", "FINES COULD BE | {MATERIAL}"),
 (3, "Remember the thirty-one percent jump on November twenty-third? By Tuesday, every cent of it was gone.", "NOV 23: {+31%} | ALL {GONE}"),
 (4, "Why this is your money too: own QQQ or an S and P 500 fund, and you own Nvidia.", "YOUR {INDEX FUND} | OWNS NVIDIA"),
 (4, "The day it closed at one nineteen, the Dow wiped out its entire twenty twenty-six gain.", "DOW: 2026 GAIN | {WIPED OUT}"),
 (5, SWAP_LINE, SWAP_HEAD),
 (5, "That's almost sixteen percent off the low in two days. Still forty-two percent below the record.", "{+16%} IN 2 DAYS, | STILL {−42%}"),
 (5, "So, now what? The last big jump, in November, didn't hold. Will this one?", "WILL THE {BOUNCE} | HOLD?"),
 (6, "Would you buy this bounce, or stay away? Tell me below.", "{BUY} OR | {STAY AWAY}?"),
 (6, "Not financial advice.", "{BUY} OR | {STAY AWAY}?"),
 (6, "The full week is in Saturday's Market Week.", "FULL WEEK: | {SATURDAY}"),
 (7, "Subscribe so you don't miss it.", None),
]
SRC = {1: "YAHOO FINANCE · NVDA DAILY CLOSES", 2: None,
       3: "YAHOO FINANCE · NVDA DAILY OHLC", 4: None,
       5: "YAHOO FINANCE · NVDA DAILY OHLC", 6: None}
PH_DIR = os.path.join(HERE, "photos")
PHOTOS = {0: ("nvda.jpg", "PHOTO: COOLCAESAR · CC BY-SA 4.0", 0.50), 1: ("nvda.jpg", "PHOTO: COOLCAESAR · CC BY-SA 4.0", 0.70),
          2: ("dc.jpg", "PHOTO: SWILSONMC · CC BY-SA 3.0", 0.70), 3: ("nasdaq.jpg", "PHOTO: NIELSONCAETANOSALMERON · CC BY 4.0", 0.68),
          4: ("wallst.jpg", "PHOTO: AJAY SURESH · CC BY 4.0", 0.68), 5: ("nyse.jpg", "PHOTO: JEFFREY ZELDMAN · CC BY 2.0", 0.68),
          6: ("nasdaq.jpg", "PHOTO: NIELSONCAETANOSALMERON · CC BY 4.0", 0.62)}
FINAL = "nvidia_weekly_brief_dec18_short.mp4"; COVER = "cover_nvidia_weekly_brief_dec18.png"
SUB_PILL = "SUBSCRIBE"
