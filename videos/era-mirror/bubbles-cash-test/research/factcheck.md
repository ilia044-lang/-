# Fact check before render (25 Dec 2026)

Raw notes with source quotes: `factcheck_raw.md` (from web-search snippets; the pages themselves could not be opened from this container).
Market data checked directly against FRED (St. Louis Fed) series: NASDAQCOM, SP500, FEDFUNDS, DFF, DGS10 (files in `assets/data/`).

## The 4 "verify before render" items: all pass, all lines kept
| Item | Result |
|---|---|
| Nasdaq back above its 2000 high only in 2015 | PASS. FRED NASDAQCOM: high 5,048.62 on 10 Mar 2000; first close above it 5,056.06 on 23 Apr 2015. |
| World markets dipped the next morning (Greenspan, 5 Dec 1996) | PASS. Nikkei -3.2%, DAX about -4%, FTSE -2.2% close (-4% intraday). The ticker strip stays, with these numbers. |
| Summers: "slightly Luddite premise", "largely misguided" | PASS (KC Fed 2005 proceedings, as indexed). |
| Prince: "as long as the music is playing, you've got to get up and dance" | PASS (FT, 9 Jul 2007 online). |

## Other lines: changed or dropped (the rule: no line goes out that is wrong or has no source)
| Script line | Problem | What was done |
|---|---|---|
| "close to a trillion dollars" (cold open and Ch.6) | 2026 guidance adds up to about $735B for the four, about $800B with Oracle. $1T+ is the 2027 forecast. | Now "more than seven hundred billion dollars". Counter: "$700 BILLION+ / YEAR". |
| "On November 12th, Nvidia announced that Jensen Huang ... had resigned as CEO. The company gave no reason." | Out of date: the board brought him back on 22/23 Nov; later filings gave reasons. A living person, a story still moving. | Line and card DROPPED. |
| "More than 420 billion dollars in corporate bonds since January 2025." | Not verifiable; $420B looks like a 2027 issuance forecast. | Number DROPPED; "So they're borrowing." stays. Bond counter dropped. |
| "His corrected version puts today closer to 25. Still expensive. Nowhere near 2000." | No source for a current corrected value of 25. | Now: his corrected measure says the headline number makes stocks look more expensive than they are. "Still expensive." No "25" on screen. |
| "the S&P 500 sank close to ten percent below its October record" | FRED SP500: record 7,818.93 on 6 Oct; low 6,893.46 on 15 Dec (-11.8%); 7,378 on 23 Dec. | Now "fell almost twelve percent". On screen "-11.8%". |
| "Amazon's stock falls more than nineteen percent during the day" | It closed down about 19%. | Now "falls nineteen percent that day". |
| "Lucent took about 3.5 billion dollars in loan losses" | The $3.5B is customer-financing and bad-debt write-offs. | Now "wrote off about 3.5 billion dollars in loans to customers who couldn't pay". |
| "according to documents reported by The Wall Street Journal and Reuters" / "operating loss" | Reuters not found for these figures; the loss is an adjusted figure. | Now "reported by The Wall Street Journal" and "adjusted operating loss". |
| "run by an analyst named Greg Kyle" | Confirmed in the article itself (copy saved: research/barrons_2000-03-20_burning_up_copy.htm): "says Greg Kyle, founder of New York-based Pegasus Research International". | Kept, worded as "founded by Greg Kyle". |

| "Within a year of the peak, the stock had fallen about seventy percent." (Cisco) | No dated source for a 70% fall within one year. Documented: $80.06 peak (27 Mar 2000) to the Oct 2002 trough, about -87%. | Now "By the fall of 2002, the stock had lost almost ninety percent." On screen "-87%". |
| Dow 1996-2000 line, S&P 2007-09 line, CAPE 1990-2026 line | No licensed daily/monthly series reachable here (FRED keeps only 10 years of these indexes; the Shiller data host reset the connection; stooq is behind a browser check, not bypassed). | Shown as dated point-to-point graphics from the confirmed numbers: Dow 6,437 (5 Dec 1996) to 10,787 (end 2000, +68%); S&P 1,565 (9 Oct 2007) to 677 (9 Mar 2009, -57%); CAPE 44.2 (Dec 1999) vs 38.3 (Dec 2026). No invented curve. |
| Summers portrait | Treasury's painted portrait is by Everett Raymond Kinstler (2004 commission); its copyright status is not clear. | Not used: typographic name card, like Rajan and Suria. |

## Checked and kept as written
Fed funds 4.75 to 6.5 (1999-2000) and 1 to 5.25 (2004-06), FRED. 2026 hikes on 17 Sep and 10 Dec (target 4.00-4.25), FRED DFF. 10-year 5.31% on 5 Oct 2026, highest since May 2002, FRED DGS10. Nasdaq -78% to 9 Oct 2002, FRED. Dow 6,437 on 5 Dec 1996; +68% by end of 2000 ("another seventy percent"). Barron's 207 / 51 / 74% / Amazon 10 months / opening question. Suria 28 pages, quotes, 95 cents over 13 quarters, "pure hogwash", $1B+. Pets.com Feb to Nov 2000. Cisco $555B and >150x. Rajan title; Jackson Hole 2005 theme "The Greenspan Era". S&P 1,565 to 676. Lehman 15 Sep 2008. BIS "shadow borrowing". 2.4% / 1.2% / 3.3% of GDP. Amazon FCF +$14.8B to -$42.4B, Alphabet Q3 -$9.1B, group negative in 2027. AWS $46B (+39%), Google Cloud +103%. OpenAI ~$50B, ~20% below plan, ~$11B adjusted Q3 loss, ~$750B compute. Nvidia forward P/E 8.7 on 10 Dec. CAPE 38.3 vs 44.2. Nvidia up to $100B in OpenAI (Sept 2025).

## Company rows for the cold-open list (all from the article text, no invented months)
drkoop.com 3 · MyPoints.com 4 · Egghead.com 4.4 · FTD.com about 6 · PurchasePro 10.2 · eToys 11 · Pilot Network Services about 10 (after a new investment) · Amazon.com 10. Named as likely to run out within 12 months, no month figure given: CDNow, Secure Computing, Medscape, Infonautics, Intraware, Peapod (shown as "< 12").

## Added during production (25 Dec 2026)
| Claim | Finding | Change |
|---|---|---|
| "by 2002 its revenue had fallen by more than two thirds" (Lucent) | Not in the first fact check. Lucent's FY2002 annual report (SEC, Exhibit 13): "Revenues declined during fiscal 2002 and 2001 by 42% and 26%, respectively". Combined: 1 - 0.58 x 0.74 = about 57% from FY2000 to FY2002. Against the original FY2000 report ($33.8B) to FY2002 ($12.3B) it is about 64%. Neither reaches two thirds. Source: https://www.sec.gov/Archives/edgar/data/1006240/000095011702003045/ex13.htm | Now "fallen by more than half". On screen "-57%". |
| Nvidia "under nine times" next-year earnings | 8.7x at the Dec 10 close is one source (TIKR); other trackers 8.1 to 8.3x mid-December. | On screen "UNDER 9x", not a single decimal figure. |
| Cisco "more than 150 times" | Sources range from 100x to over 200x. | On screen ">150x". |
