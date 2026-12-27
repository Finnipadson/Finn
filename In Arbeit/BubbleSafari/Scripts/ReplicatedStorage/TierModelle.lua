-- Bubble Safari: Block-Tiere per Skript bauen (ModuleScript in ReplicatedStorage)
-- Vorne = -Z. Pivot = Boden-Mitte. T.bauen(artId, groesse, material, tierId) -> Model (tierId = eigene Groessen-Variation)
local T = {}

local function rgb(r, g, b) return Color3.fromRGB(r, g, b) end
local V = Vector3.new
local WEISS, SCHWARZ, ROSA = rgb(250, 250, 250), rgb(25, 25, 30), rgb(255, 150, 170)

-- Spezifikationen: koerper/kopf = Groessen, bein = Beinlaenge, extras: {an, g, p, f, m, form, t, neon}
local S = {}

S.Wiesenhase = {
	koerper = V(1.6, 1.4, 2.2), kopf = V(1.5, 1.4, 1.3), farbe = rgb(235, 230, 220), bein = 0.5, dicke = 0.45,
	extras = {
		{ an = "kopf", g = V(0.35, 1.5, 0.25), p = V(-0.4, 1.35, 0.15) },
		{ an = "kopf", g = V(0.35, 1.5, 0.25), p = V(0.4, 1.35, 0.15) },
		{ an = "kopf", g = V(0.18, 1.1, 0.05), p = V(-0.4, 1.35, 0.0), f = ROSA },
		{ an = "kopf", g = V(0.18, 1.1, 0.05), p = V(0.4, 1.35, 0.0), f = ROSA },
		{ an = "kopf", g = V(0.6, 0.6, 0.1), p = V(0.62, 1.55, -0.05), f = WEISS },
		{ an = "kopf", g = V(0.25, 0.25, 0.12), p = V(0.62, 1.55, -0.12), f = rgb(255, 210, 40) },
		{ an = "kopf", g = V(0.3, 0.2, 0.1), p = V(0, -0.25, -0.7), f = ROSA },
		{ an = "koerper", g = V(0.7, 0.7, 0.7), p = V(0, 0.3, 1.2), f = WEISS, form = "Ball" },
	},
}

S.Bluetenlamm = {
	koerper = V(2.2, 1.9, 2.8), kopf = V(1.3, 1.4, 1.2), farbe = rgb(248, 246, 240), kopfFarbe = rgb(70, 60, 60),
	beinFarbe = rgb(70, 60, 60), bein = 0.9, dicke = 0.45,
	extras = {
		{ an = "kopf", g = V(1.35, 0.4, 0.9), p = V(0, 0.75, 0.2), f = rgb(248, 246, 240) },
		{ an = "kopf", g = V(0.6, 0.25, 0.35), p = V(-0.85, 0.3, 0.2) },
		{ an = "kopf", g = V(0.6, 0.25, 0.35), p = V(0.85, 0.3, 0.2) },
		{ an = "kopf", g = V(1.45, 0.15, 1.0), p = V(0, 0.9, 0.05), f = rgb(90, 170, 70) },
		{ an = "kopf", g = V(0.35, 0.3, 0.35), p = V(-0.6, 1.05, -0.3), f = rgb(255, 120, 170) },
		{ an = "kopf", g = V(0.35, 0.3, 0.35), p = V(-0.2, 1.08, -0.42), f = rgb(255, 215, 60) },
		{ an = "kopf", g = V(0.35, 0.3, 0.35), p = V(0.2, 1.08, -0.42), f = rgb(190, 140, 255) },
		{ an = "kopf", g = V(0.35, 0.3, 0.35), p = V(0.6, 1.05, -0.3), f = rgb(255, 120, 170) },
	},
}

S.Blumenigel = {
	koerper = V(2, 1.4, 2.4), kopf = V(1.2, 1.0, 1.0), farbe = rgb(150, 105, 70), kopfFarbe = rgb(205, 170, 130),
	bein = 0.35, dicke = 0.4, kopfY = 0.95,
	extras = {
		{ an = "kopf", g = V(0.45, 0.35, 0.5), p = V(0, -0.15, -0.65), f = rgb(205, 170, 130) },
		{ an = "kopf", g = V(0.2, 0.2, 0.1), p = V(0, -0.05, -0.93), f = SCHWARZ },
	},
}
do -- Blueten statt Stacheln
	local farben = { rgb(255, 120, 170), rgb(255, 215, 60), rgb(190, 140, 255), WEISS }
	local i = 0
	for _, x in { -0.6, 0, 0.6 } do
		for _, z in { -0.7, 0.1, 0.9 } do
			i += 1
			table.insert(S.Blumenigel.extras, { an = "koerper", g = V(0.5, 0.35, 0.5), p = V(x, 0.85, z), f = farben[i % 4 + 1] })
			table.insert(S.Blumenigel.extras, { an = "koerper", g = V(0.2, 0.12, 0.2), p = V(x, 1.06, z), f = rgb(255, 230, 90) })
		end
	end
end

S.Pusteblumenfuchs = {
	skala = 1.25, koerper = V(1.6, 1.5, 2.8), kopf = V(1.6, 1.4, 1.5), farbe = rgb(235, 125, 45),
	beinFarbe = rgb(60, 40, 30), bein = 0.8, dicke = 0.4,
	extras = {
		{ an = "kopf", g = V(0.7, 0.55, 0.6), p = V(0, -0.3, -0.9), f = WEISS },
		{ an = "kopf", g = V(0.25, 0.2, 0.1), p = V(0, -0.1, -1.22), f = SCHWARZ },
		{ an = "kopf", g = V(0.45, 0.7, 0.2), p = V(-0.5, 0.95, 0.2) },
		{ an = "kopf", g = V(0.45, 0.7, 0.2), p = V(0.5, 0.95, 0.2) },
		{ an = "kopf", g = V(0.46, 0.22, 0.22), p = V(-0.5, 1.25, 0.2), f = SCHWARZ },
		{ an = "kopf", g = V(0.46, 0.22, 0.22), p = V(0.5, 1.25, 0.2), f = SCHWARZ },
		{ an = "koerper", g = V(1.2, 1.0, 0.2), p = V(0, -0.1, -1.42), f = WEISS },
		{ an = "koerper", g = V(0.35, 0.35, 1.2), p = V(0, 0.4, 1.9) },
		{ an = "koerper", g = V(2.2, 2.2, 2.2), p = V(0, 1.2, 2.9), f = WEISS, form = "Ball", t = 0.25, neon = true, name = "Flaum" },
	},
	partikel = "flaum",
}

S.Moosmaus = {
	koerper = V(1.2, 1.0, 1.6), kopf = V(1.1, 1.0, 1.0), farbe = rgb(140, 120, 100), bein = 0.3, dicke = 0.3,
	extras = {
		{ an = "kopf", g = V(0.75, 0.75, 0.15), p = V(-0.5, 0.65, 0.2), f = rgb(170, 140, 125) },
		{ an = "kopf", g = V(0.75, 0.75, 0.15), p = V(0.5, 0.65, 0.2), f = rgb(170, 140, 125) },
		{ an = "kopf", g = V(0.45, 0.45, 0.05), p = V(-0.5, 0.65, 0.11), f = ROSA },
		{ an = "kopf", g = V(0.45, 0.45, 0.05), p = V(0.5, 0.65, 0.11), f = ROSA },
		{ an = "kopf", g = V(0.22, 0.18, 0.1), p = V(0, -0.2, -0.55), f = ROSA },
		{ an = "koerper", g = V(1.0, 0.25, 1.3), p = V(0, 0.55, 0.05), f = rgb(90, 160, 60), m = Enum.Material.Grass },
		{ an = "koerper", g = V(0.15, 0.15, 1.4), p = V(0, -0.1, 1.45), f = ROSA },
	},
}

S.Fliegenpilzkroete = {
	koerper = V(2.4, 1.1, 2.0), kopf = V(2.0, 1.0, 1.2), farbe = rgb(120, 145, 75), bein = 0.3, dicke = 0.55,
	kopfY = 1.2, augen = "oben",
	extras = {
		{ an = "kopf", g = V(2.5, 0.55, 2.1), p = V(0, 0.95, 0.4), f = rgb(220, 40, 40) },
		{ an = "kopf", g = V(2.2, 0.15, 1.9), p = V(0, 0.62, 0.4), f = WEISS },
		{ an = "kopf", g = V(0.4, 0.12, 0.4), p = V(-0.6, 1.26, 0.0), f = WEISS },
		{ an = "kopf", g = V(0.4, 0.12, 0.4), p = V(0.7, 1.26, 0.3), f = WEISS },
		{ an = "kopf", g = V(0.4, 0.12, 0.4), p = V(0, 1.26, 1.0), f = WEISS },
		{ an = "kopf", g = V(0.3, 0.12, 0.3), p = V(-0.8, 1.26, 0.95), f = WEISS },
		{ an = "kopf", g = V(1.3, 0.1, 0.05), p = V(0, -0.25, -0.62), f = rgb(60, 70, 40) },
	},
}

S.Pilzhutwaschbaer = {
	koerper = V(1.8, 1.5, 2.6), kopf = V(1.6, 1.4, 1.4), farbe = rgb(125, 125, 130), beinFarbe = rgb(50, 50, 55),
	bein = 0.6, dicke = 0.45,
	extras = {
		{ an = "kopf", g = V(1.62, 0.5, 0.08), p = V(0, 0.12, -0.7), f = rgb(40, 40, 45) },
		{ an = "kopf", g = V(0.6, 0.45, 0.4), p = V(0, -0.3, -0.85), f = rgb(205, 205, 205) },
		{ an = "kopf", g = V(0.22, 0.18, 0.1), p = V(0, -0.15, -1.08), f = SCHWARZ },
		{ an = "kopf", g = V(0.4, 0.4, 0.2), p = V(-0.55, 0.85, 0.25) },
		{ an = "kopf", g = V(0.4, 0.4, 0.2), p = V(0.55, 0.85, 0.25) },
		{ an = "kopf", g = V(0.7, 0.3, 0.7), p = V(0, 0.82, 0.1), f = rgb(235, 220, 190) },
		{ an = "kopf", g = V(1.9, 0.5, 1.7), p = V(0, 1.15, 0.1), f = rgb(150, 95, 60) },
	},
}
for i = 0, 3 do
	table.insert(S.Pilzhutwaschbaer.extras, { an = "koerper", g = V(0.55, 0.55, 0.4), p = V(0, 0.25 + i * 0.12, 1.5 + i * 0.4), f = if i % 2 == 0 then rgb(125, 125, 130) else rgb(40, 40, 45) })
end

S.Moosdachs = {
	skala = 1.25, koerper = V(2.2, 1.4, 3.0), kopf = V(1.6, 1.2, 1.4), farbe = rgb(70, 70, 78), beinFarbe = rgb(40, 40, 45),
	bein = 0.45, dicke = 0.5,
	extras = {
		{ an = "kopf", g = V(0.45, 0.1, 1.42), p = V(0, 0.62, 0), f = WEISS },
		{ an = "kopf", g = V(0.45, 0.9, 0.06), p = V(0, 0.15, -0.72), f = WEISS },
		{ an = "kopf", g = V(0.6, 0.4, 0.5), p = V(0, -0.25, -0.85), f = rgb(120, 120, 125) },
		{ an = "kopf", g = V(0.22, 0.18, 0.1), p = V(0, -0.15, -1.12), f = SCHWARZ },
		{ an = "koerper", g = V(1.9, 0.35, 2.6), p = V(0, 0.85, 0), f = rgb(80, 150, 60), m = Enum.Material.Grass },
	},
}
for _, pos in { V(-0.5, 1.2, -0.6), V(0.6, 1.2, 0.3), V(-0.3, 1.2, 0.9) } do
	table.insert(S.Moosdachs.extras, { an = "koerper", g = V(0.15, 0.45, 0.15), p = pos, f = rgb(235, 230, 210) })
	table.insert(S.Moosdachs.extras, { an = "koerper", g = V(0.55, 0.22, 0.55), p = pos + V(0, 0.3, 0), f = rgb(90, 240, 255), neon = true })
end

