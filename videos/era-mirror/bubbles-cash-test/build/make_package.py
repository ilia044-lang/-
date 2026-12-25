#!/usr/bin/env python3
"""Writes output/PACKAGE.md: YouTube description with chapter timecodes from build/timeline.json, sources, credits,
upload flags and the notes on where production differs from LESSONS.md and the approved plan."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TL = json.load(open(ROOT / "build/timeline.json"))
CH = {"c0": "Cold open: the list", "c1": "1996: The warning that came too early", "c2": "2000: The list",
      "c3": "The man who said Amazon would run out of cash", "c4": "The fiber nobody used",
      "c5": "2005: The speech they laughed at", "c6": "2026: The cash test", "c7": "What's different, and what to watch"}


def tc(t):
    t = int(t); return f"{t // 60}:{t % 60:02d}"


chapters = "\n".join(f"{tc(s['start'])} {CH[s['id']]}" for s in TL["scenes"])
total = TL["total"]
desc = f"""In March 2000, ten days after the Nasdaq peaked, a magazine printed a list: 207 internet companies and how many months each had before the cash ran out. Fifty-one of them had less than a year. Within months, many of those names were gone.

Alan Greenspan had warned that stocks were too expensive three years earlier, and the market kept climbing. This film follows the people who looked at cash instead of price in 2000, the ones who looked at hidden debt before 2008, and applies the same test to the AI boom of 2026: free cash flow, who is lending, and the weakest big customer.

Not financial advice. Numbers are as of December 2026; sources below.

{chapters}

SOURCES
Primary documents and data
- Alan Greenspan, "The Challenge of Central Banking in a Democratic Society", Dec 5, 1996: https://www.federalreserve.gov/BOARDDOCS/SPEECHES/19961205.htm
- Jack Willoughby, "Burning Up", Barron's, Mar 20, 2000 (article copy): https://pages.stern.nyu.edu/~adamodar/New_Home_Page/articles/cashburn.htm
- Federal Reserve Economic Data (FRED): NASDAQCOM, SP500, FEDFUNDS, DFF, DGS10: https://fred.stlouisfed.org
- Lucent Technologies FY2002 annual report (SEC, Exhibit 13): https://www.sec.gov/Archives/edgar/data/1006240/000095011702003045/ex13.htm
- Kansas City Fed, Jackson Hole symposium 2005, summary and general discussion: https://kansascityfed.org/documents/3310/PDF-Summary2005.pdf , https://www.kansascityfed.org/Jackson%20Hole/documents/3329/PDF-GD5_2005.pdf
- Raghuram Rajan, "Has Financial Development Made the World Riskier?", NBER w11728: https://www.nber.org/papers/w11728
- Bank for International Settlements, Quarterly Review, March 2026: https://www.bis.org/publ/qtrpdf/r_qt2603u.htm
- "The CAPE That Cried Wolf", Federal Reserve staff paper: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6900766
- NVIDIA and OpenAI announcement, Sept 22, 2025: https://nvidianews.nvidia.com/news/openai-and-nvidia-announce-strategic-partnership-to-deploy-10gw-of-nvidia-systems
- Cisco heritage, 2000 market cap: https://heritage.cisco.com/2000_marketcap/
Reporting
- CNN Money, world markets after the speech, Dec 6, 1996: https://money.cnn.com/1996/12/06/markets/euroreax_pkg/
- CNN Money, Amazon and the Lehman report, Jun 23, 2000: https://money.cnn.com/2000/06/23/companies/amazon/
- Internetnews, "Lehman bond analyst slays Amazon": https://internetnews.com/it-management/lehman-bond-analyst-slays-amazon
- CBS News, Pets.com shuts down: https://www.cbsnews.com/news/petscom-put-to-sleep
- Computerworld, Lucent and customer financing: https://www.computerworld.com/article/1449134/report-says-lucent-struggling-to-secure-credit.html
- Fortune, Nasdaq passes its 2000 peak, Apr 23, 2015: https://fortune.com/2015/04/23/nasdaq-supasses-internet-bubble-peak-to-set-new-record/
- Barry Popik on Chuck Prince's "dance" quote (Financial Times, July 2007): https://barrypopik.com/blog/we_have_to_dance_until_the_music_stops
- History.com, Lehman Brothers collapses: https://www.history.com/this-day-in-history/september-15/lehman-brothers-collapses
- Bloomberg, hyperscalers' shadow borrowing, Mar 16, 2026: https://www.bloomberg.com/news/articles/2026-03-16/ai-hyperscalers-shadow-borrowing-bolsters-private-credit-risks
- The Wall Street Journal, OpenAI revenue vs plan (via TechCrunch and City AM): https://techcrunch.com/2026/12/04/openais-annualized-revenue-reportedly-hovers-at-50b/ , https://cityam.com/openai-falls-behind-internal-revenue-target
- OpenAI Q3 operating loss: https://news.bgov.com/private-equity/openai-third-quarter-revenue-soars-nearly-50-to-10-billion
- Amazon Q3 2026 and AWS: https://windowsreport.com/amazon-q3-2026-revenue-hits-201-9-billion-as-aws-growth-surges-39-3/
- Alphabet Q3 2026, cloud and free cash flow: https://9to5google.com/2026/10/28/alphabet-q3-2026-earnings/
- AI capex as a share of GDP (Apollo): https://www.amcompute.com/insights/hyperscaler-capex-as-a-share-of-gdp
- Big tech AI spending plans: https://www.tomshardware.com/uk/tech-industry/big-tech/big-techs-ai-spending-plans-reach-725-billion
- Nvidia forward P/E: https://www.tikr.com/blog/below-130-a-share-nvidia-trades-at-less-than-10-times-next-years-earnings-whats-priced-in , https://247wallst.com/investing/2026/12/16/nvidia-stock-now-trades-at-just-8-3-times-forward-earnings/
- Fed decision, Dec 9, 2026: https://www.cnbc.com/2026/12/09/fed-rate-decision-december-2026-live-updates.html
- 10-year yield, Oct 2026: https://www.forbes.com/sites/garthfriesen/2026/10/07/why-the-10-year-treasury-yield-just-hit-a-24-year-high/

