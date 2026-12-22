-- Bubble Safari: FlugCosmic (ModuleScript). "Galactic Voyage": die Galaxie aus Cosmic.lua lebt weiter, aussen zwei Sternenstaubringe, Sterne werden angezogen oder herumgeschleudert, dahinter ein Nebelschweif; alle 1.5 bis 2.5 s eine Mini-Supernova.
local RS = script.Parent
local Z = require(RS:WaitForChild("FlugTeile"))
local H = Z.H
local stufe, weich, raus = H.stufe, H.weich, H.raus
local rgb, WEISS, zeig = Z.rgb, Z.WEISS, Z.zeig
local VIOLETT, MAGENTA, BLAU, GOLD, TIEF = rgb(175, 110, 255), rgb(255, 90, 215), rgb(125, 170, 255), rgb(255, 228, 175), rgb(92, 40, 190)
local rng = Random.new()
local pi2 = math.pi * 2
local M = {}
M.__index = M

function M.neu(r)
	local n = r.nabe
	local s = setmetatable({ r = r, bis = 1.6, nova = -9, sn = 2.2 }, M)
	s.galaxie = H.hautVon(r.blase)
	-- Energiebaender vom Koerper zur Blase
	s.baender = {}
	for i, t in { { "RightHand", "Right Arm" }, { "UpperTorso", "Torso" }, { "LeftHand", "Left Arm" } } do
		s.baender[i] = { b = Z.band(n, 9, "linie", { LightEmission = 0.6, Brightness = 1.9, Color = Z.farbe(({ VIOLETT, MAGENTA, BLAU })[i]) }), teil = t, ab = 0.02 * i, p = i * 2.1 }
	end
	-- Staubringe aussen (der erste gehoert zur Galaxie), Neigung wandert langsam
	s.staub = { Z.scheibe(n, "staub2", rgb(225, 205, 255), 2.2), Z.scheibe(n, "staub1", WEISS, 2.2) }
	s.ringsterne = {}
	for i = 1, math.ceil(12 * r.viel) do s.ringsterne[i] = { o = Z.bild(n, "stern", { LightEmission = 1, Brightness = 2, Color = Z.farbe(if i % 3 == 0 then GOLD else rgb(215, 200, 255)) }), w = rng:NextNumber(0, pi2), v = rng:NextNumber(0.7, 2.3), g = rng:NextNumber(0.05, 0.12), l = i % 2 } end
	-- Schwerkraft: Sterne auf gekruemmten Bahnen
	s.sog = {}
	for i = 1, math.ceil(16 * r.viel) do s.sog[i] = { o = Z.bild(n, if i % 3 == 0 then "stern" else "glanz", { LightEmission = 1, Brightness = 2, Color = Z.farbe(({ WEISS, BLAU, GOLD, rgb(255, 180, 240) })[i % 4 + 1]) }), x = rng:NextNumber(), neu = true } end
	-- Splitter, die beim Start mitgenommen werden
	s.splitter = {}
	for i = 1, math.ceil(8 * r.viel) do s.splitter[i] = { o = Z.bild(n, "strich", { LightEmission = 0.8, Brightness = 2.4, Color = Z.farbe(rgb(225, 205, 255), rgb(150, 190, 255)) }), n = rng:NextUnitVector(), w = rng:NextNumber(0, pi2), g = rng:NextNumber(0.12, 0.22) } end
	-- Schweif
	s.nebel = {}
	for i = 1, math.ceil(13 * r.viel) do s.nebel[i] = { o = Z.bild(n, "nebel", { LightEmission = 0.35, Brightness = 1.3, ZOffset = -0.7, Color = Z.farbe(if i % 3 == 0 then rgb(150, 50, 190) else TIEF) }), p = i / math.ceil(13 * r.viel), w = rng:NextNumber(0, pi2), dreh = rng:NextNumber(-0.6, 0.6), g = rng:NextNumber(0.55, 0.95) } end
	s.strom = Z.band(n, 10, "linie", { LightEmission = 0.65, Brightness = 2, Color = Z.farbe(MAGENTA) })
	s.strom2 = Z.band(n, 10, "linie", { LightEmission = 0.6, Brightness = 1.6, Color = Z.farbe(BLAU) })
	s.sterne = {}
	for i = 1, math.ceil(34 * r.viel) do s.sterne[i] = { o = Z.bild(n, if i % 4 == 0 then "stern" else "glanz", { LightEmission = 1, Brightness = 2, Color = Z.farbe(({ WEISS, rgb(190, 210, 255), GOLD, rgb(235, 190, 255) })[i % 4 + 1]) }), p = rng:NextNumber(), z = -1, gross = i % 4 == 0 } end
	s.fragmente = {}
	for i = 1, math.ceil(3 * r.viel) do s.fragmente[i] = { o = Z.scheibe(n, "arme", WEISS, 1.6), p = i / 3, z = -1 } end
	s.schnuppen = {}
	for i = 1, 4 do s.schnuppen[i] = { o = Z.bild(n, "strich", { LightEmission = 1, Brightness = 2.6, Color = Z.farbe(WEISS, rgb(170, 200, 255)) }), ab = -9, d = 0.6 } end
	s.strahler = Instance.new("Attachment")
	s.strahler.Parent = n
	s.staubflug = Z.funken(s.strahler, "glanz", { LockedToPart = true, EmissionDirection = Enum.NormalId.Back, SpreadAngle = Vector2.new(20, 20), Lifetime = NumberRange.new(0.6, 1.3), LightEmission = 1, Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, WEISS), ColorSequenceKeypoint.new(0.4, BLAU), ColorSequenceKeypoint.new(1, VIOLETT) }),
		Size = Z.zahlen({ 0, 0 }, { 0.12, 0.2 }, { 0.7, 0.14 }, { 1, 0 }) })
	-- Warp-Tunnel des Abschusses: violetter Nebel und zu Linien gestreckte Sterne ziehen von vorn ueber die Blase nach hinten
	s.tunnel, s.warplinien = {}, {}
	for i = 1, math.ceil(20 * r.viel) do s.tunnel[i] = { o = Z.bild(n, "nebel", { LightEmission = 0.6, Brightness = 1.7, ZOffset = -0.4, Color = Z.farbe(({ TIEF, rgb(150, 70, 220), rgb(120, 90, 255) })[i % 3 + 1]) }), w = i * 2.4, p = (i * 0.618) % 1, dreh = rng:NextNumber(0, pi2) } end
	for i = 1, math.ceil(26 * r.viel) do s.warplinien[i] = { o = Z.bild(n, "linie", { LightEmission = 1, Brightness = 2.6, Color = Z.farbe(({ WEISS, rgb(200, 205, 255), rgb(235, 190, 255) })[i % 3 + 1]) }), w = rng:NextNumber(0, pi2), p = rng:NextNumber(), rad = rng:NextNumber(0.62, 1.5), v = rng:NextNumber(0.8, 1.3) } end
	-- Supernova
	s.lichtstoss = Z.bild(n, "glanz", { LightEmission = 1, Brightness = 2, ZOffset = 0.1, Color = Z.farbe(rgb(238, 220, 255)) })
	s.wolke = Z.bild(n, "glutring", { LightEmission = 0.9, Brightness = 1.8, ZOffset = 0.12, Color = Z.farbe(rgb(225, 190, 255)) })
	return s
