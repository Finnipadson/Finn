-- Bubble Safari: Welt bauen (per execute_luau: loadstring(GetAsync(".../Bauen/Map.lua"))())
-- Aufbau wie ein Kessel mit Schlucht: Boden ueberall Y=0, Klippen Y=0..RAND ringsum.
--   Kessel (Grundstuecke, Spawn, Laden): X -150..150, Z -190..0
--   Wurfplatz in der Mitte am Schlucht-Eingang (0, 0, -12)
--   Schlucht: X -50..50, Z 0..6620 (+Z = Flugrichtung), 6 Biome hintereinander
local rng = Random.new(42)
local V, CF = Vector3.new, CFrame.new
local function rgb(r, g, b) return Color3.fromRGB(r, g, b) end

local RAND = 81 -- Hoehe der Klippen-Oberkante (3 Stufen a 27)
local SB = 50 -- halbe Schluchtbreite (Schlucht 100 breit)
local DATEN = require(game:GetService("ReplicatedStorage"):WaitForChild("Daten"):Clone())
local KX, KZ = 150, -190 -- Kessel: X -KX..KX, Z KZ..0 (hinten 6 Studs hinter dem voll ausgebauten Gehege)
local ENDE = 6620 -- Tal-Ende (Daten.TAL_ENDE + 20); Biome 1-3 bis 2400, 4-6 bis 6600

local alt = workspace:FindFirstChild("Map")
if alt then alt:Destroy() end
for _, n in { "Baseplate", "_Tierschau" } do
	local x = workspace:FindFirstChild(n)
	if x then x:Destroy() end
end

local Map = Instance.new("Folder")
Map.Name = "Map"
Map.Parent = workspace

local function P(parent, name, size, cf, color, mat, extra)
	local p = Instance.new("Part")
	p.Name = name
	p.Size = size
	p.CFrame = cf
	p.Color = color
	p.Material = mat or Enum.Material.SmoothPlastic
	p.Anchored = true
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	if extra then
		for k, v in extra do p[k] = v end
	end
	p.Parent = parent
	return p
end
local function deko(parent, name, size, cf, color, mat, extra)
	local p = P(parent, name, size, cf, color, mat, extra)
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	return p
end
local function ordner(name, parent)
	local f = Instance.new("Folder")
	f.Name = name
	f.Parent = parent or Map
	return f
end
local function schildText(part, text, farbe, seite)
	local sg = Instance.new("SurfaceGui")
	sg.Face = seite or Enum.NormalId.Front
	sg.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	sg.PixelsPerStud = 8
	sg.Parent = part
	local t = Instance.new("TextLabel")
	t.Size = UDim2.fromScale(1, 1)
	t.BackgroundTransparency = 1
	t.Text = text
	t.TextScaled = true
	t.Font = Enum.Font.FredokaOne
	t.TextColor3 = farbe or rgb(255, 255, 255)
	local st = Instance.new("UIStroke")
	st.Thickness = 3
	st.Color = rgb(40, 40, 60)
	st.Parent = t
	t.Parent = sg
end

local GRAS1, GRAS2 = rgb(105, 215, 65), rgb(88, 198, 55) -- kraeftiges Spielzeug-Gruen
local ERDE1, ERDE2 = rgb(172, 96, 64), rgb(156, 86, 57) -- rotbraune Felsen

