-- Bubble Safari: Event-Platz (Winterkugel) auf der Wiese links. Aufruf in Edit: loadstring(quelle)("an" oder "aus")
-- Vorlagen: ServerStorage.BS_Deko.Eventplatz (Asset 128245182947596, Palette 133361453703205, Blender/_Skripte/voxel_eventplatz.py).
-- Gras und Blumen, die im Weg stehen, warten in ServerStorage.EventPlatzLager (nicht loeschen).
-- Tiere stellt ServerScriptService/EventPlatz auf (Teile "TierPlatz", Attribut Nr), Shop + Uhr macht StarterPlayerScripts/EventPlatz.
local modus = ... or "an"
local SS, Map = game:GetService("ServerStorage"), workspace.Map
local V, CF, rgb = Vector3.new, CFrame.new, Color3.fromRGB
local C = CF(-94, 0, -60) -- Mitte der freien Wiese; Eingang zeigt nach -Z zum Querweg. Bei Aenderung auch MITTE in StarterPlayerScripts/EventPlatz und PLATZ in StartplatzLuft
local alt = Map.Hub:FindFirstChild("EventPlatz")
if alt then alt:Destroy() end
local lager = SS:FindFirstChild("EventPlatzLager")
if lager then
	for _, h in lager:GetChildren() do
		local ziel = Map
		for _, n in h.Name:split("/") do ziel = ziel:FindFirstChild(n) or ziel end
		for _, p in h:GetChildren() do p.Parent = ziel end
	end
	lager:Destroy()
end
-- Deko am Querweg: Platz fuer den Eingang (AltX = Ort ohne Event)
for _, p in Map.Wege.QuerwegDeko:GetChildren() do
	local x = p:GetAttribute("AltX")
	if x then p.CFrame = CF(x - p.Position.X, 0, 0) * p.CFrame p:SetAttribute("AltX", nil) end
end
if modus == "aus" then return "Event-Platz weg, Wiese wie vorher" end
for _, w in { { "Laterne", -124, -104 }, { "Lampe", -124, -104 }, { "Laterne", -90, -84 }, { "Lampe", -90, -84 }, { "Bank", -106, -117 }, { "Blumenbusch", -98, -109 }, { "Blumenbusch", -114, -125 } } do
	for _, p in Map.Wege.QuerwegDeko:GetChildren() do
		if p.Name == w[1] and not p:GetAttribute("AltX") and math.abs(p.Position.X - w[2]) < 1 then
			p:SetAttribute("AltX", p.Position.X)
			p.CFrame = CF(w[3] - p.Position.X, 0, 0) * p.CFrame
		end
	end
end

-- Platz frei machen
lager = Instance.new("Folder")
lager.Name, lager.Parent = "EventPlatzLager", SS
local BLEIBT = { Laterne = true, Lampe = true, Bank = true, Trog = true, Teich = true, Bach = true, Gischt = true, Zaun = true }
local weg = 0
for _, pfad in { "Gelaende/Wiese", "Gelaende/KesselDeko", "Wege/QuerwegDeko" } do
	local a, b = table.unpack(pfad:split("/"))
	local o = Map[a]:FindFirstChild(b)
	local h = Instance.new("Folder")
	h.Name, h.Parent = pfad, lager
	for _, p in o:GetChildren() do
		if p:IsA("BasePart") and not BLEIBT[p.Name] and p.Size.Magnitude < 16 then
			local d = C:PointToObjectSpace(p.Position)
			if Vector2.new(d.X, d.Z).Magnitude < 24.5 or (math.abs(d.X) < 9.5 and d.Z < 0 and d.Z > -38) then p.Parent = h weg += 1 end
		end
	end
end

local f = Instance.new("Model")
f.Name = "EventPlatz"
local vor = SS.BS_Deko.Eventplatz
local function mesh(name, cf, s, neon, farbe) -- Modelle: Ursprung am Boden, Vorderseite -Z
	local v = vor[name]
	local p = v:Clone()
	p.Name, p.Size, p.CFrame = name, v.Size * (s or 1), C * cf * CF((v.Position - v:GetAttribute("Ursprung")) * (s or 1))
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery = true, false, false, false
	if neon then p.Material, p.TextureID, p.Color, p.CastShadow = Enum.Material.Neon, "", farbe, false end
	p.Parent = f
	return p
end
local function schnee(name, cf, s) -- aus der Schneewelt
	for _, v in SS.BS_Welten.schnee[name]:GetChildren() do
		local p = v:Clone()
		p.Name, p.Size, p.CFrame = name, v.Size * s, C * cf * CF(v.Position * s) * v.CFrame.Rotation
		if p.TextureID ~= "" then p.TextureID = "rbxassetid://126113758232699" end -- 256er Palette; die 8x8-Palette wirkt hier grau
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery = true, false, false, false
		p.Parent = f
	end
