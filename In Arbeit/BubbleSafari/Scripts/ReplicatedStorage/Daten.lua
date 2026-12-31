-- Bubble Safari: zentrale Daten-Tabellen + Formeln (ModuleScript in ReplicatedStorage)
-- Werte = Startwerte aus bubblesafari-plan.md; Aenderungen dort nachtragen.
local D = {}

local KURZ = script:GetAttribute("Kurz") == true -- gesetzt von Bauen/WeltenKuerzen.lua: Wueste, Schnee, Kristall je 1000 lang statt 1200/1400/1600
local KRISTALL_ENDE = if KURZ then 5400 else 6600
D.TAL_ENDE = KRISTALL_ENDE + 6020 -- so weit fliegen Blasen: Ende der letzten offenen Welt (Void, Biom 12)
D.VERSATZ = 6600 - KRISTALL_ENDE -- so weit sind die Welten 7-12 nach vorn gerueckt
D.RUCKSACK = 10
D.START_PLAETZE = 6
D.WDH_ZEIT = 0.8 -- Sekunden pro Pusten ins Trainingsgeraet

D.Biome = {
	{ id = "Wiese", name = "Blumenwiese", von = 0, bis = 600, gVon = 1, gBis = 2, basis = 1 },
	{ id = "Pilzwald", name = "Pilzwald", von = 600, bis = 1400, gVon = 2, gBis = 4, basis = 6 },
	{ id = "Sumpf", name = "Sumpf", von = 1400, bis = 2400, gVon = 4, gBis = 7, basis = 40 },
	{ id = "Wueste", name = "Wüstenoase", von = 2400, bis = if KURZ then 3400 else 3600, gVon = 7, gBis = 11, basis = 250 },
	{ id = "Schnee", name = "Schneegipfel", von = if KURZ then 3400 else 3600, bis = if KURZ then 4400 else 5000, gVon = 11, gBis = 16, basis = 1600 },
	{ id = "Kristall", name = "Kristallhöhle", von = if KURZ then 4400 else 5000, bis = KRISTALL_ENDE, gVon = 16, gBis = 22, basis = 10000 },
	{ id = "Vulkan", name = "Vulkan", von = KRISTALL_ENDE, bis = KRISTALL_ENDE + 1020, gVon = 22, gBis = 29, basis = 60e3 },
	{ id = "Gruselwald", name = "Gruselwald", von = KRISTALL_ENDE + 1020, bis = KRISTALL_ENDE + 2020, gVon = 29, gBis = 37, basis = 400e3 },
	{ id = "Gewitterberge", name = "Gewitterberge", von = KRISTALL_ENDE + 2020, bis = KRISTALL_ENDE + 3020, gVon = 37, gBis = 46, basis = 2.5e6 },
	{ id = "Tiefsee", name = "Tiefsee", von = KRISTALL_ENDE + 3020, bis = KRISTALL_ENDE + 4020, gVon = 46, gBis = 56, basis = 16e6 },
	{ id = "Ruinen", name = "Verwüstete Ruinen", kurz = "Ruinen", von = KRISTALL_ENDE + 4020, bis = KRISTALL_ENDE + 5020, gVon = 56, gBis = 67, basis = 100e6 },
	{ id = "Void", name = "Void", von = KRISTALL_ENDE + 5020, bis = D.TAL_ENDE, gVon = 67, gBis = 79, basis = 620e6 },
}

D.Seltenheit = {
	Gewoehnlich = { name = "Gewöhnlich", rang = 1, farbe = Color3.fromRGB(255, 255, 255) },
	Ungewoehnlich = { name = "Ungewöhnlich", rang = 2, farbe = Color3.fromRGB(110, 230, 110) },
	Selten = { name = "Selten", rang = 3, farbe = Color3.fromRGB(90, 170, 255) },
	Episch = { name = "Episch", rang = 4, farbe = Color3.fromRGB(190, 110, 255) },
	Legendaer = { name = "Legendär", rang = 5, farbe = Color3.fromRGB(255, 200, 50) },
	Mythisch = { name = "Mythisch", rang = 6, farbe = Color3.fromRGB(255, 90, 170) },
	-- Das seltenste Tier jeder Welt: je weiter hinten, desto hoeher. Chance und Verdienst sind ueberall wie bei Mythisch.
	Kosmisch = { name = "Kosmisch", rang = 7, farbe = Color3.fromRGB(135, 120, 255) },
	Geheim = { name = "Geheim", rang = 8, farbe = Color3.fromRGB(185, 190, 210) },
	Ewig = { name = "Ewig", rang = 9, farbe = Color3.fromRGB(60, 240, 215) },
	Goettlich = { name = "Göttlich", rang = 10, farbe = Color3.fromRGB(255, 240, 165) },
}
-- Platz eines Tiers in seiner Welt (1 = haeufigstes, 7 = seltenstes; Reihenfolge in D.TierListe). Der Platz bestimmt Chance, Verdienst und Laenge der Enthuellung,
-- die Seltenheit nur Name und Farbe: spaetere Welten fangen hoeher an, ohne dass sich die Balance aendert. stufe = Enthuellung 1-6
D.Platz = {
	{ gewicht = 30, mult = 1, stufe = 1 }, { gewicht = 30, mult = 1, stufe = 1 }, { gewicht = 25, mult = 2, stufe = 2 }, { gewicht = 10, mult = 5, stufe = 3 },
	{ gewicht = 4, mult = 12, stufe = 4 }, { gewicht = 0.9, mult = 30, stufe = 5 }, { gewicht = 0.1, mult = 100, stufe = 6 },
}

