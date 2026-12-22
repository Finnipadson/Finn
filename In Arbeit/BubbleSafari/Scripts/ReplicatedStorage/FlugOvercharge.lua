-- Bubble Safari: FlugOvercharge (ModuleScript). "Thunder Flight": unruhige geladene Haut, pulsierender Kern, laedt sich auf und schiesst sichtbar vor (das echte Tempo bleibt gleich), Blitzschweif mit zwei Lichtspuren.
-- Beim Abloesen haengen noch Blitze zwischen Koerper und Blase; sie werden laenger und reissen nacheinander.
local RS = script.Parent
local Z = require(RS:WaitForChild("FlugTeile"))
local H = Z.H
local stufe, weich, raus = H.stufe, H.weich, H.raus
local rgb, WEISS, zeig = Z.rgb, Z.WEISS, Z.zeig
local CYAN, HELL, TIEF = rgb(70, 225, 255), rgb(225, 250, 255), rgb(60, 130, 255)
local rng = Random.new()
local pi2 = math.pi * 2
local M = {}
M.__index = M

function M.neu(r)
	local n = r.nabe
	local s = setmetatable({ r = r, phase = "ruhe", bis = 0.8, zisch = 0 }, M)
	s.kern = Z.bild(n, "glanz", { LightEmission = 0.9, Brightness = 2, ZOffset = -0.2, Color = Z.farbe(CYAN) })
	s.kern2 = Z.bild(n, "glanz", { LightEmission = 1, Brightness = 2.5, ZOffset = -0.1, Color = Z.farbe(WEISS) })
	s.schein = Z.bild(n, "glanz", { LightEmission = 1, Brightness = 1.2, ZOffset = -0.8, Color = Z.farbe(TIEF) })
	s.innen, s.haut = {}, {}
	for i = 1, 3 do s.innen[i] = Z.blitz(n, 4, WEISS, CYAN, { ZOffset = 0 }) end
	for i = 1, math.ceil(7 * r.viel) do s.haut[i] = Z.blitz(n, 5, HELL, CYAN) end
	-- Verbindungen Koerper <-> Blase
	s.kabel = {}
	for i, t in { { "RightHand", "Right Arm" }, { "UpperTorso", "Torso" }, { "LeftHand", "Left Arm" }, { "Head", "Head" } } do
		s.kabel[i] = { b = Z.blitz(n, 7, HELL, CYAN), teil = t, riss = -0.01 + 0.025 * i, n = rng:NextUnitVector() }
	end
	s.haupt = { Z.blitz(n, 8, WEISS, HELL, { Brightness = 3 }), Z.blitz(n, 8, HELL, CYAN) } -- die eine, sehr helle Verbindung im Augenblick des Abschusses
	s.korridor = {} -- verzweigter Blitzkorridor hinter der Blase
	for i = 1, math.ceil(8 * r.viel) do s.korridor[i] = Z.blitz(n, 6, WEISS, CYAN) end
	s.rissteil = H.teil(r.ordner)
	s.riss = Z.bild(s.rissteil, "glanz", { LightEmission = 1, Brightness = 2.5, Color = Z.farbe(HELL) })
	s.rissfunken = Z.funken(s.rissteil, "glanz", { Speed = NumberRange.new(5, 14), SpreadAngle = Vector2.new(180, 180), Drag = 3, Lifetime = NumberRange.new(0.15, 0.4), Color = Z.farbe(WEISS, CYAN), Size = Z.zahlen({ 0, 0.35 }, { 1, 0 }) })
	-- Schweif
	s.ader = Z.band(n, 8, "linie", { LightEmission = 0.7, Brightness = 2.6, Color = Z.farbe(HELL) })
	s.spuren = {}
	for i = 1, 2 do s.spuren[i] = Z.band(n, 9, "linie", { LightEmission = 0.6, Brightness = 2, Color = Z.farbe(CYAN) }) end
	s.aeste = {}
	for i = 1, math.ceil(6 * r.viel) do s.aeste[i] = Z.blitz(n, 6, HELL, CYAN) end
	s.perlen = {}
	for i = 1, math.ceil(8 * r.viel) do s.perlen[i] = { o = Z.bild(n, "mini" .. (i % 3 + 1), { LightEmission = 0.6, Brightness = 2, Color = Z.farbe(rgb(130, 225, 255)) }), l = Z.bild(n, "glanz", { LightEmission = 1, Color = Z.farbe(CYAN), ZOffset = -0.1 }), p = i / math.ceil(8 * r.viel), v = rng:NextNumber(0.6, 0.9), z = -1 } end
	s.ziel = Z.blitz(n, 7, WEISS, CYAN)
	s.strahler = Instance.new("Attachment")
	s.strahler.Parent = n
	s.funkenflug = Z.funken(s.strahler, "glanz", { LockedToPart = true, EmissionDirection = Enum.NormalId.Back, SpreadAngle = Vector2.new(24, 24), Lifetime = NumberRange.new(0.25, 0.6), Color = Z.farbe(HELL, TIEF), Size = Z.zahlen({ 0, 0.38 }, { 1, 0 }), Drag = 0.6 })
	return s
