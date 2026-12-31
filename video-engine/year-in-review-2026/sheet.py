import sys, json, subprocess, os
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
tl = json.load(open("timeline.json")); C = json.load(open("cuts.json")) if os.path.exists("cuts.json") else None
st = json.loads(subprocess.run(["python3", "render_yr.py", "cuts"], capture_output=True, text=True).stdout.strip().splitlines()[-1])["starts"]
specs = [a.split(":") for a in sys.argv[2:]]  # scene:frac
def one(sp):
    k, f = int(sp[0]), float(sp[1]); g = st[k] + tl["lines"][k]["dur"] * f; out = f"/tmp/claude-0/s/007244205771/scratchpad/yir/pv/{k}_{f}.png"
    subprocess.run(["python3", "render_yr.py", "preview", str(g), out], capture_output=True); return out
os.makedirs("/tmp/claude-0/s/007244205771/scratchpad/yir/pv", exist_ok=True)
with ThreadPoolExecutor(4) as ex: outs = list(ex.map(one, specs))
cols = 2; ims = [Image.open(o).resize((960, 540)) if os.path.exists(o) else Image.new("RGB", (960, 540), "red") for o in outs]
sh = Image.new("RGB", (960 * cols, 540 * ((len(ims) + 1) // cols)))
for i, im in enumerate(ims): sh.paste(im, ((i % cols) * 960, (i // cols) * 540))
sh.save(sys.argv[1])
