"""Assemble dl.py from the Market Mind template + this project's content/scenes."""
import os
H_ = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(H_, "..")
s = open(os.path.join(H_, "dl_scenes_v1.py")).read()
s = s[:s.index("A = {")] + open(os.path.join(H_, "cfg_block.py")).read() + s[s.index("for _k, _c in A.items()"):]
s = s[:s.index("def spark(c, w, h):")] + open(os.path.join(H_, "dl_scenes_tail.py")).read()
for a, b in [('outline=RED if v < c["last"] else GREEN, width=4)', 'outline=RED if v < c["last"] else HONEY, width=4)'),
             ("if sc == 2:                                       # extend", "if sc == 3:                                       # extend"),
             ("yy - 52 if sc != 5 else yy + 18", "yy - 52 if sc != 6 else yy + 18"),
             ("Y(b1) - 54 if sc != 1 else Y(b1) - 54", "Y(b1) - 54")]:
    assert a in s, a; s = s.replace(a, b)
open(os.path.join(H_, "dl_scenes.py"), "w").write(s)
head = open(os.path.join(B, "sbase_head.py")).read(); i = head.index('"""', 3) + 3
head = '"""Market Mind Short (1080x1920): 6 lines to watch (rates + SPY, QQQ, BTC, WTI, gold).\nUsage: python3 dl.py voice | preview <t> out.png | render | audio | cover | report\nData: Yahoo Finance daily OHLC (refresh.py -> hist_dl.json). Levels are daily swing points read from that file."""' + head[i:]
src = "\n".join([head, open(os.path.join(H_, "dl_content.py")).read(), open(os.path.join(B, "sbase_mid.py")).read(), s, open(os.path.join(B, "sbase_tail.py")).read()])
src = src.replace('if __name__ == "__main__":', 'TRS = {1: (tr_bar, 0.6), 2: (tr_push, 0.5), 3: (tr_bar, 0.6), 4: (tr_push, 0.5), 5: (tr_bar, 0.6), 6: (tr_push, 0.5), 7: (tr_bar, 0.6), 8: (tr_push, 0.4)}\nif __name__ == "__main__":\n    if sys.argv[1] == "report": report(); sys.exit()')
open(os.path.join(H_, "dl.py"), "w").write(src); print("built")
