-- Bubble Safari: Server (Script in ServerScriptService)
-- Der Server entscheidet alles: Training, Weite, Glueck, Tier, Geld. Client zeigt nur an.
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local D = require(RS:WaitForChild("Daten"))
local S = require(RS:WaitForChild("ShopDaten")) -- Paesse, Boosts
local TM = require(RS:WaitForChild("TierModelle"))
local Spieldaten = require(script.Parent:WaitForChild("Spieldaten"))

local rng = Random.new()
local Map = workspace:WaitForChild("Map")
local Grund = Map:WaitForChild("Grundstuecke")
local Training = Map:WaitForChild("Hub"):WaitForChild("Training", 10) -- 4 gemeinsame Trainingsmaschinen
local maschineVon = {} -- [player] = Trainingsmaschine, auf der er gerade steht
local maschineSetzen -- unten definiert (auch beim Verlassen gebraucht)

-- ===== Remotes =====
local Remotes = RS:FindFirstChild("Remotes") or Instance.new("Folder")
Remotes.Name = "Remotes"
Remotes.Parent = RS
local function remote(name, klasse)
	local r = Remotes:FindFirstChild(name)
	if not r then
		r = Instance.new(klasse or "RemoteEvent")
		r.Name = name
		r.Parent = Remotes
	end
	return r
end
local R = {
	Pusten = remote("Pusten", "RemoteFunction"),
	TierAktion = remote("TierAktion"),
	BesteAufstellen = remote("BesteAufstellen"),
	AlleVerkaufen = remote("AlleVerkaufen"),
	SeifeKaufen = remote("SeifeKaufen"),
	GeraetKaufen = remote("GeraetKaufen"),
	SeifeAusruesten = remote("SeifeAusruesten"),
	TrainingStop = remote("TrainingStop"),
	Status = remote("Status"),
	Meldung = remote("Meldung"),
	LadenOeffnen = remote("LadenOeffnen"),
	TrainingTick = remote("TrainingTick", "UnreliableRemoteEvent"),
	StufeAuf = remote("StufeAuf"),
	X2Angebot = remote("X2Angebot"),
	X2Nehmen = remote("X2Nehmen"),
	X2Aktiv = remote("X2Aktiv"),
	Einstellung = remote("Einstellung"),
	KraftSetzen = remote("KraftSetzen"),
	Halten = remote("Halten"),
	Rebirth = remote("Rebirth"),
	RebirthFertig = remote("RebirthFertig"),
	PustKreis = remote("PustKreis"),
	PusteZeigen = remote("PusteZeigen"),
}

local function meldung(p, text, art)
	R.Meldung:FireClient(p, text, art or "info")
end

-- ===== Hilfen =====
local plotVon = {} -- [player] = Model Grundstueck
local einkommen = {} -- [player] = $/s
local gestoppt = {} -- [player] = true nach HALT, bis Kreis verlassen
local trainAcc = {}
local naechstesPusten = {}
local pustStart = {} -- [player] = Server-Uhr, seit wann der Zeiger der Pusteleiste laeuft
local serie = {}

local function plot(nr) return Grund:FindFirstChild("Grundstueck" .. nr) end

local function anzahl(d, imGehege)
	local n = 0
	for _, t in d.Tiere do
		if (t.gehege == true) == imGehege then n += 1 end
	end
	return n
end

local function findeTier(d, id)
	for i, t in d.Tiere do
		if t.id == id then return t, i end
	end
end

-- ===== Tier in der Hand (fuer alle sichtbar) =====
local CollectionService = game:GetService("CollectionService")
local handVon = {} -- [player] = Tier-Id
local function handModellWeg(p)
	local c = p.Character
	if not c then return end
	local alt = c:FindFirstChild("HandTier")
	if alt then alt:Destroy() end
end

local function handAnbauen(p)
	handModellWeg(p)
	local id = handVon[p]
	local c = p.Character
	local d = Spieldaten.holen(p)
	if not id or not c or not d then return end
	if c:GetAttribute("PustKreis") then return end -- im Pustekreis haelt die Figur den Blasenstab, das Tier kommt danach zurueck
	local t = findeTier(d, id)
	if not t or t.gehege then
		handVon[p] = nil
		p:SetAttribute("Hand", 0)
		return
	end
	local hrp = c:FindFirstChild("HumanoidRootPart")
	if not hrp then return end
	local m = TM.bauen(t.art, t.groesse, t.material, t.id)
	if not m then return end
	CollectionService:RemoveTag(m, "PetIdle") -- angeschweisst: keine Glieder-Animation
	-- echte Groesse wie im Gehege (nicht skalieren)
	local box, groesse = m:GetBoundingBox()
	-- Unterkante auf Haendhoehe, Rueckseite knapp vor der Brust (grosse Tiere ragen weiter nach vorn), Blick in Laufrichtung
	local ziel = hrp.CFrame * CFrame.new(0, 0.3 + groesse.Y / 2, -math.max(1.85, 0.9 + groesse.Z / 2))
	m:PivotTo(ziel * box:ToObjectSpace(m:GetPivot()))
	for _, teil in m:GetDescendants() do
		if teil:IsA("BasePart") then
			teil.Anchored = false
			teil.CanCollide, teil.CanQuery, teil.CanTouch = false, false, false
			teil.Massless = true
			local w = Instance.new("WeldConstraint")
			w.Part0, w.Part1 = hrp, teil
			w.Parent = teil
		end
	end
	m.Name = "HandTier"
	m:SetAttribute("TierId", id)
	m.Parent = c -- Armhaltung setzt jeder Client (Client.client.lua, "Tier in der Hand")
end

local function handPruefen(p, d)
	local id = handVon[p]
	if not id then return end
	local t = findeTier(d, id)
	if not t or t.gehege then
		handVon[p] = nil
		p:SetAttribute("Hand", 0)
		handModellWeg(p)
	end
end

local function statusSenden(p)
	local d = Spieldaten.holen(p)
	if not d then return end
	handPruefen(p, d)
	R.Status:FireClient(p, {
		Tiere = d.Tiere, Seife = d.Seife, SeifenBesitz = d.SeifenBesitz, Plaetze = d.Plaetze,
		Index = d.Index, Blasebalg = d.Blasebalg, IndexBelohnt = d.IndexBelohnt, IndexMutationen = d.IndexMutationen, Einstellungen = d.Einstellungen,
	})
end

local function attributeSetzen(p)
	local d = Spieldaten.holen(p)
	if not d then return end
	p:SetAttribute("Geld", d.Geld)
	p:SetAttribute("Einkommen", einkommen[p] or 0)
	p:SetAttribute("Stufe", d.Stufe)
	p:SetAttribute("XP", d.XP)
	p:SetAttribute("XPBedarf", D.xpBedarf(d.Stufe))
	p:SetAttribute("Pustkraft", D.pustkraft(d.Stufe))
	p:SetAttribute("KraftWahl", d.KraftWahl or -1)
	p:SetAttribute("Blasebalg", d.Blasebalg)
	p:SetAttribute("Seife", d.Seife)
	p:SetAttribute("Tutorial", d.Tutorial)
end

