"""Fetch market data for the Fed-day Short. Writes data.json.
Reaction = latest price vs the price at the decision (first 5m bar at/after 19:00 UTC opens at the 2:00 PM ET release).
Day change = latest vs previous daily close."""
import json, subprocess, datetime as dt, sys

DECISION_UTC = dt.datetime(2026, 12, 9, 19, 0)
SYMS = {"SPX": "^GSPC", "NDX": "^NDX", "BTC": "BTC-USD", "TNX": "^TNX", "DXY": "DX-Y.NYB",
        "GOLD": "GC=F", "VIX": "^VIX", "IRX": "^IRX", "TSLA": "TSLA", "NVDA": "NVDA"}

def get(sym, rng, itv):
    from urllib.parse import quote
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(sym)}?range={rng}&interval={itv}"
    out = subprocess.run(["curl", "-s", "-A", "Mozilla/5.0", url], capture_output=True, text=True).stdout
    return json.loads(out)["chart"]["result"][0]

def main(path="data.json"):
    D = {"fetched_utc": dt.datetime.utcnow().strftime("%Y-%m-%d %H:%M")}
    for k, s in SYMS.items():
        r = get(s, "1d", "5m")
        ts = r["timestamp"]; q = r["indicators"]["quote"][0]
        bars = [(t, o, c) for t, o, c in zip(ts, q["open"], q["close"]) if c is not None and o is not None]
        last_t, _, last = bars[-1]
        m = r["meta"]
        d = get(s, "5d", "1d"); dc = [x for x in d["indicators"]["quote"][0]["close"] if x]
        prev = dc[-2] if len(dc) >= 2 else m.get("chartPreviousClose")
        # price at the decision = open of the first bar starting at/after 19:00 UTC
        dec = [o for t, o, c in bars if dt.datetime.utcfromtimestamp(t) >= DECISION_UTC]
        at_dec = dec[0] if dec else None
        series = [(dt.datetime.utcfromtimestamp(t).strftime("%H:%M"), c) for t, o, c in bars]
        D[k] = {"sym": s, "last": m.get("regularMarketPrice", last), "prev": prev,
                "day_pct": (m.get("regularMarketPrice", last) / prev - 1) * 100 if prev else None,
                "at_decision": at_dec,
                "react_pct": (last / at_dec - 1) * 100 if at_dec else None,
                "react_abs": (last - at_dec) if at_dec else None,
                "time_utc": dt.datetime.utcfromtimestamp(m["regularMarketTime"]).strftime("%H:%M"),
                "series": series}
    json.dump(D, open(path, "w"), indent=1)
    for k in SYMS:
        x = D[k]
        print(f"{k:5} last {x['last']:>10.2f}  day {x['day_pct']:+.2f}%  at_dec {x['at_decision']}  react {x['react_pct'] if x['react_pct'] is None else round(x['react_pct'],2)}  t {x['time_utc']}")

if __name__ == "__main__":
    main(*(sys.argv[1:]))
