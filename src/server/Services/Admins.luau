--!strict
-- Who may use the developer tools, by Roblox UserId (never by name: names can be changed and taken over).
-- Server only: the client never decides this.
local Admins: { [number]: string } = {
	[1288026033] = "apex_minecraft", -- Joseph
	[12214796014] = "Kanebott10", -- Kanebott
}

return table.freeze(Admins)
