-- Bubble Safari: Puste-Figur (ModuleScript). Bewegt eine ganze Spielfigur beim Seifenblasen-Pusten: Wartepose, Ausholen, Pusten, Rueckstoss, Reaktion.
-- Laeuft nur lokal: Client.client.lua fuer die eigene Figur, PusteFiguren.client.lua fuer die Mitspieler.
-- Gelenke per Transform in PreSimulation (nach dem Animator), geht mit Motor6D und mit den neuen AnimationConstraint-Gelenken.
-- Beine: Fuesse haben feste Ziele am Boden, Huefte und Knie werden dazu berechnet (kein Rutschen, kein Schweben). R6: nur die Arme.
--   local fig = PusteFigur.neu(char)          -- Wartepose mit Stab
--   local t = fig:spielen("max", false)       -- t.pust / t.loesen / t.ende in Sekunden ab t.start (os.clock)
--   fig.ringMitte, fig.film                   -- Teile des Stabs
--   fig:weg()
local RunService = game:GetService("RunService")
local FlugDaten = require(script.Parent:WaitForChild("FlugDaten"))
local P = {}
P.__index = P
local rad = math.rad
local function rgb(r, g, b) return Color3.fromRGB(r, g, b) end

-- ---------- Blasenstab: Ring steht aufrecht, Oeffnung zeigt nach vorn (wie im Storyboard) ----------
local function stabBauen()
	local m = Instance.new("Model")
	m.Name = "HandStab"
	local function block(name, size, cf, farbe, mat, extra)
		local p = Instance.new("Part")
		p.Name, p.Size, p.CFrame, p.Color, p.Material = name, size, cf, farbe, mat or Enum.Material.SmoothPlastic
		p.CanCollide, p.CanQuery, p.CanTouch, p.Massless, p.CastShadow = false, false, false, true, false
		for k, v in extra or {} do p[k] = v end
		p.Parent = m
		return p
	end
	local griff = block("Griff", Vector3.new(0.3, 0.4, 0.3), CFrame.new(), rgb(255, 140, 190))
	m.PrimaryPart = griff
	for _, i in { -1, 1, 2 } do
		block("Stiel", Vector3.new(0.26, 0.36, 0.26), CFrame.new(0, i * 0.36, 0), if i % 2 == 0 then rgb(255, 140, 190) else rgb(255, 255, 255))
	end
	local mitteCF = CFrame.new(0, 1.6, 0)
	for k = 0, 13 do
		local w = k / 14 * math.pi * 2
		block("Ring", Vector3.new(0.28, 0.28, 0.28), mitteCF * CFrame.new(math.cos(w) * 0.75, math.sin(w) * 0.75, 0), rgb(255, 210, 70))
	end
	local film = block("Film", Vector3.new(0.05, 1.3, 1.3), mitteCF * CFrame.Angles(0, rad(90), 0), rgb(200, 235, 255), Enum.Material.Glass, { Shape = Enum.PartType.Cylinder, Transparency = 0.45 })
	local mitte = block("RingMitte", Vector3.one * 0.1, mitteCF, rgb(255, 255, 255), nil, { Transparency = 1 })
	for _, p in m:GetChildren() do
		if p ~= griff then
			local w = Instance.new("WeldConstraint")
			w.Part0, w.Part1 = griff, p
			w.Parent = p
		end
	end
	return m, film, mitte
end

-- ---------- Posen ----------
-- Laengen in Beinlaengen: hoch/vor = Koerper, fR/fL = Fuss nach vorn, fRh/fLh = Fuss angehoben. Winkel in Grad.
-- neig = ganzer Rumpf, taille = Oberkoerper, kopf = Kopf (+ = nach hinten / oben). dreh = Oberkoerper zur Seite (+ = nach links).
-- r../l.. = rechter/linker Arm: X anheben nach vorn, E Ellbogen, M zur Mitte (0..1), A zur Seite. sp = Beine breit. stab = Neigung (- = nach vorn).
local WARTE = {
	hoch = -0.03, vor = 0, neig = 0, taille = 0, dreh = 0, kopf = 0,
	rX = 18, rE = 62, rM = 0.15, rA = 6, lX = 2, lE = 12, lM = 0, lA = 6,
	fR = 0.1, fL = -0.06, fRh = 0, fLh = 0, sp = 4, stab = -28,
	zeh = 0, -- Fussspitzen haengen lassen (Grad)
	kipp = 0, -- Kopf zur Seite neigen (Grad)
	blick = 0, -- Kopf zur Seite drehen (Grad, + = nach links)
	folg = 0, -- 1 = Arme drehen mit dem Oberkoerper mit
	sch = 0, schv = 0, -- Schultern hoch / nach vorn (in Armlaengen)
	flug = 0, -- ganze Figur samt Fuessen ueber dem Boden (in Beinlaengen)
}
local function pose(t, basis)
	local p = table.clone(basis or WARTE)
	for k, v in t do p[k] = v end
	return p
end
local HOCH = pose({ rX = 46, rE = 42, rM = 0.9, rA = 0, lX = 18, lE = 40, stab = -4, kopf = 2 })
local AUS = pose({ hoch = -0.15, vor = -0.12, neig = 7, taille = 19, dreh = -10, kopf = 9, rX = 52, rE = 78, lX = -38, lE = 35, lA = 22, fR = 0.2, fL = -0.2, stab = 14 }, HOCH)
local PUST = pose({ hoch = -0.08, vor = 0.12, neig = -7, taille = -15, dreh = 8, kopf = 10, rX = 42, rE = 38, lX = -52, lE = 20, lA = 26, fR = 0.24, fL = -0.26, stab = -6 }, HOCH)
local STOSS = pose({ hoch = -0.12, vor = -0.26, neig = 12, taille = 15, dreh = -6, kopf = 4, rX = 92, rE = 12, rM = 0.5, lX = 48, lE = 30, lA = 45, fR = 0.02, fRh = 0.2, fL = -0.3, stab = -34 }, HOCH)
local STAND = pose({ hoch = -0.06, vor = -0.1, neig = 0, taille = 4, kopf = 12, rX = 60, rE = 25, rM = 0.3, lX = 5, lE = 20, lA = 14, fR = -0.02, fL = -0.28, stab = -25 }, HOCH)
-- SCHWACH: Huster, haengende Schultern
local S_AUS = pose({ hoch = -0.08, vor = -0.05, neig = 3, taille = 10, dreh = 0, lX = -12, lA = 10, stab = 6 }, AUS)
local S_HUST = pose({ hoch = -0.13, vor = 0.06, neig = -9, taille = -26, kopf = -16, lX = 30, lE = 70, lM = 0.5, lA = 0 }, PUST)
local S_LUFT = pose({ hoch = -0.05, vor = 0.02, neig = -2, taille = -6, kopf = 6 }, S_HUST)
local S_TRAURIG = pose({ hoch = -0.07, neig = -4, taille = -20, kopf = -24, rX = 6, rE = 14, rM = 0, lX = 6, lE = 6, lA = 2, stab = -115 })
-- PERFEKT: Faust hoch + Huepfer
local J_DUCK = pose({ hoch = -0.17, lX = 40, lE = 95, lA = 8, taille = -6 }, STAND)
local J_HOCH = pose({ hoch = 0.1, fRh = 0.13, fLh = 0.13, lX = 172, lE = 8, lA = 24, kopf = 16, taille = 7 }, STAND)
local J_LAND = pose({ hoch = -0.1, lX = 165, lE = 20, lA = 26, kopf = 10 }, STAND)
-- MAX: breiter Stand, beide Haende am Stab
local M_HOCH = pose({ hoch = -0.12, sp = 15, fR = 0.05, fL = -0.05, rX = 48, rE = 45, rM = 1, lX = 40, lE = 52, lM = 1, lA = 0 }, HOCH)
local M_LADEN = pose({ hoch = -0.26, vor = -0.14, neig = 10, taille = 22, kopf = 8, rX = 54, rE = 82, lX = 45, lE = 92, stab = 18, fR = 0.12, fL = -0.12 }, M_HOCH)
local M_PUST = pose({ hoch = -0.13, vor = 0.16, neig = -9, taille = -17, kopf = 12, rX = 44, rE = 36, lX = 35, lE = 46, stab = -6, fR = 0.2, fL = -0.24 }, M_HOCH)
local M_STOSS = pose({ hoch = -0.2, vor = -0.42, neig = 17, taille = 20, kopf = 2, rX = 112, rE = 8, rM = 0.3, lX = 95, lE = 15, lM = -0.6, lA = 20, stab = -30, sp = 12, fR = -0.1, fRh = 0.22, fL = -0.42 }, M_HOCH)
local M_JUBEL = pose({ hoch = -0.02, vor = -0.25, neig = 2, taille = 9, kopf = 16, rX = 166, rE = 8, rM = 0, rA = 12, lX = 168, lE = 8, lM = 0, lA = 14, stab = 8, sp = 12, fR = -0.2, fL = -0.4 }, M_HOCH)

