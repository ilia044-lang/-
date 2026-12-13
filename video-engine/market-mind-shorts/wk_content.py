# ================= DATA (Yahoo daily closes, fetched Dec 13, 2026) =================
H = json.load(open(os.path.join(HERE, "hist.json")))
def ser(sym, d0):
    r = [(d, c) for d, c, _ in H[sym] if d >= d0]; return [d for d, _ in r], [c for _, c in r]
SD, SC = ser("^GSPC", "2026-09-01")
SPX_ALL = H["^GSPC"]; HI_D, HI_C = max(((d, c) for d, c, _ in SPX_ALL), key=lambda x: x[1])
LAST = SC[-1]; PREV_W = [c for d, c in zip(SD, SC) if d <= "2026-12-04"][-1]
WEEK = (LAST / PREV_W - 1) * 100; OFF_HI = (LAST / HI_C - 1) * 100; CORR = HI_C * 0.9; TO_CORR = (CORR / LAST - 1) * 100
NOV_LO = min(((d, c) for d, c in zip(SD, SC) if d > HI_D), key=lambda x: x[1]); assert NOV_LO[0] == "2026-11-20" and NOV_LO[1] < CORR
assert HI_D == "2026-10-06" and round(LAST) == 7066 and round(WEEK, 1) == -3.2 and round(OFF_HI, 1) == -9.6 and round(TO_CORR, 1) == -0.4
OD, OC = ser("ORCL", "2026-06-01"); ORCL_CH = (OC[-1] / OC[0] - 1) * 100; assert round(ORCL_CH) == -61
AD, AC = ser("ANT", "2026-11-19")
MD, MC = ser("MU", "2026-06-01"); ND, NC = ser("NKE", "2026-06-01")
CAPFIX = [("S and P 500", "S&P 500"), ("seven thousand sixty-six", "7,066"), ("three point two percent", "3.2%"), ("nine point six percent", "9.6%"),
          ("zero point four percent", "0.4%"), ("Zero point four percent", "0.4%"), ("November twentieth", "November 20"), ("sixty-one percent", "61%"), ("Three hundred three million", "303 million"),
          ("three hundred three million", "303 million"), ("twenty twenty-six", "2026")]

# ================= SCRIPT =================
LINES = [
 (0, "Three hundred three million Anthropic shares unlock Tuesday.", "WEEK AHEAD: | {DEC 14–18}"),
 (0, "It's one of four big tests this week.", "{4} BIG TESTS | THIS WEEK"),
 (1, "The S and P 500 fell three point two percent this week, to seven thousand sixty-six.", "S&P 500: {−3.2%} | THIS WEEK"),
 (1, "That's nine point six percent below its October high.", "{−9.6%} FROM | THE OCTOBER HIGH"),
 (1, "It already closed in correction territory on November twentieth. Zero point four percent more puts it back there.", "0.4% MORE = BACK | IN {CORRECTION}"),
 (2, "All this after the Fed raised rates again on Wednesday.", "THE FED | {HIKED} DEC 9"),
 (3, "Monday after the close, Oracle reports. The stock is down sixty-one percent since June.", "MONDAY: | {ORACLE} EARNINGS"),
 (4, "Tuesday, up to three hundred three million Anthropic shares can be sold for the first time.", "TUESDAY: | {ANT} LOCKUP ENDS"),
 (5, "Thursday, Micron and Nike report.", "THURSDAY: | {MICRON} + {NIKE}"),
 (6, "And Friday is triple witching, the last one of twenty twenty-six.", "FRIDAY: | {TRIPLE WITCHING}"),
 (6, "Stock options, index options and index futures all expire at once.", "FRIDAY: | {TRIPLE WITCHING}"),
 (7, "So which one moves the market most? Tell me in the comments.", "WHICH ONE | {MOVES} THE MARKET?"),
 (7, "Not financial advice.", "WHICH ONE | {MOVES} THE MARKET?"),
]
SRC = {0: "ANT LOCKUP: COMPANY PROSPECTUS VIA HIGHWIRE, TREND & TICKER", 1: "YAHOO FINANCE · S&P 500 DAILY CLOSES TO DEC 11, 2026",
       2: "FEDERAL RESERVE · DEC 9, 2026 DECISION", 3: "YAHOO FINANCE · ORCL CLOSES SINCE JUN 1, 2026", 4: "YAHOO FINANCE · ANT CLOSES SINCE IPO (NOV 19)",
       5: "YAHOO FINANCE · MU, NKE CLOSES SINCE JUN 1, 2026", 6: "QUARTERLY EXPIRATION · FRI DEC 18, 2026", 7: None}
PH_DIR = os.path.join(HERE, "photos")
PHOTOS = {0: ("nasdaq.jpg", "PHOTO: NIELSONCAETANOSALMERON · CC BY 4.0", 0.40), 1: ("nyse.jpg", "PHOTO: JEFFREY ZELDMAN · CC BY 2.0", 0.64),
          2: ("eccles.jpg", "PHOTO: FEDERAL RESERVE BUILDING · PUBLIC DOMAIN", 0.52), 3: ("oraclehq.jpg", "PHOTO: HÅKAN DAHLSTRÖM · CC BY 2.0", 0.62),
          4: ("nasdaq.jpg", "PHOTO: NIELSONCAETANOSALMERON · CC BY 4.0", 0.64), 5: ("micron.png", "PHOTO: MALAYSIA SKYLINE · CC BY 4.0", 0.62),
          6: ("nyse.jpg", "PHOTO: JEFFREY ZELDMAN · CC BY 2.0", 0.62), 7: ("wallst.jpg", "PHOTO: AJAY SURESH · CC BY 4.0", 0.58)}
FINAL = "week_ahead_dec14_short.mp4"; COVER = "cover_week_ahead_dec14.png"
