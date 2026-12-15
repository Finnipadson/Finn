# Glaskathedrale – Bauplan

Incremental-Aufbauspiel mit Veredelungs-Ketten, gebaut in **Godot 4.7 als 3D-Spiel in Ego-Sicht**. An einer sonnigen Küste schaufelst du Sand aus einer Düne, die nie kleiner wird, schmilzt ihn zu Glas, gießt Ziegel, bläst Scheiben, färbst sie, bemalst sie, fasst sie zu Fenstern und legst daraus Rosetten. Aus all dem wächst Stück für Stück eine riesige **Kathedrale aus Glas**. Am Anfang machst du jeden Handgriff selbst, später übernehmen Gesellen, Rutschen, Bänder, Öfen, Kräne und am Ende die Dombauhütte. Jede Maschine levelst du einzeln, dazu kommt ein Skill-Baum in Form eines Rosettenfensters. Jeden Abend scheint die Sonne durch alles, was du gebaut hast.

Stand: Bauplan vom 15.12.2026, noch kein Code. Entstanden aus der Ideensammlung „Incremental wie How They Built the Pyramids“ ([[Ideen]]). Grafikstil nach dem Video zu „How They Built the Pyramids“ (siehe „Look“).

## Idee

**Kernversprechen:** Aus Sand wird Licht. Jedes Sandkorn, das du schaufelst, leuchtet am Ende in deiner Kathedrale.

Was die Glaskathedrale besonders macht:

1. **Veredeln, das man sieht.** Stumpfer Sand wird zu glühendem Glas, kühlt zu klarem Türkis ab, bekommt Farbe, ein Muster, einen Bleirahmen und wird am Ende Teil einer Rosette. Jede Stufe sieht anders aus und ist mehr wert.
2. **Erst selbst, dann Maschine.** Jeder Handgriff bekommt später einen Gesellen und danach eine Maschine (Tabelle „Erst von Hand, dann Maschine“). Von Hand Gemachtes bleibt trotzdem wertvoll: Es ist reiner und bringt mehr Taler.
3. **Jede Maschine ist deine.** Jede einzelne Maschine hat einen Namen, ein eigenes Level (1–30, später 40), eine Spezialisierung und ab Level 30 einen Meistereffekt.
4. **Die Meisterrosette.** Der Skill-Baum ist ein rundes Buntglasfenster. Jeder Skill ist ein Glasstück, das sich beim Kauf färbt. Am Ende hast du dein eigenes Fenster gefüllt.
5. **Das Abendleuchten.** Jeden Spieltag geht die Sonne genau hinter der Kathedrale unter. Alles Glas leuchtet, farbiges Licht fällt auf den Domplatz, das Dorf kommt zum Schauen und zahlt dafür. Je mehr Fenster und Rosetten, desto größer der Moment.
6. **Nichts geht kaputt.** Kein Glasbruch, kein Verlust, kein Game Over. Abbauen gibt 100 % zurück, Maschinen behalten beim Umsetzen ihr Level.

Anders als [[Paketfieber]] (Sortieren) geht es hier ums **Veredeln**: Aus einem einzigen, endlosen Rohstoff werden immer wertvollere Dinge.

## Entscheidungen

| Thema | Entscheidung |
|---|---|
| Name | Glaskathedrale (Arbeitstitel) |
| Engine | Godot 4.7 (wie [[Clean the Skyscraper]] und [[Paketfieber]]), GDScript, Renderer Forward+ |
| Ordner | `In Arbeit/Glaskathedrale/` wird das Godot-Projekt (`project.godot`, Start über `start.bat`) |
| Look | Stilisierte 3D-Grafik nach dem Stil-Vorbild „How They Built the Pyramids“: sonnig, satte warme Farben, weiche vereinfachte Formen, Ego-Sicht mit Händen, helle Menüs. Eigene Welt: Küste mit Düne, Meer und Klippen statt Wüste. Siehe „Look“ |
| Kamera | Ego-Sicht mit beiden Händen im Bild. Dazu eine Bauansicht von oben (Tab) zum Planen von Bändern |
| Plattform | PC (Windows), Maus und Tastatur, Export als .exe. Controller vielleicht später |
| Druck | Gemütlich: kein Game Over, nichts zerbricht, nichts verdirbt. Engpässe sieht man (volle Lager, wartende Maschinen), sie kosten nur Zeit |
| Pause | Esc öffnet das Menü und hält alles an. In der Bauansicht kann man die Zeit anhalten und trotzdem bauen |
| Abbauen | Abgebaute Maschinen kommen mit Level, Name und Spezialisierung in den Werkhof und können gratis wieder aufgestellt werden. Verkaufen gibt 100 % aller Ausgaben zurück |
| Spielzeit | Erste Kathedrale 6–7 Stunden, danach weitere Küsten (Prestige) |
| Offline | Läuft mit dem zuletzt gemessenen Durchsatz weiter, max. 8 h (ausbaubar auf 14 h) |
| Währungen | Taler (T, Hauptwährung), Sonnenfunken (Skill-Punkte), Ruhm (Prestige). Kein Echtgeld, keine Werbung |
| Speichern | `user://glaskathedrale_v1.json` (Versionsnummer im Namen), Autosave alle 30 s und beim Beenden, Export/Import als Text über die Zwischenablage |
| Modelle | Einfache Teile (Ziegel, Scheiben, Bänder, Kisten) aus Code. Kathedralen-Baukasten, Gesellen, Schiff, Kräne, große Öfen und Maschinen in Blender (über Blender-MCP) als .glb |
| Klang | aus Code erzeugt (wie bei Clean the Skyscraper), Maschinen als 3D-Ton im Raum |
| Namen | Nur erfundene Orte und Figuren: Dorf Dünenhafen, Schiff „Seeschwalbe“, Meister Anselm, Geselle Jonte |

## So fühlt es sich an

### Die ersten 12 Minuten

- **0:00** Titelbild: die Bucht im Abendlicht, auf der Landzunge nur ein leeres Gerüst, die Sonne sinkt ins Meer. „Neues Spiel“ → die Kamera gleitet über die Düne zum Werkplatz und wird zu deinen Augen (unter 3 s). Links hältst du einen Holzeimer, rechts eine Schaufel. Der alte Dombaumeister **Anselm** nickt dir zu: „Die Glashütte gehört jetzt dir. Fang mit einem Stein an.“ Dazu gibt er dir 50 Taler Startgeld.
- **0:03** Links erscheint die Abschnittskarte „GRUNDSTEIN · 0 / 10 Glasziegel“ mit drei Schritten (Sand schaufeln · Glas schmelzen · Stein setzen). Die Düne hat einen leuchtenden Umriss.
- **0:06** Linksklick in die Düne: Die Schaufel sticht, Sand rieselt in den Eimer, nach 4 Stichen ist er voll. Zurück bleibt eine Mulde, die der Wind langsam wieder zuweht. Die Düne wird nie weniger.
- **0:14** Am Lehmofen kippt E den Eimer in den Trichter. Hinweis „Leertaste im Takt: Blasebalg“. Die Nadel wandert ins Glutfeld, der Ofen faucht, nach ein paar Sekunden blubbert ein glühender, orangener **Glasposten** im Tiegel.
- **0:28** Linksklick: Du nimmst den Posten mit der Glasmacherpfeife und gießt ihn in die Gussform. Klick, wenn die Glut die Linie erreicht → „Perfekt!“. Der Ziegel kühlt in 3 s von Orange zu klarem Türkis ab und macht „pling“.
- **0:40** Zwei Ziegel in den Armen, über den Domplatz zur Landzunge. Der Platz des Grundsteins leuchtet als Umriss. Linksklick setzt ihn: „klonk“, „+4 T“ fliegt hoch, oben füllt sich die Leiste „Kathedrale 1 / 100.000“.
- **1:00–3:30** Die Runde sitzt: schaufeln, Ofen füllen, während er schmilzt schon den nächsten Eimer holen, gießen, setzen.
- **3:30** 10 / 10: ein Stempel aus Licht „Grundstein gelegt!“, aus dem Dorf läuten Glocken, +2 Sonnenfunken. Anselm stellt eine Holzkiste an den Domplatz: „Ab jetzt setze ich, was du hier hineinlegst.“ Ein Ruderboot legt am Strand an: Geselle **Jonte** (grünes Halstuch, „Flink“) springt an Land.
- **3:45** E an Jonte → Aufgabe „Schaufeln“. Er gräbt oben auf dem Dünenkamm. Hinweis „Q: Werkbuch – baue eine Sandrutsche“. Eine Punktlinie zeigt den Weg vom Kamm zum Ofen, die Bauvorschau ist grün, wo es passt. Fertig: Jontes Sand rieselt von selbst die Rutsche hinunter in den Ofen. **Zum ersten Mal läuft etwas ohne dich.**
- **4:00** Abschnitt 2 „FUNDAMENT · 0 / 60“. Du gießt, Jonte schaufelt, Anselm setzt.
- **5:00** Für 43 T stellst du einen zweiten Lehmofen auf.
- **7:00** Das Holz am Ofen wird knapp. Hinweis: „Am Strand spült das Meer Treibholz an.“ Arme voll Holz, zurück.
- **9:30** Eine Glocke: „Gleich Abendleuchten.“
- **10:00** Erstes **Abendleuchten**: Die Sonne sinkt genau hinter die Landzunge, die ersten 40 Glasziegel glimmen türkis, ein schmaler Lichtstreifen fällt auf den Domplatz. Ein paar Leute aus dem Dorf bleiben stehen. „Abendsegen +1 T · +1 Sonnenfunke“. Hinweis „K: Meisterrosette“: Du setzt deine ersten drei Funken in „Großer Eimer“.
- **12:00** Fundament fertig → Holzband, Gussbank und Glasbläserbank. Am nächsten Morgen bläst du deine erste Scheibe.

### Ein Moment nach gut drei Stunden

Tag 16, Abschnitt 9 „Gewölbe und Dach“. Du stehst oben auf dem Gerüst über dem Chor. Unter dir glühen drei Wannenöfen, auf den Messingbändern fahren frisch gestreckte Scheiben, noch orange glühend, und kühlen unterwegs zu klarem Türkis ab. Aus den Klippen schweben die Gondeln der Seilbahn mit blauem und grünem Erz heran, in der Malerhalle drucken vier Schablonenpressen Sternmuster, durch die Glasrohrpost zischen bemalte Stücke zu den Fensterpressen. Der Baukran schwenkt ein fertiges Fenster ein, zwei Lastenkräne heben Stapel klarer Scheiben aufs Dachgerüst. Dann sinkt die Sonne: fast tausend Fenster und zwei Rosetten leuchten auf, farbige Lichtflecken wandern über den vollen Domplatz, das Dorf jubelt. „Lichtwert 34.000 · Abendsegen +10.625 T · +5 Sonnenfunken“. Im letzten Licht steigt über der Düne eine goldene Lichtsäule auf: Sonnensand. Du rutschst die Leiter hinunter und rennst los.

### Prinzipien und wie sie hier umgesetzt sind

| Prinzip | Umsetzung in der Glaskathedrale |
|---|---|
| Erst selbst, dann Maschine | Jeder Handgriff bekommt einen Gesellen und dann eine Maschine (Tabelle unten) |
| Veredeln sichtbar machen | Jede Stufe hat eigene Form, Farbe und eigenen Klang. Heißes Glas glüht und kühlt sichtbar ab |
| Alles ist sichtbar | Jedes Teil fährt wirklich übers Band, jeder Ziegel steckt wirklich in der Kathedrale, Taler fliegen als „+4 T“ hoch |
| Großes Ziel, kleine Schritte | Zähler „x / 100.000 Glasstücke“, darunter Bauabschnitte, darunter Lagen. Ständig wird etwas fertig |
| Engpass sehen | Glas-Lämpchen an jeder Maschine, Taste H „Woran hakt's?“ zeigt den größten Engpass mit Namen |
| Handarbeit lohnt sich | Minispiele geben höchste Reinheit, selbst gesetzte Teile +50 % Taler |
| Täglicher Höhepunkt | Abendleuchten alle 12 Minuten: zahlt für alles, was leuchtet, und gibt Sonnenfunken |
| Bauen ohne Frust | Bauvorschau grün/rot mit Grund, 100 % zurück, Umsetzen mit Level, Rückgängig, Zeit anhalten in der Bauansicht |
| Stufen erkennen | Maschinen ändern ihr Aussehen bei Level 10, 20 und 30. Bänder: Holz → Leder → Messing → Glas |
| Zurückkommen lohnt sich | „Während du weg warst“: Glasstücke und Taler zählen hoch, verpasste Abendleuchten zahlen nach |

## Spielablauf

### Kernschleife

1. **Sekunden:** schaufeln, tragen, ein Minispiel, ein Teil setzen – sofort Taler und Fortschritt.
2. **Minuten:** Engpass finden, eine Maschine bauen oder leveln, ein Band umlegen, einen Gesellen umsetzen.
3. **Ein Tag (12 Minuten):** Das Abendleuchten zahlt für alles, was leuchtet. Die Sonnenfunken gehen in die Meisterrosette.
4. **Ein Bauabschnitt (4–50 Minuten):** neue Maschinen, neue Farben, ein dauerhafter Segen.
5. **Die Kathedrale (6–7 Stunden):** Finale „Das große Leuchten“, danach die nächste Küste.

### Tagesablauf

Ein Spieltag dauert 12 Minuten. Der Tag zählt mit („Tag 17“), hat aber kein Soll.

| Spielminute | Was passiert |
|---|---|
| 0:00 | Morgen. Sonne im Osten, das Wetter des Tages wird angesagt (windig, normal oder Flaute: Windkraft +30 % / 0 / −30 %) |
| 0:00 und 6:00 | Ebbe: Der Strand ist breit, Strandrechen sammeln +50 % |
| 3:00 und 9:00 | Flut: Der Strand ist schmal, Gezeitenräder laufen mit voller Kraft |
| 9:30 | Glocke: „Gleich Abendleuchten“ |
| 10:00–11:00 | **Abendleuchten** (siehe eigener Abschnitt) |
| 11:00–12:00 | Nacht: Öfen glühen, Laternen gehen an, Grillen zirpen. Alles läuft weiter, nur Sonnenöfen schaffen 50 % |

### Erst von Hand, dann Maschine