end

-- alle Blitze zucken nur alle paar Hundertstel neu; bei "Weniger Lichtblitze" viel langsamer
function M:takt(b, u, kurz, lang)
	if u < b.bis then return false end
	b.bis = u + rng:NextNumber(kurz, lang) * (if self.r.wenig then 4 else 1)
	return true
end

function M:kabelBild(a)
	local r = self.r
	local vor = r.ab - 1.15 -- ab dem Knall der Pusteanimation
	local t = r.t
	for i, k in self.kabel do
		local p = if t > vor and a < k.riss and r.lod <= 2 then r:teilPos(k.teil[1], k.teil[2]) else nil
		if not p then
			if k.b.an then
				k.b:aus()
				if a >= k.riss and k.alt then -- reisst mit kleiner Entladung
					self.rissAb = r.u
					self.rissteil.CFrame = CFrame.new(r.pos + k.alt)
					self.rissfunken:Emit(math.ceil(10 * r.viel))
					r:tonSpielen("reissen", 0.4, 0.9 + 0.15 * i)
					r:schuetteln(0.12)
				end
			end
			continue
		end
		local n = (p.Unit + k.n * 0.7).Unit
		local bis = n * r.D * 0.48
		k.alt = p:Lerp(bis, 0.5)
		if self:takt(k.b, r.u, 0.03, 0.07) then k.b:zucken(p, bis, 0.34 * (1 - 0.4 * stufe(a, -0.1, k.riss)), if rng:NextNumber() < 0.85 then 0.95 else 0.25, 0.13) else k.b:halten(p, bis) end
	end
	local p = if a > -0.16 and a < 0.075 and r.lod <= 2 then r:teilPos("RightHand", "Right Arm") else nil
	for i, b in self.haupt do
		if not p then b:aus() continue end
		local bis = p.Unit * r.D * 0.3
		if self:takt(b, r.u, 0.02, 0.04) then b:zucken(p, bis, (if i == 1 then 0.9 else 1.7) * (if r.wenig then 0.6 else 1), (if i == 1 then 1 else 0.5) * weich(stufe(a, -0.16, -0.05)), 0.1) else b:halten(p, bis) end
	end
	local x = if self.rissAb then stufe(r.u - self.rissAb, 0, 0.16) else 1
	zeig(self.riss, Vector3.zero, 2.6 * (0.5 + raus(x)), if x < 1 then (1 - x) * (if r.wenig then 0.35 else 0.95) else 0, workspace.CurrentCamera.CFrame.UpVector)
end

