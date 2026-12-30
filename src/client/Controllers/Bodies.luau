--!strict
-- Lets a dead player drop to the ground. The server already put the body where it stays; this only shows the way there.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")

local FALL = 0.55 -- seconds
local FRESH = 1.5 -- older bodies only streamed in

type Fall = { body: Instance, started: number, from: { [BasePart]: CFrame }, to: { [BasePart]: CFrame }, hip: BasePart }

local Bodies = {}

local falls: { Fall } = {}
local own: { body: Instance, character: Instance }?

local function show(body: Instance, clear: number)
	for _, part in body:GetDescendants() do
		if part:IsA("BasePart") then
			part.LocalTransparencyModifier = clear
		end
	end
end

local function add(body: Instance)
	local player = Players:GetPlayerByUserId(body:GetAttribute("UserId") or 0)
	local character = player and player.Character
	local age = workspace:GetServerTimeNow() - (body:GetAttribute("DiedAt") or 0)
	if not character or age > FRESH then
		return
	end
	if player == Players.LocalPlayer then
		-- The own eyes are still in there.
		show(body, 1)
		own = { body = body, character = character }
		return
	end
	local hip = body:FindFirstChild("LowerTorso")
	local oldHip = character:FindFirstChild("LowerTorso")
	if not hip or not hip:IsA("BasePart") or not oldHip or not oldHip:IsA("BasePart") then
		return
	end
	local from, to = {}, {}
	for _, part in body:GetChildren() do
		local old = character:FindFirstChild(part.Name)
		if part:IsA("BasePart") and old and old:IsA("BasePart") then
			from[part], to[part] = old.CFrame, part.CFrame
		end
	end
	table.insert(falls, { body = body, started = os.clock(), from = from, to = to, hip = hip })
end

function Bodies.start()
	CollectionService:GetInstanceAddedSignal("DeadBody"):Connect(add)
end

function Bodies.update()
	if own and not own.character.Parent then
		show(own.body, 0) -- gone home; on the way back into the match it can be found like any other
		own = nil
	end
	for index = #falls, 1, -1 do
		local fall = falls[index]
		local time = (os.clock() - fall.started) / FALL
		local share = math.min(1, time) ^ 2 -- faster and faster, like anything that falls
		local a, b = fall.from[fall.hip], fall.to[fall.hip]
		local hip = a:Lerp(b, share)
		for part, to in fall.to do
			-- Limbs move against the hip, so they stay on the body on the way.
			part.CFrame = if time >= 1 then to else hip * a:ToObjectSpace(fall.from[part]):Lerp(b:ToObjectSpace(to), share)
		end
		if time >= 1 or not fall.body.Parent then
			table.remove(falls, index)
		end
	end
end

return Bodies
