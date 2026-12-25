#!/bin/bash
# Render chapters picture-only, one at a time: build/render_ch.sh c0 c1 ...
set -e
cd "$(dirname "$0")/.."
OUT=${CH_OUT:-/tmp/claude-0/s/299680304074/scratchpad/bub/ch}
mkdir -p "$OUT"
for c in "$@"; do
  python3 build/gen.py "$c" > /dev/null
  (cd hf && npx --yes hyperframes@0.9.34 render . -o "$OUT/$c.mp4" -q looks --quiet)
  python3 -c "import json;t={s['id']:s for s in json.load(open('build/timeline.json'))['scenes']};print('$c',t['$c']['start'],t['$c']['dur'])" > "$OUT/$c.json"
  echo "done $c"
done
