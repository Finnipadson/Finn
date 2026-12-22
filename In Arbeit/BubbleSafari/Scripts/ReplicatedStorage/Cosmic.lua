-- Bubble Safari: COSMIC BUBBLE (ModuleScript). Sehr seltene Spezialanimation beim Pusten (1 %, D.COSMIC_CHANCE, wird am Server gezogen). Rein optisch.
-- Koerperbewegung: PusteFigur (Art "cosmic"). Hier: schwarzes Loch, Sternenstroeme, Sternenkarte, Urknall, Galaxie, Ton und beim eigenen Spieler die Kamera.
-- Laeuft nur lokal. Eigener Spieler: Cosmic.eigen(o) (wartet, gibt blase, innen, position zurueck). Mitspieler: Cosmic.neu(o) + :schritt(t) + :weg().
-- Die Galaxie (Cosmic.galaxie) haengt an der Blase, folgt ihr allein durch Flug und Landung und verschwindet mit ihr. Attribut "Sicht" (0..1) an der Blase macht sie blasser.
-- Texturen + Tonspur: UI/cosmic_bauen.py. Alle Zeiten in Sekunden ab lauf.start und passend zur Tonspur (nicht einzeln verschieben!).
local RunService = game:GetService("RunService")
local Lighting = game:GetService("Lighting")
local Overcharge = require(script.Parent:WaitForChild("Overcharge"))
local H = Overcharge.H
local stufe, weich, raus, zahlen, neu, teil, funken = H.stufe, H.weich, H.raus, H.zahlen, H.neu, H.teil, H.funken
local C = {}
C.__index = C
C.GROESSE = 9.5 -- Durchmesser der Blase (normal im Flug 7)
local T = { punkt = 0.22, luft = 0.55, sog = 1.25, hinein = 2.1, still = 2.34, knall = 2.5, stabil = 3.1, heim = 4, stern = 3.9, klang = 4.36, ende = 4.5, flug = 4.95 }
C.T = T
local A = Overcharge.BILD
local BILD = {
	glanz = A.glanz, linie = A.linie, luft = A.luft, film = A.film, rand = A.rand, welle = A.welle, strich = A.strich,
	arme = "rbxassetid://87869944725974", gasnebel = "rbxassetid://98278430809345", sterne = "rbxassetid://85978712920438", stern = "rbxassetid://94927191036734", nebel = "rbxassetid://80451524481110",
	glutring = "rbxassetid://80045602796914", saturn = "rbxassetid://102603252390990", tiefe = "rbxassetid://95701187161923", staub1 = "rbxassetid://101304339235511", staub2 = "rbxassetid://132793709170619",
	karte1 = "rbxassetid://127463596100318", karte2 = "rbxassetid://140600564989879", karte3 = "rbxassetid://130830331045085",
}
local da = {} -- [name] = true: Bild ist geladen (Strahlen ohne Bild waeren weisse Flaechen)
local TON = "rbxassetid://99081102371528"
local function rgb(r, g, b) return Color3.fromRGB(r, g, b) end
local WEISS, VIOLETT, BLAU, MAGENTA, GOLD = rgb(255, 255, 255), rgb(170, 95, 255), rgb(95, 150, 255), rgb(255, 95, 215), rgb(255, 225, 165)
local rng = Random.new()
local pi2 = math.pi * 2
local FLACH = Overcharge.FLACH

-- ---------- Bausteine ----------
local function sichtSetzen(b, m, sicht) -- Deckkraft 0..1, nur schreiben wenn sie sich aendert
	if math.abs((m.s or -1) - sicht) > 0.01 then
		m.s = sicht
		b.Transparency = NumberSequence.new(1 - math.clamp(sicht, 0, 1))
	end
end
-- Leuchtende flache Scheibe; Lage relativ zu eltern, Bild liegt in der XZ-Ebene
local function scheibe(eltern, bild, farbe, props)
	local a0, a1, m = neu("Attachment", { Parent = eltern }), neu("Attachment", { Parent = eltern }), {}
	local b = neu("Beam", { Attachment0 = a0, Attachment1 = a1, Texture = BILD[bild], TextureMode = Enum.TextureMode.Stretch, TextureLength = 1, TextureSpeed = 0, FaceCamera = false, Segments = 1,
		LightEmission = 1, LightInfluence = 0, Color = ColorSequence.new(farbe or WEISS), Enabled = false })
	for k, v in props or {} do b[k] = v end
	b.Parent = eltern
	return function(cf, d, sicht, farbe2)
		b.Enabled = sicht > 0.01 and d > 0.02 and da[bild] == true
		if not b.Enabled then return end
		a0.CFrame, a1.CFrame = cf * CFrame.new(-d / 2, 0, 0) * FLACH, cf * CFrame.new(d / 2, 0, 0) * FLACH
		b.Width0, b.Width1 = d, d
		if farbe2 then b.Color = ColorSequence.new(farbe2) end
		sichtSetzen(b, m, sicht)
	end
end
-- Bild, das immer zur Kamera schaut (Stern, Leuchten, Nebelwolke); Ort relativ zu eltern
local function punktMitStrahl(eltern, bild, farbe, props)
	local a0, a1, m = neu("Attachment", { Parent = eltern }), neu("Attachment", { Parent = eltern }), {}
	local b = neu("Beam", { Attachment0 = a0, Attachment1 = a1, Texture = BILD[bild], TextureMode = Enum.TextureMode.Stretch, TextureLength = 1, TextureSpeed = 0, FaceCamera = true, Segments = 1,
		LightEmission = 1, LightInfluence = 0, Color = ColorSequence.new(farbe or WEISS), Enabled = false })
	for k, v in props or {} do b[k] = v end
	b.Parent = eltern
	return function(ort, d, sicht, oben, breit) -- breit = Breite im Verhaeltnis zur Hoehe
		b.Enabled = sicht > 0.01 and d > 0.01 and da[bild] == true
		if not b.Enabled then return end
		local h = (oben or Vector3.yAxis) * d / 2
		a0.Position, a1.Position = ort + h, ort - h
		b.Width0, b.Width1 = d * (breit or 1), d * (breit or 1)
		sichtSetzen(b, m, sicht)
	end, b
end
local function punkt(...) return (punktMitStrahl(...)) end -- nur die Funktion (sonst rutscht der Strahl mit in Listen)

