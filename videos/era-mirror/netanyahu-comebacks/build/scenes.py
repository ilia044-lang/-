"""Shot list for "Netanyahu Lost Power Twice. Both Times He Came Back".
Each function gets a Scene (gen.py): sc.l(i) start of line i, sc.e(i) its end, sc.end(i) start of the next line.
Colours: amber = Netanyahu and his side, cyan = the side that beat him, grey = everyone else. No party logos.
Every number on screen is a row of research/facts.md. Photo stamps carry the date the photo was taken."""
import sys
AMBER, CYAN, GREY, INK = "#e6a94e", "#56c8f5", "#7d7f86", "#f3efe6"
HAVE = lambda slug: sys.modules["__main__"].imsize(slug) is not None


def big(sc, t0, t1, num, label, sub=None, col="a", suf="", head=None, dur=1.2, frm=0):
    """One number, counted, then held (treatment 3)."""
    ex = '<div class="fill"></div>'
    if head:
        ex += sc.block(sc.label(head, 0, 0, 34, "mono dim", 1600, "center"), t0 + 0.05, 160, 230)
    ex += sc.counter(t0 + 0.2, frm, num, 160, 320, 300, f"serif {col}", 1600, "center", dur=dur, suf=suf)
    ex += sc.block(sc.label(label, 0, 0, 44, "mono n", 1600, "center"), t0 + 0.6, 160, 680)
    if sub:
        ex += sc.block(sc.label(sub, 0, 0, 30, "mono dim", 1600, "center"), t0 + 1.0, 160, 760)
    return sc.clip(t0, t1, ex)


def over_text(sc, t, text, size=72, y=330, w=900, sub=None, subcls="mono a"):
    ex = sc.words(text, t, t + min(1.4, 0.12 * len(text.split()) + 0.3), 110, y, w, size, cls="serif n")
    if sub:
        ex += sc.block(sc.label(sub, 0, 0, 30, subcls, w), t + 0.5, 116, y - 56)
    return ex


def quote_2026(sc, t0, t1):
    rows = [("\u201cIt will fall [[much quicker than you think.]]\u201d", t0 + 0.2, t0 + 1.4)]
    return sc.doc(t0, t1, "Benjamin Netanyahu · the Knesset, 10 December 2026", rows, w=1240, y=300, quote=True,
                  foot="Source: Times of Israel, 10 December 2026", bg="knesset_hall")


# ---------------------------------------------------------------------------- 1. cold open
def n01(sc):
    l, e, end = sc.l, sc.e, sc.end
    sc.vote(0, end(1), "17 May 1999 · the vote for prime minister", ("Ehud Barak", 56.08, "c"), ("Benjamin Netanyahu", 43.92, "a"), dec=2, suf="%",
            foot="A margin of more than 12 points")
    sc.doc(l(2), end(2), "Election night · 17 May 1999", [("First results come in", l(2) + 0.1, None),
                                                          ("[[28 minutes later]]: he concedes", l(2) + 0.6, l(2) + 1.0),
                                                          ("He steps down as Likud leader", l(2) + 1.6, None)], w=1100, foot="Source: JTA, 27 May 1999")
    sc.photo(l(3), end(3), "knesset_hall", who="The Knesset · Jerusalem", focus="50% 60%",
             extra=over_text(sc, l(3) + 0.3, "Days later: he is leaving parliament.", 68, y=300, sub="May 1999"), dim="left")
    sc.photo(l(4), end(4), "bibi_2009_door", date="18 May 2009", who="Prime Minister Netanyahu · the White House", focus="50% 30%",
             extra=over_text(sc, l(4) + 0.4, "Ten years later: prime minister again.", 62, y=260), dim="left")
    sc.vote(l(5), end(5), "10 December 2026 · the Knesset votes on a new government", ("For", 58, "c"), ("Against", 50, "a"),
            foot="He is out of power for the third time")
    quote_2026(sc, l(6), sc.dur)


