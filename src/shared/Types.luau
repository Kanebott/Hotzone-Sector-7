--!strict
-- A stack of items. `uid` is unique inside one inventory; `dur` is durability (or filter seconds for masks).
-- `bound` marks free rookie gear: it can be used but never leaves the run, so it cannot be farmed.
-- `mods` are the attachments on a weapon, by slot. Never change that table in place, copies of a stack may share it.
export type Stack = { uid: number, id: string, n: number, dur: number?, bound: boolean?, mods: { [string]: string }?, packed: { [string]: string }? }
-- An attachment in the works. `doneAt` is Unix time; they are made one after the other.
export type CraftJob = { id: string, doneAt: number }

export type ShopState = {
	owned: { [string]: boolean }, -- looks
	charms: { [string]: string }, -- by weapon id
	skins: { [string]: string }, -- by weapon id
	outfit: string,
	effect: string,
	passes: { [string]: boolean },
	policies: number, -- gear insurance
	armed: boolean,
	insuredDay: number,
	insuredToday: number,
	starter: boolean,
	packed: { [string]: string }?, -- set on loadout gear during a raid: the attachments it came in with
}
export type SeasonState = {
	id: string,
	points: number,
	premium: boolean,
	claimed: { [string]: boolean },
	day: number,
	week: number,
	progress: { [string]: number },
}
-- Saved quest progress (Logic/Quests): today's daily quests and the one-time contracts.
export type QuestState = {
	day: number,
	daily: { [string]: number },
	dailyClaimed: { [string]: boolean },
	progress: { [string]: number },
	claimed: { [string]: boolean },
}
export type QuestEntry = { id: string, progress: number, claimed: boolean }
export type QuestView = { daily: { QuestEntry }, contracts: { QuestEntry }, resetsAt: number }
-- How far somebody is in the event `id`: rewards claimed, and the day of the event of the last claim.
export type EventProgress = { id: string, claimed: number, lastDay: number }

export type ProfileData = {
	version: number,
	currencies: { rubles: number, artifactDust: number },
	inventory: { weapons: { Stack }, armor: { Stack }, consumables: { Stack }, artifacts: { Stack }, misc: { Stack } },
	nextUid: number,
	progression: {
		level: number,
		xp: number,
		blueprints: { [string]: boolean },
		securePouchSlots: number,
		stashTabs: number,
		hideoutLevel: number,
	},
	loadout: { number }, -- uids in the stash that are packed for the next run
	crafting: { CraftJob },
	radSickness: boolean,
	run: { id: string, items: { Stack }, insured: number? }?, -- gear taken into a run that has not ended yet
	shop: ShopState,
	season: SeasonState,
	haul: { Stack }?, -- what the last extraction brought out, until the depot has shown it
	daily: { lastClaimAt: number, streak: number },
	quests: QuestState,
	receipts: { [string]: boolean },
	settings: { [string]: any },
	tutorial: number, -- 0: training still ahead, 1: just done, 2: done and told what comes next
	tutorialReplay: number?, -- the last Tutorial.OwnerReplay this account has had; only the owner of the game gets one
	stats: { firstJoin: number, sessions: number, extractions: number, deaths: number },
	cooldowns: { lastDailyClaim: number, lastContractRefresh: number },
	event: EventProgress,
}

-- S->C payloads ------------------------------------------------------------------------------------------

