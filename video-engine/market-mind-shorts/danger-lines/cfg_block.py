def _touches(sym, lvl, d0, tol=0.0015): return [r[0] for r in H[sym] if d0 <= r[0] <= LAST and abs(r[3] / lvl - 1) <= tol]
def _box(sym, d0):
    b = [r for r in H[sym] if d0 <= r[0] <= LAST]; return min(r[3] for r in b), max(r[2] for r in b)
BTC_BOX = _box("BTC-USD", "2026-12-06")
A = {
 2: dict(sym="SPY", name="SPY", d0="2026-10-27", big=False, last=last("SPY"),
         band=(SPY_LO1, SPY_LO2, "SUPPORT 686–695", (2, "Support")), danger=(SPY_LO1, "WATCH · $686.75", (2, "Close")),
         lines=[([("2026-12-02", high_on("SPY", "2026-12-02")), ("2026-12-09", high_on("SPY", "2026-12-09")), ("2026-12-11", high_on("SPY", "2026-12-11"))], "LOWER HIGHS", (1, "Stocks"))],
         marks=[("2026-11-20", SPY_LO1, "NOV 20 LOW", (0, "lowest"))]),
 3: dict(sym="QQQ", name="QQQ", d0="2026-10-27", big=False, last=last("QQQ"),
         floor=(631.7, "2026-11-24", _touches("QQQ", 631.7, "2026-11-24"), "FLOOR 631.70 · CLOSED BELOW" if last("QQQ") < 631.7 else "FLOOR 631.70", (0, "three")),
         band=(QQQ_LO1, QQQ_LO2, "SUPPORT 606–608", (2, "Real")), danger=(QQQ_LO1, "WATCH · $606.23", (2, "Below")),
         lines=[([("2026-12-03", high_on("QQQ", "2026-12-03")), ("2026-12-10", high_on("QQQ", "2026-12-10")), ("2026-12-14", high_on("QQQ", "2026-12-14"))], "DESCENDING TRIANGLE", (1, "Lower"))],
         marks=[(LAST, last("QQQ") - 1e-6, "DEC 15 CLOSE · $626.53", (0, "Today"))] if last("QQQ") < 631.7 else []),
 4: dict(sym="BTC-USD", name="BTC", d0="2026-11-12", big=True, last=last("BTC-USD"),
         box=("2026-12-06", LAST, BTC_BOX[0], BTC_BOX[1], "RANGE · NO CLEAN PATTERN", (1, "clean")),
         band=(BTC_LO, BTC_LO2, "SUPPORT ZONE", (1, "No")), danger=(BTC_LO, "WATCH · $40,864", (2, "Below")),
         lines=[], marks=[("2026-12-09", high_on("BTC-USD", "2026-12-09"), "FED HIKE · DEC 9", (0, "Fed")), ("2026-12-05", BTC_LO, "DEC 5 LOW", (2, "forty"))]),
 5: dict(sym="CL=F", name="WTI", d0="2026-07-27", big=False, last=last("CL=F"),
         floor=(low_on("CL=F", "2026-11-24"), "2026-11-20", [], "OLD FLOOR ≈ $80 BROKE", (1, "supply")),
         band=(OIL_AUG, OIL_DEC, "SUPPORT $74–76", (2, "Support")), danger=(OIL_AUG, "WATCH · $74.24", (2, "Below")),
         lines=[], marks=[("2026-12-11", low_on("CL=F", "2026-12-11"), "DEC 11 · −5.8%", (0, "six"))]),
 6: dict(sym="GC=F", name="GOLD", d0="2026-10-20", big=True, last=last("GC=F"),
         band=(GLD_LO1, GLD_LO2, "SUPPORT ZONE", (1, "November")), danger=(GLD_LO1, "WATCH · $3,425", (2, "Below")),
         lines=[([("2026-11-25", GLD_LO1), ("2026-12-02", low_on("GC=F", "2026-12-02")), ("2026-12-11", low_on("GC=F", "2026-12-11"))], "HIGHER LOWS", (1, "higher"))],
         marks=[]),
}
