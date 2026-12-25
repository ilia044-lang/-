#!/usr/bin/env python3
"""Join the v2 picture segments in timeline order and add the unchanged v1 final mix.
Outputs (to <out_dir>):
  bubbles_cash_test_v2_upload.mp4  x264 CRF 21 slow + AAC 320k (for the YouTube upload)
  bubbles_cash_test_v2_web.mp4     two-pass x264 under 100 MB + AAC 192k (for the repo)
Usage: assemble_v2.py <seg_dir> <out_dir>"""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEG, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
MIX = ROOT / "hf/assets/audio/mix.wav"
FPS, TOTAL_F = 30, 28642
TOTAL = json.load(open(ROOT / "build/timeline.json"))["total"]


def run(c):
    r = subprocess.run(c, capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr[-2000:])
    return r


def frames(p):
    return int(run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries",
                    "stream=nb_read_packets", "-of", "csv=p=0", str(p)]).stdout.strip())


segs = json.load(open(SEG / "segments.json"))
parts = []
for s in segs:
    p = SEG / f"s{int(s['i']):03d}.mp4"; n = frames(p)
    assert n == int(s["f1"]) - int(s["f0"]), (p, n)
    parts.append(p)
lst = OUT / "_parts.txt"; lst.write_text("".join(f"file '{p}'\n" for p in parts))
pic = OUT / "_picture_v2.mp4"
run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(pic)])
assert frames(pic) == TOTAL_F, frames(pic)

up = OUT / "bubbles_cash_test_v2_upload.mp4"
run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(pic), "-i", str(MIX), "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
     "-preset", "slow", "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "320k", "-t", f"{TOTAL:.3f}",
     "-movflags", "+faststart", str(up)])

abr = 192_000
vbr = int(97 * 8 * 1000 * 1000 / TOTAL - abr - 20_000)
web = OUT / "bubbles_cash_test_v2_web.mp4"; pl = OUT / "_x264"
base = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(pic), "-c:v", "libx264", "-preset", "slow", "-tune", "film",
        "-b:v", str(vbr), "-maxrate", str(int(vbr * 1.8)), "-bufsize", str(int(vbr * 2)), "-pix_fmt", "yuv420p",
        "-passlogfile", str(pl), "-t", f"{TOTAL:.3f}"]
run(base + ["-pass", "1", "-an", "-f", "null", "/dev/null"])
v = OUT / "_web_v.mp4"; run(base + ["-pass", "2", "-an", str(v)])
run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(v), "-i", str(MIX), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
     "-c:a", "aac", "-b:a", "192k", "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", str(web)])
for p in [lst, v]: p.unlink()
for p in OUT.glob("_x264*"): p.unlink()
print(json.dumps({"frames": TOTAL_F, "total": TOTAL, "web_video_kbps": vbr // 1000,
                  "upload_mb": round(up.stat().st_size / 1e6, 1), "web_mb": round(web.stat().st_size / 1e6, 1)}))
