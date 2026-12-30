-- Runs the server systems on the real geometry of every block: spawning, mutants, anomalies, every way out.
-- Solid parts are plain boxes here, and there is no pathfinding: mutants only walk where they see their goal.
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local Check = require("./check")
local World = require("./world")

local V3, CF = roblox.Vector3, roblox.CFrame
World.mount(process.args[1])
local Blocks = World.side(true)(World.game:GetService("ReplicatedStorage").Shared.Config.Blocks)
local storage = World.game:GetService("ServerStorage").Blocks
local cells, models = {}, {}
for id, block in Blocks.Pool do
	if block.weight > 0 then
		cells[id] = World.addBlock(id)
		models[id] = storage[id]
	end
end

local run = World.startServer()
local server = World.game:GetService("ServerScriptService").Server
local shared = World.game:GetService("ReplicatedStorage").Shared
local Runs = run(server.Systems.Runs)
local BlockLoader = run(server.Systems.BlockLoader)
local MutantService = run(server.Systems.MutantService)
local ExtractionService = run(server.Systems.ExtractionService)
local NoiseService = run(server.Systems.NoiseService)
local AnomalyService = run(server.Systems.AnomalyService)
local Mutants = run(shared.Config.Mutants)
local Items = run(shared.Config.Items)
local Loot = run(shared.Logic.Loot)
local MapIntel = run(shared.Logic.MapIntel)
local LootService = run(server.Systems.LootService)
local RadiationService = run(server.Systems.RadiationService)
local Containers = run(shared.Config.Containers)
local worth, small = {}, {}
local furnished = false
local Extraction = run(shared.Config.Extraction)
World.advance(1)

-- The pool ------------------------------------------------------------------------------------------------
local seen = {}
for _ = 1, 150 do
	BlockLoader.unload()
	seen[(BlockLoader.load())] = true
end
for id in models do
	Check.that(seen[id], `{id} comes up in the draw`)
end
Check.equal(seen.Placeholder, nil, "the test block is not drawn any more")

-- Each block, from deploying to every way out ---------------------------------------------------------------
local mutantStep = MutantService.step
MutantService.step = function() end -- stepped by hand below
run(server.Systems.MovementGuard).step = function() end -- the player is carried around here
local function floor(position, up, down)
	return World.raycast(position + V3.new(0, up, 0), V3.new(0, -up - down, 0))
end
-- A floor up to 60 studs away in a straight line from here: across the room, the street or a pit.
local function placeInSight(at)
	for _ = 1, 30 do
		local angle = math.random() * 2 * math.pi
		local way = V3.new(math.cos(angle), 0, math.sin(angle)) * (20 + math.random() * 40)
		local eye = at + V3.new(0, 3, 0)
		local ground = floor(eye + way, 0, 40)
		if not World.raycast(eye, way) and ground and not World.raycast(ground.Position, V3.new(0, 5, 0)) then
			return ground.Position
		end
	end
	return at
end
local function only(id)
	for other, model in models do
		model.Parent = if other == id then storage else nil
	end
	World.raycast = function(from, reach)
		return World.castInto(cells[id], from, reach)
	end
end
local player = World.join()
World.enter(player)
World.advance(1)
World.request(player, "ClientReady")

local ids = {}
for id in models do
	table.insert(ids, id)
end
table.sort(ids)
BlockLoader.unload()
only(ids[1])

