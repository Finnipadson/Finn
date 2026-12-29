-- Bubble Safari: IntroDimensionBreak (ModuleScript). Enthuellung "Dimensionsbruch" (zweite, grosse Fassung):
-- 1) die Wirklichkeit flackert, hinter der Blase springt die Luft in drei Schlaegen, bis der Riss haushoch im Himmel der echten Karte steht, 2) er klappt auf und ein Riesenauge schaut heraus, 3) der Sog reisst Blase, Boden und Kamera hinein,
-- 4) Flug durch Scherben, in denen die anderen Welten stehen, 5) vor dem schwarzen Loch treiben Inseln aus allen zwoelf Welten, das Tier kommt mit schweren Schritten ueber eine Bruecke aus Glas, die sich vor ihm baut und hinter ihm zerfaellt,
-- 6) dicht vor uns: drei Hiebe gegen die Scheibe, 7) sie bricht, das Tier springt aus dem Riss in die echte Welt und schlaegt ein, der Riss zieht sich zu.
-- Bilder aus UI/szene_dimension2_bauen.py (Welten-Scherben aus den Biom-Bildern des Users) und UI/szene_kueken_bauen.py, Inseln = ReplicatedStorage.SzenenModelle.Welten, Toene aus UI/szene_dimension2_ton.py. Die Dimension liegt HOCH ueber der Karte.
-- landet = true: das Tier steht bei Handover und bruellt sofort.
local RS = script.Parent
local T = require(RS:WaitForChild("SzenenTeile"))
local KN = { 0.75, 1.25, 1.75 } -- die Luft springt
local AUF, AUGE, BLICK, SOG, REIN = 2.4, 2.95, 3.85, 4.45, 5.2
local HALLE, NAH = 6.8, 9.85
local HIEB = { 10.3, 10.75, 11.2 }
local RAUS, EIN, ZU, HAND = 11.2, 11.95, 12.6, 12.95
local LOS, STEHT, SCHRITTE = HALLE + 0.2, NAH - 0.05, 5
local function schrittuhr(t) -- 0..SCHRITTE, faehrt weich an und aus; bei jeder ganzen Zahl setzt ein Fuss auf
	local x, a = math.clamp((t - LOS) / (STEHT - LOS), 0, 1), 0.14
	local y = if x < a then x * x / (2 * a) elseif x > 1 - a then 1 - a - (1 - x) ^ 2 / (2 * a) else x - a / 2
	return SCHRITTE * y / (1 - a)
end
local TRITT = {}
do
	local n = 1
	for z = LOS, STEHT + 0.005, 0.005 do if n <= SCHRITTE and schrittuhr(z) >= n - 0.001 then TRITT[n] = z n += 1 end end
end
local M = { Handover = HAND, Duration = HAND + 1.5, Cues = {
	{ 0.12, "flirr" }, { KN[1], "knack1", nil, nil, true }, { KN[2], "knack2", nil, nil, true }, { KN[3], "knack3", nil, nil, true }, { AUF, "aufriss", nil, nil, true }, { AUGE, "auge", nil, nil, true }, { SOG, "sog" }, { REIN - 0.02, "bruch", 0.6, 1.25 }, { REIN + 0.02, "tunnel" }, { HALLE, "loch" },
	{ NAH + 0.02, "auge", 0.8, 1.2 }, { HIEB[1], "hieb", 0.85, 1.05, true }, { HIEB[2], "hieb", 1, 0.92, true }, { RAUS, "bruch", nil, nil, true }, { EIN, "einschlag", nil, nil, true }, { ZU - 0.33, "zu" } } }
for i, z in TRITT do table.insert(M.Cues, { z, "schritt", 0.55 + 0.07 * i, 1.1 - 0.05 * i }) end
M.BILD = { spalt = "rbxassetid://108826554399830", kante = "rbxassetid://112857743911923", sprung = "rbxassetid://103814683855787", iris = "rbxassetid://122654280190810", pupille = "rbxassetid://120176896874211", schwarzloch = "rbxassetid://137736919295596", platte = "rbxassetid://100954488599351",
	welt1 = "rbxassetid://111208719302529", welt2 = "rbxassetid://96464742550226", welt3 = "rbxassetid://106550292788515", welt4 = "rbxassetid://112427016643080", welt5 = "rbxassetid://74530737863872", welt6 = "rbxassetid://135248243618712", welt7 = "rbxassetid://80951990968765", welt8 = "rbxassetid://77020951012306", welt9 = "rbxassetid://132798755414054",
	bruch1 = "rbxassetid://104779299140484", bruch2 = "rbxassetid://104094467781928", bruch3 = "rbxassetid://131157908302708",
	blitz1 = "rbxassetid://94290743609952", blitz2 = "rbxassetid://94587522948004", blitzquer = "rbxassetid://112461277335860", nebel = "rbxassetid://123956537166760", wolke = "rbxassetid://108900994753550", risse = "rbxassetid://81965864629103", druckring = "rbxassetid://73982868942300",
	tempo = "rbxassetid://83049739381596", staubwand = "rbxassetid://71998672192882", staub = "rbxassetid://86308287813567", sturm = "rbxassetid://103403949975708", schein = "rbxassetid://80808897877359" }
local HOCH = Vector3.new(0, 3000, 0)
local ease, pulse, feder, WEG = T.ease, T.pulse, T.feder, T.WEG
local V, C, A = Vector3.new, CFrame.new, CFrame.Angles
local sin, cos, tan, rad, max, min, clamp, pi, exp, abs = math.sin, math.cos, math.tan, math.rad, math.max, math.min, math.clamp, math.pi, math.exp, math.abs
local FLACH = A(-pi / 2, 0, 0)
local rgb = Color3.fromRGB
local WEISS, LILA, VIOLETT, NACHT, DUNKEL = Color3.new(1, 1, 1), rgb(214, 160, 255), rgb(160, 80, 255), rgb(196, 170, 255), rgb(30, 16, 58)
-- Inseln aus allen Welten: Modell, Farbe des Bodens
local INSELN = { { "wiese_Muehle", rgb(98, 176, 58) }, { "vulkan_Vulkan", rgb(70, 40, 40) }, { "schnee_Eisschloss", rgb(226, 240, 252) }, { "wueste_Pyramide", rgb(230, 170, 84) }, { "pilz_Pilzhaus", rgb(60, 160, 116) }, { "gewitter_Sturmturm", rgb(72, 84, 120) },
	{ "kristall_RieseP", rgb(70, 66, 140) }, { "tiefsee_Leuchtturm", rgb(52, 120, 140) }, { "grusel_Spukhaus", rgb(66, 74, 52) }, { "ruinen_Tempelinsel", rgb(150, 110, 78) }, { "sumpf_Hexenhuette", rgb(82, 112, 54) }, { "void_Planet", rgb(60, 34, 92) } }