function M:bild(dt, a)
	local r = self.r
	local u, D, L, sp, kr = r.u, r.D, r.L, r.spur, r.kraft
	local cam = workspace.CurrentCamera.CFrame
	local oben = cam.UpVector
	local nah, mittel = r.lod == 1, r.lod <= 2
	self:kabelBild(a)

	-- Beim Start: starker Druckring hinter der Blase
	if a >= 0.02 and not self.los then
		self.los = true
		r:ring("ering", CYAN, D * 0.5, D * 2.1, 0.55, 0.9, D * 0.3, 2)
	end
	local kd = if a > 0.01 and r.lod <= 2 then 1 - weich(stufe(a, 0.25, 0.75)) else 0
	for i, b in self.korridor do
		if kd < 0.03 then b:aus() continue end
		if self:takt(b, u, 0.03, 0.07) then
			local w1, s1 = i * 2.4 + rng:NextNumber(-0.4, 0.4), rng:NextNumber(0.05, 0.75)
			local lang = L * 1.6
			b:zucken(r:hinter(s1 * lang, w1, D * 0.62), r:hinter((s1 + 0.3) * lang, w1 + rng:NextNumber(-0.9, 0.9), D * rng:NextNumber(0.6, 1)), D * 0.09, kd * rng:NextNumber(0.6, 1), 0.16)
		end
	end
	-- Aufladen und Vorschiessen
	if kr > 0.6 and a > 1.1 then
		self.bis -= dt
		if self.phase == "ruhe" and self.bis <= 0 then
			self.phase, self.bis = "laden", 0.34
			r:tonSpielen("blitz", 0.2, 1.5)
		elseif self.phase == "laden" then
			r.laden = weich(1 - math.max(0, self.bis) / 0.34)
			r.zittern = r.laden * 0.8
			if self.bis <= 0 then
				self.phase, self.bis = "ruhe", rng:NextNumber(0.45, 1.05) -- zusammen mit dem Laden 0.8 bis 1.4 s
				self.schuss = u
				r:stoss(0.3)
				r:entladen(1)
				r:durchbruch("ering", HELL, D * 1.6, 0.9, 1.8)
				r:schuetteln(0.55)
				r:ring("ering", HELL, D * 0.55, D * 1.5, 0.4, 0.9, D * 0.35, -3)
				if mittel then self.funkenflug:Emit(math.ceil(22 * r.viel)) end
				r:tonSpielen("ueberschall", 0.55, 1)
			end
		end
	end
	if self.phase ~= "laden" then r.laden *= math.exp(-dt * 14) end
	local ladung = r.laden
	local nachschuss = if self.schuss then math.exp(-(u - self.schuss) * 3.2) else 0
	r.leuchten = 0.8 + 1.2 * ladung + 1.6 * nachschuss * (if r.wenig then 0.3 else 1)
	if r.haut then r.haut.hell = ladung * 0.8 + nachschuss * 0.6 end

	-- Kern: Uebernahme aus dem Pusten, pulsiert, entlaedt sich an die Haut
	local da = weich(stufe(r.t, r.los - 0.7, r.los - 0.15)) * (if r.gelandet then kr else 1)
	local puls = 1 + 0.12 * math.sin(u * 11) - 0.45 * ladung + 0.6 * nachschuss - 0.3 * r.druck
	local wo = Vector3.new(math.noise(u * 2, 1), math.noise(u * 2, 5), math.noise(u * 2, 9)) * D * 0.12
	zeig(self.kern, wo, D * 0.62 * puls, 0.85 * da * (1 - 0.55 * ladung), oben)
	zeig(self.kern2, wo, D * 0.26 * puls, 0.95 * da, oben)
	zeig(self.schein, Vector3.zero, D * (2 + 0.7 * nachschuss), (0.2 + 0.16 * ladung + 0.18 * nachschuss) * da, oben)
	for _, b in self.innen do
		if not mittel or da < 0.1 then b:aus() continue end
		if self:takt(b, u, 0.04, 0.11) then
			if rng:NextNumber() < 0.5 + 0.5 * ladung then b:zucken(wo, rng:NextUnitVector() * D * (0.47 - 0.27 * math.max(ladung, r.druck)), D * 0.05, 0.9 * da, 0.16) else b:aus() end
		end
	end
	for _, b in self.haut do -- kleine Blitze kriechen ueber die Oberflaeche
		if r.lod > 2 or da < 0.1 then b:aus() continue end
		if self:takt(b, u, 0.03, 0.09) then
			if rng:NextNumber() < 0.55 + 0.45 * ladung then
				local n1 = rng:NextUnitVector()
				b:haut(n1, (n1 + rng:NextUnitVector() * (0.7 + 0.5 * ladung)).Unit, D * 0.505, D * 0.042, 0.95 * da)
			else
				b:aus()
			end
		end
	end

	-- Schweif: weissblaue Ader, zwei gekruemmte Lichtspuren, verzweigte Blitze
	local l = L * (1 + 0.6 * nachschuss)
	if sp > 0.02 and r.lod <= 3 then
		local n = math.floor(u * (if r.wenig then 6 else 22))
		self.ader:setz(function(x) return r:hinter(D * 0.4 + x * l, math.noise(x * 6, n * 0.37) * 9, D * 0.13 * math.abs(math.noise(x * 7.3, n * 0.71)) * 2.4 * stufe(x, 0, 0.2)) end, function(x) return D * (0.2 - 0.15 * x) end, function(x) return sp * 0.95 * (1 - x) ^ 0.8 end)
		for i, s in self.spuren do
			s:setz(function(x) return r:hinter(D * 0.34 + x * l, u * 3.4 + x * 4.6 + i * math.pi, D * (0.4 - 0.12 * x + 0.05 * math.sin(x * 9 + u * 6))) end, function(x) return D * (0.17 - 0.13 * x) end, function(x) return sp * 0.85 * stufe(x, 0, 0.12) * (1 - x) end)
		end
	else
		self.ader:aus()
		for _, s in self.spuren do s:aus() end
	end
	for _, b in self.aeste do
		if not mittel or sp < 0.05 then b:aus() continue end
		if self:takt(b, u, 0.03, 0.08) then
			local s1 = rng:NextNumber(0, 0.7)
			if rng:NextNumber() < 0.75 then
				local w = rng:NextNumber(0, pi2)
				b:zucken(r:hinter(D * 0.4 + s1 * l, w, D * 0.1), r:hinter(D * 0.4 + (s1 + rng:NextNumber(0.12, 0.3)) * l, w + rng:NextNumber(-0.8, 0.8), D * rng:NextNumber(0.3, 0.62)), D * 0.05 * (1.2 - s1), sp * (1 - s1), 0.2)
			else
				b:aus()
			end
		end
	end
	-- Geladene Blaeschen; ab und zu springt ein Blitz auf eines ueber, es blitzt auf und zerspringt
	self.zisch -= dt
	if self.zisch <= 0 and kr > 0.6 and nah then
		self.zisch = rng:NextNumber(1.4, 3)
		for _, p in self.perlen do if p.x and p.x > 0.15 and p.x < 0.4 and not p.weg then self.opfer, self.opferAb = p, u break end end
	end
	for _, p in self.perlen do
		if not mittel or sp < 0.02 then Z.an(p.o, 0) Z.an(p.l, 0) continue end
		local x, z = r.laeuft(r.gleit, p.v, p.p)
		if z ~= p.z then p.z, p.w, p.rad, p.g, p.weg = z, rng:NextNumber(0, pi2), rng:NextNumber(0.2, 0.5) * D, rng:NextNumber(0.05, 0.1) * D, nil end
		p.x = x
		local ort = r:hinter(D * 0.45 + x * l, p.w + u * 1.5, p.rad)
		local da2 = if p.weg then 0 else sp * 1.3 * stufe(x, 0, 0.1) * (1 - stufe(x, 0.8, 1))
		local blitzt = 0
		if self.opfer == p then
			local y = u - self.opferAb
			if y < 0.16 then
				blitzt = stufe(y, 0, 0.05)
				if self:takt(self.ziel, u, 0.03, 0.05) then self.ziel:zucken(-r.f * D * 0.4, ort, D * 0.07, 1, 0.15) else self.ziel:halten(-r.f * D * 0.4, ort) end
			else
				self.opfer, p.weg = nil, true
				self.ziel:aus()
				self.knallOrt, self.knallAb = p, u
				self.strahler.CFrame = CFrame.lookAt(ort, ort + r.f)
				self.funkenflug:Emit(math.ceil(12 * r.viel))
				r:tonSpielen("blitz", 0.35, 1.1)
			end
		end
		if self.knallOrt == p then
			local y = stufe(u - self.knallAb, 0, 0.22)
			zeig(p.l, ort, D * 0.8 * (0.5 + y), (1 - y) * (if r.wenig then 0.4 else 1), oben)
			if y >= 1 then self.knallOrt = nil end
		else
			zeig(p.l, ort, p.g * (3 + 3 * blitzt), da2 * (0.4 + 0.6 * blitzt), oben)
		end
		zeig(p.o, ort, p.g * (1 + 0.5 * blitzt), da2, oben)
	end
	if not self.opfer then self.ziel:aus() end
	self.strahler.CFrame = CFrame.lookAt(-r.f * D * 0.35, Vector3.zero)
	self.funkenflug.Rate = if mittel and sp > 0.05 then (40 + 90 * nachschuss) * sp * r.viel else 0
	self.funkenflug.Speed = NumberRange.new(r.schlupf * 0.5, r.schlupf * 1.1 + 4)
end

return M
