set -e
cd /home/user/Emilio/production/cartagena
RENDER_WORKERS=1 python3 tools/edit.py video 10_mutiny > build/video.log 2>&1
ffmpeg -v error -y -f concat -safe 0 -i build/parts/list.txt -i build/audio/mix.wav -map 0:v -map 1:a -c:v libx264 -b:v 3400k -maxrate 6000k -bufsize 12000k -preset slow -af "volume=-0.3dB,aresample=192000,alimiter=limit=0.74:level=false:attack=0.5:release=40,aresample=48000" -c:a aac -b:a 256k -shortest -movflags +faststart /home/user/Emilio/delivery/cartagena/Cartagena_full.mp4 > build/encode.log 2>&1
python3 ../tools/final_check.py /home/user/Emilio/delivery/cartagena/Cartagena_full.mp4 > build/final_check.log 2>&1 || echo CHECK_FAILS
echo ALL_DONE
