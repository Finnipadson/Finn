-- Bubble Safari: OVERCHARGE (ModuleScript). Seltene Spezialanimation beim Pusten (3 %, D.OVERCHARGE_CHANCE, wird am Server gezogen). Rein optisch.
-- Koerperbewegung: PusteFigur (Art "overcharge"). Hier: Seifenblase, Blitze, Luft, Ringe, Funken, Gesicht, Ton und beim eigenen Spieler die Kamera.
-- Laeuft nur lokal. Eigener Spieler: Overcharge.eigen(o) (wartet, gibt blase, innen, position zurueck). Mitspieler: Overcharge.neu(o) + :schritt(t) + :weg().
-- Texturen: UI/overcharge_bauen.py + risse_bauen.py, Tonspur: UI/spezialton.py, Kamera und Regie: Buehne. Alle Zeiten in Sekunden ab lauf.start und gedehnt um FlugDaten.DEHNUNG; dazu passen Tonspur (UI/overcharge2_ton.py) und Unwetter.lua (Himmel, Einschlaege, Schollen, Druckwellen).
local RunService = game:GetService("RunService")
local ContentProvider = game:GetService("ContentProvider")
local Buehne = require(script.Parent:WaitForChild("Buehne"))
local FlugDaten = require(script.Parent:WaitForChild("FlugDaten"))
local Unwetter = require(script.Parent:WaitForChild("Unwetter"))
local O = {}
O.__index = O
O.GROESSE = 8.5 -- Durchmesser der Spezialblase (normal 5, im Flug 7)
local T = { blase = 0.08, funke = 0.14, schlag = 0.36, verlust = 1.15, sog = 1.75, stopp = 1.85, bumm = 2, rueck = 2.45, aus = 2.95, letzter = 3.02, ende = 3.2, flug = 3.95 }
local PULSE = { 0.58, 0.8, 1.02 }
O.T = T
O.uhr = FlugDaten.overUhr -- schritt(t) rechnet in den Zeiten dieser Tabelle, der Ablauf laeuft gedehnt (FlugDaten.DEHNUNG)
local BILD = {
	glanz = "rbxassetid://90123153454515", strich = "rbxassetid://84509820278144", linie = "rbxassetid://138416165203488", luft = "rbxassetid://133337872308882",
	film = "rbxassetid://75870335843222", rand = "rbxassetid://131323966463649", welle = "rbxassetid://96181549985989", ering = "rbxassetid://129422449527203", blitz = "rbxassetid://99054134565777", risse = "rbxassetid://88225216460290",
}
local da = {} -- [name] = true: Bild ist geladen
local TON = "rbxassetid://123634951568170"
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

-- Durchmesser und Quetschung der Blase: harmlos, schrumpft erschrocken, drei Pulse, voellig unruhig, winzige Kugel, Entladung
local WACHSEN = { { 0.08, 0 }, { 0.135, 0.95 }, { 0.16, 1.15 }, { 0.215, 0.36 }, { 0.3, 0.52 }, { 0.36, 0.6 }, { 0.4, 0.3 }, { 0.47, 0.4 }, { 0.58, 0.95 }, { 0.8, 1.35 }, { 1.02, 1.75 }, { 1.15, 2 }, { 1.75, 2.6 }, { 1.86, 0.42 }, { 2, 0.38 } }
function O.puls(t) -- 0..1, schlaegt dreimal aus
	local w = 0
	for i, z in PULSE do if t >= z then w = math.max(w, (0.6 + 0.2 * i) * math.min(1, (t - z) / 0.025) * math.exp(-(t - z) * 9)) end end
	return w
