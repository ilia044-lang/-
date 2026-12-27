"""Thursday refresh: daily BTC + S&P 500 (completed sessions) and the live BTC price with its time. python3 refresh_btc.py"""
import json, urllib.request, urllib.parse, datetime as dt
UTC = dt.timezone.utc; ET = dt.timezone(dt.timedelta(hours=-5)); now = dt.datetime.now(UTC)
def chart(sym, p1, interval="1d"):
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(sym)}?period1={p1}&period2={int(now.timestamp()) + 3600}&interval={interval}"
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30))["chart"]["result"][0]
p1 = int(dt.datetime(2024, 12, 1, tzinfo=UTC).timestamp()); out = {}
for sym, key, tz in (("BTC-USD", "BTC", UTC), ("^GSPC", "SPX", ET)):
    d = chart(sym, p1); q = d["indicators"]["quote"][0]
    rows = [[dt.datetime.fromtimestamp(t, tz).date().isoformat(), o, h, l, c] for t, o, h, l, c in zip(d["timestamp"], q["open"], q["high"], q["low"], q["close"]) if c]
    if key == "SPX" and rows[-1][0] == now.astimezone(ET).date().isoformat() and now.astimezone(ET).hour < 17: rows = rows[:-1]
    out[key] = rows; print(key, rows[-1][0], round(rows[-1][4], 2))
json.dump(out, open("hist.json", "w"))
m = chart("BTC-USD", int(now.timestamp()) - 3600, "1m")["meta"]
json.dump({"t": m["regularMarketTime"], "price": m["regularMarketPrice"]}, open("live.json", "w"))
print("live BTC", m["regularMarketPrice"], dt.datetime.fromtimestamp(m["regularMarketTime"], ET))
