-- Bubble Safari: Blumenwiese neu (22.12.2026, Probe): drei Orte statt einer gleichfoermigen Schlucht. Edit-Modus, nach Map.lua.
--   z  64-235  Bauernhof (links offen: Windmuehle, Scheune, Felder; rechts Obsthuegel)
--   z 235-400  Sonnenblumenfeld (rechts offen, links Felswand mit Riesenblumen)
--   z 400-600  Kirschsee (links offen: See + grosser Wasserfall, rechts Kirschterrassen), ab z 550 erste Pilze
--   Engstellen bei z 236 (Haengebruecke) und z 400 (Felsbogen). "links" = negatives x.
-- Die alte Wiese wird nur ins Lager gelegt (ServerStorage.WieseLager) -> zurueck mit Bauen/WieseWechsel.lua ("alt").
-- Regeln: |x| < 16 frei, |x| < 40 nur Flaches; Blase fliegt bis y ~31, Kamera bis ~45 -> alles ueber der Schlucht ab y 55.
local rng = Random.new(77)
local V, CF, W = Vector3.new, CFrame.new, CFrame.Angles
local rad, pi, floor, abs = math.rad, math.pi, math.floor, math.abs
local function rgb(r, g, b) return Color3.fromRGB(r, g, b) end
local SS, CS = game:GetService("ServerStorage"), game:GetService("CollectionService")
local Map = workspace.Map
local Gel, Wiese = Map.Gelaende, Map.Tal.Wiese
local DEKO = SS.BS_Deko
local Z0, Z1, SB, RAUS = 64, 600, 50, 210 -- Baubereich
local GRUEN = { rgb(86, 200, 60), rgb(70, 180, 50), rgb(110, 215, 75) }
local ERDE = rgb(140, 92, 55)

-- ---------- alte Wiese markieren, Reste nachbauen ----------
local function marke(o, fassung, heim) o:SetAttribute("WieseFassung", fassung) o:SetAttribute("WieseHeim", heim) end
for _, ort in { SS:FindFirstChild("WieseLager"), Gel, Wiese } do -- frueheren Probebau entfernen
	for _, c in ort:GetChildren() do if c:GetAttribute("WieseFassung") == "neu" then c:Destroy() end end
end
local rest = Instance.new("Folder")
rest.Name = "WieseRest"
marke(rest, "neu", "Gelaende")
local alte = {}
local quellen = Gel:GetChildren()
local lager = SS:FindFirstChild("WieseLager")
if lager then for _, c in lager:GetChildren() do if string.find(c:GetAttribute("WieseFassung") or "", "alt") then table.insert(alte, c) end end end
do
	for _, p in quellen do
		if string.find(p:GetAttribute("WieseFassung") or "", "alt") then table.insert(alte, p)
		elseif p:IsA("BasePart") then
			local a, b = p.Position.Z - p.Size.Z / 2, p.Position.Z + p.Size.Z / 2
			local ax = abs(p.Position.X)
			local n = p.Name
			if (n == "Terrasse" or n == "TerrasseGras" or n == "Tropfen") and ax < 98 and a >= -0.5 and b <= Z1 + 0.5 and b > Z0 + 1 then
				marke(p, "alt", "Gelaende") table.insert(alte, p)
			elseif (n == "Hochebene" or n == "HochGras") and ax > 98 and a > 40 and a < Z1 and b > 2000 then -- Teile sind hoechstens 2048 lang (Roblox): dieses reicht real von z 200 bis 2248
				marke(p, "alt", "Gelaende") table.insert(alte, p)
			end
		end
	end
	for _, n in { "Deko", "BodenDeko", "Landmarke", "Boden" } do local o = Wiese:FindFirstChild(n) if o then marke(o, "alt", "Tal/Wiese") end end
end
for _, p in alte do -- Stuecke, die ueber den Baubereich hinausragen, ausserhalb weiterfuehren
	if p:IsA("BasePart") then
		local a, b = p.Position.Z - p.Size.Z / 2, p.Position.Z + p.Size.Z / 2
		if b > 2000 then b = 2400 end -- Luecke bis zur Wueste gleich mit schliessen
		for _, r in { { a, math.min(b, Z0) }, { math.max(a, Z1), b } } do
			if r[2] - r[1] > 0.1 then
				local c = p:Clone()
				c:SetAttribute("WieseFassung", nil)
				c.Size = V(p.Size.X, p.Size.Y, r[2] - r[1])
				c.CFrame = CF(p.Position.X, p.Position.Y, (r[1] + r[2]) / 2)
				c.Parent = rest
			end
		end
	end
end

-- ---------- Bauhelfer ----------
local function neuOrdner(name)
	local f = Instance.new("Folder")
	f.Name = name
	marke(f, "neu", "Tal/Wiese")
	return f
end
local F = { Boden = neuOrdner("Boden_Neu"), Land = neuOrdner("Land"), Hof = neuOrdner("Bauernhof"), Blumen = neuOrdner("Sonnenblumenfeld"), See = neuOrdner("Kirschsee"), Deko = neuOrdner("Pflanzen") }
local function B(f, cf, size, farbe, mat, extra)
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Size, p.CFrame, p.Color, p.Material = size, cf, farbe, mat or Enum.Material.SmoothPlastic
	if extra then for k, v in extra do p[k] = v end end
	p.Parent = f
	return p
end
local function noppen(p) p.Material, p.TopSurface = Enum.Material.Plastic, Enum.SurfaceType.Studs return p end
local function mesh(name, f, pos, skala, yaw)
	local b = DEKO[name]:Clone()
	b.Size *= skala
	b.CFrame = CF(pos + V(0, b.Size.Y / 2 - 0.2, 0)) * W(0, yaw or rng:NextNumber(0, 2 * pi), 0)
	b.CanCollide, b.CanQuery, b.CanTouch = false, false, false
	b.Parent = f
	return b
