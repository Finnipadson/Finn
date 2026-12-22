-- Bubble Safari: FlugRegler (ModuleScript). Der gemeinsame Regler fuer Pusten -> Abloesen -> Fliegen -> Landen -> Platzen, fuer alle fuenf Blasen, eigene und fremde.
-- Er beobachtet nur die vorhandene Blase (Ort, Groesse) und legt Verformung, Haut, Effekte und Ton darueber. Bewegung und Flugbahn bestimmen weiter Client/Buehne/Divine/PusteFiguren.
--   local r = FlugRegler.neu{ art, blase, innen, figur, lauf, ab, los, eigen, groesse, gold }   -- beim Beginn des Pustens; ab = Loesen, los = Beginn des Flugs (Sekunden der Pusteanimation)
--   pos + r:versatz()                                                                           -- kleines Schweben und Zittern, das der Bewegung zugeschlagen wird
--   FlugRegler.flug{ regler, blase, innen, start, weite, drift, dauer, groesse, jeBild }         -- die ganze Flugbahn, kehrt bei der Landung zurueck
--   r:landen() / r:platzen()                                                                    -- danach raeumt er sich selbst auf
-- Zustaende (r.zustand): INFLATING, CHARGING, DETACHING, LAUNCHING, FLYING, ENDING, POPPING.
-- Es gibt genau eine RenderStepped-Verbindung fuer alle Blasen; sie laeuft nur, solange es Blasen gibt.
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local RS = script.Parent
local F = require(RS:WaitForChild("FlugDaten"))
local Z = require(RS:WaitForChild("FlugTeile"))
local Buehne = require(RS:WaitForChild("Buehne"))
local FlugHaut = require(RS:WaitForChild("FlugHaut"))
local FlugTon = require(RS:WaitForChild("FlugTon"))
local FlugAbschuss, FlugSinne = require(RS:WaitForChild("FlugAbschuss")), require(RS:WaitForChild("FlugSinne"))
local H = Z.H
local stufe, weich, raus, neu, teil = H.stufe, H.weich, H.raus, H.neu, H.teil
local WEISS, rgb = Z.WEISS, Z.rgb
local ARTEN = { normal = "FlugNormal", overcharge = "FlugOvercharge", tornado = "FlugTornado", cosmic = "FlugCosmic", divine = "FlugDivine" }
local rng = Random.new()
local PUNKTE = 24 -- Stuetzpunkte der zurueckliegenden Bahn
local R = {}
R.__index = R

-- ---------- Uhr (nur im Testmenue langsamer) ----------
R.zeitlupe = 1
local uhrBasis, uhrReal = 0, os.clock()
function R.zeit() return uhrBasis + (os.clock() - uhrReal) * R.zeitlupe end
function R.zeitlupeSetzen(f)
	uhrBasis, uhrReal = R.zeit(), os.clock()
	R.zeitlupe = f
end

local alle = {}
R.alle = alle
local verb
local function alleSchritt(dt)
	dt = math.min(dt, 0.1)
	for i = #alle, 1, -1 do
		local r = alle[i]
		if R.zeitlupe ~= 1 and r.lauf and not r.imFlug then r.lauf.start += dt * (1 - R.zeitlupe) end
		local ok, fehler = pcall(r.schritt, r, dt * R.zeitlupe)
		if not ok then
			warn("Fluganimation:", fehler)
			pcall(r.weg, r)
		end
		if r.tot then table.remove(alle, i) end
	end
	if #alle == 0 and verb then
		verb:Disconnect()
		verb = nil
	end
end

