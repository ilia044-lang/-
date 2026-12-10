import json,subprocess,datetime as dt,statistics as st
from urllib.parse import quote
def get(s,r="max",i="1d"):
    u=f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(s)}?period1=-631152000&period2=1900000000&interval={i}"
    d=json.loads(subprocess.run(["curl","-s","-A","Mozilla/5.0",u],capture_output=True,text=True).stdout)["chart"]["result"][0]
    return {dt.datetime.utcfromtimestamp(t).date():c for t,c in zip(d["timestamp"],d["indicators"]["quote"][0]["close"]) if c}
spx=get("^GSPC"); vix=get("^VIX")
days=sorted(set(spx)&set(vix)); S=[spx[d] for d in days]; V=[vix[d] for d in days]
print("VIX since",days[0],"mean",round(st.mean(V),2),"median",round(st.median(V),2))
# events: VIX closes >=25 after 20+ days below 20 at some point in prior 20 days (a fresh spike); skip events within 60d of previous
ev=[];last=-999
for i in range(20,len(days)-1):
    if V[i]>=25 and V[i-1]<25 and min(V[i-20:i])<20 and i-last>60:
        ev.append(i); last=i
def fwd(i,n): return (S[i+n]/S[i]-1)*100 if i+n<len(S) else None
for n,lab in [(21,"1M"),(63,"3M"),(126,"6M")]:
    r=[fwd(i,n) for i in ev if fwd(i,n) is not None]
    print(lab,"n",len(r),"median",round(st.median(r),2),"pos%",round(100*sum(x>0 for x in r)/len(r)),"worst",round(min(r),1),"best",round(max(r),1))
# drawdown deeper than -20% within 6M after event
dd=[]
for i in ev:
    if i+126<len(S): dd.append(min(S[i:i+127])/S[i]-1)
print("6M: fell a further 10%+ :",sum(x<-0.10 for x in dd),"/",len(dd))
print("events:",[str(days[i]) for i in ev][-12:])
# Santa rally: last 5 trading days of Dec + first 2 of Jan
by_year={}
for d in sorted(spx):
    by_year.setdefault(d.year,[]).append(d)
res=[]
for y in range(1950,2026):
    dec=[d for d in by_year.get(y,[]) if d.month==12]; jan=[d for d in by_year.get(y+1,[]) if d.month==1]
    if len(dec)<6 or len(jan)<2: continue
    a=spx[dec[-6]]; b=spx[jan[1]]; res.append(b/a-1)
print("Santa rally years",len(res),"pos%",round(100*sum(x>0 for x in res)/len(res)),"avg",round(100*st.mean(res),2))
# levels
sd=sorted(spx); rec=max(spx[d] for d in sd if d.year==2026); recd=[d for d in sd if spx[d]==rec][0]
c=[spx[d] for d in sd]; print("2026 record",rec,recd,"200dma",round(st.mean(c[-200:]),1),"50dma",round(st.mean(c[-50:]),1))
nov=[(spx[d],d) for d in sd if d>=dt.date(2026,11,1)]; print("low since Nov 1",min(nov))
print("last",sd[-1],spx[sd[-1]], "VIX 2026 max",max((vix[d],d) for d in vix if d.year==2026))
out=[]
for i in ev:
    out.append({"date":str(days[i]),"vix":V[i],"r1m":fwd(i,21),"r6m":fwd(i,126),"min6m":(min(S[i:i+127])/S[i]-1)*100 if i+126<len(S) else None})
json.dump(out,open("hist.json","w"),indent=1)
print(len(out),"saved")
