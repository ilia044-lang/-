#!/usr/bin/env bash
# Final Short: two-pass x264 under 10 MB, audio two-pass loudnorm to -14 LUFS. Run from the project root.
set -e
cd "$(dirname "$0")/.."
M=$(ffmpeg -hide_banner -i build/mix.wav -af loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json -f null - 2>&1 | python3 -c "import sys,json;t=sys.stdin.read();d=json.loads(t[t.rfind('{'):]);print(f\"measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}\")")
LOG=$(mktemp -d)/p
ffmpeg -v error -y -i out/lumiere_video.mp4 -c:v libx264 -preset slow -b:v 1060k -pass 1 -passlogfile "$LOG" -an -f null -
ffmpeg -v error -y -i out/lumiere_video.mp4 -i build/mix.wav -c:v libx264 -preset slow -b:v 1060k -pass 2 -passlogfile "$LOG" -pix_fmt yuv420p \
  -af "loudnorm=I=-14:TP=-1.5:LRA=9:$M:linear=true,aresample=48000" -c:a aac -b:a 128k -movflags +faststart -shortest out/lumiere_short.mp4
ls -la out/lumiere_short.mp4
