-- Bubble Safari: PetRevealController (ModuleScript). Die ganze Tierenthuellung ab der Landung der Blase, eine einzige Zeitleiste (tau, s seit der Landung) fuer Tier, Blase, Licht, Kamera, Ton und Anzeige.
-- Zustaende (R.zustand): FLIGHT_END, SUSPENSE, SILHOUETTE, BREAKOUT, EMERGENCE, LANDING, PERSONALITY, PRESENTATION, IDLE, FINISHED.
-- Reine Darstellung beim eigenen Spieler: Art, Seltenheit, Groesse und Belohnung stehen schon fest und liegen auf dem Server (res). Ueberspringen oder ein Fehler aendern daran nichts.
--   local vor = R.vorbereiten{ res, ziel }          -- waehrend des Flugs: Tier bauen, Netze laden, Deko suchen
--   vor:flugBild(cam)                               -- jedes Flugbild: merkt sich das Tempo der Kamera
--   R.start{ vor, blase, innen, regler, D, cam, anzeigen, zurueck, krone, person }  -- laeuft, bis alles wieder im Spiel ist
local RunService, UIS = game:GetService("RunService"), game:GetService("UserInputService")
local Lighting, ContentProvider = game:GetService("Lighting"), game:GetService("ContentProvider")
local RS = script.Parent
local function hol(n) return require(RS:WaitForChild(n)) end
local D, TM, Z, Buehne, FlugRegler = hol("Daten"), hol("TierModelle"), hol("FlugTeile"), hol("Buehne"), hol("FlugRegler")
local K, Figur, Person, Licht, Masse = hol("PetRevealConfig"), hol("PetAnimationController"), hol("PetPersonalityController"), hol("PetRarityEffects"), hol("PetSizeEffects")
local Kamera, Ton, UI, Putz = hol("PetRevealCamera"), hol("PetRevealSound"), hol("PetRevealUI"), hol("PetRevealCleanup")
local H = Z.H
local stufe, weich, raus = H.stufe, H.weich, H.raus
local fenster = Buehne.fenster
local V, sin, cos, pi, max, min, exp, noise = Vector3.new, math.sin, math.cos, math.pi, math.max, math.min, math.exp, math.noise
local OBEN = Vector3.yAxis
local R = { zustand = "FINISHED", laeuft = false }

-- Wie viel darf gezeichnet werden: Handy und niedrige Grafikstufe bekommen weniger Teilchen
local function guete()
	local v = if UIS.PreferredInput == Enum.PreferredInput.Touch then 0.6 else 1
	pcall(function()
		local q = UserSettings():GetService("UserGameSettings").SavedQualityLevel.Value
		if q >= 1 and q <= 3 then v *= 0.6 elseif q >= 4 and q <= 5 then v *= 0.8 end
	end)
	return v
end

local Vor = {}
Vor.__index = Vor
function R.vorbereiten(o)
	local s = setmetatable({ res = o.res, putz = Putz.neu(), tempo = Vector3.zero }, Vor)
	local modell = TM.bauen(o.res.art, o.res.groesse, o.res.material, o.res.tierId)
	s.putz:add(modell)
	s.modell = modell
	s.boden = V(math.clamp(o.ziel.X, -30, 30), 0, o.ziel.Z)
	s.ziel = V(o.ziel.X, 0, o.ziel.Z)
	s.putz:suchen(s.ziel, -Vector3.zAxis, 95)
	task.spawn(function() pcall(function() ContentProvider:PreloadAsync({ modell }) end) end)
	s.szene = if o.szene ~= nil then o.szene else K.szene(o.res) -- schon jetzt ausgelost, damit alles im Flug laedt
	local szene = Ton.SZENEN[s.szene or ""]
	if szene then task.spawn(function() pcall(function()
			local s = Instance.new("Sound") -- Toene laden nur ueber ein Sound-Objekt vor, nicht ueber die blosse Nummer
			s.SoundId = szene.id
			ContentProvider:PreloadAsync({ s })
			s:Destroy()
		end)
		pcall(function() -- Bilder der Szene
			local ids = {}
			for _, id in require(RS:FindFirstChild(K.SZENE[s.szene].modul)).BILD or {} do table.insert(ids, id) end
			ContentProvider:PreloadAsync(ids)
		end) end) end
	return s
end
function Vor:flugBild(cam) -- Tempo der Flugkamera: die Enthuellung zieht damit weiter
	local jetzt = FlugRegler.zeit()
	if self.p and jetzt > self.uhr then
		self.tempo = self.tempo:Lerp((cam.CFrame.Position - self.p) / (jetzt - self.uhr), 0.5)
	end
	self.p, self.uhr = cam.CFrame.Position, jetzt
end
function Vor:weg() self.putz:weg() end