# ---------------------------------------------------------------------------- 2. three exits
def n02(sc):
    l, e, end = sc.l, sc.e, sc.end
    sc.photo(0, end(1), "knesset_hall", who="The Knesset · Jerusalem", focus="50% 55%", dim="left",
             extra=over_text(sc, l(1) + 0.4, "How you lose power in Israel. And how you get it back.", 64, y=300))
    d = e(2) - l(2)
    cues = [l(2) + d * 0.42, l(2) + d * 0.64, l(2) + d * 0.86]
    sc.spine(l(2), end(2), ("on", "on", "on"), ("EXIT", "EXIT", "EXIT"), head="Three exits", cue=cues)
    d = e(3) - l(3)
    sc.spine(l(3), sc.dur, ("lit", "lit", "lit"), ("BACK 2009", "BACK 2022", "?"), head="Three reasons. Two doors back.",
             cue=[l(3) + d * 0.55, l(3) + d * 0.72, l(3) + d * 0.9])


# ---------------------------------------------------------------------------- 3. before politics
def n03(sc):
    l, e, end = sc.l, sc.e, sc.end
    sc.doc(0, end(1), "Benjamin Netanyahu", [("Born [[21 October 1949]]", l(1) + 0.4, l(1) + 2.2), ("Tel Aviv", l(1) + 2.6, None)], w=1100, y=300, quote=True)
    sc.photo(l(2), end(2), "sabena_2", date="9 May 1972", who="Sayeret Matkal soldiers · Lod airport", focus="50% 45%")
    mid = l(3) + (e(3) - l(3)) * 0.55
    sc.photo(l(3), mid, "sabena_1", date="9 May 1972", who="Sabena Flight 571, hijacked · Lod", focus="50% 30%")
    sc.photo(mid, end(4), "barak_cos", who="Ehud Barak · later chief of staff", focus="50% 25%",
             extra=over_text(sc, mid + 0.2, "His commander that day: Ehud Barak.", 64, y=320) +
             sc.block(sc.label("REMEMBER THE NAME", 0, 0, 34, "mono a", 900), l(4) + 0.05, 116, 560), dim="left")
    rows = [("1976 · Older brother Yoni killed leading the rescue at Entebbe", l(5) + 0.2, None),
            ("1984 to 1988 · Ambassador to the [[United Nations]]", l(6) + 0.2, l(6) + 1.6),
            ("1993 · Leader of the [[Likud]] party", l(7) + 0.2, l(7) + 1.4)]
    sc.doc(l(5), sc.dur, "Before politics", rows, w=1500, y=230, size=44, bg="sabena_2")


# ---------------------------------------------------------------------------- 4. 1996
def ballots(sc, t0, t1):
    ex = '<div class="fill"></div>'
    for k, (txt, t) in enumerate((("PARTY", t0 + 0.6), ("PRIME MINISTER", t0 + 2.2))):
        bid = sc.uid("v")
        x = 330 + k * 700
        sc.js.append(f'tl.fromTo("#{bid}",{{opacity:0,y:40,rotation:{-3 + 6 * k}}},{{opacity:1,y:0,rotation:{-1.5 + 3 * k},duration:0.6,ease:"expo.out"}},{t:.3f});')
        ex += (f'<div id="{bid}" class="paper" style="left:{x}px;top:250px;width:560px;height:520px;padding:50px">'
               f'<div class="ph">Ballot {k + 1} · 29 May 1996</div><div class="pl q" style="font-size:64px;margin-top:80px">{txt}</div></div>')
    ex += sc.block(sc.label("TWO BALLOTS PER VOTER", 0, 0, 34, "mono a", 1600, "center"), t0 + 0.1, 160, 150)
    return sc.clip(t0, t1, ex)


