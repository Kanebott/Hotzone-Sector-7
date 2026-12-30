--!strict
-- The mutants and the director that spawns them. Distances are in metres, speeds in studs per second.
export type Mutant = {
	name: string,
	health: number,
	damage: number,
	every: number, -- seconds between attacks
	windup: number, -- seconds between the visible start of an attack and the hit
	reach: number, -- studs
	radius: number, -- studs, how easy it is to hit
	height: number, -- studs from the ground to the middle of the body
	walk: number,
	run: number,
	xp: number,
	group: { min: number, max: number },
	cost: number,
	zones: { [string]: boolean },
	notBefore: number, -- seconds into the run
}

local Types: { [string]: Mutant } = {
	BlindOne = {
		name = "Blind One", health = 60, damage = 15, every = 1.3, windup = 0.45, reach = 6, radius = 2.2, height = 2.8,
		walk = 5, run = 15, xp = 15, group = { min = 2, max = 4 }, cost = 1,
		zones = { Green = true, Yellow = true }, notBefore = 0,
	},
	Burrower = {
		name = "Burrower", health = 130, damage = 30, every = 6, windup = 1.4, reach = 9, radius = 3, height = 2.5,
		walk = 9, run = 9, xp = 25, group = { min = 1, max = 1 }, cost = 2,
		zones = { Yellow = true, Red = true }, notBefore = 0,
	},
	PackHunter = {
		name = "Pack Hunter", health = 70, damage = 20, every = 1.1, windup = 0.35, reach = 6, radius = 2.2, height = 2.2,
		walk = 7, run = 19, xp = 20, group = { min = 3, max = 5 }, cost = 1,
		zones = { Red = true }, notBefore = 3 * 60,
	},
	Ripper = {
		name = "Ripper", health = 85, damage = 25, every = 1.2, windup = 0.3, reach = 7, radius = 2.3, height = 3.2,
		walk = 6, run = 16, xp = 35, group = { min = 1, max = 2 }, cost = 3,
		zones = { Yellow = true, Red = true }, notBefore = 90,
	},
}

return table.freeze({
	Types = Types,
	Order = { "BlindOne", "Burrower", "PackHunter", "Ripper" }, -- index = id on the wire
	States = { "Idle", "Walk", "Run", "Attack", "Howl", "Emerge", "Dead", "Shriek", "Pounce", "Sprint", "Tired" },

	Tick = 0.1,
	ShowRange = 90, -- mutants farther away are not sent to a player
	CorpseSeconds = 4,

	-- touch in studs: closer than this it notices you without noise; sneakTouch when you are crouched
	BlindOne = { touch = 5, sneakTouch = 3, search = 4, patrol = 20 },
	-- Feels steps through the ground: always within `sense`, farther the louder you are (loudness x hearing), up to `far`.
	Burrower = { sense = 7, sneakSense = 4, hearing = 1.5, far = 40, surfaced = 4, stun = 2 },
	-- Kinds without their own rules hunt alone by sight and sound.
	Hunter = { sight = 30, sneakSight = 11, giveUp = 60, search = 5, patrol = 20 },
	PackHunter = { sight = 35, sneakSight = 13, howl = 2.5, howlRange = 60, giveUp = 70, circle = 14, attackers = 2 },

	-- Special abilities (Systems/MutantAbilities; the poses follow the same times). Ranges and speeds in studs, times in seconds.
	Abilities = {
		-- Screams after it has lost someone, which warns those near. `warn` seconds later it listens: whoever moves
		-- during `listen` is heard by everything within `noise` metres.
		BlindOne = { cooldown = 14, chance = 0.7, windup = 0.45, warn = 3, listen = 0.7, length = 4.6, range = 55, moved = 1.5, noise = 20 },
		-- Leaps at the place where you stood when it took off.
		PackHunter = { cooldown = 7, near = 13, far = 36, windup = 0.4, leap = 0.5, land = 0.5, hit = 5.5, stun = 0.5 },
		-- Rears up while it is out of the ground and sends a wave through it. Jump over the wave.
		Burrower = { rest = 0.8, near = 6, range = 27, windup = 0.9, slam = 0.6, impact = 0.13, speed = 42, damage = 16, stun = 0.8, height = 5, jump = 1.8 },
		-- Shrieks, then runs you down much faster than anyone can sprint, along a line it can hardly bend. Out of breath afterwards.
		Ripper = { cooldown = 6, near = 15, far = 110, windup = 0.7, speed = 36, longest = 3.2, bend = 75, lock = 16, past = 12, tired = 2.4 },
	},

	Director = {
		every = 4, -- seconds between decisions
		base = 8,
		perPlayer = 5,
		perMinute = 0.8,
		cap = 40,
		calm = 8, -- no new spawns for this long after a mutant hurt someone
		near = 20, -- never spawns closer to a player than this
		far = 75, -- nor farther away than this
		despawn = 110,
		-- Houses: Blind Ones lurk next to the containers, one or two at a time.
		indoors = 0.55, -- share of the groups that appear inside
		nearIndoors = 9,
		lurkers = 2,
	},

	-- A player who was too loud is hunted: everything within `range` runs to them, and a new group joins in.
	Rush = { range = 55, near = 12, far = 70, extra = 2, seconds = 12, overCap = 6 },
})
