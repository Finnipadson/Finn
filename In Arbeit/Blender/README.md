# Blender-Modelle

Alle Blender-Szenen (Blender 5.3, Eevee), nach Gruppen sortiert.

## Ordnerstruktur

```
Blender/
├── Blockfiguren/     ← Figuren im stud-style, gebaut mit /blockfigur
│   └── <Name>/       <name>_build.py, <name>.blend, Konzept/, Renders/, evtl. roblox/
├── BubbleSafari/     ← Tiere + Deko für das Roblox-Spiel „Bubble Safari“
│   ├── Pets/         24 Pets als Blockfiguren (_petkit.py, je <Name>/ mit Bauskript + .blend)
│   ├── VoxelBaum/    Deko, Läden, Böden, Texturen und ALLE FBX-Exporte (1 Einheit = 1 Stud)
│   └── _Alt_Voxel/   alte Voxel-Versionen (29.11.) von 7 Pets mit Textur-Atlas – aktuell sind die in Pets/
├── Einzelmodelle/    ← ältere, einzeln gebaute Figuren (60-fps-Loops)
├── _Skripte/         ← Bauskripte für BubbleSafari/ und Einzelmodelle/
├── _Skill/           ← Quelle der Block-Figuren-Skills (+ zip)
└── README.md
```

**Neues Modell:** Ordner `<Gruppe>/<Name>/` mit `<name>.blend` und `Renders/` anlegen.
**Ordnung halten:** Nur die letzte Testrunde (`v<N>_…`, `…_v<N>`) in `Renders/` behalten, ältere vor dem Commit löschen.
Video-Ausgabe in der .blend relativ eintragen (`//Renders/…`), dann überlebt sie das Verschieben. `*.blend1` ist ignoriert.

## BubbleSafari-Pets (24 Tiere, Blockfiguren-Bauweise wie der Hirschkönig)

`BubbleSafari/Pets/<Name>/<name>_build.py` + `<name>.blend` + `Renders/` (hero, sheet, score, vergleich). **Ohne Plattform.**
Vorlagen: `BubbleSafari/Konzepte/ansichten-<welt>.webp` (je 4 Tiere, Zeilen FRONT | SIDE | BACK | TOP). Gemeinsamer Baukasten `Pets/_petkit.py`
(ybody/zbody-Mauerwerk, pillow, limb, eye, lf, puffs, toadstool, bp.gem …). Übersicht: `BubbleSafari/Pets/uebersicht_alle_pets.png`.
Ablauf je Tier: `python _Skripte/pet_mass.py <welt> <zeile> <png>` (Maße) → Bauskript → `bash _Skripte/go_pet.sh <Name> still` (Scores + `vergleich.png`) → `… all` (speichert .blend).

| Welt | Überdeckung vorne/Seite/hinten in % |
|---|---|
| Wiese | Wiesenhase 92/84/90, Bluetenlamm 82/82/84, Blumenigel 90/84/90, Loewenzahnfuchs 87/81/87 |
| Pilzwald | Moosmaus 87/82/85, Pilzkroete 86/85/85, Pilzhutwaschbaer 84/82/85, Moosdachs 85/83/84 |
| Sumpf | Seerosenfrosch 88/86/88, Schilfente 84/81/80, Moosschildkroete 82/83/81, Nebelotter 80/83/82 |
| Wüste | Fennek 86/82/85, Kamel 81/83/86, Chamaeleon 82/80/82, Wuestenschildkroete 83/80/84 |
| Schnee | Pinguin 82/80/83, Schneeeule 82/80/83, Polarfuchs 80/80/83, Seehund 82/82/83 |
| Kristall | Kristallmaus 81/83/82, Gluehfledermaus 82/80/81, Edelsteinschildkroete 90/86/88, Kristallechse 83/81/82 |
| Wiese (selten) | Bluetenhirsch 79/76/79 (eigenes Blatt `ansichten-bluetenhirsch.webp`, Bodenschatten aus der Konzept-Maske entfernt); Rosenpfau 87/76/86 (Faecher als gebogener Kegel aus 11 Augenfedern + 10 Unterfedern) |

Runde 4 (06.12.2026, Ziel ≥ 80 in jeder Ansicht): Die SIDE-Kästen der meisten Blätter sind leicht gedreht gezeichnet (beide Augen sichtbar). Bei diesen
Tieren wird die Seite im Blattwinkel gemessen: `side_az=70` in `pk.main` (Modus `scan` misst 90/80/70/60/50°). Feinabgleich ganzer Teile ohne
Geometrie-Umbau über `moves={"Head": (dx, dy, dz), …}` (px). `gaps=True` nimmt die Lücken zwischen den Beinen aus der Konzept-Maske
(nur bei Tieren ohne weißes Fell, sonst frisst es Fell weg; bisher Kamel; `gaps=0.3` wirkt nur im unteren Drittel). Alle 24 jetzt überall ≥ 80.
Gluehfledermaus: Der Scanner hatte ihren FRONT-Kasten links abgeschnitten (Spaltengrenze global) – korrigiert mit
`python _Skripte/scan_fix_front.py <welt> <zeile> <px> [save]` (auch Edelstein-/Wuestenschildkroete); ihre Seite ist im Blatt stärker gedreht (`side_az=50`).

