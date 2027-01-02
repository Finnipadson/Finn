-- Bubble Safari: Buehne (ModuleScript). Gemeinsame Regie der Spezialanimationen OVERCHARGE, BUBBLE TORNADO und COSMIC BUBBLE beim eigenen Spieler: Kamera, Farbstimmung, Impact-Bild, Lautstaerke der Umgebung, Uebergabe an den Flug.
-- Alles liest eine einzige Uhr (lauf.start der PusteFigur): Koerper, Ton, Kamera und Effekte bleiben dadurch gleichzeitig.
-- Einstellungen des Spielers (Attribute am Player, gesetzt von Client.client.lua): "KameraRuhig" = feste ruhige Kamera ohne Wackeln/Kippen/Zoom, "WenigBlitz" = keine Impact-Bilder, Lichtblitze stark gedaempft.
local RunService = game:GetService("RunService")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local B = {}
local function stufe(t, a, b) return math.clamp((t - a) / (b - a), 0, 1) end
local function weich(x) return x * x * (3 - 2 * x) end
local function raus(x) return 1 - (1 - x) ^ 3 end

function B.kameraRuhig() return Players.LocalPlayer:GetAttribute("KameraRuhig") == true end
function B.wenigBlitz() return Players.LocalPlayer:GetAttribute("WenigBlitz") == true end
function B.glocke(t, m, b) return math.exp(-((t - m) / b) ^ 2) end
function B.fenster(t, a, b, c, d) return weich(stufe(t, a, b)) * (1 - weich(stufe(t, c, d))) end
-- Weiche Kurve durch Stuetzpunkte { Zeit, Wert }
function B.kurve(k, t)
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

-- Kamerafahrt aus { Zeit, Winkel (0 = von vorn, 90 = von rechts), Abstand, hoch, Blick nach vorn, Blick nach oben, Neigung, Blickfeld }.
-- Bis "hart" eine durchgehende weiche Fahrt, danach schnellt sie los und beruhigt sich.
function B.fahrt(liste, hart)
	local vor, nach, spaet = {}, {}, {}
	for n = 2, 8 do
		vor[n], nach[n] = {}, {}
		for _, k in liste do
			if k[1] <= hart then table.insert(vor[n], { k[1], k[n] }) end
			if k[1] >= hart then table.insert(nach[n], { k[1], k[n] }) end
		end
	end
	for n = 2, 8 do spaet[n] = { table.unpack(nach[n], 2) } end
	return function(t)
		local k = {}
		for n = 2, 8 do
			if t < hart then k[n] = B.kurve(vor[n], t)
			else
				local l = nach[n]
				if t < l[2][1] then k[n] = l[1][2] + (l[2][2] - l[1][2]) * raus(stufe(t, l[1][1], l[2][1]))
				else k[n] = B.kurve(spaet[n], t) end
			end
		end
		return k
	end
end

-- Alle anderen Klaenge beim Spieler leiser drehen; gibt eine Funktion zurueck: setzen(anteil), nil = zurueck
function B.daempfer(eigenerTon)
	local toene = {}
	for _, ort in { game:GetService("SoundService"), workspace.CurrentCamera, workspace:FindFirstChild("Map") or workspace.CurrentCamera, if eigenerTon then game:GetService("Players").LocalPlayer.Character else nil } do
		if ort then for _, s in ort:GetDescendants() do if s:IsA("Sound") and s ~= eigenerTon then toene[s] = s.Volume end end end
	end
	return function(anteil) for s, v in toene do if s.Parent then s.Volume = v * (anteil or 1) end end end
end

-- Anzeigen am Rand (Rucksack, Knoepfe, Geld) und Schilder in der Welt ausblenden, solange die Szene laeuft. Texte, die spaeter dazukommen, bleiben sichtbar.
function B.anzeigen(ausser)
	local liste = {}
	for _, g in Players.LocalPlayer.PlayerGui:GetChildren() do
		if g:IsA("ScreenGui") and g.Enabled and g.Name ~= "TouchGui" then
			for _, f in g:GetChildren() do if f:IsA("GuiObject") and f.Visible then table.insert(liste, { f, "Visible" }) end end
		end
	end
	for _, ort in { workspace:FindFirstChild("Map") or workspace, Players.LocalPlayer.PlayerGui, Players.LocalPlayer.Character } do -- auch das Schild ueber der eigenen Figur
		for _, s in ort:GetDescendants() do if s:IsA("BillboardGui") and s.Enabled and s ~= ausser then table.insert(liste, { s, "Enabled" }) end end
	end
	return function(an) for _, x in liste do if x[1].Parent then x[1][x[2]] = an end end end
end

