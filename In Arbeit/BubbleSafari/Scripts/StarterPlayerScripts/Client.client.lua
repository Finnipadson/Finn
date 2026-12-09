-- Bubble Safari: Client (LocalScript in StarterPlayerScripts)
-- Anzeige, Eingabe, Kamera, Effekte. Entscheidungen trifft der Server.
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UIS = game:GetService("UserInputService")
local Lighting = game:GetService("Lighting")

local D = require(RS:WaitForChild("Daten"))
local TM = require(RS:WaitForChild("TierModelle"))
local U = require(RS:WaitForChild("UIStil"))
local Remotes = RS:WaitForChild("Remotes")
local R = {}
for _, n in { "Pusten", "TierAktion", "BesteAufstellen", "SeifeKaufen", "SeifeAusruesten", "TrainingStop", "Status", "Meldung", "LadenOeffnen", "TrainingTick", "StufeAuf", "X2Angebot", "X2Nehmen", "X2Aktiv", "Einstellung", "KraftSetzen", "Halten", "AlleVerkaufen" } do
	R[n] = Remotes:WaitForChild(n)
end

local spieler = Players.LocalPlayer
local cam = workspace.CurrentCamera
local Map = workspace:WaitForChild("Map")
local Grund = Map:WaitForChild("Grundstuecke")
local rng = Random.new()

local status = { Tiere = {}, Seife = 1, SeifenBesitz = { ["1"] = true }, Plaetze = 6, Index = {}, Blasebalg = 1, IndexBelohnt = {}, Einstellungen = { Schnell = false } }
local pustetGerade = false
local versteckAb = math.huge -- Tier-IDs >= diesem Wert noch nicht zeigen (Enthuellung laeuft)
local SB = 50 -- halbe Schluchtbreite (wie Map.lua)
local seqOrdner = Instance.new("Folder")
seqOrdner.Name = "LokaleSequenz"
seqOrdner.Parent = workspace

-- ===== UI-Hilfen =====
local FONT = Enum.Font.FredokaOne
local function rgb(r, g, b) return Color3.fromRGB(r, g, b) end
local function neu(klasse, props, kinder)
	local o = Instance.new(klasse)
	for k, v in props or {} do
		if k ~= "Parent" then o[k] = v end
	end
	for _, k in kinder or {} do k.Parent = o end
	if props and props.Parent then o.Parent = props.Parent end
	return o
end
local function ecke(r) return neu("UICorner", { CornerRadius = UDim.new(0, r or 12) }) end
local function rand(dicke, farbe) return neu("UIStroke", { Thickness = dicke or 3, Color = farbe or rgb(40, 40, 70), ApplyStrokeMode = Enum.ApplyStrokeMode.Border }) end
local function textRand(dicke) return neu("UIStroke", { Thickness = dicke or 2.5, Color = rgb(45, 28, 22) }) end
local function text(props)
	props.BackgroundTransparency = props.BackgroundTransparency or 1
	props.Font = FONT
	props.TextScaled = if props.TextScaled == nil then true else props.TextScaled
	props.TextColor3 = props.TextColor3 or rgb(255, 255, 255)
	local rd = props.RandDicke
	props.RandDicke = nil
	local t = neu("TextLabel", props)
	if rd ~= 0 then textRand(rd).Parent = t end
	return t
end
local function druckEffekt(b)
	local sc = neu("UIScale", { Parent = b })
	b.MouseButton1Down:Connect(function() TweenService:Create(sc, TweenInfo.new(0.06), { Scale = 0.92 }):Play() end)
	local function los() TweenService:Create(sc, TweenInfo.new(0.12, Enum.EasingStyle.Back), { Scale = 1 }):Play() end
	b.MouseButton1Up:Connect(los)
	b.MouseLeave:Connect(los)
end
local function knopf(props, farbe)
	local txt, tf = props.Text or "", props.TextColor3
	props.Text, props.TextColor3 = "", nil
	props.BackgroundTransparency = 1
	props.BackgroundColor3 = farbe or rgb(80, 170, 255)
	props.AutoButtonColor = false
	local b = neu("TextButton", props)
	local name, ton = U.knopfBild(b.BackgroundColor3)
	local bg = U.bild(name, { Name = "Bild", Size = UDim2.fromScale(1, 1), ImageColor3 = ton, ZIndex = b.ZIndex, Parent = b })
	local l = text({ Name = "Beschriftung", Size = UDim2.new(1, -18, 0.58, 0), Position = UDim2.new(0, 9, 0.17, 0), Text = txt, TextColor3 = tf, ZIndex = b.ZIndex, Parent = b })
	b:GetPropertyChangedSignal("Text"):Connect(function()
		if b.Text ~= "" then l.Text = b.Text; b.Text = "" end
	end)
	b:GetPropertyChangedSignal("BackgroundColor3"):Connect(function()
		local n, t = U.knopfBild(b.BackgroundColor3)
		U.setzeBild(bg, n)
		bg.ImageColor3 = t
	end)
	b:GetPropertyChangedSignal("ZIndex"):Connect(function() bg.ZIndex, l.ZIndex = b.ZIndex, b.ZIndex end)
	druckEffekt(b)
	return b
end

local gui = neu("ScreenGui", { Name = "BubbleUI", ResetOnSpawn = false, IgnoreGuiInset = true, ZIndexBehavior = Enum.ZIndexBehavior.Sibling, Parent = spieler:WaitForChild("PlayerGui") })

-- ===== HUD oben links =====
-- HUD + Seitenknoepfe liegen in Rahmen mit UIScale (Groesse je nach Bildschirmhoehe, siehe hudSkalieren)
neu("Frame", { Name = "HudLinks", Size = UDim2.fromOffset(330, 200), BackgroundTransparency = 1, Parent = gui }, { neu("UIScale", { Name = "Skala" }) })
neu("Frame", { Name = "SeitenLeiste", Size = UDim2.fromOffset(110, 420), AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 10, 0.5, 30), BackgroundTransparency = 1, Parent = gui }, { neu("UIScale", { Name = "Skala" }) })
local geldBox = U.rahmen("PilleHolz", { Size = UDim2.fromOffset(240, 56), Position = UDim2.fromOffset(62, 62), Parent = gui.HudLinks })
U.icon("Muenze", { Size = UDim2.fromOffset(74, 74), Position = UDim2.fromOffset(-44, -9), ZIndex = 2, Parent = geldBox })
local geldText = text({ Size = UDim2.new(1, -46, 0, 40), Position = UDim2.fromOffset(34, 8), Text = "$0", RandDicke = 3, Parent = geldBox })
local ekBox = U.rahmen("KnopfGruen", { Size = UDim2.fromOffset(150, 38), Position = UDim2.fromOffset(110, 114), Parent = gui.HudLinks })
local ekText = text({ Size = UDim2.new(1, -20, 0.66, 0), Position = UDim2.new(0, 10, 0.14, 0), Text = "+$0/s", Parent = ekBox })
local stufeText = text({ Size = UDim2.fromOffset(280, 24), Position = UDim2.fromOffset(20, 158), Text = "", TextXAlignment = Enum.TextXAlignment.Left, Parent = gui.HudLinks })

-- Zahnrad-Ersatz: runde Blase mit Weite-Icon rechts neben der Pustkraft, oeffnet den Pustkraft-Regler
local kraftKnopf = U.bild("R_BlaseRund", { Name = "KraftKnopf", Size = UDim2.fromOffset(40, 40), Position = UDim2.fromOffset(250, 150), Parent = gui.HudLinks }, "ImageButton")
U.icon("Weite", { Size = UDim2.fromScale(0.7, 0.7), Position = UDim2.fromScale(0.15, 0.14), Parent = kraftKnopf })
druckEffekt(kraftKnopf)
stufeText:GetPropertyChangedSignal("TextBounds"):Connect(function()
	local f = stufeText.AbsoluteSize.X / stufeText.Size.X.Offset -- TextBounds ist skaliert, Position nicht
	kraftKnopf.Position = UDim2.fromOffset(20 + stufeText.TextBounds.X / (f > 0 and f or 1) + 8, 150)
end)

do
	local function hudSkalieren()
		local s = math.clamp(cam.ViewportSize.Y / 850, 0.75, 1.4)
		gui.HudLinks.Skala.Scale = s
		gui.SeitenLeiste.Skala.Scale = s
		local regler = gui:FindFirstChild("KraftRegler")
		if regler then regler.Position = UDim2.fromOffset(math.floor(300 * s) + 30, 44) end
	end
	cam:GetPropertyChangedSignal("ViewportSize"):Connect(hudSkalieren)
	hudSkalieren()
end

local function hudAktualisieren()
	geldText.Text = "$" .. D.format(spieler:GetAttribute("Geld") or 0)
	ekText.Text = "+$" .. D.format(spieler:GetAttribute("Einkommen") or 0) .. "/s"
	local max = math.floor(spieler:GetAttribute("Pustkraft") or 10)
	local wahl = spieler:GetAttribute("KraftWahl") or -1
	local kraft = if wahl >= 0 and wahl < max then math.floor(wahl) .. " / " .. max else tostring(max)
	stufeText.Text = "Stufe " .. (spieler:GetAttribute("Stufe") or 1) .. " · Pustkraft " .. kraft
end
for _, a in { "Geld", "Einkommen", "Stufe", "Pustkraft", "KraftWahl" } do
	spieler:GetAttributeChangedSignal(a):Connect(hudAktualisieren)
end
hudAktualisieren()

-- ===== Meldungen =====
local meldungsFrame = neu("Frame", { Size = UDim2.fromOffset(600, 200), Position = UDim2.new(0.5, -300, 0, 70), BackgroundTransparency = 1, Parent = gui }, {
	neu("UIListLayout", { HorizontalAlignment = Enum.HorizontalAlignment.Center, Padding = UDim.new(0, 6) }),
})
local function meldung(t, art)
	local farbe = if art == "gut" then rgb(120, 255, 140) elseif art == "schlecht" then rgb(255, 110, 110) else rgb(255, 255, 255)
	-- Holz-Pille, Breite passt sich dem Text an
	local box = neu("Frame", { Size = UDim2.fromOffset(0, 46), AutomaticSize = Enum.AutomaticSize.X, BackgroundTransparency = 1, Parent = meldungsFrame })
	local bild = U.rahmen("PilleHolz", { Size = UDim2.fromScale(1, 1), Parent = box })
	local l = text({ Size = UDim2.fromOffset(0, 46), AutomaticSize = Enum.AutomaticSize.X, TextScaled = false, TextSize = 26, Text = t, TextColor3 = farbe, ZIndex = 2, Parent = box })
	neu("UIPadding", { PaddingLeft = UDim.new(0, 26), PaddingRight = UDim.new(0, 26), Parent = l })
	local sc = neu("UIScale", { Scale = 0.6, Parent = box })
	TweenService:Create(sc, TweenInfo.new(0.25, Enum.EasingStyle.Back), { Scale = 1 }):Play()
	task.delay(2.6, function()
		TweenService:Create(l, TweenInfo.new(0.4), { TextTransparency = 1 }):Play()
		TweenService:Create(bild, TweenInfo.new(0.4), { ImageTransparency = 1 }):Play()
		local st = l:FindFirstChildOfClass("UIStroke")
		if st then TweenService:Create(st, TweenInfo.new(0.4), { Transparency = 1 }):Play() end
		task.wait(0.4)
		box:Destroy()
	end)
end
R.Meldung.OnClientEvent:Connect(meldung)

-- ===== Fenster-Grundgeruest =====
local function fenster(titel, breite, hoehe)
	local f = neu("Frame", { Size = UDim2.fromOffset(breite, hoehe), Position = UDim2.new(0.5, -breite / 2, 0.5, -hoehe / 2), BackgroundTransparency = 1, Visible = false, ZIndex = 20, Parent = gui })
	U.rahmen("Panel", { Size = UDim2.fromScale(1, 1), ZIndex = 20, Parent = f })
	text({ Size = UDim2.new(0.56, 0, 0, 34), Position = UDim2.new(0.22, 0, 0, 0), Text = titel, RandDicke = 3, ZIndex = 21, Parent = f })
	local zu = U.bild("I_Kreuz", { Size = UDim2.fromOffset(54, 54), Position = UDim2.new(1, -44, 0, -12), ZIndex = 23, Parent = f }, "ImageButton")
	druckEffekt(zu)
	zu.Activated:Connect(function() f.Visible = false end)
	local inhalt = neu("ScrollingFrame", { Size = UDim2.new(1, -40, 1, -100), Position = UDim2.fromOffset(20, 64), BackgroundTransparency = 1, ScrollBarThickness = 8, ScrollBarImageColor3 = U.BRAUN, AutomaticCanvasSize = Enum.AutomaticSize.Y, CanvasSize = UDim2.new(), ZIndex = 21, Parent = f }, {
		neu("UIPadding", { PaddingTop = UDim.new(0, 4), PaddingLeft = UDim.new(0, 4) }),
		neu("UIListLayout", { Padding = UDim.new(0, 8), SortOrder = Enum.SortOrder.LayoutOrder }),
	})
	return f, inhalt
end

