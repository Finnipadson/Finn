-- Bubble Safari: Aufwertung der alten Welten (Hingucker + leuchtende Deko), Edit-Modus, nach Map.lua. Darf mehrfach laufen. Modelle: Blender/_Skripte/voxel_neue_welten.py, Himmel und Licht: WeltStimmung.client.lua
-- loadstring(quelltext)("an") baut Map.WeltPlus, ("aus") nimmt alles zurueck. Baeume, die einem Hingucker im Weg stehen, warten in ServerStorage.WeltPlusLager.
local an = (...) ~= "aus"
local V, CF, rgb = Vector3.new, CFrame.new, Color3.fromRGB
local SS, Map = game:GetService("ServerStorage"), workspace.Map
local lager = SS:FindFirstChild("WeltPlusLager") or Instance.new("Folder")
lager.Name, lager.Parent = "WeltPlusLager", SS
-- erst immer in den Ausgangszustand
if Map:FindFirstChild("WeltPlus") then Map.WeltPlus:Destroy() end
for _, p in lager:GetChildren() do
	local heim = p:GetAttribute("Heim")
	p:SetAttribute("Heim", nil)
	p.Parent = Map.Tal[heim].Deko
end
if not an then return "aus" end
local WELTEN = {
	{ id = "pilz", ort = "Pilzwald", modell = 131980356639053, glut = rgb(96, 255, 210), von = 600, bis = 1400,
		-- Name, x, y, z, Groesse, Drehung (Grad), Farbe des Lichts darunter
		gross = { { "RieseL", -122, 84, 690, 4.6, 0, rgb(180, 110, 255) }, { "RieseT", 124, 84, 780, 5, 40, rgb(80, 230, 230) }, { "Pilzhaus", -118, 84, 850, 3.6, -40, rgb(255, 200, 110) }, { "Zwilling", 122, 84, 980, 4.2, -20, rgb(120, 200, 255) },
			{ "Pilzhaus", 118, 84, 1130, 4, 40, rgb(255, 200, 110) }, { "RieseT", -126, 84, 1235, 5, 80, rgb(80, 230, 230) }, { "RieseL", 124, 84, 1290, 4.8, 120, rgb(180, 110, 255) }, { "Zwilling", -118, 84, 1350, 3.6, 200, rgb(120, 200, 255) } },
		bruecken = { { 905, 79, 4.1 }, { 1190, 79, 4.1 } }, klein = { "Leucht", "Glocke" }, dichte = { 26, 34 } },
	-- folge = Hingucker im Wechsel links/rechts: Name, Groesse, Drehung zur Schlucht (Grad), Standbreite (Anteil der Modellbreite, die auf dem Boden steht), Lichtfarbe; sperre = hier steht schon ein altes Wahrzeichen (Seite, z)
	{ id = "wiese", ort = "Wiese", modell = 107942876751268, glut = rgb(255, 236, 150), von = 0, bis = 600, start = 75, schritt = 92, sperre = { { 1, 380 } },
		folge = { { "TulpeP", 3.6, 0, 0.5 }, { "Muehle", 4.6, 40, 1, rgb(255, 220, 140) }, { "Baumhaus", 4.4, 40, 0.5, rgb(255, 210, 130) }, { "TulpeO", 3.8, 0, 0.5 }, { "TulpeV", 3.4, 0, 0.5 }, { "Muehle", 4.2, 40, 1, rgb(255, 220, 140) } },
		bruecken = { { 440, 82, 5.4, "Bogen" } }, schwebt = { { "Ballon", -80, 128, 150, 2.6 }, { "Ballon", 92, 142, 290, 3 }, { "Ballon", -100, 150, 520, 2.8 } }, falter = 14, klein = { "Tulpen", "Pusteblume" }, dichte = { 28, 36 } },
	{ id = "sumpf", ort = "Sumpf", modell = 117618875754064, glut = rgb(196, 226, 60), von = 1400, bis = 2400, start = 80, schritt = 104, sperre = { { 1, 2000 } },
		folge = { { "Weide", 4.4, 20, 0.45, rgb(210, 255, 100) }, { "Tempel", 4, 18, 1, rgb(200, 255, 90) }, { "Hexenhuette", 4.4, 40, 1, rgb(255, 225, 110) }, { "Froschgoetze", 4, 40, 1, rgb(200, 255, 90) }, { "Weide", 3.8, 70, 0.45, rgb(210, 255, 100) } },
		bruecken = { { 1640, 80, 4.1 }, { 2140, 80, 4.1 } }, klein = { "Leuchtglocken", "Sumpfpilz" }, dichte = { 30, 40 } },
	{ id = "wueste", ort = "Wueste", modell = 93285318056604, glut = rgb(255, 84, 16), von = 2400, bis = 3600, start = 85, schritt = 106, sperre = { { 1, 2950 } },
		folge = { { "Obelisk", 4.4, 30, 1, rgb(255, 200, 90) }, { "Sphinx", 4.2, 32, 1, rgb(255, 200, 90) }, { "Pyramide", 4.2, 14, 1, rgb(255, 205, 100) }, { "Saeulentempel", 4, 32, 1, rgb(255, 200, 90) }, { "Sphinx", 3.8, 32, 1, rgb(255, 200, 90) } },
		bruecken = { { 2700, 80, 4.1 }, { 3250, 80, 4.1 } }, klein = { "Kaktus", "Feuerschale" }, dichte = { 32, 42 } },
	{ id = "schnee", ort = "Schnee", modell = 83700388846974, glut = rgb(255, 140, 48), von = 3600, bis = 5000, start = 85, schritt = 104, sperre = { { -1, 4300 } },
		folge = { { "Lichtertanne", 4.2, 0, 0.6, rgb(255, 215, 130) }, { "Huette", 4, 38, 1, rgb(255, 200, 110) }, { "Eisschloss", 4.4, 28, 1, rgb(150, 215, 255) }, { "Schneemann", 3.8, 40, 0.6, rgb(200, 225, 255) }, { "Lichtertanne", 3.8, 0, 0.6, rgb(255, 215, 130) } },
		bruecken = { { 3850, 81, 4.1 }, { 4330, 81, 4.1 }, { 4800, 81, 4.1 } }, klein = { "Eiskristall", "Laterne" }, dichte = { 34, 44 } },
	{ id = "kristall", ort = "Kristall", modell = 99214718124989, glut = rgb(70, 190, 245), von = 5000, bis = 6600, start = 80, schritt = 104, sperre = { { 1, 5800 } },
		folge = { { "RieseC", 4.6, 20, 0.9, rgb(90, 220, 255) }, { "Geode", 4.2, 38, 0.8, rgb(255, 130, 210) }, { "Kristallbaum", 4.4, 0, 0.6, rgb(170, 140, 255) }, { "RieseP", 4.8, 60, 0.9, rgb(255, 120, 200) }, { "RieseV", 4.4, 100, 0.9, rgb(180, 120, 255) } },
		bruecken = { { 5250, 80, 4.1 }, { 5700, 80, 4.1 }, { 6150, 80, 4.1 } }, schwebt = { { "Schwebe", -84, 128, 5130, 2.4 }, { "Schwebe", 86, 134, 5400, 2.6 }, { "Schwebe", -84, 130, 5600, 2.4 }, { "Schwebe", 84, 126, 5930, 2.6 }, { "Schwebe", -86, 134, 6280, 2.4 } }, klein = { "KlusterC", "KlusterP" }, dichte = { 32, 42 } },
}
if Map:GetAttribute("Laengen") == "kurz" then -- gekuerzte Welten (WeltenKuerzen.lua): eigene Bereiche, Bruecken und Wahrzeichen
	local KURZ = {
		Wueste = { von = 2400, bis = 3400, bruecken = { { 2700, 80, 4.1 }, { 3190, 80, 4.1 } } },
		Schnee = { von = 3400, bis = 4400, sperre = { { -1, 3900 } }, bruecken = { { 3640, 81, 4.1 }, { 4120, 81, 4.1 } } },
		Kristall = { von = 4400, bis = 5400, sperre = { { 1, 4800 } }, bruecken = { { 4640, 80, 4.1 }, { 5130, 80, 4.1 } }, schwebt = { { "Schwebe", -84, 128, 4530, 2.4 }, { "Schwebe", 86, 134, 4720, 2.6 }, { "Schwebe", -84, 130, 5010, 2.4 }, { "Schwebe", 84, 126, 5250, 2.6 } } },
	}
	for _, w in WELTEN do for k, v in KURZ[w.ort] or {} do w[k] = v end end
