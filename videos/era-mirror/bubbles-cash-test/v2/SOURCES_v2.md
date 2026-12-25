# Bubbles v2: every real source and its license

The script, voiceover, mix and timing are unchanged from v1 (commit 0dbc58b). Only the picture was rebuilt.
Every real item carries a source chip on screen while it is visible.

## Screen time

| | seconds | share |
|---|---|---|
| Real material full frame (video, photo, real page or official chart), with at most a label, source chip or one number | 405 | 42% |
| Real footage or photo full frame, sharp and dimmed, with a v1 text or number graphic over it | 394 | 41% |
| Dense v1 diagrams over a blurred real plate (cash list, burn grid, Lucent loop, risk grid, off-balance-sheet diagram, CAPE) | 135 | 14% |
| End screen (unchanged) | 20 | 2% |

So real material fills the frame for 84% of the film. Code graphics remain only for numbers and diagrams.
Of the first row, 32% of the film is real material with nothing on it but a label or source chip; the other 10% adds one number.
Numbers from the final render (compose.py --share): R 379.3 s, real photo held from v1 25.9 s, RT 394.1 s, G 135.4 s, end screen 20.0 s, total 954.7 s.

## Shorts v2
Both Shorts are rebuilt from the same sources in true 1080x1920 (see shorts/SHORTS_v2.md). Every item they show is in the tables below.
Short covers: A uses LOC photo 2011630168 (NYSE trading floor, Highsmith) and the Barron's page; B uses a frame at 3:31 of the
T-Mobile data center footage (Francisco Soto, Public Domain Mark) and the CNN Business page of Sept 24, 2025 (headline only).
Short B's Lucent section (first 22 s) sits on the Manhattan dusk photo: no free-licensed Lucent footage or photo was found.

## Video (all public domain)

| Item | Where in film | Source | License |
|---|---|---|---|
| House Oversight Committee hearing "Causes and Effects of the Lehman Brothers Bankruptcy", Oct 6, 2008 (wide room shots only; no person is named) | 0:49, 7:18, 8:52, 8:56, 9:17, 9:36, 13:54 | https://archive.org/details/gov.house.ogr.20081006_hrs05RFM2154 | CC0, U.S. House of Representatives recording (U.S. government work) |
| House Financial Services Committee hearing "Monetary Policy and the State of the Economy (Part 1)", Feb 26, 2008 (wide room shots only) | 9:12, 13:58 | https://archive.org/details/gov.house.hbs.hrs05F_S2128_080226 | CC0, U.S. House recording |
| QTS data center, Aurora, Colorado, 2026 | 0:28, 5:14, 9:45, 13:02, 14:03, 14:34 | https://archive.org/details/QTS-Data-Center-In-Aurora-Colorado-USA-Massive-Data-Center-160-mega-watts | Public Domain Mark, by the creator Francisco Soto |
| T-Mobile data center, Aurora, Colorado, May 2026 | 5:24, 9:53, 12:05, 12:53, 14:25 | https://archive.org/details/T-Mobile-Data-Center-in-Aurora-Colorado-USA-May-2026 | Public Domain Mark, by the creator Francisco Soto |

Note: Dick Fuld's own testimony from that Oct 6, 2008 hearing is not on archive.org (only the expert panel is), so v2 shows the hearing room and never claims a face is Fuld.

## Photos

| Item | Source | License |
|---|---|---|
| NYSE trading floor (3 photos) | Library of Congress 2011634218, 2011630168, 2011632435 (Carol M. Highsmith) | No known restrictions on publication |
| Wall Street; Charging Bull; Federal Hall | LOC 2011630646, 2011630801, 2010630629 (Highsmith) | No known restrictions |
| Lower Manhattan aerial, before 2001; Manhattan at dusk | LOC 2011631170, 2011632074 (Highsmith) | No known restrictions |
| Grand Teton / Jackson Hole, Wyoming (2) | LOC 2011636226, 2017688072 (Highsmith) | No known restrictions |
| Alan Greenspan, Board meeting Oct 10, 2000; Greenspan 2004; Kevin Warsh press conference Dec 9, 2026 | federalreserve.gov/photogallery (also used in v1) | Federal Reserve Board photo, public domain |
| Eccles Building, Washington | https://www.federalreserve.gov/photogallery/files/ec_05.jpg | Federal Reserve Board photo, public domain |

