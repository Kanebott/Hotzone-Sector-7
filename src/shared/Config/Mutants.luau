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
	StillOne = {
		name = "Still One", health = 120, damage = 45, every = 2, windup = 0.25, reach = 6, radius = 2.2, height = 3,
		walk = 4, run = 24, xp = 45, group = { min = 1, max = 1 }, cost = 3,
		zones = { Yellow = true, Red = true }, notBefore = 120,
	},
	Moth = {
		name = "Moth", health = 45, damage = 12, every = 0.9, windup = 0.35, reach = 6, radius = 2, height = 5,
		walk = 6, run = 18, xp = 15, group = { min = 2, max = 4 }, cost = 1,
		zones = { Green = true, Yellow = true, Red = true }, notBefore = 60,
	},
	Snatcher = {
		name = "Snatcher", health = 60, damage = 5, every = 2, windup = 0.3, reach = 6, radius = 2, height = 2.2,
		walk = 6, run = 20, xp = 30, group = { min = 1, max = 1 }, cost = 2,
		zones = { Yellow = true, Red = true }, notBefore = 120,
	},
	Crier = {
		name = "Crier", health = 40, damage = 0, every = 1, windup = 1.4, reach = 0, radius = 2, height = 3,
		walk = 5, run = 17, xp = 25, group = { min = 1, max = 1 }, cost = 2,
		zones = { Green = true, Yellow = true }, notBefore = 60,
	},
	Brute = {
		name = "Brute", health = 320, damage = 50, every = 2.4, windup = 0.7, reach = 8.5, radius = 3.2, height = 3.6,
		walk = 5, run = 14.5, xp = 90, group = { min = 1, max = 1 }, cost = 5,
		zones = { Red = true }, notBefore = 0,
	},
}

return table.freeze({
	Types = Types,
	-- index = id on the wire: new ones only at the end
	Order = { "BlindOne", "Burrower", "PackHunter", "Ripper", "StillOne", "Moth", "Snatcher", "Crier", "Brute" },
	States = { "Idle", "Walk", "Run", "Attack", "Howl", "Emerge", "Dead", "Shriek", "Pounce", "Sprint", "Tired", "Still", "Flee", "Cower", "Sleep" },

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

	-- The kinds with one rule to learn (Systems/MutantMinds).
	-- Moves only while nobody looks: within `watch`, inside `cone` degrees of where a player faces, with a clear line.
	-- While looked at it is stone and takes only `stone` of the damage.
	StillOne = { watch = 60, cone = 42, sight = 45, sneakSight = 18, giveUp = 70, stone = 0.4, patrol = 20 },
	-- Sees only light: a torch from `torch`, a shot without a silencer (`hides`) from `flash`, which it remembers for
	-- `remember` seconds. It bites who has the torch on, or fired in the last `fresh` seconds.
	Moth = {
		torch = 45, flash = 35, remember = 4, circle = 3, fresh = 1, patrol = 20,
		hides = { Suppressor = true, OilCan = true, LongSuppressor = true } :: { [string]: boolean },
	},
	-- Takes one stack out of the bag and runs. Alive `escape` seconds later with nobody within `clearance`, it is gone.
	-- With nothing to take it scratches and runs `shy` seconds. Flees from point to point, `near` to `far` studs each.
	Snatcher = { sight = 35, sneakSight = 12, flee = 16.5, near = 25, far = 40, escape = 30, clearance = 25, scratch = 8, shy = 6, patrol = 20 },
	-- Wails for `windup` seconds, then everything within `range` hunts the player for `hunt` seconds. Keeps `keep` away.
	Crier = { sight = 40, sneakSight = 15, range = 55, hunt = 12, keep = 25, again = 14, cornered = 10, patrol = 20 },
	-- Sleeps until a player is within `wake` (crouched `sneakWake`), it is shot, or a noise reaches it from within
	-- `noise` of its home. Fights while a player is within `territory` of home and never goes farther than `leash`.
	-- `angle`: degrees from its facing (or its back) where the `front` (or `back`) factor on damage counts.
	Brute = { wake = 8, sneakWake = 3.5, noise = 12, rouse = 1.6, territory = 32, leash = 36, rest = 4, angle = 75, front = 0.3, back = 1.6, stun = 0.8 },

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
		-- Without this the common kinds fill every free place first and the others are hardly ever met: from `debutFrom`
		-- seconds into a raid, a kind that has not come for `debutAgain` seconds comes every `debutEvery` seconds, even if all
		-- places are taken.
		debutFrom = 60,
		debutEvery = 30,
		debutAgain = 240,
		debutExtra = 6, -- how far over the budget such a visit may go (in `cost`)
		calm = 8, -- no new spawns for this long after a mutant hurt someone
		near = 20, -- never spawns closer to a player than this
		far = 75, -- nor farther away than this
		despawn = 110,
		brutes = 2, -- never more Brutes than this,
		bruteApart = 60, -- nor two closer together than this, in studs
		-- Houses: Blind Ones lurk next to the containers, one or two at a time.
		indoors = 0.55, -- share of the groups that appear inside
		nearIndoors = 9,
		lurkers = 2,
	},

	-- A player who was too loud is hunted: everything within `range` runs to them, and a new group joins in.
	Rush = { range = 55, near = 12, far = 70, extra = 2, seconds = 12, overCap = 6 },
})