-- ---------- Galaxie in der Blase ----------
-- Ebenen (Bild, Hoehe und Groesse in Radien, Drehtempo, Deckkraft): liegen uebereinander, drehen verschieden schnell -> echte Tiefe
local EBENEN = {
	{ "gasnebel", -0.17, 1.78, 0.2, 0.75 }, { "sterne", -0.1, 1.6, 0.3, 0.85 }, { "arme", -0.035, 1.8, 0.36, 0.8 },
	{ "arme", 0.035, 1.72, 0.36, 0.75 }, { "sterne", 0.1, 1.84, 0.44, 1 }, { "gasnebel", 0.17, 1.4, 0.52, 0.5 },
}
-- Planeten: Bahnradius, Groesse (in Radien), Farbe, Tempo, Bahnneigung, Startwinkel, Ring
local PLANETEN = {
	{ 0.42, 0.07, rgb(255, 150, 80), 1.1, 14, 0.4 }, { 0.6, 0.1, rgb(80, 170, 255), 0.75, -18, 2.3 }, { 0.72, 0.15, rgb(235, 190, 130), 0.5, 10, 4.2, true },
	{ 0.8, 0.075, rgb(120, 230, 170), 0.62, 26, 5.5 }, { 0.52, 0.055, rgb(240, 110, 190), 0.95, -30, 3.4 },
}
local G = {}
G.__index = G
function C.galaxie(blase, viel, blick)
	local ordner = neu("Folder", { Name = "Galaxie" })
	local self = setmetatable({ blase = blase, ordner = ordner, auf = 0, ring = 0, haut = 1, puls = 0, tempo = 1, sicht = 1, w = 0, uhr = 0, frei = false, naechste = 1.2 }, G)
	self.normal = (Vector3.yAxis * 0.8 + blick * 0.62).Unit -- leicht zum Betrachter geneigt
	self.nabe = teil(ordner, { Name = "Nabe" })
	self.tiefe = punkt(self.nabe, "tiefe", rgb(14, 8, 44), { LightEmission = 0, ZOffset = -0.3 }) -- dunkler Weltraum hinter allem, Rand bleibt durchsichtig
	self.ebenen = {}
	for i, e in EBENEN do self.ebenen[i] = scheibe(self.nabe, e[1], nil, { Brightness = if e[1] == "arme" then 1.15 else 1.6, LightEmission = 0.7 }) end
	self.kern = { punkt(self.nabe, "glanz", rgb(255, 160, 60), { Brightness = 1.3, LightEmission = 0.35 }), punkt(self.nabe, "glanz", rgb(255, 230, 165), { Brightness = 1.6 }), punkt(self.nabe, "stern", rgb(255, 225, 175), { Brightness = 1.2 }) }
	-- Einzelsterne in drei Schalen, die sich verschieden schnell drehen
	self.schalen = {}
	for s = 1, 3 do
		local sch = { teil = teil(ordner, { Name = "Sterne" }), v = ({ 0.12, 0.24, -0.08 })[s], rot = CFrame.identity, sterne = {} }
		for i = 1, math.ceil(20 * viel) do
			local r = rng:NextUnitVector() * rng:NextNumber(0.3, 0.9)
			local setz, b = punktMitStrahl(sch.teil, if i % 4 == 0 then "stern" else "glanz", ({ WEISS, rgb(190, 210, 255), GOLD, rgb(255, 190, 240), rgb(210, 180, 255) })[rng:NextInteger(1, 5)])
			sch.sterne[i] = { setz = setz, b = b, ort = Vector3.new(r.X, r.Y * 0.75, r.Z), gr = if i % 4 == 0 then rng:NextNumber(0.13, 0.26) else rng:NextNumber(0.03, 0.075), f = rng:NextNumber(1.5, 6), p = rng:NextNumber(0, 6) }
		end
		self.schalen[s] = sch
	end
	self.planeten = {}
	for i, p in PLANETEN do
		self.planeten[i] = { teil = teil(ordner, { Name = "Planet", Shape = Enum.PartType.Ball, Color = p[3], Material = Enum.Material.SmoothPlastic, Transparency = 1 }), rel = CFrame.identity, ring = if p[7] then scheibe(self.nabe, "saturn", rgb(255, 225, 185), { LightEmission = 0.3, Brightness = 1.3 }) else nil }
	end
	-- Ring aus Sternenstaub um die Blase
	self.staub = { scheibe(self.nabe, "staub1", nil, { Brightness = 2, LightEmission = 0.7 }), scheibe(self.nabe, "staub2", nil, { Brightness = 2, LightEmission = 0.7 }) }
	self.staubsterne = {}
	for i = 1, math.ceil(12 * viel) do self.staubsterne[i] = { setz = punkt(self.nabe, "stern", if i % 2 == 0 then rgb(215, 190, 255) else GOLD, { Brightness = 1.5 }), w = i / 12 * pi2 * (1 / viel) + rng:NextNumber(-0.2, 0.2), gr = rng:NextNumber(0.1, 0.24), r = rng:NextNumber(1.32, 1.46) } end
	-- Sternschnuppe
	local a0, a1 = neu("Attachment", { Parent = self.nabe }), neu("Attachment", { Parent = self.nabe })
	self.schnuppe = { a0 = a0, a1 = a1, trail = neu("Trail", { Attachment0 = a0, Attachment1 = a1, Texture = BILD.linie, TextureMode = Enum.TextureMode.Stretch, Lifetime = 0.22, MinLength = 0.02, FaceCamera = true, LightEmission = 1, LightInfluence = 0, Brightness = 2,
		Color = ColorSequence.new(WEISS, rgb(150, 190, 255)), Transparency = zahlen({ 0, 0 }, { 1, 1 }), WidthScale = zahlen({ 0, 1 }, { 1, 0 }), Enabled = false, Parent = self.nabe }) }
	-- Seifenhaut (steht zur Kamera, vor der Kugel). Strahlen statt BillboardGui: die hinkt im schnellen Flug sichtbar hinterher
	self.film = punkt(self.nabe, "film", nil, { LightEmission = 0.25, Brightness = 1.2, ZOffset = 0.2 })
	self.rand = punkt(self.nabe, "rand", rgb(205, 185, 255), { LightEmission = 0.6, Brightness = 1.4, ZOffset = 0.3 })
	ordner.Parent = blase
	-- Sofort nachruecken, sobald ein anderes Skript die Blase bewegt (sonst hinge die Galaxie im schnellen Flug ein Bild hinterher)
	blase:GetPropertyChangedSignal("CFrame"):Connect(function() self:folgen() end)
	self.verb = RunService.RenderStepped:Connect(function(dt)
		if not blase.Parent or not ordner.Parent then self.verb:Disconnect() return end
		self:schritt(math.min(dt, 0.1))
	end)
	return self
end

function G:folgen()
	local p = self.blase.Position
	if p == self.ort then return end
	self.ort = p
	self.nabe.CFrame = CFrame.new(p)
	for _, s in self.schalen do s.teil.CFrame = CFrame.new(p) * s.rot end
	for _, pl in self.planeten do pl.teil.CFrame = CFrame.new(p) * pl.rel end
end

