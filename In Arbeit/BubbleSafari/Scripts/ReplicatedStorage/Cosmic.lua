-- Bubble Safari: COSMIC BUBBLE (ModuleScript). Sehr seltene Spezialanimation beim Pusten (1 %, D.COSMIC_CHANCE, wird am Server gezogen). Rein optisch.
-- Koerperbewegung: PusteFigur (Art "cosmic"). Hier: schwarzes Loch, Sternenstroeme, Sternenkarte, Urknall, Galaxie, Ton und beim eigenen Spieler die Kamera.
-- Laeuft nur lokal. Eigener Spieler: Cosmic.eigen(o) (wartet, gibt blase, innen, position zurueck). Mitspieler: Cosmic.neu(o) + :schritt(t) + :weg().
-- Die Galaxie (Cosmic.galaxie) haengt an der Blase, folgt ihr allein durch Flug und Landung und verschwindet mit ihr. Attribut "Sicht" (0..1) an der Blase macht sie blasser.
-- Texturen: UI/cosmic_bauen.py, Tonspur: UI/cosmic2_ton.py, grosse Kulisse beim eigenen Spieler: Weltall.lua, Kamera und Regie: Buehne. Alle Zeiten in Sekunden ab lauf.start und passend zur Tonspur (nicht einzeln verschieben!).
local RunService = game:GetService("RunService")
local Lighting = game:GetService("Lighting")
local Buehne = require(script.Parent:WaitForChild("Buehne"))
local Overcharge = require(script.Parent:WaitForChild("Overcharge"))
local FlugDaten = require(script.Parent:WaitForChild("FlugDaten"))
local Weltall = require(script.Parent:WaitForChild("Weltall"))
local H = Overcharge.H
local stufe, weich, raus, zahlen, neu, teil, funken = H.stufe, H.weich, H.raus, H.zahlen, H.neu, H.teil, H.funken
local C = {}
C.__index = C
C.GROESSE = 9.5 -- Durchmesser der Blase (normal im Flug 7)
local T = { punkt = 0.2, blinzel = 0.38, spiegel = 0.47, wandel = 0.6, loch = 1.4, still = 2.42, hinein = 2.85, weiss = 3.1, atem = 3.15, knall = 3.4, stabil = 4.1, stern = 4.16, klang = 4.58, heim = 4.65, ring = 4.86, ende = 5, flug = 5.75 }
C.T = T
C.uhr = FlugDaten.cosmicUhr -- schritt(t) rechnet in den Zeiten dieser Tabelle, der Ablauf laeuft gedehnt (FlugDaten.DEHNUNG_COSMIC)
local A = Overcharge.BILD
local BILD = {
	glanz = A.glanz, linie = A.linie, luft = A.luft, film = A.film, rand = A.rand, welle = A.welle, strich = A.strich,
	arme = "rbxassetid://115258146983138", gasnebel = "rbxassetid://98278430809345", sterne = "rbxassetid://85978712920438", stern = "rbxassetid://94927191036734", nebel = "rbxassetid://80451524481110",
	glutring = "rbxassetid://80045602796914", saturn = "rbxassetid://102603252390990", tiefe = "rbxassetid://95701187161923", staub1 = "rbxassetid://101304339235511", staub2 = "rbxassetid://132793709170619",
	karte1 = "rbxassetid://127463596100318", karte2 = "rbxassetid://140600564989879", karte3 = "rbxassetid://130830331045085",
}
local da = {} -- [name] = true: Bild ist geladen (Strahlen ohne Bild waeren weisse Flaechen)
local TON = "rbxassetid://87980082973133"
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
	self.dehn = H.dehnVon(blase)
	H.hautMerken(blase, self)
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

