"""Run after the minutes are out (Dec 30, 2 p.m. ET = 21:00 Israel).
python3 fill.py minutes   -> fetch the minutes, print the paragraphs worth quoting
python3 fill.py moves     -> S&P 500, 10Y, BTC moves from the 2:00 p.m. ET bar to 2:30 p.m. ET
Then write fill.json (copy fill_example.json), set "draft": false, build, voice, render."""
import sys, re, json, urllib.request, urllib.parse, datetime as dt
UA = {"User-Agent": "EduVideoResearch/1.0"}
if sys.argv[1] == "minutes":
    url = "https://www.federalreserve.gov/monetarypolicy/fomcminutes20261209.htm"
    h = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40).read().decode("utf-8", "ignore")
    open("minutes.htm", "w").write(h)
    ps = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", p)).strip() for p in re.findall(r"<p[^>]*>(.*?)</p>", h, re.S)]
    i0 = next((i for i, p in enumerate(ps) if "Participants' Views on Current Conditions" in p or "Committee Policy Actions" in p), 0)
    keys = r"further (policy )?firming|additional (increase|firming)|upcoming meeting|coming months|in January|appropriate to raise|pause|hold|risks to (the )?inflation|tariff|wage|unemployment|financial (stability|conditions)|several|many|most|a few|some participants"
    for p in ps[i0:]:
        if re.search(keys, p, re.I) and len(p) > 120: print("-", p, "\n")
elif sys.argv[1] == "moves":
    ET = dt.timezone(dt.timedelta(hours=-5))
    for sym in ("^GSPC", "^TNX", "BTC-USD"):
        u = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(sym)}?range=1d&interval=1m"
        d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30))["chart"]["result"][0]
        rows = [(dt.datetime.fromtimestamp(t, ET), c) for t, c in zip(d["timestamp"], d["indicators"]["quote"][0]["close"]) if c]
        a = [c for t, c in rows if t.hour == 13 and t.minute == 59] or [c for t, c in rows if (t.hour, t.minute) <= (14, 0)][-1:]
        b = [c for t, c in rows if (t.hour, t.minute) <= (14, 30)][-1:]
        if a and b: print(sym, round(a[-1], 3), "->", round(b[-1], 3), f"{(b[-1] / a[-1] - 1) * 100:+.2f}%", f"diff {b[-1] - a[-1]:+.3f}", rows[-1][0])
