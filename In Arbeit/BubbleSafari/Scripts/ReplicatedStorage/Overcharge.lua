-- Bubble Safari: OVERCHARGE (ModuleScript). Seltene Spezialanimation beim Pusten (3 %, D.OVERCHARGE_CHANCE, wird am Server gezogen). Rein optisch.
-- Koerperbewegung: PusteFigur (Art "overcharge"). Hier: Seifenblase, Blitze, Luft, Ringe, Funken, Gesicht, Ton und beim eigenen Spieler die Kamera.
-- Laeuft nur lokal. Eigener Spieler: Overcharge.eigen(o) (wartet, gibt blase, innen, position zurueck). Mitspieler: Overcharge.neu(o) + :schritt(t) + :weg().
-- Texturen + Tonspur: UI/overcharge_bauen.py. Alle Zeiten in Sekunden ab lauf.start und passend zur Tonspur (nicht einzeln verschieben!).
local RunService = game:GetService("RunService")
local ContentProvider = game:GetService("ContentProvider")
local O = {}
O.__index = O
O.GROESSE = 8.5 -- Durchmesser der Spezialblase (normal 5, im Flug 7)
local T = { spannen = 0.4, luft = 0.4, blase = 1.1, stopp = 1.37, bumm = 1.45, rueck = 1.9, aus = 2.4, funke = 2.62, ende = 2.8, flug = 3.25 }
O.T = T
local BILD = {
	glanz = "rbxassetid://90123153454515", strich = "rbxassetid://84509820278144", linie = "rbxassetid://138416165203488", luft = "rbxassetid://133337872308882",
	film = "rbxassetid://75870335843222", rand = "rbxassetid://131323966463649", welle = "rbxassetid://96181549985989", ering = "rbxassetid://129422449527203", blitz = "rbxassetid://99054134565777",
}
local da = {} -- [name] = true: Bild ist geladen
local TON = "rbxassetid://102140898051015"
local function rgb(r, g, b) return Color3.fromRGB(r, g, b) end
local CYAN, HELL, TIEF = rgb(70, 225, 255), rgb(215, 250, 255), rgb(40, 130, 255)
local rng = Random.new()
local pi2 = math.pi * 2

-- ---------- Kurven ----------
local function stufe(t, a, b) return math.clamp((t - a) / (b - a), 0, 1) end
local function weich(x) return x * x * (3 - 2 * x) end
local function raus(x) return 1 - (1 - x) ^ 3 end
local function federn(x) return 1 + 2.7 * (x - 1) ^ 3 + 1.7 * (x - 1) ^ 2 end -- schiesst ueber und kommt zurueck
local function zahlen(...)
	local k = {}
	for _, p in { ... } do table.insert(k, NumberSequenceKeypoint.new(p[1], p[2])) end
	return NumberSequence.new(k)
end
local function neu(art, props)
	local i = Instance.new(art)
	for k, v in props do if k ~= "Parent" then i[k] = v end end
	i.Parent = props.Parent
	return i
end

-- Durchmesser und Quetschung der Blase
local IMPULS = { { 1.1, 1.1 }, { 1.19, 1.9 }, { 1.28, 2.8 } }
function O.blasenform(t)
	if t < T.blase then return 0, 0 end
	if t < T.bumm then
		local d = 0
		for _, i in IMPULS do
			if t >= i[1] then d += (i[2] - d) * federn(stufe(t, i[1], i[1] + 0.075)) end
		end
		return d * (1 - 0.1 * weich(stufe(t, T.stopp, T.bumm))), 0 -- zieht sich vor dem Knall zusammen
	end
	local a = t - T.bumm
	if a < 0.2 then return 2.52 + (O.GROESSE * 1.15 - 2.52) * raus(a / 0.2), -0.12 * math.sin(a / 0.2 * math.pi) end
	a -= 0.2
	return O.GROESSE * (1 + 0.15 * math.exp(-5 * a) * math.cos(pi2 * 2.4 * a)), 0.1 * math.exp(-2.4 * a) * math.sin(pi2 * 2.9 * a)
end

-- ---------- Bausteine ----------
local function teil(eltern, props)
	local p = neu("Part", { Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false, Transparency = 1, Size = Vector3.one * 0.1, CFrame = CFrame.identity })
	for k, v in props or {} do p[k] = v end
	p.Parent = eltern
	return p
end
local function funken(eltern, props)
	local e = neu("ParticleEmitter", { Rate = 0, Texture = BILD.glanz, LightEmission = 1, LightInfluence = 0, Color = ColorSequence.new(HELL, CYAN) })
	for k, v in props do e[k] = v end
	e.Parent = eltern
	return e
end
-- Leuchtende flache Scheibe mit Bild (Beam, damit sie leuchtet statt nur bemalt zu sein); liegt in der XZ-Ebene ihres Teils
function O:scheibe(bild)
	local p = teil(self.ordner)
	local a0 = neu("Attachment", { Parent = p })
	local a1 = neu("Attachment", { Parent = p })
	local b = neu("Beam", { Attachment0 = a0, Attachment1 = a1, Texture = BILD[bild], TextureMode = Enum.TextureMode.Stretch, TextureLength = 1, TextureSpeed = 0, FaceCamera = false, Segments = 1,
		LightEmission = 1, LightInfluence = 0, Color = ColorSequence.new(CYAN), Enabled = false, Parent = p })
	return function(cf, d, sicht) -- Lage, Durchmesser, Deckkraft
		b.Enabled = sicht > 0.01 and da[bild] == true
		if not b.Enabled then return end
		p.CFrame = cf
		a0.CFrame, a1.CFrame = CFrame.new(-d / 2, 0, 0) * O.FLACH, CFrame.new(d / 2, 0, 0) * O.FLACH
		b.Width0, b.Width1 = d, d
		b.Transparency = NumberSequence.new(1 - math.min(1, sicht))
	end
