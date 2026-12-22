-- Bubble Safari: DIVINE BREATH (ModuleScript). Seltenste Spezialanimation beim Pusten (0,1 %, D.DIVINE_CHANCE, wird am Server gezogen). Rein optisch.
-- Koerperbewegung: PusteFigur (Art "divine"). Hier: Himmelszeichen, Portal, Lichtsaeule, Siegel, Heiligenschein, Fluegel, goldene Blase, Ton und beim eigenen Spieler Kamera, Farben und Anzeige.
-- Laeuft nur lokal. Eigener Spieler: Divine.eigen(o) (wartet, gibt blase, innen, position zurueck). Mitspieler: Divine.neu(o) + :schritt(t) + :weg().
-- Die Goldhaut (Divine.haut) haengt an der Blase, folgt ihr durch Flug und Landung und verschwindet mit ihr. Attribut "Sicht" (0..1) an der Blase macht sie blasser.
-- Texturen + Tonspur: UI/divine_bauen.py. Alle Zeiten in Sekunden ab lauf.start und passend zur Tonspur (nicht einzeln verschieben!).
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local Overcharge = require(script.Parent:WaitForChild("Overcharge"))
local H = Overcharge.H
local stufe, weich, raus, zahlen, neu, teil, funken = H.stufe, H.weich, H.raus, H.zahlen, H.neu, H.teil, H.funken
local W = {}
W.__index = W
W.GROESSE = 10.5 -- Durchmesser der Blase (normal im Flug 7)
local Buehne = require(script.Parent:WaitForChild("Buehne"))
local T = { platz = 0.5, portal = 0.6, saeule = 1.02, heben = 1.4, schein = 1.68, fluegel = 2.2, offen = 2.86, atem = 3.1, mini = 3.7, halt = 3.85, i1 = 4, i2 = 4.27, i3 = 4.55, zerfall = 4.92, sinken = 5.4, boden = 5.78, ende = 6, flug = 6.75 }
W.T = T
local A = Overcharge.BILD
local BILD = {
	glanz = A.glanz, linie = A.linie, welle = A.welle,
	haut1 = "rbxassetid://114209621293905", haut2 = "rbxassetid://92804481107276", glanzlicht = "rbxassetid://88230715213330", regenring = "rbxassetid://113616366155275", -- aus Tornado
	feder = "rbxassetid://98892850347677", portal1 = "rbxassetid://92874175038442", portal2 = "rbxassetid://109517304616860", portal3 = "rbxassetid://80392428734352", mitte = "rbxassetid://80615619186726",
	siegel = "rbxassetid://125085669507859", halo = "rbxassetid://128968178179228", umlauf = "rbxassetid://107234536226019", zier1 = "rbxassetid://72346845223971", zier2 = "rbxassetid://81408218985903",
	goldmini = "rbxassetid://73087629292079", stern = "rbxassetid://115757032027887", saeule = "rbxassetid://87124149909802", goldband = "rbxassetid://129649464499255",
}
local da = {} -- [name] = true: Bild ist geladen (Strahlen ohne Bild waeren weisse Flaechen)
local TON = "rbxassetid://81037237960225"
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
-- Weiche Kurve durch Stuetzpunkte { Zeit, Wert }
local function kurve(k, t)
	local n = #k
	if t <= k[1][1] then return k[1][2] end
	if t >= k[n][1] then return k[n][2] end
	for i = 2, n do
		if t < k[i][1] then
			local a, b, vor, nach = k[i - 1], k[i], k[i - 2], k[i + 1]
			local l = b[1] - a[1]
			local m0 = if vor then (b[2] - vor[2]) / (b[1] - vor[1]) else 0
			local m1 = if nach then (nach[2] - a[2]) / (nach[1] - a[1]) else 0
			local x = (t - a[1]) / l
			local x2, x3 = x * x, x * x * x
			return (2 * x3 - 3 * x2 + 1) * a[2] + (x3 - 2 * x2 + x) * l * m0 + (3 * x2 - 2 * x3) * b[2] + (x3 - x2) * l * m1
		end
	end
	return k[n][2]
end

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
-- Strecke von p nach q
local function linie(o, p, q, b, sicht)
	if not an(o, sicht) then return end
	o.a0.Position, o.a1.Position = p, q
	breite(o, b)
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
	self.hinten = strahl(n, "haut2", { LightEmission = 0.1, Brightness = 1, ZOffset = -0.5, Color = ColorSequence.new(rgb(255, 224, 150)) })
	self.kernschein = strahl(n, "glanz", { LightEmission = 0.9, Brightness = 1.6, ZOffset = -0.3, Color = ColorSequence.new(rgb(255, 214, 110)) })
	self.kern = strahl(n, "stern", { LightEmission = 0.9, Brightness = 2, ZOffset = -0.2 })
	self.trabanten = {}
	for i = 1, 6 do self.trabanten[i] = { b = strahl(n, "goldmini", { LightEmission = 0.4, Brightness = 1.7, ZOffset = -0.1 }), w = i * pi2 / 6, r = 0.4 + 0.07 * (i % 3), neig = CFrame.Angles(rad(20 + 35 * (i % 3)), 0, rad(-40 + 40 * (i % 2))), v = 1.5 + 0.25 * (i % 3) } end
	self.lage1 = strahl(n, "haut1", { LightEmission = 0.12, Brightness = 1.25, ZOffset = 0.1 })
	self.lage2 = strahl(n, "haut2", { LightEmission = 0.25, Brightness = 1.25, ZOffset = 0.15 })
	self.zier1 = strahl(n, "zier1", { LightEmission = 0.5, Brightness = 1.8, ZOffset = 0.18 })
	self.zier2 = strahl(n, "zier2", { LightEmission = 0.5, Brightness = 1.8, ZOffset = 0.18 })
	self.licht = strahl(n, "glanzlicht", { LightEmission = 0.8, Brightness = 1.7, ZOffset = 0.2, Color = ColorSequence.new(rgb(255, 228, 150)) })
	self.rand = strahl(n, "glanzlicht", { LightEmission = 0.5, Brightness = 2, ZOffset = 0.19, Color = ColorSequence.new(GOLD) })
	self.schein = strahl(n, "glanz", { LightEmission = 0.9, Brightness = 1.2, ZOffset = -0.7, Color = ColorSequence.new(GOLD) })
	self.umlauf = scheibe(n, "umlauf", 2, nil, 0.45)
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
	local t1, t2 = Color3.fromHSV((u * 0.1) % 1, 0.2, 1):Lerp(rgb(255, 200, 70), 0.66), Color3.fromHSV((u * 0.1 + 0.4) % 1, 0.24, 1):Lerp(rgb(255, 200, 70), 0.5)
	self.lage1.b.Color, self.lage2.b.Color = ColorSequence.new(t1, t2), ColorSequence.new(t2, t1)
	lage(self.hinten, -zurKamera.Unit * r * 0.3, -u * 0.5, 2 * r * 0.99, 0.62 * s)
	lage(self.lage1, ort, u * 0.4 + 0.3 * math.sin(u * 0.9), d, 0.85 * s)
	lage(self.lage2, ort, -u * 0.3 + 0.25 * math.sin(u * 1.3), d, (0.45 + 0.2 * math.sin(u * 1.7)) * s)
	-- Ornamente bilden sich und loesen sich wieder auf
	local reif = self.reif * s
	lage(self.zier1, ort, 0.35 + 0.5 * math.sin(u * 0.45), d, 0.85 * weich(math.clamp(0.5 + 0.75 * math.sin(u * 1.25), 0, 1)) * reif)
	lage(self.zier2, ort, -0.6 + 0.5 * math.sin(u * 0.38 + 1), d, 0.85 * weich(math.clamp(0.5 - 0.75 * math.sin(u * 1.25), 0, 1)) * reif)
	lage(self.rand, ort, math.pi + u * 0.2, d * 0.995, 0.6 * s)
	lage(self.licht, ort, 0.05 * math.sin(u * 1.1), d, 0.95 * s)
	zeig(self.schein, Vector3.zero, r * (3.3 + self.hell), math.min(0.6, 0.16 + 0.42 * self.hell) * s, oben)
	-- Lichtkern mit kreisenden Goldblaeschen; beim Tier (Sicht klein) fast weg
	local k = s * math.clamp(self.sicht * 1.6 - 0.6, 0, 1)
	local puls = 1 + 0.1 * math.sin(u * 4.2)
	local wo = HOCH * math.sin(u * 1.8) * r * 0.06
	zeig(self.kernschein, wo, r * 1.15 * puls, 0.8 * k, oben)
	zeig(self.kern, wo, r * 0.72 * puls, k, oben * math.cos(u * 0.3) + cam.RightVector * math.sin(u * 0.3))
	for _, b in self.trabanten do
		zeig(b.b, wo + b.neig * kreis(b.w + u * b.v, r * b.r, 0), r * 0.13, 0.95 * k * self.reif, oben)
	end
	-- Goldener Ring um die ganze Blase, leicht geneigt
	leg(self.umlauf, CFrame.Angles(0, u * 0.35, 0) * CFrame.Angles(rad(19), 0, 0) * CFrame.Angles(0, u * 0.5, 0), r * 2 * 1.4 * (0.6 + 0.4 * self.reif), 0.95 * reif)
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
	self.blase.Transparency = if da.haut1 and da.glanzlicht then 1 else 0 -- die Haut ersetzt die einfache Kugel