S.Seerosenfrosch = {
	koerper = V(1.8, 1.1, 1.8), kopf = V(1.8, 0.9, 1.0), farbe = rgb(85, 175, 75), bein = 0.3, dicke = 0.5,
	kopfY = 1.15, augen = "oben",
	extras = {
		{ an = "koerper", g = V(1.4, 0.6, 0.1), p = V(0, -0.15, -0.91), f = rgb(190, 225, 140) },
		{ an = "kopf", g = V(1.2, 0.1, 0.05), p = V(0, -0.2, -0.52), f = rgb(40, 90, 40) },
		{ an = "kopf", g = V(2.1, 0.15, 2.1), p = V(0, 0.95, 0.2), f = rgb(60, 140, 60) },
		{ an = "kopf", g = V(0.4, 0.35, 0.4), p = V(0.25, 1.15, 0.0), f = rgb(255, 150, 200) },
		{ an = "kopf", g = V(0.4, 0.35, 0.4), p = V(0.65, 1.15, 0.4), f = rgb(255, 150, 200) },
		{ an = "kopf", g = V(0.4, 0.35, 0.4), p = V(0.25, 1.15, 0.4), f = rgb(255, 190, 220) },
		{ an = "kopf", g = V(0.4, 0.35, 0.4), p = V(0.65, 1.15, 0.0), f = rgb(255, 190, 220) },
		{ an = "kopf", g = V(0.25, 0.3, 0.25), p = V(0.45, 1.3, 0.2), f = rgb(255, 220, 60) },
	},
}

S.Schilfente = {
	koerper = V(1.6, 1.3, 2.2), kopf = V(1.1, 1.1, 1.1), farbe = rgb(150, 120, 85), kopfFarbe = rgb(40, 120, 60),
	beinFarbe = rgb(240, 150, 40), beine = 2, bein = 0.6, dicke = 0.25, kopfY = 2.3,
	extras = {
		{ an = "kopf", g = V(0.8, 0.3, 0.6), p = V(0, -0.15, -0.8), f = rgb(245, 200, 40) },
		{ an = "kopf", g = V(1.12, 0.15, 1.12), p = V(0, -0.5, 0), f = WEISS },
		{ an = "koerper", g = V(0.8, 0.4, 0.5), p = V(0, 0.5, 1.2) },
		{ an = "koerper", g = V(0.12, 1.6, 0.12), p = V(-0.3, 1.3, 0.5), f = rgb(110, 160, 60) },
		{ an = "koerper", g = V(0.12, 1.6, 0.12), p = V(0.3, 1.2, 0.7), f = rgb(110, 160, 60) },
		{ an = "koerper", g = V(0.28, 0.55, 0.28), p = V(-0.3, 2.2, 0.5), f = rgb(110, 70, 40) },
		{ an = "koerper", g = V(0.28, 0.55, 0.28), p = V(0.3, 2.1, 0.7), f = rgb(110, 70, 40) },
	},
}

S.Moosschildkroete = {
	koerper = V(1.8, 0.8, 2.2), kopf = V(0.9, 0.8, 0.9), farbe = rgb(150, 170, 100), bein = 0.4, dicke = 0.5,
	kopfY = 0.8, kopfZ = -1.55,
	extras = {
		{ an = "koerper", g = V(2.4, 1.1, 2.6), p = V(0, 0.75, 0), f = rgb(90, 130, 60) },
		{ an = "koerper", g = V(2.5, 0.2, 2.7), p = V(0, 0.25, 0), f = rgb(70, 100, 50) },
		{ an = "koerper", g = V(1.6, 0.3, 1.8), p = V(0, 1.4, 0), f = rgb(110, 170, 70), m = Enum.Material.Grass },
		{ an = "koerper", g = V(0.35, 0.3, 0.35), p = V(0.4, 1.65, -0.3), f = WEISS },
		{ an = "koerper", g = V(0.15, 0.32, 0.15), p = V(0.4, 1.66, -0.3), f = rgb(255, 220, 60) },
	},
}

S.Nebelotter = {
	skala = 1.25, koerper = V(1.4, 1.2, 3.2), kopf = V(1.3, 1.1, 1.2), farbe = rgb(170, 190, 215), bein = 0.4, dicke = 0.4,
	transparenz = 0.12,
	extras = {
		{ an = "kopf", g = V(0.8, 0.5, 0.4), p = V(0, -0.25, -0.75), f = rgb(225, 232, 242) },
		{ an = "kopf", g = V(0.25, 0.2, 0.1), p = V(0, -0.08, -0.98), f = rgb(60, 70, 90) },
		{ an = "kopf", g = V(0.3, 0.3, 0.2), p = V(-0.5, 0.6, 0.2) },
		{ an = "kopf", g = V(0.3, 0.3, 0.2), p = V(0.5, 0.6, 0.2) },
		{ an = "koerper", g = V(0.5, 0.4, 2.0), p = V(0, -0.2, 2.5) },
	},
	partikel = "nebel",
}

-- ===== Phase 2: Episch / Legendaer / Mythisch =====
local GOLDTON, PINK, ROSA2 = rgb(255, 205, 60), rgb(255, 120, 170), rgb(255, 190, 215)

S.Bluetenhirsch = {
	skala = 1.4, koerper = V(1.8, 1.8, 3.2), kopf = V(1.3, 1.4, 1.5), farbe = rgb(190, 130, 80), beinFarbe = rgb(150, 100, 60),
	bein = 1.8, dicke = 0.4,
	extras = {
		{ an = "kopf", g = V(0.8, 0.6, 0.6), p = V(0, -0.3, -0.9), f = rgb(215, 175, 125) },
		{ an = "kopf", g = V(0.25, 0.2, 0.1), p = V(0, -0.12, -1.22), f = SCHWARZ },
		{ an = "kopf", g = V(0.6, 0.3, 0.25), p = V(-0.75, 0.5, 0.2) },
		{ an = "kopf", g = V(0.6, 0.3, 0.25), p = V(0.75, 0.5, 0.2) },
		{ an = "kopf", g = V(0.25, 1.6, 0.25), p = V(-0.45, 1.4, 0.2), f = rgb(120, 85, 55) },
		{ an = "kopf", g = V(0.25, 1.6, 0.25), p = V(0.45, 1.4, 0.2), f = rgb(120, 85, 55) },
		{ an = "kopf", g = V(0.8, 0.22, 0.22), p = V(-0.75, 1.75, 0.2), f = rgb(120, 85, 55) },
		{ an = "kopf", g = V(0.8, 0.22, 0.22), p = V(0.75, 1.75, 0.2), f = rgb(120, 85, 55) },
		{ an = "kopf", g = V(0.55, 0.45, 0.55), p = V(-0.45, 2.25, 0.2), f = PINK },
		{ an = "kopf", g = V(0.55, 0.45, 0.55), p = V(0.45, 2.25, 0.2), f = WEISS },
		{ an = "kopf", g = V(0.5, 0.4, 0.5), p = V(-1.15, 1.85, 0.2), f = WEISS },
		{ an = "kopf", g = V(0.5, 0.4, 0.5), p = V(1.15, 1.85, 0.2), f = PINK },
		{ an = "koerper", g = V(0.35, 0.1, 0.35), p = V(-0.5, 0.91, -0.6), f = WEISS },
		{ an = "koerper", g = V(0.35, 0.1, 0.35), p = V(0.4, 0.91, 0.3), f = WEISS },
		{ an = "koerper", g = V(0.35, 0.1, 0.35), p = V(-0.3, 0.91, 1.0), f = WEISS },
		{ an = "koerper", g = V(0.5, 0.6, 0.3), p = V(0, 0.5, 1.7), f = WEISS },
	},
	partikel = { farbe = ROSA2, groesse = 0.3, rate = 5, auftrieb = -0.6 },
}

S.Rosenpfau = {
	skala = 1.5, koerper = V(1.4, 1.6, 2.0), kopf = V(0.9, 1.0, 1.0), farbe = rgb(40, 110, 200), beinFarbe = rgb(120, 110, 100),
	beine = 2, bein = 1.0, dicke = 0.25, kopfY = 4.0, kopfZ = -1.0,
	extras = {
		{ an = "koerper", g = V(0.6, 1.6, 0.6), p = V(0, 1.4, -0.8), f = rgb(40, 110, 200) },
		{ an = "kopf", g = V(0.3, 0.25, 0.5), p = V(0, -0.15, -0.7), f = rgb(245, 200, 40) },
		{ an = "kopf", g = V(0.12, 0.5, 0.12), p = V(-0.2, 0.75, 0), f = rgb(40, 110, 200) },
		{ an = "kopf", g = V(0.12, 0.5, 0.12), p = V(0, 0.8, 0), f = rgb(40, 110, 200) },
		{ an = "kopf", g = V(0.12, 0.5, 0.12), p = V(0.2, 0.75, 0), f = rgb(40, 110, 200) },
		{ an = "kopf", g = V(0.25, 0.25, 0.25), p = V(0, 1.1, 0), f = GOLDTON, neon = true },
		{ an = "koerper", g = V(0.2, 1.0, 1.5), p = V(-0.8, 0.1, 0), f = rgb(30, 90, 170), name = "Fluegel" },
		{ an = "koerper", g = V(0.2, 1.0, 1.5), p = V(0.8, 0.1, 0), f = rgb(30, 90, 170), name = "Fluegel" },
	},
	partikel = { farbe = GOLDTON, groesse = 0.25, rate = 6 },
	licht = GOLDTON,
}
for i = 0, 8 do -- Rad aus Rosen
	local a = math.rad(-80 + i * 20)
	local x, y = math.sin(a) * 2.4, math.cos(a) * 2.4 + 0.6
	table.insert(S.Rosenpfau.extras, { an = "koerper", g = V(0.9, 1.4, 0.25), p = V(x * 0.9, y - 0.4, 1.6), f = rgb(60, 150, 80) })
	table.insert(S.Rosenpfau.extras, { an = "koerper", g = V(1.0, 1.0, 0.3), p = V(x, y, 1.4), f = if i % 2 == 0 then rgb(220, 40, 80) else PINK })
	table.insert(S.Rosenpfau.extras, { an = "koerper", g = V(0.35, 0.35, 0.1), p = V(x, y, 1.22), f = GOLDTON, neon = true })
end

S.Fruehlingseinhorn = {
	skala = 1.8, koerper = V(1.8, 1.8, 3.0), kopf = V(1.2, 1.4, 1.6), farbe = rgb(250, 248, 255), bein = 1.6, dicke = 0.45,
	extras = {
		{ an = "kopf", g = V(0.8, 0.6, 0.5), p = V(0, -0.35, -0.85), f = rgb(255, 215, 230) },
		{ an = "kopf", g = V(0.25, 1.5, 0.25), p = V(0, 1.2, -0.4), f = GOLDTON, neon = true },
		{ an = "kopf", g = V(0.5, 0.25, 0.3), p = V(-0.45, 0.8, 0.3) },
		{ an = "kopf", g = V(0.5, 0.25, 0.3), p = V(0.45, 0.8, 0.3) },
		{ an = "kopf", g = V(0.5, 0.5, 0.5), p = V(0, 0.8, 0.5), f = PINK },
		{ an = "kopf", g = V(0.5, 0.5, 0.5), p = V(0, 0.55, 0.9), f = rgb(190, 140, 255) },
		{ an = "koerper", g = V(0.5, 0.5, 0.5), p = V(0, 1.05, -1.2), f = rgb(255, 215, 60) },
		{ an = "koerper", g = V(0.5, 0.5, 0.5), p = V(0, 1.05, -0.6), f = rgb(140, 220, 255) },
		{ an = "koerper", g = V(0.6, 1.8, 0.6), p = V(0, 0.1, 1.75), f = PINK },
		{ an = "koerper", g = V(0.5, 0.5, 0.5), p = V(0, -0.6, 1.9), f = rgb(190, 140, 255) },
	},
	partikel = { farbe = rgb(255, 170, 230), groesse = 0.35, rate = 10 },
	licht = rgb(255, 150, 220),
}

S.Glimmereule = {
	skala = 1.2, koerper = V(1.6, 1.8, 1.4), kopf = V(1.6, 1.3, 1.2), farbe = rgb(120, 90, 70), beinFarbe = rgb(230, 180, 60),
	beine = 2, bein = 0.4, dicke = 0.3, kopfY = 2.85, kopfZ = -0.15, schwebt = true,
	extras = {
		{ an = "koerper", g = V(1.1, 1.3, 0.1), p = V(0, -0.1, -0.71), f = rgb(210, 185, 150) },
		{ an = "kopf", g = V(0.3, 0.35, 0.3), p = V(0, -0.3, -0.65), f = rgb(245, 200, 40) },
		{ an = "kopf", g = V(0.35, 0.5, 0.3), p = V(-0.55, 0.85, 0) },
		{ an = "kopf", g = V(0.35, 0.5, 0.3), p = V(0.55, 0.85, 0) },
		{ an = "koerper", g = V(0.3, 1.4, 1.2), p = V(-0.95, 0.1, 0), f = rgb(100, 75, 60), name = "Fluegel" },
		{ an = "koerper", g = V(0.3, 1.4, 1.2), p = V(0.95, 0.1, 0), f = rgb(100, 75, 60), name = "Fluegel" },
		{ an = "koerper", g = V(0.3, 0.3, 0.3), p = V(-0.6, -0.5, -0.6), f = rgb(90, 240, 255), neon = true },
		{ an = "koerper", g = V(0.3, 0.3, 0.3), p = V(0.6, -0.4, -0.6), f = rgb(90, 240, 255), neon = true },
	},
	partikel = { farbe = rgb(120, 240, 255), groesse = 0.2, rate = 6 },
}

