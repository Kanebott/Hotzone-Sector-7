--!strict
-- The only place where a run is settled. Every run ends here exactly once: extracted, died, or refunded.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Zones = require(Shared.Config.Zones)
local Items = require(Shared.Config.Items)
local Progression = require(Shared.Config.Progression)
local Inventory = require(Shared.Logic.Inventory)
local ShopLogic = require(Shared.Logic.Shop)
local SeasonLogic = require(Shared.Logic.Season)
local Quests = require(Shared.Logic.Quests)
local QuestConfig = require(Shared.Config.Quests)
local Types = require(Shared.Types)
local NetService = require(script.Parent.Parent.Services.NetService)
local DataService = require(script.Parent.Parent.Services.DataService)
local EconomyService = require(script.Parent.Parent.Services.EconomyService)
local ProgressionService = require(script.Parent.Parent.Services.ProgressionService)
local Analytics = require(script.Parent.Parent.Services.Analytics)
local Bodies = require(script.Parent.Bodies)
local LootService = require(script.Parent.LootService)
local Runs = require(script.Parent.Runs)

type Stack = Types.Stack

local BODY_SECONDS = 3 -- until a player who died goes home; the body stays
local RECENT_HIT = 5

local RunEnd = {}

-- Called after every run, once the character is gone. Set by Main.
RunEnd.closed = nil :: ((player: Player, died: boolean) -> ())?

-- Blueprints are learned on extraction; one that is already known is paid out instead.
local function keep(player: Player, data: Types.ProfileData, items: { Stack }): { Stack }
	local kept, stored = {}, {}
	for _, stack in items do
		if stack.bound then
			continue
		end
		table.insert(kept, stack)
		local recipe = Items[stack.id].unlocks
		if not recipe then
			table.insert(stored, stack)
		elseif data.progression.blueprints[recipe] then
			EconomyService.change(player, Items[stack.id].value, "Gameplay", stack.id)
		else
			data.progression.blueprints[recipe] = true
		end
	end
	DataService.carry(data, stored)
	return kept
end

-- The body stays for the rest of the match, with everything in it that others can take.
local function layDown(run: Runs.Run, items: { Stack })
	local floor = Bodies.floor(run)
	local ok, body = pcall(Bodies.make, run, floor)
	if not ok then
		warn(`[RunEnd] no body for {run.player.Name}: {body}`) -- the loot is there all the same
	end
	LootService.remains(floor.Position, items, if ok then body else nil)
	if ok and body then
		Bodies.hide(run)
	end
end

local function close(run: Runs.Run, bodySeconds: number, died: boolean)
	Runs.set(run.player, nil)
	run.player:SetAttribute("TestRaid", nil)
	NetService.send(run.player, "ChannelSync", nil)
	NetService.send(run.player, "ContainerSync", nil)
	local character = run.player.Character
	if character then
		task.delay(bodySeconds, function()
			character:Destroy()
		end)
	end
	NetService.send(run.player, "RunSync", nil)
	local closed = RunEnd.closed
	if closed then
		task.delay(bodySeconds, closed, run.player, died)
	end
end

-- What of the loot taken out of the block made it home, in rubles.
local function haul(run: Runs.Run, kept: { Stack }): number
	local left = table.clone(run.found)
	local total = 0
	for _, stack in kept do
		local n = math.min(stack.n, left[stack.id] or 0)
		if n > 0 then
			left[stack.id] -= n
			total += Items[stack.id].value * n
		end
	end
	return total
end

-- Gives back the gear that was taken in, without loot. For failed spawns and server shutdowns.
function RunEnd.refund(run: Runs.Run)
	local data = DataService.get(run.player)
	if not run.open or not data then
		return
	end
	run.open = false
	if data.run then
		DataService.carry(data, data.run.items)
		if data.run.insured then
			ShopLogic.refundInsurance(data.shop)
		end
		data.run = nil
	end
	close(run, 0, false)
	DataService.sync(run.player)
