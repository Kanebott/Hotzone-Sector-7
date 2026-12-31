--!strict
-- The trading screen, in the look of the inventory. It opens when both sides of a booth are taken.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config.Trade)
local Net = require(ReplicatedStorage.Shared.Net)
local Stacks = require(ReplicatedStorage.Shared.Logic.Inventory)
local Types = require(ReplicatedStorage.Shared.Types)
local State = require("../Controllers/State")
local Components = require("./Components")
local Theme = require("./TacticalTheme")
local Kit = require("./Menu/Kit")
local Parts = require("./Menu/Parts")

local Trade = {}

local canvas: Frame
local gui: ScreenGui
local view: Types.TradeView?
local scrolled = Vector2.zero
local ticking: () -> () = function() end

local function send(name: string, ...: any)
	Components.request(name, ...)
end

function Trade.isOpen(): boolean
	return if gui then gui.Enabled else false
end

local function hide()
	if gui.Enabled then
		gui.Enabled = false
		Components.unfocus(canvas)
	end
end

-- Steps away from the booth.
function Trade.close()
	if view then
		view = nil
		Net.event("TradeLeave"):FireServer()
	end
	hide()
end

local function money(amount: number): string
	return `{Kit.money(amount)} ₽`
end

local function slot(parent: Instance, x: number, y: number, size: number, stack: Types.Stack?, onPick: ((uid: number) -> ())?): Frame | TextButton
	local holder = Parts.slot(parent, x, y, size, size, stack, nil, onPick)
	if stack then
		local value = Kit.text(holder, 7, 3, money(Stacks.worth(stack) * stack.n), 16, Theme.Orange)
		value.Name = "Worth"
	end
	return holder
end

