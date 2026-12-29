-- Bubble Safari: FlugTest (LocalScript). Testmenue fuer die Fluganimationen, NUR in Roblox Studio (im echten Spiel beendet sich das Skript sofort).
-- Aendert keinen Spielstand: kein Tier, kein Geld, keine Anfrage an den Server. TEST ... FLIGHT = nur der Flug, TEST FULL SEQUENCE = erster Atemzug bis Landung mit der zuletzt gewaehlten Blase.
local RunService = game:GetService("RunService")
if not RunService:IsStudio() then return end
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local FlugRegler, FlugKamera, FlugDaten = require(RS:WaitForChild("FlugRegler")), require(RS:WaitForChild("FlugKamera")), require(RS:WaitForChild("FlugDaten"))
local D, N = require(RS:WaitForChild("Daten")), require(RS:WaitForChild("NeuUI"))
local MODUL = { overcharge = "Overcharge", tornado = "Tornado", cosmic = "Cosmic", divine = "Divine" }
local spieler = Players.LocalPlayer
local cam = workspace.CurrentCamera
local ARTEN = { { "normal", "NORMAL", N.FARBE.Blau }, { "overcharge", "OVERCHARGE", N.FARBE.Blau }, { "tornado", "TORNADO", N.FARBE.Gruen }, { "cosmic", "COSMIC", N.FARBE.Orange }, { "divine", "DIVINE", N.FARBE.Orange } }
local wahl = { art = "normal", tempo = 2, lupe = 1, groesse = 2, kamera = 1, wieder = false }
local TEMPO, LUPE, GROESSE = { 0.5, 1, 2 }, { 1, 0.5, 0.25 }, { 0.6, 1, 1.5 }
local KAMERA = { { "Flug" }, { "Seite", { 0, 3, 30 } }, { "Nah", { 15, 5, 4 } }, { "Vorne", { -24, 4, 8 } }, { "Oben", { 6, 32, 0 } } }
local neu, text = N.neu, N.text

local gui = neu("ScreenGui", { Name = "FlugTest", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 50, Parent = spieler:WaitForChild("PlayerGui") })
local auf = N.knopf({ Name = "Auf", Size = UDim2.fromOffset(110, 32), AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -118, 0, 72), Text = "Flug-Test", Parent = gui }, N.FARBE.Blau)
local feld = neu("Frame", { Name = "Feld", Size = UDim2.fromOffset(250, 461), AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -118, 0, 110), BackgroundColor3 = Color3.fromRGB(20, 26, 44), BackgroundTransparency = 0.15, Visible = false, Parent = gui }, { neu("UICorner", { CornerRadius = UDim.new(0, 12) }) })
auf.Activated:Connect(function() feld.Visible = not feld.Visible end)
local stand = text({ Size = UDim2.new(1, -16, 0, 26), Position = UDim2.fromOffset(8, 6), Text = "Phase: -", Parent = feld })
local y = 36
local function knopf(name, breit, x, farbe, fn, zeile)
	local k = N.knopf({ Name = name, Size = UDim2.fromOffset(breit, 30), Position = UDim2.fromOffset(x, y), Text = name, Parent = feld }, farbe)
	k.Activated:Connect(fn)
	if zeile ~= false then y += 35 end
	return k
end

local laeuft, abbruch = false, false
local testWeite, testStart, testDauer, testZone, testSchnell
local function resBauen()
	local weite = testWeite or 900
	return { zone = testZone or "gut", schnell = testSchnell, quali = "TEST", multi = if testZone == "max" then 5 elseif testZone == "perfekt" then 3 else 1, serie = 0, glueck = 1, weite = weite, drift = 12, dauer = testDauer or D.flugDauer(weite) / TEMPO[wahl.tempo], spezial = if wahl.art ~= "normal" then wahl.art else nil }