-- Nur in Studio: Test-Hilfe. Attribut "DevStufe" am Spieler setzt die Stufe (z. B. um weite Biome zu testen).
if RunService:IsStudio() then
	local function devHilfe(p)
		p:GetAttributeChangedSignal("DevStufe"):Connect(function()
			local d, st = Spieldaten.holen(p), p:GetAttribute("DevStufe")
			if d and type(st) == "number" and st >= 1 then
				d.Stufe, d.XP = math.floor(st), 0
				attributeSetzen(p)
				Spieldaten.speichern(p, false)
			end
		end)
		p:GetAttributeChangedSignal("DevGeraet"):Connect(function() -- Trainingsgeraet-Stufe setzen (Kauf testen)
			local d, st = Spieldaten.holen(p), p:GetAttribute("DevGeraet")
			if d and D.Blasebaelge[st] then
				d.Blasebalg = st
				attributeSetzen(p)
			end
		end)
		p:GetAttributeChangedSignal("TestStand"):Connect(function() -- "Rosenpfau": Speichern aus, Rucksack = diese Art in allen Mutationen (der echte Spielstand bleibt, wie er ist)
			local d, art = Spieldaten.holen(p), p:GetAttribute("TestStand")
			if not d or not D.Tiere[art] or not Spieldaten.nurTest(p) then return end
			for i = #d.Tiere, 1, -1 do if not d.Tiere[i].gehege then table.remove(d.Tiere, i) end end
			for m = 1, #D.Materialien do
				table.insert(d.Tiere, { id = d.NaechsteId, art = art, groesse = 1 + m % 3, material = m, gehege = false })
				d.NaechsteId += 1
				if m > 1 then
					d.IndexMutationen[art] = d.IndexMutationen[art] or {}
					d.IndexMutationen[art][tostring(m)] = true
				end
			end
			statusSenden(p)
		end)
	end
	Players.PlayerAdded:Connect(devHilfe)
	for _, p in Players:GetPlayers() do devHilfe(p) end
end

-- ===== Grundstueck: Anzeigen =====
local function billboard(anker, name, groesse, offset)
	local bb = anker:FindFirstChild(name)
	if bb then return bb end
	bb = Instance.new("BillboardGui")
	bb.Name = name
	bb.Size = groesse
	bb.StudsOffset = offset or Vector3.zero
	bb.MaxDistance = 260
	bb.LightInfluence = 0
	bb.Parent = anker
	local liste = Instance.new("UIListLayout")
	liste.HorizontalAlignment = Enum.HorizontalAlignment.Center
	liste.SortOrder = Enum.SortOrder.LayoutOrder
	liste.Parent = bb
	return bb
end
local function zeile(bb, name, hoehe, farbe)
	local t = bb:FindFirstChild(name)
	if t then return t end
	t = Instance.new("TextLabel")
	t.Name = name
	t.LayoutOrder = #bb:GetChildren() -- Reihenfolge = Erstellungsreihenfolge
	t.Size = UDim2.new(1, 0, hoehe, 0)
	t.BackgroundTransparency = 1
	t.Font = Enum.Font.FredokaOne
	t.TextScaled = true
	t.TextColor3 = farbe or Color3.new(1, 1, 1)
	local st = Instance.new("UIStroke")
	st.Thickness = 2.5
	st.Color = Color3.fromRGB(40, 40, 60)
	st.Parent = t
	t.Parent = bb
	return t
end

local function plotAnzeige(g, p)
	local bb = billboard(g.SchildAnker, "Anzeige", UDim2.fromOffset(380, 150))
	bb.MaxDistance = 320
	local z = zeile(bb, "Zahl", 0.48)
	local e = zeile(bb, "Einkommen", 0.42, Color3.fromRGB(120, 255, 120))
	local d = p and Spieldaten.holen(p)
	if p and d then
		z.Text = anzahl(d, true) .. " / " .. d.Plaetze
		e.Text = "$" .. D.format(einkommen[p] or 0) .. "/s"
	else
		z.Text, e.Text = "", ""
	end
	local ns = g:FindFirstChild("NamensSchild")
	if ns then
		local sg = ns:FindFirstChild("Text")
		if not sg then
			sg = Instance.new("SurfaceGui")
			sg.Name = "Text"
			sg.Face = Enum.NormalId.Front
			sg.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
			sg.PixelsPerStud = 30
			sg.Parent = ns
			local t = zeile(sg, "Zeile", 1, Color3.fromRGB(255, 245, 220))
			t.Size = UDim2.fromScale(0.94, 0.9)
			t.Position = UDim2.fromScale(0.03, 0.05)
		end
		sg.Zeile.Text = if p then p.DisplayName .. "s Safari" else "Freies Grundstück"
	end
end

local function aufwertenAnzeige(g, stufe)
	local s = g:FindFirstChild("AufwertenSchild")
	if not s then return end
	local bb = billboard(s, "Anzeige", UDim2.fromOffset(240, 80), Vector3.new(0, 3.5, 0))
	bb.MaxDistance = 70 -- erst aus der Naehe sichtbar
	local n = zeile(bb, "Name", 0.5)
	local pr = zeile(bb, "Preis", 0.5, Color3.fromRGB(255, 220, 80))
	local naechste = D.Blasebaelge[stufe + 1]
	if naechste then
		n.Text = naechste.name
		pr.Text = "$" .. D.format(naechste.preis) .. " · +" .. naechste.xp .. " XP"
	else
		n.Text = D.Blasebaelge[stufe].name
		pr.Text = "Höchste Stufe"
	end
end

-- ===== Blasebalg bauen =====
local function teil(m, name, size, cf, farbe, mat)
	local p = Instance.new("Part")
	p.Name = name
	p.Size = size
	p.CFrame = cf
	p.Color = farbe
	p.Material = mat or Enum.Material.SmoothPlastic
	p.Anchored = true
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = m
	return p
end

local function baueBlasebalg(g, stufe)
	local alt = g:FindFirstChild("Blasebalg")
	if alt then alt:Destroy() end
	local b = D.Blasebaelge[stufe]
	if not g:FindFirstChild("BlasebalgAnker") then return end
	local m = Instance.new("Model")
	m.Name = "Blasebalg"
	m:SetAttribute("Stufe", stufe)
	local c = g.BlasebalgAnker.CFrame * CFrame.new(0, -0.5, 0) * CFrame.Angles(0, math.rad(180), 0)
	local dunkel = b.farbe:Lerp(Color3.new(0, 0, 0), 0.35)
	teil(m, "Unterbrett", Vector3.new(7, 0.6, 5), c * CFrame.new(0, 0.3, 0), b.farbe, b.material)
	teil(m, "Balg", Vector3.new(6.4, 1.6, 4.4), c * CFrame.new(0, 1.4, 0), Color3.fromRGB(240, 235, 225), Enum.Material.Fabric)
	for i = -1, 1 do
		teil(m, "Falte", Vector3.new(6.6, 0.25, 4.6), c * CFrame.new(0, 1.4 + i * 0.5, 0), dunkel)
	end
	local deckel = teil(m, "Deckel", Vector3.new(7, 0.6, 5), c * CFrame.new(0, 2.5, 0), b.farbe, b.material)
	teil(m, "Griff", Vector3.new(1.2, 0.8, 1.2), c * CFrame.new(0, 3.2, 1.6), dunkel, b.material)
	teil(m, "Duese", Vector3.new(1.2, 1.2, 3), c * CFrame.new(0, 1.4, -3.6), Color3.fromRGB(200, 200, 210), Enum.Material.Metal)
	m.PrimaryPart = deckel
	m.Parent = g
	aufwertenAnzeige(g, stufe)
