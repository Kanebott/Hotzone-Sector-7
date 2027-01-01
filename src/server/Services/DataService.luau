--!strict
-- Saved player data: session locking and retries by ProfileStore, plus schema versions and crash recovery.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Game = require(Shared.Config.Game)
local Shop = require(Shared.Config.Shop)
local ShopLogic = require(Shared.Logic.Shop)
local Progression = require(Shared.Config.Progression)
local Items = require(Shared.Config.Items)
local Event = require(Shared.Config.Event)
local Tutorial = require(Shared.Config.Tutorial)
local Attachments = require(Shared.Logic.Attachments)
local AmmoConvert = require(Shared.Logic.AmmoConvert)
local Inventory = require(Shared.Logic.Inventory)
local Levels = require(Shared.Logic.Levels)
local Relief = require(Shared.Logic.Relief)
local Quests = require(Shared.Logic.Quests)
local Types = require(Shared.Types)
local ProfileStore = require(script.Parent.Parent.Lib.ProfileStore) :: any
local NetService = require(script.Parent.NetService)

type Data = Types.ProfileData
type Stack = Types.Stack

local VERSION = 3
local MAX_PACKED = 40 -- as many stacks as a departure may list

local TEMPLATE: Data = {
	version = VERSION,
	currencies = { rubles = Game.StartingRubles, artifactDust = 0 },
	inventory = { weapons = {}, armor = {}, consumables = {}, artifacts = {}, misc = {} },
	nextUid = 1,
	progression = { level = 1, xp = 0, blueprints = {}, securePouchSlots = 0, stashTabs = 2, hideoutLevel = 1 },
	loadout = {},
	crafting = {},
	radSickness = false,
	run = nil,
	shop = {
		owned = {},
		charms = {},
		skins = {},
		outfit = "",
		effect = "",
		passes = {},
		policies = 0,
		armed = false,
		insuredDay = 0,
		insuredToday = 0,
		starter = false,
	},
	season = { id = "", points = 0, premium = false, claimed = {}, day = -1, week = -1, progress = {} },
	daily = { lastClaimAt = 0, streak = 0 },
	quests = { day = 0, daily = {}, dailyClaimed = {}, progress = {}, claimed = {} },
	receipts = {},
	settings = {},
	tutorial = 0,
	stats = { firstJoin = 0, sessions = 0, extractions = 0, deaths = 0 },
	cooldowns = { lastDailyClaim = 0, lastContractRefresh = 0 },
	event = { id = "", claimed = 0, lastDay = 0 },
}