-- ===== Rucksack-Leiste =====
U.rahmen("PilleHolz", { Size = UDim2.fromOffset(10 * 74 + 40, 98), Position = UDim2.new(0.5, -(10 * 74 + 40) / 2, 1, -104), Parent = gui })
local leiste = neu("Frame", { Size = UDim2.fromOffset(10 * 74 + 8, 82), Position = UDim2.new(0.5, -(10 * 74 + 8) / 2, 1, -96), BackgroundTransparency = 1, ZIndex = 2, Parent = gui }, {
	ecke(14), neu("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, SortOrder = Enum.SortOrder.LayoutOrder, Padding = UDim.new(0, 4), HorizontalAlignment = Enum.HorizontalAlignment.Center, VerticalAlignment = Enum.VerticalAlignment.Center }),
})
local rucksackTitel = text({ Size = UDim2.fromOffset(300, 28), Position = UDim2.new(0.5, -150, 1, -134), Text = "Rucksack 0/10", RandDicke = 3, Parent = gui })
U.icon("Rucksack", { Size = UDim2.fromOffset(40, 40), Position = UDim2.new(0.5, -128, 1, -142), Parent = gui })
local menue -- kleines Aktions-Menue
local function menueZu()
	if menue then menue:Destroy(); menue = nil end
end

local function tierAktionMenue(tier, ueber)
	menueZu()
	local art = D.Tiere[tier.art]
	menue = neu("Frame", { Size = UDim2.fromOffset(230, 214), Position = UDim2.new(0, ueber.AbsolutePosition.X - 75, 0, ueber.AbsolutePosition.Y - 184), BackgroundTransparency = 1, ZIndex = 30, Parent = gui })
	U.rahmen("KarteGrau", { Size = UDim2.fromScale(1, 1), ZIndex = 30, Parent = menue })
	text({ Size = UDim2.new(1, -10, 0, 30), Position = UDim2.fromOffset(5, 4), Text = art.name, TextColor3 = D.Seltenheit[art.selten].farbe, ZIndex = 31, Parent = menue })
	local a = knopf({ Size = UDim2.new(1, -16, 0, 44), Position = UDim2.fromOffset(8, 40), Text = if tier.gehege then "Raus aus dem Gehege" else "Ins Gehege", ZIndex = 31, Parent = menue }, rgb(90, 200, 110))
	local v = knopf({ Size = UDim2.new(1, -16, 0, 44), Position = UDim2.fromOffset(8, 94), Text = if tier.gesperrt then "Gesperrt" else "Verkaufen $" .. D.format(D.verkaufspreis(tier)), ZIndex = 31, Parent = menue }, if tier.gesperrt then rgb(150, 150, 160) else rgb(240, 150, 60))
	local inHand = spieler:GetAttribute("Hand") == tier.id
	local h = knopf({ Size = UDim2.new(1, -16, 0, 44), Position = UDim2.fromOffset(8, 148), Text = if inHand then "Weglegen" else "In die Hand", ZIndex = 31, Parent = menue }, rgb(80, 170, 255))
	h.Visible = not tier.gehege
	a.Activated:Connect(function() R.TierAktion:FireServer(tier.id, if tier.gehege then "raus" else "gehege"); menueZu() end)
	v.Activated:Connect(function()
		if tier.gesperrt then return end
		R.TierAktion:FireServer(tier.id, "verkaufen")
		menueZu()
	end)
	h.Activated:Connect(function() R.Halten:FireServer(if inHand then 0 else tier.id); menueZu() end)
end

local function tierKachel(tier, parent, groesse)
	local art = D.Tiere[tier.art]
	local farbe = D.Seltenheit[art.selten].farbe
	local k = neu("TextButton", { Size = groesse, BackgroundTransparency = 1, Text = "", AutoButtonColor = false, Parent = parent })
	U.bild(U.KARTE[art.selten], { Size = UDim2.fromScale(1, 1), ImageColor3 = U.KARTE_TON[art.selten] or rgb(255, 255, 255), ZIndex = 0, Parent = k })
	druckEffekt(k)
	-- 3D-Vorschau
	local vp = neu("ViewportFrame", { Size = UDim2.new(1, 0, 0.72, 0), BackgroundTransparency = 1, Parent = k })
	local m = TM.bauen(tier.art, tier.groesse, tier.material, tier.id)
	if m then
		m:PivotTo(CFrame.Angles(0, math.rad(-25), 0))
		m.Parent = vp
		local h = TM.hoehe(m)
		local vc = Instance.new("Camera")
		vc.FieldOfView = 40
		local dist = math.max(h, m:GetExtentsSize().Z, m:GetExtentsSize().X) * 1.35
		vc.CFrame = CFrame.lookAt(Vector3.new(dist * 0.35, h * 0.75, -dist), Vector3.new(0, h * 0.45, 0))
		vc.Parent = vp
		vp.CurrentCamera = vc
	end
	text({ Size = UDim2.new(1, -8, 0.26, 0), Position = UDim2.new(0, 4, 0.7, 0), Text = "$" .. D.format(D.einkommen(tier)) .. "/s", TextColor3 = rgb(120, 255, 120), Parent = k })
	if (tier.groesse or 1) > 1 then
		text({ Size = UDim2.new(0.9, 0, 0.24, 0), Position = UDim2.new(0.05, 0, 0, 2), Text = D.Groessen[tier.groesse].name, TextColor3 = rgb(255, 190, 40), ZIndex = k.ZIndex + 2, Parent = k })
	end
	return k
end

local rucksackIds = {} -- Platz 1..10 -> Tier-Id (fuer die Tasten 1-0)
local function rucksackZeichnen()
	for _, c in leiste:GetChildren() do
		if c:IsA("GuiObject") then c:Destroy() end
	end
	table.clear(rucksackIds)
	local hand = spieler:GetAttribute("Hand") or 0
	local n = 0
	for _, t in status.Tiere do
		if not t.gehege and t.id < versteckAb then
			n += 1
			rucksackIds[n] = t.id
			local k = tierKachel(t, leiste, UDim2.fromOffset(70, 70))
			k.LayoutOrder = n
			k.Activated:Connect(function() tierAktionMenue(t, k) end)
			text({ Size = UDim2.fromOffset(18, 18), Position = UDim2.fromOffset(-5, -7), Text = tostring(n % 10), TextColor3 = U.CREME, RandDicke = 2, ZIndex = k.ZIndex + 4, Parent = k }) -- Taste
			if t.gesperrt then -- gesperrt: kleines Schloss unten links
				U.icon("Schloss", { Size = UDim2.fromOffset(22, 22), Position = UDim2.new(0, -4, 1, -30), ZIndex = k.ZIndex + 4, Parent = k })
			end
			if t.id == hand then -- Tier in der Hand: goldener Rahmen + Pfoten-Abzeichen
				neu("Frame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = k.ZIndex + 2, Parent = k }, { ecke(12), rand(4, rgb(255, 200, 40)) })
				U.icon("Pfote", { Size = UDim2.fromOffset(26, 26), Position = UDim2.new(1, -18, 0, -10), ZIndex = k.ZIndex + 4, Parent = k })
			end
		end
	end
	for i = n + 1, D.RUCKSACK do
		neu("Frame", { Size = UDim2.fromOffset(70, 70), BackgroundColor3 = U.CREME, BackgroundTransparency = 0.55, LayoutOrder = i, Parent = leiste }, { ecke(12), rand(2, rgb(150, 95, 50)) })
	end
	rucksackTitel.Text = "Rucksack " .. n .. "/" .. D.RUCKSACK
end
spieler:GetAttributeChangedSignal("Hand"):Connect(function() rucksackZeichnen() end)
-- Tier in der Hand: Arme nach vorn. Jeder Client fuer alle Figuren mit "HandTier" (vom Server angebaut),
-- in PreSimulation = nach der Animation, damit Lauf-/Stand-Animation die Arme nicht wieder runterzieht.
local HALTE_ARME = { RightShoulder = 1, LeftShoulder = -1 } -- R15 (Motor6D oder neue AnimationConstraint-Gelenke)
RunService.PreSimulation:Connect(function()
	for _, pl in Players:GetPlayers() do
		local c = pl.Character
		if c and c:FindFirstChild("HandTier") then
			for name, seite in HALTE_ARME do
				local j = c:FindFirstChild(name, true)
				if j and (j:IsA("Motor6D") or j:IsA("AnimationConstraint")) then
					j.Transform = CFrame.fromEulerAnglesYXZ(math.rad(80), math.rad(16 * seite), 0)
				end
			end
		end
	end
end)
-- Tasten 1-0: Tier aus dem Rucksack in die Hand nehmen / weglegen
local ZIFFERN = { Enum.KeyCode.One, Enum.KeyCode.Two, Enum.KeyCode.Three, Enum.KeyCode.Four, Enum.KeyCode.Five, Enum.KeyCode.Six, Enum.KeyCode.Seven, Enum.KeyCode.Eight, Enum.KeyCode.Nine, Enum.KeyCode.Zero }
UIS.InputBegan:Connect(function(i, verarbeitet)
	if verarbeitet then return end
	local platz = table.find(ZIFFERN, i.KeyCode)
	local id = platz and rucksackIds[platz]
	if id then R.Halten:FireServer(if spieler:GetAttribute("Hand") == id then 0 else id) end
end)

-- ===== Fenster: Meine Tiere =====
local tierFenster, tierInhalt = fenster("Meine Tiere", 560, 520)
local besteKnopf = knopf({ Size = UDim2.fromOffset(230, 50), Position = UDim2.new(0, 22, 1, -64), Text = "Beste aufstellen", ZIndex = 21, Parent = tierFenster }, rgb(90, 200, 110))
local gehegeZaehler = text({ Size = UDim2.fromOffset(170, 34), Position = UDim2.new(1, -196, 1, -58), Text = "Gehege 0/6", ZIndex = 21, Parent = tierFenster })
U.icon("Zaun", { Size = UDim2.fromOffset(44, 44), Position = UDim2.new(1, -240, 1, -64), ZIndex = 22, Parent = tierFenster })
besteKnopf.Activated:Connect(function() R.BesteAufstellen:FireServer() end)

local function tierFensterZeichnen()
	for _, c in tierInhalt:GetChildren() do
		if c:IsA("GuiObject") then c:Destroy() end
	end
	local imGehege = 0
	local liste = {}
	for _, t in status.Tiere do
		if t.id < versteckAb then table.insert(liste, t) end
		if t.gehege then imGehege += 1 end
	end
	table.sort(liste, function(a, b)
		if a.gehege ~= b.gehege then return a.gehege end
		return D.einkommen(a) > D.einkommen(b)
	end)
	for i, t in liste do
		local art = D.Tiere[t.art]
		local z = neu("Frame", { Size = UDim2.new(1, -14, 0, 74), BackgroundTransparency = 1, LayoutOrder = i, ZIndex = 21, Parent = tierInhalt })
		U.rahmen("KarteGrau", { Size = UDim2.fromScale(1, 1), ImageColor3 = if t.gehege then rgb(200, 255, 200) else rgb(255, 255, 255), ZIndex = 21, Parent = z })
		local k = tierKachel(t, z, UDim2.fromOffset(62, 62))
		k.Position = UDim2.fromOffset(6, 6)
		k.ZIndex = 22
		text({ Size = UDim2.new(0.38, 0, 0, 30), Position = UDim2.fromOffset(74, 6), Text = art.name, TextColor3 = D.Seltenheit[art.selten].farbe, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 22, Parent = z })
		text({ Size = UDim2.new(0.45, 0, 0, 24), Position = UDim2.fromOffset(74, 38), Text = (if t.gehege then "Im Gehege · " else "Rucksack · ") .. "$" .. D.format(D.einkommen(t)) .. "/s", TextColor3 = U.BRAUN, TextXAlignment = Enum.TextXAlignment.Left, RandDicke = 0, ZIndex = 22, Parent = z })
		local a = knopf({ Size = UDim2.fromOffset(100, 40), Position = UDim2.new(1, -214, 0, 15), Text = if t.gehege then "RAUS" else "GEHEGE", ZIndex = 22, Parent = z }, rgb(90, 200, 110))
		local v = knopf({ Size = UDim2.fromOffset(100, 40), Position = UDim2.new(1, -108, 0, 15), Text = if t.gesperrt then "GESPERRT" else "VERKAUFEN", ZIndex = 22, Parent = z }, if t.gesperrt then rgb(150, 150, 160) else rgb(240, 150, 60))
		a.Activated:Connect(function() R.TierAktion:FireServer(t.id, if t.gehege then "raus" else "gehege") end)
		v.Activated:Connect(function() if not t.gesperrt then R.TierAktion:FireServer(t.id, "verkaufen") end end)
	end
	gehegeZaehler.Text = "Gehege " .. imGehege .. "/" .. status.Plaetze
end

-- ===== Fenster: Verkaufsladen ("Haendlertheke") + Seifenladen ("Alchemisten-Regal") =====
-- Design nach Konzepte/laden-verkaufen.webp und Konzepte/laden-seifen.webp.
-- Verkaufen: nur Tiere aus dem Rucksack; Schloss sperrt ein Tier gegen versehentliches Verkaufen (auch bei "Alle verkaufen").
local verkaufFenster, verkaufZeichnen, seifenFenster, seifenZeichnen
do
	local GOLD, GOLD_D = rgb(242, 192, 82), rgb(150, 100, 30)
	local DUNKEL = rgb(72, 40, 24)
	local HOLZ_H, HOLZ_D = rgb(150, 86, 46), rgb(98, 54, 30)
	local PAPIER, PAPIER_D = rgb(252, 242, 218), rgb(230, 210, 170)
	local TEXT_D = rgb(74, 44, 26)
	local TITEL_GOLD = rgb(255, 224, 150)
	local SELTEN_FARBE = {
		Gewoehnlich = rgb(150, 150, 150), Ungewoehnlich = rgb(105, 170, 75), Selten = rgb(80, 140, 215),
		Episch = rgb(140, 90, 210), Legendaer = rgb(215, 160, 45), Mythisch = rgb(190, 170, 235),
	}
	local GROESSE_NAME = { "Normal", "Groß", "Riesig" }

	local function verlauf(a, b, rot) return neu("UIGradient", { Color = ColorSequence.new(a, b), Rotation = rot or 90 }) end
	local function kasten(props, r, dicke, farbe, a, b)
		props.BackgroundColor3 = props.BackgroundColor3 or rgb(255, 255, 255)
		props.BorderSizePixel = 0
		local k = { ecke(r) }
		if dicke and dicke > 0 then table.insert(k, rand(dicke, farbe)) end
		if a then table.insert(k, verlauf(a, b or a)) end
		return neu("Frame", props, k)
	end
	local function raute(parent, x, y, g) -- kleine Gold-Raute als Schmuck
		local r = kasten({ Size = UDim2.fromOffset(g, g), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(x, y), Rotation = 45, BackgroundColor3 = GOLD, Parent = parent }, 2, 2, GOLD_D)
		return r
	end

	local function platzFuerIcon(b, links) -- Knopf-Beschriftung rechts neben ein Icon schieben
		local l = b:FindFirstChild("Beschriftung")
		if l then l.Position = UDim2.new(0, links, 0.17, 0); l.Size = UDim2.new(1, -links - 14, 0.58, 0) end
	end

	-- Grundgeruest: Holzrahmen + Goldecken + Titelschild + Schliessen-Knopf; waechst mit dem Bildschirm wie der Index
	local function ladenFenster(name, titel, icon, B, H)
		local f = neu("Frame", { Name = name, Size = UDim2.fromOffset(B, H), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.52), BackgroundTransparency = 1, Visible = false, ZIndex = 20, Parent = gui })
		local skala = neu("UIScale", { Parent = f })
		local function skalieren()
			local v = cam.ViewportSize
			skala.Scale = math.clamp(math.min(v.X * 0.72 / (B + 80), v.Y * 0.74 / (H + 90)), 0.4, 2)
		end
		cam:GetPropertyChangedSignal("ViewportSize"):Connect(skalieren)
		skalieren()
		kasten({ Name = "Holz", Size = UDim2.fromScale(1, 1), Parent = f }, 24, 5, DUNKEL, HOLZ_H, HOLZ_D)
		-- Goldecken mit Niete
		for _, p in { { 0, 0 }, { 1, 0 }, { 0, 1 }, { 1, 1 } } do
			local e = kasten({ Size = UDim2.fromOffset(46, 46), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(p[1], p[1] == 0 and 14 or -14, p[2], p[2] == 0 and 14 or -14), ZIndex = 6, Parent = f }, 10, 3, GOLD_D, rgb(255, 220, 120), rgb(214, 156, 50))
			kasten({ Size = UDim2.fromOffset(10, 10), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), BackgroundColor3 = GOLD_D, Parent = e }, 5)
		end
		-- Titelschild: dunkles Holz, Goldrand, goldene Schrift
		local tb = math.min(B * 0.6, 560)
		local schild = kasten({ Size = UDim2.fromOffset(tb, 78), AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, -44), ZIndex = 8, Parent = f }, 16, 4, GOLD, rgb(112, 64, 36), rgb(66, 36, 20))
		kasten({ Size = UDim2.new(1, -14, 1, -14), Position = UDim2.fromOffset(7, 7), BackgroundTransparency = 1, Parent = schild }, 11, 2, GOLD_D)
		raute(schild, 18, 39, 12)
		raute(schild, tb - 18, 39, 12)
		U.icon(icon, { Size = UDim2.fromOffset(58, 58), Position = UDim2.fromOffset(34, 10), ZIndex = 2, Parent = schild })
		text({ Size = UDim2.new(1, -150, 0, 50), Position = UDim2.fromOffset(100, 14), Text = titel, TextColor3 = TITEL_GOLD, RandDicke = 3, ZIndex = 2, Parent = schild })
		local zu = U.bild("I_Kreuz", { Size = UDim2.fromOffset(68, 68), Position = UDim2.new(1, -46, 0, -30), ZIndex = 12, Parent = f }, "ImageButton")
		druckEffekt(zu)
		zu.Activated:Connect(function() f.Visible = false end)
		return f
	end

	-- Tier-Portraet: Seltenheits-Rahmen + 3D-Modell
	local function portraet(t, parent, g)
		local art = D.Tiere[t.art]
		local farbe = SELTEN_FARBE[art.selten] or SELTEN_FARBE.Gewoehnlich
		local p = kasten({ Size = UDim2.fromOffset(g, g), BackgroundColor3 = farbe:Lerp(rgb(255, 255, 255), 0.72), Parent = parent }, 12, 4, farbe)
		local vp = neu("ViewportFrame", { Size = UDim2.new(1, -6, 1, -6), Position = UDim2.fromOffset(3, 3), BackgroundTransparency = 1, Parent = p })
		local m = TM.bauen(t.art, t.groesse, t.material, t.id)
		if m then
			m:PivotTo(CFrame.Angles(0, math.rad(-25), 0))
			m.Parent = vp
			local h = TM.hoehe(m)
			local ex = m:GetExtentsSize()
			local vc = Instance.new("Camera")
			vc.FieldOfView = 40
			local dist = math.max(h, ex.Z, ex.X) * 1.3
			vc.CFrame = CFrame.lookAt(Vector3.new(dist * 0.35, h * 0.7, -dist), Vector3.new(0, h * 0.45, 0))
			vc.Parent = vp
			vp.CurrentCamera = vc
		end
		return p
	end

	-- ===================== Verkaufsladen =====================
	do
		local B, H = 1000, 640
		local f = ladenFenster("VerkaufLaden", "TIERE VERKAUFEN", "Geldsack", B, H)
		verkaufFenster = f
		-- Markise: rot-cremefarbene Streifen mit Bogen-Kante
		local markise = neu("Frame", { Size = UDim2.fromOffset(B + 40, 96), Position = UDim2.fromOffset(-20, -60), BackgroundTransparency = 1, ZIndex = 2, Parent = f })
		local N = 14
		local sw = (B + 40) / N
		for i = 0, N - 1 do
			local farbe = if i % 2 == 0 then rgb(176, 52, 46) else rgb(244, 226, 196)
			local s = neu("Frame", { Size = UDim2.fromOffset(math.ceil(sw), 74), Position = UDim2.fromOffset(math.floor(i * sw), 0), BackgroundColor3 = farbe, BorderSizePixel = 0, Parent = markise }, { verlauf(rgb(255, 255, 255), rgb(205, 190, 180)) })
			kasten({ Size = UDim2.fromOffset(math.ceil(sw), 30), Position = UDim2.fromOffset(math.floor(i * sw), 62), BackgroundColor3 = farbe, Parent = markise }, 15, 0, nil, rgb(225, 210, 200), rgb(190, 175, 165))
			if i == 0 then neu("UICorner", { CornerRadius = UDim.new(0, 14), Parent = s }) end
		end
		neu("Frame", { Size = UDim2.new(1, 0, 0, 8), BackgroundColor3 = rgb(120, 34, 30), BorderSizePixel = 0, Parent = markise }, { ecke(4) })
		-- Laternen links und rechts
		for _, seite in { -1, 1 } do
			local x = if seite < 0 then -34 else B + 4
			local l = neu("Frame", { Size = UDim2.fromOffset(30, 120), Position = UDim2.fromOffset(x, 170), BackgroundTransparency = 1, ZIndex = 3, Parent = f })
			neu("Frame", { Size = UDim2.fromOffset(4, 36), Position = UDim2.fromOffset(13, 0), BackgroundColor3 = rgb(50, 36, 28), BorderSizePixel = 0, Parent = l })
			local k = kasten({ Size = UDim2.fromOffset(30, 46), Position = UDim2.fromOffset(0, 34), BackgroundColor3 = rgb(60, 42, 30), Parent = l }, 6, 2, rgb(30, 20, 14))
			kasten({ Size = UDim2.new(1, -10, 1, -12), Position = UDim2.fromOffset(5, 6), Parent = k }, 4, 0, nil, rgb(255, 236, 150), rgb(255, 176, 60))
		end
		-- Kopfzeile: Rucksack-Wert + Alle verkaufen
		local wertBox = kasten({ Size = UDim2.fromOffset(400, 66), Position = UDim2.fromOffset(44, 72), ZIndex = 4, Parent = f }, 14, 3, GOLD_D, PAPIER, PAPIER_D)
		U.icon("Muenze", { Size = UDim2.fromOffset(54, 54), Position = UDim2.fromOffset(12, 6), Parent = wertBox })
		text({ Size = UDim2.fromOffset(150, 30), Position = UDim2.fromOffset(74, 18), Text = "Rucksack-Wert:", TextColor3 = TEXT_D, RandDicke = 0, TextXAlignment = Enum.TextXAlignment.Left, Parent = wertBox })
		local wertText = text({ Size = UDim2.fromOffset(160, 40), Position = UDim2.fromOffset(230, 13), Text = "$0", TextColor3 = TEXT_D, RandDicke = 0, TextXAlignment = Enum.TextXAlignment.Left, Parent = wertBox })
		local alleKnopf = knopf({ Size = UDim2.fromOffset(410, 72), Position = UDim2.new(1, -454, 0, 69), Text = "ALLE VERKAUFEN (0)", ZIndex = 4, Parent = f }, rgb(90, 200, 110))
		platzFuerIcon(alleKnopf, 78)
		U.icon("Geldsack", { Size = UDim2.fromOffset(48, 48), Position = UDim2.fromOffset(26, 9), ZIndex = 6, Parent = alleKnopf })
		-- Liste auf Pergament
		local blatt = kasten({ Size = UDim2.new(1, -72, 1, -248), Position = UDim2.fromOffset(36, 156), ZIndex = 4, Parent = f }, 14, 3, GOLD_D, PAPIER, PAPIER_D)
		local liste = neu("ScrollingFrame", { Size = UDim2.new(1, -16, 1, -16), Position = UDim2.fromOffset(8, 8), BackgroundTransparency = 1, BorderSizePixel = 0, ScrollBarThickness = 10, ScrollBarImageColor3 = rgb(170, 120, 60), AutomaticCanvasSize = Enum.AutomaticSize.Y, CanvasSize = UDim2.new(), Parent = blatt }, {
			neu("UIPadding", { PaddingTop = UDim.new(0, 4), PaddingLeft = UDim.new(0, 4), PaddingRight = UDim.new(0, 18), PaddingBottom = UDim.new(0, 4) }),
			neu("UIListLayout", { Padding = UDim.new(0, 8), SortOrder = Enum.SortOrder.LayoutOrder }),
		})
		-- Fusszeile: Holzschild mit Hinweis
		local fuss = kasten({ Size = UDim2.fromOffset(600, 54), AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 1, -76), ZIndex = 4, Parent = f }, 14, 3, GOLD, rgb(112, 64, 36), rgb(70, 38, 22))
		raute(fuss, 26, 27, 14)
		raute(fuss, 574, 27, 14)
		local hinweis = text({ Size = UDim2.new(1, -90, 0, 30), Position = UDim2.fromOffset(45, 12), Text = "", TextColor3 = rgb(255, 238, 205), RandDicke = 2, Parent = fuss })
		local HINWEIS = "Gesperrte Tiere werden nie verkauft."

		local alleSicher = false -- zweiter Klick bestaetigt
		local sicherZaehler = 0
		local alleIds = {}
		local function alleZuruecksetzen()
			alleSicher = false
			alleKnopf.BackgroundColor3 = if #alleIds > 0 then rgb(90, 200, 110) else rgb(150, 150, 160)
			alleKnopf.Text = "ALLE VERKAUFEN (" .. #alleIds .. ")"
			hinweis.Text = HINWEIS
			hinweis.TextColor3 = rgb(255, 238, 205)
		end

		verkaufZeichnen = function()
			for _, c in liste:GetChildren() do
				if c:IsA("GuiObject") then c:Destroy() end
			end
			table.clear(alleIds)
			local tiere = {}
			local wert = 0
			for _, t in status.Tiere do
				if not t.gehege and t.id < versteckAb then
					table.insert(tiere, t)
					if not t.gesperrt then
						wert += D.verkaufspreis(t)
						table.insert(alleIds, t.id)
					end
				end
			end
			table.sort(tiere, function(a, b) return D.verkaufspreis(a) > D.verkaufspreis(b) end)
			wertText.Text = "$" .. D.format(wert)
			alleZuruecksetzen()
			if #tiere == 0 then
				text({ Size = UDim2.new(1, 0, 0, 44), Text = "Dein Rucksack ist leer – puste ein paar Blasen!", TextColor3 = TEXT_D, RandDicke = 0, LayoutOrder = 1, Parent = liste })
				return
			end
			for i, t in tiere do
				local art = D.Tiere[t.art]
				local farbe = SELTEN_FARBE[art.selten] or SELTEN_FARBE.Gewoehnlich
				local z = kasten({ Size = UDim2.new(1, 0, 0, 96), BackgroundColor3 = if t.gesperrt then rgb(226, 208, 176) else rgb(255, 249, 234), LayoutOrder = i, Parent = liste }, 12, 2, rgb(214, 186, 140))
				local p = portraet(t, z, 82)
				p.Position = UDim2.fromOffset(8, 7)
				text({ Size = UDim2.fromOffset(270, 36), Position = UDim2.fromOffset(104, 8), Text = art.name, TextColor3 = TEXT_D, RandDicke = 0, TextXAlignment = Enum.TextXAlignment.Left, Parent = z })
				local tag = text({ Size = UDim2.fromOffset(0, 28), AutomaticSize = Enum.AutomaticSize.X, Position = UDim2.fromOffset(104, 54), TextScaled = false, TextSize = 19, Text = D.Seltenheit[art.selten].name .. "  •  Größe: " .. GROESSE_NAME[t.groesse or 1], TextColor3 = TEXT_D, RandDicke = 0, BackgroundTransparency = 0, BackgroundColor3 = farbe:Lerp(rgb(255, 255, 255), 0.6), Parent = z })
				ecke(14).Parent = tag
				neu("UIPadding", { PaddingLeft = UDim.new(0, 12), PaddingRight = UDim.new(0, 12), Parent = tag })
				-- Trennlinien
				for _, x in { -500, -300 } do
					neu("Frame", { Size = UDim2.fromOffset(2, 64), Position = UDim2.new(1, x, 0, 16), BackgroundColor3 = rgb(214, 186, 140), BorderSizePixel = 0, Parent = z })
				end
				-- Preis
				U.icon("Muenze", { Size = UDim2.fromOffset(46, 46), Position = UDim2.new(1, -488, 0, 25), ImageTransparency = if t.gesperrt then 0.3 else 0, Parent = z })
				text({ Size = UDim2.fromOffset(160, 40), Position = UDim2.new(1, -436, 0, 28), Text = "$" .. D.format(D.verkaufspreis(t)), TextColor3 = TEXT_D, RandDicke = 0, TextXAlignment = Enum.TextXAlignment.Left, Parent = z })
				-- Schloss-Knopf: offen = hell, gesperrt = dunkel mit Gold
				local schloss = neu("TextButton", { Size = UDim2.fromOffset(92, 54), Position = UDim2.new(1, -288, 0, 21), Text = "", AutoButtonColor = false, BackgroundColor3 = if t.gesperrt then rgb(96, 64, 40) else rgb(240, 230, 210), BorderSizePixel = 0, Parent = z }, {
					ecke(27), rand(3, if t.gesperrt then GOLD else rgb(150, 128, 100)),
				})
				U.icon("Schloss", { Size = UDim2.fromOffset(38, 38), Position = UDim2.fromOffset(27, 8), ImageTransparency = if t.gesperrt then 0 else 0.45, ImageColor3 = if t.gesperrt then rgb(255, 210, 80) else rgb(150, 150, 160), Parent = schloss })
				druckEffekt(schloss)
				schloss.Activated:Connect(function() R.TierAktion:FireServer(t.id, "sperren") end)
				local v = knopf({ Size = UDim2.fromOffset(176, 60), Position = UDim2.new(1, -186, 0, 18), Text = if t.gesperrt then "GESPERRT" else "VERKAUFEN", Parent = z }, if t.gesperrt then rgb(150, 150, 160) else rgb(240, 130, 40))
				v.Activated:Connect(function()
					if not t.gesperrt then R.TierAktion:FireServer(t.id, "verkaufen") end
				end)
			end
		end

		alleKnopf.Activated:Connect(function()
			if #alleIds == 0 then return end
			if not alleSicher then
				alleSicher = true
				alleKnopf.BackgroundColor3 = rgb(240, 150, 60)
				alleKnopf.Text = "SICHER?"
				hinweis.Text = #alleIds .. (if #alleIds == 1 then " Tier" else " Tiere") .. " verkaufen? Nochmal auf SICHER? tippen"
				hinweis.TextColor3 = rgb(255, 170, 120)
				sicherZaehler += 1
				local merk = sicherZaehler
				task.delay(3, function() -- ohne zweiten Klick nach 3 s zurueck
					if alleSicher and sicherZaehler == merk then alleZuruecksetzen() end
				end)
				return
			end
			R.AlleVerkaufen:FireServer(table.clone(alleIds))
			alleZuruecksetzen()
		end)
	end

	-- ===================== Seifenladen =====================
	do
		local n = #D.Seifen
		local SP = math.min(4, n) -- Karten pro Regalbrett
		local REIHEN = math.ceil(n / SP)
		local KB, KH, LUECKE, REIHE_H = 210, 300, 26, 330
		local B = math.max(760, SP * KB + (SP - 1) * LUECKE + 140)
		local SICHTBAR = math.min(REIHEN, 2) -- so viele Bretter sichtbar, Rest per Scrollen
		local H = 110 + SICHTBAR * REIHE_H + 120
		local f = ladenFenster("SeifenLaden", "SEIFENLADEN", "Stab", B, H)
		seifenFenster = f
		-- Rueckwand des Regals
		kasten({ Size = UDim2.new(1, -60, 1, -200), Position = UDim2.fromOffset(30, 70), ZIndex = 2, Parent = f }, 14, 3, DUNKEL, rgb(92, 52, 30), rgb(62, 34, 20))
		-- Regal zum Scrollen (Bretter + Karten), x-Koordinaten darin = Fenster-x minus 20
		local regal = neu("ScrollingFrame", { Size = UDim2.fromOffset(B - 40, SICHTBAR * REIHE_H + 8), Position = UDim2.fromOffset(20, 66), BackgroundTransparency = 1, BorderSizePixel = 0, ScrollBarThickness = 10, ScrollBarImageColor3 = GOLD, CanvasSize = UDim2.fromOffset(0, REIHEN * REIHE_H + 10), ScrollingDirection = Enum.ScrollingDirection.Y, ZIndex = 3, Parent = f })
		for r = 1, REIHEN do
			local y = r * REIHE_H - 10
			kasten({ Size = UDim2.new(1, -14, 0, 20), Position = UDim2.fromOffset(0, y), Parent = regal }, 5, 2, DUNKEL, rgb(176, 108, 60), rgb(118, 66, 34))
			for _, x in { 40, B - 110 } do
				kasten({ Size = UDim2.fromOffset(24, 26), Position = UDim2.fromOffset(x, y + 14), Parent = regal }, 5, 2, GOLD_D, rgb(255, 220, 120), rgb(214, 156, 50))
			end
		end
		-- Geld-Schild unten mit tuerkisen Leuchtleisten
		local geldSchild = kasten({ Size = UDim2.fromOffset(330, 70), AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 1, -100), ZIndex = 5, Parent = f }, 16, 4, GOLD, rgb(112, 64, 36), rgb(66, 36, 20))
		U.icon("Muenze", { Size = UDim2.fromOffset(56, 56), Position = UDim2.fromOffset(26, 7), Parent = geldSchild })
		local geldLabel = text({ Size = UDim2.new(1, -110, 0, 46), Position = UDim2.fromOffset(90, 12), Text = "$0", TextColor3 = rgb(255, 238, 205), RandDicke = 3, Parent = geldSchild })
		for _, seite in { -1, 1 } do
			local leiste = kasten({ Size = UDim2.fromOffset(170, 12), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, seite * 270, 1, -65), BackgroundColor3 = rgb(90, 235, 230), ZIndex = 5, Parent = f }, 6, 2, rgb(30, 120, 130))
			neu("UIGradient", { Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5), NumberSequenceKeypoint.new(0.5, 0), NumberSequenceKeypoint.new(1, 0.5) }), Parent = leiste })
			raute(f, B / 2 + seite * 180, H - 65, 16).ZIndex = 6
		end
		local function geldZeigen() geldLabel.Text = "$" .. D.format(spieler:GetAttribute("Geld") or 0) end
		spieler:GetAttributeChangedSignal("Geld"):Connect(function() if f.Visible then geldZeigen() end end)
		-- schwebende Blasen als Deko
		for _, b in { { -40, 150, 56 }, { -20, 250, 34 }, { B - 10, 190, 60 }, { B + 6, 300, 36 } } do
			local bl = U.icon("Blase", { Size = UDim2.fromOffset(b[3], b[3]), Position = UDim2.fromOffset(b[1], b[2]), ImageTransparency = 0.15, ZIndex = 9, Parent = f })
			TweenService:Create(bl, TweenInfo.new(1.6 + b[3] / 40, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Position = UDim2.fromOffset(b[1], b[2] - 14) }):Play()
		end
		local dyn = neu("Frame", { Size = UDim2.new(1, 0, 0, REIHEN * REIHE_H + 10), BackgroundTransparency = 1, ZIndex = 2, Parent = regal })

		local function chip(parent, x, icon, wert, farbe)
			local c = kasten({ Size = UDim2.fromOffset(88, 36), Position = UDim2.fromOffset(x, 0), BackgroundColor3 = rgb(236, 224, 198), Parent = parent }, 8, 2, rgb(196, 170, 128))
			U.icon(icon, { Size = UDim2.fromOffset(28, 28), Position = UDim2.fromOffset(5, 4), Parent = c })
			text({ Size = UDim2.fromOffset(50, 26), Position = UDim2.fromOffset(35, 5), Text = wert, TextColor3 = farbe, RandDicke = 0, TextXAlignment = Enum.TextXAlignment.Left, Parent = c })
		end

		seifenZeichnen = function()
			geldZeigen()
			dyn:ClearAllChildren()
			local geld = spieler:GetAttribute("Geld") or 0
			for i, s in D.Seifen do
				local reihe, spalte = (i - 1) // SP, (i - 1) % SP
				local inReihe = math.min(SP, n - reihe * SP)
				local x0 = (B - (inReihe * KB + (inReihe - 1) * LUECKE)) / 2
				local hat = status.SeifenBesitz[tostring(i)]
				local an = status.Seife == i
				local genug = geld >= s.preis
				local karte = kasten({ Size = UDim2.fromOffset(KB, KH), Position = UDim2.fromOffset(x0 - 20 + spalte * (KB + LUECKE), reihe * REIHE_H + 14), Parent = dyn }, 14, if an then 5 else 4, if an then GOLD else rgb(120, 72, 40), PAPIER, PAPIER_D)
				if an then -- Gold-Schein + Haken
					kasten({ Size = UDim2.new(1, 18, 1, 18), Position = UDim2.fromOffset(-9, -9), BackgroundColor3 = rgb(255, 210, 80), BackgroundTransparency = 0.55, ZIndex = 0, Parent = karte }, 20)
					U.icon("Haken", { Size = UDim2.fromOffset(52, 52), Position = UDim2.new(1, -40, 0, -14), ZIndex = 4, Parent = karte })
				end
				-- Lichtschein hinter der Flasche in Seifenfarbe
				kasten({ Size = UDim2.fromOffset(120, 120), AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 18), BackgroundColor3 = s.farbe, BackgroundTransparency = 0.55, Parent = karte }, 60)
				U.icon("Seife" .. (s.icon or 1), { Size = UDim2.fromOffset(112, 140), AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 8), ImageTransparency = if hat or genug then 0 else 0.35, ImageColor3 = if hat or genug then rgb(255, 255, 255) else rgb(170, 170, 170), ZIndex = 2, Parent = karte })
				local schild = kasten({ Size = UDim2.new(1, -24, 0, 38), Position = UDim2.fromOffset(12, 152), BackgroundColor3 = rgb(248, 234, 204), ZIndex = 3, Parent = karte }, 10, 2, rgb(190, 150, 100))
				text({ Size = UDim2.new(1, -16, 0, 28), Position = UDim2.fromOffset(8, 5), Text = s.name, TextColor3 = TEXT_D, RandDicke = 0, Parent = schild })
				local chips = neu("Frame", { Size = UDim2.fromOffset(if s.glueck > 0 then 184 else 88, 36), AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 198), BackgroundTransparency = 1, ZIndex = 3, Parent = karte })
				chip(chips, 0, "Weite", "x" .. string.gsub(string.format("%.1f", s.weite), "%.", ","), rgb(40, 110, 190))
				if s.glueck > 0 then chip(chips, 96, "Klee", "+" .. math.floor(s.glueck * 100 + 0.5) .. "%", rgb(50, 140, 50)) end
				local kp = { Size = UDim2.new(1, -24, 0, 54), Position = UDim2.fromOffset(12, 240), ZIndex = 3, Parent = karte }
				if an then
					kp.Text = "AUSGERÜSTET"
					knopf(kp, rgb(150, 150, 160))
				elseif hat then
					kp.Text = "AUSRÜSTEN"
					knopf(kp, rgb(80, 170, 255)).Activated:Connect(function() R.SeifeAusruesten:FireServer(i) end)
				else
					kp.Text = "$" .. D.format(s.preis)
					local b = knopf(kp, if genug then rgb(90, 200, 110) else rgb(150, 150, 160))
					platzFuerIcon(b, 62)
					U.icon(if genug then "Muenze" else "Schloss", { Size = UDim2.fromOffset(38, 38), Position = UDim2.fromOffset(20, 8), ZIndex = 5, Parent = b })
					b.Activated:Connect(function() R.SeifeKaufen:FireServer(i) end)
				end
			end
		end
	end