local function offer(x: number, title: string, items: { Types.Stack }, accepted: boolean, onPick: ((uid: number) -> ())?): Frame
	local panel = Kit.panel(canvas, x, 91, 471, 430, title)
	Parts.value(panel, 471, items)
	for index = 1, Config.MaxOffer do
		slot(panel, 13 + (index - 1) % 4 * 111, 56 + (index - 1) // 4 * 111, 111, items[index], onPick)
	end
	local status = Kit.rect(panel, 13, 296, 444, 116, if accepted then Theme.GreenBg else Theme.Head, if accepted then Theme.Green else Theme.Line)
	local label = Kit.text(status, 222, 38, if accepted then "✔ ACCEPTED" else "CHOOSING...", 34, if accepted then Theme.Green else Theme.Muted, "Center", 440)
	label.Name = "Status"
	label.TextWrapped = false
	return panel
end

local function draw()
	local now = view
	local profile = State.profile
	ticking = function() end
	if not now or not now.partner or not profile then
		hide()
		return
	end
	local partner = now.partner :: string
	local was = gui.Enabled
	gui.Enabled = true
	Components.rebuild(canvas, function()
		local bar = Kit.rect(canvas, 38, 14, 1600, 50, Theme.Panel, Theme.Line)
		local tab = Kit.rect(bar, 0, 0, 260, 50, Theme.TabActive, Theme.Bright)
		Kit.text(tab, 130, 9, "TRADE", 26, Color3.new(1, 1, 1), "Center", 250)
		Kit.text(bar, 284, 10, `BOOTH {now.booth}  ·  WITH {string.upper(partner)}`, 24, Theme.Muted, "Left", 1000).TextWrapped = false
		local close = Kit.button(bar, "CloseTrade", 1544, 4, 50, 42, "X", "red", Trade.close)
		close.face.Modal = true -- frees the mouse in first person

		local total = Stacks.stored(profile.stash, profile.loadout)
		local mine = Kit.panel(canvas, 35, 91, 630, 824, `YOUR ITEMS  {total} / {profile.stashSlots}`)
		Parts.value(mine, 630, profile.stash)
		local columns, cell = 6, 101
		local rows = math.max(6, math.ceil(#profile.stash / columns))
		local scroll = Instance.new("ScrollingFrame")
		scroll.Name = "Items"
		scroll.BackgroundTransparency = 1
		scroll.BorderSizePixel = 0
		scroll.Position = UDim2.fromOffset(11, 52)
		scroll.Size = UDim2.fromOffset(columns * cell + 8, 6 * cell)
		scroll.CanvasSize = UDim2.fromOffset(0, rows * cell)
		scroll.ScrollBarThickness = 6
		scroll.ScrollingDirection = Enum.ScrollingDirection.Y
		scroll.Selectable = false
		scroll.CanvasPosition = scrolled
		scroll.Parent = mine
		scroll:GetPropertyChangedSignal("CanvasPosition"):Connect(function()
			scrolled = scroll.CanvasPosition
		end)
		local function put(uid: number)
			send("TradeOffer", uid, true)
		end
		local function take(uid: number)
			send("TradeOffer", uid, false)
		end
		for index = 1, rows * columns do
			local stack = profile.stash[index]
			local x, y = (index - 1) % columns * cell, (index - 1) // columns * cell
			if stack and Stacks.find(now.mine, stack.uid) then
				local holder = slot(scroll, x, y, cell, stack, take)
				local dim = Kit.rect(holder, 0, 0, cell, cell, Theme.Bg)
				dim.BackgroundTransparency = 0.28
				dim.ZIndex = 2
				Kit.text(dim, cell / 2, cell / 2 - 10, "OFFERED", 17, Theme.Text, "Center", cell).ZIndex = 3
			else
				local holder = slot(scroll, x, y, cell, stack, put)
				if stack and table.find(profile.loadout, stack.uid) then
					Kit.text(holder, 7, cell - 24, "BAG", 16, Theme.Muted)
				end
			end
		end
		Kit.text(mine, 18, 700, "Click to offer, click again to take back.\nBAG marks what is in your backpack.", 21, Theme.Muted, "Left", 600)

		offer(681, "YOUR OFFER", now.mine, now.accepted, take)
		offer(1166, "THEIR OFFER", now.theirs, now.partnerAccepted, nil)

		local give, get = Stacks.value(now.mine), Stacks.value(now.theirs)
		local gain = get - give
		local colour = if gain >= 0 then Theme.Green else Theme.Red
		local sums = Kit.panel(canvas, 681, 537, 956, 180, "THIS TRADE")
		Kit.text(sums, 24, 62, "YOU GIVE", 23, Theme.Muted)
		Kit.text(sums, 330, 60, money(give), 26, Theme.Text, "Right", 220)
		Kit.text(sums, 24, 108, "YOU GET", 23, Theme.Muted)
		Kit.text(sums, 330, 106, money(get), 26, Theme.Orange, "Right", 220)
		local result = Kit.rect(sums, 370, 56, 565, 108, if gain >= 0 then Theme.GreenBg else Theme.RedBg, colour)
		Kit.text(result, 282, 14, if gain >= 0 then "YOU GAIN" else "YOU LOSE", 24, colour, "Center", 540)
		local amount = Kit.text(result, 282, 48, `{if gain >= 0 then "+" else "-"}{money(math.abs(gain))}`, 42, colour, "Center", 540)
		amount.Name = "Gain"

		local banner = Kit.rect(canvas, 681, 733, 956, 56, Theme.Head, Theme.Line)
		local said = Kit.text(banner, 478, 12, "", 28, Theme.Orange, "Center", 940)
		said.Name = "Banner"
		local version = now.version
		local accept = Kit.button(canvas, "Accept", 681, 805, 630, 110, "ACCEPT", if now.accepted then "plain" else "green", function()
			send("TradeAccept", not now.accepted, version)
		end)
		accept.face.TextSize = 38
		local cancel = Kit.button(canvas, "Cancel", 1326, 805, 311, 110, "CANCEL", "red", Trade.close)
		cancel.face.TextSize = 32

		ticking = function()
			local time = workspace:GetServerTimeNow()
			local wait = math.ceil(now.settledAt - time)
			if now.dealAt then
				said.Text = `TRADING IN {math.max(1, math.ceil(now.dealAt - time))}...`
				said.TextColor3 = Theme.Green
			elseif now.accepted then
				said.Text = `WAITING FOR {string.upper(partner)}`
			elseif wait > 0 then
				said.Text = "OFFER CHANGED, CHECK IT AGAIN"
				said.TextColor3 = Theme.Red
			else
				said.Text = ""
			end
			banner.Visible = said.Text ~= ""
			local locked = not now.accepted and (wait > 0 or (#now.mine == 0 and #now.theirs == 0))
			accept.setText(if now.accepted then "UNACCEPT" elseif wait > 0 then `WAIT {wait}...` else "ACCEPT")
			accept.setEnabled(not locked)
		end
		ticking()
	end)
	if not was then
		local first = canvas:FindFirstChild("Accept", true)
		if first then
			Components.focus(first :: GuiObject)
		end
	end
end

-- `opening` closes whatever else is on the screen; `changedOpen` follows opening and closing.
function Trade.start(opening: () -> (), changedOpen: () -> ())
	canvas, gui = Kit.screen("HotzoneTrade", 8)
	gui.Enabled = false
	Net.event("TradeSync").OnClientEvent:Connect(function(payload: any)
		local was = gui.Enabled
		if payload.closed then
			view = nil
			hide()
			if payload.closed == "TradeDone" then
				Components.toast("Trade complete", Theme.Green)
			elseif payload.closed == "TradeLeft" then
				Components.toast("The other trader left", Theme.Orange)
			end
		else
			view = payload
			if not payload.partner then
				hide()
				Components.toast(`Booth {payload.booth}: waiting for a trader on the other side`, Theme.Orange)
			else
				if not was then
					scrolled = Vector2.zero
					opening()
				end
				draw()
			end
		end
		if was ~= gui.Enabled then
			changedOpen()
		end
	end)
	State.changed("profile", function()
		if gui.Enabled then
			draw()
		end
	end)
	State.changed("place", Trade.close)
	State.changed("travel", function(travel)
		if travel then
			Trade.close()
		end
	end)
end

function Trade.update()
	if gui.Enabled then
		ticking()
	end
end

return Trade
