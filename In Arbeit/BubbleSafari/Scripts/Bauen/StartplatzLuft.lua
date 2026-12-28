-- Bubble Safari: Startplatz luftiger. Edit-Modus, nach Map.lua und EventPlatz.lua, darf mehrfach laufen. Aufruf mit "an" (Vorgabe) oder "aus" (alles wie vorher).
-- Das Waeldchen zwischen Event-Platz und Laeden wird ein einzelner Baum mit Platz drumherum; Gras und Blumen, die ineinander stehen, werden ausgeduennt.
-- Zwei Baeume und ein Pilz von der Wand (Gelaende.KesselDeko) stehen jetzt frei auf der Wiese.
-- Weggeraeumtes liegt in ServerStorage.StartplatzLager (nicht loeschen), verschobene Teile merken sich ihren Platz im Attribut AltOrt.
local WAS = ... or "an"
local SS, Map = game:GetService("ServerStorage"), workspace.Map
local wald, wiese, kessel = Map.Hub.Waeldchen, Map.Gelaende.Wiese, Map.Gelaende.KesselDeko
local lager = SS:FindFirstChild("StartplatzLager") or Instance.new("Folder")
lager.Name, lager.Parent = "StartplatzLager", SS
for _, n in { "Waeldchen", "Wiese" } do
	local h = lager:FindFirstChild(n) or Instance.new("Folder")
	h.Name, h.Parent = n, lager
	for _, p in h:GetChildren() do p.Parent = if n == "Wiese" then wiese else wald end
end
for _, o in { wald, kessel } do
	for _, p in o:GetChildren() do
		if p:GetAttribute("AltOrt") then p.CFrame = p:GetAttribute("AltOrt") p:SetAttribute("AltOrt", nil) end
	end
end
if WAS == "aus" then return "Startplatz wie vorher" end

-- 1) Waeldchen: ein Baum, ein Stein, ein Pilz, drei Buesche, alle mit Abstand
local da = {} -- was schon steht: { Ort, Radius }
local function stelle(p, x, z)
	p:SetAttribute("AltOrt", p.CFrame)
	p.CFrame = CFrame.new(x, p.Position.Y, z) * p.CFrame.Rotation
end
local PLATZ = { Baum_Rund = { { -131, -41 } }, Stein = { { -67, -19 } }, Pilz_Braun = { { -60, -43 } }, Blumenbusch = { { -64, -63 }, { -122, -31 }, { -66, -36 } } }
local n, weg = {}, 0
for _, p in wald:GetChildren() do
	n[p.Name] = (n[p.Name] or 0) + 1
	local z = PLATZ[p.Name] and PLATZ[p.Name][n[p.Name]]
	if z then stelle(p, z[1], z[2]) else p.Parent = lager.Waeldchen weg += 1 end
end
for _, w in { { "Baum_Rund", -102, -62, -82 }, { "Baum_Rund", -80, -77, -27 }, { "Pilz_Rot", -69, -57, -21 } } do -- Name, altes X an der Wand, neuer Ort
	for _, p in kessel:GetChildren() do
		if p.Name == w[1] and math.abs(p.Position.X - w[2]) < 1 and p.Position.Y < 20 and p.Position.Z > -12 and p.Position.Z < 0 then
			stelle(p, w[3], w[4])
			table.insert(da, { p.Position, math.max(p.Size.X, p.Size.Z) / 4 })
		end
	end
end
-- 2) Wiese: Blumen bleiben zuerst, Gras nur wo noch Platz ist
local RANG = { Blumenbusch = 1, Blumen = 2, Gras_A = 3, Gras_B = 3 }
local ABSTAND = { 6, 5.5, 6.5 }
local liste = {}
for _, p in wiese:GetChildren() do
	local q = p.Position
	if RANG[p.Name] and math.abs(q.X) < 93 and q.Z < 2 and q.Z > -100 then table.insert(liste, p) end
end
for _, p in wald:GetChildren() do table.insert(da, { p.Position, math.max(p.Size.X, p.Size.Z) / 2 * (if p.Name == "Baum_Rund" then 0.5 else 1) }) end
for _, p in Map.Wege.QuerwegDeko:GetChildren() do if p.Name == "Blumenbusch" then table.insert(da, { p.Position, 2 }) end end
table.sort(liste, function(a, b)
	local ra, rb = RANG[a.Name], RANG[b.Name]
	if ra ~= rb then return ra < rb end
	if a.Position.X ~= b.Position.X then return a.Position.X < b.Position.X end
	return a.Position.Z < b.Position.Z
end)
local duenn = 0
for _, p in liste do
	local eng = false
	for _, e in da do
		if ((p.Position - e[1]) * Vector3.new(1, 0, 1)).Magnitude < ABSTAND[RANG[p.Name]] + e[2] then eng = true break end
	end
	if eng then p.Parent = lager.Wiese duenn += 1 else table.insert(da, { p.Position, 0 }) end
end
return ("Startplatz: %d aus dem Waeldchen, %d von %d Pflanzen ins Lager"):format(weg, duenn, #liste)
