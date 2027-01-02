-- Bubble Safari: DIVINE BREATH (ModuleScript). Seltenste Spezialanimation beim Pusten (0,1 %, D.DIVINE_CHANCE, wird am Server gezogen). Rein optisch.
-- Aus einer winzigen Samenblase waechst ein riesiger Baum aus Licht, hebt die Figur ueber die Wolken, und seine Blueten fuellen die Blase. Kulisse beim eigenen Spieler: Lichtbaum.lua, Koerperbewegung: PusteFigur (Art "divine").
-- Hier: Blase mit Goldhaut, Ringe und Funken, kleiner Baum fuer Mitspieler, Hub der Figur, Ton, Kamera, Farben und Anzeige.
-- Laeuft nur lokal. Eigener Spieler: Divine.eigen(o) (wartet, gibt blase, innen, position zurueck). Mitspieler: Divine.neu(o) + :schritt(t) + :weg().
-- Die Goldhaut (Divine.haut) haengt an der Blase, folgt ihr durch Flug und Landung und verschwindet mit ihr. Attribut "Sicht" (0..1) an der Blase macht sie blasser.
-- Alle Zeiten (T) in echten Sekunden ab lauf.start und passend zur Tonspur UI/divine3_ton.py (nicht einzeln verschieben!). Bilder: UI/lichtbaum_bauen.py, aeltere UI/divine_bauen.py.
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Players = game:GetService("Players")
local Overcharge = require(script.Parent:WaitForChild("Overcharge"))
local H = Overcharge.H
local stufe, weich, raus, zahlen, neu, teil, funken = H.stufe, H.weich, H.raus, H.zahlen, H.neu, H.teil, H.funken
local W = {}
local Lichtbaum = require(script.Parent:WaitForChild("Lichtbaum"))
W.__index = W
W.GROESSE = 10.5 -- Durchmesser der Blase (normal im Flug 7)
local Buehne = require(script.Parent:WaitForChild("Buehne"))
local T = { samen = 0.3, boden = 1.7, wurzel = 1.95, stamm = 2.9, ast = 3.7, heben = 3.9, oben = 6.05, bluehen = 6.5, atem = 7.2, puste = 7.9, knall = 9.3, sturm = 9.9, zurueck = 10.35, ende = 12, flug = 12.7 }
local HUB = 420 -- so hoch hebt der Ast die Figur (Studs)
W.T = T
local A = Overcharge.BILD
local BILD = {
	glanz = A.glanz, linie = A.linie, welle = A.welle,
	haut1 = "rbxassetid://114209621293905", haut2 = "rbxassetid://92804481107276", glanzlicht = "rbxassetid://88230715213330", regenring = "rbxassetid://113616366155275", -- aus Tornado
	blasenrand = Lichtbaum.BILD.blasenrand, blaseninnen = Lichtbaum.BILD.blaseninnen, bluete = Lichtbaum.BILD.bluete, blatt = Lichtbaum.BILD.blatt, feder = Lichtbaum.BILD.petal, samen = Lichtbaum.BILD.samen, faden = Lichtbaum.BILD.faden, goldring = Lichtbaum.BILD.goldring, -- aus den Bildern in Konzepte/blasen-divine-baum (feder = Bluetenblatt)
	portal1 = "rbxassetid://92874175038442", portal2 = "rbxassetid://109517304616860", portal3 = "rbxassetid://80392428734352", mitte = "rbxassetid://80615619186726", siegel = "rbxassetid://125085669507859", halo = "rbxassetid://128968178179228", -- Ringe im Flug
	umlauf = "rbxassetid://107234536226019", zier1 = "rbxassetid://72346845223971", goldmini = "rbxassetid://73087629292079", stern = "rbxassetid://115757032027887", saeule = "rbxassetid://87124149909802", goldband = "rbxassetid://129649464499255",
}
local da = {} -- [name] = true: Bild ist geladen (Strahlen ohne Bild waeren weisse Flaechen)
local TON = "rbxassetid://103099432180167"
local function rgb(r, g, b) return Color3.fromRGB(r, g, b) end
local WEISS, CREME, GOLD, TIEF = rgb(255, 255, 255), rgb(255, 246, 214), rgb(255, 208, 92), rgb(255, 170, 40)
local ROSA, CYAN, VIOLETT = rgb(255, 176, 226), rgb(150, 238, 255), rgb(206, 170, 255)
local rng = Random.new()
local pi2, rad = math.pi * 2, math.rad
local FLACH = Overcharge.FLACH
local HOCH = Vector3.yAxis
local function kreis(w, r, y) return Vector3.new(math.cos(w) * r, y, -math.sin(w) * r) end
local function glockeBei(t, m, b) return math.exp(-((t - m) / b) ^ 2) end
local function fenster(t, a, b, c, d) return weich(stufe(t, a, b)) * (1 - weich(stufe(t, c, d))) end

-- ---------- Bausteine (wie in Tornado.lua) ----------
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
local function breite(o, b)
	if math.abs(b - o.d) > 0.01 * o.d or o.d < 0 then
		o.d = b
		o.b.Width0, o.b.Width1 = b, b
	end
end
-- Bild, das immer zur Kamera schaut; achse = Richtung nach oben im Bild, breit = Breite zu Hoehe
local function zeig(o, ort, d, sicht, achse, breit)
	if not an(o, if d > 0.02 then sicht else 0) then return end
	local h = achse * (d / 2)
	o.a0.Position, o.a1.Position = ort + h, ort - h
	breite(o, d * (breit or 1))
