# Bubble Safari – Roblox-Spiel (Notizen für Claude)

Fang-und-Gehege-Spiel: Blasebalg treten → Seifenblase pusten → Blase treibt durchs Tal (8 Biome mit Glücks-Multiplikator) → Tier springt hinein → Gehege → Geld pro Sekunde. Extra: Mischkessel (3 gleiche Tiere → Gold → Diamant → Regenbogen). Enthüllung: erst Tier-Sicht (Ich-Perspektive des Tiers, Fischauge + Vignette, läuft auf die Blase zu), dann Bodenkamera an der Blase (Tier läuft vorbei hinein) – Vorbild Clip des Users vom 27.11.2026; die Blase dehnt sich für große Tiere.

**Stand:** Phase 1 fertig (27.11.), Phase 2 weitgehend fertig (28.11.2026): 21 Tiere (je Biom 7), GROSS/RIESIG, Silhouette + Strahlenkranz + Blase dehnt sich in Stößen, Gehege-Ausbau mit Animation (Server baut Gehege), Index mit Belohnung, x2-Blase, Einführung (Wegweiser), Option „Schnelle Enthüllung“. Offen: x2-Klick im Test nicht sicher bestätigt; Test-Spielstand enthält Test-Tiere (zurücksetzen?); Detail-Runde Biome 1–3. Studio-Testschalter: Attribute TestArt/TestGroesse am Spieler (nur Studio). Als Nächstes Phase 2 (Sammeln: alle Arten Biom 1–3, GROSS/RIESIG, Titel-Effekte, Gehege-Ausbau mit Animation, Index, x2-Blase, Onboarding). Bauplan: `bubblesafari-plan.md` (Zahlen, Tierliste, Phasen).

## Arbeitsweise
- **Vorher lesen:** `Notizen/Roblox-Wissen/Roblox-Wissen.md` (+ passende Notiz) und für das Aussehen `Notizen/Design-Bibliothek/Fang-und-Gehege.md`, `Kreaturen-Pets.md`, `Trainings-Objekte.md`.
- Eigenes, separates Projekt – **nicht** im Place von Himmelsinseln bauen. Neuen Place anlegen, Name/placeId hier eintragen.
- Gebaut über den Roblox-Studio-MCP: zuerst `list_roblox_studios` (ID wechselt bei jedem Neustart), `list_roblox_skills` + passende Skills laden, bauen per `execute_luau`, prüfen per `screen_capture`.
- Skripte als Dateien in `BubbleSafari/Scripts/` = Quelle der Wahrheit; Änderungen in Studio immer zurückschreiben.
- Daten-Tabellen (Biome, Tiere, Seifen, Blasebälge, Ausbau) nur einmal zentral in `ReplicatedStorage/Daten`; Werte aus dem Plan übernehmen und Änderungen im Plan nachtragen.
- Server entscheidet alles (Weite, Glück, Tier, Geld) beim Pusten; Flug + Enthüllung nur Client-Anzeige.

## Design-Regeln
- Kein Nachbau der Vorbilder: keine fremden Namen, Figuren, Titel-Texte oder Memes. Eigene Titel: Glück! → Riesenglück! → Blasenwahn! → Regenbogenglück!!
- Block-Stil, Kopf groß; Art = gemeinsamer Grundkörper + Farbe + Anbauteile; Größe per `ScaleTo`, Material als Variante.
- Name „Bubble Safari“: User will ihn behalten (28.12.2026). Zynga-Spiel gleichen Namens lief 2012–30.09.2015; US-Marke „Bubble Safari Ocean“ am 30.10.2020 gelöscht, kanadische aufgegeben. Status der US-Marke „Bubble Safari“ (angemeldet 08.05.2012) und EU/DE nicht gefunden → vor Veröffentlichung in TMview/TSDR nachsehen.

## Place
- Roblox-Cloud (Team Create): „biggfishh0's Ort: 11272026_1“, placeId 90918630565426, universeId 10779421839. Speichern per `save_place`.
- Spieleinstellungen: Studio-API-Zugriff ist an (DataStore im Test). **Offen:** Max. Spieler auf 4 stellen (Game Settings, nicht per Skript möglich).

## Skripte einspielen (schnell, ohne Code doppelt zu schicken)
- Dateien in `Scripts/` sind die Quelle: `ReplicatedStorage/Daten.lua`, `TierModelle.lua`, `ServerScriptService/Spieldaten.lua`, `Server.server.lua`, `StarterPlayerScripts/Client.client.lua`, `Bauen/Map.lua` (Welt einmalig bauen), `Bauen/Deploy.lua`.
- Lokalen Server im Ordner `Scripts/` starten (Hintergrund): `python -m http.server 8765 --bind 127.0.0.1`. Domain `127.0.0.1:8765` steht in der MCP-HTTP-Allowlist (vom User freigegeben).
- Einspielen: `execute_luau` (Edit) → `return loadstring(game:GetService("HttpService"):GetAsync("http://127.0.0.1:8765/Bauen/Deploy.lua?t="..os.clock()))()` – prüft Syntax und setzt alle Sources.
- **Achtung (22.12.2026):** `execute_luau` sperrt jetzt private Adressen ("Request to private/reserved IP addresses is not allowed"), der HTTP-Weg geht nicht mehr. Stattdessen: kleine Änderungen per `execute_luau` (Edit) in `Script.Source` ersetzen, neue Skripte per `multi_edit`; danach Länge + djb2-Prüfsumme von Datei und `Source` vergleichen (gegen den Git-Stand auch VOR dem Überschreiben). `loadstring` geht nur in Edit, nicht im Client.
- Welt neu bauen: gleich mit `Bauen/Map.lua` (löscht `Workspace/Map` und baut neu).

## Aufbau (Phase 1)
- Kessel + Schlucht (seit 28.11.2026), Boden überall Y=0, Klippen bis Y=45: Kessel X −150…150, Z −190…0 (seit 28.11. abends, vorher −200); Grundstücke X −108/−36/36/108 bei Z −150 (66×80); Spawn (0, −85); Laden (−70, −60), Brunnen (70, −60); **Wurfplatz** `Map/Wurfplatz/Platte` bei (0, −12), 26×18; Schlucht X −50…50 (100 breit), Z 0…2420 (Wiese 0–600, Pilzwald 600–1400, Sumpf 1400–2420); unsichtbare Sperre bei Z 2. Client-Konstante `SB = 50` muss zu `Map.lua` passen.
- Grundstück: `GehegeFlaeche`, `TrainKreis`, `BlasebalgAnker` (Server baut `Blasebalg`), `AufwertenSchild` (ProximityPrompt), `SchildAnker` (Name + $/s), `GehegeTiere` (Server legt Modelle an, Client lässt sie herumlaufen).
- Server entscheidet beim Pusten sofort Weite/Biom/Glück/Tier und speichert; Client spielt Flug → Tier-Sicht → Bodenkamera → Ergebnis ab und versteckt das neue Tier bis dahin im Rucksack (`versteckAb`).
- Speichern: eigener UpdateAsync + Session-Lock (`Spieldaten.lua`), Store `BubbleSafari_v1`. `SeifenBesitz` mit String-Schlüsseln (DataStore mag keine Lücken in Arrays).
- Holz-Blasebalg ist gratis (Plan sagte 50 $), damit neue Spieler sofort trainieren können.

## Test-Fallen (MCP)
- `screen_capture` ist verkleinert: Viewport war 2092×1153, Bild 1920×1058 → Klick-Koordinaten über `AbsolutePosition` des Knopfs ermitteln, nicht aus dem Bild ablesen.
- `require` in `execute_luau` lädt eine eigene Modul-Kopie → Spielerdaten des laufenden Servers sind darüber nicht erreichbar.
- ProximityPrompts sind auf `screen_capture`-Bildern nicht zu sehen; Auslösen per `user_keyboard_input` E klappt.