end
local function einmal(ganz)
	local T = _G.BubbleTest
	if not T then return end
	local res = resBauen()
	local welt = table.find(D.Biome, (D.biomBei(res.weite)))
	if welt > (spieler:GetAttribute("WeltenDa") or 12) then -- ferne Welten erst nachladen lassen
		RS.WeltPaket:FireServer("alle")
		while spieler:GetAttribute("WeltenDa") < welt do task.wait(0.2) end
	end
	local groesse = if MODUL[wahl.art] then require(RS[MODUL[wahl.art]]).GROESSE else 7
	local blase, innen, start, regler
	if ganz then
		local c = spieler.Character
		local hrp = c and c:FindFirstChild("HumanoidRootPart")
		if hrp and (hrp.Position - Vector3.new(0, hrp.Position.Y, -6)).Magnitude > 10 then
			c:PivotTo(CFrame.new(0, 8, -6))
			task.wait(1.2)
		end
		if hrp then c:PivotTo(CFrame.lookAt(hrp.Position, hrp.Position + Vector3.zAxis)) end
		blase, innen, start, regler = T.puste(res)
	else -- Blase steht fertig am Startpunkt, loest sich und fliegt los
		blase, innen = T.haut(D.Seifen[spieler:GetAttribute("Seife") or 1].farbe)
		start = testStart or FlugDaten.START
		groesse *= GROESSE[wahl.groesse]
		blase.Size, blase.CFrame = Vector3.one * groesse, CFrame.new(start)
		if MODUL[wahl.art] and wahl.art ~= "overcharge" then
			local m = require(RS[MODUL[wahl.art]])
			if wahl.art == "cosmic" then
				local g = m.galaxie(blase, 1, -Vector3.zAxis)
				g.auf, g.ring, g.frei = 1, 1, true
			else
				m.haut(blase)
			end
		end
		cam.CameraType = Enum.CameraType.Scriptable
		cam.CFrame = CFrame.lookAt(start + Vector3.new(-5, 11, -26), start + Vector3.new(0, 0, 14))
		local lauf = { start = os.clock(), lade = 0.55 }
		local kamera
		regler = FlugRegler.neu({ art = wahl.art, blase = blase, innen = innen, lauf = lauf, ab = 0.7, los = 0.7, eigen = true, groesse = groesse })
		kamera = T.kamera(wahl.art, start, regler)
		regler.kameraBild = kamera
		while os.clock() - lauf.start < 0.7 do
			blase.CFrame = CFrame.new(start + regler:versatz())
			kamera(blase.Position, Vector3.zAxis)
			RunService.RenderStepped:Wait()
		end
	end
	local ziel = FlugDaten.ziel(start, res.weite, res.drift, groesse)
	local vorne = ((ziel - start) * Vector3.new(1, 0, 1)).Unit
	FlugKamera.blick = KAMERA[wahl.kamera][2]
	local kamera = regler.kameraBild
	FlugRegler.flug({ regler = regler, blase = blase, innen = innen, start = start, weite = res.weite, drift = res.drift, dauer = res.dauer, groesse = groesse, jeBild = function(t, _, bild)
		if FlugKamera.blick ~= KAMERA[wahl.kamera][2] then FlugKamera.blick = KAMERA[wahl.kamera][2] end
		kamera(bild, vorne, t)
		if abbruch then blase:Destroy() end
	end })
	FlugKamera.blick = nil
	T.anzeigen()
	if blase.Parent then
		regler:landen()
		task.wait(1)
		regler:platzen()
	end
	task.wait(1)
end
local function starten(ganz)
	if laeuft then abbruch = true return end
	local T = _G.BubbleTest
	if not T or not T.frei() then return end
	laeuft, abbruch = true, false
	T.belegen(true)
	repeat
		local ok, fehler = pcall(einmal, ganz)
		if not ok then
			warn("FlugTest:", fehler)
			T.anzeigen()
			T.ordner:ClearAllChildren()
			break
		end
	until not wahl.wieder or abbruch
	T.belegen(false)
	T.zurueck()
	laeuft = false
end
-- auch von aussen startbar: Attribut "FlugTest" am Spieler = "normal ganz 0.25 900 1 max schnell" (Blase, "ganz" oder "flug", Zeitlupe, Weite, Zaehler, Trefferzone, Schnellmodus)
spieler:GetAttributeChangedSignal("FlugTest"):Connect(function()
	local w = string.split(spieler:GetAttribute("FlugTest") or "", " ")
	if not w[2] then return end
	wahl.art, testWeite, testZone, testSchnell = w[1], tonumber(w[4]), w[6], w[7] == "schnell"
	FlugRegler.zeitlupeSetzen(tonumber(w[3]) or 1)
	starten(w[2] == "ganz")
	FlugRegler.zeitlupeSetzen(LUPE[wahl.lupe])
	testWeite, testZone, testSchnell = nil, nil, nil
end)
for _, a in ARTEN do
	knopf("TEST " .. a[2] .. " FLIGHT", 234, 8, a[3], function()
		wahl.art = a[1]
		starten(false)
	end)
end
knopf("NEUE WELTEN ANSEHEN", 234, 8, N.FARBE.Gruen, function() -- Rundflug durch die Welten 7-12 (dort gibt es noch keine Tiere)
	if laeuft then abbruch = true return end
	wahl.art, testWeite, testStart, testDauer = "normal", 12560 - D.VERSATZ, Vector3.new(0, 9, 6500 - D.VERSATZ), 70
	starten(false)
	testWeite, testStart, testDauer = nil, nil, nil
end)
knopf("TEST FULL SEQUENCE", 234, 8, N.FARBE.Gruen, function() starten(true) end)
local function schalter(name, feldname, werte, zeigen)
	local k
	local function setzen() k.Text = name .. ": " .. zeigen(werte[wahl[feldname]]) end
	k = knopf(name, 234, 8, N.FARBE.Blau, function()
		wahl[feldname] = wahl[feldname] % #werte + 1
		setzen()
		if feldname == "lupe" then FlugRegler.zeitlupeSetzen(LUPE[wahl.lupe]) end
	end)
	setzen()
end
local function mal(x) return "x" .. x end
schalter("Flugtempo", "tempo", TEMPO, mal)
schalter("Zeitlupe", "lupe", LUPE, mal)
schalter("Blasengroesse", "groesse", GROESSE, mal)
schalter("Kamera", "kamera", KAMERA, function(k) return k[1] end)
local wk
wk = knopf("Wiederholen: aus", 234, 8, N.FARBE.Orange, function()
	wahl.wieder = not wahl.wieder
	wk.Text = "Wiederholen: " .. (if wahl.wieder then "an" else "aus")
end)
RunService.Heartbeat:Connect(function()
	if not feld.Visible then return end
	local r = FlugRegler.alle[#FlugRegler.alle]
	local soll = if r then string.format("%s · %s · %d St/s", string.upper(r.art), r.zustand, r.tempo) else "Phase: -"
	if stand.Text ~= soll then stand.Text = soll end
end)
