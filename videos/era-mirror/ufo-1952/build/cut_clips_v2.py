#!/usr/bin/env python3
"""Cut archive clips listed in build/clips_v2.tsv (name, film key, start s, dur s, credit) from the sources in research/raw/ia
(film key -> file via research/raw/ia/dl.tsv; F1 = National Archives 111-LC-30875). Writes hf_v2/assets/vid/<name>.mp4, silent, native speed.
Usage: cut_clips_v2.py [names...]  (rows whose source film is not on disk are skipped)."""
import subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
IA = ROOT / "research/raw/ia"; OUT = ROOT / "hf_v2/assets/vid"; OUT.mkdir(parents=True, exist_ok=True)
SRC = {l.split("\t")[0]: IA / l.rstrip("\n").split("\t")[2] for l in open(IA / "dl.tsv") if l.strip()}
SRC["F1"] = IA / "111-LC-30875.mp4"
for line in open(ROOT / "build/clips_v2.tsv"):
    name, key, ss, dur, _ = line.rstrip("\n").split("\t")
    if sys.argv[1:] and name not in sys.argv[1:]: continue
    src = SRC.get(key)
    if not src or not src.exists(): print("skip (no source)", name, key); continue
    out = OUT / f"{name}.mp4"
    if out.exists() and "--force" not in sys.argv: continue
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", ss, "-i", str(src), "-t", dur, "-an",
                    "-vf", "scale=-2:1080:flags=lanczos,fps=30,format=yuv420p", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-g", "15", str(out)], check=True)
    print("cut", name, key, ss, dur)
