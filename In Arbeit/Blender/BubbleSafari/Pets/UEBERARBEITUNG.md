# Überarbeitungsliste Pets (Stand 06.12.2026)

**Status: erledigt (06.12.2026).** Alle Punkte aus A und B umgesetzt, alle 24 Pets nach den Detailblättern neu gebaut bzw. überarbeitet.
Scores in `Blender/README.md`. Rest-Abweichungen: Seitenwerte von Kamel, Glühfledermaus und Kristallechse (Blatt-Seitenansicht ist 3/4),
Kristallechsen-Kopf sitzt etwas tiefer als im Konzept, Chamäleon-Rollschwanz vereinfacht.

**Nächste Runde (Details):** `DETAILPLAN.md`.

Gesichtet: `Renders/vergleich.png` aller 24 Pets (Konzept oben, Modell unten). Neubau mit `/blockfigur`, sobald
`Konzepte/details-<welt>.webp` da sind (Prompt: `BubbleSafari/Konzepte/prompt-detailblaetter.md`).

## A. Probleme bei allen Pets (zuerst im Baukasten `_petkit.py` lösen)

1. **Glatte Oberflächen mit Gitterlinien:** ybody/zbody ergeben glatte Eier oder Tonnen mit Fliesenmuster. Im Konzept sind es unregelmäßige, leicht gekippte Blöcke mit Relief und Farbwechsel. → Platten mit Höhen-/Kippversatz und mehr Farbstufen.
2. **Köpfe sind Kugeln oder Kisten mit flacher Front:** Schnauzen fehlen oder sind nur ein Kissen (Fuchs, Maus, Otter, Polarfuchs, Echse, Fennek, Kamel). → Kopf aus Schädel + eigener Schnauze + Wangen bauen.
3. **Fell/Federn als aufgeklebte Würfel** (puffs): wirkt wie Noppenfolie (Polarfuchs, Eule, Lamm, Fennek-Schwanz). → spitze, geschichtete Fellblätter wie beim Hirsch.
4. **Beine sind gerade Stöcke mit Kastenfüßen:** Gelenke, Oberschenkel und Pfoten mit Zehen fehlen. → Beine mit Knick (Ober-/Unterschenkel), Pfote breiter, Zehen sichtbar.
5. **Flache Platten von der Seite nur ein Strich:** Ohren (Moosmaus, Lamm), Seerosenblatt, Entenflügel, Eulenflügel, Fledermausflügel. → Dicke + Wölbung, Fläche zur Hauptansicht drehen.
6. **Fliegenpilze von oben sind rote Würfel mit weißen Quadraten.** → runde Kuppel aus mehr Segmenten, Punkte als Buckel.
7. **Schwänze sind Klumpen** (Fennek, Löwenzahnfuchs, Polarfuchs, Hase). → geformte, spitz zulaufende Fellschwänze.
8. **Panzer-Muster sind Schachbrett/Streifen** (Wüsten- und Moosschildkröte). → einzelne Schildplatten mit Rand und Relief.
9. **Farben teils zu grau/kalt** (Moosmaus, Lamm, Eule, Polarfuchs). → Paletten neu aus dem Konzept messen.
10. **Draufsicht jedes Mal prüfen** (Schwanz- und Flügelrichtung lagen mehrfach falsch).

## B. Pro Tier

### Wiese
- **Wiesenhase:** Kopf zu kastig, Kranz liegt wie ein Hut-Ring um den Kopf (von oben riesig), Schwanz ist eine graue Wolke, Rumpf/Keule zerfallen in Einzelteile.
- **Blütenlamm:** Ohren stehen waagerecht wie Bretter, Blumenkranz fast ohne Blüten, keine Blüten im Fell, Wolle zu gleichmäßig und grau.
- **Blumenigel:** Stacheln sind eine glatte Schale, die Blumen schweben als Ring über dem Kopf, keine einzelnen Stacheln, Füße winzig.
- **Löwenzahnfuchs:** Kopf eine Kugel ohne Schnauze, Ohren zu klein, Schwanz ein riesiges Ei, Beine dünne Stöcke, Körper zu lang.

