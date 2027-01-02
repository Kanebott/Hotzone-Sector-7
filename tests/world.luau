-- A small stand-in for the Roblox engine, so the real server and client scripts can run in Lune.
-- It covers what this game uses: instances, signals, remotes, characters, a virtual clock. No physics.
local fs = require("@lune/fs")
local serde = require("@lune/serde")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local World = {}

-- Virtual clock ------------------------------------------------------------------------------------------
local now = 0
local queue = {}
local order = 0
World.errors = {}

local function resume(thread, ...)
	local ok, err = coroutine.resume(thread, ...)
	if not ok then
		table.insert(World.errors, `{err}\n{debug.traceback(thread)}`)
	end
end
local function spawn(fn, ...)
	local thread = if type(fn) == "thread" then fn else coroutine.create(fn)
	resume(thread, ...)
	return thread
end
local function schedule(delay, thread, ...)
	order += 1
	table.insert(queue, { at = now + delay, order = order, thread = thread, args = table.pack(...) })
	return thread
end
local task = {
	spawn = spawn,
	defer = function(fn, ...)
		return schedule(0, coroutine.create(fn), ...)
	end,
	delay = function(seconds, fn, ...)
		return schedule(seconds, coroutine.create(fn), ...)
	end,
	wait = function(seconds)
		local start = now
		schedule(math.max(seconds or 0, 1 / 60), coroutine.running())
		coroutine.yield()
		return now - start
	end,
	cancel = function(thread)
		coroutine.close(thread)
	end,
}

local steppers = {}
local bound = {} -- the render steps by name
-- Runs server code that waits, the way a script of the game would.
function World.spawn(fn, ...)
	spawn(fn, ...)
end

function World.advance(seconds)
	local stop = now + seconds
	while true do
		table.sort(queue, function(a, b)
			return if a.at == b.at then a.order < b.order else a.at < b.at
		end)
		local nextEvent = queue[1]
		if not nextEvent or nextEvent.at > stop then
			break
		end
		table.remove(queue, 1)
		now = math.max(now, nextEvent.at)
		if coroutine.status(nextEvent.thread) == "suspended" then
			resume(nextEvent.thread, table.unpack(nextEvent.args, 1, nextEvent.args.n))
		end
	end
	now = stop
end
function World.now()
	return now
end
-- What os.time() answers inside the scripts, for tests that care about the date. It keeps running from there.
World.timeShift = 0
function World.setUnix(unix)
	World.timeShift = unix - os.time()
end
-- Runs RenderStepped listeners once.
function World.frame(dt)
	for _, fn in table.clone(steppers) do
		spawn(fn, dt or 1 / 60)
	end
end

-- Signals and instances ----------------------------------------------------------------------------------
local function signal()
	local handlers = {}
	return {
		Connect = function(_, fn)
			local entry = { fn = fn }
			table.insert(handlers, entry)
			return {
				Disconnect = function()
					local index = table.find(handlers, entry)
					if index then
						table.remove(handlers, index)
					end
				end,
			}
		end,
		Once = function(self, fn)
			local connection
			connection = self:Connect(function(...)
				connection:Disconnect()
				fn(...)
			end)
			return connection
		end,
		fire = function(...)
			for _, entry in table.clone(handlers) do
				spawn(entry.fn, ...)
			end
		end,
	}
end
World.signal = signal

local V3, V2, CF, C3 = roblox.Vector3, roblox.Vector2, roblox.CFrame, roblox.Color3
-- Lune turns lookAt the wrong way when it does not look along the ground.
local LunesCF = CF
CF = setmetatable({
	lookAt = function(from, to, up)
		local z = (from - to).Unit
		local x = (up or V3.new(0, 1, 0)):Cross(z).Unit
		return LunesCF.fromMatrix(from, x, z:Cross(x), z)
	end,
}, {
	__index = function(_, key)
		return LunesCF[key]
	end,
})
local U2 = roblox.UDim2