end
local function zufall(t) return t[rng:NextInteger(1, #t)] end
local function erdTextur(p)
	for _, face in { Enum.NormalId.Front, Enum.NormalId.Back, Enum.NormalId.Left, Enum.NormalId.Right } do
		local t = Instance.new("Texture")
		t.Name, t.Texture, t.Face, t.StudsPerTileU, t.StudsPerTileV = "ErdTextur", "rbxassetid://116301489467986", face, 16, 32
		t.Parent = p
	end
end

-- ---------- Boden: ein Stueck, damit die Textur durchlaeuft ----------
do
	local p = B(F.Boden, CF(0, -0.5, Z1 / 2), V(RAUS * 2, 1, Z1), rgb(90, 165, 62), nil, { Name = "Boden", CanCollide = true, CanQuery = true })
	local t = Instance.new("Texture")
	t.Name, t.Texture, t.Face, t.StudsPerTileU, t.StudsPerTileV = "BodenTextur", "rbxassetid://121003572586762", Enum.NormalId.Top, 24, 24
	t.Parent = p
end

-- ---------- Landschaft: Hoehen auf einem 8er-Raster ----------
local C = 8
local function stufe(d, liste) -- liste = { {ab d, hoehe}, ... }
	local h = 0
	for _, s in liste do if d >= s[1] then h = s[2] end end
	return h
end
local PROFIL = {
	{ bis = 235, [-1] = { { 92, 9 }, { 102, 18 }, { 112, 36 }, { 124, 54 }, { 138, 72 } }, [1] = { { 5, 9 }, { 30, 18 }, { 56, 27 }, { 80, 45 }, { 104, 54 }, { 128, 72 } } },
	{ bis = 400, [-1] = { { 3, 18 }, { 11, 45 }, { 34, 63 }, { 90, 72 } }, [1] = { { 70, 9 }, { 84, 18 }, { 98, 36 }, { 112, 54 }, { 132, 72 } } },
	{ bis = 999, [-1] = { { 108, 27 }, { 116, 72 } }, [1] = { { 4, 9 }, { 22, 27 }, { 46, 36 }, { 66, 54 }, { 92, 63 }, { 120, 72 } } },
}
local ENGE = { { 236, 60 }, { 400, 54 } }
local function hoeheRoh(s, d, z)
	if s < 0 and z > 448 and z < 528 then return if d < 112 then 0 else 72 end -- glatte Wand fuer die Wasserfaelle
	local dd = d + 9 * math.noise(z / 34, s * 7.3, d / 90) + 4 * math.noise(z / 13, s * 3.1)
	local pr = PROFIL[1]
	for _, q in PROFIL do pr = q if z < q.bis then break end end
	local h = stufe(dd, pr[s])
	for _, e in ENGE do -- Bergruecken rechts und links der Engstelle
		local w = abs(z - e[1])
		if d > 2 then
			if w < 13 then h = math.max(h, if d > 60 then 72 else 63)
			elseif w < 22 and d > 8 then h = math.max(h, 45)
			elseif w < 30 and d > 20 then h = math.max(h, 18) end
		end
	end
	if z > 584 then h = math.max(h, if dd > 60 then 72 elseif dd > 26 then 36 else h) elseif z > 570 and dd > 90 then h = math.max(h, 54) end -- Anschluss Pilzwald
	if z < 80 then h = math.max(h, if dd > 96 then 72 elseif dd > 60 then 27 else h) end
	return h
end
local H = { [-1] = {}, [1] = {} }
local NX, NZ = (RAUS - SB) / C, (Z1 - Z0) / C
for _, s in { -1, 1 } do
	for i = 0, NX - 1 do
		H[s][i] = {}
		for k = 0, NZ - 1 do H[s][i][k] = hoeheRoh(s, (i + 0.5) * C, Z0 + (k + 0.5) * C) end
	end
end
local function oben(x, z) -- Oberflaeche an einer Stelle
	local d = abs(x) - SB
	if d < 0 or z < Z0 or z >= Z1 then return 0 end
	local h = H[if x < 0 then -1 else 1][math.min(floor(d / C), NX - 1)][floor((z - Z0) / C)]
	return if h > 0 then h + 3 else 0
end
local function flaechen(s, maxX, maxZ, tu) -- gleiche Hoehen zu Rechtecken zusammenfassen
	local weg = {}
	for i = 0, NX - 1 do weg[i] = {} end
	for i = 0, NX - 1 do
		for k = 0, NZ - 1 do
			local h = H[s][i][k]
			if h > 0 and not weg[i][k] then
				local kb = k
				while kb + 1 < NZ and kb + 1 - k < maxZ and H[s][i][kb + 1] == h and not weg[i][kb + 1] do kb += 1 end
				local ib = i
				while ib + 1 < NX and ib + 1 - i < maxX do
					local ok = true
					for q = k, kb do if H[s][ib + 1][q] ~= h or weg[ib + 1][q] then ok = false break end end
					if not ok then break end
					ib += 1
				end
				for a = i, ib do for q = k, kb do weg[a][q] = true end end
				tu(h, i, ib, k, kb)
			end
		end
	end
end
for _, s in { -1, 1 } do
	flaechen(s, 99, 99, function(h, i, ib, k, kb)
		local b, l = (ib - i + 1) * C, (kb - k + 1) * C
		erdTextur(B(F.Land, CF(s * (SB + i * C + b / 2), h / 2, Z0 + k * C + l / 2), V(b, h, l), ERDE))
	end)
	flaechen(s, 3, 4, function(h, i, ib, k, kb)
		local b, l = (ib - i + 1) * C, (kb - k + 1) * C
		local farbe = zufall(GRUEN)
		noppen(B(F.Land, CF(s * (SB + i * C + b / 2), h + 1.5, Z0 + k * C + l / 2), V(b, 3, l), farbe))
		local q = k
		while q <= kb do -- Ueberhang zur Schlucht, wo es davor tiefer ist
			local function tief(n) return n <= kb and (if i > 0 then H[s][i - 1][n] else 0) < h end
			if tief(q) then
				local e = q
				while tief(e + 1) do e += 1 end
				local len = (e - q + 1) * C
				local x = s * (SB + i * C - 1)
				noppen(B(F.Land, CF(x, h + 1.5, Z0 + q * C + len / 2), V(2, 3, len), farbe))
				for m = 0, len / 4 - 1 do
					if rng:NextNumber() < 0.45 then
						local lh = rng:NextInteger(1, 3) * 1.5
						B(F.Land, CF(x, h - lh / 2, Z0 + q * C + m * 4 + 2), V(2, lh, 2), farbe)
					end
				end
				q = e
			end
			q += 1
		end
	end)
	task.wait()
end

-- ---------- Bausteine fuer Gebaeude ----------
local HOLZ, HOLZ2, HOLZD = rgb(150, 100, 58), rgb(134, 88, 50), rgb(96, 62, 38)
local WEISS, CREME, STEIN, STEIN2 = rgb(250, 246, 236), rgb(232, 204, 158), rgb(150, 148, 145), rgb(128, 126, 126)
local ROT, ROT2, STROH = rgb(200, 52, 42), rgb(182, 44, 38), rgb(240, 200, 85)
local function blick(pos, nach) return CFrame.lookAt(pos, V(nach.X, pos.Y, nach.Z)) end -- Vorderseite = -Z
local function neon(f, cf, size) return B(f, cf, size, rgb(255, 214, 120), Enum.Material.Neon) end
local function fenster(f, cf, b, h) -- cf: Mitte auf der Wand, -Z nach aussen
	neon(f, cf, V(b, h, 0.3))
	B(f, cf * CF(0, 0, -0.2), V(0.4, h, 0.3), WEISS)
	B(f, cf * CF(0, 0, -0.2), V(b, 0.4, 0.3), WEISS)
	for _, o in { -1, 1 } do
		B(f, cf * CF(o * (b / 2 + 0.3), 0, -0.2), V(0.6, h + 1.2, 0.6), WEISS)
		B(f, cf * CF(0, o * (h / 2 + 0.3), -0.2), V(b, 0.6, 0.6), WEISS)
	end
end
local function dach(f, cf, b, t, stufen, dy, farben, einzug) -- Stufendach, First entlang Z
	for i = 0, stufen - 1 do
		local breit = b - i * einzug * 2
		if breit < 1 then break end
		noppen(B(f, cf * CF(0, dy * (i + 0.5), 0), V(breit, dy, t - (i % 2) * 0.6), farben[i % #farben + 1]))
	end
end

local function windmuehle(pos, nach)
	local f = Instance.new("Model") f.Name = "Windmuehle" f.Parent = F.Hof
	local c = blick(pos, nach)
	B(f, c * CF(0, 2, 0), V(19, 4, 19), STEIN) B(f, c * CF(0, 4.5, 0), V(17.5, 1, 17.5), STEIN2)
	local y = 5
	for i = 0, 6 do -- nach oben schmaler, jede zweite Lage gedreht = fast rund
		local b = 16 - i * 1.15
		B(f, c * CF(0, y + 2.5, 0), V(b, 5, b), if i % 2 == 0 then CREME else rgb(220, 188, 140))
		B(f, c * CF(0, y + 2.5, 0) * W(0, rad(45), 0), V(b * 0.96, 4.8, b * 0.96), if i % 2 == 0 then rgb(226, 196, 148) else CREME)
		y += 5
	end
	for i = 0, 7 do -- Balkon
		local w = c * CF(0, 17, 0) * W(0, rad(45 * i), 0)
		B(f, w * CF(0, (i % 2) * 0.12, -9), V(7.4, 0.8, 3.4), if i % 2 == 0 then HOLZ else HOLZ2)
		B(f, w * CF(0, 2.6, -10.4), V(7.4, 0.5, 0.5), HOLZD) B(f, w * CF(3.4, 1.4, -10.4), V(0.6, 2.6, 0.6), HOLZD)
	end
	dach(f, c * CF(0, 40, 0), 12, 13, 5, 1.8, { ROT, ROT2 }, 1.1)
	B(f, c * CF(0, 6.5, -8.3), V(5.5, 8, 1), HOLZD) B(f, c * CF(0, 6, -8.9), V(4.3, 7, 0.5), HOLZ) B(f, c * CF(1.3, 6, -9.3), V(0.5, 0.8, 0.4), rgb(255, 205, 70))
	fenster(f, c * CF(0, 24.5, -6.7), 3, 3.4) fenster(f, c * CF(0, 13.5, -7.8), 2.6, 2.6)
	B(f, c * CF(0, 37, -7), V(2.4, 2.4, 6), HOLZD)
	local r = Instance.new("Model") r.Name = "Fluegel"
	local n = c * CF(0, 37, -10.5)
	local nabe = B(r, n, V(3, 3, 1.6), rgb(255, 205, 70)) r.PrimaryPart = nabe
	for i = 0, 3 do
		local a = n * W(0, 0, rad(90 * i + 20))
		B(r, a * CF(0, 10.5, 0), V(0.9, 19, 0.8), HOLZD)
		for k = 0, 3 do B(r, a * CF(2.3, 5.4 + k * 4, 0.1), V(3.8, 3.6, 0.35), if (k + i) % 2 == 0 then WEISS else rgb(235, 70, 60)) end
		B(r, a * CF(4.4, 11.4, 0), V(0.5, 16, 0.6), HOLZ)
	end
	r:SetAttribute("Tempo", 28) CS:AddTag(r, "WeltDreh")
	r.Parent = f
end

local function scheune(pos, nach)
	local f = Instance.new("Model") f.Name = "Scheune" f.Parent = F.Hof
	local c = blick(pos, nach)
	local b, t, h = 26, 34, 15
	B(f, c * CF(0, 1, 0), V(b + 1.6, 2, t + 1.6), STEIN)
	B(f, c * CF(0, 2 + h / 2, 0), V(b - 1, h, t - 1), ROT2)
	for i = 0, 12 do -- senkrechte Bretter vorn und an den Seiten
		local x = -b / 2 + 1 + i * 2
		B(f, c * CF(x, 2 + h / 2, -t / 2), V(1.9, h, 1), if i % 2 == 0 then ROT else ROT2)
	end
	for i = 0, 16 do for _, s in { -1, 1 } do B(f, c * CF(s * b / 2, 2 + h / 2, -t / 2 + 1 + i * 2), V(1, h, 1.9), if i % 2 == 0 then ROT else ROT2) end end
	local lagen = { { 26, 3 }, { 24, 3 }, { 21, 2.4 }, { 17, 2.4 }, { 12, 2 }, { 7, 1.8 } } -- Knickdach: Giebel rot, Rand dunkel
	local y = 2 + h
	for i, l in lagen do
		B(f, c * CF(0, y + l[2] / 2, 0), V(l[1], l[2], t), if i % 2 == 0 then ROT else ROT2)
		for _, s in { -1, 1 } do noppen(B(f, c * CF(s * (l[1] / 2 + 0.7), y + l[2] / 2 + 0.3, 0), V(3.4, l[2], t + 3), if i % 2 == 0 then rgb(88, 76, 84) else rgb(104, 90, 98))) end
		y += l[2]
	end
	noppen(B(f, c * CF(0, y + 0.5, 0), V(7, 1.2, t + 3), rgb(88, 76, 84)))
	for _, s in { -1, 1 } do B(f, c * CF(s * b / 2, 2 + h / 2, -t / 2 - 0.4), V(1.4, h, 1.4), WEISS) end
	B(f, c * CF(0, 2 + h, -t / 2 - 0.5), V(b + 1, 1.2, 1.2), WEISS)
	for _, s in { -1, 1 } do -- Tor mit weissem X
		local m = c * CF(s * 4, 7.2, -t / 2 - 0.8)
		B(f, m, V(7.6, 10.4, 0.6), rgb(165, 38, 34))
		for _, o in { -1, 1 } do B(f, m * CF(0, o * 4.7, -0.4), V(7.6, 1, 0.5), WEISS) B(f, m * CF(o * 3.3, 0, -0.4), V(1, 10.4, 0.5), WEISS) B(f, m * CF(0, 0, -0.4) * W(0, 0, rad(o * 34)), V(0.9, 10.5, 0.4), WEISS) end
	end
	local l = c * CF(0, 22.3, -t / 2 - 0.4) -- Heuluke
	B(f, l, V(6.6, 6.2, 0.8), WEISS) B(f, l * CF(0, 0, -0.3), V(5.2, 4.8, 0.6), rgb(60, 32, 26))
	B(f, l * CF(0, -1.4, -0.8), V(5, 2.2, 1.6), STROH) B(f, l * CF(0.8, 0, -0.6), V(2.6, 1.4, 1.2), rgb(226, 182, 66))
	for _, z in { -8, 4 } do for _, s in { -1, 1 } do fenster(f, c * CF(s * (b / 2 + 0.5), 10, z) * W(0, rad(-90 * s), 0), 4, 4) end end
	-- Silo daneben
	local q = c * CF(20, 0, 6)
	for i = 0, 5 do for k = 0, 1 do B(f, q * CF(0, 2.5 + i * 5, 0) * W(0, rad(45 * k), 0), V(10, 5 - k * 0.2, 10), if i % 2 == 0 then rgb(196, 204, 214) else rgb(176, 184, 196)) end end
	for i = 0, 3 do noppen(B(f, q * CF(0, 31 + i * 1.6, 0), V(12 - i * 3, 1.6, 12 - i * 3), if i % 2 == 0 then ROT else ROT2)) end
end

local function haus(f, pos, nach, wand, dachF)
	local c = blick(pos, nach)
	B(f, c * CF(0, 0.8, 0), V(13, 1.6, 12), STEIN)
	B(f, c * CF(0, 5.4, 0), V(12, 8, 11), wand)
	for _, x in { -1, 1 } do for _, z in { -1, 1 } do B(f, c * CF(x * 6, 5.4, z * 5.5), V(1.2, 8, 1.2), HOLZD) end end
	for i = 0, 3 do B(f, c * CF(0, 10 + i * 1.6, 0), V(11 - i * 3, 1.6, 11), wand) end
	for i = 0, 4 do for _, s in { -1, 1 } do noppen(B(f, c * CF(s * (6.8 - i * 1.5), 9.9 + i * 1.6, 0), V(2.6, 1.6, 14), dachF[i % 2 + 1])) end end
	noppen(B(f, c * CF(0, 17.6, 0), V(2.2, 1.2, 14.4), dachF[1]))
	B(f, c * CF(-2.4, 4.6, -5.7), V(3.6, 6.2, 0.6), HOLZ) fenster(f, c * CF(2.8, 5.8, -5.7), 2.8, 2.8)
	B(f, c * CF(3.6, 17, 2.5), V(2.2, 5, 2.2), STEIN2)
end
local function heuballen(f, pos, yaw)
	local c = CF(pos + V(0, 2.2, 0)) * W(0, yaw, 0)
	for k = 0, 1 do B(f, c * W(rad(45 * k), 0, 0), V(5 - k * 0.2, 4.4, 4.4), if k == 0 then STROH else rgb(228, 186, 70)) end
	for _, o in { -1, 1 } do B(f, c * CF(o * 1.4, 0, 0), V(0.4, 4.7, 4.7), rgb(190, 60, 50)) end
end
local function gaensebluemchen(f, pos, h, farbe, mitte, kippe)
	local g = h / 60
	for i = 0, 5 do noppen(B(f, CF(pos + V(math.sin(i * 0.5) * 2 * g, h * (i + 0.5) / 6, 0)), V(4 * g, h / 6, 4 * g), if i % 2 == 0 then rgb(70, 160, 60) else rgb(84, 176, 66))) end
	for _, s in { -1, 1 } do B(f, CF(pos + V(s * 5 * g, h * (0.35 + 0.08 * s), 0)) * W(0, 0, rad(s * 24)), V(11 * g, 1.2 * g, 5 * g), rgb(96, 190, 72)) end
	local c = CF(pos + V(math.sin(3) * 2 * g, h, 0)) * W(kippe or 0, 0, 0)
	for i = 0, 11 do B(f, c * W(0, i / 12 * 2 * pi, 0) * CF(0, (i % 2) * 0.5 * g, 11.5 * g) * W(rad(-10), 0, 0), V(6 * g, 1.6 * g, 15 * g), if i % 2 == 0 then farbe else farbe:Lerp(rgb(255, 255, 255), 0.25)) end
	noppen(B(f, c * CF(0, 1.2 * g, 0), V(12 * g, 4 * g, 12 * g), mitte)) noppen(B(f, c * CF(0, 1.4 * g, 0) * W(0, rad(45), 0), V(11 * g, 4 * g, 11 * g), mitte))
end
local function partikel(f, cf, size, cfg)
	local e = Instance.new("ParticleEmitter")
	e.Shape = Enum.ParticleEmitterShape.Box
	for k, v in cfg do e[k] = v end
	e.Parent = B(f, cf, size, rgb(255, 255, 255), nil, { Name = "Partikel", Transparency = 1 })
end
local function zaunReihe(f, x1, z1, x2, z2)
	local a, b = V(x1, 0, z1), V(x2, 0, z2)
	local n = math.max(1, math.round((b - a).Magnitude / 8))
	local yaw = math.atan2(-(b - a).Z, (b - a).X)
	for i = 0, n - 1 do local p = a:Lerp(b, (i + 0.5) / n) mesh("Zaun", f, V(p.X, oben(p.X, p.Z), p.Z), (b - a).Magnitude / n / 8, yaw) end
end

-- ---------- 1. Bauernhof ----------
windmuehle(V(-86, 0, 122), V(0, 0, 60))
scheune(V(-104, 0, 186), V(-10, 0, 120))
do
	local f = F.Hof
	local function acker(x1, x2, z1, z2, reihe) -- Furchen entlang z
		B(f, CF((x1 + x2) / 2, 0.15, (z1 + z2) / 2), V(x2 - x1, 0.3, z2 - z1), rgb(112, 72, 44))
		for x = x1 + 2, x2 - 2, 4 do
			B(f, CF(x, 0.5, (z1 + z2) / 2), V(2.4, 0.8, z2 - z1 - 1), rgb(134, 88, 54))
			reihe(x)
		end
	end
	acker(-78, -54, 84, 116, function(x) -- Weizen
		for z = 85.5, 114, 2.4 do
			for _, o in { -0.9, 0.9 } do -- Halm + dicke Aehre
				local h, px, pz = rng:NextNumber(2.8, 4.2), x + o, z + rng:NextNumber(-0.5, 0.5)
				B(f, CF(px, h / 2 + 0.7, pz), V(0.6, h, 0.6), rgb(196, 176, 70))
				B(f, CF(px, h + 1.6, pz) * W(rng:NextNumber(-0.2, 0.2), rng:NextNumber(0, 1), 0.15), V(1.3, 2.6, 1.3), zufall({ rgb(232, 178, 58), rgb(244, 196, 78), rgb(220, 160, 48) }))
			end
		end
	end)
	acker(-74, -54, 150, 178, function(x) -- Kohl und Kuerbisse
		local k = ((x + 74) // 4) % 2 == 0
		for z = 153, 176, 4.5 do
			if k then
				B(f, CF(x, 1.7, z), V(2.8, 1.8, 2.8), rgb(110, 200, 90)) B(f, CF(x, 2.2, z) * W(0, 0.78, 0), V(2.4, 1.8, 2.4), rgb(170, 230, 130))
			else
				B(f, CF(x, 1.9, z), V(3.2, 2.2, 2.6), rgb(240, 130, 35)) B(f, CF(x, 1.9, z) * W(0, 0.78, 0), V(2.8, 2, 2.8), rgb(252, 150, 50)) B(f, CF(x, 3.3, z), V(0.6, 1, 0.6), rgb(80, 130, 50))
			end
		end
	end)
	-- Vogelscheuche
	local v = CF(-51, 0, 133) * W(0, rad(150), 0)
	B(f, v * CF(0, 4, 0), V(0.8, 8, 0.8), HOLZD) B(f, v * CF(0, 6.6, 0), V(8.5, 0.8, 0.8), HOLZD)
	B(f, v * CF(0, 6, 0), V(3, 4, 1.8), rgb(60, 110, 200)) for _, s in { -1, 1 } do B(f, v * CF(s * 2.7, 6.6, 0), V(2.6, 1.6, 1.6), rgb(210, 70, 60)) B(f, v * CF(s * 4.4, 6.5, 0), V(1, 1, 1), STROH) end
	B(f, v * CF(0, 9.4, 0), V(2.6, 2.6, 2.6), rgb(245, 220, 150)) for _, s in { -0.6, 0.6 } do B(f, v * CF(s, 9.7, -1.35), V(0.5, 0.6, 0.2), rgb(40, 30, 30)) end
	B(f, v * CF(0, 10.9, 0), V(4.4, 0.6, 4.4), STROH) B(f, v * CF(0, 11.9, 0), V(2.4, 1.6, 2.4), rgb(226, 182, 66))
	-- Heu, Zaeune, Brunnen, Weg
	for _, p in { { -84, 158 }, { -80, 163 }, { -47, 200 }, { -58, 205 }, { -52, 208 }, { 47, 96 }, { 44, 180 } } do heuballen(f, V(p[1], oben(p[1], p[2]), p[2]), rng:NextNumber(0, 3)) end
	heuballen(f, V(-54.5, 4.3, 206), 0.4)
	zaunReihe(f, -49, 80, -49, 120) zaunReihe(f, -49, 146, -49, 186)
	zaunReihe(f, -80, 80, -49, 80)
	for i = 0, 11 do B(f, CF(-50 - i * 4.2, 0.12 + i % 2 * 0.08, 138 + math.sin(i * 0.5) * 3) * W(0, rng:NextNumber(-0.2, 0.2), 0), V(4.6, 0.25, 7), if i % 2 == 0 then rgb(196, 160, 104) else rgb(184, 148, 94)) end
	local b = CF(-66, 0, 128)
	for i = 0, 7 do B(f, b * W(0, rad(45 * i), 0) * CF(0, 1.6 + i % 2 * 0.1, -3), V(2.8, 3.2, 1.2), if i % 2 == 0 then STEIN else STEIN2) end
	B(f, b * CF(0, 2.4, 0), V(4, 0.4, 4), rgb(80, 175, 235)) for _, s in { -1, 1 } do B(f, b * CF(s * 3, 5, 0), V(0.7, 7, 0.7), HOLZD) end
	for i = 0, 2 do noppen(B(f, b * CF(0, 8.6 + i, 0), V(9 - i * 3, 1, 6), if i % 2 == 0 then ROT else ROT2)) end
	mesh("Trog", f, V(-88, 0, 150), 1.2, 0.4) mesh("Wegweiser", f, V(-46, 0, 140), 1, rad(200))
	-- Obsthuegel rechts: Apfelbaeume in Reihen
	for z = 92, 212, 20 do for _, x in { 66, 92, 118 } do
		local px, pz = x + rng:NextNumber(-3, 3), z + rng:NextNumber(-3, 3)
		local y = oben(px, pz)
		mesh(if rng:NextNumber() < 0.5 then "Baum_Rund" else "Baum_Breit", f, V(px, y, pz), rng:NextNumber(1.05, 1.3))
		for _ = 1, 5 do local a = rng:NextNumber(0, 6.28) B(f, CF(px + math.cos(a) * 7.2, y + rng:NextNumber(9, 15), pz + math.sin(a) * 6.6), V(1.5, 1.5, 1.5), rgb(235, 50, 45)) end
	end end
	zaunReihe(f, 53, 84, 53, 124) zaunReihe(f, 53, 148, 53, 204)
	haus(f, V(76, oben(76, 138), 138), V(0, 0, 90), CREME, { rgb(80, 130, 200), rgb(68, 114, 184) })
end
task.wait()

-- ---------- Haengebruecke z 236 ----------
do
	local f = F.Hof
	local n = 27
	local function kurve(x) return 58.5 + 7 * (x / 53) ^ 2 end
	for i = 0, n - 1 do
		local x = -52 + (i + 0.5) * 104 / n
		local neig = math.atan(14 * x / 53 ^ 2)
		B(f, CF(x, kurve(x), 236) * W(0, 0, neig), V(3.4, 0.8, 9), if i % 2 == 0 then HOLZ else HOLZ2)
		for _, s in { -1, 1 } do
			B(f, CF(x, kurve(x) + 4.2, 236 + s * 4.3) * W(0, 0, neig), V(4.1, 0.5, 0.5), rgb(214, 180, 120))
			if i % 3 == 1 then
				B(f, CF(x, kurve(x) + 2.2, 236 + s * 4.3), V(0.5, 4, 0.5), HOLZD)
				B(f, CF(x, kurve(x) - 1.4, 236 + s * 4.6), V(1.4, 2, 0.3), zufall({ rgb(255, 90, 120), rgb(255, 215, 60), rgb(90, 190, 255), rgb(150, 220, 90) })) -- Wimpel
			end
		end
	end
	for _, s in { -1, 1 } do for _, o in { -1, 1 } do B(f, CF(s * 54, 69, 236 + o * 4.6), V(2, 9, 2), HOLZD) mesh("Laterne", f, V(s * 57, 66, 236 + o * 8), 0.9) end end
end

-- ---------- 2. Sonnenblumenfeld ----------
do
	local f = F.Blumen
	for z = 266, 374, 7 do -- Reihen, dem Anflug zugewandt; ein Trampelpfad bleibt frei
		for x = 54, 116, 6.5 do
			local px, pz = x + rng:NextNumber(-1.2, 1.2), z + rng:NextNumber(-1.2, 1.2)
			if abs(px - (78 + 8 * math.sin(pz / 22))) > 4 and oben(px, pz) <= 21 and not (px > 90 and pz > 300 and pz < 340) then
				mesh("Sonnenblume", f, V(px, oben(px, pz), pz), rng:NextNumber(0.95, 1.35), rng:NextNumber(-0.35, 0.35) + 0.45)
			end
		end
	end
	for z = 264, 376, 5 do local x = 78 + 8 * math.sin(z / 22) if oben(x, z) == 0 then B(f, CF(x, 0.12 + z % 2 * 0.08, z) * W(0, rng:NextNumber(-0.2, 0.2), 0), V(6, 0.25, 5.4), if z % 2 == 0 then rgb(196, 160, 104) else rgb(184, 148, 94)) end end
	for _, r in { { 96, 288, 4.4 }, { 106, 352, 5.2 }, { 88, 372, 3.6 } } do mesh("Sonnenblume", f, V(r[1], oben(r[1], r[2]) - 1, r[2]), r[3], 0.8) end -- Riesen
	-- Imkerhaus + Bienenstoecke
	haus(f, V(100, oben(100, 322), 322), V(30, 0, 270), rgb(255, 236, 170), { rgb(226, 176, 64), rgb(240, 194, 84) })
	for i, p in { { 60, 262 }, { 67, 260 }, { 74, 263 }, { 47, 300 }, { 46, 308 }, { 47, 340 } } do
		local c = CF(p[1], oben(p[1], p[2]), p[2]) * W(0, rad(15 * i), 0)
		local fb = ({ rgb(255, 205, 70), rgb(120, 200, 240), rgb(255, 150, 170) })[i % 3 + 1]
		for _, x in { -1.6, 1.6 } do B(f, c * CF(x, 0.8, 0), V(0.7, 1.6, 3.6), HOLZD) end
		B(f, c * CF(0, 3, 0), V(4.4, 2.8, 4), fb) B(f, c * CF(0, 5.6, 0), V(4.4, 2.2, 4), fb:Lerp(rgb(255, 255, 255), 0.35)) B(f, c * CF(0, 7.1, 0), V(5.2, 0.8, 4.8), WEISS)
		B(f, c * CF(0, 2.4, -2.1), V(2, 0.6, 0.3), rgb(60, 40, 30))
	end
	partikel(f, CF(75, 10, 310), V(60, 14, 110), { Rate = 14, Lifetime = NumberRange.new(4, 7), Speed = NumberRange.new(2, 5), SpreadAngle = Vector2.new(180, 180), RotSpeed = NumberRange.new(-90, 90), Color = ColorSequence.new(rgb(255, 200, 40)), Size = NumberSequence.new(0.5), LightEmission = 0.2 })
	-- Felswand links: Riesenblumen, Ranken, kleiner Wasserfall
	gaensebluemchen(f, V(-94, oben(-94, 300), 300), 46, WEISS, rgb(255, 205, 50), rad(-28))
	gaensebluemchen(f, V(-78, oben(-78, 330), 330), 30, rgb(255, 130, 180), rgb(255, 225, 90), rad(-34))
	gaensebluemchen(f, V(-108, oben(-108, 356), 356), 38, rgb(190, 130, 255), rgb(255, 215, 70), rad(-24))
	for z = 262, 376, 5 do -- Ranken mit Blueten von der Oberkante
		for i = 0, NX - 1 do
			local h, davor = H[-1][i][floor((z - Z0) / C)], if i > 0 then H[-1][i - 1][floor((z - Z0) / C)] else 0
			if h - davor >= 18 and rng:NextNumber() < 0.6 and abs(z - 316) > 8 then
				local len = rng:NextNumber(8, h - davor - 3)
				local x = -(SB + i * C) + 0.4
				B(f, CF(x + 0.4, h - len / 2, z), V(0.8, len, rng:NextNumber(1.2, 2.4)), zufall({ rgb(64, 160, 58), rgb(84, 182, 66) }))
				for q = 3, len, 4 do B(f, CF(x + 1, h - q, z + rng:NextNumber(-1, 1)), V(0.9, 1.3, 1.3), zufall({ rgb(255, 110, 160), rgb(255, 225, 60), WEISS, rgb(190, 130, 255) })) end
			end
		end
	end
end
task.wait()

-- ---------- Wasserfaelle (heissen "Wasserfall" in Gelaende: LadenAnimation laesst die Textur rutschen) ----------
local function wasserfall(x, unten, obenY, z, breit)
	local p = B(nil, CF(x, (unten + obenY) / 2, z), V(0.6, obenY - unten, breit), rgb(90, 190, 245), nil, { Name = "Wasserfall", Transparency = 0.05 })
	local t = Instance.new("Texture")
	t.Name, t.Texture, t.Face, t.StudsPerTileU, t.StudsPerTileV = "Wasser", "rbxassetid://132648263590060", if x < 0 then Enum.NormalId.Right else Enum.NormalId.Left, 8, 16
	t.Parent = p
	marke(p, "neu", "Gelaende")
	p.Parent = SS.WieseLager
	B(F.See, CF(x * 1, obenY + 0.25, z) * CF(if x < 0 then -3.5 else 3.5, 0, 0), V(8, 0.5, breit), rgb(120, 205, 250))
	partikel(F.See, CF(x + (if x < 0 then 3 else -3), unten + 0.6, z), V(5, 0.6, breit), { Rate = breit * 2, Lifetime = NumberRange.new(0.8, 1.5), Speed = NumberRange.new(3, 8), SpreadAngle = Vector2.new(45, 45), Acceleration = V(0, -12, 0), Color = ColorSequence.new(rgb(238, 249, 255)), Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(1, 2.6) }), Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.25), NumberSequenceKeypoint.new(1, 1) }) })
end
if not SS:FindFirstChild("WieseLager") then Instance.new("Folder", SS).Name = "WieseLager" end

-- ---------- Felsbogen z 400 ----------
do
	local f = F.Blumen
	local function unten(x) return floor((38 + 24 * math.cos(pi * (x + 4) / 116)) / 3) * 3 end
	erdTextur(B(f, CF(0, 67.5, 400), V(104, 15, 14), ERDE)) -- ein durchgehender Balken, darunter Stufen (keine Fugen)
	local x0 = -52
	while x0 < 52 do
		local u, x1 = unten(x0), x0 + 8
		while x1 < 52 and unten(x1) == u do x1 += 8 end
		if u < 60 then
			local bl = B(f, CF((x0 + x1) / 2, (u + 60) / 2, 400), V(x1 - x0, 60 - u, 14), ERDE)
			erdTextur(bl)
			for _, q in bl:GetChildren() do
				q.OffsetStudsV = 15
				if q.Face == Enum.NormalId.Front then q.OffsetStudsU = (52 - x1) % 16 elseif q.Face == Enum.NormalId.Back then q.OffsetStudsU = (x0 + 52) % 16 end
			end
		end
		x0 = x1
	end
	for x = -52, 44, 8 do
		local m = x + 4
		noppen(B(f, CF(m, 76.5, 400), V(8, 3, 18), zufall(GRUEN)))
		for _, s in { -1, 1 } do if rng:NextNumber() < 0.8 then local l = rng:NextNumber(3, 9) B(f, CF(m + rng:NextNumber(-2, 2), 75 - l / 2, 400 + s * 7.8), V(2, l, 1.6), zufall(GRUEN)) end end
		if rng:NextNumber() < 0.7 then mesh(zufall({ "Blumenbusch", "Blumen", "Sonnenblume" }), f, V(m, 78, 400), rng:NextNumber(1.1, 1.6)) end
	end
	for _, s in { -1, 1 } do mesh("Baum_Kirsch_Rund", f, V(s * 38, 78, 400), 1.2) end
end

-- ---------- 3. Kirschsee ----------
do
	local f = F.See
	local tief, hell = rgb(64, 160, 232), rgb(98, 196, 244)
	for z = 432, 568, 8 do -- See aus Reihen, Ufer geschwungen
		local a = -(60 + 7 * math.sin(z / 17) + 4 * math.sin(z / 7))
		if z < 440 or z > 556 then a -= 22 elseif z < 448 or z > 548 then a -= 9 end
		local b = -SB - 8 * C
		for i = 8, NX - 1 do if H[-1][i][floor((z + 4 - Z0) / C)] == 0 then b = -(SB + (i + 1) * C) else break end end
		B(f, CF((a + b) / 2, 0.3, z + 4), V(a - b, 0.6, 8), tief, Enum.Material.SmoothPlastic, { Reflectance = 0.08 })
		B(f, CF(a - 3, 0.35, z + 4), V(6, 0.6, 8), hell)
		B(f, CF(a + 2.2, 0.25, z + 4), V(4.4, 0.5, 8), rgb(240, 220, 160)) -- Sandstrand
		if rng:NextNumber() < 0.7 then mesh("Schilf", f, V(a - 2, 0.4, z + rng:NextNumber(0, 8)), rng:NextNumber(1.1, 1.6)) end
		if rng:NextNumber() < 0.6 then mesh("Seerose", f, V(a - rng:NextNumber(8, 34), 0.7, z + 4), rng:NextNumber(1.2, 1.8)) end
	end
	for i = 0, NX - 1 do -- grosser Wasserfall an der ersten hohen Wand
		if H[-1][i][floor((500 - Z0) / C)] >= 60 then
			local x = -(SB + i * C) + 2.5 -- vor dem Gras-Ueberhang
			wasserfall(x, 0.6, H[-1][i][floor((500 - Z0) / C)] + 3, 500, 22)
			wasserfall(x, 0.6, H[-1][i][floor((468 - Z0) / C)] + 3, 468, 7)
			for _, z in { 486, 514 } do for k = 0, 3 do local s = 9 - k * 2 noppen(B(f, CF(x + 4, 3 + k * 5, z + k) * W(0, k * 0.4, 0), V(s, 6, s), if k % 2 == 0 then STEIN else STEIN2)) end end
			break
		end
	end
	-- Insel mit Kirschbaum
	for k, r in { 13, 9 } do for q = 0, 1 do noppen(B(f, CF(-104, k * 1.5 - 0.4 - q * 0.1, 524) * W(0, q * 0.78, 0), V(r, 2.4, r), if k == 1 then rgb(240, 220, 160) else GRUEN[1])) end end
	mesh("Baum_Kirsch_Breit", f, V(-104, 3.6, 524), 1.35)
	-- Steg + Boot
	for i = 0, 7 do B(f, CF(-56 - i * 3.4, 2, 478), V(3, 0.7, 7), if i % 2 == 0 then HOLZ else HOLZ2) if i % 2 == 1 then for _, s in { -1, 1 } do B(f, CF(-56 - i * 3.4, 1.8, 478 + s * 3.4), V(1, 5, 1), HOLZD) end end end
	mesh("Laterne", f, V(-79, 2.4, 480.5), 0.8)
	local b = CF(-86, 1.3, 468) * W(0, 0.5, 0)
	B(f, b, V(5, 1, 11), HOLZ) for _, s in { -1, 1 } do B(f, b * CF(s * 2.7, 1.2, 0), V(0.8, 2.2, 11), rgb(220, 70, 60)) B(f, b * CF(0, 1.2, s * 5.6), V(4.4, 2.4, 1), rgb(220, 70, 60)) B(f, b * CF(s * 4.6, 2.6, 0.5) * W(0, 0, rad(-s * 18)), V(6, 0.4, 0.7), CREME) end
	B(f, b * CF(0, 1.4, 1), V(5, 0.5, 1.6), HOLZ2)
	-- Kirschbaeume: Ufer und Terrassen
	for _, p in { { -48, 428 }, { -47, 452 }, { -46, 506 }, { -47, 540 }, { -76, 424 }, { -100, 428 }, { -72, 574 }, { -96, 576 } } do mesh(if rng:NextNumber() < 0.5 then "Baum_Kirsch_Rund" else "Baum_Kirsch_Breit", f, V(p[1], oben(p[1], p[2]), p[2]), rng:NextNumber(1, 1.3)) end
	for z = 424, 556, 15 do for _, x in { 60, 84, 106 } do
		local px, pz = x + rng:NextNumber(-4, 4), z + rng:NextNumber(-4, 4)
		mesh(if rng:NextNumber() < 0.5 then "Baum_Kirsch_Rund" else "Baum_Kirsch_Breit", f, V(px, oben(px, pz), pz), rng:NextNumber(0.95, 1.35))
	end end
	for z = 430, 550, 24 do mesh("Laterne", f, V(52.5, oben(52.5, z), z), 1) mesh("Bank", f, V(47, 0, z + 12), 0.9, rad(90)) end
	partikel(f, CF(0, 44, 490), V(150, 4, 150), { Rate = 34, Lifetime = NumberRange.new(8, 11), Speed = NumberRange.new(1, 3), EmissionDirection = Enum.NormalId.Bottom, Acceleration = V(0.6, -0.6, 0.3), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-80, 80), Color = ColorSequence.new(rgb(255, 170, 205), rgb(255, 214, 230)), Size = NumberSequence.new(0.8) })
	-- Uebergang: erste Pilze
	for z = 548, 594, 4 do for _, s in { -1, 1 } do
		if rng:NextNumber() < (z - 535) / 60 then local x = s * rng:NextNumber(24, 48) mesh(zufall({ "Pilz_Rot", "Pilz_Lila", "Farn", "Pilz_Braun" }), f, V(x, 0, z), if abs(x) > 38 then rng:NextNumber(0.9, 1.5) else 0.6) end
		local x = s * rng:NextNumber(54, 96) if z > 566 then mesh(zufall({ "Pilz_Rot", "Pilz_Lila", "Pilz_Rot", "Farn" }), f, V(x, oben(x, z), z), rng:NextNumber(1.2, 2)) end
	end end
