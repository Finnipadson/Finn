-- Bubble Safari: IntroMeteor (ModuleScript). Enthuellung "Meteoriteneinschlag" nach den Bildern des Users (Konzepte/cutscene-meteorit):
-- 1) die Blase spannt sich wie eine Feder und schiesst durch die Wolken hoch, 2) Stille im All, hinter ihr schiebt sich ein riesiger Meteorit ins Bild, Risse gluehen, zwei Augen gehen auf, er schluckt sie und zuendet,
-- 3) Ritt hinter dem brennenden Meteoriten durch drei Wolkendecken im Sturzflug auf die echte Karte zu, genau auf den Landeplatz, 4) vom Boden aus fuellt er den Himmel, alles haelt den Atem an, Einschlag,
-- 5) die Felsschale glueht im Krater, drei Schlaege von innen, Augen in Grossaufnahme, sie zerspringt und das Tier stemmt sich aus der Glut.
-- Bilder aus UI/szene_meteor_bauen.py, Meteorit und Krater aus Blender/_Skripte/szene_meteor.py (ReplicatedStorage.SzenenModelle.Meteor), Toene aus UI/szene_meteor_ton.py. Das All liegt HOCH ueber der Karte, der Ritt fliegt wirklich ueber die Karte.
-- landet = true: das Tier steht bei Handover, bruellt sofort, danach gibt es keinen Sprung mehr aus der Blase.
local RS = script.Parent
local T = require(RS:WaitForChild("SzenenTeile"))
local START, FLUG, ALL, KOMMT, DA, AUGE, SOG, ZUEND, RITT, UNTEN, EIN = 1.35, 1.72, 2.55, 3.25, 5, 5.5, 6.3, 6.66, 6.95, 9.4, 10.05
local RISS = { 4.75, 4.98, 5.16 }
local WOLKE = { RITT + 0.5, RITT + 1.15, RITT + 1.75 } -- der Meteorit durchschlaegt eine Wolkendecke
local KNACK = { EIN + 0.95, EIN + 1.35, EIN + 2.1 } -- Schlaege von innen gegen die Schale
local NAH, WEG_NAH, AUS = EIN + 1.6, EIN + 2.22, EIN + 2.45
local HAND = AUS + 1.2
local TRITT = { AUS + 0.62, AUS + 1.12 } -- zwei schwere Schritte aus der Glut
local M = { Handover = HAND, Duration = HAND + 1.6, Cues = {} }
for _, v in { { 0.02, "feder" }, { START, "start" }, { FLUG + 0.12, "wolke", 0.7 }, { FLUG + 0.45, "wolke", 0.5, 1.2 }, { ALL + 0.02, "stille" }, { KOMMT - 0.1, "riese" }, { RISS[1], "riss", 0.5 }, { RISS[2], "riss", 0.6, 0.9 }, { RISS[3], "riss", 0.7, 0.8 }, { AUGE, "auge" }, { AUGE + 0.42, "herz", 0.8 }, { SOG, "sog" }, { ZUEND, "zuendung" },
	{ RITT - 0.05, "ritt", nil, nil, true }, { WOLKE[1], "wolke", 0.8 }, { WOLKE[2], "wolke", 0.9, 0.9 }, { WOLKE[3], "wolke", 1, 0.8 }, { UNTEN, "pfeifen" }, { UNTEN + 0.12, "herz", 0.9 }, { EIN, "einschlag", nil, nil, true }, { EIN + 0.5, "glut", 0.5 }, { KNACK[1], "knack", 0.6 }, { KNACK[2], "knack", 0.8, 0.92 }, { NAH + 0.12, "auge", 0.55, 1.15 }, { KNACK[3], "knack", 1, 0.84 },
	{ AUS, "ausbruch", nil, nil, true }, { AUS + 0.2, "glut", 0.6 } } do table.insert(M.Cues, v) end
M.BILD = { tal = "rbxassetid://98826883343458", talrot = "rbxassetid://77637730659604", wolkenloch = "rbxassetid://106812206133205", all = "rbxassetid://93857110148903", rand1 = "rbxassetid://139091143910015", rand2 = "rbxassetid://115044715854065",
	glut = "rbxassetid://138308993982461", flamme = "rbxassetid://122242186377801", schweif = "rbxassetid://97771549607760", bug = "rbxassetid://97767952239585", druckring = "rbxassetid://88223900042907", blitz = "rbxassetid://73366947153160", risse = "rbxassetid://91284381338553", funke = "rbxassetid://109326222958503",
	rauch = "rbxassetid://92187853108573", dampf = "rbxassetid://82478581476740", staubwand = "rbxassetid://132782050972115", wolkenring = "rbxassetid://116871620573416", feuertunnel = "rbxassetid://139832860946779", streifen = "rbxassetid://116882671825562", glutrand = "rbxassetid://85191814595367", schein = "rbxassetid://80808897877359",
	felsheiss = "rbxassetid://80598859373896", felskalt = "rbxassetid://74433681410039" }
local HOCH = Vector3.new(0, 3000, 0)
local ease, pulse, feder, WEG = T.ease, T.pulse, T.feder, T.WEG
local V, C, A = Vector3.new, CFrame.new, CFrame.Angles
local sin, cos, tan, rad, max, min, clamp, pi = math.sin, math.cos, math.tan, math.rad, math.max, math.min, math.clamp, math.pi
local FLACH, UM = A(-pi / 2, 0, 0), A(0, pi, 0) -- liegt auf dem Boden; Front zur Kamera
local rgb = Color3.fromRGB
local WEISS, FEUER, GLUT, KALT = Color3.new(1, 1, 1), rgb(255, 138, 30), rgb(255, 92, 20), rgb(26, 14, 26)