S.Pilzkoenigbaer = {
	skala = 1.7, koerper = V(2.6, 2.2, 3.2), kopf = V(2.0, 1.8, 1.6), farbe = rgb(110, 75, 50), bein = 0.9, dicke = 0.8,
	extras = {
		{ an = "kopf", g = V(0.9, 0.7, 0.6), p = V(0, -0.4, -0.95), f = rgb(170, 130, 90) },
		{ an = "kopf", g = V(0.35, 0.25, 0.1), p = V(0, -0.2, -1.3), f = SCHWARZ },
		{ an = "kopf", g = V(0.6, 0.6, 0.3), p = V(-0.85, 0.85, 0.2) },
		{ an = "kopf", g = V(0.6, 0.6, 0.3), p = V(0.85, 0.85, 0.2) },
		{ an = "kopf", g = V(0.9, 0.5, 0.9), p = V(0, 1.1, 0.1), f = rgb(235, 225, 200) },
		{ an = "kopf", g = V(2.6, 0.8, 2.4), p = V(0, 1.6, 0.1), f = rgb(210, 45, 45) },
		{ an = "kopf", g = V(0.5, 0.12, 0.5), p = V(-0.6, 2.05, -0.3), f = WEISS },
		{ an = "kopf", g = V(0.5, 0.12, 0.5), p = V(0.7, 2.05, 0.5), f = WEISS },
		{ an = "kopf", g = V(0.4, 0.12, 0.4), p = V(0, 2.05, -0.8), f = WEISS },
		{ an = "kopf", g = V(0.3, 0.5, 0.3), p = V(-1.1, 2.2, 0.1), f = GOLDTON, neon = true },
		{ an = "kopf", g = V(0.3, 0.5, 0.3), p = V(1.1, 2.2, 0.1), f = GOLDTON, neon = true },
		{ an = "kopf", g = V(0.3, 0.5, 0.3), p = V(0, 2.2, -1.0), f = GOLDTON, neon = true },
		{ an = "koerper", g = V(1.8, 1.2, 0.1), p = V(0, -0.2, -1.61), f = rgb(170, 130, 90) },
	},
	partikel = { farbe = rgb(255, 170, 80), groesse = 0.25, rate = 6 },
	licht = rgb(255, 190, 110),
}

S.Wurzelgeistelch = {
	skala = 2.0, koerper = V(2.0, 2.0, 3.4), kopf = V(1.4, 1.6, 1.8), farbe = rgb(70, 95, 65), beinFarbe = rgb(90, 65, 45),
	bein = 2.0, dicke = 0.5, transparenz = 0.08,
	extras = {
		{ an = "kopf", g = V(0.9, 0.7, 0.7), p = V(0, -0.4, -1.05), f = rgb(110, 130, 95) },
		{ an = "kopf", g = V(2.4, 0.3, 0.9), p = V(-1.5, 1.2, 0.2), f = rgb(95, 70, 45) },
		{ an = "kopf", g = V(2.4, 0.3, 0.9), p = V(1.5, 1.2, 0.2), f = rgb(95, 70, 45) },
		{ an = "kopf", g = V(0.25, 0.9, 0.25), p = V(-2.3, 1.7, 0.2), f = rgb(95, 70, 45) },
		{ an = "kopf", g = V(0.25, 0.9, 0.25), p = V(-1.5, 1.7, 0.4), f = rgb(95, 70, 45) },
		{ an = "kopf", g = V(0.25, 0.9, 0.25), p = V(2.3, 1.7, 0.2), f = rgb(95, 70, 45) },
		{ an = "kopf", g = V(0.25, 0.9, 0.25), p = V(1.5, 1.7, 0.4), f = rgb(95, 70, 45) },
		{ an = "koerper", g = V(1.8, 0.4, 3.0), p = V(0, 1.15, 0), f = rgb(90, 160, 70), m = Enum.Material.Grass },
		{ an = "koerper", g = V(0.4, 0.4, 0.4), p = V(-0.5, 1.5, -0.8), f = rgb(120, 255, 200), neon = true },
		{ an = "koerper", g = V(0.4, 0.4, 0.4), p = V(0.5, 1.5, 0.6), f = rgb(120, 255, 200), neon = true },
		{ an = "koerper", g = V(0.4, 0.8, 0.4), p = V(0, 0.4, 1.9) },
	},
	partikel = { farbe = rgb(130, 255, 200), groesse = 0.35, rate = 10 },
	licht = rgb(120, 255, 190),
}

S.Seerosenkrokodil = {
	skala = 1.3, koerper = V(2.0, 1.0, 4.0), kopf = V(1.6, 0.8, 2.2), farbe = rgb(70, 125, 60), bein = 0.4, dicke = 0.6,
	kopfY = 0.95, kopfZ = -3.0, augen = "oben",
	extras = {
		{ an = "kopf", g = V(1.5, 0.15, 0.1), p = V(0, -0.35, -1.1), f = WEISS },
		{ an = "kopf", g = V(1.9, 0.15, 1.9), p = V(0, 0.95, 0.5), f = rgb(60, 150, 70) },
		{ an = "kopf", g = V(0.5, 0.4, 0.5), p = V(0.3, 1.15, 0.4), f = PINK },
		{ an = "kopf", g = V(0.25, 0.3, 0.25), p = V(0.3, 1.3, 0.4), f = rgb(255, 220, 60) },
		{ an = "koerper", g = V(1.0, 0.7, 2.6), p = V(0, -0.1, 3.2) },
		{ an = "koerper", g = V(0.5, 0.3, 0.5), p = V(0, 0.6, -1.2), f = rgb(45, 90, 40) },
		{ an = "koerper", g = V(0.5, 0.3, 0.5), p = V(0, 0.6, 0), f = rgb(45, 90, 40) },
		{ an = "koerper", g = V(0.5, 0.3, 0.5), p = V(0, 0.6, 1.2), f = rgb(45, 90, 40) },
		{ an = "koerper", g = V(1.6, 0.1, 3.6), p = V(0, -0.51, 0), f = rgb(200, 210, 150) },
	},
	partikel = { farbe = rgb(255, 180, 220), groesse = 0.25, rate = 4, auftrieb = -0.4 },
}

S.Irrlichtreiher = {
	skala = 1.6, koerper = V(1.2, 1.4, 2.0), kopf = V(0.7, 0.7, 0.9), farbe = rgb(200, 210, 225), beinFarbe = rgb(230, 180, 60),
	beine = 2, bein = 2.0, dicke = 0.2, kopfY = 5.3, kopfZ = -1.0,
	extras = {
		{ an = "koerper", g = V(0.4, 2.2, 0.4), p = V(0, 1.6, -0.85) },
		{ an = "kopf", g = V(0.25, 0.25, 1.4), p = V(0, -0.05, -1.1), f = rgb(245, 200, 40) },
		{ an = "kopf", g = V(0.15, 0.15, 0.9), p = V(0, 0.25, 0.8), f = rgb(60, 70, 90) },
		{ an = "kopf", g = V(0.6, 0.6, 0.6), p = V(0, -0.05, -2.0), f = rgb(160, 255, 255), neon = true, form = "Ball" },
		{ an = "koerper", g = V(0.2, 1.0, 1.8), p = V(-0.7, 0.1, 0.1), f = rgb(170, 185, 210), name = "Fluegel" },
		{ an = "koerper", g = V(0.2, 1.0, 1.8), p = V(0.7, 0.1, 0.1), f = rgb(170, 185, 210), name = "Fluegel" },
		{ an = "koerper", g = V(0.5, 0.5, 0.5), p = V(-1.4, 1.6, 0.6), f = rgb(160, 255, 255), neon = true, form = "Ball" },
		{ an = "koerper", g = V(0.4, 0.4, 0.4), p = V(1.3, 2.2, -0.4), f = rgb(160, 255, 255), neon = true, form = "Ball" },
	},
	partikel = { farbe = rgb(160, 255, 255), groesse = 0.3, rate = 8 },
	licht = rgb(150, 255, 255),
}

S.Nebelschlange = {
	skala = 1.8, koerper = V(1.2, 1.0, 1.6), kopf = V(1.3, 1.0, 1.5), farbe = rgb(190, 180, 235), beine = 0, bein = 0,
	kopfY = 1.5, kopfZ = -1.3, transparenz = 0.3,
	extras = {
		{ an = "kopf", g = V(0.12, 0.08, 0.7), p = V(0, -0.35, -1.0), f = rgb(230, 60, 90), t = 0 },
		{ an = "koerper", g = V(0.9, 1.0, 0.9), p = V(0, 0.5, -0.6) },
	},
	partikel = { farbe = rgb(200, 190, 255), groesse = 1.2, rate = 8, auftrieb = 0.3 },
	licht = rgb(190, 160, 255),
}
for i = 1, 7 do -- Koerper-Segmente im Zickzack
	local g = 1.1 - i * 0.08
	table.insert(S.Nebelschlange.extras, { an = "koerper", g = V(g, g * 0.9, 1.2), p = V(math.sin(i * 1.1) * 0.7, -0.5 + g * 0.45, 0.6 + i * 1.05) })
end

-- ===== Biome 4-6 (Konzepte/tiere-v2-wueste/schnee/kristall.webp) =====
-- blick = "boese": schraege Augenbrauen + farbige Augen (augenFarbe), Coolness steigt mit der Seltenheit
local SAND, SANDHELL, SANDDUNKEL = rgb(225, 175, 100), rgb(245, 230, 200), rgb(110, 70, 45)
local GELBAUGE = rgb(255, 205, 40)
local EIS, EISNEON = rgb(185, 230, 255), rgb(140, 225, 255)
local VIOLETT, CYAN = rgb(180, 110, 255), rgb(80, 235, 255)

S.Fennek = {
	skala = 1.1, koerper = V(1.4, 1.2, 2.2), kopf = V(1.4, 1.2, 1.2), farbe = SAND, beinFarbe = SANDDUNKEL, bein = 0.6, dicke = 0.35,
	blick = "boese", augenFarbe = GELBAUGE,
	extras = {
		{ an = "kopf", g = V(0.6, 1.4, 0.2), p = V(-0.55, 1.15, 0.15) },
		{ an = "kopf", g = V(0.6, 1.4, 0.2), p = V(0.55, 1.15, 0.15) },
		{ an = "kopf", g = V(0.35, 1.0, 0.05), p = V(-0.55, 1.1, 0.03), f = rgb(240, 165, 150) },
		{ an = "kopf", g = V(0.35, 1.0, 0.05), p = V(0.55, 1.1, 0.03), f = rgb(240, 165, 150) },
		{ an = "kopf", g = V(0.6, 0.45, 0.5), p = V(0, -0.3, -0.75), f = SANDHELL },
		{ an = "kopf", g = V(0.2, 0.18, 0.1), p = V(0, -0.15, -1.02), f = SCHWARZ },
		{ an = "koerper", g = V(1.0, 0.8, 0.1), p = V(0, -0.1, -1.12), f = SANDHELL },
		{ an = "koerper", g = V(0.5, 0.5, 1.4), p = V(0, 0.3, 1.7) },
		{ an = "koerper", g = V(0.55, 0.55, 0.5), p = V(0, 0.35, 2.55), f = SANDHELL },
	},
}

