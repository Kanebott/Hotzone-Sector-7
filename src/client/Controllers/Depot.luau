--!strict
-- The living parts of the lobby: gate signs, gate pads, counters, the Relief Crate's lid, its sounds, the invite board
-- and, through EventStage, the event's machine.
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Blocks = require(ReplicatedStorage.Shared.Config.Blocks)
local Crate = require(ReplicatedStorage.Shared.Config.Crate)
local Danger = require(ReplicatedStorage.Shared.Config.Danger)
local Game = require(ReplicatedStorage.Shared.Config.Game)
local Gates = require(ReplicatedStorage.Shared.Config.Gates)
local Items = require(ReplicatedStorage.Shared.Config.Items)
local Sounds = require(ReplicatedStorage.Shared.Config.Sounds)
local Friends = require(ReplicatedStorage.Shared.Logic.Friends)
local Types = require(ReplicatedStorage.Shared.Types)
local Components = require("../UI/Components")
local Theme = require("../UI/Theme")
local EventStage = require("./EventStage")
local Fire = require("./Fire")
local Invites = require("./Invites")
local SignFace = require("./SignFace")
local State = require("./State")

local EVERY = 0.25
local SETTLE = 1.5 -- seconds after arriving before a gate pad reacts, so nobody lands in a menu
local LID_ANGLE = math.rad(-72)
local STASH_LID_ANGLE = math.rad(-55) -- further and it cuts into what hangs behind the chest

type Sign = { title: TextLabel, maps: TextLabel, status: TextLabel }

local Depot = {}

local openMenu: (tab: string, gate: number?) -> ()
local openBench: () -> ()
local openPost: (counter: "Sell" | "Buy") -> ()
local openEvent: () -> ()
local text, surface = SignFace.text, SignFace.surface
local bonusLines: { TextLabel } = {} -- on the invite board: the player's own bonus
local signs: { [number]: Sign } = {}
local pads: { [number]: BasePart } = {}
local standing: number?
local walkedOff = false -- a pad only reacts to somebody who came from outside it
local settled = 0
local elapsed = 0
local built: Instance?
local waited = 0
local lid: { [BasePart]: CFrame } = {}
local hinge: BasePart?
local lidAt, lidUntil = 0, 0
-- The stash. Its model brings the lid Geometry/StashLid and the marker StashHinge; without them nothing swings.
local stashLid: { [BasePart]: CFrame } = {}
local stashHinge: BasePart?
local stashAt = 0
local stashOpen: () -> boolean = function()
	return false
end
local join: (gate: number) -> ()
local visit: number? -- the pad the player walked onto and has not yet answered
local crateSound: Sound?
local horns: { [number]: Sound } = {}
local starts: { [number]: number? } = {}
local prizeTag: BillboardGui?
local prizeLabel: TextLabel?
local startTag: BillboardGui?
local me = Players.LocalPlayer

local function markers(kind: string): { Instance }
	local lobby = workspace:FindFirstChild("Lobby")
	local all = lobby and lobby:FindFirstChild("Markers")
	local folder = all and all:FindFirstChild(kind)
	return if folder then folder:GetChildren() else {}
end

local function billboard(part: BasePart, name: string, height: number): (BillboardGui, TextLabel)
	local gui = Instance.new("BillboardGui")
	gui.Name = name
	gui.Adornee = part
	gui.Size = UDim2.fromOffset(240, 54)
	gui.StudsOffsetWorldSpace = Vector3.new(0, height, 0)
	gui.MaxDistance = 90
	gui.AlwaysOnTop = true
	gui.Enabled = false
	gui.ResetOnSpawn = false
	gui.Parent = me:WaitForChild("PlayerGui")
	local label = Instance.new("TextLabel")
	label.BackgroundTransparency = 1
	label.Size = UDim2.fromScale(1, 1)
	label.Font = Theme.Bold
	label.TextSize = 17
	label.TextStrokeTransparency = 0.2
	label.TextColor3 = Theme.Yellow
	label.Text = ""
	label.Parent = gui
	return gui, label
end

local function mapNames(gate: number): string
	local names = {}
	for _, block in Blocks.Pool do
		if block.danger == gate and block.weight > 0 then
			table.insert(names, block.name)
		end
	end
	table.sort(names)
	return table.concat(names, " or ")
end