end

function M:schnuppe(von, richtung, dauer)
	for _, s in self.schnuppen do
		if self.r.u - s.ab > s.d then
			s.ab, s.d, s.von, s.r = self.r.u, dauer, von, richtung
			return
		end
	end
end

function M:bild(dt, a)
	local r = self.r
	local u, D, L, sp, kr = r.u, r.D, r.L, r.spur, r.kraft
	local cam = workspace.CurrentCamera.CFrame
	local oben = cam.UpVector
	local nah, mittel = r.lod == 1, r.lod <= 2
	r.leuchten = 0.5

	if a >= 0.02 and not self.los then -- violette Schockwelle
		self.los = true
		r:ring("welle", VIOLETT, D * 0.4, D * 2, 0.8, 0.85, D * 0.15)
		r:ring("glutring", rgb(215, 180, 255), D * 0.5, D * 1.6, 0.7, 0.6, D * 0.3, 1)
	end
	-- Energiebaender: haengen erst am Koerper, loesen sich und werden in Flugrichtung mitgezogen
	for _, b in self.baender do
		local s = weich(stufe(a, -0.9, -0.3)) * (1 - stufe(a, 0.12, 0.3))
		if s < 0.02 or r.lod > 2 then b.b:aus() continue end
		local p = r:teilPos(b.teil[1], b.teil[2])
		if p and a < b.ab then b.p0 = r.pos + p end
		if not b.p0 then b.b:aus() continue end
		local fern = b.p0 - r.pos
		local los = weich(stufe(a, b.ab, b.ab + 0.22))
		local n0 = fern.Unit
		local anker = n0 * D * 0.5
		b.b:setz(function(x)
			local xx = x * (1 - los)
			local q = anker:Lerp(fern, xx)
			local bogen = math.sin(math.pi * x) * D * 0.28
			return q + (r.q1 * math.cos(u * 2 + b.p + x * 3) + r.q2 * math.sin(u * 2 + b.p + x * 3)) * bogen + r.f * D * 0.5 * los * x
		end, function(x) return 0.7 * (1 - 0.6 * x) end, function(x) return s * 0.8 * (1 - x * (0.3 + 0.7 * los)) end)
	end

	local warp = if r.lod <= 2 and a >= 0 then stufe(a, 0, 0.05) * (1 - weich(stufe(a, 0.4, 0.75))) else 0
	local lw = math.max(warp, if a > 1 then r.entladung * 0.9 * kr else 0)
	if warp > 0.02 then
		for _, t in self.tunnel do
			local x = (t.p + a * 1.9) % 1
			local wo = t.w + x * 0.8
			zeig(t.o, r:hinter(D * (-1.5 + 6 * x), wo, D * (1.15 + 0.35 * x)), D * (1.1 + 0.7 * x), warp * 0.75 * math.sin(math.pi * x) ^ 0.6, oben * math.cos(t.dreh) + cam.RightVector * math.sin(t.dreh))
		end
	elseif self.tunnelAn then
		for _, t in self.tunnel do Z.an(t.o, 0) end
	end
	self.tunnelAn = warp > 0.02
	for _, t in self.warplinien do
		if lw < 0.03 or not mittel then Z.an(t.o, 0) continue end
		local x = (t.p + u * 1.5 * t.v) % 1
		local s0 = D * (-1.6 + 6 * x)
		Z.linie(t.o, r:hinter(s0, t.w, D * t.rad), r:hinter(s0 + D * 1.5 * lw, t.w, D * t.rad), D * 0.028, lw * math.sin(math.pi * x) ^ 0.5)
	end

	-- Mini-Supernova / Warp-Impuls: Anlauf 0.45 s, Lichtstoss, Ring, danach wieder ruhig
	if kr > 0.7 and a > 1.1 then
		self.bis -= dt
		if self.bis <= 0 then
			self.bis = rng:NextNumber(1.5, 2.5)
			self.nova = u
			r:ring("welle", rgb(215, 190, 255), D * 0.9, D * 2.3, 0.85, 0.75, 0)
			r:ring("staub1", WEISS, D, D * 2, 1, 0.7, D * 0.1, 1.5)
			r:stoss(0.2)
			r:entladen(1)
			r:durchbruch("glutring", rgb(220, 190, 255), D * 1.6, 0.8, 1.7)
			r:tonSpielen("warp", 0.5, 1)
			for i = 1, 3 do self:schnuppe(rng:NextUnitVector() * D * 0.4 - r.f * D * 0.3, (-r.f * 2 + rng:NextUnitVector()).Unit, rng:NextNumber(0.45, 0.7)) end
		end
	end
	local anlauf = if r.gelandet then 0 else weich(1 - math.clamp(self.bis / 0.45, 0, 1))
	local seit = u - self.nova
	local nach = math.exp(-seit * 4)
	r.laden = 0.75 * anlauf
	r.leuchten = 0.5 + 0.8 * anlauf + 1.2 * nach * (if r.wenig then 0.3 else 1)
	local g = self.galaxie
	if g then
		g.tempo = 1 + 3.2 * anlauf + 1.8 * nach + 4 * r.sammeln
		g.puls = 0.45 * anlauf + 0.5 * nach + 1.2 * r.druck * (if r.wenig then 0.4 else 1)
		g.eng = (1 - 0.8 * r.druck) * (1 - 0.25 * anlauf) -- vor dem Abschuss schrumpft die Galaxie zu einem hellen Punkt
		g.funkel = 1 + 0.8 * nach
		if self.schluss ~= r.gelandet and r.gelandet then self.schluss = true g.tempo, g.puls, g.funkel, g.eng = 1, 0, nil, 1 end
	end
	local x = stufe(seit, 0, 0.42)
	local stark = if r.wenig then 0.3 else 0.75
	zeig(self.lichtstoss, Vector3.zero, D * (0.3 + 1.3 * raus(x)), if x < 1 then kr * stark * (1 - x) ^ 1.6 else 0, oben)
	zeig(self.wolke, Vector3.zero, D * (0.25 + 0.95 * raus(x)), if x < 1 then kr * 0.7 * (1 - x) else 0, oben * math.cos(u) + cam.RightVector * math.sin(u))

	-- Zwei verschieden geneigte Staubringe, einzelne Sterne ueberholen
	local neig = { CFrame.Angles(math.rad(52 + 9 * math.sin(u * 0.3)), 0, math.rad(-28 + 10 * math.sin(u * 0.23))), CFrame.Angles(math.rad(-24 + 8 * math.sin(u * 0.27 + 1)), 0, math.rad(42 + 9 * math.sin(u * 0.19))) }
	for i, o in self.staub do Z.leg(o, neig[i] * CFrame.Angles(0, u * ({ 0.5, -0.38 })[i], 0), D * ({ 1.62, 1.86 })[i] * (1 - 0.08 * anlauf) * (0.7 + 0.3 * weich(kr)), if r.lod <= 3 then kr * ({ 0.95, 0.7 })[i] else 0) end
	for _, s in self.ringsterne do
		if not mittel then Z.an(s.o, 0) continue end
		zeig(s.o, neig[s.l + 1] * Z.kreis(s.w + u * s.v * (if s.l == 0 then 1 else -1), D * (if s.l == 0 then 0.72 else 0.83)), s.g * D * (0.8 + 0.4 * math.sin(u * 6 + s.w * 4)), kr, oben)
	end
	-- Schwerkraft (nur Bild): naehern sich auf Spiralen; manche umkreisen erst, manche werden nach hinten geschleudert
	for i, s in self.sog do
		if not nah and i % 2 == 0 or not mittel or kr < 0.02 then Z.an(s.o, 0) continue end
		s.x += dt * (s.v or 0.6) * (1 + 1.6 * anlauf)
		if s.x >= 1 or s.neu then
			s.x, s.neu, s.v = if s.neu then rng:NextNumber() else 0, nil, rng:NextNumber(0.35, 0.75)
			s.cf, s.r0, s.w, s.art, s.g = CFrame.Angles(rng:NextNumber(-1, 1), 0, rng:NextNumber(-1, 1)), rng:NextNumber(1.1, 1.7), rng:NextNumber(0, pi2), rng:NextInteger(1, 3), rng:NextNumber(0.04, 0.1)
			s.sinn = if rng:NextNumber() < 0.5 then 1 else -1
		end
		local y = s.x
		local rad, w, weg = 0, 0, Vector3.zero
		local da2 = stufe(y, 0, 0.15)
		if s.art == 1 then -- direkt hinein, immer schneller
			rad = 0.5 + (s.r0 - 0.5) * (1 - y ^ 2.2)
			w = 1.2 * y + 2.6 * y ^ 3
			da2 *= 1 - stufe(y, 0.92, 1)
		elseif s.art == 2 then -- kreist erst
			rad = 0.62 + (s.r0 - 0.62) * (1 - weich(stufe(y, 0, 0.45))) - 0.14 * weich(stufe(y, 0.85, 1))
			w = 7 * y
			da2 *= 1 - stufe(y, 0.9, 1)
		else -- Schleuder: nah heran, dann im Bogen nach hinten weg
			rad = 0.56 + (s.r0 - 0.56) * math.abs(1 - 2 * y) ^ 1.3
			w = 1.5 * y + 2.4 * weich(y)
			weg = -r.f * D * 2 * stufe(y, 0.5, 1) ^ 1.8
			da2 *= 1 - stufe(y, 0.8, 1)
		end
		zeig(s.o, s.cf * Z.kreis(s.w + w * s.sinn, rad * D) + weg, s.g * D * (if i % 3 == 0 then 2 else 1.3), kr * da2, oben)
	end
	for _, s in self.splitter do -- Kristallsplitter aus der Pusteanimation, ziehen ein Stueck mit
		local y = stufe(a, -0.3, 2.4)
		if y <= 0 or y >= 1 or not mittel then Z.an(s.o, 0) continue end
		local q = CFrame.fromAxisAngle(s.n, u * 1.4 + s.w) * s.n:Cross(Vector3.yAxis + s.n * 0.2).Unit
		zeig(s.o, q * D * (0.62 + 0.25 * y) - r.f * D * 0.9 * y * y, D * s.g, math.sin(math.pi * y) * 0.95, (q + s.n * math.sin(u * 3 + s.w)).Unit, 0.3)
	end

	-- Schweif: dunkler Nebel, zwei verdrehte Stroeme, Sterne, Galaxiesplitter
	for i, s in self.nebel do
		if r.lod > 3 or sp < 0.02 then Z.an(s.o, 0) continue end
		local y = r.laeuft(r.gleit, 0.42, s.p)
		local w = s.w + u * s.dreh
		zeig(s.o, r:hinter(D * 0.25 + y * L * 1.1, s.w + y * 2.6 + u * 0.4, D * (0.08 + 0.26 * y)), D * s.g * (0.7 + 0.75 * y), sp * 0.62 * stufe(y, 0, 0.14) * (1 - y) ^ 0.8, oben * math.cos(w) + cam.RightVector * math.sin(w))
	end
	if sp > 0.02 and r.lod <= 3 then
		self.strom:setz(function(x2) return r:hinter(D * 0.32 + x2 * L, u * 0.9 + x2 * 4.2, D * (0.12 + 0.2 * x2) * (1 + 0.5 * math.noise(u * 0.5 + x2 * 2, 4))) end, function(x2) return D * (0.2 - 0.11 * x2) end, function(x2) return sp * 0.8 * stufe(x2, 0, 0.12) * (1 - x2) end)
		self.strom2:setz(function(x2) return r:hinter(D * 0.32 + x2 * L * 0.9, u * 0.9 + x2 * 4.2 + 2.6, D * (0.2 + 0.18 * x2)) end, function(x2) return D * (0.12 - 0.07 * x2) end, function(x2) return sp * 0.6 * stufe(x2, 0, 0.12) * (1 - x2) end)
	else
		self.strom:aus()
		self.strom2:aus()
	end
	for i, s in self.sterne do -- bleiben im Raum stehen, die aeltesten verblassen zuerst
		if not mittel or sp < 0.02 then Z.an(s.o, 0) continue end
		local y, z = r.laeuft(r.gleit, 0.8, s.p)
		if z ~= s.z then s.z, s.w, s.rad, s.g = z, rng:NextNumber(0, pi2), rng:NextNumber(0.05, 0.75) ^ 0.7 * D, if s.gross then rng:NextNumber(0.1, 0.24) else rng:NextNumber(0.03, 0.075) end
		zeig(s.o, r:hinter(D * 0.3 + y * L * 1.2, s.w + y * 0.5, s.rad), s.g * D, sp * 1.4 * stufe(y, 0, 0.08) * (1 - y) * (0.7 + 0.3 * math.sin(u * 7 + i)), oben)
	end
	for _, s in self.fragmente do
		if not nah or sp < 0.02 then Z.an(s.o, 0) continue end
		local y, z = r.laeuft(r.gleit, 0.45, s.p)
		if z ~= s.z then s.z, s.w, s.cf, s.g = z, rng:NextNumber(0, pi2), CFrame.Angles(rng:NextNumber(-0.9, 0.9), 0, rng:NextNumber(-0.9, 0.9)), rng:NextNumber(0.22, 0.36) end
		Z.leg(s.o, CFrame.new(r:hinter(D * 0.6 + y * L, s.w, D * 0.45)) * s.cf * CFrame.Angles(0, u * 2.2, 0), D * s.g * (0.6 + 0.5 * y), sp * stufe(y, 0, 0.15) * (1 - y))
	end
	self.sn -= dt
	if self.sn <= 0 and kr > 0.6 and mittel then
		self.sn = rng:NextNumber(1.2, 2.8)
		self:schnuppe(rng:NextUnitVector() * D * 0.75 + r.f * D * 0.6, (-r.f + rng:NextUnitVector() * 0.35).Unit, 0.55)
		r:tonSpielen("schnuppe", 0.22, rng:NextNumber(0.9, 1.2))
	end
	for _, s in self.schnuppen do
		local y = (u - s.ab) / s.d
		if y > 1 then Z.an(s.o, 0) continue end
		zeig(s.o, s.von + s.r * D * 2.6 * y, D * 0.75 * math.sin(math.pi * math.min(1, y * 1.6)) + 0.1, kr * (1 - y) ^ 0.7, s.r, 0.1)
	end
	self.strahler.CFrame = CFrame.lookAt(-r.f * D * 0.3, Vector3.zero)
	self.staubflug.Rate = if mittel and sp > 0.05 then 130 * sp * r.viel else 0
	self.staubflug.Speed = NumberRange.new(r.schlupf * 0.35, r.schlupf * 0.8)
end

function M:weg()
	local g = self.galaxie
	if g then g.tempo, g.puls, g.funkel, g.eng = 1, 0, nil, 1 end
end

return M