| Handgriff | Am Anfang | Erste Hilfe (Geselle) | Maschine | Endstufe |
|---|---|---|---|---|
| Sand holen | Schaufel und Eimer | Schaufler auf dem Dünenkamm | Dünenschaufel → Eimerkettenbagger | Dünenwurm |
| Sand bringen | tragen | Trageweg (Geselle trägt von A nach B) | Sandrutsche, Holzband | Messing- und Glasbänder |
| Brennholz holen | am Strand aufsammeln | Strandläufer | Strandrechen | Spiegelfeld (kein Holz mehr) |
| Ofen anheizen | Blasebalg im Takt | Geselle am Blasebalg | Windblasebalg | Sonnenofen |
| Glasziegel gießen | Gussform von Hand | – | Gussbank | Guss-Karussell |
| Scheiben formen | Blasen und Schleudern (Minispiel) | Glasbläser an der Glasbläserbank | Schleuderbank → Zylinderstrecker | Walztisch |
| Erz brechen | Spitzhacke | Hauer | Pochwerk | Stollenbohrer |
| Farbe mahlen | Mörser | Geselle am Mörser | Farbmühle | Großmühle |
| Färben | Scheibe eintauchen | Geselle am Tauchbad | Tauchbad mit Greifarm | Farbwanne |
| Malen | Muster nachziehen (Minispiel) | Maler am Malerpult | Schablonenpresse | Musterwalze |
| Fenster legen | Puzzle von Hand | Fensterleger an der Fensterbank | Fensterpresse | – |
| Rosette legen | Entwurf von Hand | – | Rosettenwerk (baut deinen Entwurf nach) | – |
| Teile setzen | tragen und klicken | Meister Anselm (4/min), Maurer | Lastenkran, Baukran | Dombauhütte, Turmkran |

### Hand-Minispiele

Kurz (2–6 Sekunden), jederzeit abbrechbar, die Maus ist dabei frei. Wer ein Minispiel 20-mal gemacht hat, kann es in den Einstellungen auf „schnell“ stellen: kein Spiel, Ergebnis „Klar“.

| Station | Minispiel | Bestes Ergebnis |
|---|---|---|
| Lehmofen | Blasebalg: Leertaste im Takt, die Nadel im Glutfeld halten | Ofen +50 % schneller, solange die Nadel im Feld ist |
| Gussform | Klick, wenn die Glut die Linie erreicht | Reinheit 100 % |
| Glasbläserbank | Blasen (gedrückt halten, im grünen Bereich loslassen), dann Schleudern (Maus gleichmäßig im Kreis) | Makellose Scheibe |
| Spitzhacke | auf den leuchtenden Punkt der Ader schlagen | doppeltes Erz |
| Mörser | Mausrad drehen, im Rhythmus bleiben | +1 Farbpulver |
| Tauchbad | eintauchen, loslassen, wenn die Farbe die Markierung erreicht | Reinheit 100 % |
| Malerpult | das Muster mit der Maus nachfahren | Reinheit nach Genauigkeit, Chance auf „Meisterbild“ |
| Fensterbank | 6 Stücke in den Rahmen ziehen (rastet ein) | Fenster +10 % Licht |
| Rosettenbank | 12 Felder einfärben, Symmetrie gibt Harmonie | bis +50 % Licht, Entwurf wird gespeichert |
| Kathedrale | Teil in den leuchtenden Umriss setzen | +50 % Taler (Handarbeit-Bonus) |

## Die Bucht

```
                                   N
 ┌──────────────────────────────────────────────────────────────────┐
 │≈≈≈≈≈≈≈≈≈≈≈        ▲▲▲▲▲▲▲▲  GROSSE DÜNE  ▲▲▲▲▲▲▲▲▲▲              │
 │≈≈≈≈≈≈≈≈≈≈≈≈        (18 m hoch, Sand ohne Ende)                   │
 │≈≈≈≈ ╔═══════════╗           ↓ Rutschen                  Dorf     │
 │≈≈≈≈ ║KATHEDRALE ║◄─ DOMPLATZ ◄── WERKPLATZ (Raster)  Dünenhafen  │
 │≈≈≈≈ ║(Landzunge)║   (Annahme)     32×32 m → 104×104 m   ⌂ ⌂ ⌂    │
 │≈≈≈≈ ╚═══════════╝                                       ⌂ ⌂      │
 │≈≈≈≈≈≈≈ STRAND (Treibholz, Tang, Muscheln, Flaschenpost)          │
 │≈≈≈≈≈≈≈≈≈≈≈ HAFEN (Kontor, Zunfthaus, Händlerschiff)              │
 │≈≈≈≈≈≈≈≈≈≈≈≈≈≈≈≈≈≈    ▓▓▓▓▓▓▓  KLIPPEN (Erzadern)  ▓▓▓▓▓▓▓        │
 └──────────────────────────────────────────────────────────────────┘
  W: Die Sonne geht genau hinter der Kathedrale unter               O
```

| Ort | Was es dort gibt | Lage |
|---|---|---|
| Große Düne | Sand ohne Ende, ab und zu Sonnensand (Lichtsäule) | Fuß 20 m nördlich des Werkplatzes, Kamm 40 m (18 m höher, darum laufen Rutschen bergab) |
| Werkplatz | Raster zum Bauen, alle Maschinen | Mitte |
| Domplatz | Bauplatz-Annahme (Kiste, später Rampe), Pilger, Deko | zwischen Werkplatz und Kathedrale, 30 m tief |
| Kathedrale | auf der Landzunge, Portal zum Domplatz, Chor zum Meer | 40 m westlich des Werkplatzes |
| Strand | Treibholz, Tang, Muscheln, Flaschenpost. Bei Ebbe breiter | 35 m westlich, südlich der Landzunge |
| Hafen | Kontor mit Auftragstafel, Zunfthaus (Gesellen), Anleger für die Seeschwalbe | 50 m südwestlich |
| Klippen | Erzadern: Kobalt und Kupfer vorne, Eisen und Blei in der Mitte, Mangan hinten, Silber tief unten | 70–120 m südlich |
| Dorf Dünenhafen | wird mit jedem Bauabschnitt festlicher (Wimpel, Laternen, Blumen) | östlich |

- **Bauland:** Der Werkplatz startet mit 32 × 32 m und wächst auf 48 × 48 (ab Abschnitt 2, 500 T), 72 × 72 (ab Abschnitt 5, 8.000 T) und 104 × 104 m (ab Abschnitt 8, 120.000 T).
- **Außerhalb des Werkplatzes** darf man nur passende Dinge bauen: Schaufeln und Bagger auf der Düne, Strandrechen am Strand, Gezeitenräder am Ufer, Pochwerke und Bohrer an Erzadern, Kräne am Domplatz. Rutschen, Bänder, Seilbahn-Masten und Windräder gehen überall an Land.
- **Gerüst:** wächst von selbst mit dem aktuellen Bauabschnitt mit, mit Leitern zum Hochklettern.

## Rohstoffe und Veredelung

### Die Kette

```
STUFE 1  Sand (Düne) ──────────────┐        Treibholz (Strand) = Brennstoff
                                   ▼
STUFE 2  [Ofen] ──► GLASPOSTEN (glühend)
                     ├──► [Gießen] ──► GLASZIEGEL ──────────────► Kathedrale: Wände
                     └──► [Formen] ──► KLARE SCHEIBE ───────────► Kathedrale: Dach, Lichtband
                                         │ + Farbpulver (Erz aus den Klippen, gemahlen)
STUFE 3                                  ▼
                                    [Färben] ──► FARBIGE SCHEIBE ► Kathedrale: Mosaik, Kuppel
                                         │ + Schwarzlot (Eisenerz, gemahlen)
STUFE 4                                  ▼
                                    [Malen] ──► BEMALTES GLAS
                                         │ 6 Stück + 2 Bleiruten (Bleierz, gegossen)
STUFE 5                                  ▼
                                    [Fassen] ──► FENSTER ────────► Kathedrale: Fensterreihen
                                         │ 12 Fenster + 6 Glasziegel
STUFE 6                                  ▼
                                    [Rosette legen] ──► ROSETTE ─► Kathedrale: Querschiff, Portal

Nebenkette (ab Abschnitt 6):  Tang ──► [Aschegrube] ──► Tangasche ─┐
                              Muscheln ► [Kalkmühle] ──► Kalk ─────┼─► [Gemengekasten] ─► GEMENGE ─► Ofen
                              Sand ────────────────────────────────┘   (3 Posten statt 1, doppelt so schnell)

Krönung (ab Abschnitt 12):    Sonnensand + Glasposten ──► [Sonnenschmelze] ──► SONNENGLAS
```

### Quellen (alle endlos)

| Quelle | Gibt | Von Hand | Besonderheit |
|---|---|---|---|
| Große Düne | Sand | 2 Sand pro Stich, Eimer fasst 8 | Mulden wehen in 60 s wieder zu |
| Strand | Treibholz, Tang, Muscheln | aufsammeln (Arme voll: 4) | Wellen spülen ständig neues an, bei Ebbe mehr |
| Klippen | Kobalt-, Kupfer-, Eisen-, Blei-, Mangan-, Silbererz | Spitzhacke: 1 Erz pro 3 Schläge | jede Ader gibt nur ihre Sorte |
| Sieb (am Sandstrom) | Funde: Muscheln, Bernstein, Glasperlen, Goldflitter | Handsieb | der Sand fließt weiter, nichts geht verloren |
| Lichtsäule auf der Düne | Sonnensand | ausgraben (3 s) | ab Abschnitt 4 etwa alle 15 Minuten für 2 Minuten |
| Händlerschiff | Goldflitter, Silber, Kohle | kaufen | etwa alle 25 Minuten für 5 Minuten |

### Rezepte

| Schritt | Rezept |
|---|---|
| Schmelzen | 2 Sand → 1 Glasposten (Holz: Lehmofen 1 pro 4 Posten, Hafenofen 1 pro 6, Wannenofen 1 pro 10, Sonnenofen keins) |
| Schmelzen mit Gemenge | 1 Gemenge → 3 Glasposten, doppelt so schnell |
| Gemenge mischen | 2 Sand + 1 Tangasche + 1 Muschelkalk → 1 Gemenge |
| Tangasche | 2 Tang → 1 Tangasche |
| Muschelkalk | 1 Muschel → 1 Muschelkalk |
| Gießen | 1 Glasposten → 1 Glasziegel |
| Formen | 1 Glasposten → 1 klare Scheibe |
| Mahlen | 1 Erz → 2 Farbpulver · 1 Eisenerz → 4 Schwarzlot · 1 Goldflitter → 10 Rubinpulver |
| Färben | 1 klare Scheibe + 1 Farbpulver → 1 farbige Scheibe |
| Malen | 1 farbige Scheibe + 1 Schwarzlot → 1 bemaltes Glas |
| Blei gießen | 1 Bleierz → 2 Bleiruten |
| Fassen | 6 bemaltes Glas + 2 Bleiruten → 1 Fenster |
| Rosette legen | 12 Fenster + 6 Glasziegel → 1 Rosette |
| Große Rosette | 4 Rosetten + 12 Glasziegel → 1 Große Rosette |
| Sonnenglas | 1 Sonnensand + 1 Glasposten → 1 Sonnenglas |

### Waren

Die Kathedrale zählt **Glasstücke**: Ein Ziegel ist 1 Glasstück, ein Fenster 6, eine Rosette 78 (12 × 6 + 6), die Große Rosette 324. So misst der Zähler ungefähr, wie viel Glas verbaut ist.

| Ware | Baulohn (Reinheit „Klar“) | Licht | Glasstücke | Kontor |
|---|---|---|---|---|
| Glasziegel | 2 T | 0,1 | 1 | 1 T |
| Klare Scheibe | 4 T | 0,5 | 1 | 2 T |
| Farbige Scheibe | 10 T | 1 | 1 | 5 T |
| Bemaltes Glas | – (nur im Fenster) | – | – | 12 T |
| Fenster | 200 T | 10 | 6 | 100 T |
| Rosette | 4.000 T | 200 | 78 | 2.000 T |
| Große Rosette | 25.000 T | 2.000 | 324 | – |
| Sonnenglas | 1.000 T | 100 | 1 | – |
| Sonnensand | – | – | – | 500 T |

- **Baulohn:** Das Dorf zahlt jedes Teil, sobald es in der Kathedrale sitzt. Selbst gesetzt: +50 % (Handarbeit-Bonus).
- **Kontor:** Was gerade nicht gebraucht wird, kauft das Kontor für die Hälfte. Vorprodukte (Sand, Posten, Erz, Pulver) kauft es nicht.

### Reinheit

Jedes Teil hat eine Reinheit von 50–100 %. Sie bestimmt Baulohn und Licht.

| Stufe | Reinheit | Faktor für Taler und Licht | Aussehen |
|---|---|---|---|
| Trüb | unter 60 % | × 0,8 | leicht milchig |
| Klar | 60–79 % | × 1,0 | normal |
| Rein | 80–94 % | × 1,25 | funkelt ab und zu |
| Makellos | 95–100 % | × 1,6 | funkelt ständig, Stern im Infofeld |

- **Rechnung:** Neues Teil = Mittelwert aus der Reinheit der Zutaten und der Reinheit der Station. Rohstoffe (Sand, Erz, Holz) haben keine Reinheit, ein Glasposten hat also die Reinheit seines Ofens. Fenster und Rosetten: Mittelwert ihrer Stücke.
- **Reinheit der Stationen:** Hand-Minispiel 55–100 % (je nach Treffer). Maschinen nach ihrer Stufe in der Reihe (z. B. Lehmofen 1, Hafenofen 2, Wannenofen 3, Sonnenofen 4): Stufe 1 65 %, Stufe 2 72 %, Stufe 3 78 %, Stufe 4 84 %, dazu +0,5 % je Level, Spezialisierung „Rein“ +8 %, Gesellen mit „Feinfühlig“ +5 %, Skills. Schablonenpressen haben 10 % weniger.

### Farben

| Farbe | aus | Quelle | ab Abschnitt |
|---|---|---|---|
| Klar | – | – | 2 |
| Kobaltblau | Kobalterz | Klippen vorne | 3 |
| Kupfergrün | Kupfererz | Klippen vorne | 3 |
| Manganviolett | Manganerz | Klippen hinten | 7 |
| Eisenbernstein | Eisenerz (Eisen gibt es ab 4 für Schwarzlot) | Klippen Mitte | 7 |
| Goldrubin | Goldflitter (1 → 10 Pulver) | Sieb-Fund, Händler | 9 |
| Silbergelb | Silbererz | Silberader (nur Stollenbohrer), Händler | 11 |

