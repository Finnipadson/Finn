-- Bubble Safari: FlugAbschuss (ModuleScript). Der gemeinsame Abschuss aller Blasen, eine durchgehende Bewegung um den Augenblick 0 = wirklicher Beginn des Flugs:
--   -0.55 Energie sammelt sich | -0.25 Blase wird zusammengedrueckt | -0.08 Stille | 0 Druckwelle, Licht, Knall, Rueckstoss | +0.15 Kamera wird mitgerissen (FlugKamera) | +0.65 beruhigt sich.
-- Dazu die Luftstroemungen an der Blase und die Druckringe bei hohem Tempo. Eigenes je Blase steht in FlugNormal, FlugOvercharge ... Staerke je Blase: FlugDaten (druck, wucht).
local RS = script.Parent
local Z = require(RS:WaitForChild("FlugTeile"))
local H = Z.H
local stufe, weich, raus = H.stufe, H.weich, H.raus
local rgb, WEISS, zeig = Z.rgb, Z.WEISS, Z.zeig
local rng = Random.new()
local pi2 = math.pi * 2
local A = {}
A.__index = A
-- f1 Hauptfarbe, f2 zweite Farbe, sog = Bilder der einfliessenden Teilchen, ringe = Ringe beim Zusammenziehen, tore = Ringe, durch die die Blase bricht { Zeit, Bild, Farbe, Groesse }, hauch = Bild der nach hinten fliegenden Teilchen
local ART = {
	normal = { f1 = rgb(190, 232, 255), f2 = rgb(255, 205, 240), sog = { "glanz", "mini1", "glanz", "mini2" }, ringe = "welle", tore = { { 0, "regenring", WEISS, 1.5 }, { 0.12, "welle", rgb(220, 240, 255), 1.4 } }, hauch = "mini2", spur = "band" },
	overcharge = { f1 = rgb(80, 215, 255), f2 = rgb(225, 250, 255), sog = { "glanz", "strich" }, ringe = "ering", tore = { { 0, "ering", rgb(225, 250, 255), 1.5 }, { 0.09, "ering", rgb(80, 215, 255), 1.75 }, { 0.2, "welle", rgb(180, 240, 255), 1.6 }, { 0.32, "ering", rgb(120, 190, 255), 1.9 } }, hauch = "glanz", spur = "linie" },
	tornado = { f1 = rgb(150, 228, 255), f2 = rgb(255, 170, 230), sog = { "mini1", "glanz", "mini3", "mini2" }, ringe = "wirbel", tore = { { 0, "wirbel", WEISS, 1.8 }, { 0.1, "regenring", WEISS, 1.7 }, { 0.22, "wirbel", rgb(190, 230, 255), 2.1 } }, hauch = "mini1", spur = "band" },
	cosmic = { f1 = rgb(175, 120, 255), f2 = rgb(230, 215, 255), sog = { "stern", "glanz", "glanz" }, ringe = "staub2", tore = { { 0, "glutring", rgb(225, 195, 255), 1.5 }, { 0.12, "staub1", WEISS, 2 }, { 0.26, "welle", rgb(190, 140, 255), 1.9 } }, hauch = "stern", spur = "linie" },
	divine = { f1 = rgb(255, 212, 105), f2 = rgb(255, 247, 220), sog = { "goldstern", "goldmini", "glanz" }, ringe = "umlauf", tore = { { 0, "halo", WEISS, 1.9 }, { 0.1, "umlauf", rgb(255, 240, 190), 2.3 }, { 0.22, "portal3", WEISS, 2.7 } }, hauch = "goldstern", spur = "linie" },
}

