-- Bubble Safari: IntroKueken (ModuleScript). Enthuellung "Die falsche Enthuellung" nach den Bildern des Users (Konzepte/cutscene-kueken):
-- 1) die Blase macht "plopp", ein winziges Kueken faellt heraus und feiert sich mit Scheinwerfern, Schild und Konfetti, 2) peinliche Pause, eine Grille, die Lampen gehen aus,
-- 3) hinter ihm steht ein Berg auf, Schnitt hinter das Kueken: drei Blitze zeigen das Tier, die Augen gehen an, 4) das Kueken schaut hoch, Panik (drei Fassungen, ausgelost), das Tier springt senkrecht aus dem Bild,
-- 5) Stille von oben, der Schatten waechst, das Kueken spannt einen Schirm auf, Blick in den Himmel, 6) Einschlag des echten Tiers, das Kueken klatscht an die Scheibe und rutscht herunter.
-- Bilder aus UI/szene_kueken_bauen.py, Teile aus Blender/_Skripte/szene_kueken.py (ReplicatedStorage.SzenenModelle.Kueken), Toene aus UI/szene_kueken_ton.py. Alles spielt auf der echten Karte am Landeplatz.
-- landet = true: das Tier steht bei Handover und bruellt sofort.
local RS = script.Parent
local T = require(RS:WaitForChild("SzenenTeile"))
local PLOPP, PO, HOPP, TADA, PAUSE, AUS1, AUS2, STEHT = 1.15, 1.45, 2.2, 2.5, 3.95, 4.7, 5.3, 5.45
local BLITZ = 7.35
local ZUCK = { BLITZ + 0.06, BLITZ + 0.62, BLITZ + 1.16 }
local NAH, PANIK, SPRUNG, OBEN, SCHIRM, UNTEN, EIN = 9.15, 10.25, 11.25, 11.85, 12.3, 12.95, 13.6
local KLATSCH, HAND = EIN + 0.5, EIN + 1
local RUTSCH = KLATSCH + 0.3
local M = { Handover = HAND, Duration = HAND + 1.7, Cues = {
	{ 0.05, "wackeln" }, { PLOPP, "plopp", nil, nil, true }, { PO - 0.03, "plumps" }, { TADA - 0.05, "tadaa", nil, nil, true }, { PAUSE + 0.05, "grille" }, { AUS1, "klack" }, { AUS2, "klack", nil, 0.85 }, { STEHT, "berg", nil, nil, true },
	{ ZUCK[1], "donner", 0.6, 1.15 }, { ZUCK[2], "donner", 0.75, 1 }, { ZUCK[3], "donner", 1, 0.85, true }, { ZUCK[3] + 0.08, "knurr", nil, nil, true }, { NAH, "schluck" }, { PANIK, "panik" }, { SPRUNG, "sprung", nil, nil, true }, { SCHIRM, "schirm" }, { EIN - 1.9, "pfeifen" },
	{ EIN, "einschlag", nil, nil, true }, { KLATSCH, "patsch", nil, nil, true }, { RUTSCH, "quietsch" } } }
M.BILD = { blitz1 = "rbxassetid://94290743609952", blitz2 = "rbxassetid://94587522948004", blitzquer = "rbxassetid://112461277335860", nebel = "rbxassetid://123956537166760", wolke = "rbxassetid://108900994753550", risse = "rbxassetid://81965864629103", druckring = "rbxassetid://73982868942300",
	tempo = "rbxassetid://83049739381596", staubwand = "rbxassetid://71998672192882", staub = "rbxassetid://86308287813567", saeule = "rbxassetid://115606909583241", kegel = "rbxassetid://139079169301942", feder = "rbxassetid://75267768470964", tropfen = "rbxassetid://118587707503099",
	spirale = "rbxassetid://85410316402079", sturm = "rbxassetid://103403949975708", schein = "rbxassetid://80808897877359", schatten = "rbxassetid://106875547102747", spiegel = "rbxassetid://105407164501535", stern = "rbxassetid://94609277343986", schmier = "rbxassetid://137751431579189" }
local ease, pulse, feder, WEG = T.ease, T.pulse, T.feder, T.WEG
local V, C, A = Vector3.new, CFrame.new, CFrame.Angles
local sin, cos, tan, rad, max, min, clamp, pi, exp, abs = math.sin, math.cos, math.tan, math.rad, math.max, math.min, math.clamp, math.pi, math.exp, math.abs
local FLACH = A(-pi / 2, 0, 0)
local rgb = Color3.fromRGB
local WEISS, GELB, HELLGELB, ORANGE, FUSS = Color3.new(1, 1, 1), rgb(255, 200, 16), rgb(255, 212, 44), rgb(255, 122, 20), rgb(240, 98, 10)
local NACHT, LILA, VIOLETT, ROT, HOLZ = rgb(178, 162, 255), rgb(200, 150, 255), rgb(150, 90, 255), rgb(226, 24, 36), rgb(206, 132, 62)
local LEER = {}

