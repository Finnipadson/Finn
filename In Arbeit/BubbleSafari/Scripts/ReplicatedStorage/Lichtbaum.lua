-- Bubble Safari: Lichtbaum (ModuleScript). Die grosse Kulisse von DIVINE BREATH, nur beim eigenen Spieler (Regie: Divine.eigen + Buehne). Rein optisch, an der Map wird nichts veraendert.
--   Samenblase schwebt ins Gras | goldene Wurzeln rasen durchs Tal | ein Baum bricht hervor, sein Ast hebt die Figur durch die Wolken | Blueten gehen auf, Lichtfaeden laufen in die Blase | Blueten-Sturm, zurueck auf dem Steg, der Baum wird zu Licht.
-- Bilder UI/lichtbaum_bauen.py, Modelle Blender/_Skripte/szene_lichtbaum.py (ReplicatedStorage.SzenenModelle.Lichtbaum). Zeiten: z = Divine.T, echte Sekunden ab lauf.start. Raeumt sich selbst auf, auch wenn die Figur mitten drin verschwindet.
-- Achsen der Modelle in Roblox: Spitze des Astes und Blickrichtung der Figur = -X, Kameraseite = -Z. Attribut "Mitte" = Mitte des Kastens im Modell.
local RunService, UIS = game:GetService("RunService"), game:GetService("UserInputService")
local RS = script.Parent
local T = require(RS:WaitForChild("SzenenTeile"))
local Buehne = require(RS:WaitForChild("Buehne"))
local Weltall = require(RS:WaitForChild("Weltall")) -- freie Sicht und Licht der Welt
local V, C, W, rgb = Vector3.new, CFrame.new, CFrame.Angles, Color3.fromRGB
local ease, feder, pi2, rad = T.ease, T.feder, math.pi * 2, math.rad
local GOLD, HELL, ROSA = rgb(255, 205, 96), rgb(255, 244, 214), rgb(255, 190, 220)
local HOCH = Vector3.yAxis
local M = {}
M.BILD = { bluete = "rbxassetid://131886115641605", blatt = "rbxassetid://140597300471345", petal = "rbxassetid://106783351727614", samen = "rbxassetid://88880093083466", faden = "rbxassetid://137902744249763", wurzel = "rbxassetid://82545208350315",
	wolke1 = "rbxassetid://97907709586264", wolke3 = "rbxassetid://100561964127071", bank = "rbxassetid://126761816225783", himmel = "rbxassetid://126523298911241",
	schein = "rbxassetid://80808897877359", welle = "rbxassetid://116871620573416", goldring = "rbxassetid://118862207810352", blasenrand = "rbxassetid://114099645741781", blaseninnen = "rbxassetid://84002916288522", streifen = "rbxassetid://116882671825562" }
M.HAUT = { "rbxassetid://135594174637626", "rbxassetid://130923418103751" } -- Bilder auf den Modellen
local BLUTEN = { { 2.9, 3.1, -2.2 }, { -6.2, 3.8, -5.2 }, { 2.8, 1.7, 1 }, { -2.6, 4.3, -5.4 }, { -6, 3.7, -6.9 }, { 3.7, 1.5, -2.6 }, { -3.8, 2.8, -0.7 }, { 6.2, 2.9, -4.7 }, { -3.7, 1.7, -0.7 }, { 5.3, 2.6, -5.6 }, { -8.7, 3, -1.5 }, { -2.1, 2.3, -9.5 }, { -2.7, 2.5, -6 }, { -6.5, 3.2, -1.9 }, { -1.5, 2.8, 1.9 }, { 2.5, 1.4, -3.5 }, { -9.9, 2.5, -2.1 }, { 4.3, 1.9, 0.8 }, { 0.2, 2.4, -10.5 }, { 3.2, 2.4, -1.5 }, { -1.9, 2.8, -1.5 }, { 9.5, 2.4, -4.9 }, { 1, 2.5, 2.1 }, { 8, 4.7, 3.1 }, { -10.7, 2, -2.2 }, { 1.3, 2.8, -7.1 }, { -3.7, 4.2, -4.7 }, { 3.5, 2.2, -0.5 }, { -10, 2.4, -1.1 }, { -1.9, 0.9, -3.7 }, { 9.1, 3, -7.9 }, { -6.8, 1.9, -4.1 }, { -7.7, 2.3, -2.7 }, { -4.3, 4.3, 3.1 }, { 7.3, 4, 0.5 }, { -0.4, 2.6, -7.2 }, { 4.1, 2, 3.1 }, { -7.5, 3.9, 1.8 }, { -0.6, 2.7, -4.5 }, { -5.2, 3.4, -2.5 }, { 0.6, 2.6, -6.3 }, { 4, 4.1, 2.7 }, { -7.6, 3, -0.7 }, { 3.8, 2.8, -4.8 }, { 1.2, 3.3, -4.1 }, { -6.7, 2.5, -0.7 }, { 3.9, 4.3, -6.8 }, { -1, 2.5, -6.5 }, { 2.4, 2.6, 2.9 }, { -4.7, 4.3, -4.1 }, { -0.7, 2.9, -9.9 }, { 3.5, 1.6, 2.2 }, { 1.9, 2.4, 0.9 }, { -4.9, 2.1, -2.4 }, { 2.4, 3.6, -7.8 }, { -4.5, 2.9, -1.8 }, { 1.1, 2.1, -4.2 }, { 1.3, 1.8, -3.2 }, { -2.8, 2.8, -0.9 }, { 5.2, 2.7, -4.5 }, { 4.6, 4.3, 1.8 }, { -7.9, 4, 2.8 }, { 8.2, 4.1, 0.1 }, { -3.8, 4.1, -3.3 }, { -5.6, 4.6, 0.6 }, { 3.4, 3, -6.8 }, { 7, 2.8, -6 }, { 0.3, 1.9, -3.1 }, { -1.6, 3.1, -3.5 }, { 7, 4.1, 2.6 }, { -10.1, 2.2, 0 }, { 8.6, 3.1, 3 }, { 7.9, 2.3, -5.7 }, { -3.8, 2.6, -5.8 }, { 5.8, 4.3, 0.7 }, { 6.6, 2.8, 3 }, { -2.7, 2.4, -7.1 }, { 7.8, 3.4, -0.9 }, { 4.6, 3.1, -6.8 }, { -3.5, 2.9, 2.3 } } -- Ansatzpunkte in der Krone (in Stammradien)

