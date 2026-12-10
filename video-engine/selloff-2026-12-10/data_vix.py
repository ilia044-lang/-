"""Market data for the sell-off Short (Dec 10 2026). Writes data.json. Run right before rendering."""
import json, subprocess, datetime as dt, statistics as st
from urllib.parse import quote
def get(s, rng, itv):
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(s)}?range={rng}&interval={itv}"
    return json.loads(subprocess.run(["curl", "-s", "-A", "Mozilla/5.0", u], capture_output=True, text=True).stdout)["chart"]["result"][0]
SY = {"SPX": "^GSPC", "NDX": "^NDX", "DJI": "^DJI", "VIX": "^VIX", "VIX9D": "^VIX9D", "VIX3M": "^VIX3M",
      "NVDA": "NVDA", "AVGO": "AVGO", "SMH": "SMH", "BTC": "BTC-USD", "TNX": "^TNX", "GOLD": "GC=F", "HYG": "HYG", "DXY": "DX-Y.NYB"}
D = {"fetched_utc": dt.datetime.utcnow().strftime("%Y-%m-%d %H:%M")}
today = dt.datetime.utcnow().date()
for k, s in SY.items():
    d = get(s, "1y", "1d"); m = d["meta"]
    rows = [(dt.datetime.utcfromtimestamp(t).date(), c) for t, c in zip(d["timestamp"], d["indicators"]["quote"][0]["close"]) if c]
    last = m["regularMarketPrice"]
    prev = rows[-2][1] if rows[-1][0] == today else rows[-1][1]
    D[k] = {"last": last, "prev": prev, "chg": last - prev, "pct": (last / prev - 1) * 100,
            "time_utc": dt.datetime.utcfromtimestamp(m["regularMarketTime"]).strftime("%H:%M"),
            "daily": [(str(a), b) for a, b in rows[-130:]]}
sp = [b for a, b in D["SPX"]["daily"]]
D["levels"] = {"record": 7818.93, "record_date": "Oct 6", "correction": round(7818.93 * 0.9, 0),
               "nov_low": 6910.39, "ma200": None}
d = get("^GSPC", "2y", "1d"); c = [x for x in d["indicators"]["quote"][0]["close"] if x]
D["levels"]["ma200"] = round(st.mean(c[-200:]), 1)
D["SPX"]["from_record"] = (D["SPX"]["last"] / 7818.93 - 1) * 100
D["SPX"]["implied_daily"] = D["VIX"]["last"] / (252 ** 0.5)
json.dump(D, open("data.json", "w"), indent=1)
for k in SY: print(f"{k:6} {D[k]['last']:>10.2f} {D[k]['chg']:+9.2f} {D[k]['pct']:+6.2f}%  t {D[k]['time_utc']}")
print("from record", round(D["SPX"]["from_record"], 2), "implied daily ±", round(D["SPX"]["implied_daily"], 2), D["levels"])
