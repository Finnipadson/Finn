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
		gross = { { "RieseL", -122, 84, 690, 4.6, 0, rgb(180, 110, 255) }, { "RieseT", 124, 84, 780, 5, 40, rgb(80, 230, 230) }, { "Pilzhaus", -118, 84, 850, 3.6, 40, rgb(255, 200, 110) }, { "Zwilling", 122, 84, 980, 4.2, -20, rgb(120, 200, 255) },
			{ "Pilzhaus", 118, 84, 1130, 4, -40, rgb(255, 200, 110) }, { "RieseT", -126, 84, 1235, 5, 80, rgb(80, 230, 230) }, { "RieseL", 124, 84, 1290, 4.8, 120, rgb(180, 110, 255) }, { "Zwilling", -118, 84, 1350, 3.6, 200, rgb(120, 200, 255) } },
		bruecken = { 905, 1190 }, klein = { "Leucht", "Glocke" } },
}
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
	local weg = 0
	local alte = {}
	for _, p in Map.Tal[w.ort].Deko:GetChildren() do if p:IsA("BasePart") then table.insert(alte, p) end end
	for _, g in w.gross do
		setze(g[1], CF(g[2], g[3], g[4]) * CFrame.Angles(0, math.rad(g[6]), 0), g[5])
		local l = Instance.new("Part")
		l.Name, l.Anchored, l.CanCollide, l.CanTouch, l.CanQuery, l.Transparency, l.Size, l.Position = "Licht", true, false, false, false, 1, V(1, 1, 1), V(g[2], g[3] + 14 * g[5], g[4])
		local p = Instance.new("PointLight")
		p.Color, p.Range, p.Brightness, p.Parent = g[7], 60, 1.2, l
		l.Parent = f
		for i = #alte, 1, -1 do
			local q = alte[i]
			local d = (q.Position - V(g[2], 0, g[4])) * V(1, 0, 1)
			if q.Position.Y > 82 and d.Magnitude < 9 * g[5] + math.max(q.Size.X, q.Size.Z) / 2 then
				q:SetAttribute("Heim", w.ort)
				q.Parent = lager
				table.remove(alte, i)
				weg += 1
			end
		end
	end
	for _, z in w.bruecken do setze("Bruecke", CF(0, 79, z), 4.1) end -- Laternen bis y ~61, darunter bleibt frei
	-- kleine Leuchtdeko: am Wandfuss und auf den Stufen, nur wo Platz ist
	local belegt = {}
	for _, o in { "Deko", "BodenDeko" } do for _, p in Map.Tal[w.ort][o]:GetDescendants() do if p:IsA("BasePart") and p.Size.X < 60 then table.insert(belegt, p) end end end
	local klein = 0
	for _, s in { -1, 1 } do
		for k = 0, 3 do
			for z = w.von + 25, w.bis - 25, if k == 0 then 26 else 34 do
				for _ = 1, 8 do -- Versuche
					local gr = rng:NextNumber(0.9, 1.4) * (if k == 3 then 1.6 else 1)
					local ort = V(s * (if k == 0 then rng:NextNumber(38, 45) elseif k == 3 then rng:NextNumber(87, 94) else 42 + 16 * k + rng:NextNumber(-1, 4)), if k == 0 then 0 else 27 * k + 3, z + rng:NextNumber(-13, 13))
					local frei = true
					for _, p in belegt do
						local d = p.Position - ort
						if math.abs(d.Y) < 24 and math.max(math.abs(d.X) - p.Size.X * 0.4, math.abs(d.Z) - p.Size.Z * 0.4) < 3 * gr then frei = false break end
					end
					for _, g in w.gross do if k == 3 and (V(g[2], 0, g[4]) - ort * V(1, 0, 1)).Magnitude < 9 * g[5] then frei = false end end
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
	table.insert(bericht, ("%s: %d kleine, %d grosse, %d alte Teile im Lager"):format(w.ort, klein, #w.gross + #w.bruecken, weg))
end
ganz.Parent = Map
return table.concat(bericht, "\n")
