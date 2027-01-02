-- Bubble Safari: BUBBLE TORNADO (ModuleScript). Seltene Spezialanimation beim Pusten (2 %, D.TORNADO_CHANCE, wird am Server gezogen). Rein optisch.
-- Koerperbewegung: PusteFigur (Art "tornado"). Hier: kleine Seifenblasen auf Spiralbahnen, Luftbaender, Bodenring, Verschmelzung, grosse Schillerblase, Ton und beim eigenen Spieler die Kamera.
-- Laeuft nur lokal. Eigener Spieler: Tornado.eigen(o) (wartet, gibt blase, innen, position zurueck). Mitspieler: Tornado.neu(o) + :schritt(t) + :weg().
-- Die Schillerhaut (Tornado.haut) haengt an der Blase, folgt ihr durch Flug und Landung und verschwindet mit ihr. Attribut "Sicht" (0..1) an der Blase macht sie blasser.
-- Texturen: UI/tornado_bauen.py, Tonspur: UI/spezialton.py, Kamera und Regie: Buehne. Alle Zeiten in Sekunden ab lauf.start und passend zur Tonspur (nicht einzeln verschieben!).
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Buehne = require(script.Parent:WaitForChild("Buehne"))
local Overcharge = require(script.Parent:WaitForChild("Overcharge"))
local H = Overcharge.H
local stufe, weich, raus, zahlen, neu, teil, funken = H.stufe, H.weich, H.raus, H.zahlen, H.neu, H.teil, H.funken
local W = {}
W.__index = W
W.GROESSE = 9 -- Durchmesser der Blase (normal im Flug 7)
local T = { neugier = 0.08, wirbel = 0.6, natur = 1.3, auge = 2.2, still = 2.66, sog = 3.05, druck = 3.34, knall = 3.4, aus = 3.62, landen = 3.72, letzte = 3.96, ende = 4, flug = 4.75 }
W.T = T
local HOCH, R_UNTEN, R_OBEN = 14.5, 2, 7.8 -- Tornado: Hoehe und Radius unten/oben
local VOLL = 6.4 -- Durchmesser der grossen Blase vor dem Schlussimpuls
local A = Overcharge.BILD
local BILD = {
	glanz = A.glanz, linie = A.linie, welle = A.welle, strich = A.strich,
	haut1 = "rbxassetid://114209621293905", haut2 = "rbxassetid://92804481107276", glanzlicht = "rbxassetid://88230715213330",
	mini1 = "rbxassetid://108681646672773", mini2 = "rbxassetid://125773162858354", mini3 = "rbxassetid://73802148377709",
	band = "rbxassetid://109272198664007", bodenring = "rbxassetid://104813007748849", regenring = "rbxassetid://113616366155275", wirbel = "rbxassetid://76849346975178", lichtnetz = "rbxassetid://75681113544746",
}
local da = {} -- [name] = true: Bild ist geladen (Strahlen ohne Bild waeren weisse Flaechen)
local TON = "rbxassetid://102341710212129"
local function rgb(r, g, b) return Color3.fromRGB(r, g, b) end
local WEISS, CYAN, PINK, LILA, GOLD = rgb(255, 255, 255), rgb(90, 235, 255), rgb(255, 120, 215), rgb(185, 125, 255), rgb(255, 215, 110)
local FARBEN = { CYAN, PINK, LILA, GOLD }
local rng = Random.new()
local pi2 = math.pi * 2
local FLACH = Overcharge.FLACH
local function farbkreis(x) -- wechselt weich zwischen Cyan, Pink, Lila und Gold
	x = x % 4
	local i = math.floor(x)
	return FARBEN[i + 1]:Lerp(FARBEN[(i + 1) % 4 + 1], weich(x - i))
end
-- Winkel w um die Hochachse, + = nach links wie bei der Figur
local function kreis(w, r, y) return Vector3.new(math.cos(w) * r, y, -math.sin(w) * r) end

-- ---------- Bausteine ----------
local function strahl(eltern, bild, props)
	local a0, a1 = neu("Attachment", { Parent = eltern }), neu("Attachment", { Parent = eltern })
	local b = neu("Beam", { Attachment0 = a0, Attachment1 = a1, Texture = BILD[bild], TextureMode = Enum.TextureMode.Stretch, TextureLength = 1, TextureSpeed = 0, FaceCamera = true, Segments = 1,
		LightEmission = 0.6, LightInfluence = 0, Enabled = false })
	for k, v in props or {} do b[k] = v end
	b.Parent = eltern
	return { a0 = a0, a1 = a1, b = b, bild = bild, s = -1, d = -1, an = false }
end
local function an(o, sicht) -- Deckkraft 0..1; schreibt nur bei Aenderung
	local soll = sicht > 0.01 and da[o.bild] == true
	if soll ~= o.an then o.an, o.b.Enabled = soll, soll end
	if soll and math.abs(o.s - sicht) > 0.02 then
		o.s = sicht
		o.b.Transparency = NumberSequence.new(1 - math.clamp(sicht, 0, 1))
	end
	return soll
end
-- Bild, das immer zur Kamera schaut; achse = Richtung nach oben im Bild, breit = Breite zu Hoehe
local function zeig(o, ort, d, sicht, achse, breit)
	if not an(o, if d > 0.02 then sicht else 0) then return end
	local h = achse * (d / 2)
	o.a0.Position, o.a1.Position = ort + h, ort - h
	local b = d * (breit or 1)
	if math.abs(b - o.d) > 0.01 * o.d or o.d < 0 then
		o.d = b
		o.b.Width0, o.b.Width1 = b, b
	end
end
-- Flache Scheibe in der XZ-Ebene von cf
local function leg(o, cf, d, sicht, farbe)
	if not an(o, if d > 0.02 then sicht else 0) then return end
	o.a0.CFrame, o.a1.CFrame = cf * CFrame.new(-d / 2, 0, 0) * FLACH, cf * CFrame.new(d / 2, 0, 0) * FLACH
	o.b.Width0, o.b.Width1 = d, d
	if farbe then o.b.Color = ColorSequence.new(farbe) end
end
local SCHEIBE = { FaceCamera = false }
local function spur(eltern, f1, f2, dauer, breite) -- Lichtspur hinter einem bewegten Punkt
	local a0, a1 = neu("Attachment", { Parent = eltern }), neu("Attachment", { Parent = eltern })
	return { a0 = a0, a1 = a1, br = breite, trail = neu("Trail", { Attachment0 = a0, Attachment1 = a1, Texture = BILD.linie, TextureMode = Enum.TextureMode.Stretch, Lifetime = dauer, MinLength = 0.02, FaceCamera = true, LightEmission = 0.8, LightInfluence = 0, Brightness = 2,
		Color = ColorSequence.new(f1, f2), Transparency = zahlen({ 0, 0.05 }, { 1, 1 }), WidthScale = zahlen({ 0, 1 }, { 1, 0.1 }), Enabled = false, Parent = eltern }) }
end