end
local letzteLeistbar = ""
spieler:GetAttributeChangedSignal("Geld"):Connect(function()
	-- nur neu zeichnen, wenn sich aendert, was man sich leisten kann (sonst gehen Klicks verloren)
	local sig = ""
	for _, s in D.Seifen do sig ..= if (spieler:GetAttribute("Geld") or 0) >= s.preis then "1" else "0" end
	if sig ~= letzteLeistbar then
		letzteLeistbar = sig
		if seifenFenster.Visible then seifenZeichnen() end
	end
end)
R.LadenOeffnen.OnClientEvent:Connect(function(art)
	if art and art ~= "seifen" then return end -- Tiere/Index oeffnet der Handler weiter unten
	seifenZeichnen()
	seifenFenster.Visible = true
	tierFenster.Visible = false
	verkaufFenster.Visible = false
end)

-- ===== Seiten-Knoepfe =====
local SEITEN_ICON = { Tiere = "Rucksack", Seifen = "Seife1", Index = "Buch", Optionen = "Stern" }
local function seitenKnopf(t, y, farbe, f)
	local b = U.bild("R_BlaseRund", { Size = UDim2.fromOffset(80, 80), Position = UDim2.fromOffset(14, (y + 70) / 70 * 100 + 10), Parent = gui.SeitenLeiste }, "ImageButton")
	U.icon(SEITEN_ICON[t] or "Stern", { Size = UDim2.fromScale(0.66, 0.66), Position = UDim2.fromScale(0.17, 0.15), Parent = b })
	text({ Size = UDim2.fromOffset(110, 24), Position = UDim2.new(0.5, -55, 1, -10), Text = t, RandDicke = 3, Parent = b })
	druckEffekt(b)
	b.Activated:Connect(f)
end
seitenKnopf("Tiere", -70, rgb(255, 150, 60), function()
	tierFensterZeichnen()
	tierFenster.Visible = not tierFenster.Visible
	seifenFenster.Visible = false
	verkaufFenster.Visible = false
end)
seitenKnopf("Seifen", 0, rgb(80, 170, 255), function()
	seifenZeichnen()
	seifenFenster.Visible = not seifenFenster.Visible
	tierFenster.Visible = false
	verkaufFenster.Visible = false
end)

rucksackZeichnen()

-- ===== Training =====
local trainFrame = neu("Frame", { Size = UDim2.fromOffset(420, 110), Position = UDim2.new(0.5, -210, 1, -250), BackgroundTransparency = 1, Visible = false, Parent = gui })
local trainTitel = text({ Size = UDim2.new(1, 0, 0, 30), Text = "Tritt auf den Blasebalg!", Parent = trainFrame })
local balkenHG = neu("Frame", { Size = UDim2.new(1, 0, 0, 30), Position = UDim2.fromOffset(0, 34), BackgroundColor3 = rgb(90, 85, 90), Parent = trainFrame }, { ecke(15), rand(4, rgb(130, 72, 30)) })
local balken = neu("Frame", { Size = UDim2.fromScale(0, 1), BackgroundColor3 = rgb(110, 220, 60), Parent = balkenHG }, { ecke(15), neu("UIGradient", { Rotation = 90, Color = ColorSequence.new(rgb(255, 255, 255), rgb(170, 170, 170)) }) })
local balkenText = text({ Size = UDim2.fromScale(1, 1), Text = "", ZIndex = 3, Parent = balkenHG })
local haltKnopf = knopf({ Size = UDim2.fromOffset(140, 40), Position = UDim2.new(0.5, -70, 0, 70), Text = "HALT", Parent = trainFrame }, rgb(235, 70, 70))
haltKnopf.Activated:Connect(function() R.TrainingStop:FireServer() end)

local function trainAnzeige()
	local xp, bed = spieler:GetAttribute("XP") or 0, spieler:GetAttribute("XPBedarf") or 6
	balken.Size = UDim2.fromScale(math.clamp(xp / bed, 0, 1), 1)
	balkenText.Text = "Stufe " .. (spieler:GetAttribute("Stufe") or 1) .. " – " .. D.format(xp) .. "/" .. D.format(bed)
end
spieler:GetAttributeChangedSignal("XP"):Connect(trainAnzeige)
spieler:GetAttributeChangedSignal("Trainiert"):Connect(function()
	trainFrame.Visible = spieler:GetAttribute("Trainiert") == true
	trainAnzeige()
end)

local function meinGrundstueck()
	local nr = spieler:GetAttribute("Grundstueck")
	return nr and Grund:FindFirstChild("Grundstueck" .. nr), nr
end