function G:schritt(dt)
	local cam = workspace.CurrentCamera
	local gr = self.blase.Size
	local R = math.min(gr.X, gr.Y, gr.Z) / 2
	local vorher = self.ort
	self:folgen()
	local schnell = vorher and (self.ort - vorher).Magnitude > 12 * dt
	self.uhr += dt
	local u = self.uhr
	local soll = self.blase:GetAttribute("Sicht") or 1
	self.sicht += (soll - self.sicht) * math.min(1, dt * 5)
	local s = self.sicht
	local zurKamera = cam.CFrame.Position - self.ort
	if self.frei then -- im Flug steht die Kamera woanders: Scheibe langsam nachneigen
		local f = Vector3.new(zurKamera.X, 0, zurKamera.Z)
		if f.Magnitude > 1 then self.normal = self.normal:Lerp((Vector3.yAxis * 0.8 + f.Unit * 0.62).Unit, math.min(1, dt * 1.6)).Unit end
	end
	local quer = self.normal:Cross(Vector3.zAxis).Unit
	local K = CFrame.fromMatrix(Vector3.zero, quer, self.normal)
	local auf = self.auf
	local an = auf > 0.01 and R > 0.3
	self.w += dt * self.tempo
	local g = R * auf
	self.tiefe(Vector3.zero, R * 2.02, (if an then 0.92 else 0) * s ^ 3 * math.min(1, auf * 2), cam.CFrame.UpVector)
	for i, e in EBENEN do self.ebenen[i](K * CFrame.new(0, e[2] * g, 0) * CFrame.Angles(0, self.w * e[4] + (if i > 3 then 0.12 else 0), 0), g * e[3], if an then e[5] * s else 0) end
	local puls = 1 + 0.05 * math.sin(u * 2.3) + self.puls
	local kern = R * math.min(1, auf * 1.6)
	self.kern[1](Vector3.zero, kern * 0.85 * puls, 0.85 * s, cam.CFrame.UpVector)
	self.kern[2](Vector3.zero, kern * 0.3 * puls, 0.9 * s, cam.CFrame.UpVector)
	self.kern[3](Vector3.zero, kern * 0.7 * puls, 0.5 * s, cam.CFrame.UpVector)
	for _, sch in self.schalen do
		sch.rot = K * CFrame.Angles(0, self.w * sch.v, 0)
		sch.teil.CFrame = CFrame.new(self.ort) * sch.rot
		local neuSetzen = math.abs((sch.g or -1) - g) > 0.02 or math.abs((sch.s or -1) - s) > 0.01 or not sch.fertig
		for _, st in sch.sterne do
			if neuSetzen then st.setz(st.ort * g, st.gr * R * math.min(1, auf * 1.5), if an then s else 0) end
			st.b.Brightness = 0.35 + 1.9 * (0.5 + 0.5 * math.sin(u * st.f + st.p)) ^ 2 -- funkeln
		end
		if neuSetzen then sch.g, sch.s, sch.fertig = g, s, da.stern and da.glanz end
	end
	for i, pl in self.planeten do
		local p = PLANETEN[i]
		pl.rel = K * CFrame.Angles(math.rad(p[5]), 0, 0) * CFrame.Angles(0, self.w * p[4] + p[6], 0) * CFrame.new(p[1] * g, 0, 0)
		pl.teil.Size = Vector3.one * math.max(0.05, p[2] * 2 * g)
		pl.teil.CFrame = CFrame.new(self.ort) * pl.rel
		pl.teil.Transparency = if an then (if s > 0.95 then 0 else 1 - s) else 1
		if pl.ring then pl.ring(CFrame.new(pl.rel.Position) * K * CFrame.Angles(math.rad(24), 0, math.rad(16)), p[2] * 4.6 * g, if an then s else 0) end
	end
	-- Staubring: anders geneigt als die Galaxie
	local kr = K * CFrame.Angles(math.rad(-16), 0, math.rad(20))
	local rg = R * (0.75 + 0.25 * self.ring)
	self.staub[1](kr * CFrame.Angles(0, u * 0.35, 0), rg * 3.2, self.ring * s)
	self.staub[2](kr * CFrame.new(0, R * 0.03, 0) * CFrame.Angles(0, u * 0.55, 0), rg * 3.3, self.ring * s)
	for i, st in self.staubsterne do
		local w = st.w + u * 0.5
		st.setz((kr * CFrame.new(math.cos(w) * st.r * rg, 0, -math.sin(w) * st.r * rg)).Position, st.gr * R * (0.7 + 0.5 * math.sin(u * 4 + i * 2)), self.ring * s)
	end
	-- Sternschnuppe: fliegt ab und zu quer durch die Galaxie
	local sn = self.schnuppe
	if sn.x then
		sn.x += dt / 0.42
		local p = sn.von:Lerp(sn.bis, math.min(sn.x, 1)) * g
		sn.a0.Position, sn.a1.Position = p + Vector3.yAxis * 0.07, p - Vector3.yAxis * 0.07
		sn.trail.Enabled = sn.x > 0.08 and sn.x < 1 and da.linie == true and not schnell
		if sn.x > 1.6 then sn.x, self.naechste = nil, u + rng:NextNumber(0.5, 1.6) end
	elseif an and auf > 0.9 and u > self.naechste and not schnell then
		local r = rng:NextUnitVector()
		sn.x, sn.von, sn.bis = 0, (r + Vector3.yAxis * 0.7).Unit * 0.82, (-r + rng:NextUnitVector() * 0.7).Unit * 0.8
	end
	-- Haut: Groesse so, dass sie genau den Kugelrand trifft
	local r = gr.Y / 2
	local weit = math.max(zurKamera.Magnitude, r + 0.5)
	local vor = math.min(r + 0.05, weit - 0.3)
	local br = 2 * (weit - vor) * math.tan(math.asin(math.min(0.95, r / weit)))
	local laengs = math.abs(cam.CFrame.RightVector:Dot(self.blase.CFrame.LookVector)) -- solange die Blase laenglich ist
	local breit = (gr.X + (gr.Z - gr.X) * laengs) / gr.Y
	local ort, an2 = zurKamera.Unit * vor, if gr.X > 0.2 then self.haut else 0
	self.film(ort, br, 0.95 * an2, cam.CFrame.UpVector, breit)
	self.rand(ort, br * 1.136, (0.6 + 0.08 * math.sin(u * 2)) * an2, cam.CFrame.UpVector, breit) -- Ring liegt im Bild bei 88 %
	self.blase.Transparency = if da.film then 1 else 0 -- die Haut ersetzt die einfache Kugel
end

