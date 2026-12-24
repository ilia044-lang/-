"""Daily closes (Yahoo chart API) -> hist.json."""
import json, urllib.request, datetime as dt, os
HERE = os.path.dirname(os.path.abspath(__file__)); ET = dt.timezone(dt.timedelta(hours=-5))
def get(sym):
    r = urllib.request.Request(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=3mo&interval=1d", headers={"User-Agent": "Mozilla/5.0"})
    d = json.load(urllib.request.urlopen(r, timeout=30))["chart"]["result"][0]; q = d["indicators"]["quote"][0]
    return [[dt.datetime.fromtimestamp(t, ET).date().isoformat(), c] for t, c in zip(d["timestamp"], q["close"]) if c]
json.dump({s: get(s) for s in ["NVDA", "CDNS", "KLAC", "SNPS", "^SOX"]}, open(os.path.join(HERE, "hist.json"), "w")); print("ok")