S.Kamel = {
	skala = 1.4, koerper = V(1.8, 1.6, 3.0), kopf = V(1.0, 1.0, 1.5), farbe = rgb(205, 155, 95), beinFarbe = rgb(170, 120, 70),
	bein = 1.8, dicke = 0.45, kopfY = 4.6, kopfZ = -2.0, blick = "boese", augenFarbe = GELBAUGE,
	extras = {
		{ an = "koerper", g = V(0.7, 1.8, 0.7), p = V(0, 1.3, -1.35) },
		{ an = "kopf", g = V(0.9, 0.6, 0.6), p = V(0, -0.25, -0.85), f = rgb(225, 185, 130) },
		{ an = "kopf", g = V(1.05, 0.12, 0.1), p = V(0, -0.1, -0.77), f = rgb(120, 60, 40) },
		{ an = "kopf", g = V(0.25, 0.3, 0.2), p = V(-0.35, 0.6, 0.4) },
		{ an = "kopf", g = V(0.25, 0.3, 0.2), p = V(0.35, 0.6, 0.4) },
		{ an = "koerper", g = V(1.4, 0.9, 1.4), p = V(0, 1.15, 0.2) },
		{ an = "koerper", g = V(1.9, 0.15, 1.8), p = V(0, 0.82, 0.2), f = rgb(170, 50, 40) },
		{ an = "koerper", g = V(0.1, 0.9, 1.6), p = V(-0.96, 0.3, 0.2), f = rgb(170, 50, 40) },
		{ an = "koerper", g = V(0.1, 0.9, 1.6), p = V(0.96, 0.3, 0.2), f = rgb(170, 50, 40) },
		{ an = "koerper", g = V(0.2, 0.3, 0.2), p = V(-0.99, -0.25, -0.4), f = GOLDTON },
		{ an = "koerper", g = V(0.2, 0.3, 0.2), p = V(-0.99, -0.25, 0.8), f = GOLDTON },
		{ an = "koerper", g = V(0.2, 0.3, 0.2), p = V(0.99, -0.25, -0.4), f = GOLDTON },
		{ an = "koerper", g = V(0.2, 0.3, 0.2), p = V(0.99, -0.25, 0.8), f = GOLDTON },
		{ an = "koerper", g = V(0.3, 0.8, 0.3), p = V(0, 0.2, 1.6) },
	},
}

S.Chamaeleon = {
	koerper = V(1.4, 1.3, 2.2), kopf = V(1.2, 1.1, 1.2), farbe = rgb(90, 180, 70), beinFarbe = rgb(50, 120, 60), bein = 0.5, dicke = 0.35,
	blick = "boese", augenFarbe = GELBAUGE,
	extras = {
		{ an = "koerper", g = V(1.42, 1.32, 0.3), p = V(0, 0, -0.5), f = rgb(40, 125, 95) },
		{ an = "koerper", g = V(1.42, 1.32, 0.3), p = V(0, 0, 0.2), f = rgb(40, 125, 95) },
		{ an = "koerper", g = V(1.42, 1.32, 0.3), p = V(0, 0, 0.85), f = rgb(40, 125, 95) },
		{ an = "kopf", g = V(0.3, 0.5, 0.8), p = V(0, 0.7, 0.2), f = rgb(40, 150, 110) },
		{ an = "koerper", g = V(0.5, 0.5, 0.8), p = V(0, 0.1, 1.5), f = rgb(40, 150, 130) },
		{ an = "koerper", g = V(0.45, 0.6, 0.45), p = V(0, 0.5, 2.0), f = rgb(40, 150, 130) },
		{ an = "koerper", g = V(0.4, 0.5, 0.4), p = V(0, 1.0, 2.15), f = rgb(60, 170, 120) },
		{ an = "koerper", g = V(0.4, 0.4, 0.4), p = V(0, 1.3, 1.85), f = rgb(40, 150, 130) },
		{ an = "koerper", g = V(0.3, 0.3, 0.3), p = V(0, 1.05, 1.65), f = rgb(60, 170, 120) },
	},
}

S.Wuestenschildkroete = {
	skala = 1.2, koerper = V(1.8, 0.8, 2.2), kopf = V(0.9, 0.8, 0.9), farbe = rgb(195, 150, 95), bein = 0.45, dicke = 0.55,
	kopfY = 0.85, kopfZ = -1.55, blick = "boese", augenFarbe = GELBAUGE,
	extras = {
		{ an = "koerper", g = V(2.5, 1.2, 2.7), p = V(0, 0.8, 0), f = rgb(130, 85, 50) },
		{ an = "koerper", g = V(2.6, 0.25, 2.8), p = V(0, 0.25, 0), f = rgb(95, 60, 35) },
		{ an = "koerper", g = V(0.8, 0.2, 0.8), p = V(-0.5, 1.45, -0.5), f = rgb(155, 105, 60) },
		{ an = "koerper", g = V(0.8, 0.2, 0.8), p = V(0.5, 1.45, 0.5), f = rgb(155, 105, 60) },
	},
}
for _, p in { V(-0.75, 1.6, -0.7), V(0.75, 1.6, -0.7), V(0, 1.7, 0.1), V(-0.75, 1.6, 0.9), V(0.75, 1.6, 0.9) } do
	table.insert(S.Wuestenschildkroete.extras, { an = "koerper", g = V(0.3, 0.55, 0.3), p = p, f = rgb(235, 220, 180) })
end

S.Karakal = {
	skala = 1.4, koerper = V(1.6, 1.5, 2.8), kopf = V(1.5, 1.3, 1.3), farbe = rgb(200, 125, 60), beinFarbe = rgb(170, 105, 50),
	bein = 1.0, dicke = 0.4, blick = "boese", augenFarbe = GELBAUGE,
	extras = {
		{ an = "kopf", g = V(0.45, 0.9, 0.2), p = V(-0.5, 1.05, 0.2) },
		{ an = "kopf", g = V(0.45, 0.9, 0.2), p = V(0.5, 1.05, 0.2) },
		{ an = "kopf", g = V(0.15, 0.6, 0.15), p = V(-0.5, 1.75, 0.2), f = rgb(40, 30, 25) },
		{ an = "kopf", g = V(0.15, 0.6, 0.15), p = V(0.5, 1.75, 0.2), f = rgb(40, 30, 25) },
		{ an = "kopf", g = V(0.7, 0.5, 0.4), p = V(0, -0.3, -0.75), f = rgb(245, 230, 200) },
		{ an = "kopf", g = V(0.2, 0.15, 0.1), p = V(0, -0.12, -0.97), f = rgb(150, 80, 70) },
		{ an = "kopf", g = V(0.9, 0.05, 0.05), p = V(-0.6, -0.35, -0.85), f = WEISS },
		{ an = "kopf", g = V(0.9, 0.05, 0.05), p = V(0.6, -0.35, -0.85), f = WEISS },
		{ an = "koerper", g = V(1.0, 0.9, 0.1), p = V(0, -0.1, -1.42), f = rgb(245, 230, 200) },
		{ an = "koerper", g = V(0.4, 0.1, 0.4), p = V(-0.4, 0.76, -0.5), f = rgb(140, 80, 40) },
		{ an = "koerper", g = V(0.4, 0.1, 0.4), p = V(0.35, 0.76, 0.3), f = rgb(140, 80, 40) },
		{ an = "koerper", g = V(0.4, 0.1, 0.4), p = V(-0.2, 0.76, 1.0), f = rgb(140, 80, 40) },
		{ an = "koerper", g = V(0.35, 0.35, 1.0), p = V(0, 0.4, 1.8) },
		{ an = "koerper", g = V(0.38, 0.38, 0.35), p = V(0, 0.4, 2.4), f = rgb(40, 30, 25) },
	},
	partikel = { farbe = rgb(240, 200, 120), groesse = 0.25, rate = 4, auftrieb = 0.2 },
}

S.Panzerskorpion = {
	skala = 1.5, koerper = V(2.2, 0.9, 2.6), kopf = V(1.6, 0.8, 1.2), farbe = rgb(110, 60, 70), beine = 0, bein = 0.5,
	kopfY = 0.95, kopfZ = -1.7, blick = "boese", augenFarbe = rgb(255, 170, 40), augenNeon = true,
	extras = {
		{ an = "koerper", g = V(0.4, 0.4, 1.0), p = V(-1.0, -0.1, -2.0) },
		{ an = "koerper", g = V(0.4, 0.4, 1.0), p = V(1.0, -0.1, -2.0) },
		{ an = "koerper", g = V(0.8, 0.6, 0.9), p = V(-1.2, -0.05, -2.8), f = rgb(130, 75, 80) },
		{ an = "koerper", g = V(0.8, 0.6, 0.9), p = V(1.2, -0.05, -2.8), f = rgb(130, 75, 80) },
		{ an = "koerper", g = V(0.25, 0.3, 0.6), p = V(-1.45, -0.05, -3.5), f = rgb(240, 180, 60) },
		{ an = "koerper", g = V(0.25, 0.3, 0.6), p = V(-0.95, -0.05, -3.5), f = rgb(240, 180, 60) },
		{ an = "koerper", g = V(0.25, 0.3, 0.6), p = V(1.45, -0.05, -3.5), f = rgb(240, 180, 60) },
		{ an = "koerper", g = V(0.25, 0.3, 0.6), p = V(0.95, -0.05, -3.5), f = rgb(240, 180, 60) },
		{ an = "koerper", g = V(0.8, 0.7, 0.8), p = V(0, 0.6, 1.6) },
		{ an = "koerper", g = V(0.75, 0.75, 0.75), p = V(0, 1.3, 2.0), f = rgb(200, 140, 60) },
		{ an = "koerper", g = V(0.7, 0.75, 0.7), p = V(0, 2.1, 2.1) },
		{ an = "koerper", g = V(0.65, 0.7, 0.65), p = V(0, 2.85, 1.85), f = rgb(200, 140, 60) },
		{ an = "koerper", g = V(0.6, 0.6, 0.7), p = V(0, 3.4, 1.3) },
		{ an = "koerper", g = V(0.4, 0.5, 0.6), p = V(0, 3.3, 0.65), f = rgb(255, 160, 40), neon = true },
		{ an = "koerper", g = V(2.25, 0.1, 0.3), p = V(0, 0.46, -0.6), f = rgb(200, 140, 60) },
		{ an = "koerper", g = V(2.25, 0.1, 0.3), p = V(0, 0.46, 0.4), f = rgb(200, 140, 60) },
	},
	partikel = { farbe = rgb(255, 170, 60), groesse = 0.25, rate = 5 },
	licht = rgb(255, 160, 60),
}
for _, z in { -0.8, -0.2, 0.4, 1.0 } do -- 4 Beinpaare
	for _, sx in { -1, 1 } do
		table.insert(S.Panzerskorpion.extras, { an = "koerper", g = V(0.9, 0.25, 0.25), p = V(sx * 1.45, -0.15, z), f = rgb(70, 40, 50) })
		table.insert(S.Panzerskorpion.extras, { an = "koerper", g = V(0.25, 0.75, 0.25), p = V(sx * 1.85, -0.55, z), f = rgb(70, 40, 50) })
	end
end

S.Sphinxkatze = {
	skala = 1.8, koerper = V(1.9, 1.7, 2.8), kopf = V(1.6, 1.5, 1.4), farbe = rgb(225, 180, 90), bein = 0.8, dicke = 0.55,
	blick = "boese", augenFarbe = rgb(255, 215, 60), augenNeon = true,
	extras = {
		{ an = "kopf", g = V(1.8, 0.4, 1.5), p = V(0, 0.85, 0.05), f = rgb(240, 195, 60) },
		{ an = "kopf", g = V(0.4, 0.6, 0.2), p = V(-0.55, 1.25, 0.2) },
		{ an = "kopf", g = V(0.4, 0.6, 0.2), p = V(0.55, 1.25, 0.2) },
		{ an = "kopf", g = V(0.35, 0.35, 0.1), p = V(0, 0.52, -0.73), f = rgb(60, 230, 255), neon = true },
		{ an = "kopf", g = V(0.7, 0.5, 0.4), p = V(0, -0.35, -0.75), f = rgb(240, 205, 130) },
		{ an = "kopf", g = V(0.22, 0.15, 0.1), p = V(0, -0.18, -0.97), f = rgb(150, 80, 70) },
		{ an = "koerper", g = V(1.95, 0.4, 0.6), p = V(0, 0.5, -1.15), f = rgb(40, 70, 160) },
		{ an = "koerper", g = V(1.97, 0.15, 0.62), p = V(0, 0.75, -1.15), f = rgb(240, 195, 60) },
		{ an = "koerper", g = V(0.4, 0.5, 0.1), p = V(0, 0.2, -1.46), f = rgb(60, 230, 255), neon = true },
		{ an = "koerper", g = V(0.4, 0.4, 0.6), p = V(0, 0.3, 1.6) },
		{ an = "koerper", g = V(0.4, 0.6, 0.4), p = V(0, 0.8, 1.9), f = rgb(40, 70, 160) },
		{ an = "koerper", g = V(0.4, 0.4, 0.4), p = V(0, 1.3, 1.8), f = rgb(240, 195, 60) },
	},
	partikel = { farbe = rgb(255, 215, 110), groesse = 0.4, rate = 12, auftrieb = 0.4 },
	licht = rgb(255, 205, 90),
}
for i, y in { 0.45, 0.05, -0.35, -0.75 } do -- Kopftuch-Streifen blau/gold
	for _, sx in { -1, 1 } do
		table.insert(S.Sphinxkatze.extras, { an = "kopf", g = V(0.32, 0.4, 1.0), p = V(sx * 0.95, y, 0.2), f = if i % 2 == 1 then rgb(40, 70, 160) else rgb(240, 195, 60) })
	end
end

