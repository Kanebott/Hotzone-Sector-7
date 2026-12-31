--!strict
-- The quests tab has two pages: the season's quests and reward tracks, and the contracts (Contracts.luau).
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Season = require(ReplicatedStorage.Shared.Config.Season)
local Shop = require(ReplicatedStorage.Shared.Config.Shop)
local Net = require(ReplicatedStorage.Shared.Net)
local SeasonLogic = require(ReplicatedStorage.Shared.Logic.Season)
local State = require("../../Controllers/State")
local Components = require("../Components")
local Theme = require("../TacticalTheme")
local Kit = require("./Kit")
local Contracts = require("./Contracts")

local scrolled = Vector2.zero
local page = "season"


local function reward(entry: Season.Reward): string
	return if entry.cosmetic then Shop.Cosmetics[entry.cosmetic].name else `{Kit.money(entry.rubles or 0)} ₽`
end

local function draw(canvas: Instance, redraw: () -> ()): () -> ()
	local profile = State.profile
	if not profile then
		Kit.text(canvas, Kit.WIDTH / 2, 440, "Loading...", 34, Theme.Muted, "Center")
		return function() end
	end
	-- A copy, so that a new day shows fresh quests before the server has saved anything.
	local state = table.clone(profile.season)
	state.claimed, state.progress = table.clone(state.claimed), table.clone(state.progress)
	local now = math.max(profile.time, os.time())
	local running = SeasonLogic.running(now)
	if running then
		SeasonLogic.roll(state, now)
	end

	local left = Kit.panel(canvas, 35, 91, 600, 824, "QUESTS")
	local y = 56
	local timer: TextLabel? = nil
	local resetsAt = 0
	if running then
		resetsAt = SeasonLogic.resetsAt(now)
		-- The countdown in a cut orange frame.
		local box = Kit.rect(left, 12, 52, 576, 52, Theme.Head, Theme.Orange)
		box.Name = "Countdown"
		Kit.rect(box, 0, 0, 6, 52, Theme.Orange)
		Kit.text(box, 22, 13, "NEW QUESTS IN", 24, Theme.Muted)
		local clock = Kit.text(box, 560, 9, "", 32, Theme.Orange, "Right", 260)
		clock.Name = "Resets"
		clock.Size = UDim2.fromOffset(260, 38)
		timer = clock
		y = 116
	end
	local function group(title: string, quests: { Season.Quest }, points: number)
		Kit.text(left, 18, y, title, 24)
		Kit.text(left, 582, y, `+{points} POINTS EACH`, 20, Theme.Muted, "Right", 260)
		y += 38
		for _, quest in quests do
			local done = math.min(state.progress[quest.key] or 0, quest.goal)
			local card = Kit.rect(left, 12, y, 576, 84, Theme.Slot, Theme.Line)
			card.Name = quest.key
			Kit.text(card, 16, 12, quest.text, 24, if done >= quest.goal then Theme.Green else Theme.Text)
			Kit.text(card, 560, 12, if done >= quest.goal then "DONE ✓" else `{Kit.money(done)} / {Kit.money(quest.goal)}`, 22, Theme.Muted, "Right", 160)
			Kit.rect(card, 16, 56, 544, 8, Theme.Head)
			Kit.rect(card, 16, 56, math.floor(544 * done / quest.goal), 8, if done >= quest.goal then Theme.Green else Theme.Orange)
			y += 92
		end
		y += 14
	end
	if running then
		group("SHORT JOBS", SeasonLogic.daily(now), Season.DailyPoints)
		group("BIG JOBS", SeasonLogic.weekly(now), Season.WeeklyPoints)
	else
		Kit.text(left, 300, 380, "The next season has not started yet.", 26, Theme.Muted, "Center", 560)
	end

	local panel = Kit.panel(canvas, 651, 91, 987, 824, `SEASON 1 · {string.upper(Season.Name)}`)
	local tier = SeasonLogic.tier(state)
	local days = SeasonLogic.secondsLeft(now) // 86400
	Kit.text(panel, 969, 8, if running then `{days} DAYS LEFT` else "ENDED", 22, Theme.Muted, "Right", 220)
	Kit.text(panel, 18, 56, `TIER {tier} / {Season.Tiers}`, 30, Theme.Orange)
	Kit.text(panel, 969, 62, `{Kit.money(state.points)} POINTS`, 22, Theme.Muted, "Right", 260)
	Kit.rect(panel, 18, 100, 951, 10, Theme.Head)
	local part = if tier >= Season.Tiers then 1 else state.points % Season.PointsPerTier / Season.PointsPerTier
	Kit.rect(panel, 18, 100, math.floor(951 * part), 10, Theme.Orange)
	Kit.text(panel, 130, 128, "FREE", 22, Theme.Muted)
	Kit.text(panel, 560, 128, "PREMIUM", 22, Theme.Orange)
	if not state.premium then
		local get = Kit.button(panel, "GetPass", 760, 118, 209, 40, "GET THE PASS", "green", function()
			Components.request("ShopBuy", "SeasonPass")
		end)
		get.setEnabled(running)
	end

	local list = Instance.new("ScrollingFrame")
	list.Name = "Tiers"
	list.BackgroundTransparency = 1
	list.BorderSizePixel = 0
	list.Position = UDim2.fromOffset(12, 168)
	list.Size = UDim2.fromOffset(963, 644)
	list.CanvasSize = UDim2.fromOffset(0, Season.Tiers * 64)
	list.ScrollBarThickness = 6
	list.ScrollingDirection = Enum.ScrollingDirection.Y
	list.Selectable = false
	list.CanvasPosition = scrolled
	list.Parent = panel
	list:GetPropertyChangedSignal("CanvasPosition"):Connect(function()
		scrolled = list.CanvasPosition
	end)
	for level = 1, Season.Tiers do
		local row = Kit.rect(list, 4, (level - 1) * 64, 945, 58, Theme.Slot, Theme.Line)
		Kit.text(row, 45, 16, tostring(level), 28, if level <= tier then Theme.Orange else Theme.Muted, "Center", 80)
		for index, premium in { false, true } do
			local entry = (if premium then Season.Premium else Season.Free)[level]
			if entry then
				local x = if premium then 537 else 107
				Kit.text(row, x, 17, reward(entry), 22)
				local claimed = state.claimed[(if premium then "p" else "f") .. level] == true
				local open = level <= tier and (not premium or state.premium)
				local take = Kit.button(row, `Claim{index}_{level}`, x + 250, 9, 148, 40, if claimed then "CLAIMED" elseif open then "CLAIM" else "LOCKED", if open and not claimed then "green" else "plain", function()
					Components.request("ClaimSeason", level, premium)
				end)
				take.setEnabled(open and not claimed)
			end
		end
	end
	local asked = false
	local function update()
		local clock = timer
		if not clock then
			return
		end
		local seconds = math.max(0, resetsAt - os.time())
		clock.Text = string.format("%02d:%02d:%02d", seconds // 3600, seconds % 3600 // 60, seconds % 60)
		if seconds == 0 and not asked then
			asked = true
			Net.event("ClientReady"):FireServer() -- brings the time up to date, which shows the new quests
			redraw()
		end
	end
	update()
	return update
end

-- Draws the page that is open, with the button to the other one in a panel's head.
local function drawTab(canvas: Instance, redraw: () -> ()): () -> ()
	local contracts = page == "contracts"
	local update = if contracts then Contracts.draw(canvas) else draw(canvas, redraw)
	-- In canvas pixels: the head of the contracts panel, or of the season's quests panel.
	local x = if contracts then 553 + 660 else 35 + 418
	local switch = Kit.button(canvas, if contracts then "ShowSeason" else "ShowContracts", x, 94, 170, 36, if contracts then "SEASON PASS" else "CONTRACTS", "plain", function()
		page = if contracts then "season" else "contracts"
		redraw()
	end)
	switch.face.TextSize = 20
	return update
end

return { draw = drawTab }