-- Reihenfolge = Index-Reihenfolge
D.TierListe = {
	{ id = "Wiesenhase", name = "Wiesenhase", biom = "Wiese", selten = "Gewoehnlich" },
	{ id = "Bluetenlamm", name = "Blütenlamm", biom = "Wiese", selten = "Gewoehnlich" },
	{ id = "Blumenigel", name = "Blumenigel", biom = "Wiese", selten = "Ungewoehnlich" },
	{ id = "Pusteblumenfuchs", name = "Pusteblumen-Fuchs", biom = "Wiese", selten = "Selten" },
	{ id = "Bluetenhirsch", name = "Blütenhirsch", biom = "Wiese", selten = "Episch" },
	{ id = "Rosenpfau", name = "Rosenpfau", biom = "Wiese", selten = "Episch" },
	{ id = "Fruehlingseinhorn", name = "Frühlings-Einhorn", biom = "Wiese", selten = "Legendaer" },
	{ id = "Moosmaus", name = "Moosmaus", biom = "Pilzwald", selten = "Gewoehnlich" },
	{ id = "Fliegenpilzkroete", name = "Fliegenpilz-Kröte", biom = "Pilzwald", selten = "Gewoehnlich" },
	{ id = "Pilzhutwaschbaer", name = "Pilzhut-Waschbär", biom = "Pilzwald", selten = "Ungewoehnlich" },
	{ id = "Moosdachs", name = "Moos-Dachs", biom = "Pilzwald", selten = "Selten" },
	{ id = "Glimmereule", name = "Glimmer-Eule", biom = "Pilzwald", selten = "Episch" },
	{ id = "Pilzkoenigbaer", name = "Pilzkönig-Bär", biom = "Pilzwald", selten = "Legendaer" },
	{ id = "Wurzelgeistelch", name = "Wurzelgeist-Elch", biom = "Pilzwald", selten = "Mythisch" },
	{ id = "Seerosenfrosch", name = "Seerosen-Frosch", biom = "Sumpf", selten = "Gewoehnlich" },
	{ id = "Schilfente", name = "Schilf-Ente", biom = "Sumpf", selten = "Ungewoehnlich" },
	{ id = "Moosschildkroete", name = "Moos-Schildkröte", biom = "Sumpf", selten = "Selten" },
	{ id = "Nebelotter", name = "Nebelotter", biom = "Sumpf", selten = "Episch" },
	{ id = "Seerosenkrokodil", name = "Seerosen-Krokodil", biom = "Sumpf", selten = "Legendaer" },
	{ id = "Irrlichtreiher", name = "Irrlicht-Reiher", biom = "Sumpf", selten = "Mythisch" },
	{ id = "Nebelschlange", name = "Nebelschlange", biom = "Sumpf", selten = "Kosmisch" },
	-- Biom 4-6 (Konzepte/tiere-v2-*.webp): Coolness steigt - Wueste tough, Schnee wild/stark, Kristall magisch-gefaehrlich
	{ id = "Fennek", name = "Fennek", biom = "Wueste", selten = "Ungewoehnlich" },
	{ id = "Kamel", name = "Kamel", biom = "Wueste", selten = "Selten" },
	{ id = "Chamaeleon", name = "Chamäleon", biom = "Wueste", selten = "Episch" },
	{ id = "Wuestenschildkroete", name = "Wüstenschildkröte", biom = "Wueste", selten = "Legendaer" },
	{ id = "Karakal", name = "Karakal", biom = "Wueste", selten = "Legendaer" },
	{ id = "Panzerskorpion", name = "Panzer-Skorpion", biom = "Wueste", selten = "Mythisch" },
	{ id = "Sphinxkatze", name = "Sphinx-Katze", biom = "Wueste", selten = "Kosmisch" },
	{ id = "Pinguin", name = "Pinguin", biom = "Schnee", selten = "Selten" },
	{ id = "Schneeeule", name = "Schneeeule", biom = "Schnee", selten = "Episch" },
	{ id = "Polarfuchs", name = "Polarfuchs", biom = "Schnee", selten = "Legendaer" },
	{ id = "Robbe", name = "Robbe", biom = "Schnee", selten = "Legendaer" },
	{ id = "Schneeleopard", name = "Schneeleopard", biom = "Schnee", selten = "Mythisch" },
	{ id = "Eisrentier", name = "Eis-Rentier", biom = "Schnee", selten = "Kosmisch" },
	{ id = "Yeti", name = "Yeti", biom = "Schnee", selten = "Geheim" },
	{ id = "Kristallmaus", name = "Kristallmaus", biom = "Kristall", selten = "Selten" },
	{ id = "Leuchtfledermaus", name = "Leucht-Fledermaus", biom = "Kristall", selten = "Episch" },
	{ id = "Edelsteinschildkroete", name = "Edelstein-Schildkröte", biom = "Kristall", selten = "Legendaer" },
	{ id = "Kristallechse", name = "Kristall-Echse", biom = "Kristall", selten = "Mythisch" },
	{ id = "Kristallwolf", name = "Kristallwolf", biom = "Kristall", selten = "Kosmisch" },
	{ id = "Kristallmotte", name = "Kristallmotte", biom = "Kristall", selten = "Geheim" },
	{ id = "Kristalldrache", name = "Kristalldrache", biom = "Kristall", selten = "Ewig" },
	-- Welt 7 (Vulkan)
	{ id = "Lavasalamander", name = "Lava-Salamander", biom = "Vulkan", selten = "Episch" },
	{ id = "Magmakaefer", name = "Magma-Käfer", biom = "Vulkan", selten = "Legendaer" },
	{ id = "Flammenschlange", name = "Flammenschlange", biom = "Vulkan", selten = "Legendaer" },
	{ id = "Feuerwolf", name = "Feuerwolf", biom = "Vulkan", selten = "Mythisch" },
	{ id = "Magmaraptor", name = "Magma-Raptor", biom = "Vulkan", selten = "Kosmisch" },
	{ id = "Obsidiannashorn", name = "Obsidian-Nashorn", biom = "Vulkan", selten = "Geheim" },
	{ id = "Phoenix", name = "Phönix", biom = "Vulkan", selten = "Ewig" },
	-- Welt 8 (Gruselwald)
	{ id = "Kuerbisfledermaus", name = "Kürbis-Fledermaus", biom = "Gruselwald", selten = "Episch" },
	{ id = "Laternenratte", name = "Laternen-Ratte", biom = "Gruselwald", selten = "Legendaer" },
	{ id = "Geistereule", name = "Geister-Eule", biom = "Gruselwald", selten = "Mythisch" },
	{ id = "Schattenwolf", name = "Schattenwolf", biom = "Gruselwald", selten = "Kosmisch" },
	{ id = "Fluchbaumbaer", name = "Fluch-Baumbär", biom = "Gruselwald", selten = "Geheim" },
	{ id = "Geisterpferd", name = "Geisterpferd", biom = "Gruselwald", selten = "Geheim" },
	{ id = "Skeletthirsch", name = "Skelett-Hirsch", biom = "Gruselwald", selten = "Ewig" },
	-- Welt 9 (Gewitterberge)
	{ id = "Sturmfalke", name = "Sturmfalke", biom = "Gewitterberge", selten = "Episch" },
	{ id = "Blitzigel", name = "Blitz-Igel", biom = "Gewitterberge", selten = "Legendaer" },
	{ id = "Donnerwidder", name = "Donner-Widder", biom = "Gewitterberge", selten = "Mythisch" },
	{ id = "Blitzpanther", name = "Blitz-Panther", biom = "Gewitterberge", selten = "Kosmisch" },
	{ id = "Sturmstier", name = "Sturm-Stier", biom = "Gewitterberge", selten = "Geheim" },
	{ id = "Donnerdrache", name = "Donnerdrache", biom = "Gewitterberge", selten = "Ewig" },
	{ id = "Wolkengreif", name = "Wolken-Greif", biom = "Gewitterberge", selten = "Goettlich" },
	-- Welt 10 (Tiefsee)
	{ id = "Leuchtkrabbe", name = "Leucht-Krabbe", biom = "Tiefsee", selten = "Legendaer" },
	{ id = "Stachelkugelfisch", name = "Stachel-Kugelfisch", biom = "Tiefsee", selten = "Legendaer" },
	{ id = "Korallenschildkroete", name = "Korallen-Schildkröte", biom = "Tiefsee", selten = "Mythisch" },
	{ id = "Riesenaal", name = "Riesenaal", biom = "Tiefsee", selten = "Kosmisch" },
	{ id = "Seedrache", name = "Stachel-Seedrache", biom = "Tiefsee", selten = "Geheim" },
	{ id = "Panzerhai", name = "Panzerhai", biom = "Tiefsee", selten = "Ewig" },
	{ id = "Krake", name = "Krake", biom = "Tiefsee", selten = "Goettlich" },
	-- Welt 11 (Verwuestete Ruinen)
	{ id = "Steinskarabaeus", name = "Stein-Skarabäus", biom = "Ruinen", selten = "Legendaer" },
	{ id = "Tempelaffe", name = "Tempel-Affe", biom = "Ruinen", selten = "Mythisch" },
	{ id = "Mumienschakal", name = "Mumien-Schakal", biom = "Ruinen", selten = "Mythisch" },
	{ id = "Gargoyle", name = "Gargoyle", biom = "Ruinen", selten = "Kosmisch" },
	{ id = "Skelettschlachtross", name = "Skelett-Schlachtross", biom = "Ruinen", selten = "Geheim" },
	{ id = "Steinwaechtertitan", name = "Steinwächter-Titan", biom = "Ruinen", selten = "Ewig" },
	{ id = "Kettensteinloewe", name = "Ketten-Steinlöwe", biom = "Ruinen", selten = "Goettlich" },
	-- Welt 12 (Void)
	{ id = "Schattenkatze", name = "Schattenkatze", biom = "Void", selten = "Mythisch" },
	{ id = "Rissrochen", name = "Riss-Rochen", biom = "Void", selten = "Mythisch" },
	{ id = "Vielaugenspinne", name = "Vielaugen-Spinne", biom = "Void", selten = "Kosmisch" },
	{ id = "Voidwurm", name = "Void-Wurm", biom = "Void", selten = "Geheim" },
	{ id = "Voidhirsch", name = "Void-Hirsch", biom = "Void", selten = "Geheim" },
	{ id = "Sternenfresserwal", name = "Sternenfresser-Wal", biom = "Void", selten = "Ewig" },
	{ id = "Voidbehemoth", name = "Void-Behemoth", biom = "Void", selten = "Goettlich" },
}
-- Tiere, deren Welt noch nicht offen ist (jetzt keine): stehen nur in der Tierschau und im Enthuellungs-Test.
-- Zum Oeffnen: Zeilen in D.TierListe verschieben, Biom in D.Biome, D.TAL_ENDE, D.IndexBelohnung, Symbol/Farben im Client.
D.TierListeKommend = {}
D.Tiere = {}
do
	local n = {}
	for _, t in D.TierListe do
		D.Tiere[t.id] = t
		n[t.biom] = (n[t.biom] or 0) + 1
		t.platz = n[t.biom]
	end
