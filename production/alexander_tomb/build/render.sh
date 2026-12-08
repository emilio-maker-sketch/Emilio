set -e
cd /home/user/Emilio/production/alexander_tomb
RENDER_WORKERS=2 python3 tools/edit.py prep > build/prep.log 2>&1
RENDER_WORKERS=2 python3 tools/edit.py video > build/video.log 2>&1
python3 tools/edit.py audio > build/audio.log 2>&1
python3 tools/edit.py mux full > build/mux.log 2>&1
echo RENDER_DONE >> build/mux.log
