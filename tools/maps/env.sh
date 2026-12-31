S=/c/Users/joese/AppData/Local/Temp/claude/s/442842112456/scratchpad
export HZ_SHOTS="$(cygpath -m $S/shots)" PATH="$S/tools:$PATH" PYTHONUTF8=1
BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; BP="/c/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"
cd /c/Users/joese/OTD/hotzone-maps/assets/source/map
b() { "$BL" -b --factory-startup --python run.py -- "$@" 2>&1 | grep -v "^Fra\|^Saved\|^ Time\|^$\|Blender 5\|quit"; }
look() { "$BL" -b --factory-startup --python look_place.py -- "$@" 2>&1 | grep -v "Saved\|Blender\|^$\|render "; }
sheet() { o="$(cygpath -m $S)/$1"; w=$2; c=$3; shift 3; a=(); for f in "$@"; do a+=("$HZ_SHOTS/$f.jpg"); done; powershell -NoProfile -ExecutionPolicy Bypass -File "$(cygpath -m $S/sheet.ps1)" "$o" $w $c "${a[@]}"; }
w () 
{ 
    "$BL" -b --factory-startup --python walk_place.py -- "$@" 2>&1 | grep -v "^Blender"
}
U="C:/Users/joese/OTD/hotzone-maps/UPLOAD TO ROBLOX"
pics(){ "$BL" -b --factory-startup --python topview.py -- $1 $2 "$U/Minimap" -9 > $S/log/top_$2.txt 2>&1; "$BL" -b --factory-startup --python mapshot.py -- $1 $2 "$U/Full map" > $S/log/full_$2.txt 2>&1; }
tests(){ (cd /c/Users/joese/OTD/hotzone-maps; rojo sourcemap default.project.json --include-non-scripts -o $(cygpath -m $S/sm.json) >/dev/null; ls tests/*.test.luau | sed 's/.*\///' | xargs -P 6 -I{} sh -c "timeout ${1:-110} lune run tests/{} $(cygpath -m $S/sm.json) > $S/log/{}.txt 2>&1; echo \$? {}"); }
testsq(){ (cd /c/Users/joese/OTD/hotzone-maps; rojo sourcemap default.project.json --include-non-scripts -o $(cygpath -m $S/sm.json) >/dev/null; ls tests/*.test.luau | sed 's/.*\///' | grep -v "^maps" | xargs -P 6 -I{} sh -c "timeout 110 lune run tests/{} $(cygpath -m $S/sm.json) > $S/log/{}.txt 2>&1 || echo FAIL {}; true"; grep -h FAILED $S/log/*.txt); }
rep(){ python $(cygpath -m $S/rep.py) $1; }
places(){ m=$1; shift; for g in "$@"; do w $m $g > $S/w_$g.txt & done; wait; for g in "$@"; do cat $S/w_$g.txt; done | grep -v "^$\|^cut off\|free but"; }
looks(){ m=$1; shift; for g in "$@"; do look $m $g $S/shots $CUTS > $S/l_$g.txt 2>&1 & done; wait; grep -h "Error" $S/l_*.txt; }
R=/c/Users/joese/OTD/hotzone-maps
fin(){ m=$1; i=$2; n=$3; b $m $i export models=$n > $S/m.log 2>&1; grep -h "Error" $S/m.log; ls "$U/Models" | grep "HZ_[0-9]" | tail -1
 (cd $R; rojo build -o build/Hotzone-Sector-7.rbxl >/dev/null; testsq) > $S/t1.txt & "$BP" check_block.py $i > $S/c1.txt 2>&1 & pics $m $i &
 "$BL" -b --factory-startup --python check_floors.py -- $m 2>&1 | grep "known" > $S/c2.txt & "$BL" -b --factory-startup --python check_names.py -- $m block_market block_home 2>&1 | grep "clash" > $S/c3.txt & wait; cat $S/c1.txt $S/c2.txt $S/c3.txt $S/t1.txt; }
bigmap(){ cd $R; rojo sourcemap default.project.json --include-non-scripts -o $(cygpath -m $S/sm2.json) >/dev/null; lune run tests/maps.test.luau $(cygpath -m $S/sm2.json) 2>&1 | tail -8; }