export type ProfileView = {
	rubles: number,
	level: number,
	xp: number,
	xpNeeded: number,
	stash: { Stack },
	stashSlots: number,
	capacityKg: number, -- without a backpack
	pouch: boolean, -- secure pouch unlocked
	shop: ShopState,
	season: SeasonState,
	crates: boolean, -- false where Roblox restricts paid random items
	radSickness: boolean,
	blueprints: { [string]: boolean },
	stats: { extractions: number, deaths: number },
	loadout: { number }, -- stash uids that are packed for the next run
	crafting: { CraftJob },
	craftSlots: number, -- places of the crafting queue that can be used
	time: number, -- Unix time of the server when this was sent
	crateAt: number, -- Unix time at which the Relief Crate opens again, 0 = now
	quests: QuestView,
	event: EventProgress,
}
export type GateInfo = {
	status: "Open" | "Closed" | "Resetting" | "Late", -- Late: the run behind it is nearly over
	block: string?, -- nil: it is decided on departure
	inside: number,
	endsAt: number?, -- workspace:GetServerTimeNow() time, nil: a new run
}
export type GateView = { info: GateInfo, waiting: { number }, startsAt: number? } -- waiting: UserIds
export type CrateView = { userId: number, name: string, items: { { id: string, n: number } } }
-- Somebody took a reward from the event's machine. `number` is which of the rewards it was.
export type EventClaim = { userId: number, name: string, number: number, items: { { id: string, n: number } }, rubles: number }
export type RunView = {
	items: { Stack },
	weight: number,
	capacity: number,
	pouch: { number }, -- uids in the secure pouch
	bolts: number,
	weapon: number?, -- uid of the weapon in hand
	magazine: number, -- rounds in it
	ammo: number, -- rounds in the bag
}
export type ExtractionView = { id: number, kind: string, position: Vector3, size: Vector3 }
-- The same exit as signs show it: position is the door to it while the player is on another level, rise the height to the exit itself.
export type ExitSign = { id: number, kind: string, position: Vector3, rise: number }
-- A named place of the block and its radiation in this run.
export type MapArea = { name: string, cframe: CFrame, size: Vector3, level: "Green" | "Yellow" | "Red" }
-- area: index into areas. radius: studs that hold its containers. odds: percent per item, Common to Legendary.
export type MapLoot = { name: string, position: Vector3, count: number, area: number?, radius: number, odds: { number } }
export type MapDanger = { position: Vector3, level: "Yellow" | "Red" }
export type MapIntel = { areas: { MapArea }, loot: { MapLoot }, danger: { MapDanger } }
export type MatchView = {
	status: "Ready" | "Active" | "Resetting", -- Ready: block loaded, the clock starts with the first deployment
	block: string,
	endsAt: number?, -- workspace:GetServerTimeNow() time
	canDeploy: boolean,
	alive: number,
	extractions: { ExtractionView },
	entrances: { Vector3 }?, -- doors between the street and what lies under it
	intel: MapIntel?,
}
export type MateView = { userId: number, position: Vector3, look: Vector3 }
export type Vitals = {
	rad: number,
	zone: "Green" | "Yellow" | "Red",
	heat: number, -- 0..1, how near and strong the radiation around is
	needle: Vector3?, -- horizontal direction to the strongest source within range
	filter: number?, -- seconds left, nil without a mask
	extract: number?, -- seconds left on the extraction timer, nil outside a point
	pull: Vector3?, -- gravity anomaly, studs per second
	stunned: boolean,
	safe: boolean, -- other players cannot hurt you right now (just spawned, or at an extraction point)
}
export type PingZone = { cframe: CFrame, size: Vector3, level: "Green" | "Yellow" | "Red" }
export type HitView = { userId: number, point: Vector3, direction: Vector3, damage: number }
export type ContainerView = { id: number, type: string, items: { Stack } }
export type ChannelView = { kind: "open" | "use" | "reload", label: string, seconds: number, quiet: boolean? }
export type Stealth = {
	noise: number, -- metres from which the player can be heard right now
	alert: number, -- 0..1, monsters rush the player when it is full
	rush: boolean, -- monsters were just drawn to the player
}
export type AnomalyView = { id: number, type: string, position: Vector3, radius: number, seconds: number, triggered: boolean }
export type MagazineView = { weapon: number, magazine: number, dur: number }
export type DoorView = { model: Model?, open: boolean, swing: number, seconds: number, quiet: boolean } -- no model: not streamed in
-- One attack, for every client to draw. `to` has one point per pellet.
export type Shot = {
	shooter: number, -- UserId
	weapon: string,
	noise: number?, -- metres, if attachments change it
	muzzle: string?, -- the part on its muzzle
	to: { Vector3 },
	hits: { "flesh" | "wall" | "none" },
	jam: boolean?,
}
export type Debrief = {
	outcome: "Extracted" | "Died",
	cause: string?, -- Radiation | Anomaly | Fall | TimeUp | Left | Stalker | a mutant id
	items: { Stack }, -- what reached the stash
	lostValue: number,
	lootValue: number,
	xp: number, -- really added, the friends' bonus included
	friends: number?, -- friends who count for the bonus
	levelUps: number,
	rad: number,
	kills: number, -- mutants
	seconds: number,
	sickness: boolean,
	insured: string?, -- item id of the gun that insurance brought back
}

-- What the guide of the tutorial says: a step of Config/Tutorial during the training run, or one of the two talks in the depot.
export type GuideTarget = { position: Vector3, enemy: boolean }
export type GuideView = {
	step: number?,
	count: number?, -- parts of the task that are done
	done: boolean?,
	target: GuideTarget?,
	lobby: ("Hello" | "Home")?,
	seconds: number?, -- until the training starts by itself
}

-- What one side of a trading booth sees. `partner` is nil while the other side is empty.
export type TradeView = {
	booth: number,
	version: number,
	partner: string?,
	mine: { Stack },
	theirs: { Stack },
	accepted: boolean,
	partnerAccepted: boolean,
	settledAt: number, -- server time from which the offers can be accepted
	dealAt: number?, -- server time of the swap, once both accepted
}

-- Which cutscene to play (Config/Cutscenes).
-- Somebody on a ride (Config/Travel): who they are and what they carry.
export type TravelMember = { id: number, name: string, gun: string? }
export type CutsceneOrder = {
	kind: "Leave" | "Map" | "Return" | "Skip" | "Votes", -- "Skip": all voted; "Votes": how many have
	gate: number?,
	block: string?, -- the map; for "Leave" and "Return" it picks the ride
	died: boolean?,
	party: { TravelMember }?, -- "Leave": everybody who departs together
	votes: number?,
	needed: number?,
}

return nil
