"""Assemble nv.py from the Market Mind template + this project's content/scenes."""
import os
H_ = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(H_, "..")
head = open(os.path.join(B, "sbase_head.py")).read(); i = head.index('"""', 3) + 3
head = '"""Market Mind Short (1080x1920): Friday Weekly Brief, Nvidia -50% from its record.\nUsage: python3 nv.py report | voice | preview <t> out.png | render | audio | cover\nData: Yahoo Finance daily OHLC (hist_nv.json). Filing quotes: Nvidia Form 10-Q filed Dec 9, 2026 (SEC EDGAR)."""' + head[i:]
tail = open(os.path.join(B, "sbase_tail.py")).read()
for a, b in [("pill = pill_img(SUB_PILL, HONEY, INK, size=54)", "pill = pill_img(SUB_PILL, GREEN, INK, size=54)")]:
    assert a in tail, a; tail = tail.replace(a, b)
tail = tail.replace('if __name__ == "__main__":', 'TRS = {1: (tr_push, 0.5), 2: (tr_bar, 0.6), 3: (tr_push, 0.5), 4: (tr_bar, 0.6), 5: (tr_push, 0.5), 6: (tr_bar, 0.6), 7: (tr_push, 0.4)}\nif __name__ == "__main__":\n    if sys.argv[1] == "report": report(); sys.exit()')
mid = open(os.path.join(B, "sbase_mid.py")).read(); a_ = "end = t - GAP + (0.12 if LINES[-1][2] is None else TAIL)"; assert a_ in mid
mid = mid.replace(a_, "end = t - GAP + (0.45 if LINES[-1][2] is None else TAIL)")   # subscribe window >= 2.2 s
src = "\n".join([head, open(os.path.join(H_, "nv_content.py")).read(), mid,
                 open(os.path.join(H_, "nv_scenes.py")).read(), tail])
open(os.path.join(H_, "nv.py"), "w").write(src); print("built")