function R.neu(o)
	local art = if ARTEN[o.art] then o.art else "normal"
	local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	local self = setmetatable({
		art = art, d = F[art], blase = o.blase, innen = o.innen, figur = o.figur, lauf = o.lauf, ab = o.ab, los = o.los, eigen = o.eigen == true, gold = o.gold == true,
		viel = (if o.eigen then 1 else 0.6) * (if touch then 0.6 else 1), zustand = "INFLATING", pos = o.blase.Position, v = Vector3.zero, tempo = 0, mass = 0, D = o.groesse, u = rng:NextNumber(0, 50),
		kraft = 0, spur = 0, gleit = 0, L = o.groesse, k = 1, kv = 0, zug = 0, zugV = 0, lod = 1, bahnliste = {}, wegTab = {}, heb = 0, zittern = 0, stossen = 0, wellen = 0, laden = 0, imFlug = false, t = 0,
		lade = o.lauf and o.lauf.lade or F.LADE, sammeln = 0, druck = 0, entladung = 0, glut = 0, wenig = Buehne.wenigBlitz(), ereignisse = {}, geraet = {},
	}, R)
	self.vorne = if o.figur then o.figur.hrp.CFrame.LookVector else Vector3.zAxis
	self.f, self.fTraege = self.vorne, self.vorne
	self.dehn = H.dehnVon(o.blase)
	self.dehn.f = self.vorne
	self.ordner = neu("Folder", { Name = "BubbleFlug", Parent = workspace })
	self.nabe = teil(self.ordner, { Name = "Nabe", CFrame = CFrame.new(self.pos) }) -- steht immer in der Mitte der Blase
	self.ort = teil(self.ordner, { Name = "Ort" }) -- bleibt stehen: Tropfen, Seifenfaden, Druckwelle beim Abloesen, Platzen
	if art == "normal" or art == "overcharge" then
		self.hautteil = teil(o.blase, { Name = "Haut", CFrame = CFrame.new(self.pos) })
		self.haut = FlugHaut.neu(self)
	end
	self:loesenBauen()
	self.ringe = {}
	self.ton = FlugTon.neu(self)
	if self.eigen then self.licht = neu("PointLight", { Brightness = 0, Range = 24, Color = self.d.licht or WEISS, Shadows = false, Parent = self.nabe }) end
	self.modul = require(RS:WaitForChild(ARTEN[art])).neu(self)
	self.abschuss = FlugAbschuss.neu(self)
	if self.eigen then self.sinne = FlugSinne.neu(self) end
	self.folge = o.blase:GetPropertyChangedSignal("CFrame"):Connect(function() self:folgen() end)
	table.insert(alle, self)
	if not verb then verb = RunService.RenderStepped:Connect(alleSchritt) end
	return self
end

function R:folgen() -- sofort nachruecken, sobald die Blase bewegt wird
	local p = self.blase.Position
	if p == self.pos then return end
	self.pos = p
	local cf = CFrame.new(p)
	if self.nabe then self.nabe.CFrame = cf end -- nach der Landung sind die Effekte weg, die Haut muss der Blase weiter folgen
	if self.hautteil then self.hautteil.CFrame = cf end
end

-- ---------- Werkzeuge fuer die fuenf Effektmodule ----------
-- Ort s Studs hinter der Blase, entlang der wirklich geflogenen Bahn (relativ zur Mitte)
function R:hinter(s, w, rad)
	if s < 0 then -- vor der Blase
		local p = self.f * -s
		return if w then p + (self.q1 * math.cos(w) + self.q2 * math.sin(w)) * rad else p
	end
	local x = math.clamp(s / self.schrittweite, 0, PUNKTE - 0.001)
	local i = math.floor(x)
	local tab = self.wegTab
	local p = (tab[i] or Vector3.zero):Lerp(tab[i + 1] or Vector3.zero, x - i)
	if w then p += (self.q1 * math.cos(w) + self.q2 * math.sin(w)) * rad end
	return p
