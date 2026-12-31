-- Bubble Safari: Shop (Robux) + taegliche Belohnung - gemeinsame Daten und Formeln (ModuleScript in ReplicatedStorage)
-- id = 0: noch nicht bei Roblox angelegt, der Shop zeigt dann "Bald verfügbar".
-- zufall = true: Glueck oder etwas, womit man Glueck kaufen kann -> in Laendern mit ArePaidRandomItemsRestricted ausgeblendet.
local D = require(script.Parent:WaitForChild("Daten"))
local S = {}

local function rgb(r, g, b) return Color3.fromRGB(r, g, b) end

S.PAESSE = {
	{ key = "Geld", id = 2131687182, preis = 199, name = "x2 Geld", text = "Für immer doppelt Geld von allen Tieren!", icon = "PGeld", farbe = rgb(16, 160, 50) },
	{ key = "Glueck", id = 2132610801, preis = 249, name = "x2 Glück", text = "Für immer mehr seltene und große Tiere!", icon = "PGlueck", farbe = rgb(130, 30, 226), zufall = true, chancen = true },
	{ key = "Staerke", id = 2129031041, preis = 149, name = "x2 Stärke", text = "Doppelte Erfahrung bei jedem Training.", icon = "PStaerke", farbe = rgb(24, 96, 240) },
	{ key = "Rucksack", id = 2130228746, preis = 99, name = "+10 Rucksack", text = "20 statt 10 Plätze für deine Tiere.", icon = "PRucksack", farbe = rgb(244, 112, 20) },
	{ key = "AutoTraining", id = 2132754758, preis = 149, name = "Auto-Training", text = "Trainiert überall, mit halbem Tempo.", icon = "PAuto", farbe = rgb(0, 176, 200) },
}
S.ARTIKEL = {
	{ key = "Glueckstrank", id = 3749906543, preis = 59, seite = "Boosts", name = "Glückstrank", text = "x2 Glück für 15 Minuten.", icon = "Trank", farbe = rgb(92, 26, 176), boost = "Glueck", sek = 900, zufall = true, chancen = true },
	{ key = "Glueckstrank3", id = 3749906609, preis = 149, seite = "Boosts", name = "3 Glückstränke", text = "x2 Glück für 45 Minuten.", icon = "Trank3", farbe = rgb(92, 26, 176), boost = "Glueck", sek = 2700, zufall = true, chancen = true },
	{ key = "Trainingstrank", id = 3749906616, preis = 29, seite = "Boosts", name = "Trainings-Boost", text = "x2 Erfahrung für 15 Minuten.", icon = "TrankBlau", farbe = rgb(92, 26, 176), boost = "Training", sek = 900 },
	-- Super-Puster: nicht mehr im Shop (Gluecks-Puster ersetzt ihn). Der Eintrag bleibt fuer noch offene Belege, vorhandene kann man aufbrauchen.
	{ key = "SuperPuster", id = 3749906621, preis = 99, seite = "Alt", alt = true, name = "Super-Puster", text = "Dein nächstes Tier ist episch oder besser!", icon = "SuperBall", farbe = rgb(92, 26, 176), super = 1, zufall = true, chancen = true },
	-- Gluecks-Puster: ein Wurf mit x3 Chance auf die 2 seltensten Tiere (S.glueckPuster). Nicht einfach mehr Glueck: das ist in den hinteren Welten schon ausgereizt.
	{ key = "Puster1", id = 3750674122, preis = 25, seite = "Glück", name = "1 Wurf", icon = "Puster1", farbe = rgb(120, 210, 20), puster = 1, zufall = true, chancen = true },
	{ key = "Puster3", id = 3750674140, preis = 65, seite = "Glück", name = "3 Würfe", icon = "Puster3", farbe = rgb(20, 176, 70), puster = 3, band = "Gut", zufall = true, chancen = true },
	{ key = "Puster10", id = 3750674162, preis = 199, seite = "Glück", name = "10 Würfe", icon = "Puster10", farbe = rgb(0, 190, 200), puster = 10, band = "Super", zufall = true, chancen = true },
	{ key = "Puster25", id = 3750674179, preis = 449, seite = "Glück", name = "25 Würfe", icon = "Puster25", farbe = rgb(140, 30, 240), puster = 25, band = "Best", zufall = true, chancen = true },
	-- Geldpakete: Menge = Einkommen * sek, mindestens min. Geld kauft Seifen mit Glueck -> gilt mit als bezahlter Zufall.
	{ key = "GeldKlein", id = 3749906626, preis = 25, seite = "Geld", name = "Bündel", icon = "Geld1x", farbe = rgb(70, 200, 40), sek = 600, min = 2500, zufall = true },
	{ key = "GeldMittel", id = 3749906636, preis = 79, seite = "Geld", name = "Stapel", icon = "Geld2x", farbe = rgb(0, 170, 90), sek = 2700, min = 15000, band = "Gut", zufall = true },
	{ key = "GeldGross", id = 3749906651, preis = 199, seite = "Geld", name = "Berg", icon = "Geld3x", farbe = rgb(246, 176, 10), sek = 10800, min = 75000, band = "Super", zufall = true },
	{ key = "GeldTruhe", id = 3750674190, preis = 399, seite = "Geld", name = "Schatztruhe", icon = "Geld4x", farbe = rgb(250, 104, 10), sek = 25200, min = 200000, band = "Best", zufall = true },
	-- Staerke: waechst mit. anteil = Teil der jetzigen Pustkraft, mindest = wenigstens so viel (fuer den Anfang). Groessere Pakete geben je Robux mehr.
	{ key = "StaerkeKlein", id = 3750621363, preis = 39, seite = "Stärke", name = "Kleiner Schub", icon = "Hantel1", farbe = rgb(20, 110, 246), anteil = 0.1, mindest = 10 },
	{ key = "StaerkeMittel", id = 3750621380, preis = 119, seite = "Stärke", name = "Großer Schub", icon = "Hantel2", farbe = rgb(124, 26, 236), anteil = 0.2, mindest = 40, band = "Gut" },
	{ key = "StaerkeGross", id = 3750621400, preis = 249, seite = "Stärke", name = "Mega-Schub", icon = "Hantel3", farbe = rgb(240, 60, 50), anteil = 0.4, mindest = 100, band = "Best" },
}
-- Rebirth ueberspringen: je Stufe ein eigener Artikel (Roblox kennt nur feste Preise). Reihenfolge = Rebirth 1..10
local REBIRTH_IDS = { 3750525951, 3750526086, 3750526096, 3750526111, 3750526130, 3750526150, 3750526173, 3750526191, 3750526204, 3750526222 }
for i, r in D.REBIRTH do
	table.insert(S.ARTIKEL, { key = "Rebirth" .. i, id = REBIRTH_IDS[i], preis = r.robux, seite = "Rebirth", name = "Rebirth " .. i, rebirth = i })