end
local function teil(name, size, cf, farbe, mat, props)
	local p = Instance.new("Part")
	p.Name, p.Size, p.CFrame, p.Color, p.Material = name, size, C * cf, farbe, mat or Enum.Material.SmoothPlastic
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery = true, false, false, false
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	for k, v in props or {} do p[k] = v end
	p.Parent = f
	return p
end
local function saeule(r, h, x, z) -- unsichtbare runde Kollision
	return teil("Kollision", V(h, r * 2, r * 2), CF(x, h / 2, z) * CFrame.Angles(0, 0, math.pi / 2), rgb(255, 255, 255), nil, { Shape = Enum.PartType.Cylinder, Transparency = 1, CanCollide = true, CastShadow = false })
end
local function ring(grad, r) local a = math.rad(grad) return math.sin(a) * r, -math.cos(a) * r end -- 0 = Eingang (-Z)
local GOLD, LICHT = rgb(255, 200, 58), rgb(255, 214, 96)

-- Boden + Winterkugel
mesh("Platz", CF(0, 0, 0))
saeule(20.5, 0.4, 0, 0)
teil("Kollision", V(13, 0.4, 20), CF(0, 0.2, -26), rgb(255, 255, 255), nil, { Transparency = 1, CanCollide = true, CastShadow = false })
mesh("Sockel", CF(0, 0.4, 0))
mesh("Innen", CF(0, 0.4, 0))
mesh("Innen_G", CF(0, 0.4, 0), 1, true, GOLD)
local glas = teil("Glas", V(17.4, 17.4, 17.4), CF(0, 12.4, 0), rgb(150, 205, 255), Enum.Material.SmoothPlastic, { Shape = Enum.PartType.Ball, Transparency = 0.82, Reflectance = 0.12, CastShadow = false })
local pl = Instance.new("PointLight")
pl.Color, pl.Range, pl.Brightness, pl.Parent = rgb(190, 220, 255), 26, 1.1, glas
saeule(7, 20, 0, 0)

-- Eingangsbogen mit Schild
local bz = -24
mesh("Bogen", CF(0, 0.2, bz))
mesh("Bogen_G", CF(0, 0.2, bz), 1, true, GOLD)
for _, s in { -1, 1 } do saeule(1.8, 11, s * 7.5, bz) end
local schild = teil("Schild", V(18, 5, 2.3), CF(0, 13.45, bz), rgb(255, 255, 255), nil, { Transparency = 1, CastShadow = false })
for _, seite in { Enum.NormalId.Front, Enum.NormalId.Back } do
	local sg = Instance.new("SurfaceGui")
	sg.Face, sg.SizingMode, sg.PixelsPerStud, sg.LightInfluence, sg.MaxDistance = seite, Enum.SurfaceGuiSizingMode.PixelsPerStud, 40, 0, 260
	sg.Parent = schild
	for _, z in { { "Titel", 0.02, 0.66, "WINTERKUGEL", GOLD, 7 }, { "Uhr", 0.67, 0.3, "", rgb(255, 255, 255), 4 } } do
		local l = Instance.new("TextLabel")
		l.Name, l.Size, l.Position, l.BackgroundTransparency, l.Text, l.TextScaled, l.TextColor3 = z[1], UDim2.fromScale(0.94, z[3]), UDim2.fromScale(0.03, z[2]), 1, z[4], true, z[5]
		l.Font = Enum.Font.FredokaOne
		local st = Instance.new("UIStroke")
		st.Thickness, st.Color, st.Parent = z[6], rgb(16, 20, 54), l
		l.Parent = sg
	end
end

-- Podeste fuer die sechs Tiere: haeufige hinten, die seltensten vorne am Eingang
local GRAD = { -126, 126, -84, 84, -42, 42 }
for i, g in GRAD do
	local x, z = ring(g, 15.6)
	mesh("Podest", CF(x, 0.2, z))
	saeule(4.1, 2.6, x, z)
	local ort = V(x, 2.7, z)
	local p = teil("TierPlatz", V(1, 0.2, 1), CFrame.lookAt(ort, V(0, 2.7, -40)), rgb(255, 255, 255), nil, { Transparency = 1, CastShadow = false })
	p:SetAttribute("Nr", i)
end