-- ===== Voxel-Stil (Vorlage: Probe.lua / TVA-Video) =====
local GRUEN = { rgb(86, 200, 60), rgb(70, 180, 50), rgb(110, 215, 75) }
local ERDE = { rgb(140, 92, 55), rgb(122, 78, 46), rgb(158, 106, 64) }
local function zufall(t) return t[rng:NextInteger(1, #t)] end
local function noppen(p) -- Roblox-Noppen wie bei Bausteinen
	p.Material = Enum.Material.Plastic
	p.TopSurface = Enum.SurfaceType.Studs
	return p
end
local Gelaende = ordner("Gelaende")
local KDeko = ordner("KesselDeko", Gelaende)

-- Blender-Baeume (ServerStorage.BS_Deko, je 1 MeshPart mit Paletten-Textur; Quelle Blender/BubbleSafari/VoxelBaum)
local DEKO = game:GetService("ServerStorage"):FindFirstChild("BS_Deko")
local BAUM_VORLAGEN = DEKO and { DEKO:FindFirstChild("Baum_Rund"), DEKO:FindFirstChild("Baum_Hoch"), DEKO:FindFirstChild("Baum_Breit") }
local function voxelBaum(f, pos, s, gruen)
	if BAUM_VORLAGEN and BAUM_VORLAGEN[1] and not gruen then -- Wiesen-Gruen: Mesh-Baum
		local b = BAUM_VORLAGEN[rng:NextInteger(1, #BAUM_VORLAGEN)]:Clone()
		b.Size = b.Size * (s * 1.5)
		b.CFrame = CF(pos + V(0, b.Size.Y / 2 - 0.2, 0)) * CFrame.Angles(0, rng:NextNumber(0, math.pi * 2), 0)
		b.Parent = f
		return
	end
	local stamm = rng:NextNumber(3, 6) * s
	deko(f, "Stamm", V(2, stamm, 2) * s ^ 0.5, CF(pos + V(0, stamm / 2, 0)), rgb(115, 75, 42))
	local mitte = pos + V(0, stamm + 3 * s, 0)
	for i = 1, rng:NextInteger(8, 12) do
		local r = rng:NextNumber(2.4, 4) * s
		local off = V(rng:NextNumber(-3, 3), rng:NextNumber(-1.5, 2.5), rng:NextNumber(-3, 3)) * s
		deko(f, "Laub", V(r, r, r), CF(mitte + off) * CFrame.Angles(0, rng:NextNumber(0, 1.5), 0), zufall(gruen or GRUEN))
	end
end
-- Voxel-Baum mit eigener Palette (Pilzwald: dunkles Blaugruen, Sumpf: Oliv); Paletten = umgefaerbte Wiesen-Palette
local BAUM_PILZWALD, BAUM_SUMPF = "rbxassetid://92317318388731", "rbxassetid://72366011102480"
local function paletteBaum(f, pos, s, textur)
	if not (BAUM_VORLAGEN and BAUM_VORLAGEN[1]) then return voxelBaum(f, pos, s) end
	local b = BAUM_VORLAGEN[rng:NextInteger(1, #BAUM_VORLAGEN)]:Clone()
	b.Size = b.Size * (s * 1.5)
	b.CFrame = CF(pos + V(0, b.Size.Y / 2 - 0.2, 0)) * CFrame.Angles(0, rng:NextNumber(0, math.pi * 2), 0)
	b.TextureID = textur
	b.Parent = f
end
-- Blender-Deko (Pilze, Sonnenblume, Blumenbusch, Stein; gleiche Wuerfelgroesse wie die Baeume)
local function meshDeko(name, f, pos, skala)
	local v = DEKO and DEKO:FindFirstChild(name)
	if not v then return false end
	local b = v:Clone()
	b.Size = b.Size * skala
	b.CFrame = CF(pos + V(0, b.Size.Y / 2 - 0.2, 0)) * CFrame.Angles(0, rng:NextNumber(0, math.pi * 2), 0)
	b.Parent = f
	return true
end
local function voxelPilz(f, pos, s, farbe)
	if not farbe then
		local name = if rng:NextNumber() < 0.7 then "Pilz_Rot" else "Pilz_Braun"
		if meshDeko(name, f, pos, s * 1.4) then return end
	end
	farbe = farbe or rgb(225, 45, 45)
	deko(f, "Stiel", V(1.2, 2.2, 1.2) * s, CF(pos + V(0, 1.1 * s, 0)), rgb(245, 235, 215))
	deko(f, "Kappe", V(3.2, 1.4, 3.2) * s, CF(pos + V(0, 2.6 * s, 0)), farbe)
	deko(f, "Kappe", V(2.2, 0.6, 2.2) * s, CF(pos + V(0, 3.4 * s, 0)), farbe)
	for _, o in { V(-0.9, 3.35, 0.6), V(0.8, 3.35, -0.5), V(0.2, 3.75, 0.2), V(-0.5, 2.6, -1.5) } do
		deko(f, "Punkt", V(0.6, 0.4, 0.6) * s, CF(pos + o * s), rgb(255, 255, 255))
	end
end
local function sonnenblume(f, pos)
	if meshDeko("Sonnenblume", f, pos, rng:NextNumber(1.1, 1.5)) then return end
	local h = rng:NextNumber(5, 8)
	deko(f, "Stiel", V(0.6, h, 0.6), CF(pos + V(0, h / 2, 0)), rgb(70, 150, 50))
	deko(f, "Blatt", V(1.6, 0.4, 0.8), CF(pos + V(0.8, h * 0.45, 0)), rgb(80, 170, 55))
	local k = pos + V(0, h + 0.5, 0)
	for i = 0, 7 do
		local w = i / 8 * math.pi * 2
		deko(f, "Bluete", V(1, 1, 0.5), CF(k + V(math.cos(w) * 1.3, math.sin(w) * 1.3, 0)), rgb(255, 205, 30))
	end
	deko(f, "Mitte", V(1.6, 1.6, 0.6), CF(k), rgb(110, 70, 35))
end
local BLUMEN = { rgb(255, 110, 160), rgb(255, 225, 60), rgb(180, 120, 255), rgb(255, 255, 255), rgb(255, 140, 60) }
local function blume(f, pos)
	if meshDeko("Blumen", f, pos, rng:NextNumber(0.5, 0.7)) then return end
	deko(f, "Stiel", V(0.35, 1.2, 0.35), CF(pos + V(0, 0.6, 0)), rgb(70, 150, 50))
	deko(f, "Bluete", V(1, 0.6, 1), CF(pos + V(0, 1.4, 0)), zufall(BLUMEN))
end
local function zufallsDeko(f, pos)
	local r = rng:NextNumber()
	if r < 0.45 then
		voxelBaum(f, pos, rng:NextNumber(0.8, 1.2))
	elseif r < 0.63 then
		voxelPilz(f, pos, rng:NextNumber(0.8, 1.3))
	elseif r < 0.73 then
		sonnenblume(f, pos)
	elseif r < 0.87 then
		meshDeko("Blumenbusch", f, pos, rng:NextNumber(1.2, 1.6))
	elseif r < 0.95 then
		meshDeko("Stein", f, pos, rng:NextNumber(1.0, 1.6))
	end
end

-- Pixel-Erdtextur (Variante B "Schichten", Texturen/erde_varianten.py) auf die Seitenflaechen der Erdbloecke.
-- Bloecke laufen am Stueck durch (Laenge Vielfaches von 16 = Kachelbreite), damit die Baender ohne Versatz/Fugen weiterlaufen.
local WAND_TEXTUR = "rbxassetid://116301489467986"
local function erdTextur(p, textur)
	for _, face in { Enum.NormalId.Front, Enum.NormalId.Back, Enum.NormalId.Left, Enum.NormalId.Right } do
		local t = Instance.new("Texture")
		t.Name = "ErdTextur"
		t.Texture = textur or WAND_TEXTUR
		t.Face = face
		t.StudsPerTileU = 16
		t.StudsPerTileV = 32
		t.Parent = p
	end
end

-- Hochebene ganz aussen: Erde + 3 Studs dicke Noppen-Grasdecke
local function hochebene(x1, x2, z1, z2, oben, wand)
	local mx, mz = (x1 + x2) / 2, (z1 + z2) / 2
	erdTextur(P(Gelaende, "Hochebene", V(x2 - x1, RAND, z2 - z1), CF(mx, RAND / 2, mz), if wand then oben else ERDE[1]), wand)
	noppen(P(Gelaende, "HochGras", V(x2 - x1, 3, z2 - z1), CF(mx, RAND + 1.5, mz), oben or GRUEN[1]))
end

-- Eine Terrassenstufe: Erdbloecke mit Pixel-Flecken, Graskappe mit Ueberhang, Gras-Tropfen, Deko oben
-- innen = Richtung zum Kessel (Einheitsvektor entlang X oder Z)
-- Gegen Flackern (Z-Fighting): nichts darf sich mit gleich hoher/gleich tiefer Flaeche ueberlappen.
--   Flecken bekommen eigene Zeilen, Tropfen eigene 4er-Plaetze, und der Gras-Ueberhang laesst
--   an den Enden (trimA/trimB) die Ecken frei, wo eine quer laufende Stufe gleicher Hoehe steht.
local function terrasse(x1, x2, z1, z2, h0, innen, wackeln, stil, trimA, trimB)
	stil = stil or {}
	trimA, trimB = trimA or 0, trimB or 0
	local gr = stil.gruen or GRUEN
	local dekoOrdner = stil.ordner or KDeko
	local entlangX = innen.X == 0
	local laenge = if entlangX then x2 - x1 else z2 - z1
	local tiefe = if entlangX then z2 - z1 else x2 - x1
	local n = math.max(1, math.round(laenge / (stil.stueck or 16)))
	local stueck = laenge / n
	local mx, mz = (x1 + x2) / 2, (z1 + z2) / 2
	local seite = if entlangX then V(1, 0, 0) else V(0, 0, 1)
	do -- Erde am Stueck (max. 1600 Studs je Teil)
		local start, rest = (if entlangX then x1 else z1), laenge
		while rest > 0.01 do
			local len = math.min(rest, 1600)
			local a = start + len / 2
			local c = if entlangX then V(a, 0, mz) else V(mx, 0, a)
			erdTextur(P(Gelaende, "Terrasse", if entlangX then V(len, h0, tiefe) else V(tiefe, h0, len), CF(c + V(0, h0 / 2, 0)), if stil.wand then gr[1] else ERDE[1]), stil.wand) -- neue Biome: Grundfarbe = Oberflaeche (sonst blitzt die Erd-Oberseite in der Ferne durch)
			start += len
			rest -= len
		end
	end
	for i = 0, n - 1 do
		local a = (if entlangX then x1 else z1) + (i + 0.5) * stueck
		local c = if entlangX then V(a, 0, mz) else V(mx, 0, a)
		local h = h0
		local farbe = zufall(gr)
		noppen(P(Gelaende, "TerrasseGras", if entlangX then V(stueck, 3, tiefe) else V(tiefe, 3, stueck), CF(c + V(0, h + 1.5, 0)), farbe))
		local kante = c + innen * (tiefe / 2)
		-- Ueberhang (2 Studs zur Schlucht), an den Enden ggf. gekuerzt
		local L0 = (if entlangX then x1 else z1)
		local s0 = math.max(a - stueck / 2, L0 + trimA)
		local s1 = math.min(a + stueck / 2, L0 + laenge - trimB)
		if s1 - s0 > 0.5 then
			local m = (s0 + s1) / 2 - a
			noppen(P(Gelaende, "TerrasseGras", if entlangX then V(s1 - s0, 3, 2) else V(2, 3, s1 - s0), CF(kante + innen + seite * m + V(0, h + 1.5, 0)), farbe))
			-- Tropfen auf getrennten 4-Stud-Plaetzen
			local plaetze = {}
			for q = s0 + 2, s1 - 2, 4 do table.insert(plaetze, q - a) end
			for _ = 1, math.min(#plaetze, rng:NextInteger(2, 4)) do
				local q = table.remove(plaetze, rng:NextInteger(1, #plaetze))
				local lh = rng:NextInteger(1, 3) * 1.5
				deko(Gelaende, "Tropfen", V(2, lh, 2), CF(kante + innen + seite * q + V(0, h - lh / 2, 0)), farbe)
			end
		end
	end
	-- Deko oben auf der Stufe
	local y = h0 + 3
	local mittig = if entlangX then V(0, 0, mz) else V(mx, 0, 0)
	for t = 6, laenge - 6, stil.abstand or 14 do
		local entlang = (if entlangX then x1 else z1) + t + rng:NextNumber(-3, 3)
		local quer = rng:NextNumber(-tiefe / 2 + 3, tiefe / 2 - 3)
		local pos = mittig + seite * entlang + innen * quer + V(0, y, 0)
		local dk = stil.deko or zufallsDeko
		dk(dekoOrdner, pos)
		for k = 1, stil.blumen or 2 do
			blume(dekoOrdner, mittig + seite * (entlang + rng:NextNumber(-6, 6)) + innen * rng:NextNumber(-tiefe / 2 + 1, tiefe / 2 - 1) + V(0, y, 0))
		end
	end
end

-- Kessel-Rand: 5 Stufen nach aussen, oberste = Hochebenen-Hoehe
local T, STUFEN = 16, 3
local AUSSEN = T * STUFEN -- 48
for k = 0, STUFEN - 1 do
	local h = math.floor(RAND * (k + 1) / STUFEN) -- 27, 54, 81
	local w = k < STUFEN - 1
	local a, b = k * T, (k + 1) * T
	terrasse(-KX - b, KX + b, KZ - b, KZ - a, h, V(0, 0, 1), w, nil, T, T) -- hinten (Ecken frei)
	terrasse(-KX - b, -KX - a, KZ - a, a, h, V(1, 0, 0), w, nil, 2, 2) -- links (Innenecken gehoeren dem Querueberhang)
	terrasse(KX + a, KX + b, KZ - a, a, h, V(-1, 0, 0), w, nil, 2, 2) -- rechts
	terrasse(-KX - b, -SB - b, a, b, h, V(0, 0, -1), w, nil, T, 0) -- vorne links (Ecke gehoert zur Schlucht-Terrasse)
	terrasse(SB + b, KX + b, a, b, h, V(0, 0, -1), w, nil, 0, T) -- vorne rechts
	task.wait()
end
hochebene(-KX - AUSSEN - 110, KX + AUSSEN + 110, KZ - AUSSEN - 110, KZ - AUSSEN) -- hinten
hochebene(-KX - AUSSEN - 110, -KX - AUSSEN, KZ - AUSSEN, AUSSEN) -- links neben Kessel
hochebene(KX + AUSSEN, KX + AUSSEN + 110, KZ - AUSSEN, AUSSEN) -- rechts neben Kessel
local HOCH_ABSCHNITTE = { -- z von, z bis, Oberflaeche, Wandtextur
	{ AUSSEN, 2400, nil, nil },
	{ 2400, 3600, rgb(236, 196, 120), "rbxassetid://86855674908560" },
	{ 3600, 5000, rgb(245, 248, 252), "rbxassetid://117612587348233" },
	{ 5000, ENDE + 40, rgb(80, 70, 120), "rbxassetid://85024990201464" },
}
for _, h in HOCH_ABSCHNITTE do
	hochebene(-KX - AUSSEN - 110, -SB - AUSSEN, h[1], h[2], h[3], h[4]) -- links der Schlucht
	hochebene(SB + AUSSEN, KX + AUSSEN + 110, h[1], h[2], h[3], h[4]) -- rechts der Schlucht
end
hochebene(-SB, SB, ENDE, ENDE + 40, rgb(80, 70, 120), "rbxassetid://85024990201464") -- Schlucht-Ende
task.wait()

-- Boden: EIN Teil je Flaeche, Schachbrett (10er-Felder) + Pixelgras + gemalte Noppen stecken in der Textur
-- (Texturen/boden_textur.py schach). Farbe = hellere Kachelfarbe per Texture.Color3 (Textur-Grundhelligkeit 236).
local BODEN_TEXTUR = "rbxassetid://110670065747246"
local WIESE_SPAWN = "rbxassetid://121003572586762" -- Texturen/boden_spawn.py (eigene Farben, keine Toenung)
local function bodenFlaeche(parent, x1, x2, z1, z2, hell, wiese)
	local p = P(parent, "Boden", V(x2 - x1, 1, z2 - z1), CF((x1 + x2) / 2, -0.5, (z1 + z2) / 2), hell)
	local t = Instance.new("Texture")
	t.Name = "BodenTextur"
	t.Texture = if type(wiese) == "string" then wiese elseif wiese then WIESE_SPAWN else BODEN_TEXTUR
	t.Face = Enum.NormalId.Top
	t.StudsPerTileU = if type(wiese) == "string" then 40 elseif wiese then 24 else 20
	t.StudsPerTileV = t.StudsPerTileU
	local k = 255 / 236
	t.Color3 = if wiese then Color3.new(1, 1, 1) else Color3.new(math.min(1, hell.R * k), math.min(1, hell.G * k), math.min(1, hell.B * k))
	t.Parent = p
	return p
end
local KB = ordner("KesselBoden", Gelaende)
bodenFlaeche(KB, -KX, KX, KZ, 0, rgb(90, 165, 62), true)
-- Deko unten am Kesselrand (nur wo keine Grundstuecke/Staende sind)
for z = -100, -8, 11 do
	for _, sx in { -1, 1 } do
		local pos = V(sx * rng:NextNumber(KX - 8, KX - 4), 0, z + rng:NextNumber(-3, 3))
		local amBach = sx < 0 and math.abs(pos.Z + 18) < 6
		local r = rng:NextNumber()
		if not amBach then
			if r < 0.6 then voxelBaum(KDeko, pos, 0.8) else voxelPilz(KDeko, pos, 0.9) end
			blume(KDeko, pos + V(-sx * 3, 0, 2))
		end
	end
end
for x = 58, KX - 6, 11 do
	for _, sx in { -1, 1 } do
		local pos = V(sx * x, 0, -rng:NextNumber(4, 8))
		if rng:NextNumber() < 0.6 then voxelBaum(KDeko, pos, 0.8) else voxelPilz(KDeko, pos, 0.9) end
		blume(KDeko, pos + V(0, 0, -3))
	end
end
-- Schwebende Inseln rund um den Kessel
for i = 1, 9 do
	local w = i / 9 * math.pi * 2
	local c = V(math.cos(w) * rng:NextNumber(150, 210), rng:NextNumber(120, 165), -100 + math.sin(w) * rng:NextNumber(130, 170))
	local g = rng:NextNumber(10, 18)
	local insel = DEKO and DEKO:FindFirstChild("Insel")
	if insel then -- Voxel-Insel aus Blender: Oberkante liegt auf Hoehe c.Y
		local b = insel:Clone()
		b.Size = b.Size * (g / 12)
		b.CFrame = CF(c - V(0, b.Size.Y / 2 - 0.1, 0)) * CFrame.Angles(0, rng:NextNumber(0, math.pi * 2), 0)
		b.Parent = KDeko
		c = c - V(0, 1.25, 0) -- Baum/Pilz unten wird bei c + 1,25 gesetzt -> steht auf der Grasoberkante
	else
		noppen(deko(KDeko, "Insel", V(g, 2.5, g), CF(c), zufall(GRUEN)))
		local y, bb = c.Y - 2.5, g
		while bb > 3 do -- umgedrehte Erd-Pyramide
			bb -= rng:NextNumber(2.5, 4)
			deko(KDeko, "InselErde", V(bb, 2.5, bb), CF(c.X, y, c.Z), zufall(ERDE))
			y -= 2.5
		end
	end
	if rng:NextNumber() < 0.6 then voxelBaum(KDeko, c + V(0, 1.25, 0), 0.7) else voxelPilz(KDeko, c + V(0, 1.25, 0), 0.8) end
end
-- Unsichtbare Sperre am Schlucht-Eingang (Spieler bleiben im Kessel)
P(Gelaende, "Absperrung", V(SB * 2, 30, 1), CF(0, 15, 2), rgb(255, 255, 255), nil, { Transparency = 1 })
task.wait()

-- ===== Schlucht mit Biomen =====
local BIOME = {
	{ id = "Wiese", name = "BLUMENWIESE", von = 0, bis = 600, b1 = rgb(90, 165, 62), b2 = rgb(112, 196, 86), textur = true },
	{ id = "Pilzwald", name = "PILZWALD", von = 600, bis = 1400, b1 = rgb(50, 110, 88), b2 = rgb(60, 108, 80), textur = "rbxassetid://135632801020302" },
	{ id = "Sumpf", name = "SUMPF", von = 1400, bis = 2400, b1 = rgb(98, 110, 58), b2 = rgb(88, 103, 64), textur = "rbxassetid://119671364545496" },
	{ id = "Wueste", name = "WÜSTENOASE", von = 2400, bis = 3600, b1 = rgb(230, 190, 120), textur = "rbxassetid://123495037105096" },
	{ id = "Schnee", name = "SCHNEEGIPFEL", von = 3600, bis = 5000, b1 = rgb(240, 245, 250), textur = "rbxassetid://109017034644542" },
	{ id = "Kristall", name = "KRISTALLHÖHLE", von = 5000, bis = ENDE, b1 = rgb(60, 52, 90), textur = "rbxassetid://127605618865440" },
}
local Tal = ordner("Tal")

for _, b in BIOME do
	local f = ordner(b.id, Tal)
	local boden = ordner("Boden", f)
	bodenFlaeche(boden, -SB, SB, b.von, b.bis, b.b1, b.textur)
	-- Bogen mit Biom-Namen ueber der Schlucht: Voxel-Bogen (voxel_biombogen.py, Konzepte/biom-boegen.webp), sonst alte Holzteile
	local bogenZ = if b.von > 0 then b.von else 45
	local bogenId = if DEKO and DEKO:FindFirstChild("Pfeiler_" .. b.id) then b.id else "Wiese"
	local pf, bk, sd = DEKO and DEKO:FindFirstChild("Pfeiler_" .. bogenId), DEKO and DEKO:FindFirstChild("Balken_" .. bogenId), DEKO and DEKO:FindFirstChild("Schild_" .. bogenId)
	if pf and bk and sd then
		local S, Y0 = 2.4, RAND / STUFEN -- Skala, Pfeiler stehen auf der ersten Terrasse
		local MITTE = { Wiese = 2.0, Pilzwald = 2.25, Sumpf = 0.75, Wueste = 1.75, Schnee = 1.25, Kristall = 2.75 } -- Mesh-Mitte ueber Balken-Unterkante (Blender, Studs)
		for _, sx in { -1, 1 } do
			local c = pf:Clone()
			c.Size = c.Size * S
			c.CFrame = CF(sx * 58, Y0 + c.Size.Y / 2, bogenZ) * CFrame.Angles(0, if sx > 0 then math.pi else 0, 0)
			c.Parent = f
		end
		local unten, n, breite = 84, 3, 106
		for k = 0, n - 1 do
			local c = bk:Clone()
			c.Size = V(breite / n, c.Size.Y * S, c.Size.Z * S)
			c.CFrame = CF(-breite / 2 + (k + 0.5) * breite / n, unten + MITTE[bogenId] * S, bogenZ)
			c.Parent = f
		end
		for _, seite in { -1 } do -- Schild nur vorne (Blickrichtung der Blase), Name als Text davor
			local c = sd:Clone()
			c.Size = c.Size * S
			local pos = V(0, unten + c.Size.Y / 2, bogenZ + seite * 6)
			c.CFrame = CFrame.lookAt(pos, pos + V(0, 0, seite))
			c.Parent = f
			local brettMitte = V(0, unten + 6 * S / 2, bogenZ + seite * (6 + c.Size.Z / 2 + 0.3))
			local tp = deko(f, "BiomName", V(42, 10, 0.1), CFrame.lookAt(brettMitte, brettMitte + V(0, 0, seite)), rgb(255, 255, 255), nil, { Transparency = 1 })
			schildText(tp, b.name, rgb(255, 245, 220), Enum.NormalId.Front)
		end
	elseif b.von > 0 then
		for _, s in { -1, 1 } do
			P(f, "BogenPfosten", V(3, RAND + 14, 3), CF(s * (SB + 3), (RAND + 14) / 2, b.von), rgb(120, 85, 55))
		end
		local balken = P(f, "BiomBogen", V(SB * 2 + 12, 8, 1.5), CF(0, RAND + 12, b.von), rgb(120, 85, 55))
		schildText(balken, b.name, rgb(255, 255, 255), Enum.NormalId.Front)
		schildText(balken, b.name, rgb(255, 255, 255), Enum.NormalId.Back)
	end
	task.wait()
end

local function zufallsPos(b, rand)
	return rng:NextNumber(-SB + 5, SB - 5), rng:NextNumber(b.von + (rand or 10), b.bis - (rand or 10))
end
-- Position oben am Schluchtrand (links oder rechts)
local function randPos(b)
	local s = if rng:NextNumber() < 0.5 then -1 else 1
	return s * rng:NextNumber(SB + AUSSEN + 5, SB + AUSSEN + 70), rng:NextNumber(b.von + 5, b.bis - 5)
end

-- Blumenwiese
do
	local b = BIOME[1]
	local f = Tal.Wiese
	local farben = { rgb(255, 120, 170), rgb(255, 215, 60), rgb(190, 140, 255), rgb(255, 255, 255), rgb(255, 140, 80) }
	local d = ordner("Deko", f)
	local function blumenFeld(gx, gz, y, anzahl)
		if DEKO and DEKO:FindFirstChild("Blumen") then
			for i = 1, math.max(1, math.floor(anzahl / 3)) do
				meshDeko("Blumen", d, V(gx + rng:NextNumber(-5, 5), y, gz + rng:NextNumber(-5, 5)), rng:NextNumber(0.8, 1.1))
			end
			return
		end
		local farbe = farben[rng:NextInteger(1, #farben)]
		for i = 1, anzahl do
			local x, z = gx + rng:NextNumber(-6, 6), gz + rng:NextNumber(-6, 6)
			local h = rng:NextNumber(1, 2.5)
			deko(d, "Stiel", V(0.35, h, 0.35), CF(x, y + h / 2, z), rgb(70, 150, 60))
			deko(d, "Bluete", V(1.8, 0.6, 1.8), CF(x, y + h + 0.2, z), farbe)
			deko(d, "Mitte", V(0.7, 0.3, 0.7), CF(x, y + h + 0.55, z), rgb(255, 230, 90))
		end
	end
	task.wait()
	-- oben am Rand: Bluetenbaeume + Blumen
	for i = 1, 40 do
		local x, z = randPos(b)
		local oben = V(x, RAND + 3, z)
		if i % 3 == 0 then -- Kirschbaum (rosa) oder gruener Voxel-Baum
			local kirsch = if rng:NextNumber() < 0.5 then "Baum_Kirsch_Rund" else "Baum_Kirsch_Breit"
			if not (i % 2 == 0 and meshDeko(kirsch, d, oben, rng:NextNumber(1.2, 1.6))) then
				voxelBaum(d, oben, rng:NextNumber(0.9, 1.2))
			end
		elseif i % 3 == 1 then
			zufallsDeko(d, oben)
		else
			blumenFeld(x, z, RAND + 3, 5)
		end
	end
	-- Landmarke: Riesen-Gaensebluemchen am Rand
	local lm = ordner("Landmarke", f)
	local lx, lz = SB + AUSSEN + 18, 380
	deko(lm, "Stiel", V(4, 60, 4), CF(lx, RAND + 30, lz), rgb(70, 160, 60))
	for i = 0, 11 do
		local a = i / 12 * math.pi * 2
		deko(lm, "Blatt", V(6, 1.6, 16), CF(lx, RAND + 60, lz) * CFrame.Angles(0, a, 0) * CF(0, 0, 11), rgb(255, 255, 255))
	end
	deko(lm, "Mitte", V(14, 4, 14), CF(lx, RAND + 61, lz), rgb(255, 210, 40))
	task.wait()
end

-- Pilzwald
do
	local b = BIOME[2]
	local f = Tal.Pilzwald
	local d = ordner("Deko", f)
	local kappen = { rgb(210, 50, 50), rgb(150, 80, 210), rgb(90, 140, 230), rgb(160, 105, 65) }
	local function pilz(x, y, z, s)
		deko(d, "Stiel", V(s * 0.35, s, s * 0.35), CF(x, y + s / 2, z), rgb(235, 225, 200))
		local leucht = rng:NextNumber() < 0.3
		deko(d, "Kappe", V(s * 1.1, s * 0.35, s * 1.1), CF(x, y + s + s * 0.15, z),
			if leucht then rgb(90, 240, 255) else kappen[rng:NextInteger(1, #kappen)],
			if leucht then Enum.Material.Neon else nil)
		if not leucht and rng:NextNumber() < 0.5 then
			deko(d, "Punkt", V(s * 0.25, 0.1, s * 0.25), CF(x + s * 0.2, y + s + s * 0.33, z - s * 0.15), rgb(255, 255, 255))
		end
	end
	for i = 1, 60 do -- oben am Rand: Voxel-Baeume + grosse Pilze + Leuchtpilze
		local x, z = randPos(b)
		local oben = V(x, RAND, z)
		local r = rng:NextNumber()
		if r < 0.5 then paletteBaum(d, oben, rng:NextNumber(1.1, 1.6), BAUM_PILZWALD)
		elseif r < 0.85 then
			meshDeko(if r < 0.65 then "Pilz_Lila" elseif r < 0.75 then "Pilz_Rot" else "Pilz_Braun", d, oben, rng:NextNumber(2, 3))
		else meshDeko("Pilz_Leucht", d, oben, rng:NextNumber(1.2, 1.6)) end
		if i % 20 == 0 then task.wait() end
	end
	local lm = ordner("Landmarke", f)
	local lx, lz = -(SB + AUSSEN + 32), 1100
	local rp = DEKO and DEKO:FindFirstChild("Riesenpilz")
	if rp then -- Voxel-Riesenpilz (voxel_landmarke.py), x3 skaliert, ~70 Studs hoch, lila Licht unter der Kappe
		local m = rp:Clone()
		m:PivotTo(CFrame.new(lx, RAND, lz) * CFrame.Angles(0, math.rad(30), 0))
		m:ScaleTo(3)
		m.Parent = lm
		local k = m:FindFirstChild("Riesenpilz_Kappe")
		local lp = deko(lm, "Licht", V(1, 1, 1), CF(k.Position - V(0, k.Size.Y / 2 + 4, 0)), rgb(255, 255, 255), nil, { Transparency = 1 })
		local licht = Instance.new("PointLight")
		licht.Color, licht.Range, licht.Brightness = rgb(170, 110, 255), 60, 2
		licht.Parent = lp
	else
		deko(lm, "Stiel", V(12, 60, 12), CF(lx, RAND + 30, lz), rgb(235, 225, 210))
		deko(lm, "Kappe", V(60, 16, 60), CF(lx, RAND + 66, lz), rgb(170, 90, 230))
		deko(lm, "Kappe", V(42, 8, 42), CF(lx, RAND + 78, lz), rgb(185, 110, 240))
		for i = 1, 8 do
			local a = rng:NextNumber(0, math.pi * 2)
			local r = rng:NextNumber(6, 24)
			deko(lm, "Punkt", V(6, 2, 6), CF(lx + math.cos(a) * r, RAND + 75, lz + math.sin(a) * r), rgb(120, 250, 255), Enum.Material.Neon)
		end
		local licht = Instance.new("PointLight")
		licht.Color = rgb(170, 110, 255)
		licht.Range = 60
		licht.Brightness = 2
		licht.Parent = lm.Kappe
	end
	task.wait()
end

-- Sumpf
do
	local b = BIOME[3]
	local f = Tal.Sumpf
	local d = ordner("Deko", f)
	local function schilf(x, y, z)
		for j = 1, 3 do
			local h = rng:NextNumber(3, 6)
			local ox, oz = rng:NextNumber(-1, 1), rng:NextNumber(-1, 1)
			deko(d, "Schilf", V(0.3, h, 0.3), CF(x + ox, y + h / 2, z + oz), rgb(110, 150, 60))
			if j == 1 then deko(d, "Kolben", V(0.6, 1.2, 0.6), CF(x + ox, y + h, z + oz), rgb(110, 70, 40)) end
		end
	end
	task.wait()
	for i = 1, 60 do -- oben am Rand: Voxel-Baeume (Oliv), tote Baeume, Schilf
		local x, z = randPos(b)
		local oben = V(x, RAND, z)
		local r = rng:NextNumber()
		if r < 0.45 then paletteBaum(d, oben, rng:NextNumber(1.1, 1.6), BAUM_SUMPF)
		elseif r < 0.75 then meshDeko("Toter_Baum", d, oben, rng:NextNumber(1.8, 2.6))
		else
			for _ = 1, 3 do meshDeko("Schilf", d, oben + V(rng:NextNumber(-3, 3), 0, rng:NextNumber(-3, 3)), rng:NextNumber(1.3, 1.8)) end
		end
		if i % 20 == 0 then task.wait() end
	end
	local lm = ordner("Landmarke", f)
	local pos = V(SB + AUSSEN + 25, RAND, 2000)
	local riese = DEKO and DEKO:FindFirstChild("Sumpfriese")
	if riese then -- Voxel-Sumpfbaum (voxel_landmarke.py), x3 skaliert, ~60 Studs hoch
		local m = riese:Clone()
		m:PivotTo(CFrame.new(pos) * CFrame.Angles(0, math.rad(200), 0))
		m:ScaleTo(3)
		m.Parent = lm
	end
	for i = 1, if riese then 0 else 6 do
		local seg = deko(lm, "Stamm", V(12 - i, 16, 12 - i), CF(pos + V(0, 8, 0)) * CFrame.Angles(0, 0, math.rad((i % 2 == 0) and 12 or -12)), rgb(80, 70, 55))
		pos = (seg.CFrame * CF(0, 8, 0)).Position
	end
	if not riese then
	deko(lm, "Krone", V(60, 18, 60), CF(pos + V(0, 4, 0)), rgb(85, 115, 65))
	deko(lm, "Krone", V(40, 12, 40), CF(pos + V(0, 16, 0)), rgb(95, 125, 72))
	end
	for i = 1, if riese then 0 else 14 do
		local a = i / 14 * math.pi * 2
		deko(lm, "Moos", V(1.2, 16, 1.2), CF(pos + V(math.cos(a) * 26, -6, math.sin(a) * 26)), rgb(120, 140, 90))
	end
	task.wait()
end

-- ===== Boden der Schlucht-Biome (Vorlage Konzepte/biome-boden.webp) =====
-- Mitte (|x| < 16) bleibt frei (Tiere laufen, Blasen fliegen); Details an den Seiten und am Wandfuss.
-- Wasserflaechen: oben 0.2, nie ueberlappend (kein Flimmern). Vorlagen aus BS_Deko (voxel_biomboden.py, voxel_spawnboden.py, voxeldeko.py).
do
	local function vorlage(name) return DEKO and DEKO:FindFirstChild(name) end
	local function setzeTeil(name, f, cf, skala)
		local v = vorlage(name)
		if not v then return nil end
		local c = v:Clone()
		c.Size = c.Size * (skala or 1)
		c.CFrame = cf * CF(0, c.Size.Y / 2, 0)
		c.Parent = f
		return c
	end
	local WASSER = rgb(80, 175, 235)
	local function wasserRechteck(f, x1, x2, z1, z2, farbe)
		return deko(f, "Wasser", V(x2 - x1, 0.2, z2 - z1), CF((x1 + x2) / 2, 0.1, (z1 + z2) / 2), farbe or WASSER, Enum.Material.Glass, { Transparency = 0.15 })
	end
	local function wasserKreis(f, x, z, r, farbe)
		return deko(f, "Wasser", V(0.2, r * 2, r * 2), CF(x, 0.1, z) * CFrame.Angles(0, 0, math.rad(90)), farbe or WASSER, Enum.Material.Glass, { Shape = Enum.PartType.Cylinder, Transparency = 0.15 })
	end
	local function partikel(f, z1, z2, y, hoehe, cfg)
		for z = z1 + 40, z2 - 40, 80 do
			local p = deko(f, "Partikel", V(SB * 2 - 8, hoehe, 80), CF(0, y, z), rgb(255, 255, 255), nil, { Transparency = 1 })
			local e = Instance.new("ParticleEmitter")
			e.Shape = Enum.ParticleEmitterShape.Box
			e.ShapeInOut = Enum.ParticleEmitterShapeInOut.Outward
			for k, v in cfg do e[k] = v end
			e.Parent = p
		end
	end
	-- Freie Stellen merken (Kreise), damit Teiche/Gruppen sich nicht ueberlappen
	local belegt = {}
	local function frei(x, z, r)
		for _, b in belegt do
			if (b[1] - x) ^ 2 + (b[2] - z) ^ 2 < (b[3] + r) ^ 2 then return false end
		end
		return true
	end
	local function belege(x, z, r) table.insert(belegt, { x, z, r }) end
	local function seitenX(innen, aussen) -- zufaellige x-Position auf einer Seite
		local s = if rng:NextNumber() < 0.5 then -1 else 1
		return s * rng:NextNumber(innen, aussen), s
	end

	-- ---------- Blumenwiese ----------
	do
		local b = BIOME[1]
		local f = ordner("BodenDeko", Tal[b.id])
		-- Bach links: Reihen zu je 4 Studs, seitlich wandernd; jede Reihe ein Rechteck (Reihen beruehren sich nur)
		local bx, w = -38, 5
		local reihen = {}
		for z = 36, b.bis - 12, 4 do
			local alt = bx
			if rng:NextNumber() < 0.35 then bx = math.clamp(bx + (if rng:NextNumber() < 0.5 then -3 else 3), -44, -30) end
			local x1, x2 = math.min(alt, bx) - w / 2, math.max(alt, bx) + w / 2
			wasserRechteck(f, x1, x2, z, z + 4)
			table.insert(reihen, { (x1 + x2) / 2, z + 2, x1, x2 })
			belege((x1 + x2) / 2, z + 2, (x2 - x1) / 2 + 1)
		end
		for i, r in reihen do
			if i % 3 == 0 then -- Ufer: Kiesel / Gras / Blumen
				meshDeko(if rng:NextNumber() < 0.5 then "Kiesel" else "Gras_B", f, V(r[3] - 1.5, 0, r[2]), 0.7)
				meshDeko(if rng:NextNumber() < 0.6 then "Gras_A" else "Blumen", f, V(r[4] + 1.5, 0, r[2]), 0.6)
			end
			if i % 37 == 12 then -- Trittsteine quer
				for k = -1, 1 do setzeTeil("Trittstein", f, CF(r[1] + k * 2.2, 0.05, r[2]) * CFrame.Angles(0, rng:NextNumber(0, 6), 0), 0.8) end
			elseif i % 37 == 30 then -- kleine Holzbruecke quer
				setzeTeil("Bruecke", f, CF(r[1], 0, r[2]) * CFrame.Angles(0, 0, 0), 1)
			end
		end
		task.wait()
		-- Seiten: Blumengruppen, Buesche, Gras, Klee, Steine, Baumstaemme
		-- Wandfuss: grosse Blumenbuesche und kleine Baeume abwechselnd
		for z = b.von + 40, b.bis - 10, 12 do
			local s = if (z // 12) % 2 == 0 then -1 else 1
			local x = s * rng:NextNumber(42, 46)
			if frei(x, z, 3) then
				if rng:NextNumber() < 0.4 then voxelBaum(f, V(x, 0, z), rng:NextNumber(0.6, 0.8)) else meshDeko("Blumenbusch", f, V(x, 0, z), rng:NextNumber(1.6, 2.2)) end
				belege(x, z, 3)
			end
		end
		for z = b.von + 10, b.bis - 8, 6 do
			for _ = 1, 6 do
				local x = seitenX(16, 47)
				x += rng:NextNumber(-2, 2)
				local zz = z + rng:NextNumber(-3, 3)
				if math.abs(x) > 39 and zz > 12 and zz < 32 then continue end -- Becken der Wasserfaelle
				if not frei(x, zz, 1.5) then continue end
				local r = rng:NextNumber()
				if r < 0.22 then
					for _ = 1, rng:NextInteger(4, 7) do meshDeko("Blumen", f, V(x + rng:NextNumber(-3, 3), 0, zz + rng:NextNumber(-3, 3)), rng:NextNumber(0.8, 1.05)) end
				elseif r < 0.34 then meshDeko("Blumenbusch", f, V(x, 0, zz), rng:NextNumber(1.2, 1.7))
				elseif r < 0.57 then meshDeko(if r < 0.47 then "Gras_A" else "Gras_B", f, V(x, 0, zz), rng:NextNumber(0.75, 1))
				elseif r < 0.65 then meshDeko("Klee", f, V(x, 0, zz), 1)
				elseif r < 0.71 then meshDeko("Kiesel", f, V(x, 0, zz), 1)
				elseif r < 0.75 then meshDeko("Stein", f, V(x, 0, zz), rng:NextNumber(1.2, 1.8))
				elseif r < 0.79 and frei(x, zz, 5) then
					setzeTeil("Baumstamm", f, CF(x, -0.2, zz) * CFrame.Angles(0, rng:NextNumber(0, math.pi), 0), rng:NextNumber(1.2, 1.6))
					belege(x, zz, 5)
				end
			end
			-- Mitte nur ganz sparsam
			if rng:NextNumber() < 0.35 then meshDeko(if rng:NextNumber() < 0.5 then "Klee" else "Gras_B", f, V(rng:NextNumber(-15, 15), 0, z), 0.6) end
			if z % 70 < 7 then task.wait() end
		end
	end

	-- ---------- Pilzwald ----------
	do
		local b = BIOME[2]
		local f = ordner("BodenDeko", Tal[b.id])
		-- Wandfuss: Pilzgruppen in unregelmaessigen Abstaenden (1 grosser + 0-2 kleine), je Seite eigener Zufall
		for _, s in { -1, 1 } do
			local z = b.von + rng:NextNumber(5, 30)
			while z < b.bis - 10 do
				local x = s * rng:NextNumber(36, 46)
				if frei(x, z, 4) then
					local r = rng:NextNumber()
					local name = if r < 0.4 then "Pilz_Lila" elseif r < 0.7 then "Pilz_Rot" else "Pilz_Braun"
					meshDeko(name, f, V(x, 0, z), if name == "Pilz_Lila" then rng:NextNumber(1, 1.7) else rng:NextNumber(1.4, 2.4))
					for _ = 1, rng:NextInteger(0, 2) do
						meshDeko(if rng:NextNumber() < 0.5 then "Pilz_Braun" else name, f, V(x + rng:NextNumber(-4, 4), 0, z + rng:NextNumber(-5, 5)), rng:NextNumber(0.5, 0.9))
					end
					if rng:NextNumber() < 0.5 then meshDeko("Farn", f, V(x - s * rng:NextNumber(3, 6), 0, z + rng:NextNumber(-4, 4)), rng:NextNumber(0.8, 1.1)) end
					belege(x, z, 4)
				end
				z += rng:NextNumber(14, 45)
			end
		end
		task.wait()
		-- Pfuetzen mit Seerosen (Kreise, nie ueberlappend)
		for _ = 1, 14 do
			local r = rng:NextNumber(2.5, 4.5)
			local x = seitenX(18 + r, 38 - r)
			local z = rng:NextNumber(b.von + 15, b.bis - 15)
			if frei(x, z, r + 1) then
				wasserKreis(f, x, z, r, rgb(70, 150, 200))
				belege(x, z, r + 1)
				local sr = vorlage("Seerose")
				if sr then
					local c = sr:Clone()
					c.CFrame = CF(x + rng:NextNumber(-r / 2, r / 2), 0.2 + c.Size.Y / 2 - 0.3, z + rng:NextNumber(-r / 2, r / 2)) * CFrame.Angles(0, rng:NextNumber(0, 6), 0)
					c.Parent = f
				end
				for k = 0, 3 do
					local w = k / 4 * math.pi * 2 + rng:NextNumber(0, 1)
					meshDeko(if k % 2 == 0 then "Moosstein" else "Farn", f, V(x + math.cos(w) * (r + 1), 0, z + math.sin(w) * (r + 1)), 0.45)
				end
			end
		end
		-- Seiten: Leuchtpilze (teils mit Licht), Farne, moosige Staemme + Steine, kleine Pilzkreise
		local lichter = 0
		for z = b.von + 10, b.bis - 8, 6 do
			for _ = 1, 4 do
				local x = seitenX(16, 37)
				local zz = z + rng:NextNumber(-3, 3)
				if not frei(x, zz, 1.5) then continue end
				local r = rng:NextNumber()
				if r < 0.2 then
					meshDeko("Pilz_Leucht", f, V(x, 0, zz), rng:NextNumber(0.7, 1))
					if lichter < 40 and rng:NextNumber() < 0.35 then
						lichter += 1
						local l = deko(f, "Leuchten", V(0.5, 0.5, 0.5), CF(x, 1.5, zz), rgb(120, 240, 255), nil, { Transparency = 1 })
						local pl = Instance.new("PointLight")
						pl.Color, pl.Range, pl.Brightness = rgb(110, 230, 255), 10, 1.2
						pl.Parent = l
					end
				elseif r < 0.42 then meshDeko("Farn", f, V(x, 0, zz), rng:NextNumber(0.7, 1))
				elseif r < 0.52 then meshDeko("Moosstein", f, V(x, 0, zz), rng:NextNumber(0.5, 0.9))
				elseif r < 0.58 and frei(x, zz, 6) then
					setzeTeil("Moosstamm", f, CF(x, -0.2, zz) * CFrame.Angles(0, rng:NextNumber(0, math.pi), 0), rng:NextNumber(0.8, 1))
					belege(x, zz, 6)
				elseif r < 0.64 then
					for k = 0, 4 do
						local w = k / 5 * math.pi * 2
						meshDeko(if k % 2 == 0 then "Pilz_Rot" else "Pilz_Braun", f, V(x + math.cos(w) * 2, 0, zz + math.sin(w) * 2), 0.45)
					end
				elseif r < 0.74 then meshDeko("Gras_B", f, V(x, 0, zz), 0.6)
				end
			end
			if rng:NextNumber() < 0.25 then meshDeko("Pilz_Leucht", f, V(rng:NextNumber(-14, 14), 0, z), 0.5) end
			if z % 70 < 7 then task.wait() end
		end
		-- Gluehwuermchen + Sporen in der Luft
		partikel(f, b.von, b.bis, 5, 8, {
			Rate = 5, Lifetime = NumberRange.new(4, 7), Speed = NumberRange.new(0.3, 1), SpreadAngle = Vector2.new(180, 180),
			Size = NumberSequence.new(0.35), LightEmission = 1, Color = ColorSequence.new(rgb(220, 255, 130)),
			Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.2, 0.1), NumberSequenceKeypoint.new(0.8, 0.1), NumberSequenceKeypoint.new(1, 1) }),
		})
	end

	-- ---------- Sumpf ----------
	do
		local b = BIOME[3]
		local f = ordner("BodenDeko", Tal[b.id])
		local SUMPFWASSER = rgb(62, 98, 82)
		-- Tuempel (Kreise, nie ueberlappend) mit Schilf, Seerosen, Froeschen
		local tuempel = {}
		for _ = 1, 160 do
			if #tuempel >= 48 then break end
			local r = rng:NextNumber(4, 8.5)
			local x = seitenX(15 + r * 0.5, 47 - r)
			local z = rng:NextNumber(b.von + 15, b.bis - 15)
			if frei(x, z, r + 2) then
				wasserKreis(f, x, z, r, SUMPFWASSER)
				belege(x, z, r + 2)
				table.insert(tuempel, { x, z, r })
			end
		end
		for i, t in tuempel do
			local x, z, r = t[1], t[2], t[3]
			for k = 0, rng:NextInteger(3, 5) do
				local w = rng:NextNumber(0, math.pi * 2)
				meshDeko(if k % 3 == 0 then "Gras_B" else "Schilf", f, V(x + math.cos(w) * (r + 0.6), 0, z + math.sin(w) * (r + 0.6)), rng:NextNumber(1.2, 1.7))
			end
			for k = 1, rng:NextInteger(1, 3) do
				local name = if k == 1 and i % 3 == 0 then "Frosch" else "Seerose"
				local v = vorlage(name)
				if v then
					local c = v:Clone()
					c.CFrame = CF(x + rng:NextNumber(-r / 2, r / 2), 0.2 + c.Size.Y / 2 - 0.3, z + rng:NextNumber(-r / 2, r / 2)) * CFrame.Angles(0, rng:NextNumber(0, 6), 0)
					c.Parent = f
				end
			end
			if i % 4 == 1 then -- Steg am Tuempel entlang
				local sx = if x < 0 then x + r + 2 else x - r - 2
				if math.abs(sx) > 14 then
					for k = -1, 0 do setzeTeil("Steg", f, CF(sx, 0, z + k * 8 + 4), 1) end
				end
			end
		end
		task.wait()
		-- Wandfuss: tote Baeume einzeln oder zu zweit in unregelmaessigen Abstaenden, dazwischen moosige Steine
		for _, s in { -1, 1 } do
			local z = b.von + rng:NextNumber(5, 40)
			while z < b.bis - 10 do
				for _ = 1, if rng:NextNumber() < 0.3 then 2 else 1 do
					local x, zz = s * rng:NextNumber(38, 46), z + rng:NextNumber(-4, 4)
					if frei(x, zz, 3) then
						setzeTeil("Toter_Baum", f, CF(x, -0.3, zz) * CFrame.Angles(0, rng:NextNumber(0, 6), 0), rng:NextNumber(1.3, 2.2))
						belege(x, zz, 3)
					end
				end
				if rng:NextNumber() < 0.6 then meshDeko("Moosstein", f, V(s * rng:NextNumber(38, 46), 0, z + rng:NextNumber(8, 16)), rng:NextNumber(0.6, 1)) end
				z += rng:NextNumber(22, 60)
			end
		end
		-- Seiten: Gras, Klee, Kiesel, Schilf
		for z = b.von + 10, b.bis - 8, 6 do
			for _ = 1, 4 do
				local x = seitenX(16, 45)
				local zz = z + rng:NextNumber(-3, 3)
				if not frei(x, zz, 1.5) then continue end
				local r = rng:NextNumber()
				if r < 0.28 then meshDeko("Gras_B", f, V(x, 0, zz), rng:NextNumber(0.8, 1))
				elseif r < 0.45 then meshDeko("Schilf", f, V(x, 0, zz), rng:NextNumber(1.1, 1.5))
				elseif r < 0.5 then meshDeko("Farn", f, V(x, 0, zz), rng:NextNumber(0.7, 0.9))
				elseif r < 0.53 then meshDeko("Moosstein", f, V(x, 0, zz), rng:NextNumber(0.5, 0.8))
				elseif r < 0.55 then meshDeko("Kiesel", f, V(x, 0, zz), 0.9)
				elseif r < 0.62 then meshDeko("Klee", f, V(x, 0, zz), 1) end
			end
			if z % 80 < 8 then task.wait() end
		end
		-- leichter Bodennebel
		partikel(f, b.von, b.bis, 1.5, 2, {
			Rate = 3, Lifetime = NumberRange.new(8, 12), Speed = NumberRange.new(0.2, 0.6), SpreadAngle = Vector2.new(180, 10),
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 8), NumberSequenceKeypoint.new(1, 16) }),
			Color = ColorSequence.new(rgb(225, 235, 225)),
			Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.3, 0.82), NumberSequenceKeypoint.new(0.7, 0.82), NumberSequenceKeypoint.new(1, 1) }),
		})
	end
end

-- ===== Biome 4-6: Wuestenoase, Schneegipfel, Kristallhoehle (Konzepte/biom-wueste/-schnee/-kristall.webp) =====
-- Deko aus Bauteilen im Voxel-Stil (noch keine Blender-Meshes). Mitte |x| < 16 bleibt frei.
local NEU_STILE = {}
do
	local function blk(f, name, size, cf, farbe, mat, extra) return deko(f, name, size, cf, farbe, mat, extra) end
	local function dreh() return CFrame.Angles(0, rng:NextNumber(0, math.pi * 2), 0) end

	-- ---------- Bausteine ----------
	local KAKTUS = { rgb(80, 170, 70), rgb(70, 155, 62), rgb(95, 185, 80) }
	local function kaktus(f, pos, s)
		local h = rng:NextNumber(5, 9) * s
		local g = zufall(KAKTUS)
		blk(f, "Kaktus", V(1.8, h, 1.8) * V(s, 1, s), CF(pos + V(0, h / 2, 0)), g)
		for _, sx in { -1, 1 } do
			if rng:NextNumber() < 0.75 then
				local ay = rng:NextNumber(0.35, 0.6) * h
				local al = rng:NextNumber(1.5, 2.5) * s
				blk(f, "Kaktus", V(al, 1.2 * s, 1.2 * s), CF(pos + V(sx * (0.9 * s + al / 2), ay, 0)), g)
				local ah = rng:NextNumber(1.5, 3) * s
				blk(f, "Kaktus", V(1.2 * s, ah, 1.2 * s), CF(pos + V(sx * (0.9 * s + al - 0.6 * s), ay + ah / 2, 0)), g)
			end
		end
		if rng:NextNumber() < 0.45 then blk(f, "Bluete", V(1, 0.6, 1) * s, CF(pos + V(0, h + 0.3 * s, 0)), rgb(255, 90, 160)) end
	end
	local function palme(f, pos, s)
		local teile, p = rng:NextInteger(5, 7), pos
		local neig = V(rng:NextNumber(-0.5, 0.5), 0, rng:NextNumber(-0.5, 0.5))
		for i = 1, teile do
			blk(f, "Stamm", V(1.4, 2, 1.4) * s, CF(p + V(0, 1 * s, 0)), if i % 2 == 0 then rgb(140, 95, 55) else rgb(120, 80, 45))
			p += V(0, 2 * s, 0) + neig * s
		end
		for k = 0, 5 do
			local w = k / 6 * math.pi * 2
			local d = V(math.cos(w), 0, math.sin(w))
			blk(f, "Wedel", V(4.5, 0.5, 1.4) * s, CFrame.lookAt(p + d * 2.4 * s, p + d * 5 * s) * CFrame.Angles(math.rad(-18), math.rad(90), 0), if k % 2 == 0 then rgb(80, 175, 60) else rgb(60, 150, 50))
		end
		blk(f, "Nuss", V(1, 1, 1) * s, CF(p - V(0, 0.6 * s, 0)), rgb(110, 75, 40))
	end
	local function fels(f, pos, s, farben)
		local n = rng:NextInteger(2, 4)
		for i = 1, n do
			local g = V(rng:NextNumber(2, 4), rng:NextNumber(1.2, 2.4), rng:NextNumber(2, 4)) * s
			blk(f, "Fels", g, CF(pos + V(rng:NextNumber(-1.5, 1.5) * s, g.Y / 2 + (i - 1) * 0.8 * s, rng:NextNumber(-1.5, 1.5) * s)) * dreh(), zufall(farben))
		end
	end
	local function knochen(f, pos)
		local c = rgb(240, 232, 215)
		local cf = CF(pos) * dreh()
		blk(f, "Knochen", V(0.6, 0.6, 5), cf * CF(0, 0.3, 0), c)
		for k = -2, 2 do blk(f, "Rippe", V(3.2, 0.4, 0.4), cf * CF(0, 0.5 + (2 - math.abs(k)) * 0.15, k * 0.9) * CFrame.Angles(0, 0, math.rad(k % 2 == 0 and 8 or -8)), c) end
		blk(f, "Schaedel", V(1.4, 1.2, 1.6), cf * CF(0, 0.6, -3.2), c)
	end
	local function tanne(f, pos, s)
		local h = rng:NextNumber(0.9, 1.3) * s
		blk(f, "Stamm", V(1.2, 2.5, 1.2) * h, CF(pos + V(0, 1.25 * h, 0)), rgb(95, 65, 40))
		local y = 2.2 * h
		for i, b in { 7, 5.4, 3.8, 2.2 } do
			local g = b * h
			blk(f, "Nadeln", V(g, 2.2 * h, g), CF(pos + V(0, y + 1.1 * h, 0)) * CFrame.Angles(0, math.rad(i * 20), 0), if i % 2 == 0 then rgb(40, 105, 75) else rgb(30, 90, 65))
			blk(f, "Schnee", V(g * 0.82, 0.6 * h, g * 0.82), CF(pos + V(0, y + 2.4 * h, 0)) * CFrame.Angles(0, math.rad(i * 20), 0), rgb(245, 250, 255))
			y += 2 * h
		end
	end
	local EISFARBEN = { rgb(170, 225, 255), rgb(140, 210, 250), rgb(200, 240, 255) }
	local function eiszacken(f, pos, s)
		for k = 1, rng:NextInteger(3, 5) do
			local h = rng:NextNumber(2, 6) * s
			local g = rng:NextNumber(0.8, 1.6) * s
			blk(f, "Eis", V(g, h, g), CF(pos + V(rng:NextNumber(-1.5, 1.5) * s, h / 2 - 0.3, rng:NextNumber(-1.5, 1.5) * s)) * CFrame.Angles(math.rad(rng:NextNumber(-15, 15)), rng:NextNumber(0, 3), math.rad(rng:NextNumber(-15, 15))),
				zufall(EISFARBEN), Enum.Material.Glass, { Transparency = 0.25 })
		end
	end
	-- Kristalle im Voxel-Stil: Schaft + zwei Verjuengungen + Spitze, eine helle (teils leuchtende) und eine dunkle Kante,
	-- um 45 Grad gedreht (Rauten-Umriss). Satte Farben statt ganz Neon, damit sie nicht weiss ueberstrahlen.
	local KRISTALLE = { rgb(140, 70, 235), rgb(40, 190, 235), rgb(230, 80, 190), rgb(80, 110, 245) }
	local function kristallSpitze(f, basis, h, g, farbe, leucht)
		local hell, dunkel = farbe:Lerp(rgb(255, 255, 255), 0.5), farbe:Lerp(rgb(20, 10, 40), 0.45)
		local cf = basis * CFrame.Angles(0, math.rad(45), 0)
		local glanz = { Reflectance = 0.12 }
		blk(f, "Kristall", V(g, h * 0.6, g), cf * CF(0, h * 0.3, 0), farbe, Enum.Material.SmoothPlastic, glanz)
		blk(f, "Kante", V(g * 0.28, h * 0.56, g * 0.28), cf * CF(-g * 0.37, h * 0.31, -g * 0.37), hell, if leucht then Enum.Material.Neon else Enum.Material.SmoothPlastic)
		blk(f, "Kante", V(g * 0.28, h * 0.56, g * 0.28), cf * CF(g * 0.37, h * 0.31, g * 0.37), dunkel)
		blk(f, "Kristall", V(g * 0.72, h * 0.2, g * 0.72), cf * CF(0, h * 0.7, 0), farbe:Lerp(hell, 0.25), Enum.Material.SmoothPlastic, glanz)
		blk(f, "Kristall", V(g * 0.42, h * 0.14, g * 0.42), cf * CF(0, h * 0.87, 0), hell, Enum.Material.SmoothPlastic, glanz)
		blk(f, "Spitze", V(g * 0.18, h * 0.07, g * 0.18), cf * CF(0, h * 0.975, 0), rgb(255, 255, 255), if leucht then Enum.Material.Neon else Enum.Material.SmoothPlastic)
	end
	-- Gruppe: ein grosser Kristall in der Mitte, kleinere schraeg nach aussen; gross = mehr Kristalle (Wandfuss, Landmarke)
	local function kristalle(f, pos, s, leucht, gross)
		local farbe = zufall(KRISTALLE)
		local akzent = if rng:NextNumber() < 0.35 then zufall(KRISTALLE) else farbe
		kristallSpitze(f, CF(pos - V(0, 0.4 * s, 0)) * CFrame.Angles(math.rad(rng:NextNumber(-6, 6)), rng:NextNumber(0, 6), math.rad(rng:NextNumber(-6, 6))),
			rng:NextNumber(6, 9) * s, rng:NextNumber(1.6, 2.2) * s, farbe, leucht)
		local n = if gross then rng:NextInteger(2, 4) else rng:NextInteger(1, 2)
		local w0 = rng:NextNumber(0, math.pi * 2)
		for k = 1, n do
			local w = w0 + k / n * math.pi * 2 + rng:NextNumber(-0.3, 0.3)
			local d = V(math.cos(w), 0, math.sin(w))
			local neig = math.rad(rng:NextNumber(18, 38))
			local basis = CFrame.lookAt(pos + d * 1.1 * s - V(0, 0.3 * s, 0), pos + d * 3 * s - V(0, 0.3 * s, 0)) * CFrame.Angles(-neig, 0, 0)
			kristallSpitze(f, basis, rng:NextNumber(2.5, 5) * s, rng:NextNumber(0.9, 1.4) * s, if k % 2 == 0 then akzent else farbe, leucht and k == 1)
		end
		for _ = 1, if gross then 3 else 2 do
			local g = V(rng:NextNumber(1.5, 2.8), rng:NextNumber(0.8, 1.4), rng:NextNumber(1.5, 2.8)) * s
			blk(f, "Sockel", g, CF(pos + V(rng:NextNumber(-1.2, 1.2) * s, g.Y / 2 - 0.3, rng:NextNumber(-1.2, 1.2) * s)) * dreh(), zufall({ rgb(60, 54, 88), rgb(72, 64, 104), rgb(50, 45, 75) }))
		end
	end
	local function lichtPunkt(f, pos, farbe, reichweite)
		local l = blk(f, "Leuchten", V(0.5, 0.5, 0.5), CF(pos), rgb(255, 255, 255), nil, { Transparency = 1 })
		local pl = Instance.new("PointLight")
		pl.Color, pl.Range, pl.Brightness = farbe, reichweite or 14, 1.4
		pl.Parent = l
	end
	local function luftPartikel(f, z1, z2, y, hoehe, cfg)
		for z = z1 + 40, z2 - 40, 80 do
			local p = blk(f, "Partikel", V(SB * 2 - 8, hoehe, 80), CF(0, y, z), rgb(255, 255, 255), nil, { Transparency = 1 })
			local e = Instance.new("ParticleEmitter")
			e.Shape = Enum.ParticleEmitterShape.Box
			for k, v in cfg do e[k] = v end
			e.Parent = p
		end
	end
	local function seiteX(innen, aussen)
		local s = if rng:NextNumber() < 0.5 then -1 else 1
		return s * rng:NextNumber(innen, aussen)
	end

	local SANDFELS = { rgb(214, 150, 90), rgb(196, 120, 72), rgb(228, 176, 112) }
	local STEIN = { rgb(150, 150, 160), rgb(130, 132, 145), rgb(165, 168, 178) }
	local HOEHLE = { rgb(70, 62, 100), rgb(58, 52, 85), rgb(82, 74, 115) }

	-- Wand-/Randstile (werden unten bei den Terrassen benutzt)
	NEU_STILE.Wueste = {
		gruen = { rgb(236, 196, 120), rgb(228, 186, 110), rgb(242, 205, 132) }, abstand = 26, blumen = 0, stueck = 32, wand = "rbxassetid://86855674908560",
		deko = function(f, pos)
			local r = rng:NextNumber()
			if r < 0.45 then kaktus(f, pos, rng:NextNumber(0.9, 1.3))
			elseif r < 0.6 then palme(f, pos, rng:NextNumber(0.8, 1.1))
			elseif r < 0.85 then fels(f, pos, 1, SANDFELS) end
		end,
	}
	NEU_STILE.Schnee = {
		gruen = { rgb(245, 248, 252), rgb(235, 241, 248), rgb(250, 252, 255) }, abstand = 24, blumen = 0, stueck = 32, wand = "rbxassetid://117612587348233",
		deko = function(f, pos)
			local r = rng:NextNumber()
			if r < 0.55 then tanne(f, pos, rng:NextNumber(0.9, 1.3))
			elseif r < 0.75 then eiszacken(f, pos, 1)
			elseif r < 0.9 then fels(f, pos, 1, STEIN) end
		end,
	}
	NEU_STILE.Kristall = {
		gruen = { rgb(80, 70, 120), rgb(70, 62, 108), rgb(90, 80, 132) }, abstand = 34, blumen = 0, stueck = 32, wand = "rbxassetid://85024990201464",
		deko = function(f, pos)
			local r = rng:NextNumber()
			if r < 0.6 then kristalle(f, pos, rng:NextNumber(0.7, 1.1), rng:NextNumber() < 0.3)
			elseif r < 0.8 then fels(f, pos, 1, HOEHLE)
			else meshDeko("Pilz_Leucht", f, pos, rng:NextNumber(1, 1.4)) end
		end,
	}

	-- ---------- Wuestenoase ----------
	do
		local b = BIOME[4]
		local f = Tal[b.id]
		local d = ordner("Deko", f)
		local bd = ordner("BodenDeko", f)
		for i = 1, 45 do -- oben am Rand
			local x, z = randPos(b)
			NEU_STILE.Wueste.deko(d, V(x, RAND + 3, z))
			if i % 15 == 0 then task.wait() end
		end
		-- Landmarke: Stufenpyramide am Rand
		local lm = ordner("Landmarke", f)
		local px, pz = SB + AUSSEN + 40, 2950
		for k = 0, 9 do
			local g = 70 - k * 7
			blk(lm, "Pyramide", V(g, 7, g), CF(px, RAND + 3 + 3.5 + k * 7, pz), if k % 2 == 0 then rgb(232, 196, 130) else rgb(220, 182, 115))
		end
		blk(lm, "Spitze", V(4, 4, 4), CF(px, RAND + 3 + 72, pz), rgb(255, 210, 70), Enum.Material.Neon)
		blk(lm, "Eingang", V(8, 10, 0.5), CF(px, RAND + 3 + 5, pz - 35.3), rgb(70, 45, 30))
		-- Boden: Oasen-Teiche mit Palmen, Kakteen, Felsen, Knochen, Duenen
		for _, oz in { 2560, 2900, 3300 } do
			local ox = if oz == 2900 then -30 else 30
			for _, r in { 9, 6 } do
				deko(bd, "Wasser", V(0.2, r * 2, r * 2), CF(ox + (if r == 6 then (if ox < 0 then 6 else -6) else 0), 0.1 + (if r == 6 then 0.05 else 0), oz + (if r == 6 then 9 else 0)) * CFrame.Angles(0, 0, math.rad(90)),
					rgb(70, 200, 225), Enum.Material.Glass, { Shape = Enum.PartType.Cylinder, Transparency = 0.1 })
			end
			for k = 0, 5 do
				local w = k / 6 * math.pi * 2
				local p = V(ox + math.cos(w) * 11, 0, oz + math.sin(w) * 11)
				if math.abs(p.X) > 15 then
					if k % 2 == 0 then palme(bd, p, rng:NextNumber(1, 1.3)) else meshDeko("Gras_B", bd, p, 1.2) end
				end
			end
		end
		for z = b.von + 15, b.bis - 10, 10 do
			for _ = 1, 3 do
				local x = seiteX(17, 46)
				local zz = z + rng:NextNumber(-4, 4)
				local nah = false
				for _, oz in { 2560, 2900, 3300 } do if math.abs(zz - oz) < 22 then nah = true end end
				if nah then continue end
				local r = rng:NextNumber()
				if r < 0.3 then kaktus(bd, V(x, 0, zz), rng:NextNumber(0.6, 1))
				elseif r < 0.45 then fels(bd, V(x, 0, zz), rng:NextNumber(0.6, 1), SANDFELS)
				elseif r < 0.52 then knochen(bd, V(x, 0, zz))
				elseif r < 0.62 then blk(bd, "Duene", V(rng:NextNumber(6, 12), rng:NextNumber(0.8, 1.6), rng:NextNumber(8, 14)), CF(x, 0.3, zz) * dreh(), rgb(235, 190, 115))
				elseif r < 0.7 then meshDeko("Kiesel", bd, V(x, 0, zz), 1) end
			end
			if z % 100 < 10 then task.wait() end
		end
		luftPartikel(bd, b.von, b.bis, 3, 4, { -- Sandwehen
			Rate = 3, Lifetime = NumberRange.new(3, 5), Speed = NumberRange.new(4, 8), SpreadAngle = Vector2.new(20, 5), EmissionDirection = Enum.NormalId.Right,
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 2), NumberSequenceKeypoint.new(1, 5) }), Color = ColorSequence.new(rgb(240, 210, 150)),
			Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.3, 0.75), NumberSequenceKeypoint.new(1, 1) }),
		})
		task.wait()
	end

	-- ---------- Schneegipfel ----------
	do
		local b = BIOME[5]
		local f = Tal[b.id]
		local d = ordner("Deko", f)
		local bd = ordner("BodenDeko", f)
		for i = 1, 55 do
			local x, z = randPos(b)
			NEU_STILE.Schnee.deko(d, V(x, RAND + 3, z))
			if i % 15 == 0 then task.wait() end
		end
		-- Landmarke: Eiskristall-Turm
		local lm = ordner("Landmarke", f)
		local tx, tz = -(SB + AUSSEN + 35), 4300
		blk(lm, "Sockel", V(30, 8, 30), CF(tx, RAND + 3 + 4, tz), rgb(150, 160, 175))
		for k = 0, 6 do
			local g = 14 - k * 1.6
			blk(lm, "Turm", V(g, 12, g), CF(tx, RAND + 3 + 8 + 6 + k * 12, tz) * CFrame.Angles(0, math.rad(k * 12), 0), if k % 2 == 0 then rgb(170, 225, 255) else rgb(140, 205, 250), Enum.Material.Glass, { Transparency = 0.15 })
		end
		blk(lm, "Spitze", V(5, 10, 5), CF(tx, RAND + 3 + 8 + 89, tz) * CFrame.Angles(0, math.rad(45), 0), rgb(200, 245, 255), Enum.Material.Neon)
		for k = 0, 5 do
			local w = k / 6 * math.pi * 2
			blk(lm, "Zacke", V(4, 22, 4), CF(tx + math.cos(w) * 12, RAND + 3 + 16, tz + math.sin(w) * 12) * CFrame.Angles(math.cos(w) * 0.35, 0, -math.sin(w) * 0.35), rgb(170, 225, 255), Enum.Material.Glass, { Transparency = 0.2 })
		end
		lichtPunkt(lm, V(tx, RAND + 60, tz), rgb(150, 220, 255), 60)
		-- Boden: Eisseen, Tannen am Wandfuss, Schneehuegel, Felsen, Eiszacken
		for _ = 1, 12 do
			local r = rng:NextNumber(4, 8)
			local x = seiteX(16 + r, 40 - r)
			local z = rng:NextNumber(b.von + 20, b.bis - 20)
			deko(bd, "Eis", V(0.2, r * 2, r * 2), CF(x, 0.1, z) * CFrame.Angles(0, 0, math.rad(90)), rgb(175, 220, 245), Enum.Material.Ice, { Shape = Enum.PartType.Cylinder })
		end
		for _, s in { -1, 1 } do
			local z = b.von + rng:NextNumber(5, 25)
			while z < b.bis - 10 do
				tanne(bd, V(s * rng:NextNumber(38, 46), 0, z), rng:NextNumber(1, 1.5))
				z += rng:NextNumber(14, 40)
			end
		end
		task.wait()
		for z = b.von + 15, b.bis - 10, 10 do
			for _ = 1, 3 do
				local x = seiteX(17, 36)
				local zz = z + rng:NextNumber(-4, 4)
				local r = rng:NextNumber()
				if r < 0.25 then blk(bd, "Schneehuegel", V(rng:NextNumber(5, 10), rng:NextNumber(1, 2.2), rng:NextNumber(5, 10)), CF(x, 0.4, zz) * dreh(), rgb(245, 248, 252))
				elseif r < 0.4 then fels(bd, V(x, 0, zz), rng:NextNumber(0.6, 1), STEIN)
				elseif r < 0.5 then eiszacken(bd, V(x, 0, zz), rng:NextNumber(0.5, 0.8))
				elseif r < 0.58 then tanne(bd, V(x, 0, zz), rng:NextNumber(0.5, 0.8)) end
			end
			if z % 100 < 10 then task.wait() end
		end
		luftPartikel(bd, b.von, b.bis, 40, 70, { -- Schneefall
			Rate = 25, Lifetime = NumberRange.new(5, 8), Speed = NumberRange.new(4, 7), SpreadAngle = Vector2.new(15, 15), EmissionDirection = Enum.NormalId.Bottom,
			Size = NumberSequence.new(0.35), Color = ColorSequence.new(rgb(255, 255, 255)), Transparency = NumberSequence.new(0.1),
		})
		task.wait()
	end

	-- ---------- Kristallhoehle ----------
	do
		local b = BIOME[6]
		local f = Tal[b.id]
		local d = ordner("Deko", f)
		local bd = ordner("BodenDeko", f)
		for i = 1, 40 do
			local x, z = randPos(b)
			NEU_STILE.Kristall.deko(d, V(x, RAND + 3, z))
			if i % 15 == 0 then task.wait() end
		end
		-- Landmarke: Riesen-Kristall
		local lm = ordner("Landmarke", f)
		local kx, kz = SB + AUSSEN + 30, 5800
		local lmBasis = V(kx, RAND + 3, kz)
		kristallSpitze(lm, CF(lmBasis - V(0, 2, 0)) * CFrame.Angles(math.rad(4), 0.3, 0), 74, 15, rgb(140, 70, 235), true)
		for k, e in { { 0.2, 30, 46, 10, rgb(40, 190, 235) }, { 1.5, 26, 40, 9, rgb(230, 80, 190) }, { 2.7, 34, 52, 11, rgb(40, 190, 235) }, { 4.0, 22, 34, 8, rgb(140, 70, 235) }, { 5.2, 28, 38, 9, rgb(80, 110, 245) } } do
			local d = V(math.cos(e[1]), 0, math.sin(e[1]))
			local basis = CFrame.lookAt(lmBasis + d * 8 - V(0, 1, 0), lmBasis + d * 20 - V(0, 1, 0)) * CFrame.Angles(-math.rad(e[2]), 0, 0)
			kristallSpitze(lm, basis, e[3], e[4], e[5], k % 2 == 1)
		end
		for k = 1, 6 do
			local w = k / 6 * math.pi * 2
			blk(lm, "Sockel", V(14, 6, 14), CF(lmBasis + V(math.cos(w) * 12, 1.5, math.sin(w) * 12)) * dreh(), rgb(60, 54, 88))
		end
		lichtPunkt(lm, V(kx, RAND + 40, kz), rgb(150, 140, 255), 70)
		-- Boden: Kristallgruppen am Wandfuss (teils mit Licht), Felsen, Leuchtpilze
		local lichter = 0
		for _, s in { -1, 1 } do
			local z = b.von + rng:NextNumber(5, 25)
			while z < b.bis - 10 do
				local p = V(s * rng:NextNumber(36, 45), 0, z)
				kristalle(bd, p, rng:NextNumber(1, 1.5), rng:NextNumber() < 0.5, true)
				if lichter < 40 and rng:NextNumber() < 0.5 then
					lichter += 1
					lichtPunkt(bd, p + V(0, 4, 0), zufall(KRISTALLE), 18)
				end
				z += rng:NextNumber(26, 55)
			end
		end
		task.wait()
		for z = b.von + 15, b.bis - 10, 10 do
			for _ = 1, 3 do
				local x = seiteX(17, 34)
				local zz = z + rng:NextNumber(-4, 4)
				local r = rng:NextNumber()
				if r < 0.25 then kristalle(bd, V(x, 0, zz), rng:NextNumber(0.4, 0.7), rng:NextNumber() < 0.3)
				elseif r < 0.4 then fels(bd, V(x, 0, zz), rng:NextNumber(0.6, 1), HOEHLE)
				elseif r < 0.52 then meshDeko("Pilz_Leucht", bd, V(x, 0, zz), rng:NextNumber(0.6, 0.9)) end
			end
			if z % 100 < 10 then task.wait() end
		end
		luftPartikel(bd, b.von, b.bis, 8, 12, { -- schwebende Kristallfunken
			Rate = 6, Lifetime = NumberRange.new(4, 7), Speed = NumberRange.new(0.3, 1), SpreadAngle = Vector2.new(180, 180),
			Size = NumberSequence.new(0.3), LightEmission = 1, Color = ColorSequence.new(rgb(170, 140, 255), rgb(120, 240, 255)),
			Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.2, 0.1), NumberSequenceKeypoint.new(0.8, 0.1), NumberSequenceKeypoint.new(1, 1) }),
		})
		task.wait()
	end
