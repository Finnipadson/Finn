-- Bubble Safari: PetRevealTest (LocalScript). Testmenue fuer die Tierenthuellung, NUR in Roblox Studio (im echten Spiel beendet sich das Skript sofort).
-- Aendert keinen Spielstand: kein Tier, kein Geld, keine Anfrage an den Server. Jede Mischung aus Tier, Seltenheit, Groesse und Persoenlichkeit ist erlaubt.
local RunService = game:GetService("RunService")
if not RunService:IsStudio() then return end
local Players, RS = game:GetService("Players"), game:GetService("ReplicatedStorage")
local function hol(n) return require(RS:WaitForChild(n)) end
local Reveal, K, D, N = hol("PetRevealController"), hol("PetRevealConfig"), hol("Daten"), hol("NeuUI")
local FlugRegler, FlugDaten = hol("FlugRegler"), hol("FlugDaten")
local LISTE = table.clone(D.TierListe) -- samt der Tiere, deren Welt noch nicht offen ist
for _, t in D.TierListeKommend do table.insert(LISTE, t) end
for _, t in D.EventTiere do table.insert(LISTE, t) end
local spieler, cam = Players.LocalPlayer, workspace.CurrentCamera
local neu, text = N.neu, N.text
local SELTEN = { "Gewoehnlich", "Ungewoehnlich", "Selten", "Episch", "Legendaer", "Mythisch", "Kosmisch", "Geheim", "Ewig", "Goettlich" }
local GROESSE = { { "klein", 1, 0.82 }, { "normal", 1, 1 }, { "gross", 2, 1 }, { "riesig", 3, 0.95 }, { "gewaltig", 3, 1.17 } }
local LUPE = { 1, 0.5, 0.25 }
local wahl = { tier = 1, selten = 1, groesse = 2, person = 0, lupe = 1, folge = false, wieder = false }

-- tierId suchen, deren feste Groessenabweichung am besten passt
local function idFuer(v)
	local best, d = 1, 9
	for i = 1, 400 do
		local a = math.abs(D.groessenVariation(i) - v)
		if a < d then best, d = i, a end
	end
	return best
