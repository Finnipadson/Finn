-- Alle Wege am Spawn aus einem Guss (Edit, nach Map.lua + BestenlistenBauen.lua + TrainingBauen.lua, beliebig oft).
-- Rechtecke + Kreise -> Raster (0,5 Studs) -> Pflaster, Randreihe (1 Stud, dunkler) und Bordstein (1,5) an JEDER Aussenkante.
-- Kreuzungen und Zugaenge bleiben dadurch von selbst offen. Neuer Weg = Zeile in RECHTECKE.
local PFLASTER, BORD = "rbxassetid://82459603743534", "rbxassetid://100189355436037"
local X1, X2, Z1, Z2, Q = -140, 140, -116, -20, 0.5
local RECHTECKE = { -- x1, x2, z1, z2
	{ -6, 6, -98, -28 }, -- Hauptweg
	{ -140, 140, -113, -98 }, -- Querweg vor den Gehegen
	{ 6, 124, -42, -32 }, -- zum Training
	{ 54, 118.5, -62.5, -42 }, -- Trainingsplatz
	{ -20, -6, -44, -36 }, { -20, -6, -82, -74 }, -- zu Seifenladen und Geraeteladen
	{ -101, -87, -98, -90 }, -- Winterplatz (Event), endet unter der Schneeplatte
	{ 21, 89, -91, -82 }, { 6, 21, -91, -85 }, { 48, 62, -98, -91 }, -- Bestenlisten
}
for _, cx in { -100, -28, 44, 116 } do table.insert(RECHTECKE, { cx - 5, cx + 5, -116, -113 }) end -- Eingaenge der Gehege
local KREISE = { { -32, -40, 16 }, { -34, -78, 16, -92 }, { 32, -56, 14 } } -- x, z, Radius, (kleinstes z); in 2-Stud-Stufen

local OFFEN = { { -101, -87, -90, -86 }, { -9, 9, -28, -20 } } -- hier geht es ohne Kante auf fremden Boden weiter (Schneeplatte, Wurfdeck)

local Map = workspace.Map
local Wege = Map.Wege
local NX, NZ = (X2 - X1) / Q, (Z2 - Z1) / Q
local weg = {}
local function k(i, j) return j * NX + i end
local function setze(x1, x2, z1, z2)
	for j = math.max(0, (z1 - Z1) / Q), math.min(NZ, (z2 - Z1) / Q) - 1 do
		for i = math.max(0, (x1 - X1) / Q), math.min(NX, (x2 - X1) / Q) - 1 do weg[k(i, j)] = true end
	end
end
for _, r in RECHTECKE do setze(r[1], r[2], r[3], r[4]) end
for _, c in KREISE do
	for a = -c[3], c[3] - 2, 2 do
		for b = -c[3], c[3] - 2, 2 do
			if (a + 1) ^ 2 + (b + 1) ^ 2 <= c[3] ^ 2 and c[2] + b >= (c[4] or Z1) then setze(c[1] + a, c[1] + a + 2, c[2] + b, c[2] + b + 2) end
		end
	end
end
-- schmale Grasritzen (unter 4 Studs) zwischen zwei Wegen schliessen
for _, quer in { true, false } do
	local A, B = if quer then NZ else NX, if quer then NX else NZ
	for a = 0, A - 1 do
		local letzte
		for b = 0, B - 1 do
			local id = if quer then k(b, a) else k(a, b)
			if weg[id] then
				if letzte and b - letzte > 1 and b - letzte - 1 < 8 then
					for c = letzte + 1, b - 1 do weg[if quer then k(c, a) else k(a, c)] = true end
				end
				letzte = b
			end
		end
	end
end
local function istWeg(i, j) -- ausserhalb des Rasters (Talwand, Wurfdeck, Gehege) = wie der Rand selbst: dort keine Kante
	return weg[k(math.clamp(i, 0, NX - 1), math.clamp(j, 0, NZ - 1))] == true
end
local function nah(i, j, d)
	for b = -d, d do for a = -d, d do if istWeg(i + a, j + b) then return true end end end
	return false
end
local offen = {}
for _, r in OFFEN do
	for j = (r[3] - Z1) / Q, (r[4] - Z1) / Q - 1 do for i = (r[1] - X1) / Q, (r[2] - X1) / Q - 1 do offen[k(i, j)] = true end end
