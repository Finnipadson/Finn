-- Aufnahme einer Enthuellungs-Szene ohne Wurf (nach an.lua; fuer ../selten_bauen.py). Studio dabei stumm im Lautstaerkemixer: der Ton landet trotzdem in video_capture.
-- EDIT: Simulator iphone_16_pro, SetResolutionAsync(3840, 2160), Portrait. SERVER 9 s nach dem Start: TestStand = "Rosenpfau", 3 s warten.
-- Ton: Aufnahme an, RevealSzene + RevealTest setzen, 24 s warten (die ganze Szene muss vorbei sein, sonst bricht der naechste Aufruf sie nur ab), Aufnahme aus.
-- Zeitlupe: _G.los(...), Aufnahme an, 5 s warten, return _G.warten(), Aufnahme aus; zweimal: Aufnahme an, task.wait(.3) _G.weiter(6.7) task.wait(.2) return _G.warten(), Aufnahme aus. Danach ZDauer = 0, ZF = 1, 9 s warten.
-- los() startet verzoegert: execute_luau setzt am Ende die Kamera zurueck, wenn sie sich waehrend des Aufrufs geaendert hat. T0 in selten_bauen.py = Ende der ersten Aufnahme - 6,2.
-- Video 31.12.: ("Zeit", "Panzerhai Ewig normal stolz 1 nur 8901"), ("Goetter", "Wolkengreif Goettlich normal stolz 1 nur 7902"), ("Dimensionsbruch", "Yeti Geheim normal stolz 1 nur 3901"); die letzte Zahl ist die Weite (Welt des Tiers) und muss sich jedes Mal aendern
local p = game.Players.LocalPlayer local G = p.PlayerGui
p:SetAttribute("TestSprache", "en") game:GetService("GuiService").TouchControlsEnabled = false
pcall(function() game:GetService("StarterGui"):SetCoreGuiEnabled(Enum.CoreGuiType.All, false) end)
game:GetService("RunService"):BindToRenderStep("ZZHud", 9999, function()
	for _, n in { "RevealTest", "FlugTest", "BubbleUI", "ShopUI", "GeraeteUI", "RebirthUI", "TouchGui" } do local g = G:FindFirstChild(n) if g and g:IsA("ScreenGui") then g.Enabled = false end end
	local e = G:FindFirstChild("Enthuellung")
	if e then for _, k in e:GetChildren() do if k:IsA("Frame") and (k.Name == "Karte" or math.abs(k.Position.Y.Scale - 0.54) < 0.001) then k.Visible = false end end end -- Karte und dunkler Verlauf unten
end)
_G.weiter = function(d) workspace:SetAttribute("ZDauer", d or 6.7) workspace:SetAttribute("ZF", 0.25) end
_G.los = function(szene, test) p:SetAttribute("RevealSzene", szene) task.delay(3.5, function() _G.weiter(6.2) p:SetAttribute("RevealTest", test) end) end
_G.warten = function() repeat task.wait(0.05) until (workspace:GetAttribute("ZF") or 1) < 0.01 task.wait(0.25) return workspace:GetAttribute("ZUhr") end