local FERTIG = { nebel = 1, sterne = 1, arme = 1, kern = 1, planeten = 9 }
local STUFE = { gasnebel = "nebel", sterne = "sterne", arme = "arme" }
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
	local auf = self.auf * (self.eng or 1) -- eng: vor dem Abschuss schrumpft alles zu einem Punkt (FlugCosmic)
	local an = auf > 0.01 and R > 0.3
	local st = self.st or FERTIG -- waehrend der Geburt erscheinen die Teile nacheinander
	self.w += dt * self.tempo
	local g = R * auf
	self.tiefe(Vector3.zero, R * 2.02, (if an then 0.92 else 0) * s ^ 3 * math.min(1, auf * 2), cam.CFrame.UpVector)
	for i, e in EBENEN do self.ebenen[i](K * CFrame.new(0, e[2] * g, 0) * CFrame.Angles(0, self.w * e[4] + (if i > 3 then 0.12 else 0), 0), g * e[3], if an then e[5] * s * st[STUFE[e[1]]] else 0) end
	local puls = 1 + 0.05 * math.sin(u * 2.3) + self.puls
	local kern = R * math.min(1, auf * 1.6)
	self.kern[1](Vector3.zero, kern * 0.85 * puls, 0.85 * s * st.kern, cam.CFrame.UpVector)
	self.kern[2](Vector3.zero, kern * 0.3 * puls, 0.9 * s * math.max(st.kern, 0.5), cam.CFrame.UpVector)
	self.kern[3](Vector3.zero, kern * 0.7 * puls, 0.5 * s * st.kern, cam.CFrame.UpVector)
	for _, sch in self.schalen do
		sch.rot = K * CFrame.Angles(0, self.w * sch.v, 0)
		sch.teil.CFrame = CFrame.new(self.ort) * sch.rot
		local neuSetzen = math.abs((sch.g or -1) - g) > 0.02 or math.abs((sch.s or -1) - s * st.sterne) > 0.01 or not sch.fertig
		for _, stern in sch.sterne do
			if neuSetzen then stern.setz(stern.ort * g, stern.gr * R * math.min(1, auf * 1.5), if an then s * st.sterne else 0) end
			stern.b.Brightness = (0.35 + 1.9 * (0.5 + 0.5 * math.sin(u * stern.f + stern.p)) ^ 2) * (self.funkel or 1) -- funkeln
		end
		if neuSetzen then sch.g, sch.s, sch.fertig = g, s * st.sterne, da.stern and da.glanz end
	end
	for i, pl in self.planeten do
		local p = PLANETEN[i]
		local da2 = math.clamp((st.planeten - i * 0.05) / 0.16, 0, 1) -- Planeten plustern sich einzeln auf
		da2 = da2 * (1 + 0.5 * math.sin(da2 * math.pi))
		pl.rel = K * CFrame.Angles(math.rad(p[5]), 0, 0) * CFrame.Angles(0, self.w * p[4] + p[6], 0) * CFrame.new(p[1] * g, 0, 0)
		pl.teil.Size = Vector3.one * math.max(0.05, p[2] * 2 * g * da2)
		pl.teil.CFrame = CFrame.new(self.ort) * pl.rel
		pl.teil.Transparency = if an and da2 > 0.02 then (if s > 0.95 then 0 else 1 - s) else 1
		if pl.ring then pl.ring(CFrame.new(pl.rel.Position) * K * CFrame.Angles(math.rad(24), 0, math.rad(16)), p[2] * 4.6 * g * da2, if an then s else 0) end
	end
	-- Staubring: anders geneigt als die Galaxie
	local kr = K * CFrame.Angles(math.rad(-16), 0, math.rad(20))
	local rg = R * (0.75 + 0.25 * self.ring)
	self.staub[1](kr * CFrame.Angles(0, u * 0.35, 0), rg * 3.2, self.ring * s)
	self.staub[2](kr * CFrame.new(0, R * 0.03, 0) * CFrame.Angles(0, u * 0.55, 0), rg * 3.3, self.ring * s)
	for i, sts in self.staubsterne do
		local w = sts.w + u * 0.5
		sts.setz((kr * CFrame.new(math.cos(w) * sts.r * rg, 0, -math.sin(w) * sts.r * rg)).Position, sts.gr * R * (0.7 + 0.5 * math.sin(u * 4 + i * 2)), self.ring * s)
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
	local cf, dehn = cam.CFrame, self.dehn
	local h, b = H.dehnen(dehn, cf.UpVector), H.dehnen(dehn, cf.RightVector)
	self.film(ort, br * h, 0.95 * an2, cf.UpVector, breit * b / h)
	local w = if math.abs(breit - 1) > 0.02 then 0 else H.randWinkel(dehn, cf)
	local oben, quer = cf.UpVector * math.cos(w) + cf.RightVector * math.sin(w), cf.RightVector * math.cos(w) - cf.UpVector * math.sin(w)
	h, b = H.dehnen(dehn, oben), H.dehnen(dehn, quer)
	self.rand(ort, br * 1.136 * h, (0.6 + 0.08 * math.sin(u * 2)) * an2, oben, breit * b / h) -- Ring liegt im Bild bei 88 %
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
	self.gross = self.eigen -- eigener Spieler: das Loch oeffnet sich riesig vor dem Deck (Weltall.lua), die kleinen Teile um den Kopf entfallen
	self.kernZiel = Weltall.lochOrt(Vector3.new(hrp.Position.X, hrp.Position.Y - 2.7, hrp.Position.Z), self.vorne) - self.basis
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
	self.wenig = Buehne.wenigBlitz()
	self.strahl = punkt(h, "glanz", rgb(245, 235, 255), { Brightness = 5, ZOffset = 0.6 })
	self.spiegel = punkt(h, "sterne", rgb(225, 215, 255), { Brightness = 3, ZOffset = 0.3 })
	self.dunkel = punkt(h, "tiefe", rgb(8, 3, 26), { LightEmission = 0, ZOffset = 0.05 })
	self.saum = punkt(h, "rand", rgb(175, 80, 255), { Brightness = 3, ZOffset = 0.4 })
	self.haende = { char:FindFirstChild("RightHand") or char:FindFirstChild("Right Arm") or kopf, char:FindFirstChild("LeftHand") or char:FindFirstChild("Left Arm") or kopf }
	self.finger = {}
	for i = 1, math.ceil(10 * viel) do self.finger[i] = punkt(h, "stern", if i % 3 == 0 then rgb(255, 190, 240) else rgb(225, 210, 255), { Brightness = 3, ZOffset = 0.5 }) end
	self.raumringe = {}
	for i = 1, 4 do self.raumringe[i] = punkt(h, "rand", if i % 2 == 0 then rgb(160, 130, 255) else rgb(225, 170, 255), { Brightness = 1.4 }) end
	self.sternbilder = {}
	for i = 1, 3 do self.sternbilder[i] = scheibe(h, "karte2", rgb(200, 190, 255), { Brightness = 2.5 }) end
	self.landring = scheibe(h, "welle", rgb(200, 160, 255), { Brightness = 2.5 })
	self.staubort = neu("Attachment", { Parent = h })
	self.staubwolke = funken(self.staubort, { Texture = BILD.stern, SpreadAngle = Vector2.new(180, 180), Speed = NumberRange.new(0.6, 2.4), Drag = 2, Acceleration = Vector3.new(0, 1.5, 0), Lifetime = NumberRange.new(0.35, 0.8), Color = ColorSequence.new(WEISS, rgb(185, 140, 255)), Size = zahlen({ 0, 0.4 }, { 0.5, 0.25 }, { 1, 0 }) })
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
		local f = ({ rgb(150, 95, 255), rgb(95, 130, 255), rgb(215, 130, 255), rgb(92, 86, 112) })[i % 4 + 1]
		local p = neu(if i % 2 == 0 then "WedgePart" else "CornerWedgePart", { Name = "Splitter", Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false, Color = f, Material = if i % 4 == 3 then Enum.Material.Slate else Enum.Material.SmoothPlastic, Reflectance = if i % 4 == 3 then 0 else 0.15, Transparency = 1, Size = Vector3.one * 0.1, Parent = self.ordner })
		self.splitter[i] = { teil = p, w = i / 10 * pi2 / viel, r = rng:NextNumber(2.8, 4.8), y = rng:NextNumber(0.9, 5), gr = Vector3.new(rng:NextNumber(0.18, 0.34), rng:NextNumber(0.35, 0.75), rng:NextNumber(0.18, 0.34)), ab = 0.7 + i * 0.05, dreh = CFrame.Angles(i, i * 2, i * 3), v = rng:NextNumber(0.5, 1) }
	end
	self.splitterW = 0
	-- Sterne auf Spiralbahnen
	self.sterne = {}
	for i = 1, math.ceil(48 * viel) do
		local hell = i % 8 == 0
		self.sterne[i] = { setz = punkt(h, if i % 3 == 0 then "stern" else "glanz", ({ WEISS, rgb(185, 160, 255), rgb(150, 185, 255), rgb(255, 165, 235) })[i % 4 + 1], { Brightness = if hell then 3.5 else 2 }), gr = if hell then 1.5 elseif i % 3 == 0 then rng:NextNumber(0.6, 0.95) else rng:NextNumber(0.22, 0.42) }
		self:sternStart(self.sterne[i], T.loch - 0.15 + (i / (48 * viel)) * 0.6)
	end
	-- Sternschnuppen + Lichtspuren
	self.spuren = {}
	for i = 1, math.ceil(12 * viel) do
		local a0, a1 = neu("Attachment", { Parent = h }), neu("Attachment", { Parent = h })
		local f = ({ BLAU, MAGENTA, VIOLETT, WEISS })[i % 4 + 1]
		self.spuren[i] = { a0 = a0, a1 = a1, br = if i % 4 == 3 then 0.12 else rng:NextNumber(0.2, 0.42), trail = neu("Trail", { Attachment0 = a0, Attachment1 = a1, Texture = BILD.linie, TextureMode = Enum.TextureMode.Stretch, Lifetime = 0.2, MinLength = 0.02, FaceCamera = true, LightEmission = 0.8, LightInfluence = 0, Brightness = 2,
			Color = ColorSequence.new(WEISS:Lerp(f, 0.35), f), Transparency = zahlen({ 0, 0.1 }, { 1, 1 }), WidthScale = zahlen({ 0, 1 }, { 1, 0.1 }), Enabled = false, Parent = h }) }
		self:sternStart(self.spuren[i], T.loch - 0.1 + i * 0.05, 1.3)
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
	self.letztspur = { a0 = l0, a1 = l1, trail = neu("Trail", { Attachment0 = l0, Attachment1 = l1, Texture = BILD.linie, TextureMode = Enum.TextureMode.Stretch, Lifetime = 0.42, MinLength = 0.02, FaceCamera = true, LightEmission = 1, LightInfluence = 0, Brightness = 3, Color = ColorSequence.new(rgb(255, 245, 220), rgb(190, 150, 255)), Transparency = zahlen({ 0, 0 }, { 1, 1 }), WidthScale = zahlen({ 0, 1 }, { 1, 0 }), Enabled = false, Parent = h }) }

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