-- ---------- Schillerhaut der grossen Blase ----------
local S = {}
S.__index = S
function W.haut(blase)
	local ordner = neu("Folder", { Name = "Schillerhaut" })
	local self = setmetatable({ blase = blase, ordner = ordner, form = Vector3.one, auf = 1, sicht = 1, uhr = rng:NextNumber(0, 20), hell = 0 }, S)
	self.dehn = H.dehnVon(blase)
	H.hautMerken(blase, self)
	self.nabe = teil(ordner, { Name = "Nabe" })
	local n = self.nabe
	self.hinten = strahl(n, "haut2", { LightEmission = 0.1, Brightness = 1, ZOffset = -0.5 }) -- Rueckwand: gibt der Kugel Tiefe
	self.lage1 = strahl(n, "haut1", { LightEmission = 0.12, Brightness = 1.2, ZOffset = 0.1 })
	self.lage2 = strahl(n, "haut2", { LightEmission = 0.25, Brightness = 1.25, ZOffset = 0.15 })
	self.licht = strahl(n, "glanzlicht", { LightEmission = 0.8, Brightness = 1.6, ZOffset = 0.2 })
	self.schein = strahl(n, "glanz", { LightEmission = 1, Brightness = 1.2, ZOffset = -0.6 })
	ordner.Parent = blase
	-- Sofort nachruecken, sobald ein anderes Skript die Blase bewegt
	blase:GetPropertyChangedSignal("CFrame"):Connect(function() self:folgen() end)
	self.verb = RunService.RenderStepped:Connect(function(dt)
		if not blase.Parent or not ordner.Parent then self.verb:Disconnect() return end
		self:schritt(math.min(dt, 0.1))
	end)
	return self
end
function S:folgen()
	local p = self.blase.Position
	if p == self.ort then return end
	self.ort = p
	self.nabe.CFrame = CFrame.new(p)
end
function S:schritt(dt)
	self:folgen()
	self.uhr += dt
	local u = self.uhr
	local cam = workspace.CurrentCamera.CFrame
	self.sicht += ((self.blase:GetAttribute("Sicht") or 1) - self.sicht) * math.min(1, dt * 5)
	local gr = self.blase.Size
	local r = math.min(gr.X, gr.Y, gr.Z) / 2
	local s = if r > 0.05 then self.sicht * self.auf else 0
	local zurKamera = cam.Position - self.ort
	local weit = math.max(zurKamera.Magnitude, r + 0.5)
	local vor = math.min(r + 0.05, weit - 0.3)
	local d = 2 * (weit - vor) * math.tan(math.asin(math.min(0.95, r / weit))) -- trifft genau den Kugelrand
	local ort = zurKamera.Unit * vor
	local f = self.form * gr / (2 * r + 0.001) -- auch das Quetschen beim Landen
	local dehn = self.dehn
	-- Bild um w gedreht zeigen; Hoehe und Breite folgen der Verformung der Kugel
	local function lage(o, wo, w, g, sicht)
		local oben = cam.UpVector * math.cos(w) + cam.RightVector * math.sin(w)
		local quer = cam.RightVector * math.cos(w) - cam.UpVector * math.sin(w)
		local h, b = (oben * f).Magnitude * H.dehnen(dehn, oben), (quer * f).Magnitude * H.dehnen(dehn, quer)
		zeig(o, wo, g * h, sicht, oben, b / h)
	end
	local tint = Color3.fromHSV(u * 0.11 % 1, 0.22, 1)
	self.lage1.b.Color, self.lage2.b.Color = ColorSequence.new(tint, Color3.fromHSV((u * 0.11 + 0.35) % 1, 0.22, 1)), ColorSequence.new(Color3.fromHSV((u * 0.09 + 0.6) % 1, 0.25, 1), tint)
	lage(self.hinten, -zurKamera.Unit * r * 0.3, -u * 0.5, 2 * r * 0.99, 0.45 * s)
	lage(self.lage1, ort, u * 0.42 + 0.3 * math.sin(u * 0.9), d, 0.9 * s)
	lage(self.lage2, ort, -u * 0.3 + 0.25 * math.sin(u * 1.3), d, (0.5 + 0.2 * math.sin(u * 1.7)) * s)
	lage(self.licht, ort, 0.05 * math.sin(u * 1.1), d, 0.95 * s)
	zeig(self.schein, Vector3.zero, r * (3.4 + self.hell), math.min(0.5, 0.08 + 0.42 * self.hell) * s, cam.UpVector)
	self.blase.Transparency = if da.haut1 and da.glanzlicht then 1 else 0 -- die Haut ersetzt die einfache Kugel
end

