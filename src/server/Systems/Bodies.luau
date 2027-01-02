--!strict
-- Bodies of dead players. A body is an anchored copy of the character, so it stays when the player goes home or leaves the game.
-- What can be taken from it is a container of LootService.
local StarterPlayer = game:GetService("StarterPlayer")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local DeadBody = require(ReplicatedStorage.Shared.Models.DeadBody)
local Runs = require(script.Parent.Runs)

local DROP = 300 -- studs a floor is looked for below somebody who dies in the air
local LENGTH = 3 -- studs from the hip to the head or the feet
local WAYS = 8

local Bodies = {}

local function rays(): RaycastParams
	local ignore: { Instance } = {}
	for _, run in Runs.all() do
		if run.root and run.root.Parent then
			table.insert(ignore, run.root.Parent)
		end
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignore
	params.RespectCanCollide = true
	return params
end

-- The floor under a player. Somebody who fell out of the world lies where they last stood, so nothing is lost with them.
function Bodies.floor(run: Runs.Run): CFrame
	local params = rays()
	for _, from in { run.root.Position, run.ground or run.root.Position } do
		local hit = workspace:Raycast(from, Vector3.new(0, -DROP, 0), params)
		if hit then
			local up = hit.Normal
			local floor = CFrame.new(hit.Position)
			if up and up.Y > 0.7 and up.Y < 0.999 then
				local right = up:Cross(Vector3.zAxis).Unit
				floor = CFrame.fromMatrix(hit.Position, right, up)
			end
			return floor
		end
	end
	return CFrame.new((run.ground or run.root.Position) - Vector3.new(0, 3, 0))
end

-- Turns the body so that neither head nor feet end up in a wall, if there is room.
local function fit(floor: CFrame, facing: number, side: boolean): CFrame
	local params = rays()
	local best, room = floor, -1
	for way = 0, WAYS - 1 do
		local at = floor * CFrame.Angles(0, facing + way * 2 * math.pi / WAYS, 0)
		local from = at.Position + at.UpVector * 0.8
		local free = LENGTH * 2
		for _, sign in { 1, -1 } do
			local reach = (if side then at.RightVector else at.LookVector) * LENGTH * sign
			local hit = workspace:Raycast(from, reach, params)
			if hit then
				free -= LENGTH - (hit.Position - from).Magnitude
			end
		end
		if free > room + 0.1 then
			best, room = at, free
		end
	end
	return best
end

-- The same for a bag, which lies across.
function Bodies.lay(floor: CFrame, facing: number): CFrame
	return fit(floor, facing, true)
end

-- The copy of the character, lying at `floor`. Not in the world yet.
function Bodies.make(run: Runs.Run, floor: CFrame): Model?
	local character = run.root.Parent or StarterPlayer:FindFirstChild("StarterCharacter")
	if not character then
		return nil
	end
	character.Archivable = true -- characters of players cannot be copied otherwise
	local body = character:Clone() :: Model
	local root = body:FindFirstChild("HumanoidRootPart")
	if not root then
		body:Destroy()
		return nil
	end
	local _, facing = run.root.CFrame:ToOrientation()
	local pose = DeadBody.Poses[math.random(#DeadBody.Poses)]
	local places = DeadBody.solve(body, pose, fit(floor, facing, math.abs(pose.lie.Z) > 45))
	for _, item in body:GetDescendants() do
		if item:IsA("BasePart") then
			item.Anchored = true
			item.CanCollide = false
			item.CanQuery = false
			item.CanTouch = false
			item.CFrame = places[item]
		elseif item:IsA("SpotLight") then
			item.Enabled = false
		elseif item:IsA("Humanoid") or item:IsA("LuaSourceContainer") or item:IsA("Sound") or item:IsA("JointInstance") or item:IsA("WeldConstraint") then
			item:Destroy()
		end
	end
	root:Destroy()
	body.Name = "Body"
	body:SetAttribute("UserId", run.player.UserId) -- the client lets it fall from where that player stood
	body:SetAttribute("DiedAt", workspace:GetServerTimeNow())
	local held = Runs.held(run)
	body:SetAttribute("Weapon", if held then held.id else nil)
	body:AddTag("DeadBody")
	return body
end

-- The character itself is still needed for a moment, for the camera of the player who died.
function Bodies.hide(run: Runs.Run)
	local character = run.root.Parent
	for _, item in (if character then character:GetDescendants() else {}) :: { Instance } do
		if item:IsA("BasePart") then
			item.Transparency = 1
			item.CanCollide = item == run.root
		elseif item:IsA("SpotLight") then
			item.Enabled = false
		end
	end
end

return Bodies
