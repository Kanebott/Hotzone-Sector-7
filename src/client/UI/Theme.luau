--!strict
-- Colours, fonts and icons: the dark military look, matching TacticalTheme.
local rgb = Color3.fromRGB

export type ButtonColor = { face: Color3, lip: Color3 }

local Theme = {
	Ink = rgb(6, 7, 7),
	PanelTop = rgb(27, 29, 28),
	PanelBottom = rgb(15, 16, 16),
	Well = rgb(11, 12, 12),
	Trim = rgb(90, 92, 89),
	Text = rgb(214, 212, 205),
	Muted = rgb(134, 134, 127),
	Green = rgb(118, 179, 94),
	Yellow = rgb(217, 144, 47),
	Red = rgb(200, 69, 63),

	Title = Enum.Font.RobotoCondensed,
	Bold = Enum.Font.RobotoCondensed,
	Body = Enum.Font.RobotoCondensed,

	Button = {
		green = { face = rgb(48, 78, 41), lip = rgb(24, 41, 22) },
		yellow = { face = rgb(122, 88, 34), lip = rgb(70, 50, 18) },
		red = { face = rgb(116, 41, 37), lip = rgb(60, 20, 19) },
		olive = { face = rgb(48, 50, 48), lip = rgb(24, 25, 24) },
		grey = { face = rgb(33, 34, 34), lip = rgb(19, 20, 20) },
	} :: { [string]: ButtonColor },

	Rarity = {
		Common = rgb(154, 156, 140),
		Uncommon = rgb(106, 182, 68),
		Rare = rgb(72, 150, 214),
		Legendary = rgb(245, 176, 40),
	} :: { [string]: Color3 },

	Zone = {
		Green = rgb(140, 214, 62),
		Yellow = rgb(245, 196, 40),
		Red = rgb(224, 66, 48),
	} :: { [string]: Color3 },
}

local CATEGORY_ICONS: { [string]: string } = {
	weapon = "🔫",
	armor = "🦺",
	headgear = "🥽",
	mask = "😷",
	backpack = "🎒",
	ammo = "📦",
	medicine = "🩹",
	radaway = "💊",
	filter = "🌀",
	tool = "🔧",
	valuable = "💍",
	blueprint = "📜",
	artifact = "💠",
	attachment = "🔩",
}

local ITEM_ICONS: { [string]: string } = {
	Knife = "🔪",
	ScrapMetal = "⚙️",
	Toolset = "🧰",
	RepairKit = "🛠️",
	Medkit = "⛑️",
	DoctorsKit = "⚕️",
	OldBanknotes = "💵",
	SilverWatch = "⌚",
	SealedDossier = "📁",
}

function Theme.icon(id: string, category: string): string
	return ITEM_ICONS[id] or CATEGORY_ICONS[category] or "❔"
end

return table.freeze(Theme)
