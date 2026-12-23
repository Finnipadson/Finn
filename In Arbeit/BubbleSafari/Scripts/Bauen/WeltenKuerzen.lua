-- Bubble Safari: kuerzt Wueste, Schnee und Kristallhoehle auf je 1000 und rueckt alles dahinter 1200 nach vorn (Edit-Modus). loadstring(quelltext)("kurz") oder ("lang")
-- Vorher: WeltPlus "aus", danach WeltPlus "an". Boeden und Seiten muessen auf "gemalt" stehen. Bilder: Texturen/welten_kuerzen.py.
-- Herausgenommenes wartet in ServerStorage.KuerzLager (nicht loeschen). Attribut Kurz an ReplicatedStorage.Daten steuert alle Skripte.
local ziel = ...
assert(ziel == "kurz" or ziel == "lang", "kurz oder lang angeben")
local SCHNITT = { { 3256, 200 }, { 3658, 200 }, { 4448, 200 }, { 5232, 400 }, { 6142, 200 } } -- Beginn (alte Zaehlung), Laenge
local BODEN = string.split("100852629405307,93959472634398,109349758988476,137749570869243,136330732654460,74252958683804,102261400267546,119715699376537,88048913730880,100289259641702,78046955371179,100932784334737,79340954152057,105956307633265,127173118959854,81023565339085,104716825502059,115783133182418,119957993684852,113105257442024,109230959792564,96669451402996,123769759872589,95858682729818,92765905464514,70978451036455,77434071945413,74111046108300,110624778214315,140184677077769,140593437602446", ",") -- ab z 2400, je 100
local L, R = string.split("102384640018795,121375910407234,89467188209548,128672707924949,102226641883218,119442627962555,94504461510843,93826894202306,76264740374324,114509026676584,97346803547289,72600299865172,70963842172589,77938935059583,105765468324507,93212377306497", ","), string.split("74909070811091,87981885250471,133515161388994,112101087797070,100864821193843,103253980834663,132688800264223,132322582411817,128515072561333,82515810345487,87482024147705,109760233125716,87616472570484,119004218255781,126292398140606,108624977637625", ",") -- ab z 2400, je 200
local GRENZEN = { { "Wueste", 2400, 3400, 2400 }, { "Schnee", 3400, 4400, 3600 }, { "Kristall", 4400, 5420, 5000 } } -- neu von, neu bis, alt von
local GANZ = 1200
local SS, Map, Daten = game:GetService("ServerStorage"), workspace.Map, game:GetService("ReplicatedStorage").Daten
local V = Vector3.new
assert(not Map:FindFirstChild("WeltPlus"), "erst WeltPlus ausschalten")
assert(Map:GetAttribute("Boeden") == "gemalt" and Map:GetAttribute("Seiten") == "gemalt", "Boeden und Seiten erst auf gemalt")
local lager = SS:FindFirstChild("KuerzLager") or Instance.new("Folder")
lager.Name, lager.Parent = "KuerzLager", SS
local istKurz = Map:GetAttribute("Laengen") == "kurz"
if istKurz == (ziel == "kurz") then return "steht schon auf " .. ziel end
local function ort(o) return if o:IsA("Model") then o:GetPivot().Position.Z else o.Position.Z end
local function schiebe(o, d)
	if d == 0 then return end
	if o:IsA("Model") then o:PivotTo(o:GetPivot() + V(0, 0, d)) else o.CFrame += V(0, 0, d) end
