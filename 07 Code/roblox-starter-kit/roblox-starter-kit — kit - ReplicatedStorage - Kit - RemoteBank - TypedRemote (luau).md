---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-11-20
source: "rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/ReplicatedStorage/Kit/RemoteBank/TypedRemote.luau"
lines: 83
---
> Код из `rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/ReplicatedStorage/Kit/RemoteBank/TypedRemote.luau` (2026-11-20, 83 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
type Signal<T...> = {
	Connect: (self: Signal<T...>, fn: (T...) -> ()) -> RBXScriptConnection,
	ConnectParallel: (self: Signal<T...>, fn: (T...) -> ()) -> RBXScriptConnection,
	Once: (self: Signal<T...>, fn: (T...) -> ()) -> RBXScriptConnection,
	Wait: (self: Signal<T...>) -> T...,
}

type PlayerSignal<T...> = {
	Connect: (self: PlayerSignal<T...>, fn: (player: Player, T...) -> ()) -> RBXScriptConnection,
	ConnectParallel: (self: PlayerSignal<T...>, fn: (player: Player, T...) -> ()) -> RBXScriptConnection,
	Once: (self: PlayerSignal<T...>, fn: (player: Player, T...) -> ()) -> RBXScriptConnection,
	Wait: (self: PlayerSignal<T...>) -> (Player, T...),
}

export type Event<ServerReceive..., ClientReceive...> = Instance & {
	OnClientEvent: Signal<ClientReceive...>,
	OnServerEvent: PlayerSignal<ServerReceive...>,
	FireClient: (self: Event<ServerReceive..., ClientReceive...>, player: Player, ClientReceive...) -> (),
	FireAllClients: (self: Event<ServerReceive..., ClientReceive...>, ClientReceive...) -> (),
	FireServer: (self: Event<ServerReceive..., ClientReceive...>, ServerReceive...) -> (),
}

export type Function<T..., R...> = Instance & {
	InvokeServer: (self: Function<T..., R...>, T...) -> R...,
	OnServerInvoke: (player: Player, T...) -> R...,
}

local IS_SERVER = game:GetService("RunService"):IsServer()

local TypedRemote = {}

function TypedRemote.parent(parent: Instance)
	return function(name: string)
		return TypedRemote.func(name, parent)
	end, function(name: string)
		return TypedRemote.event(name, parent)
	end, function(name: string)
		return TypedRemote.unreliable(name, parent)
	end
end

function TypedRemote.func(name: string, parent: Instance?): RemoteFunction
	local rf: RemoteFunction
	if IS_SERVER then
		rf = Instance.new("RemoteFunction")
		rf.Name = name
		rf.Parent = if parent then parent else script
	else
		rf = (if parent then parent else script):WaitForChild(name, 30)
		assert(rf and rf:IsA("RemoteFunction"), "Expected remote function! Did you forget to require Network on server?")
	end
	return rf
end

function TypedRemote.event(name: string, parent: Instance?): RemoteEvent
	local re: RemoteEvent
	if IS_SERVER then
		re = Instance.new("RemoteEvent")
		re.Name = name
		re.Parent = if parent then parent else script
	else
		re = (if parent then parent else script):WaitForChild(name, 30)
		assert(re and re:IsA("RemoteEvent"), "Expected remote event! Did you forget to require Network on server?")
	end
	return re
end

function TypedRemote.unreliable(name: string, parent: Instance?): UnreliableRemoteEvent
	local re: UnreliableRemoteEvent
	if IS_SERVER then
		re = Instance.new("UnreliableRemoteEvent")
		re.Name = name
		re.Parent = if parent then parent else script
	else
		re = (if parent then parent else script):WaitForChild(name, 30)
		assert(re and re:IsA("UnreliableRemoteEvent"), "Expected unreliable remote event! Did you forget to require Network on server?")
	end
	return re
end

table.freeze(TypedRemote)

return TypedRemote
```
