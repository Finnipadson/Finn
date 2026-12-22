-- Bubble Safari: FlugTornado (ModuleScript). "Cyclone Flight": ein Mini-Tornado in der Blase, kreisende Begleitblasen, dahinter drei verwobene Luftspiralen; alle 1 bis 1.8 s stoesst der Wirbel einen Regenbogenring aus.
local RS = script.Parent
local Z = require(RS:WaitForChild("FlugTeile"))
local H = Z.H
local stufe, weich, raus = H.stufe, H.weich, H.raus
local rgb, WEISS, zeig = Z.rgb, Z.WEISS, Z.zeig
local BLAU, PINK = rgb(130, 225, 255), rgb(255, 150, 225)
local rng = Random.new()
local pi2 = math.pi * 2
local M = {}
M.__index = M

function M.neu(r)
	local n = r.nabe
	local s = setmetatable({ r = r, w = rng:NextNumber(0, 6), eng = 0, bis = 0.9, tausch = 1.4 }, M)
	-- Mini-Tornado im Inneren
	s.trichter = {}
	for i = 1, 3 do s.trichter[i] = Z.band(n, 10, if i == 3 then "band" else "linie", { LightEmission = 0.6, Brightness = if i == 3 then 2 else 1.7, ZOffset = -0.25, Color = Z.farbe(if i == 1 then WEISS elseif i == 2 then rgb(200, 240, 255) else WEISS) }) end
	s.wirbel = { Z.scheibe(n, "wirbel", WEISS, 1.4), Z.scheibe(n, "wirbel", rgb(210, 235, 255), 1.4), Z.scheibe(n, "wirbel", WEISS, 1.2) }
	s.licht = {}
	for i = 1, math.ceil(12 * r.viel) do s.licht[i] = { o = Z.bild(n, "glanz", { LightEmission = 1, ZOffset = -0.1, Color = Z.farbe(if i % 2 == 0 then BLAU else rgb(255, 215, 245)) }), y = rng:NextNumber(-0.75, 0.75), v = rng:NextNumber(3.5, 6), p = rng:NextNumber(0, pi2) } end
	-- Luftstroeme, die sich beim Start um die Blase legen
	s.stroeme = {}
	for i = 1, 3 do s.stroeme[i] = { b = Z.band(n, 8, "linie", { LightEmission = 0.6, Brightness = 1.8, Color = Z.farbe(({ BLAU, PINK, WEISS })[i]) }), cf = CFrame.Angles(math.rad(-30 + 28 * i), 0, math.rad(20 - 18 * i)), v = 3.6 + 0.7 * i } end
	-- Der Tornado des Abschusses: steht erst senkrecht um die Blase, kippt in die Flugrichtung und wird zum Wirbeltunnel
	s.tunnel = {}
	for i = 1, 4 do s.tunnel[i] = Z.band(n, 14, if i % 2 == 0 then "band" else "linie", { LightEmission = 0.6, Brightness = 2, Color = Z.farbe(({ WEISS, BLAU, PINK, rgb(210, 240, 255) })[i]) }) end
	s.tunnelblasen = {}
	for i = 1, math.ceil(22 * r.viel) do s.tunnelblasen[i] = { o = Z.bild(n, "mini" .. (i % 3 + 1), { LightEmission = 0.35, Brightness = 1.8 }), x = i / math.ceil(22 * r.viel), w = rng:NextNumber(0, pi2), g = rng:NextNumber(0.05, 0.13) } end
	-- Begleiter
	s.begleiter = {}
	local anz = math.clamp(math.ceil(16 * r.viel), 8, 16)
	for i = 1, anz do
		s.begleiter[i] = { o = Z.bild(n, "mini" .. (i % 3 + 1), { LightEmission = 0.3, Brightness = 1.7 }), g = rng:NextNumber(0.05, 0.15), rad = rng:NextNumber(0.62, 0.95), v = rng:NextNumber(1.8, 4.2), p = rng:NextNumber(0, pi2),
			cf = CFrame.Angles(math.rad(rng:NextNumber(-38, 38)), 0, math.rad(rng:NextNumber(-38, 38))), a = rng:NextNumber(0.8, 1.6), da = 1 }
	end
	-- Schweif
	s.spiralen = {}
	for i = 1, 3 do s.spiralen[i] = Z.band(n, 13, if i == 3 then "band" else "linie", { LightEmission = 0.7, Brightness = if i == 3 then 3 else 2.8, Color = Z.farbe(({ BLAU, PINK, WEISS })[i]) }) end
	s.perlen = {}
	for i = 1, math.ceil(18 * r.viel) do s.perlen[i] = { o = Z.bild(n, "mini" .. (i % 3 + 1), { LightEmission = 0.3 }), p = i / math.ceil(18 * r.viel), v = rng:NextNumber(0.55, 0.9), z = -1 } end
	s.ringblasen = {}
	for i = 1, math.ceil(8 * r.viel) do s.ringblasen[i] = { o = Z.bild(n, "mini" .. (i % 3 + 1), { LightEmission = 0.35 }), w = i / math.ceil(8 * r.viel) * pi2 } end
	return s
