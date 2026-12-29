#!/usr/bin/env bash
# Type check, rules, block validation, simulated runs, build. Needs rojo, luau-lsp and lune on the PATH.
# Tests only: tools/check.sh logic | blocks | run | maps | fight | client | sound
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
for test in logic blocks run maps fight client sound; do one "$test"; done
rojo build default.project.json -o build/Hotzone-Sector-7.rbxl