-- Lichterkette rundum
local FARBEN = { rgb(255, 80, 80), rgb(255, 205, 60), rgb(90, 225, 110), rgb(80, 175, 255) }
local vorher, n = nil, 0
for _, g in { 24, 63, 105, 147, 213, 255, 297, 336 } do
	local x, z = ring(g, 19.6)
	mesh("Mast", CF(x, 0.2, z))
	mesh("Mast_G", CF(x, 0.2, z), 1, true, LICHT)
	saeule(0.8, 12, x, z)
	local hier = V(x, 11, z)
	if vorher then
		local a, b = vorher, hier
		local zahl = math.floor((b - a).Magnitude / 1.9)
		local letzter = a
		for k = 1, zahl do
			local t = k / zahl
			local ort = a:Lerp(b, t) - V(0, 2.6 * 4 * t * (1 - t), 0)
			teil("Kabel", V(0.12, 0.12, (ort - letzter).Magnitude + 0.05), CFrame.lookAt((ort + letzter) / 2, ort), rgb(24, 70, 44), nil, { CastShadow = false })
			letzter = ort
			if k < zahl then
				n += 1
				teil("Licht", V(0.55, 0.7, 0.55), CF(ort - V(0, 0.4, 0)), FARBEN[n % 4 + 1], Enum.Material.Neon, { CastShadow = false })
			end
		end
	end
	vorher = hier
end

-- Deko: Tannen hinten, Geschenke, Schneemann, Zuckerstangen am Weg, Eiskristalle
for _, t in { { 158, 23.5, 0.56 }, { 202, 23.5, 0.5 } } do
	local x, z = ring(t[1], t[2])
	schnee("Lichtertanne", CF(x, 0, z), t[3])
	saeule(2.5, 14, x, z)
end
do
	local x, z = ring(180, 15.5)
	mesh("Geschenke", CF(x, 0.3, z) * CFrame.Angles(0, 2.6, 0), 1.15)
	saeule(4, 4, x, z)
	schnee("Schneemann", CF(-11.5, 0.3, -21) * CFrame.Angles(0, -0.35, 0), 0.23)
	saeule(2.4, 7, -11.5, -21)
	mesh("Geschenke", CF(12, 0.3, -20.5) * CFrame.Angles(0, 0.5, 0), 0.8)
	saeule(3, 3, 12, -20.5)
end
for _, s in { -1, 1 } do
	for _, z in { -29.5 } do
		mesh("Zuckerstange", CF(s * 6.3, 0.2, z) * CFrame.Angles(0, if s > 0 then math.pi else 0, 0), 0.7)
	end
end
for _, t in { { 84, 22, 0.55, 1 }, { 276, 22, 0.6, 2 }, { 126, 22.5, 0.45, 3 } } do
	local x, z = ring(t[1], t[2])
	schnee("Eiskristall", CF(x, 0, z) * CFrame.Angles(0, t[4], 0), t[3])
end

-- goldenes Pfotenfeld vor der Kugel: draufstellen oeffnet den Shop
local pf = CF(0, 0, -11.8)
local flach = CFrame.Angles(0, 0, math.pi / 2)
teil("Rand", V(0.5, 6.4, 6.4), pf * CF(0, 0.35, 0) * flach, GOLD, Enum.Material.Neon, { Shape = Enum.PartType.Cylinder, CastShadow = false })
teil("PfotenFeld", V(0.5, 5.6, 5.6), pf * CF(0, 0.4, 0) * flach, rgb(34, 46, 104), nil, { Shape = Enum.PartType.Cylinder, CastShadow = false })
for _, b in { { 0, -0.75, 2, 1.5 }, { -1.55, 0.35, 0.8, 1 }, { -0.55, 1.15, 0.8, 1 }, { 0.55, 1.15, 0.8, 1 }, { 1.55, 0.35, 0.8, 1 } } do
	teil("Pfote", V(b[3], 0.5, b[4]), pf * CF(b[1], 0.46, b[2]), GOLD, Enum.Material.Neon, { CastShadow = false })
end

-- Schneefall ueber dem Platz und in der Kugel
local function flocken(p, rate, tempo, dauer, gross)
	local e = Instance.new("ParticleEmitter")
	e.Name, e.Rate, e.Speed, e.Lifetime, e.EmissionDirection = "Schnee", rate, NumberRange.new(tempo * 0.7, tempo), NumberRange.new(dauer * 0.8, dauer), Enum.NormalId.Bottom
	e.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	e.Size, e.LightEmission, e.Color = NumberSequence.new(gross), 0.4, ColorSequence.new(rgb(255, 255, 255))
	e.SpreadAngle, e.RotSpeed, e.Rotation = Vector2.new(12, 12), NumberRange.new(-60, 60), NumberRange.new(0, 360)
	e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.1, 0.1), NumberSequenceKeypoint.new(0.85, 0.2), NumberSequenceKeypoint.new(1, 1) })
	e.Parent = p
end
flocken(teil("Wolke", V(36, 1, 36), CF(0, 24, 0), rgb(255, 255, 255), nil, { Transparency = 1, CastShadow = false }), 34, 4.5, 5.4, 0.45)
flocken(teil("KugelWolke", V(8, 0.5, 8), CF(0, 18.6, 0), rgb(255, 255, 255), nil, { Transparency = 1, CastShadow = false }), 12, 2.4, 4, 0.35)
f.Parent = Map.Hub
return ("Event-Platz steht: %d Teile, %d alte Teile im Lager"):format(#f:GetDescendants(), weg)