-- ---------- Aufbau ----------
-- o = { figur = PusteFigur, blase = Part, innen = Part, ordner = Instance, eigen = bool }
function W.neu(o)
	local char, hrp = o.figur.char, o.figur.hrp
	local self = setmetatable({ figur = o.figur, char = char, hrp = hrp, blase = o.blase, innen = o.innen, eigen = o.eigen == true, getan = {}, tLetzt = 0, phi = 0, menge = 0, D = 0.1, q = Vector3.zero, qv = Vector3.zero, puls = 0 }, W)
	self.ordner = neu("Folder", { Name = "Tornado", Parent = o.ordner or workspace })
	self.vorne, self.rechts = hrp.CFrame.LookVector, hrp.CFrame.RightVector
	local kopf = char:FindFirstChild("Head") or hrp
	self.kopf = kopf
	local hum = char:FindFirstChildOfClass("Humanoid")
	local r15 = char:FindFirstChild("UpperTorso") ~= nil
	self.basis = hrp.Position + Vector3.yAxis * (kopf.Position.Y - hrp.Position.Y) -- ruhiger Punkt am Kopf; alle Orte sind relativ dazu
	self.boden = hrp.Position.Y - hrp.Size.Y / 2 - (if r15 and hum then hum.HipHeight else 2) + 0.12 - self.basis.Y
	self.halter = teil(self.ordner, { Name = "Halter", CFrame = CFrame.new(self.basis) })
	local h = self.halter
	local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	local viel = if self.eigen then (if touch then 0.65 else 1) else (if touch then 0.5 else 0.8)
	local fern = if self.eigen then 1 else 1.25 -- Mitspieler stehen weiter weg, ohne Abdunkelung: Blasen groesser und kraeftiger
	self.viel = viel
	self.galaxie = W.haut(o.blase) -- Name wie bei Cosmic: gehoert zur Blase und bleibt bis zu ihrem Ende
	self.galaxie.auf = 0
	self.wVorne = math.atan2(-self.vorne.Z, self.vorne.X)

	-- Kleine Seifenblasen: jede mit eigener Bahn, Groesse, Farbe und eigenem Tempo
	self.blasen, self.baelle, self.ballCF = {}, {}, {}
	local n = math.floor(172 * viel)
	local letzte = math.floor(15 * viel) -- kommen ganz zum Schluss gleichzeitig an
	for i = 1, n do
		local frueh = i <= 12
		local u = if frueh then rng:NextNumber(0.05, 0.4) else ((i - 12) / (n - 12)) -- Hoehe im Tornado
		local spirale = i % 3 + 1
		local b = {
			u = u, spur = ({ 0.45, 0.78, 1 })[spirale] * rng:NextNumber(0.9, 1.1), v = ({ 1.3, 1, 0.76 })[spirale] * rng:NextNumber(0.88, 1.14), w = i * 2.4 + rng:NextNumber(-0.3, 0.3),
			gr = fern * (0.36 + 0.62 * u) * rng:NextNumber(0.65, 1.35) * (if i % 11 == 0 then 1.5 else 1), g = if frueh then 0.05 + i * 0.03 else (if u < 0.35 then rng:NextNumber(0.7, 1.2) else rng:NextNumber(1.05, 1.55)), -- Geburt
			p1 = rng:NextNumber(0, 6), p2 = rng:NextNumber(0, 6), f1 = rng:NextNumber(1.6, 3.6), f2 = rng:NextNumber(1.2, 2.8), wackel = rng:NextNumber(0.15, 0.5), sicht = rng:NextNumber(0.72, 1),
		}
		b.bild = strahl(h, "mini" .. rng:NextInteger(1, 3), { LightEmission = rng:NextNumber(0.4, 0.75) * (if self.eigen then 1 else 0.4), Brightness = 1.9 * fern, Color = ColorSequence.new(WEISS:Lerp(FARBEN[i % 4 + 1], rng:NextNumber(0, 0.45))) })
		-- Einsaugen: alle fliegen zugleich los, unten kommt zuerst an, zum Schluss die Spitze; die letzten treffen gleichzeitig ein
		if i > n - letzte then b.ankunft, b.los = T.druck, T.sog + rng:NextNumber(0, 0.03)
		else
			b.ankunft = 3.16 + 0.15 * u + rng:NextNumber(-0.02, 0.02)
			b.los = T.sog + rng:NextNumber(0, 0.03) -- alle zugleich
		end
		b.extra = rng:NextNumber(2.2, 3.6)
		b.kraft = b.gr ^ 2
		if frueh then
			local r = rng:NextUnitVector()
			b.frei = if i % 2 == 0 then Vector3.new(r.X * 0.9, rng:NextNumber(1, 2.4), r.Z * 0.9) else Vector3.new(r.X, 0.15 + r.Y * 0.3, r.Z).Unit * rng:NextNumber(1.4, 2.6)
			b.mit, b.fertig = 0.58 + i * 0.02, 1.05 + i * 0.03
			b.gr = rng:NextNumber(0.28, 0.55)
		elseif i <= n - letzte and rng:NextNumber() < 0.11 then
			b.platz = rng:NextNumber(math.max(1.4, b.g + 0.2), 2.6) -- platzt unterwegs
		end
		self.blasen[i] = b
		if i == 1 then -- die neugierige Blase vor dem Gesicht
			b.gr, b.neugier, b.g, b.u, b.spur, b.sicht, b.fertig = 0.66, true, 0.08, 0.32, 0.6, 1, 1.4
		end
		-- Echte Kugeln fuer den Vordergrund
		if #self.baelle < 34 * viel and (frueh or i % 4 == 0) then
			local ball = teil(self.ordner, { Name = "Kugel", Shape = Enum.PartType.Ball, Material = Enum.Material.ForceField, Color = FARBEN[i % 4 + 1]:Lerp(WEISS, 0.4), Transparency = 1 })
			table.insert(self.baelle, ball)
			table.insert(self.ballCF, CFrame.new(self.basis))
			b.ball, b.ballNr = ball, #self.baelle
		end
	end
	self.gesamt = 0
	for _, b in self.blasen do if not b.platz then self.gesamt += b.kraft end end
	-- Uebrig gebliebene Blaeschen nach dem Schlussimpuls: kreisen um den Kopf, die letzte platzt genau vor der Nase
	local reste = math.ceil(10 * viel)
	for i = 1, reste do
		table.insert(self.blasen, { rest = true, nase = i == 1, g = T.knall + 0.06 + i * 0.012, platz = if i == 1 then T.letzte else 3.66 + i / reste * 0.32, gr = if i == 1 then 0.55 else rng:NextNumber(0.28, 0.6), sicht = 1,
			w = -(4.5 + rng:NextNumber(0, 2.4)), r = rng:NextNumber(1.5, 2.3), y = rng:NextNumber(-0.3, 1.1), p1 = rng:NextNumber(0, 6), bild = strahl(h, "mini" .. i % 3 + 1, { LightEmission = 0.5, Brightness = 1.35 }) })
	end
	-- Blaetter
	self.blaetter = {}
	for i = 1, math.ceil(12 * viel) do
		self.blaetter[i] = { teil = neu("WedgePart", { Name = "Blatt", Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false, Material = Enum.Material.SmoothPlastic, Transparency = 1, Size = Vector3.new(0.06, rng:NextNumber(0.22, 0.36), rng:NextNumber(0.34, 0.55)),
			Color = ({ rgb(120, 205, 80), rgb(80, 170, 70), rgb(235, 190, 70), rgb(245, 140, 170) })[i % 4 + 1], Parent = self.ordner }), u = rng:NextNumber(0.05, 0.75), spur = rng:NextNumber(0.6, 1.15), w = i * 2.4, v = rng:NextNumber(0.8, 1.25), ab = 1.05 + i * 0.05, d1 = rng:NextNumber(4, 10), d2 = rng:NextNumber(3, 8) }
	end
	self.wenig = Buehne.wenigBlitz()

	-- Weiter entfernte Blaeschen: Teilchen, die fest an drei drehenden Zylindern haengen
	self.wolken = {}
	for i = 1, 3 do
		local r = ({ 3.2, 4.9, 6.8 })[i]
		local p = teil(self.ordner, { Name = "Wolke", Size = Vector3.new(r * 2, 4.4, r * 2) })
		local e = funken(p, { Texture = BILD["mini" .. i], Shape = Enum.ParticleEmitterShape.Cylinder, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface, LockedToPart = true, LightEmission = 0.5, Color = ColorSequence.new(WEISS), Speed = NumberRange.new(0.3, 1.2), Lifetime = NumberRange.new(0.5, 0.85),
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.15, 0.24 + 0.07 * i, 0.14), NumberSequenceKeypoint.new(0.9, 0.26 + 0.07 * i, 0.14), NumberSequenceKeypoint.new(1, 0) }) })
		self.wolken[i] = { teil = p, e = e, y = self.boden + 2.4 + (i - 1) * 4.6, v = ({ 1.15, 0.95, 0.8 })[i], w = 0, ab = 0.85 + i * 0.2 }
	end

	-- Schillernde Luftbaender: geschwungene Spiralen aus mehreren Stuecken
	self.baender = {}
	for i = 1, (if viel >= 1 then 4 else 3) do
		local band = { w = i * pi2 / (if viel >= 1 then 4 else 3), v = ({ 0.92, 1.08, 0.84, 1 })[i], spur = ({ 1, 0.66, 0.92, 0.5 })[i], wind = ({ 5.2, 6.6, 4.6, 7 })[i], s = {}, p = {} }
		for k = 1, 5 do
			band.s[k] = strahl(h, "band", { TextureSpeed = 0.9, Segments = 14, LightEmission = 0.55, Brightness = 1.3 })
		end
		self.baender[i] = band
	end

	-- Boden: Schillerring, Luftwirbel in mehreren Hoehen, Lichtnetz, Staub
	self.ring1, self.ring2 = strahl(h, "bodenring", { FaceCamera = false, Brightness = 2.2, LightEmission = 0.8 }), strahl(h, "bodenring", { FaceCamera = false, Brightness = 1.8, LightEmission = 0.8 })
	self.wirbel = {}
	for i = 1, 4 do self.wirbel[i] = strahl(h, "wirbel", { FaceCamera = false, Brightness = 1.5, LightEmission = 0.7 }) end
	self.netze = { strahl(h, "lichtnetz", SCHEIBE), strahl(h, "lichtnetz", SCHEIBE) }
	self.staubteil = teil(self.ordner, { Size = Vector3.new(6, 0.3, 6) })
	local staub = { Shape = Enum.ParticleEmitterShape.Cylinder, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface, LockedToPart = true, EmissionDirection = Enum.NormalId.Top, SpreadAngle = Vector2.new(30, 30) }
	self.staub = funken(self.staubteil, staub)
	self.staub.Texture, self.staub.LightEmission, self.staub.LightInfluence, self.staub.Color = "rbxasset://textures/particles/smoke_main.dds", 0, 0.6, ColorSequence.new(rgb(240, 222, 196))
	self.staub.Size, self.staub.Transparency, self.staub.Lifetime, self.staub.Speed, self.staub.RotSpeed = zahlen({ 0, 0.5 }, { 1, 1.7 }), zahlen({ 0, 1 }, { 0.2, 0.72 }, { 1, 1 }), NumberRange.new(0.45, 0.8), NumberRange.new(0.6, 1.8), NumberRange.new(-60, 60)
	self.lichtstaub = funken(self.staubteil, staub)
	self.lichtstaub.Color, self.lichtstaub.Size, self.lichtstaub.Lifetime, self.lichtstaub.Speed = ColorSequence.new(rgb(200, 250, 255), rgb(255, 180, 235)), zahlen({ 0, 0 }, { 0.2, 0.26 }, { 1, 0 }), NumberRange.new(0.5, 1), NumberRange.new(1.5, 5)
	-- Farbige Lichter, die um die Figur wandern
	self.lampen = {}
	for i = 1, 3 do
		local a = neu("Attachment", { Parent = h })
		self.lampen[i] = { a = a, l = neu("PointLight", { Color = ({ CYAN, PINK, GOLD })[i], Range = 11, Brightness = 0, Shadows = false, Parent = a }) }
	end
	self.kernlicht = neu("Attachment", { Parent = h })
	self.kernlampe = neu("PointLight", { Color = rgb(225, 240, 255), Range = 18, Brightness = 0, Parent = self.kernlicht })

	-- Tropfen beim Platzen + Lichtimpulse beim Verschmelzen (reihum benutzt)
	self.tropfen, self.impulse, self.tNr, self.iNr = {}, {}, 0, 0
	for i = 1, 5 do
		local a = neu("Attachment", { Parent = h })
		self.tropfen[i] = { a = a, e = funken(a, { Speed = NumberRange.new(3, 8), SpreadAngle = Vector2.new(180, 180), Drag = 3, Acceleration = Vector3.new(0, -14, 0), Lifetime = NumberRange.new(0.25, 0.5), Size = zahlen({ 0, 0.2 }, { 0.5, 0.13 }, { 1, 0 }), Color = ColorSequence.new(WEISS, FARBEN[i % 4 + 1]) }) }
	end
	for i = 1, math.ceil(14 * viel) do self.impulse[i] = { bild = strahl(h, "glanz", { LightEmission = 0.8, Brightness = 1.2, ZOffset = 0.6, Color = ColorSequence.new(FARBEN[i % 4 + 1]:Lerp(WEISS, 0.15)) }), ab = -9, ort = Vector3.zero, d = 1 } end

	-- Schlussimpuls
	self.wellen = {}
	for i, w in { { 0, 0, 0, 0.62 }, { 0.05, 74, 14, 0.66 }, { 0.1, -52, 48, 0.72 } } do
		self.wellen[i] = { bild = strahl(h, "regenring", { FaceCamera = false, Brightness = 1.8, LightEmission = 0.6 }), ab = w[1], cf = CFrame.lookAt(Vector3.zero, self.vorne) * CFrame.Angles(math.rad(w[2]), 0, math.rad(w[3])), dauer = w[4] }
	end
	self.bodenwelle, self.bodenwelle2 = strahl(h, "regenring", { FaceCamera = false, Brightness = 1.8, LightEmission = 0.6 }), strahl(h, "welle", { FaceCamera = false, Brightness = 1.5, LightEmission = 0.9 })
	self.blitz = strahl(h, "glanz", { LightEmission = 1, Brightness = 2.5, ZOffset = 1 })
	self.knall = teil(self.ordner)
	self.spritzer = {}
	for i = 1, 3 do
		self.spritzer[i] = funken(self.knall, { Texture = BILD["mini" .. i], LightEmission = 0.5, Color = ColorSequence.new(WEISS), Shape = Enum.ParticleEmitterShape.Sphere, Speed = NumberRange.new(16, 38), Drag = 4, Acceleration = Vector3.new(0, 3, 0), Lifetime = NumberRange.new(0.5, 1.25),
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.2), NumberSequenceKeypoint.new(0.15, 0.6, 0.35), NumberSequenceKeypoint.new(0.95, 0.65, 0.35), NumberSequenceKeypoint.new(1, 0) }) })
	end
	self.glitzer = funken(self.knall, { Shape = Enum.ParticleEmitterShape.Sphere, Speed = NumberRange.new(18, 50), Drag = 4, Lifetime = NumberRange.new(0.4, 1.1), Size = zahlen({ 0, 0.5 }, { 0.3, 0.26 }, { 1, 0 }), Color = ColorSequence.new(WEISS, rgb(255, 170, 235)) })
	self.lichtspuren = {}
	for i = 1, math.ceil(8 * viel) do
		local f = FARBEN[i % 4 + 1]
		local s = spur(h, WEISS:Lerp(f, 0.3), f, 0.3, 0.34)
		s.w, s.neig, s.dreh, s.weit = i / math.ceil(8 * viel) * pi2, rng:NextNumber(-0.5, 0.9), (if i % 2 == 0 then 1 else -1) * rng:NextNumber(1.6, 2.6), rng:NextNumber(8, 13)
		self.lichtspuren[i] = s
	end
	-- Spur der neugierigen Blase
	self.neuspur = spur(h, rgb(220, 250, 255), PINK, 0.22, 0.13)

	self.ton = neu("Sound", { SoundId = TON, Volume = if self.eigen then 0.9 else 0.55, RollOffMode = Enum.RollOffMode.InverseTapered, RollOffMinDistance = 25, RollOffMaxDistance = 170, Parent = if self.eigen then game:GetService("Players").LocalPlayer:WaitForChild("PlayerGui") else hrp }) -- eigener Ton ohne Richtung, sonst springt er im Kopfhoerer ganz auf ein Ohr
	self.ton:Play()
	self.gesicht = kopf:FindFirstChildOfClass("FaceControls")
	self.haare = {}
	for _, a in char:GetChildren() do
		local g = a:IsA("Accessory") and a:FindFirstChild("Handle")
		local w = g and g:FindFirstChild("AccessoryWeld")
		if w and w:IsA("Weld") and w.Part1 == kopf then table.insert(self.haare, { w = w, c = w.C0 }) end
	end
	return self
