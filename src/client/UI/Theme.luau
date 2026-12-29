--!strict
-- Colours, fonts and icons: a weathered 1986 look, dark olive panels with hazard-yellow trim.
local rgb = Color3.fromRGB

export type ButtonColor = { face: Color3, lip: Color3 }

local Theme = {
	Ink = rgb(12, 13, 9),
	PanelTop = rgb(52, 55, 40),
	PanelBottom = rgb(27, 29, 21),
	Well = rgb(19, 21, 15),
	Trim = rgb(214, 160, 36),
	Text = rgb(233, 228, 208),
	Muted = rgb(160, 160, 135),
	Green = rgb(140, 214, 62),
	Yellow = rgb(245, 196, 40),
	Red = rgb(224, 66, 48),

	Title = Enum.Font.FredokaOne,
	Bold = Enum.Font.GothamBlack,
	Body = Enum.Font.GothamBold,

	Button = {
		green = { face = rgb(96, 148, 48), lip = rgb(55, 90, 26) },
		yellow = { face = rgb(214, 160, 36), lip = rgb(138, 96, 14) },
		red = { face = rgb(182, 60, 44), lip = rgb(112, 32, 24) },
		olive = { face = rgb(98, 102, 74), lip = rgb(58, 61, 43) },
		grey = { face = rgb(70, 71, 64), lip = rgb(42, 43, 38) },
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
