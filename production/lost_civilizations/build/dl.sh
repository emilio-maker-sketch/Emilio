cd /home/user/Emilio/production/lost_civilizations
get() { for i in 1 2 3 4 5; do [ -f build/photos/$1.jpg ] || [ -f build/photos/$1.png ] && return 0; timeout 300 python3 tools/commons.py get "$1" "$2" "$3" && return 0; sleep 120; done; echo "FAILED $1"; }
get x-ugarit-palace "Ugarit palace" 1; sleep 40
get x-seapeoples "Medinet Habu Sea Peoples relief" 0; sleep 40
get x-aksum "Aksum stelae" 0; sleep 40
get x-halevy "Joseph Halevy" 3; sleep 40
get x-cunningham "Alexander Cunningham archaeologist" 1; sleep 40
get x-winckler "Hugo Winckler" 0; sleep 40
get x-mycenae "Lion Gate Mycenae" 3; sleep 40
get x-paris "Judgement of Paris vase" 1; sleep 40
get x-mugabe "Zimbabwe independence 1980" 2; sleep 40
get x-mohenjo1924 "Mohenjo-daro excavation 1920s" 0; sleep 40
get x-codex "Codex Mendoza folio" 2; sleep 40
get x-lineara "Linear A tablet" 3
echo DLDONE