def n04(sc):
    l, e, end = sc.l, sc.e, sc.end
    rows = [("4 November 1995 · Prime Minister Yitzhak Rabin is assassinated", l(1) + 0.2, None),
            ("29 May 1996 · Israel votes", l(1) + 2.6, None),
            ("For the first time, the prime minister is [[elected directly]]", l(1) + 6.0, l(1) + 7.6),
            ("On a separate ballot", l(1) + 9.6, None)]
    sc.doc(0, end(1), "Israel · 1995 to 1996", rows, w=1360, y=230, size=44, bg="bibi_1996_cabinet")
    ballots(sc, l(2), end(2))
    ex = ""
    for k, (slug, name, date, foc) in enumerate((("bibi_1996_lunch", "Benjamin Netanyahu", "photo: 1 October 1996", "50% 30%"),
                                                 ("peres_2009_oval", "Shimon Peres", "photo: 5 May 2009", "40% 40%"))):
        x = 200 + k * 800
        ex += sc.block(f'<div class="inset" style="position:absolute;left:0;top:0;width:720px;height:540px"><img src="assets/img/{slug}_g.jpg" alt="" style="object-position:{foc}"></div>'
                       + sc.label(name, 0, 566, 38, "mono " + ("a" if k == 0 else "c"), 720)
                       + sc.label(date, 0, 618, 22, "mono dim", 720), l(3) + 0.1 + 0.3 * k, x, 190)
    ex += '<div class="cred">U.S. National Archives · Public domain</div>'
    sc.clip(l(3), end(3), '<div class="fill"></div>' + ex)
    sc.doc(l(4), end(4), "Election night · 29 to 30 May 1996", [("First exit polls: [[Peres ahead]]", l(4) + 0.3, l(4) + 1.4),
                                                                 ("By morning, the count: [[Netanyahu ahead]]", l(4) + 3.3, l(4) + 4.2)], w=1200, y=300,
           foot="Source: JTA, May 1996")
    mid = l(5) + 3.9
    big(sc, l(5), mid, 29457, "votes", "The margin · 29 May 1996", col="a", dur=1.6)
    sc.vote(mid, end(5), "The vote for prime minister · 29 May 1996", ("Netanyahu", 50.50, "a"), ("Peres", 49.50, "c"), dec=2, suf="%",
            foot="1,501,023 to 1,471,566")
    sc.bars(l(6), end(6), "The same election · Knesset seats", [("Labor (Peres)", 34, CYAN), ("Likud-Gesher-Tzomet", 32, AMBER)], vmax=40,
            foot="The losing candidate's party wins more seats", step=0.9)
    sc.photo(l(7), end(7), "bibi_1996_cabinet", date="18 June 1996", who="The new government takes office · the Knesset", focus="50% 40%",
             extra=sc.block(sc.label("AGE 46 · ISRAEL'S YOUNGEST PRIME MINISTER", 0, 0, 32, "mono a", 1400), l(7) + 0.6, 116, 820))
    sc.bars(l(8), sc.dur, "His coalition · June 1996", [("Coalition", 66, AMBER), ("Everyone else", 54, GREY)], vmax=75,
            line=(61, "61 = majority"), step=0.5)


# ---------------------------------------------------------------------------- 5. exit one
def n05(sc):
    l, e, end = sc.l, sc.e, sc.end
    sc.photo(0, end(1), "clinton_bibi_1996", date="1 October 1996", who="Prime Minister Netanyahu at the White House", focus="60% 40%")
    sc.photo(l(2), end(2), "barak_portrait_1999", date="1999", who="Ehud Barak", focus="50% 25%")
    sc.vote(l(3), end(3), "17 May 1999 · the vote for prime minister", ("Barak", 56.08, "c"), ("Netanyahu", 43.92, "a"), dec=2, suf="%",
            foot="1,791,020 to 1,402,474")
    sc.bars(l(4), end(5), "17 May 1999 · Knesset seats", [("One Israel (Barak)", 26, CYAN), ("Likud", 19, AMBER)], vmax=32, step=l(5) - l(4))
    big(sc, l(6), end(6), 28, "minutes", "From the first results to his concession · Then he quits as Likud leader", col="a", dur=1.0)
    sc.spine(l(7), end(7), ("on", "dark", "dark"), ("EXIT", "", ""), head="Days later: he is leaving the Knesset", cue=[l(7) + 0.4, 0, 0])
    sc.doc(l(8), end(8), "Benjamin Netanyahu · May 1999", [("\u201cI'm leaving the Knesset, but [[under no circumstances am I retiring]] from the battle over the future of my country.\u201d", l(8) + 0.2, l(8) + 3.0)],
           w=1400, y=230, quote=True, foot="Source: JTA, 27 May 1999 (as reported at the time)")
    sc.photo(l(9), sc.dur, "barak_clinton_1999", date="2 November 1999", who="Prime Minister Ehud Barak with President Clinton", focus="50% 30%",
             extra=sc.block(sc.label("6 JULY 1999 · NETANYAHU'S TERM ENDS", 0, 0, 34, "mono a", 1400), l(9) + 0.3, 116, 820))