local function sound(part: Instance, id: number, volume: number, reach: number, loop: boolean): Sound?
	if id == 0 then
		return nil
	end
	local made = Instance.new("Sound")
	made.SoundId = `rbxassetid://{id}`
	made.Volume = volume
	made.RollOffMaxDistance = reach
	made.RollOffMinDistance = 6
	made.Looped = loop
	made.Parent = part
	if loop then
		made:Play()
	end
	return made
end

local function build(lobby: Instance)
	built = lobby
	for _, part in markers("Signs") do
		local number = tonumber(part.Name)
		local gate = number and Gates.List[number]
		if number and gate then
			local gui = surface(part)
			signs[number] = {
				title = text(gui, 0.02, 0.4, Theme.Title, gate.color),
				maps = text(gui, 0.44, 0.24, Theme.Body, Theme.Text),
				status = text(gui, 0.7, 0.26, Theme.Bold, Theme.Text),
			}
			signs[number].title.Text = `{number}  {gate.name:upper()}`
		end
	end
	for _, part in markers("Gates") do
		local number = tonumber(part.Name)
		if number then
			pads[number] = part :: BasePart
			local horn = sound(part, Sounds.Horn, 0.6, 130, false)
			if horn then
				horns[number] = horn
			end
		end
	end
	if pads[1] then
		local gui, label = billboard(pads[1], "StartHere", 7)
		label.Text = "▼ Start here"
		startTag = gui
	end
	for _, part in markers("CrateSign") do
		local gui = surface(part)
		text(gui, 0.02, 0.24, Theme.Title, Theme.Yellow).Text = "FREE EVERY 12 HOURS"
		for index, prize in Crate.Prizes do
			local names = {}
			for _, set in prize.sets do
				local content = {}
				for _, item in set do
					table.insert(content, `{if item.n > 1 then `{item.n} ` else ""}{Items[item.id].name}`)
				end
				table.insert(names, table.concat(content, " + "))
			end
			local line = text(gui, 0.12 + index * 0.17, 0.15, Theme.Body, Theme.Text)
			line.Text = `{prize.chance}%  {table.concat(names, " / ")}`
			line.TextXAlignment = Enum.TextXAlignment.Left
		end
	end
	for _, part in markers("InviteSign") do
		local gui = surface(part)
		text(gui, 0.03, 0.22, Theme.Title, Theme.Yellow).Text = "PLAY WITH FRIENDS"
		for count, multiplier in Friends.all() do
			local who = if count == #Friends.all() then `{count} or more friends` elseif count == 1 then "1 friend" else `{count} friends`
			text(gui, 0.14 + count * 0.14, 0.12, Theme.Body, Theme.Text).Text = `{who}: XP {Friends.text(multiplier)}`
		end
		table.insert(bonusLines, text(gui, 0.84, 0.13, Theme.Bold, Theme.Green))
	end
	EventStage.build(markers)
	hinge = markers("CrateHinge")[1] :: any
	stashHinge = markers("StashHinge")[1] :: any
	local geometry = lobby:FindFirstChild("Geometry")
	for name, into in { CrateLid = lid, StashLid = stashLid } :: { [string]: { [BasePart]: CFrame } } do
		local model = geometry and geometry:FindFirstChild(name)
		local lidParts: { Instance } = if model then model:GetDescendants() else {}
		for _, part in lidParts do
			if part:IsA("BasePart") then
				into[part] = part.CFrame
			end
		end
	end
	local stash = markers("Lockers")[1] :: any
	-- The stash model has a sign of its own; the plain lockers need a name.
	if stash and not next(stashLid) then
		local gui, label = billboard(stash, "StashName", 5)
		label.Text = "STASH"
		gui.AlwaysOnTop = false
		gui.MaxDistance = 60
		gui.Enabled = true
	end
	local crate = markers("Crate")[1] :: any
	if crate then
		prizeTag, prizeLabel = billboard(crate, "CratePrize", 6)
		crateSound = sound(crate, Sounds.Crate, 0.7, 70, false)
	end
	for _, part in markers("SoundStove") do
		Fire.light(part :: BasePart)
	end
	for kind, id in Sounds :: any do
		for _, part in markers(`Sound{kind}`) do
			sound(part, id, 0.5, 60, true)
		end
	end
end

-- The first gate with a departure. nil only before the first news from the server.
function Depot.openGate(): number?
	local gates: { Types.GateView } = State.gates or {}
	for number, view in gates do
		if view.info.status ~= "Closed" then
			return number
		end
	end
	return nil
end