- Ab Abschnitt 4 verlangen die farbigen Plätze einer Lage bestimmte Farben. Der leuchtende Umriss zeigt die Farbe. Die seltenen Farben Goldrubin und Silbergelb machen höchstens 10 % der farbigen Plätze aus.
- **Farbvielfalt:** Jede verschiedene Farbe (ohne Klar) in der Kathedrale gibt beim Abendleuchten +10 % Licht, alle 6 also × 1,6.
- Fensterbänke und -pressen lassen sich auf „gemischt“ oder eine Farbe einstellen. Gleichfarbige Fenster nebeneinander geben +20 % Licht („Farbreihe“).

## Maschinen

Preise sind Startpreise. Jede weitere Maschine derselben Art kostet × 1,07. Tempo gilt für Level 1. Größe in Rasterfeldern (1 Feld = 1 m). „ab 5“ heißt überall im Plan: sobald Bauabschnitt 5 fertig ist.

### Sand, Strand und Funde

| Maschine | ab | Was sie macht | Tempo | Kraft | Größe | Preis |
|---|---|---|---|---|---|---|
| Dünenschaufel (Kurbel-Schaufelrad) | 3 | gräbt Sand auf dem Dünenkamm | 40 Sand/min | 2 | 2×2 | 300 T |
| Eimerkettenbagger | 5 | gräbt Sand | 120 Sand/min | 6 | 3×4 | 3.000 T |
| Dünenwurm | 10 | riesiger Schaufelrad-Bagger | 600 Sand/min | 20 | 6×8 | 60.000 T |
| Strandrechen | 2 | sammelt Treibholz, ab 6 auch Tang oder Muscheln (einstellbar) | 10 Holz oder 12 Tang/Muscheln pro min | – | 4×1 | 250 T |
| Handsieb | 4 | siebt Sand im Durchlauf, braucht eine Person | 30 Sand/min | – | 2×2 | 150 T |
| Rüttelsieb | 7 | siebt Sand | 120 Sand/min | 2 | 2×3 | 2.000 T |
| Waschtrommel | 8 | siebt Sand, doppelte Fundrate | 400 Sand/min | 8 | 4×3 | 20.000 T |

**Funde im Sieb** (pro Sand): Muschel 5 %, Bernstein 0,5 %, Glasperle 0,2 %, Goldflitter 0,1 %. Waschtrommel doppelt.

### Feuer

| Maschine | ab | Was sie macht | Tempo | Kraft | Holz | Größe | Preis |
|---|---|---|---|---|---|---|---|
| Lehmofen | Start | 2 Sand → 1 Posten, ein Tiegel | 6 Posten/min (mit Blasebalg +50 %) | – | 1 pro 4 Posten | 2×2 | 40 T (der erste ist geschenkt) |
| Windblasebalg | 3 | Aufsatz für den Lehmofen: Blasebalg läuft von selbst | – | 2 | – | 1×1 | 150 T |
| Hafenofen | 5 | vier Tiegel, Blasebalg eingebaut | 24 Posten/min | 4 | 1 pro 6 Posten | 4×4 | 1.500 T |
| Wannenofen | 8 | Schmelzwanne, läuft ohne Pause | 80 Posten/min | 12 | 1 pro 10 Posten | 6×4 | 20.000 T |
| Sonnenofen | 11 | Brennspiegel bündeln Sonnenlicht, nachts 50 % | 200 Posten/min | – | – | 8×8 | 100.000 T |
| Spiegelfeld | 10 | Sonnenspiegel heizen Öfen im Umkreis von 12 m: Jeder Spiegel ersetzt 6 Holz/min | – | – | – | 2×2 | 5.000 T |
| Aschegrube | 6 | 2 Tang → 1 Tangasche | 10/min | – | – | 2×2 | 1.000 T |
| Kalkmühle | 6 | 1 Muschel → 1 Muschelkalk | 10/min | 2 | – | 2×2 | 1.000 T |
| Gemengekasten | 6 | 2 Sand + 1 Asche + 1 Kalk → 1 Gemenge | 20/min | – | – | 3×2 | 1.500 T |
| Sonnenschmelze | 12 | 1 Sonnensand + 1 Posten → 1 Sonnenglas | 1/min | 10 | – | 4×4 | 50.000 T |

### Formen

| Maschine | ab | Was sie macht | Tempo | Kraft | Größe | Preis |
|---|---|---|---|---|---|---|
| Gussform | Start | 1 Posten → 1 Glasziegel, nur von Hand | Minispiel | – | 1×1 | am Ofen |
| Gussbank | 2 | gießt Ziegel von selbst | 8/min | – | 2×1 | 120 T |
| Guss-Karussell | 8 | Drehteller mit 12 Formen | 60/min | 6 | 4×4 | 15.000 T |
| Glasbläserbank | 2 | 1 Posten → 1 klare Scheibe, mit dir (Minispiel) oder einem Gesellen | 3/min mit Geselle | – | 2×2 | 200 T |
| Schleuderbank | 3 | bläst und schleudert runde Mondscheiben | 6/min | 2 | 2×2 | 400 T |
| Zylinderstrecker | 6 | bläst Zylinder, schneidet sie auf, streckt sie flach | 20/min | 5 | 4×2 | 4.000 T |
| Walztisch | 9 | walzt Glas zu großen Tafeln und schneidet sie | 60/min | 10 | 6×2 | 30.000 T |

### Farbe (Klippen und Mühlen)

| Maschine | ab | Was sie macht | Tempo | Kraft | Größe | Preis |
|---|---|---|---|---|---|---|
| Spitzhacke und Mörser | 3 | Werkzeuge für die Hand | Minispiel | – | – | – |
| Pochwerk | 3 | steht auf einer Ader und stampft Erz | 12 Erz/min | 4 | 2×2 | 800 T |
| Stollenbohrer | 9 | bohrt Erz, erreicht die Silberader | 60 Erz/min | 15 | 3×3 | 40.000 T |
| Farbmühle | 3 | Erz → Farbpulver oder Schwarzlot (einstellbar) | 10 Pulver/min | 3 | 2×2 | 600 T |
| Großmühle | 9 | wie Farbmühle | 50 Pulver/min | 10 | 4×4 | 30.000 T |
| Tauchbad | 3 | klare Scheibe + Pulver → farbige Scheibe, von Hand oder mit Greifarm | 6/min | 2 | 2×2 | 500 T |
| Farbwanne | 8 | bis zu 3 Farben gleichzeitig, eigener Ausgang pro Farbe | 30/min | 8 | 4×3 | 15.000 T |

### Malen und Fassen

| Maschine | ab | Was sie macht | Tempo | Kraft | Größe | Preis |
|---|---|---|---|---|---|---|
| Malerpult | 4 | farbige Scheibe + Schwarzlot → bemaltes Glas, mit dir (Minispiel) oder einem Gesellen | 3/min mit Geselle | – | 2×1 | 300 T |
| Schablonenpresse | 7 | druckt Muster mit Schablonen (−10 % Reinheit) | 8/min | 4 | 3×2 | 6.000 T |
| Musterwalze | 10 | bemalt im Durchlauf | 40/min | 12 | 5×2 | 50.000 T |
| Bleigießerei | 4 | 1 Bleierz → 2 Bleiruten | 8 Ruten/min | 2 | 2×2 | 600 T |
| Fensterbank | 4 | 6 bemaltes Glas + 2 Bleiruten → 1 Fenster, mit dir (Puzzle) oder einem Gesellen | 1/min mit Geselle | – | 3×2 | 500 T |
| Fensterpresse | 8 | fasst Fenster von selbst | 3/min | 6 | 4×3 | 20.000 T |
| Rosettenbank | 6 | legt eine Rosette nach deinem Entwurf, nur von Hand (2 min) | – | – | 5×5 | 3.000 T |
| Rosettenwerk | 7 | baut gespeicherte Entwürfe nach | 0,25 Rosetten/min | 10 | 8×8 | 8.000 T |

**Muster** (für Malerpult, Presse, Walze einstellbar): Ranke, Stern, Welle, Möwe, Sonne, Fisch, Muschel. Mit dem Skill „Musterbuch“ drei mehr (Anker, Leuchtturm, Rose).

### Wege, Bauen und Kraft

| Teil | ab | Was es macht | Leistung | Kraft | Preis |
|---|---|---|---|---|---|
| Sandrutsche | 1 | Sand rutscht bergab (braucht Gefälle) | 240 Sand/min | – | 1 T/m |
| Holzband | 2 | trägt Teile | 1,0 m/s, 120 Teile/min | – | 5 T/m |
| Lederband | 4 | | 1,6 m/s, 192 Teile/min | – | 20 T/m |
| Messingband | 8 | | 2,5 m/s, 300 Teile/min | – | 150 T/m |
| Glasband | 11 | leuchtet von innen | 4,0 m/s, 480 Teile/min | – | 1.000 T/m |
| Zusammenführung | 2 | zwei Bänder zu einem | – | – | 20 T |
| Weiche | 3 | teilt auf (Verhältnis einstellbar) oder filtert nach Ware und Farbe | – | – | 60 T |
| Lager | 3 | Puffer mit 200 Plätzen | – | – | 200 T |
| Trageweg | 1 | ein Geselle trägt von A nach B | 4 Teile pro Gang | – | – |
| Lastenkran | 5 | hebt Teile aufs Gerüst, bis 20 m hoch, Reichweite 10 m | 10 Teile/min | 4 | 1.500 T |
| Seilbahn | 6 | Gondeln mit 8 Teilen, eine alle 10 s, über alles hinweg | 48 Teile/min | 6 | Station 2.000 T, Mast 300 T |
| Glasrohrpost | 8 | zischt kleine Teile (Pulver, Scheiben, bemaltes Glas, Ruten) durch Glasröhren | 6 m/s | 1 je 10 m | 80 T/m + 1 klare Scheibe/m |
| Baukran | 6 | setzt Teile aus der Annahme im Umkreis von 16 m | 20 Teile/min | 6 | 5.000 T |
| Turmkran | 11 | setzt bis 85 m Höhe | 60 Teile/min | 15 | 40.000 T |
| Dombauhütte | 9 | Anselms Werkstatt: setzt Teile aus der Annahme überall an der Kathedrale | 120 Teile/min | 10 | 30.000 T |
| Tretrad | 3 | ein Geselle läuft im Rad | 5 Kraft | – | 150 T |
| Windrad | 3 | | 8 Kraft (±30 % je nach Wetter) | – | 400 T |
| Gezeitenrad | 7 | am Ufer | 30 Kraft bei Flut, 10 bei Ebbe | – | 6.000 T |

- **Bänder und Rutschen** werden nicht einzeln gelevelt, sondern als ganze Strecke: Hammer in der Hand, Strecke anklicken, „Ganze Strecke auf Lederband: 840 T“.
- **Bauplatz-Annahme:** Kiste am Domplatz (ab Abschnitt 8 eine breite Rampe mit 4 Eingängen). Was hier ankommt, setzen Anselm, Maurer, Kräne und die Dombauhütte.
- **Maschinen-Ein- und Ausgänge** sind als Pfeile am Modell zu sehen. Jede Maschine nimmt auch Teile direkt aus deiner Hand (E) und, mit dem Skill „Wurfkunst“, geworfene.

### Kraft

- Alle Kraftquellen speisen einen gemeinsamen Vorrat, oben rechts „⚡ 184 / 210“ (Bedarf / Vorrat).
- Reicht die Kraft nicht, laufen alle Maschinen mit Kraftbedarf im selben Verhältnis langsamer, ihr Lämpchen wird blau.
- Kraftquellen haben auch Level: +8 % Kraft je Level.

## Maschinen-Level

Jede gebaute Maschine (nicht Bänder und Rutschen) ist ein Einzelstück: eigenes Namensschild, eigenes Level, eigene Spezialisierung, eigene Statistik.

### Namensschild

Jede Maschine bekommt beim Bau einen Namen aus einer Liste ihrer Art, z. B. Öfen: Glutbert, Ofelia, Feuerliese, Brutzel · Mühlen: Mahlwin, Krümelinde · Kräne: Langhals, Hebeline · Bagger: Schaufelmaul · Windräder: Puste · Pressen: Stempelfritz · Rosettenwerk: Rosalind. Klick aufs Schild im Maschinenfenster benennt sie um. Das Schild hängt am Modell und leuchtet ab Level 30.

### Was ein Level bringt

| Level | Wirkung |
|---|---|
| jedes Level | +8 % Tempo (Kraftquellen: +8 % Kraft, Lager: +10 % Plätze), +0,5 % Reinheit |
| 5, 15, 25 | +50 % Eingangs- und Ausgangspuffer |
| 10 – **Ausbau I** | neues Aussehen (Holz und Lehm → Ziegel und Bronze), +25 % Tempo, erste Spezialisierung. Möglich ab Abschnitt 4 |
| 20 – **Ausbau II** | neues Aussehen (→ Messing und Buntglas), +25 % Tempo, zweite Spezialisierung, zweiter Gesellen-Platz. Möglich ab Abschnitt 8 |
| 30 – **Meisterstück** | goldene Zierteile, leuchtendes Namensschild, +50 % Tempo, Meistereffekt (Tabelle unten). Möglich ab Abschnitt 11 |
| 31–40 | nur mit dem passenden Meisterbrief aus der Meisterrosette, je +8 % |

Damit schafft eine Maschine auf Level 30 etwa das 7,8-Fache von Level 1 (1 + 29 × 0,08 = 3,32, mal 1,25 × 1,25 × 1,5).

### Preise

- **Level L → L+1 kostet:** Grundpreis der Maschine (ohne den Aufschlag für weitere Exemplare) × 0,1 × 1,12^(L−1).
- Die drei Ausbau-Schritte (9 → 10, 19 → 20, 29 → 30) kosten das Vierfache.
- Einmal ganz bis Level 30 kostet etwa das **32-Fache des Grundpreises**.
- Beispiel Lehmofen (40 T): 1 → 2 kostet 4 T, 9 → 10 kostet 40 T, 19 → 20 kostet 123 T, 29 → 30 kostet 382 T.
- Beispiel Wannenofen (20.000 T): 1 → 2 kostet 2.000 T, 14 → 15 kostet 8.727 T, 29 → 30 kostet 191.000 T.
- So lohnt sich am Anfang Leveln und Neubauen gleich viel. Später wird Leveln teurer, aber Platz, Kraft und Gesellen sind knapp, darum bleibt es wichtig.