end
W.einmal, W.gesichtSetzen = Overcharge.einmal, Overcharge.gesichtSetzen

-- ---------- Bahnen ----------
local function tempo(t) -- Drehtempo in rad/s: beschleunigt, steht mitten in der Luft still, laeuft beim Einsaugen rueckwaerts
	local v = 1.2 * weich(stufe(t, 0.5, 0.75)) + 3.6 * weich(stufe(t, 0.7, 1.3)) + 5.4 * weich(stufe(t, 1.25, 1.8))
	return v * (1 - weich(stufe(t, T.still - 0.03, T.still + 0.03))) - 7 * weich(stufe(t, T.sog, T.sog + 0.12)) * (1 - stufe(t, T.druck, T.knall))
end
local function uhr(t) -- so schnell laeuft die Zeit fuer die Effekte: beim Stillstand fast gar nicht
	return if t > T.still and t < T.sog then 0.012 else 1
end
local function hoehe(t) return 0.24 + 0.76 * raus(stufe(t, 1.28, 1.66)) end -- waechst ploetzlich zur vollen Hoehe
-- Punkt auf dem Trichter; auf 0..1 = wie weit schon nach aussen gewandert, z = Uhr der Effekte
function W:trichter(u, spirale, w, z, auf)
	local r = (R_UNTEN + (R_OBEN - R_UNTEN) * u ^ 0.85) * spirale * auf
	return kreis(w, r, self.boden + 0.45 + u * HOCH) + Vector3.new(math.sin(z * 1.9 + u * 2.4) * 0.8 * u, 0, math.cos(z * 1.5 + u * 2) * 0.8 * u) -- der ganze Tornado schwankt nach oben hin