-- ---------- Spezialanimationen: beginnen alle wie ein normales Pusten, damit man noch nichts ahnt ----------
local N_PUST = pose({ taille = -8, neig = -3, vor = 0.05, kopf = 8, lX = -6 }, HOCH)
local function versetzt(p, d) -- ganze Figur samt Fuessen nach hinten gerutscht (in Beinlaengen)
	return pose({ vor = p.vor - d, fR = p.fR - d, fL = p.fL - d }, p)
end

-- OVERCHARGE (Effekte + Kamera in Overcharge.lua): Funke erschreckt, Blick auf die Haende, Stromschlag, dagegen anpusten, drei Pulse, Kontrollverlust, Hoechstspannung, Entladung, Taumeln, Hocke, Staunen
local O_SCHRECK = pose({ hoch = 0.02, vor = -0.1, neig = 6, taille = 17, kopf = 20, sch = 0.12, rX = 58, rE = 74, rM = 0.5, rA = 14, lX = 48, lE = 92, lA = 22, fR = 0.06, fL = -0.2, stab = 14 }, HOCH)
local O_HAND = pose({ hoch = -0.05, vor = -0.04, neig = 0, taille = -3, kopf = -22, kipp = 8, blick = -9, sch = 0.05, rX = 40, rE = 78, rM = 0.45, rA = 4, lX = 44, lE = 84, lM = 0.55, lA = 0, fR = 0.06, fL = -0.18, stab = -22 }, HOCH)
local O_SCHLAG = pose({ hoch = 0.05, vor = -0.08, neig = 3, taille = 10, dreh = 14, kopf = 26, kipp = -10, blick = 0, sch = 0.2, rX = 70, rE = 52, rM = 0, rA = 38, lX = 62, lE = 58, lM = 0, lA = 46, sp = 9, fRh = 0.05, zeh = 14, stab = 10 }, O_HAND)
local O_MUEH1 = pose({ hoch = -0.16, vor = -0.02, neig = -7, taille = -14, dreh = 3, kopf = 11, sch = 0.08, schv = 0.08, rX = 48, rE = 46, rM = 0.9, lX = -26, lE = 44, lA = 34, sp = 13, fR = 0.26, fL = -0.28, stab = -4 }, HOCH) -- pustet dagegen an
local O_P1 = pose({ hoch = -0.12, vor = -0.13, neig = 8, taille = 14, dreh = -9, kopf = 3, sch = 0.17, rX = 60, rE = 66, lX = 24, lE = 66, lA = 42 }, O_MUEH1)
local O_MUEH2 = versetzt(pose({ hoch = -0.2, neig = -5, taille = -13, dreh = -4, kopf = 12, sch = 0.11, lX = -34, lA = 40, sp = 15, fR = 0.34, fL = -0.3 }, O_MUEH1), 0.05)
local O_P2 = pose({ hoch = -0.16, vor = -0.24, neig = 12, taille = 18, dreh = 11, kopf = 6, sch = 0.2, rX = 68, rE = 58, rA = 12, lX = 46, lE = 46, lA = 58 }, O_MUEH2)
local O_MUEH3 = versetzt(pose({ hoch = -0.25, neig = -3, taille = -9, dreh = 5, kopf = 12, sch = 0.14, lX = 30, lE = 60, lM = 0.8, lA = 4, rX = 52, sp = 17, fR = 0.4, fL = -0.32 }, O_MUEH1), 0.1) -- jetzt beide Haende am Stab
local O_P3 = pose({ hoch = -0.2, vor = -0.36, neig = 17, taille = 22, dreh = -13, kopf = 8, sch = 0.22, rX = 80, rE = 40, rA = 20, lX = 72, lE = 38, lM = 0.2, lA = 32 }, O_MUEH3)
local O_WANK1 = versetzt(pose({ hoch = -0.24, vor = -0.18, neig = 13, taille = 12, dreh = 16, kopf = 4, kipp = 9, sch = 0.18, rX = 66, rE = 34, rA = 26, lX = 62, lE = 40, lM = 0.3, lA = 18 }, O_MUEH3), 0.1)
local O_KNIE1 = versetzt(pose({ hoch = -0.43, vor = -0.1, neig = 2, taille = -9, dreh = 8, kopf = 14, kipp = -6, sch = 0.2, rX = 78, rE = 30, rA = 14, lX = 74, lE = 34, lA = 10, sp = 20, fR = 0.34, fL = -0.34 }, O_WANK1), 0.08) -- Knie geben nach
local O_WANK2 = versetzt(pose({ hoch = -0.23, vor = -0.2, neig = 15, taille = 17, dreh = -17, kopf = 7, kipp = -9, rX = 72, rA = 34, lX = 78, lA = 30, fR = 0.42, fL = -0.3 }, O_WANK1), 0.18)
local O_KNIE2 = versetzt(pose({ hoch = -0.37, dreh = -10, kipp = 7, taille = -4 }, O_KNIE1), 0.18)
local O_WANK3 = versetzt(pose({ dreh = 9, neig = 10, taille = 10, kipp = 5 }, O_WANK1), 0.27)
local O_KRIT = versetzt(pose({ hoch = -0.33, vor = -0.05, neig = 5, taille = 12, dreh = 0, kopf = 7, kipp = 0, sch = 0.24, schv = 0.05, rX = 46, rE = 82, rM = 0.95, rA = 2, lX = 42, lE = 88, lM = 0.95, lA = 0, sp = 17, fR = 0.26, fL = -0.28, stab = 4 }, O_MUEH3), 0.36)
local O_BUMM = versetzt(pose({ hoch = -0.15, vor = 0.3, neig = -20, taille = -33, dreh = 4, kopf = 8, sch = 0.02, schv = 0.18, rX = 48, rE = 16, rM = 0.8, rA = 4, lX = -92, lE = 8, lM = 0, lA = 34, fR = 0.42, fL = -0.44, stab = -12 }, O_KRIT), 0.33)
local O_HALT = pose({ hoch = -0.13, vor = -0.09, neig = -15, taille = -25, kopf = 12, lX = -74 }, O_BUMM)
local O_R1 = pose({ hoch = -0.08, vor = -0.6, neig = 23, taille = 21, dreh = -8, kopf = -10, sch = 0.1, schv = 0, rX = 142, rE = 14, rM = 0, rA = 32, lX = 96, lE = 12, lA = 54, fR = -0.4, fRh = 0.32, fL = -0.62, sp = 9, stab = -30 }, O_HALT)
local O_R2 = pose({ hoch = -0.2, vor = -0.78, neig = 22, taille = 13, dreh = 15, fR = -0.94, fRh = 0, fL = -0.64, rX = 78, rA = 66, lA = 58, lX = 158 }, O_R1)
local O_R3 = pose({ hoch = -0.12, vor = -0.94, neig = 14, taille = 5, dreh = -15, kipp = 8, fL = -1.0, fLh = 0.3, rX = 128, rA = 36, lA = 74, lX = 40 }, O_R2)
local O_R4 = pose({ hoch = -0.22, vor = -0.95, neig = -9, taille = -17, dreh = -5, kopf = 12, kipp = 0, fR = -0.84, fL = -1.2, fLh = 0, rX = 66, rE = 22, rA = 50, lA = 66, lX = 118, lE = 20 }, O_R3) -- ein Arm rudert noch
local O_HOCKE = pose({ hoch = -0.3, vor = -0.96, neig = -8, taille = -10, dreh = 0, kopf = 26, kipp = 7, sch = 0.03, rX = 26, rE = 44, rA = 18, lX = 30, lE = 40, lA = 40, sp = 14, stab = -60 }, O_R4) -- faengt sich, staunt die Blase an
local O_ZUCK = pose({ hoch = -0.2, taille = 7, kopf = 34, kipp = -9, sch = 0.22, rX = 52, rE = 62, lX = 58, lE = 66, lA = 44 }, O_HOCKE)
local O_ENDE = pose({ hoch = -0.13, neig = -2, taille = -2, kopf = 18, kipp = 5, sch = 0, lX = 10, lE = 24, lA = 14, rX = 24, rE = 50 }, O_HOCKE)

