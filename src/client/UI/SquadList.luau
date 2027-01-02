--!strict
-- The squad mates of this raid, each name beside the colour of their arrow. Between the status panel and the noise
-- meter, which makes room; the full map covers it.
local Players = game:GetService("Players")

local Components = require("./Components")
local HudPanel = require("./HudPanel")
local Theme = require("./Theme")
local Mates = require("../Controllers/Mates")
local State = require("../Controllers/State")

local ROW = 22

local SquadList = {}
SquadList.Top = 200 -- under the status panel, the microphone and the "No PvP" badge

-- How far down it pushes what stands below, in HUD units.
function SquadList.height(count: number): number
	return if count > 0 then count * ROW + 12 else 0
end

function SquadList.start()
	local root = Components.screen("HotzoneSquad", 2)
	local panel = Components.frame(root, UDim2.fromOffset(196, 0), UDim2.fromOffset(8, SquadList.Top))
	panel.Name = "SquadList"
	panel.Visible = false
	HudPanel.new(panel, 8, Theme.Muted)
	local rows: { { dot: Frame, name: TextLabel } } = {}

	State.changed("mates", function()
		local squad = State.squadmates()
		for index, mate in squad do
			local row = rows[index]
			if not row then
				local y = 4 + (index - 1) * ROW
				local dot = Components.box(panel, UDim2.fromOffset(12, 12), UDim2.fromOffset(10, y + 5), Theme.Text, 6)
				local name = Components.label(panel, "", UDim2.new(1, -38, 0, ROW), UDim2.fromOffset(30, y), 13)
				name.TextXAlignment = Enum.TextXAlignment.Left
				name.TextTruncate = Enum.TextTruncate.AtEnd
				row = { dot = dot, name = name }
				rows[index] = row
			end
			local player = Players:GetPlayerByUserId(mate.userId)
			row.dot.BackgroundColor3 = Mates.color(player)
			row.name.Text = Mates.name(player)
			row.dot.Visible, row.name.Visible = true, true
		end
		for index = #squad + 1, #rows do
			rows[index].dot.Visible, rows[index].name.Visible = false, false
		end
		panel.Size = UDim2.fromOffset(196, #squad * ROW + 8)
		panel.Visible = #squad > 0
	end)
end

return SquadList
