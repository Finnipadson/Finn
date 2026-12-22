-- Bubble Safari: FlugDivine (ModuleScript). "Celestial Ascension", der legendaere Flug: Federn, Goldblaeschen und Lichtpunkte der Figur fliegen zur Blase und werden dort zu zwei Fluegeln und einem Heiligenschein.
-- Langsame Fluegelschlaege, zwei umeinander laufende Goldbaender, fallende Federn; alle 2 bis 3 s der Divine Pulse mit Ringen und einem riesigen durchsichtigen Fluegelpaar.
local RS = script.Parent
local Z = require(RS:WaitForChild("FlugTeile"))
local H = Z.H
local stufe, weich, raus = H.stufe, H.weich, H.raus
local rgb, WEISS, zeig, linie = Z.rgb, Z.WEISS, Z.zeig, Z.linie
local GOLD, CREME, TIEF = rgb(255, 208, 92), rgb(255, 246, 214), rgb(255, 170, 40)
local FARBE = { rgb(255, 190, 226), rgb(160, 232, 255), rgb(206, 176, 255), rgb(255, 226, 140), rgb(244, 244, 255) }
local HOCH = Vector3.yAxis
local rng = Random.new()
local pi2, rad = math.pi * 2, math.rad
local M = {}
M.__index = M

local function fluegelBauen(n, grob, viel) -- grob = nur Umriss (grosse Silhouette hinter der Blase)
	local w = {}
	for _, s in { -1, 1 } do
		local f = { federn = {}, perlen = {}, knochen = {}, adern = {} }
		for reihe, zahl in if grob then { 7 } else { math.ceil(11 * viel), math.ceil(9 * viel), math.ceil(6 * viel) } do
			for i = 1, zahl do
				local u = (i - 0.5) / zahl
				table.insert(f.federn, { u = u, reihe = reihe, l = (0.52 + 0.5 * u ^ 0.8) * ({ 1, 0.66, 0.4 })[reihe] * rng:NextNumber(0.96, 1.04), b = ({ 0.2, 0.17, 0.13 })[reihe], p = rng:NextNumber(0, 6),
					o = Z.bild(n, "feder", { Segments = 4, LightEmission = if grob then 0.7 else 0.14 + 0.06 * reihe, Brightness = 1.7, ZOffset = if grob then -1.2 else -0.3 + 0.15 * reihe, Color = if grob then Z.farbe(CREME, GOLD) else Z.farbe(GOLD:Lerp(FARBE[(i + reihe) % 5 + 1], 0.35), FARBE[(i + reihe + 2) % 5 + 1]) }) })
			end
		end
		if not grob then
			for i = 1, 3 do f.knochen[i] = Z.bild(n, "linie", { LightEmission = 0.6, Brightness = 2.6, ZOffset = 0.35, Color = Z.farbe(GOLD, CREME) }) end
			for i = 1, math.ceil(9 * viel) do f.perlen[i] = { o = Z.bild(n, "goldmini", { LightEmission = 0.35, Brightness = 1.8, ZOffset = 0.3, Color = Z.farbe(FARBE[i % 5 + 1]) }), s = Z.bild(n, "goldstern", { LightEmission = 0.9, Brightness = 2, ZOffset = 0.35 }) } end
			for i = 1, math.ceil(9 * viel) - 1 do f.adern[i] = Z.bild(n, "linie", { LightEmission = 0.7, Brightness = 2, ZOffset = 0.32, Color = Z.farbe(GOLD) }) end
		end
		w[s] = f
	end
	return w
end

