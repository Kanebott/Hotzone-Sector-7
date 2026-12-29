--!strict
-- The menu of the depot: deploy, stash, trader and squad. Opened by the buttons on screen, a gate or a counter.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Danger = require(ReplicatedStorage.Shared.Config.Danger)
local Gates = require(ReplicatedStorage.Shared.Config.Gates)
local Items = require(ReplicatedStorage.Shared.Config.Items)
local Squads = require(ReplicatedStorage.Shared.Config.Squads)
local Net = require(ReplicatedStorage.Shared.Net)
local Inventory = require(ReplicatedStorage.Shared.Logic.Inventory)
local Loadout = require(ReplicatedStorage.Shared.Logic.Loadout)
local Types = require(ReplicatedStorage.Shared.Types)
local Depot = require("../Controllers/Depot")
local State = require("../Controllers/State")
local Components = require("./Components")
local Theme = require("./Theme")

local GEAR: { [string]: boolean } = {
	weapon = true,
	armor = true,
	mask = true,
	backpack = true,
	ammo = true,
	medicine = true,
	radaway = true,
	filter = true,
}
local TABS = { "Deploy", "Stash", "Trader", "Squad" }

local Hideout = {}

local content: ScreenGui
local backdrop: ScreenGui
local changed: () -> ()
local loading: TextLabel
local main: Frame
local rubles: TextLabel
local level: TextLabel
local xpBar: Components.Bar
local sickness: Frame
local tabs: { [string]: { button: Components.Button, page: Frame } } = {}

local gateButtons: { Components.Button } = {}
local gearGrid: ScrollingFrame
local gearEmpty: TextLabel
local blockLabel: TextLabel
local statusLabel: TextLabel
local closedLabel: TextLabel
local rookieButton: Components.Button
local weightBar: Components.Bar
local deploy: Components.Button

local stashTitle: TextLabel
local stashGrid: ScrollingFrame
local sellOne: Components.Button
local sellAll: Components.Button

local traderGrid: ScrollingFrame

local squadTitle: TextLabel
local squadGrid: ScrollingFrame
local squadLeave: Components.Button

local tab = "Deploy"
local gate = 1
local shown = false
local rookie = true
local picked: { [number]: number? } = {} -- stash uid -> count
local selling: number?
local deploying = false

local function request(choice: { [number]: number? }): Loadout.Request
	local items = {}
	for uid, n in choice do
		table.insert(items, { uid = uid, n = n :: number })
	end
	return { rookie = rookie, items = items }
end

-- Runs the server's own loadout rules without a weight limit, to show weight and count limits.
local function preview(choice: { [number]: number? }): ({ Types.Stack }?, string?)
	local profile = State.profile :: Types.ProfileView
	local uid = profile.stashSlots * 1000
	local gear, _, problem = Loadout(profile.stash, request(choice), math.huge, function()
		uid += 1
		return uid
	end)
	return gear, problem
end

local function showDeploy()
	local profile = State.profile
	if not profile then
		return
	end
	local gear = preview(picked) or {}
	local weight = Inventory.weight(gear)
	local capacity = Inventory.capacity(gear, profile.capacityKg)
	weightBar.set(
		weight / capacity,
		string.format("⚖ %.1f / %d kg", weight, capacity),
		if weight > capacity then Theme.Red else Theme.Button.green.face
	)
	rookieButton.setText(`Free rookie kit: {if rookie then "ON" else "OFF"}`)
	rookieButton.setColor(if rookie then "yellow" else "olive")

	for number, button in gateButtons do
		local status = Depot.status(number)
		button.setText(`{Gates.List[number].icon} {number}  {Gates.List[number].name}\n{status:match("^[^·]+")}`)
		button.setColor(if number == gate then "yellow" else "olive")
	end
	local waiting = Depot.waiting()
	local view = State.gates and State.gates[gate]
	blockLabel.Text = `📍 {Depot.maps(gate)}`
	local closed = view ~= nil and view.info.status == "Closed"
	local open = Depot.openGate()
	statusLabel.Text = `☢ {Danger.Levels[gate].name}\n{if closed then "CLOSED" else (Depot.status(gate))}`
	closedLabel.Text = if closed and open
		then `This server plays one map at a time. Gate {open} is in use: {Depot.maps(open)}.`
		else ""
	local reason: string?
	if not view then
		reason = "Please wait"
	elseif view.info.status ~= "Open" then
		reason = if closed then "Closed" elseif view.info.status == "Late" then "Too late" else "Preparing"
	end
	if not reason and weight > capacity then
		reason = "Too heavy"
	end
	if closed and open then
		deploy.setColor("yellow")
		deploy.setEnabled(true)
		deploy.setText(`Go to gate {open}`)
	elseif waiting == gate then
		deploy.setColor("red")
		deploy.setEnabled(true)
		deploy.setText("Cancel")
	else
		deploy.setColor("green")
		deploy.setEnabled(reason == nil and not deploying)
		deploy.setText(if deploying then "Please wait" else reason or "DEPLOY")
	end
