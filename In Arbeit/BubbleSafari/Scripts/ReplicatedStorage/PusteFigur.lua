-- Bubble Safari: Puste-Figur (ModuleScript). Bewegt eine ganze Spielfigur beim Seifenblasen-Pusten: Wartepose, Ausholen, Pusten, Rueckstoss, Reaktion.
-- Laeuft nur lokal: Client.client.lua fuer die eigene Figur, PusteFiguren.client.lua fuer die Mitspieler.
-- Gelenke per Transform in PreSimulation (nach dem Animator), geht mit Motor6D und mit den neuen AnimationConstraint-Gelenken.
-- Beine: Fuesse haben feste Ziele am Boden, Huefte und Knie werden dazu berechnet (kein Rutschen, kein Schweben). R6: nur die Arme.
--   local fig = PusteFigur.neu(char)          -- Wartepose mit Stab
--   local t = fig:spielen("max", false)       -- t.pust / t.loesen / t.ende in Sekunden ab t.start (os.clock)
--   fig.ringMitte, fig.film                   -- Teile des Stabs
--   fig:weg()
local RunService = game:GetService("RunService")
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

-- OVERCHARGE (selten, Effekte + Kamera in Overcharge.lua): zucken, anspannen, tief einatmen, Stillstand, Entladung, Rueckstoss mit zwei Schritten
local O_BEREIT = pose({ taille = 5, rE = 55, hoch = -0.05, rM = 0.8 }, HOCH)
local O_ZUCK = pose({ hoch = -0.1, taille = -9, neig = -2, kopf = 3, sch = 0.13, schv = 0.05, rX = 56, rE = 78, lX = 26, lE = 72, lA = 14, sp = 8, stab = 4 }, HOCH)
local O_SPANN = pose({ hoch = -0.13, taille = 4, neig = 1, kopf = 11, sch = 0.15, rX = 50, rE = 66, rM = 0.7, rA = 10, lX = -12, lE = 52, lA = 30, sp = 14, fR = 0.12, fL = -0.12, stab = 2 }, HOCH)
local O_LUFT = pose({ hoch = -0.25, vor = -0.17, neig = 9, taille = 20, kopf = 20, sch = 0.12, schv = -0.13, rX = 26, rE = 84, rA = 12, lX = -58, lE = 58, lA = 36, fR = 0.2, fL = -0.18, stab = -14 }, O_SPANN)
local O_KRIT = pose({ hoch = -0.28, vor = -0.2, neig = 11, taille = 23, sch = 0.17, lX = -66, lE = 72, lA = 40, rE = 90 }, O_LUFT)
local O_BUMM = pose({ hoch = -0.17, vor = 0.24, neig = -15, taille = -27, kopf = 6, sch = 0.02, schv = 0.16, rX = 46, rE = 22, rM = 0.8, rA = 4, lX = -78, lE = 12, lA = 32, fR = 0.34, fL = -0.4, stab = -10 }, O_SPANN)
local O_HALT = pose({ hoch = -0.14, vor = 0.2, neig = -12, taille = -21, kopf = 10, lX = -66 }, O_BUMM)
local O_R1 = pose({ hoch = -0.1, vor = -0.28, neig = 20, taille = 18, kopf = -8, sch = 0.08, schv = 0, rX = 138, rE = 16, rM = 0, rA = 30, lX = 88, lE = 14, lA = 48, fR = -0.14, fRh = 0.3, fL = -0.34, stab = -30 }, O_SPANN)
local O_R2 = pose({ hoch = -0.19, vor = -0.44, neig = 23, taille = 14, dreh = 12, fR = -0.6, fRh = 0, fL = -0.36, rX = 82, rA = 62, lA = 52, lX = 150 }, O_R1)
local O_R3 = pose({ hoch = -0.13, vor = -0.58, neig = 13, taille = 5, dreh = -12, fR = -0.6, fL = -0.62, fLh = 0.27, rX = 125, rA = 34, lA = 66, lX = 46 }, O_R2)
local O_R4 = pose({ hoch = -0.18, vor = -0.56, neig = -8, taille = -15, dreh = -5, kopf = 8, fR = -0.5, fL = -0.86, fLh = 0, rX = 62, rE = 24, rA = 48, lA = 58, lX = -34 }, O_R3)
local O_AUF = pose({ hoch = -0.07, vor = -0.52, neig = 1, taille = 3, dreh = 0, kopf = 5, sch = 0, rX = 34, rE = 58, rM = 0.6, rA = 4, lX = 34, lE = 62, lM = 0.6, lA = 0, sp = 8, fR = -0.42, fL = -0.66, stab = -20 }, O_R4)