function M.new(ctx)
	local speed = if ctx.short then 2 else 1
	local self = { Handover = M.Handover / speed, Duration = M.Duration / speed, Cues = {}, landet = true }
	local kurzTon = { flirr = 1.6, aufriss = 1.9, auge = 1.8, sog = 2, tunnel = 2, loch = 2, zu = 1.6 } -- muessen vor dem Schnitt zu Ende sein
	for _, v in M.Cues do table.insert(self.Cues, { v[1] / speed, v[2], v[3], if ctx.short then (v[4] or 1) * (kurzTon[v[2]] or 1) else v[4], v[5] }) end
	local h, w, l, hub = ctx.petHeight, ctx.petWidth, ctx.petLength, ctx.hub or 0
	local stage, q = ctx.stage, clamp(ctx.quality, 0.3, 1)
	local ruhig, wenig = ctx.calm, ctx.wenig
	local travel = if ruhig then 0.4 else 1
	local eng = min(max(0.18, ctx.aspect), 1.78)
	local D0 = ctx.bubbleSize
	local s = max(h, w * 0.84, l * 0.65) -- Mass des Tiers
	local H = clamp(3.5 * s, 34, 72) -- Hoehe des Risses
	local Rz = 0.35 * H + D0 -- so weit hinter der Blase steht er
	local Ry = 0.47 * H -- seine Mitte
	local Tl = T.neu("DimensionBreak", ctx.parent, M.BILD)
	local rng = Random.new()
	local flaechen = {}
	local function fl(...) local o = Tl.flaeche(...) table.insert(flaechen, o) return o end
	local function zeig(o, cf, b, g, a) o.dran, o.jetzt = true, a Tl.zeig(o, cf, b, g, a) end
	local function klotz(farbe, z, stoff, art)
		local p = Tl.teil("Klotz", farbe, art)
		p.Material, p.Transparency, p.CFrame, p.Size = stoff or Enum.Material.SmoothPlastic, 0, WEG, z
		return p
	end
	local function parken(p) if p.CFrame ~= WEG then p.CFrame = WEG end end

	-- ---------- Teile ----------
	-- Boden der Welt: Platten loesen sich und fliegen in den Riss, beim Einschlag wieder heraus
	local strahl = RaycastParams.new()
	strahl.FilterDescendantsInstances = { ctx.parent }
	local boden = workspace:Raycast(stage.Position + V(0, 6, 0), V(0, -14, 0), strahl)
	local oben = if boden and boden.Instance:IsA("BasePart") then boden.Instance.Color else rgb(104, 150, 52)
	local brocken = {}
	for i = 1, math.floor(24 * q) + 12 do
		local g = rng:NextNumber(0.02, 0.055) * H
		local seite = if i % 2 == 0 then 1 else -1
		local e = { a = klotz(rgb(104, 72, 60), V(g * 1.5, g * 0.7, g * 1.2)), g = g, x = seite * rng:NextNumber(0.22, 0.75) * H * min(1, 0.5 + 0.35 * eng), z = rng:NextNumber(-1.15, 0.35) * Rz, ab = rng:NextNumber(0, 1.6), dreh = V(rng:NextNumber(-3, 3), rng:NextNumber(-3, 3), rng:NextNumber(-3, 3)), hoch = rng:NextNumber(0.12, 0.5) * H }
		if i % 3 > 0 then e.b = klotz(oben, V(g * 1.56, g * 0.22, g * 1.26)) end
		local wi = i * 2.4
		e.v = V(cos(wi) * rng:NextNumber(1.1, 3), rng:NextNumber(1.5, 3.2), sin(wi) * rng:NextNumber(0.6, 1.6))
		if abs(e.v.X) < 0.9 and e.v.Z > 0 then e.v = V(if e.v.X < 0 then -1.4 else 1.4, e.v.Y, e.v.Z) end -- nicht vor das Tier
		brocken[i] = e
	end
	-- Glas: Keile mit leuchtender Kante, fliegen aus der Scheibe und aus dem Riss
	local glas = {}
	for i = 1, math.floor(26 * q) + 12 do
		local d = H * rng:NextNumber(0.02, 0.07)
		local ton = if i % 3 == 0 then rgb(120, 64, 220) else rgb(72, 36, 150)
		local e = { p = klotz(ton, V(0.16 * d, d, 1.5 * d), nil, "WedgePart"), k = klotz(rgb(236, 190, 255), V(0.18 * d, 0.07 * d, 1.75 * d), Enum.Material.Neon), d = d, w = i * 2.4, r = rng:NextNumber(0.1, 1), v = rng:NextNumber(0.6, 1.5), dreh = V(rng:NextNumber(-7, 7), rng:NextNumber(-7, 7), rng:NextNumber(-7, 7)) }
		e.p.Reflectance = 0.15
		glas[i] = e
	end
	-- Inseln aus allen Welten
	local welten, inseln = RS:WaitForChild("SzenenModelle"):FindFirstChild("Welten"), {}
	local anzahl = if q < 0.6 then 8 else 12
	for i = 1, anzahl do
		local n = INSELN[i]
		local vor = welten and welten:FindFirstChild(n[1])
		if vor then
			local seite, reihe = if i % 2 == 0 then 1 else -1, (i - 1) // 2 -- 0 vorn .. 5 hinten
			local f = (1.05 + 0.16 * reihe) * s / max(vor.Size.X, vor.Size.Y, vor.Size.Z)
			local e = { teile = {}, x = seite * (1.45 + 0.8 * reihe + rng:NextNumber(0, 0.2)) * s, y = ({ -0.55, 0.75, -0.2, 1.35, 0.35, 1.75 })[reihe + 1] * s + seite * 0.12 * s, z = -(0.3 + 0.75 * reihe) * s, ph = i * 1.7, kipp = seite * rng:NextNumber(0.05, 0.22), g = 1 }
			for _, m in { vor, welten:FindFirstChild(n[1] .. "_G") } do
				local p = m:Clone()
				p.Size, p.CFrame, p.Parent = m.Size * f, WEG, Tl.ordner
				table.insert(e.teile, { p, C(-m.PivotOffset.Position * f), p.Size })
			end
			if n[1] ~= "void_Planet" and n[1] ~= "ruinen_Tempelinsel" then
				local bx, bz = vor.Size.X * f, vor.Size.Z * f
				for k, v in { { 1.25, 0.1, -0.05, n[2] }, { 1.18, 0.16, -0.18, rgb(92, 66, 74) }, { 0.8, 0.2, -0.36, rgb(76, 54, 68) }, { 0.4, 0.18, -0.54, rgb(60, 42, 60) } } do
					local z = V(bx * v[1], bx * v[2], bz * v[1])
					table.insert(e.teile, { klotz(v[4], z), C(0, bx * v[3], 0) * A(0, k * 0.12 - 0.12, 0), z })
				end
			end
			table.insert(inseln, e)
		end
	end
	local function insel(e, cf, g)
		for _, t in e.teile do
			if e.g ~= g then t[1].Size = t[3] * g end
			t[1].CFrame = cf * C(t[2].Position * g) * t[2].Rotation
		end
		e.g, e.weg = g, false
	end
	local function inselWeg(e) if not e.weg then e.weg = true for _, t in e.teile do t[1].CFrame = WEG end end end
	-- Gang ueber die Glasbruecke: die Schrittlaenge passt zu den Beinen, damit kein Fuss rutscht
	local pfad = if ctx.beinlang then min(2.6 * s, SCHRITTE / 2 * 1.75 * ctx.beinlang) else 2.4 * s
	local gang = if ctx.beinlang then { g = 0, weg = 0, staerke = 0, schritt = pfad / h / (SCHRITTE / 2) } else nil
	local tl = max(0.42 * s, (pfad + 1.6 * l) / 9) -- Laenge einer Platte
	local platten = {}
	for i = 1, 14 do
		local z = -pfad - 0.9 * l + (i - 0.5) * tl
		if z < 1.35 * l + 0.5 * tl then
			local br, dick = max(1.35 * w, 0.8 * s), 0.05 * s
			local e = { p = klotz(rgb(76, 40, 156), V(br, dick, tl * 0.93)), z = z, br = br, dick = dick, x = rng:NextNumber(-1, 1), dreh = V(rng:NextNumber(-2, 2), rng:NextNumber(-2, 2), rng:NextNumber(-2, 2)), k = {} }
			e.p.Reflectance = 0.12
			for k, v in { { V(br * 1.01, dick * 0.5, 0.035 * s), V(0, dick * 0.3, tl * 0.465) }, { V(0.035 * s, dick * 0.5, tl * 0.93), V(br * 0.5, dick * 0.3, 0) }, { V(0.035 * s, dick * 0.5, tl * 0.93), V(-br * 0.5, dick * 0.3, 0) } } do e.k[k] = { klotz(VIOLETT, v[1], Enum.Material.Neon), C(v[2]) } end
			table.insert(platten, e)
		end
	end

	-- ---------- Flaechen, von hinten nach vorn ----------
	local sturm, loch = fl("sturm", nil, 0, 1.2), fl("schwarzloch", nil, 0, 1.25)
	local wolken = {}
	for i = 1, 6 do wolken[i] = fl("wolke", nil, 0, 1.1) end
	local blitze = { fl("blitz1", nil, 0.8, 2.2), fl("blitz2", nil, 0.8, 2.2), fl("blitzquer", nil, 0.8, 2), fl("blitzquer", nil, 0.8, 2) }
	local glut = fl("schein", VIOLETT, 0.9, 1.6)
	local _, satt = ctx.eyeColor:ToHSV()
	local irisfarbe = if satt < 0.35 then rgb(255, 176, 40) else ctx.eyeColor -- weisse Augen waeren hinter dem Riss nur grau
	local spalt, iris, pupille = fl("spalt", nil, 0, 1.25), fl("iris", irisfarbe, 0.35, 2.2), fl("pupille", nil, 0, 1)
	local lichtring, kante, sprung = fl("schein", LILA, 0.9, 1.4), fl("kante", nil, 0.8, 2.2), fl("sprung", nil, 0.8, 2.4)
	local zweig = { fl("blitz1", nil, 0.8, 2.4), fl("blitz2", nil, 0.8, 2.4), fl("blitzquer", nil, 0.8, 2) }
	local nebel = {}
	for i = 1, 5 do nebel[i] = fl("nebel", rgb(196, 160, 245), 0.2, 1) end
	local scherben = {}
	for i = 1, math.floor(18 * q) + 14 do scherben[i] = { o = fl("welt" .. ((i * 4) % 9 + 1), nil, 0.05, 1.35), w = i * 2.4 + rng:NextNumber(-0.3, 0.3), r = rng:NextNumber(0.85, 2), u = (i * 0.7549 + 0.3) % 1, g = rng:NextNumber(0.75, 1.35), dx = rng:NextNumber(-0.7, 0.7), dy = rng:NextNumber(-0.7, 0.7), dz = rng:NextNumber(-1.4, 1.4), v = V(rng:NextNumber(-1, 1), rng:NextNumber(-0.5, 1), rng:NextNumber(0.5, 1.2)) } end
	local strom, bodenlicht = fl("tempo", nil, 0.9, 1.5), fl("schein", VIOLETT, 0.9, 1.5)
	local risse, druck, wand, staub = fl("risse", nil, 0.7, 1.8), { fl("druckring", nil, 0.9, 2), fl("druckring", nil, 0.9, 1.6) }, {}, {}
	for i = 1, 4 do wand[i] = fl("staubwand", nil, 0.1, 1.15) end
	for i = 1, 6 do staub[i] = fl("staub", nil, 0.1, 1.1) end
	local tempo = fl("tempo", nil, 0.9, 1.6)
	local bruch = { Tl.anzeige(M.BILD.bruch1, 40), Tl.anzeige(M.BILD.bruch2, 41), Tl.anzeige(M.BILD.bruch3, 42) }

	-- ---------- Teilchen, Licht ----------
	local K = NumberSequenceKeypoint.new
	local flur = Tl.teil("Flur", LILA)
	flur.Size, flur.CFrame = V(1.2 * s, 0.2, 1.2 * s), stage * C(0, 0.3, 0)
	local qualm = Tl.teilchen(flur, { Texture = M.BILD.staub, LightEmission = 0.05, Size = NumberSequence.new(0.5 * s, 1.4 * s), Transparency = NumberSequence.new({ K(0, 1), K(0.08, 0.35), K(0.4, 0.65), K(1, 1) }), Lifetime = NumberRange.new(0.6, 1.2), Speed = NumberRange.new(1.6 * s, 4 * s), Drag = 3.2, SpreadAngle = Vector2.new(84, 84) })
	local funken = Tl.teilchen(flur, { Texture = M.BILD.schein, Color = ColorSequence.new(rgb(255, 200, 255), VIOLETT), Size = NumberSequence.new(0.07 * s, 0), Lifetime = NumberRange.new(0.7, 1.5), Speed = NumberRange.new(2 * s, 5 * s), Drag = 1, Acceleration = V(0, -3 * s, 0), SpreadAngle = Vector2.new(68, 68), Brightness = 4 })
	local weite = Tl.teil("Weite", LILA) -- Lichtstaub treibt zum Riss
	weite.Size, weite.CFrame = V(1.1 * H, 0.2, 1.2 * Rz), stage * C(0, 0.4, -0.3 * Rz)
	local flug = Tl.teilchen(weite, { Texture = M.BILD.schein, Color = ColorSequence.new(rgb(240, 200, 255), VIOLETT), Size = NumberSequence.new({ K(0, 0), K(0.2, 0.012 * H), K(1, 0) }), Lifetime = NumberRange.new(1.2, 2), Speed = NumberRange.new(0.15 * H, 0.4 * H), Rate = 70 * q, EmissionDirection = Enum.NormalId.Top, SpreadAngle = Vector2.new(14, 14), Brightness = 3 })
	local rissteil = Tl.teil("Risslicht", LILA)
	rissteil.Size, rissteil.CFrame = V(0.1, 0.1, 0.1), stage * C(0, 0.3 * H, -Rz + 3)
	local rissfunken = Tl.teilchen(rissteil, { Texture = M.BILD.schein, Color = ColorSequence.new(WEISS, VIOLETT), Size = NumberSequence.new(0.02 * H, 0), Lifetime = NumberRange.new(0.5, 1.1), Speed = NumberRange.new(0.5 * H, 1.3 * H), Drag = 1.5, Acceleration = V(0, -0.8 * H, 0), SpreadAngle = Vector2.new(180, 180), Brightness = 4 })
	local licht = Instance.new("PointLight")
	licht.Shadows, licht.Range, licht.Brightness, licht.Color, licht.Parent = false, 60, 0, LILA, rissteil
	local gegenTeil, gegen = Tl.teil("Gegen", LILA), Instance.new("PointLight")
	gegenTeil.Size = V(0.1, 0.1, 0.1)
	gegen.Shadows, gegen.Range, gegen.Brightness, gegen.Color, gegen.Parent = false, min(60, 4 * s), 0, rgb(214, 180, 255), gegenTeil
	local Lighting = game:GetService("Lighting")
	local luft = Lighting:FindFirstChildOfClass("Atmosphere")
	local dichte, dunst, luftX = if luft then luft.Density else 0, if luft then luft.Haze else 0, 0
	local function klar(x) -- Dunst weg, sonst mischt Roblox das Himmelsbild der Welt ueber den Sturm
		if not luft or x == luftX then return end
		luftX = x
		luft.Density, luft.Haze = dichte * (1 - x), dunst * (1 - x)
	end

	-- ---------- Masse der Kamera ----------
	local dBlase = clamp(2.5 * D0 / eng, 1.5 * D0, 3.6 * D0)
	local dRiss = H * max(0.8, 0.42 / eng) -- Abstand zum Riss, bei dem er ganz im Bild ist
	local T26 = tan(rad(26))
	local nah = max(h * 0.5 / 0.74, w * 0.5 / 0.7 / eng) / T26 + 0.5 * l
	local dTier = max(h * 0.5 / 0.8, w * 0.5 / 0.78 / eng) / T26 + 0.45 * l
	local einmal = {}
	local function mal(n, t, ab, f) if t >= ab and not einmal[n] then einmal[n] = true if t < ab + 0.3 then f() end end end
	local result, dead, jetzt, tier = {}, false, 0, Vector3.zero
	function self:destroy()
		klar(0)
		if dead then return end
		dead = true
		Tl.weg()
	end
	local function schlag(t, z, halt, weg) return ease(t, z - 0.02, z) * (1 - ease(t, z + halt, z + halt + weg)) end
	local function hiebe(t) -- 0..1: Kopf prallt gegen die Scheibe
		local x = 0
		for _, z in HIEB do x = max(x, ease(t, z - 0.1, z) ^ 2 * (1 - ease(t, z + 0.03, z + 0.24))) end
		return x
	end

	function self:step(time)
		if dead then return result end
		local t = time * speed
		jetzt = t
		local drin, da = t >= REIN and t < RAUS, t >= EIN
		result.versatz = if drin then HOCH else Vector3.zero
		result.schnitt = if t < REIN then 0 elseif t < HALLE then 1 elseif t < NAH then 2 elseif t < RAUS then 3 else 4
		result.fest, result.flash = 13, 0
		-- ---------- Blase: zittert, steigt, wird in den Riss gezogen ----------
		local zitter = ease(t, 0.1, 0.4)
		local zug = ease(t, SOG, REIN - 0.18)
		result.stauch = 0.05 * sin(t * 40) * zitter + 0.35 * zug
		result.zittern = 0.03 + 0.05 * zitter
		result.blase = (stage * C(V(0.03 * D0 * sin(t * 47) * zitter * (1 - zug), D0 / 2 + 0.35 * D0 * ease(t, AUF, BLICK) + 0.08 * D0 * sin(t * 2.4), 0):Lerp(V(0, Ry, -Rz + 1), zug ^ 2))).Position
		result.blasenGr, result.blaseWeg = 1 - 0.7 * zug, t >= REIN - 0.16
		-- ---------- Tier ----------
		local approach
		if gang then
			local g = schrittuhr(t)
			local ab = g - 0.55 * sin(2 * pi * g) / (2 * pi)
			gang.g, gang.weg, gang.staerke = g, ab / 2 * gang.schritt, ease(g, 0, 0.5) * (1 - ease(g, SCHRITTE - 0.65, SCHRITTE))
			approach = ab / SCHRITTE
		else approach = ease(t, LOS - 0.2, STEHT + 0.05) end
		self.approach = approach
		result.gang, result.gleitet = if t < NAH then gang else nil, gang == nil and t < NAH
		result.approach, result.schritte, result.open = approach, 0, t >= HALLE
		local prall = hiebe(t)
		if t < NAH then tier = V(if gang then 0 else 0.05 * w * sin(t * 2.1), if gang then 0 else hub * 0.6 + 0.05 * h * sin(t * 4.2), -pfad * (1 - approach))
		elseif t < RAUS then tier = V(0, hub * 0.6 + 0.04 * h * prall, -0.12 * s * ease(t, NAH, NAH + 0.35) + 0.5 * s * prall)
		elseif t < EIN then -- Sprung aus dem Riss: hoher Bogen
			local x = (t - RAUS) / (EIN - RAUS)
			tier = V(0, hub * x + (0.3 * H - 0.4 * h) * (1 - x) + 1.35 * s * 4 * x * (1 - x) * 0.55, -Rz * (1 - x) ^ 1.15)
		else tier = V(0, hub, 0) end
		result.pose = stage * C(tier + V(0, h * 0.5, 0)) + result.versatz
		result.farbig = da
		result.umriss, result.fuellung = if da then rgb(255, 214, 255) else LILA, 0
		result.rand = if da then 0.7 * (1 - ease(t, EIN + 0.2, HAND)) else 0.65
		result.schattenfarbe = if prall > 0.4 then rgb(56, 34, 100) else rgb(18, 9, 36)
		result.augen = rgb(252, 244, 255)
		result.lit = if da then 1 - ease(t, HAND - 0.35, HAND) else ease(t, HALLE + 0.75, HALLE + 0.95)
		result.ducken = if t < RAUS then 0.8 * max(ease(t, HIEB[1] - 0.3, HIEB[1] - 0.14) * (1 - ease(t, HIEB[1] - 0.12, HIEB[1])), ease(t, HIEB[2] - 0.24, HIEB[2] - 0.12) * (1 - ease(t, HIEB[2] - 0.1, HIEB[2])), ease(t, HIEB[3] - 0.24, HIEB[3] - 0.12) * (1 - ease(t, HIEB[3] - 0.1, HIEB[3]))) else ease(t, EIN - 0.03, EIN + 0.05) * (1 - ease(t, EIN + 0.12, EIN + 0.5))
		result.maul = if t < NAH then 0.1 elseif t < RAUS then 0.35 + 0.5 * prall else 0.9 * ease(t, RAUS, RAUS + 0.15) * (1 - ease(t, EIN + 0.3, HAND))
		result.fliegt = if t >= RAUS and t < EIN then 1 else 0
		-- ---------- Kamera ----------
		local cam, ziel, fov
		local ruck = 0
		if t < REIN then
			local x = ease(t, KN[2], AUF + 0.35) -- zurueck und hoch: der Riss ist riesig
			local c1, z1 = V(0.3 * D0 * (1 - ease(t, 0, 1.4)) * travel, D0 * 0.42, dBlase * (1.12 - 0.12 * ease(t, 0, 1.2) * travel)), V(0, D0 * 0.62, 0)
			local c2, z2 = V(-0.05 * H * (1 - ease(t, AUF, BLICK)) * travel, max(0.9, 0.045 * H), dRiss - Rz), V(0, 0.44 * H, -Rz)
			cam, ziel = c1:Lerp(c2, x), z1:Lerp(z2, x)
			fov = 54 + 14 * x
			local n = ease(t, AUGE - 0.1, SOG) -- naeher an das Auge
			cam = cam:Lerp(V(0, 0.16 * H, 0.66 * dRiss - Rz), n * travel)
			ziel = ziel:Lerp(V(0, Ry, -Rz), n)
			local z = ease(t, SOG + 0.05, REIN) ^ 2.2
			cam = cam:Lerp(V(0, Ry, -Rz + 2.5), z * (if ruhig then 0.6 else 1))
			fov += 30 * z * travel
			ruck = 0.004 * H * ease(t, SOG, REIN) + 0.004 * H * schlag(t, AUGE, 0.4, 0.5)
			for i, v in KN do ruck += (0.004 + 0.004 * i) * H * pulse(t, v, 0.3) * ease(t, v - 0.02, v) end
			ruck += 0.016 * H * pulse(t, AUF, 0.55) * ease(t, AUF - 0.02, AUF)
		elseif t < HALLE then
			local x = (t - REIN) / (HALLE - REIN)
			cam, ziel = V(0, 0, 0), V(6 * sin(x * 4) * travel, 4 * sin(x * 5 + 1) * travel, -60)
			fov = 84 - 16 * ease(x, 0.1, 1) * travel
			ruck = 0.35 * (1 - x)
		elseif t < NAH then
			local x = 1 - (1 - (t - HALLE) / (NAH - HALLE)) ^ 1.8
			local d = nah * (1.95 - 0.72 * x * (0.5 + 0.5 * travel))
			cam = V((0.5 - 0.42 * x) * s * travel, h * (0.62 - 0.44 * x), d)
			ziel = V(0, h * (0.62 - 0.08 * x), -0.6 * pfad * (1 - x))
			fov = 56 - 4 * x
			for _, z in TRITT do ruck += (0.006 + 0.012 * ctx.schwer) * s * pulse(t, z, 0.2) * ease(t, z - 0.02, z) end
		elseif t < RAUS then
			local d = s * 1.18 * clamp(1.05 / eng, 1, 2.2)
			cam = V(0.2 * s * travel * (1 - ease(t, NAH, RAUS)), h * 0.44, 0.5 * l + d)
			ziel, fov = V(0, h * 0.62, 0.25 * l), 44 + 5 * prall * travel
			for i, z in HIEB do ruck += (0.03 + 0.012 * i) * s * pulse(t, z, 0.28) * ease(t, z - 0.02, z) end
		else
			local x = ease(t, RAUS, EIN)
			local st = pulse(t, EIN, 0.7) * ease(t, EIN - 0.02, EIN)
			cam = V(-0.2 * s * (1 - ease(t, EIN, HAND)) * travel, 0.06 * h + 0.1 * s, dTier * (1.3 - 0.1 * x + 0.12 * st - 0.06 * ease(t, EIN, HAND)) * 1.0)
			ziel = V(0, (tier.Y + 0.45 * h) * (1 - x) * 0.8 + (hub * 0.8 + h * 0.5) * x, 0)
			fov = 62 - 9 * x + 14 * st * travel
			ruck = 0.06 * s * pulse(t, RAUS, 0.4) + 0.17 * s * st + 0.03 * s * pulse(t, ZU, 0.3) * ease(t, ZU - 0.02, ZU)
		end
		result.shake = if ruhig then 0 else ruck
		result.camera = stage * CFrame.lookAt(cam, ziel) + result.versatz
		result.weite, result.fov = (ziel - cam).Magnitude, fov
		-- ---------- Farbstich, Licht ----------
		local nacht = if drin then 1 else ease(t, KN[2], AUF + 0.2) * (1 - ease(t, ZU, M.Duration - 0.2))
		self.nacht = nacht
		local flacker = if t < 0.75 and not wenig then 0.35 * schlag(t, 0.18, 0.05, 0.02) + 0.5 * schlag(t, 0.4, 0.04, 0.02) else 0
		result.dark = if drin then 0.12 else 0.5 * nacht * (1 - 0.6 * pulse(t, AUF, 0.4) * ease(t, AUF - 0.02, AUF)) * (if da then 0.6 else 1) + flacker
		result.stich = WEISS:Lerp(if drin then rgb(232, 220, 255) else NACHT, max(nacht, flacker))
		klar(if drin then 1 else ease(t, KN[2], AUF) * (1 - ease(t, HAND, M.Duration - 0.15)))
		flug.Enabled = t >= KN[2] and t < REIN - 0.3
		mal("k1", t, KN[1], function() rissfunken:Emit(math.ceil(14 * q)) end)
		mal("k2", t, KN[2], function() rissfunken:Emit(math.ceil(22 * q)) end)
		mal("k3", t, KN[3], function() rissfunken:Emit(math.ceil(34 * q)) end)
		mal("auf", t, AUF, function() rissfunken:Emit(math.ceil(60 * q)) end)
		mal("raus", t, RAUS, function() rissfunken:Emit(math.ceil(50 * q)) end)
		mal("zu", t, ZU, function() rissfunken:Emit(math.ceil(40 * q)) end)
		mal("ein", t, EIN, function() qualm:Emit(math.ceil(8 * q)) funken:Emit(math.ceil(90 * q)) end)
		licht.Brightness = if drin then 0 else 1.6 * ease(t, KN[1], AUF) * (0.8 + 0.2 * sin(t * 21)) * (1 - ease(t, ZU - 0.05, ZU + 0.3))
		gegenTeil.CFrame = stage * C(0, 1.2 * h, tier.Z + (if da then 0.8 * s else -0.9 * s)) + result.versatz
		gegen.Brightness = if da then 5 * pulse(t, EIN, 0.7) elseif t >= HALLE then 4 else 0
		if t >= M.Duration then self:destroy() end
		return result
	end

	-- nach der Kamera: alles ausrichten
	function self:bild(cf, fov, seiten)
		if dead then return end
		local t = jetzt
		local drin, da, nach = t >= REIN and t < RAUS, t >= EIN, t - EIN
		local nacht = self.nacht or 0
		Tl.vorladen = if t < REIN then cf else nil
		for _, o in flaechen do o.dran, o.jetzt = nil, 0 end
		local tf = 2 * tan(rad(fov / 2))
		local zu = cf.Rotation
		local vs = if drin then HOCH else Vector3.zero
		local lc = stage:PointToObjectSpace(cf.Position - vs)
		local blick = V(cf.LookVector.X, 0, cf.LookVector.Z)
		blick = if blick.Magnitude > 0.05 then blick.Unit else -stage.LookVector
		local rechts = blick:Cross(Vector3.yAxis)
		local function senk(p) return CFrame.fromMatrix(p, rechts, Vector3.yAxis) end
		local function welt(x, y, z) return (stage * C(x, y, z)).Position + vs end

		if not drin then
			-- ---------- Himmel: Sturm zieht um den Riss zusammen ----------
			local weit = lc.Z + Rz + 0.5 * H + 6
			if nacht > 0.01 then
				local hoch = 3.9 * weit
				local function am(x, y, tiefe) return senk(cf.Position + blick * weit * tiefe + rechts * x * weit + V(0, y * weit, 0)) end
				zeig(sturm, am(0, 0.115 * 3.9, 1), 5.8 * weit, hoch, ease(nacht, 0, 0.7))
				for i, o in wolken do
					local seite, r = if i % 2 == 0 then 1 else -1, (i - 1) // 2
					local rein = 1 - ease(t, KN[2] + 0.06 * i, AUF + 0.3 + 0.06 * i)
					zeig(o, am(seite * (0.62 + 0.26 * r + 2 * rein) + 0.05 * sin(t * 0.7 + i), 0.55 + 0.36 * r, 0.97 - 0.02 * i), (1.6 + 0.3 * r) * weit * seite, (0.5 + 0.1 * r) * weit, 0.95 * ease(nacht, 0, 0.4))
				end
				for i, o in blitze do
					local v = ({ { 0.7, 0.72, 0.62, 1.5 }, { -0.72, 0.7, 0.62, 1.45 }, { -0.9, 1, 1.6, 0.42 }, { 0.9, 0.9, 1.6, 0.42 } })[i]
					local x = 0
					for _, z in ({ { KN[3], BLICK, RAUS + 0.35 }, { AUF, SOG, EIN + 0.3 }, { KN[3] + 0.3, AUGE + 0.2, RAUS }, { AUF + 0.25, BLICK + 0.3, EIN } })[i] do x = max(x, schlag(t, z, 0.08, 0.24)) end
					zeig(o, am(v[1] * min(1, 0.55 + 0.4 * eng), v[2], 0.94), v[3] * weit * (if i == 4 then -1 else 1), v[4] * weit, x * (if wenig then 0.35 else 1))
				end
			end
			-- ---------- Riss ----------
			local hs = 0.16 * ease(t, KN[1] - 0.03, KN[1] + 0.05) + 0.3 * ease(t, KN[2] - 0.03, KN[2] + 0.06) + 0.54 * ease(t, KN[3] - 0.03, KN[3] + 0.09)
			local zuck = 1 + 0.012 * sin(t * 37) + 0.02 * sin(t * 5.3)
			local offen = 0.3 * ease(t, AUF - 0.03, AUF + 0.09) + 0.7 * ease(t, AUGE - 0.15, AUGE + 0.2) + 0.18 * ease(t, SOG, REIN)
			if t >= RAUS then offen, hs = 1.15 + 0.25 * pulse(t, RAUS, 0.4), 1 end
			local schliesst = ease(t, ZU - 0.33, ZU)
			offen *= 1 - schliesst
			local lang = H * hs * (1 - 0.94 * ease(t, ZU - 0.02, ZU + 0.16))
			local y0 = Ry - 0.2 * H * (1 - ease(t, KN[2] - 0.03, KN[3] + 0.09))
			if lang > 0.1 and t < ZU + 0.4 then
				local mitte = CFrame.lookAt(welt(0, y0, -Rz), welt(0, y0, 0)) * A(0, pi, 0)
				mitte = CFrame.fromMatrix(welt(0, y0, -Rz), stage.RightVector, stage.UpVector)
				local b = lang * offen * zuck
				local auf = ease(offen, 0.02, 0.1)
				zeig(glut, mitte * C(0, 0, -1.2), lang * (0.7 + 0.7 * offen), lang * 1.35, 0.75 * (1 - ease(t, ZU, ZU + 0.35)))
				zeig(spalt, mitte, b, lang, auf)
				zeig(kante, mitte * C(0, 0, 0.5), b, lang, auf * (0.85 + 0.15 * sin(t * 29)))
				zeig(sprung, mitte * C(0, 0, 0.6), lang * (0.75 + 0.15 * sin(t * 3)), lang, (1 - ease(offen, 0.15, 0.45)) * (0.8 + 0.2 * sin(t * 43)) * (1 - ease(t, ZU + 0.05, ZU + 0.3)))
				-- Riesenauge
				if t < REIN then
					local lid = ease(t, AUGE, AUGE + 0.22) * (1 - 0.95 * schlag(t, AUGE + 0.42, 0.04, 0.1)) * (1 - ease(t, SOG + 0.1, SOG + 0.3))
					local enge = ease(t, BLICK - 0.05, BLICK + 0.07)
					local sieht = 0.85 * ease(t, AUGE + 0.3, AUGE + 0.38) - 1.7 * ease(t, AUGE + 0.6, AUGE + 0.7) + 0.85 * ease(t, BLICK - 0.1, BLICK)
					if lid > 0.02 then
						zeig(iris, mitte * C(0.02 * lang * sieht, 0, 0.15), b * 0.98, lang * lid * 0.98, 1)
						zeig(pupille, mitte * C(0.05 * lang * sieht, -0.012 * lang * enge, 0.3), lang * (0.95 - 0.55 * enge + 0.03 * sin(t * 24)), lang * 0.43 * lid, 1)
						zeig(lichtring, mitte * C(0, 0, 0.42), 0.95 * lang, 0.95 * lang, 0.22 * lid + 0.4 * schlag(t, BLICK, 0.06, 0.4))
					end
				end
				for i, o in zweig do -- Blitze schlagen aus dem Riss
					local a = 0
					for _, z in ({ { KN[3] + 0.05, AUGE - 0.15, SOG + 0.15, RAUS + 0.1 }, { AUF + 0.06, BLICK + 0.05, SOG + 0.4, EIN - 0.2 }, { KN[2], AUF + 0.3, SOG, RAUS } })[i] do a = max(a, schlag(t, z, 0.06, 0.2)) end
					local seite = if i == 1 then 1 else -1
					zeig(o, if i == 3 then mitte * C(0, -0.05 * lang, 0.8) else mitte * C(seite * 0.36 * lang, 0.02 * lang, 0.8) * A(0, 0, seite * 1.15), if i == 3 then 1.5 * lang else 0.34 * lang, if i == 3 then 0.36 * lang else 0.95 * lang, a * (if wenig then 0.4 else 1))
				end
				zeig(bodenlicht, stage * C(0, 0.16, -Rz * 0.75) * FLACH, 1.5 * lang, 1.5 * lang, 0.55 * hs * (1 - ease(t, ZU, ZU + 0.4)))
			end
			-- Bilder, die gleich gross erscheinen, haengen vorher fast unsichtbar in voller Groesse da: sonst laedt Roblox sie erst beim Aufklappen scharf und man saehe kurz einen hellen Kasten
			if t < AUGE + 0.3 then
				local voll = CFrame.fromMatrix(welt(0, Ry, -Rz + 0.2), stage.RightVector, stage.UpVector)
				for _, o in { spalt, kante, sprung, iris, pupille } do if o.jetzt < 0.0151 then zeig(o, voll, H, H, 0.03) end end
			end
			local s0 = ease(t, SOG, REIN)
			if s0 > 0 and t < REIN then strom.dran = true Tl.schirm(strom, cf, fov, seiten, 3, 1.35 * max(1, seiten / 1.35) * (1.5 - 0.5 * s0) / seiten, max(1, seiten / 1.35) * (1.5 - 0.5 * s0), 0.7 * s0) end
			for i, o in nebel do
				if nacht > 0.02 then
					local x = ((i * 0.41 + t * 0.04) % 1 - 0.5) * 1.6 * H
					zeig(o, senk(welt(x, 0.05 * H, -Rz + 2 + i * 0.09 * Rz)), 0.7 * H * (if i % 2 == 0 then -1 else 1), 0.17 * H, 0.55 * nacht * (if da then 0.4 else 1))
				end
			end
		end

		-- ---------- Bodenplatten: steigen, kreisen, fliegen in den Riss; beim Einschlag nach aussen ----------
		for _, e in brocken do
			local pp, x, alpha = nil, 0, 0
			if t >= KN[2] + e.ab * 0.7 and t < REIN then
				x = t - KN[2] - e.ab * 0.7
				local z = clamp((t - SOG - e.ab * 0.18) / 0.42, 0, 1) ^ 2
				pp = V(e.x, e.hoch * ease(x, 0, 2.2) + 0.012 * H * sin(t * 2 + e.ab * 9), e.z):Lerp(V(0, Ry, -Rz - 1), z)
				if z >= 1 then pp = nil end
			elseif da and nach < 1.4 then
				x = nach
				pp = V(e.v.X * 0.4 * s, 0, e.v.Z * 0.25 * s) + e.v * s * nach * 0.9 - V(0, 2.9 * s * nach * nach, 0)
				pp = V(pp.X, max(pp.Y, 0.3 * e.g), pp.Z)
				alpha = ease(nach, 1, 1.4)
			end
			if pp then
				local b = stage * C(pp) * A(e.dreh.X * x, e.dreh.Y * x, e.dreh.Z * x)
				e.a.CFrame, e.a.Transparency = b, alpha
				if e.b then e.b.CFrame, e.b.Transparency = b * C(0, e.g * 0.42, 0), alpha end
			else parken(e.a) if e.b then parken(e.b) end end
		end

		-- ---------- Tunnel aus Scherben ----------
		local tunnel = t >= REIN and t < HALLE
		local tief = if tunnel then 320 else lc.Z + pfad + 6 * s + 20
		if drin then
			local x = if tunnel then ease(t, REIN, HALLE) else (t - HALLE) / (RAUS - HALLE)
			local g = if tunnel then 1.35 + 0.35 * x else 1.75 + 0.35 * x * travel
			local br = max(1.5 * g, seiten * 1.1)
			local yy = if tunnel then 0 else 0.1
			loch.dran = true
			Tl.zeig(loch, cf * C(0, yy * tief * tf, -tief) * A(0, 0, if tunnel then 0.35 * (t - REIN) * travel else 0.05 * sin(t * 0.8)), tief * tf * br, tief * tf * g * (if tunnel then 1.25 else 1), 1)
		end
		for i, e in scherben do
			if tunnel then
				local f = (t - REIN) * 1.05 + 0.25 * ease(t, REIN, REIN + 0.6)
				local u = (e.u + f) % 1
				local z = -230 * (1 - u) ^ 1.25 + 4
				local r = 26 * e.r
				local g = 21 * e.g
				local wi = e.w + 0.7 * (t - REIN) * travel
				local ein = ease(u, 0, 0.12) * (1 - ease(u, 0.96, 1))
				local p = V(cos(wi) * r * min(1.15, 0.45 + 0.5 * eng), sin(wi) * r * (if eng < 1 then 1 else 0.72), z)
				zeig(e.o, stage * C(p) * A(e.dx * 0.8 + 0.3 * sin(t * 1.3 + i), e.dy * 0.8 + 0.3 * sin(t * 1.1 + i), e.dz + t * e.dx) + HOCH, g, g, ein)
			elseif t >= HALLE and t < NAH then -- treiben in der Halle hinten mit
				if i <= 12 then
					local seite = if i % 2 == 0 then 1 else -1
					zeig(e.o, stage * C(seite * (1.1 + 0.28 * i) * s, (0.2 + 0.85 * e.r + 0.1 * sin(t + i)) * s - 0.6 * s * (i % 3), -pfad - (0.4 + 0.33 * i) * s) * A(e.dx * 0.6, e.dy * 0.6 + 0.2 * sin(t * 0.8 + i), e.dz + 0.15 * t) + HOCH, 0.62 * s * e.g, 0.62 * s * e.g, 1)
				end
			elseif t >= RAUS and t < RAUS + 1.25 then -- fliegen mit dem Tier aus dem Riss
				if i <= 16 then
					local n = t - RAUS
					local p = V((e.v.X * 0.5 + (if e.v.X < 0 then -0.35 else 0.35)) * H * (0.12 + 1.5 * n), Ry + e.v.Y * 0.4 * H * n * 1.6 - 0.55 * H * n * n, -Rz + e.v.Z * (lc.Z + Rz) * n * 0.95)
					local g = 0.13 * H * e.g
					zeig(e.o, stage * C(p) * A(e.dx * (1 + 5 * n), e.dy * (1 + 5 * n), e.dz * (1 + 3 * n)), g, g, ease(n, 0, 0.04) * (1 - ease(n, 0.85, 1.25)))
				end
			end
		end
		-- ---------- Inseln aus allen Welten ----------
		for i, e in inseln do
			if tunnel then
				local u = (t - REIN) / (HALLE - REIN) * 1.25 - 0.11 * (i % 6)
				if u > 0 and u < 1 then
					local seite = if i % 2 == 0 then 1 else -1
					insel(e, stage * C(seite * (30 + 7 * (i % 3)) * min(1.1, 0.55 + 0.4 * eng), 16 * sin(i * 2.1) - 6, -210 * (1 - u) + 8) * A(0.4 * sin(i) + u, i + u * 1.5, seite * 0.5 + u * 0.7) + HOCH, 22 / s)
				else inselWeg(e) end
			elseif t >= HALLE and t < RAUS then
				local eng2 = min(1, 0.55 + 0.3 * eng)
				insel(e, stage * C(e.x * eng2, e.y + 0.05 * s * sin(t * 0.9 + e.ph), e.z - (if t >= NAH then 1.2 * s else 0) - 0.35 * pfad) * A(0.05 * sin(t * 0.7 + e.ph), e.ph + 0.14 * (t - HALLE), e.kipp + 0.04 * sin(t * 0.8 + e.ph)) + HOCH, 1)
			else inselWeg(e) end
		end
		-- ---------- Glasbruecke: baut sich vor dem Tier, zerfaellt hinter ihm ----------
		for i, e in platten do
			if t >= HALLE and t < RAUS then
				local vorn = e.z - tier.Z -- Abstand zum Tier
				local bau = if t >= NAH then 1 else clamp((1.1 * l + 1.5 * tl - vorn) / (1.6 * tl), 0, 1)
				local fall = max(0, (-vorn - 1.05 * l - 0.6 * tl) / (1.3 * tl))
				local r = 1 - ease(bau, 0, 1)
				local tritt = 0
				for _, z in TRITT do tritt = max(tritt, pulse(t, z, 0.35) * ease(t, z - 0.02, z) * max(0, 1 - abs(vorn - 0.25 * l) / (0.6 * l + tl))) end
				if bau > 0.01 and fall < 3 then
					local b = stage * C(e.x * 1.6 * s * r, -e.dick * 0.5 - 1.3 * s * r - 0.5 * s * fall * fall - 0.012 * s * tritt, e.z + 0.8 * s * r) * A(e.dreh.X * (r + 0.4 * fall), e.dreh.Y * r, e.dreh.Z * (r + 0.4 * fall)) + HOCH
					e.p.CFrame, e.p.Transparency = b, 0.25 + 0.5 * r
					e.p.Color = rgb(76, 40, 156):Lerp(rgb(206, 150, 255), 0.7 * tritt)
					for _, k in e.k do k[1].CFrame, k[1].Color = b * k[2], VIOLETT:Lerp(WEISS, 0.25 + 0.6 * max(tritt, r)) end
				else parken(e.p) for _, k in e.k do parken(k[1]) end end
			else parken(e.p) for _, k in e.k do parken(k[1]) end end
		end
		if t >= HALLE and t < RAUS then
			zeig(glut, C(welt(0, tier.Y + 0.55 * h, tier.Z - 0.6 * l - 0.6)) * zu, 2.6 * s, 2.6 * s, 0.5)
			for i, o in blitze do
				local a = 0
				for k, z in TRITT do if k % 4 == i % 4 then a = max(a, schlag(t, z, 0.05, 0.25)) end end
				if HIEB[i] then a = max(a, schlag(t, HIEB[i], 0.06, 0.2)) end
				local seite = if i % 2 == 0 then 1 else -1
				o.dran = true
				Tl.schirm(o, cf, fov, seiten, tief * 0.96, if i < 3 then 0.45 / seiten else 1.1 * seite / max(1, seiten * 0.7), if i < 3 then 1.05 else 0.3, a * (if wenig then 0.35 else 1), seite * 0.33, if i < 3 then 0.12 else 0.3, 0)
			end
		end

		-- ---------- Glas: zerspringt beim Eintritt nicht, aber beim Ausbruch ----------
		local nb = t - RAUS
		for i, e in glas do
			if nb >= 0 and nb < 1.3 then
				local p = V(cos(e.w) * e.r * 0.2 * H * (1 + 3.4 * nb * e.v), Ry + sin(e.w) * e.r * 0.4 * H * (1 + 1.6 * nb) - 0.75 * H * nb * nb, -Rz + (lc.Z + Rz) * 0.9 * nb * e.v)
				if abs(p.X) < 0.6 * s and p.Z > -0.2 * Rz then p = V((if cos(e.w) < 0 then -0.6 else 0.6) * s, p.Y, p.Z) end -- nicht vor das Tier
				local m = stage * C(V(p.X, max(p.Y, 0.2), p.Z)) * A(e.dreh.X * nb, e.w + e.dreh.Y * nb, e.dreh.Z * nb)
				local a = ease(nb, 0.9, 1.3)
				e.p.CFrame, e.k.CFrame, e.p.Transparency, e.k.Transparency = m, m * C(0.02 * e.d, 0, 0) * A(-0.588, 0, 0), a, a
			else parken(e.p) parken(e.k) end
		end

		-- ---------- Einschlag ----------
		if da then
			local weg = ease(t, HAND + 0.2, M.Duration - 0.15)
			local rg = 3.4 * s * ease(nach, -0.05, 0.1)
			zeig(risse, stage * C(0, 0.16, 0) * FLACH, rg, rg, (1 - weg) * (0.85 + 0.15 * sin(t * 6)))
			for i, o in druck do
				local x = clamp((nach - 0.12 * (i - 1)) / 0.75, 0, 1)
				local g = 11 * s * (1 - (1 - x) ^ 2.4)
				zeig(o, stage * C(0, 0.35, 0) * FLACH, g, g, if x > 0 and x < 1 then 1 - x * x else 0)
			end
			for i, o in wand do
				local x = clamp(nach / 1.4, 0, 1)
				local r = s * (0.6 + 2.2 * (1 - (1 - x) ^ 2))
				local wi = pi / 2 + (i - 2.5) * 0.85
				local b = s * (2.2 + 1.4 * x)
				zeig(o, senk(welt(cos(wi) * r * 1.3, b * 0.15, -sin(wi) * r * 0.5 - 0.3 * l)), b * (if i % 2 == 0 then -1 else 1), b * 0.38, 0.6 * ease(nach, 0.01, 0.07) * (1 - ease(nach, 0.25, 0.85)))
			end
			for i, o in staub do
				local seite = if i % 2 == 0 then 1 else -1
				local v = 1 - (1 - clamp(nach, 0, 1)) ^ 2
				local g = s * (0.5 + 0.6 * v)
				zeig(o, senk(welt(seite * (0.6 + (0.7 + 0.25 * i) * v) * s, 0.33 * g, (0.4 - 0.25 * (i // 2)) * s)), g * seite, g * 0.93, 0.65 * ease(nach, 0, 0.05) * (1 - ease(nach, 0.25, 0.75)))
			end
		end
		local ts = max(if t >= REIN and t < REIN + 1.2 then 0.75 * (1 - ease(t, REIN + 0.7, REIN + 1.2)) else 0, 0.85 * schlag(t, RAUS, 0.1, 0.35), 0.8 * schlag(t, EIN, 0.1, 0.35))
		if ts > 0.01 then
			tempo.dran = true
			local g = 1.12 + 0.25 * abs(sin(t * 9)) + 0.8 * max(0, if t >= EIN then nach elseif t >= RAUS then nb else 0)
			Tl.schirm(tempo, cf, fov, seiten, 3, 1.35 * max(1, seiten / 1.35) * g / seiten, max(1, seiten / 1.35) * g, ts)
		end
		for _, o in flaechen do if not o.dran then Tl.zeig(o, WEG, 1, 1, 0) end end

		-- ---------- Spruenge auf der Scheibe vor uns ----------
		for i, o in bruch do
			if t >= HIEB[1] and t < RAUS + 0.04 then
				local nr = if t >= HIEB[3] then 3 elseif t >= HIEB[2] then 2 else 1
				local g = 1.35 * max(1, seiten) * (1 + 0.03 * pulse(t, HIEB[nr], 0.2))
				Tl.setz(o, 0.5 + 0.06 / max(1, seiten), 0.7, g / seiten, g, 0, if i == nr then 0.95 else 0)
			else Tl.setz(o, 0.2 * i, 0.4, 0.05, 0.05, 0, if t < 1.5 then 0.015 else 0) end
		end
		-- ---------- Licht der Schnitte, Kinobalken ----------
		local farbe, b = if wenig or ruhig then rgb(60, 40, 100) else rgb(236, 214, 255), 0
		b = max(b, 0.4 * schlag(t, KN[3], 0.02, 0.12), 0.55 * schlag(t, AUF, 0.02, 0.2), ease(t, REIN - 0.1, REIN - 0.01) * (1 - ease(t, REIN + 0.03, REIN + 0.3)), 0.25 * schlag(t, HIEB[1], 0.02, 0.1), 0.35 * schlag(t, HIEB[2], 0.02, 0.1), 0.97 * schlag(t, RAUS, 0.05, 0.26), 0.8 * schlag(t, EIN, 0.03, 0.22), 0.4 * schlag(t, ZU, 0.02, 0.25))
		local schwarz = max(ease(t, HALLE - 0.08, HALLE - 0.01) * (1 - ease(t, HALLE + 0.03, HALLE + 0.3)), 0.95 * schlag(t, NAH, 0, 0.1))
		if schwarz > b then farbe, b = rgb(6, 3, 14), schwarz end
		Tl.blitz(farbe, b, 300)
		Tl.balken(seiten, ease(t, 0, 0.4) * (1 - ease(t, HAND, HAND + 0.4)))
	end
	return self
end
return M