end

-- ===== Schlucht-Waende: Terrassen je Biom =====
do
	local PILZ_KAPPEN = { rgb(225, 45, 45), rgb(160, 80, 220), rgb(70, 140, 235) }
	local stile = {
		Wiese = { gruen = GRUEN, abstand = 20, blumen = 1 },
		Pilzwald = {
			gruen = { rgb(60, 150, 85), rgb(50, 135, 75), rgb(75, 165, 95) }, abstand = 20, blumen = 1,
			deko = function(f, pos) -- Voxel: Baeume (Pilzwald-Gruen), grosse Pilze, Leuchtpilze, Farne
				local r = rng:NextNumber()
				if r < 0.35 then paletteBaum(f, pos, rng:NextNumber(0.9, 1.3), BAUM_PILZWALD)
				elseif r < 0.65 then
					local name = if r < 0.47 then "Pilz_Lila" elseif r < 0.57 then "Pilz_Rot" else "Pilz_Braun"
					meshDeko(name, f, pos, if name == "Pilz_Lila" then rng:NextNumber(1.1, 1.7) else rng:NextNumber(1.5, 2.3))
				elseif r < 0.8 then meshDeko("Pilz_Leucht", f, pos, rng:NextNumber(1, 1.3))
				else meshDeko("Farn", f, pos, rng:NextNumber(1, 1.3)) end
			end,
		},
		Sumpf = {
			gruen = { rgb(115, 145, 70), rgb(100, 130, 62), rgb(125, 155, 80) }, abstand = 22, blumen = 0,
			deko = function(f, pos) -- Voxel: Baeume (Oliv), tote Baeume, Schilf, moosige Steine
				local r = rng:NextNumber()
				if r < 0.4 then paletteBaum(f, pos, rng:NextNumber(0.9, 1.3), BAUM_SUMPF)
				elseif r < 0.65 then meshDeko("Toter_Baum", f, pos, rng:NextNumber(1.4, 2))
				elseif r < 0.85 then
					for _ = 1, 2 do meshDeko("Schilf", f, pos + V(rng:NextNumber(-2, 2), 0, rng:NextNumber(-2, 2)), rng:NextNumber(1.2, 1.6)) end
				else meshDeko("Moosstein", f, pos, rng:NextNumber(0.7, 1.1)) end
			end,
		},
	}
	for _, bm in BIOME do
		local stil = table.clone(stile[bm.id] or NEU_STILE[bm.id])
		stil.ordner = Tal[bm.id]:FindFirstChild("Deko") or ordner("Deko", Tal[bm.id])
		for k = 0, STUFEN - 1 do
			local h = math.floor(RAND * (k + 1) / STUFEN)
			local a, b = k * T, (k + 1) * T
			local z1 = math.max(bm.von, a)
			local z2 = if bm.bis >= ENDE then ENDE + 40 else bm.bis
			terrasse(-SB - b, -SB - a, z1, z2, h, V(1, 0, 0), k < STUFEN - 1, stil) -- links
			terrasse(SB + a, SB + b, z1, z2, h, V(-1, 0, 0), k < STUFEN - 1, stil) -- rechts
			task.wait()
		end
	end