Stand 06.12.2026: alle 24 nach `Konzepte/details-<welt>.webp` überarbeitet (Liste `Pets/UEBERARBEITUNG.md`). Übersicht neu bauen: `python _Skripte/pet_uebersicht.py`.
Prüfen (Runde 3): `check.png` = Konzeptzeile (3/4 | FACE | DETAIL A | DETAIL B), darunter Modell (hero | face | detA | detB), unten Seite | Draufsicht.
DETAIL-Kacheln über `shots=[(ziel_px, azimut, elevation, breite_px), …]` in `pk.main`. Farben: `python _Skripte/pet_farben.py <Tier>` (ΔE, Ziel < 10).
Neue Bausteine: `ohr`, `pfote`, `auge_gelb`, `braue`, `kristall(e)`, `moos2`, `moss_drip`, `sprout`; Testbild `_Skripte/kittest/kittest.py`. Plan: `BubbleSafari/Pets/DETAILPLAN.md`.
Schwächen: Seitenwerte bei Kamel, Glühfledermaus und Kristallechse niedrig, weil die SIDE-Ansicht im Blatt schräg (3/4) ist und die Konzept-Maske Beinlücken füllt; weiße Materialien glänzen etwas.

## Blockfiguren

| Modell | Inhalt | Animation |
|---|---|---|
| Pfauenkoenig | Gekrönter Pfauenkönig (Boss) im stud-style aus `Konzept/pfauenkoenig_konzept.webp` + `pfauenkoenig_details.webp`; gemessen gebaut, IoU vorne/Seite/hinten 94/83/93 %. Hals, Kopf, Unterschnabel, Krone, Anhänger, Flügel, Beine und alle 11 Radfedern einzeln bewegbar; Achteck-Platte `plates.royal_shrine`. Bau: `Pfauenkoenig/pfauenkoenig_build.py` | 180 Frames @ 30 fps (Beine mit Knie- und Fußgelenk, `leg_rig.py`): scharrt, verneigt sich und zieht das Rad halb ein, reißt Rad und Flügel mit einem Schrei auf; Augen leuchten nacheinander, Federn wachsen aus der Platte (`plates.animate_royal_shrine`). `Pfauenkoenig/Renders/Pfauenkoenig_royal.mp4` |
| KristallSphinx | Geflügelte Tempelkatze mit Pharaonentuch aus `Konzept/kristallsphinx_konzept.webp` + `kristallsphinx_details.webp`; gemessen gebaut, Überdeckung vorne/Seite/hinten 86/82/82 %. 14 Kristalle, 16 Krallen, je Flügel 10 lange Federn. Kopf, Unterkiefer, Ohren, Ohrringe, Tuchenden, Beine (Hüfte/Knie/Fuß), Flügel, jede lange Feder und der Schwanz einzeln bewegbar; Tempel-Platte `plates.temple_shrine`. Bau: `KristallSphinx/kristallsphinx_build.py` (Preset abyss) | 180 Frames @ 30 fps: atmet, schaut zur Seite, scharrt mit der linken Pranke, hebt sie und stampft bei Bild 104 auf, zwei Flügelschläge und Brüllen; Lichtwelle läuft von der Pranke durch die Platte (`plates.animate_temple_shrine`), Obelisk-Spitzen steigen und drehen sich. `KristallSphinx/Renders/KristallSphinx_abyss.mp4` |
| YetiKoenig | Brüllender Eisaffen-König im Fäuste-Stand aus `Konzept/yetikoenig_konzept.webp` + `yetikoenig_details.webp`; gemessen gebaut, Überdeckung vorne/Seite/hinten 89/88/86 %. Fell aus einzelnen spitzen Blättern (`coat` / `blade` im Bauskript), 10 Rücken-, 10 Schulter-, 6 Unterarm- und 5 Kronenkristalle, 7 violette Edelsteine. Kopf, Unterkiefer, Arme, Schulterpanzer, Unterarme, Fäuste, Beine, Füße und 3 Stoffbahnen einzeln bewegbar; runde Eisplatte `plates.frozen_shrine`. Bau: `YetiKoenig/yetikoenig_build.py` (Preset abyss) | `YetiKoenig_abyss.mp4` (7 s: duckt sich, richtet sich auf, trommelt 6x auf die Brust, schlägt beide Fäuste auf den Boden, Lichtwelle und Eisspitzen, Frostatem) |
| Kristalldrache | Brüllender Kristalldrache mit halb offenen Flügeln aus `Konzept/kristalldrache_konzept.webp` + `kristalldrache_details.webp`; gemessen gebaut, Überdeckung vorne/Seite/hinten 83/85/85 %. Alle Maße im Bauskript sind Pixel des Konzeptblatts (`p3`). Kopf, Unterkiefer, 4 Hals- und 5 Schwanzglieder, Schwanzspitze, Schulterpanzer, dreiteilige Beine, Flügel und Flügelspitzen einzeln bewegbar; Sechseck-Platte mit Dracheneiern `plates.dragon_shrine`. Bau: `Kristalldrache/kristalldrache_build.py` (Preset void) | `Kristalldrache_void.mp4` (7 s, Kristallbrüllen: Licht wandert vom Schwanz in Hörner und Augen, er stampft auf, Kristallstrahl mit Flügelschlag, Lichtwelle in den Sechsecken, Eier wackeln) |
| Knochendrache | Untoter Knochendrache mit zerrissenen Flügeln und Kristallherz aus `Konzept/knochendrache_konzept.webp` + `knochendrache_details.webp`; gemessen gebaut, Überdeckung vorne/Seite/hinten 81/69/80 % (Seite: Blatt zeigt den Leitfinger höher als vorne und versetzte ferne Beine). Alle Maße im Bauskript sind Pixel des Konzeptblatts (`p3`). Kopf, Unterkiefer, 5 Hals- und 6 Schwanzglieder, Schwanzspitze, Schulterpanzer, dreiteilige Beine, Flügel und Flügelspitzen einzeln bewegbar; Friedhofs-Platte mit Schädelhaufen `plates.grave_shrine`. Bau: `Knochendrache/knochendrache_build.py` (Preset void) | `Knochendrache_void.mp4` (7 s, Seelenbrüllen: Herz schlägt schneller, grünes Licht läuft durch die Knochen, Zähne klappern, er stampft auf, Seelenflammen mit Geisterschädeln, Schädelhaufen klappern) |
| Kirschdrache | Chinesischer Kirschblüten-Drache (Boss, flügellos, 4 Beine) aus `Konzept/kirschdrache_konzept.webp` + `kirschdrache_details.webp`; gemessen gebaut, Überdeckung vorne/Seite/hinten 75/65/70 % gegen das erste Blatt; Körper, Schwanz und Hinterteil nach dem Körperblatt `Konzept/kirschdrache_koerper.webp` (aufrechter Schwanz mit Goldring, Fontänen-Quaste und Knoten, Blüten oben auf dem Rücken, Blüte am Schwanzansatz, große Schenkelbüschel, Bauchplatten mit Fugen); Hals als hohes S mit cremefarbener Kehle (Seite: Blatt zeigt die Hinterbeine doppelt, Mähne/Geweih höher). Alle Maße im Bauskript sind Pixel des Konzeptblatts (`p3`). Kopf, geöffneter Unterkiefer, 2 Hals-, Körper- und 4 Schwanzglieder, Laternen, Knoten, Schwanzquaste und Beine (`leg_rig`) einzeln bewegbar; Kirschblüten-Hof-Platte `plates.blossom_court`. Bau: `Kirschdrache/kirschdrache_build.py` (Preset studio) | noch nicht animiert |
| Hirschkoenig | Gekrönter Wald-Hirsch (Boss) im stud-style aus `Konzept/hirschkoenig_konzept.webp` + `hirschkoenig_details.webp`; gemessen gebaut, IoU vorne/Seite/hinten 83/84/82 %. Hals, Kopf, Ohren, Geweihe, Schultern, Beine und 9 Umhang-Bahnen einzeln bewegbar; eckige Platte `plates.forest_shrine`. Bau: `Hirschkoenig/hirschkoenig_build.py` | 180 Frames @ 30 fps (Beine mit Knie- und Fußgelenk, `leg_rig.py`): scharrt mit dem Huf, verneigt sich, stampft und wirft das Geweih hoch; Kristalle und Blätter wachsen, Blätterwirbel (`plates.animate_forest_shrine`). `Hirschkoenig/Renders/Hirschkoenig_forest.mp4` |
| Hummerkoenig | Gekrönter Lava-Hummer (Boss) im stud-style aus `Konzept/hummerkoenig_konzept.webp` + `hummerkoenig_details.webp`; gemessen gebaut, IoU vorne/Seite/hinten 83/79/82 %. Kopf, Fühler, Antennen (je 4 Teile), Arme, Scheren, Finger, Beine, Schwanz und Fächer einzeln bewegbar; Platte `plates.lava_shrine`. Bau: `Hummerkoenig/hummerkoenig_build.py` | 180 Frames @ 30 fps: Scheren schnappen links und rechts, Drohpose, Schlag mit Lava-Ausbruch; fließende Lava (`plates.animate_lava_shrine`). `Hummerkoenig/Renders/Hummerkoenig_lava.mp4` |
| Mammut | Eis-Mammut mit Schneeflocken-Krone im stud-style aus `Konzept/mammut_konzept.webp` + `mammut_details.webp`; gemessen gebaut, IoU vorne/Seite/hinten 94/88/87 %. Kopf, Ohren, 4 Rüssel- und 3 Schwanzteile, Beine und Banner einzeln bewegbar; Platte `plates.frost_shrine`. Bau: `Mammut/mammut_build.py` | 180 Frames @ 30 fps: atmet, bäumt sich auf, trompetet Schnee, stampft; Lichtringe + Eisspitzen aus der Platte (`plates.animate_frost_shrine`). `Mammut/Renders/Mammut_frost.mp4` |
| Kraken | Kraken-König mit Krone und 8 Tentakeln im stud-style aus `Konzept/kraken_konzept.webp` + `kraken_details.webp`; gemessen gebaut, IoU vorne/Seite/hinten 86/65/84 % (Seitenansicht des Blatts widerspricht den anderen Ansichten). Körper, Schnabel, Ohren und 4 Teile je Tentakel einzeln bewegbar; Platte `plates.trident_shrine`. Bau: `Kraken/kraken_build.py` | 180 Frames @ 30 fps: schwebt mit schlängelnden Tentakeln, bäumt sich auf, schlägt zu; Lichtringe + Blasen aus der Platte (`plates.animate_trident_shrine`). `Kraken/Renders/Kraken_deep.mp4` |
| Walhai | Walhai mit Dreizack-Wappen im stud-style aus `Konzept/walhai_konzept.webp` + `walhai_details.webp`; gemessen gebaut, IoU vorne/Seite/hinten 90/92/88 %. Kopf, Kiefer, Brustflossen, 2 Rumpf- und 3 Schwanzteile sind einzeln bewegbar; Ozean-Platte `plates.ocean_shrine`. Bau: `Walhai/walhai_build.py` | 180 Frames @ 30 fps: schwimmt, bäumt sich auf, schnappt zu; Wasserwelle + Spritzer aus dem Becken (`plates.animate_ocean_shrine`). `Walhai/Renders/Walhai_deep.mp4` |
| Kristallkerberus | **Version 2 (22.12.2026)**, komplett neu nach `Konzept/kristallkerberus_konzept.webp`, `…_details.webp` und `…_ansichten.webp` (8 Ansichten); Überdeckung vorne/Seite/hinten 92/83/81 % (Seite: Blatt zeichnet das ferne Hinterbein versetzt, gebaut symmetrisch; hinten: Blatt zeichnet die Figur schmaler als vorne). Körper in Pixeln von Blatt 1 (`p3`), Kopf in Pixeln der Detailkästen (vorne + Seite teilen die Zeilen), ein `head` dreimal gesetzt. Neue Bausteine im Bauskript: `fur` (Fellblatt mit Grat + Tuschlinie `ink=`), `leafc` (gebogenes Kristallblatt), `bricks` (Mauerwerk mit Pixel-Fugen), `cry`, `claw_`, `frame4`. Einzeln bewegbar: 3 Köpfe, 3 Unterkiefer, 3 Hälse, 4 Beine mit Knie (`Leg` > `Shank` > `Foot`), Schwanz + Schwanzspitze. Hinterkopf/Nacken = glatte Steinreihen am Kopf-Teil (`NB`-Profil in `head`, dreht mit dem Kopf mit); Vergleichsbild von hinten mit Modus `neck`. View Transform „Standard“ statt PBR Neutral (sonst wird das Blau schwarz). Bau: `Kristallkerberus/kristallkerberus_build.py` (Preset studio, auch abyss; Modus `quick` = nur Vergleichsbilder) | **Animiert (22.12.2026):** 7-s-Schleife (210 Bilder, HIT 104), `Renders/Kristallkerberus_abyss.mp4`. Köpfe schauen einzeln, rechter und linker Kopf knurren nacheinander (`SOLO`), Licht läuft vom Schwanz in die Kronen, linke Vorderpfote stampft (IK), alle drei Köpfe speien Kristallsplitter (`_shards`), Platte antwortet (`_plate_anim`: Lichtringe, Kristalle, Zahnradblöcke). Clip parallel rendern: Modus `clip` mit `KK_RANGE=1-70` usw. als PNG, dann ffmpeg; Einzelbilder: Modus `frames` + `KK_FR`. Roblox-Export noch offen (vor `animate()`) |
| Hydra | Fünfköpfiger Lavadrache (Boss) im stud-style aus `Konzept/hydra_konzept.webp` + `hydra_details.webp`; gemessen gebaut, IoU vorne/Seite/hinten 83/84/81 %. Köpfe, Kiefer, Hälse, Flügel, Beine und Schwanz sind einzelne Teile mit Gelenk; Lava-Platte `plates.lava_rift`. Bau: `Hydra/hydra_build.py` | 180 Frames @ 30 fps: vier Köpfe speien nacheinander Feuer aus dem Maul (`effects.fire_breath`), dann der große + Lava-Welle in der Platte (`Renders/Hydra_ember.mp4`); kein Roblox-Export |
| Kristallhai | **Version 2 (2026-12-02)**, komplett neu nach `Konzept/kristallhai_konzept.webp` (84/89/81 %): geschliffene Kristallflossen (`bp.leaf`), Panzerringe, Maul mit Zunge, Platte aus dem Konzept (`plates.tide_shrine`). Bau: `Kristallhai/kristallhai_build.py`. Achtung: `Kristallhai/roblox/` ist noch der Export der alten Version 1 | 180 Frames @ 30 fps: schwimmt, reißt das Maul auf, schnappt zu; Licht läuft bis in die Schwanzflosse, Bodenplatten schlagen eine Welle, Kristalle splittern (`plates.animate_tide_shrine`). `Kristallhai/Renders/Kristallhai_crystal.mp4` |
| Kristallskorpion | **Version 3 (2026-12-02)**, komplett neu nach `Konzept/kristallskorpion_konzept.webp` (Überdeckung vorne/Seite/hinten 83/78/82 %): Panzerblöcke mit Noppen, geschliffene Kristalle (`bp.cut`), Kristallscheren (`bp.claw`), 6 Beine mit Gelenken (laut Draufsicht 3 je Seite), Kristallhöhlen-Platte (`plates.crystal_cave(mats=)`, Konzept `Konzept/kristallskorpion_platte_konzept.webp`). Bau: `Kristallskorpion/kristallskorpion_build.py` (Preset void) | 180 Frames @ 30 fps: trippelt, schnappt mit den Scheren, hebt sie und sticht bei Bild 104 zu; Energiewelle in der Platte. `Kristallskorpion/Renders/Kristallskorpion_void.mp4`. Roblox: `roblox/` und Asset 139350540621903 in „Pets Testen“ sind noch ALTE Versionen |

