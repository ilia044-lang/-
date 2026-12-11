"""Market data for the sell-off Short v2: Thursday Dec 10 2026 close + Friday Dec 11 morning. Writes data.json."""
import json, subprocess, datetime as dt, statistics as st, warnings
warnings.filterwarnings("ignore")
from urllib.parse import quote
def get(s, rng, itv):
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(s)}?range={rng}&interval={itv}"
    return json.loads(subprocess.run(["curl", "-s", "-A", "Mozilla/5.0", u], capture_output=True, text=True).stdout)["chart"]["result"][0]
DAY = "2026-12-10"   # the sell-off session
CLOSE = {"SPX": "^GSPC", "NDX": "^NDX", "DJI": "^DJI", "COMP": "^IXIC", "VIX": "^VIX", "VIX9D": "^VIX9D", "VIX3M": "^VIX3M",
         "NVDA": "NVDA", "AVGO": "AVGO", "SMH": "SMH", "CAT": "CAT", "MU": "MU", "TNX": "^TNX", "HYG": "HYG"}
LIVE = {"BTC": "BTC-USD", "GOLD": "GC=F", "BRENT": "BZ=F", "WTI": "CL=F", "ES": "ES=F", "NQ": "NQ=F", "YM": "YM=F", "DXY": "DX-Y.NYB"}
D = {"fetched_utc": dt.datetime.utcnow().strftime("%Y-%m-%d %H:%M")}
def rows_of(d):
    return [(dt.datetime.utcfromtimestamp(t).strftime("%Y-%m-%d"), c) for t, c in zip(d["timestamp"], d["indicators"]["quote"][0]["close"]) if c]
for k, s in CLOSE.items():
    rows = rows_of(get(s, "1y", "1d")); idx = [a for a, b in rows].index(DAY)
    last, prev = rows[idx][1], rows[idx - 1][1]
    D[k] = {"last": last, "prev": prev, "chg": last - prev, "pct": (last / prev - 1) * 100, "daily": rows[max(0, idx - 129): idx + 1],
            "hi1y": max(b for a, b in rows[: idx + 1])}
for k, s in LIVE.items():
    d = get(s, "1y", "1d"); m = d["meta"]; rows = rows_of(d)
    ref = [b for a, b in rows if a == DAY][0]          # Thursday settlement / close
    last = m["regularMarketPrice"]
    D[k] = {"last": last, "ref": ref, "chg": last - ref, "pct": (last / ref - 1) * 100,
            "time_utc": dt.datetime.utcfromtimestamp(m["regularMarketTime"]).strftime("%H:%M"),
            "low_since": next((a for a, b in reversed(rows[:-1]) if b <= last), None)}
D["levels"] = {"record": 7818.93, "record_date": "Oct 6", "correction": round(7818.93 * 0.9, 2), "nov_low": 6910.39}
sp = [b for a, b in D["SPX"]["daily"]]; D["levels"]["ma200"] = round(st.mean([b for a, b in rows_of(get("^GSPC", "2y", "1d")) if a <= DAY][-200:]), 1)
D["SPX"]["from_record"] = (D["SPX"]["last"] / 7818.93 - 1) * 100
D["SPX"]["to_correction"] = D["SPX"]["last"] - D["levels"]["correction"]
D["SPX"]["implied_daily"] = D["VIX"]["last"] / (252 ** 0.5)
D["NVDA"]["from_high"] = (D["NVDA"]["last"] / D["NVDA"]["hi1y"] - 1) * 100
json.dump(D, open("data.json", "w"), indent=1)
for k in CLOSE: print(f"{k:6} {D[k]['last']:>10.2f} {D[k]['chg']:+9.2f} {D[k]['pct']:+6.2f}%")
for k in LIVE: print(f"{k:6} {D[k]['last']:>10.2f} {D[k]['chg']:+9.2f} {D[k]['pct']:+6.2f}%  t {D[k]['time_utc']} UTC  lowest since {D[k]['low_since']}")
print("from record %.2f  to correction %.2f  implied ±%.2f  NVDA from high %.1f  ma200 %s" % (D["SPX"]["from_record"], D["SPX"]["to_correction"], D["SPX"]["implied_daily"], D["NVDA"]["from_high"], D["levels"]["ma200"]))
