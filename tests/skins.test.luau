--!nocheck
-- Every weapon skin in the crate opening: the card and the prize show the real weapon model with the skin's own colours.
local process = require("@lune/process")
local Check = require("./check")
local World = require("./world")

World.mount(process.args[1])
local shared = World.game:GetService("ReplicatedStorage").Shared
-- As if every skin's pictures were uploaded.
shared.Config.SkinArt._source = "return setmetatable({}, { __index = function() return true end })"
local folder = World.new("Folder", { Name = "Skins" })
local player = World.join()
World.game:GetService("Players").LocalPlayer = player
if not player:FindFirstChild("PlayerGui") then
	World.new("Folder", { Name = "PlayerGui", Parent = player })
end
local run = World.side(false)
local Skins = run(shared.Config.Skins)
local Rigs = run(shared.Config.WeaponRigs)
for key in Skins do
	World.new("SurfaceAppearance", { Name = key, ColorMap = `map:{key}`, Parent = folder })
end
local old = World.game:GetService("ReplicatedStorage"):FindFirstChild("Skins")
if old then
	old.Parent = nil
end
folder.Parent = World.game:GetService("ReplicatedStorage")

local GuiService = World.game:GetService("GuiService")
local scripts = World.game:GetService("StarterPlayer").StarterPlayerScripts.Client
local CrateOpening = run(scripts.UI.CrateOpening)

local function check(root, key, where)
	local view
	for _, child in root:GetDescendants() do
		if child.ClassName == "ViewportFrame" then
			view = child
		end
	end
	Check.that(view ~= nil, `{key}: a 3D view {where}`)
	if not view then
		return
	end
	local meshes, painted, bare = 0, 0, 0
	for _, child in view:GetDescendants() do
		if child.ClassName == "MeshPart" then
			meshes += 1
			painted += if child.TextureID == `map:{key}` then 1 else 0
		elseif child.ClassName == "Part" or child.ClassName == "SurfaceAppearance" then
			bare += 1
		end
	end
	Check.that(meshes > 0 and painted == meshes and bare == 0, `{key}: the real model in its skin {where}`)
	if Rigs[Skins[key].weapon].grip == "Fist" then
		Check.that(math.abs(view.CurrentCamera.CFrame.RightVector.Y) > 0.9, `{key}: lies on its side {where}`)
	else
		Check.that(math.abs(view.CurrentCamera.CFrame.RightVector.Z) > 0.9, `{key}: stands level {where}`)
	end
end

local weapons = {}
local count = 0
for key, skin in Skins do
	count += 1
	weapons[skin.weapon] = (weapons[skin.weapon] or 0) + 1
	GuiService.ReducedMotionEnabled = true -- straight to the prize
	CrateOpening.play({ crate = "Supply", key = key, rubles = 0 })
	check(player.PlayerGui, key, "as the prize")
	CrateOpening.close()
end
Check.equal(count, 60, "all skins")
for weapon, n in weapons do
	Check.equal(n, 5, `{weapon}: five skins`)
end

-- The reel itself, once.
GuiService.ReducedMotionEnabled = false
CrateOpening.play({ crate = "BlackSite", key = "AX_Raven", rubles = 0 })
World.advance(2)
local views, models = 0, 0
for _, child in player.PlayerGui:GetDescendants() do
	if child.ClassName == "ViewportFrame" then
		views += 1
		models += if child:FindFirstChildOfClass("MeshPart") then 1 else 0
	end
end
Check.that(models > 20, `the reel is full of weapon models ({models} of {views} views)`)
World.advance(12)
Check.that(CrateOpening.isOpen(), "the prize stays until CONTINUE")
check(player.PlayerGui, "AX_Raven", "after the spin")
CrateOpening.close()
Check.equal(#World.errors, 0, `no errors: {World.errors[1]}`)
Check.finish("skins")