## Bubble Safari

Details (Upload-IDs, Export): `../BubbleSafari/CLAUDE-NOTIZEN.md`. Bauskript je Tier: `_Skripte/<tier>.py`, Konzepte: `../BubbleSafari/Konzepte/`.

| Modell | Inhalt | Animation |
|---|---|---|
| VoxelBaum | Runder Voxel-Baum (TVA-Stil) für Bubble Safari: 0,5-Stud-Würfel, Wolken-Krone aus Ballen + Rauschen, Stamm mit Wurzeln/Ast; Farben über 8×8-Paletten-Textur (Biome per Palette tauschbar), FBX für Roblox | – |
| Kristalldrache | Kristall-Drache fuer Bubble Safari nach Konzeptblatt: facettierter Metaball-Koerper, Panzerplatten, Kristalle mit Verlauf (Atlas), Fluegel; Export in Roblox-Teile ≤18k Dreiecke | – |

| Biom | Tiere (Seltenheit) |
|---|---|
| Kristallhöhle | Kristallmaus, Leuchtfledermaus (gewöhnlich), Edelsteinschildkroete (ungewöhnlich), Kristallechse (selten), Kristallwolf (episch), Kristallmotte (legendär; `Kristallmotte_Paket` = Szene mit Vergleichsbildern dazu), Kristalldrache |
| Wüstenoase | Fennek, Kamel (gewöhnlich), Chamaeleon (ungewöhnlich), Wuestenschildkroete (selten), Karakal (episch), Panzerskorpion (legendär), Sphinxkatze (mythisch) |