### Pilzwald
- **Moosmaus:** Kopf eine Kiste ohne Schnauze, Ohren von hinten/oben nur Leisten, Moos ein gleichförmiger Blätterteppich, Farbe grau statt warmbraun.
- **Pilzkröte:** Körper eine Kiste mit flachem Rock, Hut-Punkte flache Quadrate, Maulpartie eine graue Platte, Beine Klötze.
- **Pilzhutwaschbär:** Hut glatt mit flachen Punkten, Schwanzringe wie gestapelte Scheiben, Körper kastig grau.
- **Moosdachs:** Körper eine Tonne, Moos ein Teppich, Pilze von oben Würfel, Pfoten fehlen fast.

### Sumpf
- **Seerosenfrosch:** Seerosenblatt eine dünne Scheibe ohne Kerbe, Körper eine Kiste, Beine flache Platten.
- **Schilfente:** Kopf eine glatte Kugel ohne Hals, Brust von vorne wie ein Rad, Flügel flache Kissen, Schwanz ein komischer Kegel. Komplett neu.
- **Moosschildkröte:** Panzer eine glatte gestreifte Kuppel mit flachen Moosquadraten statt Moospolstern.
- **Nebelotter:** Moos auf dem Kopf ein Klotz, Moosflecken flache Quadrate, Kopf rund, Schwanz zeigt von oben schräg nach oben (soll gerade nach hinten).

### Wüste
- **Fennek:** Kopf klein und rund, Ohren flach, Schwanz eine weiße Wolke (soll orange mit cremefarbener Spitze sein), Narbe auf der Keule sitzt in einem Kasten.
- **Kamel:** Höcker unter einer roten Kuppel verschwunden, Decke ohne Muster, Kopf ohne lange Schnauze, Beine dünn.
- **Chamäleon:** Gesicht wie eine Zielscheibe (Augenringe), Beine lange Spinnenbeine statt kurzer geknickter Beine, Kamm zu glatt.
- **Wüstenschildkröte:** Panzer ein Schachbrett-Wasserball, zu wenige Stacheln, keine Schildplatten.

### Schnee
- **Pinguin:** Körper ein glattes Ei, Flossen zu klein (im Konzept gefiedert und abstehend), Rückenkristalle als Quadrate, Schnabel zu klein.
- **Schneeeule:** Flügel flache Platten an der Seite, Federtupfer unruhig, Gesichtsschleier fehlt, Eisband zu breit. Komplett neu.
- **Polarfuchs:** Kopf eine Kugel, Schnauze flach, Fell wie Noppenfolie, Schwanz ein Klumpen, Beine Stöcke. Komplett neu.
- **Seehund:** Flecken fehlen fast, Kopf sitzt getrennt, Flossen flach.

### Kristall
- **Kristallmaus:** Kopf kastig ohne spitze Schnauze, Ohren achteckige Rahmen (sollen rund sein) mit flachem Rosa, Schwanz von oben schräg.
- **Glühfledermaus:** Flügelhaut ein Fächer aus Streifen (soll Flächen zwischen den Fingern sein), von oben nur Stöcke, Körper ohne Fellstruktur. Seitenansicht 60 %.
- **Edelsteinschildkröte:** Unterkörper ein flacher Rock, Beine kaum sichtbar, Kopf flach.
- **Kristallechse:** Kopf eine Kiste mit runder Schnauze, Beine gerade Röhren, Schwanzkristalle zu klein.

## Reihenfolge

1. Baukasten (A1–A8) verbessern, an 2 Testtieren prüfen: Polarfuchs (Fell, Kopf, Schwanz) und Schilfente (Kopf, Flügel).
2. Nach Eingang der Detailblätter Welt für Welt neu bauen, schlimmste zuerst: Ente, Eule, Polarfuchs, Fledermaus, Fennek, Chamäleon, Kamel, Igel.

## C. Funde aus den alten Vorlagen (`BubbleSafari/Konzepte/`)