local function weltZahl(pos, t, farbe)
	local a = neu("Part", { Anchored = true, CanCollide = false, CanQuery = false, Transparency = 1, Size = Vector3.one, CFrame = CFrame.new(pos), Parent = workspace })
	local bb = neu("BillboardGui", { Size = UDim2.fromOffset(160, 50), AlwaysOnTop = true, LightInfluence = 0, Parent = a })
	local l = text({ Size = UDim2.fromScale(1, 1), Text = t, TextColor3 = farbe or rgb(255, 255, 255), Parent = bb })
	TweenService:Create(a, TweenInfo.new(0.9), { CFrame = CFrame.new(pos + Vector3.new(rng:NextNumber(-1.5, 1.5), 4, 0)) }):Play()
	TweenService:Create(l, TweenInfo.new(0.9, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { TextTransparency = 1 }):Play()
	task.delay(0.9, function() a:Destroy() end)
end

-- ===== Trainingsplatz (4 gemeinsame Maschinen; Animation in LadenAnimation.client.lua) =====
local TrainOrdner = Map:WaitForChild("Hub"):WaitForChild("Training", 20)
local function meineMaschine()
	if not TrainOrdner then return nil end
	for _, m in TrainOrdner:GetChildren() do
		if m:GetAttribute("Nutzer") == spieler.UserId then return m end
	end
end
local function freieMaschine(von)
	local beste, ab = nil, math.huge
	if not TrainOrdner then return nil end
	for _, m in TrainOrdner:GetChildren() do
		local k = m:FindFirstChild("TrainKreis")
		local n = m:GetAttribute("Nutzer")
		if k and (n == 0 or n == spieler.UserId) then
			local d = (k.Position - von).Magnitude
			if d < ab then beste, ab = k, d end
		end
	end
	return beste
end

R.TrainingTick.OnClientEvent:Connect(function(plus)
	local m = meineMaschine()
	local k = m and m:FindFirstChild("TrainKreis")
	if k then weltZahl(k.Position + Vector3.new(0, 7, 0), "+" .. D.format(plus) .. " XP", rgb(130, 220, 255)) end
end)

-- Preis-Anzeige am Aufwerten-Schild (nur fuer diesen Spieler)
do
	local schild = TrainOrdner and TrainOrdner:FindFirstChild("AufwertenSchild")
	if schild then
		local bb = neu("BillboardGui", { Size = UDim2.fromOffset(260, 80), StudsOffset = Vector3.new(0, schild.Size.Y / 2 + 2, 0), MaxDistance = 70, LightInfluence = 0, Parent = schild })
		local zeile1 = text({ Size = UDim2.fromScale(1, 0.5), Text = "", Parent = bb })
		local zeile2 = text({ Size = UDim2.fromScale(1, 0.5), Position = UDim2.fromScale(0, 0.5), Text = "", TextColor3 = rgb(255, 220, 80), Parent = bb })
		local function zeigen()
			local st = spieler:GetAttribute("Blasebalg") or 1
			local n = D.Blasebaelge[st + 1]
			if n then
				zeile1.Text = n.name
				zeile2.Text = "$" .. D.format(n.preis) .. " · +" .. n.xp .. " XP"
			else
				zeile1.Text = D.Blasebaelge[st].name
				zeile2.Text = "Höchste Stufe"
			end
		end
		spieler:GetAttributeChangedSignal("Blasebalg"):Connect(zeigen)
		zeigen()
	end
end

local function konfetti()
	local farben = { rgb(255, 120, 170), rgb(255, 215, 60), rgb(120, 220, 255), rgb(140, 255, 140), rgb(200, 150, 255) }
	for i = 1, 40 do
		local x = rng:NextNumber()
		local f = neu("Frame", { Size = UDim2.fromOffset(rng:NextInteger(10, 18), rng:NextInteger(10, 18)), Position = UDim2.new(x, 0, 0, -20), BackgroundColor3 = farben[rng:NextInteger(1, #farben)], Rotation = rng:NextNumber(0, 360), ZIndex = 40, Parent = gui }, { ecke(9) })
		local t = rng:NextNumber(1.5, 2.6)
		TweenService:Create(f, TweenInfo.new(t, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Position = UDim2.new(x + rng:NextNumber(-0.1, 0.1), 0, 1.05, 0), Rotation = f.Rotation + rng:NextNumber(-300, 300) }):Play()
		task.delay(t, function() f:Destroy() end)
	end
end

local function grosserText(t1, t2, farbe)
	local f = neu("Frame", { Size = UDim2.fromOffset(700, 140), Position = UDim2.new(0.5, -350, 0.28, 0), BackgroundTransparency = 1, ZIndex = 35, Parent = gui })
	local a = text({ Size = UDim2.new(1, 0, 0.6, 0), Text = t1, TextColor3 = farbe or rgb(255, 230, 80), ZIndex = 36, RandDicke = 4, Parent = f })
	if t2 and t2 ~= "" then -- Untertitel auf goldenem Band
		U.rahmen("Band", { Size = UDim2.new(0.7, 0, 0.56, 0), Position = UDim2.fromScale(0.15, 0.56), ScaleType = Enum.ScaleType.Stretch, ZIndex = 35, Parent = f })
		text({ Size = UDim2.new(0.5, 0, 0.26, 0), Position = UDim2.fromScale(0.25, 0.6), Text = t2, ZIndex = 36, Parent = f })
	end
	local sc = neu("UIScale", { Scale = 0.3, Parent = f })
	TweenService:Create(sc, TweenInfo.new(0.4, Enum.EasingStyle.Back), { Scale = 1 }):Play()
	task.delay(2.2, function()
		TweenService:Create(sc, TweenInfo.new(0.25), { Scale = 0 }):Play()
		task.wait(0.3)
		f:Destroy()
	end)
	return a
end

R.StufeAuf.OnClientEvent:Connect(function(stufe, plus)
	grosserText("STUFE ERHÖHT!", "Stufe " .. stufe .. " · Pustkraft +" .. string.gsub(string.format("%.1f", plus), "%.0$", ""):gsub("%.", ","))
	konfetti()
end)

-- ===== Effekte fuer Flug / Enthuellung =====
local schwarz = neu("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = rgb(0, 0, 0), BackgroundTransparency = 1, ZIndex = 50, Parent = gui })
local function blende(ziel, zeit)
	local tw = TweenService:Create(schwarz, TweenInfo.new(zeit), { BackgroundTransparency = ziel })
	tw:Play()
	tw.Completed:Wait()
end

-- Vignette (Tier-Augen): Kreise mit dickem Rand
local vignette = neu("Frame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Visible = false, ZIndex = 45, Parent = gui })
for i, e in { { 0.78, 0.82 }, { 0.92, 0.6 }, { 1.06, 0.3 } } do
	neu("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(e[1], e[1]), SizeConstraint = Enum.SizeConstraint.RelativeXX, BackgroundTransparency = 1, ZIndex = 45, Parent = vignette }, {
		ecke(10000), neu("UIStroke", { Thickness = 1400, Color = rgb(0, 0, 0), Transparency = e[2] }),
	})
end

local farbKorrektur = neu("ColorCorrectionEffect", { Name = "BiomFarbe", Parent = Lighting })
local BIOM_TINT = { Wiese = rgb(255, 255, 255), Pilzwald = rgb(215, 205, 255), Sumpf = rgb(220, 235, 210), Wueste = rgb(255, 240, 215), Schnee = rgb(232, 242, 255), Kristall = rgb(215, 200, 255) }

-- Flug-HUD
local flugHUD = neu("Frame", { Size = UDim2.fromOffset(460, 100), Position = UDim2.new(0.5, -230, 0, 50), BackgroundTransparency = 1, Visible = false, Parent = gui })
U.rahmen("PilleBlase", { Size = UDim2.new(0.7, 0, 0.56, 0), Position = UDim2.fromScale(0.15, 0), Parent = flugHUD })
U.rahmen("PilleHolz", { Size = UDim2.new(0.62, 0, 0.36, 0), Position = UDim2.fromScale(0.19, 0.6), Parent = flugHUD })
U.icon("Klee", { Size = UDim2.fromOffset(52, 52), Position = UDim2.new(0.15, -18, 0, 2), ZIndex = 2, Parent = flugHUD })
local flugGlueck = text({ Size = UDim2.new(0.6, 0, 0.44, 0), Position = UDim2.fromScale(0.2, 0.06), Text = "", TextColor3 = rgb(255, 255, 255), RandDicke = 3, ZIndex = 2, Parent = flugHUD })
local function gross(t) -- string.upper kennt keine Umlaute
	return (string.upper(t):gsub("ä", "Ä"):gsub("ö", "Ö"):gsub("ü", "Ü"))
end
local zonenFrame = neu("Frame", { Size = UDim2.fromOffset(190, 320), Position = UDim2.new(0, 140, 0.5, -160), BackgroundTransparency = 1, Visible = false, Parent = gui }, {
	neu("UIListLayout", { Padding = UDim.new(0, 6), VerticalAlignment = Enum.VerticalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder }),
})
local BIOM_FARBE = { Wiese = rgb(120, 215, 90), Pilzwald = rgb(170, 110, 230), Sumpf = rgb(110, 150, 110), Wueste = rgb(235, 190, 110), Schnee = rgb(215, 232, 250), Kristall = rgb(150, 110, 230) }

-- ===== Pustkraft-Regler (Blasen-Weite frei waehlen, z. B. um in einem bestimmten Biom zu fangen) =====
do
	local B, H = 460, 196
	local panel = neu("Frame", { Name = "KraftRegler", Size = UDim2.fromOffset(B, H), Position = UDim2.fromOffset(math.floor(300 * gui.HudLinks.Skala.Scale) + 30, 44), BackgroundTransparency = 1, Visible = false, ZIndex = 25, Parent = gui })
	U.rahmen("Panel", { Size = UDim2.fromScale(1, 1), ZIndex = 25, Parent = panel })
	U.icon("Weite", { Size = UDim2.fromOffset(34, 34), Position = UDim2.fromOffset(22, 0), ZIndex = 26, Parent = panel })
	local titel = text({ Size = UDim2.fromOffset(300, 30), Position = UDim2.fromOffset(62, 2), Text = "", RichText = true, TextXAlignment = Enum.TextXAlignment.Left, RandDicke = 3, ZIndex = 26, Parent = panel })
	local zu = U.bild("I_Kreuz", { Size = UDim2.fromOffset(50, 50), Position = UDim2.new(1, -42, 0, -12), ZIndex = 28, Parent = panel }, "ImageButton")
	druckEffekt(zu)

	-- Schiene: Holzbalken, blaue Fuellung, Biom-Marken, Blasen-Knopf
	local spur = neu("TextButton", { Size = UDim2.fromOffset(B - 72, 34), Position = UDim2.fromOffset(36, 72), BackgroundColor3 = rgb(70, 42, 24), Text = "", AutoButtonColor = false, ZIndex = 26, Parent = panel }, { ecke(17), rand(3, U.HOLZ) })
	local fuellung = neu("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = rgb(80, 170, 255), ZIndex = 27, Parent = spur }, {
		ecke(17),
		neu("UIGradient", { Color = ColorSequence.new(rgb(140, 215, 255), rgb(60, 140, 245)), Rotation = 90 }),
	})
	local marken = neu("Frame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 28, Parent = spur })
	local griff = U.bild("R_BlaseRund", { Size = UDim2.fromOffset(50, 50), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(1, 0.5), ZIndex = 30, Parent = spur })
	text({ Size = UDim2.fromOffset(50, 18), Position = UDim2.fromOffset(36, 110), Text = "MIN", TextColor3 = U.BRAUN, RandDicke = 0, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 26, Parent = panel })
	text({ Size = UDim2.fromOffset(50, 18), Position = UDim2.new(1, -86, 0, 110), Text = "MAX", TextColor3 = U.BRAUN, RandDicke = 0, TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 26, Parent = panel })

	-- Zeile unten: wo die Blase landet + MAX-Knopf
	local biomIcon = U.icon("Wiese", { Size = UDim2.fromOffset(38, 38), Position = UDim2.fromOffset(26, 136), ZIndex = 26, Parent = panel })
	local landet = text({ Size = UDim2.fromOffset(B - 200, 28), Position = UDim2.fromOffset(70, 141), Text = "", RichText = true, TextColor3 = U.BRAUN, RandDicke = 0, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 26, Parent = panel })
	local maxKnopf = knopf({ Size = UDim2.fromOffset(96, 46), Position = UDim2.new(1, -118, 0, 132), Text = "MAX", ZIndex = 26, Parent = panel }, rgb(90, 200, 110))

	local function maxKraft() return math.max(1, math.floor(spieler:GetAttribute("Pustkraft") or 10)) end
	local function seifeWeite() return (D.Seifen[spieler:GetAttribute("Seife") or 1] or D.Seifen[1]).weite end
	local function gewaehlt()
		local w = spieler:GetAttribute("KraftWahl") or -1
		return if w < 0 then maxKraft() else math.min(math.floor(w), maxKraft())
	end
	local function hex(c) return string.format("#%02X%02X%02X", math.floor(c.R * 255 + 0.5), math.floor(c.G * 255 + 0.5), math.floor(c.B * 255 + 0.5)) end

	local function markenZeichnen()
		marken:ClearAllChildren()
		local max = maxKraft()
		for i = 2, #D.Biome do
			local b = D.Biome[i]
			local k = b.von / (10 * seifeWeite()) -- ab dieser Kraft landet die Blase in Biom b
			if k < max then
				neu("Frame", { Size = UDim2.fromOffset(5, 20), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(k / max, 0.5), BackgroundColor3 = BIOM_FARBE[b.id] or rgb(255, 255, 255), ZIndex = 29, Parent = marken }, { ecke(2), rand(1.5, rgb(40, 40, 70)) })
			end
		end
	end

	local function zeigen(k)
		local max = maxKraft()
		k = math.clamp(k, 0, max)
		local a = k / max
		fuellung.Size = UDim2.fromScale(math.max(a, 0.001), 1)
		fuellung.Visible = a > 0.02
		griff.Position = UDim2.fromScale(a, 0.5)
		if k >= max then
			titel.Text = 'PUSTKRAFT <font color="#5AC8FF">' .. max .. '</font> <font color="#7CF07C">MAX</font>'
		else
			titel.Text = 'PUSTKRAFT <font color="#5AC8FF">' .. k .. '</font> / ' .. max
		end
		local b = D.biomBei(D.landeWeite(k, spieler:GetAttribute("Seife") or 1))
		landet.Text = 'Landet in: <font color="' .. hex((BIOM_FARBE[b.id] or rgb(255, 255, 255)):Lerp(rgb(60, 30, 10), 0.35)) .. '">' .. b.name .. "</font>"
		U.setzeBild(biomIcon, "I_" .. (U.BIOM_ICON[b.id] or "Wiese"))
	end

	local ziehen, wert = false, nil
	local function ausX(x)
		local a = math.clamp((x - spur.AbsolutePosition.X) / spur.AbsoluteSize.X, 0, 1)
		return math.floor(a * maxKraft() + 0.5)
	end
	local function senden(k)
		R.KraftSetzen:FireServer(if k >= maxKraft() then -1 else k)
	end
	spur.InputBegan:Connect(function(i)
		if i.UserInputType == Enum.UserInputType.MouseButton1 or i.UserInputType == Enum.UserInputType.Touch then
			ziehen = true
			wert = ausX(i.Position.X)
			zeigen(wert)
		end
	end)
	UIS.InputChanged:Connect(function(i)
		if ziehen and (i.UserInputType == Enum.UserInputType.MouseMovement or i.UserInputType == Enum.UserInputType.Touch) then
			wert = ausX(i.Position.X)
			zeigen(wert)
		end
	end)
	UIS.InputEnded:Connect(function(i)
		if ziehen and (i.UserInputType == Enum.UserInputType.MouseButton1 or i.UserInputType == Enum.UserInputType.Touch) then
			ziehen = false
			senden(wert)
		end
	end)
	maxKnopf.Activated:Connect(function()
		wert = maxKraft()
		zeigen(wert)
		senden(wert)
	end)

	local function auffrischen()
		markenZeichnen()
		if not ziehen then zeigen(gewaehlt()) end
	end
	for _, a in { "Pustkraft", "KraftWahl", "Seife" } do
		spieler:GetAttributeChangedSignal(a):Connect(auffrischen)
	end
	zu.Activated:Connect(function() panel.Visible = false end)
	kraftKnopf.Activated:Connect(function()
		panel.Visible = not panel.Visible
		if panel.Visible then auffrischen() end
	end)
	auffrischen()
end
local function zonenLeiste(aktiv)
	zonenFrame.Visible = true
	for _, c in zonenFrame:GetChildren() do
		if c:IsA("GuiObject") then c:Destroy() end
	end
	for i = #D.Biome, 1, -1 do -- weiteste Zone oben
		local b = D.Biome[i]
		local an = b.id == aktiv
		local z = neu("Frame", { Size = UDim2.fromOffset(if an then 190 else 150, if an then 64 else 46), BackgroundTransparency = 1, LayoutOrder = #D.Biome - i, Parent = zonenFrame })
		neu("Frame", { Size = UDim2.fromOffset(if an then 58 else 40, if an then 58 else 40), BackgroundColor3 = BIOM_FARBE[b.id] or rgb(200, 200, 200), Parent = z }, { ecke(10), rand(if an then 4 else 2, if an then rgb(255, 255, 255) else rgb(40, 40, 70)) })
		text({ Size = UDim2.new(1, if an then -66 else -48, 0.8, 0), Position = UDim2.new(0, if an then 66 else 48, 0.1, 0), Text = gross(b.name), TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = if an then rgb(255, 255, 255) else rgb(220, 225, 235), Parent = z })
	end
end
local flugBiom = text({ Size = UDim2.new(0.54, 0, 0.26, 0), Position = UDim2.fromScale(0.23, 0.65), Text = "", ZIndex = 2, Parent = flugHUD })

-- Enthuellungs-HUD
local enthHUD = neu("Frame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Visible = false, ZIndex = 46, Parent = gui })
local enthTitel = text({ Size = UDim2.fromOffset(600, 60), Position = UDim2.new(0.5, -300, 0, 40), Text = "", TextColor3 = rgb(255, 180, 60), ZIndex = 47, RandDicke = 4, Parent = enthHUD })
local function hinterText(label, bild) -- Bild nur zeigen, wenn das Label Text hat
	bild.Visible = false
	label:GetPropertyChangedSignal("Text"):Connect(function() bild.Visible = label.Text ~= "" end)
end
hinterText(enthTitel, U.rahmen("Band", { Size = UDim2.fromOffset(520, 96), Position = UDim2.new(0.5, -260, 0, 22), ScaleType = Enum.ScaleType.Stretch, ZIndex = 46, Parent = enthHUD }))
local enthChance = text({ Size = UDim2.fromOffset(300, 38), Position = UDim2.new(0.5, -150, 0, 126), Text = "", ZIndex = 47, Parent = enthHUD })
hinterText(enthChance, U.rahmen("PilleBlase", { Size = UDim2.fromOffset(330, 56), Position = UDim2.new(0.5, -165, 0, 117), ZIndex = 46, Parent = enthHUD }))
local enthWort = text({ Size = UDim2.fromOffset(700, 56), Position = UDim2.new(0.5, -350, 1, -230), Text = "", ZIndex = 47, RandDicke = 4, Parent = enthHUD })
local enthInfoBand = U.rahmen("Band", { Size = UDim2.fromOffset(540, 112), Position = UDim2.new(0.5, -270, 1, -178), ScaleType = Enum.ScaleType.Stretch, ZIndex = 46, Parent = enthHUD })
local enthInfo = text({ Size = UDim2.fromOffset(340, 30), Position = UDim2.new(0.5, -170, 1, -168), Text = "", TextColor3 = rgb(255, 255, 255), ZIndex = 47, Parent = enthHUD })
hinterText(enthInfo, enthInfoBand)
local enthNeuBild = U.rahmen("Abzeichen", { Size = UDim2.fromOffset(110, 110), Position = UDim2.new(0.5, 190, 1, -320), Rotation = 12, ZIndex = 47, Parent = enthHUD })
local enthNeu = text({ Size = UDim2.fromOffset(84, 40), Position = UDim2.new(0.5, 203, 1, -285), Rotation = 12, Text = "", TextColor3 = rgb(255, 80, 70), ZIndex = 48, RandDicke = 3, Parent = enthHUD })
hinterText(enthNeu, enthNeuBild)
local enthWeiter = text({ Size = UDim2.fromOffset(300, 22), Position = UDim2.new(0.5, -150, 1, -134), Text = "", ZIndex = 47, Parent = enthHUD })
local enthGroesse = text({ Size = UDim2.fromOffset(300, 40), Position = UDim2.new(0.5, -150, 1, -272), Text = "", TextColor3 = rgb(255, 200, 50), ZIndex = 47, RandDicke = 3, Parent = enthHUD })
local strahlen = neu("Frame", { Size = UDim2.fromOffset(420, 420), Position = UDim2.new(0.5, -210, 0, 70 - 210), BackgroundTransparency = 1, Visible = false, ZIndex = 46, Parent = enthHUD })
for i = 0, 11 do
	neu("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(0, 24, 1, 0), Rotation = i * 15, BackgroundColor3 = rgb(255, 255, 255), BackgroundTransparency = 0.5, BorderSizePixel = 0, ZIndex = 46, Parent = strahlen }, {
		neu("UIGradient", { Rotation = 90, Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.5, 0.2), NumberSequenceKeypoint.new(1, 1) }) }),
	})
end
RunService.RenderStepped:Connect(function(dt)
	if strahlen.Visible then strahlen.Rotation += dt * 25 end
end)
local blitz = neu("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = rgb(255, 255, 255), BackgroundTransparency = 1, ZIndex = 49, Parent = gui })


-- Speed-Linien am Bildrand (Flug)
local speedLinien = neu("Frame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Visible = false, ZIndex = 3, Parent = gui })
local linienListe = {}
for i = 1, 22 do
	local w = (i / 22) * math.pi * 2
	local l = neu("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromOffset(260, 4), Rotation = math.deg(w), BackgroundColor3 = rgb(255, 255, 255), BorderSizePixel = 0, ZIndex = 3, Parent = speedLinien }, {
		neu("UIGradient", { Transparency = NumberSequence.new(1, 0) }),
	})
	linienListe[i] = { l, w }
end
local function speedLinienSetzen(staerke)
	speedLinien.Visible = staerke > 0.05
	if not speedLinien.Visible then return end
	for _, e in linienListe do
		local l, w = e[1], e[2]
		local r = 0.46 + rng:NextNumber(0, 0.12)
		l.Position = UDim2.fromScale(0.5 + math.cos(w) * r, 0.5 + math.sin(w) * r * 1.25)
		l.Size = UDim2.fromOffset(120 + 220 * staerke * rng:NextNumber(0.5, 1), rng:NextInteger(2, 6))
		l.BackgroundTransparency = 1 - staerke * rng:NextNumber(0.3, 0.85)
		l.Rotation = math.deg(w) + 180
	end
end

-- Iris-Uebergang (MAX): runder Ausschnitt mit riesigem schwarzem Rand + weisser Glanzkante
local iris = neu("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(4000, 4000), BackgroundTransparency = 1, Visible = false, ZIndex = 51, Parent = gui }, {
	ecke(100000), neu("UIStroke", { Thickness = 4000, Color = rgb(0, 0, 0) }),
})
local irisRand = neu("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 52, Parent = iris }, {
	ecke(100000), neu("UIStroke", { Thickness = 10, Color = rgb(255, 245, 210), Transparency = 0.15 }),
})
local function irisAuf(von, bis, dauer)
	iris.Visible = true
	iris.Size = UDim2.fromOffset(von, von)
	local tw = TweenService:Create(iris, TweenInfo.new(dauer, Enum.EasingStyle.Quad, Enum.EasingDirection.InOut), { Size = UDim2.fromOffset(bis, bis) })
	tw:Play()
	tw.Completed:Wait()
	if bis >= 3000 then iris.Visible = false end
end

-- Goldene Voxel-Krone ueber dem Tier (MAX)
local function kroneBauen(ueber)
	local m = Instance.new("Model")
	m.Name = "Krone"
	local gold, rot = rgb(255, 205, 60), rgb(235, 60, 90)
	local function b(size, cf, farbe, mat)
		neu("Part", { Size = size, CFrame = cf, Color = farbe, Material = mat or Enum.Material.SmoothPlastic, Anchored = true, CanCollide = false, CanQuery = false, CastShadow = false, Parent = m })
	end
	for i = 0, 9 do
		local w = i / 10 * math.pi * 2
		b(Vector3.new(0.5, 0.5, 0.5), CFrame.new(math.cos(w) * 1.1, 0, math.sin(w) * 1.1), gold)
		if i % 2 == 0 then
			b(Vector3.new(0.4, 0.6, 0.4), CFrame.new(math.cos(w) * 1.1, 0.55, math.sin(w) * 1.1), gold)
			b(Vector3.new(0.26, 0.26, 0.26), CFrame.new(math.cos(w) * 1.1, 0.98, math.sin(w) * 1.1), rgb(255, 245, 180), Enum.Material.Neon)
		end
	end
	b(Vector3.new(0.34, 0.34, 0.34), CFrame.new(0, 0, -1.25), rot, Enum.Material.Neon)
	m.WorldPivot = CFrame.new()
	m.Parent = seqOrdner
	local basis = ueber
	task.spawn(function()
		local t0 = os.clock()
		local sc = 0.01
		while m.Parent do
			local t = os.clock() - t0
			sc = math.min(1, sc + 0.08)
			local k = sc * (1 + 0.25 * math.max(0, 1 - t * 3))
			m:ScaleTo(math.max(0.01, k))
			m:PivotTo(basis * CFrame.new(0, math.sin(t * 3) * 0.25, 0) * CFrame.Angles(0, t * 1.2, 0))
			RunService.RenderStepped:Wait()
		end
	end)
	return m
end

-- Wasserspritzer bei der Landung
local function spritzer(pos, groesse)
	local a = neu("Part", { Size = Vector3.one * 0.2, CFrame = CFrame.new(pos), Anchored = true, CanCollide = false, CanQuery = false, Transparency = 1, Parent = seqOrdner })
	local e = neu("ParticleEmitter", { Rate = 0, Lifetime = NumberRange.new(0.5, 0.9), Speed = NumberRange.new(10, 18), SpreadAngle = Vector2.new(70, 70), EmissionDirection = Enum.NormalId.Top,
		Acceleration = Vector3.new(0, -45, 0), Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5 * groesse), NumberSequenceKeypoint.new(1, 0.15) }),
		Color = ColorSequence.new(rgb(200, 235, 255)), Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(1, 0.8) }),
		LightEmission = 0.3, Texture = "rbxasset://textures/particles/sparkles_main.dds", Parent = a })
	e:Emit(45)
	local ring = neu("Part", { Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.15, 2, 2), CFrame = CFrame.new(pos + Vector3.new(0, 0.1, 0)) * CFrame.Angles(0, 0, math.rad(90)), Anchored = true, CanCollide = false, CanQuery = false,
		Material = Enum.Material.Glass, Color = rgb(190, 230, 255), Transparency = 0.3, Parent = seqOrdner })
	TweenService:Create(ring, TweenInfo.new(0.6, Enum.EasingStyle.Quad), { Size = Vector3.new(0.15, 9 * groesse, 9 * groesse), Transparency = 1 }):Play()
	task.delay(1.2, function() a:Destroy(); ring:Destroy() end)
