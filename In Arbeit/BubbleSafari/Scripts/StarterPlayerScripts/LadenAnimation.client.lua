-- Bubble Safari: Animationen der Laeden (nur Optik, laeuft auf dem Client).
--   Seifenladen: Seife dreht/wippt, Pumpe drueckt alle 3,2 s und pustet Blasen.
--   Tier-Index:  Teleskop schwenkt, Karussell aus Blasen mit Tieren kreist ueber der Kuppel.
--   Geraete:     Horn pustet Blasen, Glocke schwingt, Zahnraeder und das naechste Geraet auf dem Podest drehen sich.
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

local function geraeteLaden(laden)
	local G = require(game:GetService("ReplicatedStorage"):WaitForChild("TrainingsGeraet"))
	local ich = game:GetService("Players").LocalPlayer
	local hornAchse, glockenAchse, oben = laden:WaitForChild("HornAchse", 20), laden:WaitForChild("GlockenAchse", 20), laden:WaitForChild("PodestOben", 20)
	local horn, glocke, blase = laden:WaitForChild("Laden_Horn", 20), laden:WaitForChild("Laden_Glocke", 20), laden:WaitForChild("HornBlase", 20)
	local radA, radB, podest = laden:WaitForChild("Laden_ZahnradA", 20), laden:WaitForChild("Laden_ZahnradB", 20), laden:WaitForChild("Laden_Podest", 20)
	if not (hornAchse and glockenAchse and oben and horn and glocke and blase and radA and radB and podest) then return end
	local hOff, gOff = hornAchse.CFrame:ToObjectSpace(horn.CFrame), glockenAchse.CFrame:ToObjectSpace(glocke.CFrame)
	local bOff = hornAchse.CFrame:ToObjectSpace(blase.CFrame)
	local basisA, basisB, basisP, gross = radA.CFrame, radB.CFrame, podest.CFrame, blase.Size
	local ausstellung, stufe
	table.insert(schritte, function(t)
		-- naechstes kaufbares Geraet dreht sich auf dem Podest
		local st = math.min((ich:GetAttribute("Blasebalg") or 1) + 1, 10)
		if st ~= stufe then
			stufe = st
			if ausstellung then ausstellung:Destroy() end
			ausstellung = G.schaustueck(st)
			ausstellung:ScaleTo(math.min(6.4 / ausstellung:GetAttribute("Hoehe"), 7.6 / ausstellung:GetAttribute("Breite")))
			ausstellung.Parent = workspace
		end
		local dreh = CFrame.Angles(0, t * 0.5, 0)
		ausstellung:PivotTo(CFrame.new(oben.Position) * dreh)
		podest.CFrame = CFrame.new(basisP.Position) * dreh * basisP.Rotation
		radA.CFrame, radB.CFrame = basisA * CFrame.Angles(0, 0, t * 0.7), basisB * CFrame.Angles(0, 0, -t * 0.7)
		glocke.CFrame = glockenAchse.CFrame * CFrame.Angles(0, 0, math.sin(t * 2.2) * 0.14) * gOff
		-- Horn pustet alle 4 s: Blase waechst, schwebt davon, naechste kommt
		local x = (t % 4) / 4
		local wackel = if x < 0.12 then math.sin(x / 0.12 * math.pi) * 0.07 else 0
		horn.CFrame = hornAchse.CFrame * CFrame.Angles(wackel, 0, 0) * hOff
		local w = math.clamp(x / 0.45, 0, 1)
		local flug = math.max(0, x - 0.6) / 0.4
		blase.Size = gross * (0.15 + 0.85 * (1 - (1 - w) ^ 3))
		blase.CFrame = hornAchse.CFrame * bOff + Vector3.new(math.sin(t * 2) * flug, 9 * flug * flug, 0)
		blase.Transparency = 0.35 + 0.65 * math.clamp((flug - 0.6) / 0.4, 0, 1)
	end)
end

-- Wurfdeck: goldene Pustlinie pulsiert; Wasserfaelle: Textur rutscht nach unten
do
	local wurf = map:WaitForChild("Wurfplatz", 30)
	local linie = wurf and wurf:FindFirstChild("PustLinie")
	local decal = linie and linie:FindFirstChild("Linie")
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
		for _, tx in wasser do tx.OffsetStudsV = (-t * 9) % 16 end -- minus = Wasser faellt nach unten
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

for name, fn in { Seifenladen = seifenladen, IndexStand = indexLaden, GeraeteStand = geraeteLaden, Blasenstab = blasenstab, Bestenliste = bestenliste } do
	local l = hub:WaitForChild(name, 30)
	if l then fn(l) end
end

RunService.RenderStepped:Connect(function()
	local t = os.clock()
	for _, s in schritte do s(t) end
end)