## Einzelmodelle

| Modell | Inhalt | Animation |
|---|---|---|
| Steinwolf | Stein-/Lava-Wolf, Glüh-Risse, Spiralen, Energiebänder, Blitze | 300 Frames @ 60 fps, Atmen/Knurren, Angriffssprung |
| Lavadrache | Lava-Drache: glatter Metaball-Körper + Skelett, Flügel-Armatures, Schuppenreihen, Stacheln, Kristallkrallen | 300 Frames @ 60 fps, Flügelschlag, Schwanzwelle, Feuerspucken (Frame ~140–246) |
| Skorpion | Violetter Kristall-/Schatten-Skorpion: glatter Metaball-Körper + Skelett, Kristall-Sichelscheren, glühender Stachel, Panzerplatten, Ketten-Ringe, Splitter, Nebel, Runenkreis im Boden | 300 Frames @ 60 fps, Schwanz pendelt + Stich nach vorne über den Kopf (Frame ~170–250) mit Giftstrahl (207–234), Scheren-Schlag + Schockwelle im Boden (232–292), Scheren auf/zu, Beine tippeln, Ketten/Splitter kreisen. Daneben ein Ei: wackelt + Risse glühen (60–159), platzt bei Frame 160 auf (Stücke, Blitz, Funken), kleiner Skorpion (eigene Kopie `Skorpion_Baby`) hakt die Scheren über den Rand, zieht sich hoch, kippt raus und krabbelt weg |
| VoxelDrache | Block-/Voxel-Drache (Roblox-Look): 7-cm-Würfel auf Raster, ein Block-Mesh pro Körperteil, Marine/Blau/Türkis, Panzerplatten, Klingen-Flossen, Kopfkamm, Krallen, gezackte Flügel, Gitterboden | 300 Frames @ 60 fps, Atmen, Flügelschlag, Schwanzpendeln, Kopf/Kiefer, Glühen pulsiert |