### Spezialisierungen

Bei Level 10 und Level 20 wählt man je eine von zwei. Umstellen kostet 10 % des letzten Level-Preises.

| Level | Wahl A | Wahl B |
|---|---|---|
| 10 | **Schnell:** +30 % Tempo | **Rein:** +8 % Reinheit |
| 20 | **Groß:** doppelter Puffer, +1 Ausgang | **Sparsam:** −40 % Kraft und Holz |

Ausnahmen: Öfen haben bei Level 10 statt „Rein“ **Gemenge-Profi** (+60 % Tempo mit Gemenge). Kraftquellen haben bei Level 10 **Stark** (+30 % Kraft) oder **Gleichmäßig** (immer der Mittelwert, keine Schwankung durch Wetter und Gezeiten). Lager wählen bei Level 10 **Geräumig** (+50 % Plätze) oder **Zweiter Ausgang**, Kräne und Seilbahn **Schnell** oder **Weit** (+50 % Reichweite).

### Meistereffekte (Level 30)

| Maschinen | Meistereffekt |
|---|---|
| Lehm-, Hafen-, Wannenofen | **Glutherz:** 10 % Chance auf einen zweiten Posten |
| Sonnenofen | **Mittagssonne:** nachts volle Leistung |
| Gussbank, Guss-Karussell | **Zierguss:** 5 % der Ziegel werden Zierziegel (× 5 Baulohn, +1 Licht) |
| Schleuderbank, Zylinderstrecker, Walztisch | **Spiegelglatt:** alle Scheiben mindestens „Rein“ |
| Dünenschaufel, Bagger, Dünenwurm | **Sonnenspürer:** gräbt Sonnensand von selbst aus |
| Pochwerk, Stollenbohrer | **Adergespür:** 3 % Chance auf Goldflitter |
| Farbmühle, Großmühle | **Feinstaub:** +1 Pulver je Erz |
| Tauchbad, Farbwanne | **Leuchtfarbe:** farbige Scheiben +25 % Licht |
| Malerpult, Schablonenpresse, Musterwalze | **Meisterpinsel:** 10 % „Meisterbilder“ (Fenster damit +50 % Licht) |
| Fensterbank, Fensterpresse | **Dichtes Blei:** braucht 1 statt 2 Bleiruten |
| Rosettenwerk | **Harmonie:** jede Rosette mit voller Harmonie |
| Kräne, Dombauhütte | **Schwebend:** setzt 2 Teile auf einmal |
| Lager | **Ordnung:** gibt Teile nach Ware getrennt an bis zu 4 Ausgängen aus |
| Seilbahn | **Doppelseil:** Gondeln fahren doppelt so oft |
| Windrad, Tretrad, Gezeitenrad | **Sturmfest:** liefert immer den Höchstwert |

### Bedienung beim Leveln

- **Hammer in der Hand, Shift + Linksklick** auf eine Maschine: +1 Level, mit Funken, „Klong“ und kurzem Aufleuchten.
- Im Maschinenfenster: „+1“, „+10“ (so viele wie bezahlbar) und **„Alle Glasbläserbänke +1“** (die billigsten zuerst).
- Kurz vor Level 10, 20 und 30 zeigt der Knopf eine kleine Vorschau des neuen Aussehens.

## Gesellen

- **Plätze:** 6 am Anfang (Jonte ist geschenkt), mit dem Skill „Zunftsiegel“ bis 11.
- **Anheuern im Zunfthaus** (Hafen, ab Abschnitt 1): Es stehen 3 Leute zur Wahl, neu würfeln kostet 10 % des Preises. Preise: 2. Geselle 100 T, dann jeweils × 2,5 (gerundet 250, 625, 1.560, 3.900, 9.800, 24.400, 61.000, 153.000, 381.000 T).
- **Keine laufenden Kosten.** Gesellen lassen sich frei umsetzen (E am Gesellen oder Gesellen-Übersicht G).
- **Aussehen:** rundliche Figuren mit Lederschürze, Schutzbrille auf der Stirn und Halstuch in ihrer Seltenheitsfarbe, über dem Kopf ein Namensschild mit Rang-Sternen. Sie pfeifen bei der Arbeit, wischen sich die Stirn und jubeln beim Abendleuchten.

### Seltenheit

| Seltenheit | Chance | Tempo | Bonus als Bediener | Eigenschaften |
|---|---|---|---|---|
| Lehrling (grau) | 50 % | × 1,0 | +10 % | 1 |
| Geselle (grün) | 30 % | × 1,2 | +20 % | 1 |
| Meister (blau) | 14 % | × 1,4 | +30 % | 2 |
| Großmeister (lila) | 5 % | × 1,7 | +40 % | 2 |
| Legende (gold) | 1 % | × 2,0 | +50 % | 3 |

- **Rang:** Gesellen lernen bei der Arbeit. Rang 2 nach 30 Minuten, Rang 3 nach 1,5 Stunden, Rang 4 nach 4 Stunden, Rang 5 nach 10 Stunden. Jeder Rang über 1: +10 % Tempo und +2 % Bediener-Bonus. Mit „Meisterbrief Zunft“ auch Rang 6 nach 20 und Rang 7 nach 40 Stunden (Gesellen wandern mit an neue Küsten).

### Arbeiten

| Arbeit | Wo | Was passiert |
|---|---|---|
| Schaufler | Dünenkamm | 20 Sand/min in eine Rutsche oder einen Sandkasten |
| Strandläufer | Strand | 6 Holz/min (oder Tang, Muscheln) |
| Hauer | an einer Ader | 4 Erz/min |
| Trageweg | zwei Punkte, die du festlegst | trägt 4 Teile pro Gang (ein Band aus Beinen) |
| Blasebalg | an einem Lehmofen | Ofen +50 % |
| Handarbeit an einer Station | Glasbläserbank, Mörser, Tauchbad, Malerpult, Fensterbank | Tempo der Station × Tempo des Gesellen |
| Maurer | Bauplatz-Annahme | setzt 6 Teile/min |
| Tretrad | im Rad | 5 Kraft |
| Bediener | an einer Maschine | Maschine + Bediener-Bonus (ab Level 20 zwei Gesellen) |

### Eigenschaften

| Eigenschaft | Wirkung |
|---|---|
| Flink | +20 % Tempo überall |
| Feuerfest | +20 % an Öfen und Blasebälgen |
| Ruhige Hand | +20 % an Malerpulten, Pressen und Fensterbänken |
| Feinfühlig | +5 % Reinheit an seiner Station |
| Kräftig | trägt doppelt, +20 % als Schaufler und Hauer |
| Seefest | +20 % am Strand und am Gezeitenrad |
| Bergziege | +20 % in den Klippen und auf dem Gerüst |
| Farbenfroh | +20 % Farbausbeute an Mühlen und Bädern |
| Tüftler | die Maschine, die er bedient, zählt 5 Level mehr |
| Lehrmeister | Gesellen im Umkreis von 10 m lernen +50 % schneller |
| Sänger | Gesellen im Umkreis von 10 m +10 % |
| Nachteule | nachts +100 % |
| Sonnenkind | +10 % Abendsegen |
| Glückspilz | Funde im Umkreis von 10 m +50 % |
| Schnellmerker | lernt doppelt so schnell |

Namen: Jonte, Mira, Ilka, Bent, Svea, Tamo, Lotte, Fenna, Kasimir, Henrike, Oskar, Juna, Paulin, Wiebke, Arvid, Nele und mehr.

## Die Kathedrale

### Aufbau

- **Form:** Gotik in Spielzeugform: dicke Pfeiler, spitze Bögen, klobiges Maßwerk, alles aus Glas. Portal und Domplatz zeigen nach Osten zum Dorf, der Chor zum Meer. Abends steht die Sonne genau hinter dem Bau.
- **Maße:** Langhaus 80 m lang und 32 m breit, Gewölbe 30 m hoch, Querschiff 48 m breit, Vierungskuppel 48 m hoch, Doppeltürme 80 m. Die genauen Maße legt der Baukasten in Phase 0 so fest, dass alle Plätze genau hineinpassen.
- **Teile:** Glasziegel 0,8 × 0,4 × 0,4 m (klobige Blöcke mit runden Kanten), Scheiben 0,5 × 0,5 m, Fenster 1 × 2 m (ein Feld: Die großen Spitzbogenfenster bestehen wie echte Kirchenfenster aus vielen Feldern übereinander), Rosette 8 m, Große Rosette 14 m Durchmesser.
- **Plätze:** rund 72.500 (28.224 Ziegel, 17.660 klare und 21.560 farbige Scheiben, 4.980 Fenster, 30 Rosetten, 1 Große Rosette, 12 Sonnenglas), zusammen genau 100.000 Glasstücke.
- **Lagen:** Jeder Bauabschnitt besteht aus 1–12 Lagen (Ringen von Plätzen). Offene Plätze zeigen einen leuchtenden Umriss in der Form und Farbe des Teils, das hineingehört. Alle Plätze eines Abschnitts sind offen, gesetzt wird immer der unterste freie Platz der passenden Art. So bleibt nichts stecken, und trotzdem wächst der Bau von unten nach oben.
- **Lage fertig:** drei Glocken, die Lage blitzt einmal auf, alle Gesellen 30 s lang +50 %.
- **Bauabschnitt fertig:** Glockengeläut aus dem Dorf, bunte Glitzer-Konfetti, Wimpel im Dorf. Neue Maschinen, ein dauerhafter Segen und Sonnenfunken.

### Bauabschnitte

| # | Bauabschnitt | Glasstücke | braucht | danach neu | Segen | Funken |
|---|---|---|---|---|---|---|
| 1 | Grundstein | 10 | 10 Ziegel | Geselle Jonte, Zunfthaus, Anselm setzt aus der Annahme, Sandrutsche, Trageweg, Werkbuch, Meisterrosette Ring 1 | – | 2 |
| 2 | Fundament | 60 | 60 Ziegel | Holzband, Zusammenführung, Gussbank, Glasbläserbank, Strandrechen, Kontor mit Aufträgen, Bauland 48 × 48 | Baulohn +10 % | 3 |
| 3 | Portal | 180 | 120 Ziegel, 60 klar | Kraft (Tretrad, Windrad, Windblasebalg), Dünenschaufel, Schleuderbank, Weiche, Lager, Klippen (Spitzhacke, Mörser, Pochwerk; Kobalt, Kupfer), Farbmühle, Tauchbad | Lauftempo +10 % | 3 |
| 4 | Langhaus-Wände | 550 | 350 Ziegel, 120 klar, 80 farbig | Malerpult, Eisen- und Bleiader, Bleigießerei, Fensterbank, Handsieb, Lederband, Händlerschiff, Ausbau I | Gesellen +10 % | 4 |
| 5 | Erste Fenster | 1.200 | 560 Ziegel, 280 klar, 240 farbig, 20 Fenster | Hafenofen, Eimerkettenbagger, Lastenkran, Meisterrosette Ring 2, Bauland 72 × 72 | Abendsegen +25 % | 4 |
| 6 | Strebewerk | 2.400 | 1.500 Ziegel, 300 klar, 240 farbig, 60 Fenster | Zylinderstrecker, Seilbahn, Baukran, Gemenge-Kette, Rosettenbank | Öfen +15 % | 5 |
| 7 | Querschiff mit Rosetten | 4.300 | 1.844 Ziegel, 700 klar, 700 farbig, 150 Fenster, 2 Rosetten | Rosettenwerk, Schablonenpresse, Manganader, Bernstein, Gezeitenrad, Rüttelsieb | Licht +20 % | 5 |
| 8 | Chor | 6.800 | 1.800 Ziegel, 1.200 klar, 1.100 farbig, 450 Fenster | Wannenofen, Guss-Karussell, Farbwanne, Fensterpresse, Messingband, Glasrohrpost, Waschtrommel, Ausbau II, Bauland 104 × 104 | Doppelter Baulohn | 6 |
| 9 | Gewölbe und Dach | 10.500 | 2.500 Ziegel, 5.000 klar, 1.200 farbig, 300 Fenster | Walztisch, Stollenbohrer, Großmühle, Dombauhütte, Goldrubin, Meisterrosette Ring 3 | Bänder +15 % | 6 |
| 10 | Vierungskuppel | 14.500 | 2.700 Ziegel, 2.000 klar, 8.000 farbig, 300 Fenster | Dünenwurm, Musterwalze, Spiegelfeld | Gesellen lernen doppelt so schnell | 7 |
| 11 | Portalfassade mit Großer Rosette | 18.000 | 5.428 Ziegel, 2.000 klar, 3.000 farbig, 1.000 Fenster, 16 Rosetten, 1 Große Rosette | Sonnenofen, Glasband, Turmkran, Silberader (Silbergelb), Meisterstück | Licht +30 % | 7 |
| 12 | Doppeltürme | 21.500 | 6.520 Ziegel, 4.000 klar, 3.000 farbig, 1.200 Fenster, 10 Rosetten | Sonnenschmelze, Krone der Meisterrosette, Sonnensand doppelt so oft | alles +10 % (Tempo und Taler) | 8 |
| 13 | Turmspitzen und Sonnenkrone | 20.000 | 4.832 Ziegel, 2.000 klar, 4.000 farbig, 1.500 Fenster, 2 Rosetten, 12 Sonnenglas | Finale „Das große Leuchten“, Neue Küste, freies Weiterbauen | – | 8 |
| | **Summe** | **100.000** | | | | **68** |

### Teile setzen

| Wer | ab | Wie |
|---|---|---|
| Du | Start | Teil tragen, in den leuchtenden Umriss setzen, +50 % Taler. Hoch hinaus über Leitern am Gerüst |
| Meister Anselm | 1 | setzt aus der Annahme 4 Teile/min, gratis, kann nicht gelevelt werden |
| Maurer (Geselle) | 1 | setzt 6 Teile/min aus der Annahme, bis 12 m Höhe |
| Lastenkran | 5 | hebt Teile aufs Gerüst, wo du oder Maurer sie setzen |
| Baukran | 6 | setzt selbst im Umkreis von 16 m |
| Dombauhütte | 9 | setzt überall, Anselm zieht dort ein und leitet sie |
| Turmkran | 11 | setzt bis 85 m Höhe |