function M.neu(r)
	local n = r.nabe
	local s = setmetatable({ r = r, phase = 0.35, dauer = 1.5, schlagNr = 0, bis = 2, puls = -9, nr = 0, halo = Vector3.zero }, M)
	s.fluegel = fluegelBauen(n, false, r.viel)
	s.schatten = fluegelBauen(n, true, 1)
	-- Heiligenschein
	s.haloringe = { Z.scheibe(n, "halo", WEISS, 2.2, 0.5), Z.scheibe(n, "umlauf", rgb(255, 235, 180), 2, 0.55), Z.scheibe(n, "portal3", WEISS, 1.6, 0.6) }
	s.haloschein = Z.bild(n, "glanz", { LightEmission = 1, Brightness = 1.3, ZOffset = -0.4, Color = Z.farbe(GOLD) })
	s.halosterne = {}
	for i = 1, 7 do s.halosterne[i] = { o = Z.bild(n, "goldstern", { LightEmission = 1, Brightness = 2.2, ZOffset = 0.3 }), w = i * pi2 / 7, v = 0.8 + 0.25 * (i % 3) } end
	-- Uebergang: Federn, Blaeschen und Lichtpunkte der Figur fliegen herueber
	s.boten = {}
	for i = 1, math.ceil(42 * r.viel) do
		local art = if i % 3 == 0 then "goldmini" elseif i % 3 == 1 then "feder" else "goldstern"
		s.boten[i] = { o = Z.bild(n, art, { LightEmission = if art == "goldstern" then 1 else 0.35, Brightness = 2, ZOffset = 0.2, Color = Z.farbe(if art == "feder" then FARBE[i % 5 + 1] else WEISS) }), art = art, s = if i % 2 == 0 then 1 else -1, u = rng:NextNumber(), ab = -1.3 + 0.6 * rng:NextNumber(), d = rng:NextNumber(0.5, 0.7), dreh = rng:NextNumber(0, pi2), bogen = rng:NextUnitVector() }
	end
	-- Schweif
	s.goldbaender = {}
	for i = 1, 2 do s.goldbaender[i] = Z.band(n, 13, "linie", { LightEmission = 0.6, Brightness = 2, Color = Z.farbe(if i == 1 then GOLD else rgb(255, 232, 160)) }) end
	s.goldschleier = {}
	for i = 1, 2 do s.goldschleier[i] = Z.band(n, 9, "goldband", { LightEmission = 0.6, Brightness = 1.8, ZOffset = -0.3 }) end
	s.strom = Z.band(n, 7, "linie", { LightEmission = 0.8, Brightness = 2.2, Color = Z.farbe(CREME) })
	s.bogenband = Z.band(n, 8, "band", { LightEmission = 0.5, Brightness = 1.4, ZOffset = -0.5 })
	s.federn = {}
	for i = 1, math.ceil(20 * r.viel) do s.federn[i] = { o = Z.bild(n, "feder", { LightEmission = 0.3, Brightness = 1.9, Color = Z.farbe(CREME:Lerp(FARBE[i % 5 + 1], 0.4), GOLD) }), l = Z.bild(n, "goldstern", { LightEmission = 1, Brightness = 2 }), ab = -9, d = 1 } end
	s.perlen = {}
	for i = 1, math.ceil(12 * r.viel) do s.perlen[i] = { o = Z.bild(n, "goldmini", { LightEmission = 0.35, Brightness = 1.8 }), p = i / math.ceil(12 * r.viel), v = rng:NextNumber(0.5, 0.8), z = -1 } end
	s.sterne = {}
	for i = 1, math.ceil(16 * r.viel) do s.sterne[i] = { o = Z.bild(n, "goldstern", { LightEmission = 1, Brightness = 2.2 }), p = rng:NextNumber(), z = -1 } end
	s.strahler = Instance.new("Attachment")
	s.strahler.Parent = n
	s.staub = Z.funken(s.strahler, "glanz", { LockedToPart = true, EmissionDirection = Enum.NormalId.Back, SpreadAngle = Vector2.new(22, 22), Lifetime = NumberRange.new(0.6, 1.3), Color = Z.farbe(CREME, GOLD), Size = Z.zahlen({ 0, 0 }, { 0.12, 0.24 }, { 1, 0 }) })
	-- Abschuss: weissgoldener Lichtkorridor und ein Schwall aus Lichtfedern
	s.korridor = { Z.band(n, 8, "goldband", { LightEmission = 0.9, Brightness = 2.2, ZOffset = -0.8 }), Z.band(n, 8, "linie", { LightEmission = 1, Brightness = 2.6, ZOffset = -0.7, Color = Z.farbe(CREME) }) }
	local federform = { SpreadAngle = Vector2.new(38, 38), Drag = 1.6, LightEmission = 0.25, Color = Z.farbe(CREME, GOLD), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-190, 190), Size = Z.zahlen({ 0, 0.5 }, { 0.25, 1.5 }, { 0.8, 1.2 }, { 1, 0 }), Transparency = Z.zahlen({ 0, 0.05 }, { 0.7, 0.3 }, { 1, 1 }) }
	s.federsturm = Z.funken(s.strahler, "feder", federform)
	s.federsturm.LockedToPart, s.federsturm.EmissionDirection, s.federsturm.Lifetime, s.federsturm.Speed = true, Enum.NormalId.Back, NumberRange.new(0.7, 1.4), NumberRange.new(r.D * 1.5, r.D * 4.5)
	s.schwall = Z.funken(s.strahler, "feder", federform)
	s.schwall.EmissionDirection, s.schwall.Lifetime, s.schwall.Speed, s.schwall.SpreadAngle = Enum.NormalId.Back, NumberRange.new(0.9, 1.9), NumberRange.new(8, 30), Vector2.new(80, 80)
	s.lichtstoss = Z.bild(n, "mitte", { LightEmission = 0.9, Brightness = 1.6, ZOffset = 0.1 })
	return s