S.Pinguin = {
	koerper = V(1.5, 1.9, 1.4), kopf = V(1.2, 1.0, 1.1), farbe = rgb(40, 45, 60), beinFarbe = rgb(245, 150, 40),
	beine = 2, bein = 0.3, dicke = 0.35, kopfY = 2.65, kopfZ = -0.1, blick = "boese",
	extras = {
		{ an = "koerper", g = V(1.1, 1.5, 0.1), p = V(0, -0.1, -0.71), f = WEISS },
		{ an = "kopf", g = V(0.9, 0.55, 0.06), p = V(0, -0.05, -0.56), f = WEISS },
		{ an = "kopf", g = V(0.35, 0.25, 0.5), p = V(0, -0.28, -0.75), f = rgb(245, 150, 40) },
		{ an = "koerper", g = V(0.2, 1.1, 0.6), p = V(-0.85, 0.0, 0), name = "Fluegel" },
		{ an = "koerper", g = V(0.2, 1.1, 0.6), p = V(0.85, 0.0, 0), name = "Fluegel" },
		{ an = "koerper", g = V(1.55, 0.3, 1.45), p = V(0, 0.75, 0), f = rgb(210, 50, 50) },
		{ an = "koerper", g = V(0.4, 0.7, 0.15), p = V(0.45, 0.35, -0.75), f = rgb(210, 50, 50) },
	},
}

S.Schneeeule = {
	skala = 1.1, koerper = V(1.6, 1.8, 1.4), kopf = V(1.6, 1.3, 1.2), farbe = rgb(240, 242, 248), beinFarbe = rgb(60, 60, 70),
	beine = 2, bein = 0.4, dicke = 0.3, kopfY = 2.85, kopfZ = -0.15, schwebt = true, blick = "boese", augenFarbe = GELBAUGE,
	extras = {
		{ an = "kopf", g = V(0.3, 0.35, 0.3), p = V(0, -0.3, -0.65), f = rgb(60, 60, 70) },
		{ an = "kopf", g = V(0.35, 0.45, 0.3), p = V(-0.55, 0.8, 0) },
		{ an = "kopf", g = V(0.35, 0.45, 0.3), p = V(0.55, 0.8, 0) },
		{ an = "koerper", g = V(0.3, 1.4, 1.2), p = V(-0.95, 0.1, 0), f = rgb(225, 228, 238), name = "Fluegel" },
		{ an = "koerper", g = V(0.3, 1.4, 1.2), p = V(0.95, 0.1, 0), f = rgb(225, 228, 238), name = "Fluegel" },
	},
}
for _, p in { V(-0.4, 0.4, -0.71), V(0.3, 0.1, -0.71), V(-0.2, -0.3, -0.71), V(0.45, -0.5, -0.71) } do
	table.insert(S.Schneeeule.extras, { an = "koerper", g = V(0.25, 0.2, 0.05), p = p, f = rgb(150, 150, 165) })
end

S.Polarfuchs = {
	skala = 1.15, koerper = V(1.5, 1.3, 2.5), kopf = V(1.5, 1.3, 1.3), farbe = rgb(240, 245, 250), beinFarbe = rgb(220, 225, 235),
	bein = 0.7, dicke = 0.38, blick = "boese", augenFarbe = rgb(120, 200, 255),
	extras = {
		{ an = "kopf", g = V(0.45, 0.6, 0.2), p = V(-0.5, 0.9, 0.2) },
		{ an = "kopf", g = V(0.45, 0.6, 0.2), p = V(0.5, 0.9, 0.2) },
		{ an = "kopf", g = V(0.25, 0.4, 0.05), p = V(-0.5, 0.88, 0.08), f = rgb(190, 200, 215) },
		{ an = "kopf", g = V(0.25, 0.4, 0.05), p = V(0.5, 0.88, 0.08), f = rgb(190, 200, 215) },
		{ an = "kopf", g = V(0.6, 0.5, 0.6), p = V(0, -0.3, -0.85) },
		{ an = "kopf", g = V(0.22, 0.18, 0.1), p = V(0, -0.12, -1.17), f = SCHWARZ },
		{ an = "koerper", g = V(0.8, 0.8, 1.6), p = V(0, 0.4, 2.0) },
		{ an = "koerper", g = V(0.85, 0.85, 0.5), p = V(0, 0.45, 2.9), f = rgb(215, 235, 255) },
	},
	partikel = { farbe = WEISS, groesse = 0.2, rate = 3, auftrieb = -0.5 },
}

S.Robbe = {
	skala = 1.3, koerper = V(1.8, 1.3, 3.2), kopf = V(1.4, 1.3, 1.3), farbe = rgb(150, 160, 175), beine = 0, bein = 0,
	kopfY = 1.6, kopfZ = -1.8, blick = "boese", augenFarbe = rgb(40, 40, 50),
	extras = {
		{ an = "koerper", g = V(0.4, 0.1, 0.4), p = V(-0.4, 0.66, -0.6), f = rgb(110, 120, 135) },
		{ an = "koerper", g = V(0.4, 0.1, 0.4), p = V(0.5, 0.66, 0.4), f = rgb(110, 120, 135) },
		{ an = "koerper", g = V(0.4, 0.1, 0.4), p = V(-0.2, 0.66, 1.2), f = rgb(110, 120, 135) },
		{ an = "kopf", g = V(0.8, 0.5, 0.4), p = V(0, -0.3, -0.75), f = rgb(200, 205, 215) },
		{ an = "kopf", g = V(0.25, 0.18, 0.1), p = V(0, -0.15, -0.97), f = SCHWARZ },
		{ an = "kopf", g = V(1.0, 0.05, 0.05), p = V(-0.6, -0.35, -0.9), f = WEISS },
		{ an = "kopf", g = V(1.0, 0.05, 0.05), p = V(0.6, -0.35, -0.9), f = WEISS },
		{ an = "koerper", g = V(0.8, 0.2, 0.6), p = V(-1.2, -0.5, -0.9), f = rgb(120, 130, 145) },
		{ an = "koerper", g = V(0.8, 0.2, 0.6), p = V(1.2, -0.5, -0.9), f = rgb(120, 130, 145) },
		{ an = "koerper", g = V(1.4, 0.2, 0.6), p = V(0, -0.45, 1.9), f = rgb(120, 130, 145) },
		{ an = "koerper", g = V(1.85, 0.25, 0.5), p = V(0, 0.2, -1.0), f = rgb(70, 130, 220) },
	},
	partikel = { farbe = WEISS, groesse = 0.2, rate = 3, auftrieb = -0.5 },
}

S.Schneeleopard = {
	skala = 1.45, koerper = V(1.7, 1.5, 3.0), kopf = V(1.5, 1.3, 1.4), farbe = rgb(225, 228, 235), bein = 1.0, dicke = 0.45,
	blick = "boese", augenFarbe = rgb(140, 220, 255),
	extras = {
		{ an = "kopf", g = V(0.4, 0.4, 0.2), p = V(-0.55, 0.75, 0.2) },
		{ an = "kopf", g = V(0.4, 0.4, 0.2), p = V(0.55, 0.75, 0.2) },
		{ an = "kopf", g = V(0.7, 0.5, 0.4), p = V(0, -0.3, -0.8), f = rgb(250, 250, 252) },
		{ an = "kopf", g = V(0.22, 0.16, 0.1), p = V(0, -0.12, -1.02), f = rgb(220, 130, 140) },
		{ an = "koerper", g = V(0.55, 0.55, 2.2), p = V(0, 0.3, 2.5) },
	},
	partikel = { farbe = WEISS, groesse = 0.2, rate = 4, auftrieb = -0.5 },
}
for _, p in { V(-0.5, 0.76, -1.0), V(0.4, 0.76, -0.4), V(-0.3, 0.76, 0.3), V(0.5, 0.76, 0.9), V(-0.4, 0.76, 1.2), V(0, 0.76, 2.7), V(0, 0.76, -1.4) } do
	table.insert(S.Schneeleopard.extras, { an = "koerper", g = V(0.35, 0.1, 0.35), p = p - (if p.Z > 2 then V(0, 0.18, 0) else V(0, 0, 0)), f = rgb(70, 75, 90) })
end
for _, p in { V(-0.86, 0.2, -0.6), V(-0.86, -0.2, 0.5), V(0.86, 0.1, -0.2), V(0.86, -0.3, 0.9) } do
	table.insert(S.Schneeleopard.extras, { an = "koerper", g = V(0.05, 0.3, 0.3), p = p, f = rgb(70, 75, 90) })
end

S.Eisrentier = {
	skala = 1.7, koerper = V(1.8, 1.8, 3.2), kopf = V(1.3, 1.4, 1.5), farbe = rgb(150, 110, 80), beinFarbe = rgb(120, 85, 60),
	bein = 1.8, dicke = 0.4, blick = "boese", augenFarbe = EISNEON, augenNeon = true,
	extras = {
		{ an = "kopf", g = V(0.8, 0.6, 0.6), p = V(0, -0.3, -0.9), f = rgb(190, 150, 115) },
		{ an = "kopf", g = V(0.3, 0.25, 0.12), p = V(0, -0.15, -1.25), f = rgb(80, 50, 35) },
		{ an = "kopf", g = V(0.6, 0.3, 0.25), p = V(-0.75, 0.5, 0.2) },
		{ an = "kopf", g = V(0.6, 0.3, 0.25), p = V(0.75, 0.5, 0.2) },
		{ an = "kopf", g = V(0.25, 1.6, 0.25), p = V(-0.45, 1.4, 0.2), f = EIS, m = Enum.Material.Ice },
		{ an = "kopf", g = V(0.25, 1.6, 0.25), p = V(0.45, 1.4, 0.2), f = EIS, m = Enum.Material.Ice },
		{ an = "kopf", g = V(0.8, 0.22, 0.22), p = V(-0.75, 1.75, 0.2), f = EIS, m = Enum.Material.Ice },
		{ an = "kopf", g = V(0.8, 0.22, 0.22), p = V(0.75, 1.75, 0.2), f = EIS, m = Enum.Material.Ice },
		{ an = "kopf", g = V(0.22, 0.7, 0.22), p = V(-1.15, 2.1, 0.2), f = EIS, m = Enum.Material.Ice },
		{ an = "kopf", g = V(0.22, 0.7, 0.22), p = V(1.15, 2.1, 0.2), f = EIS, m = Enum.Material.Ice },
		{ an = "kopf", g = V(0.4, 0.5, 0.4), p = V(-0.45, 2.4, 0.2), f = EISNEON, neon = true },
		{ an = "kopf", g = V(0.4, 0.5, 0.4), p = V(0.45, 2.4, 0.2), f = EISNEON, neon = true },
		{ an = "koerper", g = V(1.4, 1.2, 0.4), p = V(0, 0.0, -1.6), f = rgb(240, 240, 245) },
		{ an = "koerper", g = V(0.5, 0.6, 0.3), p = V(0, 0.5, 1.7), f = rgb(240, 240, 245) },
	},
	partikel = { farbe = EISNEON, groesse = 0.3, rate = 8 },
	licht = EISNEON,
}

S.Yeti = {
	skala = 2.0, koerper = V(2.4, 2.4, 1.8), kopf = V(1.8, 1.6, 1.6), farbe = rgb(235, 240, 248), beine = 2, bein = 1.2, dicke = 0.7,
	kopfY = 4.2, kopfZ = -0.2, blick = "boese", augenFarbe = EISNEON, augenNeon = true,
	extras = {
		{ an = "kopf", g = V(1.3, 1.0, 0.1), p = V(0, -0.1, -0.81), f = rgb(120, 150, 190) },
		{ an = "kopf", g = V(0.35, 0.8, 0.35), p = V(-0.8, 1.0, 0), f = EIS, m = Enum.Material.Ice },
		{ an = "kopf", g = V(0.35, 0.8, 0.35), p = V(0.8, 1.0, 0), f = EIS, m = Enum.Material.Ice },
		{ an = "kopf", g = V(0.15, 0.3, 0.1), p = V(-0.3, -0.55, -0.88), f = WEISS },
		{ an = "kopf", g = V(0.15, 0.3, 0.1), p = V(0.3, -0.55, -0.88), f = WEISS },
		{ an = "koerper", g = V(0.7, 2.2, 0.7), p = V(-1.55, -0.3, -0.1) },
		{ an = "koerper", g = V(0.7, 2.2, 0.7), p = V(1.55, -0.3, -0.1) },
		{ an = "koerper", g = V(0.9, 0.8, 0.9), p = V(-1.55, -1.6, -0.1), f = rgb(120, 150, 190) },
		{ an = "koerper", g = V(0.9, 0.8, 0.9), p = V(1.55, -1.6, -0.1), f = rgb(120, 150, 190) },
		{ an = "koerper", g = V(1.2, 1.0, 0.1), p = V(0, 0.3, -0.91), f = EISNEON, neon = true },
	},
	partikel = { farbe = WEISS, groesse = 0.5, rate = 12, auftrieb = -0.6 },
	licht = EISNEON,
}

