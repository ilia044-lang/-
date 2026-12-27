"""Re-download daily data for the MRNA Short (completed sessions only). Usage: python3 refresh.py"""
import json, urllib.request, urllib.parse, datetime as dt
ET = dt.timezone(dt.timedelta(hours=-5)); now = dt.datetime.now(ET)
a = int(dt.datetime(2025, 12, 1, tzinfo=dt.timezone.utc).timestamp()); b = int(now.timestamp()) + 3600
out = {}
for sym in ("MRNA", "^GSPC", "PFE", "BNTX"):
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(sym)}?period1={a}&period2={b}&interval=1d&events=div,split"
    d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30))["chart"]["result"][0]
    q = d["indicators"]["quote"][0]; adj = d["indicators"].get("adjclose", [{}])[0].get("adjclose", q["close"])
    rows = [[dt.datetime.fromtimestamp(t, ET).date().isoformat(), o, h, l, c, v, j] for t, o, h, l, c, v, j in zip(d["timestamp"], q["open"], q["high"], q["low"], q["close"], q["volume"], adj) if c]
    if rows[-1][0] == now.date().isoformat() and (now.hour, now.minute) < (16, 30): rows = rows[:-1]   # drop an unfinished session
    out[sym] = rows; print(sym, rows[-1][0], round(rows[-1][4], 2))
json.dump(out, open("hist.json", "w"))
