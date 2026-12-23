-- Bubble Safari: Shop (Robux) + taegliche Belohnung - gemeinsame Daten und Formeln (ModuleScript in ReplicatedStorage)
-- id = 0: noch nicht bei Roblox angelegt, der Shop zeigt dann "Bald verfügbar".
-- zufall = true: Glueck oder etwas, womit man Glueck kaufen kann -> in Laendern mit ArePaidRandomItemsRestricted ausgeblendet.
local D = require(script.Parent:WaitForChild("Daten"))
local S = {}

local function rgb(r, g, b) return Color3.fromRGB(r, g, b) end

S.PAESSE = {
	{ key = "Geld", id = 2131687182, preis = 199, name = "x2 Geld", text = "Alle Tiere im Gehege verdienen doppelt. Für immer!", icon = "Geld3", farbe = rgb(62, 190, 84) },
	{ key = "Glueck", id = 2132610801, preis = 249, name = "x2 Glück", text = "Seltene und große Tiere kommen öfter. Für immer!", icon = "Klee4", farbe = rgb(150, 84, 236), zufall = true, chancen = true },
	{ key = "Staerke", id = 2129031041, preis = 149, name = "x2 Stärke", text = "Doppelte Erfahrung bei jedem Training.", icon = "Staerke", farbe = rgb(48, 140, 240) },
	{ key = "Rucksack", id = 2130228746, preis = 99, name = "+10 Rucksack", text = "20 statt 10 Plätze für deine Tiere.", icon = "RucksackPlus", farbe = rgb(240, 132, 44) },
	{ key = "AutoTraining", id = 2132754758, preis = 149, name = "Auto-Training", text = "Trainiert überall weiter, mit halbem Tempo.", icon = "AutoTraining", farbe = rgb(30, 178, 190) },
}
S.ARTIKEL = {
	{ key = "Glueckstrank", id = 3749906543, preis = 29, seite = "Boosts", name = "Glückstrank", text = "x2 Glück für 15 Minuten.", icon = "Glueckstrank", farbe = rgb(62, 190, 84), boost = "Glueck", sek = 900, zufall = true, chancen = true },
	{ key = "Glueckstrank3", id = 3749906609, preis = 69, seite = "Boosts", name = "3 Glückstränke", text = "x2 Glück für 45 Minuten.", icon = "Glueckstrank3", farbe = rgb(28, 160, 130), boost = "Glueck", sek = 2700, zufall = true, chancen = true },
	{ key = "Trainingstrank", id = 3749906616, preis = 29, seite = "Boosts", name = "Trainings-Boost", text = "x2 Erfahrung für 15 Minuten.", icon = "Trainingstrank", farbe = rgb(48, 140, 240), boost = "Training", sek = 900 },
	{ key = "SuperPuster", id = 3749906621, preis = 99, seite = "Boosts", name = "Super-Puster", text = "Dein nächstes Tier ist episch oder besser!", icon = "SuperBlase", farbe = rgb(246, 160, 30), super = 1, zufall = true, chancen = true },
	-- Gluecks-Puster: ein Wurf mit x3 Chance auf Legendaer und Mythisch (S.glueckPuster). Nicht einfach mehr Glueck: das ist in den hinteren Welten schon ausgereizt.
	{ key = "Puster1", id = 0, preis = 15, seite = "Glück", name = "1 Wurf", icon = "Klee", farbe = rgb(40, 160, 90), puster = 1, zufall = true, chancen = true },
	{ key = "Puster3", id = 0, preis = 39, seite = "Glück", name = "3 Würfe", icon = "Klee", farbe = rgb(40, 160, 90), puster = 3, band = "Gut", zufall = true, chancen = true },
	{ key = "Puster10", id = 0, preis = 119, seite = "Glück", name = "10 Würfe", icon = "Klee", farbe = rgb(40, 160, 90), puster = 10, band = "Super", zufall = true, chancen = true },
	{ key = "Puster25", id = 0, preis = 269, seite = "Glück", name = "25 Würfe", icon = "Klee", farbe = rgb(40, 160, 90), puster = 25, band = "Best", zufall = true, chancen = true },
	-- Geldpakete: Menge = Einkommen * sek, mindestens min. Geld kauft Seifen mit Glueck -> gilt mit als bezahlter Zufall.
	{ key = "GeldKlein", id = 3749906626, preis = 25, seite = "Geld", name = "Bündel", icon = "Geld1", farbe = rgb(88, 186, 74), sek = 600, min = 2500, zufall = true },
	{ key = "GeldMittel", id = 3749906636, preis = 79, seite = "Geld", name = "Stapel", icon = "Geld2", farbe = rgb(38, 170, 110), sek = 2700, min = 15000, band = "Gut", zufall = true },
	{ key = "GeldGross", id = 3749906651, preis = 199, seite = "Geld", name = "Berg", icon = "Geld3", farbe = rgb(240, 160, 36), sek = 10800, min = 75000, band = "Super", zufall = true },
	{ key = "GeldTruhe", id = 0, preis = 399, seite = "Geld", name = "Schatztruhe", icon = "Truhe", farbe = rgb(236, 120, 40), sek = 25200, min = 200000, band = "Best", zufall = true },
	-- Staerke: waechst mit. anteil = Teil der jetzigen Pustkraft, mindest = wenigstens so viel (fuer den Anfang). Groessere Pakete geben je Robux mehr.
	{ key = "StaerkeKlein", id = 3750621363, preis = 39, seite = "Stärke", name = "Kleiner Schub", icon = "Staerke", farbe = rgb(48, 140, 240), anteil = 0.1, mindest = 10 },
	{ key = "StaerkeMittel", id = 3750621380, preis = 119, seite = "Stärke", name = "Großer Schub", icon = "Staerke", farbe = rgb(150, 84, 236), anteil = 0.5, mindest = 40, band = "Gut" },
	{ key = "StaerkeGross", id = 3750621400, preis = 249, seite = "Stärke", name = "Mega-Schub", icon = "Staerke", farbe = rgb(240, 90, 60), anteil = 1.5, mindest = 100, band = "Best" },
}
-- Rebirth ueberspringen: je Stufe ein eigener Artikel (Roblox kennt nur feste Preise). Reihenfolge = Rebirth 1..10
local REBIRTH_IDS = { 3750525951, 3750526086, 3750526096, 3750526111, 3750526130, 3750526150, 3750526173, 3750526191, 3750526204, 3750526222 }
for i, r in D.REBIRTH do
	table.insert(S.ARTIKEL, { key = "Rebirth" .. i, id = REBIRTH_IDS[i], preis = r.robux, seite = "Rebirth", name = "Rebirth " .. i, rebirth = i })