-- COSMIC BUBBLE (sehr selten, Effekte + Kamera in Cosmic.lua): stutzen, staunen, tief einatmen, schweben, anspannen, pusten, betrachten, landen
local C_STAUN = pose({ hoch = -0.05, vor = 0.03, taille = -7, neig = -2, kopf = -9, rX = 34, rE = 58, rM = 0.45, rA = 8, lX = 12, lE = 34, lA = 9, stab = -14 }, HOCH)
local C_LUFT = pose({ hoch = 0.02, vor = -0.02, neig = 3, taille = 13, kopf = 17, sch = 0.08, schv = -0.06, rX = 12, rE = 24, rM = 0, rA = 26, lX = 14, lE = 26, lA = 48, sp = 6, stab = -105, fR = 0.05, fL = -0.05 }, HOCH)
local C_SCHWEB = pose({ hoch = 0.36, neig = 5, taille = 15, kopf = 20, sch = 0.1, rX = 8, rE = 16, rA = 34, lX = 10, lE = 18, lA = 66, fR = 0.05, fL = -0.16, fRh = 0.42, fLh = 0.36, zeh = 38 }, C_LUFT)
local C_SPANN = pose({ hoch = 0.4, neig = 8, taille = 20, kopf = 12, sch = 0.17, schv = -0.08, rX = 16, rE = 40, rA = 32, lX = 24, lE = 66, lA = 56, fR = 0.14, fL = -0.1, fRh = 0.52, fLh = 0.44, zeh = 30 }, C_SCHWEB)
local C_PUST = pose({ hoch = 0.32, vor = 0.14, neig = -15, taille = -20, kopf = 12, sch = 0.03, schv = 0.12, rX = -28, rE = 16, rA = 30, lX = -46, lE = 14, lA = 42, stab = -125, fR = 0.02, fL = -0.42, fRh = 0.4, fLh = 0.4, zeh = 42 }, C_SCHWEB)
local C_BLICK = pose({ hoch = 0.33, vor = 0, neig = 1, taille = 5, kopf = 20, sch = 0, schv = 0, rX = 20, rE = 20, rA = 24, lX = 32, lE = 24, lA = 38, fR = 0.04, fL = -0.14, fRh = 0.38, fLh = 0.33, zeh = 40 }, C_SCHWEB)
local C_LAND = pose({ hoch = -0.2, neig = -5, taille = -7, kopf = 14, rX = 26, rE = 34, rA = 26, lX = 20, lE = 30, lA = 34, stab = -70, fR = 0.1, fL = -0.1, fRh = 0, fLh = 0, zeh = 0, sp = 8 }, C_BLICK)
local C_STEH = pose({ hoch = -0.04, taille = 2, kopf = 12, rX = 26, rE = 54, rM = 0.2, rA = 6, lX = 6, lE = 18, lA = 10, stab = -26 }, WARTE)

