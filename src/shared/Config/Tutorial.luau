--!strict
-- The training run every new player does once, and what the guide "Flare" says in it.
-- Texts name keys as {run}, {bag} and so on; the client puts in the key of the device that is used.
export type Pose = "Talk" | "Point" | "Warn" | "Good"
export type Step = {
	id: string,
	pose: Pose,
	say: string, -- in the speech bubble
	task: string, -- what to do now
	count: number?, -- the task has this many parts
	client: boolean?, -- opening a window: only the client knows
	window: boolean?, -- done in a window, so an open one is not in the way
}

-- The order matters: Systems/TutorialService checks the step with the same id.
local Steps: { Step } = {
	{
		id = "Walk",
		pose = "Talk",
		say = "Flare here. Everything in the Sector has a price. Carry it out and it's yours. Die, and it's gone.",
		task = "Walk to the orange marker",
	},
	{
		id = "Move",
		pose = "Warn",
		say = "Things out here can hear you. Running is loud. Crouching is quiet.",
		task = "Run with {run}, then crouch with {duck}",
		count = 2,
	},
	{
		id = "Search",
		pose = "Point",
		say = "See that crate? Searching takes a moment, so look around before you start.",
		task = "Stand at the crate and press {use}",
	},
	{
		id = "Loot",
		pose = "Talk",
		say = "Every item has a value in rubles. The more value you bring home, the better the run.",
		task = "Take all the loot",
		window = true,
	},
	{
		id = "Bag",
		pose = "Good",
		say = "Nice find! Your backpack shows what you carry and what it is worth. Too much weight slows you down.",
		task = "Open your backpack with {bag}",
		client = true,
		window = true,
	},
	{
		id = "Ping",
		pose = "Talk",
		say = "Radiation is invisible, but your Geiger counter finds it. The best loot often lies in the worst places.",
		task = "Ping for radiation with {ping}",
	},
	{
		id = "Bolt",
		pose = "Warn",
		say = "Stop! There's an anomaly at the marker. Walk in and it hurts you. A bolt sets it off from a distance.",
		task = "Look at the marker and throw a bolt with {bolt}",
	},
	{
		id = "Shoot",
		pose = "Point",
		say = "A Blind One! It can't see you, but it hears every step and every shot.",
		task = "Aim with {aim} and shoot it with {fire}",
	},
	{
		id = "Reload",
		pose = "Good",
		say = "Good shot! Never walk on with a half-empty gun.",
		task = "Reload with {reload}",
	},
	{
		id = "Heal",
		pose = "Warn",
		say = "Check the bar in the top left: you picked up radiation. At 100% it kills you.",
		task = "Take Rad-Away with {heal}",
	},
	{
		id = "Map",
		pose = "Talk",
		say = "Time to get out. The map shows every exit and where the loot is.",
		task = "Open the map with {map}",
		client = true,
		window = true,
	},
	{
		id = "Exit",
		pose = "Point",
		say = "In a real run, other players may want your loot too. Keep your eyes open on the way out.",
		task = "Go to the truck",
	},
	{
		id = "Hold",
		pose = "Warn",
		say = "Stay here until the timer runs out. If you step away, it starts over.",
		task = "Hold the exit",
	},
}

-- keyboard, gamepad, touch
local Keys: { [string]: { string } } = {
	run = { "SHIFT", "L3", "RUN" },
	duck = { "C", "B", "DUCK" },
	use = { "E", "X", "the panel" },
	bag = { "TAB", "D-PAD LEFT", "BAG" },
	ping = { "G", "D-PAD UP", "PING" },
	bolt = { "B", "D-PAD DOWN", "BOLT" },
	aim = { "RIGHT MOUSE", "L2", "AIM" },
	fire = { "LEFT MOUSE", "R2", "FIRE" },
	reload = { "R", "R1", "RELOAD" },
	heal = { "1", "the button below", "the button below" },
	map = { "M", "D-PAD RIGHT", "the minimap" },
}

-- What he says in the depot, before and after the training run.
local Talks: { [string]: { pose: Pose, say: string, button: string } } = {
	Hello = {
		pose = "Talk",
		say = "New face! I'm Flare. Go in, grab loot, get out alive. That's the job. One short training run first, and you can't lose anything in it.",
		button = "START TRAINING",
	},
	Home = {
		pose = "Good",
		say = "You made it, and the loot is yours! Sell it to Magpie or store it in your stash. From now on it's real: die out there and you lose what you took with you.",
		button = "GOT IT",
	},
}

return table.freeze({
	Gate = 0, -- the training run counts as a gate of its own, next to the four of the depot
	Block = "Training", -- its id in Config/Blocks
	Map = "School", -- the map it takes place on
	Request = { rookie = true, items = {} :: { { uid: number, n: number } } }, -- nothing from the stash is at risk

	OwnerReplay = 1, -- the owner of the game plays it once more; one higher gives them another go

	HoldSeconds = 10, -- at the exit, instead of Extraction.HoldSeconds
	LowestHealth = 30, -- nobody dies in training
	HelloSeconds = 12, -- in the depot, until the training starts by itself
	ReadSeconds = 3, -- a step lasts at least this long, so that the bubble can be read
	DoneSeconds = 1.2, -- the tick is shown this long

	Talks = Talks,
	Steps = Steps,
	Keys = Keys,
})