for index, id in ids do
	if index == 1 then
		-- The server already drew a block at the start: one short run brings the wanted one.
		World.request(player, "RequestDeploy", { rookie = true, items = {} })
		Runs.get(player).humanoid.Health = 0
		World.advance(30)
	end
	local block = World.workspace:FindFirstChild(id)
	Check.that(block, `{id} is in the world after the reset`)
	if not block then
		break
	end
	only(id)
	Check.equal(player.received.MatchSync.block, id, "the client is told")
	local markers = {}
	for _, folder in block.Markers:GetChildren() do
		markers[folder.Name] = folder:GetChildren()
	end
	local atmospheres = 0
	for _, child in World.game:GetService("ReplicatedStorage").LookBlock:GetChildren() do
		atmospheres += if child.ClassName == "Atmosphere" then 1 else 0
	end
	Check.equal(atmospheres, 1, `{id}: one Atmosphere`)

	for _, spawn in markers.PlayerSpawns do
		local root = spawn.Position + V3.new(0, spawn.Size.Y / 2 + 3.5, 0)
		Check.that(floor(root, 0, 6), `{id}: {spawn.Name} has a floor`)
		Check.that(not World.raycast(root - V3.new(0, 2, 0), V3.new(0, 4.5, 0)), `{id}: {spawn.Name} has headroom`)
	end
	for _, spot in markers.Anomalies do
		Check.that(floor(spot.Position, 0, 6), `{id}: {spot.Name} floats close to the floor`)
	end

	-- The map marks loot where a container stands, and every way down is a stairs that can be walked.
	local spots, areas = {}, {}
	for _, container in markers.Containers do
		local kind = Containers.Types[container:GetAttribute("Type")]
		if not kind.furniture then -- the server leaves furniture out too
			table.insert(spots, (if container:IsA("Model") then container.PrimaryPart else container).Position)
		end
	end
	for _, zone in markers.RadZones do
		table.insert(areas, { name = zone.Name, cframe = zone.CFrame, size = zone.Size, level = "Green" })
	end
	for _, loot in MapIntel.build(areas, spots, {}).loot do
		Check.that(table.find(spots, loot.position), `{id}: the loot marker of {loot.name} is on a container`)
	end
	Check.that(#(markers.Entrances or {}) >= 2, `{id}: has ways down`)

	-- What the real containers of this map are worth, over many runs.
	-- Furniture is counted apart, because every map has a different share of it.
	local rolled, count, runs = 0, 0, 100
	local found, pieces = 0, 0
	local container = Loot.container
	Loot.container = function(type, level, danger, random)
		Check.equal(danger, Blocks.Pool[id].danger, `{id}: loot knows the danger of the map`)
		local rolls = container(type, level, danger, random)
		local sum = 0
		for _, roll in rolls do
			sum += Items[roll.id].value * roll.n
		end
		if Containers.Types[type].furniture then
			found, pieces = found + sum, pieces + 1
		else
			rolled, count = rolled + sum, count + 1
		end
		return rolls
	end
	for _ = 1, runs do
		RadiationService.setup(markers)
		LootService.setup(markers)
	end
	Loot.container = container
	local danger = Blocks.Pool[id].danger
	worth[danger] = worth[danger] or {}
	worth[danger][id] = rolled / count
	small[danger] = small[danger] or {}
	small[danger][id] = found / pieces
	furnished = furnished or pieces > 0
	if process.env.SHOW_LOOT then
		print(string.format("%s (%d): %d containers, %.0f rubles each, %d pieces of furniture, %.0f rubles each, %.0f in the whole map", id, danger, count / runs, rolled / count, pieces / runs, found / pieces, (rolled + found) / runs))
	end

	-- Every kind at every spawn point, with a player in sight who keeps moving and makes noise.
	Check.that(World.request(player, "RequestDeploy", { rookie = true, items = {} }), `{id}: deploy`)
	local me = Runs.get(player)
	MutantService.setup({ MutantSpawns = {} })
	AnomalyService.setup({})
	ExtractionService.setup({})
	local travelled = 0
	for _, spot in markers.MutantSpawns do
		local at = spot.Position - V3.new(0, spot.Size.Y / 2, 0)
		Check.that(floor(at, 3.5, 4), `{id}: {spot.Name} has a floor`)
		for kind in Mutants.Types do
			local wanted = spot:GetAttribute("Type")
			if wanted and wanted ~= kind then
				continue
			end
			MutantService.clear()
			MutantService.spawn(kind, at, if kind == "PackHunter" then 3 else 1)
			local worst, problem, before = 0, nil, {}
			for tick = 1, 250 do
				if tick % 50 == 1 then
					me.root.CFrame = CF.new(placeInSight(at) + V3.new(0, 3, 0))
				end
				me.humanoid.Health, me.rad = 100, 0
				if tick % 50 == 1 then
					NoiseService.emit(me.root.Position, 200)
				end
				World.advance(0.1)
				mutantStep(0.1, 0)
				for _, mutant in MutantService.all() do
					local hit = floor(mutant.position, 0.5, 60)
					local gap = if hit then mutant.position.Y - hit.Position.Y else 60
					local old = before[mutant.id]
					before[mutant.id] = mutant.position
					travelled += if old then (old - mutant.position).Magnitude else 0
					local drop = if old then old.Y - mutant.position.Y else 0
					if mutant.mode ~= "buried" and math.max(gap, drop) > worst then
						worst, problem = math.max(gap, drop), mutant.position
					end
				end
			end
			Check.that(worst < 4.5, `{id}: a {kind} from {spot.Name} is {worst} studs above the floor at {problem}`)
		end
	end
	-- The real director for a minute next to a few containers: how many monsters, and how many of them indoors.
	-- In a fresh run, because the one before may be out of time.
	MutantService.clear()
	if Runs.get(player) then
		me.humanoid.Health = 0
	end
	World.advance(30)
	Check.that(World.request(player, "RequestDeploy", { rookie = true, items = {} }), `{id}: deploy again`)
	me = Runs.get(player)
	AnomalyService.setup({})
	ExtractionService.setup({})
	markers = {}
	for _, folder in World.workspace[id].Markers:GetChildren() do
		markers[folder.Name] = folder:GetChildren()
	end
	MutantService.setup(markers)
	local most, inside, visits = 0, 0, 0
	for visit = 1, 12 do -- fewer visits make the average jump around
		local marker = markers.Containers[math.random(#markers.Containers)]
		me.root.CFrame = CF.new((if marker:IsA("Model") then marker.PrimaryPart else marker).Position + V3.new(0, 3, 0))
		MutantService.clear()
		for _ = 1, 240 do
			me.humanoid.Health, me.rad = 100, 0
			World.advance(0.25)
			mutantStep(0.25, 200)
		end
		local alive = 0
		for _, mutant in MutantService.all() do
			alive += 1
			local roof = World.raycast(mutant.position + V3.new(0, 1, 0), V3.new(0, 30, 0))
			inside += if roof then 1 else 0
		end
		most += alive
		visits += 1
	end
	Check.that(most / visits >= 8, `{id}: enough monsters, {most / visits}`)
	Check.that(inside > 0, `{id}: some are indoors`)
	if process.env.SHOW_LOOT then
		print(string.format("%s: %.1f monsters around the player after a minute, %.0f %% indoors", id, most / visits, inside / most * 100))
	end
	Check.that(travelled > 1000, `{id}: the mutants moved, {travelled} studs`)
	MutantService.clear()

	player.received.RunEnded = nil
	-- Every way out works, one run each.
	for number, exit in markers.Extractions do
		if number > 1 then
			World.request(player, "RequestDeploy", { rookie = true, items = {} })
			me = Runs.get(player)
			MutantService.setup({ MutantSpawns = {} })
			AnomalyService.setup({})
		end
		exit = World.workspace[id].Markers.Extractions:GetChildren()[number]
		if number == #markers.Extractions and ids[index + 1] then
			only(ids[index + 1])
		end
		-- The way a run sets them up: every exit has to be open, not only the one that is tested.
		local views = ExtractionService.setup({ Extractions = World.workspace[id].Markers.Extractions:GetChildren() })
		Check.equal(#views, #markers.Extractions, `{id}: all exits are open`)
		local kind = exit:GetAttribute("Kind")
		Check.that(Extraction.Kinds[kind] and Extraction.Reach[kind], `{id}: {kind} has a name and a reach`)
		-- The rim of what looks like the exit counts too, and the street above a tunnel does not.
		local rim = exit.Size / 2 + V3.new(Extraction.Reach[kind], 0, Extraction.Reach[kind])
		for _, side in { V3.new(1, 0, 0), V3.new(-1, 0, 0), V3.new(0, 0, 1), V3.new(0, 0, -1), V3.new(1, 0, 1), V3.new(-1, 0, -1) } do
			me.root.CFrame = CF.new(exit.Position + rim * side)
			ExtractionService.step(me, 0.25)
			Check.that(me.extracting, `{id}: the rim of {exit.Name} counts`)
		end
		me.root.CFrame = CF.new(exit.Position + V3.new(0, if exit.Position.Y < 0 then 15 else 40, 0))
		ExtractionService.step(me, 0.25)
		Check.that(not me.extracting and me.extract == 0, `{id}: not above {exit.Name}`)
		-- Standing on the floor in the middle of the marker.
		local ground = World.castInto(cells[id], exit.Position, V3.new(0, -exit.Size.Y, 0))
		Check.that(ground, `{id}: {exit.Name} has a floor`)
		me.root.CFrame = CF.new((if ground then ground.Position else exit.Position) + V3.new(0, 3, 0))
		for _ = 1, 35 do
			me.humanoid.Health, me.rad = 100, 0
			World.advance(1)
		end
		Check.equal(player.received.RunEnded and player.received.RunEnded.outcome, "Extracted", `{id}: {exit.Name} extracts`)
		player.received.RunEnded = nil
		Check.equal(Runs.get(player), nil, `{id}: {exit.Name} lets the player out`)
		World.advance(30)
	end
end
-- As soon as one map has furniture, all of them need it.
if not furnished then
	print("maps: NOT CHECKED: loot in furniture. The blocks have none; export them again.")
end
for danger = 2, 4 do
	for id, value in worth[danger] do
		for easier, before in worth[danger - 1] do
			Check.that(value > before, `{id} pays more per container ({value}) than {easier} ({before})`)
			if furnished then
				Check.that(small[danger][id] > small[danger - 1][easier], `{id} pays more per piece of furniture than {easier}`)
			end
		end
	end
end
Check.equal(#World.errors, 0, `no script errors {World.errors[1] or ""}`)
Check.finish("maps")
