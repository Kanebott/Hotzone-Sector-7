--!strict
-- The rides to the maps and home again, one per map: a small stage that only the client builds (Controllers/TravelStage)
-- from ReplicatedStorage.Travel.<map>, or from plain parts while that model is missing.
-- Positions are studs in the stage's own axes, ground at y = 0. A ride faces -Z at yaw 0 and drives off that way.
-- Routes are in stage coordinates; seats, lamps, doors and dust "on the ride" are in the ride's own coordinates.
-- Doors are modelled shut. `turn` (degrees round the UpVector of their "Axis" part) or `slide` is how far they open.
local Cutscenes = require("./Cutscenes")

export type Shot = Cutscenes.Shot
export type Leg = { to: Vector3, hop: number? } -- `hop`: jumped instead of walked, this high above the straight line
export type Seat = { at: Vector3, yaw: number, pose: "Sit" | "Stand" } -- `at`: the surface sat or stood on
export type Key = { time: number, offset: Vector3, yaw: number, pitch: number, roll: number }
export type Door = { turn: number?, slide: Vector3?, hinge: Vector3, size: Vector3, middle: Vector3 } -- hinge and on: stand-in
export type Lamp = {
	at: Vector3,
	ride: boolean,
	color: Color3,
	range: number,
	brightness: number,
	period: number, -- seconds of one blink, 0 = steady
	duty: number,
	phase: number,
}
export type Dust = { time: number, seconds: number, at: Vector3, ride: boolean, color: Color3, size: number, rise: number }
-- `name` is a sound of Config/SfxRegions. With `every` it starts again until `til`: engines.
export type Sound = { time: number, name: string, volume: number, pitch: number, every: number?, til: number? }
export type Way = {
	title: string,
	line: string,
	keys: { Key },
	shots: { Shot },
	doors: { from: number, to: number },
	dust: { Dust },
	sounds: { Sound },
}
export type Ride = {
	vehicle: string,
	at: Vector3, -- where the ride's "Pivot" stands while people get in and out
	yaw: number,
	size: Vector3,
	floor: number, -- its deck above the pivot
	color: Color3,
	water: boolean?, -- the stand-in has a quay and water instead of one floor
	spots: { Vector3 }, -- where the four wait, and where they stand when they are back
	routes: { { Leg } },
	seats: { Seat },
	starts: { number }, -- leaving: when each starts walking
	out: number, -- arriving: when the first gets up
	walkSpeed: number,
	hopSeconds: number,
	step: string, -- the footfall
	doors: { [string]: Door },
	lamps: { Lamp },
	spins: { [string]: { { number } } }, -- by model name: { time, turns per second } pairs
	wheel: number, -- radius: wheels without a spin of their own roll with the distance
	leave: Way,
	arrive: Way,
}

local v = Vector3.new
local rgb = Color3.fromRGB

local function shot(seconds: number, fov: number, eye: Vector3, look: Vector3, toEye: Vector3, toLook: Vector3, on: ("Ride" | "Track")?): Shot
	return { seconds = seconds, fov = fov, eye = eye, look = look, toEye = toEye, toLook = toLook, on = on }
end
local function key(time: number, offset: Vector3, yaw: number?, pitch: number?, roll: number?): Key
	return { time = time, offset = offset, yaw = yaw or 0, pitch = pitch or 0, roll = roll or 0 }
end
local function sit(x: number, y: number, z: number, yaw: number): Seat
	return { at = v(x, y, z), yaw = yaw, pose = "Sit" }
end
local function stand(x: number, y: number, z: number, yaw: number): Seat
	return { at = v(x, y, z), yaw = yaw, pose = "Stand" }
end
local function walk(x: number, y: number, z: number): Leg
	return { to = v(x, y, z) }
end
local function hop(x: number, y: number, z: number, height: number): Leg
	return { to = v(x, y, z), hop = height }
end
local function lamp(at: Vector3, color: Color3, range: number, brightness: number): Lamp
	return { at = at, ride = false, color = color, range = range, brightness = brightness, period = 0, duty = 1, phase = 0 }
end
local function blink(at: Vector3, color: Color3, range: number, period: number, duty: number, phase: number): Lamp
	return { at = at, ride = true, color = color, range = range, brightness = 4, period = period, duty = duty, phase = phase }
end
local function dust(time: number, seconds: number, at: Vector3, ride: boolean, color: Color3, size: number, rise: number): Dust
	return { time = time, seconds = seconds, at = at, ride = ride, color = color, size = size, rise = rise }
end
local function sound(time: number, name: string, volume: number, pitch: number, every: number?, til: number?): Sound
	return { time = time, name = name, volume = volume, pitch = pitch, every = every, til = til }
end