end
-- misst, ob das Tier ganz im Bild ist (Anteil am Bildschirm: links/oben/rechts/unten je Abschnitt; "!!" = ragt hinaus oder steckt hinter der Karte)
local rahmen, zaehler = {}, 0
local function messen(tau, c)
	if _G.RevealBild then _G.RevealBild(tau, c) end
	zaehler += 1
	if c.ende or tau < c.aus - 0.7 or zaehler % 5 > 0 then return end
	local v, l, o, r, u = cam.ViewportSize, 1, 1, 0, 0
	for _, e in c.fig.m:GetDescendants() do
		if e:IsA("BasePart") and e.Transparency < 0.9 then
			local h = e.Size / 2
			for i = 0, 7 do
				local q = cam:WorldToViewportPoint(e.CFrame * Vector3.new(if i % 2 == 0 then h.X else -h.X, if i // 2 % 2 == 0 then h.Y else -h.Y, if i // 4 == 0 then h.Z else -h.Z))
				if q.Z > 0 then l, r, o, u = math.min(l, q.X / v.X), math.max(r, q.X / v.X), math.min(o, q.Y / v.Y), math.max(u, q.Y / v.Y) end
			end
		end
	end
	if r <= l then return end
	local tl = tau - c.land
	local wo = if tau < c.aus then "innen" elseif tl < 0 then "flug" elseif tl < 1 then "land" else "karte"
	local m = rahmen[wo] or { 1, 1, 0, 0, 0 }
	rahmen[wo] = { math.min(m[1], l), math.min(m[2], o), math.max(m[3], r), math.max(m[4], u), u - o }
end
local function bericht()
	local t = ""
	for _, wo in { "innen", "flug", "land", "karte" } do
		local m = rahmen[wo]
		if m then t ..= string.format(" | %s%s %.2f %.2f %.2f %.2f hoch %.2f", if m[1] < 0 or m[2] < 0 or m[3] > 1 or m[4] > (if wo == "karte" then 0.8 else 1) then "!!" else "", wo, table.unpack(m)) end
	end
	return t
end
local laeuft = false
local function starten(weite)
	if laeuft then Reveal.abbruch = true return end
	local T = _G.BubbleTest
	if not T or not T.frei() then return end
	laeuft = true
	T.belegen(true)
	repeat
		rahmen = {}
		local art, g = LISTE[wahl.tier], GROESSE[wahl.groesse]
		local w = weite or 900
		local res = { art = art.id, name = art.name, selten = SELTEN[wahl.selten], stufe = math.min(wahl.selten, 6), groesse = g[2], material = spieler:GetAttribute("TestMutation") or 1, tierId = idFuer(g[3]), chance = 10 ^ wahl.selten, neu = wahl.selten % 2 == 0, zone = "gut", quali = "TEST", multi = 1, serie = 0, glueck = 1, weite = w, drift = 6, dauer = D.flugDauer(w) }
		res.einkommen = D.einkommen(res)
		local ok, fehler = pcall(function()
			local start, gr = FlugDaten.START, 7
			local ziel = Vector3.new(start.X + res.drift, 3.5, w)
			local szene = spieler:GetAttribute("RevealSzene") -- Name aus K.SZENE, "" = keine, nicht gesetzt = wie im Spiel
			if szene == "" then szene = false end
			local vor = Reveal.vorbereiten({ res = res, ziel = ziel, szene = szene or nil })
			local blase, innen = T.haut(D.Seifen[spieler:GetAttribute("Seife") or 1].farbe)
			local lauf = { start = os.clock(), lade = 0.55 }
			local regler
			cam.CameraType = Enum.CameraType.Scriptable
			if wahl.folge then -- ganzer Flug davor
				blase.Size, blase.CFrame = Vector3.one * gr, CFrame.new(start)
				cam.CFrame = CFrame.lookAt(start + Vector3.new(-5, 11, -26), start + Vector3.new(0, 0, 14))
				regler = FlugRegler.neu({ art = "normal", blase = blase, innen = innen, lauf = lauf, ab = 0.1, los = 0.1, eigen = true, groesse = gr })
				local kamera = T.kamera("normal", start, regler)
				task.wait(0.1)
				local vorne = ((ziel - start) * Vector3.new(1, 0, 1)).Unit
				FlugRegler.flug({ regler = regler, blase = blase, innen = innen, start = start, weite = w, drift = res.drift, dauer = res.dauer, groesse = gr, jeBild = function(t, _, bild)
					kamera(bild, vorne, t)
					vor:flugBild(cam)
				end })
			else -- Blase kommt nur das letzte Stueck
				local von = ziel + Vector3.new(0, 9, -34)
				blase.Size, blase.CFrame = Vector3.one * gr, CFrame.new(von)
				regler = FlugRegler.neu({ art = "normal", blase = blase, innen = innen, lauf = lauf, ab = 0, los = 0, eigen = true, groesse = gr })
				local ab = FlugRegler.zeit()
				while true do
					local x = math.min(1, (FlugRegler.zeit() - ab) / 0.7)
					blase.CFrame = CFrame.new(von:Lerp(ziel, 1 - (1 - x) ^ 1.6) + Vector3.new(0, 6 * x * (1 - x), 0))
					cam.CFrame = CFrame.lookAt(blase.Position + Vector3.new(-3, 6, -20), blase.Position + Vector3.new(0, 0, 4))
					cam.FieldOfView = 70
					vor:flugBild(cam)
					if x >= 1 then break end
					RunService.RenderStepped:Wait()
				end
			end
			regler:landen()
			local m = Reveal.start({ szene = szene, vor = vor, blase = blase, innen = innen, regler = regler, D = gr, cam = cam, zurueck = T.zurueck, person = if wahl.person > 0 then K.PERSONEN[wahl.person] else nil, schnell = wahl.schnell, jeBild = messen, anzeigen = T.anzeigen })
			if m then spieler:SetAttribute("RevealMessung", string.format("%s %s %s bilder=%d lang=%.0fms sprung=%.3f bei %.2f", res.art, res.selten, g[1], m.n, m.lang * 1000, m.sprung, m.sprungBei or 0) .. bericht()) end
		end)
		if not ok then
			warn("PetRevealTest:", fehler)
			T.ordner:ClearAllChildren()
			T.zurueck()
		end
		if wahl.wieder and not Reveal.abbruch then task.wait(0.6) end
	until not wahl.wieder or Reveal.abbruch
	T.belegen(false)
	laeuft = false
end

local gui = neu("ScreenGui", { Name = "RevealTest", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 50, Parent = spieler:WaitForChild("PlayerGui") })
local auf = N.knopf({ Name = "Auf", Size = UDim2.fromOffset(130, 32), AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -236, 0, 72), Text = "Tier-Test", Parent = gui }, N.FARBE.Lila)
local feld = neu("Frame", { Name = "Feld", Size = UDim2.fromOffset(280, 420), AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -236, 0, 110), BackgroundColor3 = Color3.fromRGB(20, 26, 44), BackgroundTransparency = 0.15, Visible = false, Parent = gui }, { neu("UICorner", { CornerRadius = UDim.new(0, 12) }) })
auf.Activated:Connect(function() feld.Visible = not feld.Visible end)
local stand = text({ Size = UDim2.new(1, -16, 0, 24), Position = UDim2.fromOffset(8, 6), Text = "Zustand: -", Parent = feld })
local y, zeilen = 34, {}
local function zeile(name, feldname, n, zeigen, von) -- < Wert >
	local l = text({ Size = UDim2.fromOffset(188, 28), Position = UDim2.fromOffset(46, y + 1), Text = "", Parent = feld })
	local function setzen() l.Text = name .. ": " .. zeigen(wahl[feldname]) end
	for i, x in { 8, 238 } do
		N.knopf({ Name = name .. i, Size = UDim2.fromOffset(34, 30), Position = UDim2.fromOffset(x, y), Text = if i == 1 then "<" else ">", Parent = feld }, N.FARBE.Blau).Activated:Connect(function()
			local a = von or 1
			wahl[feldname] = (wahl[feldname] - a + (if i == 1 then -1 else 1)) % (n - a + 1) + a
			setzen()
			if feldname == "lupe" then FlugRegler.zeitlupeSetzen(LUPE[wahl.lupe]) end
		end)
	end
	setzen()
	table.insert(zeilen, setzen)
	y += 34
