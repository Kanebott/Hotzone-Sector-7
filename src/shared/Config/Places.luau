--!strict
-- The place ids of the published game, both in the experience "Hotzone: Sector 7". Every group gets its own run
-- server. With a 0 here, and always in Studio, lobby and runs share one server that has one map at a time.
-- All places get the same build. Every place but Run is a lobby (server/Services/Role), so a start place with another
-- id works too; players return to the lobby place they left.
return table.freeze({
	Lobby = 85487525421283, -- "Lobby", for players who reach a run server without a ticket
	Run = 94742518065280, -- "Maps"
})
