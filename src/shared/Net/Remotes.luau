--!strict
-- `args` are checked by Logic/Guard before a handler sees them. A RemoteFunction answers (ok: boolean, code: string?).
export type Remote = {
	class: "RemoteEvent" | "UnreliableRemoteEvent" | "RemoteFunction",
	args: { string }?, -- only client -> server
	limit: { calls: number, per: number }?,
}

local Remotes: { [string]: Remote } = {
	-- client -> server
	ClientReady = { class = "RemoteEvent", args = {}, limit = { calls = 2, per = 10 } }, -- asks for a full sync
	JoinGate = { class = "RemoteFunction", args = { "int", "loadout" }, limit = { calls = 2, per = 1 } }, -- gate number
	LeaveGate = { class = "RemoteEvent", args = {}, limit = { calls = 4, per = 1 } },
	ReturnToLobby = { class = "RemoteEvent", args = {}, limit = { calls = 1, per = 2 } }, -- after a run on a run server
	InviteSquad = { class = "RemoteFunction", args = { "userid" }, limit = { calls = 3, per = 5 } }, -- UserId
	AnswerSquad = { class = "RemoteFunction", args = { "boolean" }, limit = { calls = 2, per = 1 } },
	LeaveSquad = { class = "RemoteFunction", args = {}, limit = { calls = 2, per = 1 } },
	SellItems = { class = "RemoteFunction", args = { "tray" }, limit = { calls = 4, per = 1 } }, -- what lies on the tray, all or nothing
	ClaimQuest = { class = "RemoteFunction", args = { "quest" }, limit = { calls = 4, per = 1 } }, -- quest id
	BuyItems = { class = "RemoteFunction", args = { "order" }, limit = { calls = 8, per = 1 } }, -- everything on the list, all or nothing
	SetLoadout = { class = "RemoteFunction", args = { "int", "boolean" }, limit = { calls = 8, per = 1 } }, -- stash uid, packed or not
	FitPart = { class = "RemoteFunction", args = { "int", "int" }, limit = { calls = 5, per = 1 } }, -- gun uid, attachment uid
	RemovePart = { class = "RemoteFunction", args = { "int", "slot" }, limit = { calls = 5, per = 1 } }, -- gun uid, slot or "All"
	CraftPart = { class = "RemoteFunction", args = { "part" }, limit = { calls = 5, per = 1 } },
	ClaimParts = { class = "RemoteFunction", args = {}, limit = { calls = 3, per = 1 } }, -- everything that is finished
	RepairGun = { class = "RemoteFunction", args = { "int", "int" }, limit = { calls = 3, per = 1 } }, -- repair kit uid, gun uid (0 = most worn)
	TreatSickness = { class = "RemoteFunction", args = {}, limit = { calls = 1, per = 1 } }, -- uses a Doctor's Kit from the stash
	TakeLoot = { class = "RemoteFunction", args = { "int", "int" }, limit = { calls = 8, per = 1 } }, -- container id, stack uid (0 = all)
	DropItem = { class = "RemoteFunction", args = { "int" }, limit = { calls = 5, per = 1 } }, -- uid
	DropLoot = { class = "RemoteFunction", args = { "int", "int" }, limit = { calls = 5, per = 1 } }, -- container id, stack uid: onto the ground
	DiscardStash = { class = "RemoteFunction", args = { "int" }, limit = { calls = 3, per = 1 } }, -- stash uid, gone for good
	QuickFit = { class = "RemoteFunction", args = { "int" }, limit = { calls = 4, per = 1 } }, -- attachment uid, onto the gun in hand
	SplitStack = { class = "RemoteFunction", args = { "int", "int" }, limit = { calls = 5, per = 1 } }, -- uid in the run, how many go to a new stack
	SplitStash = { class = "RemoteFunction", args = { "int", "int" }, limit = { calls = 5, per = 1 } }, -- the same for a stash uid, in the depot
	SplitItem = { class = "RemoteFunction", args = { "int", "int" }, limit = { calls = 5, per = 1 } }, -- uid, how many to drop
	SetPouch = { class = "RemoteFunction", args = { "int" }, limit = { calls = 3, per = 1 } }, -- uid (0 = empty)
	UseConsumable = { class = "RemoteFunction", args = { "int" }, limit = { calls = 2, per = 1 } }, -- uid
	PingGeiger = { class = "RemoteFunction", args = {}, limit = { calls = 5, per = 1 } },
	ThrowBolt = { class = "RemoteFunction", args = { "vector3" }, limit = { calls = 2, per = 1 } }, -- aim direction
	EquipWeapon = { class = "RemoteFunction", args = { "int" }, limit = { calls = 4, per = 1 } }, -- uid
	Reload = { class = "RemoteFunction", args = {}, limit = { calls = 3, per = 1 } },
	Attack = { class = "RemoteEvent", args = { "vector3" }, limit = { calls = 16, per = 1 } }, -- world point aimed at
	SetAim = { class = "RemoteEvent", args = { "boolean" }, limit = { calls = 8, per = 1 } },
	SetLean = { class = "RemoteEvent", args = { "int" }, limit = { calls = 8, per = 1 } }, -- 0 upright, 1 left, 2 right
	SetTactical = { class = "RemoteEvent", args = { "boolean" }, limit = { calls = 8, per = 1 } }, -- torch or laser on
	SetCrouch = { class = "RemoteEvent", args = { "boolean" }, limit = { calls = 8, per = 1 } },
	SetSprint = { class = "RemoteEvent", args = { "boolean" }, limit = { calls = 8, per = 1 } },

	ClaimEvent = { class = "RemoteFunction", args = {}, limit = { calls = 2, per = 1 } }, -- today's reward of the event
	SkipCutscene = { class = "RemoteEvent", args = {}, limit = { calls = 4, per = 1 } }, -- a vote; all who travel together must
	StartTraining = { class = "RemoteEvent", args = {}, limit = { calls = 2, per = 1 } }, -- in the depot, before the first real run
	GuideStep = { class = "RemoteEvent", args = { "int" }, limit = { calls = 4, per = 1 } }, -- tutorial step whose window is open

	TradeOffer = { class = "RemoteFunction", args = { "int", "boolean" }, limit = { calls = 8, per = 1 } }, -- own stash uid, on the table or off
	TradeAccept = { class = "RemoteFunction", args = { "boolean", "int" }, limit = { calls = 4, per = 1 } }, -- yes or no, offer version seen
	TradeLeave = { class = "RemoteEvent", args = {}, limit = { calls = 4, per = 1 } },

	ShopBuy = { class = "RemoteFunction", args = { "key" }, limit = { calls = 3, per = 2 } }, -- product key, or "pass:<key>"
	BuyCosmetic = { class = "RemoteFunction", args = { "key" }, limit = { calls = 4, per = 1 } },
	EquipCosmetic = { class = "RemoteFunction", args = { "key", "key" }, limit = { calls = 6, per = 1 } }, -- slot, cosmetic ("" = none)
	ArmInsurance = { class = "RemoteFunction", args = { "boolean" }, limit = { calls = 4, per = 1 } },
	ClaimSeason = { class = "RemoteFunction", args = { "int", "boolean" }, limit = { calls = 5, per = 1 } }, -- tier, premium track
	PlayEmote = { class = "RemoteFunction", args = { "key" }, limit = { calls = 2, per = 1 } },

	-- where the laser sight on the gun in hand points (below -9000 = it is off), 10x per second
	LaserAim = { class = "UnreliableRemoteEvent", args = { "vector3" }, limit = { calls = 15, per = 1 } },

	-- developer tools; the server refuses everybody who is not in Services/Admins
	Admin = { class = "RemoteFunction", args = { "key", "userid", "key", "vector3", "int" }, limit = { calls = 10, per = 1 } }, -- action, UserId, value, point, count

	-- server -> client (payload types in Types.luau)
	AdminNote = { class = "RemoteEvent" }, -- string: what a developer tool did
	TradeSync = { class = "RemoteEvent" }, -- TradeView, or { closed: string }
	ProfileSync = { class = "RemoteEvent" }, -- ProfileView
	MatchSync = { class = "RemoteEvent" }, -- MatchView
	GateSync = { class = "RemoteEvent" }, -- { GateView }, by gate number
	CrateOpened = { class = "RemoteEvent" }, -- CrateView
	CrateResult = { class = "RemoteEvent" }, -- { crate, key, rubles }: what a bought crate held; rubles for a duplicate
	ExtractFx = { class = "RemoteEvent" }, -- { effect: string, position: Vector3 }
	EventClaimed = { class = "RemoteEvent" }, -- EventClaim, to everybody: the machine reacts
	StashOpened = { class = "RemoteEvent" }, -- BasePart: where the lid is heard
	SquadInvite = { class = "RemoteEvent" }, -- { name: string, seconds: number }
	Notice = { class = "RemoteEvent" }, -- an error code, shown like a refused request
	Travel = { class = "RemoteEvent" }, -- string? (where to; nil = the journey was called off)
	RunSync = { class = "RemoteEvent" }, -- RunView? (nil = not in a run)
	VitalsSync = { class = "UnreliableRemoteEvent" }, -- Vitals, 4x per second
	StealthSync = { class = "UnreliableRemoteEvent" }, -- Stealth, 4x per second and at every rush
	ChannelSync = { class = "RemoteEvent" }, -- ChannelView? (nil = finished or interrupted)
	ContainerSync = { class = "RemoteEvent" }, -- ContainerView? (nil = close the loot window)
	GeigerPing = { class = "RemoteEvent" }, -- { PingZone }
	AnomalySync = { class = "RemoteEvent" }, -- AnomalyView
	MagazineSync = { class = "RemoteEvent" }, -- MagazineView, after every attack instead of a full RunSync
	ShotFx = { class = "UnreliableRemoteEvent" }, -- Shot
	Struck = { class = "RemoteEvent" }, -- { id, type, move }: a mutant has just hit this player
	HitFx = { class = "RemoteEvent" }, -- HitView: somebody in the raid was hit, for the blood
	MutantSync = { class = "UnreliableRemoteEvent" }, -- buffer, see MutantCodec, 10x per second
	MateSync = { class = "UnreliableRemoteEvent" }, -- { MateView }, squad mates in the raid, 4x per second
	DoorMove = { class = "RemoteEvent" }, -- DoorView
	GuideSync = { class = "RemoteEvent" }, -- GuideView? (nil = the guide says nothing)
	ExtractionAlarm = { class = "RemoteEvent" }, -- number: id of the exit somebody else is leaving through
	RunEnded = { class = "RemoteEvent" }, -- Debrief
	HaulSync = { class = "RemoteEvent" }, -- { Stack }, once in the depot after an extraction
	Cutscene = { class = "RemoteEvent" }, -- CutsceneOrder (server to client only)
}

return table.freeze(Remotes)