end

function RunEnd.finish(run: Runs.Run, outcome: "Extracted" | "Died", cause: string?)
	local player = run.player
	local data = DataService.get(player)
	if not run.open or not data then
		return
	end
	local extracted = outcome == "Extracted"
	-- A training run that was left, or fell out of the world, counts for nothing and starts over.
	if run.training and not extracted then
		RunEnd.refund(run) -- closes the run itself
		return
	end
	run.open = false -- first of all: whatever goes wrong below, nothing is paid out twice
	if run.training then
		data.tutorial = 1
	end
	local hit = run.lastHit
	if not extracted and not cause then
		cause = if hit and os.clock() - hit.at < RECENT_HIT then hit.cause else "Fall"
	end

	Runs.unload(run)
	local saved = run.items
	local lost: { Stack } = {}
	local returned: string? = nil
	if not extracted then
		saved = {}
		for _, stack in run.items do
			-- Insurance brings the gun back, so it is not left on the body for others as well.
			local insured = stack.uid == run.insured
			if insured then
				returned = stack.id
			end
			table.insert(if insured or table.find(run.pouch, stack.uid) then saved else lost, stack)
		end
	end
	local kept = keep(player, data, saved)
	data.run = nil
	-- Saved, because the way back to the depot may lead to another server.
	data.haul = if extracted and #kept > 0 then kept else nil

	local lootValue = Inventory.value(kept)
	local xp = 0
	if extracted then
		if not run.training and not run.test then
			data.stats.extractions += 1
			if run.searched >= QuestConfig.SearchesForExtract then
				Quests.record(data.quests, os.time(), "extract", 1)
			end
			Quests.record(data.quests, os.time(), "haul", haul(run, kept))
			data.radSickness = data.radSickness or run.rad > Zones.LastingSicknessAt
		end
		xp = if run.test then 0 else Progression.ExtractionXp + math.floor(lootValue * Progression.XpPerLootValue)
		if not run.training then
			Analytics.onboarding(player, "first_extraction_success")
		end
		if data.stats.extractions == 2 and not run.test then
			Analytics.onboarding(player, "loop_2x")
		end
	else
		if not run.test then
			data.stats.deaths += 1
		end
		local dropped = {}
		for _, stack in lost do
			if not stack.bound then
				table.insert(dropped, stack)
			end
		end
		layDown(run, dropped)
	end
	if not run.training and not run.test then
		SeasonLogic.record(data.season, os.time(), {
			runs = 1,
			extractions = if extracted then 1 else 0,
			kills = run.kills,
			containers = run.opened,
			loot = lootValue,
			hotExtracts = if extracted and run.rad >= 50 then 1 else 0,
		})
	end
	if extracted and data.shop.effect ~= "" then
		NetService.sendAll("ExtractFx", { effect = data.shop.effect, position = run.root.Position })
	end
	local levelUps, added = ProgressionService.addXp(player, xp)
	local seconds = os.clock() - run.startedAt
	Analytics.custom(
		player,
		if run.training then "tutorial_done" elseif extracted then "extraction" else "death",
		math.floor(seconds),
		{ cause or "Extracted", `rad_{math.floor(run.rad / 25) * 25}` }
	)

	NetService.send(player, "RunEnded", {
		outcome = outcome,
		cause = cause,
		items = kept,
		lostValue = Inventory.value(lost),
		lootValue = lootValue,
		xp = added + run.xp, -- both with the friends' bonus
		friends = player:GetAttribute("Friends") :: number?,
		levelUps = levelUps,
		kills = run.kills,
		rad = run.rad,
		seconds = seconds,
		sickness = data.radSickness,
		insured = returned,
	} :: Types.Debrief)
	close(run, if extracted then 0 else BODY_SECONDS, not extracted)
	DataService.sync(player)
	DataService.saveNow(player)
end


return RunEnd
