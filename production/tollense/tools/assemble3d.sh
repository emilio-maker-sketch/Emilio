#!/bin/bash
# Join the rendered chunks, check the frame count against the timeline, mux the mix, encode the delivery file.
cd "$(dirname "$0")/.." || exit 1
ls build/r3d/c??.mp4 | sort | sed "s#^build/r3d/#file '#; s#\$#'#" > build/r3d/list.txt
ffmpeg -v error -y -f concat -safe 0 -i build/r3d/list.txt -c copy build/r3d/video.mp4 || exit 1
FR=$(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 build/r3d/video.mp4)
EXP=$(python3 -c "import json;print(round(json.load(open('build/timeline3d.json'))['total']*30))")
echo "frames $FR expected $EXP"
mkdir -p ../../delivery/tollense
ffmpeg -v error -y -i build/r3d/video.mp4 -i build/mix3d.wav -map 0:v -map 1:a -c:v libx264 -preset medium -b:v 3400k -maxrate 6000k -bufsize 12000k \
  -pix_fmt yuv420p -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart ../../delivery/tollense/Tollense_full.mp4 && echo ENCODED