end
for _, t in D.TierListeKommend do D.Tiere[t.id] = t end
-- Event-Tiere: nur aus Event-Kugeln (S.EVENTS), nie beim Pusten, nicht im Index, ohne Mutation und Groesse. chance = Anteil je Kugel (Summe 1).
-- anteil = Verdienst als Anteil vom besten normalen Tier des Spielers (D.eventWerte), waechst also mit. Hoechstens D.EVENT_MAX im Gehege.
D.EVENT_MAX = 3
D.EventTiere = {
	{ id = "Lebkuchenaffe", name = "Lebkuchen-Affe", event = "Winterkugel", selten = "Gewoehnlich", chance = 0.40, anteil = 0.5 },
	{ id = "Geschenkmimik", name = "Geschenk-Mimik", event = "Winterkugel", selten = "Ungewoehnlich", chance = 0.27, anteil = 0.75 },
	{ id = "Krampusziege", name = "Krampus-Ziege", event = "Winterkugel", selten = "Selten", chance = 0.18, anteil = 1 },
	{ id = "Zuckersaebelzahn", name = "Zucker-Säbelzahn", event = "Winterkugel", selten = "Episch", chance = 0.10, anteil = 1.5 },
	{ id = "Frostmammut", name = "Frost-Mammut", event = "Winterkugel", selten = "Legendaer", chance = 0.04, anteil = 2 },
	{ id = "Frostzerberus", name = "Frost-Zerberus", event = "Winterkugel", selten = "Mythisch", chance = 0.01, anteil = 3 },
}
for _, t in D.EventTiere do D.Tiere[t.id] = t end

