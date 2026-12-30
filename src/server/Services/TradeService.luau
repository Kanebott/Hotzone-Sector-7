--!strict
-- Trading between two players at a booth. The server owns both offers; a client can only ask to change its own.
-- Any change to an offer takes both acceptances back. The swap happens in one step, with no yield between
-- the two saves, after a countdown that either player can stop.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Config = require(Shared.Config.Trade)
local Inventory = require(Shared.Logic.Inventory)
local Trade = require(Shared.Logic.Trade)
local Types = require(Shared.Types)
local DataService = require(script.Parent.DataService)
local NetService = require(script.Parent.NetService)
local TradeBooths = require(script.Parent.Parent.Systems.TradeBooths)

local TICK = 0.25

type Seat = {
	player: Player,
	offer: { number },
	seen: { [number]: string }, -- uid to what the stack looked like when it was offered
	accepted: boolean,
}
type Booth = {
	number: number,
	spots: { BasePart },
	prompts: { ProximityPrompt },
	seats: { [number]: Seat? }, -- by side, 1 or 2
	version: number, -- counts the changes to the offers
	settledAt: number,
	dealAt: number?,
}

local TradeService = {}

local booths: { Booth } = {}
local mayTrade: (Player) -> boolean

local function now(): number
	return workspace:GetServerTimeNow()
end

local function find(player: Player): (Booth?, number?)
	for _, booth in booths do
		for side = 1, 2 do
			local seat = booth.seats[side]
			if seat and seat.player == player then
				return booth, side
			end
		end
	end
	return nil, nil
end

local function offered(seat: Seat): { Types.Stack }
	local data = DataService.get(seat.player)
	local list = {}
	if data then
		local stash = DataService.stash(data)
		for _, uid in seat.offer do
			local stack = Inventory.find(stash, uid)
			if stack then
				table.insert(list, stack)
			end
		end
	end
	return list
end

local function send(booth: Booth)
	for side = 1, 2 do
		local seat = booth.seats[side]
		if seat then
			local other = booth.seats[3 - side]
			local view: Types.TradeView = {
				booth = booth.number,
				version = booth.version,
				partner = if other then other.player.DisplayName else nil,
				mine = offered(seat),
				theirs = if other then offered(other) else {},
				accepted = seat.accepted,
				partnerAccepted = other ~= nil and other.accepted,
				settledAt = booth.settledAt,
				dealAt = booth.dealAt,
			}
			NetService.send(seat.player, "TradeSync", view)
		end
	end
end

local function unaccept(booth: Booth)
	booth.dealAt = nil
	for side = 1, 2 do
		local seat = booth.seats[side]
		if seat then
			seat.accepted = false
		end
	end
end

local function changed(booth: Booth)
	unaccept(booth)
	booth.version += 1
	booth.settledAt = now() + Config.Settle
end

local function clear(booth: Booth, side: number)
	booth.seats[side] = nil
	booth.prompts[side].Enabled = true
end

local function close(player: Player, reason: string)
	if player.Parent == Players then
		NetService.send(player, "TradeSync", { closed = reason })
	end
end

-- One player steps away; the other stays at the booth with a clean table.
function TradeService.leave(player: Player, reason: string?)
	local booth, side = find(player)
	if not booth or not side then
		return
	end
	local other = booth.seats[3 - side]
	clear(booth, side)
	close(player, reason or "TradeCancelled")
	if other then
		clear(booth, 3 - side)
		close(other.player, reason or "TradeLeft")
	end
	booth.dealAt = nil
end

local function deal(booth: Booth)
	local a, b = booth.seats[1] :: Seat, booth.seats[2] :: Seat
	local first, second = DataService.get(a.player), DataService.get(b.player)
	if not first or not second then
		TradeService.leave(a.player)
		return
	end
	local function side(seat: Seat, data: Types.ProfileData): Trade.Side
		return {
			stash = DataService.stash(data),
			packed = data.loadout,
			offer = seat.offer,
			slots = DataService.stashSlots(data),
			nextUid = DataService.uids(data),
		}
	end
	local aAfter, bAfter, why = Trade.swap(side(a, first), side(b, second))
	if not aAfter or not bAfter then
		unaccept(booth)
		for _, seat in { a, b } do
			NetService.send(seat.player, "Notice", if why == "StashFull" then "TradeFull" else "TradeChanged")
		end
		send(booth)
		return
	end
	DataService.setStash(first, aAfter)
	DataService.setStash(second, bAfter)
	for _, seat in { a, b } do
		DataService.saveNow(seat.player)
		DataService.sync(seat.player)
	end
	for index = 1, 2 do
		local seat = booth.seats[index] :: Seat
		clear(booth, index)
		close(seat.player, "TradeDone")
	end
	booth.dealAt = nil
end