-- ---------- Aufbau der Animation ----------
-- o = { figur = PusteFigur, blase = Part, innen = Part, ordner = Instance, eigen = bool }
function C.neu(o)
	local char, hrp = o.figur.char, o.figur.hrp
	local self = setmetatable({ figur = o.figur, char = char, hrp = hrp, blase = o.blase, innen = o.innen, eigen = o.eigen == true, getan = {}, tLetzt = 0 }, C)
	self.ordner = neu("Folder", { Name = "Cosmic", Parent = o.ordner or workspace })
	self.vorne, self.rechts = hrp.CFrame.LookVector, hrp.CFrame.RightVector
	local kopf = char:FindFirstChild("Head") or hrp
	self.kopf = kopf
	local hum = char:FindFirstChildOfClass("Humanoid")
	local r15 = char:FindFirstChild("UpperTorso") ~= nil
	self.boden = hrp.Position.Y - hrp.Size.Y / 2 - (if r15 and hum then hum.HipHeight else 2) + 0.12
	self.basis = hrp.Position + Vector3.yAxis * (kopf.Position.Y - hrp.Position.Y) -- ruhiger Punkt am Kopf
	self.kern0 = self.basis + self.vorne * 2.7 - Vector3.yAxis * 0.1
	self.halter = teil(self.ordner, { Name = "Halter", CFrame = CFrame.new(self.basis) }) -- alles haengt relativ zum Kopfpunkt
	local h = self.halter
	local viel = if self.eigen then 1 else 0.5
	self.viel = viel
	local blick = (self.rechts * 0.95 + self.vorne * -0.1).Unit
	self.galaxie = C.galaxie(o.blase, viel, blick)
	self.galaxie.haut = 0

	-- Lichtpunkte vor dem Mund, schwarzes Loch
	self.licht1 = { punkt(h, "glanz", VIOLETT, { Brightness = 2 }), punkt(h, "stern", rgb(235, 215, 255), { Brightness = 3 }) }
	self.licht2 = { punkt(h, "stern", rgb(190, 150, 255), { Brightness = 2.5 }), punkt(h, "stern", rgb(150, 190, 255), { Brightness = 2.5 }) }
	self.loch = teil(self.ordner, { Name = "Kern", Shape = Enum.PartType.Ball, Color = rgb(0, 0, 0), Material = Enum.Material.Neon })
	self.glut = { scheibe(h, "glutring", nil, { Brightness = 3 }), scheibe(h, "glutring", rgb(215, 170, 255), { Brightness = 2.2 }) }
	-- Sternenkarte
	self.karte = { scheibe(h, "karte1", rgb(190, 150, 255), { Brightness = 2 }), scheibe(h, "karte2", rgb(170, 200, 255), { Brightness = 2.2 }), scheibe(h, "karte3", rgb(225, 170, 255), { Brightness = 2 }) }
	self.kartenW = 0
	self.kartenteil = teil(self.ordner, { Size = Vector3.new(11, 0.1, 11), CFrame = CFrame.new(hrp.Position.X, self.boden + 0.1, hrp.Position.Z) })
	self.kartenstaub = funken(self.kartenteil, { EmissionDirection = Enum.NormalId.Top, Speed = NumberRange.new(1, 3.5), Acceleration = Vector3.new(0, 2.5, 0), Lifetime = NumberRange.new(0.5, 1.1), SpreadAngle = Vector2.new(25, 25), Color = ColorSequence.new(rgb(225, 200, 255), VIOLETT), Size = zahlen({ 0, 0.28 }, { 0.4, 0.2 }, { 1, 0 }) })
	self.aufstieg = funken(self.kartenteil, { EmissionDirection = Enum.NormalId.Top, Speed = NumberRange.new(0.6, 2), Acceleration = Vector3.new(0, 4.5, 0), Lifetime = NumberRange.new(0.8, 1.5), SpreadAngle = Vector2.new(10, 10), Color = ColorSequence.new(rgb(150, 175, 255), VIOLETT), Size = zahlen({ 0, 0 }, { 0.2, 0.24 }, { 1, 0 }) })
	-- Nebelwolken um die Figur
	self.wolken = {}
	for i = 1, math.ceil(10 * viel) do
		self.wolken[i] = { setz = punkt(h, "nebel", if i % 3 == 0 then rgb(255, 110, 220) elseif i % 2 == 0 then rgb(90, 120, 255) else rgb(150, 70, 255), { LightEmission = 0.45, Brightness = 1.2 }), w = i * 2.4, r = rng:NextNumber(2.4, 5), y = rng:NextNumber(-3.2, 1.2), d = rng:NextNumber(4.5, 7), v = rng:NextNumber(0.4, 0.9) }
	end
	-- Schwebende Kristallsplitter (nur Deko, nichts an der Map wird veraendert)
	self.splitter = {}
	for i = 1, math.ceil(10 * viel) do
		local f = ({ rgb(150, 95, 255), rgb(95, 130, 255), rgb(215, 130, 255), rgb(90, 80, 130) })[i % 4 + 1]
		local p = neu(if i % 2 == 0 then "WedgePart" else "CornerWedgePart", { Name = "Splitter", Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false, Color = f, Material = Enum.Material.SmoothPlastic, Reflectance = 0.15, Transparency = 1, Size = Vector3.one * 0.1, Parent = self.ordner })
		self.splitter[i] = { teil = p, w = i / 10 * pi2 / viel, r = rng:NextNumber(2.8, 4.8), y = rng:NextNumber(0.9, 5), gr = Vector3.new(rng:NextNumber(0.18, 0.34), rng:NextNumber(0.35, 0.75), rng:NextNumber(0.18, 0.34)), ab = 0.6 + i * 0.05, dreh = CFrame.Angles(i, i * 2, i * 3), v = rng:NextNumber(0.5, 1) }
	end
	self.splitterW = 0
	-- Sterne auf Spiralbahnen
	self.sterne = {}
	for i = 1, math.ceil(48 * viel) do
		local hell = i % 8 == 0
		self.sterne[i] = { setz = punkt(h, if i % 3 == 0 then "stern" else "glanz", ({ WEISS, rgb(185, 160, 255), rgb(150, 185, 255), rgb(255, 165, 235) })[i % 4 + 1], { Brightness = if hell then 3.5 else 2 }), gr = if hell then 1.5 elseif i % 3 == 0 then rng:NextNumber(0.6, 0.95) else rng:NextNumber(0.22, 0.42) }
		self:sternStart(self.sterne[i], T.sog - 0.15 + (i / (48 * viel)) * 0.55)
	end
	-- Sternschnuppen + Lichtspuren
	self.spuren = {}
	for i = 1, math.ceil(12 * viel) do
		local a0, a1 = neu("Attachment", { Parent = h }), neu("Attachment", { Parent = h })
		local f = ({ BLAU, MAGENTA, VIOLETT, WEISS })[i % 4 + 1]
		self.spuren[i] = { a0 = a0, a1 = a1, br = if i % 4 == 3 then 0.12 else rng:NextNumber(0.2, 0.42), trail = neu("Trail", { Attachment0 = a0, Attachment1 = a1, Texture = BILD.linie, TextureMode = Enum.TextureMode.Stretch, Lifetime = 0.2, MinLength = 0.02, FaceCamera = true, LightEmission = 0.8, LightInfluence = 0, Brightness = 2,
			Color = ColorSequence.new(WEISS:Lerp(f, 0.35), f), Transparency = zahlen({ 0, 0.1 }, { 1, 1 }), WidthScale = zahlen({ 0, 1 }, { 1, 0.1 }), Enabled = false, Parent = h }) }
		self:sternStart(self.spuren[i], T.sog - 0.1 + i * 0.05, 1.3)
	end
	-- Grosse Stroemungen aus Sternenstaub
	self.stroeme = {}
	for i = 1, math.ceil(6 * viel) do
		local a0, a1 = neu("Attachment", { Parent = h }), neu("Attachment", { Parent = h })
		self.stroeme[i] = { a0 = a0, a1 = a1, w = i / 6 * pi2 / viel, r = rng:NextNumber(15, 21), h = rng:NextNumber(-1.5, 9), beam = neu("Beam", { Attachment0 = a0, Attachment1 = a1, Texture = BILD.luft, TextureMode = Enum.TextureMode.Static, TextureLength = 11, Width0 = 7, Width1 = 0.4, Segments = 20, FaceCamera = true,
			LightEmission = 0.7, LightInfluence = 0, Brightness = 1.5, Color = ColorSequence.new(if i % 2 == 0 then rgb(110, 130, 255) else rgb(190, 80, 255), rgb(245, 205, 255)), Enabled = false, Parent = h }) }
	end
	self.sog = teil(self.ordner, { Shape = Enum.PartType.Ball, Size = Vector3.one * 34 })
	self.sogstaub = funken(self.sog, { Shape = Enum.ParticleEmitterShape.Sphere, ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface, SpreadAngle = Vector2.new(5, 5), Speed = NumberRange.new(9, 11), Drag = -2.6, Lifetime = NumberRange.new(0.58, 0.64),
		Color = ColorSequence.new(rgb(170, 150, 255), rgb(240, 215, 255)), Size = zahlen({ 0, 0 }, { 0.3, 0.26 }, { 1, 0.06 }), Transparency = zahlen({ 0, 0.7 }, { 0.3, 0 }, { 1, 0.2 }) })

	-- Urknall
	self.blitz = { punkt(h, "glanz", VIOLETT, { Brightness = 3, ZOffset = 1 }), punkt(h, "glanz", WEISS, { Brightness = 4, ZOffset = 1.5 }), punkt(h, "stern", rgb(235, 220, 255), { Brightness = 4, ZOffset = 2 }) }
	self.wellen = {}
	for i, w in { { 0, 0, 0, 0.75 }, { 0.03, 80, 10, 0.7 }, { 0.09, 55, -62, 0.8 }, { 0.16, -38, 40, 0.9 } } do
		self.wellen[i] = { setz = scheibe(h, "welle", if i % 2 == 0 then rgb(150, 170, 255) else rgb(205, 150, 255), { Brightness = 2 }), ab = w[1], cf = CFrame.lookAt(Vector3.zero, self.vorne) * CFrame.Angles(math.rad(w[2]), 0, math.rad(w[3])), dauer = w[4] }
	end
	self.kugelwelle = punkt(h, "rand", rgb(215, 185, 255), { Brightness = 2 })
	self.bodenwelle = scheibe(h, "welle", rgb(180, 150, 255), { Brightness = 2 })
	self.knall = teil(self.ordner)
	self.splitterlicht = funken(self.knall, { Shape = Enum.ParticleEmitterShape.Sphere, Speed = NumberRange.new(18, 60), Drag = 3.4, Lifetime = NumberRange.new(0.7, 1.7), Color = ColorSequence.new(WEISS, rgb(175, 130, 255)), Size = zahlen({ 0, 0.6 }, { 0.3, 0.3 }, { 1, 0 }) })
	self.sternregen = funken(self.knall, { Texture = BILD.stern, Shape = Enum.ParticleEmitterShape.Sphere, Speed = NumberRange.new(14, 38), Drag = 3, Lifetime = NumberRange.new(0.8, 1.8), Color = ColorSequence.new(rgb(255, 240, 215), rgb(180, 160, 255)), Size = zahlen({ 0, 1.6 }, { 0.4, 0.9 }, { 1, 0 }), RotSpeed = NumberRange.new(-60, 60) })
	self.druck = funken(self.knall, { Texture = BILD.strich, Shape = Enum.ParticleEmitterShape.Sphere, Orientation = Enum.ParticleOrientation.VelocityParallel, Speed = NumberRange.new(70, 115), Drag = 5, Lifetime = NumberRange.new(0.16, 0.3), Size = zahlen({ 0, 1.5 }, { 0.4, 5 }, { 1, 6 }), Squash = zahlen({ 0, 0.4 }, { 1, 1 }), Transparency = zahlen({ 0, 0.4 }, { 1, 1 }), Color = ColorSequence.new(rgb(240, 225, 255)) })
	self.lichtort = neu("Attachment", { Parent = h })
	self.lampe = neu("PointLight", { Color = VIOLETT, Range = 20, Brightness = 0, Parent = self.lichtort })

	-- Letzter Stern: fliegt einmal um die Blase und in ihre Mitte
	self.letzter = punkt(h, "stern", rgb(255, 250, 235), { Brightness = 5, ZOffset = 0.5 })
	local l0, l1 = neu("Attachment", { Parent = h }), neu("Attachment", { Parent = h })
	self.letztspur = { a0 = l0, a1 = l1, trail = neu("Trail", { Attachment0 = l0, Attachment1 = l1, Texture = BILD.linie, TextureMode = Enum.TextureMode.Stretch, Lifetime = 0.28, MinLength = 0.02, FaceCamera = true, LightEmission = 1, LightInfluence = 0, Brightness = 3, Color = ColorSequence.new(rgb(255, 245, 220), rgb(190, 150, 255)), Transparency = zahlen({ 0, 0 }, { 1, 1 }), WidthScale = zahlen({ 0, 1 }, { 1, 0 }), Enabled = false, Parent = h }) }

	self.ton = neu("Sound", { SoundId = TON, Volume = if self.eigen then 0.9 else 0.55, RollOffMode = Enum.RollOffMode.InverseTapered, RollOffMinDistance = 25, RollOffMaxDistance = 170, Parent = hrp })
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
C.einmal, C.gesichtSetzen = Overcharge.einmal, Overcharge.gesichtSetzen

