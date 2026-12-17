"""Refresh hist_nv.json from Yahoo daily bars (US symbols dated in ET)."""
import json, urllib.request, datetime, os
HERE = os.path.dirname(os.path.abspath(__file__))
def get(sym, rng="1y"):
    r = urllib.request.Request(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range={rng}&interval=1d", headers={"User-Agent": "Mozilla/5.0"})
    j = json.load(urllib.request.urlopen(r, timeout=30))["chart"]["result"][0]; q = j["indicators"]["quote"][0]; out = []
    for i, t in enumerate(j["timestamp"]):
        if q["close"][i] is None: continue
        d = (datetime.datetime.fromtimestamp(t, datetime.timezone.utc) - datetime.timedelta(hours=5)).date().isoformat()
        out.append([d, q["open"][i], q["high"][i], q["low"][i], q["close"][i], q["volume"][i]])
    return out
json.dump({s: get(s) for s in ["NVDA", "^DJI", "^GSPC", "QQQ", "MU"]}, open(os.path.join(HERE, "hist_nv.json"), "w")); print("ok")