end
O.FLACH = CFrame.Angles(math.rad(90), 0, 0)

-- Gezackter Blitz aus kurzen Strahlen
function O:blitzBauen(n)
	local b = { a = {}, s = {}, bis = 0 }
	for i = 0, n do b.a[i] = neu("Attachment", { Parent = self.halter }) end
	for i = 1, n do
		b.s[i] = neu("Beam", { Attachment0 = b.a[i - 1], Attachment1 = b.a[i], Texture = BILD.linie, TextureMode = Enum.TextureMode.Stretch, FaceCamera = true, Segments = 1, LightEmission = 0.35, LightInfluence = 0, Brightness = 2, ZOffset = 0.3, -- nicht voll additiv, sonst vor hellem Hintergrund unsichtbar
			Color = ColorSequence.new(HELL, CYAN), Enabled = false, Parent = self.halter })
	end
	return b
end
local function blitzAus(b)
	for _, s in b.s do s.Enabled = false end
	b.an = false
end
local function blitzAn(b, von, nach, breite, bis)
	local n = #b.s
	local l = (nach - von).Magnitude
	for i = 0, n do
		local z = if i == 0 or i == n then 0 else math.max(l * 0.15, 0.3)
		b.a[i].WorldPosition = von:Lerp(nach, i / n) + rng:NextUnitVector() * z * rng:NextNumber(0.4, 1)
	end
	for i, s in b.s do
		s.Width0, s.Width1 = breite * (1 - (i - 1) / n * 0.6), breite * (1 - i / n * 0.6)
		s.Transparency = NumberSequence.new(rng:NextNumber(0, 0.25))
		s.Enabled = da.linie == true
	end
	b.bis, b.an = bis, true
end