end
-- Zieht einen Punkt auf einer Spirale gegen die Drehrichtung zur grossen Blase; x = 1 liegt genau auf ihrer Haut
function W:einsaugen(p, x, extra)
	local rel = p - self.kern
	local weit = rel.Magnitude
	local rand = math.clamp(self.D * 0.46 / math.max(weit, 0.1), 0, 1)
	local w = -extra * x * x
	local c, s = math.cos(w), math.sin(w)
	local fh, fv = 1 - (1 - rand) * x ^ 2.1, 1 - (1 - rand) * x ^ 1.7
	return self.kern + Vector3.new((rel.X * c + rel.Z * s) * fh, rel.Y * fv, (rel.Z * c - rel.X * s) * fh)
end
function W:tropfenBei(ort, n)
	self.tNr = self.tNr % #self.tropfen + 1
	local d = self.tropfen[self.tNr]
	d.a.Position = ort
	d.e:Emit(n)
end
-- Die neugierige Blase: vor dem Gesicht, nach links, nach rechts, blitzschnell hinter den Kopf, dann laeuft sie im Kreis voraus. Winkel zur Blickrichtung in Grad (+ = links)
local NEUGIER = { { 0.1, 0 }, { 0.19, 0 }, { 0.31, 38 }, { 0.35, 36 }, { 0.44, -40 }, { 0.47, -43 }, { 0.54, -178 }, { 0.68, -188 }, { 0.8, -172 }, { 1.02, -84 }, { 1.2, 4 }, { 1.4, 130 } }

