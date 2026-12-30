#!/bin/bash
# sheet.sh out.jpg view "Title" key=Name ... : contact sheet
cd "$(dirname "$0")"; D=$(cygpath -m "$PWD"); O=$1; V=$2; T=$3; shift 3; N=$#
H="<style>*{margin:0;box-sizing:border-box}body{background:radial-gradient(circle at 50% 30%,#3b424b,#14171b);width:1600px;color:#eee;font:700 26px Segoe UI;overflow:hidden}h1{font:900 34px Segoe UI;padding:18px 30px 0}.g{display:grid;grid-template-columns:1fr 1fr;gap:0 10px;padding:0 20px}.c{position:relative;height:410px}.c img{width:100%;height:100%;object-fit:contain}.c b{position:absolute;left:14px;bottom:8px}</style><h1>$T</h1><div class=g>"
[ "$V" = melee ] && H="<style>*{margin:0;box-sizing:border-box}body{background:radial-gradient(circle at 50% 30%,#3b424b,#14171b);width:1600px;color:#eee;font:700 24px Segoe UI;overflow:hidden}h1{font:900 34px Segoe UI;padding:18px 30px 0}.g{display:grid;grid-template-columns:repeat(5,1fr);padding:0 10px}.c{position:relative;height:760px}.c img{width:50%;height:94%;object-fit:contain}.c b{position:absolute;left:0;right:0;text-align:center;bottom:4px}</style><h1>$T</h1><div class=g>"
for a in "$@"; do k=${a%%=*}; n=${a#*=}
 if [ "$V" = melee ]; then H="$H<div class=c><img src=look/${k}_side.png><img src=look/${k}_turn.png><b>$n</b></div>"; else H="$H<div class=c><img src=look/${k}_side.png><b>$n</b></div><div class=c><img src=look/${k}_turn.png></div>"; fi; done
echo "<meta charset=utf8>$H</div>" > _s_$$.html; Q=$((N*410+80)); [ "$V" = melee ] && Q=850
"/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 --user-data-dir="$D/_edge_s$$" --window-size=1600,$Q --screenshot="$D/$O" "file:///$D/_s_$$.html" >/dev/null 2>&1; rm -rf _edge_s$$ _s_$$.html; ls -la $O
