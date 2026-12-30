--!strict
-- Weapon skins. To add one, add an entry here: it then shows in the shop, can fall out of crates and can be put on at
-- the arsenal table, with nothing else to change. A skin only changes looks. Give it one or more of:
--   paint    colours for the plain stand-in parts, by the colour they have ("metal", "dark", "wood", "accent")
--   texture  a TextureID for the uploaded weapon meshes
--   surface  true: ReplicatedStorage.Skins.<key> is a SurfaceAppearance that is copied onto every weapon mesh
--   apply    a function that changes the parts in any other way (Models/WeaponParts.Placed)
export type Skin = {
	name: string,
	rarity: "Common" | "Rare" | "Legendary",
	text: string,
	weapon: string?, -- the item id of the only gun it fits; nil: every weapon
	only: ("season" | "starter")?, -- not in crates and not sold
	paint: { metal: Color3?, dark: Color3?, wood: Color3?, accent: Color3? }?,
	texture: string?,
	surface: boolean?,
	apply: ((placed: { any }) -> ())?,
}

local Skins: { [string]: Skin } = {
	-- e.g. SkinWoodland = { name = "Woodland", rarity = "Common", text = "...", weapon = "AssaultRifle", texture = "rbxassetid://0" },
}

return table.freeze(Skins)
