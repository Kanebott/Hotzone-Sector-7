--!strict
-- The developer panel (F4). It only exists for the accounts the server marks, and the server checks every button.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage.Shared
local Items = require(Shared.Config.Items)
local Mutants = require(Shared.Config.Mutants)
local Net = require(Shared.Net)
local Admin = require("../Controllers/Admin")
local State = require("../Controllers/State")
local Components = require("./Components")
local Theme = require("./Theme")

local player = Players.LocalPlayer
local TABS = { "Me", "Players", "Teleport", "Items", "Enemies", "World" }

local AdminPanel = {}

local open = false
local tab = "Me"
local target = 0 -- UserId the item buttons give to, 0 = me
local amount = 1
local pack = 1 -- monsters per spawn
local sure: string? -- the button that has to be pressed again

local content: ScrollingFrame
local window: Frame

function AdminPanel.isOpen(): boolean
	return open
end

local function send(action: string, userId: number?, value: string?, point: Vector3?, count: number?)
	Components.request("Admin", action, userId or 0, value or "", point or Vector3.one, count or 0)
end

-- Where the middle of the screen looks.
local function aimed(): Vector3?
	local camera = workspace.CurrentCamera
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { player.Character :: any }
	params.RespectCanCollide = true
	local hit = workspace:Raycast(camera.CFrame.Position, camera.CFrame.LookVector * 1000, params)
	return if hit then hit.Position + Vector3.new(0, 3, 0) else nil
end

local function toAim(action: string, value: string?, count: number?)
	local point = aimed()
	if point then
		send(action, 0, value, point, count)
	else
		Components.toast("Look at the ground or a wall first", Theme.Red)
	end
end

local draw: () -> ()
local order = 0

local function button(text: string, onClick: () -> (), color: string?)
	order += 1
	Components.button(content, {
		text = text,
		size = UDim2.fromOffset(150, 34),
		layoutOrder = order,
		color = color,
		textSize = 13,
		onClick = onClick,
	})
end

local function switch(text: string, action: string, attribute: string)
	local on = player:GetAttribute(attribute) == true
	button(`{text}: {if on then "ON" else "off"}`, function()
		send(action)
	end, if on then "green" else nil)
end

-- Kill and kick cost somebody something, so they take two presses.
local function twice(key: string, text: string, action: () -> ())
	button(if sure == key then "Sure? Press again" else text, function()
		if sure == key then
			sure = nil
			action()
		else
			sure = key
		end
		draw()
	end, "red")
end

local pages: { [string]: () -> () } = {}

pages.Me = function()
	switch("Fly", "fly", "AdminFly")
	switch("Noclip", "noclip", "AdminNoclip")
	switch("God mode", "god", "AdminGod")
	switch("Invisible to monsters", "ghost", "AdminGhost")
	switch("X-ray", "esp", "AdminEsp")
	local speed = (player:GetAttribute("AdminSpeed") :: number?) or 1
	button(`Speed x{speed}`, function()
		send("speed", 0, "", nil, if speed >= 8 then 1 else speed * 2)
	end, if speed > 1 then "green" else nil)
	button("Heal me", function()
		send("heal")
	end)
end

pages.Players = function()
	for _, other in Players:GetPlayers() do
		if other == player then
			continue
		end
		local id = other.UserId
		button(`{other.DisplayName}{if target == id then "  < items" else ""}`, function()
			target = if target == id then 0 else id
			draw()
		end, "yellow")
		button("Go to", function()
			send("goto", id)
		end)
		button("Bring here", function()
			send("bring", id)
		end)
		button("Heal", function()
			send("heal", id)
		end)
		twice(`kill{id}`, "Kill", function()
			send("kill", id)
		end)
		twice(`kick{id}`, "Kick", function()
			send("kick", id)
		end)
	end
	if order == 0 then
		button("Nobody else is here", function() end)
	end
end

pages.Teleport = function()
	button("Where I look [J]", function()
		toAim("tp")
	end, "green")
	local match = State.match
	if not State.run or not match then
		return
	end
	for index, exit in match.extractions do
		button(`Exit {index}: {exit.kind}`, function()
			send("tp", 0, "", exit.position + Vector3.new(0, 3, 0))
		end, "yellow")
	end
	local intel = match.intel
	if intel then
		for _, loot in intel.loot do
			button(`Loot: {loot.name} ({loot.count})`, function()
				send("tp", 0, "", loot.position + Vector3.new(0, 4, 0))
			end)
		end
	end
end

pages.Items = function()
	local who = if target == 0 then nil else Players:GetPlayerByUserId(target)
	button(`To: {if who then who.DisplayName else "me"}`, function()
		target = 0
		draw()
	end, "yellow")
	button(`Amount: {amount}`, function()
		amount = if amount == 1 then 10 elseif amount == 10 then 100 else 1
		draw()
	end, "yellow")
	local ids: { string } = {}
	for id in Items do
		table.insert(ids, id)
	end
	table.sort(ids, function(a, b)
		if Items[a].category ~= Items[b].category then
			return Items[a].category < Items[b].category
		end
		return Items[a].name < Items[b].name
	end)
	for _, id in ids do
		button(Items[id].name, function()
			send("give", target, id, nil, amount)
		end)
	end
