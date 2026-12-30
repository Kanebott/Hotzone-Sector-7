--!strict
-- Everybody wears the same survivor outfit (StarterPlayer.StarterCharacter, made by assets/source/character/export.py).
-- Its face shows what protects the player: goggles and a rag, or the mask they carry.
local StarterPlayer = game:GetService("StarterPlayer")

local BARE = "FaceRag"

local Outfit = {}

-- Before the first spawn. Without the outfit in the place file players keep their own avatar.
function Outfit.prepare(player: Player)
	if StarterPlayer:FindFirstChild("StarterCharacter") then
		player.CanLoadCharacterAppearance = false
	end
end

-- `mask` is an item id ("MaskT2") or nil.
function Outfit.face(character: Instance, mask: string?)
	local wanted = if mask then "Face" .. mask:sub(#"Mask" + 1) else BARE
	if not character:FindFirstChild(wanted) then
		wanted = BARE
	end
	for _, part in character:GetChildren() do
		if part:IsA("BasePart") and part.Name:match("^Face") then
			local clear = if part.Name == wanted then 0 else 1
			if part.Transparency ~= clear then
				part.Transparency = clear
			end
		end
	end
end

return Outfit