end
local function laeuft(x, tempo, p) return (x * tempo + p) % 1, math.floor(x * tempo + p) end
R.laeuft = laeuft
-- Ring quer zum Flug, der hinter der Blase zurueckbleibt und waechst
function R:ring(bild, farbe, von, bis, dauer, hell, s0, dreh, haltbar)
	if self.lod > 2 then return end
	local frei
	for _, g in self.ringe do if g.ab == nil and g.name == bild then frei = g break end end
	if not frei then
		if #self.ringe >= 18 then return end
		frei = { name = bild, o = Z.scheibe(self.nabe, bild, WEISS, 1.8, 0.75) }
		table.insert(self.ringe, frei)
	end
	Z.farbig(frei.o, farbe)
	frei.ab, frei.von, frei.bis, frei.dauer, frei.hell, frei.s, frei.dreh, frei.f, frei.haltbar = self.u, von, bis, dauer, hell, s0 or 0, dreh or 0, self.f, haltbar or 1.5
	frei.tempo = 0.55
	return frei
end
-- Ring, der vor der Blase auftaucht, durchbrochen wird und dahinter aufgeht
function R:durchbruch(bild, farbe, d, hell, tempo)
	local g = self:ring(bild, farbe, d * 0.8, d * 1.7, 0.75, hell, -self.D * 1.1, 1, 1.1)
	if g then g.tempo = tempo or 1.3 end
end
-- Energieimpuls im Flug: Kamera, Tempolinien und Stroemungen antworten weich darauf
function R:entladen(x) self.entladung = math.max(self.entladung, x) end
function R:tonSpielen(name, laut, tempo) if self.ton then self.ton:spiel(name, laut, tempo) end end
function R:stoss(x) self.kv += x * 14 end -- Impuls auf die Streckung (Feder)
function R:welle(x) self.wellen = math.max(self.wellen, x) self.wellenAchse = nil end -- kleine Welle ueber die Oberflaeche
function R:schuetteln(x) self.stossen = math.max(self.stossen, x) end -- liest FlugKamera
function R:teilPos(name, ersatz) -- Koerperteil der Figur, relativ zur Blase
	local c = self.figur and self.figur.char
	local p = c and (c:FindFirstChild(name) or c:FindFirstChild(ersatz or "Head") or c:FindFirstChild("HumanoidRootPart"))
	return if p then p.Position - self.pos else nil
end

-- ---------- Abloesen: Tropfenform, Seifenfaden, Tropfen, Blaeschen, Druckwelle ----------
function R:loesenBauen()
	local l = {}
	l.faden = Z.band(self.nabe, 7, "band", { LightEmission = 0.45, Brightness = 1.4, ZOffset = -0.1, Color = Z.farbe(rgb(225, 245, 255)) })
	l.kern = Z.band(self.nabe, 7, "linie", { LightEmission = 0.6, Brightness = 1.2, Color = Z.farbe(rgb(230, 248, 255)) })
	l.welle = Z.scheibe(self.ort, "welle", rgb(235, 248, 255), 1.3, 0.6)
	l.tropfen = Z.funken(self.ort, "glanz", { LightEmission = 0.7, Color = Z.farbe(WEISS, rgb(170, 225, 255)), Speed = NumberRange.new(3, 9), SpreadAngle = Vector2.new(180, 180), Acceleration = Vector3.new(0, -16, 0), Drag = 1.2, Lifetime = NumberRange.new(0.35, 0.8), Size = Z.zahlen({ 0, 0.22 }, { 0.7, 0.16 }, { 1, 0 }) })
	l.perlen = {}
	for i = 1, 5 do l.perlen[i] = { o = Z.bild(self.ort, "mini" .. (i % 3 + 1), { LightEmission = 0.35 }), v = Vector3.zero, p = Vector3.zero, g = 0.3 } end
	self.l = l