end
-- Paesse verschenken: geht bei Roblox nur ueber eigene Artikel (gleicher Preis). key = "Geschenk" .. Pass-key
local PASS_GESCHENK_IDS = { Geld = 3750674208, Glueck = 3750674232, Staerke = 3750674244, Rucksack = 3750674262, AutoTraining = 3750674279 }
for _, e in S.PAESSE do
	table.insert(S.ARTIKEL, { key = "Geschenk" .. e.key, id = PASS_GESCHENK_IDS[e.key], preis = e.preis, seite = "Geschenk", name = e.name, pass = e.key, nurGeschenk = true, zufall = e.zufall })
end
-- Events: Kugeln mit eigenen Tieren (D.EventTiere). Neues Event = Eintrag hier + Tiere + Bilder. Nach ende: kein Kauf, keine Gratis-Kugel; Tiere und ungeoeffnete Kugeln bleiben.
S.EVENTS = {
	{ id = "Winterkugel", name = "WINTERKUGEL", ort = "Schnee", ende = DateTime.fromUniversalTime(2027, 1, 17, 23).UnixTimestamp, -- 18.01.2027, 0 Uhr deutsche Zeit
		bild = { Banner = "rbxassetid://75271284920690", Kugel = "rbxassetid://115132814470494", KugelOffen = "rbxassetid://79458159358992", Wecker = "rbxassetid://78551220172738", Rahmen = "rbxassetid://125003085093123", RahmenBunt = "rbxassetid://126728976975701" },
		pakete = { { 50, 2999, 3751281523 }, { 10, 749, 3751281502 }, { 3, 249, 3751281477 }, { 1, 99, 3751281383 } } }, -- Kugeln, Robux, Artikel-Id
}
S.eventNach = {}
for _, ev in S.EVENTS do
	S.eventNach[ev.id] = ev
	for _, k in ev.pakete do
		table.insert(S.ARTIKEL, { key = ev.id .. k[1], id = k[3], preis = k[2], seite = "Event", name = k[1] .. (if k[1] == 1 then " Kugel" else " Kugeln"), icon = "Geschenk", event = ev.id, kugeln = k[1], zufall = true })
	end
end
function S.eventRest(ev) return ev.ende - workspace:GetServerTimeNow() end -- Sekunden, <= 0 = vorbei
function S.eventTiere(ev)
	local l = {}
	for _, t in D.EventTiere do if t.event == ev.id then table.insert(l, t) end end
	return l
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
-- Tag 7: drittseltenstes Tier (Platz 5) aus dem weitesten Biom, das der Spieler erreicht
function S.tag7Tier(stufe, seife)
	local b = D.biomBei(D.landeWeite(D.pustkraft(stufe or 1), seife or 1))
	for _, t in D.TierListe do
		if t.biom == b.id and t.platz == 5 then return t end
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

-- Super-Puster: nur die 3 seltensten Tiere der Welt (ueberall mindestens Episch), Chancen untereinander wie sonst (auf 100 % hochgerechnet)
function S.nurEpisch(liste)
	local neu, summe = {}, 0
	for _, e in liste do
		if D.Tiere[e.id].platz >= 5 then
			table.insert(neu, { id = e.id, p = e.p })
			summe += e.p
		end
	end
	for _, e in neu do e.p /= summe end
	return neu
end

-- Gluecks-Puster: die 2 seltensten Tiere der Welt dreimal so wahrscheinlich, der Rest teilt sich den Platz
S.PUSTER_FAKTOR = 3
function S.glueckPuster(liste)
	local neu, summe = {}, 0
	for _, e in liste do
		local w = e.p * (if D.Tiere[e.id].platz >= 6 then S.PUSTER_FAKTOR else 1)
		table.insert(neu, { id = e.id, p = w })
		summe += w
	end
	for _, e in neu do e.p /= summe end
	return neu
end

return S