### Rosetten entwerfen

- An der Rosettenbank (ab Abschnitt 6) färbst du 12 Felder eines Rosettenkreises ein. Jedes Feld ist ein Fenster in einer Farbe.
- **Harmonie:** Spiegel- oder Drehsymmetrie gibt bis zu +50 % Licht. Ein Balken zeigt sie beim Entwerfen, das Fenster daneben leuchtet probehalber.
- Die Rosettenbank baut die Rosette dann aus gelieferten Fenstern (je Feld ein Fenster in der Farbe) und 6 Ziegeln, Dauer 2 Minuten.
- Jeder Entwurf wird gespeichert (bis zu 12, mit Namen). Das Rosettenwerk baut gespeicherte Entwürfe nach.
- **Große Rosette** (gebraucht in Abschnitt 11): entsteht an der Rosettenbank oder im Rosettenwerk aus 4 fertigen Rosetten und 12 Ziegeln. Ihr eigener Entwurf legt fest, welche 4 Rosetten im großen Kreis sitzen.
- Entwürfe bleiben über alle Küsten erhalten.

## Abendleuchten

Jeden Spieltag von 10:00 bis 11:00 (eine echte Minute, mit Skill zwei).

1. Glocke, die Musik wird leiser, Möwen. Die Sonne sinkt genau hinter die Kathedrale.
2. Das Glas fängt von unten nach oben an zu leuchten, Lage für Lage. Durch Fenster und Rosetten fallen farbige Lichtflecken auf den Domplatz und über den Werkplatz, Lichtstrahlen stehen im Abenddunst.
3. Leute aus dem Dorf kommen auf den Domplatz, je höher der Lichtwert, desto mehr (bis zu 200 Figuren).
4. Oben zählt der **Lichtwert** hoch, dann z. B.: „Lichtwert 34.000 · Abendsegen +10.625 T · +5 Sonnenfunken“.
5. Die Sonne ist weg, Laternen gehen an, Nacht.

- **Lichtwert** = Summe aus Licht aller Teile × Reinheits-Faktor × Farbvielfalt (× 1,6 bei allen 6 Farben) × Segen und Skills.
- **Abendsegen** = Lichtwert × 0,25 T, dazu der Segen aus Abschnitt 5 (+25 %), der Skill „Abendsegen“, Deko und Gesellen mit „Sonnenkind“. Beispiel: Lichtwert 34.000 × 0,25 × 1,25 = 10.625 T.
- **Sonnenfunken** = Anzahl der Stellen des Lichtwerts: unter 10 → 1, unter 100 → 2, unter 1.000 → 3, unter 10.000 → 4, unter 100.000 → 5, unter 1 Mio. → 6.
- Man muss nicht hinschauen, gezahlt wird immer. Wer zuschaut, sieht es aber am schönsten: Ein kleiner Pfeil am Rand zeigt zur Kathedrale.
- **Offline verpasste** Abendleuchten zahlen den Abendsegen zur Hälfte, Sonnenfunken gibt es nur für das erste.

## Meisterrosette (Skill-Baum)

Taste K. Ein rundes Buntglasfenster, fast bildschirmhoch, vor einem Abendhimmel.

### Aufbau

- **Herz:** die Sonne in der Mitte, leuchtet von Anfang an.
- **6 Blätter**, jedes in einer Glasfarbe: Hand (Bernstein), Feuer (Rubin), Farbe (Kobaltblau), Weg und Werk (Kupfergrün), Zunft (Manganviolett), Hafen (Silbergelb).
- Jedes Blatt hat **3 Ringe** mit je 3 Knoten (innen, Mitte, außen) und eine **Krone** am Rand.
- **Kosten** pro Stufe: Ring 1 = 1 Funke, Ring 2 = 2, Ring 3 = 3, Krone = 10.
- **Öffnen:** Ring 2 eines Blatts ab Abschnitt 5 und wenn in seinem Ring 1 mindestens 5 Funken stecken. Ring 3 ab Abschnitt 9 und mindestens 6 Funken in Ring 2. Krone ab Abschnitt 12 und mindestens 6 Funken in Ring 3.
- **Umbleien:** Jederzeit (außer während des Abendleuchtens) alles zurücksetzen, alle Funken kommen zurück. Kostet nichts.
- **Aussehen:** Gesperrte Knoten sind graues, mattes Glas mit kleinem Schloss und „ab Abschnitt 9“. Kaufbare sind klar mit leuchtendem Rand. Gekaufte sind satt gefärbt und leuchten, ihre Stufen als Punkte (●●○). Beim Kauf wandert Licht vom Herz bis zum Knoten, es klingt wie eine Glasharfe. Ist ein Ring eines Blatts voll, wird sein Maßwerk golden. Je voller die Rosette, desto farbiger fällt das Licht in den Raum dahinter.
- Maus über einem Knoten: Infokarte mit Name, Wirkung, „Stufe 1 / 3“, Preis, „Klick: kaufen“.

### Blatt Hand (Bernstein) – Handarbeit und Laufen

| Ring | Knoten | Wirkung | Stufen | Funken gesamt |
|---|---|---|---|---|
| 1 | Großer Eimer | +2 Sand pro Eimer je Stufe (8 → 18) | 5 | 5 |
| 1 | Flinke Füße | Lauftempo +6 % je Stufe | 3 | 3 |
| 1 | Starke Arme | +1 Teil tragen je Stufe (2 → 5) | 3 | 3 |
| 2 | Glasbläser-Gefühl | grüne Zonen der Minispiele +15 % breiter je Stufe | 3 | 6 |
| 2 | Schubkarre | neues Werkzeug: trägt 40 Sand oder 12 Teile, 25 % langsamer | 1 | 2 |
| 2 | Meisterhand | von Hand gemachte Teile +5 % Reinheit je Stufe | 3 | 6 |
| 3 | Gerüstkletterer | Leitern doppelt so schnell, Sprung +50 % | 1 | 3 |
| 3 | Handsegen | selbst gesetzte Teile × 2 / × 3 Taler (statt +50 %) | 2 | 6 |
| 3 | Wurfkunst | Rechtsklick wirft Teile auf Bänder, in Lager und Maschinen, mit Zielhilfe | 1 | 3 |
| Krone | **Goldene Hände** | alles von Hand geht 3-mal so schnell, von Hand Gemachtes ist immer mindestens „Rein“ | 1 | 10 |
| | | | | **47** |

### Blatt Feuer (Rubin) – Öfen und Schmelze

| Ring | Knoten | Wirkung | Stufen | Funken gesamt |
|---|---|---|---|---|
| 1 | Heiße Glut | alle Öfen +5 % je Stufe | 5 | 5 |
| 1 | Sparsames Feuer | −10 % Holz je Stufe | 3 | 3 |
| 1 | Doppelter Tiegel | 5 % Chance je Stufe auf einen zweiten Posten | 3 | 3 |
| 2 | Flussmittel-Kunde | Gemenge +0,5 Posten je Stufe (3 → 4) | 2 | 4 |
| 2 | Meisterbrief Feuer | Öfen, Blasebälge, Spiegelfelder, Gemenge-Maschinen, Formmaschinen und Sonnenschmelze bis Level 35 / 40 | 2 | 4 |
| 2 | Weißglut | Reinheit aus Öfen +4 % je Stufe | 3 | 6 |
| 3 | Sonnenbündel | Spiegelfeld +25 % je Stufe, Sonnenöfen nachts +25 % je Stufe | 2 | 6 |
| 3 | Ewige Flamme | Öfen ab Level 20 brauchen kein Holz mehr | 1 | 3 |
| 3 | Schmelzfluss | Wannen- und Sonnenöfen +15 % je Stufe | 2 | 6 |
| Krone | **Herz des Vulkans** | jeder Ofen arbeitet, als hätte er 10 Level mehr | 1 | 10 |
| | | | | **50** |

### Blatt Farbe (Kobaltblau) – Färben, Malen, Licht

| Ring | Knoten | Wirkung | Stufen | Funken gesamt |
|---|---|---|---|---|
| 1 | Satte Farben | +10 % Pulver je Erz je Stufe | 5 | 5 |
| 1 | Ruhiger Pinsel | alle Malstationen +8 % je Stufe | 3 | 3 |
| 1 | Klarblick | alle Scheiben +2 % Reinheit je Stufe | 3 | 3 |
| 2 | Farbenlehre | Farbvielfalt +5 % mehr je Farbe und Stufe (10 % → 20 %) | 2 | 4 |
| 2 | Meisterbrief Farbe | Mühlen, Bäder, Malstationen, Bleigießereien, Fensterbänke und -pressen, Rosettenwerke bis Level 35 / 40 | 2 | 4 |
| 2 | Musterbuch | 3 neue Muster, Fenster mit 2+ Mustern +10 % Licht | 1 | 2 |
| 3 | Leuchtfarben | farbige Scheiben +50 % Licht je Stufe | 2 | 6 |
| 3 | Rosettenharmonie | Harmonie-Bonus doppelt | 1 | 3 |
| 3 | Makellos | 5 % Chance je Stufe, dass ein Teil gleich makellos wird | 2 | 6 |
| Krone | **Lebendiges Glas** | Licht aller Fenster und Rosetten × 2, bemaltes Glas schimmert | 1 | 10 |
| | | | | **46** |

### Blatt Weg und Werk (Kupfergrün) – Bänder, Lager, Kräne, Kraft

| Ring | Knoten | Wirkung | Stufen | Funken gesamt |
|---|---|---|---|---|
| 1 | Geölte Rollen | Bänder und Rutschen +6 % je Stufe | 5 | 5 |
| 1 | Größere Lager | Lagerplatz +20 % je Stufe | 3 | 3 |
| 1 | Kraftwerk | Kraft aus allen Quellen +8 % je Stufe | 3 | 3 |
| 2 | Meisterbrief Werk | Bagger, Strandrechen, Siebe, Pochwerke, Bohrer, Kraftquellen, Kräne, Seilbahn, Lager, Dombauhütte bis Level 35 / 40 | 2 | 4 |
| 2 | Langer Arm | Kranreichweite +4 m je Stufe | 3 | 6 |
| 2 | Doppelgondel | Seilbahn-Gondeln tragen 16 statt 8 | 1 | 2 |
| 3 | Rohrpostdruck | Rohrpost +50 % je Stufe | 2 | 6 |
| 3 | Sortierkunst | Weichen filtern auch nach Reinheit | 1 | 3 |
| 3 | Brückenbau | Bänder in zwei Ebenen übereinander | 1 | 3 |
| Krone | **Fluss des Lichts** | alle Wege +50 %, Kräne und Dombauhütte setzen doppelt so schnell | 1 | 10 |
| | | | | **45** |

### Blatt Zunft (Manganviolett) – Gesellen

| Ring | Knoten | Wirkung | Stufen | Funken gesamt |
|---|---|---|---|---|
| 1 | Zunftsiegel | +1 Gesellen-Platz je Stufe (6 → 11) | 5 | 5 |
| 1 | Lehrgeld | Gesellen lernen +15 % schneller je Stufe | 3 | 3 |
| 1 | Kräftige Kost | Gesellen +5 % je Stufe | 3 | 3 |
| 2 | Talentsucher | 10 % Chance je Stufe, dass ein Bewerber eine Seltenheit besser ist | 3 | 6 |
| 2 | Meisterbrief Zunft | Rang bis 6 / 7 Sterne | 2 | 4 |
| 2 | Bediener | Bediener-Bonus +25 % mehr je Stufe | 2 | 4 |
| 3 | Wandergesellen | an eine neue Küste kommen 6 statt 3 Gesellen mit | 1 | 3 |
| 3 | Feierabendlied | nach dem Abendleuchten 2 min alle Gesellen +50 % je Stufe | 2 | 6 |
| 3 | Vorarbeiter | der Geselle mit dem höchsten Rang gibt allen im Umkreis von 12 m +10 % je Stufe | 2 | 6 |
| Krone | **Die große Zunft** | alle Gesellen eine Seltenheit höher, Bewerber mindestens „Geselle“ | 1 | 10 |
| | | | | **50** |

### Blatt Hafen (Silbergelb) – Handel, Ereignisse, Abendleuchten

| Ring | Knoten | Wirkung | Stufen | Funken gesamt |
|---|---|---|---|---|
| 1 | Gutes Geschäft | Kontor +10 % je Stufe (50 % → 80 % des Werts) | 3 | 3 |
| 1 | Abendsegen | Abendsegen +15 % je Stufe | 5 | 5 |
| 1 | Langer Atem | Offline-Zeit +2 h je Stufe (8 → 14 h) | 3 | 3 |
| 2 | Treue Kundschaft | Händlerschiff kommt 25 % öfter je Stufe | 2 | 4 |
| 2 | Glücksspürer | Funde +25 % je Stufe, Sonnensand öfter | 3 | 6 |
| 2 | Sonderaufträge | +1 Auftrag auf der Tafel und +25 % Lohn je Stufe | 2 | 4 |
| 3 | Pilgerstrom | Deko lockt mehr Leute an: +2 % / +3 % Abendsegen je Deko-Stück, höchstens +50 % / +75 % | 2 | 6 |
| 3 | Langer Sonnenuntergang | Abendleuchten dauert 2 min (die Nacht wird kürzer), Gesellen dabei +100 % | 1 | 3 |
| 3 | Kapitänsfreund | Händler bringt 2 Waren mehr und gibt 15 % Rabatt | 1 | 3 |
| Krone | **Ewiges Abendrot** | einmal pro Tag ein zweites Abendleuchten auf Knopfdruck | 1 | 10 |
| | | | | **47** |

**Ganze Rosette: 285 Funken.** Die erste Kathedrale bringt etwa 240 (Abendleuchten ~150, Bauabschnitte 68, Erfolge 20), also gut vier Fünftel. Der Rest kommt an der nächsten Küste, denn die Meisterrosette bleibt beim Prestige erhalten, und jede neue Küste öffnet einen weiteren Ring.

## Ereignisse

