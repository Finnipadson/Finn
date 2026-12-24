# Shop-Erweiterung + Event-Kugel (Entwurf 23.12.2026, noch nichts gebaut, Entscheidung beim User)

Vorbild: Shop-Screenshots des Users (anderes Spiel). Nur die Ideen übernehmen, eigene Bilder, Tiere und Namen.

## Schon vorhanden
x2 Geld, x2 Glück, x2 Stärke (Pässe), 3 Geldpakete, 3 Stärke-Pakete, Tränke, Super-Puster, Chancen-Fenster.

## 1. Event: „Winterkugel“ (statt Ei)
- Schneekugel, passt zu den Blasen. Öffnen = vorhandene Enthüllung (PetRevealController), Kugel statt Blase.
- 6 eigene Tiere, nur im Event. Chancen 40 / 27 / 18 / 10 / 4 / 1 %.
- Verdienst = Anteil vom besten normalen Tier des Spielers: 50 / 75 / 100 / 150 / 200 / 300 %. Wächst also mit und bleibt nützlich. Nicht 1.000 % wie im Vorbild: das hebelt die Rebirth-Preise aus. Höchstens 3 Event-Tiere zählen gleichzeitig im Gehege. Vor dem Bau mit `Werkzeuge/rebirth_simulation.py` prüfen.
- Preise: 1 = 99, 3 = 249, 10 = 749, 50 = 2999 Robux (24.12.2026 erhöht). Dazu jeden Tag 1 Kugel gratis.
- Endzeit fest auf dem Server, Anzeige „Endet in …“. Danach kein Kauf mehr, Tiere und ungeöffnete Kugeln bleiben.
- Pflicht: Chancen vor dem Kauf; bei `ArePaidRandomItemsRestricted` Kauf aus, Gratis-Kugel bleibt; Server prüft; Fragebogen zur Altersfreigabe bei Roblox anpassen (User).
- System allgemein bauen (Liste `S.EVENTS`), damit Ostern/Halloween nur neue Tiere und Bilder brauchen.
- Braucht vom User: Bilder der 6 Tiere (wie bei den Welten) + Kugel + Hintergrund. Prompts liefere ich.

## 2. Glücks-Puster (Einzelwürfe)
- x10 Glück für den nächsten Wurf; +1 / +3 / +10 / +25 für 25 / 65 / 199 / 449 Robux (24.12.2026 erhöht). Zähler wie Super-Puster, Knopf zum Ein-/Ausschalten, damit keiner aus Versehen verbraucht wird.

## 3. Pass „x3 Mutationen“
- 299 Robux, Chancen-Fenster zeigt die geänderten Werte. Wirkung auf das Einkommen vorher nachrechnen.

## 4. Aussehen
- Alles in einer Liste zum Scrollen mit Überschriften, Event-Banner oben. Bänder „Guter Wert“ / „Bester Wert“ (nur, wenn es pro Robux stimmt), Strahlen hinter dem Bild, Menge in eigener Zeile.
- Viertes Geldpaket „Schatztruhe“ (399 Robux).

## Reihenfolge
Erst 4 + 2 (keine Bilder nötig), dann 1, zuletzt 3.

## Stand 23.12.2026
Gebaut: Scroll-Shop mit Bändern, Glücks-Puster (geändert: x3 Chance auf Legendär/Mythisch statt x10 Glück), Schatztruhe. Winterkugel mit 6 Tieren eingebaut (23.12.2026). Offen: Robux-Artikel für die Winterkugel, Mutations-Pass.
