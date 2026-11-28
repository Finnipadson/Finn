-- Bubble Safari: Animationen der Laeden (nur Optik, laeuft auf dem Client).
--   Seifenladen: Seife dreht/wippt, Pumpe drueckt alle 3,2 s und pustet Blasen.
--   Tier-Index:  Teleskop schwenkt, Karussell aus Blasen mit Tieren kreist ueber der Kuppel.
--   Verkaufen:   Waagebalken kippt (Schalen + Blase folgen), Glocke schwingt, Muenzen springen aus der Truhe.
local RunService = game:GetService("RunService")

local map = workspace:WaitForChild("Map", 30)
local hub = map and map:WaitForChild("Hub", 30)
if not hub then return end

local schritte = {} -- je Laden eine Funktion(t)

local function seifenladen(laden)
	local seife, pumpe = laden:FindFirstChild("Laden_Seife"), laden:FindFirstChild("Laden_Pumpe")
	if not (seife and pumpe) then return end
	local seifeBasis, pumpeBasis = seife.CFrame, pumpe.CFrame
	local duese = pumpe:FindFirstChild("Duese")
	local blasen = duese and duese:FindFirstChild("Blasen")
	local PERIODE, letzter = 3.2, 0
	table.insert(schritte, function(t)
		seife.CFrame = seifeBasis * CFrame.new(0, math.sin(t * 2) * 0.15, 0) * CFrame.Angles(0, t * 1.6, 0)
		local p = (t % PERIODE) / PERIODE
		local tief = if p < 0.12 then p / 0.12 elseif p < 0.4 then 1 - (p - 0.12) / 0.28 else 0
		tief = tief * tief * (3 - 2 * tief)
		pumpe.CFrame = pumpeBasis * CFrame.new(0, -0.9 * tief, 0)
		local stoss = math.floor(t / PERIODE)
		if stoss ~= letzter and p >= 0.1 then
			letzter = stoss
			if blasen then blasen:Emit(math.random(6, 10)) end
		end
	end)
end

local function indexLaden(laden)
	local tel, achse = laden:FindFirstChild("Laden_Teleskop"), laden:FindFirstChild("TeleskopAchse")
	local kar = laden:FindFirstChild("Karussell")
	local mitte = kar and kar:FindFirstChild("Mitte")
	local telOffset = tel and achse and achse.CFrame:ToObjectSpace(tel.CFrame)
	local blasen = {}
	if kar and mitte then
		for _, b in kar:GetChildren() do
			if b:IsA("Model") and b.PrimaryPart then
				local rel = mitte.CFrame:PointToObjectSpace(b.PrimaryPart.Position)
				table.insert(blasen, { modell = b, radius = Vector2.new(rel.X, rel.Z).Magnitude, winkel = math.atan2(rel.Z, rel.X) })
			end
		end
	end
	table.insert(schritte, function(t)
		if tel and achse then
			tel.CFrame = achse.CFrame * CFrame.Angles(0, math.sin(t * 0.35) * 0.9, 0) * telOffset
		end
		for i, b in blasen do
			local w = b.winkel + t * 0.45
			local pos = mitte.CFrame:PointToWorldSpace(Vector3.new(math.cos(w) * b.radius, math.sin(t * 1.7 + i) * 0.5, math.sin(w) * b.radius))
			-- Tier schaut in Laufrichtung, dreht sich dazu leicht
			b.modell:PivotTo(CFrame.new(pos) * CFrame.Angles(0, -w + math.sin(t + i) * 0.4, 0))
		end
	end)
end

