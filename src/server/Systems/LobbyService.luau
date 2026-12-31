--!strict
-- The depot players walk around in between runs: the building, spawning, and what stands in it.
-- The attribute "Place" on a player says where their character is: "Lobby", "Sector", or nil while it loads.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local Shared = ReplicatedStorage.Shared
local Game = require(Shared.Config.Game)
local NetService = require(script.Parent.Parent.Services.NetService)

local AT = CFrame.new(0, 0, 4000) -- far from the block, which stands on the origin
local FALLEN = 60 -- studs below the floor
local WATCH = 1

local LobbyService = {}

local markers: { [string]: { BasePart } } = {}
local here: { [Player]: boolean } = {}
local spawning: { [Player]: boolean } = {}
local built = false

local function build(): Model
	local folder = ServerStorage:FindFirstChild("Lobby") :: Instance
	local real = folder:FindFirstChild("Depot7")
	return if real then real:Clone() :: Model else (require(folder:FindFirstChild("Placeholder") :: ModuleScript) :: any)()
end

local function prompt(name: string, action: string, object: string, hold: number?)
	local parts: { BasePart } = markers[name] or {}
	for _, part in parts do
		local made = Instance.new("ProximityPrompt")
		made.Name = `Open{name}`
		made.Style = Enum.ProximityPromptStyle.Custom
		made.ActionText = action
		made.ObjectText = object
		made.HoldDuration = hold or 0
		made.MaxActivationDistance = Game.InteractDistance + 2
		made.RequiresLineOfSight = false
		made:SetAttribute("Opens", name)
		made.Parent = part
	end
end

function LobbyService.marker(kind: string, name: string?): BasePart?
	local parts: { BasePart } = markers[kind] or {}
	for _, part in parts do
		if not name or part.Name == name then
			return part
		end
	end
	return nil
end

function LobbyService.origin(): CFrame
	return AT
end

function LobbyService.isHere(player: Player): boolean
	return here[player] == true
end

local function pick(kind: string): CFrame
	local spots = markers[kind] or markers.Spawns
	local spot = spots[math.random(#spots)]
	return spot.CFrame + Vector3.new(0, 3.5, 0)
end

-- A spot on a gate's pad.
local function onPad(gate: number): CFrame
	local pad = LobbyService.marker("Gates", tostring(gate)) :: BasePart
	local x = (math.random() - 0.5) * (pad.Size.X - 4)
	local z = (math.random() - 0.5) * (pad.Size.Z - 4)
	return pad.CFrame * CFrame.new(x, 3.5, z)
end

function LobbyService.moveToGate(player: Player, gate: number)
	local character = player.Character
	if here[player] and character then
		character:PivotTo(onPad(gate))
	end
end

function LobbyService.distanceToGate(player: Player, gate: number): number
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	local pad = LobbyService.marker("Gates", tostring(gate))
	if not root or not pad then
		return math.huge
	end
	local offset = pad.CFrame:PointToObjectSpace(root.Position)
	return math.max(math.abs(offset.X) - pad.Size.X / 2, math.abs(offset.Z) - pad.Size.Z / 2, 0)
end

-- Yields. `where` is a marker kind ("Spawns", "Beds") or a gate number, `block` the map they come from.
function LobbyService.spawn(player: Player, where: (string | number)?, block: string?)
	if not built or spawning[player] then
		return
	end
	spawning[player] = true
	here[player] = nil
	local ok, err: any = pcall(function(): any
		-- Coming out of a gate, the hall is ahead.
		local at = if type(where) == "number" then onPad(where) * CFrame.Angles(0, math.pi, 0) else pick(where or "Spawns")
		pcall(function()
			player:RequestStreamAroundAsync(at.Position, 5)
		end)
		if player.Parent ~= Players then
			return nil
		end
		local old = player.Character
		player:LoadCharacterAsync()
		local character = player.Character
		if old and old ~= character then
			old:Destroy() -- never two bodies of one player
		end
		if character and character:WaitForChild("HumanoidRootPart", 10) then
			character:PivotTo(at)
			here[player] = true
			player:SetAttribute("Place", "Lobby")
			-- Back from a run: through a gate, or in the ward.
			if type(where) == "number" then
				NetService.send(player, "Cutscene", { kind = "Return", gate = where, block = block })
			elseif where == "Beds" then
				NetService.send(player, "Cutscene", { kind = "Return", died = true })
			end
		end
		return nil
	end)
	spawning[player] = nil
	if not ok and player.Parent == Players then
		warn(`[Lobby] spawn failed: {err}`)
	end
end

-- The character is about to be replaced by the one in the block.
function LobbyService.takeOut(player: Player)
	here[player] = nil
	player:SetAttribute("Place", "Sector")
end

function LobbyService.leave(player: Player)
	here[player] = nil
	spawning[player] = nil
end

function LobbyService.start()
	local model = build()
	model.Name = "Lobby"
	for _, folder in (model:FindFirstChild("Markers") :: Instance):GetChildren() do
		local list: { BasePart } = {}
		for _, part in folder:GetChildren() do
			if part:IsA("BasePart") then
				part.Transparency = 1
				part.Anchored = true
				part.CanCollide = folder.Name == "Walls"
				part.CanTouch = false
				part.CanQuery = false
				table.insert(list, part)
			end
		end
		markers[folder.Name] = list
	end
	local light = model:FindFirstChild("Lighting")
	if light then
		light.Name = "LookLobby"
		light.Parent = ReplicatedStorage
	end
	model.WorldPivot = CFrame.identity -- otherwise the middle of everything is the pivot
	model:PivotTo(AT)
	-- Always loaded, so nobody waits for the hall. Clients count the parts to know when it is complete.
	model.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	model.Parent = workspace
	prompt("Sell", "Sell what you carry", "Magpie")
	prompt("Buy", "Buy equipment", "Anvil")
	prompt("Arsenal", "Customise the guns you carry", "Weapon Workbench")
	prompt("Medic", "Get treated", "Medic")
	prompt("Lockers", "Open stash", "Stash")
	prompt("Crate", "Open", "Relief Crate", 0.5)
	prompt("Invite", "Invite friends", "Squad Board")
	prompt("Event", "Open", "Dead Signal")
	model:SetAttribute("Size", #model:GetDescendants())
	built = true

	-- Nobody can die here, but characters fall out of the world or get removed.
	task.spawn(function()
		while true do
			task.wait(WATCH)
			for player in table.clone(here) do
				local character = player.Character
				local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
				local humanoid = character and character:FindFirstChildOfClass("Humanoid")
				if not root or not humanoid or humanoid.Health <= 0 or root.Position.Y < AT.Y - FALLEN then
					task.spawn(function()
						LobbyService.spawn(player)
					end)
				end
			end
		end
	end)
end

return LobbyService
