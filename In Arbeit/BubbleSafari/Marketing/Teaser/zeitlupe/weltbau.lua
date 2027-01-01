-- Nach an.lua + Playtest mit 12 Welten, CLIENT, der Reihe nach. 1) Tiere rennen / stehen (auch schwarz): _G.folge({ { Art, 'vorn'|'kreis'|'steh', z, Dauer, schwarzBis } }) gibt die Startzeiten zurueck

local p = game.Players.LocalPlayer local G = p.PlayerGui local cam = workspace.CurrentCamera local V = Vector3.new
game:GetService("GuiService").TouchControlsEnabled = false
pcall(function() game:GetService("StarterGui"):SetCoreGuiEnabled(Enum.CoreGuiType.All, false) end)
local TM = require(game.ReplicatedStorage.TierModelle)
local ord = Instance.new("Folder") ord.Name = "GehegeTiere" ord.Parent = workspace
local function wackel(t, s) return CFrame.Angles(math.rad(s * math.sin(t * 41)), math.rad(s * math.sin(t * 33 + 1)), math.rad(s * 0.7 * math.sin(t * 27 + 2))) end
local cache = {}
local function tier(id) if not cache[id] then local m = TM.bauen(id, 2, 1) local _, g = m:GetBoundingBox() m.Parent = ord m:PivotTo(CFrame.new(0, -900, 0))
	local hl = Instance.new("Highlight") hl.FillColor = Color3.new(0, 0, 0) hl.FillTransparency = 0 hl.OutlineColor = Color3.new(1, 1, 1) hl.OutlineTransparency = 0.1 hl.DepthMode = Enum.HighlightDepthMode.Occluded hl.Enabled = false hl.Adornee = m hl.Parent = m
	cache[id] = { m = m, g = g, hl = hl, s = math.max(g.Y, 0.8 * g.X, 0.55 * g.Z) } end return cache[id] end
_G.tier = tier
local Kam = {
	vorn = function(t, f, H, h) return CFrame.lookAt(V(-0.35 * H + 0.25 * H * t, 0.28 * H, f - (1.85 - 0.25 * t) * H), V(0, 0.6 * h, f)) * wackel(t, 0.5), 62 end,
	kreis = function(t, f, H, h) local a = math.rad(-48 + 30 * t) return CFrame.lookAt(V(math.sin(a) * 2.05 * H, (0.75 - 0.12 * t) * H, f - math.cos(a) * 2.05 * H), V(0, 0.55 * h, f)) * wackel(t, 0.2), 58 end,
	steh = function(t, f, H, h) local a = math.rad(-38 + 13 * t) return CFrame.lookAt(V(math.sin(a) * 2.2 * H, 0.55 * H, f - math.cos(a) * 2.2 * H), V(0, 0.55 * h, f)), 56 end,
}
local s, ab
game:GetService("RunService"):BindToRenderStep("ZZHud", 150, function()
	for _, x in G:GetChildren() do if x:IsA("ScreenGui") and x.Name ~= "ZStreifen" and x.Enabled then x.Enabled = false end end
	if not s or _G.aus then return end
	local t = workspace:GetAttribute("ZUhr") - ab
	local e = tier(s.id) local f = s.z - (if s.art == "steh" then 0 else 22) * t
	for id, c in cache do if id ~= s.id then c.m:PivotTo(CFrame.new(0, -900, 0)) end end
	e.hl.Enabled = s.schwarz == true
	if s.art == "steh" then e.m:PivotTo(CFrame.new(0, 0, f)) else local ph = (t * 2) % 1 e.m:PivotTo(CFrame.new(0.3 * math.sin(t * 2), math.min(0.08 * e.g.Y, 1.6) * 4 * ph * (1 - ph), f) * CFrame.Angles(math.rad(4 * (1 - 2 * ph)), 0, math.rad(2.5 * math.sin(t * 6.3)))) end
	local c, fov = Kam[s.art](t, f, e.s, e.g.Y) cam.CameraType = Enum.CameraType.Scriptable cam.CFrame, cam.FieldOfView = c, fov
end)
_G.zeig = function(id, art, z, schwarz) ab = workspace:GetAttribute("ZUhr") s = { id = id, art = art, z = z, schwarz = schwarz } workspace:SetAttribute("FahrtAb", ab) end
_G.vor = function(...) local a = { ... } workspace:SetAttribute("ZDauer", 0) workspace:SetAttribute("ZF", 0.0005) task.delay(1.2, function() _G.zeig(table.unpack(a)) end) end
_G.weiter = function(d) workspace:SetAttribute("ZDauer", d) workspace:SetAttribute("ZF", 0.25) end
_G.warten = function() repeat task.wait(0.05) until (workspace:GetAttribute("ZF") or 1) < 0.01 task.wait(0.25) return workspace:GetAttribute("ZUhr") end
local o = ""
for _, id in { "Voidbehemoth", "Donnerdrache", "Obsidiannashorn", "Krake", "Rosenpfau", "Panzerskorpion", "Sternenfresserwal", "Rissrochen" } do local e = tier(id) o ..= id .. " " .. tostring(e.g) .. "\n" end
_G.LISTE = { { "Voidbehemoth", "vorn", 10900 }, { "Voidbehemoth", "kreis", 10800 }, { "Donnerdrache", "kreis", 7900 }, { "Obsidiannashorn", "kreis", 5900 }, { "Krake", "kreis", 8900 }, { "Donnerdrache", "vorn", 7800 }, { "Krake", "vorn", 8800 },
	{ "Rosenpfau", "steh", 300, true }, { "Panzerskorpion", "steh", 2900, true }, { "Sternenfresserwal", "steh", 11000, true }, { "Rissrochen", "steh", 10700, true }, { "Rissrochen", "steh", 10700 } }
