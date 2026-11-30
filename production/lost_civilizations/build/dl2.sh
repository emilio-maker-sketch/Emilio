cd /home/user/Emilio/production/lost_civilizations
until grep -q DLDONE build/dl.log; do sleep 20; done
for i in 1 2 3 4 5; do [ -f build/photos/x-harappa.jpg ] && break; timeout 300 python3 tools/commons.py get x-harappa "Harappa ruins" 2 && break; sleep 120; done
echo DL2DONE
