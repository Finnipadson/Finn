-- Bubble Safari: PetRarityEffects (ModuleScript). Licht, Teilchen, Ringe, Portale und Spannung je Seltenheit. Die Groesse des Tiers bestimmt nur, wie weit die Wellen reichen.
-- Alles haengt an zwei unsichtbaren Teilen und liest die gemeinsame Uhr tau (s seit der Landung der Blase). Orte sind relativ zum Boden unter der Blase (c.boden).
local RS = script.Parent
local Z = require(RS:WaitForChild("FlugTeile"))
local Buehne = require(RS:WaitForChild("Buehne"))
local H = Z.H
local stufe, weich, raus, teil = H.stufe, H.weich, H.raus, H.teil
local fenster = Buehne.fenster
local V, rad, sin, cos, pi = Vector3.new, math.rad, math.sin, math.cos, math.pi
local OBEN = Vector3.yAxis
local WEISS = Z.WEISS
local rng = Random.new()
local E = {}
E.__index = E

function E.neu(c)
	local st = c.st
	local s = setmetatable({ c = c, wellen = {}, u = 0, puls = 0, F = st.farbe, F2 = st.zweit }, E)
	local n = teil(c.ordner, { Name = "Buehne", CFrame = CFrame.new(c.boden) })
	s.n = n
	local r, viel = c.rang, c.viel
	s.glimm = Z.bild(n, "glanz", { ZOffset = -3, LightEmission = 0.9, Brightness = 1.1, Color = Z.farbe(s.F) })
	s.blitz = Z.bild(n, if r >= 5 then "mitte" else "glanz", { ZOffset = -1.5, LightEmission = 0.9, Brightness = 1.6, Color = Z.farbe(WEISS, s.F2) })
	s.netz = Z.bild(n, "lichtnetz", { ZOffset = 0.4, LightEmission = 0.7, Brightness = 1.8, Color = Z.farbe(WEISS, s.F2) }) -- reissende Seifenhaut
	-- Blaeschen: kreisen vorher, fliegen beim Platzen auseinander
	s.perlen = {}
	for i = 1, math.max(6, math.floor(st.tropfen * viel)) do
		s.perlen[i] = { o = Z.bild(n, if r == 5 and i % 2 == 0 then "goldmini" else "mini" .. (i % 3 + 1), { LightEmission = 0.4 }), g = rng:NextNumber(0.35, 1.05), w = rng:NextNumber(0, 6.28), h = rng:NextNumber(-0.5, 0.6), kreist = r >= 2 and r < 6 and i <= 3 + r }
	end
	-- Lichtpunkte: Reste vom Flug kreisen und sammeln sich in der Blase, spaeter Sterne
	s.lichter = {}
	for i = 1, math.max(5, math.floor((7 + r) * viel)) do
		s.lichter[i] = { o = Z.bild(n, if i % 3 == 0 then "stern" else "glanz", { LightEmission = 0.9, Brightness = 2, Color = Z.farbe(WEISS:Lerp(if r == 6 then Z.rgb(190, 230, 255) else s.F, 0.45)) }), w = i * 2.4, h = rng:NextNumber(-0.6, 0.7), t = i * 0.045 }
	end
	s.sterne = {}
	for i = 1, math.floor(st.sterne * viel) do s.sterne[i] = { o = Z.bild(n, if r == 5 then "goldstern" else "stern", { LightEmission = 0.9, Brightness = 2, Color = Z.farbe(WEISS:Lerp(if i % 2 == 0 then s.F else s.F2, 0.6)) }) } end
	s.tropfen = Z.funken(n, "glanz", { LightEmission = 0.7, Color = Z.farbe(WEISS, s.F), Speed = NumberRange.new(c.D0 * 1.4, c.D0 * 3.4), SpreadAngle = Vector2.new(180, 180), Drag = 2.2, Acceleration = V(0, -20, 0), Lifetime = NumberRange.new(0.4, 0.95), Size = Z.zahlen({ 0, 0.42 }, { 0.7, 0.3 }, { 1, 0 }) })
	if r >= 3 then s.tor = Z.scheibe(n, "rand", s.F, 2, 0.85) s.tor2 = Z.scheibe(n, "regenring", s.F2, 1.4, 0.7) end
	if r >= 4 then
		local gold = r == 5
		s.kreise = { { o = Z.scheibe(n, if gold then "portal1" else "siegel", s.F, 1.8, 0.8), g = 1, v = 0.35 }, { o = Z.scheibe(n, if gold then "halo" else "karte2", s.F2, 1.6, 0.8), g = 0.66, v = -0.55 }, { o = Z.scheibe(n, if gold then "umlauf" else "karte1", s.F, 1.6, 0.8), g = 1.32, v = -0.2 } }
		s.schnee = Z.funken(n, if gold then "goldstern" else "stern", { LightEmission = 0.9, Color = Z.farbe(s.F2, s.F), Speed = NumberRange.new(0.5, 2), SpreadAngle = Vector2.new(180, 180), Acceleration = V(0, -2.2, 0), Lifetime = NumberRange.new(1.6, 3), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-60, 60), Size = Z.zahlen({ 0, 0 }, { 0.2, 0.55 }, { 0.8, 0.4 }, { 1, 0 }) })
		s.licht = Instance.new("PointLight")
		s.licht.Brightness, s.licht.Range, s.licht.Color, s.licht.Shadows = 0, 34, s.F, false
		s.licht.Parent = n
		s.risse = Z.bild(n, "risse", { ZOffset = 0.5, LightEmission = 0.9, Brightness = 2.2, Color = Z.farbe(WEISS, s.F) })
	end
	if r == 4 or r == 6 then
		s.kristalle = {}
		for i = 1, math.max(5, math.floor(9 * viel)) do
			local p = teil(c.ordner, { Name = "Kristall", Size = V(0.26, 0.85, 0.26) * rng:NextNumber(0.7, 1.35), Color = s.F:Lerp(s.F2, i % 3 / 3):Lerp(Color3.new(), 0.3), Material = Enum.Material.Neon, Transparency = 1 })
			s.kristalle[i] = { p = p, w = i / 9 * 6.28, r = 0.85 + 0.22 * (i % 3), k = rad(({ 12, -28, 40 })[i % 3 + 1]), v = ({ 1.5, -1.1, 0.8 })[i % 3 + 1], dir = rng:NextUnitVector() }
		end
		s.portal = { Z.scheibe(n, "glutring", s.F, 2, 0.85), Z.scheibe(n, if r == 6 then "portal2" else "portal3", s.F2, 1.8, 0.8), Z.scheibe(n, "tiefe", Z.rgb(14, 6, 30), 1, 0), Z.scheibe(n, if r == 6 then "arme" else "wirbel", s.F, 1.6, 0.8), Z.scheibe(n, if r == 6 then "saturn" else "karte3", s.F2, 1.6, 0.8) }
	end
	if r >= 5 then
		s.saeule = Z.bild(n, "saeule", { LightEmission = 0.9, Brightness = 1.6, Color = Z.farbe(if r == 5 then WEISS else s.F2), ZOffset = -1 })
		s.gold = r == 5 and Z.bild(n, "goldmini", { ZOffset = 0.3, LightEmission = 0.5, Brightness = 1.3 })
		s.baender = {}
		for i = 1, if viel < 0.7 then 2 else 3 do s.baender[i] = Z.band(n, 12, if r == 5 then "goldband" else "band", { LightEmission = 0.8, Brightness = 1.8 }) end
	end
	if r == 6 then
		s.kern = teil(c.ordner, { Name = "Dunkel", Shape = Enum.PartType.Ball, Color = Z.rgb(3, 2, 8), Material = Enum.Material.SmoothPlastic, Transparency = 1 })
		s.rand = Z.bild(n, "regenring", { ZOffset = 0.3, LightEmission = 0.5, Brightness = 1.2 })
		s.augen = { Z.bild(n, "glanz", { ZOffset = 4, LightEmission = 0.9, Brightness = 2.6, Color = Z.farbe(s.F2) }), Z.bild(n, "glanz", { ZOffset = 4, LightEmission = 0.9, Brightness = 2.6, Color = Z.farbe(s.F2) }), Z.bild(n, "glanz", { ZOffset = 4.1, LightEmission = 1, Brightness = 3 }), Z.bild(n, "glanz", { ZOffset = 4.1, LightEmission = 1, Brightness = 3 }) }
		s.scherben = {}
		for i = 1, math.max(12, math.floor(26 * viel)) do
			s.scherben[i] = { p = teil(c.ordner, { Name = "Scherbe", Size = V(rng:NextNumber(0.6, 1.7), rng:NextNumber(0.5, 1.5), 0.12), Color = if i % 4 == 0 then s.F:Lerp(s.F2, rng:NextNumber()) else Z.rgb(30, 18, 52), Material = if i % 4 == 0 then Enum.Material.Neon else Enum.Material.SmoothPlastic, Reflectance = 0.3, Transparency = 1 }), d = rng:NextUnitVector(), weit = rng:NextNumber(0.9, 1.9), ziel = V(rng:NextNumber(-0.42, 0.42), rng:NextNumber(0.12, 0.92), rng:NextNumber(-0.3, 0.3)), dreh = rng:NextUnitVector(), v = rng:NextNumber(1, 4) }
		end
		s.auf = Z.funken(n, "glanz", { LightEmission = 0.9, Color = Z.farbe(Z.rgb(170, 220, 255), s.F), Speed = NumberRange.new(0, 0.4), SpreadAngle = Vector2.new(180, 180), Acceleration = V(0, 5, 0), Lifetime = NumberRange.new(1.2, 2.2), Size = Z.zahlen({ 0, 0 }, { 0.3, 0.28 }, { 1, 0 }) })
	end
	return s
