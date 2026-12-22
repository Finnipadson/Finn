-- Bubble Safari: FlugNormal (ModuleScript). Flug der normalen Blase, "Floating Dream": leicht, weich, ein Hauch Regenbogen. Teile und Werkzeuge: FlugTeile/FlugRegler.
local RS = script.Parent
local Z = require(RS:WaitForChild("FlugTeile"))
local H = Z.H
local stufe, weich = H.stufe, H.weich
local rgb, WEISS, zeig = Z.rgb, Z.WEISS, Z.zeig
local rng = Random.new()
local pi2 = math.pi * 2
local M = {}
M.__index = M

function M.neu(r)
	local n = r.nabe
	local s = setmetatable({ r = r, welle = 1.2, bis = 1.8 }, M)
	s.farbe = r.blase.Color
	s.baender = {}
	for i = 1, 2 do s.baender[i] = Z.band(n, 7, "band", { LightEmission = 0.7, Brightness = 2.4, ZOffset = -0.4 }) end
	s.perlen = {}
	for i = 1, math.ceil(12 * r.viel) do
		s.perlen[i] = { o = Z.bild(n, "mini" .. (i % 3 + 1), { LightEmission = 0.3 }), p = i / math.ceil(12 * r.viel), v = rng:NextNumber(0.35, 0.6), z = -1 }
	end
	s.striche = {}
	for i = 1, math.ceil(5 * r.viel) do s.striche[i] = { o = Z.bild(n, "strich", { LightEmission = 0.8, Brightness = 2 }), p = rng:NextNumber(), v = rng:NextNumber(0.8, 1.2), z = -1 } end
	s.punkte = {}
	for i = 1, 6 do s.punkte[i] = { o = Z.bild(n, "glanz", { LightEmission = 1, ZOffset = 0.4, Color = Z.farbe(if r.gold then rgb(255, 220, 130) else WEISS) }), w = i * pi2 / 6 + rng:NextNumber(-0.4, 0.4), v = rng:NextNumber(0.5, 1.1) * (if i % 2 == 0 then 1 else -1) } end
	s.sterne = {}
	for i = 1, 2 do s.sterne[i] = { o = Z.bild(n, "stern", { LightEmission = 1, Brightness = 2.2, ZOffset = 0.5 }), ab = -9, dauer = 0.5, n = Vector3.yAxis } end
	-- Glitzertropfen: fliegen fest an der Blase, bleiben mit begrenztem Tempo zurueck
	s.strahler = Instance.new("Attachment")
	s.strahler.Parent = n
	s.glitzer = Z.funken(s.strahler, "glanz", { LockedToPart = true, EmissionDirection = Enum.NormalId.Back, SpreadAngle = Vector2.new(16, 16), Lifetime = NumberRange.new(0.45, 0.9), LightEmission = 0.9,
		Color = if r.gold then Z.farbe(rgb(255, 240, 190), rgb(255, 195, 80)) else ColorSequence.new({ ColorSequenceKeypoint.new(0, WEISS), ColorSequenceKeypoint.new(0.5, rgb(170, 230, 255)), ColorSequenceKeypoint.new(1, rgb(255, 180, 235)) }),
		Size = Z.zahlen({ 0, 0 }, { 0.15, 0.26 }, { 1, 0 }), Transparency = Z.zahlen({ 0, 0.25 }, { 1, 0.9 }) })
	return s
end