-- Form der Blase: erst klein und harmlos, nach dem Urknall Durchmesser und Streckung nach vorn
function C.blasenform(t)
	local a = t - T.knall
	if a <= 0 then return 1.2 * raus(stufe(t, 0.1, 0.24)) + 0.35 * weich(stufe(t, 0.24, 0.7)) + 0.85 * weich(stufe(t, 0.8, 1.6)), 0 end
	local d = if a < 0.34 then 0.3 + (C.GROESSE * 1.12 - 0.3) * raus(a / 0.34) else C.GROESSE * (1 + 0.12 * math.exp(-4.6 * (a - 0.34)) * math.cos(pi2 * 1.8 * (a - 0.34)))
	return d, 0.3 * math.exp(-3.4 * a) * math.cos(pi2 * 1.7 * a) * math.min(1, a / 0.05)
end
local function uhr(t) -- so schnell laeuft die Zeit fuer alles Kosmische: steht still, faellt hinein, steht wieder, wird geboren
	if t < T.still then return 1 elseif t < T.hinein then return 0.02 elseif t < T.weiss then return 1 elseif t < T.knall then return 0.02 end
	return 1 + 1.2 * math.exp(-(t - T.knall) * 3)
end

-- ---------- Ein Bild zum Zeitpunkt t ----------
function C:schritt(t)
	local dt = math.clamp(t - self.tLetzt, 0, 0.1)
	self.tLetzt = t
	local cam = workspace.CurrentCamera
	local oben = cam.CFrame.UpVector
	local gang = uhr(t)
	self.z = (self.z or 0) + gang * dt
	local z = self.z
	local vorKnall = t < T.knall
	if vorKnall then self.schweb = 0.8 * (self.figur.hub or 0) end
	local schweb = self.schweb
	local kern = self.kern0 - self.basis + Vector3.yAxis * schweb -- relativ zum Halter
	local ladung = stufe(t, T.loch, T.still)
	local klein1 = if self.gross then 0 else 1
	local kernNah = kern -- Platz vor dem Ring, dort endet die fertige Blase
	if self.gross then kern = kern:Lerp(self.kernZiel, weich(stufe(t, 0.8, 1.38))) + Vector3.yAxis * 2.5 * math.sin(math.pi * stufe(t, 0.8, 1.38)) end
	local hinein = weich(stufe(t, T.hinein, T.weiss - 0.02)) -- alles faellt in den Kern
	local licht = if self.wenig then 0.3 else 1
	if not self.getan.ton and self.ton.IsLoaded and t < T.hinein then
		self.getan.ton = true
		local echt = FlugDaten.cosmicEcht(t)
		if math.abs(self.ton.TimePosition - echt) > 0.04 then self.ton.TimePosition = echt end
	end
	self.figur.film.Transparency = if t < 0.1 then 0.45 else 1

	-- Kleine Blase mit einem einzelnen Stern darin; spaeter der weisse Punkt
	local gal = self.galaxie
	local klein = C.blasenform(t)
	local zurKamera = (cam.CFrame.Position - self.basis - kern).Unit
	if vorKnall then
		local ort = (self.figur.ringMitte.Position - self.basis + self.vorne * klein / 2):Lerp(kern, weich(stufe(t, 0.1, 0.4)))
		kern = if t < T.wandel then ort else kern
		self.blase.Size, self.blase.CFrame = Vector3.one * math.max(klein, 0.05), CFrame.lookAt(self.basis + kern, self.basis + kern + self.vorne)
		self.innen.Size, self.innen.CFrame, self.innen.Transparency = self.blase.Size * 0.97, self.blase.CFrame, 1
		gal.haut, gal.auf = 1 - weich(stufe(t, 1.5, 1.95)), 0
	end
	local blinzeln = 1 - 0.96 * Buehne.glocke(t, T.blinzel, 0.035)
	local p1 = raus(stufe(t, T.punkt, T.punkt + 0.14)) * (1 - stufe(t, 1.4, 1.65)) * blinzeln
	local weiss = if vorKnall then stufe(t, T.weiss - 0.06, T.weiss) else 0
	local glueh = 1 + 1.1 * weich(stufe(t, T.atem, 3.36)) -- im letzten Atemzug wird der Punkt immer heller
	local flacker = 1 + 0.08 * math.sin(z * 31)
	self.licht1[1](kern, (1.3 * p1 + 1.5 * weiss * glueh) * flacker, 0.75 * math.max(p1, weiss), oben)
	self.licht1[2](kern, (0.95 * p1 * (1 + 0.9 * math.exp(-math.max(0, t - T.punkt) * 9)) + 1.1 * weiss * glueh) * flacker, math.max(p1, weiss), oben)
	self.strahl(kern, 0.13 + 0.07 * weiss * math.sin(t * 50), weiss * weich(stufe(t, T.atem, T.atem + 0.1)), oben, 40 + 70 * weich(stufe(t, T.atem, 3.36))) -- feiner waagerechter Lichtstrahl
	-- Einen Augenblick spiegelt sich der ganze Sternenhimmel auf der Haut, spaeter wird die Blase innen dunkel
	self.spiegel(kern + zurKamera * klein * 0.3, klein * 0.98, math.max(Buehne.glocke(t, T.spiegel, 0.075), 0.7 * Buehne.fenster(t, 0.9, 1.3, 1.6, 1.9)), oben)
	self.dunkel(kern, klein * 1.02, 0.96 * weich(stufe(t, 0.75, 1.3)) * (1 - stufe(t, 1.7, 1.95)), oben)
	self.saum(kern, klein * 1.2, 0.9 * Buehne.fenster(t, 0.7, 1.2, 1.7, 2), oben)
	for i, s in self.licht2 do
		local an = raus(stufe(t, 0.95 + i * 0.05, 1.15)) * (1 - stufe(t, 1.5, 1.75))
		local w = z * (2.2 + 3 * z) + i * math.pi
		s(kern + self.rechts * math.cos(w) * 0.3 + self.vorne * math.cos(w) * 1.05 + Vector3.yAxis * math.sin(w) * 0.95, 0.62 * an, an, oben)
	end
	-- Kleine Sterne zwischen den Fingern
	for i, s in self.finger do
		local hand = self.haende[i % 2 + 1]
		local an = weich(stufe(t, 0.84 + i * 0.03, 1.05)) * (1 - stufe(t, 1.55, 1.8))
		local w = z * (3 + i * 0.4) + i * 1.9
		s(hand.Position - self.basis + Vector3.new(math.cos(w) * 0.42, 0.2 + 0.28 * math.sin(w * 1.3 + i), math.sin(w) * 0.42), 0.42 * (0.75 + 0.35 * math.sin(z * 9 + i * 2)), an, oben)
	end
	-- Schwarzes Loch mit Gluthring, Ringe der Raumverzerrung ziehen sich darum zusammen
	local lochGr = klein1 * 1.95 * weich(stufe(t, 1.3, 2.25)) * (1 - hinein) * (1 + 0.03 * math.sin(z * 40))
	self.loch.Size = Vector3.one * math.max(0.05, lochGr)
	self.loch.CFrame = CFrame.new(self.basis + kern)
	self.loch.Transparency = if lochGr > 0.06 then 0 else 1
	local glutSicht = stufe(t, 1.32, 1.6) * (1 - stufe(t, T.weiss - 0.06, T.weiss))
	local drehung = -(4 * z + 6 * math.max(0, z - 1.3) ^ 2)
	self.glut[1](CFrame.lookAt(kern, kern + zurKamera) * CFrame.Angles(math.rad(90), 0, 0) * CFrame.Angles(0, drehung, 0), lochGr * 2.65, glutSicht)
	self.glut[2](CFrame.new(kern) * CFrame.lookAt(Vector3.zero, zurKamera) * CFrame.Angles(math.rad(14), 0, math.rad(18)) * CFrame.Angles(0, drehung * 0.8, 0), lochGr * 4.6, glutSicht * 0.9)
	local raum = klein1 * Buehne.fenster(t, 1.45, 1.95, 2.95, T.weiss)
	for i, r in self.raumringe do
		local x = (z * 0.8 + i / #self.raumringe) % 1
		r(kern, (1.8 + 8.5 * (1 - x) ^ 1.4) * (1 - 0.95 * hinein), 0.42 * math.sin(x * math.pi) * raum, oben)
	end
	for i, s in self.sternbilder do
		local ort = -self.rechts * 11 + self.vorne * (i * 7.5 - 11) + Vector3.yAxis * (3.2 + (i % 2) * 2.6)
		s(CFrame.lookAt(ort:Lerp(kern, hinein), ort:Lerp(kern, hinein) + self.rechts) * CFrame.Angles(math.rad(-90), 0, 0) * CFrame.Angles(0, z * 0.12 * (if i == 2 then -1 else 1), 0), (10 + i) * (1 - 0.9 * hinein), klein1 * 0.75 * Buehne.fenster(t, 1.45 + i * 0.12, 1.9 + i * 0.12, 3, T.weiss))
	end

	-- Sternenkarte am Boden: Ringe gegeneinander, steht mit der Zeit still, loest sich zum Schluss auf
	self.kartenW += dt * gang * (1 + 1.6 * ladung)
	local mitteB = CFrame.new(0, self.boden + 0.08 - self.basis.Y, 0)
	local ks = weich(stufe(t, 0.75, 1.35)) * (1 - weich(stufe(t, 4.5, 4.95))) * (if t > T.hinein and vorKnall then 0.4 else 1)
	local wachs = 0.5 + 0.5 * raus(stufe(t, 0.75, 1.5))
	for i, k in self.karte do k(mitteB * CFrame.new(0, i * 0.03, 0) * CFrame.Angles(0, self.kartenW * ({ 0.35, -0.6, 1.1 })[i], 0), 12.5 * wachs, ks * (if vorKnall then 0.85 else 1)) end
	self.kartenstaub.Rate = if t > 4.45 and t < 4.92 then 170 * self.viel else 0
	self.aufstieg.Rate = if t > T.wandel and t < T.still then 45 * self.viel * (0.6 + ladung) else 0
	self.aufstieg.TimeScale = if gang < 0.5 then 0.02 else 1
	local landring = stufe(t, T.ring, T.ring + 0.5)
	self.landring(mitteB * CFrame.new(0, 0.12, 0), 2 + 12 * raus(landring), if landring > 0 then (1 - landring) ^ 1.2 else 0) -- letzter Ring unter den Fuessen

	-- Nebel: bildet sich, faellt in den Kern, kommt nach dem Knall weit und duenn zurueck
	local ns = klein1 * 0.38 * weich(stufe(t, 1, 1.9)) * (1 - stufe(t, T.weiss - 0.08, T.weiss))
	local nach = stufe(t, T.knall, T.knall + 0.7)
	for i, n in self.wolken do
		local w = n.w + z * n.v
		local ort = Vector3.new(math.cos(w) * n.r, n.y + 0.3 * math.sin(z + i), math.sin(w) * n.r)
		if vorKnall then n.setz(ort:Lerp(kern, hinein), n.d * (1 - 0.92 * hinein), ns, oben)
		else n.setz(kern:Lerp(Vector3.new(math.cos(w) * n.r * 2.1, n.y, math.sin(w) * n.r * 2.1), raus(nach)), n.d * (0.4 + 1.1 * raus(nach)), klein1 * 0.25 * stufe(t, T.knall, T.knall + 0.15) * (1 - weich(stufe(t, 4.2, 4.95))), oben) end
	end
	-- Splitter und Steine: steigen auf, werden herangezogen, stehen still, werden weggedrueckt und loesen sich am Ende in Sternenstaub auf
	self.splitterW += dt * gang * (0.7 + 1.5 * ladung)
	local druck = raus(stufe(t, T.knall, T.knall + 0.4))
	for i, s in self.splitter do
		local hoch = weich(stufe(t, s.ab, s.ab + 0.8))
		local w = s.w + self.splitterW * s.v
		local r = s.r - 1.1 * ladung ^ 2 * (1 - druck) + 1.6 * druck
		local weg = stufe(t, 4.55 + i * 0.025, 4.7 + i * 0.025)
		local gr = klein1 * stufe(t, s.ab, s.ab + 0.2) * (1 - weg)
		s.teil.Transparency = if gr > 0.02 then 0 else 1
		s.teil.Size = s.gr * math.max(0.05, gr)
		s.teil.CFrame = CFrame.new(self.basis.X + math.cos(w) * r, self.boden + 0.1 + s.y * hoch + 0.15 * math.sin(z * 2 + i) * hoch, self.basis.Z + math.sin(w) * r) * s.dreh * CFrame.Angles(self.splitterW * 1.3, self.splitterW * 0.9, 0)
		if weg > 0 and not self.gross then self:einmal("splitter" .. i, t, 0, function() self.staubort.Position = s.teil.Position - self.basis self.staubwolke:Emit(5) end) end
	end

	-- Einstroemen: Sterne laufen auf der kosmischen Uhr und bleiben deshalb mitten auf ihrer Bahn stehen
	local zieh = stufe(t, T.hinein, T.weiss - 0.03) -- zum Schluss werden alle zugleich hineingezogen
	for _, s in self.sterne do
		local x = (z - s.start) / s.dauer
		if x >= 1 and t < T.still - 0.05 then self:sternStart(s, z + 0.02) x = 0 end
		s.setz(if x > 0 and x < 1 then bahn(s, x, kern, zieh * zieh) else kern, s.gr * (if x > 0.82 then 1 - 0.75 * (x - 0.82) / 0.18 else 1), if x > 0 and x < 1 and zieh < 1 then math.min(1, x * 5) else 0, oben)
	end
	for _, s in self.spuren do
		local x = (z - s.start) / s.dauer
		if x > 1.35 and t < T.still - 0.2 then s.lief = false self:sternStart(s, z + 0.02, 1.3) s.trail:Clear() x = 0 end
		if x > 0 and x < 1 and zieh < 1 then
			local p = bahn(s, x, kern, zieh * zieh)
			local b = s.br * (1 - 0.6 * x)
			s.a0.Position, s.a1.Position = p + Vector3.yAxis * b, p - Vector3.yAxis * b
			s.trail.Enabled = s.lief == true and da.linie == true
			s.lief = true
		else
			s.trail.Enabled = false
		end
	end
	local zug = klein1 * weich(stufe(t, T.loch - 0.1, 1.95)) * (1 - stufe(t, 2.92, T.weiss - 0.03))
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
			b.beam.TextureSpeed = if gang < 0.5 then 0 else 0.7 + 2.2 * ladung
			b.beam.Transparency = zahlen({ 0, 1 }, { 0.3, 1 - 0.55 * zug }, { 0.85, 1 - 0.8 * zug }, { 1, 1 })
		end
	end
	self.sog.CFrame = CFrame.new(self.basis + kern)
	self.sogstaub.Rate = if t > T.loch - 0.1 and t < T.still - 0.06 then 210 * self.viel else 0
	self.sogstaub.TimeScale = if gang < 0.5 then 0.02 else 1
	self:einmal("leer", t, T.weiss, function() self.sogstaub:Clear() end)

	-- Urknall und Blase
	local a = t - T.knall
	if a > 0 then
		local d, e = C.blasenform(t)
		local mitte = self.basis + kernNah + self.vorne * (d / 2 + 0.8 * raus(stufe(a, 0, 1.2))) + Vector3.yAxis * ((1.1 - schweb) * weich(stufe(a, 0.2, 1)))
		mitte = Vector3.new(mitte.X, math.max(mitte.Y, self.boden + d / 2 + 0.6) + 0.15 * math.sin(math.max(0, t - T.stabil) * 2.2), mitte.Z)
		if self.gross then mitte = (self.basis + self.kernZiel):Lerp(mitte, weich(stufe(a, 0.12, 0.95))) end -- entsteht im Loch und schwebt dann heran
		if self.fest then mitte = self.fest end
		self.mitte = mitte
		self.blase.Size = Vector3.new(d * (1 - e * 0.45), d * (1 - e * 0.45), d * (1 + e))
		self.blase.CFrame = CFrame.lookAt(mitte, mitte + self.vorne)
		self.innen.Size, self.innen.CFrame, self.innen.Transparency = self.blase.Size * 0.97, self.blase.CFrame, 1 -- Glas wuerde die Galaxie verdecken
		-- Das Universum entsteht im Zeitraffer: Licht, Nebel, Sterne, Spiralarme, Kern, Planeten, Staubring, Regenbogenhaut
		gal.auf = 0.35 + 0.65 * raus(stufe(a, 0.02, 0.5))
		gal.st = { nebel = weich(stufe(a, 0.06, 0.24)), sterne = weich(stufe(a, 0.18, 0.36)), arme = weich(stufe(a, 0.28, 0.5)), kern = weich(stufe(a, 0.42, 0.58)), planeten = a - 0.5 }
		gal.ring = weich(stufe(a, 0.58, 0.95))
		gal.haut = 0.45 * stufe(a, 0.02, 0.12) + 0.55 * weich(stufe(a, 0.62, 0.95))
		gal.tempo = 1 + 11 * math.exp(-a * 2.6)
		gal.funkel = 1 + 1.3 * Buehne.fenster(t, 4.15, 4.3, 4.6, 5)
		gal.puls = 0.9 * math.exp(-a * 2.5) + (if t >= T.klang then 0.9 * math.exp(-(t - T.klang) * 4) else 0)
		local m = mitte - self.basis
		self:einmal("knall", t, T.knall, function()
			self.knall.CFrame, self.knall.Size = CFrame.new(self.basis + kern), Vector3.one * 2
			self.splitterlicht:Emit(math.floor(130 * self.viel))
			self.sternregen:Emit(math.floor(34 * self.viel))
			self.druck:Emit(math.floor(30 * self.viel))
		end)
		local b = stufe(a, 0, 0.5)
		self.blitz[1](kern + (m - kern) * b, 10 + 34 * raus(b), 0.85 * licht * (1 - b) ^ 1.6, oben)
		self.blitz[2](kern + (m - kern) * b, 6 + 15 * raus(b), 0.9 * licht * (1 - stufe(a, 0, 0.24)) ^ 1.3, oben)
		self.blitz[3](kern + (m - kern) * b, 30 * (1 - 0.4 * b), licht * (1 - stufe(a, 0, 0.34)) ^ 1.2, oben)
		for i, w in self.wellen do
			local x = stufe(a, w.ab, w.ab + w.dauer)
			w.setz(CFrame.new(m) * w.cf, 3 + (36 + i * 4) * raus(x), if x > 0 then (1 - x) ^ 1.3 else 0)
		end
		local k = stufe(a, 0.02, 0.6)
		self.kugelwelle(m, 3 + 30 * raus(k), if k > 0 then 0.8 * (1 - k) ^ 1.5 else 0, oben)
		local bw = stufe(a, 0.04, 0.8)
		self.bodenwelle(CFrame.new(m.X, self.boden + 0.2 - self.basis.Y, m.Z), 4 + 46 * raus(bw), if bw > 0 then (1 - bw) ^ 1.2 else 0)
		-- Kleiner Komet: zieht im Bogen durch das Innere der Blase und verglueht im Kern der Galaxie
		local x = stufe(t, T.stern, T.klang)
		local p0, p1b = (Vector3.yAxis * 0.42 - self.vorne * 0.5 + self.rechts * 0.3) * d, (self.vorne * 0.55 - Vector3.yAxis * 0.35 + self.rechts * 0.35) * d
		local q = x * x * (3 - 2 * x) * 0.5 + x * 0.5
		local ort = m + p0 * (1 - q) ^ 2 + p1b * 2 * q * (1 - q)
		self.letzter(ort, 1.9, if x > 0 and x < 1 then math.min(1, x * 6) else 0, oben)
		local ls = self.letztspur
		ls.a0.Position, ls.a1.Position = ort + Vector3.yAxis * 0.2, ort - Vector3.yAxis * 0.2
		ls.trail.Enabled = x > 0.03 and x < 1 and da.linie == true
	else
		for _, b in self.blitz do b(kern, 0, 0) end
	end
	self.lichtort.Position = if a > 0 and self.mitte then self.mitte - self.basis else kern
	self.lampe.Brightness = if vorKnall then 0.6 * p1 + 1.3 * ladung * (1 - hinein) + 0.9 * weiss * glueh else 6 * licht * math.exp(-a * 5) + 0.9 * (1 - stufe(t, T.heim, T.flug))
	self.lampe.Range = if vorKnall then 16 else 36

	-- Gesicht + Haare (schweben in der veraenderten Schwerkraft)
	local luft = weich(stufe(t, T.atem, 3.32)) * (1 - stufe(t, T.knall, T.knall + 0.08))
	local pust = math.sin(math.pi * stufe(t, 0.06, 0.24)) + stufe(t, T.knall, T.knall + 0.05) * (1 - stufe(t, 3.8, 3.95))
	local staun = 0.35 * Buehne.fenster(t, 0.3, 0.42, 0.6, 0.75) + 0.6 * Buehne.fenster(t, 0.75, 0.9, 1.4, 1.6) + 0.55 * Buehne.fenster(t, 2.4, 2.6, 3.05, 3.2) + 0.7 * Buehne.fenster(t, 3.95, 4.15, 4.7, 4.95)
	self:gesichtSetzen(luft, 0.8 * math.max(Buehne.fenster(t, 1.45, 1.7, 2.25, 2.45), luft, pust * 0.7), staun, math.min(1, pust))
	local leicht = stufe(t, 1.9, 2.5) * (1 - stufe(t, 4.7, 4.9))
	for i, h in self.haare do
		h.w.C0 = h.c * CFrame.new(0, -0.12 * leicht, 0) * CFrame.Angles(math.sin(t * 2.4 + i) * 0.035 * leicht, 0, math.cos(t * 2 + i) * 0.03 * leicht)
	end
end

function C:weg() -- raeumt alles ausser der Galaxie auf (die gehoert zur Blase)
	if self.tot then return end
	self.tot = true
	for _, h in self.haare do if h.w.Parent then h.w.C0 = h.c end end
	self:gesichtSetzen(0, 0, 0, 0)
	local g = self.galaxie
	g.auf, g.ring, g.haut, g.tempo, g.puls, g.frei, g.st, g.funkel = 1, 1, 1, 1, 0, true, nil, nil
	if self.figur.film.Parent then self.figur.film.Transparency = 0.45 end
	self.innen.Transparency = 1
	self.ordner:Destroy()
	local ton = self.ton
	task.delay(2, function() ton:Destroy() end) -- Nachhall
end

-- ---------- Eigener Spieler: Kamera, Farben, Umgebungston (Ablauf in Buehne.eigen) ----------
-- { Zeit, Winkel (0 = von vorn, 90 = von rechts), Abstand, hoch, Blick nach vorn, Blick nach oben, Neigung, Blickfeld }. Seitlich unter 12.8, sonst steckt die Kamera in der Laterne
local KAMERA = {
	{ 0, 74, 11.2, 1, 2, -2, 0, 0 }, { 0.3, 84, 8, 0.4, 1.8, -0.4, 0, -5 }, { 0.6, 122, 9, -0.6, 4, 2.2, 0, 4 }, { 1, 154, 11, -2.2, 8, 7.5, -3, 12 }, { 1.4, 156, 12, -2.4, 9, 7, -3, 12 }, { 1.95, 138, 14.5, -1.6, 9, 4.6, -5, 11 }, { 2.42, 165, 14, -2.9, 10, 5.4, -6, 15 },
	{ 2.72, 173, 13, -2.8, 10, 5.4, -3, 11 }, { 3.08, 177, 11, -2.2, 10, 5.2, 0, 5 }, { 3.4, 179, 10, -2, 10, 5, 0, 0 },
	{ 3.56, 177, 17, -2.9, 10, 5.6, 3, 17 }, { 4.1, 150, 16, -2, 8, 4.6, 0, 13 }, { 4.62, 135, 14.4, 0, 6, 3.4, -2, 10 }, { 5, 131, 14, 0.4, 5.4, 3.1, 0, 8 },
}
function C.eigen(o)
	return Buehne.eigen(o, {
		art = "cosmic", modul = C, knall = T.knall, ende = T.ende, flug = T.flug, textAb = T.knall + 0.75, kamera = KAMERA, ruhe = { 0, 150, 15.5, -1.4, 8, 4, 0, 12 }, uhr = C.uhr, eng = 1.25,
		impact = { rgb(238, 225, 255), rgb(14, 2, 40) }, schatten = 0.5, torWeg = { 0.25, 0.55 }, hudAb = 0.44, flugKamera = { 24, 9, 14 }, spaetZurueck = true,
		leise = function(t) return 1 - 0.88 * Buehne.fenster(t, 0.45, 1, 4.6, 5) end,
		wackeln = function(t)
			local stoss = if o.all then o.all.wack else 0
			if t >= T.knall then return 0.7 * math.exp(-(t - T.knall) * 5) end
			return stoss + 0.06 * stufe(t, 1.6, T.still) ^ 1.5 * (1 - stufe(t, T.still, T.still + 0.05)) + 0.04 * Buehne.fenster(t, T.hinein, 2.95, 3.05, T.weiss)
		end,
		start = function(e, _, lauf)
			e.galaxie.frei = false
			local E = FlugDaten.cosmicEcht
			o.all = Weltall.neu({ hrp = o.figur.hrp, cam = o.cam, ordner = o.ordner, start = lauf.start, mitte = function() return e.mitte, e.blase.Size.Y end },
				{ wandel = E(T.wandel), loch = E(T.loch), still = E(T.still), hinein = E(T.hinein), weiss = E(T.weiss), knall = E(T.knall), stabil = E(T.stabil), ende = E(T.ende), flug = E(T.flug) })
		end,
		-- Licht und Himmel macht Weltall; hier nur der letzte dunkle Atemzug vor dem Urknall
		stimmung = function(t, _, farbe, licht)
			local tief = if t < T.knall then weich(stufe(t, 2.95, 3.2)) else 0
			local hell = if t < T.knall then 0 else 0.22 * math.exp(-(t - T.knall) * 8) * licht
			local an = Buehne.fenster(t, T.wandel, 1.3, T.heim, T.ende)
			farbe.Brightness = -0.2 * tief + hell
			farbe.Contrast, farbe.Saturation = 0.08 * an + 0.06 * tief, 0.1 * an
			farbe.TintColor = WEISS:Lerp(rgb(238, 226, 255), an)
		end,
		flugBild = function(e) e.galaxie.frei = true end,
	})
end

C.BILD, C.da = BILD, da -- fuer FlugTeile
-- Bilder und Ton vorab laden (siehe Overcharge.lua)
function C.laden() task.spawn(Weltall.laden) H.vorladen(BILD, da, TON) end

return C