## Skripte (`_Skripte/`)

In Blender ausführen mit `exec(open(r"...\_Skripte\<datei>.py", encoding="utf-8").read())`.

| Datei | Zweck |
|---|---|
| `wolf_helpers.py` | Grundbausteine: `frustum`, `ico`, `cone`, `empty`, `curve_obj`, `driver` |
| `dragon_helpers.py` | Erweiterung: geglättete Boxen/Blobs/Stacheln, Hörner per Kurve, Gelenke, `keep_parent` |
| `dragon_materials.py` | Materialien: Stein mit Glüh-Rissen, Panzer, Kristall, Flügelhaut, Glühen |
| `dragon_smooth.py` | Glatter Körper aus Metaballs (PCA-Anpassung an Teile, Capsules, rounded Cubes) |
| `rebuild_skel.py` | Skelett neu aus den Gelenk-Empties (CHILD_OF-Constraints) |
| `dragon_rebuild2.py` | Körper neu bauen + Smooth/Displace einbacken + an Skelett binden |
| `dragon_details.py` | Wirbelsäulen-Pfad + Raycast-Helfer für Schuppen/Stacheln/Bauchplatten |
| `fps60.py` | Szene von 24 auf 60 fps umstellen (Drivers + Keyframes), headless nutzbar |
| `skorpion_env.py` | Skorpion: Umgebung (Boden mit Runenkreis im Material, Wand, Himmel, Bloom) + violette Materialien |
| `skorpion_body.py` | Skorpion: Gelenk-Empties, glatter Metaball-Körper direkt aus Capsules/Ellipsoiden, Skelett + Bindung |
| `skorpion_details.py` | Skorpion: Sichelklingen (Kurve mit Profil-Objekt), Stachel, Augen, Krone, Panzerplatten, Dornen (Raycast nur gegen den Körper) |
| `skorpion_gift.py` | Skorpion: Giftstrahl aus der Stachelspitze (Ladung, Strahl, Tropfen, Einschlag), Scheren-Schlag, Schockwelle + Runen-Blitz im Bodenmaterial; Steuerung über Properties `ladung/gift/glut/schlag/welle` an `Sk_Root` |
| `skorpion_ei.py` | Skorpion-Ei neben dem Skorpion: kantige Schale (eigene Material-Kopie `Sk_Ei_Schale`), Nest aus Steinen + Kristallen, Splitter |
| `skorpion_schluepfen.py` | Schlüpf-Animation: Schale zerteilen (Unterteil bleibt), Wackeln, Glühen, ballistische Stücke + Funken, Blitz, Baby = eigene Kopie aller „Skorpion“-Objekte (Bezüge umgehängt, eigene Krabbel-Drivers, Lücke im Nest); `build_hatch()` baut Ei + Animation komplett neu |
| `skorpion_fx.py` | Skorpion: Splitter, Ketten-Ringe (Array + Curve), Nebel-Volumen, Lichter, alle Animations-Drivers |
| `voxelbaum.py` | Voxel-Baum: SDF-Krone → Würfel-Mesh mit Paletten-UVs, Testszene (Terrasse) + Renders + FBX. Headless: `blender -b --factory-startup --python voxelbaum.py -- <Ordner> <wiese\|herbst\|schnee>` |
| `voxeldeko.py` | Voxel-Deko im Baum-Stil (0,75-Würfel): Fliegenpilz, brauner Pilz, Sonnenblume, Blumenbusch, Stein, Blumen-Büschel, Baumstamm, schwebende Insel – gemeinsame Paletten-Textur, FBX je Objekt nach `VoxelBaum/deko_*.fbx` |
| `voxelladen_seife.py` | Seifenladen für Bubble Safari als Voxel-Bau (Box-Helfer, Ziegel/Planken/Dachziegel-Färbung), 5 Teile in einer FBX (Haus, Schild, Flasche, Pumpe, Seife), gleiche Farbflächen per `dissolve_limit(delimit UV)` zusammengefasst |
| `voxelladen_basis.py` | Gemeinsame Helfer für Voxel-Läden (box/zyl/kapsel/scheibe, Mesh mit Paletten-UVs + Flächen zusammenfassen, Export/Renders) – per `exec` in die Laden-Skripte geladen |
| `voxelladen_index.py` / `voxelladen_verkauf.py` | Tier-Index (Sternwarte mit Teleskop) und Verkaufen (Marktstand mit Waage, Schalen, Glocke) |
| `voxel_wurfdeck.py` | Wurfdeck (Plattform, Treppe, Geländer, Laternen-Säulen, Banner), Blasenring, Wegelaterne, Blumenfass – eine FBX |
| `voxel_spawndeko.py` | Blasenstab (Wahrzeichen), Bestenliste (Tafelhaus mit Dach, Medaillen, Laternen, Truhe), Krone – eine FBX |
| `voxel_gehegeweg.py` | Gehege-Eingang: Torbogen mit Ranken/Pfote/leerem Schild/Laternen, Wegweiser, Bank, Trog – eine FBX |
| `voxel_spawnboden.py` | Spawn-Boden: Grasbüschel, Hecke, Kiesel, Klee, Zaun, Seerose, Schilf, Gehege-Pfosten/-Latte, Aufwerten-Schild – eine FBX |
| `voxelladen_geraete.py` | Geräteladen (Horn, Glocke, 2 Zahnräder, Podest als eigene Teile) |
| `voxel_training.py` | Trainingsmaschine Riesen-Blasebalg: Basis + bewegliche Teile (Balg, Pedal, Hebel, Zeiger), 3 Stufen-Paletten |
| `voxel_biomboden.py` | Schlucht-Boden: Pilz_Lila, Pilz_Leucht, Farn, Moosstamm, Moosstein, Trittstein, Brücke, Steg, toter Baum, Frosch – eine FBX |
| `voxel_landmarke.py` | Landmarken: Sumpfbaum (Stamm + Krone) und Riesenpilz (Stiel + Kappe), je 2 Meshes wegen Dreiecksgrenze, in Roblox x3 |
| `voxel_biombogen.py` | Biom-Bögen über der Schlucht: je Biom Pfeiler, kachelbares Balkenstück, leeres Schild mit Medaillon |
| `kristalldrache.py` / `kristalldrache_export.py` | Kristalldrache bauen + rendern (`-- <Ordner> [kopf]`) bzw. aus der .blend nach Material getrennt als FBX exportieren |
| `voxeldrache.py` | Voxel-Drache komplett: SDF-Formen → Würfel-Meshes (innere Flächen weg), Färbung pro Würfel, Klingen, Umgebung, Animation, Testrenders. Headless: `blender -b --factory-startup --python voxeldrache.py -- build <Bildordner>` |

