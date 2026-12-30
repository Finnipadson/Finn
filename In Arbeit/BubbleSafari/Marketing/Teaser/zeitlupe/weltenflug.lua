-- Kamerafahrt durch alle 12 Welten ohne Schnitt (nach an.lua, fuer ../welten_bauen.py): in jeder Welt langsames Gleiten, dazwischen rast die Kamera zur naechsten.
-- ZZeit: Untergrenze bei TweenInfo auf 0.125 setzen (Aufnahme laeuft mit ZF 0.125, damit die schnellen Stellen echte Bewegungsunschaerfe bekommen).
-- SERVER: 9 s nach dem Start TestStand = "Rosenpfau", 3 s warten, dann workspace WeltTestBis = 12 und warten, bis p.WeltenDa = 12.
-- Probe: ZF = 1, _G.fahrt(1.5), Aufnahme, 20 s. Zeitlupe: ZF = 0.0005, _G.fahrt(1.5), 6 s warten (Welt laedt), dann sechsmal Aufnahme an, _G.weiter(), _G.warten(), Aufnahme aus.
local p = game.Players.LocalPlayer local G = p.PlayerGui local cam = workspace.CurrentCamera local Run = game:GetService("RunService")
p:SetAttribute("TestSprache", "en") game:GetService("GuiService").TouchControlsEnabled = false
pcall(function() game:GetService("StarterGui"):SetCoreGuiEnabled(Enum.CoreGuiType.All, false) end)
local ORTE = { 110, 780, 1580, 2580, 3580, 4580, 5580, 6600, 7600, 8600, 9600, 10900 } -- hier beginnt das Gleiten je Welt
local RAST = 0.42 -- s von Welt zu Welt
local V0 = 84 -- Studs/s beim Gleiten
local ab, abschnitte = {}, 0
local function dauer(i) return if i == 1 then 1.9 elseif i == 12 then 1.7 else 1.05 end
for i = 1, 12 do ab[i] = abschnitte abschnitte += dauer(i) + RAST end
_G.ENDE = abschnitte - RAST
local function lage(t) -- z und Schub (0..1)
	t = math.clamp(t, 0, _G.ENDE)
	local i = 12 while i > 1 and t < ab[i] do i -= 1 end
	local x = t - ab[i]
	if x <= dauer(i) or i == 12 then return ORTE[i] + V0 * x, 0, i end
	local u, von = (x - dauer(i)) / RAST, ORTE[i] + V0 * dauer(i)
	local weg = ORTE[i + 1] - von
	return von + V0 * RAST * u + (weg - V0 * RAST) * u ^ 3 * (u * (6 * u - 15) + 10), 16 * u * u * (1 - u) ^ 2, i
end
local blase = Instance.new("Part") blase.Name = "FlugBlase" blase.Anchored = true blase.CanCollide = false blase.CanQuery = false blase.Transparency = 1 blase.Size = Vector3.one blase.Parent = workspace
local bb = Instance.new("BillboardGui") bb.Name = "Haut" bb.Size = UDim2.fromScale(8, 8) bb.LightInfluence = 0 bb.Brightness = 1.4 bb.Adornee = blase bb.ResetOnSpawn = false bb.Parent = blase
local FT = require(game.ReplicatedStorage.FlugTeile)
local bild = {}
for i, n in { "haut2", "haut1", "rand", "glanzlicht" } do
	local b = Instance.new("ImageLabel") b.BackgroundTransparency = 1 b.AnchorPoint = Vector2.new(0.5, 0.5) b.Position = UDim2.fromScale(0.5, 0.5) b.Size = UDim2.fromScale(0.95, 0.95) b.Image = FT.id(n) b.ZIndex = i b.Parent = bb bild[n] = b
end
bild.haut2.ImageTransparency = 0.25
local los
_G.fahrt = function(warten) -- beginnt in `warten` echten Sekunden; Spielzeit des Starts in _G.T0
	task.delay(warten, function()
		los = workspace:GetAttribute("ZUhr") _G.T0 = los workspace:SetAttribute("FahrtAb", los)
	end)
end
Run:BindToRenderStep("ZZFahrt", 2005, function() -- vor WeltStimmung (2010)
	for _, g in G:GetChildren() do if g:IsA("ScreenGui") and g.Name ~= "ZStreifen" and g.Enabled then g.Enabled = false end end
	if not los then return end
	local t = workspace:GetAttribute("ZUhr") - los
	local z, k, i = lage(t)
	local s = if i % 2 == 0 then 1 else -1
	local x, y = 10 * math.sin(t * 0.95), 12.5 + 4 * k
	cam.CameraType = Enum.CameraType.Scriptable cam.FieldOfView = 78 + 26 * k
	cam.CFrame = CFrame.lookAt(Vector3.new(x, y, z), Vector3.new(10 * math.sin(t * 0.95 + 0.45), y + 5, z + 60)) * CFrame.Angles(0, 0, math.rad(9) * s * k)
	local bx, by = x * 0.6 + 2.6 * math.sin(t * 1.9 + 1), y - 3.6 + 1.1 * math.sin(t * 3.1)
	blase.CFrame = CFrame.new(bx, by, z + 25 + 7 * k)
	bild.haut1.Rotation, bild.haut2.Rotation, bild.rand.Rotation = t * 40, -t * 30, t * 12
	bb.Size = UDim2.fromScale(8 * (1 + 0.05 * math.sin(t * 5.3)) * (1 - 0.12 * k), 8 * (1 - 0.05 * math.sin(t * 5.3)) * (1 - 0.12 * k))
end)
_G.weiter = function(d) workspace:SetAttribute("ZDauer", d or 3.35) workspace:SetAttribute("ZF", 0.125) end
_G.warten = function() repeat task.wait(0.05) until (workspace:GetAttribute("ZF") or 1) < 0.01 task.wait(0.25) return workspace:GetAttribute("ZUhr") end
return "Ende bei " .. _G.ENDE
