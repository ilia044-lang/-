"""Live snapshot (Yahoo chart API, 1-minute bars) + daily closes -> live.json. Run right before voicing."""
import json, urllib.request, datetime as dt, os
HERE = os.path.dirname(os.path.abspath(__file__))
ET = dt.timezone(dt.timedelta(hours=-5))
def get(sym, rng, iv):
    r = urllib.request.Request(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range={rng}&interval={iv}", headers={"User-Agent": "Mozilla/5.0"})
    return json.load(urllib.request.urlopen(r, timeout=30))["chart"]["result"][0]
out = {"daily": {}, "live": {}}
for s in ["^GSPC", "^NDX", "^TNX", "^VIX", "QQQ"]:
    d = get(s, "3mo", "1d"); q = d["indicators"]["quote"][0]
    out["daily"][s] = [[dt.datetime.fromtimestamp(t, ET).date().isoformat(), c] for t, c in zip(d["timestamp"], q["close"]) if c]
    m = get(s, "1d", "1m")["meta"]
    out["live"][s] = dict(price=m["regularMarketPrice"], prev=m["chartPreviousClose"], t=dt.datetime.fromtimestamp(m["regularMarketTime"], ET).isoformat())
out["fetched"] = dt.datetime.now(ET).isoformat()
json.dump(out, open(os.path.join(HERE, "live.json"), "w"), indent=1)
for s, v in out["live"].items(): print(s, round(v["price"], 2), f'{(v["price"]/v["prev"]-1)*100:+.2f}%', v["t"][11:16], "ET")
print("SPX daily", out["daily"]["^GSPC"][-7:])