end
task.wait()

-- ---------- Pflanzen: Boden je Ort anders, Baeume auf den Hoehen ----------
do
	local f = F.Deko
	local function boden(z)
		local r = rng:NextNumber()
		if z < 235 then return if r < 0.45 then "Gras_A" elseif r < 0.7 then "Klee" elseif r < 0.85 then "Blumen" else "Gras_B"
		elseif z < 400 then return if r < 0.55 then "Blumen" elseif r < 0.75 then "Blumenbusch" else "Gras_A"
		else return if r < 0.4 then "Gras_B" elseif r < 0.6 then "Kiesel" elseif r < 0.8 then "Blumen" else "Klee" end
	end
	for z = 8, 592, 5 do
		for _, s in { -1, 1 } do
			for _ = 1, 2 do
				local x = s * rng:NextNumber(17, 46)
				if not (z < 34 and abs(x) > 38) then mesh(boden(z), f, V(x, 0, z + rng:NextNumber(-2, 2)), rng:NextNumber(0.7, 1)) end
			end
		end
	end
	for i = 0, 5 do gaensebluemchen(f, V((if i % 2 == 0 then 1 else -1) * rng:NextNumber(41, 45), 0, 262 + i * 22), rng:NextNumber(10, 15), zufall({ WEISS, rgb(255, 140, 185), rgb(255, 190, 90) }), rgb(255, 210, 60), rad(-30)) end
	local n = 0
	for _ = 1, 420 do -- Waldrand auf den hohen Stufen (verdeckt das Ende der Welt)
		local s = if rng:NextNumber() < 0.5 then -1 else 1
		local x, z = s * rng:NextNumber(66, RAUS - 5), rng:NextNumber(Z0 + 5, Z1 - 5)
		local y = oben(x, z)
		if y > 40 and n < 170 and not (x < 0 and abs(z - 500) < 16 and x > -190) and not (x < 0 and x > -122 and z > 285 and z < 370) then
			local kirsch = z > 405 and rng:NextNumber() < 0.6
			if rng:NextNumber() < 0.75 then mesh(if kirsch then "Baum_Kirsch_Rund" else zufall({ "Baum_Rund", "Baum_Hoch", "Baum_Breit" }), f, V(x, y, z), rng:NextNumber(1.2, 1.8))
			else mesh(zufall({ "Blumenbusch", "Stein", "Sonnenblume" }), f, V(x, y, z), rng:NextNumber(1.2, 1.8)) end
			n += 1
		elseif y > 0 and y <= 40 and rng:NextNumber() < 0.5 then
			mesh(zufall({ "Blumen", "Blumen", "Blumenbusch", "Gras_A" }), f, V(x, y, z), rng:NextNumber(0.9, 1.3))
		end
	end
end

local teile = 0
for _, x in F do teile += #x:GetDescendants() x.Parent = SS.WieseLager end
rest.Parent = SS.WieseLager
return "gebaut, Objekte: " .. teile
