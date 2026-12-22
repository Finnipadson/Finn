-- Bubble Safari: Trainingsgeraet (ModuleScript). Baut ein Geraet der Stufe 1..10 aus TrainingsModelle + TrainingsDaten und bewegt es (nur im Client).
-- Pusten ins Horn -> die Blase hebt die Gewichte. Hoehe, Anzeige und Uhr = Erfahrung bis zur naechsten Stufe; Stufe auf = Glocke laeutet.
local RS = game:GetService("ReplicatedStorage")
local DATEN = require(script.Parent:WaitForChild("TrainingsDaten"))
local VORLAGEN = RS:WaitForChild("TrainingsModelle")
local G = {}
G.__index = G
G.TAKT = 0.8 -- s je Pusten (= Daten.WDH_ZEIT)
G.TON = "rbxassetid://75523653079876"
local FELDER = { Color3.fromHex("8A3FE8"), Color3.fromHex("2F6BFF"), Color3.fromHex("22C9E8"), Color3.fromHex("35D94A"), Color3.fromHex("FFE01F"), Color3.fromHex("FF9A1F"), Color3.fromHex("FF4FC0") }
local TOENE = { pusten = 0, glocke = 1, feld = 2, aufwerten = 3 }
local rad, sin, cos, clamp, max, min = math.rad, math.sin, math.cos, math.clamp, math.max, math.min
local function weich(x) x = clamp(x, 0, 1) return x * x * (3 - 2 * x) end

local function teil(name, form, gr, farbe, durch, eltern)
	local p = Instance.new("Part")
	p.Name, p.Shape, p.Size, p.Color, p.Transparency = name, form, gr, farbe, durch
	p.Material = Enum.Material.SmoothPlastic
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Parent = eltern
	return p
end
local function emitter(eltern, werte)
	local e = Instance.new("ParticleEmitter")
	e.Enabled = false
	for k, v in werte do e[k] = v end
	e.Parent = eltern
	return e
end

