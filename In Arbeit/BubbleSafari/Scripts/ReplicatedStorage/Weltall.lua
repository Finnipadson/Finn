-- Bubble Safari: Weltall (ModuleScript). Die grosse Kulisse von COSMIC BUBBLE, nur beim eigenen Spieler (Regie: Cosmic.eigen + Buehne). Rein optisch, an der Map wird nichts veraendert.
--   Himmel reisst auf, dahinter das All mit drei Planeten | schwarzes Loch saugt Truemmer an | alles steht still | alles faellt hinein | Urknall | Galaxie-Blase mit Planetenbahnen | Abschuss, der Tag ist zurueck.
-- Bilder UI/weltall_bauen.py, Modelle Blender/_Skripte/szene_weltall.py (ReplicatedStorage.SzenenModelle.Weltall). z = Zeitpunkte in echten Sekunden ab lauf.start. Raeumt sich selbst auf, auch wenn die Figur mitten drin verschwindet.
local Lighting, RunService, UIS = game:GetService("Lighting"), game:GetService("RunService"), game:GetService("UserInputService")
local RS = script.Parent
local T = require(RS:WaitForChild("SzenenTeile"))
local Buehne = require(RS:WaitForChild("Buehne"))
local V, C, W, rgb = Vector3.new, CFrame.new, CFrame.Angles, Color3.fromRGB
local ease, pi2, rad = T.ease, math.pi * 2, math.rad
local GOLD, MAGENTA, VIOLETT, HELL = rgb(255, 205, 90), rgb(236, 84, 255), rgb(150, 84, 255), rgb(246, 232, 255)
local M = {}
M.BILD = { scheibe = "rbxassetid://112012581906885", ringbunt = "rbxassetid://140575163007350", ring = "rbxassetid://110051263161782", stern = "rbxassetid://116423611595442", nebel = "rbxassetid://109618044337832", strom = "rbxassetid://84349883530346", bahn = "rbxassetid://124530698156523",
	all1 = "rbxassetid://104386254913593", all2 = "rbxassetid://114775778351768", all3 = "rbxassetid://95981929605859", all4 = "rbxassetid://101641259224133", zenit = "rbxassetid://86773688653461", riss = "rbxassetid://75176561621268",
	schein = "rbxassetid://80808897877359", welle = "rbxassetid://116871620573416", streifen = "rbxassetid://116882671825562" }

function M.laden()
	local l = {}
	for _, id in M.BILD do table.insert(l, id) end
	T.halten(l)
	local modelle = RS:WaitForChild("SzenenModelle"):WaitForChild("Weltall")
	pcall(function() game:GetService("ContentProvider"):PreloadAsync({ modelle }) end)
	pcall(function() game:GetService("ContentProvider"):PreloadAsync(l) end)
end

-- Mitte des schwarzen Lochs, von Cosmic.lua mitbenutzt (fuss = Boden unter der Figur)
function M.lochOrt(fuss, vorne) return fuss + vorne * 23 + V(0, 14, 0) end
local RAND = 11.5 -- Radius des Lochs, wenn es am groessten ist

-- Licht der Welt: f = { hell, draussen, innen, luft, dunst, blitz = { dazu, draussen, innen } }; gibt setzen(x, blitz) zurueck, x = 0 stellt den Tag wieder her. Auch fuer Lichtgott.lua
function M.licht(f)
	local atm, sonne, tiefe = Lighting:FindFirstChildOfClass("Atmosphere"), Lighting:FindFirstChildOfClass("SunRaysEffect"), Lighting:FindFirstChildOfClass("DepthOfFieldEffect")
	local tag = { Lighting.Brightness, Lighting.OutdoorAmbient, Lighting.Ambient, Lighting.EnvironmentDiffuseScale }
	local luft = atm and { atm.Color, atm.Decay, atm.Density, atm.Haze }
	local sonneStark, unscharf = sonne and sonne.Intensity, tiefe and tiefe.Enabled
	local nachtAn = false
	return function(x, hell)
		if x <= 0 then
			if not nachtAn then return end
			nachtAn = false
		else nachtAn = true end
		Lighting.Brightness = tag[1] + (f.hell + f.blitz[1] * hell - tag[1]) * x
		Lighting.OutdoorAmbient, Lighting.Ambient = tag[2]:Lerp(f.draussen:Lerp(f.blitz[2], hell), x), tag[3]:Lerp(f.innen:Lerp(f.blitz[3], hell), x)
		Lighting.EnvironmentDiffuseScale = tag[4] + (0.3 - tag[4]) * x
		if atm then atm.Color, atm.Decay, atm.Density, atm.Haze = luft[1]:Lerp(f.luft, x), luft[2]:Lerp(f.dunst, x), luft[3] + (0.1 - luft[3]) * x, luft[4] * (1 - x) end
		if sonne then sonne.Intensity = sonneStark * (1 - x) end
		if tiefe and unscharf then tiefe.Enabled = x <= 0 end
	end
