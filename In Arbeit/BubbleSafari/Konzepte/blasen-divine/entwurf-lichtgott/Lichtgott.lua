-- Bubble Safari: Lichtgott (ModuleScript). Die grosse Kulisse von DIVINE BREATH, nur beim eigenen Spieler (Regie: Divine.eigen + Buehne). Rein optisch, an der Map wird nichts veraendert.
--   Himmel wird Abend und dreht sich als Wolkenspirale, erster Goldstrahl | Lichtgott beugt sich aus den Wolken, seine Hand hebt die Figur an | Fluegel (Divine.lua), er steht dahinter | sein Atem fliesst mit in die Blase | er verblasst, duenner Strahl auf die Blase, der Tag kommt zurueck.
-- Bilder UI/lichtgott_bauen.py, Modelle Blender/_Skripte/szene_lichtgott.py (ReplicatedStorage.SzenenModelle.Lichtgott, leuchten selbst). z = Zeitpunkte in echten Sekunden ab lauf.start. Raeumt sich selbst auf, auch wenn die Figur mitten drin verschwindet.
-- Himmel und Gott haengen an der Kamera (Richtung am Himmel statt Ort): WIN = wohin sie stehen (0 = vor der Figur, 180 = hinter ihr). Sie ziehen um, waehrend die Kamera schwenkt.
local RunService, UIS = game:GetService("RunService"), game:GetService("UserInputService")
local RS = script.Parent
local T = require(RS:WaitForChild("SzenenTeile"))
local Buehne = require(RS:WaitForChild("Buehne"))
local Weltall = require(RS:WaitForChild("Weltall")) -- freie Sicht und Licht der Welt
local V, C, W, rgb = Vector3.new, CFrame.new, CFrame.Angles, Color3.fromRGB
local ease, pi2, rad = T.ease, math.pi * 2, math.rad
local GOLD, HELL = rgb(255, 210, 110), rgb(255, 244, 212)
local M = {}
M.BILD = { klingen = "rbxassetid://89446318096263", goldring = "rbxassetid://118862207810352", federchen = "rbxassetid://97266504574100", staub = "rbxassetid://111442385583484", fluss = "rbxassetid://114385702498417",
	schein = "rbxassetid://80808897877359", welle = "rbxassetid://116871620573416", saeule = "rbxassetid://87124149909802", streifen = "rbxassetid://116882671825562" }
M.HAUT = { "rbxassetid://119213370886462", "rbxassetid://100833996478916", "rbxassetid://109275421703661" } -- Bilder auf den Modellen

function M.laden()
	local l = {}
	for _, id in M.BILD do table.insert(l, id) end
	for _, id in M.HAUT do table.insert(l, id) end
	T.halten(l)
	local modelle = RS:WaitForChild("SzenenModelle"):WaitForChild("Lichtgott")
	pcall(function() game:GetService("ContentProvider"):PreloadAsync({ modelle }) end)
	pcall(function() game:GetService("ContentProvider"):PreloadAsync(l) end)
end

-- Achse des Wolkenwirbels im Modell (Mitte des Kastens liegt leicht daneben)
local ACHSE = C(0.0051, -0.149, 0.0063)
local RADIUS = 880 -- Studs je Einheit; Kasten bleibt unter 2048