-- COSMIC BUBBLE (Effekte + Kamera in Cosmic.lua): stutzen, neugierig neigen, zurueckweichen, Haende ansehen, gegen den Sog stemmen, abheben, schwerelos, letzter Atem, Urknall, Arme sinken, sanft landen
local C_NEIG = pose({ hoch = -0.03, vor = 0.09, taille = -10, neig = -4, kopf = -2, kipp = 17, rX = 32, rE = 62, rM = 0.5, rA = 8, lX = 12, lE = 36, lA = 9, stab = -24 }, HOCH)
local C_WEICH = pose({ hoch = -0.05, vor = -0.09, taille = 11, neig = 4, kopf = 13, kipp = -4, sch = 0.08, rX = 26, rE = 58, rM = 0.2, rA = 16, lX = 34, lE = 66, lA = 26, fR = 0.08, fL = -0.2, stab = -50 }, HOCH)
local C_HAND = pose({ hoch = -0.04, vor = -0.08, taille = 2, neig = 2, kopf = -24, kipp = 7, blick = 5, sch = 0.03, rX = 42, rE = 72, rM = 0.3, rA = 12, lX = 46, lE = 78, lM = 0.35, lA = 8, fR = 0.08, fL = -0.2, stab = -78 }, HOCH)
local C_STEMM = pose({ hoch = -0.21, vor = -0.18, neig = 14, taille = 19, dreh = 0, kopf = 1, sch = 0.12, schv = 0.12, rX = 82, rE = 14, rM = 0.1, rA = 14, lX = 86, lE = 14, lM = 0, lA = 22, sp = 15, fR = 0.42, fL = -0.22, stab = -95 }, HOCH) -- stemmt sich gegen den Sog
local C_ZUG = pose({ hoch = -0.13, vor = 0.1, neig = 8, taille = 8, kopf = 6, sch = 0.08, schv = 0.2, rX = 94, rE = 8, lX = 98, lE = 6, fR = 0.36, fL = -0.32, fLh = 0.08, zeh = 18 }, C_STEMM)
local C_HEB = pose({ hoch = 0, vor = 0.12, neig = -9, taille = 4, kopf = 16, sch = 0.05, schv = 0.12, rX = 76, rE = 14, rA = 28, lX = 78, lE = 16, lA = 34, fR = -0.05, fL = -0.34, fRh = 0.05, fLh = 0.1, zeh = 44, sp = 6, stab = -100, flug = 0.42 }, C_ZUG)
local C_SCHWEB = pose({ hoch = 0, vor = 0.02, neig = 3, taille = 10, kopf = 10, sch = 0.03, schv = -0.06, rX = 14, rE = 18, rM = 0, rA = 48, lX = 12, lE = 20, lM = 0, lA = 54, fR = 0.05, fL = -0.12, fRh = 0.02, fLh = 0.12, zeh = 40, sp = 5, stab = -105, flug = 0.6 }, C_HEB)
local C_WEIT = pose({ taille = 14, kopf = 7, rA = 76, rX = 6, rE = 10, lA = 82, lX = 4, lE = 12, flug = 0.66 }, C_SCHWEB)
local C_ATEM = pose({ neig = 9, taille = 20, kopf = 19, sch = 0.16, schv = -0.04, rX = 48, rE = 74, rM = 0.85, rA = 2, lX = 44, lE = 80, lM = 0.85, lA = 0, stab = 6, fR = 0.1, fRh = 0.1, fLh = 0.18, flug = 0.7 }, C_SCHWEB)
local C_KNALL = pose({ vor = 0.16, neig = -20, taille = -25, kopf = 15, sch = 0.02, schv = 0.16, rX = 62, rE = 10, rM = 0.4, rA = 14, lX = -40, lE = 10, lM = 0, lA = 60, stab = -20, fR = 0, fL = -0.44, fRh = 0.06, fLh = 0.14, zeh = 48, flug = 0.66 }, C_ATEM)
local C_WUNDER = pose({ vor = -0.04, neig = 5, taille = 11, kopf = 16, sch = 0.03, schv = 0, rX = 26, rE = 16, rM = 0, rA = 58, lX = 28, lE = 18, lA = 66, stab = -95, fR = 0.06, fL = -0.14, fRh = 0.03, fLh = 0.1, zeh = 40, flug = 0.62 }, C_SCHWEB)
local C_BLICK = pose({ taille = 7, kopf = 18, kipp = 5, rX = 10, rA = 24, rE = 20, lX = 12, lA = 30, lE = 22, flug = 0.55 }, C_WUNDER) -- Arme sinken langsam
local C_LAND = pose({ hoch = -0.2, neig = -5, taille = -7, kopf = 16, kipp = 0, rX = 26, rE = 34, rA = 26, lX = 20, lE = 30, lA = 34, stab = -70, fR = 0.1, fL = -0.1, fRh = 0, fLh = 0, zeh = 0, sp = 8, flug = 0 }, C_BLICK)
local C_STEH = pose({ hoch = -0.04, taille = 2, kopf = 12, rX = 26, rE = 54, rM = 0.2, rA = 6, lX = 6, lE = 18, lA = 10, stab = -26 }, WARTE)

