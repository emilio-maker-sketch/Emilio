set -e
cd /home/user/Emilio/production/cartagena
CH="00_cold_open 02_new_city 04_general 06_walls 08_custom 10_mutiny 13_dna"
RENDER_WORKERS=2 python3 tools/edit.py prep $CH > build/prep.log 2>&1
RENDER_WORKERS=1 python3 tools/edit.py video $CH > build/video.log 2>&1
python3 tools/edit.py mux full > build/mux.log 2>&1
python3 ../tools/final_check.py build/full.mp4 > build/final_check.log 2>&1 || echo CHECK_FAILS
ffmpeg -v error -y -i build/full.mp4 -c:v libx264 -b:v 3400k -maxrate 6000k -bufsize 12000k -preset slow -af "volume=-0.3dB,aresample=192000,alimiter=limit=0.74:level=false:attack=0.5:release=40,aresample=48000" -c:a aac -b:a 256k -movflags +faststart /home/user/Emilio/delivery/cartagena/Cartagena_full.mp4
echo ALL_DONE