-- cf = Mitte der Trittplatte am Boden, -Z zeigt nach vorne (vom Geraet weg)
function G.neu(stufe, cf, eltern)
	local d = DATEN[stufe]
	local m = VORLAGEN["Stufe" .. stufe]:Clone()
	m.Name = "Geraet"
	local self = setmetatable({ stufe = stufe, d = d, cf = cf, m = m, t = 0, wert = 0, letztesFeld = 0, schwung = 0, schwungV = 0, gluehen = {}, rnd = math.random() * 6 }, G)
	self.teile = {}
	for name, v in d.teile do
		local p = m:FindFirstChild(name)
		if p then
			p.CFrame = cf * CFrame.new(v.pos)
			local piv = cf * CFrame.new(v.piv)
			self.teile[name] = { p = p, piv = piv, off = piv:ToObjectSpace(p.CFrame), gr = p.Size }
			if p.Material == Enum.Material.Neon then table.insert(self.gluehen, { p = p, farbe = p.Color }) end
		end
	end
	-- glatte Teile: Glas, Seifenblase, Anzeige-Felder
	local g = d.glas
	local glas = teil("Glas", Enum.PartType.Cylinder, Vector3.new(g.l, g.r * 2, g.r * 2), Color3.fromHex("CFEBFF"), 0.78, m)
	glas.CFrame = cf * CFrame.new(g.pos) * CFrame.Angles(0, 0, rad(90))
	glas.Reflectance = 0.08
	self.blase = teil("Blase", Enum.PartType.Ball, Vector3.one, Color3.fromHex("C9A0FF"), 0.25, m)
	self.blase.Reflectance = 0.12
	self.glanz = teil("Glanz", Enum.PartType.Ball, Vector3.one, Color3.new(1, 1, 1), 0.15, m)
	self.glanz.Material = Enum.Material.Neon
	self.felder = {}
	for i, p in d.felder or {} do
		local f = teil("Feld", Enum.PartType.Block, d.feldGr, FELDER[i], 0, m)
		f.CFrame = cf * CFrame.new(p)
		self.felder[i] = f
	end
	self.weg = max(0.2, g.l - d.gewichtOben - 1.24 * g.r - 0.15) -- so weit koennen die Gewichte steigen
	-- unsichtbare Kollision (Figuren simuliert jeder Client selbst)
	local hinten = d.platteHinten or (d.plattenGr.Y / 2 - 0.3)
	for _, k in { { Vector3.new(d.plattenGr.X, 0.6, d.plattenGr.Y), CFrame.new(0, 0.35, 0) * CFrame.Angles(rad(-4), 0, 0) }, { Vector3.new(d.teile.Koerper.gr.X - 0.6, 1.3, d.tiefe), CFrame.new(0, 0.65, hinten + d.tiefe / 2) },
		{ Vector3.new(7.6, d.hoehe - 1, 2.6), CFrame.new(0, d.hoehe / 2, hinten + d.tiefe / 2 + 0.5) }, { Vector3.new(1.2, 5.4, 1.2), CFrame.new(5.05, 2.7, 0) } } do
		local p = teil("Kollision", Enum.PartType.Block, k[1], Color3.new(1, 1, 1), 1, m)
		p.CFrame, p.CanCollide = cf * k[2], true
	end
	-- Teilchen: Luft ins Horn, Dampf aus den Kaminen, Funken an der Glocke
	local anker = teil("Anker", Enum.PartType.Block, Vector3.one * 0.2, Color3.new(1, 1, 1), 1, m)
	anker.CFrame = cf
	local function punkt(pos, richtung)
		local a = Instance.new("Attachment")
		a.CFrame = if richtung then CFrame.lookAt(pos, pos + richtung) else CFrame.new(pos)
		a.Parent = anker
		return a
	end
	local mund = Vector3.new(0.95, 4.7, -0.2)
	self.luft = emitter(punkt(mund, (d.horn - mund).Unit), { Texture = "rbxasset://textures/particles/smoke_main.dds", EmissionDirection = Enum.NormalId.Front, Speed = NumberRange.new(7, 9), Lifetime = NumberRange.new(0.24, 0.3), SpreadAngle = Vector2.new(9, 9),
		Rate = 0, Size = NumberSequence.new(0.25, 0.9), Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 1) }), Color = ColorSequence.new(Color3.fromRGB(225, 245, 255)), LightInfluence = 0.3 })
	self.dampf = {}
	for _, p in d.kamine or {} do
		table.insert(self.dampf, emitter(punkt(p, Vector3.yAxis), { Texture = "rbxasset://textures/particles/smoke_main.dds", EmissionDirection = Enum.NormalId.Front, Speed = NumberRange.new(3, 4.5), Lifetime = NumberRange.new(0.9, 1.3), SpreadAngle = Vector2.new(12, 12), Drag = 1.5,
			Size = NumberSequence.new(0.5, 1.9), Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.45), NumberSequenceKeypoint.new(1, 1) }), Color = ColorSequence.new(Color3.fromRGB(245, 248, 255)), RotSpeed = NumberRange.new(-40, 40), Rotation = NumberRange.new(0, 360) }))
	end
	self.glockePos = d.teile.Glocke.pos
	self.funken = emitter(punkt(self.glockePos), { Texture = "rbxasset://textures/particles/sparkles_main.dds", Speed = NumberRange.new(8, 14), Lifetime = NumberRange.new(0.5, 0.9), SpreadAngle = Vector2.new(180, 180), Drag = 3, LightEmission = 0.7,
		Size = NumberSequence.new(0.9, 0), Color = ColorSequence.new(Color3.fromRGB(255, 225, 110)) })
	self.ring = teil("Welle", Enum.PartType.Cylinder, Vector3.new(0.1, 1, 1), Color3.fromHex("FFE58A"), 1, m)
	self.ring.Material = Enum.Material.Neon
	-- Ton
	self.toene = {}
	for name, platz in TOENE do
		local s = Instance.new("Sound")
		s.Name, s.SoundId, s.RollOffMode, s.RollOffMinDistance, s.RollOffMaxDistance = name, G.TON, Enum.RollOffMode.InverseTapered, 12, 90
		s.PlaybackRegionsEnabled, s.PlaybackRegion = true, NumberRange.new(platz * 3, platz * 3 + 2.9)
		s.Parent = anker
		self.toene[name] = s
	end
	m.Parent = eltern
	self:schritt(0, { aktiv = false, anteil = 0 })
	return self
end

-- Ausstellungsstueck (Laden, Kauffenster): steht still, ohne Ton/Kollision; Pivot = Mitte unten, Attribute Hoehe/Breite
function G.schaustueck(stufe)
	local d = DATEN[stufe]
	local m = VORLAGEN["Stufe" .. stufe]:Clone()
	m.Name = "Schaustueck"
	for name, v in d.teile do
		local p = m:FindFirstChild(name)
		if p then p.CFrame = CFrame.new(v.pos + (if name == "Gewichte" then Vector3.new(0, 0.3 * (d.glas.l - d.gewichtOben), 0) else Vector3.zero)) end
	end
	local g = d.glas
	local glas = teil("Glas", Enum.PartType.Cylinder, Vector3.new(g.l, g.r * 2, g.r * 2), Color3.fromHex("CFEBFF"), 0.78, m)
	glas.CFrame = CFrame.new(g.pos) * CFrame.Angles(0, 0, rad(90))
	local rb = g.r * 0.55
	local blase = teil("Blase", Enum.PartType.Ball, Vector3.one * rb * 2, Color3.fromHex("C9A0FF"), 0.15, m)
	blase.CFrame = CFrame.new(g.pos.X, g.pos.Y - g.l / 2 + d.gewichtOben + 0.3 * (g.l - d.gewichtOben) + rb * 0.94, g.pos.Z)
	for i, p in d.felder or {} do
		teil("Feld", Enum.PartType.Block, d.feldGr, FELDER[i], 0, m).CFrame = CFrame.new(p)
	end
	m.WorldPivot = CFrame.new(0, 0, d.teile.Koerper.pos.Z)
	m:SetAttribute("Hoehe", d.hoehe)
	m:SetAttribute("Breite", d.teile.Koerper.gr.X)
	return m
