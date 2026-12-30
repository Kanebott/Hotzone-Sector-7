-- lune run dead_poses.luau <DeadBody.luau> <StarterCharacter.rbxm> <out.json>: the game's own dead poses on the real character, for dead.py
local fs, luau, roblox, serde, process = require("@lune/fs"), require("@lune/luau"), require("@lune/roblox"), require("@lune/serde"), require("@lune/process")
local env = { Vector3 = roblox.Vector3, CFrame = roblox.CFrame }
local D = luau.load(fs.readFile(process.args[1]), { environment = env })()
local c = roblox.deserializeModel(fs.readFile(process.args[2]))[1]
local out = {}
for i, pose in D.Poses do
	out[i] = {}
	for part, at in D.solve(c, pose, roblox.CFrame.new()) do
		if part.Transparency < 1 then
			local m = {at:GetComponents()}
			out[i][part.Name] = m
		end
	end
end
fs.writeFile(process.args[3], serde.encode("json", out))
