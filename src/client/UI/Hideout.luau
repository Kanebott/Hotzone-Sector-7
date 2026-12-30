--!strict
-- The screen at a loading bay: deploy and squad. Opened by the buttons on screen or a gate.
-- Flat dark panels on the same 1672 x 941 canvas as the inventory and the map.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Blocks = require(ReplicatedStorage.Shared.Config.Blocks)
local Danger = require(ReplicatedStorage.Shared.Config.Danger)
local Gates = require(ReplicatedStorage.Shared.Config.Gates)
local MapPictures = require(ReplicatedStorage.Shared.Config.MapPictures)
local Squads = require(ReplicatedStorage.Shared.Config.Squads)
local Net = require(ReplicatedStorage.Shared.Net)
local Inventory = require(ReplicatedStorage.Shared.Logic.Inventory)
local Loadout = require(ReplicatedStorage.Shared.Logic.Loadout)
local Types = require(ReplicatedStorage.Shared.Types)
local Depot = require("../Controllers/Depot")
local Invites = require("../Controllers/Invites")
local State = require("../Controllers/State")
local Components = require("./Components")
local ContextMenu = require("./ContextMenu")
local ItemActions = require("./ItemActions")
local Theme = require("./TacticalTheme")
local Kit = require("./Menu/Kit")
local Parts = require("./Menu/Parts")
local Split = require("./Menu/Split")

local TABS = { "Deploy", "Squad" }
local CARD_W, CARD_STEP, PICTURE_H = 385, 406, 252
local SLOT_W, SLOT_H, COLUMNS = 140, 124, 8

type Card = {
	edge: UIStroke,
	picture: ImageLabel,
	maps: TextLabel,
	status: TextLabel,
}

local Hideout = {}

local gui: ScreenGui
local backdrop: ScreenGui
local canvas: Frame
local changed: () -> ()
local openPage: (page: string) -> ()
local loading: TextLabel
local main: Frame
local rubles: TextLabel
local level: TextLabel
local xpBar: Frame
local xpText: TextLabel
local sickness: Frame
local tabs: { [string]: { button: Kit.Button, page: Frame } } = {}

local cards: { Card } = {}
local gearScroll: ScrollingFrame
local splitLayer: Frame
local gearEmpty: TextLabel
local weightText: TextLabel
local weightFill: Frame
local gateTitle: TextLabel
local risk: TextLabel
local closedLabel: TextLabel
local rookieState: TextLabel
local rookieKnob: Frame
local deploy: Kit.Button
local deployText: TextLabel

local squadTitle: TextLabel
local squadGrid: ScrollingFrame
local squadLeave: Kit.Button

local tab = "Deploy"
local gate = 1
local shown = false
local rookie = true
local deploying = false
local drawnGear = "" -- what the slots show, so they are only rebuilt when it changes

-- What goes along is what is packed in the backpack.
local function request(): Loadout.Request
	local items = {}
	local profile = State.profile
	if profile then
		for _, uid in profile.loadout do
			local stack = Inventory.find(profile.stash, uid)
			if stack then
				table.insert(items, { uid = uid, n = stack.n })
			end
		end
	end
	return { rookie = rookie, items = items }
end

-- Runs the server's own loadout rules without a weight limit, to show the weight.
local function preview(): { Types.Stack }
	local profile = State.profile :: Types.ProfileView
	local uid = profile.stashSlots * 1000
	local gear = Loadout(profile.stash, request(), math.huge, function()
		uid += 1
		return uid
	end)
	return gear or {}
end

-- The map whose picture stands for a gate: the one its run is on, else the first of its danger level.
local function blockOf(number: number): string?
	local view = State.gates and State.gates[number]
	if view and view.info.block then
		return view.info.block
	end
	local ids: { string } = {}
	for id, block in Blocks.Pool do
		if block.danger == number and block.weight > 0 then
			table.insert(ids, id :: string)
		end
	end
	table.sort(ids)
	return ids[1]
end

