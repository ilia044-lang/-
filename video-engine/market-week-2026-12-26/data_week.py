"""Weekly data for Market Week Dec 26 2026 (week Dec 21-24). Writes data.json."""
import json, subprocess, datetime as dt, warnings, statistics as st
warnings.filterwarnings("ignore")
from urllib.parse import quote
def get(s, rng="1y", itv="1d"):
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(s)}?range={rng}&interval={itv}"
    r = json.loads(subprocess.run(["curl", "-s", "-A", "Mozilla/5.0", u], capture_output=True, text=True).stdout)
    return r["chart"]["result"][0] if r.get("chart", {}).get("result") else None
def rows_of(d):
    q = d["indicators"]["quote"][0]
    return [(dt.datetime.utcfromtimestamp(t).strftime("%Y-%m-%d"), c, o, h, l, v) for t, c, o, h, l, v in zip(d["timestamp"], q["close"], q["open"], q["high"], q["low"], q["volume"]) if c is not None]
W0, W1 = "2026-12-18", "2026-12-24"
SY = {"SPX": "^GSPC", "NDX": "^NDX", "COMP": "^IXIC", "DJI": "^DJI", "RUT": "^RUT", "VIX": "^VIX", "TNX": "^TNX", "DXY": "DX-Y.NYB",
      "BRENT": "BZ=F", "WTI": "CL=F", "GOLD": "GC=F", "SILVER": "SI=F", "BTC": "BTC-USD", "SOX": "^SOX", "SMH": "SMH",
      "NVDA": "NVDA", "AMD": "AMD", "ASML": "ASML", "TSM": "TSM", "AVGO": "AVGO", "MU": "MU", "INTC": "INTC", "CDNS": "CDNS", "SNPS": "SNPS", "KLAC": "KLAC", "AMAT": "AMAT", "LRCX": "LRCX",
      "MP": "MP", "USAR": "USAR", "AAPL": "AAPL", "MSFT": "MSFT", "AMZN": "AMZN", "GOOGL": "GOOGL", "META": "META", "TSLA": "TSLA", "ANT": "ANT", "ORCL": "ORCL",
      "XLK": "XLK", "XLE": "XLE", "XLF": "XLF", "XLV": "XLV", "XLI": "XLI", "XLY": "XLY", "XLP": "XLP", "XLU": "XLU", "XLB": "XLB", "XLRE": "XLRE", "XLC": "XLC", "IWM": "IWM", "SPY": "SPY", "QQQ": "QQQ"}
D = {"fetched_utc": dt.datetime.utcnow().strftime("%Y-%m-%d %H:%M"), "w0": W0, "w1": W1}
for k, s in SY.items():
    d = get(s)
    if not d: print("NO DATA", k); continue
    rows = rows_of(d); m = {r[0]: r[1] for r in rows}
    last = rows[-1][0]
    if W1 not in m: print("no W1", k, [(r[0], r[1]) for r in rows[-3:]]); 
    w1 = m.get(W1, rows[-1][1]); base = m.get(W0)
    days = [(r[0], r[1]) for r in rows if W0 < r[0] <= W1]
    D[k] = {"w1": w1, "w0": base, "wk": (w1 / base - 1) * 100 if base else None, "days": days, "ohlcv": rows[-260:], "hi1y": max(r[1] for r in rows), "last": last}
    print(f"{k:6} {base or 0:>10.2f} -> {w1:>10.2f}  {D[k]['wk'] or 0:+6.2f}%   {[(a[5:], round(b,2)) for a,b in days]}")
json.dump(D, open("data.json", "w"))
