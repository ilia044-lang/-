"""Assemble santa.py from the Market Mind Short engine parts + this project's content/scenes."""
import os
H_ = os.path.dirname(os.path.abspath(__file__)); r = lambda n: open(os.path.join(H_, n)).read()
head = r("g_head.py"); i = head.index('"""', 3) + 3
head = '"""Market Mind Short (1080x1920): If the US strikes Iran this weekend: how Monday could open (scenario + history).\nUsage: python3 mo.py report | voice | preview <t> out.png | render | audio | cover\nData: Yahoo Finance daily closes (hist.json): ^GSPC, CL=F (re-dated UTC+8h), DX-Y.NYB, ^TNX, XLE, ITA, LMT, QQQ, EEM."""' + head[i:]
tail = r("g_tail.py")
for a, b in [('def chrome(im, t, j, sc):\n', 'def chrome(im, t, j, sc):\n    if sc == 0: return im\n'),
             ('small("DATA AS OF " + globals().get("ASOF", "DEC 11, 2026") + " CLOSE", 26)', 'small(ASOF_LINE, 26)'),
             ('tag = pill_img("MARKET MIND", HONEY, INK, size=30)', 'tag = pill_img("MARKET MIND", GOLD, INK, size=30)')]:
    assert a in tail, a; tail = tail.replace(a, b)
mid = r("g_mid.py").replace("speed=1.2,", "speed=1.25,").replace("GAP = 0.22;", "GAP = 0.18;").replace("trading-tiktok-video/trading-tiktok-video/skills", "trading-tiktok-video/skills")
src = "\n".join([head, r("mo_content.py"), mid, r("g_mid2.py"), r("mo_scenes.py"), tail])
open(os.path.join(H_, "mo.py"), "w").write(src); print("built")
