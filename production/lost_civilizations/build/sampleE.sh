set -e
cd /home/user/Emilio/production/lost_civilizations
python3 tools/edit.py video "$@" > build/videoE_$1.log 2>&1
