-- lune run cosmetics.luau <Cosmetics.luau> <WeaponRigs.luau> <StarterCharacter.rbxm> <out.json>: the parts of every shop outfit on the character, for cosmetics.py
local fs, luau, roblox, serde, process = require("@lune/fs"), require("@lune/luau"), require("@lune/roblox"), require("@lune/serde"), require("@lune/process")
local env = { Vector3 = roblox.Vector3, CFrame = roblox.CFrame, Color3 = roblox.Color3, Enum = roblox.Enum, Instance = roblox.Instance, require = function()
	return {}
end }
local source = fs.readFile(process.args[1])
local Cosmetics = luau.load(source, { environment = env })()
local out = {}
for key in source:gmatch("\n\t(Outfit%w+) = function") do
	local character = roblox.deserializeModel(fs.readFile(process.args[3]))[1]
	Cosmetics.outfit(character, key)
	local parts = {}
	for _, part in character:FindFirstChild("CosmeticOutfit"):GetChildren() do
		local weld = part:FindFirstChildOfClass("Weld")
		table.insert(parts, {
			limb = weld.Part0.Name,
			shape = part.Shape.Name,
			size = { part.Size.X, part.Size.Y, part.Size.Z },
			at = { weld.C0:GetComponents() },
			color = { part.Color.R, part.Color.G, part.Color.B },
			material = part.Material.Name,
		})
	end
	out[key] = parts
end
fs.writeFile(process.args[4], serde.encode("json", out))