-- Status of a gate as one line, for the sign and the menu.
function Depot.status(gate: number): (string, Color3)
	local view = State.gates and State.gates[gate] :: Types.GateView?
	if not view then
		return "...", Theme.Muted
	end
	local info, now = view.info, workspace:GetServerTimeNow()
	if view.startsAt and view.startsAt <= now then
		return `LOADING MAP · {#view.waiting} waiting`, Theme.Yellow
	elseif view.startsAt then
		return `LEAVES IN {math.max(0, math.ceil(view.startsAt - now))} · {#view.waiting} waiting`, Theme.Yellow
	elseif info.status == "Closed" then
		local open = Depot.openGate()
		return if open then `CLOSED · gate {open} is open now` else "CLOSED", Theme.Muted
	elseif info.status == "Resetting" then
		return "PREPARING...", Theme.Muted
	end
	local left = if info.endsAt then ` · {Components.clock(info.endsAt - now)} left` else ""
	if info.status == "Late" then
		return `TOO LATE{left}`, Theme.Red
	elseif info.inside > 0 then
		return `OPEN · {info.inside}/{Game.MaxPlayers} inside{left}`, Theme.Green
	end
	return "OPEN", Theme.Green
end

-- Which maps, and how dangerous.
function Depot.maps(gate: number): string
	local view = State.gates and State.gates[gate] :: Types.GateView?
	local block = view and view.info.block and Blocks.Pool[view.info.block]
	return if block then block.name else mapNames(gate)
end

function Depot.waiting(): (number?, Types.GateView?)
	local gates: { Types.GateView } = State.gates or {}
	for number, view in gates do
		if table.find(view.waiting, me.UserId) then
			return number, view
		end
	end
	return nil, nil
end

local function onPad(position: Vector3): number?
	local found: number? = nil
	for number, pad in pads do
		local offset = pad.CFrame:PointToObjectSpace(position)
		if math.abs(offset.X) < pad.Size.X / 2 and math.abs(offset.Z) < pad.Size.Z / 2 and math.abs(offset.Y) < 8 then
			found = number
		end
	end
	return found
end

-- Close enough to the stash to use it.
function Depot.atStash(): boolean
	local root = State.root()
	local stash = markers("Lockers")[1] :: any
	if not root or State.place ~= "Lobby" or not stash then
		return false
	end
	local offset = stash.CFrame:PointToObjectSpace(root.Position)
	local outside = Vector3.new(
		math.max(math.abs(offset.X) - stash.Size.X / 2, 0),
		0,
		math.max(math.abs(offset.Z) - stash.Size.Z / 2, 0)
	)
	return outside.Magnitude <= Game.InteractDistance + 4
end

-- `open` says whether the stash is on screen; the lid follows it.
function Depot.watchStash(open: () -> boolean)
	stashOpen = open
end

-- Is somebody of the player's squad waiting at this gate?
local function mateWaits(gate: number): boolean
	local squad = me:GetAttribute("Squad")
	local view = State.gates and State.gates[gate] :: Types.GateView?
	if not squad or not view then
		return false
	end
	for _, id in view.waiting do
		local other = Players:GetPlayerByUserId(id)
		if other and other ~= me and other:GetAttribute("Squad") == squad then
			return true
		end
	end
	return false
end