local DIRT = rgb(128, 110, 86)
local SMOKE = rgb(92, 92, 96)
local SPRAY = rgb(150, 182, 172)
local WARM = rgb(255, 214, 160)
local COLD = rgb(170, 196, 255)

local STARTS = { 0.4, 0.75, 1.1, 1.45 } -- 0.35 s apart

-- Army truck: over the tailgate onto two benches, then out through the gate ------------------------------------
local function truck(): Ride
	local SIZE = v(8, 9, 26)
	local DECK, SEAT, TAIL = 3.5, 4.8, 13
	local SEATS = { sit(-2.6, SEAT, 3, -90), sit(2.6, SEAT, 3, 90), sit(-2.6, SEAT, 8, -90), sit(2.6, SEAT, 8, 90) }
	local routes = {}
	for index, seat in SEATS do
		routes[index] = { walk(0, 0, TAIL + 3), hop(0, DECK, TAIL - 1.5, 1.6), walk(0, DECK, seat.at.Z) }
	end
	return {
		vehicle = "Army truck",
		at = v(0, 0, 0),
		yaw = 0,
		size = SIZE,
		floor = DECK,
		color = rgb(78, 86, 56),
		spots = { v(-5, 0, 28), v(-1.7, 0, 30), v(1.7, 0, 30), v(5, 0, 28) },
		routes = routes,
		seats = SEATS,
		starts = STARTS,
		out = 2.4,
		walkSpeed = 10,
		hopSeconds = 0.45,
		step = "StepGround",
		doors = { DoorTail = { turn = 100, hinge = v(0, DECK, TAIL), size = v(7, 2, 0.4), middle = v(0, DECK + 1, TAIL) } },
		lamps = { lamp(v(12, 14, 18), WARM, 46, 1.6), lamp(v(-14, 12, -18), COLD, 40, 1), blink(v(0, 7.5, 12), rgb(255, 170, 60), 14, 0, 1, 0) },
		spins = {},
		wheel = 1.7,
		leave = {
			title = "ARMY TRUCK",
			line = "Two benches, one tarp, no refunds.",
			keys = { key(0, v(0, 0, 0)), key(4.9, v(0, 0, 0)), key(6.3, v(0, 0, -8)), key(8.6, v(0, 0, -56)) },
			shots = {
				shot(2.6, 58, v(24, 9, 40), v(0, 3, 22), v(19, 7, 30), v(0, 4, 14)),
				shot(2.4, 55, v(9, 9, 27), v(0, 5, 8), v(7, 8, 23), v(0, 5, 5)),
				shot(3.6, 60, v(25, 6, -14), v(0, 5, -4), v(27, 8, -2), v(0, 4, 0), "Track"),
			},
			doors = { from = 4.3, to = 4.9 },
			dust = { dust(4.9, 2.6, v(0, 0.5, 13), true, DIRT, 3, 2), dust(4.9, 3.7, v(3, 2, 13.5), true, SMOKE, 1.2, 3) },
			sounds = {
				sound(4.5, "DoorSlam", 0.8, 0.8),
				sound(0.2, "BurrowRumble", 0.35, 0.8, 2.6, 4.6),
				sound(4.9, "BurrowRumble", 0.7, 1.1, 2, 8),
			},
		},
		arrive = {
			title = "BACK BEHIND THE WIRE",
			line = "The gate shuts after you.",
			keys = { key(0, v(0, 0, 55)), key(2.1, v(0, 0, 0)) },
			shots = {
				shot(2.3, 60, v(26, 7, -20), v(0, 4, 20), v(22, 8, -8), v(0, 4, 4), "Track"),
				shot(3.4, 56, v(20, 9, 34), v(0, 4, 14), v(14, 7, 40), v(0, 3, 24)),
			},
			doors = { from = 2.1, to = 2.5 },
			dust = { dust(0.2, 1.8, v(0, 0.5, 13), true, DIRT, 2.5, 2) },
			sounds = { sound(0, "BurrowRumble", 0.6, 1, 2, 2), sound(2.1, "DoorSlam", 0.7, 0.9) },
		},
	}
end