## Phase 2b (28.11.2026): Karte im Stil der Vorbild-Karte
- Vorlage: `Notizen/Design-Bibliothek/Welt-Map.md` → „Ziehe einen Dino – Stil der ganzen Karte“ (45 Standbilder ausgewertet).
- Kessel: Grün-Schachbrett 10er-Kacheln, oranger Kachelweg (Hauptweg x −6…6, z −104…−32; Querweg z −110…−100), Holz-**Wurfdeck** `Map/Wurfplatz/Platte` (28×24, Oberkante y 2,6, Treppe Richtung Kessel), Blasen-Start (0, 9, 0).
- Ladenstraße: `Hub/Seifenladen`, `Hub/VerkaufStand` (öffnet Tiere), `Hub/IndexStand` (öffnet Index) – je `Theke` mit ProximityPrompt; `Hub/Bestenliste/Tafel` (Server schreibt Top 5 nach $/s alle 5 s); Laternen; Wahrzeichen Blasenstab + Seifenflasche.
- Grundstück: **Gehege-Maße in `Daten.lua`** (`D.GEHEGE`, `gehegeRahmen`, `zaunStuecke`): 48 breit, mittig am Torbogen (cx+8), Zaun vorne bei z −116 mit 10 Studs Tor, Tiefe 40 + 2 je Platz über 6, wächst nach **hinten** (max. 68 → z −184). `Map.lua` baut die Startgröße (im Editor sichtbar), Server übernimmt und baut je Ausbaustufe neu. **Trainingsplatz (TrainKreis, Blasebalg, AufwertenSchild) ist vom Grundstück entfernt** und soll später zum Tier-Index; bis dahin ist Training/Blasebalg-Aufwerten aus (Server prüft mit FindFirstChild). SchildAnker über dem Gehege (cx+8, 20, −128). `Boden` ist unsichtbar (nur Bezugspunkt), `NamensSchild` (SurfaceGui vom Server), `SchildAnker` (große Zahlen „x / y“ + $/s), Trainingsplatz `Steinmatte` + Holz-`TrainKreis` mit Zackenring, `AufwertenSchild` = gelbe Scheibe; Gehege + Holzzaun baut der Server.
- Schlucht: Holzbogen mit Biom-Namen, Baumstämme/Steine (`Kleinkram`). Flug: Zonenleiste links (`zonenLeiste()` im Client).
- **Voxel-Umbau (28.11., Vorlage `Bauen/Probe.lua` bei X=1000 + TVA-Video):** Kessel und Schlucht haben 3 Terrassen nach außen (`terrasse()` in `Map.lua`, T=16 tief, Höhen 27/54/81, `RAND`=81, `AUSSEN`=48), Noppen (`SurfaceType.Studs` auf Plastic) auf Böden/Gras, Voxel-Bäume/Pilze/Sonnenblumen auf jeder Stufe, Biom-Stil je Schluchtabschnitt, schwebende Inseln. Rand-Deko/Wahrzeichen stehen hinter `SB+AUSSEN`. ~25k Teile.
- **Blender-Bäume (28.11.):** `ServerStorage.BS_Deko` enthält `Baum_Rund/Hoch/Breit` (je 1 MeshPart, gemeinsame Paletten-Textur rbxassetid://130284013770676). Asset-IDs: Rund 107147244933987, Hoch 135624193662944, Breit 70444401427459 (Model, User-Account). Quelle `Blender/_Skripte/voxelbaum.py` (1 Einheit = 1 Stud, FBX kommt in richtiger Größe an, Gegenrichtung um Y gedreht – egal). Seit 2. Runde sind `Baum_Rund/Hoch/Breit` die **groben** Versionen (0,75-Stud-Würfel, Skript-Arg `grob`; Assets Rund 134762113186765, Hoch 134799405965019, Breit 132245711579512), die feinen liegen als `Baum_*_Fein` daneben. `voxelBaum()` in `Map.lua` klont sie für Wiesen-Grün (Skala s×1,5); Pilzwald/Sumpf nutzen noch die Würfel-Bäume. Upload-Ordner `Blender/BubbleSafari/VoxelBaum` (am 02.12.2026 verschoben, vorher `Blender/VoxelBaum`): vor dem nächsten Upload in Studio neu freigeben lassen.
- **Blender-Deko (28.11.):** `BS_Deko/Pilz_Rot, Pilz_Braun, Sonnenblume, Blumenbusch, Stein` (Skript `Blender/_Skripte/voxeldeko.py`, Dateien in `Blender/BubbleSafari/VoxelBaum/deko_*.fbx`, gemeinsame Palette rbxassetid://108445284575568). Assets: Pilz_Rot 118073589457493, Pilz_Braun 129411427555851, Sonnenblume 138358454330978, Blumenbusch 136463269444986, Stein 136462818890325. `meshDeko(name, f, pos, skala)` in `Map.lua`; `zufallsDeko` mischt Baum 45 %, Pilz 18 %, Sonnenblume 10 %, Blumenbusch 14 %, Stein 8 %. Pilzwald/Sumpf (eigene Farben) nutzen noch Würfel-Deko.
- **Kirschbäume (28.11.):** `BS_Deko/Baum_Kirsch_Rund/Breit` (Palette `kirsch`, Assets 76899891100200 / 80219117665254) ersetzen die alten Kugel-Bäume oben auf der Wiesen-Hochebene.
- **Wand-Vorschlag Pixel-Erdtextur (28.11., noch nicht in Map.lua):** `Texturen/erde_textur.py` erzeugt 32×64-px-Kachel (0,5 Stud/Pixel, Schichten, Krümel, Steine, Moos), hochgeladen als Image 77935238978672 (fein, zu detailliert) und 77320928160572 (ruhig: 16×32 px, 1 Stud/Pixel, Arg `ruhig` – liegt aktuell auf dem Probestück). Testweise per Hand auf Schlucht z 60–300 gelegt (Texture je Seitenfläche der `Terrasse`-Blöcke, StudsPerTile 16×32, `Fleck`-Teile dort entfernt). Ein Map-Neubau setzt das zurück, bis es in `terrasse()` übernommen ist.
- **Paletten 256 px (28.11.):** Mesh-Texturen sind jetzt hochskalierte Paletten (8×8 → 256 px, Nearest): Wiese 88136312294269, Kirsch 134187916615445, Deko 120375313955826 (in `BS_Deko` + Map gesetzt). 8×8-Bilder wurden bei niedriger Grafikqualität vermischt.
- **Wand-Varianten (28.11.):** `Texturen/erde_varianten.py` → A ruhiger, B Schichten, C Kiesel, D Flecken (16×32 px). **B ist eingebaut** (Image 116301489467986, `WAND_TEXTUR`/`erdTextur()` in `Map.lua`): Erdblöcke einer Stufe laufen am Stück (≤1600 Studs, Vielfaches von 16 = Kachelbreite), keine Höhen-Wackler, keine `Fleck`-Teile mehr → Bänder ohne Versatz und ohne schwarze Fugen. Karte ~15,4k Teile.
- **Kleinkram (28.11.):** `BS_Deko/Blumen` (Büschel, Asset 82252600160882), `Baumstamm` (81154390421956), `Insel` (107453248516345). Deko-Palette erweitert (nur angehängt) → alle Deko-Meshes nutzen jetzt Palette 116796709818146. `blume()`, `blumenFeld()`, Schlucht-Baumstämme und Kessel-Inseln nutzen die Meshes. Karte ~13,9k Teile.
- **Boden (28.11., eingebaut):** `bodenFlaeche()` in `Map.lua` – EIN Teil je Fläche (Kessel 300×200, je Biom 100×Länge), Schachbrett (10er-Felder) + Pixelgras + gemalte Noppen in der Textur (`Texturen/boden_textur.py <png> schach`, 80×80 px = 20×20 Studs, Image 110670065747246), Farbe über `Texture.Color3` (= Kachelfarbe × 255/236). Karte ~12,7k Teile.
- **Seifenladen (28.11., Voxel):** Konzept `Konzepte/shop-seifenladen.webp`, Bau `Blender/_Skripte/voxelladen_seife.py` (0,5-Stud-Voxel, 5 Meshes in EINER FBX: Laden_Haus/Schild/Flasche/Pumpe/Seife, Asset 74269849968295, Palette 131603957355083). Vorlage `BS_Deko.Seifenladen` (am Ursprung, Front −Z, Boden y=0; Blender-X kommt gespiegelt an). `seifenladenVoxel()` in `Map.lua`: unsichtbare `Theke` (Prompt) + `Kollision`, SurfaceGui-Schrift „SEIFEN“, Laternenlichter, Partikel (Blasen-Textur 93711487994021 an Attachment `Duese`, Rauch an `Kamin`), Neon-Bodenring, Skala 1,3, Platz (−32, 0, −50). Animation: `StarterPlayerScripts/LadenAnimation.client.lua` (Seife dreht/wippt, Pumpe drückt alle 3,2 s + `Blasen:Emit`), in `Deploy.lua` eingetragen.
- **Index + Verkaufen (28.11., Voxel):** Bau `Blender/_Skripte/voxelladen_index.py` / `voxelladen_verkauf.py` (gemeinsame Helfer `voxelladen_basis.py`). Assets: IndexLaden 91242743074348 (Palette 118897002403969), VerkaufLaden 102852521415862 (Palette 120490531163059), Münz-Partikel 113748923402409. Vorlagen `BS_Deko.IndexLaden` / `VerkaufLaden`; `ladenVoxel(vorlage, modellName, pos, blick, cfg)` in `Map.lua` (Theke, Kollision, Schildtext, Lichter, Ring, `extra`). Index: Teleskop schwenkt um `TeleskopAchse`, `Karussell` mit 5 ForceField-Blasen + TierModelle-Tieren kreist. Verkaufen: Balken kippt um `BalkenAchse`, Schalen + `WaagenBlase` folgen, Glocke um `GlockenAchse`, `MuenzQuelle` emittiert alle 2,6 s. Plätze: Seifen (−32,−40), Index (32,−40), Verkaufen (−34,−78). Modellnamen bleiben `IndexStand`/`VerkaufStand` (Server sucht danach).
- **Hauptweg + Wurfdeck (28.11., Voxel):** Konzept `Konzepte/weg-hauptweg-wurfdeck.webp`. Blender `voxel_wurfdeck.py` → Asset 85351710836240 (Palette 104257124742477) mit `Deck_Haupt`, `Deck_Ring`, `Laterne`, `Blumenfass` → Vorlagen `BS_Deko.Wurfdeck` (Ursprung = Plattform-Mitte am Boden, Treppe −Z), `BS_Deko.Laterne`, `BS_Deko.Blumenfass`. In `Map.lua`: alte Deck-Teile (Platte, Stufen, Geländer) bleiben als **unsichtbare** Kollision/Logik (`Wurfplatz.Platte` prüft der Server!), Voxel-Deck darüber, Decal-Wurfkreis (75076206160843) pulsiert im Client, Blasen-Partikel. Hauptweg = 1 Teil mit Pflaster-Textur 115521599298726 + Bordsteine (95956708570439), Texturen aus `Texturen/weg_texturen.py`. Laternen/Blumenfässer am Weg als Meshes. Zwei Wasserfälle am Schlucht-Eingang (x ±49.7, z 22, Textur 132648263590060 rutscht im Client) + Becken mit Gischt. **Seit 23.12. ohne vorderen Zaun, Ring und Kreis: siehe „Auf die Linie“.**
- **Blasenstab + Bestenliste (28.11., Voxel):** Blender `voxel_spawndeko.py` → Asset 78464934569221 (Palette 138428844542170) → `BS_Deko.Blasenstab` (MeshPart, Ursprung Boden), `BS_Deko.Bestenliste` (Model mit `Tafelhaus`), `BS_Deko.Krone`. Map: `blasenstabVoxel()` (Glas-Seifenfilm + `RingMitte`, Skala 1,2, Platz (72,0,−58)), `bestenlisteVoxel()` (unsichtbare `Tafel` für die Server-SurfaceGui, Krone mit Glitzer; **PrimaryPart erst nach PivotTo setzen**, sonst rutscht das Modell in den Boden). Client (`LadenAnimation`): Film schimmert, alle 3,5 s wächst eine Blase im Ring und steigt auf; Krone dreht/schwebt. Alte Seifenflasche ersetzt durch Wäldchen (`Hub/Waeldchen`).
- **Weg zu den Gehegen (28.11., Voxel):** Konzept `Konzepte/weg-gehege.webp`. Blender `voxel_gehegeweg.py` → Asset 110573664111207 (Palette 111162160810527): `BS_Deko.Torbogen`, `Wegweiser`, `Bank`, `Trog`. Querweg = 1 Teil mit grauem Pflaster (108485552868338, `weg_texturen.py`), Bordstein zur Spawn-Seite; Hauptweg endet jetzt bei z −100 (keine Überlappung). Je Grundstück: Torbogen bei (cx+8, −111) Skala 1,4, unsichtbare `TorPfosten`, **`NamensSchild` = unsichtbares Teil vor dem Torschild** (Server schreibt den Namen), runder Pflasterplatz (Zylinder, Textur auf `Right`). `Wege/QuerwegDeko`: Laternen, Bänke, Tröge, Blumen, Wegweiser an der Kreuzung (0,−113.5).
- **Flacker-Falle:** Teile mit gleicher Außenfläche dürfen sich nicht überlappen (Z-Fighting). Flecken haben eigene Höhenzeilen, Tropfen eigene 4-Stud-Plätze, Gras-Überhang wird an Ecken gekürzt (`trimA/trimB`). Prüfskript: Boxen von Fleck/Tropfen/TerrasseGras paarweise auf Überlappung + gleiche Fläche testen.
- Offen aus 2b: Tier-Details (Bewegung, Aura).
## Spawn-Umbau (28.11.2026 abends, fertig) – Vorlage `Konzepte/spawn-gesamt.webp`
- **Boden:** Kessel-Wiese `wiese_spawn.png` (121003572586762, 24 Studs/Kachel, keine Tönung; `Texturen/boden_spawn.py`). `bodenFlaeche(..., wiese=true)` nur im Kessel, Schlucht behält das alte Schachbrett.
- **Wege:** überall gedämpftes Beige-Pflaster 82459603743534, Bordsteine grau 100189355436037. Höhen: Wege oben 0.3, Plätze oben 0.4 (nie gleich hoch überlappen → kein Flimmern). Hauptweg z −98…−28, **Querplatz** z −114…−98 (statt Querweg + runder Plätze), Querweg-Deko eine Reihe weiter (z −95). Runde Plätze um die Läden statt Neon-Ringe (`PLAETZE`), `SEITENWEGE` vom Hauptweg (Bordstein-/Laternen-Lücken). Licht: Brightness 2.6, Bloom 0.3/20/1.4.
- **Wiese:** Ordner `Gelaende/Wiese`: Streu-Deko (Gras_A/B, Klee, Kiesel, Blumen), Ränder um die Plätze, Pilzkreise (Erdflecken entfernt – flackerten), Hecken am Trainingsplatz; Sperrflächen `SPERR` + `frei()`. Teich vorne links (−100, −18) mit Bach + kleinem Wandfall (heißt `Wasserfall`, Client scrollt ihn mit), Zäune/Bänke/Blumen an der Vorderkante (z −3.5).
- **Voxel-Teile** `voxel_spawnboden.py` → Asset 122167219735213 (v2), Palette 74897589904037: `Gras_A/B, Hecke, Kiesel, Klee, Zaun, Seerose, Schilf, GehegePfosten(Ranke), GehegeLatte, AusbauSchild` in `BS_Deko`.
- **Trainingsplatz:** seit 22.12.2026 neue Trainingsgeräte, siehe Abschnitt „Trainingsgerät“ unten. (Alt, nur noch Geschichte: **Trainingsplatz** `Hub/Training` (x 54…120, z −64…−42, hinter dem breiten Weg z −42…−32 vom Hauptweg bis x 124; Pedale zum Weg, Düsen nach hinten; Tier-Index jetzt bei (32, −57) mit Blick zum Weg, Blasenstab bei (100, −80)): 4 `Maschine1..4` aus `BS_Deko.Trainingsmaschine` (Model: Basis/Balg/Pedal/Hebel/Zeiger, `voxel_training.py` → 97435531870901, Skala 1.2). Paletten Holz 120327782827149 / Kupfer 116934924195930 / Lila 117593000788871. Je Maschine `TrainKreis` (Decal am Pedal), `Seifenfilm`, unsichtbare `Kollision`. Server: `maschineUnter/maschineSetzen` → Attribute `Nutzer` (UserId/0) + `Stufe`; ein `AufwertenSchild` (x 50.5, z −44) mit Prompt, Preis zeigt der Client. Client: `LadenAnimation` pumpt (Pedal/Hebel/Balg), Zeiger = XP des Nutzers, Farbe je Stufe, Blasen aus dem Ring, Riesenblase bei Stufe auf. Tutorial-Schritt 1 zeigt zur nächsten freien Maschine. Achsen Blender→Roblox: x = −bx − 0.5 (rel. Basis), y = bz, z = by.)
- **Gehege-Zaun:** `D.zaunBauen` (Daten.lua) baut aus GehegePfosten/Ranke/GehegeLatte (Map + Server gleich), Gehegefläche mit Wiesen-Textur. `AusbauSchild` = Voxel-Schild mit Pfeil links vorm Tor (Server).

## Schlucht-Boden der Biome (28.11.2026, Vorlage `Konzepte/biome-boden.webp`)
- Bodentexturen: Wiese = `wiese_spawn` (24 Studs), Pilzwald `moos_pilzwald` 135632801020302, Sumpf `schlamm_sumpf` 119671364545496 (je 40 Studs/Kachel; `Texturen/biom_boden.py`). `bodenFlaeche(..., textur)`: true = Kessel-Wiese, String = eigene ID.
- `Tal/<Biom>/BodenDeko` (Abschnitt „Boden der Schlucht-Biome“ in Map.lua): Mitte |x| < 16 bleibt frei, Details an den Seiten + Wandfuß; Belegt-Liste (`frei/belege`) verhindert Überlappung; Wasser oben 0.2, nie überlappend. Wiese: Bach links aus 4-Stud-Reihen + Trittsteine + Brücke, Blumengruppen, Büsche/Bäume am Wandfuß. Pilzwald: große Pilze am Wandfuß, Leuchtpilze (max. 40 PointLights), Farne, Moosstämme, Pfützen, Glühwürmchen-Partikel. Sumpf: Tümpel (Kreise) mit Schilf/Seerosen/Fröschen, Stege, tote Bäume, Bodennebel-Partikel. Alte Teil-Deko am Boden (Kleinkram, Teil-Pilze, rechteckige Tümpel) entfernt; Ränder/Landmarken unverändert.
- Voxel-Teile `voxel_biomboden.py` → 78039567126407, Palette 120260579178672: Pilz_Lila, Pilz_Leucht, Farn, Moosstamm, Moosstein, Trittstein, Bruecke, Steg, Toter_Baum, Frosch.
- **Ränder Pilzwald/Sumpf (Voxel):** Terrassen (`stile.Pilzwald/Sumpf.deko`) und Hochebene-Rand nutzen nur noch Meshes. `paletteBaum(f, pos, s, textur)` = Wiesen-Baum-Meshes mit umgefärbter Palette: Pilzwald 92317318388731 (Blaugrün), Sumpf 72366011102480 (Oliv). Pilzwald: Bäume, große Pilze, Leuchtpilze, Farne; Sumpf: Bäume, tote Bäume, Schilf, Moossteine. Sumpf-Landmarke = Voxel-`Sumpfriese` (`voxel_landmarke.py` → 97331701379200, Palette 70487017751675; Model aus Stamm + Krone, x3 skaliert, ~76 Studs). Pilzwald-Landmarke = Voxel-`Riesenpilz` (gleiche FBX v2 91251164780272, Palette 122218611179320; Stiel + Kappe, x3, ~69 Studs, lila PointLight unter der Kappe). **Biom-Bögen (Voxel)** nach `Konzepte/biom-boegen.webp`: `voxel_biombogen.py` → 85851951930090, Palette 120230663653997; je Biom `Pfeiler_/Balken_/Schild_<Biom>` in BS_Deko, Skala 2.4. Pfeiler auf der ersten Terrasse (x ±58, y 27), Balken aus 3 Stücken (x −53…53, Unterkante y 84), Schild nur vorne mit Namen (`BiomName`, SurfaceGui). Wiese bekommt jetzt auch einen Bogen bei z 45.

## Pusten neu (28.11.2026)
- **Auf die Linie (23.12., ersetzt den goldenen Kreis):** Vorne am Wurfdeck liegt statt des Zauns die goldene `Wurfplatz/PustLinie` (22 × 0,05 × 4,5; Bild `Texturen/pustlinie.py`, Asset 113720754856340). Wer sie betritt, gleitet in 0,3 s auf ihre Mitte (z), behält aber sein x (höchstens ±6, Mitspielern wird ausgewichen: `linienPlatz`). Der Rest des Decks löst nichts aus. Gesperrt: PlayerModule-Controls (falls vorhanden), WalkSpeed 0, Springen aus, AutoRotate aus; Schulterkamera. „Verlassen (Q)“ setzt ein paar Schritte hinter die Linie.
  - Blasen-Start wandert mit: `FlugDaten.startVor(hrp)` (x der Figur, y 9, z + 8,5), auch für fremde Spieler (`PusteFiguren`).
  - Geländer + Laternen auf der Kameraseite sind ein eigenes Teil `Deck_Seite` (−x) und werden beim Aufpusten nur beim eigenen Spieler ausgeblendet (`seiteWeg`). Schild „HIER PUSTEN!“ ist weg, solange man selbst auf der Linie steht.
  - Deck neu exportiert (`voxel_wurfdeck.py`, Asset 77007283857695), Umbau per `Bauen/WurfdeckLinie.lua`; `Map.lua` baut dasselbe. Alter Zaun, Blasenring `Deck_Ring` und Wurfkreis liegen in `ServerStorage.WurfplatzAlt` (nicht löschen).
- **Leiste** (waagerecht, `pustLeiste`): Zeiger 0..1, Mitte = MAX. `D.LEISTE` = halbe Zonenbreiten (max 0.025, perfekt 0.09, gut 0.26). `D.qualitaet(z)` → Multi, Text, Zone: x1 SCHWACH / x2 GUT / x3 PERFEKT / x5 MAX. **Multi erhöht nur das Glück** (seltene Tiere + GROSS/RIESIG), Weite = nur Pustkraft × Seife (`D.weite(stufe, seife)`). Serie +10 % zählt bei PERFEKT und MAX. Eingabe: Linksklick, Leertaste, Tippen, E, Enter.
- **Animation** (`pusteAnimation`): Blasenstab aus Voxel-Blöcken an der rechten Hand, Arm hebt sich, Luftholen, Blase wächst am Ring, fliegt zu (0, 9, 0); `sequenz(res, pos, blase, innen)` übernimmt die Blase. Neue Avatare haben `AnimationConstraint` (C0 nur lesbar!) → Arm per `Transform` in `RunService.Stepped` (nach dem Animator); Motor6D über C0. MAX: goldene Aura-Kugel, Lichtring, viele Funken, Wind, „MAX! x5 Glück“, Druckwelle + Kamerawackeln + Konfetti beim Loslassen. PERFEKT: grüne Funken.
- Studio-Test: Attribut `TestZeiger` (0..1) am Spieler (Client) erzwingt den Zeigerwert (nur `RunService:IsStudio()`).

## Erledigt (29.11.): Puste-Animationen nach Storyboard
Umgesetzt in `Client.client.lua`: Ausholen über Waist (R15, +22° zurück / −10° vor, Rückstoß – per Messung geprüft), Lösen mit Neon-Scheibe + Funken, Speed-Linien (`speedLinienSetzen`) + Glücks-x-Billboard über der Blase, Landung Quetschen + `spritzer()`. MAX: Leiste blitzt golden (`leisteBlitzt`), 2 Wirbelringe + Funken nach innen, Kometen-Trail, Iris (`irisAuf`), Voxel-Krone (`kroneBauen`) + Regenbogenstrahlen. Iris und Wirbelringe nur im Code geprüft (Screenshots zu langsam), keine Fehler in der Konsole.

### Alte Notiz (28.11.)
User hat 2 Storyboards geliefert (normal 8 Panels, MAX 6 Panels; Vorbild TVA/n1tro/vnsa-TikToks). Schon da: Kreis, Leiste, Blase am Ring, Flug-Kamera, Landung federn, Silhouette, Strahlen, Konfetti, Aura/Bodenring/Druckwelle.
Fehlt (Client.client.lua `pusteAnimation` / `sequenz`):
- Normal: (3) Ausholen – Oberkörper zurücklehnen, Stab zur Brust (Waist/Root-Transform in Stepped); (5) weißer Ring + Funken beim Lösen, Körper federt nach; (6) Speed-Linien am Bildrand + Glücks-„x“ über der Blase; (7) Blase quetscht beim Aufprall, platzt mit Wasserspritzer.
- MAX: (1) Leiste blitzt golden; (2/3) goldene Wirbelringe, Funken spiralen in die Blase; (4) goldener Kometenschweif (Trail); (5) Iris-Übergang: schwarzer Screen mit aufgehendem Kreis (runder Frame + riesiger schwarzer UIStroke); (6) goldene Voxel-Krone über dem Tier + Regenbogenstrahlen.
Reihenfolge: erst normal, dann MAX, je Commit. Schätzung 2–3 h.

## Biom-Richtung ab Biom 7 (28.11., User-Entscheidung)
Biome 1–6 bleiben freundlich (Wiese, Pilzwald, Sumpf, Wüste, Schnee, Kristall; Konzepte in `Konzepte/`). Ab Biom 7 jedes Biom „krasser“: dunkler, gefährlicher, epischer. Tiere dort NICHT mehr süß, sondern cool/gefährlich (leuchtende Augen, Hörner, Rüstung, Flammen, Narben; Voxel-Stil, kinderfreundlich aber einschüchternd). Vorschlag: 7 Vulkan, 8 Gruselwald, 9 Gewitterberge, 10 Tiefsee-Graben, 11 Ruinen, 12 Void. Tier-Prompt-Baustein: "fierce epic voxel creatures, glowing eyes, sharp horns and claws, armor plates, battle scars, menacing poses, dramatic lighting, still blocky Roblox style, kid-friendly but intimidating".
- **Coolness-Kurve Tiere (28.11.):** Sprung süß → krass war zu hart. Stufen: Wiese süß · Pilzwald verspielt-abenteuerlich · Sumpf etwas wild · Wüste tough · Schnee wild/stark · Kristall magisch-gefährlich (Brücke zu Vulkan) · ab 7 krass. Innerhalb jedes Bioms steigt die Coolness mit der Seltenheit (Legendär/Mythisch majestätisch). Jedes Biom braucht 7 Tiere (Gewöhnlich ×2 … Mythisch) – Konzeptbilder 4–12 haben nur 6, je eins ergänzen.

## UI-Umbau (Atlas-UI, 2026-11-29)
- Konzeptbilder → `UI/atlas_bauen.py` → `UI/atlas_icons.png` (Asset 100951168135305) + `UI/atlas_rahmen.png` (Asset 94713894914950), Rechtecke in `UI/atlas_daten.lua`.
- Icons werden per `zelle_greifen` ausgeschnitten (Rasterzelle + 28 px Zugabe, nur Teile mit Mitte in der Zelle) – das alte starre Raster hat Biom-Icons oben abgeschnitten.
- `ReplicatedStorage/UIStil.lua`: `U.icon("Name")`, `U.rahmen("Panel")`, `U.knopfBild(farbe)`, `U.KARTE[selten]`. Atlas neu bauen → neu hochladen → IDs in `U.ATLAS` ersetzen.
- Ordner `BubbleSafari\UI` ist in Studio für Uploads freigegeben.
- Playtest-Klicks: `user_mouse_input`-Koordinaten = GUI-AbsolutePosition (ohne Topbar-Inset), NICHT Screenshot-Pixel (Screenshot ist ~0,92× skaliert).
- Geprüft: HUD, Seitenknöpfe, Tiere-, Seifen-, Index-Fenster, X-Knopf, Puste-Leiste (R_Balken + Farbzonen + Pfeil), Meldungen (Holz-Pille), grosserText (Band), Enthüllung (Band-Titel, Blasen-Pille, Seltenheits-Band, NEU-Abzeichen), Flug-HUD.
- Noch nicht angesehen: Training-Leiste, Aktionsmenü.

## Biome 4–6 (29.11.2026, erster Stand)
- `Daten.lua`: Wüstenoase 2400–3600 (7→11X, Basis 250), Schneegipfel 3600–5000 (11→16X, 1.600), Kristallhöhle 5000–6600 (16→22X, 10K); `TAL_ENDE` 6600; Index-Belohnung 2,5M / 25M / 250M. 21 Tiere nach `Konzepte/tiere-v2-*` (Reihenfolge = Seltenheit).
- `TierModelle.lua`: neue Spec-Felder `blick = "boese"` (schmale Pupille + schräge `Braue`), `augenFarbe`, `augenNeon`. Eis-Rentier-Nase ist braun.
- `Map.lua`: `ENDE` 6620, `BIOME[4..6]`, Abschnitt „Biome 4-6“ vor den Terrassen (`NEU_STILE` mit `wand`/`stueck = 32`). Deko aus Bauteilen (kaktus, palme, fels, knochen, tanne, eiszacken, kristalle), Landmarken Stufenpyramide (x 138, z 2950), Eiskristall-Turm (x −133, z 4300), Riesen-Kristall (x 128, z 5800). Eigene Bögen 4–6 (29.11.): `Blender/_Skripte/voxel_biombogen456.py` → Model 79254326760907, Palette 92304189267831 → `BS_Deko.Pfeiler_/Balken_/Schild_<Wueste|Schnee|Kristall>`; `MITTE` Wueste 1.75, Schnee 1.25, Kristall 2.75 (Fallback auf Wiesen-Bogen bleibt im Code). Karte jetzt ~25,6k Teile.
- Texturen (`Texturen/biome456_texturen.py`, PNGs in `Blender/BubbleSafari/VoxelBaum`): Boden Sand 123495037105096, Schnee 109017034644542, Kristall 127605618865440; Wand Wüste 86855674908560, Schnee 117612587348233, Kristall 85024990201464.
- Client: `BIOM_TINT`/`BIOM_FARBE` für die neuen Biome (nach Map-Neubau noch per Deploy einspielen!).
- Geprüft (Playtest, Kamera per `BindToRenderStep`): Wüste, Schnee, Kristall von oben in die Schlucht, alle 21 Tiere in einer Aufstellung. `screen_capture` im Edit-Modus lief in Timeout → im Playtest prüfen. Kristallhöhle hat noch Taghimmel (wirkt nicht wie eine Höhle).
- **Kristalle neu (29.11.):** `kristallSpitze(f, basis, h, g, farbe, leucht)` = Schaft + 2 Verjüngungen + Spitze, helle (teils Neon) und dunkle Kante, 45° gedreht; `kristalle(f, pos, s, leucht, gross)` = großer Mittelkristall + schräge Nebenkristalle + Felssockel. Riesen-Kristall (Landmarke) aus denselben Spitzen (74 Studs). Taghimmel bleibt (User). Neue Biome: Erd-/Hochebenen-Grundfarbe = Oberflächenfarbe (sonst blitzte die braune Oberseite in der Ferne als oranger Streifen durch). Karte ~30,4k Teile (Kristall 8,4k).
- Offen: eigene Bögen + Blender-Meshes für 4–6, Teilezahl ggf. senken (Streaming), Feinschliff nach Sichtprüfung.

## Tierschau (29.11.2026)
- **Seit 28.12.2026 aus (User wollte sie weg):** Skript `ServerScriptService.Tierschau` hat `Enabled = false`, Feld auf der Wiese und Plattform entstehen nicht mehr. Zum Prüfen neuer Tiere kurz einschalten, danach wieder aus. `Deploy.lua` würde es neu anlegen → danach wieder ausschalten.
- `ServerScriptService/Tierschau.server.lua` (in `Deploy.lua`): baut beim Serverstart `Workspace.Tierschau` bei (2000, 0, 0) – alle Tiere aus `D.TierListe` mit `TierModelle`, je Biom eine Reihe (Gewöhnlich links → Mythisch rechts), Sockel in Seltenheitsfarbe, Namensschild (Billboard, MaxDistance 60), Biom-Schild.
- Hin: blaues Neon-Feld „TIERSCHAU“ auf der Wiese bei (−80, −80) vor dem Querplatz (vom User gewählt, Deko darunter wird beim Start entfernt); zurück: gelbes Feld „ZURÜCK“ auf der Plattform. Teleport per Touched, 2 s Sperre. **Seit 24.12.2026 nur noch für den Besitzer sichtbar.**
- **Mutationen (22.12.2026):** links neben den normalen Tieren (+X, rechts steht `Workspace.Probe`) je Mutation ein eigener Bereich mit allen 42 Tieren (je 142 Studs breit, bis x = 2923). Flache Farbfelder bei z = -20 springen direkt hin, „ZUM ANFANG“ zurück. Die 252 Tiere (`Tierschau.Mutationen`) werden erst gebaut, wenn jemand da ist, und 30 s nach dem Letzten gelöscht.
- Falle: Nach `Script.Source = …` im Edit-Modus ~8 s warten, sonst startet der Playtest mit der alten Fassung.
- Zeigt immer den aktuellen Stand der Modelle → nach Änderungen an `TierModelle.lua` nur deployen + Playtest.

## Tiere als Blender-Voxel-Meshes (29.11.2026, Start mit Biom 1)
- Bau: `Blender/_Skripte/voxel_tiere_wiese.py` (Voxel V=0.2, Helfer ell/kette/auge/kranz/oberflaeche_blueten; Palette max. 64 Farben!). Renders `Blender/BubbleSafari/VoxelBaum/Renders/tier_<Id>.png`. Model 75679692413573, Palette 91753931321975.
- In Studio: `ReplicatedStorage.TierMeshes.<ArtId>` (MeshPart, Textur = Palette, Front −Z). `TierModelle.bauen` baut erst das Block-Modell, misst die Höhe, ersetzt dann die Teile durch das Mesh als „Koerper“ (gleiche Höhe → Gehege/Blase/Kamera unverändert; Attribut `Mesh`). Partikel/Licht hängen am Koerper. Gold/Diamant/Regenbogen: TextureID wird entfernt.
- Client: Silhouetten (Enthüllung + Index) entfernen die TextureID kurz. Flügelschlag (Teile „Fluegel“) entfällt bei Mesh-Tieren.
- Geprüft: Tierschau (frontal), Index mit Silhouetten. Weitere Biome: gleiches Skript-Muster `voxel_tiere_<biom>.py`, gleiche Einbindung.

## Kristall-Tiere im Noppen-Stil (29.11.2026)
- User-Konzept: kantige Blöcke/Keile, Roblox-Noppen auf allen Flächen, leuchtende Kristalle (Vorbild: Pets aus anderen Roblox-Spielen, Bild im Chat).
- `TierModelle.lua`: Specs mit `teile = { {g, cf, f, form="Keil"/"Ball", neon, glatt, glanz, t, name}, ... }` werden frei gebaut (Plastic + `SurfaceType.Studs` auf allen 6 Seiten, außer neon/glatt). Ein Teil heißt „Koerper“ (Partikel/Licht). Hilfen im Block `KT`: `B(...)`, `kristall(liste, basisCF, h, w, farbe)` (Schaft glänzend + Neon-Kappe + weiße Spitze).
- Alle 7 Kristall-Tiere neu (alte Block-Specs entfernt). Drachenflügel quer (X-breit), sonst von vorne nur Striche. Geprüft in der Tierschau.
- Offen: entscheiden, ob alle Biome diesen Stil bekommen (Wiese hat Blender-Voxel-Meshes).

## Kristalldrache als Blender-Mesh (29.11.2026)
- Nach `Konzepte/turnaround-kristalldrache.webp` + `Konzepte/detailblatt-kristalldrache.webp` neu gebaut: `Blender/_Skripte/kristalldrache.py` (Metaball-Koerper → facettiert, ~1.300 Panzerplatten per Dart-Throwing in „Fliessrichtung“, Bauchplatten, Kristall-Buendel/Reihen/Krone, Kopf aus Kisten-Metaballs mit ausgeschnittenem Maul, Fluegel mit Adern). Renders + Vergleichsbilder in `Blender/BubbleSafari/Kristalldrache/Renders/` (`vergleich_v*`, `kopfvergleich_v*`; nur letzte Runde behalten). Headless: `blender -b --factory-startup --python kristalldrache.py -- <Kristalldrache-Ordner> [kopf]` (`kopf` = nur Kopfansichten).
- Export: `kristalldrache_export.py` (aus der .blend) → `VoxelBaum/kristalldrache.fbx`: Teile nach Material, je ≤18k Dreiecke: `Panzer_1..3`, `Kristall` (Neon), `Haut`. ~56k Dreiecke gesamt.
- Roblox: Model 130037234673112, Textur 111248507073574 (`kristalldrache_atlas_dunkel.png`: Volltoene abgedunkelt, im Roblox-Licht wirkte der Panzer sonst hellblau). `ReplicatedStorage.TierMeshes.Kristalldrache` ist ein **Model** (WorldPivot ohne Drehung); Kristall = Neon + Textur (Verlauf bleibt sichtbar).
- `TierModelle.bauen`: Vorlage darf jetzt ein Model sein → auf Block-Hoehe skaliert, Teile ins Tier, groesster `Panzer*`-Teil heisst „Koerper“. Front −Z stimmt ohne Drehung (Test: Kamera genau von vorne, nicht schraeg – schraeg hat getaeuscht).
- Geprueft: Tierschau (vorne/schraeg). Offen: die anderen 6 Kristall-Tiere im selben Stil.

## Kristallmotte als Blender-Mesh (29.11.2026)
- Konzepte `turnaround-kristallmotte.webp` + `detailblatt-kristallmotte.webp`. Bau: `Blender/_Skripte/kristallmotte.py` (nutzt `kristall_basis.py`), Renders/Vergleiche `Blender/BubbleSafari/Kristallmotte/Renders/` (`v*_ganz`, `v*_kopf`).
- `kristall_basis.py` = gemeinsame Bausteine aller Kristall-Tiere (Atlas, Materialien, Geo, kristall/buendel/schuppe, Metaball-Klasse `MB` mit `kbox`, `Oberflaeche` (Raycasts nur gegen den Koerper), `streuen` (Platten), `ketten_fluss`, `szene_rendern`). Vor dem exec `TIERNAME`, `PREFIX`, optional `EXTRA_GRAD`/`SEED` setzen.
- Fluegel: Ringe mit festen Farbbaendern (scharf), innen zu Rauten entlang der Fluegelachse gemischt, dunkle Linien zwischen den Baendern, breite Kristallklingen am Rand.
- Export: `kristalldrache_export.py -- <VoxelBaum> KM kristallmotte`. Roblox: Model 137991447460275, Textur 122044014714689 (abgedunkelt). `TierMeshes.Kristallmotte` (Model), `Kristall` + `Haut` = Neon.
- Geprueft in der Tierschau (vorne + schraeg): schaut nach vorne, Ringe/Kristalle sichtbar. Studio-Viewport bleibt im Playtest schwarz, wenn das Studio-Fenster im Hintergrund ist → User bitten, Studio nach vorne zu holen.

## Restliche 5 Kristall-Tiere als Blender-Meshes (29.11.2026)
- Konzepte: `Konzepte/detailblatt-<tier>.webp` (Zeile 1 = 4 Ansichten, Zeile 2 = Kopf). Skripte `Blender/_Skripte/{kristallmaus,leuchtfledermaus,edelsteinschildkroete,kristallechse,kristallwolf}.py`, je Ordner `Blender/<Tier>/` mit .blend + Renders (`v*_ganz`, `v*_kopf`).
- Neue gemeinsame Bausteine `kristall_tiere_hilfen.py` (nach `kristall_basis.py` laden): `rueckenreihe`, `krone`, `auge`, `zahn`/`zahnreihe`, `krallen`, `fellring`, `splitterfell` (Wolf-Maehne), `blatt` (facettierte Ohren mit Farbbaendern, `woelbung` negativ = nach vorne gewoelbt, sonst verdeckt die Rueckplatte die Mitte), `fledermausfluegel`, `ansichten_auto`.
- Roblox (Model / Textur, abgedunkelt): Kristallmaus 102996111607266 / 139575928014275, Leuchtfledermaus 117361423537004 / 139400230515066, Edelsteinschildkroete 119113684441682 / 110728180890970, Kristallechse 134887092519471 / 137898889379573, Kristallwolf 123756346686875 / 85579977415534. Alle in `TierMeshes` als Model, `Kristall` = Neon.
- Geprueft in der Tierschau: alle 7 Kristall-Tiere sind jetzt Blender-Meshes und schauen nach vorne (schraege Kamera taeuscht Seitenansicht vor).
- Offen (Feinschliff nach User-Wunsch): Maus-Fell grober, Schildkroeten-Panzerplatten groesser, Wolf-Beine heller.

## Wuestenoase-Tiere als Blender-Meshes (29.11.2026)
- Konzepte `Konzepte/detailblatt-{fennek,kamel,chamaeleon,wuestenschildkroete,karakal,panzerskorpion,sphinxkatze}.webp`, Skripte gleichnamig in `Blender/_Skripte/`, Ordner `Blender/<Tier>/`.
- Stil-Datei `wueste_stil.py` (VOR `kristall_basis.py` per exec laden): Farb-Overrides (Sand/Braun/Gold, `kcyan` = Tuerkis, `kmag` = Bernstein, `kmix` = Gold-Bernstein) + Bausteine `band`, `fassung`, `quaste`, `ring`, `ohrring`, `ankh`, `kragen`, `streifenfaecher`, `stufenpyramide`, `federfluegel`/`feder`, `ruestung`. `PLATTE_HELL`/`PLATTE_DUNKEL` = Fell ohne Goldkanten (Gold nur an Schmuck).
- Gold: `GOLD_NAMEN` (p2–p4) → Flaechen bekommen automatisch Material 4 (`_Gold`, metallisch); Export-Gruppe `Gold` → in Roblox `Material = Metal`, Reflectance 0.1. `kristall_basis.py`: `schuppe(..., farben=(oben, oben2, fase))`, `SOLID_OVERRIDE`/`GRAD_OVERRIDE`.
- Roblox (Model / Textur): Fennek 106308162758014 / 109643395307096, Kamel 128250600801620 / 116763930135236, Chamaeleon 137312743063835 / 102236532143782, Wuestenschildkroete 88066747414744 / 123743482292427, Karakal 80888697130737 / 113916327172851, Panzerskorpion 82772581977223 / 117423913533781, Sphinxkatze 84740006527175 / 78507780022762. Textur-Volltoene x0.8 abgedunkelt (Gold nicht).
- Geprueft in der Tierschau (Reihe z = 78). Skorpion ~53k Dreiecke (schwer). Offen: Fell ruhiger, Skorpion-Beine gebogener, Pyramide mit Ziegelmuster.

## 24 Pets als Blockfiguren in Blender (06.12.2026)
- Alle 24 Tiere der 6 Konzeptblätter `Konzepte/ansichten-<welt>.webp` gebaut, Stil wie Hirschkönig/Wiesenhase (kein Mini-Voxel), ohne Plattform.
- Ordner `Blender/BubbleSafari/Pets/<Name>/`, Baukasten `Pets/_petkit.py`, Übersicht `Pets/uebersicht_alle_pets.png`, Scores in `Blender/README.md`.
- 06.12.2026 zweite Runde: alle 24 nach den Detailblättern `Konzepte/details-<welt>.webp` überarbeitet (Köpfe mit Schnauze, Fellblätter statt Würfel, geknickte Beine, Schildplatten, leuchtende Kristalle/Augen per `glow=` in `pk.main`, Zähne/Münder). Liste + Status: `Blender/BubbleSafari/Pets/UEBERARBEITUNG.md`.
- 06.12.2026 dritte Runde (`Pets/DETAILPLAN.md`): Farben pro Pet mit `_Skripte/pet_farben.py` gegen das Konzept gemessen (ΔE meist 14–20 → 8–12), Glow auf ≤ 1,2 gesenkt, jedes Bauskript hat `shots=` für die 2 Detail-Kacheln in `check.png`; neue Kit-Bausteine `ohr` (Stufen-Ohr mit Verlauf/Büscheln/dunkler Spitze), `braue` (Keil), `moos2`/`moss_drip`; Wiese ohne Brauen, sonst Keil-Brauen. Draufsicht ohne „Eisquadrate“ (Seehund/Pinguin).
- 06.12.2026 vierte Runde (Ziel ≥ 80 % je Ansicht): Seite im Winkel des Blatts messen (`side_az=70`, Modus `scan`), Teile per `moves=` verschieben, `gaps=True` für Beinlücken (nur Tiere ohne Weiß). alle 24 jetzt überall ≥ 80 (Gluehfledermaus: FRONT-Ausschnitt im Scan war abgeschnitten, Fix `_Skripte/scan_fix_front.py`). Werte: `Blender/README.md`.

## 24 Blockfiguren-Pets im Spiel (07.12.2026)
- Export: `Blender/_Skripte/pet_roblox_export.py` (headless pro .blend) → `Pets/<Name>/roblox/<Name>.fbx` + `_palette.png` + `_manifest.json`. Ohne Umriss und Bevel (Bevel verdreifacht die Dreiecke), alle Farben in EINER 256-px-Palette (8×8 Zellen, UV = Zellmitte, unverändert hell – passt in Roblox), Teile `Panzer_1..n` (≤ 18k Dreiecke) + `Glow` (→ Neon). Palette wird von Hand als PNG geschrieben: Blenders `img.pixels` + `save()` gab ein schwarzes Bild (erster Wiesenhase-Upload 78566304097677 war schwarz, unbenutzt).
- 24 Models hochgeladen (alle Approved), IDs + Einbau in `Scripts/Bauen/PetMeshes.lua` (Edit-Modus ausführen): baut `ReplicatedStorage.TierMeshes.<artId>` als Model (verankert, Glow = Neon, WorldPivot ohne Drehung), alte Einträge → `ServerStorage.TierMeshes_Backup` (12 alte Versionen: Wiese 4, Wüste 4, Kristall 4).
- Namen: Loewenzahnfuchs = `Pusteblumenfuchs`, Pilzkroete = `Fliegenpilzkroete`, Seehund = `Robbe`, Gluehfledermaus = `Leuchtfledermaus`.
- Dreiecke: meist 5–25k; schwer: Moosdachs ~70k, Bluetenlamm 46k, Moosschildkroete 44k, Moosmaus 37k (jeder Block ist eigene Box → Zusammenfassen bringt nichts; ggf. Fell-Schindeln ausdünnen).
- Geprüft: Playtest-Server baut alle 24 als Mesh (`Koerper` da, keine Warnungen); Edit-Vorschau mit `TierModelle.bauen` je Welt von vorne: alle 24 schauen nach vorne, Farben/Gesichter/Glow stimmen. Studio ist im Playtest einmal weggebrochen (Änderungen blieben erhalten); Playtest-Viewport ist schwarz, wenn Studio im Hintergrund ist → Edit-Vorschau nehmen.

## Idle-Animation + Glieder-Pets (08.12.2026)
- 27 Blender-Pets (24 + Kristallwolf/-motte/-drache) neu exportiert mit `pet_roblox_export.py --glieder`: ein MeshPart je Blender-Teil (`<Key>`, `<Key>_Glow`), Manifest hat `joints` (Eltern + Drehpunkt).
- Asset-IDs: `Blender/BubbleSafari/Pets/glieder_ids.json`. `Blender/_Skripte/pet_glieder_lua.py` erzeugt daraus `Scripts/Bauen/PetGlieder.lua` (Edit-Modus, baut `ReplicatedStorage.TierMeshes`, alte Einträge -> `ServerStorage.TierMeshes_Backup`).
- Achsen Blender -> Roblox: (x,y,z) -> (-x,z,y), 1 BU = 1 Stud. Drehpunkt-Attribute `J_<Glied>` (Modellraum, Skala 1, Boden-Mitte=0) + `E_<Glied>` (Eltern) am Model; `TierModelle.lua` kopiert sie und setzt Tag `PetIdle`.
- `StarterPlayerScripts/PetIdle.client.lua` (**neu 22.12.2026**, „lebendig statt steif“): Gangart je Art (laufen/Trab, watscheln, hüpfen, robben, schlängeln, krabbeln, fliegen), Schrittphase folgt dem zurückgelegten Weg; Füße sind am Boden verankert (`bein`: Hüfte folgt dem Rumpf, Fuß bleibt stehen). Im Stand Atmen, Gewicht verlagern, Blickziele (40 % zum Spieler), Blinzeln (Lider aus `PetRevealConfig.AUGEN`, Farben `PetAnimationController.LID`), Ohrenzucken, Federn für Kopf/Schwanz/Ohren und zufällige Gesten (`GESTE`: schnuppern, picken, schütteln, scharren, strecken, schief, gähnen, umsehen, Flügel, Freude, sitzen, Männchen). Schritte nur, wenn der Elternordner `GehegeTiere` heißt. > 80 Studs nur jedes 2. Bild, > 150 gar nicht.
- Laufwege im Gehege: `Client.client.lua` („Gehege-Tiere laufen herum“): dreht weich, bremst ab, Schildkröten langsam.
- Test (nur Studio, Client): `workspace:SetAttribute("TestGeste", "sitzen")` erzwingt eine Geste. Testbühne: lokaler Ordner `GehegeTiere` in workspace + `TM.bauen`. Falle: `video_capture` setzt die Kamera zurück -> Kamera per `BindToRenderStep` (Priorität 5000) festhalten; Aufnahme endet nach ~30 s.
- Seit 22.12.2026 haben alle 42 Arten ein Glieder-Mesh (siehe unten „Alle 42 Pets neu“). Hub-Karussell-Modelle (Map.lua, Edit-Modus gebaut) bräuchten Neubau für den Tag.

## Pustkraft-Regler + Tier in der Hand (08.12.2026, nach Video des Users)
- **Regler:** Blasen-Knopf (Weite-Icon) rechts neben „Stufe · Pustkraft“ öffnet `KraftRegler` (Panel neben dem HUD): Schiene mit Biom-Marken (Kraft, ab der das nächste Biom erreicht wird), Blasen-Griff, „Landet in: <Biom>“, MAX-Knopf. Speichert `d.KraftWahl` (-1 = MAX) über Remote `KraftSetzen`; Attribut `KraftWahl`. Server: `D.landeWeite(D.kraftGenutzt(stufe, wahl), seife)` beim Pusten – Client rechnet gleich.
- **Tier in der Hand:** Rucksack-Menü „In die Hand“/„Weglegen“ oder Tasten 1–0 (Nummer-Abzeichen auf den Feldern, gehaltenes Feld goldener Rahmen + Pfote). Remote `Halten(id|0)`, Attribut `Hand`. Server baut `HandTier` (TierModelle in echter Gehege-Größe, Rückseite ≥0,9 Studs vor der Brust, Unterkante auf Handhöhe, an HRP geschweisst, kein PetIdle) – für alle sichtbar, nach Respawn wieder dran, fällt weg bei Gehege/Verkauf.
- **Falle Avatar-Gelenke:** Der Place nutzt die neuen Gelenke (`AnimationConstraint` statt Motor6D). C0/Attachment drehen wirkt nicht → Arme setzt jeder Client in `RunService.PreSimulation` per `Transform` (nach der Animation) für alle Figuren mit `HandTier`.

## Verkaufsladen neu (08.12.2026, nach Video des Users) – seit 22.12.2026 kein Laden mehr, sondern Reiter „Verkaufen“ im Tiere-Fenster
- VerkaufStand öffnet `Tiere verkaufen` (nicht mehr „Meine Tiere“): nur Rucksack-Tiere, Rucksack-Wert, „ALLE VERKAUFEN (n)“ → zweiter Klick innerhalb 3 s auf „SICHER?“ (Remote `AlleVerkaufen(ids)`, Server verkauft nur gültige, ungesperrte Rucksack-Tiere).
- **Sperren:** Schloss je Zeile → `TierAktion(id, "sperren")`, Feld `tier.gesperrt` (true/nil, gespeichert). Server lehnt `verkaufen` gesperrter Tiere ab; Rucksack-Menü/„Meine Tiere“ zeigen GESPERRT; Rucksackfeld kleines Schloss.

## Tier-Index als Forscher-Tagebuch (08.12.2026, Konzept `Konzepte/index-tagebuch.webp`)
- Client.client.lua: `do`-Block „Fenster: Tier-Index“ baut Frame `IndexBuch` (Design 1080×620; UIScale = min(78 % Breite, 76 % Höhe), max 2 → füllt den Großteil des Bildschirms, User wollte ihn groß). Linke Seite (40 %): Biom-Reiter links raus (aktiv breiter + Pfeilspitze), Biom-Abzeichen mit n/7, Belohnungsbox; rechte Seite (60 %): 7 Karten (4+3) mit ViewportFrame-Modell bzw. brauner Silhouette, rotes Pfoten-Siegel wenn entdeckt, Seltenheits-Streifen, unten „Entdeckt: x/y“-Balken.
- `indexZeichnen()` baut nur den Container `dyn` neu; Reiter-Klick setzt `gewaehlt`. Client-Haupt-Chunk ist am 200-Locals-Limit → neuer Code nur in `do`-Blöcken.

## HUD + Seitenknöpfe größer (08.12.2026)
- Geld/Einkommen/Stufe/Kraftknopf liegen in `gui.HudLinks`, die Seitenknöpfe in `gui.SeitenLeiste` (links mittig); beide mit UIScale `Skala` = clamp(ViewportY/850, 0.75, 1.4) in `hudSkalieren`. Der Pustkraft-Regler wird mitverschoben (x = 300·Skala + 30).
- Falle: `TextBounds` ist unter UIScale skaliert, Offsets nicht → beim Kraftknopf durch den Faktor teilen.

## Läden neu: Händlertheke + Alchemisten-Regal (08.12.2026, Konzepte/laden-*.webp)
- Ein `do`-Block in Client.client.lua baut `VerkaufLaden` und `SeifenLaden` (eigener Holzrahmen via `ladenFenster`, UIScale wie Index). Nur 4 Top-Level-Locals (verkaufFenster/-Zeichnen, seifenFenster/-Zeichnen).
- Seifenregal passt sich `#D.Seifen` an (max 4 pro Brett); aktuell nur 3 Seifen.
- 15 Seifen (09.12.2026): Preise 0 → 4Qa, Weite 1,0 → 4,0, Glück 0 → +160%. Feld `icon` = Flasche Seife1..15 im Atlas; Seife9–15 sind in `atlas_bauen.py` umgefärbte Varianten. Reihenfolge in `D.Seifen` nie ändern (Besitz wird per Index gespeichert). Seifenregal scrollt (2 Bretter sichtbar).

## Tier-Größen variieren (09.12.2026)
- `D.groessenVariation(id)` = 0,8–1,2× fest aus der Tier-Id (kein Speicherfeld), `TM.bauen(art, groesse, material, tierId)` multipliziert sie mit. GROSS = 1,8×, RIESIG = 2,8× (vorher 1,6/2,6). Nur Optik, Einkommen unverändert. Gilt in Gehege, Hand, Enthüllung (UI-Vorschauen passen die Kamera an, wirken daher gleich groß).

## Seltene Pets (Episch/Legendär/Mythisch, Welten 1–5) – Vorlagen (09.12.2026)
- Stand: 27 Pets als Blender-Blockfiguren fertig (24 Gewöhnlich–Selten + Kristallwolf/-motte/-drache). Es fehlen 15: Blütenhirsch, Rosenpfau, Frühlings-Einhorn, Glimmer-Eule, Pilzkönig-Bär, Wurzelgeist-Elch, Seerosen-Krokodil, Irrlicht-Reiher, Nebelschlange, Karakal, Panzer-Skorpion, Sphinx-Katze, Schneeleopard, Eis-Rentier, Yeti.
- Prompts je Pet (Ansichten- + Detailblatt im Kristallwolf-v2-Format): `Konzepte/prompt-seltene-pets.md` (erzeugt von `prompt_seltene_pets.py`). Erwartete Dateien `Konzepte/ansichten-<pet>.webp` + `details-<pet>.webp`, dann Bau wie Kristallwolf (`Pets/<Name>/<name>_build.py`, `pet_scan_einzel.py`, `go_pet.sh`).

## Puste-Animation: ganzer Körper (22.12.2026)
- `ReplicatedStorage/PusteFigur.lua` bewegt die ganze Figur per Gelenk-`Transform` in PreSimulation: Wartepose im Kreis, Ausholen, Pusten, Rückstoß mit Schritt, Reaktion. Beine per 2-Gelenk-IK (Füße stehen fest, Maße aus den RigAttachments), Stab per `Weld.C0` ausgerichtet (Ring vor dem Mund). R6 bekommt nur die Arme.
- Posen = Tabellen oben im Modul (Winkel in Grad, Längen in Beinlängen), Ablauf in `ablauf(zone, schnell)`. Dauer: schwach 2,0 s, gut/perfekt 2,95 s, max 4,05 s, „Schnelle Enthüllung“ 1,5 s (MAX immer voll).
- Zeitpunkte für spätere Töne: `lauf.luft`, `lauf.pust`, `lauf.loesen`, `lauf.flug` (Sekunden ab `lauf.start`).
- Mitspieler: Remote `PustKreis(true/false)` → Attribut `PustKreis` an der Figur (Server prüft die Platte, wartet bis 1 s auf die Position); `PusteZeigen(spieler, zone, seife, schnell)` → `PusteFiguren.client.lua` zeigt Bewegung, Stab und einfache Blase (< 220 Studs). Tier in der Hand verschwindet im Kreis und kommt danach zurück.
- MAX: Aura, Licht und Funken schwächer, Kamera näher, sonst war die Figur nicht zu sehen.
- Testen: Figur mehrfach klonen, `PusteFigur.neu(klon)`, `lauf.start` festhalten → alle Phasen als Standbild-Reihe. Dafür eine eigene `Camera` als `CurrentCamera` setzen (Spiel hält sein altes Kamera-Objekt fest), danach Play neu starten. Noch nicht mit zwei echten Spielern getestet, nur mit einer Kopie des Mitspieler-Skripts an der eigenen Figur; R6 ungetestet.

## Wucht beim normalen Pusten: `PusteWucht.lua` (29.12.2026)
- Gestaffelt nach Treffer, reine Darstellung: SCHWACH nichts, GUT etwas Wind + kleine Staubwelle, PERFEKT nahe Kamera, Sog, Brocken, Druckwelle, MAX echter Dunkelhimmel mit Blitzen, alles kreist zur Blase, Stille (ab `lauf.voll`), Knall. Dauer unverändert (Zeiten aus `PusteFigur`), neu ist nur `HALT`: so lange bleibt die Kamera beim Knall am Deck stehen (`regler.halt`, gelesen in `FlugKamera`), dann jagt sie der Blase nach.
- Ersetzt die alten goldenen Ringe, Aura, Bodenring und den gelben Farbstich. Läuft in eigenem RenderStep, räumt sich selbst auf (auch bei Tod). Dunkelheit = echte Lighting-Werte, werden genau im Blitz zurückgesetzt, weil danach `WeltStimmung` dieselben Werte schreibt.
- Stellschrauben oben im Modul: `KAMERA` (Zeit als Anteil von `lauf.voll`), `HALT`, `UEBERGABE`, `STARK`. Ton: `UI/pustewucht.py` → 89692776950979 (4 Plätze zu 4,5 s), abgespielt in `PusteTon.wucht`; Blitzzeiten (1,48 und 2,53 s) stehen in beiden Dateien.
- Mitspieler sehen/hören nur Staubwelle (`fremd`) und Knall. Schild über der eigenen Figur (Rebirth) wird jetzt von `Buehne.anzeigen` mit ausgeblendet.
- Test: `FlugTest` = `normal ganz 1 90 <Zähler> max|perfekt|gut|schwach [schnell]`; echtes Pusten: Attribut `TestZeiger` 0.5 (MAX) / 0.56 (PERFEKT) + Taste E auf der Linie.
- Getestet: alle vier Treffer, Schnellmodus, hochkant iPhone-16-Pro-Simulator (60 Bilder/s, längstes 32,5 ms am PC), ruhige Kamera + wenig Blitz, Tod mitten drin, voller Durchlauf bis zur Enthüllung. OFFEN: echtes Handy, zwei echte Spieler, Ton nach Gehör.
- Place-Version 349 gespeichert, nicht veröffentlicht.
- OVERCHARGE ist groß umgebaut (29.12.2026, siehe unten). Als Nächstes geplant: TORNADO, COSMIC, DIVINE (evtl. als Update nach dem Start).

## Regie der Spezialanimationen: `Buehne.lua` (22.12.2026, Überarbeitung von OVERCHARGE, TORNADO, COSMIC)
- `ReplicatedStorage/Buehne.lua` steuert für den eigenen Spieler Kamera (Liste `KAMERA`: Zeit, Winkel, Abstand, hoch, Blick vor/hoch, Neigung, Blickfeld; ein Eintrag muss genau bei `knall` liegen), Schattenriss-Bild beim Knall, leise Umgebung, HUD aus, Tor weg, Aufräumen, Übergabe an den Flug. Jede Animation gibt in `eigen(o)` nur einen Plan mit. DIVINE BREATH nutzt die Bühne NICHT und blieb unverändert.
- **Einstellungen:** „Ruhige Kamera“ (`KameraRuhig`) und „Weniger Lichtblitze“ (`WenigBlitz`), gespeichert in `Einstellungen`, am Client als Attribute am Spieler. Ruhig = eine feste Kamera (`ruhe`), wenig Blitz = kein Schattenriss, Licht stark gedämpft. Gilt nicht für DIVINE BREATH.
- Stillstand: Effekte laufen auf einer eigenen Uhr (`uhr(t)`, `self.z`), die fast stehen bleibt. Spiel, Physik und andere Spieler laufen normal weiter.
- Alle drei Tonspuren: `python UI/spezialton.py [overcharge|tornado|cosmic]`. Zeiten in Modul, Posen (`PusteFigur.lua`) und Ton immer gemeinsam ändern.
- Gemessen am PC: 60 Bilder/s, längstes Bild 36 ms, keine Reste, keine Fehler. Getestet: jede einzeln, jede im ruhigen Modus, Mitspieler-Ansicht mit Skript-Kopie. Nicht getestet: zwei echte Spieler, Handy, R6.

## OVERCHARGE: seltene Spezialanimation (22.12.2026, groß umgebaut 29.12.2026)
- **Großer Umbau:** `ReplicatedStorage/Unwetter.lua` (nur eigener Spieler, gestartet in `Overcharge.eigen`): Gewitterhimmel + Wolken, echte Dunkelheit, 3 Einschläge, Risse auf Deck und Wiese, schwebende Schollen, Blitze in die Blase, Riesenblitz, Druckwellen, Staub, Einschläge hinter der abgeschossenen Blase. Räumt sich selbst auf (Figur weg oder 1,9 s nach dem Abschuss).
- **Gedehnte Zeit:** Die Tabellen (`T`, Posen, `KAMERA`) behalten ihre alten Zahlen, `FlugDaten.DEHNUNG` macht daraus echte Sekunden (Einschläge 0,79/1,16/1,53 · Bodenbruch 1,75 · Stille 3,14 · Riesenblitz 3,35 · Abschuss 6,0). `overEcht` = Tabelle → Sekunde, `overUhr` = umgekehrt. Unwetter und Ton rechnen in echten Sekunden. Wer `DEHNUNG` ändert, muss den Ton neu bauen.
- Ton: `UI/overcharge2_ton.py` → `UI/overcharge/overcharge2.ogg`, Asset 123634951568170 (alt: 106760869230955). Video `Marketing/Szenen/overcharge.mp4`.
- **Falle (behoben):** Bei der ersten Szene nach Spielstart fehlten alle Bilder (Himmel, Risse, Staub), auch beim MAX-Pusten: Eine frische Anzeige wird mehrere Sekunden lang nicht `IsLoaded`, obwohl `PreloadAsync` fertig ist. Lösung: `SzenenTeile.halten(bilder)` hält sie ab Spielstart in `PlayerGui.SzenenVorrat`.
- Geprüft: quer, iPhone 16 Pro hochkant im Simulator (60 fps, längstes Bild 41 ms), ruhige Kamera + weniger Blitze, Tod mittendrin, echter Ablauf bis zum Tier. Nicht geprüft: echtes Handy, Sicht der Mitspieler (läuft jetzt auch gedehnt, Unwetter sehen sie nicht).
- **3 %** aller gültigen Würfe (`D.OVERCHARGE_CHANCE` in `Daten.lua`), Server zieht sie erst nach allen Prüfungen und schickt `overcharge` in der Antwort + als 5. Wert in `PusteZeigen`. Rein optisch, ändert Glück/Tier nicht. „Schnelle Enthüllung“ kürzt sie nicht.
- `ReplicatedStorage/Overcharge.lua`: Effekte, Blase, Kamera, Ton. `O.eigen(o)` = eigener Spieler, `O.neu` + `:schritt(t)` + `:weg()` = Mitspieler (halbe Teilchen, keine Kamera). Körper: Posen `O_*` + Art `overcharge` in `PusteFigur.lua` (neue Werte `sch`/`schv` = Schultern hoch/vor). Rückstoß ist nur Animation, die Figur bewegt sich nicht wirklich.
- Zeiten (Tabellen-Zeit, siehe `DEHNUNG`): 0,14 Funke/Fehler · 0,45 drei Impulse · 1,15 Kontrollverlust · 1,75 Sog · 1,85 Stille · 2,0 Knall · 2,45 Rückstoß · 3,02 letzter Funke · 3,2 Übergabe · 3,65 Flug. Blase 8,5 Studs, bleibt im Flug so groß.
- Texturen + Ton: `UI/overcharge_bauen.py` → `UI/overcharge/` (Ton jetzt `UI/spezialton.py`, Asset 106760869230955, Risse `UI/risse_bauen.py`, Bild-IDs oben im Modul). Vorschau `UI/overcharge/vorschau.mp4`.
- Testen (nur Studio): Attribut `TestOvercharge` am Spieler auf dem **Server** (true = immer, false = nie), dazu `TestZeiger` am Client.
- **Fallen:** Beam/Trail legen die Bild-HÖHE entlang des Strahls. Beams mit nicht geladener Textur sind weiße Flächen → erst zeigen, wenn `PreloadAsync` Success meldet (`da[...]`); frisch hochgeladene Bilder brauchen ~5–10 min. Billboards hinken schnell wachsenden Teilen nach → einfache Kugel solange ausblenden. Kamera seitlich höchstens 13 Studs (Laterne). Studio-Fenster minimiert = Bilder/Videos ohne 3D. `LoadAsset` liefert nach PATCH manchmal noch das alte Paket → Prüfsumme vergleichen.
- Nicht getestet: zwei echte Spieler, R6, Handy-Leistung.

## COSMIC BUBBLE: sehr seltene Spezialanimation (22.12.2026)
- **1 %** (`D.COSMIC_CHANCE`), gleicher Wurf wie OVERCHARGE (nie beides). Server-Antwort heißt jetzt `spezial` = nil / "overcharge" / "cosmic" (auch 5. Wert in `PusteZeigen`). Rein optisch. Text/Farbe je Animation: Tabelle `SPEZIAL` in `Client.client.lua` und `PusteFiguren.client.lua`.
- `ReplicatedStorage/Cosmic.lua`: `C.eigen(o)` (Kamera, Farben, Ton), `C.neu(o)` (Mitspieler, weniger Teilchen, keine Kamera), `C.galaxie(blase, viel, blick)` = Galaxie aus mehreren Ebenen, Planeten, Sternschalen, Staubring. Hängt als Ordner `Galaxie` an der Blase und verschwindet mit ihr; Attribut `Sicht` (0..1) an der Blase dimmt sie (0,35, wenn das Tier kommt). Hilfen `O.H` + Bilder `O.BILD` kommen aus `Overcharge.lua`. Körper: Posen `C_*` in `PusteFigur.lua`, neuer Wert `zeh`.
- Zeiten (`T`, Posen und Tonspur gehören zusammen): 0,2 Lichtpunkt · 0,38 blinzelt · 0,6 Welt kippt · 1,4 Loch · 2,42 Stillstand · 2,85 hinein · 3,15 Atem · 3,4 Knall · 4,16 Komet · 4,65 Heimkehr · 5,0 Übergabe · 5,45 Flug. Blase 9,5 Studs. Geburt der Galaxie in Stufen über `gal.st` (nil = fertig).
- Das Schild „Hier pusten“ ist während der Szene nur beim eigenen Spieler ausgeblendet (das Tor `Deck_Ring` gibt es seit 23.12. nicht mehr).
- Texturen + Ton: `UI/cosmic_bauen.py` → `UI/cosmic/` (Ton jetzt `UI/spezialton.py`, Asset 124880951843543, Bild-IDs oben im Modul). Vorschau `UI/cosmic/vorschau.mp4`.
- Testen (nur Studio): Attribut `TestCosmic` am Spieler auf dem **Server** (true = immer, false = nie). Mitspieler-Ansicht allein: `PusteFiguren` in Edit klonen mit `local ich = nil`, `PusteZeigen:FireClient(p,p,"perfekt",1,false,"cosmic")`, Klon danach löschen.
- Einspielen: `_G.einspielen({Name = Prüfsumme, ...})` in Edit setzt nur, wenn alle Prüfsummen des Pakets stimmen (nil = noch altes Paket). Liegt nur in `_G`, nach Studio-Neustart neu anlegen.
- **Fallen:** Bilder für Strahlen lädt Roblox zuverlässig erst, wenn sie einmal gezeichnet werden → `O.H.vorladen` hält winzige Strahlen vor der Kamera (alle Bilder nach wenigen Sekunden da). Ein ImageLabel meldet „Success“ zu früh, nur die blosse Nummer in `PreloadAsync` stimmt. Die Meldungen „No asset content representation found“ beim Start sind harmlos. Billboards hinken an schnellen Teilen nach → Strahlen am Teil.
- Gemessen am PC: durchgehend 60 Bilder/s, ein Ruckler von 48 ms. Nicht getestet: zwei echte Spieler, R6, Handy-Leistung.

## BUBBLE TORNADO: seltene Spezialanimation (22.12.2026)
- **2 %** (`D.TORNADO_CHANCE`), ein gemeinsamer Wurf mit COSMIC (1 %) und OVERCHARGE (3 %), nie zwei zugleich. `spezial = "tornado"`. Rein optisch.
- `ReplicatedStorage/Tornado.lua`: `W.eigen(o)` (Kamera, Farben, Ton), `W.neu(o)` (Mitspieler), `W.haut(blase)` = Schillerhaut (Ordner `Schillerhaut` an der Blase, bleibt bis zu deren Ende, Attribut `Sicht` dimmt). 172 berechnete Blasen + Teilchen + Luftbänder. `viel` = Menge: eigen 1 / Handy 0,65 / Mitspieler 0,8 / Mitspieler am Handy 0,5; `fern` macht Blasen für Mitspieler größer und kräftiger.
- Zeiten (`T`, Posen und Tonspur gehören zusammen): 0,08 neugierige Blase · 0,6 Wirbel · 1,3 Naturgewalt · 2,2 Auge · 2,66 Stillstand · 3,05 Einsaugen · 3,4 Knall · 3,72 Landung · 3,96 letzte Blase platzt vor der Nase · 4,0 Übergabe · 4,45 Flug. Blase 9 Studs.
- Körper: Posen `T_*`, `DREHUNG`/`SCHRITTE` in `PusteFigur.lua` (Hüfte zuerst, dann Brust, Arme, Kopf verzögert), neue Werte `kipp` und `folg`.
- Kamera `KAMERA` ist auf den Wurfplatz abgestimmt (über Geländer 6 vor der Figur und an der Laterne vorbei). Nach Umbau des Wurfplatzes neu prüfen.
- Texturen + Ton: `UI/tornado_bauen.py` → `UI/tornado/` (Ton jetzt `UI/spezialton.py`, Asset 102341710212129). Vorschau `UI/tornado/vorschau.mp4`.
- Testen (nur Studio): Attribut `TestTornado` am Spieler auf dem **Server** (true = immer, false = nie). Rucksack voll? Vorübergehendes Server-Skript, das `R.Pusten.OnServerInvoke` durch eine feste Antwort ersetzt: Wurf läuft komplett, nichts wird gespeichert (danach löschen).
- Studio-Videoaufnahme filtert Rauschen (Wind) aus dem Ton, echte Lautstärke über `Sound.PlaybackLoudness` messen.
- Gemessen am PC: 60 Bilder/s, längstes Bild 23 ms, keine Reste, keine Fehler. Nicht getestet: zwei echte Spieler, R6, Handy, Wurf über den echten Server-Weg (Rucksack war voll).

## DIVINE BREATH: seltenste Spezialanimation (22.12.2026)
- **0,1 %** (`D.DIVINE_CHANCE = 0.001`), erster Eintrag im gemeinsamen Wurf (danach COSMIC, TORNADO, OVERCHARGE), nie zwei zugleich. `spezial = "divine"`. Rein optisch.
- `ReplicatedStorage/Divine.lua`: `W.eigen(o)` (Kamera, Farben, HUD aus, andere Töne leise, Anzeige), `W.neu(o)` (Mitspieler), `W.haut(blase)` = Goldhaut (Ordner `Goldhaut`, bleibt bis zum Ende der Blase, Attribut `Sicht` dimmt), `W.anzeige(warten)` = Schriftzug „DIVINE BREATH / 1 IN 1,000“. `viel` = Menge: eigen 1 / Handy 0,65 / Mitspieler 0,7 / Mitspieler am Handy 0,45.
- Zeiten (`T`, Posen und Tonspur gehören zusammen): 0,5 goldene Blase platzt · 0,6 Portal · 1,4 Schweben · 2,2 Flügel (2,86 offen) · 3,1 Atem · 4,0 / 4,27 / 4,55 drei Impulse · 4,92 Flügel zerfallen · 5,78 Landung · 6,0 Übergabe · 6,45 Flug. Blase 10,5 Studs.
- Flügel: `GLIED` (3 Knochen), `OFFEN`/`HEBEN`/`ZURUECK` (Stellung über die Zeit), 39 Federn je Seite in 3 Reihen, äußere Federn reagieren verzögert (`LAG`).
- Körper: Posen `D_*` in `PusteFigur.lua`, neuer Wert `flug` (Schweben samt Füßen), `figur.hub` = aktuelle Höhe (nur R15).
- Kamera `KAMERA` ist auf den Wurfplatz abgestimmt (Geländer, Laternen). Nach Umbau des Wurfplatzes neu prüfen.
- Kein `CanvasGroup` für Ein-/Ausblenden (GroupTransparency griff in Studio nicht): Deckkraft einzeln setzen, Auflösen über einen schmaler werdenden Rahmen mit `ClipsDescendants`.
- Texturen + Ton: `UI/divine_bauen.py` → `UI/divine/` (Ton-Asset 81037237960225). Vorschau `UI/divine/vorschau.mp4`.
- Testen (nur Studio): Attribut `TestDivine` am Spieler auf dem **Server** (true = immer, false = nie). Voller Rucksack: siehe BUBBLE TORNADO.
- Gemessen am PC: 60 Bilder/s, längstes Bild 40 ms, keine Reste, keine Fehler; 4 Mio. simulierte Würfe: 0,102 %. Nicht getestet: zwei echte Spieler, R6, Handy, Wurf über den echten Server-Weg (Rucksack war voll).

## Neue Oberfläche + Robux-Shop (22.12.2026, Stil nach TikTok-Video des Users)
- **Bausteine:** `ReplicatedStorage/NeuUI.lua` (`N.fenster{}`, `N.knopf`, `N.hudKnopf`, `N.zeile`, `N.flaeche`, `N.liste`, `N.tabs`, `N.balken`; Farben `N.FARBE`, `N.SELTEN`). Neue Fenster IMMER damit bauen; es ist immer nur ein Fenster offen. Symbole weiter mit `U.icon("Name")`, neuer Atlas `UI/neu_icons.py`.
- **HUD:** unten links Pustkraft/Stufe/Geld (`HudLinks`), links Täglich + Shop + Tiere/Seifen/Index (`SeitenLeiste`, im Flug durch die Biom-Liste ersetzt), oben rechts Optionen + Boost-Uhren. Alles über `N.hudSkala()`.
- **Shop:** `ShopDaten.lua` (Preise, `id = 0` = Knopf zeigt „Bald!“), `Shop.server.lua` (ProcessReceipt, Pässe, Boosts, Tagesbelohnung), `ShopFenster.client.lua` (Shop, Chancen, Belohnung).
- Regeln: Pass + Trank addieren (x2 + x2 = x3). Pässe werden nie gespeichert, sondern bei Roblox abgefragt. Auto-Training trainiert überall mit halbem Tempo. Verpasste Tage setzen die Serie nicht zurück, Tageswechsel 0:00 UTC. Boosts laufen nur beim Spielen.
- **Stärke-Pakete (23.12.2026, Seite „Stärke“):** Schub klein/groß/mega = +10/20/40 % der jetzigen Pustkraft (bis 30.12. +10/50/150 %, damit kam man von Welt 6 direkt in Welt 12), mindestens +10/+40/+100; 39/119/249 Robux. Rechnung `S.staerkePaket` + `D.stufeFuer` (ganze Stufen, aufgerundet), nie weniger als beim Klick angezeigt; ein Rebirth setzt sie zurück. Artikel am 23.12.2026 angelegt (3750621363 / 3750621380 / 3750621400, Bilder `UI/staerke_kaufbilder.py`). Getestet mit `TestKauf`, nicht mit echtem Kauf.
- **Pflicht:** Chancen in % vor jedem Kauf mit Glück; bei `ZufallGesperrt` (PolicyService) sind Glücks-Artikel und Geldpakete gesperrt.
- **Pässe + Artikel angelegt (22.12.2026):** alle 5 + 7, IDs in `ShopDaten.lua`, Name/Preis per `GetProductInfoAsync` geprüft; Kaufbilder in `UI/kauf/`. Testkauf in Studio vom User bestätigt (22.12.2026). **Offen:** veröffentlichen (macht der User). Preis ändern = bei Roblox UND in `ShopDaten.lua`. Als Besitzer gehören dem User alle Pässe automatisch: zum Testen `Pass_*` am Server auf false setzen (die 30-s-Abfrage setzt es zurück).
- **Test in Studio:** Server-Attribut `TestKauf` am Spieler = Artikel-Schlüssel (z. B. `SuperPuster`), Pässe per Attribut `Pass_Geld` usw.
- **Fallen:** Knöpfe beim Drücken nie kleiner als 1 skalieren (Klick am Rand geht verloren). Assistant darf Spielstände nur lesen (`universe-datastores.objects:update` aus): VOR Tests daran denken, dass Teständerungen gespeichert bleiben. Sicherung vom 22.12. liegt in `ServerStorage.TestSicherung` (JSON), nach Klärung löschen.
- **Skripte einspielen (neuer Weg):** `python UI/skriptpaket.py <Skripte>` packt sie als StringValues in `skriptpaket.rbxm` → per `open_cloud_invoke` PATCH auf Asset 120205719541993 hochladen → in Studio (Edit) `InsertService:LoadAsset`, Prüfsumme + `loadstring` prüfen, `Source` setzen, Modell zerstören.

## Fluganimationen (Flug*.lua) – Stand 2026-12-22, getestet, Place-Version 149
- Bahn/Weite/Dauer unverändert (`FlugDaten.bahn`); alles andere ist nur Darstellung. Ablauf + Zustände: Kopf von `FlugRegler.lua`. Stellschrauben (Kamera, Schweiflänge, Wabern, Lautstärke): `FlugDaten.lua`.
- Module: FlugRegler (Zustände, Ablösen, Verformung, LOD, Aufräumen, eine gemeinsame Schleife), FlugTeile (Bilder/Bänder/Blitze), FlugHaut (Normal + Overcharge), FlugNormal/Overcharge/Tornado/Cosmic/Divine, FlugKamera, FlugTon. Töne: `UI/flugton.py` → 120859936446745 (Schleifen), 116650852451329 (Einzeltöne).
- Eingebaut in Client (`pusteAnimation`, `sequenz`), `Buehne.eigen`, `Divine.eigen`, `PusteFiguren`; Server schickt bei `PusteZeigen` zusätzlich Weite, Drift, Dauer.
- Testmenü nur in Studio: `FlugTest.client.lua` (Knopf „Flug-Test“ oben rechts). `_G` der Spielskripte ist für execute_luau nicht sichtbar: Knöpfe per `user_mouse_input` instance_path drücken. Videoaufnahme endet nach 30 s.
- Gemeinsamer Abschuss: `FlugAbschuss.lua` (Energie, Druckwelle, Ringe, Startschweif, Strömungen), `FlugSinne.lua` (nur eigener Spieler: Tempolinien, Farbstimmung, Umgebung leiser), Töne `UI/abschusston.py` → 84975882088472 (alle Flugtöne freigegeben).
- Zeitpunkt des Abschusses = `lauf.abschuss` (Normal) bzw. `T.flug` (Spezial). Beide müssen zu `mitAbschuss(...)` in `PusteFigur.lua` passen: Overcharge 3.95, Tornado 4.75, Cosmic 5.75, Divine 6.75. `FlugRegler` bekommt `ab = los =` diesen Zeitpunkt; mit einem früheren `ab` springt die Kamera schon vor dem Abschuss in die Flugstellung.
- Stärke je Blase: `druck` (Zusammendrücken) und `wucht` in `FlugDaten.lua`. Impulse rufen `r:entladen(x)` auf, Kamera/Tempolinien/Wind reagieren darauf.
- Eine Kamera (`FlugKamera`) vom letzten Pusten bis zur Landung, übergeben als `regler.kameraBild`. Anzeigen kommen erst nach der Landung zurück (`flugAnzeigen`).
- Test ohne Klicken: Attribut `FlugTest` am Spieler = `divine ganz 0.25 900 <Zähler>` (Blase, ganz/flug, Zeitlupe, Weite). Zähler ändern statt erst nil setzen, sonst startet es doppelt und bricht ab; läuft noch ein Test, bricht der neue Start ihn nur ab.
- Getestet: alle 5 Blasen volle Sequenz in 1× und 0,25×, 20 Bilder/s, kurze Flüge (90–150), ruhige Kamera + weniger Blitze, Mitspieler-Ansicht (nachgestellt), Tod beim Aufladen. OFFEN: echtes Handy, zwei echte Spieler.

## Tierenthüllung (PetReveal*.lua) – Stand 2026-12-22, getestet, Place-Version 161
- Ersetzt die alte Enthüllung im Client komplett. Puste- und Fluganimation, Chancen, Werte, Größen und Belohnung unverändert (Tier vergibt weiter nur der Server beim Pusten, genau einmal; die Enthüllung ist reine Anzeige).
- Module in ReplicatedStorage: `PetRevealController` (Ablauf, eine Zeitachse `tau`, Zustände FLIGHT_END … FINISHED), `PetRevealConfig` (ALLE Stellschrauben: Zeiten je Seltenheit `STUFEN`, Größe `KOERPER`, `PERSON` je Tier, Augenpunkte `AUGEN`, `SCHWEBT`), `PetAnimationController` (Gelenke, Federn, Lider, Atmung), `PetPersonalityController`, `PetRarityEffects`, `PetSizeEffects`, `PetRevealCamera` (Federn, Abstand aus Tiergröße + Bildformat), `PetRevealSound`, `PetRevealUI`, `PetRevealCleanup` (räumt Deko im Blickfeld weich weg und zurück).
- Seltenheit = Licht/Portal/Spannung/Musik, Größe = Gewicht/Kamera/Landung/Wellen. Höchste Seltenheit ist Mythisch = schwarze Blase + Riesen-Silhouette + Portal. Größen: klein (Variation < 0,9), normal, gross, riesig, gewaltig (RIESIG mit Variation > 1,07); Aufdruck nur GROSS/RIESIG. Kein Gewicht anzeigen, das gibt es im Spiel nicht.
- 1. Klick = vorspulen, 2. Klick auf der Karte = beenden. „Schnelle Enthüllung“ kürzt nur bekannte gewöhnliche/ungewöhnliche Tiere. Ruhige Kamera / weniger Blitze werden beachtet.
- Töne: `UI/enthuellungston.py` → Asset 77090328491336 (30 Plätze à 5 s + Schleife), freigegeben. Die 28-MB-wav liegt nur lokal.
- **Furz-Falle (22.12.2026):** Schnarrende Töne um 60–120 Hz mit 15–70 Hz Flattern klingen wie ein Furz, erst recht tiefer abgespielt. `bruell`, `ruf`, `dehnen`, `beule` deshalb glatt neu gebaut (Horn + Wind, Flöte, Luftzug, heller Plopp); Tierrufe laufen nie langsamer als 0,85. Place-Version nach dieser Änderung gespeichert, NICHT veröffentlicht.
- **Test (nur Studio):** Knopf „Tier-Test“ oder Attribut `RevealTest` am Spieler (Client) = `Karakal Episch gross wild 0.25 nur 1500 <Zähler>` (Tier, Seltenheit, klein|normal|gross|riesig|gewaltig, Persönlichkeit oder -, Tempo, nur|folge|schnell, Weite). Ergebnis in `RevealMessung`: längstes Bild, größter Kamerasprung, Lage im Bild je Abschnitt (`!!` = ragt kurz hinaus). Ändert keinen Spielstand.
- **Rig fehlt:** Blütenhirsch, Rosenpfau, Frühlingseinhorn (ein Mesh), Karakal, Panzerskorpion, Sphinxkatze (nur nach Farbe getrennt) bewegen sich als ganzer Körper + Lider. Für Kopf/Beine/Schweif einzeln müssten die Meshes in Blender in Gelenkteile getrennt und neu hochgeladen werden.
- **Falle:** `zonenFrame.Visible = false` löste verzögert aus und holte die Seitenknöpfe mitten in die Enthüllung zurück. Seitenknöpfe kommen jetzt nur über `anzeigen` zurück.
- **Falle:** Nach `regler:landen()` ist `nabe` weg; `FlugRegler:ort` muss die Haut trotzdem mitführen (sonst bleibt die Blase stehen, wenn sie sich dehnt).
- Getestet: 30 Kombinationen Seltenheit × Größe, alle 42 Tiere, 5 Blasenarten als echter Wurf, Überspringen, Handy hoch/quer (simuliert), ruhige Kamera, ca. 15 Bilder/s. OFFEN: echtes Handy, zwei echte Spieler, Töne mit Kopfhörern abhören.

## Alle 42 Pets neu nach Konzeptblatt (22.12.2026)
- Alle 42 Arten neu gebaut, Teile einzeln beweglich, AssetIds in `Blender/BubbleSafari/Pets/glieder_ids.json`; Übersicht `Blender/BubbleSafari/Pets/uebersicht_alle_pets.png`, Werte in `Blender/README.md`.
- **Modell ändern:** Build-Skript `-- Renders all` → `pet_roblox_export.py ... --glieder` (absoluter Zielpfad!) → PATCH auf dieselbe AssetId → `pet_glieder_lua.py` → `PetGlieder.lua` im Edit-Modus ausführen. Wurde nur ein Tier neu hochgeladen: dort Attribut `Stand` löschen; bei allen: `STAND` in `PetGlieder_vorlage.lua` erhöhen. Vorher prüfen, dass `LoadAsset` wirklich neue MeshIds liefert (Zwischenspeicher).
- **Skripte nach Studio:** `python skriptpaket.py <Pfade>` in `UI/`, PATCH auf Paket 120205719541993, im Edit-Modus laden, Prüfsumme vergleichen, `Source` setzen (`PetGlieder` per `loadstring`).
- **Falle schwarze Löcher:** Roblox zeichnet nur Vorderseiten. Der erste Export ließ sichtbare Flächen weg (leicht verdrehte Vierecke, Messpunkt lag unter der Oberfläche). Jetzt prüft `nur_sichtbare` Dreiecke und dreht falsche Flächen um. Vor jedem Upload `pet_fbx_ansicht.py` ansehen (zeigt das FBX wie Roblox).
- Frische Uploads: Farbtexturen fehlen in den ersten Minuten („No asset content representation“), danach da.
- Geprüft: alle 42 im Playtest sichtbar und in Bewegung, Enthüllung Wurzelgeistelch, Nebelschlange, Karakal, 60 FPS, keine Skriptfehler. Place-Version 165 gespeichert, NICHT veröffentlicht.
- **Zweite Runde (22.12.2026):** Blütenhirsch, Eisrentier, Kristalldrache, Schneeeule neu gebaut, unter gleicher AssetId hochgeladen, `K.AUGEN` für die vier neu gemessen. Geprüft: Aussehen vorn/hinten, Idle-Bewegung, Enthüllung Hirsch + Drache. Place-Version 166 gespeichert, NICHT veröffentlicht.
- Testfallen: Studio-Fenster minimiert → 3D-Welt bleibt schwarz, nur UI sichtbar (Fenster wiederherstellen). Fertige Glieder-Modelle nicht nachträglich mit `ScaleTo` skalieren → Teile fliegen auseinander. Skriptpaket enthält StringValues, keine Skripte.

## Trainingsgerät in 10 Stufen (22.12.2026)
- **Idee:** ins Horn pusten → Blase hebt Gewichte im Glasrohr → Stufe auf = Glocke läutet. Ersetzt die 4 Riesen-Blasebälge. Im Code/Spielstand heißt es weiter `Blasebalg`/`D.Blasebaelge` (Index = Stufe, Reihenfolge nie ändern; alte Stände 1–3 bleiben gültig).
- **Stufen (Preis / XP pro Pusten):** Holz 0/2, Kupfer 2,5K/8, Pilz 60K/20, Eis 500K/35, König 8M/55, Lava 120M/80, Kristall 2,5B/110, Overcharge 60B/150, Cosmic 1,5T/200, Divine 40T/260 (seit 31.12.2026, siehe „Balance“).
- **Modell:** `Blender/BubbleSafari/Trainingsgeraet/trainingsgeraet_build.py -- alle export` → FBX (Modell 109978100956257), Palette (Bild 126730580086288) und `ReplicatedStorage/TrainingsDaten.lua` (Maße, erzeugt, nicht von Hand ändern). Neues FBX per PATCH auf dieselbe AssetId.
- **Einbau (Edit-Modus):** `Map.lua` baut nur den Ordner, DANACH `Bauen/TrainingBauen.lua`: legt `ReplicatedStorage.TrainingsModelle` (Stufe1..10) und die Plätze `Maschine1..4` (nur `TrainKreis` + Attribute `Nutzer`/`Stufe`) an.
- **Client:** `TrainingsGeraet.lua` baut + bewegt ein Gerät (Glas, Blase, Anzeige-Felder und Kollision sind eigene Teile), `TrainingsPlatz.client.lua` wählt die Stufe (frei = eigene, besetzt = die des Nutzers), stellt die eigene Figur vors Horn und lässt alle Trainierenden pusten.
- **Töne:** `UI/trainingston.py` → `UI/training/training.ogg` = Audio 75523653079876 (4 Plätze à 3 s: pusten, glocke, feld, aufwerten).
- Trainingsleiste sitzt jetzt immer über dem Rucksack (vorher lag sie bei 2 Reihen darauf).
- Geprüft im Playtest: alle 10 Stufen, keine Überlappung der Nachbarn (8/3/9/10), Training + XP, Glocke, Aufwert-Effekt (nur lokal ausgelöst), Konsole ohne Skriptfehler. NICHT geprüft: echter Kauf am Schild (Server-Ablauf unverändert), zweiter Spieler, echtes Handy. Place-Version 168 gespeichert, NICHT veröffentlicht.

## Geräteladen + Verkaufen im Tiere-Fenster (22.12.2026)
- **Geräteladen** ersetzt den Verkaufsstand am Platz (−34, 0, −78): `Hub/GeraeteStand`. Konzept `Konzepte/shop-geraeteladen.webp`, Bau `Blender/_Skripte/voxelladen_geraete.py` → Modell 131926832443996, Palette 128098073799435. Aufstellen im Edit-Modus: `Bauen/GeraeteLadenBauen.lua` NACH `Map.lua`.
- **Kaufen nur noch dort:** `GeraeteLaden.client.lua` (eigene ScreenGui `GeraeteUI`, 3D-Bühne + 10 Karten), Remote `GeraetKaufen(i)`; der Server nimmt nur die nächste Stufe an. Das `AufwertenSchild` am Trainingsplatz ist seit 29.12.2026 ganz weg (Userwunsch: Geräte verbessert man im Laden); der Hinweis „Neues Gerät!“ erscheint nur noch über dem Laden.
- `TrainingsGeraet.schaustueck(stufe)` = stilles Modell für Laden-Podest und Kauffenster (Pivot unten Mitte, Attribute `Hoehe`/`Breite`).
- `LadenAnimation.client.lua` → `geraeteLaden`: Horn pustet alle 4 s eine Blase, Glocke, Zahnräder, Podest mit dem nächsten kaufbaren Gerät.
- **Verkaufen:** Fenster `MeineTiere` hat zwei Reiter (`Inhalt.Seite1`/`Seite2`). Rucksack voll → „!“ am Tiere-Knopf, und der Knopf öffnet gleich „Verkaufen“.
- Geprüft im Playtest: Laden vorne/hinten, Kauf Stufe 3→4, Server lehnt Überspringen/Unsinn ab, Reiter, Schloss, „Sicher?“, „!“ bei vollem Rucksack, Wegweiser. Nicht geprüft: Handy, echter Verkauf, zweiter Spieler.
- Test-Hilfe nur in Studio: Spieler-Attribut `DevGeraet` (Server) setzt die Gerätestufe.
- Falle: Die erste Palette (134926063524239, mit leeren schwarzen Feldern) blieb am Modell grau/schwarz, obwohl sie als UI-Bild lud. Zweiter Upload ohne schwarze Felder ging sofort. Studio merkt sich Fehlschläge bis zum Neustart des Playtests.

## Mutationen (22.12.2026: für alle 42 Tiere im Spiel, Place-Version 179, nicht veröffentlicht)
- **Regeln:** Gold x2 (1/8), Frost x3 (1/25), Blitz x4 (1/60), Lava x5 (1/150), Galaxie x7 (1/400), Regenbogen x10 (1/1000). Eigener Wurf je Fang, multipliziert mit GROSS/RIESIG. Glück hebt die Chancen (Glück^0,25, höchstens x2 = `D.mutationsChancen`). Allererstes Tier und Tag-7-Tier bleiben normal. Werte in `D.Materialien` (Index = `tier.material`, Reihenfolge nie ändern); Anzeigename `D.tierName(tier)`.
- **Bilder:** `ReplicatedStorage/MutationsBilder.lua` (252 Bild-IDs). Seine 42 Kinder = SurfaceAppearance-Vorlagen für Regenbogen, gebaut mit `Bauen/MutationsVorlagen.lua`.
- **Neues Tier:** 6 Paletten mit `MutationFarben.lua` erzeugen + hochladen, IDs in `MutationsBilder.lua`, Vorlage bauen. Ohne Eintrag behält das Tier seine normalen Farben.
- **Falle TexturePack:** Jede neue SurfaceAppearance löst einen Upload mit Limit (~15 auf einmal) aus („Failed to upload TexturePack“). Immer einzeln mit ~8 s Pause anlegen und bei Fehler bis zur genannten Zeit warten, sonst fehlt das Bild im Spiel. `MutationsVorlagen.lua` macht das.
- **Falle frische Bilder:** Roblox bereitet ein Bild erst beim ersten Abruf auf („No asset content representation found“) → alle einmal im Spiel zeigen, einige Minuten warten, neu starten.
- **Ablauf:** `TierModelle.bauen` → `Mutation.anwenden` (Palette, Teilchen, Licht, Attribut `Mutation`). Regenbogen wandert per `MutationsFarben.client.lua` (Tag `Regenbogen`, bis 140 Studs, 15×/s; in Fenstern steht er still). Enthüllung: Stempel in `PetRevealUI`, Effekt „mutation“ in `PetRevealController`, Lidfarben `LID` in `PetAnimationController`. Zeichen `N.mutPille`. Gesammelt in `d.IndexMutationen[art]["5"]`.
- **Test (nur Studio):** Server-Attribut `TestStand` = Tierart → sichert den Spielstand, schaltet das Speichern AB und füllt den Rucksack mit allen Mutationen (echter Stand bleibt). `TestMutation` 1–7 (Server: echter Fang; Client: Tier-Test).
- Aussehen: `Bauen/MutationFarben.lua` färbt die 8×8-Palette eines Tiers um (nach Helligkeits-Rang), `ReplicatedStorage/Mutation.lua` = Teilchen/Licht + Regenbogen-Farben, `Bauen/MutationProbe.lua` = Testreihe im Edit-Modus. Vergleichsbild: `UI/mutationen_vergleich.png`.
- Regenbogen läuft über `SurfaceAppearance` (AlphaMode Overlay): `SurfaceAppearance.Color` = Hauptfarbe, `MeshPart.Color` = Zweitfarbe an den hellen Stellen. `MeshPart.Color` allein wirkt bei Texturen mit Durchsicht NICHT. Klappt auch im ViewportFrame.
- Hochladen aus Luau geht: `AssetService:CreatePlatformContentAsync(editableImage, Enum.AssetType.Image, {Name=...})`. EditableImage im laufenden Spiel ist gesperrt → Paletten vorher hochladen.
- Testbilder im Edit-Modus: Teilchen laufen nur, wenn die Kamera sie sieht → vor jeder Aufnahme ~3 s warten, nur ein Bild pro Pause.

## Blumenwiese neu: Bauernhof-Fassung (Place-Version 183, vom User NICHT gewünscht, liegt im Lager)
- Drei Orte statt gleichförmiger Schlucht: Bauernhof (z 64–235), Sonnenblumenfeld (235–400), Kirschsee (400–600, ab 550 erste Pilze). Hängebrücke z 236, Felsbogen z 400. Nur z 64–600 neu; Eingang z 0–64 und andere Welten wie vorher. Andere Welten erst umbauen, wenn der Stil gefällt.
- `Bauen/WieseNeu.lua` baut neu (nach Map.lua; legt alles erst ins Lager, darf mehrfach laufen), `Bauen/WieseWechsel.lua` schaltet um: Quelltext per `loadstring` mit `"alt"` oder `"neu"` im Edit-Modus aufrufen. Unbenutzte Fassung liegt unverändert in `ServerStorage.WieseLager` (Attribute `WieseFassung`, `WieseHeim`). Hin und zurück geprüft (alt 30.371 Teile, neu 31.602). **`WieseLager` nicht löschen**, solange nicht entschieden ist.
- Landschaft = Höhen auf 8er-Raster (`PROFIL` je Ort und Seite, `ENGE` = Engstellen), zu Rechtecken zusammengefasst; für weitere Welten wiederverwendbar. Regel: |x| < 36 zwischen y 6 und 50 frei halten (Flug + Kamera).
- `WeltBewegung.client.lua` dreht Modelle mit Tag `WeltDreh` (Windmühlenflügel). Neue Wasserfälle müssen direkt in `Map.Gelaende` liegen (LadenAnimation).
- Falle: Roblox-Teile sind höchstens 2048 lang – die Hochebene „z 48–2400“ lag deshalb real bei z 200–2248. Sonnenblumen schauen nach −Z; positive Drehung = nach −X.
- Test: Testflug 590 weit, 60 fps, 0 Fehler. Danach nur winzige Höhenversätze gegen Flimmern, kein neuer Playtest.

## Gemalter Boden der Blumenwiese (Probe, 22.12.2026, Place-Version 185, eingesetzt)
- User meinte mit „Design der Welten“ den **Boden**, nicht die Umgebung. Wahl: Abwechslung beim Fliegen, alte Umgebung behalten.
- `Texturen/wiese_boden.py` malt ein Bild über 100×600 (1 Pixel = 0,5 Einheiten, 6 PNGs à 1000 px) + `maske.txt`: Erdweg, Blumenteppich (z 118–262), Bach quert z 268–322, Steinweg ab 338, Klee vor dem Pilzwald. `Bauen/WieseBoden.lua` = 6 Bodenteile mit Decal (Teil um 180° gedreht) + Pflanzen passend zur Maske.
- Umschalten: `Bauen/WieseWechsel.lua` mit `"alt"`, `"boden"` oder `"neu"`; `WieseFassung` ist jetzt eine Liste (`"alt boden"`). Alle Richtungen geprüft (alt wieder 30.371 Teile). `ServerStorage.WieseLager` nicht löschen.
- Mit Decals statt gekachelter Textur waren an den Bildgrenzen keine Nähte zu sehen. Bodenbilder nicht zu hell malen, das Spiel-Licht überstrahlt (Sand).
- Test: Testflug 590 weit, 60 fps, 0 Fehler. Übrige Welten: siehe nächster Abschnitt. Offen: Bach steht still.

## Gemalte Böden Pilzwald bis Kristallhöhle (22.12.2026, Place-Version 187, eingesetzt)
- `Texturen/welten_boden.py` malt z 500–6620 (61 Bilder `b_06..b_66.png`, 600 px je 100 Einheiten; `ids.json` = Asset-IDs, `belegung.txt` = Standorte der Deko, damit Wasser und Wege darauf Rücksicht nehmen). Der letzte Wiesen-Teil blendet in den Pilzwald über.
- Einbau: `Bauen/WeltenBoden.lua` (nach `Map.lua` und `WieseBoden.lua`), Umschalten: `Bauen/BodenWechsel.lua` mit `"gemalt"` oder `"alt"`. Alter Boden liegt in `ServerStorage.BodenLager`, nicht löschen. Wiese getrennt über `WieseWechsel.lua`.
- Geprüft: alt ↔ gemalt (alt wieder genau 30.541 Teile, gemalt 30.419), Testflug bis z 6375 mit 60 fps, 0 Fehler. Das fehlende Brett im Sumpf-Steg (z ~1798) ist Absicht. Offen: Wasser steht still.

## Höchstens zwei Designs je Welt (22.12.2026, ersetzt die 3-5 Abschnitte)
- Wunsch des Users: höchstens 2 Designs je Welt mit weichem Übergang, weil die Welten später kürzer werden, wenn mehr dazukommen. Grenzen (z): Pilzwald Waldweg/Feenringe ~900-1000, Sumpf See/Tempel ~2075, Wüste Dünen/Tempelstraße ~3020, Schnee Felsen/Eissee ~4265, Kristallhöhle Fluss/Schatz ~5990.
- `welten_boden.py`: Weltgrenzen in 6 Stufen über ~80 überblendet. `welten_seiten.py`: `DESIGNS` (Beginn, Malfunktion, Breite der Blende) malt jedes Design ganz und mischt; `DECKE` für die Oberseiten. Zum Kürzen der Welten: diese Listen und die z-Werte in beiden Skripten anpassen.
- Bild-Ids der alten Fassung mit 3-5 Abschnitten: `Texturen/welten_boden/ids_5_abschnitte.json` (Bilder: Commit fe77c00).
- `WeltenBoden.lua` läuft nur bei `Boeden = alt`: erst `SeitenWechsel("alt")`, `BodenWechsel("alt")`, dann neu bauen, dann beide auf `"gemalt"`.
- Meldungen „No asset content representation found while do_not_fallback_to_baseline“ sind harmlos (alle 680 Bildflächen haben Status Success).
- **Geklärt, kein Spielfehler:** Leeres Bild (nur Himmel) bei Aufnahmen weit weg vom Start (z > ~3300) in den ersten ~35 s kommt von `screen_capture` selbst: Der Screenshot setzt die Zeichnung für ~20 s auf 0 Dreiecke zurück. Ohne Screenshot 0 leere Bilder (Flug ab Sekunde 4 und 35 s Standbild bei z 4300, je Bild `Stats.SceneTriangleCount`). Für Flugbilder: erst ~60 s nach Spielstart aufnehmen.

## Gemalte Seiten der Schlucht (22.12.2026, Place-Version 188, eingesetzt)
- `Texturen/welten_seiten.py` (~6 s) malt beide Seiten, z 0–6660, alle 3 Stufen, Abschnitte passend zum Boden. Je Seite und 200 Länge ein Bild (`l_NN`, `r_NN`, 204×168 Einheiten, abgewickelt: Decke, Kante, Wand je Stufe, mit 2 Einheiten Rand gegen Nähte), dazu `ende.png` (Drachentor am Schlucht-Ende), `ids.json`, `tropfen.txt`.
- Einbau: `Bauen/WeltenSeiten.lua` (nach `Map.lua`): 409 Teile, jeweils `Texture` mit Offset in das gemeinsame Bild. Umschalten: `Bauen/SeitenWechsel.lua` mit `"gemalt"` oder `"alt"`. Alte Teile in `ServerStorage.SeitenLager`, nicht löschen. Die hängenden Tropfen bleiben und wechseln nur die Farbe (`FarbeAlt`/`FarbeGemalt`).
- Bauernhof-Wiese (`WieseWechsel("neu")`) hat eigene Seiten: vorher `SeitenWechsel("alt")`, beide Skripte brechen sonst ab.
- Geprüft: alt ↔ gemalt mit gleichem Fingerabdruck (alt 30.419 Teile, gemalt 27.378), Testflug bis z 6375 mit 60 fps, 0 Fehler. Wände am Startplatz: siehe nächster Abschnitt.

## Gemalte Wände am Startplatz (23.12.2026, Place-Version 191, eingesetzt)
- `Texturen/start_seiten.py` nutzt die Malwerkzeuge aus `welten_seiten.py`: Stil der Blumenwiese + Türen + Steine mit Pfotenabdruck. Je Stufe ein durchgehender Streifen rund um den Platz (u, von innen links → rechts), 6 Bilder `s_0..5` (Aufbau wie bei der Schlucht), `ids.json`.
- Einbau `Bauen/StartSeiten.lua` (braucht `SeitenWechsel("gemalt")`), umschalten `Bauen/StartWechsel.lua` mit `"gemalt"`/`"alt"`. Unabhängig von `SeitenWechsel`. Alte Teile in `ServerStorage.StartLager`, nicht löschen. Wird `WeltenSeiten.lua` neu gebaut, danach auch `StartSeiten.lua` neu laufen lassen (die Stirnseiten der Schlucht-Stufen tragen ein `StartBild`).
- Geprüft: alt ↔ gemalt mit gleichem Fingerabdruck (alt 27.378 Teile, gemalt 27.054), Playtest 60 fps, 0 Fehler. Vorher/nachher: `Texturen/start_seiten/bilder/`.

## Welten 7–12, Landschaft (23.12.2026; 7–11 offen, 12 gesperrt)
- Vulkan z 6620, Gruselwald 7620, Gewitterberge 8620, Tiefsee-Graben 9620, Verwüstete Ruinen 10620, Void 11620–12620. Je 1000 lang, zwei Designs je Welt. 7–12 sind offen, Welt 12 seit 28.12.2026 (siehe „Welten 7–9 offen“ am Ende), 10 seit 26.12.2026 (siehe „Tiefsee-Pets + Welt 10 offen“), 11 seit 27.12.2026 (siehe „Ruinen-Pets + Welt 11 offen“), 12 wartet auf ihre Tiere.
- Bilder: `Texturen/neue_welten_boden.py` (z = 6620 + lokal), `neue_welten_seiten.py` (z = 6660 + lokal), `neue_himmel.py`; Ausgabe + `ids.json` in `Texturen/neue_welten/`. Modelle: `Blender/_Skripte/voxel_neue_welten.py -- <ausgabe> <welt>` (Label `G` = eigenes Neon-Teil `_G`); FBX in `Blender/BubbleSafari/NeueWelten/`.
- Einbau: `Bauen/NeueWelten.lua` (nach `Map.lua` + `WeltenSeiten.lua`, wiederholbar, ~2.540 Teile in `Map.NeueWelten`; Asset-Id je Welt in `WELTEN`, neue Id = Vorlage wird neu geladen). Ein-/Ausbauen: `Bauen/NeueWeltenWechsel.lua` mit `"an"`/`"aus"`; altes Ende (Drachentor) in `ServerStorage.WeltenEndeAlt`, nicht löschen. Vor `SeitenWechsel("alt")` erst `"aus"`.
- `WeltStimmung.client.lua`: Himmel, Licht, Teilchen, Sättigung je Welt nach Kamera-z (läuft nach allen Kamera-Skripten), schwebende Inseln/Quallen und Blitze über Tag `NeueWeltBewegt`. Bei z < 6620 alles wieder wie vorher. Himmel-Seite `Bk` zeigt in Flugrichtung +Z.
- Ansehen: Flug-Test → „NEUE WELTEN ANSEHEN“ (ab z 6500, 70 s). Geprüft: Flug bis z 12537 mit 60 fps, 0 Fehler, Himmel danach wieder normal, aus/an ohne Verlust. Nicht geprüft: Handy, zwei Spieler. Bild: `Texturen/neue_welten/bilder/alle_sechs.jpg`.
- Fallen: Studio-`screen_capture` mit Kameraposition zeigt den Himmel der vorherigen Welt (Kamera springt nur für ein Bild); `execute_luau` stellt am Ende `CameraType` zurück. Ein fehlgeschlagener Blender-Lauf lässt die alte FBX liegen: Upload nie blind anhängen.

## Alte Welten aufwerten, Probe Pilzwald (23.12.2026, eingesetzt)
- User findet die alten Welten neben 7–12 langweilig. Plan: je Welt eigener Himmel/Licht, Teilchen, große Hingucker; Blumenwiese bleibt hell, Kristallhöhle behält den Tageshimmel. Danach alte Welten kürzen.
- `Bauen/WeltPlus.lua` mit `"an"`/`"aus"`: baut `Map.WeltPlus.<Ort>` (Pilzwald: 8 Hingucker, 2 Hängebrücken, 132 kleine Leuchtdeko), 67 Bäume im Weg warten in `ServerStorage.WeltPlusLager` (nicht löschen). Weitere Welt = Eintrag in `WELTEN` + Modelle in `voxel_neue_welten.py` + Himmel in `neue_himmel.py` + Eintrag in `WeltStimmung.client.lua` mit `ordner` (ohne den Ordner bleibt der Tageshimmel).
- `WeltStimmung`: Tageslicht wird beim Spielstart gemerkt, laufende Übergänge werden abgebrochen, bei Kamerasprüngen sofort umgeschaltet.
- Geprüft: aus/an gleicher Fingerabdruck, Flüge und Enthüllung im Wald, ~60 fps, 0 Fehler. Lampen danach noch von 2,4 auf 1,2 gedimmt (nicht neu fotografiert).
- Falle Größe: Hingucker auf der Hochebene brauchen Fuß-Radius < |x| − 82, sonst hängen sie über die Schlucht (Vulkan-Fehler). `setze` in `NeueWelten.lua` nimmt auch Vector3 (Breite, Höhe, Tiefe).
- Falle Textur: frisch hochgeladene FBX-Texturen sind erst nach der Freigabe sichtbar (vorher grau); die laufende Sitzung merkt sich den Fehlschlag, also neu starten.

### Alle alten Welten aufgewertet (23.12.2026, eingesetzt)
- User fand die Pilzwald-Probe „perfekt“, danach gleiche Behandlung für Wiese (Regenbogen, Windmühlen drehen sich, Ballons, Baumhaus, Riesentulpen, Schmetterlinge), Sumpf (Tempel, Froschgötze, Hexenhütte, Weiden, Wurzelbögen), Wüste (Abendsonne, Sphinx, Pyramiden, Obelisk, Tempel, Felsbögen), Schnee (Polarlicht, Schneefall, Eisschloss, Lichtertannen, Schneemänner, Hütten, Eisbrücken), Kristall (Tageshimmel bleibt; Riesenkristalle, Geoden, Kristallbäume, schwebende Kristalle, Bögen).
- Modelle: `Blender/_Skripte/voxel_alte_welten.py` (läuft über `voxel_neue_welten.py -- <aus> <welt>`). Himmel: `neue_himmel.py`.
- `WeltPlus.lua`: `folge` stellt Hingucker im Wechsel links/rechts auf, rückt sie über die Modellbreite selbst weit genug von der Kante weg und räumt alte Bäume samt anhängender Teile ins Lager (622 Teile). `sperre` = alte Wahrzeichen. Laufende Teile tragen Tag `NeueWeltBewegt` mit `Bewegt` = Muehle/Falter/Insel.
- Geprüft: aus/an gleicher Fingerabdruck, Flug bis z 6475 mit 60 fps (max 26 ms), 0 Fehler, Enthüllung im Schnee lesbar, danach wieder Tageslicht. Offen: Handy, zwei Spieler.
- Falle Neon: helles Gelb wird im Spiel zitronengelb, Hellblau fast weiß. Neon-Farben kräftiger und dunkler wählen (Feuer 255,84,16).
- Falle Testbild: `execute_luau` setzt am Ende die Kamera kurz zurück, dadurch löst der Torblitz neu aus. Vor dem Foto einen zweiten Aufruf mit 3 s Warten machen.
- Kürzen: erledigt, siehe nächster Abschnitt.

## Wüste, Schnee, Kristallhöhle auf je 1000 gekürzt (23.12.2026, Place-Version 201, eingesetzt)
- **Neue z-Werte:** Wüste 2400–3400, Schnee 3400–4400, Kristall 4400–5400 (Boden bis 5420, Wände bis 5460), `D.TAL_ENDE` 5400. Welten 7–12 sind 1200 nach vorn gerückt: Vulkan 5420, Grusel 6420, Gewitter 7420, Tiefsee 8420, Ruinen 9420, Void 10420–11420. **Ältere z-Angaben in dieser Datei meinen die langen Welten.**
- Umschalten: `WeltPlus("aus")` → `Bauen/WeltenKuerzen.lua` mit `"kurz"`/`"lang"` → `WeltPlus("an")`. Herausgenommenes liegt in `ServerStorage.KuerzLager` (nicht löschen). `Map`-Attribut `Laengen` und Attribut `Kurz` an `ReplicatedStorage.Daten` steuern `Daten`, `WeltStimmung`, `FlugTest`, `WeltPlus`, `NeueWelten`. `BodenWechsel`, `SeitenWechsel`, `WeltenBoden`, `WeltenSeiten` brechen im kurzen Zustand ab: erst auf `"lang"`.
- Herausgeschnitten (alte Zählung, Beginn/Länge): 3256/200, 3658/200, 4448/200, 5232/400, 6142/200. `Texturen/welten_kuerzen.py` sucht die Stellen, an denen Boden und beide Wände am besten zusammenpassen, und legt eine pixelgenaue Naht. Nur 15 Bilder sind neu (`Texturen/kurz/`), weil alle Schnitte Vielfache von 200 sind.
- Wird das Bildskript mit anderen Schnitten neu gestartet, müssen `SCHNITT` und die Bildlisten in `WeltenKuerzen.lua` mit.
- Geprüft: kurz → lang auf jedes Teil genau gleich (29.590), Boden ohne Lücke bis 11420, Flug bis z 5345 mit 60 fps (max 25 ms), Himmel wechselt an jedem Tor, Enthüllung in der Kristallhöhle, Weltgrenzen auf dem Server, 0 Fehler. Nicht geprüft: Handy, zwei Spieler, Rundflug-Knopf „NEUE WELTEN ANSEHEN“ (nur Startwerte angepasst, Himmel dort geprüft).
- Balance: Schnee wird ab 3400 statt 3600 erreicht, Kristall ab 4400 statt 5000. Preise und Verdienst nicht angepasst.

## Tiere der Welten 7–12: Bild-Prompts (23.12.2026)
- `Konzepte/prompts_welten_7_12.py` erzeugt `Konzepte/prompts-welten-7-12/` (je Welt `prompt-*.txt` + `vorlage-*.png`, Stil-Vorbild, `ANLEITUNG.md` mit Tabelle aller 42 Tiere, Seltenheiten und Dateinamen). 7 Tiere pro Welt, ein Blatt pro Tier (kein eigenes Detailblatt).
- Mythisch = Boss aus `tiere-bosse-7-12.webp`. Neu dazu (Vorschlag, vom User noch nicht bestätigt): Laternen-Ratte, Blitz-Igel, Leucht-Krabbe, Tempel-Affe, Riss-Rochen. **Vulkan geändert (User, 23.12.2026):** Titan raus (sah aus wie der Salamander), Phönix = mythisch/Boss, Nashorn legendär, neu Magma-Raptor episch (`prompt-07-vulkan-magmaraptor.txt`, Einzelblatt; Tierart mein Vorschlag).
- **Tiefsee geändert (User, 26.12.2026):** Krake = mythisch/Boss, Anglerfisch raus, Panzerhai legendär, neu Stachel-Seedrache episch (Riesen-Seepferd, Pflaume/Orange; Tierart mein Vorschlag). Alle 7 gebaut und im Spiel (26.12.2026).
- Fertige Blätter erwartet als `Konzepte/ansichten-<tier>.webp`, danach Bau wie die ersten 42 Pets.

## Rebirth (23.12.2026)
- **Regeln (User):** 10 Rebirths, x2 bis x1024 Geld (Gesamtwert, nicht multipliziert). Nur Geld + Stärke (Stufe/XP) fangen neu an; Tiere, Seifen, Gerät, Plätze, Index bleiben. Überspringen mit Robux, jedes Mal teurer; beim Kauf bleiben auch Geld + Stärke.
- **Daten:** `D.REBIRTH` in `Daten.lua` (mult, preis, robux, farbe), Spielstand-Feld `Rebirth`, Attribut `Rebirth`. `S.geldFaktor` = Rebirth x Pass „x2 Geld“.
- **Preise** (seit 31.12.2026) 500M, 50B, 2,5T, 80T, 1,5Qa, 20Qa, 150Qa, 600Qa, 2Qi, 6Qi, siehe „Balance“.
- **Robux:** 49, 99, 149, 249, 349, 499, 699, 899, 1199, 1499. Je Rebirth ein eigener Entwicklerartikel; IDs in `REBIRTH_IDS` in `ShopDaten.lua` (am 23.12.2026 per Open Cloud angelegt, Bilder `UI/kauf/Rebirth*.png` aus `UI/rebirth_kaufbilder.py`).
- **Dateien:** Server.server.lua (Remote `Rebirth`, Schild über dem Kopf), Shop.server.lua (Kauf), `RebirthFenster.client.lua` (Knopf, Fenster, Feier; hört auf `RebirthFertig`).
- **Test:** erst `TestStand` setzen (Speichern aus), dann Server-Attribute `DevGeld`, `DevRebirth`, `TestKauf` = "Rebirth1" … "Rebirth10".
- Vorschlag Welten 7–12 per Rebirth freischalten: vom User noch nicht beantwortet, nicht gebaut.
- Nicht getestet: Handy, zwei Spieler, echter Robux-Kauf, Speichern eines echten Rebirths (Test lief ohne Speichern).

## Einstellung „Meine Tiere ausblenden“ (23.12.2026)
- Schlüssel `TiereAus` (Spieldaten.Einstellungen, `EINSTELLUNGEN` in Server.server.lua, Attribut `TiereAus` am LocalPlayer). Nur lokal, nur das eigene Gehege: die Wander-Schleife in Client.client.lua schiebt die Modelle 3000 Studs nach oben; Schild (MaxDistance) und PetIdle fallen dort von selbst weg. Server und Einkommen unberührt.
- Test-Klicks im Fenster per `instance_path` machen, x/y aus dem Screenshot treffen daneben.

## Vulkan-Pets (23.12.2026)
- Alle 7 Modelle in Blender gebaut (Details: `Blender/README.md`), seit 23.12.2026 mit Bewegung im Spiel (Place-Version 209, nicht veröffentlicht), seit der Öffnung fangbar. Reihenfolge: Lava-Salamander, Magma-Käfer (gewöhnlich), Flammenschlange (ungewöhnlich), Feuerwolf (selten), Magma-Raptor (episch), Obsidian-Nashorn (legendär), Phönix (mythisch/Boss, beim Import am größten).
- Daten standen bis zur Öffnung in `D.TierListeKommend` (Daten.lua, jetzt leer, für Welt 10–12 wieder nutzen): zählt nicht für Fangen und Index, erscheint in der Tierschau (Reihe „Vulkan (kommt)“, auch in allen Mutations-Bereichen) und im Tier-Test. Zum Öffnen Zeilen in `D.TierListe` verschieben + Biom in `D.Biome`. Größe je Tier: `mesh(...)` in TierModelle.lua.
- Bewegung (`PetIdle.client.lua`): Tabelle `EIGEN` = eigene Gesten je Art (liegestuetz, zangen, zischen, heulen, bruellen, pirschen, stampfen, hornstoss, schwingen). Neue Gelenknamen: `Zange*`, `Fuehler*`, `Flamme`, `Maehne`, `Tail2`, `LegM*` (6 Beine, Dreibeingang). Test in Studio: `workspace.TestGeste = "eigen"`.
- Lider-Fehler behoben (betraf ALLE Tiere): `GetExtentsSize` zählt die unsichtbare `Wurzel` mit (0,5 zu hoch) → in PetIdle `h - 0.5`. `pet_augen.py` misst nur noch die Figur (Vulkan-Dateien enthalten die Bühne) und kennt `lv_l`/`weiss`.
- Testvideo aufnehmen: Spielfigur in die Nähe der Kamera setzen, sonst bleibt das Bild leer; Kamera per `BindToRenderStep(…, 3000)` halten; ffmpeg mit `-map 0:v:0` (Aufnahmen enthalten ein zweites Vorschaubild).
- Mutationsfarben für alle 7 eingebaut (Place-Version 213, 294 Bilder/49 Vorlagen insgesamt), Bild: `UI/mutationen_vulkan.jpg`.
- Hochladen aus Luau: `CreatePlatformContentAsync` gibt `(ok, Content)` über pcall zurück, die ID steht in `content.Uri` (kein zweiter Rückgabewert). Paletten 6 gleichzeitig je Tier = wenige Sekunden.
- `MutationProbe.lua` im Edit-Modus: `require` merkt sich alte Fassungen → TierModelle, Daten, Mutation, MutationsBilder + `TierMeshes` als Klone in einen Hilfsordner legen und dort laden (danach löschen).

## Gruselwald-Pets (23.12.2026)
- 7 Modelle in Blender gebaut (Vorlagen `Konzepte/ansichten-*.webp`), seit 23.12.2026 mit Bewegung und Mutationsfarben im Spiel (Place-Version 217, nicht veröffentlicht), seit der Öffnung fangbar. Reihenfolge: Kürbis-Fledermaus, Laternen-Ratte (gewöhnlich), Geister-Eule (ungewöhnlich), Schattenwolf (selten), Fluch-Baumbär (episch), Geisterpferd (legendär), Skelett-Hirsch (mythisch/Boss).
- Umriss vorne/hinten/Seite in %: Kürbis-Fledermaus 91/92/90, Laternen-Ratte 89/88/93, Geister-Eule 90/90/90, Schattenwolf 83/86/90, Fluch-Baumbär 92/92/93, Geisterpferd 86/89/91, Skelett-Hirsch 89/89/91.
- Unter 90: Bei Wolf, Pferd und Ratte widersprechen sich Vorder- und Rückansicht der Vorlage (Schweif hinten bis zum Boden, vorne nicht gezeichnet; Rattenschwanz vorne gebogen, hinten gerade). Beim Hirsch passt die Vorlage, dort fehlt noch 1 Punkt.
- Größen und Lichtfarbe in `TierModelle.lua` (`mesh(...)`).
- Eigene Gesten (`EIGEN` in PetIdle): kichern, salto (nur im Flug), schwenken (Laterne), kopfdrehen, schnappen, trommeln, schmettern, aufbaeumen, maehneWerfen, beschwoeren. Neue Haltungswerte: `laterne`, `arme`, `innen`, `tritt`, `takt`. `fest = true` an einer Geste = läuft zu Ende, auch wenn das Tier losgeht.
- Farbiges PointLight mit Helligkeit 1,5 färbt das ganze Tier ein → `hell = 0.5`; `FLACKERT` in PetIdle lässt es flackern und bei Gesten (`P.flamm`) aufleuchten.
- Kürbis: Gesicht sitzt auf `Body`, nicht `Head` → Sonderfall in PetIdle, PetAnimationController und `pet_augen.py`.

## Gewitterberge-Pets (23.12.2026)
- 7 Modelle (Welt 9) mit Bewegung und Mutationsfarben im Spiel (nicht veröffentlicht), fangbar: Sturmfalke, Blitz-Igel (gewöhnlich), Donner-Widder (ungewöhnlich), Blitz-Panther (selten), Sturm-Stier (episch), Donnerdrache mit zwei Köpfen (legendär), Wolken-Greif (mythisch/Boss).
- Umriss vorne/hinten/Seite in %: Falke 90/88/91, Igel 89/90/95, Widder 94/95/96, Panther 93/90/93, Stier 94/93/95, Drache 84/86/88, Greif 88/89/90. Unter 90, weil sich Vorder- und Rückansicht der Vorlage widersprechen (Drache: nur 81 % gleich).
- **Flughaut:** `membran` in `Pets/_gewitter.py` = ein geschlossenes Stück über alle Finger. Die alte `flughaut` (`_grusel.py`) besteht aus Einzelplatten, die die Passform auseinanderzieht (Löcher). Finger mit `horn_haut` bauen, dann verformen sie sich mit.
- Eigene Gesten: sturzflug, spaehen, aufladen (`P.stachel`), rammen, anspringen, hoernerschwung, doppelbruellen, zanken, thronen.
- **Zwei Köpfe:** beim Export heißen `HeadL/JawL/HeadR/JawR` jetzt `Head/Jaw/Head2/Jaw2`. PetIdle hat dafür eigene Werte (`kg2, kn2, kr2, maul2`); `P.solo = 1` in einer Geste = Kopf 2 macht sie nicht nach. `K.AUGEN` hat dann 4 Augen (1–2 Head, 3–4 Head2).
- **TexturePack-Sperre:** Die genannte Uhrzeit ist immer „jetzt“. Alle 13 s neu versuchen hielt die Sperre über 20 min am Leben, nach einigen Minuten Ruhe ging es sofort. `MutationsVorlagen.lua` wartet jetzt immer länger und prüft über `SerializationService`, ob `TexturePackContent` eine Id hat (Attribut `Stopp` bricht ab).
- `CreatePlatformContentAsync` gibt den `Content` direkt als ersten Wert zurück (nicht `ok, Content`).
- `MutationsVorlagen.lua`: Attribut `Log` erscheint erst nach der ersten Vorlage und kann bei Upload-Limit noch leer sein. Fertig ist es erst, wenn alle Kinder da sind (jetzt 56). NICHT vorher speichern oder das Spiel starten, sonst bleiben Regenbogen-Tiere normal gefärbt.
- Zweimal derselbe Wert in `RevealTest` startet keinen zweiten Test (Attribut ändert sich nicht).
- Bilder: `UI/mutationen_gruselwald.jpg`, `UI/gruselwald_bewegung.mp4`.

## Welten 7–9 offen (23.12.2026, Place-Version 232, nicht veröffentlicht)
- Vulkan z 5400–6420 (22→29X, Basis 60K), Gruselwald 6420–7420 (29→37X, 400K), Gewitterberge 7420–8420 (37→46X, 2,5M); Index-Belohnung 2,5B / 25B / 250B. 63 Tiere. `D.TAL_ENDE` = Ende von Welt 9; `D.VERSATZ` hängt jetzt an `KRISTALL_ENDE`, nicht mehr an `TAL_ENDE`.
- **Rebirth-Preise:** mit den alten Preisen wären alle 10 laut Simulation nach etwa 1,5 h fertig gewesen. Neu rechnen: `python Werkzeuge/rebirth_simulation.py` (alte und neue Welten im Vergleich).
- **Weitere Welt öffnen (Checkliste):** Tiere in `D.TierListe`, `D.Biome`, `D.TAL_ENDE`, `D.IndexBelohnung`, `D.REBIRTH`; Symbol in `UI/biom_icons.py` + `UIStil` (Atlas 4, Asset 92795746369767) + `U.BIOM_ICON`; `BIOM_FARBE` in Client und Tierschau. Index-Reiter und Chancen-Knöpfe teilen sich die Breite selbst; bei mehr als 9 werden die Namen im Index sehr klein. Die Biom-Liste im Flug zeigt höchstens 6.
- `grosserText` ersetzt jetzt den vorigen Text (bei schnellem Flug lagen zwei Weltnamen übereinander).
- Geprüft: echte Würfe mit Landung und Enthüllung in allen drei Welten, 60 fps, 0 Fehler, Index, Regler, Chancen, Tierschau (Schilder). Nicht geprüft: Handy, zwei Spieler, Belohnung für volle Seite im Index.

## Nach dem Fang vor das Gehege (23.12.2026, Place-Version 235, nicht veröffentlicht)
- `nachFang(res)` in Client.client.lua läuft beim Ende der Enthüllung (Rückruf `zurueck`, auch nach Fehler): Pustelinie verlassen, Figur auf `D.vorGehege(Boden.Position)` (16 Studs vor dem Tor, Blick aufs Gehege), `Halten` mit dem neuen Tier. `kameraZurueck` stellt die Kamera jetzt hinter die Blickrichtung der Figur.
- Wurfdeck: an der Treppe links fehlte im Modell der Pfosten. `voxel_wurfdeck.py` baut beide Seiten gespiegelt, Asset 71315199541540; altes Teil liegt in `ServerStorage.WurfplatzAlt.Deck_Haupt_ohnePfosten`. Unsichtbare Geländer reichen bis x ±6,5.
- Geprüft: 3 echte Würfe (Drache RIESIG, Igel normal, zweiter Wurf direkt danach), 0 Fehler. RIESIGE Tiere (ca. 30 Studs) ragen durch den Torbogen. Nicht geprüft: Handy, zwei Spieler, Gehege 2–4 (dort nur freie Fläche gemessen).
- Shop-Ausbau und Event: `Konzepte/shop-erweiterung-plan.md` (nur Plan).

## Shop zum Scrollen, Glücks-Puster, Schatztruhe (23.12.2026)
- **Shop:** alle Abschnitte untereinander in einer Liste, Reiter springen zum Abschnitt (`shopZeichnen`, `springen` in `ShopFenster`). `karte` = breite Karte (Pässe, Boosts), `hoheKarte` = Mengen (Band, Strahlen, Menge, Knopf). Strahlenbild `71061019935447` aus `UI/strahlen.py`. Icons sind noch die alten, neue kommen von Finn.
- **Bänder** (`band` in `ShopDaten`): „Best“ nur für das Paket mit der größten Menge je Robux; bei Preisänderungen nachrechnen.
- **Glücks-Puster:** Legendär und Mythisch x3 für einen Wurf (`S.glueckPuster`), nicht x10 Glück wie im ersten Plan: Glück ist in den hinteren Welten ausgereizt und hätte dort nichts gebracht. Zähler `d.GlueckPuster`, Pause `d.GlueckPusterAus` (Pille oben rechts antippen). Nie beim ersten Fang; ein Super-Puster wird immer zuerst verbraucht.
- **Schatztruhe:** 7 Stunden Einkommen, mindestens 200.000.
- Puster1/3/10/25, GeldTruhe und die 5 Pass-Geschenke sind seit 23.12.2026 als Artikel bei Roblox angelegt (Bilder: `UI/kauf_bilder2.py`). Alle 30 Preise mit Roblox verglichen.
- Prompts für Design, Icons und Winterkugel: `Konzepte/prompts-shop/`.

## Shop-Look nach Finns Bildern + Verschenken (23.12.2026, ersetzt die Scroll-Liste von oben)
- **Vorlagen:** `Konzepte/shop-design/*.webp`. Icons daraus ausgeschnitten mit `UI/shop_icons.py` (+ `minind.py`, Ersatz für scipy) → Atlas 5 `106416398518845`, Atlas 6 `77476786070878` (`U.ATLAS`). Lila Hantel = umgefärbte blaue, weil im Original Blitze über den Rand laufen.
- **Fenster:** wieder eine Seite pro Reiter (`shopZeichnen`), `grund` (Strahlen vom Icon aus per ImageRect, Funken), `karte`, `hoheKarte`. Farben je Karte in `ShopDaten`. Bänder überall gleich: Blau / Orange / Regenbogen.
- **Verschenken:** Knopf in der Kopfzeile → Spielerauswahl (`waehlerZeigen`) → alle Kaufknöpfe gelten für `beschenkt`. Man selbst steht nur in Studio in der Liste (zum Testen). Mengen richten sich nach dem Beschenkten.
- **Ablauf Server:** `KaufStarten(key, anId)` → `d.GeschenkAn[key]` wird gespeichert, bevor der Dialog aufgeht → Beleg → Brief ins Postfach (DataStore `BubbleSafariGeschenke_v1`, Schlüssel `Geschenke_<UserId>`) → `abholen` beim Beschenkten, sofort oder beim nächsten Beitritt. Doppelt geht nicht: `"G" .. PurchaseId` steht in `d.Kaeufe`.
- **Pässe verschenken** geht bei Roblox nur über eigene Artikel: `PASS_GESCHENK_IDS` in `ShopDaten`. Geschenkter Pass = `d.PassGeschenkt[key]`. Hat der Beschenkte ihn schon, gibt es drei Stunden Einkommen.
- **Test:** `TestStand` setzen, dann Attribut `TestGeschenk` = Artikel-key (beschenkt sich selbst, ganzer Weg übers Postfach).
- **Offen:** mit zwei echten Spielern testen, Shop auf dem Handy ansehen.
- **Nachtrag (Wunsch von Finn):** Shop wieder zum Scrollen: alle Abschnitte untereinander, Reiter springen hin und folgen dem Scrollen (`reiterFaerben`). `CanvasPosition` zählt in echten Pixeln, also Abschnitt × `Skala.Scale`. **Super-Puster nicht mehr zu kaufen** (`alt = true` in `ShopDaten`), der Eintrag bleibt für offene Belege; vorhandene kann man noch aufbrauchen, nur dann steht er auch im Chancen-Fenster.
- **Pustkraft-Regler (Umbau):** Die Schiene zeigt nicht mehr die reine Kraft, sondern jede erreichbare Welt bekommt gleich viel Platz (`starts`/`ende`, `platzVon`, `kraftBei` in `Client`). Symbole darunter = Klick springt in die Mitte der Welt, ganz rechts = MAX (-1). Neue Welten kommen von selbst dazu. Fenster öffnet rechts neben der `SeitenLeiste`, damit Rebirth frei bleibt.
- **Winterkugel (in Arbeit):** Banner + Einzelteile von Finn in `Konzepte/winterkugel/`, freigestellt per `UI/winterkugel_teile.py` nach `UI/winterkugel/` (Banner, Kugel, KugelOffen, Wecker, Rahmen, RahmenBunt), noch nicht bei Roblox hochgeladen. Tier-Ideen neu, weil die alten doppelt waren: (Finn will BÖSE Tiere) Lebkuchen-Affe, Geschenk-Mimik, Krampus-Ziege, Zuckerstangen-Säbelzahn, Verfluchtes Frost-Mammut, Frost-Zerberus (Prompt `Konzepte/prompts-shop/4-winterkugel-tiere.txt`). Regeln: `Konzepte/shop-erweiterung-plan.md`.
- Winterkugel: exklusive Mutation (x12) verworfen, Wunsch Finn 23.12.2026.
- **Winterkugel-Tiere bestätigt (Finn, 23.12.2026):** alle 6 aus `Konzepte/winterkugel/tiere-uebersicht.webp`. Ansichten-Prompt (ein Chat, „next“ je Tier): `Konzepte/prompts-winterkugel/`. Änderungen gegenüber der Übersicht: Ziege dunkelrot, Säbelzahn mit sauberem Unterkiefer, Mammut mit klar angesetztem Bruchzahn, Krone vom Zerberus zerbrochen. Erwartete Dateien: `Konzepte/ansichten-{lebkuchenaffe,geschenkmimik,krampusziege,zuckersaebelzahn,frostmammut,frostzerberus}.webp`.

## Winterkugel fertig eingebaut (23.12.2026, ersetzt "in Arbeit" von oben)
- **Tiere:** Lebkuchenaffe, Geschenkmimik, Krampusziege, Zuckersaebelzahn, Frostmammut, Frostzerberus. Vorne/Seite 91–94 %, hinten 89,6–93 % (Ziege, Säbelzahn, Zerberus hinten knapp unter 90). **Keine Mutationen** (Wunsch Finn), immer Größe 1.
- **Daten:** `D.EventTiere` in `Daten` (Chance 40/27/18/10/4/1 %). Verdienst = Anteil vom besten normalen Tier des Spielers (x0,5 bis x3, `D.eventWerte`). Höchstens 3 Event-Tiere im Gehege (`D.EVENT_MAX`, gilt auch für „Beste aufstellen“).
- **Shop:** `S.EVENTS` in `ShopDaten` (Ende 18.01.2027 0 Uhr, Pakete 1/3/10/50, Artikel-ID 0 = „Bald!“). Banner oben in `ShopFenster`, eine Gratis-Kugel pro Tag, „!“ am Shop-Knopf.
- **Öffnen:** Server würfelt (`KugelOeffnen` in `Shop.server`), dann `KugelOeffnung` (Kugel fällt, wackelt, springt auf) und die normale Enthüllung in der Schneewelt. Zufallskauf: `PolicyService` sperrt gesperrte Länder, Chancen stehen vor dem Kauf da.
- **Test:** `TestStand`, dann `TestKauf` = Winterkugel10; `TestArt` erzwingt das Tier.
- **Geprüft:** Banner, Gratis-Kugel, Testkauf, alle 6 geöffnet (Enthüllungskarte im Bild gesehen: Affe, Säbelzahn, Mammut, Zerberus), Grenze 3 im Gehege, voller Rucksack (keine Kugel weg), alle 6 bewegen sich, 0 Fehler. Danach im Spiel angesehen: Mammut und Zerberus neu, Affe, Mimik, Geld-Symbol, Schneeflocken. **Offen:** Handy, zwei Spieler, echter Kauf.
- **Robux-Artikel angelegt (24.12.2026):** 1/3/10/50 Kugeln = 99/249/749/2999 Robux, IDs 3751281383 / 3751281477 / 3751281502 / 3751281523 in `S.EVENTS[1].pakete`. Name und Preis mit Roblox verglichen, Knöpfe im Banner gesehen. Bilder: `UI/kauf_bilder3.py` → `UI/kauf/Winterkugel*.png`. Noch kein Testkauf.
- Studio-Falle: Nach vielen Stunden blieb die 3D-Ansicht schwarz, auch beim Bearbeiten ohne laufendes Spiel. Kein Fehler im Spiel (alle Positionen gültig) → speichern und Studio neu starten.
- **Nachbesserung Finn (23.12.2026):** Frost-Mammut hat zwei ganze Stoßzähne (Vorlage: einer abgebrochen). Frost-Zerberus: Seitenköpfe stehen frei nach vorn auf sichtbaren Hälsen. Ursache vorher: die Passform zog die Köpfe auf den Umriss und verzerrte sie, jetzt Faktor 0 für HeadL/HeadR/Jaw*/Ear*. Umriss dadurch vorne 86 %, Seite 94 %, hinten 82 % (bewusst, sieht besser aus). Neue Assets 86242819055390 und 131457515713392.
- Falle: `pet_roblox_export.py` braucht volle Pfade, sonst bricht er nach der Palette ab und die alte FBX bleibt liegen.

## Stab-Zittern + Zeigersprung (24.12.2026)
- `PusteFigur:schritt`: Überblendung `w` pendelte bei 1 (Bedingung `soll > w`), dadurch zitterte der Arm samt Stab alle 3 Bilder. Jetzt `soll > 0`. Merken: Überblendwerte nie mit „größer als Istwert, sonst zurück“ rechnen.
- `inKreisGleiten`: Zeiger wird vor dem Einblenden auf 0 gesetzt, nicht erst nach dem Gleiten.

- **Preise erhöht (24.12.2026, Wunsch Finn):** Glücks-Puster 25/65/199/449, Glückstrank 59, 3 Tränke 149 Robux; bei Roblox und in `ShopDaten.lua`, verglichen.

## Event-Platz auf der Wiese (24.12.2026, Place-Version 252, nicht veröffentlicht)
- Links auf der Wiese, Mitte (−116, 0, −60), Eingang vom Querweg. Bau: `Scripts/Bauen/EventPlatz.lua` ("an"/"aus") → `Map.Hub.EventPlatz`; 39 alte Gras-/Blumenteile liegen in `ServerStorage.EventPlatzLager` ("aus" legt sie zurück).
- Modelle: `Blender/_Skripte/voxel_eventplatz.py` → `VoxelBaum/eventplatz.fbx` (Asset 128245182947596, Palette 133361453703205), Vorlagen `ServerStorage.BS_Deko.Eventplatz` mit Attribut `Ursprung` (Boden-Mitte im FBX, nach neuem Import wieder setzen: Podest (15,0,−5), Geschenke (−13,0,−7), Zuckerstange (−10,0,−16), Mast + Mast_G (19,0,6), Bogen + Bogen_G (0,0,−30), Rest 0).
- `ServerScriptService/EventPlatz`: stellt die 6 Event-Tiere auf (nur solange `S.eventRest(S.EVENTS[1]) > 0`). `StarterPlayerScripts/EventPlatz`: Uhr am Bogen, Pfotenfeld (−116, −71,8) öffnet den Shop oben (BindableEvent `ShopUI.ShopOeffnen`), erst nach dem Verlassen wieder.
- Nächstes Event: Titel im Bogen und Winterdeko stehen fest in `EventPlatz.lua` → dort anpassen.
- Tierschau-Feld nur für den Besitzer: Teile haben Attribut `NurBesitzer`, Client löscht sie bei anderen, Server lässt nur `game.CreatorId` (oder Studio) durch. Test: `workspace`-Attribut `TestFremd` = true vor dem Start, danach wieder weg.
- **Falle: 8×8-Paletten wirken in Roblox grau/falsch** (nur Texturbild, Pixel im Asset stimmen). Paletten immer nearest auf 256×256 hochrechnen. Schnee-Deko am Platz nutzt 126113758232699; alle 12 Welten + Deko sind seit 24.12.2026 umgestellt (siehe unten).
- Geprüft: Aussehen, Tiere, Uhr, Shop öffnet einmal je Betreten, Feld bei „Fremden“ weg, 0 Fehler. Nicht geprüft: zweiter echter Spieler, Handy, Zustand nach Event-Ende.

## Weltfarben repariert (24.12.2026, nicht veröffentlicht)
- Alle 12 Welt-Paletten + `palette_deko` waren 8×8 und dadurch in Roblox grau/falsch. Jetzt `*_256.png` (nearest, gleiche Farben geprüft), 2486 MeshParts in Workspace + ServerStorage umgestellt (Vorlagen `BS_Welten` auch).
- Alt → neu: schnee 83959550640557→126113758232699, kristall 117146324400885→96083756995474, void 123341115568100→79871373137541, gewitter 77436576595269→121195197095461, sumpf 102028417924904→71151902171608, ruinen 94091997631761→101312695655860, grusel 131323080502414→123600627509645, wiese 127426564961238→121061787389969, deko 88937228312120→140047258116295, pilz 130455765982341→117207045153999, wueste 87530131728469→121427738955118, tiefsee 85953544264382→71167717167971, vulkan 82416181674013→104902670182318.
- Prüfbilder kurz nach dem Tausch zeigen Grau, solange die Texturen laden → ein zweites Mal aufnehmen.

## Leistung gemessen (24.12.2026, noch nichts geändert)
- Streaming ist aus, alle 12 Welten sind immer geladen und werden mitgezeichnet. Am Start (PC, Client, Meshes fertig geladen): 6,4 Mio Dreiecke, 915 Zeichenaufrufe, Schatten 3,2–3,4 Mio / 740, GPU 4,8 ms, CPU 8,1 ms, 60 FPS. Richtwert ~0,8 Mio / 600.
- Test „ab Welt 3 aus“ (Tal, WeltPlus, NeueWelten) + kein Schatten bei Teilen < 7 Studs (18.437 Stück): Start 2,1 Mio / 478, Schatten 1,6 Mio / 299, GPU 2,9 ms, CPU 6,2 ms. Bild vorher/nachher fast gleich (nur der winzige Fleck in der Tormitte fehlt).
- `workspace.Probe` (5.520 Teile) und `Tierschau` (1.204) liegen bei allen Spielern im Speicher, kosten am Start aber kaum Zeichenzeit. Skripte und Effekte (Bloom, SunRays, Tiefenunschärfe) einzeln aus: kaum messbar.
- Fallen: Erst ~2 min nach dem Start messen (Meshes laden nach). Schläft der Bildschirm, zeichnet Studio nicht: 0 Bilder, `RenderStepped` steht, Skripte hängen.

## FPS-Umbau: Fernsicht, sparsame Bäume, weniger Schatten (24.12.2026)
- User-Entscheid: Welten bleiben **sichtbar**, Schatten beim Kleinkram weg, Modelle sparsamer. Hohl waren die Modelle schon (versteckte Flächen ~0 %).
- `Blender/_Skripte/voxel_sparen.py -- <ziel.fbx> <genau|fern1|fern2> <quellen…>`: `genau` = gleiche Form/Farben, Nachbarflächen verschmolzen (Bäume/Deko 20–40 % weniger; Welt-Modelle waren schon verschmolzen). `fern1` = 2–3× gröbere Blöcke (1/3 der Dreiecke), `fern2` = 4–6× (1/10). Quellen für fern: alle `welt_*.fbx`, `voxelbaum_wiese_*_grob`, `deko_*`, `biomboden`.
- Assets: genau 130882969074658, fern1 88143565804596, fern2 109184048245343. Einbau in Edit: `Scripts/Bauen/Sparsam.lua` (tauscht, legt `ReplicatedStorage.FernMeshes` F0/F1/F2 an, Schatten aus). **Neue Welt-Modelle oder Bäume → fern-FBX neu bauen + Skript neu laufen lassen**, sonst bleiben sie einfach in voller Auflösung.
- `StarterPlayerScripts/Fernsicht.client.lua`: hängt lokal feste Deko ohne Kollision aus Tal/Gelaende/WeltPlus/NeueWelten in `Map.Fernsicht.Streifen<nr>` (200 Studs) um und tauscht ganze Streifen: < 900 Original, < 2200 mittel, sonst grob. Teile mit `NeueWeltBewegt`/`WeltDreh` bleiben unberührt. Skripte dürfen lokal nicht mehr auf Pfade dieser Deko bauen.
- Schatten aus: Teile < 7 Studs, in der Landschaft Meshes < 25 Studs (Bäume, Pflanzen). Läden, Figuren, große Wahrzeichen behalten sie.
- Messung (PC, 2 min geladen) vorher → nachher: Start 6,38 → 2,3 Mio Dreiecke, Schatten 3,2–3,4 → 1,9 Mio; Bahn 6,07 → 2,1; Pilz 5,2 → 1,7; Schnee 3,0 → 0,8; Vulkan 2,0 → 0,6. Immer 60 B/s, Fahrt mit 400 Studs/s ohne Bild über 25 ms. GPU/CPU-Zeit am PC nur wenig besser (4,8 → 4,2 / 8,1 → 7,6 ms). Handy nicht gemessen.
- **Fallen:** `MeshPart:ApplyMesh` im laufenden Spiel ruckelt extrem (schon 4 je Bild → 6 B/s) → ganze Ordner per Parent tauschen. `ApplyMesh` übernimmt auch die (leere) Textur der Vorlage → TextureID danach zurücksetzen.
- `PetIdle`: `liderSetzen(d, 0)` ohne `andere` stürzte bei Tieren mit Augen an Extra-Köpfen ab (Zeile 746), behoben.
- Rückweg: Place-Version 253.
- **Kleine einfache Blöcke zusammenfassen lohnt nicht (gemessen):** alle 4.692 Tropfen + 10.842 Mini-Deko-Teile in `Map.Tal` testweise ganz entfernt → Draw Calls unverändert (927), Dreiecke Start 2,2 → 2,1 Mio, CPU/GPU nur ~0,3–0,5 ms. Roblox bündelt einfache Parts selbst; eigene Meshes daraus gäben eher mehr Draw Calls. Wände/Boden sind schon große Einzelblöcke mit Textur (200 Studs).
- **Tier-Schatten nach Entfernung:** `StarterPlayerScripts/TierSchatten.client.lua` (nur lokal, alle `PetIdle`-Modelle): < 50 Studs alle Teile, < 125 nur `Koerper`/`WingL`/`WingR`, sonst keiner; `_Glow`-Teile nie. Grund: Gehege-Tiere waren am Start 959k von 1.919k Schatten-Dreiecken. Vorher → nachher: Start 1,92 → 1,12 Mio (683 → 283 Draw Calls), Event-Platz 2,16 → 1,82 Mio (~880 → 495). Direkt am vollen Gehege 2,0 Mio (kein Vorher-Wert). CPU/GPU-Zeit am PC unverändert.
- **Lauftempo:** `StarterPlayer.CharacterWalkSpeed` = 26 (vorher 16, Place-Einstellung); Ersatzwert `gespeichertTempo` in `Client.client.lua` mitziehen.

## Tiefsee-Pets + Welt 10 offen (26.12.2026, Place-Version 261, nicht veröffentlicht)
- 7 Tiere: Leucht-Krabbe, Stachel-Kugelfisch (gewöhnlich), Korallen-Schildkröte (ungewöhnlich), Riesenaal (selten), Stachel-Seedrache (episch), Panzerhai (legendär), Krake (mythisch/Boss). Modelle und Umriss-Werte: `Blender/README.md`, Bild `Blender/BubbleSafari/Pets/tiefsee_uebersicht.png`.
- Asset-IDs: Krabbe 92658360291596, Kugelfisch 112138527550892, Schildkröte 134967428165944, Aal 70713462926477, Seedrache 89152019424316, Hai 85932230084104, Krake 102511329394482. Welt-Symbole Atlas 4: 88814307607774 (`UI/biom_icons.py`).
- Welt 10 in `Daten.lua`: z 8420–9420, basis 16e6, Index-Belohnung 2,5T. Rebirth-Preise 2–10 dafür erhöht (Zeitkurve wie vorher, 37–904 min laut Simulation).
- Neue Gesten in `PetIdle`: winken, scherentanz, aufpusten (Teile wachsen über `P.puff`), pirouette, einziehen, aufbluehen, stromschlag (Licht flackert, `FLACKERT`), wogen, haiangriff, tentakelsturm, umklammern, tentakeltanz. Neuer Gang `kriech` (Krake läuft auf den Armen), Kugelfisch + Seedrache schweben.
- Falle Augen: bei der Krabbe sitzen die Augen auf den Stielen (`Fuehler*`), `pet_augen.py` zählt sie deshalb zum Kopf.
- Mutationsfarben für alle 7 (42 Bilder, 70 Arten insgesamt).
- Geprüft: Gehen + eigene Gesten aller 7, echter Wurf bis in die Tiefsee, Enthüllung (Größe „gross“), Regenbogen im Spiel, Index, Chancen, Regler, Tierschau, Gehege; 60 fps (längstes Bild 59 ms), keine Skriptfehler. Meldungen „No asset content representation“ kommen, solange Roblox neue Bilder noch umrechnet. Nicht geprüft: Handy, zwei Spieler.
- Testaufnahme (`video_capture`) endet nach 30 s; mehrere Enthüllungen auf mehrere Aufnahmen verteilen. `_G` aus Spielskripten ist in `execute_luau` nicht sichtbar → auf Attribut `RevealMessung` warten.

## Krakenarme neu + Löcher in Köpfen zu (27.12.2026, Place-Version 264, nicht veröffentlicht)
- Neue Asset-IDs: Krake 102511329394482, Riesenaal 70713462926477, Frostmammut 91378205056580.
- Krake: 8 Arme sternförmig und spiegelgleich (`arm()` in `krake_build.py`), jeder Arm hat ab der Manschette ein zweites Glied (`ArmAL` → `ArmAL2`), die Spitze schwingt nach (`g.spitze` in `PetIdle`, `spitze` in `PetAnimationController`).
- Ursache der Löcher: `pet_roblox_export.py` warf fast verdeckte Flächen weg, von denen ein Zipfel sichtbar war; dazu echte Lücken in der Stirn (Mammut) und unter der Braue (Aal). Jetzt: dichteres Punktraster + `rundum()` (alles aus 60 Richtungen Sichtbare bleibt).
- Prüfung: `_Skripte/pet_loecher.py` (in `pet_export.sh` eingebaut). Die `.blend` zeigt solche Löcher NICHT, nur das FBX.
- Der Export behält die Reihenfolge der Farbfelder der alten Palette, sonst passen die Mutationsbilder nicht mehr.
- PASSFORM (Umriss-Anpassung) verbiegt dünne Teile wie Arme: dort in der Halteliste auf 0 setzen, auch wenn der Prozentwert sinkt.
- Geprüft: alle drei auf der Testbühne, Gesten, 3 Mutationen der Krake, Enthüllung Krake + Aal, 60 fps, keine Skriptfehler. Nicht geprüft: Handy, zwei Spieler, Mammut-Enthüllung.

## Alle übrigen 73 Pets ohne Löcher neu exportiert (27.12.2026, Place-Version 267, nicht veröffentlicht)
- Alle 73 alten FBX hatten Löcher (39–9072 Pixel), jetzt 0–10, drei etwas mehr (Schildkröten Moos 21 / Wüste 26, Krabbe 14). Gleiche Asset-IDs (PATCH), `STAND` = 4, Größe, Gelenke und Paletten unverändert.
- Letzte Ursache: verdrehte (nicht ebene) Vielecke teilt Blender anders in Dreiecke als die Sichtprüfung → `flach()` in `pet_roblox_export.py` teilt sie vorher. Bleibt noch ein Spalt: `RICHT=150 RASTER=320` vor den Aufruf setzen (Pilzhutwaschbär 114 → 8, dauert ~5 min).
- Alle auf einmal: `Blender/_Skripte/pet_export_alle.sh <Ordner> …` (7 gleichzeitig, 68 Pets ~15 min).
- Nach PATCH kann die Operation still scheitern („Unknown Error“, Nebelschlange) → nach LoadAsset MeshIds mit dem alten Modell vergleichen; alle gleich = nochmal hochladen.
- Geprüft: alle 76 gebaut und bewegt auf der Testbühne, 25 davon mit Mutation, 60 fps, Enthüllung Kristallmotte, keine Skriptfehler. Nicht geprüft: Handy, zwei Spieler.

## Ruinen-Pets + Welt 11 offen (27.12.2026, Place-Version 270, nicht veröffentlicht)
- 7 Tiere: Stein-Skarabäus, Tempel-Affe (gewöhnlich), Mumien-Schakal (ungewöhnlich), Gargoyle (selten), Skelett-Schlachtross (episch), Steinwächter-Titan (legendär), Ketten-Steinlöwe (mythisch/Boss). Umriss-Werte: `Blender/README.md`, Bild `Blender/BubbleSafari/Pets/ruinen_uebersicht.png`.
- Asset-IDs: Skarabäus 128742089604583, Affe 97003613413437, Schakal 133984945227291, Gargoyle 92681552989220, Schlachtross 105450410877043, Titan 106109730810913, Löwe 102092383026798. Welt-Symbole Atlas 4: 102295060550582 (jetzt 2 Reihen).
- Welt 11 in `Daten.lua`: z 9420–10420, basis 100e6, Glück 56–67, Index-Belohnung 25T. `kurz = "Ruinen"` = kurzer Name für Index-Reiter und Flugliste (dort `b.kurz or b.name`).
- Rebirth-Preise 2–10 erhöht (Zeitkurve wie vorher, 37–873 min laut Simulation; Welt 11 erstmals nach ~47 min).
- Neue Gesten in `PetIdle`: kugelrollen, panzerglanz, bodenschlag, auferstehen, wache, versteinern, knochenklappern, geisterritt, erwachen, kettenreissen, tatzenhieb. Kette schwingt wie die Lampe; beim Löwen heben sich die Vorderbeine beim Aufbäumen nur wenig (`P.tritt` 0,12), sonst reißt die Kette auf den Schultern optisch auseinander.
- Mutationsfarben für alle 7 (42 Bilder, 77 Arten insgesamt).
- Lochprüfung: sechs Tiere 0–9 Pixel, Tempel-Affe 93 (haarfeine Streifen am Umriss hinter den Schulterblättern, im Spiel nicht zu sehen).
- Geprüft: Gehen + eigene Gesten aller 7, 7 × 7 Farben, echter Wurf bis in die Ruinen (längstes Bild 28 ms), Enthüllung Skarabäus, Löwe (gross), Schakal (Gold), Index, Chancen, Regler, Tierschau; keine Skriptfehler. Nicht geprüft: Handy, zwei Spieler.
- **Falle Testklicks:** `user_mouse_input` mit x/y rechnet ohne die 58 px Kopfleiste (y im Bild − 58); sicherer ist `instance_path`.

## Void-Pets + Welt 12 offen (28.12.2026, Place-Version 274, nicht veröffentlicht)
- 7 Tiere nach `Konzepte/ansichten-*.webp`, Baukasten `Blender/BubbleSafari/Pets/_void.py`. Umriss vorne/hinten/Seite: Schattenkatze 89/88/93, Riss-Rochen 89/90/91, Vielaugen-Spinne 90/89/93, Void-Wurm 95/94/94, Void-Hirsch 87/86/91, Sternenfresser-Wal 92/86/92, Void-Behemoth (Boss) 91/89/93 %. Grenze sind die Blätter: Vorder- und Rückansicht passen dort selbst nur zu 75–94 % zusammen.
- Welt 12 in `Daten.lua`: z 10420–11420, basis 620e6, Glück 67–79, Index-Belohnung 250T. Damit sind alle geplanten Welten offen. Weltsymbole: Atlas 4 = 110154382127242.
- Rebirth-Preise 2–10 erhöht, Zeitkurve wie vorher (37–853 min laut Simulation).
- Neue Gesten: schattensprung (Katze wird fast unsichtbar, `P.geist`), fassrolle, drohen + netzweben (`P.leib`, Vorderbeine über `P.tritt`), abtauchen (Wurm versinkt im Boden, `P.tief`), sternenruf, sternefressen, walsprung, walgesang, schwarzesloch. Rochen und Wal gleiten mit langsamen, großen Schlägen.
- Fallen: Der Wal hat keinen Hals – Kopf darf sich nur wenig drehen, sonst klafft ein Spalt. Mehr als zwei Augen: in `K.AUGEN` jedes Auge einzeln (Spinne 5), sonst verdeckt ein Riesenlid das Gesicht; erstes und letztes Auge spiegelbildlich, weil ihre Mitte als Kopfpunkt dient. Nach PATCH behalten unveränderte Teile ihre MeshId, also nur das geänderte Teil vergleichen. Minimiertes Studio-Fenster liefert leere Bilder (Fenster mit ShowWindow 4 zurückholen).
- Geprüft: Gehen, eigene Gesten, 7 × 7 Farben, echter Wurf bis ins Void, Enthüllung Behemoth (gross), Wal, Wurm und Spinne, Index, Chancen, Tierschau; keine Skriptfehler. Nicht geprüft: Handy, zwei Spieler.

## Neue Enthüllungs-Anfänge (Stand 28.12.2026, nur Prompts, nichts eingebaut)
- Der User will alle 5 Ideen aus `Desktop/PetReveals` behalten, weil später weitere Seltenheiten kommen. Prompts (je mit Stilbild) in `Konzepte/prompts-reveals/`, gebaut von `Konzepte/prompts_reveals.py`.
- Grundsatz: Die Szene ist nur der Anfang (Übergabe nach 4,2–5 s, `short` = halbe Zeit). Tier, Kamera ab der Übergabe, Landung und Karte bleiben bei `PetRevealController`; so bleiben Bewegung und echte Größe erhalten.
- Schnittstelle je Modul: `M.Handover/Duration/Exit/Cues`, `M.new(ctx)` → `:step(t, dt)` / `:destroy()`. `Exit`: leap, rise, step, descend, drop. Farbe kommt aus `ctx.color`, damit jede Szene zu jeder Seltenheit passt.

## Ende der Void-Welt neu (28.12.2026, Place-Version 276, nicht veröffentlicht)
- Statt der flachen Platte: die drei Seitenstufen laufen um das Tal-Ende herum, davor Treppe (z 11420–11450) und großes Portal aus Blöcken (Wirbel dreht sich über `WeltDreh`). 126 Teile in `Map.NeueWelten.VoidEnde`, nur vorhandene Modelle und Bilder.
- Bauskript `Scripts/Bauen/VoidEnde.lua` (nach `NeueWelten.lua`, wiederholbar, `"aus"` = alte Platte zurück). Alte Platte + Hochebene in `ServerStorage.VoidEndeAlt`, nicht löschen.
- `HttpService` in Studio lässt 127.0.0.1 nicht mehr zu: Bauskripte direkt an `execute_luau` geben.
- Geprüft: Himmel im Spiel, Portal dreht sich, 60 fps am PC, Enthüllung Void-Behemoth RIESIG bei z 11390. Nicht geprüft: Handy.

## Startplatz luftiger (28.12.2026, nicht veröffentlicht)
- `Scripts/Bauen/StartplatzLuft.lua` ("an"/"aus", wiederholbar, nach `Map.lua` + `EventPlatz.lua`): `Hub.Waeldchen` ist nur noch ein Baum (−73, −57), dazu Stein, Pilz und 3 Büsche mit Abstand; zwei Bäume und ein roter Pilz von der Wand (`Gelaende.KesselDeko`) stehen frei auf der Wiese (Wunsch des Users: nicht alles an die Wand). 125 von 206 Gras-/Blumenteilen auf der Wiese (|x| < 93), die ineinander standen, sind ausgedünnt.
- Weggeräumtes liegt in `ServerStorage.StartplatzLager`, nicht löschen.

## Bestenlisten Spielzeit + Top-Spender (28.12.2026)
- **Bestenlisten-Platz (neu geordnet 28.12.):** alle drei Tafeln in einer Reihe, Blick zum Querweg: `Hub/BestenlisteRobux` (32, −80,5), `Hub/Bestenliste` Einkommen (55, −80), `Hub/BestenlisteZeit` (78, −80,5), außen je 12° zur Mitte gedreht. Pflaster in `Wege/BestenlistenPlatz` mit Zugang vom Querweg und Hauptweg, Bordsteine mit Lücken, Deko am Querweg symmetrisch um x 55. Alter Rundplatz `Platz4` ist weg. Bau: `Scripts/Bauen/BestenlistenBauen.lua` (Kopie von `Hub.Bestenliste`, nach `StartplatzLuft.lua` ausführen); Uhr/Edelstein drehen sich über Tag `WeltDreh`. Pflanzen darunter in `ServerStorage.BestenlistenLager`.
- `Bestenlisten.server.lua`: Top 5 über alle Server, OrderedDataStores `BestenlisteSpielzeit_v1` (Minuten) und `BestenlisteRobux_v1`, Schlüssel = UserId; in Studio Namen mit `_Studio`. Die Wahrheit steht in den Spielerdaten: `Spielzeit` (Sekunden), `RobuxAus`, `RobuxPass`.
- Robux zählt `Shop.server.lua`: `robuxZaehlen` in `verbuchen` (Betrag `CurrencySpent`, jede PurchaseId einmal, Geschenke beim Käufer), Pässe über `GetPassOwnershipAsync().Owned` genau einmal (nicht: Gratis-Probe, geschenkt, Spielbesitzer). Testkäufe in Studio zählen nicht, außer mit `TestStand` (dann wird nichts gespeichert).
- Getestet in Studio mit Probewerten und `TestGeschenk` (doppelt verbucht, einmal gezählt). Nicht getestet: echter Robux-Kauf, Pass-Zählung (in Studio aus), zwei Server.

## Enthüllungs-Szene „Dimensionsbruch“ (28.12.2026, Place-Version 284, nicht veröffentlicht)
- Erste der 5 Szenen (ZIP vom User, andere KI). Modul `ReplicatedStorage/IntroDimensionBreak.lua`; Riss-Optik neu gemalt (`UI/szene_riss_bauen.py` → `UI/szenen/dimensionsbruch/`: innen, rand, riss, splitter), weil die gelieferten Keile wie ein schwarzer Zackenring aussahen.
- **Noch keiner Seltenheit zugeteilt:** `PetRevealConfig.SZENEN` ist leer (Schlüssel = Seltenheit oder Tierart, Wert = Name aus `K.SZENE`, z. B. `Mythisch = "Dimensionsbruch"`). Solange läuft überall die normale Enthüllung.
- Ansehen in Studio: Testmenü „Tier-Test“ → Knopf „Anfang“, oder Spieler-Attribut `RevealSzene` = `Dimensionsbruch` ("" = keine).
- Einbau in `PetRevealController`: Szene liefert je Bild Kamera, dark, flash, shake, suck/mouth (Blase einsaugen), pose/approach (Tier kommt als Schatten), lit (Augen). Ab `Handover` (4,4 s; bei `schnell` und bekanntem Tier halb) übernimmt der normale Ablauf mit Verhalten wie Rang 3; Karte, Belohnungston und Licht der Karte nehmen den echten Rang (`echt`).
- Töne: `UI/szenenton.py` baut eine ogg mit 5-s-Plätzen; Ton-Id und Reihenfolge in `PetRevealSound.SZENEN`, Lautstärken in `K.SZENE.<Name>.laut`.
- Weitere Szenen: Modul mit gleicher Schnittstelle (`M.new(ctx)`, `:step(t, dt, kameraOrt)`, `:destroy()`, `M.BILD`), Eintrag in `K.SZENE` + `PetRevealSound.SZENEN`; `ctx.eigen = true` heißt: Blase und Tier führt der Controller.
- Fallen: Beam mit `FaceCamera=false` liegt schon in der XY-Ebene des Attachments (keine Drehung nötig); Beams am selben Part werden falsch sortiert → Hintergrund an eigenen Part; Highlight-Füllung verdeckt Neon-Augen; Töne nur über ein Sound-Objekt vorladen; das Studio-Werkzeug stellt die Kamera zurück, deshalb Kameraort übergeben statt `CurrentCamera` lesen.
- **Umbau auf ganzen Bildschirm (28.12.2026, Place-Version 289, Userwunsch „über den ganzen Bildschirm und epischer“):** 1,6–2,5 s springt der Bildschirm in 3 Schlägen (Bild `sprung`), bei 2,52 s harter Schnitt unter einem Blitz in eine eigene Dimension 3000 Studs über der Karte (`HOCH`; auf Kartenhöhe verdeckt der Boden den Himmel, bei 700 stören Wolken), Tier kommt als Schatten bis dicht vor die Kamera, 5,05 s Schnitt zurück + Ausbruch, `Handover` 5,2. Bilder `himmel, wirbel, blitz, sprung, rahmen` aus `UI/szene_dimension_bauen.py`; `innen`/`rand` werden nicht mehr benutzt.
- Neue Schnittstelle für Szenen: `result.versatz` (Schnitt an anderen Ort, `PetRevealCamera:schnitt`), `result.weite` (Abstand Kamera–Ziel), `result.schritte`, und `:bild(cf, fov, seiten)` NACH der Kamera für Flächen direkt vor der Linse. Cues dürfen Lautstärke und Tonhöhe haben (`{Zeit, Ton, laut, hoch}`).
- Testfallen: `execute_luau` stellt am Ende die Kamera auf Custom zurück → `RevealTest` per `task.delay` setzen, sonst (v. a. im Handy-Simulator) leerer Himmel. Neue Bilder brauchen 1–2 Minuten, bis sie laden („No asset content representation“).
- **Augenpunkte neu gemessen (28.12.2026, Place-Version 290):** Bei 42 älteren Tieren war beim ersten Messen der Sockel mitgezählt worden (Punkte zu weit innen, zu klein → kein Leuchten, kein sichtbares Blinzeln). Neu: `pet_augen.py` je .blend, dann `Blender/_Skripte/pet_augen_neu.py <augen.txt> [Art …]` – ersetzt nur abweichende Zeilen in `K.AUGEN`, Fellfarbe bleibt; Vielaugenspinne, Geistereule, Donnerdrache sind von Hand angepasst und bleiben (`pet_augen_lua.py` überschreibt dagegen ALLES). Prüfen: Tiere in Edit aufstellen, halbdurchsichtige grüne Platten auf die Augen.
- Geprüft in Studio: klein/groß/gewaltig, Schnell-Version (3,1 s), Überspringen, alle 7 Töne zur richtigen Zeit, normale Enthüllung unverändert, keine Fehler. Nach dem Umbau neu geprüft: klein/groß/gewaltig, Schnell (3,9 s), Überspringen, 8 Töne, Handy-Simulator (iPhone quer), normale Enthüllung. Nicht geprüft: echtes Handy, zwei Spieler.

## Schummelschutz beim Pusten + Probestücke weg (28.12.2026, nicht veröffentlicht)
- Zeiger läuft nach Server-Uhr: `PustKreis(true)` → Server setzt `pustStart` + Attribut `PustStart`; beide Seiten rechnen `D.zeigerBei(jetzt - start)`. Client schickt nur die Zeit des letzten gezeigten Bildes (`GetServerTimeNow`), der Server begrenzt sie auf höchstens Ping × 1,25 + 0,15 s (0,2–0,5) alt und wertet selbst. `res.wert` = Wert des Servers.
- Das Fenster muss klar unter 0,74 s bleiben (Zeit von Mitte zu Mitte); enger als Ping + 0,15 wertet bei 4G ehrliche Treffer ab (gemessen).
- Gemessen: ehrlich bei 4G und 3G 16/16 richtig. Wer immer „letzte Mitte“ behauptet, trifft etwa 7/16 statt vorher immer. Programme, die genau zur richtigen Zeit drücken, erkennt das nicht.
- Test: Netz per `settings().Network` drosseln, danach wieder auf 0 (Werte bleiben sonst dauerhaft in Studio).
- `workspace.Probe` (5.525 Objekte) liegt jetzt als `ServerStorage.ProbeLager`, wird also nicht mehr zu den Spielern geschickt.

## Vor dem Veröffentlichen (Stand 28.12.2026)
- User: Spielerzahl auf 4 (steht auf 60, es gibt nur 4 Grundstücke), Name, Symbol/Bilder/Beschreibung, Fragebogen, Test zu zweit + echtes Handy.
- Empfohlen: Balance ab Trainingsgerät 4 mit neuem Spielstand. Winterkugel endet 18.01.2027.
- Roblox: neue Spiele zuerst nur ab 16; für Jüngere Konto-Prüfung, 2FA, ganzer Fragebogen, 1.000 Robux Gebühr oder 2 Monate Plus/Premium und Prüfung (100 Spiele sehr aktiver Nutzer in 60 Tagen).

## Balance (31.12.2026, eingebaut und in Studio gespeichert, nicht veröffentlicht)
- `python Werkzeuge/balance_simulation.py 40` = alte Werte bis 30.12., `... 40 neu` = Werte jetzt im Spiel. Drei Spielertypen, ohne Robux und ohne Belohnungen; die Sekunden je Wurf (Laufen, Enthüllung) sind geschätzt.
- Befund: bis Welt 6 gut (normaler Spieler 34 min). Danach Welt 8–12 in 6 min, alle Seifen/Geräte/Plätze nach 55 min gekauft, dann nur noch Rebirths mit bis zu 162 min Pause.
- Eingebaut (User: Welt 12 muss deutlich länger dauern als 3–5 h): XP je Level ab 30 mal `(Level/30)^7`; Preise ab Seife 6, Gerät 5, Ausbau 14 Plätze und Rebirth 2 neu (Zahlen in `NEU`). Welt 12: Anfänger ca. 15 h, normal ca. 11 h, gut ca. 7,5 h; Rebirth 10 normal ca. 19 h. Bis Welt 4 unverändert. Nur `Daten.lua` geändert (`D.xpBedarf`, Preislisten). Geprüft im Playtest mit `TestStand`: Rebirth 2 mit 1 $ zu wenig abgelehnt, genau 50B angenommen, XP-Bedarf Level 1–38 richtig. Nicht geprüft: echte Spielzeit.

## Englisch (28.12.2026, nicht veröffentlicht)
- Der Code bleibt deutsch. `ReplicatedStorage/Sprache.lua` = Wörterbuch (`WOERTER` feste Texte, `MUSTER` mit `{n}` / `{#n}` Zahl / `{n:t}` selbst übersetzt). `Uebersetzer.client.lua` tauscht alle Texte in PlayerGui und Workspace (auch ProximityPrompts) beim Anzeigen aus, der Server schickt weiter deutsche Meldungen.
- **Jeder neue deutsche Text braucht eine Zeile in `Sprache.lua`**, sonst sehen englische Spieler Deutsch. Reihenfolge der Muster zählt: allgemeine (`{x:t} ({y:t})`) ans Ende. Texte mit ` · ` werden stückweise übersetzt, Großschreibung und Mutationsnamen („Lava-Kristallwolf“) gehen automatisch, Kommazahlen werden zu Punktzahlen.
- Sprache: `Player.LocaleId` beginnt mit „de“ → Deutsch, sonst Englisch; Wechsel im laufenden Spiel klappt.
- Test (nur Studio): Attribut `TestSprache` = „en“ / „de“ am Spieler.
- Nie `label.Text` auslesen oder vergleichen (kann übersetzt sein). Label mit Spielernamen: Attribut `Roh` = true.
- Nicht übersetzt: Studio-Testmenüs. Die 34 Produkte und 5 Pässe heißen bei Roblox seit 28.12.2026 englisch (Kauffenster, für alle gleich); neue Artikel gleich englisch anlegen. Ändern: Open Cloud PATCH `/developer-products/v2/universes/<u>/developer-products/<id>` bzw. `/game-passes/v1/universes/<u>/game-passes/<id>`, multipart, nur `name` + `description` (Preis und Bild bleiben).
- Offen (User): Quellsprache im Creator Hub auf Englisch stellen.

## Hintergrundmusik (28.12.2026, nicht veröffentlicht)
- `Musik.client.lua` (StarterPlayerScripts): 7 Ukulele-Stücke von APMOfficial (Creator Store, frei nutzbar), zufällige Reihenfolge, 3 s Überblendung. Neue Audio-API (`AudioPlayer` → `AudioFader` → `AudioDeviceOutput` in `SoundService.Musik`).
- Liste `STUECKE` = { Nummer, gemessene RMS, Stille am Ende }; neue Stücke in Studio mit `AudioPlayer:GetWaveformAsync` messen. Gesamtlautstärke = `LAUT` (0,05).
- Leiser wird sie über Farbeffekte in Lighting (`LEISER`): FlugFarbe, EnthuellungsFarbe, SpezialFarbe, DivineFarbe. Neue Szene mit eigenem Effektnamen dort eintragen.
- Schalter „Musik“ in den Einstellungen; gespeichert ist umgekehrt `Einstellungen.MusikAus`, damit alte Spielstände Musik haben. Attribut wird erst gesetzt, wenn der Spielstand da ist (sonst kurzer Ton trotz „aus“).
- Symbol `I_Note` = 7. Zelle in Atlas 4 (`UI/biom_icons.py`, neue Bild-Nummer in `UIStil.lua`).
- Stücke suchen: `AssetService:SearchAudioAsync` und nach `Creator.Name == "APMOfficial"` filtern, die normale Suche bringt vor allem Unpassendes.

## Handy nachgestellt (28.12.2026, Studio-Gerätesimulator, kein echtes Handy)
- Galaxy A06, Grafikstufe 4: Start 1,27 Mio Dreiecke / 322 Aufrufe, Gehege 0,80 / 445, Wiese 0,99 / 240, Schnee/Vulkan/Void 0,26–0,40 / 102–195. Stufe 1 am Start 0,63 Mio / 210, Schatten erst ab etwa Stufe 8. Eigene Skripte nur wenige MB.
- Risiko: Streaming aus, ~30.000 Teile (davon 12.200 MeshParts) werden beim Start alle geladen → Ladezeit/Speicher auf Handys mit 2–3 GB am echten Gerät prüfen. Der Speicherwert in Studio enthält Studio selbst und sagt darüber nichts.
- Behoben: `N.hudSkala` geht auf flachen Bildschirmen (Höhe ~338) unter 0,6, sonst überlappten Rebirth-Knopf und Pustkraft (Galaxy A06/A16/S25 Ultra). Neue Knöpfe in der Seitenleiste → Formel (341 = halbe Leiste bis Rebirth-Unterkante + HudLinks) anpassen.

## Welten nach Reichweite laden (28.12.2026)
- Beim Beitritt bekommt jeder nur Start + Welt 1–4. `ServerScriptService/WeltLaden.server.lua` nimmt Welt 5–12 (12.921 von 25.865 Teilen) beim Serverstart aus `workspace.Map` nach `ServerStorage.WeltLager` (nur im laufenden Spiel, in Edit bleibt die Karte ganz) und schickt sie in 64 Paketen bis zur Reichweite des Spielers (Stufe + Seife, ohne Regler) + 1 Welt Reserve. Wächst die Reichweite, kommt die nächste Welt dazu. Entladen wird nichts.
- Weg: Paket in den PlayerGui → `Fernsicht.client.lua` kopiert die Teile in seine Karte (ferne Streifen gleich in grober Stufe) → meldet die Nummer über `ReplicatedStorage.WeltPaket` → Server löscht das Paket. Spieler-Attribut `WeltenDa` = letzte fertige Welt.
- **Folgen für neue Skripte:** Auf dem Server gibt es Welt 5–12 im Spiel nicht in `workspace`. Client-Skripte mit Tags müssen `IsDescendantOf(workspace)` prüfen (Pakete liegen kurz im PlayerGui) und spätere Teile per `GetInstanceAddedSignal` annehmen. Neue Welt-Ordner in `Map` auch in die Liste in `WeltLaden` und `Fernsicht` eintragen.
- `Client.client.lua` `zielWeltFehlt()`: Pusten wartet mit Hinweis, bis die Zielwelt da ist (höchstens 60 s nach dem Beitritt).
- Studio-Test: `workspace`-Attribut `WeltTestBis` = 4..12 ersetzt die Reichweite (danach löschen!). `Stufe` am Spieler wird laufend überschrieben, zum Testen festhalten. Flug-Test lädt ferne Welten selbst nach; Tier-Test an ferner Stelle → vorher `WeltTestBis` = 12.
- Gemessen in Studio: alles nachgeladen in 4–9 s, Bilder höchstens 31 ms beim Laden, Wurf ins Void lückenlos (längstes Bild 41 ms), vier Neustarts der Figur mitten im Laden ohne Verlust. Nicht geprüft: echtes Handy, langsames Netz, zwei Spieler. Rückweg: Place-Version 297.

## Töne beim Pusten (28.12.2026)
- `ReplicatedStorage/PusteTon.lua`, Datei aus `UI/pusteton.py` → `UI/puste/puste.ogg` = Audio 101572605402353 (freigegeben). 6 Plätze zu 6 s: schwach, normal, schnell, max, treffer (x3), jubel (Fanfare + Konfetti beim x5-Abschuss). Zeiten passen zu `ZEIT` in `PusteFigur.lua` → immer gemeinsam ändern. Lautstärken: `LAUT` / `FREMD` im Modul. Nur normale Blasen, Spezialblasen haben eigene Tonspuren.
- Bei x5 wird die Musik über den neutralen Effekt `TrefferFarbe` leiser (Musik.client.lua `LEISER`).
- **Fallen:** Ein neu erzeugtes Sound-Objekt startet ~0,5 s zu spät → Stimmen einmal anlegen und wiederverwenden. Eigene Töne beim Abschuss nicht im Raum abspielen (Kamera fliegt sofort weg) → im PlayerGui.
- Test: `TestZeiger` 0,5 = x5, 0,44 = x3, 0,05 = x1. Geprüft per `PlaybackLoudness`: x5, x3, x1 (Schnell-Modus), Mitspieler nachgestellt, Musik 1 → 0,28 → 1. Nicht geprüft: Klang mit Ohren, volle Länge von x1–x3 ohne Schnell-Modus im Spiel, zwei echte Spieler.

## Winterkugel mittig (28.12.2026)
- Mitte jetzt (−94, −60) statt (−116, −60). Ort steht an zwei Stellen: `C` in `Bauen/EventPlatz.lua` und `MITTE` (Pfotenfeld) in `StarterPlayerScripts/EventPlatz`.
- Großer Baum + zwei Büsche nach links bzw. hinten versetzt (`PLATZ` in `StartplatzLuft.lua`), Laternen/Bank/Büsche am Querweg um den Eingang verschoben (Attribut `AltX` = Ort ohne Event, „aus“ stellt sie zurück).
- Das fertige Modell wurde verschoben, nicht neu gebaut (sonst danach `Sparsam.lua` nochmal nötig).

## Teaser-Videos für TikTok (28.12.2026)
- `Marketing/Teaser/teaser_bauen.py` baut `1-di-soon.mp4` (2K = 1440x2560, 20 s, 30 fps, stumm; mit Zusatz `ton` eigene Musik, 120 BPM) aus `Aufnahmen/t7–t9.mp4`. Videos liegen nur lokal (gitignored). Schrift: FredokaOne aus dem Roblox-Ordner `content/fonts`. Szenen und Reihenfolge: `PLAN`.
- **Hochformat aufnehmen:** `StudioDeviceSimulatorService`: Handy setzen, `SetResolutionAsync(1920, 1080)` (quer!), dann Orientation LandscapeLeft → Portrait. `video_capture` liefert 768x1376, höchstens 30 s. Danach `StopSimulationAsync()`.
- Im Client: alle ScreenGuis/BillboardGuis aus, `GuiService.TouchControlsEnabled = false`, `DepthOfFieldEffect` aus, Kamera per `BindToRenderStep` (Last + 5), Server-Attribut `WeltTestBis` = 12, `TestSprache` = „en“. Je Szene 1,3 s Vorlauf (Himmel und grobe Stufen wechseln beim Sprung), magentafarbenes Vollbild als Klappe.
- Nicht zeigen: Bestenlisten (Spielername), Winterkugel (endet 18.01.2027).
- `videos_bauen.py <Aufnahmen> <Schrift> <Ziel> wurf|enthuellung|welten|tomorrow|outnow` baut die fünf weiteren Videos (Szenen + Texte stehen in `VIDEOS`), `musik.py` die Musik, `tiktok-texte.md` = Texte und Tage. `t5/t6` = Welten mit englischen Schildern (`t1/t2` haben deutsche, nicht mehr nehmen), `w2/w3` = ganzer Wurf (Behemoth, Wal).
- **Falle:** Mit `TestArt` zeigt die Tierkarte eine falsche Chance (p = 0.001) → Karte nie in Werbung zeigen. Nur Tiere nehmen, die es in der gelandeten Welt gibt.
- **Studio startet nicht** („Anwendung nicht gefunden“, 28.12.): Update unvollständig, Link zeigte auf leeren Ordner. Ältere vollständige `RobloxStudioBeta.exe` in `%LOCALAPPDATA%/Roblox/Versions` direkt mit dem `roblox-studio:`-Link als Argument starten.
- **2K aufnehmen (29.12.):** `SetResolutionAsync(3840, 2160)` statt 1920x1080 → `video_capture` liefert 1536x2752 (Obergrenze von Studio, echtes 4K geht nicht). Lief mit 60 fps.
- Tor Blumenwiese: ein `Pfeiler_Wiese` war verrutscht (70.2, 67.7, 60) → zurück auf (58, 61.8, 45), spiegelgleich zum anderen. Gespeichert als Version 305.
- **Profilbild:** `Marketing/Profilbild/profilbild.py` setzt den Pusteblumen-Fuchs in eine Seifenblase. Freistellen im Testspiel: `TierModelle.bauen` vor eine Wand mit blauer SurfaceGui (LightInfluence 0), Bloom aus.
- **Namenssuche (29.12.2026, Roblox-Suche):** „Catch a Bubble Pet“ und „Catch a Bubble“ dort nicht gefunden; „Catch a Pet“, „Catch a Monster“, „Catch a Baddie“ und mehrere „Blow Bubbles For Animals“ gibt es schon. **Entschieden (29.12.): Der Name bleibt „Bubble Safari“**, nicht nochmal fragen; User soll vor dem Start in TMview nachsehen. Stab-Vorlage für Bild-KI: `Marketing/Vorlagen/seifenstab.png`.
- **Teaser 12 s:** `teaser_bauen.py ... kurz` → `1-di-soon-12s.mp4` (erst Spawn und Läden, dann Welten), Länge passend zum Sound von @baitaseabeast.
- **Spiel-Symbol/Profilbild (29.12.):** `Marketing/Profilbild/neu/symbol.png` (1080×1080), gebaut mit `symbol.py` aus dem ChatGPT-Vorschaubild `vorschaubild.png`; `freistellen.py` braucht das Python aus `HighlightCutter/.venv` (OpenCV).
- **Roblox-Titel:** `Bubble Safari 🫧 Catch Pets` (Creator Hub, trägt der User ein); Videos/Logo nur „BUBBLE SAFARI“.
- **Profilbild Version 2:** `Marketing/Profilbild/neu/symbol2.png` (`symbol2.py`: echte Landschaft aus dem Vorschaubild, bunte Blase, größere Figur); alles zusammen in `Marketing/Profilbild/bubble-safari-profilbild.zip`.
- **Profilbild Version 3 (aktuell):** `neu/symbol3.png` (`symbol3.py`), Figur ganz nah, weil User sie in Version 2 zu klein fand; ZIP enthält nur noch diese + Vorschaubild.
- **Eigener TikTok-Sound:** `musik_soon.py froh|dunkel <wav>` (12 s, 120 BPM, Drop bei 6,5 s auf den Welten-Schnitt), fest ins Video gemischt → TikTok legt daraus „Originalton“ mit eigenem Profil an. **Entschieden (29.12.): User nimmt doch den Sound von @baitaseabeast über „Sound verwenden“**, eigene Musik bleibt als Reserve.
- **Teaser auf das Lied geschnitten:** `teaser_bauen.py ... songlang|songkurz` für „Estilo Horizonte Diamante (Super Slowed)“ (163,8 BPM, Takt 2,9296 s, erster Takt 0,14 s, Bass-Einsatz 11,86 s; gemessen aus Bildschirmaufnahme des Users). Lied wird in TikTok ausgewählt, nie ins Video geschnitten.
- **Ruckeln im Teaser:** `video_capture` liefert ungleichmäßige Bildabstände (13–67 ms, v. a. t9/Spawn). Lösung: `glaetten.py` (HighlightCutter/.venv, OpenCV) rechnet per optischem Fluss + echten Zeitstempeln auf gleichmäßige 60 Bilder/s (`Aufnahmen/glatt/`, ~2,5 min), dann `teaser_bauen.py ... songkurz glatt`. Die anderen fünf Videos (Mi–Sa) sind noch 30 Bilder/s.

- **„My luck is INSANE“ (29.12.):** `insane_bauen.py` → `2-mi-insane.mp4` (1440x2560, 33 s, Spielton, Ende „COMING SOON“). `z1`–`z6` = ein durchgehender Wurf in Zeitlupe, `zton` (bis zur Landung) und `zton2` (ab dem Flug) = in normalem Tempo für den Ton. **Nie auf 30 MB (Chat-Grenze) drücken:** 7 Mbit/s machen den Flug klötzchenartig (User hat es gemerkt); crf 17 = 35 Mbit/s, 144 MB, Übergabe ans Handy über OneDrive. Kein Sprung im Flug (User will alle Welten sehen, auch Blumenwiese und Pilzwald). Damit die Blase nach dem Abschuss im Bild bleibt, für die Aufnahme in `FlugKamera` den `r.halt`-Block aus (`if false and …`) und `grenze = 5`; danach zurück. Einrichtung im Playtest: `zeitlupe/aufnahme.lua`. Der Nachhall des Knalls (`knall.wav`) kommt aus einem Wurf mit normaler Kamera. ffmpeg-Falle: nach `adelay` immer `asetpts=N/SR/TB`, sonst schneidet `atrim` die Pause weg und der Ton läuft zu früh; Knall und Blitz immer nachmessen.
- **„Which one is the rarest?“ (31.12.):** `selten_bauen.py` → `3-do-rarest.mp4` (1440x2560, 22 s, 79 MB): Augen-Montage, dann 1 = Panzerhai (Zeit, Ewig), 2 = Wolkengreif (Götter, Göttlich = **richtige Antwort**), 3 = Yeti (Dimensionsbruch, Geheim), alle drei Tiere, „COMING SOON ON ROBLOX“ (bis 31.12. mittags „SATURDAY“). Aufnahme ohne Wurf über das Attribut `RevealTest`: `zeitlupe/szene.lua`. Studio darf dabei im Lautstärkemixer stumm sein (Wunsch des Users), der Ton ist trotzdem in der Aufnahme. Dunkle Tiere (Void-Hirsch) gehen in der Dimensions-Szene unter.
- **„Which world would you visit first?“ (Fr 1.1. mittags):** `welten_bauen.py` → `4-fr-welten.mp4` (1440x2560, 60 B/s, 25,25 s, 88 MB): eine Kamerafahrt ohne Schnitt durch alle 12 Welten, danach 12 Kacheln mit Nummer („COMMENT YOUR NUMBER“) und „SATURDAY ON ROBLOX“. Aufnahme-Rezept `zeitlupe/weltenflug.lua` (achtfache Zeitlupe, eigene Kamera + Blase, Server braucht `WeltTestBis` = 12). Musik selbst erzeugt (`musik.py`, 140 BPM), Ankunft je Welt auf der Eins: 2,57 s und dann alle 1,71 s, Kacheln ab 21,43 s. Ersetzt `4-fr-mittag-welten.mp4` (1080p, 30 B/s). Bauzeit 2 min (4 Teile gleichzeitig).
- **„Tomorrow“ (Fr 1.1. abends):** `morgen_bauen.py` → `5-fr-tomorrow.mp4` (1440x2560, 60 B/s, 19,25 s, 88 MB): „THIS BUNNY IS WAITING FOR YOU“ → Kamera zurück, alle 90 Tiere („AND SO ARE 89 OTHERS“) → BLOW / FLY / CATCH / COLLECT → acht schnelle Schnitte → „TOMORROW“ ab 15,43 s. Ohne Uhrzeit, weil 10/17 Uhr offen ist. Tiergruppe nur für die Aufnahme gebaut (`zeitlupe/parade.lua`), nicht im Spiel. Die 90 zählen die 6 Winterkugel-Tiere mit. Ersetzt `5-fr-abend-tomorrow.mp4` (1080p, 30 B/s).
- **„Out now“ (Sa 2.1. zum Start):** `start_bauen.py` → `6-sa-outnow-2k.mp4` (1440x2560, 60 B/s, 14,57 s, 75 MB): „SOMEONE LEFT THE GATE OPEN...“, alle 90 Tiere rennen auf die Kamera zu → sechs Welten mit „90 PETS / 12 WORLDS / 1 BUBBLE“ → „GO CATCH THEM!“ → „OUT NOW“ ab 10,28 s. Herde nur für die Aufnahme (`zeitlupe/herde.lua`), nicht im Spiel. Ersetzt `6-sa-outnow.mp4` (1080p, 30 B/s).
- **Echte 60 Bilder/s (Wunsch des Users, bester Weg):** `video_capture` nimmt nur 30/s auf. Deshalb Spiel auf Tempo 0,25 bremsen und Aufnahme schneller abspielen (`Marketing/Teaser/zeitlupe/`: `ZZeit.lua` als ModuleScript nach ReplicatedStorage, `an.lua`, danach `aus.lua` + Prüfsummen vergleichen, dazwischen NIE speichern). Attribute im Client: `ZF` = Tempo (0.0005 = Pause), `ZDauer` = Spielsekunden bis zur Pause; je Aufnahme höchstens 6,7. Die Spielzeit steht als Streifen am unteren Bildrand (`lesen.py`). Halme der Meteor-Szene (`Halm`) stehen beim Landen vor der Kamera, fürs Video ausgeblendet.
- Ganzen Wurf im Hochformat aufnehmen: Server `TestStand` (Speichern aus), `TestArt`, `TestGroesse`, `TestOvercharge`, Client `TestZeiger` 0.5 und `KraftSetzen` 148 (Vulkan), Leertaste löst aus. Vor JEDEM Wurf `PivotTo(0, 6, -2.6)`, sonst steht die Figur am Gehege (dort steht auch der Spielername, nicht zeigen). Szene festlegen: in `PetRevealConfig` kurz `K.SZENEN = { Phoenix = "Meteor" }`, danach zurück. Bei 2K sind die Anzeigen winzig: per RenderStep vergrößern (Balken 2,7, FlugHUD 2,6, Schriftzug 2,5).

## Weltanzeige im Flug (29.12.2026)
- Wie in den Vergleichsspielen des Users: alles oben in der Mitte, **keine Liste links mehr**, kein großer Weltname in der Mitte, keine Meter. `FlugHUD` in `Client.client.lua`: Glücks-Pille, darunter dunkles, seitlich auslaufendes Band mit `U.BIOM_ICON`-Bild und Weltname in Weltfarbe (feste Schriftgröße 40). `weltZeigen(biom)` wechselt mit kleinem Aufspringen und setzt die Größe über `N.hudSkala()`; unter 600 px Breite (Handy hochkant) sitzt die Anzeige tiefer (y 66), damit sie nicht unter den Roblox-Knöpfen liegt.
- Entwürfe: `Konzepte/weltanzeige-flug-idee2.jpg` (gebaut), `weltanzeige-flug-idee.jpg` (Leiste mit 12 Bildern, verworfen). Simulator-Name für das kleine Handy: `iphone_7`.

## Gehege-Looks (Vorschlag 29.12.2026, noch NICHT eingebaut)
- 8 Ausbaustufen (6–20 Plätze) sehen bisher gleich aus. Vorschlag: je 2 Stufen ein Look (Holz / Stein / Kristall / Gold), Zaun + Torbogen wechseln. Bild: `Konzepte/gehege-looks-vorschlag.jpg`, Probe-Bauskript: `Scripts/Bauen/GehegeLooksProbe.lua` (rund 480–740 Teile je Gehege; beim Einbau zu wenigen Meshes zusammenfassen).
- Innen nur flache Deko (Teich), keine Brunnen o. Ä.: Riesentiere stehen sonst mittendrin.
- **Userwunsch 29.12.2026:** Holz, Stein, Gold sind gut; Kristall nicht. **Gehege-Looks dürfen nichts mit den Welten zu tun haben.** Ersatz für Level 5–6: Seifenblasen (rosa-weiße Pfosten wie der Seifenstab, Ringe, Blasen), `Scripts/Bauen/GehegeBlasenProbe.lua`, Bild `Konzepte/gehege-looks-vorschlag2.jpg`.
- **Entscheidung 29.12.2026:** Reihe Holz (1–2, bleibt) → Stein (3–4) → **Silber** (5–6, Seifenblasen verworfen) → Gold (7–8). Vorlagen des Users: `Konzepte/gehege/{stein,silber,gold}.webp` (Tor, Zaun, Ecke, Pfosten, Feld).
- **Gebaut (29.12.2026):** Blender `../Blender/_Skripte/voxel_gehege_looks.py` (Voxel 0,4; Vergleich mit Vorlage: `gehege_vergleich.py`) → Modell 98257411438516, Palette 132692269200146. `Bauen/GehegeLooksVorlagen.lua` (Edit) legt `Stein/Silber/Gold_Tor/_PfostenA/_PfostenB/_Feld` in `BS_Deko` ab (Attribut `Mitte`). `Daten.lua`: `GEHEGE_LOOKS`, `gehegeLook(plaetze)` (6/8 Holz, 10/12 Stein, 14/16 Silber, 18/20 Gold), `zaunBauen` wählt selbst, `torBauen` tauscht Tor + Namensschild-Platz + `TorPfosten`. Server: `lookFeier` (Teile wachsen aus dem Boden, Glitzer) nur beim Kauf. 45–57 Teile je Gehege statt 131.
- **Test:** Attribute `TestStand`="Rosenpfau" (nichts wird gespeichert), dann `DevPlaetze`=6, `DevGeld`; ans `AusbauSchild` stellen, Taste E. Der ProximityPrompt reagiert nur, wenn das Schild im Kamerabild ist.

## Wege am Spawn aus einem Guss (29.12.2026, geprüft und gespeichert)
- `Bauen/WegeBauen.lua` (Edit, zuletzt ausführen, beliebig oft): Rechtecke + Kreise → 0,5-Stud-Raster → `Wege/Netz` mit `Pflaster` (oben 0,4), `Randreihe` (0,45), `Bordstein` (0,75, 1,5 breit) an jeder Außenkante. Kreuzungen bleiben von selbst offen; neuer Weg = Zeile in `RECHTECKE`. Räumt auch Pflanzen von den Wegen.
- Alter Fehler: am Hauptweg links lagen zwei zu lange Bordsteine übereinander und versperrten die Seitenwege.
- Schönere Muster liegen in `Texturen/wege/` (`wege_neu.py`), noch nicht hochgeladen: Ordner ist in Studio nicht freigegeben (Assistant Settings → MCP Permissions → Local file access).
- `OFFEN` = Stelle, an der der Weg ohne Kante auf fremden Boden übergeht (Schneeplatte am Winterplatz).
- Falle: Texturen auf der Oberseite zählen ab der +X/+Z-Kante. Durchgehendes Muster über mehrere Teile: `Offset = (Bezug - Max-Kante) % Kachel`.
- Falle: Ist das Studio-Fenster minimiert, zeigen Testbilder nur die Oberfläche auf Schwarz (oder laufen in den Timeout). Kein Spielfehler.

## Seltenheiten (gebaut 29.12.2026, nicht veröffentlicht)
- 10 Stufen: Gewöhnlich, Ungewöhnlich, Selten, Episch, Legendär, Mythisch, Kosmisch, Geheim, Ewig, Göttlich. Spätere Welten fangen höher an (Vorbild Index von Steal an Egg): Wiese Gewöhnlich–Legendär, Wüste ab Ungewöhnlich, Schnee ab Selten, Vulkan ab Episch, Tiefsee ab Legendär, Void Mythisch–Göttlich. Göttlich gibt es nur in den Welten 9–12.
- **Seltenheit = nur Name und Farbe.** Chance, Verdienst und Länge der Enthüllung hängen am Platz des Tiers in seiner Welt (`t.platz` 1–7 = Reihenfolge in `D.TierListe`, Werte in `D.Platz`). Balance dadurch unverändert. Reihenfolge der Tiere in der Liste also nie einfach tauschen.
- Glücks-Puster = Platz 6–7 (Text „die 2 seltensten Tiere“), Super-Puster = Platz 5–7, Tag 7 = Platz 5, Schnelle Enthüllung = Platz 1–3.
- Schlüssel im Code: `Kosmisch`, `Geheim`, `Ewig`, `Goettlich`. `N.seltenKarte` (NeuUI) = Tierkarte mit Muster, `N.SELTEN_VERLAUF` = Pille, `K.ABLAUF` = Zeiten nach Stufe, `K.STUFEN` = Farben. `K.SZENEN` ist weiter leer.
- Index zeigt **in Studio** alle Tiere farbig (nur Ansicht; Haken und Zähler bleiben echt). Im echten Spiel bleiben nicht gefangene Tiere „???“.
- Nicht geprüft: Handy. Offen: Schritt 3 in `seltenheiten-plan.md`.
- **Enthüllungs-Szenen (geplant, nichts gebaut):** 5 Szenen, zufällig bei Platz 6 und 7 jeder Welt (Entscheidung des Users 29.12.), Meteor ist dabei. Plan Sekunde für Sekunde: `enthuellungs-szenen-plan.md`.

## Szene „Beschwörung der Götter“ (gebaut 29.12.2026, überarbeitet am selben Tag, Studio Version 325, nicht veröffentlicht)
- Module: `SzenenTeile` (gemeinsame Werkzeuge für alle Szenen: Flächen, Himmel, Lichtblitz + Kinobalken als ScreenGui, Teilchen) und `IntroGoetter`. Zufall: `K.SZENEN_ZUFALL` / `K.szene(res)` ab Platz 6, nie zweimal dieselbe (bei zwei Szenen also abwechselnd).
- Quellen: Bilder des Users `Konzepte/cutscene-goetter/`, daraus `UI/szene_goetter_bauen.py` → `UI/goetter/*.png`; Säule `../Blender/_Skripte/szene_saeule.py` → `ReplicatedStorage.SzenenModelle`; Töne `UI/szene_goetter_ton.py` → `UI/szenen/goetter.ogg` (74145498918649).
- `landet = true`: Tier fällt vom Himmel und landet, statt aus der Blase zu springen. `versatz` = Bühne 3000 Studs weiter oben.
- **Fallen:** Beam legt die Bildhöhe entlang des Strahls (Bild drehen, siehe `band2.png`). Vollbild-Flächen im Raum fehlen nach einem Schnitt ein Bild lang → Anzeige nehmen. Luau-`if`-Ausdruck hat kein `end`. Eine zweite Testenthüllung startet nicht, solange die erste offen ist (erst antippen).
- `SzeneLaeuft` (Attribut am Spieler) hält „STUFE ERHÖHT!“ bis nach der Enthüllung zurück; das Banner schrumpft jetzt auf schmalen Schirmen.
- Geprüft in Studio: Behemoth, Wal (riesig), Motte (klein), Panzerhai (Kurzfassung + Überspringen), iPhone 16 Pro hochkant (simuliert), Dimensionsbruch. Nicht geprüft: echtes Handy, Klang mit Ohren.
- **Umbau „Tor + mehr Drama“:** Tor erst zu, zweimal Klopfen von innen, dann fliegt es auf, Tier kommt als Schatten heraus, Augen-Nahaufnahme, Heldenbild, Einschlag. Zeiten oben in `IntroGoetter.lua` (Übergabe 11,2 s, Ende 12,7 s). Neue Bilder: `tuer`, `glutsonne`, `donner`. Türflügel waren vorher fast leer, weil `szene_goetter_bauen.py` die Mitte vor dem Speichern gelöscht hat.
- **Gang aus dem Tor:** 5 Schritte. `schrittuhr(t)` in `IntroGoetter.lua` zählt sie, bei jeder ganzen Zahl setzt ein Fuß auf (`TRITT` = Zeiten für Ton, Staub, Wackeln). Die Schrittlänge kommt aus der Beinlänge (`ctx.beinlang`), der Weg richtet sich danach, sonst rutschen oder trippeln die Füße. Haltung (Gewicht, Einsinken, ruhiger Kopf) in `PetRevealController.lua` bei `bild.gang`; Tiere aus `K.SCHWEBT` oder ohne Beine gleiten (`bild.gleitet`). Unter dem Tor liegt eine echte Treppe aus Teilen. Geprüft: Behemoth, Skeletthirsch, Rosenpfau, Panzerskorpion, Panzerhai, Wal; Behemoth und Wal auch hochkant.
- **Bilder laden erst beim Zeichnen:** Ein Bild, das noch nie zu sehen war, ist beim ersten Mal kurz ein eckiger Kasten. Darum hängt `SzenenTeile` jedes unbenutzte Bild klein und fast unsichtbar vor die Kamera (`Tl.vorladen` = Kamera-CFrame). Ebenso hält `PetAnimationController:dunkel()` die Tierhaut warm, sonst ist das Tier nach dem Schatten kurz grau. In neuen Szenen beides nutzen.
- Hochformat: Tor-Kamera höchstens 1,18-fach zurück, Augen-Nahaufnahme bis 2,2-fach weiter weg, vorderste Wolke höher.
- Nach dem Umbau geprüft: Behemoth (1920x1080), Wal riesig + Motte klein (iPhone 16 Pro hochkant, simuliert), Kurzfassung, Überspringen, „Ruhige Kamera“ + „Weniger Lichtblitze“ an (läuft ohne Fehler).
- Simulator: `SetDeviceAsync("iphone_16_pro")`, `SetOrientationAsync(Enum.ScreenOrientation.Portrait)`, danach `StopSimulationAsync()`.

## Szene „Meteoriteneinschlag“ (gebaut 29.12.2026, Studio Version 334, nicht veröffentlicht)
- Modul `IntroMeteor` (Zeiten oben in der Datei; Übergabe 13,7 s, Ende 15,3 s). Ablauf: Blase wird platt gedrückt wie eine Feder → schießt durch die Wolken → Stille im All → Riesen-Meteorit, Augen in der Höhle → Ritt durch Feuer → Einschlag → Augen nah → Schale platzt, Tier mit zwei schweren Tritten.
- **Immer volles Tempo (30.12., Studio Version 360, nicht veröffentlicht):** Mit „Schnelle Enthüllung“ + bekanntem Tier lief die Szene doppelt so schnell (`ctx.short`), das war dem User zu hektisch → in `IntroMeteor` entfernt, vorspulen geht per Klick. Die anderen vier Szenen (Dimension, Götter, Zeit, Küken) haben `ctx.short` = 2x noch.
- Bilder: `UI/szene_meteor_bauen.py` → `UI/meteor/`. Modelle: `../Blender/_Skripte/szene_meteor.py` → Asset 122345469471553, in Studio `ReplicatedStorage.SzenenModelle.Meteor`. Töne: `UI/szene_meteor_ton.py` → `UI/szenen/meteor.ogg`, Asset 121835298465296.
- `PetRevealController`: Szene darf die Blase stauchen (`bild.stauch`, `bild.zittern`).
- **Gelernt:** Kraterrand flach halten und beim Ausbruch absenken, sonst verdeckt er Augen und Beine. Höhle als fast schwarzes Neon, sonst sieht man Nähte. Rauch sparsam, sonst ist das Tier weg. Beim Schnitt ins All Teilchen löschen (`Clear`).
- **Testen:** Kurzfassung kommt nur, wenn das Tier nicht neu ist; im Testfeld mit `Ewig` statt `Goettlich` (dort gilt jede zweite Seltenheit als neu). Wartezeit zwischen Aufnahme-Start und -Stopp in EINEN Befehl, parallele `sleep` laufen gleichzeitig.
- Geprüft: Voidbehemoth quer und hochkant (iPhone 16 Pro), Sternenfresserwal, Nebelschlange, Wurzelgeistelch (ruhige Kamera + wenig Blitze), Panzerskorpion (kurz), Phoenix (übersprungen). Alle in der Pilzwelt.
- **Ritt = echter Sturzflug über die Karte** (Wunsch des Users, vorher gemaltes Bild `insel`, das wird nicht mehr benutzt): `sturz(x)` in `IntroMeteor` gibt Ort und Blick, Ziel ist immer der Landeplatz. `result.versatz` ändert sich jedes Bild, dadurch setzt `PetRevealCamera:schnitt` die Kamera hart und sie hinkt nicht nach. Meer = 9 Neon-Platten + 3 Dunstwände, Wolkenbänke über den Kanten der Karte, nur im Ritt sichtbar (geparkt mit Transparency 1, sonst hängt eine Platte am Himmel).
- Kamera-Attribut `StimmungZ`: `WeltStimmung.client.lua` hält damit Himmel und Licht der Landewelt fest, solange die Kamera über andere Welten fliegt. `destroy` löscht es.
- Ritt geprüft bei z = 250, 900, 2500, 10900 und hochkant. Offen: im Void steht nach der Szene kurz Deko (rosa Block) vor der Kamera, wenn das Tier groß ist.
- **Planet im Weltall = unsere echte Karte**: `UI/szene_meteor_planet.py` setzt sechs Fotos aus dem Spiel (`UI/meteor/quelle/k1-k6.jpg`: Wiese, Pilzwald, Schnee, Kristall, Vulkan, Void) gebogen auf den Planeten und schreibt `rand1`/`rand2`. Immer NACH `szene_meteor_bauen.py` aufrufen, das malt sonst die alten Inseln zurück. Sieht die Karte einmal anders aus: Fotos neu machen (Kameradaten stehen im Skriptkopf).
- **Falle Nebel:** Die `Atmosphere` mischt das Himmelsbild der Welt über alles Ferne (im All schimmerten Pilze durch, auch vor einer dichten Wand). Deshalb schaltet `nebel(false)` Density und Haze bei Flug und Weltall auf 0; danach und in `destroy` kommen die alten Werte zurück (Überspringen geprüft). Gilt für jede Szene mit Bildern weit weg von der Kamera.

## Szene „Eingefrorene Zeit“ (gebaut 29.12.2026, Studio Version 337, nicht veröffentlicht)
- Modul `IntroZeit` (Zeiten oben in der Datei; Übergabe 13,0 s, Ende 14,6 s). Ablauf: Blase wabert und platzt → TOCK, Welt grau, Fahrt durch stehende Tropfen → Augen im Königstropfen → durch die Wasserhaut in den Ozean, Tier schwimmt als Schatten heran, 3 Ticks → Zeit rückwärts, Tropfen bauen das Tier aus Wasser → Glanz → Riesenwelle rollt über die Kamera, echtes Tier, Regen, Regenbogen.
- Bilder: `UI/szene_zeit_bauen.py` → `UI/zeit/` (Vorlagen `Konzepte/cutscene-zeit/bild-*.webp`). Töne: `UI/szene_zeit_ton.py` → `UI/szenen/zeit.ogg`, Asset 118378318245916.
- **Buntes Wasser in grauer Welt:** `ColorCorrection` entfärbt alles im 3D-Raum, auch Beams. Deshalb ist das Wasser eine Anzeige: `Tl.anzeige(bild, ebene)` und `Tl.setz(...)` in `SzenenTeile`, `punkt(p)` in `IntroZeit` rechnet Weltpunkte auf den Bildschirm um. Dafür braucht das ScreenGui `ScreenInsets = None` (Handy-Kerbe).
- Neue Felder für `result`: `grau` (0..1 Welt entfärben), `wasser = {x, glanz}` (Tier aus Wasser, wächst von unten; `PetAnimationController:wasser`), `schattenfarbe` (Schatten nicht schwarz, Stoff statt Glanz), `schwimmt` + `gier` (paddelt, Drehung in Grad), `still` (Funken der platzenden Blase weg).
- **Falle Blitz:** `ease(z) * pulse(t, z + 0.03, …)` ist genau am Schnitt 0, weil `pulse` vorher 0 liefert. Man sah das Tier ein Bild lang weiß. `schlag(z, halt, weg)` in `IntroZeit` hält das Licht.
- **Falle Prüfen:** `execute_luau` setzt am Ende die Kamera zurück, ein Bildschirmfoto direkt danach zeigt den falschen Ort. Szenen nur per `video_capture` prüfen, Start mit `task.delay`.
- Geprüft: Voidbehemoth (quer + iPhone 16 Pro hoch), Sternenfresserwal gewaltig hoch, Kristallmotte klein hoch, Phönix, Nebelschlange (kurz, ruhig, wenig Blitz), Überspringen im Ozean (Nebel und Glanz kommen zurück), 60 Bilder/s am PC. Der letzte Abstand des Wals im Ozean (hoch) wurde nach dem Test vergrößert und nicht noch einmal angesehen.

## Szene „Falsche Enthüllung“ (gebaut 29.12.2026, Studio Version 340, nicht veröffentlicht)
- Modul `IntroKueken` (Zeiten oben in der Datei; Übergabe 14,6 s, Ende 16,3 s). Ablauf: Blase macht plopp, Küken fällt auf den Po → TA-DAA mit Lampen, Schild, Konfetti → Grille, Lampen gehen aus → das echte Tier steht als Berg dahinter auf → drei Blitze, Augen gehen an → Großaufnahme mit Spiegelung → Panik (3 Fassungen, ausgelost) → Tier springt aus dem Bild → Schatten von oben, Schirm → Wolkenwirbel → Einschlag, Küken klatscht an die Scheibe.
- Teile: `Blender/_Skripte/szene_kueken.py` → `ReplicatedStorage.SzenenModelle.Kueken` (22 MeshParts, Maß 1 = Breite des Kükenkörpers). `kueken(cf, g, Q, p)` setzt das ganze Küken aus einer Haltung `p`, `haltung(t)` liefert sie zu jedem Zeitpunkt.
- Bilder `UI/szene_kueken_bauen.py`, Töne `UI/szene_kueken_ton.py` (Audio 93452031899035).
- **Blick nach oben spielt 330 Studs über der Karte** (`HOCH`): am Boden hingen Brücken, Pilze und im Void ein Mond vor dem fallenden Tier.
- **Hochkant** steht das Schild über dem Küken statt daneben (`hochkant`), sonst ist es abgeschnitten.
- **Deko vor der Kamera (alle Szenen):** Fernsicht-Streifen werden erst nach dem Flug geladen, `putz:suchen` lief zu früh. `PetRevealController` sucht deshalb bei 1,2 s und 5 s nochmal (`suchZeit`). Damit ist auch der rosa Kristall im Void weg.

## Enthüllungs-Szene „Dimensionsbruch“, zweite Fassung (29.12.2026, Place-Version 345, nicht veröffentlicht)
- Die alte Fassung (5 s, flache Bilder vor der Linse) wirkte neben den anderen vier langweilig. `IntroDimensionBreak` ist komplett neu (Zeiten oben in der Datei; Übergabe 12,95 s, Ende 14,45 s, `landet = true`). Ablauf: `enthuellungs-szenen-plan.md`, Szene 1. Die alten Dateien in `UI/szenen/dimensionsbruch/` gehören zur ersten Fassung.
- Bilder: `UI/szene_dimension2_bauen.py` → `UI/dimension/` (Welten-Scherben sind Ausschnitte der Biom-Konzeptbilder). Töne: `UI/szene_dimension2_ton.py` → `UI/szenen/dimension.ogg` (Asset 70438234845008).
- Inseln: `ReplicatedStorage.SzenenModelle.Welten` = Kopien aus `FernMeshes.F1` (mittlere Stufe) mit Textur und Farbe der echten Kartenteile, je Modell ein `_G`-Teil (Leuchten); auf schwachen Handys nur 8 statt 12.
- Augenfarbe hinter dem Riss: Tiere mit weißen Augen bekommen Gold, sonst wäre die Iris nur grau.
- **Weißer Kasten beim ersten Zeigen, jetzt für alle Szenen gelöst (`SzenenTeile`):** Ein Bild bleibt unsichtbar, bis es wirklich geladen ist (`GetAssetFetchStatus` + `ImageLabel.IsLoaded` einer 2-Pixel-Anzeige, die das Bild auch im Speicher hält). Beams mit 98,5 % Durchsichtigkeit luden nicht zuverlässig vor; große Bilder vorher in voller Größe mit 97 % mitlaufen lassen. Die Prüfung muss ab Szenenbeginn laufen, sonst fehlt nach einem Schnitt kurz der Hintergrund.
- Geprüft in Studio: Behemoth (Pilzwald), Sternenfresserwal (Void), Phönix hochkant (iPhone 16 Pro simuliert), Skeletthirsch (Kurzfassung), Überspringen, 60 Bilder/s, Zeit-Szene nach der Änderung am Werkzeug. Nicht geprüft: echtes Handy, Klang mit Ohren.
