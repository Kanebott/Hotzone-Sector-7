-- The gun on the arsenal table: what lies where, and that every part of every gun gets from the table onto the gun and back.
-- With BENCH_DUMP=file it also writes where everything is, thirty times a second, for the pictures (assets/source/arsenal/film.py).
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")
local Check = require("./check")
local World = require("./world")

local CF, V3 = roblox.CFrame, roblox.Vector3
World.mount(process.args[1])
World.flat = true
World.viewport = roblox.Vector2.new(1672, 941)
World.startServer()
World.advance(1)
local player = World.join()
World.localPlayer = player
World.game:GetService("Players").LocalPlayer = player
local client = World.side(false)
local scripts = World.game:GetService("StarterPlayer").StarterPlayerScripts.Client
local Shared = World.game:GetService("ReplicatedStorage").Shared
local BenchGun = client(scripts.Controllers.BenchGun)
local Parts = client(Shared.Config.Attachments)
local WeaponParts = client(Shared.Models.WeaponParts)
World.enter(player)
World.advance(1)

local at = World.workspace.Lobby.Markers.ArsenalGun:GetChildren()[1].CFrame
local FRAME = 1 / 30
local frames, shots = {}, {}
local dump = process.env.BENCH_DUMP

local function numbers(cf)
	return { cf:GetComponents() }
end
local function record(label)
	if not dump then
		return
	end
	local list = {}
	local root = World.workspace:FindFirstChild("HotzoneBenchGun")
	for _, part in if root then root:GetDescendants() else {} do
		if part:IsA("BasePart") then
			local group = part.Parent ~= root and part.Parent.Name or ""
			table.insert(list, { name = part.Name, unit = group, at = numbers(part.CFrame), size = { part.Size.X, part.Size.Y, part.Size.Z }, clear = part.Transparency or 0, flash = part.Parent:FindFirstChildOfClass("Highlight") ~= nil })
		end
	end
	table.insert(frames, { label = label, parts = list, camera = numbers(BenchGun.camera()) })
end
local function run(seconds, label)
	for _ = 1, math.ceil(seconds / FRAME) do
		World.advance(FRAME)
		BenchGun.update(FRAME)
		record(label)
	end
end

local function stock(...)
	local have = {}
	for _, id in { ... } do
		have[id] = (have[id] or 0) + 1
	end
	return have, function(id)
		return have[id] or 0
	end
end
local function lowest()
	local low = math.huge
	for _, part in World.workspace.HotzoneBenchGun:GetDescendants() do
		if part:IsA("BasePart") then
			local cf, half = at:ToObjectSpace(part.CFrame), part.Size / 2
			low = math.min(low, cf.Y - math.abs(cf.RightVector.Y) * half.X - math.abs(cf.UpVector.Y) * half.Y - math.abs(cf.LookVector.Y) * half.Z)
		end
	end
	return low
end
-- Where the pieces of the finished gun are, round the gun's own body.
local function matches(id, mods)
	local want, root = {}, World.workspace.HotzoneBenchGun
	local gun
	for _, placed in WeaponParts.build(id, mods) do
		if not gun and placed.group == "Body" then
			gun = root:FindFirstChild("Body").CFrame * placed.at:Inverse()
		end
		table.insert(want, placed)
	end
	for _, placed in want do
		local goal, found = gun * placed.at, false
		for _, part in root:GetDescendants() do
			if part:IsA("BasePart") and (part.CFrame.Position - goal.Position).Magnitude < 0.02 and part.CFrame.LookVector:Dot(goal.LookVector) > 0.99 then
				found = true
			end
		end
		if not found then
			return false
		end
	end
	return true
end