-- School bus: in at the front door ----------------------------------------------------------------------------
local function bus(): Ride
	local SIZE = v(8, 9, 34)
	local DECK, SEAT, DOOR = 2.5, 3.9, -11
	local SEATS = { sit(-2.4, SEAT, -2, 0), sit(2.4, SEAT, -3, 0), sit(-2.4, SEAT, -7, 0), sit(2.4, SEAT, -7, 0) }
	local routes = {}
	for index, seat in SEATS do
		routes[index] = { walk(7, 0, DOOR), hop(2.4, DECK, DOOR, 0.6), walk(0, DECK, DOOR + 1), walk(0, DECK, seat.at.Z) }
	end
	return {
		vehicle = "School bus",
		at = v(0, 0, 0),
		yaw = 0,
		size = SIZE,
		floor = DECK,
		color = rgb(226, 166, 38),
		spots = { v(16, 0, -18), v(18, 0, -13.5), v(18, 0, -8.5), v(16, 0, -4) },
		routes = routes,
		seats = SEATS,
		starts = STARTS,
		out = 2.35,
		walkSpeed = 10,
		hopSeconds = 0.4,
		step = "StepHard",
		doors = { DoorFront = { slide = v(0, 0, -2.6), hinge = v(4, DECK, DOOR), size = v(0.3, 5.5, 2.6), middle = v(4, DECK + 2.75, DOOR) } },
		lamps = {
			lamp(v(16, 13, -20), WARM, 44, 1.5),
			lamp(v(-12, 14, 14), COLD, 40, 1),
			blink(v(2.5, 9.3, -16), rgb(255, 150, 30), 14, 0.8, 0.5, 0),
			blink(v(-2.5, 9.3, -16), rgb(255, 150, 30), 14, 0.8, 0.5, 0.4),
		},
		spins = {},
		wheel = 1.7,
		leave = {
			title = "SCHOOL BUS",
			line = "Find a seat. No standing in the aisle.",
			keys = { key(0, v(0, 0, 0)), key(5.2, v(0, 0, 0)), key(6.6, v(0, 0, -7)), key(8.8, v(0, 0, -52)) },
			shots = {
				shot(2.8, 58, v(31, 9, -30), v(6, 3, -10), v(24, 7, -23), v(3, 4, -11)),
				shot(2.4, 52, v(19, 8, -14), v(2, 4, -9), v(17, 8, -7), v(0, 5, -5)),
				shot(3.6, 62, v(20, 3, -34), v(0, 4, -6), v(22, 5, -36), v(0, 4, -20), "Track"),
			},
			doors = { from = 4.6, to = 5.1 },
			dust = { dust(5.2, 3, v(-2.5, 1.5, 17.5), true, SMOKE, 1.6, 3) },
			sounds = {
				sound(4.6, "DoorShut", 0.8, 1.1),
				sound(0.2, "BurrowRumble", 0.3, 0.9, 2.6, 5),
				sound(5.2, "BurrowRumble", 0.6, 1.2, 2, 8.4),
			},
		},
		arrive = {
			title = "LAST STOP",
			line = "Everybody off.",
			keys = { key(0, v(0, 0, 55)), key(2.1, v(0, 0, 0)) },
			shots = {
				shot(2.2, 62, v(24, 5, -34), v(0, 4, 4), v(22, 6, -28), v(0, 4, -10), "Track"),
				shot(3.6, 55, v(25, 9, -22), v(6, 3, -10), v(29, 7, -4), v(12, 3, -11)),
			},
			doors = { from = 2.1, to = 2.5 },
			dust = { dust(1.6, 0.8, v(0, 0.5, 17), true, DIRT, 2, 1.5) },
			sounds = { sound(0, "BurrowRumble", 0.5, 1.1, 2, 2), sound(2.1, "DoorFast", 0.7, 1) },
		},
	}
end

