-- Bubble Safari: Unwetter (ModuleScript). Das grosse Gewitter um OVERCHARGE, nur beim eigenen Spieler (Regie: Overcharge.eigen + Buehne). Rein optisch, an der Map wird nichts veraendert.
--   drei Einschlaege kommen naeher | Boden reisst auf, Schollen steigen, Blitze fahren in die Blase | Stille | Riesenblitz | geladene Blase unter dem Wolkenauge | Abschuss, Einschlaege jagen hinterher.
-- z = Zeitpunkte in echten Sekunden ab lauf.start. Raeumt sich selbst auf, auch wenn die Figur mitten drin verschwindet.
local Lighting, RunService, UIS = game:GetService("Lighting"), game:GetService("RunService"), game:GetService("UserInputService")
local RS = script.Parent
local T = require(RS:WaitForChild("SzenenTeile"))
local Buehne = require(RS:WaitForChild("Buehne"))
local V, C, rgb = Vector3.new, CFrame.new, Color3.fromRGB
local ease, pi2 = T.ease, math.pi * 2
local CYAN, HELL = rgb(90, 215, 255), rgb(222, 248, 255)
local M = {}
M.BILD = { sturm = "rbxassetid://103403949975708", schein = "rbxassetid://80808897877359", ring = "rbxassetid://116871620573416", staubwand = "rbxassetid://132782050972115", streifen = "rbxassetid://116882671825562",
	risse = "rbxassetid://88225216460290", linie = "rbxassetid://138416165203488" }
local FUNKE, RAUCH = "rbxasset://textures/particles/sparkles_main.dds", "rbxasset://textures/particles/smoke_main.dds"
local SCHOLLE = { { rgb(92, 196, 66), rgb(120, 78, 44) }, { rgb(156, 98, 52), rgb(96, 58, 32) }, { rgb(140, 142, 156), rgb(92, 94, 110) } } -- Deckel, Unterseite: Wiese, Bretter, Stein

function M.laden()
	local l = {}
	for _, id in M.BILD do table.insert(l, id) end
	T.halten(l)
	pcall(function() game:GetService("ContentProvider"):PreloadAsync(l) end)
end

