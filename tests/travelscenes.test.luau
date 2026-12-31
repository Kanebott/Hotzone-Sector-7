-- The rides to the maps and home again (Config/Travel, Controllers/TravelStage): every map and both ways, as numbers,
-- and one real scene built and torn down on a client.
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local Check = require("./check")
local World = require("./world")

local V3 = roblox.Vector3
World.mount(process.args[1])
World.flat = true
local run = World.startServer()
World.advance(1)
local player = World.join()
World.localPlayer = player
World.game:GetService("Players").LocalPlayer = player
local client = World.side(false)
local ReplicatedStorage = World.game:GetService("ReplicatedStorage")
local scripts = World.game:GetService("StarterPlayer").StarterPlayerScripts.Client
local Travel = client(ReplicatedStorage.Shared.Config.Travel)
local Blocks = client(ReplicatedStorage.Shared.Config.Blocks)
local Stage = client(scripts.Controllers.TravelStage)

local MAPS = { "ResidentialNorth", "Hospital", "Factory", "School", "Station", "Market", "Military", "Sewers" }
local RANGE = { Leave = { 8, 9 }, Arrive = { 5, 6 } }
local FRAME = 1 / 30

local seen = {}
local function once(kind, value, map)
	local key = `{kind} {value}`
	Check.that(not seen[key], `{map} has its own {kind}, not that of {seen[key]}`)
	seen[key] = map
end

