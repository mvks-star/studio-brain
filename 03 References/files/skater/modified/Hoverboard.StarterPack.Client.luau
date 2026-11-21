local UserInputService = game:GetService("UserInputService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")

local Hoverboard = ReplicatedStorage:WaitForChild("Hoverboard")
local Toggle = Hoverboard:WaitForChild("Toggle")

local Player = Players.LocalPlayer
local PlayerGui = Player:WaitForChild("PlayerGui")
local ScreenGui = PlayerGui:WaitForChild("HoverboardGui") :: ScreenGui
local Button = ScreenGui.Left.Tools.Hoverboard :: TextButton

local Cooldown = .1
local Debounce = false

local function Attempt()
	
	if Debounce then
		return
	end

	Debounce = true
	Toggle:FireServer()

	task.delay(Cooldown, function()
		Debounce = false
	end)
	
end

UserInputService.InputBegan:Connect(function(
	Input: InputObject,
	GameProcessed: boolean
)
	if GameProcessed then
		return
	end

	if Input.KeyCode == Enum.KeyCode.Q then
		Attempt()
	end
	
end)

Button.Activated:Connect(function()
	Attempt()
end)