D.Seifen = {
	-- Reihenfolge nie aendern (SeifenBesitz/Seife speichern den Index). icon = Flasche im UI-Atlas (Seife1..15)
	{ name = "Kernseife", preis = 0, weite = 1.0, glueck = 0, icon = 1, farbe = Color3.fromRGB(235, 245, 255) },
	{ name = "Honigseife", preis = 500, weite = 1.3, glueck = 0, icon = 9, farbe = Color3.fromRGB(255, 200, 70) },
	{ name = "Minzseife", preis = 15000, weite = 1.7, glueck = 0.10, icon = 10, farbe = Color3.fromRGB(110, 240, 190) },
	{ name = "Wiesenseife", preis = 150e3, weite = 1.9, glueck = 0.15, icon = 2, farbe = Color3.fromRGB(130, 220, 90) },
	{ name = "Rosenseife", preis = 1e6, weite = 2.1, glueck = 0.20, icon = 4, farbe = Color3.fromRGB(255, 140, 190) },
	{ name = "Lavendelseife", preis = 8e6, weite = 2.3, glueck = 0.25, icon = 11, farbe = Color3.fromRGB(190, 160, 250) },
	{ name = "Herbstseife", preis = 60e6, weite = 2.5, glueck = 0.30, icon = 12, farbe = Color3.fromRGB(255, 150, 60) },
	{ name = "Sternenseife", preis = 600e6, weite = 2.7, glueck = 0.40, icon = 3, farbe = Color3.fromRGB(170, 110, 255) },
	{ name = "Eisseife", preis = 6e9, weite = 2.9, glueck = 0.50, icon = 8, farbe = Color3.fromRGB(180, 235, 255) },
	{ name = "Ozeanseife", preis = 60e9, weite = 3.1, glueck = 0.60, icon = 13, farbe = Color3.fromRGB(70, 150, 240) },
	{ name = "Rubinseife", preis = 600e9, weite = 3.3, glueck = 0.75, icon = 14, farbe = Color3.fromRGB(240, 70, 90) },
	{ name = "Smaragdseife", preis = 6e12, weite = 3.5, glueck = 0.90, icon = 15, farbe = Color3.fromRGB(70, 220, 120) },
	{ name = "Königsseife", preis = 60e12, weite = 3.7, glueck = 1.10, icon = 5, farbe = Color3.fromRGB(255, 205, 60) },
	{ name = "Regenbogenseife", preis = 500e12, weite = 3.9, glueck = 1.30, icon = 6, farbe = Color3.fromRGB(255, 160, 220) },
	{ name = "Galaxieseife", preis = 4e15, weite = 4.0, glueck = 1.60, icon = 7, farbe = Color3.fromRGB(90, 70, 200) },
}

-- Trainingsgeraete (heissen im Spielstand und Code weiter Blasebalg/Blasebaelge). Reihenfolge nie aendern.
D.Blasebaelge = {
	{ name = "Holz-Gerät", preis = 0, xp = 2, farbe = Color3.fromRGB(160, 110, 60) },
	{ name = "Kupfer-Gerät", preis = 2500, xp = 8, farbe = Color3.fromRGB(200, 120, 70) },
	{ name = "Pilz-Gerät", preis = 60000, xp = 20, farbe = Color3.fromRGB(219, 42, 47) },
	{ name = "Eis-Gerät", preis = 500e3, xp = 35, farbe = Color3.fromRGB(77, 178, 242) },
	{ name = "Königs-Gerät", preis = 8e6, xp = 55, farbe = Color3.fromRGB(31, 79, 224) },
	{ name = "Lava-Gerät", preis = 120e6, xp = 80, farbe = Color3.fromRGB(255, 122, 30) },
	{ name = "Kristall-Gerät", preis = 2.5e9, xp = 110, farbe = Color3.fromRGB(150, 80, 210) },
	{ name = "Overcharge-Gerät", preis = 60e9, xp = 150, farbe = Color3.fromRGB(53, 211, 240) },
	{ name = "Cosmic-Gerät", preis = 1.5e12, xp = 200, farbe = Color3.fromRGB(90, 60, 190) },
	{ name = "Divine-Gerät", preis = 40e12, xp = 260, farbe = Color3.fromRGB(255, 214, 74) },
}