-- Ambulance: the rear doors shut behind them and the beacon goes -----------------------------------------------
local function ambulance(): Ride
	local SIZE = v(8, 9, 22)
	local DECK, SEAT, REAR = 2.5, 3.9, 11
	local SEATS = { sit(-2.5, SEAT, 2, -90), sit(2.5, SEAT, 2, 90), sit(-2.5, SEAT, 6.5, -90), sit(2.5, SEAT, 6.5, 90) }
	local routes = {}
	for index, seat in SEATS do
		routes[index] = { walk(0, 0, REAR + 3), hop(0, DECK, REAR - 1.5, 1), walk(0, DECK, seat.at.Z) }
	end
	return {
		vehicle = "Ambulance",
		at = v(0, 0, 0),
		yaw = 0,
		size = SIZE,
		floor = DECK,
		color = rgb(222, 224, 218),
		spots = { v(-5, 0, 25), v(-1.7, 0, 27), v(1.7, 0, 27), v(5, 0, 25) },
		routes = routes,
		seats = SEATS,
		starts = STARTS,
		out = 2.45,
		walkSpeed = 10,
		hopSeconds = 0.45,
		step = "StepHard",
		doors = {
			DoorLeft = { turn = -105, hinge = v(-3.8, DECK, REAR), size = v(3.8, 6, 0.3), middle = v(-1.9, DECK + 3, REAR) },
			DoorRight = { turn = 105, hinge = v(3.8, DECK, REAR), size = v(3.8, 6, 0.3), middle = v(1.9, DECK + 3, REAR) },
		},
		lamps = {
			blink(v(-2.4, 10, -4), rgb(255, 40, 40), 34, 0.5, 0.5, 0),
			blink(v(2.4, 10, -4), rgb(50, 90, 255), 34, 0.5, 0.5, 0.25),
			blink(v(0, 7.5, 4), rgb(232, 244, 255), 12, 0, 1, 0),
			lamp(v(14, 13, 20), COLD, 42, 1.3),
		},
		spins = {},
		wheel = 1.5,
		leave = {
			title = "AMBULANCE RUN",
			line = "Nobody asked who it is for.",
			keys = { key(0, v(0, 0, 0)), key(5.4, v(0, 0, 0)), key(6.6, v(0, 0, -9)), key(8.7, v(-6, 0, -55), 12) },
			shots = {
				shot(2.7, 56, v(18, 6, 36), v(0, 4, 16), v(13, 6, 28), v(0, 4, 10)),
				shot(2.6, 50, v(6, 6, 24), v(0, 5, 8), v(3, 6, 21), v(0, 5, 7)),
				shot(3.4, 64, v(22, 4, 12), v(0, 6, -4), v(20, 3, 22), v(-4, 5, -30), "Track"),
			},
			doors = { from = 4.6, to = 5.2 },
			dust = { dust(5.4, 2, v(0, 0.5, 11), true, DIRT, 2, 2) },
			sounds = {
				sound(5, "DoorSlam", 0.9, 1),
				sound(0.2, "BurrowRumble", 0.3, 1, 2.6, 5),
				sound(5.4, "BurrowRumble", 0.6, 1.3, 2, 8),
			},
		},
		arrive = {
			title = "DISCHARGED",
			line = "Walk it off.",
			keys = { key(0, v(8, 0, 55), 10), key(2.1, v(0, 0, 0)) },
			shots = {
				shot(2.3, 60, v(20, 5, -24), v(0, 5, 18), v(17, 6, -12), v(0, 5, 2), "Track"),
				shot(3.3, 54, v(14, 6, 32), v(0, 4, 13), v(17, 8, 36), v(0, 3, 22)),
			},
			doors = { from = 2.1, to = 2.55 },
			dust = { dust(1.5, 0.8, v(0, 0.5, -11), true, DIRT, 2, 1.5) },
			sounds = { sound(0, "BurrowRumble", 0.5, 1.2, 2, 2), sound(2.1, "DoorFast", 0.8, 0.9) },
		},
	}
end

-- Train: in through the sliding doors, and it pulls out -------------------------------------------------------
local function train(): Ride
	local SIZE = v(8, 9, 40)
	local DECK, SEAT, DOORS = 1.5, 2.9, 4
	local SEATS = { sit(-2.4, SEAT, -6, -90), sit(-2.4, SEAT, 6, -90), sit(-2.4, SEAT, -2.5, -90), sit(-2.4, SEAT, 2.5, -90) }
	local routes = {}
	for index, seat in SEATS do
		local door = if seat.at.Z < 0 then -DOORS else DOORS
		routes[index] = { walk(7, 0, door), hop(2.4, DECK, door, 0.5), walk(0, DECK, seat.at.Z) }
	end
	return {
		vehicle = "Train",
		at = v(0, 0, 0),
		yaw = 0,
		size = SIZE,
		floor = DECK,
		color = rgb(62, 92, 100),
		spots = { v(17, 0, -10), v(17, 0, 10), v(19, 0, -3.5), v(19, 0, 3.5) },
		routes = routes,
		seats = SEATS,
		starts = STARTS,
		out = 2.45,
		walkSpeed = 10,
		hopSeconds = 0.4,
		step = "StepHard",
		doors = {
			DoorLeft = { slide = v(0, 0, -3), hinge = v(4, DECK, -DOORS), size = v(0.3, 6, 3), middle = v(4, DECK + 3, -DOORS) },
			DoorRight = { slide = v(0, 0, 3), hinge = v(4, DECK, DOORS), size = v(0.3, 6, 3), middle = v(4, DECK + 3, DOORS) },
		},
		lamps = {
			lamp(v(12, 11, -14), WARM, 30, 1.6),
			lamp(v(12, 11, 14), WARM, 30, 1.6),
			blink(v(0, 7.5, 0), rgb(255, 232, 190), 16, 0, 1, 0),
			blink(v(3.5, 9, -19), rgb(255, 60, 40), 10, 1, 0.5, 0),
		},
		spins = {},
		wheel = 1.2,
		leave = {
			title = "LAST TRAIN OUT",
			line = "Stand clear of the closing doors.",
			keys = { key(0, v(0, 0, 0)), key(5.2, v(0, 0, 0)), key(6.6, v(0, 0, -6)), key(9, v(0, 0, -62)) },
			shots = {
				shot(2.6, 60, v(25, 8, 26), v(6, 3, 0), v(22, 7, 14), v(4, 4, -2)),
				shot(2.6, 48, v(22, 5, -6), v(0, 4, 0), v(16, 5, -2), v(0, 4, 0)),
				shot(3.8, 58, v(12, 6, 30), v(0, 5, 0), v(10, 6, 32), v(0, 5, -30), "Track"),
			},
			doors = { from = 4.4, to = 5 },
			dust = { dust(5.2, 1.5, v(3, 0.3, -18), true, SMOKE, 2, 1) },
			sounds = {
				sound(4.5, "DoorShut", 0.9, 0.8),
				sound(5.2, "StepMetal", 0.7, 0.55, 0.45, 8.6),
				sound(5.3, "Rush", 0.4, 0.6),
			},
		},
		arrive = {
			title = "END OF THE LINE",
			line = "Mind the gap.",
			keys = { key(0, v(0, 0, 60)), key(2.2, v(0, 0, 0)) },
			shots = {
				shot(2.3, 58, v(14, 6, -34), v(0, 5, 20), v(16, 6, -28), v(0, 5, 0), "Track"),
				shot(3.5, 54, v(23, 6.5, -20), v(6, 3, 0), v(25, 7, -8), v(12, 3, 0)),
			},
			doors = { from = 2.2, to = 2.6 },
			dust = { dust(1.7, 0.7, v(3, 0.3, -16), true, SMOKE, 1.8, 1) },
			sounds = { sound(0, "StepMetal", 0.6, 0.5, 0.4, 1.8), sound(2.2, "DoorSlow", 0.6, 1.4) },
		},
	}
