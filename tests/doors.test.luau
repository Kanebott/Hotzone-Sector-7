-- Every door of every real map: it can be reached and opened from both sides, and the way through is free once it is open.
-- The geometry of World.addBlock has no doors in it, so whatever blocks a doorway here blocks it in the game as well.
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local Check = require("./check")
local World = require("./world")

local V3, CF = roblox.Vector3, roblox.CFrame
World.mount(process.args[1])
World.flat = true
local run = World.startServer()
local server = World.game:GetService("ServerScriptService").Server
local shared = World.game:GetService("ReplicatedStorage").Shared
local Blocks = run(shared.Config.Blocks)
local Runs = run(server.Systems.Runs)
local DoorService = run(server.Systems.DoorService)
run(server.Systems.MutantService).step = function() end
run(server.Systems.MovementGuard).step = function() end -- the player is carried around here
World.advance(1)
local player = World.join()
World.enter(player)
World.advance(1)
World.request(player, "ClientReady")
Check.that(World.request(player, "RequestDeploy", { rookie = true, items = {} }), "deploy")
local me = Runs.get(player)
local triggered = World.game:GetService("ProximityPromptService").PromptTriggered

local total = 0
for id, block in Blocks.Pool do
	if block.weight == 0 then
		continue
	end
	local cells = World.addBlock(id)
	local folder = World.game:GetService("ServerStorage").Blocks[id].Markers:FindFirstChild("Doors")
	local models = if folder then folder:GetChildren() else {}
	Check.that(#models > 0, `{id} has doors`)
	total += #models
	DoorService.clear()
	DoorService.setup({ Doors = models })

	local function cast(from, to)
		return World.castInto(cells, from, to - from)
	end
	local bad = {}
	local function expect(ok, kind, model)
		Check.that(ok, `{id}: {kind}: {model.Name} at {model.PrimaryPart.Position}`)
		if not ok then
			bad[kind] = (bad[kind] or 0) + 1
		end
	end
	local shut = {}
	for _, model in models do
		local leaf = model.PrimaryPart
		local at, size = leaf.CFrame, leaf.Size
		shut[model] = at
		expect(math.abs(at.UpVector.Y) > 0.99, "stands upright", model)
		expect(size.X >= 2.5 and size.X <= 12 and size.Y >= 6 and size.Z <= 1, `has the size of a leaf`, model)
		expect(DoorService.closedAt(at.Position) ~= nil, "a mutant notices it", model)
		for _, side in { -1, 1 } do
			local stand = (at * CF.new(0, 0, side * 2.5)).Position
			local ground = cast(stand, stand - V3.new(0, size.Y / 2 + 3, 0))
			expect(ground ~= nil, "floor on both sides", model)
		end
		-- As wide as a character (2 studs), from the ankles to the head.
		local clear = true
		for _, x in { -1, 0, 1 } do
			for _, height in { 1.5, 3, 4.8 } do
				local offset = -size.Y / 2 + height
				local from, to = (at * CF.new(x, offset, -2)).Position, (at * CF.new(x, offset, 2)).Position
				if cast(from, to) or cast(to, from) then
					clear = false
				end
			end
		end
		expect(clear, "free way through", model)
	end

	-- A player opens each one, from alternating sides.
	for index, model in models do
		local leaf = model.PrimaryPart
		me = Runs.get(player)
		me.humanoid.Health, me.rad = 100, 0
		me.root.CFrame = shut[model] * CF.new(0, 0, if index % 2 == 0 then 2.5 else -2.5)
		triggered.fire(leaf:FindFirstChild("ProximityPrompt"), player)
		expect(leaf.CanCollide == false, "a player can open it", model)
	end
	World.advance(1)
	for _, model in models do
		local leaf, at = model.PrimaryPart, shut[model]
		local half = leaf.Size.X / 2
		expect(((leaf.CFrame * V3.new(-half, 0, 0)) - (at * V3.new(-half, 0, 0))).Magnitude < 0.01, "turns round its hinge", model)
		-- The open leaf leaves room for a body in the middle of the doorway.
		local inLeaf = leaf.CFrame:PointToObjectSpace(at * V3.new(0.5, 0, 0))
		expect(math.abs(inLeaf.X) > half or math.abs(inLeaf.Z) > 1, "opens far enough", model)
	end
	if process.env.SHOW_DOORS then
		print(id, #models)
		for kind, count in bad do
			print("   not:", kind, count)
		end
	end
end
Check.that(total > 1000, `{total} doors`)
Check.equal(#World.errors, 0, `no script errors {World.errors[1] or ""}`)
Check.finish("doors")