end

local function titelFuer(n)
	if n >= 5000 then return "Regenbogenglück!!", rgb(255, 120, 230) end
	if n >= 500 then return "Blasenwahn!", rgb(80, 240, 230) end
	if n >= 50 then return "Riesenglück!", rgb(255, 110, 180) end
	if n >= 10 then return "Glück!", rgb(255, 170, 50) end
	return "", rgb(255, 255, 255)
end

local function lueckenWort(name, anteil, reihenfolge)
	local zeichen = {}
	for _, c in utf8.codes(gross(name)) do table.insert(zeichen, utf8.char(c)) end
	local zeigen = math.floor(#zeichen * anteil)
	local sichtbar = {}
	for i = 1, zeigen do sichtbar[reihenfolge[i]] = true end
	local out = {}
	for i, c in zeichen do
		table.insert(out, if (sichtbar[i] or c == " " or c == "-") then c else "_")
	end
	return table.concat(out, " ")
end

local function blaseBauen(farbe)
	local b = neu("Part", { Name = "Blase", Shape = Enum.PartType.Ball, Size = Vector3.one * 1, Anchored = true, CanCollide = false, CanQuery = false, Material = Enum.Material.ForceField, Color = farbe, CastShadow = false, Parent = seqOrdner })
	local innen = neu("Part", { Name = "Innen", Shape = Enum.PartType.Ball, Size = Vector3.one * 0.95, Anchored = true, CanCollide = false, CanQuery = false, Material = Enum.Material.Glass, Transparency = 0.85, Color = farbe, CastShadow = false, Parent = b })
	return b, innen
end
local function blaseSetzen(b, innen, pos, d)
	b.Size = Vector3.one * d
	b.CFrame = CFrame.new(pos)
	innen.Size = Vector3.one * d * 0.97
	innen.CFrame = b.CFrame
end

local function kameraZurueck()
	cam.CameraType = Enum.CameraType.Custom
	local hum = spieler.Character and spieler.Character:FindFirstChildOfClass("Humanoid")
	if hum then cam.CameraSubject = hum end
	cam.FieldOfView = 70
	-- Kamera hinter die Figur setzen, Blick Richtung Schlucht
	local hrp = spieler.Character and spieler.Character:FindFirstChild("HumanoidRootPart")
	if hrp then cam.CFrame = CFrame.lookAt(hrp.Position + Vector3.new(0, 6, -13), hrp.Position + Vector3.new(0, 2, 10)) end
	farbKorrektur.TintColor = rgb(255, 255, 255)
end

-- Laufen eines Tiers (Pivot) mit Wippen
local function tierLaufen(m, von, nach, dauer, wippen)
	local start = os.clock()
	local blick = CFrame.lookAt(von, Vector3.new(nach.X, von.Y, nach.Z))
	while true do
		local t = math.min((os.clock() - start) / dauer, 1)
		local p = von:Lerp(nach, t)
		local hop = math.abs(math.sin(t * dauer * 9)) * wippen
		m:PivotTo((blick - blick.Position) + p + Vector3.new(0, hop, 0))
		if t >= 1 then break end
		RunService.RenderStepped:Wait()
	end
end

local function warteKlickOder(sek)
	local fertig = false
	local c1 = UIS.InputBegan:Connect(function(i)
		if i.UserInputType == Enum.UserInputType.MouseButton1 or i.UserInputType == Enum.UserInputType.Touch then fertig = true end
	end)
	local start = os.clock()
	while not fertig and os.clock() - start < sek do task.wait() end
	c1:Disconnect()
end

-- ===== Die ganze Sequenz: Flug -> Tier-Sicht -> Bodenkamera -> Ergebnis =====
local function sequenz(res, startPos, blase, innen)
	local seife = D.Seifen[spieler:GetAttribute("Seife") or 1]
	local D_BLASE = 7
	if not blase then -- 1) Blase waechst am Stab (ohne Puste-Animation)
		blase, innen = blaseBauen(seife.farbe)
		for i = 1, 15 do
			blaseSetzen(blase, innen, startPos, D_BLASE * i / 15)
			RunService.RenderStepped:Wait()
		end
	end
	-- 2) Flug
	cam.CameraType = Enum.CameraType.Scriptable
	flugHUD.Visible = true
	local ziel = Vector3.new(math.clamp(startPos.X + res.drift, -(SB - 18), SB - 18), D_BLASE / 2, res.weite)
	local start = os.clock()
	local letzterBiom
	local gEnde = select(2, D.biomBei(res.weite))
	local bonus = res.glueck / gEnde
	local episch = res.zone == "max"
	-- Gluecks-x ueber der Blase (Storyboard Panel 6)
	local xSchild = neu("BillboardGui", { Size = UDim2.fromOffset(180, 80), StudsOffsetWorldSpace = Vector3.new(0, D_BLASE * 0.75, 0), AlwaysOnTop = true, Adornee = blase, Parent = blase })
	local xText = text({ Size = UDim2.fromScale(1, 1), Text = "x" .. string.gsub(tostring(res.multi or 1), "%.", ","), TextColor3 = if episch then rgb(255, 215, 80) else rgb(255, 255, 255), RandDicke = 3, Parent = xSchild })
	local xScale = neu("UIScale", { Scale = 0.2, Parent = xText })
	TweenService:Create(xScale, TweenInfo.new(0.35, Enum.EasingStyle.Back), { Scale = 1 }):Play()
	if episch and not blase:FindFirstChild("Komet") then -- goldener Kometenschweif
		local a0 = neu("Attachment", { Position = Vector3.new(0, D_BLASE * 0.35, 0), Parent = blase })
		local a1 = neu("Attachment", { Position = Vector3.new(0, -D_BLASE * 0.35, 0), Parent = blase })
		neu("Trail", { Name = "Komet", Attachment0 = a0, Attachment1 = a1, Lifetime = 0.7, LightEmission = 1, FaceCamera = true,
			Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, rgb(255, 230, 120)), ColorSequenceKeypoint.new(0.5, rgb(255, 150, 220)), ColorSequenceKeypoint.new(1, rgb(120, 200, 255)) }),
			Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(1, 1) }),
			WidthScale = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(1, 0.1) }), Parent = blase })
	end
	while true do
		local t = math.min((os.clock() - start) / res.dauer, 1)
		local u = 1 - (1 - t) ^ 2.2
		local pos = startPos:Lerp(ziel, u) + Vector3.new(math.sin(t * 9) * 1.5, math.sin(math.pi * u) * 22, 0)
		blaseSetzen(blase, innen, pos, D_BLASE)
		local fwd = (ziel - startPos).Unit
		cam.CFrame = CFrame.lookAt(pos - Vector3.new(fwd.X, 0, fwd.Z).Unit * 26 + Vector3.new(0, 10, 0), pos + Vector3.new(0, 0, 18))
		speedLinienSetzen(math.clamp((1 - t) * 1.4, 0, 1) * (if episch then 1 else 0.75))
		local biom, g = D.biomBei(pos.Z)
		flugGlueck.Text = string.gsub(string.format("%.2fX Glück", g * bonus), "%.", ",")
		flugBiom.Text = gross(biom.name) .. " · " .. math.floor(pos.Z) .. " m"
		if biom.id ~= letzterBiom then
			letzterBiom = biom.id
			zonenLeiste(biom.id)
			TweenService:Create(farbKorrektur, TweenInfo.new(0.6), { TintColor = BIOM_TINT[biom.id] or rgb(255, 255, 255) }):Play()
			if pos.Z > 50 then grosserText(gross(biom.name), "", rgb(255, 255, 255)) end
		end
		if t >= 1 then break end
		RunService.RenderStepped:Wait()
	end
	speedLinienSetzen(0)
	xSchild:Destroy()
	-- Landung: Quetschen + Wasserspritzer (Storyboard Panel 7)
	spritzer(Vector3.new(ziel.X, 0.2, ziel.Z), if episch then 1.4 else 1)
	for i = 1, 14 do
		local q = math.sin(i / 14 * math.pi) * 0.3 * (1 - i / 20)
		blase.Size = Vector3.new(D_BLASE * (1 + q), D_BLASE * (1 - q), D_BLASE * (1 + q))
		blase.CFrame = CFrame.new(ziel - Vector3.new(0, D_BLASE * q / 2, 0))
		innen.Size, innen.CFrame = blase.Size * 0.97, blase.CFrame
		RunService.RenderStepped:Wait()
	end
	blaseSetzen(blase, innen, ziel, D_BLASE)
	local komet = blase:FindFirstChild("Komet")
	if komet then komet.Enabled = false end
	flugHUD.Visible = false
	zonenFrame.Visible = false

	-- Tier vorbereiten
	local tier = TM.bauen(res.art, res.groesse, res.material, res.tierId)
	local h = TM.hoehe(tier)
	local kurz = (not res.neu) and res.selten == "Gewoehnlich"
	local chanceZiel = res.chance
	local reihenfolge = {}
	local nZeichen = utf8.len(res.name)
	for i = 1, nZeichen do reihenfolge[i] = i end
	for i = nZeichen, 2, -1 do
		local j = rng:NextInteger(1, i)
		reihenfolge[i], reihenfolge[j] = reihenfolge[j], reihenfolge[i]
	end
	local function spannung(anteil)
		anteil = math.clamp(anteil, 0, 1)
		local n = math.max(1, math.floor(chanceZiel ^ anteil + 0.5))
		enthChance.Text = "1 in " .. D.format(n)
		local t1, f1 = titelFuer(n)
		enthTitel.Text = t1
		enthTitel.TextColor3 = f1
		strahlen.Visible = n >= 50
		for _, s in strahlen:GetChildren() do
			if s:IsA("Frame") then s.BackgroundColor3 = f1 end
		end
		enthWort.Text = lueckenWort(res.name, anteil * 0.85, reihenfolge)
	end

	-- Silhouette: Farben merken, Tier bleibt schwarz bis zur Enthuellung
	local farben, effekte = {}, {}
	for _, p in tier:GetDescendants() do
		if p:IsA("BasePart") and p.Transparency < 1 then
			farben[p] = { p.Color, p.Material, p:IsA("MeshPart") and p.TextureID or nil }
			if p:IsA("MeshPart") then p.TextureID = "" end
			p.Color = rgb(15, 15, 25)
			p.Material = Enum.Material.SmoothPlastic
		elseif p:IsA("ParticleEmitter") or p:IsA("PointLight") then
			effekte[p] = true
			p.Enabled = false
		end
	end
	local function farbeZurueck()
		for p, f in farben do
			p.Color, p.Material = f[1], f[2]
			if f[3] then p.TextureID = f[3] end
		end
		for e in effekte do e.Enabled = true end
	end

	local rang = D.Seltenheit[res.selten].rang
	local schnell = status.Einstellungen and status.Einstellungen.Schnell and rang <= 2
	local istGross = (res.groesse or 1) >= 2 or rang >= 5
	local ausmass = tier:GetExtentsSize()
	local endD = math.max(D_BLASE, math.max(h, ausmass.Z, ausmass.X) * 1.25)
	local mitte = Vector3.new(ziel.X, endD / 2 - h / 2, ziel.Z)
	local winkel = math.rad(rng:NextNumber(-30, 30))
	local dir = Vector3.new(math.sin(winkel), 0, math.cos(winkel)) -- Tier kommt von weiter hinten im Tal
	local k = math.max(1, h / 3, endD / 8)
	local seite = dir:Cross(Vector3.yAxis).Unit
	if math.sign(seite.X) == math.sign(ziel.X) then seite = -seite end -- Kamera zur Schluchtmitte hin
	local camPos = ziel + dir * (9 * k) + seite * math.min(3 * k, 8) + Vector3.new(0, 1.3 * k - D_BLASE / 2 + 0.5, 0)
	camPos = Vector3.new(math.clamp(camPos.X, -(SB - 10), SB - 10), camPos.Y, camPos.Z)
	enthNeu.Text, enthInfo.Text, enthWeiter.Text, enthGroesse.Text = "", "", "", ""

	if schnell then
		-- Schnelle Enthuellung: Tier ploppt direkt in die Blase
		enthHUD.Visible = true
		spannung(0.9)
		cam.FieldOfView = 75
		cam.CFrame = CFrame.lookAt(camPos, ziel + Vector3.new(0, 1, 0))
		tier:PivotTo(CFrame.lookAt(mitte, Vector3.new(camPos.X, mitte.Y, camPos.Z)))
		tier.Parent = seqOrdner
		blaseSetzen(blase, innen, Vector3.new(ziel.X, endD / 2, ziel.Z), endD)
		task.wait(0.2)
	else
		-- 3) Tier-Sicht: man ist das Tier und laeuft zur Blase
		if episch then -- Iris schliesst sich um die Blase (Storyboard MAX Panel 5)
			cam.CFrame = CFrame.lookAt(ziel + Vector3.new(0, 4, -18), ziel)
			irisAuf(3600, 340, 0.45)
			task.wait(0.35)
			irisAuf(340, 0, 0.18)
			schwarz.BackgroundTransparency = 0
		else
			blende(0, 0.25)
		end
		local auge = math.max(1.3, h * 0.8)
		local povStart = ziel + dir * (34 + endD)
		povStart = Vector3.new(math.clamp(povStart.X, -(SB - 10), SB - 10), povStart.Y, povStart.Z)
		local povEnde = ziel + dir * (D_BLASE / 2 + 4 + h * 0.6)
		cam.FieldOfView = 100
		vignette.Visible = true
		enthHUD.Visible = true
		spannung(0)
		if episch then
			iris.Visible = false
			blende(1, 0.25)
		else
			blende(1, 0.25)
		end
		local povDauer = if kurz then 0.7 else 2.0
		local schrittTempo = if h > 6 then 5 elseif h > 3 then 8 else 13
		local beben = if h > 6 then 0.25 else 0
		local start3 = os.clock()
		while true do
			local t = math.min((os.clock() - start3) / povDauer, 1)
			local p = povStart:Lerp(povEnde, t)
			local wipp = math.sin(os.clock() * schrittTempo) * 0.12 * auge
			local seit = math.cos(os.clock() * schrittTempo * 0.5) * 0.06 * auge
			local stoss = if math.abs(math.sin(os.clock() * schrittTempo)) > 0.97 then rng:NextNumber(-1, 1) * beben else 0
			cam.CFrame = CFrame.lookAt(Vector3.new(p.X + stoss, auge + wipp, p.Z), ziel + Vector3.new(seit, auge * 0.6, 0))
			spannung(t * 0.45)
			if t >= 1 then break end
			RunService.RenderStepped:Wait()
		end

		-- 4) Schnitt: Bodenkamera, Tier (Silhouette) laeuft vorbei in die Blase
		blende(0, 0.12)
		vignette.Visible = false
		cam.FieldOfView = 75
		cam.CFrame = CFrame.lookAt(camPos, ziel + Vector3.new(0, 1, 0))
		local laufStart = camPos + dir * (5 * k) - seite * math.min(4.5 * k, 12)
		laufStart = Vector3.new(math.clamp(laufStart.X, -(SB - 10), SB - 10), 0, laufStart.Z)
		local laufEnde = Vector3.new(ziel.X, 0, ziel.Z) + dir * (D_BLASE / 2 + h * 0.4)
		tier:PivotTo(CFrame.new(laufStart))
		tier.Parent = seqOrdner
		blende(1, 0.12)
		local laufDauer = if kurz then 0.7 else 1.8
		task.spawn(function()
			local s0 = os.clock()
			while os.clock() - s0 < laufDauer do
				spannung(0.45 + (os.clock() - s0) / laufDauer * 0.45)
				RunService.RenderStepped:Wait()
			end
		end)
		tierLaufen(tier, laufStart, laufEnde, laufDauer, math.min(0.6, h * 0.12))

		-- 5) Sprung in die Blase; bei grossen Tieren dehnt sich die Blase in Stoessen
		local sprungVon = tier:GetPivot()
		local sprungD = if istGross then D_BLASE + (endD - D_BLASE) * 0.35 else endD
		local s0 = os.clock()
		while true do
			local t = math.min((os.clock() - s0) / 0.4, 1)
			local p = sprungVon.Position:Lerp(mitte, t) + Vector3.new(0, math.sin(math.pi * t) * h * 0.8, 0)
			tier:PivotTo((sprungVon - sprungVon.Position) + p)
			local dNow = D_BLASE + (sprungD - D_BLASE) * t
			blaseSetzen(blase, innen, Vector3.new(ziel.X, dNow / 2, ziel.Z), dNow)
			if t >= 1 then break end
			RunService.RenderStepped:Wait()
		end
		tier:PivotTo(CFrame.lookAt(mitte, Vector3.new(camPos.X, mitte.Y, camPos.Z)))
		if istGross then
			local aktuell = sprungD
			for stufe = 1, 3 do
				local nach = D_BLASE + (endD - D_BLASE) * (0.35 + stufe * 0.65 / 3)
				local s1 = os.clock()
				while true do
					local t = math.min((os.clock() - s1) / 0.28, 1)
					local d = aktuell + (nach - aktuell) * t + math.sin(t * math.pi) * 0.12 * nach
					blaseSetzen(blase, innen, Vector3.new(ziel.X, d / 2, ziel.Z), d)
					if t >= 1 then break end
					RunService.RenderStepped:Wait()
				end
				aktuell = nach
				task.wait(0.18)
			end
		end
		-- Hit-Stop + Wackeln
		task.wait(0.1)
		local wackel = if res.chance >= 50 then 0.5 elseif res.chance >= 10 then 0.3 else 0.15
		for i = 1, 12 do
			local f = 1 + math.sin(i * 1.3) * 0.08 * (1 - i / 12)
			blase.Size = Vector3.new(endD * f, endD / f, endD * f)
			cam.CFrame = CFrame.lookAt(camPos + Vector3.new(rng:NextNumber(-1, 1), rng:NextNumber(-1, 1), 0) * wackel * (1 - i / 12), ziel + Vector3.new(0, 1, 0))
			RunService.RenderStepped:Wait()
		end
	end
	blaseSetzen(blase, innen, Vector3.new(ziel.X, endD / 2, ziel.Z), endD)

	-- 6) Ergebnis: weisser Blitz, Tier bekommt seine Farben
	farbeZurueck()
	blitz.BackgroundTransparency = 0.15
	TweenService:Create(blitz, TweenInfo.new(0.5), { BackgroundTransparency = 1 }):Play()
	spannung(1)
	enthWort.Text = gross(res.name)
	enthWort.TextColor3 = D.Seltenheit[res.selten].farbe
	enthGroesse.Text = D.Groessen[res.groesse or 1].name
	enthInfo.Text = D.Seltenheit[res.selten].name .. " · $" .. D.format(res.einkommen) .. "/s"
	enthInfoBand.ImageColor3 = rgb(255, 255, 255):Lerp(D.Seltenheit[res.selten].farbe, 0.55)
	enthNeu.Text = if res.neu then "NEU!" else ""
	if res.chance >= 10 or episch then konfetti() end
	local krone
	if episch then -- goldene Krone + Regenbogenstrahlen (Storyboard MAX Panel 6)
		local cf, gr = tier:GetBoundingBox()
		krone = kroneBauen(CFrame.new(cf.Position + Vector3.new(0, gr.Y / 2 + 1.2, 0)))
		strahlen.Visible = true
		local i = 0
		for _, st in strahlen:GetChildren() do
			if st:IsA("Frame") then st.BackgroundColor3 = Color3.fromHSV((i / 12) % 1, 0.65, 1); i += 1 end
		end
	end
	local zurueckPos = camPos + dir * (4 * k) + Vector3.new(0, 2 * k, 0)
	TweenService:Create(cam, TweenInfo.new(0.8, Enum.EasingStyle.Quad), { CFrame = CFrame.lookAt(zurueckPos, Vector3.new(ziel.X, endD / 2, ziel.Z)) }):Play()
	task.wait(0.5)
	enthWeiter.Text = "Tippe zum Fortfahren"
	warteKlickOder(if kurz or schnell then 2.5 else 6)
	strahlen.Visible = false

	-- 7) Blase steigt auf und schwebt zurueck
	local hoch = TweenService:Create(blase, TweenInfo.new(0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { CFrame = blase.CFrame + Vector3.new(0, 30, 0) })
	hoch:Play()
	local tierHoch = tier:GetPivot()
	task.spawn(function()
		local s1 = os.clock()
		while os.clock() - s1 < 0.6 do
			local t = (os.clock() - s1) / 0.6
			tier:PivotTo(tierHoch + Vector3.new(0, 30 * t * t, 0))
			innen.CFrame = blase.CFrame
			RunService.RenderStepped:Wait()
		end
	end)
	blende(0, 0.5)
	enthHUD.Visible = false
	enthWort.TextColor3 = rgb(255, 255, 255)
	if krone then krone:Destroy() end
	tier:Destroy()
	blase:Destroy()
	kameraZurueck()
	blende(1, 0.35)
end

-- ===== Pusten: in den Kreis, waagerechte Leiste, Puste-Animation mit Blasenstab =====
-- Betritt man die Wurfplattform, gleitet die Figur in den goldenen Kreis (Blick Schlucht), Steuerung + Springen aus.
-- Leiste: Zeiger laeuft hin und her, Linksklick / Leertaste / Tippen / E stoppt. Mitte = MAX (x5 Glueck), siehe D.qualitaet.
-- Danach: Charakter hebt den Blasenstab, pustet, Blase waechst und fliegt los (MAX: epische Fassung). Dann normaler Flug.
local steuerung -- Roblox-Steuerung (falls vorhanden); sonst sperrt WalkSpeed = 0
task.spawn(function()
	local ps = spieler:FindFirstChild("PlayerScripts") or spieler:WaitForChild("PlayerScripts", 5)
	local pm = ps and ps:WaitForChild("PlayerModule", 5)
	if pm then pcall(function() steuerung = require(pm):GetControls() end) end
end)
local gespeichertTempo = 16

local imKreis, mussRaus = false, false
-- Leiste im Storyboard-Look: Holzrahmen (R_Balken), innen Farbzonen rot -> gelb -> gruen -> gold (Mitte = MAX), Zeiger mit Pfeil
local pustLeiste = neu("Frame", { Size = UDim2.fromOffset(600, 50), Position = UDim2.new(0.5, -300, 1, -252), BackgroundTransparency = 1, Visible = false, Parent = gui })
U.rahmen("Balken", { Size = UDim2.new(1, 28, 1, 28), Position = UDim2.fromOffset(-14, -14), ZIndex = 1, Parent = pustLeiste })
local leisteInnen = neu("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = rgb(235, 70, 60), BorderSizePixel = 0, ClipsDescendants = true, ZIndex = 2, Parent = pustLeiste }, { ecke(12) })
neu("Frame", { Size = UDim2.fromScale(1, 0.4), BackgroundColor3 = rgb(255, 255, 255), BackgroundTransparency = 0.75, BorderSizePixel = 0, ZIndex = 4, Parent = leisteInnen }) -- Glanz oben
for _, sx in { -1, 1 } do
	U.icon("Blase", { Size = UDim2.fromOffset(78, 78), Position = UDim2.new(if sx < 0 then 0 else 1, -39 + sx * 16, 0.5, -39), ZIndex = 6, Parent = pustLeiste })
end
local function zone(halb, farbe, farbe2)
	neu("Frame", { Size = UDim2.new(halb * 2, 0, 1, 0), Position = UDim2.new(0.5 - halb, 0, 0, 0), BackgroundColor3 = rgb(255, 255, 255), BorderSizePixel = 0, ZIndex = 3, Parent = leisteInnen }, {
		neu("UIGradient", { Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, farbe), ColorSequenceKeypoint.new(0.5, farbe2), ColorSequenceKeypoint.new(1, farbe) }) }),
	})