end

-- ===== Gehege-Tiere =====
local function gehegeOrdner(g)
	local f = g:FindFirstChild("GehegeTiere")
	if not f then
		f = Instance.new("Folder")
		f.Name = "GehegeTiere"
		f.Parent = g
	end
	return f
end

local function tierAufstellen(g, tier)
	local f = gehegeOrdner(g)
	if f:FindFirstChild(tostring(tier.id)) then return end
	local m = TM.bauen(tier.art, tier.groesse, tier.material, tier.id)
	if not m then return end
	m.Name = tostring(tier.id)
	local flaeche = g.GehegeFlaeche
	local s = flaeche.Size
	local x = rng:NextNumber(-s.X / 2 + 4, s.X / 2 - 4)
	local z = rng:NextNumber(-s.Z / 2 + 4, s.Z / 2 - 4)
	local oben = flaeche.CFrame * CFrame.new(x, s.Y / 2, z)
	m:PivotTo(CFrame.new(oben.Position) * CFrame.Angles(0, rng:NextNumber(0, math.pi * 2), 0))
	m:SetAttribute("TierId", tier.id)
	m:SetAttribute("Einkommen", D.einkommen(tier))
	local art = D.Tiere[tier.art]
	local bb = Instance.new("BillboardGui")
	bb.Name = "Schild"
	local mat = D.Materialien[tier.material or 1]
	local mutiert = mat.id ~= ""
	local f1 = if mutiert then 44 / 66 else 1
	bb.Size = UDim2.fromOffset(160, 44 / f1)
	bb.StudsOffset = Vector3.new(0, TM.hoehe(m) + 1.5, 0)
	bb.MaxDistance = 90
	bb.LightInfluence = 0
	bb.Parent = m.PrimaryPart
	local l = Instance.new("UIListLayout")
	l.HorizontalAlignment = Enum.HorizontalAlignment.Center
	l.Parent = bb
	if mutiert then
		local z = zeile(bb, "Mutation", 1 - f1, mat.farbe)
		z.Text = string.upper(mat.name) .. " x" .. mat.mult
	end
	local n = zeile(bb, "Name", 0.55 * f1, D.Seltenheit[art.selten].farbe)
	n.Text = art.name .. (if (tier.groesse or 1) > 1 then " · " .. D.Groessen[tier.groesse].name else "")
	local e = zeile(bb, "Ek", 0.45 * f1, Color3.fromRGB(120, 255, 120))
	e.Text = "$" .. D.format(D.einkommen(tier)) .. "/s"
	m.Parent = f
end

local function tierEntfernen(g, id)
	local m = gehegeOrdner(g):FindFirstChild(tostring(id))
	if m then m:Destroy() end
end

local function einkommenNeu(p)
	local d = Spieldaten.holen(p)
	if not d then return end
	p:SetAttribute("Rebirth", d.Rebirth) -- vor S.geldFaktor
	local e = 0
	D.eventWerte(d.Tiere) -- Event-Tiere verdienen einen Anteil vom besten normalen Tier
	for _, t in d.Tiere do
		if not t.gehege then continue end
		local ek = D.einkommen(t)
		e += ek
		local m = D.istEvent(t) and plotVon[p] and gehegeOrdner(plotVon[p]):FindFirstChild(tostring(t.id))
		if m and m:GetAttribute("Einkommen") ~= ek then
			m:SetAttribute("Einkommen", ek)
			m.PrimaryPart.Schild.Ek.Text = "$" .. D.format(ek) .. "/s"
		end
	end
	e *= S.geldFaktor(p) -- Rebirth und Pass x2 Geld
	einkommen[p] = e
	p:SetAttribute("Einkommen", e)
	local g = plotVon[p]
	if g then plotAnzeige(g, p) end
end

-- ===== Beitreten / Verlassen =====
local function freiesGrundstueck()
	for i = 1, 8 do
		local g = plot(i)
		if g and g:GetAttribute("Besitzer") == 0 then return g end
	end
end

-- ===== Gehege bauen / ausbauen =====
local BS_DEKO = game:GetService("ServerStorage"):FindFirstChild("BS_Deko")
-- Neues Aussehen (Holz > Stein > Silber > Gold): Tor und Zaun wachsen aus dem Boden, am Tor glitzert es
local LOOK_FARBE = { Color3.fromRGB(160, 220, 110), Color3.fromRGB(205, 205, 220), Color3.fromRGB(150, 205, 255), Color3.fromRGB(255, 215, 90) }
local function lookFeier(teile, tor, look)
	for _, t in teile do
		local ziel = t.CFrame
		t.CFrame = ziel - Vector3.new(0, t.Size.Y, 0)
		TweenService:Create(t, TweenInfo.new(0.7, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { CFrame = ziel }):Play()
	end
	local e = Instance.new("ParticleEmitter")
	e.Texture, e.Color = "rbxasset://textures/particles/sparkles_main.dds", ColorSequence.new(LOOK_FARBE[look])
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.4), NumberSequenceKeypoint.new(1, 0) })
	e.Lifetime, e.Speed, e.SpreadAngle = NumberRange.new(0.8, 1.6), NumberRange.new(6, 14), Vector2.new(180, 180)
	e.Acceleration, e.LightEmission, e.Rate = Vector3.new(0, -10, 0), 0.7, 90
	e.Parent = tor
	task.delay(0.8, function() e.Enabled = false end)
	task.delay(3, function() e:Destroy() end)
end

local function zaunBauen(g, plaetze, feiern)
	local alt = g:FindFirstChild("Zaun")
	if alt then alt:Destroy() end
	local zaun = Instance.new("Folder")
	zaun.Name = "Zaun"
	D.zaunBauen(zaun, g.Boden.Position.X, g.Boden.Position.Z, plaetze, BS_DEKO)
	local look = D.gehegeLook(plaetze)
	local tor
	if (g:GetAttribute("Look") or 1) ~= look then
		g:SetAttribute("Look", look)
		tor = D.torBauen(g, look, BS_DEKO)
	end
	zaun.Parent = g
	if tor and feiern then
		local teile = zaun:GetChildren()
		table.insert(teile, tor)
		lookFeier(teile, tor, look)
	end
end

local function ausbauAnzeige(g, plaetze)
	local s = g:FindFirstChild("AusbauSchild")
	if not s then return end
	local bb = billboard(s, "Anzeige", UDim2.fromOffset(260, 80), Vector3.new(0, s.Size.Y / 2 + 2, 0))
	bb.MaxDistance = 70 -- erst aus der Naehe sichtbar
	local n = zeile(bb, "Name", 0.5)
	local pr = zeile(bb, "Preis", 0.5, Color3.fromRGB(255, 220, 80))
	local a = D.naechsterAusbau(plaetze)
	if a then
		n.Text = "Gehege " .. plaetze .. " > " .. a.plaetze .. " Plätze"
		pr.Text = "$" .. D.format(a.preis)
	else
		n.Text = "Gehege " .. plaetze .. " Plätze"
		pr.Text = "Voll ausgebaut"
	end
