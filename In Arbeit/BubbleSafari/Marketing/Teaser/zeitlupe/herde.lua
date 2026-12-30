-- Alle Tiere rennen als Herde auf die Kamera zu (fuer ../start_bauen.py). Vorbereitung wie szene.lua / an.lua, Server ausserdem WeltTestBis = 12 und warten bis WeltenDa = 12. Alles auf dem CLIENT, nichts davon kommt ins Spiel.
-- Aufnahme: je Datei Aufnahme an, _G.reihe({...}, Dauer), Aufnahme aus: h1 = kommt (4.9), h2 = pilz oben schnee (1.15), h3 = kristall vulkan void (1.15), h4 = ende (5.6). Rueckgabe = T0 je Szene fuer start_bauen.py.
-- Fallen: PetIdle bewegt die Beine nur, wenn der Ordner "GehegeTiere" heisst und das Tempo unter 40 Studs/s bleibt (darueber gilt das Tier als versetzt).
local G = game.Players.LocalPlayer.PlayerGui local cam = workspace.CurrentCamera local V = Vector3.new
game:GetService("GuiService").TouchControlsEnabled = false
pcall(function() game:GetService("StarterGui"):SetCoreGuiEnabled(Enum.CoreGuiType.All, false) end)
local D, TM = require(game.ReplicatedStorage.Daten), require(game.ReplicatedStorage.TierModelle)
local liste = {}
for id in D.Tiere do
	local ok, m = pcall(TM.bauen, id, 2, 1)
	if ok and m then local _, g = m:GetBoundingBox() table.insert(liste, { m = m, g = g, id = id }) end
	if #liste % 10 == 0 then task.wait() end
end
table.sort(liste, function(a, b) return a.g.Y * a.g.X < b.g.Y * b.g.X end)
for i, e in liste do if e.id == "Wiesenhase" then table.remove(liste, i) table.insert(liste, 1, e) break end end -- Hase vorneweg
local ord = Instance.new("Folder") ord.Name = "GehegeTiere" ord.Parent = workspace
local z, i, reihe, rnd = 0, 1, 0, Random.new(4)
while i <= #liste do
	local breit = if reihe == 0 then 1 else math.min(26 + reihe * 8, 84) local r, summe, tief = {}, 0, 0
	while i <= #liste and (#r == 0 or summe + liste[i].g.X * 1.05 <= breit) do table.insert(r, liste[i]) summe += liste[i].g.X * 1.05 tief += liste[i].g.Z i += 1 end
	tief /= #r local lu = math.min((84 - summe) / #r, 2) local x = -(summe + lu * (#r - 1)) / 2
	for _, e in r do
		local w = e.g.X * 1.05
		e.x, e.z, e.w, e.f = x + w / 2, z + tief / 2 + rnd:NextNumber(-1.5, 1.5), rnd:NextNumber(0, 6.28), rnd:NextNumber(0.9, 1.6)
		e.h, e.rate = e.g.Y, math.clamp(5.2 / math.sqrt(e.g.Y), 1.1, 2.3) x += w + lu e.m.Parent = ord
	end
	z += tief * 0.8 + 2 reihe += 1
end
local staub = {}
for k = 1, 7 do
	local a = Instance.new("Part") a.Anchored, a.CanCollide, a.CanQuery, a.Transparency, a.Size = true, false, false, 1, V(12, 1, 24) a.Parent = ord
	local e = Instance.new("ParticleEmitter") e.Texture = "rbxasset://textures/particles/smoke_main.dds" e.Rate = 26 e.Lifetime = NumberRange.new(0.7, 1.2) e.Speed = NumberRange.new(5, 10) e.SpreadAngle = Vector2.new(50, 50)
	e.Size = NumberSequence.new(2.5, 8) e.Transparency = NumberSequence.new(0.75, 1) e.Rotation = NumberRange.new(0, 360) e.LightEmission = 0.2 e.Parent = a staub[k] = { a = a, x = (k - 4) * 12 }
end
local function wackel(t, s) return CFrame.Angles(math.rad(s * math.sin(t * 41)), math.rad(s * math.sin(t * 33 + 1)), math.rad(s * 0.7 * math.sin(t * 27 + 2))) end
local function vorne(z0) return function(t) local f = z0 - 37 * t return f, CFrame.lookAt(V(6 * math.sin(t * 1.5 - 0.6), 6 + math.sin(t * 2), f - 15), V(0, 8.5, f + 14)) * wackel(t, 0.35), 74 end end
local arten = { -- Spitze der Herde (z), Kamera, Blickfeld
	kommt = function(t) local f, n = 205 - 37 * t, math.clamp((t - 0.6) / 2.6, 0, 1) return f, CFrame.lookAt(V(0, 4, 60), V(0, 8.5, 110)) * wackel(t, 0.9 * n * n), 64 end,
	pilz = vorne(960), schnee = vorne(3900), kristall = vorne(4850), vulkan = vorne(5900), void = vorne(10950), tiefsee = vorne(8900),
	oben = function(t) local f = 2830 - 37 * t return f, CFrame.lookAt(V(30 - 5 * t, 26, f - 22), V(-3, 4, f + 38)) * wackel(t, 0.3), 70 end,
	ende = function(t) local f = 440 - 37 * t return f, CFrame.lookAt(V(4 * math.sin(t * 0.8), 15, f - 27), V(0, 14.5, f + 40)) * wackel(t, 0.2), 68 end,
}
local art, ab
game:GetService("RunService"):BindToRenderStep("ZZHud", 150, function()
	for _, g in G:GetChildren() do if g:IsA("ScreenGui") and g.Name ~= "ZStreifen" and g.Enabled then g.Enabled = false end end
	if not art then return end
	local t = workspace:GetAttribute("ZUhr") - ab local f, c, fov = arten[art](t)
	for k, e in liste do -- jedes Tier huepft im eigenen Takt
		local s, p = math.sin(t * e.f + e.w), (t * e.rate + e.w) % 1
		e.m:PivotTo(CFrame.new(e.x + 1.2 * s, math.min((if k == 1 then 0.22 else 0.15) * e.h, 2.6) * 4 * p * (1 - p), f + e.z + 1.2 * math.sin(t * e.f * 0.7 + e.w * 2)) * CFrame.Angles(math.rad(9 * (1 - 2 * p)), -0.12 * math.cos(t * e.f + e.w), math.rad(3 * s)))
	end
	for _, s in staub do s.a.CFrame = CFrame.new(s.x, 1, f + 22) end
	cam.CameraType = Enum.CameraType.Scriptable cam.CFrame, cam.FieldOfView = c, fov
end)
_G.szene = function(n) task.delay(1.2, function() ab = workspace:GetAttribute("ZUhr") art = n workspace:SetAttribute("FahrtAb", ab) end) end
_G.weiter = function(d) workspace:SetAttribute("ZDauer", d) workspace:SetAttribute("ZF", 0.25) end
_G.warten = function() repeat task.wait(0.05) until (workspace:GetAttribute("ZF") or 1) < 0.01 task.wait(0.25) return workspace:GetAttribute("ZUhr") end
_G.reihe = function(l, d)
	local o = {}
	for _, n in l do workspace:SetAttribute("ZDauer", 0) workspace:SetAttribute("ZF", 0.0005) _G.szene(n) task.wait(4.2) _G.weiter(d) task.wait(0.2) _G.warten() table.insert(o, n .. "=" .. workspace:GetAttribute("FahrtAb")) end
	return table.concat(o, " ")
end