local BASE = {
	Part = "BasePart",
	MeshPart = "BasePart",
	Frame = "GuiObject",
	ViewportFrame = "GuiObject",
	CanvasGroup = "GuiObject",
	ImageLabel = "GuiObject",
	TextLabel = "GuiObject",
	TextButton = "GuiObject",
	TextBox = "GuiObject",
	ImageLabel = "GuiObject",
	ScrollingFrame = "GuiObject",
}
local SIGNALS = {
	Triggered = true, PromptTriggered = true, DescendantAdded = true, Died = true, HealthChanged = true, Activated = true, FocusLost = true, MouseButton2Click = true, MouseButton1Down = true, MouseButton1Up = true,
	MouseLeave = true, MouseEnter = true, MouseMoved = true, OnServerEvent = true, OnClientEvent = true, PlayerAdded = true, PlayerRemoving = true,
	CharacterAdded = true, InputBegan = true, InputChanged = true, InputEnded = true, JumpRequest = true, WindowFocusReleased = true, LastInputTypeChanged = true, RenderStepped = true,
	Heartbeat = true, CharacterRemoving = true, TeleportInitFailed = true, PromptTriggered = true, Destroying = true, ChildAdded = true, ChildRemoved = true, Completed = true, Ended = true,
	PromptGamePassPurchaseFinished = true,
	PromptShown = true, PromptHidden = true, PromptButtonHoldBegan = true, PromptButtonHoldEnded = true,
}
local DEFAULTS = {
	ProximityPrompt = function()
		return {
			Enabled = true, ActionText = "Interact", ObjectText = "", HoldDuration = 0, ClickablePrompt = true,
			UIOffset = V2.zero, KeyboardKeyCode = roblox.Enum.KeyCode.E, GamepadKeyCode = roblox.Enum.KeyCode.ButtonX,
		}
	end,
	Part = function()
		return { Size = V3.new(4, 1, 2), CFrame = CF.new(), Transparency = 0, CanCollide = true, AssemblyLinearVelocity = V3.zero }
	end,
	Humanoid = function()
		return { Health = 100, MaxHealth = 100, WalkSpeed = 16, CameraOffset = V3.zero, HipHeight = 2, MoveDirection = V3.zero }
	end,
	GuiObject = function()
		return {
			Size = U2.new(), Position = U2.new(), AnchorPoint = V2.zero, BackgroundTransparency = 0, Visible = true,
			BackgroundColor3 = C3.new(1, 1, 1), ZIndex = 1, LayoutOrder = 0, Rotation = 0, TextSize = 14, Text = "",
			TextColor3 = C3.new(), AutomaticSize = "None",
		}
	end,
	ScreenGui = function()
		return { AbsoluteSize = World.viewport, Enabled = true, DisplayOrder = 0 }
	end,
	Atmosphere = function()
		return { Color = C3.new(), Decay = C3.new(), Density = 0.3, Glare = 0, Haze = 0 }
	end,
	Lighting = function()
		return { FogEnd = 100000, FogColor = C3.new(), ClockTime = 14, Brightness = 2 }
	end,
	Camera = function()
		return { CFrame = CF.new(), Focus = CF.new(), ViewportSize = World.viewport, FieldOfView = 70 }
	end,
}
DEFAULTS.MeshPart = DEFAULTS.Part
World.viewport = V2.new(844, 390)

local Methods = {}
local Meta = {}
local function isInstance(value)
	return type(value) == "table" and getmetatable(value) == Meta
end

local function new(class, props)
	local self = setmetatable({ _class = class, _children = {}, _attributes = {}, _signals = {}, _changed = {}, _p = {} }, Meta)
	local defaults = DEFAULTS[class] or DEFAULTS[BASE[class] or ""]
	self._p = if defaults then defaults() else {}
	self._p.Name = class
	for key, value in props or {} do
		self[key] = value
	end
	return self
end
World.new = new

Meta.__index = function(self, key)
	if Methods[key] then
		return Methods[key]
	end
	if key == "ClassName" then
		return self._class
	elseif key == "Position" and (self._class == "Part" or self._class == "MeshPart") then
		return self._p.CFrame.Position
	elseif SIGNALS[key] then
		self._signals[key] = self._signals[key] or signal()
		return self._signals[key]
	end
	if key == "ColorMap" and self._class == "SurfaceAppearance" then
		error("The current thread cannot access 'ColorMap' (lacking capability Plugin)", 2)
	end
	local value = self._p[key]
	if value ~= nil then
		return value
	end
	for _, child in self._children do
		if child._p.Name == key then
			return child
		end
	end
	return nil
end

Meta.__newindex = function(self, key, value)
	local p = self._p
	if key == "Parent" then
		local old = p.Parent
		if self._destroyed and value then
			error(`The Parent property of {p.Name} is locked`, 2)
		end
		if old then
			local index = table.find(old._children, self)
			if index then
				table.remove(old._children, index)
			end
		end
		p.Parent = value
		if value then
			table.insert(value._children, self)
		end
		if old and old._signals.ChildRemoved then
			old._signals.ChildRemoved.fire(self)
		end
		if value and value._signals.ChildAdded then
			value._signals.ChildAdded.fire(self)
		end
		return
	end
	if key == "WorldCFrame" and self._class == "Attachment" then
		p.WorldPosition = value.Position
	end
	if key == "Position" and (self._class == "Part" or self._class == "MeshPart") then
		p.CFrame = p.CFrame.Rotation + value
		return
	end
	if self._class == "Humanoid" and key == "Health" then
		value = math.clamp(value, 0, p.MaxHealth)
		local before = p.Health
		p.Health = value
		if value ~= before then
			self.HealthChanged.fire(value)
			if value == 0 then
				self.Died.fire()
			end
		end
		return
	end
	p[key] = value
	if self._changed[key] then
		self._changed[key].fire()
	end
