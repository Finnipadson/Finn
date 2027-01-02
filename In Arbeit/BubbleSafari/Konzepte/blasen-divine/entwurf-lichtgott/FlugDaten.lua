-- Bubble Safari: FlugDaten (ModuleScript). Alle Stellschrauben der Fluganimationen und die Flugbahn. Wer etwas feiner einstellen will, aendert nur hier.
-- Die Bahn ist die Rechnung, die es schon immer gab (Weite, Dauer, Hoehe, Bremsen). Alles andere im Ordner Flug* ist nur Darstellung und aendert Weite, Dauer, Ziel und Gewinn nie.
local F = {}

F.SB = 50 -- halbe Schluchtbreite (wie Map.lua)
F.START = Vector3.new(0, 9, 5.9) -- vor der Mitte der Pustlinie
function F.startVor(hrp) return if hrp then Vector3.new(hrp.Position.X, F.START.Y, hrp.Position.Z + 8.5) else F.START end -- vor der Figur
function F.ziel(start, weite, drift, groesse)
	return Vector3.new(math.clamp(start.X + drift, -(F.SB - 18), F.SB - 18), groesse / 2, weite)
end
-- Ort der Blase s Sekunden nach dem Start
function F.bahn(start, weite, drift, dauer, groesse)
	local ziel = F.ziel(start, weite, drift, groesse)
	return function(s)
		local t = math.clamp(s / dauer, 0, 1)
		local u = 1 - (1 - t) ^ 2.2
		return start:Lerp(ziel, u) + Vector3.new(math.sin(t * 9) * 1.5, math.sin(math.pi * u) * 22, 0), t
	end, ziel
end

F.UEBERGANG = 0.5 -- s: so lange holt das Bild die (sofort volle) Fluggeschwindigkeit weich ein
F.FADE = 0.6 -- s: Schweife blenden nach der Landung aus
F.LADE = 0.55 -- s: so lange vor dem Abschuss sammelt sich die Energie (im Schnellmodus kuerzer, steht dann in lauf.lade)
F.LOD = { 130, 320, 900 } -- Abstand zur Kamera: nah / mittel / fern, dahinter nur noch die Blase
-- Verformung beim Abschuss: Zeit ab dem Abschuss, Streckung nach vorn (0 = rund); danach federt sie einmal etwas breiter zurueck
F.LOESEN = { { 0, 0 }, { 0.05, 0.22 }, { 0.15, 0.24 }, { 0.4, 0.09 }, { 0.68, -0.08 }, { 0.88, 0.025 }, { 1.1, 0 } }

-- streck: Laenge bei vollem Tempo, wabern: Staerke der Oberflaeche (1-4 %), schwank: seitliches Schweben (Studs), spur: Laenge des Schweifs in Durchmessern,
-- kamera: hinter, hoch, seitlich, Blick voraus (Studs) + Blickfeld; laut: Dauerton; druck: so klein wird sie kurz vor dem Abschuss zusammengedrueckt, wucht: Staerke des Abschusses (Welle, Licht, Wackeln, Rueckstoss)
F.normal = { streck = 0.09, wabern = 0.03, weich = 1, schwank = 0.32, ziehen = 1, druck = 0.92, wucht = 0.45, spur = 2.6, laut = 0.3, kamera = { 26, 11, 5, 14, 70 } }
F.overcharge = { streck = 0.14, wabern = 0.035, weich = 2.4, schwank = 0.2, ziehen = 1.1, druck = 0.87, wucht = 1, spur = 3, laut = 0.34, kamera = { 27, 12, 8, 13, 71 } }
F.tornado = { streck = 0.08, wabern = 0.035, weich = 1.5, schwank = 0.35, ziehen = 1, druck = 0.88, wucht = 0.85, spur = 2.9, laut = 0.36, kamera = { 28, 12.5, 9, 13, 70 } }
F.cosmic = { streck = 0.06, wabern = 0.015, weich = 0.6, schwank = 0.25, ziehen = 1, druck = 0.86, wucht = 0.95, spur = 3.1, laut = 0.36, kamera = { 29, 13, 9, 13, 70 } }
F.divine = { streck = 0.05, wabern = 0.014, weich = 0.6, schwank = 0.15, ziehen = 1, druck = 0.85, wucht = 1.2, spur = 3.2, laut = 0.38, kamera = { 33, 12, 9, 13, 70 } }

-- OVERCHARGE laeuft gedehnt: { Zeit in den Tabellen von Overcharge/PusteFigur, echte Sekunde }. Beide Uhren kommen nur von hier; Ton (UI/overcharge2_ton.py) und Unwetter rechnen in echten Sekunden
F.DEHNUNG = { { 0, 0 }, { 0.36, 0.42 }, { 1.15, 1.75 }, { 1.75, 3 }, { 2, 3.35 }, { 2.45, 4.1 }, { 3.2, 5.25 }, { 3.95, 6 } }
-- COSMIC BUBBLE ebenso; Ton UI/cosmic2_ton.py und Kulisse Weltall.lua rechnen in echten Sekunden
F.DEHNUNG_COSMIC = { { 0, 0 }, { 0.6, 0.65 }, { 1.4, 2.2 }, { 2.42, 4.3 }, { 2.85, 4.95 }, { 3.1, 5.35 }, { 3.4, 5.8 }, { 4.1, 7 }, { 5, 8.3 }, { 5.75, 9.05 } }
-- DIVINE BREATH ebenso; Ton UI/divine2_ton.py und Kulisse Lichtgott.lua rechnen in echten Sekunden
F.DEHNUNG_DIVINE = { { 0, 0 }, { 0.5, 0.55 }, { 1.35, 2.5 }, { 1.68, 4.4 }, { 2.2, 5.2 }, { 2.86, 6 }, { 3.1, 6.5 }, { 3.85, 7.7 }, { 4, 7.95 }, { 4.55, 9.3 }, { 4.92, 9.95 }, { 5.4, 10.8 }, { 6, 11.6 }, { 6.75, 12.35 } }
local function lies(d, t, von, nach)
	for i = 2, #d do
		local a, b = d[i - 1], d[i]
		if t < b[von] or i == #d then return a[nach] + (b[nach] - a[nach]) * (t - a[von]) / (b[von] - a[von]) end
	end
end
function F.overEcht(tabelle) return lies(F.DEHNUNG, tabelle, 1, 2) end
function F.overUhr(echt) return lies(F.DEHNUNG, echt, 2, 1) end
function F.cosmicEcht(tabelle) return lies(F.DEHNUNG_COSMIC, tabelle, 1, 2) end
function F.cosmicUhr(echt) return lies(F.DEHNUNG_COSMIC, echt, 2, 1) end
function F.divineEcht(tabelle) return lies(F.DEHNUNG_DIVINE, tabelle, 1, 2) end
function F.divineUhr(echt) return lies(F.DEHNUNG_DIVINE, echt, 2, 1) end

return F
