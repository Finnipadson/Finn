-- Bubble Safari: IntroZeit (ModuleScript). Enthuellung "Eingefrorene Zeit" nach den Bildern des Users (Konzepte/cutscene-zeit):
-- 1) die Blase wabert und platzt in Hunderte Tropfen, 2) TOCK: die Zeit steht, die Welt verliert ihre Farbe, die Kamera gleitet im Bogen durch die stehenden Tropfen zum Koenigstropfen, darin gehen zwei Augen auf,
-- 3) Sprung durch die Wasserhaut in einen dunklen Ozean, das Tier schwimmt als riesiger Schatten heran, drei Ticks, es reisst das Maul auf, 4) die Zeit laeuft rueckwaerts: alle Tropfen rasen zurueck und bauen das Tier aus Wasser,
-- 5) Stille, Glanz laeuft ueber den Koerper, es zerspringt in eine Ringwelle, das echte Tier tritt heraus, Regen, Regenbogen.
-- Das Wasser ist als Anzeige gezeichnet (Weltpunkte auf den Bildschirm gerechnet): so behaelt es seine Farbe, waehrend ColorCorrection die ganze 3D-Welt grau macht (bild.grau).
-- Bilder aus UI/szene_zeit_bauen.py, Toene aus UI/szene_zeit_ton.py. Der Ozean liegt HOCH ueber der Karte. landet = true: das Tier steht bei Handover und bruellt sofort.
local RS = script.Parent
local T = require(RS:WaitForChild("SzenenTeile"))
local PLATZ, TOCK, AUGE, TAUCH, TIEF = 1.05, 1.4, 4.35, 5.05, 5.6
local TICK = { 8.3, 8.72, 9.1 }
local ZUR, FERTIG, BRUCH = 9.42, 10.95, 11.8
local GLANZ = FERTIG + 0.12
local HAND = BRUCH + 1.2
local TRITT = { BRUCH + 0.62, BRUCH + 1.12 }
local M = { Handover = HAND, Duration = HAND + 1.6, Cues = {
	{ 0.02, "wabern" }, { PLATZ, "platzen", nil, nil, true }, { TOCK, "tock", nil, nil, true }, { TOCK + 0.35, "stille" }, { TOCK + 0.55, "vorbei", 0.35 }, { TOCK + 1.35, "vorbei", 0.4, 0.85 }, { AUGE, "auge" }, { TIEF - 0.5, "eintauchen", nil, nil, true },
	{ TIEF + 0.15, "unterwasser" }, { 6.7, "herz", 0.5 }, { 7.55, "herz", 0.7 }, { TICK[1], "tick", 0.6 }, { TICK[2], "tick", 0.8, 1 }, { TICK[3], "tick", 1, 0.94 }, { TICK[3] + 0.02, "schlund" }, { ZUR, "rueckwaerts", nil, nil, true }, { GLANZ, "glanz" },
	{ BRUCH, "welle", nil, nil, true }, { BRUCH + 0.35, "regen", 0.4 } } }
M.BILD = { koenig = "rbxassetid://121694861043713", koenigtief = "rbxassetid://82143019353553", gross = "rbxassetid://74177444405956", ei = "rbxassetid://93561545048508", rund = "rbxassetid://128495498343938", lang = "rbxassetid://115040923826264",
	wackel = "rbxassetid://125218405836444", doppel = "rbxassetid://119083669358123", tropf = "rbxassetid://129541087836504", nah = "rbxassetid://106168444406465", haut1 = "rbxassetid://138142548301871", haut2 = "rbxassetid://106142971588631", krone = "rbxassetid://78518144806967",
	band = "rbxassetid://94630908882794", welle = "rbxassetid://79333714260656", ring = "rbxassetid://82542177916064", schleife = "rbxassetid://76620502355008", gischt = "rbxassetid://139193021323867", bogen = "rbxassetid://98642283144981",
	netz = "rbxassetid://123804981790013", strahlen = "rbxassetid://129840077070120", blaeschen = "rbxassetid://99393696427962", schein = "rbxassetid://78288558876684", ozean = "rbxassetid://77220914762081", wasserhaut = "rbxassetid://99103393535918", augen = "rbxassetid://110169515418226" }
local FORM = { tropf = 0.686, ei = 0.819, rund = 1, lang = 0.404, wackel = 1.167, doppel = 0.529, nah = 1, gross = 1, blaeschen = 1 } -- Breite je Hoehe
local HOCH = Vector3.new(0, 3000, 0)
local ease, pulse, feder, WEG = T.ease, T.pulse, T.feder, T.WEG
local V, C, A = Vector3.new, CFrame.new, CFrame.Angles
local sin, cos, tan, rad, deg, max, min, clamp, pi, exp = math.sin, math.cos, math.tan, math.rad, math.deg, math.max, math.min, math.clamp, math.pi, math.exp
local FLACH = A(-pi / 2, 0, 0)
local rgb = Color3.fromRGB
local WEISS, CYAN, BLAU = Color3.new(1, 1, 1), rgb(120, 226, 255), rgb(30, 120, 220)

