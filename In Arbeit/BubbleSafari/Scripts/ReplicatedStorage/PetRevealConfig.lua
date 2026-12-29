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
K.ABLAUF = { K.STUFEN.Gewoehnlich, K.STUFEN.Ungewoehnlich, K.STUFEN.Selten, K.STUFEN.Episch, K.STUFEN.Legendaer, K.STUFEN.Mythisch } -- Zeiten nach Stufe (D.Platz), Farben nach Seltenheit
-- Kosmisch bis Goettlich: gleicher Ablauf wie Mythisch, eigene Farben
for name, f in { Kosmisch = { rgb(125, 95, 255), rgb(90, 190, 255) }, Geheim = { rgb(205, 210, 235), rgb(120, 110, 165) }, Ewig = { rgb(50, 235, 210), rgb(120, 200, 255) }, Goettlich = { rgb(255, 222, 110), rgb(255, 250, 225) } } do
	local st = table.clone(K.STUFEN.Mythisch)
	st.farbe, st.zweit = f[1], f[2]
	K.STUFEN[name] = st
end
-- Eigene Anfaenge (Szene bis das Tier herauskommt, danach laeuft alles wie immer). Links: Seltenheit oder Tierart, rechts: Name aus K.SZENE. Leer = niemand bekommt sie.
K.SZENEN = {}
K.SZENE = { -- modul = ModuleScript, laut = Lautstaerke je Ton (Toene in PetRevealSound.SZENEN)
	Dimensionsbruch = { modul = "IntroDimensionBreak", laut = { flirr = 0.45, knack1 = 0.7, knack2 = 0.8, knack3 = 0.95, aufriss = 1, auge = 1, sog = 0.85, bruch = 1.1, tunnel = 0.8, loch = 0.8, schritt = 0.75, hieb = 1, einschlag = 1.1, zu = 0.8 } },
	Goetter = { modul = "IntroGoetter", laut = { saeule = 0.7, zeichen = 0.4, laden = 0.5, strahl = 0.9, chor = 0.85, tor = 0.7, pauke = 1, fluegel = 0.7, sturz = 0.7, einschlag = 1, grollen = 0.6, klopf = 0.95, aufbruch = 1, herz = 0.7, donner = 0.6 } },
	Meteor = { modul = "IntroMeteor", laut = { feder = 0.5, start = 0.9, wolke = 0.7, stille = 0.45, riese = 0.9, riss = 0.6, auge = 1, herz = 0.8, sog = 0.7, zuendung = 0.95, ritt = 0.9, pfeifen = 0.6, einschlag = 1.1, knack = 0.8, ausbruch = 1, glut = 0.5, stampf = 0.6 } },
	Zeit = { modul = "IntroZeit", laut = { wabern = 0.6, platzen = 0.95, tock = 1.1, stille = 0.35, vorbei = 0.4, auge = 0.95, eintauchen = 0.9, unterwasser = 0.8, herz = 0.7, tick = 0.9, schlund = 0.9, rueckwaerts = 0.95, glanz = 0.55, welle = 1.1, regen = 0.4, stampf = 0.6 } },
	Kueken = { modul = "IntroKueken", laut = { wackeln = 0.5, plopp = 0.7, plumps = 0.6, tadaa = 0.8, grille = 0.35, klack = 0.55, berg = 1, donner = 0.9, knurr = 1, schluck = 0.6, panik = 0.6, sprung = 0.95, pfeifen = 0.6, schirm = 0.6, einschlag = 1.15, patsch = 0.85, quietsch = 0.5 } },
}
K.SZENEN_ZUFALL = { "Dimensionsbruch", "Goetter", "Meteor", "Zeit", "Kueken" } -- laufen bei den zwei seltensten Tieren jeder Welt (Platz 6 und 7), alle gleich oft, nie zweimal dieselbe hintereinander
local letzteSzene
function K.szene(res) -- lost aus: je Enthuellung nur einmal aufrufen
	local fest = K.SZENEN[res.art] or K.SZENEN[res.selten]
	if fest then return fest end
	local t = D.Tiere[res.art]
	if not (t and t.platz and t.platz >= 6) then return nil end
	local auswahl = {}
	for _, n in K.SZENEN_ZUFALL do if n ~= letzteSzene then table.insert(auswahl, n) end end
	letzteSzene = auswahl[math.random(#auswahl)]
	return letzteSzene
end
K.KURZ = 0.45 -- "Schnelle Enthuellung": bekannte Tiere auf Platz 1 bis 3 ihrer Welt, Spannung auf diesen Anteil gekuerzt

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
	Lavasalamander = "verspielt", Magmakaefer = "schuechtern", Flammenschlange = "wild", Feuerwolf = "wild", Magmaraptor = "wild", Obsidiannashorn = "stolz", Phoenix = "stolz",
	Kuerbisfledermaus = "verspielt", Laternenratte = "schuechtern", Geistereule = "magisch", Schattenwolf = "wild", Fluchbaumbaer = "wild", Geisterpferd = "stolz", Skeletthirsch = "magisch",
	Sturmfalke = "stolz", Blitzigel = "schuechtern", Donnerwidder = "stolz", Blitzpanther = "wild", Sturmstier = "wild", Donnerdrache = "wild", Wolkengreif = "stolz",
	Leuchtkrabbe = "schuechtern", Stachelkugelfisch = "wild", Korallenschildkroete = "verschlafen", Riesenaal = "wild", Seedrache = "stolz", Panzerhai = "wild", Krake = "wild",
	Steinskarabaeus = "verschlafen", Tempelaffe = "verspielt", Mumienschakal = "stolz", Gargoyle = "wild", Skelettschlachtross = "magisch", Steinwaechtertitan = "stolz", Kettensteinloewe = "wild",
	Schattenkatze = "wild", Rissrochen = "verspielt", Vielaugenspinne = "schuechtern", Voidwurm = "wild", Voidhirsch = "magisch", Sternenfresserwal = "stolz", Voidbehemoth = "wild",
	Lebkuchenaffe = "verspielt", Geschenkmimik = "wild", Krampusziege = "wild", Zuckersaebelzahn = "wild", Frostmammut = "stolz", Frostzerberus = "wild",
}
K.SCHWEBT = { Leuchtfledermaus = 0.35, Kristallmotte = 0.3, Glimmereule = 0.25, Nebelschlange = 0.3, Kuerbisfledermaus = 0.3, Stachelkugelfisch = 0.3, Seedrache = 0.25, Rissrochen = 0.6, Sternenfresserwal = 0.25 } -- bleibt in der Luft, Hoehe in Koerperhoehen
K.LAUT = { -- Tierlaut (PetRevealSound) und Tonhoehe
	fiep = "Wiesenhase Blumenigel Moosmaus Fennek Kristallmaus Leuchtfledermaus Chamaeleon Kristallechse Pilzhutwaschbaer Nebelotter Lavasalamander Magmakaefer Kuerbisfledermaus Laternenratte Blitzigel Lebkuchenaffe Leuchtkrabbe Stachelkugelfisch Steinskarabaeus Tempelaffe Vielaugenspinne", ruf = "Bluetenlamm Pusteblumenfuchs Moosdachs Polarfuchs Robbe Kamel Fliegenpilzkroete Seerosenfrosch",
	vogel = "Schilfente Pinguin Schneeeule Glimmereule Irrlichtreiher Rosenpfau Phoenix Geistereule Sturmfalke Wolkengreif", bruell = "Pilzkoenigbaer Seerosenkrokodil Karakal Schneeleopard Yeti Kristallwolf Kristalldrache Panzerskorpion Sphinxkatze Flammenschlange Feuerwolf Magmaraptor Obsidiannashorn Schattenwolf Fluchbaumbaer Donnerwidder Blitzpanther Sturmstier Donnerdrache Riesenaal Seedrache Panzerhai Krake Geschenkmimik Krampusziege Zuckersaebelzahn Frostmammut Frostzerberus Mumienschakal Gargoyle Steinwaechtertitan Kettensteinloewe Schattenkatze Voidwurm Voidbehemoth",
	zauber = "Bluetenhirsch Fruehlingseinhorn Wurzelgeistelch Nebelschlange Eisrentier Kristallmotte Moosschildkroete Wuestenschildkroete Edelsteinschildkroete Geisterpferd Skeletthirsch Korallenschildkroete Skelettschlachtross Rissrochen Voidhirsch Sternenfresserwal",
}
do
	local l = {}
	for laut, arten in K.LAUT do for _, a in string.split(arten, " ") do l[a] = laut end end
	K.LAUT = l
end

-- Augen: Ort (x, y, z ab der Mitte des Koerpers), breit, hoch, Blickrichtung; alles geteilt durch die Koerperhoehe. fell = Farbe der Lider. Aus den Blender-Modellen gemessen, Block-Tiere haben eigene Augenteile.
K.AUGEN = { -- vier Augen = zwei Koepfe: 1 und 2 an Head, 3 und 4 an Head2 (Zerberus: 3/4 HeadL, 5/6 HeadR)
	Steinskarabaeus = { { 0.138, -0.1754, -0.5967, 0.1531, 0.1002, 0.2924, 0.0259, -0.956 }, { -0.138, -0.1754, -0.5967, 0.1531, 0.1002, -0.2924, 0.0259, -0.9559 }, fell = rgb(117, 108, 98) },
	Tempelaffe = { { 0.0904, 0.1124, -0.3684, 0.1153, 0.0842, 0.3086, -0.0191, -0.951 }, { -0.0904, 0.1124, -0.3684, 0.1153, 0.0842, -0.3086, -0.0191, -0.951 }, fell = rgb(117, 109, 96) },
	Mumienschakal = { { 0.0563, 0.2119, -0.419, 0.0754, 0.0707, 0.3681, 0.1532, -0.9171 }, { -0.0563, 0.2119, -0.419, 0.0754, 0.0706, -0.3681, 0.1532, -0.9171 }, fell = rgb(84, 90, 110) },
	Gargoyle = { { 0.0593, 0.1197, -0.356, 0.1094, 0.0726, 0.4134, 0.0804, -0.907 }, { -0.0593, 0.1197, -0.356, 0.1094, 0.0726, -0.4134, 0.0804, -0.907 }, fell = rgb(135, 128, 118) },
	Skelettschlachtross = { { 0.0414, 0.2909, -0.42, 0.0666, 0.074, 0.6094, 0.0261, -0.7924 }, { -0.0424, 0.2909, -0.42, 0.0666, 0.0739, -0.6094, 0.0262, -0.7924 }, fell = rgb(220, 205, 164) },
	Steinwaechtertitan = { { 0.0692, 0.1775, -0.2165, 0.0986, 0.0527, 0.3082, -0.0122, -0.9513 }, { -0.0694, 0.1775, -0.2166, 0.0986, 0.0527, -0.3082, -0.0122, -0.9513 }, fell = rgb(92, 83, 77) },
	Kettensteinloewe = { { 0.0811, 0.2002, -0.5193, 0.11, 0.1089, 0.2442, 0.1014, -0.9644 }, { -0.0813, 0.2002, -0.5193, 0.11, 0.1089, -0.2442, 0.1014, -0.9644 }, fell = rgb(248, 204, 80) },
	Schattenkatze = { { 0.1151, -0.0818, -0.5901, 0.1425, 0.0822, 0.3618, -0.0828, -0.9286 }, { -0.115, -0.0818, -0.5902, 0.1425, 0.0822, -0.3618, -0.0827, -0.9286 }, fell = rgb(94, 66, 153) },
	Rissrochen = { { 0.3089, -0.152, -1.4812, 0.3977, 0.2219, 0.4435, -0.0424, -0.8953 }, { -0.3089, -0.152, -1.4812, 0.3977, 0.2219, -0.4435, -0.0424, -0.8953 }, fell = rgb(94, 66, 153) },
	Vielaugenspinne = { { 0.1298, -0.0517, -0.6274, 0.102, 0.102, 0.0391, -0.0108, -0.9992 }, { 0.2013, 0.0547, -0.5788, 0.101, 0.101, 0.1139, 0.094, -0.989 }, { 0, 0.1052, -0.6248, 0.17, 0.17, 0, 0.1698, -0.9855 }, { -0.2008, 0.0547, -0.5783, 0.101, 0.101, -0.1139, 0.0939, -0.989 }, { -0.1332, -0.0528, -0.6343, 0.102, 0.102, -0.039, -0.0112, -0.9992 }, fell = rgb(94, 66, 153) },
	Voidwurm = { { 0.1083, 0.2006, -0.4912, 0.1302, 0.071, 0.4719, -0.0861, -0.8774 }, { -0.1093, 0.2006, -0.4923, 0.1301, 0.0709, -0.4716, -0.086, -0.8776 }, fell = rgb(94, 66, 153) },
	Voidhirsch = { { 0.0455, 0.1624, -0.2967, 0.0683, 0.0427, 0.6411, 0.0461, -0.7661 }, { -0.0451, 0.1624, -0.2962, 0.0683, 0.0427, -0.6411, 0.0461, -0.7661 }, fell = rgb(98, 68, 154) },
	Sternenfresserwal = { { 0.2576, 0.0007, -0.9849, 0.2302, 0.121, 0.5254, -0.0635, -0.8485 }, { -0.2589, 0.0008, -0.9867, 0.23, 0.121, -0.5255, -0.0634, -0.8485 }, fell = rgb(66, 71, 172) },
	Voidbehemoth = { { 0.0725, 0.1265, -0.4392, 0.1097, 0.0639, 0.4297, -0.0525, -0.9014 }, { -0.0725, 0.1265, -0.439, 0.1097, 0.0639, -0.4297, -0.0525, -0.9014 }, fell = rgb(104, 54, 162) },
	Lebkuchenaffe = { { 0.0956, 0.0834, -0.5613, 0.1224, 0.1047, 0.393, -0.0177, -0.9194 }, { -0.0968, 0.0834, -0.5675, 0.1225, 0.1047, -0.393, -0.0153, -0.9194 }, fell = rgb(222, 154, 94) },
	Geschenkmimik = { { 0.1171, 0.0305, -0.1485, 0.1221, 0.0702, 0.5638, -0.094, -0.8205 }, { -0.1171, 0.0305, -0.1485, 0.122, 0.0702, -0.5639, -0.094, -0.8205 }, fell = rgb(30, 12, 20) },
	Krampusziege = { { 0.0888, 0.102, -0.4757, 0.1016, 0.0824, 0.4423, -0.0256, -0.8965 }, { -0.0887, 0.102, -0.476, 0.1014, 0.0825, -0.4406, -0.0269, -0.8973 }, fell = rgb(62, 57, 73) },
	Zuckersaebelzahn = { { 0.131, 0.1371, -0.6587, 0.1399, 0.1048, 0.4775, -0.0273, -0.8782 }, { -0.131, 0.1374, -0.681, 0.1404, 0.1044, -0.4824, -0.0253, -0.8756 }, fell = rgb(55, 50, 63) },
	Frostmammut = { { 0.1273, 0.1728, -0.4015, 0.0824, 0.0669, 0.3939, 0.0841, -0.9153 }, { -0.1121, 0.1676, -0.4014, 0.0835, 0.0659, -0.3963, 0.085, -0.9142 }, fell = rgb(168, 147, 140) },
	Frostzerberus = { { 0.0915, 0.2513, -0.4879, 0.101, 0.0783, 0.483, -0.0358, -0.8749 }, { -0.092, 0.2513, -0.4872, 0.1011, 0.0783, -0.4843, -0.036, -0.8742 }, { -0.3598, 0.1552, -0.5253, 0.0815, 0.0658, -0.1438, -0.1003, -0.9845 }, { -0.4835, 0.1552, -0.4355, 0.0815, 0.0658, -0.8919, -0.1003, -0.441 }, { 0.4835, 0.1552, -0.4354, 0.0815, 0.0658, 0.8919, -0.1003, -0.441 }, { 0.3598, 0.1552, -0.5254, 0.0815, 0.0658, 0.1438, -0.1003, -0.9845 }, fell = rgb(59, 54, 72) },
	Leuchtkrabbe = { { 0.1742, 0.1617, -0.4422, 0.1854, 0.1928, 0.2948, 0.024, -0.9552 }, { -0.1742, 0.1617, -0.4422, 0.1854, 0.1928, -0.2948, 0.024, -0.9552 }, fell = rgb(26, 36, 80) }, -- Stielaugen: an FuehlerR und FuehlerL
	Stachelkugelfisch = { { 0.1626, 0.0038, -0.4427, 0.1645, 0.1728, 0.3077, 0.1087, -0.9452 }, { -0.1626, 0.0038, -0.4427, 0.1645, 0.1728, -0.3077, 0.1087, -0.9452 }, fell = rgb(70, 68, 172) },
	Korallenschildkroete = { { 0.1205, -0.1247, -0.4986, 0.1005, 0.066, 0.4443, -0.0103, -0.8958 }, { -0.1205, -0.1247, -0.4986, 0.1005, 0.066, -0.4444, -0.0103, -0.8958 }, fell = rgb(56, 178, 146) },
	Riesenaal = { { 0.1162, 0.1312, -0.795, 0.1464, 0.1034, 0.3598, 0.0096, -0.933 }, { -0.1279, 0.1287, -0.7956, 0.1483, 0.1032, -0.3545, 0.0099, -0.935 }, fell = rgb(70, 88, 220) },
	Seedrache = { { 0.1002, 0.1864, -0.2055, 0.1206, 0.0854, 0.3697, -0.0188, -0.929 }, { -0.0952, 0.1878, -0.2049, 0.123, 0.0863, -0.3722, -0.0257, -0.9278 }, fell = rgb(168, 52, 114) },
	Panzerhai = { { 0.1898, 0.0278, -0.4553, 0.1171, 0.0809, 0.4632, -0.1006, -0.8805 }, { -0.1899, 0.0278, -0.4552, 0.1171, 0.0809, -0.4634, -0.1006, -0.8804 }, fell = rgb(47, 79, 138) },
	Krake = { { 0.1188, 0.08, -0.2776, 0.0966, 0.0684, 0.4043, -0.0354, -0.914 }, { -0.1188, 0.08, -0.2776, 0.0966, 0.0684, -0.4043, -0.0354, -0.914 }, fell = rgb(68, 100, 240) },
	Sturmfalke = { { 0.0809, 0.2515, -0.4111, 0.0934, 0.0708, 0.3941, -0.0495, -0.9177 }, { -0.0809, 0.2517, -0.4087, 0.0933, 0.0708, -0.3933, -0.0504, -0.918 }, fell = rgb(133, 135, 162) },
	Blitzigel = { { 0.1424, -0.0151, -0.5187, 0.1176, 0.0697, 0.5215, 0.0652, -0.8508 }, { -0.1434, -0.0156, -0.519, 0.1169, 0.0697, -0.5159, 0.0582, -0.8546 }, fell = rgb(85, 104, 184) },
	Donnerwidder = { { 0.0846, 0.1583, -0.4208, 0.0813, 0.0687, 0.3591, -0.0367, -0.9326 }, { -0.0847, 0.1585, -0.4212, 0.0813, 0.0686, -0.3585, -0.0359, -0.9328 }, fell = rgb(218, 218, 234) },
	Blitzpanther = { { 0.1127, 0.025, -0.6819, 0.1259, 0.0902, 0.5216, -0.0645, -0.8507 }, { -0.1127, 0.0253, -0.6826, 0.1256, 0.0907, -0.5187, -0.0684, -0.8522 }, fell = rgb(36, 80, 204) },
	Sturmstier = { { 0.105, 0.0138, -0.5265, 0.0986, 0.0792, 0.4393, -0.0022, -0.8984 }, { -0.1045, 0.0138, -0.5279, 0.0982, 0.0792, -0.4339, -0.0055, -0.9009 }, fell = rgb(94, 76, 88) },
	Donnerdrache = { { -0.1114, 0.3299, -0.4821, 0.0643, 0.0532, 0.6458, 0.0295, -0.763 }, { -0.1982, 0.3302, -0.4821, 0.0609, 0.0536, -0.661, 0.073, -0.7468 }, { 0.198, 0.3305, -0.4815, 0.061, 0.0535, 0.6612, 0.0736, -0.7466 }, { 0.1113, 0.33, -0.4819, 0.0644, 0.0532, -0.6463, 0.0297, -0.7625 }, fell = rgb(66, 96, 218) },
	Wolkengreif = { { 0.0703, 0.1455, -0.4358, 0.0725, 0.0561, 0.3887, -0.0313, -0.9208 }, { -0.0703, 0.1452, -0.4361, 0.0725, 0.0561, -0.3875, -0.0299, -0.9214 }, fell = rgb(47, 63, 144) },
	Fluchbaumbaer = { { 0.0615, 0.1842, -0.228, 0.0824, 0.0831, 0.4966, 0.0094, -0.8679 }, { -0.0614, 0.1845, -0.2244, 0.0823, 0.0831, -0.4945, 0.0074, -0.8691 }, fell = rgb(88, 56, 38) },
	Geistereule = { { 0.0822, 0.0851, -0.3634, 0.086, 0.086, 0.3399, 0.1261, -0.932 }, { -0.0815, 0.0837, -0.3701, 0.086, 0.086, -0.3244, 0.072, -0.9432 }, fell = rgb(44, 72, 77) },
	Geisterpferd = { { 0.0655, 0.2582, -0.5227, 0.0809, 0.0657, 0.479, -0.1009, -0.872 }, { -0.0655, 0.2578, -0.5166, 0.0809, 0.0655, -0.4783, -0.1009, -0.8724 }, fell = rgb(244, 238, 226) },
	Kuerbisfledermaus = { { 0.1144, -0.0183, -0.4208, 0.1485, 0.1085, 0.4415, 0.0191, -0.8971 }, { -0.1144, -0.0183, -0.4208, 0.1485, 0.1085, -0.4415, 0.019, -0.8971 }, fell = rgb(180, 73, 12) },
	Laternenratte = { { 0.0985, -0.1473, -0.4576, 0.0991, 0.0819, 0.4746, 0.0165, -0.8801 }, { -0.0969, -0.1489, -0.4626, 0.0951, 0.081, -0.4233, -0.0244, -0.9057 }, fell = rgb(166, 152, 178) },
	Schattenwolf = { { 0.1078, 0.0306, -0.6069, 0.1115, 0.0835, 0.4954, -0.0108, -0.8686 }, { -0.1082, 0.0304, -0.6087, 0.1109, 0.0836, -0.4877, -0.0132, -0.8729 }, fell = rgb(142, 128, 166) },
	Skeletthirsch = { { 0.0427, 0.1143, -0.3371, 0.0591, 0.0619, 0.5754, -0.0653, -0.8153 }, { -0.0448, 0.1144, -0.3461, 0.0592, 0.0619, -0.5747, -0.0647, -0.8158 }, fell = rgb(228, 218, 202) },
	Bluetenhirsch = { { 0.0665, 0.1131, -0.2601, 0.0517, 0.0618, 0.4127, 0.0457, -0.9097 }, { -0.0674, 0.1127, -0.2634, 0.0512, 0.0615, -0.3982, 0.0347, -0.9166 }, fell = rgb(238, 154, 42) },
	Bluetenlamm = { { 0.1302, 0.1379, -0.3895, 0.0982, 0.1218, 0.2189, 0.0759, -0.9728 }, { -0.1389, 0.1339, -0.3946, 0.0957, 0.1217, -0.1802, -0.038, -0.9829 }, fell = rgb(251, 226, 212) },
	Blumenigel = { { 0.1854, -0.1181, -0.5448, 0.1037, 0.1325, 0.2794, 0.0214, -0.9599 }, { -0.1865, -0.1116, -0.5693, 0.1034, 0.131, -0.2568, -0.0102, -0.9664 }, fell = rgb(246, 217, 180) },
	Chamaeleon = { { 0.21, 0.0447, -0.6886, 0.1484, 0.1598, 0.3857, 0.1003, -0.9172 }, { -0.2058, 0.0461, -0.717, 0.1413, 0.1602, -0.3358, 0.0341, -0.9413 }, fell = rgb(134, 190, 76) },
	Edelsteinschildkroete = { { 0.1556, -0.0815, -0.5919, 0.0723, 0.0969, -0.0015, -0.0053, -1 }, { -0.1557, -0.0815, -0.5922, 0.0723, 0.0941, 0.0012, -0.0155, -0.9999 }, fell = rgb(134, 120, 184) },
	Eisrentier = { { 0.0626, 0.1176, -0.3211, 0.0646, 0.0323, 0.4829, 0.072, -0.8727 }, { -0.0627, 0.1177, -0.3191, 0.0646, 0.0323, -0.4827, 0.0718, -0.8729 }, fell = rgb(148, 105, 78) },
	Fennek = { { 0.0811, 0.0135, -0.4843, 0.079, 0.0921, 0.297, 0.0688, -0.9524 }, { -0.0878, 0.0207, -0.4878, 0.0783, 0.0999, -0.2418, 0.1449, -0.9594 }, fell = rgb(255, 236, 212) },
	Fliegenpilzkroete = { { 0.1952, 0.1749, -0.4934, 0.1715, 0.1557, 0.2955, 0.1542, -0.9428 }, { -0.1862, 0.1757, -0.524, 0.1619, 0.1593, -0.2092, 0.1514, -0.9661 }, fell = rgb(232, 112, 42) },
	Fruehlingseinhorn = { { 0.0998, 0.202, -0.4143, 0.0711, 0.084, 0.4055, -0.0378, -0.9133 }, { -0.0982, 0.2019, -0.4121, 0.0711, 0.084, -0.4056, -0.0371, -0.9133 }, fell = rgb(233, 218, 238) },
	Glimmereule = { { 0.109, 0.0612, -0.3222, 0.111, 0.1134, 0.1995, 0.156, -0.9674 }, { -0.1091, 0.0612, -0.3221, 0.111, 0.1134, -0.1995, 0.156, -0.9674 }, fell = rgb(74, 42, 20) },
	Irrlichtreiher = { { 0.0848, 0.3415, -0.1088, 0.0596, 0.0426, 0.6444, 0.0292, -0.7642 }, { -0.0874, 0.3414, -0.1117, 0.0597, 0.0424, -0.6436, 0.0307, -0.7647 }, fell = rgb(58, 90, 140) },
	Kamel = { { 0.0636, 0.3388, -0.3762, 0.0715, 0.0731, 0.5859, -0.0008, -0.8104 }, { -0.0632, 0.3399, -0.3722, 0.0713, 0.0733, -0.5798, 0.004, -0.8148 }, fell = rgb(232, 164, 92) },
	Karakal = { { 0.0671, 0.1401, -0.7337, 0.0681, 0.0349, 0.3505, 0.1108, -0.93 }, { -0.0666, 0.1395, -0.73, 0.0689, 0.035, -0.3689, 0.1191, -0.9218 }, fell = rgb(248, 210, 156) },
	Kristalldrache = { { 0.0871, 0.2851, -0.5047, 0.0659, 0.0353, 0.5039, 0.0723, -0.8607 }, { -0.087, 0.2855, -0.5049, 0.0659, 0.0354, -0.5023, 0.0723, -0.8617 }, fell = rgb(94, 64, 184) },
	Kristallechse = { { 0.1516, 0.1303, -0.7315, 0.1162, 0.0958, 0.4736, 0.0813, -0.877 }, { -0.1523, 0.1455, -0.7396, 0.1106, 0.1076, -0.3446, 0.15, -0.9267 }, fell = rgb(74, 62, 120) },
	Kristallmaus = { { 0.105, 0.032, -0.5358, 0.0778, 0.1047, 0.2889, 0.1524, -0.9451 }, { -0.1041, 0.0329, -0.5368, 0.0736, 0.1059, -0.2376, 0.1154, -0.9645 }, fell = rgb(130, 114, 180) },
	Kristallmotte = { { 0.0892, 0.0886, -0.2798, 0.0988, 0.102, 0.3516, 0.0461, -0.935 }, { -0.0867, 0.093, -0.3094, 0.0967, 0.1076, -0.1674, 0.0987, -0.9809 }, fell = rgb(92, 60, 168) },
	Kristallwolf = { { 0.0936, 0.1143, -0.6087, 0.0792, 0.0681, 0.2938, -0.0272, -0.9555 }, { -0.0935, 0.1142, -0.6086, 0.0792, 0.0681, -0.2938, -0.0272, -0.9555 }, fell = rgb(70, 72, 164) },
	Leuchtfledermaus = { { 0.0996, 0.0796, -0.5083, 0.0765, 0.0882, 0.2927, 0.1516, -0.9441 }, { -0.0882, 0.08, -0.521, 0.0754, 0.0873, -0.2439, 0.1509, -0.958 }, fell = rgb(92, 76, 144) },
	Moosdachs = { { 0.1282, 0.0375, -0.5158, 0.0752, 0.1109, 0.2636, 0.1516, -0.9526 }, { -0.1174, 0.0413, -0.5337, 0.0734, 0.1118, -0.2199, 0.0979, -0.9706 }, fell = rgb(244, 226, 210) },
	Moosmaus = { { 0.14, 0.0347, -0.4108, 0.1024, 0.1439, 0.2378, 0.1112, -0.9649 }, { -0.1365, 0.0394, -0.4243, 0.102, 0.144, -0.2254, 0.1133, -0.9676 }, fell = rgb(160, 126, 104) },
	Moosschildkroete = { { 0.1797, -0.0535, -0.6489, 0.1246, 0.1596, 0.3613, 0.1504, -0.9202 }, { -0.1728, -0.0539, -0.6659, 0.1198, 0.1556, -0.3214, 0.1378, -0.9369 }, fell = rgb(102, 114, 106) },
	Nebelotter = { { 0.1169, 0.3199, -0.5732, 0.1053, 0.1162, 0.3057, 0.1502, -0.9402 }, { -0.1152, 0.3192, -0.5859, 0.1014, 0.1147, -0.2454, 0.1006, -0.9642 }, fell = rgb(138, 100, 88) },
	Nebelschlange = { { 0.1756, 0.2947, -0.5622, 0.1027, 0.0771, 0.45, 0.0034, -0.893 }, { -0.1756, 0.2947, -0.5622, 0.1027, 0.0771, -0.45, 0.0034, -0.893 }, fell = rgb(62, 148, 160) },
	Panzerskorpion = { { 0.0762, -0.221, -0.3052, 0.0737, 0.0769, 0.1429, 0.1511, -0.9781 }, { -0.0749, -0.2251, -0.3044, 0.0716, 0.0749, -0.142, 0.1511, -0.9783 }, fell = rgb(206, 154, 98) },
	Pilzhutwaschbaer = { { 0.1321, 0.0271, -0.4402, 0.0856, 0.0908, 0.2772, 0.0757, -0.9578 }, { -0.1171, 0.0175, -0.4399, 0.085, 0.0883, -0.2668, 0.0553, -0.9621 }, fell = rgb(58, 48, 51) },
	Pilzkoenigbaer = { { 0.1276, 0.1568, -0.399, 0.0837, 0.0501, 0.3251, 0.0089, -0.9456 }, { -0.1356, 0.1573, -0.4123, 0.0839, 0.0501, -0.332, 0.0155, -0.9432 }, fell = rgb(104, 60, 32) },
	Pinguin = { { 0.0859, 0.1533, -0.2869, 0.0831, 0.0835, 0.2686, 0.0123, -0.9632 }, { -0.0849, 0.1516, -0.29, 0.0824, 0.0846, -0.2542, -0.0069, -0.9671 }, fell = rgb(225, 225, 229) },
	Polarfuchs = { { 0.077, 0.0827, -0.537, 0.0811, 0.0944, 0.3995, -0.0079, -0.9167 }, { -0.0785, 0.0862, -0.5295, 0.0834, 0.096, -0.4282, 0.0276, -0.9033 }, fell = rgb(255, 255, 255) },
	Pusteblumenfuchs = { { 0.0913, 0.0976, -0.4319, 0.0762, 0.0884, 0.2379, -0.0299, -0.9708 }, { -0.0958, 0.0949, -0.4351, 0.0752, 0.0905, -0.1984, -0.0476, -0.979 }, fell = rgb(255, 164, 54) },
	Robbe = { { 0.0837, 0.264, -0.7613, 0.0918, 0.1155, 0.4321, 0.1514, -0.889 }, { -0.086, 0.2714, -0.7468, 0.0922, 0.1204, -0.4435, 0.1512, -0.8834 }, fell = rgb(176, 182, 214) },
	Rosenpfau = { { 0.0711, 0.1138, -0.2801, 0.0652, 0.066, 0.2947, -0.0075, -0.9556 }, { -0.0712, 0.1119, -0.2779, 0.0658, 0.0668, -0.3103, -0.0697, -0.9481 }, fell = rgb(63, 108, 228) },
	Schilfente = { { 0.101, 0.1752, -0.239, 0.0769, 0.0785, 0.004, -0.0485, -0.9988 }, { -0.1014, 0.1777, -0.2446, 0.077, 0.0761, 0.0061, -0.046, -0.9989 }, fell = rgb(92, 174, 72) },
	Schneeeule = { { 0.1085, 0.226, -0.4278, 0.1102, 0.1006, 0.342, 0.0271, -0.9393 }, { -0.1059, 0.2265, -0.4298, 0.11, 0.1013, -0.3356, 0.0266, -0.9416 }, fell = rgb(255, 255, 255) },
	Schneeleopard = { { 0.1432, 0.1521, -0.7732, 0.094, 0.075, 0.331, -0.0116, -0.9436 }, { -0.1438, 0.1523, -0.7715, 0.094, 0.0751, -0.3308, -0.0121, -0.9436 }, fell = rgb(210, 210, 226) },
	Seerosenfrosch = { { 0.2762, 0.0885, -0.4238, 0.1197, 0.1303, 0.0112, 0.1501, -0.9886 }, { -0.2768, 0.0815, -0.4466, 0.1206, 0.131, 0.0285, 0.0972, -0.9949 }, fell = rgb(111, 190, 58) },
	Seerosenkrokodil = { { 0.2549, 0.1167, -0.7832, 0.1592, 0.0904, -0.0007, 0.1163, -0.9932 }, { -0.2549, 0.1167, -0.7832, 0.1592, 0.0904, 0.0006, 0.1162, -0.9932 }, fell = rgb(74, 112, 56) },
	Sphinxkatze = { { 0.0782, 0.2705, -0.5945, 0.0714, 0.0379, 0.121, 0.1516, -0.981 }, { -0.0783, 0.2699, -0.5988, 0.0713, 0.0379, -0.1109, 0.1516, -0.9822 }, fell = rgb(232, 185, 126) },
	Wiesenhase = { { 0.1504, -0.0423, -0.2924, 0.0839, 0.1129, 0.246, 0.0775, -0.9662 }, { -0.1363, -0.0423, -0.318, 0.0827, 0.1137, -0.2232, 0.0648, -0.9726 }, fell = rgb(237, 150, 82) },
	Wuestenschildkroete = { { 0.1469, -0.0294, -0.684, 0.1029, 0.1503, 0.3715, 0.151, -0.9161 }, { -0.1435, -0.0269, -0.7043, 0.1025, 0.1483, -0.3211, 0.1207, -0.9393 }, fell = rgb(246, 216, 174) },
	Wurzelgeistelch = { { 0.1023, 0.1682, -0.3371, 0.1098, 0.0529, 0.2934, 0.044, -0.955 }, { -0.0798, 0.1669, -0.3321, 0.1093, 0.0528, -0.2939, 0.042, -0.9549 }, fell = rgb(149, 91, 48) },
	Yeti = { { 0.0828, 0.2319, -0.4686, 0.0531, 0.034, 0.3575, -0.0442, -0.9329 }, { -0.0647, 0.2319, -0.4686, 0.0531, 0.034, -0.3575, -0.0442, -0.9329 }, fell = rgb(99, 118, 190) },
	Feuerwolf = { { 0.0959, 0.1269, -0.5659, 0.0758, 0.0642, 0.5698, 0.0437, -0.8206 }, { -0.0965, 0.1275, -0.5763, 0.0729, 0.0644, -0.527, 0.0296, -0.8493 }, fell = rgb(134, 96, 112) },
	Flammenschlange = { { 0.1008, 0.2288, -0.3644, 0.07, 0.0565, 0.6344, 0.0632, -0.7704 }, { -0.0852, 0.2315, -0.3382, 0.0685, 0.0576, -0.6252, 0.0848, -0.7758 }, fell = rgb(102, 83, 108) },
	Lavasalamander = { { 0.1567, -0.0405, -0.9023, 0.1115, 0.0964, 0.5443, 0.0246, -0.8385 }, { -0.1568, -0.0381, -0.9112, 0.1127, 0.0974, -0.5592, 0.023, -0.8287 }, fell = rgb(102, 83, 108) },
	Magmakaefer = { { 0.1229, -0.1798, -0.6078, 0.0928, 0.0938, 0.593, 0.0503, -0.8036 }, { -0.1226, -0.1781, -0.6145, 0.0911, 0.0949, -0.5822, 0.0382, -0.8122 }, fell = rgb(76, 59, 82) },
	Magmaraptor = { { 0.0646, 0.2399, -0.5697, 0.0564, 0.054, 0.6828, 0.0451, -0.7292 }, { -0.0654, 0.2406, -0.585, 0.0557, 0.0543, -0.671, 0.0478, -0.74 }, fell = rgb(124, 50, 60) },
	Obsidiannashorn = { { 0.1373, -0.0035, -0.6085, 0.0877, 0.0835, 0.5969, -0.027, -0.8019 }, { -0.1375, -0.0012, -0.629, 0.0873, 0.0817, -0.5946, -0.0297, -0.8035 }, fell = rgb(95, 83, 126) },
	Phoenix = { { 0.0572, 0.1815, -0.3933, 0.0597, 0.0462, 0.6148, 0.0555, -0.7867 }, { -0.0549, 0.1815, -0.3938, 0.0594, 0.0462, -0.6113, 0.0539, -0.7895 }, fell = rgb(226, 42, 30) },
}

return K
