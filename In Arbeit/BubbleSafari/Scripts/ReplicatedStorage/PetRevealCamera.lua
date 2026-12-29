-- Bubble Safari: PetRevealCamera (ModuleScript). Kamera der Tierenthuellung. Uebernimmt Ort, Blick und Tempo der Flugkamera und zieht mit gedaempften Federn weiter; es gibt keinen Schnitt.
-- Ziele stehen als Kurven ueber der gemeinsamen Uhr. Der Abstand richtet sich nach der wirklichen Ausdehnung des Tiers (mit Fluegeln, Hoernern, Schwanz) und nach dem Seitenverhaeltnis des Bildschirms.
local RS = script.Parent
local Buehne = require(RS:WaitForChild("Buehne"))
local kurve, fenster = Buehne.kurve, Buehne.fenster
local rad, sin, cos, tan = math.rad, math.sin, math.cos, math.tan
local M = {}
M.__index = M

-- kritisch gedaempfte Feder (Zahl oder Vector3), unabhaengig von der Bildrate
local function feder(x, v, ziel, w, dt)
	local f = math.exp(-w * dt)
	local d = x - ziel
	local t = (v + d * w) * dt
	return ziel + (d + t) * f, (v - t * w) * f
end

function M.neu(c, cam, tempo)
	local cf = cam.CFrame
	local s = setmetatable({ c = c, cam = cam, p = cf.Position, fov = cam.FieldOfView, fv = 0, beben = 0, bebT = 0, kick = 0, kickV = 0, blickV = Vector3.zero, ruhig = c.ruhig }, M)
	s.pv = if tempo and tempo.Magnitude > 60 then tempo.Unit * 60 else tempo or Vector3.zero
	local weit = math.max(4, (c.boden - cf.Position).Magnitude)
	s.blick = cf.Position + cf.LookVector * weit
	s.w = 3.2
	return s
end
function M:stoss(x) if not self.ruhig then self.beben = math.max(self.beben, x) end end -- Erschuetterung
function M:zuck(x) if not self.ruhig then self.kickV += x end end -- kurzer Ruck am Blickfeld

-- Abstand, bei dem ein Koerper der Ausdehnung b/h/l ins Bild passt (anteil = so viel vom Bild)
function M:abstand(h, b, l, az, anteil, fov)
	local v = self.cam.ViewportSize
	local asp = v.X / math.max(1, v.Y)
	local t = tan(rad(fov / 2))
	local quer = math.abs(cos(az)) * b + math.abs(sin(az)) * l
	local tief = math.abs(cos(az)) * l + math.abs(sin(az)) * b
	return math.max(h / 2 / (t * anteil), quer / 2 / (t * asp * math.min(0.88, anteil * 1.15))) + tief * 0.3
end

-- harter Schnitt an einen anderen Ort (Szene wechselt in ihre eigene Welt und zurueck)
function M:schnitt(versatz, sz)
	local nr = sz and sz.schnitt or 0 -- Schnitt innerhalb eines Ortes: die Szene zaehlt hoch
	if versatz == (self.versatz or Vector3.zero) and (not sz or nr == (self.schnittNr or 0)) then return end
	self.versatz, self.schnittNr = versatz, nr
	if not sz then return end
	self.p, self.pv, self.blickV = sz.camera.Position, Vector3.zero, Vector3.zero
	self.blick = self.p + sz.camera.LookVector * sz.weite
	self.fov, self.fv = sz.fov, 0
end