end

function M:bild(dt, a)
	local r = self.r
	local u, D, L, sp, kr = r.u, r.D, r.L, r.spur, r.kraft
	local cam = workspace.CurrentCamera.CFrame
	local oben = cam.UpVector
	local nah, mittel = r.lod == 1, r.lod <= 2
	r.leuchten = 0.5
	-- Drehung kommt aus dem Pusten: anfangs noch sehr schnell
	local tempo = 1 + 1.4 * math.exp(-math.max(0, a) * 1.4) + 1.6 * self.eng
	self.w += dt * tempo
	local w = self.w

	local ta = if r.lod <= 2 then weich(stufe(a, -0.55, -0.25)) * (1 - weich(stufe(a, 0.35, 0.95))) else 0
	if ta > 0.02 then
		self.tunnelAn = true
		local kipp = weich(stufe(a, -0.4, 0.04))
		local achse = CFrame.fromAxisAngle(r.q1, math.rad(90) * (1 - kipp)):VectorToWorldSpace(-r.f) -- von oben nach hinten
		if achse.Y < 0 and kipp < 0.5 then achse = -achse end
		local e1 = r.q1
		local e2 = e1:Cross(achse).Unit
		local lang = D * (1.5 + 0.4 * kipp) + L * 1.3 * stufe(a, 0, 0.18)
		local auf = 1 + 0.5 * stufe(a, 0, 0.5)
		local function ort(x, ww, mal)
			local s0 = -D * 0.65 * (1 - 0.6 * kipp) + x * lang
			local rad = D * (0.42 + 0.5 * x ^ 0.8) * auf * (mal or 1) * (1 - 0.22 * r.druck)
			local q = e1 * math.cos(ww) * rad + e2 * math.sin(ww) * rad
			return (if r.imFlug and s0 > 0 then r:hinter(s0) else achse * s0) + q
		end
		for i, b in self.tunnel do b:setz(function(x) return ort(x, -w * 9 + i * pi2 / 4 + x * 8.5) end, function(x) return D * (0.1 + 0.12 * x) end, function(x) return ta * 0.85 * stufe(x, 0, 0.1) * (1 - x) ^ 0.6 end) end
		for _, p in self.tunnelblasen do
			local x = (p.x + u * 0.8) % 1
			zeig(p.o, ort(x, -w * 7 + p.w + x * 6, 1.1), p.g * D, ta * math.sin(math.pi * x) ^ 0.5, oben)
		end
	elseif self.tunnelAn then
		self.tunnelAn = false
		for _, b in self.tunnel do b:aus() end
		for _, p in self.tunnelblasen do Z.an(p.o, 0) end
	end

	-- Alle 1 bis 1.8 s: Wirbel zieht sich zusammen und stoesst einen Ring aus
	if kr > 0.6 and a > 1.1 then
		self.bis -= dt
		if self.bis < 0.4 then self.eng = weich(1 - math.max(0, self.bis) / 0.4) end
		if self.bis <= 0 then
			self.bis = rng:NextNumber(1.2, 2.1)
			self.kippen = -(self.kippen or 1)
			r:entladen(0.75)
			r:durchbruch("wirbel", WEISS, D * 1.7, 0.7, 1.6)
			self.ringAb = u
			r:ring("regenring", WEISS, D * 0.35, D * 2, 1, 0.95, D * 0.4, 5, 1.2)
			r:ring("welle", BLAU, D * 0.3, D * 1.5, 0.6, 0.45, D * 0.3)
			r:stoss(0.16)
			r:tonSpielen("ring", 0.4, 1)
			r:tonSpielen("wirbel", 0.45, 1)
		end
	end
	if self.bis >= 0.4 then self.eng *= math.exp(-dt * 13) end -- oeffnet sich schlagartig
	r.laden = if r.gelandet then 0 else self.eng * 0.8
	r.neigen = 3 * (self.kippen or 1) * r.entladung
	local goldhaut = H.hautVon(r.blase)
	if goldhaut then goldhaut.hell = 0.7 * r.glut + 0.4 * r.entladung * (if r.wenig then 0.4 else 1) end
	local eng = 1 - 0.45 * self.eng
	local sicht = if r.haut then 1 else math.max(kr, 0)

	-- Mini-Tornado: unten schmal, oben breit, biegt sich leicht
	local da = kr * (if mittel then 1 else 0)
	local function achse(y) return Vector3.new(math.sin(u * 1.9 + y * 2) * 0.045, y, math.cos(u * 1.6 + y * 1.7) * 0.045) * D end
	for i, b in self.trichter do
		if da < 0.02 then b:aus() continue end
		b:setz(function(x)
			local rad = (0.05 + 0.27 * x ^ 1.3) * D * eng * (1 + 0.12 * math.sin(u * 3 + x * 5 + i))
			return achse(-0.36 + 0.68 * x) + Z.kreis(w * 6.5 + i * pi2 / 3 + x * 7.5, rad)
		end, function(x) return D * (0.035 + 0.055 * x) end, function(x) return da * 0.8 * math.sin(math.pi * (0.08 + 0.84 * x)) end)
	end
	for i, o in self.wirbel do
		local y = ({ 0.31, 0.08, -0.2 })[i]
		Z.leg(o, CFrame.new(achse(y)) * CFrame.Angles(0, w * (5.5 + i), 0), D * ({ 0.66, 0.42, 0.24 })[i] * eng, da * ({ 0.6, 0.5, 0.5 })[i])
	end
	for i, p in self.licht do -- an der Innenwand mitgerissen
		if not nah then Z.an(p.o, 0) continue end
		local y = p.y + 0.12 * math.sin(u * 0.9 + i)
		zeig(p.o, Z.kreis(w * p.v + p.p, math.sqrt(math.max(0.05, 1 - y * y)) * 0.44 * D, y * 0.44 * D), D * 0.075, da * (0.5 + 0.4 * math.sin(u * 5 + i)), oben)
	end

	-- Luftstroeme um die Blase: stark beim Start, danach nur noch ein Hauch
	local str = kr * (0.22 + 0.68 * math.exp(-math.max(0, a - 0.2) * 1.6) + 0.35 * self.eng)
	for i, s in self.stroeme do
		if not mittel or str < 0.02 then s.b:aus() continue end
		s.b:setz(function(x) return s.cf * Z.kreis(w * s.v + i * 2 - x * 2.9, D * (0.55 + 0.05 * math.sin(x * 4 + u * 3)), D * 0.08 * math.sin(x * 3)) end, function(x) return D * 0.075 * math.sin(math.pi * (0.1 + 0.85 * x)) end, function(x) return str * (1 - x) ^ 0.7 * stufe(x, 0, 0.1) end)
	end

	-- Begleitblasen: verschieden schnell, ueberholen sich, kommen naeher und weichen aus
	self.tausch -= dt
	if self.tausch <= 0 and kr > 0.7 and mittel then
		self.tausch = rng:NextNumber(1.6, 3)
		local b = self.begleiter[rng:NextInteger(1, #self.begleiter)]
		if not b.rein then b.rein = u end
	end
	for i, b in self.begleiter do
		if r.lod > 3 or (r.lod == 3 and i % 2 == 0) then Z.an(b.o, 0) continue end
		local rad = b.rad * (1 + 0.13 * math.sin(u * b.a + b.p)) * (1 - 0.18 * self.eng)
		local g, da2 = b.g, kr
		local ww = w * b.v + b.p
		if b.rein then -- verschmilzt mit der grossen Blase, gegenueber loest sich eine neue
			local y = u - b.rein
			if y < 0.5 then
				rad += (0.42 - rad) * weich(y / 0.5)
				g *= 1 - 0.3 * stufe(y, 0.3, 0.5)
			elseif y < 1.2 then
				if not b.drin then
					b.drin = true
					r:welle(0.05)
					r:tonSpielen("blub", 0.3, 1.2)
				end
				ww += math.pi
				local z = raus((y - 0.5) / 0.7)
				rad = 0.44 + (rad - 0.44) * z
				g *= z
			else
				b.p += math.pi
				b.rein, b.drin = nil, nil
				ww += math.pi
			end
		end
		zeig(b.o, b.cf * Z.kreis(ww, rad * D, D * 0.07 * math.sin(u * 1.3 + b.p * 3)), g * D, da2 * 0.95, oben)
	end

	-- Schweif: drei verwobene Spiralen, nach hinten breiter und durchsichtiger
	for i, b in self.spiralen do
		if r.lod > 3 or sp < 0.02 then b:aus() continue end
		b:setz(function(x) return r:hinter(D * 0.34 + x * L, -w * 4.2 + x * 9.5 + i * pi2 / 3, D * (0.2 + 0.42 * x ^ 0.8) * eng) end, function(x) return D * (if i == 3 then 0.16 + 0.16 * x else 0.1 + 0.05 * x) end, function(x) return sp * (if i == 3 then 0.85 else 0.75) * stufe(x, 0, 0.08) * (1 - x) ^ 1.1 end,
			if i == 3 and nah then function(x) return Color3.fromHSV((u * 0.35 - x * 0.8) % 1, 0.4, 1) end else nil)
	end
	for i, p in self.perlen do
		if not mittel or sp < 0.02 then Z.an(p.o, 0) continue end
		local x, z = r.laeuft(r.gleit, p.v, p.p)
		if z ~= p.z then p.z, p.w, p.g, p.r = z, rng:NextNumber(0, pi2), rng:NextNumber(0.035, 0.1) * D, rng:NextNumber(0.4, 1.15) end
		zeig(p.o, r:hinter(D * 0.4 + x * L * 1.12, -w * 3 + p.w + x * 7, D * (0.2 + 0.42 * x) * p.r * eng), p.g * (0.5 + 0.5 * stufe(x, 0, 0.2)) * (1 + 0.6 * stufe(x, 0.94, 1)), sp * 1.3 * stufe(x, 0, 0.08) * (1 - stufe(x, 0.94, 1)), oben)
	end
	-- Blaeschen, die sich vom Ring loesen
	local y = if self.ringAb then (u - self.ringAb) / 1.15 else 1
	for i, p in self.ringblasen do
		local x = stufe(y, 0.12, 1)
		zeig(p.o, r:hinter(D * 0.5 + x * L * 0.7, p.w + y * 4, D * (0.3 + 1.2 * raus(x))), D * (0.05 + 0.03 * (i % 3)), if x > 0 and x < 1 and mittel then kr * math.sin(math.pi * x ^ 0.7) else 0, oben)
	end
end

return M
