--!nocheck
-- Every weapon skin in the crate opening: the card and the prize show the real weapon model with the skin's own colours.
local process = require("@lune/process")
local fs = require("@lune/fs")
local Check = require("./check")
local render = require("./render")
local World = require("./world")
local roblox = require("@lune/roblox")
local V3 = roblox.Vector3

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
-- Weapons whose meshes are not uploaded yet show stand-in shapes, which cannot wear a skin.
local uploaded = World.game:GetService("ReplicatedStorage").Weapons
local waiting = {}
-- Older versions of lune do not know every KeyCode.
local known, NO_KEY = pcall(function()
	return roblox.Enum.KeyCode.Unknown
end)
NO_KEY = if known then NO_KEY else roblox.Enum.KeyCode.A
local Skins = run(shared.Config.Skins)
local Rigs = run(shared.Config.WeaponRigs)
for key, skin in Skins do
	waiting[key] = if uploaded:FindFirstChild(skin.weapon) then nil else true
	-- As in the game: scripts may read the Content, never ColorMap itself (PluginSecurity).
	World.new("SurfaceAppearance", { Name = key, ColorMapContent = { Uri = `map:{key}` }, Parent = folder })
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
	if waiting[key] then
		Check.that(meshes + bare > 0, `{key}: a stand-in {where}`)
	else
		Check.that(meshes > 0 and painted == meshes and bare == 0, `{key}: the real model in its skin {where}`)
	end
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
Check.equal(count, 100, "all skins")
if next(waiting) then
	print("skins: NOT CHECKED: skins of weapons whose models are not uploaded yet")
end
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

-- The shop's own page for weapon skins, and the view that spins one. With PREVIEW_DIR set, both are written as HTML.
do
	local State = run(scripts.Controllers.State)
	local ShopPage = run(scripts.UI.Menu.ShopPage)
	local SkinViewer = run(scripts.UI.SkinViewer)
	local Kit = run(scripts.UI.Menu.Kit)
	local Shop = run(shared.Config.Shop)
	State.profile = {
		rubles = 2400,
		time = 0,
		crates = true,
		shop = { owned = { AR_Ronin = true }, skins = {}, passes = {}, charms = {}, policies = 0 },
	}
	local canvas, menu = Kit.screen("HotzoneMenu", 7)
	local page = Kit.rect(canvas, 0, 0, Kit.WIDTH, Kit.HEIGHT)
	local host
	host = {
		redraw = function()
			Kit.clear(page)
			ShopPage.draw(page, host)
		end,
		close = function() end,
	}
	local function find(root, name)
		for _, child in root:GetDescendants() do
			if child.Name == name then
				return child
			end
		end
		return nil
	end
	local function preview(name)
		if process.env.PREVIEW_DIR then
			fs.writeFile(`{process.env.PREVIEW_DIR}/{name}.html`, render(player.PlayerGui, World.viewport, {}))
		end
	end
	if process.env.PREVIEW_DIR then
		World.viewport = roblox.Vector2.new(1672, 941)
		menu.AbsoluteSize = World.viewport
	end
	host.redraw()
	find(page, "ShopLOOKS").Activated.fire()
	Check.that(find(page, "Kindcharm") and not find(page, "Kindskin"), "weapon skins are no longer under looks")
	find(page, "ShopWEAPONSKINS").Activated.fire()
	preview("skins-tab")
	local eyes, buys = 0, 0
	for key in Skins do
		eyes += if find(page, `View{key}`) then 1 else 0
		buys += if find(page, `Get{key}`) then 1 else 0
	end
	Check.equal(eyes, 100, "an eye on every skin")
	Check.equal(buys, 99, "buy on every skin that is not owned")
	Check.equal(find(page, "WearAR_Ronin").Text, "EQUIP", "an owned skin offers equip where buy was")
	State.profile.shop.skins.AssaultRifle = "AR_Ronin"
	host.redraw()
	Check.equal(find(page, "WearAR_Ronin").Text, "UNEQUIP", "and unequip once it is on")
	preview("skins-equipped")
	for key in Skins do
		find(page, `View{key}`).Activated.fire()
		Check.that(SkinViewer.isOpen(), `{key}: the eye opens the viewer`)
		local screen = find(player.PlayerGui, "HotzoneSkinViewer")
		local view = find(screen, "Model")
		local painted = 0
		for _, child in view:GetDescendants() do
			painted += if child.ClassName == "MeshPart" and child.TextureID == `map:{key}` then 1 else 0
		end
		Check.that(painted > 0 or waiting[key], `{key}: the viewer shows the gun in its skin`)
		Check.that(math.abs(view.CurrentCamera.CFrame.RightVector.Z) > 0.9, `{key}: starts side on`)
		if key == "AR_Ronin" then
			preview("viewer")
			local before = view.CurrentCamera.CFrame
			World.frame()
			Check.that(view.CurrentCamera.CFrame ~= before, "turns by itself until touched")
			local input = World.game:GetService("UserInputService")
			local press = { UserInputType = roblox.Enum.UserInputType.MouseButton1, KeyCode = NO_KEY, Position = V3.new(500, 400, 0) }
			find(screen, "Spin").InputBegan.fire(press)
			input.InputChanged.fire({ UserInputType = roblox.Enum.UserInputType.MouseMovement, KeyCode = NO_KEY, Position = V3.new(725, 400, 0) })
			Check.that(math.abs(view.CurrentCamera.CFrame.RightVector.X) > 0.8, "dragging spins the gun a quarter turn")
			input.InputEnded.fire(press)
			local held = view.CurrentCamera.CFrame
			World.frame()
			Check.that(view.CurrentCamera.CFrame == held, "and then stays where it was left")
			find(screen, "ZoomIn").Activated.fire()
			Check.that(view.CurrentCamera.CFrame ~= held, "zooms")
		end
		find(screen, "CrossViewer").Activated.fire()
		Check.that(not SkinViewer.isOpen(), `{key}: the X goes back to the shop`)
	end
	Check.that(not find(player.PlayerGui, "HotzoneSkinViewer"), "closed again")
end

Check.equal(#World.errors, 0, `no errors: {World.errors[1]}`)
Check.finish("skins")
