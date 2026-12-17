# Market Mind · Friday Weekly Brief · Dec 18, 2026 (Short)

| File | What |
|---|---|
| `nvidia_weekly_brief_dec18_short.mp4` | 1080x1920, 58.3 s, -14.9 LUFS, 0 hard cuts, 9.4 MB (v2: index beat filled) |
| `cover_nvidia_weekly_brief_dec18.png` | Cover, which is also frame 1 of the video: NVIDIA / -50% / $2.9 TRILLION over the NVDA chart from Sep 15 to Dec 15 |

Data in this build: the daily close of **Wed Dec 16** (the bounce line). See "Friday swap" below.

## Title
Nvidia Lost $2.9 Trillion in 70 Days. Now What?

## Description
Nvidia closed at a record $239.24 on Oct 6, 2026 and at $119.22 on Dec 15, down 50% and about $2.9 trillion in market value. Here's what drove it and why index investors feel it. Prices are daily closes. Not financial advice. #Nvidia #NVDA #StockMarket

Sources: Yahoo Finance daily closes (NVDA, ^DJI); Nvidia Form 10-Q and Form 8-K filed Dec 9, 2026 (SEC EDGAR); State Street SPY holdings, as of Dec 15, 2026.
Voice: AI narration. Script and graphics made with AI assistance (Claude).
Music: soundza.com (AI-generated track).
Photos: Nvidia headquarters by Coolcaesar (CC BY-SA 4.0); Utah Data Center by Swilsonmc (CC BY-SA 3.0); Nasdaq Tower by Nielsoncaetanosalmeron (CC BY 4.0); Wall Street by Ajay Suresh (CC BY 4.0); NYSE by Jeffrey Zeldman (CC BY 2.0).

Subscribe to Market Mind for a weekly market breakdown.

## Pinned comment
Nvidia at half price: buying, waiting, or staying away? 👇

## Checks (all against daily closes, Yahoo Finance)
- Record close Oct 6, 2026: $239.24, the highest close in the past year.
- Dec 15 close: $119.22, which is -50.2% from the record. Oct 6 to Dec 15 is 70 days. Dec 15 is the lowest close since the record.
- $2.9 trillion: ($239.24 - $119.22) x 24.0B shares = $2.88T. The share count is from the 10-Q cover, as of Dec 7, 2026.
- Nov 23 candle: Nov 20 close $125.53, Nov 23 close $165.05 = +31.5%. Nov 23 was the first session after the board reinstated Huang on Sun Nov 22, per the 10-Q.
- "Every cent of it is gone": the Dec 16 close of $123.28 is still under $125.53.
- Dow: Dec 15 close 47,713.51. The Dec 31, 2025 close was 48,063.29, so -0.73% YTD. On Dec 14 the Dow was still up for 2026, at 48,499.55.
- Dec 16 bounce: $119.22 to $123.28 = +3.4%.

## What I changed after the checks
1. **Filing line.** The script said Huang and a former executive "are subjects of independent investigations", plural.
   - The filing describes ONE independent investigation by the Board, of Huang's relationship with a former executive of Megaspeed. It also covers policy violations by Ajay K. Puri, Nvidia's former EVP of Worldwide Field Operations.
   - Separate from that, government agencies are investigating: the SEC, the DOJ, the Department of Commerce and states.
   - New line: "Nvidia said its board is running an independent investigation into CEO Jensen Huang and a former top executive."
2. **Fines line.** The script said "possible material fines". The filing ties the fines to export controls: "potential fines and penalties related to this export control compliance matter are reasonably possible and could be material."
   - New line: "It also warned that export-control fines could be material."
   - Both quotes are shown word for word on screen, with the filing named.
3. **"The same day it hit bottom"** became **"The day it closed at one nineteen"**. "Bottom" would claim the low is in, and it would contradict the later line "Bounce, or bottom?".
4. **Added "Not financial advice."** spoken after the question, per the channel rule. It is also on screen the whole time.
5. **Ending.** "The full week is in Saturday's Market Week." is its own line, with a "MARKET WEEK · SATURDAY, DEC 19" pill. The last line, "Subscribe so you don't miss it.", is the subscribe ending: 2.2 s, a green SUBSCRIBE pill, and loop-safe back to the cover frame.
   - ⚠️ This line promises a Saturday video. Make sure it really comes out.
6. **Length.** 58.3 s instead of about 50 s, because of the more precise filing wording and the added disclaimer.
7. **Filing timeline.** Added on screen during the filing line: NOV 8 investigation opens, NOV 11 Huang resigns, NOV 22 reinstated. All three dates are from the same 10-Q.
8. **Index beat (0:31–0:37, fix approved Dec 17).** The panel used to be empty. It now shows SPY's top 5 holdings by weight, from State Street's SPY daily holdings file dated "As of 15-Dec-2026":
   - AAPL 8.02%, MSFT 5.26%, **NVDA 4.84% (#3)**, AMZN 4.13%, AVGO 2.79%.
   - The NVDA bar turns green on "and you own Nvidia", with the tag "NVDA = #3 HOLDING IN SPY".
   - The QQQ row says "Tracks the Nasdaq-100. Nvidia is one of the 100." **It shows no QQQ weight.** Invesco's holdings page and fact sheet did not load from here, and the Nasdaq weighting page needs a login, so I had no dated QQQ number.
   - If you have a dated QQQ weight (Invesco holdings as of a date), send it and I'll add it as a bar.
   - The Dow chart stays for the Dow line, with its own source label.
   - I checked the whole Short frame by frame at 2 fps: no other blank panel.

## Friday swap (Thursday's close; Micron reports Thu Dec 17 after the close)
1. Refresh the data: `python3 fetch_nv.py`.
2. Run `LATEST=2026-12-17 python3 nv.py report`.
3. In `nv_content.py`, rewrite `SWAP_LINE` and `SWAP_HEAD` to match Thursday. Example: "Thursday it rose/fell X percent." The `LATEST` mapping already includes 2026-12-17.
4. Two lines must still hold, and the asserts stop the build if they don't:
   - Thursday's close must be under $125.53, or "every cent is gone" is false.
   - Dec 15 must still be the lowest close.
5. Then: `python3 build.py && LATEST=2026-12-17 python3 nv.py voice && ... render && audio && cover`, then the 2-pass encode to under 10 MB (b:v 1150k).

## Sources
- Nvidia Form 10-Q, filed Dec 9, 2026: https://www.sec.gov/Archives/edgar/data/1045810/000104581026000101/nvda-20261025.htm
- Nvidia Form 8-K (Item 5.02), filed Dec 9, 2026: https://www.sec.gov/Archives/edgar/data/1045810/000104581026000100/nvda-20261207.htm
- Nvidia NT 10-Q, filed Dec 4, 2026: https://www.sec.gov/Archives/edgar/data/1045810/000104581026000095/q3fy27nt10-q.htm
- Share count (dei:EntityCommonStockSharesOutstanding): https://data.sec.gov/api/xbrl/companyconcept/CIK0001045810/dei/EntityCommonStockSharesOutstanding.json
- Yahoo Finance daily bars: https://query1.finance.yahoo.com/v8/finance/chart/NVDA and https://query1.finance.yahoo.com/v8/finance/chart/%5EDJI
- State Street SPY daily holdings (file states "Holdings: As of 15-Dec-2026"): https://www.ssga.com/us/en/intermediary/library-content/products/fund-data/etfs/us/holdings-daily-us-en-spy.xlsx
- Micron results date (Dec 17, after the close): https://investors.micron.com/
