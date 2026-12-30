--!strict
-- Who has friends here. The attribute "Friends" on a player is how many count for them; the server alone sets it.
local Players = game:GetService("Players")

local FriendService = {}

-- Pairs of two players who are both here that were asked about, so nobody is asked about twice.
local asked: { [string]: boolean } = {}
local friends: { [Player]: { [number]: boolean } } = {} -- UserIds that count for a player
local keeps = false -- a run server: a friend stays a friend after leaving

local function key(a: Player, b: Player): string
	return if a.UserId < b.UserId then `{a.UserId}:{b.UserId}` else `{b.UserId}:{a.UserId}`
end

local function count(player: Player)
	local total = 0
	for _ in friends[player] or {} do
		total += 1
	end
	player:SetAttribute("Friends", total)
end

local function add(player: Player, other: number)
	local own = friends[player]
	if own and player.Parent == Players then
		own[other] = true
		count(player)
	end
end

local function check(a: Player, b: Player)
	local name = key(a, b)
	if asked[name] then
		return
	end
	asked[name] = true
	task.spawn(function()
		-- A failed request counts as no friends.
		local ok, yes = pcall(function()
			return a:IsFriendsWithAsync(b.UserId)
		end)
		if not ok or not yes then
			return
		end
		-- One of them may have left while Roblox was answering. On a run server they were here together all the same.
		if keeps or (a.Parent == Players and b.Parent == Players) then
			add(a, b.UserId)
			add(b, a.UserId)
		end
	end)
end

local function join(player: Player)
	if friends[player] then
		return
	end
	friends[player] = {}
	count(player)
	for _, other in Players:GetPlayers() do
		if other ~= player and friends[other] then
			check(player, other)
		end
	end
end

local function leave(player: Player)
	friends[player] = nil
	for other, own in friends do
		asked[key(player, other)] = nil
		if not keeps and own[player.UserId] then
			own[player.UserId] = nil
			count(other)
		end
	end
end

-- `run`: this server plays one single run (Role "Run").
function FriendService.start(run: boolean)
	keeps = run
	Players.PlayerAdded:Connect(join)
	for _, player in Players:GetPlayers() do
		join(player)
	end
	Players.PlayerRemoving:Connect(leave)
end

return FriendService