-- ===== Kristallhoehle im Noppen-Stil (Konzept vom User 29.11.: kantige Bloecke/Keile, Noppen auf allen Flaechen, leuchtende Kristalle) =====
-- Diese Tiere nutzen s.teile: freie Teil-Liste { g = Groesse, cf = CFrame (Boden-Mitte = 0, vorne = -Z), f = Farbe, form = "Keil"/"Ball", neon, glanz, name }.
local KT = {}
do
	local CF, A = CFrame.new, CFrame.Angles
	local function rad(x, y, z) return A(math.rad(x or 0), math.rad(y or 0), math.rad(z or 0)) end
	local function B(liste, g, cf, f, extra)
		local e = { g = g, cf = cf, f = f }
		if extra then for k, v in extra do e[k] = v end end
		table.insert(liste, e)
		return e
	end
	-- Kristall: Schaft (glaenzend, satt) + leuchtende Kappe + weisse Spitze, um 45 Grad gedreht
	local function kristall(liste, basis, h, w, farbe)
		local cf = basis * rad(0, 45, 0)
		B(liste, V(w, h * 0.7, w), cf * CF(0, h * 0.35, 0), farbe, { glanz = true, glatt = true })
		B(liste, V(w * 0.64, h * 0.24, w * 0.64), cf * CF(0, h * 0.8, 0), farbe:Lerp(WEISS, 0.35), { neon = true })
		B(liste, V(w * 0.3, h * 0.1, w * 0.3), cf * CF(0, h * 0.96, 0), WEISS, { neon = true })
	end
	local CYAN2, VIO2, PINK2 = rgb(60, 220, 255), rgb(170, 90, 255), rgb(235, 110, 240)
	KT.CYAN, KT.VIO = CYAN2, VIO2

	-- 1 Kristallmaus (Gewoehnlich): grau-violett, grosse Ohren, Kristalle auf dem Ruecken, Ringelschwanz mit Kristall
	do
		local t, M, D2 = {}, rgb(110, 100, 165), rgb(85, 75, 130)
		B(t, V(1.6, 1.3, 2.2), CF(0, 1.05, 0.2), M, { name = "Koerper" })
		B(t, V(1.5, 1.3, 1.4), CF(0, 1.5, -1.3), M)
		B(t, V(0.8, 0.6, 0.5), CF(0, 1.2, -2.15), rgb(140, 130, 195))
		B(t, V(0.3, 0.22, 0.1), CF(0, 1.38, -2.44), rgb(240, 140, 200), { glatt = true })
		for _, sx in { -1, 1 } do
			B(t, V(0.95, 0.95, 0.2), CF(sx * 0.62, 2.4, -1.1) * rad(0, 0, sx * -12), M)
			B(t, V(0.6, 0.6, 0.05), CF(sx * 0.62, 2.38, -1.22) * rad(0, 0, sx * -12), rgb(200, 140, 245), { glatt = true })
			B(t, V(0.36, 0.42, 0.1), CF(sx * 0.38, 1.68, -2.02), rgb(200, 110, 255), { neon = true })
			for _, z in { -0.6, 1.0 } do B(t, V(0.45, 0.5, 0.5), CF(sx * 0.55, 0.25, z), D2) end
		end
		kristall(t, CF(0, 1.55, 0) * rad(-10, 0, 8), 1.5, 0.5, VIO2)
		kristall(t, CF(0.4, 1.55, 0.6) * rad(5, 0, -18), 1.1, 0.42, PINK2)
		kristall(t, CF(-0.4, 1.55, 0.7) * rad(5, 0, 18), 1.0, 0.4, VIO2)
		B(t, V(0.25, 0.25, 0.9), CF(0, 0.95, 1.7), D2)
		B(t, V(0.25, 0.9, 0.25), CF(0, 1.3, 2.05), D2)
		kristall(t, CF(0, 1.7, 2.05) * rad(-15, 0, 0), 0.7, 0.32, VIO2)
		KT.Kristallmaus = { skala = 1.1, teile = t, partikel = { farbe = VIO2, groesse = 0.15, rate = 3 } }
	end

	-- 2 Leucht-Fledermaus (Gewoehnlich): schwebt, dunkles Lila, kantige Fluegel mit Cyan-Kante, Spitzohren, Zaehnchen
	do
		local t, D2, W2 = {}, rgb(70, 55, 115), rgb(125, 70, 200)
		B(t, V(1.4, 1.3, 1.2), CF(0, 2.2, 0), D2, { name = "Koerper" })
		B(t, V(1.35, 1.15, 1.15), CF(0, 3.25, -0.15), D2)
		for _, sx in { -1, 1 } do
			B(t, V(0.45, 0.85, 0.5), CF(sx * 0.45, 4.2, -0.15) * rad(0, 90 * sx, 0), D2, { form = "Keil" })
			B(t, V(0.32, 0.26, 0.1), CF(sx * 0.33, 3.35, -0.75), CYAN2, { neon = true })
			B(t, V(0.13, 0.25, 0.1), CF(sx * 0.18, 2.78, -0.75), WEISS, { glatt = true })
			B(t, V(1.7, 0.15, 1.2), CF(sx * 1.55, 2.65, 0.1) * rad(0, 0, sx * 20), W2, { name = "Fluegel" })
			B(t, V(1.5, 0.15, 1.0), CF(sx * 3.0, 3.2, 0.1) * rad(0, 0, sx * 35), W2, { name = "Fluegel" })
			B(t, V(1.6, 0.12, 0.12), CF(sx * 1.55, 2.67, -0.52) * rad(0, 0, sx * 20), CYAN2, { neon = true, name = "Fluegel" })
			B(t, V(1.5, 0.12, 0.12), CF(sx * 3.0, 3.22, -0.42) * rad(0, 0, sx * 35), CYAN2, { neon = true, name = "Fluegel" })
			B(t, V(0.3, 0.4, 0.3), CF(sx * 0.35, 1.4, 0.1), D2)
		end
		KT.Leuchtfledermaus = { skala = 1.0, teile = t, schwebt = true, partikel = { farbe = CYAN2, groesse = 0.15, rate = 4 }, licht = CYAN2 }
	end

	-- 3 Edelstein-Schildkroete (Ungewoehnlich): tuerkiser Koerper, dunkler Panzer mit grossen Edelsteinen
	do
		local t, T2, P2 = {}, rgb(40, 125, 115), rgb(75, 50, 115)
		B(t, V(2.8, 1.0, 3.0), CF(0, 1.3, 0.2), P2, { name = "Koerper" })
		B(t, V(2.2, 0.6, 2.4), CF(0, 2.05, 0.2), rgb(90, 62, 135))
		B(t, V(3.0, 0.3, 3.2), CF(0, 0.85, 0.2), rgb(50, 35, 80))
		B(t, V(1.0, 0.65, 1.0), CF(-0.5, 2.55, -0.25) * rad(0, 45, 0), rgb(255, 60, 85), { neon = true })
		B(t, V(0.9, 0.6, 0.9), CF(0.6, 2.5, 0.45) * rad(0, 45, 0), rgb(60, 235, 110), { neon = true })
		B(t, V(0.75, 0.55, 0.75), CF(-0.45, 2.45, 0.95) * rad(0, 45, 0), CYAN2, { neon = true })
		B(t, V(0.65, 0.5, 0.65), CF(0.9, 1.7, -1.0) * rad(0, 45, 20), VIO2, { neon = true })
		B(t, V(1.1, 0.9, 1.15), CF(0, 1.1, -1.9), T2)
		B(t, V(0.9, 0.12, 0.1), CF(0, 0.85, -2.48), rgb(25, 60, 55), { glatt = true })
		for _, sx in { -1, 1 } do
			B(t, V(0.3, 0.26, 0.1), CF(sx * 0.3, 1.3, -2.48), rgb(80, 255, 140), { neon = true })
			for _, z in { -0.9, 1.25 } do
				B(t, V(0.75, 0.7, 0.75), CF(sx * 1.15, 0.35, z), T2)
				B(t, V(0.2, 0.15, 0.2), CF(sx * 1.15, 0.08, z - 0.45), rgb(200, 255, 240), { glatt = true })
			end
		end
		B(t, V(0.4, 0.35, 0.6), CF(0, 0.8, 1.95), T2)
		KT.Edelsteinschildkroete = { skala = 1.0, teile = t }
	end

	-- 4 Kristall-Echse (Selten): dunkelblau, violetter Bauch, Kristallkamm, Kristall-Schwanzspitze
	do
		local t, Bl, Bauch = {}, rgb(45, 55, 125), rgb(125, 95, 195)
		B(t, V(1.4, 1.0, 2.6), CF(0, 0.95, 0.1), Bl, { name = "Koerper" })
		B(t, V(1.2, 0.3, 2.2), CF(0, 0.5, 0.1), Bauch)
		B(t, V(1.25, 0.9, 1.4), CF(0, 1.2, -1.7), Bl)
		B(t, V(0.9, 0.6, 0.6), CF(0, 1.05, -2.65), Bl)
		B(t, V(0.8, 0.12, 0.1), CF(0, 0.85, -2.96), rgb(20, 25, 60), { glatt = true })
		for _, sx in { -1, 1 } do
			B(t, V(0.32, 0.32, 0.1), CF(sx * 0.36, 1.45, -2.42), rgb(230, 100, 255), { neon = true })
			for _, z in { -0.7, 0.9 } do
				B(t, V(0.42, 0.6, 0.5), CF(sx * 0.72, 0.3, z), Bl)
				B(t, V(0.42, 0.12, 0.2), CF(sx * 0.72, 0.06, z - 0.32), CYAN2, { neon = true })
			end
		end
		B(t, V(0.85, 0.65, 1.2), CF(0, 0.8, 1.95), Bl)
		B(t, V(0.55, 0.45, 1.0), CF(0, 0.65, 2.95), Bl)
		kristall(t, CF(0, 0.7, 3.45) * rad(65, 0, 0), 1.0, 0.35, PINK2)
		for i, z in { -1.9, -1.0, -0.2, 0.6, 1.4, 2.1 } do
			kristall(t, CF(0, if z < -1.5 then 1.6 else 1.4, z) * rad(15, 0, (i % 2 == 0) and 8 or -8), 0.6 + (i % 3) * 0.2, 0.3, if i % 2 == 0 then CYAN2 else VIO2)
		end
		KT.Kristallechse = { skala = 1.2, teile = t, partikel = { farbe = CYAN2, groesse = 0.2, rate = 4 } }
	end

	-- 5 Kristallwolf (Episch): dunkles Navy, grosse Kristallmaehne, offenes Maul, Cyan-Krallen
	do
		local t, N, N2 = {}, rgb(40, 50, 115), rgb(58, 70, 145)
		B(t, V(1.8, 1.6, 3.0), CF(0, 2.0, 0.2), N, { name = "Koerper" })
		B(t, V(1.6, 1.4, 0.6), CF(0, 1.9, -1.35), N)
		B(t, V(1.5, 1.3, 1.4), CF(0, 2.9, -1.9), N)
		B(t, V(0.9, 0.7, 0.9), CF(0, 2.55, -2.75), N2)
		B(t, V(0.3, 0.22, 0.12), CF(0, 2.82, -3.22), rgb(20, 20, 30), { glatt = true })
		B(t, V(0.8, 0.22, 0.12), CF(0, 2.22, -3.18), rgb(130, 30, 70), { glatt = true })
		for _, sx in { -1, 1 } do
			B(t, V(0.13, 0.25, 0.1), CF(sx * 0.26, 2.3, -3.22), WEISS, { glatt = true })
			B(t, V(0.48, 0.85, 0.45), CF(sx * 0.5, 3.85, -1.7) * rad(0, 90 * sx, 0), N, { form = "Keil" })
			B(t, V(0.36, 0.26, 0.1), CF(sx * 0.4, 3.05, -2.61), CYAN2, { neon = true })
			B(t, V(0.4, 0.4, 0.1), CF(sx * 0.42, 2.15, -1.66), CYAN2, { neon = true })
			for _, z in { -1.0, 1.25 } do
				B(t, V(0.6, 1.3, 0.65), CF(sx * 0.6, 0.65, z), N)
				B(t, V(0.6, 0.15, 0.22), CF(sx * 0.6, 0.08, z - 0.38), CYAN2, { neon = true })
			end
		end
		kristall(t, CF(0, 3.3, -1.2) * rad(-15, 0, 0), 1.7, 0.55, CYAN2)
		for _, sx in { -1, 1 } do
			kristall(t, CF(sx * 0.65, 3.1, -1.35) * rad(-10, 0, sx * -30), 1.3, 0.45, CYAN2)
			kristall(t, CF(sx * 0.85, 2.6, -1.65) * rad(-20, 0, sx * -55), 1.0, 0.4, VIO2)
		end
		kristall(t, CF(0, 2.75, 0.0) * rad(10, 0, 0), 1.0, 0.4, VIO2)
		kristall(t, CF(0, 2.75, 0.9) * rad(15, 0, 0), 0.8, 0.35, CYAN2)
		B(t, V(0.5, 0.5, 1.4), CF(0, 2.45, 2.2) * rad(-25, 0, 0), N)
		kristall(t, CF(0, 2.75, 2.85) * rad(60, 0, 0), 0.9, 0.35, CYAN2)
		KT.Kristallwolf = { skala = 1.35, teile = t, partikel = { farbe = CYAN2, groesse = 0.25, rate = 6 }, licht = CYAN2 }
	end

	-- 6 Kristallmotte (Legendaer): schwebt, flauschig hell-lavendel, grosse kantige Kristallfluegel, Fuehler mit Kristallen
	do
		local t, L = {}, rgb(200, 180, 240)
		B(t, V(1.2, 1.4, 1.4), CF(0, 2.6, 0.2), L, { name = "Koerper" })
		B(t, V(1.5, 0.5, 1.3), CF(0, 3.05, -0.15), rgb(235, 225, 255))
		B(t, V(1.1, 1.0, 1.0), CF(0, 3.55, -0.45), L)
		B(t, V(0.9, 1.0, 1.0), CF(0, 1.85, 0.6), rgb(175, 150, 225))
		for _, sx in { -1, 1 } do
			B(t, V(0.3, 0.36, 0.1), CF(sx * 0.27, 3.6, -0.96), rgb(255, 110, 220), { neon = true })
			B(t, V(0.12, 0.9, 0.12), CF(sx * 0.3, 4.4, -0.55) * rad(0, 0, sx * -20), rgb(140, 110, 190))
			kristall(t, CF(sx * 0.48, 4.8, -0.55) * rad(0, 0, sx * -20), 0.5, 0.25, VIO2)
			B(t, V(2.3, 2.1, 0.15), CF(sx * 1.6, 3.7, 0.45) * rad(0, 0, sx * -15), rgb(165, 115, 240), { name = "Fluegel", glatt = true, glanz = true, t = 0.1 })
			B(t, V(1.7, 1.5, 0.15), CF(sx * 1.3, 2.2, 0.45) * rad(0, 0, sx * 20), rgb(130, 165, 250), { name = "Fluegel", glatt = true, glanz = true, t = 0.1 })
			B(t, V(0.5, 0.5, 0.06), CF(sx * 1.9, 4.0, 0.35) * rad(0, 0, 45), CYAN2, { neon = true, name = "Fluegel" })
			B(t, V(0.4, 0.4, 0.06), CF(sx * 1.2, 3.3, 0.35) * rad(0, 0, 45), VIO2, { neon = true, name = "Fluegel" })
			B(t, V(0.4, 0.4, 0.06), CF(sx * 1.4, 2.1, 0.35) * rad(0, 0, 45), CYAN2, { neon = true, name = "Fluegel" })
			B(t, V(0.15, 0.6, 0.15), CF(sx * 0.35, 1.7, 0), rgb(140, 110, 190))
		end
		KT.Kristallmotte = { skala = 1.3, teile = t, schwebt = true, partikel = { farbe = rgb(210, 160, 255), groesse = 0.3, rate = 10 }, licht = VIO2 }
	end

	-- 7 Kristalldrache (Mythisch): grosser violetter Drache, riesige Fluegel mit Cyan-Kante, Kristallkamm, Kristallhoerner
	do
		local t, P2, PD = {}, rgb(100, 55, 170), rgb(78, 42, 135)
		B(t, V(2.4, 2.2, 3.6), CF(0, 3.0, 0.4), P2, { name = "Koerper" })
		B(t, V(2.0, 2.0, 0.8), CF(0, 3.2, -1.5), P2)
		B(t, V(1.6, 0.6, 3.0), CF(0, 1.95, 0.3), rgb(130, 90, 200))
		B(t, V(1.2, 1.9, 1.2), CF(0, 4.6, -1.95) * rad(20, 0, 0), P2)
		B(t, V(1.6, 1.3, 1.8), CF(0, 5.6, -2.5), P2)
		B(t, V(1.2, 0.9, 1.1), CF(0, 5.3, -3.6), P2)
		B(t, V(1.0, 0.2, 0.12), CF(0, 4.95, -4.16), rgb(40, 20, 60), { glatt = true })
		for _, sx in { -1, 1 } do
			B(t, V(0.14, 0.3, 0.1), CF(sx * 0.35, 5.0, -4.17), WEISS, { glatt = true })
			B(t, V(0.38, 0.26, 0.1), CF(sx * 0.45, 5.85, -3.41), CYAN2, { neon = true })
			kristall(t, CF(sx * 0.5, 6.1, -2.1) * rad(-35, 0, sx * -15), 1.3, 0.4, CYAN2)
			B(t, V(0.8, 2.0, 0.9), CF(sx * 1.0, 1.0, -1.3), P2)
			B(t, V(1.0, 1.6, 1.4), CF(sx * 1.15, 2.1, 1.4), P2)
			B(t, V(0.8, 1.3, 0.9), CF(sx * 1.15, 0.65, 1.7), P2)
			for _, z in { -1.3, 1.7 } do B(t, V(0.8, 0.16, 0.25), CF(sx * (if z < 0 then 1.0 else 1.15), 0.08, z - 0.5), CYAN2, { neon = true }) end
			-- Fluegel quer (breit in X), leicht nach hinten geneigt, damit sie von vorne gross wirken
			B(t, V(3.0, 2.6, 0.2), CF(sx * 2.6, 5.4, 1.0) * rad(-15, 0, sx * 22), rgb(135, 75, 215), { name = "Fluegel" })
			B(t, V(2.4, 2.2, 0.2), CF(sx * 4.6, 6.8, 1.3) * rad(-15, 0, sx * 40), rgb(150, 90, 230), { name = "Fluegel" })
			B(t, V(3.1, 0.16, 0.16), CF(sx * 2.6, 6.7, 0.65) * rad(-15, 0, sx * 22), CYAN2, { neon = true, name = "Fluegel" })
			B(t, V(2.5, 0.16, 0.16), CF(sx * 4.6, 7.9, 1.0) * rad(-15, 0, sx * 40), CYAN2, { neon = true, name = "Fluegel" })
			kristall(t, CF(sx * 5.6, 8.0, 1.3) * rad(-10, 0, sx * -35), 1.0, 0.35, CYAN2)
		end
		for i, z in { -1.2, -0.3, 0.6, 1.5, 2.3 } do
			kristall(t, CF(0, 3.9, z) * rad(12, 0, (i % 2 == 0) and 6 or -6), 1.5 - i * 0.15, 0.5, if i % 2 == 0 then CYAN2 else VIO2)
		end
		B(t, V(1.0, 0.9, 1.8), CF(0, 2.8, 3.0), P2)
		B(t, V(0.7, 0.6, 1.6), CF(0, 2.5, 4.6), PD)
		B(t, V(0.45, 0.45, 1.2), CF(0, 2.45, 5.9), PD)
		kristall(t, CF(0, 2.5, 6.5) * rad(70, 0, 0), 1.2, 0.45, CYAN2)
		KT.Kristalldrache = { skala = 1.25, teile = t, partikel = { farbe = rgb(140, 220, 255), groesse = 0.4, rate = 12 }, licht = CYAN2 }
	end