-- BUBBLE TORNADO (Effekte + Kamera in Tornado.lua): kleine Blasen, Kopf folgt links/rechts, erschrickt, dreht sich mit, wird erfasst, abheben, Auge des Sturms, Stillstand, Stoss, fallen, landen, aufstehen
local T_LINKS = pose({ hoch = -0.05, taille = -5, kopf = 5, kipp = -10, blick = 36, dreh = 7, rX = 34, rE = 54, rM = 0.4, rA = 10, lX = 8, lE = 34, lA = 12, stab = -30 }, HOCH)
local T_RECHTS = pose({ kipp = 10, blick = -38, dreh = -8, taille = -6 }, T_LINKS)
local T_HUCH = pose({ hoch = 0.03, vor = -0.06, taille = 13, kopf = 18, kipp = 0, blick = 18, dreh = 14, sch = 0.14, rX = 46, rE = 66, rA = 22, lX = 48, lE = 74, lA = 30, folg = 0.5, stab = -20 }, T_LINKS)
local T_SUCH = pose({ hoch = -0.1, vor = 0, taille = 2, neig = 0, kopf = 8, kipp = 8, blick = 26, dreh = 20, sch = 0.03, folg = 1, rX = 20, rE = 34, rM = 0, rA = 34, lX = 24, lE = 36, lA = 40, fR = 0.1, fL = -0.1, sp = 9, stab = -62 }, T_HUCH)
local T_KIPP = pose({ hoch = -0.14, neig = 8, taille = 9, kopf = 12, kipp = -14, blick = 10, dreh = -14, sch = 0.1, rX = 28, rE = 12, rA = 84, lX = 36, lE = 10, lA = 92, fR = 0.3, fRh = 0.34, fL = -0.05, sp = 12, zeh = 16, stab = -78 }, T_SUCH) -- ein Fuss verliert den Halt, Arme reissen nach aussen
local T_SOG1 = pose({ hoch = 0, vor = -0.04, neig = 11, taille = 14, dreh = -20, kopf = -4, kipp = 8, blick = 0, sch = 0.08, rX = 8, rE = 8, rA = 92, lX = 16, lE = 12, lA = 100, fR = 0.22, fL = -0.28, fRh = 0.1, fLh = 0.22, sp = 20, zeh = 36, flug = 0.32 }, T_KIPP)
local T_SOG2 = pose({ neig = -11, taille = -9, dreh = 14, kopf = 14, kipp = -10, rX = -22, rA = 80, lX = 34, lE = 26, lA = 88, fR = -0.3, fL = 0.16, fRh = 0.2, fLh = 0.08, sp = 24, flug = 0.72 }, T_SOG1)
local T_SOG3 = pose({ neig = 9, taille = 13, dreh = -10, kopf = 2, kipp = 6, rX = 24, rA = 96, lX = -14, lA = 84, fR = 0.2, fL = -0.3, fRh = 0.12, fLh = 0.24, sp = 18, flug = 0.95 }, T_SOG2)
local T_AUGE = pose({ neig = 3, taille = 8, dreh = 0, kopf = 6, kipp = 0, sch = 0, rX = 18, rE = 26, rA = 40, lX = 20, lE = 30, lA = 46, fR = 0.05, fL = -0.12, fRh = 0.02, fLh = 0.16, sp = 5, zeh = 42, folg = 0.5, stab = -85, flug = 0.86 }, T_SOG3)
local T_OFFEN = pose({ neig = 5, taille = 16, kopf = 11, sch = -0.02, schv = -0.08, rX = 10, rE = 12, rA = 74, lX = 8, lE = 14, lA = 80, fLh = 0.24, flug = 0.94 }, T_AUGE) -- hat die Kraft im Griff
local T_ANSATZ = pose({ neig = 2, taille = 8, kopf = 5, sch = 0.06, schv = 0.02, folg = 0, rX = 50, rE = 60, rM = 0.8, rA = 4, lX = 44, lE = 66, lM = 0.8, lA = 2, stab = 2, fLh = 0.2, flug = 0.92 }, T_AUGE)
local T_VOLL = pose({ neig = 8, taille = 20, kopf = 12, sch = 0.15, rX = 46, rE = 80, lX = 40, lE = 86, fRh = 0.1, fLh = 0.26, flug = 0.98 }, T_ANSATZ)
local T_STOSS = pose({ vor = 0.16, neig = -19, taille = -22, kopf = 14, sch = 0, schv = 0.16, rX = 66, rE = 6, rM = 0.35, rA = 14, lX = 72, lE = 6, lM = 0.2, lA = 22, fR = -0.05, fL = -0.42, fRh = 0.1, fLh = 0.2, stab = -25, flug = 0.94 }, T_VOLL)
local T_FALL = pose({ vor = -0.1, neig = 9, taille = 10, kopf = 6, schv = 0, rX = 60, rE = 16, rM = 0, rA = 58, lX = 66, lE = 16, lM = 0, lA = 66, fR = 0.12, fL = -0.16, fRh = 0.06, fLh = 0.1, zeh = 20, stab = -60, flug = 0.55 }, T_STOSS)
local T_LAND = pose({ hoch = -0.52, vor = -0.02, neig = -24, taille = -30, dreh = 10, kopf = 10, folg = 1, rX = -30, rE = 22, rA = 34, lX = 64, lE = 4, lM = 0.2, lA = 10, fR = 0.36, fL = -0.4, fRh = 0, fLh = 0, zeh = 0, sp = 10, stab = -95, flug = 0 }, T_FALL)
local T_KNIEN = pose({ hoch = -0.44, neig = -19, taille = -22, kopf = 24 }, T_LAND) -- blickt aus der Hocke zur Blase hoch
local T_AUF = pose({ hoch = -0.08, vor = 0, neig = 0, taille = 3, dreh = 0, kopf = 17, kipp = 6, folg = 0.5, rX = 24, rE = 48, rA = 12, lX = 10, lE = 22, lA = 16, fR = 0.14, fL = -0.16, sp = 8, stab = -40 }, T_KNIEN)
local T_BLINZ = pose({ taille = 9, kopf = 24, kipp = -6, sch = 0.08, lX = 30, lE = 60 }, T_AUF)
-- Drehung der Huefte in Grad (+ = nach links); Oberkoerper, Arme und Kopf lesen dieselbe Kurve etwas spaeter. Die Fuesse setzen einzeln um, in der Luft drehen sie mit.
local DREHUNG = { { 0.5, 0 }, { 0.68, 118 }, { 0.8, 138 }, { 1.02, 232 }, { 1.2, 316 }, { 1.36, 440 }, { 1.62, 720 }, { 1.9, 985 }, { 2.12, 1066 }, { 2.32, 1080 } }
local SCHRITTE = { L = { { 0.52, 0.64, 0, 125 }, { 0.86, 1, 125, 245 }, { 1.12, 1.24, 245, 370 } }, R = { { 0.6, 0.72, 0, 140 }, { 0.98, 1.12, 140, 330 } } }
local function drehung(t) -- weiche Kurve durch die Stuetzpunkte
	local k = DREHUNG
	if t <= k[1][1] then return 0 end
	for i = 2, #k do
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
	return k[#k][2]
end
local function fussDrehung(liste, t) -- Winkel und Hoehe (0..1) des Fusses
	local w = 0
	for _, s in liste do
		if t < s[1] then break end
		if t < s[2] then
			local x = (t - s[1]) / (s[2] - s[1])
			return s[3] + (s[4] - s[3]) * x * x * (3 - 2 * x), math.sin(x * math.pi)
		end
		w = s[4]
	end
	return w, 0
end

-- DIVINE BREATH (legendaer, Effekte + Kamera in Divine.lua): innehalten, zum Himmel sehen, schweben, Fluegel oeffnen, tiefer Atem, drei Impulse, betrachten, sinken, landen
local D_PUST0 = pose({ taille = -6, neig = -2, vor = 0.04, kopf = 7 }, HOCH)
local D_GUCK = pose({ hoch = -0.04, taille = -4, kopf = 3, kipp = 10, rX = 26, rE = 50, rM = 0.2, rA = 12, lX = 8, lE = 30, lA = 10, stab = -40 }, HOCH) -- schaut dem Samen nach
local D_GUCK2 = pose({ hoch = -0.14, vor = 0.1, neig = -10, taille = -12, kopf = 4, kipp = -6, lX = 30, lE = 62, fR = 0.18, fL = -0.2 }, D_GUCK)
local D_SCHRECK = pose({ hoch = -0.12, vor = -0.14, neig = 6, taille = 10, kopf = 2, kipp = 0, sch = 0.1, rX = 50, rE = 60, rA = 24, lX = 62, lE = 50, lA = 30, fR = 0.12, fL = -0.34, sp = 9, stab = -20 }, D_GUCK)
local D_WANK = pose({ hoch = -0.2, neig = 3, taille = -4, kopf = 14, rX = 30, rE = 24, rA = 62, lX = 26, lE = 20, lA = 74, sp = 13, fR = 0.1, fL = -0.22 }, D_SCHRECK)
local D_STAUNH = pose({ hoch = -0.05, neig = 5, taille = 13, kopf = 30, sch = 0, rX = 14, rE = 22, rA = 20, lX = 10, lE = 24, lA = 26, sp = 7, stab = -70 }, D_SCHRECK)
local D_KNIE = pose({ hoch = -0.46, vor = 0.04, neig = -20, taille = -18, kopf = 30, kipp = 0, sch = 0, rX = 40, rE = 30, rM = 0, rA = 30, lX = 74, lE = 8, lM = 0.3, lA = 8, fR = 0.3, fL = -0.34, fLh = 0.03, zeh = 0, sp = 8, stab = -40 }, D_WANK) -- haelt sich am Ast fest
local D_STEHAUF = pose({ hoch = -0.1, neig = 2, taille = 6, kopf = 12, rX = 14, rE = 22, rA = 26, lX = 10, lE = 20, lA = 36, fR = 0.12, fL = -0.18, sp = 6, stab = -75 }, WARTE)
local D_WEITBLICK = pose({ hoch = -0.02, taille = 13, neig = 3, kopf = 26, kipp = 6, rA = 50, lA = 62, rX = 8, lX = 8 }, D_STEHAUF)
local D_LUFT = pose({ hoch = -0.06, vor = -0.12, neig = 10, taille = 20, kopf = 10, kipp = 0, sch = 0.16, rX = 46, rE = 74, rM = 0.85, rA = 4, lX = 30, lE = 60, lA = 40, fR = 0.2, fL = -0.22, stab = 2 }, D_STEHAUF)
local D_BLAS1 = pose({ hoch = -0.1, vor = 0.06, neig = -4, taille = -4, kopf = 6, sch = 0.06, rX = 48, rE = 44, lX = -20, lE = 34, lA = 34, stab = -4 }, D_LUFT)
local D_BLAS2 = pose({ hoch = -0.16, vor = 0.16, neig = -11, taille = -15, kopf = 10, sch = 0, rX = 52, rE = 36, lX = -44, lE = 24, lA = 40, stab = -8 }, D_BLAS1)
local D_STOSS = pose({ vor = 0.2, neig = -15, taille = -17, kopf = 14, rX = 62, rE = 14, rM = 0.5, lX = -58, lE = 10, lA = 46, fR = 0.3, fL = -0.34, stab = -24 }, D_BLAS2)
local D_STURM = pose({ hoch = -0.16, vor = -0.04, neig = -6, taille = -6, kopf = -4, rX = 34, rE = 40, rM = 0.2, rA = 30, lX = 96, lE = 74, lM = 0.75, lA = 6, stab = -60 }, D_STOSS) -- Arm vors Gesicht
local D_STAUN = pose({ hoch = -0.02, vor = -0.04, neig = 2, taille = 8, kopf = 15, kipp = 5, rX = 14, rE = 26, rM = 0, rA = 30, lX = 12, lE = 24, lM = 0, lA = 36, fR = 0.1, fL = -0.14, stab = -70 }, D_STEHAUF)
local D_STEH = pose({ hoch = -0.03, taille = 4, kopf = 6, dreh = 0, kipp = -9, rX = 24, rE = 52, rM = 0.2, rA = 6, lX = 6, lE = 18, lA = 10, stab = -28 }, WARTE)

-- Dauer der Abschnitte in Sekunden: heben, luft (Ausholen), pusten, reaktion, los (Kamera folgt der Blase)
local ZEIT = {
	schwach = { 0.25, 0.25, 0.6, 0.5, 0.4 },
	normal = { 0.35, 0.4, 1.1, 0.5, 0.6 },
	max = { 0.4, 0.8, 1.75, 0.55, 0.45 },
	schnell = { 0.15, 0.2, 0.55, 0.2, 0.4 },
}
-- Der Abschuss: Luft holen und zuruecklehnen, anspannen, ein letzter kraeftiger Stoss, Rueckstoss. Baut auf der Stellung E auf (Fuesse bleiben dort), st = Staerke
-- Genau bei "los" beginnt der Flug der Blase (gleiche Zeiten wie FlugAbschuss).
local function abschussPosen(E, st, haende) -- haende: beide Haende am Stab (MAX)
	local AUSH = pose({ hoch = E.hoch - 0.06, vor = E.vor - 0.1, neig = 6 + 2 * st, taille = 15 + 4 * st, dreh = if haende then 0 else -9, kopf = 9, kipp = 0, blick = 0, folg = 0, sch = 0.08, schv = 0, zeh = 0, flug = 0, rX = 50, rE = 60, rM = 0.9, rA = 0, lX = -34, lE = 40, lM = 0, lA = 24, fRh = 0, fLh = 0, stab = 4 }, E)
	local SPANN = pose({ hoch = E.hoch - 0.1 - 0.05 * st, vor = E.vor - 0.13 - 0.03 * st, neig = 8 + 3 * st, taille = 19 + 6 * st, kopf = 12, sch = 0.2, rE = 66, lX = -46, lE = 64, lA = 32, stab = 8 }, AUSH)
	local STOSS2 = pose({ hoch = E.hoch - 0.05, vor = E.vor + 0.12 + 0.07 * st, neig = -8 - 4 * st, taille = -15 - 7 * st, dreh = if haende then 0 else 9, kopf = 9, sch = 0, schv = 0.12, rX = 46, rE = 24, lX = -62, lE = 12, lA = 32, stab = -8 }, AUSH)
	local RUECK = pose({ hoch = E.hoch - 0.1, vor = E.vor - 0.14 - 0.12 * st, neig = 7 + 6 * st, taille = 9 + 7 * st, dreh = -5, kopf = 6, sch = 0.05, schv = 0, rX = 88, rE = 14, rM = 0.5, lX = 48, lE = 28, lA = 44, fRh = 0.12 * st, stab = -30 }, AUSH)
	local FERTIG = pose({ hoch = E.hoch, vor = E.vor - 0.08, neig = 0, taille = 5, dreh = 0, kopf = 13, sch = 0, schv = 0, rX = 56, rE = 28, rM = 0.3, lX = 6, lE = 20, lA = 14, fRh = 0, stab = -25 }, AUSH)
	if haende then
		for _, p in { AUSH, SPANN, STOSS2 } do p.lX, p.lE, p.lM, p.lA = p.rX - 8, p.rE + 8, 1, 0 end
	end
	return AUSH, SPANN, STOSS2, RUECK, FERTIG
end
-- haengt den Abschuss an einen Ablauf an: los = Zeitpunkt, lade = Dauer des Energieaufbaus, danach = weitere Bilder { Zeit nach dem Abschuss, Pose, Art }
local function mitAbschuss(l, los, lade, E, st, danach, haende)
	local k = {}
	for _, b in l.bilder do if b[1] <= los - lade then table.insert(k, b) end end
	local A1, A2, A3, A4, A5 = abschussPosen(E, st, haende)
	table.insert(k, { los - lade * 0.45, A1 })
	table.insert(k, { los - lade * 0.15, A2 })
	table.insert(k, { los, A2 })
	table.insert(k, { los + 0.07, A3, "raus" })
	table.insert(k, { los + 0.12, A3 })
	table.insert(k, { los + 0.26, A4, "raus" })
	table.insert(k, { los + 0.36, A4 })
	local schluss = los + 1.4
	if danach then for _, b in danach do table.insert(k, { los + b[1], b[2], b[3] }) end
	else
		table.insert(k, { los + 0.75, A5 })
		table.insert(k, { schluss, A5 })
	end
	schluss = k[#k][1]
	table.insert(k, { schluss + 0.4, WARTE })
	l.bilder, l.lade, l.abschuss, l.ende, l.schluss = k, lade, los, los, schluss + 0.4
	return l
end
-- Gibt Zeiten und Schluesselbilder { Zeit, Pose, Art } zurueck; Art: "weich" (Standard), "raus" (schnell los, sanft an), "rein"
local function ablauf(zone, schnell)
	if zone == "overcharge" then -- feste Zeiten, passend zu Overcharge.lua und zur Tonspur
		local l = mitAbschuss({ art = "overcharge", luft = 0.08, pust = 0.08, loesen = 2, flug = 3.2, ende = 3.65, bilder = {
			{ 0, WARTE }, { 0.07, HOCH }, { 0.13, N_PUST }, { 0.15, N_PUST }, { 0.21, O_SCHRECK, "raus" }, { 0.29, O_HAND }, { 0.35, O_HAND }, { 0.39, O_SCHLAG, "raus" }, { 0.44, O_SCHLAG },
			{ 0.54, O_MUEH1 }, { 0.58, O_MUEH1 }, { 0.62, O_P1, "raus" }, { 0.75, O_MUEH2 }, { 0.8, O_MUEH2 }, { 0.84, O_P2, "raus" }, { 0.97, O_MUEH3 }, { 1.02, O_MUEH3 }, { 1.07, O_P3, "raus" },
			{ 1.2, O_WANK1 }, { 1.31, O_KNIE1, "rein" }, { 1.44, O_WANK2 }, { 1.55, O_KNIE2, "rein" }, { 1.68, O_WANK3 }, { 1.75, O_WANK3 }, { 1.86, O_KRIT }, { 2, O_KRIT },
			{ 2.07, O_BUMM, "raus" }, { 2.38, O_HALT }, { 2.49, O_R1, "raus" }, { 2.6, O_R2 }, { 2.68, O_R2 }, { 2.77, O_R3 }, { 2.86, O_R4 }, { 2.97, O_HOCKE }, { 3.03, O_HOCKE }, { 3.08, O_ZUCK, "raus" }, { 3.2, O_ENDE }, { 3.3, O_ENDE } } }, 3.95, 0.55, O_ENDE, 1)
		for _, b in l.bilder do b[1] = FlugDaten.overEcht(b[1]) end -- gedehnter Ablauf, siehe FlugDaten.DEHNUNG
		for _, n in { "luft", "pust", "loesen", "flug", "ende", "abschuss", "schluss" } do l[n] = FlugDaten.overEcht(l[n]) end
		return l
	end
	if zone == "cosmic" then -- feste Zeiten, passend zu Cosmic.lua und zur Tonspur
		local l = mitAbschuss({ art = "cosmic", luft = 0.08, pust = 0.1, loesen = 3.4, flug = 5, ende = 5.45, bilder = {
			{ 0, WARTE }, { 0.07, HOCH }, { 0.14, N_PUST }, { 0.22, N_PUST }, { 0.36, C_NEIG }, { 0.58, C_NEIG }, { 0.82, C_WEICH }, { 0.92, C_WEICH }, { 1.1, C_HAND }, { 1.32, C_HAND }, { 1.52, C_STEMM }, { 1.86, C_STEMM }, { 2.12, C_ZUG }, { 2.38, C_HEB },
			{ 2.62, C_SCHWEB }, { 2.98, C_WEIT }, { 3.1, C_WEIT }, { 3.28, C_ATEM }, { 3.4, C_ATEM }, { 3.47, C_KNALL, "raus" }, { 3.8, C_KNALL }, { 4.12, C_WUNDER }, { 4.3, C_WUNDER }, { 4.66, C_BLICK }, { 4.86, C_LAND, "rein" }, { 5.05, C_STEH } } }, 5.75, 0.55, C_STEH, 0.95)
		for _, b in l.bilder do b[1] = FlugDaten.cosmicEcht(b[1]) end -- gedehnter Ablauf, siehe FlugDaten.DEHNUNG_COSMIC
		for _, n in { "luft", "pust", "loesen", "flug", "ende", "abschuss", "schluss" } do l[n] = FlugDaten.cosmicEcht(l[n]) end
		return l
	end
	if zone == "tornado" then -- feste Zeiten, passend zu Tornado.lua und zur Tonspur
		return mitAbschuss({ art = "tornado", luft = 0.08, pust = 0.1, loesen = 3.4, flug = 4, ende = 4.45, bilder = {
			{ 0, WARTE }, { 0.07, HOCH }, { 0.13, N_PUST }, { 0.2, N_PUST }, { 0.31, T_LINKS }, { 0.45, T_RECHTS }, { 0.52, T_HUCH, "raus" }, { 0.72, T_SUCH }, { 1.1, T_SUCH }, { 1.26, T_KIPP }, { 1.46, T_SOG1 }, { 1.72, T_SOG2 }, { 1.98, T_SOG3 },
			{ 2.26, T_AUGE }, { 2.48, T_OFFEN }, { 2.6, T_OFFEN }, { 2.76, T_ANSATZ }, { 3.05, T_VOLL }, { 3.1, T_VOLL }, { 3.18, T_STOSS, "raus" }, { 3.46, T_STOSS }, { 3.6, T_FALL }, { 3.72, T_LAND, "rein" }, { 3.82, T_KNIEN }, { 3.98, T_AUF }, { 4.04, T_BLINZ, "raus" }, { 4.2, T_AUF } } }, 4.75, 0.55, T_AUF, 0.9)
	end
	if zone == "divine" then -- feste Zeiten in echten Sekunden, passend zu Divine.T und zur Tonspur
		return mitAbschuss({ art = "divine", luft = 0.1, pust = 7.9, loesen = 9.3, flug = 12, ende = 12.45, bilder = {
			{ 0, WARTE }, { 0.14, HOCH }, { 0.26, D_PUST0 }, { 0.4, D_PUST0 }, { 0.75, D_GUCK }, { 1.5, D_GUCK2 }, { 1.95, D_GUCK2 }, { 2.05, D_SCHRECK, "raus" }, { 2.6, D_SCHRECK }, { 2.9, D_SCHRECK }, { 3.02, D_WANK, "raus" }, { 3.6, D_STAUNH },
			{ 3.78, D_WANK, "raus" }, { 4.15, D_KNIE }, { 5.5, D_KNIE }, { 6, D_KNIE }, { 6.06, D_STEHAUF }, { 6.7, D_WEITBLICK }, { 7.15, D_WEITBLICK }, { 7.72, D_LUFT }, { 7.84, D_LUFT }, { 7.98, D_BLAS1, "raus" }, { 9.16, D_BLAS2 }, { 9.24, D_BLAS2 },
			{ 9.34, D_STOSS, "raus" }, { 9.62, D_STOSS }, { 9.95, D_STURM }, { 10.34, D_STURM }, { 10.36, D_STAUN }, { 11.3, D_STAUN }, { 11.75, D_STEH }, { 12, D_STEH } } }, 12.7, 0.6, D_STEH, 1.2)
	end
	local art = if zone == "max" then "max" elseif schnell then "schnell" elseif zone == "schwach" then "schwach" else "normal"
	local z = ZEIT[art]
	local a, b = z[1], z[1] + z[2]
	local l = b + z[3] -- Blase ist fertig aufgepustet
	local lade = if art == "schnell" then 0.34 else 0.55
	local los = l + lade -- Abschuss
	local k, danach
	if art == "max" then
		k = { { 0, WARTE }, { a, M_HOCH }, { b - 0.1, M_LADEN }, { b, M_LADEN }, { b + 0.22, M_PUST, "raus" }, { l, M_PUST } }
		danach = { { 0.7, M_JUBEL }, { 1.5, M_JUBEL } }
	elseif zone == "schwach" then
		local h = (l - b) / 4
		k = { { 0, WARTE }, { a, HOCH }, { b, S_AUS }, { b + h, S_HUST, "raus" }, { b + 2 * h, S_LUFT }, { b + 3 * h, S_HUST, "raus" }, { l, S_LUFT } }
		danach = { { 0.8, S_TRAURIG }, { 1.5, S_TRAURIG } }
	else
		k = { { 0, WARTE }, { a, HOCH }, { b, AUS }, { b + 0.18, PUST, "raus" }, { l, PUST } }
		if zone == "perfekt" and art == "normal" then
			danach = { { 0.52, J_DUCK }, { 0.64, J_HOCH, "raus" }, { 0.78, J_LAND, "rein" }, { 1.4, J_LAND } }
		elseif zone == "perfekt" then
			danach = { { 0.6, J_LAND }, { 1.2, J_LAND } }
		else
			danach = { { 0.6, STAND }, { 1.2, STAND } }
		end
	end
	-- voll = fertig aufgepustet; loesen, flug und ende fallen mit dem Abschuss zusammen
	return mitAbschuss({ art = art, luft = a, pust = b, voll = l, loesen = los, flug = los, bilder = k }, los, lade, if art == "max" then M_PUST else pose({ taille = 0, neig = 0, vor = 0, hoch = -0.06 }, PUST), if art == "max" then 1 elseif zone == "schwach" then 0.2 else 0.5, danach, art == "max")
end
P.ablauf = ablauf

local KURVE = {
	weich = function(x) return x * x * (3 - 2 * x) end,
	raus = function(x) return 1 - (1 - x) ^ 3 end,
	rein = function(x) return x * x end,
}
local function lesen(bilder, t)
	local n = #bilder
	if t >= bilder[n][1] then return table.clone(bilder[n][2]) end
	for i = 2, n do
		local b1 = bilder[i]
		if t < b1[1] then
			local b0 = bilder[i - 1]
			local x = KURVE[b1[3] or "weich"](math.clamp((t - b0[1]) / math.max(b1[1] - b0[1], 1e-3), 0, 1))
			local p = {}
			for k, v in b0[2] do p[k] = v + (b1[2][k] - v) * x end
			return p
		end
	end
end

-- ---------- Figur ----------
local TEILE = { -- Gelenkname -> Koerperteil, in dem es liegt
	Root = "LowerTorso", Waist = "UpperTorso", Neck = "Head",
	RightShoulder = "RightUpperArm", RightElbow = "RightLowerArm", LeftShoulder = "LeftUpperArm", LeftElbow = "LeftLowerArm",
	RightHip = "RightUpperLeg", RightKnee = "RightLowerLeg", RightAnkle = "RightFoot", LeftHip = "LeftUpperLeg", LeftKnee = "LeftLowerLeg", LeftAnkle = "LeftFoot",
}
local function gelenkIn(teil, name)
	local j = teil and teil:FindFirstChild(name)
	if j and (j:IsA("Motor6D") or j:IsA("AnimationConstraint")) then return j end
	return nil
end
local function punkt(char, teil, name)
	local t = char:FindFirstChild(teil)
	local a = t and t:FindFirstChild(name)
	return a and a:IsA("Attachment") and a.Position or nil
end

function P.neu(char)
	local hrp = char:FindFirstChild("HumanoidRootPart")
	if not hrp then return nil end
	local self = setmetatable({ char = char, hrp = hrp, g = {}, w = 0, soll = 1, t0 = os.clock(), phase = math.random() * 6 }, P)
	self.r15 = char:FindFirstChild("UpperTorso") ~= nil
	if self.r15 then
		for name, teil in TEILE do self.g[name] = gelenkIn(char:FindFirstChild(teil), name) end
		-- Beinmasse aus den Rig-Punkten (passt sich jeder Avatar-Groesse an)
		self.bein = {}
		for _, s in { "Right", "Left" } do
			local wurzel, huefte = punkt(char, "LowerTorso", "RootRigAttachment"), punkt(char, "LowerTorso", s .. "HipRigAttachment")
			local o1, o2 = punkt(char, s .. "UpperLeg", s .. "HipRigAttachment"), punkt(char, s .. "UpperLeg", s .. "KneeRigAttachment")
			local u1, u2 = punkt(char, s .. "LowerLeg", s .. "KneeRigAttachment"), punkt(char, s .. "LowerLeg", s .. "AnkleRigAttachment")
			if wurzel and huefte and o1 and o2 and u1 and u2 then
				self.bein[s] = { h = huefte - wurzel, l1 = (o1 - o2).Magnitude, l2 = (u1 - u2).Magnitude }
			end
		end
		local s1, s2 = punkt(char, "RightUpperArm", "RightShoulderRigAttachment"), punkt(char, "RightUpperArm", "RightElbowRigAttachment")
		local e1, e2 = punkt(char, "RightLowerArm", "RightElbowRigAttachment"), punkt(char, "RightLowerArm", "RightWristRigAttachment")
		local schulter = punkt(char, "UpperTorso", "RightShoulderRigAttachment")
		local arm = if s1 and s2 and e1 and e2 then (s1 - s2).Magnitude + (e1 - e2).Magnitude else 1.6
		self.arm = arm
		self.mitte = math.deg(math.asin(math.clamp((if schulter then math.abs(schulter.X) else 1) / arm, 0, 0.8))) -- so weit dreht der Arm, bis die Hand vor der Koerpermitte ist
	else
		local torso = char:FindFirstChild("Torso")
		self.g.RightShoulder, self.g.LeftShoulder = gelenkIn(torso, "Right Shoulder"), gelenkIn(torso, "Left Shoulder")
	end
	local hand = char:FindFirstChild("RightHand") or char:FindFirstChild("Right Arm")
	self.stab, self.film, self.ringMitte = stabBauen()
	if hand then
		self.stab:PivotTo(hand.CFrame)
		local w = Instance.new("Weld")
		w.Part0, w.Part1 = hand, self.stab.PrimaryPart
		w.Parent = self.stab.PrimaryPart
		self.weld, self.hand = w, hand
	end
	self.stab.Parent = workspace
	self.verb = RunService.PreSimulation:Connect(function(dt) self:schritt(dt) end)
	return self
end

function P:spielen(zone, schnell)
	local a = ablauf(zone, schnell)
	a.start = os.clock()
	self.lauf = a
	return a
end

function P:setzen(name, cf)
	local j = self.g[name]
	if j then j.Transform = if self.w >= 1 then cf else j.Transform:Lerp(cf, self.w) end
end

function P:beinSetzen(s, seite, rumpf, wurzelPos, vorn, hoch, sp, zeh, fuss, flug) -- fuss = Drehung des Fusses gegen die Huefte (nur bei der ganzen Drehung)
	local b = self.bein[s]
	if not b then return end
	local l1, l2 = b.l1, b.l2
	local huefte = wurzelPos + rumpf:VectorToWorldSpace(b.h)
	-- Knoechel-Ziel: unter der ruhenden Huefte, um vorn/hoch verschoben (vorn = -Z)
	local ziel = Vector3.new(huefte.X, b.h.Y - (l1 + l2) * (1 - hoch - (flug or 0)), b.h.Z - vorn * (l1 + l2))
	local ab, vor = huefte.Y - ziel.Y, -(ziel.Z - huefte.Z)
	local dreh = CFrame.identity
	if fuss then -- Fuss steht auf einem Kreis um die Koerpermitte, das Bein spreizt sich dorthin
		dreh = CFrame.Angles(0, fuss, 0)
		local v = dreh * Vector3.new(b.h.X + seite * math.tan(sp) * ab, ziel.Y, ziel.Z) - huefte
		ab, vor, sp = -v.Y, -v.Z, math.atan2(v.X, -v.Y) * seite
	end
	ab /= math.cos(sp)
	local dist = math.clamp(math.sqrt(ab * ab + vor * vor), math.abs(l1 - l2) + 0.05, (l1 + l2) * 0.999)
	local richt = math.atan2(vor, ab)
	local oben = richt + math.acos(math.clamp((l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist), -1, 1))
	local unten = richt - math.acos(math.clamp((l2 * l2 + dist * dist - l1 * l1) / (2 * l2 * dist), -1, 1))
	local quer = CFrame.Angles(0, 0, sp * seite)
	local o, u = quer * CFrame.Angles(oben, 0, 0), quer * CFrame.Angles(unten, 0, 0)
	self:setzen(s .. "Hip", rumpf:Inverse() * o)
	self:setzen(s .. "Knee", CFrame.Angles(unten - oben, 0, 0))
	self:setzen(s .. "Ankle", u:Inverse() * dreh * CFrame.Angles(rad(-(zeh or 0)), 0, 0)) -- Fuss bleibt flach (ausser beim Schweben)
end

function P:schritt(dt)
	if not self.hrp.Parent or not self.char.Parent then self:weg() return end
	local ein = if self.soll > 0 then dt / 0.25 else -dt / 0.2
	self.w = math.clamp(self.w + ein, 0, 1)
	if self.soll == 0 and self.w <= 0 then self:weg() return end
	local jetzt = os.clock()
	local p
	local ganz -- ganze Drehung (Tornado): Winkel von Huefte, Brust, Armen, Kopf und Fuessen
	if self.lauf then
		local t = jetzt - self.lauf.start
		p = lesen(self.lauf.bilder, t)
		if self.lauf.art == "max" and t > self.lauf.luft and t < self.lauf.loesen then -- MAX: Zittern vor Anstrengung
			local z = math.sin(jetzt * 55) * math.clamp((t - self.lauf.luft) / 0.6, 0, 1)
			p.taille += z * 0.9
			p.rX += z * 1.3
			p.lX += z * 1.3
		end
		if self.lauf.art == "overcharge" then
			local z = math.clamp((t - 0.45) / 1.3, 0, 1) ^ 1.3 -- Zittern unter der Ladung, steht vor dem Knall fast still
			if t > 1.8 then z = if t < 2 then 0.12 elseif t < 2.45 then 0.5 * math.exp(-(t - 2) * 7) else 0 end
			p.taille += math.noise(jetzt * 31, 1) * 3.4 * z
			p.dreh += math.noise(jetzt * 34, 2) * 4 * z
			p.kopf += math.noise(jetzt * 29, 3) * 5 * z
			p.lX += math.noise(jetzt * 37, 4) * 9 * z
			p.rX += math.noise(jetzt * 36, 5) * 5 * z
			p.sch += math.noise(jetzt * 40, 6) * 0.03 * z
			local hand = if t > 0.45 and t < 1.15 then 1 elseif t > 1.76 and t < 2 then 0.8 else 0 -- Haende zittern staerker als der Rest
			p.lE += math.sin(jetzt * 88) * 7 * hand
			p.rE += math.sin(jetzt * 97) * 3 * hand
		end
		if self.lauf.art == "cosmic" then
			if t > 1.45 and t < 2.35 then -- gegen den Sog: Arme zittern
				local z = (t - 1.45) / 0.9
				p.taille += math.noise(jetzt * 30, 1) * 3 * z
				p.lX += math.noise(jetzt * 34, 4) * 8 * z
				p.rX += math.noise(jetzt * 33, 5) * 7 * z
			end
			local s = math.clamp((t - 2.3) / 0.4, 0, 1) * (1 - math.clamp((t - 4.6) / 0.2, 0, 1)) -- schwerelos: langsames Wiegen, Beine schwingen nach
			p.flug += math.sin(t * 2.4) * 0.02 * s
			p.fR += math.sin(t * 2.4 - 0.9) * 0.05 * s
			p.fL += math.sin(t * 2.1 - 1.6) * 0.05 * s
		end
		if self.lauf.art == "divine" then
			local z = math.clamp((t - 3.7) / 0.3, 0, 1) * (1 - math.clamp((t - 5.9) / 0.1, 0, 1)) -- der Ast reisst die Figur hoch
				+ 0.6 * math.clamp((t - 7.3) / 0.4, 0, 1) * (if t < 9.3 then 1 else 0) -- der lange Atem spannt den ganzen Koerper
				+ 0.9 * math.clamp((t - 9.9) / 0.15, 0, 1) * (if t < 10.35 then 1 else 0) -- im Blueten-Sturm
			p.taille += math.noise(jetzt * 21, 1) * 3 * z
			p.rX += math.noise(jetzt * 25, 4) * 5 * z
			p.lX += math.noise(jetzt * 24, 5) * 5 * z
			p.kopf += math.noise(jetzt * 19, 3) * 3 * z
			if t > 6.1 and t < 7.3 then p.neig += math.sin(t * 3) * 1.4 p.lA += math.sin(t * 3.6) * 6 p.rA += math.sin(t * 3.3 + 1) * 5 end -- balanciert auf dem Ast
		end
		if self.lauf.art == "tornado" then
			local wind = math.clamp((t - 0.95) / 0.7, 0, 1) * (1 - math.clamp((t - 2.05) / 0.2, 0, 1)) -- der Wind reisst an Armen und Beinen
			p.rX += math.sin(t * 19) * 10 * wind
			p.lX += math.sin(t * 17 + 2) * 11 * wind
			p.rE += (math.sin(t * 23 + 1) + 1) * 9 * wind
			p.lE += (math.sin(t * 21 + 3) + 1) * 9 * wind
			p.fR += math.sin(t * 16 + 1) * 0.09 * wind * math.min(1, p.flug * 3)
			p.fL += math.sin(t * 14 + 4) * 0.1 * wind * math.min(1, p.flug * 3)
			if t > 2.2 and t < 3.05 then p.fL += math.sin(t * 3) * 0.04 end
			if t < 2.32 then
				ganz = { h = drehung(t), b = drehung(t - 0.045), a = drehung(t - 0.075), k = drehung(t - 0.095) }
				ganz.fR, ganz.hR = fussDrehung(SCHRITTE.R, t)
				ganz.fL, ganz.hL = fussDrehung(SCHRITTE.L, t)
				p.fRh += ganz.hR * 0.15
				p.fLh += ganz.hL * 0.15
				local luft = math.clamp((t - 1.2) / 0.16, 0, 1) -- Fuesse haben keinen Halt mehr
				ganz.fR += (ganz.h - ganz.fR) * luft
				ganz.fL += (ganz.h - ganz.fL) * luft
			end
		end
		if t > self.lauf.schluss then self.lauf = nil end
	else
		p = table.clone(WARTE)
	end
	-- Atmen + Wippen (beim Ablauf fast aus)
	local ruhe = if self.lauf then (if self.lauf.art == "overcharge" or self.lauf.art == "cosmic" or self.lauf.art == "tornado" or self.lauf.art == "divine" then 0 else 0.25) else 1
	local s1, s2 = math.sin(jetzt * 2.6 + self.phase), math.sin(jetzt * 1.3 + self.phase)
	p.hoch += (s1 - 1) * 0.012 * ruhe
	p.taille += s1 * 1.2 * ruhe
	p.dreh += s2 * 4 * ruhe
	p.kopf -= s1 * 1.5 * ruhe
	p.rX += s1 * 2 * ruhe
	p.stab += s2 * 5 * ruhe
	p.lX += s2 * 3 * ruhe

	if self.r15 then
		local b = self.bein.Right
		local lang = if b then b.l1 + b.l2 else 2
		self.hub = p.flug * lang * self.w -- so hoch schwebt die Figur gerade (Studs), lesen die Effekte
		local rumpf = CFrame.Angles(rad(p.neig), 0, 0)
		local pos = Vector3.new(0, (p.hoch + p.flug - (1 - math.cos(rad(p.sp)))) * lang, -p.vor * lang)
		if ganz then pos += Vector3.new((ganz.hL - ganz.hR) * 0.07 * lang, 0, 0) end -- Gewicht auf das Standbein
		local gier = if ganz then CFrame.Angles(0, rad(ganz.h), 0) else CFrame.identity
		self:setzen("Root", gier * CFrame.new(pos) * rumpf)
		self:beinSetzen("Right", 1, rumpf, pos, p.fR, p.fRh, rad(p.sp), p.zeh, ganz and rad(ganz.fR - ganz.h), p.flug)
		self:beinSetzen("Left", -1, rumpf, pos, p.fL, p.fLh, rad(p.sp), p.zeh, ganz and rad(ganz.fL - ganz.h), p.flug)
		local brust, arme, blick = 0, 0, 0
		if ganz then brust, arme, blick = ganz.b - ganz.h, ganz.a - ganz.b, ganz.k - ganz.b end -- Nachziehen
		self:setzen("Waist", CFrame.Angles(rad(p.taille), rad(p.dreh + brust), 0))
		-- Kopf schaut geradeaus: Drehung des Oberkoerpers und Neigung zum Teil ausgleichen
		self:setzen("Neck", CFrame.Angles(rad(p.kopf - (p.taille + p.neig) * 0.45), rad(-p.dreh * 0.8 + p.blick + blick), rad(p.kipp)))
		-- Arme: Neigung des Rumpfs herausrechnen, damit die Hand vor dem Gesicht bleibt
		local k = -(p.taille + p.neig) * 0.6
		local heb = CFrame.new(0, p.sch * self.arm, -p.schv * self.arm)
		self:setzen("RightShoulder", heb * CFrame.Angles(0, rad(p.rM * self.mitte - p.dreh * (1 - p.folg) + arme), rad(p.rA)) * CFrame.Angles(rad(p.rX + k), 0, 0))
		self:setzen("LeftShoulder", heb * CFrame.Angles(0, rad(-p.lM * self.mitte - p.dreh * (1 - p.folg) + arme), rad(-p.lA)) * CFrame.Angles(rad(p.lX + k), 0, 0))
		self:setzen("RightElbow", CFrame.Angles(rad(p.rE), 0, 0))
		self:setzen("LeftElbow", CFrame.Angles(rad(p.lE), 0, 0))
	else
		self:setzen("RightShoulder", CFrame.Angles(0, 0, rad(p.rX + p.rE * 0.5)))
		self:setzen("LeftShoulder", CFrame.Angles(0, 0, rad(-p.lX - p.lE * 0.5)))
	end
	if self.weld then -- Stab behaelt seine Richtung, egal wie die Hand steht
		local griff = if self.r15 then self.hand.Position else (self.hand.CFrame * CFrame.new(0, -0.9, 0)).Position
		local ziel = CFrame.new(griff) * self.hrp.CFrame.Rotation * CFrame.Angles(0, rad(if ganz then ganz.a + p.dreh * p.folg else p.dreh * p.folg), 0) * CFrame.Angles(rad(p.stab), 0, 0)
		self.weld.C0 = self.hand.CFrame:ToObjectSpace(ziel)
	end
end

function P:loslassen() self.soll = 0 end -- weich zurueck in die normale Haltung, raeumt sich selbst auf

function P:weg()
	if self.tot then return end
	self.tot = true
	self.verb:Disconnect()
	for _, j in self.g do j.Transform = CFrame.identity end
	self.stab:Destroy()
end

return P
