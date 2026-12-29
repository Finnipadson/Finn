-- Bubble Safari: IntroGoetter (ModuleScript). Enthuellung "Beschwoerung der Goetter" nach den Bildern des Users (Konzepte/cutscene-goetter):
-- 1) sechs alte Saeulen brechen aus dem Boden, ihre Zeichen laden die Blase auf, 2) ein Strahl reisst die Kamera durch die Wolken hoch, 3) das Himmelstor ist zu, etwas schlaegt zweimal von innen dagegen, dann fliegt es auf: das Tier kommt als Schatten aus der Sonne, Augen in Grossaufnahme,
-- 4) grosser Moment: Lichtfluegel, Krone, leuchtende Augen, 5) es kommt in der Lichtsaeule herab, schlaegt ein und alle Saeulen zerbrechen.
-- Bilder aus UI/szene_goetter_bauen.py, Saeule aus Blender/_Skripte/szene_saeule.py (ReplicatedStorage.SzenenModelle), Toene aus UI/szene_goetter_ton.py. Tunnel und Himmel liegen HOCH ueber der Karte.
-- landet = true: das Tier setzt bei Handover auf, danach gibt es keinen Sprung mehr aus der Blase.
local RS = script.Parent
local T = require(RS:WaitForChild("SzenenTeile"))
local STRAHL, FLUG, TOR, AUF, NAH, HELD, WELT, EIN = 3.3, 3.5, 4.05, 5.75, 8.3, 8.95, 10.25, 11.2
local LOS, STEHT, SCHRITTE = AUF + 0.42, NAH - 0.08, 5 -- das Tier geht mit 5 schweren Schritten die Treppe herunter
-- Schrittuhr: 0..SCHRITTE, faehrt weich an und aus; bei jeder ganzen Zahl setzt ein Fuss auf
local function schrittuhr(t)
	local x, a = math.clamp((t - LOS) / (STEHT - LOS), 0, 1), 0.14
	local y = if x < a then x * x / (2 * a) elseif x > 1 - a then 1 - a - (1 - x) ^ 2 / (2 * a) else x - a / 2
	return SCHRITTE * y / (1 - a)
end
local TRITT = {}
do
	local n = 1
	for z = LOS, STEHT + 0.005, 0.005 do if n <= SCHRITTE and schrittuhr(z) >= n - 0.001 then TRITT[n] = z n += 1 end end
end
local KLOPF = { 4.65, 5.2 } -- Schlaege von innen gegen das Tor
local SLAM = EIN - 0.24 -- ab hier stuerzt das Tier
local M = { Handover = EIN, Duration = 12.7, Cues = {} }
local GEBURT = { 0.5, 0.76, 0.98, 1.16, 1.31, 1.43 }
for i, z in GEBURT do table.insert(M.Cues, { z - 0.08, "saeule", 0.45 + 0.06 * i, 1.2 - 0.08 * i }) end
for i = 1, 6 do table.insert(M.Cues, { 1.85 + 0.11 * i, "zeichen", 0.35 + 0.04 * i, ({ 1, 1.26, 1.498, 2, 2.52, 2.996 })[i] }) end
for _, v in { { 0.05, "grollen" }, { 1.76, "laden", 0.5 }, { 2.88, "herz" }, { 3.1, "herz", 0.85 }, { STRAHL, "strahl" }, { TOR, "grollen", 0.7 }, { KLOPF[1], "klopf", 0.8 }, { KLOPF[2], "klopf", 1, 0.88 }, { AUF, "aufbruch" }, { AUF, "tor", 0.6 }, { HELD - 1.9, "chor" }, { NAH + 0.02, "herz", 0.9 }, { NAH + 0.25, "zeichen", 0.6, 0.5 }, { HELD, "pauke" }, { HELD + 0.05, "fluegel" }, { HELD + 0.4, "klopf", 0.8, 0.8 }, { WELT - 0.15, "sturz" }, { SLAM, "strahl", 0.6, 1.3 }, { EIN, "einschlag", nil, nil, true }, { EIN, "klopf", 0.9, 0.7 } } do table.insert(M.Cues, v) end
M.BILD = { himmel = "rbxassetid://114639686448780", wolken = "rbxassetid://108019149684881", tunnel = "rbxassetid://93734086060345", tor = "rbxassetid://130254300170374", tuer = "rbxassetid://101861842465453", fluegel = "rbxassetid://138257302263551",
	feder = "rbxassetid://77399137026803", ring = "rbxassetid://113391933456358", sonne = "rbxassetid://89627602940238", krone = "rbxassetid://110837359217922", goldblase = "rbxassetid://97095741360688", insel = "rbxassetid://73277097995463",
	lichtsaeule = "rbxassetid://136711302722578", strahlen = "rbxassetid://94015260102031", band = "rbxassetid://101729294005783", risse = "rbxassetid://124705323252844", schein = "rbxassetid://100649624840396", glutsonne = "rbxassetid://87905188420997", donner = "rbxassetid://90449688490667", stein = "rbxassetid://81618428436625" }
-- Blitze: Zeit, welche der zwei Flaechen, Ort (Saeule in der Welt, sonst Seite)
local DONNER = { { 0.46, 1, 1 }, { 0.98, 2, 4 }, { 1.4, 1, 6 }, { TOR + 0.28, 2, -1 }, { KLOPF[2] + 0.05, 1, 1 }, { AUF + 0.1, 2, 1 }, { HELD + 0.4, 1, -1 }, { HELD + 0.7, 2, 1 }, { EIN - 0.03, 1, 0 } }
for i, d in DONNER do table.insert(M.Cues, { d[1], "donner", ({ 0.7, 0.6, 0.8, 0.5, 0.5, 0.4, 0.6, 0.5, 0.7 })[i], 1.12 - 0.07 * (i % 4) }) end
local HOCH = Vector3.new(0, 3000, 0)
local ease, pulse, feder, WEG = T.ease, T.pulse, T.feder, T.WEG
local V, C, A = Vector3.new, CFrame.new, CFrame.Angles
local sin, cos, tan, rad, max, min, clamp = math.sin, math.cos, math.tan, math.rad, math.max, math.min, math.clamp
local FLACH = A(-math.pi / 2, 0, 0) -- liegt auf dem Boden
local WEISS, GOLD, DUNKEL = Color3.new(1, 1, 1), Color3.fromRGB(255, 200, 70), Color3.fromRGB(74, 52, 32)