end

function G:ton(name, laut, hoch)
	local s = self.toene[name]
	s.Volume, s.PlaybackSpeed = laut, hoch or 1
	s:Play()
end
function G:setzen(name, cf) -- Drehung/Verschiebung um den Drehpunkt
	local e = self.teile[name]
	if e then e.p.CFrame = e.piv * cf * e.off end
end
-- Stufe geschafft: Gewichte schlagen oben an, Glocke laeutet
function G:laeuten()
	self.schlag = 0
end
-- frisch aufgewertet: Geraet springt mit Funken ins Bild
function G:erscheinen()
	self.neuSeit = 0
	self:ton("aufwerten", 0.7)
	self.funken:Emit(40)
end

-- zustand: aktiv (jemand trainiert), anteil 0..1 (Erfahrung bis zur naechsten Stufe), eigen (lauter)
function G:schritt(dt, z)
	self.t += dt
	local t, d = self.t, self.d
	if self.neuSeit then -- Aufploppen: skaliert aus der Platte heraus
		self.neuSeit += dt
		local x = clamp(self.neuSeit / 0.45, 0, 1)
		local s = if x >= 1 then 1 else max(0.05, 1 + 2.7 * (x - 1) ^ 3 + 1.7 * (x - 1) ^ 2)
		for _, e in self.teile do e.p.Size = e.gr * s e.p.CFrame = self.cf * CFrame.new(self.cf:PointToObjectSpace((e.piv * e.off).Position) * s) * e.off.Rotation end
		if x < 1 then self.blase.Transparency, self.glanz.Transparency = 1, 1 return end
		self.neuSeit, self.blase.Transparency, self.glanz.Transparency = nil, 0.25, 0.15
		local k = self.teile.Koerper
		k.p.CFrame = k.piv * k.off
		for _, g in self.gluehen do local e = self.teile[g.p.Name] e.p.CFrame = e.piv * e.off end
	end
	-- Takt: 0..0.3 Luft holen, 0.3..0.75 pusten
	local ph, stoss = 0, 0
	if z.aktiv then
		self.takt = (self.takt or 0) + dt
		if self.takt >= G.TAKT then self.takt -= G.TAKT self.gepustet = false end
		ph = self.takt / G.TAKT
		stoss = weich((ph - 0.28) / 0.12) * (1 - weich((ph - 0.6) / 0.35))
		if ph > 0.28 and not self.gepustet then
			self.gepustet = true
			self.luft:Emit(7)
			for _, e in self.dampf do e:Emit(3) end
			self:ton("pusten", if z.eigen then 0.3 else 0.14, 0.95 + 0.25 * self.wert + 0.05 * sin(t * 7))
		end
	else self.takt, self.gepustet = 0, false end
	self.phase, self.stoss = ph, stoss
	-- Hoehe der Gewichte (Stufe auf: hoch bis an die Glocke, dann zurueck)
	local ziel = if z.aktiv then 0.08 + 0.8 * z.anteil else 0.1 + 0.03 * sin(t * 1.3 + self.rnd)
	self.wert += (ziel - self.wert) * min(1, dt * 5)
	local h = self.wert + 0.07 * stoss
	if self.schlag then
		self.schlag += dt
		local s = self.schlag
		h = if s < 0.22 then self.wert + (1 - self.wert) * weich(s / 0.22) else 1 - (1 - self.wert) * weich((s - 0.4) / 0.7)
		if s >= 0.2 and not self.gelaeutet then
			self.gelaeutet = true
			self.schwungV = 9
			self.funken:Emit(26)
			self:ton("glocke", if z.eigen then 0.5 else 0.25, 1.12 - 0.028 * self.stufe)
		end
		if s > 1.1 then self.schlag, self.gelaeutet = nil, false end
	end
	h = clamp(h, 0, 1)
	local hoch = h * self.weg
	self:setzen("Gewichte", CFrame.new(0, hoch, 0) * CFrame.Angles(0, 0.12 * sin(t * 2 + self.rnd), 0))
	-- Seifenblase: waechst und schillert, wabbelt beim Stoss
	local g = d.glas
	local rb = g.r * (0.42 + 0.2 * h)
	local unten = g.pos.Y - g.l / 2 + d.gewichtOben + hoch
	local bp = self.cf * CFrame.new(g.pos.X, unten + rb * 0.94, g.pos.Z)
	self.blase.Size = Vector3.one * rb * 2 * (1 + 0.05 * stoss)
	self.blase.CFrame = bp
	self.blase.Color = Color3.fromHSV((0.72 + 0.14 * sin(t * 0.7 + self.rnd)) % 1, 0.42, 1)
	self.glanz.Size = Vector3.one * rb * 0.34
	self.glanz.CFrame = bp * CFrame.new(rb * 0.42, rb * 0.5, -rb * 0.68)
	-- Glocke: gedaempftes Pendel
	self.schwungV += (-self.schwung * 90 - self.schwungV * 2.2) * min(dt, 0.03)
	self.schwung += self.schwungV * min(dt, 0.03)
	self:setzen("Glocke", CFrame.Angles(0, 0, self.schwung * 0.6))
	-- Horn saugt sich voll (kein Skalieren der Mesh-Lage noetig: um den Drehpunkt kippen)
	self:setzen("Horn", CFrame.Angles(0, 0, -0.05 * stoss + 0.02 * stoss * sin(t * 50)))
	-- Anzeige und Uhr
	local an = if z.aktiv or self.schlag then h * 7.2 else 0
	local voll = math.floor(an)
	if voll > self.letztesFeld and z.aktiv and z.eigen and not self.schlag then self:ton("feld", 0.16, 0.8 + 0.09 * voll) end
	self.letztesFeld = voll
	for i, f in self.felder do
		local w = clamp(an - i + 1, 0, 1)
		if self.schlag then w = max(w, 0.5 + 0.5 * sin(self.schlag * 26 - i)) end
		local s = math.floor(w * 8 + 0.5)
		if f:GetAttribute("W") ~= s then
			f:SetAttribute("W", s)
			f.Color = FELDER[i]:Lerp(Color3.fromHex("1B2857"), 0.55 * (1 - s / 8))
			f.Material = if s >= 4 then Enum.Material.Neon else Enum.Material.SmoothPlastic
		end
	end
	self:setzen("Zeiger", CFrame.Angles(0, 0, rad(120 - 240 * h) + 0.12 * stoss * sin(t * 40)))
	-- Besonderheiten der hohen Stufen
	for _, e in self.gluehen do
		local w = if self.stufe == 6 then 0.5 + 0.5 * sin(t * 2.4 + self.rnd) elseif self.stufe == 8 then (if sin(t * 17) + sin(t * 23.7) > 1.2 then 1 else 0) else 0.5 + 0.5 * sin(t * 1.6)
		w = max(w * 0.35, stoss * 0.6)
		e.p.Color = e.farbe:Lerp(Color3.new(1, 1, 1), w * 0.45)
	end
	if d.ringe then
		for name, r in d.ringe do -- Ring dreht sich um seine eigene, geneigte Achse
			local n, a = rad(r[1]), rad(r[2])
			self:setzen(name, CFrame.fromAxisAngle(Vector3.new(-sin(n) * cos(a), cos(n), sin(n) * sin(a)), t * (if name == "RingA" then 0.5 else -0.38)))
		end
	end
	if self.teile.FluegelL then
		local f = 0.1 * sin(t * 1.7) + 0.22 * stoss
		self:setzen("FluegelL", CFrame.Angles(0, f, 0))
		self:setzen("FluegelR", CFrame.Angles(0, -f, 0))
		self:setzen("Heiligenschein", CFrame.new(0, 0.18 * sin(t * 1.5), 0) * CFrame.Angles(0.05 * sin(t * 1.1), 0, 0.05 * cos(t * 0.9)))
	end
	if self.teile.BlitzL then
		for i, name in { "BlitzL", "BlitzR" } do self:setzen(name, CFrame.new(0, 0.12 + 0.12 * sin(t * 2.2 + i * 2) + 0.25 * stoss, 0) * CFrame.Angles(0, 0.25 * sin(t * 1.4 + i), 0)) end
	end
	-- Lichtring, wenn die Glocke laeutet
	if self.schlag and self.schlag > 0.2 then
		local x = (self.schlag - 0.2) / 0.5
		self.ring.Transparency = clamp(0.25 + x, 0, 1)
		self.ring.Size = Vector3.new(0.12, 2 + 9 * x, 2 + 9 * x)
		self.ring.CFrame = self.cf * CFrame.new(self.glockePos) * CFrame.Angles(0, 0, rad(90))
	elseif self.ring.Transparency < 1 then self.ring.Transparency = 1 end
end

function G:weg_() self.m:Destroy() end
return G