end
-- Was am Anfang der Wiese hoch in den Himmel ragt (Welttor, Ballons, Schwebeinseln), wird solange unsichtbar, sonst verdeckt es Planeten und Riss. Gibt setzen(x) zurueck
function M.freieSicht(rundum) -- rundum: auch hinter dem Wurfplatz
	local hoch, hochAn, schild = {}, 0, nil
	local map = workspace:FindFirstChild("Map")
	local function merke(x) if x:IsA("BasePart") then table.insert(hoch, x) end for _, k in x:GetDescendants() do if k:IsA("BasePart") then table.insert(hoch, k) end end end
	local tal, kessel, plus = map and map:FindFirstChild("Tal"), map and map:FindFirstChild("Gelaende"), map and map:FindFirstChild("WeltPlus")
	tal, kessel, plus = tal and tal:FindFirstChild("Wiese"), kessel and kessel:FindFirstChild("KesselDeko"), plus and plus:FindFirstChild("Wiese")
	if tal then for _, x in tal:GetChildren() do if x:IsA("BasePart") then merke(x) if x.Name == "BiomName" then schild = x:FindFirstChildWhichIsA("LayerCollector", true) end end end end
	if kessel then for _, x in kessel:GetChildren() do if x:IsA("BasePart") and x.Position.Y > 112 and x.Position.Z > -20 and math.abs(x.Position.X) < 150 then merke(x) end end end
	if plus then for _, x in plus:GetChildren() do if x.Name == "Ballon" or x.Name == "Bogen" or x.Name == "Muehle" or x.Name == "Fluegel" or x.Name == "Baumhaus" then merke(x) end end end
	local fern = map and map:FindFirstChild("Fernsicht") -- im Spiel liegt das meiste davon hier (Muehlen, Baumhaeuser, Schwebeinseln)
	if fern then for _, f in fern:GetChildren() do if f.Name:match("^Streifen[01]_") or rundum and f.Name:match("^Streifen%-?[12]_") then for _, x in f:GetChildren() do if x:IsA("BasePart") and x.Position.Y > (if x.Name == "Teil" or x.Name == "Glut" or x.Name == "Insel" then 60 elseif rundum then 92 else 112) and (rundum or x.Position.Z > -20) and math.abs(x.Position.X) < (if rundum then 270 else 160) then merke(x) end end end end end
	if rundum then -- Baeume oben auf den Haengen quer zum Wurfplatz stehen sonst vor dem Lichtgott
		for _, f in fern and fern:GetChildren() or {} do for _, x in f:GetChildren() do if x:IsA("BasePart") and x.Name:match("^Baum") and x.Position.Y > 60 and x.Position.Z > -62 and x.Position.Z < 58 and math.abs(x.Position.X) < 270 then table.insert(hoch, x) end end end
	end
	local schildAn = schild and schild.Enabled
	return function(x)
		x = math.floor(x * 20 + 0.5) / 20
		if x == hochAn then return end
		hochAn = x
		for _, p in hoch do p.LocalTransparencyModifier = x end
		if schild then schild.Enabled = schildAn and x < 0.5 end
	end
end