D.Groessen = { { name = "", skala = 1, mult = 1 }, { name = "GROSS", skala = 1.8, mult = 4 }, { name = "RIESIG", skala = 2.8, mult = 9 } }
-- Jedes Tier ist etwas anders gross (0,8x .. 1,2x), fest aus der Tier-Id berechnet -> gleich auf Server und Client,
-- ohne Speicherfeld. Beeinflusst nur das Aussehen, nicht Einkommen/Preis.
function D.groessenVariation(id)
	if type(id) ~= "number" then return 1 end
	local x = math.sin(id * 12.9898 + 78.233) * 43758.5453
	return 0.8 + 0.4 * (x - math.floor(x))
end

-- Groesse ist ein eigener Zufallswurf; Glueck erhoeht ihn leicht (max. 25 % / 5 %)
function D.groessenChancen(glueck)
	local f = math.sqrt(math.max(glueck, 1))
	local riesig = math.min(0.015 * f, 0.05)
	local gross = math.min(0.085 * f, 0.25)
	return { 1 - gross - riesig, gross, riesig }
end

-- Gehege-Ausbau: Stufe i -> Plaetze + Preis
D.Ausbau = {
	{ plaetze = 8, preis = 1000 },
	{ plaetze = 10, preis = 25000 },
	{ plaetze = 12, preis = 500000 },
	{ plaetze = 14, preis = 15e6 },
	{ plaetze = 16, preis = 1e9 },
	{ plaetze = 18, preis = 120e9 },
	{ plaetze = 20, preis = 20e12 },
}
function D.naechsterAusbau(plaetze)
	for _, a in D.Ausbau do
		if a.plaetze > plaetze then return a end
	end
end
-- Gehege-Tiefe (Studs) je nach Platzanzahl; das Gehege waechst nach hinten (vorne bleibt am Torbogen)
function D.gehegeTiefe(plaetze)
	return 40 + (plaetze - 6) * 2
end
-- Gehege-Rahmen relativ zur Grundstuecks-Mitte (cx, cz): Map.lua und Server bauen damit gleich.
-- Mitte X = Torbogen (cx + 8), 48 breit, Zaun vorne 34 Studs vor der Mitte, Tor 10 breit.
D.GEHEGE = { versatz = 8, breite = 48, vorne = 34, tor = 10 }
function D.vorGehege(boden) -- Bodenpunkt auf dem Weg vor dem Tor (boden = Position von Grundstueck.Boden)
	return Vector3.new(boden.X + D.GEHEGE.versatz, 0.3, boden.Z + D.GEHEGE.vorne + 16)
end
function D.gehegeRahmen(cx, cz, plaetze)
	local G = D.GEHEGE
	local mx = cx + G.versatz
	local zv = cz + G.vorne
	return mx - G.breite / 2, mx + G.breite / 2, zv - D.gehegeTiefe(plaetze), zv, mx