-- MIGRATIONS[n] turns data of version n into version n + 1.
local MIGRATIONS: { [number]: (any) -> () } = {
	-- One kind of ammunition per gun.
	[1] = function(data)
		local stash = {}
		for _, bucket in data.inventory do
			table.move(bucket, 1, #bucket, #stash + 1, stash)
		end
		local before = table.clone(stash)
		-- Rubles are added here directly: the profile is not handed out yet, so EconomyService cannot see it.
		data.currencies.rubles += AmmoConvert.apply(stash, data.loadout)
		for _, bucket in data.inventory do
			for index = #bucket, 1, -1 do
				if table.find(before, bucket[index]) and not table.find(stash, bucket[index]) then
					table.remove(bucket, index)
				end
			end
		end
		if data.run then
			data.currencies.rubles += AmmoConvert.apply(data.run.items, {})
		end
		if data.haul then
			AmmoConvert.apply(data.haul, {}) -- only the list the depot shows; the items are in the stash
		end
	end,
	-- Light, medium and heavy instead of a kind for every gun.
	[2] = function(data)
		for _, bucket in data.inventory do
			data.currencies.rubles += AmmoConvert.merge(bucket)
		end
		if data.run then
			data.currencies.rubles += AmmoConvert.merge(data.run.items)
		end
		if data.haul then
			AmmoConvert.merge(data.haul)
		end
	end,
}

local BUCKETS: { [string]: string } = {
	weapon = "weapons",
	armor = "armor",
	mask = "armor",
	headgear = "armor",
	backpack = "armor",
	medicine = "consumables",
	radaway = "consumables",
	filter = "consumables",
	ammo = "consumables",
	artifact = "artifacts",
}
local BUCKET_ORDER = { "weapons", "armor", "consumables", "artifacts", "misc" }

local DataService = {}

ProfileStore.SetConstant("AUTO_SAVE_PERIOD", 120)
local store = ProfileStore.New("PlayerData", TEMPLATE)
local profiles: { [Player]: any } = {}
local travelling: { [Player]: boolean } = {}
local crates: { [Player]: boolean } = {} -- where Roblox allows paid random items

function DataService.get(player: Player): Data?
	local profile = profiles[player]
	return if profile then profile.Data else nil
end

-- New players do the training run before the gates open for them. The attribute SkipTutorial on the workspace turns that off, for tests.
function DataService.needsTraining(player: Player): boolean
	local data = DataService.get(player)
	return data ~= nil and data.tutorial == 0 and not workspace:GetAttribute("SkipTutorial")
end

function DataService.uids(data: Data): () -> number
	return function()
		local uid = data.nextUid
		data.nextUid += 1
		return uid
	end
end

function DataService.stash(data: Data): { Stack }
	local list = {}
	for _, bucket in BUCKET_ORDER do
		for _, stack in (data.inventory :: any)[bucket] do
			table.insert(list, stack)
		end
	end
	return list
end

function DataService.setStash(data: Data, stacks: { Stack })
	local inventory: any = {}
	for _, bucket in BUCKET_ORDER do
		inventory[bucket] = {}
	end
	for _, stack in stacks do
		table.insert(inventory[BUCKETS[Items[stack.id].category] or "misc"], stack)
	end
	data.inventory = inventory
	-- What left the stash is not packed any more.
	for index = #data.loadout, 1, -1 do
		if not Inventory.find(stacks, data.loadout[index]) then
			table.remove(data.loadout, index)
		end
	end
end

-- Loot is never destroyed for lack of space: the stash may overflow, but then no new run starts until it fits.
function DataService.store(data: Data, stacks: { Stack })
	local stash = DataService.stash(data)
	local nextUid = DataService.uids(data)
	for _, stack in stacks do
		if not stack.bound then
			Inventory.add(stash, nextUid, stack.id, stack.n, stack.dur, nil, stack.mods)
		end
	end
	DataService.setStash(data, stash)
end

-- What comes back from a run stays in the backpack; the player puts it into the stash by hand.
function DataService.carry(data: Data, stacks: { Stack })
	local packed, stored = {}, {}
	for _, stack in DataService.stash(data) do
		table.insert(if table.find(data.loadout, stack.uid) then packed else stored, stack)
	end
	local nextUid = DataService.uids(data)
	for _, stack in stacks do
		if not stack.bound then
			Inventory.add(packed, nextUid, stack.id, stack.n, stack.dur, nil, stack.mods)
		end
	end
	for _, stack in packed do
		if not table.find(data.loadout, stack.uid) and #data.loadout < MAX_PACKED then
			table.insert(data.loadout, stack.uid)
		end
	end
	table.move(stored, 1, #stored, #packed + 1, packed)
	DataService.setStash(data, packed)
end

function DataService.stashSlots(data: Data): number
	local tabs = data.progression.stashTabs + (if data.shop.passes.Stash then Shop.StashPassTabs else 0)
	return tabs * Game.StashSlotsPerTab + Game.StashBonusSlots
end

-- How many slots are taken. What is packed in the backpack takes none. `stacks` is the stash after a change.
function DataService.stored(data: Data, stacks: { Stack }?): number
	return Inventory.stored(stacks or DataService.stash(data), data.loadout)
end

-- The free slot comes with the level, the second one with the pass.
function DataService.pouchSlots(data: Data): number
	return (if data.progression.level >= Progression.SecurePouchLevel then 1 else 0) + (if data.shop.passes.Pouch then 1 else 0)
end

function DataService.setCrates(player: Player, allowed: boolean)
	crates[player] = allowed
end

function DataService.sync(player: Player)
	local data = DataService.get(player)
	if not data then
		return
	end
	local progression = data.progression
	local view: Types.ProfileView = {
		rubles = data.currencies.rubles,
		level = progression.level,
		xp = progression.xp,
		xpNeeded = Levels.needed(progression.level),
		stash = DataService.stash(data),
		stashSlots = DataService.stashSlots(data),
		capacityKg = Levels.carryKg(progression.level),
		pouch = DataService.pouchSlots(data) > 0,
		shop = data.shop,
		season = data.season,
		crates = crates[player] == true,
		radSickness = data.radSickness,
		blueprints = progression.blueprints,
		stats = { extractions = data.stats.extractions, deaths = data.stats.deaths },
		loadout = data.loadout,
		crafting = data.crafting,
		craftSlots = Attachments.queueOpen(progression.hideoutLevel),
		time = os.time(),
		crateAt = Relief.readyAt(data.daily.lastClaimAt, os.time()),
		quests = Quests.view(data.quests, os.time()),
		event = data.event,
	}
	NetService.send(player, "ProfileSync", view)
end

-- On the way to another server: nothing may change the save any more.
function DataService.setTravelling(player: Player, on: boolean)
	if on then
		travelling[player] = true
	else
		travelling[player] = nil
	end
end

function DataService.isTravelling(player: Player): boolean
	return travelling[player] == true
end

function DataService.saveNow(player: Player)
	local profile = profiles[player]
	if profile then
		profile:Save()
	end
end

-- True once a save that holds this receipt has reached the data store.
function DataService.isSaved(player: Player, receipt: string): boolean
	local profile = profiles[player]
	local saved = profile and profile.LastSavedData
	return saved ~= nil and saved.receipts[receipt] == true
end

local function clean(stacks: { Stack })
	for index = #stacks, 1, -1 do
		local stack = stacks[index]
		if not Items[stack.id] then
			warn(`[Data] dropped unknown item {stack.id}`)
			table.remove(stacks, index)
		elseif stack.mods then
			stack.mods = Attachments.clean(stack.id, stack.mods)
		end
	end
end

local ownerId: number?

-- The one account that owns the game, or the group the game belongs to. nil: not known now.
local function owner(): number?
	if not ownerId and game.CreatorId > 0 then
		if game.CreatorType == Enum.CreatorType.Group then
			local ok, info: any = pcall(function(): any
				return game:GetService("GroupService"):GetGroupInfoAsync(game.CreatorId)
			end)
			ownerId = if ok and info and info.Owner then info.Owner.Id else nil
		else
			ownerId = game.CreatorId
		end
	end
	return ownerId
end

local function prepare(data: Data)
	while data.version < VERSION do
		MIGRATIONS[data.version](data)
		data.version += 1
	end
	-- Items removed from the game would break every weight calculation.
	local stash = DataService.stash(data)
	clean(stash)
	for index = #data.crafting, 1, -1 do
		if not Items[data.crafting[index].id] then
			table.remove(data.crafting, index)
		end
	end
	DataService.setStash(data, stash)
	if data.haul then
		clean(data.haul)
	end
	if data.event.id ~= Event.Id then
		data.event = { id = Event.Id, claimed = 0, lastDay = 0 }
	end
	-- A run that is still open means the server went down during it: the player gets the gear back, without loot.
	if data.run then
		local gear = data.run.items
		if data.run.insured then
			ShopLogic.refundInsurance(data.shop)
		end
		data.run = nil
		clean(gear)
		DataService.carry(data, gear)
	end
	-- Who played before there was a tutorial does not need it.
	-- With a replay under way it stays at 0, also on the server the training run is on.
	if data.tutorial == 0 and not data.tutorialReplay and data.stats.extractions + data.stats.deaths > 0 then
		data.tutorial = 2
	end
	if data.stats.firstJoin == 0 then
		data.stats.firstJoin = os.time()
	end
	data.stats.sessions += 1
end

function DataService.load(player: Player): boolean
	local profile = store:StartSessionAsync(tostring(player.UserId), {
		Cancel = function()
			return player.Parent ~= Players
		end,
	})
	if not profile then
		if player.Parent == Players then
			player:Kick("Your save data could not be loaded. Please rejoin.")
		end
		return false
	end
	profile:AddUserId(player.UserId)
	profile:Reconcile()
	if player.Parent ~= Players then
		profile:EndSession()
		return false
	end
	prepare(profile.Data)
	-- The owner sees the tutorial once more to check it; nobody else who is done with it does.
	local data: Data = profile.Data
	if data.tutorial > 0 and data.tutorialReplay ~= Tutorial.OwnerReplay and owner() == player.UserId then
		data.tutorialReplay = Tutorial.OwnerReplay
		data.tutorial = 0
	end
	if player.Parent ~= Players then
		profile:EndSession()
		return false
	end
	profile.OnSessionEnd:Connect(function()
		profiles[player] = nil
		-- The server a player travels to may ask for the save before this one noticed that they left.
		if player.Parent == Players and not travelling[player] then
			player:Kick("Your save data was opened on another server. Please rejoin.")
		end
	end)
	profiles[player] = profile
	return true
end

function DataService.release(player: Player)
	local profile = profiles[player]
	if profile then
		profile:EndSession()
	end
	travelling[player] = nil
	crates[player] = nil
end

return DataService