end
-- Flache Scheibe in der XZ-Ebene von cf
local function leg(o, cf, d, sicht, farbe)
	if not an(o, if d > 0.02 then sicht else 0) then return end
	o.a0.CFrame, o.a1.CFrame = cf * CFrame.new(-d / 2, 0, 0) * FLACH, cf * CFrame.new(d / 2, 0, 0) * FLACH
	breite(o, d)
	if farbe then o.b.Color = ColorSequence.new(farbe) end
end
local function scheibe(eltern, bild, hell, farbe, emission)
	return strahl(eltern, bild, { FaceCamera = false, Brightness = hell or 1.5, LightEmission = emission or 0.7, Color = ColorSequence.new(farbe or WEISS) })
end
-- ---------- Goldhaut der legendaeren Blase ----------
local S = {}
S.__index = S
function W.haut(blase)
	local ordner = neu("Folder", { Name = "Goldhaut" })
	local self = setmetatable({ blase = blase, ordner = ordner, form = Vector3.one, auf = 1, sicht = 1, uhr = rng:NextNumber(0, 20), hell = 0, reif = 1 }, S)
	self.dehn = H.dehnVon(blase)
	H.hautMerken(blase, self)
	self.nabe = teil(ordner, { Name = "Nabe" })
	local n = self.nabe
	self.hinten = strahl(n, "haut2", { LightEmission = 0.1, Brightness = 1, ZOffset = -0.5, Color = ColorSequence.new(rgb(206, 196, 255)) })
	self.kernschein = strahl(n, "glanz", { LightEmission = 0.9, Brightness = 1.3, ZOffset = -0.3, Color = ColorSequence.new(rgb(255, 214, 110)) })
	self.baender = { strahl(n, "blaseninnen", { LightEmission = 0.55, Brightness = 1.5, ZOffset = -0.1 }), strahl(n, "blaseninnen", { LightEmission = 0.7, Brightness = 1.1, ZOffset = -0.25, Color = ColorSequence.new(GOLD) }) } -- fliessende Goldbaender
	self.bluete, self.bluete2 = strahl(n, "bluete", { LightEmission = 0.25, Brightness = 1.5, ZOffset = -0.12 }), strahl(n, "bluete", { LightEmission = 0.5, Brightness = 1.1, ZOffset = -0.2, Color = ColorSequence.new(rgb(255, 214, 170)) })
	self.federn = {}
	for i = 1, 6 do self.federn[i] = { b = strahl(n, if i % 3 == 0 then "blatt" else "feder", { LightEmission = 0.3, Brightness = 1.5, ZOffset = 0 }), w = i * pi2 / 6, r = 0.34 + 0.09 * (i % 3), neig = CFrame.Angles(rad(20 + 35 * (i % 3)), 0, rad(-40 + 40 * (i % 2))), v = 0.55 + 0.15 * (i % 3), g = 0.24 + 0.05 * (i % 3) } end
	self.lage1 = strahl(n, "haut1", { LightEmission = 0.12, Brightness = 1.1, ZOffset = 0.1 })
	self.regen = { strahl(n, "blasenrand", { LightEmission = 0.3, Brightness = 1.35, ZOffset = 0.16 }), strahl(n, "blasenrand", { LightEmission = 0.5, Brightness = 1, ZOffset = 0.17 }) }
	self.licht = strahl(n, "glanzlicht", { LightEmission = 0.8, Brightness = 1.7, ZOffset = 0.2, Color = ColorSequence.new(rgb(255, 228, 150)) })
	self.rand = strahl(n, "glanzlicht", { LightEmission = 0.5, Brightness = 2, ZOffset = 0.19, Color = ColorSequence.new(GOLD) })
	self.schein = strahl(n, "glanz", { LightEmission = 0.9, Brightness = 1.2, ZOffset = -0.7, Color = ColorSequence.new(GOLD) })
	self.umlauf = scheibe(n, "goldring", 1.8, nil, 0.5)
	self.sterne = {}
	for i = 1, 8 do self.sterne[i] = { b = strahl(n, "stern", { LightEmission = 0.8, Brightness = 2.2, ZOffset = 0.3 }), ab = -9, dauer = 1, n = HOCH } end
	ordner.Parent = blase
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
	local oben = cam.UpVector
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
	local function lage(o, wo, w, g, sicht)
		local o1 = oben * math.cos(w) + cam.RightVector * math.sin(w)
		local quer = cam.RightVector * math.cos(w) - oben * math.sin(w)
		local h, b = (o1 * f).Magnitude * H.dehnen(dehn, o1), (quer * f).Magnitude * H.dehnen(dehn, quer)
		zeig(o, wo, g * h, sicht, o1, b / h)
	end
	self.lage1.b.Color = ColorSequence.new(Color3.fromHSV((u * 0.1) % 1, 0.22, 1), Color3.fromHSV((u * 0.1 + 0.4) % 1, 0.22, 1))
	lage(self.hinten, -zurKamera.Unit * r * 0.3, -u * 0.5, 2 * r * 0.99, 0.2 * s)
	lage(self.lage1, ort, u * 0.4 + 0.3 * math.sin(u * 0.9), d, 0.34 * s)
	local reif = self.reif * s
	lage(self.regen[1], ort, u * 0.22, d * 1.012, 0.95 * s)
	lage(self.regen[2], ort, 2.2 - u * 0.16, d * 1.012, 0.5 * s)
	lage(self.rand, ort, math.pi + u * 0.2, d * 0.995, 0.3 * s)
	lage(self.licht, ort, 0.05 * math.sin(u * 1.1), d, 0.95 * s)
	zeig(self.schein, Vector3.zero, r * (2.9 + self.hell), math.min(0.5, 0.1 + 0.36 * self.hell) * s, oben)
	-- Lichtkern mit kreisenden Goldblaeschen; beim Tier (Sicht klein) fast weg
	local k = s * math.clamp(self.sicht * 1.6 - 0.6, 0, 1)
	local puls = 1 + 0.1 * math.sin(u * 4.2)
	local wo = HOCH * math.sin(u * 1.8) * r * 0.06
	zeig(self.kernschein, wo, r * 1.3 * puls, 0.3 * k, oben)
	local q = s * math.clamp(self.sicht * 1.3 - 0.3, 0.12, 1) -- beim Tier bleiben die Baender nur zart
	lage(self.baender[1], Vector3.zero, 0.5 * math.sin(u * 0.5) + u * 0.12, 2 * r * (0.97 + 0.03 * math.sin(u * 1.3)), 0.95 * q)
	lage(self.baender[2], -zurKamera.Unit * r * 0.2, 2.4 - u * 0.3, 2 * r * 0.86, 0.5 * q)
	local bp = (0.6 + 0.4 * self.reif) * k -- Bluete in der Mitte atmet und dreht sich langsam
	zeig(self.bluete2, wo, r * 1.5 * puls, 0.45 * bp, oben * math.cos(0.5 - u * 0.3) + cam.RightVector * math.sin(0.5 - u * 0.3))
	zeig(self.bluete, wo, r * 1.12 * (1 + 0.05 * math.sin(u * 2.3)), 0.98 * bp, oben * math.cos(u * 0.35) + cam.RightVector * math.sin(u * 0.35))
	for i, b in self.federn do
		local fw = b.w + u * b.v
		local o1 = oben * math.cos(fw * 1.3 + b.w) + cam.RightVector * math.sin(fw * 1.3 + b.w)
		zeig(b.b, b.neig * kreis(fw, r * b.r * 1.35, 0), r * b.g * (if i % 3 == 0 then 1.25 else 1), 0.95 * k * self.reif, o1, if i % 3 == 0 then 0.5 else 0.8)
	end
	-- Goldener Ring um die ganze Blase, leicht geneigt
	leg(self.umlauf, CFrame.Angles(0, u * 0.35, 0) * CFrame.Angles(rad(19), 0, 0) * CFrame.Angles(0, u * 0.5, 0), r * 2 * 1.5 * (0.6 + 0.4 * self.reif), 0.9 * reif)
	for _, st in self.sterne do
		local x = (u - st.ab) / st.dauer
		if x >= 1 then
			local q = rng:NextUnitVector()
			if q:Dot(zurKamera) < 0 then q = -q end
			st.n, st.ab, st.dauer, st.g = q, u + rng:NextNumber(0, 0.7), rng:NextNumber(0.35, 0.8), rng:NextNumber(0.25, 0.55)
			x = -1
		end
		zeig(st.b, st.n * r * 1.02, r * (st.g or 0.3), if x > 0 then math.sin(x * math.pi) * reif else 0, oben)
	end
	self.blase.Transparency = if da.blasenrand and da.glanzlicht then 1 else 0 -- die Haut ersetzt die einfache Kugel