end
neu("UIGradient", { Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, rgb(220, 45, 45)), ColorSequenceKeypoint.new(0.5, rgb(255, 120, 50)), ColorSequenceKeypoint.new(1, rgb(220, 45, 45)) }), Parent = leisteInnen })
zone(D.LEISTE.gut, rgb(255, 150, 40), rgb(255, 215, 60))
zone(D.LEISTE.perfekt, rgb(130, 215, 60), rgb(60, 205, 90))
zone(D.LEISTE.max, rgb(255, 225, 90), rgb(255, 250, 190))
local L = D.LEISTE
for _, z in { { (0.5 + L.gut) / 2, "x1" }, { (L.gut + L.perfekt) / 2, "x2" }, { (L.perfekt + L.max) / 2, "x3" }, { 0, "x5" } } do
	for _, s in (if z[1] == 0 then { 1 } else { -1, 1 }) do
		text({ Size = UDim2.fromOffset(44, 24), Position = UDim2.new(0.5 + s * z[1], -22, 0, -40), Text = z[2], TextColor3 = if z[1] == 0 then rgb(255, 225, 90) else rgb(255, 255, 255), ZIndex = 7, Parent = pustLeiste })
	end
end
local zeiger = neu("Frame", { Size = UDim2.new(0, 8, 1, 10), Position = UDim2.new(0.5, -4, 0, -5), BackgroundColor3 = rgb(255, 255, 255), ZIndex = 8, Parent = pustLeiste }, { ecke(4), rand(2.5, rgb(45, 28, 22)) })
U.icon("PfeilHoch", { Size = UDim2.fromOffset(34, 34), Position = UDim2.new(0.5, -17, 0, -36), Rotation = 180, ZIndex = 8, Parent = zeiger })
local leisteBlitz = neu("Frame", { Size = UDim2.new(1, 40, 1, 40), Position = UDim2.fromOffset(-20, -20), BackgroundColor3 = rgb(255, 230, 120), BackgroundTransparency = 1, ZIndex = 9, Parent = pustLeiste }, { ecke(24) })
local leisteBlitzt = false
local serieText = text({ Size = UDim2.fromOffset(200, 28), Position = UDim2.new(1, -200, 1, 18), Text = "", TextColor3 = rgb(140, 255, 160), Parent = pustLeiste })
local pustHinweis = text({ Size = UDim2.fromOffset(600, 30), Position = UDim2.new(0, 0, 1, 18), Text = "Klick, Leertaste oder Tippen – triff die Mitte!", Parent = pustLeiste })
local raus = knopf({ Size = UDim2.fromOffset(190, 56), Position = UDim2.new(1, -210, 1, -256), Text = "Verlassen (Q)", Visible = false, Parent = gui }, rgb(240, 150, 60))
do local bl = raus:FindFirstChild("Beschriftung"); bl.Position = UDim2.new(0, 58, 0.18, 0); bl.Size = UDim2.new(1, -72, 0.56, 0) end
U.icon("Tuer", { Size = UDim2.fromOffset(44, 44), Position = UDim2.fromOffset(12, 5), ZIndex = 2, Parent = raus })

local zeigerWert, zeigerRichtung = 0, 1
local function platte()
	local wp = Map:FindFirstChild("Wurfplatz")
	return wp and wp:FindFirstChild("Platte"), wp and wp:FindFirstChild("Wurfkreis")
end
local function aufPlatte(hrp)
	local pl = platte()
	if not pl or not hrp then return false end
	local d = pl.CFrame:PointToObjectSpace(hrp.Position)
	return math.abs(d.X) < pl.Size.X / 2 and math.abs(d.Z) < pl.Size.Z / 2 and d.Y < 9
end
local function aufPustplatz() -- fuer pusten(): im Kreis und Grundstueck vorhanden
	return imKreis and meinGrundstueck() ~= nil
end

local function kreisVerlassen(wegschicken)
	imKreis = false
	pustLeiste.Visible, raus.Visible = false, false
	if steuerung then steuerung:Enable() end
	local hum = spieler.Character and spieler.Character:FindFirstChildOfClass("Humanoid")
	if hum then
		hum:SetStateEnabled(Enum.HumanoidStateType.Jumping, true)
		hum.AutoRotate = true
		hum.WalkSpeed = gespeichertTempo
	end
	kameraZurueck()
	if wegschicken then
		mussRaus = true
		local hrp = spieler.Character and spieler.Character:FindFirstChild("HumanoidRootPart")
		if hrp then hrp.CFrame = CFrame.lookAt(Vector3.new(0, hrp.Position.Y, -28), Vector3.new(0, hrp.Position.Y, -40)) end
	end
end
raus.Activated:Connect(function() if not pustetGerade then kreisVerlassen(true) end end)
spieler.CharacterAdded:Connect(function() imKreis, mussRaus = false, false; pustLeiste.Visible, raus.Visible = false, false end)

local function inKreisGleiten(hrp, hum)
	local _, kreis = platte()
	if not kreis then return end
	imKreis = true
	if steuerung then steuerung:Disable() end
	hum:SetStateEnabled(Enum.HumanoidStateType.Jumping, false)
	hum.AutoRotate = false
	if hum.WalkSpeed > 0 then gespeichertTempo = hum.WalkSpeed end
	hum.WalkSpeed = 0
	local bodenY = kreis.Position.Y + hum.HipHeight + hrp.Size.Y / 2
	local ziel = CFrame.lookAt(Vector3.new(kreis.Position.X, bodenY, kreis.Position.Z), Vector3.new(kreis.Position.X, bodenY, kreis.Position.Z + 10))
	local von = hrp.CFrame
	local t0 = os.clock()
	while os.clock() - t0 < 0.3 and imKreis do
		local a = (os.clock() - t0) / 0.3
		hrp.CFrame = von:Lerp(ziel, a * a * (3 - 2 * a))
		hrp.AssemblyLinearVelocity = Vector3.zero
		RunService.RenderStepped:Wait()
	end
	hrp.CFrame = ziel
	zeigerWert, zeigerRichtung = 0, 1
end

RunService.RenderStepped:Connect(function(dt)
	local char = spieler.Character
	local hrp = char and char:FindFirstChild("HumanoidRootPart")
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if not hrp or not hum or hum.Health <= 0 then return end
	local auf = aufPlatte(hrp)
	if not auf then mussRaus = false end
	if auf and not imKreis and not mussRaus and not pustetGerade and meinGrundstueck() then
		task.spawn(inKreisGleiten, hrp, hum)
	end
	local zeigen = imKreis and not pustetGerade
	pustLeiste.Visible, raus.Visible = zeigen or leisteBlitzt, zeigen
	if zeigen then
		zeigerWert += zeigerRichtung * dt * 1.35
		if zeigerWert >= 1 then zeigerWert, zeigerRichtung = 1, -1 end
		if zeigerWert <= 0 then zeigerWert, zeigerRichtung = 0, 1 end
		zeiger.Position = UDim2.new(zeigerWert, -4, 0, -5)
		-- Schulterkamera Richtung Schlucht
		cam.CameraType = Enum.CameraType.Scriptable
		local ziel = CFrame.lookAt(hrp.Position + Vector3.new(-3.5, 4.5, -10), hrp.Position + Vector3.new(0, 2, 30))
		cam.CFrame = cam.CFrame:Lerp(ziel, math.min(1, dt * 8))
	end
end)

-- ---------- Blasenstab in der Hand (aus kleinen Voxel-Bloecken) ----------
local function stabBauen()
	local m = Instance.new("Model")
	m.Name = "HandStab"
	local function block(name, size, cf, farbe, mat, extra)
		local p = neu("Part", { Name = name, Size = size, CFrame = cf, Color = farbe, Material = mat or Enum.Material.SmoothPlastic, CanCollide = false, CanQuery = false, CanTouch = false, Massless = true, CastShadow = false, Parent = m })
		if extra then for k, v in extra do p[k] = v end end
		return p
	end
	local griff = block("Griff", Vector3.new(0.3, 0.3, 0.3), CFrame.new(), rgb(255, 140, 190))
	m.PrimaryPart = griff
	for i = 1, 4 do -- Stiel entlang -Y (zeigt beim gehobenen Arm nach vorne), rosa/weiss gestreift
		block("Stiel", Vector3.new(0.26, 0.4, 0.26), CFrame.new(0, -0.2 - i * 0.4, 0), if i % 2 == 0 then rgb(255, 255, 255) else rgb(255, 140, 190))
	end
	local ringMitte = CFrame.new(0, -2.6, 0)
	for k = 0, 13 do -- Ring in der Ebene senkrecht zum Stiel
		local w = k / 14 * math.pi * 2
		block("Ring", Vector3.new(0.28, 0.28, 0.28), ringMitte * CFrame.new(math.cos(w) * 0.75, 0, math.sin(w) * 0.75), rgb(255, 210, 70), Enum.Material.SmoothPlastic)
	end
	local film = block("Film", Vector3.new(0.05, 1.3, 1.3), ringMitte * CFrame.Angles(0, 0, math.rad(90)), rgb(200, 235, 255), Enum.Material.Glass, { Shape = Enum.PartType.Cylinder, Transparency = 0.45 })
	local mitte = block("RingMitte", Vector3.new(0.1, 0.1, 0.1), ringMitte, rgb(255, 255, 255), nil, { Transparency = 1 })
	for _, p in m:GetChildren() do
		if p ~= griff then
			local w = Instance.new("WeldConstraint")
			w.Part0, w.Part1 = griff, p
			w.Parent = p
		end
	end
	return m, film, mitte
end

local function armGelenk(char)
	local ua = char:FindFirstChild("RightUpperArm")
	local m = ua and ua:FindFirstChild("RightShoulder")
	if m then return m, char:FindFirstChild("RightHand"), "r15" end
	local t = char:FindFirstChild("Torso")
	m = t and t:FindFirstChild("Right Shoulder")
	return m, char:FindFirstChild("Right Arm"), "r6"
end

local function partikel(eltern, props)
	local e = Instance.new("ParticleEmitter")
	for k, v in props do e[k] = v end
	e.Parent = eltern
	return e
end

