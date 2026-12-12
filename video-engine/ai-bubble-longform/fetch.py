import json, subprocess, time, datetime
SY = {"IXIC":("^IXIC","1wk","max"),"NDX":("^NDX","1d","2y"),"N225":("^N225","1mo","max"),"CSCO":("CSCO","1wk","max"),"GSPC":("^GSPC","1d","2y"),
      "NVDA":("NVDA","1d","2y"),"CRWV":("CRWV","1d","2y"),"ANT":("ANT","1d","3mo"),"ORCL":("ORCL","1d","2y"),"AVGO":("AVGO","1d","2y"),
      "META":("META","1d","2y"),"MSFT":("MSFT","1d","2y"),"GOOGL":("GOOGL","1d","2y"),"AMZN":("AMZN","1d","2y"),"MU":("MU","1d","2y"),"SMH":("SMH","1d","2y")}
out = {}
for k,(s,iv,rg) in SY.items():
    for a in range(3):
        r = subprocess.run(["curl","-s","-A","Mozilla/5.0",f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?interval={iv}&range={rg}"],capture_output=True,text=True)
        try:
            j = json.loads(r.stdout)["chart"]["result"][0]; break
        except Exception: time.sleep(2); j=None
    if not j: print("FAIL",k); continue
    ts = j["timestamp"]; c = j["indicators"]["quote"][0]["close"]
    rows = [(datetime.datetime.utcfromtimestamp(t).strftime("%Y-%m-%d"), v) for t,v in zip(ts,c) if v is not None]
    out[k] = rows; print(k, len(rows), rows[0], rows[-1])
json.dump(out, open("hist.json","w"))
