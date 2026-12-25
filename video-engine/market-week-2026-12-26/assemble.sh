#!/bin/bash
# concat cover + scenes + 20 s end screen, mux mix.wav, loudnorm -14 -> ${1:-market_week_dec26_2026.mp4}
set -e
cd "$(dirname "$0")"
(cd scenes && { echo cover.mp4; ls s[0-9]*.mp4 | sort; echo zz_endcard.mp4; } | sed "s/^/file '/; s/$/'/") > scenes/list.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i scenes/list.txt -i mix.wav -map 0:v -map 1:a -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 \
  -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -r 30 -movflags +faststart -c:a aac -b:a 192k -shortest ${1:-market_week_dec26_2026.mp4}