function M.laden()
	local l = {}
	for _, id in M.BILD do table.insert(l, id) end
	for _, id in M.HAUT do table.insert(l, id) end
	T.halten(l)
	local modelle = RS:WaitForChild("SzenenModelle"):WaitForChild("Lichtbaum")
	pcall(function() game:GetService("ContentProvider"):PreloadAsync({ modelle }) end)
	pcall(function() game:GetService("ContentProvider"):PreloadAsync(l) end)
end

-- ---------- Modelle ----------
local GANG = 5.5 -- Hoehe eines Stammstuecks = eine volle Drehung
local function modell(name, ordner)
	local p = RS.SzenenModelle.Lichtbaum[name]:Clone()
	local m = { p = p, haut = p:FindFirstChildOfClass("SurfaceAppearance"), form = p.Size, mitte = p:GetAttribute("Mitte"), g = V(0.05, 0.05, 0.05), da = false }
	p.CFrame, p.Size, p.Parent = T.WEG, m.form * 0.05, ordner
	return m
end
local function weg(m) if m.da then m.da = false m.p.CFrame = T.WEG end end
-- cf = Ursprung des Modells, g = Groesse (Zahl oder Vector3)
local function setz(m, cf, g)
	if type(g) == "number" then g = V(g, g, g) end
	if g.X < 0.02 then weg(m) return end
	m.da = true
	if not g:FuzzyEq(m.g, 0.002) then m.g = g m.p.Size = m.form * g end
	m.p.CFrame = cf * C(m.mitte * g)
end
M.modell, M.setz, M.weg = modell, setz, weg

-- Kleiner Baum fuer Mitspieler: gibt setzen(x) zurueck, x = 0..1 gewachsen. cf = Fuss, g = Stammradius
function M.klein(ordner, cf, g)
	local stamm, fuss, krone, laub, laub2 = { modell("Stamm", ordner), modell("Stamm", ordner) }, modell("Fuss", ordner), modell("Krone", ordner), modell("KroneLaub", ordner), modell("KroneLaub2", ordner)
	local blueten = {}
	for i = 1, 26 do blueten[i] = modell("Bluete", ordner) end
	return function(x)
		if x <= 0.01 then
			for _, l in { stamm, { fuss, krone, laub, laub2 }, blueten } do for _, m in l do weg(m) end end
			return
		end
		local hoch = GANG * 2 * g * (0.2 + 0.8 * x)
		setz(fuss, cf, g * math.min(1, x * 1.6))
		for i, m in stamm do setz(m, cf * C(0, (i - 1) * hoch / 2, 0), V(g, hoch / 2 / GANG, g) * (if x < 0.3 then V(x / 0.3, 1, x / 0.3) else V(1, 1, 1))) end
		local oben = cf * C(0, hoch, 0)
		local kg = g * ease(x, 0.35, 0.9)
		for _, m in { krone, laub, laub2 } do setz(m, oben, kg) end
		for i, m in blueten do
			local b = BLUTEN[i * 3]
			setz(m, oben * C(V(b[1], b[2] + 0.1, b[3]) * kg) * W(rad(20) * math.sin(i), i, rad(20) * math.cos(i * 2)), kg * 0.5 * ease(x, 0.8, 1))
		end
	end
end

