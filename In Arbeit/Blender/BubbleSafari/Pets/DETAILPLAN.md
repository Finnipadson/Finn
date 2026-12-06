# Detailplan Pets – Runde 3 (Stand 06.12.2026)

**Fortschritt:** Phase 0 erledigt (Detailkacheln A/B, `pet_farben.py`, Draufsicht mit Licht von oben). Phase 1 erledigt:
Belichtung +0,45 und matte Weißtöne (Hase ΔE 14,6 → 10,7), zufällige Plattentöne und Relief, weichere Kanten, neue Bausteine
(`ohr`, `pfote`, `auge_gelb`, `braue`, `kristall`/`kristalle`, `moos2`, `moss_drip`, `sprout`), dickere Blüten, erhabene Pilzpunkte.
Abnahme bestanden: Wiesenhase (92/84/90) und Moosschildkröte (82/83/81, ΔE 8,9). **Phase 2 erledigt (06.12.2026):** alle 24 Pets überarbeitet, jedes mit 2 Detail-Kameras (`shots=`),
gemessenen Konzeptfarben und gesenktem Glow. Farbabstand ΔE vorher meist 14–20, jetzt 8–12 (unter 10: Moosschildkröte, Kristall-Fledermaus,
Edelsteinschildkröte, Seehund, Schneeeule, Polarfuchs, Chamäleon, Fennek, Nebelotter). Scores siehe `Blender/README.md`.
Offen/Restpunkte: Blumenigel-Gesicht wirkt im Render grau (Schattierung der Frontfläche), Kristallechse ΔE 11, Pilzkröte ΔE 15
(Orange/Rot im Render dunkler als im Konzept), Seitenwerte Glühfledermaus 65 / Kristallechse 68 / Kamel 68 (schräge SIDE-Ansicht im Blatt).
Hinweis: Alle anderen Pets bekommen die Kit-Änderungen (Belichtung, Töne, Relief) erst beim nächsten `go_pet.sh … all`.

Grundlage: alle 24 `Renders/check.png` angesehen. Oben ist jeweils die Zeile aus `Konzepte/details-<welt>.webp`
(3/4, FACE, DETAIL A, DETAIL B), unten das Modell (Hero, Gesicht, Seite, Draufsicht).
Die Silhouetten stimmen meist schon (vorne 76–93 %). Die Abstände liegen fast nur noch bei Details, Farben und Oberflächen.
Die Überdeckung kann diese Unterschiede nicht messen. Darum braucht dieser Plan zuerst bessere Prüfwerkzeuge.

Feste Regeln (aus den bisherigen Fehlern):
- Hirsch-/Blockfiguren-Bauweise beibehalten, **keine Mini-Voxel-Hülle** (der User fand die Voxel-Version „viel schlechter“). Mehr Stufen und Relief entstehen nur über Platten, Kissen und Blöcke.
- Keine Plattform. Augen immer als echte 3D-Teile.
- Wiese = NIEDLICH: keine Brauen, runde dunkle Augen mit 2 Glanzpunkten, kleines Lächeln. Alle anderen Welten haben finstere, schräge Brauen.
- Diese Fehler nicht wiederholen: Schachbrettmuster, Würfel-Noppen als Fell, Spinnenbeine, Zielscheiben-Augen, dünne Bretter von der Kante, Kissen, die wie Hörner abstehen.
- Pro Tier: still → prüfen → korrigieren → `all` → Commit und Push. Nur Geändertes testen. Jedes Mal die Draufsicht prüfen.
- Die Überdeckung darf pro Ansicht höchstens 2 Punkte unter dem heutigen Wert (README) liegen.

---

## Phase 0 – Prüfwerkzeuge (zuerst, sonst sieht man die Details nicht)

0.1 **Detail-Kacheln wie im Blatt.** `pet_check.py` erweitern: Neben Hero, Gesicht, Seite und Draufsicht rendert jedes Tier zusätzlich
    **DETAIL A** und **DETAIL B** aus derselben Kamerarichtung wie die Kästen im Blatt.
    - Neuer Parameter `shots=` in `pk.main`: 2 Einträge `(ziel_xyz_px, azimut, elevation, abstand, linse)`.
    - `check.png` bekommt 2 Zeilen à 4 Kacheln: Konzeptkasten direkt über der passenden Modellkachel.
    - Beispiele: Hase A = Kopf von vorne-oben, Hase B = Schwanz von hinten; Igel A = Rücken genau von oben; Dachs B = Vorderpfoten von vorne.
