-- Bubble Safari: PetRevealConfig (ModuleScript). Alle Stellschrauben der Tierenthuellung. Nur Darstellung: Chancen, Werte, Groessen und Belohnung stehen in Daten.lua und am Server.
local D = require(script.Parent:WaitForChild("Daten"))
local function rgb(r, g, b) return Color3.fromRGB(r, g, b) end
local K = {}

K.VORLAUF = 0.45 -- s vor dem Flugende beginnt die Enthuellung (Kamera und Klang gehen weich ueber)

-- Zeiten in s ab der Landung: aus = Blase platzt, luft = Sprung bis zum Aufsetzen, perso = Zeit fuer die Persoenlichkeit, karte = Seltenheit erscheint nach dem Aufsetzen, still = Stille davor
K.STUFEN = {
	Gewoehnlich = { aus = 0.8, luft = 0.46, perso = 1.6, karte = 0.12, still = 0.06, farbe = rgb(225, 245, 255), zweit = rgb(255, 225, 245), dunkel = 0, sterne = 0, tropfen = 12, wucht = 0.35 },
	Ungewoehnlich = { aus = 1.05, luft = 0.56, perso = 2.2, karte = 0.16, still = 0.06, farbe = rgb(120, 240, 120), zweit = rgb(220, 255, 170), dunkel = 0, sterne = 9, tropfen = 15, wucht = 0.45 },
	Selten = { aus = 1.55, luft = 0.75, perso = 2.6, karte = 0.3, still = 0.09, farbe = rgb(90, 170, 255), zweit = rgb(170, 235, 255), dunkel = 0.05, sterne = 9, tropfen = 18, wucht = 0.65 },
	Episch = { aus = 2.25, luft = 0.95, perso = 3, karte = 0.4, still = 0.12, farbe = rgb(190, 110, 255), zweit = rgb(255, 150, 250), dunkel = 0.11, sterne = 12, tropfen = 20, wucht = 0.85 },
	Legendaer = { aus = 3.1, luft = 1.1, perso = 3.4, karte = 0.5, still = 0.2, farbe = rgb(255, 200, 50), zweit = rgb(255, 238, 170), dunkel = 0.13, sterne = 16, tropfen = 24, wucht = 1 },
	Mythisch = { aus = 4.7, luft = 1.25, perso = 3.8, karte = 0.55, still = 0.24, farbe = rgb(255, 90, 170), zweit = rgb(150, 225, 255), dunkel = 0.17, sterne = 20, tropfen = 26, wucht = 1.2 },
}
K.KURZ = 0.45 -- "Schnelle Enthuellung": bekannte gewoehnliche und ungewoehnliche Tiere, Spannung auf diesen Anteil gekuerzt

-- Koerpergroesse: bestimmt Gewicht, Kamera, Landung, Verformung. GROSS und RIESIG sind die Kategorien des Spiels; klein und gewaltig folgen allein aus der sichtbaren Groesse (0,8x bis 1,2x je Tier) und stehen nie als Name da.
K.KOERPER = {
	klein = { schwer = 0, tempo = 1.3, blase = 1.05, beule = 0.7, plus = 0.12, sprung = 1.25, wucht = 0.25, tief = 1.25, nah = 0.94 },
	normal = { schwer = 0.2, tempo = 1, blase = 1.12, beule = 1, plus = 0, sprung = 1, wucht = 0.45, tief = 1, nah = 1 },
	gross = { schwer = 0.55, tempo = 0.86, blase = 1.55, beule = 1.35, plus = 0.18, sprung = 0.72, wucht = 0.85, tief = 0.72, nah = 1.05 },
	riesig = { schwer = 0.85, tempo = 0.7, blase = 2, beule = 1.7, plus = 0.45, sprung = 0.5, wucht = 1.3, tief = 0.58, nah = 1.08 },
	gewaltig = { schwer = 1, tempo = 0.58, blase = 2.5, beule = 2, plus = 0.8, sprung = 0.3, wucht = 1.7, tief = 0.5, nah = 1.1 },
}
function K.koerper(groesse, variation)
	if groesse == 3 then return if variation > 1.07 then "gewaltig" else "riesig" end
	if groesse == 2 then return "gross" end
	return if variation < 0.9 then "klein" else "normal"
end
function K.groesse(res) -- wirkliche sichtbare Groesse gegenueber einem Durchschnittstier
	local v = D.groessenVariation(res.tierId)
	return D.Groessen[res.groesse or 1].skala * v, v
end