end

local BLASE_TEXTUR = "rbxassetid://93711487994021"
-- ===== Wurfdeck in der Mitte (Holzdeck mit Treppe, Gelaender, gelber Scheibe) =====
local HOLZ, HOLZ_DUNKEL, HOLZ_HELL = rgb(160, 105, 62), rgb(95, 60, 35), rgb(185, 128, 78)
local wurf = Instance.new("Model")
wurf.Name = "Wurfplatz"
local VOXEL_DECK = DEKO and DEKO:FindFirstChild("Wurfdeck")
local unsichtbar = if VOXEL_DECK then { Transparency = 1 } else nil
local platte = P(wurf, "Platte", V(28, 2.6, 24), CF(0, 1.3, -12), HOLZ, Enum.Material.WoodPlanks, unsichtbar)
wurf.PrimaryPart = platte
for i = 0, (if VOXEL_DECK then -1 else 9) do -- Plankenfugen
	deko(wurf, "Fuge", V(28, 0.05, 0.25), CF(0, 2.62, -23 + i * 2.4), HOLZ_DUNKEL)
end
for k = 1, 3 do -- Treppe Richtung Kessel
	P(wurf, "Stufe", V(14, 2.6 * (1 - (k - 1) / 3), 2.2), CF(0, 1.3 * (1 - (k - 1) / 3), -24 - (k - 0.5) * 2.2), HOLZ_HELL, Enum.Material.WoodPlanks, unsichtbar)