end

local function pick(uid: number, delta: number)
	local profile = State.profile
	local stack = profile and Inventory.find(profile.stash, uid)
	if not stack then
		return
	end
	local choice = table.clone(picked)
	local n = math.clamp((choice[uid] or 0) + delta, 0, stack.n)
	choice[uid] = if n > 0 then n else nil
	local _, problem = preview(choice)
	if problem and delta > 0 then
		Components.toast("Too many of that kind", Theme.Red)
		return
	end
	picked = choice
end

local function fillGear(profile: Types.ProfileView)
	-- Forget choices that are no longer in the stash.
	for uid, n in picked do
		local stack = Inventory.find(profile.stash, uid)
		picked[uid] = if stack then math.min(n :: number, stack.n) else nil
	end
	local shown = 0
	Components.rebuild(gearGrid, function()
		for index, stack in profile.stash do
			local item = Items[stack.id]
			if not GEAR[item.category] then
				continue
			end
			shown += 1
			local function selection(): string
				return `Take {picked[stack.uid] or 0}/{stack.n}`
			end
			local card, countLabel = Components.card(gearGrid, stack, selection())
			card.LayoutOrder = index
			local step = if item.category == "ammo" then 10 else 1
			for column, delta in { -step, step } do
				Components.button(card, {
					name = if delta < 0 then "Less" else "More",
					text = if delta < 0 then "−" else "+",
					color = if delta < 0 then "red" else "green",
					size = UDim2.fromOffset(48, 48),
					position = UDim2.new(0, 4 + (column - 1) * 52, 1, -50),
					textSize = 22,
					onClick = function()
						pick(stack.uid, delta)
						countLabel.Text = selection()
						showDeploy()
					end,
				})
			end
		end
	end)
	gearEmpty.Visible = shown == 0
end

local function showSelling()
	local profile = State.profile
	local stack = if profile and selling then Inventory.find(profile.stash, selling) else nil
	sellOne.setEnabled(stack ~= nil)
	sellAll.setEnabled(stack ~= nil)
	if stack then
		local value = Items[stack.id].value
		sellOne.setText(`Sell 1 (+{value} ₽)`)
		sellAll.setText(`Sell all {stack.n} (+{value * stack.n} ₽)`)
	else
		sellOne.setText("Select an item")
		sellAll.setText("Sell all")
	end
end

local function fillStash(profile: Types.ProfileView)
	stashTitle.Text = `Stash {#profile.stash}/{profile.stashSlots} slots · value {Inventory.value(profile.stash)} ₽`
	Components.rebuild(stashGrid, function()
		for index, stack in profile.stash do
			local value = `{Items[stack.id].value * stack.n} ₽`
			local condition = Components.condition(stack)
			local card = Components.card(stashGrid, stack, if condition then `{condition}\n{value}` else value, function()
				selling = stack.uid
				showSelling()
				Components.focus(sellOne.face)
			end)
			card.LayoutOrder = index
		end
	end)
	showSelling()
end