-- BUBBLE TORNADO (selten, Effekte + Kamera in Tornado.lua): leicht pusten, neugierig gucken, Schwung holen, ganze Drehung, im Auge stehen, einsammeln, Schlussimpuls, stolze Pose
local T_HOCH = pose({ rX = 48, rE = 52, taille = 4, kopf = 4 }, HOCH)
local T_PUST = pose({ taille = -9, neig = -3, vor = 0.05, kopf = 8, lX = -10 }, T_HOCH)
local T_GUCK = pose({ hoch = -0.05, taille = -5, kopf = 4, kipp = 15, rX = 30, rE = 46, rM = 0.2, rA = 14, lX = 10, lE = 40, lA = 14, stab = -45 }, HOCH)
local T_STAUN = pose({ kipp = -9, kopf = 14, taille = 3, rA = 24, lA = 30, folg = 0.5 }, T_GUCK)
local T_SCHWUNG = pose({ hoch = -0.23, vor = -0.02, neig = -5, taille = -9, dreh = -36, kopf = 4, kipp = 0, folg = 1, rX = 14, rE = 34, rM = 0, rA = 52, lX = 34, lE = 42, lM = 0.2, lA = 46, fR = 0.17, fL = -0.13, sp = 11, stab = -62, sch = 0.03 }, HOCH)
local T_DREH = pose({ hoch = -0.13, neig = 4, taille = 5, dreh = 12, kopf = 3, rX = 10, rE = 12, rA = 80, lX = 4, lE = 14, lA = 82, fR = 0.06, fL = -0.04, sp = 9, stab = -78, sch = 0.05 }, T_SCHWUNG)
local T_DREH2 = pose({ hoch = -0.17, dreh = 6, rA = 86, lA = 88 }, T_DREH)
local T_AUGE = pose({ hoch = -0.12, vor = -0.06, neig = 6, taille = 14, dreh = 0, kopf = 13, rX = 16, rE = 12, rA = 74, lX = 12, lE = 14, lA = 78, fR = 0.24, fL = -0.2, sp = 12, stab = -50, sch = 0.03 }, T_DREH)
local T_MUND = pose({ hoch = -0.1, vor = -0.05, neig = 4, taille = 12, dreh = 0, kopf = 6, folg = 0, rX = 50, rE = 60, rM = 0.8, rA = 4, lX = 44, lE = 66, lM = 0.8, lA = 2, fR = 0.2, fL = -0.2, sp = 10, stab = 2, sch = 0.05, kipp = 0 }, HOCH)
local T_HALT = pose({ hoch = -0.18, vor = -0.1, neig = 8, taille = 16, rX = 46, lX = 40, sch = 0.1 }, T_MUND)
local T_DRUCK = pose({ hoch = -0.25, vor = -0.12, neig = 9, taille = 19, rE = 84, lE = 90, sch = 0.14 }, T_HALT)
local T_STOSS = pose({ hoch = -0.12, vor = 0.18, neig = -12, taille = -15, kopf = 8, rX = 66, rE = 8, rM = 0.35, rA = 12, lX = 74, lE = 8, lM = 0.25, lA = 16, fR = 0.3, fL = -0.32, stab = -25, sch = 0, schv = 0.12 }, T_MUND)
local T_STOLZ = pose({ hoch = -0.03, vor = 0, neig = 2, taille = 8, dreh = 8, kopf = 12, kipp = 5, folg = 1, rX = 150, rE = 14, rM = 0, rA = 16, lX = -14, lE = 82, lA = 46, fR = 0.1, fL = -0.1, sp = 10, stab = 4, sch = 0, schv = 0 }, T_STOSS)
-- Drehung der Huefte in Grad (+ = nach links); Oberkoerper, Arme und Kopf lesen dieselbe Kurve etwas spaeter. Die Fuesse setzen einzeln um.
local DREHUNG = { { 0.45, 0 }, { 0.86, -36 }, { 1, -40 }, { 1.2, 62 }, { 1.4, 188 }, { 1.6, 296 }, { 1.78, 352 }, { 1.92, 367 }, { 2.12, 360 } }
local SCHRITTE = { L = { { 1.03, 1.2, 0, 130 }, { 1.4, 1.56, 130, 300 }, { 1.72, 1.86, 300, 360 } }, R = { { 1.2, 1.38, 0, 215 }, { 1.56, 1.74, 215, 360 } } }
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
	return 360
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
local D_GUCK = pose({ hoch = -0.04, taille = -4, kopf = 3, kipp = 14, rX = 26, rE = 50, rM = 0.2, rA = 12, lX = 8, lE = 30, lA = 10, stab = -40 }, HOCH)
local D_HIMMEL = pose({ hoch = 0.01, neig = 3, taille = 11, kopf = 34, kipp = 0, rX = 8, rE = 22, rM = 0, rA = 16, lX = 6, lE = 20, lA = 18, stab = -95, sp = 5 }, D_GUCK)
local D_HEB = pose({ hoch = 0, neig = 4, taille = 14, kopf = 24, sch = 0.05, schv = -0.08, rX = 4, rE = 16, rA = 40, lX = 2, lE = 16, lA = 42, fR = 0.05, fL = -0.1, fRh = 0.02, fLh = 0.1, zeh = 42, sp = 4, stab = -105, flug = 0.9 }, D_HIMMEL)
local D_SCHWEB = pose({ taille = 13, kopf = 20, rA = 58, lA = 60, flug = 1.85 }, D_HEB)
local D_EIN = pose({ neig = -4, taille = -8, kopf = 4, sch = 0.08, schv = 0.1, rA = 26, rX = 22, rE = 46, lA = 28, lX = 22, lE = 48, fRh = 0.12, fLh = 0.2, flug = 1.78 }, D_SCHWEB)
local D_BREIT = pose({ neig = 7, taille = 20, kopf = 22, sch = 0.05, schv = -0.14, rA = 88, rX = 2, rE = 6, lA = 90, lX = 2, lE = 6, fRh = 0.01, fLh = 0.07, flug = 1.98 }, D_SCHWEB)
local D_WEIT = pose({ taille = 14, kopf = 18, rA = 74, lA = 76, rE = 12, lE = 12, flug = 1.9 }, D_BREIT)
local D_MUND = pose({ neig = 4, taille = 11, kopf = 8, sch = 0.05, schv = 0, rX = 50, rE = 60, rM = 0.8, rA = 4, lX = 44, lE = 64, lM = 0.8, lA = 2, stab = 2 }, D_WEIT)
local D_LUFT = pose({ neig = 9, taille = 21, kopf = 14, sch = 0.14, schv = -0.06, rX = 46, rE = 78, lX = 40, lE = 82, fRh = 0.1, fLh = 0.18, flug = 1.98 }, D_MUND)
local D_IMP1 = pose({ vor = 0.08, neig = -5, taille = -6, kopf = 8, sch = 0.04, schv = 0.06, rX = 50, rE = 44, lX = 46, lE = 48, stab = -8, fRh = 0.04, fLh = 0.1 }, D_LUFT)
local D_IMP2 = pose({ vor = 0.14, neig = -10, taille = -11, rE = 30, lE = 34, stab = -14 }, D_IMP1)
local D_IMP3 = pose({ vor = 0.2, neig = -16, taille = -17, kopf = 14, schv = 0.14, rX = 64, rE = 6, rM = 0.35, rA = 16, lX = 70, lE = 6, lM = 0.2, lA = 24, stab = -28, fR = -0.1, fL = -0.34, fRh = 0.08, fLh = 0.14, zeh = 48 }, D_IMP2)
local D_STAUN = pose({ vor = 0, neig = 3, taille = 9, kopf = 14, kipp = 4, sch = 0, schv = 0, rX = 16, rE = 18, rM = 0, rA = 44, lX = 14, lE = 20, lM = 0, lA = 50, stab = -80, flug = 1.85 }, D_SCHWEB)
local D_SINK = pose({ taille = 5, rA = 36, lA = 42, fR = 0.1, fL = -0.12, fRh = 0.05, fLh = 0.12, zeh = 30, kipp = 0, flug = 0.45 }, D_STAUN)
local D_LAND = pose({ hoch = -0.21, neig = -5, taille = -8, kopf = 12, rX = 24, rE = 34, rA = 26, lX = 18, lE = 30, lA = 32, fRh = 0, fLh = 0, zeh = 0, sp = 8, stab = -68, flug = 0 }, D_SINK)
local D_STEH = pose({ hoch = -0.03, taille = 4, kopf = 6, dreh = 0, kipp = -9, rX = 24, rE = 52, rM = 0.2, rA = 6, lX = 6, lE = 18, lA = 10, stab = -28 }, WARTE)

