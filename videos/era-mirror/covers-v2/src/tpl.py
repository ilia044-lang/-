import sys, json, subprocess, os
"""tpl.py out.jpg bg.jpg '[["TEXT", top, size, "#hex"], ...]' [bg css filter] [band top] [band height] [bg object-position]"""
out, bg, lines = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
filt = sys.argv[4] if len(sys.argv) > 4 else "sepia(.12) contrast(1.06)"
bt = int(sys.argv[5]) if len(sys.argv) > 5 else 180; bh = int(sys.argv[6]) if len(sys.argv) > 6 else 700
pos = sys.argv[7] if len(sys.argv) > 7 else "50% 50%"
t = "".join(f'<div class="t" style="top:{tp}px;font-size:{sz}px;color:{c}">{tx}</div>' for tx, tp, sz, c in lines)
html = f"""<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&display=block" rel="stylesheet">
<style>*{{margin:0;padding:0}}body{{width:1080px;height:1920px;position:relative;overflow:hidden;background:#0a0b0e}}
img{{position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover;object-position:{pos};filter:{filt}}}
.b{{position:absolute;left:0;top:{bt}px;width:1080px;height:{bh}px;background:linear-gradient(180deg,rgba(10,11,14,.9) 0%,rgba(10,11,14,.82) 70%,rgba(10,11,14,0) 100%)}}
.top{{position:absolute;left:0;top:0;width:1080px;height:{bt}px;background:rgba(10,11,14,.9)}}
.t{{position:absolute;left:56px;font-family:'Bebas Neue',sans-serif;line-height:.9;text-shadow:0 6px 28px rgba(0,0,0,.95)}}</style></head>
<body><img src="{os.path.abspath(bg)}"><div class="top"></div><div class="b"></div>{t}</body></html>"""
h = os.path.abspath(out + ".html"); open(h, "w").write(html)
subprocess.run(["node", "src/shot.js", h, os.path.abspath(out)], check=True); os.remove(h)