- **`tiere-v2-<welt>.webp`** (obere Reihe = unsere 4 Pets): 3/4-Ansicht jedes Pets im selben Design. Als 3/4-Referenz für den Hero-Render nutzen.
- **`detailblatt-*.webp`** (Fennek, Kamel, Chamäleon, Wüstenschildkröte, Kristallmaus, Leuchtfledermaus, Edelsteinschildkröte, Kristallechse): **altes Design vom 29.11.** (ägyptisch, Gold/Türkis, Low-Poly) für die alten Meshes in `Blender/BubbleSafari/<Tier>/`. **Nicht verwenden**, das passt nicht zu den jetzigen Pets.
- **Kein Leuchten:** `_petkit.materials` macht alles mit `stud_mat`, also leuchten weder Kristalle noch Augen. Im Konzept leuchten Kristalle, Eis und die Augen der Kristallwelt (Maus, Fledermaus pink, Schildkröte cyan, Echse lila). → Schlüssel wie `cy/pu/ice/glow` als `glow_mat` (schwach, Stärke ca. 1,5–3) anlegen.
- **Gesichtsausdruck je Welt:** Die Wiese ist NIEDLICH: runde dunkle Augen mit 2 Glanzpunkten, keine finsteren Brauen, kleines „w“-Lächeln, rosa Nase. Alle anderen Welten haben finstere, schräge Brauen. → Hase-Brauen weg bzw. weich.
- **Mund/Zähne fehlen oft:** Frosch (breites Grinsen mit heller Lippe), Moosschildkröte (Zahnreihe), Otter (2 Nagezähne), Chamäleon und Kristallechse (weiße Zahnreihe), Seehund (Reißzähne + Zunge), Kröte (breiter Mund), Moosmaus (schiefes Grinsen).
- **Wangenbüschel** seitlich am Kopf: Fuchs, Fennek, Polarfuchs, Eule, Waschbär.

### Kleine Details pro Tier (aus den Ansichten + v2)
- Hase: weiße Blume oben mittig, rosa Blume an SEINEM linken Ohransatz; Kranz um den Hals (rosa/weiß), nicht auf dem Kopf; runder weißer Puschelschwanz.
- Lamm: rosa Blüten auch auf dem Hinterteil/Rücken; dunkelbraune Hufe; Glocke an Blätterhalsband.
- Igel: zwei Blütensorten (rosa + lila), einzelne braune Stachelstifte, rosa Ohren.
- Löwenzahnfuchs: dunkle Ohrspitzen, weiße Wangenbüschel, Ranken mit Blüten um den Schwanz, blauer Edelstein am Halsband.
- Moosmaus: Schwanzringe orange/braun, Pilz an der Spitze; Pilze verschieden groß.
- Pilzkröte: orangefarbenes Gesicht, böse Brauen, kleine Pilze rund um den Körperrand.
- Waschbär: Hut mit hellem Rand/Lamellen unten, orangefarbenes Amulett, schwarze Augenmaske bis zu den Ohren.
- Dachs: weißer Streifen von der Nase über den Kopf; größere Blätter im Moos.
- Frosch: Seerosenblatt mit Kerbe und Adern, mehrlagig.
- Ente: weißer Halsring, dunklere Kopfkappe, türkiser Spiegel am Flügel, kantiger Kopf (keine Kugel).
- Moosschildkröte: kantige Felsplatten mit Moos obendrauf, Sprossen, cremefarbene Krallen.
- Otter: kleines Moosbüschel auf dem Kopf, Moos mit Sprossen auf dem Rücken, weißes Kinn.
- Fennek: dunkle Ohrspitzen, rosa Ohrinneres, X-Narben (linke Wange + linkes Hinterbein), heller Schwanz mit cremefarbener Spitze.
- Kamel: rotes Zaumzeug mit Goldschnalle an der Brust, Goldquasten, brauner Sattel oben, rote Narben am Hals.
- Chamäleon: Helmkamm, dunkle Türkis-Streifen, sichtbare Zähne, Rollschwanz.
- Wüstenschildkröte: Panzerplatten braun/lila mit Kegelstacheln, X-Narbe an der linken Wange.
- Pinguin: gefiederte, abstehende Flossen mit Eisspitzen, Eiskamm.
- Schneeeule: graue Sprenkel, eisblaues Brustband (schmal), geschichtete Federn mit Eisspitzen.
- Polarfuchs: blaue Augen, schwarze Nase, dunkelblaue Pfoten, Eisspitzen im Fell.
- Seehund: offenes Maul mit Reißzähnen + Zunge, dunkle Flecken, Schnurrhaare.
- Kristall-Pets: leuchtende Augen + Kristalle, Kristallspitzen auch an Ohren/Krallen/Schwanzspitze.