| Ereignis | Wann | Was passiert |
|---|---|---|
| Händlerschiff „Seeschwalbe“ | ab Abschnitt 4, etwa alle 25 min, liegt 5 min im Hafen | Banner oben, Schiffsglocke. Verkauft: Goldflitter (2.000 T), Silber (ab 11), Sonnensand (ab 12, 20.000 T), Kohle (ersetzt 10 Holz, 30 T), einen besonderen Bewerber (mindestens Meister), Deko, 1 Sonnenfunken (10.000 T, jedes Mal × 3). Tauscht 3 Sonnensand gegen 1 Sonnenfunken. Sucht eine Ware zum doppelten Preis („Gesucht: 200 blaue Scheiben“) |
| Aufträge | ab Abschnitt 2, Tafel am Kontor | 3 Aufträge aus dem Dorf, z. B. „Fischer Hinnerk braucht 30 klare Scheiben für sein Bootshaus – 180 T“. Lohn: das 1,5-Fache des Werts, manchmal eine Glasperle. Alle 5 min kommt ein neuer |
| Sonnensand | ab Abschnitt 4, etwa alle 15 min für 2 min (ab 12 doppelt so oft) | goldene Lichtsäule auf der Düne, funkelnder Ton. Von Hand ausgraben (3 s), ab Level 30 auch Bagger |
| Funde im Sieb | ständig | kleine Lichtsäule in Seltenheitsfarbe über dem Sieb, kurzes Aufleuchten im Feed |
| Flaschenpost | etwa alle 30 min am Strand | 12 Briefe einer verschollenen Kapitänin (siehe „Sammeln“) |
| Wetter | jeden Morgen | windig, normal oder Flaute. Nichts geht kaputt, nur die Windkraft schwankt |
| Gezeiten | zweimal pro Tag | Flut: Gezeitenräder stark. Ebbe: breiter Strand, Strandrechen +50 % |
| Pilgerfest | bei jedem fertigen Bauabschnitt | Glocken, Musik, Wimpel und Konfetti im Dorf |

## Sammeln und Deko

- **Glasperlen-Album:** 40 alte Glasperlen aus dem Sieb, in 5 Seltenheiten. Jede mit einem Satz („Perle eines Seefahrers, der nie ankam“). Volles Album: dauerhaft +10 % Licht.
- **Flaschenpost:** 12 Briefe der Kapitänin Maren, die vor Jahren mit ihrem Schiff verschollen ist. In Dünenhafen erzählt man sich: „Wenn an der Küste ein Licht aus Glas leuchtet, finden die Schiffe heim.“ Beim Finale kehrt ihr Schiff zurück.
- **Bernstein:** verkaufen (50 T) oder als Deko aufstellen.
- **Deko für den Domplatz:** Brunnen, Bänke, Laternen aus Glas, Wimpel, Blumenkübel, Pinien, Glasfiguren. Jedes Deko-Stück lockt Leute an: +1 % Abendsegen, höchstens +25 %.

## Wirtschaft und Balance

- **Taler** kommen aus dem Baulohn (sobald ein Teil sitzt), dem Abendsegen, dem Kontor und Aufträgen. Am Anfang fast nur Baulohn, später macht der Abendsegen ein Zehntel bis ein Drittel aus.
- **Startgeld:** 50 T (von Anselm). Damit reicht es für die erste Sandrutsche und kurz danach den zweiten Lehmofen.
- **Baupreise:** Jede neue Spitzenmaschine kostet beim Freischalten etwa 2–8 Minuten Einnahmen.
- **Zielwerte** (mit dem Sim-Spieler prüfen):

| # | Bauabschnitt | Glasstücke | Dauer | fertig nach | Glasstücke/min | Baulohn ca. |
|---|---|---|---|---|---|---|
| 1 | Grundstein | 10 | 4 min | 0:04 | 2,5 | 10 T/min |
| 2 | Fundament | 60 | 8 min | 0:12 | 7,5 | 25 T/min |
| 3 | Portal | 180 | 12 min | 0:24 | 15 | 55 T/min |
| 4 | Langhaus-Wände | 550 | 18 min | 0:42 | 30 | 150 T/min |
| 5 | Erste Fenster | 1.200 | 22 min | 1:04 | 55 | 480 T/min |
| 6 | Strebewerk | 2.400 | 25 min | 1:29 | 96 | 900 T/min |
| 7 | Querschiff | 4.300 | 30 min | 1:59 | 143 | 2.100 T/min |
| 8 | Chor | 6.800 | 35 min | 2:34 | 194 | 3.800 T/min |
| 9 | Gewölbe und Dach | 10.500 | 40 min | 3:14 | 262 | 5.900 T/min |
| 10 | Vierungskuppel | 14.500 | 45 min | 3:59 | 322 | 8.600 T/min |
| 11 | Portalfassade | 18.000 | 50 min | 4:49 | 360 | 17.000 T/min |
| 12 | Doppeltürme | 21.500 | 50 min | 5:39 | 430 | 19.000 T/min |
| 13 | Turmspitzen | 20.000 | 45 min | 6:24 | 444 | 24.000 T/min |

Damit dauert die erste Kathedrale etwa 6,5 Stunden (32 Spieltage). Die späten Abschnitte sind die langen, dort läuft der Werkplatz meist von selbst und man baut um und levelt.

- **Abschnitt 2 ist bewusst knapp:** Er soll sich nach „jetzt brauche ich Hilfe“ anfühlen. Mit Jonte, Anselm und einem zweiten Lehmofen schafft man 7,5 Ziegel pro Minute gerade so.
- **Lichtwert-Ziele:** Ende Abschnitt 4 etwa 300 (3 Funken pro Tag), Ende Abschnitt 9 etwa 35.000 (5 Funken), Ende etwa 250.000 (6 Funken).
- **Meilensteine zum Prüfen:** Grundstein nach etwa 4 min · erste Rutsche nach etwa 5 min · erste farbige Scheibe nach etwa 30 min · erstes Fenster nach etwa 45 min · erste Rosette nach etwa 1:50 h · erste Maschine auf Level 20 nach etwa 2:45 h · Finale nach 6–7 h.

## Neue Küste (Prestige)

Nach Abschnitt 13 kann man an einer neuen Küste neu anfangen.

- **Ruhm** = Wurzel aus (Lichtwert am Ende / 100), abgerundet. Bei 250.000 also 50 Ruhm. Jeder Ruhm gibt dauerhaft +2 % Tempo und Taler.
- **Es bleibt:** die ganze Meisterrosette, Sammlungen, Deko, Rosetten-Entwürfe, Erfolge und 3 Wandergesellen (mit Rang und Eigenschaften, mit Skill 6).
- **Neuer Ring:** Jede neue Küste öffnet einen weiteren Ring der Meisterrosette (Ring 4, 5, 6) mit stärkeren Knoten. So bleiben Sonnenfunken immer etwas wert.
- **Es beginnt neu:** Maschinen, Taler, Bauland, Kathedrale.
- **Startpaket** ab 20 Ruhm: Gussbank, Glasbläserbank und Schleuderbank sind gleich freigeschaltet.
- **Seekarte:** handgezeichnete Karte der Küsten mit Kompassrose, die alten Bauwerke leuchten darauf.

| Küste | Bauwerk | Glasstücke | Neu |
|---|---|---|---|
| 1 Dünenhafen | Glaskathedrale | 100.000 | – |
| 2 Felsenbucht | Leuchtturm aus Glas | 250.000 | Linsen schleifen, Nachtleuchten statt Abendleuchten, Sturmnächte |
| 3 Nebelinsel | Glaspalast mit Wintergarten | 600.000 | Pflanzen wachsen im Glashaus, Dampf als Kraftquelle |
| 4 Meerenge | Glasbrücke zwischen zwei Küsten | 1,5 Mio. | von beiden Ufern bauen, Bänder über das Wasser |

## Bedienung (PC)

| Taste | Aktion |
|---|---|
| W A S D | laufen |
| Maus | umsehen |
| Shift | rennen (keine Ausdauer) |
| Leertaste | springen, Leiter hoch. Am Lehmofen: Blasebalg |
| Linksklick | Werkzeug benutzen: schaufeln, hacken, nehmen, setzen, bauen |
| Rechtsklick | werfen (mit „Wurfkunst“), Bauen abbrechen |
| E | benutzen: Maschinenfenster, Geselle, Station, Eimer ausleeren |
| Q | Werkbuch (Baumenü) |
| R | drehen beim Bauen |
| F | abbauen (in den Werkhof, Level bleibt) |
| Shift + Linksklick mit Hammer | Maschine +1 Level |
| Tab | Bauansicht von oben |
| H | Woran hakt's? (größten Engpass zeigen) |
| K | Meisterrosette |
| G | Gesellen-Übersicht |
| M | Karte der Bucht |
| 1–5 | Werkzeug: Hände · Schaufel · Spitzhacke (ab 3) · Hammer · Schubkarre (Skill) |
| Strg + Z | Bauen rückgängig |
| Esc | Pause und Menü |

## Bildschirm und HUD

Aufgebaut wie im Stil-Vorbild: oben in der Mitte der große Fortschritt, oben rechts Geld, links Neuigkeiten und die aktuelle Aufgabe, unten die Werkzeugleiste. Skizze für Abschnitt 10 in der Ego-Sicht:

```
┌──────────────────────────────────────────────────────────────────────────────────────────┐
│ ✦ Fenster gesetzt +550 T   ╭─ KATHEDRALE  32.120 / 100.000 · 32 % ────╮      ◉ 84.310 T  │
│ » Die Seeschwalbe legt an  │ █████████████░░░░░░░░░░░░░░░░░░░░░░░░░░░ │      ☀ 3 Funken  │
│                            ╰─ Abschnitt 10 · Kuppel · 6.120 / 14.500 ─╯ Tag 18 · ☼ 4:12  │
│ ╭─ VIERUNGSKUPPEL ── 42 % ──╮                                           Kraft 184 / 210  │
│ │ ▬ Ziegel   1.128 / 2.700 │                                                             │
│ │ ▢ klar       880 / 2.000 │                                                             │
│ │ ◆ farbig   3.410 / 8.000 │                    +                                        │
│ │ ⊞ Fenster    117 / 300   │   ( E  Wannenofen „Glutbert“ · Lv 14 )                      │
│ ╰──────────────────────────╯                                                             │
│                                                                                          │
│      [1 Hände] [2 Schaufel] [3 Hacke] [4 Hammer]                 Q Werkbuch · K Rosette  │
└──────────────────────────────────────────────────────────────────────────────────────────┘
```

- **Oben Mitte: Kathedralen-Leiste.** „KATHEDRALE 32.120 / 100.000 · 32 %“ mit breitem Balken (Türkis, wird zum Ende golden), darunter der aktuelle Abschnitt. Beim Setzen eines Teils springt die Zahl hoch und der Balken blitzt.
- **Oben rechts:** Taler mit Münze, darunter Sonnenfunken (pulsiert, wenn man etwas kaufen kann), Tag und Zeit bis zum Abendleuchten als kleiner Sonnenbogen, darunter die Kraft (ab Abschnitt 3). Einnahmen steigen als „+550 T“ in Gold auf.
- **Links oben: Neuigkeiten.** Höchstens 4 Zeilen, blenden nach 6 s aus: gesetzte Fenster und Rosetten, Funde, Händler, fertige Lagen.
- **Links: Abschnittskarte.** Name und Prozent, darunter jede Ware mit Symbol und „gesetzt / gebraucht“. Maus drüber (oder in der Bauansicht): Tempo pro Minute und geschätzte Restzeit („Fenster +3,1/min · noch 59 min“).
- **Mitte:** kleiner Punkt als Fadenkreuz, darunter die Hinweis-Pille für das, was man anschaut: „E Wannenofen „Glutbert“ · Lv 14“, bei Teilen Ware, Farbe und Reinheit.
- **Unten Mitte:** Werkzeugleiste mit quadratischen Plätzen, rechts die wichtigsten Tasten. Beim Bauen stattdessen „Linksklick Bauen · R Drehen · F Abbauen · Rechtsklick Fertig“. Blendet sich nach 10 Benutzungen aus.
- **Am Anfang fast leer:** Abschnitt 1 zeigt nur Kathedralen-Leiste, Taler, Abschnittskarte und Fadenkreuz. Werkzeugleiste ab dem zweiten Werkzeug, Sonnenfunken ab dem ersten Funken, Kraft ab Abschnitt 3.
- **Schwebende Zahlen:** Taler in Gold, Licht in Türkis, über dem Teil, das sie bringt.
- **Glas-Lämpchen** an jeder Maschine: grün läuft, gelb wartet auf Zutaten, rot Ausgang voll, blau zu wenig Kraft, orange kein Holz.

### Werkbuch (Q)

```
╭─ WERKBUCH ───────────────────────────────────────────────────────── ◉ 84.310 T ── ✕ ╮
│ ▸ Sand & Strand  │ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ │
│ ▶ Feuer          │ │  [Bild]  │ │  [Bild]  │ │  [Bild]  │ │  [Bild]  │ │   ???    │ │
│ ▸ Formen         │ │ Lehmofen │ │Hafenofen │ │Wannenofen│ │Sonnenofen│ │          │ │
│ ▸ Farbe          │ │  6/min   │ │  24/min  │ │  80/min  │ │ 200/min  │ │          │ │
│ ▸ Malen & Fassen │ │          │ │          │ │          │ │  ab Ab-  │ │  ab Ab-  │ │
│ ▸ Wege           │ │   43 T   │ │ 1.605 T  │ │ 22.898 T │ │schnitt 11│ │schnitt 12│ │
│ ▸ Kraft          │ └──────────┘ └──────────┘ └──────────┘ └──────────┘ └──────────┘ │
│ ▸ Bauen          │                                                                  │
│ ▸ Deko           │   Bedarfsrechner ▸                                               │
╰─────────────────────────────────────────────────────────────────────────────────────╯
```

- Großes, helles Fenster, links die Reiter, rechts Kacheln mit Bild, Name, Grundwerten und Preis-Knopf (zu teuer: Preis rot). Gesperrte Kacheln zeigen „ab Abschnitt 11“.
- Klick wählt, dann hängt die Bauvorschau am Fadenkreuz.
- **Bedarfsrechner** (ab Abschnitt 5): Ware und Ziel wählen („10 Fenster pro Minute“), er zeigt die ganze Kette mit der Zahl der nötigen Maschinen bei ihrem jetzigen Durchschnitts-Level.

### Maschinenfenster (E)