end

-- ---------- Fluegel ----------
-- Ein Fluegel liegt im Rahmen des Rueckens: x nach aussen, y nach oben, z nach hinten. u = 0 innen .. 1 Spitze.
local OFFEN = { { 2.2, 0 }, { 2.55, 0.2 }, { 2.72, 0.34 }, { 2.8, 0.3 }, { 2.94, 1.07 }, { 3.08, 0.98 }, { 3.3, 1 } } -- langsam, dann mit einem Schlag
local HEBEN = { { 2.2, 0 }, { 2.76, 16 }, { 2.96, -9 }, { 3.2, 4 }, { 3.85, 22 }, { 4.02, 25 }, { 4.2, 4 }, { 4.44, -30 }, { 4.62, -22 }, { 4.95, 8 }, { 5.4, 3 } } -- Grad, + = hoch; ein gewaltiger Schlag beim Pusten
local ZURUECK = { { 2.2, 55 }, { 2.76, 46 }, { 2.95, 4 }, { 3.2, 13 }, { 3.85, 38 }, { 4.02, 42 }, { 4.24, 0 }, { 4.44, -20 }, { 4.65, -8 }, { 5, 10 }, { 5.4, 14 } } -- Grad, + = nach hinten
local LAG = 8 -- so viele Zeitstufen von innen nach aussen (Federn reagieren verzoegert)
local GLIED = { { 2.4, 80, 64 }, { 3.5, -52, 30 }, { 2.4, -78, 2 } } -- Laenge, Winkel gefaltet, Winkel offen
local function lang(t, werte) -- Stellung des Fluegels je Zeitstufe
	for i = 0, LAG do
		local tt = t - 0.17 * i / LAG
		local ruhe = weich(stufe(t, 3.05, 3.4))
		werte[i] = { kurve(OFFEN, tt), rad(kurve(HEBEN, tt) + ruhe * 3 * math.sin(tt * 3.4)), rad(kurve(ZURUECK, tt) + ruhe * 2.5 * math.sin(tt * 3.4 + 1)) }
	end
end
local function richtung(s, w, heb, zur)
	local x, y = math.cos(w + heb), math.sin(w + heb)
	return Vector3.new(s * x * math.cos(zur), y, x * math.sin(zur) + 0.12 * math.max(0, -y))