local function fillTrader(profile: Types.ProfileView)
	local ids = {}
	for id, item in Items do
		if item.price and item.category ~= "attachment" then -- those are sold at the workbench
			table.insert(ids, id)
		end
	end
	table.sort(ids, function(a, b)
		local left, right = Items[a], Items[b]
		return if left.category == right.category then a < b else left.category < right.category
	end)

	Components.rebuild(traderGrid, function()
		for index, id in ids do
			local item = Items[id]
			local price = item.price :: number
			local card = Components.card(traderGrid, { uid = index, id = id, n = 1 }, `{price} ₽`)
			card.LayoutOrder = index
			local amounts: { number } = if item.stack > 1 then { 1, math.min(item.stack, 10) } else { 1 }
			for column, amount in amounts do
				local single = #amounts == 1
				local button = Components.button(card, {
					name = `Buy{amount}`,
					text = if single then "Buy" else `Buy {amount}`,
					color = "green",
					size = if single then UDim2.new(1, -8, 0, 48) else UDim2.fromOffset(54, 48),
					position = UDim2.new(0, 4 + (column - 1) * 58, 1, -50),
					textSize = 13,
					onClick = function()
						Components.request("BuyItem", id, amount)
					end,
				})
				button.setEnabled(profile.rubles >= price * amount)
			end
		end
	end)
end

local function showProfile()
	local profile = State.profile
	loading.Visible = profile == nil
	main.Visible = profile ~= nil
	if not profile then
		return
	end
	rubles.Text = `💰 {profile.rubles} ₽`
	level.Text = `Level {profile.level}`
	xpBar.set(profile.xp / math.max(profile.xpNeeded, 1), `{profile.xp}/{profile.xpNeeded} XP`)
	sickness.Visible = profile.radSickness
	fillGear(profile)
	fillStash(profile)
	fillTrader(profile)
	showDeploy()
end

local showSquad: () -> ()

local function showTab(name: string)
	tab = name
	if name == "Squad" then
		showSquad()
	end
	for key, entry in tabs do
		entry.page.Visible = key == name
		entry.button.setColor(if key == name then "yellow" else "olive")
	end
end

local function buildHeader()
	local title = Components.label(main, "☢ HOTZONE", UDim2.fromOffset(170, 36), UDim2.fromOffset(0, 0), 24)
	title.Font = Theme.Title
	title.TextColor3 = Theme.Yellow
	title.TextXAlignment = Enum.TextXAlignment.Left
	rubles = Components.label(main, "", UDim2.fromOffset(160, 36), UDim2.fromOffset(172, 0), 18)
	level = Components.label(main, "", UDim2.fromOffset(80, 36), UDim2.new(1, -278, 0, 0), 15)
	xpBar = Components.bar(main, UDim2.fromOffset(140, 22), UDim2.new(1, -194, 0, 7), Theme.Button.yellow.face)

	Components.button(main, {
		name = "CloseMenu",
		text = "X",
		color = "red",
		size = UDim2.fromOffset(48, 40),
		position = UDim2.new(1, -48, 0, 0),
		textSize = 20,
		onClick = Hideout.close,
	})

	for index, name in TABS do
		local button = Components.button(main, {
			text = name,
			size = UDim2.fromOffset(92, 48),
			position = UDim2.fromOffset((index - 1) * 98, 40),
			onClick = function()
				showTab(name)
			end,
		})
		local page = Components.frame(main, UDim2.new(1, 0, 1, -92), UDim2.fromOffset(0, 92))
		tabs[name] = { button = button, page = page }
	end

	sickness = Components.frame(main, UDim2.new(1, -396, 0, 48), UDim2.fromOffset(396, 42))
	local note = Components.label(sickness, "☣ Radiation sickness", UDim2.new(1, -138, 1, 0), nil, 13)
	note.TextColor3 = Theme.Red
	Components.button(sickness, {
		text = "Treat (Doctor's Kit)",
		color = "red",
		size = UDim2.new(0, 130, 1, 0),
		position = UDim2.new(1, -132, 0, 0),
		textSize = 13,
		onClick = function()
			Components.request("TreatSickness")
		end,
	})