Die Skripte sind auf die Lavadrache-Namen zugeschnitten (z. B. `Schwanz_J*`, `Drachenkoerper`) –
für neue Modelle als Vorlage kopieren und anpassen.

## Skill-Paket (`_Skill/`)

`_Skill/blocky-figure-skills/` (+ `.zip`): 5 Agent-Skills für Block-Figuren im „stud-style“ (aus Screenshots rekonstruiert):
stud-style (Stilregeln + Bibliothek `blocky_kit.py`), plan-first (Teileliste → STEPS-Build-Skript → Look-Fix-Schleife),
blocky-animals, showcase (Loop-Clip, Presets, calm↔wild), roblox-export (FBX nach Farbe, Noppen-Texturen, Manifest).
Befehle: `/blockfigur konzept|bau`, `/blockclip`. Installiert in `~/.claude/skills/`. Bericht: `reconstruction/rekonstruktionsbericht.md`. Test: `blender -b --factory-startup --python plan-first/scripts/build_template.py -- <Ordner> all`.

## Bubble-Safari-Pets: Übereinstimmung mit dem Konzeptblatt (22.12.2026)

Umriss-Deckung in % (vorne/Seite/hinten; ohne dritten Wert gibt es keine Rückansicht).

- Wiese: Wiesenhase 93/92/90, Bluetenlamm 93/91/90, Blumenigel 92/95/93, Loewenzahnfuchs 90/88/90, Bluetenhirsch 85/85/85, Rosenpfau 95/88/93, Fruehlingseinhorn 90/94
- Pilzwald: Moosmaus 89/91/86, Pilzkroete 94/94/93, Pilzhutwaschbaer 93/94/91, Moosdachs 93/95/92, Glimmereule 94/95, Pilzkoenigbaer 95/95, Wurzelgeistelch 89/86
- Sumpf: Seerosenfrosch 93/92/90, Schilfente 87/87/79, Moosschildkroete 91/93/90, Nebelotter 93/92/77, Seerosenkrokodil 95/94, Irrlichtreiher 89/90, Nebelschlange 94/95
- Wüste: Fennek 91/93/88, Chamaeleon 87/88/86, Wuestenschildkroete 93/95/92, Kamel 88/94/81, Karakal 90/82/82, Panzerskorpion 90/81/74, Sphinxkatze 87/84/76
- Schnee: Pinguin 90/88/89, Schneeeule 91/89/88, Polarfuchs 88/91/91, Seehund 89/92/78, Schneeleopard 96/94, Eisrentier 88/84, Yeti 94/94
- Kristall: Kristallmaus 88/90/76, Gluehfledermaus 86/88/84, Edelsteinschildkroete 89/95/88, Kristallechse 88/87/83, Kristallwolf 92/85/85, Kristallmotte 88/85/86, Kristalldrache 87/84/77