K.PERSONEN = { "verspielt", "schuechtern", "stolz", "wild", "magisch", "verschlafen" }
K.PERSON = {
	Wiesenhase = "verspielt", Bluetenlamm = "schuechtern", Blumenigel = "schuechtern", Pusteblumenfuchs = "verspielt", Bluetenhirsch = "stolz", Rosenpfau = "stolz", Fruehlingseinhorn = "magisch",
	Moosmaus = "wild", Fliegenpilzkroete = "verschlafen", Pilzhutwaschbaer = "verspielt", Moosdachs = "verschlafen", Glimmereule = "magisch", Pilzkoenigbaer = "wild", Wurzelgeistelch = "magisch",
	Seerosenfrosch = "verspielt", Schilfente = "stolz", Moosschildkroete = "schuechtern", Nebelotter = "verspielt", Seerosenkrokodil = "wild", Irrlichtreiher = "stolz", Nebelschlange = "magisch",
	Fennek = "verspielt", Kamel = "verschlafen", Chamaeleon = "schuechtern", Wuestenschildkroete = "stolz", Karakal = "wild", Panzerskorpion = "wild", Sphinxkatze = "stolz",
	Pinguin = "verspielt", Schneeeule = "stolz", Polarfuchs = "schuechtern", Robbe = "wild", Schneeleopard = "wild", Eisrentier = "stolz", Yeti = "wild",
	Kristallmaus = "schuechtern", Leuchtfledermaus = "magisch", Edelsteinschildkroete = "verschlafen", Kristallechse = "verspielt", Kristallwolf = "wild", Kristallmotte = "magisch", Kristalldrache = "wild",
}
K.SCHWEBT = { Leuchtfledermaus = 0.35, Kristallmotte = 0.3, Glimmereule = 0.25, Nebelschlange = 0.3 } -- bleibt in der Luft, Hoehe in Koerperhoehen
K.LAUT = { -- Tierlaut (PetRevealSound) und Tonhoehe
	fiep = "Wiesenhase Blumenigel Moosmaus Fennek Kristallmaus Leuchtfledermaus Chamaeleon Kristallechse Pilzhutwaschbaer Nebelotter", ruf = "Bluetenlamm Pusteblumenfuchs Moosdachs Polarfuchs Robbe Kamel Fliegenpilzkroete Seerosenfrosch",
	vogel = "Schilfente Pinguin Schneeeule Glimmereule Irrlichtreiher Rosenpfau", bruell = "Pilzkoenigbaer Seerosenkrokodil Karakal Schneeleopard Yeti Kristallwolf Kristalldrache Panzerskorpion Sphinxkatze",
	zauber = "Bluetenhirsch Fruehlingseinhorn Wurzelgeistelch Nebelschlange Eisrentier Kristallmotte Moosschildkroete Wuestenschildkroete Edelsteinschildkroete",
}
do
	local l = {}
	for laut, arten in K.LAUT do for _, a in string.split(arten, " ") do l[a] = laut end end
	K.LAUT = l
end

