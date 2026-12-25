"""Bubbles v2 edit decision list.

Times are film seconds on the unchanged v1 timeline (audio, VO and timing are untouched).
Kinds:
  R   real material full frame (video, photo or real page), optional label / number / source chip
  RT  real material full frame, sharp, with the v1 text or number graphic keyed over it
  V   v1 picture unchanged (already real: Fed photos of Greenspan and Warsh, and the end screen)
  G   v1 number graphic keyed over a dim, blurred real plate (any gap is G)
Source specs: ("video", name, in_s, z0, z1, cx, cy) / ("still", name, z0, z1, (x0,y0), (x1,y1))
              ("page", name, focus, hl)  focus = list of hl group indices or a pixel rect
"""

def vid(n, t, z0=1.0, z1=1.07, cx=.5, cy=.5): return ("video", n, t, z0, z1, cx, cy)
def st(n, z0=1.0, z1=1.12, a=(.5, .5), b=(.5, .5)): return ("still", n, z0, z1, a, b)
def pg(n, focus=None, hl=()): return ("page", n, focus, list(hl))

# Source chips (shown bottom right on every real shot)
LOC = "Carol M. Highsmith / Library of Congress (no known restrictions)"
FEDP = "Federal Reserve Board photo (public domain)"
HOUSE = "U.S. House of Representatives video (public domain)"
SOTO = "Francisco Soto via archive.org (Public Domain Mark)"
BARRONS = "Barron's, March 20, 2000 (copy hosted by NYU Stern)"
FED96 = "Federal Reserve Board, Greenspan speech, Dec. 5, 1996"