end
-- ===== Vulkan (Welt 7) und Gruselwald (Welt 8): nur als Blender-Mesh; der Block gibt die Hoehe vor. Der Phoenix (Boss) ist das groesste Tier. =====
do
	local GLUT = rgb(255, 140, 40)
	local GRUEN, MINT, KUERBIS, EIS = rgb(90, 255, 110), rgb(130, 255, 225), rgb(255, 170, 50), rgb(90, 215, 255)
	local function mesh(id, h, b, rate, licht, farbe, schwebt)
		farbe = farbe or GLUT
		KT[id] = { skala = 1, teile = { { g = V(b, h, b), cf = CFrame.new(0, h / 2, 0), f = rgb(70, 52, 74), name = "Koerper" } }, partikel = { farbe = farbe, groesse = 0.12 + h * 0.014, rate = rate, auftrieb = 1.2 }, licht = licht and farbe or nil, hell = if farbe == GLUT then nil else 0.5, schwebt = schwebt }
	end
	mesh("Lavasalamander", 3.4, 3.4, 3)
	mesh("Magmakaefer", 4.2, 4.2, 3)
	mesh("Flammenschlange", 6.4, 4.5, 4)
	mesh("Feuerwolf", 6.8, 4.6, 7)
	mesh("Magmaraptor", 8.6, 4.4, 6, true)
	mesh("Obsidiannashorn", 7.8, 6, 6, true)
	mesh("Phoenix", 15, 14, 14, true)
	-- Gruselwald (Welt 8), Hoehe samt Schwanz, Geweih und Federhoernern; Boss = Skelett-Hirsch
	mesh("Kuerbisfledermaus", 3.8, 5, 3, true, KUERBIS, true)
	mesh("Laternenratte", 5.2, 5, 3, true, GRUEN)
	mesh("Geistereule", 5.4, 5, 5, true, MINT)
	mesh("Schattenwolf", 7.2, 6, 5, false, GRUEN)
	mesh("Fluchbaumbaer", 9.6, 8, 6, true, GRUEN)
	mesh("Geisterpferd", 9, 6, 9, true, EIS)
	mesh("Skeletthirsch", 15, 10, 14, true, GRUEN)
	-- Gewitterberge (Welt 9), Hoehe samt Hoernern und Fluegeln; Boss = Wolken-Greif
	local STROM, GOLD = rgb(90, 200, 255), rgb(255, 215, 90)
	mesh("Sturmfalke", 4.4, 4.5, 3, false, GOLD)
	mesh("Blitzigel", 3.8, 3.4, 3, true, GOLD)
	mesh("Donnerwidder", 6, 5, 4, true, STROM)
	mesh("Blitzpanther", 6, 4.6, 5, true, STROM)
	mesh("Sturmstier", 8.2, 5.6, 6, true, STROM)
	mesh("Donnerdrache", 11, 11, 9, true, STROM)
	mesh("Wolkengreif", 15, 14, 14, true, GOLD)
	-- Tiefsee (Welt 10); Boss = Krake
	local MEER, LILA, KORALL = rgb(80, 230, 245), rgb(200, 130, 255), rgb(255, 120, 170)
	mesh("Leuchtkrabbe", 3.8, 5, 3, true, MEER)
	mesh("Stachelkugelfisch", 4.6, 4.6, 3, true, LILA, true)
	mesh("Korallenschildkroete", 5.6, 5, 4, true, KORALL)
	mesh("Riesenaal", 6.2, 5, 5, true, MEER)
	mesh("Seedrache", 10.5, 6, 6, true, rgb(255, 160, 70), true)
	mesh("Panzerhai", 9, 6.5, 7, false, MEER)
	mesh("Krake", 15, 13, 14, true, MEER)
	-- Verwuestete Ruinen (Welt 11); Boss = Ketten-Steinloewe
	local SAND, TUERKIS = rgb(255, 200, 90), rgb(80, 235, 225)
	mesh("Steinskarabaeus", 4, 5, 3, true, TUERKIS)
	mesh("Tempelaffe", 5.4, 5, 3, false, TUERKIS)
	mesh("Mumienschakal", 7.4, 4.4, 5, true, TUERKIS)
	mesh("Gargoyle", 8, 8, 5, false, SAND)
	mesh("Skelettschlachtross", 10, 6, 8, true, GRUEN)
	mesh("Steinwaechtertitan", 11, 10, 7, true, SAND)
	mesh("Kettensteinloewe", 14, 11, 14, true, SAND)
	-- Void (Welt 12); Boss = Void-Behemoth
	local RISS, STERN = rgb(255, 107, 245), rgb(127, 227, 255)
	mesh("Schattenkatze", 5.4, 5, 4, true, RISS)
	mesh("Rissrochen", 2.6, 5, 3, true, RISS, true)
	mesh("Vielaugenspinne", 5, 5.6, 4, true, RISS)
	mesh("Voidwurm", 8, 5.6, 5, true, STERN)
	mesh("Voidhirsch", 10.5, 7, 8, true, RISS)
	mesh("Sternenfresserwal", 7, 8, 9, true, STERN, true)
	mesh("Voidbehemoth", 14, 12, 14, true, RISS)
	-- Winterkugel (Event, nur aus der Kugel)
	local SCHNEE, ROT, FROST = rgb(235, 245, 255), rgb(255, 80, 70), rgb(95, 230, 255)
	mesh("Lebkuchenaffe", 5, 5, 3, false, SCHNEE)
	mesh("Geschenkmimik", 5.4, 5, 3, false, GOLD)
	mesh("Krampusziege", 7.4, 5, 4, true, ROT)
	mesh("Zuckersaebelzahn", 7, 5.4, 5, true, ROT)
	mesh("Frostmammut", 11, 8, 8, true, FROST)
	mesh("Frostzerberus", 14, 11, 13, true, FROST)