end
-- ---------- Ablauf ----------
-- o = { figur, blase, innen, ordner, eigen }
function W.neu(o)
	local char, hrp = o.figur.char, o.figur.hrp
	local self = setmetatable({ figur = o.figur, char = char, hrp = hrp, blase = o.blase, innen = o.innen, eigen = o.eigen == true, getan = {}, tLetzt = 0, q = Vector3.zero, qv = Vector3.zero, puls = 0, hoch = 0 }, W)
	self.ordner = neu("Folder", { Name = "Divine", Parent = o.ordner or workspace })
	self.vorne, self.rechts = hrp.CFrame.LookVector, hrp.CFrame.RightVector
	local kopf = char:FindFirstChild("Head") or hrp
	self.kopf = kopf
	local hum = char:FindFirstChildOfClass("Humanoid")
	local r15 = char:FindFirstChild("UpperTorso") ~= nil
	self.basis0 = hrp.Position + HOCH * (kopf.Position.Y - hrp.Position.Y) -- ruhiger Punkt am Kopf; alle Orte sind relativ dazu
	self.basis = self.basis0
	self.boden = hrp.Position.Y - hrp.Size.Y / 2 - (if r15 and hum then hum.HipHeight else 2) + 0.12 - self.basis.Y
	self.halter = teil(self.ordner, { Name = "Halter", CFrame = CFrame.new(self.basis) })
	local h = self.halter
	local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	local viel = if self.eigen then (if touch then 0.65 else 1) else (if touch then 0.45 else 0.7)
	self.viel = viel
	self.galaxie = W.haut(o.blase) -- Name wie bei Cosmic: gehoert zur Blase und bleibt bis zu ihrem Ende
	self.galaxie.auf, self.galaxie.reif = 0, 0
	self.vorCF = CFrame.lookAt(Vector3.zero, self.vorne)
	self.koerper = neu("Highlight", { Name = "Goldwelle", Adornee = char, FillColor = GOLD, OutlineColor = CREME, FillTransparency = 1, OutlineTransparency = 1, DepthMode = Enum.HighlightDepthMode.Occluded, Parent = self.ordner })

	-- Mitspieler: Samenblase, kleiner Baum, Lichtfaeden und fallende Bluetenblaetter neben der Figur
	if not self.eigen then
		self.samen, self.samenhof = strahl(h, "samen", { LightEmission = 0.3, Brightness = 1.5 }), strahl(h, "glanz", { LightEmission = 1, Brightness = 1.4, Color = ColorSequence.new(GOLD) })
		self.baumOrt = self.vorne * 15 + self.rechts * 4.5
		local p = RaycastParams.new()
		p.FilterDescendantsInstances = { char, self.ordner }
		local r = workspace:Raycast(self.basis + self.baumOrt + HOCH * 8, HOCH * -40, p)
		self.baumOrt = Vector3.new(self.baumOrt.X, if r then r.Position.Y - self.basis.Y else self.boden - 3, self.baumOrt.Z)
		self.baum = Lichtbaum.klein(self.ordner, CFrame.new(self.basis + self.baumOrt) * CFrame.Angles(0, rng:NextNumber(0, 6), 0), 0.95)
		self.faeden = {}
		for i = 1, 6 do self.faeden[i] = { b = strahl(h, "faden", { LightEmission = 0.9, Brightness = 2, Segments = 12 }), q = rng:NextUnitVector() } end
		self.blaetter = {}
		for i = 1, math.ceil(20 * viel) do self.blaetter[i] = { b = strahl(h, if i % 4 == 0 then "blatt" else "feder", { LightEmission = 0.15, Brightness = 1.3 }), w = i * 2.4, r = rng:NextNumber(3, 12), ab = rng:NextNumber(), v = rng:NextNumber(0.16, 0.28), g = rng:NextNumber(0.5, 0.9), p = rng:NextNumber(0, 6) } end
	end

	-- Blase ist fertig: Ringe, Lichtausbruch, Blueten und Funken
	self.ereignis = {}
	local function ring(bild, ab, dauer, von, bis, cf, hell, farbe, em) table.insert(self.ereignis, { b = scheibe(h, bild, hell, farbe, em), ab = ab, dauer = dauer, von = von, bis = bis, cf = cf }) end
	local vor = self.vorCF * CFrame.Angles(rad(90), 0, 0)
	ring("welle", T.puste, 0.6, 1, 9, vor, 2, GOLD, 0.7)
	for i = 0, 5 do ring(({ "welle", "umlauf", "regenring" })[i % 3 + 1], T.knall + 0.02 + i * 0.035, 0.75 + 0.05 * i, 6, 27 + 3 * i, self.vorCF * CFrame.Angles(rad(i * 31), rad(i * 47), rad(i * 23)), 2, ({ GOLD, WEISS, ROSA })[i % 3 + 1], 0.6) end
	self.blitz, self.blitzstern = strahl(h, "glanz", { LightEmission = 1, Brightness = 2.6, ZOffset = 1, Color = ColorSequence.new(CREME) }), strahl(h, "stern", { LightEmission = 1, Brightness = 2, ZOffset = 1.2 })
	self.knall = teil(self.ordner)
	self.wurf = funken(self.knall, { Texture = BILD.feder, LightEmission = 0.15, Color = ColorSequence.new(WEISS), Shape = Enum.ParticleEmitterShape.Sphere, Speed = NumberRange.new(14, 44), Drag = 2.6, Acceleration = Vector3.new(0, -4, 0), Lifetime = NumberRange.new(1, 2.2), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-220, 220),
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.3), NumberSequenceKeypoint.new(0.12, 1.1, 0.4), NumberSequenceKeypoint.new(0.85, 1, 0.4), NumberSequenceKeypoint.new(1, 0) }) })
	self.glitzer = funken(self.knall, { Texture = BILD.stern, Shape = Enum.ParticleEmitterShape.Sphere, Speed = NumberRange.new(12, 58), Drag = 3.4, Acceleration = Vector3.new(0, -5, 0), Lifetime = NumberRange.new(0.6, 2), Size = zahlen({ 0, 0.8 }, { 0.4, 0.45 }, { 0.6, 0.6 }, { 1, 0 }), Color = ColorSequence.new(CREME, GOLD), RotSpeed = NumberRange.new(-120, 120) })
	self.lampe = neu("Attachment", { Parent = h })
	self.lampenlicht = neu("PointLight", { Color = rgb(255, 214, 130), Range = 24, Brightness = 0, Parent = self.lampe })

	self.ton = neu("Sound", { Name = "DivineTon", SoundId = TON, Volume = if self.eigen then 0.95 else 0.6, RollOffMode = Enum.RollOffMode.InverseTapered, RollOffMinDistance = 30, RollOffMaxDistance = 220, Parent = if self.eigen then game:GetService("Players").LocalPlayer:WaitForChild("PlayerGui") else hrp }) -- eigener Ton ohne Richtung, sonst springt er im Kopfhoerer ganz auf ein Ohr
	self.ton:Play()
	self.gesicht = kopf:FindFirstChildOfClass("FaceControls")
	return self
