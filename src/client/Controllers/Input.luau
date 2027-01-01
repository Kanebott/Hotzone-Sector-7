--!strict
-- Keyboard and gamepad bindings, plus the actions that the HUD's touch buttons share with them.
local GuiService = game:GetService("GuiService")
local UserInputService = game:GetService("UserInputService")

local Components = require("../UI/Components")
local Combat = require("./Combat")
local FirstPerson = require("./FirstPerson")
local Movement = require("./Movement")
local State = require("./State")
local Viewmodel = require("./Viewmodel")
local Voice = require("./Voice")

export type Windows = {
	toggleInventory: () -> (),
	toggleMap: () -> (),
	back: () -> (),
	quickItem: (slot: number) -> (),
}

local SLOTS: { [Enum.KeyCode]: number } = {
	[Enum.KeyCode.One] = 1,
	[Enum.KeyCode.Two] = 2,
	[Enum.KeyCode.Three] = 3,
	[Enum.KeyCode.Four] = 4,
}

local Input = {}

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
		if UserInputService:GetFocusedTextBox() then
			return
		end
		local key = input.KeyCode
		if key == Enum.KeyCode.V and not processed then
			FirstPerson.toggleMouse() -- in the depot too
			return
		elseif key == Enum.KeyCode.T and not processed then
			Voice.toggle() -- Q, the usual pick, already switches weapons and leans
			return
		elseif not State.run then
			-- Running works in the depot too.
			if key == Enum.KeyCode.LeftShift then
				Movement.sprint(true)
			elseif key == Enum.KeyCode.ButtonL3 then
				Movement.toggleSprint()
			end
			return
		end
		-- With a GUI selection the D-pad moves it instead of triggering actions.
		local taken = processed
			or GuiService.SelectedObject ~= nil and input.UserInputType == Enum.UserInputType.Gamepad1
		-- Shift, Control, Tab and I (camera zoom) are also used by Roblox itself, so `taken` is ignored for them.
		if key == Enum.KeyCode.LeftShift then
			Movement.sprint(true)
		elseif key == Enum.KeyCode.LeftControl then
			Movement.duck(true)
		elseif not taken and key == Enum.KeyCode.C then
			Movement.toggleDuck()
		elseif
			not processed and input.UserInputType == Enum.UserInputType.MouseButton2
			or not taken and key == Enum.KeyCode.ButtonL2
		then
			Movement.aim(true)
		elseif not taken and SLOTS[key] then
			windows.quickItem(SLOTS[key])
		elseif key == Enum.KeyCode.ButtonB then
			if Components.menuOpen() then
				windows.back()
			else
				Movement.toggleDuck()
			end
		elseif key == Enum.KeyCode.ButtonL3 then
			Movement.toggleSprint()
		elseif State.aim and not taken and (key == Enum.KeyCode.Z or key == Enum.KeyCode.ButtonR3) then
			FirstPerson.zoom(1, true)
		elseif key == Enum.KeyCode.Tab or key == Enum.KeyCode.I or not taken and key == Enum.KeyCode.DPadLeft then
			windows.toggleInventory()
		elseif not taken and (key == Enum.KeyCode.M or key == Enum.KeyCode.DPadRight) then
			windows.toggleMap()
		elseif not taken and key == Enum.KeyCode.F then
			Viewmodel.toggleTactical()
		elseif not taken and (key == Enum.KeyCode.G or key == Enum.KeyCode.DPadUp) then
			Input.ping()
		elseif not taken and (key == Enum.KeyCode.B or key == Enum.KeyCode.DPadDown) then
			Input.throwBolt()
		elseif
			not processed and not State.freeMouse and input.UserInputType == Enum.UserInputType.MouseButton1
			or not taken and key == Enum.KeyCode.ButtonR2
		then
			Combat.setTrigger(true)
		elseif not taken and (key == Enum.KeyCode.R or key == Enum.KeyCode.ButtonR1) then
			Combat.reload()
		-- While aiming, Q and E lean. E also opens things, so `taken` is ignored for it.
		elseif State.aim and (key == Enum.KeyCode.Q or key == Enum.KeyCode.E) then
			Movement.lean(if key == Enum.KeyCode.Q then -1 else 1, true)
		elseif not taken and (key == Enum.KeyCode.Q or key == Enum.KeyCode.ButtonY) then
			Combat.nextWeapon()
		end
	end)
	UserInputService.InputChanged:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.MouseWheel and State.aim and not Components.menuOpen() then
			FirstPerson.zoom(if input.Position.Z > 0 then 1 else -1)
		end
	end)
	UserInputService.InputEnded:Connect(function(input)
		if input.KeyCode == Enum.KeyCode.Q or input.KeyCode == Enum.KeyCode.E then
			Movement.lean(if input.KeyCode == Enum.KeyCode.Q then -1 else 1, false)
		elseif input.KeyCode == Enum.KeyCode.LeftShift then
			Movement.sprint(false)
		elseif input.KeyCode == Enum.KeyCode.LeftControl then
			Movement.duck(false)
		elseif input.UserInputType == Enum.UserInputType.MouseButton2 or input.KeyCode == Enum.KeyCode.ButtonL2 then
			Movement.aim(false)
		elseif input.UserInputType == Enum.UserInputType.MouseButton1 or input.KeyCode == Enum.KeyCode.ButtonR2 then
			Combat.setTrigger(false)
		end
	end)
	UserInputService.WindowFocusReleased:Connect(function()
		Movement.reset()
		Combat.setTrigger(false)
	end)
end

return Input
