-- Ein Tier rennt durch seine Welt (fuer ../prompt_bauen.py). Vorbereitung wie szene.lua / an.lua, Server: TestStand, WeltTestBis = 12. Alles auf dem CLIENT, nichts davon kommt ins Spiel.
-- Je Szene: _G.vor("vorn"), Aufnahme an, task.wait(3) _G.weiter(2.4) task.wait(.3) _G.warten(), Aufnahme aus (Rueckgabe FahrtAb = T0 in prompt_bauen.py). vorn 2.4, seite 2.2, kreis 3.6.
-- ART und Z (Stelle im Vulkan, siehe herde.lua fuer andere Welten) anpassen. Kamera haengt an der Hoehe H des Tiers.
local ART, Z = "Magmaraptor", { vorn = 5860, seite = 5780, kreis = 5700 }
local p = game.Players.LocalPlayer local G = p.PlayerGui local cam = workspace.CurrentCamera local V = Vector3.new
game:GetService("GuiService").TouchControlsEnabled = false
pcall(function() game:GetService("StarterGui"):SetCoreGuiEnabled(Enum.CoreGuiType.All, false) end)
local m = require(game.ReplicatedStorage.TierModelle).bauen(ART, 2, 1)
local _, g = m:GetBoundingBox()
local ord = Instance.new("Folder") ord.Name = "GehegeTiere" ord.Parent = workspace m.Parent = ord
local H, VT = g.Y, 24
local function wackel(t, s) return CFrame.Angles(math.rad(s * math.sin(t * 41)), math.rad(s * math.sin(t * 33 + 1)), math.rad(s * 0.7 * math.sin(t * 27 + 2))) end
local arten = {
	vorn = function(t, f) return CFrame.lookAt(V(-0.35 * H + 0.5 * H * t / 2, 0.28 * H, f - (1.75 - 0.25 * t) * H), V(0, 0.6 * H, f)) * wackel(t, 0.5), 62 end,
	seite = function(t, f) return CFrame.lookAt(V(-2.05 * H, 0.4 * H, f - 1.2 * H + 0.45 * H * t), V(0, 0.56 * H, f - 0.22 * H)) * CFrame.Angles(0, 0, math.rad(0.3 * math.sin(t * 27))), 62 end,
	kreis = function(t, f) local a = math.rad(-50 + 34 * t) return CFrame.lookAt(V(math.sin(a) * 2 * H, (0.75 - 0.12 * t) * H, f - math.cos(a) * 2 * H), V(0, 0.58 * H, f)) * wackel(t, 0.2), 58 end,
}
local art, ab
game:GetService("RunService"):BindToRenderStep("ZZHud", 150, function()
	for _, x in G:GetChildren() do if x:IsA("ScreenGui") and x.Name ~= "ZStreifen" and x.Enabled then x.Enabled = false end end
	if not art then return end
	local t = workspace:GetAttribute("ZUhr") - ab local f = Z[art] - VT * t local ph = (t * 2.1) % 1
	m:PivotTo(CFrame.new(0.3 * math.sin(t * 2), 0.09 * H * 4 * ph * (1 - ph), f) * CFrame.Angles(math.rad(5 * (1 - 2 * ph)), 0, math.rad(2.5 * math.sin(t * 6.6))))
	local c, fov = arten[art](t, f) cam.CameraType = Enum.CameraType.Scriptable cam.CFrame, cam.FieldOfView = c, fov
end)
_G.vor = function(n) workspace:SetAttribute("ZDauer", 0) workspace:SetAttribute("ZF", 0.0005) task.delay(1.2, function() ab = workspace:GetAttribute("ZUhr") art = n workspace:SetAttribute("FahrtAb", ab) end) end
_G.weiter = function(d) workspace:SetAttribute("ZDauer", d) workspace:SetAttribute("ZF", 0.25) end
_G.warten = function() repeat task.wait(0.05) until (workspace:GetAttribute("ZF") or 1) < 0.01 task.wait(0.25) return workspace:GetAttribute("ZUhr") end