end
function R:loesenSchritt(dt)
	local l = self.l
	if not l then return end
	local a = self.t - self.ab
	if a < -0.35 then return end
	if a > 2.2 or not self.figur then
		self.l = nil
		for _, i in { l.faden, l.kern } do for _, b in i.b do b:Destroy() end for _, x in i.a do x:Destroy() end end
		self.ort:ClearAllChildren()
		return
	end
	local ring = self.figur.ringMitte
	local wand = if ring and ring.Parent then ring.Position else (l.wand or self.pos)
	l.wand = wand
	local RISS = 0.07 -- der Faden haelt noch einen Augenblick laenger als die Blase am Stab
	local f = self.dehn.f
	local hinten = -f * self.D * 0.4 * self.dehn.k
	local bis = wand - self.pos
	local zug = weich(stufe(a, -0.3, -0.1))
	local hals = 0.35 + 0.6 * weich(stufe(a, -0.12, RISS)) -- wird immer duenner
	local offen = raus(stufe(a, RISS, RISS + 0.16)) -- nach dem Riss schnurren beide Enden zurueck
	local d1, d2 = self.D * 0.55, 1.5
	local sicht = 0.55 * zug * (1 - stufe(a, RISS + 0.08, RISS + 0.18))
	if sicht > 0.01 then
		local wabe = self.u * 9
		local quer = self.q1 or Vector3.xAxis
		local function ort(x) return hinten:Lerp(bis, x) + quer * math.sin(x * 7 + wabe) * 0.12 * (0.4 + offen) end
		local function luecke(x) return if math.abs(x - 0.5) < offen * 0.5 then 0 else 1 end
		l.faden:setz(ort, function(x) return (d1 + (d2 - d1) * x) * (1 - hals * math.sin(math.pi * math.clamp(x, 0, 1)) ^ 0.6) + 0.05 end, function(x) return sicht * luecke(x) end)
		l.kern:setz(ort, function(x) return 0.12 + 0.35 * (1 - hals) end, function(x) return sicht * 0.8 * luecke(x) end)
	else
		l.faden:aus()
		l.kern:aus()
	end
	if a >= RISS and not l.gerissen then
		l.gerissen = true
		self.ort.CFrame = CFrame.new(wand)
		l.ab = self.u
		self:tonSpielen("plopp", 0.7, 1.15 - self.D * 0.03)
		self.ton:los()
		if self.lod <= 2 then l.tropfen:Emit(math.ceil(16 * self.viel)) end
		l.anzahl = if self.lod <= 2 then rng:NextInteger(3, 5) else 0
		for i, p in l.perlen do
			p.p, p.v, p.g, p.dauer = rng:NextUnitVector() * 0.3, f * rng:NextNumber(-3, 2) + rng:NextUnitVector() * 2.6 + Vector3.yAxis * 1.4, rng:NextNumber(0.25, 0.6), rng:NextNumber(0.9, 1.6)
		end
	end
	if l.gerissen then
		local b = self.u - l.ab
		local x = stufe(b, 0, 0.45)
		Z.leg(l.welle, Z.quer(f), 1.2 + self.D * 0.95 * raus(x), if x < 1 then 0.6 * (1 - x) ^ 1.4 else 0)
		local oben = workspace.CurrentCamera.CFrame.UpVector
		for i, p in l.perlen do
			local y = b / p.dauer
			p.v *= math.exp(-dt * 1.4)
			p.v += Vector3.yAxis * dt * 0.8
			p.p += p.v * dt
			Z.zeig(p.o, p.p, p.g * (1 + 0.6 * stufe(y, 0.93, 1)), if i <= l.anzahl then stufe(y, 0, 0.08) * (1 - stufe(y, 0.93, 1)) else 0, oben)
		end
	end
end

