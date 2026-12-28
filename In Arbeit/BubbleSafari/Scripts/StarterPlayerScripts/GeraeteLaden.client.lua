-- Bubble Safari: Kauffenster im Geraeteladen (LocalScript). Links das gewaehlte Trainingsgeraet in 3D, rechts alle 10 Stufen.
-- Oeffnet ueber den Prompt am Laden (Remote LadenOeffnen "geraete"). Gekauft wird der Reihe nach (Server prueft: GeraetKaufen).
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local D = require(RS:WaitForChild("Daten"))
local N = require(RS:WaitForChild("NeuUI"))
local U = require(RS:WaitForChild("UIStil"))
local G = require(RS:WaitForChild("TrainingsGeraet"))
local ich = Players.LocalPlayer
local Remotes = RS:WaitForChild("Remotes")
local kaufen, oeffnen = Remotes:WaitForChild("GeraetKaufen"), Remotes:WaitForChild("LadenOeffnen")
local neu, text, knopf = N.neu, N.text, N.knopf
local rgb = Color3.fromRGB
local LINKS, GRUEN, GELB = Enum.TextXAlignment.Left, rgb(150, 255, 110), rgb(255, 222, 80)
local ANZAHL = #D.Blasebaelge

local gui = neu("ScreenGui", { Name = "GeraeteUI", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 2, ZIndexBehavior = Enum.ZIndexBehavior.Sibling, Parent = ich:WaitForChild("PlayerGui") })
local f, innen = N.fenster({ gui = gui, name = "GeraeteLaden", titel = "Geräteladen", icon = "PfeilHoch", farbe = N.FARBE.Blau, B = 1120, H = 640 })
local function stufe() return ich:GetAttribute("Blasebalg") or 1 end
local function geld() return ich:GetAttribute("Geld") or 0 end

-- 3D-Bild eines Geraets; gibt eine Funktion drehen(winkel) zurueck
local function bild(vp, st, nah)
	for _, c in vp:GetChildren() do if c:IsA("Model") or c:IsA("Camera") then c:Destroy() end end
	local m = G.schaustueck(st)
	m.Parent = vp
	local mitte = m:GetPivot().Position + Vector3.new(0, m:GetAttribute("Hoehe") * 0.48, 0)
	local weit = math.max(m:GetAttribute("Hoehe") * 1.02, m:GetAttribute("Breite") * nah) / 2 / math.tan(math.rad(15)) + 4
	local cam = neu("Camera", { FieldOfView = 30, Parent = vp })
	vp.CurrentCamera = cam
	local function drehen(w)
		cam.CFrame = CFrame.lookAt(mitte + CFrame.Angles(0, w, 0):VectorToWorldSpace(Vector3.new(0, 0.2, -1).Unit) * weit, mitte)
	end
	drehen(-0.35)
	return drehen
end
local function viewport(props)
	props.BackgroundTransparency, props.Ambient, props.LightColor, props.LightDirection = 1, rgb(190, 190, 200), rgb(255, 250, 240), Vector3.new(-0.5, -1, 0.8)
	return neu("ViewportFrame", props)
end

-- links: Buehne
local buehne = N.zeile({ Size = UDim2.new(0, 372, 1, -8), Position = UDim2.fromOffset(4, 4), Parent = innen })
local gross = viewport({ Size = UDim2.new(1, -12, 0, 318), Position = UDim2.fromOffset(6, 6), ZIndex = 2, Parent = buehne })
local nameText = text({ Size = UDim2.new(1, -24, 0, 42), Position = UDim2.fromOffset(12, 326), RandDicke = 4, ZIndex = 3, Parent = buehne })
local xpText = text({ Size = UDim2.new(1, -24, 0, 34), Position = UDim2.fromOffset(12, 372), TextColor3 = GRUEN, RandDicke = 3, RichText = true, ZIndex = 3, Parent = buehne })
local infoText = text({ Size = UDim2.new(1, -24, 0, 24), Position = UDim2.fromOffset(12, 410), TextColor3 = N.MATT, ZIndex = 3, Parent = buehne })
local kauf = knopf({ Size = UDim2.new(1, -32, 0, 82), Position = UDim2.new(0, 16, 1, -96), Text = "", ZIndex = 3, Parent = buehne }, N.FARBE.Gruen)
local ton = neu("Sound", { SoundId = G.TON, Volume = 0.6, PlaybackRegionsEnabled = true, PlaybackRegion = NumberRange.new(9, 11.9), Parent = gui })