-- Puste-Animation. Gibt (blase, innen, position) zurueck; die Blase uebernimmt danach sequenz().
local function pusteAnimation(res)
	local char = spieler.Character
	local hrp = char and char:FindFirstChild("HumanoidRootPart")
	local head = char and char:FindFirstChild("Head")
	if not (hrp and head) then return nil end
	local episch = res.zone == "max"
	local perfekt = res.zone == "perfekt"
	local gelenk, hand, typ = armGelenk(char)
	-- Gelenk drehen: Motor6D ueber C0, neue Avatare (AnimationConstraint, C0 nur lesbar) ueber Transform
	local c0 = gelenk and gelenk:IsA("Motor6D") and gelenk.C0
	local armX, armY = 0, 0
	local function armSetzen()
		if not gelenk then return end
		local dreh = if typ == "r15" then CFrame.Angles(math.rad(armX), math.rad(armY), 0) else CFrame.Angles(0, 0, math.rad(armX))
		if c0 then gelenk.C0 = c0 * dreh else gelenk.Transform = dreh end
	end
	local function arm(rx, ry) armX, armY = rx, ry; armSetzen() end
	-- Oberkoerper (nur R15): zuruecklehnen beim Luftholen, nach vorne beim Pusten, Rueckstoss beim Loesen
	local ut = char:FindFirstChild("UpperTorso")
	local huefte = ut and ut:FindFirstChild("Waist")
	local hc0 = huefte and huefte:IsA("Motor6D") and huefte.C0
	local lehn = 0
	local function lehnSetzen()
		if not huefte then return end
		local dreh = CFrame.Angles(math.rad(lehn), 0, 0)
		if hc0 then huefte.C0 = hc0 * dreh else huefte.Transform = dreh end
	end
	-- AnimationConstraint wirkt erst in der Physik: nach dem Animator (vor der Simulation) jedes Mal neu setzen
	local armVerb = RunService.Stepped:Connect(function() armSetzen(); lehnSetzen() end)
	local stab, film, ringMitte = stabBauen()
	stab.Parent = seqOrdner
	if hand then
		local griffCF = if typ == "r15" then hand.CFrame * CFrame.new(0, -0.2, 0) else hand.CFrame * CFrame.new(0, -0.9, 0)
		stab:PivotTo(griffCF)
		local w = Instance.new("WeldConstraint")
		w.Part0, w.Part1 = hand, stab.PrimaryPart
		w.Parent = stab.PrimaryPart
	else
		stab:PivotTo(hrp.CFrame * CFrame.new(0.5, 1.2, -2) * CFrame.Angles(math.rad(90), 0, 0))
		stab.PrimaryPart.Anchored = true
	end
	local seife = D.Seifen[spieler:GetAttribute("Seife") or 1]
	local blase, innen = blaseBauen(if episch then rgb(255, 235, 150) else seife.farbe)
	blase.Size = Vector3.zero
	innen.Size = Vector3.zero
	local vorne = hrp.CFrame.LookVector
	local funkenRein -- MAX: goldene Funken fliegen in die Blase (Storyboard MAX Panel 3)
	local wirbel = {}
	if episch then
		funkenRein = neu("ParticleEmitter", { Rate = 0, Shape = Enum.ParticleEmitterShape.Sphere, ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface,
			Speed = NumberRange.new(3, 6), Lifetime = NumberRange.new(0.4, 0.6), LightEmission = 1, Color = ColorSequence.new(rgb(255, 220, 100)),
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 0) }), Texture = "rbxasset://textures/particles/sparkles_main.dds", Parent = blase })
		-- zwei goldene Wirbelringe um die Figur (Storyboard MAX Panel 2)
		for r = 1, 2 do
			local ring = Instance.new("Model")
			for k = 0, 17 do
				local w = k / 18 * math.pi * 2
				neu("Part", { Size = Vector3.new(0.35, 0.18, 0.9), CFrame = CFrame.new(math.cos(w) * 3.6, 0, math.sin(w) * 3.6) * CFrame.Angles(0, -w, 0), Material = Enum.Material.Neon,
					Color = if r == 1 then rgb(255, 215, 90) else rgb(255, 245, 190), Transparency = 0.25, Anchored = true, CanCollide = false, CanQuery = false, CastShadow = false, Parent = ring })
			end
			ring.WorldPivot = CFrame.new()
			ring.Parent = seqOrdner
			table.insert(wirbel, ring)
		end
		task.spawn(function()
			local mitteCF = CFrame.new()
			while wirbel[1] and wirbel[1].Parent do
				local t = os.clock()
				for r, ring in wirbel do
					local neig = if r == 1 then 18 else -24
					ring:PivotTo(CFrame.new(hrp.Position + Vector3.new(0, -1.2 + r * 1.1 + math.sin(t * 3 + r) * 0.4, 0)) * CFrame.Angles(math.rad(neig), t * (if r == 1 then 4 else -5), 0) * mitteCF)
				end
				RunService.RenderStepped:Wait()
			end
		end)
	end
	-- Kamera: schraeg von vorne rechts auf Gesicht + Stab
	cam.CameraType = Enum.CameraType.Scriptable
	local function kameraVorne(abstand, hoehe, seite)
		return CFrame.lookAt(head.Position + vorne * abstand + hrp.CFrame.RightVector * seite + Vector3.new(0, hoehe, 0), head.Position + vorne * 3.5)
	end
	-- Effekte fuer PERFEKT/MAX
	local effekte = {}
	if episch or perfekt then
		local a = Instance.new("Attachment")
		a.Parent = hrp
		table.insert(effekte, a)
		table.insert(effekte, partikel(a, {
			Rate = if episch then 90 else 25, Lifetime = NumberRange.new(0.8, 1.4), Speed = NumberRange.new(2, 6), SpreadAngle = Vector2.new(180, 180),
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, if episch then 1.3 else 0.7), NumberSequenceKeypoint.new(1, 0) }), LightEmission = 1,
			Color = ColorSequence.new(if episch then rgb(255, 215, 90) else rgb(140, 255, 160)), Texture = "rbxasset://textures/particles/sparkles_main.dds",
		}))
		if episch then
			local licht = neu("PointLight", { Color = rgb(255, 210, 110), Range = 18, Brightness = 0, Parent = hrp })
			table.insert(effekte, licht)
			TweenService:Create(licht, TweenInfo.new(0.8), { Brightness = 4 }):Play()
			-- goldene Aura-Kugel (pulsiert) + Lichtring am Boden
			local aura = neu("Part", { Name = "Aura", Shape = Enum.PartType.Ball, Size = Vector3.one * 2, CFrame = hrp.CFrame, Anchored = true, CanCollide = false, CanQuery = false, CastShadow = false,
				Material = Enum.Material.Neon, Color = rgb(255, 205, 80), Transparency = 1, Parent = seqOrdner })
			table.insert(effekte, aura)
			TweenService:Create(aura, TweenInfo.new(0.6, Enum.EasingStyle.Back), { Size = Vector3.one * 9, Transparency = 0.82 }):Play()
			task.spawn(function()
				while aura.Parent do
					aura.CFrame = hrp.CFrame
					aura.Transparency = 0.8 + 0.06 * math.sin(os.clock() * 8)
					RunService.RenderStepped:Wait()
				end
			end)
			local ring = neu("Part", { Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.15, 3, 3), CFrame = CFrame.new(hrp.Position - Vector3.new(0, 2.7, 0)) * CFrame.Angles(0, 0, math.rad(90)),
				Anchored = true, CanCollide = false, CanQuery = false, Material = Enum.Material.Neon, Color = rgb(255, 225, 120), Transparency = 0.3, Parent = seqOrdner })
			table.insert(effekte, ring)
			TweenService:Create(ring, TweenInfo.new(1.2, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Size = Vector3.new(0.15, 12, 12), Transparency = 0.6 }):Play()
			table.insert(effekte, partikel(a, { -- Wind-Wirbel
				Rate = 25, Lifetime = NumberRange.new(0.6, 1), Speed = NumberRange.new(6, 10), SpreadAngle = Vector2.new(40, 180),
				Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.15), NumberSequenceKeypoint.new(1, 0.6) }), LightEmission = 0.6,
				Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.4), NumberSequenceKeypoint.new(1, 1) }),
				Color = ColorSequence.new(rgb(255, 250, 230)), Acceleration = Vector3.new(0, 6, 0), RotSpeed = NumberRange.new(-200, 200),
			}))
			TweenService:Create(farbKorrektur, TweenInfo.new(0.8), { TintColor = rgb(255, 235, 200) }):Play()
			grosserText("MAX!", "x" .. (res.multi or 5) .. " Glück", rgb(255, 215, 80))
		end
	end
	local T_HEBEN, T_LUFT, T_PUSTEN = 0.45, if episch then 0.6 else 0.35, if episch then 2.1 else 1.2
	local D_END = if episch then 6.5 else 5 -- beim Losfliegen waechst sie auf 7 (Flug-Groesse)
	local t0 = os.clock()
	local hauch = partikel(head, {
		Rate = 0, Lifetime = NumberRange.new(0.3, 0.5), Speed = NumberRange.new(4, 7), SpreadAngle = Vector2.new(12, 12),
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.2), NumberSequenceKeypoint.new(1, 0.6) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5), NumberSequenceKeypoint.new(1, 1) }), Color = ColorSequence.new(rgb(235, 245, 255)),
		EmissionDirection = Enum.NormalId.Front,
	})
	while true do
		local t = os.clock() - t0
		local gesamt = T_HEBEN + T_LUFT + T_PUSTEN
		if t >= gesamt then break end
		-- Arm heben (danach halten, beim Luftholen leicht zuruecknehmen)
		local heben = math.min(1, t / T_HEBEN)
		heben = heben * heben * (3 - 2 * heben)
		local luft = if t > T_HEBEN and t < T_HEBEN + T_LUFT then math.sin((t - T_HEBEN) / T_LUFT * math.pi) else 0
		arm(100 * heben - 30 * luft, 20 * heben)
		-- Ausholen: beim Luftholen zuruecklehnen (Storyboard Panel 3), beim Pusten nach vorne
		local pust = if t > T_HEBEN + T_LUFT then math.min(1, (t - T_HEBEN - T_LUFT) / 0.25) else 0
		lehn = 22 * luft - 10 * pust
		-- Kamera: anfangs naeher, bei MAX langsam herumfahren
		-- Kamera von rechts (Stabseite); bei MAX langsam nach vorne herumfahren
		local k = math.min(1, t / gesamt)
		cam.CFrame = cam.CFrame:Lerp(if episch then kameraVorne(3 - 3 * k, 1.5 + 4 * k, 10 + 4 * k) else kameraVorne(3, 1.5, 10), 0.15)
		-- Pusten: Blase waechst wackelnd am Ring
		if t > T_HEBEN + T_LUFT then
			hauch.Rate = 30
			local p = (t - T_HEBEN - T_LUFT) / T_PUSTEN
			local d = 0.4 + (D_END - 0.4) * (p ^ 1.3)
			local wackel = 1 + math.sin(t * 14) * 0.06 * (1 - p)
			local pos = ringMitte.Position + vorne * (d / 2)
			blase.Size = Vector3.new(d * wackel, d / wackel, d * wackel)
			blase.CFrame = CFrame.new(pos)
			innen.Size = blase.Size * 0.97
			innen.CFrame = blase.CFrame
			if episch then blase.Color = Color3.fromHSV((t * 0.6) % 1, 0.6, 1) end
			if funkenRein then funkenRein.Rate = if episch then 60 else 0 end
			film.Transparency = 0.45 + 0.5 * p
		end
		RunService.RenderStepped:Wait()
	end
	hauch.Rate = 0
	if funkenRein then funkenRein:Destroy() end
	for _, ring in wirbel do ring:Destroy() end
	-- Loesen: weisser Ring + Funken am Stab (Storyboard Panel 5)
	do
		local rp = ringMitte.Position
		local scheibe = neu("Part", { Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.1, 1.5, 1.5), CFrame = CFrame.lookAt(rp, rp + vorne) * CFrame.Angles(0, math.rad(90), 0),
			Anchored = true, CanCollide = false, CanQuery = false, CastShadow = false, Material = Enum.Material.Neon, Color = if episch then rgb(255, 230, 140) else rgb(255, 255, 255), Transparency = 0.35, Parent = seqOrdner })
		TweenService:Create(scheibe, TweenInfo.new(0.35, Enum.EasingStyle.Quad), { Size = Vector3.new(0.1, if episch then 14 else 8, if episch then 14 else 8), Transparency = 1 }):Play()
		local funken = neu("ParticleEmitter", { Rate = 0, Speed = NumberRange.new(8, 16), SpreadAngle = Vector2.new(180, 180), Lifetime = NumberRange.new(0.25, 0.5), LightEmission = 1,
			Color = ColorSequence.new(if episch then rgb(255, 215, 90) else rgb(255, 250, 220)), Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5), NumberSequenceKeypoint.new(1, 0) }),
			Texture = "rbxasset://textures/particles/sparkles_main.dds", Parent = scheibe })
		funken:Emit(if episch then 50 else 22)
		task.delay(0.8, function() scheibe:Destroy() end)
	end
	-- Loslassen: Blase loest sich, fliegt zum Startpunkt ueber dem Deck
	local start = blase.Position
	local ziel = Vector3.new(0, 9, 0)
	if episch then -- Druckwelle, Wackeln, Konfetti
		local welle = neu("Part", { Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.2, 2, 2), CFrame = CFrame.new(hrp.Position - Vector3.new(0, 2.6, 0)) * CFrame.Angles(0, 0, math.rad(90)), Anchored = true, CanCollide = false, CanQuery = false, Material = Enum.Material.Neon, Color = rgb(255, 225, 120), Transparency = 0.2, Parent = seqOrdner })
		TweenService:Create(welle, TweenInfo.new(0.7, Enum.EasingStyle.Quad), { Size = Vector3.new(0.2, 40, 40), Transparency = 1 }):Play()
		task.delay(0.8, function() welle:Destroy() end)
		konfetti()
		grosserText("x" .. (res.multi or 5) .. " GLÜCK!", "MAX-Blase fliegt los!", rgb(255, 215, 80))
	end
	local t1 = os.clock()
	local dauer = if episch then 0.45 else 0.6
	local basis = cam.CFrame
	while os.clock() - t1 < dauer do
		local a = (os.clock() - t1) / dauer
		local pos = start:Lerp(ziel, a * a) + Vector3.new(0, math.sin(a * math.pi) * 2, 0)
		blaseSetzen(blase, innen, pos, D_END + (7 - D_END) * a)
		local wackel = if episch then Vector3.new(math.random() - 0.5, math.random() - 0.5, 0) * 0.8 * (1 - a) else Vector3.zero
		cam.CFrame = basis:Lerp(CFrame.lookAt(pos - vorne * 22 + Vector3.new(0, 8, 0), pos + vorne * 10), a) + wackel
		arm(90 * (1 - a), 20 * (1 - a))
		lehn = -10 + 26 * math.sin(math.min(1, a * 1.6) * math.pi) * (1 - a) -- Rueckstoss: Koerper federt nach hinten
		RunService.RenderStepped:Wait()
	end
	armVerb:Disconnect()
	if gelenk then if c0 then gelenk.C0 = c0 else gelenk.Transform = CFrame.identity end end
	if huefte then if hc0 then huefte.C0 = hc0 else huefte.Transform = CFrame.identity end end
	stab:Destroy()
	hauch:Destroy()
	for _, e in effekte do e:Destroy() end
	return blase, innen, ziel
end

local function pusten()
	if pustetGerade then return end
	local pp = aufPustplatz()
	if not pp then return end
	pustetGerade = true
	local wert = zeigerWert
	if RunService:IsStudio() and spieler:GetAttribute("TestZeiger") then wert = spieler:GetAttribute("TestZeiger") end -- nur Studio-Test
	local _, qText = D.qualitaet(wert)
	pustLeiste.Visible, raus.Visible = false, false
	local maxId = 0
	for _, t in status.Tiere do maxId = math.max(maxId, t.id) end
	versteckAb = maxId + 1
	local ok, res = pcall(function() return R.Pusten:InvokeServer(wert) end)
	if not ok or not res or res.fehler then
		meldung(if ok and res then res.fehler else "Fehler beim Pusten", "schlecht")
		versteckAb = math.huge
		pustetGerade = false
		return
	end
	if res.zone == "max" then -- Leiste blitzt golden auf
		leisteBlitzt = true
		pustLeiste.Visible = true
		zeiger.Position = UDim2.new(wert, -4, 0, -5)
		local sc = pustLeiste:FindFirstChildOfClass("UIScale") or neu("UIScale", { Parent = pustLeiste })
		sc.Scale = 1.15
		leisteBlitz.BackgroundTransparency = 0.05
		TweenService:Create(sc, TweenInfo.new(0.45, Enum.EasingStyle.Back), { Scale = 1 }):Play()
		TweenService:Create(leisteBlitz, TweenInfo.new(0.5), { BackgroundTransparency = 1 }):Play()
		task.wait(0.55)
		leisteBlitzt = false
		pustLeiste.Visible = false
	end
	if res.zone ~= "max" then -- MAX zeigt die epische Animation selbst an
		grosserText(qText .. "  x" .. (res.multi or 1), "Glück" .. (if res.serie > 0 then " · Serie x" .. res.serie .. " (+" .. res.serie * 10 .. "%)" else ""),
			if res.zone == "perfekt" then rgb(120, 255, 140) elseif res.zone == "gut" then rgb(255, 220, 80) else rgb(255, 120, 120))
	end
	serieText.Text = if res.serie > 0 then "Serie x" .. res.serie else ""
	local hrp = spieler.Character and spieler.Character:FindFirstChild("HumanoidRootPart")
	local startPos = Vector3.new(0, 9, 0) -- ueber dem Wurfdeck, hier uebernimmt der Flug
	local okA, b, inn, pos = pcall(pusteAnimation, res)
	if not okA then warn("Puste-Animation:", b) b = nil end
	local ok2, err = pcall(sequenz, res, pos or startPos, b, inn)
	if not ok2 then
		warn("Sequenz-Fehler:", err)
		seqOrdner:ClearAllChildren()
		kameraZurueck()
		vignette.Visible = false
		enthHUD.Visible = false
		flugHUD.Visible = false
		speedLinien.Visible = false
		iris.Visible = false
		schwarz.BackgroundTransparency = 1
	end
	versteckAb = math.huge
	rucksackZeichnen()
	if tierFenster.Visible then tierFensterZeichnen() end
	pustetGerade = false
end
UIS.InputBegan:Connect(function(i, verarbeitet)
	if verarbeitet or not imKreis or pustetGerade then return end
	if i.UserInputType == Enum.UserInputType.MouseButton1 or i.UserInputType == Enum.UserInputType.Touch
		or i.KeyCode == Enum.KeyCode.Space or i.KeyCode == Enum.KeyCode.E or i.KeyCode == Enum.KeyCode.Return then
		pusten()
	elseif i.KeyCode == Enum.KeyCode.Q then
		kreisVerlassen(true)
	end
end)

