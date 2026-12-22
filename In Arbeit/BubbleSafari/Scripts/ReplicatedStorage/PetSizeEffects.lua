-- Bubble Safari: PetSizeEffects (ModuleScript). Alles, was vom Koerpergewicht abhaengt: Beulen in der Blase, erster Fehlversuch kleiner Tiere, Aufsetzen mit Staub und Wellen, schwere Schritte, huepfende Steinchen.
local RS = script.Parent
local Z = require(RS:WaitForChild("FlugTeile"))
local Buehne = require(RS:WaitForChild("Buehne"))
local H = Z.H
local stufe, weich, teil, fenster = H.stufe, H.weich, H.teil, Buehne.fenster
local V, sin, cos, pi, exp = Vector3.new, math.sin, math.cos, math.pi, math.exp
local rng = Random.new()
local G = {}
G.__index = G

function G.neu(c)
	local s = setmetatable({ c = c, beulen = {}, staub = {}, steine = {} }, G)
	local kp, aus = c.kp, c.aus
	local function beule(x, dir, stark, dauer) table.insert(s.beulen, { t = x, d = dir.Unit, k = stark * kp.beule, l = dauer }) end
	local seite = if rng:NextNumber() < 0.5 then -1 else 1
	local q, v, o = c.quer * seite, c.vor, Vector3.yAxis
	if c.rang == 6 then -- beginnt wie eine ganz gewoehnliche Blase
		beule(0.42, q + o * 0.3, 0.13, 0.34)
	else
		beule(aus * 0.2, q + o * 0.35, 0.11, 0.34)
		beule(aus * 0.42, -q * 0.9 - o * 0.1 + v * 0.3, 0.14, 0.34)
		if aus > 1.4 then beule(aus * 0.6, q * 0.5 + o, 0.15, 0.36) end
		if aus > 2 then beule(aus * 0.74, -q + o * 0.4, 0.17, 0.36) end
		if c.klein then beule(aus * 0.66, v + o * 0.25, 0.34, 0.3) end -- erster Versuch: prallt ab
		s.letzte = { t = aus - 0.3 - c.st.still * 0.4, d = (v + o * 0.12).Unit }
	end
	if kp.schwer > 0.3 then
		s.e = Z.funken(teil(c.ordner, { Name = "Staub", CFrame = CFrame.new(c.boden) }), "nebel", { LightEmission = 0.05, LightInfluence = 0.6, Color = Z.farbe(Z.rgb(225, 215, 200)), Speed = NumberRange.new(5, 13), SpreadAngle = Vector2.new(180, 8), Drag = 2.4, Acceleration = V(0, 1.2, 0), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-40, 40), Lifetime = NumberRange.new(0.7, 1.5), Size = Z.zahlen({ 0, 1 + 1.6 * kp.schwer }, { 1, 3.4 + 4 * kp.schwer }), Transparency = Z.zahlen({ 0, 0.55 }, { 0.4, 0.72 }, { 1, 1 }) })
		for i = 1, math.floor(12 * c.viel * kp.schwer) do
			local w = rng:NextNumber(0, 6.28)
			local g = rng:NextNumber(0.25, 0.7) * (0.6 + kp.schwer)
			s.steine[i] = { p = teil(c.ordner, { Name = "Steinchen", Size = V(g, g * 0.8, g), Color = Z.rgb(130, 122, 116):Lerp(Z.rgb(175, 165, 150), rng:NextNumber()), Material = Enum.Material.SmoothPlastic, Transparency = 1 }), w = w, r = rng:NextNumber(0.5, 1.15), y = 0, v = 0, dreh = rng:NextUnitVector(), a = 0 }
		end
	end
	return s
end