function M.new(ctx)
	local speed = if ctx.short then 2 else 1
	local self = { Handover = M.Handover / speed, Duration = M.Duration / speed, Cues = {}, landet = true }
	local kurzTon = { wabern = 1.9, platzen = 1.4, unterwasser = 1.7, eintauchen = 1.8, schlund = 1.8, rueckwaerts = 1.95 } -- muessen vor dem Schnitt zu Ende sein
	for _, v in M.Cues do
		if not (ctx.short and v[2] == "stille") then table.insert(self.Cues, { v[1] / speed, v[2], v[3], if ctx.short then (v[4] or 1) * (kurzTon[v[2]] or 1) else v[4], v[5] }) end
	end
	for i, z in TRITT do if ctx.beinlang then table.insert(self.Cues, { z / speed, "stampf", 0.35 + 0.45 * ctx.schwer, 1.25 - 0.4 * ctx.schwer - 0.05 * i }) end end
	local h, w, l, hub = ctx.petHeight, ctx.petWidth, ctx.petLength, ctx.hub or 0
	local stage, q = ctx.stage, clamp(ctx.quality, 0.3, 1)
	local ruhig, wenig = ctx.calm, ctx.wenig
	local travel = if ruhig then 0.4 else 1
	local aspect = max(0.18, ctx.aspect)
	local eng = min(aspect, 1.78)
	local D0 = ctx.bubbleSize
	local s = max(h, w * 0.84, l * 0.65) -- Mass des Tiers
	local S = max(1.15 * D0, 6) -- Mass der stehenden Explosion
	local Tl = T.neu("Zeit", ctx.parent, M.BILD)
	local rng = Random.new(23)

	-- Nebel im Ozean aus: Roblox mischt sonst das Himmelsbild der Welt ueber alles Ferne
	local welt = game:GetService("Lighting")
	local luft, luftWerte, spiegel = welt:FindFirstChildOfClass("Atmosphere"), nil, nil
	local function nebel(an)
		if an and spiegel then welt.EnvironmentSpecularScale, spiegel = spiegel, nil elseif not an and not spiegel then spiegel, welt.EnvironmentSpecularScale = welt.EnvironmentSpecularScale, 0 end -- keine grauen Glanzflecken auf dem Schatten
		if not luft or an == (luftWerte == nil) then return end
		if an then luft.Density, luft.Haze, luftWerte = luftWerte[1], luftWerte[2], nil
		else luftWerte = { luft.Density, luft.Haze } luft.Density, luft.Haze = 0, 0 end
	end

	-- ---------- Flaechen im Raum, von hinten nach vorn ----------
	local flaechen = {}
	local function fl(...) local o = Tl.flaeche(...) table.insert(flaechen, o) return o end
	local function zeig(o, ...) o.dran = true Tl.zeig(o, ...) end
	local ozean = fl("ozean", nil, 0, 1.25)
	local lichtnetz = { fl("netz", rgb(90, 220, 255), 1, 1.2), fl("netz", rgb(90, 220, 255), 1, 1.2) }
	local strahlen = { fl("strahlen", nil, 1, 1), fl("strahlen", nil, 1, 1) }
	local hinten = fl("schein", rgb(40, 150, 255), 0.9, 1.3)
	local bogen = fl("bogen", nil, 0.5, 1.3)
	local boden, bodenring = fl("schein", CYAN, 1, 1.4), fl("ring", nil, 0.5, 1.6)
	local wellen = {}
	for i = 1, 10 do wellen[i] = fl("welle", nil, 0.25, 1.4) end
	local hellblitz = if wenig or ruhig then rgb(20, 60, 90) else rgb(226, 250, 255)

	-- ---------- Wasser als Anzeige ----------
	local bilder = {}
	local function bild(name, ordnung)
		local b = Tl.anzeige(M.BILD[name], ordnung)
		b.name = name
		table.insert(bilder, b)
		return b
	end
	local pfuetze, krone = bild("schein", 10), bild("krone", 60)
	pfuetze.l.ImageColor3 = rgb(40, 190, 255)
	local haut = { bild("haut1", 40), bild("haut2", 40) }
	local koenig, koenigtief, augen = bild("koenig", 70), bild("koenigtief", 71), bild("augen", 72)
	local ringe = { bild("ring", 150), bild("ring", 150), bild("ring", 150) }
	local wirbel = { bild("ring", 30), bild("ring", 30), bild("schleife", 95), bild("schleife", 95), bild("band", 95) }
	local gischt = {}
	for i = 1, 4 do gischt[i] = bild("gischt", 96) end
	local linse = {}
	for i = 1, 5 do linse[i] = { b = bild(if i % 2 == 0 then "tropf" else "ei", 160), x = ({ -0.4, 0.36, -0.18, 0.44, 0.14 })[i], y = rng:NextNumber(-0.42, 0.1), g = rng:NextNumber(0.05, 0.12), v = rng:NextNumber(0.1, 0.5) } end
	local wasserhaut = bild("wasserhaut", 170)
	local front = { bild("welle", 130), bild("welle", 131) } -- der Teil der Ringwelle, der auf uns zurollt
	for _, b in front do -- Seiten laufen weich aus
		local g = Instance.new("UIGradient")
		g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.16, 0), NumberSequenceKeypoint.new(0.84, 0), NumberSequenceKeypoint.new(1, 1) })
		g.Parent = b.l
	end

	-- Bahn der Kamera im Stillstand (gebraucht fuer die Tropfen dicht an der Linse)
	local kg = 1.45 * S -- Koenigstropfen
	local K = V(0, max(0.95 * S, 0.62 * kg), 0)
	local T50 = 2 * tan(rad(25))
	local dK = max(kg / (0.78 * T50), 0.72 * kg / (0.86 * T50 * eng))
	local W0 = rad(if ruhig then 26 else 74)
	local function gleiten(x) -- 0..1
		local y = x + (x * x * (3 - 2 * x) - x) * 0.75
		local wi = W0 * (1 - y)
		local d = dK * (1.32 - 0.32 * y)
		return V(sin(wi) * d, 0.42 * S + (K.Y - 0.42 * S) * y, cos(wi) * d), y
	end
	-- Tropfen: fliegen beim Platzen nach aussen, stehen, rasen zurueck und werden ein Stueck des Tiers, zerspringen
	local mitte0 = V(0, D0 * 0.5, 0)
	local arten = { "tropf", "ei", "tropf", "rund", "tropf", "wackel", "tropf", "ei", "lang", "tropf", "doppel" }
	local tropfen = {}
	local anzahl = math.floor(50 * q) + 12
	for i = 1, anzahl + 7 do
		local e
		if i > anzahl then -- grosse dicht an der Bahn der Kamera
			local k = i - anzahl
			local ort = gleiten(({ 0.08, 0.18, 0.28, 0.38, 0.48, 0.02, 0.58 })[k])
			local rein = (K - ort).Unit
			local g = ({ 0.4, 0.62, 0.42, 0.7, 0.4, 0.55, 0.36 })[k] * S
			local p = ort + rein * ({ 0.62, 1.5, 0.66, 1.7, 0.62, 1.4, 0.7 })[k] * S + V(0, ({ -0.32, 0.36, 0.3, -0.42, -0.3, 0.42, 0.3 })[k] * S, 0)
			local vor = dK - p.Z -- am Ende der Fahrt darf keiner vor dem Koenigstropfen haengen
			if vor > 0.3 then
				local frei = 0.4 * kg * vor / dK + 0.55 * g
				if math.abs(p.X) < frei then p = V(if p.X < 0 then -frei else frei, p.Y, p.Z) end
			end
			local n = ({ "nah", "gross", "ei", "nah", "gross", "nah", "ei" })[k]
			e = { b = bild(n, 100), n = n, g = g, ende = p, nah = true }
		else
			local wi, y = i * 2.39996, rng:NextNumber(-0.25, 0.95)
			local r = rng:NextNumber(0.95, 2.5) * S
			local d = V(cos(wi) * math.sqrt(1 - y * y), y, sin(wi) * math.sqrt(1 - y * y))
			local g = (0.09 + 0.3 * rng:NextNumber() ^ 2.2) * S
			local p = mitte0 + d * r * V(1, 0.8, 1)
			p = V(p.X, max(p.Y, 0.3 * S * rng:NextNumber(0.3, 1.4)), p.Z)
			if p.Z > -0.1 * S and math.abs(p.X) < 0.8 * S then p = V((if p.X < 0 then -1 else 1) * rng:NextNumber(0.85, 1.6) * S, p.Y, p.Z) end -- der Koenigstropfen bleibt frei
			local n = arten[i % #arten + 1]
			e = { b = bild(n, 100), n = n, g = if n == "rund" or n == "doppel" then g * 1.2 else g, ende = p }
		end
		e.dir = (e.ende - mitte0).Unit
		e.anfang = mitte0 + e.dir * 0.42 * D0
		-- Platz im Tier
		local wi, hy = i * 2.39996 * 3, (i * 0.618) % 1
		e.hy = hy
		e.ziel = V(cos(wi) * w * 0.34 * math.sqrt(rng:NextNumber(0.1, 1)), hy * h * 0.92, sin(wi) * l * 0.3)
		e.spin, e.dreh = rng:NextNumber(0.6, 1.5) * (if i % 2 == 0 then 1 else -1), rng:NextNumber(-25, 25)
		e.los = V(cos(wi) * rng:NextNumber(0.8, 2.4), rng:NextNumber(0.5, 1.9), sin(wi) * 1.2 + 0.6)
		tropfen[i] = e
	end
	local blasen = {}
	for i = 1, math.floor(12 * q) + 6 do blasen[i] = { b = bild("blaeschen", if i % 3 == 0 then 120 else 20), x = rng:NextNumber(-0.52, 0.52), y = rng:NextNumber(0, 1.2), v = rng:NextNumber(0.05, 0.16), g = rng:NextNumber(0.012, 0.04) * (if i % 3 == 0 then 2.1 else 1), ph = rng:NextNumber(0, 6) } end

	-- Erde und Gras, die mit hochgerissen werden und in der Luft stehen bleiben (3D, werden grau)
	local brocken = {}
	for i = 1, math.floor(12 * q) + 6 do
		local p = Tl.teil("Brocken", ({ rgb(120, 82, 58), rgb(104, 150, 52), rgb(142, 140, 150) })[i % 3 + 1])
		p.Material, p.CFrame = Enum.Material.SmoothPlastic, WEG
		local g = rng:NextNumber(0.05, 0.13) * S
		p.Size = if i % 3 == 1 then V(g * 0.35, g * 1.5, g * 0.2) else V(g, g * 0.8, g * 0.9)
		local wi = i * 2.4 + 0.7
		local r = rng:NextNumber(0.7, 1.9) * S
		brocken[i] = { p = p, ende = V(cos(wi) * r, rng:NextNumber(0.25, 1.5) * S, sin(wi) * r), dreh = V(rng:NextNumber(-5, 5), rng:NextNumber(-5, 5), rng:NextNumber(-5, 5)) }
	end

	-- ---------- Teilchen, Licht ----------
	local dach = Tl.teil("Dach", CYAN)
	local R = max(s, 6)
	dach.Size, dach.CFrame = V(5 * R, 0.2, 5 * R), stage * C(0, 3.4 * R, 0)
	local regen = Tl.teilchen(dach, { Texture = M.BILD.lang, Size = NumberSequence.new(0.06 * R), Squash = NumberSequence.new(1.6), Transparency = NumberSequence.new(0.35), LightEmission = 0.4, Lifetime = NumberRange.new(1.1, 1.3), Speed = NumberRange.new(2.6 * R, 3.1 * R), Rate = 110 * q, EmissionDirection = Enum.NormalId.Bottom, SpreadAngle = Vector2.new(2, 2), Orientation = Enum.ParticleOrientation.FacingCameraWorldUp, Rotation = NumberRange.new(0), RotSpeed = NumberRange.new(0) })
	local licht = Instance.new("PointLight")
	licht.Shadows, licht.Color, licht.Range, licht.Brightness = false, rgb(90, 200, 255), min(60, 5 * R), 0
	local lampe = Tl.teil("Lampe", CYAN)
	lampe.Size, licht.Parent = V(0.1, 0.1, 0.1), lampe

	-- ---------- Masse ----------
	local dBlase = clamp(2.5 * D0 / eng, 1.5 * D0, 3.6 * D0)
	local dTier = max(h * 0.5 / 0.84, w * 0.5 / 0.8 / eng) / tan(rad(26)) + 0.45 * l
	local gang = if ctx.beinlang then { g = 0, weg = 0, staerke = 0, schritt = min(0.5, 0.36 * s / h) } else nil
	local ruecken = if gang then gang.schritt * h else 0.3 * s
	-- Ozean: Abstand zur Vorderseite des Tiers, erst winzig, dann bildfuellend
	local T58 = 2 * tan(rad(29))
	local fern, nah = max(h, w * 0.7) / (0.2 * T58), max(0.5 * h, 0.85 * w / eng) / T58 * 0.8
	local einmal = {}
	local function mal(n, t, ab, f) if t >= ab and not einmal[n] then einmal[n] = true if t < ab + 0.3 then f() end end end
	local result, dead, jetzt = { wasser = nil }, false, 0
	local wasserbild = { x = 0, glanz = -1 }
	function self:destroy()
		nebel(true)
		if dead then return end
		dead = true
		Tl.weg()
	end

	function self:step(time)
		if dead then return result end
		local t = time * speed
		jetzt = t
		local tief = t >= TIEF and t < ZUR
		local wo = if tief then stage + HOCH else stage
		result.versatz = wo.Position - stage.Position
		result.schnitt = if t < TOCK then 0 elseif t < TIEF then 1 elseif t < ZUR then 2 else 3
		result.fest, result.flash, result.dark, result.stich = 14, 0, 0, WEISS
		nebel(not tief)
		-- ---------- Farbe der Welt ----------
		local zurueck = ease(t, ZUR + 0.15, FERTIG - 0.3)
		result.grau = if t < TOCK then 0 elseif t < TIEF then 1 elseif tief then 0 else 1 - zurueck
		-- ---------- Blase ----------
		local wabert = ease(t, 0, PLATZ)
		result.stauch = (0.05 + 0.2 * wabert) * sin(t * (15 + 12 * wabert)) * ease(t, 0, 0.2)
		result.zittern = 0.05 + 0.2 * wabert
		result.blase, result.blasenGr = (stage * C(0, D0 / 2 * (1 + result.stauch), 0)).Position, 1 + 0.1 * wabert
		result.blaseWeg, result.still = t >= PLATZ, true
		-- ---------- Tier ----------
		local da = t >= BRUCH
		local wasser = t >= ZUR and not da
		if gang then
			local g = 2 * clamp((t - BRUCH - 0.3) / (HAND - 0.06 - BRUCH - 0.3), 0, 1)
			gang.g, gang.weg, gang.staerke = g, g / 2 * gang.schritt, ease(t, BRUCH + 0.3, BRUCH + 0.42) * (1 - ease(t, HAND - 0.14, HAND))
		end
		result.gang, result.gleitet = if da then gang else nil, not da or gang == nil
		result.approach, result.schritte = 0, 0
		result.open, result.farbig = t >= TIEF, da
		result.wasser = nil
		if wasser then
			wasserbild.x, wasserbild.glanz = clamp((t - ZUR - 0.3) / (FERTIG - ZUR - 0.35), 0, 1), if t > GLANZ then (t - GLANZ) / 0.6 else -1
			result.wasser = wasserbild
		end
		result.umriss, result.fuellung = rgb(110, 225, 255), 0
		result.schattenfarbe = if tief then rgb(6, 18, 52) else nil
		result.rand = if tief then 0.95 * ease(t, TIEF + 0.1, TIEF + 0.9) elseif wasser then 0.85 * ease(t, ZUR + 0.5, FERTIG) else 0.7 * (1 - ease(t, BRUCH + 0.1, HAND))
		result.augen = rgb(225, 250, 255)
		result.lit = if tief then ease(t, TIEF + 0.5, TIEF + 1.3) elseif wasser then ease(t, FERTIG - 0.35, FERTIG - 0.1) elseif da then 1 - ease(t, HAND - 0.3, HAND) else 0
		result.ducken = if tief then 0 elseif wasser then 0.7 * ease(t, BRUCH - 0.35, BRUCH - 0.05) else 0.7 * (1 - ease(t, BRUCH + 0.05, BRUCH + 0.35)) + 0.6 * ease(t, HAND - 0.28, HAND - 0.12) * (1 - ease(t, HAND - 0.1, HAND))
		result.maul = if tief then 1 * ease(t, TICK[3], TICK[3] + 0.16) else 0.4 * ease(t, BRUCH + 0.1, BRUCH + 0.25) * (1 - ease(t, HAND - 0.35, HAND - 0.2))
		result.fliegt, result.schwimmt, result.gier = 0, nil, nil
		local pet
		if tief then
			-- schwimmt in einer weiten Kurve heran; jeder Tick reisst es ein Stueck naeher
			local x = clamp((t - TIEF) / (TICK[1] - TIEF), 0, 1)
			local nahe = 0.8 * (x ^ 0.8 * (1 - 0.25 * (1 - x)))
			for i, z in TICK do nahe += ({ 0.06, 0.06, 0 })[i] * ease(t, z, z + 0.1) end
			nahe += 0.075 * ease(t, TICK[3], ZUR) ^ 1.5
			local d = fern * (nah / fern) ^ (nahe / 0.92)
			local seite = (0.34 * sin(x * pi * 1.7 + 0.5) * (1 - x) ^ 0.7) * d * T58 * min(1.2, eng) * travel
			pet = V(seite, -0.16 * h - 0.05 * d + 0.03 * h * sin(t * 2.4), -d - 0.5 * l)
			result.schwimmt = 1 - 0.6 * ease(t, TICK[1] - 0.3, TICK[1])
			result.gier = -deg(math.atan2(cos(x * pi * 1.7 + 0.5) * 1.1, 1.3)) * (1 - ease(x, 0.45, 0.95)) * travel
			self.tier = pet
			result.pose = wo * C(pet)
		else
			pet = V(0, hub, -ruecken * (1 - (if da then ease(t, BRUCH + 0.25, HAND - 0.04) else 0)))
			result.pose = stage * C(pet + V(0, h * 0.5, 0))
			self.fuss = pet
		end
		-- ---------- Kamera ----------
		local cam, ziel, fov
		if t < TOCK then
			local x = ease(t, 0, PLATZ) ^ 1.4
			local weg = 1 - exp(-9 * max(0, t - PLATZ))
			local d = dBlase * (1.25 - 0.5 * x * travel + 0.75 * weg * travel)
			cam = V(0.28 * D0 * (1 - x) * travel, D0 * (0.34 + 0.1 * weg), d)
			ziel, fov = V(0, D0 * (0.5 + 0.25 * weg), 0), 56 - 6 * x * travel + 14 * weg * travel
			result.shake = 0.03 * D0 * wabert + 0.16 * D0 * pulse(t, PLATZ, 0.35) * (if t >= PLATZ then 1 else 0)
		elseif t < TIEF then -- nichts bewegt sich ausser uns
			local y
			cam, y = gleiten(clamp((t - TOCK) / (AUGE - 0.05 - TOCK), 0, 1))
			local rein = ease(t, TAUCH, TIEF + 0.1) ^ 1.6
			local ruck = pulse(t, AUGE, 0.6) * ease(t, AUGE - 0.03, AUGE)
			cam = cam:Lerp(K + V(0, 0, 0.1 * kg), rein) + V(0, 0, 0.06 * dK * ruck * travel)
			ziel = K + V(0, 0, -0.5 * kg * rein)
			fov = 50 + (16 * (1 - ease(t, TOCK, TOCK + 1.4)) + 3 * ruck + 24 * rein) * travel
			result.shake = 0.03 * S * ruck + 0.03 * S * rein
		elseif tief then
			local schub = ease(t, TICK[3], ZUR)
			cam = V(0.02 * nah * sin(t * 0.9), 0.02 * nah * sin(t * 1.3), 0)
			ziel, fov = V(0, 0, -10), 58 + (16 * pulse(t, TIEF, 0.7) + 10 * schub) * travel
			result.shake = 0.12 * pulse(t, TIEF, 0.6) + 0.35 * schub
			for _, z in TICK do result.shake += 0.3 * pulse(t, z, 0.22) * (if t >= z then 1 else 0) fov -= 4 * pulse(t, z, 0.2) * (if t >= z then travel else 0) end
		else
			local x = ease(t, ZUR, FERTIG)
			local wi = -rad(24) * (1 - x) * travel
			local vor = ease(t, FERTIG, BRUCH) -- schiebt sich in der Stille leise heran
			local stoss = pulse(t, BRUCH, 0.7) * (if da then 1 else 0)
			local d = dTier * (1.22 - 0.2 * x - 0.13 * vor * travel + 0.4 * stoss * travel - 0.03 * ease(t, BRUCH + 0.5, HAND)) + ruecken * 0.6
			cam = V(sin(wi) * d, hub * 0.5 + h * (0.42 - 0.2 * x - 0.06 * vor), cos(wi) * d)
			ziel, fov = V(0, hub * 0.8 + h * (0.46 + 0.03 * vor), pet.Z * 0.7), 52 + 13 * stoss * travel + 10 * (1 - ease(t, ZUR, ZUR + 0.8)) * travel
			result.shake = 0.012 * s * ease(t, ZUR, FERTIG - 0.2) * (if t < FERTIG then 1 else 0) + 0.11 * s * stoss
			if gang then for _, z in TRITT do result.shake += (0.012 + 0.03 * ctx.schwer) * s * pulse(t, z, 0.2) * (if t >= z then 1 else 0) end end
		end
		if ruhig then result.shake = 0 end
		result.camera = wo * CFrame.lookAt(cam, ziel)
		result.weite, result.fov = (ziel - cam).Magnitude, fov
		result.blauton = if tief then 1 else 0
		-- ---------- Regen, Licht ----------
		regen.Enabled = t >= BRUCH + 0.3 and t < M.Duration - 0.9
		lampe.CFrame = if tief then wo * C(self.tier + V(0, h * 0.6, 0.9 * l)) else stage * C(0, 0.8 * s, 0.7 * s)
		licht.Brightness = if t < ZUR then 0 elseif da then 4 * pulse(t, BRUCH, 1) else 2 * zurueck
		if t >= M.Duration then self:destroy() end
		return result
	end

	-- nach der Kamera: alles ausrichten
	function self:bild(cf, fov, seiten)
		if dead then return end
		local t = jetzt
		local tief = t >= TIEF and t < ZUR
		local wo = if tief then stage + HOCH else stage
		Tl.vorladen = if t < BRUCH then cf else nil
		for _, o in flaechen do o.dran = nil end
		for _, b in bilder do b.dran = nil end
		local tf = 2 * tan(rad(fov / 2))
		local gross = max(1, seiten)
		local lade = t < PLATZ -- Bilder schon einmal fast unsichtbar zeichnen
		-- Punkt der Buehne -> Bildschirm: x, y (Anteile), Groesse je Stud in Bildhoehen, Tiefe
		local function punkt(p)
			local o = cf:PointToObjectSpace(wo * p)
			local z = -o.Z
			if z < 0.25 then return nil end
			local k = 1 / (tf * z)
			return 0.5 + o.X * k / seiten, 0.5 - o.Y * k, k, z
		end
		-- Mitte x, y in Anteilen, Breite und Hoehe in Bildhoehen
		local function setz(b, x, y, breit, hoch, dreh, alpha, ordnung)
			b.dran = true
			Tl.setz(b, x, y, breit / seiten, hoch, dreh, alpha, ordnung)
		end
		local function voll(o, weit, a, alpha, zoom)
			o.dran = true
			local f = max(1, seiten / a) * (zoom or 1)
			Tl.schirm(o, cf, fov, seiten, weit, a * f / seiten, f, alpha)
		end
		local achse = V(cf.Position.X - stage.X, 0, cf.Position.Z - stage.Z).Unit
		local function senk(p) return CFrame.lookAlong(p, -achse) end

		-- ---------- Tropfen ----------
		local steht = t >= TOCK and t < TIEF
		if (t >= PLATZ and not tief) then
			local raus = min(1, (1 - exp(-8 * (t - PLATZ))) / (1 - exp(-8 * (TOCK - PLATZ))))
			local rueck, nach = t - ZUR, t - BRUCH
			for _, e in tropfen do
				local p, zug, alpha, streck = nil, nil, 1, 1
				if t < TIEF then
					p, zug = e.anfang:Lerp(e.ende, raus), e.dir
					streck = 1 + 0.9 * (1 - ease(t, TOCK - 0.14, TOCK))
				elseif nach < 0 then
					local ab, an = 0.12 + 0.3 * (e.spin % 1), 0.75 + 0.75 * e.hy
					local x = clamp((rueck - ab) / (an - ab), 0, 1)
					if x < 1 then
						local u = x ^ 1.8
						local weit = max(1.1, 0.9 * s / S)
						local ziel = self.fuss + e.ziel
						local function bahn(v)
							local wi = e.spin * 2.6 * v * (1 - v) * 2
							local r = (e.ende * weit):Lerp(ziel, v)
							local dx, dz = r.X - ziel.X * v, r.Z - ziel.Z * v
							return V(ziel.X * v + dx * cos(wi) - dz * sin(wi), r.Y + 0.5 * s * v * (1 - v), ziel.Z * v + dx * sin(wi) + dz * cos(wi))
						end
						p = bahn(u)
						if x > 0.02 then
							zug = p - bahn(min(1, u + 0.03)) -- Schweif zeigt nach hinten: Zeit laeuft verkehrt
							if zug.Magnitude < 1e-3 then zug = e.dir end
						else zug = e.dir end
						streck = 1 + 1.6 * x ^ 1.5
						alpha = 1 - ease(x, 0.93, 1)
					end
				elseif nach < 1.3 then
					local r = (1 - exp(-3.2 * nach)) / 3.2 * 3.4
					p = self.fuss + e.ziel + e.los * s * r - V(0, 1.5 * s * nach * nach, 0)
					zug = e.los - V(0, 3 * nach, 0)
					streck = 1 + 0.6 * exp(-3 * nach)
					alpha = (1 - ease(nach, 0.75, 1.25)) * ease(p.Y, -0.05 * s, 0.05 * s)
				end
				if p then
					local x, y, k, z = punkt(p)
					if x then
						local g = e.g * k * (if nach >= 0 then clamp(s / S * 0.6, 0.35, 1.4) elseif t >= ZUR then max(1, 0.6 * s / S) else 1) * (if e.nah and t >= ZUR then 0.6 else 1)
						if e.nah then alpha *= ease(z, 0.25, 0.5) end
						local viel = if t >= ZUR then 0.7 else 1.4
						if g > viel then alpha *= 1 - ease(g, viel, 1.9 * viel) end -- nie das ganze Bild zudecken
						if x > -0.7 and x < 1.7 and y > -0.9 and y < 1.9 and alpha > 0.01 then
							local dreh = 0
							if e.n ~= "gross" and e.n ~= "wackel" then
								local o = cf:VectorToObjectSpace(wo:VectorToWorldSpace(zug))
								dreh = deg(math.atan2(o.X, o.Y)) + (if e.n == "tropf" or e.n == "nah" then 0 else 180) + (if e.nah then e.dreh else 0)
							end
							setz(e.b, x, y, g * FORM[e.n] / math.sqrt(streck), g * streck, dreh, alpha, 100 - math.floor(clamp(z / dK, 0, 3) * 14))
						end
					end
				end
			end
		end
		-- ---------- Platzen, Stillstand ----------
		if t >= PLATZ and t < TIEF then
			local raus = min(1, (1 - exp(-8 * (t - PLATZ))) / (1 - exp(-8 * (TOCK - PLATZ))))
			local x, y, k = punkt(V(0, 0.02, 0))
			if x then
				local kb = 2.5 * D0 * (0.35 + 0.65 * raus) * k
				local kh = kb / 2.213 * (0.2 + 0.8 * raus)
				setz(krone, x, y - kh * 0.4, kb, kh, 0, ease(raus, 0, 0.2))
				setz(pfuetze, x, y, 4.2 * D0 * raus * k, 1.1 * D0 * raus * k, 0, 0.6 * raus)
			end
			for i, b in haut do
				local seite = cf.RightVector * (if i == 1 then -1 else 1) * (0.35 + 0.85 * raus) * S
				local hx, hy, hk = punkt(stage:PointToObjectSpace(stage * V(0, 0.95 * S, 0) + seite))
				if hx then setz(b, hx, hy, (if i == 1 then 1.5 else 1.08) * S * (0.55 + 0.45 * raus) * hk, 1.49 * S * (0.55 + 0.45 * raus) * hk, 0, ease(raus, 0, 0.25)) end
			end
			-- Koenigstropfen: spiegelt erst die Welt, dann wird er tief und dunkel, zwei Augen gehen auf
			local kx, ky, kk, kz = punkt(K)
			if kx then
				local g = kg / 0.86 * kk * (0.3 + 0.7 * raus)
				local dunkel = ease(t, AUGE - 1.1, AUGE - 0.15)
				local o = 101 - math.floor(clamp(kz / dK, 0, 3) * 14)
				setz(koenig, kx, ky, g, g, 0, ease(raus, 0.1, 0.4), o)
				setz(koenigtief, kx, ky, g, g, 0, dunkel, o + 1)
				local lid = feder(t, AUGE, 0.4) * (1 - pulse(t, AUGE + 0.42, 0.13) * ease(t, AUGE + 0.36, AUGE + 0.42))
				if lid > 0.02 then setz(augen, kx, ky + 0.03 * g, 0.47 * g, 0.47 * g * 0.39 * max(0.05, lid), 0, 1, o + 2) end
			end
		end
		for _, e in brocken do
			local p
			if t >= PLATZ and t < TIEF then p = e.ende * V(1, min(1, (1 - exp(-8 * (t - PLATZ))) / (1 - exp(-8 * (TOCK - PLATZ)))), 1)
			elseif t >= ZUR and t < FERTIG then -- fallen rueckwaerts an ihren Platz zurueck
				local x = clamp((t - ZUR - 0.2) / 0.8, 0, 1)
				if x < 1 then p = e.ende * V(1, 1 - x * x, 1) end
			end
			if p then
				e.p.Transparency = 0
				local a = min(t, TOCK) - PLATZ + (if t >= ZUR then -(t - ZUR) else 0)
				e.p.CFrame = stage * C(p) * A(e.dreh.X * a + 1, e.dreh.Y * a, e.dreh.Z * a)
			elseif e.p.CFrame ~= WEG then e.p.CFrame, e.p.Transparency = WEG, 1 end
		end
		-- ---------- Wasserhaut ----------
		if t > TIEF - 0.24 and t < TIEF + 0.55 then
			local zoom = if t < TIEF then 1 + 0.3 * ease(t, TIEF - 0.24, TIEF) else 1.3 + 4.4 * clamp((t - TIEF) / 0.5, 0, 1) ^ 1.6
			local f = max(1, seiten / 1.777) * zoom
			setz(wasserhaut, 0.5, 0.5, 1.777 * f, f, (if ruhig then 0 else 10 * (t - TIEF)), ease(t, TIEF - 0.24, TIEF - 0.06) * (1 - ease(t, TIEF + 0.36, TIEF + 0.55)))
		end
		-- ---------- Ozean ----------
		if tief then
			local d = -self.tier.Z + l
			local weit = max(d * 1.3, 60) + fern
			voll(ozean, weit, 1.777, 1, 1.12)
			for i, o in lichtnetz do o.dran = true Tl.schirm(o, cf, fov, seiten, weit * 0.95, 1.3 * gross / seiten, 0.36, 0.3 + 0.1 * sin(t * 1.7 + i * 2), (i - 1.5) * 0.7 + 0.03 * sin(t * 0.8 + i), 0.44) end
			for i, o in strahlen do o.dran = true Tl.schirm(o, cf, fov, seiten, weit * 0.9, 1.5 * gross / seiten, 1.25, 0.34 + 0.12 * sin(t * 1.1 + i * 2.4), (i - 1.5) * 0.35 + 0.05 * sin(t * 0.5 + i), 0.12, 0.06 * sin(t * 0.7 + i)) end
			local tp = (wo * C(self.tier + V(0, 0.05 * h, -0.6 * l - 0.5))).Position
			local gl = max(h, w) * 2.3
			zeig(hinten, C(tp) * cf.Rotation, gl, gl, 0.55 * ease(t, TIEF + 0.1, TIEF + 0.9) + 0.15 * sin(t * 2.2) * ease(t, TIEF + 0.5, TIEF + 1))
			for _, e in blasen do
				local y = 1.08 - (e.y + (t - TIEF) * e.v * 2.2) % 1.2
				setz(e.b, 0.5 + e.x + 0.012 * sin(t * 2 + e.ph), y, e.g, e.g, 0, 0.8)
			end
			for i, z in TICK do -- jeder Tick schickt einen Ring durchs Bild
				local x = (t - z) / 0.42
				if x > 0 and x < 1 then local g = gross * (0.45 + 1.9 * (1 - (1 - x) ^ 2)) setz(ringe[i], 0.5, 0.5, g, g, i * 40, 0.75 * (1 - x)) end
			end
		end
		-- ---------- Rueckwaerts: Wirbel um das Tier ----------
		if t >= ZUR and t < BRUCH then
			local x = (t - ZUR) / (FERTIG - ZUR)
			local an = ease(x, 0.1, 0.3) * (1 - ease(x, 0.82, 1))
			local br = max(w, l * 0.7)
			for i = 1, 2 do
				local u = clamp(x * 1.25 - 0.2 * i, 0, 1)
				local px, py, k = punkt(self.fuss + V(0, h * u, 0))
				if px then setz(wirbel[i], px, py, br * (1.75 - 0.5 * u) * k, br * (0.5 - 0.14 * u) * k, 0, 0.85 * an) end
			end
			for i = 3, 4 do
				local wi = t * 7 + i * pi
				local px, py, k = punkt(self.fuss + V(0, h * 0.52, 0))
				if px then setz(wirbel[i], px + cos(wi) * br * 0.62 * k / seiten, py, h * 0.27 * k * (0.35 + 0.65 * math.abs(sin(wi))), h * 1.15 * k, 8 * sin(wi), 0.8 * an, if sin(wi) > 0 then 95 else 28) end
			end
			local px, py, k = punkt(self.fuss)
			if px then setz(pfuetze, px, py, 2.6 * br * k, 0.7 * br * k, 0, 0.7 * ease(x, 0, 0.4)) end
		end
		-- ---------- Ringwelle ----------
		local nach = t - BRUCH
		if nach >= 0 then
			local x = clamp(nach / 1.15, 0, 1)
			local r = s * (0.45 + 4.6 * (1 - (1 - x) ^ 1.9))
			local hoch = s * (0.45 + 0.65 * ease(x, 0, 0.3)) * (1 - 0.45 * ease(x, 0.5, 1))
			local kd = (cf.Position - stage.Position).Magnitude
			for i, o in wellen do
				local wi = (i - 0.5) * 2 * pi / #wellen
				local n = V(cos(wi), 0, sin(wi))
				local vorn = max(0, sin(wi))
				local a = ease(nach, 0, 0.06) * (1 - ease(x, 0.6, 1)) * (1 - vorn * ease(r / kd, 0.1, 0.3)) -- vor der Linse laeuft sie weich aus
				zeig(o, stage * CFrame.lookAlong(n * r + V(0, hoch * 0.44, 0), -n), 2 * r * tan(pi / #wellen) * 1.03 * (if i % 2 == 0 then -1 else 1), hoch, a)
			end
			for i, b in front do
				local u = clamp((nach - 0.07 * (i - 1)) / 0.95, 0, 1)
				local z = self.fuss.Z + s * 0.5 + (kd - s * 0.5) * u ^ 1.5 * 0.96
				local px, py, k = punkt(V((i - 1.5) * 0.5 * s, 0, z))
				if px and u > 0 and u < 1 then
					local g = s * (0.3 + 0.42 * ease(u, 0, 0.5)) * k
					local br = 4 * g * max(1, min(1.5, 1.5 * seiten / (4 * g)))
					setz(b, px, py - g * 0.4, br, g, 0, 0.95 * ease(u, 0, 0.06) * (1 - ease(u, 0.72, 0.98)))
				end
			end
			local rg = 2.5 * r
			zeig(bodenring, stage * C(0, 0.25, 0) * FLACH, rg, rg, 0.9 * (1 - ease(x, 0.55, 1)))
			zeig(boden, stage * C(0, 0.2, 0) * FLACH, 3.2 * s, 3.2 * s, 0.3 * (1 - ease(nach, 0.3, 1.8)))
			for i, b in gischt do
				local u = nach / (0.55 + 0.1 * i)
				local seite = if i % 2 == 0 then 1 else -1
				local px, py, k = punkt(self.fuss + V(seite * (0.35 + 0.9 * min(1, u)) * s * (if i > 2 then 0.7 else 1), 0.25 * h + 0.3 * h * u, 0))
				if px and u < 1 then local g = s * (0.7 + 1.1 * u) * k setz(b, px, py, g, g, i * 80 + 30 * u, 0.75 * (1 - ease(u, 0.15, 1))) end
			end
			for _, e in linse do -- Tropfen laufen an der Linse herunter
				local u = nach - 0.28
				if u > 0 and u < 1.5 then setz(e.b, 0.5 + e.x, 0.5 + e.y + e.v * u * u, e.g * 0.75, e.g * (1 + 0.5 * u), if e.b.name == "tropf" then 180 else 0, 0.75 * ease(u, 0, 0.08) * (1 - ease(u, 0.8, 1.5))) end
			end
			zeig(bogen, senk((stage * C(0, 0.85 * s, -1.6 * s)).Position), 5.2 * s, 2.8 * s, 0.85 * ease(nach, 0.4, 1.1) * (1 - ease(t, HAND + 0.5, M.Duration - 0.1)))
		end

		for _, o in flaechen do if not o.dran then Tl.zeig(o, WEG, 1, 1, 0) end end
		for i, b in bilder do if not b.dran then Tl.setz(b, (i % 10 + 0.5) / 10, 0.5, 0.05, 0.05, 0, if lade then 0.015 else 0) end end
		-- ---------- Licht der Schnitte, Kinobalken ----------
		local function schlag(z, halt, weg) return ease(t, z - 0.03, z) * (1 - ease(t, z + halt, z + halt + weg)) end
		local b = max(0.45 * schlag(PLATZ, 0.02, 0.18), 0.95 * schlag(TOCK, 0.03, 0.22), 0.9 * schlag(ZUR, 0.03, 0.28), schlag(BRUCH, 0.05, 0.3))
		local farbe = hellblitz
		local dunkel = 0.96 * schlag(TIEF, 0.03, 0.16) -- ins Wasser: kein Blitz, kurz tiefblau
		if dunkel > b then farbe, b = rgb(2, 14, 42), dunkel end
		Tl.blitz(farbe, b, if dunkel > 0 then 165 else nil)
		Tl.balken(seiten, ease(t, 0, 0.4) * (1 - ease(t, HAND, HAND + 0.4)))
	end
	return self
end
return M