-- What is packed, then what the free rookie kit adds.
local function carried(gear: { Types.Stack }): { Types.Stack }
	local profile = State.profile :: Types.ProfileView
	local list = {}
	for _, uid in profile.loadout do
		local stack = Inventory.find(profile.stash, uid)
		if stack then
			table.insert(list, stack)
		end
	end
	for _, stack in gear do
		if stack.bound then
			table.insert(list, stack)
		end
	end
	return list
end

local showDeploy: () -> ()

local function showGear(list: { Types.Stack })
	local key = {}
	for _, stack in list do
		table.insert(key, `{stack.uid}:{stack.id}:{stack.n}:{stack.dur}:{stack.bound}`)
	end
	local now = table.concat(key, " ")
	if now == drawnGear then
		return
	end
	drawnGear = now
	local rows = math.max(2, math.ceil(#list / COLUMNS))
	Components.rebuild(gearScroll, function()
		gearScroll.CanvasSize = UDim2.fromOffset(0, rows * (SLOT_H + 6))
		for index = 1, rows * COLUMNS do
			local x = (index - 1) % COLUMNS * (SLOT_W + 6)
			local y = (index - 1) // COLUMNS * (SLOT_H + 6)
			local stack = list[index]
			-- Rookie gear is not in the stash: it can only be looked at.
			local pick = if stack and not stack.bound
				then function()
					Hideout.open("Backpack")
				end
				else nil
			local slot = Parts.slot(gearScroll, x, y, SLOT_W, SLOT_H, stack, nil, pick)
			if stack and pick then
				Kit.text(slot, 8, 4, `{Kit.money(Inventory.worth(stack) * stack.n)} ₽`, 18, Theme.Orange)
				local button = slot :: TextButton
				button.MouseButton2Click:Connect(function()
					ItemActions.stored(stack, function()
						showDeploy()
					end, function()
						Split.open(stack.uid)
						showDeploy()
					end)
				end)
			elseif stack then
				Kit.text(slot, 8, 4, "ROOKIE", 18, Theme.Muted)
			end
		end
	end)
	gearEmpty.Visible = #list == 0
end

function showDeploy()
	local profile = State.profile
	if not profile then
		return
	end
	Kit.clear(splitLayer)
	Split.draw(splitLayer, profile.stash, false, showDeploy)
	local gear = preview()
	local list = carried(gear)
	showGear(list)

	local weight = Inventory.weight(gear)
	local capacity = Inventory.capacity(gear, profile.capacityKg)
	local over = weight > capacity
	weightText.Text = string.format("WEIGHT  %.1f / %d KG", weight, capacity)
	weightText.TextColor3 = if over then Theme.Red else Theme.Text
	weightFill.Size = UDim2.fromOffset(math.floor(300 * math.clamp(weight / math.max(capacity, 1), 0, 1)), 8)
	weightFill.BackgroundColor3 = if over then Theme.Red else Theme.Muted

	local atRisk = 0
	for _, stack in list do
		atRisk += if stack.bound then 0 else Inventory.worth(stack) * stack.n
	end
	risk.Text = `{Kit.money(atRisk)} ₽`
	rookieState.Text = if rookie then "ON" else "OFF"
	rookieState.TextColor3 = if rookie then Theme.Green else Theme.Muted
	rookieKnob.Position = UDim2.fromOffset(if rookie then 34 else 2, 2)
	rookieKnob.BackgroundColor3 = if rookie then Theme.Green else Theme.Muted

	for number, card in cards do
		local status, color = Depot.status(number)
		local ids = blockOf(number)
		local pictures = ids and MapPictures.Blocks[ids]
		local image = if not pictures then 0 elseif pictures.full > 0 then pictures.full
			elseif pictures.gray > 0 then pictures.gray else pictures.top
		card.picture.Image = if image > 0 then `rbxassetid://{image}` else ""
		local light = if number == gate then 1 else 0.6
		card.picture.ImageColor3 = Color3.new(light, light, light)
		card.edge.Color = if number == gate then Theme.Orange else Theme.Line
		card.edge.Thickness = if number == gate then 3 else 1.5
		card.maps.Text = string.upper(Depot.maps(number))
		card.status.Text = status:upper()
		card.status.TextColor3 = if color == Color3.new() then Theme.Text else color
	end

	local waiting = Depot.waiting()
	local view = State.gates and State.gates[gate]
	gateTitle.Text = `GATE {gate} · {string.upper(Gates.List[gate].name)}`
	local closed = view ~= nil and view.info.status == "Closed"
	local open = Depot.openGate()
	closedLabel.Text = if closed and open
		then `This server plays one map at a time. Gate {open} is in use: {Depot.maps(open)}.`
		else "If you die, all of it is gone."
	closedLabel.TextColor3 = if closed and open then Theme.Orange else Theme.Muted
	local reason: string?
	if not view then
		reason = "Please wait"
	elseif view.info.status ~= "Open" then
		reason = if closed then "Closed" elseif view.info.status == "Late" then "Too late" else "Preparing"
	end
	if not reason and over then
		reason = "Too heavy"
	end
	local text, style, enabled
	if closed and open then
		text, style, enabled = `GO TO GATE {open}`, "on", true
	elseif waiting == gate then
		text, style, enabled = "CANCEL", "red", true
	else
		enabled = reason == nil and not deploying
		text = if deploying then "Please wait" else reason or "DEPLOY"
		style = "green"
	end
	deploy.setEnabled(enabled)
	deploy.face.BackgroundColor3 = if style == "red" then Theme.RedBg elseif style == "on" then Theme.TabActive else Theme.GreenBg
	deployText.Text = text
	deployText.TextColor3 = if not enabled then Theme.Muted elseif style == "red" then Theme.Red elseif style == "on" then Theme.Text else Theme.Green
end

local showSquad: () -> ()

local function showProfile()
	local profile = State.profile
	loading.Visible = profile == nil
	main.Visible = profile ~= nil
	if not profile then
		return
	end
	rubles.Text = `{Kit.money(profile.rubles)} ₽`
	level.Text = `LEVEL {profile.level}`
	xpText.Text = `{profile.xp} / {profile.xpNeeded} XP`
	xpBar.Size = UDim2.fromOffset(math.floor(220 * math.clamp(profile.xp / math.max(profile.xpNeeded, 1), 0, 1)), 12)
	sickness.Visible = profile.radSickness
	drawnGear = "?" -- a stack may have changed in ways the key does not show, like its attachments
	showDeploy()
end

local function showTab(name: string)
	tab = name
	ContextMenu.close()
	if name == "Squad" then
		showSquad()
	end
	for key, entry in tabs do
		local on = key == name
		entry.page.Visible = on
		entry.button.face.BackgroundColor3 = if on then Theme.TabActive else Theme.Panel
		entry.button.face.TextColor3 = if on then Color3.new(1, 1, 1) else Theme.Muted
	end
end

local function buildHeader()
	Kit.rect(main, 38, 14, 1600, 50, Theme.Panel, Theme.Line)
	for index, name in TABS do
		local button = Kit.button(main, name, 38 + (index - 1) * 264, 14, 260, 50, string.upper(name), "plain", function()
			showTab(name)
		end)
		local page = Kit.rect(main, 0, 0, Kit.WIDTH, Kit.HEIGHT)
		page.Name = `{name}Page`
		tabs[name] = { button = button, page = page }
	end
	rubles = Kit.text(main, 1020, 23, "", 26, Theme.Orange, "Right", 180)
	level = Kit.text(main, 1050, 23, "", 26, Theme.Text, "Left", 120)
	level.TextWrapped = false
	local track = Kit.rect(main, 1180, 33, 220, 12, Theme.Head)
	xpBar = Kit.rect(track, 0, 0, 0, 12, Theme.Text)
	xpText = Kit.text(main, 1566, 26, "", 20, Theme.Muted, "Right", 156)
	xpText.TextWrapped = false
	local close = Kit.button(main, "CloseMenu", 1582, 18, 50, 42, "X", "red", function()
		Hideout.close()
	end)
	close.face.Modal = true

	sickness = Kit.rect(main, 570, 14, 400, 50)
	Kit.text(sickness, 8, 13, "RAD SICKNESS", 20, Theme.Red)
	Kit.button(sickness, "Treat", 180, 4, 120, 42, "TREAT", "red", function()
		Components.request("TreatSickness")
	end).face.TextSize = 19
end

local function buildCard(page: Frame, number: number): Card
	local button = Kit.button(page, `Gate{number}`, 35 + (number - 1) * CARD_STEP, 91, CARD_W, 430, "", "plain", function()
		gate = number
		showDeploy()
	end)
	local face = button.face
	face.BackgroundColor3 = Theme.Panel
	face.AutoButtonColor = false

	local picture = Instance.new("ImageLabel")
	picture.BorderSizePixel = 0
	picture.BackgroundColor3 = Theme.Slot
	picture.Size = UDim2.fromOffset(CARD_W, PICTURE_H)
	picture.ScaleType = Enum.ScaleType.Crop
	picture.Parent = face
	local chip = Kit.rect(face, 12, 12, 56, 56, Theme.Bg, Theme.Bright)
	Kit.text(chip, 28, 8, tostring(number), 34, Color3.new(1, 1, 1), "Center", 56)
	local band = Kit.rect(face, 0, PICTURE_H - 48, CARD_W, 48, Theme.Bg)
	band.BackgroundTransparency = 0.18
	Kit.text(band, 16, 8, string.upper(Gates.List[number].name), 28)

	local maps = Kit.text(face, 16, 264, "", 19)
	maps.Size = UDim2.fromOffset(CARD_W - 32, 30)
	maps.TextTruncate = Enum.TextTruncate.AtEnd
	local danger = Danger.Levels[number]
	local color = if number > 2 then Theme.Red else Theme.Orange
	Kit.text(face, 16, 302, "THREAT", 20, Theme.Muted)
	for step = 1, #Gates.List do
		Kit.rect(face, 108 + (step - 1) * 28, 306, 22, 14, if step <= number then color else Theme.Head)
	end
	-- The longest name does not fit beside the bars.
	local threat = if number == 4 then "Very high" else danger.name
	Kit.text(face, 373, 304, string.upper(threat), 16, color, "Right", 140).TextWrapped = false
	Kit.text(face, 16, 336, "Artifact in anomaly", 20, Theme.Muted)
	Kit.text(face, 369, 336, `{math.floor(danger.artifact * 100 + 0.5)}%`, 20, Theme.Text, "Right", 100)
	Kit.text(face, 16, 362, "Mutants", 20, Theme.Muted)
	Kit.text(face, 369, 362, `×{danger.mutants}`, 20, Theme.Text, "Right", 100)
	local status = Kit.text(face, 16, 396, "", 20)
	status.Size = UDim2.fromOffset(CARD_W - 32, 26)
	status.TextTruncate = Enum.TextTruncate.AtEnd

	return {
		edge = face:FindFirstChildOfClass("UIStroke") :: UIStroke,
		picture = picture,
		maps = maps,
		status = status,
	}
end

local function buildDeploy(page: Frame)
	for number in Gates.List do
		cards[number] = buildCard(page, number)
	end

	local bag = Kit.panel(page, 35, 540, 1192, 375, "WHAT YOU TAKE IN")
	Kit.text(bag, 1174, 8, "Everything here can be lost", 22, Theme.Muted, "Right", 400)
	gearScroll = Instance.new("ScrollingFrame")
	gearScroll.Name = "Gear"
	gearScroll.BackgroundTransparency = 1
	gearScroll.BorderSizePixel = 0
	gearScroll.Position = UDim2.fromOffset(16, 56)
	gearScroll.Size = UDim2.fromOffset(COLUMNS * (SLOT_W + 6) + 2, 2 * (SLOT_H + 6))
	gearScroll.ScrollBarThickness = 6
	gearScroll.ScrollingDirection = Enum.ScrollingDirection.Y
	gearScroll.Selectable = false
	gearScroll.Parent = bag
	gearEmpty = Kit.text(bag, 596, 164, "Your backpack is empty. Pack it, or take the free rookie kit.", 24, Theme.Muted, "Center", 800)
	gearEmpty.Size = UDim2.fromOffset(800, 32)
	weightText = Kit.text(bag, 16, 332, "", 22)
	local track = Kit.rect(bag, 320, 342, 300, 8, Theme.Head)
	weightFill = Kit.rect(track, 0, 0, 0, 8, Theme.Muted)
	Kit.button(bag, "DeployStash", 768, 324, 200, 42, "OPEN STASH", "plain", function()
		Hideout.open("Stash")
	end)
	Kit.button(bag, "PackBackpack", 980, 324, 200, 42, "OPEN BACKPACK", "plain", function()
		Hideout.open("Backpack")
	end)

	local side = Kit.panel(page, 1244, 540, 394, 375, "")
	gateTitle = Kit.text(side, 18, 6, "", 27)
	gateTitle.TextWrapped = false
	Kit.text(side, 18, 60, "VALUE AT RISK", 22, Theme.Muted)
	risk = Kit.text(side, 376, 48, "", 44, Theme.Orange, "Right", 220)
	risk.TextWrapped = false
	closedLabel = Kit.text(side, 18, 112, "", 19, Theme.Muted, "Left", 358)
	closedLabel.Size = UDim2.fromOffset(358, 66)
	local toggle = Kit.button(side, "Rookie", 18, 186, 358, 56, "", "plain", function()
		rookie = not rookie
		showDeploy()
	end).face
	Kit.text(toggle, 16, 15, "FREE ROOKIE KIT", 21)
	rookieState = Kit.text(toggle, 270, 17, "", 18, Theme.Muted, "Right", 50)
	local slider = Kit.rect(toggle, 280, 14, 64, 28, Theme.Slot, Theme.Bright)
	rookieKnob = Kit.rect(slider, 2, 2, 28, 24, Theme.Muted)

	deploy = Kit.button(side, "StartRun", 18, 266, 358, 92, "", "green", function()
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
		local joined = Components.request("JoinGate", gate, request())
		deploying = false
		if joined then
			Hideout.close()
		end
		showDeploy()
	end)
	deployText = Kit.text(deploy.face, 179, 22, "DEPLOY", 40, Theme.Green, "Center", 350)
	deployText.Size = UDim2.fromOffset(350, 48)
end

function showSquad()
	local me = Players.LocalPlayer
	local squad = me:GetAttribute("Squad")
	local mates = 0
	local count = 0
	Components.rebuild(squadGrid, function()
		for _, player in Players:GetPlayers() do
			if player == me then
				continue
			end
			local own = squad ~= nil and player:GetAttribute("Squad") == squad
			mates += if own then 1 else 0
			local column, row = count % 3, count // 3
			count += 1
			local card = Kit.rect(squadGrid, column * 522 + 2, row * 76 + 2, 510, 66, Theme.Slot, if own then Theme.Green else Theme.Line)
			card.Name = player.Name
			Kit.text(card, 16, 19, player.DisplayName, 24, Theme.Text, "Left", 300).TextWrapped = false
			local button = Kit.button(card, "Invite", 356, 10, 144, 46, if own then "IN SQUAD" else "INVITE", "green", function()
				if Components.request("InviteSquad", player.UserId) then
					Components.toast(`{player.DisplayName} was invited`, Theme.Green)
				end
			end)
			button.setEnabled(not own)
		end
		squadGrid.CanvasSize = UDim2.fromOffset(0, math.ceil(count / 3) * 76 + 4)
	end)
	squadTitle.Text = if squad
		then `Your squad: {mates + 1} of {Squads.Size}. Wait at the same gate to start together.`
		else `Invite up to {Squads.Size - 1} players in this depot. Squads start together and cannot hurt each other.`
	squadLeave.setEnabled(squad ~= nil)
end

local function buildSquad(page: Frame)
	local panel = Kit.panel(page, 35, 91, 1603, 824, "SQUAD")
	squadTitle = Kit.text(panel, 18, 62, "", 23, Theme.Muted)
	squadTitle.Size = UDim2.fromOffset(1100, 30)
	Kit.button(panel, "InviteFriends", 1150, 54, 220, 46, "INVITE FRIENDS", "green", Invites.open)
	squadLeave = Kit.button(panel, "LeaveSquad", 1385, 54, 200, 46, "LEAVE SQUAD", "red", function()
		Components.request("LeaveSquad")
	end)
	squadGrid = Instance.new("ScrollingFrame")
	squadGrid.BackgroundTransparency = 1
	squadGrid.BorderSizePixel = 0
	squadGrid.Position = UDim2.fromOffset(16, 114)
	squadGrid.Size = UDim2.fromOffset(1571, 694)
	squadGrid.ScrollBarThickness = 6
	squadGrid.ScrollingDirection = Enum.ScrollingDirection.Y
	squadGrid.Selectable = false
	squadGrid.Parent = panel
end

local function setShown(on: boolean)
	shown = on
	gui.Enabled = on
	backdrop.Enabled = on
	if on then
		Components.focus(if tab == "Deploy" then deploy.face else tabs[tab].button.face)
	else
		ContextMenu.close()
		Components.unfocus(canvas)
	end
	changed()
end

-- Walking onto the pad a squad mate waits at: the same as pressing DEPLOY there.
function Hideout.join(atGate: number)
	if deploying or State.place ~= "Lobby" or State.travel then
		return
	end
	deploying = true
	gate = atGate
	local joined = Components.request("JoinGate", atGate, request())
	deploying = false
	if joined then
		Hideout.close()
		Components.toast(`You joined your squad: {Gates.List[atGate].name}`, Theme.Green)
	end
	showDeploy()
end

function Hideout.isOpen(): boolean
	return shown
end

function Hideout.close()
	Split.close()
	setShown(false)
end

function Hideout.open(name: string, atGate: number?)
	if State.place ~= "Lobby" or State.travel then
		return
	end
	-- The stash and the backpack are pages of the full-screen menu.
	if name == "Stash" or name == "Backpack" then
		setShown(false)
		openPage(if name == "Stash" then "stash" else "inventory")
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

function Hideout.start(onChange: () -> (), page: (page: string) -> ())
	changed = onChange
	openPage = page
	local backRoot, back = Components.screen("HotzoneHideoutBack", 3, Enum.ScreenInsets.None)
	backdrop = back
	local fill = Components.frame(backRoot, UDim2.fromScale(1, 1))
	fill.BackgroundTransparency = 0
	fill.BackgroundColor3 = Theme.Bg
	fill.Active = true

	canvas, gui = Kit.screen("HotzoneHideout", 4)
	loading = Kit.text(canvas, Kit.WIDTH / 2, 440, "Loading...", 34, Theme.Muted, "Center")
	main = Kit.rect(canvas, 0, 0, Kit.WIDTH, Kit.HEIGHT)
	splitLayer = Kit.rect(canvas, 0, 0, Kit.WIDTH, Kit.HEIGHT)
	splitLayer.BackgroundTransparency = 1
	splitLayer.ZIndex = 30
	buildHeader()
	buildDeploy(tabs.Deploy.page)
	buildSquad(tabs.Squad.page)
	showTab(tab)
	showProfile()

	State.changed("profile", showProfile)
	State.changed("gates", function()
		showDeploy()
	end)
	State.changed("squad", showSquad)
	State.changed("place", Hideout.close)
	State.changed("travel", Hideout.close)
	gui.Enabled = false
	backdrop.Enabled = false
end

-- Keeps the countdown on the deploy button moving.
local elapsed = 0
function Hideout.update(dt: number)
	elapsed += dt
	if elapsed >= 0.5 and gui.Enabled and tab == "Deploy" then
		elapsed = 0
		showDeploy()
	end
end

return Hideout