end
local function gelaender(a, b)
	local d = b - a
	local n = math.max(1, math.floor(d.Magnitude / 4))
	for k = 0, n do
		P(wurf, "Pfosten", V(1.1, 3.4, 1.1), CF(a + d * (k / n) + V(0, 1.7, 0)), HOLZ_DUNKEL, Enum.Material.Wood, unsichtbar)
	end
	local m = (a + b) / 2
	for _, h in { 1.3, 2.8 } do
		P(wurf, "Latte", V(0.7, 0.6, d.Magnitude), CF(m + V(0, h, 0), m + V(0, h, 0) + d.Unit), HOLZ_DUNKEL, Enum.Material.Wood, unsichtbar)
	end
end
gelaender(V(-13.5, 2.6, -23.5), V(-13.5, 2.6, -0.5))
gelaender(V(13.5, 2.6, -23.5), V(13.5, 2.6, -0.5))
gelaender(V(-13.5, 2.6, -23.5), V(-7.5, 2.6, -23.5))
gelaender(V(7.5, 2.6, -23.5), V(13.5, 2.6, -23.5))
if VOXEL_DECK then
	-- Voxel-Deck aus Blender (Vorlage: Plattform-Mitte am Boden, Treppe Richtung -Z)
	local vd = VOXEL_DECK:Clone()
	for _, t in vd:GetChildren() do t.Parent = wurf end
	vd:Destroy()
	local tmp = Instance.new("Model")
	for _, n in { "Deck_Haupt", "Deck_Ring" } do wurf[n].Parent = tmp end
	tmp.WorldPivot = CFrame.new()
	tmp:PivotTo(CFrame.lookAt(V(0, 0, -12), V(0, 0, -13)))
	for _, t in tmp:GetChildren() do t.Parent = wurf end
	tmp:Destroy()
	-- Laternenlicht auf den vier Ecksaeulen
	for _, x in { -13, 13 } do
		for _, z in { -23, -1 } do
			local lp = deko(wurf, "Laternenlicht", V(0.5, 0.5, 0.5), CF(x, 7.75, z), rgb(255, 220, 120), nil, { Transparency = 1 })
			local pl = Instance.new("PointLight")
			pl.Color = rgb(255, 210, 120)
			pl.Range = 12
			pl.Brightness = 1.2
			pl.Parent = lp
		end
	end
	-- goldener Wurfkreis (Decal) + aufsteigende Blasen; pulsiert im Client (LadenAnimation)
	local kreis = deko(wurf, "Wurfkreis", V(11, 0.05, 11), CF(0, 2.63, -9), rgb(255, 255, 255), nil, { Transparency = 1 })
	local dc = Instance.new("Decal")
	dc.Name = "Kreis"
	dc.Texture = "rbxassetid://75076206160843"
	dc.Face = Enum.NormalId.Top
	dc.Parent = kreis
	local blasen = Instance.new("ParticleEmitter")
	blasen.Name = "Blasen"
	blasen.Texture = BLASE_TEXTUR
	blasen.Rate = 1.5
	blasen.Lifetime = NumberRange.new(2.5, 3.5)
	blasen.Speed = NumberRange.new(1.5, 3)
	blasen.EmissionDirection = Enum.NormalId.Top
	blasen.Acceleration = V(0, 1, 0)
	blasen.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.3), NumberSequenceKeypoint.new(1, 1) })
	blasen.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.2), NumberSequenceKeypoint.new(0.85, 0.3), NumberSequenceKeypoint.new(1, 1) })
	blasen.Parent = kreis
