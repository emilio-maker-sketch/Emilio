#!/bin/bash
# Render the 3D film in per-chapter chunks (1080p30). Usage: tools/render3d.sh [chunk ...]  (default: all 0..12)
cd "$(dirname "$0")/.." || exit 1
export CHROME_PATH=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome
R=../../.claude/skills/cinematic-3d-video/scripts/render.mjs
CH=${*:-$(seq 0 12)}
for i in $CH; do
  read -r A B < <(python3 -c "
import json; d=json.load(open('build/timeline3d.json')); c=d['chapters']
s=[0.0]+[c[k-1]['t0']+c[k-1]['dur'] for k in range(1,len(c))]+[d['total']]
print(s[$i], s[$i+1])")
  out=build/r3d/c$(printf %02d "$i").mp4
  echo "chunk $i  $A..$B -> $out  $(date +%T)"
  node $R world/index.html --start "$A" --end "$B" --out "$out.tmp.mp4" --width 1920 --height 1080 --fps 30 --workers 4 --crf 21 --preset medium > "build/r3d/c$i.log" 2>&1 && mv "$out.tmp.mp4" "$out" || echo "FAILED chunk $i"
done
echo ALLDONE $(date +%T)
