-- Bubble Safari: FlugKamera (ModuleScript). Die eine Kamera vom Energieaufbau bis zur Landung der eigenen Blase. Sie wird kurz vor dem Abschuss angelegt und uebernimmt Ort, Blick und Blickfeld genau so, wie sie gerade sind.
--   vorher: faehrt im Bogen schraeg hinter die Blase, kommt naeher, Blickfeld wird enger | Abschuss: bleibt einen Augenblick zurueck, wird dann mitgerissen, Blickfeld geht auf | Flug: folgt an einer weichen Feder, Abstand und Blickfeld nach Tempo.
-- Alles ist eine Rechnung aus der verstrichenen Zeit und dem jeweils aktuellen Ort der Blase, es gibt kein festes Tween-Ziel. Ruhige Kamera (Einstellung): kein Zoom, Wackeln, Schwanken, kaum Rueckstand.
local RS = script.Parent
local F = require(RS:WaitForChild("FlugDaten"))
local Buehne = require(RS:WaitForChild("Buehne"))
local function stufe(t, a, b) return math.clamp((t - a) / (b - a), 0, 1) end
local function weich(x) return x * x * (3 - 2 * x) end
local function weicher(x) return x * x * x * (x * (x * 6 - 15) + 10) end -- auch die Beschleunigung beginnt und endet bei 0
local HOCH = Vector3.yAxis
local K = {}
K.__index = K
K.blick = nil -- nur Testmenue: { hinter, hoch, seite } ueberschreibt den Standort im Flug

function K.neu(cam, art, pos, regler)
	local cf = cam.CFrame
	local weit = math.max(4, (pos - cf.Position):Dot(cf.LookVector))
	return setmetatable({ cam = cam, d = (F[art] or F.normal).kamera, art = art, r = regler, cf0 = cf, pos0 = pos, blick0 = cf.Position + cf.LookVector * weit - pos, roll0 = select(3, cf:ToOrientation()), fov0 = cam.FieldOfView, t = 0, ruhig = Buehne.kameraRuhig(), kick = 0, m = 0, roll = 0 }, K)
end

function K:start(pos, vorne) -- Standort als Winkel, Abstand, Hoehe um die Blase: so faehrt sie im Bogen statt mitten hindurch
	local ab = self.cf0.Position - self.pos0
	local rechts = vorne:Cross(HOCH)
	self.w0, self.rad0, self.h0 = math.atan2(ab:Dot(rechts), ab:Dot(vorne)), Vector3.new(ab.X, 0, ab.Z).Magnitude, ab.Y
	self.quer = pos
	local r = self.r
	self.a0 = if r then r.t - r.ab else 0
	self.bis = math.max(0.2, -0.05 - self.a0) -- Fahrt endet kurz vor dem Abschuss, dann steht sie fast still
end

