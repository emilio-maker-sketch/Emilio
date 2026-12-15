#!/bin/bash
# retry each line of build/photo_todo.txt until 200 (max 25 rounds, 90 s apart)
cd /home/user/Emilio/production/cartagena
for r in $(seq 1 25); do
  left=0
  while IFS='|' read -r n t l; do
    [ -z "$n" ] && continue
    if [ -s build/photos/$n.jpg ] && [ $(stat -c %s build/photos/$n.jpg) -gt 20000 ]; then continue; fi
    python3 tools/upget.py "$n" "$t" "$l"; left=1; sleep 20
  done < build/photo_todo.txt
  [ $left = 0 ] && echo ALLDONE && break
  sleep 90
done