function R.start(o)
	local vor, res, cam, regler = o.vor, o.vor.res, o.cam, o.regler
	local putz = vor.putz
	R.laeuft, R.abbruch = true, false
	local platz = D.Tiere[res.art].platz
	local rang = res.stufe or (platz and D.Platz[platz].stufe) or math.min(D.Seltenheit[res.selten].rang, 6) -- Aufwand 1-6 nach dem Platz in der Welt, die Seltenheit gibt nur Name und Farbe
	local echt = rang -- wirkliche Seltenheit; mit eigenem Anfang laeuft der Rest wie bei Selten (kein zweites Portal, keine zweite Spannung)
	local st = table.clone(K.ABLAUF[rang])
	st.farbe, st.zweit = K.STUFEN[res.selten].farbe, K.STUFEN[res.selten].zweit
	local fig = Figur.neu(vor.modell, res.art)
	putz:add(fig.halter)
	local faktor, variation = K.groesse(res)
	local koerper = o.koerper or K.koerper(res.groesse or 1, variation)
	local kp = K.KOERPER[koerper]
	local mut = D.Materialien[res.material or 1]
	local mutiert = mut.id ~= ""
	local kurz = o.schnell and not res.neu and rang <= 2 and not mutiert
	local bekannt = not res.neu and rang <= 2 and not mutiert
	local lauf = kp.schwer > 0.8 and not K.SCHWEBT[res.art] -- Riesen treten heraus, statt zu huepfen
	local ordner = Instance.new("Folder")
	ordner.Name, ordner.Parent = "Enthuellung", workspace
	putz:add(ordner)
	fig.m.Parent, fig.halter.Parent = ordner, ordner

	local c = { res = res, st = st, kp = kp, rang = rang, koerper = koerper, klein = koerper == "klein" and not kurz, faktor = faktor, ordner = ordner, fig = fig, boden = vor.ziel, D0 = o.D, D = o.D, viel = guete(), wenig = Buehne.wenigBlitz(), ruhig = Buehne.kameraRuhig(), hub = 0 }
	c.aus = (st.aus + kp.plus * (0.6 + 0.4 * st.wucht)) * (if kurz then K.KURZ else 1) + (if c.klein then 0.3 else 0)
	c.luft = st.luft * (if lauf then (if koerper == "gewaltig" then 2.3 else 1.75) else 1 / kp.tempo ^ 0.35)
	c.land = c.aus + c.luft
	c.platzt = if rang == 6 then 2.45 else c.aus
	c.hoehe, c.breit, c.lang = fig.H * fig.voll, fig.W * fig.voll, fig.L * fig.voll
	c.riese = math.clamp(c.hoehe * 1.25, 13, 24)
	c.vor = -Vector3.zAxis -- die Kamera kommt vom Startplatz: das Tier schaut ihr entgegen
	c.quer = Vector3.xAxis
	c.mitte = c.boden + OBEN * c.D0 / 2
	local schwebt = K.SCHWEBT[res.art]
	local hub = if schwebt then min(5, c.hoehe * schwebt) else 0
	local weit = c.D0 * kp.blase * 0.36 + c.lang * (if lauf then 0.42 else 0.3)
	local p1 = V(math.clamp(c.boden.X, -30, 30), 0, c.boden.Z) + c.vor * weit

	-- Anzeigen am Rand ausblenden; Testfenster (nur Studio) bleiben bedienbar
	local tests = {}
	for _, g in game:GetService("Players").LocalPlayer.PlayerGui:GetChildren() do if (g.Name == "RevealTest" or g.Name == "FlugTest") and g.Enabled then g.Enabled = false table.insert(tests, g) end end
	local hud = Buehne.anzeigen()
	hud(false)
	putz:add(function() hud(true) end)
	local ich = game:GetService("Players").LocalPlayer -- so lange wartet "STUFE ERHÖHT!" (Client.client.lua)
	ich:SetAttribute("SzeneLaeuft", true)
	putz:add(function() ich:SetAttribute("SzeneLaeuft", nil) end)
	for _, g in tests do g.Enabled = true end

	local person = Person.neu(res.art, o.person)
	-- Eigener Anfang (K.SZENEN): o.szene = Name, false = keiner, nil = nach Seltenheit oder Art
	local szName = if o.szene ~= nil then o.szene else vor.szene
	local szArt, szene = szName and K.SZENE[szName], nil
	if szArt then
		local gut, x = pcall(function()
			local asp = cam.ViewportSize
			return require(RS:FindFirstChild(szArt.modul)).new({ parent = ordner, stage = CFrame.lookAlong(c.boden, -c.vor), petHeight = c.hoehe, petWidth = c.breit, petLength = c.lang, bubbleCenter = c.mitte, bubbleSize = c.D0,
				color = st.farbe, color2 = st.zweit, eyeColor = st.zweit, hub = hub, quality = c.viel, calm = c.ruhig, wenig = c.wenig, aspect = asp.X / max(1, asp.Y), short = o.schnell and not res.neu or false, eigen = true,
				schwer = kp.schwer, beinlang = if #fig.beine > 0 and not schwebt then fig.beinlang * fig.voll else nil })
		end)
		if gut then szene = x putz:add(function() x:destroy() end) else warn("Szene", szName, x) end -- ohne Szene laeuft die normale Enthuellung
	end
	if szene then
		rang = min(rang, 3)
		c.aus = szene.Handover
		if szene.landet then lauf, weit, c.luft, p1 = false, 0, 0.02, V(math.clamp(c.boden.X, -30, 30), 0, c.boden.Z) end -- das Tier setzt am Ende der Szene selbst auf
		c.platzt, c.land = c.aus, c.aus + c.luft
	end
	local fx = Licht.neu(if szene then setmetatable({ rang = rang }, { __index = c }) else c)
	if szene then for _, b in fx.perlen do b.kreist = false end end
	c.fx = fx
	local ton = Ton.neu(c)
	c.ton = ton
	putz:add(function() ton:weg() end)
	local masse = Masse.neu(c)
	if szene then masse.beulen, masse.letzte = {}, nil end
	local kam = Kamera.neu(c, cam, vor.tempo)
	c.kam = kam
	local ui = UI.neu(c, res)
	putz:add(function() ui:weg() end)
	local farbe = Instance.new("ColorCorrectionEffect")
	farbe.Name, farbe.Parent = "EnthuellungsFarbe", Lighting
	putz:add(farbe)
	fig:dunkel()
	fig:sichtbar(0)
	local krone = o.krone and o.krone()
	if krone then putz:add(krone) c.krone = true end

	-- Klick, Tippen, Leertaste: erst vorspulen, in der Praesentation beenden
	local tau, tk, ende = 0, -9, nil
	local karteAb = c.land + st.karte + (if lauf then 0.25 else 0) + (if szene and szene.landet then 0.9 else 0)
	putz:add(UIS.InputBegan:Connect(function(i, belegt)
		if belegt then return end
		local t, k = i.UserInputType, i.KeyCode
		if t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch or k == Enum.KeyCode.Space or k == Enum.KeyCode.E or k == Enum.KeyCode.Return or k == Enum.KeyCode.ButtonA then
			if tk > 0.9 then ende = ende or tau
			elseif tau > 0.35 then
				c.vorspulen, ton.schnell, ui.schnell = true, true, true
				for _, n in { "spann3", "spann4", "spann5", "dehnen", "portal", "augen", "herz", "presence", "inhale", "laden", "chor", "tor", "strahl" } do ton:ausblenden(n) end
			end
		end
	end))

	local geschehen = {}
	local function mal(name, t, fn)
		if geschehen[name] or tau < t then return end
		geschehen[name] = true
		fn()
	end
	local form -- was die Blase gerade verformt: { Achse, Staerke, Wabern }
	if regler and not regler.tot then
		regler.form = function(d)
			if not form then return end
			d.f, d.k, d.q = form[1], 1 + form[2], 1 / math.sqrt(max(0.4, 1 + form[2]))
			d.w += form[3] * sin(tau * 21)
		end
	end
	putz:add(function() if regler then regler.form = nil end end)
	putz:add(function() if o.blase.Parent then o.blase:Destroy() end end)
	local function innenGroesse(dd) -- Anteil der wirklichen Groesse, bei dem das Tier in die Blase passt
		return min(if rang == 5 then 1.7 else 1, 0.6 * dd / max(c.hoehe, c.breit * 0.95, c.lang * 0.8) * (if rang == 5 then 1.18 else 1))
	end
	local pulse = if szene then {} else ({ {}, {}, { 0.36, 0.58, 0.8 }, { 0.3, 0.5, 0.66, 0.8 }, { 0.1, 0.26, 0.4, 0.52, 0.62, 0.7, 0.77, 0.83 }, {} })[rang]
	local spann = if szene then nil else ({ nil, nil, { "spann3", 1.2 }, { "spann4", 1.8 }, { "spann5", 2.6 }, nil } :: any)[rang]
	local schritte = if koerper == "gewaltig" then 3 else 2
	local letzt, warTempo = FlugRegler.zeit(), 1
	local karteDauer = if kurz then 2.3 elseif bekannt then 4.2 else 6 + max(0, echt - 3) + (if mutiert then 1 else 0)
	local raeumt, suchZeit = false, { 1.2, 5 }
	local messung = { n = 0, lang = 0, sprung = 0 }
	R.messung, R.c = messung, c
	local ok, fehler = pcall(function()
		cam.CameraType = Enum.CameraType.Scriptable
		while true do
			RunService.RenderStepped:Wait()
			if R.abbruch then break end
			local jetzt = FlugRegler.zeit()
			local dtRoh = math.clamp(jetzt - letzt, 0, 0.1)
			letzt = jetzt
			-- Zeitlupe im Sprung (ab Selten), Vorspulen beim Ueberspringen
			local lupe = if rang >= 3 and not lauf then (if rang >= 5 then 0.62 else 0.5) * fenster(tau, c.aus + 0.12 * c.luft, c.aus + 0.3 * c.luft, c.aus + 0.5 * c.luft, c.aus + 0.72 * c.luft) else 0
			local tempo = 1 - lupe
			if c.vorspulen then
				if tau < karteAb + 0.2 then tempo = 6 else c.vorspulen, ton.schnell = false, false end
			end
			if tempo ~= warTempo then
				warTempo = tempo
				for _, e in ordner:GetDescendants() do if e:IsA("ParticleEmitter") then e.TimeScale = math.clamp(tempo, 0, 1) end end
			end
			local dt = dtRoh * tempo
			tau += dt
			tk = tau - karteAb
			local x, tl = tau / c.aus, tau - c.land
			local u = stufe(tau, c.aus, c.land)
			if szene and suchZeit[1] and tau > suchZeit[1] then -- Deko, die erst nach dem Flug nachgeladen wurde, steht sonst vor der Kamera
				table.remove(suchZeit, 1)
				putz.nahe, raeumt = nil, false
				putz:suchen(vor.ziel, c.vor, 95)
			end
			if not raeumt then raeumt = putz:freiraeumen(c.vor, max(c.D0 * 0.8, c.breit * (if szene then 0.85 else 0.6), c.lang * 0.6, if szene then c.hoehe * 0.6 else 0) + 2, max(26, kam:abstand(c.hoehe, c.breit, c.lang, 0.3, 0.55, 60) * (if szene then 1.9 else 1.3)), weit) end
			putz:dekoBild(dtRoh, false)

			-- Zustand
			R.zustand = if ende then "FINISHED" elseif tl >= 6 then "IDLE" elseif tl >= 3.2 then "PRESENTATION" elseif tl >= 0.5 then "PERSONALITY" elseif tl >= 0 then "LANDING" elseif u > 0 then "EMERGENCE" elseif tau > c.aus - 0.35 then "BREAKOUT" elseif x > 0.4 then "SILHOUETTE" elseif tau > 0.3 then "SUSPENSE" else "FLIGHT_END"

			local bild -- Werte der eigenen Szene fuer dieses Bild
			if szene and tau < szene.Duration then
				bild = szene:step(tau)
				for i, z in szene.Cues do mal("szene" .. i, z[1], function() ton:szenenton(szName, z[2], z[3] or szArt.laut[z[2]] or 0.7, z[2] == "break" or z[5], z[4]) end) end
			elseif szene then mal("szeneweg", 0, function() szene:destroy() end)
			end
			c.szeneBild = if tau < c.aus then bild else nil
			if szene then kam:schnitt(bild and bild.versatz or Vector3.zero, bild) end

			-- ---------- Blase ----------
			local dir, druck, wabern = masse:druck(tau)
			local dd = c.D0
			if szene then wabern *= 1 - stufe(tau, 0.3, 0.6) end
			if kp.blase > 1 and rang < 6 and not szene then -- waechst in Stoessen, weil das Tier darin waechst
				local n = if kp.blase > 1.4 then 3 else 1
				local g = 0
				for i = 1, n do
					local a = tau - c.aus * (0.18 + 0.62 * i / n)
					g += if a > 0 then (1 - exp(-a * 9) * cos(a * 17)) / n else 0
				end
				dd *= 1 + (kp.blase - 1) * g
			end
			for i, z in pulse do
				mal("puls" .. i, c.aus * z, function()
					fx.puls = 1
					if rang == 5 then
						ton:spiel("herz", 0.45 + 0.05 * i, 1)
						fx:ring(if i % 2 == 0 then "umlauf" else "welle", st.farbe, dd * 0.9, dd * (1.5 + 0.12 * i), 0.7 - 0.03 * i, 0.6, c.mitte, if i % 2 == 0 then nil else "vorn", 0.6)
					else
						ton:spiel("puls", 0.3 + 0.08 * i, 0.9 + 0.12 * i)
						fx:ring("rand", st.farbe, dd * 0.9, dd * (1.5 + 0.2 * i), 0.55, 0.5 + 0.12 * i, c.mitte, "vorn")
					end
				end)
			end
			dd *= (1 + 0.035 * fx.puls) * (1 - (masse.zusammen or 0))
			c.D = dd
			local lande = 0.24 * exp(-tau * 7) * cos(tau * 21) -- federt nach dem Aufsetzen
			local zitter = 0
			if rang == 6 then
				zitter = 0.05 * fenster(tau, 2.15, 2.35, 2.45, 2.46)
				if tau > 0.8 then wabern *= max(0, 1 - (tau - 0.8) * 5) end -- alles bleibt stehen
				dd *= 1 + 0.12 * fenster(tau, 2.2, 2.42, 2.45, 2.46)
			end
			if math.abs(druck) > math.abs(lande) then form = { dir, druck, wabern * 0.4 + zitter + (masse.fein or 0) } else form = { OBEN, -lande, wabern * 0.4 + zitter } end
			if szene and tau < c.aus and bild and bild.stauch then form = { OBEN, bild.stauch, bild.zittern } end -- die Szene drueckt die Blase zusammen
			local hoch = if form[1] == OBEN then 1 + form[2] else 1
			c.mitte = c.boden + OBEN * (dd * hoch / 2) + dir * max(0, druck) * dd * 0.3
			if szene and tau < c.aus then -- der Riss saugt die Blase ein, sie verschwindet mit einem kleinen Plopp
				if bild.blase then
					c.mitte = bild.blase
					dd *= bild.blasenGr
				else
					c.mitte = c.mitte:Lerp(bild.mouth, bild.suck)
					dd *= 1 - 0.95 * bild.suck
				end
				if bild.blaseWeg or (bild.suck or 0) >= 0.97 then mal("sog", 0, function() if regler and not regler.tot then regler:platzen() if bild.still and regler.ordner then for _, e in regler.ordner:GetDescendants() do if e:IsA("ParticleEmitter") then e:Clear() end end end elseif o.blase.Parent then o.blase:Destroy() end ton:spiel("pop", 0.3, 1.5) end) end
			end
			if o.blase.Parent then
				o.blase.Size, o.blase.CFrame = Vector3.one * dd, CFrame.new(c.mitte)
				o.innen.Size, o.innen.CFrame = o.blase.Size * 0.97, o.blase.CFrame
				o.blase:SetAttribute("Sicht", 1 - (if szene then 0 elseif rang == 6 then 0.6 * stufe(tau, 0.8, 1.2) else 0.42 * weich(stufe(x, 0.12, 0.5))))
			end

			-- ---------- Toene und einmalige Ereignisse ----------
			for i, b in masse.beulen do mal("beule" .. i, b.t, function() ton:spiel("beule", 0.4 + 0.25 * kp.schwer, (1.25 - 0.5 * kp.schwer) * (0.94 + 0.05 * i)) kam:stoss(0.12 * kp.beule) end) end
			if masse.letzte then mal("dehnen", masse.letzte.t, function() ton:spiel("dehnen", 0.5, math.clamp(0.75 / max(0.25, c.aus - st.still - masse.letzte.t), 0.8, 2) * (1.1 - 0.25 * kp.schwer)) end) end
			if spann then mal("spann", c.aus - st.still - spann[2] / (if kurz then 2 else 1), function() ton:spiel(spann[1], 0.6, 1) end) end
			if rang == 4 then mal("portal", c.aus * 0.74, function() ton:spiel("portal", 0.35, 1.25) end) end
			if rang == 6 then
				mal("halt", 0.85, function() ton:spiel("wusch", 0.35, 0.6) end)
				mal("augen", 1.5, function() ton:spiel("augen", 0.6, 1) end)
				mal("glas", c.platzt, function()
					ton:spiel("glas", 0.8, 0.85, true)
					ton:ausblenden("augen")
					fx:platzen(c.mitte)
					if regler and not regler.tot then regler:platzen() elseif o.blase.Parent then o.blase:Destroy() end
					kam:zuck(-40)
				end)
				mal("riese", 3.5, function() ton:spiel("augen", 0.7, 0.72) kam:stoss(0.5) end)
				for i = 1, 3 do mal("welle" .. i, 3.45 + 0.2 * i, function() fx:ring("rand", if i % 2 == 0 then st.zweit else st.farbe, c.riese * 0.8, c.riese * (1.5 + 0.3 * i), 0.7, 0.6, c.boden + OBEN * c.riese / 2, "vorn") ton:spiel("herz", 0.6, 0.85) end) end
				mal("portal", 3.95, function() ton:spiel("portal", 0.7, 1.05) end)
				mal("sog", c.aus - st.still - 0.45, function() ton:spiel("wusch", 0.6, 0.8) end)
			end
			mal("aus", c.aus, function()
				if szene then
					c.mitte, c.D = c.boden + OBEN * c.hoehe / 2, max(c.D0, c.hoehe * 0.8)
				elseif rang < 6 then
					fx:platzen(c.mitte)
					if regler and not regler.tot then regler:platzen() elseif o.blase.Parent then o.blase:Destroy() end
				end
				fx:ausbruch(if rang == 6 then c.torMitte or c.mitte else c.mitte)
				if not szene then ton:spiel(if rang >= 3 or kp.schwer > 0.5 then "popgross" else "pop", 0.55 + 0.06 * rang, 1.12 - 0.3 * kp.schwer, true) end
				ton:spiel("wusch", 0.4, 1.1 - 0.4 * kp.schwer)
				kam:zuck(50 * st.wucht)
				kam:stoss(0.5 * st.wucht)
				fig:faerben()
				if rang == 5 then ton:ausblenden("spann5") end
			end)

			-- ---------- Tier: Ort und Groesse ----------
			local P = Figur.leer()
			local ort, s
			local sIn = if szene then 1 else innenGroesse(dd)
			local dunkel = 1
			if tau < c.aus and szene then -- das Tier selbst kommt als Schatten hinter dem Riss naeher
				s = 1
				ort = bild.pose.Position - OBEN * c.hoehe * 0.5
				local an = fenster(bild.approach, 0, 0.08, 0.85, 1)
				if bild.gang == nil and not bild.gleitet and (lauf or fig.gelenkig) then fig:gehen(P, bild.approach * bild.schritte, an, 0.5) end
				local duck = bild.ducken or weich(stufe(tau, c.aus - 0.75 * szene.Handover / 4.4, c.aus - 0.2 * szene.Handover / 4.4))
				P.sq, P.knie, P.nick = -0.14 * duck, 0.18 * duck, -6 * duck
				P.kn, P.kg = 10 * duck - 4 * an, 10 * noise(tau * 0.8, 11)
				P.flug, P.schlag, P.schw = 0.3, 0.3, 0.4
				if bild.fliegt == 1 then P.flug, P.schlag = 1, 0.55 end
				P.maul = bild.maul or 0
				local G = bild.gang
				if G then -- schwerer Gang: Gewicht auf das stehende Bein, Einsinken beim Aufsetzen, der Kopf bleibt ruhig nach vorn gerichtet
					local f, gs, sw = G.g % 1, G.staerke, kp.schwer
					local sinkt = if G.g > 0.9 then f / 0.18 * math.exp(1 - f / 0.18) else 0
					fig:gehen(P, G.weg, gs, G.schritt)
					P.roll = (1.6 + 1.8 * sw) * sin(pi * G.g) * gs
					P.gier = -(2 + 1.5 * sw) * math.cos(pi * G.g) * gs
					P.knie += (0.05 + 0.07 * sw) * sinkt
					P.sq -= (0.02 + 0.025 * sw) * sinkt
					P.nick -= (1.5 + 1.5 * sw) * gs - 1.5 * sin(pi * f) * gs
					P.kn, P.kg, P.kr = -7 * gs - 3 * sinkt, -P.gier, -0.7 * P.roll
					P.flug, P.schlag, P.schw = 0.12, 0.08, 0.35
				elseif bild.gleitet then -- schwebt heraus
					P.flug, P.schlag, P.schw = 1, 0.6, 0.6
					P.roll, P.nick = 3.5 * sin(tau * 2.1), P.nick + 3 * sin(tau * 4.2 + 1)
				end
				P.glut = bild.lit * (1 - 0.45 * duck)
				if bild.schwimmt then -- paddelt und schlaengelt sich durchs Wasser
					local k = bild.schwimmt
					P.nick, P.roll, P.gier = P.nick - 5 * k, 7 * sin(tau * 1.9) * k, bild.gier + 5 * sin(tau * 2.6) * k
					P.kn, P.kg = 6 * k + 3 * sin(tau * 2.6 + 0.6), -0.35 * bild.gier
					fig:beineSetzen(P, 24 * sin(tau * 5.2) * k - 14, 26 * sin(tau * 5.2 + 1.8) * k + 16)
				elseif bild.wasser and bild.gleitet then P.roll, P.nick, P.flug, P.schlag = 0, P.nick - 3 * sin(tau * 4.2 + 1), 0.25, 0.05 end -- steht wie eingefroren
				if bild.wasser then fig:wasser(bild.wasser.x, bild.wasser.glanz) elseif bild.farbig then fig:faerben() else fig:schattenton(bild.schattenfarbe) fig:sichtbar(if bild.open then 1 else 0) end
				fig:schattenSetzen(bild.fuellung or 0.2, bild.umriss or Color3.fromRGB(190, 110, 255), if bild.open then bild.rand or 0.35 + 0.4 * bild.lit else 0) -- nur Umriss: dunkel ist es schon, eine Fuellung wuerde die Augen verdecken
				mal("augengold", 0, function() for _, a in fig.augen do a.glut.Color = bild.augen or Color3.fromRGB(255, 205, 40) end end)
				c.fuss = nil
			elseif tau < c.aus then
				local fest = if form[1] == OBEN then form[2] else 0
				local regt = if rang == 6 then 0.4 else 1
				s = sIn
				ort = c.mitte - OBEN * (c.hoehe * s * 0.5) + dir * max(0, druck) * dd * 0.42
				P.sq = -0.05 + 0.5 * fest + 0.28 * max(0, druck) * math.abs(dir.Y) + 0.02 * sin(tau * 5)
				P.nick = 14 * noise(tau * 1.3, 3) + 8 * max(0, druck) * 3
				P.gier = 24 * noise(tau * 0.9, 7) + math.deg(math.atan2(-dir:Dot(c.quer), 1)) * min(1, max(0, druck) * 4)
				P.kg, P.kn = 30 * noise(tau * 1.7, 11), 14 * noise(tau * 1.4, 17)
				P.schw, P.flug, P.schlag = 0.5, 0.15, 0.25 * max(0, sin(tau * 3))
				P.knie = 0.12
				fig:beineSetzen(P, -22 + 30 * max(0, druck) * 3, 26 - 20 * max(0, druck) * 3)
				-- ausholen: duckt sich in der Stille vor dem Platzen
				local ausholen = weich(stufe(tau, c.aus - st.still - 0.16, c.aus - 0.02))
				P.sq -= 0.16 * ausholen
				P.knie += 0.2 * ausholen
				P.nick -= 8 * ausholen
				local si
				if rang == 6 then -- Scherben werden zur riesigen Gestalt, dann tritt sie ins Portal zurueck
					local gr = c.riese / c.hoehe
					local rein = weich(stufe(tau, 4.05, c.aus - st.still))
					s = gr + (sIn - gr) * rein
					local tor = (c.torMitte or c.mitte) - OBEN * (c.hoehe * s * 0.5)
					ort = c.boden:Lerp(tor, rein) - c.vor * 1.5 * rein
					P.nick, P.gier, P.knie, P.b = 2 * noise(tau, 3), 6 * noise(tau * 0.6, 7), 0, {}
					P.kg, P.kn = 18 * sin((tau - 3.4) * 2.2), -6 + 10 * stufe(tau, 3.5, 3.8)
					P.sq = 0.02 * sin(tau * 2.4)
					P.flug, P.schlag = stufe(tau, 3.4, 3.9), 0.4
					P.maul = 0.7 * fenster(tau, 3.6, 3.75, 3.9, 4.1)
					P.glut = weich(stufe(tau, 3.5, 3.66))
					si = weich(stufe(tau, 3.05, 3.5))
				else
					si = if rang <= 2 then 0.92 * weich(stufe(x, 0.1, 0.42))
						elseif rang <= 4 then 0.95 * min(1, 0.32 * stufe(x, 0.1, 0.36) + 0.3 * stufe(x, 0.56, 0.62) + 0.38 * stufe(x, 0.78, 0.84) + 0.25 * fx.puls)
						else 0.95 * weich(stufe(x, 0.38, 0.75))
					if rang >= 3 then P.glut = fenster(x, 0.6, 0.72, 2, 3) * (0.6 + 0.4 * regt) end
					if rang == 5 then P.glut = max(P.glut * 0.3, fenster(tau, c.aus - 0.55, c.aus - 0.48, c.aus - 0.3, c.aus - 0.15)) end
				end
				fig:sichtbar(si)
				if rang == 6 then fig:schattenSetzen(if si > 0.9 then 1 else 0, st.farbe:Lerp(st.zweit, 0.5 + 0.5 * sin(tau * 5)), 0.85 * stufe(si, 0.9, 1)) end -- leuchtender Umriss vor dunklem Grund
				c.fuss = nil
			else
				-- heraus: schon beim Platzen in Bewegung, waechst im Sprung auf volle Groesse
				local start = if rang == 6 then (c.torMitte or c.mitte) else c.mitte
				local t = tau - c.aus
				s = sIn + (1 - sIn) * (raus(stufe(u, 0, 0.8)) * (1 - kp.schwer) + weich(stufe(u, 0, 0.95)) * kp.schwer) -- schwere Tiere wachsen langsamer heraus
				if tl < 0.3 and not lauf then s *= 1 + 0.06 * sin(pi * stufe(u, 0.35, 1)) end
				local p0 = start - OBEN * (c.hoehe * sIn * 0.5) + (if rang == 6 or szene then Vector3.zero else c.vor * dd * 0.15)
				if lauf then
					local g = u * schritte
					local n = math.floor(g)
					local weg = min(1, (n + weich(g - n)) / schritte)
					ort = p0:Lerp(p1, weg)
					ort = V(ort.X, p0.Y * (1 - weich(stufe(u, 0, 0.8 / schritte))), ort.Z)
					fig:gehen(P, weit / c.hoehe * weg + 0.1, 1 - stufe(tl, 0, 0.5), 0.5)
					local an = 1 - stufe(tl, 0, 0.4)
					P.roll = 2.6 * sin(g * pi) * (if n % 2 == 0 then 1 else -1) * an
					P.nick = -3 * sin((g % 1) * pi) * an
					P.kn, P.sq = 4 * sin(g * pi * 2) * an, -0.05 * exp(-((g % 1) * 7)) * (if n > 0 then an else 0)
					for i = 1, schritte - 1 do mal("schritt" .. i, c.aus + c.luft * i / schritte, function() masse:schritt(ort + c.vor * c.lang * 0.25, max(c.breit, 9)) end) end
				else
					local bogen = max(1.6, min(c.hoehe, 14) * 0.4) * kp.sprung * (1 + 0.06 * rang)
					c.spitze = p0.Y * 0.3 + bogen
					local y = p0.Y * (1 - u) + hub * weich(u) + 4 * bogen * u * (1 - u)
					ort = V(p0.X + (p1.X - p0.X) * u, y, p0.Z + (p1.Z - p0.Z) * u)
					local flieg = 1 - stufe(tl, 0, 0.12)
					P.sq = 0.24 * fenster(t, -0.05, 0.07, 0.12, 0.34) * (1 - 0.4 * kp.schwer) + 0.08 * fenster(u, 0.7, 0.9, 1, 1.01)
					P.nick = (16 * (1 - u) - 13 * u) * flieg * (1 - 0.5 * kp.schwer)
					P.kn = (12 * u - 3) * flieg
					P.knie = 0
					fig:beineSetzen(P, (-48 * fenster(u, 0.05, 0.3, 0.45, 0.75) + 26 * fenster(u, 0.62, 0.85, 1, 1.01)) * flieg, (40 * fenster(u, 0.12, 0.38, 0.5, 0.8) - 24 * fenster(u, -0.1, 0, 0.08, 0.3)) * flieg)
					P.ohr = 0.3
					P.flug, P.schlag = fenster(u, 0.02, 0.25, 1, 1.6), 0.9 * flieg
					if rang == 2 and kp.schwer < 0.5 and not kurz then P.gier = 360 * weich(stufe(u, 0.08, 0.9)) end -- verspielte Drehung
					if rang == 6 then P.roll = 5 * sin(u * pi * 2) * flieg end
				end
				if tl >= 0 then
					c.fuss = p1
					local az = cam.CFrame.Position - (fig.kopf or ort)
					local zur = math.deg(math.atan2(-az:Dot(c.quer), az:Dot(c.vor)))
					local y0 = P.y
					person:haltung(P, tl, math.clamp(zur, -38, 38), kp, fig.gelenkig)
					P.y = y0 + (P.y - y0) * (1 - 0.72 * kp.schwer)
					if schwebt then
						local an = stufe(tl, 0, 0.6)
						ort = p1 + OBEN * (hub + min(1.2, c.hoehe * 0.06) * sin(tl * 2.1) * an)
						P.schlag, P.flug = max(P.schlag, 0.62), 1
						P.sq *= 0.4
					end
				else c.fuss = V(ort.X, 0, ort.Z) end
				c.hub = if schwebt then hub * u else 0
				c.luftY = max(0, ort.Y - c.hub)
				dunkel = 1 - weich(stufe(t, 0.02, if rang >= 4 then 0.4 elseif rang == 3 then 0.3 else 0.2))
				fig:schattenSetzen(dunkel * 0.97, st.farbe:Lerp(Color3.new(1, 1, 1), 0.5), if rang >= 2 then fenster(t, 0, 0.05, 0.25, 0.3 + 0.2 * rang) * 0.8 else 0)
				if szene and szene.landet then dunkel = 0 fig:schattenSetzen(0) end
				if rang >= 3 then P.glut = max(P.glut, dunkel) end
			end
			mal("leben", c.land, function() fig:leben() end)
			mal("landen", c.land, function()
				masse:landen(p1, max(c.breit, c.lang * 0.6, 4))
				fx:landung(p1 + OBEN * hub, max(c.breit, min(c.lang, c.hoehe) * 0.7, 4))
			end)
			local ruf = c.land + (if person.name == "wild" then 1.72 elseif person.name == "verschlafen" then 1.4 else 0.95)
			if szene and szene.landet then ruf = c.land + 0.22 end -- bruellt sofort nach dem Einschlag
			mal("ruf", ruf, function() ton:laut(res.art, c.hoehe, echt) end)
			if (szene and szene.landet) or person.name ~= "wild" and person.name ~= "verschlafen" then P.maul += 0.7 * fenster(tau, ruf - 0.05, ruf + 0.06, ruf + 0.25, ruf + 0.45) end
			if not fig.gelenkig then Person.starr(P) end
			-- Abgang: das Tier wird wieder von einer Blase aufgenommen
			local weg = 0
			if ende then
				local e = tau - ende
				weg = stufe(e, 0, 0.25)
				if not c.huelle then
					c.huelle = Z.bild(fx.n, "mini1", { ZOffset = 2, LightEmission = 0.35, Brightness = 1.2 })
					ton:spiel("pop", 0.4, 0.8)
				end
				local auf = 1 - exp(-e * 10) * cos(e * 16)
				ort += OBEN * (c.hoehe * 1.6 * max(0, e - 0.22) ^ 2 * 3)
				P.sq += 0.07 * sin(pi * stufe(e, 0, 0.3))
				P.lid = max(P.lid, 0.9 * stufe(e, 0.1, 0.25))
				Z.zeig(c.huelle, ort + OBEN * c.hoehe * 0.5 - c.boden, max(c.hoehe, c.breit, c.lang * 0.85) * 1.3 * auf, min(1, e * 6), cam.CFrame.UpVector)
			end
			fig:bild(CFrame.lookAlong(ort, c.vor), s, P, dt)

			if krone then -- goldene Krone nach einem MAX-Wurf, schwebt ueber dem Kopf
				local a = tk - 0.5
				krone.Parent = if a > 0 and not ende then ordner else nil
				if krone.Parent then
					krone:ScaleTo(max(0.02, (1 - exp(-a * 7) * cos(a * 13)) * math.clamp(c.hoehe / 9, 0.5, 2.2)))
					krone:PivotTo(CFrame.new(fig.scheitel.Position + OBEN * (c.hoehe * 0.12 + 0.15 * sin(a * 3))) * CFrame.Angles(0, a * 1.2, 0))
				end
			end
			-- ---------- Licht, Kamera, Ton, Anzeige ----------
			mal("karte", karteAb, function() ton:spiel("lohn" .. echt, 0.5 + 0.06 * echt, 1, true) ton:spiel("karte", 0.35, 1) end)
			mal("name", karteAb + 0.36, function() ton:spiel("karte", 0.3, 1.2) end)
			if ui.stempel then mal("stempel", karteAb + ui.stempel, function() ton:spiel("stempel", 0.5 + 0.2 * kp.schwer, 1.15 - 0.35 * kp.schwer, true) kam:stoss(0.35 * kp.wucht) end) end
			if ui.mutation then
				local ab = karteAb + ui.mutation
				mal("mutation", ab, function() -- Mutation: Stempel, Funkenstoss, Ringe in ihrer Farbe; ab Lava mit eigenem Bild und Farbschein
					local gross = res.material >= 5
					ton:spiel("stempel", 0.6, 1.3, true)
					ton:spiel("lohn" .. math.clamp(res.material - 1, 1, 6), 0.55, 1.12, true)
					kam:stoss(if gross then 0.5 else 0.25)
					for _, e in fig.extra do if e:IsA("ParticleEmitter") and e.Name:sub(1, 3) == "Mut" then e:Emit(math.ceil((if mut.id == "Lava" then 12 else 4) * c.viel)) end end
					local wo, g = p1 + OBEN * (c.hub + c.hoehe * 0.5), max(c.hoehe, c.breit)
					local bild = ({ Lava = "glutring", Galaxie = "arme", Regenbogen = "regenring" })[mut.id] or "welle"
					for i = 1, if gross then 3 else 1 do task.delay(0.13 * (i - 1), function() if fx.n.Parent then fx:ring(bild, if mut.id == "Regenbogen" then Color3.new(1, 1, 1) else mut.farbe, g * 0.5, g * (1.5 + 0.45 * i), 0.8, 0.9, wo, "vorn") end end) end
				end)
				local schein = if res.material >= 5 and tau > ab then exp(-(tau - ab) * 3.5) * (if c.wenig then 0.12 else 0.4) else 0
				farbe.TintColor = Color3.new(1, 1, 1):Lerp(mut.farbe, schein)
			end
			if not szene or tau >= c.aus then fx:bild(dt, tau) end -- vorher gehoert die Buehne der Szene
			masse:bild(dt, tau)
			local vorher = cam.CFrame
			kam:bild(dtRoh * (if c.vorspulen then 2.5 else 1), tau)
			if bild then szene:bild(cam.CFrame, cam.FieldOfView, cam.ViewportSize.X / max(1, cam.ViewportSize.Y)) end
			local an = weich(stufe(x, 0.1, 0.75)) * (1 - weich(stufe(tau, c.aus - 0.02, c.aus + 0.2)))
			if rang == 6 then an = weich(stufe(tau, 0.85, 1.5)) * (1 - weich(stufe(tau, c.aus, c.aus + 0.35))) end
			if szene then an = 0 end
			local blitzlicht = if tau > c.aus then exp(-(tau - c.aus) * 8) * 0.05 * st.wucht * (if c.wenig then 0.2 else 1) else 0
			farbe.Brightness = -st.dunkel * an + blitzlicht
			farbe.Saturation = (if rang == 6 then -0.6 elseif rang >= 4 then -0.12 else 0) * an + (if rang >= 3 and tau > c.aus then 0.1 * exp(-(tau - c.aus) * 0.8) else 0)
			farbe.Contrast = 0.12 * an * (if rang >= 4 then 1 else 0)
			if bild then
				farbe.Brightness += -0.3 * bild.dark + 0.45 * (if c.wenig then min(0.12, bild.flash) else bild.flash)
				farbe.Saturation -= (if bild.stich then 0 else 0.45) * bild.dark
				farbe.Contrast += 0.2 * bild.dark
				if bild.grau then farbe.Saturation, farbe.Brightness, farbe.Contrast = max(-1, farbe.Saturation - 1.2 * bild.grau), farbe.Brightness - 0.02 * bild.grau, farbe.Contrast + 0.02 * bild.grau end -- die Zeit steht
				farbe.TintColor = (if res.material >= 5 then farbe.TintColor else Color3.new(1, 1, 1)):Lerp(bild.stich or Color3.fromRGB(196, 150, 255), if bild.stich then math.min(1, 3 * bild.dark) else 0.75 * bild.dark)
			end
			local still = fenster(tau, c.aus - st.still - 0.05, c.aus - st.still, c.aus, c.aus + 0.05)
			local atmo = (if rang == 6 then (1 - fenster(tau, 0.75, 0.9, 1.45, 1.8)) else 1) * stufe(tau, 0, 0.4) * (1 - still) * (1 - 0.75 * stufe(tau, c.aus, c.land)) * (1 - weg)
			ton:bild(dtRoh, atmo, min(1, tempo))
			ui:bild(dtRoh, tk, tau, weg)
			-- Messwerte fuer den Studio-Test
			messung.n += 1
			messung.lang = max(messung.lang, dtRoh)
			local sp = (cam.CFrame.Position - vorher.Position).Magnitude / max(4, (c.mitte - vorher.Position).Magnitude)
			local dreh = math.acos(math.clamp(cam.CFrame.LookVector:Dot(vorher.LookVector), -1, 1))
			if tau > dt * 1.5 and sp + dreh > messung.sprung then messung.sprung, messung.sprungBei = sp + dreh, tau end
			c.ende = ende
			if o.jeBild then o.jeBild(tau, c, P, s) end

			if not ende and tk > karteDauer then ende = tau end
			if ende and tau - ende > 0.42 then
				local v = stufe(tau - ende, 0.42, 0.86)
				ui:vorhang(v, 0)
				if v >= 1 then break end
			end
		end
	end)
	R.zustand = "FINISHED"
	putz:weg()
	if o.anzeigen then pcall(o.anzeigen) end
	o.zurueck()
	R.laeuft = false
	-- Sanft zurueck: die Seifenblase loest sich auf, die Kamera gleitet hinter die Figur
	if ok and not R.abbruch then
		local nach = cam.CFrame
		cam.CameraType = Enum.CameraType.Scriptable
		local ab = FlugRegler.zeit()
		while true do
			local y = stufe(FlugRegler.zeit() - ab, 0, 0.75)
			local z = (1 - y) ^ 3
			cam.CFrame = nach * CFrame.new(0, 5 * z, 9 * z) * CFrame.Angles(math.rad(-9 * z), 0, 0)
			cam.FieldOfView = 70 + 8 * z
			ui:vorhang(1, stufe(y, 0, 0.7))
			if y >= 1 then break end
			RunService.RenderStepped:Wait()
		end
		cam.CameraType = Enum.CameraType.Custom
		cam.CFrame = nach
	end
	ui:vorhangWeg()
	if not ok then error(fehler, 0) end
	return messung
end
return R