end
W.einmal, W.gesichtSetzen = Overcharge.einmal, Overcharge.gesichtSetzen

-- Der Ast hebt die Figur: nur auf dem eigenen Bildschirm, der Server und die Mitspieler sehen sie weiter auf dem Steg stehen. Muss vor der Kamera laufen (Buehne)
function W:hebung(t)
	local x = math.clamp((t - T.heben) / (T.oben - T.heben), 0, 1)
	local hoch = if t >= T.zurueck or self.tot then 0 else HUB * (0.35 * x ^ 2 * (3 - 2 * x) + 0.65 * x ^ 1.7)
	if hoch > 0 or self.stand then
		if not self.stand then self.stand, self.fest0 = self.hrp.CFrame, self.hrp.Anchored end
		if hoch > 0 then
			self.hrp.Anchored = true
			self.hrp.CFrame = self.stand + HOCH * hoch
		else
			self.hrp.CFrame = self.stand
			self.hrp.AssemblyLinearVelocity = Vector3.zero
			self.hrp.Anchored = self.fest0
			self.stand = nil
		end
	end
	self.hoch = hoch
	self.basis = self.basis0 + HOCH * hoch
	return hoch
end

-- Durchmesser der Blase: waechst in einem langen Atemzug, geht zum Schluss mit einem Ruck auf
local function durchmesser(t)
	if t < T.puste then return 0 end
	local a = t - T.knall
	if a < 0 then
		local x = stufe(t, T.puste, T.knall)
		return W.GROESSE * (0.06 + 0.7 * weich(x) ^ 0.85) * (1 + 0.02 * math.sin(t * 21) * x)
	end
	local x = stufe(a, 0, 0.11)
	if x < 1 then return W.GROESSE * (0.76 + 0.34 * raus(x)) end
	return W.GROESSE * (1 + 0.1 * math.exp(-7 * (a - 0.11)) * math.cos(pi2 * 2.6 * (a - 0.11)))