function M.new(ctx)
	local speed = if ctx.short then 2 else 1
	local self = { Handover = M.Handover / speed, Duration = M.Duration / speed, Cues = {}, landet = true }
	for _, v in M.Cues do if not (ctx.short and v[2] == "laden") then table.insert(self.Cues, { v[1] / speed, v[2], v[3], v[4], v[5] }) end end
	if ctx.beinlang then for i, z in TRITT do table.insert(self.Cues, { z / speed, "klopf", 0.22 + 0.4 * ctx.schwer, 1.25 - 0.4 * ctx.schwer - 0.05 * (i % 2) }) end end
	local h, w, l, hub = ctx.petHeight, ctx.petWidth, ctx.petLength, ctx.hub or 0
	local stage, q = ctx.stage, clamp(ctx.quality, 0.3, 1)
	local ruhig, wenig = ctx.calm, ctx.wenig
	local travel = if ruhig then 0.4 else 1
	local aspect = max(0.18, ctx.aspect)
	local schmal = clamp(aspect / 1.6, 0.42, 1) -- Hochformat: alles rueckt zusammen
	local D0 = ctx.bubbleSize
	local s = max(h, w * 0.84, l * 0.65) -- Mass des Tiers
	local S = max(s, D0 * 0.75) -- Mass der Buehne in der Welt
	local Tl = T.neu("Goetter", ctx.parent, M.BILD)
	local fl, zeig, schirm = Tl.flaeche, Tl.zeig, Tl.schirm
	local farbe = GOLD:Lerp(ctx.color, 0.25)
	local rng = Random.new(77)

	-- ---------- Teile ----------
	local vorlage = RS:FindFirstChild("SzenenModelle")
	local function mesh(name)
		local p = vorlage[name]:Clone()
		p.CFrame, p.Parent = WEG, Tl.ordner
		return p
	end
	-- Saeulen: x, z, Hoehe (in S). Vorn klein, hinten hoch; kommen in dieser Reihenfolge
	local ORT = { { -1.98, 0.1, 1.45 }, { 1.98, 0.1, 1.45 }, { -1.6, -1.05, 1.95 }, { 1.6, -1.05, 1.95 }, { -0.92, -1.9, 2.5 }, { 0.92, -1.9, 2.5 } }
	local ZEICHEN = { 1, 6, 2, 5, 3, 4 }
	local saeulen = {}
	for i, o in ORT do
		local k = o[3] * S / 10
		local x = o[1] * S * max(schmal, 0.45) + math.sign(o[1]) * max(0, w * 0.5 - 0.7 * S) * 0.6
		local fuss = V(x, 0, o[2] * S)
		local e = { k = k, fuss = fuss, cf = CFrame.lookAt(fuss, V(x * 0.25, 0, 3.2 * S)), teile = {}, ab = GEBURT[i], an = 1.85 + 0.11 * i }
		for _, t in { { "Stein" }, { "Gold" }, { "Moos" }, { "Zeichen" .. ZEICHEN[i], C(0, 6.22, -1.27) } } do
			local v = vorlage[t[1]]
			local p = mesh(t[1])
			local off = t[2] or C(v.Position)
			p.Size = v.Size * k
			table.insert(e.teile, { p = p, off = C(off.Position * k) * off.Rotation })
			if t[2] then e.zeichen = p end
		end
		saeulen[i] = e
	end
	local function stelle(e, cf) for _, t in e.teile do t.p.CFrame = if cf then cf * t.off else WEG end end
	-- Brocken: fliegen beim Durchbruch und noch einmal beim Einschlag
	local brocken = {}
	for i = 1, math.floor(26 * q) + 6 do
		local p = mesh("Brocken")
		local e = saeulen[(i - 1) % 6 + 1]
		local r = V(rng:NextNumber(-1, 1), 0, rng:NextNumber(-1, 1))
		local aussen = (e.fuss * V(1, 0, 1)).Unit
		p.Size *= e.k * rng:NextNumber(0.22, 0.5)
		brocken[i] = { p = p, c = { AUF, V(rng:NextNumber(-0.7, 0.7), rng:NextNumber(0.1, 1.6), 0), V(rng:NextNumber(-1.5, 1.5), rng:NextNumber(0.3, 1.8), rng:NextNumber(1.6, 4.6)) }, -- in Tierbreiten, vom Tor zur Kamera
			 gross = rng:NextNumber(1.7, 2.8), z = p.Size, dreh = V(rng:NextNumber(-7, 7), rng:NextNumber(-7, 7), rng:NextNumber(-7, 7)),
			a = { e.ab, e.fuss + r * e.k * 2, r * S * 0.7 + V(0, rng:NextNumber(1.6, 2.8) * S, 0.5 * S) },
			b = { EIN, e.fuss + V(0, rng:NextNumber(0.15, 0.95) * e.k * 10, 0) + r * e.k, aussen * S * rng:NextNumber(1, 2.6) + r * S * 0.6 + V(0, rng:NextNumber(0.6, 2.2) * S, rng:NextNumber(-0.2, 1.6) * S) } }
	end
	-- Flaechen, von hinten nach vorn
	local himmel, himmelWelt = fl("himmel", nil, 0, 1.05), fl("himmel", nil, 0, 1)
	local tunnel = { fl("tunnel", nil, 0.1, 1.15), fl("tunnel", nil, 0.1, 1.15) }
	local inseln = { fl("insel", nil, 0, 1.1), fl("insel", nil, 0, 1.05) }
	local strahlen, sonne, glut = fl("strahlen", nil, 0.9, 1), fl("sonne", nil, 0.3, 1.05), fl("schein", Color3.fromRGB(255, 236, 180), 0.7, 2.2)
	local ringe = { fl("ring", nil, 0.5, 1.2), fl("ring", nil, 0.5, 1.1), fl("ring", nil, 0.5, 1.1) }
	local tor = fl("tor", Color3.fromRGB(255, 226, 205), 0, 1)
	local tuer = { fl("tuer", Color3.fromRGB(255, 232, 205), 0, 1.05), fl("tuer", Color3.fromRGB(255, 232, 205), 0, 1.05) }
	local weg = fl("lichtsaeule", nil, 1, 1.5) -- Lichtstreifen aus dem Tor
	local fluegel = { fl("fluegel", nil, 0.2, 1.15), fl("fluegel", nil, 0.2, 1.15) }
	local krone = fl("krone", nil, 0.25, 1.35)
	local wolken = {}
	for i = 1, 4 do wolken[i] = fl("wolken", nil, 0, 1.05) end
	local saeule, saeule2 = fl("lichtsaeule", nil, 1, 1.7), fl("lichtsaeule", nil, 1, 1.2)
	local goldblase, schein = fl("goldblase", nil, 0.35, 1.3), fl("schein", nil, 1, 1.3)
	local risse, kreis, welle = fl("risse", nil, 0.9, 2), fl("ring", nil, 0.9, 1.9), fl("schein", GOLD, 1, 1.6)
	local glutsonne, schatten = fl("glutsonne", nil, 0.55, 1.35), fl("schein", Color3.fromRGB(60, 22, 40), 0, 1)
	local ritze, komet = fl("lichtsaeule", nil, 1, 2.2), fl("lichtsaeule", nil, 1, 1.8)
	local donner = { fl("donner", nil, 1, 2.4), fl("donner", nil, 1, 2.4) }
	local function farb(o, c) if o.f ~= c then o.f = c o.e.Color = ColorSequence.new(c) end end
	local function stufig(x) return math.floor(x * 24 + 0.5) / 24 end -- Farben nur in Schritten neu setzen
	local blitzfarbe = if wenig or ruhig then DUNKEL else Color3.fromRGB(255, 244, 214)
	-- Lichtstroeme von den Zeichen in die Blase
	local stroeme = {}
	local blasenPunkt = Tl.teil("BlasenPunkt", GOLD)
	blasenPunkt.Size = V(0.1, 0.1, 0.1)
	for i, e in saeulen do
		local a, b, m = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
		local von = (e.cf * C(0, 6.22 * e.k, -1.4 * e.k)).Position
		local hin = (V(0, 1.02 * S, 0) - von).Unit
		local bogen = V(0, ({ -0.5, 1, 1.1, -0.9, 1.3, -1.2 })[i], 0.6)
		a.CFrame = C(von) * CFrame.fromMatrix(Vector3.zero, (hin + bogen).Unit, V(0, 0, 1):Cross((hin + bogen).Unit).Unit)
		b.CFrame = CFrame.fromMatrix(Vector3.zero, stage:VectorToWorldSpace((hin + bogen * 0.8).Unit), stage:VectorToWorldSpace(V(0, 0, 1):Cross((hin + bogen * 0.8).Unit).Unit))
		m.Texture, m.TextureMode, m.TextureLength, m.TextureSpeed = M.BILD.band, Enum.TextureMode.Stretch, 1, 2.2
		m.FaceCamera, m.Segments, m.LightInfluence, m.LightEmission, m.Brightness = true, 18, 0, 1, 2.2
		m.Attachment0, m.Attachment1, m.Transparency, m.Enabled = a, b, NumberSequence.new(1), false
		m.CurveSize0, m.CurveSize1 = 0.75 * S, 0.6 * S
		stroeme[i] = { a = a, m = m, s = 0 }
		b.Parent, m.Parent = blasenPunkt, blasenPunkt
	end
	-- Teilchen
	local buehne = Tl.teil("Boden", GOLD)
	buehne.Size, buehne.CFrame = V(4.4 * S, 0.2, 3 * S), stage * C(0, 0.3, -0.5 * S)
	for _, st in stroeme do st.a.CFrame = buehne.CFrame:ToObjectSpace(stage * st.a.CFrame) st.a.Parent = buehne end
	local staub = Tl.teilchen(buehne, { Texture = M.BILD.schein, Color = ColorSequence.new(GOLD), Size = NumberSequence.new(0.05 * S, 0), Transparency = NumberSequence.new(0.15, 1), Lifetime = NumberRange.new(1, 2), Speed = NumberRange.new(0.2 * S, 0.8 * S), Acceleration = V(0, 0.4 * S, 0), Rate = 34 * q, SpreadAngle = Vector2.new(12, 12), Brightness = 2 })
	local rauch = {}
	for i, e in saeulen do
		local a = Instance.new("Attachment")
		a.CFrame, a.Parent = buehne.CFrame:ToObjectSpace(stage * C(e.fuss + V(0, 0.1 * S, 0))), buehne
		rauch[i] = Tl.teilchen(a, { Texture = "rbxasset://textures/particles/smoke_main.dds", Color = ColorSequence.new(Color3.fromRGB(255, 214, 150), Color3.fromRGB(196, 140, 130)), LightEmission = 0.15, Size = NumberSequence.new(0.35 * S, 1.05 * S), Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(0.4, 0.6), NumberSequenceKeypoint.new(1, 1) }),
			Lifetime = NumberRange.new(0.7, 1.4), Speed = NumberRange.new(0.5 * S, 1.6 * S), SpreadAngle = Vector2.new(85, 85), Drag = 2.5 })
	end
	local luft = Tl.teil("Luft", GOLD) -- Federn und Goldstaub an der Linse vorbei
	local federn = Tl.teilchen(luft, { Texture = M.BILD.feder, Size = NumberSequence.new(0.1 * s), Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.15, 0), NumberSequenceKeypoint.new(0.8, 0.1), NumberSequenceKeypoint.new(1, 1) }), Lifetime = NumberRange.new(1.2, 1.8), Speed = NumberRange.new(0.2 * s, 0.6 * s), Acceleration = V(0, -0.7 * s, 0), SpreadAngle = Vector2.new(180, 180), LightEmission = 0.6, Brightness = 1.5, RotSpeed = NumberRange.new(-120, 120) })
	local funken = Tl.teilchen(luft, { Texture = M.BILD.schein, Color = ColorSequence.new(WEISS, GOLD), Size = NumberSequence.new(0.07 * s, 0), Transparency = NumberSequence.new(0, 1), Lifetime = NumberRange.new(0.6, 1.5), Speed = NumberRange.new(0.8 * s, 3 * s), Drag = 2, Acceleration = V(0, -0.8 * s, 0), SpreadAngle = Vector2.new(180, 180), Brightness = 2.5 })
	local torstaub = Tl.teilchen(luft, { Texture = "rbxasset://textures/particles/smoke_main.dds", Color = ColorSequence.new(Color3.fromRGB(255, 226, 160), Color3.fromRGB(226, 150, 120)), LightEmission = 0.35, Size = NumberSequence.new(0.35 * s, 1.5 * s), Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.45), NumberSequenceKeypoint.new(0.5, 0.7), NumberSequenceKeypoint.new(1, 1) }), Lifetime = NumberRange.new(0.8, 1.6), Speed = NumberRange.new(1.5 * s, 5 * s), SpreadAngle = Vector2.new(75, 75), Drag = 2.2, EmissionDirection = Enum.NormalId.Back })
	local licht = Instance.new("PointLight")
	licht.Shadows, licht.Color, licht.Range, licht.Brightness = false, GOLD, min(60, 4 * S), 0
	licht.Parent = blasenPunkt

	-- ---------- Masse der Kamera ----------
	local T26 = tan(rad(26))
	local weltWeit = max(2.7 * S, 2.65 * S * max(schmal, 0.45) / aspect / tan(rad(29)))
	local nah = max(h * 0.5 / 0.74, w * 0.5 / 0.7 / aspect) / T26 + 0.5 * l
	local Gb = max(4.1 * w, 4.5 * h) -- Breite des Tors
	local Gh, Zt = Gb * 0.606, -Gb * 0.5
	local torWeit = Gb * clamp(0.74 * 1.6 / aspect, 0.72, 1.18)
	-- echte Treppe unter dem Tor, sonst schwebt das Tier vor dem Bild
	local treppe = {}
	for i = 0, 4 do
		local vorn, oben = if i == 4 then (if schmal < 1 then 0.72 else 1.15) else 0.03 + 0.05 * i, if i == 4 then 0.003 * Gb else 0.125 * Gh * (1 - i / 4)
		local dick, breit = oben + 0.04 * Gb, (0.38 + 0.025 * i) * Gb
		local p = Tl.teil("Stufe", if i == 4 then Color3.fromRGB(150, 92, 74) else Color3.fromRGB(206 - 9 * i, 132 - 7 * i, 88 - 4 * i))
		p.Size = V(breit, dick, (vorn + 0.25) * Gb)
		treppe[#treppe + 1] = { p = p, cf = C(0, oben - dick / 2, Zt + (vorn - 0.25) / 2 * Gb), farbe = p.Color }
		if i < 4 or schmal < 1 then -- im Hochformat sieht man die Vorderkante des Bodens
			local k = Tl.teil("Kante", Color3.fromRGB(255, 158, 48))
			k.Size = V(breit * 1.004, (if i == 4 then 0.016 else 0.008) * Gb, 0.012 * Gb)
			treppe[#treppe + 1] = { p = k, cf = C(0, oben - 0.0035 * Gb, Zt + (vorn - 0.005) * Gb), farbe = k.Color }
		end
	end
	for _, e in treppe do e.p.Material, e.p.Transparency, e.p.CFrame = Enum.Material.SmoothPlastic, 0, WEG end
	-- Gang: die Schrittlaenge passt zu den Beinen, damit kein Fuss rutscht
	local pfad = if ctx.beinlang then min(0.42 * Gb, SCHRITTE / 2 * 1.75 * ctx.beinlang) else 0.45 * Gb
	local gang = if ctx.beinlang then { g = 0, weg = 0, staerke = 0, schritt = pfad / h / (SCHRITTE / 2) } else nil
	local fuss = Tl.teil("Fuss", GOLD)
	fuss.Size = V(0.8 * w, 0.1, 0.3 * l)
	local fussstaub = Tl.teilchen(fuss, { Texture = "rbxasset://textures/particles/smoke_main.dds", Color = ColorSequence.new(Color3.fromRGB(255, 226, 170)), LightEmission = 0.3, Size = NumberSequence.new(0.12 * s, 0.5 * s), Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5), NumberSequenceKeypoint.new(1, 1) }), Lifetime = NumberRange.new(0.4, 0.8), Speed = NumberRange.new(0.4 * s, 1.1 * s), SpreadAngle = Vector2.new(80, 80), Drag = 3 })
	local einmal = {}
	local function mal(n, t, ab, f) if t >= ab and not einmal[n] then einmal[n] = true if t < ab + 0.3 then f() end end end
	local result, dead, jetzt, pet = {}, false, 0, nil
	local blase = V(0, D0 / 2, 0)
	function self:destroy()
		if dead then return end
		dead = true
		Tl.weg()
	end

	function self:step(time)
		if dead then return result end
		local t = time * speed
		jetzt = t
		local oben = t >= FLUG and t < WELT
		result.versatz = if oben then HOCH else Vector3.zero
		result.schnitt = if t < FLUG then 0 elseif t < TOR then 1 elseif t < NAH then 2 elseif t < HELD then 3 elseif t < WELT then 4 else 5
		result.fest = 13
		result.flash = 0
		-- Blase: steigt, laedt sich auf, zieht sich zusammen
		blase = V(0, D0 / 2 + (1.02 * S - D0 / 2) * ease(t, 0.1, 1.7) + 0.03 * S * sin(t * 3), 0)
		result.blase = (stage * C(blase)).Position
		result.blasenGr = (1 + max(0.16, 0.52 * S / D0 - 1) * ease(t, 0.5, 2.5) + 0.03 * sin(t * 40) * ease(t, 2.2, 2.7)) * (1 - 0.62 * ease(t, 2.72, 2.9)) * (1 + 0.3 * pulse(t, 2.9, 0.2) + 0.4 * pulse(t, 3.12, 0.18))
		result.blaseWeg = t >= STRAHL
		-- Tier
		local approach
		if gang then
			local g = schrittuhr(t)
			local ab = g - 0.55 * sin(2 * math.pi * g) / (2 * math.pi) -- beim Aufsetzen langsam, dazwischen schwingt der Koerper durch
			gang.g, gang.weg, gang.staerke = g, ab / 2 * gang.schritt, ease(g, 0, 0.5) * (1 - ease(g, SCHRITTE - 0.65, SCHRITTE))
			approach = ab / SCHRITTE
			for i, z in TRITT do mal("tritt" .. i, t, z, function() fussstaub:Emit(math.ceil((5 + 7 * ctx.schwer) * q)) end) end
		else approach = ease(t, LOS - 0.2, STEHT + 0.05) end
		result.gang, result.gleitet = if t < HELD then gang else nil, gang == nil and t < HELD
		result.approach, result.schritte, result.open = approach, 0, t >= AUF
		result.farbig = t >= HELD
		result.umriss, result.rand, result.fuellung = if t >= HELD then farbe else Color3.fromRGB(255, 190, 80), if t < HELD then 0.55 else 0.45, if t < HELD then 0.12 else 0
		result.augen, result.lit = Color3.fromRGB(255, 252, 235), if t < HELD then ease(t, NAH + 0.2, NAH + 0.3) else ease(t, HELD + 0.3, HELD + 0.42)
		result.ducken = ease(t, WELT - 0.42, WELT - 0.22) * (1 - ease(t, WELT - 0.17, WELT - 0.05))
		result.fliegt = if t >= HELD and t < EIN then 1 else 0
		result.maul = 0.75 * ease(t, HELD + 0.35, HELD + 0.5) * (1 - ease(t, HELD + 0.95, HELD + 1.15))
		if t < HELD then 
			local z = 0.3 * Gb - pfad * (1 - approach)
			local y = 0.125 * Gh * (1 - clamp((z / Gb - 0.01) / 0.2, 0, 1)) + 0.004 * Gb
			pet = V(if gang then 0 else 0.05 * w * sin(t * 2.1), y + (if gang then 0 else hub * 0.5 + 0.05 * h * sin(t * 4.2)), Zt + z)
			fuss.CFrame = stage * C(0, y, Zt + z + 0.25 * l) + HOCH
		elseif t < WELT then pet = V(0, hub + 0.12 * s * ease(t, WELT - 0.17, WELT), 0.7 * nah * ease(t, WELT - 0.17, WELT) ^ 2)
		else
			local fall = clamp((t - SLAM) / (EIN - SLAM), 0, 1) ^ 1.7
			pet = V(0, hub + (1.45 - 0.5 * ease(t, WELT, SLAM - 0.2) + 0.12 * ease(t, SLAM - 0.2, SLAM)) * S * (1 - fall), 0)
		end
		result.pose = stage * C(pet + V(0, h * 0.5, 0)) + result.versatz
		-- Kamera
		local cam, ziel, fov
		local stoss = 0
		for i, e in saeulen do stoss += pulse(t, e.ab, 0.22) * (0.7 + 0.12 * i) end
		if t < FLUG then
			local x = ease(t, 0, 2.9)
			local hin = ease(t, 2.7, 3.1)
			local w0 = (0.2 - 0.42 * ease(t, 1.4, 2.9)) * travel
			local d = weltWeit * (1.12 - 0.14 * x - 0.2 * hin * travel)
			local auf = ease(t, STRAHL, FLUG) ^ 1.4
			cam = V(sin(w0) * d, 0.2 * S + 0.14 * S * ease(t, 1.4, 2.7) + 1.5 * S * auf * travel, cos(w0) * d)
			ziel = V(0, S * (0.92 + 0.08 * x) + 3.2 * S * auf * travel, -0.2 * S)
			fov = 58 - 4 * hin * travel + (16 * auf - 2 * min(1, stoss)) * travel
			result.shake = 0.05 * S * min(1.3, stoss) + 0.014 * S * ease(t, 2.1, 2.7) * (1 - hin) + 0.1 * S * pulse(t, STRAHL, 0.3)
		elseif t < TOR then
			cam, ziel = V(0, 0, 0), V(0, 0, -40)
			fov = 66 + 14 * ease(t, FLUG, TOR) * travel
			result.shake = 0.4
		elseif t >= NAH and t < HELD then -- Grossaufnahme: Augen gehen auf
			local x = clamp((t - NAH) / (HELD - NAH), 0, 1)
			local d = s * (1.12 - 0.26 * x * travel) * clamp(1.05 / aspect, 1, 2.2)
			cam = pet + V(0.3 * s * (1 - 0.4 * x), h * 0.42, 0.5 * l + d)
			ziel = pet + V(0, h * 0.66, 0.25 * l)
			fov = 42 + 6 * pulse(t, NAH + 0.2, 0.3) * travel
			result.shake = 0.02 * s * pulse(t, NAH + 0.2, 0.35) + 0.03 * s * ease(t, HELD - 0.25, HELD)
		elseif t < HELD then
			local x = 1 - (1 - clamp((t - TOR) / (NAH - TOR), 0, 1)) ^ 2
			local d = torWeit * (1.62 - 0.55 * x * (0.5 + 0.5 * travel) + 0.14 * feder(t, AUF, 0.5) * travel - 0.24 * ease(t, AUF + 0.4, NAH) * travel)
			cam = V(0.12 * Gb * (1 - x) * travel, Gh * (0.2 - 0.12 * x), Zt + d)
			ziel = V(0, Gh * (0.46 - 0.05 * x), Zt)
			fov = 55 - 3 * x + (9 * pulse(t, AUF, 0.5) - 3 * (pulse(t, KLOPF[1], 0.25) + pulse(t, KLOPF[2], 0.25))) * travel
			result.shake = 0.011 * Gb * pulse(t, KLOPF[1], 0.3) + 0.016 * Gb * pulse(t, KLOPF[2], 0.32) + 0.026 * Gb * pulse(t, AUF, 0.6) + 0.002 * Gb * ease(t, AUF - 0.35, AUF)
			if gang then for _, z in TRITT do result.shake += (0.002 + 0.005 * ctx.schwer) * Gb * pulse(t, z, 0.18) end end -- schwere Schritte
		elseif t < WELT then
			local x = ease(t, HELD, WELT - 0.2)
			local los = ease(t, WELT - 0.17, WELT)
			cam = V((0.16 - 0.16 * x) * s * travel, hub + h * (0.1 + 0.04 * x), nah * (1.3 - 0.2 * x * travel - 0.42 * pulse(t, HELD, 0.4) * travel))
			ziel = V(0, hub + h * (0.6 - 0.05 * x), 0)
			fov = 52 + (9 * pulse(t, HELD, 0.45) + 14 * los) * travel
			result.shake = 0.06 * s * pulse(t, HELD, 0.45) + 0.05 * s * pulse(t, HELD + 0.38, 0.55) + 0.05 * s * los
		else
			local x = ease(t, WELT, EIN)
			local d = max(weltWeit * 0.86, nah * 1.05)
			cam = V(0.12 * S * travel, 0.16 * S, d)
			ziel = V(0, pet.Y * 0.45 + h * 0.46, 0)
			fov = 56 - 3 * ease(t, WELT, SLAM) * travel + 10 * ease(t, SLAM, EIN) * travel
			result.shake = 0.008 * S * x + 0.05 * S * ease(t, SLAM, EIN)
		end
		if ruhig then result.shake = 0 end
		result.camera = stage * CFrame.lookAt(cam, ziel) + result.versatz
		result.weite, result.fov = (ziel - cam).Magnitude, fov
		-- Farbstich: Abendlicht in der Welt
		local abend = if oben then 0 else ease(t, 0.05, 0.6) * (1 - ease(t, EIN + 0.5, M.Duration - 0.1))
		result.dark, result.stich = (0.24 + 0.2 * (1 - ease(t, 1.9, 2.5)) + 0.42 * ease(t, 2.72, 2.88) * (1 - ease(t, STRAHL - 0.03, STRAHL + 0.03))) * abend + (if t >= TOR and t < AUF then 0.42 * (1 - 0.7 * pulse(t, KLOPF[1], 0.3) - 0.7 * pulse(t, KLOPF[2], 0.35)) else 0), Color3.fromRGB(255, 222, 208)
		-- Teilchen und Licht
		staub.Enabled = t < STRAHL or (t > WELT and t < EIN)
		for i, e in saeulen do mal("s" .. i, t, e.ab, function() rauch[i]:Emit(math.ceil(12 * q)) end) end
		if t >= TOR and t < NAH then luft.CFrame = stage * C(0, 0.16 * Gb, Zt + 0.04 * Gb) + HOCH end
		for i, z in KLOPF do mal("k" .. i, t, z, function() torstaub:Emit(math.ceil(7 * q)) end) end
		mal("auf", t, AUF, function() torstaub:Emit(math.ceil(26 * q)) funken:Emit(math.ceil(50 * q)) end)
		if t >= HELD then luft.CFrame = if t < WELT then stage * C(0, hub + h * 0.9, 0.2 * nah) + HOCH else stage * C(pet + V(0, h * 0.7, 0)) end
		luft.Size = V(2.6 * s, 0.8 * s, 0.35 * nah)
		mal("held", t, HELD + 0.03, function() federn:Emit(math.ceil(30 * q)) funken:Emit(math.ceil(50 * q)) end)
		mal("ein", t, EIN, function()
			for i = 1, 6 do rauch[i]:Emit(math.ceil(18 * q)) end
			federn:Emit(math.ceil(16 * q))
			funken:Emit(math.ceil(70 * q))
		end)
		licht.Brightness = if oben then 0 else ease(t, 0.2, 0.8) * (if t < EIN then 1.4 else 0) + 3 * ease(t, 1.85, 2.65) * (1 - ease(t, 2.72, 2.88)) + 1.2 * ease(t, WELT, WELT + 0.45) * (1 - ease(t, EIN, EIN + 0.3))
		for _, d in DONNER do result.flash = max(result.flash, 0.32 * pulse(t, d[1], 0.22)) end
		if ruhig then result.flash = 0 end
		if t >= M.Duration then self:destroy() end
		return result
	end

	-- nach der Kamera: alles ausrichten
	function self:bild(cf, fov, seiten)
		if dead then return end
		local t = jetzt
		local welt1, flug, himmelAn, held, welt2 = t < FLUG, t >= FLUG and t < TOR, t >= TOR and t < HELD, t >= HELD and t < WELT, t >= WELT
		local wo = stage + result.versatz
		Tl.vorladen = if t < HELD then cf else nil
		local welt = welt1 or welt2
		local nachher = t - EIN
		local rauf, zu = cf.UpVector, cf.Rotation
		local function an(b) return if b then 1 else 0 end

		-- Himmel
		Tl.himmel(himmelWelt, cf, fov, seiten, weltWeit + 6.5 * S, 0.54, an(welt) * ease(t, 0.05, 0.5) * (1 - ease(t, EIN + 0.35, EIN + 1.2)))
		Tl.himmel(himmel, cf, fov, seiten, if himmelAn then torWeit * 1.8 + Gb * 1.3 else 14 * s + nah, 0.54, an(not welt))
		-- Gewitter: der Himmel ist erst dunkel, Licht kommt mit den Zeichen und mit dem Tor
		local sturm = if welt1 then stufig(1 - ease(t, 1.9, 2.5) + ease(t, 2.72, 2.88)) else 0
		farb(himmelWelt, WEISS:Lerp(Color3.fromRGB(118, 96, 140), sturm))
		local hell = if himmelAn then stufig(0.3 * pulse(t, KLOPF[1], 0.3) + 0.4 * pulse(t, KLOPF[2], 0.35) + ease(t, AUF, AUF + 0.2)) else 1
		farb(himmel, Color3.fromRGB(132, 108, 158):Lerp(WEISS, min(1, hell)))
		for _, o in donner do o.an = nil end
		for _, d in DONNER do
			local a = pulse(t, d[1], 0.34)
			if t >= d[1] and a > 0 then
				local o, x = donner[d[2]], d[3]
				if not (ruhig or wenig) and sin((t - d[1]) * 75) < -0.3 then a *= 0.35 end
				local breit = if d[2] == 1 then 1 else -1
				if welt then
					local p = if x == 0 then V(0, 0, -0.5 * l - 0.3 * S) else saeulen[x].fuss - V(0, 0, 0.5 * S)
					zeig(o, wo * C(p + V(0, 3.4 * S, 0)), 3.2 * S * breit, 7 * S, a)
				elseif himmelAn then zeig(o, wo * C(x * 0.5 * Gb * max(0.7, schmal), 0.52 * Gb, Zt - 0.42 * Gb), 0.6 * Gb * breit, 1.15 * Gb, a)
				else zeig(o, wo * C(x * 1.5 * s * max(0.6, schmal), hub + 1.6 * s, -0.5 * l - 1.6 * s), 2.2 * s * breit, 4.6 * s, a) end
				o.an = true
			end
		end
		for _, o in donner do if not o.an then zeig(o, wo, 1, 1, 0) end end
		-- Flug durch die Wolken: zwei Bilder wachsen endlos ineinander
		for i, o in tunnel do
			local u = ((t - FLUG) * 1.9 + i / 2) % 1
			local g = 1.5 * max(1, seiten) * (0.55 + 2.6 * u * u)
			schirm(o, cf, fov, seiten, 30 - 6 * u, g / seiten, g, an(flug) * ease(u, 0, 0.3) * (1 - ease(u, 0.8, 1)), 0, 0, i * 2 + (t - FLUG) * 0.8 * travel)
		end

		-- Saeulen
		for i, e in saeulen do
			local lit = if welt1 then ease(t, e.an, e.an + 0.07) * (1 - 0.75 * ease(t, 2.75, 2.9)) else 1
			e.zeichen.Color = DUNKEL:Lerp(Color3.fromRGB(255, 205, 70), lit)
			e.zeichen.Material = if lit > 0.3 then Enum.Material.Neon else Enum.Material.SmoothPlastic
			if welt1 then
				local x = (t - e.ab) / 0.2
				local y = if x <= 0 then -1.06 elseif x < 1 then -1.06 * (1 - x) ^ 2.2 else 0.012 * math.exp(-(x - 1) * 1.5) * sin(x * 14)
				stelle(e, if x > -0.4 then wo * C(0, y * 10 * e.k, 0) * e.cf else nil)
			elseif welt2 and nachher < 0 then
				local zittern = 0.006 * S * ease(t, WELT + 0.2, EIN) * sin(t * 70 + i)
				stelle(e, wo * C(zittern, 0, 0) * e.cf)
			elseif himmelAn then -- Reihe auf dem Weg zum Tor
				local seite, n = if i % 2 == 1 then -1 else 1, 2 - (i - 1) // 2 -- 2 = vorn
				local kk = 0.3 * Gb / (10 * e.k)
				local p = V(seite * (0.4 + 0.035 * n) * Gb * max(0.75, schmal), -0.05 * Gb, Zt + (0.16 + 0.27 * n) * Gb)
				if e.kk ~= kk then e.kk = kk for _, tt in e.teile do tt.z0, tt.o0 = tt.z0 or tt.p.Size, tt.o0 or tt.off tt.p.Size, tt.off = tt.z0 * kk, C(tt.o0.Position * kk) * tt.o0.Rotation end end
				stelle(e, wo * CFrame.lookAt(p, V(p.X * 0.3, p.Y, Zt + 2 * Gb)))
			else stelle(e, nil) end
			if e.kk and not himmelAn then e.kk = nil for _, tt in e.teile do tt.p.Size, tt.off = tt.z0, tt.o0 end end
			-- Zeichen fliegen beim Einschlag davon
			if nachher >= 0 and nachher < 0.9 then
				local a = (e.fuss * V(1, 0, 1)).Unit
				e.zeichen.CFrame = wo * C(e.fuss + V(0, 6.2 * e.k + (1.4 * nachher - 2.6 * nachher ^ 2) * S, 0) + a * 2 * S * nachher + V(0, 0, 0.8 * S * nachher)) * A(nachher * 5, i, nachher * 4)
				e.zeichen.Transparency = ease(nachher, 0.5, 0.9)
			end
			-- Lichtstrom
			local st = stroeme[i]
			local al = if welt1 then ease(t, e.an + 0.03, e.an + 0.18) * (1 - ease(t, 2.68, 2.82)) else 0
			st.m.Enabled = al > 0.01
			if al > 0.01 then
				local g = 0.27 * S * (0.8 + 0.2 * sin(t * 17 + i))
				st.m.Width0, st.m.Width1 = g * 0.7, g
				if math.abs(al - st.s) > 0.02 then st.s = al st.m.Transparency = NumberSequence.new(1 - al) end
			end
		end
		blasenPunkt.CFrame = if welt1 then C((stage * C(blase)).Position) else C(result.pose.Position)
		-- Brocken
		for i, b in brocken do
			local lauf = if t >= EIN then b.b elseif welt1 then b.a elseif himmelAn then b.c else nil
			local x = if lauf then t - lauf[1] else -1
			if lauf and x >= 0 and x < 1.3 then
				local p = if himmelAn then V(0, 0.06 * Gb, Zt) + (lauf[2] + lauf[3] * x - V(0, 1.6 * x * x, 0)) * 0.24 * Gb else lauf[2] + lauf[3] * x - V(0, (if t >= EIN then 2.6 else 4.5) * S * x * x, 0)
				local boden = b.z.Y * 0.5
				if p.Y < boden and not himmelAn then p = V(p.X, boden, p.Z) end
				local g = if t >= EIN then b.gross elseif himmelAn then 0.62 else 1
				if b.g ~= g then b.g = g b.p.Size = b.z * g end
				b.p.CFrame = wo * C(p) * A(b.dreh.X * x, b.dreh.Y * x, b.dreh.Z * x)
				b.p.Transparency = ease(x, 0.95, 1.3)
			elseif b.p.CFrame ~= WEG then b.p.CFrame = WEG end
		end

		-- Welt: Risse, Zeichenkreis, goldene Blase, Strahl
		local boden = stage * C(0, 0.12, 0)
		local rissAn = if welt1 then ease(t, 0.25, 1.3) else 1 - ease(t, EIN + 0.7, EIN + 1.35)
		zeig(risse, boden * FLACH, 5 * S * (0.4 + 0.6 * rissAn), 5 * S * (0.4 + 0.6 * rissAn), an(welt) * rissAn * (0.8 + 0.2 * sin(t * 9)) * (if welt1 then 1 - 0.8 * ease(t, 2.72, 2.87) else 1))
		local kr = if welt1 then ease(t, 1.95, 2.45) else 1 - ease(t, EIN + 0.1, EIN + 0.45)
		local kg = if welt1 then 1.9 * S else 2.3 * S * (1 + 2.2 * ease(t, EIN, EIN + 0.45))
		zeig(kreis, boden * C(0, 0.06, 0) * FLACH * A(0, 0, t * 0.7), kg, kg, an(welt) * kr * (if welt1 then 1 - ease(t, 2.75, 2.9) else ease(t, WELT, WELT + 0.3)))
		local bp = (stage * C(blase)).Position
		local bg = D0 * result.blasenGr
		zeig(goldblase, C(bp) * zu * C(0, 0, 0.56 * bg), bg * 1.03, bg * 1.03, an(welt1 and t < STRAHL) * ease(t, 1.9, 2.45) * 0.95)
		zeig(schein, C(bp) * zu * C(0, 0, -0.3 * D0), bg * 2.6, bg * 2.6, an(welt1) * (0.45 * ease(t, 1.9, 2.65) * (1 - ease(t, 2.72, 2.88)) + 0.7 * pulse(t, 2.9, 0.18) * an(t < 3.12) + 0.9 * pulse(t, 3.12, 0.17) + pulse(t, STRAHL, 0.3)))
		-- Strahl nach oben / Lichtsaeule herab
		local achse = V(cf.Position.X - stage.X, 0, cf.Position.Z - stage.Z).Unit
		local function senk(p) return CFrame.lookAlong(p, -achse) end
		local auf = ease(t, STRAHL, STRAHL + 0.08)
		if welt1 then
			zeig(saeule, senk(bp + V(0, 6 * S, 0)), 1.1 * S * auf, 13 * S, an(t >= STRAHL) * auf)
			zeig(saeule2, senk(bp), 1, 1, 0)
		else
			local da = an(welt2) * (1 - ease(t, EIN + 0.15, EIN + 0.75))
			local breit = max(w * 1.5, 1.3 * s) * (1 + 0.5 * pulse(t, EIN, 0.4))
			zeig(saeule, senk((stage * C(0, 3.4 * S, -0.75 * l - 0.2 * S)).Position), breit * 1.9, 8 * S, da * 0.65)
			zeig(saeule2, senk((stage * C(0, 3.4 * S, 0.6 * l + 0.15 * S)).Position), breit * 1.3 * (1 + 0.05 * sin(t * 13)), 8 * S, da * 0.2 * (1 - ease(t, EIN, EIN + 0.1)))
		end
		local kom = an(welt2) * ease(t, SLAM - 0.03, SLAM + 0.05) * (1 - ease(t, EIN, EIN + 0.2)) -- Schweif beim Sturz
		zeig(komet, senk(result.pose.Position + V(0, 1.7 * s, 0) - achse * (0.5 * l + 0.1 * s)), 2 * s, 4.4 * s, kom * 0.9)
		-- Druckwelle
		local wx = clamp(nachher / 0.6, 0, 1)
		zeig(welle, boden * C(0, 0.12, 0) * FLACH, 10 * S * (1 - (1 - wx) ^ 3), 10 * S * (1 - (1 - wx) ^ 3), if nachher >= 0 then (1 - wx) else 0)

		-- Himmelstor
		local offen = feder(t, AUF, 0.75)
		for i, z in KLOPF do offen += (0.05 + 0.03 * i) * ease(t, z - 0.02, z + 0.03) * pulse(t, z + 0.03, 0.16) end
		local th = an(himmelAn)
		local mitteT = V(0, Gh * 0.5 - 0.02 * Gb, Zt)
		local torfarbe = Color3.fromRGB(128, 98, 138):Lerp(Color3.fromRGB(250, 218, 190), min(1, hell))
		farb(tor, torfarbe) farb(tuer[1], torfarbe) farb(tuer[2], torfarbe)
		zeig(tor, wo * C(mitteT), Gb, Gh, th)
		if himmelAn then
			local x = min(1, hell)
			for _, e in treppe do
				e.p.CFrame = wo * e.cf
				if e.x ~= x then e.x = x e.p.Color = e.farbe:Lerp(Color3.fromRGB(92, 60, 78), 0.75 * (1 - x)) end
			end
		elseif treppe[1].da then for _, e in treppe do e.p.CFrame = WEG end end
		treppe[1].da = himmelAn
		for i, o in tuer do
			local seite = if i == 1 then -1 else 1
			local tb, thh = 0.1957 * Gb, 0.685 * Gh -- Fluegel im Bild gemessen
			local angel = V(seite * tb, mitteT.Y - 0.041 * Gh, Zt + 0.004 * Gb)
			zeig(o, wo * C(angel) * A(0, -seite * rad(70) * offen, 0) * C(-seite * tb / 2, 0, 0), -seite * tb, thh, th)
		end
		local spalt = clamp(offen, 0.02, 1)
		-- Licht drueckt durch die Ritze, dann steht die Sonne im Tor; das Tier wirft einen langen Schatten
		local druck = ease(t, TOR, AUF) * 0.45 + 0.6 * pulse(t, KLOPF[1], 0.3) + 0.9 * pulse(t, KLOPF[2], 0.35)
		zeig(ritze, wo * C(0, mitteT.Y - 0.04 * Gh, Zt + 0.02 * Gb), (0.03 + 0.1 * druck) * Gb, 0.86 * Gh, an(himmelAn and t < AUF + 0.12) * min(1, druck + 0.2))
		local sg = (0.44 + 0.2 * pulse(t, AUF, 0.5) + 0.02 * sin(t * 6)) * Gb
		zeig(glutsonne, wo * C(0, 0.24 * Gb, Zt - 0.34 * Gb), sg / 0.55, sg / 0.55, an(himmelAn and t >= AUF - 0.02))
		local pz = pet and pet.Z or 0
		zeig(schatten, wo * C(0, 0.012 * Gb, pz + 0.3 * Gb) * FLACH, 1.5 * w, 0.85 * Gb, an(himmelAn and t < NAH) * 0.8 * ease(t, AUF + 0.4, AUF + 0.8))
		zeig(glut, wo * C(0, mitteT.Y - 0.02 * Gh, Zt - 0.12 * Gb), 0.62 * Gb * (0.6 + 0.6 * min(1, offen)), 0.9 * Gh, th * min(1, ease(t, AUF, AUF + 0.15) + 0.4 * druck))
		zeig(weg, wo * C(0, 0.005 * Gb, Zt + 0.55 * Gb) * FLACH, (0.08 + 0.5 * spalt) * Gb, 1.1 * Gb, th * min(1, 0.25 + druck + ease(t, AUF, AUF + 0.1)) * 0.9)
		for i, o in inseln do
			local x = if i == 1 then -0.62 else 0.66
			local g = (if i == 1 then 0.24 else 0.18) * Gb
			zeig(o, wo * C(x * Gb * max(0.6, schmal), Gh * (0.86 + 0.08 * i) + 0.01 * Gb * sin(t * 1.2 + i), Zt - (0.1 + 0.2 * i) * Gb), g * (if i == 1 then 1 else -1), g * 0.76, th)
		end
		-- Sonne, Strahlen und Zeichenringe: ueber dem Tor, spaeter hinter dem Tier
		if held then
			local x = feder(t, HELD, 0.45)
			local m = V(0, hub + h * 0.62, -0.5 * l - 0.55 * s)
			zeig(strahlen, wo * C(m - V(0, 0, 0.5 * s)) * A(0, 0, t * 0.25), 6 * s * x, 6 * s * x, 0.6)
			zeig(sonne, wo * C(m - V(0, 0, 0.25 * s)) * A(0, 0, -t * 0.3), 2.1 * s * x, 2.1 * s * x, 0.85)
			for i, o in ringe do
				local g = ({ 2.35, 3.3, 4.4 })[i] * s * feder(t, HELD + 0.05 * i, 0.5)
				zeig(o, wo * C(m + V(0, 0, 0.1 * s * i)) * A(0, 0, t * (if i % 2 == 0 then -0.5 else 0.6)), g, g, if i == 3 then 0.35 else 0.8)
			end
		else
			zeig(strahlen, wo * C(0, mitteT.Y + 0.1 * Gh, Zt - 0.3 * Gb) * A(0, 0, t * 0.2), 2 * Gb, 2 * Gb, th * min(0.9, 0.12 + 0.3 * druck + 0.8 * min(1, offen)))
			zeig(sonne, wo, 1, 1, 0)
			for i, o in ringe do
				if flug then -- Ringe rasen vorbei
					local u = ((t - FLUG) * 2.4 + i / 3) % 1
					schirm(o, cf, fov, seiten, 26 * (1 - u) + 1.6, 6 / (26 * (1 - u) + 1.6) / seiten, 6 / (26 * (1 - u) + 1.6), ease(u, 0, 0.3), 0, 0, t * 2)
				else
					local g = ({ 0.42, 0.95, 0.68 })[i] * Gb
					zeig(o, wo * C(0, Gh * ({ 0.93, 0.8, 1.1 })[i], Zt - 0.06 * Gb) * A(rad(-79), 0, 0) * A(0, 0, t * (if i == 2 then -0.35 else 0.5)), g, g, th * 0.85)
				end
			end
		end
		-- Fluegel und Krone
		local fOffen = if held then feder(t, HELD + 0.06, 0.34) elseif welt2 then 1 else 0
		local fAlpha = if held then ease(t, HELD + 0.02, HELD + 0.12) elseif welt2 then 1 - ease(t, EIN, EIN + 0.25) else 0
		local fuss = result.pose.Position - V(0, h * 0.5, 0)
		local koerper = CFrame.fromMatrix(fuss, stage.RightVector, stage.UpVector)
		for i, o in fluegel do
			local seite = if i == 1 then -1 else 1
			local fb = 1.55 * s * (0.35 + 0.65 * fOffen) * (1 + 0.6 * ease(t, EIN, EIN + 0.25))
			local schlag = 0.09 * sin(t * 5.2) * fOffen
			zeig(o, koerper * C(seite * 0.13 * w, h * 0.6, -0.12 * l - 0.06 * s) * A(0, seite * 0.3 * (1.6 - fOffen), seite * (-1.1 * (1 - fOffen) + schlag + (if welt2 then 0.35 else 0))) * C(seite * fb * 0.46, fb * 0.05, 0), -seite * fb, fb * 0.66, fAlpha)
		end
		local kAb = HELD + 0.36
		local kAlpha = if held then ease(t, kAb - 0.08, kAb) elseif welt2 then 1 - ease(t, EIN, EIN + 0.08) else 0
		local kb = 0.6 * s
		zeig(krone, koerper * C(0, h + 0.24 * kb + 0.7 * s * (1 - feder(t, kAb - 0.08, 0.3)) + 0.02 * s * sin(t * 3), 0.1 * l), kb, kb * 0.535, kAlpha)
		-- Wolken: vor dem Tor oder um die Fuesse
		for i, o in wolken do
			if himmelAn then
				local d = ({ 0.03, 0.3, 0.62, 0.95 })[i] * Gb
				local b = ({ 1.9, 1.7, 1.5, 1.3 })[i] * Gb
				local tief = if i == 4 and schmal < 1 then 2.6 else 1 -- Hochformat sieht weiter nach unten
				zeig(o, wo * C((if i % 2 == 0 then 0.12 else -0.1) * Gb + 0.03 * Gb * sin(t * 0.7 + i), -({ 0.165, 0.15, 0.15, 0.16 })[i] * Gb - 0.1 * b * (tief - 1), Zt + d), b * (if i % 2 == 0 then -1 else 1), b * 0.2 * tief, 1)
			elseif held then
				local z = ({ -0.9, -0.35, 0.3, 0.62 })[i]
				local b = ({ 7.5, 6.5, 5, 4 })[i] * s
				zeig(o, wo * C((if i % 2 == 0 then 0.5 else -0.4) * s + 0.12 * s * (t - HELD) * (if i % 2 == 0 then 1 else -1), hub - b * 0.1 + ({ 0.28, 0.12, 0.04, -0.04 })[i] * s, z * l + z * 0.5 * s), b * (if i % 2 == 0 then -1 else 1), b * 0.24, 1)
			else zeig(o, wo, 1, 1, 0) end
		end

		-- Schnitte unter Licht, Kinobalken
		local b = 0
		for _, z in { FLUG, TOR, AUF, NAH, HELD, WELT } do b = max(b, ease(t, z - 0.07, z) * pulse(t, z, if z == HELD then 0.35 elseif z == NAH then 0.14 else 0.28) * (if z == AUF then 0.7 else 1)) end
		b = max(b, an(nachher >= 0) * pulse(t, EIN, 0.25) * 0.75)
		local schlag = nachher >= 0 and nachher < 0.045 and not (wenig or ruhig) -- ein Bild lang fast schwarz, dann der Lichtblitz
		Tl.blitz(if schlag then Color3.fromRGB(24, 8, 30) else blitzfarbe, if schlag then 0.72 else b)
		Tl.balken(seiten, ease(t, 0, 0.4) * (1 - ease(t, EIN, EIN + 0.3)))
	end
	return self
end
return M