-- o = { hrp, cam, ordner, start = lauf.start, mitte = function() -> Ort der Blase, Durchmesser, mund = function() -> Ort des Rings }, z = { himmel, gott, hoch, schwenk, offen, atem, puste, knall, ruhe, ende, flug }
function M.neu(o, z)
	local hrp, cam = o.hrp, o.cam
	local ruhig, wenig = Buehne.kameraRuhig(), Buehne.wenigBlitz()
	local viel = if UIS.TouchEnabled then 0.6 else 1
	local vorne, rechts = hrp.CFrame.LookVector, hrp.CFrame.RightVector
	local fuss = V(hrp.Position.X, hrp.Position.Y - 2.7, hrp.Position.Z)
	local rng = Random.new()
	local w = { wack = 0 }
	local s = T.neu("Lichtgott", o.ordner, M.BILD)
	local vorrat = RS.SzenenModelle.Lichtgott
	local strahlen = RaycastParams.new()
	strahlen.FilterDescendantsInstances = { hrp.Parent, o.ordner }
	local function boden(ort)
		local r = workspace:Raycast(V(ort.X, fuss.Y + 30, ort.Z), V(0, -70, 0), strahlen)
		return if r then r.Position.Y else fuss.Y - 2
	end
	local function richtung(win, hoch) return (vorne * math.cos(win) + rechts * math.sin(win)) * math.cos(hoch) + V(0, math.sin(hoch), 0) end

	-- ---------- Modelle ----------
	local function modell(name)
		local p = vorrat[name]:Clone()
		p.CFrame, p.Transparency, p.Parent = T.WEG, 1, s.ordner
		return { p = p, form = p.Size, g = 1, a = 0 }
	end
	local function setz(m, cf, g, alpha)
		alpha = math.clamp(alpha, 0, 1)
		if alpha < 0.01 then
			if m.a ~= 0 then m.a = 0 m.p.Transparency = 1 m.p.CFrame = T.WEG end
			return
		end
		if math.abs(m.a - alpha) > 0.004 or (alpha == 1 and m.a ~= 1) then m.a = alpha m.p.Transparency = 1 - alpha end
		if math.abs(m.g - g) > 0.002 * g then m.g = g m.p.Size = m.form * g end
		m.p.CFrame = cf
	end
	local wirbel, gott, hand = modell("Wirbel"), modell("Gott"), modell("Hand")
	for _, m in { gott, hand } do m.p.CFrame, m.p.Size, m.p.Transparency, m.a, m.g = hrp.CFrame, m.form * 0.5, 0, 1, 0.5 end -- warten winzig im Koerper der Figur: unsichtbare Modelle laedt Roblox nicht, sonst sind sie zuerst weiss

	-- ---------- Lichter am Gott ----------
	local hof, klingen = s.flaeche("schein", GOLD, 1, 1.1), s.flaeche("klingen", nil, 0.5, 1.5)
	local kleinhof, zentrum, zentrum2 = s.flaeche("schein", HELL, 1, 1.5), s.flaeche("schein", HELL, 1, 2), s.flaeche("schein", GOLD, 1, 1)
	local augen = { s.flaeche("schein", HELL, 1, 2.4), s.flaeche("schein", HELL, 1, 2.4) }
	local ringe = {}
	for i = 1, 3 do ringe[i] = { s.flaeche("goldring", nil, 0.5, 1.7), g = ({ 1.28, 1.7, 2.15 })[i], v = ({ 0.16, -0.11, 0.08 })[i], lage = W(rad(({ -64, -61, -66 })[i]), rad(({ 4, -5, 2 })[i]), 0) } end
	local wolkenstaub = {}
	for i = 1, 5 do wolkenstaub[i] = { s.flaeche("staub", nil, 0.9, 1.3), win = rad(rng:NextNumber(-30, 30)), hoch = rad(rng:NextNumber(12, 42)), gr = rng:NextNumber(110, 190), dreh = rng:NextNumber(0, pi2), v = rng:NextNumber(-0.06, 0.06) } end

	-- Strahlen und Baender: Beams zwischen zwei Weltpunkten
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
			k.b.Transparency = if k.weich then NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.12, x), NumberSequenceKeypoint.new(0.86, x), NumberSequenceKeypoint.new(1, 1) }) else NumberSequence.new(x)
		end
	end
	local saeule, saeule2, faden = band("saeule", { LightEmission = 1, Brightness = 1.2 }), band("saeule", { LightEmission = 1, Brightness = 1.4 }), band("saeule", { LightEmission = 1, Brightness = 2.6 })
	local gottstrahlen = {}
	for i = 1, 6 do gottstrahlen[i] = { band("saeule", { LightEmission = 1, Brightness = 1 }), x = (i - 3.5) * 0.3 + rng:NextNumber(-0.06, 0.06), p = rng:NextNumber(0, 6) } end
	local arme = {}
	for i = 1, 2 do arme[i] = band("fluss", { Segments = 20, TextureLength = 1.5, TextureSpeed = -0.35, LightEmission = 0.8, Brightness = 1.3 }) arme[i].weich = true end
	-- Atem des Gottes: kommt aus seinem Gesicht, laeuft in einem Bogen zum Ring der Figur und weiter in die Blase
	local atem, strom = {}, {}
	for i = 1, math.ceil(5 * viel) do
		atem[i] = { band("fluss", { Segments = 40, TextureLength = 2.5, TextureSpeed = -0.9 - 0.15 * i, LightEmission = 0.75, Brightness = 2.4 }), w = i / 5 * pi2, r = rng:NextNumber(0.5, 1), br = ({ 1, 0.7, 0.5, 0.8, 0.4 })[i] }
		atem[i][1].weich = true
		strom[i] = { band("fluss", { Segments = 24, TextureLength = 1, TextureSpeed = -1.6 - 0.2 * i, LightEmission = 0.75, Brightness = 1.8, ZOffset = 0.3 }), w = i / 5 * pi2 + 0.5, br = ({ 1, 0.6, 0.8, 0.5, 0.7 })[i] }
		strom[i][1].weich = true
	end
	-- goldene Windstreifen ueber der Wiese
	local wind = {}
	for i = 1, math.ceil(22 * viel) do
		local x, y = rng:NextNumber(-34, 34), rng:NextNumber(10, 80)
		local p = fuss + rechts * x + vorne * y
		wind[i] = { band("streifen", { LightEmission = 1, Brightness = 1.4, Color = ColorSequence.new(GOLD, HELL), Segments = 6 }), p = V(p.X, boden(p) + rng:NextNumber(0.5, 2.4), p.Z), l = rng:NextNumber(9, 20), ab = rng:NextNumber(0, 1), v = rng:NextNumber(0.9, 1.5), br = rng:NextNumber(0.5, 1.3), h = rng:NextNumber(-1, 1) }
		wind[i][1].weich = true
	end
	-- Federn: fliegen mit dem Atem, danach rieseln sie herab
	local federn = {}
	for i = 1, math.floor(44 * viel) do
		local q, r = rng:NextNumber(0, pi2), rng:NextNumber(6, 34)
		federn[i] = { s.flaeche("federchen", nil, 0.35, 1.35), ort = fuss + V(math.cos(q) * r, rng:NextNumber(1, 22), math.sin(q) * r) + vorne * 7, gr = rng:NextNumber(0.9, 2), p = rng:NextNumber(0, 6), v = rng:NextNumber(0.9, 1.7), achse = rng:NextUnitVector(), dreh = rng:NextNumber(0.5, 1.5), zeit = z.offen + rng:NextNumber(-0.1, 0.5), u = i / math.floor(44 * viel), mit = i % 3 == 0 }
	end
	local stoss = { s.flaeche("goldring", nil, 0.6, 2.2), s.flaeche("welle", GOLD, 0.8, 1.8), s.flaeche("goldring", HELL, 0.6, 2), s.flaeche("welle", HELL, 0.8, 1.5) }
	local bodenwelle, blitzschein, lichtregen = s.flaeche("welle", HELL, 0.7, 1.6), s.flaeche("schein", HELL, 1, 2), {}
	for i = 1, math.ceil(26 * viel) do -- Goldfunken, die im Strahl herabschweben
		local q, r = rng:NextNumber(0, pi2), rng:NextNumber() ^ 0.6 * 5
		lichtregen[i] = { s.flaeche("schein", GOLD, 1, 2.6), x = math.cos(q) * r, y = math.sin(q) * r, h = rng:NextNumber(0, 1), v = rng:NextNumber(0.1, 0.24), gr = rng:NextNumber(0.16, 0.42) }
	end
	local lampe = s.teil("Lampe", GOLD)
	lampe.Size = V(0.1, 0.1, 0.1)
	local licht = Instance.new("PointLight")
	licht.Color, licht.Range, licht.Brightness, licht.Parent = rgb(255, 204, 120), 60, 0, lampe

	local abend = Weltall.licht({ hell = 0.42, draussen = rgb(58, 54, 128), innen = rgb(36, 32, 88), luft = rgb(44, 40, 120), dunst = rgb(30, 24, 84), blitz = { 1.7, rgb(255, 226, 176), rgb(226, 180, 130) } })
	local freieSicht = Weltall.freieSicht(true)
	local name = "Lichtgott"
	function w.weg()
		if w.fertig then return end
		w.fertig = true
		RunService:UnbindFromRenderStep(name)
		abend(0, 0)
		freieSicht(0)
		s.weg()
	end

	-- ---------- Ablauf ----------
	-- Wo Gott und Wirbel am Himmel stehen, passend zu den Kamerafahrten in Divine.lua
	local WIN = if ruhig then { { 0, -28 }, { 1, -28 } } else { { 0, 0 }, { z.schwenk - 0.35, 0 }, { z.offen, -176 }, { z.atem + 0.5, -178 }, { z.puste - 0.15, -80 }, { z.knall, -78 }, { z.ruhe + 0.7, -24 }, { z.flug, -18 } }
	local letzte, los, dreh = 0, nil, 0
	local function schritt()
		local t = os.clock() - o.start
		local dt = math.clamp(t - letzte, 0, 0.1)
		letzte = t
		local a, b = t - z.flug, t - z.knall
		if not hrp.Parent or a > 1.4 then w.weg() return end
		local cf, fov, g = cam.CFrame, cam.FieldOfView, cam.ViewportSize
		local seiten = g.X / g.Y
		local eng = math.clamp((seiten - 0.5) / 1.1, 0, 1) -- Handy hochkant: alles etwas kleiner und naeher zur Mitte
		s.vorladen = cf
		local mitte, D = o.mitte()
		if a < 0 and mitte then los = mitte else mitte = los or hrp.Position + vorne * 6 end
		local mund = o.mund()
		w.wack *= math.exp(-dt * 6)
		local win = rad(Buehne.kurve(WIN, t))
		local hell = math.exp(-math.max(0, b) * 3) * (if b >= 0 then 1 else 0)
		local blass = ease(t, z.ruhe - 0.1, z.ruhe + 1.3) -- der Gott verschwindet in den Wolken
		local sog, pust = ease(t, z.atem, z.puste - 0.2) * (1 - ease(t, z.puste - 0.05, z.puste + 0.25)), ease(t, z.puste - 0.05, z.puste + 0.35) * (1 - ease(t, z.knall + 0.15, z.knall + 0.7))

		-- Himmel
		local da = ease(t, z.himmel, z.himmel + 1.1) * (1 - ease(t, z.ende - 0.3, z.flug + 0.55))
		dreh += dt * (0.1 + 0.7 * math.exp(-math.max(0, t - z.himmel) * 1.1) + 0.12 * sog + 0.35 * hell)
		local nachVorn = richtung(win, 0)
		local wmitte = cf.Position + nachVorn * 0.72 * RADIUS + V(0, -0.02 * RADIUS, 0)
		setz(wirbel, C(wmitte) * W(0, dreh, 0) * (ACHSE.Rotation + ACHSE.Position * RADIUS):Inverse(), RADIUS, da)
		abend(ease(t, z.himmel, z.himmel + 1) * (1 - ease(t, z.ende - 0.5, z.flug + 0.4)), hell * (if wenig then 0.25 else 1))
		freieSicht(ease(t, z.himmel, z.himmel + 0.4) * (if a < 0 then 1 else 0))
		local auge = richtung(win, rad(37)) -- Mitte des Wirbels
		local offen = ease(t, z.himmel + 0.4, z.himmel + 1.1) * da
		local az = cf.Position + auge * 800
		s.zeig(zentrum, CFrame.lookAlong(az, auge), 120 + 12 * math.sin(t * 2.2), 60, 0.4 * offen * (1 - 0.8 * ease(t, z.gott, z.gott + 0.8)))
		s.zeig(zentrum2, CFrame.lookAlong(az, auge), 620, 330, 0.34 * offen * (1 - 0.5 * ease(t, z.gott, z.gott + 0.8)))
		for _, k in wolkenstaub do
			local d = richtung(win + k.win * (0.5 + 0.5 * eng), k.hoch)
			s.zeig(k[1], CFrame.lookAlong(cf.Position + d * 640, d) * W(0, 0, k.dreh + t * k.v), k.gr, k.gr, 0.5 * offen * ease(t, z.gott - 0.4, z.gott + 1) * (1 - 0.7 * blass))
		end

		-- Lichtgott: sinkt aus der Mitte des Wirbels, beugt sich vor, atmet
		-- Halb durchsichtig wird sein Modell weiss: darum kommt er klein aus dem hellen Loch im Wirbel nach vorn und geht auch dorthin zurueck
		local da2 = ease(t, z.gott, z.gott + 0.8) * (1 - ease(t, z.ruhe + 0.5, z.ruhe + 1.3))
		local nah = T.ease(t, z.gott - 0.15, z.gott + 1.75)
		local beug = 0.16 + 0.1 * nah - 0.16 * sog + 0.2 * pust + 0.012 * math.sin(t * 1.3)
		local seite = math.clamp(1 - math.abs(win + rad(79)) / rad(60), 0, 1) -- von der Seite stehen die Haenge hoeher: er auch
		local hoehe = rad(9 * ease(seite, 0, 1) + 37 - 4 * nah + 1.2 * sog - 1.2 * pust + 4 * blass + 0.35 * math.sin(t * 1.1))
		local gd = richtung(win, hoehe)
		local nahbei = 1 - 0.36 * ease(seite, 0, 1) -- so hoch am Himmel haengen Wolken tiefer: er bleibt davor, im Bild gleich gross
		local weit = (1180 - 880 * nah + 14 * sog - 18 * pust) * nahbei + 880 * blass
		local G0 = 290 * nahbei * (0.78 + 0.22 * eng)
		local gort = cf.Position + gd * weit
		local gcf = CFrame.lookAt(gort, V(cf.Position.X, gort.Y, cf.Position.Z)) -- -Z zeigt zur Kamera
		gcf = gcf * W(-beug, 0, 0.015 * math.sin(t * 0.9)) -- nach vorn gebeugt
		if t > z.gott then setz(gott, gcf * W(0, math.pi, 0) * C(0, -0.17 * G0, 0), G0, if blass < 1 then 1 else 0) end
		-- Lichter liegen auf seinem Kopf; gcf = Mitte des Kopfes, rechts im Bild = -X
		local puls = 1 + 0.02 * math.sin(t * 2.4) + 0.1 * sog + 0.08 * hell
		local hinten = gcf * W(0, math.pi, 0) -- X = rechts im Bild, Z zur Kamera
		s.zeig(hof, hinten * C(0, 0, -0.22 * G0), 1.8 * G0 * puls, 1.8 * G0 * puls, 0.2 * da2)
		s.zeig(klingen, hinten * C(0, 0.01 * G0, -0.1 * G0) * W(0, 0, t * 0.07), 1.02 * G0 * puls, 1.02 * G0 * puls, da2)
		for i, k in ringe do
			local x = ease(t, z.himmel + 0.5 + i * 0.16, z.himmel + 1.3 + i * 0.16) * (1 - ease(t, z.ruhe + 0.5, z.ruhe + 1.6)) * da
			local frueh = 1 - nah -- vor dem Gott drehen sie sich um die Mitte des Wirbels
			local m = (hinten.Position + gcf.UpVector * 0.16 * G0):Lerp(cf.Position + auge * 690, frueh)
			local gr = k.g * G0 * (0.55 + 0.45 * x) * (1 + 0.15 * frueh)
			s.zeig(k[1], CFrame.lookAt(m, V(cf.Position.X, m.Y, cf.Position.Z)) * k.lage * W(0, 0, t * k.v), gr, gr, x)
		end
		for i, k in augen do
			local au = hinten * C((if i == 1 then -1 else 1) * 0.118 * G0, -0.045 * G0, 0.29 * G0)
			local d = au.Position - cf.Position
			s.zeig(k, CFrame.lookAlong(au.Position, d.Unit), 0.2 * G0, 0.1 * G0, da2 * ease(t, z.gott + 0.7, z.gott + 1.4) * (0.34 + 0.2 * sog + 0.05 * math.sin(t * 3)))
		end
		s.zeig(kleinhof, CFrame.lookAlong((hinten * C(0, -0.2 * G0, 0.3 * G0)).Position, gd), 0.5 * G0, 0.4 * G0, da2 * (0.28 * sog + 0.34 * pust)) -- Licht an seinem Mund
		for i, k in gottstrahlen do
			local p = (hinten * C(k.x * 0.4 * G0, -0.2 * G0, 0.1 * G0)).Position
			local q = (hinten * C(k.x * 1.5 * G0 + 8 * math.sin(t * 0.5 + k.p), -0.95 * G0, 0.1 * G0)).Position
			zieh(k[1], p, q, 0.1 * G0, 0.3 * G0, da2 * nah * (0.13 + 0.05 * math.sin(t * 1.3 + k.p)))
		end

		-- Hand: oeffnet sich rechts im Bild, hebt die Figur an
		local hnah = ease(t, z.gott + 0.5, z.gott + 2) * (1 - blass)
		local greif = ease(t, z.hoch - 0.1, z.hoch + 0.8)
		local hwin, hh = win + rad(29 + 4 * ease(seite, 0, 1) - 3 * pust + 9 * (1 - hnah)) * (0.42 + 0.58 * eng), rad(24 + 9 * ease(seite, 0, 1) - 5 * (1 - greif) * hnah + 9 * (1 - hnah) + 1.1 * math.sin(t * 1.2 + 1) + 3 * pust)
		local hd = richtung(hwin, hh)
		local hort = cf.Position + hd * (106 + 900 * (1 - hnah))
		local sx, sy, sz = Vector3.yAxis:Cross(-nachVorn).Unit, Vector3.yAxis, -nachVorn -- Bild: rechts, oben, zur Kamera
		local F = (sx * (-0.55 + 0.1 * greif) + sy * (-0.72 + 0.42 * greif) + sz * 0.5).Unit -- Finger
		local P = sx * -0.1 + sy * (0.45 + 0.25 * greif) + sz * 0.9 -- Handflaeche
		P = (P - F * P:Dot(F)).Unit
		local HG = 84 * (0.72 + 0.28 * eng)
		local hcf = CFrame.fromMatrix(hort, F:Cross(P), F, P)
		if t > z.gott + 0.5 then setz(hand, hcf, HG, if blass < 1 then 1 else 0) end
		local gelenk, schulter = (hcf * C(0.09 * HG, -0.4 * HG, 0)).Position, (hinten * C(0.56 * G0, -0.42 * G0, 0)).Position
		for i, k in arme do
			local d = gelenk - schulter
			zieh(k, schulter, gelenk, 46 - 14 * i, 17 - 5 * i, 0.7 * hnah * da2, d * 0.35 + sy * 40, d * 0.3 - sy * 24)
		end

		-- erster Strahl auf die Figur, spaeter ein duenner Faden auf die Blase
		local sb = ease(t, z.himmel + 0.35, z.himmel + 0.8) * (1 - ease(t, z.schwenk - 0.5, z.schwenk))
		local auf = az:Lerp(fuss, 1 - (1 - math.clamp((t - z.himmel - 0.35) / 0.35, 0, 1)) ^ 3)
		local sanft = 1 - 0.62 * ease(t, z.gott, z.gott + 0.7) -- vor dem Gott darf der Strahl ihn nicht weiss machen
		zieh(saeule, az, auf, 60, 8 + 1.5 * nah, 0.2 * sb * sanft)
		zieh(saeule2, az, auf, 24, 3.4, 0.24 * sb * sanft)
		local fd = ease(t, z.ruhe + 0.2, z.ruhe + 0.9) * (1 - ease(t, z.ende, z.flug - 0.2))
		zieh(faden, cf.Position + auge * 500, mitte + V(0, D * 0.49, 0), 5, 0.5, 0.95 * fd)
		for _, k in lichtregen do
			local h = (k.h - t * k.v) % 1
			local p = fuss + V(k.x, h * 15, k.y)
			s.zeig(k[1], CFrame.lookAlong(p, p - cf.Position), k.gr, k.gr, math.sin(h * math.pi) * (sb + 0.8 * ease(t, z.schwenk, z.offen) * (1 - ease(t, z.ruhe, z.ruhe + 0.8))) * ease((p - cf.Position).Magnitude, 4, 7))
		end

		-- Atem: beim Einatmen sammelt er sich an seinem Gesicht, beim Pusten laeuft er zum Ring und in die Blase
		local quelle = (hinten * C(0, -0.2 * G0, 0.32 * G0)).Position
		local qd = quelle - cf.Position
		local kopf = ease(t, z.puste - 0.25, z.puste + 0.25)
		for i, k in atem do
			local ziel = mund + (mitte - mund).Unit * 0.6 + V(0, 0.25 * math.sin(k.w + t * 2), 0)
			local nahe = cf.Position + qd.Unit * 46 -- liegt im Bild genau vor seinem Gesicht, aber vor den Haengen
			local ende = nahe:Lerp(ziel, kopf)
			local bogen = sx * ((if i % 2 == 0 then 22 else -24) + 6 * math.sin(k.w + t * 0.9)) * k.r -- faechert links und rechts auf
			zieh(k[1], nahe, ende + V(0, 0.01, 0), 9 * k.br, 1.9 * k.br + 3 * (1 - kopf), 0.95 * pust, -sy * 10 + bogen, (vorne * 5 - sy * 1.5 + sx * 0.6 * math.sin(k.w)) * math.max(kopf, 0.1))
		end
		for i, k in strom do
			local q = k.w + t * 1.5
			local tief = mitte + vorne * (0.55 * D + 4 + 1.5 * k.br) + (V(0, math.sin(q) * 0.5 + 0.1, 0) + rechts * math.cos(q) * 0.5) * (D + 1) -- fliesst durch die Blase und dahinter auseinander
			local d = (tief - mund).Magnitude
			zieh(k[1], mund, tief, 1.1 * k.br, (1.4 + 0.45 * D) * k.br, 0.95 * ease(t, z.puste, z.puste + 0.2) * (1 - ease(t, z.knall + 0.1, z.knall + 0.6)), vorne * d * 0.4 + V(0, math.sin(q + 2), 0) * d * 0.12, V(0, math.cos(q), 0) * D * 0.35 + rechts * -math.sin(q) * D * 0.35 + vorne * D * 0.15)
		end
		for _, k in wind do
			local x = (k.ab + t * k.v) % 1
			local an = ease(t, z.puste, z.puste + 0.3) * (1 - ease(t, z.knall + 0.8, z.ruhe + 0.6))
			local p = k.p + vorne * (x * 26 - 13) + V(0, 0.6 * math.sin(x * 6 + k.h), 0)
			zieh(k[1], p, p + vorne * k.l, k.br, k.br, 0.75 * an * math.sin(x * math.pi), vorne * k.l * 0.33 + V(0, k.h, 0), vorne * k.l * 0.33 + V(0, -k.h, 0))
		end

		-- Federn
		for _, k in federn do
			local x = t - k.zeit
			local alpha, p = 0, nil
			if x > 0 then
				k.fall = (k.fall or 0) + dt * k.v * (1 - 0.6 * pust)
				p = k.ort - V(0, k.fall, 0) + V(math.sin(x * 1.7 + k.p), 0, math.cos(x * 1.4 + k.p)) * 0.9
				if pust > 0 or k.trieb then k.trieb = (k.trieb or 0) + dt * 13 * pust * (if k.mit then 1.4 else 0.6) p += vorne * k.trieb end
				if p.Y < fuss.Y + 0.2 then -- unten angekommen: von oben neu
					k.ort += V(0, 17, 0)
				end
				alpha = math.min(1, x * 3) * ease((p - cf.Position).Magnitude, 4.5, 8) * ease(p.Y - fuss.Y, 0.2, 1.2) * (1 - ease(t, z.flug - 0.5, z.flug)) * ease(k.ort.Y - fuss.Y - k.fall, 0, 0.8)
			end
			s.zeig(k[1], if p then CFrame.lookAlong(p, p - cf.Position) * CFrame.fromAxisAngle(k.achse, 0.7 * math.sin(x * k.dreh + k.p)) * W(0, 0, k.p + 0.8 * math.sin(x * 1.5 * k.dreh + k.p)) else T.WEG, k.gr / 3, k.gr, alpha)
		end

		-- Blase ist fertig: goldene Ringe laufen um sie herum, warmes Licht
		local zurCam = (cf.Position - mitte).Unit
		for i, k in stoss do
			local y = math.clamp((b - (i - 1) * 0.11) / (1 + 0.15 * i), 0, 1)
			local d = D + (26 + 12 * i) * (1 - (1 - y) ^ 2.6)
			s.zeig(k, CFrame.lookAlong(mitte, -zurCam) * W(rad(({ 0, 58, 30, -55 })[i]), rad(({ 0, 16, -26, -12 })[i]), b * 0.8), d, d, if b >= 0 and y > 0 then (1 - y) ^ 1.3 * (if wenig then 0.55 else 1) * (if i % 2 == 0 then 0.35 else 1) else 0)
		end
		local y = math.clamp(b / 1.4, 0, 1)
		local bd = 8 + 130 * (1 - (1 - y) ^ 3)
		s.zeig(bodenwelle, C(mitte.X, fuss.Y - 1.5, mitte.Z) * W(-math.pi / 2, 0, b), bd, bd, if b >= 0 then (1 - y) ^ 1.4 * 0.3 else 0)
		s.zeig(blitzschein, CFrame.lookAlong(mitte, -zurCam), D * (1.6 + 2.4 * b), D * (1.6 + 2.4 * b), if b >= 0 then (if wenig then 0.25 else 0.4) * (1 - ease(b, 0, 0.4)) else 0)
		lampe.CFrame = C(if b < -1.6 then fuss + V(0, 9, 0) + vorne * 3 else mitte)
		licht.Brightness = (0.7 * ease(t, z.himmel + 0.4, z.himmel + 1) + 0.3 * nah + (if wenig then 0.5 else 1.4) * hell) * (1 - ease(t, z.ende, z.flug))

		s.balken(seiten, ease(t, 0.1, 0.6) * (1 - ease(a, 0.15, 0.6)))
		local blitz = if a >= 0 then 0.4 * (1 - ease(a, 0.02, 0.26)) elseif b >= 0.1 then 0.3 * (1 - ease(b, 0.1, 0.4)) else 0
		s.blitz(HELL, blitz * (if wenig then 0.22 else 1))
	end
	RunService:UnbindFromRenderStep(name)
	RunService:BindToRenderStep(name, Enum.RenderPriority.Last.Value + 5, function()
		local ok, e = pcall(schritt)
		if not ok then warn("Lichtgott:", e) w.weg() end
	end)
	return w
end

return M