-- ---------- Ein Bild zum Zeitpunkt t ----------
function W:schritt(t)
	local dt = math.clamp(t - self.tLetzt, 0, 0.1)
	self.tLetzt = t
	local cam = workspace.CurrentCamera.CFrame
	local oben = cam.UpVector
	local viel = self.viel
	if not self.getan.ton and self.ton.IsLoaded and t < T.still then -- Ton an die Bewegung angleichen (falls er spaeter geladen hat)
		self.getan.ton = true
		if math.abs(self.ton.TimePosition - t) > 0.04 then self.ton.TimePosition = t end
	end
	self.phi += tempo(t) * dt
	self.z = (self.z or 0) + uhr(t) * dt
	local phi, z = self.phi, self.z
	local steht = t > T.still and t < T.sog
	local kraft = weich(stufe(t, 0.55, 1.8)) * (1 - 0.9 * weich(stufe(t, T.auge, T.auge + 0.25))) -- Staerke des Windes an der Figur; im Auge ist es ruhig
	local nachKnall = t - T.knall
	local wachs = hoehe(t)
	local kopfOrt = self.kopf.Position - self.basis

	-- Grosse Blase: erst eine einzige kleine vor dem Mund, dann folgt die Groesse der aufgenommenen Menge; die Haut schwingt wie eine Feder
	local gal = self.galaxie
	local d
	if t < T.sog then
		d = 0.72 * raus(stufe(t, 2.32, 2.5)) + 0.5 * weich(stufe(t, 2.72, T.sog))
		self.D = d
	elseif t < T.druck then
		local soll = 1.22 + (VOLL - 1.22) * (self.menge / self.gesamt) ^ 0.6
		self.D += (soll - self.D) * (1 - math.exp(-dt * 34))
		d = self.D
	elseif nachKnall < 0 then d = self.D * (1 - 0.45 * raus(stufe(t, T.druck, T.knall)))
	else
		local x = stufe(nachKnall, 0, 0.13)
		d = if x < 1 then self.D * 0.55 + (W.GROESSE * 1.22 - self.D * 0.55) * raus(x) else W.GROESSE * (1 + 0.22 * math.exp(-5.5 * (nachKnall - 0.13)) * math.cos(pi2 * 2.6 * (nachKnall - 0.13)))
	end
	local zuck = if t >= T.druck and nachKnall < 0 then 1 else 0
	local ziel = (self.vorne * self.vorne - Vector3.one / 3) * -0.6 * zuck -- kurz vor dem Impuls flach gedrueckt
	for _ = 1, 2 do -- Feder in zwei Teilschritten, bleibt auch bei wenig Bildern ruhig
		local h = dt / 2
		self.qv += ((ziel - self.q) * (if zuck == 1 then 2600 else 430) - self.qv * (if zuck == 1 then 60 else 8.5)) * h
		self.q += self.qv * h
	end
	local function klemm(v) return math.clamp(v, -0.3, 0.32) end
	gal.form = Vector3.one + Vector3.new(klemm(self.q.X), klemm(self.q.Y), klemm(self.q.Z))
	if nachKnall < 0 then self.hubK = self.figur.hub or 0 end -- die Blase bleibt oben, waehrend die Figur faellt
	local mund = self.vorne * 1.15 + Vector3.yAxis * (-0.15 + self.hubK * (1 - 0.65 * weich(stufe(nachKnall, 0.1, 0.6))))
	local schweb = if nachKnall > 0 then math.sin(nachKnall * 3) * 0.15 else 0
	self.kern = mund + self.vorne * (0.35 + d / 2 + 0.9 * raus(stufe(nachKnall, 0, 0.5)))
	self.kern = Vector3.new(self.kern.X, math.max(self.kern.Y, self.boden + d / 2 + 0.35) + schweb, self.kern.Z)
	if self.fest then self.kern = self.fest - self.basis end -- Uebergabe: der Flug bestimmt den Ort
	local kern = self.kern
	if d > 0 then
		self.mitte = self.basis + kern
		self.blase.Size = Vector3.one * math.max(d, 0.05)
		self.blase.CFrame = CFrame.new(self.mitte)
		self.innen.Size, self.innen.CFrame, self.innen.Transparency = self.blase.Size * 0.97, self.blase.CFrame, 1 -- Glas wuerde die Haut verdecken
		gal.auf = 1
	end
	self.puls = self.puls * math.exp(-dt * 9)
	local gluehen = weich(stufe(t, T.still, T.still + 0.12)) * (1 - stufe(t, 3.2, T.druck)) -- im Stillstand leuchtet nur die eine Blase
	gal.hell = math.min(1.6, self.puls + 1.5 * gluehen + 0.25 * stufe(t, 2.32, 2.5) * (1 - stufe(t, 3.1, 3.3)))
	self.figur.film.Transparency = if t < T.neugier then 0.45 else 1

	-- Kleine Seifenblasen
	local ring = self.figur.ringMitte.Position - self.basis
	self.takt = ((self.takt or 0) + 1) % 4
	for nr, b in self.blasen do
		local a = t - b.g
		if b.tot or a < 0 then an(b.bild, 0) continue end
		local ort
		local gr = b.gr * raus(stufe(a, 0, 0.16)) * (1 + 0.06 * math.sin(z * 7 + b.p1))
		local achse, breit = oben, 1
		if b.rest then -- uebrig gebliebene Blaeschen: kreisen noch einmal um den Kopf
			local x = stufe(a, 0, 0.62)
			local r = 3.4 + (b.r - 3.4) * weich(x)
			ort = kopfOrt:Lerp(kern, 1 - weich(stufe(a, 0, 0.25))) + kreis(self.wVorne + b.w * (1 - x), r, b.y + 0.12 * math.sin(t * 5 + b.p1))
			if b.nase then ort = ort:Lerp(kopfOrt + self.vorne * 1.45 + Vector3.yAxis * (0.12 + 0.04 * math.sin(t * 14)), weich(stufe(t, 3.72, 3.88))) end
		else
			local bob = math.sin(z * b.f1 + b.p1)
			local u = math.clamp((b.u * (if b.frei then 1 else 0.12 + 0.88 * raus(stufe(a, 0, 0.75))) + 0.022 * bob) * wachs, 0, 1.04)
			local w = b.w + phi * b.v + 0.12 * math.sin(z * b.f2 + b.p2)
			local auf = if b.frei then 1 else 0.3 + 0.7 * raus(stufe(a, 0, 0.55)) -- entsteht dicht am Koerper und wandert nach aussen
			ort = self:trichter(u, b.spur * (1 + 0.09 * math.sin(z * b.f2 + b.p1)), w, z, auf) + Vector3.new(math.sin(z * b.f1 * 1.7 + b.p2), bob, math.cos(z * b.f2 * 1.8 + b.p1)) * b.wackel
			if b.frei and t < b.fertig then -- Phase 1: kommt aus dem Ring, treibt davon und folgt dann der neugierigen Blase
				b.von = b.von or ring
				if b.neugier then
					local wk = self.wVorne + math.rad(Buehne.kurve(NEUGIER, t))
					local frei = b.von:Lerp(kreis(wk, 1.8, 0.1 + 0.08 * math.sin(t * 11)), weich(stufe(a, 0, 0.12)))
					ort = frei:Lerp(ort, weich(stufe(t, 1.0, b.fertig)))
				else
					local frei = b.von + self.vorne * 0.7 * raus(stufe(a, 0, 0.4)) + b.frei * raus(stufe(a, 0, 1))
					local f = weich(stufe(t, b.mit, b.fertig))
					local g = frei:Lerp(ort, f) -- im Bogen in die Bahn, nicht quer durch den Kopf
					local flach = Vector3.new(g.X, 0, g.Z)
					local soll = 1.5 * math.sin(f * math.pi)
					if flach.Magnitude < soll then
						local r = if flach.Magnitude > 0.05 then flach.Unit else self.rechts
						g = Vector3.new(r.X * soll, g.Y, r.Z * soll)
					end
					ort = g
				end
			end
			if t > b.los then -- magnetische Verschmelzung
				local x = stufe(t, b.los, b.ankunft)
				local neuOrt = self:einsaugen(ort, x, b.extra)
				if b.ort and x > 0.1 then -- in Flugrichtung gestreckt
					local v = (neuOrt - b.ort)
					local tempoV = v.Magnitude / math.max(dt, 1e-3)
					if tempoV > 4 then
						achse = v.Unit
						breit = 1 / (1 + math.min(1.3, tempoV * 0.012))
						gr *= 1 + math.min(0.6, tempoV * 0.006)
					end
				end
				ort = neuOrt
				if x >= 1 then -- angekommen: Menge, Delle, Lichtimpuls
					b.tot = true
					an(b.bild, 0)
					if b.ball then b.ball.Transparency = 1 self.ballCF[b.ballNr] = CFrame.new(self.basis) b.ball.Size = Vector3.one * 0.05 end
					self.menge += b.kraft
					self.puls = math.min(0.4, self.puls + 0.06 + 0.08 * b.gr)
					local n = (ort - kern).Magnitude > 0.01 and (ort - kern).Unit or Vector3.yAxis
					self.qv -= (n * n - Vector3.one / 3) * (0.8 + 1.2 * b.gr)
					self.iNr = self.iNr % #self.impulse + 1
					local im = self.impulse[self.iNr]
					im.ab, im.n, im.d = t, n, 0.7 + 1.3 * b.gr
					if nr % 6 == 0 then self:tropfenBei(ort, 3) end
					continue
				end
			end
		end
		local nah = (cam.Position - self.basis - ort).Magnitude
		local sicht = b.sicht * math.clamp((nah - 1.2) / 2.4, 0, 1) -- direkt vor der Kamera durchsichtig
		if steht and nr % 4 == self.takt then b.bild.b.Color = ColorSequence.new(Color3.fromHSV((t * 0.9 + b.p1) % 1, 0.42, 1), Color3.fromHSV((t * 0.9 + b.p1 + 0.3) % 1, 0.3, 1)) end -- alles steht, nur die Regenbogen-Spiegelung wandert weiter
		if b.platz and t >= b.platz then
			local x = (t - b.platz) / 0.07
			if not b.geplatzt then
				b.geplatzt = true
				self:tropfenBei(ort, if b.nase then 14 else 8)
				if b.ball then b.ball.Transparency = 1 b.ball.Size = Vector3.one * 0.05 end
			end
			gr *= 1 + 0.5 * x
			sicht *= 1 - x
			if x >= 1 then b.tot = true an(b.bild, 0) continue end
		elseif b.ball then
			local g = if nah < 3 then 0.05 else gr
			if math.abs(b.ball.Size.X - g) > 0.08 * g then b.ball.Size = Vector3.one * math.max(g * 0.96, 0.05) end
			if not b.ballAn then b.ballAn, b.ball.Transparency = true, 0.25 end
			self.ballCF[b.ballNr] = CFrame.new(self.basis + ort)
		end
		b.ort = ort
		zeig(b.bild, ort, gr, sicht, achse, breit)
	end
	if #self.baelle > 0 and t < T.aus then workspace:BulkMoveTo(self.baelle, self.ballCF, Enum.BulkMoveMode.FireCFrameChanged) end
	-- Spur der neugierigen Blase
	local ns, nb = self.neuspur, self.blasen[1]
	if nb.ort then
		ns.a0.Position, ns.a1.Position = nb.ort + Vector3.yAxis * ns.br, nb.ort - Vector3.yAxis * ns.br
		ns.trail.Enabled = t > 0.45 and t < 1.35 and da.linie == true
	end

	-- Blaetter: werden vom Wind mitgerissen, haengen im Stillstand in der Luft und rieseln nach dem Einsaugen herunter
	for _, l in self.blaetter do
		local x = weich(stufe(t, l.ab, l.ab + 0.5))
		local fall = stufe(t, T.sog, 3.75)
		l.teil.Transparency = if x > 0 and fall < 1 then 0 else 1
		if x > 0 and fall < 1 then
			local p = self:trichter(l.u * wachs * x, l.spur, l.w + phi * l.v, z, 1)
			p = Vector3.new(p.X * (1 + 0.5 * fall), p.Y + (self.boden + 0.1 - p.Y) * fall * fall, p.Z * (1 + 0.5 * fall))
			l.teil.CFrame = CFrame.new(self.basis + p) * CFrame.Angles(z * l.d1 + l.w, z * l.d2, z * 3)
		end
	end

	-- Lichtimpulse auf der Haut der grossen Blase
	for _, im in self.impulse do
		local x = (t - im.ab) / 0.13
		if x < 1 and im.n then zeig(im.bild, kern + im.n * d * 0.47, im.d * (0.7 + 0.8 * x), 0.75 * (1 - x), oben) else an(im.bild, 0) end
	end

	-- Entfernte Blaeschen
	for i, wo in self.wolken do
		wo.w += tempo(t) * wo.v * dt
		wo.e.Rate = if t > wo.ab and t < T.still then (46 + 14 * i) * viel * weich(stufe(t, wo.ab, 1.8)) else 0
		wo.e.TimeScale = if steht then 0.01 else 1
		local x = weich(stufe(t, T.sog + i * 0.03, T.druck))
		wo.teil.CFrame = CFrame.new(self.basis + Vector3.new(0, self.boden + 2.4 + (wo.y - self.boden - 2.4) * wachs, 0):Lerp(kern, x)) * CFrame.Angles(0, wo.w, 0)
	end

	-- Luftbaender
	local kreiselt = if steht then 0 elseif t >= T.sog then -2.4 else 0.9
	for i, band in self.baender do
		local n = #band.s
		local sicht = weich(stufe(t, 0.66 + i * 0.06, 1.4)) * (1 - weich(stufe(t, 3.22, 3.36)))
		local function punkt(u)
			local p = self:trichter(u, band.spur * 1.04, band.w + phi * band.v + u * band.wind, z, 1)
			return self:einsaugen(p, weich(stufe(t, T.sog + 0.02 + 0.08 * u, 3.24 + 0.1 * u)), 2.2)
		end
		if sicht > 0.01 and da.band then
			local l = wachs / n
			for k = 0, n do
				local u = k * l
				local p = punkt(u)
				local tan = (punkt(u + 0.012) - punkt(math.max(0, u - 0.012))) / (if u < 0.012 then 0.012 + u else 0.024)
				band.p[k] = { p = p, l = tan.Magnitude * l / 3, cf = if tan.Magnitude > 0.05 then CFrame.lookAt(p, p + tan) * CFrame.Angles(0, math.rad(90), 0) else CFrame.new(p) }
			end
			for k, s in band.s do
				local p0, p1 = band.p[k - 1], band.p[k]
				if not s.an then s.an, s.b.Enabled = true, true end
				if s.tempo ~= kreiselt then s.tempo, s.b.TextureSpeed = kreiselt, kreiselt end
				s.a0.CFrame, s.a1.CFrame = p0.cf, p1.cf
				s.b.CurveSize0, s.b.CurveSize1 = p0.l, p1.l
				local b0, b1 = 1.1 + 2.2 * (k - 1) / n, 1.1 + 2.2 * k / n
				s.b.Width0, s.b.Width1 = b0, b1
				if math.abs(s.s - sicht) > 0.03 then
					s.s = sicht
					local f = 0.8 * sicht
					s.b.Transparency = zahlen({ 0, 1 - (if k == 1 then 0 else f) }, { 1, 1 - (if k == n then 0 else f) })
				end
			end
		else
			for _, s in band.s do if s.an then s.an, s.b.Enabled, s.s = false, false, -1 end end
		end
	end

	-- Boden
	local fuss = CFrame.new(0, self.boden + 0.06, 0)
	local rs = weich(stufe(t, 0.6, 1.05)) * (1 - weich(stufe(t, 3.5, 3.95)))
	local rd = 4.6 + 2.2 * weich(stufe(t, 0.8, 1.7)) + 0.15 * math.sin(z * 9)
	leg(self.ring1, fuss * CFrame.Angles(0, phi * 0.5, 0), rd, rs, WEISS:Lerp(farbkreis(t * 1.6), 0.4))
	leg(self.ring2, fuss * CFrame.new(0, 0.12, 0) * CFrame.Angles(0, -phi * 0.35, 0), rd * 1.45, rs * 0.55 * stufe(t, 1, 1.5), WEISS:Lerp(farbkreis(t * 1.6 + 2), 0.4))
	for i, w in self.wirbel do
		if nachKnall < 0 then
			local s = weich(stufe(t, 0.58 + i * 0.12, 1 + i * 0.15)) * (1 - weich(stufe(t, 3.1, 3.3)))
			leg(w, CFrame.new(0, self.boden + 0.2 + (i - 1) * 1.15, 0) * CFrame.Angles(math.sin(z * 2 + i) * 0.06, phi * (1.7 - 0.2 * i) + i, math.cos(z * 2.3 + i) * 0.06), 4 + 1.1 * i + 1.6 * stufe(t, 0.9, 1.8), s * (0.75 - 0.1 * i))
		else -- spiralfoermige Druckwelle aus Luft
			local x = stufe(nachKnall, 0.02 * i, 0.55 + 0.05 * i)
			leg(w, CFrame.new((self.kn or kern).X, self.boden + 0.4 + (i - 1) * 2.1, (self.kn or kern).Z) * CFrame.Angles(0, 7 * raus(x) + i, 0), 7 + 25 * raus(x), if x > 0 then 0.5 * (1 - x) ^ 1.3 else 0)
		end
	end
	local ns2 = weich(stufe(t, 1.2, 1.8)) * (1 - weich(stufe(t, 3.05, 3.35))) + 0.9 * (if nachKnall > 0 then 1 - weich(stufe(nachKnall, 0.05, 0.6)) else 0) -- bunter Lichtschein auf dem Boden
	local weitB = if nachKnall > 0 then 1 + 0.9 * raus(stufe(nachKnall, 0, 0.4)) else 1
	leg(self.netze[1], fuss * CFrame.new(0, 0.03, 0) * CFrame.Angles(0, phi * 0.22, 0), 15 * weitB, 0.6 * ns2)
	leg(self.netze[2], fuss * CFrame.new(0, 0.05, 0) * CFrame.Angles(0, -phi * 0.16 + 1, 0), 12 * weitB, 0.45 * ns2)
	self.staubteil.CFrame = CFrame.new(self.basis + Vector3.new(0, self.boden + 0.25, 0)) * CFrame.Angles(0, phi * 1.1, 0)
	self.staub.Rate = if t > 0.6 and t < T.still then 34 * viel * (0.4 + stufe(t, 0.6, 1.8)) else 0
	self.lichtstaub.Rate = if t > 0.6 and t < T.still then 60 * viel * (0.35 + stufe(t, 0.6, 1.8)) else 0
	self.staub.TimeScale, self.lichtstaub.TimeScale = if steht then 0.01 else 1, if steht then 0.01 else 1
	for i, l in self.lampen do
		l.a.Position = kreis(phi * 0.8 + i * pi2 / 3, 2.7, -1.2 + math.sin(z * 3 + i * 2) * 1.6)
		l.l.Brightness = 1.3 * math.min(1, ns2)
	end
	local daempf = if self.wenig then 0.35 else 1
	self.kernlicht.Position = kern
	self.kernlampe.Brightness = if t < T.sog then 0.8 * gluehen elseif nachKnall < 0 then 0.9 + 2.2 * self.puls else 5 * daempf * math.exp(-nachKnall * 6) + 0.6 * (1 - stufe(t, T.ende, T.flug))
	self.kernlampe.Range = if nachKnall < 0 then 16 else 32

	-- Schlussimpuls
	if nachKnall >= 0 then
		local kn = self.kn or kern
		self.kn = kn
		self:einmal("knall", t, T.knall, function()
			self.knall.CFrame, self.knall.Size = CFrame.new(self.basis + kern), Vector3.one * 5
			self.qv += (self.vorne * self.vorne - Vector3.one / 3) * 9
			for _, e in self.spritzer do e:Emit(math.floor(15 * viel)) end
			self.glitzer:Emit(math.floor(110 * viel))
			self.puls = 1
		end)
		for i, w in self.wellen do
			local x = stufe(nachKnall, w.ab, w.ab + w.dauer)
			leg(w.bild, CFrame.new(kn) * w.cf * CFrame.Angles(0, nachKnall * 3, 0), 5 + (if i == 1 then 24 else 12 + 2 * i) * raus(x), if x > 0 then (1 - x) ^ 1.2 else 0)
		end
		local x = stufe(nachKnall, 0.02, 0.8)
		leg(self.bodenwelle, CFrame.new(kn.X, self.boden + 0.18, kn.Z), 5 + 37 * raus(x), if x > 0 then (1 - x) ^ 1.1 else 0)
		leg(self.bodenwelle2, CFrame.new(kn.X, self.boden + 0.22, kn.Z), 3 + 32 * raus(x), if x > 0 then 0.35 * (1 - x) ^ 1.5 else 0)
		local bl = stufe(nachKnall, 0, 0.26)
		zeig(self.blitz, kn, 8 + 9 * raus(bl), 0.5 * daempf * (1 - bl) ^ 1.4, oben)
		local y = stufe(nachKnall, 0, 0.6)
		for _, s in self.lichtspuren do
			local r = 3 + s.weit * raus(y)
			local ort = kn + kreis(s.w + s.dreh * raus(y), r * math.cos(s.neig), 0) + Vector3.yAxis * (r * math.sin(s.neig) + 1.6 * math.sin(y * math.pi))
			s.a0.Position, s.a1.Position = ort + Vector3.yAxis * s.br * (1 - y * 0.6), ort - Vector3.yAxis * s.br * (1 - y * 0.6)
			s.trail.Enabled = y > 0.02 and y < 1 and da.linie == true
		end
	end

	-- Gesicht + Haare im Wind
	local pust = math.sin(math.pi * stufe(t, 0.06, 0.26)) + stufe(t, 3.1, 3.16) * (1 - stufe(t, 3.46, 3.56))
	local staun = math.sin(math.pi * stufe(t, 0.46, 0.8)) + 0.9 * Buehne.fenster(t, 1.15, 1.35, 2, 2.25) + 0.6 * stufe(t, 3.78, 3.9)
	self:gesichtSetzen(0.6 * weich(stufe(t, 2.74, 3.02)) * (1 - stufe(t, 3.12, 3.2)), 0.85 * Buehne.fenster(t, 1.3, 1.5, 2.05, 2.25) + 0.6 * Buehne.fenster(t, 3.08, 3.14, 3.4, 3.5) + (if t >= T.letzte and t < T.letzte + 0.12 then 1 else 0), 0.6 * staun, math.min(1, pust))
	for i, h in self.haare do
		h.w.C0 = h.c * CFrame.Angles(math.noise(t * 11, i) * 0.12 * kraft, 0, math.noise(t * 13, i, 5) * 0.12 * kraft)
	end
