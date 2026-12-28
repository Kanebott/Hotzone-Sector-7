--!strict
-- Keyboard and gamepad bindings, plus the actions that the HUD's touch buttons share with them.
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Net = require(ReplicatedStorage.Shared.Net)
local Components = require("../UI/Components")
local Combat = require("./Combat")
local State = require("./State")

export type Windows = { toggleInventory: () -> (), back: () -> () }

local Input = {}

function Input.setSprint(sprint: boolean)
	sprint = sprint and State.run ~= nil
	if sprint ~= State.sprint then
		State.set("sprint", sprint)
		Net.event("SetSprint"):FireServer(sprint)
	end
end

function Input.ping()
	if State.run then
		Components.request("PingGeiger")
	end
end

function Input.throwBolt()
	if State.run then
		Components.request("ThrowBolt", workspace.CurrentCamera.CFrame.LookVector)
	end
end

function Input.start(windows: Windows)
	UserInputService.InputBegan:Connect(function(input, processed)
		if not State.run or UserInputService:GetFocusedTextBox() then
			return
		end
		local key = input.KeyCode
		-- With a GUI selection the D-pad moves it instead of triggering actions.
		local taken = processed
			or GuiService.SelectedObject ~= nil and input.UserInputType == Enum.UserInputType.Gamepad1
		-- Shift and Tab are also used by Roblox itself, so `taken` is ignored for them.
		if key == Enum.KeyCode.LeftShift then
			Input.setSprint(true)
		elseif key == Enum.KeyCode.ButtonB then
			windows.back()
		elseif key == Enum.KeyCode.ButtonL3 then
			Input.setSprint(not State.sprint)
		elseif key == Enum.KeyCode.Tab or not taken and (key == Enum.KeyCode.I or key == Enum.KeyCode.DPadLeft) then
			windows.toggleInventory()
		elseif not taken and (key == Enum.KeyCode.G or key == Enum.KeyCode.DPadUp) then
			Input.ping()
		elseif not taken and (key == Enum.KeyCode.B or key == Enum.KeyCode.DPadDown) then
			Input.throwBolt()
		elseif
			not processed and input.UserInputType == Enum.UserInputType.MouseButton1
			or not taken and key == Enum.KeyCode.ButtonR2
		then
			Combat.setTrigger(true)
		elseif not taken and (key == Enum.KeyCode.R or key == Enum.KeyCode.ButtonR1) then
			Combat.reload()
		elseif not taken and (key == Enum.KeyCode.Q or key == Enum.KeyCode.ButtonY) then
			Combat.nextWeapon()
		end
	end)
	UserInputService.InputEnded:Connect(function(input)
		if input.KeyCode == Enum.KeyCode.LeftShift then
			Input.setSprint(false)
		elseif input.UserInputType == Enum.UserInputType.MouseButton1 or input.KeyCode == Enum.KeyCode.ButtonR2 then
			Combat.setTrigger(false)
		end
	end)
	UserInputService.WindowFocusReleased:Connect(function()
		Input.setSprint(false)
		Combat.setTrigger(false)
	end)
	-- The server forgets sprinting when a run ends.
	State.changed("run", function(run)
		if not run then
			Combat.setTrigger(false)
		end
		if not run and State.sprint then
			State.set("sprint", false)
		end
	end)
end

return Input
