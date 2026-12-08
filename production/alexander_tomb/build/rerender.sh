set -e
cd /home/user/Emilio/production/alexander_tomb
python3 tools/splitparts.py 00_cold_open 02_carriage 06_sema 08_romans 11_shallalat > build/split.log 2>&1
RENDER_WORKERS=2 python3 tools/edit.py prep 00_cold_open 02_carriage 06_sema 08_romans 11_shallalat > build/prep2.log 2>&1
RENDER_WORKERS=2 python3 tools/edit.py video 00_cold_open 02_carriage 06_sema 08_romans 11_shallalat > build/video2.log 2>&1
python3 tools/edit.py audio > build/audio2.log 2>&1
python3 tools/edit.py mux full > build/mux2.log 2>&1
echo RENDER_DONE >> build/mux2.log
python3 ../tools/final_check.py build/full.mp4 > build/final_check2.log 2>&1
ffmpeg -v error -y -i build/full.mp4 -c:v libx264 -b:v 3400k -maxrate 6000k -bufsize 12000k -preset slow -af "volume=-0.3dB,aresample=192000,alimiter=limit=0.74:level=false:attack=0.5:release=40,aresample=48000" -c:a aac -b:a 256k -movflags +faststart /home/user/Emilio/delivery/alexander_tomb/Alexander_full.mp4
echo ALL_DONE