_G.zeig("Voidbehemoth", "vorn", 10900)
return o

-- 2)

_G.bauEnde()
for _, id in { "Magmaraptor", "Kristallmotte", "Panzerskorpion", "Rosenpfau", "Rissrochen" } do _G.tier(id).hl.DepthMode = Enum.HighlightDepthMode.AlwaysOnTop end
_G.folge = function(liste) local o = {}
	for _, l in liste do
		workspace:SetAttribute("ZDauer", 0) workspace:SetAttribute("ZF", 1) _G.zeig(l[1], l[2], l[3], l[5] ~= nil) task.wait(1.2)
		workspace:SetAttribute("ZF", 0.0005) task.wait(0.1) _G.zeig(l[1], l[2], l[3], l[5] ~= nil) task.wait(0.5)
		if l[5] then task.spawn(function() local ab = workspace:GetAttribute("FahrtAb") repeat task.wait() until workspace:GetAttribute("ZUhr") >= ab + l[5] _G.hell() end) end
		_G.weiter(l[4]) task.wait(0.2) _G.warten() table.insert(o, l[1] .. " " .. l[2] .. "=" .. string.format("%.5f", workspace:GetAttribute("FahrtAb")))
	end return table.concat(o, " | ") end
return 1

-- 3) Schwarz -> Farbe

-- Schalter Schwarz -> hell (Highlight wird jedes Bild aus s.schwarz gesetzt, deshalb hier danach ueberschreiben)
_G.istHell = false
_G.hell = function() _G.istHell = true end
game:GetService("RunService"):BindToRenderStep("ZZHell", 153, function() if _G.istHell then for _, h in workspace.GehegeTiere:GetDescendants() do if h:IsA("Highlight") then h.Enabled = false end end end end)
local z = _G.zeig _G.zeig = function(...) _G.istHell = false z(...) end
workspace:SetAttribute("ZDauer", 0) workspace:SetAttribute("ZF", 1) workspace.CurrentCamera.CFrame = CFrame.lookAt(Vector3.new(0, 24, 10444), Vector3.new(0, 25, 10600)) _G.aus = true task.wait(2)
workspace:SetAttribute("ZF", 0.0005) task.wait(.3) return _G.bauen(10420, 11420)

-- 4) Welt baut sich auf: _G.bauen(z von, z bis), dann _G.weiter(5.6), _G.bauEnde()

local cam = workspace.CurrentCamera local V = Vector3.new local map = workspace.Map local RS = game:GetService("RunService")
_G.welt = nil
_G.bauPlan = function(a, b)
	local L, rnd = {}, Random.new(7)
	local merk = {}
	for _, x in map:GetDescendants() do if x:IsA("BasePart") and x.Transparency < 1 and x.Position.Z > a - 5 and x.Position.Z < b + 5 then
		local cf, n, s = x.CFrame, x.Name, x.Size local w = math.clamp((cf.Z - a) / (b - a), 0, 1) local t0, off, dr
		if n == "Boden" then t0 = 0.15 + w * 1.1 off = V(0, -70, 60) dr = CFrame.Angles(0.5, 0, 0)
		elseif n == "Wand" or n == "Decke" or n == "Hochebene" then
			local st = math.clamp((math.abs(cf.X) - 57) / 16, 0, 2.4) t0 = 0.55 + w * 1.0 + st * 0.4 + (if n == "Decke" then 0.12 else 0) off = V(0, -s.Y - 60, 0) dr = CFrame.new()
		else
			local k = math.round(cf.X / 6) .. "/" .. math.round(cf.Z / 6)
			if not merk[k] then merk[k] = { rnd:NextNumber(0, 1), V(rnd:NextNumber(-25, 25), rnd:NextNumber(70, 130), rnd:NextNumber(-20, 20)), CFrame.Angles(rnd:NextNumber(-1, 1), rnd:NextNumber(-2, 2), rnd:NextNumber(-1, 1)) } end
			local m = merk[k] t0 = 1.7 + w * 0.9 + m[1] * 1.1 off = m[2] dr = m[3]
		end
		table.insert(L, { x = x, cf = cf, t0 = t0, off = off, dr = dr, gross = s.Magnitude > 150 }) end end
	return L