function C:sternStart(s, start, laenger)
	s.start, s.dauer = start, rng:NextNumber(0.55, 0.8) * (laenger or 1)
	s.w, s.r, s.hoch, s.dreh = rng:NextNumber(0, pi2), rng:NextNumber(15, 24), rng:NextNumber(-3.5, 11), rng:NextNumber(1.6, 2.6)
end
-- Ort auf der Spiralbahn: x 0..1, wird schneller, kreist zum Schluss um den Kern und verschwindet darin
local function bahn(s, x, kern, zieh) -- zieh 0..1: am Ende gerade hinein (ohne weiter zu kreisen)
	local rein = x ^ 1.9
	local r = if x < 0.82 then 1.15 + (s.r - 1.15) * (1 - (rein / 0.686)) else 1.15 * (1 - ((x - 0.82) / 0.18) ^ 1.6)
	local w = s.w + s.dreh * rein + 7 * math.max(0, x - 0.62) / 0.38
	return kern + Vector3.new(math.cos(w) * r, s.hoch * (1 - math.min(1, x / 0.82) ^ 1.5) + math.sin(w) * 0.35 * math.min(r, 1), math.sin(w) * r) * (1 - zieh)
end

-- Form der Blase: Durchmesser, Streckung nach vorn
function C.blasenform(t)
	local a = t - T.knall
	if a <= 0 then return 0, 0 end
	local d = if a < 0.4 then 0.3 + (C.GROESSE * 1.07 - 0.3) * raus(a / 0.4) else C.GROESSE * (1 + 0.07 * math.exp(-5 * (a - 0.4)) * math.cos(pi2 * 1.9 * (a - 0.4)))
	return d, 0.3 * math.exp(-3.4 * a) * math.cos(pi2 * 1.7 * a) * math.min(1, a / 0.05)
end