end

-- ---------- Ein Bild zum Zeitpunkt t ----------
function W:schritt(t)
	local dt = math.clamp(t - self.tLetzt, 0, 0.1)
	self.tLetzt = t
	local cam = workspace.CurrentCamera.CFrame
	local oben = cam.UpVector
	local viel, boden = self.viel, self.boden
	self.halter.CFrame = CFrame.new(self.basis)
	if not self.getan.ton and self.ton.IsLoaded and t < T.atem then -- Ton an die Bewegung angleichen (falls er spaeter geladen hat)
		self.getan.ton = true
		if math.abs(self.ton.TimePosition - t) > 0.04 then self.ton.TimePosition = t end
	end
	local nach = t - T.knall

	-- Blase
	local gal = self.galaxie
	local d = durchmesser(t)
	for _ = 1, 2 do -- Haut schwingt wie eine Feder
		local h = dt / 2
		self.qv += (self.q * -380 - self.qv * 7.5) * h
		self.q += self.qv * h
	end
	local function klemm(v) return math.clamp(v, -0.2, 0.26) end
	gal.form = Vector3.one + Vector3.new(klemm(self.q.X), klemm(self.q.Y), klemm(self.q.Z))
	local mund = self.vorne * 1.15 + HOCH * -0.15
	local kern = mund + self.vorne * (0.3 + d / 2 + 0.7 * raus(stufe(nach, 0, 0.6)))
	kern = Vector3.new(kern.X, math.max(kern.Y, boden + d / 2 + 0.5) + (if nach > 0 then math.sin(nach * 2.4) * 0.18 else 0), kern.Z)
	if self.fest then kern = self.fest - self.basis end -- Uebergabe: der Flug bestimmt den Ort
	self.kern = kern
	if d > 0 then
		self.mitte = self.basis + kern
		self.blase.Size = Vector3.one * math.max(d, 0.05)
		self.blase.CFrame = CFrame.new(self.mitte)
		self.innen.Size, self.innen.CFrame, self.innen.Transparency = self.blase.Size * 0.97, self.blase.CFrame, 1
		gal.auf = 1
	end
	self.puls *= math.exp(-dt * 5)
	gal.hell = math.min(1.2, self.puls + 0.35 * fenster(t, T.puste, T.puste + 0.3, T.knall - 0.1, T.knall + 0.1))
	gal.reif = math.max(0.35 * stufe(t, T.puste + 0.3, T.knall), weich(stufe(t, T.knall + 0.02, T.knall + 0.45)))
	self.figur.film.Transparency = if t < T.samen or (t > T.atem and t < T.puste) then 0.45 else 1
	self:einmal("knall", t, T.knall, function()
		self.qv += (self.vorne * self.vorne - Vector3.one / 3) * 8.5
		self.puls = 1.1
		self.knall.CFrame, self.knall.Size = CFrame.new(self.basis + kern), Vector3.one * 7
		self.wurf:Emit(math.floor(70 * viel))
		self.glitzer:Emit(math.floor(200 * viel))
	end)
	for _, e in self.ereignis do
		local x = stufe(t, e.ab, e.ab + e.dauer)
		leg(e.b, CFrame.new(kern) * e.cf * CFrame.Angles(0, t * 1.5, 0), e.von + (e.bis - e.von) * raus(x), if x > 0 and not (self.eigen and nach > 0) then 0.7 * (1 - x) ^ 1.6 else 0)
	end
	local bl = stufe(nach, 0, 0.34)
	zeig(self.blitz, kern, 10 + 12 * raus(bl), if nach >= 0 then (if self.eigen then 0.4 else 0.6) * (1 - bl) ^ 2.4 else 0, oben)
	zeig(self.blitzstern, kern, 10 + 22 * raus(bl), if nach >= 0 then (1 - bl) ^ 1.3 else 0, oben)
	local glut = 0.22 * fenster(t, T.ast, T.heben + 0.2, 5.4, 6) + 0.35 * math.exp(-((t - T.knall - 0.04) / 0.12) ^ 2)
	self.koerper.FillTransparency, self.koerper.OutlineTransparency = 1 - math.min(glut, 0.7), 1 - math.min(glut * 1.4, 0.9)
	self.lampe.Position = if t < T.puste then self.vorne * 2 else kern
	self.lampenlicht.Brightness = 1.1 * fenster(t, T.samen, T.boden, T.flug - 0.5, T.flug) + 0.8 * self.puls

	if self.baum then -- Mitspieler
		local x = stufe(t, T.samen, T.boden)
		local p = (mund + self.vorne * 0.4):Lerp(self.baumOrt + HOCH * 0.4, weich(x)) + HOCH * 3 * math.sin(math.pi * x)
		local da2 = stufe(t, T.samen - 0.12, T.samen) * (1 - stufe(t, T.boden + 0.1, T.wurzel))
		zeig(self.samen, p, 0.8 + 0.5 * x, da2, oben)
		zeig(self.samenhof, p, 3 + x, 0.4 * da2, oben)
		local waechst = 1 - math.exp(-5 * math.max(0, (t - T.wurzel) / 2.6)) * math.cos(4 * math.max(0, t - T.wurzel) / 2.6)
		self.baum(waechst * (1 - weich(stufe(t, T.ende - 0.4, T.ende + 0.5))))
		for i, f in self.faeden do
			local s = fenster(t, T.atem + 0.1 * i, T.puste, T.knall, T.knall + 0.5) * 0.85
			if an(f.b, s) then
				local von, bis = self.baumOrt + HOCH * 12 + f.q * 5, kern + f.q * d * 0.25
				local l = (bis - von).Magnitude
				f.b.a0.CFrame = CFrame.lookAlong(von, -HOCH + f.q * 0.4) * CFrame.Angles(0, rad(90), 0)
				f.b.a1.CFrame = CFrame.lookAlong(bis, bis - von) * CFrame.Angles(0, rad(90), 0)
				f.b.b.CurveSize0, f.b.b.CurveSize1, f.b.b.Width0, f.b.b.Width1 = l * 0.3, l * 0.4, 0.25, 0.6
			end
		end
		local s = fenster(t, 4, 5, T.ende - 0.3, T.flug)
		for _, k in self.blaetter do
			local y = (k.ab + t * k.v) % 1
			local w = k.p + t * 2
			zeig(k.b, kreis(k.w + 0.4 * math.sin(t + k.p), k.r, 8 - 11 * y), k.g, s * math.min(1, 8 * y * (1 - y)), oben * math.cos(w) + cam.RightVector * math.sin(w), 0.3 + 0.5 * math.abs(math.cos(t * 2.3 + k.p)))
		end
	end

	-- Gesicht: pusten, staunen beim Samen, Schreck beim Anheben, Staunen ueber den Wolken, tief Luft holen
	local staun = 0.5 * fenster(t, 0.6, 1, 1.7, 1.95) + 0.9 * fenster(t, 2, 2.2, 4.6, 5.2) + 0.8 * fenster(t, 6.1, 6.4, 7, 7.2) + 0.6 * fenster(t, 9.6, 9.8, 11, 11.4)
	self:gesichtSetzen(stufe(t, T.atem + 0.1, T.puste - 0.05) * (1 - stufe(t, T.knall, T.knall + 0.25)), 0.85 * fenster(t, T.atem, T.atem + 0.3, T.knall + 0.1, T.knall + 0.3), staun, math.max(stufe(t, T.puste - 0.08, T.puste + 0.05) * (1 - stufe(t, T.knall + 0.1, T.knall + 0.3)), math.sin(math.pi * stufe(t, 0.12, 0.4))))
