--!strict
-- The second page of the quests tab: today's daily quests on the left, the one-time contracts on the right.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Items = require(Shared.Config.Items)
local Quests = require(Shared.Logic.Quests)
local Net = require(Shared.Net)
local Types = require(Shared.Types)
local State = require("../../Controllers/State")
local Components = require("../Components")
local Theme = require("../TacticalTheme")
local Kit = require("./Kit")

local COLORS: { [string]: Color3 } = {
	Easy = Theme.Green,
	Medium = Theme.Hazard,
	Hard = Theme.Orange,
	Elite = Theme.Red,
}

local Page = {}

-- Quests are passed as `any`: the analyser sees two copies of their type through the two ways of requiring it.

local function progressBar(card: Frame, x: number, y: number, w: number, value: number, target: number)
	Kit.rect(card, x, y + 7, w, 8, Theme.Line)
	Kit.rect(card, x, y + 7, math.floor(w * value / target), 8, if value >= target then Theme.Green else Theme.Text)
	Kit.text(card, x + w + 12, y, `{Kit.money(value)} / {Kit.money(target)}`, 19, Theme.Muted)
end

-- The pictures of the reward with what it is, side by side.
local function reward(card: Frame, x: number, y: number, quest: any)
	if quest.rubles then
		Kit.picture(card, x, y, 56, 40, "OldBanknotes")
		Kit.text(card, x + 66, y + 7, `{Kit.money(quest.rubles)} ₽`, 25, Theme.Green)
		return
	end
	-- One line: the first item is pictured, ammunition that comes with it is counted in rounds.
	local parts = {}
	local items = (quest.items or {}) :: { { id: string, n: number } }
	for _, item in items do
		if Items[item.id].category == "ammo" then
			table.insert(parts, `{item.n} rounds`)
		else
			table.insert(parts, if item.n > 1 then `{item.n} × {Items[item.id].name}` else Items[item.id].name)
		end
	end
	Kit.picture(card, x, y, 72, 36, items[1].id)
	local text = table.concat(parts, " + ")
	local label = Kit.text(card, x + 82, y + 8, text, if #text > 26 then 17 else 19)
	label.Size = UDim2.fromOffset(290, 24)
end

local function claimButton(card: Frame, x: number, y: number, w: number, quest: any, entry: Types.QuestEntry)
	local done = entry.progress >= quest.target
	local inRun = State.run ~= nil
	if not done then
		return -- the bar says how far it is
	end
	local text = if entry.claimed then "CLAIMED" elseif inRun then "IN DEPOT" else "CLAIM"
	local ready = done and not entry.claimed and not inRun
	local button = Kit.button(card, `Claim_{quest.id}`, x, y, w, 40, text, if ready then "green" else "plain", function()
		Components.request("ClaimQuest", quest.id)
	end)
	button.setEnabled(ready)
	button.face.TextSize = if #text > 5 then 18 else 22
end

local function card(parent: Instance, name: string, x: number, y: number, w: number, h: number, quest: any, entry: Types.QuestEntry): Frame
	local ready = entry.progress >= quest.target and not entry.claimed
	local frame = Kit.rect(parent, x, y, w, h, if ready then Theme.GreenBg else Theme.Slot, if ready then Theme.Green else Theme.Line)
	frame.Name = name
	Kit.rect(frame, 0, 0, 6, h, COLORS[quest.difficulty])
	Kit.text(frame, 20, 8, quest.title, 25, if entry.claimed then Theme.Muted else Theme.Text)
	Kit.text(frame, w - 14, 11, string.upper(quest.difficulty), 18, COLORS[quest.difficulty], "Right", 90).Size = UDim2.fromOffset(90, 24)
	return frame
end

function Page.draw(canvas: Instance): () -> ()
	local left = Kit.panel(canvas, 35, 91, 500, 824, "DAILY QUESTS")
	local right = Kit.panel(canvas, 553, 91, 1085, 824, "CONTRACTS")
	local profile = State.profile
	if not profile then
		return function() end
	end
	local view = profile.quests

	local timer = Kit.text(left, 484, 10, "", 20, Theme.Muted, "Right", 220)
	timer.Name = "Resets"
	timer.Size = UDim2.fromOffset(220, 26)
	for index, entry in view.daily do
		local quest = Quests.find(entry.id)
		if quest then
			local frame = card(left, `Daily{index}`, 12, 54 + (index - 1) * 212, 476, 200, quest, entry)
			Kit.text(frame, 20, 44, Quests.text(quest), 21, Theme.Muted, "Left", 440).Size = UDim2.fromOffset(440, 30)
			progressBar(frame, 20, 80, 330, entry.progress, quest.target)
			reward(frame, 20, 122, quest)
			claimButton(frame, 306, 148, 156, quest, entry)
		end
	end
	Kit.text(
		left,
		20,
		700,
		"Extractions count if you searched 3 containers on the way. Loot counts if you found it yourself in the block.",
		19,
		Theme.Muted,
		"Left",
		460
	)

	local done = 0
	for index, entry in view.contracts do
		local quest = Quests.find(entry.id)
		if quest then
			done += if entry.claimed then 1 else 0
			local column, row = (index - 1) % 2, (index - 1) // 2
			local frame = card(right, `Contract{index}`, 12 + column * 536, 54 + row * 127, 525, 119, quest, entry)
			Kit.text(frame, 20, 37, Quests.text(quest), 18, Theme.Muted, "Left", 360).Size = UDim2.fromOffset(360, 22)
			progressBar(frame, 20, 55, 280, entry.progress, quest.target)
			reward(frame, 20, 77, quest)
			claimButton(frame, 400, 71, 112, quest, entry)
		end
	end
	Kit.text(right, 1067, 10, `{done} / {#view.contracts} claimed`, 20, Theme.Muted, "Right", 220).Size = UDim2.fromOffset(220, 26)

	local asked = false
	local function update()
		local seconds = view.resetsAt - os.time()
		if seconds > 0 then
			timer.Text = `new in {seconds // 3600} h {seconds % 3600 // 60} min`
		else
			timer.Text = "new quests are in"
			if not asked then
				asked = true
				Net.event("ClientReady"):FireServer() -- asks for the new day's list
			end
		end
	end
	update()
	return update
end

return Page
