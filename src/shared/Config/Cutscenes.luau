--!strict
-- The camera moves between hub and block. Positions are studs in Roblox axes (x, height, z).
--   Leave[gate]   the way out in the hall (relative to the lobby's origin), only while the map is not known;
--                 otherwise the map's own ride plays (Config/Travel)
--   Maps[block]   the arrival over the block the player is about to enter, before they are deployed into it
--   Extracted     coming home through a gate from an unknown map (x is relative to the middle of that gate)
--   Died          waking up on a ward bed (relative to the character's HumanoidRootPart)
-- `on` (Config/Travel): "Ride" = eye and look are seen from the moving vehicle, "Track" = only the look is.
export type Shot = { seconds: number, fov: number, eye: Vector3, look: Vector3, toEye: Vector3, toLook: Vector3, on: string? }
export type Scene = { title: string, line: string, shots: { Shot } }

local function shot(seconds: number, fov: number, eye: Vector3, look: Vector3, toEye: Vector3, toLook: Vector3): Shot
	return { seconds = seconds, fov = fov, eye = eye, look = look, toEye = toEye, toLook = toLook }
end

local function scene(title: string, line: string, ...: Shot): Scene
	return { title = title, line = line, shots = { ... } }
end

local v = Vector3.new

local Leave: { Scene } = {
	scene("BOARDING THE TRUCK", "Low danger zone", shot(3.5, 62, v(-47, 10, -6), v(-60, 7, -48), v(-57, 7, -30), v(-61, 6, -70))),
	scene("TAKING THE METRO", "Medium danger zone", shot(3.5, 62, v(-9, 10, -8), v(-20, 7, -48), v(-18, 6.5, -34), v(-22, 6, -60))),
	scene("DOWN THE HATCH", "High danger zone", shot(3.5, 62, v(32, 10, -10), v(20, 6, -48), v(21, 6, -34), v(20, 5, -70))),
	scene("WHEELS UP", "Extreme danger zone", shot(3.5, 66, v(48, 9, -8), v(62, 7, -55), v(58, 7, -34), v(70, 13, -90))),
}

local Maps: { [string]: Scene } = {
	ResidentialNorth = scene(
		"RESIDENTIAL BLOCK NORTH",
		"Nobody came back for their things.",
		shot(3, 60, v(-250, 100, 240), v(0, 20, 0), v(-170, 75, 170), v(0, 25, -20)),
		shot(3, 55, v(-120, 8, 30), v(0, 16, 0), v(-60, 8, 10), v(60, 22, -10))
	),
	Hospital = scene(
		"HOSPITAL",
		"The last patients never left.",
		shot(3, 60, v(-230, 110, 330), v(-20, 30, 150), v(-150, 80, 290), v(-20, 40, 150)),
		shot(3, 55, v(60, 45, 265), v(-30, 35, 160), v(0, 40, 250), v(-40, 55, 165))
	),
	Factory = scene(
		"RED STAR FACTORY",
		"The reactor side still runs hot.",
		shot(3, 60, v(-30, 130, 180), v(-245, 40, 340), v(-90, 95, 230), v(-245, 50, 340)),
		shot(3, 58, v(250, 48, -235), v(110, 45, -334), v(205, 56, -250), v(105, 55, -334))
	),
	School = scene(
		"SCHOOL No. 7",
		"Class was never dismissed.",
		shot(3, 60, v(-200, 95, 320), v(0, 15, 110), v(-130, 70, 270), v(0, 20, 110)),
		shot(3, 55, v(70, 8, 200), v(-20, 25, 130), v(20, 10, 195), v(-40, 38, 130))
	),
	Station = scene(
		"TRAIN STATION",
		"The evacuation trains never left.",
		shot(3, 60, v(-220, 100, 280), v(0, 20, 60), v(-150, 75, 230), v(0, 25, 60)),
		shot(3, 55, v(60, 32, 180), v(-30, 30, 90), v(0, 28, 175), v(-40, 45, 90))
	),
	Market = scene(
		"MARKET SQUARE",
		"Everything has a price here.",
		shot(3, 60, v(-240, 95, 180), v(0, 10, -40), v(-170, 70, 130), v(0, 15, -40)),
		shot(3, 58, v(-130, 24, 45), v(-40, 14, -50), v(-60, 27, 55), v(30, 16, -55))
	),
	Military = scene(
		"MILITARY CAMP",
		"Orders were to shoot on sight.",
		shot(3, 60, v(-220, 95, 140), v(-40, 10, -80), v(-150, 70, 100), v(-60, 15, -100)),
		shot(3, 55, v(-60, 7, 70), v(-100, 12, -20), v(-70, 10, 0), v(-110, 40, -140))
	),
	Sewers = scene(
		"SEWERS",
		"Listen before you move.",
		shot(3, 70, v(-62, -11, 36), v(20, -24, -10), v(-32, -12, 37), v(34, -24, -14)),
		shot(3, 70, v(172, -13, -219), v(292, -17, -224), v(204, -13, -219), v(324, -17, -224))
	),
}

local Extracted = scene(
	"EXTRACTED",
	"Home. Depot 7.",
	shot(2.4, 62, v(6, 8, -60), v(0, 4, -38), v(2, 6, -49), v(0, 4, -36)),
	shot(2.8, 55, v(10, 9, -20), v(0, 4, -39), v(4, 6, -28), v(0, 4.5, -39))
)

local Died = scene(
	"YOU WOKE UP",
	"Depot 7 medical ward",
	shot(2.8, 70, v(0, -0.6, 8), v(0.5, 6, 6), v(0, -0.2, 7), v(0, 4, -4)),
	shot(2.4, 70, v(0, -0.2, 7), v(0, 4, -4), v(0, 1.5, 0), v(0, 1.5, -10))
)

local Cutscenes = { Leave = Leave, Maps = Maps, Extracted = Extracted, Died = Died }

function Cutscenes.seconds(of: Scene?): number
	local total = 0
	if of then
		for _, part in of.shots do
			total += part.seconds
		end
	end
	return total
end

return table.freeze(Cutscenes)
