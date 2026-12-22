-- Bubble Safari: FlugDaten (ModuleScript). Alle Stellschrauben der Fluganimationen und die Flugbahn. Wer etwas feiner einstellen will, aendert nur hier.
-- Die Bahn ist die Rechnung, die es schon immer gab (Weite, Dauer, Hoehe, Bremsen). Alles andere im Ordner Flug* ist nur Darstellung und aendert Weite, Dauer, Ziel und Gewinn nie.
local F = {}

F.SB = 50 -- halbe Schluchtbreite (wie Map.lua)
F.START = Vector3.new(0, 9, 0) -- ueber dem Wurfdeck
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
F.LOD = { 130, 320, 900 } -- Abstand zur Kamera: nah / mittel / fern, dahinter nur noch die Blase
-- Verformung beim Abloesen: Zeit ab dem Loesen, Streckung nach vorn (0 = rund)
F.LOESEN = { { -0.2, 0 }, { -0.1, 0.1 }, { 0, 0.26 }, { 0.08, -0.13 }, { 0.18, 0.1 }, { 0.27, -0.03 }, { 0.35, 0 } }

-- streck: Laenge bei vollem Tempo, wabern: Staerke der Oberflaeche (1-4 %), schwank: seitliches Schweben (Studs), spur: Laenge des Schweifs in Durchmessern,
-- kamera: hinter, hoch, seitlich, Blick voraus (Studs) + Blickfeld; laut: Dauerton
F.normal = { streck = 0.09, wabern = 0.03, weich = 1, schwank = 0.32, ziehen = 1, spur = 2.6, laut = 0.3, kamera = { 26, 11, 5, 14, 70 } }
F.overcharge = { streck = 0.14, wabern = 0.035, weich = 2.4, schwank = 0.2, ziehen = 1.15, spur = 3, laut = 0.34, kamera = { 27, 12, 8, 13, 71 } }
F.tornado = { streck = 0.08, wabern = 0.035, weich = 1.5, schwank = 0.35, ziehen = 0.9, spur = 2.9, laut = 0.36, kamera = { 28, 12.5, 9, 13, 70 } }
F.cosmic = { streck = 0.06, wabern = 0.015, weich = 0.6, schwank = 0.25, ziehen = 0.7, spur = 3.1, laut = 0.36, kamera = { 29, 13, 9, 13, 70 } }
F.divine = { streck = 0.05, wabern = 0.014, weich = 0.6, schwank = 0.15, ziehen = 0.7, spur = 3.2, laut = 0.38, kamera = { 33, 12, 9, 13, 70 } }

return F