-- ---------- Aufbau ----------
-- o = { figur = PusteFigur, blase = Part, innen = Part, ordner = Instance, eigen = bool }
function O.neu(o)
	local char, hrp = o.figur.char, o.figur.hrp
	local self = setmetatable({ figur = o.figur, char = char, hrp = hrp, blase = o.blase, innen = o.innen, eigen = o.eigen == true, getan = {}, luftbaender = {} }, O)
	self.ordner = neu("Folder", { Name = "Overcharge", Parent = o.ordner or workspace })
	self.halter = teil(self.ordner, { Name = "Halter" })
	self.vorne, self.rechts = hrp.CFrame.LookVector, hrp.CFrame.RightVector
	local hum = char:FindFirstChildOfClass("Humanoid")
	local r15 = char:FindFirstChild("UpperTorso") ~= nil
	self.boden = hrp.Position.Y - hrp.Size.Y / 2 - (if r15 and hum then hum.HipHeight else 2) + 0.12
	local function k(...)
		for _, n in { ... } do local x = char:FindFirstChild(n) if x then return x end end
		return hrp
	end
	self.teile = { rh = k("RightHand", "Right Arm"), lh = k("LeftHand", "Left Arm"), rs = k("RightUpperArm", "Right Arm"), ls = k("LeftUpperArm", "Left Arm"), brust = k("UpperTorso", "Torso"), kopf = k("Head"), re = k("RightLowerArm", "Right Arm"), le = k("LeftLowerArm", "Left Arm") }
	local viel = if self.eigen then 1 else 0.5
	self.viel = viel

	-- Seifenhaut: Bild steht zur Kamera, vor der Kugel
	local bb = neu("BillboardGui", { Name = "Haut", Adornee = self.blase, LightInfluence = 0, ResetOnSpawn = false, Size = UDim2.fromScale(1, 1), MaxDistance = 400, Enabled = false, Parent = self.ordner })
	local function bild(name, farbe, z) return neu("ImageLabel", { BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1), Image = BILD[name], ImageColor3 = farbe, ZIndex = z, Parent = bb }) end
	self.bb, self.film, self.rand = bb, bild("film", rgb(255, 255, 255), 2), bild("rand", CYAN, 4)
	self.rand.Size = UDim2.fromScale(1.136, 1.136) -- Ring liegt im Bild bei 88 %
	self.kerne, self.adern = {}, {}
	for i = 1, 3 do
		self.kerne[i] = { bild("glanz", if i == 2 then rgb(170, 200, 255) else HELL, 1), bild("glanz", if i == 2 then TIEF else CYAN, 1) }
	end
	for i = 1, 4 do
		local a = bild("blitz", if i % 2 == 0 then HELL else CYAN, 3)
		a.ImageRectSize, a.Visible = Vector2.new(256, 256), false
		self.adern[i] = { bild = a, bis = 0 }
	end

	-- Blitze um den Koerper + bei der Entladung
	self.koerperblitz, self.knallblitz = {}, {}
	for i = 1, math.ceil(5 * viel) do self.koerperblitz[i] = self:blitzBauen(5) end
	for i = 1, math.ceil(9 * viel) do self.knallblitz[i] = self:blitzBauen(6) end

	-- Ringe
	self.fussring, self.fussring2, self.bodenwelle, self.ring1, self.ring2 = self:scheibe("ering"), self:scheibe("ering"), self:scheibe("welle"), self:scheibe("ering"), self:scheibe("welle")

	-- Funken an Haenden und Schultern
	self.handfunken, self.schulterfunken = {}, {}
	local spritz = { Size = zahlen({ 0, 0.32 }, { 0.4, 0.2 }, { 1, 0 }), Lifetime = NumberRange.new(0.12, 0.3), Speed = NumberRange.new(4, 9), SpreadAngle = Vector2.new(180, 180), Drag = 4 }
	for _, h in { self.teile.rh, self.teile.lh } do table.insert(self.handfunken, funken(neu("Attachment", { Parent = h }), spritz)) end
	for _, h in { self.teile.rs, self.teile.ls } do table.insert(self.schulterfunken, funken(neu("Attachment", { Position = Vector3.new(0, h.Size.Y * 0.4, 0), Parent = h }), spritz)) end

	-- Einatmen: Kugelschale um den Mund (Punkte fliegen hinein) + Punkte vom Boden
	self.sog = teil(self.ordner, { Shape = Enum.PartType.Ball, Size = Vector3.one * 18 })
	self.sogfunken = funken(self.sog, { Shape = Enum.ParticleEmitterShape.Sphere, ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface, SpreadAngle = Vector2.new(6, 6),
		Speed = NumberRange.new(7, 9), Drag = -2.6, Lifetime = NumberRange.new(0.42, 0.52), Size = zahlen({ 0, 0 }, { 0.25, 0.26 }, { 1, 0.08 }), Transparency = zahlen({ 0, 0.6 }, { 0.3, 0 }, { 1, 0.2 }) })
	self.bodenteil = teil(self.ordner, { Size = Vector3.new(14, 0.1, 14), CFrame = CFrame.new(hrp.Position.X, self.boden, hrp.Position.Z) })
	self.bodenfunken = funken(self.bodenteil, { EmissionDirection = Enum.NormalId.Top, Speed = NumberRange.new(2, 5), Acceleration = Vector3.new(0, 12, 0), Lifetime = NumberRange.new(0.4, 0.8), SpreadAngle = Vector2.new(14, 14),
		Size = zahlen({ 0, 0 }, { 0.2, 0.2 }, { 1, 0 }) })
	-- Luftbaender (Beam) + Luftstroeme (Trail)
	self.baender, self.stroeme = {}, {}
	for i = 1, math.ceil(5 * viel) do
		local a0, a1 = neu("Attachment", { Parent = self.halter }), neu("Attachment", { Parent = self.halter })
		self.baender[i] = { a0 = a0, a1 = a1, w = i / 5 * pi2, r = rng:NextNumber(8, 11), h = rng:NextNumber(-1.8, 4), beam = neu("Beam", { Attachment0 = a0, Attachment1 = a1, Texture = BILD.luft, TextureMode = Enum.TextureMode.Static, TextureLength = 7,
			Width0 = 3, Width1 = 0.35, Segments = 16, FaceCamera = true, LightEmission = 0.6, LightInfluence = 0, Color = ColorSequence.new(rgb(235, 250, 255), CYAN), Enabled = false, Parent = self.halter }) }
	end
	for i = 1, math.ceil(9 * viel) do
		local a0, a1 = neu("Attachment", { Parent = self.halter }), neu("Attachment", { Parent = self.halter })
		self.stroeme[i] = { a0 = a0, a1 = a1, start = T.luft - 0.05 + (i - 1) * 0.045, dauer = 0.42, w = i * 2.4, r = rng:NextNumber(8, 12), h = rng:NextNumber(-2.4, 5), trail = neu("Trail", { Attachment0 = a0, Attachment1 = a1, Texture = BILD.linie, TextureMode = Enum.TextureMode.Stretch,
			Lifetime = 0.2, MinLength = 0.02, FaceCamera = true, LightEmission = 0.8, LightInfluence = 0, Color = ColorSequence.new(HELL, CYAN), Transparency = zahlen({ 0, 0.25 }, { 1, 1 }), WidthScale = zahlen({ 0, 1 }, { 1, 0.2 }), Enabled = false, Parent = self.halter }) }
	end

	-- Entladung
	self.knall = teil(self.ordner)
	self.blaeschen = funken(self.knall, { Texture = BILD.film, LightEmission = 0.35, Color = ColorSequence.new(rgb(255, 255, 255)), Shape = Enum.ParticleEmitterShape.Sphere, Speed = NumberRange.new(16, 34), Drag = 3.2, Acceleration = Vector3.new(0, 3, 0),
		Lifetime = NumberRange.new(0.8, 1.5), Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.3), NumberSequenceKeypoint.new(0.15, 0.95, 0.5), NumberSequenceKeypoint.new(0.95, 1.05, 0.5), NumberSequenceKeypoint.new(1, 0) }), Transparency = zahlen({ 0, 0 }, { 0.8, 0.15 }, { 1, 1 }) })
	self.lichtpunkte = funken(self.knall, { Shape = Enum.ParticleEmitterShape.Sphere, Speed = NumberRange.new(20, 55), Drag = 4, Lifetime = NumberRange.new(0.5, 1.15), Size = zahlen({ 0, 0.55 }, { 0.3, 0.28 }, { 1, 0 }) })
	self.druck = funken(self.knall, { Texture = BILD.strich, Shape = Enum.ParticleEmitterShape.Sphere, Orientation = Enum.ParticleOrientation.VelocityParallel, Speed = NumberRange.new(70, 110), Drag = 5, Lifetime = NumberRange.new(0.14, 0.26),
		Size = zahlen({ 0, 1.5 }, { 0.4, 4.5 }, { 1, 5.5 }), Squash = zahlen({ 0, 0.4 }, { 1, 1 }), Transparency = zahlen({ 0, 0.35 }, { 1, 1 }), Color = ColorSequence.new(rgb(240, 252, 255)) })
	self.schein = neu("BillboardGui", { Adornee = self.knall, LightInfluence = 0, Size = UDim2.fromScale(1, 1), Enabled = false, Parent = self.ordner })
	self.scheinbild = neu("ImageLabel", { BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), Image = BILD.glanz, ImageColor3 = CYAN, Parent = self.schein })
	self.licht = neu("PointLight", { Color = CYAN, Range = 20, Brightness = 0, Parent = self.halter })
	self.lichtort = neu("Attachment", { Parent = self.halter })
	self.licht.Parent = self.lichtort

	self.ton = neu("Sound", { SoundId = TON, Volume = if self.eigen then 0.9 else 0.6, RollOffMode = Enum.RollOffMode.InverseTapered, RollOffMinDistance = 25, RollOffMaxDistance = 160, Parent = hrp })
	self.ton:Play()

	-- Gesicht (nur Avatare mit beweglichem Gesicht) + Haare/Huete
	local kopf = self.teile.kopf
	self.gesicht = kopf:FindFirstChildOfClass("FaceControls")
	self.haare = {}
	for _, a in char:GetChildren() do
		local g = a:IsA("Accessory") and a:FindFirstChild("Handle")
		local w = g and g:FindFirstChild("AccessoryWeld")
		if w and w:IsA("Weld") and w.Part1 == kopf then table.insert(self.haare, { w = w, c = w.C0 }) end
	end
	return self
