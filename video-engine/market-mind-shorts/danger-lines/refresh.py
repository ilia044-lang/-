"""Fetch daily OHLC from Yahoo for the 6 series used in the danger-lines Short -> hist_dl.json."""
import json, subprocess, datetime, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SYMS = ["QQQ", "SPY", "BTC-USD", "CL=F", "GC=F", "^TNX"]
p1 = int(datetime.datetime(2025, 6, 1, tzinfo=datetime.timezone.utc).timestamp()); p2 = int(datetime.datetime.now(datetime.timezone.utc).timestamp())
out = {}
for s in SYMS:
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{s.replace('^', '%5E')}?interval=1d&period1={p1}&period2={p2}"
    r = json.loads(subprocess.run(["curl", "-s", "-A", "Mozilla/5.0", url], capture_output=True, text=True).stdout)["chart"]["result"][0]
    q = r["indicators"]["quote"][0]; rows = []
    for i, t in enumerate(r["timestamp"]):
        if q["close"][i] is None: continue
        d = datetime.datetime.fromtimestamp(t, datetime.timezone.utc)
        if s in ("QQQ", "SPY", "^TNX"): d = d - datetime.timedelta(hours=5)   # cash-market bars are stamped at the open (ET)
        # BTC-USD and futures (CL=F, GC=F): Yahoo stamps them on the UTC trade date
        rows.append([d.strftime("%Y-%m-%d"), q["open"][i], q["high"][i], q["low"][i], q["close"][i], q["volume"][i]])
    out[s] = rows; print(s, rows[-1][0], round(rows[-1][4], 3), file=sys.stderr)
json.dump(out, open(os.path.join(HERE, "hist_dl.json"), "w"))
