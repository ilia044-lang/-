
# ================= DATA (Yahoo daily closes, hist.json via fetch.py) =================
GOLD = (236, 190, 92); XRED = (232, 70, 70)
HI = json.load(open(os.path.join(HERE, "hist.json")))
def close_on(sym, d): return [c for dd, c in HI[sym] if dd == d][0]
MON, TUE, WED = "2026-12-21", "2026-12-22", "2026-12-23"
def ch(sym, d0, d1): return (close_on(sym, d1) / close_on(sym, d0) - 1) * 100
NV_TUE, NV_WED = ch("NVDA", MON, TUE), ch("NVDA", TUE, WED)
CD_TUE, CD_WED = ch("CDNS", MON, TUE), ch("CDNS", TUE, WED)
KL_TUE, KL_WED = ch("KLAC", MON, TUE), ch("KLAC", TUE, WED)
NV_BACK = (close_on("NVDA", WED) - close_on("NVDA", TUE)) / (close_on("NVDA", MON) - close_on("NVDA", TUE)) * 100
assert round(NV_TUE, 1) == -4.6 and round(NV_WED, 1) == 4.4 and round(CD_TUE, 1) == -13.9 and abs(CD_WED) < 0.5
assert NV_BACK > 85                                                    # "won back almost all of it" (90%)
ASOF_LINE = "PRICES: DEC 23, 2026 CLOSE · BILL STATUS: DEC 25"
DISCLAIMER = "EDUCATIONAL, NOT FINANCIAL ADVICE"; CAPW = 4; CAPSIZE = 66

def report():
    print(f"NVDA Tue {NV_TUE:+.2f}% Wed {NV_WED:+.2f}% (won back {NV_BACK:.0f}%) | CDNS Tue {CD_TUE:+.2f}% Wed {CD_WED:+.2f}% | KLAC Tue {KL_TUE:+.2f}% Wed {KL_WED:+.2f}%")

CAPFIX = [("Three hundred thirty-one to zero", "331 to 0"), ("four point six percent", "4.6%"), ("almost fourteen percent", "almost 14%"),
          ("two thousand eight", "2008"), ("four point four percent", "4.4%"), ("thirty percent", "30%")]

# ================= SCRIPT (from the channel session's script, approved by Ilia Dec 24; changes listed in UPLOAD.md) =================
LINES = [
 (0, "Three hundred thirty-one to zero. Not one member of Congress voted no.", None),
 (1, "Monday, the House sent Trump a bill that blocks top AI chips from China, and tightens rules on the machines that make them.", "THE {CHIP BILL}"),
 (2, "Tuesday, chip stocks paid. Nvidia fell four point six percent.", "TUESDAY: {SELL-OFF}"),
 (2, "Cadence, the software chips are designed on, lost almost fourteen percent. Its worst day since two thousand eight.", "CADENCE {−13.9%}"),
 (3, "Wednesday, Nvidia won back almost all of it. Cadence didn't.", "WEDNESDAY: {SPLIT}"),
 (4, "Why? Nvidia's forecast already assumes zero China data center sales.", "NVIDIA'S CHINA FORECAST: {$0}"),
 (4, "Toolmaker KLA gets about thirty percent of its revenue from China.", "KLA: {~30%} FROM CHINA"),
 (5, "The twist: Trump warned it could cause a large-scale trade war. Then he flipped.", "THEN HE {FLIPPED}"),
 (5, "On Christmas Eve he said, I won't veto it. We can live with it.", "HE'LL {SIGN} IT"),
 (6, "Would you sign it? Tell me below. Not financial advice.", "WOULD YOU {SIGN} IT?"),
 (6, "The full week is in Saturday's Market Week.", "WOULD YOU {SIGN} IT?"),
 (7, "Subscribe so you catch it.", None),
]
SRC = {1: "CNBC · TECH TIMES · CHIP DISPATCH (DEC 21-23)", 2: "YAHOO FINANCE · DAILY CLOSES", 3: "YAHOO FINANCE · DAILY CLOSES",
       4: "NVIDIA Q3 FY27 OUTLOOK (NOV 2026) · KLA FY2026 10-K", 5: "NBC VIA UPI · ABC NEWS (DEC 24) · WSJ VIA CNBC", 6: None}
PH_DIR = os.path.join(HERE, "photos")
PHOTOS = {0: ("capitol.jpg", "PHOTO: MARTIN FALBISONER · CC BY-SA 3.0", 0.55), 1: ("capitol.jpg", "PHOTO: MARTIN FALBISONER · CC BY-SA 3.0", 0.74),
          2: ("nasdaq.jpg", "PHOTO: NIELSONCAETANOSALMERON · CC BY 4.0", 0.76), 3: ("wallst.jpg", "PHOTO: AJAY SURESH · CC BY 4.0", 0.78),
          4: ("dc.jpg", "PHOTO: SWILSONMC · CC BY-SA 3.0", 0.76), 5: ("capitol.jpg", "PHOTO: MARTIN FALBISONER · CC BY-SA 3.0", 0.80),
          6: ("capitol.jpg", "PHOTO: MARTIN FALBISONER · CC BY-SA 3.0", 0.70)}
COVER_OPT = os.environ.get("COVER", "K1")
FINAL = "chip_vote_331_0_dec25_short.mp4"; COVER = f"cover_chip_{COVER_OPT}.png"
SUB_PILL = "SUBSCRIBE"