-- Kleiner Zuschlag zur Bewegung: Vorschnellen beim Abloesen, seitliches Schweben im Flug, Auftrieb der Fluegel, Zittern beim Aufladen
function R:versatz()
	local d, u = self.d, self.u
	local v = Vector3.zero
	if self.imFlug then
		local m = self.schwanken or 0
		v = (self.q1 or Vector3.xAxis) * d.schwank * m * (math.sin(u * 1.7) * 0.6 + math.noise(u * 0.8, 3) * 1.4) + Vector3.yAxis * (d.schwank * m * 0.7 * (math.sin(u * 2.3 + 1) * 0.6 + math.noise(u * 0.7, 9)) + self.heb * m)
		if self.zittern > 0.01 then v += Vector3.new(math.noise(u * 31, 1), math.noise(u * 31, 5), math.noise(u * 31, 9)) * self.zittern * 0.45 end
	else
		local still = if self.t - self.ab > -self.lade * 0.15 then 0.15 else 1
		local z = (0.05 * self.sammeln + 0.12 * self.druck) * still * self.d.wucht ^ 0.5
		if z > 0.001 then v = Vector3.new(math.noise(u * 27, 1), math.noise(u * 27, 5), math.noise(u * 27, 9)) * z * 2 end
	end
	return v
end

-- ---------- Ein Bild ----------
function R:zustandSetzen(z)
	if self.zustand == z then return end
	self.zustand, self.seit = z, self.u