end

-- Ein wachsender Ring. lage: nil = flach am Boden, "vorn" = zur Kamera, sonst CFrame-Drehung
function E:ring(bild, farbe, von, bis, dauer, hell, ort, lage, dreh)
	local frei
	for _, w in self.wellen do if not w.ab and w.name == bild and w.vorn == (lage == "vorn") then frei = w break end end
	if not frei then
		if #self.wellen >= 22 then return end
		frei = { name = bild, vorn = lage == "vorn" }
		frei.o = if frei.vorn then Z.bild(self.n, bild, { LightEmission = 0.8, Brightness = 1.8 }) else Z.scheibe(self.n, bild, WEISS, 1.8, 0.8)
		table.insert(self.wellen, frei)
	end
	Z.farbig(frei.o, farbe)
	frei.ab, frei.von, frei.bis, frei.dauer, frei.hell, frei.ort, frei.lage, frei.dreh = self.u, von, bis, dauer, hell * (if self.c.wenig then 0.6 else 1), ort - self.c.boden, lage, dreh or 0
end
function E:bodenwelle(ort, bis, hell, farbe, dauer)
	ort = V(ort.X, self.c.boden.Y + 0.35, ort.Z)
	self:ring("welle", farbe or self.F2:Lerp(WEISS, 0.3), bis * 0.12, bis, dauer or 0.75, hell, ort)
