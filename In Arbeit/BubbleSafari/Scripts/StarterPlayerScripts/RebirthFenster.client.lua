-- Bubble Safari: Rebirth - Knopf in der Seitenleiste, Fenster und Animation (LocalScript in StarterPlayerScripts)
-- Regeln und Preise: Daten.lua (D.REBIRTH). Der Server prueft alles (Server.server.lua, Kauf: Shop.server.lua).
local MPS = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local D = require(RS:WaitForChild("Daten"))
local S = require(RS:WaitForChild("ShopDaten"))
local U = require(RS:WaitForChild("UIStil"))
local N = require(RS:WaitForChild("NeuUI"))
local Remotes = RS:WaitForChild("Remotes")
local Rebirth, RebirthFertig, KaufStarten = Remotes:WaitForChild("Rebirth"), Remotes:WaitForChild("RebirthFertig"), Remotes:WaitForChild("KaufStarten")

local p = Players.LocalPlayer
local neu, text, F = N.neu, N.text, N.FARBE
local LINKS, MITTE = Enum.TextXAlignment.Left, Enum.TextXAlignment.Center
local function rgb(r, g, b) return Color3.fromRGB(r, g, b) end
local function attr(name, sonst) local v = p:GetAttribute(name) if v == nil then return sonst end return v end
local GRUEN, GELB = rgb(130, 245, 100), rgb(255, 236, 120)
local MAX = #D.REBIRTH

local haupt = p:WaitForChild("PlayerGui"):WaitForChild("BubbleUI")
local gui = neu("ScreenGui", { Name = "RebirthUI", ResetOnSpawn = false, IgnoreGuiInset = true, ZIndexBehavior = Enum.ZIndexBehavior.Sibling, DisplayOrder = 1, Parent = p.PlayerGui })

-- ===== Fenster (Inhalt 820 x 504) =====
local fenster, inhalt = N.fenster({ gui = gui, name = "Rebirth", titel = "Rebirth", icon = "Krone", farbe = F.Lila, B = 860, H = 580 })

-- Stufen x2 .. x1024
local chips = {}
for i, r in D.REBIRTH do
	local w = 74
	local k = neu("Frame", { Name = "Stufe" .. i, Size = UDim2.fromOffset(w, 50), Position = UDim2.fromOffset((i - 1) * (820 - w) / (MAX - 1), 0), BackgroundColor3 = r.farbe, BorderSizePixel = 0, Parent = inhalt }, { N.ecke(12), N.rand(3) })
	chips[i] = { k, text({ Size = UDim2.new(1, -8, 0.6, 0), Position = UDim2.fromScale(0, 0.2) + UDim2.fromOffset(4, 0), Text = "x" .. r.mult, ZIndex = 2, Parent = k }) }
end

-- Vorher -> nachher
local karte = N.flaeche({ Size = UDim2.fromOffset(820, 128), Position = UDim2.fromOffset(0, 66), Parent = inhalt }, F.Lila, 18, 4)
karte.Innen.Glanz.Size = UDim2.new(1, -10, 0.24, 0)
local alt = text({ Size = UDim2.fromOffset(250, 74), Position = UDim2.fromOffset(90, 14), RandDicke = 5, ZIndex = 3, Parent = karte })
local pfeil = U.icon("Weite", { Size = UDim2.fromOffset(92, 92), AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 8), ZIndex = 3, Parent = karte })
local neuText = text({ Size = UDim2.fromOffset(250, 74), Position = UDim2.fromOffset(480, 14), TextColor3 = GELB, RandDicke = 5, ZIndex = 3, Parent = karte })
local kartenZeile = text({ Size = UDim2.new(1, -40, 0, 28), Position = UDim2.fromOffset(20, 90), ZIndex = 3, Parent = karte })