# ---------------------------------------------------------------------------- 6. the way back
def n06(sc):
    l, e, end = sc.l, sc.e, sc.end
    big(sc, 0, end(1), 3, "years with no public office", "July 1999 to November 2002", col="a", suf="+", dur=0.9)
    sc.photo(l(2), end(2), "sharon_2001", date="19 March 2001", who="Prime Minister Ariel Sharon at the Pentagon", focus="30% 30%")
    sc.doc(l(3), end(3), "In Sharon's government", [("[[2002]] · Foreign minister", l(3) + 0.4, l(3) + 0.8), ("[[2003]] · Finance minister", l(3) + 3.0, l(3) + 3.4)],
           w=1100, y=300, bg="sharon_2002")
    sc.doc(l(4), end(4), "August 2005", [("Netanyahu resigns from the government", l(4) + 0.4, None),
                                         ("[[In protest against the withdrawal from Gaza]]", l(4) + 2.6, l(4) + 3.4)], w=1400, y=300, bg="sharon_bush_2005")
    sc.photo(l(5), end(5), "sharon_bush_2005", date="11 April 2005", who="Prime Minister Sharon with President Bush", focus="50% 40%",
             extra=over_text(sc, l(5) + 0.4, "Sharon leaves Likud. A new party: Kadima.", 60, y=260, sub="November 2005"), dim="left")
    sc.doc(l(6), end(6), "December 2005 · Likud leadership vote", [("[[Netanyahu wins]]", l(6) + 1.2, l(6) + 1.8)], w=1000, y=340, quote=True, bg="sharon_bush_2005")
    t = l(7)
    sc.bars(t, end(8), "The 2006 election · Knesset seats", [("Kadima", 29, CYAN), ("Labor", 19, GREY), ("Likud", 12, AMBER)], vmax=34,
            foot="Likud comes third", step=(l(8) + 1.0 - t) / 2.2)
    sc.doc(l(9), end(9), "2006 to 2009", [("[[Leader of the opposition]]", l(9) + 0.2, l(9) + 0.7)], w=1000, y=340, quote=True, bg="knesset_hall")
    if HAVE("bennett"):
        sc.photo(l(10), sc.dur, "bennett", date=None, who="Naftali Bennett", focus="50% 25%",
                 extra=over_text(sc, l(10) + 0.4, "His chief of staff, 2006 to 2008: Naftali Bennett.", 58, y=300), dim="left")
    else:
        sc.doc(l(10), sc.dur, "Chief of staff to the opposition leader · 2006 to 2008", [("A young high-tech entrepreneur", l(10) + 0.4, None),
                                                                                         ("[[Naftali Bennett]]", l(10) + 4.6, l(10) + 5.0)], w=1300, y=300)


