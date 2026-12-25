import sys; sys.argv = ["x"]
sys.path.insert(0, "/tmp/claude-0/s/007244205771/scratchpad/mw26")
import render_mw as R
from multiprocessing import Pool
ks = sorted(range(25, len(R.SCENES)), key=lambda k: -(R.CUTS[k + 1] - R.CUTS[k]))
if __name__ == "__main__":
    with Pool(4) as p:
        for r in p.imap_unordered(R.render_scene, ks): print(r, flush=True)