0.2 **Farbmessung.** Neues Skript `_Skripte/pet_farben.py <Tier>`:
    - Es misst in den Kästen 3/4 und FACE 3–5 Hauptfarben (k-means), auch im Hero-Render des Modells.
    - Für die Regionen Fell, Bauch, Akzent und Kristall gibt es ΔE aus. **Ziel ΔE < 10.**
    - Damit werden „zu grau / zu dunkel“ zu Zahlen statt Bauchgefühl.
0.3 **Draufsicht richtig beleuchten.** In `ortho_views` für die Top-Kamera ein Licht von oben zuschalten.
    Heute sieht jeder Kopf von oben wie eine hohle Schüssel aus (Hase, Fuchs, Waschbär), weil das Licht von vorne kommt.
0.4 **Gesichtskachel im Maßstab des FACE-Kastens.** Der Kopf soll in beiden gleich groß sein, damit Augengröße und Abstände direkt vergleichbar sind.
0.5 **Zählliste pro Tier** als Kommentar `PARTS` im Bauskript: Blüten, Pilze, Punkte, Kristalle, Zehen, Zähne und Federn mit Anzahl aus dem Blatt.
    Wird vor jedem `all` abgehakt.

---

## Phase 1 – Baukasten `_petkit.py` (gilt für alle Tiere)

### 1.1 Farben und Material (größter sichtbarer Unterschied)
- **Weiß wird grau gerendert** (Lamm, Eule, Polarfuchs, Pinguinbauch, Bäuche der Kristalltiere).
  - Weiß-/Creme-Schlüssel mit roughness 0.85 und ohne Glanzpunkt rendern.
  - Weiß-Töne auf #FFFFFF/#F6F2EE setzen und `light` je Tier so wählen, dass der Bauch im Hero mindestens RGB 235 hat.
- **Die Kristallwelt ist zu dunkel.** Grund im Konzept ist Lila #7C68C8 / hell #9A88DA. Im Modell ist es Navy #4A3C88 (Maus, Fledermaus, Echse).
- **Kristalle überstrahlen.** cy_l mit Glow 1.8 wird fast weiß, die Facetten verschwinden (Maus-Rücken, Echsen-Krone).
  - Glow nur auf den mittleren Ton (≤ 1.2).
  - Die helle Facette bekommt kein Glow, die dunkle Facette bleibt matt.