-- ---------- Ein Bild zum Zeitpunkt t ----------
function C:schritt(t)
	local dt = math.clamp(t - self.tLetzt, 0, 0.1)
	self.tLetzt = t
	local cam = workspace.CurrentCamera
	local oben = cam.CFrame.UpVector
	local schweb = 0.75 * weich(stufe(t, T.sog, 1.65)) * (1 - weich(stufe(t, 3.95, 4.17)))
	local kern = self.kern0 - self.basis + Vector3.yAxis * schweb -- relativ zum Halter
	local vorKnall = t < T.knall
	local ladung = stufe(t, T.sog, T.hinein)
	local hinein = weich(stufe(t, T.hinein, T.still - 0.04)) -- alles faellt in den Kern
	if not self.getan.ton and self.ton.IsLoaded and t < T.hinein then
		self.getan.ton = true
		if math.abs(self.ton.TimePosition - t) > 0.04 then self.ton.TimePosition = t end
	end

	-- Lichtpunkt, zwei Begleiter, spaeter der weisse Punkt
	local p1 = Overcharge.H.raus(stufe(t, T.punkt, T.punkt + 0.18)) * (1 - stufe(t, 1.45, 1.75))
	local weiss = stufe(t, T.hinein + 0.1, T.still) * (if vorKnall then 1 else 0)
	local flacker = 1 + 0.08 * math.sin(t * 31)
	self.licht1[1](kern, (1.5 * p1 + 2.2 * weiss) * flacker, 0.75 * math.max(p1, weiss), oben)
	self.licht1[2](kern, (1.15 * p1 * (1 + 0.8 * math.exp(-math.max(0, t - T.punkt) * 9)) + 1.5 * weiss) * flacker, math.max(p1, weiss), oben)
	for i, s in self.licht2 do
		local an = raus(stufe(t, 0.38 + i * 0.05, 0.6)) * (1 - stufe(t, 1.45, 1.75))
		local w = t * (2.2 + 3 * t) + i * math.pi
		s(kern + self.rechts * math.cos(w) * 0.2 + self.vorne * math.cos(w) * 0.65 + Vector3.yAxis * math.sin(w) * 0.6, 0.62 * an, an, oben)
	end
	-- Schwarzes Loch
	local lochGr = 1.35 * weich(stufe(t, 1.32, 2.0)) * (1 - hinein) * (1 + 0.03 * math.sin(t * 40))
	self.loch.Size = Vector3.one * math.max(0.05, lochGr)
	self.loch.CFrame = CFrame.new(self.basis + kern)
	self.loch.Transparency = if lochGr > 0.06 then 0 else 1
	local zurKamera = (cam.CFrame.Position - self.basis - kern).Unit
	local glutSicht = stufe(t, 1.3, 1.55) * (1 - stufe(t, T.still - 0.06, T.still))
	local drehung = -(4 * t + 6 * math.max(0, t - T.sog) ^ 2)
	self.glut[1](CFrame.lookAt(kern, kern + zurKamera) * CFrame.Angles(math.rad(90), 0, 0) * CFrame.Angles(0, drehung, 0), lochGr * 2.65, glutSicht)
	self.glut[2](CFrame.new(kern) * CFrame.lookAt(Vector3.zero, zurKamera) * CFrame.Angles(math.rad(14), 0, math.rad(18)) * CFrame.Angles(0, drehung * 0.8, 0), lochGr * 4.6, glutSicht * 0.9)

	-- Sternenkarte: Ringe gegeneinander, steht vor dem Urknall still, loest sich danach auf
	local kt = if t < T.hinein then 1 + 1.6 * ladung elseif t < T.stabil - 0.1 then 0 else 1.3
	self.kartenTempo = (self.kartenTempo or 1) + (kt - (self.kartenTempo or 1)) * math.min(1, dt * 14)
	self.kartenW += dt * self.kartenTempo
	local mitteB = CFrame.new(0, self.boden + 0.08 - self.basis.Y, 0)
	local ks = weich(stufe(t, 0.55, 1.05)) * (1 - weich(stufe(t, 3.3, 4))) * (if t > T.hinein and vorKnall then 0.55 else 1)
	local wachs = 0.5 + 0.5 * raus(stufe(t, 0.55, 1.15))
	for i, k in self.karte do k(mitteB * CFrame.new(0, i * 0.03, 0) * CFrame.Angles(0, self.kartenW * ({ 0.35, -0.6, 1.1 })[i], 0), 12.5 * wachs, ks * (if t >= T.knall then 1 else 0.85)) end
	self.kartenstaub.Rate = if t > 3.2 and t < 3.95 then 150 * self.viel else 0
	self.aufstieg.Rate = if t > 0.6 and t < T.hinein - 0.1 then 45 * self.viel * (0.6 + ladung) else 0
	self.aufstieg.TimeScale = if t > T.hinein and vorKnall then 0.05 else 1

	-- Nebel: bildet sich, faellt in den Kern, kommt nach dem Knall weit und duenn zurueck
	local ns = 0.36 * weich(stufe(t, 0.8, 1.7)) * (1 - stufe(t, T.still - 0.1, T.still))
	local nach = stufe(t, T.knall, T.knall + 0.7)
	for i, n in self.wolken do
		local w = n.w + t * n.v
		local ort = Vector3.new(math.cos(w) * n.r, n.y + 0.3 * math.sin(t + i), math.sin(w) * n.r)
		if vorKnall then n.setz(ort:Lerp(kern, hinein), n.d * (1 - 0.92 * hinein), ns, oben)
		else n.setz(kern:Lerp(Vector3.new(math.cos(w) * n.r * 2.1, n.y, math.sin(w) * n.r * 2.1), raus(nach)), n.d * (0.4 + 1.1 * raus(nach)), 0.27 * stufe(t, T.knall, T.knall + 0.15) * (1 - weich(stufe(t, 3.3, 4.4))), oben) end
	end
	-- Splitter: steigen auf, stehen still, werden weggedrueckt, sinken zurueck
	self.splitterW += dt * (if t < T.hinein then 0.7 + 1.3 * ladung elseif vorKnall then 0 else 0.7)
	local druck = raus(stufe(t, T.knall, T.knall + 0.4))
	local sinken = stufe(t, T.stabil + 0.2, 4.15)
	for i, s in self.splitter do
		local hoch = weich(stufe(t, s.ab, s.ab + 0.75)) * (1 - sinken * sinken)
		local w = s.w + self.splitterW * s.v
		local r = s.r - 0.6 * ladung + 1.8 * druck
		local gr = stufe(t, s.ab, s.ab + 0.2) * (1 - stufe(sinken, 0.8, 1))
		s.teil.Transparency = if gr > 0.02 then 0 else 1
		s.teil.Size = s.gr * math.max(0.05, gr)
		local still = t > T.hinein and vorKnall
		s.teil.CFrame = CFrame.new(self.basis.X + math.cos(w) * r, self.boden + 0.1 + s.y * hoch + (if still then 0 else 0.15 * math.sin(t * 2 + i) * hoch), self.basis.Z + math.sin(w) * r) * s.dreh * CFrame.Angles(self.splitterW * 1.3, self.splitterW * 0.9, 0)
	end

	-- Einstroemen
	local zieh = stufe(t, T.hinein, T.still - 0.03) -- zum Schluss werden alle zugleich hineingezogen
	for _, s in self.sterne do
		local x = (t - s.start) / s.dauer
		if x >= 1 and t < T.hinein - 0.3 then self:sternStart(s, t + 0.02) x = 0 end
		s.setz(if x > 0 and x < 1 then bahn(s, x, kern, zieh * zieh) else kern, s.gr * (if x > 0.82 then 1 - 0.75 * (x - 0.82) / 0.18 else 1), if x > 0 and x < 1 and zieh < 1 then math.min(1, x * 5) else 0, oben)
	end
	for _, s in self.spuren do
		local x = (t - s.start) / s.dauer
		if x > 1.35 and t < T.hinein - 0.35 then s.lief = false self:sternStart(s, t + 0.02, 1.3) s.trail:Clear() x = 0 end
		if x > 0 and x < 1 and zieh < 1 then
			local p = bahn(s, x, kern, zieh * zieh)
			local b = s.br * (1 - 0.6 * x)
			s.a0.Position, s.a1.Position = p + Vector3.yAxis * b, p - Vector3.yAxis * b
			s.trail.Enabled = s.lief == true and da.linie == true and zieh < 0.4
			s.lief = true
		else
			s.trail.Enabled = false
		end
	end
	local zug = weich(stufe(t, T.sog - 0.05, 1.65)) * (1 - stufe(t, T.hinein, T.still - 0.08))
	for _, b in self.stroeme do
		b.beam.Enabled = da.luft == true and zug > 0.02
		if b.beam.Enabled then
			local w = b.w - 1.5 * ladung - 1.2 * ladung * ladung
			local r = b.r * (1 - 0.2 * ladung) * (1 - 0.9 * zieh)
			local aussen = kern + Vector3.new(math.cos(w) * r, b.h * (1 - 0.3 * ladung) * (1 - zieh), math.sin(w) * r)
			local quer = Vector3.new(-math.sin(w), 0, math.cos(w))
			local rein = (kern - aussen).Unit
			b.a0.CFrame = CFrame.lookAt(aussen, aussen + quer) * CFrame.Angles(0, math.rad(90), 0)
			b.a1.CFrame = CFrame.lookAt(kern, kern + (rein - quer * 0.8).Unit) * CFrame.Angles(0, math.rad(90), 0)
			b.beam.CurveSize0, b.beam.CurveSize1 = r * 0.8, r * 0.35
			b.beam.TextureSpeed = 0.7 + 2.2 * ladung
			b.beam.Transparency = zahlen({ 0, 1 }, { 0.3, 1 - 0.55 * zug }, { 0.85, 1 - 0.8 * zug }, { 1, 1 })
		end
	end
	self.sog.CFrame = CFrame.new(self.basis + kern)
	self.sogstaub.Rate = if t > T.sog - 0.1 and t < T.still - 0.62 then 210 * self.viel else 0

	-- Urknall und Blase
	local a = t - T.knall
	local gal = self.galaxie
	if a > 0 then
		local d, e = C.blasenform(t)
		local mitte = self.basis + kern + self.vorne * (d / 2 + 0.8 * raus(stufe(a, 0, 1.2))) + Vector3.yAxis * (1.1 * weich(stufe(t, 2.8, 3.6)) - schweb * stufe(a, 0.2, 0.6))
		mitte = Vector3.new(mitte.X, math.max(mitte.Y, self.boden + d / 2 + 0.6) + 0.15 * math.sin(math.max(0, t - T.stabil) * 2.2), mitte.Z)
		if self.fest then mitte = self.fest end
		self.mitte = mitte
		self.blase.Size = Vector3.new(d * (1 - e * 0.45), d * (1 - e * 0.45), d * (1 + e))
		self.blase.CFrame = CFrame.lookAt(mitte, mitte + self.vorne)
		self.innen.Size, self.innen.CFrame, self.innen.Transparency = self.blase.Size * 0.97, self.blase.CFrame, 1 -- Glas wuerde die Galaxie verdecken
		gal.haut = stufe(a, 0.02, 0.15)
		gal.auf = 0.12 * stufe(a, 0, 0.1) + 0.88 * raus(stufe(a, 0.12, 0.75)) -- erst der Kern, dann entfalten sich die Arme
		gal.tempo = 1 + 9 * math.exp(-a * 3)
		gal.ring = weich(stufe(t, T.stabil, 3.75))
		gal.puls = 0.9 * math.exp(-a * 2.5) + (if t >= T.klang then 0.9 * math.exp(-(t - T.klang) * 4) else 0)
		local m = mitte - self.basis
		self:einmal("knall", t, T.knall, function()
			self.knall.CFrame, self.knall.Size = CFrame.new(self.basis + kern), Vector3.one * 2
			self.splitterlicht:Emit(math.floor(130 * self.viel))
			self.sternregen:Emit(math.floor(34 * self.viel))
			self.druck:Emit(math.floor(30 * self.viel))
		end)
		local b = stufe(a, 0, 0.5)
		self.blitz[1](kern + (m - kern) * b, 10 + 34 * raus(b), 0.95 * (1 - b) ^ 1.6, oben)
		self.blitz[2](kern + (m - kern) * b, 6 + 17 * raus(b), (1 - stufe(a, 0, 0.28)) ^ 1.3, oben)
		self.blitz[3](kern + (m - kern) * b, 30 * (1 - 0.4 * b), (1 - stufe(a, 0, 0.34)) ^ 1.2, oben)
		for i, w in self.wellen do
			local x = stufe(a, w.ab, w.ab + w.dauer)
			w.setz(CFrame.new(m) * w.cf, 3 + (34 + i * 3) * raus(x), if x > 0 then (1 - x) ^ 1.3 else 0)
		end
		local k = stufe(a, 0.02, 0.6)
		self.kugelwelle(m, 3 + 30 * raus(k), if k > 0 then 0.8 * (1 - k) ^ 1.5 else 0, oben)
		local bw = stufe(a, 0.04, 0.8)
		self.bodenwelle(CFrame.new(m.X, self.boden + 0.2 - self.basis.Y, m.Z), 4 + 46 * raus(bw), if bw > 0 then (1 - bw) ^ 1.2 else 0)
		-- Letzter Stern: eine Runde, dann in die Mitte
		local x = stufe(t, T.stern, T.klang)
		local lauf = x > 0 and x < 1
		local w = x * pi2 * 1.15 + 0.6
		local r = d * 0.68 * (1 - stufe(x, 0.72, 1) ^ 1.5)
		local ort = m + self.vorne * math.cos(w) * r + self.rechts * math.sin(w) * r + Vector3.yAxis * math.sin(w + 0.8) * r * 0.45
		self.letzter(ort, 2.4, if lauf then math.min(1, x * 6) else 0, oben)
		local ls = self.letztspur
		ls.a0.Position, ls.a1.Position = ort + Vector3.yAxis * 0.22, ort - Vector3.yAxis * 0.22
		ls.trail.Enabled = x > 0.03 and x < 1 and da.linie == true
	else
		for _, b in self.blitz do b(kern, 0, 0) end
	end
	self.lichtort.Position = if a > 0 and self.mitte then self.mitte - self.basis else kern
	self.lampe.Brightness = if vorKnall then 0.5 * p1 + 1.3 * ladung * (1 - hinein) + 0.8 * weiss else 6 * math.exp(-a * 5) + 0.9 * (1 - stufe(t, T.heim, T.flug))
	self.lampe.Range = if vorKnall then 16 else 36

	-- Gesicht + Haare (schweben in der veraenderten Schwerkraft)
	local luft = weich(stufe(t, 0.7, 1.9)) * (1 - stufe(t, T.knall, T.knall + 0.12))
	local pust = stufe(t, T.knall, T.knall + 0.06) * (1 - stufe(t, 2.95, 3.15))
	self:gesichtSetzen(luft, 0.7 * math.max(luft * ladung, pust), 0.45 * math.sin(math.pi * stufe(t, 0.55, 2)) + 0.35 * math.sin(math.pi * stufe(t, 3.1, 4.2)), pust)
	for i, h in self.haare do
		h.w.C0 = h.c * CFrame.new(0, -0.12 * schweb, 0) * CFrame.Angles(math.sin(t * 2.4 + i) * 0.035 * schweb, 0, math.cos(t * 2 + i) * 0.03 * schweb)
	end
