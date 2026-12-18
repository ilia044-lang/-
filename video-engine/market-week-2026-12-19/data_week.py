"""Weekly data for the Dec 14-18 2026 market brief. Writes data.json."""
import json, subprocess, datetime as dt, warnings, statistics as st
warnings.filterwarnings("ignore")
from urllib.parse import quote
def get(s, rng="1y", itv="1d"):
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(s)}?range={rng}&interval={itv}"
    r = json.loads(subprocess.run(["curl", "-s", "-A", "Mozilla/5.0", u], capture_output=True, text=True).stdout)
    return r["chart"]["result"][0] if r.get("chart", {}).get("result") else None
def rows_of(d): return [(dt.datetime.utcfromtimestamp(t).strftime("%Y-%m-%d"), c) for t, c in zip(d["timestamp"], d["indicators"]["quote"][0]["close"]) if c is not None]
W0, W1 = "2026-12-11", "2026-12-18"
SY = {"SPX": "^GSPC", "NDX": "^NDX", "COMP": "^IXIC", "DJI": "^DJI", "RUT": "^RUT", "VIX": "^VIX", "TNX": "^TNX", "DXY": "DX-Y.NYB",
      "BRENT": "BZ=F", "WTI": "CL=F", "GOLD": "GC=F", "BTC": "BTC-USD", "QQQ": "QQQ", "HYG": "HYG",
      "AAPL": "AAPL", "MSFT": "MSFT", "NVDA": "NVDA", "AMZN": "AMZN", "GOOGL": "GOOGL", "META": "META", "TSLA": "TSLA", "AVGO": "AVGO",
      "ANT": "ANT", "GM": "GM", "HLT": "HLT", "KMB": "KMB", "MDLN": "MDLN", "ALNY": "ALNY", "CRWV": "CRWV", "DXCM": "DXCM", "MCHP": "MCHP", "ODFL": "ODFL",
      "XLK": "XLK", "XLE": "XLE", "XLF": "XLF", "XLV": "XLV", "XLI": "XLI", "XLY": "XLY", "XLP": "XLP", "XLU": "XLU", "XLB": "XLB", "XLRE": "XLRE", "XLC": "XLC", "SMH": "SMH",
      "MU": "MU", "ORCL": "ORCL", "NKE": "NKE", "FDX": "FDX", "LEN": "LEN", "ACN": "ACN", "GIS": "GIS", "KMX": "KMX", "CCL": "CCL", "PAYX": "PAYX", "IWM": "IWM", "SPY": "SPY", "CAT": "CAT", "XOM": "XOM", "CVX": "CVX"}
D = {"fetched_utc": dt.datetime.utcnow().strftime("%Y-%m-%d %H:%M"), "w0": W0, "w1": W1}
for k, s in SY.items():
    d = get(s)
    if not d: print("NO DATA", k); continue
    rows = rows_of(d); m = dict(rows)
    if W1 not in m: print("no W1", k, rows[-3:]); continue
    days = [r for r in rows if W0 < r[0] <= W1]
    base = m.get(W0) or [b for a, b in rows if a < "2026-12-14"][-1]
    D[k] = {"w1": m[W1], "w0": base, "wk": (m[W1] / base - 1) * 100, "days": days, "daily": rows[-130:],
            "hi1y": max(b for a, b in rows), "first": rows[0][0]}
    print(f"{k:6} {base:>10.2f} -> {m[W1]:>10.2f}  {D[k]['wk']:+6.2f}%   days {[(a[5:], round(b,2)) for a,b in days]}")
sp = [b for a, b in rows_of(get("^GSPC", "2y"))]
D["levels"] = {"record": 7818.93, "correction": round(7818.93 * 0.9, 2), "nov_low": 6910.39, "ma200": round(st.mean(sp[-200:]), 1), "ma50": round(st.mean(sp[-50:]), 1)}
# worst week since: weekly closes
wk = get("^GSPC", "10y", "1wk"); wr = rows_of(wk)
json.dump(D, open("data.json", "w"), indent=1)
chg = [(wr[i][0], (wr[i][1] / wr[i - 1][1] - 1) * 100) for i in range(1, len(wr))]
print("last weekly rows", [(a, round(c, 2)) for a, c in chg[-4:]])