local function near(player: Player, spot: BasePart): boolean
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then
		return false
	end
	local offset = root.Position - spot.Position
	return Vector3.new(offset.X, 0, offset.Z).Magnitude <= Config.Range
end

local function sit(booth: Booth, side: number, player: Player)
	if booth.seats[side] or find(player) or not mayTrade(player) or not near(player, booth.spots[side]) then
		return
	end
	booth.seats[side] = { player = player, offer = {}, seen = {}, accepted = false }
	booth.prompts[side].Enabled = false
	changed(booth)
	booth.settledAt = now()
	send(booth)
end

local function tick(booth: Booth)
	for side = 1, 2 do
		local seat = booth.seats[side]
		if seat and (seat.player.Parent ~= Players or not mayTrade(seat.player) or not near(seat.player, booth.spots[side])) then
			TradeService.leave(seat.player)
		end
	end
	-- What was offered may have been sold, packed into a gun or thrown away meanwhile.
	local stale = false
	for side = 1, 2 do
		local seat = booth.seats[side]
		local data = seat and DataService.get(seat.player)
		if seat and data then
			local stash = DataService.stash(data)
			for index = #seat.offer, 1, -1 do
				local uid = seat.offer[index]
				local stack = Inventory.find(stash, uid)
				if not stack or Trade.signature(stack) ~= seat.seen[uid] then
					table.remove(seat.offer, index)
					seat.seen[uid] = nil
					stale = true
				end
			end
		end
	end
	if stale then
		changed(booth)
		send(booth)
	elseif booth.dealAt and now() >= booth.dealAt then
		deal(booth)
	end
end

-- `canTrade` says whether a player is in the depot and free to trade.
function TradeService.start(lobby: Instance, origin: CFrame, canTrade: (Player) -> boolean)
	mayTrade = canTrade
	for number, at in Config.Booths do
		local _, spots = TradeBooths.build(lobby, number, origin * CFrame.new(at), Config.Side)
		local booth: Booth = { number = number, spots = spots, prompts = {}, seats = {}, version = 0, settledAt = 0 }
		for side, spot in spots do
			local prompt = Instance.new("ProximityPrompt")
			prompt.Name = "OpenTrade"
			prompt.Style = Enum.ProximityPromptStyle.Custom -- drawn by the client's UI/Prompts
			prompt.ActionText = "Trade"
			prompt.ObjectText = `Trade booth {number}`
			prompt.MaxActivationDistance = Config.Range - 2
			prompt.RequiresLineOfSight = false
			prompt.Parent = spot
			prompt.Triggered:Connect(function(player)
				sit(booth, side, player)
			end)
			booth.prompts[side] = prompt
		end
		table.insert(booths, booth)
	end

	-- Puts one of the own stacks on the table, or takes it back.
	NetService.on("TradeOffer", function(player, uid: number, on: boolean)
		local booth, side = find(player)
		if not booth or not side or not booth.seats[3 - side] then
			return false, "NotTrading"
		end
		local seat = booth.seats[side] :: Seat
		local at = table.find(seat.offer, uid)
		if not on then
			if not at then
				return true
			end
			table.remove(seat.offer, at)
			seat.seen[uid] = nil
		else
			local data = DataService.get(player)
			local stack = data and Inventory.find(DataService.stash(data), uid)
			if not stack or stack.bound then
				return false, "NotOwned"
			elseif at then
				return true
			elseif #seat.offer >= Config.MaxOffer then
				return false, "TradeLimit"
			end
			table.insert(seat.offer, uid)
			seat.seen[uid] = Trade.signature(stack)
		end
		changed(booth)
		send(booth)
		return true
	end)

	-- `version` is the offers the player was looking at, so nobody accepts what they have not seen.
	NetService.on("TradeAccept", function(player, on: boolean, version: number)
		local booth, side = find(player)
		if not booth or not side or not booth.seats[3 - side] then
			return false, "NotTrading"
		end
		local seat, other = booth.seats[side] :: Seat, booth.seats[3 - side] :: Seat
		if not on then
			seat.accepted = false
			booth.dealAt = nil
			send(booth)
			return true
		end
		if version ~= booth.version then
			return false, "TradeChanged"
		elseif now() < booth.settledAt then
			return false, "TradeLocked"
		elseif #seat.offer == 0 and #other.offer == 0 then
			return false, "NotAllowed"
		end
		seat.accepted = true
		if other.accepted and not booth.dealAt then
			booth.dealAt = now() + Config.Countdown
		end
		send(booth)
		return true
	end)

	NetService.on("TradeLeave", function(player)
		TradeService.leave(player)
	end)

	task.spawn(function()
		while true do
			task.wait(TICK)
			for _, booth in booths do
				tick(booth)
			end
		end
	end)
end

return TradeService