end
function R:schritt(dt)
	if self.tot then return end
	local lebt = self.blase.Parent ~= nil and self.blase:IsDescendantOf(workspace)
	if lebt then self:folgen() end
	self.u += dt
	if self.lauf and not self.imFlug then self.t = os.clock() - self.lauf.start else self.t += dt end
	local t, a = self.t, self.t - self.ab
	local cam = workspace.CurrentCamera.CFrame

	-- Zustand
	if not lebt then self:zustandSetzen("POPPING")
	elseif self.gelandet then self:zustandSetzen("ENDING")
	elseif self.imFlug then self:zustandSetzen(if self.u - self.flugAb > 0.65 then "FLYING" else "LAUNCHING")
	elseif a >= 0 then self:zustandSetzen("LAUNCHING")
	elseif a >= -self.lade * 0.15 then self:zustandSetzen("DETACHING")
	elseif a >= -self.lade then self:zustandSetzen("CHARGING") end

	-- Tempo und Richtung aus der wirklichen Bewegung
	local war = self.letzt or self.pos
	if dt > 0 then
		local roh = (self.pos - war) / dt
		self.v = self.v:Lerp(roh, 1 - math.exp(-dt * 25))
	end
	self.letzt = self.pos
	self.tempo = self.v.Magnitude
	local mass = math.clamp(math.log(1 + self.tempo / 15) / math.log(41), 0, 1.15) -- 0 = steht, 1 = 600 Studs/s
	local bremst = if dt > 0 then (self.mass - mass) / dt else 0
	self.mass = mass
	local ziel = if self.tempo > 3 and a > 0 then self.v.Unit else self.f
	if a <= 0 then ziel = self.vorne end
	self.f = self.f:Lerp(ziel, 1 - math.exp(-dt * 14))
	self.f = if self.f.Magnitude > 0.05 then self.f.Unit else ziel
	self.fTraege = self.fTraege:Lerp(self.f, 1 - math.exp(-dt * 3.5)) -- haengt nach: Verformung, Heiligenschein
	self.q1 = self.f:Cross(Vector3.yAxis).Unit
	if self.q1 ~= self.q1 then self.q1 = Vector3.xAxis end
	self.q2 = self.q1:Cross(self.f).Unit

	-- Bahn merken und alle gleich weit entfernte Stuetzpunkte ablegen
	local liste = self.bahnliste
	if not liste[1] or (liste[1] - self.pos).Magnitude > 0.35 then
		table.insert(liste, 1, self.pos)
		if #liste > 200 then table.remove(liste) end
	end
	local soll = self.D * self.d.spur * (0.45 + 0.75 * math.min(1, mass)) * (1 - 0.4 * self.laden) * (1 + 0.7 * math.exp(-math.max(0, a) * 2.2) + 0.45 * self.entladung)
	self.L += (soll - self.L) * math.min(1, dt * (if a < 0.4 then 14 else 6)) -- Laenge des Schweifs
	self.schrittweite = self.L * 1.25 / PUNKTE
	do
		local tab, sw = self.wegTab, self.schrittweite
		local p, rest, i, n = self.pos, sw, 1, 1
		tab[0] = Vector3.zero
		while n <= PUNKTE do
			local q = liste[i]
			if not q then -- weiter zurueck gibt es noch keine Bahn
				local dir = if #liste > 3 then (tab[n - 1] - (tab[n - 2] or Vector3.zero)) else -self.f
				dir = if dir.Magnitude > 0.01 then dir.Unit else -self.f
				tab[n] = tab[n - 1] + dir * sw
				n += 1
				continue
			end
			local l = (q - p).Magnitude
			if l >= rest then
				p = p + (q - p) * (rest / l)
				tab[n] = p - self.pos
				n += 1
				rest = sw
			else
				rest -= l
				p = q
				i += 1
			end
		end
	end
	-- So schnell bleiben Teilchen hinter der Blase zurueck: echtes Tempo, aber hoechstens so schnell, dass man sie noch sieht
	local schlupf = math.min(self.tempo, self.D * 5.2)
	self.schlupf = schlupf
	self.gleit += schlupf / math.max(self.L, 1) * dt

	-- Staerke der Effekte
	local wunsch = if a >= 0 and not self.gelandet and lebt then 1 else 0
	local schritt = dt / (if wunsch == 1 then 0.12 else F.FADE)
	self.kraft = if wunsch > self.kraft then math.min(1, self.kraft + schritt) else math.max(0, self.kraft - schritt)
	self.spur = weich(self.kraft) * (0.45 + 0.55 * math.min(1, mass))
	self.schwanken = if self.imFlug then weich(stufe(self.u - self.flugAb, 0.1, 0.9)) * (1 - weich(stufe(self.rest or 0, 0.86, 0.99))) else 0

	-- Entfernung: nah, mittel, fern, sehr fern
	local ab = (cam.Position - self.pos).Magnitude
	local lod = if self.eigen or ab < F.LOD[1] then 1 elseif ab < F.LOD[2] then 2 elseif ab < F.LOD[3] then 3 else 4
	self.lodNeu = lod ~= self.lod
	self.lod = lod

	-- Aufbau vor dem Abschuss: sammeln 0..1, druck 0..1 (zusammengedrueckt)
	local lz = self.lade
	if a < 0 then
		self.sammeln, self.druck = weich(stufe(a, -lz, -lz * 0.4)), weich(stufe(a, -lz * 0.45, -lz * 0.15))
	else
		self.sammeln, self.druck = math.exp(-a * 9), 1 - stufe(a, 0, 0.06)
	end
	self.glut = if self.gelandet then 0 else self.druck + 0.4 * self.sammeln
	self.entladung *= math.exp(-dt * 3.4)
	local presse = 1 - (1 - self.d.druck) * self.druck

	-- Verformung: Feder um (Tempo - Bremsen), dazu die feste Kurve beim Abloesen
	local form = 1 + self.d.streck * math.min(1, mass) - math.clamp(bremst * 0.05, -0.1, 0.14)
	if a < 0.02 then form = 1 end
	local n = math.max(1, math.ceil(dt * 120))
	for _ = 1, n do
		local h = dt / n
		self.kv += ((form - self.k) * 190 - self.kv * 15) * h
		self.k += self.kv * h
	end
	local kurve = Buehne.kurve(F.LOESEN, a) * self.d.ziehen
	local k = math.clamp(self.k + kurve, 0.72, 1.5)
	local dehn = self.dehn
	dehn.f = if a < 0.1 and not self.imFlug then self.vorne else self.fTraege.Unit
	dehn.k, dehn.q = k * (1 - 0.07 * self.laden) * presse, 1 / math.sqrt(k) * (1 - 0.07 * self.laden) * presse
	-- Wabern: mehrere Sinus + Rauschen, wiederholt sich nicht; direkt nach dem Start staerker
	self.wellen *= math.exp(-dt * 2.6)
	local tempo = self.d.weich
	local u = self.u
	local grund = self.d.wabern * (1 + 1.1 * math.exp(-math.max(0, a) * 1.8)) * stufe(a, -0.4, 0.1) * (if self.gelandet then 0.5 else 1)
	dehn.w = grund * (0.45 * math.sin(u * 5.1 * tempo) + 0.3 * math.sin(u * 8.3 * tempo + 1.3) + 0.9 * math.noise(u * 2.7 * tempo, 5)) + self.wellen * math.sin(u * 17)
	if a < 0 and a > -lz then dehn.w += (0.008 * self.sammeln + 0.02 * self.druck) * math.sin(u * 63) * (if a > -lz * 0.15 then 0.15 else 1) end -- vibriert unter dem Druck
	local w = u * 0.9 * tempo + 2 * math.noise(u * 0.4, 2) + self.wellen * 40
	dehn.g = (cam.RightVector * math.cos(w) + cam.UpVector * math.sin(w)).Unit
	if self.form then self.form(dehn) end -- Enthuellung: das Tier drueckt von innen

	if lebt and self.haut then
		self.haut:schritt(dt, if self.art == "normal" then 1 else weich(stufe(t, self.los - 0.7, self.los - 0.15)))
	end
	if not self.nabe then -- Effekte sind schon weg, nur die Haut lebt noch
		if not lebt then self:weg() end
		return
	end
	self:loesenSchritt(dt)
	self.zittern *= math.exp(-dt * 6)
	self.stossen *= math.exp(-dt * 7)
	for _, g in self.ringe do
		if not g.ab then continue end
		local x = (u - g.ab) / g.dauer
		if x >= 1 then
			g.ab = nil
			Z.an(g.o, 0)
			continue
		end
		g.s += schlupf * dt * g.tempo
		Z.leg(g.o, (Z.quer(self.f) + self:hinter(g.s)) * CFrame.Angles(0, g.dreh * (u - g.ab), 0), g.von + (g.bis - g.von) * raus(x), g.hell * stufe(x, 0, 0.08) * (1 - x) ^ g.haltbar * math.max(self.kraft, 0.4))
	end
	if self.kraft > 0 or a > -1.5 then self.modul:bild(dt, a) end
	self.abschuss:bild(dt, a)
	if self.sinne then self.sinne:bild(dt, a) end
	if self.haut and self.glut > 0.01 then self.haut.hell = math.max(self.haut.hell, self.glut) elseif self.haut and self.art == "normal" then self.haut.hell = 0 end
	self.ton:bild(dt)
	if self.licht then self.licht.Brightness = (self.kraft * (self.leuchten or 0.6) + 1.6 * self.glut * self.d.wucht + (if a >= 0 then 3 * self.d.wucht * math.exp(-a * 10) else 0)) * (if self.wenig then 0.5 else 1) end
	-- Fertig: Schweife sind ausgeblendet, also alle Effektteile wegwerfen
	if (self.gelandet or not lebt) and self.kraft <= 0 and self.ton:still() and (not self.platzAb or u - self.platzAb > 0.9) then
		self:effekteWeg()
		if not lebt then self:weg() end
	end
	if self.platzen_ then self.platzen_(dt) end