end

local function buildDeploy(page: Frame)
	for number in Gates.List do
		gateButtons[number] = Components.button(page, {
			name = `Gate{number}`,
			text = "",
			size = UDim2.new(0.25, -61, 0, 54),
			position = UDim2.new((number - 1) * 0.25, (number - 1) * -57, 0, 0),
			textSize = 12,
			onClick = function()
				gate = number
				showDeploy()
			end,
		})
	end
	gearGrid = Components.grid(page, UDim2.new(1, -228, 1, -60), UDim2.fromOffset(0, 60), Vector2.new(108, 140))
	gearEmpty = Components.label(
		page,
		"No gear in your stash. Take the free rookie kit.",
		UDim2.new(1, -248, 0, 40),
		UDim2.new(0, 10, 0.5, 10)
	)
	local side = Components.panel(page, UDim2.new(0, 220, 1, -4), UDim2.new(1, -220, 0, 0))
	blockLabel = Components.label(side, "", UDim2.new(1, -16, 0, 34), UDim2.fromOffset(8, 7), 14)
	statusLabel = Components.label(side, "", UDim2.new(1, -16, 0, 30), UDim2.fromOffset(8, 42), 12)
	closedLabel = Components.label(side, "", UDim2.new(1, -16, 0, 62), UDim2.fromOffset(8, 154), 12)
	closedLabel.TextColor3 = Theme.Yellow
	rookieButton = Components.button(side, {
		name = "Rookie",
		text = "",
		size = UDim2.new(1, -16, 0, 48),
		position = UDim2.fromOffset(8, 75),
		textSize = 13,
		onClick = function()
			rookie = not rookie
			showDeploy()
		end,
	})
	weightBar = Components.bar(side, UDim2.new(1, -16, 0, 22), UDim2.fromOffset(8, 128), Theme.Green)
	deploy = Components.button(side, {
		name = "StartRun",
		text = "DEPLOY",
		color = "green",
		size = UDim2.new(1, -16, 0, 56),
		position = UDim2.new(0, 8, 1, -64),
		textSize = 20,
		onClick = function()
			local view = State.gates and State.gates[gate]
			local open = Depot.openGate()
			if view and view.info.status == "Closed" and open then
				gate = open
				showDeploy()
				return
			end
			if Depot.waiting() == gate then
				Net.event("LeaveGate"):FireServer()
				return
			end
			deploying = true
			showDeploy()
			local joined = Components.request("JoinGate", gate, request(picked))
			deploying = false
			if joined then
				Hideout.close()
			end
			showDeploy()
		end,
	})
end

local function buildStash(page: Frame)
	stashTitle = Components.label(page, "", UDim2.new(1, 0, 0, 18), nil, 13)
	stashGrid = Components.grid(page, UDim2.new(1, 0, 1, -76), UDim2.fromOffset(0, 22), Vector2.new(100, 92))
	local function sell(all: boolean)
		local profile = State.profile
		local stack = if profile and selling then Inventory.find(profile.stash, selling) else nil
		if stack then
			Components.request("SellItem", stack.uid, if all then stack.n else 1)
		end
	end
	sellOne = Components.button(page, {
		name = "SellOne",
		text = "",
		color = "yellow",
		size = UDim2.new(0.5, -4, 0, 48),
		position = UDim2.new(0, 0, 1, -48),
		onClick = function()
			sell(false)
		end,
	})
	sellAll = Components.button(page, {
		name = "SellAll",
		text = "",
		color = "yellow",
		size = UDim2.new(0.5, -4, 0, 48),
		position = UDim2.new(0.5, 4, 1, -48),
		onClick = function()
			sell(true)
		end,
	})
end