end

-- Die Blase platzt: aus der Haut werden Blaeschen und Tropfen
function E:platzen(mitte)
	local c = self.c
	local p = mitte - c.boden
	self.platzAb, self.platzP, self.platzD = self.u, p, c.D
	for _, b in self.perlen do
		local d = rng:NextUnitVector()
		b.p, b.v, b.ab, b.dauer = p + d * c.D * 0.45, d * c.D * rng:NextNumber(0.9, 2.3) + c.vor * 3 + OBEN * 2, self.u, rng:NextNumber(0.9, 2.5)
	end
	local a = teil(c.ordner, { CFrame = CFrame.new(mitte) })
	self.tropfen.Parent = a
	self.tropfen:Emit(math.ceil((16 + 10 * c.rang) * c.viel))
	self:ring("rand", self.F2:Lerp(WEISS, 0.5), c.D * 1.02, c.D * (1.5 + 0.25 * c.rang), 0.32 + 0.04 * c.rang, 0.9, mitte, "vorn")
end
-- Die Energie bricht heraus (bei allen ausser der hoechsten Stufe gleichzeitig mit dem Platzen)
function E:ausbruch(mitte)
	local c, r = self.c, self.c.rang
	self.ausAb = self.u
	self.blitzP = mitte - c.boden
	if r < 2 then return end
	local g = c.D * (0.8 + 0.2 * r)
	self:bodenwelle(c.boden, g * 2, 0.6)
	if r >= 3 then self:ring("welle", self.F, c.D * 0.7, g * 2.4, 0.6, 0.9, mitte, "vorn") end
	if r >= 4 then for i = 1, r - 2 do task.delay(0.09 * i, function() if self.n.Parent then self:ring(if i % 2 == 0 then "regenring" else "rand", if i % 2 == 0 then self.F2 else self.F, c.D, g * (2 + 0.7 * i), 0.8, 0.7, mitte, if i % 2 == 0 then "vorn" else nil, 1) end end) end end