end

function W:weg() -- raeumt alles ausser der Goldhaut auf (die gehoert zur Blase)
	if self.tot then return end
	self.tot = true
	if self.hrp.Parent then self:hebung(0) end
	self:gesichtSetzen(0, 0, 0, 0)
	if self.figur.film.Parent then self.figur.film.Transparency = 0.45 end
	local g = self.galaxie
	g.form, g.auf, g.reif, g.hell = Vector3.one, 1, 1, 0
	self.innen.Transparency = 1
	self.ordner:Destroy()
	local ton = self.ton
	task.delay(2, function() ton:Destroy() end) -- Nachhall
end

-- ---------- Seltenheitsanzeige ----------
function W.anzeige(warten) -- warten: Sekunden bis zum Einblenden (Bilder laden schon vorher)
	local pg = Players.LocalPlayer:FindFirstChildOfClass("PlayerGui")
	if not pg then return end
	local gui = neu("ScreenGui", { Name = "DivineAnzeige", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 60, Parent = pg })
	local huelle = neu("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.76), Size = UDim2.fromScale(0.6, 0.23), BackgroundTransparency = 1, Parent = gui })
	neu("UIAspectRatioConstraint", { AspectRatio = 5, Parent = huelle })
	local schnitt = neu("Frame", { AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ClipsDescendants = true, Parent = huelle }) -- wird von links nach rechts schmaler
	local r = neu("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Parent = schnitt })
	local schrift = Font.fromEnum(Enum.Font.Garamond) -- edle Serifenschrift
	schrift.Weight = Enum.FontWeight.Bold
	local verlauf = ColorSequence.new({ ColorSequenceKeypoint.new(0, rgb(255, 250, 220)), ColorSequenceKeypoint.new(0.45, rgb(255, 216, 104)), ColorSequenceKeypoint.new(0.6, rgb(226, 150, 34)), ColorSequenceKeypoint.new(1, rgb(255, 232, 150)) })
	neu("ImageLabel", { Name = "Schatten", BackgroundTransparency = 1, Image = BILD.glanz, ImageColor3 = rgb(50, 24, 0), ImageTransparency = 0.25, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.45), Size = UDim2.fromScale(1, 1.5), Parent = r })
	neu("ImageLabel", { Name = "Schatten", BackgroundTransparency = 1, Image = BILD.glanz, ImageColor3 = rgb(255, 176, 50), ImageTransparency = 0.55, ZIndex = 2, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.45), Size = UDim2.fromScale(1, 1.3), Parent = r })
	local function zeile(text, y, h, rand)
		local l = neu("TextLabel", { BackgroundTransparency = 1, FontFace = schrift, Text = text, TextScaled = true, TextColor3 = WEISS, AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, y), Size = UDim2.fromScale(0.78, h), ZIndex = 3, Parent = r })
		neu("UIGradient", { Color = verlauf, Rotation = 90, Parent = l })
		neu("UIStroke", { Color = rgb(96, 52, 4), Thickness = rand, Transparency = 0.1, Parent = l })
		local g = neu("TextLabel", { BackgroundTransparency = 1, FontFace = schrift, Text = text, TextScaled = true, TextColor3 = WEISS, AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, y), Size = UDim2.fromScale(0.78, h), ZIndex = 4, Parent = r })
		return neu("UIGradient", { Rotation = 18, Transparency = zahlen({ 0, 1 }, { 0.42, 1 }, { 0.5, 0.05 }, { 0.58, 1 }, { 1, 1 }), Offset = Vector2.new(-1, 0), Parent = g }) -- wandernder Glanz
	end
	local glanz = { zeile("DIVINE BREATH", 0.06, 0.56, 3), zeile("1 IN 1,000", 0.64, 0.28, 2) }
	local sterne = {}
	for i, s in { { 0.13, 0.36, 0.72 }, { 0.87, 0.36, 0.72 }, { 0.3, 0.78, 0.32 }, { 0.7, 0.78, 0.32 }, { 0.2, 0.1, 0.24 }, { 0.8, 0.66, 0.24 }, { 0.62, 0.06, 0.2 } } do
		sterne[i] = neu("ImageLabel", { BackgroundTransparency = 1, Image = BILD.stern, ImageColor3 = rgb(255, 250, 228), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(s[1], s[2]), Size = UDim2.fromScale(s[3], s[3]), SizeConstraint = Enum.SizeConstraint.RelativeYY, ZIndex = 5, Parent = r })
	end
	-- Deckkraft einzeln setzen (CanvasGroup blendet nicht auf jedem Geraet sauber)
	local teile = {}
	for _, d in r:GetDescendants() do
		local p = if d:IsA("ImageLabel") then "ImageTransparency" elseif d:IsA("TextLabel") then "TextTransparency" elseif d:IsA("UIStroke") then "Transparency" else nil
		if p then table.insert(teile, { d, p, d[p] }) end
	end
	local function decken(s, schatten) for _, e in teile do e[1][e[2]] = 1 - (1 - e[3]) * s * (if e[1].Name == "Schatten" then schatten or 0 else 1) end end
	schnitt.Visible = false
	for i, b in { "stern", "glanz" } do -- unsichtbare Bilder laedt Roblox nicht: je ein Punkt in der Ecke laedt sie vorab
		neu("ImageLabel", { BackgroundTransparency = 1, Image = BILD[b], Position = UDim2.fromOffset(i * 3, 0), Size = UDim2.fromOffset(2, 2), Parent = gui })
	end
	local teilchen, naechstes = {}, 0
	local start = os.clock() + (warten or 0)
	local verb
	verb = RunService.RenderStepped:Connect(function(dt)
		local t = os.clock() - start
		if t < 0 then return end
		schnitt.Visible = true
		decken(weich(stufe(t, 0, 0.3)) * (1 - 0.6 * stufe(t, 1.05, 1.45)), 1 - stufe(t, 0.8, 1.02))
		huelle.Position = UDim2.fromScale(0.5, 0.76 + 0.025 * (1 - raus(stufe(t, 0, 0.5))))
		for i, g in glanz do g.Offset = Vector2.new(-1 + 2 * weich(stufe((t + 0.7 - i * 0.12) % 0.95, 0, 0.7)), 0) end
		for i, s in sterne do
			-- drehen und blinken
			local f = 0.75 + 0.25 * math.sin(t * (6 + i * 0.9) + i * 2)
			s.ImageTransparency = 1 - (1 - s.ImageTransparency) * f
			s.Rotation = if i <= 2 then t * 25 else 12 * math.sin(t * 5 + i)
		end
		local x = stufe(t, 1, 1.45)
		if x > 0 then
			local k = 0.06 + 0.88 * x
			local breit = math.max(0.001, 1 - k)
			schnitt.Visible = x < 1
			schnitt.Size, r.Size, r.Position = UDim2.fromScale(breit, 1), UDim2.fromScale(1 / breit, 1), UDim2.fromScale(1 - 0.5 / breit, 0.5)
			naechstes += dt * 190
			while naechstes >= 1 and x < 1 do
				naechstes -= 1
				local ab, gr = huelle.AbsolutePosition, huelle.AbsoluteSize
				local g = rng:NextNumber(0.05, 0.16) * gr.Y
				local xx = k
				table.insert(teilchen, { t = 0, d = rng:NextNumber(0.5, 1), g = g, vx = rng:NextNumber(-20, 60), vy = rng:NextNumber(-90, -20), x = ab.X + (xx + rng:NextNumber(-0.03, 0.03)) * gr.X, y = ab.Y + rng:NextNumber(0.1, 0.9) * gr.Y,
					l = neu("ImageLabel", { BackgroundTransparency = 1, Image = if rng:NextNumber() < 0.5 then BILD.stern else BILD.glanz, ImageColor3 = rgb(255, 216, 110), AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromOffset(g, g), Position = UDim2.fromOffset(-99, -99), Parent = gui }) })
			end
		end
		local oben = gui.AbsolutePosition
		for i = #teilchen, 1, -1 do
			local p = teilchen[i]
			p.t += dt
			p.x += p.vx * dt
			p.y += p.vy * dt
			local q = p.t / p.d
			if q >= 1 then p.l:Destroy() table.remove(teilchen, i) continue end
			p.l.Position, p.l.ImageTransparency = UDim2.fromOffset(p.x - oben.X, p.y - oben.Y), q * q
		end
		if t > 2.6 then verb:Disconnect() gui:Destroy() end
	end)