-- Dauer der Abschnitte in Sekunden: heben, luft (Ausholen), pusten, reaktion, los (Kamera folgt der Blase)
local ZEIT = {
	schwach = { 0.25, 0.25, 0.6, 0.5, 0.4 },
	normal = { 0.35, 0.4, 1.1, 0.5, 0.6 },
	max = { 0.4, 0.8, 1.75, 0.55, 0.45 },
	schnell = { 0.15, 0.2, 0.55, 0.2, 0.4 },
}
-- Gibt Zeiten und Schluesselbilder { Zeit, Pose, Art } zurueck; Art: "weich" (Standard), "raus" (schnell los, sanft an), "rein"
local function ablauf(zone, schnell)
	if zone == "overcharge" then -- feste Zeiten, passend zu Overcharge.lua und zur Tonspur
		return { art = "overcharge", luft = 0.4, pust = 1.1, loesen = 1.45, flug = 2.8, ende = 3.25, bilder = {
			{ 0, WARTE }, { 0.16, O_BEREIT }, { 0.23, O_ZUCK, "raus" }, { 0.4, O_SPANN }, { 0.48, O_SPANN }, { 1.1, O_LUFT }, { 1.37, O_KRIT }, { 1.45, O_KRIT },
			{ 1.54, O_BUMM, "raus" }, { 1.9, O_HALT }, { 2.0, O_R1, "raus" }, { 2.12, O_R2 }, { 2.22, O_R3 }, { 2.36, O_R4 }, { 2.62, O_AUF }, { 2.95, O_AUF }, { 3.3, WARTE } } }
	end
	if zone == "cosmic" then -- feste Zeiten, passend zu Cosmic.lua und zur Tonspur
		return { art = "cosmic", luft = 0.55, pust = 2.5, loesen = 2.5, flug = 4.5, ende = 4.95, bilder = {
			{ 0, WARTE }, { 0.2, HOCH }, { 0.4, C_STAUN }, { 0.58, C_STAUN }, { 1.2, C_LUFT }, { 1.65, C_SCHWEB }, { 2.12, C_SPANN }, { 2.5, C_SPANN },
			{ 2.6, C_PUST, "raus" }, { 3.0, C_PUST }, { 3.45, C_BLICK }, { 3.95, C_BLICK }, { 4.17, C_LAND, "rein" }, { 4.45, C_STEH }, { 4.7, C_STEH }, { 5.05, WARTE } } }
	end
	if zone == "tornado" then -- feste Zeiten, passend zu Tornado.lua und zur Tonspur
		return { art = "tornado", luft = 0.1, pust = 0.12, loesen = 2.98, flug = 3.5, ende = 3.95, bilder = {
			{ 0, WARTE }, { 0.09, T_HOCH }, { 0.16, T_PUST, "raus" }, { 0.22, T_PUST }, { 0.34, T_GUCK }, { 0.42, T_GUCK }, { 0.56, T_STAUN }, { 0.88, T_SCHWUNG }, { 1, T_SCHWUNG }, { 1.2, T_DREH }, { 1.62, T_DREH2 },
			{ 1.86, T_AUGE }, { 2.24, T_AUGE }, { 2.42, T_MUND }, { 2.88, T_HALT }, { 2.96, T_DRUCK }, { 2.98, T_DRUCK }, { 3.06, T_STOSS, "raus" }, { 3.18, T_STOSS }, { 3.42, T_STOLZ }, { 3.95, T_STOLZ }, { 4.3, WARTE } } }
	end
	if zone == "divine" then -- feste Zeiten, passend zu Divine.lua und zur Tonspur
		return { art = "divine", luft = 0.1, pust = 3.7, loesen = 4.55, flug = 6, ende = 6.45, bilder = {
			{ 0, WARTE }, { 0.12, HOCH }, { 0.2, D_PUST0 }, { 0.36, D_GUCK }, { 0.6, D_GUCK }, { 1.0, D_HIMMEL }, { 1.35, D_HIMMEL }, { 1.8, D_HEB }, { 2.2, D_SCHWEB }, { 2.45, D_SCHWEB }, { 2.78, D_EIN }, { 2.92, D_BREIT, "raus" }, { 3.18, D_WEIT },
			{ 3.45, D_MUND }, { 3.85, D_LUFT }, { 4.0, D_LUFT }, { 4.09, D_IMP1, "raus" }, { 4.26, D_IMP1 }, { 4.34, D_IMP2, "raus" }, { 4.53, D_IMP2 }, { 4.62, D_IMP3, "raus" }, { 4.8, D_IMP3 }, { 5.08, D_STAUN }, { 5.38, D_STAUN },
			{ 5.7, D_SINK, "rein" }, { 5.8, D_LAND }, { 5.98, D_STEH }, { 6.45, D_STEH }, { 6.8, WARTE } } }
	end
	local art = if zone == "max" then "max" elseif schnell then "schnell" elseif zone == "schwach" then "schwach" else "normal"
	local z = ZEIT[art]
	local a, b = z[1], z[1] + z[2]
	local l = b + z[3] -- Blase loest sich
	local e = l + z[4]
	local ende = e + z[5]
	local k
	if art == "max" then
		k = { { 0, WARTE }, { a, M_HOCH }, { b - 0.1, M_LADEN }, { b, M_LADEN }, { b + 0.22, M_PUST, "raus" }, { l - 0.05, M_PUST }, { l + 0.14, M_STOSS, "raus" }, { l + 0.42, M_JUBEL }, { ende, M_JUBEL }, { ende + 0.35, WARTE } }
	elseif zone == "schwach" then
		local h = (l - b) / 4
		k = { { 0, WARTE }, { a, HOCH }, { b, S_AUS }, { b + h, S_HUST, "raus" }, { b + 2 * h, S_LUFT }, { b + 3 * h, S_HUST, "raus" }, { l, S_LUFT }, { l + (e - l) * 0.7, S_TRAURIG }, { ende, S_TRAURIG }, { ende + 0.35, WARTE } }
	else
		k = { { 0, WARTE }, { a, HOCH }, { b, AUS }, { b + 0.18, PUST, "raus" }, { l - 0.02, PUST }, { l + 0.1, STOSS, "raus" }, { l + 0.24, STAND } }
		if zone == "perfekt" and art == "normal" then
			for _, x in { { l + 0.3, J_DUCK }, { l + 0.42, J_HOCH, "raus" }, { l + 0.56, J_LAND, "rein" }, { ende, J_LAND } } do table.insert(k, x) end
		elseif zone == "perfekt" then
			table.insert(k, { l + 0.36, J_LAND })
			table.insert(k, { ende, J_LAND })
		else
			table.insert(k, { ende, STAND })
		end
		table.insert(k, { ende + 0.35, WARTE })
	end
	return { art = art, luft = a, pust = b, loesen = l, flug = e, ende = ende, bilder = k }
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
	local ein = if self.soll > self.w then dt / 0.25 else -dt / 0.2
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
		if self.lauf.art == "overcharge" and t > 0.45 and t < 1.37 then -- Zittern unter der Ladung, steht vor dem Knall still
			local z = math.clamp((t - 0.45) / 0.92, 0, 1) ^ 1.6
			p.taille += math.noise(jetzt * 31, 1) * 3.4 * z
			p.dreh += math.noise(jetzt * 34, 2) * 4 * z
			p.kopf += math.noise(jetzt * 29, 3) * 5 * z
			p.lX += math.noise(jetzt * 37, 4) * 9 * z
			p.rX += math.noise(jetzt * 36, 5) * 5 * z
			p.sch += math.noise(jetzt * 40, 6) * 0.03 * z
		end
		if self.lauf.art == "cosmic" then
			if t > 1.5 and t < 2.12 then -- anspannen: feines Zittern, vor dem Urknall ganz still
				local z = (t - 1.5) / 0.62
				p.taille += math.noise(jetzt * 30, 1) * 2.4 * z
				p.lX += math.noise(jetzt * 34, 4) * 5 * z
				p.rX += math.noise(jetzt * 33, 5) * 4 * z
			end
			if t > 3 and t < 4 then p.hoch += math.sin((t - 3) * math.pi * 2) * 0.02 end -- sanftes Schweben
		end
		if self.lauf.art == "divine" then
			local s = math.clamp((t - 1.8) / 0.4, 0, 1) * (1 - math.clamp((t - 5.2) / 0.3, 0, 1)) -- schwerelos: Koerper wiegt sich, Beine schwingen nach
			p.flug += math.sin(t * 2.6) * 0.035 * s
			p.fR += math.sin(t * 2.6 - 0.9) * 0.05 * s
			p.fL += math.sin(t * 2.2 - 1.6) * 0.06 * s
			p.zeh += math.sin(t * 2.6 - 1.3) * 5 * s
			if t > 3.3 and t < 3.85 then -- der Atem spannt den ganzen Koerper
				local z = (t - 3.3) / 0.55
				p.taille += math.noise(jetzt * 27, 1) * 2 * z
				p.rX += math.noise(jetzt * 31, 4) * 3 * z
				p.lX += math.noise(jetzt * 30, 5) * 3 * z
			end
		end
		if self.lauf.art == "tornado" then
			if t > 2.3 and t < 2.93 then -- die Blase zieht: leichtes Zittern
				local z = (t - 2.3) / 0.63
				p.taille += math.noise(jetzt * 28, 1) * 2.6 * z
				p.rX += math.noise(jetzt * 32, 4) * 4 * z
				p.lX += math.noise(jetzt * 33, 5) * 4 * z
			end
			if t < 2.4 then
				ganz = { h = drehung(t), b = drehung(t - 0.055), a = drehung(t - 0.085), k = drehung(t - 0.12) }
				ganz.fR, ganz.hR = fussDrehung(SCHRITTE.R, t)
				ganz.fL, ganz.hL = fussDrehung(SCHRITTE.L, t)
				p.fRh += ganz.hR * 0.15
				p.fLh += ganz.hL * 0.15
			end
		end
		if t > self.lauf.ende + 0.35 then self.lauf = nil end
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
		self:setzen("Neck", CFrame.Angles(rad(p.kopf - (p.taille + p.neig) * 0.45), rad(-p.dreh * 0.8 + blick), rad(p.kipp)))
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
