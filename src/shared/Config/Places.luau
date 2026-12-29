--!strict
-- The place ids of the published game. While Run is 0, lobby and runs share one server and only the gate of the
-- loaded map is open. With both ids set, every group gets its own run server and all four gates are open.
-- Both places get the same build; a server knows its job from its place id (server/Services/Role).
return table.freeze({
	Lobby = 0, -- the start place
	Run = 0, -- a second place in the same experience
})