end
local CS = game:GetService("CollectionService")
local vorlagen = SS:FindFirstChild("BS_Welten") or Instance.new("Folder")
vorlagen.Name, vorlagen.Parent = "BS_Welten", SS
local ganz = Instance.new("Folder")
ganz.Name = "WeltPlus"
local bericht = {}
for _, w in WELTEN do
	local alt = vorlagen:FindFirstChild(w.id)
	if alt and alt:GetAttribute("Asset") ~= w.modell then alt:Destroy() alt = nil end
	if not alt then
		local m = game:GetService("InsertService"):LoadAsset(w.modell)
		alt = Instance.new("Folder")
		alt.Name = w.id
		alt:SetAttribute("Asset", w.modell)
		for _, p in m:GetDescendants() do
			if p:IsA("MeshPart") then
				local n = string.split(p.Name, "_")
				local o = alt:FindFirstChild(n[2]) or Instance.new("Folder")
				o.Name, o.Parent = n[2], alt
				local glut = n[3] == "G"
				p.Name = if glut then "Glut" else "Teil"
				p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, not glut
				p.Material = if glut then Enum.Material.Neon else Enum.Material.Plastic
				p.Color = if glut then w.glut else rgb(255, 255, 255)
				if glut then p.TextureID = "" end
				p.Parent = o
			end
		end
		m:Destroy()
		alt.Parent = vorlagen
	end
	for _, p in alt:GetDescendants() do if p.Name == "Glut" then p.Color = w.glut end end
	local f, rng = Instance.new("Folder"), Random.new(77)
	f.Name = w.ort
	local function setze(name, cf, s)
		local m = Instance.new("Model")
		m.Name = name
		for _, p in assert(alt:FindFirstChild(name), name):GetChildren() do
			local c = p:Clone()
			c.Size = p.Size * s
			c.CFrame = cf * CF(p.Position * s) * p.CFrame.Rotation
			c.Parent = m
		end
		m.Parent = f
		return m
	end
	-- Hingucker auf der Hochebene; was im Weg steht, kommt ins Lager
	local weg, halt = 0, {} -- halt = belegte Kreise
	local alte = {}
	for _, p in Map.Tal[w.ort].Deko:GetChildren() do if p:IsA("BasePart") and p.Position.Y > 82 then table.insert(alte, p) end end
	local function licht(ort, farbe)
		local l = Instance.new("Part")
		l.Name, l.Anchored, l.CanCollide, l.CanTouch, l.CanQuery, l.Transparency, l.Size, l.Position = "Licht", true, false, false, false, 1, V(1, 1, 1), ort
		local p = Instance.new("PointLight")
		p.Color, p.Range, p.Brightness, p.Parent = farbe, 60, 1.2, l
		l.Parent = f
	end
	local function raeume(x, z, radius)
		table.insert(halt, { x, z, radius })
		local raus = {}
		local function nimm(i) local q = alte[i] table.insert(raus, q) q:SetAttribute("Heim", w.ort) q.Parent = lager table.remove(alte, i) weg += 1 end
		for i = #alte, 1, -1 do
			local q = alte[i]
			if ((q.Position - V(x, 0, z)) * V(1, 0, 1)).Magnitude < radius + math.max(q.Size.X, q.Size.Z) / 2 then nimm(i) end
		end
		local n = 1
		while n <= #raus do -- Kakteen, Palmen und Tannen bestehen aus mehreren Teilen: alles mitnehmen, was daran haengt
			local a = raus[n]
			for i = #alte, 1, -1 do
				local q = alte[i]
				local d, s = (q.Position - a.Position):Abs(), (q.ExtentsSize + a.ExtentsSize) / 2
				if q.Size.X < 30 and a.Size.X < 30 and not q:IsA("MeshPart") and d.X < s.X and d.Y < s.Y + 0.2 and d.Z < s.Z then nimm(i) end
			end
			n += 1
		end
	end
	local gross = 0
	for _, g in w.gross or {} do
		setze(g[1], CF(g[2], g[3], g[4]) * CFrame.Angles(0, math.rad(g[6]), 0), g[5])
		licht(V(g[2], g[3] + 14 * g[5], g[4]), g[7])
		raeume(g[2], g[4], 9 * g[5])
		gross += 1
	end
	local k = 0
	while w.folge and w.von + w.start + k * w.schritt < w.bis - 60 do
		local g, s, z = w.folge[k % #w.folge + 1], if k % 2 == 0 then -1 else 1, w.von + w.start + k * w.schritt
		k += 1
		local frei = true
		for _, q in w.sperre do if q[1] == s and math.abs(q[2] - z) < 90 then frei = false end end
		if frei then
			local groesse = V()
			for _, p in alt[g[1]]:GetChildren() do groesse = groesse:Max(p.ExtentsSize) end
			local r = math.rad(g[3])
			local halb = (groesse.X * math.cos(r) + groesse.Z * math.sin(r)) / 2 * g[2] * g[4]
			local x = s * (87 + halb) -- so steht der Fuss ganz auf der Hochebene
			local cf = CF(x, 84, z) * CFrame.Angles(0, s * r, 0) -- Vorderseite -Z dreht sich zur Schlucht
			setze(g[1], cf, g[2])
			if g[5] then licht((cf * CF(0, groesse.Y * g[2] * 0.4, -groesse.Z * g[2] / 2 - 8)).Position, g[5]) end
			raeume(x, z, math.max(groesse.X, groesse.Z) / 2 * g[2] * g[4])
			if g[1] == "Muehle" then
				local nabe = cf * CF(0, 25 * g[2], -7.4 * g[2])
				local m = setze("Fluegel", nabe, g[2])
				m:SetAttribute("Bewegt", "Muehle") m:SetAttribute("Nabe", nabe)
				CS:AddTag(m, "NeueWeltBewegt")
			end
			gross += 1
		end
	end
	for _, z in w.bruecken do setze(z[4] or "Bruecke", CF(0, z[2], z[1]), z[3]) if z[4] then raeume(104, z[1], 22) raeume(-104, z[1], 22) end end -- haengende Laternen bleiben ueber y 60, darunter ist frei
	for _, g in w.schwebt or {} do
		local m = setze(g[1], CF(g[2], g[3], g[4]) * CFrame.Angles(0, g[4], 0), g[5])
		m:SetAttribute("Bewegt", "Insel")
		CS:AddTag(m, "NeueWeltBewegt")
	end
	for i = 1, w.falter or 0 do
		local basis = CF((if i % 2 == 0 then 1 else -1) * rng:NextNumber(27, 40), rng:NextNumber(12, 62), w.von + 40 + i * (w.bis - w.von - 80) / w.falter)
		local art = ({ "FalterP", "FalterB", "FalterO" })[i % 3 + 1]
		local m, m2 = setze(art, basis, 0.75), setze(art, basis, 0.75)
		m2:GetChildren()[1].Name, m2:GetChildren()[1].Parent = "Zweiter", m
		m2:Destroy()
		m:SetAttribute("Bewegt", "Falter") m:SetAttribute("Nabe", basis)
		CS:AddTag(m, "NeueWeltBewegt")
	end
	-- kleine Leuchtdeko: am Wandfuss und auf den Stufen, nur wo Platz ist
	local belegt = {}
	for _, o in { "Deko", "BodenDeko" } do for _, p in Map.Tal[w.ort]:FindFirstChild(o) and Map.Tal[w.ort][o]:GetDescendants() or {} do if p:IsA("BasePart") and p.Size.X < 60 then table.insert(belegt, p) end end end
	local klein = 0
	for _, s in { -1, 1 } do
		for k = 0, 3 do
			for z = w.von + 25, w.bis - 25, w.dichte[if k == 0 then 1 else 2] do
				for _ = 1, 8 do -- Versuche
					local gr = rng:NextNumber(0.9, 1.4) * (if k == 3 then 1.6 else 1)
					local ort = V(s * (if k == 0 then rng:NextNumber(38, 45) elseif k == 3 then rng:NextNumber(87, 94) else 42 + 16 * k + rng:NextNumber(-1, 4)), if k == 0 then 0 else 27 * k + 3, z + rng:NextNumber(-13, 13))
					local frei = true
					for _, p in belegt do
						local d = p.Position - ort
						if math.abs(d.Y) < 24 and math.max(math.abs(d.X) - p.Size.X * 0.4, math.abs(d.Z) - p.Size.Z * 0.4) < 3 * gr then frei = false break end
					end
					for _, h in halt do if k == 3 and (V(h[1], 0, h[2]) - ort * V(1, 0, 1)).Magnitude < h[3] + 2 then frei = false end end
					if frei then
						klein += 1
						local m = setze(w.klein[klein % #w.klein + 1], CF(ort) * CFrame.Angles(0, rng:NextNumber(0, 6.28), 0), gr)
						for _, p in m:GetChildren() do table.insert(belegt, p) end
						break
					end
				end
			end
		end
		task.wait()
	end
	f.Parent = ganz
	table.insert(bericht, ("%s: %d kleine, %d grosse, %d alte Teile im Lager"):format(w.ort, klein, gross + #w.bruecken, weg))
end
ganz.Parent = Map
return table.concat(bericht, "\n")
