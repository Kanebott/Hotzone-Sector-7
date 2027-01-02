#!/usr/bin/env bash
# Type check, rules, block validation, simulated runs, build. Needs rojo, luau-lsp and lune on the PATH.
# Tests only: tools/check.sh skipvote | shop | logic | blocks | run | maps | fight | client | lobby | travel | sound | doors | arsenal | bench | outfit | trade | tradescreen | quests | skins | friends | event | eventscreen | tutorial | crates | minds
set -euo pipefail
cd "$(dirname "$0")/.."
map="$(mktemp)"
rojo sourcemap default.project.json --include-non-scripts -o "$map" >/dev/null 2>&1
one() { lune run "tests/$1.test.luau" "$map"; }
if [ $# -gt 0 ]; then one "$1"; exit; fi

types="${ROBLOX_TYPES:-/tmp/roblox-types.d.luau}"
[ -f "$types" ] || curl -fsSL -o "$types" https://raw.githubusercontent.com/JohnnyMorganz/luau-lsp/main/scripts/globalTypes.d.luau
luau-lsp analyze --definitions="$types" --sourcemap="$map" --ignore="**/Lib/**" src assets
echo "types: ok"
# Side by side; the output of each test stays together.
pids=()
for test in skipvote shop logic blocks run maps fight client lobby travel sound doors arsenal bench outfit trade tradescreen quests skins friends event eventscreen tutorial crates minds admin adminpanel; do
	(code=0; one "$test" > "$map.$test.txt" 2>&1 || code=$?; cat "$map.$test.txt"; exit $code) &
	pids+=($!)
done
for pid in "${pids[@]}"; do wait "$pid"; done
rojo build default.project.json -o build/Hotzone-Sector-7.rbxl