function A.neu(r)
	local n, c = r.nabe, ART[r.art]
	local s = setmetatable({ r = r, c = c, uhr = 0, torNr = 1, druckring = 1.4 }, A)
	s.sog = {}
	for i = 1, math.ceil(24 * r.viel) do
		local bild = c.sog[i % #c.sog + 1]
		s.sog[i] = { o = Z.bild(n, bild, { LightEmission = 0.8, Brightness = 2, Color = Z.farbe(if i % 2 == 0 then c.f1 else c.f2) }), strich = bild == "strich", p = rng:NextNumber(), v = rng:NextNumber(0.8, 1.3), w = rng:NextNumber(0, pi2), g = rng:NextNumber(0.05, 0.1) * (if bild == "stern" or bild == "goldstern" then 1.8 else 1),
			cf = CFrame.Angles(rng:NextNumber(-1.4, 1.4), 0, rng:NextNumber(-1.4, 1.4)) }
	end
	s.ringe = {}
	for i = 1, 3 do s.ringe[i] = { o = Z.scheibe(n, c.ringe, if i == 2 then c.f2 else c.f1, 2, 0.8), cf = CFrame.Angles(math.rad(({ 70, 35, -40 })[i]), 0, math.rad(({ 0, 55, -35 })[i])) } end
	s.kern = Z.bild(n, "glanz", { LightEmission = 1, Brightness = 2.4, ZOffset = 0.25, Color = Z.farbe(WEISS, c.f2) })
	s.hof = Z.bild(n, "glanz", { LightEmission = 1, Brightness = 1.5, ZOffset = 0.05, Color = Z.farbe(c.f1) })
	s.rand = Z.bild(n, "rand", { LightEmission = 0.9, Brightness = 2.2, ZOffset = 0.3, Color = Z.farbe(c.f2) })
	-- bleibt am Ort des Abschusses stehen
	s.stelle = H.teil(r.ordner, { Name = "Abschuss" })
	s.wellen = { Z.scheibe(s.stelle, "welle", c.f2, 2.2, 0.8), Z.scheibe(s.stelle, "welle", c.f1, 1.8, 0.7), Z.scheibe(s.stelle, "ering", c.f2, 1.3, 0.8) }
	s.licht = Z.bild(s.stelle, "glanz", { LightEmission = 1, Brightness = 2.4, Color = Z.farbe(WEISS, c.f1) })
	s.loch = Instance.new("Attachment")
	s.loch.Parent = s.stelle
	s.hauch = Z.funken(s.loch, c.hauch, { EmissionDirection = Enum.NormalId.Back, SpreadAngle = Vector2.new(48, 48), Speed = NumberRange.new(9, 26), Drag = 2.4, Lifetime = NumberRange.new(0.5, 1.2), LightEmission = 0.6, Color = Z.farbe(WEISS, c.f1), Size = Z.zahlen({ 0, 0.2 }, { 0.2, 0.55 }, { 0.85, 0.6 }, { 1, 0 }), Transparency = Z.zahlen({ 0, 0.1 }, { 0.7, 0.4 }, { 1, 1 }) })
	s.staub = Z.funken(s.loch, "glanz", { EmissionDirection = Enum.NormalId.Front, SpreadAngle = Vector2.new(26, 26), Speed = NumberRange.new(30, 85), Drag = 3, Lifetime = NumberRange.new(0.25, 0.7), Color = Z.farbe(WEISS, c.f1), Size = Z.zahlen({ 0, 0.5 }, { 1, 0 }) })
	-- Abschussschweif und Luftstroemungen
	s.schweif = Z.band(n, 9, c.spur, { LightEmission = 0.8, Brightness = 2.2, ZOffset = -0.6, Color = Z.farbe(c.f2) })
	s.schweif2 = Z.band(n, 9, "linie", { LightEmission = 0.8, Brightness = 2, ZOffset = -0.5, Color = Z.farbe(c.f1) })
	s.stroeme = {}
	for i = 1, if r.viel >= 0.9 then 5 else 3 do s.stroeme[i] = { b = Z.band(n, 7, "linie", { LightEmission = 0.6, Brightness = 1.5, ZOffset = 0.3, Color = Z.farbe(WEISS, c.f1) }), w = i * pi2 / 5 + rng:NextNumber(-0.4, 0.4), v = rng:NextNumber(0.12, 0.4) * (if i % 2 == 0 then 1 else -1), p = rng:NextNumber(0, 6) } end
	return s
end

function A:vorher(dt, a, lz) -- Energie sammelt sich, wird zusammengedrueckt, Stille
	local r = self.r
	local D, u = r.D, r.u
	local cam = workspace.CurrentCamera.CFrame
	local oben = cam.UpVector
	local p1, p2 = r.sammeln, r.druck
	local still = a > -lz * 0.15 and a < 0
	self.uhr += dt * (if still then 0.1 else 0.9 + 2.4 * p1)
	local da = p1 * (if a < 0 then 1 else 1 - stufe(a, 0, 0.07))
	for _, t in self.sog do
		if da < 0.02 or r.lod > 2 then Z.an(t.o, 0) continue end
		local x = (self.uhr * t.v + t.p) % 1
		local rad = D * ((0.5 - 0.36 * p2) + (1.55 - 0.7 * p2) * (1 - x) ^ 1.4)
		local ort = t.cf * Z.kreis(t.w + x * 3.4 + u * 0.4, rad)
		local s = da * stufe(x, 0, 0.2) * (1 - stufe(x, 0.92, 1))
		if t.strich then zeig(t.o, ort, D * (0.14 + 0.2 * x), s, ort.Unit, 0.2) else zeig(t.o, ort, D * t.g * (1.2 - 0.5 * x), s, oben) end
	end
	for i, g in self.ringe do -- ziehen sich nacheinander auf die Blase zusammen
		local y = stufe(a, -lz * (1 - 0.17 * (i - 1)), -lz * (0.3 - 0.07 * i))
		Z.leg(g.o, g.cf * CFrame.Angles(0, u * 2, 0), D * (2.3 - 1.7 * weich(y)), if y > 0 and y < 1 and r.lod <= 2 then 0.75 * r.d.wucht ^ 0.5 * stufe(y, 0, 0.2) * (1 - stufe(y, 0.8, 1)) else 0)
	end
	local hell = if r.wenig then 0.45 else 1
	local nach = if a < 0 then 1 else 1 - stufe(a, 0, 0.12)
	zeig(self.kern, Vector3.zero, D * (0.75 - 0.5 * p2) * (1 + 0.06 * math.sin(u * 50) * (if still then 0 else 1)), (0.25 * p1 + 0.7 * p2) * nach * hell, oben)
	zeig(self.hof, Vector3.zero, D * (1.5 - 0.5 * p2), (0.12 * p1 + 0.3 * p2) * nach * hell * r.d.wucht ^ 0.5, oben)
	zeig(self.rand, Vector3.zero, D * 1.13 * (1 - (1 - r.d.druck) * p2), 0.6 * p2 * nach * hell, oben)
end

function A:los()
	local r, c = self.r, self.c
	local w = r.d.wucht
	self.ab = r.u
	self.stelle.CFrame = CFrame.lookAt(r.pos, r.pos + r.vorne)
	r:tonSpielen("los_" .. r.art, 0.5 + 0.25 * w, 1)
	r:schuetteln(0.55 * w)
	r:entladen(0.7 * w)
	if r.lod <= 2 then
		self.hauch:Emit(math.ceil((10 + 16 * w) * r.viel))
		self.staub:Emit(math.ceil(34 * w * r.viel))
	end
end

function A:bild(dt, a)
	local r, c = self.r, self.c
	local D, u, lz, w = r.D, r.u, r.lade, r.d.wucht
	local cam = workspace.CurrentCamera.CFrame
	if a < -lz - 0.05 then return end
	if not self.spann and a >= -lz then
		self.spann = true
		if a < -0.1 then r:tonSpielen("spann_" .. r.art, 0.45 + 0.15 * w, 0.55 / lz) end
	end
	if a < 0.3 then self:vorher(dt, a, lz) elseif not self.vorherAus then
		self.vorherAus = true
		for _, l in { self.sog, self.ringe } do for _, x in l do Z.an(x.o, 0) end end
		for _, x in { self.kern, self.hof, self.rand } do Z.an(x, 0) end
	end
	if a < 0 then return end
	if not self.ab then self:los() end

	-- Druckwelle, Luftring und Licht am Ort des Abschusses
	if self.stelle then
		local quer = CFrame.Angles(math.rad(90), 0, 0)
		local nah = stufe(math.abs((cam.Position - self.stelle.Position):Dot(r.f)), 3, 14) -- blendet nicht, wenn die Kamera hindurchfliegt
		for i, o in self.wellen do
			local y = stufe(a, 0.05 * (i - 1), 0.05 * (i - 1) + ({ 0.5, 0.65, 0.35 })[i])
			Z.leg(o, CFrame.new(0, 0, -D * 0.15 * i) * quer, D * (0.5 + ({ 2.4, 3.6, 1.7 })[i] * (0.6 + 0.6 * w) * raus(y)), if y > 0 and y < 1 and r.lod <= 3 then nah * ({ 0.95, 0.55, 0.8 })[i] * (1 - y) ^ 1.3 else 0)
		end
		local y = stufe(a, 0, 0.22)
		zeig(self.licht, Vector3.zero, D * (1.4 + 2.2 * w * raus(y)), if y < 1 then (if r.wenig then 0.18 else 0.28 + 0.36 * w) * (1 - y) ^ 1.5 else 0, cam.UpVector)
		if a > 2.2 then
			self.stelle:Destroy()
			self.stelle = nil
		end
	end
	-- Ringe, durch die die Blase bricht
	local tor = c.tore[self.torNr]
	if tor and a >= tor[1] and a < 1.5 then
		self.torNr += 1
		r:durchbruch(tor[2], tor[3], D * tor[4], 0.9, 2)
	end
	-- Abschussschweif: sofort da, geht in den normalen Schweif ueber
	local y = 1 - weich(stufe(a, 0.3, 1.05))
	if y > 0.01 and r.lod <= 3 and r.imFlug then
		local l = r.L * 1.5
		local da = stufe(a, 0, 0.04) * y * (0.5 + 0.4 * w)
		self.schweif:setz(function(x) return r:hinter(D * 0.2 + x * l) end, function(x) return D * (0.95 - 0.7 * x) * (0.5 + 0.5 * y) end, function(x) return da * (1 - 0.4 * r.d.wucht) * (1 - x) * (0.15 + 0.85 * stufe(x, 0.04, 0.35)) end) -- an der Blase zarter, damit sie im Licht sichtbar bleibt
		self.schweif2:setz(function(x) return r:hinter(D * 0.2 + x * l * 1.15) end, function(x) return D * (0.4 - 0.3 * x) end, function(x) return da * (1 - x) ^ 0.7 * (1.1 - 0.35 * r.d.wucht) * (0.2 + 0.8 * stufe(x, 0.04, 0.35)) end)
	else
		self.schweif:aus()
		self.schweif2:aus()
	end
	-- Luftstroemungen: beginnen vorn an der Blase, legen sich um sie und werden nach hinten gezogen
	local m = math.min(1, r.mass)
	local str = r.kraft * stufe(m, 0.25, 0.9) * 0.42 * (if r.gelandet then 0 else 1) * (1 + 0.8 * r.entladung)
	for i, s in self.stroeme do
		if str < 0.02 or r.lod > 2 then s.b:aus() continue end
		local lang = 0.6 + 1.5 * m + 0.5 * r.entladung
		local wo = s.w + u * s.v
		local puls = 0.55 + 0.45 * math.sin(u * 2.1 + s.p)
		s.b:setz(function(x)
			local q = -0.42 + x * (0.42 + lang)
			local rad = if q < 0 then math.sqrt(0.33 - q * q) else 0.575 + 0.05 * math.sin(x * 5 + u * 4 + i) * x
			return r:hinter(q * D, wo + x * 0.55, rad * D)
		end, function(x) return D * 0.05 * math.sin(math.pi * (0.08 + 0.9 * x)) end, function(x) return str * puls * math.sin(math.pi * math.min(1, x * 1.6 + 0.04) * 0.5) * (1 - x) ^ 0.7 end)
	end
	-- Druckringe bei hohem Tempo
	if m > 0.72 and a > 1.2 and not r.gelandet then
		self.druckring -= dt
		if self.druckring <= 0 then
			self.druckring = rng:NextNumber(1.3, 2.4)
			r:durchbruch("welle", c.f2, D * 1.45, 0.4, 1.3)
		end
	end
end

return A