local function verkaufLaden(laden)
	local balken, achse = laden:FindFirstChild("Laden_Balken"), laden:FindFirstChild("BalkenAchse")
	local schaleL, schaleR = laden:FindFirstChild("Laden_SchaleL"), laden:FindFirstChild("Laden_SchaleR")
	local blase = laden:FindFirstChild("WaagenBlase")
	local glocke, gAchse = laden:FindFirstChild("Laden_Glocke"), laden:FindFirstChild("GlockenAchse")
	local quelle = laden:FindFirstChild("MuenzQuelle")
	local muenzen = quelle and quelle:FindFirstChild("Muenzen")
	if not (balken and achse and schaleL and schaleR) then return end
	local bOff = achse.CFrame:ToObjectSpace(balken.CFrame)
	local basisL, basisR = schaleL.CFrame, schaleR.CFrame
	local blaseBasis = blase and blase.CFrame
	local gOff = glocke and gAchse and gAchse.CFrame:ToObjectSpace(glocke.CFrame)
	-- Abstand Achse -> Aufhaengepunkt der Schalen (entlang des Balkens)
	local dL = achse.CFrame:PointToObjectSpace(schaleL.Position).X
	local dR = achse.CFrame:PointToObjectSpace(schaleR.Position).X
	local letzter = 0
	table.insert(schritte, function(t)
		local a = math.sin(t * 1.1) * 0.16
		balken.CFrame = achse.CFrame * CFrame.Angles(0, 0, a) * bOff
		local hochL, hochR = math.sin(a) * dL, math.sin(a) * dR
		local oben = achse.CFrame.UpVector
		schaleL.CFrame = basisL + oben * hochL
		schaleR.CFrame = basisR + oben * hochR
		if blase then blase.CFrame = blaseBasis + oben * hochL end
		if glocke and gOff then glocke.CFrame = gAchse.CFrame * CFrame.Angles(math.sin(t * 2.4) * 0.3, 0, 0) * gOff end
		local takt = math.floor(t / 2.6)
		if muenzen and takt ~= letzter then
			letzter = takt
			muenzen:Emit(math.random(3, 6))
		end
	end)
end

-- Wurfdeck: goldener Kreis pulsiert; Wasserfaelle: Textur rutscht nach unten
do
	local wurf = map:WaitForChild("Wurfplatz", 30)
	local kreis = wurf and wurf:FindFirstChild("Wurfkreis")
	local decal = kreis and kreis:FindFirstChild("Kreis")
	local wasser = {}
	local gel = map:FindFirstChild("Gelaende")
	if gel then
		for _, w in gel:GetChildren() do
			if w.Name == "Wasserfall" and w:FindFirstChild("Wasser") then table.insert(wasser, w.Wasser) end
		end
	end
	table.insert(schritte, function(t)
		if decal then
			local p = 0.5 + 0.5 * math.sin(t * 2.2)
			decal.Transparency = 0.25 * (1 - p)
			decal.Color3 = Color3.new(1, 0.92 + 0.08 * p, 0.75 + 0.25 * p)
		end
		for _, tx in wasser do tx.OffsetStudsV = (t * 9) % 16 end
	end)
end

-- Blasenstab: Seifenfilm schimmert; alle ~3,5 s waechst eine Blase im Ring, loest sich und steigt wackelnd auf
local function blasenstab(m)
	local film, mitte = m:FindFirstChild("Seifenfilm"), m:FindFirstChild("RingMitte")
	if not (film and mitte) then return end
	local skala = m:GetScale()
	local fliegend = {}
	local naechste = 0
	table.insert(schritte, function(t)
		local h = (t * 0.08) % 1
		film.Color = Color3.fromHSV(h, 0.45, 1)
		film.Transparency = 0.4 + 0.12 * math.sin(t * 3)
		if t >= naechste then
			naechste = t + 3.5
			local b = Instance.new("Part")
			b.Shape = Enum.PartType.Ball
			b.Material = Enum.Material.ForceField
			b.Color = Color3.fromHSV(math.random(), 0.3, 1)
			b.Anchored, b.CanCollide, b.CanQuery, b.CanTouch, b.CastShadow = true, false, false, false, false
			b.Size = Vector3.one * 0.5
			b.CFrame = mitte.CFrame
			b.Parent = m
			table.insert(fliegend, { teil = b, start = t, seite = (math.random() - 0.5) * 2 })
		end
		for i = #fliegend, 1, -1 do
			local f = fliegend[i]
			local a = t - f.start
			local vorne = -mitte.CFrame.LookVector
			if a < 1.4 then -- waechst im Ring und wird nach vorne gedehnt
				local g = a / 1.4
				f.teil.Size = Vector3.one * (0.5 + 5.5 * g) * skala
				f.teil.CFrame = mitte.CFrame + vorne * (g * 2.5 * skala)
			else -- steigt auf, wackelt, verblasst nach 7 s
				local b = a - 1.4
				local w = 1 + 0.06 * math.sin(t * 9)
				f.teil.Size = Vector3.new(6 * w, 6 / w, 6 * w) * skala
				f.teil.CFrame = mitte.CFrame + vorne * (2.5 * skala + b * 2) + Vector3.new(f.seite * b * 1.5, b * 3.2 + math.sin(b * 2) * 0.6, 0)
				if b > 5.5 then f.teil.Transparency = math.min(1, (b - 5.5) / 1.5) end
				if b > 7 then
					f.teil:Destroy()
					table.remove(fliegend, i)
				end
			end
		end
	end)