function showSquad()
	local me = Players.LocalPlayer
	local squad = me:GetAttribute("Squad")
	local mates = 0
	Components.rebuild(squadGrid, function()
		for _, player in Players:GetPlayers() do
			if player == me then
				continue
			end
			local own = squad ~= nil and player:GetAttribute("Squad") == squad
			mates += if own then 1 else 0
			local card = Components.box(squadGrid, UDim2.new(), nil, Theme.PanelBottom)
			card.Name = player.Name
			card.LayoutOrder = if own then 0 else 1
			Components.stroke(card, 2, if own then Theme.Green else Theme.Trim)
			Components.label(card, player.DisplayName, UDim2.new(1, -112, 1, 0), UDim2.fromOffset(6, 0), 14)
			local button = Components.button(card, {
				name = "Invite",
				text = if own then "In squad" else "Invite",
				color = "green",
				size = UDim2.fromOffset(96, 48),
				position = UDim2.new(1, -102, 0.5, -24),
				onClick = function()
					if Components.request("InviteSquad", player.UserId) then
						Components.toast(`{player.DisplayName} was invited`, Theme.Green)
					end
				end,
			})
			button.setEnabled(not own)
		end
	end)
	squadTitle.Text = if squad
		then `Your squad: {mates + 1} of {Squads.Size}. Wait at the same gate to start together.`
		else `Invite up to {Squads.Size - 1} players in this depot. Squads start together and cannot hurt each other.`
	squadLeave.setEnabled(squad ~= nil)
end

local function buildSquad(page: Frame)
	squadTitle = Components.label(page, "", UDim2.new(1, -170, 0, 48), nil, 13)
	squadLeave = Components.button(page, {
		name = "LeaveSquad",
		text = "Leave squad",
		color = "red",
		size = UDim2.fromOffset(160, 48),
		position = UDim2.new(1, -160, 0, 0),
		onClick = function()
			Components.request("LeaveSquad")
		end,
	})
	squadGrid = Components.grid(page, UDim2.new(1, 0, 1, -56), UDim2.fromOffset(0, 54), Vector2.new(290, 60))
end

local function setShown(on: boolean)
	shown = on
	content.Enabled = on
	backdrop.Enabled = on
	if on then
		Components.focus(if tab == "Deploy" then deploy.face else tabs[tab].button.face)
	else
		Components.unfocus(main)
	end
	changed()
end

function Hideout.isOpen(): boolean
	return shown
end

function Hideout.close()
	setShown(false)
end

function Hideout.open(name: string, atGate: number?)
	if State.place ~= "Lobby" or State.travel then
		return
	end
	gate = atGate or gate
	local view = State.gates and State.gates[gate]
	if not atGate and view and view.info.status == "Closed" then
		gate = Depot.openGate() or gate
	end
	showTab(name)
	showDeploy()
	setShown(true)
end

function Hideout.start(onChange: () -> ())
	changed = onChange
	local backRoot, back = Components.screen("HotzoneHideoutBack", 3, Enum.ScreenInsets.None)
	backdrop = back
	local fill = Components.frame(backRoot, UDim2.fromScale(1, 1))
	fill.BackgroundTransparency = 0
	fill.BackgroundColor3 = Theme.Well
	fill.Active = true

	local root, gui = Components.screen("HotzoneHideout", 4)
	content = gui
	loading = Components.label(root, "Loading...", UDim2.fromScale(1, 1), nil, 24)
	main = Components.frame(root, UDim2.new(1, -16, 1, -10), UDim2.fromOffset(8, 4))
	buildHeader()
	buildDeploy(tabs.Deploy.page)
	buildStash(tabs.Stash.page)
	buildSquad(tabs.Squad.page)
	traderGrid = Components.grid(tabs.Trader.page, UDim2.fromScale(1, 1), nil, Vector2.new(120, 140))
	showTab(tab)
	showProfile()

	State.changed("profile", showProfile)
	State.changed("gates", function()
		showDeploy()
	end)
	State.changed("squad", showSquad)
	State.changed("place", Hideout.close)
	State.changed("travel", Hideout.close)
	content.Enabled = false
	backdrop.Enabled = false
end

-- Keeps the countdown on the deploy button moving.
local elapsed = 0
function Hideout.update(dt: number)
	elapsed += dt
	if elapsed >= 0.5 and content.Enabled and tab == "Deploy" then
		elapsed = 0
		showDeploy()
	end
end

return Hideout
