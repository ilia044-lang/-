"""All 2026 numbers, computed from ../hist.json (Yahoo daily closes). Spoken forms included."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
H = json.load(open(os.path.join(HERE, "..", "hist.json")))
I = {k: dict(v) for k, v in H.items()}
def last(s): return H[s][-1]
def base(s): return [r for r in H[s] if r[0] <= "2025-12-31"][-1]
def yr(s): return (last(s)[1] / base(s)[1] - 1) * 100
def y26(s): return [r for r in H[s] if r[0] >= "2026-01-01"]
def hi(s): return max(y26(s), key=lambda r: r[1])
def lo(s): return min(y26(s), key=lambda r: r[1])
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
def w(n):
    n = int(round(n))
    if n < 0: return "minus " + w(-n)
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + ("" if n % 10 == 0 else "-" + ONES[n % 10])
    if n < 1000: return ONES[n // 100] + " hundred" + ("" if n % 100 == 0 else " " + w(n % 100))
    if n < 1_000_000: return w(n // 1000) + " thousand" + ("" if n % 1000 == 0 else ", " + w(n % 1000))
    return str(n)
def wd(x, dec=1):
    x = abs(x); s = f"{x:.{dec}f}"; a, b = s.split(".") if dec else (s, "")
    return w(int(a)) + ((" point " + " ".join(ONES[int(c)] for c in b)) if dec and b.strip("0") else "")
def pc(x, dec=1): return ("+" if x >= 0 else "−") + f"{abs(x):.{dec}f}%"
SPX, SPX0 = last("^GSPC")[1], base("^GSPC")[1]; SPX_Y = yr("^GSPC"); ASOF = last("^GSPC")[0]
NDQ_Y, DOW_Y, RUT_Y = yr("^IXIC"), yr("^DJI"), yr("^RUT")
WTI, WTI0, WTI_Y = last("CL=F")[1], base("CL=F")[1], yr("CL=F"); BRENT, BRENT_Y = last("BZ=F")[1], yr("BZ=F")
GOLD, GOLD_Y, GOLD_HI = last("GC=F")[1], yr("GC=F"), hi("GC=F")
DXY_Y, DXY = yr("DX-Y.NYB"), last("DX-Y.NYB")[1]
TNX, TNX0, TNX_HI = last("^TNX")[1], base("^TNX")[1], hi("^TNX")
BTC, BTC_Y, BTC_HI = last("BTC-USD")[1], yr("BTC-USD"), hi("BTC-USD")
SPX_HI, SPX_LO = hi("^GSPC"), lo("^GSPC")
def dd():
    pk = None; best = (0, None, None)
    for d, c in y26("^GSPC"):
        if pk is None or c > pk[1]: pk = (d, c)
        x = (c / pk[1] - 1) * 100
        if x < best[0]: best = (x, d, pk[0])
    return best
DD = dd()
SECT = {"XLE": "ENERGY", "XLV": "HEALTH CARE", "XLP": "STAPLES", "XLK": "TECH", "XLRE": "REAL ESTATE", "XLB": "MATERIALS", "XLI": "INDUSTRIALS",
        "XLF": "FINANCIALS", "XLU": "UTILITIES", "XLY": "DISCRETIONARY", "XLC": "COMMUNICATION"}
SECTORS = sorted([(s, n, yr(s)) for s, n in SECT.items()], key=lambda r: -r[2])
STK = {s: yr(s) for s in ("MRNA", "LMT", "AAPL", "AMZN", "META", "AVGO", "MSFT", "GOOGL", "TSLA", "NVDA", "CRWV", "ORCL")}
NVDA_PEAK, NVDA_LOW = hi("NVDA"), [r for r in y26("NVDA") if r[0] >= hi("NVDA")[0]]
NVDA_DD = (min(NVDA_LOW, key=lambda r: r[1])[1] / NVDA_PEAK[1] - 1) * 100
# Reuters factbox Dec 24, 2025 (BNN Bloomberg). Wells Fargo II range uses its low end 7,400 for "too high" test and is listed as 7,400–7,600.
TARGETS = [("BofA", 7100), ("SocGen", 7300), ("Barclays", 7400), ("Wells Fargo II", 7400), ("UBS GR", 7500), ("Jefferies", 7500), ("HSBC", 7500), ("JPMorgan", 7500),
           ("Canaccord", 7500), ("BNP Paribas", 7500), ("Goldman", 7600), ("Citi", 7700), ("UBS GWM", 7700), ("Evercore", 7750), ("Morgan Stanley", 7800),
           ("Seaport", 7800), ("Deutsche", 8000), ("Oppenheimer", 8100)]
MISS_HIGH = sum(1 for _, v in TARGETS if v > SPX); BEAT_OCT = sum(1 for n, v in TARGETS if (7600 if n == "Wells Fargo II" else v) < SPX_HI[1])
T27 = [("JPMorgan", 7700), ("BofA", 7800), ("Ned Davis", 8000), ("UBS GWM", 8200), ("Goldman", 8700), ("Morgan Stanley", 8700), ("Yardeni", 9000)]
assert len(TARGETS) == 18
if __name__ == "__main__":
    print("asof", ASOF, "SPX", round(SPX, 2), pc(SPX_Y), "| NDQ", pc(NDQ_Y), "DOW", pc(DOW_Y), "RUT", pc(RUT_Y))
    print("WTI", round(WTI, 2), pc(WTI_Y), "Brent", round(BRENT, 2), pc(BRENT_Y), "| gold", round(GOLD), pc(GOLD_Y), GOLD_HI, "| DXY", round(DXY, 1), pc(DXY_Y))
    print("10y", TNX0, "->", TNX, TNX_HI, "| BTC", round(BTC), pc(BTC_Y), BTC_HI)
    print("SPX hi", SPX_HI, "lo", SPX_LO, "DD", DD, "| miss high", MISS_HIGH, "beaten Oct", BEAT_OCT, "| NVDA dd", round(NVDA_DD, 1), NVDA_PEAK)
    print([(n, round(v, 1)) for _, n, v in SECTORS]); print({k: round(v, 1) for k, v in STK.items()})
