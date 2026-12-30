--!strict
-- What is on screen while walking through the depot: money, the menu buttons, the countdown at a gate, squad invites,
-- and the curtain that covers every change of place.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Gates = require(ReplicatedStorage.Shared.Config.Gates)
local Friends = require(ReplicatedStorage.Shared.Logic.Friends)
local Net = require(ReplicatedStorage.Shared.Net)
local Types = require(ReplicatedStorage.Shared.Types)
local Depot = require("../Controllers/Depot")
local State = require("../Controllers/State")
local Components = require("./Components")
local HudPanel = require("./HudPanel")
local Theme = require("./Theme")

local FADE_SECONDS = 0.8
local FADE = TweenInfo.new(FADE_SECONDS)

local TAB_KEYS: { [Enum.KeyCode]: string } = {
	[Enum.KeyCode.P] = "Squad",
	[Enum.KeyCode.O] = "Shop", -- I and O zoom the camera, which first person does not use
}

local LobbyHud = {}

local gui: ScreenGui
local money: TextLabel
local crate: TextLabel
local banner: Frame
local bannerText: TextLabel
local invite: Frame
local inviteText: TextLabel
local curtain: Frame
local curtainGui: ScreenGui
local curtainText: TextLabel
local isMenuOpen: () -> boolean
local isPageOpen: () -> boolean
local inviteUntil = 0
local told = 1 -- the XP multiplier the player has heard of
local elapsed = 0

local function showCrate(profile: Types.ProfileView)
	local left = profile.crateAt - os.time()
	crate.Text = if left <= 0 then "Relief Crate is ready" else `Crate in {left // 3600}h {left % 3600 // 60}m`
	crate.TextColor3 = if left <= 0 then Theme.Green else Theme.Muted
end

-- The friends' bonus, and a word when it grows while the player is in the depot.
local function bonus(): number
	local count = (Players.LocalPlayer:GetAttribute("Friends") :: number?) or 0
	local multiplier = Friends.multiplier(count)
	if multiplier > told and gui.Enabled then
		Components.toast(`Friends here: XP {Friends.text(multiplier)}`, Theme.Green)
		told = multiplier
	end
	told = math.min(told, multiplier)
	return multiplier
end

local function refresh()
	local profile = State.profile
	gui.Enabled = State.place == "Lobby" and profile ~= nil and not State.cutscene and not isMenuOpen() and not isPageOpen()
	local multiplier = bonus()
	if not gui.Enabled or not profile then
		return
	end
	money.Text = if multiplier > 1
		then `{profile.rubles} ₽ · Lv {profile.level} · XP {Friends.text(multiplier)}`
		else `{profile.rubles} ₽   ·   Level {profile.level}`
	showCrate(profile)
	invite.Visible = os.clock() < inviteUntil
	local number, view = Depot.waiting()
	banner.Visible = number ~= nil
	if number and view and view.startsAt then
		local left = math.max(0, math.ceil(view.startsAt - workspace:GetServerTimeNow()))
		local line = if left > 0 then `{Gates.List[number].leaves} in {left}` else "Loading the map..."
		bannerText.Text = `{line}\n{#view.waiting} waiting`
	end
end

local function cover()
	if State.cutscene then
		curtainGui.Enabled = false -- the cutscene has its own black
		return
	end
	local travel = State.travel
	local waiting = State.place == nil or travel ~= nil
	curtainText.Text = if travel then `Travelling: {travel}` elseif waiting then "Loading..." else ""
	if waiting then
		curtainGui.Enabled = true
		curtain.BackgroundTransparency = 0
	else
		-- A short fade hides the jump of the camera.
		curtainGui.Enabled = true
		curtain.BackgroundTransparency = 0
		TweenService:Create(curtain, FADE, { BackgroundTransparency = 1 }):Play()
		task.delay(FADE_SECONDS, function()
			if State.place ~= nil and State.travel == nil then
				curtainGui.Enabled = false
			end
		end)
	end