end

-- ---------- Ende ----------
function R:landen()
	if self.gelandet then return end
	self.gelandet = true
	self:stoss(-0.05)
	self:welle(0.05)
	self:tonSpielen("landen", 0.5, 1)
end
-- Zerplatzt: Haut verschwindet, Tropfen und ein feiner Ring bleiben kurz
function R:platzen()
	if self.platzAb or self.tot then return end
	self:landen()
	self.platzAb = self.u
	self.gelandet = true
	local farbe = self.d.farbe or self.blase.Color
	if self.nabe and self.lod <= 3 then
		local ort = teil(self.ordner, { CFrame = CFrame.new(self.pos) })
		local ring = Z.bild(ort, "rand", { LightEmission = 0.6, Color = Z.farbe(farbe) })
		local e = Z.funken(ort, "glanz", { Color = Z.farbe(WEISS, farbe), Speed = NumberRange.new(self.D, self.D * 2.4), SpreadAngle = Vector2.new(180, 180), Drag = 3, Acceleration = Vector3.new(0, -14, 0), Lifetime = NumberRange.new(0.3, 0.7), Size = Z.zahlen({ 0, 0.4 }, { 1, 0 }) })
		e:Emit(math.ceil(26 * self.viel))
		local D, ab = self.D, self.u
		self.platzen_ = function()
			local x = stufe(self.u - ab, 0, 0.3)
			Z.zeig(ring, Vector3.zero, D * (1.05 + 0.5 * raus(x)), 0.8 * (1 - x), workspace.CurrentCamera.CFrame.UpVector)
		end
		self:tonSpielen("platzen", 0.6, 1)
	end
	if self.blase.Parent then self.blase:Destroy() end
