"""Live quotes for the 'today' card: python3 refresh_live.py -> live.json"""
import json, urllib.request, datetime as dt
out = {}
for sym in ("CL=F", "^TNX", "^GSPC", "BZ=F"):
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym.replace('^','%5E').replace('=','%3D')}?range=1d&interval=1m"
    m = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30))["chart"]["result"][0]["meta"]
    out[sym] = {"price": m["regularMarketPrice"], "t": m["regularMarketTime"], "prev": m.get("chartPreviousClose") or m.get("previousClose")}
    print(sym, out[sym], dt.datetime.fromtimestamp(m["regularMarketTime"], dt.timezone(dt.timedelta(hours=-5))))
json.dump(out, open("live.json", "w"))