EDL = [
    # ---- dense diagrams stay over a blurred plate (G); every other gap is RT over the chapter plate
    (6.35, 20.25, "G", {}), (177.20, 192.30, "G", {}), (264.60, 291.70, "G", {}), (346.10, 370.00, "G", {}),
    (482.30, 498.20, "G", {}), (660.40, 675.90, "G", {}), (788.80, 812.80, "G", {}),
    # ---- c0 cold open
    (1.20, 6.35, "R", dict(src=pg("barrons_head", [0], [(0, .25)]), chip=BARRONS)),
    (20.25, 28.40, "R", dict(src=pg("fred_nasdaq", (820, 60, 520, 330)), chip="Nasdaq, Inc. via FRED, St. Louis Fed",
                             num=("5,048", "NASDAQ CLOSE, MARCH 10, 2000"))),
    (28.40, 38.20, "R", dict(src=vid("qts", 0, 1.0, 1.08), chip=SOTO, num=("$700 BILLION+", "AI SPENDING IN 2026"),
                             label=("QTS DATA CENTER", "AURORA, COLORADO, 2026"))),
    (44.10, 49.40, "R", dict(src=st("loc_nyse_a", 1.0, 1.12, (.45, .5), (.55, .45)), chip=LOC,
                             label=("NEW YORK STOCK EXCHANGE", "TRADING FLOOR"))),
    (49.40, 54.80, "R", dict(src=vid("hear08", 942.5, 1.0, 1.06), chip=HOUSE,
                             label=("HOUSE HEARING ON THE LEHMAN BANKRUPTCY", "WASHINGTON, OCTOBER 6, 2008"))),
    (54.80, 60.20, "R", dict(src=st("gs_3732", 1.0, 1.1, (.5, .45), (.5, .4)), chip=FEDP,
                             label=("ALAN GREENSPAN", "FED BOARD MEETING, OCTOBER 10, 2000"))),
    (60.20, 72.30, "RT", dict(bg=st("loc_wallst", 1.05, 1.18, (.5, .55), (.5, .45)), chip=LOC)),
    # ---- c1 1996
    (72.30, 74.90, "RT", dict(bg=st("fed_ec", 1.0, 1.08), chip=FEDP)),
    (74.90, 79.30, "R", dict(src=st("fed_ec", 1.05, 1.15, (.5, .5), (.5, .45)), chip=FEDP,
                             label=("WASHINGTON, D.C.", "FEDERAL RESERVE, ECCLES BUILDING"))),
    (79.30, 90.60, "V", {}),
    (90.60, 94.60, "R", dict(src=pg("fed1996_top", [1], [(1, .2)]), chip=FED96)),
    (94.60, 101.30, "R", dict(src=pg("fed1996_exub", [0], [(0, .3)]), chip=FED96)),
    (107.80, 114.00, "V", {}),
    (114.00, 119.00, "RT", dict(bg=st("loc_wallst", 1.0, 1.1, (.5, .4), (.5, .5)), chip=LOC)),
    (129.40, 136.70, "R", dict(src=st("loc_nyse_b", 1.0, 1.12, (.5, .55), (.5, .45)), chip=LOC,
                             label=("NEW YORK STOCK EXCHANGE", "TRADING FLOOR"))),
    (136.70, 141.70, "R", dict(src=st("loc_wallst", 1.12, 1.0, (.5, .45), (.5, .55)), chip=LOC,
                             label=("WALL STREET", "NEW YORK"))),
    (149.40, 152.90, "RT", dict(bg=st("loc_fedhall", 1.0, 1.08), chip=LOC)),
    # ---- c2 the list
    (152.90, 155.60, "RT", dict(bg=st("loc_nyse_a", 1.0, 1.08, (.4, .5), (.45, .5)), chip=LOC)),
    (155.60, 163.00, "R", dict(src=pg("barrons_head", [0, 1], [(0, .1), (1, .45)]), chip=BARRONS)),
    (163.00, 170.70, "R", dict(src=pg("barrons_head", [2], [(2, .2)]), chip=BARRONS,
                               label=("JACK WILLOUGHBY", "REPORTER, BARRON'S"))),
    (170.70, 177.20, "R", dict(src=st("loc_nyse_a", 1.12, 1.0, (.6, .5), (.5, .5)), chip=LOC,
                               label=("NEW YORK STOCK EXCHANGE", "TRADING FLOOR"))),
    (192.30, 197.30, "R", dict(src=pg("barrons_51", [0, 1], [(0, .15), (1, .45)]), chip=BARRONS)),
    (197.30, 203.80, "R", dict(src=pg("barrons_amzn", [1], [(1, .25)]), chip=BARRONS)),
    (203.80, 216.90, "R", dict(src=pg("barrons_q", [0, 1], [(0, .05), (1, .4)]), chip=BARRONS)),
    (216.90, 218.30, "RT", dict(bg=st("loc_nyse_c", 1.0, 1.06), chip=LOC)),
    (218.30, 226.50, "R", dict(src=pg("cbs_pets", [0, 1], [(0, .1), (1, .45)]), chip="CBS News, November 7, 2000")),
    (232.10, 240.70, "R", dict(src=pg("fred_nasdaq", (960, 120, 640, 760)), chip="Nasdaq, Inc. via FRED, St. Louis Fed",
                               num=("-78%", "NASDAQ, MARCH 2000 TO OCTOBER 2002"))),
    # ---- c3 Ravi Suria
    (255.50, 258.10, "RT", dict(bg=st("loc_lowman", 1.0, 1.08), chip=LOC)),
    (258.10, 264.60, "R", dict(src=st("loc_lowman", 1.0, 1.14, (.5, .5), (.55, .45)), chip=LOC,
                               label=("LOWER MANHATTAN", "NEW YORK, BEFORE 2001"))),
    (291.70, 304.00, "RT", dict(bg=st("loc_bull", 1.0, 1.15, (.5, .5), (.55, .45)), chip=LOC)),
    (314.50, 324.80, "R", dict(src=vid("qts", 120, 1.0, 1.08), chip=SOTO, num=("$46 BILLION", "AWS REVENUE, Q3 2026"),
                               label=("QTS DATA CENTER", "AURORA, COLORADO, 2026"))),
    (324.80, 332.10, "R", dict(src=vid("tmo", 150, 1.0, 1.06), chip=SOTO,
                               label=("T-MOBILE DATA CENTER", "AURORA, COLORADO, MAY 2026"))),
    (332.10, 338.30, "R", dict(src=st("loc_dusk", 1.0, 1.12, (.4, .5), (.6, .5)), chip=LOC,
                               label=("MANHATTAN", "NEW YORK"))),
    # ---- c4 fiber
    (343.50, 346.10, "RT", dict(bg=st("loc_dusk", 1.0, 1.06), chip=LOC)),
    (395.80, 406.30, "R", dict(src=st("loc_bull", 1.0, 1.14, (.45, .5), (.55, .5)), chip=LOC,
                               num=("$555 BILLION", "CISCO MARKET VALUE, MARCH 2000"))),
    (420.80, 426.40, "R", dict(src=pg("cnn_2025_nvda_openai", [0], [(0, .2)]), chip="CNN Business, September 24, 2025")),
    (426.40, 432.00, "R", dict(src=pg("cnn_2025_dotcom_fears", [0], [(0, .2)]), chip="CNN Business, October 7, 2025")),
    (438.50, 447.50, "RT", dict(bg=vid("hear08", 3013.5, 1.0, 1.06), chip=HOUSE)),
    # ---- c5 Jackson Hole
    (447.50, 450.10, "RT", dict(bg=st("loc_teton", 1.0, 1.06), chip=LOC)),
    (450.10, 455.40, "R", dict(src=st("loc_teton", 1.0, 1.12, (.45, .5), (.55, .5)), chip=LOC,
                               label=("JACKSON HOLE, WYOMING", "GRAND TETON NATIONAL PARK"))),
    (455.40, 460.40, "R", dict(src=st("loc_teton2", 1.0, 1.1, (.5, .55), (.5, .45)), chip=LOC)),
    (460.40, 465.00, "V", {}),
    (465.00, 482.30, "RT", dict(bg=st("loc_teton2", 1.12, 1.0, (.55, .5), (.45, .5)), chip=LOC)),
    (498.20, 508.80, "RT", dict(bg=st("loc_teton", 1.1, 1.0), chip=LOC)),
    (508.80, 517.90, "R", dict(src=st("loc_nyse_b", 1.12, 1.0, (.5, .45), (.5, .55)), chip=LOC,
                               kicker="CITIGROUP CEO CHUCK PRINCE, JULY 2007")),
    (517.90, 527.10, "RT", dict(bg=st("loc_nyse_b", 1.0, 1.08), chip=LOC)),
    (527.10, 532.00, "R", dict(src=pg("cnn_2008_lehman", [0], [(0, .2)]), chip="CNN, September 15, 2008")),
    (532.00, 536.90, "R", dict(src=vid("hear08", 1050.5, 1.0, 1.06), chip=HOUSE,
                               label=("HOUSE HEARING ON THE LEHMAN BANKRUPTCY", "OCTOBER 6, 2008"))),
    (536.90, 552.50, "RT", dict(bg=vid("hear08", 6264, 1.0, 1.06), chip=HOUSE, dim=0.5)),
    (576.20, 583.30, "RT", dict(bg=vid("hear08", 6620.5, 1.0, 1.04), chip=HOUSE, dim=0.5)),
    (552.50, 557.60, "R", dict(src=vid("fsc08", 5433.5, 1.0, 1.06), chip=HOUSE,
                               label=("HOUSE FINANCIAL SERVICES COMMITTEE", "HEARING ON THE ECONOMY, FEB. 26, 2008"))),
    (557.60, 561.50, "R", dict(src=vid("hear08", 6218.5, 1.0, 1.05), chip=HOUSE)),
    (561.50, 568.80, "R", dict(src=pg("fred_fedfunds", (150, 40, 520, 800)), chip="Federal funds rate via FRED, St. Louis Fed",
                               num=("4.75% > 6.5%", "FED FUNDS RATE, 1999 TO 2000"))),
    (568.80, 576.20, "R", dict(src=pg("fred_fedfunds", (800, 40, 600, 800)), chip="Federal funds rate via FRED, St. Louis Fed",
                               num=("1% > 5.25%", "FED FUNDS RATE, 2004 TO 2006"))),
    # ---- c6 2026
    (583.30, 585.90, "RT", dict(bg=vid("tmo", 60, 1.0, 1.04), chip=SOTO)),
    (585.90, 593.50, "R", dict(src=vid("qts", 36, 1.0, 1.07), chip=SOTO,
                               label=("QTS DATA CENTER", "AURORA, COLORADO, 2026"))),
    (593.50, 602.00, "R", dict(src=vid("tmo", 96, 1.0, 1.07), chip=SOTO,
                               num=("$700 BILLION+", "MICROSOFT, AMAZON, ALPHABET, META, ORACLE"))),
    (620.80, 623.50, "R", dict(src=pg("barrons_head", [0], [(0, .1)]), chip=BARRONS)),
    (623.50, 630.20, "R", dict(src=pg("cnn_2026_bigtech_spend", [0], [(0, .2)]), chip="CNN Business, May 4, 2026")),
    (647.60, 656.00, "R", dict(src=pg("cbs_2026_ai_cracks", [0], [(0, .2)]), chip="CBS News, December 17, 2026")),
    (656.00, 660.40, "R", dict(src=pg("cnn_2026_ai_debt", [0], [(0, .2)]), chip="CNN Business, October 30, 2026")),
    (675.90, 688.20, "R", dict(src=pg("cnn_2026_openai_rev", [0, 1], [(0, .1), (1, .45)]), chip="CNN Business, October 8, 2026")),
    (708.50, 712.60, "R", dict(src=pg("cbs_2026_fed_hike", [0], [(0, .15)]), chip="CBS News, December 9, 2026")),
    (712.60, 716.40, "V", {}),
    (716.40, 725.00, "R", dict(src=pg("fred_dgs10", (1000, 40, 600, 800)), chip="U.S. Treasury 10-year yield via FRED, St. Louis Fed",
                               num=("5.3%", "10-YEAR TREASURY YIELD, OCTOBER 2026"))),
    (725.00, 742.70, "RT", dict(bg=vid("tmo", 300, 1.0, 1.08), chip=SOTO)),
    # ---- c7 what's different
    (742.70, 745.30, "RT", dict(bg=vid("qts", 200, 1.0, 1.04), chip=SOTO)),
    (745.30, 754.70, "R", dict(src=st("loc_wallst", 1.0, 1.14, (.5, .55), (.5, .45)), chip=LOC,
                               label=("WALL STREET", "NEW YORK"))),
    (773.00, 782.20, "R", dict(src=vid("tmo", 330, 1.0, 1.07), chip=SOTO, num=("+103%", "GOOGLE CLOUD, ONE-YEAR GROWTH"))),
    (782.20, 788.80, "R", dict(src=vid("qts", 300, 1.0, 1.06), chip=SOTO)),
    (812.80, 820.60, "RT", dict(bg=st("loc_nyse_a", 1.0, 1.1), chip=LOC)),
    (820.60, 831.70, "R", dict(src=pg("fred_sp500", (700, 40, 900, 800)), chip="S&P Dow Jones Indices via FRED, St. Louis Fed",
                               num=("-11.8%", "S&P 500, OCT. 6 RECORD TO DEC. 15 LOW"))),
    (831.70, 834.10, "RT", dict(bg=st("loc_dusk", 1.0, 1.06), chip=LOC)),
    (834.10, 838.60, "R", dict(src=vid("hear08", 6620, 1.0, 1.05), chip=HOUSE,
                               label=("HOUSE HEARING ON THE LEHMAN BANKRUPTCY", "OCTOBER 6, 2008"))),
    (838.60, 843.00, "R", dict(src=vid("fsc08", 5438.6, 1.0, 1.05), chip=HOUSE)),
    (843.00, 849.40, "R", dict(src=vid("qts", 84, 1.0, 1.06), chip=SOTO)),
    (865.40, 874.80, "R", dict(src=vid("tmo", 204, 1.0, 1.07), chip=SOTO,
                               label=("DATA CENTER COOLING UNITS", "AURORA, COLORADO, 2026"))),
    (874.80, 906.50, "RT", dict(bg=vid("qts", 220, 1.0, 1.1), chip=SOTO)),
    (906.50, 911.50, "R", dict(src=pg("fed1996_exub", [0], [(0, .15)]), chip=FED96)),
    (911.50, 916.90, "R", dict(src=pg("barrons_q", [0], [(0, .15)]), chip=BARRONS)),
    (916.90, 922.60, "R", dict(src=pg("barrons_amzn", [1], [(1, .15)]), chip=BARRONS)),
    (922.60, 927.00, "R", dict(src=st("loc_dusk", 1.0, 1.1, (.45, .5), (.55, .5)), chip=LOC)),
    (927.00, 934.70, "RT", dict(bg=st("loc_dusk", 1.1, 1.18), chip=LOC)),
    (934.70, 954.739, "V", {}),
]

# Chapter plates behind gaps (RT: sharp, dimmed; G: blurred) by film time
BG = [
    (0.0, ("still", "loc_nyse_a")), (28.4, ("video", "qts", 150)), (72.3, ("still", "loc_wallst")),
    (152.9, ("still", "loc_nyse_a")), (255.5, ("still", "loc_lowman")), (343.5, ("still", "loc_dusk")),
    (415.6, ("video", "tmo", 140)), (447.5, ("still", "loc_teton2")), (527.0, ("video", "hear08", 3000)),
    (583.3, ("video", "tmo", 100)), (742.7, ("video", "qts", 200)),
]