Photos: Federal Reserve Board (public domain, U.S. government work).
Documents shown are recreations built for this film; mastheads and covers are invented and are not the original publications.

MUSIC AND SOUND
Music: "Deep Blue Ambient Piano", "Hopeful Documentary Score 2", "Dark Hypnotic Electronic Pulse 1", "Music Box Waltz 2" (Soundza). The last three were made with AI.
Sound effects: soundza.com

Narration is an AI voice."""

notes = f"""# Package: Bubbles Don't Pop When They're Expensive

Length {tc(total)} ({total:.1f} s). Last 20 s: music only, free for the end screen. Subscribe line spoken at {tc(TL['scenes'][-1]['start'] + TL['scenes'][-1]['L'][-1])}.

## Upload settings (Ilia uploads; nothing was uploaded)
- Altered or synthetic content: **ON** (AI narration voice; three AI-made music tracks).
- Playlist: **Money**.
- Captions: upload `output/bubbles-cash-test.en.srt` (English).
- Cover: the one made by the manager session.
- Made for kids: No.

## Description
```
{desc}
```

## Where this differs from LESSONS.md and the approved plan
- Voice: Chatterbox (local, cloned from the channel's own synthetic Kokoro narrator, no real person's voice) instead of Kokoro (rule 7), as the plan specified.
- Fonts: Anton / Playfair Display / Barlow Condensed (rule 11), as the plan specified.
- Loudness: -16 LUFS integrated instead of the usual -14, as the plan specified.
- Summers: typographic name card, not the Treasury portrait (painted 2004 commission, copyright unclear).
- Five company logos: shown as plain names (no trademarks).
- Amazon -19%: shown as a number, no intraday chart (no licensed intraday data).
- Dow, S&P 2007-09 and CAPE: dated point-to-point bars, no invented curves (no licensed long series reachable).
- CAPE-H "about 25" line dropped (not verifiable). Cisco "-70% within a year" replaced by "-87% by Oct 2002".
- Lucent revenue: "more than two thirds" corrected to "more than half" (-57%, Lucent FY2002 annual report).
- Nvidia: on screen "UNDER 9x" (8.7x is a single source).
- Full change log: research/factcheck.md.
"""
(ROOT / "output").mkdir(exist_ok=True)
(ROOT / "output/PACKAGE.md").write_text(notes, encoding="utf-8")
assert "\u2014" not in desc and "\u2013" not in desc
print(chapters)
