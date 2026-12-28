--!strict
-- A stack of items. `uid` is unique inside one inventory; `dur` is durability (or filter seconds for masks).
-- `bound` marks free rookie gear: it can be used but never leaves the run, so it cannot be farmed.
export type Stack = { uid: number, id: string, n: number, dur: number?, bound: boolean? }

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
	radSickness: boolean,
	run: { id: string, items: { Stack } }?, -- gear taken into a run that has not ended yet
	daily: { lastClaimDay: number, streak: number },
	quests: { active: { any }, completed: { any } },
	receipts: { [string]: boolean },
	settings: { [string]: any },
	stats: { firstJoin: number, sessions: number, extractions: number, deaths: number },
	cooldowns: { lastDailyClaim: number, lastContractRefresh: number },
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
	radSickness: boolean,
	blueprints: { [string]: boolean },
	stats: { extractions: number, deaths: number },
}
export type RunView = {
	items: { Stack },
	weight: number,
	capacity: number,
	pouchUid: number?,
	bolts: number,
}
export type ExtractionView = { id: number, kind: string, position: Vector3, size: Vector3 }
export type MatchView = {
	status: "Ready" | "Active" | "Resetting", -- Ready: block loaded, the clock starts with the first deployment
	block: string,
	endsAt: number?, -- workspace:GetServerTimeNow() time
	canDeploy: boolean,
	alive: number,
	extractions: { ExtractionView },
}
export type Vitals = {
	rad: number,
	zone: "Green" | "Yellow" | "Red",
	heat: number, -- 0..1, drives the Geiger clicks
	needle: Vector3?, -- horizontal direction to the strongest source within range
	filter: number?, -- seconds left, nil without a mask
	extract: number?, -- seconds left on the extraction timer, nil outside a point
	pull: Vector3?, -- gravity anomaly, studs per second
}
export type PingZone = { cframe: CFrame, size: Vector3, level: "Green" | "Yellow" | "Red" }
export type ContainerView = { id: number, type: string, items: { Stack } }
export type ChannelView = { kind: "open" | "use", label: string, seconds: number }
export type AnomalyView = { id: number, type: string, position: Vector3, radius: number, seconds: number, triggered: boolean }
export type Debrief = {
	outcome: "Extracted" | "Died",
	cause: string?, -- Radiation | Anomaly | Fall | TimeUp | Left
	items: { Stack }, -- what reached the stash
	lostValue: number,
	lootValue: number,
	xp: number,
	levelUps: number,
	rad: number,
	seconds: number,
	sickness: boolean,
}

return nil
