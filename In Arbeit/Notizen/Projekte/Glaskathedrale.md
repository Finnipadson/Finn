---
typ: spiel
status: idee (Bauplan fertig)
technik: Godot 4.7 (3D, Ego-Sicht, GDScript)
speicher: user://glaskathedrale_v1.json
erstellt: 2026-12-15
---

Incremental-Aufbauspiel mit Veredelung: An einer sonnigen Küste (Dorf Dünenhafen) schaufelst du Sand aus einer endlosen Düne und machst daraus Glas: Sand → Glasposten → Glasziegel / klare Scheibe → farbige Scheibe → bemaltes Glas → Fenster → Rosette. Daraus wächst Stück für Stück eine Kathedrale aus 100.000 Glasstücken. Erst alles von Hand (mit kurzen Minispielen), dann Gesellen, Rutschen, Bänder, Öfen, Kräne und die Dombauhütte. Jede Maschine hat Namen, eigenes Level (1–30, mit Skill 40), Spezialisierungen und einen Meistereffekt. Skill-Baum „Meisterrosette“ als rundes Buntglasfenster (6 Blätter, 285 Funken). Jeden Spieltag (12 min) geht die Sonne genau hinter der Kathedrale unter: Das „Abendleuchten“ zahlt für alles, was leuchtet. Nichts geht kaputt. Grafikstil nach dem Video zu „How They Built the Pyramids“ (sonnig, satte Farben, weiche Formen, Ego-Sicht mit Händen, helle Menüs), aber eigene Welt und eigene Modelle.

- Spiel (noch nicht angelegt): Godot-Projekt in `In Arbeit/Glaskathedrale/`
- Bauplan: [[glaskathedrale-plan]]
- Stil-Vorbild: https://www.youtube.com/watch?v=wrWPxf1a8nQ, Standbilder lokal in `Notizen/Design-Bibliothek/Bilder/Stil-Vorbild-Glaskathedrale/`

## Ziele

- Phase 0: Look-Probe (Düne, Meer, Kathedralen-Ecke, Abendleuchten mit farbigem Licht, Band mit glühendem Glas, Hände, zwei HUD-Felder) – Look und fps prüfen, bevor das Spiel wächst
- Phase 1: Bauabschnitt 1–4 spielbar (etwa 45 Minuten)
- Erste Kathedrale komplett (13 Bauabschnitte, etwa 6,5 Stunden), danach neue Küsten (Prestige)

## Offene Punkte

- [ ] Phase 0 bauen (Look-Probe)
- [ ] Phase 1 bauen (Spielbarer Kern, Abschnitt 1–4)
- [ ] Offene Fragen aus dem Bauplan klären: Kraft-System behalten, Name, Minispiele ganz automatisch, Rosetten-Entwurf, Koop, Reihenfolge mit [[Paketfieber]], Controller

## Notizen

- 15.12.2026: Entstanden aus der Ideensammlung „Incremental wie How They Built the Pyramids“ ([[Ideen]]): endlose Quelle, langsam von Hand, Schritt für Schritt automatisieren, veredeln. Gewünscht: ohne Glasbruch, mit Skill-Baum und einzeln levelbaren Maschinen
- 15.12.2026: Bauplan mit nachgerechneten Zahlen (Bauabschnitte = genau 100.000 Glasstücke, Meisterrosette = 285 Funken, Maschine bis Level 30 ≈ 32-facher Grundpreis). Vom Vorbild nur die Stil-Richtung übernommen, keine Modelle, Bilder, Symbole oder Namen
- Teilt viel Technik mit [[Paketfieber]] (Band-Simulation, Ego-Steuerung, HUD, Ton): Was zuerst gebaut wird, liefert die Grundlage für das andere