```
╭─ WANNENOFEN ────────────────────────────────────── „Glutbert“ ✎ ─╮
│  Lv 14 / 30   ████████████░░░░░░░   Ausbau II bei Lv 20          │
│  Tempo     408 Posten/min                                        │
│            Grund 80 · Level ×2,55 · Schnell ×1,3 · Svea ×1,54    │
│  Reinheit  84 % (Rein)      Kraft 12 · Holz 1 je 10 Posten       │
│  Spezialisierung Lv 10:  [■ Schnell +30 %]  [□ Gemenge-Profi]    │
│  Bediener:  Svea ★★★  Meister · Feuerfest · Sänger               │
│  Heute 3.912 · Gesamt 21.480 · Rekord 412/min      ● läuft       │
│  [ Aufwerten +1 · 8.727 T ]  [ +10 ]  [ Alle Wannenöfen +1 ]     │
│  [ Umsetzen ]  [ Abbauen ]                                       │
╰──────────────────────────────────────────────────────────────────╯
```

- Rechts am Bildschirm, die Maus ist frei, solange es offen ist.
- Das Tempo zeigt immer, woraus es sich zusammensetzt. So versteht man, warum Leveln, Spezialisierung und Gesellen etwas bringen.
- Gesellen zieht man aus der Gesellen-Übersicht auf den Platz oder klickt „Bediener wählen“.
- Einstellungen der Maschine stehen darunter (Farbe, Muster, Rezept, Filter).

### Weitere Fenster

- **Meisterrosette (K):** siehe oben. Bildschirmfüllend, Hintergrund Abendhimmel.
- **Gesellen-Übersicht (G):** Karten mit Gesicht, Name, Seltenheit, Rang-Sternen, Eigenschaften und aktueller Arbeit. Klick zeigt den Gesellen in der Welt.
- **Bauansicht (Tab):** Die Kamera schwebt über den Werkplatz, die Maus ist frei, Leertaste hält die Zeit an. Bänder zieht man mit der Maus. Schalter „Fluss“: Bänder nach Auslastung eingefärbt (grün → rot), Warenströme als Linien in ihrer Farbe.
- **Woran hakt's? (H):** In beiden Ansichten pulsiert der größte Engpass rot mit Schild, z. B. „Engpass: 6 Malerpulte warten auf Schwarzlot – Farbmühle „Mahlwin“ ist zu 100 % ausgelastet“. Ein zweiter Druck zeigt den nächsten.
- **„Während du weg warst“:** Fenster in der Mitte, Glasstücke, Taler und Abendsegen zählen hoch, dann „3 Abendleuchten verpasst: +X T“.
- **Titelbild und Pause** im selben Stil: Fensterkarte links, dahinter fährt die Kamera langsam um die Kathedrale.

## Look

**Stil-Vorbild:** das Spiel „How They Built the Pyramids“ aus dem Video https://www.youtube.com/watch?v=wrWPxf1a8nQ. Es zeigt:

- Ego-Sicht, beide Hände halten Gegenstände unten im Bild
- eine sonnige Wüste: kräftig blauer Himmel, heller Sand, flacher Dunst zum Horizont, Tafelberge, Palmen
- weich schattierte, vereinfachte Formen mit runden Kanten, satte und warme Farben
- Holzförderbänder auf Stelzen, riesige Mengen gleicher Teile (Ziegelstapel, volle Bänder)
- Stände und Werkstätten mit gestreiften Markisen und bunten Mustern
- rundliche Figuren mit Namensschild (Name groß, Eigenschaften farbig darunter)
- HUD: oben Mitte eine Fortschrittsleiste „x / y Ziegel – %“, oben rechts ein Geld-Kästchen mit Symbol, links Neuigkeiten und Aufgaben in halbdurchsichtigen Kästen, unten Mitte eine kleine Werkzeugleiste, schwebende goldene Zahlen
- Menüs: großes helles Fenster mit dunklem Rand, dicke Titelschrift, Reiter links, Kachelraster mit Bild, Name und Preis-Knopf
- eine stilisierte Weltkarte mit Bestenliste

Die Glaskathedrale übernimmt diese **Stil-Richtung**, aber keine Modelle, Bilder, Symbole, Namen oder Bildschirme daraus: eigene Welt (Küste statt Wüste, Glas statt Ziegel, Gotik statt Pyramide), eigene Formen, eigene Farben im Detail. Standbilder als Gedächtnisstütze liegen lokal in `Notizen/Design-Bibliothek/Bilder/Stil-Vorbild-Glaskathedrale/` (nicht im Repo).

| Merkmal | So in der Glaskathedrale |
|---|---|
| Licht | sonnige Küste: kräftig blauer Himmel, heller Dünensand, türkises Meer, flacher Dunst zum Horizont. Tageslauf mit goldenem Abend. Das Abendleuchten ist das eigene Markenzeichen |
| Formen | vereinfacht und weich wie im Vorbild, alle Kanten leicht abgerundet. Gotik in Spielzeugform (spitze Bögen, dicke Pfeiler, klobiges Maßwerk). Werkstätten aus Holz und Lehm mit Segeltuch-Dächern in Streifen (Türkis-Weiß, Sand-Rot) |
| Material | matt: Sand, Holz, Lehm, Segeltuch, Fels. Glänzend ist nur das Glas, so sticht es immer heraus |
| Masse | Bänder voller glühender Posten, Kisten voller Scheiben, Stapel von Glasziegeln, Lager mit sichtbarem Inhalt. Die Kathedrale aus zehntausenden einzelnen Teilen |
| Figuren | Gesellen als rundliche Figuren mit eigenem Look (Lederschürze, Schutzbrille, Halstuch in Seltenheitsfarbe), Namensschild mit Name und Sternen. Dorfleute in hellen Leinenkleidern mit Strohhüten |
| Bedienfelder | hell wie im Vorbild, aber eigener Stil „Sandstein mit Bleirand“: cremige Flächen, dunkler Rand wie eine Bleirute, kleine farbige Glassteine in den Ecken, türkise Knöpfe |
| Zahlen | schwebende Zahlen in Gold (Taler) und Türkis (Licht) mit dunklem Rand |
| Karte | statt Globus eine handgezeichnete Seekarte mit Kompassrose (Prestige) |

**Glas**

- Glas ist das Einzige, was glänzt: heller Rand zum Rand hin (Fresnel), weiche Spiegelung des Himmels, Lichtkante.
- **Heißes Glas** glüht orange-gelb und kühlt in 4 s zu seiner Farbe ab. Wer neben einem Band steht, sieht den Farbverlauf entlang des Bandes.
- **Klarglas** ist leicht türkis, **Farbglas** satt. Steht die Sonne hinter dem Glas, leuchtet es von innen.
- **Glasziegel** sind klobige Blöcke mit hellerem Kern, wie große Bonbons.
- Unter Glas liegen auf dem Boden farbige Lichtflecken und ein leichtes, wanderndes Glanzmuster, besonders beim Abendleuchten.
- **Die Kathedrale** funkelt am Tag türkis-klar mit kleinen Glitzerpunkten und glüht am Abend in allen Farben.

**Farben**

| Wofür | Farbe |
|---|---|
| Sand | hell `#F3DDA6`, Schatten `#D8B06A`, Dünenkamm `#FBE9BE` |
| Meer | flach `#3FD0C9`, tief `#1F7FA6`, Schaum `#F4FBFA` |
| Himmel | Mittag `#7EC8F0` → Horizont `#CFEFFF`, Abend `#FFB36B` → `#E0577A`, Nacht `#1D2350` |
| Klippen | `#C97A4A`, dunkel `#8E4E33` |
| Holz und Lehm | Holz `#A8703F`, dunkel `#6B4426`, Lehm `#C4683F`, Segeltuch `#F4EDE0` |
| Glas | klar `#D9F6F4`, Kobaltblau `#2F5BEA`, Kupfergrün `#24B47E`, Manganviolett `#8E4EC6`, Eisenbernstein `#F2A33A`, Goldrubin `#D7263D`, Silbergelb `#F7D84A`, Sonnenglas `#FFF1B8` (glüht) |
| Heißes Glas | `#FFB347` → `#FF6A1A` |
| Blei und Fassungen | `#3A3F47` |
| Seltenheit | grau `#A7ADB4` · grün `#46A758` · blau `#3E7BFA` · lila `#8E4EC6` · gold `#FFB224` |
| Bedienfelder | Fläche `#F5E6C8` (96 % deckend), Innenfeld `#EAD8B2`, Rand `#3B2F2A` (2 px), Text `#3B2F2A`, Nebentext `#7C6B57`, Knopf `#1FA39B` mit weißer Schrift, zu teuer `#C8323C`, Balken `#1FA39B` → `#E9B44C` |
| Schwebende Zahlen | Taler `#F2C14E`, Licht `#5FE3D8` |
| Bauvorschau | `#46D37E` / `#FF5A5F` (je 40 % deckend) |

- **Farbenblind-Hilfe** (Einstellung): Jede Glasfarbe bekommt zusätzlich ein Zeichen (Blau ◆, Grün ●, Violett ▲, Bernstein ■, Rubin ♥, Gelb ★), auf dem Glas und in allen Listen.
- **Stufen** erkennt man an Material und Farbe: Holz und Lehm → Ziegel und Bronze → Messing und Buntglas → Gold mit leichtem Glühen.
- **Schriften:** Lilita One für Überschriften (dick, rund), Inter für Text und Zahlen (feste Ziffernbreite).

## Klang und Musik

| Ereignis | Klang |
|---|---|
| Schaufeln | weiches „Schff“, Sand rieselt in den Eimer |
| Ofen | Fauchen, Blasebalg „Fuuh“, Blubbern |
| Posten fertig | tiefes „Blopp“ |
| Abkühlen | feines Knistern, dann klares „Pling“ (Ziegel tiefer, Scheiben höher) |
| Schleudern | Surren, das höher wird |
| Färben | Zischen im Bad |
| Malen | Pinselstrich, leises Kratzen |
| Fenster fertig | Glockenspiel-Akkord |
| Teil gesetzt | „Klonk“ (Ziegel), „Kling“ (Scheibe), Akkord (Fenster), kleiner Chor (Rosette) |
| Lage fertig | drei Glocken |
| Bauabschnitt fertig | Glockengeläut aus dem Dorf, Jubel, Möwen |
| Abendleuchten | weiche Orgelfläche und Chor-„Aah“, Glasharfe beim Hochzählen |
| Level aufwerten | Hammer-„Klong“, Funken, kurzer Aufwärtston. Ausbau: ein voller Akkord |
| Bänder | Holz klappert, Leder brummt weich, Messing klingelt leise, Glas summt |
| Seilbahn, Rohrpost, Kräne | Seilsurren und „Klack“ an der Station · „Fffft – Plopp“ · Holzknarzen und Kette |
| Kraft | Windrad rauscht, Gezeitenrad plätschert |
| Welt | Meeresrauschen (lauter bei Flut), Möwen, Wind über der Düne, nachts Grillen |
| Händlerschiff | Schiffsglocke, Horn |
| Sonnensand und Funde | Funkeln, aufsteigender Ton |
| Gesellen | kurze Laute („Hm!“, „Jawoll!“), Pfeifen bei der Arbeit |

- **Musik:** warm und akustisch, aus Code: Gitarren-Arpeggios, Flöte, Handtrommel, 90 Schläge pro Minute. Sie wächst mit der Kathedrale: Abschnitt 1–3 nur Gitarre, 4–7 dazu Flöte, 8–10 Streicher, 11–13 Chor. Beim Abendleuchten wird alles leiser, nur Glasharfe und Chor. Nachts nur Gitarre und Grillen.
- **Regeln:** Tonhöhe pro Klang um ±5–10 % verändern. Pro Klangart höchstens 6 gleichzeitig. Maschinenklänge rasten auf das Sechzehntel-Raster der Musik ein, wenn der nächste Rasterpunkt höchstens 60 ms entfernt ist (wie bei Paketfieber), sonst klingen sie sofort und leiser. Klänge, die der Spieler auslöst, kommen immer sofort.

## Technik