-- Verformung der Blase und Verschiebung des Tiers darin (in Durchmessern)
function G:druck(tau)
	local c = self.c
	local dir, staerke, wabern = c.vor, 0, 0
	for _, b in self.beulen do
		local a = tau - b.t
		if a > -0.02 and a < b.l + 0.9 then
			local rein = if a < b.l then sin(pi * math.clamp(a / b.l, 0, 1)) ^ 0.8 else 0
			local nach = if a > b.l * 0.5 then exp(-(a - b.l * 0.5) * 5.5) * sin((a - b.l * 0.5) * 24) * 0.35 else 0
			local k = b.k * (rein - nach * (if a > b.l then 1 else 0))
			if math.abs(k) > math.abs(staerke) then dir, staerke = b.d, k end
			wabern += b.k * 0.35 * (if a > 0 then exp(-a * 4) else 0)
		end
	end
	local z = self.letzte
	if z then -- letzter Druck: dehnen, zusammenziehen, Stille
		local a = tau - z.t
		local st = c.st.still * 0.9
		if a > 0 then
			local zug = weich(stufe(a, 0, c.aus - z.t - st)) * (1 - weich(stufe(tau, c.aus - st - 0.02, c.aus - st * 0.35)))
			local k = 0.36 * (0.75 + 0.25 * c.kp.beule) * zug
			if k > staerke then dir, staerke = z.d, k end
			wabern *= 1 - weich(stufe(tau, c.aus - st, c.aus))
			self.zusammen = 0.1 * weich(stufe(tau, c.aus - st - 0.03, c.aus - 0.02))
			self.fein = zug * 0.03
		end
	end
	return dir, staerke, wabern
end

local function steinWurf(self, k)
	for _, s in self.steine do s.v = math.max(s.v, rng:NextNumber(4, 11) * k) s.a = 1 end
end
function G:schritt(ort, breit) -- ein schwerer Fuss
	local c = self.c
	c.fx:bodenwelle(ort, breit * 1.5, 0.55, nil, 0.6)
	c.kam:stoss(0.55 * c.kp.wucht)
	c.ton:spiel("schritt", 0.55 + 0.35 * c.kp.schwer, 1.1 - 0.4 * c.kp.schwer)
	if self.e then self.e:Emit(math.ceil(5 * c.viel)) end
	steinWurf(self, 0.55)
end
function G:landen(ort, breit)
	local c = self.c
	local kp = c.kp
	self.mitte = ort
	c.fx:bodenwelle(ort, breit * (1.1 + 0.9 * kp.wucht), 0.3 + 0.4 * kp.wucht, nil, 0.5 + 0.35 * kp.schwer)
	if kp.schwer > 0.5 then task.delay(0.12, function() if c.fx.n.Parent then c.fx:bodenwelle(ort, breit * 2.6, 0.5, nil, 0.9) end end) end
	c.kam:stoss(1.1 * kp.wucht * (0.7 + 0.3 * c.st.wucht))
	if kp.schwer > 0.3 then
		c.ton:spiel("lande_gross", 0.45 + 0.45 * kp.schwer, 1.2 - 0.42 * kp.schwer)
		self.e.Parent.CFrame = CFrame.new(ort + V(0, 0.8, 0))
		self.e:Emit(math.ceil((10 + 16 * kp.schwer) * c.viel))
		steinWurf(self, 0.7 + 0.5 * kp.schwer)
	else c.ton:spiel("lande_klein", 0.6, if c.klein then 1.35 else 1) end
end
function G:bild(dt, tau)
	local c = self.c
	if #self.steine == 0 then return end
	local rr = math.max(c.breit, c.lang * 0.7) * 0.75 + 2
	local fuss = c.fuss or c.boden
	for _, s in self.steine do
		if s.a <= 0 then continue end
		s.v -= 38 * dt
		s.y += s.v * dt
		if s.y <= 0 then
			s.y = 0
			s.v = if s.v < -5 then -s.v * 0.32 else 0
			if s.v == 0 then s.a = math.max(0, s.a - dt * 0.9) end
		end
		s.p.Transparency = 1 - math.min(1, s.a * 3)
		s.p.CFrame = CFrame.new(V(math.clamp(fuss.X + cos(s.w) * rr * s.r, -48, 48), c.boden.Y + s.p.Size.Y / 2 + s.y, fuss.Z + sin(s.w) * rr * s.r)) * CFrame.fromAxisAngle(s.dreh, s.y * 1.3)
	end
end
return G