end

local function richtung(s, w, zur)
	return Vector3.new(s * math.cos(w) * math.cos(zur), math.sin(w), math.cos(w) * math.sin(zur))
end
-- Fluegelschlag: 0..1 eine Runde; schneller kraftvoller Abschlag, ruhiges Heben
local function schlagform(p)
	p %= 1
	if p < 0.36 then return 1 - 2 * weich(p / 0.36) end
	return -1 + 2 * weich((p - 0.36) / 0.64)
end

function M:fluegelStellen(satz, rahmen, D, gross, sicht, weit, dreh, oben, einwuchs, grob)
	local r, u = self.r, self.r.u
	for s, f in satz do
		local function stell(x) -- aussen spaeter als innen
			local h = schlagform(self.phase - 0.17 * x)
			return rad(4 + 27 * h * (1 - 0.6 * weit) + 14 * weit) * (0.55 + 0.45 * x), rad(16 + 16 * math.max(0, h) - 9 * weit) + dreh
		end
		local spann = D * gross * (1 + 0.13 * weit)
		local wurzel = Vector3.new(s * D * 0.27, D * 0.12, D * 0.2)
		local arme = { wurzel }
		for i, g in { { 0.24, 46 }, { 0.3, 14 }, { 0.2, -20 } } do -- drei Glieder
			local heb, zur = stell(i / 3)
			arme[i + 1] = arme[i] + richtung(s, rad(g[2]) + heb, zur) * g[1] * spann * einwuchs
			if f.knochen[i] then linie(f.knochen[i], rahmen * arme[i], rahmen * arme[i + 1], D * 0.075 * (1.15 - 0.2 * i), sicht * 0.95) end
		end
		local function arm(x)
			local y = math.clamp(x, 0, 0.999) * 3
			local i = math.floor(y)
			return arme[i + 1]:Lerp(arme[i + 2], y - i)
		end
		local spitzen = {}
		for _, e in f.federn do
			local wachs = raus(stufe(einwuchs, 0.15 + 0.5 * e.u, 0.6 + 0.4 * e.u))
			local da = sicht * wachs * (if grob then 1 else ({ 0.92, 0.74, 0.66 })[e.reihe])
			local heb, zur = stell(e.u)
			local w = rad(-98 + 122 * e.u ^ 1.45 + ({ 0, 6, 14 })[e.reihe]) + heb + 0.04 * math.sin(u * 4.6 + e.p + e.u * 3) * (1 + e.u)
			local bogen = 0.2 + 0.12 * e.u
			local von = arm(e.u)
			local l = e.l * spann * wachs * 0.93
			local bis = von + richtung(s, w, zur) * l
			if Z.an(e.o, da) then
				local r0, r1 = rahmen:VectorToWorldSpace(richtung(s, w + bogen, zur)), rahmen:VectorToWorldSpace(richtung(s, w - bogen, zur))
				local z = rahmen:VectorToWorldSpace(Vector3.zAxis)
				e.o.a0.CFrame = CFrame.fromMatrix(rahmen * von, r0, z:Cross(r0).Unit)
				e.o.a1.CFrame = CFrame.fromMatrix(rahmen * bis, r1, z:Cross(r1).Unit)
				local b = e.o.b
				if math.abs((e.lz or 0) - l) > 0.05 then e.lz, b.CurveSize0, b.CurveSize1 = l, l / 3, l / 3 end
				local br = e.b * D * gross * (0.5 + 0.5 * wachs)
				if math.abs((e.bz or 0) - br) > 0.03 then e.bz, b.Width0, b.Width1 = br, br, br end
			end
			if e.reihe == 1 then table.insert(spitzen, { rahmen * bis, da }) end
		end
		for i, p in f.perlen do -- Blaeschen und Glitzer an den Spitzen
			local sp = spitzen[math.clamp(math.floor((i - 0.5) / #f.perlen * #spitzen) + 1, 1, #spitzen)]
			if not sp then Z.an(p.o, 0) Z.an(p.s, 0) continue end
			zeig(p.o, sp[1], D * (0.055 + 0.02 * (i % 3)) * (1 + 0.1 * math.sin(u * 4 + i)), sp[2], oben)
			zeig(p.s, sp[1] + HOCH * D * 0.02, D * 0.13, sp[2] * math.max(0, math.sin(u * 3.1 + i * 1.9)) ^ 3, oben)
			local vor = self.letzteSpitze
			if i > 1 and f.adern[i - 1] and vor then linie(f.adern[i - 1], vor, sp[1], D * 0.025, sp[2] * (0.45 + 0.3 * math.sin(u * 5 - i))) end
			self.letzteSpitze = sp[1]
		end
		if not grob then f.spitzen = spitzen end
	end
end

function M:feder(ort, v)
	self.nr = self.nr % #self.federn + 1
	local f = self.federn[self.nr]
	f.ab, f.d, f.p, f.v, f.w, f.dreh, f.g, f.s = self.r.u, rng:NextNumber(1, 1.7), ort, v, rng:NextNumber(0, pi2), rng:NextNumber(1.6, 3), rng:NextNumber(0.16, 0.27), 0
end

function M:bild(dt, a)
	local r = self.r
	local u, D, L, sp, kr = r.u, r.D, r.L, r.spur, r.kraft
	local cam = workspace.CurrentCamera.CFrame
	local oben = cam.UpVector
	local nah, mittel = r.lod == 1, r.lod <= 2

	-- Rahmen der Fluegel: z zeigt nach hinten, neigt sich nur wenig mit
	local vor = Vector3.new(r.fTraege.X, r.fTraege.Y * 0.35, r.fTraege.Z)
	vor = if vor.Magnitude > 0.05 then vor.Unit else r.vorne
	local rahmen = CFrame.lookAt(Vector3.zero, vor)

	-- Fluegelschlag und Divine Pulse
	local weit = 0
	if a < 0.05 then weit = weich(stufe(a, -0.6, -0.12)) end -- unter Spannung breiten sich die Fluegel ganz aus
	if a >= 0 and not self.los then -- der gewaltige Fluegelschlag
		self.los, self.phase, self.dauer = true, 0.02, 0.95
		self.schlag, self.puls = u, u
		self.federsturm:Emit(math.ceil(85 * r.viel))
		self.schwall:Emit(math.ceil(70 * r.viel))
	end
	if kr > 0.6 and a > 1.1 then
		self.bis -= dt
		weit = weich(1 - math.clamp(self.bis / 0.75, 0, 1))
		if self.bis <= 0 then
			self.bis = rng:NextNumber(2.2, 3.2)
			self.phase, self.dauer, self.schlag = math.floor(self.phase) + 1.02, 1.1, u
			r:entladen(1.1)
			self.federsturm:Emit(math.ceil(34 * r.viel))
			r:tonSpielen("burst", 0.55, 1)
			self.puls = u
			r:stoss(0.16)
			r:schuetteln(0.1)
			for i, b in { "halo", "umlauf", "portal3" } do r:ring(b, if i == 2 then CREME else WEISS, D * (0.7 - 0.1 * i), D * (3 - 0.4 * i), 1.15, 0.95, D * (0.1 + 0.4 * i), 1.5 * (if i == 2 then -1 else 1), 1.1) end
			r:tonSpielen("glocke", 0.55, 1)
			for i = 1, math.ceil(8 * r.viel) do self:feder(rahmen * Vector3.new((if i % 2 == 0 then 1 else -1) * D * rng:NextNumber(0.4, 1), D * rng:NextNumber(-0.2, 0.5), D * 0.3), rng:NextUnitVector() * D * 0.25 + HOCH * D * 0.15) end
		end
	end
	local seit = u - self.puls
	local nach = math.exp(-seit * 2.6)
	weit = math.max(weit, math.exp(-seit * 3.5))
	r.laden = 0.7 * weich(1 - math.clamp(self.bis / 0.4, 0, 1)) * (if kr > 0.6 then 1 else 0)
	local vorher = self.phase
	self.phase += dt / self.dauer * (1 - 0.75 * weit * (if a < 0.05 or self.bis < 0.75 then 1 else 0))
	if math.floor(vorher + 0.92) ~= math.floor(self.phase + 0.92) and kr > 0.5 then -- der kraftvolle Abschlag beginnt
		self.dauer = rng:NextNumber(1.2, 1.8)
		self.schlag = u
		r:ring("welle", GOLD, D * 0.5, D * 1.8, 0.7, 0.5, D * 0.25, 0, 1.6)
		r:tonSpielen("schlag", 0.4, 1)
		for i = 1, 3 do self:feder(rahmen * Vector3.new(rng:NextNumber(0.5, 1) * D * (if i % 2 == 0 then 1 else -1), D * rng:NextNumber(-0.1, 0.3), D * 0.3), rng:NextUnitVector() * D * 0.12) end
	end
	local schlag = if self.schlag then math.exp(-((u - self.schlag - 0.28) / 0.22) ^ 2) else 0
	local hebZiel = 0.42 * D * 0.1 * schlag
	r.heb += (hebZiel - r.heb) * math.min(1, dt * 7)
	r.leuchten = 0.9 + 0.5 * schlag + 1.2 * nach * (if r.wenig then 0.4 else 1)
	local goldhaut = H.hautVon(r.blase)
	if goldhaut then goldhaut.hell = 0.8 * r.glut + kr * (0.35 * r.laden + 0.5 * nach * (if r.wenig then 0.4 else 1)) end

	-- Fluegel wachsen, sobald die ersten Federn ankommen
	local ein = stufe(a, -1.1, -0.2)
	local daF = if r.gelandet then kr else weich(stufe(a, -1.1, -0.55))
	if r.lod <= 3 and daF > 0.02 then
		self:fluegelStellen(self.fluegel, rahmen, D, 1.02, daF, weit, 0, oben, ein, false)
		self.flAus = false
	elseif not self.flAus then
		self.flAus = true
		for _, f in self.fluegel do
			for _, e in f.federn do Z.an(e.o, 0) end
			for _, e in f.knochen do Z.an(e, 0) end
			for _, e in f.adern do Z.an(e, 0) end
			for _, e in f.perlen do Z.an(e.o, 0) Z.an(e.s, 0) end
		end
	end
	-- Beim Pulse: riesiges durchsichtiges Fluegelpaar dahinter, vergeht zu Sternenstaub
	local vorgr = if a > 1.1 and not r.gelandet then weich(1 - math.clamp(self.bis / 0.75, 0, 1)) elseif a < 0 then weich(stufe(a, -0.4, -0.12)) else 0 -- erscheinen schon beim Sammeln der Energie
	local gr = if mittel then (if a < 0 then 1 else kr) * 0.42 * math.max(vorgr, if seit < 1.1 then 1 - stufe(seit, 0.35, 1.1) else 0) else 0
	if gr > 0.01 then
		self:fluegelStellen(self.schatten, rahmen * CFrame.new(0, 0, D * 0.35), D, 1.5 + 0.55 * (if seit < 1.1 then raus(stufe(seit, 0, 0.8)) else 0), gr, 1, 0, oben, 1, true)
		self.grAn = true
	elseif self.grAn then
		self.grAn = false
		for _, f in self.schatten do for _, e in f.federn do Z.an(e.o, 0) end end
	end
	local x = stufe(seit, 0, 0.5)
	zeig(self.lichtstoss, Vector3.zero, D * (0.6 + 1.5 * raus(x)), if x < 1 then kr * (if r.wenig then 0.25 elseif a < 1.1 then 0.15 else 0.45) * (1 - x) ^ 1.5 else 0, oben * math.cos(u * 0.4) + cam.RightVector * math.sin(u * 0.4))

	-- Heiligenschein: schwebt darueber, haengt der Bewegung leicht nach
	local ziel = HOCH * D * (0.72 + 0.03 * math.sin(u * 1.9)) - (r.f - r.fTraege) * D * 0.5 - vor * D * 0.05
	self.halo = self.halo:Lerp(ziel, 1 - math.exp(-dt * 7))
	local daH = if r.gelandet then kr else weich(stufe(a, -1, -0.35))
	local hell = daH * (0.88 + 0.12 * schlag)
	local nick = CFrame.Angles(rad(14 + 3 * math.sin(u * 1.1)), 0, rad(3 * math.sin(u * 1.4))) + self.halo
	local hg = D * 0.78 * (0.5 + 0.5 * raus(stufe(a, -1, -0.3))) * (1 + 0.05 * schlag + 0.12 * nach + 0.22 * vorgr)
	Z.leg(self.haloringe[1], nick * CFrame.Angles(0, u * 0.9, 0), hg, if r.lod <= 3 then hell else 0)
	Z.leg(self.haloringe[2], nick * CFrame.new(0, D * 0.035, 0) * CFrame.Angles(rad(5), -u * 1.3, 0), hg * 1.18, if mittel then hell * 0.8 else 0)
	Z.leg(self.haloringe[3], nick * CFrame.new(0, -D * 0.03, 0) * CFrame.Angles(0, u * 0.5, rad(4)), hg * 0.72, if mittel then hell * (0.35 + 0.4 * nach) else 0)
	zeig(self.haloschein, self.halo, D * (1.25 + 0.4 * nach), hell * (0.2 + 0.14 * schlag + 0.25 * nach * (if r.wenig then 0.4 else 1)), oben, 1.3)
	for _, s in self.halosterne do zeig(s.o, nick * Z.kreis(s.w + u * s.v, hg * 0.5), D * 0.14 * (0.8 + 0.4 * math.sin(u * 5 + s.w * 3)), if mittel then hell else 0, oben) end

	-- Boten: von den Fluegeln und dem Schein der Figur in weiten Boegen zur Blase
	if a > -1.2 and a < 1.3 then
		for i, b in self.boten do
			local y = stufe(a, b.ab, b.ab + b.d)
			if y <= 0 or y >= 1 or not mittel then Z.an(b.o, 0) continue end
			if not b.von then
				local p = r:teilPos("UpperTorso", "Torso")
				if not p then Z.an(b.o, 0) continue end
				local rechts = r.vorne:Cross(HOCH)
				b.von = r.pos + p + (if b.art == "goldstern" then HOCH * 3 + Vector3.new(math.cos(b.dreh), 0, math.sin(b.dreh)) * 1.4 else rechts * b.s * (1 + 7 * b.u) + HOCH * (1 + 3 * b.u) - r.vorne * 1.2)
			end
			local nach2
			if b.art == "goldstern" then
				nach2 = nick * Z.kreis(b.dreh, hg * 0.5)
			else
				local s = self.fluegel[b.s].spitzen
				local q = s and s[math.clamp(math.ceil(b.u * #s), 1, #s)]
				nach2 = if q then q[1] else rahmen * Vector3.new(b.s * D * (0.4 + 0.6 * b.u), D * 0.2, D * 0.3)
			end
			local e = weich(y)
			local ort = (b.von - r.pos):Lerp(nach2, e) + (b.bogen * D * 0.35 + HOCH * D * 0.3) * math.sin(math.pi * e)
			local w = b.dreh + u * 2.2
			local achse = oben * math.cos(w) + cam.RightVector * math.sin(w)
			local da2 = math.sin(math.pi * y) ^ 0.5
			if b.art == "feder" then zeig(b.o, ort, D * 0.2, da2, achse, 0.36)
			else zeig(b.o, ort, D * (if b.art == "goldmini" then 0.07 else 0.13), da2, oben) end
		end
	end

	local kd = if a > 0 and r.lod <= 3 then stufe(a, 0, 0.05) * (1 - weich(stufe(a, 0.45, 1.15))) else 0
	if kd > 0.02 then
		local kl = L * 1.9
		self.korridor[1]:setz(function(x2) return r:hinter(x2 * kl) end, function(x2) return D * (0.9 + 0.9 * x2) end, function(x2) return kd * 0.36 * (1 - x2) ^ 0.8 * stufe(x2, 0.05, 0.45) end)
		self.korridor[2]:setz(function(x2) return r:hinter(x2 * kl) end, function(x2) return D * (0.5 - 0.2 * x2) end, function(x2) return kd * 0.6 * (1 - x2) * stufe(x2, 0.05, 0.45) end)
	else
		for _, b in self.korridor do b:aus() end
	end
	-- Schweif: zwei lange Lichtbaender, weissgoldener Strom, ein Hauch Regenbogen
	local l = L * (1 + 0.12 * schlag + 0.35 * nach)
	if sp > 0.02 and r.lod <= 3 then
		local st = sp * (0.85 + 0.15 * schlag)
		for i, b in self.goldbaender do
			local function ort(x2) return r:hinter(D * 0.32 + x2 * l * 1.1, u * 1.5 + x2 * 5.4 + i * math.pi, D * (0.36 + 0.1 * math.sin(x2 * 5 + u * 1.7)) * (1 - 0.2 * x2)) end
			b:setz(ort, function(x2) return D * (0.17 - 0.12 * x2) end, function(x2) return st * stufe(x2, 0, 0.1) * (1 - x2) ^ 0.8 end)
			if mittel then self.goldschleier[i]:setz(ort, function(x2) return D * (0.42 - 0.18 * x2) end, function(x2) return st * 0.6 * stufe(x2, 0, 0.1) * (1 - x2) end) else self.goldschleier[i]:aus() end
		end
		self.strom:setz(function(x2) return r:hinter(D * 0.3 + x2 * l * 0.9) end, function(x2) return D * (0.42 - 0.3 * x2) end, function(x2) return st * 0.72 * stufe(x2, 0, 0.08) * (1 - x2) end)
		if nah then self.bogenband:setz(function(x2) return r:hinter(D * 0.4 + x2 * l * 1.1, u * 0.8 + x2 * 3, D * 0.22) end, function(x2) return D * (0.5 + 0.2 * x2) end, function(x2) return st * 0.24 * stufe(x2, 0, 0.15) * (1 - x2) end) else self.bogenband:aus() end
	else
		for i = 1, 2 do self.goldbaender[i]:aus() self.goldschleier[i]:aus() end
		self.strom:aus()
		self.bogenband:aus()
	end
	for _, f in self.federn do -- drehen sich, sinken, werden zu Lichtpunkten
		local y = (u - f.ab) / f.d
		if y >= 1 or not mittel then Z.an(f.o, 0) Z.an(f.l, 0) continue end
		f.s += r.schlupf * dt * 0.42
		f.p += f.v * dt
		local ort = f.p + r:hinter(f.s) - HOCH * D * 0.34 * y * y + r.q1 * math.sin(u * 2.4 + f.w) * D * 0.06
		local w = f.w + math.sin(u * f.dreh) * 1.1
		zeig(f.o, ort, D * f.g, kr * stufe(y, 0, 0.1) * (1 - stufe(y, 0.6, 0.85)), oben * math.cos(w) + cam.RightVector * math.sin(w), 0.34 * (0.5 + 0.5 * math.abs(math.cos(u * f.dreh))))
		zeig(f.l, ort, D * 0.17, kr * math.sin(math.pi * stufe(y, 0.6, 1)), oben)
	end
	for i, p in self.perlen do
		if not mittel or sp < 0.02 then Z.an(p.o, 0) continue end
		local y, z = r.laeuft(r.gleit, p.v, p.p)
		if z ~= p.z then p.z, p.w, p.rad, p.g = z, rng:NextNumber(0, pi2), rng:NextNumber(0.15, 0.55) * D, rng:NextNumber(0.04, 0.09) * D end
		zeig(p.o, r:hinter(D * 0.4 + y * l, p.w + u * 0.6, p.rad) + HOCH * D * 0.12 * y, p.g * (1 + 0.6 * stufe(y, 0.94, 1)), sp * 1.3 * stufe(y, 0, 0.1) * (1 - stufe(y, 0.94, 1)), oben)
	end
	for i, s in self.sterne do
		if not mittel or sp < 0.02 then Z.an(s.o, 0) continue end
		local y, z = r.laeuft(r.gleit, 0.75, s.p)
		if z ~= s.z then s.z, s.w, s.rad, s.g = z, rng:NextNumber(0, pi2), rng:NextNumber(0.1, 0.7) * D, rng:NextNumber(0.08, 0.18) end
		zeig(s.o, r:hinter(D * 0.3 + y * l * 1.15, s.w, s.rad), s.g * D, sp * 1.3 * stufe(y, 0, 0.1) * (1 - y) * (0.6 + 0.4 * math.sin(u * 8 + i)), oben)
	end
	self.strahler.CFrame = CFrame.lookAt(-r.f * D * 0.3, Vector3.zero)
	self.staub.Rate = if mittel and sp > 0.05 then (70 + 60 * schlag + 60 * nach) * sp * r.viel else 0
	self.staub.Speed = NumberRange.new(r.schlupf * 0.35, r.schlupf * 0.8)
end

function M:weg()
	local g = H.hautVon(self.r.blase)
	if g then g.hell = 0 end
end

return M
