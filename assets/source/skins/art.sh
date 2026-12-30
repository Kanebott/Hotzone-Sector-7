#!/bin/bash
# art.sh Weapon Key... : draws the art of the keys with the browser that comes with Windows
cd "$(dirname "$0")"; W=$1; shift; D=$(cygpath -m "$PWD"); EDGE="/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
FR=$(/c/Program\ Files/Blender\ Foundation/Blender\ 5.3/5.3/python/bin/python.exe -c "import json,sys;f=json.load(open('$D/geo/frames.json'))['$W'];k=min(6.5,2500/(f[1]-f[0]));print(json.dumps(f)+'|%g|%d|%d'%(k,round((f[1]-f[0])*k),round((f[3]-f[2])*k)))")
IFS='|' read F K WW HH <<<"$FR"
KEYS=(); for k in "$@"; do KEYS+=("$k"); awk "/^ART.$k=/{f=1;print;next} /^ART\\./{f=0} f" art/$W.js | grep -q 'text(' && KEYS+=("$k@L"); done
for key in "${KEYS[@]}"; do
 echo "<meta charset=utf8><body style='margin:0;background:transparent;overflow:hidden'><canvas id=v style='display:block'></canvas><script src='art/lib.js'></script><script src='art/$W.js'></script><script>window.onerror=(m,s,l)=>{document.title='ERR '+m;document.body.innerHTML='<h1 style=color:red;font-size:80px>'+m+' '+l+'</h1>'};go('$key',$F,$K)</script>" > "_$key.html"
 ( "$EDGE" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 --user-data-dir="$D/_edge_$key" --window-size=$WW,$HH --default-background-color=00000000 --screenshot="$D/art_png/$key.png" "file:///$D/_$key.html" >/dev/null 2>&1; rm -rf "_edge_$key" "_$key.html"; [ -f art_png/$key.png ] && echo "ok $key" || echo "FAIL $key" ) &
done; wait
