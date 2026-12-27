-- Bubble Safari: Tierschau (Test-/Vorschau-Plattform neben der Karte)
-- Baut beim Serverstart eine Plattform bei SCHAU_POS mit ALLEN Tieren aus Daten.TierListe (je Biom eine Reihe),
-- gebaut mit TierModelle -> zeigt immer den aktuellen Stand der Modelle.
-- Links daneben (+X, rechts steht Workspace.Probe) je Mutation ein eigener Bereich mit allen Tieren. Die mutierten Tiere (294) stehen nur, solange jemand in der Tierschau ist.
-- Hin: Teleport-Feld im Kessel (links neben dem Spawn), zurueck: Feld auf der Plattform.
local RS = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local D = require(RS:WaitForChild("Daten"))
local T = require(RS:WaitForChild("TierModelle"))

local SCHAU_POS = Vector3.new(2000, 0, 0) -- weit weg von Kessel und Schlucht
local EINGANG = Vector3.new(-80, 0, -80) -- im Kessel auf der Wiese links vom Querplatz (Wunsch des Users)
local ABSTAND, REIHE = 16, 26 -- Tiere nebeneinander / Reihen hintereinander

local function rgb(r, g, b) return Color3.fromRGB(r, g, b) end
local alt = workspace:FindFirstChild("Tierschau")
if alt then alt:Destroy() end
local ordner = Instance.new("Folder")
ordner.Name = "Tierschau"

local function teil(name, size, cf, farbe, mat, parent)
	local p = Instance.new("Part")
	p.Name, p.Size, p.CFrame, p.Color = name, size, cf, farbe
	p.Material = mat or Enum.Material.SmoothPlastic
	p.Anchored = true
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Parent = parent or ordner
	return p
end
local function text(part, t, farbe, seite, groesse)
	local sg = Instance.new("SurfaceGui")
	sg.Face = seite or Enum.NormalId.Front
	sg.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	sg.PixelsPerStud = groesse or 20
	sg.Parent = part
	local l = Instance.new("TextLabel")
	l.Size = UDim2.fromScale(1, 1)
	l.BackgroundTransparency = 1
	l.Text = t
	l.TextScaled = true
	l.Font = Enum.Font.FredokaOne
	l.TextColor3 = farbe or rgb(255, 255, 255)
	local st = Instance.new("UIStroke")
	st.Thickness = 3
	st.Color = rgb(45, 28, 22)
	st.Parent = l
	l.Parent = sg
end

-- Biome in Reihenfolge, Tiere je Biom; dahinter die Tiere, deren Welt noch nicht offen ist
local BIOME = table.clone(D.Biome)
local reihen = {}
for _, b in BIOME do reihen[b.id] = {} end
for _, liste in { D.TierListe, D.TierListeKommend } do
	for _, t in liste do
		if reihen[t.biom] then table.insert(reihen[t.biom], t) end
	end
end
for _, t in D.EventTiere do -- Event-Tiere: eigene Reihe, ohne Mutationen
	if not reihen[t.event] then
		reihen[t.event] = {}
		table.insert(BIOME, { id = t.event, name = t.event, event = true })
	end
	table.insert(reihen[t.event], t)