end

-- Pickup: the team jumps into the open bed and it tears off ---------------------------------------------------
local function pickup(): Ride
	local SIZE = v(8, 7, 20)
	local DECK, SEAT, TAIL = 3, 3.8, 10
	local SEATS = { sit(-2.4, SEAT, 2.5, -90), sit(2.4, SEAT, 2.5, 90), sit(-2.4, SEAT, 7, -90), sit(2.4, SEAT, 7, 90) }
	local routes = {}
	for index, seat in SEATS do
		local side = if seat.at.X < 0 then -1.8 else 1.8
		routes[index] = { walk(side, 0, TAIL + 4), hop(side, DECK, seat.at.Z, 3) }
	end
	return {
		vehicle = "Pickup truck",
		at = v(0, 0, 0),
		yaw = 0,
		size = SIZE,
		floor = DECK,
		color = rgb(150, 62, 44),
		spots = { v(-6, 0, 27), v(6, 0, 27), v(-2, 0, 30), v(2, 0, 30) },
		routes = routes,
		seats = SEATS,
		starts = STARTS,
		out = 2.3,
		walkSpeed = 14,
		hopSeconds = 0.55,
		step = "StepGround",
		doors = {},
		lamps = { lamp(v(10, 13, 16), rgb(255, 190, 120), 46, 1.8), lamp(v(-16, 10, -20), COLD, 36, 1), blink(v(0, 3, 10), rgb(255, 40, 30), 9, 0, 1, 0) },
		spins = {},
		wheel = 1.5,
		leave = {
			title = "HITCHING A PICKUP",
			line = "Jump in. It does not wait.",
			keys = { key(0, v(0, 0, 0)), key(4.1, v(0, 0, 0)), key(4.9, v(0, 0, -4), 0, 4), key(6.2, v(6, 0, -28), -18), key(8.2, v(2, 0, -62), 10) },
			shots = {
				shot(2, 64, v(14, 4, 34), v(0, 3, 18), v(10, 4, 24), v(0, 4, 8)),
				shot(2.2, 55, v(17, 10, 12), v(0, 4, 4), v(15, 9, 4), v(0, 4, 5)),
				shot(4, 70, v(11, 3, 22), v(0, 4, 0), v(14, 7, 28), v(0, 3, -20), "Track"),
			},
			doors = { from = 0, to = 0.1 },
			dust = { dust(4.1, 2.8, v(-3, 0.5, 8), true, DIRT, 4.5, 3), dust(4.1, 2.8, v(3, 0.5, 8), true, DIRT, 4.5, 3) },
			sounds = {
				sound(0.2, "BurrowRumble", 0.35, 1.2, 2.4, 4),
				sound(4.1, "Rush", 0.6, 0.8),
				sound(4.1, "BurrowRumble", 0.7, 1.5, 1.6, 7.6),
			},
		},
		arrive = {
			title = "OFF THE TAILGATE",
			line = "Still in one piece.",
			keys = { key(0, v(-7, 0, 55), -14), key(2, v(0, 0, 0)) },
			shots = {
				shot(2.1, 66, v(16, 3, -22), v(0, 3, 24), v(14, 4, -12), v(0, 3, 4), "Track"),
				shot(3.3, 56, v(19, 8, 26), v(0, 4, 8), v(12, 6, 38), v(0, 3, 22)),
			},
			doors = { from = 0, to = 0.1 },
			dust = { dust(1.3, 1.1, v(0, 0.5, 9), true, DIRT, 4, 2) },
			sounds = { sound(0, "BurrowRumble", 0.6, 1.4, 1.8, 1.8), sound(2, "Land", 0.7, 0.8) },
		},
	}