-- rechts: Geld + 10 Karten
local geldBox = N.zeile({ Size = UDim2.fromOffset(330, 52), Position = UDim2.fromOffset(392, 4), Parent = innen })
U.icon("Geld2", { Size = UDim2.fromOffset(60, 60), Position = UDim2.fromOffset(4, -5), ZIndex = 2, Parent = geldBox })
local geldLabel = text({ Size = UDim2.new(1, -88, 0, 34), Position = UDim2.fromOffset(74, 8), TextColor3 = GRUEN, RandDicke = 3, TextXAlignment = LINKS, Parent = geldBox })
text({ Size = UDim2.fromOffset(330, 28), Position = UDim2.fromOffset(736, 16), Text = "Mehr XP pro Pusten!", TextColor3 = N.MATT, Parent = innen })
local wahl, drehen, winkel = 1, nil, 0
local karten = {}
local zeichnen

local function waehlen(i)
	if wahl ~= i or not drehen then
		wahl, winkel = i, 0
		drehen = bild(gross, i, 1.02)
	end
	zeichnen()
end
for i, b in D.Blasebaelge do
	local sp, re = (i - 1) % 5, (i - 1) // 5
	local k = N.flaeche({ Name = "Geraet" .. i, Size = UDim2.fromOffset(126, 226), Position = UDim2.fromOffset(392 + sp * 136, 70 + re * 242), Parent = innen }, b.farbe, 14, 4)
	k.Innen.Glanz.Size = UDim2.new(1, -10, 0.12, 0)
	local vp = viewport({ Size = UDim2.new(1, -4, 0, 132), Position = UDim2.fromOffset(2, 22), ZIndex = 3, Parent = k })
	text({ Size = UDim2.fromOffset(40, 30), Position = UDim2.fromOffset(6, 6), Text = tostring(i), RandDicke = 3, TextXAlignment = LINKS, ZIndex = 5, Parent = k })
	text({ Size = UDim2.new(1, -8, 0, 26), Position = UDim2.fromOffset(4, 156), Text = "+" .. b.xp .. " XP", TextColor3 = GRUEN, RandDicke = 3, ZIndex = 5, Parent = k })
	local unten = text({ Size = UDim2.new(1, -8, 0, 28), Position = UDim2.fromOffset(4, 186), RandDicke = 3, ZIndex = 5, Parent = k })
	local haken = U.icon("Haken", { Size = UDim2.fromOffset(44, 44), Position = UDim2.new(1, -44, 0, 2), ZIndex = 6, Parent = k })
	local schloss = U.icon("Schloss", { Size = UDim2.fromOffset(38, 38), Position = UDim2.new(1, -40, 0, 4), ZIndex = 6, Parent = k })
	local klick = neu("TextButton", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Text = "", ZIndex = 8, Parent = k })
	klick.Activated:Connect(function() waehlen(i) end)
	karten[i] = { k = k, vp = vp, unten = unten, haken = haken, schloss = schloss }
end

function zeichnen()
	local st, g = stufe(), geld()
	geldLabel.Text = "$" .. D.format(g)
	for i, e in karten do
		local b = D.Blasebaelge[i]
		local hat, dran = i <= st, i == st + 1
		e.haken.Visible, e.schloss.Visible = hat, i > st + 1
		e.vp.ImageColor3 = if hat or dran then Color3.new(1, 1, 1) else rgb(150, 155, 180)
		local h, s, v = b.farbe:ToHSV()
		N.faerben(e.k, if hat or dran then Color3.fromHSV(h, math.clamp(s, 0.25, 0.6), math.clamp(v, 0.6, 0.85)) else rgb(84, 96, 130))
		e.k.UIStroke.Color = if i == wahl then GELB else N.DUNKEL
		e.unten.Text = if i == st then "Aktiv" elseif hat then "Gekauft" else "$" .. D.format(b.preis)
		e.unten.TextColor3 = if i == st then GELB elseif hat then N.MATT elseif dran and g >= b.preis then GRUEN else rgb(255, 255, 255)
	end
	local b = D.Blasebaelge[wahl]
	nameText.Text = b.name
	xpText.Text = if wahl > st then D.Blasebaelge[st].xp .. " → " .. b.xp .. " XP" else "+" .. b.xp .. " XP pro Pusten"
	infoText.Text = ""
	if wahl == st then
		kauf.Text, kauf.BackgroundColor3 = "Aktiv", N.FARBE.Grau
	elseif wahl < st then
		kauf.Text, kauf.BackgroundColor3 = "Gekauft", N.FARBE.Grau
	elseif wahl == st + 1 then
		kauf.Text, kauf.BackgroundColor3 = "$" .. D.format(b.preis), if g >= b.preis then N.FARBE.Gruen else N.FARBE.Grau
		if g < b.preis then infoText.Text = "Dir fehlen noch $" .. D.format(b.preis - g) end
	else
		kauf.Text, kauf.BackgroundColor3 = "$" .. D.format(b.preis), N.FARBE.Grau
		infoText.Text = "Kauf zuerst das " .. D.Blasebaelge[wahl - 1].name
	end