-- ===== Fenster: Tier-Index als Forscher-Tagebuch (Vorlage Konzepte/index-tagebuch.webp) =====
-- Links Biom-Lesezeichen + Biom-Abzeichen + Belohnung, rechts 7 Tierkarten (4 + 3), unten Gesamt-Fortschritt.
local indexFenster, indexZeichnen
do
	local B, H = 1080, 620
	local GOLD, GOLD_D = rgb(242, 192, 82), rgb(150, 100, 30)
	local DUNKEL = rgb(72, 40, 24)
	local PAPIER, PAPIER_D = rgb(252, 243, 222), rgb(228, 208, 172)
	local SELTEN_FARBE = {
		Gewoehnlich = rgb(140, 140, 140), Ungewoehnlich = rgb(105, 165, 75), Selten = rgb(85, 135, 200),
		Episch = rgb(135, 85, 200), Legendaer = rgb(215, 165, 55), Mythisch = rgb(226, 220, 246),
	}
	local TAB_FARBE = {
		Wiese = rgb(96, 152, 52), Pilzwald = rgb(140, 56, 62), Sumpf = rgb(70, 96, 56),
		Wueste = rgb(168, 106, 50), Schnee = rgb(70, 92, 132), Kristall = rgb(120, 76, 152),
	}
	local gewaehlt = D.Biome[1].id

	indexFenster = neu("Frame", { Name = "IndexBuch", Size = UDim2.fromOffset(B, H), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), BackgroundTransparency = 1, Visible = false, ZIndex = 20, Parent = gui })
	local skala = neu("UIScale", { Parent = indexFenster })
	local function skalieren() -- Buch fuellt ~3/4 der Breite und ~4/5 der Hoehe (Reiter + Titel mitgerechnet)
		local v = cam.ViewportSize
		skala.Scale = math.clamp(math.min(v.X * 0.78 / (B + 110), v.Y * 0.76 / (H + 70)), 0.4, 2)
	end
	cam:GetPropertyChangedSignal("ViewportSize"):Connect(skalieren)
	skalieren()

	-- Einband, Seitenstapel, Seiten
	neu("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = rgb(255, 255, 255), ZIndex = 1, Parent = indexFenster }, {
		ecke(30), rand(5, DUNKEL),
		neu("UIGradient", { Color = ColorSequence.new(rgb(150, 72, 44), rgb(104, 48, 30)), Rotation = 90 }),
	})
	local FALZ = math.floor(B * 0.4) -- wie im Konzept: linke Seite schmaler, rechte breiter
	for _, seite in { { 36, FALZ - 44 }, { FALZ + 8, B - 44 - (FALZ + 8) } } do
		local x, SB = seite[1], seite[2]
		neu("Frame", { Size = UDim2.fromOffset(SB, H - 56), Position = UDim2.fromOffset(x + (if x < FALZ then -4 else 4), 32), BackgroundColor3 = PAPIER_D, ZIndex = 2, Parent = indexFenster }, { ecke(14), rand(2, rgb(170, 130, 90)) })
		neu("Frame", { Size = UDim2.fromOffset(SB, H - 60), Position = UDim2.fromOffset(x, 26), BackgroundColor3 = rgb(255, 255, 255), ZIndex = 3, Parent = indexFenster }, {
			ecke(14), rand(2, rgb(205, 178, 135)),
			-- zur Buchmitte hin etwas dunkler (Falz)
			neu("UIGradient", { Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, PAPIER), ColorSequenceKeypoint.new(0.85, PAPIER), ColorSequenceKeypoint.new(1, PAPIER_D) }), Rotation = if x < FALZ then 0 else 180 }),
		})
	end
	-- Lesezeichen-Band unten in der Mitte
	neu("Frame", { Size = UDim2.fromOffset(30, 64), Position = UDim2.fromOffset(FALZ - 11, H - 34), BackgroundColor3 = rgb(196, 46, 40), ZIndex = 5, Parent = indexFenster }, { ecke(4), rand(2, rgb(110, 20, 20)) })
	-- Gold-Ecken
	for _, e in { { 0, 0 }, { 1, 0 }, { 0, 1 }, { 1, 1 } } do
		neu("Frame", { Size = UDim2.fromOffset(64, 64), AnchorPoint = Vector2.new(e[1], e[2]), Position = UDim2.new(e[1], if e[1] == 0 then -8 else 8, e[2], if e[2] == 0 then -8 else 8), BackgroundColor3 = GOLD, ZIndex = 6, Parent = indexFenster }, {
			ecke(16), rand(3, GOLD_D),
			neu("UIGradient", { Color = ColorSequence.new(rgb(255, 255, 255), rgb(215, 200, 170)), Rotation = 90 }),
		})
	end
	-- Titel-Schild + Schliessen
	local schild = neu("Frame", { Size = UDim2.fromOffset(380, 78), AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, -46), BackgroundColor3 = GOLD, ZIndex = 7, Parent = indexFenster }, {
		ecke(20), rand(4, GOLD_D),
		neu("UIGradient", { Color = ColorSequence.new(rgb(255, 255, 255), rgb(222, 205, 170)), Rotation = 90 }),
	})
	local titel = text({ Size = UDim2.new(1, -40, 0.72, 0), Position = UDim2.new(0, 20, 0.14, 0), Text = "TIER-INDEX", TextColor3 = DUNKEL, RandDicke = 0, ZIndex = 8, Parent = schild })
	neu("UIStroke", { Thickness = 2, Color = rgb(255, 238, 180), Parent = titel })
	local zu = U.bild("I_Kreuz", { Size = UDim2.fromOffset(70, 70), Position = UDim2.new(1, -52, 0, -26), ZIndex = 9, Parent = indexFenster }, "ImageButton")
	druckEffekt(zu)
	zu.Activated:Connect(function() indexFenster.Visible = false end)

	local dyn = neu("Frame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 4, Parent = indexFenster })

	-- 3D-Bild eines Tiers (unbekannt = braune Silhouette)
	local function tierBild(vp, artId, silhouette)
		local m = TM.bauen(artId, 1, 1)
		if not m then return end
		if silhouette then
			for _, p in m:GetDescendants() do
				if p:IsA("BasePart") then
					if p:IsA("MeshPart") then p.TextureID = "" end
					p.Color = rgb(118, 94, 74)
					p.Material = Enum.Material.SmoothPlastic
				elseif p:IsA("ParticleEmitter") or p:IsA("PointLight") then
					p:Destroy()
				end
			end
			vp.Ambient, vp.LightColor = rgb(255, 255, 255), rgb(0, 0, 0) -- flach wie ein Schattenriss
		end
		m:PivotTo(CFrame.Angles(0, math.rad(-28), 0))
		m.Parent = vp
		local a = m:GetExtentsSize()
		local h = a.Y
		local vc = Instance.new("Camera")
		vc.FieldOfView = 34
		local dist = math.max(h, a.Z, a.X) * 1.55
		vc.CFrame = CFrame.lookAt(Vector3.new(dist * 0.32, h * 0.7, -dist), Vector3.new(0, h * 0.46, 0))
		vc.Parent = vp
		vp.CurrentCamera = vc
	end

	local function tierKarte(t, x, y, w, h)
		local bekannt = status.Index[t.id]
		local k = neu("Frame", { Size = UDim2.fromOffset(w, h), Position = UDim2.fromOffset(x, y), BackgroundColor3 = rgb(247, 235, 210), ZIndex = 4, Parent = dyn }, { ecke(10), rand(3, GOLD) })
		for _, e in { { 0, 0 }, { 1, 0 }, { 0, 1 }, { 1, 1 } } do -- Foto-Ecken
			neu("Frame", { Size = UDim2.fromOffset(16, 16), AnchorPoint = Vector2.new(e[1], e[2]), Position = UDim2.new(e[1], if e[1] == 0 then -3 else 3, e[2], if e[2] == 0 then -3 else 3), BackgroundColor3 = GOLD, Rotation = 45, ZIndex = 7, Parent = k }, { rand(1.5, GOLD_D) })
		end
		local bh = math.floor(h * 0.6)
		local vp = neu("ViewportFrame", { Size = UDim2.fromOffset(w - 12, bh), Position = UDim2.fromOffset(6, 6), BackgroundColor3 = if bekannt then (BIOM_FARBE[t.biom] or rgb(200, 220, 180)):Lerp(rgb(255, 255, 255), 0.55) else rgb(236, 222, 194), ZIndex = 5, Parent = k }, { ecke(7) })
		tierBild(vp, t.id, not bekannt)
		if bekannt then -- rotes Siegel mit Pfote
			local siegel = neu("Frame", { Size = UDim2.fromOffset(32, 32), Position = UDim2.new(1, -30, 0, -6), BackgroundColor3 = rgb(168, 36, 36), ZIndex = 8, Parent = k }, { neu("UICorner", { CornerRadius = UDim.new(0.5, 0) }), rand(2, rgb(105, 18, 18)) })
			U.icon("Pfote", { Size = UDim2.fromScale(0.72, 0.72), Position = UDim2.fromScale(0.14, 0.14), ZIndex = 9, Parent = siegel })
		end
		text({ Size = UDim2.new(1, -10, 0, 24), Position = UDim2.fromOffset(5, bh + 10), Text = if bekannt then t.name else "???", TextColor3 = DUNKEL, RandDicke = 0, ZIndex = 5, Parent = k })
		local sf = SELTEN_FARBE[t.selten] or rgb(140, 140, 140)
		local streifen = neu("Frame", { Size = UDim2.new(1, -12, 0, 26), Position = UDim2.new(0, 6, 1, -32), BackgroundColor3 = sf, ZIndex = 5, Parent = k }, { ecke(6) })
		text({ Size = UDim2.new(1, -10, 0.8, 0), Position = UDim2.new(0, 5, 0.1, 0), Text = D.Seltenheit[t.selten].name, TextColor3 = if t.selten == "Mythisch" then DUNKEL else rgb(255, 255, 255), RandDicke = if t.selten == "Mythisch" then 0 else 2, ZIndex = 6, Parent = streifen })
	end

	indexZeichnen = function()
		dyn:ClearAllChildren()
		-- Gesamtzaehler + Zaehler je Biom
		local gesamt, hat = 0, 0
		local proBiom = {}
		for _, t in D.TierListe do
			gesamt += 1
			proBiom[t.biom] = proBiom[t.biom] or { n = 0, voll = 0 }
			proBiom[t.biom].voll += 1
			if status.Index[t.id] then
				hat += 1
				proBiom[t.biom].n += 1
			end
		end

		-- Lesezeichen links
		for i, b in D.Biome do
			local an = b.id == gewaehlt
			local f = TAB_FARBE[b.id] or rgb(120, 120, 120)
			local w = if an then 262 else 238
			local tab = neu("TextButton", { Size = UDim2.fromOffset(w, 62), Position = UDim2.fromOffset(-72, 64 + (i - 1) * 76), BackgroundColor3 = if an then f:Lerp(rgb(255, 255, 255), 0.18) else f, Text = "", AutoButtonColor = false, ZIndex = if an then 3 else 2, Parent = dyn }, { ecke(12), rand(3, if an then GOLD else f:Lerp(rgb(0, 0, 0), 0.4)) })
			if an then -- Pfeilspitze nach rechts
				neu("Frame", { Size = UDim2.fromOffset(44, 44), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(1, 0, 0.5, 0), Rotation = 45, BackgroundColor3 = tab.BackgroundColor3, ZIndex = 2, Parent = tab }, { ecke(6) })
			end
			U.icon(U.BIOM_ICON[b.id] or "Wiese", { Size = UDim2.fromOffset(46, 46), Position = UDim2.fromOffset(14, 8), ZIndex = 4, Parent = tab })
			local p = proBiom[b.id] or { n = 0, voll = 0 }
			text({ Size = UDim2.new(1, -84, 0, 34), Position = UDim2.fromOffset(68, 6), Text = b.name, TextXAlignment = Enum.TextXAlignment.Left, RandDicke = 2, ZIndex = 4, Parent = tab })
			text({ Size = UDim2.new(1, -84, 0, 18), Position = UDim2.fromOffset(68, 38), Text = p.n .. "/" .. p.voll .. (if status.IndexBelohnt[b.id] then " · fertig" else ""), TextColor3 = rgb(255, 240, 200), TextXAlignment = Enum.TextXAlignment.Left, RandDicke = 2, ZIndex = 4, Parent = tab })
			druckEffekt(tab)
			tab.Activated:Connect(function()
				if gewaehlt ~= b.id then
					gewaehlt = b.id
					indexZeichnen()
				end
			end)
		end

		-- Biom-Abzeichen + Fortschritt
		local bio = D.Biome[1]
		for _, b in D.Biome do if b.id == gewaehlt then bio = b end end
		local p = proBiom[bio.id] or { n = 0, voll = 0 }
		local kreis = neu("Frame", { Size = UDim2.fromOffset(190, 190), Position = UDim2.fromOffset(224, 58), BackgroundColor3 = rgb(255, 255, 255), ZIndex = 4, Parent = dyn }, {
			neu("UICorner", { CornerRadius = UDim.new(0.5, 0) }), rand(9, GOLD),
			neu("UIGradient", { Color = ColorSequence.new(rgb(185, 225, 250), (BIOM_FARBE[bio.id] or rgb(150, 200, 120)):Lerp(rgb(255, 255, 255), 0.25)), Rotation = 90 }),
		})
		U.icon(U.BIOM_ICON[bio.id] or "Wiese", { Size = UDim2.fromScale(0.72, 0.72), Position = UDim2.fromScale(0.14, 0.1), ZIndex = 5, Parent = kreis })
		local pille = neu("Frame", { Size = UDim2.fromOffset(122, 50), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 1, -4), BackgroundColor3 = rgb(96, 62, 30), ZIndex = 6, Parent = kreis }, { ecke(16), rand(4, GOLD) })
		text({ Size = UDim2.new(1, -16, 0.78, 0), Position = UDim2.new(0, 8, 0.11, 0), Text = p.n .. "/" .. p.voll, TextColor3 = rgb(255, 236, 190), RandDicke = 0, ZIndex = 7, Parent = pille })
		text({ Size = UDim2.fromOffset(210, 28), Position = UDim2.fromOffset(214, 272), Text = bio.name, TextColor3 = DUNKEL, RandDicke = 0, ZIndex = 4, Parent = dyn })

		-- Belohnung
		local box = neu("Frame", { Size = UDim2.fromOffset(204, 100), Position = UDim2.fromOffset(217, 318), BackgroundColor3 = rgb(250, 238, 210), ZIndex = 4, Parent = dyn }, { ecke(14), rand(4, GOLD) })
		local erhalten = status.IndexBelohnt[bio.id]
		U.icon(if erhalten then "Haken" else "Muenze", { Size = UDim2.fromOffset(62, 62), Position = UDim2.fromOffset(10, 19), ZIndex = 5, Parent = box })
		text({ Size = UDim2.fromOffset(118, 26), Position = UDim2.fromOffset(78, 16), Text = if erhalten then "Belohnung" else "Belohnung:", TextColor3 = DUNKEL, RandDicke = 0, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 5, Parent = box })
		text({ Size = UDim2.fromOffset(118, 38), Position = UDim2.fromOffset(78, 44), Text = if erhalten then "erhalten!" else "$" .. D.format(D.IndexBelohnung[bio.id] or 0), TextColor3 = if erhalten then rgb(70, 150, 60) else DUNKEL, RandDicke = 0, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 5, Parent = box })
		text({ Size = UDim2.fromOffset(204, 20), Position = UDim2.fromOffset(217, 426), Text = if erhalten then "" else "Fang alle " .. p.voll .. " Tiere dieses Bioms.", TextColor3 = U.BRAUN, RandDicke = 0, ZIndex = 4, Parent = dyn })

		-- Tierkarten rechts: 4 oben, 3 darunter mittig
		local liste = {}
		for _, t in D.TierListe do
			if t.biom == bio.id then table.insert(liste, t) end
		end
		local x0, abst = FALZ + 24, 12
		local w = math.floor((B - 44 - x0 - 16 - 3 * abst) / 4)
		local h = 212
		for i, t in liste do
			local reihe = if i <= 4 then 0 else 1
			local inReihe = if reihe == 0 then math.min(#liste, 4) else #liste - 4
			local spalte = if reihe == 0 then i - 1 else i - 5
			local breite = inReihe * w + (inReihe - 1) * abst
			local start = x0 + (4 * w + 3 * abst - breite) / 2
			tierKarte(t, start + spalte * (w + abst), 48 + reihe * (h + 16), w, h)
		end

		-- Gesamt-Fortschritt unten rechts
		local leiste = neu("Frame", { Size = UDim2.fromOffset(4 * w + 3 * abst, 54), Position = UDim2.fromOffset(x0, H - 96), BackgroundColor3 = rgb(250, 238, 210), ZIndex = 4, Parent = dyn }, { ecke(16), rand(4, GOLD) })
		text({ Size = UDim2.fromOffset(210, 34), Position = UDim2.fromOffset(16, 10), Text = "Entdeckt: " .. hat .. "/" .. gesamt, TextColor3 = DUNKEL, RandDicke = 0, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 5, Parent = leiste })
		local spur = neu("Frame", { Size = UDim2.new(1, -250, 0, 22), Position = UDim2.fromOffset(234, 16), BackgroundColor3 = rgb(120, 92, 62), ZIndex = 5, Parent = leiste }, { ecke(11) })
		neu("Frame", { Size = UDim2.fromScale(math.clamp(hat / math.max(gesamt, 1), 0.04, 1), 1), BackgroundColor3 = rgb(255, 255, 255), ZIndex = 6, Parent = spur }, {
			ecke(11), neu("UIGradient", { Color = ColorSequence.new(rgb(120, 200, 255), rgb(50, 130, 230)), Rotation = 90 }),
		})
	end
end

-- ===== Fenster: Einstellungen =====
local optFenster, optInhalt = fenster("Einstellungen", 460, 260)
local schnellKnopf = knopf({ Size = UDim2.new(1, -10, 0, 56), Text = "", LayoutOrder = 1, ZIndex = 22, Parent = optInhalt }, rgb(150, 150, 160))
text({ Size = UDim2.new(1, -10, 0, 44), Text = "Überspringt die Tier-Sicht bei gewöhnlichen und ungewöhnlichen Tieren.", TextColor3 = U.BRAUN, RandDicke = 0, LayoutOrder = 2, ZIndex = 22, Parent = optInhalt })
local function optZeichnen()
	local an = status.Einstellungen and status.Einstellungen.Schnell
	schnellKnopf.Text = "Schnelle Enthüllung: " .. (if an then "AN" else "AUS")
	schnellKnopf.BackgroundColor3 = if an then rgb(90, 200, 110) else rgb(150, 150, 160)
end
schnellKnopf.Activated:Connect(function()
	R.Einstellung:FireServer("Schnell", not (status.Einstellungen and status.Einstellungen.Schnell))
end)
optZeichnen()

local function alleFensterZu()
	tierFenster.Visible, seifenFenster.Visible, indexFenster.Visible, optFenster.Visible, verkaufFenster.Visible = false, false, false, false, false
end
seitenKnopf("Index", 70, rgb(150, 110, 230), function()
	local war = indexFenster.Visible
	alleFensterZu()
	if not war then
		indexZeichnen()
		indexFenster.Visible = true
	end
end)
seitenKnopf("Optionen", 140, rgb(120, 130, 150), function()
	local war = optFenster.Visible
	alleFensterZu()
	optFenster.Visible = not war
end)

R.LadenOeffnen.OnClientEvent:Connect(function(art)
	if art == "tiere" then -- Verkaufsladen
		alleFensterZu()
		verkaufZeichnen()
		verkaufFenster.Visible = true
	elseif art == "index" then
		alleFensterZu()
		indexZeichnen()
		indexFenster.Visible = true
	end
end)

local ersterStatus = true
R.Status.OnClientEvent:Connect(function(s)
	local altPlaetze = status.Plaetze
	status = s
	status.IndexBelohnt = status.IndexBelohnt or {}
	status.Einstellungen = status.Einstellungen or { Schnell = false }
	rucksackZeichnen()
	if tierFenster.Visible then tierFensterZeichnen() end
	if verkaufFenster.Visible then verkaufZeichnen() end
	if seifenFenster.Visible then seifenZeichnen() end
	if indexFenster.Visible then indexZeichnen() end
	optZeichnen()
	if not ersterStatus and s.Plaetze > altPlaetze then
		task.delay(0.4, function()
			grosserText("GEHEGE VERGRÖSSERT!", "Platz für " .. s.Plaetze .. " Tiere", rgb(140, 255, 160))
			konfetti()
		end)
	end
	ersterStatus = false
end)

-- ===== x2-Blase beim Training =====
local x2Knopf = U.bild("I_Boost", { Size = UDim2.fromOffset(120, 120), Visible = false, ZIndex = 30, Parent = gui }, "ImageButton")
text({ Size = UDim2.fromScale(0.6, 0.45), Position = UDim2.fromScale(0.2, 0.26), Text = "x2", RandDicke = 4, ZIndex = 31, Parent = x2Knopf })
local x2Skala = neu("UIScale", { Parent = x2Knopf })
local x2Version = 0
R.X2Angebot.OnClientEvent:Connect(function()
	x2Version += 1
	local v = x2Version
	x2Knopf.Position = UDim2.new(rng:NextNumber(0.25, 0.65), 0, rng:NextNumber(0.25, 0.55), 0)
	x2Knopf.Visible = true
	task.spawn(function()
		while x2Knopf.Visible and v == x2Version do
			x2Skala.Scale = 1 + math.sin(os.clock() * 8) * 0.08
			RunService.RenderStepped:Wait()
		end
	end)
	task.delay(6, function()
		if v == x2Version then x2Knopf.Visible = false end
	end)
end)
x2Knopf.Activated:Connect(function()
	x2Knopf.Visible = false
	R.X2Nehmen:FireServer()
end)
R.X2Aktiv.OnClientEvent:Connect(function(sek)
	trainTitel.Text = "x2 TRAINING!"
	trainTitel.TextColor3 = rgb(255, 160, 50)
	task.delay(sek, function()
		trainTitel.Text = "Tritt auf den Blasebalg!"
		trainTitel.TextColor3 = rgb(255, 255, 255)
	end)
end)

-- ===== Einfuehrung (erste Minute) =====
local tutText = text({ Size = UDim2.fromOffset(760, 40), Position = UDim2.new(0.5, -380, 0, 160), Text = "", TextColor3 = rgb(255, 230, 80), Visible = false, RandDicke = 3, Parent = gui })
local tutPfeil = U.icon("PfeilHoch", { Size = UDim2.fromOffset(60, 50), Position = UDim2.new(0.5, -30, 1, -175), Rotation = 180, Visible = false, Parent = gui })
local TUT_TEXT = {
	"Geh zum Trainingsplatz beim Tier-Index und stell dich aufs Pedal!",
	"Geh zum Wurfplatz und puste deine erste Blase!",
	"Klick dein Tier im Rucksack an und stell es ins Gehege!",
}
local a0 = Instance.new("Attachment")
a0.Parent = workspace.Terrain
local a1 = Instance.new("Attachment")
a1.Parent = workspace.Terrain
local beam = neu("Beam", { Color = ColorSequence.new(rgb(255, 220, 40)), Width0 = 0.8, Width1 = 0.8, FaceCamera = true, LightEmission = 1, Transparency = NumberSequence.new(0.25), Segments = 1, Enabled = false, Attachment0 = a0, Attachment1 = a1, Parent = workspace.Terrain })
RunService.Heartbeat:Connect(function()
	local schritt = spieler:GetAttribute("Tutorial") or 4
	local aktiv = schritt < 4 and not pustetGerade
	tutText.Visible = aktiv
	tutPfeil.Visible = aktiv and schritt == 3
	beam.Enabled = false
	if not aktiv then return end
	tutText.Text = TUT_TEXT[schritt] or ""
	if schritt == 3 then
		tutPfeil.Position = UDim2.new(0.5, -30, 1, -175 + math.sin(os.clock() * 6) * 6)
		return
	end
	local hrp = spieler.Character and spieler.Character:FindFirstChild("HumanoidRootPart")
	local g = meinGrundstueck()
	local wp = Map:FindFirstChild("Wurfplatz")
	local ziel = if schritt == 1 then (hrp and freieMaschine(hrp.Position)) else (wp and wp:FindFirstChild("Platte"))
	if hrp and ziel then
		a0.WorldPosition = hrp.Position - Vector3.new(0, 2.5, 0)
		a1.WorldPosition = ziel.Position + Vector3.new(0, 0.6, 0)
		beam.Enabled = (hrp.Position - ziel.Position).Magnitude > 9
	end
end)

-- ===== Gehege-Tiere laufen herum (nur lokal), Vögel schweben und schlagen mit den Flügeln =====
local wandern = {} -- [model] = Zustand
RunService.Heartbeat:Connect(function(dt)
	local kp = cam.CFrame.Position
	local zeit = os.clock()
	for _, g in Grund:GetChildren() do
		local ordner = g:FindFirstChild("GehegeTiere")
		local fl = g:FindFirstChild("GehegeFlaeche")
		if not ordner or not fl or (fl.Position - kp).Magnitude > 260 then continue end
		for _, m in ordner:GetChildren() do
			if not m:IsA("Model") or not m.PrimaryPart then continue end
			local w = wandern[m]
			if not w then
				local pv = m:GetPivot()
				w = { pos = pv.Position, blick = pv.LookVector, warte = rng:NextNumber(0, 3), tempo = rng:NextNumber(3, 5), phase = rng:NextNumber(0, 6), schwebt = m:GetAttribute("Schwebt"), fluegel = {} }
				for _, p in m:GetDescendants() do
					if p:IsA("BasePart") and p.Name == "Fluegel" then w.fluegel[p] = pv:ToObjectSpace(p.CFrame) end
				end
				wandern[m] = w
				m.Destroying:Once(function() wandern[m] = nil end)
			end
			local hop = 0
			if w.warte > 0 then
				w.warte -= dt
			else
				if not w.ziel then
					local s = fl.Size
					local z = fl.CFrame * CFrame.new(rng:NextNumber(-s.X / 2 + 4, s.X / 2 - 4), 0, rng:NextNumber(-s.Z / 2 + 4, s.Z / 2 - 4))
					w.ziel = Vector3.new(z.X, w.pos.Y, z.Z)
				end
				local weg = w.ziel - w.pos
				if weg.Magnitude < 0.5 then
					w.ziel = nil
					w.warte = rng:NextNumber(1.5, 5)
				else
					w.pos += weg.Unit * math.min(weg.Magnitude, w.tempo * dt)
					w.blick = weg.Unit
					w.phase += dt * 10
					hop = math.abs(math.sin(w.phase)) * 0.4
				end
			end
			if w.schwebt then hop = 2.5 + math.sin(zeit * 2 + w.phase) * 0.5 end
			local cf = CFrame.lookAt(w.pos, w.pos + Vector3.new(w.blick.X, 0, w.blick.Z)) + Vector3.new(0, hop, 0)
			m:PivotTo(cf)
			if next(w.fluegel) then
				local ang = math.sin(zeit * (if w.schwebt then 12 else 3) + w.phase) * (if w.schwebt then 0.6 else 0.15)
				for p, off in w.fluegel do
					local seite = if off.Position.X < 0 then -1 else 1
					local scharnier = -seite * p.Size.X / 2
					p.CFrame = cf * off * CFrame.new(scharnier, p.Size.Y / 2, 0) * CFrame.Angles(0, 0, seite * ang) * CFrame.new(-scharnier, -p.Size.Y / 2, 0)
				end
			end
		end
	end
end)

print("Bubble Safari Client bereit")