function M:bild(dt, tau)
	local c = self.c
	local aus, land = c.aus, c.land
	local x = tau / aus
	local tief = c.kp.tief
	local FOV = if self.ruhig then 60 else 60 + kurve({ { 0, 6 }, { aus * 0.5, 0 }, { aus - 0.15, -5 }, { aus + math.min(0.12, c.luft * 0.5), 6 }, { land, 2 }, { land + 1.2, 0 } }, tau)
	-- 1) Blase im Blick
	local D = c.D
	local bogen = if c.rang >= 4 and not self.ruhig then 1 else 0.45
	local az1 = kurve({ { 0, 0.05 }, { 0.5, 0.3 * bogen }, { 1, -0.24 * bogen } }, x)
	local naehe = kurve({ { 0, 1.7 }, { 0.45, 1.36 }, { 0.9, if c.rang >= 3 then 1.04 else 1.16 }, { 1, 1.28 } }, x)
	if c.rang == 6 then naehe = kurve({ { 0, 1.7 }, { 0.8, 1.6 }, { 1.45, 1.45 }, { 2.35, 0.8 }, { 2.75, 1.5 }, { 3.35, 2.2 }, { 4.1, 2.7 }, { 4.7, 2.5 } }, tau) end
	if self.ruhig then naehe = if c.rang == 6 then 2.5 else 1.4 end
	local grund = if c.rang == 6 then math.max(D, c.riese * 0.72) * math.min(1, tau / 3) + D * (1 - math.min(1, tau / 3)) else D
	local v1 = self:abstand(grund, grund, grund, az1, 0.86, FOV) * naehe
	local hoch1 = kurve({ { 0, 0.3 }, { 0.6, 0.16 }, { 1, 0.1 } }, x)
	local z1 = c.mitte + Vector3.yAxis * (if c.rang == 6 then fenster(tau, 2.7, 3.4, 9, 10) * math.max(0, c.riese / 2 - c.mitte.Y + c.boden.Y) else 0)
	-- 2) Tier im Blick
	local tl = tau - land
	local h, b, l = c.hoehe, c.breit, c.lang
	local az2 = if self.ruhig then 0.28 else kurve({ { aus, -0.2 * bogen }, { land, 0.34 }, { land + 1.1, 0.5 }, { land + 2.6, 0.3 }, { land + 5, 0.36 } }, tau) + 0.05 * sin(math.max(0, tl - 5) * 0.25)
	local gestreckt = math.clamp(l / h - 1.6, 0, 1) -- lange Tiere (Schlange, Krokodil) mehr von der Seite und mit Platz zum Drehen
	az2 += 0.4 * gestreckt * (if self.ruhig then 0.5 else 1)
	local krone = if c.krone then Buehne.kurve({ { land, 0 }, { land + 0.8, 1 } }, tau) else 0 -- Platz fuer die MAX-Krone ueber dem Kopf
	local voll = self:abstand(h * (1 + 0.3 * krone), b, l, az2, 0.6 / c.kp.nah, FOV) + l * 0.25 * gestreckt
	local gross = c.kp.schwer > 0.5
	local gesicht = if self.ruhig then 0 else fenster(tl, 0.8, 1.5, 1.75, 2.6) -- kurz auf das Gesicht, danach wieder das ganze Tier
	local v2 = voll * (1 + (0.3 + 0.4 * math.clamp((c.spitze or 0) / h - 0.6, 0, 1.3)) * fenster(tau, aus - 0.35, aus + 0.05, land + 0.1, land + 0.9) - 0.15 * gesicht)
	local fuss = c.fuss or c.boden
	local ziel2 = fuss + Vector3.yAxis * (h * (0.32 + 0.08 * krone) + (c.hub or 0) + (c.luftY or 0) * (0.98 - 0.18 * c.kp.schwer))
	if gross and not self.ruhig then ziel2 -= Vector3.yAxis * h * 0.16 * (1 - Buehne.kurve({ { aus, 0 }, { land, 0.15 }, { land + 1.3, 1 } }, tau)) end -- der Blick wandert von unten nach oben zum Kopf
	if c.fig.kopf then ziel2 = ziel2:Lerp(c.fig.kopf - Vector3.yAxis * h * 0.12, gesicht * 0.55) end
	local hoch2 = 0.2 * tief - (if gross then 0.1 * (1 - math.clamp(tl / 1.5, 0, 1)) else 0)
	-- Uebergang Blase -> Tier waehrend des Sprungs
	local m = Buehne.kurve({ { aus - 0.3 - 0.6 * c.kp.schwer, 0 }, { aus + math.min(0.45, c.luft * 0.45), 1 } }, tau) -- bei grossen Tieren weicht die Kamera schon vorher zurueck
	local az, weit, hoch, ziel = az1 + (az2 - az1) * m, v1 + (v2 - v1) * m, hoch1 + (hoch2 - hoch1) * m, z1:Lerp(ziel2, m)
	local sz = c.szeneBild -- eigener Anfang: die Szene fuehrt die Kamera bis zum Ausbruch, die Federn machen daraus eine Fahrt ohne Schnitt
	local r = CFrame.fromMatrix(Vector3.zero, c.quer, Vector3.yAxis, c.quer:Cross(Vector3.yAxis))
	local dir = (c.vor * cos(az) + c.quer * sin(az)) * cos(hoch) + Vector3.yAxis * sin(hoch)
	local ort = ziel + dir * weit
	ort = Vector3.new(math.clamp(ort.X, -42, 42), math.max(ort.Y, c.boden.Y + 0.9), ort.Z)
	if sz then
		ort, FOV = sz.camera.Position, sz.fov
		ziel = ort + sz.camera.LookVector * sz.weite
		weit = (ziel - ort).Magnitude
		self.beben = math.max(self.beben, sz.shake / (weit * 0.012))
	end
	local w = 3 + 2.6 * math.clamp(tau / 0.7, 0, 1) + 2.4 * fenster(tau, aus - 0.1, aus + 0.1, land, land + 0.8)
	w += 5 * (1 - c.kp.schwer) * fenster(tau, aus - 0.3, aus, land, land + 0.6) -- kleine Tiere sind flink: die Kamera muss es auch sein
	if sz and sz.fest then w = sz.fest end
	self.p, self.pv = feder(self.p, self.pv, ort, w, dt)
	self.blick, self.blickV = feder(self.blick, self.blickV, ziel, w * 1.25, dt)
	self.fov, self.fv = feder(self.fov, self.fv, FOV, 6, dt)
	-- Zusaetze: Beben und Ruck
	self.bebT += dt
	self.beben *= math.exp(-dt * 6.5)
	self.kickV += (-self.kick * 260 - self.kickV * 20) * dt
	self.kick += self.kickV * dt
	local n, z = self.bebT * 15, self.beben * weit * 0.012
	local p = self.p
	if p.Y < c.boden.Y + 0.7 then p = Vector3.new(p.X, c.boden.Y + 0.7, p.Z) end
	self.cam.CFrame = CFrame.lookAt(p, self.blick) * CFrame.new(math.noise(n, 1) * z, math.noise(n, 7) * z, 0) * CFrame.Angles(0, 0, math.noise(n, 13) * self.beben * 0.012)
	self.cam.FieldOfView = math.clamp(self.fov + self.kick, 35, 95)
	self.weit = weit
end
return M