end
Meta.__tostring = function(self)
	return self._p.Name
end

function Methods.IsA(self, class)
	local own = self._class
	return own == class
		or BASE[own] == class
		or class == "Instance"
		or (class == "GuiButton" and own == "TextButton")
		or (class == "RemoteEvent" and own == "RemoteEvent")
end
function Methods.GetChildren(self)
	return table.clone(self._children)
end
function Methods.GetDescendants(self)
	local result = {}
	for _, child in self._children do
		table.insert(result, child)
		table.move(child:GetDescendants(), 1, 1e4, #result + 1, result)
	end
	return result
end
function Methods.FindFirstChild(self, name, recursive)
	for _, child in if recursive then self:GetDescendants() else self._children do
		if child._p.Name == name then
			return child
		end
	end
	return nil
end
Methods.WaitForChild = function(self, name)
	return self:FindFirstChild(name) or error(`WaitForChild: {name} is not in {self.Name}`, 2)
end
function Methods.FindFirstChildOfClass(self, class)
	for _, child in self._children do
		if child._class == class then
			return child
		end
	end
	return nil
end
function Methods.FindFirstChildWhichIsA(self, class, recursive)
	for _, child in if recursive then self:GetDescendants() else self._children do
		if child:IsA(class) then
			return child
		end
	end
	return nil
end
function Methods.IsDescendantOf(self, other)
	local parent = self.Parent
	while parent do
		if parent == other then
			return true
		end
		parent = parent.Parent
	end
	return false
end
function Methods.GetAttribute(self, name)
	return self._attributes[name]
end
function Methods.GetAttributeChangedSignal(self, name)
	return self:GetPropertyChangedSignal(`@{name}`)
end
function Methods.SetAttribute(self, name, value)
	local before = self._attributes[name]
	self._attributes[name] = value
	if before ~= value and self._changed[`@{name}`] then
		self._changed[`@{name}`].fire()
	end
end
function Methods.GetAttributes(self)
	return table.clone(self._attributes)
end
function Methods.Clone(self)
	local copy = new(self._class)
	for key, value in self._p do
		if key ~= "Parent" then
			copy._p[key] = value
		end
	end
	copy._attributes = table.clone(self._attributes)
	for _, child in self._children do
		local twin = child:Clone()
		twin.Parent = copy
		-- Like the engine: the copy of a model has the copy of its part.
		if self._p.PrimaryPart == child then
			copy._p.PrimaryPart = twin
		end
	end
	return copy
end
function Methods.Destroy(self)
	self.Parent = nil
	self._destroyed = true
	for _, child in table.clone(self._children) do
		child:Destroy()
	end
end
function Methods.GetPropertyChangedSignal(self, key)
	self._changed[key] = self._changed[key] or signal()
	return self._changed[key]
end
function Methods.PivotTo(self, cframe)
	local root = self:FindFirstChild("HumanoidRootPart")
	if root then
		root.CFrame = cframe
		return
	end
	local move = cframe * (self.WorldPivot or CF.new()):Inverse()
	for _, part in self:GetDescendants() do
		if part._class == "Part" then
			part.CFrame = move * part.CFrame
		end
	end
	self.WorldPivot = cframe
end
function Methods.GetPivot(self)
	local root = self:FindFirstChild("HumanoidRootPart")
	return if root then root.CFrame else self.WorldPivot or CF.new()
end
function Methods.TakeDamage(self, amount)
	self.Health = self.Health - amount
end
function Methods.Emit() end
function Methods.ViewportPointToRay(self)
	return { Origin = self.CFrame.Position, Direction = self.CFrame.LookVector }
end
World.played = {} -- every sound that was started
function Methods.Play(self)
	local tone = self:FindFirstChild("Distance")
	table.insert(World.played, { high = if tone then tone.HighGain else 0, sheet = self.Name, from = self.TimePosition, volume = self.Volume, range = self.RollOffMaxDistance, at = now })
end
function Methods.Stop() end

-- Services -----------------------------------------------------------------------------------------------
local services = {}
local game = { JobId = "test", PlaceId = 0, PrivateServerId = "", PrivateServerOwnerId = 0, CreatorId = 0, _close = {} }
World.game = game
function game.GetService(_, name)
	services[name] = services[name] or new(name)
	return services[name]
end
function game.BindToClose(_, fn)
	table.insert(game._close, fn)
end
function World.shutdown()
	for _, fn in game._close do
		spawn(fn)
	end
end
local workspace = new("Workspace")
services.Workspace = workspace
workspace.Parent = nil
workspace.CurrentCamera = new("Camera")
new("Terrain", { Parent = workspace })
rawset(workspace, "GetServerTimeNow", function()
	return 1000 + now
end)
-- Tests may set World.raycast to put walls into the empty world.
local function cast(from, reach)
	local hit = World.raycast and World.raycast(from, reach)
	-- World.flat: tests without a real map stand on an endless floor at height 0. Only straight down.
	if not hit and World.flat and reach.X == 0 and reach.Z == 0 and from.Y >= 0 and from.Y + reach.Y <= 0 then
		hit = { Position = V3.new(from.X, 0, from.Z) }
	end
	if hit then
		hit.Distance = (hit.Position - from).Magnitude
		-- The engine always says what was hit: a flat slab there when the test did not.
		hit.Normal = hit.Normal or V3.new(0, 1, 0)
		hit.Instance = hit.Instance or { Position = hit.Position, Size = V3.new(4096, 0, 4096), CFrame = roblox.CFrame.new(hit.Position) }
	end
	return hit
end
rawset(workspace, "Raycast", function(_, from, reach)
	return cast(from, reach)
end)
rawset(workspace, "Spherecast", function(_, from, _, reach)
	return cast(from, reach)
end)
local collection = game:GetService("CollectionService")
local tagSignals = {}
rawset(collection, "GetInstanceAddedSignal", function(_, tag)
	tagSignals[tag] = tagSignals[tag] or signal()
	return tagSignals[tag]
end)
local taggedObjects = {}
rawset(collection, "GetTagged", function(_, tag)
	local list = {}
	for _, object in taggedObjects[tag] or {} do
		if object.Parent then
			table.insert(list, object)
		end
	end
	return list
end)
World.tagged = function(tag, object)
	collection:GetInstanceAddedSignal(tag).fire(object)
end
function Methods.HasTag(self, tag)
	local tags = rawget(self, "_tags")
	return tags ~= nil and tags[tag] == true
end
function Methods.AddTag(self, tag)
	local tags = rawget(self, "_tags") or {}
	rawset(self, "_tags", tags)
	if not tags[tag] then
		tags[tag] = true
		taggedObjects[tag] = taggedObjects[tag] or {}
		table.insert(taggedObjects[tag], self)
		World.tagged(tag, self)
	end
end
rawset(workspace, "BulkMoveTo", function(_, parts, frames)
	for index, part in parts do
		part.CFrame = frames[index]
	end
end)
rawset(game:GetService("PathfindingService"), "CreatePath", function()
	local path = { Status = roblox.Enum.PathStatus.NoPath }
	function path.ComputeAsync(self, from, to)
		task.wait(0.05)
		self.points = World.path and World.path(from, to)
		self.Status = if self.points then roblox.Enum.PathStatus.Success else roblox.Enum.PathStatus.NoPath
	end
	function path.GetWaypoints(self)
		local list = {}
		for index, point in self.points do
			list[index] = { Position = point }
		end
		return list
	end
	return path
end)
World.workspace = workspace

-- Other servers: MemoryStore survives in World.memory, teleports are only written down.
World.memory = {}
World.teleports = {}
World.studio = true
local function memory(name)
	World.memory[name] = World.memory[name] or {}
	return World.memory[name]
end
local memoryService = game:GetService("MemoryStoreService")
for _, kind in { "GetSortedMap", "GetHashMap" } do
	rawset(memoryService, kind, function(_, name)
		return {
			SetAsync = function(_, key, value, _, sortKey)
				task.wait(0.05)
				memory(name)[key] = { value = serde.decode("json", serde.encode("json", value)), sortKey = sortKey }
			end,
			GetAsync = function(_, key)
				task.wait(0.05)
				local item = memory(name)[key]
				return item and item.value
			end,
			RemoveAsync = function(_, key)
				memory(name)[key] = nil
			end,
			UpdateAsync = function(_, key, transform)
				task.wait(0.05)
				local item = memory(name)[key]
				local value = transform(item and item.value)
				if value ~= nil then
					memory(name)[key] = { value = serde.decode("json", serde.encode("json", value)) }
				end
				return value
			end,
			GetRangeAsync = function()
				local list = {}
				for key, item in memory(name) do
					table.insert(list, { key = key, value = item.value })
				end
				return list
			end,
		}
	end)
end
rawset(game:GetService("TeleportService"), "TeleportAsync", function(_, place, players, options)
	task.wait(0.1)
	if World.teleportError then
		error(World.teleportError)
	end
	table.insert(World.teleports, { place = place, players = players, options = options })
end)
rawset(game:GetService("Players"), "MaxPlayers", 24)
function Methods.SetTeleportData(self, data)
	self.TeleportData = data
end
local guid = 0
rawset(game:GetService("HttpService"), "GenerateGUID", function()
	guid += 1
	return `guid-{guid}`
end)

World.policy = { ArePaidRandomItemsRestricted = false, IsPaidItemTradingAllowed = true }
rawset(game:GetService("PolicyService"), "GetPolicyInfoForPlayerAsync", function()
	return World.policy
end)
World.passes = {} -- owned game passes, by id
World.prompts = {} -- purchase windows that were opened
local market = game:GetService("MarketplaceService")
rawset(market, "UserOwnsGamePassAsync", function(_, _, id)
	return World.passes[id] == true
end)
for _, name in { "PromptProductPurchase", "PromptGamePassPurchase" } do
	rawset(market, name, function(_, player, id)
		table.insert(World.prompts, { player = player, id = id })
	end)
end
rawset(market, "GetProductInfoAsync", function()
	return nil
end)

World.analytics = {}
for _, name in { "LogOnboardingFunnelStepEvent", "LogEconomyEvent", "LogCustomEvent" } do
	rawset(game:GetService("AnalyticsService"), name, function(_, _, ...)
		table.insert(World.analytics, { name, ... })
	end)
end
rawset(game:GetService("TweenService"), "Create", function(_, object, _, goal)
	return {
		Play = function()
			for key, value in goal do
				object[key] = value
			end
		end,
		Cancel = function() end,
		Completed = signal(),
	}
end)
rawset(game:GetService("ContentProvider"), "PreloadAsync", function() end)
rawset(game:GetService("Debris"), "AddItem", function(_, object, seconds)
	task.delay(seconds, function()
		object:Destroy()
	end)
end)
rawset(game:GetService("StarterGui"), "SetCoreGuiEnabled", function() end)
local input = game:GetService("UserInputService")
input.TouchEnabled = true
input.KeyboardEnabled = false
rawset(input, "GetMouseLocation", function()
	return roblox.Vector2.new(100, 100)
end)
rawset(input, "GetLastInputType", function()
	return roblox.Enum.UserInputType.Touch
end)
World.keys = {} -- keys held down, by name
rawset(input, "IsKeyDown", function(_, key)
	return World.keys[key.Name] == true
end)
rawset(input, "GetFocusedTextBox", function()
	return nil
end)

-- Friends and the invite window. World.friends["1:2"] makes the players 1 and 2 friends.
World.friends = {}
World.friendChecks = 0
World.friendDelay = 0.1
World.friendsError = false
World.invitesAllowed = true
World.invited = 0
local social = game:GetService("SocialService")
rawset(social, "CanSendGameInviteAsync", function()
	return World.invitesAllowed
end)
rawset(social, "PromptGameInvite", function()
	World.invited += 1
end)

-- Players ------------------------------------------------------------------------------------------------
local Players = game:GetService("Players")
rawset(Players, "GetPlayers", function()
	return Players:GetChildren()
end)
rawset(Players, "GetPlayerByUserId", function(_, id)
	for _, player in Players:GetChildren() do
		if player.UserId == id then
			return player
		end
	end
	return nil
end)
local lastUser = 0
function World.join(userId)
	lastUser += 1
	local player = new("Player", { Name = `Player{lastUser}`, DisplayName = `Player{lastUser}`, UserId = userId or lastUser })
	new("PlayerGui", { Parent = player })
	rawset(player, "received", {})
	rawset(player, "kicked", false)
	rawset(player, "Kick", function(self, reason)
		self.kicked = reason
	end)
	rawset(player, "GetJoinData", function(self)
		return { TeleportData = self.teleportData }
	end)
	rawset(player, "IsFriendsWithAsync", function(self, other)
		World.friendChecks += 1
		local low, high = math.min(self.UserId, other), math.max(self.UserId, other)
		task.wait(World.friendDelay)
		if World.friendsError then
			error("friends service is down")
		end
		return World.friends[`{low}:{high}`] == true
	end)
	rawset(player, "RequestStreamAroundAsync", function()
		task.wait(0.2)
	end)
	rawset(player, "LoadCharacterAsync", function(self)
		task.wait(0.3)
		if self.Parent ~= Players then
			error("player left")
		end
		local character = new("Model", { Name = self.Name })
		new("Part", { Name = "HumanoidRootPart", Parent = character })
		new("Part", { Name = "RightHand", Parent = character })
		new("Humanoid", { Parent = character })
		character.Parent = workspace
		self.Character = character
		self.CharacterAdded.fire(character)
	end)
	player.Parent = Players
	return player
end
function World.enter(player)
	Players.PlayerAdded.fire(player)
end
function World.leave(player)
	Players.PlayerRemoving.fire(player)
	player.Parent = nil
end

-- Remotes ------------------------------------------------------------------------------------------------
local function checkSendable(value, path)
	if type(value) == "table" and not isInstance(value) then
		local arrays, keys = 0, 0
		for key, child in value do
			if type(key) == "number" then
				arrays += 1
			else
				keys += 1
			end
			checkSendable(child, `{path}.{key}`)
		end
		assert(arrays == 0 or keys == 0, `{path} mixes list and dictionary, Roblox drops half of it`)
	end
	assert(type(value) ~= "function", `{path} is a function`)
end
local function deepCopy(value)
	if type(value) ~= "table" or isInstance(value) then
		return value
	end
	local copy = {}
	for key, child in value do
		copy[key] = deepCopy(child)
	end
	return copy
end
function Methods.FireClient(self, player, payload)
	checkSendable(payload, self.Name)
	payload = deepCopy(payload)
	player.received[self.Name] = payload or "nil"
	if World.localPlayer == player then
		self.OnClientEvent.fire(payload)
	end
end
function Methods.FireAllClients(self, payload)
	for _, player in Players:GetPlayers() do
		self:FireClient(player, payload)
	end
end
function Methods.FireServer(self, ...)
	self.OnServerEvent.fire(World.localPlayer, ...)
end
function Methods.InvokeServer(self, ...)
	return self.OnServerInvoke(World.localPlayer, ...)
end
-- Sends a client request as any player. Runs on the virtual clock, so it may take time.
function World.request(player, name, ...)
	if name == "RequestDeploy" then
		return World.deploy(player, ...)
	end
	local remote = game:GetService("ReplicatedStorage").Shared.Remotes[name]
	local result
	local args = table.pack(...)
	spawn(function()
		if remote._class == "RemoteFunction" then
			result = table.pack(remote.OnServerInvoke(player, table.unpack(args, 1, args.n)))
		else
			remote.OnServerEvent.fire(player, table.unpack(args, 1, args.n))
			result = {}
		end
	end)
	for _ = 1, 200 do
		if result then
			break
		end
		World.advance(0.05)
	end
	return table.unpack(result or { nil, "NoAnswer" })
end

-- What a gate does with one player when its countdown is over.
function World.deploy(player, request)
	local server = services.ServerScriptService.Server
	local result
	local match = World.serverRun(server.Systems.MatchService)
	spawn(function()
		result = table.pack(match.deploy(player, request))
	end)
	for _ = 1, 200 do
		if result then
			break
		end
		World.advance(0.05)
	end
	return table.unpack(result or { nil, "NoAnswer" })
end

-- ProfileStore stand-in: keeps saves as JSON, which also proves that the data can be saved ------------------
World.saves = World.saves or {}
World.locks = {}
local ProfileStub = {}
function ProfileStub.SetConstant() end
function ProfileStub.New(_, template)
	return {
		StartSessionAsync = function(_, key)
			task.wait(0.5)
			local data = if World.saves[key] then serde.decode("json", World.saves[key]) else deepCopy(template)
			local profile = { Data = data, OnSessionEnd = signal() }
			function profile.AddUserId() end
			-- Fills in missing keys at every depth, as the real ProfileStore does.
			function profile.Reconcile(self)
				local function fill(target, from)
					for name, value in from do
						if target[name] == nil then
							target[name] = if type(value) == "table" then deepCopy(value) else value
						elseif type(target[name]) == "table" and type(value) == "table" then
							fill(target[name], value)
						end
					end
				end
				fill(self.Data, template)
			end
			function profile.Save(self)
				World.saves[key] = serde.encode("json", self.Data)
				self.LastSavedData = serde.decode("json", World.saves[key])
			end
			function profile.EndSession(self)
				self:Save()
				self.OnSessionEnd.fire()
			end
			return profile
		end,
	}
end

-- Scripts ------------------------------------------------------------------------------------------------
local ENGINE_ROOTS = { "ReplicatedStorage", "ServerScriptService", "ServerStorage", "StarterPlayer" }
local function mount(node, parent)
	local instance = new(node.className, { Name = node.name })
	for _, file in node.filePaths or {} do
		if file:match("%.luau$") then
			rawset(instance, "_file", file)
			rawset(instance, "_source", fs.readFile(file)) -- now: reading later would leave the virtual clock
		end
	end
	for _, child in node.children or {} do
		-- The simulated runs always play the test block. blocks.test checks the real ones.
		-- The same goes for the lobby; lobby.test checks the real one.
		if node.name ~= "Blocks" and node.name ~= "Lobby" or child.name == "Placeholder" then
			mount(child, instance)
		end
	end
	instance.Parent = parent
	return instance
end
function World.mount(sourcemapPath)
	for _, node in serde.decode("json", fs.readFile(sourcemapPath)).children do
		if table.find(ENGINE_ROOTS, node.name) then
			services[node.name] = nil
			services[node.name] = mount(node, nil)
		end
	end
	rawset(game, "ReplicatedStorage", services.ReplicatedStorage)
	-- The imported mutants and weapons with their real bones, places and attributes; the sourcemap has only names.
	local function copy(source, parent)
		local made = new(source.ClassName, { Name = source.Name })
		made._attributes = source:GetAttributes()
		if source.ClassName == "MeshPart" or source.ClassName == "Bone" then
			made.CFrame = source.CFrame
		end
		if source.ClassName == "MeshPart" then
			made.Size = source.Size
		end
		for _, child in source:GetChildren() do
			copy(child, made)
		end
		made.Parent = parent
	end
	local function replace(folder, stub, file)
		stub.Parent = nil
		copy(roblox.deserializeModel(fs.readFile(file))[1], folder)
	end
	local shared = services.ReplicatedStorage
	local mutants = shared:FindFirstChild("Mutants")
	for _, stub in if mutants then mutants:GetChildren() else {} do
		replace(mutants, stub, `assets/mutants/{stub.Name}.rbxmx`)
	end
	replace(shared, shared:FindFirstChild("Weapons"), "assets/weapons/Weapons.rbxm")
	replace(shared, shared:FindFirstChild("Attachments"), "assets/weapons/Attachments.rbxm")
	replace(shared, shared:FindFirstChild("DropBag"), "assets/crates/DropBag.rbxm")
	replace(shared, shared:FindFirstChild("Crates"), "assets/crates/Crates.rbxm")
end

-- Marker parts the grey Placeholder lobby does not have: { Folder = { "PartName", ... } }. Call before startServer.
function World.addLobbyMarkers(wanted)
	local module = services.ServerStorage.Lobby.Placeholder
	local lines = { "local build = (function()", module._source, "end)()", "return function()", "local model = build()" }
	for kind, names in wanted do
		table.insert(lines, `local folder = model.Markers:FindFirstChild("{kind}") or Instance.new("Folder", model.Markers)`)
		table.insert(lines, `folder.Name = "{kind}"`)
		for index, name in names do
			table.insert(lines, `local part = Instance.new("Part", folder)`)
			table.insert(lines, `part.Name = "{name}"`)
			table.insert(lines, `part.Size = Vector3.new(2, 2, 0.2)`)
			table.insert(lines, `part.CFrame = CFrame.new({index * 3}, 3, 20)`)
		end
	end
	table.insert(lines, "return model end")
	rawset(module, "_source", table.concat(lines, "\n"))
end

-- Real blocks --------------------------------------------------------------------------------------------
-- Puts assets/blocks/<id>.rbxm into ServerStorage: markers and lighting as instances, everything solid as boxes
-- for World.raycast. Wedges count as full boxes.
local CELL = 16
local function convert(source, parent)
	local copy = new(if source:IsA("BasePart") then "Part" else source.ClassName, { Name = source.Name })
	if source:IsA("BasePart") then
		copy.CFrame, copy.Size = source.CFrame, source.Size
	elseif source.ClassName == "Atmosphere" then
		copy.Density, copy.Haze, copy.Color = source.Density, source.Haze, source.Color
	end
	copy._attributes = source:GetAttributes()
	for _, child in source:GetChildren() do
		local made = convert(child, copy)
		if source.ClassName == "Model" and source.PrimaryPart == child then
			copy.PrimaryPart = made
		end
	end
	copy.Parent = parent
	return copy
end
function World.addBlock(id)
	local source = roblox.deserializeModel(fs.readFile(`assets/blocks/{id}.rbxm`))[1]
	local folder = services.ServerStorage.Blocks
	local old = folder:FindFirstChild(id)
	if old then
		old.Parent = nil
	end
	local block = new("Model", { Name = id })
	for _, name in { "Markers", "Lighting" } do
		local child = source:FindFirstChild(name)
		if child then
			convert(child, block)
		end
	end
	block.Parent = folder
	local cells = {}
	for _, part in source:GetDescendants() do
		local isContainer = part:FindFirstAncestor("Containers") ~= nil
		local isMarker = part:FindFirstAncestor("Markers") ~= nil
		if part:IsA("BasePart") and part.CanCollide and part.CanQuery and (isContainer or not isMarker) then
			local cf, half = part.CFrame, part.Size / 2
			local x, y, z = cf.RightVector, cf.UpVector, cf.LookVector
			local box = { cf = cf, half = half, name = part.Name, stamp = 0 }
			local reachX = math.abs(x.X) * half.X + math.abs(y.X) * half.Y + math.abs(z.X) * half.Z
			local reachZ = math.abs(x.Z) * half.X + math.abs(y.Z) * half.Y + math.abs(z.Z) * half.Z
			for cx = (cf.X - reachX) // CELL, (cf.X + reachX) // CELL do
				for cz = (cf.Z - reachZ) // CELL, (cf.Z + reachZ) // CELL do
					local key = cx * 4096 + cz
					cells[key] = cells[key] or {}
					table.insert(cells[key], box)
				end
			end
		end
	end
	return cells
end
local stamp = 0
-- Like the engine: a part that contains the start of the ray is ignored.
function World.castInto(cells, from, reach)
	stamp += 1
	local best, bestBox = math.huge, nil
	local samples = math.ceil(math.max(math.abs(reach.X), math.abs(reach.Z)) / 4)
	for index = 0, samples do
		local at = from + reach * (if samples == 0 then 0 else index / samples)
		for _, box in cells[at.X // CELL * 4096 + at.Z // CELL] or {} do
			if box.stamp ~= stamp then
				box.stamp = stamp
				local o, d = box.cf:PointToObjectSpace(from), box.cf:VectorToObjectSpace(reach)
				local enter, leave = -math.huge, math.huge
				for _, axis in { "X", "Y", "Z" } do
					local oa, da, ha = o[axis], d[axis], box.half[axis]
					if math.abs(da) < 1e-9 then
						if math.abs(oa) > ha then
							enter = math.huge
						end
					else
						local a, b = (-ha - oa) / da, (ha - oa) / da
						enter, leave = math.max(enter, math.min(a, b)), math.min(leave, math.max(a, b))
					end
				end
				if enter >= 0 and enter <= 1 and enter <= leave and enter < best then
					best, bestBox = enter, box
				end
			end
		end
		if best < index / math.max(samples, 1) - 0.1 then
			break
		end
	end
	return if bestBox then { Position = from + reach * best, Instance = bestBox } else nil
end

local function side(isServer)
	local cache = {}
	local env
	local run

	local function resolve(from, path)
		if type(path) ~= "string" then
			return path
		end
		local current = from.Parent
		for part in path:gmatch("[^/]+") do
			if part == "@self" then
				current = from
			elseif part == ".." then
				current = current.Parent
			elseif part ~= "." then
				current = current:FindFirstChild(part) or error(`{from.Name}: cannot require {path}`)
			end
		end
		return current
	end

	local runService = {
		IsServer = function()
			return isServer
		end,
		IsClient = function()
			return not isServer
		end,
		IsStudio = function()
			return World.studio
		end,
		BindToRenderStep = function(_, name, _, fn)
			bound[name] = fn
			table.insert(steppers, fn)
		end,
		UnbindFromRenderStep = function(_, name)
			local at = table.find(steppers, bound[name])
			if at then
				table.remove(steppers, at)
			end
		end,
		PreSimulation = {
			Connect = function(_, fn)
				table.insert(steppers, fn)
			end,
		},
		RenderStepped = {
			Connect = function(_, fn)
				table.insert(steppers, fn)
				return {
					Disconnect = function()
						local at = table.find(steppers, fn)
						if at then
							table.remove(steppers, at)
						end
					end,
				}
			end,
		},
	}
	local sideGame = setmetatable({
		GetService = function(_, name)
			return if name == "RunService" then runService else game:GetService(name)
		end,
		BindToClose = game.BindToClose,
		JobId = game.JobId,
	}, { __index = game })

	env = function(script)
		return {
			script = script,
			game = sideGame,
			workspace = workspace,
			task = task,
			typeof = function(value)
				return if isInstance(value) then "Instance" else typeof(value)
			end,
			os = {
				clock = World.now,
				time = function()
					return os.time() + World.timeShift
				end,
				date = os.date,
			},
			warn = function(...)
				table.insert(World.errors, `warn: {table.concat({ ... }, " ")}`)
			end,
			require = function(target)
				return run(resolve(script, target))
			end,
			Instance = {
				new = function(class, parent)
					local made = new(class)
					if parent then
						made.Parent = parent
					end
					return made
				end,
			},
			Random = {
				new = function()
					return {
						NextNumber = function(_, low, high)
							return (low or 0) + math.random() * ((high or 1) - (low or 0))
						end,
						NextInteger = function(_, low, high)
							return math.random(low, high)
						end,
					}
				end,
			},
			TweenInfo = {
				new = function(...)
					return { ... }
				end,
			},
			RaycastParams = {
				new = function()
					return {}
				end,
			},
			Enum = roblox.Enum,
			Vector3 = V3, Vector2 = V2, CFrame = CF, Color3 = C3, UDim2 = U2,
			UDim = roblox.UDim, ColorSequence = roblox.ColorSequence, NumberSequence = roblox.NumberSequence,
			NumberRange = roblox.NumberRange, ColorSequenceKeypoint = roblox.ColorSequenceKeypoint,
			NumberSequenceKeypoint = roblox.NumberSequenceKeypoint, Font = roblox.Font, Rect = roblox.Rect,
		}
	end
	run = function(module)
		if module.Name == "ProfileStore" then
			return ProfileStub
		end
		if cache[module] == nil then
			local file = assert(module._file, `{module.Name} has no source`)
			local chunk = luau.load(module._source, { debugName = file, environment = env(module) })
			local result = chunk()
			cache[module] = if result == nil then false else result
		end
		return cache[module]
	end
	return run
end

World.side = side
World.wait = task.wait
function World.startServer()
	workspace:SetAttribute("SkipTutorial", not World.tutorial) -- only tutorial.test.luau plays the training run
	local run = side(true)
	World.serverRun = run
	run(services.ServerScriptService.Server.Main)
	return run
end
function World.startClient(player)
	World.localPlayer = player
	Players.LocalPlayer = player
	return side(false)(services.StarterPlayer.StarterPlayerScripts.Client.Main)
end

return World