-- o = { hrp, head, cam, ordner, start = lauf.start, mitte = function() -> Ort, Durchmesser }, z = { puls = {..3}, verlust, sog, stopp, bumm, ende, flug }
function M.neu(o, z)
	local hrp, cam = o.hrp, o.cam
	local ruhig, wenig = Buehne.kameraRuhig(), Buehne.wenigBlitz()
	local viel = if UIS.TouchEnabled then 0.6 else 1
	local vorne, rechts = hrp.CFrame.LookVector, hrp.CFrame.RightVector
	local fuss = V(hrp.Position.X, hrp.Position.Y - 2.7, hrp.Position.Z)
	local rng = Random.new()
	local w = { wack = 0, zuck = 0 }
	local s = T.neu("Unwetter", o.ordner, M.BILD)
	local strahl = RaycastParams.new()
	strahl.FilterDescendantsInstances = { hrp.Parent, o.ordner }
	local function boden(ort) -- Hoehe des Bodens an dieser Stelle
		local r = workspace:Raycast(V(ort.X, fuss.Y + 45, ort.Z), V(0, -90, 0), strahl)
		return V(ort.X, if r then r.Position.Y else fuss.Y - 2, ort.Z)
	end
	local auge = fuss + vorne * 6 + V(0, 125, 0) -- das Loch in den Wolken, aus dem die Blitze kommen

	local himmel = s.flaeche("sturm", rgb(170, 215, 255), 0, 1.6)
	local wolken = {}
	for i = 1, 3 do wolken[i] = s.flaeche("ring", ({ rgb(150, 178, 235), rgb(112, 136, 200), rgb(84, 104, 168) })[i], 0, 1) end
	local augenlicht, saeule, kern = s.flaeche("schein", CYAN, 1, 1.6), s.flaeche("schein", HELL, 1, 2.5), s.flaeche("schein", CYAN, 1, 1.5)
	local risse = { s.flaeche("risse", CYAN, 1, 5), s.flaeche("risse", CYAN, 1, 5) }
	local wellen = { s.flaeche("ring", rgb(214, 240, 255), 0.4, 1.2), s.flaeche("ring", HELL, 0.6, 1.3), s.flaeche("ring", rgb(214, 240, 255), 0.4, 1.2) }
	local streifen = { s.flaeche("streifen", HELL, 1, 1.3), s.flaeche("streifen", HELL, 1, 1.3) }
	local waende = {}
	for i = 1, 9 do waende[i] = { o = s.flaeche("staubwand", rgb(206, 220, 240), 0, 1), w = i / 9 * pi2 + rng:NextNumber(-0.3, 0.3), g = rng:NextNumber(0.8, 1.25) } end
	local wieseMitte = boden(fuss + vorne * 26)

	-- ---------- Blitze: gezackte Kette mit zwei Aesten ----------
	local halter = s.teil("Blitze", HELL)
	halter.Size, halter.CFrame = V(0.1, 0.1, 0.1), CFrame.identity
	local function kette(n)
		local k = { a = {}, b = {} }
		for i = 0, n do
			k.a[i] = Instance.new("Attachment")
			k.a[i].Parent = halter
		end
		for i = 1, n do
			local b = Instance.new("Beam")
			b.Attachment0, b.Attachment1, b.Texture, b.TextureMode, b.FaceCamera, b.Segments = k.a[i - 1], k.a[i], M.BILD.linie, Enum.TextureMode.Stretch, true, 1
			b.LightEmission, b.LightInfluence, b.Brightness, b.Color, b.Transparency, b.Enabled, b.Parent = 0.7, 0, 4, ColorSequence.new(HELL, CYAN), NumberSequence.new(0), false, halter
			k.b[i] = b
		end
		return k
	end
	local function legen(k, von, nach, zack)
		local n = #k.b
		for i = 0, n do
			local r = rng:NextUnitVector()
			local x, vor = 1 - (1 - i / n) ^ 1.8, 1 - (1 - math.max(0, i - 1) / n) ^ 1.8 -- unten, wo man ihn sieht, dichter gezackt
			local quer = (nach - von).Magnitude * math.max(0.02, x - vor) * zack
			k.a[i].WorldPosition = von:Lerp(nach, x) + (if i == 0 or i == n then Vector3.zero else V(r.X, r.Y * 0.4, r.Z) * quer * rng:NextNumber(0.4, 1))
		end
	end
	local vorrat = {}
	for i = 1, 6 do vorrat[i] = { teile = { kette(11), kette(5), kette(5) }, von = -9, bis = -9 } end
	local nr = 0
	local fleck = s.teil("Einschlag", HELL)
	fleck.Size = V(3, 0.2, 3)
	local spritzer = s.teilchen(fleck, { Texture = FUNKE, Color = ColorSequence.new(HELL, CYAN), Speed = NumberRange.new(22, 55), SpreadAngle = Vector2.new(70, 70), Acceleration = V(0, -60, 0), Drag = 1, Lifetime = NumberRange.new(0.35, 0.9), Size = NumberSequence.new(0.9, 0) })
	local dreck = s.teilchen(fleck, { Texture = RAUCH, LightEmission = 0, LightInfluence = 0.6, Color = ColorSequence.new(rgb(190, 190, 200)), Speed = NumberRange.new(8, 22), SpreadAngle = Vector2.new(60, 60), Drag = 2, Lifetime = NumberRange.new(0.7, 1.4), Size = NumberSequence.new(2, 8), Transparency = NumberSequence.new(0.45, 1) })
	local lampe = Instance.new("PointLight")
	lampe.Color, lampe.Range, lampe.Brightness, lampe.Parent = CYAN, 60, 0, fleck
	local lampeAb = -9
	-- breite = Staerke; einschlag = Funken, Dreck und Licht am unteren Ende
	local function blitz(t, von, nach, breite, dauer, einschlag, wack)
		nr = nr % #vorrat + 1
		local b = vorrat[nr]
		b.von, b.bis, b.breite = t, t + dauer, breite
		legen(b.teile[1], von, nach, 0.55)
		for i = 2, 3 do
			local ab = b.teile[1].a[rng:NextInteger(3, 7)].WorldPosition
			local r = rng:NextUnitVector()
			legen(b.teile[i], ab, ab + (nach - von) * rng:NextNumber(0.2, 0.32) + V(r.X, 0, r.Z).Unit * (nach - von).Magnitude * 0.22, 0.6)
		end
		w.wack = math.max(w.wack, wack or 0)
		w.zuck = math.max(w.zuck, math.min(1, breite / 5))
		if einschlag then
			fleck.CFrame = C(nach + V(0, 0.3, 0))
			spritzer:Emit(math.ceil(34 * viel))
			dreck:Emit(math.ceil(14 * viel))
			lampeAb = t
		end
	end

	-- ---------- Schollen: brechen aus dem Boden, schweben, kreisen nach dem Riesenblitz um die Blase ----------
	local teile, ziele, schollen = {}, {}, {}
	for i = 1, math.floor(18 * viel) do
		local art = SCHOLLE[i % 3 + 1]
		local g = rng:NextNumber(1, 2.5) * (if i % 5 == 0 then 1.5 else 1)
		local form = V(g * rng:NextNumber(0.9, 1.4), g * 0.35, g * rng:NextNumber(0.8, 1.2))
		local oben, unten, glut = s.teil("Scholle", art[1]), s.teil("Scholle", art[2]), s.teil("Glut", CYAN)
		oben.Size, unten.Size, glut.Size = form, V(form.X * 0.8, g * 0.6, form.Z * 0.78), V(form.X * 0.86, 0.14, form.Z * 0.84)
		oben.Material, unten.Material = Enum.Material.SmoothPlastic, Enum.Material.SmoothPlastic
		local win, r = i * 2.4 + rng:NextNumber(-0.3, 0.3), rng:NextNumber(8, 21)
		local ab = boden(fuss + vorne * (5 + math.cos(win) * r) + rechts * (math.sin(win) * r))
		schollen[i] = { ab = ab, w = math.atan2((ab - fuss):Dot(rechts), (ab - fuss):Dot(vorne) - 5), r = r, hoch = rng:NextNumber(2.5, 10), zeit = z.verlust + 0.05 + 0.75 * rng:NextNumber(), dreh = V(rng:NextNumber(-1, 1), rng:NextNumber(-1.6, 1.6), rng:NextNumber(-1, 1)),
			teile = { oben, unten, glut }, versatz = { CFrame.identity, C(0, -form.Y / 2 - g * 0.3, 0), C(0, -form.Y / 2, 0) }, flug = rng:NextUnitVector(), v = rng:NextNumber(30, 62) }
		for j = 1, 3 do
			table.insert(teile, schollen[i].teile[j])
			table.insert(ziele, T.WEG)
		end
	end

	-- ---------- Licht der Welt ----------
	local atm = Lighting:FindFirstChildOfClass("Atmosphere")
	local tag = { Lighting.Brightness, Lighting.OutdoorAmbient, Lighting.Ambient, Lighting.EnvironmentDiffuseScale, atm and atm.Color, atm and atm.Decay }
	local dunkel = false
	local function nacht(x, hell)
		if x <= 0 then
			if not dunkel then return end
			dunkel = false
		else dunkel = true end
		Lighting.Brightness = tag[1] + (0.2 + 2.2 * hell - tag[1]) * x
		Lighting.OutdoorAmbient, Lighting.Ambient = tag[2]:Lerp(rgb(58, 74, 128):Lerp(rgb(170, 220, 255), hell), x), tag[3]:Lerp(rgb(36, 46, 86):Lerp(rgb(130, 170, 220), hell), x)
		Lighting.EnvironmentDiffuseScale = tag[4] + (0.25 - tag[4]) * x
		if atm then atm.Color, atm.Decay = tag[5]:Lerp(rgb(26, 34, 72), x), tag[6]:Lerp(rgb(18, 24, 52), x) end
	end
	local name = "Unwetter"
	function w.weg()
		if w.fertig then return end
		w.fertig = true
		RunService:UnbindFromRenderStep(name)
		nacht(0, 0)
		s.weg()
	end

	-- ---------- Ablauf ----------
	local getan = {}
	local function einmal(n, t, ab, fn)
		if t >= ab and not getan[n] then
			getan[n] = true
			if t < ab + 0.4 then fn() end
		end
	end
	local naechster = 0
	local letzte, los = 0, nil
	local function schritt()
		local t = os.clock() - o.start
		local dt = math.clamp(t - letzte, 0, 0.1)
		letzte = t
		local a, b = t - z.flug, t - z.bumm
		if not hrp.Parent or a > 1.9 then w.weg() return end
		local cf, fov, g = cam.CFrame, cam.FieldOfView, cam.ViewportSize
		local seiten = g.X / g.Y
		s.vorladen = cf
		local mitte, D = o.mitte()
		if a < 0 and mitte then los = mitte else mitte = los or fuss + vorne * 4 + V(0, 5, 0) end
		local still = if b < 0 then ease(t, z.sog, z.stopp) else 0
		local dk = ease(t, 0.12, 1.05)
		w.wack *= math.exp(-dt * 6)
		w.zuck *= math.exp(-dt * (if wenig then 4 else 9))

		-- drei Einschlaege im Hintergrund, jeder naeher
		local hinten = (cf.LookVector * V(1, 0, 1)).Unit
		local quer = hinten:Cross(Vector3.yAxis)
		for i, wo in { { 62, -24, 3.2 }, { 40, 21, 3.6 }, { 21, -11, 4.2 } } do
			einmal("puls" .. i, t, z.puls[i], function()
				local ort = boden(V(cf.Position.X, 0, cf.Position.Z) + hinten * wo[1] + quer * wo[2])
				blitz(t, ort + V(rng:NextNumber(-25, 25), 130, rng:NextNumber(-25, 25)), ort, wo[3], 0.34, true, 0.05 + 0.05 * i)
			end)
		end
		-- Kontrollverlust: Blitze aus dem Wolkenauge in die Blase, immer dichter; nach dem Riesenblitz langsamer weiter
		if (t > z.verlust and t < z.sog) or (b > 0.55 and t < z.ende + 0.2) then
			if t > naechster then
				naechster = t + (if b > 0 then rng:NextNumber(0.16, 0.28) else 0.32 - 0.17 * ease(t, z.verlust, z.sog)) * (if wenig then 2 else 1)
				local r = rng:NextUnitVector()
				if b > 0 and rng:NextNumber() < 0.5 then -- aus der Blase in den Boden ringsum
					local win, weit = rng:NextNumber(0, pi2), rng:NextNumber(14, 30)
					blitz(t, mitte + r * D * 0.4, boden(mitte + V(math.cos(win) * weit, 0, math.sin(win) * weit)), 1.5, 0.22, true, 0.05)
				else blitz(t, auge + V(r.X * 50, 0, r.Z * 50), mitte + V(r.X, math.abs(r.Y), r.Z) * D * 0.45, 2.4, 0.24, false, 0.06) end
			end
		end
		einmal("riese", t, z.bumm, function()
			for i = 1, 4 do blitz(t, auge + V(rng:NextNumber(-16, 16), 0, rng:NextNumber(-16, 16)), mitte, if i == 1 then 8 else 4.5, 0.5 + i * 0.06, i == 4, 0.9) end
		end)
		for i, weit in { 34, 72, 120 } do -- jagen der Blase hinterher
			einmal("jagd" .. i, t, z.flug + 0.1 * i, function()
				local ort = boden(fuss + vorne * weit + rechts * (if i % 2 == 0 then 13 else -12))
				blitz(t, ort + V(0, 140, 0), ort, 7, 0.45, true, 0.2)
			end)
		end
		for _, k in vorrat do
			local x = (t - k.von) / (k.bis - k.von)
			local an = x >= 0 and x < 1 and (wenig or not (x > 0.16 and x < 0.28 or x > 0.5 and x < 0.58))
			local br = if an then k.breite * (1 - x) ^ 0.6 else 0
			if an or k.an then
				for j, l in k.teile do
					local n = #l.b
					for i, e in l.b do
						e.Enabled = an
						local m = if j == 1 then 1 else 0.5 * (1 - (i - 1) / n)
						e.Width0, e.Width1 = br * m, br * (if j == 1 then 1 else 0.5 * (1 - i / n))
					end
				end
				k.an = an
			end
		end
		lampe.Brightness = 6 * math.exp(-(t - lampeAb) * 7) * (if wenig then 0.3 else 1)

		-- Himmel und Licht
		local licht = math.min(1, w.zuck) * (if wenig then 0.25 else 1)
		nacht(if a < 0 then dk else 0, licht * (1 - still))
		local da = if a < 0 then dk else 0
		s.himmel(himmel, cf, fov, seiten, 1500, 0.56, da)
		for i, k in wolken do
			local gr = ({ 380, 760, 1400 })[i] * (1.25 - 0.25 * dk) * (1 - 0.12 * still)
			s.zeig(k, C(auge + V(0, i * i * 9, 0)) * CFrame.Angles(math.pi / 2, 0, 0) * CFrame.Angles(0, 0, t * ({ 0.9, -0.5, 0.3 })[i]), gr, gr, da * 0.95)
		end
		local lade = ease(t, z.verlust - 0.4, z.sog)
		s.zeig(augenlicht, C(auge + V(0, 4, 0)) * CFrame.Angles(math.pi / 2, 0, 0), 190, 190, da * (0.25 + 0.5 * lade + 0.5 * licht) * (1 - 0.8 * still))

		-- Riesenblitz als Lichtsaeule, dazu der Schein hinter der Blase
		local zurCam = (cf.Position - mitte) * V(1, 0, 1)
		zurCam = if zurCam.Magnitude > 0.1 then zurCam.Unit else -vorne
		local sx = if b >= 0 then (1 - ease(b, 0.12, 0.75)) else 0
		s.zeig(saeule, CFrame.lookAlong(mitte + V(0, 90, 0), -zurCam), 15 * (0.35 + 0.65 * sx), 330, sx * (if wenig then 0.4 else 1))
		s.zeig(kern, CFrame.lookAlong(mitte + (mitte - cf.Position).Unit * (D * 0.55 + 0.4), cf.LookVector), D * 3, D * 3, if a < 0 and b >= 0 then 0.5 + 0.15 * math.sin(t * 13) elseif a < 0 then 0.4 * lade * (1 - still) else 0)

		-- Risse auf Deck und Wiese
		local auf = ease(t, z.verlust - 0.1, z.verlust + 0.9)
		local rg = (0.75 + 0.25 * math.noise(t * 11, 2)) * (1 - 0.75 * still) * (if a < 0 then 1 else 1 - ease(a, 0, 0.5))
		local gr = if b < 0 then 24 * auf else 24 + 6 * ease(b, 0, 0.2)
		s.zeig(risse[1], C(fuss + V(0, 0.16, 0)) * CFrame.Angles(-math.pi / 2, 0, 0.6), gr, gr, auf * rg)
		local gr2 = if b < 0 then 30 * auf else 30 + 44 * ease(b, 0, 0.3)
		s.zeig(risse[2], C(wieseMitte + V(0, 0.25, 0)) * CFrame.Angles(-math.pi / 2, 0, 2), gr2, gr2, auf * rg)

		-- Schollen
		local n = 0
		for i, k in schollen do
			local h = T.feder(t, k.zeit, 1.1)
			local lage = T.WEG
			if t > k.zeit then
				local r, win, hoch = k.r, k.w, k.hoch * h
				if b < 0 then
					r *= 1 - 0.16 * ease(t, z.sog - 0.35, z.stopp)
					hoch += 0.25 * math.sin(t * 2.6 + i) * (1 - still)
				else
					r = k.r * 0.84 + (7 + k.r * 0.35) * (1 - math.exp(-5 * b)) -- vom Riesenblitz weggedrueckt, dann kreisen sie
					win += 0.75 * b * ease(b, 0, 0.6)
					hoch += 2.5 * ease(b, 0, 0.5) + 0.5 * math.sin(t * 2 + i)
				end
				local ort = fuss + vorne * (5 + math.cos(win) * r) + rechts * (math.sin(win) * r)
				local dreh = k.dreh * (math.min(t, z.sog) - k.zeit + math.max(0, b) * 1.6) * 0.8
				lage = C(ort.X, k.ab.Y + hoch, ort.Z) * CFrame.Angles(dreh.X, dreh.Y, dreh.Z)
				if a >= 0 then
					k.los = k.los or lage
					local weg = ((k.los.Position - mitte).Unit + k.flug * 0.3 + V(0, 0.35, 0)).Unit
					lage = C(k.los.Position + weg * k.v * a + V(0, -34 * a * a, 0)) * k.los.Rotation * CFrame.Angles(k.dreh.X * a * 6, k.dreh.Y * a * 6, 0)
				end
			end
			local sicht = if lage == T.WEG or (lage.Position - cf.Position).Magnitude < 10 then 1 else 0
			for j = 1, 3 do
				n += 1
				ziele[n] = if sicht == 1 then T.WEG else lage * k.versatz[j]
				if k.teile[j].Transparency ~= sicht then k.teile[j].Transparency = sicht end
			end
		end
		workspace:BulkMoveTo(teile, ziele, Enum.BulkMoveMode.FireCFrameChanged)

		-- Druckwellen: Riesenblitz und Abschuss
		local x = if a >= 0 then a else b
		local k = math.clamp(x / 1.2, 0, 1)
		local r1 = 1 - (1 - k) ^ 3
		local sicht = if x >= 0 then (1 - k) ^ 1.3 else 0
		local unten = V(mitte.X, fuss.Y + 0.4, mitte.Z)
		s.zeig(wellen[1], C(unten) * CFrame.Angles(-math.pi / 2, 0, x), 8 + 125 * r1, 8 + 125 * r1, sicht)
		s.zeig(wellen[2], CFrame.lookAlong(mitte, vorne) * CFrame.Angles(0, 0, x * 1.5), 8 + 55 * r1, 8 + 55 * r1, if a >= 0 then sicht * 0.9 else 0)
		s.zeig(wellen[3], C(auge + V(0, -10, 0)) * CFrame.Angles(math.pi / 2, 0, -x), 60 + 420 * r1, 60 + 420 * r1, if a < 0 then sicht * 0.8 else 0)
		for _, l in waende do
			local r = 5 + 38 * r1
			local ort = unten + vorne * (math.cos(l.w) * r) + rechts * (math.sin(l.w) * r)
			local br = (13 + 24 * r1) * l.g
			local blick = (ort - cf.Position) * V(1, 0, 1)
			s.zeig(l.o, CFrame.lookAlong(ort + V(0, br * 0.15, 0), if blick.Magnitude > 0.1 then blick.Unit else vorne), br, br * 0.42, math.min(1, 1.4 * sicht) * ease(blick.Magnitude, 7, 16))
		end
		for i, l in streifen do
			local m = 1.3 + 1.6 * x + 0.4 * i
			s.schirm(l, cf, fov, seiten, 3, m * math.max(1, 1 / seiten), m * math.max(1, seiten), if x >= 0 and not ruhig then 0.8 * (1 - ease(x, 0.1, 0.55)) else 0, 0, 0, i * 1.3 + 0.4)
		end
		s.balken(seiten, ease(t, 0, 0.35) * (1 - ease(a, 0.15, 0.6)))
		local hell = if a >= 0 then 0.8 * (1 - ease(a, 0.02, 0.24)) elseif b >= 0.1 then 0.7 * (1 - ease(b, 0.1, 0.32)) else 0 -- die ersten 0,1 s gehoeren dem Schattenriss der Buehne
		s.blitz(HELL, hell * (if wenig then 0.22 else 1))
	end
	RunService:UnbindFromRenderStep(name)
	RunService:BindToRenderStep(name, Enum.RenderPriority.Last.Value + 5, function()
		local ok, e = pcall(schritt)
		if not ok then warn("Unwetter:", e) w.weg() end
	end)
	return w
end

return M