else
deko(wurf, "Scheibe", V(0.3, 10, 10), CF(0, 2.75, -9) * CFrame.Angles(0, 0, math.rad(90)), rgb(255, 210, 55), nil, { Shape = Enum.PartType.Cylinder })
for k = 0, 15 do -- gestrichelter Ring aus orangen Kacheln
	local a = k / 16 * math.pi * 2
	local pos = V(math.cos(a) * 6.6, 2.7, -9 + math.sin(a) * 6.6)
	deko(wurf, "Ringkachel", V(1.8, 0.2, 0.9), CF(pos, pos + V(-math.sin(a), 0, math.cos(a))), rgb(255, 130, 35))
end
-- Blasenring-Gestell vorne am Deck
for k = 0, 15 do
	local a = k / 16 * math.pi * 2
	deko(wurf, "Ring", V(0.9, 0.9, 0.9), CF(math.cos(a) * 3, 9 + math.sin(a) * 3, -1), rgb(255, 255, 255))
end
for _, s in { -1, 1 } do
	deko(wurf, "Stange", V(0.6, 6.4, 0.6), CF(s * 3.2, 5.8, -1), rgb(255, 255, 255))
end
end
-- schwebende Schrift
local hinweis = deko(wurf, "HinweisAnker", V(1, 1, 1), CF(0, 12, -9), rgb(255, 255, 255), nil, { Transparency = 1 })
local hbb = Instance.new("BillboardGui")
hbb.Size = UDim2.fromOffset(420, 80)
hbb.MaxDistance = 160
hbb.LightInfluence = 0
hbb.Parent = hinweis
local ht = Instance.new("TextLabel")
ht.Size = UDim2.fromScale(1, 1)
ht.BackgroundTransparency = 1
ht.Text = "HIER PUSTEN!"
ht.TextScaled = true
ht.Font = Enum.Font.FredokaOne
ht.TextColor3 = rgb(255, 215, 50)
local hst = Instance.new("UIStroke")
hst.Thickness = 4
hst.Color = rgb(120, 60, 20)
hst.Parent = ht
ht.Parent = hbb
wurf.Parent = Map

-- ===== Zwei kleine Wasserfaelle am Schlucht-Eingang (Textur rutscht im Client nach unten) =====
for _, sx in { -1, 1 } do
	local x = sx * (SB - 0.3)
	local fall = deko(Gelaende, "Wasserfall", V(0.4, 27, 8), CF(x, 13.5, 22), rgb(90, 190, 245), Enum.Material.SmoothPlastic, { Transparency = 0.05 })
	local t = Instance.new("Texture")
	t.Name = "Wasser"
	t.Texture = "rbxassetid://132648263590060"
	t.Face = if sx < 0 then Enum.NormalId.Right else Enum.NormalId.Left
	t.StudsPerTileU, t.StudsPerTileV = 8, 16
	t.Parent = fall
	local becken = deko(Gelaende, "Becken", V(7, 0.4, 12), CF(sx * (SB - 3.5), 0.2, 22), rgb(80, 175, 235), Enum.Material.Glass, { Transparency = 0.2 })
	local gischt = Instance.new("ParticleEmitter")
	gischt.Name = "Gischt"
	gischt.Rate = 14
	gischt.Lifetime = NumberRange.new(0.6, 1.1)
	gischt.Speed = NumberRange.new(3, 6)
	gischt.SpreadAngle = Vector2.new(50, 50)
	gischt.EmissionDirection = Enum.NormalId.Top
	gischt.Acceleration = V(0, -14, 0)
	gischt.Color = ColorSequence.new(rgb(235, 248, 255))
	gischt.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.6), NumberSequenceKeypoint.new(1, 1.4) })
	gischt.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.2), NumberSequenceKeypoint.new(1, 1) })
	gischt.Parent = becken
end

-- ===== Orange Kachelwege =====
local Wege = ordner("Wege")
local OR1, OR2, ORRAND = rgb(255, 150, 40), rgb(255, 185, 70), rgb(225, 110, 30)
local function kachelWeg(x1, x2, z1, z2, kachel)
	local nx, nz = math.floor((x2 - x1) / kachel), math.floor((z2 - z1) / kachel)
	for ix = 0, nx - 1 do
		for iz = 0, nz - 1 do
			noppen(P(Wege, "Kachel", V(kachel, 0.3, kachel), CF(x1 + (ix + 0.5) * kachel, 0.15, z1 + (iz + 0.5) * kachel), if (ix + iz) % 2 == 0 then OR1 else OR2))
		end
	end
end
-- ===== Wege + Plaetze (Vorlage Konzepte/spawn-gesamt.webp) =====
-- Gedaempftes Beige-Pflaster ueberall (Texturen/boden_spawn.py), dunklere Bordsteine.
-- Hoehen: Wege oben 0.3, Plaetze oben 0.4 (Stufe von 0.1 -> keine gleich hohen Ueberlappungen = kein Flimmern).
local BEIGE_PFLASTER = "rbxassetid://82459603743534"
local BORD_GRAU = "rbxassetid://100189355436037"
local WEG_FARBE = rgb(190, 172, 140)
local function texturiere(teil, id, kachel, flaechen)
	for _, f in flaechen do
		local t = Instance.new("Texture")
		t.Texture = id
		t.Face = f
		t.StudsPerTileU, t.StudsPerTileV = kachel, kachel
		t.Parent = teil
	end
	return teil
end
local ALLE_SEITEN = { Enum.NormalId.Top, Enum.NormalId.Left, Enum.NormalId.Right, Enum.NormalId.Front, Enum.NormalId.Back }
local function wegStueck(name, x1, x2, z1, z2)
	return texturiere(P(Wege, name, V(x2 - x1, 0.3, z2 - z1), CF((x1 + x2) / 2, 0.15, (z1 + z2) / 2), WEG_FARBE), BEIGE_PFLASTER, 8, { Enum.NormalId.Top })
end
local function rundPlatz(name, x, z, r)
	local pl = P(Wege, name, V(0.4, r * 2, r * 2), CF(x, 0.2, z) * CFrame.Angles(0, 0, math.rad(90)), WEG_FARBE, nil, { Shape = Enum.PartType.Cylinder })
	return texturiere(pl, BEIGE_PFLASTER, 8, { Enum.NormalId.Right })
end
local function bordstein(x, z1, z2)
	if z2 - z1 < 0.5 then return end
	texturiere(P(Wege, "Bordstein", V(1.5, 0.7, z2 - z1), CF(x, 0.35, (z1 + z2) / 2), rgb(160, 154, 142)), BORD_GRAU, 4, ALLE_SEITEN)
end
-- Plaetze um die Laeden (statt der Neon-Ringe) und Seitenwege vom Hauptweg (Seite -1 = links, 1 = rechts)
local PLAETZE = { { -32, -40, 16 }, { 32, -56, 14 }, { -34, -78, 16 }, { 20, -86, 11 } }
local SEITENWEGE = { { -1, -43.5, -36.5, -16.5 }, { 1, -42, -32, 124 }, { -1, -81.5, -74.5, -18.5 }, { 1, -89.5, -82.5, 9.5 } } -- rechts oben: breiter Weg Index -> Trainingsplatz
local TRAINING = { 54, 120, -64, -42 } -- hinter dem Trainingsweg, Pedale zum Weg -- Trainingsplatz (x1, x2, z1, z2), Maschinen siehe Trainingsplatz-Abschnitt
for i, pl in PLAETZE do rundPlatz("Platz" .. i, pl[1], pl[2], pl[3]) end
for _, sw in SEITENWEGE do
	wegStueck("Seitenweg", math.min(sw[1] * 6, sw[4]), math.max(sw[1] * 6, sw[4]), sw[2], sw[3])
end
texturiere(P(Wege, "Trainingsplatz", V(TRAINING[2] - TRAINING[1], 0.4, TRAINING[4] - TRAINING[3]), CF((TRAINING[1] + TRAINING[2]) / 2, 0.2, (TRAINING[3] + TRAINING[4]) / 2), WEG_FARBE), BEIGE_PFLASTER, 8, { Enum.NormalId.Top })
local function inSeitenweg(seite, z, rand)
	for _, sw in SEITENWEGE do
		if sw[1] == seite and z > sw[2] - rand and z < sw[3] + rand then return true end
	end
	return false
end
-- Hauptweg zum Deck (endet am Querplatz bei z -98), Bordsteine mit Luecken an den Seitenwegen
wegStueck("Hauptweg", -6, 6, -98, -28)
for _, sx in { -1, 1 } do
	local z = -98
	for _, sw in SEITENWEGE do
		if sw[1] == sx then
			bordstein(sx * 6.75, z, sw[2])
			z = sw[3]
		end
	end
	bordstein(sx * 6.75, z, -28)
end
-- Querplatz vor den Gehegen: breit (z -114..-98), Bordstein zur Spawn-Seite (Luecke am Hauptweg)
if DEKO and DEKO:FindFirstChild("Torbogen") then
	wegStueck("Querweg", -140, 140, -114, -98)
	for _, sx in { -1, 1 } do
		texturiere(P(Wege, "Bordstein", V(133, 0.7, 1.5), CF(sx * 73.5, 0.35, -97.25), rgb(160, 154, 142)), BORD_GRAU, 4, ALLE_SEITEN)
	end
else
	kachelWeg(-140, 140, -110, -100, 5)
	P(Wege, "RandQuer", V(280, 0.35, 1), CF(0, 0.17, -99.5), ORRAND)
end

-- ===== Grundstuecke hinten im Kessel =====
local Grund = ordner("Grundstuecke")
local XS = { -108, -36, 36, 108 }
for i, cx in XS do
	local g = Instance.new("Model")
	g.Name = "Grundstueck" .. i
	g:SetAttribute("Nummer", i)
	g:SetAttribute("Besitzer", 0)
	local c = CF(cx, 0, -150) -- Mitte, +Z Richtung Schlucht
	local function L(x, y, z) return c * CF(x, y, z) end
	P(g, "Boden", V(66, 1, 80), L(0, 0.05, 0), rgb(130, 225, 85), nil, { Transparency = 1, CanCollide = false, CanQuery = false }) -- nur Bezugspunkt
	-- Gehege in Startgroesse schon in der Map (im Editor sichtbar); Masse aus Daten.lua, der Server baut es je Ausbaustufe neu.
	-- Kein Trainingsplatz mehr auf dem Grundstueck (zieht spaeter zum Tier-Index).
	do
		local x1, x2, zh, zv = DATEN.gehegeRahmen(cx, -150, DATEN.START_PLAETZE)
		local fl = P(g, "GehegeFlaeche", V(x2 - x1, 0.4, zv - zh), CF((x1 + x2) / 2, 0.7, (zh + zv) / 2), rgb(100, 175, 68))
		local wt = Instance.new("Texture") -- gleiche Wiese wie im Kessel, etwas dunkler (Gehege hebt sich ab)
		wt.Texture, wt.Face, wt.StudsPerTileU, wt.StudsPerTileV, wt.Color3 = WIESE_SPAWN, Enum.NormalId.Top, 24, 24, Color3.fromRGB(225, 235, 215)
		wt.Parent = fl
		DATEN.zaunBauen(ordner("Zaun", g), cx, -150, DATEN.START_PLAETZE, DEKO)
	end
	local tor = DEKO and DEKO:FindFirstChild("Torbogen")
	if tor then
		-- Torbogen am Eingang (Vorlage: Konzepte/weg-gehege.webp), Name des Besitzers auf dem Schild
		local pos = V(cx + 8, 0, -111)
		local t = tor:Clone()
		t.Size = t.Size * 1.4
		t.CFrame = CFrame.lookAt(pos, pos + V(0, 0, 1)) * CF(0, t.Size.Y / 2, 0)
		t.Parent = g
		for _, px in { -7, 7 } do
			P(g, "TorPfosten", V(1.6, 13, 1.6), CF(pos + V(px, 6.5, 0)), rgb(255, 255, 255), nil, { Transparency = 1 })
		end
		local sp = pos + V(0, 11.55, 2.5)
		local ns = P(g, "NamensSchild", V(9.6, 2.1, 0.1), CFrame.lookAt(sp, sp + V(0, 0, 1)), HOLZ, nil, { Transparency = 1 })
		ns.CanCollide = false
	else
		-- grosses Holz-Namensschild vorne
		for _, s in { -1, 1 } do
			deko(g, "SchildPfosten", V(1, 7, 1), L(12 + s * 6, 3.5, 37), HOLZ_DUNKEL, Enum.Material.Wood)
		end
		local ns = P(g, "NamensSchild", V(15, 5, 0.8), CFrame.lookAt(L(12, 6.5, 37).Position, L(12, 6.5, 37).Position + V(0, 0, 1)) * CFrame.Angles(0, 0, math.rad(-4)), HOLZ, Enum.Material.WoodPlanks)
		ns.CanCollide = false
	end
	deko(g, "SchildAnker", V(1, 1, 1), CF(cx + 8, 20, -128), rgb(255, 255, 255), nil, { Transparency = 1 }) -- Anzeige ueber dem Gehege
	g.Parent = Grund
	task.wait()
end

-- Deko am Querweg: Laternen, Baenke, Troege, Wegweiser an der Kreuzung
if DEKO and DEKO:FindFirstChild("Torbogen") then
	local d = ordner("QuerwegDeko", Wege)
	local function setze(name, pos, blick, skala)
		local v = DEKO:FindFirstChild(name)
		if not v then return end
		local t = v:Clone()
		t.Size = t.Size * (skala or 1)
		t.CFrame = CFrame.lookAt(pos, pos + blick) * CF(0, t.Size.Y / 2, 0)
		t.CanCollide = name ~= "Wegweiser"
		t.Parent = d
		return t
	end
	for _, x in { -124, -90, -56, -20, 20, 56, 90, 124 } do
		local l = setze("Laterne", V(x, 0, -95.5), V(0, 0, -1))
		if l then
			local lp = deko(d, "Lampe", V(0.5, 0.5, 0.5), CF(x, 6.25, -95.5), rgb(255, 220, 110), nil, { Transparency = 1 })
			local pl = Instance.new("PointLight")
			pl.Color, pl.Range, pl.Brightness = rgb(255, 210, 120), 14, 1
			pl.Parent = lp
		end
	end
	for _, x in { -38, 38, -106, 106 } do setze("Bank", V(x, 0, -94.8), V(0, 0, -1), 1.3) end
	for _, x in { -72, 72 } do setze("Trog", V(x, 0, -94.8), V(0, 0, -1), 1.3) end
	for _, x in { -46, -30, 30, 46, -98, 98, -114, 114 } do meshDeko("Blumenbusch", d, V(x, 0, -94.2), 1.1) end
	setze("Wegweiser", V(0, 0, -113.5), V(0, 0, 1), 1.4)
end

-- ===== Ladenstrasse am Hauptweg =====
local Hub = ordner("Hub")
local function stand(name, pos, blick, markise, schild, schildFarbe)
	local m = Instance.new("Model")
	m.Name = name
	local cf = CFrame.lookAt(pos, pos + blick)
	local theke = P(m, "Theke", V(12, 3.5, 4), cf * CF(0, 1.75, 0), rgb(250, 248, 240))
	P(m, "ThekeRand", V(12.4, 0.5, 4.4), cf * CF(0, 3.6, 0), schildFarbe)
	P(m, "Rueckwand", V(12, 9, 0.8), cf * CF(0, 4.5, 4.5), rgb(240, 235, 225))
	for _, s in { -1, 1 } do
		P(m, "Pfosten", V(0.9, 11, 0.9), cf * CF(s * 5.8, 5.5, -1.6), rgb(255, 255, 255))
	end
	for k = 0, 5 do
		deko(m, "Markise", V(2.05, 0.5, 7), cf * CF(-5.1 + k * 2.05, 10.4, 0.6) * CFrame.Angles(math.rad(-14), 0, 0), if k % 2 == 0 then markise else rgb(255, 255, 255))
	end
	local sc = deko(m, "Schild", V(13, 3.6, 0.6), cf * CF(0, 13.4, 0.8), schildFarbe)
	schildText(sc, schild, rgb(255, 255, 255), Enum.NormalId.Front)
	m.PrimaryPart = theke
	m:ScaleTo(1.4)
	m:PivotTo(m:GetPivot() + V(0, 0.7, 0)) -- nach dem Skalieren wieder auf den Boden
	m.Parent = Hub
	return m