Export prüfen: `_Skripte/pet_fbx_ansicht.py` zeigt das FBX so, wie Roblox es zeichnet.

**Zweite Runde (22.12.2026): Bluetenhirsch, Eisrentier, Kristalldrache, Schneeeule neu gebaut.** Vorher mit geputzten Masken gemessen: 82/83/80, 87/85, 85/81/74, 90/90/88 - der Gewinn liegt vor allem in Details und Form, weniger in der Zahl.
- `_Skripte/pet_masken_putzen.py`: entfernt Bodenschatten, helle Raender und falsche Flaechen zwischen den Beinen aus den Konzept-Masken (`_scan/*.npz`). Erst Maske ansehen, dann Modell beurteilen.
- Federn/Schuppen/Platten: ALLE `pk.auf`-Treffer sammeln, bevor die erste Reihe gebaut wird - sonst sitzt jede Reihe auf der vorigen und der Belag waechst aus dem Koerper heraus (Drachen-Bart). Treffer mit Normale quer zur Blickrichtung weglassen (abstehende Stifte).
- Geweihe im Blatt sind links/rechts oft NICHT spiegelgleich: beide Haelften einzeln ausmessen (Hirsch-Tabelle `GEW`).
- Nur Modus `all` speichert die .blend; vor dem Export im Log auf `BLEND saved` pruefen, sonst wird das alte Modell exportiert.

**Trainingsgerät in 10 Stufen (22.12.2026):** `BubbleSafari/Trainingsgeraet/` mit `geraet_kit.py` (Baukasten) und `trainingsgeraet_build.py` (`-- [1,5|alle] [bilder] [export]`).
- Eine 16×16-Palettentextur für alles, Leuchtteile als eigene Meshes `SNN_Glow_<farbe>`, Masse in `roblox/geraet_daten.json`.
- Ersetzt `voxel_training.py` (alter Riesen-Blasebalg).

**Vulkan-Pets, Welt 7 (23.12.2026):** `BubbleSafari/Pets/{Lavasalamander,Magmakaefer,Flammenschlange,Feuerwolf,Magmaraptor,Obsidiannashorn,Phoenix}`, Baukasten `Pets/_vulkan.py`, Masken `_Skripte/pet_scan_vulkan.py`, Übersicht `_Skripte/pet_vulkan_uebersicht.py`.
- Umriss vorne/hinten/Seite: Salamander 94/92/94, Käfer 91/90/92, Schlange 94/93/91, Wolf 91/90/91, Raptor 90/90/92, Nashorn 95/94/95, Phönix 90/89/91.
- Widersprechen sich FRONT und BACK auf dem Blatt (Wolf, Raptor 88 %, Phönix 86 % Deckung): `passform=dict(mix=.4-.65)` zielt auf den Mittelweg.
- Glutlinien über Platten: `naht()` / `band()` statt `riss()`, sonst werden sie halb verdeckt. Leuchtfarben immer mit `gluehen()`.
- Gelenke, Export und Mutationsfarben: erledigt (23.12.2026).

