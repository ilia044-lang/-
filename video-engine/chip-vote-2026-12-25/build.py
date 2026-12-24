"""Assemble chip.py from the Market Mind Short engine parts + this project's content/scenes."""
import os
H_ = os.path.dirname(os.path.abspath(__file__)); r = lambda n: open(os.path.join(H_, n)).read()
head = r("g_head.py"); i = head.index('"""', 3) + 3
head = '"""Market Mind Short (1080x1920): Weekly Brief Dec 25, 2026. The 331-0 chip export bill, chip stocks, Trump has not signed.\nUsage: python3 chip.py report | voice | preview <t> out.png | render | audio | cover\nData: Yahoo Finance daily closes (hist.json via fetch.py)."""' + head[i:]
tail = r("g_tail.py")
for a, b in [('def chrome(im, t, j, sc):\n', 'def chrome(im, t, j, sc):\n    if sc == 0: return im\n'),
             ('small("DATA AS OF " + globals().get("ASOF", "DEC 11, 2026") + " CLOSE", 26)', 'small(ASOF_LINE, 26)')]:
    assert a in tail, a; tail = tail.replace(a, b)
mid = r("g_mid.py").replace("speed=1.2,", "speed=1.25,").replace("GAP = 0.22;", "GAP = 0.18;")
src = "\n".join([head, r("chip_content.py"), mid, r("g_mid2.py"), r("chip_scenes.py"), tail])
open(os.path.join(H_, "chip.py"), "w").write(src); print("built")