-- Augen: Ort (x, y, z ab der Mitte des Koerpers), breit, hoch, Blickrichtung; alles geteilt durch die Koerperhoehe. fell = Farbe der Lider. Aus den Blender-Modellen gemessen, Block-Tiere haben eigene Augenteile.
K.AUGEN = {
	Bluetenlamm = { { -0.1209, 0.1746, -0.4409, 0.1509, 0.1495, -0.1171, 0.0299, -0.9927 }, { 0.1227, 0.175, -0.4379, 0.1509, 0.1495, 0.1855, 0.044, -0.9817 }, fell = rgb(244, 200, 184) },
	Blumenigel = { { -0.1406, -0.0953, -0.5265, 0.1347, 0.115, -0.0942, 0.0458, -0.9945 }, { 0.1361, -0.0953, -0.5265, 0.1347, 0.115, 0.0942, 0.0458, -0.9945 }, fell = rgb(255, 230, 200) },
	Chamaeleon = { { -0.2651, 0.1002, -0.6533, 0.2263, 0.18, -0.4248, 0.0496, -0.9039 }, { 0.2652, 0.1005, -0.6503, 0.2263, 0.18, 0.46, 0.06, -0.8859 }, fell = rgb(160, 204, 72) },
	Edelsteinschildkroete = { { -0.1325, -0.0636, -0.7079, 0.1446, 0.1036, -0.1387, 0.0307, -0.9899 }, { 0.1325, -0.0636, -0.7079, 0.1446, 0.1036, 0.1387, 0.0307, -0.9899 }, fell = rgb(149, 128, 212) },
	Fennek = { { -0.0997, 0.067, -0.5092, 0.1245, 0.0918, -0.1946, 0.0467, -0.9798 }, { 0.0983, 0.0671, -0.5102, 0.1245, 0.0918, 0.1946, 0.0467, -0.9798 }, fell = rgb(255, 178, 76) },
	Fliegenpilzkroete = { { -0.1956, 0.2071, -0.5256, 0.1892, 0.1655, -0.1057, 0.1511, -0.9828 }, { 0.1985, 0.2065, -0.5203, 0.1892, 0.1655, 0.2423, 0.1526, -0.9581 }, fell = rgb(240, 138, 42) },
	Kamel = { { -0.1056, 0.3221, -0.3988, 0.0842, 0.0762, -0.3804, 0.0497, -0.9235 }, { 0.1056, 0.3221, -0.3988, 0.0842, 0.0762, 0.3804, 0.0497, -0.9235 }, fell = rgb(240, 168, 92) },
	Kristalldrache = { { -0.0364, 0.285, -0.4704, 0.1447, 0.0455, -0.4669, 0.051, -0.8829 }, { 0.0364, 0.285, -0.4704, 0.1447, 0.0455, 0.4669, 0.051, -0.8829 }, fell = rgb(76, 50, 172) },
	Kristallechse = { { -0.1224, 0.0818, -0.7051, 0.1228, 0.0802, -0.1763, 0.0454, -0.9833 }, { 0.1227, 0.0818, -0.7067, 0.1228, 0.0802, 0.1763, 0.0454, -0.9833 }, fell = rgb(87, 76, 177) },
	Kristallmaus = { { -0.1013, 0.0555, -0.5235, 0.1228, 0.0857, -0.163, 0.0453, -0.9856 }, { 0.1081, 0.0556, -0.5253, 0.1228, 0.0857, 0.163, 0.0453, -0.9856 }, fell = rgb(130, 104, 204) },
	Kristallmotte = { { -0.0312, 0.2526, -0.2373, 0.229, 0.1089, -0.3332, 0.0604, -0.9409 }, { 0.0312, 0.2526, -0.2373, 0.229, 0.1089, 0.3332, 0.0604, -0.9409 }, fell = rgb(77, 53, 195) },
	Kristallwolf = { { -0.0895, 0.1253, -0.6282, 0.1467, 0.0878, -0.2376, 0.0939, -0.9668 }, { 0.0954, 0.1253, -0.6282, 0.1467, 0.0878, 0.2376, 0.0939, -0.9668 }, fell = rgb(71, 75, 152) },
	Leuchtfledermaus = { { -0.088, 0.0951, -0.4853, 0.1239, 0.0864, -0.163, 0.0453, -0.9856 }, { 0.0884, 0.0952, -0.4871, 0.1239, 0.0864, 0.163, 0.0453, -0.9856 }, fell = rgb(100, 80, 184) },
	Moosdachs = { { -0.1139, 0.1254, -0.5247, 0.1519, 0.1241, -0.3447, 0.1803, -0.9212 }, { 0.1165, 0.1254, -0.5247, 0.1519, 0.1241, 0.3447, 0.1803, -0.9212 }, fell = rgb(58, 50, 48) },
	Moosmaus = { { -0.1236, 0.0392, -0.4303, 0.1469, 0.1369, -0.1156, 0.0789, -0.9902 }, { 0.1182, 0.0391, -0.4287, 0.1469, 0.1369, 0.1485, 0.0793, -0.9857 }, fell = rgb(246, 224, 204) },
	Moosschildkroete = { { -0.1219, 0.042, -0.7261, 0.117, 0.0878, -0.3196, 0.089, -0.9434 }, { 0.1418, 0.042, -0.7261, 0.117, 0.0878, 0.3196, 0.089, -0.9434 }, fell = rgb(140, 134, 112) },
	Nebelotter = { { -0.0827, 0.2971, -0.7039, 0.1384, 0.0814, -0.214, 0.0468, -0.9757 }, { 0.1638, 0.2971, -0.7045, 0.1384, 0.0814, 0.214, 0.0468, -0.9757 }, fell = rgb(176, 126, 102) },
	Pilzhutwaschbaer = { { -0.1329, 0.0342, -0.5079, 0.0923, 0.0871, -0.2347, 0.0478, -0.9709 }, { 0.134, 0.0342, -0.5079, 0.0923, 0.0871, 0.2347, 0.0478, -0.9709 }, fell = rgb(78, 58, 42) },
	Pinguin = { { -0.0943, 0.1339, -0.2844, 0.109, 0.0766, -0.1941, 0.0467, -0.9799 }, { 0.0945, 0.1339, -0.2853, 0.109, 0.0766, 0.1941, 0.0467, -0.9799 }, fell = rgb(36, 58, 140) },
	Polarfuchs = { { -0.1013, 0.1934, -0.5878, 0.1306, 0.0902, -0.2047, 0.0467, -0.9777 }, { 0.111, 0.1935, -0.5884, 0.1306, 0.0902, 0.2047, 0.0467, -0.9777 }, fell = rgb(222, 232, 248) },
	Pusteblumenfuchs = { { -0.1066, 0.1473, -0.4466, 0.1248, 0.1149, -0.1028, 0.047, -0.9936 }, { 0.1063, 0.1473, -0.4466, 0.1248, 0.1149, 0.1028, 0.047, -0.9936 }, fell = rgb(255, 165, 36) },
	Robbe = { { -0.0885, 0.2594, -0.6905, 0.1445, 0.1033, -0.2478, 0.046, -0.9677 }, { 0.1835, 0.2594, -0.6913, 0.1445, 0.1033, 0.2478, 0.046, -0.9677 }, fell = rgb(244, 241, 238) },
	Schilfente = { { -0.084, 0.2049, -0.2868, 0.0832, 0.0736, -0.2708, 0.0437, -0.9616 }, { 0.1516, 0.2049, -0.2868, 0.0832, 0.0736, 0.2708, 0.0437, -0.9616 }, fell = rgb(62, 142, 58) },
	Schneeeule = { { -0.11, 0.1851, -0.4292, 0.1331, 0.0984, -0.2173, 0.0468, -0.975 }, { 0.1102, 0.1851, -0.4301, 0.1331, 0.0984, 0.2173, 0.0468, -0.975 }, fell = rgb(168, 180, 220) },
	Seerosenfrosch = { { -0.2308, 0.0877, -0.4459, 0.1588, 0.1192, -0.1913, 0.0944, -0.977 }, { 0.2308, 0.0877, -0.4459, 0.1588, 0.1192, 0.1913, 0.0944, -0.977 }, fell = rgb(108, 168, 56) },
	Wiesenhase = { { -0.1119, -0.0241, -0.3561, 0.1299, 0.1426, -0.048, 0.0775, -0.9958 }, { 0.1138, -0.0242, -0.3547, 0.1299, 0.1426, 0.0851, 0.078, -0.9933 }, fell = rgb(248, 220, 199) },
	Wuestenschildkroete = { { -0.1266, 0.1083, -0.6768, 0.1541, 0.1243, -0.1718, 0.0935, -0.9807 }, { 0.1267, 0.1083, -0.6773, 0.1541, 0.1243, 0.1718, 0.0935, -0.9807 }, fell = rgb(240, 176, 106) },
	Karakal = { { -0.0615, 0.056, -0.572, 0.075, 0.04, -0.3, 0.05, -0.95 }, { 0.0615, 0.056, -0.572, 0.075, 0.04, 0.3, 0.05, -0.95 }, w = true, fell = rgb(160, 128, 96) },
	Sphinxkatze = { { -0.0618, 0.1053, -0.562, 0.08, 0.045, -0.3, 0.05, -0.95 }, { 0.0618, 0.1053, -0.562, 0.08, 0.045, 0.3, 0.05, -0.95 }, w = true, fell = rgb(170, 140, 106) },
	Panzerskorpion = { { -0.0377, -0.285, -0.197, 0.03, 0.045, -0.3, 0.05, -0.95 }, { 0.0377, -0.285, -0.197, 0.03, 0.045, 0.3, 0.05, -0.95 }, w = true },
	Fruehlingseinhorn = { { -0.066, 0.198, -0.352, 0.075, 0.05, -0.75, 0.05, -0.95 }, { 0.066, 0.198, -0.352, 0.075, 0.05, 0.75, 0.05, -0.95 }, w = true, fell = rgb(224, 220, 240) },
	Rosenpfau = { { -0.0486, 0.24, -0.249, 0.035, 0.045, -0.3, 0.05, -0.95 }, { 0.0486, 0.24, -0.249, 0.035, 0.045, 0.3, 0.05, -0.95 }, w = true, fell = rgb(22, 70, 232) },
	Bluetenhirsch = { { -0.0413, 0.07, -0.216, 0.05, 0.035, -0.3, 0.05, -0.95 }, { 0.0413, 0.07, -0.216, 0.05, 0.035, 0.3, 0.05, -0.95 }, w = true, fell = rgb(186, 124, 70) },
}

return K