end
local maxProReihe = 0
for _, b in BIOME do maxProReihe = math.max(maxProReihe, #reihen[b.id]) end

local breite = maxProReihe * ABSTAND + 30
local VORNE = 50 -- Platz vor der ersten Reihe (Ankunft + Rueckweg-Feld)
local tiefe = #BIOME * REIHE + VORNE + 14
local BEREICHE = #D.Materialien -- 1 = normale Tiere, danach Gold .. Regenbogen
local function bereichX(m) return SCHAU_POS.X + (m - 1) * breite end
local gesamt = BEREICHE * breite
local mitte = SCHAU_POS + Vector3.new((BEREICHE - 1) * breite / 2, 0, tiefe / 2 - VORNE)
local boden = teil("Boden", Vector3.new(gesamt, 2, tiefe), CFrame.new(mitte - Vector3.new(0, 1, 0)), rgb(235, 228, 210), Enum.Material.Plastic)
boden.TopSurface = Enum.SurfaceType.Studs
-- Rand (niedrige Mauer, damit niemand herunterfaellt)
for _, r in {
	{ Vector3.new(gesamt, 4, 1), Vector3.new(0, 2, -tiefe / 2) }, { Vector3.new(gesamt, 4, 1), Vector3.new(0, 2, tiefe / 2) },
	{ Vector3.new(1, 4, tiefe), Vector3.new(-gesamt / 2, 2, 0) }, { Vector3.new(1, 4, tiefe), Vector3.new(gesamt / 2, 2, 0) },
} do
	teil("Rand", r[1], CFrame.new(mitte + r[2]), rgb(160, 105, 62), Enum.Material.WoodPlanks)
end

local BIOM_FARBE = { Wiese = rgb(120, 215, 90), Pilzwald = rgb(170, 110, 230), Sumpf = rgb(110, 150, 110), Wueste = rgb(235, 190, 110), Schnee = rgb(215, 232, 250), Kristall = rgb(150, 110, 230), Vulkan = rgb(235, 90, 40), Gruselwald = rgb(80, 130, 75), Gewitterberge = rgb(90, 120, 200), Tiefsee = rgb(40, 150, 175), Ruinen = rgb(205, 165, 95), Void = rgb(150, 70, 235), Winterkugel = rgb(70, 160, 255) }

-- Schilder und Streifen aller Bereiche (stehen immer)
for m = 1, BEREICHE do
	local mitteX, mat = bereichX(m), D.Materialien[m]
	if m > 1 then
		teil("Trennlinie", Vector3.new(1.5, 0.3, tiefe), CFrame.new(mitteX - breite / 2, 0.15, mitte.Z), mat.farbe, Enum.Material.Neon)
		local tafel = teil("MutationsSchild", Vector3.new(44, 9, 1), CFrame.new(mitteX, 24, SCHAU_POS.Z + #BIOME * REIHE - 6), rgb(58, 62, 96)) -- hinter der letzten Reihe, ueber den Tieren
		text(tafel, string.upper(mat.name) .. "  x" .. mat.mult, mat.farbe, Enum.NormalId.Front, 10)
		for _, sx in { -1, 1 } do teil("Pfosten", Vector3.new(1.2, 20, 1.2), CFrame.new(mitteX + sx * 20, 10, tafel.Position.Z), rgb(95, 60, 35), Enum.Material.Wood) end
	end
	for i, b in ipairs(BIOME) do
		if b.event and m > 1 then continue end
		local z = SCHAU_POS.Z + (i - 1) * REIHE
		-- Biom-Schild links an der Reihe
		local schild = teil("BiomSchild", Vector3.new(12, 4, 1), CFrame.new(mitteX + breite / 2 - 8, 4, z - 6), BIOM_FARBE[b.id] or rgb(200, 200, 200))
		text(schild, b.name, rgb(255, 255, 255), Enum.NormalId.Front)
		-- Streifen in Biom-Farbe unter der Reihe
		teil("Streifen", Vector3.new(breite - 6, 0.2, 10), CFrame.new(mitteX, 0.1, z), (BIOM_FARBE[b.id] or rgb(200, 200, 200)):Lerp(rgb(255, 255, 255), 0.45))
	end
end

-- Reihen: vorne (kleines z) = Biom 1; Tiere schauen nach -Z (zum Eingang)
local function tiereBauen(material, ziel)
local mitteX, mat = bereichX(material), D.Materialien[material]
for i, b in ipairs(BIOME) do
	if b.event and material > 1 then continue end
	local z = SCHAU_POS.Z + (i - 1) * REIHE
	local x0 = mitteX + (#reihen[b.id] - 1) * ABSTAND / 2 -- Blick +Z: +X ist links -> Gewoehnlich links
	for k, t in ipairs(reihen[b.id]) do
		local x = x0 - (k - 1) * ABSTAND
		local s = D.Seltenheit[t.selten]
		local sockel = teil("Sockel", Vector3.new(1, 9, 9), CFrame.new(x, 0.5, z) * CFrame.Angles(0, 0, math.rad(90)), s.farbe, Enum.Material.SmoothPlastic, ziel)
		sockel.Shape = Enum.PartType.Cylinder
		local ok, m = pcall(T.bauen, t.id, 1, material)
		if ok and m then
			m:PivotTo(CFrame.new(x, 1, z)) -- Vorderseite -Z = zum Besucher
			for _, p in m:GetDescendants() do
				if p:IsA("BasePart") then p.Anchored = true; p.CanCollide = false end
			end
			m.Parent = ziel
			local hoehe = m:GetExtentsSize().Y
			local anker = teil("NamensAnker", Vector3.new(0.2, 0.2, 0.2), CFrame.new(x, 1 + hoehe + 2.2, z), rgb(255, 255, 255), nil, ziel)
			anker.Transparency, anker.CanCollide, anker.CanQuery = 1, false, false
			local bb = Instance.new("BillboardGui")
			bb.Size = UDim2.fromOffset(170, 46)
			bb.MaxDistance = 60
			bb.Adornee = anker
			bb.Parent = anker
			local n = Instance.new("TextLabel")
			n.Size = UDim2.fromScale(1, 0.6)
			n.BackgroundTransparency = 1
			n.Text = t.name
			n.TextScaled = true
			n.Font = Enum.Font.FredokaOne
			n.TextColor3 = rgb(255, 255, 255)
			local st = Instance.new("UIStroke"); st.Thickness = 2.5; st.Color = rgb(45, 28, 22); st.Parent = n
			n.Parent = bb
			local r = n:Clone()
			r.Size = UDim2.fromScale(1, 0.4)
			r.Position = UDim2.fromScale(0, 0.6)
			r.Text = if material > 1 then string.upper(mat.name) .. " x" .. mat.mult else s.name
			r.TextColor3 = if material > 1 then mat.farbe else s.farbe
			r.Parent = bb
		else
			warn("Tierschau: " .. t.id .. " nicht gebaut: " .. tostring(m))
		end
	end
	task.wait()
end
end
tiereBauen(1, ordner)

-- Teleport-Felder
local function feld(name, pos, farbe, beschriftung)
	local f = teil(name, Vector3.new(10, 0.6, 10), CFrame.new(pos + Vector3.new(0, 0.3, 0)), farbe, Enum.Material.Neon)
	f.Transparency = 0.15
	local s = teil(name .. "Schild", Vector3.new(14, 4, 0.8), CFrame.new(pos + Vector3.new(0, 7.5, 5.5)) * CFrame.Angles(0, math.pi, 0), rgb(110, 62, 28), Enum.Material.WoodPlanks)
	s.CanCollide = false
	text(s, beschriftung, rgb(255, 245, 220), Enum.NormalId.Front)
	text(s, beschriftung, rgb(255, 245, 220), Enum.NormalId.Back)
	for _, sx in { -1, 1 } do
		teil("Pfosten", Vector3.new(0.8, 7, 0.8), CFrame.new(pos + Vector3.new(sx * 6, 3.5, 5.5)), rgb(95, 60, 35), Enum.Material.Wood)
	end
	local pe = Instance.new("ParticleEmitter")
	pe.Rate, pe.Lifetime, pe.Speed = 8, NumberRange.new(1, 2), NumberRange.new(2, 4)
	pe.Size = NumberSequence.new(0.4, 0)
	pe.LightEmission = 1
	pe.Color = ColorSequence.new(farbe)
	pe.EmissionDirection = Enum.NormalId.Top
	pe.Parent = f
	return f
end
-- kleine Deko (Blumen, Gras) unter dem Eingangsfeld entfernen
local map = workspace:FindFirstChild("Map")
if map then
	for _, p in map:GetDescendants() do
		if p:IsA("BasePart") and p.Position.Y < 8 and p.Size.Magnitude < 20 and math.abs(p.Position.X - EINGANG.X) < 8 and math.abs(p.Position.Z - EINGANG.Z) < 9 then
			p:Destroy()
		end
	end
end
local vorher = {}
for _, p in ordner:GetChildren() do vorher[p] = true end
local hin = feld("ZurTierschau", EINGANG, rgb(120, 220, 255), "TIERSCHAU")
for _, p in ordner:GetChildren() do -- nur zum Testen: andere Spieler sehen das Feld nicht (EventPlatz.client loescht es bei ihnen)
	if not vorher[p] then p:SetAttribute("NurBesitzer", true) p.CanCollide = false end
end
local function istBesitzer(pl) return pl.UserId == game.CreatorId or game:GetService("RunService"):IsStudio() end
local zurueckPos = SCHAU_POS + Vector3.new(0, 0, -36)
local zurueck = feld("ZurueckZumKessel", zurueckPos, rgb(255, 210, 90), "ZURÜCK")

local sperre = {}
local function verbinden(f, ziel, blick)
	f.Touched:Connect(function(hit)
		local char = hit.Parent
		local pl = Players:GetPlayerFromCharacter(char)
		local hrp = char and char:FindFirstChild("HumanoidRootPart")
		if f == hin and pl and not istBesitzer(pl) then return end
		if not (pl and hrp) or (sperre[pl] and os.clock() - sperre[pl] < 2) then return end
		sperre[pl] = os.clock()
		char:PivotTo(CFrame.lookAt(ziel + Vector3.new(0, 4, 0), blick + Vector3.new(0, 4, 0)))
	end)
end
-- Ankunft neben dem Rueckweg-Feld, Blick auf die Tierreihen; zurueck neben dem Eingang, Blick zum Spawn
verbinden(hin, zurueckPos + Vector3.new(12, 0, 0), SCHAU_POS + Vector3.new(12, 0, 20))
verbinden(zurueck, EINGANG + Vector3.new(0, 0, -12), EINGANG + Vector3.new(0, 0, -30))

-- Flache Farbfelder vor den normalen Tieren: direkt zu jeder Mutation, dort ein Feld zurueck zum Anfang
local FELD_Z = SCHAU_POS.Z - 20
local function flachFeld(x, farbe, beschriftung, zielX)
	local f = teil("Mutationsfeld", Vector3.new(8, 0.4, 14), CFrame.new(x, 0.2, FELD_Z) * CFrame.Angles(0, math.rad(90), 0), farbe) -- gedreht, damit die Schrift zum Besucher steht
	text(f, beschriftung, rgb(255, 255, 255), Enum.NormalId.Top)
	verbinden(f, Vector3.new(zielX, 0, FELD_Z - 12), Vector3.new(zielX, 0, SCHAU_POS.Z))
end
for m = 2, BEREICHE do
	local mat = D.Materialien[m]
	flachFeld(SCHAU_POS.X + (m - 4.5) * 18 + (if m > 4 then 6 else -6), -- Luecke in der Mitte fuer das Schild ZURUECK
		mat.farbe:Lerp(rgb(0, 0, 0), 0.15), string.upper(mat.name) .. " x" .. mat.mult, bereichX(m))
	flachFeld(bereichX(m), rgb(255, 190, 60), "ZUM ANFANG", SCHAU_POS.X)
end

-- Mutierte Tiere nur bauen, solange jemand da ist (spart Ladezeit und Speicher fuer alle anderen)
local function jemandDa()
	for _, pl in Players:GetPlayers() do
		local hrp = pl.Character and pl.Character:FindFirstChild("HumanoidRootPart")
		if hrp and math.abs(hrp.Position.X - mitte.X) < gesamt / 2 + 40 and math.abs(hrp.Position.Z - mitte.Z) < tiefe then return true end
	end
	return false
end
task.spawn(function()
	local mutiert, zuletzt = nil, 0
	while true do
		task.wait(1)
		if jemandDa() then
			zuletzt = os.clock()
			if not mutiert then
				mutiert = Instance.new("Folder")
				mutiert.Name = "Mutationen"
				mutiert.Parent = ordner
				for m = 2, BEREICHE do tiereBauen(m, mutiert) end
			end
		elseif mutiert and os.clock() - zuletzt > 30 then
			mutiert:Destroy()
			mutiert = nil
		end
	end
end)
Players.PlayerRemoving:Connect(function(pl) sperre[pl] = nil end)

ordner.Parent = workspace
