-- Aufnahme eines Wurfs in Zeitlupe (nach an.lua). Reihenfolge:
-- EDIT: K.SZENEN in PetRevealConfig = { Phoenix = "Meteor" }; FlugKamera ohne Halt am Deck (siehe CLAUDE-NOTIZEN); StudioDeviceSimulatorService: iphone_16_pro, SetResolutionAsync(3840, 2160), Portrait. Studio-Fenster muss sichtbar sein (Viewport 1, 1 = Bildschirm schlaeft).
-- SERVER (9 s nach dem Start):
--   p:SetAttribute("TestStand", "Rosenpfau") -- 3 s warten, Spielstand wird dann nicht gespeichert
--   TestArt = "Phoenix", TestGroesse = 2, TestMutation = 1, TestOvercharge = true, TestSprache = "en"; workspace WeltTestBis = 12
--   vor JEDEM Wurf: p.Character:PivotTo(CFrame.new(0, 6, -2.6) * CFrame.Angles(0, math.pi, 0)), 4-5 s warten (ohne die Drehung schaut die Figur in die Kamera und die Kamera faehrt durch den Zaun)
-- Ablauf: 1 Wurf normal (Ton, zton.mp4). Dann ZF = 0.0005, Aufnahme an, _G.balken(), 9,5 s warten, Leertaste, _G.weiter(3.2), Aufnahme aus (z1); fuenfmal Aufnahme an, _G.weiter(), 27 s, Aufnahme aus (z2-z6).
-- CLIENT, einmal:
local p = game.Players.LocalPlayer
local G = p.PlayerGui
local U = G:WaitForChild("BubbleUI")
p:SetAttribute("TestSprache", "en") p:SetAttribute("TestZeiger", 0.5)
game.ReplicatedStorage.Remotes.KraftSetzen:FireServer(148) -- landet im Vulkan
game:GetService("GuiService").TouchControlsEnabled = false
pcall(function() game:GetService("StarterGui"):SetCoreGuiEnabled(Enum.CoreGuiType.All, false) end)
local W = UDim2.fromScale(5, 5)
local titel, leiste
for _, c in U:GetChildren() do
	if c:IsA("Frame") and c.Size == UDim2.fromOffset(600, 200) then titel = c elseif c:IsA("Frame") and c:FindFirstChild("Groesse") and c.Size == UDim2.fromOffset(600, 50) then leiste = c end
end
leiste:SetAttribute("Skala", 2.7) leiste.Groesse.Scale = 2.7
game:GetService("RunService"):BindToRenderStep("ZZHud", 9999, function()
	for _, n in { "RevealTest", "FlugTest" } do local g = G:FindFirstChild(n) if g then g.Enabled = false end end
	for _, g in G:GetChildren() do local k = g:FindFirstChild("Karte", true) if k then k.Visible = false end end
	for _, n in { "HudLinks", "SeitenLeiste", "ObenRechts", "Rucksack", "RausBox" } do local x = U:FindFirstChild(n) if x then x.Position = W end end
	for _, t in leiste:GetChildren() do if t:IsA("TextLabel") and t.AbsoluteSize.Y > 0 and t.Position.Y.Scale == 1 then t.Visible = false end end
	local b = G:FindFirstChild("ShopUI") and G.ShopUI:FindFirstChild("Boosts") if b then b.Position = W end
	if titel then titel.Position = W end
	leiste.Position = UDim2.new(0.5, 0, 0.8, 0) if leiste.Groesse.Scale < 2 then leiste.Groesse.Scale = 2.7 end
	U.FlugHUD.Skala.Scale = 2.6 U.FlugHUD.Position = UDim2.new(0.5, 0, 0.1, 0)
	for _, f in U:GetChildren() do
		if f:IsA("Frame") and (f.Size == UDim2.fromOffset(700, 140) or f:FindFirstChild("Gross")) then
			if not f:FindFirstChild("Gross") then local v = Instance.new("BoolValue", f) v.Name = "Gross" for _, c in f:GetDescendants() do if c:IsA("UIStroke") then c.Thickness *= 2.2 end end end
			f.Position = UDim2.fromScale(0.5, 0.1) f.Size = UDim2.fromOffset(1750, 350)
		end
	end
end)
_G.balken = function() -- laeuft, bis der Zeiger nach mind. 1,3 s genau in der Mitte steht
	local z for _, q in leiste:GetChildren() do if q:IsA("Frame") and q.Size == UDim2.new(0, 8, 1, 10) then z = q end end
	local ab = workspace:GetAttribute("ZUhr") workspace:SetAttribute("ZF", 0.25)
	local vor = z.Position.X.Scale
	local v v = game:GetService("RunService").RenderStepped:Connect(function()
		local x = z.Position.X.Scale
		if workspace:GetAttribute("ZUhr") - ab > 1.3 and (vor - 0.5) * (x - 0.5) <= 0 then v:Disconnect() workspace:SetAttribute("ZF", 0.0005) end
		vor = x
	end)
end
_G.weiter = function(d) workspace:SetAttribute("ZDauer", d or 6.7) workspace:SetAttribute("ZF", 0.25) end

-- ===== 12 Welten (31.12., fuer ../wurf12_bauen.py) =====
-- EDIT zusaetzlich: K.SZENEN = { Voidbehemoth = "Dimensionsbruch" }; FlugKamera: "if false and rest and r and r.halt ...", "local grenze = 5" (danach beides zurueck, Pruefsumme vergleichen).
-- SERVER: TestArt = "Voidbehemoth", TestGroesse = 3, TestMutation = 1, TestCosmic = true, WeltTestBis = 12, warten bis WeltenDa = 12. KraftSetzen NICHT aufrufen (volle Kraft landet im Void).
-- CLIENT zusaetzlich: Schriftzug auf UDim2.fromScale(0.5, 0.2) (sonst liegt er auf der Weltanzeige), in "Enthuellung" den Verlauf (Position.Y.Scale 0.54) und das Label "Tap to ..." ausblenden.
-- Ablauf: Ton in einem Stueck (Aufnahme an, 1,5 s, Leertaste, 25,5 s, aus = 27,6 s). Dann Leertaste (Enthuellung zu), 3,5 s, PivotTo, 6 s, ZF = 0.0005; Aufnahme an, _G.balken(), warten, Leertaste, _G.weiter(2.6), aus (w1); viermal Aufnahme an, _G.weiter(6.7), aus (w2-w5).
-- Falle: Studio-Fenster minimiert = Aufnahme zeigt nur die Anzeigen ohne 3D-Bild. Vorher pruefen (IsIconic) und mit ShowWindow(h, 4) zurueckholen.
