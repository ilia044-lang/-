import json, subprocess, datetime as dt, statistics as st, sys
from concurrent.futures import ThreadPoolExecutor
U = """AAPL MSFT AMZN GOOGL META NVDA TSLA AVGO ORCL AMD NFLX ADBE CRM INTC CSCO QCOM TXN IBM NOW INTU AMAT MU LRCX KLAC ADI MRVL PANW CRWD FTNT ANET SNPS CDNS ASML TSM SHOP UBER ABNB PLTR SNOW DDOG NET ZS MDB TEAM WDAY ADSK PYPL SQ COIN HOOD SOFI JPM BAC WFC C GS MS SCHW BLK AXP V MA COF USB PNC BK KO PEP PG COST WMT TGT HD LOW MCD SBUX NKE LULU CMG YUM DPZ DIS CMCSA T VZ TMUS CHTR UNH LLY JNJ PFE MRK ABBV AMGN GILD BMY REGN VRTX ISRG TMO DHR ABT MDT SYK BSX ZTS CVS CI HUM ELV XOM CVX COP EOG SLB OXY MPC PSX VLO HAL DVN FANG KMI WMB CAT DE HON GE GEV RTX LMT NOC GD BA UPS FDX UNP CSX NSC ETN EMR PH ITW MMM DOV ROK CARR OTIS TT JCI LIN APD SHW ECL NUE FCX NEM SCCO MP ALB DOW DD PPG VMC MLM CRH NEE DUK SO D AEP EXC SRE XEL VST CEG NRG PLD AMT CCI EQIX SPG O WELL DLR PSA SPOT RBLX TTD APP DASH CPNG MELI SE BABA PDD JD BIDU NIO LI RIVN LCID F GM STLA TM HMC RACE DELL HPQ HPE SMCI WDC STX NTAP PSTG ON MCHP NXPI SWKS QRVO TER ENTG MPWR ARM AXON TDG HWM BKNG MAR HLT RCL CCL NCLH DAL UAL LUV AAL EXPE LYV CAVA ELF ONON DECK CROX TJX ROST BURL ORLY AZO TSCO ULTA BBY KR SYY ADM KHC GIS MDLZ HSY STZ MO PM BUD DEO TAP CL KMB CHD CLX EL WBD PARA FOXA NWSA EA TTWO ROKU PINS SNAP ZM DOCU OKTA TWLO U PATH AI IONQ RGTI QBTS RKLB ASTS LUNR JOBY ACHR SOUN BBAI CRWV NBIS ANT IREN CIFR MARA RIOT MSTR CLSK""".split()
def get(s):
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?range=1y&interval=1d"
    try:
        r = json.loads(subprocess.run(["curl", "-s", "-m", "20", "-A", "Mozilla/5.0", u], capture_output=True, text=True).stdout)
        d = r["chart"]["result"][0]; q = d["indicators"]["quote"][0]
        rows = [(dt.datetime.utcfromtimestamp(t).strftime("%Y-%m-%d"), o, h, l, c, v) for t, o, h, l, c, v in zip(d["timestamp"], q["open"], q["high"], q["low"], q["close"], q["volume"]) if c is not None and h is not None and v is not None]
        return s, rows
    except Exception as e: return s, None
with ThreadPoolExecutor(12) as ex: data = dict(ex.map(get, U))
json.dump(data, open("scan_data.json", "w"))
out = []
for s, rows in data.items():
    if not rows or len(rows) < 150: continue
    c = [r[4] for r in rows]; h = [r[2] for r in rows]; l = [r[3] for r in rows]; v = [r[5] for r in rows]
    last = c[-1]
    if rows[-1][0] != "2026-12-24": continue
    for look in (60, 90, 120):
        # resistance = max high in window ending 6 sessions ago
        win = slice(-look - 6, -6); R = max(h[win]); lo = min(l[win]); depth = (R - lo) / R * 100
        # breakout: a close > R within last 6 sessions, and prior closes in the window below R
        bo = [i for i in range(len(c) - 6, len(c)) if c[i] > R * 1.002]
        if not bo: continue
        i0 = bo[0]; av = st.mean(v[i0 - 50:i0]); vr = v[i0] / av
        above = (last / R - 1) * 100
        ma50 = st.mean(c[-50:]); ma200 = st.mean(c[-200:])
        if depth < 35 and -1 < above < 8 and last > ma50 > ma200 * 0.97:
            out.append((round(vr, 2), s, look, rows[i0][0], round(R, 2), round(last, 2), round(above, 1), round(depth, 1), round(last / ma200 - 1, 3)))
            break
for x in sorted(out, reverse=True)[:40]: print(x)