# ---------------------------------------------------------------------------- 7. 2009
def n07(sc):
    l, e, end = sc.l, sc.e, sc.end
    sc.bars(0, end(2), "10 February 2009 · Knesset seats", [("Kadima (Livni)", 28, CYAN), ("Likud", 27, AMBER)], vmax=34,
            foot="By seats, he has lost again", step=2.6)
    sc.doc(l(3), end(3), "Since 2001", [("Direct vote for prime minister: [[abolished]]", l(3) + 2.4, l(3) + 3.2),
                                        ("The prime minister comes out of the Knesset again", l(3) + 5.0, None)], w=1300, y=300, bg="knesset_hall")
    sc.doc(l(4), end(4), "How a government is formed", [("The president gives the mandate to the member with [[the best chance to build a majority]]", l(4) + 0.3, l(4) + 3.0),
                                                        ("Not automatically to the biggest party", l(4) + 6.6, None)],
           w=1400, y=260, foot="Basic Law: The Government", bg="knesset_hall")
    sc.photo(l(5), end(5), "peres_2009_oval", date="5 May 2009", who="President Shimon Peres · the White House", focus="45% 45%",
             extra=over_text(sc, l(5) + 0.3, "The mandate goes to Netanyahu.", 64, y=320, sub="20 February 2009"), dim="left")
    sc.vote(l(6), end(6), "The same man · 29 May 1996", ("Netanyahu", 50.50, "a"), ("Peres", 49.50, "c"), dec=2, suf="%")
    sc.photo(l(7), end(7), "barak_portrait_1999", date="1999", who="Ehud Barak", focus="50% 25%",
             extra=over_text(sc, l(7) + 0.4, "The man who beat him in 1999: his defense minister.", 58, y=300), dim="left")
    sc.vote(l(8), sc.dur, "31 March 2009 · the Knesset votes on his government", ("For", 69, "a"), ("Against", 45, "g"),
            foot="Prime minister again")


# ---------------------------------------------------------------------------- 8. twelve years
def n08(sc):
    l, e, end = sc.l, sc.e, sc.end
    big(sc, 0, end(1), 12, "years in a row", "2009 to 2021", col="a")
    ex = "".join(sc.block(sc.label(w, 0, 0, 44, "mono n", 500), l(2) + 1.2 + 0.8 * k, 116, 300 + 70 * k) for k, w in enumerate(("Obama", "Trump", "Biden")))
    sc.photo(l(2), end(2), "obama_bibi_2013", date="20 March 2013", who="With President Obama · Jerusalem", focus="50% 30%", extra=ex, dim="left")
    sc.photo(l(3), end(3), "peres_bibi_2013", date="20 March 2013", who="With President Peres and President Obama", focus="50% 30%",
             extra=sc.block(sc.label("ELECTIONS WON · 2013 · 2015", 0, 0, 34, "mono a", 900), l(3) + 0.6, 116, 820))
    sc.photo(l(4), end(4), "truman_bengurion_1951", date="8 May 1951", who="David Ben-Gurion with President Truman", focus="50% 40%",
             extra=sc.block(sc.label("JULY 2019 · NETANYAHU PASSES HIM", 0, 0, 34, "mono a", 1100), l(4) + 2.0, 116, 820))
    rows = [(m, l(5) + 0.4 + 0.6 * k, None) for k, m in enumerate(("April 2019", "September 2019", "March 2020", "March 2021"))]
    sc.doc(l(5), end(5), "Four elections in two years", rows, w=900, y=220, size=48)
    rows = [("Indicted, 2019: [[fraud]], [[breach of trust]], [[bribery]]", l(6) + 0.3, l(6) + 2.6),
            ("Trial opens: 2020", l(6) + 6.4, None),
            ("[[He denies the charges]]", l(6) + 9.2, l(6) + 9.6)]
    sc.doc(l(6), end(6), "Three cases", rows, w=1300, y=260, size=44)
    if HAVE("gantz"):
        sc.photo(l(7), end(7), "gantz", who="Benny Gantz", focus="50% 25%", dim="left",
                 extra=over_text(sc, l(7) + 0.4, "2020: a unity government. It lasts less than a year.", 58, y=300))
    else:
        sc.doc(l(7), end(7), "2020 · Unity government", [("Netanyahu and his rival [[Benny Gantz]]", l(7) + 0.4, l(7) + 1.8), ("It lasts less than a year", l(7) + 4.4, None)], w=1200, y=300)
    sc.spine(l(8), sc.dur, ("lit", "blink", "dark"), ("", "", ""), head="2021 · the fourth vote", cue=[0, l(8) + 1.0, 0])


