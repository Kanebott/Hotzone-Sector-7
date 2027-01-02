--!strict
-- Developer tools. Every action is checked here against Services/Admins; the client only asks.
--
-- A raid in which they are used counts like any other: spawned items are real and everything can be kept.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Items = require(Shared.Config.Items)
local Mutants = require(Shared.Config.Mutants)
local Inventory = require(Shared.Logic.Inventory)
local Types = require(Shared.Types)
local Admins = require(script.Parent.Parent.Services.Admins)
local NetService = require(script.Parent.Parent.Services.NetService)
local DataService = require(script.Parent.Parent.Services.DataService)
local MovementGuard = require(script.Parent.MovementGuard)
local MutantService = require(script.Parent.MutantService)
local RunEnd = require(script.Parent.RunEnd)
local Runs = require(script.Parent.Runs)

type Stack = Types.Stack

local SPEEDS = { 1, 2, 4, 8 }
local MAX_GIVE = 500
local MAX_SPAWN = 10
local MAX_ALIVE = 150
local TOGGLES = { fly = "AdminFly", noclip = "AdminNoclip", god = "AdminGod", ghost = "AdminGhost", esp = "AdminEsp" }

type State = { fly: boolean?, noclip: boolean?, god: boolean?, ghost: boolean?, esp: boolean?, speed: number? }

local AdminService = {}

local states: { [Player]: State } = {}

local function note(player: Player, text: string)
	NetService.send(player, "AdminNote", text)
end

-- Puts the switches of a developer onto their run.
local function apply(run: Runs.Run, state: State)
	local speed = state.speed or 1
	run.god = state.god
	run.ghost = state.ghost
	run.free = state.fly or state.noclip or speed > 1
	local boost = if speed > 1 then speed else nil
	if run.boost ~= boost then
		run.boost = boost
		Runs.applySpeed(run)
	end
	if run.god then
		run.rad, run.stunnedUntil, run.pull = 0, 0, nil
	end
end

local function rootOf(player: Player): BasePart?
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	return if root and root:IsA("BasePart") then root else nil
end

local function move(player: Player, point: Vector3): boolean
	local root = rootOf(player)
	if not root or not root.Parent then
		return false
	end
	pcall(function()
		player:RequestStreamAroundAsync(point, 3)
	end)
	local character = player.Character
	if not character then
		return false
	end
	local run = Runs.get(player)
	character:PivotTo(CFrame.new(point) * root.CFrame.Rotation)
	if run then
		MovementGuard.reset(run)
	end
	return true
end

-- Both in the depot or both in the block.
local function together(a: Player, b: Player): boolean
	return (Runs.get(a) ~= nil) == (Runs.get(b) ~= nil)
end

local function give(target: Player, id: string, count: number): (boolean, string?)
	local run = Runs.get(target)
	local item = Items[id]
	if not run then
		return false, "NotReady"
	end
	if not item then
		return false, "NotAllowed"
	end
	Inventory.add(run.items, run.nextUid, id, math.clamp(count, 1, if item.stack > 1 then MAX_GIVE else 5))
	Runs.checkHeld(run)
	Runs.sync(run)
	note(target, `Developer item: {item.name}.`)
	return true, nil
end

local function spawnMutants(player: Player, kind: string, point: Vector3, count: number): (boolean, string?)
	if not Runs.get(player) then
		return false, "NotReady"
	end
	if not Mutants.Types[kind] then
		return false, "NotAllowed"
	end
	local alive = 0
	for _ in MutantService.all() do
		alive += 1
	end
	count = math.clamp(count, 1, MAX_SPAWN)
	if alive + count > MAX_ALIVE then
		return false, "Full"
	end
	MutantService.spawn(kind, point, count)
	return true, nil
end