end

-- Bestenliste: Krone dreht sich und schwebt
local function bestenliste(m)
	local krone = m:FindFirstChild("Krone")
	if not krone then return end
	local basis = krone.CFrame
	table.insert(schritte, function(t)
		krone.CFrame = basis * CFrame.new(0, math.sin(t * 1.6) * 0.5, 0) * CFrame.Angles(0, t * 0.9, 0)
	end)
end

-- Trainingsplatz: Maschinen mit Nutzer pumpen (Pedal + Hebel + Balg), Blasen aus dem Ring,
-- Zeiger = XP-Fortschritt des Nutzers, Farbe je Blasebalg-Stufe, Seifenfilm schimmert; Stufe auf = Riesenblase
local PALETTEN = { "rbxassetid://120327782827149", "rbxassetid://116934924195930", "rbxassetid://117593000788871" }
local function trainingsplatz(ordner)
	local Players = game:GetService("Players")
	local ich = Players.LocalPlayer
	local maschinen = {}
	local blasen = {}
	local function blase(film, groesse, dauer, glitzer)
		local b = Instance.new("Part")
		b.Shape = Enum.PartType.Ball
		b.Material = Enum.Material.ForceField
		b.Color = Color3.fromHSV(math.random(), 0.35, 1)
		b.Anchored, b.CanCollide, b.CanQuery, b.CanTouch, b.CastShadow = true, false, false, false, false
		b.Size = Vector3.one * groesse * 0.4
		b.CFrame = film.CFrame
		b.Parent = workspace
		if glitzer then
			local s = Instance.new("Sparkles")
			s.SparkleColor = Color3.fromRGB(255, 230, 120)
			s.Parent = b
		end
		table.insert(blasen, { teil = b, start = os.clock(), dauer = dauer, groesse = groesse, vorne = film.Parent:GetPivot().LookVector, seite = (math.random() - 0.5) * 2, von = film.Position })
	end
	for _, m in ordner:GetChildren() do
		if not (m:IsA("Model") and m:FindFirstChild("Balg")) then continue end
		local balg, pedal, hebel, zeiger, film = m.Balg, m.Pedal, m.Hebel, m.Zeiger, m:FindFirstChild("Seifenfilm")
		local e = {
			m = m, balg = balg, pedal = pedal, hebel = hebel, zeiger = zeiger, film = film,
			balgCF = balg.CFrame, balgGr = balg.Size,
			pGelenk = pedal.CFrame * CFrame.new(0, 0, -pedal.Size.Z / 2), hGelenk = hebel.CFrame * CFrame.new(0, -hebel.Size.Y / 2, 0),
			zGelenk = zeiger.CFrame * CFrame.new(0, -zeiger.Size.Y / 2, 0), druck = 0, letzterStoss = 0, stufe = 0,
		}
		e.pOff = e.pGelenk:ToObjectSpace(pedal.CFrame)
		e.hOff = e.hGelenk:ToObjectSpace(hebel.CFrame)
		e.zOff = e.zGelenk:ToObjectSpace(zeiger.CFrame)
		table.insert(maschinen, e)
	end
	-- Stufe auf: Riesenblase mit Glitzer aus der eigenen Maschine
	local rem = game:GetService("ReplicatedStorage"):FindFirstChild("Remotes")
	local stufeAuf = rem and rem:FindFirstChild("StufeAuf")
	if stufeAuf then
		stufeAuf.OnClientEvent:Connect(function()
			for _, e in maschinen do
				if e.m:GetAttribute("Nutzer") == ich.UserId and e.film then blase(e.film, 9, 6, true) end
			end
		end)
	end
	local TAKT = 0.9
	table.insert(schritte, function(t)
		for _, e in maschinen do
			local nutzer = e.m:GetAttribute("Nutzer") or 0
			-- Farbe je Stufe (nur bei Aenderung)
			local st = math.clamp(e.m:GetAttribute("Stufe") or 1, 1, 3)
			if nutzer == 0 then st = 1 end
			if st ~= e.stufe then
				e.stufe = st
				for _, p in e.m:GetChildren() do
					if p:IsA("MeshPart") then p.TextureID = PALETTEN[st] end
				end
			end
			-- Pumpen: schnell runter, langsam hoch
			local k = 0
			if nutzer ~= 0 then
				local ph = (t % TAKT) / TAKT
				k = if ph < 0.25 then ph / 0.25 else 1 - (ph - 0.25) / 0.75
				k = k * k * (3 - 2 * k)
				local stoss = math.floor(t / TAKT)
				if stoss ~= e.letzterStoss and ph >= 0.2 then
					e.letzterStoss = stoss
					if e.film and #blasen < 40 then
						for _ = 1, math.random(2, 3) do blase(e.film, math.random(10, 22) / 10, 2.2, false) end
					end
				end
			end
			e.druck += (k - e.druck) * 0.5
			local d = e.druck
			e.pedal.CFrame = e.pGelenk * CFrame.Angles(0.22 * d, 0, 0) * e.pOff
			e.hebel.CFrame = e.hGelenk * CFrame.Angles(-0.28 * d, 0, 0) * e.hOff
			local f = 1 - 0.32 * d
			local vorne = e.balgCF * CFrame.new(0, 0, -e.balgGr.Z / 2)
			e.balg.Size = Vector3.new(e.balgGr.X, e.balgGr.Y, e.balgGr.Z * f)
			e.balg.CFrame = vorne * CFrame.new(0, 0, e.balgGr.Z * f / 2)
			-- Zeiger: XP-Fortschritt des Nutzers (-80 Grad .. +80 Grad), leichtes Zittern beim Pumpen
			local anteil = 0
			local sp = nutzer ~= 0 and Players:GetPlayerByUserId(nutzer)
			if sp then anteil = math.clamp((sp:GetAttribute("XP") or 0) / math.max(1, sp:GetAttribute("XPBedarf") or 1), 0, 1) end
			e.zeiger.CFrame = e.zGelenk * CFrame.Angles(0, 0, math.rad(80 - 160 * anteil) + d * 0.08) * e.zOff
			if e.film then
				e.film.Color = Color3.fromHSV((t * 0.08 + e.m:GetPivot().X * 0.01) % 1, 0.4, 1)
				e.film.Transparency = 0.4 + 0.12 * math.sin(t * 3)
			end
		end
		-- fliegende Blasen: nach vorne (Duese), leicht hoch, verblassen
		local jetzt = os.clock()
		for i = #blasen, 1, -1 do
			local b = blasen[i]
			local a = jetzt - b.start
			if a > b.dauer then
				b.teil:Destroy()
				table.remove(blasen, i)
			else
				local g = math.min(1, a / 0.4)
				b.teil.Size = Vector3.one * b.groesse * (0.4 + 0.6 * g)
				b.teil.Position = b.von + b.vorne * (a * 7) + Vector3.new(b.seite * a * 1.5, a * (2 + b.groesse) + math.sin(a * 5) * 0.3, 0)
				if a > b.dauer - 0.6 then b.teil.Transparency = (a - (b.dauer - 0.6)) / 0.6 end
			end
		end
	end)
end

for name, fn in { Seifenladen = seifenladen, IndexStand = indexLaden, VerkaufStand = verkaufLaden, Blasenstab = blasenstab, Bestenliste = bestenliste, Training = trainingsplatz } do
	local l = hub:WaitForChild(name, 30)
	if l then fn(l) end
end

RunService.RenderStepped:Connect(function()
	local t = os.clock()
	for _, s in schritte do s(t) end
end)