end

function W:weg() -- raeumt alles ausser der Schillerhaut auf (die gehoert zur Blase)
	if self.tot then return end
	self.tot = true
	for _, h in self.haare do if h.w.Parent then h.w.C0 = h.c end end
	self:gesichtSetzen(0, 0, 0, 0)
	if self.figur.film.Parent then self.figur.film.Transparency = 0.45 end
	local g = self.galaxie
	g.form, g.auf, g.hell = Vector3.one, 1, 0
	self.innen.Transparency = 1
	self.ordner:Destroy()
	local ton = self.ton
	task.delay(1.8, function() ton:Destroy() end) -- Nachhall
end

-- ---------- Eigener Spieler: Kamera und Farben (Ablauf in Buehne.eigen) ----------
-- { Zeit, Winkel (0 = von vorn, 90 = von rechts), Abstand, hoch, Blick nach vorn, Blick nach oben, Neigung, Blickfeld }. Faehrt gegen die Drehrichtung; ueber das Gelaender (6 vor der Figur) und ueber die Laterne (seitlich 13, vor 5.5) hinweg.
local KAMERA = {
	{ 0, 74, 11.2, 1, 2, -2, 0, 0 }, { 0.28, 62, 6.8, 0.3, 0.7, -0.4, 0, -4 }, { 0.5, 56, 6.8, 0.3, 0.3, -0.4, 0, -4 }, { 0.8, 38, 9, 0.3, 0.1, -1, -2, 0 }, { 1.25, 4, 11.6, 0.4, 0, -0.8, -5, 3 }, { 1.58, 8, 14.4, 0.7, 0, 2, -4, 11 }, { 1.95, 42, 15.6, 3, 0, 2, 0, 12 },
	{ 2.2, 68, 13, 3.6, 0, 0.8, 3, 4 }, { 2.48, 60, 6.6, 0.7, 0.4, -0.1, 1, -4 }, { 2.66, 52, 5.8, 0.4, 0.7, -0.1, 0, -6 }, { 3.05, 70, 7.4, 0.2, 1.1, -0.2, 0, -7 }, { 3.3, 79, 9, 0.2, 2, -0.2, 0, -10 }, { 3.4, 81, 9.4, 0.2, 2.2, -0.2, 0, -12 },
	{ 3.55, 88, 12.7, 0.8, 4.2, 0, 0, 14 }, { 3.8, 88, 12.3, 0.8, 3.7, -0.6, 0, 4 }, { 4, 90, 12.2, 1.2, 4.2, -0.2, 0, 0 },
}
function W.eigen(o)
	return Buehne.eigen(o, {
		art = "tornado", modul = W, knall = T.knall, ende = T.ende, flug = T.flug, textAb = T.knall + 0.14, kamera = KAMERA, ruhe = { 0, 84, 12.7, 1.6, 2, -0.4, 0, 8 },
		impact = { rgb(255, 235, 250), rgb(70, 20, 110) }, torWeg = { 0.25, 0.55 }, hudAb = 0.5, flugKamera = { 23, 8.5, 12 }, spaetZurueck = true,
		leise = function(t) return 1 - 0.8 * Buehne.fenster(t, 0.5, 1, 3.6, 4) end,
		wackeln = function(t)
			if t >= T.knall then return 0.5 * math.exp(-(t - T.knall) * 8) end
			return 0.07 * Buehne.fenster(t, 1.1, 1.8, 2.1, 2.3) -- im Auge und im Stillstand ganz ruhig
		end,
		stimmung = function(t, _, farbe, licht) -- Umgebung etwas dunkler, damit die Blasen leuchten; im Stillstand blass und still
			local a = t - T.knall
			local dunkel = weich(stufe(t, 0.5, 1.5)) * (1 - weich(stufe(a, 0.1, 0.6)))
			local still = Buehne.fenster(t, T.still - 0.04, T.still + 0.1, 3.12, 3.35)
			farbe.Brightness = -0.15 * dunkel - 0.08 * still + (if a < 0 then 0 else 0.15 * math.exp(-a * 11) * licht)
			farbe.Contrast, farbe.Saturation = 0.09 * dunkel, -0.24 * dunkel - 0.35 * still
			farbe.TintColor = WEISS:Lerp(rgb(222, 228, 255), dunkel):Lerp(rgb(205, 215, 255), still)
		end,
	})
end

W.BILD, W.da = BILD, da -- fuer FlugTeile
-- Bilder und Ton vorab laden (siehe Overcharge.lua)
function W.laden() H.vorladen(BILD, da, TON) end

return W
