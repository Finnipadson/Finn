-- Bubble Safari: PusteWucht (ModuleScript). Macht das normale Pusten gross, gestaffelt nach Treffer (nur Bild und Ton, Glueck und Tiere bleiben gleich):
--   SCHWACH nichts | GUT Wind und eine kleine Staubwelle | PERFEKT nahe Kamera, Wind, Brocken, Druckwelle | MAX Gewitterhimmel, alles wird zur Blase gesogen, kurze Stille, riesiger Knall.
-- Alles liest lauf.start der PusteFigur. Raeumt sich selbst auf, auch wenn die Figur mitten drin verschwindet. "Ruhige Kamera" und "Weniger Lichtblitze" machen es sanfter.
local Lighting, RunService, UIS = game:GetService("Lighting"), game:GetService("RunService"), game:GetService("UserInputService")
local RS = script.Parent
local T = require(RS:WaitForChild("SzenenTeile"))
local Buehne = require(RS:WaitForChild("Buehne"))
local V, C, rgb = Vector3.new, CFrame.new, Color3.fromRGB
local ease, rad, pi2 = T.ease, math.rad, math.pi * 2
local WEISS, GOLD = rgb(255, 255, 255), rgb(255, 214, 110)
local M = {}
M.BILD = { sturm = "rbxassetid://103403949975708", schein = "rbxassetid://80808897877359", strahlen = "rbxassetid://94015260102031", staubwand = "rbxassetid://132782050972115", ring = "rbxassetid://116871620573416",
	streifen = "rbxassetid://116882671825562", blitz = "rbxassetid://94290743609952" }
M.STARK = { gut = 0.2, perfekt = 0.55, max = 1 }
local RAUCH = "rbxasset://textures/particles/smoke_main.dds"
local BROCKEN = { -- Farbe, Groesse: Bretter, Blaetter, Steine, Blueten
	{ rgb(150, 92, 48), V(0.35, 0.3, 2.6) }, { rgb(112, 66, 36), V(0.3, 0.7, 1.7) }, { rgb(88, 190, 62), V(0.75, 0.2, 0.75) }, { rgb(60, 150, 52), V(0.95, 0.95, 0.95) }, { rgb(138, 138, 150), V(0.9, 0.7, 0.8) },
	{ rgb(255, 130, 190), V(0.5, 0.18, 0.5) }, { rgb(255, 225, 90), V(0.45, 0.18, 0.45) }, { rgb(110, 205, 80), V(0.5, 0.15, 0.9) },
}
-- Kamera: { Anteil der Aufpustzeit, Winkel (0 = von vorn, 90 = von rechts), Abstand, hoch, Blick nach vorn, Blick nach oben, Neigung, Blickfeld }
local KAMERA = {
	max = { { 0, 60, 6.4, -1.3, 0.9, 0.3, -4, 58 }, { 0.4, 50, 8.4, -1.7, 1.5, 0.4, -5, 58 }, { 0.72, 66, 13.5, -1.5, 3, 0.4, 0, 62 }, { 1.05, 100, 16, -0.2, 3.6, 0.3, 4, 64 } },
	perfekt = { { 0, 58, 7.2, -0.7, 0.6, 0.2, -2, 60 }, { 0.45, 56, 9, -0.9, 1.8, 0.2, -2, 60 }, { 1.05, 92, 13.5, 0.3, 3, 0, 2, 63 } },
}
M.HALT = { max = 0.55, perfekt = 0.2 } -- so lange bleibt die Kamera beim Knall am Deck stehen, dann jagt sie der Blase nach (FlugKamera)
M.UEBERGABE = { max = 0.6, perfekt = 0.72 } -- so lange vor dem Abschuss uebernimmt die FlugKamera

function M.laden() -- einmal beim Spielstart: Bilder schon holen
	local l = {}
	for _, id in M.BILD do table.insert(l, id) end
	T.halten(l)
	pcall(function() game:GetService("ContentProvider"):PreloadAsync(l) end)
end