# ---------------------------------------------------------------------------- 9. exit two
def n09(sc):
    l, e, end = sc.l, sc.e, sc.end
    sc.vote(0, end(1), "13 June 2021 · the Knesset votes on a new government", ("For", 60, "c"), ("Against", 59, "a"),
            foot="Led by Naftali Bennett and Yair Lapid")
    if HAVE("bennett"):
        sc.photo(l(2), end(2), "bennett", who="Prime Minister Naftali Bennett", focus="50% 25%", dim="left",
                 extra=over_text(sc, l(2) + 0.4, "Once Netanyahu's own chief of staff.", 62, y=320))
    else:
        sc.doc(l(2), end(2), "Prime Minister Naftali Bennett", [("2006 to 2008: [[Netanyahu's chief of staff]]", l(2) + 1.6, l(2) + 3.0)], w=1200, y=320)
    sc.doc(l(3), end(3), "The new coalition · June 2021", [("[[Eight parties]], from right to left", l(3) + 0.4, l(3) + 0.8),
                                                         ("For the first time: an independent Arab party, [[Ra'am]]", l(3) + 3.6, l(3) + 6.6)], w=1350, y=300, bg="knesset_hall")
    sc.spine(l(4), end(4), ("lit", "on", "dark"), ("", "EXIT", ""), head="13 June 2021 · one vote", cue=[0, l(4) + 0.5, 0])
    rows = [("\u201c...with our backs straight...\u201d", l(5) + 3.4, None),
            ("\u201c...until [[we topple this dangerous government.]]\u201d", l(5) + 5.6, l(5) + 6.8)]
    sc.doc(l(5), end(5), "Benjamin Netanyahu · the Knesset, 13 June 2021", rows, w=1400, y=250, quote=True, foot="Source: AP, 13 June 2021")
    rows = [("20 June 2022 · The coalition announces it is breaking up", l(6) + 0.6, None),
            ("30 June 2022 · The Knesset [[votes to dissolve itself]]", l(6) + 2.6, l(6) + 5.4),
            ("Yair Lapid: [[caretaker prime minister]]", l(6) + 7.6, l(6) + 9.4)]
    sc.doc(l(6), end(6), "About a year later", rows, w=1400, y=240, size=44, bg="knesset_hall")
    sc.spine(l(7), end(7), ("lit", "lit", "dark"), ("", "", ""), head="1 November 2022 · Israel votes again")
    sc.vote(l(8), sc.dur, "29 December 2022 · the Knesset votes on his government", ("For", 63, "a"), ("Against", 54, "g"),
            foot="Back. His sixth government")


# ---------------------------------------------------------------------------- 10. exit three
def n10(sc):
    l, e, end = sc.l, sc.e, sc.end
    sc.spine(0, end(1), ("lit", "lit", "blink"), ("", "", ""), head="27 October 2026 · election day", cue=[0, 0, l(1) + 0.8])
    d = e(2) - l(2)
    sc.bars(l(2), end(2), "27 October 2026 · Knesset seats", [("Likud", 27, AMBER), ("Netanyahu's bloc", 53, AMBER), ("Eisenkot's bloc", 48, CYAN)], vmax=76,
            line=(61, "61 = majority"), step=d * 0.3)
    sc.vote(l(3), end(3), "Likud seats", ("2009 · prime minister", 27, "a"), ("2026 · not enough", 27, "a"), foot="Same number. Different result")
    big(sc, l(4), end(4), 61, "seats needed", "No side has them · About six weeks of talks", col="n", dur=0.9)
    sc.vote(l(5), end(5), "10 December 2026 · the Knesset votes on Eisenkot's government", ("For", 58, "c"), ("Against", 50, "a"), foot="11 abstain")
    sc.photo(l(6), end(6), "eisenkot_cos", date="16 August 2016", who="IDF Chief of Staff Gadi Eisenkot, 2015 to 2019", focus="50% 30%")
    sc.vote(l(7), end(7), "A minority government", ("For the government", 58, "c"), ("Needed for a majority", 61, "n"))
    sc.photo(l(8), end(8), "knesset_hall", who="The Knesset · Jerusalem", focus="50% 60%", dim="left",
             extra=over_text(sc, l(8) + 0.3, "He leaves the chamber before the oath.", 64, y=300, sub="10 December 2026"))
    sc.spine(l(9), end(9), ("lit", "lit", "on"), ("", "", "EXIT"), head="Leader of Likud · leader of the opposition", cue=[0, 0, l(9) + 0.4])
    sc.doc(l(10), end(10), "The trial · opened 2020", [("Now in its [[seventh year]]", l(10) + 0.4, l(10) + 1.6), ("[[He denies the charges]]", l(10) + 3.4, l(10) + 3.8)],
           w=1100, y=320)
    quote_2026(sc, l(11), sc.dur)