end
-- Voxel-Seifenladen aus Blender (ServerStorage.BS_Deko.Seifenladen, Vorlage am Ursprung, Vorderseite -Z, Boden y=0).
-- Quelle: Blender/_Skripte/voxelladen_seife.py; Animation (Pumpe, drehende Seife, Blasen) macht LadenAnimation.client.lua.
local function seifenladenVoxel(pos, blick)
	local vorlage = DEKO and DEKO:FindFirstChild("Seifenladen")
	if not vorlage then return nil end
	local m = vorlage:Clone()
	-- unsichtbare Theke (ProximityPrompt vom Server) + Kollision fuer den Hauskoerper
	P(m, "Theke", V(8, 4.5, 2.5), CF(-2.5, 2.25, -3.25), rgb(255, 255, 255), nil, { Transparency = 1 })
	P(m, "Kollision", V(16, 14, 7), CF(0, 7, 1.75), rgb(255, 255, 255), nil, { Transparency = 1, CanQuery = false })
	-- Schrift auf dem Holzschild
	local st = deko(m, "SchildText", V(7.6, 3.6, 0.1), CF(-2.75, 12, -5.06), rgb(255, 255, 255), nil, { Transparency = 1 })
	schildText(st, "SEIFEN", rgb(255, 255, 255), Enum.NormalId.Front)
	st.SurfaceGui.PixelsPerStud = 30
	-- Lichter in den Laternen
	for _, l in { V(2, 7, -5), V(-7.5, 7, -5), V(9, 8, -2.5), V(-8.5, 8, -2.5) } do
		local lp = deko(m, "Laternenlicht", V(0.5, 0.5, 0.5), CF(l), rgb(255, 220, 120), nil, { Transparency = 1 })
		local pl = Instance.new("PointLight")
		pl.Color = rgb(255, 210, 120)
		pl.Range = 12
		pl.Brightness = 1.2
		pl.Parent = lp
	end
	-- Duese der Pumpe (Blasen) und Schornstein (Rauch)
	local duese = Instance.new("Attachment")
	duese.Name = "Duese"
	duese.Parent = m.Laden_Pumpe
	duese.WorldPosition = V(-6.4, 24.25, 2.25)
	local blasen = Instance.new("ParticleEmitter")
	blasen.Name = "Blasen"
	blasen.Texture = BLASE_TEXTUR
	blasen.Rate = 2
	blasen.Lifetime = NumberRange.new(2.5, 4)
	blasen.Speed = NumberRange.new(3, 6)
	blasen.SpreadAngle = Vector2.new(25, 25)
	blasen.EmissionDirection = Enum.NormalId.Left
	blasen.Acceleration = V(0, 2.5, 0)
	blasen.Drag = 1
	blasen.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.6), NumberSequenceKeypoint.new(0.2, 1.4, 0.6), NumberSequenceKeypoint.new(1, 1.8, 0.8) })
	blasen.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(0.85, 0.15), NumberSequenceKeypoint.new(1, 1) })
	blasen.RotSpeed = NumberRange.new(-30, 30)
	blasen.LightEmission = 0.2
	blasen.Parent = duese
	local kamin = Instance.new("Attachment")
	kamin.Name = "Kamin"
	kamin.Parent = m.Laden_Haus
	kamin.WorldPosition = V(5.75, 20, 3.5)
	local rauch = Instance.new("ParticleEmitter")
	rauch.Name = "Rauch"
	rauch.Rate = 3
	rauch.Lifetime = NumberRange.new(2, 3)
	rauch.Speed = NumberRange.new(2, 3)
	rauch.SpreadAngle = Vector2.new(10, 10)
	rauch.EmissionDirection = Enum.NormalId.Top
	rauch.Color = ColorSequence.new(rgb(245, 245, 250))
	rauch.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.8), NumberSequenceKeypoint.new(1, 2.5) })
	rauch.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.3), NumberSequenceKeypoint.new(1, 1) })
	rauch.Parent = kamin
	m.WorldPivot = CFrame.new()
	m:ScaleTo(1.3)
	m:PivotTo(CFrame.lookAt(pos, pos + blick))
	m.Name = "Seifenladen"
	m.Parent = Hub
	return m
end
local laden = seifenladenVoxel(V(-32, 0, -40), V(1, 0, -0.25))
if not laden then
	laden = stand("Seifenladen", V(-24, 0, -62), V(1, 0, -0.6), rgb(70, 160, 255), "SEIFENLADEN", rgb(70, 160, 255))
	for k = -2, 2 do
		deko(laden, "Seife", V(1.6, 1, 1.2), laden.Theke.CFrame * CF(k * 2.2, 2.3, 0), ({ rgb(235, 245, 255), rgb(255, 200, 70), rgb(110, 240, 190), rgb(255, 150, 200), rgb(190, 140, 255) })[k + 3])
	end
end
-- Gemeinsame Ausstattung der Voxel-Laeden (Vorlage am Ursprung, Front -Z, Boden y=0)
-- cfg: theke {pos,size}, kollision {pos,size}, schild {pos,size,text}, lichter {...}, ring {mitte, farbe}
local function ladenVoxel(vorlagenName, modellName, pos, blick, cfg)
	local vorlage = DEKO and DEKO:FindFirstChild(vorlagenName)
	if not vorlage then return nil end
	local m = vorlage:Clone()
	P(m, "Theke", cfg.theke[2], CF(cfg.theke[1]), rgb(255, 255, 255), nil, { Transparency = 1 })
	P(m, "Kollision", cfg.kollision[2], CF(cfg.kollision[1]), rgb(255, 255, 255), nil, { Transparency = 1, CanQuery = false })
	local st = deko(m, "SchildText", cfg.schild[2], CF(cfg.schild[1]), rgb(255, 255, 255), nil, { Transparency = 1 })
	schildText(st, cfg.schild[3], rgb(255, 255, 255), Enum.NormalId.Front)
	st.SurfaceGui.PixelsPerStud = 30
	for _, l in cfg.lichter do
		local lp = deko(m, "Laternenlicht", V(0.5, 0.5, 0.5), CF(l), rgb(255, 220, 120), nil, { Transparency = 1 })
		local pl = Instance.new("PointLight")
		pl.Color = rgb(255, 210, 120)
		pl.Range = 12
		pl.Brightness = 1.2
		pl.Parent = lp
	end
	if cfg.extra then cfg.extra(m) end
	m.WorldPivot = CFrame.new()
	m:ScaleTo(1.3)
	m:PivotTo(CFrame.lookAt(pos, pos + blick))
	m.Name = modellName
	m.Parent = Hub
	return m
end

-- Tier-Index (Sternwarte): Teleskop dreht sich, darueber kreist ein Karussell aus Blasen mit Tieren
local indexLaden = ladenVoxel("IndexLaden", "IndexStand", V(32, 0, -57), V(0, 0, 1), {
	theke = { V(1.75, 2.5, -2.75), V(5, 5, 1.5) },
	kollision = { V(-1, 5.5, 1.75), V(14, 11, 7) },
	schild = { V(-1, 13.25, -3.8), V(9.6, 2.4, 0.1), "TIER-INDEX" },
	lichter = { V(6.25, 8.5, -3), V(-8.25, 8.5, -3) },
	ring = { V(-1, 0, 0), rgb(190, 150, 255) },
	extra = function(m)
		deko(m, "TeleskopAchse", V(0.4, 0.4, 0.4), CF(-1, 18, 2.75), rgb(255, 255, 255), nil, { Transparency = 1 })
		local kar = Instance.new("Model")
		kar.Name = "Karussell"
		deko(kar, "Mitte", V(0.4, 0.4, 0.4), CF(-1, 22.5, 2.75), rgb(255, 255, 255), nil, { Transparency = 1 })
		local ok, TM = pcall(require, game:GetService("ReplicatedStorage"):WaitForChild("TierModelle"))
		local tiere = { "Wiesenhase", "Bluetenhirsch", "Seerosenfrosch", "Glimmereule", "Pusteblumenfuchs" }
		for i, art in tiere do
			local b = Instance.new("Model")
			b.Name = "Blase" .. i
			local kugel = deko(b, "Kugel", V(4.2, 4.2, 4.2), CF(0, 0, 0), rgb(200, 235, 255), Enum.Material.ForceField, { Shape = Enum.PartType.Ball })
			kugel.CastShadow = false
			local tier = ok and TM.bauen(art, 1)
			if tier then
				for _, d in tier:GetDescendants() do
					if d:IsA("BasePart") then d.Anchored = true d.CanCollide = false d.CanQuery = false d.CanTouch = false end
				end
				local _, gr = tier:GetBoundingBox()
				tier:ScaleTo(tier:GetScale() * 2.4 / math.max(gr.X, gr.Y, gr.Z))
				local bcf, bgr = tier:GetBoundingBox()
				tier:PivotTo(tier:GetPivot() + (V(0, 0, 0) - bcf.Position))
				tier.Parent = b
			end
			b.PrimaryPart = kugel
			b:PivotTo(CF(-1 + math.cos(i / 5 * math.pi * 2) * 8, 22.5, 2.75 + math.sin(i / 5 * math.pi * 2) * 8))
			b.Parent = kar
		end
		kar.Parent = m
	end,
})
if not indexLaden then
	stand("IndexStand", V(24, 0, -62), V(-1, 0, -0.6), rgb(150, 100, 230), "TIER-INDEX", rgb(150, 100, 230))
end

-- Verkaufen (Marktstand): Waage kippt, Glocke schwingt, Muenzen springen aus der Truhe
local verkaufLaden = ladenVoxel("VerkaufLaden", "VerkaufStand", V(-34, 0, -78), V(1, 0, 0.1), {
	theke = { V(-0.25, 2.5, -3), V(12, 5, 2) },
	kollision = { V(-0.25, 5, 2.5), V(14, 10, 5) },
	schild = { V(-0.25, 11.75, -3.05), V(8.6, 2.4, 0.1), "VERKAUFEN" },
	lichter = { V(7, 7, -4.75), V(-7.5, 7, -4.75) },
	ring = { V(-0.25, 0, -0.5), rgb(255, 190, 70) },
	extra = function(m)
		deko(m, "BalkenAchse", V(0.4, 0.4, 0.4), CF(-0.25, 16.75, 2.5), rgb(255, 255, 255), nil, { Transparency = 1 })
		deko(m, "GlockenAchse", V(0.4, 0.4, 0.4), CF(-0.25, 7.5, -2.75), rgb(255, 255, 255), nil, { Transparency = 1 })
		local blase = deko(m, "WaagenBlase", V(3.2, 3.2, 3.2), CF(5.5, 14.4 + 1.6, 2.75), rgb(200, 235, 255), Enum.Material.ForceField, { Shape = Enum.PartType.Ball })
		blase.CastShadow = false
		local quelle = deko(m, "MuenzQuelle", V(0.4, 0.4, 0.4), CF(-8.5, 4, -3.25), rgb(255, 255, 255), nil, { Transparency = 1 })
		local pe = Instance.new("ParticleEmitter")
		pe.Name = "Muenzen"
		pe.Texture = "rbxassetid://113748923402409"
		pe.Rate = 0
		pe.Lifetime = NumberRange.new(1.2, 1.6)
		pe.Speed = NumberRange.new(9, 13)
		pe.SpreadAngle = Vector2.new(25, 25)
		pe.EmissionDirection = Enum.NormalId.Top
		pe.Acceleration = V(0, -22, 0)
		pe.Size = NumberSequence.new(0.9)
		pe.RotSpeed = NumberRange.new(-200, 200)
		pe.Rotation = NumberRange.new(0, 360)
		pe.LightEmission = 0.3
		pe.Parent = quelle
	end,
})
if not verkaufLaden then
	stand("VerkaufStand", V(-24, 0, -88), V(1, 0, -0.6), rgb(235, 60, 60), "VERKAUFEN", rgb(235, 60, 60))
end
-- Bestenliste: Voxel-Tafel mit Dach, Medaillen, Laternen, Truhe + schwebender Krone (Vorlage BS_Deko.Bestenliste)
-- Die Namen schreibt der Server in die SurfaceGui der unsichtbaren "Tafel".
local function bestenlisteVoxel()
	local vorlage = DEKO and DEKO:FindFirstChild("Bestenliste")
	local kroneV = DEKO and DEKO:FindFirstChild("Krone")
	if not (vorlage and kroneV) then return false end
	local m = vorlage:Clone()
	m.Name = "Bestenliste"
	local tafel = P(m, "Tafel", V(7.6, 8.4, 0.1), CF(-1.1, 7.5, -1.06), rgb(40, 60, 45), nil, { Transparency = 1, CanCollide = false })
	P(m, "Kollision", V(15, 13, 3), CF(0, 6.5, 0), rgb(255, 255, 255), nil, { Transparency = 1, CanQuery = false })
	local k = kroneV:Clone()
	k.Name = "Krone"
	k.CFrame = CF(0, 18, 0)
	k.Parent = m
	local glitzer = Instance.new("ParticleEmitter")
	glitzer.Name = "Glitzer"
	glitzer.Rate = 6
	glitzer.Lifetime = NumberRange.new(0.8, 1.4)
	glitzer.Speed = NumberRange.new(1, 3)
	glitzer.SpreadAngle = Vector2.new(180, 180)
	glitzer.Color = ColorSequence.new(rgb(255, 230, 120))
	glitzer.LightEmission = 1
	glitzer.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5), NumberSequenceKeypoint.new(1, 0) })
	glitzer.Parent = k
	for _, x in { -9.25, 9.25 } do
		local lp = deko(m, "Laternenlicht", V(0.5, 0.5, 0.5), CF(x, 9.25, 0.25), rgb(255, 220, 120), nil, { Transparency = 1 })
		local pl = Instance.new("PointLight")
		pl.Color = rgb(255, 210, 120)
		pl.Range = 10
		pl.Brightness = 1
		pl.Parent = lp
	end
	m.WorldPivot = CFrame.new()
	m:PivotTo(CFrame.lookAt(V(21, 0, -86), V(20, 0, -86))) -- erst drehen/setzen, dann PrimaryPart (sonst zaehlt dessen Mitte als Drehpunkt)
	m.PrimaryPart = tafel
	m.Parent = Hub
	return true
end
if not bestenlisteVoxel() then
do
	local m = Instance.new("Model")
	m.Name = "Bestenliste"
	local cf = CFrame.lookAt(V(21, 0, -86), V(20, 0, -86))
	for _, s in { -1, 1 } do
		P(m, "Pfosten", V(1, 13, 1), cf * CF(s * 6.5, 6.5, 0), HOLZ_DUNKEL, Enum.Material.Wood)
	end
	P(m, "Rahmen", V(13.5, 10, 0.8), cf * CF(0, 7.5, 0.1), HOLZ, Enum.Material.Wood)
	local tafel = P(m, "Tafel", V(12, 8.6, 0.3), cf * CF(0, 7.5, -0.4), rgb(40, 60, 45))
	for k = -1, 1 do
		deko(m, "Krone", V(1.6, if k == 0 then 3 else 2.2, 1), cf * CF(k * 1.8, 13.6 + (if k == 0 then 0.4 else 0), 0), rgb(255, 205, 40), Enum.Material.Neon)
	end
	deko(m, "KroneBasis", V(6, 1, 1.2), cf * CF(0, 12.6, 0), rgb(255, 190, 30))
	m.PrimaryPart = tafel
	m.Parent = Hub
end
end
-- Holz-Laternen am Weg
for z = -96, -36, 15 do
	for _, s in { -1, 1 } do
		if inSeitenweg(s, z, 1.5) then continue end
		local vl = DEKO and DEKO:FindFirstChild("Laterne")
		local lampe
		if vl then
			local l = vl:Clone()
			l.CFrame = CF(s * 9, l.Size.Y / 2, z)
			l.CanCollide = true
			l.Parent = Hub
			lampe = deko(Hub, "Lampe", V(0.5, 0.5, 0.5), CF(s * 9, 6.25, z), rgb(255, 220, 110), nil, { Transparency = 1 })
			if z < -40 and DEKO:FindFirstChild("Blumenfass") and not inSeitenweg(s, z + 7.5, 1.5) then
				local f = DEKO.Blumenfass:Clone()
				f.CFrame = CF(s * 9.5, f.Size.Y / 2, z + 7.5) * CFrame.Angles(0, z, 0)
				f.Parent = Hub
			end
		else
			P(Hub, "Laterne", V(0.9, 6, 0.9), CF(s * 8.5, 3, z), HOLZ_DUNKEL, Enum.Material.Wood)
			lampe = deko(Hub, "Lampe", V(1.6, 1.6, 1.6), CF(s * 8.5, 6.6, z), rgb(255, 220, 110), Enum.Material.Neon)
		end
		local l = Instance.new("PointLight")
		l.Color = rgb(255, 210, 120)
		l.Range = 14
		l.Brightness = 1
		l.Parent = lampe
	end
