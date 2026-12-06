---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/ServerScriptService/Kit/Services/Social.luau"
lines: 275
---
> Код из `rstudio-skills/roblox-starter-kit/kit/ServerScriptService/Kit/Services/Social.luau` (2026-12-06, 62ff3a5, 275 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local GroupService = game:GetService("GroupService")
local DataStoreService = game:GetService("DataStoreService")

local Kit = ReplicatedStorage:WaitForChild("Kit")
local SocialConfig = require(Kit:WaitForChild("SocialConfig"))
local Format = require(Kit:WaitForChild("Format"))
local RemoteBank = require(Kit:WaitForChild("RemoteBank"))
local DataService = require(script.Parent.DataService)
local Economy = require(script.Parent.Economy)
local Analytics = require(script.Parent.Analytics)

local SECONDS_PER_DAY = 86400
local Actions = SocialConfig.Actions

local Social = {}

local pendingStore
local busy: { [Player]: boolean } = {}

local function today(): number
	return math.floor(os.time() / SECONDS_PER_DAY)
end

local function fresh()
	return { Claimed = {}, InviteDay = 0, InvitesToday = 0, Referrals = 0, ReferredBy = 0 }
end

local function root(player: Player)
	local data = DataService:Get(player, "Social")
	if type(data) ~= "table" then
		data = fresh()
		DataService:Set(player, "Social", data)
	end
	return data
end

function Social:Reset(player: Player)
	DataService:Set(player, "Social", fresh())
end

local function claimKey(actionId: string): string
	if actionId == "Event" then
		return "Event:" .. tostring(Actions.Event.EventId)
	end
	return actionId
end

local function isClaimed(player: Player, actionId: string): boolean
	return root(player).Claimed[claimKey(actionId)] == true
end

local function grantOnce(player: Player, actionId: string, reward)
	DataService:Set(player, { "Social", "Claimed", claimKey(actionId) }, true)
	Economy:Grant(player, reward, "Gameplay", "Social_" .. actionId)
	Analytics:Custom(player, "Social" .. actionId)
	return { Success = true, Message = Format.Reward(reward) .. "!" }
end

local function enabled(actionId: string)
	local info = Actions[actionId]
	return info ~= nil and info.Enabled == true
end

function Social:IsInGroup(player: Player): boolean
	local info = Actions.Group
	if not info or (info.GroupId or 0) == 0 then
		return false
	end
	local ok, groups = pcall(GroupService.GetGroupsAsync, GroupService, player.UserId)
	if not ok or type(groups) ~= "table" then
		return false
	end
	for _, group in groups do
		if group.Id == info.GroupId then
			return true
		end
	end
	return false
end

local function refreshGroup(player: Player)
	if enabled("Group") and (Actions.Group.GroupId or 0) ~= 0 then
		player:SetAttribute("InGroup", Social:IsInGroup(player))
	end
end

local handlers = {}

function handlers.Group(player: Player)
	if not Social:IsInGroup(player) then
		player:SetAttribute("InGroup", false)
		return { Success = false, Message = "Join the group first!" }
	end
	player:SetAttribute("InGroup", true)
	return grantOnce(player, "Group", Actions.Group.Reward)
end

function handlers.Notifications(player: Player)
	return grantOnce(player, "Notifications", Actions.Notifications.Reward)
end

function handlers.Event(player: Player)
	if (Actions.Event.EventId or "") == "" then
		return { Success = false, Message = "No event right now." }
	end
	return grantOnce(player, "Event", Actions.Event.Reward)
end

local function claim(player: Player, actionId: string)
	if not DataService:IsLoaded(player) then
		return { Success = false, Message = "Your data is still loading." }
	end
	if type(actionId) ~= "string" or not enabled(actionId) or not handlers[actionId] then
		return { Success = false, Message = "Unknown reward." }
	end
	if isClaimed(player, actionId) then
		return { Success = false, Message = "Already claimed!" }
	end
	if busy[player] then
		return { Success = false, Message = "Please wait..." }
	end
	busy[player] = true
	local ok, result = pcall(handlers[actionId], player)
	busy[player] = nil
	if not ok then
		warn("[Social] " .. actionId .. " failed: " .. tostring(result))
		return { Success = false, Message = "Try again later." }
	end
	return result
end

local function invited(player: Player, count)
	local info = Actions.Invite
	if not enabled("Invite") or not DataService:IsLoaded(player) then
		return { Success = false }
	end
	count = math.clamp(math.floor(tonumber(count) or 0), 0, 50)
	if count == 0 then
		return { Success = false }
	end
	local data = root(player)
	local used = if data.InviteDay == today() then data.InvitesToday else 0
	local give = math.min(count, info.InvitesPerDay - used)
	if give <= 0 then
		return { Success = false, Message = "Invite rewards are done for today!" }
	end
	DataService:Set(player, { "Social", "InviteDay" }, today())
	DataService:Set(player, { "Social", "InvitesToday" }, used + give)
	local reward = {}
	for key, value in info.RewardPerFriend do
		reward[key] = if type(value) == "number" then value * give else value
	end
	Economy:Grant(player, reward, "Gameplay", "Social_Invite")
	Analytics:Custom(player, "SocialInvite", give)
	return { Success = true, Message = Format.Reward(reward) .. " for inviting!" }
end

local function state(player: Player)
	if not DataService:IsLoaded(player) then
		return nil
	end
	local data = root(player)
	local result = {}
	for id in Actions do
		result[id] = { Claimed = data.Claimed[claimKey(id)] == true }
	end
	local used = if data.InviteDay == today() then data.InvitesToday else 0
	if result.Invite then
		result.Invite.Left = math.max((Actions.Invite.InvitesPerDay or 0) - used, 0)
	end
	if result.Referral then
		result.Referral.Count = data.Referrals or 0
	end
	return result
end

local function rewardInviter(inviter: Player)
	local info = Actions.Referral
	local count = root(inviter).Referrals or 0
	if count >= info.MaxPerPlayer then
		return
	end
	DataService:Set(inviter, { "Social", "Referrals" }, count + 1)
	Economy:Grant(inviter, info.InviterReward, "Gameplay", "Social_Referral")
	Analytics:Custom(inviter, "SocialReferral", count + 1)
	RemoteBank.Notify:FireClient(inviter, "A friend joined from your invite! " .. Format.Reward(info.InviterReward))
end

local function addPending(userId: number)
	if not pendingStore then
		return
	end
	local ok, err = pcall(pendingStore.UpdateAsync, pendingStore, tostring(userId), function(old)
		return (tonumber(old) or 0) + 1
	end)
	if not ok then
		warn("[Social] Pending referral save failed: " .. tostring(err))
	end
end

local function takePending(player: Player)
	if not pendingStore then
		return
	end
	local taken = 0
	local ok, err = pcall(pendingStore.UpdateAsync, pendingStore, tostring(player.UserId), function(old)
		taken = tonumber(old) or 0
		if taken == 0 then
			return nil
		end
		return 0
	end)
	if not ok then
		warn("[Social] Pending referral read failed: " .. tostring(err))
		return
	end
	for _ = 1, taken do
		rewardInviter(player)
	end
end

local function checkReferral(player: Player)
	local info = Actions.Referral
	if not enabled("Referral") then
		return
	end
	takePending(player)
	local ok, joinData = pcall(player.GetJoinData, player)
	local inviterId = ok and type(joinData) == "table" and tonumber(joinData.ReferredByPlayerId) or 0
	if inviterId == 0 or inviterId == player.UserId then
		return
	end
	local data = root(player)
	if (data.ReferredBy or 0) ~= 0 or DataService:GetPlaytime(player) > info.NewPlayerMaxPlaytime then
		return
	end
	DataService:Set(player, { "Social", "ReferredBy" }, inviterId)
	Economy:Grant(player, info.NewPlayerReward, "Gameplay", "Social_Referred")
	RemoteBank.Notify:FireClient(player, "Welcome! Invite bonus: " .. Format.Reward(info.NewPlayerReward))
	local inviter = Players:GetPlayerByUserId(inviterId)
	if inviter and DataService:IsLoaded(inviter) then
		rewardInviter(inviter)
	else
		addPending(inviterId)
	end
end

function Social:Start()
	if enabled("Referral") then
		local ok, store = pcall(DataStoreService.GetDataStore, DataStoreService, SocialConfig.PendingStore)
		pendingStore = if ok then store else nil
	end
	RemoteBank.Social.OnServerInvoke = function(player, action, arg)
		if action == "State" then
			return state(player)
		elseif action == "Claim" then
			return claim(player, arg)
		elseif action == "Invited" then
			return invited(player, arg)
		end
		return nil
	end
	DataService:OnProfileLoaded(function(player)
		refreshGroup(player)
		checkReferral(player)
	end)
	Players.PlayerRemoving:Connect(function(player)
		busy[player] = nil
	end)
end

return Social
```