local function act(player: Player, action: string, userId: number, value: string, point: Vector3, count: number): (boolean, string?)
	local state: State = states[player] or ({} :: State)
	states[player] = state
	local target = if userId == 0 then player else Players:GetPlayerByUserId(userId)
	if not target then
		return false, "NotAllowed"
	end

	local attribute = (TOGGLES :: { [string]: string })[action]
	if attribute then
		local on = not (state :: any)[action]
		;(state :: any)[action] = on or nil
		player:SetAttribute(attribute, on or nil)
		if action == "noclip" and on and not state.fly then
			state.fly = true -- without a floor there is nothing to walk on
			player:SetAttribute("AdminFly", true)
		elseif action == "fly" and not on and state.noclip then
			state.noclip = nil
			player:SetAttribute("AdminNoclip", nil)
		end
	elseif action == "speed" then
		local speed = table.find(SPEEDS, count) and count or 1
		state.speed = if speed > 1 then speed else nil
		player:SetAttribute("AdminSpeed", state.speed)
	elseif action == "heal" then
		local run = Runs.get(target)
		local humanoid = target.Character and target.Character:FindFirstChildOfClass("Humanoid")
		if not humanoid or humanoid.Health <= 0 then
			return false, "NotReady"
		end
		if run then
			run.rad, run.stunnedUntil, run.slowedUntil = 0, 0, 0
		end
		humanoid.Health = humanoid.MaxHealth
	elseif action == "tp" then
		if not move(player, point) then
			return false, "NotReady"
		end
	elseif action == "goto" or action == "bring" then
		local who, to = target, player
		if action == "goto" then
			who, to = player, target
		end
		local root = rootOf(to)
		if who == to or not root or not together(who, to) then
			return false, "NotAllowed"
		end
		if not move(who, root.Position + root.CFrame.RightVector * 4) then
			return false, "NotReady"
		end
	elseif action == "kill" or action == "kick" then
		if Admins[target.UserId] then
			return false, "NotAllowed"
		end
		if action == "kick" then
			-- What they carried goes back to them: a developer's kick is not a death.
			local run = Runs.all()[target]
			if run then
				RunEnd.refund(run)
			end
			target:Kick("A developer removed you from the server.")
		else
			local humanoid = target.Character and target.Character:FindFirstChildOfClass("Humanoid")
			if not humanoid or not Runs.get(target) then
				return false, "NotReady"
			end
			humanoid.Health = 0
		end
	elseif action == "give" then
		return give(target, value, count)
	elseif action == "mutant" then
		return spawnMutants(player, value, point, count)
	elseif action == "clear" then
		note(player, `{MutantService.killAll()} monsters removed.`)
	elseif action == "time" then
		if value ~= "Day" and value ~= "Night" and value ~= "Auto" then
			return false, "NotAllowed"
		end
		workspace:SetAttribute("TimeOfDay", if value == "Auto" then nil else value)
	else
		return false, "NotAllowed"
	end

	local run = Runs.get(player)
	if run then
		apply(run, state)
	end
	return true, nil
end

function AdminService.start()
	NetService.on("Admin", function(player, action: string, userId: number, value: string, point: Vector3, count: number)
		if not Admins[player.UserId] then
			warn(`[Admin] refused {player.Name} ({player.UserId}): {action}`)
			return false, "NotAllowed"
		end
		local ok, code = act(player, action, userId, value, point, count)
		if ok then
			print(`[Admin] {player.Name} ({player.UserId}): {action} {userId} {value} {count}`)
			return true, nil
		end
		return false, code
	end)

	local function join(player: Player)
		if Admins[player.UserId] then
			player:SetAttribute("Admin", true) -- only tells the client to show the panel
		end
	end
	Players.PlayerAdded:Connect(join)
	for _, player in Players:GetPlayers() do
		join(player)
	end
	Players.PlayerRemoving:Connect(function(player)
		states[player] = nil
	end)
	task.spawn(function()
		while true do
			task.wait(0.1)
			for player, state in states do
				local run = Runs.get(player)
				if run then
					apply(run, state)
				end
			end
		end
	end)
end

return AdminService