end
function W:fluegelBauen(viel)
	self.ruecken = teil(self.ordner, { Name = "Ruecken" })
	local h = self.ruecken
	self.stellung = {}
	self.fluegel = {}
	local FARBE = { rgb(255, 150, 214), rgb(120, 228, 255), rgb(188, 142, 255), rgb(255, 222, 130), rgb(236, 240, 255) }
	for _, s in { -1, 1 } do
		local f = { s = s, federn = {}, perlen = {}, adern = {}, knochen = {}, p = {} }
		for i = 1, 6 do f.knochen[i] = strahl(h, "linie", { LightEmission = 0.5, Brightness = 2.6, ZOffset = 0.6, Color = ColorSequence.new(GOLD, CREME) }) end
		-- drei Reihen Federn: 1 = grosse Schwungfedern, 2 = mittlere, 3 = kleine Deckfedern
		for reihe, r in { { 16, 1, 2.5, 0 }, { 13, 0.64, 2.36, 0.15 }, { 10, 0.38, 2.24, 0.3 } } do
			for i = 1, r[1] do
				local u = (i - 0.5) / r[1]
				local aussen = u * (if reihe == 1 then 1 else 0.86)
				local e = { reihe = reihe, u = aussen, lang = (3 + 3.2 * aussen ^ 0.8) * r[2] * rng:NextNumber(0.95, 1.05), breit = ({ 1.5, 1.35, 1.1 })[reihe], g = r[3] + 0.3 * u + rng:NextNumber(0, 0.03), p = rng:NextNumber(0, 6) }
				-- zerfaellt von den Spitzen nach innen
				e.weg = T.zerfall + 0.05 + 0.42 * (1 - aussen) * (if reihe == 1 then 0.8 else 1) + 0.06 * (reihe - 1) + rng:NextNumber(0, 0.05)
				e.b = strahl(h, "feder", { Segments = 4, LightEmission = 0.12 + 0.05 * reihe, Brightness = 1.6, ZOffset = r[4] + (i % 2) * 0.04, Color = ColorSequence.new(rgb(255, 220, 140):Lerp(FARBE[(i + reihe + 2) % #FARBE + 1], 0.35), FARBE[(i + reihe) % #FARBE + 1]) })
				table.insert(f.federn, e)
				if reihe > 1 then -- Seifenblase an jeder Federspitze
					e.perle = strahl(h, "goldmini", { LightEmission = 0.35, Brightness = 1.7, ZOffset = r[4] + 0.2, Color = ColorSequence.new(FARBE[i % #FARBE + 1]) })
				end
			end
		end
		for i = 1, 12 do f.adern[i] = strahl(h, "linie", { LightEmission = 0.6, Brightness = 2, ZOffset = 0.5, Color = ColorSequence.new(GOLD) }) end -- Lichtlinien zwischen den mittleren Federn
		for i = 1, math.ceil(16 * viel) do -- frei schwebende Blasen an den Aussenkanten
			f.perlen[i] = { b = strahl(h, "goldmini", { LightEmission = 0.35, Brightness = 1.7, ZOffset = 0.4, Color = ColorSequence.new(FARBE[i % #FARBE + 1]) }), u = (i - 0.5) / math.ceil(16 * viel), ab = rng:NextNumber(0.2, 1.3), gr = rng:NextNumber(0.3, 0.7), p = rng:NextNumber(0, 6), g = 2.86 + rng:NextNumber(0, 0.25), weg = 0 }
			f.perlen[i].weg = T.zerfall + 0.35 * (1 - f.perlen[i].u) + rng:NextNumber(-0.04, 0.04)
		end
		self.fluegel[s] = f
	end
	self.staub = {} -- Federn werden zu Blaeschen und Sternenstaub (reihum)
	for i = 1, 14 do
		local a = neu("Attachment", { Parent = h })
		self.staub[i] = { a = a,
			e1 = funken(a, { Texture = BILD.goldmini, LightEmission = 0.4, Color = ColorSequence.new(FARBE[i % #FARBE + 1]), Speed = NumberRange.new(0.8, 3), SpreadAngle = Vector2.new(180, 180), Acceleration = Vector3.new(0, 2.4, 0), Drag = 0.8, Lifetime = NumberRange.new(0.6, 1.4),
				Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.15), NumberSequenceKeypoint.new(0.2, 0.42, 0.2), NumberSequenceKeypoint.new(0.94, 0.48, 0.2), NumberSequenceKeypoint.new(1, 0) }) }),
			e2 = funken(a, { Texture = BILD.stern, Color = ColorSequence.new(CREME, GOLD), Speed = NumberRange.new(0.5, 4), SpreadAngle = Vector2.new(180, 180), Drag = 1.5, Lifetime = NumberRange.new(0.4, 1.1), Size = zahlen({ 0, 0 }, { 0.3, 0.42 }, { 1, 0 }) }) }
	end
	self.stNr = 0
end
function W:stauben(ort, n1, n2)
	self.stNr = self.stNr % #self.staub + 1
	local s = self.staub[self.stNr]
	s.a.Position = ort
	s.e1:Emit(n1)
	s.e2:Emit(n2)
end
function W:fluegelSchritt(t)
	local ruecken = self.rumpf.Position - self.vorne * 0.55 + HOCH * 0.35
	self.ruecken.CFrame = CFrame.lookAt(ruecken, ruecken + self.vorne)
	-- zwei Lichtpunkte, aus denen die Fluegel brechen
	local pk = fenster(t, 1.95, 2.18, 2.35, 2.7)
	for i, p in self.punkte do
		zeig(p, Vector3.new(if i % 2 == 0 then 0.55 else -0.55, 0, 0.15), (if i > 2 then 4.4 else 2.3) * (0.7 + 0.3 * math.sin(t * 30 + i)) * (1 + 0.8 * glockeBei(t, 2.24, 0.07)), pk * (if i > 2 then 0.7 else 1), workspace.CurrentCamera.CFrame.UpVector)
	end
	if t < T.fluegel then return end
	local st = self.stellung
	lang(t, st)
	local function stell(u) return st[math.clamp(math.floor(u * LAG + 0.5), 0, LAG)] end
	local oben = workspace.CurrentCamera.CFrame.UpVector
	local wachs = weich(stufe(t, T.fluegel, 2.42)) -- Grundstruktur zuerst
	local knochenAus = 1 - weich(stufe(t, 5.22, 5.46))
	local glut = 0.5 * glockeBei(t, T.offen + 0.06, 0.12) + 0.5 * weich(stufe(t, 3.3, 3.9)) * (1 - stufe(t, 4.6, 5)) -- Fluegel leuchten beim Oeffnen und beim Atem auf
	for s, f in self.fluegel do
		-- Grundstruktur: drei Glieder, je zwei Bogenstuecke
		local p = Vector3.new(s * 0.5, 0, 0)
		local pk2 = { [0] = p }
		for i, g in GLIED do
			local w = stell(i / 3)
			local a = rad(g[2] + (g[3] - g[2]) * w[1])
			local r = richtung(s, a, w[2], w[3])
			local l = g[1] * (0.35 + 0.65 * w[1]) * wachs
			-- leichte Woelbung nach oben
			local m = p + r * l * 0.5 + richtung(s, a + math.pi / 2, w[2], w[3]) * l * 0.09
			pk2[i * 2 - 1], pk2[i * 2] = m, p + r * l
			p = pk2[i * 2]
		end
		for i, k in f.knochen do linie(k, pk2[i - 1], pk2[i], 0.62 - 0.06 * i, wachs * knochenAus) end
		local function bone(u)
			local x = math.clamp(u, 0, 0.9999) * 6
			local i = math.floor(x)
			return pk2[i]:Lerp(pk2[i + 1], x - i)
		end
		local spitzen, nr = {}, 0
		for _, e in f.federn do
			local g = raus(stufe(t, e.g, e.g + 0.26))
			local x = stufe(t, e.weg, e.weg + 0.16)
			if g <= 0 or x >= 1 then
				an(e.b, 0)
				if e.perle then an(e.perle, 0) end
				if e.reihe == 2 then nr += 1 spitzen[nr] = false end
				continue
			end
			local w = stell(e.u)
			local offen = w[1]
			local flat = 0.045 * math.sin(t * 5.2 + e.p + e.u * 3) * (1 + 1.5 * e.u) -- jede Feder zittert etwas anders
			local ziel = rad(-98 + 128 * e.u ^ 1.6 + ({ 0, 5, 12 })[e.reihe])
			local a = rad(-88 + 16 * e.u) + (ziel - rad(-88 + 16 * e.u)) * offen + flat
			local von = bone(e.u)
			local l = e.lang * g * (0.72 + 0.28 * offen)
			local bogen = 0.22 + 0.12 * e.u -- Federn sind nach unten gebogen
			local r0, r1 = richtung(s, a + bogen, w[2], w[3]), richtung(s, a - bogen, w[2], w[3])
			local bis = von + richtung(s, a, w[2], w[3]) * l
			if x > 0 and not e.staub then
				e.staub = true
				self:stauben(von:Lerp(bis, 0.55), if e.reihe == 1 then 3 else 2, 2)
			end
			local sicht = (1 - x) * math.min(1, g * 1.6) * (({ 0.96, 0.74, 0.62 })[e.reihe] + 0.04 * glut)
			if an(e.b, sicht) then
				e.b.a0.CFrame = CFrame.fromMatrix(von, r0, Vector3.zAxis:Cross(r0).Unit)
				e.b.a1.CFrame = CFrame.fromMatrix(bis, r1, Vector3.zAxis:Cross(r1).Unit)
				if math.abs((e.l or 0) - l) > 0.03 then e.l, e.b.b.CurveSize0, e.b.b.CurveSize1 = l, l / 3, l / 3 end
				breite(e.b, e.breit * (0.55 + 0.45 * g) * (0.7 + 0.3 * offen))
			end
			if e.perle then zeig(e.perle, bis, (if e.reihe == 2 then 0.62 else 0.46) * stufe(t, 2.8, 3.05) * (1 + 0.1 * math.sin(t * 4 + e.p)), sicht, oben) end
			if e.reihe == 2 then nr += 1 spitzen[nr] = bis end
		end
		-- goldene Lichtlinien von Feder zu Feder, bauen sich nach aussen auf
		for i, ad in f.adern do
			local p0, p1 = spitzen[i], spitzen[i + 1]
			local x = stufe(t, 2.84 + 0.02 * i, 2.98 + 0.02 * i)
			if p0 and p1 and x > 0 then linie(ad, p0, p0:Lerp(p1, x), 0.16, 0.7 + 0.3 * math.sin(t * 6 - i)) else an(ad, 0) end
		end
		for _, q in f.perlen do
			local x = stufe(t, q.weg, q.weg + 0.09)
			if t < q.g or x >= 1 then an(q.b, 0) continue end
			local w = stell(q.u)
			local a = rad(-88) + (rad(-98 + 128 * q.u ^ 1.6) - rad(-88)) * w[1]
			local l = (3 + 3.2 * q.u ^ 0.8) + q.ab * raus(stufe(t, q.g, q.g + 0.4))
			local ort = bone(q.u) + richtung(s, a, w[2], w[3]) * l + Vector3.new(math.sin(t * 1.9 + q.p), math.cos(t * 2.3 + q.p), math.sin(t * 1.6 + q.p * 2)) * 0.22
			zeig(q.b, ort, q.gr * (1 + 0.5 * x), (1 - x) * stufe(t, q.g, q.g + 0.15), oben)
			if x > 0 and not q.staub then q.staub = true self:stauben(ort, 0, 3) end
		end
	end
end

-- ---------- Aufbau ----------
-- o = { figur = PusteFigur, blase = Part, innen = Part, ordner = Instance, eigen = bool }
function W.neu(o)
	local char, hrp = o.figur.char, o.figur.hrp
	local self = setmetatable({ figur = o.figur, char = char, hrp = hrp, blase = o.blase, innen = o.innen, eigen = o.eigen == true, getan = {}, tLetzt = 0, q = Vector3.zero, qv = Vector3.zero, puls = 0, hub = 0, dVon = 0 }, W)
	self.ordner = neu("Folder", { Name = "Divine", Parent = o.ordner or workspace })
	self.vorne, self.rechts = hrp.CFrame.LookVector, hrp.CFrame.RightVector
	local kopf = char:FindFirstChild("Head") or hrp
	self.kopf = kopf
	self.rumpf = char:FindFirstChild("UpperTorso") or char:FindFirstChild("Torso") or hrp
	local hum = char:FindFirstChildOfClass("Humanoid")
	local r15 = char:FindFirstChild("UpperTorso") ~= nil
	self.basis = hrp.Position + HOCH * (kopf.Position.Y - hrp.Position.Y) -- ruhiger Punkt am Kopf; alle Orte sind relativ dazu
	self.boden = hrp.Position.Y - hrp.Size.Y / 2 - (if r15 and hum then hum.HipHeight else 2) + 0.12 - self.basis.Y
	self.halter = teil(self.ordner, { Name = "Halter", CFrame = CFrame.new(self.basis) })
	local h = self.halter
	local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	local viel = if self.eigen then (if touch then 0.65 else 1) else (if touch then 0.45 else 0.7)
	self.viel = viel
	self.galaxie = W.haut(o.blase) -- Name wie bei Cosmic: gehoert zur Blase und bleibt bis zu ihrem Ende
	self.galaxie.auf, self.galaxie.reif = 0, 0
	self.wVorne = math.atan2(-self.vorne.Z, self.vorne.X)
	self.vorCF = CFrame.lookAt(Vector3.zero, self.vorne)

	-- Phase 1: das Zeichen
	self.zeichen, self.zstern = strahl(h, "goldmini", { LightEmission = 0.5, Brightness = 2, ZOffset = 0.3 }), strahl(h, "stern", { LightEmission = 1, Brightness = 2.4, ZOffset = 0.4 })
	self.koerper = neu("Highlight", { Name = "Goldwelle", Adornee = char, FillColor = GOLD, OutlineColor = CREME, FillTransparency = 1, OutlineTransparency = 1, DepthMode = Enum.HighlightDepthMode.Occluded, Parent = self.ordner })
	self.wellen = { scheibe(h, "welle", 1.8, GOLD, 0.8), scheibe(h, "welle", 1.6, CREME, 0.8) }

	-- Phase 2: Portal, Lichtsaeule, Siegel
	self.portal = HOCH * 12.8
	self.ringe = {}
	for i, r in { { "portal1", 22, 0.22, 0.6, 0 }, { "portal2", 17, -0.36, 0.74, 0.7 }, { "portal3", 12.4, 0.55, 0.88, 1.3 }, { "umlauf", 25, -0.12, 0.98, -0.5 }, { "halo", 7.2, -0.8, 1, 1.8 } } do
		self.ringe[i] = { b = scheibe(h, r[1], 1.5, rgb(255, 214, 120), 0.45), d = r[2], v = r[3], ab = r[4], y = r[5] }
	end
	self.pmitte, self.pschein = scheibe(h, "mitte", 1.4, rgb(255, 232, 176), 0.6), strahl(h, "glanz", { LightEmission = 1, Brightness = 1.6, Color = ColorSequence.new(rgb(255, 226, 150)) })
	self.tropfen = {}
	for i = 1, math.ceil(16 * viel) do self.tropfen[i] = { b = strahl(h, if i % 3 == 0 then "stern" else "goldmini", { LightEmission = 0.6, Brightness = 1.9 }), w = i * pi2 / math.ceil(16 * viel), r = rng:NextNumber(6.5, 11.6), y = rng:NextNumber(-1.4, 0.4), v = (if i % 2 == 0 then 1 else -1) * rng:NextNumber(0.2, 0.5), gr = rng:NextNumber(0.5, 1) } end
	self.saeulen = { strahl(h, "saeule", { LightEmission = 0.9, Brightness = 1.3, ZOffset = -1 }), strahl(h, "saeule", { LightEmission = 1, Brightness = 1.4, ZOffset = -0.5 }) }
	self.strahlen = {}
	for i = 1, 8 do self.strahlen[i] = { b = strahl(h, "saeule", { LightEmission = 0.9, Brightness = 1.1, ZOffset = -1.5 }), w = i * pi2 / 8 + rng:NextNumber(-0.25, 0.25), r = rng:NextNumber(8, 15), v = (if i % 2 == 0 then 1 else -1) * rng:NextNumber(0.12, 0.3) } end
	self.linien, self.funk = {}, {}
	for i = 1, 8 do
		self.linien[i] = strahl(h, "linie", { LightEmission = 0.8, Brightness = 2.4, Color = ColorSequence.new(GOLD, CREME) })
		self.funk[i] = strahl(h, "stern", { LightEmission = 1, Brightness = 2.2 })
	end
	self.siegel, self.siegel2 = scheibe(h, "siegel", 2, nil, 0.6), scheibe(h, "umlauf", 1.8, nil, 0.6)

	-- Kleine goldene Seifenblasen: steigen auf, kreisen, werden eingeatmet oder beim zweiten Impuls weggeschleudert
	self.kugeln = {}
	local n = math.floor(84 * viel)
	for i = 1, n do
		self.kugeln[i] = { b = strahl(h, "goldmini", { LightEmission = rng:NextNumber(0.25, 0.55), Brightness = 1.8, Color = ColorSequence.new(({ WEISS, CREME, ROSA, CYAN, VIOLETT })[i % 5 + 1]:Lerp(WEISS, 0.45)) }), g = 0.95 + 1.9 * (i / n) + rng:NextNumber(-0.05, 0.05), w = rng:NextNumber(0, pi2), r = rng:NextNumber(1.8, 5.6), v = rng:NextNumber(0.6, 1.4), auf = rng:NextNumber(2.2, 4.2), gr = rng:NextNumber(0.22, 0.6), p = rng:NextNumber(0, 6),
			bahn = i % 4, rb = 3 + (i % 4) * 1.35 + rng:NextNumber(-0.2, 0.2), sog = if i % 5 < 3 then 3.3 + 0.36 * ((i * 7) % n) / n else nil }
	end
	self.aufwind = {}
	for i = 1, 2 do
		local p = teil(self.ordner, { Size = Vector3.new(3.2 + i * 2.2, 1.2, 3.2 + i * 2.2) })
		self.aufwind[i] = { teil = p, e = funken(p, { Texture = BILD[if i == 1 then "glanz" else "stern"], Shape = Enum.ParticleEmitterShape.Cylinder, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface, LockedToPart = true, EmissionDirection = Enum.NormalId.Top, SpreadAngle = Vector2.new(6, 6), Speed = NumberRange.new(3, 7), Lifetime = NumberRange.new(1, 1.7),
			Color = ColorSequence.new(CREME, GOLD), LightEmission = 0.8, Size = zahlen({ 0, 0 }, { 0.2, 0.17 + 0.13 * i }, { 1, 0 }) }) }
	end

	-- Phase 3: Energieringe unter den Fuessen, Heiligenschein, Lichtpunkte am Ruecken
	self.stufen = {}
	for i = 1, 5 do self.stufen[i] = { b = scheibe(h, if i % 2 == 0 then "umlauf" else "welle", 1.7, if i % 2 == 0 then WEISS else GOLD, 0.7), ab = 1.42 + 0.2 * i } end
	self.schein = { { b = scheibe(h, "halo", 2.4, nil, 0.6), d = 2.9, v = 1, y = 0 }, { b = scheibe(h, "umlauf", 2.2, nil, 0.6), d = 3.7, v = -0.7, y = 0.12 }, { b = scheibe(h, "halo", 2, CREME, 0.6), d = 2, v = -1.6, y = 0.22 } }
	self.scheinPerlen = {}
	for i = 1, 8 do self.scheinPerlen[i] = strahl(h, "goldmini", { LightEmission = 0.4, Brightness = 1.8 }) end
	self:fluegelBauen(viel)
	self.punkte = {}
	for i = 1, 4 do self.punkte[i] = strahl(self.ruecken, if i > 2 then "glanz" else "stern", { LightEmission = 1, Brightness = 2.4, ZOffset = 0.5, Color = ColorSequence.new(if i > 2 then GOLD else WEISS) }) end

	-- Phase 5: Energiebaender vom Portal um die Fluegel zum Mund
	self.baender = {}
	for i = 1, 4 do
		local band = { w = i * pi2 / 4, s = {}, p = {}, v = if i % 2 == 0 then 1 else 0.86 }
		for k = 1, 7 do band.s[k] = strahl(h, "goldband", { TextureSpeed = 1.4, Segments = 12, LightEmission = 0.5, Brightness = 1.8 }) end
		self.baender[i] = band
	end

	-- Phase 6: Impulse
	self.ereignis = {}
	local function ring(bild, ab, dauer, von, bis, cf, hell, farbe, em) table.insert(self.ereignis, { b = scheibe(h, bild, hell, farbe, em), ab = ab, dauer = dauer, von = von, bis = bis, cf = cf }) end
	local vor = self.vorCF * CFrame.Angles(rad(90), 0, 0)
	ring("welle", T.i1, 0.5, 2, 13, vor, 2, GOLD, 0.7)
	ring("umlauf", T.i1 + 0.03, 0.55, 2, 10, vor * CFrame.Angles(rad(24), 0, 0), 2, WEISS, 0.6)
	for i = 0, 2 do ring("regenring", T.i2 + i * 0.05, 0.6, 4, 15 + 3 * i, vor * CFrame.Angles(rad(-32 + 32 * i), rad(20 * i), 0), 1.8, rgb(255, 240, 200), 0.5) end
	for i = 0, 5 do ring(({ "welle", "umlauf", "regenring" })[i % 3 + 1], T.i3 + 0.02 + i * 0.035, 0.75 + 0.05 * i, 6, 27 + 3 * i, self.vorCF * CFrame.Angles(rad(i * 31), rad(i * 47), rad(i * 23)), 2, ({ GOLD, WEISS, rgb(255, 236, 190) })[i % 3 + 1], 0.6) end
	self.bodenwellen = { scheibe(h, "welle", 2.6, GOLD, 0.7), scheibe(h, "welle", 2, CREME, 0.8), scheibe(h, "regenring", 1.6, rgb(255, 232, 170), 0.5) }
	self.blitz, self.blitzstern = strahl(h, "glanz", { LightEmission = 1, Brightness = 2.6, ZOffset = 1, Color = ColorSequence.new(CREME) }), strahl(h, "stern", { LightEmission = 1, Brightness = 2, ZOffset = 1.2 })
	self.knall = teil(self.ordner)
	self.wurf = funken(self.knall, { Texture = BILD.goldmini, LightEmission = 0.4, Color = ColorSequence.new(WEISS), Shape = Enum.ParticleEmitterShape.Sphere, Speed = NumberRange.new(14, 40), Drag = 3.2, Acceleration = Vector3.new(0, 3, 0), Lifetime = NumberRange.new(0.7, 1.7),
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.2), NumberSequenceKeypoint.new(0.12, 0.55, 0.3), NumberSequenceKeypoint.new(0.95, 0.6, 0.3), NumberSequenceKeypoint.new(1, 0) }) })
	self.glitzer = funken(self.knall, { Texture = BILD.stern, Shape = Enum.ParticleEmitterShape.Sphere, Speed = NumberRange.new(12, 58), Drag = 3.4, Acceleration = Vector3.new(0, -5, 0), Lifetime = NumberRange.new(0.6, 2), Size = zahlen({ 0, 0.8 }, { 0.4, 0.45 }, { 0.6, 0.6 }, { 1, 0 }), Color = ColorSequence.new(CREME, GOLD), RotSpeed = NumberRange.new(-120, 120) })
	self.fallfedern = {} -- kristallene Federn rieseln herab
	for i = 1, math.ceil(16 * viel) do
		local w = i * 2.4
		self.fallfedern[i] = { b = strahl(h, "feder", { LightEmission = 0.3, Brightness = 1.6 }), ort = kreis(w, rng:NextNumber(3.5, 11), rng:NextNumber(2, 8)), g = T.i3 + rng:NextNumber(0.02, 0.2), v = rng:NextNumber(2.2, 3.4), p = rng:NextNumber(0, 6), l = rng:NextNumber(1.1, 1.9), weg = rng:NextNumber(5.6, 6.3) }
	end
	-- Lichter
	self.lampe = neu("Attachment", { Parent = h })
	self.lampenlicht = neu("PointLight", { Color = rgb(255, 214, 130), Range = 20, Brightness = 0, Parent = self.lampe })
	self.himmel = teil(self.ordner, { CFrame = CFrame.new(self.basis + self.portal) })
	self.himmelslicht = neu("SpotLight", { Face = Enum.NormalId.Bottom, Angle = 70, Range = 34, Color = rgb(255, 226, 160), Brightness = 0, Shadows = false, Parent = self.himmel })
	-- Phase 8: letzte Blase auf der Schulter
	self.schulter, self.schulterstern = strahl(h, "goldmini", { LightEmission = 0.5, Brightness = 2, ZOffset = 0.3 }), strahl(h, "stern", { LightEmission = 1, Brightness = 2.2, ZOffset = 0.4 })

	self.ton = neu("Sound", { Name = "DivineTon", SoundId = TON, Volume = if self.eigen then 0.95 else 0.6, RollOffMode = Enum.RollOffMode.InverseTapered, RollOffMinDistance = 30, RollOffMaxDistance = 220, Parent = hrp })
	self.ton:Play()
	self.gesicht = kopf:FindFirstChildOfClass("FaceControls")
	return self
end
W.einmal, W.gesichtSetzen = Overcharge.einmal, Overcharge.gesichtSetzen

-- Durchmesser der Blase: winzig und perfekt, dann drei Impulse mit Nachfedern
local function durchmesser(t)
	if t < T.mini then return 0 end
	local d = 0.62 * raus(stufe(t, T.mini, T.mini + 0.14))
	for _, i in { { T.i1, 0.3 }, { T.i2, 0.7 }, { T.i3, 1 } } do
		if t >= i[1] then
			local a = t - i[1]
			local ziel = W.GROESSE * i[2]
			local x = stufe(a, 0, 0.11)
			d = if x < 1 then d + (ziel * 1.1 - d) * raus(x) else ziel * (1 + 0.1 * math.exp(-7 * (a - 0.11)) * math.cos(pi2 * 2.6 * (a - 0.11)))
		end
	end
	return d
end

-- ---------- Ein Bild zum Zeitpunkt t ----------
function W:schritt(t)
	local dt = math.clamp(t - self.tLetzt, 0, 0.1)
	self.tLetzt = t
	local cam = workspace.CurrentCamera.CFrame
	local oben = cam.UpVector
	local viel, boden = self.viel, self.boden
	if not self.getan.ton and self.ton.IsLoaded and t < T.halt then -- Ton an die Bewegung angleichen (falls er spaeter geladen hat)
		self.getan.ton = true
		if math.abs(self.ton.TimePosition - t) > 0.04 then self.ton.TimePosition = t end
	end
	self.hub = self.figur.hub or 0
	local hub = HOCH * self.hub
	local kopf = self.kopf.Position - self.basis
	local fuss = CFrame.new(0, boden + 0.06, 0)
	local nach3 = t - T.i3

	-- Blase
	local gal = self.galaxie
	local d = durchmesser(t)
	if t >= T.halt and t < T.i1 then d *= 1 + 0.05 * math.sin(t * 60) end
	for _ = 1, 2 do -- Haut schwingt wie eine Feder
		local h = dt / 2
		self.qv += (self.q * -380 - self.qv * 7.5) * h
		self.q += self.qv * h
	end
	local function klemm(v) return math.clamp(v, -0.2, 0.26) end
	gal.form = Vector3.one + Vector3.new(klemm(self.q.X), klemm(self.q.Y), klemm(self.q.Z))
	local mund = self.vorne * 1.15 + HOCH * (-0.15 + self.hub)
	local kern = mund + self.vorne * (0.3 + d / 2 + 0.7 * raus(stufe(nach3, 0, 0.6)))
	kern = Vector3.new(kern.X, math.max(kern.Y, boden + d / 2 + 0.5) + (if nach3 > 0 then math.sin(nach3 * 2.4) * 0.18 else 0), kern.Z)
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
	gal.hell = math.min(1.2, self.puls + 0.5 * stufe(t, T.mini, T.mini + 0.12) * (1 - stufe(t, T.i1, T.i1 + 0.2)))
	gal.reif = weich(stufe(t, T.i3 + 0.02, T.i3 + 0.45))
	self.figur.film.Transparency = if t < T.mini then 0.45 else 1
	for nr, i in { T.i1, T.i2, T.i3 } do
		self:einmal("impuls" .. nr, t, i, function()
			self.qv += (self.vorne * self.vorne - Vector3.one / 3) * (4 + 1.5 * nr)
			self.puls = 0.5 + 0.2 * nr
			self.knall.CFrame, self.knall.Size = CFrame.new(self.basis + kern), Vector3.one * (1 + 2 * nr)
			if nr == 2 then self.wurf:Emit(math.floor(26 * viel)) end
			if nr == 3 then self.wurf:Emit(math.floor(46 * viel)) self.glitzer:Emit(math.floor(240 * viel)) else self.glitzer:Emit(math.floor(26 * nr * viel)) end
		end)
	end

	-- Phase 1: goldene Blase schwebt herab, bleibt vor dem Gesicht stehen, wird zum Stern
	local gesicht = self.vorne * 1.7 + HOCH * 0.1
	local fall = raus(stufe(t, 0.02, 0.36))
	local zo = gesicht + HOCH * 4.6 * (1 - fall) + self.rechts * math.sin(t * 13) * 0.55 * (1 - fall) + HOCH * 0.05 * math.sin(t * 9)
	local px = stufe(t, T.platz, T.platz + 0.05)
	zeig(self.zeichen, zo, 0.62 * (1 + 0.6 * px), (1 - px) * stufe(t, 0.02, 0.1), oben)
	local funkel = 0.55 + 0.45 * math.sin(t * 38) * math.sin(t * 23)
	local sx = stufe(t, T.platz, 0.95)
	if sx <= 0 then zeig(self.zstern, zo + oben * 0.16 - cam.RightVector * 0.14, 0.9 * funkel, 0.9 * stufe(t, 0.08, 0.2), oben)
	else
		local w = sx * 1.2
		zeig(self.zstern, gesicht, 0.5 + 2.7 * raus(stufe(sx, 0, 0.3)) * (1 - 0.6 * sx), 1 - sx ^ 2, oben * math.cos(w) + cam.RightVector * math.sin(w))
	end
	-- goldene Welle laeuft vom Kopf bis zu den Fuessen
	for i, w in self.wellen do
		local x = stufe(t, 0.54 + 0.07 * i, 0.95 + 0.07 * i)
		leg(w, CFrame.new(0, 0.9 + (boden - 0.7) * weich(x), 0) * CFrame.Angles(0, t, 0), 2.2 + 1.7 * math.sin(x * math.pi), if x > 0 and x < 1 then math.sin(x * math.pi) ^ 0.6 else 0)
	end
	local glut = 0.5 * math.sin(math.pi * stufe(t, 0.54, 1.05)) + 0.22 * fenster(t, 1.1, 1.5, 4.9, 5.7) + 0.3 * glockeBei(t, T.offen, 0.12) + 0.35 * glockeBei(t, T.i3 + 0.04, 0.12)
	self.koerper.FillTransparency, self.koerper.OutlineTransparency = 1 - math.min(glut, 0.7), 1 - math.min(glut * 1.4, 0.9)

	-- Phase 2: Portal
	local atem = weich(stufe(t, 3.2, 3.85)) * (1 - stufe(t, 4.6, 5))
	local schlag = math.exp(-math.max(nach3, 0) * 3) * (if nach3 >= 0 then 1 else 0)
	local pneig = CFrame.new(self.portal) * self.vorCF * CFrame.Angles(rad(-9), 0, 0) -- etwas zur Kamera geneigt
	for i, r in self.ringe do
		local auf = raus(stufe(t, r.ab, r.ab + 0.5))
		local zu = weich(stufe(t, 5.02 + 0.07 * (5 - i), 5.4 + 0.05 * (5 - i)))
		leg(r.b, pneig * CFrame.new(0, r.y, 0) * CFrame.Angles(0, t * r.v * (1 + 1.4 * atem), 0), r.d * (0.25 + 0.75 * auf) * (1 - 0.8 * zu), auf * (1 - zu))
	end
	local pm = fenster(t, 0.7, 1.35, 4.95, 5.45)
	leg(self.pmitte, pneig * CFrame.new(0, 2, 0) * CFrame.Angles(0, -t * 0.4, 0), (10 + 3 * atem + 4 * schlag) * (0.4 + 0.6 * pm), pm)
	zeig(self.pschein, self.portal, (9 + 2 * atem + 6 * schlag) * (0.4 + 0.6 * pm), pm * (0.42 + 0.08 * atem), oben)
	for _, q in self.tropfen do
		local r = q.r * (1 - 0.9 * weich(stufe(t, 5, 5.5)))
		zeig(q.b, (pneig * CFrame.new(kreis(q.w + t * q.v, r, q.y + 0.25 * math.sin(t * 2 + q.w * 3)))).Position, q.gr * (0.85 + 0.2 * math.sin(t * 5 + q.w * 7)), fenster(t, 0.95, 1.35, 5, 5.45), oben)
	end
	-- Lichtsaeule und wandernde Strahlen
	local sb = weich(stufe(t, T.saeule, T.saeule + 0.3))
	local schmal = weich(stufe(t, 4.98, 5.6))
	local unten = self.portal:Lerp(Vector3.new(0, boden, 0), raus(stufe(t, T.saeule - 0.02, T.saeule + 0.2)))
	for i, s in self.saeulen do
		linie(s, self.portal, unten, (({ 7.5, 3.4 })[i] + 0.6 * atem + 2 * schlag) * (1 - 0.85 * schmal), sb * (1 - schmal) * (({ 0.26, 0.2 })[i] + 0.02 * atem + 0.1 * schlag))
	end
	for i, s in self.strahlen do
		local x = weich(stufe(t, 0.8 + i * 0.04, 1.2 + i * 0.04))
		local p = kreis(s.w + t * s.v, s.r * (0.5 + 0.5 * x), boden)
		linie(s.b, self.portal, self.portal:Lerp(p, x), 1.1 + 0.5 * math.sin(t * 1.4 + i), x * (1 - weich(stufe(t, 4.9, 5.3))) * (0.2 + 0.08 * math.sin(t * 2.3 + i * 2)))
	end
	self.himmelslicht.Brightness = 3 * sb * (1 - schmal) + 2 * atem

	-- Siegel: acht Linien verbinden sich nacheinander zum Stern, dann erscheint das ganze Muster
	local SR = 5.4
	local sw = self.wVorne + 0.12 * math.max(0, t - 1.4)
	for i, l in self.linien do
		local a = ((i - 1) * 3) % 8
		local x = weich(stufe(t, 0.8 + (i - 1) * 0.062, 0.9 + (i - 1) * 0.062))
		local p0, p1 = kreis(-(sw + a * pi2 / 8), SR * 0.9, boden + 0.1), kreis(-(sw + (a + 3) * pi2 / 8), SR * 0.9, boden + 0.1)
		local aus = 1 - stufe(t, 1.45, 1.8)
		linie(l, p0, p0:Lerp(p1, x), 0.26, if x > 0 then aus else 0)
		zeig(self.funk[i], p0:Lerp(p1, x) + HOCH * 0.1, 1.5, if x > 0 and x < 1 then 1 else 0, oben)
	end
	local sg = weich(stufe(t, 1.2, 1.6)) * (1 - weich(stufe(t, 5.72, 5.95)))
	local sh = 0.72 + 0.28 * atem
	leg(self.siegel, fuss * CFrame.Angles(0, -sw, 0), SR * 2 * (1 + 0.06 * atem), sg * sh)
	leg(self.siegel2, fuss * CFrame.new(0, 0.05, 0) * CFrame.Angles(0, sw * 2, 0), SR * 2.5 * (0.8 + 0.2 * weich(stufe(t, 1.3, 1.8))), sg * (0.4 + 0.5 * atem))

	-- Goldblaeschen
	local sog = weich(stufe(t, 3.05, 3.55))
	for _, k in self.kugeln do
		local a = t - k.g
		if k.tot or a < 0 then an(k.b, 0) continue end
		local w = k.w + k.v * (a + 1.6 * math.max(0, t - 3.2))
		local y = boden + 0.2 + k.auf * a - 0.22 * a * a
		local ort = kreis(w, k.r * (1 - 0.16 * stufe(a, 0, 2)), y) + Vector3.new(math.sin(t * 2.4 + k.p), 0, math.cos(t * 2 + k.p)) * 0.25
		local gr = k.gr * raus(stufe(a, 0, 0.2))
		local sicht = 0.95
		if sog > 0 then -- ordnen sich zu geneigten Umlaufbahnen
			local neig = CFrame.Angles(rad(-28 + 19 * k.bahn), 0, rad(24 - 16 * k.bahn))
			ort = ort:Lerp(hub - HOCH * 1.4 + neig * kreis(w * (if k.bahn % 2 == 0 then 1 else -1), k.rb, 0), sog)
		end
		if k.sog and t > k.sog then -- eingeatmet
			local x = stufe(t, k.sog, k.sog + 0.24)
			local rel = ort - mund
			local wk = 1.5 * x * x
			local c, s = math.cos(wk), math.sin(wk)
			ort = mund + Vector3.new(rel.X * c + rel.Z * s, rel.Y, rel.Z * c - rel.X * s) * (1 - x ^ 1.8)
			gr *= 1 - 0.5 * x
			if x >= 1 then k.tot = true an(k.b, 0) continue end
		elseif t >= T.i2 then -- weggeschleudert, schweben aus und platzen
			k.von = k.von or ort
			local x = t - T.i2
			local r = k.von - kern
			k.weg = k.weg or (if r.Magnitude > 0.1 then r.Unit else HOCH) * rng:NextNumber(5, 10)
			ort = k.von + k.weg * raus(stufe(x, 0, 1.1)) + HOCH * (0.8 * x)
			local p = T.i2 + 0.7 + k.p * 0.12
			local px2 = stufe(t, p, p + 0.08)
			gr *= 1 + 0.5 * px2
			sicht *= 1 - px2
			if px2 >= 1 then k.tot = true self:stauben(self.ruecken.CFrame:PointToObjectSpace(self.basis + ort), 0, 2) an(k.b, 0) continue end
		end
		zeig(k.b, ort, gr, sicht * stufe((cam.Position - self.basis - ort).Magnitude, 5, 9), oben)
	end
	for i, a in self.aufwind do
		a.teil.CFrame = CFrame.new(self.basis + HOCH * (boden + 0.6)) * CFrame.Angles(0, t * (if i == 1 then 2.6 else -1.8), 0)
		a.e.Rate = if t > 1.1 and t < 3.8 then 95 * viel * weich(stufe(t, 1.1, 1.9)) elseif t > 5.7 and t < 5.9 then 120 * viel else 0
	end

	-- Phase 3: Energieringe unter der Figur
	for _, r in self.stufen do
		local x = stufe(t, r.ab, r.ab + 0.75)
		leg(r.b, CFrame.new(0, boden + 0.25 + self.hub * (1 - 0.35 * x), 0) * CFrame.Angles(0, t * 2, 0), 1.6 + 8.5 * raus(x), if x > 0 then (1 - x) ^ 1.3 else 0)
	end
	-- Heiligenschein
	local hs = weich(stufe(t, T.schein, 2.15))
	local hz = weich(stufe(t, 5, 5.28))
	local hcf = CFrame.new(kopf + HOCH * (1.75 + 0.06 * math.sin(t * 3))) * self.vorCF * CFrame.Angles(rad(14 + 3 * math.sin(t * 1.7)), 0, rad(3 * math.sin(t * 2.1)))
	local hw = t * 1.3 + 3.2 * math.max(0, math.min(t, 4.6) - 3.1) ^ 1.6 -- dreht beim Atem schneller
	for i, r in self.schein do
		leg(r.b, hcf * CFrame.new(0, r.y, 0) * CFrame.Angles(0, hw * r.v, 0), r.d * (0.4 + 0.6 * raus(stufe(t, T.schein + 0.1 * i, 2.1 + 0.1 * i))) * (1 + 0.6 * hz), hs * (1 - hz))
	end
	for i, p in self.scheinPerlen do
		zeig(p, (hcf * CFrame.new(kreis(hw * 0.8 + i * pi2 / 8, 1.62, 0.1))).Position, 0.3 + 0.08 * math.sin(t * 5 + i), hs * stufe(t, 1.9, 2.2) * (1 - hz), oben)
	end
	self:einmal("scheinweg", t, 5.06, function()
		for i = 1, 4 do self:stauben(self.ruecken.CFrame:PointToObjectSpace(self.basis + (hcf * CFrame.new(kreis(i * pi2 / 4, 1.5, 0))).Position), 1, 5) end
	end)

	-- Phase 4: Fluegel
	self:fluegelSchritt(t)
	self:einmal("offen", t, T.offen + 0.04, function()
		self.knall.CFrame, self.knall.Size = CFrame.new(self.basis + hub - HOCH * 1.5), Vector3.new(5, 3, 5)
		self.wurf:Emit(math.floor(22 * viel))
		self.glitzer:Emit(math.floor(80 * viel))
	end)

	-- Phase 5: Energiebaender
	local kopfL, schwanz = weich(stufe(t, T.atem, 3.6)), weich(stufe(t, 3.62, 3.98))
	local function punkt(band, u)
		local y = self.portal:Lerp(mund, u ^ 0.8)
		local r = 0.8 + 6.2 * math.sin(math.pi * math.clamp(u, 0, 1)) ^ 1.3 * (1 - 0.35 * u)
		if u > 0.8 then r *= (1 - (u - 0.8) / 0.2) ^ 0.8 end
		return y + kreis(band.w + (u * 6.6 + t * 1.6) * band.v, r, 0)
	end
	for _, band in self.baender do
		local n = #band.s
		if kopfL > 0 and schwanz < 1 and da.goldband then
			for k = 0, n do
				local u = schwanz + (kopfL - schwanz) * k / n
				local p = punkt(band, u)
				local tan = (punkt(band, math.min(1, u + 0.01)) - punkt(band, math.max(0, u - 0.01))) / (math.min(1, u + 0.01) - math.max(0, u - 0.01))
				band.p[k] = { p = p, l = tan.Magnitude * (kopfL - schwanz) / n / 3, cf = if tan.Magnitude > 0.05 then CFrame.lookAt(p, p + tan) * CFrame.Angles(0, rad(90), 0) else CFrame.new(p) }
			end
			for k, s in band.s do
				local p0, p1 = band.p[k - 1], band.p[k]
				if not s.an then
					s.an, s.b.Enabled = true, true
					s.b.Transparency = zahlen({ 0, if k == 1 then 1 else 0.12 }, { 1, if k == n then 0.6 else 0.12 })
				end
				s.a0.CFrame, s.a1.CFrame = p0.cf, p1.cf
				s.b.CurveSize0, s.b.CurveSize1 = p0.l, p1.l
				s.b.Width0, s.b.Width1 = 1.9 - 1.5 * (k - 1) / n, 1.9 - 1.5 * k / n
			end
		else
			for _, s in band.s do if s.an then s.an, s.b.Enabled = false, false end end
		end
	end

	-- Phase 6: Ringe, Schockwelle, Lichtausbruch, Federn
	for _, e in self.ereignis do
		local x = stufe(t, e.ab, e.ab + e.dauer)
		if x > 0 and not e.ort then e.ort = kern end
		leg(e.b, if e.ort then CFrame.new(e.ort) * e.cf * CFrame.Angles(0, t * 1.5, 0) else CFrame.identity, e.von + (e.bis - e.von) * raus(x), if x > 0 then 0.7 * (1 - x) ^ 1.6 else 0)
	end
	for i, b in self.bodenwellen do -- gross beim dritten Impuls, vorher einmal beim Oeffnen der Fluegel, zum Schluss duenn bei der Landung
		local ab, dauer, bis = T.i3 + 0.02 + 0.06 * i, 0.95, 74 - 14 * i
		if t < 4.2 then ab, dauer, bis = T.offen + 0.03 + 0.05 * i, 0.7, 40 - 7 * i
		elseif i == 2 and t > T.boden - 0.02 then ab, dauer, bis = T.boden, 0.55, 17 end
		local x = stufe(t, ab, ab + dauer)
		local wo = if t < 4.2 or (i == 2 and t > T.boden - 0.02) then Vector3.zero else Vector3.new(kern.X, 0, kern.Z)
		leg(b, CFrame.new(wo.X, boden + 0.16 + 0.05 * i, wo.Z), 3 + bis * raus(x), if x > 0 then 0.8 * (1 - x) ^ 1.3 else 0)
	end
	local bl = stufe(nach3, 0, 0.34)
	zeig(self.blitz, kern, 10 + 12 * raus(bl), if nach3 >= 0 then 0.65 * (1 - bl) ^ 2.4 else 0, oben)
	zeig(self.blitzstern, kern, 10 + 22 * raus(bl), if nach3 >= 0 then (1 - bl) ^ 1.3 else 0, oben)
	for _, f in self.fallfedern do
		local a = t - f.g
		if a < 0 then continue end
		local ort = f.ort + self.vorne * 2.5 + hub * 0.4 + HOCH * -f.v * a + Vector3.new(math.sin(a * 2.4 + f.p), 0, math.cos(a * 2 + f.p)) * 0.8
		local w = 0.9 * math.sin(a * 2.4 + f.p + 0.8)
		local achse = (oben * math.cos(w) + cam.RightVector * math.sin(w))
		zeig(f.b, ort, f.l, stufe(a, 0, 0.12) * (1 - stufe(t, f.weg, f.weg + 0.15)) * (if ort.Y < boden + 0.4 then 0 else 1), achse, 0.3)
	end
	self.lampe.Position = if t < T.mini then hub - HOCH * 1 + self.vorne * 1.5 else kern
	self.lampenlicht.Brightness = 1.6 * fenster(t, 0.5, 0.7, 5.5, 6) + 1 * atem + 0.8 * self.puls + 2 * schlag
	self.lampenlicht.Range = if nach3 >= 0 then 28 else 22

	-- Phase 8: Siegel zerfaellt, letzte Blase landet auf der Schulter
	self:einmal("siegelweg", t, 5.74, function()
		self.knall.CFrame, self.knall.Size = CFrame.new(self.basis + HOCH * (boden + 0.4)), Vector3.new(8, 0.4, 8)
		self.wurf.Speed, self.wurf.Acceleration = NumberRange.new(0.5, 2.5), Vector3.new(0, 3.5, 0)
		self.wurf:Emit(math.floor(30 * viel))
	end)
	local arm = self.char:FindFirstChild("LeftUpperArm") or self.char:FindFirstChild("Left Arm") or self.kopf
	local sp = arm.Position - self.basis + HOCH * (arm.Size.Y / 2 + 0.24)
	local lx = weich(stufe(t, 5.3, 5.78))
	local pop = stufe(t, 5.84, 5.89)
	zeig(self.schulter, sp + HOCH * 3.4 * (1 - lx) - self.rechts * (0.6 * math.sin(t * 6) + 0.4) * (1 - lx), 0.46 * (1 + 0.5 * pop), stufe(t, 5.3, 5.4) * (1 - pop), oben)
	local ps = stufe(t, 5.84, 6.15)
	zeig(self.schulterstern, sp, 1.5 * raus(stufe(ps, 0, 0.3)), if ps > 0 then 1 - ps else 0, oben)

	-- Gesicht
	local staun = 0.5 * fenster(t, 0.15, 0.35, 0.55, 0.7) + 0.8 * fenster(t, 0.75, 1.1, 1.8, 2.3) + 0.6 * fenster(t, 4.95, 5.15, 5.6, 5.8)
	self:gesichtSetzen(stufe(t, 3.35, 3.85) * (1 - stufe(t, 4.5, 4.65)), 0.9 * fenster(t, 1.9, 2.3, 2.75, 2.85) + 0.85 * fenster(t, 3.3, 3.5, 4.55, 4.75), staun, math.max(stufe(t, 3.75, 3.95) * (1 - stufe(t, 4.75, 4.9)), math.sin(math.pi * stufe(t, 0.1, 0.24))))
end

function W:weg() -- raeumt alles ausser der Goldhaut auf (die gehoert zur Blase)
	if self.tot then return end
	self.tot = true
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
	local huelle = neu("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.85), Size = UDim2.fromScale(0.6, 0.23), BackgroundTransparency = 1, Parent = gui })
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
		huelle.Position = UDim2.fromScale(0.5, 0.85 + 0.025 * (1 - raus(stufe(t, 0, 0.5))))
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

-- ---------- Eigener Spieler: Kamera und Farben ----------
-- { Zeit, Winkel (0 = von vorn, 90 = von der rechten Seite), Abstand, hoch, Blick nach vorn, Blick nach oben }
-- Wurfplatz: Gelaender 6 vor der Figur (3 hoch), Laterne seitlich 13 / vor 5.5 (6 hoch): dazwischen, davor oder darueber bleiben
local KAMERA = {
	{ 0, 62, 10.5, 0.6, 1, -1.5 }, { 0.42, 48, 6.8, 0.2, 0.8, -0.2 }, { 0.62, 50, 6.8, 0, 0.7, 0 }, { 1.05, 60, 9.4, -2, 0.3, 2.6 }, { 1.45, 63, 10.4, -3, 0.2, 3.9 }, { 2.15, 57, 11.4, -1, 0.2, 3.9 },
	{ 2.7, 34, 14, 0.6, 0, 4 }, { 3.1, 5, 16.5, 1, 0, 4.2 }, { 3.5, 30, 14.5, 2.6, 0.6, 3.9 }, { 3.88, 52, 11.6, 3.7, 1.6, 3.5 }, { 4.05, 53, 11.8, 3.7, 1.9, 3.5 }, { 4.3, 47, 15.5, 4.6, 3, 3.6 }, { 4.66, 37, 20.5, 7.2, 3.2, 3.5 },
	{ 5, 48, 20, 7.4, 2.6, 3.2 }, { 5.35, 58, 18.5, 7.4, 3, 2.6 }, { 5.65, 72, 16.5, 5.6, 3.4, 1.2 }, { 6, 98, 13.6, 2.6, 4, 0.4 },
}
local KSPUR = {}
for n = 2, 6 do
	KSPUR[n] = {}
	for i, k in KAMERA do KSPUR[n][i] = { k[1], k[n] } end
end
local BLICKFELD = { { 0, 0 }, { 0.5, -7 }, { 0.7, -7 }, { 1.4, 4 }, { 2.2, 2 }, { 3.05, 5 }, { 3.9, -8 }, { 4.02, -9 }, { 4.25, -3 }, { 4.55, -2 }, { 4.68, 5 }, { 5.1, 1 }, { 6, 0 } }

-- o = { figur, blase, innen, ordner, cam, ziel = Vector3 (hier uebernimmt der Flug), beiKnall = function (hier erst bei der Uebergabe), weg = BillboardGui, tor = Part (beides solange ausgeblendet) }
function W.eigen(o)
	local cam, figur = o.cam, o.figur
	local fov = cam.FieldOfView
	local farbe = neu("ColorCorrectionEffect", { Name = "DivineFarbe", Parent = Lighting })
	o.eigen = true
	local lauf = figur:spielen("divine")
	local e = W.neu(o)
	local flieger = o.flug and o.flug(lauf, T.flug, T.flug) -- FlugRegler: Fluegel und Schein gehen auf die Blase ueber
	local basis, vorne, rechts = e.basis, e.vorne, e.rechts
	local start = cam.CFrame
	if o.weg then o.weg.Enabled = false end
	local tor = o.tor
	-- Anzeigen ausblenden und andere Geraeusche daempfen; kommt am Ende sicher zurueck
	local guis, toene = {}, {}
	local pg = Players.LocalPlayer:FindFirstChildOfClass("PlayerGui")
	for _, g in if pg then pg:GetChildren() else {} do
		if g:IsA("ScreenGui") and g.Enabled and g.Name ~= "TouchGui" and g.Name ~= "DivineAnzeige" then table.insert(guis, g) end
	end
	for _, d in { workspace, game:GetService("SoundService") } do
		for _, s in d:GetDescendants() do
			if s:IsA("BillboardGui") and s.Enabled and s ~= o.weg then table.insert(guis, s) end
			if s:IsA("Sound") and s ~= e.ton and s.Playing then table.insert(toene, { s = s, v = s.Volume }) end
		end
	end
	local function zurueck()
		for _, g in guis do g.Enabled = true end
		for _, s in toene do s.s.Volume = s.v end
	end
	local ok, fehler = pcall(function()
		cam.CameraType = Enum.CameraType.Scriptable
		while true do
			local t = os.clock() - lauf.start
			if t >= T.ende then break end
			if not figur.hrp.Parent then error("Figur weg") end
			local k = {}
			for n = 2, 6 do k[n] = kurve(KSPUR[n], t) end
			local w = rad(k[2])
			local cf = CFrame.lookAt(basis + (rechts * math.sin(w) + vorne * math.cos(w)) * k[3] + HOCH * k[4], basis + vorne * k[5] + HOCH * k[6])
			cf = start:Lerp(cf, weich(stufe(t, 0, 0.4)))
			local z = 0.16 * glockeBei(t, T.offen + 0.08, 0.1) + 0.03 * weich(stufe(t, 3.4, 3.85)) * (1 - stufe(t, 3.85, 3.9))
			for i, ab in { T.i1, T.i2, T.i3 } do if t >= ab then z += ({ 0.08, 0.14, 0.55 })[i] * math.exp(-(t - ab) * (if i == 3 then 6 else 11)) end end
			cam.CFrame = cf * CFrame.new(math.noise(t * 14, 1) * z * 2, math.noise(t * 14, 7) * z * 2, 0) * CFrame.Angles(0, 0, math.noise(t * 14, 13) * z * 0.05)
			cam.FieldOfView = fov + kurve(BLICKFELD, t)
			e:schritt(t)
			-- warmes Gold; vor dem ersten Impuls wird es einen Moment dunkler
			local warm = fenster(t, 0.6, 1.4, 5.3, 5.95)
			local still = fenster(t, 3.6, 3.86, 4, 4.06)
			farbe.Brightness = -0.1 * warm - 0.06 * still + 0.09 * glockeBei(t, T.offen + 0.05, 0.08) + (if t < T.i3 then 0 else 0.16 * math.exp(-(t - T.i3) * 10))
			farbe.Contrast, farbe.Saturation = 0.1 * warm + 0.05 * still, 0.04 * warm
			farbe.TintColor = WEISS:Lerp(rgb(255, 236, 200), warm)
			if tor then tor.LocalTransparencyModifier = weich(stufe(t, 0.3, 0.7)) end
			e:einmal("guiweg", t, 0.12, function() for _, g in guis do g.Enabled = false end end)
			e:einmal("anzeige", t, 0.2, function() W.anzeige(T.i3 + 0.08 - t) end)
			local leise = 1 - 0.88 * fenster(t, 0.45, 1, 5.3, 5.95)
			for _, s in toene do s.s.Volume = s.v * leise end
			RunService.RenderStepped:Wait()
		end
		-- Letzter Atemzug und Abschuss, siehe Buehne.eigen; die Anzeigen kommen erst nach der Landung zurueck (Client)
		for _, s in toene do s.s.Volume = s.v end
		toene = {}
		o.hud = zurueck
		farbe.Enabled = false
		if o.beiKnall then task.spawn(o.beiKnall) end
		local von = e.mitte
		o.kamera = o.kameraNeu and o.kameraNeu(von, flieger)
		while true do
			local t = os.clock() - lauf.start
			local a = stufe(t, T.ende, T.flug)
			if not figur.hrp.Parent then error("Figur weg") end
			local pos = Buehne.anStab(von, figur, W.GROESSE, stufe(t, T.ende, T.flug - 0.15)) + (if flieger then flieger:versatz() else Vector3.zero)
			if o.kamera then o.kamera(pos, vorne) end
			e.fest = pos
			e:schritt(t)
			if a >= 1 then break end
			RunService.RenderStepped:Wait()
		end
	end)
	if not o.kamera then cam.FieldOfView = fov end
	if not ok or not o.hud then zurueck() o.hud = nil end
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

W.BILD, W.da = BILD, da -- fuer FlugTeile
-- Bilder und Ton vorab laden (siehe Overcharge.lua)
function W.laden() H.vorladen(BILD, da, TON) end

return W
