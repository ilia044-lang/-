# ================= DATA =================
# ANT closes: Yahoo Finance. Lockup size (up to 303M shares, Dec 15): prospectus as reported by Highwire / Trend & Ticker / AIStockWire.
# Past unlock-day moves: Yahoo daily closes (prior close -> lockup-day close). Dates: FB Aug 16 2012 (271M), FB Nov 14 2012 (~800M),
# UBER Nov 6 2019, RIVN May 9 2022 (Daily Record, Fool, CNBC, Motley Fool).
H = json.load(open(os.path.join(HERE, "hist.json")))
AD = [d for d, c, _ in H["ANT"]]; AC = [c for d, c, _ in H["ANT"]]
IPO = 83.0; LAST = AC[-1]; UP = (LAST / IPO - 1) * 100; SHARES = 303e6; VAL = SHARES * LAST / 1e9
assert AD[0] == "2026-11-19" and round(LAST, 2) == 121.64 and round(UP) == 47 and round(VAL, 1) == 36.9
PAST = [("FACEBOOK", "AUG 2012", 21.20, 19.87), ("UBER", "NOV 2019", 28.02, 26.94), ("RIVIAN", "MAY 2022", 28.79, 22.78), ("FACEBOOK", "NOV 2012", 19.86, 22.36)]
PCH = [(b / a - 1) * 100 for _, _, a, b in PAST]
assert [round(x, 1) for x in PCH] == [-6.3, -3.9, -20.9, 12.6], PCH
CAPFIX = [("thirty-seven billion dollars", "$37 billion"), ("three hundred three million", "303 million"), ("Three hundred three million", "303 million"),
          ("November nineteenth", "November 19"), ("eighty-three dollars", "$83"), ("one twenty-one sixty-four", "$121.64"),
          ("forty-seven percent", "47%"), ("twenty twelve", "2012"), ("twenty nineteen", "2019"), ("twenty twenty-two", "2022"),
          ("six percent", "6%"), ("down four", "down 4%"), ("down twenty-one", "down 21%"), ("almost thirteen percent", "almost 13%")]

# ================= SCRIPT =================
LINES = [
 (0, "Up to thirty-seven billion dollars of Anthropic stock can be sold starting today.", "ANT LOCKUP | ENDS {TODAY}"),
 (1, "Today the lockup ends on up to three hundred three million shares.", "UP TO {303M} | SHARES UNLOCKED"),
 (2, "Anthropic went public on November nineteenth at eighty-three dollars.", "IPO: NOV 19 | AT {$83}"),
 (2, "On Friday it closed at one twenty-one sixty-four. Up forty-seven percent.", "$83 → {$121.64} | {+47%}"),
 (3, "Early holders get their first chance to cash in. So what do big unlocks usually do?", "WHAT DO BIG | {UNLOCKS} DO?"),
 (3, "Facebook's first unlock, August twenty twelve: down six percent that day.", "FACEBOOK 2012: | {−6.3%}"),
 (3, "Uber, twenty nineteen: down four. Rivian, twenty twenty-two: down twenty-one.", "UBER {−3.9%} | RIVIAN {−20.9%}"),
 (3, "But Facebook's biggest unlock, that November? Up almost thirteen percent.", "FACEBOOK, NOV 2012: | {+12.6%}"),
 (4, "Three hundred three million is a ceiling, not a forecast. Nobody has to sell.", "303M = A CEILING, | {NOT A FORECAST}"),
 (5, "So, do early holders sell, or hold? Tell me in the comments.", "{SELL} OR | {HOLD}?"),
 (5, "Not financial advice.", "{SELL} OR | {HOLD}?"),
]
SRC = {0: "LOCKUP SIZE: ANTHROPIC PROSPECTUS VIA HIGHWIRE, TREND & TICKER", 1: "1 SQUARE = 1 MILLION SHARES · UP TO 303M",
       2: "YAHOO FINANCE · ANT DAILY CLOSES SINCE NOV 19, 2026", 3: "YAHOO FINANCE · CLOSE BEFORE vs CLOSE ON LOCKUP DAY",
       4: "THE NUMBER IS SHARES ALLOWED TO SELL, NOT SHARES SOLD", 5: None}
PH_DIR = os.path.join(HERE, "photos")
PHOTOS = {0: ("nasdaq.jpg", "PHOTO: NIELSONCAETANOSALMERON · CC BY 4.0", 0.40), 1: ("dc.jpg", "PHOTO: SWILSONMC · CC BY-SA 3.0", 0.64),
          2: ("nasdaq.jpg", "PHOTO: NIELSONCAETANOSALMERON · CC BY 4.0", 0.64), 3: ("times.jpg", "PHOTO: TERABASS · CC BY-SA 3.0", 0.66),
          4: ("wallst.jpg", "PHOTO: AJAY SURESH · CC BY 4.0", 0.64), 5: ("nyse.jpg", "PHOTO: JEFFREY ZELDMAN · CC BY 2.0", 0.58)}
FINAL = "ant_unlock_dec15_short.mp4"; COVER = "cover_ant_unlock_dec15.png"