# ---------------------------------------------------------------------------- 11. the pattern
def n11(sc):
    l, e, end = sc.l, sc.e, sc.end
    sc.spine(0, end(5), ("on", "on", "on"), ("DIRECT VOTE", "ONE VOTE", "FIRST, STILL OUT"), head="Three exits",
             cue=[l(3) + 0.3, l(4) + 0.3, l(5) + 0.3])
    sc.spine(l(6), end(6), ("lit", "lit", "lit"), ("BACK 2009", "BACK 2022", ""), head="Two returns", cue=[l(6) + 1.3, l(6) + 4.2, 0])
    big(sc, l(7), end(7), 19, "years in office", "Three periods · longer than any prime minister in Israel's history", col="a", head="About")
    sc.spine(l(8), end(8), ("lit", "lit", "blink"), ("BACK", "BACK", "?"), head="A third time?", cue=[l(8) + 0.2, l(8) + 0.4, l(8) + 3.6])
    sc.photo(l(9), sc.dur, "eisenkot_portrait", date="7 June 2026", who="Gadi Eisenkot", focus="50% 30%", dim="left",
             extra=over_text(sc, l(9) + 0.4, "Israel's third former army chief to lead the country.", 58, y=300, sub="Watch next"))


# ---------------------------------------------------------------------------- 12. end screen
def n12(sc):
    l = sc.l
    ex = '<div class="fill"></div>'
    ex += sc.block(sc.label("ERA MIRROR", 0, 0, 30, "mono a", 1600, "center"), 0.2, 160, 120)
    ex += sc.words("Subscribe to Era\u00a0Mirror.", l(1), l(1) + 0.9, 160, 190, 1600, 76, cls="serif n", align="center")
    pid = sc.uid("pill")
    sc.js.append(f'tl.fromTo("#{pid}",{{opacity:0,scale:0.9}},{{opacity:1,scale:1,duration:0.5,ease:"expo.out"}},{l(1) + 0.9:.3f});')
    ex += (f'<div id="{pid}" style="position:absolute;left:810px;top:320px;width:300px;height:76px;border-radius:38px;background:{AMBER};'
           f'color:#14110b;font-family:IBM Plex Mono,monospace;font-weight:700;font-size:30px;letter-spacing:.12em;text-align:center;line-height:76px">SUBSCRIBE</div>')
    for k in range(2):   # the two end-screen slots stay clean for YouTube's own elements
        ex += f'<div style="position:absolute;left:{250 + k * 780}px;top:470px;width:640px;height:360px;border:2px solid rgba(243,239,230,.18)"></div>'
    sc.clip(0, sc.dur, ex)


import json as _json
from pathlib import Path as _P
_S = _json.load(open(_P(__file__).resolve().parent.parent / "script/script.json"))
SCENES = {s["id"]: ("a", globals()[s["id"]]) for s in _S["scenes"]}


def _fx(sc_id):
    """Sound: a low thud on each exit (the score changes key there), soft paper on documents. No whooshes."""
    def f(sc):
        out = []
        if sc_id == "n05":
            out += [("thud", sc.l(3) + 0.3), ("thud", sc.l(7) + 0.4)]
        if sc_id == "n09":
            out += [("thud", sc.l(1) + 0.3), ("thud", sc.l(4) + 0.5)]
        if sc_id == "n10":
            out += [("thud", sc.l(5) + 0.3), ("thud", sc.l(9) + 0.4)]
        if sc_id == "n01":
            out += [("thud", 0.35), ("thud", sc.l(5) + 0.35)]
        return out
    return f


SFX = {sid: _fx(sid) for sid in SCENES}