end

-- ---------- Eigener Spieler: Kamera ----------
-- { Zeit, Winkel (0 = von vorn, 90 = von rechts, 180 = von hinten), Abstand, hoch, Blick nach vorn, Blick nach oben, Neigung, Blickfeld }; drei Fahrten, dazwischen ein Schnitt (Wolken, Blueten-Sturm)
-- Der Baum steht erst 26 Studs vor der Figur, ueber den Wolken 27 hinter ihr (Lichtbaum.lua). Laterne seitlich 13 / vor 5.5: seitlich hoechstens 12.8 weg, solange die Figur auf dem Steg steht.
local WALD = {
	{ 0, 262, 10.5, 0.8, 1, -1.5, 0, 0 }, { 0.45, 232, 8.2, 0.4, 5, 0, 0, -4 }, { 1.1, 214, 8.6, 0.8, 16, -2.4, 0, -8 }, { 1.8, 205, 8, 0.6, 24, -4.6, 0, -14 }, { 2.3, 203, 12, 3.5, 18, -3, 0, 8 }, { 2.85, 200, 14.5, 4.5, 20, -1, 0, 14 }, { 3.55, 196, 15.5, -1.6, 16, 14, 0, 22 },
	{ 4.05, 204, 14, 4, 6, 1, 0, 18 }, { 4.55, 214, 13.5, 10, 5, -7, -2, 20 }, { 4.95, 222, 13.5, 8, 6, -6, 0, 20 }, { 5.45, 236, 14, 1, 5, 3, 2, 22 }, { 6.05, 240, 14, -1, 6, 6.5, 0, 24 }, -- erst faellt das Tal weg, dann geht der Blick nach oben (sonst saehe man den Rand der Welt)
}
local WOLKEN = {
	{ 6.05, 74, 40, -6, -6, 9, 0, 6 }, { 7.15, 88, 68, -9, -12, 14, 0, 8 }, { 7.75, 80, 34, -3, -2, 5, 0, 4 }, { 8.3, 68, 19, -1.4, 2.4, 2.2, 0, 4 }, { 9.3, 62, 17, -1.6, 4, 2, 0, 6 }, { 9.65, 66, 23, -1.2, 3, 3, 0, 12 }, { 10.35, 76, 44, 0, -4, 8, 0, 14 },
}
local STEG = { { 10.35, 152, 14.6, 1.2, 10, 6.6, 0, 18 }, { 11.2, 157, 14.6, 0.5, 10, 5.8, 0, 17 }, { 12, 153, 14, -0.2, 7, 3.4, 0, 12 } }
local RUHE = { { 0, 165, 14.5, 0.5, 14, 2, 0, 14 }, { 0, 84, 44, -5, -5, 8, 0, 6 }, { 0, 154, 14.5, 0.6, 9, 4.8, 0, 16 } }
local FAHRT = { Buehne.fahrt(WALD, 99), Buehne.fahrt(WOLKEN, T.knall), Buehne.fahrt(STEG, 99) }
function W.eigen(o)
	return Buehne.eigen(o, {
		art = "divine", modul = W, knall = T.knall, ende = T.ende, flug = T.flug, textAb = 11.5, eng = 1.3,
		kamera = function(t, ruhig)
			local nr = if t < T.oben then 1 elseif t < T.zurueck then 2 else 3
			local k = if ruhig then RUHE[nr] else FAHRT[nr](t)
			local sicht = o.cam.ViewportSize
			if nr == 1 and not ruhig and sicht.X < sicht.Y then k[2] = 180 + (k[2] - 180) * (0.66 + 0.34 * weich(stufe(t, 3.8, 5))) end -- Handy hochkant: mehr von hinten, sonst steht die Figur am Rand
			return k, nr
		end,
		impact = { rgb(255, 240, 224), rgb(70, 26, 30) }, torWeg = { 0.25, 0.55 }, hudAb = 0.1, spaetZurueck = true,
		leise = function(t) return 1 - 0.9 * Buehne.fenster(t, 0.35, 0.8, 11.4, 12) end,
		wackeln = function(t)
			local z = 0.1 * math.exp(-math.max(0, t - T.wurzel) * 5) * (if t >= T.wurzel then 1 else 0) + 0.07 * fenster(t, 2, 2.1, 2.7, 2.9) + 0.06 * fenster(t, T.ast, T.heben, 5.6, 6)
			if t >= T.stamm then z += 0.3 * math.exp(-(t - T.stamm) * 4) end
			if t >= T.knall then z += 0.45 * math.exp(-(t - T.knall) * 6) end
			return z
		end,
		start = function(e, _, lauf)
			local figur = o.figur
			task.delay(2, W.anzeige, T.zurueck + 0.15 - 2) -- Schriftzug; erst jetzt anlegen, sonst blendet ihn die Buehne mit den anderen Anzeigen aus
			o.all = Lichtbaum.neu({ hrp = figur.hrp, cam = o.cam, ordner = o.ordner, start = lauf.start, hebung = function() return e.hoch end, mitte = function() return e.mitte, if e.mitte then e.blase.Size.Y else 0 end, mund = function() return if figur.ringMitte.Parent then figur.ringMitte.Position else e.basis end }, T)
		end,
		-- Licht und Himmel macht Lichtbaum; hier nur warme Farbe und kleine Lichtschuebe
		stimmung = function(t, _, farbe, licht)
			local warm = fenster(t, 0.4, 1.3, 11.3, 11.95)
			if o.all then o.all.schritt() end -- Baum erst, wenn Figur und Kamera dieses Bildes stehen
			farbe.Brightness = -0.02 * warm + (if t < T.knall then 0 else 0.1 * math.exp(-(t - T.knall) * 10)) * licht
			farbe.Contrast, farbe.Saturation = 0.05 * warm, 0.06 * warm
			local daemmer = fenster(t, 0.35, 1.6, T.oben - 0.1, T.oben) + 0.7 * (if t >= T.zurueck then 1 - weich(stufe(t, T.zurueck, 11.9)) else 0)
			farbe.TintColor = WEISS:Lerp(rgb(255, 245, 232), warm):Lerp(rgb(186, 172, 232), daemmer)
		end,
	})
end

W.BILD, W.da = BILD, da -- fuer FlugTeile
-- Bilder und Ton vorab laden (siehe Overcharge.lua)
function W.laden() task.spawn(Lichtbaum.laden) H.vorladen(BILD, da, TON) end

return W