-- Was passiert
local weg = N.zeile({ Size = UDim2.fromOffset(402, 92), Position = UDim2.fromOffset(0, 208), Parent = inhalt }, rgb(150, 70, 92))
text({ Size = UDim2.new(1, -28, 0, 28), Position = UDim2.fromOffset(14, 10), Text = "Fängt neu an", TextXAlignment = LINKS, TextColor3 = rgb(255, 190, 190), ZIndex = 2, Parent = weg })
text({ Size = UDim2.new(1, -28, 0, 34), Position = UDim2.fromOffset(14, 46), Text = "Geld und Stärke", TextXAlignment = LINKS, ZIndex = 2, Parent = weg })
local bleibt = N.zeile({ Size = UDim2.fromOffset(402, 92), Position = UDim2.fromOffset(418, 208), Parent = inhalt }, rgb(56, 126, 84))
text({ Size = UDim2.new(1, -28, 0, 28), Position = UDim2.fromOffset(14, 10), Text = "Bleibt für immer", TextXAlignment = LINKS, TextColor3 = rgb(190, 255, 200), ZIndex = 2, Parent = bleibt })
text({ Size = UDim2.new(1, -28, 0, 34), Position = UDim2.fromOffset(14, 46), Text = "Alle Tiere, Seifen und Geräte", TextXAlignment = LINKS, ZIndex = 2, Parent = bleibt })

-- Fortschritt
local balken, fuellung = N.balken({ Size = UDim2.fromOffset(820, 46), Position = UDim2.fromOffset(0, 316), Parent = inhalt }, F.Gruen)
local balkenText = text({ Size = UDim2.new(1, -20, 0.66, 0), Position = UDim2.new(0, 10, 0.17, 0), ZIndex = 3, Parent = balken })

-- Knoepfe
local los = N.knopf({ Name = "Los", Size = UDim2.fromOffset(402, 78), Position = UDim2.fromOffset(0, 380), Text = "Rebirth!", Parent = inhalt }, F.Grau)
local skip = N.knopf({ Name = "Skip", Size = UDim2.fromOffset(402, 78), Position = UDim2.fromOffset(418, 380), Text = "", Parent = inhalt }, F.Blau)
local losInfo = text({ Size = UDim2.fromOffset(402, 26), Position = UDim2.fromOffset(0, 468), TextColor3 = N.MATT, TextXAlignment = MITTE, Parent = inhalt })
local skipInfo = text({ Size = UDim2.fromOffset(402, 26), Position = UDim2.fromOffset(418, 468), Text = "Geld und Stärke bleiben!", TextColor3 = GELB, TextXAlignment = MITTE, Parent = inhalt })

local preise = {} -- [Rebirth] = Preis laut Roblox
local sicherBis = 0 -- zweiter Klick bestaetigt

local function zeichnen()
	local n = attr("Rebirth", 0)
	local r = D.REBIRTH[n + 1]
	for i, c in chips do
		local hat, dran = i <= n, i == n + 1
		c[1].BackgroundColor3 = if hat then D.REBIRTH[i].farbe elseif dran then rgb(255, 255, 255) else rgb(44, 50, 78)
		c[2].TextColor3 = if hat or dran then rgb(255, 255, 255) else rgb(130, 140, 176)
	end
	alt.Text, pfeil.Visible, neuText.Visible = "x" .. D.rebirthMult(n), r ~= nil, r ~= nil
	alt.Position = if r then UDim2.fromOffset(90, 14) else UDim2.fromOffset(285, 14)
	karte.Position = UDim2.fromOffset(0, if r then 66 else 190) -- alles geschafft: Karte in die Mitte
	weg.Visible, bleibt.Visible, balken.Visible, los.Visible, skip.Visible, losInfo.Visible, skipInfo.Visible = r ~= nil, r ~= nil, r ~= nil, r ~= nil, r ~= nil, r ~= nil, r ~= nil
	if not r then
		kartenZeile.Text = "Du hast alle Rebirths geschafft!"
		return
	end
	neuText.Text = "x" .. r.mult
	kartenZeile.Text = "Alle deine Tiere verdienen für immer x" .. r.mult .. " Geld"
	local geld = attr("Geld", 0)
	local genug = geld >= r.preis
	fuellung.Size = UDim2.fromScale(math.clamp(geld / r.preis, 0.02, 1), 1)
	balkenText.Text = "$" .. D.format(geld) .. " / $" .. D.format(r.preis)
	local sicher = genug and os.clock() < sicherBis
	los.BackgroundColor3 = if sicher then F.Orange elseif genug then F.Gruen else F.Grau
	los.Text = if sicher then "Sicher? Noch mal drücken!" else "Rebirth " .. n + 1
	losInfo.Text = if genug then "Bereit!" else "Es fehlen noch $" .. D.format(r.preis - geld)
	losInfo.TextColor3 = if genug then GRUEN else N.MATT
	local e = S.nachKey["Rebirth" .. n + 1]
	skip.BackgroundColor3 = if e.id == 0 then F.Grau else F.Blau
	skip.Text = if e.id == 0 then "Überspringen: Bald!" else "Überspringen  " .. N.ROBUX .. " " .. (preise[n + 1] or e.preis)