end

pages.Enemies = function()
	button(`How many: {pack}`, function()
		pack = if pack == 1 then 3 elseif pack == 3 then 10 else 1
		draw()
	end, "yellow")
	twice("clear", "Remove all monsters", function()
		send("clear")
	end)
	local kinds: { string } = {}
	for kind in Mutants.Types do
		table.insert(kinds, kind)
	end
	table.sort(kinds)
	for _, kind in kinds do
		button(`Spawn {kind}`, function()
			toAim("mutant", kind, pack)
		end)
	end
end

pages.World = function()
	for _, time in { "Day", "Night", "Auto" } do
		button(`Time: {time}`, function()
			send("time", 0, time)
		end)
	end
end

function draw()
	if not open then
		return
	end
	local scroll = content.CanvasPosition
	Components.rebuild(content, function()
		order = 0
		pages[tab]()
	end)
	content.CanvasPosition = scroll
end

local function toggle()
	open = not open
	sure = nil
	window.Visible = open
	draw()
end

local function build()
	local root = Components.screen("HotzoneAdmin", 30)
	-- Under the Roblox buttons on the left, clear of the HUD's own.
	Components.button(root, {
		text = "DEV [F4]",
		size = UDim2.fromOffset(76, 28),
		position = UDim2.new(0, 8, 0.3, 0),
		textSize = 13,
		onClick = toggle,
	})

	local body, panel = Components.panel(root, UDim2.fromOffset(506, 300), UDim2.fromScale(0.5, 0.5), Vector2.new(0.5, 0.5))
	window = panel
	window.Visible = false
	for index, name in TABS do
		Components.button(body, {
			text = name,
			size = UDim2.fromOffset(78, 30),
			position = UDim2.fromOffset(10 + (index - 1) * 81, 10),
			textSize = 13,
			onClick = function()
				tab, sure = name, nil
				content.CanvasPosition = Vector2.zero
				draw()
			end,
		})
	end
	content = Components.grid(body, UDim2.new(1, -20, 1, -58), UDim2.fromOffset(10, 48), Vector2.new(150, 34))

	-- Up and down while flying, for touch screens.
	local pad = Components.frame(root, UDim2.fromOffset(52, 110), UDim2.new(1, -130, 0.28, 0))
	pad.Visible = false
	for index, key in { "up", "down" } do
		local face = Components.button(pad, {
			text = if key == "up" then "UP" else "DOWN",
			size = UDim2.fromOffset(52, 50),
			position = UDim2.fromOffset(0, (index - 1) * 56),
			textSize = 13,
		}).face
		face.MouseButton1Down:Connect(function()
			(Admin :: any)[key] = true
		end)
		local function release()
			(Admin :: any)[key] = false
		end
		face.MouseButton1Up:Connect(release)
		face.MouseLeave:Connect(release)
	end

	local function changed()
		pad.Visible = player:GetAttribute("AdminFly") == true and UserInputService.TouchEnabled
		Admin.up, Admin.down = false, false
		draw()
	end
	for _, name in { "AdminFly", "AdminNoclip", "AdminGod", "AdminGhost", "AdminEsp", "AdminSpeed" } do
		player:GetAttributeChangedSignal(name):Connect(changed)
	end
	State.changed("match", function()
		if tab == "Teleport" then
			draw()
		end
	end)
	Components.menu(AdminPanel.isOpen)
	Admin.start()

	UserInputService.InputBegan:Connect(function(input, processed)
		if UserInputService:GetFocusedTextBox() then
			return
		end
		if input.KeyCode == Enum.KeyCode.F4 then
			toggle()
		elseif input.KeyCode == Enum.KeyCode.J and not processed then
			toAim("tp")
		end
	end)
end

function AdminPanel.start()
	-- For everybody: a developer's tool may have touched their raid.
	Net.event("AdminNote").OnClientEvent:Connect(function(text: string)
		Components.toast(text, Theme.Yellow, 5)
	end)
	local label: TextLabel?
	player:GetAttributeChangedSignal("TestRaid"):Connect(function()
		if not label then
			local root = Components.screen("HotzoneTestRaid", 6)
			local created = Components.label(root, "TEST RAID: finds are not kept", UDim2.fromOffset(240, 18), UDim2.new(0.5, -120, 1, -18), 13)
			created.TextColor3 = Theme.Yellow
			label = created
		end
		if label then
			label.Visible = player:GetAttribute("TestRaid") == true
		end
	end)

	local built = false
	local function check()
		if not built and player:GetAttribute("Admin") then
			built = true
			build()
		end
	end
	player:GetAttributeChangedSignal("Admin"):Connect(check)
	check()
end

return AdminPanel
