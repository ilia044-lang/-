import sys, os, json, subprocess; sys.argv = ["x"]
import render_yr as R, yr_data as YD
from lines import CHAPTERS
def ts(t): t = int(t); return f"{t // 60}:{t % 60:02d}"
ch = [(0.0, f"{YD.MISS_HIGH} of 18 banks missed")] + [(R.CUTS[k] - 0.2, v.title().replace("2027", "2027")) for k, v in sorted(CHAPTERS.items())]
ch += [(R.END - 1, "Your turn")] if False else []
used = sorted({v[1] for k, v in R.PH.items() if os.path.exists(v[0])} | {v[1] for k, v in R.VIDS.items() if R.vid_ok(k)} | {R.CRED.get("huang", "")} - {""})
M = YD.MISS_HIGH
out = f"""# 2026 Year in Review (long, 16:9) · publish Fri Jan 1, 2027, 18:00 IL

**File:** year_in_review_2026.mp4 · cover = first 1.8 s · last 20 s = end-screen area (add Subscribe + "Market Week" video).
**Custom thumbnail:** cover_Y6_1080.png / thumbnail_Y6.png (same as cover_1080.png) (needs youtube.com/verify for custom thumbnails).

## Title (chosen)
2026 Stock Market Recap: Every Big Prediction, Scored

Alt: {M} of 18 Banks Missed the S&P 500 in 2026. One Didn't

## Description
In December 2025, 18 Wall Street firms published their S&P 500 targets for 2026. The S&P 500 ended the year at {YD.SPX:,.0f} ({YD.pc(YD.SPX_Y)}). {M} of the 18 targets were too high. Only Bank of America's 7,100 was below the close.

This video scores every big 2026 call: S&P targets, rate cuts, oil, the 10-year yield, gold, Bitcoin and recession odds. Then the five shocks that broke them, the winners and losers, and the 2027 dates and targets to watch.

Chapters
""" + "\n".join(f"{ts(t)} {n}" for t, n in ch) + f"""

Key numbers (data as of the Dec 31, 2026 close)
S&P 500 {YD.pc(YD.SPX_Y)} · Nasdaq {YD.pc(YD.NDQ_Y)} · Dow {YD.pc(YD.DOW_Y)} · Russell 2000 {YD.pc(YD.RUT_Y)}
WTI oil {YD.pc(YD.WTI_Y)} · Gold {YD.pc(YD.GOLD_Y)} · Bitcoin {YD.pc(YD.BTC_Y)} · Dollar index {YD.pc(YD.DXY_Y)} · 10-year {YD.TNX:.2f}%
Fed funds 4.00–4.25% after hikes on Sep 16 and Dec 9

2027 dates: Jan 8 jobs report · Jan 13 CPI · Jan 26–27 FOMC

Educational content only. Not financial advice.

Sources
Reuters factbox, Dec 24, 2025 (via BNN Bloomberg): 2026 S&P 500 targets
CNBC, Dec 15–22, 2025: strategist targets and quotes
Federal Reserve: FOMC statements Sep 16 and Dec 9, 2026; Summary of Economic Projections Dec 9, 2026; 2027 FOMC calendar
BLS 2027 release schedule
Kitco, Mining.com: JPMorgan gold forecasts · The Block: Standard Chartered Bitcoin targets
Bloomberg via Investing.com (Nov 20, 2026), FA Magazine, InvestingLive: 2027 targets
TechCrunch, NVIDIA: Jensen Huang resignation and return
AP, NPR: Iran strikes and the Strait of Hormuz · Quartz, CNBC: Dec 31, 2026 reports
Prices: Yahoo Finance daily closes, own calculations

Photo and video credits
""" + "\n".join(used) + """
Music: Soundza (soundza.com). Voice: Kokoro (AI narration).

## Tags
2026 stock market recap, stock market 2026, S&P 500 2026, wall street predictions, S&P 500 forecast 2027, stock market 2027, fed rate hike 2026, Kevin Warsh, nvidia stock, oil price 2026, bitcoin 2026, gold price 2026, year in review, market mind

## Pinned comment
""" + f"Which 2026 call surprised you most: the rate hikes, oil {YD.pc(YD.WTI_Y, 0)}, or Bitcoin {YD.pc(YD.BTC_Y, 0)}? Market Week will keep score on the 2027 targets as the year goes. Not financial advice." + """

## AI disclosure
Narration is AI-generated (Kokoro TTS). Mark "altered or synthetic content" = No for realistic people/events (no synthetic footage of real people); all photos and clips are real, licensed, credited on screen.
"""
open(os.path.join(R.HERE, "UPLOAD.md"), "w").write(out); print(out[:1500])