for _, map in MAPS do
	local ride = Travel.Maps[map]
	Check.that(ride and Blocks.Pool[map], `{map} has a ride`)
	once("vehicle", ride.vehicle, map)
	for _, mode in { "Leave", "Arrive" } do
		local way = if mode == "Leave" then ride.leave else ride.arrive
		local long = Travel.seconds(map, mode)
		Check.that(long >= RANGE[mode][1] - 0.001 and long <= RANGE[mode][2] + 0.001, `{map} {mode} takes {long} s`)
		once("title", way.title, map)
		local camera = {}
		for _, shot in way.shots do
			table.insert(camera, `{shot.eye} {shot.look} {shot.toEye} {shot.toLook}`)
		end
		once("camera path", table.concat(camera, " / "), map)

		-- Frame by frame
		local before = Stage.pose(map, mode, 0)
		local fastest, jump, walkedMoving = 0, 0, false
		for step = 1, math.ceil(long / FRAME) do
			local t = math.min(long, step * FRAME)
			local now = Stage.pose(map, mode, t)
			for index, doll in now.dolls do
				local old = before.dolls[index]
				local moved = (doll.cf.Position - old.cf.Position).Magnitude
				if not doll.seated and not old.seated and doll.gait ~= "Hop" and old.gait ~= "Hop" then
					fastest = math.max(fastest, moved / FRAME)
					jump = math.max(jump, moved)
				elseif doll.seated ~= old.seated then
					jump = math.max(jump, if (now.ride.Position - before.ride.Position).Magnitude < 0.05 then moved else 0)
				end
				-- Nobody gets in or out while it drives.
				if not doll.seated and (now.ride.Position - before.ride.Position).Magnitude > 0.05 and doll.gait == "Hop" then
					walkedMoving = true
				end
			end
			before = now
		end
		Check.that(fastest <= 16, `{map} {mode}: nobody runs faster than 16 studs/s ({fastest})`)
		Check.that(jump <= 1, `{map} {mode}: nobody jumps between two frames ({jump})`)
		Check.that(not walkedMoving, `{map} {mode}: nobody climbs in or out of a moving ride`)

		local first, last = Stage.pose(map, mode, 0), Stage.pose(map, mode, long)
		local pivot = roblox.CFrame.new(ride.at) * roblox.CFrame.Angles(0, math.rad(ride.yaw), 0)
		if mode == "Leave" then
			local earlier = Stage.pose(map, mode, long - 0.5)
			for index, doll in last.dolls do
				local seat = ride.seats[index]
				Check.that(doll.seated, `{map}: doll {index} is in the ride at the end`)
				local local_ = last.ride:PointToObjectSpace(doll.cf.Position)
				Check.that((local_ - seat.at).Magnitude < 0.01, `{map}: doll {index} sits in its seat`)
				Check.that(
					math.abs(local_.X) <= ride.size.X / 2 and math.abs(local_.Z) <= ride.size.Z / 2,
					`{map}: the seat of doll {index} is inside the ride`
				)
				local then_ = earlier.ride:PointToObjectSpace(earlier.dolls[index].cf.Position)
				Check.that((then_ - local_).Magnitude < 0.01, `{map}: doll {index} moves with the ride`)
				Check.that(not first.dolls[index].seated and first.dolls[index].cf.Position.Y == 0, `{map}: doll {index} starts on the ground`)
			end
			Check.that((last.ride.Position - pivot.Position).Magnitude >= 40, `{map}: the ride has left`)
		else
			Check.that((last.ride.Position - pivot.Position).Magnitude < 0.01, `{map}: the ride stands at its place`)
			Check.that((first.ride.Position - pivot.Position).Magnitude > 20, `{map}: and came from afar`)
			for index, doll in last.dolls do
				Check.that(first.dolls[index].seated, `{map}: doll {index} arrives in the ride`)
				Check.that(doll.gait == "Stand" and not doll.seated, `{map}: doll {index} stands at the end ({doll.gait})`)
				Check.near(doll.cf.Position.Y, 0, 0.01, `{map}: doll {index} is on the ground`)
			end
		end
	end
	-- One boards alone.
	local alone = Stage.pose(map, "Leave", 0, nil, 1)
	Check.equal(#alone.dolls, 1, `{map}: one doll for one player`)
end

-- A real scene, without and with the model file ---------------------------------------------------------------
local folder = ReplicatedStorage:FindFirstChild("Travel")
if folder then
	folder.Parent = nil
end
local function stages()
	local count = 0
	for _, child in World.workspace:GetChildren() do
		if child.Name == "TravelStage" then
			count += 1
		end
	end
	return count
end
local party = {}
for id = 1, 6 do
	party[id] = { id = id + 100, name = `Other{id}` }
end
table.insert(party, { id = player.UserId, name = "Me" })
for _, map in MAPS do
	for _, mode in { "Leave", "Arrive" } do
		local ok, stage = pcall(Stage.build, map, mode, party)
		Check.that(ok, `{map} {mode} is built from parts without the model file: {stage}`)
		if not ok then
			continue
		end
		local built = World.workspace:FindFirstChild("TravelStage")
		local dolls = 0
		for _, child in built:GetChildren() do
			if child.Name:match("^Doll") then
				dolls += 1
			end
		end
		Check.equal(dolls, 4, `{map}: four dolls at most`)
		Check.that(built:FindFirstChild(`Doll{player.UserId}`), `{map}: the own one among them`)
		for _, t in { 0, 2, 4.5, 6, Travel.seconds(map, mode) } do
			local updated, err = pcall(stage.update, t)
			Check.that(updated, `{map} {mode} at {t}: {err}`)
		end
		stage.destroy()
		Check.equal(stages(), 0, `{map} {mode}: everything is gone afterwards`)
	end
end
Check.equal(Stage.order(party)[1].id, player.UserId, "the own player is the first doll")

-- With the model file, every map it has is built from it.
local fs = require("@lune/fs")
if fs.isFile("assets/travel/Travel.rbxm") then
	local function convert(source, parent)
		local made = World.new(source.ClassName, { Name = source.Name })
		if source:IsA("BasePart") then
			made.CFrame, made.Size = source.CFrame, source.Size
		end
		for _, child in source:GetChildren() do
			convert(child, made)
		end
		made.Parent = parent
		return made
	end
	local real = convert(roblox.deserializeModel(fs.readFile("assets/travel/Travel.rbxm"))[1], nil)
	real.Name = "Travel"
	real.Parent = ReplicatedStorage
	for _, found in real:GetChildren() do
		local map = found.Name
		Check.that(Travel.Maps[map], `the model {map} is a map`)
		local body = found:FindFirstChild("Ride")
		Check.that(body and body:FindFirstChild("Pivot"), `{map} has a Ride with its Pivot`)
		if body and body:FindFirstChild("Pivot") then
			local at = body:FindFirstChild("Pivot").CFrame.Position
			Check.that((at - Travel.Maps[map].at).Magnitude < 0.1, `{map}: the model's Pivot is where Config/Travel has it ({at})`)
			for _, child in body:GetChildren() do
				if child.Name:match("^Door") then
					Check.that(Travel.Maps[map].doors[child.Name], `{map}: Config/Travel knows {child.Name}`)
				end
				if child.Name:match("^Door") or child.Name:match("^Spin") then
					Check.that(child:FindFirstChild("Axis"), `{map}: {child.Name} has an Axis`)
				end
			end
		end
		for _, mode in { "Leave", "Arrive" } do
			local ok, stage = pcall(Stage.build, map, mode, party)
			Check.that(ok, `{map} {mode} is built from the model: {stage}`)
			if ok then
				local updated, err = pcall(stage.update, Travel.seconds(map, mode))
				Check.that(updated, `{map} {mode}: {err}`)
				stage.destroy()
			end
		end
	end
	real.Parent = nil
end

-- Through the cutscene itself: order, play to the end, clean up.
local Cinematic = client(scripts.Controllers.Cinematic)
Cinematic.start(function()
	return false
end)
local Net = client(ReplicatedStorage.Shared.Net)
local order = Net.event("Cutscene").OnClientEvent
local function play(seconds)
	for _ = 1, math.ceil(seconds / 0.1) do
		World.advance(0.1)
		World.frame()
	end
end
order.fire({ kind = "Leave", gate = 1, block = "School", party = { { id = player.UserId, name = "Me" } } })
play(1)
Check.equal(stages(), 1, "leaving for a map shows its stage")
Check.that(World.workspace.CurrentCamera.CFrame.Position.Y > 2900, "with the camera there")
play(Travel.seconds("School", "Leave"))
Check.equal(stages(), 0, "which goes when the scene ends")
Check.that(player:GetAttribute("Cutscene") == nil, "and so does the cutscene")
order.fire({ kind = "Leave", gate = 1, block = "Hospital" })
play(1)
order.fire({ kind = "Leave", gate = 1, block = "Market" })
play(1)
Check.equal(stages(), 1, "a new scene takes the old stage away")
play(10)
Check.equal(stages(), 0, "and leaves nothing")

for _, err in World.errors do
	Check.that(false, err)
end
Check.finish("travelscenes")