Item pages: `https://www.loc.gov/item/<id>/`.

## Real pages (brief headline screenshots, source on screen)

| Page | URL | Used for |
|---|---|---|
| Barron's, "Burning Up", Mar 20, 2000 (copy hosted by NYU Stern, Aswath Damodaran) | https://pages.stern.nyu.edu/~adamodar/New_Home_Page/articles/cashburn.htm | headline, byline, "at least 51", "207 companies", "74% had negative cash flows", Amazon "only 10 months' worth of cash", opening question |
| Greenspan, "The Challenge of Central Banking in a Democratic Society", Dec 5, 1996 | https://www.federalreserve.gov/BOARDDOCS/SPEECHES/19961205.htm | date line and the "irrational exuberance" sentence (U.S. government work) |
| CBS News, "Pets.com Put To Sleep", Nov 7, 2000 | https://www.cbsnews.com/news/petscom-put-to-sleep | Pets.com shutdown |
| CNN, "Lehman Brothers collapse stuns global markets", Sep 15, 2008 | https://www.cnn.com/2008/BUSINESS/09/15/lehman.merrill.stocks.turmoil/index.html | Lehman collapse |
| CNN Business, "Welcome to the much bigger, messier era of 'too big to fail'", Sep 24, 2025 | https://www.cnn.com/2025/09/24/business/big-tech-nvidia-chatgpt-funding-nightcap | Nvidia and OpenAI |
| CNN Business, "Yet another OpenAI financial entanglement is renewing fears of a repeat of the dot-com era", Oct 7, 2025 | https://www.cnn.com/2025/10/07/business/openai-nvidia-bubble-nightcap | Nvidia and OpenAI |
| CNN Business, "Big Tech's massive spending is back in focus on Wall Street", May 4, 2026 | https://www.cnn.com/2026/05/04/investing/us-stocks-tech-ai | paid from profits |
| CBS News, "Cracks are forming in the AI boom", Dec 17, 2026 | https://www.cbsnews.com/news/ai-spending-growth-2027-economy-401k/ | cash flow turning |
| CNN Business, "The real question we should all be asking about AI", Oct 30, 2026 | https://www.cnn.com/2026/10/30/business/ai-stocks-bonds-debt | borrowing |
| CNN Business, "Tech stocks drop after report that OpenAI's revenue is lower than expected", Oct 8, 2026 | https://www.cnn.com/2026/10/08/investing/openai-nasdaq-stocks | OpenAI revenue |
| CBS News, "Federal Reserve raises interest rates by a quarter point...", Dec 9, 2026 | https://www.cbsnews.com/news/fomc-meeting-fed-interest-rate-decision-december-2026/ | Warsh hike |

These are short screenshots of headlines and a few sentences, shown with the outlet and date on screen, as commentary in a documentary. No CNN, CBS or Bloomberg TV video is used.

## Official data charts (FRED, Federal Reserve Bank of St. Louis)

Recoloured dark to match the film (colours only; data, axes and labels unchanged). Values checked against the FRED CSV on Dec 25, 2026.

| Chart | Series | Check |
|---|---|---|
| Nasdaq 1995 to 2003 | NASDAQCOM | peak 5,048.62 on Mar 10, 2000 |
| Fed funds 1998 to 2008 | FEDFUNDS | 4.74% (May 1999) to 6.53% (Jun 2000); 1.00% (May 2004) to 5.24% (Jul 2006) |
| 10-year Treasury 2025 to 2026 | DGS10 | 5.31% on Oct 5, 2026 |
| S&P 500, Jun to Dec 2026 | SP500 | record 7,818.93 on Oct 6; 6,893.46 on Dec 15 = -11.8% |

## Not used, and why

- Wayback Machine screenshots (pets.com, amazon.com 2000, webvan, lucent, lehman.com): web.archive.org can't be added to this environment.
- SEC filing pages (Lucent 10-K, Amazon 2000): sec.gov requires a contact email in the request header; I don't send Ilia's email to outside services.
- FOMC press conference video: published on YouTube only (blocked here).
- Bush and Paulson 2008 addresses: the only copies found on archive.org are CNN Money clips (excluded, Content ID risk).
- Flickr/Openverse CC photos and Commons: rate-limited (HTTP 429) during this session.
- Nvidia, Microsoft and Google press-kit B-roll: their press hosts are blocked here.
