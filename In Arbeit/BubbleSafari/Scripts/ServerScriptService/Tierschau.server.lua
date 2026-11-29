-- Bubble Safari: Tierschau (Test-/Vorschau-Plattform neben der Karte)
-- Baut beim Serverstart eine Plattform bei SCHAU_POS mit ALLEN Tieren aus Daten.TierListe (je Biom eine Reihe),
-- gebaut mit TierModelle -> zeigt immer den aktuellen Stand der Modelle.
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

-- Biome in Reihenfolge, Tiere je Biom
local reihen = {}
for _, b in D.Biome do reihen[b.id] = {} end
for _, t in D.TierListe do
	if reihen[t.biom] then table.insert(reihen[t.biom], t) end
end
local maxProReihe = 0
for _, b in D.Biome do maxProReihe = math.max(maxProReihe, #reihen[b.id]) end

local breite = maxProReihe * ABSTAND + 30
local VORNE = 50 -- Platz vor der ersten Reihe (Ankunft + Rueckweg-Feld)
local tiefe = #D.Biome * REIHE + VORNE + 14
local mitte = SCHAU_POS + Vector3.new(0, 0, tiefe / 2 - VORNE)
local boden = teil("Boden", Vector3.new(breite, 2, tiefe), CFrame.new(mitte - Vector3.new(0, 1, 0)), rgb(235, 228, 210), Enum.Material.Plastic)
boden.TopSurface = Enum.SurfaceType.Studs
-- Rand (niedrige Mauer, damit niemand herunterfaellt)
for _, r in {
	{ Vector3.new(breite, 4, 1), Vector3.new(0, 2, -tiefe / 2) }, { Vector3.new(breite, 4, 1), Vector3.new(0, 2, tiefe / 2) },
	{ Vector3.new(1, 4, tiefe), Vector3.new(-breite / 2, 2, 0) }, { Vector3.new(1, 4, tiefe), Vector3.new(breite / 2, 2, 0) },
} do
	teil("Rand", r[1], CFrame.new(mitte + r[2]), rgb(160, 105, 62), Enum.Material.WoodPlanks)
end

local BIOM_FARBE = { Wiese = rgb(120, 215, 90), Pilzwald = rgb(170, 110, 230), Sumpf = rgb(110, 150, 110), Wueste = rgb(235, 190, 110), Schnee = rgb(215, 232, 250), Kristall = rgb(150, 110, 230) }

-- Reihen: vorne (kleines z) = Biom 1; Tiere schauen nach -Z (zum Eingang)
for i, b in ipairs(D.Biome) do
	local z = SCHAU_POS.Z + (i - 1) * REIHE
	local x0 = SCHAU_POS.X + (#reihen[b.id] - 1) * ABSTAND / 2 -- Blick +Z: +X ist links -> Gewoehnlich links
	-- Biom-Schild links an der Reihe
	local schild = teil("BiomSchild", Vector3.new(12, 4, 1), CFrame.new(SCHAU_POS.X + breite / 2 - 8, 4, z - 6), BIOM_FARBE[b.id] or rgb(200, 200, 200))
	text(schild, b.name, rgb(255, 255, 255), Enum.NormalId.Front)
	-- Streifen in Biom-Farbe unter der Reihe
	teil("Streifen", Vector3.new(breite - 6, 0.2, 10), CFrame.new(SCHAU_POS.X, 0.1, z), (BIOM_FARBE[b.id] or rgb(200, 200, 200)):Lerp(rgb(255, 255, 255), 0.45))
	for k, t in ipairs(reihen[b.id]) do
		local x = x0 - (k - 1) * ABSTAND
		local s = D.Seltenheit[t.selten]
		local sockel = teil("Sockel", Vector3.new(1, 9, 9), CFrame.new(x, 0.5, z) * CFrame.Angles(0, 0, math.rad(90)), s.farbe, Enum.Material.SmoothPlastic)
		sockel.Shape = Enum.PartType.Cylinder
		local ok, m = pcall(T.bauen, t.id)
		if ok and m then
			m:PivotTo(CFrame.new(x, 1, z)) -- Vorderseite -Z = zum Besucher
			for _, p in m:GetDescendants() do
				if p:IsA("BasePart") then p.Anchored = true; p.CanCollide = false end
			end
			m.Parent = ordner
			local hoehe = m:GetExtentsSize().Y
			local anker = teil("NamensAnker", Vector3.new(0.2, 0.2, 0.2), CFrame.new(x, 1 + hoehe + 2.2, z), rgb(255, 255, 255))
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
			r.Text = s.name
			r.TextColor3 = s.farbe
			r.Parent = bb
		else
			warn("Tierschau: " .. t.id .. " nicht gebaut: " .. tostring(m))
		end
	end
	task.wait()
end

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
local hin = feld("ZurTierschau", EINGANG, rgb(120, 220, 255), "TIERSCHAU")
local zurueckPos = SCHAU_POS + Vector3.new(0, 0, -36)
local zurueck = feld("ZurueckZumKessel", zurueckPos, rgb(255, 210, 90), "ZURÜCK")

local sperre = {}
local function verbinden(f, ziel, blick)
	f.Touched:Connect(function(hit)
		local char = hit.Parent
		local pl = Players:GetPlayerFromCharacter(char)
		local hrp = char and char:FindFirstChild("HumanoidRootPart")
		if not (pl and hrp) or (sperre[pl] and os.clock() - sperre[pl] < 2) then return end
		sperre[pl] = os.clock()
		char:PivotTo(CFrame.lookAt(ziel + Vector3.new(0, 4, 0), blick + Vector3.new(0, 4, 0)))
	end)
end
-- Ankunft neben dem Rueckweg-Feld, Blick auf die Tierreihen; zurueck neben dem Eingang, Blick zum Spawn
verbinden(hin, zurueckPos + Vector3.new(12, 0, 0), SCHAU_POS + Vector3.new(12, 0, 20))
verbinden(zurueck, EINGANG + Vector3.new(0, 0, -12), EINGANG + Vector3.new(0, 0, -30))
Players.PlayerRemoving:Connect(function(pl) sperre[pl] = nil end)

ordner.Parent = workspace