end
kauf.Activated:Connect(function()
	if wahl == stufe() + 1 and geld() >= D.Blasebaelge[wahl].preis then
		kaufen:FireServer(wahl)
	else -- kurzes Wackeln statt Meldung
		local p = UDim2.new(0, 16, 1, -96)
		kauf.Position = p + UDim2.fromOffset(9, 0)
		TweenService:Create(kauf, TweenInfo.new(0.35, Enum.EasingStyle.Elastic), { Position = p }):Play()
	end
end)

local geladen = false
local function auf()
	if not geladen then -- Bilder erst beim ersten Oeffnen bauen
		geladen = true
		task.spawn(function()
			for i, e in karten do
				bild(e.vp, i, 1.0)
				task.wait()
			end
		end)
	end
	f.Visible = true
	waehlen(math.min(stufe() + 1, ANZAHL))
end
oeffnen.OnClientEvent:Connect(function(art) if art == "geraete" then auf() end end)

-- gekauft: neues Geraet ploppt gross ins Bild
local vorher = ich:GetAttribute("Blasebalg")
ich:GetAttributeChangedSignal("Blasebalg"):Connect(function()
	local st = stufe()
	if vorher and st > vorher and f.Visible then
		ton:Play()
		waehlen(st)
		local s = gross:FindFirstChild("Pop") or neu("UIScale", { Name = "Pop", Parent = gross })
		s.Scale = 0.3
		TweenService:Create(s, TweenInfo.new(0.5, Enum.EasingStyle.Back), { Scale = 1 }):Play()
		task.delay(2.2, function() if f.Visible and wahl == st and stufe() == st and st < ANZAHL then waehlen(st + 1) end end)
	end
	vorher = st
	if f.Visible then zeichnen() end
end)
RunService.RenderStepped:Connect(function(dt)
	if f.Visible and drehen then
		winkel += dt
		drehen(-0.35 + 0.75 * math.sin(winkel * 0.8)) -- schwenkt hin und her, nie ganz von der schmalen Seite
	end
end)

-- "Neues Geraet!" ueber dem Laden, sobald das Geld reicht
local bb
task.spawn(function()
	local laden = workspace:WaitForChild("Map"):WaitForChild("Hub"):WaitForChild("GeraeteStand", 60)
	local schild = laden and laden:WaitForChild("SchildText", 60)
	if not schild then return end
	bb = neu("BillboardGui", { Name = "GeraeteHinweis", Adornee = schild, Size = UDim2.fromOffset(230, 46), StudsOffsetWorldSpace = Vector3.new(0, 20, 0), MaxDistance = 220, LightInfluence = 0, Enabled = false, ResetOnSpawn = false, Parent = gui.Parent })
	text({ Size = UDim2.fromScale(1, 1), Text = "Neues Gerät!", TextColor3 = GELB, RandDicke = 3, Parent = bb })
end)
local letzte = ""
local function fehltGeld() local b = D.Blasebaelge[wahl] return wahl == stufe() + 1 and geld() < b.preis end -- Restbetrag mitzaehlen
local function pruefen()
	local n = D.Blasebaelge[stufe() + 1]
	if bb then bb.Enabled = n ~= nil and geld() >= n.preis end
	if f.Visible then
		geldLabel.Text = "$" .. D.format(geld())
		local sig = stufe() .. tostring(n and geld() >= n.preis)
		if sig ~= letzte or fehltGeld() then letzte = sig zeichnen() end
	end
end
ich:GetAttributeChangedSignal("Geld"):Connect(pruefen)
task.delay(3, pruefen)