function M:bild(dt)
	local r = self.r
	local u, D, L, sp = r.u, r.D, r.L, r.spur
	local cam = workspace.CurrentCamera.CFrame
	local oben = cam.UpVector
	local nah, mittel = r.lod == 1, r.lod <= 2
	r.leuchten = 0.35

	-- Sanfter Luftstoss: Blase zieht sich kurz zusammen, streckt sich, ein zarter Regenbogenring bleibt zurueck
	if r.kraft > 0.6 and r.t - r.ab > 1 then self.bis -= dt end
	r.laden = if r.gelandet then 0 elseif self.bis < 0.32 then 0.55 * weich(1 - math.max(0, self.bis) / 0.32) else r.laden * math.exp(-dt * 12)
	if self.bis <= 0 then
		self.bis = rng:NextNumber(1.9, 3.2)
		r:stoss(0.09)
		r:welle(0.05)
		r:entladen(0.3)
		r:ring("regenring", WEISS, D * 0.5, D * 1.35, 0.8, 0.55, D * 0.3, 0.5, 1.2)
		r:tonSpielen("blub", 0.22, 1.1)
		if mittel then self.glitzer:Emit(math.ceil(12 * r.viel)) end
	end
	-- In unregelmaessigen Abstaenden laeuft eine kleine Welle ueber die Haut
	self.welle -= dt
	if self.welle <= 0 and r.kraft > 0.5 then
		self.welle = rng:NextNumber(1.1, 2.8)
		r:welle(rng:NextNumber(0.028, 0.045))
	end
	-- Zwei hauchduenne Regenbogenbaender, vom Luftstrom bewegt
	for i, b in self.baender do
		if r.lod > 3 or sp < 0.02 then b:aus() continue end
		local s = if i == 1 then 1 else -1
		b:setz(function(x)
			local a = x * 2.4 + u * 1.3 * s + i * 2.2
			return r:hinter(D * 0.32 + x * L, a, D * (0.2 + 0.16 * x) * (1 + 0.4 * math.noise(u * 0.7 + x, i)))
		end, function(x) return D * (0.38 - 0.24 * x) end, function(x) return sp * 0.8 * math.sin(math.pi * math.min(1, x * 3.2 + 0.05) * 0.5) * (1 - x) ^ 1.2 end,
			if nah then function(x) return Color3.fromHSV((u * 0.12 + x * 0.5 + i * 0.3) % 1, 0.4, 1):Lerp(self.farbe, 0.25) end else nil)
	end
	-- Kleine Blasen loesen sich, steigen ein wenig und zerplatzen
	for i, p in self.perlen do
		if not mittel or sp < 0.02 then Z.an(p.o, 0) continue end
		local x, z = r.laeuft(r.gleit, p.v, p.p)
		if z ~= p.z then
			if p.z >= 0 and rng:NextNumber() < 0.2 and nah then r:tonSpielen("pop", 0.16, rng:NextNumber(0.9, 1.5)) end
			p.z, p.w, p.rad, p.g = z, rng:NextNumber(0, pi2), rng:NextNumber(0.12, 0.42) * D, rng:NextNumber(0.035, 0.085) * D
		end
		local pop = stufe(x, 0.93, 1)
		zeig(p.o, r:hinter(D * 0.42 + x * L, p.w + math.sin(u * 1.5 + i) * 0.4, p.rad) + Vector3.yAxis * D * 0.22 * x * x, p.g * (0.4 + 0.6 * stufe(x, 0, 0.15)) * (1 + 0.8 * pop), sp * 1.3 * stufe(x, 0, 0.08) * (1 - pop) * 0.9, oben)
	end
	for _, p in self.striche do
		if not mittel or sp < 0.02 then Z.an(p.o, 0) continue end
		local x, z = r.laeuft(r.gleit, p.v, p.p)
		if z ~= p.z then
			p.z, p.w, p.rad, p.l, p.an = z, rng:NextNumber(0, pi2), rng:NextNumber(0.3, 0.52) * D, rng:NextNumber(0.25, 0.5) * D, rng:NextNumber() < 0.7
			Z.farbig(p.o, Color3.fromHSV(rng:NextNumber(), 0.35, 1))
		end
		zeig(p.o, r:hinter(D * 0.3 + x * L * 0.8, p.w, p.rad), p.l * (0.4 + 0.6 * r.mass), if p.an then sp * 0.7 * math.sin(math.pi * x) else 0, r.f, 0.16)
	end
	-- Lichtpunkte wandern am Rand entlang
	for _, p in self.punkte do
		if not nah then Z.an(p.o, 0) continue end
		local w = p.w + u * p.v
		local q = cam.RightVector * math.cos(w) + oben * math.sin(w)
		zeig(p.o, q * D * 0.485 * H.dehnen(r.dehn, q) - cam.LookVector * D * 0.1, D * 0.13, r.kraft * (0.35 + 0.35 * math.sin(u * 3 + p.w * 5)), oben)
	end
	for _, st in self.sterne do
		local x = (u - st.ab) / st.dauer
		if x > 1 and mittel and r.kraft > 0.5 and rng:NextNumber() < dt * 0.9 then
			local q = rng:NextUnitVector()
			if q:Dot(cam.LookVector) > 0 then q = -q end
			st.ab, st.dauer, st.n, st.g = u, rng:NextNumber(0.35, 0.6), q, rng:NextNumber(0.25, 0.42)
			x = 0
		end
		zeig(st.o, st.n * D * 0.47, D * (st.g or 0.3), if x < 1 then math.sin(math.pi * x) * r.kraft else 0, oben)
	end
	self.strahler.CFrame = CFrame.lookAt(-r.f * D * 0.4, Vector3.zero)
	self.glitzer.Rate = if mittel and sp > 0.05 then (if r.gold then 60 else 34) * sp * r.viel else 0
	self.glitzer.Speed = NumberRange.new(r.schlupf * 0.5, r.schlupf * 0.9)
end

return M
