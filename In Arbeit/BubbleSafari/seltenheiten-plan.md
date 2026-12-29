# Neue Seltenheiten: Plan (29.12.2026: Schritt 1 gebaut, Schritt 2 und 3 offen)

**Geändert:** Die Verteilung unten ist überholt. Jetzt fangen spätere Welten höher an, aktueller Stand in `CLAUDE-NOTIZEN.md` unter „Seltenheiten“.

Vorlage: Video vom User (Tier-Index aus „Steal an Egg“). Reihenfolge dort: Gewöhnlich, Ungewöhnlich, Selten, Episch, Legendär, Mythisch, **Kosmisch, Geheim(nis), Ewig, Göttlich**. Die letzten vier fehlen uns. Dort 8 Tiere je Welt; in späteren Welten fallen die unteren Seltenheiten weg.

## Empfehlung: nur das seltenste Tier jeder Welt bekommt die neue Seltenheit
| Seltenheit | Welten | Tiere | Farbe | Enthüllungs-Szene |
|---|---|---|---|---|
| Mythisch | Wiese, Pilzwald, Sumpf | Frühlings-Einhorn, Wurzelgeist-Elch, Nebelschlange | Pink (wie jetzt) | Meteoriteneinschlag |
| Kosmisch | Wüste, Schnee | Sphinx-Katze, Yeti | dunkles Blauviolett mit Sternen | Dimensionsbruch (fertig) |
| Geheim | Kristall, Vulkan | Kristalldrache, Phönix | Schwarz mit weißem Rand | Falsche Enthüllung |
| Ewig | Gruselwald, Gewitterberge | Skelett-Hirsch, Wolken-Greif | Türkis | Eingefrorene Zeit |
| Göttlich | Tiefsee, Ruinen, Void | Krake, Ketten-Steinlöwe, Void-Behemoth | Weiß-Gold mit Strahlen | Beschwörung der Götter |

- Chance bleibt wie heute bei Mythisch (Gewicht 0,1; je nach Glück ca. 1 zu 750 in der Wiese bis 1 zu 190 im Void), Verdienst ebenfalls (mult 100). Keine neue Balance, keine neuen Modelle, Spielstände bleiben gültig (gespeichert wird nur die Tierart).
- **Nicht wie im Video alle Plätze verschieben:** Unser vierter Platz (Episch) kommt im Void auf 53 %, der fünfte auf 21 %. „Kosmisch“ wäre dann jeder zweite und „Geheim“ jeder fünfte Fang.

## Schritt 1: Grundlage
- `Daten.lua`: vier Einträge in `D.Seltenheit` (rang 7–10, mult 100) und `D.Grundgewicht` (0,1); `selten` bei 9 Tieren ändern.
- Farben/Rahmen: `NeuUI.SELTEN`, `UIStil.KARTE`, `PetRevealConfig.STUFEN` (Werte von Mythisch, eigene Farben).
- Enthüllung prüft an vielen Stellen `rang == 6` (Kamera, UI, SizeEffects) → im Controller `math.min(rang, 6)` für die Effekte, echter Rang für Karte und Farbe.
- `Sprache.lua` (Cosmic, Secret, Eternal, Divine), Shop-Text „Legendär und Mythisch“ → „Legendär und besser“ (Regel rang >= 5 passt schon), Testmenü 6 → 10, Tierschau, Bestand Event-Tiere unverändert.
- Prüfen: alle 9 Tiere enthüllen, Index, Rucksack, Chancen, Shop, Deutsch + Englisch, Handy-Größe.

## Schritt 2: Szenen
**Überholt:** Szenen laufen zufällig bei Platz 6 und 7 jeder Welt, nicht nach Seltenheit. Genauer Plan: `enthuellungs-szenen-plan.md`.

- Dimensionsbruch → Kosmisch sofort zuordnen (`K.SZENEN`). Die anderen vier aus `Desktop/PetReveals` nacheinander einbauen; bis dahin normale Mythisch-Enthüllung in eigener Farbe.

## Schritt 3 (Extras)
- Ansage an alle auf dem Server ab Kosmisch; Leuchten am Tier im Gehege; Geheim im Index nur als schwarzer Umriss mit „???“.

## Offen
- Namen: „Cosmic Bubble“ und „Divine Breath“ heißen schon unsere Spezialanimationen. Sie geben keine kosmischen/göttlichen Tiere, das kann verwirren.
