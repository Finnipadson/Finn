# Rekonstruktionsbericht – blocky-figure-skills

Quelle: 20 Screenshots (IMG-001 … IMG-020), vermutlich aus einem Vorstellungsvideo eines Skill-Pakets.
Kein Originaltext der SKILL.md-Dateien, kein Code außer der STEPS-Liste (IMG-007) war verfügbar.
Alle Skripte sind daher **rekonstruierte Neuimplementierungen**.

## A. Was der Original-Skill ist
Ein Paket aus **5 Skills** (Nummerierung SKILL 1–5 in IMG-004/007/009/015/018) für einen KI-Agenten,
der per Blender-Python Spielfiguren im „Sammelfigur auf Sockel“-Look baut:
1. **stud-style** – Stilregeln (Blöcke, scharfe Kanten, kräftige Farben, aufgedruckte Noppen, Farbregel 60/30/10).
2. **plan first** – Teileliste → ein wiederholt ausführbares Build-Skript (`STEPS` = Liste aus (Label, Funktion)) + Prüfschleife look → find what's off → fix · repeat.
3. **blocky-animals** – Tiere/Kreaturen aus Blöcken mit Gesicht und Tusche-Umriss; „many small tilted blocks, never a smooth blob“.
4. **showcase** – animierter Clip mit Glow: Atmen, Kopf schaut umher, Flügel + Schwanz, perfekte Schleife; Presets abyss/void/lava/sunset; Regler calm ↔ wild.
5. **roblox-export** – Import nach Roblox Studio in richtiger Größe, Noppen und Farben aufgemalt.

## B. Evidenzmatrix
| ID | Erkenntnis | Bilder | Kategorie | Konf. | Umsetzung im Skill |
|---|---|---|---|---|---|
| E01 | Noppen als Textur, keine Geometrie/Bumps | 004, 005 | BESTÄTIGT | 95 | `stud_mat` (UV-Raster), Regel S3 |
| E02 | 3–5 Farben, 60/30/10 | 006 | BESTÄTIGT | 95 | `palette()`, Regel S4 |
| E03 | Gold als Standard-Akzent + eine Glow-Farbe | 001, 012–014, 019 | STARK ABGELEITET | 85 | Presets `accent` gold |
| E04 | Ein Build-Skript mit `STEPS=[(label, fn)]` | 007 | BESTÄTIGT | 95 | `build_template.py` |
| E05 | Idempotentes Neu-Ausführen | 007 („rerun“) | BESTÄTIGT | 90 | `bk.begin()` leert nur `BK_<name>` |
| E06 | Prüfschleife Rendern → Fehler → Fix | 008 | BESTÄTIGT | 90 | `contact_sheet` + Checkliste |
| E07 | Kreaturen aus vielen gekippten Blöcken | 011 | BESTÄTIGT | 95 | `block_cloud` |
| E08 | Gesichter: Blockaugen, eckige Pupillen, Mund mit Zähnen | 009, 010, 013 | BESTÄTIGT/ABGELEITET | 90 | `eyes`, `mouth` |
| E09 | Tusche-Umriss | 009 (Text), 001, 010 | BESTÄTIGT; Technik HYPOTHETISCH | 60 | Inverted Hull (ERGÄNZT als Wahl) |
| E10 | Sockel rund/achteckig, Goldrand, Blockring, Leuchtmarken | alle Modellbilder | STARK ABGELEITET | 90 | `pedestal()` |
| E11 | Schwebende Teile + gestrichelte Ringe | 001–003, 012 | STARK ABGELEITET | 75 | `dash_ring`, Rolle `bob` |
| E12 | Glow = Emission + Bloom | 012, 015 | HYPOTHETISCH | 70 | `glow_mat` + Compositor Glare Bloom |
| E13 | Animationsbausteine + perfekte Schleife | 016 | BESTÄTIGT (Technik ERGÄNZT) | 85 | Treiber mit Sinus, ganzzahlige Zyklen |
| E14 | Presets + calm↔wild | 017 | BESTÄTIGT (Werte ERGÄNZT) | 90 | `PRESETS`, `controller(wild)` |
| E15 | Hochformat-Clip | 009, 015, 016 | STARK ABGELEITET | 75 | `aspect="portrait"` |
| E16 | Roblox: richtige Größe, Noppen+Farben aufgemalt, kein Umriss | 018 | BESTÄTIGT (Text) / Technik HYPOTHETISCH | 65 | `export_roblox` (Kacheltextur je Farbe) |
| E17 | Kategorie „boss“ | 014 | HYPOTHETISCH | 50 | `category` im PLAN, Boss-Regeln |
| E18 | 3/4-Kamera, Verlaufshintergrund | alle | STARK ABGELEITET | 80 | `setup_stage` |

## C. Annahmen und Ergänzungen (nicht aus dem Original belegt)
| Ergänzung | Grund | Auswirkung |
|---|---|---|
| Gemeinsame Bibliothek `blocky_kit.py` im stud-style-Skill | Wiederverwendung über alle 5 Skills | Skills müssen als Geschwisterordner installiert werden |
| Zahlenwerte (CELL 0.1, BEVEL 0.008, OUTLINE 0.02, Preset-Farben, Amplituden) | aus Bildern geschätzt, im Test justiert | Original kann andere Werte haben |
| Inverted Hull statt Freestyle | schnell, animierbar, sauber in EEVEE | in Cycles keine Back-Face-Culling-Outline |
| Kontaktbogen (3 Ansichten in einem PNG) | spart Kontext beim „look“ | – |
| Checkliste A–F für „find what's off“ | Original zeigt nur das Prinzip | – |
| Roblox-Export: 1 BU = 1 Stud, Mesh pro Farbe, 32-px-Noppenkachel, Manifest, Luau für Neon | bewährte Einstellungen aus eigenen Projekten | Wiederholung der Textur in Roblox ungeprüft |
| Teststufe, Sicherheitsregel „nur BK_-Collections“ | Datenschutz der Szene | – |

## D. Fehlende Informationen
Original-Prompttext der SKILL.md-Dateien, genaue Outline-/Glow-Technik, Roblox-Importweg (FBX vs. Open Cloud),
Clip-Länge/FPS, Bedeutung weiterer Kategorien neben „boss“. Würde ein Original-Repo oder Video-Standbild mit Code
auftauchen, sollten E09, E12, E16 und die Zahlenwerte daran geprüft werden.

## E. Validierung (tatsächlich ausgeführt, Blender 5.3.0 headless)
- Beispielfigur „Lantern Owl“ gebaut, Kontaktbogen + Heldenbild gerendert, MP4-Loop (120 Frames) erzeugt, Roblox-FBX exportiert und re-importiert (Höhe exakt 8,0, Boden 0, 7 Teile, max. 1224 Dreiecke).
- Zwei echte Fehler im Test gefunden und behoben: veraltete Matrizen → falsche Kamerarahmung; zu dünner Umriss.
- Nicht getestet: Import in Roblox Studio, Loop-Nahtstelle visuell, andere Kreaturtypen, große Bosse (Performance).

## F. Abdeckung
Von 11 **bestätigten** Anforderungen (Tabelle in `tests/test_cases.md`) sind alle 11 durch Regeln + Code abgedeckt;
10 davon sind durch ausgeführte Tests belegt, 1 (Roblox-Import im Studio) nur bis zum FBX.
Die stilistischen Feinheiten der Originalbilder (Detaildichte, Effektreichtum der Boss-Modelle) erreicht der Skill
nur, wenn der Agent die Teilelisten entsprechend ausführlich plant – der Werkzeugkasten deckt sie ab, das Beispiel
ist bewusst einfach gehalten.