end
local plan, a0, ab
RS:BindToRenderStep("ZZWelt", 152, function()
	if not _G.welt then return end
	local t = workspace:GetAttribute("ZUhr") - ab
	local teile, cfs = {}, {}
	for _, e in plan do
		local u = math.clamp((t - e.t0) / 0.55, 0, 1) local r if u <= 0 then r = CFrame.new(0, -3000, 0) else local k = 1 - (1 - u) ^ 3 local ueber = math.sin(math.pi * u) * 0.06 * u r = CFrame.new(e.off * (1 - k - ueber)) * e.cf * CFrame.new():Lerp(e.dr, 1 - k) end
		table.insert(teile, e.x) table.insert(cfs, r)
	end
	workspace:BulkMoveTo(teile, cfs, Enum.BulkMoveMode.FireCFrameChanged)
	local z = a0 + 24 + 13 * t
	cam.CameraType = Enum.CameraType.Scriptable cam.CFrame = CFrame.lookAt(V(5 * math.sin(t * 0.7), 24 - 1.6 * t, z), V(0, 25, z + 130)) * CFrame.Angles(0, 0, math.rad(1.2 * math.sin(t * 1.1))) cam.FieldOfView = 76
end)
_G.bauen = function(a, b) if _G.welt then for _, e in plan do e.x.CFrame = e.cf end end plan = _G.bauPlan(a, b) a0 = a ab = workspace:GetAttribute("ZUhr") workspace:SetAttribute("FahrtAb", ab) _G.aus = true _G.welt = true return #plan end
_G.bauEnde = function() _G.welt = nil for _, e in plan do e.x.CFrame = e.cf end _G.aus = false end
return 1

-- 5) Zeitplan der Teile (ersetzt den aus 4)

_G.bauEnde()
local V = Vector3.new local map = workspace.Map
_G.bauPlan = function(a, b)
	local L, rnd, merk = {}, Random.new(7), {}
	for _, x in map:GetDescendants() do if x:IsA("BasePart") and x.Position.Z > a - 5 and x.Position.Z < b + 5 then
		local cf, n, s = x.CFrame, x.Name, x.Size local w = math.clamp((cf.Z - a) / (b - a), 0, 1) local t0, off, dr
		if n == "Boden" then t0 = 0.12 + w * 1.0 off = V(0, -70, 60) dr = CFrame.Angles(0.5, 0, 0)
		elseif n == "Wand" or n == "Decke" or n == "Hochebene" then
			local st = math.clamp((math.abs(cf.X) - 57) / 16, 0, 2.4) t0 = 0.7 + w * 0.8 + st * 0.42 + (if n == "Decke" then 0.12 else 0) off = V(0, -s.Y - 60, 0) dr = CFrame.new()
		else
			local k = math.round(cf.X / 8) .. "/" .. math.round(cf.Z / 8)
			if not merk[k] then merk[k] = { rnd:NextNumber(0, 1), V(rnd:NextNumber(-25, 25), rnd:NextNumber(70, 130), rnd:NextNumber(-20, 20)), CFrame.Angles(rnd:NextNumber(-1, 1), rnd:NextNumber(-2, 2), rnd:NextNumber(-1, 1)) } end
			local m = merk[k] t0 = 2.0 + math.min(w * 2.2, 1) * 0.9 + m[1] * 1.0 off = m[2] dr = m[3]
		end
		table.insert(L, { x = x, cf = cf, t0 = t0, off = off, dr = dr }) end end
	return L
end
workspace:SetAttribute("ZDauer", 0) workspace:SetAttribute("ZF", 0.0005) task.wait(.3) local n = _G.bauen(5400, 6420) return n