end
for id, spec in KT do
	if type(spec) == "table" and spec.teile then S[id] = spec end
end

T.Specs = S

local function teil(modell, name, groesse, cf, farbe, material, form, transp)
	local p = Instance.new("Part")
	p.Name = name
	p.Size = groesse
	p.CFrame = cf
	p.Color = farbe
	p.Material = material or Enum.Material.SmoothPlastic
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	if form == "Ball" then p.Shape = Enum.PartType.Ball end
	p.Transparency = transp or 0
	p.Parent = modell
	return p
end

local GOLD, DIAMANT = rgb(255, 196, 50), rgb(160, 225, 255)

function T.bauen(artId, groesse, material, tierId)
	local s = S[artId]
	if not s then return nil end
	local m = Instance.new("Model")
	m.Name = artId
	local wurzel = teil(m, "Wurzel", V(1, 1, 1), CFrame.new(), WEISS, nil, nil, 1)
	m.PrimaryPart = wurzel

	if s.teile then -- freie Teil-Liste (Noppen-Stil, z. B. Kristallhoehle)
		for _, e in s.teile do
			local p
			if e.form == "Keil" then
				p = Instance.new("WedgePart")
			else
				p = Instance.new("Part")
				if e.form == "Ball" then p.Shape = Enum.PartType.Ball end
			end
			p.Name = e.name or "Deko"
			p.Size, p.CFrame, p.Color = e.g, e.cf, e.f
			p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
			p.Transparency = e.t or 0
			if e.neon then
				p.Material = Enum.Material.Neon
			elseif e.glatt then
				p.Material = Enum.Material.SmoothPlastic
				if e.glanz then p.Reflectance = 0.15 end
			else -- Noppen auf allen Flaechen wie bei Bausteinen
				p.Material = Enum.Material.Plastic
				for _, f in { "TopSurface", "BottomSurface", "FrontSurface", "BackSurface", "LeftSurface", "RightSurface" } do p[f] = Enum.SurfaceType.Studs end
			end
			p.Parent = m
		end
	else
	local k, kp = s.koerper, s.kopf
	local bein = s.bein
	local kFarbe = s.farbe
	local kopfFarbe = s.kopfFarbe or kFarbe
	local t = s.transparenz or 0
	local kc = CFrame.new(0, bein + k.Y / 2, 0)
	teil(m, "Koerper", k, kc, kFarbe, nil, nil, t)
	local kopfY = s.kopfY or (bein + k.Y * 0.8 + kp.Y * 0.25)
	local kopfZ = s.kopfZ or -(k.Z / 2 + kp.Z * 0.35)
	local hc = CFrame.new(0, kopfY, kopfZ)
	teil(m, "Kopf", kp, hc, kopfFarbe, nil, nil, t)

	-- Beine
	local d = s.dicke or 0.4
	local bf = s.beinFarbe or kFarbe
	local bx = k.X / 2 - d / 2
	local zs = if s.beine == 0 then {} elseif s.beine == 2 then { 0 } else { -(k.Z / 2 - d / 2), k.Z / 2 - d / 2 }
	for _, z in zs do
		for _, x in { -bx, bx } do
			teil(m, "Bein", V(d, bein + 0.1, d), CFrame.new(x, (bein + 0.1) / 2, z), bf, nil, nil, t)
		end
	end

	-- Augen
	if s.augen == "oben" then
		for _, x in { -kp.X * 0.3, kp.X * 0.3 } do
			teil(m, "Auge", V(0.6, 0.55, 0.6), hc * CFrame.new(x, kp.Y / 2 + 0.2, -kp.Z * 0.2), WEISS)
			teil(m, "Pupille", V(0.3, 0.3, 0.1), hc * CFrame.new(x, kp.Y / 2 + 0.25, -kp.Z * 0.2 - 0.31), SCHWARZ)
		end
	else
		local boese = s.blick == "boese"
		for _, x in { -kp.X * 0.24, kp.X * 0.24 } do
			teil(m, "Auge", V(kp.X * 0.24, kp.Y * 0.3, 0.1), hc * CFrame.new(x, kp.Y * 0.1, -kp.Z / 2 - 0.06), s.augenFarbe or WEISS, if s.augenNeon then Enum.Material.Neon else nil)
			if boese then -- schmale Pupille + schraege Augenbraue (innen tiefer)
				teil(m, "Pupille", V(kp.X * 0.07, kp.Y * 0.22, 0.1), hc * CFrame.new(x, kp.Y * 0.08, -kp.Z / 2 - 0.12), SCHWARZ)
				local braue = teil(m, "Braue", V(kp.X * 0.32, kp.Y * 0.08, 0.14), hc * CFrame.new(x, kp.Y * 0.3, -kp.Z / 2 - 0.1) * CFrame.Angles(0, 0, math.rad(if x < 0 then -20 else 20)),
					(s.beinFarbe or kopfFarbe):Lerp(SCHWARZ, 0.6))
				braue.Transparency = t
			else
				teil(m, "Pupille", V(kp.X * 0.13, kp.Y * 0.18, 0.1), hc * CFrame.new(x, kp.Y * 0.07, -kp.Z / 2 - 0.12), SCHWARZ)
			end
		end
	end

	for _, e in s.extras do
		local basis = if e.an == "kopf" then hc else kc
		local p = teil(m, e.name or "Deko", e.g, basis * CFrame.new(e.p), e.f or (if e.an == "kopf" then kopfFarbe else kFarbe),
			if e.neon then Enum.Material.Neon else e.m, e.form, e.t or t)
		if e.an == "kopf" then p:SetAttribute("AmKopf", true) end -- PetAnimationController: dreht sich mit dem Kopf
		if e.name == "Flaum" and s.partikel == "flaum" then
			local pe = Instance.new("ParticleEmitter")
			pe.Color = ColorSequence.new(WEISS)
			pe.Size = NumberSequence.new(0.25)
			pe.Rate = 4
			pe.Lifetime = NumberRange.new(2, 3)
			pe.Speed = NumberRange.new(1, 2)
			pe.SpreadAngle = Vector2.new(180, 180)
			pe.Acceleration = V(0, 0.5, 0)
			pe.Parent = p
		end
	end
	end -- Block-Bau

	-- Voxel-Mesh aus Blender (ReplicatedStorage.TierMeshes.<Art>, Blender/_Skripte/voxel_tiere_*.py) ersetzt die Bloecke.
	-- Hoehe = Hoehe des Block-Modells, damit Gehege, Blase und Kamera gleich bleiben. Vorne = -Z wie bei den Bloecken.
	local ordnerMeshes = script.Parent:FindFirstChild("TierMeshes")
	local vorlage = ordnerMeshes and ordnerMeshes:FindFirstChild(artId)
	if vorlage then
		local _, groesseBlock = m:GetBoundingBox()
		local h = groesseBlock.Y
		for _, p in m:GetChildren() do
			if p ~= wurzel then p:Destroy() end
		end
		local mp
		if vorlage:IsA("Model") then
			-- mehrteiliges Mesh (z. B. Kristalldrache: Panzer_1..n, Kristall, Haut); groesster Panzer-Teil wird "Koerper"
			local kopie = vorlage:Clone()
			local _, gr = kopie:GetBoundingBox()
			kopie:ScaleTo(kopie:GetScale() * (h / gr.Y))
			local cf, gr2 = kopie:GetBoundingBox()   -- Vorlage hat WorldPivot ohne Drehung -> cf achsparallel
			local groesst = 0
			for _, p in kopie:GetChildren() do
				if p:IsA("BasePart") then
					p.CFrame = CFrame.new(0, gr2.Y / 2, 0) * (cf:Inverse() * p.CFrame)
					p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
					local vol = p.Size.X * p.Size.Y * p.Size.Z
					local glied = p:GetAttribute("Glied")
					local rumpf = p.Name:sub(1, 6) == "Panzer" or (glied == "Body" and p.Material ~= Enum.Material.Neon)
					if rumpf and vol > groesst then groesst, mp = vol, p end
					p.Parent = m
				end
			end
			kopie:Destroy()
			if mp then mp.Name = "Koerper" end
			-- Glieder fuer die Idle-Animation (PetIdle.client.lua): Drehpunkte J_<Teil> (Modellraum bei Skala 1, Boden-Mitte = 0),
			-- Eltern E_<Teil>; die Vorlage speichert sie relativ zur Bounding-Box-Mitte und geteilt durch die Hoehe.
			local glieder = false
			for name, wert in vorlage:GetAttributes() do
				if name:sub(1, 2) == "J_" and typeof(wert) == "Vector3" then
					m:SetAttribute(name, Vector3.new(0, gr2.Y / 2, 0) + wert * gr2.Y)
					m:SetAttribute("E_" .. name:sub(3), vorlage:GetAttribute("E_" .. name:sub(3)) or "")
					glieder = true
				end
			end
			if glieder then game:GetService("CollectionService"):AddTag(m, "PetIdle") end
		else
			mp = vorlage:Clone()
			mp.Name = "Koerper"
			mp.Size = mp.Size * (h / mp.Size.Y)
			mp.CFrame = CFrame.new(0, mp.Size.Y / 2, 0)
			mp.Anchored, mp.CanCollide, mp.CanQuery, mp.CanTouch = true, false, false, false
			mp.Parent = m
		end
		if s.partikel == "flaum" then
			local pe = Instance.new("ParticleEmitter")
			pe.Color = ColorSequence.new(WEISS)
			pe.Size = NumberSequence.new(0.25)
			pe.Rate = 4
			pe.Lifetime = NumberRange.new(2, 3)
			pe.Speed = NumberRange.new(1, 2)
			pe.SpreadAngle = Vector2.new(180, 180)
			pe.Acceleration = V(0, 0.5, 0)
			pe.Parent = mp
		end
		m:SetAttribute("Mesh", true)
	end

	if s.partikel == "nebel" then
		local koerper = m:FindFirstChild("Koerper")
		local pe = Instance.new("ParticleEmitter")
		pe.Color = ColorSequence.new(rgb(200, 215, 235))
		pe.Size = NumberSequence.new(2, 4)
		pe.Transparency = NumberSequence.new(0.6, 1)
		pe.Rate = 5
		pe.Lifetime = NumberRange.new(2, 3)
		pe.Speed = NumberRange.new(0.3, 0.8)
		pe.SpreadAngle = Vector2.new(180, 180)
		pe.Parent = koerper
	end

	if type(s.partikel) == "table" then
		local pt = s.partikel
		local pe = Instance.new("ParticleEmitter")
		pe.Color = ColorSequence.new(pt.farbe)
		pe.Size = NumberSequence.new(pt.groesse or 0.3, 0)
		pe.Transparency = NumberSequence.new(0.1, 1)
		pe.LightEmission = 0.8
		pe.Rate = pt.rate or 6
		pe.Lifetime = NumberRange.new(1.5, 2.5)
		pe.Speed = NumberRange.new(0.5, 1.5)
		pe.SpreadAngle = Vector2.new(180, 180)
		pe.Acceleration = V(0, pt.auftrieb or 0.5, 0)
		pe.Parent = m:FindFirstChild("Koerper")
	end
	if s.licht then
		local l = Instance.new("PointLight")
		l.Color = s.licht
		l.Range = 12
		l.Brightness = s.hell or 1.5 -- farbiges Licht faerbt sonst das ganze Tier
		l.Parent = m:FindFirstChild("Koerper")
	end
	if s.schwebt then m:SetAttribute("Schwebt", true) end

	local Dt = require(script.Parent.Daten)
	local skala = (s.skala or 1) * (if groesse then Dt.Groessen[groesse].skala else 1) * Dt.groessenVariation(tierId)
	if skala ~= 1 then m:ScaleTo(skala) end
	local mat = Dt.Materialien[material or 1]
	if mat and mat.id ~= "" then require(script.Parent.Mutation).anwenden(m, artId, mat.id) end
	m:SetAttribute("Art", artId)
	return m
end

-- Hoehe (Studs) eines gebauten Modells
function T.hoehe(m)
	return m:GetExtentsSize().Y
end

return T