-- vorne = waagerechte Flugrichtung, rest = Anteil der Flugzeit (nil: noch nicht losgeflogen)
function K:bild(pos, vorne, dt, rest)
	if not self.w0 then self:start(pos, vorne) end
	self.t += dt
	local t, d, r = self.t, self.d, self.r
	local a = if r then r.t - r.ab else t
	local rechts = vorne:Cross(HOCH)
	local D = if r then r.D else 7
	local wucht = if r then r.d.wucht else 0.5
	local ruhig = self.ruhig

	-- 1) Energieaufbau: Bogen schraeg hinter die Blase
	local g1 = weicher(stufe(t, 0, self.bis))
	local druck = if r and not ruhig then r.druck else 0
	local cw, crad, ch = math.rad(142), D * 1.15 + 6.5, D * 0.12 + 1.2
	local w = self.w0 + (cw - self.w0) * g1
	local rad = self.rad0 + (crad - self.rad0) * g1
	local h = self.h0 + (ch - self.h0) * g1
	rad *= 1 - 0.07 * druck

	-- 2) Flug: Standort nach Tempo, Charakter je Blase
	local hinter, hoch, seite, voraus, fov = d[1], d[2], d[3], d[4], d[5]
	if K.blick then hinter, hoch, seite = K.blick[1], K.blick[2], K.blick[3] voraus = 0 end
	self.m += ((if r then math.min(1, r.mass) else 0.6) - self.m) * (1 - math.exp(-dt * 2.2))
	local ende = 1 - weich(stufe(rest or 0, 0.85, 1))
	local roll, wack = 0, 0
	local flug = weich(stufe(a, 0.5, 1.6)) * ende
	if not K.blick then hinter *= 0.86 + 0.26 * self.m end
	if not ruhig then
		local art = self.art
		if art == "normal" then
			seite += flug * math.sin(t * 0.7)
			hoch += 0.6 * flug * math.sin(t * 0.9 + 1)
		elseif art == "tornado" then
			seite += 2.4 * flug * math.sin(t * 1.15)
			roll = 1.6 * flug * math.sin(t * 1.15 + 0.6)
		elseif art == "cosmic" then
			seite += 3.5 * flug * math.sin(t * 0.42)
			hoch += 1.8 * flug * math.sin(t * 0.33 + 0.8)
			roll = 1.8 * flug * math.sin(t * 0.3)
		elseif art == "divine" then
			hoch += 1.6 * flug * math.sin(t * 0.4)
		end
		seite += 2.4 * flug * math.noise(t * 0.22, 7) -- ab und zu etwas seitlich: Schweif und Tiefe sind besser zu sehen
		-- Energieimpulse druecken sie weich zurueck
		local e, l = if r then r.entladung else 0, if r then r.laden else 0
		self.kick += (e - self.kick) * (1 - math.exp(-dt * 9))
		hinter += (3.6 * self.kick - 1.6 * l) * flug
		fov += 7 * self.m * ende + (6 * self.kick - 2 * l) * flug
		roll += (r and r.neigen or 0) * flug
		wack = r and r.stossen or 0
	end
	local g2 = weicher(stufe(a, 0.04, 0.85))
	local fw = math.pi - math.atan2(seite, hinter)
	w += (fw - w) * g2
	rad += (math.sqrt(hinter * hinter + seite * seite) - rad) * g2
	h += (hoch - h) * g2
	local ab = (vorne * math.cos(w) + rechts * math.sin(w)) * rad + HOCH * h

	-- 3) Mitgerissen: anfangs bleibt sie im Raum stehen, holt dann weich auf
	if rest then
		self.los = self.los or pos
		local weg = pos - self.los
		local grenze = if ruhig then 7 else 15 + 9 * wucht
		local l = weg.Magnitude
		if l > 0.01 and a < 0.9 then ab -= weg.Unit * grenze * math.tanh(l / grenze) * (1 - weicher(stufe(a, 0.07, 0.8))) end
	else
		self.los = nil
	end
	-- seitlich und in der Hoehe folgt sie an einer weichen Feder
	local q = pos - vorne * pos:Dot(vorne)
	local qa = self.quer - vorne * self.quer:Dot(vorne)
	qa = qa:Lerp(q, 1 - math.exp(-dt * 8))
	self.quer = qa
	local nach = qa - q
	if nach.Magnitude > 3 then nach = nach.Unit * 3 end
	ab += nach * (if ruhig then 0.3 else 0.8) * g2
	-- neigt sich leicht in Richtungsaenderungen
	local vq = if self.qAlt and dt > 0 then (q - self.qAlt):Dot(rechts) / dt else 0
	self.qAlt = q
	self.roll += ((if ruhig then 0 else math.clamp(-vq * 0.09, -2.2, 2.2) * g2) - self.roll) * (1 - math.exp(-dt * 3))

	local blick = self.blick0 * (1 - g1) + (vorne * voraus - rechts * seite * 0.25 - HOCH * 1.5) * g2
	local cf = CFrame.lookAt(pos + ab, pos + blick) * CFrame.Angles(0, 0, self.roll0 * (1 - g1) + math.rad(roll + self.roll))
	if not ruhig then
		local luft = 0.1 * self.m * flug -- Luftturbulenz
		local s = wack * 0.8 + luft
		if s > 0.005 then cf *= CFrame.new(math.noise(t * 21, 1) * wack * 0.9 + math.noise(t * 2.6, 3) * luft * 2, math.noise(t * 21, 7) * wack * 0.9 + math.noise(t * 2.3, 9) * luft * 2, 0) * CFrame.Angles(0, 0, math.noise(t * 17, 4) * wack * 0.03) end
	end
	-- Grosser Knall (r.halt Sekunden): Kamera bleibt erst am Ort des Abschusses stehen, dann jagt sie der Blase nach
	if rest and r and r.halt and not ruhig then
		local m = weicher(stufe(a, r.halt, r.halt + 0.7))
		if m < 1 then
			self.steht = self.steht or cf
			local z = wack * 0.8
			local steht = self.steht * CFrame.new(math.noise(t * 21, 1) * z, math.noise(t * 21, 7) * z, 0) * CFrame.Angles(0, 0, math.noise(t * 17, 4) * z * 0.05)
			cf = steht:Lerp(cf, m) + HOCH * (3 * math.sin(math.pi * math.sqrt(m))) -- im Bogen ueber die Figur hinweg
		end
	end
	self.cam.CFrame = cf
	-- Blickfeld: vorher enger, beim Abschuss auf, dann ruhig
	local basis = d[5]
	local bf
	if ruhig then bf = self.fov0 + (basis - self.fov0) * g1
	else
		bf = self.fov0 + (basis - 5 - 4 * wucht - self.fov0) * g1
		bf += (fov - bf) * weich(stufe(a, 0, 0.3))
		if a > 0 then bf += (6 + 3 * wucht) * math.exp(-((a - 0.36) / 0.2) ^ 2) * stufe(a, 0, 0.1) end
	end
	self.cam.FieldOfView = math.clamp(bf, 40, 95)
end

return K