end

function C:weg() -- raeumt alles ausser der Galaxie auf (die gehoert zur Blase)
	if self.tot then return end
	self.tot = true
	for _, h in self.haare do if h.w.Parent then h.w.C0 = h.c end end
	self:gesichtSetzen(0, 0, 0, 0)
	local g = self.galaxie
	g.auf, g.ring, g.haut, g.tempo, g.puls, g.frei = 1, 1, 1, 1, 0, true
	self.innen.Transparency = 1
	self.ordner:Destroy()
	local ton = self.ton
	task.delay(2, function() ton:Destroy() end) -- Nachhall
end

-- ---------- Eigener Spieler: Kamera, Farben, Umgebungston ----------
-- { Zeit, seitlich, vor, hoch, Blick nach vorn, Blick nach oben }
local KAMERA = {
	{ 0, 10.8, 3, 1, 2, -1.6 }, { 0.55, 9.4, 3.4, 0.6, 1.8, -1.4 }, { 1.25, 10, 4.2, -0.9, 1.7, -2.3 }, { 2.1, 9.6, 4.6, -1, 1.9, -2.1 }, { 2.5, 9, 4.6, -0.9, 2.1, -1.9 },
	{ 2.85, 10.9, 7.4, 0.4, 5.6, 0.5 }, { 3.1, 11, 7.5, 0.7, 5.7, 0.6 }, { 4, 11.4, -1.8, 2.4, 6, 0.9 }, { 4.5, 11.4, -2.4, 2.4, 6, 0.7 }, -- seitlich unter 11.5, sonst steckt die Kamera in der Laterne
}
local function kamera(t)
	for i = 2, #KAMERA do
		local b = KAMERA[i]
		if t < b[1] or i == #KAMERA then
			local a = KAMERA[i - 1]
			local x = stufe(t, a[1], b[1])
			x = if a[1] == T.knall then raus(x) else weich(x)
			local k = {}
			for n = 2, 6 do k[n] = a[n] + (b[n] - a[n]) * x end
			return k
		end
	end
