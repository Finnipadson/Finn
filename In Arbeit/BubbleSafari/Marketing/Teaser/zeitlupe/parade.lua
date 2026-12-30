-- Alle Tiere des Spiels zusammen auf der Blumenwiese (fuer ../morgen_bauen.py). Vorbereitung wie szene.lua / an.lua, dann alles auf dem CLIENT; nichts davon kommt ins Spiel.
-- Aufnahme: ZDauer = 0, ZF = 0.0005, _G.szene("zoom"), 3 s warten, Aufnahme an, _G.weiter(5.2), _G.warten(), Aufnahme aus; ebenso "seit" (2.6) und "halt" (5). T0 in morgen_bauen.py = FahrtAb.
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
table.sort(liste, function(a, b) return a.g.Y * a.g.X < b.g.Y * b.g.X end) -- klein nach vorn
for i, e in liste do if e.id == "Wiesenhase" then table.remove(liste, i) table.insert(liste, 1, e) break end end
local ord = Instance.new("Folder") ord.Name = "Parade" ord.Parent = workspace
local z, i, reihe, hx, hz = 150, 1, 0, 0, 0
while i <= #liste do
	local breit = math.min(34 + reihe * 9, 88) local r, summe, tief = {}, 0, 0
	while i <= #liste and (summe + liste[i].g.X * 0.98 <= breit or #r == 0) do table.insert(r, liste[i]) summe += liste[i].g.X * 0.98 tief += liste[i].g.Z i += 1 end
	tief /= #r
	if reihe == 0 then r[1], r[(#r + 1) // 2] = r[(#r + 1) // 2], r[1] end -- Hase in die Mitte
	local lu = math.min((88 - summe) / #r, 1.6) local x = -(summe + lu * (#r - 1)) / 2
	for k, e in r do
		local w = e.g.X * 0.98 local zz = z + tief / 2 + (k % 2) * 1.5
		e.m:PivotTo(CFrame.new(x + w / 2, 0, zz) * CFrame.Angles(0, math.rad((x + w / 2) * 0.25), 0)) e.m.Parent = ord
		if e.id == "Wiesenhase" then hx, hz = x + w / 2, zz end
		x += w + lu
	end
	z += tief * 0.66 + 1.5 reihe += 1
end
_G.arten = {
	zoom = function(t) -- vom Hasen zurueck und hoch, bis alle zu sehen sind
		local u = math.clamp((t - 0.35) / 3, 0, 1) u = u ^ 3 * (u * (6 * u - 15) + 10)
		return CFrame.lookAt(V(hx - 1.5, 4.6, hz - 12):Lerp(V(0, 52, 100), u), V(hx, 4.6, hz):Lerp(V(0, 10, 212), u ^ 0.8)), 48 + 24 * u
	end,
	seit = function(t) local x = -17 + 15 * t return CFrame.lookAt(V(x, 6.5, 137), V(x + 4, 6, 158)), 62 end,
	halt = function(t) local u = t / 5 return CFrame.lookAt(V(6 * math.sin(t * 0.5), 30 - 5 * u, 112 + 9 * u), V(0, 11, 205)), 66 end,
}
game:GetService("RunService"):BindToRenderStep("ZZHud", 2005, function()
	for _, g in G:GetChildren() do if g:IsA("ScreenGui") and g.Name ~= "ZStreifen" and g.Enabled then g.Enabled = false end end
	if _G.cam then cam.CameraType = Enum.CameraType.Scriptable cam.CFrame, cam.FieldOfView = _G.cam() end
end)
_G.szene = function(n) _G.cam = nil task.delay(1.2, function() local ab = workspace:GetAttribute("ZUhr") workspace:SetAttribute("FahrtAb", ab) _G.cam = function() return _G.arten[n](workspace:GetAttribute("ZUhr") - ab) end end) end
_G.weiter = function(d) workspace:SetAttribute("ZDauer", d) workspace:SetAttribute("ZF", 0.25) end
_G.warten = function() repeat task.wait(0.05) until (workspace:GetAttribute("ZF") or 1) < 0.01 task.wait(0.25) return workspace:GetAttribute("ZUhr") end