end

local GESICHT = { "LeftCheekPuff", "RightCheekPuff", "LeftEyeClosed", "RightEyeClosed", "JawDrop", "Pucker", "LeftBrowLowerer", "RightBrowLowerer" }
function O:gesichtSetzen(backen, augen, mund, spitz)
	local g = self.gesicht
	if not g then return end
	local w = { backen, backen, augen, augen, mund, spitz, augen, augen }
	pcall(function() for i, n in GESICHT do g[n] = w[i] end end)
end

function O:einmal(name, t, ab, fn)
	if t >= ab and not self.getan[name] then
		self.getan[name] = true
		fn()
	end
end

O.H = { stufe = stufe, weich = weich, raus = raus, zahlen = zahlen, neu = neu, teil = teil, funken = funken } -- auch fuer Cosmic.lua
O.BILD = BILD

-- ---------- Ein Bild zum Zeitpunkt t ----------
function O:schritt(t)
	local tl = self.teile
	local kopfCF = tl.kopf.CFrame
	local mund = kopfCF * Vector3.new(0, -tl.kopf.Size.Y * 0.15, -tl.kopf.Size.Z * 0.6)
	local still = t >= T.stopp and t < T.bumm -- kurzer Stillstand vor dem Knall
	-- Ladung 0..1: steigt bis zum Knall, faellt danach ab
	local ladung = if t < T.bumm then stufe(t, 0.15, T.stopp) ^ 1.3 else math.exp(-(t - T.bumm) * 2.2) * (1 - stufe(t, T.aus, T.ende))
	if not self.getan.ton and self.ton.IsLoaded and t < T.blase then -- Ton an die Bewegung angleichen (falls er spaeter geladen hat)
		self.getan.ton = true
		if math.abs(self.ton.TimePosition - t) > 0.04 then self.ton.TimePosition = t end
	end

	-- Blase
	local d, q = O.blasenform(t)
	if d > 0 then
		if t < T.bumm then self.ab = self.figur.ringMitte.Position end
		local ab = self.ab or self.figur.ringMitte.Position
		self.ab = ab
		local a = math.max(0, t - T.bumm)
		local mitte = ab + self.vorne * (d / 2 + 1.4 * raus(stufe(a, 0, 1.3)))
		mitte = Vector3.new(mitte.X, math.max(mitte.Y, self.boden + d / 2 + 0.4) + math.sin(math.max(0, t - T.rueck) * 3) * 0.18, mitte.Z)
		if t >= T.stopp - 0.25 and t < T.bumm and not still then mitte += rng:NextUnitVector() * 0.05 end
		if self.fest then mitte = self.fest end -- Uebergabe: der Flug bestimmt den Ort
		self.mitte = mitte
		self.blase.Size = Vector3.new(d * (1 + q), d * (1 - q), d * (1 + q))
		self.blase.CFrame = CFrame.new(mitte)
		self.innen.Size, self.innen.CFrame = self.blase.Size * 0.97, self.blase.CFrame
		self.innen.Transparency = 1 -- Glas wuerde die Haut verdecken
		self:haut(t, still)
	end
	self.figur.film.Transparency = if t < T.blase then 0.45 else 1

	-- Funken: erst Haende, dann Schultern
	local tempo = if still then 0.04 else 1
	for i, e in self.handfunken do e.Rate = if t > 0.16 and t < T.stopp then 14 + 60 * ladung elseif t > T.bumm and t < 2.3 then 40 * ladung else 0 e.TimeScale = tempo end
	for i, e in self.schulterfunken do e.Rate = if t > 0.28 and t < T.stopp then 8 + 45 * ladung elseif t > T.bumm and t < 2.2 then 25 * ladung else 0 e.TimeScale = tempo end
	self:einmal("hf", t, 0.16, function() for _, e in self.handfunken do e:Emit(8) end end)
	self:einmal("sf", t, 0.28, function() for _, e in self.schulterfunken do e:Emit(6) end end)

	-- Blitze am Koerper
	local wege = { { tl.rh, tl.rs }, { tl.lh, tl.ls }, { tl.rs, tl.brust }, { tl.ls, tl.brust }, { tl.rs, tl.ls }, { tl.lh, tl.brust }, { tl.re, tl.kopf }, { tl.le, tl.brust } }
	for _, b in self.koerperblitz do
		if still then continue end
		if t > b.bis then
			if b.an then
				blitzAus(b)
				b.bis = t + rng:NextNumber(0.01, 0.12) * (1.4 - ladung)
			elseif t > 0.32 and t < 2.35 and rng:NextNumber() < 0.25 + 0.6 * ladung then
				local w = wege[rng:NextInteger(1, #wege)]
				local function aussen(p) return p.Position + rng:NextUnitVector() * p.Size.Y * 0.6 end
				blitzAn(b, aussen(w[1]), aussen(w[2]), 0.45 + 0.45 * ladung, t + rng:NextNumber(0.03, 0.075))
			end
		end
	end
	self:einmal("letzter", t, T.funke, function() -- letzter kleiner Funke zwischen den Haenden
		blitzAn(self.koerperblitz[1], tl.rh.Position, tl.lh.Position, 0.2, t + 0.07)
		for _, e in self.handfunken do e:Emit(6) end
	end)

	-- Einatmen
	local zug = math.sin(math.pi * stufe(t, T.luft - 0.05, 1.22)) ^ 0.7
	self.sog.CFrame = CFrame.new(mund)
	self.sogfunken.Rate = if t > T.luft - 0.05 and t < 0.95 then 170 * self.viel else 0
	self.bodenfunken.Rate = if t > 0.3 and t < 1.25 then 60 * self.viel * (0.4 + ladung) else 0
	self.sogfunken.TimeScale, self.bodenfunken.TimeScale = tempo, tempo
	local eil = stufe(t, T.luft, T.blase) -- wird immer schneller
	for _, b in self.baender do
		b.beam.Enabled = da.luft == true and zug > 0.02 and t < 1.22
		if b.beam.Enabled then
			local w = b.w - 0.8 * eil - 3.4 * eil * eil
			local r = b.r * (1 - 0.35 * eil)
			local aussen = mund + Vector3.new(math.cos(w) * r, b.h * (1 - 0.5 * eil), math.sin(w) * r)
			local quer = Vector3.new(-math.sin(w), 0, math.cos(w))
			local rein = (mund - aussen).Unit
			b.a0.CFrame = CFrame.lookAt(aussen, aussen + quer) * CFrame.Angles(0, math.rad(90), 0) -- Achse X zeigt entlang der Kurve
			b.a1.CFrame = CFrame.lookAt(mund, mund + (rein + quer * -0.7).Unit) * CFrame.Angles(0, math.rad(90), 0)
			b.beam.CurveSize0, b.beam.CurveSize1 = r * 0.75, r * 0.35
			b.beam.TextureSpeed = 1.2 + 3 * eil
			b.beam.Transparency = zahlen({ 0, 1 }, { 0.35, 1 - 0.4 * zug }, { 0.85, 1 - 0.65 * zug }, { 1, 1 })
		end
	end
	for _, s in self.stroeme do
		local x = (t - s.start) / s.dauer
		local an = x > 0 and x < 1
		if an then
			local r = s.r * (1 - x ^ 2.1)
			local w = s.w - 3.6 * x ^ 1.7
			local p = mund + Vector3.new(math.cos(w) * r, s.h * (1 - x ^ 1.4), math.sin(w) * r)
			local br = 0.12 + 0.4 * (1 - x)
			s.a0.WorldPosition, s.a1.WorldPosition = p + Vector3.yAxis * br, p - Vector3.yAxis * br
			if s.lief then s.trail.Enabled = da.linie == true end
			s.lief = true
		else
			s.trail.Enabled = false
			if x >= 1 and s.start + s.dauer + 0.06 < 0.72 then s.start, s.w, s.lief, s.dauer = t + 0.03, s.w + 2, false, 0.34 s.trail:Clear() end
		end
	end

	-- Ringe am Boden
	local fuss = CFrame.new(self.hrp.Position.X, self.boden, self.hrp.Position.Z)
	local f = weich(stufe(t, 0.36, 0.7)) * (if t < T.bumm then 1 else 1 - stufe(t, T.bumm, T.bumm + 0.25))
	local flacker = if still then 1 else 0.75 + 0.25 * math.noise(t * 23, 3)
	local dreh = 2 * t + 5 * t * t
	self.fussring(fuss * CFrame.Angles(0, dreh, 0), 5.2 - 0.9 * eil + 7 * stufe(t, T.bumm, T.bumm + 0.25), f * flacker)
	self.fussring2(fuss * CFrame.new(0, 0.25, 0) * CFrame.Angles(0, -dreh * 1.4, 0), 3.9 - 0.5 * eil, f * 0.6 * flacker)

	-- Entladung
	local a = t - T.bumm
	if a >= 0 and self.mitte then
		self.knall.CFrame = CFrame.new(self.mitte)
		self:einmal("bumm", t, T.bumm, function()
			self.knall.Size = Vector3.one * 3
			self.blaeschen:Emit(math.floor(34 * self.viel))
			self.lichtpunkte:Emit(math.floor(80 * self.viel))
			self.druck:Emit(math.floor(26 * self.viel))
		end)
		self:einmal("bumm2", t, T.bumm + 0.1, function()
			self.lichtpunkte:Emit(math.floor(40 * self.viel))
			self.druck:Emit(math.floor(14 * self.viel))
		end)
		local bodenmitte = CFrame.new(self.mitte.X, self.boden + 0.05, self.mitte.Z)
		local w1, w2, w3 = stufe(a, 0, 0.6), stufe(a, 0.05, 0.62), stufe(a, 0.13, 0.95)
		self.bodenwelle(bodenmitte, 4 + 40 * raus(w1), 1.1 * (1 - w1) ^ 1.2)
		local zurSeite = CFrame.lookAt(self.mitte, self.mitte + self.vorne) * CFrame.Angles(math.rad(90), 0, 0) -- steht senkrecht zur Pusterichtung
		self.ring1(zurSeite * CFrame.Angles(math.rad(8), a * 5, 0), 6 + 17 * raus(w2), if w2 > 0 then (1 - w2) ^ 1.1 else 0)
		self.ring2(CFrame.new(self.mitte) * CFrame.Angles(math.rad(-16), 0, math.rad(12)), 8 + 24 * raus(w3), if w3 > 0 then 0.8 * (1 - w3) ^ 1.3 else 0)
		for i, b in self.knallblitz do
			if t > b.bis then
				if b.an then blitzAus(b) b.bis = t + rng:NextNumber(0.01, 0.05) end
				if a < 0.42 and rng:NextNumber() < 1.1 - a * 2 then
					local r = rng:NextUnitVector()
					if i % 3 == 0 then r = Vector3.new(r.X, -math.abs(r.Y) - 0.4, r.Z).Unit end -- einige schlagen in den Boden
					local von = self.mitte + r * d * 0.48
					local bis = self.mitte + r * (d * 0.5 + rng:NextNumber(3, 8))
					blitzAn(b, von, Vector3.new(bis.X, math.max(bis.Y, self.boden), bis.Z), 1.5 - 1.6 * a, t + rng:NextNumber(0.035, 0.08))
				end
			end
		end
		local s = 1 - stufe(a, 0, 0.32)
		self.schein.Enabled = s > 0
		self.schein.Size = UDim2.fromScale(12 + 26 * raus(1 - s), 12 + 26 * raus(1 - s))
		self.scheinbild.ImageTransparency = 1 - 0.5 * s * s
	end
	self.lichtort.WorldPosition = if a >= 0 and self.mitte then self.mitte else self.hrp.Position + self.vorne * 1.5
	self.licht.Brightness = if a >= 0 then 5 * math.exp(-a * 8) + 0.5 * ladung else 0.7 * ladung * flacker
	self.licht.Range = if a >= 0 then 34 else 16

	-- Gesicht + Haare
	local luftAn = weich(stufe(t, 0.45, 1)) * (1 - stufe(t, T.bumm, T.bumm + 0.12))
	local pust = stufe(t, T.bumm, T.bumm + 0.06) * (1 - stufe(t, T.rueck, 2.05))
	self:gesichtSetzen(luftAn, math.max(luftAn * 0.9, pust * 0.7), 0.5 * math.sin(math.pi * stufe(t, 0.4, 0.9)), math.max(pust, 0.4 * luftAn))
	for i, h in self.haare do
		local z = if still then 0 else ladung
		h.w.C0 = h.c * CFrame.new(0, -0.05 * ladung, 0) * CFrame.Angles(math.noise(t * 14, i) * 0.07 * z, 0, math.noise(t * 17, i, 5) * 0.07 * z)
	end
end

-- Seifenhaut, Rand, Adern und Energiekerne
function O:haut(t, still)
	local cam = workspace.CurrentCamera
	local gr = self.blase.Size
	local r = gr.X / 2
	local weit = math.max((cam.CFrame.Position - self.mitte).Magnitude, r + 0.5)
	local vor = math.min(r + 0.05, weit - 0.3) -- so weit steht das Bild vor der Mitte; Groesse so, dass es genau den Kugelrand trifft
	local br = 2 * (weit - vor) * math.tan(math.asin(math.min(0.95, r / weit)))
	self.bb.Enabled = true
	self.bb.Size = UDim2.fromScale(br, br * gr.Y / gr.X)
	self.bb.StudsOffsetWorldSpace = (cam.CFrame.Position - self.mitte).Unit * vor -- genau auf der Linie Kugel - Kamera, sonst sitzt die Haut am Bildrand schief
	local fort = 1 - stufe(t, T.ende, T.flug) -- Uebergabe an die normale Blase
	local kraft = (if t < T.bumm then 1 else math.exp(-(t - T.bumm) * 1.5)) * fort
	self.film.Rotation = math.sin(t * 1.3) * 14
	self.film.ImageTransparency = 1 - fort
	self.rand.ImageTransparency = 1 - math.clamp((0.35 + 0.65 * kraft) * fort * (0.9 + 0.1 * math.sin(t * 40)), 0, 1)
	if fort <= 0 then self.bb.Enabled = false end
	self.blase.Transparency = if da.film then fort else 0 -- die einfache Kugel wuerde bei schnellem Wachsen als zweiter Ring neben der Haut stehen
	for i, k in self.kerne do
		local w = t * (9 + i) + i * 2.1
		local x, tiefe = math.cos(w) * 0.2, math.sin(w)
		local pos = UDim2.fromScale(0.5 + x, 0.5 + math.sin(w + i) * 0.13 * (if i == 2 then -1 else 1))
		local g = (0.3 + 0.07 * tiefe) * (if t < T.bumm then 1.35 else 1)
		local sicht = kraft * (0.75 + 0.25 * tiefe)
		k[1].Position, k[2].Position = pos, pos
		k[1].Size, k[2].Size = UDim2.fromScale(g * 0.55, g * 0.55), UDim2.fromScale(g * 1.5, g * 1.5)
		k[1].ImageTransparency, k[2].ImageTransparency = 1 - sicht, 1 - 0.55 * sicht
	end
	if still then return end
	for _, ad in self.adern do
		if t > ad.bis then
			local an = not ad.bild.Visible and rng:NextNumber() < 0.15 + 0.85 * kraft and kraft > 0.06
			ad.bild.Visible = an
			ad.bis = t + (if an then rng:NextNumber(0.03, 0.07) else rng:NextNumber(0.01, 0.1) + 0.12 * (1 - kraft))
			if an then
				ad.bild.ImageRectOffset = Vector2.new(rng:NextInteger(0, 3), rng:NextInteger(0, 3)) * 256
				ad.bild.Rotation = rng:NextInteger(0, 359)
				local g = rng:NextNumber(0.75, 1.05)
				ad.bild.Size = UDim2.fromScale(g, g)
				ad.bild.Position = UDim2.fromScale(0.5 + rng:NextNumber(-0.12, 0.12), 0.5 + rng:NextNumber(-0.12, 0.12))
				ad.bild.ImageTransparency = 0.05 + 0.6 * (1 - kraft)
			end
		end
	end
end

function O:weg()
	if self.tot then return end
	self.tot = true
	for _, h in self.haare do if h.w.Parent then h.w.C0 = h.c end end
	self:gesichtSetzen(0, 0, 0, 0)
	for _, l in { self.handfunken, self.schulterfunken } do for _, e in l do if e.Parent then e.Parent:Destroy() end end end
	if self.innen.Parent then self.innen.Transparency = 0.85 end
	if self.blase.Parent then self.blase.Transparency = 0 end
	if self.figur.film.Parent then self.figur.film.Transparency = 0.45 end
	self.ordner:Destroy()
	local ton = self.ton
	task.delay(1.5, function() ton:Destroy() end) -- Nachhall
end

-- ---------- Eigener Spieler: mit Kamera ----------
-- Einstellungen: { Zeit, seitlich, vor, hoch, Blick nach vorn, Blick nach oben }
local KAMERA = { -- tief gezielt, damit die Fuesse ueber dem Rucksack zu sehen sind; seitlich hoechstens 13, dahinter steht eine Laterne
	{ 0, 10.8, 3, 1, 2, -2 }, { 0.4, 10, 2.6, 0.8, 1.6, -2.1 }, { 1.1, 8.8, 3, 0.2, 1, -2.4 }, { 1.45, 8.4, 3.2, 0, 1.2, -2.3 },
	{ 1.65, 12.6, 4.6, 0.9, 4, -0.9 }, { 1.95, 13, 4.4, 1.1, 3.6, -1 }, { 2.8, 12.8, 4, 1.4, 4, -1 },
}
local function kamera(t)
	for i = 2, #KAMERA do
		local b = KAMERA[i]
		if t < b[1] or i == #KAMERA then
			local a = KAMERA[i - 1]
			local x = stufe(t, a[1], b[1])
			x = if a[1] == T.bumm then raus(x) else weich(x)
			local k = {}
			for n = 2, 6 do k[n] = a[n] + (b[n] - a[n]) * x end
			return k
		end
	end
end
local function sichtfeld(t) -- Abweichung vom Ausgangswert in Grad
	if t < T.bumm then return -8 * weich(stufe(t, 0.3, T.blase)) - 1.5 * weich(stufe(t, T.blase, T.bumm)) end
	if t < T.bumm + 0.13 then return -9.5 + 23.5 * raus(stufe(t, T.bumm, T.bumm + 0.13)) end
	return 14 * (1 - weich(stufe(t, T.bumm + 0.16, T.aus)))
end

-- o = { figur, blase, innen, ordner, cam, ziel = Vector3 (hier uebernimmt der Flug), beiKnall = function, weg = BillboardGui (solange ausgeblendet) }
function O.eigen(o)
	local cam, figur = o.cam, o.figur
	local fov = cam.FieldOfView
	local farbe = neu("ColorCorrectionEffect", { Name = "OverchargeFarbe", Parent = game:GetService("Lighting") })
	o.eigen = true
	local lauf = figur:spielen("overcharge")
	local e = O.neu(o)
	local kopf = e.teile.kopf
	local basis = figur.hrp.Position + Vector3.yAxis * (kopf.Position.Y - figur.hrp.Position.Y) -- ruhiger Punkt, wackelt nicht mit dem Kopf mit
	local vorne, rechts = e.vorne, e.rechts
	local start = cam.CFrame
	local seife = o.blase.Color
	o.blase.Color = CYAN -- wird bei der Uebergabe wieder zur Farbe der Seife
	if o.weg then o.weg.Enabled = false end -- Hinweis-Schild ueber dem Platz wuerde den Text stoeren
	local ok, fehler = pcall(function()
		cam.CameraType = Enum.CameraType.Scriptable
		while true do
			local t = os.clock() - lauf.start
			if t >= T.ende then break end
			if not figur.hrp.Parent then error("Figur weg") end
			e:schritt(t)
			e:einmal("text", t, T.bumm, function() if o.beiKnall then task.spawn(o.beiKnall) end end)
			local k = kamera(t)
			local cf = CFrame.lookAt(basis + rechts * k[2] + vorne * k[3] + Vector3.yAxis * k[4], basis + vorne * k[5] + Vector3.yAxis * k[6])
			cf = start:Lerp(cf, weich(stufe(t, 0, 0.4)))
			-- Wackeln: waechst bis zum Stillstand, dann ein kurzer kraeftiger Schlag
			local w = if t < T.stopp then 0.09 * stufe(t, T.blase - 0.2, T.stopp) ^ 1.5 elseif t < T.bumm then 0 else 0.6 * math.exp(-(t - T.bumm) * 7)
			local n = t * (if t < T.bumm then 26 else 17)
			cf *= CFrame.new(math.noise(n, 1) * w * 2, math.noise(n, 7) * w * 2, 0) * CFrame.Angles(0, 0, math.noise(n, 13) * w * 0.05)
			cam.CFrame = cf
			cam.FieldOfView = fov + sichtfeld(t)
			local dunkel = if t < T.bumm then weich(stufe(t, 0.3, T.blase)) else 1 - weich(stufe(t, T.bumm + 0.25, T.aus)) -- Umgebung wird dunkler, damit die Energie leuchtet
			farbe.Brightness = -0.13 * dunkel + (if t < T.bumm then 0 else 0.2 * math.exp(-(t - T.bumm) * 14))
			farbe.Contrast, farbe.Saturation = 0.06 * dunkel, -0.22 * dunkel
			farbe.TintColor = rgb(255, 255, 255):Lerp(rgb(215, 240, 255), if t < T.bumm then stufe(t, 0.4, T.stopp) else 1 - stufe(t, T.bumm, T.rueck))
			RunService.RenderStepped:Wait()
		end
		-- Uebergabe an den normalen Flug
		cam.FieldOfView = fov
		local von, camVon = e.mitte, cam.CFrame
		while true do
			local t = os.clock() - lauf.start
			local a = stufe(t, T.ende, T.flug)
			local pos = von:Lerp(o.ziel, a * a) + Vector3.yAxis * math.sin(a * math.pi) * 1.5
			e.fest = pos
			e:schritt(t)
			e.blase.Color = CYAN:Lerp(seife, a)
			e.blase.Size = Vector3.one * O.GROESSE
			e.blase.CFrame = CFrame.new(pos)
			e.innen.Size, e.innen.CFrame, e.innen.Transparency = e.blase.Size * 0.97, e.blase.CFrame, 1 - 0.15 * a
			cam.CFrame = camVon:Lerp(CFrame.lookAt(pos - vorne * 22 + Vector3.new(0, 8, 0), pos + vorne * 10), weich(a))
			if a >= 1 then break end
			RunService.RenderStepped:Wait()
		end
	end)
	cam.FieldOfView = fov
	farbe:Destroy()
	e:weg()
	if o.weg then o.weg.Enabled = true end
	if not ok then
		o.blase:Destroy()
		error(fehler, 0)
	end
	return o.blase, o.innen, o.ziel
end

-- Bilder und Ton vorab laden. Strahlen und Spuren zeigen sich erst, wenn ihr Bild da ist (sonst waeren es weisse Flaechen).
-- Die Fassung fuer Strahlen holt Roblox erst beim ersten echten Zeichnen: deshalb schweben winzige, praktisch unsichtbare Strahlen mit allen Bildern vor der Kamera.
-- Sie bleiben, damit die Bilder nicht wieder aus dem Speicher fliegen. "Success" zaehlt nur mit der blossen Nummer, ein ImageLabel meldet es zu frueh.
function O.H.vorladen(bilder, fertig, ton)
	local p = teil(workspace, { Name = "BilderVorladen" })
	local k = 0
	for _, id in bilder do
		k += 1
		local a0, a1 = neu("Attachment", { Position = Vector3.new(k * 0.03, 0.01, 0), Parent = p }), neu("Attachment", { Position = Vector3.new(k * 0.03, -0.01, 0), Parent = p })
		neu("Beam", { Attachment0 = a0, Attachment1 = a1, Width0 = 0.02, Width1 = 0.02, Segments = 1, FaceCamera = true, Texture = id, TextureMode = Enum.TextureMode.Stretch, Transparency = NumberSequence.new(0.98), Parent = p })
	end
	RunService.RenderStepped:Connect(function() p.CFrame = workspace.CurrentCamera.CFrame * CFrame.new(0, 0, -5) end)
	task.spawn(function() pcall(function() ContentProvider:PreloadAsync({ neu("Sound", { SoundId = ton }) }) end) end)
	for versuch = 1, 60 do
		task.wait(math.min(0.5 + versuch * 0.25, 10))
		local offen = false
		for name, id in bilder do
			if not fertig[name] then
				pcall(function() ContentProvider:PreloadAsync({ id }, function(_, stand) fertig[name] = stand == Enum.AssetFetchStatus.Success or nil end) end)
				offen = offen or not fertig[name]
			end
		end
		if not offen then return end
	end
end
function O.laden() O.H.vorladen(BILD, da, TON) end

return O