end

local function baueGehege(g, plaetze, animiert)
	local x1, x2, zh, zv = D.gehegeRahmen(g.Boden.Position.X, g.Boden.Position.Z, plaetze)
	local cf, size = CFrame.new((x1 + x2) / 2, 0.7, (zh + zv) / 2), Vector3.new(x2 - x1, 0.4, zv - zh)
	g:SetAttribute("GehegePlaetze", plaetze)
	local fl = g:FindFirstChild("GehegeFlaeche")
	if not fl then
		fl = teil(g, "GehegeFlaeche", size, cf, Color3.fromRGB(120, 205, 90))
		animiert = false
	end
	if animiert then
		local delta = size.Z - fl.Size.Z
		local info = TweenInfo.new(1.5, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
		TweenService:Create(fl, info, { CFrame = cf, Size = size }):Play()
		local zaun = g:FindFirstChild("Zaun")
		if zaun then
			for _, t in zaun:GetChildren() do
				if t.Name == "Hinten" then TweenService:Create(t, info, { CFrame = t.CFrame - Vector3.new(0, 0, delta) }):Play() end
			end
		end
		task.delay(1.6, function()
			if g:GetAttribute("GehegePlaetze") == plaetze then zaunBauen(g, plaetze, true) end -- inzwischen weiter ausgebaut oder Besitzer weg: nichts tun
		end)
	else
		fl.CFrame, fl.Size = cf, size
		zaunBauen(g, plaetze)
	end
	ausbauAnzeige(g, plaetze)
end

local function grundstueckLeeren(g)
	g:SetAttribute("Besitzer", 0)
	gehegeOrdner(g):ClearAllChildren()
	baueBlasebalg(g, 1)
	baueGehege(g, D.START_PLAETZE)
	plotAnzeige(g, nil)
end

local function spielerKommt(p)
	local d, fehler = Spieldaten.laden(p)
	p.CharacterAdded:Connect(function(c)
		c:WaitForChild("HumanoidRootPart", 10)
		if handVon[p] then task.defer(handAnbauen, p) end
	end)
	if not d then
		if p.Parent then p:Kick(require(RS.Sprache).fuer(p, "Deine Daten konnten nicht geladen werden. Bitte versuche es gleich noch einmal.")) end
		return
	end
	if not p.Parent then return end
	local g = freiesGrundstueck()
	if not g then
		meldung(p, "Alle Grundstücke sind belegt.", "schlecht")
		return
	end
	g:SetAttribute("Besitzer", p.UserId)
	plotVon[p] = g
	p:SetAttribute("Grundstueck", g:GetAttribute("Nummer"))
	if d.ErsterFang and d.Tutorial < 4 then d.Tutorial = 4 end
	baueBlasebalg(g, d.Blasebalg)
	baueGehege(g, d.Plaetze)
	for _, t in d.Tiere do
		if t.gehege then tierAufstellen(g, t) end
	end
	einkommenNeu(p)
	attributeSetzen(p)
	statusSenden(p)
	if not Spieldaten.istSpeicherbar(p) then
		meldung(p, "Speichern ist gerade nicht möglich – dein Fortschritt wird nicht gesichert.", "schlecht")
	end
end

Players.PlayerAdded:Connect(spielerKommt)
for _, p in Players:GetPlayers() do task.spawn(spielerKommt, p) end

Players.PlayerRemoving:Connect(function(p)
	local g = plotVon[p]
	Spieldaten.entfernen(p)
	if g then grundstueckLeeren(g) end
	maschineSetzen(p, nil)
	plotVon[p], einkommen[p], gestoppt[p], trainAcc[p], naechstesPusten[p], serie[p], handVon[p], pustStart[p] = nil, nil, nil, nil, nil, nil, nil, nil
end)

for i = 1, 8 do
	local g = plot(i)
	if g then grundstueckLeeren(g) end
end

-- ===== Trainingsgeraet kaufen (Geraeteladen; immer nur die naechste Stufe) =====
R.GeraetKaufen.OnServerEvent:Connect(function(p, i)
	local d = Spieldaten.holen(p)
	if not d or typeof(i) ~= "number" or i ~= d.Blasebalg + 1 then return end
	local naechste = D.Blasebaelge[i]
	if not naechste then return end
	if d.Geld < naechste.preis then
		meldung(p, "Nicht genug Geld! (" .. D.format(naechste.preis) .. " $)", "schlecht")
		return
	end
	d.Geld -= naechste.preis
	d.Blasebalg = i
	if maschineVon[p] then maschineVon[p]:SetAttribute("Stufe", i) end
	attributeSetzen(p)
	statusSenden(p)
	meldung(p, naechste.name .. " gekauft!", "gut")
end)

-- ===== Rebirth: nur Geld und Staerke gehen auf Anfang (Ueberspringen mit Robux: Shop.server.lua) =====
R.Rebirth.OnServerEvent:Connect(function(p, nr)
	local d = Spieldaten.holen(p)
	if not d or nr ~= d.Rebirth + 1 then return end -- nr verhindert zwei Rebirths durch Doppelklick
	local r = D.REBIRTH[nr]
	if not r then return end
	if os.clock() < (naechstesPusten[p] or 0) then
		meldung(p, "Warte, bis deine Blase zurück ist.", "schlecht")
		return
	end
	if d.Geld < r.preis then
		meldung(p, "Nicht genug Geld! ($" .. D.format(r.preis) .. ")", "schlecht")
		return
	end
	d.Rebirth = nr
	d.Geld, d.Stufe, d.XP, d.KraftWahl = 0, 1, 0, -1
	einkommenNeu(p)
	attributeSetzen(p)
	statusSenden(p)
	R.RebirthFertig:FireAllClients(p, nr)
	Spieldaten.speichern(p, false)
end)

do -- Schild ueber dem Kopf (fuer alle sichtbar), im Pustekreis aus
	local function schild(p)
		local c, n = p.Character, p:GetAttribute("Rebirth") or 0
		local kopf = c and c:FindFirstChild("Head")
		if not kopf then return end
		local bb = kopf:FindFirstChild("RebirthSchild")
		if n < 1 then
			if bb then bb:Destroy() end
			return
		end
		if not bb then
			bb = Instance.new("BillboardGui")
			bb.Name = "RebirthSchild"
			bb.Size = UDim2.new(7, 0, 1.1, 0)
			bb.StudsOffsetWorldSpace = Vector3.new(0, 3.4, 0)
			bb.MaxDistance = 90
			bb.LightInfluence = 0
			zeile(bb, "Text", 1)
			bb.Parent = kopf
			local function an() bb.Enabled = not c:GetAttribute("PustKreis") end
			c:GetAttributeChangedSignal("PustKreis"):Connect(an)
			an()
		end
		bb.Text.Text = "Rebirth " .. n
		bb.Text.TextColor3 = D.REBIRTH[n].farbe
	end
	local function kommt(p)
		p:GetAttributeChangedSignal("Rebirth"):Connect(function() schild(p) end)
		p.CharacterAdded:Connect(function(c)
			c:WaitForChild("Head", 10)
			schild(p)
		end)
		schild(p)
	end
	Players.PlayerAdded:Connect(kommt)
	for _, p in Players:GetPlayers() do kommt(p) end
end
if RunService:IsStudio() then -- Test-Hilfe: Attribut DevRebirth = Stufe, DevGeld = Betrag (vorher TestStand setzen, sonst wird es gespeichert)
	local function hilfe(p)
		for name, feld in { DevRebirth = "Rebirth", DevGeld = "Geld", DevPlaetze = "Plaetze" } do
			p:GetAttributeChangedSignal(name):Connect(function()
				local d, v = Spieldaten.holen(p), p:GetAttribute(name)
				if not d or type(v) ~= "number" then return end
				d[feld] = v
				if feld == "Plaetze" and plotVon[p] then baueGehege(plotVon[p], v) end
				einkommenNeu(p)
				attributeSetzen(p)
			end)
		end
	end
	Players.PlayerAdded:Connect(hilfe)
	for _, p in Players:GetPlayers() do hilfe(p) end
end

-- ===== Seifenladen =====
do
	local laden = Map.Hub.Seifenladen
	local pr = Instance.new("ProximityPrompt")
	pr.ActionText = "Seifen ansehen"
	pr.ObjectText = "Seifenladen"
	pr.HoldDuration = 0
	pr.MaxActivationDistance = 14
	pr.RequiresLineOfSight = false
	pr.Parent = laden.Theke
	pr.Triggered:Connect(function(p) R.LadenOeffnen:FireClient(p) end)
end

for standName, art in { GeraeteStand = "geraete", IndexStand = "index" } do
	local st = Map.Hub:FindFirstChild(standName)
	if st then
		local pr = Instance.new("ProximityPrompt")
		pr.ActionText = if art == "geraete" then "Geräte ansehen" else "Index ansehen"
		pr.ObjectText = if art == "geraete" then "Geräteladen" else "Tier-Index"
		pr.HoldDuration = 0
		pr.MaxActivationDistance = 14
		pr.RequiresLineOfSight = false
		pr.Parent = st.Theke
		pr.Triggered:Connect(function(p) R.LadenOeffnen:FireClient(p, art) end)
	end
end

do -- Bestenliste mit den hoechsten Einkommen auf diesem Server
	local bl = Map.Hub:FindFirstChild("Bestenliste")
	local tafel = bl and bl:FindFirstChild("Tafel")
	if tafel then
		local sg = Instance.new("SurfaceGui")
		sg.Face = Enum.NormalId.Front
		sg.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
		sg.PixelsPerStud = 30
		sg.Parent = tafel
		local liste = Instance.new("UIListLayout")
		liste.HorizontalAlignment = Enum.HorizontalAlignment.Center
		liste.Padding = UDim.new(0.02, 0)
		liste.SortOrder = Enum.SortOrder.LayoutOrder
		liste.Parent = sg
		zeile(sg, "Titel", 0.2, Color3.fromRGB(255, 215, 60)).Text = "TOP-SAFARIS"
		local reihen = {}
		for i = 1, 5 do
			local r = zeile(sg, "Platz" .. i, 0.14)
			r.Size = UDim2.fromScale(0.92, 0.14)
			r.TextXAlignment = Enum.TextXAlignment.Left
			reihen[i] = r
		end
		task.spawn(function()
			while true do
				local l = {}
				for p in plotVon do table.insert(l, p) end
				table.sort(l, function(a, b) return (einkommen[a] or 0) > (einkommen[b] or 0) end)
				for i = 1, 5 do
					local p = l[i]
					reihen[i].Text = if p then i .. ". " .. p.DisplayName .. "  $" .. D.format(einkommen[p] or 0) .. "/s" else ""
				end
				task.wait(5)
			end
		end)
	end
end

R.SeifeKaufen.OnServerEvent:Connect(function(p, i)
	local d = Spieldaten.holen(p)
	if not d or typeof(i) ~= "number" then return end
	local s = D.Seifen[i]
	if not s or d.SeifenBesitz[tostring(i)] then return end
	if d.Geld < s.preis then
		meldung(p, "Nicht genug Geld!", "schlecht")
		return
	end
	d.Geld -= s.preis
	d.SeifenBesitz[tostring(i)] = true
	d.Seife = i
	attributeSetzen(p)
	statusSenden(p)
	meldung(p, s.name .. " gekauft und ausgerüstet!", "gut")
end)

R.SeifeAusruesten.OnServerEvent:Connect(function(p, i)
	local d = Spieldaten.holen(p)
	if not d or typeof(i) ~= "number" or not d.SeifenBesitz[tostring(i)] then return end
	d.Seife = i
	attributeSetzen(p)
	statusSenden(p)
end)

-- ===== Tiere: Gehege / Rucksack / Verkaufen =====
R.TierAktion.OnServerEvent:Connect(function(p, id, aktion)
	local d = Spieldaten.holen(p)
	local g = plotVon[p]
	if not d or not g or typeof(id) ~= "number" or typeof(aktion) ~= "string" then return end
	local t, idx = findeTier(d, id)
	if not t then return end
	if aktion == "gehege" and not t.gehege then
		if anzahl(d, true) >= d.Plaetze then
			meldung(p, "Gehege voll! (" .. d.Plaetze .. "/" .. d.Plaetze .. ")", "schlecht")
			return
		end
		if D.istEvent(t) then
			local n = 0
			for _, x in d.Tiere do if x.gehege and D.istEvent(x) then n += 1 end end
			if n >= D.EVENT_MAX then
				meldung(p, "Höchstens " .. D.EVENT_MAX .. " Event-Tiere passen ins Gehege.", "schlecht")
				return
			end
		end
		t.gehege = true
		tierAufstellen(g, t)
		if d.Tutorial == 3 then
			tutorialWeiter(p, d, 3, 4)
			meldung(p, "Super! Dein Tier verdient jetzt Geld für dich.", "gut")
		end
	elseif aktion == "raus" and t.gehege then
		if anzahl(d, false) >= S.rucksack(p) then
			meldung(p, "Rucksack voll!", "schlecht")
			return
		end
		t.gehege = false
		tierEntfernen(g, id)
	elseif aktion == "sperren" then
		t.gesperrt = not t.gesperrt or nil -- nil statt false: spart Platz im Spielstand
	elseif aktion == "verkaufen" then
		if t.gesperrt then
			meldung(p, D.tierName(t) .. " ist gesperrt – erst entsperren.", "schlecht")
			return
		end
		local preis = D.verkaufspreis(t)
		d.Geld += preis
		if t.gehege then tierEntfernen(g, id) end
		table.remove(d.Tiere, idx)
		meldung(p, D.tierName(t) .. " verkauft: +$" .. D.format(preis), "gut")
	else
		return
	end
	einkommenNeu(p)
	attributeSetzen(p)
	statusSenden(p)
end)

-- Verkaufsladen: alle angezeigten Rucksack-Tiere verkaufen (gesperrte und Gehege-Tiere bleiben)
R.AlleVerkaufen.OnServerEvent:Connect(function(p, ids)
	local d = Spieldaten.holen(p)
	if not d or typeof(ids) ~= "table" or #ids > S.rucksack(p) then return end
	local gewollt = {}
	for _, id in ids do
		if typeof(id) == "number" then gewollt[id] = true end
	end
	local summe, n = 0, 0
	for i = #d.Tiere, 1, -1 do
		local t = d.Tiere[i]
		if gewollt[t.id] and not t.gehege and not t.gesperrt then
			summe += D.verkaufspreis(t)
			n += 1
			table.remove(d.Tiere, i)
		end
	end
	if n == 0 then return end
	d.Geld += summe
	meldung(p, n .. (if n == 1 then " Tier" else " Tiere") .. " verkauft: +$" .. D.format(summe), "gut")
	einkommenNeu(p)
	attributeSetzen(p)
	statusSenden(p)
end)

R.BesteAufstellen.OnServerEvent:Connect(function(p)
	local d = Spieldaten.holen(p)
	local g = plotVon[p]
	if not d or not g then return end
	local sortiert = table.clone(d.Tiere)
	table.sort(sortiert, function(a, b) return D.einkommen(a) > D.einkommen(b) end)
	local belegt, events = 0, 0
	for _, t in sortiert do
		local ev = D.istEvent(t)
		local soll = belegt < d.Plaetze and not (ev and events >= D.EVENT_MAX)
		if soll then
			belegt += 1
			if ev then events += 1 end
		end
		if soll and not t.gehege then
			t.gehege = true
			tierAufstellen(g, t)
		elseif not soll and t.gehege then
			t.gehege = false
			tierEntfernen(g, t.id)
		end
	end
	einkommenNeu(p)
	attributeSetzen(p)
	statusSenden(p)
	meldung(p, "Die besten Tiere stehen jetzt im Gehege!", "gut")
end)

-- ===== Training =====
-- ===== Einfuehrung, Index, Einstellungen =====
local function tutorialWeiter(p, d, von, nach)
	if d.Tutorial >= von and d.Tutorial < nach then
		d.Tutorial = nach
		p:SetAttribute("Tutorial", d.Tutorial)
	end
end

local function indexPruefen(p, d, biomId, verzoegerung)
	if d.IndexBelohnt[biomId] then return end
	for _, t in D.TierListe do
		if t.biom == biomId and not d.Index[t.id] then return end
	end
	d.IndexBelohnt[biomId] = true
	local betrag = D.IndexBelohnung[biomId] or 0
	d.Geld += betrag
	local name = biomId
	for _, b in D.Biome do if b.id == biomId then name = b.name end end
	task.delay(verzoegerung or 0, function()
		if p.Parent then meldung(p, "Index " .. name .. " komplett! +$" .. D.format(betrag), "gut") end
	end)
end

-- Pustkraft-Regler: wert < 0 = MAX, sonst feste Kraft
R.KraftSetzen.OnServerEvent:Connect(function(p, wert)
	local d = Spieldaten.holen(p)
	if not d or typeof(wert) ~= "number" or wert ~= wert then return end
	local max = D.pustkraft(d.Stufe)
	d.KraftWahl = if wert < 0 or wert >= max then -1 else math.floor(math.clamp(wert, 0, max) + 0.5)
	p:SetAttribute("KraftWahl", d.KraftWahl)
end)

-- Tier in die Hand nehmen (id) / weglegen (0 oder dasselbe Tier)
R.Halten.OnServerEvent:Connect(function(p, id)
	local d = Spieldaten.holen(p)
	if not d or typeof(id) ~= "number" then return end
	if id == 0 or id == handVon[p] then
		handVon[p] = nil
		p:SetAttribute("Hand", 0)
		handModellWeg(p)
		return
	end
	local t = findeTier(d, id)
	if not t then return end
	if t.gehege then
		meldung(p, "Tiere im Gehege kannst du nicht tragen.", "schlecht")
		return
	end
	handVon[p] = id
	p:SetAttribute("Hand", id)
	handAnbauen(p)
end)

local EINSTELLUNGEN = { MusikAus = true, Schnell = true, KameraRuhig = true, WenigBlitz = true, TiereAus = true }
R.Einstellung.OnServerEvent:Connect(function(p, schluessel, wert)
	local d = Spieldaten.holen(p)
	if not d or typeof(schluessel) ~= "string" or not EINSTELLUNGEN[schluessel] or typeof(wert) ~= "boolean" then return end
	d.Einstellungen[schluessel] = wert
	statusSenden(p)
end)

-- ===== Gehege vergroessern (Schild) =====
for i = 1, 8 do
	local g = plot(i)
	if not g then continue end
	local basis = g.Boden.Position
	-- Voxel-Schild mit Pfeil links neben dem Tor (Vorlage gehege.webp), sonst einfaches Holzschild
	local schild
	local sv = BS_DEKO and BS_DEKO:FindFirstChild("AusbauSchild")
	if sv then
		schild = sv:Clone()
		schild.Name = "AusbauSchild"
		schild.Size = schild.Size * 0.75
		local sp = Vector3.new(basis.X + D.GEHEGE.versatz - 13, 0.3, basis.Z + D.GEHEGE.vorne + 2)
		schild.CFrame = CFrame.lookAt(sp, sp + Vector3.new(0, 0, 1)) * CFrame.new(0, schild.Size.Y / 2, 0)
		schild.CanCollide, schild.CanQuery = true, true
		schild.Parent = g
	else
		schild = teil(g, "AusbauSchild", Vector3.new(7, 3.2, 0.6), CFrame.new(basis.X - 15, 6.2, basis.Z + 37), Color3.fromRGB(160, 105, 62), Enum.Material.WoodPlanks)
	end
	ausbauAnzeige(g, D.START_PLAETZE)
	local pr = Instance.new("ProximityPrompt")
	pr.ActionText = "Gehege vergrößern"
	pr.ObjectText = "Gehege"
	pr.HoldDuration = 0
	pr.MaxActivationDistance = 12
	pr.RequiresLineOfSight = false
	pr.Parent = schild
	pr.Triggered:Connect(function(p)
		if plotVon[p] ~= g then
			meldung(p, "Das ist nicht dein Grundstück.", "schlecht")
			return
		end
		local d = Spieldaten.holen(p)
		local a = D.naechsterAusbau(d.Plaetze)
		if not a then
			meldung(p, "Dein Gehege ist schon voll ausgebaut!", "info")
			return
		end
		if d.Geld < a.preis then
			meldung(p, "Nicht genug Geld! ($" .. D.format(a.preis) .. ")", "schlecht")
			return
		end
		d.Geld -= a.preis
		d.Plaetze = a.plaetze
		baueGehege(g, d.Plaetze, true)
		plotAnzeige(g, p)
		attributeSetzen(p)
		statusSenden(p)
		meldung(p, "Grundstück vergrößert! Platz für " .. d.Plaetze .. " Tiere", "gut")
	end)
end

-- ===== x2-Training =====
local x2Bis, x2Angebot, x2Naechstes = {}, {}, {}
R.X2Nehmen.OnServerEvent:Connect(function(p)
	if (x2Angebot[p] or 0) > os.clock() then
		x2Angebot[p] = 0
		x2Bis[p] = os.clock() + 10
		R.X2Aktiv:FireClient(p, 10)
	end
end)

R.TrainingStop.OnServerEvent:Connect(function(p)
	gestoppt[p] = true
	p:SetAttribute("Trainiert", false)
end)

-- Maschine, auf deren Pedal-Kreis der Spieler steht (frei oder schon seine)
local function maschineUnter(p)
	local char = p.Character
	local hrp = char and char:FindFirstChild("HumanoidRootPart")
	if not hrp or not Training then return nil end
	for _, m in Training:GetChildren() do
		local kreis = m:FindFirstChild("TrainKreis")
		if not kreis then continue end
		local nutzer = m:GetAttribute("Nutzer")
		if nutzer ~= 0 and nutzer ~= p.UserId then continue end
		local d = hrp.Position - kreis.Position
		if Vector2.new(d.X, d.Z).Magnitude < 3.8 and d.Y > -1 and d.Y < 8 then return m end
	end
	return nil
end
function maschineSetzen(p, m)
	local alt = maschineVon[p]
	if alt == m then return end
	if alt and alt:GetAttribute("Nutzer") == p.UserId then alt:SetAttribute("Nutzer", 0) end
	maschineVon[p] = m
	if m then
		m:SetAttribute("Nutzer", p.UserId)
		local d = Spieldaten.holen(p)
		m:SetAttribute("Stufe", d and d.Blasebalg or 1)
	end
end

local trainZeit = 0
RunService.Heartbeat:Connect(function(dt)
	trainZeit += dt
	if trainZeit < 0.1 then return end
	local schritt = trainZeit
	trainZeit = 0
	for p, g in plotVon do
		local d = Spieldaten.holen(p)
		if not d then continue end
		local m = maschineUnter(p)
		maschineSetzen(p, m)
		local drin = m ~= nil
		if not drin then gestoppt[p] = nil end
		local aktiv = drin and not gestoppt[p]
		if p:GetAttribute("Trainiert") ~= aktiv then p:SetAttribute("Trainiert", aktiv) end
		local c = p.Character
		local unterwegs = not aktiv and S.hat(p, "AutoTraining") and not (c and c:GetAttribute("PustKreis")) -- Pass: trainiert ueberall weiter
		if not aktiv then x2Naechstes[p] = nil end
		if not aktiv and not unterwegs then
			trainAcc[p] = 0
			continue
		end
		local jetzt = os.clock()
		if aktiv and not x2Naechstes[p] then x2Naechstes[p] = jetzt + rng:NextNumber(12, 25) end
		if aktiv and jetzt >= x2Naechstes[p] then
			x2Naechstes[p] = jetzt + rng:NextNumber(20, 40)
			x2Angebot[p] = jetzt + 6
			R.X2Angebot:FireClient(p)
		end
		trainAcc[p] = (trainAcc[p] or 0) + schritt * (if aktiv then 1 else S.AUTO_TEMPO)
		if trainAcc[p] >= D.WDH_ZEIT then
			trainAcc[p] -= D.WDH_ZEIT
			local plus = D.Blasebaelge[d.Blasebalg].xp * (if (x2Bis[p] or 0) > os.clock() then 2 else 1) * S.trainingFaktor(p)
			d.XP += plus
			R.TrainingTick:FireClient(p, plus)
			while d.XP >= D.xpBedarf(d.Stufe) do
				d.XP -= D.xpBedarf(d.Stufe)
				local vorher = D.pustkraft(d.Stufe)
				d.Stufe += 1
				R.StufeAuf:FireClient(p, d.Stufe, D.pustkraft(d.Stufe) - vorher)
			end
			if d.Stufe >= 3 then tutorialWeiter(p, d, 1, 2) end
			attributeSetzen(p)
		end
	end
end)

-- ===== Einkommen =====
task.spawn(function()
	while true do
		task.wait(1)
		for p in plotVon do
			local d = Spieldaten.holen(p)
			if d and (einkommen[p] or 0) > 0 then
				d.Geld += einkommen[p]
				p:SetAttribute("Geld", d.Geld)
			end
		end
	end
end)

-- ===== Pusten =====
local function aufWurfplatz(hrp)
	local platte = Map:FindFirstChild("Wurfplatz") and Map.Wurfplatz:FindFirstChild("Platte")
	if not platte or not hrp then return false end
	local abstand = platte.CFrame:PointToObjectSpace(hrp.Position)
	return math.abs(abstand.X) <= platte.Size.X / 2 + 2 and math.abs(abstand.Z) <= platte.Size.Z / 2 + 2
end
-- Spieler steht im Pustekreis: Attribut an der Figur (Mitspieler zeigen Wartepose + Stab), Tier so lange aus der Hand
R.PustKreis.OnServerEvent:Connect(function(p, an)
	local c = p.Character
	if not c or typeof(an) ~= "boolean" then return end
	p:SetAttribute("PustWunsch", an)
	pustStart[p] = if an then workspace:GetServerTimeNow() else nil -- den Start legt nur der Server fest
	p:SetAttribute("PustStart", pustStart[p])
	if an then -- die Position kommt manchmal erst kurz nach der Meldung an: bis zu 1 s warten
		local bis = os.clock() + 1
		while not aufWurfplatz(c:FindFirstChild("HumanoidRootPart")) do
			if os.clock() > bis or p.Character ~= c then return end
			task.wait(0.1)
		end
		if p.Character ~= c or not p:GetAttribute("PustWunsch") then return end -- inzwischen schon wieder draussen
	end
	if (c:GetAttribute("PustKreis") == true) == an then return end
	c:SetAttribute("PustKreis", if an then true else nil)
	if an then handModellWeg(p) elseif handVon[p] then handAnbauen(p) end
end)
local function ziehen(liste)
	local r = rng:NextNumber()
	for _, e in liste do
		r -= e.p
		if r <= 0 then return e end
	end
	return liste[#liste]
end

-- Schummelschutz: Der Client meldet nur, WANN gedrueckt wurde (Server-Uhr), den Zeiger rechnet der Server selbst aus.
-- Der Zeitpunkt darf nur so alt sein, wie die Leitung braucht. Bis zur naechsten Mitte dauert es 0,74 s, das Fenster muss deutlich kleiner bleiben.
local function zeigerWert(p, zeit)
	local jetzt = workspace:GetServerTimeNow()
	local alt = math.clamp(p:GetNetworkPing() * 1.25 + 0.15, 0.2, 0.5)
	return D.zeigerBei(math.clamp(zeit, jetzt - alt, jetzt) - pustStart[p])
end

R.Pusten.OnServerInvoke = function(p, zeit, testWert)
	local d = Spieldaten.holen(p)
	local g = plotVon[p]
	if not d or not g then return { fehler = "Noch nicht bereit." } end
	if typeof(zeit) ~= "number" or zeit ~= zeit then return { fehler = "Ungültig." } end
	if os.clock() < (naechstesPusten[p] or 0) then return { fehler = "Warte, bis deine Blase zurück ist." } end
	local char = p.Character
	if not aufWurfplatz(char and char:FindFirstChild("HumanoidRootPart")) then return { fehler = "Stell dich auf den Wurfplatz." } end
	if not pustStart[p] then return { fehler = "Noch nicht bereit." } end
	if anzahl(d, false) >= S.rucksack(p) then
		return { fehler = "Rucksack voll! Verkaufe Tiere über den Knopf „Tiere“ oder stelle sie ins Gehege." }
	end

	local wert = zeigerWert(p, zeit)
	if RunService:IsStudio() and typeof(testWert) == "number" then wert = math.clamp(testWert, 0, 1) end -- nur Studio-Test (TestZeiger)
	local multi, qText, zone = D.qualitaet(wert)
	serie[p] = if zone == "perfekt" or zone == "max" then math.min((serie[p] or 0) + 1, 5) else 0
	local w = D.landeWeite(D.kraftGenutzt(d.Stufe, d.KraftWahl), d.Seife) -- Pustkraft-Regler
	local biom, g0 = D.biomBei(w)
	local glueck = g0 * (1 + D.Seifen[d.Seife].glueck + serie[p] * 0.1) * multi * S.glueckFaktor(p) -- Treffer-Multi = Glueck, dazu Pass/Trank
	p:SetAttribute("Serie", serie[p]) -- fuer die Chancen-Anzeige im Shop
	local liste = D.chancen(biom.id, glueck)
	if d.ErsterFang and d.SuperPuster > 0 then
		d.SuperPuster -= 1
		p:SetAttribute("SuperPuster", d.SuperPuster)
		liste = S.nurEpisch(liste)
	elseif d.ErsterFang and d.GlueckPuster > 0 and not d.GlueckPusterAus then -- nie beide in einem Wurf
		d.GlueckPuster -= 1
		p:SetAttribute("GlueckPuster", d.GlueckPuster)
		liste = S.glueckPuster(liste)
	end
	local wahl
	if not d.ErsterFang then
		d.ErsterFang = true
		wahl = { id = "Wiesenhase", p = 1 }
		for _, e in liste do if e.id == "Wiesenhase" then wahl = e end end
	else
		wahl = ziehen(liste)
	end
	local gc = D.groessenChancen(glueck)
	local groesse = 1
	if d.NaechsteId > 1 then
		local r = rng:NextNumber()
		groesse = if r < gc[3] then 3 elseif r < gc[3] + gc[2] then 2 else 1
	end
	local mc = D.mutationsChancen(glueck)
	local mutation = 1
	if d.NaechsteId > 1 then -- das allererste Tier bleibt normal
		local r = rng:NextNumber()
		for i = #mc, 2, -1 do -- seltenste zuerst
			if r < mc[i] then mutation = i break end
			r -= mc[i]
		end
	end
	if RunService:IsStudio() then -- Test-Schalter, nur in Studio: Attribute TestArt / TestGroesse / TestMutation (1..7) am Spieler
		local ta, tg, tm = p:GetAttribute("TestArt"), p:GetAttribute("TestGroesse"), p:GetAttribute("TestMutation")
		if tm and D.Materialien[tm] then mutation = tm end
		if ta and D.Tiere[ta] then wahl = { id = ta, p = 0.001 } end
		if tg and D.Groessen[tg] then groesse = tg end
	end
	local tier = { id = d.NaechsteId, art = wahl.id, groesse = groesse, material = mutation, gehege = false }
	d.NaechsteId += 1
	table.insert(d.Tiere, tier)
	local neu = not d.Index[wahl.id]
	d.Index[wahl.id] = true
	if mutation > 1 then
		d.IndexMutationen[wahl.id] = d.IndexMutationen[wahl.id] or {}
		d.IndexMutationen[wahl.id][tostring(mutation)] = true
	end
	local dauer = D.flugDauer(w)
	naechstesPusten[p] = os.clock() + dauer + 4
	tutorialWeiter(p, d, 1, 3)
	attributeSetzen(p)
	indexPruefen(p, d, biom.id, dauer + 6)
	statusSenden(p)
	-- Seltene Spezialanimation, nur Optik; erst hier, damit nur gueltige Pustvorgaenge zaehlen. Ein Wurf fuer alle: nie gleichzeitig, jede Chance bleibt genau
	local wurf = rng:NextNumber()
	local spezial
	for _, s in { { "divine", D.DIVINE_CHANCE }, { "cosmic", D.COSMIC_CHANCE }, { "tornado", D.TORNADO_CHANCE }, { "overcharge", D.OVERCHARGE_CHANCE } } do
		if wurf < s[2] then spezial = s[1] break end
		wurf -= s[2]
	end
	if RunService:IsStudio() then -- Test-Schalter, nur in Studio: true = immer, false = nie
		local tests = { divine = p:GetAttribute("TestDivine"), cosmic = p:GetAttribute("TestCosmic"), tornado = p:GetAttribute("TestTornado"), overcharge = p:GetAttribute("TestOvercharge") }
		if spezial and tests[spezial] == false then spezial = nil end
		for name, an in tests do if an then spezial = name end end
	end
	local drift = rng:NextNumber(-25, 25)
	for _, q in Players:GetPlayers() do -- Mitspieler sehen Bewegung, Stab, Blase und den echten Flug (Weite, Drift, Dauer)
		if q ~= p then R.PusteZeigen:FireClient(q, p, zone, d.Seife, d.Einstellungen.Schnell == true, spezial, w, drift, dauer) end
	end
	local art = D.Tiere[wahl.id]
	return {
		ok = true, weite = w, biom = biom.id, biomName = biom.name, glueck = glueck, art = wahl.id, name = art.name,
		selten = art.selten, chance = math.max(1, math.floor(1 / (wahl.p * gc[groesse] * (if mutation > 1 then mc[mutation] else 1)) + 0.5)), quali = qText, zone = zone, multi = multi, serie = serie[p],
		dauer = dauer, neu = neu, tierId = tier.id, wert = wert, drift = drift, einkommen = D.einkommen(tier),
		groesse = groesse, material = mutation, spezial = spezial,
	}
end

-- ===== Shop.server.lua hat Paesse/Daten geaendert: Einkommen, Index und Anzeige auffrischen =====
do
	local SSS = game:GetService("ServerScriptService")
	local geaendert = SSS:FindFirstChild("DatenGeaendert") or Instance.new("BindableEvent")
	geaendert.Name = "DatenGeaendert"
	geaendert.Parent = SSS
	geaendert.Event:Connect(function(p)
		local d = Spieldaten.holen(p)
		if not d then return end
		for _, b in D.Biome do indexPruefen(p, d, b.id) end
		if d.Stufe >= 3 then tutorialWeiter(p, d, 1, 2) end -- Staerke gekauft statt trainiert
		einkommenNeu(p)
		attributeSetzen(p)
		statusSenden(p)
	end)
end

print("Bubble Safari Server bereit")