function M.new(ctx)
	local speed = if ctx.short then 2 else 1
	local self = { Handover = M.Handover / speed, Duration = M.Duration / speed, Cues = {}, landet = true }
	local kurzTon = { feder = 1.7, start = 1.6, ritt = 1.9, pfeifen = 1.8, sog = 1.8 } -- muessen vor dem Schnitt zu Ende sein
	for _, v in M.Cues do
		if not (ctx.short and v[2] == "stille") then table.insert(self.Cues, { v[1] / speed, v[2], v[3], if ctx.short then (v[4] or 1) * (kurzTon[v[2]] or 1) else v[4], v[5] }) end
	end
	for i, z in TRITT do if ctx.beinlang then table.insert(self.Cues, { z / speed, "stampf", 0.35 + 0.5 * ctx.schwer, 1.25 - 0.4 * ctx.schwer - 0.05 * i }) end end
	local h, w, l, hub = ctx.petHeight, ctx.petWidth, ctx.petLength, ctx.hub or 0
	local stage, q = ctx.stage, clamp(ctx.quality, 0.3, 1)
	local ruhig, wenig = ctx.calm, ctx.wenig
	local travel = if ruhig then 0.4 else 1
	local aspect = max(0.18, ctx.aspect)
	local D0 = ctx.bubbleSize
	local s = max(h, w * 0.84, l * 0.65) -- Mass des Tiers
	local S = max(s, D0 * 0.75) -- Mass der Buehne in der Welt
	local Tl = T.neu("Meteor", ctx.parent, M.BILD)
	local flaechen = {}
	local function fl(...) local o = Tl.flaeche(...) table.insert(flaechen, o) return o end
	local function zeig(o, ...) o.dran = true Tl.zeig(o, ...) end
	local rng = Random.new(41)

	-- ---------- Teile ----------
	local vorlage = RS:WaitForChild("SzenenModelle"):WaitForChild("Meteor")
	local function mesh(name)
		local p = vorlage[name]:Clone()
		p.CFrame, p.Parent = WEG, Tl.ordner
		return p
	end
	-- Meteorit, Radius 1: Bloecke mit Platz und Richtung
	local kern, hoehle = mesh("Kern"), mesh("Hoehle")
	local met = { { p = kern, z = kern.Size, o = vorlage.Kern.Position }, { p = hoehle, z = hoehle.Size, o = vorlage.Hoehle.Position } }
	local fels = {}
	for i = 1, 14 do
		local p = mesh("Fels" .. i)
		local o = vorlage["Fels" .. i].Position
		local e = { p = p, z = p.Size, o = o, dir = o.Unit, fels = true, dreh = V(rng:NextNumber(-6, 6), rng:NextNumber(-6, 6), rng:NextNumber(-6, 6)), wucht = rng:NextNumber(0.75, 1.3) }
		fels[i] = e
		table.insert(met, e)
	end
	local augen = { mesh("Auge"), mesh("Auge") }
	local AZ = augen[1].Size
	local mR, mHeiss
	-- cf: Mitte (Front = Blickrichtung), auf = so weit klaffen die Bloecke, lid = Augen offen
	local function meteor(cf, r, auf, heiss, lid, glut)
		if mR ~= r then mR = r for _, e in met do e.p.Size = e.z * r end end
		if mHeiss ~= heiss then mHeiss = heiss for _, e in fels do e.p.TextureID = if heiss then M.BILD.felsheiss else M.BILD.felskalt end end
		for i, e in met do e.p.CFrame = cf * C(e.o * r * (if e.fels then 1 + auf else 1)) end
		if kern.Color ~= glut then kern.Color = glut end
		for i, p in augen do
			if lid > 0.02 then
				local x = if i == 1 then 1 else -1
				p.Size = V(AZ.X * 1.25, AZ.Y * 1.5 * lid, AZ.Z) * r
				p.CFrame = cf * C(V(x * 0.3, 0.13, -0.87) * r) * (if i == 1 then CFrame.identity else UM)
			elseif p.CFrame ~= WEG then p.CFrame = WEG end
		end
	end
	local function meteorWeg()
		if kern.CFrame == WEG and augen[1].CFrame == WEG then return end
		for _, e in met do e.p.CFrame = WEG end
		for _, p in augen do p.CFrame = WEG end
	end
	-- lose Felsen: sechs kreisen um den Meteoriten, der Rest huepft, schwebt und fliegt
	local kreis = {}
	for i = 1, 6 do kreis[i] = { p = mesh("Splitter"), g = rng:NextNumber(0.13, 0.2), h = rng:NextNumber(-0.7, 0.7), w = i * pi / 3 + rng:NextNumber(-0.3, 0.3) } end
	local krater = { { p = mesh("KraterErde") }, { p = mesh("KraterGras") }, { p = mesh("KraterGlut") } }
	local Kr = max(1.32 * s, 0.95 * w, 0.8 * l) -- aeusserer Radius
	for _, e in krater do
		local v = vorlage[e.p.Name]
		e.off = C((v.Position - V(0, 0, 6)) * V(1, 0.55, 1) * Kr)
		e.p.Size = v.Size * V(1, 0.55, 1) * Kr -- flach, sonst verdeckt der Rand das Tier
	end
	local Rs = min(0.52 * Kr, 0.8 * s) -- Felsschale im Krater
	local brocken = {}
	for i = 1, math.floor(26 * q) + 8 do
		local p = mesh("Splitter")
		local wi = i * 2.4
		local r = V(cos(wi), 0, sin(wi))
		if i % 3 ~= 0 then p.TextureID, p.Color = "", (if i % 3 == 1 then rgb(112, 74, 56) else rgb(116, 134, 40)) end -- Erde und Gras
		brocken[i] = { p = p, z = p.Size, r = r, g = rng:NextNumber(0.07, 0.17) * S, weit = rng:NextNumber(0.7, 2.1), ph = rng:NextNumber(0, 6), hoch = rng:NextNumber(0.5, 1),
			v = r * rng:NextNumber(0.9, 3) + V(0, rng:NextNumber(1.8, 3.8), if i % 4 == 0 then rng:NextNumber(1.5, 3) else 0.4), dreh = V(rng:NextNumber(-7, 7), rng:NextNumber(-7, 7), rng:NextNumber(-7, 7)) }
	end
	-- dunkle Halme dicht vor der Linse
	local halme = {}
	for i = 1, 8 do
		local p = Tl.teil("Halm", rgb(58, 92, 22))
		p.Material, p.Transparency, p.CFrame = Enum.Material.SmoothPlastic, 0, WEG
		halme[i] = { p = p, x = ({ -1, -0.8, -0.63, -0.45, 0.5, 0.68, 0.85, 1.02 })[i], hoch = rng:NextNumber(0.12, 0.3), k = rng:NextNumber(-0.35, 0.35) }
	end

	-- Meer unter der Karte und Wolkenbaenke ueber ihren Kanten, nur im Sturzflug
	local meer, baenke = {}, {}
	local vorwaerts = if stage.LookVector.Z >= 0 then 1 else -1
	for i = 1, 12 do
		local wand = i > 9 -- senkrecht dahinter: heller Dunst, sonst schaut der dunkle Himmel hervor
		local p = Tl.teil("Meer", if wand then rgb(84, 160, 236) else rgb(16, 96, 196))
		p.Material, p.CFrame, p.Size = Enum.Material.Neon, WEG, (if wand then V(2048, 2048, 4) else V(2048, 4, 2048)) -- geparkt unsichtbar, sonst haengt es am Himmel
		meer[i] = { p = p, cf = if wand then C((i % 3 - 1) * 2046, 900, stage.Position.Z + vorwaerts * 2350) else C((i % 3 - 1) * 2046, -110, stage.Position.Z + vorwaerts * (((i - 1) // 3) * 2046 - 1700)) }
	end
	-- Nebel im Weltall aus: Roblox mischt sonst das Himmelsbild der Welt (Pilze, Huegel) ueber alles Ferne
	local luft, luftWerte = game:GetService("Lighting"):FindFirstChildOfClass("Atmosphere"), nil
	local function nebel(an)
		if not luft or an == (luftWerte == nil) then return end
		if an then luft.Density, luft.Haze, luftWerte = luftWerte[1], luftWerte[2], nil
		else luftWerte = { luft.Density, luft.Haze } luft.Density, luft.Haze = 0, 0 end
	end
	for i = 1, 32 do
		local seite, k = if i % 2 == 0 then 1 else -1, (i - 1) // 2
		local aussen = i > 24 -- einzelne Wolken weit draussen ueber dem Meer
		local x = if aussen then rng:NextNumber(430, 760) else 312 + rng:NextNumber(-10, 26)
		local z = if aussen then (k - 12) * 520 - 500 else k * 190 - 900
		baenke[i] = { o = fl("rauch", rgb(244, 240, 252), 0.15, 1.2), g = rng:NextNumber(310, 380), cf = C(seite * x, (if aussen then 20 else 92) + rng:NextNumber(0, 30), stage.Position.Z + vorwaerts * z) * A(0, rng:NextNumber(0, 6), 0) * FLACH }
	end

	-- ---------- Flaechen, von hinten nach vorn ----------
	local tal, talrot = fl("tal", nil, 0, 1), fl("talrot", nil, 0, 1.1)
	local grund = fl(nil, rgb(40, 96, 214), 0, 1)
	local all = fl("all", nil, 0, 1.15)
	local rand = { fl("rand1", nil, 0, 1.15), fl("rand2", nil, 0, 1.15) }
	local aura = fl("schein", rgb(90, 190, 255), 0.9, 1.4) -- kalter Lichtsaum um den Riesen
	local loch = { fl("wolkenloch", nil, 0, 1.15), fl("wolkenloch", nil, 0, 1.15) }
	local ringe = {}
	for i = 1, 3 do ringe[i] = { fl("wolkenring", rgb(255, 214, 190), 0, 1.1), fl("druckring", nil, 0.8, 1.6) } end
	local flammen = {}
	for i = 1, 5 do flammen[i] = fl("flamme", nil, 0.5, 1.5) end
	local schweife = {}
	for i = 1, 9 do schweife[i] = fl("schweif", nil, 0.6, 1.5) end
	local bug, glanz = fl("bug", nil, 0.7, 1.7), fl("schein", rgb(255, 214, 140), 1, 2)
	local tunnel = { fl("feuertunnel", nil, 0.35, 1.15), fl("feuertunnel", nil, 0.35, 1.15) }
	local streifen = { fl("streifen", nil, 1, 1.3), fl("streifen", nil, 1, 1.3) }
	local glutrand = fl("glutrand", nil, 0.8, 1.1)
	local dampf, welle, boden = fl("dampf", nil, 0.1, 1.2), fl("wolkenring", rgb(255, 226, 196), 0.1, 1), fl("schein", FEUER, 1, 1.6)
	local druck, blitz, dom = fl("druckring", nil, 0.9, 2.2), fl("blitz", nil, 0.9, 2.2), fl("bug", nil, 0.9, 2.2)
	local risse, becken, wand = fl("risse", nil, 0.9, 2), fl("glut", nil, 0.35, 1.3), {}
	for i = 1, 4 do wand[i] = fl("staubwand", rgb(255, 150, 84), 0.15, 1.1) end
	local augenlicht, hinten = fl("schein", WEISS, 1, 1.6), fl("schein", rgb(255, 120, 30), 0.9, 1.6)
	local function farb(o, c) if o.f ~= c then o.f = c o.e.Color = ColorSequence.new(c) end end
	local function stufig(x) return math.floor(x * 24 + 0.5) / 24 end -- Farben nur in Schritten neu setzen
	local hellblitz = if wenig or ruhig then rgb(96, 44, 18) else rgb(255, 240, 210)

	-- ---------- Teilchen ----------
	local function zahl(...) return NumberSequence.new(...) end
	local K = NumberSequenceKeypoint.new
	local buehne = Tl.teil("Boden", FEUER)
	buehne.Size, buehne.CFrame = V(1.2 * S, 0.2, 1.2 * S), stage * C(0, 0.3, 0)
	local staub = Tl.teilchen(buehne, { Texture = M.BILD.rauch, Color = ColorSequence.new(rgb(240, 220, 196)), LightEmission = 0.1, Size = zahl(0.2 * S, 0.7 * S), Transparency = zahl({ K(0, 1), K(0.08, 0.6), K(0.5, 0.8), K(1, 1) }), Lifetime = NumberRange.new(0.6, 1.1), Speed = NumberRange.new(1.2 * S, 2.6 * S), Drag = 2.5, SpreadAngle = Vector2.new(88, 88), RotSpeed = NumberRange.new(-40, 40) })
	local qualm = Tl.teilchen(buehne, { Texture = M.BILD.rauch, Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, rgb(255, 176, 90)), ColorSequenceKeypoint.new(0.4, rgb(226, 104, 52)), ColorSequenceKeypoint.new(1, rgb(110, 60, 66)) }), LightEmission = 0.15, Size = zahl(0.6 * S, 2.2 * S), Transparency = zahl({ K(0, 1), K(0.06, 0.4), K(0.35, 0.72), K(1, 1) }), Lifetime = NumberRange.new(0.7, 1.7), Speed = NumberRange.new(1.5 * S, 5 * S), Drag = 3, SpreadAngle = Vector2.new(75, 75), RotSpeed = NumberRange.new(-50, 50) })
	local asche = Tl.teilchen(buehne, { Texture = M.BILD.funke, Size = zahl(0.06 * S, 0), Transparency = zahl(0, 0.6), Lifetime = NumberRange.new(0.9, 1.9), Speed = NumberRange.new(0.5 * S, 1.7 * S), Acceleration = V(0, 0.5 * S, 0), Rate = 40 * q, SpreadAngle = Vector2.new(50, 50), Brightness = 3 })
	local regen = Tl.teilchen(buehne, { Texture = M.BILD.funke, Size = zahl(0.11 * S, 0.02 * S), Transparency = zahl(0, 0.3), Lifetime = NumberRange.new(0.8, 1.7), Speed = NumberRange.new(2 * S, 5.5 * S), Drag = 0.8, Acceleration = V(0, -3.4 * S, 0), SpreadAngle = Vector2.new(65, 65), Brightness = 4 })
	local vorn = Tl.teil("Vorn", FEUER) -- weit vor der Kamera, wirft Funken und Wolkenfetzen entgegen
	vorn.Size = V(46, 40, 1)
	local entgegen = Tl.teilchen(vorn, { Texture = M.BILD.schein, Color = ColorSequence.new(rgb(255, 220, 130), GLUT), Size = zahl(0.5), Transparency = zahl(0), Squash = zahl(2.4), Orientation = Enum.ParticleOrientation.VelocityParallel, Rotation = NumberRange.new(0), RotSpeed = NumberRange.new(0), EmissionDirection = Enum.NormalId.Back, Lifetime = NumberRange.new(0.5, 0.8), Speed = NumberRange.new(130, 190), SpreadAngle = Vector2.new(8, 8), Rate = 70 * q, Brightness = 4 })
	local fetzen = Tl.teilchen(vorn, { Texture = M.BILD.rauch, Color = ColorSequence.new(rgb(255, 226, 214)), LightEmission = 0.05, Size = zahl(9, 17), Transparency = zahl({ K(0, 1), K(0.25, 0.35), K(1, 0.5) }), EmissionDirection = Enum.NormalId.Back, Lifetime = NumberRange.new(0.75, 1), Speed = NumberRange.new(110, 150), SpreadAngle = Vector2.new(14, 14), Rate = 16 * q, Brightness = 1 })
	local licht = Instance.new("PointLight")
	licht.Shadows, licht.Color, licht.Range, licht.Brightness = false, FEUER, min(60, 5 * S), 0
	local lampe = Tl.teil("Lampe", FEUER)
	lampe.Size, licht.Parent = V(0.1, 0.1, 0.1), lampe

	-- ---------- Masse der Kamera ----------
	local eng = min(aspect, 1.78)
	local dFeder = clamp(2.75 * D0 / eng, 1.5 * D0, 3.7 * D0)
	local dUnten = max(2.4 * S, 1.7 * S / eng)
	local Rm = max(1.15 * Rs, 0.85 * S) -- der fallende Meteorit
	local dKrater = Kr * clamp(1.75 * 1.6 / eng, 1.75, 3.4)
	local dTier = max(h * 0.5 / 0.84, w * 0.5 / 0.8 / eng) / tan(rad(26)) + 0.45 * l -- das Tier fuellt am Ende das Bild
	local gang = if ctx.beinlang then { g = 0, weg = 0, staerke = 0, schritt = min(0.5, 0.36 * s / h) } else nil
	local einmal = {}
	local function mal(n, t, ab, f) if t >= ab and not einmal[n] then einmal[n] = true if t < ab + 0.3 then f() end end end
	local result, dead, jetzt = {}, false, 0
	local metOrt = V(0, 0, 0)
	-- Himmel und Licht der Landewelt festhalten, solange die Kamera ueber andere Welten fliegt (liest WeltStimmung.client.lua)
	local fest
	local function stimmung(z)
		if fest == z then return end
		fest = z
		if workspace.CurrentCamera then workspace.CurrentCamera:SetAttribute("StimmungZ", z) end
	end
	-- Sturzflug: Ort des Meteoriten ueber der Karte, Blick (-Z) immer auf den Landeplatz
	local function sturz(x)
		local weit = if ruhig then 760 - 560 * x else 1180 - 1095 * x ^ 1.3
		local steil = rad(45 + 8 * x)
		local quer = 0.24 * (1 - x) ^ 1.5 * travel
		local r = V(sin(quer) * cos(steil), sin(steil), cos(quer) * cos(steil))
		return stage * CFrame.lookAt(r * weit, Vector3.zero)
	end
	function self:destroy()
		nebel(true)
		if dead then return end
		dead = true
		stimmung(nil)
		Tl.weg()
	end

	-- Stoesse von innen: die Schale klafft kurz auf
	local function klopf(t)
		local x = 0
		for i, z in KNACK do x += (0.05 + 0.035 * i) * ease(t, z - 0.02, z + 0.03) * pulse(t, z + 0.03, 0.22) + 0.025 * i * ease(t, z, z + 0.05) end
		return x
	end

	function self:step(time)
		if dead then return result end
		local t = time * speed
		jetzt = t
		local oben = t >= FLUG and t < UNTEN
		local ritt = t >= RITT and t < UNTEN
		local wo = if ritt then sturz((t - RITT) / (UNTEN - RITT)) elseif oben then stage + HOCH else stage
		self.wo = wo
		result.versatz = wo.Position - stage.Position -- im Ritt jedes Bild neu, so haengt die Kamera nicht nach
		stimmung(if ritt then stage.Position.Z else nil)
		result.schnitt = if t < FLUG then 0 elseif t < ALL then 1 elseif t < RITT then 2 elseif t < UNTEN then 3 elseif t < EIN then 4 elseif t < NAH then 5 elseif t < WEG_NAH then 6 else 7
		result.fest, result.flash = 13, 0
		-- ---------- Blase ----------
		local druckt = ease(t, 0.08, 1.15)
		local los = max(0, (t - START) / (FLUG - START))
		result.stauch = if t < START then -0.56 * druckt - 0.02 * sin(t * 34) * druckt else 0.5 * pulse(t, START, 0.5)
		result.zittern = 0.05 * druckt * (if t < START then 1 else 0)
		local blase, gr
		if t < FLUG then blase, gr = V(0, D0 / 2 * (1 + result.stauch) + 7 * S * los ^ 1.6, 0), 1
		elseif t < ALL then
			local x = (t - FLUG) / (ALL - FLUG)
			blase, gr = V(0.25 * sin(t * 9), 0.7 + 0.2 * sin(t * 7), -13 - 7 * x), 3.6 / D0
		else
			local ein = ease(t, SOG, ZUEND - 0.05)
			blase, gr = V(0, 0.25 * sin(t * 1.4), -30):Lerp(V(0, 3, -52), ein ^ 1.5), 2.1 / D0 * (1 - 0.75 * ein)
		end
		result.blase, result.blasenGr, result.blaseWeg = (wo * C(blase)).Position, gr, t >= ZUEND - 0.05
		self.blasenOrt = blase
		-- ---------- Tier ----------
		local da = t >= AUS
		local rauf = ease(t, AUS + 0.02, AUS + 0.46)
		if gang then
			local g = 2 * clamp((t - AUS - 0.3) / (HAND - 0.06 - AUS - 0.3), 0, 1)
			gang.g, gang.weg, gang.staerke = g, g / 2 * gang.schritt, ease(t, AUS + 0.3, AUS + 0.42) * (1 - ease(t, HAND - 0.14, HAND))
		end
		local zurueck = (if gang then gang.schritt * h else 0.3 * s) * (1 - ease(t, AUS + 0.25, HAND - 0.04))
		result.gang, result.gleitet = if da then gang else nil, gang == nil
		result.approach, result.schritte, result.open, result.farbig = 0, 0, da, da
		result.umriss, result.rand, result.fuellung = FEUER, 0.55 * (1 - ease(t, HAND - 0.4, HAND)), 0
		result.augen, result.lit = rgb(255, 252, 235), if da then 1 else 0
		result.ducken = if da then 1 - ease(t, AUS + 0.12, AUS + 0.5) + 0.6 * ease(t, HAND - 0.28, HAND - 0.12) * (1 - ease(t, HAND - 0.1, HAND)) else 0.01
		result.maul = 0.4 * ease(t, AUS + 0.2, AUS + 0.35) * (1 - ease(t, HAND - 0.35, HAND - 0.2))
		result.fliegt = 0
		local pet = V(0, hub * rauf - 0.55 * h * (1 - rauf), -zurueck)
		result.pose = stage * C(pet + V(0, h * 0.5, 0))
		-- ---------- Kamera ----------
		local cam, ziel, fov
		if t < FLUG then
			local x = ease(t, 0, 1.2)
			local d = dFeder * (1.12 - 0.2 * x * travel)
			cam = V((0.3 - 0.3 * x) * D0 * travel, max(0.9, 0.16 * D0), d)
			ziel = V(0, D0 * (0.42 - 0.08 * x), 0):Lerp(V(0, 5 * S, 0), min(1, los ^ 1.3))
			fov = 60 - 6 * x * travel + 24 * min(1, los) * travel
			result.shake = 0.012 * D0 * druckt + 0.12 * D0 * pulse(t, START, 0.35)
		elseif t < ALL then
			local x = (t - FLUG) / (ALL - FLUG)
			cam, ziel, fov = V(0, 0, 0), V(0, 0.4, -20), 74 + 14 * (1 - x) * travel
			result.shake = 0.34 * (1 - 0.6 * x)
		elseif t < RITT then
			local x = ease(t, ALL, AUGE)
			local ruck = pulse(t, AUGE, 0.5) * ease(t, AUGE - 0.02, AUGE)
			local hin = ease(t, ZUEND, RITT) ^ 2
			cam = V((1.6 - 1.6 * x) * travel, 0.3 * (1 - x), (2.5 * x + 1.4 * ruck - 14 * hin) * travel)
			ziel = V(0, 0.6 * x, -30)
			fov = 50 + (3.5 * ruck + 16 * hin) * travel
			result.shake = 0.1 * ease(t, KOMMT + 0.6, DA) * (1 - 0.6 * ease(t, DA, AUGE)) + 0.22 * ruck + 0.12 * ease(t, SOG, ZUEND) + 0.7 * pulse(t, ZUEND, 0.35)
			for _, z in RISS do result.shake += 0.18 * pulse(t, z, 0.2) end
		elseif t < UNTEN then -- Meteorit hat hier Radius 6
			local x = (t - RITT) / (UNTEN - RITT)
			local weit = clamp(1.5 / eng, 0.9, 1.75)
			cam = V(1.6 * sin(t * 1.7) * travel, 12.5 * weit, (25 - 4.5 * ease(x, 0, 0.35) * travel + 5 * ease(x, 0.75, 1) * travel) * weit)
			ziel = V(0, 2.6, -26)
			fov = 74 + (10 * x + 7 * ease(x, 0.8, 1)) * travel
			result.shake = 0.2 + 0.25 * x
			for _, z in WOLKE do fov += 5 * pulse(t, z, 0.3) * travel result.shake += 0.55 * pulse(t, z, 0.3) end
		elseif t < EIN then
			local x = (t - UNTEN) / (EIN - UNTEN)
			cam = V(-0.3 * S, max(0.9, 0.1 * S), dUnten * (1.04 - 0.06 * x * travel))
			ziel = V(0, 1.2 * S, 0)
			fov = 76 - 5 * x * travel
			result.shake = 0.03 * S * pulse(t, UNTEN, 0.3) + 0.012 * S * x
		elseif t < NAH then
			local x = ease(t, EIN, NAH)
			cam = V(0.32 * Kr * (1 - x) * travel, Kr * (0.5 + 0.06 * x), dKrater * (1.12 - 0.22 * x * travel + 0.12 * pulse(t, EIN, 0.6) * travel))
			ziel = V(0, 0.3 * Kr, 0)
			fov = 54 + (16 * pulse(t, EIN, 0.55) - 2.5 * (pulse(t, KNACK[1], 0.22) + pulse(t, KNACK[2], 0.22))) * travel
			result.shake = 0.13 * Kr * pulse(t, EIN, 0.75) + 0.03 * Kr * pulse(t, KNACK[1], 0.25) + 0.045 * Kr * pulse(t, KNACK[2], 0.28)
		elseif t < WEG_NAH then -- Augen in Grossaufnahme
			local x = (t - NAH) / (WEG_NAH - NAH)
			cam = metOrt + V(0.25 * Rs * (1 - x) * travel, 0.24 * Rs, Rs * (2.5 - 0.45 * x * travel) * clamp(1.15 / eng, 1, 1.9))
			ziel = metOrt + V(0, 0.13 * Rs, 0.5 * Rs)
			fov = 42
			result.shake = 0.012 * Rs + 0.09 * Rs * pulse(t, KNACK[3], 0.3)
		else
			local x = ease(t, AUS + 0.05, AUS + 0.85)
			local d = dTier
			cam = V(-0.22 * s * (1 - x) * travel, h * 0.08 + 0.3 * Kr * (1 - 0.35 * x), d * (1.25 - 0.37 * x * travel - 0.06 * ease(t, AUS + 0.8, HAND) * travel + 0.2 * pulse(t, AUS, 0.6) * ease(t, AUS - 0.02, AUS + 0.02) * travel))
			ziel = V(0, (if da then hub * 0.8 + h * (0.36 + 0.13 * x) else 0.3 * Kr), 0)
			fov = 52 + 13 * pulse(t, AUS, 0.5) * travel
			result.shake = 0.1 * s * pulse(t, AUS, 0.55)
			if gang then for _, z in TRITT do result.shake += (0.012 + 0.03 * ctx.schwer) * s * pulse(t, z, 0.2) end end
		end
		if ruhig then result.shake = 0 end
		result.camera = wo * CFrame.lookAt(cam, ziel)
		result.weite, result.fov = (ziel - cam).Magnitude, fov
		-- ---------- Farbstich, Licht, Teilchen ----------
		local rot = if t < UNTEN then 0 else 1 - ease(t, HAND - 0.1, M.Duration - 0.1)
		result.dark = if t < FLUG then 0.2 * ease(t, 0, 0.6) else 0.3 * rot + (if t >= EIN + 0.4 and t < AUS then 0.2 * (1 - pulse(t, KNACK[1], 0.3) - pulse(t, KNACK[2], 0.3)) else 0)
		result.stich = if t < FLUG then rgb(255, 226, 206) else rgb(255, 202, 164)
		asche.Enabled = t >= UNTEN
		entgegen.Enabled = t >= RITT and t < UNTEN - 0.2
		fetzen.Enabled = (t >= RITT and t < UNTEN - 0.3) or (t >= FLUG and t < ALL - 0.5)
		vorn.CFrame = if oben then wo * C(0, 8, -105) else WEG
		mal("klar1", t, ALL, function() fetzen:Clear() end) -- im All haengt keine Wolke mehr
		mal("klar2", t, UNTEN, function() fetzen:Clear() entgegen:Clear() end)
		mal("drueck", t, 0.35, function() staub:Emit(math.ceil(10 * q)) end)
		mal("start", t, START, function() staub:Emit(math.ceil(20 * q)) end)
		mal("ein", t, EIN, function() qualm:Emit(math.ceil(34 * q)) regen:Emit(math.ceil(80 * q)) end)
		for i, z in KNACK do if i < 3 then mal("k" .. i, t, z, function() regen:Emit(math.ceil(12 * i * q)) end) end end
		mal("aus", t, AUS, function() qualm:Emit(math.ceil(8 * q)) regen:Emit(math.ceil(90 * q)) end)
		lampe.CFrame = stage * C(0, 0.9 * s, 0.7 * s)
		licht.Brightness = if t < UNTEN then 0 else (if t < EIN then 3 * ease(t, UNTEN, EIN) else 1.6 + 3 * pulse(t, EIN, 0.6) + 4 * pulse(t, AUS, 0.7) * ease(t, AUS - 0.01, AUS)) * rot
		if t >= M.Duration then self:destroy() end
		return result
	end

	-- nach der Kamera: alles ausrichten
	function self:bild(cf, fov, seiten)
		if dead then return end
		local t = jetzt
		local w1, flug, still, ritt, unten, nach = t < FLUG, t >= FLUG and t < ALL, t >= ALL and t < RITT, t >= RITT and t < UNTEN, t >= UNTEN and t < EIN, t - EIN
		local wo = self.wo
		Tl.vorladen = if t < AUS then cf else nil
		for _, o in flaechen do o.dran = nil end
		-- fuellt das Bild, ohne es zu verzerren (Seitenverhaeltnis a)
		local function voll(o, weit, a, alpha, zoom)
			o.dran = true
			local f = max(1, seiten / a) * (zoom or 1)
			Tl.schirm(o, cf, fov, seiten, weit, a * f / seiten, f, alpha)
		end
		local function rund(o, weit, g, alpha, y, dreh) -- g = Durchmesser in Bildhoehen
			o.dran = true
			Tl.schirm(o, cf, fov, seiten, weit, g / seiten, g, alpha, 0, y, dreh)
		end
		local zu = cf.Rotation
		local bp = result.blase
		local gross = max(1, seiten)
		local achse = V(cf.Position.X - stage.X, 0, cf.Position.Z - stage.Z).Unit
		local function senk(p) return CFrame.lookAlong(p, -achse) end
		local klopft = klopf(t)

		-- ---------- Welt: Tal, Halme, Steine ----------
		if w1 then Tl.himmel(tal, cf, fov, seiten, dFeder + 7 * S, 0.62, ease(t, 0.02, 0.35)) tal.dran = true end
		if t >= UNTEN then Tl.himmel(talrot, cf, fov, seiten, max(dUnten, dKrater) + 7 * S, 0.62, 1 - ease(t, HAND + 0.4, HAND + 1.3)) talrot.dran = true end
		for i, e in halme do
			if w1 or unten then
				local d, H = if w1 then dFeder else dUnten, 2 * tan(rad(35))
				local z = 0.5 * d
				local breit = 0.05 * z * H
				local hoch = e.hoch * z * H
				e.p.Size = V(breit, hoch, breit * 0.6)
				local weg = if w1 then e.k + (if e.x < 0 then 0.5 else -0.5) * pulse(t, START, 0.6) * ease(t, START, START + 0.05) else e.k + (if e.x < 0 then 0.35 else -0.35)
				e.p.Color = if unten then rgb(74, 34, 12) else rgb(58, 92, 22)
				e.p.CFrame = stage * C(e.x * 0.5 * z * H * eng, hoch * 0.42, d - z) * A(0.12, i, weg)
			elseif e.p.CFrame ~= WEG then e.p.CFrame = WEG end
		end
		for i, b in brocken do
			local p, alpha = nil, 0
			local g = b.g
			if w1 then
				local a = ease(t, 0.15, 1.1)
				p = b.r * V(1, 1, 0.45) * (0.7 + 0.6 * b.weit) * D0 + V(0, g * 0.5 + a * 0.3 * D0 * b.hoch ^ 3 * math.abs(sin(t * (9 + i % 4) + b.ph)), 0)
				g *= 0.4
				if t > START then local x = t - START p += b.r * V(6, 0, 2) * S * x + V(0, 5 * S * x * b.hoch, 0) end
			elseif unten then -- Steine steigen auf und bleiben stehen
				p = b.r * b.weit * 1.15 * S + V(0, g * 0.5 + 0.75 * S * b.hoch * ease(t, UNTEN - 0.1, EIN), 0)
			elseif nach >= 0 and nach < 1.7 then
				p = b.r * 0.6 * Kr + b.v * S * nach - V(0, 2.6 * S * nach * nach, 0)
				g *= 1.5
				p = V(p.X, max(p.Y, g * 0.4), p.Z)
				alpha = ease(nach, 1.2, 1.7)
			end
			if p then
				if b.gr ~= g then b.gr = g b.p.Size = b.z * g end
				local x = if nach >= 0 then min(nach, 1.2) else t * 0.25
				b.p.CFrame = stage * C(p) * A(b.dreh.X * x, b.dreh.Y * x, b.dreh.Z * x)
				b.p.Transparency = alpha
			elseif b.p.CFrame ~= WEG then b.p.CFrame = WEG end
		end
		if w1 then
			local spann = ease(t, 0.3, 1.2)
			zeig(boden, stage * C(0, 0.1, 0) * FLACH, 3 * D0, 3 * D0, 0.5 * spann * (0.8 + 0.2 * sin(t * 30)))
			farb(boden, rgb(255, 214, 236))
			zeig(glanz, senk((stage * C(0, 2.4 * S, 0)).Position), 0.7 * D0, 7 * S, 0.35 * spann)
			local x = clamp((t - START) / 0.5, 0, 1)
			zeig(welle, stage * C(0, 0.25, 0) * FLACH, D0 * (1.6 + 7 * x), D0 * (1.6 + 7 * x), if t >= START then 0.9 * (1 - x) else 0.35 * spann)
			local yb = self.blasenOrt.Y
			if t >= START then zeig(dampf, senk((stage * C(0, yb * 0.5, 0)).Position), 0.95 * D0, yb + 0.3 * D0, 1) end
			zeig(blitz, C(bp) * zu, 2.6 * D0, 2.6 * D0, pulse(t, START, 0.25) * ease(t, START - 0.03, START))
		end

		-- ---------- Flug nach oben ----------
		if flug then
			local x = (t - FLUG) / (ALL - FLUG)
			farb(grund, rgb(74, 146, 240):Lerp(rgb(12, 18, 70), stufig(ease(x, 0.1, 0.8))))
			voll(grund, 420, 1.78, 1, 1.3)
			voll(all, 400, 1.78, ease(x, 0.35, 0.95), 1.25)
			for i, o in loch do
				local u = (x * 1.35 + (i - 1) * 0.5)
				if u < 1 then rund(o, 60 - 10 * i, gross * (0.5 + 3.4 * u ^ 2.4), ease(u, 0, 0.12) * (1 - ease(u, 0.85, 1)), 0.02, i * 2 + x * travel) end
			end
			for i, o in streifen do
				local u = (x * 3 + i / 2) % 1
				rund(o, 8 - i, 1.5 * gross * (0.6 + 1.6 * u), 0.55 * ease(u, 0, 0.3) * (1 - ease(u, 0.7, 1)) * (1 - ease(x, 0.7, 1)), 0.02, i * 2.1)
			end
			-- Dampfspur von der Blase bis unter die Linse
			local a, b = self.blasenOrt - V(0, 0.6, 0), V(0, -4.2, -2.5)
			local m = (a + b) / 2
			local up = (a - b).Unit
			local vorwaerts = -(V(0, 0.8, 0.6) - up * up:Dot(V(0, 0.8, 0.6))).Unit
			zeig(dampf, wo * CFrame.fromMatrix(m, vorwaerts:Cross(up), up, -vorwaerts), 4.6, (a - b).Magnitude * 1.04, 1 - 0.5 * ease(x, 0.7, 1))
			zeig(glanz, C(bp) * zu * C(0, -0.6, 2.2), 6, 6, 0.6)
		end

		-- ---------- Weltall ----------
		if still then
			local zoom = 1.06 + 0.05 * ease(t, ALL, RITT)
			voll(all, 380, 1.78, 1, zoom)
			local k = max(0.66, seiten / 1.63) * (1 + 0.5 * ease(t, ZUEND, RITT))
			local ein = ease(t, ZUEND, RITT)
			for i, o in rand do
				o.dran = true
				Tl.schirm(o, cf, fov, seiten, 40, 0.4685 * 1.742 * k / seiten, 0.32 * k, 1, (if i == 1 then -1 else 1) * 0.2338 * 1.742 * k / seiten, -0.5 + 0.155 * k - 0.03 * ease(t, KOMMT, DA) - 0.14 * ein)
			end
			local kommt = ease(t, KOMMT, DA)
			local R = 35 * clamp(eng / 1.35, 0.55, 1)
			local ort = V(80 * (1 - kommt), 6 + 78 * (1 - kommt), -104 + 14 * kommt) + V(0, -3 * ein ^ 2, 16 * ein)
			local risse2 = 0
			for i, z in RISS do risse2 += ease(t, z, z + 0.08) / 3 end
			local heiss = t >= RISS[1]
			local glut = KALT:Lerp(FEUER, stufig(risse2 * (0.75 + 0.25 * sin(t * 5)) ))
			if t >= ZUEND then glut = rgb(255, 214, 120) end
			local lid = feder(t, AUGE, 0.35) * (1 - 0.35 * pulse(t, AUGE + 0.42, 0.2) * ease(t, AUGE + 0.4, AUGE + 0.43))
			local bebt = 0.25 * (ease(t, SOG, ZUEND) + ein) * travel
			metOrt = ort + V(bebt * sin(t * 61), bebt * sin(t * 53), 0)
			meteor(wo * C(metOrt) * A(-0.3 * (1 - kommt) + 0.04 * sin(t * 0.9), 0.9 * (1 - kommt) + 0.05 * sin(t * 0.7), 0.5 * (1 - kommt)) * UM, R, 0.03 * risse2 + 0.05 * pulse(t, AUGE, 0.4) * ease(t, AUGE - 0.02, AUGE) + 0.05 * ein, heiss, lid, glut)
			for i, e in kreis do
				local wi = e.w + t * 0.55
				local g = e.g * R * 0.8
				if e.gr ~= g then e.gr = g e.p.Size = vorlage.Splitter.Size * g end
				e.p.CFrame = wo * C(ort + V(cos(wi) * 1.45 * R, e.h * 0.8 * R + 0.2 * R * sin(wi), sin(wi) * 0.9 * R)) * A(t + i, t * 0.7, i)
			end
			local mp = (wo * C(ort)).Position
			zeig(aura, C(mp) * zu * C(0, 0, -1.2 * R), 5.6 * R, 5.6 * R, 0.75 * ease(t, KOMMT, KOMMT + 0.6) * (1 - ein))
			zeig(hinten, C(mp) * zu * C(0, 0, -1.1 * R), 3.4 * R * (1 + 0.5 * ein), 3.4 * R * (1 + 0.5 * ein), 0.35 * risse2 + 0.6 * ein)
			zeig(augenlicht, C(mp) * zu * C(0, 0.13 * R, 1.05 * R), 1.9 * R, 0.9 * R, 0.5 * pulse(t, AUGE, 0.6) * ease(t, AUGE - 0.02, AUGE) + 0.14 * lid)
			zeig(glanz, C(bp) * zu * C(0, 0, -1.5), 7, 7, (0.28 + 0.06 * sin(t * 2)) * (1 - ease(t, ZUEND - 0.1, ZUEND)))
			farb(glanz, rgb(255, 214, 240))
			if t >= ZUEND then
				for i, o in flammen do
					local x = (i - 3) * 0.55
					local gf = R * (1.6 + 0.3 * sin(t * 17 + i * 2))
					zeig(o, C(mp) * zu * C(x * R, (0.95 - 0.1 * math.abs(i - 3)) * R, -0.5 * R) * A(0, 0, -x * 0.5), gf * (if i % 2 == 0 then -1 else 1), gf * 1.5, ein)
				end
				voll(glutrand, 3, 1.78, ein)
			end
		end

		-- ---------- Ritt ----------
		if ritt then
			local x = (t - RITT) / (UNTEN - RITT)
			local R = 6
			local vy = 0.27 -- Fluchtpunkt im Bild
			if meer[1].p.CFrame == WEG then for _, m in meer do m.p.CFrame, m.p.Transparency = m.cf, 0 end end
			for _, b in baenke do zeig(b.o, b.cf, b.g, b.g, 1) end
			-- der Landeplatz glueht schon
			local fleck = (46 + 6 * sin(t * 11)) * (0.6 + 0.4 * x)
			farb(boden, rgb(255, 120, 40))
			zeig(boden, stage * C(0, 0.6, 0) * FLACH, fleck, fleck, 0.9)
			for i, e in ringe do
				local u = (t - WOLKE[i] + 0.5) / 0.8
				if u > 0 and u < 1 then
					local z = 34 - 190 * (1 - u) ^ 1.5
					local g = 62 + 26 * ease(u, 0.5, 1)
					local a = ease(u, 0, 0.15) * (1 - ease(u, 0.85, 1))
					zeig(e[1], wo * C(0, 9, z) * A(0, 0, i * 1.7 + u * 0.5), g, g, a)
					zeig(e[2], wo * C(0, 9, z + 0.6) * A(0, 0, i - u), g * 0.72, g * 0.72, a * 0.9)
				end
			end
			for i, o in loch do -- aeltere Wolkenringe weit draussen
				local u = (t * 0.85 + i / 2) % 1
				rund(o, 90 - 10 * i, gross * (0.75 + 2.6 * u ^ 2), 0.5 * ease(u, 0, 0.25) * (1 - ease(u, 0.75, 1)), vy * (1 - u), i * 2.4)
			end
			local bebt = 0.16 * travel
			metOrt = V(bebt * sin(t * 47), bebt * sin(t * 59), 0)
			meteor(wo * C(metOrt) * A(-0.35 + 0.12 * sin(t * 2.3), 0.2 * sin(t * 1.9), (t - RITT) * 0.7 * travel), R, 0.035 + 0.02 * sin(t * 21), true, 0, rgb(255, 176, 60))
			for i, e in kreis do
				local wi = e.w + t * 1.3
				local g = e.g * R
				if e.gr ~= g then e.gr = g e.p.Size = vorlage.Splitter.Size * g end
				e.p.CFrame = wo * C(cos(wi) * 1.5 * R, sin(wi) * 1.4 * R, e.h * R + 2) * A(t * 3 + i, t * 2, i)
			end
			-- Bugwelle aus gluehender Luft, Flammen stroemen nach hinten
			local puls = 1 + 0.06 * sin(t * 37)
			zeig(glanz, wo * C(0, 0.45 * R, -1.6 * R), 5.2 * R * puls, 4.4 * R * puls, 0.85) farb(glanz, rgb(255, 214, 140))
			zeig(bug, wo * C(0, 0.75 * R, -1.15 * R), 3.7 * R * puls, 2.05 * R * puls, 1)
			for i, o in schweife do
				local wi = i * 2 * pi / 9 + 0.25 * sin(t * 3 + i) + t * 0.4
				local r = V(cos(wi), sin(wi), 0)
				local lang = R * (3.6 + 0.9 * sin(t * 13 + i * 2.1))
				local up = (V(0, 0, 1) + r * 0.32).Unit
				local nz = (r - up * up:Dot(r)).Unit
				zeig(o, wo * CFrame.fromMatrix(r * R * 1.02 + up * lang * 0.42 - V(0, 0, 0.6 * R), up:Cross(nz), up, nz), R * (1.05 + 0.15 * sin(t * 19 + i)) * (if i % 2 == 0 then -1 else 1), lang, 0.9)
			end
			for i, o in tunnel do
				local u = (t * 1.5 + i / 2) % 1
				rund(o, 14 - i, gross * (1.25 + 1.5 * u ^ 1.5), (0.38 + 0.35 * x) * ease(u, 0, 0.35) * (1 - ease(u, 0.6, 1)), vy * 0.4, i * 2.6)
			end
			for i, o in streifen do
				local u = (t * 2.6 + i / 2) % 1
				farb(o, rgb(255, 206, 130))
				rund(o, 8 - i, gross * (1 + 1.8 * u), 0.7 * ease(u, 0, 0.3) * (1 - ease(u, 0.6, 1)), vy * 0.7, i * 1.3 + t)
			end
			voll(glutrand, 3, 1.78, 0.5 + 0.35 * x + 0.12 * sin(t * 23))
		end

		nebel(not flug and not still)
		if not ritt and meer[1].p.CFrame ~= WEG then for _, m in meer do m.p.CFrame, m.p.Transparency = WEG, 1 end end

		-- ---------- Letzter Moment ----------
		if unten then
			local x = (t - UNTEN) / (EIN - UNTEN)
			local y = (0.95 - 0.12 * x) * S + Rm * 0.8 + 2.2 * S * (1 - ease(x, -0.25, 0.45)) - (0.7 * S + Rm * 0.4) * ease(t, EIN - 0.07, EIN)
			metOrt = V(0, y, -0.2 * S)
			meteor(stage * C(metOrt) * A(-0.5, 0.35, 0.12 * sin(t * 3)) , Rm, 0.03 + 0.02 * x, true, 0, rgb(255, 200, 90))
			for i, e in kreis do
				local wi = e.w + t * 0.5
				local g = e.g * Rm
				if e.gr ~= g then e.gr = g e.p.Size = vorlage.Splitter.Size * g end
				e.p.CFrame = stage * C(metOrt + V(cos(wi) * 1.45 * Rm, e.h * Rm, sin(wi) * Rm)) * A(t + i, t, i)
			end
			local mp = (stage * C(metOrt)).Position
			zeig(hinten, C(mp) * zu * C(0, 0, -1.4 * Rm), 5.6 * Rm, 5.6 * Rm, 0.95)
			for i, o in flammen do
				local k = (i - 3) * 0.5
				local gf = Rm * (1.9 + 0.2 * sin(t * 15 + i * 2))
				zeig(o, C(mp) * zu * C(k * Rm, (0.75 - 0.12 * math.abs(i - 3)) * Rm + gf * 0.35, -0.8 * Rm) * A(0, 0, -k * 0.55), gf * (if i % 2 == 0 then -1 else 1), gf * 1.7, 0.95)
			end
			zeig(bug, C(mp) * zu * C(0, -0.62 * Rm, 0.75 * Rm) * A(0, 0, pi), 2.9 * Rm, 1.35 * Rm, 0.75)
			farb(boden, rgb(255, 170, 70))
			zeig(boden, stage * C(0, 0.12, 0) * FLACH, (2 + 4 * x) * S, (2 + 4 * x) * S, 0.6 + 0.4 * x)
			zeig(risse, stage * C(0, 0.16, 0) * FLACH, 3.4 * S * x, 3.4 * S * x, x)
			voll(glutrand, 3, 1.78, 0.45 + 0.3 * x)
		end

		-- ---------- Einschlag, Schale, Ausbruch ----------
		if nach >= 0 then
			local weg = ease(t, HAND + 0.3, HAND + 1.25)
			local auf = 1 - (1 - clamp(nach / 0.14, 0, 1)) ^ 3
			for _, e in krater do e.p.CFrame = stage * C(0, (0.045 - 0.2 * (1 - auf) - 0.055 * ease(t, AUS, AUS + 0.3) - 0.15 * weg) * Kr, 0) * e.off end
			local pocht = 0.85 + 0.15 * sin(t * 4)
			zeig(becken, stage * C(0, 0.1 + 0.012 * Kr, 0) * FLACH, 1.24 * Kr, 1.24 * Kr, 1 - weg)
			zeig(risse, stage * C(0, 0.14, 0) * FLACH, 3.7 * Kr, 3.7 * Kr, pocht * (1 - weg))
			farb(boden, FEUER)
			zeig(boden, stage * C(0, 0.18, 0) * FLACH, 4 * Kr, 4 * Kr, (0.4 + 0.6 * pulse(t, EIN, 0.8) + 2.5 * klopft) * (1 - weg))
			-- Druckwelle, Lichtkuppel, Staubwand
			local wx = clamp(nach / 0.75, 0, 1)
			local wg = 11 * S * (1 - (1 - wx) ^ 2.4)
			zeig(druck, stage * C(0, 0.4, 0) * FLACH, wg, wg, if wx < 1 then 1 - wx ^ 2 else 0)
			local kx = clamp(nach / 0.85, 0, 1)
			zeig(dom, senk((stage * C(0, Kr * (0.5 + 0.65 * kx ^ 0.6), 0)).Position), Kr * (1.9 + 2.6 * kx ^ 0.6), Kr * (1.1 + 1.5 * kx ^ 0.6), 1 - ease(kx, 0.35, 1))
			local a2 = pulse(t, AUS, 0.4) * ease(t, AUS - 0.02, AUS)
			zeig(blitz, C((stage * C(0, 0.45 * Kr, 0)).Position) * zu * C(0, 0, 0.3 * Kr), Kr * 3.4, Kr * 3.4, max(pulse(t, EIN, 0.55), a2 * 0.8))
			for i, o in wand do
				local sx = clamp(nach / 1.5, 0, 1)
				local r = Kr * (0.7 + 2.3 * (1 - (1 - sx) ^ 2))
				local wi = pi / 2 + (i - 2.5) * 0.85
				local p = V(cos(wi) * r * 1.3, 0, -sin(wi) * r * 0.55)
				local b = Kr * (2.6 + 1.6 * sx)
				zeig(o, senk((stage * C(p + V(0, b * 0.2, 0))).Position), b * (if i % 2 == 0 then -1 else 1), b * 0.44, 0.95 * ease(nach, 0.02, 0.1) * (1 - ease(nach, 0.7, 1.5)) + 0.4 * ease(nach, 1, 1.5) * (1 - ease(t, HAND, HAND + 0.8)))
			end
			-- Flammen am Kraterrand hinter dem Tier
			for i, o in flammen do
				local wi = pi * (0.1 + 0.2 * (i - 1))
				local gf = Kr * (0.42 + 0.05 * sin(t * 9 + i * 2) + 0.35 * a2) * (if i == 3 then 1.35 else 1)
				zeig(o, senk((stage * C(cos(wi) * 0.72 * Kr, 0.1 * Kr + gf * 0.7, -sin(wi) * 0.72 * Kr)).Position), gf * (if i % 2 == 0 then -1 else 1), gf * 1.55, ease(nach, 0.25, 0.6) * (1 - ease(t, HAND + 0.2, HAND + 1.1)))
			end
			local mitte = V(0, 0.68 * Rs, 0)
			local mp = (stage * C(mitte)).Position
			zeig(hinten, C(mp) * zu * C(0, 0, -1.2 * Rs), 5 * Rs, 5 * Rs, (0.45 + 3 * klopft) * (1 - ease(t, HAND, HAND + 0.8)))
			if t < AUS then
				local zit = 0.02 * Rs * (klopft * 8 + ease(t, AUS - 0.25, AUS)) * travel
				metOrt = mitte + V(zit * sin(t * 67), zit * sin(t * 71), 0)
				local lid = feder(t, NAH + 0.14, 0.3) * (1 - 0.9 * pulse(t, NAH + 0.34, 0.14) * ease(t, NAH + 0.31, NAH + 0.34))
				meteor(stage * C(metOrt) * A(0.12, 0, 0.09) * UM, Rs, klopft + 0.16 * ease(t, AUS - 0.16, AUS), true, lid, GLUT:Lerp(rgb(255, 236, 170), stufig(min(1, klopft * 5 + 0.15 * sin(t * 4) + 0.15))))
				zeig(augenlicht, C((stage * C(metOrt + V(0, 0.13 * Rs, 1.05 * Rs))).Position) * zu, 1.7 * Rs, 0.8 * Rs, 0.2 * lid)
			else
				-- 14 Bloecke fliegen davon
				if not self.offen then self.offen = true for _, p in augen do p.CFrame = WEG end kern.CFrame, hoehle.CFrame = WEG, WEG end
				local u = t - AUS
				for i, e in fels do
					if u < 1.6 then
						local d = (stage * UM):VectorToWorldSpace(e.dir)
						local ld = stage:VectorToObjectSpace(d)
						if ld.Z > 0.1 then ld = V((if ld.X >= 0 then 1 else -1) * (1 + math.abs(ld.X)), 0.35 + 0.5 * ld.Y, 0.25) end -- an der Kamera vorbei, nicht vors Tier
						local p = mitte + ld * Rs + (ld * 3.4 + V(0, 1.6, 0)) * e.wucht * s * (1 - math.exp(-1.6 * u)) / 1.6 - V(0, 1.5 * s * u * u, 0)
						e.p.CFrame = stage * C(V(p.X, max(p.Y, 0.2 * Rs), p.Z)) * UM * A(e.dreh.X * u, e.dreh.Y * u, e.dreh.Z * u)
						e.p.Transparency = ease(u, 1.15, 1.6)
					elseif e.p.CFrame ~= WEG then e.p.CFrame = WEG end
				end
			end
			for _, e in kreis do if e.p.CFrame ~= WEG then e.p.CFrame = WEG end end
		elseif w1 or flug then
			meteorWeg()
			if kreis[1].p.CFrame ~= WEG then for _, e in kreis do e.p.CFrame = WEG end end
		end

		for _, o in flaechen do if not o.dran then Tl.zeig(o, WEG, 1, 1, 0) end end
		-- ---------- Schnitte unter Licht, Kinobalken ----------
		local b = 0
		for _, z in { FLUG, RITT, UNTEN } do b = max(b, 0.85 * ease(t, z - 0.06, z) * pulse(t, z, 0.24)) end
		b = max(b, 0.7 * ease(t, ZUEND - 0.03, ZUEND) * pulse(t, ZUEND, 0.2), 0.6 * ease(t, AUS - 0.04, AUS) * pulse(t, AUS, 0.22), 0.95 * ease(t, EIN - 0.02, EIN) * pulse(t, EIN + 0.03, 0.3))
		for _, z in WOLKE do b = max(b, 0.4 * ease(t, z - 0.05, z) * pulse(t, z, 0.2)) end
		local farbe, schlag = hellblitz, nach >= 0 and nach < 0.045 and not (wenig or ruhig) -- ein Bild lang fast schwarz, dann der Lichtblitz
		if schlag then farbe, b = rgb(28, 6, 2), 0.8 end
		local schwarz = ease(t, NAH - 0.05, NAH) * pulse(t, NAH, 0.1) -- Schnitt auf die Augen durch Schwarz
		if schwarz > 0 then farbe, b = rgb(12, 4, 4), schwarz end
		Tl.blitz(farbe, b)
		Tl.balken(seiten, ease(t, 0, 0.4) * (1 - ease(t, HAND, HAND + 0.4)))
	end
	return self
end
return M