end
local function knopf(name, farbe, fn, x, breit)
	local k = N.knopf({ Name = name, Size = UDim2.fromOffset(breit or 264, 30), Position = UDim2.fromOffset(x or 8, y), Text = name, Parent = feld }, farbe)
	k.Activated:Connect(function() fn(k) end)
	return k
end
zeile("Tier", "tier", #LISTE, function(i) return LISTE[i].name end)
zeile("Seltenheit", "selten", #SELTEN, function(i) return D.Seltenheit[SELTEN[i]].name end)
zeile("Größe", "groesse", 5, function(i) return GROESSE[i][1] end)
zeile("Art", "person", 6, function(i) return if i == 0 then "wie das Tier" else K.PERSONEN[i] end, 0)
zeile("Zeitlupe", "lupe", 3, function(i) return "x" .. LUPE[i] end)
do
	local namen = { "wie im Spiel", "keine" }
	for n in K.SZENE do table.insert(namen, n) end
	local i = 1
	knopf("Anfang: wie im Spiel", N.FARBE.Blau, function(k)
		i = i % #namen + 1
		spieler:SetAttribute("RevealSzene", if i == 1 then nil elseif i == 2 then "" else namen[i])
		k.Text = "Anfang: " .. namen[i]
	end)
	y += 34
end
knopf("Zufälliges Tier", N.FARBE.Orange, function()
	local r = Random.new()
	wahl.tier, wahl.selten, wahl.groesse = r:NextInteger(1, #LISTE), r:NextInteger(1, #SELTEN), r:NextInteger(1, 5)
	for _, f in zeilen do f() end
end)
y += 34
knopf("Enthüllung starten", N.FARBE.Gruen, function() wahl.folge = false starten() end)
y += 34
knopf("Ganze Folge mit Flug", N.FARBE.Gruen, function() wahl.folge = true starten() end)
y += 34
knopf("Wiederholen: aus", N.FARBE.Blau, function(k)
	wahl.wieder = not wahl.wieder
	k.Text = "Wiederholen: " .. (if wahl.wieder then "an" else "aus")
end)
y += 34
knopf("Stopp", N.FARBE.Rot, function() if laeuft then Reveal.abbruch = true end end)

-- von aussen: Attribut "RevealTest" = "Wiesenhase Episch gross verspielt 0.25 folge 900" (Zeitlupe, "folge" oder "nur", Weite); danach steht das Ergebnis in "RevealMessung"
spieler:GetAttributeChangedSignal("RevealTest"):Connect(function()
	local w = string.split(spieler:GetAttribute("RevealTest") or "", " ")
	if #w < 3 then return end
	for i, a in LISTE do if a.id == w[1] then wahl.tier = i end end
	wahl.selten, wahl.person = table.find(SELTEN, w[2]) or 1, table.find(K.PERSONEN, w[4]) or 0
	for i, g in GROESSE do if g[1] == w[3] then wahl.groesse = i end end
	wahl.folge, wahl.schnell = w[6] == "folge", w[6] == "schnell"
	FlugRegler.zeitlupeSetzen(tonumber(w[5]) or 1)
	starten(tonumber(w[7]))
	FlugRegler.zeitlupeSetzen(LUPE[wahl.lupe])
	wahl.schnell = nil
end)
RunService.Heartbeat:Connect(function()
	if not feld.Visible then return end
	local t = "Zustand: " .. Reveal.zustand
	if stand.Text ~= t then stand.Text = t end
end)
