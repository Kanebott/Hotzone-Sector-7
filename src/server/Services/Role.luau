--!strict
-- What this server does. "Combined": lobby and one run at a time (no place ids yet, and always in Studio).
-- "Lobby": only the depot. "Run": one single run, players arrive by teleport.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Places = require(ReplicatedStorage.Shared.Config.Places)

export type Role = "Combined" | "Lobby" | "Run"

-- A private server is a friend group's own: lobby and run stay together on it.
return (
	if Places.Run == 0 or Places.Lobby == 0 or RunService:IsStudio() or game.PrivateServerOwnerId ~= 0
		then "Combined"
		elseif game.PlaceId == Places.Run then "Run"
		else "Lobby"
) :: Role
