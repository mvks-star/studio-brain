---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-animation/scripts/dump_keyframes.luau"
lines: 47
---
> Код из `rstudio-skills/roblox-animation/scripts/dump_keyframes.luau` (2026-12-06, 62ff3a5, 47 строк). Карточка: [[Animation Pipeline]] · Репозиторий: [[rstudio-skills]]

```lua
--!strict
-- Dump R6 KeyframeSequences from Studio to disk for analyze_keyframes.py (Edit mode, via MCP execute_luau).
-- The MCP result is cut at ~100k characters; anything over ~50k is saved by the client to a tool-results file.
-- So: run SETUP once, then run CHUNK repeatedly (each returns ~94k chars ending with CURSOR|s|k|n) until s > n.
-- Concatenate the files (drop the CURSOR lines) into dump.txt.
-- Line format:  S|group|index|name|priority|loop   K|time|markers   P|part|x y z|rx ry rz  (Pose.CFrame, Euler XYZ deg)

-- ===== SETUP: edit SOURCES (folders/models that contain KeyframeSequences, searched recursively) =====
local SOURCES = { { "ref", workspace } }
local list = {}
for _, src in ipairs(SOURCES) do
	local i = 0
	for _, d in ipairs(src[2]:GetDescendants()) do
		if d:IsA("KeyframeSequence") then i += 1; table.insert(list, { src[1], i, d }) end
	end
end
_G.__animdump = { list = list, s = 1, k = 1 }
return #list

-- ===== CHUNK (separate call) =====
--[[
local st = _G.__animdump
local out, size = {}, 0
local function add(s) table.insert(out, s); size += #s + 1 end
while st.s <= #st.list and size < 94000 do
  local e = st.list[st.s]; local ks = e[3]
  local kfs = ks:GetKeyframes(); table.sort(kfs, function(a, b) return a.Time < b.Time end)
  if st.k == 1 then add(string.format("S|%s|%d|%s|%s|%s", e[1], e[2], ks.Name, tostring(ks.Priority):gsub("Enum.AnimationPriority.", ""), tostring(ks.Loop))) end
  while st.k <= #kfs and size < 94000 do
    local kf = kfs[st.k]
    local mk = {}
    for _, m in ipairs(kf:GetMarkers()) do table.insert(mk, m.Name) end
    add(string.format("K|%.4f|%s", kf.Time, table.concat(mk, ",")))
    for _, p in ipairs(kf:GetDescendants()) do
      if p:IsA("Pose") and p.Weight > 0 and p.Name ~= "HumanoidRootPart" then
        local c = p.CFrame; local rx, ry, rz = c:ToEulerAnglesXYZ()
        add(string.format("P|%s|%.3f %.3f %.3f|%.2f %.2f %.2f", p.Name, c.X, c.Y, c.Z, math.deg(rx), math.deg(ry), math.deg(rz)))
      end
    end
    st.k += 1
  end
  if st.k > #kfs then st.s += 1; st.k = 1 end
end
add(string.format("CURSOR|%d|%d|%d", st.s, st.k, #st.list))
return table.concat(out, "\n")
]]
```