end

-- Freight container: they walk in, the crane takes it away ----------------------------------------------------
local function container(): Ride
	local SIZE = v(8, 9, 20)
	local DECK, END = 0.6, 10
	local SEATS = { stand(-2.2, DECK, -5, 180), stand(2.2, DECK, -5, 180), stand(-2.2, DECK, 1, 180), stand(2.2, DECK, 1, 180) }
	local routes = {}
	for index, seat in SEATS do
		routes[index] = { walk(seat.at.X, 0, END + 2), hop(seat.at.X, DECK, END - 1, 0.4), walk(seat.at.X, DECK, seat.at.Z) }
	end
	return {
		vehicle = "Freight container",
		at = v(0, 0, 0),
		yaw = 0,
		size = SIZE,
		floor = DECK,
		color = rgb(156, 84, 40),
		spots = { v(-5, 0, 23), v(5, 0, 23), v(-2, 0, 26), v(2, 0, 26) },
		routes = routes,
		seats = SEATS,
		starts = STARTS,
		out = 2.55,
		walkSpeed = 10,
		hopSeconds = 0.3,
		step = "StepMetal",
		doors = {
			DoorLeft = { turn = -115, hinge = v(-3.8, DECK, END), size = v(3.8, 7.5, 0.3), middle = v(-1.9, DECK + 3.75, END) },
			DoorRight = { turn = 115, hinge = v(3.8, DECK, END), size = v(3.8, 7.5, 0.3), middle = v(1.9, DECK + 3.75, END) },
		},
		lamps = {
			lamp(v(16, 16, 16), rgb(255, 186, 96), 48, 2),
			lamp(v(-18, 24, -10), COLD, 44, 1),
			blink(v(0, 8, -4), rgb(255, 210, 150), 14, 0, 1, 0),
			blink(v(0, 11, 0), rgb(255, 150, 20), 22, 0.7, 0.4, 0),
		},
		spins = {},
		wheel = 1,
		leave = {
			title = "FREIGHT, ONE CRATE",
			line = "Hold on to something.",
			keys = {
				key(0, v(0, 0, 0)),
				key(5.8, v(0, 0, 0)),
				key(6.6, v(0, 6, 0), 0, 0, 3),
				key(7.6, v(-9, 24, -2), 20, 0, -4),
				key(8.9, v(-34, 40, -8), 46, 0, 3),
			},
			shots = {
				shot(3, 58, v(22, 7, 32), v(0, 3, 14), v(16, 6, 24), v(0, 4, 6)),
				shot(2.6, 52, v(5, 6, 21), v(0, 4, -2), v(3, 5, 18), v(0, 4, -2)),
				shot(3.3, 66, v(26, 3, 18), v(0, 6, 0), v(22, 2, 22), v(0, 6, 0), "Track"),
			},
			doors = { from = 5, to = 5.6 },
			dust = { dust(5.8, 0.9, v(0, 0.3, 0), false, DIRT, 5, 1) },
			sounds = {
				sound(5.3, "DoorSlam", 1, 0.6),
				sound(5.8, "OpenMetal", 0.9, 0.5, 0.9, 8.4),
				sound(6.2, "Rush", 0.3, 0.7),
			},
		},
		arrive = {
			title = "DELIVERED",
			line = "Handle with care.",
			keys = { key(0, v(-14, 38, -4), 30, 0, 4), key(1.3, v(-2, 10, 0), 6, 0, -2), key(2.2, v(0, 0, 0)) },
			shots = {
				shot(2.4, 66, v(24, 3, 24), v(0, 10, 0), v(21, 4, 22), v(0, 5, 0), "Track"),
				shot(3.4, 54, v(16, 7, 30), v(0, 3, 10), v(20, 9, 34), v(0, 3, 20)),
			},
			doors = { from = 2.2, to = 2.65 },
			dust = { dust(2.1, 0.5, v(0, 0.3, 0), false, DIRT, 7, 1) },
			sounds = { sound(0, "OpenMetal", 0.7, 0.6, 0.9, 1.8), sound(2.2, "Land", 1, 0.5) },
		},
	}