end
-- Aussehen je Ausbau: Level 1-2 Holz, 3-4 Stein, 5-6 Silber, 7-8 Gold (Meshes "<name>_Tor/_PfostenA/_PfostenB/_Feld" in BS_Deko, Attribut Mitte = Versatz vom Fusspunkt).
-- schild = { Hoehe, vor der Tormitte, Breite, Hoehe des Textfelds }, pfeiler = { Abstand, Breite, Tiefe } der unsichtbaren Torpfosten
D.GEHEGE_LOOKS = {
	{ name = "Holz", schild = { 11.55, 2.5, 9.6, 2.1 }, pfeiler = { 7, 1.6, 1.6 } },
	{ name = "Stein", schild = { 8.8, 2.3, 8.8, 2.1 }, pfeiler = { 8.4, 4.4, 3.6 } },
	{ name = "Silber", schild = { 10.6, 1.5, 10, 2.2 }, pfeiler = { 8.4, 4.4, 3.6 } },
	{ name = "Gold", schild = { 11.2, 1.5, 10.6, 2.4 }, pfeiler = { 8.4, 4.4, 3.6 } },
}
function D.gehegeLook(plaetze)
	return math.clamp((plaetze - D.START_PLAETZE) // 4 + 1, 1, #D.GEHEGE_LOOKS)
end
local function lookTeil(vorlage, name, ort, skala, laenge) -- ort = Fusspunkt, Vorderseite = Blickrichtung
	local c = vorlage:Clone()
	local s, m = Vector3.new(skala, skala, skala), vorlage:GetAttribute("Mitte") or Vector3.new(0, vorlage.Size.Y / 2, 0)
	if laenge then s = Vector3.new(laenge / 8, skala, skala) end
	c.Name, c.Size, c.CFrame = name, vorlage.Size * s, ort * CFrame.new(m * s)
	return c
end
-- Zaun fuer Stein/Silber/Gold: Pfosten etwa alle 8 Studs, Schmuckpfosten (A) und schlichte (B) im Wechsel
local function zaunLook(ordner, cx, cz, plaetze, deko, look)
	local A, B, feld = deko[look .. "_PfostenA"], deko[look .. "_PfostenB"], deko[look .. "_Feld"]
	local x1 = D.gehegeRahmen(cx, cz, plaetze)
	local S = 0.85
	for _, st in D.zaunStuecke(cx, cz, plaetze) do
		local a, b, name = Vector3.new(st[1].X, 0, st[1].Z), Vector3.new(st[2].X, 0, st[2].Z), st[3]
		local d = b - a
		local n = math.max(1, math.round(d.Magnitude / 8))
		local aussen = if name == "Hinten" then -Vector3.zAxis elseif name == "Vorne" then Vector3.zAxis elseif a.X == x1 then -Vector3.xAxis else Vector3.xAxis
		for k = 0, n do
			local ende = k == 0 or k == n
			if not (name == "Seite" and ende) then -- Eckpfosten gehoeren zu Hinten/Vorne
				local pos = a + d * (k / n)
				local amTor = name == "Vorne" and math.abs(pos.X - cx - D.GEHEGE.versatz) < D.GEHEGE.tor
				local v = if (ende and not amTor) or (not ende and k % 2 == 0) then A else B
				local blick = if name == "Hinten" and not ende then -aussen else aussen -- hinten sieht man den Zaun von innen
				lookTeil(v, name, CFrame.lookAt(pos, pos + blick), S).Parent = ordner
			end
		end
		for k = 0, n - 1 do
			local pos = a + d * ((k + 0.5) / n)
			local c = lookTeil(feld, name, CFrame.lookAt(pos, pos + aussen), S, d.Magnitude / n)
			c.CFrame = CFrame.new(pos + Vector3.new(0, c.Size.Y / 2, 0)) * c.CFrame.Rotation -- genau mittig zwischen den Pfosten
			c.Parent = ordner
		end
	end
end
-- Tor, Namensschild und unsichtbare Torpfosten an das Aussehen anpassen (nur Server)
function D.torBauen(g, look, deko)
	local L = D.GEHEGE_LOOKS[look]
	local pos = Vector3.new(g.Boden.Position.X + D.GEHEGE.versatz, 0, g.Boden.Position.Z + 39)
	local ort = CFrame.lookAt(pos, pos + Vector3.zAxis)
	local vorlage = deko and deko:FindFirstChild(if look == 1 then "Torbogen" else L.name .. "_Tor")
	if not vorlage then return end
	local alt = g:FindFirstChild("Torbogen")
	if alt then alt:Destroy() end
	local tor = lookTeil(vorlage, "Torbogen", ort, if look == 1 then 1.4 else 1)
	tor.Parent = g
	local s = -1
	for _, p in g:GetChildren() do
		if p.Name == "TorPfosten" then
			p.Size = Vector3.new(L.pfeiler[2], 13, L.pfeiler[3])
			p.CFrame = CFrame.new(pos + Vector3.new(s * L.pfeiler[1], 6.5, 0))
			s = 1
		end
	end
	local ns = g:FindFirstChild("NamensSchild")
	if ns then
		local sp = pos + Vector3.new(0, L.schild[1], L.schild[2])
		ns.Size = Vector3.new(L.schild[3], L.schild[4], 0.1)
		ns.CFrame = CFrame.lookAt(sp, sp + Vector3.zAxis)
	end
	return tor
end
-- Zaun aus Voxel-Teilen bauen (Vorlagen aus ServerStorage.BS_Deko: GehegePfosten, GehegePfostenRanke, GehegeLatte).
-- Nur Server / Studio-Bauskript. Ohne Vorlagen: einfache Holzteile. Teilnamen = Seite ("Hinten" waechst beim Ausbau mit).
function D.zaunBauen(ordner, cx, cz, plaetze, deko)
	local look = D.gehegeLook(plaetze)
	local lookName = D.GEHEGE_LOOKS[look].name
	if look > 1 and deko and deko:FindFirstChild(lookName .. "_Feld") then
		zaunLook(ordner, cx, cz, plaetze, deko, lookName)
		return
	end
	local pf, pfR, la = deko and deko:FindFirstChild("GehegePfosten"), deko and deko:FindFirstChild("GehegePfostenRanke"), deko and deko:FindFirstChild("GehegeLatte")
	local function teil(name, size, cf, farbe)
		local p = Instance.new("Part")
		p.Name, p.Size, p.CFrame, p.Color, p.Material, p.Anchored = name, size, cf, farbe, Enum.Material.Wood, true
		p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		p.Parent = ordner
		return p
	end
	local nr = 0
	for _, st in D.zaunStuecke(cx, cz, plaetze) do
		local a, b, name = st[1], st[2], st[3]
		a, b = Vector3.new(a.X, 0, a.Z), Vector3.new(b.X, 0, b.Z)
		local d = b - a
		local n = math.max(1, math.floor(d.Magnitude / 4 + 0.5))
		local richtung = CFrame.fromMatrix(Vector3.zero, d.Unit, Vector3.yAxis)
		for k = 0, n do
			nr += 1
			local pos = a + d * (k / n)
			local v = if pfR and (nr * 7) % 10 < 3 then pfR else pf
			if v then
				local c = v:Clone()
				c.Name = name
				c.Size = c.Size * 0.85
				c.CFrame = CFrame.new(pos + Vector3.new(0, c.Size.Y / 2, 0)) * CFrame.Angles(0, (nr % 4) * math.pi / 2, 0)
				c.CanCollide, c.CanQuery = true, false
				c.Parent = ordner
			else
				teil(name, Vector3.new(1.2, 4.6, 1.2), CFrame.new(pos + Vector3.new(0, 2.3, 0)), Color3.fromRGB(95, 60, 35))
			end
		end
		local laenge = d.Magnitude / n
		for k = 0, n - 1 do
			local mitte = a + d * ((k + 0.5) / n)
			for _, h in { 1.9, 3.6 } do
				if la then
					local c = la:Clone()
					c.Name = name
					c.Size = Vector3.new(laenge, la.Size.Y * 0.9, la.Size.Z)
					c.CFrame = richtung + mitte + Vector3.new(0, h, 0)
					c.CanCollide, c.CanQuery = true, false
					c.Parent = ordner
				else
					teil(name, Vector3.new(laenge, 0.8, 0.6), richtung + mitte + Vector3.new(0, h, 0), Color3.fromRGB(150, 98, 58))
				end
			end
		end
	end
end
-- Zaunstuecke { von, bis, name } (y = 0.7, Tor vorne mittig)
function D.zaunStuecke(cx, cz, plaetze)
	local x1, x2, zh, zv, mx = D.gehegeRahmen(cx, cz, plaetze)
	local t, y = D.GEHEGE.tor / 2, 0.7
	return {
		{ Vector3.new(x1, y, zh), Vector3.new(x2, y, zh), "Hinten" },
		{ Vector3.new(x1, y, zv), Vector3.new(mx - t, y, zv), "Vorne" },
		{ Vector3.new(mx + t, y, zv), Vector3.new(x2, y, zv), "Vorne" },
		{ Vector3.new(x1, y, zh), Vector3.new(x1, y, zv), "Seite" },
		{ Vector3.new(x2, y, zh), Vector3.new(x2, y, zv), "Seite" },
	}
end

-- Belohnung fuer ein volles Biom im Index
D.IndexBelohnung = { Wiese = 2500, Pilzwald = 25000, Sumpf = 250000, Wueste = 2.5e6, Schnee = 25e6, Kristall = 250e6, Vulkan = 2.5e9, Gruselwald = 25e9, Gewitterberge = 250e9, Tiefsee = 2.5e12, Ruinen = 25e12, Void = 250e12 }
-- Mutationen (Feld tier.material, 1 = keine): eigener Zufallswurf, zusaetzlich zu GROSS/RIESIG. chance = Grundwert pro Fang. id = Name in Mutation.lua / MutationsBilder.lua
D.Materialien = {
	{ id = "", name = "", mult = 1, farbe = Color3.fromRGB(255, 255, 255) },
	{ id = "Gold", name = "Gold", mult = 2, chance = 1 / 8, farbe = Color3.fromRGB(255, 205, 60) },
	{ id = "Frost", name = "Frost", mult = 3, chance = 1 / 25, farbe = Color3.fromRGB(150, 225, 255) },
	{ id = "Blitz", name = "Blitz", mult = 4, chance = 1 / 60, farbe = Color3.fromRGB(255, 240, 70) },
	{ id = "Lava", name = "Lava", mult = 5, chance = 1 / 150, farbe = Color3.fromRGB(255, 120, 40) },
	{ id = "Galaxie", name = "Galaxie", mult = 7, chance = 1 / 400, farbe = Color3.fromRGB(190, 120, 255) },
	{ id = "Regenbogen", name = "Regenbogen", mult = 10, chance = 1 / 1000, farbe = Color3.fromRGB(255, 140, 200) },
}
-- Glueck erhoeht die Chancen leicht, hoechstens auf das Doppelte (ab Glueck 16)
function D.mutationsChancen(glueck)
	local f = math.min(math.max(glueck, 1) ^ 0.25, 2)
	local c, rest = {}, 1
	for i = 2, #D.Materialien do
		c[i] = D.Materialien[i].chance * f
		rest -= c[i]
	end
	c[1] = rest
	return c
end
function D.tierName(tier) -- z. B. "Lava-Kristallwolf"
	local mat = D.Materialien[tier.material or 1]
	return (if mat.name ~= "" then mat.name .. "-" else "") .. D.Tiere[tier.art].name
end

function D.pustkraft(stufe)
	local s = stufe - 1
	return 10 + 2 * s + 0.05 * s * s
end
function D.stufeFuer(kraft) -- Umkehrung von D.pustkraft: kleinste Stufe mit mindestens dieser Kraft
	return math.max(1, math.ceil((math.sqrt(4 + 0.2 * math.max(0, kraft - 10)) - 2) / 0.1 - 1e-6) + 1)
end

function D.xpBedarf(stufe)
	return math.floor((stufe * stufe + 5 * stufe) * math.max(1, stufe / 30) ^ 7) -- ab Stufe 30 steiler, sonst rast man durch die spaeten Welten
end

-- Zeiger 0..1 (unten..oben) -> Faktor, Text
-- Puste-Leiste (waagerecht, Zeiger 0..1): Mitte = MAX. Rueckgabe: Glueck-Multi, Text, Zonen-Id
-- Der Multi erhoeht das Glueck (seltenere Tiere, GROSS/RIESIG), NICHT die Weite.
D.DIVINE_CHANCE = 0.001 -- legendaer: DIVINE BREATH (Fluegel, Himmelsportal, goldene Blase), genau 0,1 %, rein optisch
D.COSMIC_CHANCE = 0.01 -- noch seltener: COSMIC BUBBLE (Galaxie in der Blase), ebenfalls rein optisch
D.TORNADO_CHANCE = 0.02 -- BUBBLE TORNADO (viele kleine Blasen werden zu einer grossen), ebenfalls rein optisch
D.OVERCHARGE_CHANCE = 0.03 -- seltene Spezialanimation beim Pusten (rein optisch, aendert Glueck und Tier nicht)
D.LEISTE = { max = 0.025, perfekt = 0.09, gut = 0.26 } -- halbe Breite der Zonen um die Mitte
-- Zeiger der Pusteleiste: haengt nur an der Zeit seit dem Start (Server-Uhr), so rechnen Server und Client dasselbe aus. 0 -> 1 -> 0 ...
D.ZEIGER_TEMPO = 1.35 -- Leistenbreiten je Sekunde
function D.zeigerBei(sekunden)
	local w = math.max(0, sekunden) * D.ZEIGER_TEMPO % 2
	return if w > 1 then 2 - w else w
end
function D.qualitaet(z)
	local a = math.abs(z - 0.5)
	if a <= D.LEISTE.max then return 5, "MAX!", "max" end
	if a <= D.LEISTE.perfekt then return 3, "PERFEKT!", "perfekt" end
	if a <= D.LEISTE.gut then return 2, "GUT", "gut" end
	return 1, "SCHWACH", "schwach"
end

-- Weite haengt nur von Pustkraft (Training) und Seife ab
function D.weiteBei(kraft, seife)
	return kraft * 10 * D.Seifen[seife].weite
end
function D.weite(stufe, seife)
	return D.weiteBei(D.pustkraft(stufe), seife)
end
-- Pustkraft-Regler: wahl < 0 = immer MAX, sonst feste Kraft (hoechstens das Maximum der Stufe)
function D.kraftGenutzt(stufe, wahl)
	local max = D.pustkraft(stufe)
	if type(wahl) ~= "number" or wahl < 0 then return max end
	return math.clamp(wahl, 0, max)
end
-- Wo landet die Blase bei dieser Kraft? (gleiche Grenzen wie der Server beim Pusten)
function D.landeWeite(kraft, seife)
	return math.clamp(D.weiteBei(kraft, seife), 40, D.TAL_ENDE - 30)
end

function D.biomBei(w)
	w = math.clamp(w, 0, D.TAL_ENDE - 1)
	for _, b in D.Biome do
		if w < b.bis then
			local a = (w - b.von) / (b.bis - b.von)
			return b, b.gVon + (b.gBis - b.gVon) * a
		end
	end
	local b = D.Biome[#D.Biome]
	return b, b.gBis
end

-- Chancen aller Arten eines Bioms bei gegebenem Glueck: { {id, p}, ... }
function D.chancen(biomId, glueck)
	local liste, summe = {}, 0
	for _, t in D.TierListe do
		if t.biom == biomId then
			local g = D.Platz[t.platz].gewicht
			if t.platz == 3 then
				g *= math.sqrt(glueck)
			elseif t.platz > 3 then
				g *= glueck
			end
			table.insert(liste, { id = t.id, g = g })
			summe += g
		end
	end
	for _, e in liste do e.p = e.g / summe end
	return liste
end

function D.flugDauer(w)
	return 3 + 7 * math.sqrt(math.clamp(w, 0, 10400) / 10400)
end

function D.einkommen(tier)
	local art = D.Tiere[tier.art]
	if not art then return 0 end
	if art.event then return tier.wert or 0 end -- vom Server gesetzt
	local biom = 1
	for _, b in D.Biome do if b.id == art.biom then biom = b.basis end end
	return biom * D.Platz[art.platz].mult * D.Groessen[tier.groesse or 1].mult * D.Materialien[tier.material or 1].mult
end

-- Verdienst aller Event-Tiere eines Spielers neu setzen (tier.wert); nur Server
function D.eventWerte(tiere)
	local bestes = 1
	for _, t in tiere do
		local art = D.Tiere[t.art]
		if art and not art.event then bestes = math.max(bestes, D.einkommen(t)) end
	end
	for _, t in tiere do
		local art = D.Tiere[t.art]
		if art and art.event then t.wert = bestes * art.anteil end
	end
end
function D.istEvent(tier)
	local art = D.Tiere[tier.art]
	return art ~= nil and art.event ~= nil
end

function D.verkaufspreis(tier)
	return math.floor(D.einkommen(tier) * 30)
end

-- Rebirth: Geld + Staerke (Stufe) auf Anfang, dafuer fuer immer mehr Geld. Tiere, Seifen, Geraet, Plaetze, Index bleiben.
-- mult gilt insgesamt (nicht mit den Stufen davor malnehmen). robux = Preis zum Ueberspringen (Artikel-Ids in ShopDaten).
-- Kosten per Simulation (Werkzeuge/balance_simulation.py 40 neu, ca. 19 h normal gespielt fuer alle 10); nach Preisaenderungen neu rechnen.
D.REBIRTH = {
	{ mult = 2, preis = 500e6, robux = 49, farbe = Color3.fromRGB(110, 230, 110) },
	{ mult = 4, preis = 50e9, robux = 99, farbe = Color3.fromRGB(60, 210, 200) },
	{ mult = 8, preis = 2.5e12, robux = 149, farbe = Color3.fromRGB(90, 170, 255) },
	{ mult = 16, preis = 80e12, robux = 249, farbe = Color3.fromRGB(120, 120, 255) },
	{ mult = 32, preis = 1.5e15, robux = 349, farbe = Color3.fromRGB(190, 110, 255) },
	{ mult = 64, preis = 20e15, robux = 499, farbe = Color3.fromRGB(255, 90, 200) },
	{ mult = 128, preis = 150e15, robux = 699, farbe = Color3.fromRGB(255, 90, 90) },
	{ mult = 256, preis = 600e15, robux = 899, farbe = Color3.fromRGB(255, 140, 50) },
	{ mult = 512, preis = 2e18, robux = 1199, farbe = Color3.fromRGB(255, 200, 50) },
	{ mult = 1024, preis = 6e18, robux = 1499, farbe = Color3.fromRGB(255, 235, 120) },
}
function D.rebirthMult(n)
	local r = D.REBIRTH[math.min(n or 0, #D.REBIRTH)]
	return if r then r.mult else 1
end

local KUERZEL = { "", "K", "M", "B", "T", "Qa", "Qi", "Sx" }
function D.format(n)
	n = math.floor(n + 0.5)
	if n < 1000 then return tostring(n) end
	local i = 1
	while n >= 1000 and i < #KUERZEL do n /= 1000; i += 1 end
	local s = if n < 10 then string.format("%.2f", n) elseif n < 100 then string.format("%.1f", n) else string.format("%d", math.floor(n))
	if s:find("%.") then
		s = (s:gsub("0+$", ""))
		s = (s:gsub("%.$", ""))
	end
	return (s:gsub("%.", ",")) .. KUERZEL[i]
end

return D
