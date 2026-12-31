#!/bin/bash
# look.sh <size> <kind>... : renders in parallel, one sheet each
cd "$(dirname "$0")"; mkdir -p out; W="$(cygpath -m "$PWD")"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; px=$1; shift
for k in "$@"; do (h=.022; [ $k = Burrower -o $k = Brute ] && h=.032
"$B" -b --factory-startup --python make.py -- $k look h=$h px=$px > out/$k.log 2>&1
"$B" -b --factory-startup --python sheet.py -- "$W/out/${k}_all.jpg" 2 $(for v in front face side back; do echo "$W/out/${k}_$v.jpg"; done) >/dev/null 2>&1) & done; wait
grep -h -E "Error|^  File|^dense|^done" out/*.log