- **Projekt:** Godot 4.7, GDScript, Renderer Forward+. `In Arbeit/Glaskathedrale/` mit `project.godot`, Start über `start.bat` (`--path "%~dp0."`, mit CRLF speichern), Export als Windows-.exe über `export_presets.cfg` + `export.bat`. Aufbau in `README.md`, Arbeitsstand in `CLAUDE-NOTIZEN.md`.
- **Ordner:** `skripte/` (Spiel), `skripte/sim/` (Simulation ohne Nodes), `szenen/`, `modelle/` (.glb), `shader/`, `ui/` (Thema, Schriften, Symbole), `daten/` (Kathedrale, Bauabschnitte), `tools/` (Tests, Sim-Spieler).
- **Autoloads:** `Bal` (alle Zahlen zentral in `bal.gd`: Rezepte, Preise, Level-Formel, Skill-Baum, Bauabschnitte), `Spiel` (Zustand, speicherbar), `Optionen`, `Ton`.
- **Simulation getrennt von der Darstellung:** Daten in Packed-Arrays, feste 30 Schritte pro Sekunde über einen eigenen Zeit-Akkumulator. Läuft auch headless (Tests, Balance, Offline) und im Schnelldurchlauf.
- **Teile auf Bändern:** wie bei Paketfieber als geordnete Listen pro Strecke, jedes Teil hält Abstand zum Vordermann. Jedes Teil speichert Ware, Farbe, Reinheit und Geburtszeit (für das Abkühlen).
- **Sand in Rutschen** ist ein Strom (Menge pro Meter), keine einzelnen Teile. Auf Bändern fährt Sand als kleine Häufchen (1 Häufchen = 4 Sand).
- **Teile zeichnen:** ein `MultiMeshInstance3D` pro Form (Häufchen, Posten, Ziegel, Scheibe, bemaltes Glas, Fenster, Rosette, Erz, Pulversack, Holz, Tang, Muschel, Bleirute). Farbe, Reinheit und Geburtszeit stecken in den Instanzdaten (`INSTANCE_CUSTOM`). Der Glas-Shader rechnet daraus Farbe, Funkeln und Abkühlen. Puffer als Ganzes schreiben (`RenderingServer.multimesh_set_buffer`).
- **Kathedrale als Daten:** `daten/kathedrale.json` mit allen Plätzen (Abschnitt, Lage, Position, Drehung, Ware, Farbe). Gezeichnet als MultiMesh pro Ware und Abschnitt. Fertige Abschnitte werden zu wenigen festen Meshes zusammengefasst (weniger Draw-Calls). Offene Plätze als leuchtende Umrisse per Shader, nur in der Nähe des Spielers und in der Bauansicht.
- **Kathedralen-Baukasten** in Blender: Pfeiler, Wandstück, Spitzbogen-Rahmen, Maßwerk, Strebebogen, Kuppelsegment, Turmspitze, Gerüst. Daraus erzeugt ein Skript die Platzliste.
- **Abendleuchten:** DirectionalLight3D als Sonne mit Tageslauf, Himmel per Shader (Verlauf, Sonne, Wolken). Hinter den großen Fenstern und Rosetten stehen SpotLight3D mit **Projektor-Textur** (`light_projector`), die aus den eingesetzten Farben erzeugt wird. So fallen echte farbige Lichtflecken auf den Domplatz. Höchstens 8 solche Lichter, der Rest leuchtet nur über Emission. Volumetrischer Nebel wird abends stärker (Lichtstrahlen). Fensterglas leuchtet stärker, je mehr die Sonne hinter ihm steht.
- **Düne:** Höhenfeld als Bild, daraus Mesh und `HeightMapShape3D` (nur der Bereich um den Spieler wird neu berechnet). Ein Stich macht eine Mulde, der Wind füllt sie in 60 s wieder auf.
- **Meer:** Shader mit Wellen und Schaum am Ufer. Die Gezeiten heben und senken die Wasserfläche um 1,5 m, der Strand wird breiter und schmaler.
- **Spieler:** CharacterBody3D, Leitern und Gerüste zum Klettern. Beide Hände hängen an der Kamera und werden ohne Tiefentest zuletzt gezeichnet (oder mit eigener Kamera im SubViewport, in Phase 0 ausprobieren).
- **Gefangene Maus:** In der Ego-Sicht bekommen alle HUD-Controls `mouse_filter = IGNORE` (Falle aus Clean the Skyscraper). Fenster und Minispiele geben die Maus frei und sperren solange die Ego-Steuerung. Eingaben mit echten Events testen (`Input.parse_input_event`).
- **UI:** Control-Nodes mit gemeinsamem Thema (`ui/thema.tres`: `StyleBoxFlat` in Creme mit 2 px dunklem Rand und 8 px Ecken, Glassteine als kleine Bilder in den Ecken). Schriften als OFL-Dateien im Projekt. Die Meisterrosette ist ein eigenes Control, das Segmente, Ringe und Maßwerk mit `_draw()` aus den Daten in `bal.gd` zeichnet. Namensschilder in der Welt als `Label3D` mit Billboard.
- **Grafik:** Tonemapping AgX, Glow nur für Helles (heißes Glas, Abendleuchten, Lichtsäulen), SSAO, leichter Dunst, Farbkorrektur Richtung warm. MSAA 4x. Drei Qualitätsstufen (Niedrig: ohne volumetrischen Nebel und Projektor-Lichter, nur Emission).
- **Gegen Flimmern:** Streifen auf Markisen, Bleiruten-Linien und Maßwerk im Shader gefiltert zeichnen (Kantenbreite per `fwidth`), Erfahrung aus Clean the Skyscraper.
- **Modelle:** Ziegel, Scheiben, Bänder, Kisten, Lager aus Code (Quader mit Fase). Kathedralen-Baukasten, Gesellen, Anselm, Dorfleute, Schiff, Kräne, Öfen, Windrad, Gezeitenrad und Dünenwurm in Blender (über Blender-MCP) als .glb. Ein gemeinsamer Farbatlas statt vieler Materialien.
- **Ton:** `synth.gd` und `ton.gd` aus Clean the Skyscraper übernehmen und anpassen. Maschinen als `AudioStreamPlayer3D`.
- **Speichern:** JSON in `user://glaskathedrale_v1.json` mit Versionsnummer und Umbau-Funktion für alte Stände. Erst in eine Hilfsdatei schreiben, dann umbenennen. Teile auf Bändern werden mitgespeichert (höchstens 5.000). Autosave alle 30 s und beim Schließen.
- **Zeitraffer fürs Finale:** Bei jedem Abendleuchten wird gespeichert, wie viele Plätze pro Abschnitt gefüllt sind. Das Finale spielt das als Zeitraffer ab.
- **Offline:** Zeit seit dem letzten Speichern (höchstens 8 h plus Skills) × Durchsatz der letzten 5 Minuten. Abendleuchten siehe oben.
- **Leistung:** Ziel 60 fps auf einem normalen Spiele-PC mit 5.000 Teilen auf Bändern und rund 72.500 Kathedralen-Plätzen. Wird die Simulation in GDScript zu langsam, zuerst die Abstands-Listen, dann notfalls den Kern als GDExtension (C++). Vorher messen.
- **Tests:** Testbilder per `--write-movie <scratch>/b.png --fixed-fps 30 --quit-after N -- --ansicht=N`, Simulation und Balance headless (`--headless --script tools/sim_test.gd`) mit Kennzahlen statt nur Bildern.
- **Balance-Test:** Ein Sim-Spieler mit festen Bauplänen spielt die Kathedrale im Schnelldurchlauf und schreibt Abschnitts-Zeiten, Taler, Lichtwert und Funken in eine Tabelle, die mit „Wirtschaft und Balance“ verglichen wird.

## Erfolge

Jeder Erfolg gibt 1 Sonnenfunken (20 insgesamt).

| Erfolg | Bedingung |
|---|---|
| Erster Stein | Grundstein gelegt |
| Hundert Ziegel | 100 Glasziegel gesetzt |
| Glasbläser | erste klare Scheibe von Hand |
| Feine Arbeit | 10 makellose Teile von Hand |
| Erste Farbe | erste farbige Scheibe |
| Erstes Fenster | erstes Fenster gesetzt |
| Eigene Rosette | erste Rosette nach eigenem Entwurf |
| Volle Harmonie | eine Rosette mit voller Harmonie |
| Regenbogen | alle 6 Farben in der Kathedrale |
| Zunft | 10 Gesellen |
| Legende | eine Legende angeheuert |
| Meisterstück | erste Maschine auf Level 30 |
| Sonnenfund | ersten Sonnensand ausgegraben |
| Ohne Holz | alle Öfen ohne Holz |
| Seilbahnfahrt | einmal selbst mit der Seilbahn gefahren |
| Sammler | 20 Glasperlen |
| Heimkehr | alle 12 Briefe der Flaschenpost |
| Abendrot | 25 Abendleuchten gesehen |
| Lichtmeer | Lichtwert 100.000 |
| Vollendet | Kathedrale fertig |

## Statistik

Glasstücke gesamt und pro Ware, Sand von Hand geschaufelt, bester Tag, Lichtwert-Verlauf als Kurve, fleißigste Maschine (mit Namen), fleißigster Geselle, höchstes Level, Spielzeit, Zeit pro Bauabschnitt.

## Einstellungen

Grafik-Stufe, Sichtfeld (Standard 75°), Maus-Empfindlichkeit, Tastenbelegung, Lautstärken (Musik, Klänge, Welt), Minispiele (normal / schnell), Farbenblind-Hilfe, Kopfwackeln aus, Hinweise zurücksetzen.

## Bewusst nicht drin

- Glasbruch, Verlust, Verderben: Nichts geht kaputt
- Game Over, Strafen, Zeitdruck mit Folgen
- Hitze- oder Durst-Mechanik
- Echtgeld, Werbung, Wartesperren
- Online-Bestenliste (vorerst)
- Ägypten, Pyramiden und alles aus „How They Built the Pyramids“: keine Modelle, Bilder, Symbole, Namen oder Bildschirme daraus. Das Video gibt nur die Stil-Richtung vor, gebaut wird alles selbst
- Bewegungsunschärfe und starkes Kopfwackeln
- Mehrspieler (vorerst, siehe Offene Fragen)

## Phasen

0. [ ] **Look-Probe (zuerst):** Godot-Projekt mit `start.bat`. Düne mit Mulden, Meer mit Schaum, ein Stück Werkplatz und Domplatz, eine Kathedralen-Ecke (2 Pfeiler, 1 Spitzbogenfenster, 1 kleine Rosette). Tageslauf mit Abendleuchten (Projektor-Licht und Lichtstrahlen). Ein Band mit 300 glühenden Posten, die abkühlen. Hände mit Eimer und Schaufel. Zwei HUD-Felder im Stil „Sandstein mit Bleirand“. Testbilder neben die Standbilder legen und vergleichen, bis der Look sitzt. Dabei messen: fps mit 5.000 Teilen auf Bändern und rund 72.500 Kathedralen-Plätzen.
1. [ ] **Spielbarer Kern (Abschnitt 1–4, etwa 45 Minuten):** Simulation in festen Schritten (headless testbar), Ego-Steuerung mit Händen, Schaufel, Spitzhacke und Hammer, Bauansicht, Raster, Düne, Treibholz, Lehmofen mit Blasebalg, Gussform, Glasbläserbank mit Minispiel, Sandrutsche, Holzband, Zusammenführung, Weiche, Lager, Dünenschaufel, Gussbank, Schleuderbank, Klippen mit Pochwerk, Mörser, Farbmühle, Tauchbad (Blau, Grün), Kraft (Tretrad, Windrad, Windblasebalg), Kontor mit Aufträgen, Zunfthaus und Gesellen (Schaufeln, Trageweg, Blasebalg, Glasbläser, Hauer, Maurer, Tretrad, Bediener) erst als einfache Figuren, Anselm, Kathedrale Abschnitt 1–4 mit Lagen und Setzen, Abendleuchten (einfach), Maschinen-Level bis 10 mit Namensschild und Ausbau I, Meisterrosette Ring 1, HUD (Kathedralen-Leiste, Taler, Funken, Uhr, Kraft, Abschnittskarte, Neuigkeiten, Hinweis-Pille, Werkzeugleiste), Werkbuch, Maschinenfenster, Lämpchen, Werkhof, Rückgängig, Speichern und Laden, Hinweise für die ersten Minuten.
2. [ ] **Bis zur ersten Rosette (Abschnitt 5–7):** Malerpult mit Minispiel, Eisen und Blei, Bleigießerei, Fensterbank mit Puzzle, Handsieb mit Funden und Album, Lederband, Händlerschiff, Hafenofen, Eimerkettenbagger, Lastenkran, Ring 2, Zylinderstrecker, Seilbahn, Baukran, Gemenge-Kette, Rosettenbank mit Entwurf und Harmonie, Rosettenwerk, Schablonenpresse, Mangan und Bernstein, Gezeitenrad mit Gezeiten, Rüttelsieb, Wetter, Spezialisierungen, Bauland 2–3, Sonnensand, Bedarfsrechner, „Woran hakt's?“.
3. [ ] **Bis zum Finale (Abschnitt 8–13):** Wannenofen, Guss-Karussell, Farbwanne, Fensterpresse, Messing- und Glasband, Glasrohrpost, Waschtrommel, Ausbau II, Walztisch, Stollenbohrer, Großmühle, Dombauhütte, Goldrubin, Ring 3, Dünenwurm, Musterwalze, Spiegelfeld, Sonnenofen, Turmkran, Silbergelb, Meisterstück mit allen Meistereffekten, Sonnenschmelze, Krone, Große Rosette, Finale „Das große Leuchten“ mit Zeitraffer und Marens Schiff, Flaschenpost, Deko, Offline-Fortschritt, Bauland 4.
4. [ ] **Gefühl und Feinschliff:** Musik mit Schichten, alle Klänge, Partikel, Gesellen und Dorfleute als Blender-Figuren mit Animationen, Kathedralen-Baukasten in Blender, Statistik, Erfolge, Einstellungen mit Grafik-Stufen, Tastenbelegung und Farbenblind-Hilfe, Balance mit dem Sim-Spieler (Zielwerte-Tabelle), Leistungstest, Export als .exe.
5. [ ] **Neue Küste:** Ruhm, Seekarte, Wandergesellen, Startpaket, Felsenbucht (Leuchtturm aus Glas), Nebelinsel (Glaspalast), Meerenge (Glasbrücke).

## Glas-Wissen für Ladetipps

Im Spiel als „Wusstest du?“ beim Laden. Vor dem Einbau noch einmal kurz nachschlagen.

- Glas besteht vor allem aus Quarzsand. Asche (Soda oder Pottasche) lässt den Sand bei niedrigerer Hitze schmelzen, Kalk macht das Glas haltbar.
- Mittelalterliches Waldglas war grünlich, schuld war das Eisen im Sand.
- Schon ein Hauch Gold färbt Glas tiefrot: Goldrubinglas.
- Kobalt färbt Glas blau, Kupfer grün, Mangan violett.
- In kleinen Mengen macht Mangan grünliches Glas farblos. Glasmacher nannten es darum „Glasmacherseife“.
- Glasmaler malen mit Schwarzlot, einer dunklen Farbe aus Glaspulver und Metalloxid, die im Ofen eingebrannt wird.
- Mit Silbergelb konnten Glasmaler ein Stück Glas gelb färben, ohne ein neues Stück einzusetzen.
- Mondglas: Glasmacher bliesen eine Kugel und schleuderten sie zu einer flachen Scheibe. In der Mitte blieb ein dicker Knubbel, der Butzen.
- Bleiruten halten die Stücke eines Buntglasfensters zusammen.
- Die großen Rosetten gotischer Kathedralen messen über zehn Meter.

## Offene Fragen

- Kraft-System behalten (wie die Laufräder im Vorbild) oder für mehr Ruhe weglassen?
- Name: „Glaskathedrale“ oder etwas Eigenes wie „Sandlicht“?
- Sollen die Minispiele später ganz automatisch laufen, oder bleibt „schnell“ (Ergebnis „Klar“) die beste Lösung?
- Rosetten-Entwurf: nur 12 Felder oder bei großen Rosetten mehrere Ringe?
- Koop zu zweit wie im Video?
- Erst Paketfieber oder erst Glaskathedrale bauen? Beide teilen viel Technik (Band-Simulation, Ego-Steuerung, HUD, Ton). Was zuerst gebaut wird, liefert die Grundlage für das andere.
- Controller-Steuerung später nachrüsten?

## Stand

- 15.12.2026: Bauplan erstellt, noch kein Code. Zahlen nachgerechnet: Bauabschnitte ergeben genau 100.000 Glasstücke, die Meisterrosette 285 Funken.