end

-- Helicopter: run up under the turning rotor, lift, tilt, gone ------------------------------------------------
local function helicopter(): Ride
	local SIZE = v(8, 9, 30)
	local DECK, SEAT = 2.5, 3.9
	local SEATS = { sit(-2, SEAT, -2.5, -90), sit(-2, SEAT, 2.5, -90), sit(2, SEAT, -4, 90), sit(2, SEAT, 4, 90) }
	local routes = {}
	for index, seat in SEATS do
		routes[index] = { walk(8, 0, 0), hop(2.5, DECK, 0, 1), walk(0, DECK, seat.at.Z * 0.6) }
	end
	return {
		vehicle = "Helicopter",
		at = v(0, 0, 0),
		yaw = 0,
		size = SIZE,
		floor = DECK,
		color = rgb(66, 74, 52),
		spots = { v(25, 0, -6), v(27, 0, -2), v(27, 0, 3), v(25, 0, 7) },
		routes = routes,
		seats = SEATS,
		starts = STARTS,
		out = 2.45,
		walkSpeed = 14,
		hopSeconds = 0.4,
		step = "StepHard",
		doors = { DoorSide = { slide = v(0, 0, 6), hinge = v(4, DECK, 0), size = v(0.3, 5, 6), middle = v(4, DECK + 2.5, 0) } },
		lamps = {
			blink(v(0, 9.5, 8), rgb(255, 40, 40), 26, 1, 0.2, 0),
			blink(v(0, 1.5, -12), rgb(230, 240, 255), 30, 0, 1, 0),
			blink(v(0, 7, 0), rgb(120, 255, 150), 12, 0, 1, 0),
			lamp(v(18, 10, 14), WARM, 44, 1.2),
			lamp(v(-16, 8, -16), COLD, 36, 1),
		},
		spins = { SpinRotor = { { 0, 2.6 }, { 5, 3.4 } }, SpinTail = { { 0, 4 }, { 5, 5 } } },
		wheel = 1,
		leave = {
			title = "WHEELS UP",
			line = "Heads down under the rotor.",
			keys = {
				key(0, v(0, 0, 0)),
				key(5, v(0, 0, 0)),
				key(6, v(0, 5, 0)),
				key(7, v(0, 14, -9), 0, -13),
				key(8.9, v(10, 34, -58), -14, -15, -8),
			},
			shots = {
				shot(2.4, 60, v(36, 9, 16), v(14, 3, 0), v(27, 7, 11), v(5, 4, 0)),
				shot(2.4, 52, v(17, 6, -5), v(0, 4, 0), v(14, 6, 3), v(0, 4, 0)),
				shot(4.1, 68, v(20, 1.5, 17), v(0, 4, 0), v(22, 1.5, 20), v(0, 4, 0), "Track"),
			},
			doors = { from = 4.2, to = 4.8 },
			dust = { dust(0, 7, v(0, 0.3, 0), false, DIRT, 6, 1), dust(4.8, 1.8, v(0, 0.3, 0), false, DIRT, 10, 2) },
			sounds = {
				sound(0, "StepMetal", 0.35, 0.45, 0.2, 8.6),
				sound(4.4, "DoorShut", 0.9, 0.7),
				sound(5, "Rush", 0.8, 0.55),
			},
		},
		arrive = {
			title = "TOUCHDOWN",
			line = "Boots back on the pad.",
			keys = { key(0, v(0, 36, 52), 0, 9), key(1.3, v(0, 11, 12), 0, 7), key(2.2, v(0, 0, 0)) },
			shots = {
				shot(2.4, 68, v(22, 2, -18), v(0, 8, 8), v(20, 2, -16), v(0, 4, 0), "Track"),
				shot(3.4, 55, v(32, 8, 14), v(8, 3, 0), v(38, 10, 6), v(20, 3, 0)),
			},
			doors = { from = 2.2, to = 2.6 },
			dust = { dust(1, 2, v(0, 0.3, 0), false, DIRT, 9, 2), dust(3, 2.8, v(0, 0.3, 0), false, DIRT, 5, 1) },
			sounds = { sound(0, "StepMetal", 0.4, 0.45, 0.2, 5.4), sound(0.4, "Rush", 0.6, 0.5), sound(2.2, "Land", 0.9, 0.6) },
		},
	}
end

