--!strict
-- What a player can do between runs: sell, buy, cure radiation sickness.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Items = require(Shared.Config.Items)
local Inventory = require(Shared.Logic.Inventory)
local DataService = require(script.Parent.DataService)
local EconomyService = require(script.Parent.EconomyService)
local NetService = require(script.Parent.NetService)

local MAX_BUY = 60

local HideoutService = {}

function HideoutService.start(isInRun: (Player) -> boolean)
	local function on(name: string, handler: (player: Player, data: any, ...any) -> (boolean, string?))
		NetService.on(name, function(player, ...)
			local data = DataService.get(player)
			if not data then
				return false, "NotReady"
			end
			if isInRun(player) then
				return false, "InRun"
			end
			if DataService.isTravelling(player) then
				return false, "Busy"
			end
			local ok, code = handler(player, data, ...)
			if ok then
				DataService.sync(player)
			end
			return ok, code
		end)
	end

	on("SellItem", function(player, data, uid: number, n: number)
		local stash = DataService.stash(data)
		local sold = Inventory.take(stash, uid, n)
		if not sold then
			return false, "NotOwned"
		end
		DataService.setStash(data, stash)
		EconomyService.change(player, Items[sold.id].value * n, "Shop", sold.id)
		return true
	end)

	on("BuyItem", function(player, data, id: string, n: number)
		local price = Items[id].price
		if not price or n < 1 or n > MAX_BUY then
			return false, "NotAllowed"
		end
		local stash = Inventory.copy(DataService.stash(data))
		Inventory.add(stash, DataService.uids(data), id, n)
		if #stash > DataService.stashSlots(data) then
			return false, "StashFull"
		end
		if not EconomyService.change(player, -price * n, "Shop", id) then
			return false, "NoMoney"
		end
		DataService.setStash(data, stash)
		return true
	end)

	on("TreatSickness", function(_, data)
		if not data.radSickness then
			return false, "NotNeeded"
		end
		local stash = DataService.stash(data)
		for _, stack in stash do
			local use = Items[stack.id].use
			if use and use.cureSickness then
				Inventory.take(stash, stack.uid, 1)
				DataService.setStash(data, stash)
				data.radSickness = false
				return true
			end
		end
		return false, "NotOwned"
	end)
end

return HideoutService