end
function E:landung(ort, breit)
	local c, r = self.c, self.c.rang
	self.landAb, self.landP = self.u, ort - c.boden
	for i, s in self.sterne do
		local w = i / #self.sterne * 6.28 + rng:NextNumber(-0.2, 0.2)
		s.v = V(cos(w), rng:NextNumber(0.9, 1.9), sin(w)) * breit * rng:NextNumber(0.5, 0.95)
		s.p = self.landP + V(cos(w), 0.3, sin(w)) * breit * 0.35
		s.g, s.dauer, s.ab = rng:NextNumber(0.7, 1.4) * math.clamp(breit / 7, 0.8, 2.4), rng:NextNumber(0.7, 1.3), self.u
	end
	if r >= 5 then
		for i = 0, 2 do self:ring(({ "portal1", "halo", "umlauf" })[i + 1], if i == 1 then self.F2 else self.F, breit * 0.4, breit * (1.8 + 0.8 * i), 1 + 0.25 * i, 0.8, ort + OBEN * 0.4, nil, 0.8 - 0.8 * i) end
	end
end

function E:bild(dt, tau)
	self.u += dt
	local c, u = self.c, self.u
	local r, aus, land, D = c.rang, c.aus, c.land, c.D
	local x = tau / aus
	local m = c.mitte - c.boden
	local cam = workspace.CurrentCamera.CFrame
	local oben, rechts = cam.UpVector, cam.RightVector
	local zu = (cam.Position - c.mitte).Unit
	local da = tau < c.platzt
	self.puls *= math.exp(-dt * 5)
	local wenig = if c.wenig then 0.45 else 1

	-- Schimmer hinter der Blase, spaeter hinter dem Tier
	local gl = if r == 1 then 0.12 * weich(stufe(x, 0.2, 1)) elseif r == 6 then 0.55 * fenster(tau, 3.3, 3.8, aus, aus + 0.5) else (0.2 + 0.07 * r) * weich(stufe(x, 0.15, 0.95)) + 0.35 * self.puls
	local nach = if tau > aus then 1 - weich(stufe(tau, aus + 0.1, land + 0.4)) else 1
	Z.zeig(self.glimm, m, D * (1.9 + 0.25 * r) * (1 + 0.12 * self.puls), gl * nach * wenig, oben)
	-- Reste vom Flug kreisen um die Blase und sammeln sich darin; ab Legendaer fliegen sie ein zweites Mal zurueck
	for i, l in self.lichter do
		local y = stufe(tau, l.t, 0.75 + l.t)
		local zweit = if r >= 5 then stufe(x, 0.42 + l.t * 0.2, 0.72 + l.t * 0.3) else 0
		if r == 6 then zweit = stufe(tau, 4 + l.t * 0.5, 4.35 + l.t * 0.5) end
		local wo = if zweit > 0 and zweit < 1 then zweit else y
		local w = l.w + wo * 4.2 + u * 0.7
		local rr = D * (if zweit > 0 and zweit < 1 then 2.6 else 1.15) * (1 - weich(wo)) + D * 0.05
		Z.zeig(l.o, m + V(cos(w) * rr, l.h * rr, sin(w) * rr), 0.95 * (1 - 0.4 * wo), fenster(wo, 0, 0.15, 0.82, 1), oben)
	end
	-- Blaeschen
	for i, b in self.perlen do
		if b.ab then
			local y = (u - b.ab) / b.dauer
			if y < 1 then
				b.v = b.v * math.exp(-dt * 2.3) + V(0, 1.6 * dt, 0)
				b.p += b.v * dt
				if b.p.Y < 0.3 then b.p = V(b.p.X, 0.3, b.p.Z) end
			end
			Z.zeig(b.o, b.p, b.g * (1 + 0.5 * stufe(y, 0.93, 1)), if y < 1 then 1 - stufe(y, 0.93, 1) else 0, oben)
		elseif b.kreist then
			local w = b.w + u * 0.9
			local rr = D * (0.66 + 0.06 * sin(u * 1.3 + i))
			Z.zeig(b.o, m + V(cos(w) * rr, b.h * D * 0.7 + 0.25 * sin(u * 2 + i), sin(w) * rr), b.g * 0.9, weich(stufe(tau, 0.2 + i * 0.06, 0.6 + i * 0.06)), oben)
		end
	end
	-- Zerreissende Haut und Lichtblitz
	if self.platzAb then
		local y = (u - self.platzAb) / 0.22
		Z.zeig(self.netz, self.platzP, self.platzD * (1 + 0.45 * raus(math.min(1, y))), if y < 1 then 0.85 * (1 - y) else 0, oben)
	end
	if self.ausAb then
		local y = (u - self.ausAb) / (0.2 + 0.05 * r)
		Z.zeig(self.blitz, self.blitzP, D * (1.2 + 0.4 * r) * (0.5 + raus(math.min(1, y))), if y < 1 then (0.35 + 0.05 * r) * (1 - y) ^ 1.5 * wenig else 0, oben)
	end
	for _, s in self.sterne do
		if s.ab then
			local y = (u - s.ab) / s.dauer
			if y < 1 then
				s.v = s.v * math.exp(-dt * 1.6) - V(0, 9 * dt, 0)
				s.p += s.v * dt
			end
			Z.zeig(s.o, s.p, s.g * (1.3 - 0.5 * y), if y < 1 then (1 - y) ^ 0.6 * (0.75 + 0.25 * sin(u * 30 + s.g * 9)) else 0, oben)
		end
	end

	-- Ab Selten: ein stehender Ring, durch den das Tier springt
	local steh = Z.quer(c.vor)
	if self.tor and r ~= 6 then
		local y = stufe(tau, aus - 0.05, aus + c.luft * 0.95)
		local ort = m + c.vor * D * 0.32
		local si = fenster(y, 0, 0.12, 0.45, 1)
		Z.leg(self.tor, (steh + ort) * CFrame.Angles(0, u, 0), math.max(D * 1.1, c.hoehe * 0.9) * (0.35 + 1.25 * raus(y)), si)
		Z.leg(self.tor2, (steh + ort * 0.98) * CFrame.Angles(0, -u * 1.4, 0), math.max(D * 1.1, c.hoehe * 0.9) * (0.3 + 1.05 * raus(y)), si * 0.7)
	end
	if self.kreise then -- Magischer Kreis am Boden
		local kr = if r == 6 then weich(stufe(tau, 3.2, 4.1)) else weich(stufe(x, 0.22, 0.7))
		local weg = 1 - weich(stufe(tau, land + 1.6, land + 3.4))
		local gr = math.max(D * 1.9, math.min(c.hoehe, 26) * 1.5)
		for i, k in self.kreise do
			Z.leg(k.o, CFrame.new((c.fuss or c.boden) - c.boden + V(0, 0.3 + i * 0.05, 0)) * CFrame.Angles(0, k.v * (u + 2.5 * x * x), 0), gr * k.g * (0.6 + 0.4 * kr) * (1 + 0.05 * self.puls), 0.62 * kr * weg)
		end
		local an = tau > aus and tau < land + 6
		self.schnee.Rate = if an then (if r >= 5 then 16 else 9) * c.viel else 0
		if an then self.schnee.ShapeInOut = Enum.ParticleEmitterShapeInOut.Outward end
		self.licht.Brightness = (0.8 * gl + 0.7 * (if self.ausAb then math.exp(-(u - self.ausAb) * 5) else 0)) * wenig
		local ri = if r == 6 then 0 else weich(stufe(x, 0.55, 0.97)) * (0.55 + 0.45 * self.puls + 0.15 * sin(u * 23) * wenig)
		Z.zeig(self.risse, m + zu * D * 0.44, D * 0.95, if da then ri else 0, oben)
	end
	if self.kristalle then -- Kristalle auf verschiedenen Bahnen
		local auf = if r == 6 then weich(stufe(tau, 3.5, 4.1)) else weich(stufe(x, 0.12, 0.5))
		local y = if self.ausAb then (u - self.ausAb) / 0.9 else 0
		for i, k in self.kristalle do
			local si = auf * (1 - weich(math.clamp(y, 0, 1)))
			k.p.Transparency = 1 - si
			if si > 0.01 then
				k.w += dt * k.v * (1 + 3.5 * x ^ 4)
				local g = (if r == 6 then c.riese * 0.62 else D * k.r) * (1 - 0.25 * stufe(x, 0.85, 1))
				local bahn = CFrame.Angles(k.k, 0, k.k * 0.6) * V(cos(k.w) * g, 0, sin(k.w) * g)
				local ort = c.boden + m + (if r == 6 then OBEN * (c.riese / 2 - m.Y) else Vector3.zero) + bahn + k.dir * D * 2.6 * raus(math.clamp(y, 0, 1))
				k.p.CFrame = CFrame.new(ort) * CFrame.Angles(k.k + u, k.w * 2, k.k)
			end
		end
	end
	if self.portal then -- Portal hinter dem Tier, bricht nach dem Heraustreten zusammen
		local von, bis = if r == 6 then 3.95 else aus * 0.74, if r == 6 then land + 0.15 else aus + 0.45
		local auf = H.raus(stufe(tau, von, aus + 0.06)) * (1 - weich(stufe(tau, bis, bis + 0.4)))
		local gr = (if r == 6 then math.max(D * 1.6, c.hoehe * 1.35) else math.max(D * 1.25, c.hoehe * 1.05)) * auf
		local mm = V(m.X, math.max(m.Y, gr * 0.42), m.Z) - c.vor * D * 0.12
		if r == 6 then c.torMitte = c.boden + mm end
		for i, o in self.portal do
			local k = ({ 1.35, 1.2, 0.86, 1.02, 1.5 })[i]
			Z.leg(o, (steh + mm - c.vor * (if i == 3 then 0.5 else 0.12 * i)) * CFrame.Angles(0, u * ({ 1.6, -0.6, 0, 2.6, 0.35 })[i], 0), gr * k, (if i == 3 then 0.97 elseif i == 5 then 0.3 else 0.85) * math.min(1, auf * 1.6))
		end
		if tau > bis and not self.zu then
			self.zu = true
			if r == 6 then
				for i = 0, 2 do self:ring(if i == 1 then "regenring" else "welle", if i == 1 then WEISS else self.F, D, D * (4 + 2 * i), 0.9 + 0.2 * i, 0.9, c.boden + OBEN * 0.4, nil, 1) end
				self:ring("rand", self.F2, gr, gr * 0.1, 0.4, 0.8, c.boden + mm, "vorn")
			end
		end
	end
	if self.saeule then -- Lichtstrahl von oben, goldene Haut, Baender
		local s1 = if r == 6 then 0 else weich(stufe(x, 0.5, 0.86))
		local ende = 1 - weich(stufe(tau, land + 0.2, land + 1.3))
		local s2 = weich(stufe(tau, aus - 0.02, aus + 0.1))
		local fuss = (c.fuss or c.boden) - c.boden
		Z.linie(self.saeule, m:Lerp(fuss, s2) * V(1, 0, 1), m:Lerp(fuss, s2) * V(1, 0, 1) + OBEN * 70, D * (0.35 + 0.3 * s1 + 0.9 * s2 + 0.08 * self.puls), (0.36 * s1 + 0.04 * s2) * ende * wenig)
		if self.gold then Z.zeig(self.gold, m + zu * D * 0.3, D * 0.98, if da then 0.75 * weich(stufe(x, 0.45, 0.9)) else 0, oben) end
		for i, b in self.baender do
			local y = stufe(tau, aus, aus + 1.9)
			if y > 0 and y < 1 then
				local breit = math.max(D * 0.6, math.min(c.hoehe, 24) * 0.55)
				local w0 = i * 2.1 + y * 5
				b:setz(function(z)
					local w = w0 - z * 3.4
					local rr = breit * (0.3 + 1.3 * raus(y)) * (1 - 0.35 * z)
					return fuss + V(cos(w) * rr, breit * (0.2 + 2 * raus(y) * (0.3 + 0.7 * (1 - z)) + 0.15 * sin(w * 2)), sin(w) * rr)
				end, function(z) return breit * 0.2 * sin(pi * math.clamp(z, 0.02, 0.98)) end, function(z) return 0.8 * sin(pi * z) * fenster(y, 0, 0.12, 0.6, 1) end)
			else b:aus() end
		end
	end
	if r == 6 then self:bruch(dt, tau, m, D, zu, oben, rechts) end

	for _, w in self.wellen do
		if w.ab then
			local y = (u - w.ab) / w.dauer
			if y >= 1 then
				w.ab = nil
				Z.an(w.o, 0)
			else
				local d, si = w.von + (w.bis - w.von) * raus(y), w.hell * stufe(y, 0, 0.06) * (1 - y) ^ 1.3
				if w.vorn then Z.zeig(w.o, w.ort, d, si, oben)
				else Z.leg(w.o, (if w.lage then w.lage else CFrame.identity) * CFrame.Angles(0, w.dreh * y, 0) + w.ort, d, si) end
			end
		end
	end