end
-- Baender auf den Karten (band): "Best" = am meisten je Robux in der Reihe; bei neuen Preisen nachrechnen
S.BAND = { Gut = "Guter Wert", Super = "Super Wert", Best = "Bester Wert" }
S.nachKey = {}
for _, l in { S.PAESSE, S.ARTIKEL } do
	for _, e in l do S.nachKey[e.key] = e end
end

-- ===== Taegliche Belohnung: 7 Tage, danach wieder Tag 1. Verpasste Tage setzen nichts zurueck. =====
S.TAGE = {
	{ icon = "Geld1", geld = 300, min = 1000 },
	{ icon = "Glueckstrank", glueck = 300 },
	{ icon = "Geld1", geld = 900, min = 4000 },
	{ icon = "Glueckstrank", glueck = 600 },
	{ icon = "Geld2", geld = 1800, min = 12000 },
	{ icon = "Truhe", geld = 3600, min = 30000 },
	{ tier = true, groesse = 2 }, -- episches Tier in GROSS
}
function S.heute() return math.floor(os.time() / 86400) end -- Tageswechsel um 0 Uhr UTC
function S.geldMenge(e, einkommen) return math.floor(math.max(e.min or 0, (einkommen or 0) * (e.sek or e.geld or 0))) end
-- Staerke-Paket: gibt neue Stufe, Plus an Pustkraft zurueck (ganze Stufen, aufgerundet). angebot = Plus, das beim Klick im Shop stand
function S.staerkePaket(e, stufe, angebot)
	local jetzt = D.pustkraft(stufe)
	local neu = math.max(stufe + 1, D.stufeFuer(jetzt + math.max(e.mindest, jetzt * e.anteil, angebot or 0)))
	return neu, D.pustkraft(neu) - jetzt
end
-- Tag 7: episches Tier aus dem weitesten Biom, das der Spieler erreicht
function S.tag7Tier(stufe, seife)
	local b = D.biomBei(D.landeWeite(D.pustkraft(stufe or 1), seife or 1))
	for _, t in D.TierListe do
		if t.biom == b.id and t.selten == "Episch" then return t end
	end
end

-- ===== Wirkung (Attribute setzt nur der Server) =====
function S.hat(p, key) return p:GetAttribute("Pass_" .. key) == true end
local function boost(p, name) return (p:GetAttribute("Boost" .. name) or 0) > 0 end
-- Pass und Trank werden addiert: x2 + x2 = x3
function S.glueckFaktor(p) return 1 + (if S.hat(p, "Glueck") then 1 else 0) + (if boost(p, "Glueck") then 1 else 0) end
function S.trainingFaktor(p) return 1 + (if S.hat(p, "Staerke") then 1 else 0) + (if boost(p, "Training") then 1 else 0) end
function S.geldFaktor(p) return D.rebirthMult(p:GetAttribute("Rebirth")) * (if S.hat(p, "Geld") then 2 else 1) end -- Rebirth x Pass
function S.rucksack(p) return D.RUCKSACK + (if S.hat(p, "Rucksack") then 10 else 0) end
S.AUTO_TEMPO = 0.5

-- Super-Puster: nur Episch oder besser, Chancen untereinander wie sonst (auf 100 % hochgerechnet)
function S.nurEpisch(liste)
	local neu, summe = {}, 0
	for _, e in liste do
		if D.Seltenheit[D.Tiere[e.id].selten].rang >= 4 then
			table.insert(neu, { id = e.id, p = e.p })
			summe += e.p
		end
	end
	for _, e in neu do e.p /= summe end
	return neu
end

-- Gluecks-Puster: Legendaer und Mythisch dreimal so wahrscheinlich, der Rest teilt sich den Platz
S.PUSTER_FAKTOR = 3
function S.glueckPuster(liste)
	local neu, summe = {}, 0
	for _, e in liste do
		local w = e.p * (if D.Seltenheit[D.Tiere[e.id].selten].rang >= 5 then S.PUSTER_FAKTOR else 1)
		table.insert(neu, { id = e.id, p = w })
		summe += w
	end
	for _, e in neu do e.p /= summe end
	return neu
end

return S
