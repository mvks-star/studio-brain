---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/StarterPlayerScripts/Kit/Modules/Social.luau"
lines: 166
---
> Код из `rstudio-skills/roblox-starter-kit/kit/StarterPlayerScripts/Kit/Modules/Social.luau` (2026-12-06, 62ff3a5, 166 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local GroupService = game:GetService("GroupService")
local SocialService = game:GetService("SocialService")
local ExperienceNotificationService = game:GetService("ExperienceNotificationService")

local Kit = ReplicatedStorage:WaitForChild("Kit")
local SocialConfig = require(Kit:WaitForChild("SocialConfig"))
local Format = require(Kit:WaitForChild("Format"))
local RemoteBank = require(Kit:WaitForChild("RemoteBank"))
local Hud = require(script.Parent:WaitForChild("Hud"))

local player = Players.LocalPlayer
local Actions = SocialConfig.Actions

local Social = {}

local busy = false
local changed = Instance.new("BindableEvent")
Social.Changed = changed.Event -- fires with the new state table

local function report(result)
	if type(result) == "table" and result.Message and result.Message ~= "" then
		Hud:Notify(result.Message, if result.Success then Color3.fromRGB(120, 255, 120) else Color3.fromRGB(255, 110, 110))
	end
end

function Social:GetState()
	local ok, result = pcall(RemoteBank.Social.InvokeServer, RemoteBank.Social, "State")
	return if ok then result else nil
end

function Social:Refresh()
	local state = self:GetState()
	if state then
		changed:Fire(state)
	end
	return state
end

local function claim(actionId: string)
	local ok, result = pcall(RemoteBank.Social.InvokeServer, RemoteBank.Social, "Claim", actionId)
	report(if ok then result else { Success = false, Message = "Try again later." })
	Social:Refresh()
end

local prompts = {}

function prompts.Group()
	if not player:GetAttribute("InGroup") then
		pcall(GroupService.PromptJoinAsync, GroupService, Actions.Group.GroupId)
	end
	claim("Group")
end

function prompts.Notifications()
	local ok, canPrompt = pcall(ExperienceNotificationService.CanPromptOptInAsync, ExperienceNotificationService)
	if ok and canPrompt then
		ExperienceNotificationService:PromptOptIn()
		ExperienceNotificationService.OptInPromptClosed:Wait()
		local stillCan = select(2, pcall(ExperienceNotificationService.CanPromptOptInAsync, ExperienceNotificationService))
		if stillCan then
			report({ Success = false, Message = "Turn notifications on to get the reward!" })
			return
		end
	end
	claim("Notifications")
end

function prompts.Event()
	local ok, status = pcall(SocialService.PromptRsvpToEventAsync, SocialService, Actions.Event.EventId)
	if ok and status == Enum.RsvpStatus.Going then
		claim("Event")
	end
end

function prompts.Invite()
	local ok, canSend = pcall(SocialService.CanSendGameInviteAsync, SocialService, player)
	if not ok or not canSend then
		report({ Success = false, Message = "Invites are not available." })
		return
	end
	local options = Instance.new("ExperienceInviteOptions")
	options.PromptMessage = Actions.Invite.Message or ""
	SocialService:PromptGameInvite(player, options)
end

function Social:Prompt(actionId: string)
	local info = Actions[actionId]
	if busy or not info or not info.Enabled or not prompts[actionId] then
		return
	end
	busy = true
	local ok, err = pcall(prompts[actionId])
	busy = false
	if not ok then
		warn("[Social] " .. actionId .. ": " .. tostring(err))
	end
end

local function rewardText(info)
	return Format.Reward(info.Reward or info.RewardPerFriend or {})
end

local function findWindow(): GuiObject?
	for _, child in player:WaitForChild("PlayerGui"):GetDescendants() do
		if child.Name == SocialConfig.Window and child:IsA("GuiObject") and not child:IsA("GuiButton") then
			return child
		end
	end
	return nil
end

local function bindWindow()
	if not SocialConfig.Window then
		return
	end
	local frame = findWindow()
	local started = os.clock()
	while not frame and os.clock() - started < 15 do
		task.wait(0.5)
		frame = findWindow()
	end
	if not frame then
		return
	end
	for _, entry in SocialConfig.Sorted() do
		local button = frame:FindFirstChild(entry.Id, true)
		if button and button:IsA("GuiButton") then
			local label = button:FindFirstChild("Reward", true)
			if label and label:IsA("TextLabel") then
				label.Text = rewardText(entry.Info) .. if entry.Id == "Invite" then " each" else ""
			end
			button.Activated:Connect(function()
				Social:Prompt(entry.Id)
			end)
		end
	end
	Social.Changed:Connect(function(state)
		for id, info in state do
			local button = frame:FindFirstChild(id, true)
			local done = button and button:FindFirstChild("Done", true)
			if done and done:IsA("GuiObject") then
				done.Visible = info.Claimed == true or (id == "Invite" and info.Left == 0)
			end
		end
	end)
end

function Social:Start()
	SocialService.GameInvitePromptClosed:Connect(function(who, recipientIds)
		if who ~= player or type(recipientIds) ~= "table" or #recipientIds == 0 then
			return
		end
		local ok, result = pcall(RemoteBank.Social.InvokeServer, RemoteBank.Social, "Invited", #recipientIds)
		if ok then
			report(result)
		end
		Social:Refresh()
	end)
	bindWindow()
	self:Refresh()
end

return Social
```