end
function O.blasenform(t)
	if t < T.blase then return 0, 0 end
	if t < T.bumm then
		local d = math.max(0.05, Buehne.kurve(WACHSEN, t)) * (1 + 0.62 * O.puls(t))
		local wild = weich(stufe(t, 1.05, 1.35)) * (1 - weich(stufe(t, T.sog, 1.83)))
		d *= 1 + wild * (0.3 * math.sin(t * 27) + 0.35 * math.noise(t * 9, 4))
		return d, 0.12 * math.sin(t * 60) * O.puls(t) + wild * (0.3 * math.sin(t * 19.5 + 1) + 0.25 * math.noise(t * 13, 9))
	end
	local a = t - T.bumm
	if a < 0.15 then return 0.38 + (O.GROESSE * 1.2 - 0.38) * raus(a / 0.15), -0.16 * math.sin(a / 0.15 * math.pi) end
	a -= 0.15
	return O.GROESSE * (1 + 0.2 * math.exp(-4.2 * a) * math.cos(pi2 * 2.3 * a)), 0.13 * math.exp(-2.4 * a) * math.sin(pi2 * 2.8 * a)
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
function O:scheibe(bild, hell)
	local p = teil(self.ordner)
	local a0 = neu("Attachment", { Parent = p })
	local a1 = neu("Attachment", { Parent = p })
	local b = neu("Beam", { Attachment0 = a0, Attachment1 = a1, Texture = BILD[bild], TextureMode = Enum.TextureMode.Stretch, TextureLength = 1, TextureSpeed = 0, FaceCamera = false, Segments = 1,
		LightEmission = 1, LightInfluence = 0, Brightness = hell or 1, Color = ColorSequence.new(CYAN), Enabled = false, Parent = p })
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
	self.kugel = teil(self.ordner, { Name = "Kugel", Shape = Enum.PartType.Ball, Material = Enum.Material.Neon, Color = rgb(225, 245, 255) }) -- alle Energie in einem Punkt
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
	self.kugelglanz, self.kugelring = self:scheibe("glanz", 2), self:scheibe("ering", 2)
	self.bodenwelle2, self.risse, self.risse2 = self:scheibe("welle"), self:scheibe("risse", 4), self:scheibe("risse", 4) -- leuchtende Risse, nur aufgemalt
	self.wenig = Buehne.wenigBlitz() -- weniger Lichtblitze: Blitze flackern langsamer, Leuchten gedaempft
	-- Kleine Steine, die der Strom vom Boden hebt (nur Deko, nichts an der Map wird veraendert)
	self.steine = {}
	for i = 1, math.ceil(11 * viel) do
		local w = i * 2.4
		local gr = rng:NextNumber(0.2, 0.46)
		self.steine[i] = { teil = neu(if i % 2 == 0 then "WedgePart" else "Part", { Name = "Stein", Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false, Color = rgb(112, 118, 132):Lerp(rgb(70, 78, 100), rng:NextNumber()), Material = Enum.Material.Slate, Transparency = 1,
			Size = Vector3.new(gr, gr * rng:NextNumber(0.6, 1), gr * rng:NextNumber(0.7, 1.1)), Parent = self.ordner }), ort = Vector3.new(math.cos(w), 0, math.sin(w)) * rng:NextNumber(2.1, 5), hoch = rng:NextNumber(0.6, 3), ab = 1.18 + i * 0.03, dreh = rng:NextUnitVector(), v = rng:NextNumber(2, 6) }
	end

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
		self.stroeme[i] = { a0 = a0, a1 = a1, start = 0.52 + (i - 1) * 0.07, dauer = 0.42, w = i * 2.4, r = rng:NextNumber(8, 12), h = rng:NextNumber(-2.4, 5), trail = neu("Trail", { Attachment0 = a0, Attachment1 = a1, Texture = BILD.linie, TextureMode = Enum.TextureMode.Stretch,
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

	self.ton = neu("Sound", { SoundId = TON, Volume = if self.eigen then 0.65 else 0.45, RollOffMode = Enum.RollOffMode.InverseTapered, RollOffMinDistance = 25, RollOffMaxDistance = 160, Parent = if self.eigen then game:GetService("Players").LocalPlayer:WaitForChild("PlayerGui") else hrp }) -- eigener Ton ohne Richtung, sonst springt er im Kopfhoerer ganz auf ein Ohr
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
O.BILD, O.da = BILD, da

-- ---------- Verformung im Flug (FlugRegler rechnet, jede Haut liest) ----------
local dehnungen = setmetatable({}, { __mode = "k" })
function O.H.dehnVon(blase) -- f = Laengsachse, k = laengs, q = quer, g/w = Achse und Staerke der Wellen
	local d = dehnungen[blase]
	if not d then
		d = { f = Vector3.zAxis, k = 1, q = 1, g = Vector3.xAxis, w = 0 }
		dehnungen[blase] = d
	end
	return d
end
function O.H.dehnen(d, richtung) -- Faktor fuer die Ausdehnung der Blase in dieser Richtung
	local a, b = richtung:Dot(d.f), richtung:Dot(d.g)
	return math.sqrt(d.q * d.q + (d.k * d.k - d.q * d.q) * a * a) * (1 + d.w * (2 * b * b - 1))
end
function O.H.randWinkel(d, cam) -- Drehung, bei der ein runder Rand genau auf der gestreckten Blase liegt
	return math.atan2(d.f:Dot(cam.RightVector), d.f:Dot(cam.UpVector))
end
local haeute = setmetatable({}, { __mode = "k" })
function O.H.hautMerken(blase, haut) haeute[blase] = haut end
function O.H.hautVon(blase) return haeute[blase] end

-- ---------- Ein Bild zum Zeitpunkt t ----------
local LADUNG = { { 0.13, 0 }, { 0.36, 0.22 }, { 0.46, 0.16 }, { 0.58, 0.32 }, { 1.15, 0.68 }, { 1.7, 1 } }
function O:schritt(t)
	local tl = self.teile
	local kopfCF = tl.kopf.CFrame
	local mund = kopfCF * Vector3.new(0, -tl.kopf.Size.Y * 0.15, -tl.kopf.Size.Z * 0.6)
	local still = t >= T.stopp and t < T.bumm -- Stille vor dem Knall
	local weg = t >= T.sog and t < T.bumm -- alle Blitze auf einen Schlag verschwunden
	local puls = O.puls(t)
	-- Ladung 0..1: steigt bis zum Einsaugen, nach der Entladung faellt sie ab
	local ladung = if t < T.bumm then Buehne.kurve(LADUNG, t) * (1 - stufe(t, T.sog, T.stopp)) else math.exp(-(t - T.bumm) * 1.9) * (1 - stufe(t, 2.6, T.ende))
	local traege = if self.wenig then 4 else 1
	if not self.getan.ton and self.ton.IsLoaded and t < T.sog then -- Ton an die Bewegung angleichen (falls er spaeter geladen hat)
		self.getan.ton = true
		local echt = FlugDaten.overEcht(t)
		if math.abs(self.ton.TimePosition - echt) > 0.04 then self.ton.TimePosition = echt end
	end

	-- Blase
	local d, q = O.blasenform(t)
	if d > 0 then
		if t < T.bumm then self.ab = self.figur.ringMitte.Position end
		local ab = self.ab or self.figur.ringMitte.Position
		self.ab = ab
		local a = math.max(0, t - T.bumm)
		local mitte = ab + self.vorne * (d / 2 + 0.05 + (if t < T.bumm then 0.7 * weich(stufe(t, T.sog, T.stopp)) else 0) + 1.4 * raus(stufe(a, 0, 1.3)))
		mitte = Vector3.new(mitte.X, math.max(mitte.Y, self.boden + d / 2 + 0.4) + math.sin(math.max(0, t - T.rueck) * 3) * 0.18, mitte.Z)
		if t > PULSE[1] and t < T.stopp then mitte += rng:NextUnitVector() * 0.07 * ladung end
		if self.fest then mitte = self.fest end -- Uebergabe: der Flug bestimmt den Ort
		self.mitte = mitte
		self.blase.Size = Vector3.new(d * (1 + q), d * (1 - q), d * (1 + q))
		self.blase.CFrame = CFrame.new(mitte)
		self.innen.Size, self.innen.CFrame = self.blase.Size * 0.97, self.blase.CFrame
		self.innen.Transparency = 1 -- Glas wuerde die Haut verdecken
		self:haut(t, still)
	end
	self.figur.film.Transparency = if t < T.blase then 0.45 else 1
	local kern = self.mitte or mund

	-- Funken an Haenden und Schultern
	for _, e in self.handfunken do e.Rate = if weg then 0 elseif t > T.schlag and t < T.sog then 10 + 60 * ladung elseif t > T.bumm and t < 2.9 then 40 * ladung else 0 end
	for _, e in self.schulterfunken do e.Rate = if weg then 0 elseif t > T.schlag and t < T.sog then 45 * ladung elseif t > T.bumm and t < 2.8 then 25 * ladung else 0 end
	-- 1. kleiner Funke direkt vor dem Mund
	self:einmal("funke", t, T.funke, function()
		blitzAn(self.koerperblitz[1], kern + Vector3.yAxis * 0.75, kern - Vector3.yAxis * 0.6, 0.42, t + 0.07)
		self.handfunken[1]:Emit(7)
	end)
	-- 2. starker Ueberschlag ueber den ganzen Koerper
	self:einmal("schlag", t, T.schlag, function()
		for _, e in self.handfunken do e:Emit(12) end
		for _, e in self.schulterfunken do e:Emit(12) end
		for _, b in self.koerperblitz do b.bis = 0 end
	end)
	for i, z in PULSE do
		self:einmal("puls" .. i, t, z, function()
			for _, e in self.handfunken do e:Emit(5 + 4 * i) end
			for _, e in self.schulterfunken do e:Emit(4 + 4 * i) end
			for _, b in self.koerperblitz do if b.an then blitzAus(b) end b.bis = 0 end
		end)
	end

	-- Blitze am Koerper
	local wege = { { tl.rh, tl.rs }, { tl.lh, tl.ls }, { tl.rs, tl.brust }, { tl.ls, tl.brust }, { tl.rs, tl.ls }, { tl.lh, tl.brust }, { tl.re, tl.kopf }, { tl.le, tl.brust } }
	local schlag = if t >= T.schlag and t < T.schlag + 0.1 then 1 else 0
	local drang = math.max(ladung, schlag, puls)
	for _, b in self.koerperblitz do
		if weg then if b.an then blitzAus(b) end continue end
		if t > b.bis then
			if b.an then
				blitzAus(b)
				b.bis = t + rng:NextNumber(0.01, 0.12) * (1.4 - drang) * (1 - schlag)
			elseif ((t > T.schlag and t < 2.85) or schlag > 0) and rng:NextNumber() < 0.2 + 0.7 * drang then
				local w = wege[rng:NextInteger(1, #wege)]
				local function aussen(p) return p.Position + rng:NextUnitVector() * p.Size.Y * 0.6 end
				blitzAn(b, aussen(w[1]), aussen(w[2]), 0.36 + 0.6 * drang, t + rng:NextNumber(0.03, 0.075) * traege)
			end
		end
	end

	-- Kontrollverlust: Blitze aus der Blase in den Boden
	local fuss = CFrame.new(self.hrp.Position.X, self.boden, self.hrp.Position.Z)
	if t < T.bumm then
		for i, b in self.knallblitz do
			if weg then if b.an then blitzAus(b) end continue end
			if t > b.bis then
				if b.an then blitzAus(b) b.bis = t + rng:NextNumber(0.02, 0.16)
				elseif t > T.verlust and rng:NextNumber() < 0.15 + 0.35 * ladung and i <= 6 then
					local w, r = rng:NextNumber(0, pi2), rng:NextNumber(1.5, 5)
					blitzAn(b, kern - Vector3.yAxis * d * 0.4, Vector3.new(kern.X + math.cos(w) * r, self.boden + 0.05, kern.Z + math.sin(w) * r * 0.7), 0.75, t + rng:NextNumber(0.04, 0.09) * traege)
				end
			end
		end
	end

	-- Luft und Punkte stroemen zur Blase; zum Schluss wird alles auf einmal hineingesaugt
	local zug = 0.75 * weich(stufe(t, 0.5, 1.1)) * (1 - stufe(t, 1.72, 1.84))
	self.sog.CFrame = CFrame.new(kern)
	self.sogfunken.Rate = if t > 0.5 and t < 1.2 then 60 * self.viel elseif t >= 1.2 and t < 1.42 then 330 * self.viel else 0
	self.bodenfunken.Rate = if t > 0.6 and t < 1.6 then 60 * self.viel * (0.3 + ladung) else 0
	self:einmal("leer", t, T.stopp, function() for _, e in { self.sogfunken, self.bodenfunken, self.handfunken[1], self.handfunken[2], self.schulterfunken[1], self.schulterfunken[2] } do e:Clear() end end)
	local eil = stufe(t, 0.55, 1.8) -- wird immer schneller
	for _, b in self.baender do
		b.beam.Enabled = da.luft == true and zug > 0.02 and t < T.stopp
		if b.beam.Enabled then
			local w = b.w - 0.8 * eil - 3.4 * eil * eil
			local r = b.r * (1 - 0.35 * eil) * (1 - 0.85 * weich(stufe(t, 1.7, 1.84)))
			local aussen = kern + Vector3.new(math.cos(w) * r, b.h * (1 - 0.5 * eil), math.sin(w) * r)
			local quer = Vector3.new(-math.sin(w), 0, math.cos(w))
			local rein = (kern - aussen).Unit
			b.a0.CFrame = CFrame.lookAt(aussen, aussen + quer) * CFrame.Angles(0, math.rad(90), 0) -- Achse X zeigt entlang der Kurve
			b.a1.CFrame = CFrame.lookAt(kern, kern + (rein + quer * -0.7).Unit) * CFrame.Angles(0, math.rad(90), 0)
			b.beam.CurveSize0, b.beam.CurveSize1 = r * 0.75, r * 0.35
			b.beam.TextureSpeed = 1.2 + 3 * eil
			b.beam.Transparency = zahlen({ 0, 1 }, { 0.35, 1 - 0.4 * zug }, { 0.85, 1 - 0.65 * zug }, { 1, 1 })
		end
	end
	for i, s in self.stroeme do
		if t > 1.64 and not s.schluss then s.schluss, s.start, s.dauer, s.r, s.lief, s.w = true, 1.65 + i * 0.004, 0.16, s.r * 0.6, false, s.w + 1 s.trail.Enabled = false s.trail:Clear() end
		local x = (t - s.start) / s.dauer
		if x > 0 and x < 1 then
			local r = s.r * (1 - x ^ 2.1)
			local w = s.w - 3.6 * x ^ 1.7
			local p = kern + Vector3.new(math.cos(w) * r, s.h * (1 - x ^ 1.4), math.sin(w) * r)
			local br = 0.12 + 0.4 * (1 - x)
			s.a0.WorldPosition, s.a1.WorldPosition = p + Vector3.yAxis * br, p - Vector3.yAxis * br
			if s.lief then s.trail.Enabled = da.linie == true end
			s.lief = true
		else
			s.trail.Enabled = false
			if x >= 1 and t < 1.3 then s.start, s.w, s.lief, s.dauer = t + 0.03, s.w + 2, false, 0.36 s.trail:Clear() end
		end
	end

	-- Steine: steigen auf, stehen in der Stille, werden weggeschleudert
	local a = t - T.bumm
	for _, st in self.steine do
		local h = weich(stufe(t, st.ab, st.ab + 0.5))
		local sicht = h > 0 and a < 0.7
		st.teil.Transparency = if sicht then (if a > 0.4 then stufe(a, 0.4, 0.7) else 0) else 1
		if sicht then
			local ort = fuss.Position + st.ort + Vector3.yAxis * (st.hoch * h + (if still then 0 else 0.12 * math.sin(t * 17 + st.v)) * h)
			if a > 0 then ort += (st.ort.Unit * 16 + Vector3.yAxis * 7) * raus(math.min(1, a / 0.7)) - Vector3.yAxis * 9 * a * a end
			st.teil.CFrame = CFrame.new(ort) * CFrame.fromAxisAngle(st.dreh, math.min(t, T.sog) * st.v + math.max(0, a) * 9)
		end
	end

	-- Ringe und Risse am Boden
	local f = weich(stufe(t, 0.4, 0.75)) * (if weg then 1 - 0.8 * stufe(t, T.sog, T.stopp) elseif a < 0 then 1 else 1 - stufe(a, 0, 0.25))
	local flacker = if weg or self.wenig then 1 else 0.75 + 0.25 * math.noise(t * 23, 3)
	local dreh = 2 * t + 5 * math.min(t, T.sog) ^ 2
	self.fussring(fuss * CFrame.Angles(0, dreh, 0), 5.2 - 0.9 * eil + 1.8 * puls + 7 * stufe(a, 0, 0.25), f * flacker)
	self.fussring2(fuss * CFrame.new(0, 0.25, 0) * CFrame.Angles(0, -dreh * 1.4, 0), 3.9 - 0.5 * eil, f * 0.6 * flacker)
	local rs = weich(stufe(t, 1.12, 1.3)) * (if a < 0 then 1 - 0.85 * stufe(t, T.sog, T.stopp) else 0)
	self.risse(fuss * CFrame.new(0, 0.05, 0), 2.5 + 8 * raus(stufe(t, 1.12, 1.7)), rs * (0.75 + 0.25 * flacker * math.sin(t * 40)))

	-- Entladung
	if a >= 0 and self.mitte then
		self.knall.CFrame = CFrame.new(self.mitte)
		self:einmal("bumm", t, T.bumm, function()
			self.knall.Size = Vector3.one * 3
			self.blaeschen:Emit(math.floor(34 * self.viel))
			self.lichtpunkte:Emit(math.floor(80 * self.viel))
			self.druck:Emit(math.floor(26 * self.viel))
			for _, b in self.knallblitz do b.bis = 0 end
		end)
		self:einmal("bumm2", t, T.bumm + 0.1, function()
			self.lichtpunkte:Emit(math.floor(40 * self.viel))
			self.druck:Emit(math.floor(14 * self.viel))
		end)
		local bodenmitte = CFrame.new(self.mitte.X, self.boden + 0.05, self.mitte.Z)
		local w1, w2, w3, w4 = stufe(a, 0, 0.6), stufe(a, 0.05, 0.62), stufe(a, 0.13, 0.95), stufe(a, 0.12, 0.85)
		self.bodenwelle(bodenmitte, 4 + 48 * raus(w1), 1.1 * (1 - w1) ^ 1.2)
		self.bodenwelle2(bodenmitte * CFrame.new(0, 0.05, 0), 3 + 34 * raus(w4), if w4 > 0 then 0.7 * (1 - w4) ^ 1.3 else 0)
		self.risse2(CFrame.new(fuss.Position:Lerp(bodenmitte.Position, 0.45)) * CFrame.Angles(0, 1.1, 0), 9 + 17 * raus(stufe(a, 0, 0.16)), (1 - weich(stufe(a, 0.12, 0.95))) * (if self.wenig then 0.5 else 0.85 + 0.15 * math.sin(a * 70)))
		local zurSeite = CFrame.lookAt(self.mitte, self.mitte + self.vorne) * CFrame.Angles(math.rad(90), 0, 0) -- steht senkrecht zur Pusterichtung
		self.ring1(zurSeite * CFrame.Angles(math.rad(8), a * 5, 0), 6 + 17 * raus(w2), if w2 > 0 then (1 - w2) ^ 1.1 else 0)
		self.ring2(CFrame.new(self.mitte) * CFrame.Angles(math.rad(-16), 0, math.rad(12)), 8 + 24 * raus(w3), if w3 > 0 then 0.8 * (1 - w3) ^ 1.3 else 0)
		for i, b in self.knallblitz do
			if t > b.bis then
				if b.an then blitzAus(b) b.bis = t + rng:NextNumber(0.01, 0.05) end
				if a < 0.5 and rng:NextNumber() < 1.2 - a * 2 then
					local r = rng:NextUnitVector()
					if i % 3 == 0 then r = Vector3.new(r.X, -math.abs(r.Y) - 0.4, r.Z).Unit end -- einige schlagen in den Boden
					local von = self.mitte + r * d * 0.48
					local bis = self.mitte + r * (d * 0.5 + rng:NextNumber(4, 12) * (1 - a))
					blitzAn(b, von, Vector3.new(bis.X, math.max(bis.Y, self.boden), bis.Z), 1.9 - 2 * a, t + rng:NextNumber(0.035, 0.08) * traege)
				end
			end
		end
	end
	-- Leuchten: Pulse, Kugel in der Stille, Knall
	local s = if a >= 0 then 1 - stufe(a, 0, 0.32) else 0
	local ball = if a < 0 then stufe(t, 1.78, 1.86) else 0
	local gluehen = math.max(0.5 * s * s, 0.4 * puls, 0) * (if self.wenig then 0.3 else 1)
	self.knall.CFrame = CFrame.new(kern)
	self.kugel.Transparency, self.kugel.Size, self.kugel.CFrame = if ball > 0.3 then 0 else 1, Vector3.one * 0.4, CFrame.new(kern)
	local blick = CFrame.lookAt(kern, workspace.CurrentCamera.CFrame.Position) * CFrame.Angles(math.rad(90), 0, 0) -- Strahlen statt Schild: sitzt genau auf der Kugel
	self.kugelglanz(blick, 4.4 - 1.2 * stufe(t, 1.86, T.bumm), ball)
	self.kugelring(blick * CFrame.Angles(0, t * 12, 0), 1.25, ball)
	self.schein.Enabled = gluehen > 0.01
	local g = if a >= 0 then 12 + 26 * raus(1 - s) else d * (2 + 2.4 * puls)
	self.schein.Size = UDim2.fromScale(g, g)
	self.scheinbild.ImageTransparency = 1 - gluehen
	-- Letzter kleiner Funke springt vom Kopf zur Blase
	if t >= T.letzter and self.mitte then
		self:einmal("letzter", t, T.letzter, function()
			local kopf = kopfCF.Position + Vector3.yAxis * tl.kopf.Size.Y * 0.55
			local ziel = self.mitte + (kopf - self.mitte).Unit * d * 0.49
			blitzAn(self.knallblitz[1], kopf, ziel, 0.5, t + 0.1)
			blitzAn(self.knallblitz[2], kopf, ziel, 0.3, t + 0.06)
			self.schulterfunken[1]:Emit(6)
		end)
		for i = 1, 2 do if self.knallblitz[i].an and t > self.knallblitz[i].bis then blitzAus(self.knallblitz[i]) end end
	end
	self.lichtort.WorldPosition = if a >= 0 and self.mitte then self.mitte else kern + Vector3.yAxis * 0.6 - self.vorne * 0.3
	self.licht.Brightness = (if a >= 0 then 5.5 * math.exp(-a * 7) + 0.5 * ladung else 0.6 * ladung * flacker + 3.6 * puls + 2.2 * math.exp(-math.max(0, t - T.schlag) * 14) * (if t >= T.schlag then 1 else 0) + 1.6 * ball) * (if self.wenig then 0.35 else 1)
	self.licht.Range = if a >= 0 then 34 else 16 + 12 * puls

	-- Gesicht + Haare
	local schreck = math.sin(math.pi * stufe(t, 0.16, 0.46)) + 0.8 * stufe(t, 2.86, 2.96)
	local backen = 0.7 * Buehne.fenster(t, 0.46, 0.56, 1.15, 1.25) * (1 - puls) + weich(stufe(t, 1.72, 1.85)) * (1 - stufe(t, T.bumm, T.bumm + 0.06))
	local muehe = Buehne.fenster(t, 0.5, 0.9, 1.95, 2.02)
	local pust = stufe(t, T.bumm, T.bumm + 0.05) * (1 - stufe(t, 2.35, 2.5))
	self:gesichtSetzen(math.min(1, backen), math.max(muehe * 0.75, pust * 0.7), math.min(1, 0.75 * schreck + 0.35 * Buehne.fenster(t, 1.2, 1.3, 1.7, 1.78)), math.max(pust, 0.4 * backen))
	for i, h in self.haare do
		local z = if weg then 0.1 else ladung + puls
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
	local ball = stufe(t, 1.8, 1.86) * (if t < T.bumm then 1 else 0) -- winzige weissblaue Kugel: ohne Haut
	local fort = (1 - stufe(t, T.ende, T.flug)) * (1 - ball) -- Uebergabe an die normale Blase
	local kraft = (if t < T.bumm then weich(stufe(t, 0.34, 0.75)) else math.exp(-(t - T.bumm) * 1.5)) * fort
	self.rand.ImageColor3 = rgb(235, 245, 255):Lerp(CYAN, weich(stufe(t, T.funke, 0.6))) -- faengt an wie eine ganz normale Blase
	self.film.Rotation = math.sin(t * 1.3) * 14
	self.film.ImageTransparency = 1 - fort
	self.rand.ImageTransparency = 1 - math.clamp((0.35 + 0.65 * kraft) * fort * (0.9 + 0.1 * math.sin(t * 40)), 0, 1)
	if fort <= 0 then self.bb.Enabled = false end
	self.blase.Transparency = if ball > 0 then 1 elseif da.film then fort else 0 -- die einfache Kugel wuerde bei schnellem Wachsen als zweiter Ring neben der Haut stehen
	for i, k in self.kerne do
		local w = t * (9 + i) + i * 2.1
		local x, tiefe = math.cos(w) * 0.2, math.sin(w)
		local pos = UDim2.fromScale(0.5 + x, 0.5 + math.sin(w + i) * 0.13 * (if i == 2 then -1 else 1))
		local g = (0.3 + 0.07 * tiefe) * (if t < T.bumm then 1.35 + 4 * ball else 1)
		pos = pos:Lerp(UDim2.fromScale(0.5, 0.5), ball)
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
			ad.bis = t + (if an then rng:NextNumber(0.03, 0.07) * (if self.wenig then 4 else 1) else rng:NextNumber(0.01, 0.1) + 0.12 * (1 - kraft))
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
	task.delay(3, function() ton:Destroy() end) -- Nachhall
end

-- ---------- Eigener Spieler: mit Kamera (Ablauf in Buehne.eigen) ----------
-- { Zeit, Winkel (0 = von vorn, 90 = von rechts), Abstand, hoch, Blick nach vorn, Blick nach oben, Neigung, Blickfeld }. Seitlich hoechstens 13, dahinter steht eine Laterne
local KAMERA = {
	{ 0, 74, 11.2, 1, 2, -2, 0, 0 }, { 0.3, 66, 8, 0.4, 1.2, -0.8, 0, -4 }, { 0.5, 64, 8.4, 0, 1.1, -1, 0, -4 }, { 0.62, 63, 7.6, -0.3, 1.1, -0.9, 1, -5 }, { 0.84, 61, 7, -0.6, 1.1, -0.8, -1.5, -6 }, { 1.07, 58, 6.6, -0.9, 1.1, -0.8, 2, -6 },
	{ 1.4, 52, 11.5, -1.3, 1.4, 0.2, 6, 2 }, { 1.7, 58, 11, -1.2, 1.8, 0.4, 6, 0 }, { 1.88, 66, 5.4, 0.3, 1.6, 0.05, 3, -11 }, { 2, 68, 5, 0.3, 1.7, 0.1, 1, -13 },
	{ 2.12, 62, 21, -1.9, 4.5, 4.2, -3, 16 }, { 2.5, 74, 20, -1.9, 4.5, 4.4, -1, 12 }, { 2.95, 92, 18, -1.4, 4.4, 2.8, 2, 8 }, { 3.2, 102, 16.5, -0.4, 4.2, 1.2, 2, 4 },
}
function O.eigen(o)
	return Buehne.eigen(o, {
		art = "overcharge", modul = O, knall = T.bumm, ende = T.ende, flug = T.flug, textAb = T.bumm + 0.12, kamera = KAMERA, ruhe = { 0, 72, 17, -1, 4, 2, 0, 6 }, uhr = O.uhr, eng = true, halt = 0.5,
		impact = { rgb(225, 248, 255), rgb(8, 26, 88) }, torWeg = { 0.2, 0.5 }, hudAb = 0.02, flugKamera = { 22, 8, 10 },
		leise = function(t) return 1 - 0.75 * Buehne.fenster(t, 0.3, 0.9, 2.6, 3.2) end,
		wackeln = function(t)
			local sturm = if o.sturm then o.sturm.wack else 0
			if t >= T.bumm then return math.min(0.9, 0.7 * math.exp(-(t - T.bumm) * 5) + 0.4 * sturm) end
			if t >= T.sog then return 0.03 * (1 - stufe(t, T.sog, T.stopp)) end
			return sturm + 0.1 * O.puls(t) + 0.055 * stufe(t, T.verlust - 0.1, 1.6)
		end,
		start = function(e, _, lauf)
			o.blase.Color = CYAN
			local E = FlugDaten.overEcht
			o.sturm = Unwetter.neu({ hrp = o.figur.hrp, head = e.teile.kopf, cam = o.cam, ordner = o.ordner, start = lauf.start, mitte = function() return e.mitte, e.blase.Size.Y end },
				{ puls = { E(PULSE[1]), E(PULSE[2]), E(PULSE[3]) }, verlust = E(T.verlust), sog = E(T.sog), stopp = E(T.stopp), bumm = E(T.bumm), ende = E(T.ende), flug = E(T.flug) })
		end, -- bleibt im Flug blau (Haut: FlugHaut.lua)
		stimmung = function(t, _, farbe, licht) -- Umgebung wird dunkler, jeder Puls taucht sie kurz in Blau
			local a = t - T.bumm
			local dunkel = if a < 0 then 0.75 * weich(stufe(t, 0.4, 1.2)) + 1.2 * weich(stufe(t, T.sog, T.stopp)) else 1.3 - weich(stufe(a, 0.25, 0.95))
			local puls = O.puls(t) + (if t >= T.schlag and a < 0 then 0.7 * math.exp(-(t - T.schlag) * 14) else 0)
			dunkel *= 0.35 -- das echte Licht macht Unwetter dunkel
			farbe.Brightness = -0.14 * dunkel + 0.07 * puls * licht + (if a < 0 then 0 else 0.2 * math.exp(-a * 12) * licht)
			farbe.Contrast, farbe.Saturation = 0.08 * dunkel, -0.22 * dunkel
			farbe.TintColor = rgb(255, 255, 255):Lerp(rgb(205, 232, 255), math.min(1, dunkel)):Lerp(rgb(110, 185, 255), math.min(0.75, puls * 0.8 * licht))
		end,
		flugBild = function(e, _, pos)
			e.blase.Size = Vector3.one * O.GROESSE
			e.blase.CFrame = CFrame.new(pos)
			e.innen.Size, e.innen.CFrame, e.innen.Transparency = e.blase.Size * 0.97, e.blase.CFrame, 1
		end,
	})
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
function O.laden() task.spawn(Unwetter.laden) O.H.vorladen(BILD, da, TON) end

return O