**Gruselwald-Pets, Welt 8 (23.12.2026):** `BubbleSafari/Pets/{Kuerbisfledermaus,Laternenratte,Geistereule,Schattenwolf,Fluchbaumbaer,Geisterpferd,Skeletthirsch}`, Baukasten `Pets/_grusel.py` (klinge, schuppe/schuppenring, tafel, drehteil, kachel, flughaut, krallen), Übersicht `_Skripte/pet_grusel_uebersicht.py`.
**Gewitterberge-Pets, Welt 9 (23.12.2026):** `BubbleSafari/Pets/{Sturmfalke,Blitzigel,Donnerwidder,Blitzpanther,Sturmstier,Donnerdrache,Wolkengreif}`, Baukasten `Pets/_gewitter.py`, Übersicht `_Skripte/pet_gewitter_uebersicht.py`, mehrere Einstellungen parallel messen: `_Skripte/pet_var.sh`.
- Werkzeuge: `pet_grid.py` (Vorlage mit Koordinatengitter), `pet_diff.py` (rot fehlt, blau zu viel), `pet_blatt.py` (Kontrollblatt), `pet_vorlage_passt.py` (wie gut FRONT und BACK der Vorlage zueinander passen).
- Obergrenze: Passen FRONT und BACK nur zu x % zusammen, können beide Ansichten im Schnitt höchstens (100 + x) / 2 % erreichen (Wolf 76 -> 88, Pferd 80 -> 90, Ratte 84 -> 92).
- `_petkit._reg_fein`: feinere Überlagerung beim Messen seit 23.12. (rund +0,3 bis 2 Punkte); ältere Werte sind mit der groben Suche gemessen.
- `passform=dict(paare=True)` hält linke/rechte Teile gleich; `keep=[(Teil, Faktor)]`: kleiner Faktor = Teil bleibt wie gebaut. `PASSFORM=0` zeigt die rohe Form. `blick(..., vor=4.5)` hebt Augen vor das Fell. `OHNE=tail` misst ohne Schweif.
- Gelenke, Rückseiten-Prüfung, Export und Mutationsfarben: erledigt (23.12.2026), Dateien in `<Name>/roblox/`.

**Ruinen-Pets, Welt 11 (27.12.2026):** `BubbleSafari/Pets/{Steinskarabaeus,Tempelaffe,Mumienschakal,Gargoyle,Skelettschlachtross,Steinwaechtertitan,Kettensteinloewe}`, Baukasten `Pets/_ruinen.py`, Übersicht `_Skripte/pet_ruinen_uebersicht.py`, Masken von blauem Blatt-Hintergrund: `_Skripte/pet_masken_blau.py`.

**Void-Pets, Welt 12 (28.12.2026):** `BubbleSafari/Pets/{Schattenkatze,Rissrochen,Vielaugenspinne,Voidwurm,Voidhirsch,Sternenfresserwal,Voidbehemoth}`, Baukasten `Pets/_void.py`, Übersicht `_Skripte/pet_void_uebersicht.py` → `Pets/void_uebersicht.png` (Werte je Ansicht im Bild). Neue Helfer: `pet_masken_hell.py` (Masken für helle Blätter), `pet_diff.py` (Umriss-Vergleich rot/blau), `pet_zeig.sh` (mehrere Pets bauen + Schaubild).
Umriss vorne/hinten/Seite: Skarabäus 95/95/96, Affe 92/91/94, Schakal 88/93/92 (Blatt lässt vorne den Schwanz weg, ohne Schwanz ~95), Gargoyle 91/90/93, Schlachtross 91/90/91, Titan 94/93/96, Löwe 92/92/93.

**Tiefsee-Pets, Welt 10 (26.12.2026):** `BubbleSafari/Pets/{Leuchtkrabbe,Stachelkugelfisch,Korallenschildkroete,Riesenaal,Seedrache,Panzerhai,Krake}`, Baukasten `Pets/_tiefsee.py`, Übersicht `_Skripte/pet_tiefsee_uebersicht.py`, Export aller Dateien + Rückseiten-Bild: `_Skripte/pet_export.sh <Ordner> …`.
Umriss vorne/hinten/Seite: Kugelfisch 96/96/96, Krabbe 92/89/93 (Blatt lässt hinten die Scheren weg), Schildkröte 93/92/93, Hai 96/94/96, Aal 90/88/87, Seedrache 92/94/95, Krake 77/76/73 (27.12.2026: Arme neu und nicht mehr auf den Umriss gezogen, sonst verbiegen sie; die alten 91/90/92 kamen aus verzerrten Armen). Vor jedem Upload `pet_loecher.py` (läuft in `pet_export.sh` mit): sucht Löcher aus 48 Richtungen, Ziel < 10 Pixel. Seit 27.12.2026 sind alle 76 Pets so geprüft; viele auf einmal: `pet_export_alle.sh`.
