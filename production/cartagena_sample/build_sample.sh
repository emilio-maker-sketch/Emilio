set -e
cd /home/user/Emilio/production/cartagena_sample
export CHROME_PATH=$(ls -d /opt/pw-browsers/chromium-*/chrome-linux64/chrome | head -1) SUBTLE_CHROME=$(ls -d /opt/pw-browsers/chromium-*/chrome-linux64/chrome | head -1) SUBTLE_COMPACT=1
rm -f diorama.mp4
nice -n 12 node /home/user/Emilio/.claude/skills/cinematic-3d-video/scripts/render.mjs diorama/index.html --out diorama.mp4 --width 1920 --height 1080 --fps 30 --workers 1 > diorama_render.log 2>&1
nice -n 10 ffmpeg -v error -y -i base.mov -i diorama.mp4 -i ann/0.mov -i ann/1.mov -i ann/2.mov -i ann/3.mov -filter_complex "[1:v]setpts=PTS-STARTPTS+7.4/TB,format=yuva420p,fade=t=in:st=7.4:d=0.4:alpha=1[d];[0:v][d]overlay=enable='between(t,7.4,20.24)':eof_action=pass[v1];[2:v]setpts=PTS-STARTPTS+0.8/TB[a0];[3:v]setpts=PTS-STARTPTS+33.5/TB[a1];[4:v]setpts=PTS-STARTPTS+35.9/TB[a2];[5:v]setpts=PTS-STARTPTS+54.4/TB[a3];[v1][a0]overlay=eof_action=pass[v2];[v2][a1]overlay=eof_action=pass[v3];[v3][a2]overlay=eof_action=pass[v4];[v4][a3]overlay=eof_action=pass[v]" -map "[v]" -map 0:a -c:v libx264 -crf 18 -preset medium -c:a aac -b:a 256k -t 60 composite.mp4
nice -n 10 python3 /home/user/Emilio/.claude/skills/subtle-captions/scripts/subtle.py "$(pwd)/composite.mp4" --style "$(pwd)/hype_low.json" --captions "$(pwd)/fixed.captions.json" --placement off --out "$(pwd)/sample_captioned.mp4" > subtle.log 2>&1
echo SAMPLE_DONE