end
local function sichtfeld(t)
	if t < T.knall then return -9 * weich(stufe(t, T.sog, T.still)) end
	return 4 * raus(stufe(t, T.knall, T.stabil)) * (1 - weich(stufe(t, T.heim, T.ende))) - 9 + 19 * raus(stufe(t, T.knall, T.knall + 0.18)) - 10 * weich(stufe(t, T.knall + 0.25, T.stabil + 0.2))
end
-- Alle anderen Klaenge beim Spieler leiser drehen; gibt eine Funktion zurueck: setzen(anteil), nil = zurueck
local function daempfer(eigenerTon)
	local toene = {}
	for _, ort in { game:GetService("SoundService"), workspace.CurrentCamera, workspace:FindFirstChild("Map"), eigenerTon.Parent.Parent } do
		if ort then for _, s in ort:GetDescendants() do if s:IsA("Sound") and s ~= eigenerTon then toene[s] = s.Volume end end end
	end
	return function(anteil) for s, v in toene do if s.Parent then s.Volume = v * (anteil or 1) end end end
end

-- o = { figur, blase, innen, ordner, cam, ziel = Vector3 (hier uebernimmt der Flug), tor = Part?, beiKnall = function, weg = BillboardGui (solange ausgeblendet) }
function C.eigen(o)
	local cam, figur = o.cam, o.figur
	local fov = cam.FieldOfView
	local farbe = neu("ColorCorrectionEffect", { Name = "CosmicFarbe", Parent = Lighting })
	local amb, draussen = Lighting.Ambient, Lighting.OutdoorAmbient
	o.eigen = true
	local lauf = figur:spielen("cosmic")
	local e = C.neu(o)
	local leiser = daempfer(e.ton)
	local basis, vorne, rechts = e.basis, e.vorne, e.rechts
	local start = cam.CFrame
	if o.weg then o.weg.Enabled = false end
	local tor = o.tor -- goldenes Tor steht genau dort, wo die Blase entsteht: nur hier lokal ausblenden
	local ok, fehler = pcall(function()
		cam.CameraType = Enum.CameraType.Scriptable
		while true do
			local t = os.clock() - lauf.start
			if t >= T.ende then break end
			if not figur.hrp.Parent then error("Figur weg") end
			local k = kamera(t)
			local cf = CFrame.lookAt(basis + rechts * k[2] + vorne * k[3] + Vector3.yAxis * k[4], basis + vorne * k[5] + Vector3.yAxis * k[6])
			cf = start:Lerp(cf, weich(stufe(t, 0, 0.5)))
			local w = if t < T.hinein then 0.05 * stufe(t, 1.5, T.hinein) ^ 1.5 elseif t < T.knall then 0 else 0.55 * math.exp(-(t - T.knall) * 6)
			local n = t * (if t < T.knall then 22 else 15)
			cam.CFrame = cf * CFrame.new(math.noise(n, 1) * w * 2, math.noise(n, 7) * w * 2, 0) * CFrame.Angles(0, 0, math.noise(n, 13) * w * 0.05)
			cam.FieldOfView = fov + sichtfeld(t)
			e:schritt(t)
			e:einmal("text", t, T.knall + 0.15, function() if o.beiKnall then task.spawn(o.beiKnall) end end)
			-- Umgebung: stiller, blasser, dunkler, blauviolette Schatten; kurz vor dem Urknall am dunkelsten
			local ruhe = weich(stufe(t, 0.15, 0.55)) * (1 - weich(stufe(t, T.heim, T.ende)))
			local tief = weich(stufe(t, T.sog, T.hinein)) * 0.5 + weich(stufe(t, T.hinein, T.still)) * 0.5
			if t >= T.knall then tief = 0.45 * (1 - weich(stufe(t, 3.6, T.ende))) end
			local hell = if t < T.knall then 0 else 0.3 * math.exp(-(t - T.knall) * 9)
			farbe.Brightness = -0.05 * ruhe - 0.2 * tief + hell
			farbe.Contrast, farbe.Saturation = 0.04 * ruhe + 0.06 * tief, -0.2 * ruhe - 0.12 * tief
			farbe.TintColor = WEISS:Lerp(rgb(214, 208, 255), ruhe)
			Lighting.Ambient, Lighting.OutdoorAmbient = amb:Lerp(rgb(52, 40, 110), ruhe * 0.8), draussen:Lerp(rgb(78, 66, 150), ruhe * 0.75)
			leiser(1 - 0.8 * ruhe)
			if tor then tor.LocalTransparencyModifier = weich(stufe(t, 1.7, T.still)) end
			RunService.RenderStepped:Wait()
		end
		-- Uebergabe an den normalen Flug
		cam.FieldOfView = fov
		e.galaxie.frei = true
		local von, camVon = e.mitte, cam.CFrame
		while true do
			local t = os.clock() - lauf.start
			local a = stufe(t, T.ende, T.flug)
			local pos = von:Lerp(o.ziel, a * a) + Vector3.yAxis * math.sin(a * math.pi) * 1.5
			cam.CFrame = camVon:Lerp(CFrame.lookAt(pos - vorne * 24 + Vector3.new(0, 9, 0), pos + vorne * 14), weich(a))
			e.fest = pos
			e:schritt(t)
			if a >= 1 then break end
			RunService.RenderStepped:Wait()
		end
	end)
	cam.FieldOfView = fov
	Lighting.Ambient, Lighting.OutdoorAmbient = amb, draussen
	leiser()
	farbe:Destroy()
	e:weg()
	task.spawn(function() -- Schild und Tor erst wieder da, wenn die Blase weg ist
		for i = 1, 30 do
			task.wait(0.03)
			if tor then tor.LocalTransparencyModifier = 1 - i / 30 end
		end
		if o.weg then o.weg.Enabled = true end
	end)
	if not ok then
		o.blase:Destroy()
		error(fehler, 0)
	end
	return o.blase, o.innen, o.ziel
end

-- Bilder und Ton vorab laden (siehe Overcharge.lua)
function C.laden() H.vorladen(BILD, da, TON) end

return C