end

-- Hoechste Stufe: alles bleibt stehen, schwarze Blase, ein Augenpaar, Scherben, riesige Gestalt
function E:bruch(dt, tau, m, D, zu, oben, rechts)
	local c, u = self.c, self.u
	local dunkel = weich(stufe(tau, 0.85, 1.35))
	local da = tau < c.platzt
	self.kern.Transparency = if da then 1 - dunkel else 1
	if da then
		self.kern.Size = Vector3.one * D * 0.95
		self.kern.CFrame = CFrame.new(c.mitte)
	end
	Z.zeig(self.rand, m + zu * D * 0.2, D * 1.1, if da then dunkel * 0.9 else 0, oben)
	-- Augen in der schwarzen Blase: oeffnen, blicken, schliessen
	local auf = fenster(tau, 1.5, 1.72, 2.2, 2.36) * (1 - 0.9 * fenster(tau, 1.9, 1.95, 1.97, 2.03))
	for i = 1, 2 do
		local s = if i == 1 then -1 else 1
		local ort = m + rechts * (s * D * 0.15 + 0.25 * sin(tau * 2)) + oben * D * 0.06 + zu * D * 0.5
		Z.zeig(self.augen[i], ort, D * 0.34 * auf, if da then math.min(1, auf * 1.4) else 0, oben, 1.5 / math.max(0.25, auf))
		Z.zeig(self.augen[i + 2], ort, D * 0.13 * auf, if da then math.min(1, auf * 1.6) else 0, oben, 1.7 / math.max(0.25, auf))
	end
	-- Scherben fliegen auseinander, stehen, und fuegen sich zur Gestalt
	local a = tau - c.platzt
	local h = c.riese
	for _, s in self.scherben do
		local si = if a < 0 then 0 else 1 - weich(stufe(a, 0.95, 1.2))
		s.p.Transparency = 1 - si
		if si > 0.01 then
			local weit = m + s.d * D * (0.42 + s.weit * (1 - math.exp(-a * 4.5)))
			weit = V(weit.X, math.max(0.6, weit.Y), weit.Z)
			local y = weich(stufe(a, 0.45, 1))
			local ziel = V(m.X, 0, m.Z) + c.quer * s.ziel.X * h * 0.75 + OBEN * s.ziel.Y * h + c.vor * s.ziel.Z * h * 0.6
			s.p.CFrame = CFrame.new(c.boden + weit:Lerp(ziel, y)) * CFrame.fromAxisAngle(s.dreh, u * s.v * (1 - 0.7 * stufe(a, 0, 0.5)) + 4 * y)
		end
	end
	self.auf.Rate = if tau > 1 and tau < c.aus - 0.3 then 26 * c.viel else 0
	self.auf.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
end
return E
