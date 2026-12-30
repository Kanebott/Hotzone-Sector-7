--!strict
-- Loot window of an opened container.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Containers = require(ReplicatedStorage.Shared.Config.Containers)
local Game = require(ReplicatedStorage.Shared.Config.Game)
local Items = require(ReplicatedStorage.Shared.Config.Items)
local Types = require(ReplicatedStorage.Shared.Types)
local State = require("../Controllers/State")
local Components = require("./Components")
local ContextMenu = require("./ContextMenu")
local ItemActions = require("./ItemActions")

local Loot = {}

local window: Frame
local title: TextLabel
local grid: ScrollingFrame
local takeAll: Components.Button
local empty: TextLabel

local view: Types.ContainerView?
local dismissed: number?
local openedAt: Vector3?

local function hide()
	ContextMenu.close()
	window.Visible = false
	openedAt = nil
	Components.unfocus(window)
end

function Loot.close()
	if view then
		dismissed = view.id
	end
	hide()
end

function Loot.isOpen(): boolean
	return window.Visible
end

local function show(container: Types.ContainerView?)
	view = container
	if not container or container.id == dismissed then
		hide()
		return
	end
	local kind = Containers.Types[container.type] or (Containers.Special :: any)[container.type]
	title.Text = if kind then kind.name else "Container"
	Components.rebuild(grid, function()
		for index, stack in container.items do
			local weight = string.format("%.1f kg", Items[stack.id].weight * stack.n)
			local card = Components.card(grid, stack, weight, function()
				Components.request("TakeLoot", container.id, stack.uid)
			end)
			card.LayoutOrder = index
			card.MouseButton2Click:Connect(function()
				ItemActions.loot(container.id, stack)
			end)
		end
	end)
	empty.Visible = #container.items == 0
	takeAll.setEnabled(#container.items > 0)
	if not window.Visible then
		window.Visible = true
		local body = State.root()
		openedAt = body and body.Position
		Components.focus(takeAll.face)
	end
end

function Loot.start()
	local root = Components.screen("HotzoneLoot", 5)
	local body, holder = Components.panel(root, UDim2.fromOffset(420, 236), UDim2.new(0.5, 0, 0.5, 0), Vector2.new(0.5, 0.5))
	window = holder
	window.Visible = false
	title = Components.label(body, "", UDim2.new(1, -70, 0, 34), UDim2.fromOffset(12, 8), 18)
	title.TextXAlignment = Enum.TextXAlignment.Left
	local close = Components.button(body, {
		text = "X",
		color = "red",
		size = UDim2.fromOffset(48, 48),
		position = UDim2.new(1, -56, 0, 6),
		onClick = Loot.close,
	})
	-- Frees a locked mouse while the window is open.
	close.face.Modal = true
	grid = Components.grid(body, UDim2.new(1, -16, 1, -114), UDim2.fromOffset(8, 56), Vector2.new(90, 92))
	empty = Components.label(body, "Empty", UDim2.new(1, 0, 0, 30), UDim2.new(0, 0, 0.5, -15))
	takeAll = Components.button(body, {
		text = "Take all",
		color = "green",
		size = UDim2.new(1, -16, 0, 48),
		position = UDim2.new(0, 8, 1, -54),
		onClick = function()
			if view then
				Components.request("TakeLoot", view.id, 0)
			end
		end,
	})

	State.changed("container", show)
	State.changed("channel", function(channel: Types.ChannelView?)
		-- Opening something again brings a closed window back.
		if channel and channel.kind == "open" then
			dismissed = nil
		end
	end)
end

function Loot.update()
	local body = State.root()
	if openedAt and body and (body.Position - openedAt).Magnitude > Game.InteractDistance then
		Loot.close()
	end
end

return Loot
