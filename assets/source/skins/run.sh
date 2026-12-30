#!/bin/bash
# run.sh Weapon "ArtKey ArtKey" "Skin,Skin" "Skin,Skin" : art, then one Blender per skin group
cd "$(dirname "$0")"; mkdir -p art_png out look; W=$1; A=$2; shift 2
[ -n "$A" ] && bash art.sh $W $A | grep -v ^ok
for k in "$@"; do "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup --python "$(cygpath -m $PWD/build.py)" -- $W $k 2>&1 | grep -aE '@@|^Error' & done; wait