end

los.Activated:Connect(function()
	local n = attr("Rebirth", 0)
	local r = D.REBIRTH[n + 1]
	if r and attr("Geld", 0) >= r.preis then
		if os.clock() < sicherBis then
			sicherBis = 0
			Rebirth:FireServer(n + 1)
		else
			sicherBis = os.clock() + 4
			task.delay(4.05, zeichnen)
		end
	end
	zeichnen()
end)
skip.Activated:Connect(function() KaufStarten:FireServer("Rebirth" .. attr("Rebirth", 0) + 1) end)

task.spawn(function() -- echte Preise holen
	for i in D.REBIRTH do
		local e = S.nachKey["Rebirth" .. i]
		if e.id > 0 then
			local ok, info = pcall(MPS.GetProductInfoAsync, MPS, e.id, Enum.InfoType.Product)
			if ok and info and info.PriceInRobux then preise[i] = info.PriceInRobux end
		end
	end
	zeichnen()
end)

-- ===== Knopf in der Seitenleiste =====
local leiste = haupt:WaitForChild("SeitenLeiste")
local knopf = N.hudKnopf({ Name = "Rebirth", Size = UDim2.fromOffset(188, 62), Position = UDim2.fromOffset(4, 282), Parent = leiste }, F.Lila, "Krone", "Rebirth")
knopf.Activated:Connect(function() fenster.Visible = not fenster.Visible end)
local warBereit
local function auffrischen()
	local r = D.REBIRTH[attr("Rebirth", 0) + 1]
	local bereit = r ~= nil and attr("Geld", 0) >= r.preis
	if bereit ~= warBereit then
		warBereit = bereit
		N.abzeichen(knopf, if bereit then "!" else nil)
	end
	if fenster.Visible then zeichnen() end
end
fenster:GetPropertyChangedSignal("Visible"):Connect(function()
	sicherBis = 0
	auffrischen()
end)
for _, a in { "Rebirth", "Geld" } do p:GetAttributeChangedSignal(a):Connect(auffrischen) end
auffrischen()

-- ===== Animation =====
local ton = neu("Sound", { Name = "RebirthTon", SoundId = "rbxassetid://75523653079876", Volume = 0.8, PlaybackRegionsEnabled = true, PlaybackRegion = NumberRange.new(9, 12), Parent = gui })

local function saeule(char, farbe) -- Lichtsaeule + Funken an der Figur, sehen alle
	local hrp = char and char:FindFirstChild("HumanoidRootPart")
	if not hrp then return end
	local fuss = hrp.Position - Vector3.new(0, 2.8, 0)
	for i, w in { 9, 5.5 } do
		local s = neu("Part", { Name = "RebirthLicht", Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.2, w, w), CFrame = CFrame.new(fuss) * CFrame.Angles(0, 0, math.pi / 2), Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false, Material = Enum.Material.Neon, Color = if i == 1 then farbe else rgb(255, 255, 255), Transparency = 0.55, Parent = workspace })
		TweenService:Create(s, TweenInfo.new(0.45, Enum.EasingStyle.Quad), { Size = Vector3.new(60, w, w), CFrame = CFrame.new(fuss + Vector3.new(0, 30, 0)) * CFrame.Angles(0, 0, math.pi / 2) }):Play()
		task.delay(1.1, function()
			TweenService:Create(s, TweenInfo.new(0.7), { Size = Vector3.new(60, 0.1, 0.1), Transparency = 1 }):Play()
			task.wait(0.75)
			s:Destroy()
		end)
	end
	local a = neu("Attachment", { Position = Vector3.new(0, -2, 0), Parent = hrp })
	local e = neu("ParticleEmitter", { Enabled = false, Texture = "rbxasset://textures/particles/sparkles_main.dds", Color = ColorSequence.new(farbe, rgb(255, 255, 255)), LightEmission = 0.6, Lifetime = NumberRange.new(1, 1.8), Speed = NumberRange.new(12, 26), SpreadAngle = Vector2.new(60, 60), Acceleration = Vector3.new(0, -14, 0), Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.3), NumberSequenceKeypoint.new(1, 0) }), Rotation = NumberRange.new(0, 360), Parent = a })
	e:Emit(70)
	task.delay(2.5, function() a:Destroy() end)