-- ---------- Grosse Szene ----------
-- o = { hrp, cam, ordner, start = lauf.start, hebung = function() -> Studs, mitte = function() -> Ort der Blase oder nil, Durchmesser, mund = function() -> Ort des Rings }, z = Divine.T
M.VORAUS = 26 -- so weit vor der Figur steht der Baum
local R = 6 -- Stammradius in Studs
local STUECK = GANG * R
function M.neu(o, z)
	local hrp, cam = o.hrp, o.cam
	local wenig = Buehne.wenigBlitz()
	local viel = if UIS.TouchEnabled then 0.6 else 1
	local vorne, rechts = hrp.CFrame.LookVector, hrp.CFrame.RightVector
	local fuss = V(hrp.Position.X, hrp.Position.Y - 2.95, hrp.Position.Z)
	local rng = Random.new()
	local w = {}
	local s = T.neu("Lichtbaum", o.ordner, M.BILD)
	local strahlen = RaycastParams.new()
	strahlen.FilterDescendantsInstances = { hrp.Parent, o.ordner }
	local function boden(ort)
		local r = workspace:Raycast(V(ort.X, fuss.Y + 26, ort.Z), V(0, -60, 0), strahlen)
		return if r then r.Position.Y else fuss.Y - 3
	end
	local function mod(name) return modell(name, s.ordner) end
	local function raum(ort, blick) return CFrame.lookAlong(ort, blick) * W(0, -math.pi / 2, 0) end -- -X zeigt in Blickrichtung
	local S = fuss + vorne * M.VORAUS
	S = V(S.X, boden(S), S.Z)
	local S2 = fuss + vorne * 50 -- Baum am Ende, kleiner
	S2 = V(S2.X, boden(S2), S2.Z)

	-- warten winzig im Koerper der Figur: was die Kamera nicht sieht, laedt Roblox nicht, sonst sind sie zuerst weiss
	local wartend = {}
	for _, p in RS.SzenenModelle.Lichtbaum:GetChildren() do
		local k = p:Clone()
		k.Size *= 0.5 / math.max(k.Size.X, k.Size.Y, k.Size.Z)
		k.Parent = s.ordner
		table.insert(wartend, k)
	end

	-- ---------- Bausteine ----------
	local anker = s.teil("Anker", Color3.new())
	anker.Size, anker.CFrame = V(0.1, 0.1, 0.1), CFrame.identity
	local function band(bild, props)
		local a0, a1, b = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
		b.Attachment0, b.Attachment1, b.Texture, b.TextureMode, b.TextureLength, b.TextureSpeed = a0, a1, M.BILD[bild], Enum.TextureMode.Stretch, 1, 0
		b.FaceCamera, b.Segments, b.LightInfluence, b.LightEmission, b.Brightness, b.Enabled = true, 1, 0, 0.7, 1.4, false
		for k, v in props do (b :: any)[k] = v end
		a0.Parent, a1.Parent, b.Parent = anker, anker, anker
		return { a0 = a0, a1 = a1, b = b, s = -1, id = M.BILD[bild] }
	end
	local function zieh(k, p, q, b0, b1, alpha, v0, v1)
		local an = alpha > 0.012 and s.bereit(k.id)
		if k.b.Enabled ~= an then k.b.Enabled = an end
		if not an then return end
		if v0 then
			k.a0.CFrame, k.a1.CFrame = CFrame.lookAlong(p, v0) * W(0, rad(90), 0), CFrame.lookAlong(q, v1) * W(0, rad(90), 0)
			k.b.CurveSize0, k.b.CurveSize1 = v0.Magnitude, v1.Magnitude
		else k.a0.Position, k.a1.Position = p, q end
		k.b.Width0, k.b.Width1 = b0, b1
		if math.abs(k.s - alpha) > 0.01 then
			k.s = alpha
			local x = 1 - math.min(alpha, 1)
			k.b.Transparency = if k.weich then NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.15, x), NumberSequenceKeypoint.new(0.85, x), NumberSequenceKeypoint.new(1, 1) }) else NumberSequence.new(x)
		end
	end
	-- Bild, das zur Kamera schaut
	local cf = cam.CFrame
	local function zeig(k, ort, breit, hoch, alpha, dreh)
		if alpha <= 0.01 then s.zeig(k, T.WEG, 1, 1, 0) return end
		s.zeig(k, CFrame.lookAlong(ort, cf.LookVector, cf.UpVector) * W(0, 0, dreh or 0), breit, hoch, alpha)
	end

	-- Samen
	local samen, samenhof, stern, stern2 = s.flaeche("samen", nil, 0.3, 1.5), s.flaeche("schein", GOLD, 1, 1.4), s.flaeche("schein", HELL, 1, 2.4), s.flaeche("schein", HELL, 1, 2.4)
	local auf = { s.flaeche("welle", GOLD, 0.8, 1.8), s.flaeche("welle", GOLD, 0.8, 2), s.flaeche("welle", HELL, 0.8, 1.5) }

	-- Wurzeln: Ketten aus kurzen Stuecken, die dem Boden folgen
	local wurzeln, stellen = {}, {}
	local function wurzel(ort, win, lang, breit, ab, tiefe)
		local k = { ab = ab, st = {}, breit = breit, lang = 0 }
		local p = ort
		local n = math.max(2, math.floor(lang / 3.4))
		local bieg = 0
		for i = 1, n do
			bieg = bieg * 0.6 + rng:NextNumber(-0.34, 0.34)
			win += bieg
			local q = p + (vorne * math.cos(win) + rechts * math.sin(win)) * 3.4
			if math.abs((q - fuss):Dot(rechts)) > 46 then break end
			q = V(q.X, boden(q), q.Z)
			if math.abs(q.Y - p.Y) > 2.6 or (q - fuss):Dot(vorne) < 9 and math.abs((q - fuss):Dot(rechts)) < 17 then break end -- nicht an Waenden und am Steg hoch
			local u0, u1 = (i - 1) / n, i / n
			table.insert(k.st, { b = band("wurzel", { LightEmission = 0.8, Brightness = 3.4, Color = ColorSequence.new(rgb(255, 214, 120)) }), p = p + HOCH * 0.7, q = q + HOCH * 0.7, b0 = breit * (1 - 0.7 * u0), b1 = breit * (1 - 0.7 * u1), ab = k.lang })
			k.lang += (q - p).Magnitude
			p = q
			table.insert(stellen, { ort = q, zeit = ab + k.lang / 62 })
			if tiefe == 0 and i > 2 and i % 4 == 0 and rng:NextNumber() < 0.75 * viel then wurzel(q, win + rng:NextNumber(0.5, 1) * (if i % 8 == 0 then 1 else -1), lang * (1 - i / n) * 0.7, breit * 0.6, ab + k.lang / 62, 1) end
		end
		table.insert(wurzeln, k)
	end
	for i = 1, math.ceil(14 * viel) do wurzel(S, i / math.ceil(14 * viel) * pi2 + rng:NextNumber(-0.15, 0.15), rng:NextNumber(38, 64), rng:NextNumber(2.4, 3.8), z.wurzel, 0) end
	local wiese = {} -- Blueten, die entlang der Wurzeln aufspringen
	for i = 1, math.ceil(34 * viel) do
		local q = stellen[rng:NextInteger(1, #stellen)]
		wiese[i] = { mod("Bluete"), ort = q.ort + V(rng:NextNumber(-1.5, 1.5), 0.5, rng:NextNumber(-1.5, 1.5)), zeit = q.zeit + rng:NextNumber(0.05, 0.3), g = rng:NextNumber(0.9, 1.8), lage = W(rng:NextNumber(-0.5, 0.5), rng:NextNumber(0, 6), rng:NextNumber(-0.5, 0.5)) }
	end
	local brocken = {} -- Erde, die hochfliegt, wenn der Baum durchbricht
	for i = 1, math.ceil(26 * viel) do
		local b = s.teil("Erde", if i % 3 == 0 then rgb(106, 72, 48) else rgb(92, 190, 84))
		b.Material, b.Size = Enum.Material.SmoothPlastic, Vector3.one * rng:NextNumber(0.5, 1.5)
		local q = rng:NextNumber(0, pi2)
		brocken[i] = { b, v = V(math.cos(q) * rng:NextNumber(8, 20), rng:NextNumber(26, 52), math.sin(q) * rng:NextNumber(8, 20)), ort = S + V(math.cos(q), 0, math.sin(q)) * 5, achse = rng:NextUnitVector(), dreh = rng:NextNumber(2, 7) }
	end

	-- Stamm: feste Stuecke uebereinander, zwei bewegte (kaum duenner) schrauben sich mit der Spitze hoch
	local fussteil, spitze, schraube = mod("Fuss"), mod("Spitze"), { mod("Stamm"), mod("Stamm") }
	local staemme, zweige = {}, {}
	for i = 1, 16 do staemme[i] = mod("Stamm") end
	for i = 1, 11 do zweige[i] = { mod("Zweig"), h = 26 + i * 37, w = i * 2.3 + 1.2, g = rng:NextNumber(0.9, 1.25) } end
	local ast, astlaub = mod("Ast"), mod("AstLaub")
	local ring = {} -- Wolkenkranz, durch den der Ast steigt
	for i = 1, math.ceil(22 * viel) do
		local q = i * 2.4
		ring[i] = { s.flaeche(if i % 2 == 0 then "wolke1" else "wolke3", nil, 0.1, 1.15), ort = V(math.cos(q), 0, math.sin(q)) * (16 + 4.2 * i) + HOCH * rng:NextNumber(225, 300), g = rng:NextNumber(34, 62) }
	end
	local rand = {} -- Wolkenmeer um das Tal: von oben sieht man sonst den Rand der Welt
	for i = 1, math.ceil(52 * viel) do
		local seite = if i % 2 == 0 then 1 else -1
		rand[i] = { s.flaeche(if i % 3 == 0 then "wolke3" else "wolke1", nil, 0.1, 1.1), ort = S + rechts * seite * (58 + 74 * (i % 3) + rng:NextNumber(-10, 10)) + vorne * ((i // 2) / (26 * viel) * 900 - 130) + HOCH * (if i % 3 == 0 then 78 else 92 + 8 * (i % 4)), g = rng:NextNumber(140, 200) }
	end
	local wind = {}
	for i = 1, math.ceil(18 * viel) do wind[i] = { band("streifen", { LightEmission = 1, Brightness = 1.2, Color = ColorSequence.new(HELL, GOLD) }), w = i * 2.4, r = rng:NextNumber(5, 15), ab = rng:NextNumber(), v = rng:NextNumber(1.1, 1.8) } wind[i][1].weich = true end

	-- ueber den Wolken
	local krone = { mod("Krone"), mod("KroneLaub"), mod("KroneLaub2") }
	local blueten = {}
	for i = 1, math.ceil(#BLUTEN * viel) do
		local b = BLUTEN[i]
		blueten[i] = { mod("Bluete"), ort = V(b[1], b[2] + 0.12, b[3]), g = rng:NextNumber(0.5, 0.82), lage = W(rng:NextNumber(-0.7, 0.7), rng:NextNumber(0, 6), rng:NextNumber(-0.7, 0.7)), zeit = z.bluehen + 0.055 * (b[1] + 11) + rng:NextNumber(0, 0.12) }
	end
	local himmel, sonne = s.flaeche("himmel", nil, 0, 1), s.flaeche("schein", rgb(255, 224, 170), 1, 1.3)
	local baenke = {}
	for i, k in { { 300, -66, 300, 0.9 }, { 220, -60, 230, -1.4 }, { 150, -56, 170, 2 } } do for j = -2, 2 do table.insert(baenke, { s.flaeche("bank", nil, 0, 1.15), weit = k[1] - (j % 2) * 4, tief = k[2] - (j % 2) * 3, breit = k[3], v = k[4], j = j + 0.37 * i, um = (i + j) % 2 == 0 }) end end
	local nebel = {} -- Wolken am Stamm
	for i = 1, 9 do nebel[i] = { s.flaeche(if i % 2 == 0 then "wolke1" else "wolke3", nil, 0, 1.05), x = (i - 5) * 19 + rng:NextNumber(-5, 5), y = -47 - 5 * (i % 3), t = if i % 2 == 0 then 14 else -16, g = rng:NextNumber(46, 66), p = rng:NextNumber(0, 6) } end
	local faeden = {}
	local zahl = math.ceil(24 * viel)
	for i = 1, zahl do faeden[i] = { band("faden", { LightEmission = 0.9, Brightness = 2.2, Segments = 18 }), s.flaeche("schein", HELL, 1, 2.4), b = blueten[math.ceil(i / zahl * #blueten)], p = rng:NextNumber(), q = rng:NextUnitVector(), ab = z.puste - 0.1 + 0.5 * i / zahl, br = rng:NextNumber(0.5, 1) } end

	-- Blueten- und Goldblaetter: schweben, werden zum Sturm
	local flug = {}
	for i = 1, math.floor(64 * viel) do
		flug[i] = { s.flaeche(if i % 4 == 0 then "blatt" else "petal", nil, 0.1, 1.15), a = V(rng:NextNumber(-1, 1), rng:NextNumber(-1, 1), rng:NextNumber(-1, 1)), g = rng:NextNumber(0.7, 1.4), p = rng:NextNumber(0, 6), v = rng:NextNumber(0.6, 1.3), ab = rng:NextNumber() }
	end
	local stoss = { s.flaeche("welle", HELL, 0.8, 2), s.flaeche("welle", ROSA, 0.8, 1.8), s.flaeche("welle", GOLD, 0.8, 2), s.flaeche("welle", GOLD, 0.8, 1.5) }
	local lampe = s.teil("Lampe", GOLD)
	lampe.Size = V(0.1, 0.1, 0.1)
	local licht = Instance.new("PointLight")
	licht.Color, licht.Range, licht.Brightness, licht.Parent = rgb(255, 204, 120), 60, 0, lampe

	local abend = Weltall.licht({ hell = 0.12, draussen = rgb(66, 56, 124), innen = rgb(34, 28, 74), luft = rgb(70, 50, 120), dunst = rgb(44, 30, 84), blitz = { 1.4, rgb(255, 226, 176), rgb(226, 180, 130) } })
	local droben = Weltall.licht({ hell = 1.1, draussen = rgb(176, 138, 158), innen = rgb(140, 104, 128), luft = rgb(255, 200, 170), dunst = rgb(240, 160, 150), blitz = { 1.2, rgb(255, 236, 206), rgb(236, 196, 160) } })
	local freieSicht = Weltall.freieSicht(true)
	local name = "Lichtbaum"
	function w.weg()
		if w.fertig then return end
		w.fertig = true
		RunService:UnbindFromRenderStep(name)
		droben(0, 0)
		abend(0, 0)
		freieSicht(0)
		s.weg()
	end

	-- ---------- Ablauf ----------
	local los
	local wolken0 = rng:NextNumber(0, 6)
	local alt = -1
	local function alleWeg(...) for _, l in { ... } do for _, m in l do weg(if m.p and m.form then m else m[1]) end end end
	local function schritt()
		local t = os.clock() - o.start
		local a, b = t - z.flug, t - z.knall
		if not hrp.Parent or a > 0.9 then w.weg() return end
		cf = cam.CFrame
		local fov, g = cam.FieldOfView, cam.ViewportSize
		local seiten = g.X / g.Y
		s.vorladen = cf
		local L = o.hebung()
		local P = fuss + HOCH * L -- hier steht die Figur
		local mitte, D = o.mitte()
		if a < 0 and mitte then los = mitte else mitte = los or P + vorne * 6 + HOCH * 3 end
		local mund = o.mund()
		local drin = t >= z.oben and t < z.zurueck -- ueber den Wolken
		local akt = if t < z.oben then 1 elseif drin then 2 else 3
		local hell = if b >= 0 then math.exp(-b * 3) else 0
		if akt ~= alt then -- Schnitt: alles wegraeumen, was im neuen Bild nicht vorkommt
			alt = akt
			local leucht = ({ 2, 0.75, 2.2 })[akt] -- im dunklen Tal leuchtet der Baum staerker als oben in der Sonne
			for _, l in { { fussteil, spitze, ast, astlaub }, schraube, staemme, krone } do for _, m in l do m.haut.EmissiveStrength = leucht end end
			for _, l in { zweige, blueten, wiese } do for _, m in l do m[1].haut.EmissiveStrength = leucht * 0.8 end end
			alleWeg({ fussteil, spitze, ast, astlaub }, schraube, staemme, zweige, krone, blueten, wiese)
			if akt > 1 then for _, k in brocken do k[1].Transparency = 1 end for _, k in wartend do k:Destroy() end wartend = {} end
		end
		for _, k in wartend do k.CFrame = hrp.CFrame end

		-- Licht und freie Sicht
		if drin then abend(0, 0) droben(1, hell * (if wenig then 0.25 else 1))
		else
			droben(0, 0)
			abend(if akt == 1 then ease(t, z.samen, z.boden) else 1 - ease(t, z.zurueck + 0.3, z.ende), 0)
		end
		freieSicht(ease(t, z.wurzel, z.wurzel + 0.4) * (1 - ease(t, z.ende - 0.2, z.flug)))

		-- Samenblase: loest sich vom Ring, taumelt ins Gras
		local fl = ease(t, z.samen, z.boden)
		local von = V(fuss.X, hrp.Position.Y + 1.3, fuss.Z) + vorne * 1.6
		local sort = von:Lerp(S + HOCH * 0.5, fl) + HOCH * (3.4 * math.sin(math.pi * fl) + 0.5 * math.sin(t * 5) * (1 - fl)) + rechts * (1.6 * math.sin(t * 2.6) * math.sin(math.pi * fl))
		local sda = ease(t, z.samen - 0.15, z.samen) * (if t < z.wurzel then 1 else 0)
		local sg = (1.5 + 2 * fl) * (1 + 0.05 * math.sin(t * 14))
		zeig(samen, sort, sg, sg, sda, 0.25 * math.sin(t * 3))
		zeig(samenhof, sort - cf.LookVector * 3, sg * 3.4, sg * 3.4, 0.4 * sda * (0.7 + 0.3 * math.sin(t * 9)))
		local kurz = math.exp(-((t - z.wurzel - 0.03) / 0.16) ^ 2)
		local hell0 = (if wenig then 0.3 else 0.85) * kurz
		s.zeig(stern, C(S + HOCH * 0.7) * W(-math.pi / 2, 0, 0), 44 * kurz, 44 * kurz, hell0) -- liegt am Boden
		zeig(stern2, S + HOCH * 1, 20 * kurz, 20 * kurz, hell0) -- steht im Lichtfleck, darum sieht man keine Kante
		for i, k in auf do
			local x = math.clamp((t - z.wurzel - 0.07 * (i - 1)) / 1, 0, 1)
			local d = 90 * (1 - (1 - x) ^ 2.4)
			s.zeig(k, C(S + HOCH * (0.8 + 0.1 * i)) * W(-math.pi / 2, 0, t), d, d, if x > 0 and akt == 1 then 0.2 * (1 - x) ^ 1.5 else 0)
		end

		-- Wurzeln
		local wd = if drin then 0 elseif akt == 1 then 1 else 1 - ease(t, z.ende - 0.7, z.ende + 0.3)
		local puls = 0.86 + 0.14 * math.sin(t * 6)
		for _, k in wurzeln do
			local kopf = (t - k.ab) * 62
			for i, e in k.st do
				local l = (e.q - e.p).Magnitude
				local x = math.clamp((kopf - e.ab) / l, 0, 1)
				if x <= 0 or wd <= 0 then
					if e.b.b.Enabled then e.b.b.Enabled = false end
					continue
				end
				if x < 1 or e.x ~= 1 or math.abs(e.b.s - wd * puls) > 0.03 then
					zieh(e.b, e.p, e.p:Lerp(e.q, x), e.b0, e.b0 + (e.b1 - e.b0) * x, wd * puls)
					e.x = if e.b.b.Enabled then x else 0
				end
			end
		end
		if not drin then
			for _, k in wiese do
				local x = feder(t, k.zeit, 0.5) * (1 - ease(t, z.ende - 0.5, z.ende + 0.2))
				setz(k[1], C(k.ort + HOCH * 0.3 * math.sin(t * 2 + k.g * 9) * 0.3) * k.lage, k.g * x)
			end
		end

		if akt == 1 then
			-- Baum bricht durch und waechst
			local x = t - z.stamm
			local H = if x <= 0 then -40 else 74 * (1 - (1 - math.min(x / 0.9, 1)) ^ 2.2) + L
			if x > -0.1 then
				setz(fussteil, C(S - HOCH * 14 * (1 - feder(t, z.stamm - 0.1, 0.5))), R)
				local dreh = -H / STUECK * pi2
				local top = C(S + HOCH * H) * W(0, dreh, 0)
				setz(spitze, top, R)
				for i, m in schraube do setz(m, top * C(0, -STUECK * i, 0), V(0.985 * R, R, 0.985 * R)) end
				for i, m in staemme do if i * STUECK <= H + 1 then setz(m, C(S + HOCH * (i - 1) * STUECK), R) end end
				for _, k in zweige do
					local y = feder(H, k.h + 6, 90)
					if y > 0 then setz(k[1], C(S + HOCH * k.h) * W(0, k.w, 0) * C(-0.8 * R, 0, 0) * W(0, 0, rad(-50) * (1 - y)), k.g * y) end
				end
			end
			for _, k in brocken do
				if x > 0 and x < 1.6 then
					local q = k.ort + k.v * x - HOCH * 42 * x * x
					k[1].CFrame, k[1].Transparency = C(q) * CFrame.fromAxisAngle(k.achse, x * k.dreh), if q.Y < S.Y - 2 then 1 else 0
				else k[1].Transparency = 1 end
			end
			-- Ast waechst aus dem Stamm unter die Fuesse; Blick der Figur geht zum Stamm
			local y = ease(t, z.ast - 0.25, z.ast + 0.15)
			if y > 0 then
				local acf = raum(P - HOCH * 0.1 * (1 - y), -vorne) * C(34 * (1 - y), -5 * (1 - y), 0)
				setz(ast, acf, 1)
				setz(astlaub, acf, 1)
			end
		elseif drin then
			-- derselbe Baum, jetzt steht der Stamm hinter der Figur
			local St = P - vorne * 27
			local acf = raum(P, vorne)
			setz(ast, acf, 1)
			setz(astlaub, acf, 1)
			for i = 1, 5 do setz(staemme[i], C(St + HOCH * ((i - 5) * STUECK + 10)) * W(0, 1, 0), R) end
			local kcf = raum(St + HOCH * 8, vorne) * W(0, 0, rad(0.5) * math.sin(t * 1.1))
			for _, m in krone do setz(m, kcf, R) end
			for i, k in { 3, 6, 9 } do setz(zweige[k][1], C(St + HOCH * (-16 - 11 * i)) * W(0, i * 2.2 + 0.4, 0) * C(-0.8 * R, 0, 0), 1.1) end
			for _, k in blueten do
				k.welt = kcf * C(k.ort * R)
				setz(k[1], k.welt * k.lage, k.g * R * feder(t, k.zeit, 0.55) * (1 + 0.16 * hell))
			end
		else
			-- zurueck auf dem Steg: der Baum steht im Tal und wird zu Licht
			local x = 1 - ease(t, z.ende - 0.75, z.ende + 0.25)
			local r2 = 3.4 * x
			for i = 1, 2 do setz(staemme[i], C(S2 + HOCH * (i - 1) * GANG * r2), r2) end
			setz(fussteil, C(S2), r2)
			local kcf = raum(S2 + HOCH * 2 * GANG * r2, vorne)
			for _, m in krone do setz(m, kcf, r2) end
			for _, k in blueten do setz(k[1], kcf * C(k.ort * r2) * k.lage, k.g * r2) end
		end

		-- Wolkenkranz und Fahrtwind beim Aufstieg
		for _, k in ring do
			local ort = S + k.ort
			zeig(k[1], ort, k.g, k.g * 0.5, if akt == 1 and t > z.heben then 0.95 * ease((ort - cf.Position).Magnitude, 16, 45) else 0)
		end
		for _, k in rand do
			zeig(k[1], S + (k.ort - S), k.g, k.g * 0.5, if akt == 1 then 0.97 * ease(L, 70, 130) else 0)
		end
		for _, k in wind do
			local x = (k.ab + t * k.v) % 1
			local p = P + V(math.cos(k.w), 0, math.sin(k.w)) * k.r + HOCH * (24 - 48 * x)
			zieh(k[1], p, p + HOCH * 11, 0.5, 0.5, if akt == 1 then 0.5 * ease(t, z.heben + 0.3, z.heben + 0.8) * math.sin(x * math.pi) else 0)
		end

		-- Himmel ueber den Wolken: Horizont bleibt auf Augenhoehe, schwenkt halb mit
		if drin then
			local l = cf.LookVector
			local f = V(l.X, 0, l.Z).Unit
			local tief = 360
			local h = 2 * math.tan(rad(fov / 2)) * tief
			local hoch = math.max(h * 2.1, 560)
			local breit = math.max(h * seiten * 1.5, hoch * 2)
			local quer = f:Cross(HOCH)
			local soll = -rechts -- Mitte des Bildes: Blick der Kamera quer zur Figur
			local dw = math.atan2(f:Cross(soll).Y, f:Dot(soll))
			local spiel = math.max(0, (breit - h * seiten) / 2 - 20)
			s.zeig(himmel, CFrame.lookAlong(cf.Position + f * tief - quer * math.clamp(dw * tief * 0.8, -spiel, spiel), f), breit, hoch, 1)
			for _, k in baenke do
				local ort = V(cf.Position.X, P.Y + k.tief, cf.Position.Z) + f * k.weit - quer * math.clamp(dw * k.weit * 0.9 + k.v * (t - z.oben) * 3, -90, 90) + quer * k.j * k.breit * 0.68
				s.zeig(k[1], CFrame.lookAlong(ort, f), if k.um then -k.breit else k.breit, k.breit * 0.32, 0.97)
			end
			local St = P - vorne * 27
			for _, k in nebel do
				local ort = St + vorne * (k.x + 2 * math.sin(t * 0.5 + k.p)) + rechts * k.t + HOCH * k.y
				zeig(k[1], ort, k.g, k.g * 0.5, 0.95 * ease((ort - cf.Position).Magnitude, 12, 30))
			end
		else
			s.zeig(himmel, T.WEG, 1, 1, 0)
			for _, k in baenke do s.zeig(k[1], T.WEG, 1, 1, 0) end
			for _, k in nebel do s.zeig(k[1], T.WEG, 1, 1, 0) end
		end
		zeig(sonne, mitte, D * 1.9 + 6, D * 1.9 + 6, if drin and D > 0.5 then 0.16 else 0)

		-- Lichtfaeden: aus den Blueten durch den Ring in die Blase; am Ende fliesst das Licht des Baumes hinterher
		for i, k in faeden do
			local an, q, ziel
			if drin and k.b.welt then
				an = ease(t, k.ab, k.ab + 0.35) * (1 - ease(b, 0.02, 0.35))
				q, ziel = k.b.welt.Position, mitte + k.q * D * 0.3
			elseif akt == 3 then
				an = ease(t, z.ende - 0.9 + i * 0.012, z.ende - 0.6 + i * 0.012) * (1 - ease(t, z.ende + 0.05, z.ende + 0.35))
				q, ziel = S2 + HOCH * (38 + 8 * k.q.Y) + rechts * k.q.X * 26, mitte + k.q * D * 0.3
			else an = 0 end
			if an > 0.01 then
				local d = ziel - q
				local v0, v1 = -HOCH * d.Magnitude * 0.16 + k.q * 7, d * 0.42 + k.q * 4
				zieh(k[1], q, ziel, 0.5 * k.br, 1.3 * k.br, 0.85 * an * (0.8 + 0.2 * math.sin(t * 9 + i)), v0, v1)
				local x = (k.p + t * 1.5) % 1 -- Lichtpunkt laeuft den Faden entlang
				local p1, p2 = q + v0, ziel - v1
				local y = 1 - x
				local ort = q * (y * y * y) + p1 * (3 * y * y * x) + p2 * (3 * y * x * x) + ziel * (x * x * x)
				zeig(k[2], ort, 1.1 + 0.7 * k.br, 1.1 + 0.7 * k.br, an * math.min(1, 6 * x * y))
			else
				zieh(k[1], P, P, 1, 1, 0)
				zeig(k[2], P, 1, 1, 0)
			end
		end

		-- Blaetter: schweben um die Figur, nach dem Knall rasen sie als Sturm an der Kamera vorbei
		local sturm = ease(t, z.sturm - 0.35, z.sturm + 0.1) * (1 - ease(t, z.zurueck, z.zurueck + 0.25))
		local ruhig = if drin then ease(t, z.bluehen, z.bluehen + 0.8) elseif akt == 3 then 1 - ease(t, z.ende, z.flug - 0.1) else 0
		local um = if drin then P + HOCH * 8 else P + vorne * 16 + HOCH * 6
		for i, k in flug do
			local dreh = k.p + t * k.v * 1.6
			local ort, gr, alpha
			if sturm > 0.02 then
				local x = (k.ab + t * k.v * 1.5) % 1
				local weit = 46 - 43 * x
				ort = (cf * C((k.a.X * 0.75 + 0.5 * math.sin(x * 5 + k.p)) * weit * math.min(1.3, seiten) * 0.8, k.a.Y * weit * 0.6, -weit)).Position
				gr, alpha = k.g * 1.6, sturm * math.min(1, x * 5) * ease(weit, 3, 7)
				dreh += x * 9
			else
				local fall = (k.ab + t * k.v * 0.12) % 1
				ort = um + V(k.a.X * 26 + 2 * math.sin(t * 1.3 + k.p), 20 - 30 * fall, k.a.Z * 22 + 2 * math.cos(t * 1.1 + k.p))
				gr, alpha = k.g, ruhig * math.min(1, 8 * fall * (1 - fall)) * ease((ort - cf.Position).Magnitude, 5, 9)
			end
			local kipp = 0.35 + 0.65 * math.abs(math.cos(t * 2.1 * k.v + k.p)) -- dreht sich im Fallen
			zeig(k[1], ort, gr * kipp * (if i % 4 == 0 then 0.5 else 0.72), gr, alpha, dreh)
		end

		-- Blase ist fertig: Ringe laufen um sie herum
		for i, k in stoss do
			local y = math.clamp((b - (i - 1) * 0.1) / (0.9 + 0.1 * i), 0, 1)
			local d = D + (30 + 14 * i) * (1 - (1 - y) ^ 2.6)
			s.zeig(k, CFrame.lookAlong(mitte, cf.LookVector) * W(rad(({ 0, 58, 30, -55 })[i]), rad(({ 0, 16, -26, -12 })[i]), b * 0.8), d, d, if b >= 0 and y > 0 and drin then (1 - y) ^ 1.3 * (if wenig then 0.5 else 1) * (if i % 2 == 0 then 0.3 else 0.22) else 0)
		end
		lampe.CFrame = C(if akt == 1 then (if t < z.stamm then sort + HOCH * 4 else P + vorne * 6 + HOCH * 6 - (cf.LookVector * V(1, 0, 1)) * 7 * ease(L, 15, 120)) else mitte + HOCH * 3)
		licht.Brightness = if akt == 1 then 0.55 * ease(t, z.samen + 0.3, z.boden) + 1.1 * ease(L, 15, 120) else 0.7 + (if wenig then 0.3 else 1) * hell

		s.balken(seiten, ease(t, 0.1, 0.6) * (1 - ease(a, 0.1, 0.5)))
		-- Uebergaenge: durch die Wolkendecke, durch den Blueten-Sturm
		local b1 = if t < z.oben then ease(t, z.oben - 0.42, z.oben - 0.05) else 1 - ease(t, z.oben + 0.03, z.oben + 0.45)
		local b2 = if t < z.zurueck then ease(t, z.zurueck - 0.3, z.zurueck - 0.03) else 1 - ease(t, z.zurueck + 0.03, z.zurueck + 0.4)
		s.blitz(if b2 > b1 then rgb(255, 232, 238) else rgb(255, 240, 226), math.max(b1, b2))
	end
	-- Bis zum Ende der Fahrt ruft Divine den Schritt selbst auf, NACH Figur und Kamera: im eigenen RenderStep waere der Ast ein Bild hinterher und die Figur schwebte 4 Studs darueber.
	function w.schritt()
		if w.fertig then return end
		local ok, e = pcall(schritt)
		if not ok then warn("Lichtbaum:", e) w.weg() end
	end
	RunService:UnbindFromRenderStep(name)
	RunService:BindToRenderStep(name, Enum.RenderPriority.Last.Value + 5, function()
		if os.clock() - o.start >= z.ende or not hrp.Parent then w.schritt() end
	end)
	return w
end

return M
