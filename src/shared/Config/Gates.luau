--!strict
-- The four deployment gates of the lobby. A gate's number is the danger level of the maps behind it (Config/Blocks).
export type Gate = { name: string, icon: string, leaves: string, color: Color3 }

local List: { Gate } = {
	{ name = "Truck", icon = "🚚", leaves = "The truck leaves", color = Color3.fromRGB(222, 170, 48) },
	{ name = "Metro", icon = "🚇", leaves = "The metro leaves", color = Color3.fromRGB(70, 168, 160) },
	{ name = "Sewer Hatch", icon = "🕳️", leaves = "The hatch opens", color = Color3.fromRGB(96, 164, 76) },
	{ name = "Helicopter", icon = "🚁", leaves = "The helicopter leaves", color = Color3.fromRGB(206, 66, 48) },
}

return table.freeze({
	List = List,
	Countdown = 15, -- seconds from the first player at a gate until it leaves
	LeaveDistance = 4, -- studs outside the pad before a waiting player counts as gone
})