end

local function feiern(nr)
	local bis = os.clock() + 40
	while not leiste.Visible and os.clock() < bis do task.wait(0.2) end -- nicht in Flug oder Enthuellung hinein
	N.alleZu()
	p:SetAttribute("RebirthFeier", true) -- Client.client.lua zeigt so lange kein "STUFE ERHÖHT!"
	local farbe = D.REBIRTH[nr].farbe
	saeule(p.Character, farbe)
	ton:Play()
	local blitz = neu("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = farbe:Lerp(rgb(255, 255, 255), 0.6), BackgroundTransparency = if attr("WenigBlitz", false) then 0.8 else 0.35, ZIndex = 50, Parent = gui })
	TweenService:Create(blitz, TweenInfo.new(0.9), { BackgroundTransparency = 1 }):Play()
	local f = neu("Frame", { Size = UDim2.fromOffset(900, 330), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.36), BackgroundTransparency = 1, ZIndex = 60, Parent = gui })
	local sc = neu("UIScale", { Scale = 0.2, Parent = f })
	U.icon("Krone", { Size = UDim2.fromOffset(120, 120), AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, -30), ZIndex = 3, Parent = f })
	text({ Size = UDim2.new(1, 0, 0, 74), Position = UDim2.fromOffset(0, 84), Text = "REBIRTH " .. nr .. "!", RandDicke = 5, ZIndex = 3, Parent = f })
	local z = text({ Size = UDim2.new(1, 0, 0, 120), Position = UDim2.fromOffset(0, 160), Text = "x" .. D.rebirthMult(nr - 1), TextColor3 = farbe, RandDicke = 6, ZIndex = 3, Parent = f })
	text({ Size = UDim2.new(1, 0, 0, 40), Position = UDim2.fromOffset(0, 286), Text = "Geld für immer", TextColor3 = GELB, RandDicke = 3.5, ZIndex = 3, Parent = f })
	local gross = N.hudSkala()
	TweenService:Create(sc, TweenInfo.new(0.4, Enum.EasingStyle.Back), { Scale = gross }):Play()
	for i = 1, 46 do -- Konfetti
		local x = math.random()
		local k = neu("Frame", { Size = UDim2.fromOffset(math.random(10, 18), math.random(10, 18)), Position = UDim2.new(x, 0, 0, -20), BackgroundColor3 = if i % 3 == 0 then rgb(255, 255, 255) else farbe:Lerp(Color3.fromHSV(math.random(), 0.6, 1), 0.5), Rotation = math.random(0, 360), ZIndex = 55, Parent = gui }, { N.ecke(5) })
		local t = 1.5 + math.random() * 1.2
		TweenService:Create(k, TweenInfo.new(t, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Position = UDim2.new(x + math.random() * 0.2 - 0.1, 0, 1.05, 0), Rotation = k.Rotation + math.random(-300, 300) }):Play()
		task.delay(t, function() k:Destroy() end)
	end
	task.wait(0.8)
	z.Text = "x" .. D.rebirthMult(nr) -- Zahl springt auf den neuen Wert
	sc.Scale = gross * 1.18
	TweenService:Create(sc, TweenInfo.new(0.35, Enum.EasingStyle.Back), { Scale = gross }):Play()
	task.wait(2.1)
	TweenService:Create(sc, TweenInfo.new(0.25), { Scale = 0 }):Play()
	task.wait(0.3)
	f:Destroy()
	blitz:Destroy()
	p:SetAttribute("RebirthFeier", nil)
end

RebirthFertig.OnClientEvent:Connect(function(wer, nr)
	if not D.REBIRTH[nr] then return end
	if wer == p then feiern(nr) elseif wer then saeule(wer.Character, D.REBIRTH[nr].farbe) end
end)
print("Bubble Safari Rebirth-Fenster bereit")
