#!/usr/bin/env python3
"""Join the picture-only chapter renders frame-exactly on the timeline, add the final mix, and encode:
- master: x264 CRF 16 + PCM-equivalent AAC 320k (for archive / Shorts cutting)
- web: two-pass x264 sized under 100 MB, AAC 192k, faststart.
Usage: assemble.py <chapter_dir> <out_dir>"""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CH, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
TL = json.load(open(ROOT / "build/timeline.json"))
FPS = 30
MIX = ROOT / "hf/assets/audio/mix.wav"


def run(c):
    r = subprocess.run(c, capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr[-2000:])
    return r


def frames(p):
    return int(run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", str(p)]).stdout.strip())


parts, rep = [], []
for s in TL["scenes"]:
    a, b = round(s["start"] * FPS), round((s["start"] + s["dur"]) * FPS)
    need = b - a
    src = CH / f"{s['id']}.mp4"; have = frames(src)
    assert abs(have - need) <= 3, (s["id"], have, need)
    dst = OUT / f"_{s['id']}_exact.mp4"
    vf = f"trim=end_frame={need},tpad=stop_mode=clone:stop={max(0, need - have)},setpts=N/{FPS}/TB"
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-vf", vf, "-frames:v", str(need), "-r", str(FPS),
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", str(dst)])
    parts.append(dst); rep.append((s["id"], have, need))
lst = OUT / "_parts.txt"; lst.write_text("".join(f"file '{p}'\n" for p in parts))
pic = OUT / "_picture.mp4"
run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(pic)])
total = TL["total"]
master = OUT / "bubbles_cash_test_master.mp4"
run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(pic), "-i", str(MIX), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium",
     "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "320k", "-t", f"{total:.3f}", "-movflags", "+faststart", str(master)])
# web: target 92 MB
abr = 192_000
vbr = int(92 * 8 * 1024 * 1024 / total - abr)
web = OUT / "bubbles_cash_test_web.mp4"; pl = OUT / "_x264"
base = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(pic), "-c:v", "libx264", "-preset", "slow", "-b:v", str(vbr), "-maxrate", str(int(vbr * 1.8)),
        "-bufsize", str(int(vbr * 2)), "-pix_fmt", "yuv420p", "-passlogfile", str(pl), "-t", f"{total:.3f}"]
run(base + ["-pass", "1", "-an", "-f", "null", "/dev/null"])
v = OUT / "_web_v.mp4"; run(base + ["-pass", "2", "-an", str(v)])
run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(v), "-i", str(MIX), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
     "-t", f"{total:.3f}", "-movflags", "+faststart", str(web)])
for p in parts + [lst, pic, v]: p.unlink()
for p in OUT.glob("_x264*"): p.unlink()
print(json.dumps({"chapters": rep, "total": total, "video_kbps": vbr // 1000,
                  "master_mb": round(master.stat().st_size / 2**20, 1), "web_mb": round(web.stat().st_size / 2**20, 1)}))