function M.new(ctx)
	local speed = if ctx.short then 2 else 1
	local self = { Handover = M.Handover / speed, Duration = M.Duration / speed, Cues = {}, landet = true }
	local kurzTon = { wackeln = 2, tadaa = 1.5, grille = 2, berg = 1.95, knurr = 1.5, schluck = 1.9, panik = 1.9, pfeifen = 2, quietsch = 1.6 } -- muessen vor dem Schnitt zu Ende sein
	for _, v in M.Cues do table.insert(self.Cues, { v[1] / speed, v[2], v[3], if ctx.short then (v[4] or 1) * (kurzTon[v[2]] or 1) else v[4], v[5] }) end
	local h, w, l, hub = ctx.petHeight, ctx.petWidth, ctx.petLength, ctx.hub or 0
	local stage, q = ctx.stage, clamp(ctx.quality, 0.3, 1)
	local ruhig, wenig = ctx.calm, ctx.wenig
	local travel = if ruhig then 0.4 else 1
	local eng = min(max(0.18, ctx.aspect), 1.78)
	local D0 = ctx.bubbleSize
	local s = max(h, w * 0.84, l * 0.65) -- Mass des Tiers
	local k = clamp(0.13 * s, 1.5, 2.6) -- Hoehe des Kuekens
	local u = k / 1.65 -- Breite seines Koerpers, Mass aller kleinen Sachen
	local pv = 0.5 * l + 2.8 * k + 0.1 * s -- so weit hinter dem Kueken steht das Tier
	local Tl = T.neu("Kueken", ctx.parent, M.BILD)
	local rng = Random.new()
	local fassung = rng:NextInteger(1, 3) -- 1 rennt auf der Stelle, 2 weisse Fahne, 3 faellt stocksteif um
	local flaechen = {}
	local function fl(...) local o = Tl.flaeche(...) table.insert(flaechen, o) return o end
	local function zeig(o, ...) o.dran = true Tl.zeig(o, ...) end

	-- ---------- Teile ----------
	local vorlage = RS:WaitForChild("SzenenModelle"):WaitForChild("Kueken")
	local function mesh(name, farbe)
		local p = vorlage[name]:Clone()
		p.Color, p.CFrame, p.Parent = farbe, WEG, Tl.ordner
		return { p = p, z = p.Size }
	end
	local function klotz(farbe, z, stoff)
		local p = Tl.teil("Klotz", farbe)
		p.Material, p.Transparency, p.CFrame, p.Size = stoff or Enum.Material.SmoothPlastic, 0, WEG, z
		return { p = p, z = z }
	end
	local function setz(e, cf, g) -- g = Mass (Zahl oder Vector3)
		local z = e.z * g
		if e.gr ~= z then e.gr = z e.p.Size = z end
		e.p.CFrame = cf
	end
	local function parken(e) if e.p.CFrame ~= WEG then e.p.CFrame = WEG end end
	local SCHWARZ = rgb(18, 16, 20)
	local ku = { koerper = mesh("Koerper", GELB), schwanz = mesh("Schwanz", HELLGELB), schopfM = mesh("SchopfM", HELLGELB), so = mesh("SchnabelO", ORANGE), su = mesh("SchnabelU", ORANGE), mund = klotz(rgb(176, 16, 22), V(0.21, 1, 0.12)) }
	for i, n in { "L", "R" } do
		ku["fluegel" .. n], ku["bein" .. n], ku["fuss" .. n], ku["schopf" .. n] = mesh("Fluegel", HELLGELB), mesh("Bein", FUSS), mesh("Fuss", ORANGE), mesh("SchopfS", HELLGELB)
		ku["auge" .. n], ku["lid" .. n], ku["zu" .. n], ku["strich" .. n] = mesh("Auge", WEISS), mesh("Lid", HELLGELB), mesh("LidZu", HELLGELB), klotz(SCHWARZ, V(0.3, 0.045, 0.03))
		ku["pupille" .. n], ku["glanz" .. n] = klotz(SCHWARZ, V(0.195, 0.27, 0.03)), klotz(WEISS, V(0.07, 0.07, 0.02), Enum.Material.Neon)
	end
	-- Kueken: Fuesse bei cf, Gesicht nach +Z, g = Mass, Q = Verformung. p: nick kipp gier, fl fr (Fluegel hoch), auf (Schnabel), zu (Lider), px py pg (Pupillen), beinL beinR, sitz, schopf, brau, agL agR
	local mitteKopf
	local function kueken(cf, g, Q, p)
		cf = cf * A(0, p.gier or 0, 0) * A(p.nick or 0, 0, 0) * A(0, 0, p.kipp or 0)
		local sitz = p.sitz or 0
		local Qg = Q * g
		local function an(e, ort, dreh, f) setz(e, cf * C(ort * Qg) * (dreh or CFrame.identity), Qg * (f or 1)) end
		local yb = 0.775 - 0.25 * sitz
		local d = V(0, yb - 0.775, 0)
		an(ku.koerper, V(0, yb, 0))
		an(ku.schwanz, V(0, 0.5, -0.55) + d, A(0.2 * sin((p.wedel or 0)), 0, 0))
		local auf, sc = p.auf or 0, p.schopf or 0
		an(ku.so, V(0, 0.79 + 0.025 * auf, 0.57) + d, A(-0.25 * auf, 0, 0))
		an(ku.su, V(0, 0.68 - 0.17 * auf, 0.555) + d, A(0.2 * auf, 0, 0))
		if auf > 0.06 then an(ku.mund, V(0, 0.735 - 0.07 * auf, 0.47) + d, nil, V(1, 0.17 * auf + 0.05, 1)) else parken(ku.mund) end
		local top = V(0, 1.27, 0) + d
		setz(ku.schopfM, cf * C(top * Qg) * A(sc, 0, 0) * C(0, 0.18 * Qg.Y, 0), Qg)
		for i, n in { "L", "R" } do
			local x = if i == 1 then -1 else 1
			setz(ku["schopf" .. n], cf * C((top + V(x * 0.1, -0.02, 0)) * Qg) * A(sc * 0.8, 0, -x * 0.56) * C(0, 0.15 * Qg.Y, 0), Qg)
			local heb = if i == 1 then p.fl or 0 else p.fr or 0
			local lang = 1 + 0.55 * clamp(abs(heb) / 0.8, 0, 1)
			setz(ku["fluegel" .. n], cf * C((V(x * 0.49, 0.64, 0) + d) * Qg) * A(0, 0, x * heb) * C(x * 0.115 * lang * Qg.X, 0, 0), Qg * V(lang, 1, 1))
			local b = if i == 1 then p.beinL or 0 else p.beinR or 0
			b -= 1.35 * sitz
			local huefte = cf * C((V(x * 0.235, 0.27 - 0.13 * sitz, 0.3 * sitz)) * Qg) * A(b, x * 0.3 * sitz, 0)
			setz(ku["bein" .. n], huefte * C(0, -0.1 * Qg.Y, 0), Qg)
			setz(ku["fuss" .. n], huefte * C(0, -0.21 * Qg.Y, 0.075 * Qg.Z), Qg)
			-- Auge
			local ag = if i == 1 then p.agL or 1 else p.agR or 1
			local mx, my = x * (0.2 + 0.045 * ag), 0.95 + d.Y
			local zu, brau = p.zu or 0, p.brau or 0
			an(ku["auge" .. n], V(mx, my, 0.485), nil, ag)
			local pg = p.pg or 1
			local px, py = mx + (p.px or 0) * 0.08 * ag - x * 0.035 * ag * (1 - abs(p.px or 0)), my + (p.py or 0) * (0.17 - 0.12 * pg) * ag + 0.015
			if zu < 0.85 then
				an(ku["pupille" .. n], V(px, py, 0.518), nil, V(ag * pg, ag * pg, 1))
				an(ku["glanz" .. n], V(px + 0.035 * ag * pg, py + 0.06 * ag * pg, 0.53), nil, V(ag * (0.4 + 0.6 * pg), ag * (0.4 + 0.6 * pg), 1))
			else parken(ku["pupille" .. n]) parken(ku["glanz" .. n]) end
			an(ku["lid" .. n], V(mx, my + 0.2 * ag, 0.5), A(0, 0, -x * brau), V(ag, 1, 1))
			if zu > 0.05 then an(ku["zu" .. n], V(mx, my + 0.19 * ag * (1 - zu), 0.515), nil, V(ag, ag * zu, 1)) else parken(ku["zu" .. n]) end
			if zu > 0.85 then an(ku["strich" .. n], V(mx, my - 0.06 * ag, 0.56), A(0, 0, -x * brau * 0.6), V(ag, 1, 1)) else parken(ku["strich" .. n]) end
		end
		mitteKopf = cf * C(V(0, 0.95 + d.Y, 0) * Qg)
		return cf
	end
	local function kuekenWeg() for _, e in ku do parken(e) end end

	-- Party: zwei Scheinwerfer, Schild, Konfetti, Fahne, Schirm
	local lampen = {}
	for i = 1, 2 do
		lampen[i] = { x = if i == 1 then -1 else 1, fuss = mesh("LampeFuss", rgb(48, 46, 54)), hals = mesh("LampeHals", rgb(40, 38, 46)), rueck = mesh("LampeRuecken", rgb(52, 50, 58)), kopf = mesh("LampeKopf", rgb(66, 62, 70)), glas = klotz(rgb(255, 224, 110), V(0.4, 0.4, 0.05), Enum.Material.Neon), aus = if i == 1 then AUS1 else AUS2 }
	end
	local schild = { mesh("Brett", HOLZ), mesh("Brett", rgb(214, 142, 70)), mesh("Brett", HOLZ), mesh("Pfosten", rgb(170, 98, 44)) }
	local tafel = klotz(WEISS, V(1.44, 0.84, 0.02))
	tafel.p.Transparency = 1
	local gui, text = Instance.new("SurfaceGui"), Instance.new("TextLabel")
	gui.Face, gui.CanvasSize, gui.LightInfluence, gui.SizingMode = Enum.NormalId.Back, Vector2.new(720, 420), 1, Enum.SurfaceGuiSizingMode.FixedSize
	text.BackgroundTransparency, text.Size, text.Text, text.TextScaled, text.Font, text.TextColor3 = 1, UDim2.fromScale(1, 1), "TA-DAA!", true, Enum.Font.FredokaOne, rgb(255, 246, 220)
	local strich = Instance.new("UIStroke")
	strich.Thickness, strich.Color, strich.Parent = 14, rgb(92, 44, 14), text
	text.Rotation, text.Parent, gui.Parent = -4, gui, tafel.p
	local konfetti = {}
	local bunt = { rgb(255, 92, 186), rgb(40, 206, 255), WEISS, rgb(255, 214, 40) }
	for i = 1, math.floor(44 * q) + 14 do
		local seite = if i % 2 == 0 then 1 else -1
		konfetti[i] = { e = klotz(bunt[i % 4 + 1], V(0.13, 0.015, 0.13) * u), x = seite * 1.75 * u, z = -0.1 * u, v = V(-seite * rng:NextNumber(0.4, 6.2), rng:NextNumber(5, 9.5), rng:NextNumber(-3.2, 4.2)) * u, dreh = V(rng:NextNumber(-9, 9), rng:NextNumber(-5, 5), rng:NextNumber(-9, 9)), ab = rng:NextNumber(0, 0.12), ph = rng:NextNumber(0, 6), los = V(rng:NextNumber(-1, 1), rng:NextNumber(0.6, 1.6), rng:NextNumber(-0.6, 1)) }
	end
	local kopfkonfetti = klotz(bunt[1], V(0.2, 0.02, 0.2) * u)
	local fahne = { mesh("Stiel", rgb(150, 92, 48)), klotz(WEISS, V(0.42, 0.28, 0.02)) }
	local schirm = { rot = mesh("SchirmRot", ROT), weiss = mesh("SchirmWeiss", rgb(250, 246, 242)), stiel = mesh("Stiel", rgb(120, 72, 40)), griff = mesh("Griff", rgb(255, 204, 40)) }
	local function schirmSetz(cf, g, um) -- cf: Mitte des Stiels, g = Mass, um = umgestuelpt
		local dach = cf * C(0, 0.28 * g, 0) * (if um then C(0, 0.42 * g, 0) * A(pi, 0, 0) else CFrame.identity)
		setz(schirm.rot, dach * C(0, 0.225 * 0.95 * g, 0), 0.95 * g)
		setz(schirm.weiss, dach * C(0, 0.225 * 0.95 * g, 0), 0.95 * g)
		setz(schirm.stiel, cf * C(0, 0, 0), g * V(1, 1.35, 1))
		setz(schirm.griff, cf * C(0.075 * g, -0.72 * g, 0), g)
	end
	-- Erde und Bodenplatten: rieseln vom Ruecken, fliegen beim Einschlag. Oben die Farbe des Bodens dieser Welt
	local strahl = RaycastParams.new()
	strahl.FilterDescendantsInstances = { ctx.parent }
	local boden = workspace:Raycast(stage.Position + V(0, 6, 0), V(0, -14, 0), strahl)
	local oben = if boden and boden.Instance:IsA("BasePart") then boden.Instance.Color else rgb(104, 150, 52)
	local brocken = {}
	for i = 1, math.floor(20 * q) + 10 do
		local g = rng:NextNumber(0.05, 0.13) * s
		local e = { a = klotz(rgb(104, 72, 60), V(g * 1.5, g * 0.7, g * 1.2)), x = rng:NextNumber(-0.42, 0.42), y = rng:NextNumber(0.55, 1), zt = rng:NextNumber(-0.3, 0.3), ab = rng:NextNumber(0.1, 1.5), dreh = V(rng:NextNumber(-4, 4), rng:NextNumber(-3, 3), rng:NextNumber(-4, 4)), g = g }
		if i % 2 == 0 then e.b = klotz(oben, V(g * 1.56, g * 0.22, g * 1.26)) end
		local wi = i * 2.4
		e.v = V(cos(wi) * rng:NextNumber(1.1, 3.2), rng:NextNumber(1.6, 3.6), sin(wi) * rng:NextNumber(0.6, 1.7))
		if abs(e.v.X) < 0.9 and e.v.Z > 0 then e.v = V(if e.v.X < 0 then -1.4 else 1.4, e.v.Y, e.v.Z) end -- nicht vor das Tier
		brocken[i] = e
	end

	-- ---------- Flaechen, von hinten nach vorn ----------
	local sturm, spirale = fl("sturm", nil, 0, 1.2), fl("spirale", nil, 0, 1.15)
	local wolken = {}
	for i = 1, 6 do wolken[i] = fl("wolke", nil, 0, 1.1) end
	local blitze = { fl("blitz1", nil, 0.8, 2.2), fl("blitz2", nil, 0.8, 2.2), fl("blitz1", nil, 0.8, 2.4), fl("blitzquer", nil, 0.8, 2), fl("blitzquer", nil, 0.8, 2) }
	local hinten = fl("schein", VIOLETT, 0.9, 1.5)
	local sonne = { fl("kegel", rgb(255, 226, 160), 0.9, 1.3), fl("kegel", rgb(255, 226, 160), 0.9, 1.1) }
	local nebel = {}
	for i = 1, 6 do nebel[i] = fl("nebel", rgb(190, 170, 235), 0.15, 0.9) end
	local kegel = { fl("kegel", nil, 0.8, 1.5), fl("kegel", nil, 0.8, 1.5) }
	local kreis, schatten = fl("schein", rgb(255, 206, 80), 0.5, 1.2), fl("schatten", nil, 0, 1)
	local risse, spuren = fl("risse", nil, 0.7, 1.8), { fl("risse", rgb(150, 120, 140), 0.1, 0.8), fl("risse", rgb(150, 120, 140), 0.1, 0.8) }
	local druck, wand, staub = { fl("druckring", nil, 0.9, 2), fl("druckring", nil, 0.9, 1.6) }, {}, {}
	for i = 1, 4 do wand[i] = fl("staubwand", nil, 0.1, 1.15) end
	for i = 1, 6 do staub[i] = fl("staub", nil, 0.1, 1.1) end
	local jets = { fl("saeule", nil, 0.15, 1.2), fl("saeule", nil, 0.15, 1.2) }
	local sterne = { fl("stern", nil, 0.3, 1.4), fl("stern", nil, 0.3, 1.4), fl("stern", nil, 0.3, 1.4) }
	local spiegel, schweiss = { fl("spiegel", nil, 0.2, 1.1), fl("spiegel", nil, 0.2, 1.1) }, { fl("tropfen", nil, 0.2, 1.3), fl("tropfen", nil, 0.2, 1.3), fl("tropfen", nil, 0.2, 1.3) }
	local rauchlein = fl("saeule", rgb(200, 200, 210), 0, 1)
	local tempo = fl("tempo", nil, 0.9, 1.6)
	local federn, schmier = {}, Tl.anzeige(M.BILD.schmier, 40)
	for i = 1, 4 do federn[i] = { b = Tl.anzeige(M.BILD.feder, 60), x = ({ -0.3, 0.26, 0.36, -0.14 })[i], y = ({ -0.12, -0.2, 0.04, -0.28 })[i], g = ({ 0.13, 0.1, 0.12, 0.08 })[i] } end

	-- ---------- Teilchen, Licht, Unschaerfe, Nebel ----------
	local R = max(s, 8)
	local dach = Tl.teil("Dach", LILA)
	dach.Size, dach.CFrame = V(6 * R, 0.2, 6 * R), stage * C(0, 3.2 * R, 0)
	local regen = Tl.teilchen(dach, { Texture = M.BILD.schein, Color = ColorSequence.new(rgb(206, 196, 255)), Size = NumberSequence.new(0.035 * R), Squash = NumberSequence.new(3), Transparency = NumberSequence.new(0.35), LightEmission = 0.6, Lifetime = NumberRange.new(0.75, 0.85), Speed = NumberRange.new(4.2 * R, 4.6 * R), Rate = 260 * q, EmissionDirection = Enum.NormalId.Bottom, SpreadAngle = Vector2.new(2, 2), Orientation = Enum.ParticleOrientation.VelocityParallel, Rotation = NumberRange.new(0), RotSpeed = NumberRange.new(0) })
	local flur = Tl.teil("Flur", LILA)
	flur.Size, flur.CFrame = V(1.2 * s, 0.2, 1.2 * s), stage * C(0, 0.3, 0)
	local K = NumberSequenceKeypoint.new
	local qualm = Tl.teilchen(flur, { Texture = M.BILD.staub, LightEmission = 0.05, Size = NumberSequence.new(0.5 * s, 1.5 * s), Transparency = NumberSequence.new({ K(0, 1), K(0.08, 0.25), K(0.4, 0.6), K(1, 1) }), Lifetime = NumberRange.new(0.7, 1.4), Speed = NumberRange.new(1.4 * s, 4 * s), Drag = 3.2, SpreadAngle = Vector2.new(82, 82) })
	local funken = Tl.teilchen(flur, { Texture = M.BILD.schein, Color = ColorSequence.new(rgb(255, 190, 255), VIOLETT), Size = NumberSequence.new(0.07 * s, 0), Lifetime = NumberRange.new(0.7, 1.5), Speed = NumberRange.new(2 * s, 5 * s), Drag = 1, Acceleration = V(0, -3 * s, 0), SpreadAngle = Vector2.new(68, 68), Brightness = 4 })
	local licht, lampe = Instance.new("PointLight"), Tl.teil("Lampe", WEISS)
	licht.Shadows, licht.Range, licht.Brightness = false, 12, 0
	lampe.Size, licht.Parent = V(0.1, 0.1, 0.1), lampe
	local gegen, gegenTeil = Instance.new("PointLight"), Tl.teil("Gegen", WEISS)
	gegen.Shadows, gegen.Range, gegen.Brightness, gegen.Color = false, min(60, 4 * s), 0, rgb(206, 180, 255)
	gegenTeil.Size, gegen.Parent = V(0.1, 0.1, 0.1), gegenTeil
	local tief = Instance.new("DepthOfFieldEffect")
	tief.Name, tief.Enabled, tief.NearIntensity, tief.FarIntensity = "KuekenTiefe", false, 0, 0
	tief.Parent = game:GetService("Lighting")
	local luft = game:GetService("Lighting"):FindFirstChildOfClass("Atmosphere")
	local dichte, dunst = if luft then luft.Density else 0, if luft then luft.Haze else 0
	local luftX = 0
	local function klar(x) -- Dunst weg, sonst mischt Roblox das Himmelsbild der Welt ueber den Sturm
		if not luft or x == luftX then return end
		luftX = x
		luft.Density, luft.Haze = dichte * (1 - x), dunst * (1 - x)
	end

	-- ---------- Masse der Kamera ----------
	local dBlase = clamp(2.5 * D0 / eng, 1.5 * D0, 3.6 * D0)
	local dParty = max(3.7 * u, 3.5 * u / eng)
	local TW = 2 * tan(rad(35))
	local dWeit = clamp(max(h / 1.15, 0.8 * w / (TW * eng)) - pv, 3 * k, 11 * k)
	local yW = max(0.85, 0.35 * k)
	local hebW = rad(35) - math.atan(yW / dWeit) - rad(6)
	local dNah = max(1.6 * u, 1.35 * u / eng) / 0.728 + 0.5 * u
	local dPanik = max(5.2 * u, 3 * u / eng)
	local gross = max(w, l)
	local sicht = clamp(1.5 * gross, 6 * k, 11 * k) -- Bildhoehe von oben
	local dTier = max(h * 0.5 / 0.84, w * 0.5 / 0.8 / eng) / tan(rad(26)) + 0.45 * l
	local HOCH = 330 -- so weit ueber dem Boden spielt der Blick nach oben, dort haengt in keiner Welt etwas davor
	local hochkant = 1 - clamp((eng - 0.55) / 0.6, 0, 1) -- 1 = Handy hochkant: das Schild steht dort ueber dem Kueken statt daneben
	local einmal = {}
	local function mal(n, t, ab, f) if t >= ab and not einmal[n] then einmal[n] = true if t < ab + 0.3 then f() end end end
	local gang = { g = 0, weg = 0, staerke = 0, schritt = 0.3 }
	local result, dead, jetzt, tierY = {}, false, 0, 0
	function self:destroy()
		klar(0)
		if dead then return end
		dead = true
		tief:Destroy()
		Tl.weg()
	end
	local function schlag(t, z, halt, weg) return ease(t, z - 0.02, z) * (1 - ease(t, z + halt, z + halt + weg)) end
	local function zucken(t) -- Helligkeit der drei Blitze, jeder flackert einmal nach
		local x = 0
		for i, z in ZUCK do x = max(x, schlag(t, z, 0.07 + (if i == 3 then 0.12 else 0), 0.2 + 0.12 * i)) end
		return x
	end

	function self:step(time)
		if dead then return result end
		local t = time * speed
		jetzt = t
		result.versatz = Vector3.zero
		result.schnitt = if t < BLITZ then 0 elseif t < NAH then 1 elseif t < PANIK then 2 elseif t < OBEN then 3 elseif t < UNTEN then 4 elseif t < EIN then 5 else 6
		result.fest, result.flash = 13, 0
		-- ---------- Blase: wippt froehlich ----------
		local wipp = ease(t, 0, 0.2) * (1 - ease(t, PLOPP - 0.12, PLOPP))
		result.stauch = 0.13 * sin(t * 15.7) * wipp + 0.22 * ease(t, PLOPP - 0.14, PLOPP)
		result.zittern = 0.03
		local huepf = 0.14 * D0 * abs(sin(t * 7.85)) * wipp
		result.blase, result.blasenGr, result.blaseWeg = (stage * C(0.05 * D0 * sin(t * 7.85) * wipp, D0 / 2 * (1 + result.stauch) + huepf, 0)).Position, 1, t >= PLOPP
		-- ---------- Tier ----------
		local da = t >= EIN
		local a = t - STEHT
		local steht = 0.5 * ease(a, 0.05, 0.98) + 0.5 * ease(a, 1.05, 1.75)
		local zuck = zucken(t)
		local y, z = hub, -pv
		if t < SPRUNG then y = hub * steht - 1.02 * h * (1 - steht)
		elseif t < UNTEN then local v = t - SPRUNG y = hub + 9 * s * v + 34 * s * v * v
		elseif t < EIN then local v = (EIN - t) / (EIN - UNTEN) y, z = HOCH + 1.3 * h + 4.2 * s * v ^ 1.3, 0
		else y, z = hub, 0 end
		tierY = y
		result.gang, result.gleitet = if ctx.beinlang then gang else nil, not ctx.beinlang
		result.approach, result.schritte = 0, 0
		result.open = (t >= STEHT and t < SPRUNG + 0.5) or t >= UNTEN
		result.farbig = da
		result.umriss, result.fuellung = if da then rgb(255, 214, 255) else LILA, 0
		result.rand = if da then 0.7 * (1 - ease(t, EIN + 0.2, HAND)) elseif t >= UNTEN then 0.6 else max(0.42 * ease(a, 0.3, 1.2), zuck)
		result.schattenfarbe = if zuck > 0.66 then rgb(78, 54, 132) elseif zuck > 0.33 then rgb(62, 46, 104) elseif zuck > 0.08 then rgb(30, 22, 54) else rgb(9, 6, 18)
		result.augen = rgb(250, 244, 255)
		result.lit = if da then 1 - ease(t, HAND - 0.4, HAND) elseif t >= ZUCK[3] then 1 else 0
		result.ducken = if t < NAH then 1 - ease(a, 1, 1.75) elseif da then 1 - ease(t, EIN + 0.12, EIN + 0.5) else 0.9 * ease(t, SPRUNG - 0.5, SPRUNG - 0.08) * (1 - ease(t, SPRUNG, SPRUNG + 0.12))
		result.maul = if t < NAH then 0.7 * ease(t, ZUCK[3] - 0.05, ZUCK[3] + 0.12) elseif da then 0.9 * ease(t, EIN + 0.2, EIN + 0.4) * (1 - ease(t, HAND - 0.1, HAND)) else 0.25
		result.fliegt = 0
		result.pose = stage * C(0, y + h * 0.5, z)
		-- ---------- Kamera ----------
		local cam, ziel, fov
		local ruck = 0
		if t < BLITZ then
			local x = ease(t, PLOPP - 0.05, PO + 0.25) -- von der Blase zum Kueken
			local raus = ease(t, STEHT - 0.1, BLITZ - 0.25)
			local c1, z1 = V(0.25 * D0 * (1 - ease(t, 0, 1.1)) * travel, D0 * 0.4, dBlase * (1.12 - 0.14 * ease(t, 0, 1.1) * travel)), V(0, D0 * 0.45, 0)
			local rein = 0.16 * ease(t, PAUSE - 0.1, AUS2) * travel + 0.12 * pulse(t, TADA, 0.6) * ease(t, TADA - 0.04, TADA) * travel
			local c2, z2 = V(0.35 * u * (1 - ease(t, TADA - 0.2, PAUSE)) * travel, max(0.8, 0.72 * u), dParty * (1.12 - 0.1 * ease(t, HOPP, TADA) - rein)), V(0, 0.98 * u, 0)
			local c3 = V(0, yW, dWeit)
			local z3 = c3 + V(0, sin(hebW), -cos(hebW)) * dWeit
			cam, ziel = c1:Lerp(c2, x):Lerp(c3, raus), z1:Lerp(z2, x):Lerp(z3, raus)
			fov = (52 - 6 * x) + (70 - 46) * raus
			ruck = 0.02 * D0 * pulse(t, PLOPP, 0.2) * x + 0.05 * u * pulse(t, PO, 0.2) * ease(t, PO - 0.02, PO) + 0.02 * s * steht * (1 - steht) * 4 * 0.5
			for _, v in { STEHT + 0.95, STEHT + 1.75 } do ruck += 0.045 * s * pulse(t, v, 0.3) * ease(t, v - 0.02, v) end
		elseif t < NAH then
			local x = (t - BLITZ) / (NAH - BLITZ)
			cam = V(0.1 * k * sin(t * 1.3) * travel, yW, dWeit * (1 - 0.1 * x * travel))
			ziel, fov = cam + V(0, sin(hebW), -cos(hebW)) * dWeit, 70 - 5 * ease(t, ZUCK[3], NAH) * travel
			ruck = 0.012 * s * zuck + 0.03 * s * pulse(t, ZUCK[3], 0.7) * ease(t, ZUCK[3] - 0.02, ZUCK[3])
		elseif t < PANIK then
			local x = (t - NAH) / (PANIK - NAH)
			cam, ziel, fov = V(0, 1.2 * u, -dNah * (1.08 - 0.14 * ease(x, 0, 1) * travel)), V(0, 0.98 * u, 0), 40
			ruck = 0.012 * u
		elseif t < OBEN then
			local x = (t - PANIK) / (OBEN - PANIK)
			cam = V(0.5 * u * (1 - x) * travel, max(0.8, 0.45 * u), dPanik * (1 - 0.08 * x))
			ziel, fov = V(0, 1.55 * u + 0.5 * u * pulse(t, SPRUNG, 0.5) * ease(t, SPRUNG - 0.02, SPRUNG) * travel, 0), 60
			ruck = 0.16 * u * pulse(t, SPRUNG, 0.45) * ease(t, SPRUNG - 0.02, SPRUNG)
		elseif t < UNTEN then
			local x = (t - OBEN) / (UNTEN - OBEN)
			local H = sicht / (2 * tan(rad(27))) * (1.06 - 0.12 * x * travel)
			cam, ziel, fov = V(0, H, 0.03 * H), Vector3.zero, 54
		elseif t < EIN then
			local x = (t - UNTEN) / (EIN - UNTEN)
			cam = V(0.3 * k, HOCH + max(0.8, 0.3 * k), 1.5 * k)
			ziel, fov = cam + V(-0.03, 1, -0.13) * 20, 80 - 8 * x * travel
			ruck = 0.25 * x
		else
			local x = ease(t, EIN, HAND)
			local st = pulse(t, EIN, 0.7)
			cam = V(-0.14 * s * (1 - x) * travel, 0.06 * h + 0.1 * s, dTier * (1.04 - 0.04 * x * travel + 0.12 * st * travel))
			ziel, fov = V(-0.16 * s * clamp(eng - 0.9, 0, 0.88) * (1 - ease(t, KLATSCH + 1, M.Duration)), hub * 0.8 + h * (0.4 + 0.07 * x), 0), 52 + 15 * st * travel
			ruck = 0.17 * s * st + 0.04 * s * pulse(t, KLATSCH, 0.25) * ease(t, KLATSCH - 0.02, KLATSCH)
		end
		result.shake = if ruhig then 0 else ruck
		result.camera = stage * CFrame.lookAt(cam, ziel)
		result.weite, result.fov = (ziel - cam).Magnitude, fov
		-- ---------- Farbstich, Licht ----------
		local nacht = ease(t, STEHT - 0.1, STEHT + 1.3) * (1 - ease(t, HAND - 0.3, M.Duration - 0.2))
		self.nacht = nacht
		result.dark = 0.1 * ease(t, AUS1, AUS1 + 0.1) * (1 - nacht) + 0.62 * nacht * (1 - 0.75 * zuck) * (if da then 0.6 else 1)
		result.stich = WEISS:Lerp(NACHT, nacht)
		if t >= UNTEN and t < EIN then result.dark *= 0.5 end
		klar(ease(t, STEHT, STEHT + 1.2) * (1 - ease(t, HAND, M.Duration - 0.15)))
		regen.Enabled = t >= BLITZ - 0.5 and t < HAND and not (t >= OBEN and t < EIN)
		mal("ein", t, EIN, function() qualm:Emit(math.ceil(26 * q)) funken:Emit(math.ceil(90 * q)) end)
		mal("regenweg", t, OBEN, function() regen:Clear() end)
		lampe.CFrame = stage * C(0, 1.6 * u, (if t >= NAH and t < PANIK then -2 else 2) * u)
		licht.Color = if t < STEHT + 0.5 then rgb(255, 214, 120) else rgb(255, 232, 190)
		licht.Brightness = if t < TADA then 0 elseif da then 0 else 0.3 * (1 - 0.5 * ease(t, AUS1, AUS1 + 0.1)) + 0.9 * nacht
		gegenTeil.CFrame = stage * (if da then C(0, 1.1 * h, 0.8 * s) else C(0, 1.1 * h, -pv - 0.6 * s))
		gegen.Brightness = if da then 5 * pulse(t, EIN, 0.7) else 4 * zuck
		local scharf = t >= PLOPP and t < STEHT + 0.6 or t >= NAH and t < PANIK
		tief.Enabled = scharf
		if scharf then tief.FocusDistance, tief.InFocusRadius, tief.FarIntensity = (cam - V(0, 0.9 * u, 0)).Magnitude, 1.6 * u, 0.4 * ease(t, PLOPP, PLOPP + 0.4) * (1 - ease(t, STEHT, STEHT + 0.6) * (if t < NAH then 1 else 0)) end
		if t >= M.Duration then self:destroy() end
		return result
	end

	-- Haltung des Kuekens zu jedem Zeitpunkt (auf der Buehne, vor dem Einschlag)
	local function haltung(t)
		local p = { px = 0, py = 0, pg = 1 }
		local ort, Q = V(0, 0, 0), V(1, 1, 1)
		local function stauch(x) Q = V(1 - 0.5 * x, 1 + x, 1 - 0.5 * x) end
		if t < PO then
			local x = (t - PLOPP) / (PO - PLOPP)
			ort = V(0, max(0, D0 * 0.5 - 0.8 * u) * (1 - x * x) + 0.1, 0)
			p.sitz, p.fl, p.fr, p.auf, p.pg = 0.6, 0.9 + 0.5 * sin(t * 50), 0.9 - 0.5 * sin(t * 50), 0.7, 0.8
			stauch(0.14)
		elseif t < HOPP then -- sitzt benommen, schuettelt sich
			local x = t - PO
			p.sitz = 1
			stauch(-0.34 * exp(-9 * x) * cos(22 * x))
			p.px, p.py = cos(t * 13) * 0.8, sin(t * 13) * 0.6
			p.zu, p.kipp = 0.3, 0.12 * sin(t * 7)
			local sch = ease(t, HOPP - 0.28, HOPP - 0.2) * (1 - ease(t, HOPP - 0.04, HOPP))
			p.gier, p.zu = 0.5 * sin(t * 55) * sch, max(p.zu, sch)
			p.fl, p.fr, p.schopf = -0.35, -0.35, 0.3 * sin(t * 40) * sch
		elseif t < PAUSE then -- Hopp und TADAA
			local x = clamp((t - HOPP) / (TADA - HOPP), 0, 1)
			ort = V(0, 2.6 * u * x * (1 - x), 0)
			local n = t - TADA
			p.sitz = 1 - ease(x, 0, 0.4)
			local auf = feder(t, TADA - 0.06, 0.5)
			p.fl, p.fr = 0.62 * auf + 0.1 * sin(t * 11), 0.62 * auf - 0.1 * sin(t * 11)
			p.auf = ease(t, TADA - 0.05, TADA + 0.05) * (0.75 + 0.25 * sin(t * 9))
			p.nick = -0.16 * auf
			p.schopf = 0.2 * sin(t * 12) * (1 - 0.6 * ease(t, TADA, PAUSE))
			p.kipp = if n > 0 then 0.09 * sin(n * 6.3) else 0
			stauch(if n < 0 then 0.12 * sin(x * pi) else -0.2 * exp(-8 * n) * cos(20 * n) + 0.025 * sin(t * 12.6))
			if n > 0.75 and n < 1.1 then p.zu = schlag(t, TADA + 0.85, 0.03, 0.08) end
		elseif t < BLITZ then -- merkt, dass keiner klatscht
			local x = ease(t, PAUSE, PAUSE + 0.35)
			local sinkt = 0.62 * (1 - 0.6 * x) - 0.55 * ease(t, PAUSE + 0.5, PAUSE + 0.75)
			p.fl, p.fr = sinkt, sinkt
			p.auf = (1 - x) * 0.7
			p.px = 0.95 * ease(t, PAUSE + 0.4, PAUSE + 0.48) - 1.9 * ease(t, PAUSE + 0.95, PAUSE + 1.03) + 0.95 * ease(t, AUS2 + 0.05, AUS2 + 0.12)
			p.zu = 0.3 * x + 0.7 * max(schlag(t, PAUSE + 0.22, 0.03, 0.07), schlag(t, PAUSE + 0.72, 0.03, 0.07), schlag(t, AUS1 + 0.1, 0.02, 0.07))
			p.py = 0
			local merkt = ease(t, STEHT + 0.35, STEHT + 0.5) -- jetzt spuert es etwas im Ruecken
			p.zu *= 1 - merkt
			p.pg, p.px = 1 - 0.4 * merkt, p.px + 0.9 * ease(t, STEHT + 1.05, STEHT + 1.15) * (1 - ease(t, BLITZ - 0.4, BLITZ - 0.3))
			for _, v in { STEHT + 0.95, STEHT + 1.75 } do -- jeder Schritt laesst es huepfen
				local n = (t - v) / 0.28
				if n > 0 and n < 1 then ort = V(0, 1.6 * u * n * (1 - n), 0) end
			end
			p.kipp, p.schopf = 0.012 * sin(t * 60) * merkt, 0.15 * sin(t * 5) * (1 - merkt) - 0.35 * merkt
			p.gier = 1.2 * ease(t, BLITZ - 0.42, BLITZ)
		elseif t < NAH then -- von hinten: steht starr, der Kopf geht langsam hoch
			p.gier, p.nick = pi, -0.2 * ease(t, ZUCK[2], ZUCK[3] + 0.3)
			p.pg, p.py = 0.5, 0.8
			p.kipp = 0.02 * sin(t * 70)
			p.fl, p.fr = -0.3, -0.3
			p.schopf = 0.12 * sin(t * 17)
			stauch(-0.12 * pulse(t, ZUCK[3], 0.4) * ease(t, ZUCK[3] - 0.02, ZUCK[3]))
		elseif t < PANIK then
			local x = ease(t, NAH + 0.05, NAH + 0.35)
			p.gier, p.nick = pi, -0.1 - 0.06 * x
			p.agL, p.agR = 1.05 + 0.13 * x, 1.05 + 0.13 * x
			p.pg, p.py, p.px = 0.75 - 0.38 * x, 0.3 + 0.4 * x, 0.12 * sin(t * 37) * x
			p.auf = 0.5 * schlag(t, NAH + 0.7, 0.05, 0.14) -- schluckt
			p.fl, p.fr = -0.35, -0.35
			p.schopf = 0.55 + 0.12 * sin(t * 23) -- der Atem des Tiers
			p.brau = 0.2 * x
			stauch(-0.07 * schlag(t, NAH + 0.72, 0.05, 0.16))
			p.kipp = 0.012 * sin(t * 66)
		elseif t < OBEN then -- Panik
			local x = t - PANIK
			local weg = ease(t, SPRUNG, SPRUNG + 0.1)
			p.pg, p.agL, p.agR, p.brau = 0.55, 1.12, 1.12, 0.2
			if t < SPRUNG then
				if fassung == 1 then
					p.fl, p.fr, p.auf = 0.8 + 0.5 * sin(t * 38), 0.8 - 0.5 * sin(t * 38), 0.85
					p.beinL, p.beinR = 1.3 * sin(t * 44), -1.3 * sin(t * 44)
					ort = V(0.25 * u * sin(t * 9), 0.16 * u + 0.07 * u * abs(sin(t * 44)), 0)
					p.nick, p.kipp, p.px = 0.16, 0.1 * sin(t * 22), sin(t * 9)
				elseif fassung == 2 then -- hebt die weisse Fahne
					local auf = feder(t, PANIK + 0.12, 0.35)
					p.fr, p.fl = 0.95 * auf + 0.35 * sin(t * 13) * ease(x, 0.35, 0.5), -0.25
					p.fahne, p.py, p.px, p.kipp = auf, 0.5, 0.5, 0.02 * sin(t * 60)
					p.auf = 0.25 * abs(sin(t * 15))
				else -- faellt um wie ein Brett
					local f = clamp((x - 0.25) / 0.38, 0, 1) ^ 2
					local n = max(0, x - 0.63)
					p.kipp = -pi / 2 * f + 0.2 * exp(-8 * n) * abs(sin(n * 16)) * (if n > 0 then 1 else 0)
					ort = V(-0.1 * u * f, 0.5 * u * f, 0)
					p.zu, p.pg = if x > 0.2 then 1 else 0, 0.4
					p.beinL, p.beinR = 0, 0
				end
			else -- der Luftstoss drueckt es platt, dann schaut es nach oben
				local n = t - SPRUNG
				stauch(-0.38 * exp(-7 * n) * cos(18 * n))
				p.py, p.pg, p.nick, p.fl, p.fr = 0.9 * weg, 0.6, -0.22 * ease(n, 0.1, 0.3), 0.2 * exp(-5 * n), 0.2 * exp(-5 * n)
				p.schopf = 0.6 * exp(-5 * n) * sin(n * 30)
				p.zu = schlag(t, SPRUNG + 0.38, 0.03, 0.08)
			end
		else -- unter dem Schirm
			p.schirm = feder(t, SCHIRM, 0.35)
			p.fr, p.fl = 0.5 * ease(t, SCHIRM - 0.1, SCHIRM), -0.2
			p.zu, p.brau = ease(t, UNTEN - 0.2, UNTEN), 0.2
			p.kipp, p.py, p.pg = 0.03 * sin(t * 55), 1, 0.5
		end
		return ort, Q, p
	end

	-- nach der Kamera: alles ausrichten
	function self:bild(cf, fov, seiten)
		if dead then return end
		local t = jetzt
		local da, nach = t >= EIN, t - EIN
		local nacht = self.nacht or 0
		local zuck = zucken(t)
		Tl.vorladen = if t < BLITZ then cf else nil
		for _, o in flaechen do o.dran = nil end
		local tf = 2 * tan(rad(fov / 2))
		local zu = cf.Rotation
		local lc = stage:PointToObjectSpace(cf.Position)
		local blick = V(cf.LookVector.X, 0, cf.LookVector.Z)
		blick = if blick.Magnitude > 0.05 then blick.Unit else -stage.LookVector
		local rechts = blick:Cross(Vector3.yAxis)
		local function senk(p) return CFrame.fromMatrix(p, rechts, Vector3.yAxis) end
		local vonoben, vonunten = t >= OBEN and t < UNTEN, t >= UNTEN and t < EIN
		local function welt(x, y, z) return (stage * C(x, y, z)).Position end

		-- ---------- Himmel ----------
		local weit = if t >= NAH and t < PANIK then 60 else lc.Z + pv + l + 2.2 * s + 14
		if nacht > 0.01 and not vonoben and not vonunten then
			local hoch = 3.7 * weit
			local function am(x, y, tiefe) return senk(cf.Position + blick * weit * tiefe + rechts * x * weit + V(0, y * weit, 0)) end
			zeig(sturm, am(0, 0.115 * 3.7, 1), 5.6 * weit, hoch, ease(nacht, 0, 0.7))
			for i, o in wolken do -- Wolkenbaenke schieben sich von beiden Seiten herein
				local seite = if i % 2 == 0 then 1 else -1
				local r = (i - 1) // 2
				local rein = 1 - ease(t, STEHT + 0.1 * i, STEHT + 1.3 + 0.1 * i)
				o.dran = true
				Tl.zeig(o, am(seite * (0.42 + 0.3 * r + 2.2 * rein) + 0.05 * sin(t * 0.7 + i), 0.5 + 0.38 * r, 0.97 - 0.02 * i), (1.7 + 0.3 * r) * weit * seite, (0.55 + 0.1 * r) * weit, 0.95 * ease(nacht, 0, 0.4))
			end
			for i, o in blitze do
				local v = ({ { 0.62, 0.72, 0.66, 1.55, 1 }, { -0.66, 0.7, 0.66, 1.5, 2 }, { 0, 0.95, 0.95, 2.1, 3 }, { -0.85, 0.95, 1.7, 0.45, 3 }, { 0.85, 0.85, 1.7, 0.45, 3 } })[i]
				local x = schlag(t, ZUCK[v[5]], 0.1 + 0.06 * v[5], 0.26)
				if i < 3 then x = max(x, 0.8 * schlag(t, ZUCK[3] + 0.32, 0.02, 0.2), schlag(t, STEHT + 1.15 + 0.35 * i, 0.03, 0.2) * 0.7, schlag(t, NAH + 0.25 + 0.4 * i, 0.03, 0.18) * 0.7, schlag(t, EIN + 0.25 * i, 0.05, 0.25)) end
				if wenig then x *= 0.4 end
				zeig(o, am(v[1] * min(1, 0.55 + 0.4 * eng), v[2], 0.94), v[3] * weit * (if i == 5 then -1 else 1), v[4] * weit, x)
			end
		end
		if vonunten then
			spirale.dran = true
			local f = max(1, seiten / 1.777) * (1.5 - 0.25 * (t - UNTEN) / (EIN - UNTEN))
			Tl.schirm(spirale, cf, fov, seiten, 7 * s + 12, 1.777 * f / seiten, f, 1, 0, 0, 0.25 * (t - UNTEN) * travel)
		end
		-- Licht hinter dem Tier, Nebel um seine Fuesse
		if t >= STEHT and t < SPRUNG + 0.3 and not (t >= NAH and t < PANIK) then
			local p = welt(0, hub + 0.5 * h, -pv - 0.55 * l - 0.5)
			zeig(hinten, C(p) * zu, 2.7 * s, 2.7 * s, 0.4 * nacht + 0.6 * zuck)
		end
		for i, o in nebel do
			if nacht > 0.02 and not vonoben and not vonunten then
				local b = 1.5 * s
				local x = ((i * 0.37 + t * 0.05) % 1 - 0.5) * 2.6 * s
				local zz = if t >= NAH and t < PANIK then 3 * u + i * 1.5 * u else (if da then -0.2 * l else -pv + 0.3 * l) - (i - 3) * 0.28 * l
				zeig(o, senk(welt(x, 0.13 * s, zz)), b * (if i % 2 == 0 then -1 else 1), b * 0.3, 0.6 * nacht * (if da then 0.5 else 1) * (0.8 + 0.2 * sin(t + i)))
			end
		end

		-- ---------- Kueken ----------
		local ort, Q, p = Vector3.zero, Vector3.one, LEER
		local kopf
		if t < PLOPP then kuekenWeg()
		elseif t < EIN then
			ort, Q, p = haltung(t)
			kopf = kueken(stage * C(ort), u, Q, p)
		end
		-- Sterne beim Schwindel
		local dreh = ease(t, PO + 0.12, PO + 0.25) * (1 - ease(t, HOPP - 0.2, HOPP - 0.08))
		if dreh > 0 then for i, o in sterne do
			local wi = t * 6 + i * 2 * pi / 3
			zeig(o, C(welt(cos(wi) * 0.62 * u, 1.62 * u + 0.05 * u * sin(wi * 2), sin(wi) * 0.5 * u)) * zu * A(0, 0, sin(wi) * 0.4), 0.27 * u, 0.27 * u, dreh)
		end end
		-- ---------- Party ----------
		local partyWeg = ease(t, SPRUNG, SPRUNG + 0.5)
		local steht = t >= TADA - 0.2 and t < SPRUNG + 0.5
		for i, e in lampen do
			if steht then
				local auf = feder(t, TADA - 0.16 + 0.05 * i, 0.35)
				local flug = V(e.x * 5 * u, 5 * u, -1 * u) * partyWeg
				local b = stage * C(V(e.x * 1.55 * u, (auf - 1) * 1.1 * u, 0.42 * u) + flug) * A(partyWeg * 5, 0, partyWeg * 4 * e.x)
				local kb = b * C(0, 0.6 * u, 0) * A(0, -e.x * 1.05, 0) * A(0, pi, 0) * A(0.2, 0, 0) -- schaut zum Kueken, -Z = Glas
				setz(e.fuss, b * C(0, 0.09 * u, 0), u) setz(e.hals, b * C(0, 0.28 * u, 0), u)
				local vk = stage:VectorToWorldSpace(V(-e.x * 0.94, 0.28, 0.08)).Unit
				kb = CFrame.lookAlong((b * C(0, 0.6 * u, 0)).Position, vk) * A(partyWeg * 5, 0, 0)
				setz(e.kopf, kb * C(0, 0, -0.1 * u) * A(0, pi, 0), u) setz(e.rueck, kb * C(0, 0, 0.16 * u), u)
				setz(e.glas, kb * C(0, 0, -0.165 * u), u)
				local an = if t >= e.aus then (if t < e.aus + 0.28 and sin((t - e.aus) * 70) > 0.35 then 0.5 else 0) else 1
				e.glas.p.Color = rgb(92, 90, 104):Lerp(rgb(255, 226, 120), an)
				e.glas.p.Material = if an > 0.3 then Enum.Material.Neon else Enum.Material.SmoothPlastic
				local vom = (kb * C(0, 0, -0.2 * u)).Position
				local up = -vk
				local lang = 2 * u
				local m = vom + vk * lang * 0.5 + cf.LookVector * 1.1 * u
				local nz = (cf.Position - m) - up * up:Dot(cf.Position - m)
				if nz.Magnitude > 0.01 then nz = nz.Unit zeig(kegel[i], CFrame.fromMatrix(m, up:Cross(nz), up, nz), 1.35 * u, lang, 0.62 * an * ease(auf, 0.5, 1)) end
				if i == 1 and t > AUS1 + 0.15 and t < BLITZ then local r = ease(t, AUS1 + 0.15, AUS1 + 0.5) zeig(rauchlein, senk((b * C(0, (0.95 + 0.32 * r) * u, 0)).Position), 0.2 * u, 0.75 * u * r, 0.5 * r * (1 - ease(t, STEHT, STEHT + 0.6))) end
			else for _, n in { "fuss", "hals", "rueck", "kopf", "glas" } do parken(e[n]) end end
		end
		if steht and not (t >= NAH and t < PANIK) and not (hochkant > 0.3 and t >= BLITZ) then -- dort stuende das Schild vor der Linse
			local auf = feder(t, TADA - 0.08, 0.4)
			local kipp = 0.09 * sin(t * 9) * exp(-2.5 * max(0, t - TADA)) - 0.13 * feder(t, AUS2 + 0.05, 0.4) -- haengt am Ende traurig schief
			local b = stage * C(V((1.32 - 1.24 * hochkant) * u, (auf - 1) * 3 * u + 0.72 * u * hochkant, -0.95 * u) + V(4, 7, -2) * u * partyWeg) * A(partyWeg * 3, -0.12, kipp - partyWeg * 4)
			for i = 1, 3 do setz(schild[i], b * C(0, (1.02 + 0.285 * i) * u, 0.02 * u), u) end
			setz(schild[4], b * C(0, 1.0 * u, -0.08 * u), u * V(1, 1.35, 1))
			setz(tafel, b * C(0, 1.59 * u, 0.1 * u), u)
		else for _, e in schild do parken(e) end parken(tafel) end
		if t >= TADA and t < BLITZ then zeig(kreis, stage * C(0, 0.12, 0.05 * u) * FLACH, 4.2 * u, 3.2 * u, 0.5 * (if t < AUS1 then 1 elseif t < AUS2 then 0.6 else 0.35 * (1 - ease(t, AUS2, STEHT + 1.5))))
		elseif t >= BLITZ and t < EIN and not vonunten and not (t >= NAH and t < PANIK) then zeig(kreis, stage * C(0, 0.12, 0) * FLACH, 3.6 * u, 3.6 * u, if vonoben then 0.16 else 0.3) end
		for i, e in konfetti do
			local x = t - TADA - e.ab
			if x < 0 or t > OBEN + 0.02 and not vonoben or da then parken(e.e)
			else
				local f = (1 - exp(-2.6 * x)) / 2.6
				local pp = V(e.x, 0.35 * u, e.z) + e.v * f + V(0.1 * u * sin(t * 4 + e.ph), -1.05 * u * x, 0)
				local liegt = pp.Y <= 0.04
				if liegt then
					local yy = 0.03
					for _, v in { STEHT + 0.95, STEHT + 1.75 } do local n = (t - v) / 0.3 if n > 0 and n < 1 then yy += 1.1 * u * n * (1 - n) * (0.5 + 0.5 * sin(e.ph)) ^ 2 end end
					pp = V(pp.X, yy, pp.Z)
				end
				local wi = if liegt then CFrame.Angles(0, e.ph, 0) else A(e.dreh.X * x, e.dreh.Y * x, e.dreh.Z * x)
				if t > SPRUNG then
					local n = t - SPRUNG
					local r = V(pp.X, 0, pp.Z)
					pp += (if r.Magnitude > 0.05 then r.Unit else V(1, 0, 0)) * 5 * u * (1 - exp(-4 * n)) + V(e.los.X, e.los.Y * (if pp.Z > -0.3 * u then 0.5 else 2.4) * n * exp(-0.9 * n), 0) * u
					wi = A(e.dreh.X * n, e.dreh.Y * n, e.dreh.Z * n)
				end
				e.e.p.CFrame = stage * C(pp) * wi
			end
		end
		-- ein Konfetti segelt ihm auf den Kopf
		if t >= TADA + 0.7 and t < SPRUNG and kopf then
			local land = PAUSE + 0.32
			if t < land then local x = land - t kopfkonfetti.p.CFrame = stage * C(0.18 * u + 0.45 * u * sin(x * 5), 1.36 * u + 1.5 * u * x, 0.12 * u) * A(0.5 * cos(x * 5), x * 3, 0.5 * sin(x * 5))
			else kopfkonfetti.p.CFrame = kopf * C(0.2 * u * Q.X, (1.305 - 0.25 * (p.sitz or 0)) * u * Q.Y, 0.18 * u) * A(0.05, 0.4, -0.06) end
		else parken(kopfkonfetti) end
		-- Fahne und Schirm in der Fluegelhand
		if p.fahne and p.fahne > 0.02 then
			local hand = ku.fluegelR.p.CFrame * C(0.16 * u, 0, 0.05 * u)
			local b = CFrame.new(hand.Position) * (stage.Rotation * A(0, 0, -0.35 * sin(t * 13)))
			setz(fahne[1], b * C(0, 0.35 * u, 0), u * V(1, 0.95, 1) * min(1, p.fahne)) setz(fahne[2], b * C(0.23 * u, 0.66 * u, 0) * A(0, 0.25 * sin(t * 13), 0), u * min(1, p.fahne))
		else parken(fahne[1]) parken(fahne[2]) end
		if p.schirm and p.schirm > 0.02 then
			local g = u * p.schirm
			schirmSetz(stage * C(0, if vonunten then HOCH else 0, 0) * C(0.16 * u, 0.75 * u + 0.72 * g, 0.12 * u) * A(0.03 * sin(t * 9), 0, 0.05 * sin(t * 7)), g * 1.05, false)
		elseif not da then for _, e in schirm do parken(e) end end

		-- ---------- Grosse Augen: Spiegelung, Schweiss ----------
		if t >= NAH and t < PANIK then
			for i, o in spiegel do
				local e = ku[if i == 1 then "augeL" else "augeR"]
				zeig(o, e.p.CFrame * C(0, -0.012 * u, 0.034 * u), e.p.Size.X * 0.93, e.p.Size.Y * 0.9, 0.82 * ease(t, NAH, NAH + 0.25))
			end
			for i, o in schweiss do
				local x = (t - NAH - ({ 0.3, 0.62, 0.8 })[i]) / 0.6
				if x > 0 and x < 1 then zeig(o, mitteKopf * C(({ 0.43, -0.44, 0.36 })[i] * u, (0.26 - 0.62 * x * x) * u, 0.5 * u), 0.085 * u, 0.12 * u * (1 + 0.4 * x), ease(x, 0, 0.12) * (1 - ease(x, 0.85, 1))) end
			end
		elseif t >= PANIK and t < SPRUNG and fassung < 3 then
			for i, o in schweiss do
				local x = ((t - PANIK) * 2.4 + i / 3) % 1
				local seite = if i == 2 then -1 else 1
				zeig(o, C(welt(seite * (0.5 + 0.5 * x) * u, (1.35 + 0.5 * x - 0.6 * x * x) * u, 0.3 * u)) * zu * A(0, 0, -seite * (0.8 + x)), 0.13 * u, 0.19 * u, 1 - x * x)
			end
		end

		-- ---------- Absprung, Schatten ----------
		if t >= SPRUNG and t < EIN and not vonunten then
			local n = t - SPRUNG
			local x = clamp(n / 0.5, 0, 1)
			zeig(druck[1], stage * C(0, 0.3, -pv) * FLACH, s * (0.6 + 5 * x), s * (0.6 + 5 * x), 0.8 * (1 - x))
			for i, o in jets do zeig(o, senk(welt((i * 2 - 3) * 0.3 * w, 0.55 * s, -pv + 0.2 * l)), 0.8 * s, 1.5 * s * (0.4 + 0.6 * x), (1 - ease(n, 0.12, 0.55)) * (if vonoben then 0 else 1)) end
			for i, o in spuren do zeig(o, stage * C((i * 2 - 3) * 0.32 * w, 0.14, -pv + 0.25 * l) * FLACH * A(0, 0, i), 0.62 * w, 0.62 * w, 0.95) end
			if not vonoben then for i = 1, 4 do
				local o, seite = staub[i], if i % 2 == 0 then 1 else -1
				local g = s * (0.5 + 0.8 * x)
				zeig(o, senk(welt(seite * (0.35 + 1.1 * x * (if i > 2 then 1.5 else 1)) * s, 0.3 * g, -pv + 0.35 * s * (i // 3))), g * seite, g * 0.93, 0.8 * (1 - ease(n, 0.15, 0.6)))
			end end
		end
		if vonoben then
			local x = (t - OBEN) / (UNTEN - OBEN)
			local g = sicht * (0.12 + 0.95 * x ^ 1.7)
			zeig(schatten, stage * C(0, 0.2, 0) * FLACH, g * 1.15, g, 0.35 + 0.5 * x)
			for i = 5, 6 do -- der Wind zieht Staub nach oben
				local v = (t * 1.2 + i * 0.5) % 1
				local wi = i * 2.6 + t * 0.6
				zeig(staub[i], C(welt(cos(wi) * sicht * 0.55, sicht * 0.25 * v + 0.5, sin(wi) * sicht * 0.3)) * zu, sicht * (0.16 + 0.2 * v), sicht * (0.15 + 0.18 * v), 0.35 * sin(pi * v))
			end
		end

		-- ---------- Erde vom Ruecken, Bodenplatten ----------
		for i, e in brocken do
			local pp, x = nil, 0
			if t >= STEHT and t < NAH then
				x = (t - STEHT - e.ab) / 1.1
				if x > 0 and x < 1 then pp = V(e.x * w * (1 + 0.5 * x), max(0.3 * e.g, (hub + h * e.y) * (0.45 + 0.55 * min(1, (t - STEHT) / 1.7)) - 0.75 * h * x * x - 0.1 * h * x), -pv + e.zt * l + 0.2 * l * x) end
			elseif da and nach < 1.5 then
				x = nach
				pp = V(e.v.X * 0.4 * s, 0, e.v.Z * 0.25 * s) + e.v * s * nach * 0.9 - V(0, 2.9 * s * nach * nach, 0)
				pp = V(pp.X, max(pp.Y, 0.3 * e.g), pp.Z)
			end
			if pp then
				local b = stage * C(pp) * A(e.dreh.X * x, e.dreh.Y * x, e.dreh.Z * x)
				local alpha = if da then ease(nach, 1.05, 1.5) else 0
				e.a.p.CFrame, e.a.p.Transparency = b, alpha
				if e.b then e.b.p.CFrame, e.b.p.Transparency = b * C(0, e.g * 0.42, 0), alpha end
			else parken(e.a) if e.b then parken(e.b) end end
		end

		-- ---------- Einschlag ----------
		if da then
			local weg = ease(t, HAND + 0.2, M.Duration - 0.15)
			zeig(risse, stage * C(0, 0.16, 0) * FLACH, 3.4 * s * ease(nach, -0.05, 0.1), 3.4 * s * ease(nach, -0.05, 0.1), (1 - weg) * (0.85 + 0.15 * sin(t * 6)))
			for i, o in druck do
				local x = clamp((nach - 0.12 * (i - 1)) / 0.75, 0, 1)
				local g = 11 * s * (1 - (1 - x) ^ 2.4)
				zeig(o, stage * C(0, 0.35, 0) * FLACH, g, g, if x > 0 and x < 1 then 1 - x * x else 0)
			end
			zeig(hinten, C(welt(0, hub + 0.5 * h, -0.6 * l - 0.5)) * zu, 4.2 * s, 4.2 * s, 0.75 * (1 - weg) * ease(nach, 0, 0.05))
			for i, o in sonne do zeig(o, senk(welt((i - 1.5) * 0.5 * s, 2.1 * s, -0.9 * l - 0.4 * s - i)) * A(0, 0, (i - 1.5) * 0.16), (2.6 + 0.8 * i) * s, 4.4 * s, (0.42 + 0.06 * sin(t * 2 + i)) * ease(nach, 0.1, 0.5) * (1 - weg)) end
			for i, o in wand do
				local x = clamp(nach / 1.4, 0, 1)
				local r = s * (0.6 + 2.2 * (1 - (1 - x) ^ 2))
				local wi = pi / 2 + (i - 2.5) * 0.85
				local b = s * (2.2 + 1.4 * x)
				zeig(o, senk(welt(cos(wi) * r * 1.3, b * 0.15, -sin(wi) * r * 0.5 - 0.3 * l)), b * (if i % 2 == 0 then -1 else 1), b * 0.38, 0.95 * ease(nach, 0.01, 0.07) * (1 - ease(nach, 0.7, 1.5)))
			end
			for i, o in staub do
				local seite = if i % 2 == 0 then 1 else -1
				local x = clamp(nach / 1, 0, 1)
				local v = 1 - (1 - x) ^ 2
				local g = s * (0.55 + 0.7 * v)
				zeig(o, senk(welt(seite * (0.55 + (0.7 + 0.25 * i) * v) * s, 0.35 * g, (0.5 - 0.25 * (i // 2)) * s)), g * seite, g * 0.93, 0.9 * ease(nach, 0, 0.05) * (1 - ease(nach, 0.35, 1)))
			end
			for i, o in jets do local x = clamp(nach / 0.7, 0, 1) zeig(o, senk(welt((i * 2 - 3) * (0.62 + 0.2 * x) * s, 0.75 * s, -0.3 * l)), 0.95 * s, 1.9 * s * ease(x, -0.1, 0.4), 1 - ease(x, 0.35, 1)) end
			if nach < 0.45 then tempo.dran = true local g = 1.15 + 1.2 * nach Tl.schirm(tempo, cf, fov, seiten, 3, 1.35 * max(1, seiten / 1.35) * g / seiten, max(1, seiten / 1.35) * g, 0.8 * (1 - ease(nach, 0.12, 0.45))) end

			-- Kueken: fliegt auf uns zu, klatscht an die Scheibe, rutscht herunter
			local tiefe = 1.3
			local bh = tf * tiefe -- Bildhoehe dort
			local gs = 0.36 * bh * min(1, 1.25 * seiten)
			local xs = -0.46 * clamp((seiten - 0.9) / 0.88, 0, 1)
			local fl = clamp(nach / (KLATSCH - EIN), 0, 1)
			local n = t - KLATSCH
			local rutsch = clamp((t - RUTSCH) / 1.25, 0, 1)
			local ruckelt = rutsch + 0.035 * sin(rutsch * 22) * (1 - rutsch)
			local ys = -0.34 - 0.95 * ruckelt ^ 1.5 -- Fuesse, in Bildhoehen
			if t < KLATSCH then
				local a0 = stage * C(0.2 * k, 0.6 * k, 0.5 * l + 1.2 * k)
				local b0 = cf * C(xs * bh, (-0.34 + 0.55 * 0.6) * bh, -tiefe - 0.3 * gs)
				local po = a0.Position:Lerp(b0.Position, fl ^ 1.5) + V(0, 0.9 * k * sin(pi * fl), 0)
				local g = u + (gs - u) * fl ^ 1.5
				kueken(C(po) * zu * A(-fl * 2 * pi * 1.5 + pi * 3, 0, 0.5 * (1 - fl)) * C(0, -0.8 * g, 0), g, Vector3.one, { auf = 1, pg = 0.6, fl = 0.8 + 0.5 * sin(t * 40), fr = 0.8 - 0.5 * sin(t * 40), beinL = sin(t * 31), beinR = -sin(t * 31), agL = 1.1, agR = 1.1 })
				lampe.CFrame, licht.Brightness = cf * C(0, 0.3, 0.2), 1.1
				-- umgestuelpter Schirm fliegt daneben weg
				local sp = V(0.9 * k, 1.2 * k, 0.5 * l + k) + V(0.9 * s, 1.5 * s, 0.4 * s) * nach - V(0, 1.6 * s * nach * nach, 0)
				schirmSetz(stage * C(sp) * A(nach * 7, nach * 4, nach * 5), u * 1.05, true)
			else
				for _, e in schirm do parken(e) end
				if rutsch < 1 then
					local platt = -0.26 * exp(-10 * n) * cos(26 * n)
					lampe.CFrame, licht.Brightness = cf * C(0, 0.3, 0.2), 1.1
					local blinz = schlag(t, KLATSCH + 0.42, 0.04, 0.09)
					kueken(cf * C(xs * bh, ys * bh, -tiefe) * A(0, 0, 0.09 - 0.1 * rutsch), gs, V(1.14 - platt, 0.96 + platt, 0.3), { fl = 0.5 + 0.12 * rutsch, fr = 0.42 + 0.2 * rutsch, beinL = 0, beinR = 0, sitz = 0, agL = 1.22, agR = 0.86, px = 0.3, py = 0.2 - 0.9 * rutsch, pg = 0.85, zu = max(0.2, blinz), brau = 0.16, kipp = 0, schopf = 0, auf = 0.12 })
				else kuekenWeg() end
			end
			local sx = 0.5 + xs / seiten
			if n > 0.1 then
				local start, jetztY = 0.5 + 0.34 - 0.36 * 1.72 * min(1, 1.25 * seiten), 0.5 - ys - 0.36 * 1.68 * min(1, 1.25 * seiten)
				Tl.setz(schmier, sx, (start + jetztY) / 2, 0.42 * min(1, 1.25 * seiten) / seiten, max(0.01, jetztY - start), 0, if jetztY - start > 0.015 then 0.8 * (1 - ease(t, HAND + 0.7, M.Duration - 0.1)) else 0)
				for i, e in federn do
					local a = 0.95 * ease(n, 0.1, 0.16) * (1 - ease(t, HAND + 0.6, M.Duration - 0.1))
					Tl.setz(e.b, sx + (e.x * (0.5 + 0.5 * ease(n, 0, 0.35)) + 0.035 * sin(n * 3.2 + i)) / max(1, seiten) * 1.5, 0.52 + e.y * ease(n, 0, 0.3) + 0.13 * n, e.g * 0.84 / seiten, e.g, 26 * sin(n * 3.2 + i + 0.8) + 40 * i, a)
				end
			end
		end

		for _, o in flaechen do if not o.dran then Tl.zeig(o, WEG, 1, 1, 0) end end
		if t < PLOPP then -- Bilder der Anzeige einmal fast unsichtbar zeichnen
			Tl.setz(schmier, 0.5, 0.5, 0.05, 0.05, 0, 0.015)
			for i, e in federn do Tl.setz(e.b, 0.2 * i, 0.4, 0.05, 0.05, 0, 0.015) end
		elseif t < EIN then Tl.setz(schmier, 0, 0, 0, 0, 0, 0) for _, e in federn do Tl.setz(e.b, 0, 0, 0, 0, 0, 0) end end
		-- ---------- Licht der Schnitte, Kinobalken ----------
		local farbe, b = if wenig or ruhig then rgb(60, 40, 100) else rgb(240, 232, 255), 0
		for i, z in ZUCK do b = max(b, ({ 0.25, 0.28, 0.5 })[i] * schlag(t, z, 0.02, 0.12)) end
		b = max(b, 0.95 * schlag(t, EIN, 0.04, 0.28))
		local schwarz = max(schlag(t, BLITZ, 0.03, 0.08), 0.9 * schlag(t, NAH, 0, 0.08), 0.9 * schlag(t, PANIK, 0, 0.08), 0.95 * schlag(t, OBEN, 0, 0.12), 0.9 * schlag(t, UNTEN, 0, 0.08))
		if schwarz > b then farbe, b = rgb(6, 4, 14), schwarz end
		Tl.blitz(farbe, b, 300)
		Tl.balken(seiten, ease(t, 0, 0.4) * (1 - ease(t, HAND, HAND + 0.4)))
	end
	return self
end
return M