end
function R:effekteWeg()
	if not self.nabe then return end
	self.ton:weg()
	if self.modul.weg then self.modul:weg() end
	if self.sinne then self.sinne:weg() self.sinne = nil end
	self.nabe, self.platzen_, self.l, self.licht = nil, nil, nil, nil
	self.ordner:Destroy()
end
function R:weg() -- sofort alles entfernen
	if self.tot then return end
	self.tot = true
	self.folge:Disconnect()
	self:effekteWeg()
	local d = self.dehn
	d.k, d.q, d.w = 1, 1, 0
end

-- ---------- Der Flug selbst ----------
-- Gleiche Bahn, Dauer und Weite wie immer. Nur die erste halbe Sekunde holt das Bild weich auf, damit die Blase ihr Tempo mitnimmt statt zu springen.
function R.flug(o)
	local bahn, ziel = F.bahn(o.start, o.weite, o.drift, o.dauer, o.groesse)
	local r = o.regler
	if r and r.tot then r = nil end
	local p0 = o.blase.Position
	local v0 = if r then r.vorne * o.groesse * 7 else Vector3.zero -- der Abschuss: sofort Tempo, danach weich auf die volle Fluggeschwindigkeit
	local g0 = o.blase.Size.X
	local T0 = math.min(F.UEBERGANG, o.dauer * 0.2)
	local p1, v1 = bahn(T0), (bahn(T0 + 0.01) - bahn(T0 - 0.01)) / 0.02
	if r then
		r.imFlug, r.flugAb = true, r.u
	end
	local anfang = R.zeit()
	while o.blase.Parent do
		local s = R.zeit() - anfang
		local pos, t = bahn(s)
		local bild = pos
		if s < T0 then
			local x = s / T0
			local x2, x3 = x * x, x * x * x
			bild = p0 * (2 * x3 - 3 * x2 + 1) + v0 * T0 * (x3 - 2 * x2 + x) + p1 * (3 * x2 - 2 * x3) + v1 * T0 * (x3 - x2)
		end
		if r then
			r.rest = t
			bild += r:versatz()
		end
		o.blase.Size = Vector3.one * (g0 + (o.groesse - g0) * weich(stufe(s, 0.05, 0.6))) -- waechst weich auf Fluggroesse
		o.blase.CFrame = CFrame.new(bild)
		if o.innen and o.innen.Parent then
			o.innen.Size, o.innen.CFrame = o.blase.Size * 0.97, o.blase.CFrame
		end
		if o.jeBild then o.jeBild(t, pos, bild) end
		if t >= 1 then break end
		RunService.RenderStepped:Wait()
	end
	return ziel
end

return R