-- Every part of every gun, there and back.
for gun, list in Parts.Guns do
	local stack = { uid = 1, id = gun, n = 1 }
	local _, count = stock(table.unpack(list))
	BenchGun.open(CF.new())
	BenchGun.show(stack, nil, nil, count)
	run(0.6)
	Check.that(matches(gun, nil), `{gun} lies on the table as it is`)
	local low = lowest()
	Check.that(math.abs(low) < 0.02, `{gun} and its parts touch the table ({low})`)
	for _, id in list do
		local slot = Parts.Types[id].slot
		local have, left = stock(table.unpack(list))
		BenchGun.show(stack, id, slot, left)
		Check.that(BenchGun.moving(), `{id} is picked up`)
		local under = 0
		for _ = 1, 40 do
			run(FRAME)
			under = math.min(under, lowest())
		end
		Check.that(under > -0.1, `{id} does not go through the table under a {gun} ({under})`)
		stack.mods = { [slot] = id }
		have[id] -= 1
		BenchGun.show(stack, id, slot, left)
		run(1.6)
		Check.that(not BenchGun.moving() and matches(gun, stack.mods), `{id} sits on the {gun} as in the hands`)
		stack.mods = nil
		have[id] += 1
		BenchGun.show(stack, nil, nil, left)
		run(1.6)
		Check.that(matches(gun, nil), `and comes off the {gun} again`)
	end
	BenchGun.close()
	Check.that(not World.workspace:FindFirstChild("HotzoneBenchGun"), "nothing stays behind")
end

-- One part for another, and a change of mind halfway.
local rifle = { uid = 7, id = "AssaultRifle", n = 1, mods = { Muzzle = "OilCan" } }
local have, count = stock("Suppressor")
BenchGun.show(rifle, "Suppressor", "Muzzle", count)
run(0.2)
rifle.mods, have.Suppressor, have.OilCan = { Muzzle = "Suppressor" }, 0, 1
BenchGun.show(rifle, "Suppressor", "Muzzle", count)
run(0.3)
rifle.mods, have.Suppressor, have.OilCan = { Muzzle = "OilCan" }, 1, 0
BenchGun.show(rifle, "OilCan", "Muzzle", count)
run(2.5)
Check.that(matches("AssaultRifle", rifle.mods), "a change of mind halfway ends well")
-- Something that is not owned is only a ghost.
BenchGun.show(rifle, "Scope", "Optic", count)
run(1)
local scope = World.workspace.HotzoneBenchGun:FindFirstChild("Scope")
Check.that(scope and scope:GetChildren()[1].Transparency > 0.3, "a part to buy is see-through")
have.Scope = 1
BenchGun.show(rifle, "Scope", "Optic", count)
Check.equal(scope:GetChildren()[1].Transparency, 0, "and solid once it is bought")
BenchGun.close()

if dump then
	-- The film: a rifle is laid down and built up.
	table.clear(frames)
	local gun = process.env.BENCH_GUN or "AssaultRifle"
	local order = (process.env.BENCH_PARTS or "Suppressor,RedDot,VerticalGrip,LongMagazine,Flashlight,StockPad"):split(",")
	local film = { uid = 9, id = gun, n = 1 }
	local left, number = stock(table.unpack(order))
	left.OilCan = 1
	local eye = at * CF.new(-9, 2.2, 0)
	BenchGun.open(CF.lookAt(eye.Position, at.Position))
	BenchGun.show(film, nil, nil, number)
	record("start")
	run(1.2, "lay down")
	for _, id in order do
		local slot = Parts.Types[id].slot
		BenchGun.show(film, id, slot, number)
		run(1, `pick {id}`)
		local mods = table.clone(film.mods or {})
		mods[slot] = id
		film.mods = mods
		left[id] -= 1
		BenchGun.show(film, id, slot, number)
		run(1.1, `fit {id}`)
	end
	BenchGun.show(film, nil, nil, number)
	run(1, "done")
	local models = {}
	for _, folder in { "Weapons", "Attachments" } do
		for _, child in World.game:GetService("ReplicatedStorage")[folder]:GetDescendants() do
			if child:IsA("BasePart") and (folder == "Attachments" or child.Parent.Name == gun) then
				models[child.Name] = { at = numbers(child.CFrame), size = { child.Size.X, child.Size.Y, child.Size.Z } }
			end
		end
	end
	fs.writeFile(dump, serde.encode("json", { gun = gun, marker = numbers(at), models = models, frames = frames, eye = numbers(CF.new(V3.new())) }))
end
for _, err in World.errors do
	Check.that(false, err)
end
Check.finish("bench")
