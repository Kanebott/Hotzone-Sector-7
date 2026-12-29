--!strict
-- The Relief Crate in the middle of the depot.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Inventory = require(Shared.Logic.Inventory)
local Relief = require(Shared.Logic.Relief)
local Types = require(Shared.Types)
local Analytics = require(script.Parent.Parent.Services.Analytics)
local DataService = require(script.Parent.Parent.Services.DataService)
local NetService = require(script.Parent.Parent.Services.NetService)
local LobbyService = require(script.Parent.LobbyService)

local CrateService = {}

function CrateService.open(player: Player): (boolean, string?)
	local data = DataService.get(player)
	if not data or not LobbyService.isHere(player) or DataService.isTravelling(player) then
		return false, "NotReady"
	end
	local now = os.time()
	if Relief.readyAt(data.daily.lastClaimDay, now) > 0 then
		return false, "CrateEmpty"
	end
	local prize = Relief.roll(function()
		return math.random()
	end)
	local stash = Inventory.copy(DataService.stash(data))
	for _, item in prize do
		Inventory.add(stash, DataService.uids(data), item.id, item.n)
	end
	if #stash > DataService.stashSlots(data) then
		return false, "StashFull"
	end
	DataService.setStash(data, stash)
	data.daily.lastClaimDay = Relief.day(now)
	DataService.sync(player)
	DataService.saveNow(player)
	Analytics.custom(player, "relief_crate", 1, { prize[1].id })
	NetService.sendAll("CrateOpened", { userId = player.UserId, name = player.DisplayName, items = prize } :: Types.CrateView)
	return true, nil
end

function CrateService.start()
	local crate = LobbyService.marker("Crate")
	local prompt = crate and crate:FindFirstChildOfClass("ProximityPrompt")
	if prompt then
		prompt.Triggered:Connect(function(player)
			local ok, code = CrateService.open(player)
			if not ok then
				NetService.send(player, "Notice", code)
			end
		end)
	end
end

return CrateService
