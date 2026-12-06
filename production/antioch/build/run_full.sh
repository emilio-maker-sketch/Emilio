set -e
cd /home/user/Emilio/production/antioch
echo "START $(date -u +%T)"
python3 tools/edit.py prep 2>&1 | tail -2; echo "PREP DONE $(date -u +%T)"
python3 tools/soundplan.py 2>&1 | tail -2; echo "SOUNDPLAN DONE"
python3 tools/edit.py video 2>&1 | tail -2; echo "VIDEO DONE $(date -u +%T)"
python3 tools/edit.py audio 2>&1 | tail -2; echo "AUDIO DONE $(date -u +%T)"
python3 tools/edit.py mux full 2>&1 | tail -2; echo "ALL DONE $(date -u +%T)"