end
local function nichts(i, j) -- Randreihe nur dort, wo wirklich Wiese anfaengt
	for b = -2, 2 do for a = -2, 2 do if not istWeg(i + a, j + b) and not offen[k(i + a, j + b)] then return true end end end
	return false
end
local art = {} -- 1 Pflaster, 2 Randreihe, 3 Bordstein
for j = 0, NZ - 1 do
	for i = 0, NX - 1 do
		local id = k(i, j)
		if weg[id] then art[id] = if nichts(i, j) then 2 else 1
		elseif not offen[id] and nah(i, j, 3) then art[id] = 3 end
	end
	if j % 20 == 0 then task.wait() end
end
_G.wegArt = function(x, z) local i, j = math.floor((x - X1) / Q), math.floor((z - Z1) / Q) return if i < 0 or j < 0 or i >= NX or j >= NZ then nil else art[k(i, j)] end

local netz = Instance.new("Folder")
netz.Name = "Netz"
local function stein(name, x1, x2, z1, z2, hoch, farbe)
	local p = Instance.new("Part")
	local lx, lz = x2 - x1, z2 - z1
	local laengs = name ~= "Pflaster" and lz > lx -- Laeufe in Z drehen, damit die Fugen immer quer zur Kante liegen
	p.Name, p.Anchored, p.Material, p.Color = name, true, Enum.Material.SmoothPlastic, farbe
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Size = if laengs then Vector3.new(lz, hoch, lx) else Vector3.new(lx, hoch, lz)
	p.CFrame = CFrame.new((x1 + x2) / 2, hoch / 2, (z1 + z2) / 2) * CFrame.Angles(0, if laengs then math.pi / 2 else 0, 0)
	p.CastShadow = false
	p.Parent = netz
	return p
end
local function bild(p, id, flaeche, kachel, ou, ov, ton)
	local t = Instance.new("Texture")
	t.Texture, t.Face, t.StudsPerTileU, t.StudsPerTileV, t.OffsetStudsU, t.OffsetStudsV = id, flaeche, kachel, kachel, ou, ov
	if ton then t.Color3 = ton end
	t.Parent = p
end
local N = Enum.NormalId
local fertig, zahl = {}, { 0, 0, 0 }
for j = 0, NZ - 1 do
	for i = 0, NX - 1 do
		local id = k(i, j)
		local a = art[id]
		if a and not fertig[id] then
			local w, h = 1, 1
			while i + w < NX and art[id + w] == a and not fertig[id + w] do w += 1 end
			while j + h < NZ do
				local ok = true
				for c = 0, w - 1 do local q = k(i + c, j + h) if art[q] ~= a or fertig[q] then ok = false break end end
				if not ok then break end
				h += 1
			end
			for b = 0, h - 1 do for c = 0, w - 1 do fertig[k(i + c, j + b)] = true end end
			zahl[a] += 1
			local x1, x2, z1, z2 = X1 + i * Q, X1 + (i + w) * Q, Z1 + j * Q, Z1 + (j + h) * Q
			if a == 1 then
				bild(stein("Pflaster", x1, x2, z1, z2, 0.4, Color3.fromRGB(190, 172, 140)), PFLASTER, N.Top, 8, (X2 - x2) % 8, (Z2 - z2) % 8) -- Muster laeuft ueber alle Stuecke weiter (Oberseite zaehlt ab der +X/+Z-Kante)
			elseif a == 2 then
				bild(stein("Randreihe", x1, x2, z1, z2, 0.45, Color3.fromRGB(150, 130, 100)), BORD, N.Top, 2, 0, 0, Color3.fromRGB(235, 205, 160))
			else
				local p = stein("Bordstein", x1, x2, z1, z2, 0.75, Color3.fromRGB(160, 154, 142))
				for _, f in { N.Top, N.Front, N.Back, N.Left, N.Right } do bild(p, BORD, f, 3, 0, 0) end
			end
		end
	end
end
for _, p in Wege:GetChildren() do if p.Name ~= "QuerwegDeko" then p:Destroy() end end
netz.Parent = Wege