end
local function weg(o)
	o:SetAttribute("KHeim", string.sub(o.Parent:GetFullName(), #Map:GetFullName() + 2))
	o.Parent = lager
end
-- alles, was einzeln wandert: Deko, Landmarken und Tore der drei Welten, haengende Tropfen, danach die neuen Welten und das alte Ende
local gruppen = {}
for _, g in GRENZEN do
	local w = Map.Tal[g[1]]
	local direkt = {}
	for _, c in w:GetChildren() do
		if c:IsA("PVInstance") then table.insert(direkt, c)
		elseif c.Name ~= "Boden_Gemalt" then
			local t = {}
			for _, p in c:GetChildren() do if p:IsA("PVInstance") then table.insert(t, p) else assert(#p:GetChildren() == 0, p:GetFullName()) end end
			table.insert(gruppen, t)
		end
	end
	table.insert(gruppen, direkt)
end
local tropfen = {}
for _, p in Map.Gelaende:GetChildren() do if p.Name == "Tropfen" and p.Position.Z > 2400 then table.insert(tropfen, p) end end
table.insert(gruppen, tropfen)
local neueWelten = {}
for _, o in { Map:FindFirstChild("NeueWelten") or SS:FindFirstChild("NeueWelten"), SS:FindFirstChild("WeltenEndeAlt") } do
	for _, p in o:GetDescendants() do if p:IsA("BasePart") then table.insert(neueWelten, p) end end
end
local n, raus = 0, 0
local function pause() n += 1 if n % 1500 == 0 then task.wait() end end
local function versatz(z) -- alte Zaehlung -> Verschiebung, nil = faellt weg
	local d = 0
	for _, s in SCHNITT do
		if z >= s[1] + s[2] then d -= s[2] elseif z >= s[1] then return nil end
	end
	return d
end
if ziel == "kurz" then
	for _, t in gruppen do
		-- Teile, die ueber einer Schnittkante zusammenhaengen (Tanne, Palme ...), bleiben beisammen
		local fest = {}
		for _, s in SCHNITT do for _, kante in { s[1], s[1] + s[2] } do
			local nah = {}
			for _, o in t do if o:IsA("BasePart") and o.Name ~= "Tropfen" and o.Name ~= "Partikel" and math.abs(o.Position.Z - kante) < 40 and not fest[o] then table.insert(nah, o) end end
			while #nah > 0 do
				local bund, i = { table.remove(nah) }, 1
				while i <= #bund do
					local a = bund[i]
					for k = #nah, 1, -1 do
						local b = nah[k]
						local d, m = (a.Position - b.Position):Abs(), (a.ExtentsSize + b.ExtentsSize) / 2
						if d.X < m.X and d.Y < m.Y + 0.2 and d.Z < m.Z and math.max(a.Size.X, a.Size.Z, b.Size.X, b.Size.Z) < 26 then table.insert(bund, b) table.remove(nah, k) end
					end
					i += 1
				end
				local a, b, mitte = 1e9, -1e9, 0
				for _, o in bund do a = math.min(a, o.Position.Z - o.ExtentsSize.Z / 2) b = math.max(b, o.Position.Z + o.ExtentsSize.Z / 2) end
				if a < kante and b > kante and b - a < 60 then for _, o in bund do fest[o] = (a + b) / 2 end end
			end
		end end
		for _, o in t do
			local z = ort(o)
			local d = versatz(fest[o] or z)
			if d then
				if fest[o] then o:SetAttribute("KVersatz", d) end
				schiebe(o, d)
			else weg(o) raus += 1 end
			pause()
		end
	end
	for _, p in neueWelten do schiebe(p, -GANZ) pause() end
	-- Boden, Hochebene, Waende: alte Teile ins Lager, neue mit den gekuerzten Bildern
	local function neu(vorlage, heim, z, laenge)
		local p = vorlage:Clone()
		p:SetAttribute("KNeu", true)
		if laenge then p.Size = V(p.Size.X, p.Size.Y, laenge) end
		p.CFrame = p.CFrame.Rotation + V(p.Position.X, p.Position.Y, z)
		p.Parent = heim
		return p
	end
	local alteBoeden = {}
	for _, g in GRENZEN do
		local f = Map.Tal[g[1]].Boden_Gemalt
		weg(f)
		alteBoeden[g[1]] = f
	end
	for _, g in GRENZEN do
		local alt = alteBoeden[g[1]]
		local f = Instance.new("Folder")
		f.Name = "Boden_Gemalt"
		for k, v in alt:GetAttributes() do if k ~= "KHeim" then f:SetAttribute(k, v) end end
		f:SetAttribute("KNeu", true)
		local muster = alt:GetChildren()[1]
		for z = g[2], g[3] - 1, 100 do
			local l = math.min(100, g[3] - z)
			local p = neu(muster, f, z + l / 2, l)
			p.BodenBild.Texture = "rbxassetid://" .. BODEN[(z - 2400) / 100 + 1]
		end
		f.Parent = Map.Tal[g[1]]
	end
	for _, p in Map.Gelaende:GetChildren() do
		if (p.Name == "Hochebene" or p.Name == "HochGras") and p.Position.Z > 2400 and not p:GetAttribute("KNeu") then
			for _, g in GRENZEN do
				if math.abs(p.Position.Z - p.Size.Z / 2 - g[4]) < 1 then
					local bis = if g[1] == "Kristall" then g[3] + 40 else g[3]
					neu(p, Map.Gelaende, (g[2] + bis) / 2, bis - g[2])
					weg(p)
				end
			end
		end
	end
	local S = Map.Seiten_Gemalt
	local farbe = {} -- Grundfarbe (sieht man an unbemalten Kanten) von der Stelle, aus der das neue Bild stammt
	local function key(p, i) return p.Name .. math.round(p.Position.X) .. "|" .. i end
	for _, p in S:GetChildren() do if p.Name == "Wand" or p.Name == "Decke" then farbe[key(p, p.Position.Z // 200)] = p.Color end end
	local function altZ(z) for _, s in SCHNITT do if z >= s[1] then z += s[2] end end return z end
	for _, p in S:GetChildren() do
		local i = p.Position.Z // 200 - 12
		if (p.Name == "Wand" or p.Name == "Decke") and i >= 0 then
			if i < 15 or i == 21 then
				local k = math.min(i, 15)
				local q = neu(p, S, p.Position.Z - (i - k) * 200)
				q.Color = farbe[key(p, altZ(q.Position.Z) // 200)]
				for _, t in q:GetChildren() do if t.Name == "SeitenBild" then t.Texture = "rbxassetid://" .. (if p.Position.X < 0 then L else R)[k + 1] end end
			end
			weg(p)
		end
	end
else
	for _, o in Map:GetDescendants() do if o:GetAttribute("KNeu") then o:Destroy() end end
	for _, t in gruppen do
		for _, o in t do
			local d = o:GetAttribute("KVersatz")
			if d then o:SetAttribute("KVersatz", nil)
			else
				d = 0
				local z = ort(o)
				for _, s in SCHNITT do if z - d >= s[1] then d -= s[2] end end
			end
			schiebe(o, -d)
			pause()
		end
	end
	for _, p in neueWelten do schiebe(p, GANZ) pause() end
	for _, o in lager:GetChildren() do
		local heim = Map
		for teil in string.gmatch(o:GetAttribute("KHeim"), "[^%.]+") do heim = heim[teil] end
		o:SetAttribute("KHeim", nil)
		o.Parent = heim
	end
end
Map:SetAttribute("Laengen", ziel)
Daten:SetAttribute("Kurz", ziel == "kurz")
return ("%s: %d Stuecke bewegt, %d herausgenommen, Lager %d"):format(ziel, n, raus, #lager:GetChildren())