-- Mitspieler: nur eine Staubwelle am Boden
function M.fremd(hrp, zone)
	local s = M.STARK[zone] or 0
	if s < 0.5 then return end
	local a = Instance.new("Attachment")
	a.Position, a.Parent = V(0, -2.4, 0), hrp
	local e = Instance.new("ParticleEmitter")
	e.Enabled, e.Texture, e.Lifetime, e.Speed, e.Drag = false, RAUCH, NumberRange.new(0.7, 1.2), NumberRange.new(26 * s, 46 * s), 3
	e.SpreadAngle, e.EmissionDirection = Vector2.new(4, 180), Enum.NormalId.Front
	e.Size, e.Transparency = NumberSequence.new(2, 6 * s), NumberSequence.new(0.5, 1)
	e.Parent = a
	e:Emit(math.ceil(34 * s))
	task.delay(1.6, function() a:Destroy() end)
end

-- o = { zone, lauf, hrp, head, blase, cam, ordner }
function M.neu(o)
	local S = M.STARK[o.zone]
	if not S then return nil end
	local gross = o.zone == "max"
	local lauf, hrp, blase, cam = o.lauf, o.hrp, o.blase, o.cam
	local voll, ab = lauf.voll, lauf.abschuss
	local ruhig, wenig = Buehne.kameraRuhig(), Buehne.wenigBlitz()
	local viel = if UIS.TouchEnabled then 0.6 else 1
	local vorne, rechts = hrp.CFrame.LookVector, hrp.CFrame.RightVector
	local basis = V(hrp.Position.X, o.head.Position.Y, hrp.Position.Z) -- ruhiger Punkt am Kopf
	local boden = hrp.Position.Y - 2.75
	local rng = Random.new()
	local w = { u = 0 }
	local s = T.neu("PusteWucht", o.ordner, M.BILD)
	local himmel = if gross then s.flaeche("sturm", nil, 0, 1) else nil
	local blitze = if gross and not wenig then { s.flaeche("blitz", nil, 1, 2.5), s.flaeche("blitz", nil, 1, 2.5) } else {}
	local schein, strahlen = s.flaeche("schein", if gross then GOLD else rgb(150, 255, 175), 1, 1.4), if gross then s.flaeche("strahlen", nil, 1, 1.5) else nil
	local ringBoden, ringVorn = s.flaeche("ring", if gross then rgb(255, 244, 214) else WEISS, 0.2, 1.1), s.flaeche("ring", WEISS, 0.5, 1.2)
	local streifen = { s.flaeche("streifen", nil, 1, 1.2), s.flaeche("streifen", nil, 1, 1.2) }
	local waende = {}
	for i = 1, if gross then 9 elseif S > 0.5 then 5 else 0 do waende[i] = { o = s.flaeche("staubwand", if gross then rgb(255, 232, 196) else rgb(255, 246, 228), 0, 1.05), w = i / (if gross then 9 else 5) * pi2 + rng:NextNumber(-0.3, 0.3), g = rng:NextNumber(0.8, 1.25) } end

	-- Brocken: heben zitternd ab, kreisen immer schneller zur Blase; jeder dritte haengt am Ende um sie herum. Beim Knall fliegen alle weg
	local teile, ziele, brocken = {}, {}, {}
	for i = 1, math.floor((if gross then 34 elseif S > 0.5 then 14 else 0) * viel) do
		local b = BROCKEN[(i - 1) % #BROCKEN + 1]
		local p = s.teil("Brocken", b[1])
		p.Material, p.Size = Enum.Material.SmoothPlastic, b[2] * rng:NextNumber(0.45, 0.85)
		local d = { p = p, w = rng:NextNumber(0, pi2), r = rng:NextNumber(7, 17) * (if gross then 1.15 else 0.8), h = rng:NextNumber(-0.5, 2.5), bleibt = i % 3 == 0, dreh = V(rng:NextNumber(-5, 5), rng:NextNumber(-5, 5), rng:NextNumber(-5, 5)),
			von = lauf.luft + (voll - lauf.luft) * rng:NextNumber(0, 0.5), flug = rng:NextUnitVector() }
		d.bis = math.min(voll - 0.1, d.von + (voll - lauf.luft) * rng:NextNumber(0.42, 0.65))
		if d.bleibt then d.bis = voll + 0.06 end
		teile[i], ziele[i], brocken[i] = p, T.WEG, d
	end
	-- Windbaender: unsichtbare Punkte, die auf Spiralen zur Blase ziehen und einen Schweif hinterlassen
	local winde = {}
	for i = 1, math.ceil((if gross then 14 elseif S > 0.5 then 9 else 5) * viel) do
		local p = s.teil("Wind", WEISS)
		p.Size = V(0.1, 0.1, 0.1)
		local a, b = Instance.new("Attachment"), Instance.new("Attachment")
		local tr = Instance.new("Trail")
		a.Parent, b.Parent = p, p
		tr.Attachment0, tr.Attachment1, tr.FaceCamera, tr.LightInfluence, tr.LightEmission, tr.Lifetime, tr.MinLength = a, b, true, 0, 0.4, 0.32, 0.05
		a.Position, b.Position = V(0, 0.11, 0), V(0, -0.11, 0)
		tr.Color = ColorSequence.new(if gross and i % 3 == 0 then GOLD else WEISS)
		tr.WidthScale = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.3), NumberSequenceKeypoint.new(0.3, 1), NumberSequenceKeypoint.new(1, 0) })
		tr.Transparency, tr.Enabled, tr.Parent = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 1) }), false, p
		winde[i] = { p = p, tr = tr, x = (i * 0.618) % 1, v = rng:NextNumber(0.9, 1.5), n = -1 }
	end
	-- Staub laeuft ueber den Boden zur Blase
	local platte = s.teil("Staub", WEISS)
	platte.Size, platte.CFrame = V(26, 0.2, 26) * (0.5 + 0.5 * S), C(hrp.Position.X, boden + 0.4, hrp.Position.Z) + vorne * 4
	local staub = s.teilchen(platte, { Texture = RAUCH, LightEmission = 0, LightInfluence = 1, Color = ColorSequence.new(rgb(235, 222, 205)), Shape = Enum.ParticleEmitterShape.Cylinder, ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface,
		Speed = NumberRange.new(9, 15), Lifetime = NumberRange.new(0.6, 0.95), Size = NumberSequence.new(1.6, 0.4), Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.3, 0.72), NumberSequenceKeypoint.new(1, 1) }) })
	local licht = Instance.new("PointLight")
	licht.Color, licht.Range, licht.Brightness, licht.Parent = if gross then rgb(255, 205, 110) else rgb(170, 255, 190), 20, 0, platte
	local lichtTeil = s.teil("Licht", WEISS)
	lichtTeil.Size, licht.Parent = V(0.1, 0.1, 0.1), lichtTeil

	-- Licht der Welt: echte Dunkelheit, nur bis zum Knall (danach gehoert es wieder WeltStimmung)
	local atm = Lighting:FindFirstChildOfClass("Atmosphere")
	local tag = { Lighting.Brightness, Lighting.OutdoorAmbient, Lighting.Ambient, Lighting.EnvironmentDiffuseScale, atm and atm.Color, atm and atm.Decay }
	local farbe = Instance.new("ColorCorrectionEffect")
	farbe.Name, farbe.Parent = "WuchtFarbe", Lighting
	local dunkel = false
	local function nacht(x)
		if x <= 0 then
			if not dunkel then return end
			dunkel = false
		else dunkel = true end
		Lighting.Brightness = tag[1] + (0.25 - tag[1]) * x
		Lighting.OutdoorAmbient, Lighting.Ambient = tag[2]:Lerp(rgb(84, 74, 132), x), tag[3]:Lerp(rgb(52, 46, 92), x)
		Lighting.EnvironmentDiffuseScale = tag[4] + (0.25 - tag[4]) * x
		if atm then atm.Color, atm.Decay = tag[5]:Lerp(rgb(44, 32, 82), x), tag[6]:Lerp(rgb(30, 22, 60), x) end
	end

	local name = "PusteWucht"
	function w.weg()
		if w.fertig then return end
		w.fertig = true
		RunService:UnbindFromRenderStep(name)
		nacht(0)
		farbe:Destroy()
		s.weg()
	end
	-- Kamera bis kurz vor dem Abschuss; nil = die alte einfache Kamera nehmen
	local fahrt = KAMERA[o.zone] and Buehne.fahrt(KAMERA[o.zone], 9)
	function w.kamera(t)
		if not fahrt then return nil end
		local g = cam.ViewportSize
		local eng = math.clamp(1.25 / (g.X / g.Y), 1, 1.75) -- Handy hochkant: weiter weg
		local k = if ruhig then { 0, 62, 13, 0, 2.6, 0, 0, 64 } else fahrt(t / voll)
		local win, d = rad(k[2]), k[3] * eng
		local ort = basis + vorne * (math.cos(win) * d) + rechts * (math.sin(win) * d) + V(0, k[4], 0)
		local cf = CFrame.lookAt(ort, basis + vorne * k[5] + V(0, k[6], 0)) * CFrame.Angles(0, 0, rad(k[7]))
		local z = if ruhig then 0 else 0.16 * S * ease(t, lauf.pust, voll) ^ 2 * (1 - ease(t, voll - 0.02, voll + 0.1))
		if z > 0.002 then cf *= C(math.noise(t * 19, 1) * z * 2, math.noise(t * 19, 7) * z * 2, 0) * CFrame.Angles(0, 0, math.noise(t * 15, 4) * z * 0.12) end
		return cf, k[8]
	end

	local start = blase.Position
	local function schritt()
		local jetzt = os.clock()
		local t = jetzt - lauf.start
		local a = t - ab
		if not hrp.Parent or a > 1.9 or (a < 0 and not blase.Parent) then w.weg() return end
		local cf, fov, g = cam.CFrame, cam.FieldOfView, cam.ViewportSize
		local seiten = g.X / g.Y
		local still = if a < 0 then ease(t, voll - 0.02, voll + 0.14) else 0
		local p = ease(t, lauf.luft, voll)
		local D = blase.Size.Y
		if a < 0 then
			start = blase.Position
			w.u = if t < voll then math.max(0, t) else voll + 0.05 * (1 - math.exp(-(t - voll) * 8)) -- in der Stille bleibt alles fast stehen
		end
		local u = w.u
		local mitte = if D > 1 then start else basis + vorne * 2.5
		s.vorladen = cf

		-- Himmel, Licht, Farbe
		local dk = (if gross then 1 elseif S > 0.5 then 0.38 else 0) * ease(t, 0.02, lauf.luft + 0.45)
		local zuck = 0
		for i, b in blitze do
			local z = a < 0 and t - (if i == 1 then lauf.pust + 0.28 else voll - 0.42) or -1
			local hell = if z > 0 and z < 0.34 then (1 - z / 0.34) * (if z > 0.07 and z < 0.12 then 0.15 else 1) else 0
			zuck = math.max(zuck, hell)
			local f = (cf.LookVector * V(1, 0, 1)).Unit
			local q = f:Cross(Vector3.yAxis)
			s.zeig(b, CFrame.lookAlong(cf.Position + f * 420 + q * (if i == 1 then -150 else 120) + V(0, 150, 0), f), 210, 520, hell)
		end
		if a < 0 then
			nacht(dk * (1 - 0.45 * zuck))
			farbe.Brightness, farbe.Contrast = 0.05 * zuck - 0.05 * dk * still, 0.12 * dk + 0.1 * still * S
			farbe.Saturation = -0.45 * still * S
		else
			nacht(0) -- der Blitz verdeckt den Wechsel
			local nach = S * (1 - ease(a, 0, 0.7))
			farbe.Brightness, farbe.Contrast, farbe.Saturation = 0, 0.16 * nach, 0.12 * nach
		end
		if himmel then s.himmel(himmel, cf, fov, seiten, 1500, 0.56, if a < 0 then dk else 0) end
		s.balken(seiten, if S > 0.5 then ease(t, 0, 0.35) * (1 - ease(a, 0.15, 0.6)) else 0)
		s.blitz(if gross then rgb(255, 250, 232) else WEISS, if a >= 0 and S > 0.5 then (if wenig then 0.2 elseif gross then 0.92 else 0.4) * (1 - ease(a, 0.02, if gross then 0.24 else 0.16)) else 0)

		-- Schein und Strahlen hinter der Blase, Licht auf Deck und Figur
		local kraft = if a < 0 then p * (1 + 0.12 * math.sin(u * 17) * (1 - still)) else 1 - ease(a, 0, 0.25)
		local hinten = CFrame.lookAlong(mitte + (mitte - cf.Position).Unit * (D * 0.6 + 0.5), cf.LookVector)
		s.zeig(schein, hinten, D * 3.2, D * 3.2, (if gross then 0.5 else 0.3 * S) * kraft)
		if strahlen then s.zeig(strahlen, hinten * CFrame.Angles(0, 0, u * 0.7), D * (2.2 + 0.9 * p), D * (2.2 + 0.9 * p), 0.6 * p * kraft * (1 - 0.6 * still)) end
		lichtTeil.CFrame = C(mitte)
		licht.Brightness, licht.Range = (if gross then 1.3 else 1 * S) * kraft * (1 - 0.3 * still), 14 + 14 * S

		-- Sog-Linien vor der Linse, laufen auf die Blase zu; beim Knall nach aussen
		local pt = cam:WorldToViewportPoint(mitte)
		local x, y = math.clamp(pt.X / g.X - 0.5, -0.4, 0.4), math.clamp(0.5 - pt.Y / g.Y, -0.4, 0.4)
		for i, l in streifen do
			if a < 0 then
				local ph = (u * 1.7 + i * 0.5) % 1
				local m = 2.5 - 1.2 * ph
				s.schirm(l, cf, fov, seiten, 3, m * math.max(1, 1 / seiten), m * math.max(1, seiten), if S > 0.5 then math.sin(math.pi * ph) * 0.42 * p * S * (1 - still) else 0, x, y, i * 1.3)
			else
				local m = 1.3 + 1.6 * a + 0.4 * i
				s.schirm(l, cf, fov, seiten, 3, m * math.max(1, 1 / seiten), m * math.max(1, seiten), if S > 0.5 and not ruhig then 0.75 * S * (1 - ease(a, 0.1, 0.6)) else 0, 0, 0, i * 1.3 + 0.4)
			end
		end

		-- Wind
		local wind = if a < 0 then ease(t, lauf.luft * 0.6, lauf.pust + 0.2) * (1 - still) else 0
		for i, l in winde do
			local ph = (u * l.v + l.x)
			local n = math.floor(ph)
			ph -= n
			local neu = n ~= l.n
			if neu then -- neue Runde
				l.n, l.w, l.r, l.h = n, rng:NextNumber(0, pi2), rng:NextNumber(9, 17) * (0.6 + 0.4 * S), rng:NextNumber(-2.2, 5)
				l.tr.Enabled = false
				l.tr:Clear()
			end
			local r = D * 0.42 + l.r * (1 - ph) ^ 1.3
			local win = l.w + ph * 3.4
			l.p.CFrame = C(mitte + vorne * (math.cos(win) * r) + rechts * (math.sin(win) * r) + V(0, math.max(boden + 0.4 - mitte.Y, l.h * (1 - ph * 0.8)), 0))
			local an = wind > 0.3 and ph > 0 and not neu and (l.p.Position - cf.Position).Magnitude > 7 -- nicht direkt vor der Linse
			if l.tr.Enabled ~= an then l.tr.Enabled = an end
		end
		staub.Enabled, staub.Rate = wind > 0.3, 70 * S * viel * (0.4 + 0.6 * p)

		-- Brocken
		for i, d in brocken do
			local q = T.WEG
			if a < 0 or d.weg then
				local k = math.clamp((u - d.von) / (d.bis - d.von), 0, 1)
				if k > 0 and (k < 1 or d.bleibt) then
					local ran = ease(k, 0.12, 1) ^ 1.4
					local nah = if d.bleibt then D * 0.5 + 1.1 + (i % 4) * 0.45 else 0.3
					local r = d.r + (nah - d.r) * ran
					local win = d.w + 5.2 * ran ^ 1.3 + (if d.bleibt then u * 0.8 else 0)
					local hoch0 = boden + 0.3 + 1.6 * ease(k, 0, 0.35)
					local ort = V(mitte.X, 0, mitte.Z) + vorne * (math.cos(win) * r) + rechts * (math.sin(win) * r)
					ort += V(0, hoch0 + (mitte.Y + d.h * (if d.bleibt then 0.9 else 0) - hoch0) * ran, 0)
					local dr = d.dreh * u
					q = C(ort) * CFrame.Angles(dr.X, dr.Y, dr.Z)
					d.ort = q
				else d.ort = nil end
			end
			if a >= 0 then
				if not d.los then -- Knall: alle Brocken, auch die verschluckten, fliegen nach aussen
					d.los = d.ort or C(start)
					local r = d.los.Position - start
					r = (if r.Magnitude > 0.8 then r.Unit else d.flug) + d.flug * 0.35 + V(0, 0.55, 0)
					d.v = r.Unit * rng:NextNumber(26, 60) * (0.5 + 0.5 * S)
				end
				if a < 1.5 then
					local dr = d.dreh * (a * 3)
					local ort = d.los.Position + d.v * a + V(0, -38 * a * a, 0)
					if ort.Y > boden - 3 then q = C(ort) * d.los.Rotation * CFrame.Angles(dr.X, dr.Y, dr.Z) end
				end
			end
			ziele[i] = q
			local sicht = if q == T.WEG or (q.Position - cf.Position).Magnitude < 7.5 then 1 else 0
			if d.p.Transparency ~= sicht then d.p.Transparency = sicht end
		end
		if #teile > 0 then workspace:BulkMoveTo(teile, ziele, Enum.BulkMoveMode.FireCFrameChanged) end

		-- Druckwelle: Ring am Boden, Ring quer zur Flugrichtung, Staubwaende
		local k = math.clamp(a / 1.15, 0, 1)
		local r1 = 1 - (1 - k) ^ 3
		local sicht = if a >= 0 then (1 - k) ^ 1.3 else 0
		local fuss = V(start.X, boden + 0.35, start.Z)
		s.zeig(ringBoden, C(fuss) * CFrame.Angles(-math.pi / 2, 0, a), 8 + 100 * S * r1, 8 + 100 * S * r1, 0.85 * sicht * (0.4 + 0.6 * S))
		local k2 = math.clamp(a / 0.75, 0, 1)
		s.zeig(ringVorn, CFrame.lookAlong(start, vorne) * CFrame.Angles(0, 0, a * 1.5), 6 + 44 * S * (1 - (1 - k2) ^ 3), 6 + 44 * S * (1 - (1 - k2) ^ 3), if a >= 0 then 0.8 * (1 - k2) ^ 1.2 * (0.35 + 0.65 * S) else 0)
		for _, l in waende do
			local r = 5 + 34 * S * r1
			local ort = fuss + vorne * (math.cos(l.w) * r) + rechts * (math.sin(l.w) * r)
			local b = (12 + 22 * r1) * S * l.g
			local blick = (ort - cf.Position) * V(1, 0, 1)
			local nah = ease(blick.Magnitude, 7, 16) -- nicht direkt vor der Linse
			s.zeig(l.o, CFrame.lookAlong(ort + V(0, b * 0.15, 0), if blick.Magnitude > 0.1 then blick.Unit else vorne), b, b * 0.42, math.min(1, 1.5 * sicht) * nah)
		end
	end
	RunService:UnbindFromRenderStep(name)
	RunService:BindToRenderStep(name, Enum.RenderPriority.Last.Value + 5, function()
		local ok, e = pcall(schritt)
		if not ok then warn("PusteWucht:", e) w.weg() end
	end)
	return w
end

return M