local function step()
	local lobby = workspace:FindFirstChild("Lobby")
	if lobby and lobby ~= built then
		-- Until it has arrived completely, but not forever.
		local size = lobby:GetAttribute("Size") :: number?
		waited += EVERY
		if lobby:FindFirstChild("Markers") and size and (#lobby:GetDescendants() >= size or waited > 20) then
			build(lobby)
		end
	end
	for number, sign in signs do
		sign.maps.Text = `{Depot.maps(number)}  ☢ {Danger.Levels[number].name}`
		local status, color = Depot.status(number)
		sign.status.Text = status
		sign.status.TextColor3 = color
	end
	local count = (me:GetAttribute("Friends") :: number?) or 0
	for _, line in bonusLines do
		line.Text = if count > 0 then `YOUR BONUS NOW: XP {Friends.text(Friends.multiplier(count))}` else "YOUR BONUS NOW: NONE"
	end
	local profile = State.profile
	if startTag then
		startTag.Adornee = pads[Depot.openGate() or 1]
		startTag.Enabled = State.place == "Lobby"
			and profile ~= nil
			and profile.stats.extractions + profile.stats.deaths == 0
	end
	local root = State.root()
	if not root or State.place ~= "Lobby" then
		return
	end
	local pad = onPad(root.Position)
	-- Two looks in a row, so the news that the player already waits here arrives first.
	local entered = false
	if pad and pad == standing and walkedOff then
		walkedOff = false
		visit, entered = pad, true
	elseif not pad and os.clock() > settled then
		walkedOff = true
	end
	standing = pad
	if not pad or pad ~= visit or Depot.waiting() then
		visit = nil
	elseif mateWaits(pad) then
		-- The squad is already going: walking up is enough.
		visit = nil
		task.spawn(join, pad)
	elseif entered then
		openMenu("Deploy", pad)
	end
end

local function treat()
	local profile = State.profile
	if not profile then
		return
	elseif not profile.radSickness then
		Components.toast("The medic says you are fine", Theme.Green)
		return
	end
	for _, stack in profile.stash do
		if stack.id == "DoctorsKit" then
			if Components.request("TreatSickness") then
				Components.toast("Cured. You are at full health again", Theme.Green)
			end
			return
		end
	end
	Components.toast(`The medic needs a Doctor's Kit ({Items.DoctorsKit.price} ₽ from Anvil at the trading post)`, Theme.Yellow)
end

local function showPrize(view: Types.CrateView)
	lidUntil = os.clock() + Crate.OpenSeconds
	if crateSound then
		crateSound:Play()
	end
	local names, color = {}, Theme.Text
	for _, item in view.items do
		local config = Items[item.id]
		table.insert(names, `{Theme.icon(item.id, config.category)} {config.name}{if item.n > 1 then ` x{item.n}` else ""}`)
		color = Theme.Rarity[config.rarity]
	end
	local list = table.concat(names, " + ")
	if prizeTag and prizeLabel then
		prizeLabel.Text = `{view.name}\n{list}`
		prizeLabel.TextColor3 = color
		prizeTag.Enabled = true
	end
	if view.userId == me.UserId then
		Components.toast(`Relief Crate: {list}`, color)
	end
end

local function swing(pivot: BasePart?, parts: { [BasePart]: CFrame }, open: number, angle: number)
	if pivot then
		local eased = 1 - (1 - open) ^ 3
		local turn = pivot.CFrame * CFrame.Angles(eased * angle, 0, 0) * pivot.CFrame:Inverse()
		for part, closed in parts do
			part.CFrame = turn * closed
		end
	end
end

function Depot.update(dt: number)
	local want = if stashOpen() then 1 else 0
	if want ~= stashAt then
		stashAt = if want > stashAt then math.min(1, stashAt + dt * 2.2) else math.max(0, stashAt - dt * 1.4)
		swing(stashHinge, stashLid, stashAt, STASH_LID_ANGLE)
	end
	elapsed += dt
	if elapsed >= EVERY then
		elapsed = 0
		step()
	end
	Fire.flicker(os.clock())
	EventStage.update(dt)
	local goal = if os.clock() < lidUntil then 1 else 0
	if goal ~= lidAt then
		lidAt = if goal > lidAt then math.min(1, lidAt + dt * 2.2) else math.max(0, lidAt - dt * 1.4)
		if goal == 0 and prizeTag then
			prizeTag.Enabled = false
		end
		swing(hinge, lid, lidAt, LID_ANGLE)
	end
end

function Depot.start(
	open: (tab: string, gate: number?) -> (),
	bench: () -> (),
	post: (counter: "Sell" | "Buy") -> (),
	joinSquad: (gate: number) -> (),
	event: () -> ()
)
	openMenu, openBench, openPost, join, openEvent = open, bench, post, joinSquad, event
	EventStage.start()
	local function arrive()
		settled = os.clock() + SETTLE
		walkedOff = false
		visit = nil
	end
	State.changed("place", arrive)
	me.CharacterAdded:Connect(arrive)
	State.changed("crate", showPrize)
	State.changed("gates", function(views: { Types.GateView })
		-- The horn sounds when a countdown begins.
		for number, view in views do
			local horn = horns[number]
			if horn and view.startsAt and not starts[number] then
				horn:Play()
			end
			starts[number] = view.startsAt
		end
	end)
	ProximityPromptService.PromptTriggered:Connect(function(prompt: ProximityPrompt)
		local what = prompt:GetAttribute("Opens")
		if what == "Sell" or what == "Buy" then
			openPost(what)
		elseif what == "Lockers" then
			openMenu("Stash")
		elseif what == "Arsenal" then
			openBench()
		elseif what == "Medic" then
			treat()
		elseif what == "Invite" then
			Invites.open()
		elseif what == "Event" then
			openEvent()
		end
	end)
end

return Depot
