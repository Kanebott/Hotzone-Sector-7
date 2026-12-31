#!/bin/bash
# pose.sh <out folder> Kind:State:time:speed:phase:variant ... : runs the game's own pose code and writes poses_<Kind>.json for preview.py. Needs luau on the PATH, or LUAU='lune run'.
set -e
cd "$(dirname "$0")/../../../src/client/Models"; out="$1"; shift
{
cat <<'LUA'
local V = {} V.__index = function(t, k) if k == "Magnitude" then return math.sqrt(t.X^2 + t.Y^2 + t.Z^2) end return rawget(V, k) end
local function vec(x, y, z) return setmetatable({ X = x or 0, Y = y or 0, Z = z or 0 }, V) end
V.__add = function(a, b) return vec(a.X + b.X, a.Y + b.Y, a.Z + b.Z) end
V.__sub = function(a, b) return vec(a.X - b.X, a.Y - b.Y, a.Z - b.Z) end
V.__mul = function(a, b) if type(b) == "number" then return vec(a.X * b, a.Y * b, a.Z * b) end return vec(a * b.X, a * b.Y, a * b.Z) end
function V.Lerp(a, b, t) return a + (b - a) * t end
local Vector3 = { new = vec, zero = vec(), one = vec(1, 1, 1) }
local Color3 = { fromRGB = function() return 0 end }
local C = {}
C.__index = function(t, k) if k == "Position" then return vec(t[4], t[8], t[12]) end return rawget(C, k) end
local function cf(m) return setmetatable(m, C) end
C.__mul = function(a, b)
	if getmetatable(b) == V then
		return vec(a[1]*b.X+a[2]*b.Y+a[3]*b.Z+a[4], a[5]*b.X+a[6]*b.Y+a[7]*b.Z+a[8], a[9]*b.X+a[10]*b.Y+a[11]*b.Z+a[12])
	end
	local m = {}
	for r = 0, 2 do for c = 1, 4 do
		m[r*4+c] = a[r*4+1]*b[c] + a[r*4+2]*b[4+c] + a[r*4+3]*b[8+c] + (if c == 4 then a[r*4+4] else 0)
	end end
	return cf(m)
end
C.__add = function(a, v) local m = table.clone(a) setmetatable(m, C) m[4] += v.X m[8] += v.Y m[12] += v.Z return m end
local CFrame = {}
function CFrame.new(v, y, z) if type(v) == "number" then v = vec(v, y, z) end v = v or vec() return cf({ 1,0,0,v.X, 0,1,0,v.Y, 0,0,1,v.Z }) end
function CFrame.Angles(x, y, z)
	local a, b = math.cos(x), math.sin(x) local c, d = math.cos(y), math.sin(y) local e, f = math.cos(z), math.sin(z)
	return cf({ 1,0,0,0, 0,a,-b,0, 0,b,a,0 }) * cf({ c,0,d,0, 0,1,0,0, -d,0,c,0 }) * cf({ e,-f,0,0, f,e,0,0, 0,0,1,0 })
end
LUA
for f in MutantRigs MutantPoses; do echo "local ${f} = (function()"; sed 's/^export type/type/; /^--!strict/d' $f.luau; echo "end)()"; done
echo "local Body = (function() local Poses, Rigs = MutantPoses, MutantRigs"; sed 's/^export type/type/; /^--!strict/d; /= require(/d; s/Poses\.Pose/any/g' MutantBody.luau; echo "end)()"
echo "local shots = {"; for s in "$@"; do IFS=: read k st t sp ph va <<<"$s"; echo "{\"$k\",\"$st\",$t,${sp:-0},${ph:-0},${va:-0}},"; done; echo "}"
cat <<'LUA'
local by = {}
for i, s in shots do
	local pose, body, grounded = MutantPoses[s[1]]({ state = s[2], time = s[3], speed = s[4], phase = s[5], variant = s[6], clock = s[3] + 0.37 })
	local dead = if s[2] == "Dead" then math.clamp(s[3] / 0.6, 0, 1) else 0
	local frames = Body.solve(s[1], pose, body, grounded, dead, {}, {})
	local bones = {}
	for name, f in frames do table.insert(bones, `"{name}":[{table.concat(f, ",")},0,0,0,1]`) end
	by[s[1]] = by[s[1]] or {}
	table.insert(by[s[1]], `"{string.format("%02d", i)}{s[2]}":\{"bones":\{{table.concat(bones, ",")}}}`)
end
for k, list in by do print(k .. "\t{" .. table.concat(list, ",") .. "}") end
LUA
} > "$out/pose_tmp.luau"
${LUAU:-luau} "$out/pose_tmp.luau" | while IFS=$'\t' read -r k j; do echo "$j" > "$out/poses_$k.json"; done