-- ===== Gruenstreifen am Querweg (z -96,5..-92,5) und Pflanzen von den Wegen raeumen =====
local function grund(p) -- halbe Grundflaeche in Weltachsen
	local c, s = p.CFrame, p.Size
	return (math.abs(c.RightVector.X) * s.X + math.abs(c.UpVector.X) * s.Y + math.abs(c.LookVector.X) * s.Z) / 2, (math.abs(c.RightVector.Z) * s.X + math.abs(c.UpVector.Z) * s.Y + math.abs(c.LookVector.Z) * s.Z) / 2
end
local function schrumpfen(p, f) -- Fuss bleibt am Boden
	p.CFrame -= Vector3.new(0, p.Size.Y * (1 - f) / 2, 0)
	p.Size *= f
end
for _, p in Wege.QuerwegDeko:GetChildren() do
	local function nachZ(z) p.CFrame += Vector3.new(0, 0, z - p.Position.Z) end
	if p.Name == "Laterne" or p.Name == "Lampe" then nachZ(-94.9)
	elseif p.Name == "Bank" then nachZ(-94.6)
	elseif p.Name == "Trog" or p.Name == "Blumenbusch" then
		local _, hz = grund(p)
		if hz > 2 then schrumpfen(p, 2 / hz) end
		nachZ(-94.5)
	end
end
local fest = {}
for _, p in Map.Hub:GetDescendants() do
	if p:IsA("BasePart") and p.Position.Y - p.Size.Y / 2 < 2 and p.Transparency < 1 then local hx, hz = grund(p) table.insert(fest, { p.Position.X, p.Position.Z, hx, hz }) end
end
for _, p in Wege.QuerwegDeko:GetChildren() do local hx, hz = grund(p) table.insert(fest, { p.Position.X, p.Position.Z, hx, hz }) end
local KERN = 0.85
local function frei(x, z, hx, hz)
	for a = -1, 1, 0.25 do for b = -1, 1, 0.25 do if _G.wegArt(x + a * hx, z + b * hz) then return false end end end
	for _, f in fest do if math.abs(x - f[1]) < hx + f[3] and math.abs(z - f[2]) < hz + f[4] then return false end end
	return true
end
local verschoben, kleiner, weggelassen = 0, 0, 0
local pflanzen = {}
for _, o in { Map.Gelaende.Wiese, Map.Gelaende.KesselDeko } do
	for _, p in o:GetChildren() do
		if p:IsA("BasePart") and (p.Name:find("^Blumen") or p.Name:find("^Gras_") or p.Name == "Klee" or p.Name == "Kiesel" or p.Name == "Pilz_Braun") and p.Position.Y < 3 and p.Position.Z > Z1 and p.Position.Z < Z2 and math.abs(p.Position.X) < 140 then table.insert(pflanzen, p) end
	end
end
for _, p in pflanzen do
	local hx, hz = grund(p) hx, hz = hx * KERN, hz * KERN
	local x, z = p.Position.X, p.Position.Z
	local aufWeg = false
	for a = -1, 1, 0.25 do for b = -1, 1, 0.25 do if _G.wegArt(x + a * hx, z + b * hz) then aufWeg = true end end end
	if aufWeg then
		local ziel
		for _, f in { 1, 0.75, 0.55 } do
			for r = 0, 7, 0.5 do
				for w = 0, 345, 15 do
					local nx, nz = x + math.cos(math.rad(w)) * r, z + math.sin(math.rad(w)) * r
					if frei(nx, nz, hx * f, hz * f) then ziel = { nx, nz, f } break end
				end
				if ziel then break end
			end
			if ziel then break end
		end
		if ziel then
			if ziel[3] < 1 then schrumpfen(p, ziel[3]) kleiner += 1 end
			p.CFrame += Vector3.new(ziel[1] - x, 0, ziel[2] - z)
			verschoben += 1
			table.insert(fest, { ziel[1], ziel[2], hx * ziel[3], hz * ziel[3] })
		else
			p:Destroy() weggelassen += 1
		end
	end
end
return ("Pflaster %d, Randreihe %d, Bordstein %d | Pflanzen verschoben %d, davon kleiner %d, entfernt %d"):format(zahl[1], zahl[2], zahl[3], verschoben, kleiner, weggelassen)