- **Paletten neu messen** mit `pet_farben.py`. Bekannte Abweichungen:
  - Moosmaus zu grau (Konzept warm #9C7050).
  - Pilzkröte zu braun (Konzept #F08A2A).
  - Wüstenschildkröten-Panzer zu weinrot (Konzept lila-braun #7E4A5C).
  - Chamäleon zu dunkelgrün (Konzept #8ED040 + Streifen #1E7A6A).

### 1.2 Oberfläche: weg vom „gekachelten Ei“
- Die **hellen Fugenlinien** (`finish_edges` mit `edge` fast weiß) lassen jeden Körper wie ein Fliesenei aussehen. Im Konzept gibt es keine hellen Fugen.
  - `edge` je Tier = heller Ton der Hauptfarbe (nicht #FFF…).
  - Linienbreite 0.006 → 0.004.
- **Plattenrelief** (alter Punkt A1, nie umgesetzt): In `ybody`/`zbody` bekommt jede Platte einen zufälligen Versatz nach außen (0,5–2,5 px) und eine Kippung (±4°).
  - Dazu 4 Farbtöne pro Fellgruppe (dunkel/mittel/hell/sehr hell), zufällig verteilt, ohne Muster.
- **Stufige Umrisse** für flache Teile (Ohren, Wangenbüschel, Latz) über einen neuen Helfer `stufen_platte(umriss, reihen, farben, dicke)`.
  - Die Platte besteht aus Reihen kurzer Blöcke, deren Enden treppenartig versetzt sind (wie die Pixelkanten im Konzept).
  - Das ist kein Voxel: Es sind 4–8 Reihen pro Fläche, jede Reihe ein eigener Block mit Fase.

### 1.3 Neue/verbesserte Bausteine
| Helfer | Was er können muss | Für |
|---|---|---|
| `ohr()` | Dicke ≥ 8 px. Rand in Fellfarbe. Innenfläche aus 3 Stufenreihen mit Verlauf (helle Mitte, dunklerer Rand). Optional dunkle Spitze, Fellbüschel am Innenrand, Kristallspitze und Glow innen | Hase, Lamm, Moosmaus, Fennek, Löwenzahnfuchs, Polarfuchs, Kristallmaus, Fledermaus |
| `blume()` | 5 dicke Blütenblätter (Dicke 4–5 px, 2 Töne), erhabene gelbe Mitte, 2 Blätter darunter. Größen S/M/L | Hase, Lamm, Igel, Löwenzahnfuchs |
| `moos2()` | Unregelmäßige Polster aus Blockhaufen in 3 Grüntönen mit Höhenrauschen. Hängt über Kanten und tropft an den Seiten in Streifen herab. Optional Sprossen (2 Blätter) | Moosmaus, Dachs, Moosschildkröte, Otter, Kröte |
| `pilz()` (toadstool) | Hut als flache Kuppel (h/r ≈ 0,55) aus Segmenten. Punkte als erhabene weiße Würfel in 2 Größen. Cremefarbener Lamellenring unter dem Hut, sichtbarer Stiel | Moosmaus, Kröte, Waschbär, Dachs |
| `pfote()` | Breite Pfote plus n einzelne Zehenblöcke in hellerer Farbe. Krallenlänge einstellbar (Dachs lang, Hase kurz) | alle Vierbeiner |
| `auge()` | Neuer Stil „gelb“ (Kröte, Frosch, Ente, Eule, Wüste): gelbe Iris, schwarze eckige Pupille, 1 weißer Glanzpunkt, **dünner** dunkler Rand. Heute ist der Rand dick und wirkt wie eine Brille | alle |
| `braue()` | Farbe = dunkler Fellton (Eule und Polarfuchs: weiß/hellgrau). Keilform statt Balken, Winkel 20–30° | alle außer Wiese |
| `federn()` | Federreihen mit wählbarem Farbverlauf zur Spitze (weiß → grau → eisblau) und Eisspitzen. Flossen/Flügel aus 3 Reihen | Pinguin, Eule, Ente |
| `kristall()` | Längliches Sechseck-Prisma mit Spitze, 3 Töne, Glow nur mittig. Cluster-Funktion mit Anzahl und Farbliste | Kristallwelt, Schnee |

### 1.4 Abnahme Baukasten
Den Wiesenhasen (Ohren, Blumen, Pfoten, Fugen) und die Moosschildkröte (moos2, Farben) neu rendern.
Erst wenn beide in den Detailkacheln besser aussehen, mit den anderen Tieren weitermachen.

---

## Phase 2 – Pro Tier (Reihenfolge: größter Abstand zuerst)

Format pro Tier: **Befund** (was im Vergleich auffällt) → **Maßnahmen** (nummeriert) → **Abnahme**.

### Wiese

**Wiesenhase**
- Befund:
  - Ohren glatt mit flachem Rosa, im Konzept stufig mit Verlauf.
  - Weiche Brauen sind noch sichtbar.
  - Cremefarbene Gesichtshälfte zu klein.
  - Weiße Stirnblume zu klein.
  - Zehen kaum sichtbar.
  - Von oben wirkt der Kopf hohl (Licht, siehe 0.3).
- Maßnahmen:
  1. Ohren mit `ohr()` bauen: Dicke 10 px, Rand braun, Innenseite in 3 rosa Stufen #FFB6C8 / #FF9EB9 / #EE86A6, oberes Drittel etwas nach außen.
  2. Brauen ganz entfernen.
  3. Untere Gesichtshälfte creme bis zur Augenunterkante, Wangen breit (FACE-Kasten).
  4. Weiße Blume L (r 20) mittig an der Stirn zwischen den Ohren. Je eine rosa Blume M an beiden Ohransätzen (DETAIL A zeigt beide Seiten).
  5. Hinterfüße lang mit 3–4 hellen Zehenblöcken vorne, Vorderpfoten mit 3 Zehen (DETAIL B).
  6. Puschelschwanz rein weiß und matt, mehr Stufen.
- Abnahme: DETAIL A (Kopf von vorne-oben) und DETAIL B (Schwanz + Füße von hinten) gegen die Kästen prüfen. Blumen zählen: 1 weiß oben, 2 rosa am Ohr, Halskranz.

**Blütenlamm**
- Befund:
  - Wolle aus großen, glasig-grauen Kacheln.
  - Ohren stehen als waagerechte Bretter weit ab (von oben sehr breit).
  - Blüten im Kranz klein und flach.
- Maßnahmen:
  1. Wolle aus kleineren Blöcken (~8 px statt ~16), matt #FFF8F2 / #F4E6E0 mit zartem Rosa-Schatten, Relief 2–4 px.
  2. Ohren auf ~70 % kürzen, um 35° nach unten-außen hängen lassen, dicker, rosa Innenseite stufig.
  3. Gesicht creme-rosa #FBE3DA mit rosa Nase, kleinem Lächeln und rosa Wangen. Keine Brauen.
  4. Kranz oben auf der Wolle: 3 große rosa Blüten mit gelber Mitte, 2–3 kleine weiße, dichte Blätter (DETAIL A).
  5. 2–3 rosa Blüten auf Rücken und Hinterteil.
  6. Halsband: Blätter + je 1 rosa Blüte links und rechts der Goldglocke (DETAIL B).
- Abnahme: Ohren von oben nicht breiter als der Kranz, Wolle von nahem weiß (RGB ≥ 235).

**Blumenigel**
- Befund:
  - Gesicht grau und flach wie eine Maske, ohne spitze Schnauze.
  - Augen zu groß.
  - Blüten nur als Ring oben.
- Maßnahmen:
  1. Gesicht warm creme #F3D9B5 mit einer Schnauze, die nach vorne spitz zuläuft, dunkle Nase an der Spitze (DETAIL B Seitenansicht).
  2. Augen auf ~70 %.
  3. ~12 Blüten (rosa + lila, gelbe Mitte) mit grünen Blattbüscheln über den ganzen Rücken verteilt (DETAIL A von oben).
  4. Stacheln in 3 Brauntönen mit helleren Spitzen, unterschiedlich lang.
  5. Vorderfüße creme mit 3 Zehen.
- Abnahme: Draufsicht gegen DETAIL A, Blüten zählen.

**Löwenzahnfuchs**
- Befund:
  - Dicke dunkle Brauen (falsch für die Wiese).
  - Kopf kastig.
  - Edelstein am Halsband zu groß.
  - Schwanzranken dünn.
- Maßnahmen:
  1. Brauen weg. Augen dunkelbraun mit 2 Glanzpunkten.
  2. Weiße Wangenbüschel spitz und stufig, schmalere weiße Schnauze.
  3. Ohren mit dunklen Spitzen und stufigem rosa Inneren.
  4. Blätterkranz mit rosa und weißen Blüten auf dem Kopf, dicker.
  5. Edelstein auf ~55 %, hellblau #5AC8F0 mit Facetten, zwischen 2 rosa Blüten (DETAIL B).
  6. Weißer Latz als stufiges V.
  7. Schwanz buschig, weiße Spitze ~30 % der Länge, Ranke mit ~5 Blüten (rosa/weiß) spiralig drumherum (DETAIL A).
- Abnahme: Gesicht wirkt freundlich, Schwanzseite gegen DETAIL A.

### Pilzwald

**Pilzhutwaschbär** (größte Abweichung im Pilzwald)
- Befund:
  - Hut ~1,6× so breit wie der Kopf, ohne Lamellen.
  - Gesicht fast komplett dunkelgrau.
  - Amulett ist ein kleines Goldquadrat.
- Maßnahmen:
  1. Hut auf ~1,25× Kopfbreite, leicht schräg, cremefarbener Rand und Lamellen unten (DETAIL A), Punkte erhaben in 2 Größen.
  2. Gesicht hell creme-weiß, schwarze Augenmaske als Band über beide Augen bis zu den Ohren, weiße Schnauze, schwarze Nase.
  3. Orange-gelbe Augen mit finsteren Brauen.
  4. Amulett: orange Raute (~20 px) in Goldfassung auf dem Moosring (DETAIL B).
  5. Schwanz buschig und spitz zulaufend, Ringe rosa-beige #C8A898 / dunkelbraun mit Fellstufen statt Scheiben.
  6. Körper wärmer braun-grau.
- Abnahme: Gesicht von vorne gegen FACE (Maske klar erkennbar).

**Moosmaus**
- Befund:
  - Farbe grau-taupe.
  - Ohren klein mit stumpfem Rosa.
  - Schwanz nur braun/dunkel.
- Maßnahmen:
  1. Palette warm: #9C7050 / hell #B88A62, creme #F2E0C8 für Latz und Schnauze.
  2. Große runde Ohren mit `ohr()`: dicker brauner Rand, rosa Verlauf innen (DETAIL A).
  3. Kopfmoos mit `moos2()`, großer Fliegenpilz in der Mitte + 2 kleine. Moos-Schal über die Schultern.
  4. Schwanz in S-Kurve nach oben, Ringe orange/braun/dunkelbraun (3 Farben), Fliegenpilz an der Spitze (DETAIL B).
  5. Schiefes Grinsen, finstere braune Brauen, helle Zehen.
- Abnahme: Schwanzringe zählen, Ohr gegen DETAIL A.

**Pilzkröte**
- Befund:
  - Brauen als rote Kissen (wirken wie kleine Hüte).
  - Körper braun-orange.
  - Hut von oben glatte Scheibe, Punkte flach.
- Maßnahmen:
  1. Körper #F08A2A / hell #FFAA4A.
  2. Brauen als dunkel-orangebraune Keile.
  3. Gelbe Augen mit schwarzer Pupille, oben vorne auf dem Kopf.
  4. Hut-Kuppel aus Segmenten, ~14 erhabene weiße Punkte in 2 Größen (DETAIL A zählen).
  5. Moosrand mit Fransen, 8–10 kleine Pilze rundum.
  6. Breiter Mund, creme Kehle, Vorderfüße mit 4 hellen Zehen (DETAIL B).
- Abnahme: Punkte zählen, Draufsicht gegen DETAIL A.

**Moosdachs**
- Befund:
  - Weißer Streifen grau und undeutlich.
  - Moos ist ein Würfelteppich.
  - Pilze rund wie Bälle.
  - Krallen winzig.
- Maßnahmen:
  1. Streifen von der Nase über den Kopf rein weiß und breiter, weiße Wangen.
  2. Rückenmoos mit `moos2()` aus größeren Blattbüscheln.
  3. 4 große Fliegenpilze (DETAIL A) + 4–6 kleine mit `pilz()`.
  4. Vorderpfoten breit dunkelbraun mit 4 langen cremefarbenen Krallen (~½ Pfotenlänge, DETAIL B).
  5. Gelbe Augen größer, finstere Brauen.
- Abnahme: Pfoten von vorne gegen DETAIL B.

### Sumpf

**Moosschildkröte**
- Befund: Moos besteht aus gleichförmigen „Tastenkappen“ mit Innenquadrat (sieht aus wie eine Tastatur).
- Maßnahmen:
  1. Moospolster mit `moos2()`: unregelmäßig, 3 Grüntöne, hängen über die Plattenkanten. Graue Steinplatten bleiben dazwischen sichtbar.
  2. 8–10 zweiblättrige Sprossen hellgrün, größer.
  3. Breite cremefarbene Kieferplatte mit Zahnreihe, gelbe Augen, grau-olive schräge Brauen.
- Abnahme: Draufsicht gegen DETAIL A (kein Raster mehr).

**Schilfente**
- Befund:
  - Kopf ist eine glatte Kuppel.
  - Flügel ein Kissen.
  - Wenige Schilfblätter.
- Maßnahmen:
  1. Kantiger Kopf mit Stufen, dunklerer Kappenstreifen oben.
  2. Schnabel breit und flach, gelb-orange mit hellem Rand.
  3. Weißer Halsring deutlich, braune Brust, creme Seiten.
  4. Gefalteter Flügel aus Federreihen (oliv/braun), türkiser Spiegel, heller Rand (DETAIL B). Dunkle Schwanzfedern nach oben.
  5. 4 Rohrkolben + 4–6 Schilfblätter als Büschel auf dem Rücken (DETAIL A zählen).
- Abnahme: Seitenansicht gegen DETAIL B.

**Seerosenfrosch**
- Befund:
  - Seerosenblatt eine dünne Scheibe.
  - Körpergrün einförmig.
  - Buckel am Rücken (Seitenansicht).
- Maßnahmen:
  1. Blatt 6–8 px dick, stufig in 2 Grüntönen, breiter als der Kopf, mit Kerbe vorne und Adern (DETAIL A).
  2. Körper in 3 Grüntönen zufällig, Buckel weg.
  3. Gelbe Augen oben auf dem Kopf, dunkelgrüne finstere Brauen.
  4. Breiter Mund mit cremefarbenem Kinn.
  5. 4 lange hellgrüne Zehen mit dicken Spitzen und Schwimmhaut (DETAIL B).
- Abnahme: Füße gegen DETAIL B.

**Nebelotter**
- Befund: insgesamt nah dran. Moos liegt als Decke auf, Schnauze zu flach.
- Maßnahmen:
  1. Rückenmoos tropft an den Seiten in Streifen herab, mit Sprossen (DETAIL B).
  2. Helle Schnauze stärker vorstehend, Schnurrhaare länger und creme.
  3. Schwanz flach-breit, spitz, länger.
- Abnahme: FACE-Vergleich.

### Wüste

**Kamel** (größte Abweichung in der Wüste)
- Befund:
  - Sattel ist eine glatte gestreifte Kuppel.
  - Kopf von vorne breit wie ein Nilpferd.
- Maßnahmen:
  1. Sattel als gestufte Decke: braune Oberstufe, rote Decke mit cremefarbenem Bandmuster, dunkelbraune Kanten, rote Eckklappen, 5 Goldquasten (DETAIL A).
  2. Kopf vorne schmaler mit längerer Schnauze (Kasten mit Nüstern), Augen von vorne sichtbar, schwere Lider.
  3. Rotes Zaumzeug mit Goldschnalle an der Wange (DETAIL B). Die große Platte vor der Brust wird kleiner.
  4. Knie und Hufe dunkelbraun, Fell in 2 Tönen stufig.
- Abnahme: Sattel von der Seite gegen DETAIL A, Quasten zählen.

**Fennek**
- Befund:
  - Ohren in 3/4 dünn wie ein Stock.
  - Beinnarbe sitzt noch in einem hellen Kasten.
  - Cremefarbener „Bart“ unter dem Kinn.
- Maßnahmen:
  1. Ohren mit `ohr()`: Dicke ≥ 8 px, cremefarbene Fellbüschel stufig am Innenrand, dunkelbraune Spitze (DETAIL A).
  2. Beinnarbe als schräge rote Naht mit Querstichen direkt aufs Fell, kein Kasten (DETAIL B).
  3. Wangen-X: Der FACE-Kasten zeigt ein X auf **beiden** Wangen, DETAIL B nur links. Gegen `ansichten-wueste.webp` prüfen, die Mehrheit entscheidet.
  4. Brustfell flacher und stufig.
  5. Schwanz buschig orange mit weißer Spitze, nach oben geschwungen.
- Abnahme: Hero (3/4) zeigt beide Ohren als Flächen.

**Chamäleon**
- Befund:
  - Streifen undeutlich.
  - Gesicht flach wie beim Frosch.
  - Auge ist ein runder Ring statt Turm-Auge.
  - Rollschwanz flach.
- Maßnahmen:
  1. Grundfarbe #8ED040, ~8 deutliche dunkeltürkise Querbänder #1E7A6A über Körper und Schwanz.
  2. Turm-Auge (Kegel aus 3 Ringen), gelbe Iris mit schwarzer Pupille, finstere Lidfalte (DETAIL A).
  3. Helmkamm stufig aus Blöcken, nach hinten hochgezogen.
  4. Cremefarbene Lippe + Zahnreihe.
  5. Rollschwanz mit 2,5 Windungen aus gleichmäßig kleiner werdenden Blöcken, gestreift (DETAIL B, Windungen zählen).
- Abnahme: Kopf-Seite gegen DETAIL A.

**Wüstenschildkröte**
- Befund: Panzer zu weinrot, Mittelplatte flach.
- Maßnahmen:
  1. Platten lila-braun #7E4A5C mit orange-braunen Rändern.
  2. Mittelplatte oben als Stufenpyramide mit Spitze (DETAIL A).
  3. Weiße Krallen.
- Abnahme: Draufsicht gegen DETAIL A (8 Kegel + Mitte).

### Schnee

**Pinguin**
- Befund:
  - Kamm besteht aus einzelnen senkrechten Kristallen.
  - Bauch grau.
  - Weiße Quadrate auf dem Rücken (gibt es im Konzept nicht).
  - Flossen flach.
- Maßnahmen:
  1. Kamm aus 12–14 nach hinten gekämmten spitzen Navy-Federn mit Eisspitzen (Irokese, DETAIL A Seite + oben, zählen).
  2. Weiße Flecken um die Augen, Bauch rein weiß matt.
  3. Rücken-Eisquadrate entfernen.
  4. Flossen mit `federn()`: 3 Reihen, Eisspitzen unten, leicht abstehend (DETAIL B).
- Abnahme: Draufsicht ohne Quadrate, Kamm von der Seite gegen DETAIL A.

**Seehund**
- Befund:
  - Flecken schwach.
  - Weiße Schnauze klein.
  - Eisquadrate auf dem Rücken (Draufsicht).
- Maßnahmen:
  1. Viele dunkle Flecken als unregelmäßige Blockgruppen, grau-lila Grund, heller Bauch.
  2. Weiße Schnauze und Kinn größer, 4 Fangzähne + Zunge, weiße Schnurrhaare.
  3. Eis nur als Kamm, keine Quadrate.
  4. Flossen navy mit Eisspitzen und Fingerblöcken (DETAIL B von oben).
- Abnahme: FACE und DETAIL A (offenes Maul) vergleichen.

**Schneeeule**
- Befund:
  - Grau statt weiß.
  - Dunkle Navy-Brauen (im Konzept weiße Feder-V).
  - Ohrbüschel von oben wie lange Bretter.
- Maßnahmen:
  1. Weiß matt, hellblau-graue Sprenkel als einzelne Federn.
  2. Brauen als weiß-hellgraues Feder-V, weißer Stirnstreifen (DETAIL B).
  3. Ohrbüschel aus Navy- und Eiskristall-Federn, nach außen gefächert (Draufsicht prüfen).
  4. Flügelfedern mit Verlauf weiß → grau → eisblau (DETAIL A).
- Abnahme: FACE-Vergleich (Brauenfarbe), Draufsicht.

**Polarfuchs**
- Befund: Fell grau, dunkle Brauen.
- Maßnahmen:
  1. Fell weiß matt mit eisblauen Schatten in den Fellblättern.
  2. Helle Brauen, cyan leuchtende Augen.
  3. Wangenkrause spitz, Schnauze schmaler.
  4. 6–8 Rückenkristalle entlang der Wirbelsäule (DETAIL A).
  5. Schwanz mit Kristallen und hellblauer Spitze (DETAIL B).
- Abnahme: Farbmessung Fell (ΔE < 10).

### Kristall

**Kristallmaus**
- Befund:
  - Fell dunkles Navy, Bauch grau.
  - Ohr innen flaches Magenta.
  - Rückenkristalle fast weiß.
- Maßnahmen:
  1. Fell #8C7AD0, Bauch und Schnauze weiß.
  2. Ohren als stufig-runde Rahmen mit rosa Verlauf innen (hell in der Mitte) und Glow, cyan Kristallspitzen oben (DETAIL B).
  3. Kristalle nach 1.1, Anzahl cyan/lila laut DETAIL A zählen.
  4. Rosa Zehen.
- Abnahme: DETAIL A von oben, Kristalle zählen.

**Glühfledermaus**
- Befund:
  - Körper zu dunkel.
  - Ohr innen flach.
  - Flügel in 3/4 nicht so weit gespreizt wie im Konzept.
- Maßnahmen:
  1. Fell #6E58C0 mit Fellstufen.
  2. Ohren groß mit stufigem rosa Verlauf.
  3. Flügel weiter seitlich gespreizt, Membranverlauf diagonal violett → blau → cyan (DETAIL A), cyan Kristalle an Fingerspitzen und Daumen.
  4. 2 weiße Fangzähne, rosa leuchtende Augen, kleine Schnauze (DETAIL B).
  5. Rosa Kristall an den Füßen.
- Abnahme: Flügel von vorne gegen DETAIL A.

**Edelsteinschildkröte**
- Befund: nah dran, Panzer etwas dunkel, Kristalle zu hell.
- Maßnahmen:
  1. Panzer heller violett.
  2. Kristalle nach 1.1 (Facetten sichtbar).
  3. Anzahl und Anordnung laut DETAIL A prüfen.
- Abnahme: Draufsicht gegen DETAIL A.

**Kristallechse**
- Befund:
  - Kopf sitzt zu tief, Hals nicht sichtbar.
  - Krone überstrahlt.
  - Körper Navy.
- Maßnahmen:
  1. Kopf +15 px höher, weiße Kehle sichtbar.
  2. Krone als Reihe schräg nach hinten gestaffelter Kristalle bis zum Hals (DETAIL A Seitenansicht).
  3. Körper heller lila, weißer Bauch.
  4. Schwanzkristalle auf der Außenkante, Kristallfächer an der Spitze (DETAIL B).
- Abnahme: Kopf-Seite gegen DETAIL A.

---

## Phase 3 – Reihenfolge und Aufwand

1. Phase 0: Werkzeuge, ca. 1 Sitzung.
2. Phase 1: Baukasten + Abnahme an Hase und Moosschildkröte, ca. 1 Sitzung.
3. Phase 2, schlimmste zuerst:
   - Pilzhutwaschbär → Kamel → Moosschildkröte → Schilfente → Kristallwelt (Farben, alle 4) → Blütenlamm → Blumenigel → Löwenzahnfuchs
   - → Moosmaus → Pinguin → Seehund → Schneeeule → Polarfuchs → Chamäleon → Fennek → Pilzkröte → Moosdachs
   - → Seerosenfrosch → Wiesenhase → Wüstenschildkröte → Nebelotter.
4. Ca. 3–4 Runden pro Tier. Nach jeder Welt das Übersichtsbild neu bauen (`python _Skripte/pet_uebersicht.py`) und `README.md` aktualisieren.

## Abnahme pro Tier (Checkliste)
- [ ] DETAIL A und DETAIL B: Modellkachel neben dem Konzeptkasten ist klar wiedererkennbar (Form, Anzahl, Farbe)
- [ ] FACE: Augengröße, Brauenwinkel und -farbe, Nase, Mund und Zähne wie im Kasten; Ausdruck passt zur Welt
- [ ] Farben: ΔE < 10 für Fell, Bauch und Akzent (`pet_farben.py`)
- [ ] Zählliste `PARTS` vollständig
- [ ] Draufsicht: Ohren, Flügel und Schwanz stehen richtig, keine Fremdteile (Quadrate, Bretter)
- [ ] Überdeckung vorne/Seite/hinten höchstens 2 Punkte unter dem alten Wert
- [ ] Commit + Push, Übersicht und README nachgezogen

## Runde 4 – Überdeckung ≥ 80 (06.12.2026, erledigt)
Seite im Blattwinkel (`side_az=70`), `moves=`, `gaps=` (Kamel). Alle 24 überall ≥ 80 (Gluehfledermaus 82/80/81 nach Scan-Fix, Schilfente 84/81/80, Kristallechse 82/81/80; vorne/Seite/hinten).
Kristall-Runde Richtung 85: Edelsteinschildkroete 90/86/88, Kristallechse 83/81/82. Kristallmaus (Schwanz vorne seitlich, hinten mittig) und Gluehfledermaus (Ohren vorne hoch vs. Seite) bleiben wegen Blatt-Konflikten bei ~81–83. Tabelle: `Blender/README.md`.