end

local function answer(yes: boolean)
	inviteUntil = 0
	refresh()
	Components.request("AnswerSquad", yes)
end

-- The mouse may be locked to the camera, so everything on this screen has a key too.
local function key(name: string): string
	return if UserInputService.KeyboardEnabled then " " .. Components.key(name) else ""
end

function LobbyHud.start(
	openMenu: (tab: string, gate: number?) -> (),
	menuIsOpen: () -> boolean,
	closeMenu: () -> (),
	openPage: (page: string) -> (),
	pageIsOpen: () -> boolean,
	closePage: () -> ()
)
	isMenuOpen = menuIsOpen
	isPageOpen = pageIsOpen
	-- The backpack is a page of the full-screen menu. The stash is a place in the depot.
	local function show(tab: string)
		if tab == "Backpack" or tab == "Shop" then
			closeMenu()
			openPage(if tab == "Shop" then "shop" else "inventory")
		else
			openMenu(tab)
		end
	end
	local function toggleMenu()
		if menuIsOpen() then
			closeMenu()
		else
			openMenu("Deploy", (Depot.waiting()))
		end
	end
	local function leaveGate()
		Net.event("LeaveGate"):FireServer()
	end
	local root, screen = Components.screen("HotzoneLobby", 3)
	gui = screen
	local purse = Components.panel(root, UDim2.fromOffset(250, 54), UDim2.fromOffset(8, 4))
	local moneyIcon = HudPanel.icon(purse, "Money", UDim2.fromOffset(24, 22), UDim2.fromOffset(6, 5))
	local crateIcon = HudPanel.icon(purse, "Crate", UDim2.fromOffset(24, 22), UDim2.fromOffset(6, 28))
	local indent = if moneyIcon and crateIcon then 36 else 12
	money = Components.label(purse, "", UDim2.fromOffset(240 - indent, 24), UDim2.fromOffset(indent, 4), 17)
	money.TextXAlignment = Enum.TextXAlignment.Left
	-- With the friends' bonus the line is long; it shrinks rather than wraps.
	money.TextScaled = true
	money.TextWrapped = false
	local limit = Instance.new("UITextSizeConstraint")
	limit.MaxTextSize = 17
	limit.Parent = money
	crate = Components.label(purse, "", UDim2.fromOffset(240 - indent, 20), UDim2.fromOffset(indent, 30), 14)
	crate.TextXAlignment = Enum.TextXAlignment.Left

	local bar = Components.frame(root, UDim2.fromOffset(448, 52), UDim2.new(0.5, 0, 1, -8))
	bar.AnchorPoint = Vector2.new(0.5, 1)
	local x = 0
	local tabs: { { any } } = { { "Deploy", "DEPLOY", 136, "green", "M" }, { "Backpack", "Backpack", 108, "olive", "I" }, { "Squad", "Squad", 96, "olive", "P" }, { "Shop", "Shop", 96, "yellow", "O" } }
	for _, entry in tabs do
		local tab, label, width, color = entry[1] :: string, entry[2] :: string, entry[3] :: number, entry[4] :: string
		Components.button(bar, {
			name = `Open{tab}`,
			text = label .. key(entry[5] :: string),
			color = color,
			size = UDim2.fromOffset(width, 52),
			position = UDim2.fromOffset(x, 0),
			textSize = if tab == "Deploy" then 20 else 15,
			onClick = function()
				if tab == "Deploy" then
					openMenu(tab, (Depot.waiting()))
				else
					show(tab)
				end
			end,
		})
		x += width + 4
	end

	if UserInputService.KeyboardEnabled then
		local hint = Components.label(root, "V  Free mouse", UDim2.fromOffset(200, 18), UDim2.new(0.5, 0, 1, -64), 13)
		hint.AnchorPoint = Vector2.new(0.5, 1)
		hint.TextColor3 = Theme.Muted
	end

	local body, holder = Components.panel(root, UDim2.fromOffset(300, 60), UDim2.new(0.5, 0, 0, 8), Vector2.new(0.5, 0))
	banner = holder
	bannerText = Components.label(body, "", UDim2.new(1, -108, 1, -8), UDim2.fromOffset(8, 4), 15)
	Components.button(body, {
		name = "LeaveGate",
		text = "Cancel" .. key("X"),
		color = "red",
		size = UDim2.fromOffset(88, 44),
		position = UDim2.new(1, -96, 0, 8),
		onClick = leaveGate,
	})

	local card, cardRoot = Components.panel(root, UDim2.fromOffset(220, 92), UDim2.new(1, -8, 0.5, 0), Vector2.new(1, 0.5))
	invite = cardRoot
	inviteText = Components.label(card, "", UDim2.new(1, -16, 0, 30), UDim2.fromOffset(8, 6), 13)
	for index, yes in { true, false } do
		Components.button(card, {
			name = if yes then "AcceptSquad" else "DeclineSquad",
			text = if yes then "Join" .. key("Y") else "No" .. key("N"),
			color = if yes then "green" else "red",
			size = UDim2.new(0.5, -12, 0, 46),
			position = UDim2.new(if index == 1 then 0 else 0.5, if index == 1 then 8 else 4, 0, 38),
			onClick = function()
				answer(yes)
			end,
		})
	end

	local coverRoot, coverGui = Components.screen("HotzoneCurtain", 20, Enum.ScreenInsets.None)
	curtainGui = coverGui
	curtain = Components.frame(coverRoot, UDim2.fromScale(1, 1))
	curtain.BackgroundColor3 = Theme.Ink
	curtain.Active = false
	curtainText = Components.label(curtain, "", UDim2.fromScale(1, 1), nil, 24)

	UserInputService.InputBegan:Connect(function(input, processed)
		local code = input.KeyCode
		-- Roblox's camera takes I (zoom in) and Tab for itself, so both arrive as already used.
		local ours = code == Enum.KeyCode.I or code == Enum.KeyCode.Tab
		if (processed and not ours) or State.place ~= "Lobby" or UserInputService:GetFocusedTextBox() then
			return
		end
		if pageIsOpen() then
			-- The page on top takes the keys; the bag key closes it again.
			if code == Enum.KeyCode.I or code == Enum.KeyCode.Tab then
				closePage()
			end
		elseif code == Enum.KeyCode.M or code == Enum.KeyCode.DPadUp then
			toggleMenu()
		elseif code == Enum.KeyCode.I or code == Enum.KeyCode.Tab or code == Enum.KeyCode.DPadLeft then
			show("Backpack")
		elseif TAB_KEYS[code] then
			show(TAB_KEYS[code])
		elseif code == Enum.KeyCode.X and Depot.waiting() then
			leaveGate()
		elseif os.clock() < inviteUntil and (code == Enum.KeyCode.Y or code == Enum.KeyCode.N) then
			answer(code == Enum.KeyCode.Y)
		end
	end)

	State.changed("profile", refresh)
	State.changed("gates", refresh)
	State.changed("place", function()
		cover()
		refresh()
	end)
	State.changed("travel", cover)
	State.changed("cutscene", function()
		cover()
		refresh()
	end)
	State.changed("invite", function(view: { name: string, seconds: number })
		inviteUntil = os.clock() + view.seconds
		inviteText.Text = `{view.name} invites you to a squad`
		refresh()
	end)
	Players.LocalPlayer:GetAttributeChangedSignal("Friends"):Connect(refresh)
	Players.LocalPlayer:GetAttributeChangedSignal("Squad"):Connect(function()
		State.set("squad", Players.LocalPlayer:GetAttribute("Squad"))
	end)
	cover()
	refresh()
end

function LobbyHud.refresh()
	refresh()
end

function LobbyHud.update(dt: number)
	elapsed += dt
	if elapsed >= 0.25 then
		elapsed = 0
		refresh()
	end
end

return LobbyHud
