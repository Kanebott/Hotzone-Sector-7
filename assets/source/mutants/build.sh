#!/bin/bash
# build.sh [kind ...] : sculpt, bake and preview the game files, all kinds side by side. Result: out/HZM_<Kind>.glb
cd "$(dirname "$0")"; mkdir -p out; W="$(cygpath -m "$PWD")"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
for k in ${@:-BlindOne PackHunter Ripper Burrower StillOne Moth Snatcher Crier Brute}; do (h=.017; l=.04; [ $k = Burrower -o $k = Brute ] && h=.026 && l=.055
"$B" -b --factory-startup --python make.py -- $k bake h=$h lh=$l > out/$k.log 2>&1
"$B" -b --factory-startup --python preview.py -- $k $W/out 900 front,side,face,back > out/p$k.log 2>&1) & done; wait
grep -h -E "Error:|^  File|^game" out/*.log
