--!nocheck
-- The special crates: what a map gets, where they fit, and that lids and doors open the right way.
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local Check = require("./check")
local World = require("./world")
local V3, CF = roblox.Vector3, roblox.CFrame

World.mount(process.args[1])
local shared = World.game:GetService("ReplicatedStorage").Shared
local run = World.side(true)
local MapCrates = run(World.game:GetService("ServerScriptService").Server.Systems.MapCrates)
local Containers = run(shared.Config.Containers)
local Special = run(shared.Config.SpecialCrates)
local Blocks = run(shared.Config.Blocks)
local Rigs = run(shared.Config.CrateRigs)
local Loot = run(shared.Logic.Loot)

local kinds = 0
for kind, rig in Rigs do
	kinds += 1
	Check.that(Containers.Types[kind] and Containers.Types[kind].luck, `{kind} is a special container`)
	local floor = CF.new(10, 5, -20) * CF.Angles(0, 1, 0)
	local model = MapCrates.build(kind, floor)
	local hit = model.PrimaryPart
	Check.near(floor:PointToObjectSpace(hit.Position).Y - hit.Size.Y / 2, 0, 0.05, `{kind} stands on the floor`)
	Check.that(model:FindFirstChild("Lid"):FindFirstChild("Lid") and model:FindFirstChild("Body"), `{kind} has a body and a lid`)
	Check.equal(model:FindFirstChild("Glow", true) ~= nil, true, `{kind} has a light`)
	Check.that(not model.Body.CanCollide and hit.CanCollide ~= false, `{kind}: only the box is solid`)
	-- The uploaded meshes stand turned in the file, and have to keep that turn.
	local art = World.game:GetService("ReplicatedStorage").Crates:FindFirstChild(kind)
	Check.that(art, `{kind} has its model`)
	for _, name in { "Body", "Lid", "Glow" } do
		local part = if name == "Lid" then model.Lid.Lid else model:FindFirstChild(name, true)
		local look = floor:VectorToObjectSpace(part.CFrame.LookVector)
		Check.near(look:Dot(art[name].CFrame.LookVector), 1, 0.001, `{kind}: {name} faces the way it was modelled`)
	end
end
Check.equal(kinds, 10, "ten special crates")
for map, weights in Special.Maps do
	Check.that(map == "Default" or Blocks.Pool[map], `{map} is a map`)
	for kind in weights do
		Check.that(Rigs[kind], `{map}: {kind} exists`)
	end
end

local function place(map, n, loot)
	local folder = World.new("Folder", { Name = "Containers" })
	local list = {}
	for i = 1, n do
		local crate = World.new("Model", { Name = `Crate{i}`, Parent = folder })
		crate:SetAttribute("Type", "Crate")
		if loot then
			crate:SetAttribute("Loot", loot)
		end
		crate.PrimaryPart = World.new("Part", { Name = "Hit", Size = V3.new(3.8, 2.6, 2.9), CFrame = CF.new(i * 10, 1.3, 0), Parent = crate })
		table.insert(list, crate)
	end
	MapCrates.setup(map, { Containers = list })
	local count = {}
	for _, marker in list do
		local kind = marker:GetAttribute("Type")
		count[kind] = (count[kind] or 0) + 1
		Check.equal(marker.Parent, folder, `{kind} is in the map`)
		Check.near(marker.PrimaryPart.Position.Y - marker.PrimaryPart.Size.Y / 2, 0, 0.05, `{kind} is on the floor`)
	end
	return count
end
World.raycast = function()
	return nil
end
local seen = {}
for map, weights in Special.Maps do
	for _ = 1, 20 do
		local count = place(map, 60)
		Check.equal(count.Crate, 27, `{map}: more than half of the crates are special`)
		for kind in Rigs do
			Check.that((count[kind] or 0) >= 2, `{map}: at least two {kind}`)
		end
		for kind, n in count do
			seen[kind] = true
			Check.that(kind == "Crate" or n == Special.Least or weights[kind], `{map} may have more {kind}`)
			Check.that(n <= (Special.Most[kind] or 60), `{map}: not too many {kind}`)
		end
	end
end
for kind in Rigs do
	Check.that(seen[kind], `{kind} turns up`)
end
-- The maps themselves: enough of every old kind too, and of the plain crates the special ones come from.
for map in Special.Maps do
	if map ~= "Default" then
		local block = roblox.deserializeModel(fs.readFile(`assets/blocks/{map}.rbxm`))[1]
		local has = {}
		for _, marker in block.Markers.Containers:GetChildren() do
			local kind = marker:GetAttribute("Type")
			has[kind] = (has[kind] or 0) + 1
		end
		for _, kind in { "Wardrobe", "Corpse", "Safe", "Toolbox", "MedCabinet", "AmmoBox" } do
			Check.that((has[kind] or 0) >= 2, `{map}: at least two {kind}, has {has[kind]}`)
		end
		Check.that((has.Crate or 0) >= 60, `{map}: at least 60 crates, has {has.Crate}`)
	end
end
Check.equal(place("School", 6, "OldBanknotes:3").Crate, 6, "crates with fixed loot stay as they are")
-- A low ceiling everywhere: nothing tall, no air drop.
World.raycast = function(from, reach)
	return { Position = from + reach * 0.5 }
end
for map in Special.Maps do
	for kind in place(map, 20) do
		Check.equal(Special.Headroom[kind], nil, `{map}: {kind} fits under a ceiling`)
	end
end

-- What is in them beats a plain crate of the same place, on every map and in every zone.
local function average(kind, level, danger)
	local Items = run(shared.Config.Items)
	local sum = 0
	for _ = 1, 1500 do
		for _, roll in Loot.container(kind, level, danger, math.random) do
			sum += Items[roll.id].value * roll.n
		end
	end
	return sum / 1500
end
for danger = 1, 4 do
	local plain = average("Crate", "Yellow", danger)
	for _, kind in { "GunSafe", "AirDrop", "DepositBoxes", "CashCart", "SmugglerTrunk" } do
		Check.that(average(kind, "Yellow", danger) > plain * 1.15, `{kind} is worth finding on danger {danger}`)
	end
end

-- The client opens them.
local crates = World.side(false)(World.game:GetService("StarterPlayer").StarterPlayerScripts.Client.Controllers.Crates)
crates.start()
for kind, rig in Rigs do
	local floor = CF.new(0, 0, 0)
	local model = MapCrates.build(kind, floor)
	model.Parent = World.workspace
	local lid = model.Lid.Lid
	local shut = lid.CFrame
	model:AddTag("OpenCrate")
	crates.start() -- finds what is tagged already
	crates.update(1)
	local moved = lid.CFrame.Position - shut.Position
	if rig.turn.X ~= 0 then
		Check.that(moved.Y > 0.3 and moved.Z < 0, `{kind}: the lid goes up and back ({moved})`)
	else
		Check.that(math.abs(moved.Y) < 0.01 and moved.Z > 0.3, `{kind}: the door swings out to the front ({moved})`)
	end
	model:Destroy()
end
Check.equal(#World.errors, 0, `no script errors {World.errors[1] or ""}`)
Check.finish("crates")