-- o = { hrp, cam, ordner, start = lauf.start, mitte = function() -> Ort, Durchmesser }, z = { wandel, loch, still, hinein, weiss, knall, stabil, ende, flug }
function M.neu(o, z)
	local hrp, cam = o.hrp, o.cam
	local ruhig, wenig = Buehne.kameraRuhig(), Buehne.wenigBlitz()
	local viel = if UIS.TouchEnabled then 0.6 else 1
	local vorne, rechts = hrp.CFrame.LookVector, hrp.CFrame.RightVector
	local fuss = V(hrp.Position.X, hrp.Position.Y - 2.7, hrp.Position.Z)
	local loch = M.lochOrt(fuss, vorne)
	local rng = Random.new()
	local w = { wack = 0 }
	local s = T.neu("Weltall", o.ordner, M.BILD)
	local vorrat = RS.SzenenModelle.Weltall
	local strahl = RaycastParams.new()
	strahl.FilterDescendantsInstances = { hrp.Parent, o.ordner }
	local function boden(ort) -- Hoehe des Bodens an dieser Stelle
		local r = workspace:Raycast(V(ort.X, fuss.Y + 30, ort.Z), V(0, -70, 0), strahl)
		return if r then r.Position.Y else fuss.Y - 2
	end
	-- Richtung am Himmel: Winkel von vorn nach rechts, Hoehe ueber dem Horizont
	local function richtung(win, hoch) return (vorne * math.cos(win) + rechts * math.sin(win)) * math.cos(hoch) + V(0, math.sin(hoch), 0) end

	-- ---------- bewegte Modelle: alle in einer Liste, einmal je Bild verschoben ----------
	local teile, ziele = {}, {}
	local function modell(name, neon)
		local p = vorrat[name]:Clone()
		if neon then p.TextureID, p.Material, p.Color = "", Enum.Material.Neon, neon end
		p.CFrame, p.Parent = T.WEG, s.ordner
		local m = { p = p, form = p.Size, g = 1, nr = #teile + 1 }
		teile[m.nr], ziele[m.nr] = p, T.WEG
		return m
	end
	local function klotz(farbe, rund)
		local p = s.teil("Klotz", farbe)
		p.Transparency, p.Size, p.CFrame = 0, V(1, 1, 1), T.WEG
		if rund then p.Shape, p.Material = Enum.PartType.Ball, Enum.Material.SmoothPlastic end
		local m = { p = p, form = V(1, 1, 1), g = 1, nr = #teile + 1 }
		teile[m.nr], ziele[m.nr] = p, T.WEG
		return m
	end
	local function setz(m, cf, g)
		if g < 0.02 then ziele[m.nr] = T.WEG return end
		if math.abs(m.g - g) > 0.008 * g then m.g = g m.p.Size = m.form * g end
		ziele[m.nr] = cf
	end

	-- ---------- Himmel: Kuppel aus 8 Feldern und 8 Dreiecken, haengt an der Kamera, dreht sich aber nicht mit ----------
	local kuppel, dach = {}, {}
	for i = 1, 8 do
		kuppel[i], dach[i] = s.flaeche("all" .. ((i - 1) % 4 + 1), nil, 0, 1), s.flaeche("zenit", nil, 0, 1)
		dach[i].e.Segments = 8
	end
	local riss = s.flaeche("riss", nil, 0, 1)
	local function himmel(cf, alpha)
		local R = 1500
		for i = 1, 8 do
			local d = richtung((i - 0.5) * pi2 / 8 + 0.35, 0)
			s.zeig(kuppel[i], CFrame.lookAlong(cf.Position + d * R + V(0, 0.49 * R, 0), d), 0.8284 * R * 1.004, 1.404 * R, alpha)
			local kante, spitze = d * R + V(0, 1.19 * R, 0), V(0, 1.85 * R, 0)
			local auf = spitze - kante
			s.zeig(dach[i], CFrame.lookAt(cf.Position + (kante + spitze) / 2, cf.Position + (kante + spitze) / 2 + auf:Cross(d:Cross(Vector3.yAxis)).Unit, auf.Unit), 0.8284 * R * 1.004, auf.Magnitude, alpha)
			if dach[i].e.Enabled and alpha > 0.0151 then dach[i].e.Width0 = 0 end
		end
	end

	-- ---------- Planeten ----------
	local planeten = {
		{ modell("Lila"), win = rad(-13), hoch = rad(37), weit = 560, gr = 84, dreh = 0.05, ab = 0 },
		{ modell("Eis"), win = rad(18), hoch = rad(33), weit = 520, gr = 38, dreh = 0.09, ab = 0.14 },
		{ modell("Orange"), win = rad(7), hoch = rad(47), weit = 500, gr = 22, dreh = 0.07, ab = 0.26 },
	}
	local ringe = { modell("RingA"), modell("RingB") }
	local brocken = {}
	for i = 1, 11 do brocken[i] = { klotz(({ rgb(255, 150, 50), rgb(226, 104, 30) })[i % 2 + 1]), ort = V(rng:NextNumber(0.75, 1.75), rng:NextNumber(-0.5, 0.7), rng:NextNumber(-0.3, 0.3)), gr = rng:NextNumber(0.07, 0.17) } brocken[i][1].p.Material = Enum.Material.SmoothPlastic end

	-- ---------- Scherben des Tageshimmels ----------
	local scherben = {}
	for i = 1, math.floor(20 * viel) do
		local seite = if i % 2 == 0 then 1 else -1
		local win = seite * rad(rng:NextNumber(32, 78))
		scherben[i] = { modell("Scherbe" .. (i % 5 + 1)), win = win, hoch = rad(rng:NextNumber(14, 62)), weit = rng:NextNumber(190, 330), gr = rng:NextNumber(34, 78), zeit = z.wandel + 0.3 + rng:NextNumber(0, 0.35),
			achse = rng:NextUnitVector(), dreh = rng:NextNumber(0.15, 0.4) * seite, lage = W(rng:NextNumber(-0.7, 0.7), 0, rng:NextNumber(-0.8, 0.8)) }
	end

	-- ---------- Schwarzes Loch ----------
	local kugel = s.teil("Loch", Color3.new())
	kugel.Shape = Enum.PartType.Ball
	local hof, scheibe2, scheibe, photon = s.flaeche("scheibe", nil, 0.6, 1), s.flaeche("scheibe", nil, 0.7, 0.9), s.flaeche("scheibe", nil, 0.25, 1.5), s.flaeche("ring", HELL, 1, 3)
	local glut, kern, sternlicht = s.flaeche("schein", MAGENTA, 1, 1.6), s.flaeche("schein", HELL, 1, 3), s.flaeche("stern", nil, 1, 3)
	local nebel = {}
	for i = 1, 5 do nebel[i] = { s.flaeche("nebel", nil, 0.9, 1.2), win = (i - 3) * 0.55 + rng:NextNumber(-0.1, 0.1), hoch = rng:NextNumber(0.1, 0.5), weit = rng:NextNumber(90, 150), dreh = rng:NextNumber(0, pi2) } end
	local anker = s.teil("Anker", Color3.new())
	anker.Size, anker.CFrame = V(0.1, 0.1, 0.1), CFrame.identity
	local stroeme = {}
	for i = 1, math.floor(10 * viel) do
		local a0, a1, b = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
		b.Attachment0, b.Attachment1, b.Texture, b.TextureMode, b.TextureLength, b.FaceCamera, b.Segments = a0, a1, M.BILD.strom, Enum.TextureMode.Static, 34, true, 24
		b.LightEmission, b.LightInfluence, b.Brightness, b.Enabled = 0.5, 0, 0.95, false
		a0.Parent, a1.Parent, b.Parent = anker, anker, anker
		stroeme[i] = { a0 = a0, a1 = a1, b = b, w = i / 10 * pi2 / viel + rng:NextNumber(-0.2, 0.2), r = rng:NextNumber(34, 52), h = rng:NextNumber(-8, 16), br = rng:NextNumber(3, 6.5) }
	end
	local lampe = Instance.new("PointLight")
	lampe.Color, lampe.Range, lampe.Brightness, lampe.Parent = rgb(255, 150, 220), 60, 0, kugel

	-- ---------- Truemmer: loesen sich, kreisen ums Loch, fallen hinein, kommen mit dem Urknall zurueck ----------
	local truemmer = {}
	for i = 1, math.floor(38 * viel) do
		local k = i % 10
		local name = if k < 3 then "Insel" .. (k + 1) elseif k < 6 then "Brett" elseif k == 6 or k == 7 then "Zaun" else "Stein" .. (k - 7)
		local win, r = i * 2.4 + rng:NextNumber(-0.3, 0.3), rng:NextNumber(13, 38)
		local ab = loch + V(math.cos(win) * r, 0, math.sin(win) * r)
		if name == "Brett" and i % 2 == 0 then -- diese kommen vom Deck, rund um die Figur
			local q = rng:NextNumber(0, pi2)
			ab = fuss + rechts * math.cos(q) * rng:NextNumber(5, 11) + vorne * (math.sin(q) * 7 - 5)
		end
		local rel = ab - loch
		truemmer[i] = { modell(name), r = math.max(13, V(rel.X, 0, rel.Z).Magnitude), w = math.atan2(rel.Z, rel.X), y0 = boden(ab) - loch.Y - 0.4, y1 = rng:NextNumber(-5, 9), zeit = z.loch + 0.15 + (z.still - z.loch - 0.7) * rng:NextNumber() ^ 1.2,
			dreh = V(rng:NextNumber(-1, 1), rng:NextNumber(-1.5, 1.5), rng:NextNumber(-1, 1)), gier = rng:NextNumber(0, pi2), v = rng:NextNumber(0.24, 0.42), gr = (if name:sub(1, 5) == "Stein" then rng:NextNumber(0.7, 1.9) elseif name:sub(1, 5) == "Insel" then rng:NextNumber(0.55, 1.35) else rng:NextNumber(0.75, 1.05)),
			weg = rng:NextUnitVector(), weit = rng:NextNumber(20, 46), spaet = rng:NextNumber(0, 0.22) }
	end
	local rueck = math.atan2(-vorne.Z, -vorne.X) -- Winkel vom Loch zur Figur
	local wuerfel = {}
	for i = 1, math.floor(30 * viel) do
		local r = rng:NextUnitVector()
		wuerfel[i] = { klotz(({ GOLD, MAGENTA, VIOLETT, rgb(255, 160, 60) })[i % 4 + 1]), weg = V(r.X, r.Y * 0.8 + 0.15, r.Z), v = rng:NextNumber(34, 95), gr = rng:NextNumber(0.5, 1.9), dreh = rng:NextUnitVector() * rng:NextNumber(2, 7) }
	end
	-- Urknall und Planetenbahnen
	local wellen = { s.flaeche("ringbunt", nil, 1, 2.6), s.flaeche("ring", MAGENTA, 1, 2.6), s.flaeche("ringbunt", nil, 1, 2.6), s.flaeche("ring", VIOLETT, 1, 2.2) }
	local bodenwelle = s.flaeche("welle", rgb(222, 190, 255), 0.6, 1.3)
	local streifen = { s.flaeche("streifen", HELL, 1, 1.3), s.flaeche("streifen", rgb(255, 214, 150), 1, 1.3) }
	local bahnen = { { s.flaeche("bahn", nil, 0.3, 1.3), gr = 1.62, lage = W(rad(14), 0, rad(-11)), v = 0.9 }, { s.flaeche("bahn", nil, 0.3, 1.3), gr = 1.95, lage = W(rad(-12), 0, rad(15)), v = -0.65 } }
	local monde = {}
	for i, art in { "Orange", "Eis", "Lila", "Eis", "Orange" } do monde[i] = { modell(art), bahn = bahnen[i % 2 + 1], w = i * 2.5, gr = ({ 0.06, 0.055, 0.085, 0.035, 0.035 })[i] } end

	local nacht = M.licht({ hell = 1.15, draussen = rgb(104, 72, 176), innen = rgb(66, 42, 128), luft = rgb(58, 30, 120), dunst = rgb(36, 16, 84), blitz = { 1.6, rgb(255, 214, 240), rgb(214, 160, 220) } })
	local freieSicht = M.freieSicht()
	local name = "Weltall"
	function w.weg()
		if w.fertig then return end
		w.fertig = true
		RunService:UnbindFromRenderStep(name)
		nacht(0, 0)
		freieSicht(0)
		s.weg()
	end

	-- ---------- Ablauf ----------
	local letzte, uhr, los, dreh = 0, 0, nil, 0
	-- Glutscheibe: schraeg von oben zu sehen, leicht gekippt (wie ein Hut um das Loch)
	local d0 = (fuss + V(0, 5, 0) - vorne * 14 - loch).Unit
	local auf0 = (Vector3.yAxis - d0 * d0.Y).Unit
	auf0 = CFrame.fromAxisAngle(d0, rad(16)) * auf0
	local lage = CFrame.lookAlong(loch, -(auf0 * math.cos(rad(20)) + d0 * math.sin(rad(20))).Unit, auf0)
	local stromDa = false -- Strahlen ohne fertiges Bild waeren weisse Flaechen
	local function schritt()
		local t = os.clock() - o.start
		local dt = math.clamp(t - letzte, 0, 0.1)
		letzte = t
		local a, b = t - z.flug, t - z.knall
		if not hrp.Parent or a > 1.6 then w.weg() return end
		local cf, fov, g = cam.CFrame, cam.FieldOfView, cam.ViewportSize
		local seiten = g.X / g.Y
		local schmal = math.clamp((seiten - 0.5) / 1.1, 0, 1) -- Handy hochkant: Planeten naeher zur Mitte
		s.vorladen = cf
		local mitte, D = o.mitte()
		if a < 0 and mitte then los = mitte else mitte = los or loch end
		local steht = ease(t, z.still - 0.12, z.still + 0.06) * (1 - ease(t, z.hinein - 0.05, z.hinein + 0.1))
		local gang = if b < 0 then 1 - 0.97 * steht else 1
		uhr += dt * gang
		local lade = ease(t, z.loch, z.still)
		local rein = math.clamp((t - z.hinein) / (z.weiss - z.hinein), 0, 1)
		local da = if a < 0 then 1 else 0
		w.wack *= math.exp(-dt * 6)

		-- Himmel: erst ein kleiner zitternder Riss, dann bricht er bis ueber den Bildrand auf
		local r1 = T.feder(t, z.wandel - 0.05, 0.5)
		local r2 = math.clamp((t - z.wandel - 0.32) / 0.95, 0, 1)
		local auf = ease(t, z.wandel + 0.8, z.wandel + 1.2)
		local gross = (330 * r1 * (1 + 0.04 * math.sin(t * 60)) + 9200 * r2 ^ 2.3)
		local rd = richtung(rad(-2), rad(33))
		s.zeig(riss, CFrame.lookAlong(cf.Position + rd * 1420, rd) * W(0, 0, 0.3 + 0.25 * r2), gross, gross, if t > z.wandel - 0.05 and auf < 1 then da else 0)
		himmel(cf, auf * da)
		if t > z.wandel + 0.3 and not w.brach then w.brach = true w.wack = 0.3 end
		local hell = math.exp(-math.max(0, b) * 3.4) * (if b >= 0 then 1 else 0)
		nacht(ease(t, z.wandel + 0.25, z.wandel + 1.25) * da, hell * (if wenig then 0.25 else 1))

		freieSicht(ease(t, z.wandel, z.wandel + 0.5))
		for _, p in planeten do -- fliegen aus der Tiefe heran
			local x = math.clamp((t - z.wandel - 0.85 - p.ab) / 0.9, 0, 1)
			x = 1 - (1 - x) ^ 3
			local win = p.win * (0.52 + 0.48 * schmal)
			p.cf = C(cf.Position + richtung(win, p.hoch * (1.1 - 0.1 * schmal)) * p.weit) * CFrame.lookAlong(Vector3.zero, vorne).Rotation
			p.g = if a < 0 then p.gr * x * (if p.ab == 0 then 0.72 + 0.28 * schmal else 0.8 + 0.2 * schmal) else 0
			setz(p[1], p.cf * W(rad(8), 0, rad(-14)) * W(0, p.ab * 9 + uhr * p.dreh, 0), p.g)
		end
		for i, r in ringe do setz(r, planeten[1].cf * W(rad(20), 0, rad(-19)) * W(0, uhr * 0.1 * i, 0), planeten[1].g) end
		local p3 = planeten[3]
		for i, k in brocken do setz(k[1], p3.cf * W(rad(8), 0, rad(-14)) * C(k.ort * p3.g + V(0, math.sin(uhr + i) * 0.8, 0)) * W(uhr * 0.5 + i, uhr * 0.4, i), k.gr * p3.g) end

		-- Himmelsscherben: platzen vom Riss weg und bleiben am Rand haengen
		for _, k in scherben do
			local x = math.clamp((t - k.zeit) / 1.1, 0, 1)
			local y = 1 - (1 - x) ^ 3
			local d = richtung(k.win * (0.15 + 0.85 * y) * (0.7 + 0.3 * schmal), rad(33) + (k.hoch - rad(33)) * y)
			local weit = 620 + (k.weit - 620) * y + (if b > 0 then 120 * (1 - math.exp(-3 * b)) else 0)
			setz(k[1], C(cf.Position + d * weit) * CFrame.lookAlong(Vector3.zero, d).Rotation * k.lage * CFrame.fromAxisAngle(k.achse, k.dreh * uhr + 3.5 * (1 - y)), if a < 0 and x > 0 then k.gr * math.min(1, x * 6) * (1.6 - 0.6 * y) else 0)
		end
		for i, n in nebel do
			local d = richtung(n.win, n.hoch)
			s.zeig(n[1], CFrame.lookAlong(fuss + d * n.weit, d) * W(0, 0, n.dreh), 75 + i * 9, 75 + i * 9, 0.34 * auf * da * (1 - 0.8 * rein * (if b < 0 then 1 else 0)))
		end

		-- Schwarzes Loch: waechst, glueht, faellt in sich zusammen
		local R = if b >= 0 then 0 else (3 * T.feder(t, z.loch, 0.9) + (RAND - 3) * ease(t, z.loch + 0.5, z.still)) * (1 + 0.012 * math.sin(uhr * 21)) * (1 - ease(t, z.hinein + 0.12, z.weiss))
		kugel.Transparency = if R > 0.05 then 0 else 1
		kugel.Size, kugel.CFrame = V(1, 1, 1) * math.max(0.05, 2 * R), C(loch)
		local zurCam = cf.Position - loch
		local L = math.max(zurCam.Magnitude, R + 1)
		zurCam = zurCam.Unit
		dreh += dt * gang * (1.1 + 2.2 * lade + 9 * rein)
		local an = if R > 0.05 then 1 else 0
		s.zeig(scheibe, lage * W(0, 0, -dreh), 5.4 * R, 5.4 * R, an)
		s.zeig(scheibe2, lage * C(0, 0, 0.12) * W(0, 0, -dreh * 0.6 + 1), 7.4 * R, 7.4 * R, 0.35 * an)
		local vor = R * 0.25
		local umriss = 2 * (L - vor) * math.tan(math.asin(math.min(0.95, R / L)))
		s.zeig(hof, CFrame.lookAlong(loch - zurCam * R * 0.3, -zurCam) * W(0, 0, -dreh * 0.5), umriss * 2.25, umriss * 2.25, 0.35 * an)
		s.zeig(photon, CFrame.lookAlong(loch + zurCam * vor, -zurCam), umriss * 1.135, umriss * 1.135, an * (0.85 + 0.15 * math.sin(uhr * 9)))
		s.zeig(glut, CFrame.lookAlong(loch - zurCam * (R + 2), -zurCam), R * 6, R * 6, 0.22 * an)
		lampe.Brightness = (if b < 0 then 1.3 * lade * (1 - rein) else 5 * hell + 1.1) * da * (if wenig then 0.4 else 1)
		lampe.Color = if b < 0 then rgb(214, 176, 255) else rgb(216, 176, 255)

		stromDa = stromDa or s.bereit(M.BILD.strom)
		local zug = ease(t, z.loch + 0.25, z.still - 0.5) * (1 - ease(t, z.hinein + 0.1, z.weiss - 0.02))
		for _, k in stroeme do
			local sicht = b < 0 and zug > 0.02 and stromDa
			if k.b.Enabled ~= sicht then k.b.Enabled = sicht end
			if sicht then
				local win = k.w - 0.35 * uhr * 2
				local r = k.r * (1 - 0.15 * lade) * (1 - 0.85 * rein)
				local aussen = loch + V(math.cos(win) * r, k.h * (1 - rein), math.sin(win) * r)
				local quer = V(-math.sin(win), 0, math.cos(win))
				local innen = loch + V(math.cos(win - 1.3) * R * 1.15, 0, math.sin(win - 1.3) * R * 1.15)
				k.a0.CFrame = CFrame.lookAt(aussen, aussen - quer) * W(0, rad(90), 0)
				k.a1.CFrame = CFrame.lookAt(innen, innen - V(-math.sin(win - 1.3), 0, math.cos(win - 1.3)) + (loch - innen) * 0.05) * W(0, rad(90), 0)
				k.b.CurveSize0, k.b.CurveSize1 = r * 0.6, r * 0.35
				k.b.Width0, k.b.Width1 = k.br * 1.5, k.br * 0.35
				k.b.TextureSpeed = if steht > 0.5 then 0 else 0.5 + 1.1 * lade
				k.b.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.3, 1 - 0.38 * zug), NumberSequenceKeypoint.new(0.85, 1 - 0.55 * zug), NumberSequenceKeypoint.new(1, 1) })
			end
		end

		-- Truemmer
		for i, k in truemmer do
			local h = math.clamp((uhr - k.zeit) / 1.5, 0, 1) -- uhr = Zeit, die im Stillstand anhaelt
			local lg, gr = T.WEG, 0
			if t > k.zeit then
				local hoch = 1 - (1 - h) ^ 2.4
				local lauf = math.max(0, uhr - k.zeit)
				if b < 0 then
					local win = k.w - k.v * lauf * (0.5 + 0.9 * lauf)
					local nah = math.max(0, math.cos(win - rueck) - 0.55) -- vor der Figur und der Kamera hoeher fliegen
					local x = math.clamp((t - z.hinein - k.spaet) / (z.weiss - z.hinein - 0.24), 0, 1)
					x = x * x
					local r = math.max(RAND + 4, k.r * (1 - 0.3 * lade)) * (1 - x)
					k.ort = loch + V(math.cos(win - 1.6 * x) * r, (k.y0 + (k.y1 + 17 * nah - k.y0) * hoch + 0.3 * math.sin(uhr * 2 + i) * h) * (1 - x), math.sin(win - 1.6 * x) * r)
					gr = math.min(1, lauf * 6) * (1 - 0.85 * x) * (if x >= 1 then 0 else 1)
				else -- Urknall wirft alles weit hinaus, danach sinkt es langsam und loest sich auf
					local x = 1 - math.exp(-4.2 * b)
					local weg = V(k.weg.X, math.abs(k.weg.Y) * 0.8 + 0.05, k.weg.Z)
					if weg:Dot(-vorne) > 0.45 then weg = (weg + vorne * 1.1).Unit end
					k.ort = loch + weg * (4 + k.weit * x) - V(0, 1.1 * b * b, 0)
					gr = math.min(1, b * 9) * (1 - ease(t, z.ende - 0.5 + k.spaet, z.flug - 0.15))
				end
				lg = C(k.ort) * W(0, k.gier, 0) * W(k.dreh.X * lauf * 0.55, k.dreh.Y * lauf * 0.55, k.dreh.Z * lauf * 0.55)
				gr *= ease((k.ort - cf.Position).Magnitude, 7, 13) * ease((k.ort - fuss - V(0, 3, 0)).Magnitude, 4, 7)
			end
			setz(k[1], lg, k.gr * gr)
		end
		for _, k in wuerfel do
			local x = if b >= 0 then b / 1.5 else 1
			setz(k[1], C(loch + k.weg * (3 + k.v * (1 - math.exp(-2.6 * math.max(b, 0))) / 1.3)) * W(k.dreh.X * b, k.dreh.Y * b, k.dreh.Z * b), if x < 1 then k.gr * math.min(1, b * 12) * (1 - x * x) * ease((loch + k.weg * (3 + k.v * (1 - math.exp(-2.6 * math.max(b, 0))) / 1.3) - cf.Position).Magnitude, 12, 24) else 0)
		end

		-- Urknall
		local x = math.max(b, 0)
		s.zeig(kern, CFrame.lookAlong(loch, -zurCam), 14 + 44 * x, 14 + 44 * x, if b >= 0 then (if wenig then 0.35 else 0.9) * (1 - ease(x, 0.08, 0.7)) else 0)
		local st = if b >= 0 then 1 - ease(x, 0.15, 0.95) elseif t > z.weiss then ease(t, z.weiss, z.knall) * 0.9 else 0
		if wenig then st *= 0.4 end
		local sg = if b >= 0 then 120 - 50 * x else 5 + 9 * st
		s.zeig(sternlicht, CFrame.lookAlong(loch + zurCam * 1.5, -zurCam), sg, sg, st)
		for i, k in wellen do
			local y = math.clamp((b - (i - 1) * 0.1) / (0.95 + 0.12 * i), 0, 1)
			local d = 6 + (70 + 38 * i) * (1 - (1 - y) ^ 2.6)
			s.zeig(k, CFrame.lookAlong(loch, -zurCam) * W(rad(({ 0, 52, 24, -58 })[i]), rad(({ 0, 16, -22, -12 })[i]), 0), d, d, if b >= 0 and y > 0 then (1 - y) ^ 1.1 * (if wenig then 0.6 else 1) else 0)
		end
		local y = math.clamp(b / 1.3, 0, 1)
		local bd = 10 + 150 * (1 - (1 - y) ^ 3)
		s.zeig(bodenwelle, C(loch.X, fuss.Y - 1.6, loch.Z) * W(-math.pi / 2, 0, b), bd, bd, if b >= 0 then (1 - y) ^ 1.3 * 0.9 else 0)
		local stoss = if a >= 0 then a else b
		for i, l in streifen do
			local m = 1.3 + 1.6 * stoss + 0.4 * i
			s.schirm(l, cf, fov, seiten, 3, m * math.max(1, 1 / seiten), m * math.max(1, seiten), if stoss >= 0 and not ruhig then 0.75 * (1 - ease(stoss, 0.1, 0.6)) else 0, 0, 0, i * 1.3 + 0.4)
		end

		-- Planetenbahnen um die fertige Blase
		local bn = ease(t, z.stabil - 0.5, z.stabil + 0.25) * (1 - ease(t, z.flug - 0.5, z.flug - 0.1))
		for _, k in bahnen do s.zeig(k[1], C(mitte) * k.lage * W(-math.pi / 2, 0, 0), D * k.gr / 0.95 * (0.6 + 0.4 * bn), D * k.gr / 0.95 * (0.6 + 0.4 * bn), 0.9 * bn) end
		for _, k in monde do
			local q = k.w + uhr * k.bahn.v
			local r = D * k.bahn.gr / 2 * (0.6 + 0.4 * bn)
			setz(k[1], C(mitte) * k.bahn.lage * C(math.cos(q) * r, 0, math.sin(q) * r) * W(0, uhr * 0.8, 0), D * k.gr * bn)
		end

		workspace:BulkMoveTo(teile, ziele, Enum.BulkMoveMode.FireCFrameChanged)
		s.balken(seiten, ease(t, 0.1, 0.6) * (1 - ease(a, 0.15, 0.6)))
		local blitz = if a >= 0 then 0.6 * (1 - ease(a, 0.02, 0.26)) elseif b >= 0.1 then 0.45 * (1 - ease(b, 0.1, 0.34)) else 0
		s.blitz(HELL, blitz * (if wenig then 0.22 else 1))
	end
	RunService:UnbindFromRenderStep(name)
	RunService:BindToRenderStep(name, Enum.RenderPriority.Last.Value + 5, function()
		local ok, e = pcall(schritt)
		if not ok then warn("Weltall:", e) w.weg() end
	end)
	return w
end

return M
