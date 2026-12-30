--!strict
-- The line in the world from the player to the marker set on the full map. It shortens as they get closer.
local Game = require(game:GetService("ReplicatedStorage").Shared.Config.Game)
local State = require("../Controllers/State")
local Components = require("./Components")
local MapScreen = require("./MapScreen")
local Theme = require("./TacticalTheme")

local AHEAD = 4 -- studs in front of the player where the line begins, so it does not fill the view
local ARRIVED = 10 -- studs, flat: the marker is reached and goes away
local FEET = 2.4 -- studs below the middle of the body

local WaypointLine = {}

local beam: Beam
local from: Attachment
local to: Attachment
local sign: BillboardGui
local distance: TextLabel
local grounded: Vector3? -- the marker the height below belongs to
local ground = Vector3.zero

local function show(on: boolean)
	beam.Enabled = on
	sign.Enabled = on
end

-- The marker's point can be the middle of a building or an exit's zone: the line ends on the floor under it.
local function floorUnder(point: Vector3, body: Instance): Vector3
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { body }
	local hit = workspace:Raycast(point + Vector3.new(0, 4, 0), Vector3.new(0, -60, 0), params)
	return (if hit then hit.Position else point) + Vector3.new(0, 0.4, 0)
end

function WaypointLine.update()
	local point = MapScreen.waypoint()
	local root = State.root()
	if not point or not root or not State.run then
		show(false)
		return
	end
	if grounded ~= point then
		grounded = point
		ground = floorUnder(point, root.Parent :: Instance)
	end
	local flat = Vector3.new(point.X - root.Position.X, 0, point.Z - root.Position.Z)
	if flat.Magnitude <= ARRIVED then
		MapScreen.clearWaypoint()
		Components.toast("You reached your marker", Theme.Green)
		show(false)
		return
	end
	from.WorldPosition = root.Position + flat.Unit * AHEAD - Vector3.new(0, FEET, 0)
	to.WorldPosition = ground
	distance.Text = `◆ {math.floor(flat.Magnitude / Game.StudsPerMeter)} m`
	show(true)
end

function WaypointLine.start()
	local function attachment(name: string): Attachment
		local made = Instance.new("Attachment")
		made.Name = name
		made.Parent = workspace.Terrain
		return made
	end
	from, to = attachment("WaypointFrom"), attachment("WaypointTo")
	beam = Instance.new("Beam")
	beam.Name = "WaypointBeam"
	beam.Attachment0 = from
	beam.Attachment1 = to
	beam.Color = ColorSequence.new(Theme.Hazard)
	beam.Transparency = NumberSequence.new(0.25)
	beam.Width0 = 0.4
	beam.Width1 = 0.4
	beam.FaceCamera = true
	beam.LightEmission = 1
	beam.LightInfluence = 0
	beam.Parent = workspace.Terrain

	-- Over walls too, so the marker can be found when the line is behind a building.
	sign = Instance.new("BillboardGui")
	sign.Name = "WaypointSign"
	sign.Adornee = to
	sign.AlwaysOnTop = true
	sign.Size = UDim2.fromOffset(120, 30)
	sign.StudsOffsetWorldSpace = Vector3.new(0, 5, 0)
	sign.ResetOnSpawn = false
	distance = Instance.new("TextLabel")
	distance.BackgroundTransparency = 1
	distance.Size = UDim2.fromScale(1, 1)
	distance.FontFace = Theme.Bold
	distance.TextSize = 20
	distance.TextColor3 = Theme.Hazard
	distance.TextStrokeTransparency = 0.3
	distance.Parent = sign
	sign.Parent = Components.playerGui
	show(false)
	State.changed("run", function(run)
		if not run then
			show(false)
		end
	end)
end

return WaypointLine