-- Motorboat: it glides out of the dark, takes them in and goes back -------------------------------------------
local function boat(): Ride
	local SIZE = v(8, 5, 22)
	local DECK, SEAT, EDGE = -1.2, 0, 6
	local SEATS = { sit(-1.8, SEAT, -4, 0), sit(1.8, SEAT, -2, 0), sit(-1.8, SEAT, 2, 0), sit(1.8, SEAT, 4, 0) }
	local routes = {}
	for index, seat in SEATS do
		routes[index] = { walk(EDGE, 0, seat.at.Z), hop(2, DECK, seat.at.Z, 0.8) }
	end
	return {
		vehicle = "Motorboat",
		at = v(0, 0, 0),
		yaw = 0,
		size = SIZE,
		floor = DECK,
		color = rgb(72, 82, 78),
		water = true,
		spots = { v(15, 0, -7), v(17, 0, -2.5), v(17, 0, 2.5), v(15, 0, 7) },
		routes = routes,
		seats = SEATS,
		starts = { 2, 2.35, 2.7, 3.05 }, -- the boat has to come in first
		out = 2.5,
		walkSpeed = 10,
		hopSeconds = 0.45,
		step = "StepHard",
		doors = {},
		lamps = {
			lamp(v(12, 9, -6), rgb(255, 170, 80), 40, 3),
			lamp(v(12, 9, 16), rgb(140, 200, 160), 36, 2),
			blink(v(0, 2.5, -10), rgb(255, 236, 180), 30, 0, 1, 0),
			blink(v(0, 2.5, 10.5), rgb(255, 80, 50), 10, 1.4, 0.7, 0),
		},
		spins = { SpinPropeller = { { 0, 3 }, { 2.4, 0.4 }, { 5.4, 0.4 }, { 6, 4 } } },
		wheel = 1,
		leave = {
			title = "THE FERRYMAN",
			line = "Sit low. Say nothing.",
			keys = { key(0, v(0, 0, -62)), key(2.4, v(0, 0, 0)), key(5.5, v(0, 0, 0)), key(6.8, v(0, 0, -9)), key(8.9, v(0, 0, -60)) },
			shots = {
				shot(2.4, 56, v(20, 5, 22), v(0, 0, -30), v(19, 5, 20), v(0, 1, -4), "Track"),
				shot(3.1, 55, v(18, 7, 13), v(5, 1, 0), v(13, 6, 11), v(0, 0, -1)),
				shot(3.4, 50, v(5, 4, 24), v(0, 1, 0), v(4, 3, 26), v(0, 0, -40)),
			},
			doors = { from = 0, to = 0.1 },
			dust = { dust(0.2, 2, v(0, -1.5, 11), true, SPRAY, 1.5, 1), dust(5.5, 3, v(0, -1.5, 11), true, SPRAY, 2.5, 2) },
			sounds = {
				sound(0, "StepWater", 0.5, 0.6, 0.5, 2.4),
				sound(3.4, "StepWater", 0.6, 0.9, 0.35, 4.6),
				sound(5.5, "StepWater", 0.8, 0.7, 0.4, 8.6),
				sound(0, "Drip", 0.5, 1),
			},
		},
		arrive = {
			title = "UP FOR AIR",
			line = "You still smell of it.",
			keys = { key(0, v(0, 0, -58)), key(2.3, v(0, 0, 0)) },
			shots = {
				shot(2.5, 60, v(14, 3, 18), v(0, 0, -26), v(15, 4, 17), v(0, 1, -2), "Track"),
				shot(3.2, 54, v(24, 8, 12), v(5, 1, 0), v(28, 9, 2), v(12, 2, 0)),
			},
			doors = { from = 0, to = 0.1 },
			dust = { dust(0, 1.9, v(0, -1.5, 11), true, SPRAY, 2, 1) },
			sounds = { sound(0, "StepWater", 0.6, 0.6, 0.45, 2.2), sound(2.4, "Drip", 0.6, 1.1) },
		},
	}
end

local Maps: { [string]: Ride } = {
	ResidentialNorth = truck(),
	School = bus(),
	Hospital = ambulance(),
	Station = train(),
	Market = pickup(),
	Factory = container(),
	Military = helicopter(),
	Sewers = boat(),
}

local Travel = {
	Maps = Maps,
	Origin = v(0, 3000, 0), -- where the client builds the stage, far from lobby and block
	ArriveGap = 0.25, -- between two getting up
	ArriveMaxSpeed = 15.5, -- the way back is walked faster when the scene would end first, never faster than this
	Seats = 4,
}

-- The cutscene of a way, in Config/Cutscenes' own form.
function Travel.scene(map: string, mode: "Leave" | "Arrive"): Cutscenes.Scene?
	local ride = Maps[map]
	if not ride then
		return nil
	end
	local way = if mode == "Leave" then ride.leave else ride.arrive
	return { title = way.title, line = way.line, shots = way.shots }
end

function Travel.seconds(map: string, mode: "Leave" | "Arrive"): number
	return Cutscenes.seconds(Travel.scene(map, mode))
end

return table.freeze(Travel)