end
-- ===== Trainingsplatz: 4 Riesen-Blaseblaege (Vorlage BS_Deko.Trainingsmaschine, Konzepte/training-blasebalg.webp) =====
-- Server: Spieler auf dem Pedal (TrainKreis) trainiert, Attribute Nutzer/Stufe an der Maschine.
-- Client (LadenAnimation): Pedal/Hebel/Balg pumpen, Zeiger = XP-Fortschritt, Farbe je Stufe, Blasen aus dem Ring.
do
	local T = ordner("Training", Hub)
	local vorlage = DEKO and DEKO:FindFirstChild("Trainingsmaschine")
	if vorlage then
		local WURFKREIS = "rbxassetid://75076206160843"
		for i, x in { 62, 78.5, 95, 111.5 } do -- 15.6 breit, je ~1 Stud Luecke
			local m = vorlage:Clone()
			m.Name = "Maschine" .. i
			local pos = V(x, -0.9, -53.2) -- Sockel (1.2 hoch) im Boden, Grasoberkante 0.1 unter dem Pflaster (0.4): Maschine steht eben, kein Flimmern
			local piv = CFrame.lookAt(pos, pos + V(0, 0, -1)) -- Duese (lokal -Z) zeigt nach hinten, Pedal (lokal +Z) zum Weg
			m:PivotTo(piv)
			m:SetAttribute("Nutzer", 0)
			m:SetAttribute("Stufe", 1)
			m.Pedal.CanCollide = true
			-- unsichtbare Kollision: Sockel, Gestell + Balg, Rohr + Ring
			for _, k in { { V(11.5, 1, 16), CF(0, 0.5, 0.5) }, { V(10, 10, 7.5), CF(-0.5, 6, 0.25) }, { V(2.2, 2.2, 4.5), CF(-0.5, 5.5, -5.25) }, { V(8, 8, 1.5), CF(-0.5, 5.5, -7.75) } } do
				P(m, "Kollision", k[1], piv * k[2], rgb(255, 255, 255), nil, { Transparency = 1, CanQuery = false })
			end
			-- Seifenfilm im Ring (schimmert im Client)
			local film = deko(m, "Seifenfilm", V(0.15, 5.4, 5.4), piv * CF(-0.5, 5.5, -7.75) * CFrame.Angles(0, math.rad(90), 0), rgb(200, 235, 255), Enum.Material.Glass,
				{ Shape = Enum.PartType.Cylinder, Transparency = 0.4 })
			film.Name = "Seifenfilm"
			-- Trainingskreis ums Pedal (goldener Kreis als Decal)
			local kreis = deko(m, "TrainKreis", V(6.5, 0.05, 6.5), piv * CF(-0.5, 1.55, 6), rgb(255, 255, 255), nil, { Transparency = 1 })
			local dc = Instance.new("Decal")
			dc.Name = "Kreis"
			dc.Texture = WURFKREIS
			dc.Face = Enum.NormalId.Top
			dc.Parent = kreis
			m:ScaleTo(1.2) -- skaliert um den Pivot (Boden unter der Maschine), Kollision/Kreis/Film wachsen mit
			m.Parent = T
		end
		-- Aufwerten-Schild am Eingang (Prompt: Server, Anzeige mit eigenem Preis: Client)
		local sv = DEKO:FindFirstChild("AusbauSchild")
		if sv then
			local s = sv:Clone()
			s.Name = "AufwertenSchild"
			s.Size = s.Size * 0.9
			local sp = V(50.5, 0.3, -44)
			s.CFrame = CFrame.lookAt(sp, sp + V(0, 0, 1)) * CF(0, s.Size.Y / 2, 0)
			s.CanCollide = true
			s.CanQuery = true
			s.Parent = T
		end
	end
end
-- Wahrzeichen: Voxel-Blasenstab (Vorlage BS_Deko.Blasenstab); Seifenfilm schimmert, Blasen entstehen im Ring (Client)
local function blasenstabVoxel()
	local vorlage = DEKO and DEKO:FindFirstChild("Blasenstab")
	if not vorlage then return false end
	local m = Instance.new("Model")
	m.Name = "Blasenstab"
	local stab = vorlage:Clone()
	stab.Name = "Stab"
	stab.Parent = m
	-- Seifenfilm im Ring (Mitte lokal -2.75 | 21 | -0.25, Innenradius 3.5)
	local film = deko(m, "Seifenfilm", V(0.15, 6.8, 6.8), CF(-2.75, 21, -0.25) * CFrame.Angles(0, math.pi / 2, 0), rgb(210, 235, 255), Enum.Material.Glass, { Shape = Enum.PartType.Cylinder, Transparency = 0.4 })
	film.CastShadow = false
	deko(m, "RingMitte", V(0.3, 0.3, 0.3), CF(-2.75, 21, -0.25), rgb(255, 255, 255), nil, { Transparency = 1 })
	P(m, "Kollision", V(9, 3, 9), CF(0, 1.5, 0), rgb(255, 255, 255), nil, { Transparency = 1, CanQuery = false })
	m.WorldPivot = CFrame.new()
	m:ScaleTo(1.2)
	local pos = V(100, 0, -80)
	m:PivotTo(CFrame.lookAt(pos, pos + V(-72, 0, -37)))
	m.Parent = Hub
	return true
end
if not blasenstabVoxel() then
do
	local m = Instance.new("Model")
	m.Name = "Blasenstab"
	local basis = V(100, 0, -80)
	P(m, "Sockel", V(10, 2, 10), CF(basis + V(0, 1, 0)), rgb(250, 248, 240))
	local griff = deko(m, "Griff", V(2.4, 22, 2.4), CF(basis + V(0, 12, 0)) * CFrame.Angles(0, 0, math.rad(-12)), rgb(255, 120, 180))
	local spitze = (griff.CFrame * CF(0, 11, 0)).Position
	for k = 0, 19 do
		local a = k / 20 * math.pi * 2
		deko(m, "Ring", V(1.6, 1.6, 1.6), CF(spitze + V(math.cos(a) * 7, 7 + math.sin(a) * 7, 0)), rgb(120, 200, 255))
	end
	for k, gr in { 9, 6, 4.5 } do
		deko(m, "Blase", V(gr, gr, gr), CF(spitze + V(-6 - k * 7, 10 + k * 4, k * 3)), rgb(200, 230, 255), Enum.Material.ForceField, { Shape = Enum.PartType.Ball })
	end
	m.Parent = Hub
end
end
-- Wo frueher die Riesen-Seifenflasche stand: kleines Waeldchen mit Blumen
do
	local d = ordner("Waeldchen", Hub)
	for _, p in { V(-74, 0, -58), V(-82, 0, -66), V(-66, 0, -68), V(-86, 0, -52) } do voxelBaum(d, p, rng:NextNumber(0.9, 1.2)) end
	for _, p in { V(-70, 0, -50), V(-78, 0, -48), V(-62, 0, -58), V(-90, 0, -62), V(-74, 0, -72) } do meshDeko("Blumenbusch", d, p, rng:NextNumber(1.2, 1.6)) end
	voxelPilz(d, V(-68, 0, -62), 1.1)
	meshDeko("Stein", d, V(-80, 0, -58), 1.3)
end

-- ===== Wiese im Kessel: Grasbueschel, Klee, Kiesel, Blumen, Erdflecken, Raender um die Plaetze =====
do
	local f = ordner("Wiese", Gelaende)
	local ERDE = "rbxassetid://93347798983630"
	local SPERR = { -- x1, x2, z1, z2: Hauptweg, Querplatz + Gehege, Deck, Trainingsplatz, Verbindungsweg, Waeldchen, Blasenstab, Kesselrand
		{ -10, 10, -98, -26 }, { -150, 150, -200, -93 }, { -17, 17, -33, 3 }, { 48, 126, -68, -30 },
		{ -96, -56, -78, -42 }, { 90, 110, -90, -70 }, { -150, -138, -200, 5 }, { 138, 150, -200, 5 },
		{ -150, -86, -31, -5 }, -- Teich + Bach
	}
	local function abstand(ax, az, bx, bz) return math.sqrt((ax - bx) ^ 2 + (az - bz) ^ 2) end
	local function imSeitenweg(x, z, m)
		for _, sw in SEITENWEGE do
			local x1, x2 = math.min(sw[1] * 6, sw[4]), math.max(sw[1] * 6, sw[4])
			if x > x1 - m and x < x2 + m and z > sw[2] - m and z < sw[3] + m then return true end
		end
		return false
	end
	local function frei(x, z, m)
		if z > -7 or x < -138 or x > 138 then return false end
		for _, r in SPERR do
			if x > r[1] - m and x < r[2] + m and z > r[3] - m and z < r[4] + m then return false end
		end
		for _, pl in PLAETZE do
			if abstand(x, z, pl[1], pl[2]) < pl[3] + m + 1 then return false end
		end
		return not imSeitenweg(x, z, m)
	end
	-- Teich vorne links (Vorlage spawn-gesamt.webp): Wasser, Steinrand, Schilf, Seerosen; Bach vom kleinen Wandfall
	do
		local tx, tz, tr = -100, -18, 10
		local wasserFarbe = rgb(80, 175, 235)
		deko(f, "Teich", V(0.24, tr * 2, tr * 2), CF(tx, 0.12, tz) * CFrame.Angles(0, 0, math.rad(90)), wasserFarbe, Enum.Material.Glass, { Shape = Enum.PartType.Cylinder, Transparency = 0.15 })
		deko(f, "Bach", V(KX - 0.5 + tx - tr - 0.2, 0.24, 3.2), CF((-KX + 0.5 + tx - tr - 0.2) / 2, 0.12, tz), wasserFarbe, Enum.Material.Glass, { Transparency = 0.15 })
		local fh = RAND / STUFEN -- Hoehe der ersten Terrasse
		local fall = deko(Gelaende, "Wasserfall", V(0.4, fh, 5), CF(-KX + 0.2, fh / 2, tz), rgb(90, 190, 245), Enum.Material.SmoothPlastic, { Transparency = 0.05 })
		local wt = Instance.new("Texture")
		wt.Name = "Wasser"
		wt.Texture = "rbxassetid://132648263590060"
		wt.Face = Enum.NormalId.Right
		wt.StudsPerTileU, wt.StudsPerTileV = 8, 16
		wt.Parent = fall
		local gp = deko(f, "Gischt", V(3, 0.2, 4), CF(-KX + 2, 0.3, tz), wasserFarbe, nil, { Transparency = 1 })
		local gischt = Instance.new("ParticleEmitter")
		gischt.Rate = 12
		gischt.Lifetime = NumberRange.new(0.5, 1)
		gischt.Speed = NumberRange.new(3, 5)
		gischt.SpreadAngle = Vector2.new(50, 50)
		gischt.Acceleration = V(0, -14, 0)
		gischt.Color = ColorSequence.new(rgb(235, 248, 255))
		gischt.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5), NumberSequenceKeypoint.new(1, 1.2) })
		gischt.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.2), NumberSequenceKeypoint.new(1, 1) })
		gischt.Parent = gp
		-- Steinrand + Schilf (Luecke am Bach-Einlauf links)
		local n = 22
		for k = 0, n - 1 do
			local w = k / n * math.pi * 2
			if math.abs(math.cos(w) + 1) < 0.08 then continue end
			local x, z = tx + math.cos(w) * (tr + 0.8), tz + math.sin(w) * (tr + 0.8)
			if k % 5 == 2 then meshDeko("Schilf", f, V(x, 0, z), rng:NextNumber(0.8, 1.1))
			elseif k % 5 == 4 then meshDeko("Gras_A", f, V(x, 0, z), 0.6)
			else meshDeko("Kiesel", f, V(x, 0, z), rng:NextNumber(0.9, 1.3)) end
		end
		for _, b in { { -3, 2 }, { 4, -3 }, { 2, 5 } } do
			local sr = DEKO and DEKO:FindFirstChild("Seerose")
			if sr then
				local c = sr:Clone()
				c.CFrame = CF(tx + b[1], 0.24 + c.Size.Y / 2 - 0.3, tz + b[2]) * CFrame.Angles(0, rng:NextNumber(0, math.pi * 2), 0)
				c.Parent = f
			end
		end
		for x = -KX + 6, tx - tr - 2, 7 do -- Ufer am Bach
			for _, sz in { -1, 1 } do
				if rng:NextNumber() < 0.7 then meshDeko(if rng:NextNumber() < 0.5 then "Gras_B" else "Kiesel", f, V(x + rng:NextNumber(-1.5, 1.5), 0, tz + sz * 2.6), 0.7) end
			end
		end
		meshDeko("Blumenbusch", f, V(tx + 6, 0, tz - tr - 3), 1)
		meshDeko("Blumenbusch", f, V(tx - 5, 0, tz + tr + 2.5), 0.9)
	end
	-- Vorderkante zur Schlucht: niedrige Zaeune, Baenke mit Blick in die Schlucht, Blumen
	do
		local zaun = DEKO and DEKO:FindFirstChild("Zaun")
		local bank = DEKO and DEKO:FindFirstChild("Bank")
		for _, sx in { -1, 1 } do
			if zaun then
				for _, x in { 22, 30, 38, 46 } do
					local c = zaun:Clone()
					c.Size = c.Size * 1.1
					c.CFrame = CF(sx * x, c.Size.Y / 2, -3.5)
					c.CanCollide = true
					c.Parent = f
				end
			end
			if bank then
				local c = bank:Clone()
				c.Size = c.Size * 1.3
				local bp = V(sx * 34, 0, -8)
				c.CFrame = CFrame.lookAt(bp, bp + V(0, 0, 1)) * CF(0, c.Size.Y / 2, 0)
				c.CanCollide = true
				c.Parent = f
			end
			for _, x in { 26, 42 } do meshDeko("Blumenbusch", f, V(sx * x, 0, -6), 1) end
			for _, x in { 19, 49 } do meshDeko("Blumen", f, V(sx * x, 0, -6.5), 0.7) end
		end
	end
	-- Raender um die Laden-Plaetze: Gras + Blumen (am Seitenweg frei)
	for _, pl in PLAETZE do
		local n = math.floor(pl[3] * 2 * math.pi / 3.2)
		for k = 0, n - 1 do
			local w = k / n * math.pi * 2
			local x, z = pl[1] + math.cos(w) * (pl[3] + 1.4), pl[2] + math.sin(w) * (pl[3] + 1.4)
			if not imSeitenweg(x, z, 2) and z < -3 and z > -96 then
				local r = rng:NextNumber()
				if r < 0.25 then meshDeko("Blumenbusch", f, V(x, 0, z), 0.9)
				elseif r < 0.55 then meshDeko("Blumen", f, V(x, 0, z), 0.6)
				else meshDeko(if r < 0.8 then "Gras_A" else "Gras_B", f, V(x, 0, z), 0.65) end
			end
		end
	end
	-- Hecken hinter und rechts vom Trainingsplatz
	local hecke = DEKO and DEKO:FindFirstChild("Hecke")
	if hecke then
		for x = TRAINING[1] + 4, TRAINING[2] - 4, 8 do
			local c = hecke:Clone()
			c.CFrame = CF(x, c.Size.Y / 2, TRAINING[3] - 2)
			c.Parent = f
		end
		for z = TRAINING[3] + 4, TRAINING[4] - 4, 8 do
			local c = hecke:Clone()
			c.CFrame = CF(TRAINING[2] + 2, c.Size.Y / 2, z) * CFrame.Angles(0, math.rad(90), 0)
			c.Parent = f
		end
	end
	local flecken = {} -- Erdflecken entfernt (flackerten)
	-- Streu-Deko auf einem Raster mit Zufallsversatz
	for gx = -136, 136, 6 do
		for gz = -92, -5, 6 do
			local x, z = gx + rng:NextNumber(-2.5, 2.5), gz + rng:NextNumber(-2.5, 2.5)
			if not frei(x, z, 1.5) then continue end
			local imFleck = false
			for _, e in flecken do if abstand(x, z, e[1], e[2]) < e[3] + 1 then imFleck = true end end
			if imFleck then continue end
			local r = rng:NextNumber()
			local name, s
			if r < 0.30 then name, s = "Gras_A", rng:NextNumber(0.5, 0.7)
			elseif r < 0.48 then name, s = "Gras_B", rng:NextNumber(0.55, 0.75)
			elseif r < 0.58 then name, s = "Klee", 1
			elseif r < 0.64 then name, s = "Kiesel", rng:NextNumber(0.8, 1.2)
			elseif r < 0.74 then name, s = "Blumen", rng:NextNumber(0.5, 0.7)
			else continue end
			meshDeko(name, f, V(x, 0, z), s)
		end
		if gx % 30 == 0 then task.wait() end
	end
	-- Pilzkreise (selten)
	for _ = 1, 3 do
		local x, z = rng:NextNumber(-120, 120), rng:NextNumber(-85, -10)
		if frei(x, z, 4) then
			for k = 0, 5 do
				local w = k / 6 * math.pi * 2
				meshDeko(if k % 2 == 0 then "Pilz_Braun" else "Pilz_Rot", f, V(x + math.cos(w) * 2.5, 0, z + math.sin(w) * 2.5), 0.5)
			end
		end
	end
end

local spawn = workspace:FindFirstChild("SpawnLocation")
if spawn then
	spawn.CFrame = CF(0, 0.7, -95) * CFrame.Angles(0, math.pi, 0) -- schaut zum Wurfdeck
	spawn.Size = V(8, 1, 8)
	spawn.Transparency = 1
	local dec = spawn:FindFirstChildOfClass("Decal")
	if dec then dec:Destroy() end
end

-- Licht: sonnig, warm, kraeftige Farben
local Lt = game:GetService("Lighting")
Lt.ClockTime = 13.5
Lt.Brightness = 2.6
Lt.OutdoorAmbient = rgb(150, 140, 130)
local atm = Lt:FindFirstChildOfClass("Atmosphere")
if atm then atm.Density = 0.22; atm.Haze = 0.8; atm.Color = rgb(200, 225, 255) end
local bloom = Lt:FindFirstChildOfClass("BloomEffect")
if bloom then bloom.Intensity = 0.3; bloom.Size = 20; bloom.Threshold = 1.4 end -- weniger Leuchten (war 0.6 / 0.95)
local sun = Lt:FindFirstChildOfClass("SunRaysEffect")
if sun then sun.Intensity = 0.06 end
local dof = Lt:FindFirstChildOfClass("DepthOfFieldEffect")
if dof then dof.Enabled = false end
local cc = Lt:FindFirstChild("Grundfarbe") or Instance.new("ColorCorrectionEffect")
cc.Name = "Grundfarbe"
cc.Saturation = 0.15
cc.Contrast = 0.05
cc.Parent = Lt
workspace.StreamingEnabled = false -- Phase 1: Welt ist klein genug; spaeter Streaming + Persistent pruefen
return "Map fertig"
