-- Bubble Safari: gemalte Waende rund um den Startplatz (3 Stufen, Edit-Modus, nach Map.lua + WeltenSeiten.lua). Bilder: Texturen/start_seiten.py
-- Baut nur ins Lager und markiert die alten Stuecke; einsetzen mit StartWechsel.lua ("gemalt"), zurueck mit "alt".
local BILD = { "106411725548183", "78177783564870", "96745696838438", "77352429517915", "78847006410235", "126450412838433" }
local TROPFEN = string.split("57c646,5fce4b,51c343,4abc3f,4ebf41,41b23b,42b33b,47b93d,48b93e,4abb3f,53c443,51c343,53c544,49bb3f,4bbc3f,57c846,4abd3f,43b53c,46b83d,40b03a,3faf3a,46b73d,57c745,68d350,64d24e,5ecd4a,5ccc48,4fc142,4ec041,50c242,42b33b,41b23b,52c443,5ece49,61cf4c,6fd756,6ed755,69d451,60cf4b,69d451,52c443,5ccb49,4bbd3f,46b73d,45b73d,4fc142,67d34f,65d24f,6fd856,68d451,5dcd4a,4bbe3f,50c242,4dbf41,54c644,71d957,64d04e,66d24f,6fd856,62d04d,6bd453,6ed855,69d552,71d957,6ed855,70d856,6cd554,6fd856,6cd754,65d24f,63d04e,68d351,57c845,57c846,64d14e,5ecd4a,6dd654,62d04c,60ce4b,47b83d,4ec041,51c343,47b93d,53c444,44b53c,42b33b,5dcb4a,5ecd4a,6cd654,5fcd4a,4cbe40,47b93e,4bbe3f,52c343,52c343,69d451,71da57,70d856,62d04c,66d24f,69d452,60cf4b,65d24e,49ba3e,4bbd40,46b73d,4bbd40,53c544,6cd654,64d14e,5bcc48|65d14f,56c745,45b63c,3fb03a,3fb03a,41b23b,45b63d,46b73d,4abb3f,48b93e,51c343,4dbf40,4cbe40,48ba3e,55c644,69d451,5ccb49,6ad452,6dd754,6cd653,70d957,66d250,6ed855,5ecd49,54c544,51c343,58c846,4fc242,48ba3e,57c846,5bcb48,61cf4c,69d551,59c947,46b73d,47b93d,53c343,4ec041,40b13a,45b73d,4dc041,4abc3f,4ec041,54c644,4cbe40,43b43c,54c544,50c142,67d350,61d04c,52c443,48ba3e,4cbe40,59c847,5ecd49,56c646,6fd855,4ec141,45b73c,40b13a,3fb03a,44b53c,41b33b,3fb03a,40b13a,40b03a,42b23b,48ba3e,58c946,54c544,6ad452,71d957,6ad552,58c946,5fce4b,4abd3f,41b33b,45b73d,42b33b,4bbe3f,3fb03a,4dbe40,4abc3f,50c242,55c545,49bb3e,43b43c,51c242,4fc142,45b63c,45b73d,47b93d,40b13a,41b23b,4abc3f,57c846,45b63c,51c343,56c745,56c746,60ce4c,51c342,5bcb48,52c443,65d24f,57c846,4ebf41,45b73d,4dbf41,56c845,5dcd49|41b13a,4abc3f,4dbf41,59c947,5aca47,4dbe41,48ba3e,46b73d,41b23b,49bb3f,54c544,6ed855,70d857,69d352,55c645,4fc041,49bc3e,42b33c,44b53c,49ba3e,46b73d,4fc141,4ec041,53c443,5ece4a,57c846,4dc040,50c142,4dc041,4ec041,53c443,58c946,4dbe41,51c342,62d04c,6ad552,4dbf40,49bb3e,4fc242,53c344,55c645,59c947,43b53c,41b13a,46b73d,48b93e,60cf4b,6fd756,62d04c,6bd553,5bcb48,4bbd3f,52c343,4bbd3f,42b33b,46b73d,3fb03a,49bb3f,4fc042,48ba3e,49bc3f,62cf4d,6ed755,71d957,70d857,6ad452,71da57,69d551,6bd653,67d34f,6cd554,53c544,4fc141,5dcd49,5ece49,5fcf4a,5fce4b,55c644,66d34f,69d551,6bd553,50c242,58c946,4cbf40,4dc040,47b93e,5bcb48,67d250,70d957,58c847,43b43c,42b33b,40b13a,4bbc40,54c544,55c644,5fcd4a,51c342,68d450,57c845,63d14d,64d24d,6cd654,6bd553,63d04d,69d552,6ed655,5ecd4a,63d14d,64d24e,68d350", "|") -- je Stufe, Farbe je 10 Laenge
for k = 1, 3 do TROPFEN[k] = string.split(TROPFEN[k], ",") end
local SS, Map = game:GetService("ServerStorage"), workspace.Map
assert(Map:GetAttribute("Start") ~= "gemalt", "erst StartWechsel auf alt stellen")
assert(Map:GetAttribute("Seiten") == "gemalt", "erst SeitenWechsel auf gemalt (sonst sind die Schlucht-Stufen nicht markiert)")
local lager = SS:FindFirstChild("StartLager") or Instance.new("Folder")
lager.Name, lager.Parent = "StartLager", SS
for _, ort in { Map, lager } do local f = ort:FindFirstChild("Start_Gemalt") if f then f:Destroy() end end
local WAND, DECKE = { 139, 83, 27 }, { 114, 58, 2 } -- Zeile im Bild (in Einheiten) je Stufe
local V = Vector3.new
local function farbe(k, u) return Color3.fromHex(TROPFEN[k + 1][math.clamp(u // 10 + 1, 1, 111)]) end
-- Abschnitte je Stufe: u an der sichtbaren Ecke, Ecke, Laufrichtung, Richtung nach innen, Wand von-bis, Decke von-bis (ab der Ecke)
local function abschnitte(k)
	local d = 16 * k
	local tief, breit = 190 + 2 * d, 300 + 2 * d
	return {
		{ 0, V(-50 - d, 0, d), V(-1, 0, 0), V(0, 0, -1), 16, 100, 16, 116 },
		{ 100, V(-150 - d, 0, d), V(0, 0, -1), V(1, 0, 0), 0, tief, 2, tief - 2 },
		{ 100 + tief, V(-150 - d, 0, -190 - d), V(1, 0, 0), V(0, 0, 1), 0, breit, -16, breit + 16 },
		{ 100 + tief + breit, V(150 + d, 0, -190 - d), V(0, 0, 1), V(-1, 0, 0), 0, tief, 2, tief - 2 },
		{ 100 + 2 * tief + breit, V(150 + d, 0, d), V(-1, 0, 0), V(0, 0, -1), 0, 84, -16, 84 },
	}, 200 + 2 * tief + breit
end
-- alte Stuecke markieren, Tropfen bekommen nur eine zweite Farbe
local alt, tropfen = 0, 0
for _, p in Map.Gelaende:GetChildren() do
	if (p.Name == "Terrasse" or p.Name == "TerrasseGras") and not p:GetAttribute("SeitenFassung") then
		p:SetAttribute("StartFassung", "alt") alt += 1
	elseif p.Name == "Tropfen" and not p:GetAttribute("FarbeGemalt") then
		local k = math.round((p.Position.Y + p.Size.Y / 2) / 27) - 1
		for _, a in abschnitte(k) do
			local weg = (p.Position - a[2]) * V(1, 0, 1)
			local s = weg:Dot(a[3])
			if math.abs(weg:Dot(a[4]) - 1) < 0.2 and s > -3 and s < a[8] + 3 then
				p:SetAttribute("StartFarbeAlt", p:GetAttribute("StartFarbeAlt") or p.Color)
				p:SetAttribute("StartFarbeGemalt", farbe(k, a[1] + s)) tropfen += 1
				break
			end
		end
	end
end
local f = Instance.new("Folder")
f.Name = "Start_Gemalt"
local function bild(p, face, u, i, v)
	local t = Instance.new("Texture")
	t.Name, t.Face, t.Texture, t.StudsPerTileU, t.StudsPerTileV, t.OffsetStudsU, t.OffsetStudsV = "StartBild", face, "rbxassetid://" .. BILD[i + 1], 204, 168, u - i * 200 + 2, v
	t.Parent = p
	return t
end
-- Streifen u0..u1 an den 200er-Bildgrenzen teilen; vor/hinter = Tiefe vor bzw. hinter der Wandflaeche
local function streifen(name, k, a, s0, s1, y0, y1, vor, hinter)
	local u0, ende = a[1] + s0, a[1] + s1
	while u0 < ende - 0.01 do
		local i = math.clamp(math.floor(u0 / 200), 0, 5)
		local u1 = math.min(ende, (i + 1) * 200)
		local c = a[2] + a[3] * ((u0 + u1) / 2 - a[1]) + a[4] * ((vor - hinter) / 2) + V(0, (y0 + y1) / 2, 0)
		local p = Instance.new("Part")
		p.Name, p.Anchored, p.CanTouch, p.TopSurface, p.BottomSurface = name, true, false, Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		p.Size, p.CFrame = V(u1 - u0, y1 - y0, vor + hinter), CFrame.lookAt(c, c + a[4])
		p.Color, p.Material = if name == "Wand" then Color3.fromRGB(140, 92, 55) else farbe(k, (u0 + u1) / 2), Enum.Material.SmoothPlastic
		if name == "Wand" then
			bild(p, Enum.NormalId.Front, u0, i, WAND[k + 1])
		else
			bild(p, Enum.NormalId.Top, u0, i, DECKE[k + 1] + 16 - hinter)
			bild(p, Enum.NormalId.Front, u0, i, DECKE[k + 1] + 18)
		end
		p.Parent = f
		u0 = u1
	end
end
for k = 0, 2 do
	local h = 27 * (k + 1)
	local ab, gesamt = abschnitte(k)
	for _, a in ab do
		streifen("Wand", k, a, a[5], a[6], 0, h, 0, 16)
		streifen("Decke", k, a, a[7], a[8], h, h + 3, 2, 16)
	end
	-- Stirnseite der Schlucht-Stufen: fehlender Grasueberhang + Bild (zeigt erst StartWechsel)
	streifen("Decke", k, ab[1], -2, 16, h, h + 3, 2, 0)
	streifen("Decke", k, ab[5], 84, 102, h, h + 3, 2, 0)
	for _, w in Map.Seiten_Gemalt:GetChildren() do
		if w.Name == "Wand" and math.abs(w.Size.Y - h) < 0.1 and math.abs(w.Position.Z - w.Size.X / 2 - 16 * k) < 0.1 then
			for _, face in { Enum.NormalId.Left, Enum.NormalId.Right } do
				if w.CFrame:VectorToWorldSpace(Vector3.FromNormalId(face)).Z < -0.9 then
					for _, t in w:GetChildren() do if t.Name == "StartBild" then t:Destroy() end end
					local u = if w.Position.X < 0 then 0 else gesamt - 16
					bild(w, face, u, u // 200, WAND[k + 1]).Transparency = 1
				end
			end
		end
	end
end
f.Parent = lager
return ("%d alte Teile markiert, %d Tropfen, %d neue Teile"):format(alt, tropfen, #f:GetChildren())