-- Blase wird beim Einatmen vor den Ring des Stabs gezogen (x = 0..1), Hoehe bleibt: grosse Blasen sollen nicht in den Boden
function B.anStab(von, figur, d, x)
	local ring = figur.ringMitte.Position + figur.hrp.CFrame.LookVector * (d / 2 + 0.15)
	return von:Lerp(Vector3.new(ring.X, math.max(von.Y - 0.6, ring.Y), ring.Z), weich(x))
end

-- o = { figur, blase, innen, ordner, cam, kameraNeu = function(pos, flieger) -> function(pos, vorne) (FlugKamera), flug = function(lauf, ab, los) -> FlugRegler, beiKnall = function, weg = BillboardGui, tor = Part (beides solange ausgeblendet) }
-- p = Regieplan: art, modul, knall, ende, flug, textAb, kamera (Liste, oder function(t, ruhig) -> Stand, Nummer der Fahrt: wechselt die Nummer, wird hart geschnitten), ruhe (ein fester Kamerastand), wackeln(t), stimmung(t, e, farbe), leise(t) = Lautstaerke der Umgebung, torWeg = { von, bis }, hudAb = Zeit, ab der die Anzeigen verschwinden (erst wenn etwas Seltsames passiert),
--     impact = { helle Farbe, dunkle Farbe }, schatten = Sekunden, die die Figur nach dem Knall schwarz bleibt, start(e, o), flugBild(e, a, pos), flugKamera = { zurueck, hoch, voraus }, spaetZurueck = Tor und Schild erst nach und nach wieder zeigen
function B.eigen(o, p)
	local cam, figur = o.cam, o.figur
	local fov = cam.FieldOfView
	local farbe = Instance.new("ColorCorrectionEffect")
	farbe.Name, farbe.Parent = "SpezialFarbe", Lighting
	local amb, draussen = Lighting.Ambient, Lighting.OutdoorAmbient
	local ruhig, wenig = B.kameraRuhig(), B.wenigBlitz()
	o.eigen = true
	local lauf = figur:spielen(p.art)
	local e = p.modul.neu(o)
	local uhr = p.uhr or function(x) return x end -- gedehnter Ablauf: rechnet echte Sekunden in die Zeiten der Tabellen um
	local los = if p.uhr then lauf.abschuss else p.flug
	local flieger = o.flug and o.flug(lauf, los, los) -- FlugRegler: Abloesen, Verformung, Schweif
	local leiser = B.daempfer(e.ton)
	local vorne, rechts = figur.hrp.CFrame.LookVector, figur.hrp.CFrame.RightVector
	local kopf = figur.char:FindFirstChild("Head") or figur.hrp
	local basis = figur.hrp.Position + Vector3.yAxis * (kopf.Position.Y - figur.hrp.Position.Y) -- ruhiger Punkt am Kopf, wackelt nicht mit
	if flieger then flieger.halt = p.halt end
	if p.start then p.start(e, o, lauf) end
	local fahrt = if type(p.kamera) == "function" then p.kamera else B.fahrt(p.kamera, p.knall)
	local szene = 1
	local bild = Instance.new("Highlight") -- Impact-Bild: Figur einen Augenblick als Schattenriss
	bild.Enabled, bild.DepthMode, bild.FillColor, bild.OutlineColor, bild.FillTransparency = false, Enum.HighlightDepthMode.Occluded, p.impact[2], p.impact[1], 0.1
	bild.Adornee, bild.Parent = figur.char, e.ordner
	local start, glatt = cam.CFrame, cam.CFrame
	local hud
	if o.weg then o.weg.Enabled = false end
	local tor = o.tor
	local ok, fehler = pcall(function()
		cam.CameraType = Enum.CameraType.Scriptable
		local letzt = 0
		while true do
			local echt = os.clock() - lauf.start
			local t = uhr(echt)
			if t >= p.ende then break end
			if not figur.hrp.Parent then error("Figur weg") end
			local dt = math.clamp(echt - letzt, 0, 0.1)
			letzt = echt
			local k, nr
			if ruhig and p.ruhe then k = p.ruhe else k, nr = fahrt(t, ruhig) end
			local hebung = Vector3.yAxis * (if e.hebung then e:hebung(t) else 0) -- DIVINE: der Ast traegt die Figur hoch, Kamera und Figur gehen im selben Bild mit
			local w = math.rad(k[2])
			local sicht = cam.ViewportSize
			local eng = if p.eng then math.clamp(1.25 / (sicht.X / sicht.Y), 1, if type(p.eng) == "number" then p.eng else 1.7) else 1 -- Handy hochkant: weiter weg
			local hub = Vector3.yAxis * (figur.hub or 0) * 0.8 -- schwebt die Figur, geht die Kamera mit
			local cf = CFrame.lookAt(basis + hub + (rechts * math.sin(w) + vorne * math.cos(w)) * k[3] * eng + Vector3.yAxis * k[4], basis + hub + vorne * k[5] + Vector3.yAxis * k[6]) * CFrame.Angles(0, 0, math.rad(k[7]))
			cf = start:Lerp(cf, weich(stufe(t, 0, 0.42)))
			if nr and nr ~= szene then szene, glatt = nr, cf end
			glatt = glatt:Lerp(cf, 1 - math.exp(-dt * (if t > p.knall and t < p.knall + 0.3 then 34 else 20))) -- haengt bei schnellen Fahrten leicht nach
			local z = if ruhig then 0 else p.wackeln(t)
			local n = echt * (if t < p.knall then 22 else 15)
			cam.CFrame = (glatt + hebung) * CFrame.new(math.noise(n, 1) * z * 2, math.noise(n, 7) * z * 2, 0) * CFrame.Angles(0, 0, math.noise(n, 13) * z * 0.05)
			cam.FieldOfView = fov + k[8]
			e:schritt(t)
			e:einmal("text", t, p.textAb, function() if o.beiKnall then task.spawn(o.beiKnall) end end)
			e:einmal("hud", t, p.hudAb, function() hud = B.anzeigen(o.weg) hud(false) end)
			p.stimmung(t, e, farbe, if wenig then 0.2 else 1)
			-- Impact-Bild: erst hell mit dunkler Figur, dann umgekehrt, zusammen etwa eine Zehntelsekunde
			local a = t - p.knall
			local an = a >= 0 and a < 0.1 and not wenig
			local nach = p.schatten and a >= 0.1 and a < p.schatten and not wenig -- danach bleibt die Figur noch kurz ein schwarzer Schattenriss vor dem Licht
			bild.Enabled = an or nach == true
			if nach then bild.FillColor, bild.OutlineTransparency, bild.FillTransparency = Color3.fromRGB(8, 2, 22), 1, weich(stufe(a, p.schatten * 0.5, p.schatten)) end
			if an then
				local erst = a < 0.05 or p.schatten ~= nil
				farbe.Saturation, farbe.Contrast = -0.85, if erst then 0.75 else 0.5
				farbe.Brightness = if erst then 0.12 else -0.12
				farbe.TintColor = if erst then p.impact[1] else p.impact[1]:Lerp(p.impact[2], 0.45)
				bild.FillColor, bild.OutlineColor = if erst then p.impact[2] else p.impact[1], if erst then p.impact[1] else p.impact[2]
			end
			leiser(p.leise(t))
			if tor then tor.LocalTransparencyModifier = weich(stufe(t, p.torWeg[1], p.torWeg[2])) end
			RunService.RenderStepped:Wait()
		end
		-- Letzter Atemzug: Blase kommt an den Stab, Energie sammelt sich. Ab hier fuehrt bis zur Landung nur noch FlugKamera die Kamera
		if hud then o.hud, hud = hud, nil end -- Anzeigen kommen erst nach der Landung zurueck (Client)
		leiser()
		bild.Enabled = false
		farbe.Enabled = false
		Lighting.Ambient, Lighting.OutdoorAmbient = amb, draussen
		local von = e.mitte
		o.kamera = o.kameraNeu and o.kameraNeu(von, flieger)
		while true do
			local t = uhr(os.clock() - lauf.start)
			local a = stufe(t, p.ende, p.flug)
			if not figur.hrp.Parent then error("Figur weg") end
			local pos = B.anStab(von, figur, p.modul.GROESSE, stufe(t, p.ende, p.flug - 0.15)) + (if flieger then flieger:versatz() else Vector3.zero)
			if o.kamera then o.kamera(pos, vorne) end
			e.fest = pos
			e:schritt(t)
			if p.flugBild then p.flugBild(e, a, pos) end
			if a >= 1 then break end
			RunService.RenderStepped:Wait()
		end
	end)
	if not o.kamera then cam.FieldOfView = fov end
	Lighting.Ambient, Lighting.OutdoorAmbient = amb, draussen
	leiser()
	if hud then hud(true) end
	farbe:Destroy()
	bild:Destroy()
	e:weg()
	if ok and flieger then o.blase.Transparency, o.innen.Transparency = 1, 1 end -- sonst blitzt die einfache Kugel beim Abschuss ein Bild lang auf
	task.spawn(function() -- Tor (und bei bleibender Haut auch das Schild) erst wieder da, wenn die Blase weg ist
		if o.weg and not p.spaetZurueck and not flieger then o.weg.Enabled = true end
		for i = 1, 30 do
			task.wait(0.03)
			if tor then tor.LocalTransparencyModifier = 1 - i / 30 end
		end
		if o.weg then o.weg.Enabled = true end
	end)
	if not ok then
		if o.hud then o.hud(true) o.hud = nil end
		o.blase:Destroy()
		error(fehler, 0)
	end
	return o.blase, o.innen, o.ziel
end

return B
