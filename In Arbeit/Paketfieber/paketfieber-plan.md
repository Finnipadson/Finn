# Paketfieber – Bauplan

Incremental-Automatisierungsspiel im Weihnachtsstress. Aus einer winzigen Paketannahme im verschneiten Dorf **Kleinpackhausen** wird Tag für Tag ein riesiges Sortierzentrum: Erst sortierst du jedes Paket selbst, dann übernehmen Aushilfen, Förderbänder, Scanner, Weichen, Sorter und Roboter – bis zehntausende Pakete pro Stunde durch deine Halle rauschen.

Stand: Bauplan vom 14.12.2026, noch kein Code. Entstanden aus der Ideensammlung „Incremental mit Automatisierung“ ([[Ideen]]).

## Idee

**Kernversprechen:** Jedes Paket landet am richtigen Ort – und du hast das System gebaut, das es dorthin bringt.

Was Paketfieber besonders macht:

1. **Sortieren ist von Natur aus befriedigend.** Dinge landen dort, wo sie hingehören – tausendfach, sichtbar, mit Geräusch.
2. **Erst selbst, dann Maschine.** Jede Maschine übernimmt einen Handgriff, den du vorher selbst gemacht hast (Tabelle „Handgriff → Maschine“).
3. **Adventskalender als Fortschritt.** 24 Tage, jeden Morgen ein Türchen mit etwas Neuem, jeden Tag mehr Pakete. Heiligabend ist das Finale.
4. **Fieberthermometer statt Kombozähler.** Läuft die Halle fehlerfrei, steigt das „Paketfieber“ bis 41,5 °C – und jedes Paket bringt bis zu dreifach.
5. **Echte Technik, eigener Look.** Abweiser, Pusher, Kippschalen-Sorter, Scantunnel, Nachcodierung und Roboter-Sortierung gibt es wirklich – hier in einem gemütlichen Pixel-Winterdorf.
6. **Die Welt reagiert.** Jeder Ortsteil, der Pakete bekommt, wird festlicher: Kerzen, Lichterketten, Sterne, Schneemänner. Der Baum auf dem Marktplatz wächst mit.

## Entscheidungen

| Thema | Entscheidung |
|---|---|
| Name | Paketfieber |
| Datei | `In Arbeit/Paketfieber/paketfieber.html` (eine Datei) |
| Technik | HTML5 Canvas 2D + Vanilla JS, keine Bibliotheken. Leisten und Fenster als HTML über dem Canvas. Ton per Web Audio synthetisiert |
| Look | Pixel-Art von oben, alles prozedural im Code gezeichnet (keine Bilddateien). Warme Kartonfarben auf kühlem Hallenbeton, draußen verschneites Dorf |
| Plattform | PC mit Maus und Tastatur. Touch erst später (Bauen mit dem Finger ist ein eigenes Thema) |
| Druck | Gemütlich: kein Game Over. Rückstau sieht man (Paketberg, Lkw-Schlange), er kostet nur Zeit |
| Pause | Simulation steht wirklich, Bauen bleibt erlaubt |
| Abreißen | 100 % Rückerstattung – Umbauen soll nie wehtun |
| Spielzeit | Saison 1: 5–7 Stunden, danach weitere Saisons (Prestige) |
| Offline | Läuft mit dem zuletzt gemessenen Durchsatz weiter, max. 8 h (ausbaubar) |
| Währungen | € (Hauptwährung), Briefmarken (Sammeln), Ruf (Prestige). Kein Echtgeld, keine Werbung |
| Speichern | `localStorage` Key `paketfieber_v1`, Autosave alle 30 s und beim Schließen, Export/Import als Text |
| Namen | Nur erfundene Firmen und Orte. Keine echten Paketdienste, Logos oder Firmenfarben |

## So fühlt es sich an

### Die ersten 10 Minuten

- **0:00** Titelbild: verschneites Dorf bei Nacht, eine kleine Halle mit warmem Licht. „Neues Spiel“ → Kamera fährt in die Halle (unter 3 s).
- **0:03** Ein großes Türchen mit der „1“ wackelt. Klick → Holz knarzt, Licht fällt heraus: „Deine Paketannahme öffnet!“
- **0:08** Ein Lieferwagen setzt rückwärts an den Annahmetisch (piep, piep) und kippt 6 Pakete darauf. Ein einziger gelber Satz: „Zieh jedes Paket in den Wagen mit dem gleichen Zeichen.“ Der rote ●-Bollerwagen und der blaue ▲-Bollerwagen leuchten.
- **0:10** Erstes Paket gezogen → plopp, der Karton staucht sich, „+2 €“ fliegt zum Geldzähler. Oben steht „Tag 1: 1/20 Pakete“.
- **0:28** Die nächste Ladung kommt. Nur wenn noch nicht passiert: „Du kannst Pakete auch werfen!“ Treffer geben „Zielwurf!“ und eine steigende Tonfolge.
- **0:40** Der erste Bollerwagen ist voll (6 Pakete). Ein kleiner Lieferwagen holt ihn ab, hupt und fährt los: „+2 € Lieferbonus“, Münzen fliegen. Ein leerer Bollerwagen rollt nach.
- **1:15** 20/20 → Stempel „Tag 1 geschafft!“, der Kalender blättert um, draußen wird es kurz Morgen.
- **1:20** Türchen 2: „Deine erste Aushilfe: Jule.“ Jule stellt sich an den Tisch und sortiert mit – langsam, aber ohne dich. Zum ersten Mal läuft etwas von allein.
- **3:15** Türchen 3: Förderband. Ab heute kommen so viele Pakete, dass der Lieferwagen am großen Eingangstor entlädt. Eine leuchtende Punktlinie auf dem Boden zeigt, wo das erste Band hin soll: vom Tor zum Tisch. Kurz danach fährt das erste Glitzerpaket übers neue Band – Klick, „Geschnappt!“
- **5:30** Türchen 4: Abweiser. Du klickst ihn an, wählst ●, und das erste Paket biegt ohne dich in den richtigen Bollerwagen ab. Um diesen Moment geht es im ganzen Spiel.

### Ein Moment nach drei Stunden

Tag 20. Der Kippschalen-Rundlauf läuft seit zehn Minuten: 60 Schalen kreisen, kippen im Takt und lassen Pakete in acht Rutschen fallen. Zwei Expressbänder speisen ein, der Scantunnel piept wie ein Metronom. Das Thermometer steht auf 41,2 °C, in der Musik klingeln Schellen. Draußen fahren die Lkw im Minutentakt ins Dorf, und der Schlossberg hat gerade seine Lichterkette bekommen. Dann steigt über dem Band eine goldene Lichtsäule auf – „LEGENDÄR!“, ein Schneekugel-Paket – und du schnappst es im Vorbeifahren.

### Prinzipien und wie sie hier umgesetzt sind

| Prinzip | Umsetzung in Paketfieber |
|---|---|
| Erst selbst, dann Maschine | Jeder Handgriff bekommt später eine Maschine (Tabelle unten) |
| Alles ist sichtbar | Jedes Paket fährt wirklich übers Band, Geld fliegt als „+1 €“ hoch, Lkw fahren sichtbar ins Dorf |
| Gemeinsamer Takt | Maschinenklänge und Scanner-Piepser rasten auf den Takt der Musik ein, so groovt die Halle |
| Engpass sehen | Lämpchen an jeder Maschine (grün/gelb/rot), Leitstand-Ansicht zeigt den größten Engpass mit Namen |
| Perfektion belohnen | Fieberthermometer: fehlerfreie Halle = bis ×3 |
| Bauen ohne Frust | Bänder mit der Maus ziehen, 100 % Rückerstattung, Rückgängig, Baupläne, später Bau-Drohnen |
| Stufen erkennen | Holzrollen → Gummiband → Expressband → Turboband, schnellere Bänder sehen auch schneller aus |
| Rauszoomen | Halle → Dorf (Saison 1), später Stadt, Region, Welt |
| Zurückkommen lohnt sich | „Während du weg warst“-Bildschirm, wartende Türchen |
| Prestige ohne Schmerz | Alte Standorte laufen als Zubringer weiter, Baupläne bleiben erhalten (Ruf-Baum) |

## Spielablauf

### Kernschleife

```
Lkw kommt an → Entladen → Vereinzeln → Erkennen (Scanner) → Sortieren (Weichen, Sorter)
  → Rollwagen / Lkw am Ausgangstor → Lkw fährt ins Dorf → Geld
  → bauen, aufrüsten, Kunden gewinnen → mehr Pakete → ...
```

Zwei Stellschrauben, die der Spieler gegeneinander abwägt:

- **Paketaufkommen:** steigt jeden Adventstag von selbst und mit jedem neuen Kunden.
- **Kapazität:** Bänder, Weichen, Sorter, Tore.

Ist das Aufkommen größer als die Kapazität, wächst draußen ein Paketberg und die Lkw stehen Schlange. Ist es kleiner, stehen Maschinen leer, also neue Kunden gewinnen. Kunden lassen sich jederzeit pausieren, das Eingangstor lässt sich schließen (Annahmestopp).

### Adventskalender: 24 Tage (Saison 1)

- Jeder Tag hat ein **Tagessoll** (zugestellte Pakete). Ein Tag dauert genau so lange, bis sein Soll erfüllt ist – es gibt keine Uhr. Dann kommt ein kurzer „Feierabend“-Moment (2 s, das Spiel läuft weiter), der Kalender blättert sofort zum nächsten Morgen um, und das neue Türchen wartet, bis du es öffnest.
- **Türchen öffnen** = Belohnung in 3 Takten: Vorfreude (Türchen wackelt, Glöckchen), Öffnen (Holz knarzt, Licht, Funken), Ergebnis (der Inhalt fliegt in die Bauleiste und leuchtet dort, bis man ihn benutzt).
- **Tagessoll:** 20 Pakete an Tag 1, danach ×1,42 pro Tag (auf runde Zahlen gerundet). Saison 1 hat damit rund 213.000 Pakete.
- **Tagesbewertung:** ★ Soll erfüllt · ★★ weniger als 2 % Fehler (Irrläufer und Bruch) · ★★★ mindestens 40 % der Tageszeit „heiß“ oder besser (ab 39,5 °C). An Tag 1–4 fehlt das Thermometer noch oder ist ganz neu: Dort gibt es den dritten Stern für einen Tag ganz ohne Fehler. Die Sterne stehen danach auf dem Türchen.
- **Offline** füllt sich das Tagessoll weiter, die Türchen warten. Feste Ereignisse (Nikolaus, Krümel, Schneesturm) starten erst, wenn du wieder spielst, und Tag 24 schließt man nur selbst ab: Offline füllt sich sein Soll höchstens bis 90 %.

| Tag | Soll | Türchen (am Morgen) | Neu im Spiel |
|---|---|---|---|
| 1 | 20 | „Deine Paketannahme öffnet“ | Ziehen und Werfen von Hand, 2 Ziele (● Marktplatz, ▲ Mühlenweg), Rollwagen und Lkw |
| 2 | 30 | Aushilfe Jule | Erstes Personal |
| 3 | 40 | Förderband (Holzrollen) | Ziel ■ Tannenhang |
| 4 | 60 | Abweiser | Erstes Paket ohne dich, Weichen-Regeln, Klärtisch |
| 5 | 80 | Kunde „Spielwaren Holzwurm“ + Dorfansicht + Rollwagen und Lkw | Kunden, Rauszoomen ins Dorf, Abfahrtstafel |
| 6 | 120 | Pusher + Fähigkeit Kaffeerunde (Y) | Nikolaus-Ereignis mit Stiefelpaketen |
| 7 | 160 | Verteiler + Zusammenführung | Ziel ★ Sonnenhof |
| 8 | 230 | Kunde „Möbel Kantig“ + Gabelstapler + Hallenerweiterung 1 | Sperrgut (XL), Sperrgut-Bosse |
| 9 | 330 | Scanner-Tor + Gummiband (Stufe 2) | Lage des Etiketts wird wichtig |
| 10 | 470 | Kunde „Weinhandlung Rebstock“ + Sanft-Aufsatz | Zerbrechliche Pakete, Zufallsereignisse |
| 11 | 660 | Kunde „Modehaus Faden & Fein“ + Rollen-Ausschleuser + Eigenschafts-Filter | Tüten (bleiben im Rollen-Ausschleuser hängen) |
| 12 | 940 | Leitstand + Fähigkeit Turbo (X) | Weichen stellen sich selbst ein |
| 13 | 1.300 | Kunde „Konditorei Zuckerguss“ + Hallenerweiterung 2 | Express, Ziele ♥ Kirchgasse und ◆ Hafenkante |
| 14 | 1.900 | Vereinzeler + Expressband (Stufe 3) | Ereignis „Ein Paket miaut!“ → Hallenkatze Krümel |
| 15 | 2.700 | Fundbüro + Röntgen + Briefmarkenalbum | Pakete ohne Adresse, Sammeln |
| 16 | 3.800 | Baupläne + Brücke + Kippwender | Kopieren und Einfügen |
| 17 | 5.400 | Schiebeschuh-Sorter + Kunde „Buchhandlung Eselsohr“ | Viele kleine Päckchen |
| 18 | 7.700 | Scantunnel + Waage + Fähigkeit Sternstunde (C) | Nachporto |
| 19 | 11.000 | Hallenerweiterung 3 + Containerwechsler + Kunde „Versandhaus Alles & Mehr“ | Ziele ✚ Neubaugebiet und ☾ Schlossberg |
| 20 | 15.500 | Kippschalen-Rundlauf | Das Herzstück der Saison |
| 21 | 22.000 | Nachcodierplatz + Verbesserung Schrifterkennung | Verschmierte Etiketten |
| 22 | 31.000 | Teleskopband + Turboband (Stufe 4) + Puffer | Direkt in den Lkw laden |
| 23 | 45.000 | Bau-Drohnen + Hallenerweiterung 4 | Ereignis Schneesturm |
| 24 | 63.000 | „Der letzte Ansturm“ | Finale, danach Bescherung (Saisonende) |

### Erst von Hand, dann Maschine

| Handgriff | Am Anfang | Erste Hilfe | Maschine | Endstufe |
|---|---|---|---|---|
| Pakete aus dem Lkw holen | Lkw kippt auf den Tisch | Aushilfe entlädt | Förderband ab Tor | Teleskopband (fährt in den Lkw hinein) |
| Paket zum richtigen Rollwagen bringen | Ziehen oder werfen | Aushilfe am Tisch | Abweiser, Pusher | Kippschalen-Rundlauf |
| Etikett lesen | Hinschauen | – | Leser in der Weiche (nur Etikett oben) | Scantunnel (alle Seiten) |
| Unlesbares entziffern | Selbst raten | Aushilfe am Nachcodierplatz | – | Schrifterkennung |
| Weichen einstellen | Jede Weiche anklicken | – | Leitstand (Sortierplan) | – |
| Volle Rollwagen tauschen | Rollt langsam von selbst | Aushilfe | Containerwechsler | Teleskopband (kein Rollwagen mehr) |
| Klemmer lösen | Klick | Aushilfe als Technik | richtige Filter (Tüten am Rollen-Ausschleuser vorbei) | geschlossenes Deck, Puffer, gute Planung |
| Sperrgut-Bosse bewegen | Gabelstapler selbst fahren | Aushilfe mit Staplerschein | – | – |
| Bauen und Aufrüsten | Jedes Teil einzeln | – | Baupläne | Bau-Drohnen (Aufrüst-Welle) |

### Hand-Sortieren und Werfen

- Paket greifen: Es hebt sich, der Schatten wird größer. Ziehen und über einem Rollwagen loslassen = sicher.
- Werfen: mit Schwung loslassen, das Paket fliegt im Bogen bis zu 4 Felder weit. Landet es in der Öffnung des richtigen Rollwagens: „Zielwurf!“, Serien mit steigender Tonhöhe. Ein leichter Sog hilft ab 0,5 Feldern Nähe (größer mit „Griffige Handschuhe“).
- Zerbrechliches lieber nicht werfen: 30 % Bruch („Klirr … Hoppla.“). Sperrgut (XL) kann man gar nicht werfen, nur langsam ziehen.
- Liegt das Etikett seitlich oder unten, sieht man es von oben nicht. Beim Greifen dreht man das Paket automatisch so, dass das Etikett lesbar ist.
- Der Tisch fasst 12 Pakete. Ist er voll, wartet der nächste Lieferwagen.
- Daneben: Das Paket landet auf dem Boden und muss neu aufgehoben werden.
- Das Werfen bleibt das ganze Spiel nützlich: am Klärtisch, bei Sonderpaketen, bei Fieber-Ereignissen.

### Klärtisch und Ehrenrunde

- Der Annahmetisch vom Anfang bleibt als **Klärtisch**: Was keine Weiche lesen kann, fährt geradeaus bis hierher.
- Am Klärtisch: Paket anklicken → Etikett erscheint groß → aufs Rückführband legen (es gilt jetzt als erkannt) oder direkt in einen nahen Rollwagen werfen. Eine Aushilfe schafft 0,4 Pakete pro Sekunde. Weitere Klärtische kosten 100 € (×1,07). Pakete ohne Adresse wandern vom Klärtisch automatisch ins Fundbüro.
- **Ehrenrunde:** Ein Band zurück an den Anfang ist erlaubt, aber ein Paket mit Etikett unten bleibt unlesbar – ohne Kippwender oder Scantunnel fährt es ewig im Kreis (Erfolg „Ehrenrunde“).

### Fieberthermometer

- Oben rechts ein Thermometer von 36,5 bis 41,5 °C (ab Tag 4). Es steigt, solange die Halle **sauber** läuft: Pakete werden zugestellt, und in den letzten 10 s gab es keinen Irrläufer, keinen Bruch, keinen Klemmer und keinen Stau. Dann steigt es um etwa 1 °C in 25 s, nach oben hin langsamer: Von ganz unten bis FIEBER dauert es rund 3 Minuten. Das Thermometer läuft über den Tageswechsel weiter.
- Stufen: unter 38 °C ×1 · ab 38 °C „warm“ ×1,5 · ab 39,5 °C „heiß“ ×2 · ab 41 °C „FIEBER!“ ×3.
- Fehler kühlen ab: Irrläufer −0,8 °C, Bruch −1,2 °C. Solange irgendwo ein Klemmer oder Stau ist, verliert die Halle 0,1 °C pro Sekunde (einmal für die ganze Halle, nicht pro Stau). Ohne Zustellungen sinkt es langsam (−0,05 °C/s).
- **Klemmer:** Ein Paket hat sich verklemmt (Tüte im Rollen-Ausschleuser, Tüte zwischen zwei Kippschalen). Rotes Ausrufezeichen, bleibt bis zum Klick (1 s) oder bis eine Aushilfe kommt.
- **Stau:** Pakete stehen länger als 10 s komplett still, weil vorne etwas blockiert. Ein Rollwagen-Wechsel (6 s) oder Lkw-Wechsel (8 s) allein löst also nie einen Stau aus.
- Unerkannte Pakete, Ehrenrunden und der Rückstau draußen kosten kein Fieber.
- Bei FIEBER: Bänder glühen leicht orange, Münzen funkeln, in der Musik setzen Schellen ein, kurzer Stempel „FIEBER!“.
- Es hängt bewusst nicht vom Tempo ab, sondern davon, wie fehlerfrei die Halle läuft. Eine kleine saubere Halle kann genauso fiebern wie eine riesige.
- Offline zählt immer ×1.

### Irrläufer und Rückstau

- **Irrläufer:** Ein Paket im falschen Rollwagen bringt kein Geld, kühlt das Fieber und kommt mit einem roten Aufkleber in einer späteren Lieferung zurück.
- **Rückstau:** Pakete, die nicht in die Halle passen, stapeln sich draußen im Schnee zu einem Paketberg (ab einer gewissen Höhe mit Zahlenschild), die Lkw stehen auf der Straße Schlange. Kostet nur Zeit, kein Fieber. Der Express-Countdown startet erst beim Entladen. Der Berg wächst höchstens bis zur Menge von 10 Minuten Aufkommen; danach warten die Lkw einfach, es geht nichts verloren.

## Pakete

### Größen

| Größe | Aussehen | Länge auf dem Band | Rollwagen-Plätze | Grundwert |
|---|---|---|---|---|
| S – Päckchen | flach, klein | 0,4 Felder | ½ | 1 € |
| M – Paket | Standardkarton | 0,6 Felder | 1 | 2 € |
| L – Großpaket | großer Karton mit Kreuzband | 0,8 Felder | 2 | 4 € |
| XL – Sperrgut | Holzkiste, so breit wie das Band | 1,0 Felder | 4 | 10 € |

Das Eingangstor legt Pakete mit 0,2 Feldern Abstand aufs Band. Ein gemischter Strom braucht also im Schnitt 0,8 Felder pro Paket – daraus ergeben sich die Leistungen der Bänder. Nach einem Stau oder hinter einer vollen Zusammenführung liegen Pakete dicht an dicht (Abstand 0): Dann passen mehr aufs Band, aber kein Leser kann sie auseinanderhalten, bis ein Vereinzeler sie wieder auseinanderzieht.

An Tag 1–2 gibt es nur M-Pakete, ab Tag 3 auch S, ab Tag 5 L, ab Tag 8 XL.

**Paketwert** = Grundwert × Ortsteil-Faktor × Eigenschaft (Express pünktlich ×3) × Kunde (Weinhandlung ×1,5) × Fieber (×1 bis ×3) × Porto-Tarif × Album- und Ruf-Boni.

### Eigenschaften

| Eigenschaft | Zeichen | ab Tag | Anteil (Richtwert) | Problem | Lösung |
|---|---|---|---|---|---|
| Sperrgut (XL) | Holzkiste | 8 | 3 % | passt in keinen Sorter: vor einer Einschleusung oder einem Schiebeschuh blockiert es das Band | vorher per Filter „groß“ (ab Tag 11) oder hinter der Waage auf eine Strecke mit Abweiser oder Pusher leiten |
| Zerbrechlich | Glas-Symbol, rotes Band | 10 | 8 % | Bruchrisiko je Ausschleusung: Abweiser 10 %, Pusher 25 %, Rollen-Ausschleuser 5 %, Kippschale 5 % | Sanft-Aufsatz (−75 %), Schiebeschuh (0 %), Rundlauf mit geschlossenem Deck (0 %) |
| Tüte (S oder M) | knautschige Folie | 11 | 15 % | jede dritte Tüte, die ein Rollen-Ausschleuser ausschleusen soll, verklemmt sich; selten auch zwischen Kippschalen | per Filter vorbeileiten, Pusher, Schiebeschuh, Rundlauf mit geschlossenem Deck |
| Express | goldenes Band mit Uhr | 13 | 5 % | muss 90 s nach dem Entladen im Rollwagen sein (ein kleiner Ring zeigt die Zeit): pünktlich ×3, zu spät ×1 | Filter „Express“ auf kurzen Weg, Expressband, Vorfahrt an Zusammenführungen |
| Verschmiert | verwaschenes Etikett | 21 | 3 % | kein Scanner kann es lesen | Nachcodierplatz, Schrifterkennung |

Die Anteile hängen von den Kunden ab (siehe „Kunden“). Ein zerbrochenes Paket bringt nichts und zählt nicht fürs Tagessoll.

### Etiketten und Erkennung

| Lage des Etiketts | Anteil | Wer kann es lesen |
|---|---|---|
| oben | 65 % | Leser in jeder Weiche, Scanner-Tor, Scantunnel |
| seitlich | 25 % | Scanner-Tor, Scantunnel |
| unten | 10 % | nur Scantunnel – oder der Kippwender dreht es nach oben |
| verschmiert (ab Tag 21) | 3 % aller Pakete | nur Nachcodierplatz oder Schrifterkennung |

- Ein Scanner merkt sich das Ziel: Alle Weichen weiter hinten wissen danach Bescheid (wie echte Anlagen, die jedes Paket auf dem Band verfolgen). Ein kleiner Farbpunkt über dem Paket zeigt „erkannt“.
- Unerkannte Pakete fahren geradeaus, bis zum Klärtisch, in eine Ehrenrunde oder zum Nachcodierplatz – je nachdem, wie der Spieler baut.
- **Doppelerkennung:** Liegen zwei Pakete dicht an dicht (weniger als 0,1 Felder Abstand), kann kein Leser sie auseinanderhalten: Beide gelten als unerkannt. Deshalb gehören Scanner vor Zusammenführungen – oder ein Vereinzeler davor.

### Sonderpakete und Seltenheit

Sonderpakete tauchen zufällig im normalen Strom auf. Über ihnen schwebt ein Schild (Seltenheit und Name), seltene bekommen dazu eine Lichtsäule und einen leisen Glockenton, damit man sie auch herausgezoomt bemerkt. Anklicken im Vorbeifahren („Geschnappt!“) zahlt die Belohnung sofort und gibt +50 % Geld obendrauf (ein Sonderpaket wird beim Klick geschnappt statt gegriffen). Verpasste Sonderpakete bringen ihre Belohnung trotzdem beim Zustellen – man verliert nichts, Schnappen ist nur schöner. **Pech-Schutz:** Spätestens nach doppelt so vielen Paketen, wie die Chance angibt (Glitzerpaket: nach 400), kommt garantiert eins, und das erste Glitzerpaket kommt immer an Tag 3.

Seltenheitsstufen: Gewöhnlich (grau) · Ungewöhnlich (grün) · Selten (blau) · Episch (lila) · Legendär (gold) · Mythisch (Regenbogen).

| Sonderpaket | Seltenheit | ab Tag | Chance | Belohnung |
|---|---|---|---|---|
| Glitzerpaket | Selten (blau) | 3 | 1 : 200 | Paketwert ×5 |
| Prachtpaket | Episch (lila) | 6 | 1 : 2.000 | Paketwert ×25 und Funkenregen |
| Paket ohne Adresse | Ungewöhnlich (grün) | 15 | 1 : 800 | kann nicht zugestellt werden und landet im Fundbüro |
| Briefmarkenpaket | Selten (blau) | 15 | 1 : 1.500 | eine Briefmarke fürs Album |
| Schneekugel-Paket | Legendär (gold) | 15 | 1 : 10.000 | seltene Briefmarke und ein Deko-Teil |
| Wunschzettel an den Nordpol | Mythisch (Regenbogen) | 1 | 15 % je Adventstag, höchstens einer | 12 gesammelt → geheime Saison „Nordpol“ |

Die Überschrift der Enthüllung wächst mit der Seltenheit: „Selten!“ klein in Blau · „Episch!“ größer in Lila · „LEGENDÄR!“ in Gold mit Strahlen und leuchtendem Bildschirmrand · „MYTHISCH!!“ in Regenbogenfarben, die Musik setzt eine Sekunde aus, dann ein Chor.

### Sperrgut-Bosse

Ab Tag 8 kommt etwa alle 15 Minuten ein Riesenpaket (2×2 oder 3×3 Felder, solange Möbel Kantig liefert), angekündigt mit Banner: „Achtung, Sperrgut: ein Klavier!“. Weitere: Weihnachtsbaum (4 m), Riesen-Teddy, Kanu, Standuhr, Schaukelpferd in Lebensgröße, eine tickende Kiste (Kuckucksuhr).

- Kein Sorter nimmt es an. Du steigst per Klick in den Gabelstapler, fährst mit WASD (die Kamera folgt), hebst mit der Leertaste an, fährst zum richtigen Tor und setzt ab. Der Gabelstapler fährt über Bänder, aber nicht durch Maschinen und Wände.
- Bosse warten auf dem Sperrgut-Platz neben dem Eingang und blockieren nichts. Nach 10 Minuten holt der Kunde sie selbst wieder ab – ohne Strafe, nur ohne Belohnung.
- Mit der Verbesserung „Staplerschein“ fährt eine Aushilfe die Bosse weg, dann gibt es die halbe Belohnung.
- Aussteigen mit Rechtsklick oder Esc.
- Lohn: 200–2.000 € (steigt mit dem Tag), beim Absetzen ein kurzer Kamerawackler (abschaltbar).

## Kleinpackhausen

Winterdorf mit Fachwerkhäusern, Mühle am Bach, Kirche, kleinem Flusshafen, Neubaugebiet und Schloss auf dem Hügel.

| Ortsteil | Farbe | Zeichen | ab Tag | Wertfaktor |
|---|---|---|---|---|
| Marktplatz | Rot | ● | 1 | ×1,0 |
| Mühlenweg | Blau | ▲ | 1 | ×1,0 |
| Tannenhang | Grün | ■ | 3 | ×1,1 |
| Sonnenhof | Gelb | ★ | 7 | ×1,2 |
| Kirchgasse | Lila | ♥ | 13 | ×1,2 |
| Hafenkante | Orange | ◆ | 13 | ×1,3 |
| Neubaugebiet | Türkis | ✚ | 19 | ×1,4 |
| Schlossberg | Pink | ☾ | 19 | ×1,5 |

- Jedes Ziel hat Farbe **und** Zeichen, damit man es auch ohne Farbsehen unterscheiden kann.
- Jeder Ortsteil hat 5 Festlichkeitsstufen, die mit den zugestellten Paketen steigen: dunkel → Kerze im Fenster → Lichterkette → Sterne und Kränze → Schneemänner und Laternen.
- Der Baum auf dem Marktplatz wächst mit allen Paketen zusammen und bekommt an Heiligabend den Stern.
- In der Dorfansicht (ab Tag 5) sieht man die Lkw über die Straßen fahren. Kommt ein Lkw an, blinken die Häuser des Ortsteils kurz auf.

## Kunden

Kunden bringen zusätzliche Pakete mit eigener Mischung. Ein Türchen schaltet sie frei, unterschreiben kostet eine Vermittlungsgebühr, pausieren geht jederzeit.

| Kunde | ab Tag | Gebühr | Aufkommen | Mischung | Besonderheit |
|---|---|---|---|---|---|
| Postfiliale Kleinpackhausen | 1 | – | Grundaufkommen | S und M | – |
| Spielwaren Holzwurm | 5 | 50 € | +30 % | M, L | Pakete klappern beim Landen |
| Möbel Kantig | 8 | 300 € | +15 % | L, XL (30 %) | bringt die Sperrgut-Bosse |
| Weinhandlung Rebstock | 10 | 800 € | +20 % | M, 50 % zerbrechlich | Pakete ×1,5 wert |
| Modehaus Faden & Fein | 11 | 1.500 € | +40 % | 60 % Tüten | – |
| Konditorei Zuckerguss | 13 | 3.000 € | +25 % | S, 40 % Express | Stollen duften (kleine Partikel) |
| Buchhandlung Eselsohr | 17 | 10.000 € | +30 % | 80 % S | – |
| Versandhaus Alles & Mehr | 19 | 40.000 € | +100 % | alles gemischt | riesige Mengen |

- **Grundaufkommen:** 0,3 Pakete/s an Tag 1, ×1,15 pro Tag (Tag 24: etwa 7,5/s).
- Mit allen Kunden kommen an Tag 24 etwa 27 Pakete/s an. Das ist bewusst mehr, als die Halle am Saisonende schafft (etwa 20/s), und am letzten Tag verdoppelt „Der letzte Ansturm“ es noch einmal: Das Finale soll sich nach Ansturm anfühlen. Wer will, pausiert einen Kunden.

## Bauteile

### Bänder und Wege

| Teil | Was es tut | Leistung | Preis | ab Tag |
|---|---|---|---|---|
| Holzrollenbahn (Stufe 1) | rattert, Rollen drehen sich sichtbar | 1 Feld/s ≈ 1,25 Pakete/s | 2 € pro Feld | 3 |
| Gummiband (Stufe 2) | graues Band | 2 Felder/s ≈ 2,5/s | 10 € pro Feld | 9 |
| Expressband (Stufe 3) | blau mit Pfeilen | 4 Felder/s ≈ 5/s | 60 € pro Feld | 14 |
| Turboband (Stufe 4) | gold mit Bewegungslinien | 8 Felder/s ≈ 10/s | 250 € pro Feld | 22 |
| Verteiler | teilt auf zwei Bänder: abwechselnd 1:1 oder als Überlauf (nur wenn geradeaus voll ist) | wie das Band | 30 € | 7 |
| Zusammenführung | führt zwei Bänder zusammen, Vorfahrt einstellbar (abwechselnd, links, rechts) | wie das Band | 30 € | 7 |
| Brücke | führt ein Band über ein anderes (bis 4 Felder) | wie das Band | 150 € | 16 |
| Puffer (Stauförderer) | speichert bis 50 Pakete und gibt sie gleichmäßig ab | einstellbar | 4.000 € | 22 |

Bänder zieht man mit gedrückter Maustaste, Kurven entstehen automatisch. Aufrüsten geht pro Feld, pro Strecke oder (mit Bau-Drohnen) für die ganze Halle.

### Eingang

| Teil | Was es tut | Leistung | Preis | ab Tag |
|---|---|---|---|---|
| Eingangstor | Lieferwagen und Lkw docken an, Pakete rutschen mit Abstand aufs Band | 1,5 Pakete/s, mit Aushilfe 2,5/s | 1. gratis, weitere 300 € × 2 (nur an der Eingangswand) | 3 |
| Vereinzeler | macht aus dicht gedrängten Paketen eine Reihe mit Abstand | 6 Pakete/s | 1.500 € | 14 |
| Teleskopband | fährt in den Lkw hinein: am Eingang schnelles Entladen, am Ausgang direktes Verladen | Eingang 6 Pakete/s | 8.000 € | 22 |

- **Ankunft in Ladungen:** Pakete kommen nicht einzeln, sondern als Ladung: an Tag 1–4 im Lieferwagen mit 6 Paketen (Tag 1–2 direkt auf den Tisch), ab Tag 5 im Lkw mit 60–100 Paketen. Der Abstand zwischen den Ladungen ergibt das Aufkommen.

### Erkennung

| Teil | Was es tut | Leistung | Preis | ab Tag |
|---|---|---|---|---|
| Leser in der Weiche | eingebaut, liest nur Etiketten oben | – | – | 4 |
| Scanner-Tor | liest oben und seitlich (90 %), merkt sich das Ziel | 10 Pakete/s | 300 € | 9 |
| Kippwender | dreht Pakete, deren Etikett unten liegt | 4 Pakete/s | 900 € | 16 |
| Scantunnel | liest alle Seiten (99 %) | 20 Pakete/s | 20.000 € | 18 |
| Waage | misst Größe und Gewicht: Regeln nach Größe, findet zu wenig frankierte Pakete (jedes 12. Paket, +2 € Nachporto) | 20 Pakete/s | 15.000 € | 18 |
| Nachcodierplatz | verschmierte Etiketten entziffern (Minispiel) oder eine Aushilfe macht es | Aushilfe 0,5 Pakete/s | 8.000 € | 21 |

**Minispiel Nachcodierung:** Man sieht Bruchstücke wie „M_hl_nw_g“ oder eine krakelige Zeichnung, dazu drei Ortsteile zur Auswahl. Richtig gibt einen kleinen Bonus und eine Serie. Mit der Zeit wird es schwerer (mehr Auswahl, krakeliger). Aushilfen schaffen es langsam mit 95 % Trefferquote.

### Sortieren

| Teil | Was es tut | Leistung | Preis | ab Tag |
|---|---|---|---|---|
| Abweiser | Schwenkarm lenkt Pakete nach Regel zur Seite | 1,5 Ausschleusungen/s | 40 € | 4 |
| Pusher | schiebt Pakete per Druckluft zur Seite | 2,5/s | 120 € | 6 |
| Sanft-Aufsatz | für Abweiser und Pusher: Bruchrisiko −75 % | – | 200 € | 10 |
| Rollen-Ausschleuser | Rollen tauchen auf und lenken schräg ab, aber keine Tüten | 5/s | 800 € | 11 |
| Schiebeschuh-Sorter | 6 Felder lang, bis zu 4 Ausgänge, sanft, alles außer XL | 8/s | 12.000 € | 17 |
| Kippschalen-Rundlauf | Schleife aus Schalen (2 pro Feld, 5 Felder/s), Einschleusungen und Abwurfstellen frei setzbar; ist ein Ziel voll oder unbekannt, fährt das Paket eine Ehrenrunde | je Einschleusung 5/s, gesamt bis 20/s | 500 € pro Feld Schleife, Einschleusung 4.000 €, Abwurfstelle 2.000 € | 20 |
| Geschlossenes Deck | Verbesserung für den Rundlauf: keine Lücken zwischen den Schalen – nichts verklemmt sich, Zerbrechliches fällt sanft (Bruch 0 %) | – | 30.000 € | 20 |

**Weichen-Regeln:** Klick auf eine Weiche → Liste der Ziele zum Anhaken („raus nach links: ● ▲“). Ab Tag 11 auch nach Eigenschaften (Tüte, Zerbrechlich, Express, groß = L/XL), hinter einer Waage nach jeder Größe einzeln. Ab Tag 12 übernimmt der Leitstand das Einstellen.

- Ausgeschleuste Pakete landen auf dem Nachbarfeld: auf einem Band, das sie weiterträgt, oder direkt in einem Ausgangstor. Abwurfstellen des Rundlaufs führen über eine kurze Rutsche (bis 3 Felder) zum Tor oder auf ein Band.
- **Überlauf-Abwurf:** Eine Abwurfstelle des Rundlaufs kann „Überlauf“ sein. Dort fallen unerkannte Pakete und Pakete nach 3 Ehrenrunden hinaus, zum Beispiel aufs Band zum Klärtisch oder Nachcodierplatz. Ohne sie kreisen solche Pakete weiter und belegen Schalen – wie in echten Anlagen, in denen zu viele Rundläufer den Sorter verstopfen.

### Ausgang

| Teil | Was es tut | Leistung | Preis | ab Tag |
|---|---|---|---|---|
| Ausgangstor | sammelt Pakete für einen oder mehrere Ortsteile: bis Tag 4 im Bollerwagen (6 Plätze), ab Tag 5 im Rollwagen (20 Plätze) | – | das erste Tor jedes Ortsteils gratis, jedes weitere 50 € × 1,5 | 1 |
| Containerwechsler | tauscht volle Rollwagen in 2 s statt 6 s | – | 2.500 € | 19 |
| Teleskopband (Ausgang) | lädt direkt in den Lkw, kein Rollwagen mehr | – | 8.000 € (dasselbe Teil wie am Eingang) | 22 |

- **Tag 1–4:** Einen vollen Bollerwagen holt sofort ein kleiner Lieferwagen ab, nach 3 s steht ein leerer da.
- **Ab Tag 5:** Ein voller Rollwagen rollt von selbst zum Lkw (6 s, so lange ist das Tor zu und die Pakete warten davor). Eine Aushilfe schafft es in 4 s, der Containerwechsler in 2 s. Ist der Lkw gerade weg, warten bis zu 2 volle Rollwagen hinter dem Tor.
- Ein Lkw fasst 5 Rollwagen (100 Plätze), mit Teleskopband 200 Plätze. Er fährt, wenn er voll ist, spätestens aber alle 3 Minuten. Der nächste Lkw steht nach 8 s bereit, mit Wechselbrücken sofort.
- Ausgangstore setzt man frei an jede Wand außer der Eingangswand.

### Steuerung, Bauen, Personal

| Teil | Was es tut | Preis | ab Tag |
|---|---|---|---|
| Aushilfe | Mensch für Tisch, Entladen, Rollwagen, Technik oder Nachcodierung | 1. gratis, dann 25 € × 1,6 pro weiterer | 2 |
| Gabelstapler | fährst du selbst, für Sperrgut-Bosse | gratis | 8 |
| Leitstand | stellt alle Weichen und Sorter nach dem Sortierplan ein (einer pro Halle) | 2.500 € | 12 |
| Baupläne | Bereich kopieren und einfügen, Pläne speichern | gratis | 16 |
| Bau-Drohnen | bauen Baupläne und rüsten auf Knopfdruck ganze Bereiche auf | 30.000 € für 3 Drohnen, je 3 weitere 20.000 € | 23 |

- **Leitstand und Sortierplan:** Übersicht aller Ausgangstore, jedem Tor weist man einen oder mehrere Ortsteile zu. Der Leitstand sucht für jedes Ziel den Weg durch das Bandnetz und stellt alle Weichen so ein, dass jedes Paket den kürzesten Weg zu seinem Tor nimmt. Neu gebaute Weichen sind sofort richtig eingestellt.
- **Aufrüst-Welle:** „Alle Gummibänder auf Expressband“ → die Drohnen fliegen los und rüsten Feld für Feld auf, jedes mit Plopp und Funken. Die ganze Halle verwandelt sich in einer Welle.

### Aushilfen

- Höchstens 12 in Saison 1. Namen: Jule, Ole, Mehmet, Frieda, Bo, Lina, Kalle, Aylin, Piet, Smilla, Theo, Greta.
- Einsatzorte: Annahme- oder Klärtisch (0,4 Pakete/s), Eingangstor (+1 Paket/s Entladen), Rollwagen tauschen (4 s), Technik (löst Klemmer im Umkreis von 6 Feldern: hinlaufen, 2 s), Nachcodierplatz (0,5 Pakete/s), mit Staplerschein auch Gabelstapler.
- Aushilfen kosten nur einmal etwas, es gibt keine laufenden Kosten.
- Sie laufen zu ihrem Platz, tragen Pakete sichtbar, gähnen, wenn nichts zu tun ist, und freuen sich bei FIEBER.
- In der Statistik steht die „Aushilfe des Tages“ (die meisten Pakete).

## Fähigkeiten

| Taste | Fähigkeit | Wirkung | Abklingzeit | ab Tag |
|---|---|---|---|---|
| Y | Kaffeerunde | Aushilfen +100 % für 30 s | 4 min | 6 |
| X | Turbo | alle Bänder +50 % für 20 s | 5 min | 12 |
| C | Sternstunde | jedes Paket ×5 für 15 s | 8 min | 18 |

Die drei Tasten liegen auf deutscher Tastatur unten links nebeneinander (Y X C). Im Code über `event.code` (KeyZ, KeyX, KeyC), damit sie auf jedem Tastaturlayout an derselben Stelle liegen; angezeigt wird die echte Beschriftung (`navigator.keyboard.getLayoutMap()`, sonst Y X C). Mit gedrückter Strg-Taste lösen sie nichts aus, damit Strg+Y und Strg+C frei bleiben.

## Verbesserungen

Im Menü „Werkstatt“, in Stufen. Jede Stufe kostet das 2,5-Fache der vorigen.

| Verbesserung | Wirkung | Stufen | Startpreis | ab Tag |
|---|---|---|---|---|
| Griffige Handschuhe | Hand-Sortieren +20 %, größerer Wurf-Sog | 3 | 30 € | 1 |
| Kaffeemaschine | Aushilfen +25 % | 3 | 150 € | 2 |
| Größere Rollwagen | +50 % Plätze | 2 | 500 € | 5 |
| Porto-Tarif | alle Paketwerte +10 % | 5 | 1.000 € | 5 |
| Längere Lkw | +25 % Lkw-Plätze | 3 | 2.000 € | 5 |
| Bessere Etiketten | +5 % Etiketten oben | 2 | 3.000 € | 9 |
| Langer Feierabend | Offline-Zeit +2 h | 3 | 2.000 € | 10 |
| Glücksbringer | Sonderpakete +20 % | 3 | 300 € | 3 |
| Schneeketten | Schneesturm-Verspätung −50 % | 1 | 20.000 € | 22 |
| Schrifterkennung | Scantunnel liest verschmierte Etiketten (50 % / 90 %) | 2 | 25.000 € | 21 |
| Wechselbrücken | Lkw-Wechsel ohne Wartezeit | 1 | 30.000 € | 13 |
| Staplerschein | eine Aushilfe fährt Sperrgut-Bosse (halbe Belohnung) | 1 | 10.000 € | 12 |

Eine Verbesserung erscheint erst ab ihrem Tag in der Werkstatt.

## Ereignisse

Ab Tag 10 etwa alle 6–10 Minuten ein zufälliges Ereignis, angekündigt mit Banner und Countdown oben. Zufallsereignisse sind immer gut oder neutral.

| Ereignis | Dauer | Wirkung |
|---|---|---|
| Ansturm | 3 min | Paketaufkommen ×2 |
| Glitzer-Lieferung | 1 Lkw | ein Lkw nur mit Glitzerpaketen |
| Sperrgut-Boss | bis zugestellt | Riesenpaket (siehe oben) |
| Inspektor | 2 min | kein Irrläufer in der Zeit → Bonus in Höhe von 5 Minuten Einnahmen |
| Plätzchenduft | 1 min | Aushilfen +50 % |
| Weihnachtschor | 1 min | ein Chor singt vor der Halle, das Fieber steigt doppelt so schnell |

**Feste Ereignisse:**

- **Tag 6 – Nikolaus:** 3 Minuten lang 60 % kleine Stiefelpakete. Der Nikolaus läuft durch die Halle und lässt Schokotaler liegen (anklicken = Geld).
- **Tag 14 – „Ein Paket miaut!“:** Ein wackelndes Paket fährt übers Band. Anklicken → heraus springt **Krümel**, die Hallenkatze.
- **Tag 23 – Schneesturm:** 5 Minuten lang dauert jeder Lkw-Wechsel 30 s länger (auch mit Wechselbrücken, mit Schneeketten nur 15 s). Schnee weht durchs Tor, verschneite Pakete sind ×2 wert. Wer genug Ausgangstore und Puffer hat, kommt ohne Stau durch.
- **Tag 24 – „Der letzte Ansturm“:** den ganzen Tag doppeltes Aufkommen, Sonderpakete ×3, festliche Musik.

## Sammeln

### Briefmarkenalbum

- 48 Marken auf 4 Seiten: Dorfleben, Winter, Fahrzeuge, Raritäten. Jede Marke hat eine eigene Seltenheit.
- Jede volle Seite gibt dauerhaft +5 % Paketwert, auch in späteren Saisons.
- Die seltenste Marke: „Die Blaue Packhausen“ (Anspielung auf die Blaue Mauritius).
- Doppelte Marken werden in Geld getauscht (je seltener, desto mehr).

### Fundbüro mit Röntgen

- Pakete ohne Adresse landen im Fundbüro. Öffnen mit Röntgen-Enthüllung in 3 Schritten: Erst sieht man auf dem Röntgenschirm nur die Silhouette, dann füllt sich der Name als Lückenwort („G _ R T E N Z W E R G“), dann geht die Klappe auf.
- 40 Kuriositäten, zum Beispiel: einzelne Socke, Gebiss in Geschenkpapier, Gartenzwerg mit Sonnenbrille, Bowlingkugel, Liebesbrief von 1987, Plüsch-Weihnachtsgans, Kassette „Mixtape für Heike“, Gummihuhn, Hut aus Lebkuchen.
- Viele Kuriositäten kann man als Deko in die Halle stellen. Knopf „Alle öffnen“ für viele auf einmal (schnelle Enthüllung).
- Doppelte Kuriositäten kommen auf den Flohmarkt: Geld, je seltener, desto mehr.

### Hallenkatze Krümel

- Schläft auf warmen Maschinen (am liebsten auf dem Scanner), fährt manchmal ein Stück auf dem Band mit und schnurrt beim Anklicken (+0,3 °C Fieber, höchstens einmal pro Minute).
- Kann Hüte aus dem Fundbüro tragen. Sie nimmt keinen Platz weg und stört nie den Betrieb.

### Deko

Lichterketten, Weihnachtsbaum, Adventskranz am Leitstand, Kaffeeautomat, Wandkalender, Kuriositäten aus dem Fundbüro. Rein optisch.

## Wirtschaft und Balance

- Geld gibt es, sobald ein Paket im Rollwagen oder Lkw liegt (kleines „+2 €“ über dem Tor).
- **Lkw-Bonus** bei der Abfahrt: +15 % des Ladungswerts × Füllgrad. Ein voller Lkw bringt also +15 %, ein halb voller +7,5 % (Lieferwagen an Tag 1–4 fahren immer voll). Darum lohnt es sich, ein Ziel nicht auf zu viele Tore zu verteilen.
- **Preise:** Jedes weitere Exemplar derselben Maschine kostet ×1,07, damit große Anlagen bezahlbar bleiben. Bänder und die Rundlauf-Schleife haben einen festen Preis pro Feld; Tore, Aushilfen und Hallenerweiterungen haben eigene Preisregeln.
- **Hallenerweiterungen:** 400 € · 4.000 € · 40.000 € · 120.000 €. Hallengröße: Start 14×9 Felder → 20×12 → 28×16 → 36×20 → 44×24. Die Wände rutschen beim Erweitern mit Rumpeln und Staub nach außen. Die Halle wächst nach rechts und unten; Tore an diesen Wänden wandern mit, und ihre Bänder verlängern sich automatisch.
- **Zielwerte** (mit dem Sim-Spieler prüfen):

| Zeitpunkt | Durchsatz | Einnahmen | Ungefähre Dauer eines Tages |
|---|---|---|---|
| Tag 1 (von Hand) | 0,3 Pakete/s | ~0,6 €/s | gut 1 min |
| Tag 6 | 0,8/s | ~2 €/s | 2–3 min |
| Tag 12 | 2,9/s | ~12 €/s | 5–6 min |
| Tag 18 | 7,5/s | ~45 €/s | 15–17 min |
| Tag 24 | 20/s (= 72.000 pro Stunde) | ~150 €/s | 50 min |

Aufkommen mit allen Kunden: Tag 6 0,8/s · Tag 12 2,9/s · Tag 18 8,4/s · Tag 19 13,4/s · Tag 24 27/s (beim letzten Ansturm doppelt). Bis etwa Tag 18 begrenzt also das Aufkommen den Durchsatz (die Halle könnte mehr), danach die Halle selbst – darum werden die letzten Tage lang, und dort lohnt sich jedes Upgrade sichtbar.

Damit dauert Saison 1 insgesamt etwa 5–7 Stunden. Die späten Tage sind die langen, dort läuft die Halle meist von selbst und man baut um.

- **Meilensteine zum Prüfen:** Tag 1 geschafft nach gut 1 min · erstes Paket ohne dich nach etwa 6 min · Scanner nach etwa 30 min · Leitstand nach etwa 1 h · Kippschalen-Rundlauf nach etwa 3 h · Bescherung nach 5–7 h.

## Saisons und Prestige

### Bescherung (Saisonende)

Nach Tag 24: gemütliche Abendszene. Das ganze Dorf leuchtet, der Stern kommt auf den Baum, dann läuft der Saisonrückblick: Pakete gesamt, beste Stunde, Fieberzeit, Irrläufer, Aushilfe der Saison, Sterne-Kalender und der verdiente Ruf.

Danach zwei Wege:

- **„Neue Saison starten“** (Prestige, siehe unten)
- **„Zwischen den Jahren“** – in der alten Halle weiterspielen, ohne Kalender, das Soll steigt weiter. Von dort kann man jederzeit die neue Saison starten.

### Ruf

Ruf = Sterne der Saison (max. 72) + 2 pro neu gefüllter Albumseite + 10 für die erste Bescherung.

| Ruf-Baum | Wirkung | Kosten |
|---|---|---|
| Startkapital I–III | +200 / +2.000 / +20.000 € zum Saisonstart | 2 / 4 / 8 |
| Flinke Finger I–III | Hand-Sortieren und Werfen +20 % pro Stufe | 1 / 2 / 4 |
| Eingespieltes Team | Aushilfen +25 % | 3 |
| Gute Lage I–V | alle Paketwerte +10 % pro Stufe | 3 / 6 / 9 / 12 / 15 |
| Bauplan-Archiv | Baupläne bleiben über Saisons erhalten | 5 |
| Frühstarter | Inhalte der Türchen 1–5 gleich am Anfang | 6 |
| Langer Atem I–III | Offline-Zeit +4 h pro Stufe | 2 / 4 / 6 |
| Fieberfest | Fieber sinkt halb so schnell | 8 |
| Glückspilz | Sonderpakete +25 % | 5 |
| Großraum-Lkw | Lkw +25 % Plätze | 4 |
| Stammkunden | Kunden 25 % günstiger | 4 |
| Netzwerk | Zubringer liefern +50 % | 10 |

Alles zusammen kostet 123 Ruf, also reichen gut zwei Saisons dafür.

### Was bleibt, was neu beginnt

- **Bleibt:** Ruf und Ruf-Baum, Briefmarkenalbum, Fundbüro und Deko, Krümel, Wunschzettel, Erfolge, Statistik, Einstellungen. Baupläne nur mit „Bauplan-Archiv“.
- **Beginnt neu:** Geld, Halle und Maschinen, Kalender, Kunden, Aushilfen, Werkstatt.
- Die alte Halle verschwindet nicht: Sie wird zum Zubringer (siehe „Netzkarte und Zoom“).

### Standorte

Jede Saison spielt in einem neuen, größeren Standort. Die Zahlen wachsen pro Saison etwa um das Zehnfache.

| Saison | Standort | Neu | Große Maschinen |
|---|---|---|---|
| 1 | Kleinpackhausen – Paketannahme im Dorf | alles oben | Kippschalen-Rundlauf |
| 2 | Packstadt – Paketzentrum | Postleitzahlen mit Grob- und Feinsortierung, mehr Handschrift, Kühlpakete | Quergurt-Sorter, Klappen-Sorter, erstes kleines Roboterfeld |
| 3 | Drehkreuz Mitte | Güterzüge mit Fahrplan, zwei Etagen mit Spiralrutschen | großes Roboterfeld mit Abwurflöchern in die Etage darunter |
| 4 | Luftkreuz – Flughafen | Luftfracht-Container mit schrägen Wänden (Packrätsel), Nachtflüge, Zoll-Röntgen | Taschen-Sorter, Container-Packroboter |
| geheim | Nordpol | nach 12 Wunschzetteln: alle Geschenke der Welt in einer Nacht | Rentier-Drohnen, Schlitten-Verladung |

- **Postleitzahlen (Saison 2):** Etiketten zeigen eine fünfstellige Postleitzahl. Die erste Stufe sortiert nach der ersten Ziffer (10 Leitzonen) auf Zwischenbänder, die zweite nach Leitregion (die ersten zwei Ziffern). Im Sortierplan teilt man den Toren Zahlenbereiche zu (zum Beispiel 30000–34999) und verteilt die Menge gleichmäßig. Balken zeigen, wie viel in welche Zone will.
- **Roboterfeld (ab Saison 2):** Viele kleine Roboter holen je ein Paket an einer Einschleusung ab und kippen es in das Loch seines Ziels. Der Spieler setzt Löcher, Ladestationen und Einbahnspuren. Die Kunst ist, Staus und Verklemmungen zu vermeiden.
- **Quergurt-Sorter (ab Saison 2):** Rundlauf aus Wagen mit kleinem Querband, schneller und genauer als Kippschalen.

### Netzkarte und Zoom

- Alte Standorte laufen weiter: Als **Zubringer** liefern sie Pakete an den neuen Standort (schon gescannt, also ohne Scanner sortierbar) und bringen nebenbei Geld. Gerechnet wird nur mit ihrer gemessenen Leistung, nicht mit einzelnen Paketen.
- Beim Saisonstart fährt die Kamera vom alten Standort heraus, bis die neue, viel größere Halle zu sehen ist. Der alte Standort ist jetzt nur noch ein kleines Gebäude auf der Karte, von dem Lkw herüberfahren (der Zoom-Gedanke aus der Ideensammlung).
- Zoomstufen: nah (Etiketten lesbar) → Halle → Ort → Region → Welt (ab Saison 4).

## Bedienung (PC)

| Eingabe | Wirkung |
|---|---|
| Linksklick | auswählen, bauen, Paket greifen |
| Linke Maustaste ziehen | Band zeichnen (Kurven automatisch), Paket ziehen oder werfen, mit Strg: Auswahlrahmen |
| Rechtsklick | abbrechen. Gedrückt halten und ziehen: abreißen |
| Entf | Auswahl abreißen |
| R | drehen |
| Q | Pipette: Teil unter der Maus zum Bauen nehmen |
| 1–9 | Plätze der Bauleiste |
| Y / X / C | Fähigkeiten (auf englischer Tastatur Z / X / C) |
| WASD, Pfeiltasten, mittlere Maustaste ziehen | Kamera schieben. Im Gabelstapler steuert WASD den Stapler, Leertaste hebt und senkt, Rechtsklick oder Esc steigt aus |
| Mausrad | Zoom |
| Tab | Leitstand-Ansicht (Auslastung, Engpass, Fluss) |
| Strg+Z / Strg+Y | rückgängig / wiederholen |
| Strg+C / Strg+V | Bereich als Bauplan kopieren / einfügen |
| P / Esc | Pause (Bauen erlaubt). Esc schließt vorher offene Fenster und bricht das Bauen ab |
| M | Mini-Modus (Phase 5) |

## Bildschirm und HUD

```
┌────────────────────────────────────────────────────────────────────────────┐
│ [Türchen 7]  Werkstatt · Kunden · Statistik · Einstellungen                │
│              Tag 7   ████████░░░░  112 / 160 Pakete        12.480 €        │
│                                              Thermometer 39,8 °C · heiß ×2 │
│ ┌────────────────────┐                        ┌──────────────────────────┐ │
│ │ Lkw-Schlange       │                        │ ABFAHRT                  │ │
│ │ 3 Lkw · 41 Pakete  │   Halle (Spielfeld)    │ ● Marktplatz  87 %  1:12 │ │
│ └────────────────────┘                        │ ▲ Mühlenweg   40 %  0:42 │ │
│                                               └──────────────────────────┘ │
│ Meldungen (unten links)                                                    │
├────────────────────────────────────────────────────────────────────────────┤
│ Bänder │ Sortieren │ Erkennung │ Tore │ Personal │ Deko    Kaffeerunde [Y] │
└────────────────────────────────────────────────────────────────────────────┘
```

- Oben in der Mitte steht immer genau eine Hauptaufgabe: das Tagessoll.
- Am Anfang ist der Bildschirm fast leer: Tag 1 zeigt nur Tagessoll und Geld. Die Bauleiste erscheint mit dem ersten Bauteil, das Thermometer ab Tag 4, die Abfahrtstafel ab Tag 5. Die Knöpfe oben links (Werkstatt, Kunden, Album, Fundbüro, Statistik, Einstellungen) erscheinen erst, wenn sie freigeschaltet sind, der Briefmarken-Zähler ab Tag 15.
- **Abfahrtstafel** als Fallblatt-Anzeige, die beim Umspringen klackert: eine Zeile pro Ausgangstor mit Ortsteil, Füllstand und Abfahrt in.
- **Infofenster** beim Klick auf ein Teil: Name, Stufe, Status (läuft / wartet / Stau), Pakete pro Minute, Auslastung, Regeln, Knöpfe Aufrüsten, Drehen, Abreißen.
- **Leitstand-Ansicht (Tab):** Bänder eingefärbt nach Auslastung (grün → rot). Der größte Engpass pulsiert rot mit Schild („Engpass: Pusher an Tor 3 – 98 %“). Flusslinien in den Zielfarben zeigen, welche Pakete wo entlangfahren.
- **Paket-Tooltip** (Maus drüber): Ziel, Größe, Eigenschaften, Lage des Etiketts, Wert. Das Ziel steht erst da, wenn das Etikett von oben sichtbar ist oder ein Scanner es gelesen hat („Ziel: ? – Etikett unten“).
- **Knöpfe und Fenster:** Hover hellt auf, Klick drückt ein (mit Ton), Fenster gleiten in 200 ms auf und zu.
- **Lämpchen** an jeder Maschine: grün läuft, gelb wartet auf Pakete, rot Stau oder Ausgang voll.
- **„Während du weg warst“:** Pakete, Geld, wartende Türchen („3 Türchen warten!“), dann alle nacheinander öffnen.

## Look

| Wofür | Farbe |
|---|---|
| Hallenboden | `#5B6470`, Fugen `#4B535E` |
| Sicherheitsstreifen an Toren | `#F2C230` und `#22252B` |
| Karton | `#C8975A`, Schatten `#A8743F`, Klebeband `#E0BF86` |
| Umriss | `#1F2430` |
| Schnee | `#EEF3F8`, Schatten `#C9D6E3` |
| Nachthimmel | `#1B2340` |
| Fensterlicht | `#FFCF7A` |
| Ziele | Rot `#E5484D` ● · Blau `#3E7BFA` ▲ · Grün `#30A46C` ■ · Gelb `#F5C518` ★ · Lila `#8E4EC6` ♥ · Orange `#F76B15` ◆ · Türkis `#12A594` ✚ · Pink `#E93D82` ☾ |
| Seltenheit | grau `#9BA1A6` · grün `#46A758` · blau `#3E7BFA` · lila `#8E4EC6` · gold `#FFB224` · Regenbogen als Verlauf |
| Fieber | Thermometer `#E5484D`, Glühen `#FF8A3D` |

- Grundraster 16×16 Pixel pro Feld, zwei- oder dreifach vergrößert und scharf (keine Weichzeichnung).
- Dunkler 1-Pixel-Umriss, Licht von links oben, weiche Schatten als halbdurchsichtige Ellipsen.
- Pakete wackeln auf Rollen leicht (±1 Pixel), stauchen sich beim Landen um 15 % und fliegen beim Werfen im Bogen (größer = höher).
- Maschinen haben bewegte Teile: Rollen drehen sich, Pusher fahren aus, Schalen kippen, das Scannerlicht wandert.
- Stufen erkennt man an Farbe und Größe: Holz → grau → blau → gold.
- Draußen: verschneites Dorf, Straße mit Lkw, Schneefall, langsamer Tag-Nacht-Wechsel (nur Optik).

## Klang und Musik

| Ereignis | Klang |
|---|---|
| Paket landet im Rollwagen | Karton-„Plopp“, je größer, desto tiefer |
| Richtig zugestellt | „Pling“, bei Serien die Tonleiter hinauf |
| Irrläufer | dumpfes „Bonk“ und Stempel |
| Bruch | Klirren |
| Band | leises Rattern, pro Stufe heller, Lautstärke nach Anzahl sichtbarer Bänder |
| Abweiser | hölzernes „Tock“ |
| Pusher | Druckluft „Pssht“ |
| Scanner | kurzer Piep (1,2 kHz, 60 ms) |
| Kippschale | leises „Klack“ |
| Lkw | Rückfahr-Piepen, Hupe bei Abfahrt, Motorbrummen |
| Türchen | Holzknarzen, Glöckchen, kurzer Chor |
| Abfahrtstafel | Fallblatt-Klappern |
| Krümel | Schnurren, Miau |
| FIEBER | Schellen-Wirbel und Stempel |

- **Musik:** gemütlicher Winter-Jazz aus Code: E-Piano-Akkorde, Besen-Schlagzeug, Kontrabass, 96 Schläge pro Minute. Schichten je nach Fieber: normal → warm (Bass-Lauf) → heiß (Glockenspiel) → FIEBER (Schellen). Schneesturm: Wind. Heiligabend: Chor. Bei Türchen und Enthüllungen wird die Musik leiser.
- **Regeln:** Tonhöhe pro Klang um ±5–10 % verändern. Pro Klangart höchstens 6 gleichzeitig, Gesamtlautstärke wächst nur langsam mit der Anzahl. Maschinenklänge rasten auf das Sechzehntel-Raster des Takts ein (156 ms), wenn der nächste Rasterpunkt höchstens 60 ms entfernt ist – sonst klingen sie sofort, aber leiser. So groovt die Halle, ohne dass Bild und Ton auseinanderlaufen. Klänge, die der Spieler auslöst, kommen immer sofort.

## Technik

- **Aufbau** in einer Datei mit klaren Abschnitten: `BAL` (alle Zahlen zentral), `STATE` (speicherbar), `SIM` (feste 30 Schritte pro Sekunde), `RENDER` (60 fps, zwischen zwei Schritten weich interpoliert), `INPUT`, `UI` (HTML-Leisten), `AUDIO`, `SAVE`.
- **Raster** mit den gebauten Teilen. Nach jedem Umbau werden Bänder zu **Strecken** zusammengefasst und das Bandnetz neu berechnet.
- **Pakete auf einer Strecke:** geordnete Liste mit Position entlang der Strecke. Bewegt wird von vorne nach hinten, jedes Paket hält Abstand zum Vordermann oder bleibt stehen. Später zur Beschleunigung nur noch die Abstände speichern, dann rückt ein ganzer Block mit einer einzigen Rechnung vor (für 10.000+ Pakete).
- **Weichen** entscheiden, sobald ein Paket im letzten Schritt die Feldmitte überquert hat (nicht „genau in der Mitte“, sonst rutschen schnelle Pakete durch). Die Schaltzeit begrenzt den Durchsatz.
- **Rundlauf:** Ring aus Schalen mit festem Abstand, der Ring dreht sich weiter. Eingeschleust wird nur in leere Schalen, abgeworfen, wenn die Schale an der Rutsche ihres Ziels ist, sonst Ehrenrunde.
- **Leitstand:** Wegsuche über das Bandnetz von jeder Weiche zu jedem Tor, daraus die Regeln.
- **Roboterfeld (ab Saison 2):** pro Ziel ein Entfernungsfeld (Breitensuche), Roboter fahren zum nächstnäheren Feld, reservieren es vorher (keine Zusammenstöße), Einbahnspuren gegen Verklemmen, Ladestationen.
- **Engpass-Finder:** Auslastung pro Teil (wie viel der Zeit es arbeitet) plus eine wachsende Schlange davor ergibt den größten Engpass.
- **Messung:** gleitende Fenster (10 s, 1 min, 5 min) für den Durchsatz pro Ziel und pro Teil.
- **Offline:** beim Laden Zeit seit dem letzten Speichern (höchstens 8 h plus Verbesserungen) × Durchsatz der letzten 5 Minuten. Geld mit dem Durchschnittswert pro Paket aus diesen 5 Minuten, aber ohne Fieber-Faktor. Das Tagessoll füllt sich weiter (Tag 24 höchstens bis 90 %), die Türchen warten.
- **Zufall** mit festem Startwert (mulberry32), damit Sim-Spieler und Tests wiederholbar sind.
- **Speichern** als JSON mit Versionsnummer und Umbau-Funktion für alte Stände. Pakete auf den Bändern werden mitgespeichert (höchstens 5.000).
- **Leistung:** Paketbilder einmal vorzeichnen (eigene kleine Canvas pro Größe, Farbe und Etikett-Lage), nur sichtbare Felder zeichnen, beim Rauszoomen Pakete als Punkte und Bänder als Linien. Ziel: 60 fps mit 5.000 Paketen auf einem normalen Laptop.
- **Balance-Test:** Ein Sim-Spieler mit festen Bauplänen rechnet eine Saison im Schnelldurchlauf und schreibt Tageszeiten, Geld und Durchsatz in eine Tabelle.
- **Testen** über einen lokalen http-Server, nicht über `file://`.
- **Mini-Modus (Phase 5):** schwebendes Fenster über anderen Programmen per „Document Picture-in-Picture“ (Chrome und Edge am PC, Firefox ab Version 151; nur über https oder localhost). Darin Abfahrtstafel, Thermometer und ein Streifen der Hauptlinie, Sonderpakete per Klick schnappen. Startet nur per Klick.

## Erfolge

| Erfolg | Bedingung |
|---|---|
| Erste Lieferung | 1 Paket zugestellt |
| Zielwurf | 10 Pakete richtig geworfen |
| Korbleger | 25 Würfe hintereinander ohne Fehlwurf |
| Feierabend | Tag 1 geschafft |
| Nicht mehr allein | erste Aushilfe |
| Von selbst | erstes Paket ohne dich zugestellt |
| Reißverschluss | 100 Pakete über eine Zusammenführung |
| Voll beladen | ein Lkw zu 100 % gefüllt |
| Fehlerfrei | 1.000 Pakete hintereinander ohne Irrläufer |
| Fiebertraum | 5 Minuten am Stück FIEBER |
| 41,5 | das Thermometer ganz oben |
| Ehrenrunde | ein Paket fährt 10 Runden |
| Klavierträger | das Klavier zugestellt |
| Katzenfreund | Krümel gefunden |
| Auf Samtpfoten | Krümel fährt auf dem Band mit |
| Geschnappt! | 100 Sonderpakete im Vorbeifahren geschnappt |
| Sammler | erste volle Albumseite |
| Die Blaue Packhausen | die seltenste Marke gefunden |
| Fundbüro-Chef | alle 40 Kuriositäten |
| Keine Scherben | 500 zerbrechliche Pakete hintereinander ohne Bruch |
| Pünktlich | 100 Expresspakete rechtzeitig |
| Schneeräumer | Schneesturm ohne Stau überstanden |
| Paketberg | 1.000 Pakete im Rückstau (Spaß-Erfolg) |
| Großpaketzentrum | 50.000 Pakete pro Stunde |
| Rekordhalle | 72.000 Pakete pro Stunde – so viel wie das größte Paketzentrum Deutschlands |
| Eine Million | 1.000.000 Pakete insgesamt |
| Rekordtag | 13 Millionen Pakete insgesamt – so viele, wie Deutschlands größter Paketdienst am Rekordtag im Dezember 2026 befördert hat |
| Aufrüst-Welle | Bau-Drohnen rüsten 100 Felder auf einmal auf |
| Sterneregen | alle 72 Sterne einer Saison |
| Frohe Weihnachten | Saison 1 beendet |
| Post für den Nordpol | 12 Wunschzettel gefunden |

## Statistik

Pakete gesamt, pro Ortsteil und pro Saison · aktueller Durchsatz und beste Stunde · Irrläufer, Brüche, Staus · Zeit in jeder Fieberstufe · Würfe (Treffer, Fehlwürfe, längste Serie) · gefundene Sonderpakete · verdientes Geld · abgefahrene Lkw · Spielzeit aktiv und offline · Aushilfe der Saison.

## Einstellungen und Barrierefreiheit

- Lautstärke getrennt: Musik, Effekte, Umgebung (Bänder und Maschinen).
- Kamerawackeln an/aus, „Bewegung reduzieren“ (weniger Partikel, kein Paketwackeln).
- Farbenblind-Modus: große Zeichen auf allen Etiketten und Toren, dazu Muster.
- Textgröße in 3 Stufen.
- Zahlen kurz (1,2 Mio.) oder lang (1.234.567).
- Hinweise zurücksetzen.
- Spielstand exportieren und importieren. Fortschritt löschen nur mit Bestätigung, weil endgültig.

## Bewusst nicht drin

- Echte Paketdienste, ihre Namen, Logos und Firmenfarben
- Echtgeld, Werbung, Wartesperren
- Game Over
- Stromnetz (lenkt vom Sortieren ab)
- Mehrspieler (vorerst)
- Den Look bekannter Fabrikspiele nachmachen: Paketfieber hat seinen eigenen Winterdorf-Look

## Phasen

1. [ ] **Spielbarer Kern (Tag 1–9 komplett):** Canvas mit festen Schritten, Kamera (Zoom, Schieben), Halle mit Raster, Lieferwagen und Lkw in Ladungen, Eingangstor, Pakete S/M/L/XL mit Lage des Etiketts, Ziehen und Werfen, Bollerwagen und Rollwagen, Abfahrten mit Lkw-Bonus, Geld, Tagessoll, Türchen 1–9 mit Sternen, Aushilfen, Holzrollen- und Gummiband (ziehen mit Kurven), Abweiser, Pusher, Verteiler, Zusammenführung, Scanner-Tor, Klärtisch, Fieberthermometer, Kunden Holzwurm und Kantig, einfache Dorfansicht, Abfahrtstafel, Kaffeerunde (Y), Nikolaus, Gabelstapler mit dem Klavier als erstem Sperrgut-Boss, Glitzer- und Prachtpakete, Werkstatt bis Tag 9, Hallenerweiterung 1, Infofenster, Lämpchen, Rückgängig, Abreißen mit 100 %, Grundklänge, Speichern und Laden, Hinweise für die ersten Minuten.
2. [ ] **Saison 1 komplett (Tag 10–24):** Eigenschaften (zerbrechlich, Tüte, Express, verschmiert), Klemmer, Eigenschafts-Filter, Leitstand mit Sortierplan, Rollen-Ausschleuser, Sanft-Aufsatz, Schiebeschuh-Sorter, Kippschalen-Rundlauf mit Überlauf und geschlossenem Deck, Scantunnel, Waage, Kippwender, Vereinzeler, Nachcodierplatz mit Minispiel, Teleskopband, Containerwechsler, Puffer, Brücke, Baupläne, Bau-Drohnen, restliche Kunden, Hallenerweiterungen 2–4, alle Sperrgut-Bosse, Fähigkeiten X und C, restliche Werkstatt, Zufallsereignisse, Krümel, Schneesturm, alle Sonderpakete, Fundbüro mit Röntgen, Briefmarkenalbum, Dorfansicht mit Festlichkeit, Offline-Fortschritt, Heiligabend und Bescherung.
3. [ ] **Gefühl und Feinschliff:** Musik mit Fieber-Schichten, Takt-Raster für Maschinen, alle Klänge, Partikel, Tag und Nacht, Leitstand-Ansicht mit Engpass und Fluss, Statistik, Erfolge, Einstellungen, Balance mit dem Sim-Spieler (Zielwerte-Tabelle), Leistungstest mit 5.000 Paketen.
4. [ ] **Saisons und Netz:** Ruf und Ruf-Baum, Saison 2 Packstadt (Postleitzahlen in zwei Stufen, Quergurt-Sorter, Klappen-Sorter, kleines Roboterfeld), Zubringer, Netzkarte, Zoom-Übergang zwischen den Standorten, Baupläne über Saisons hinweg.
5. [ ] **Großes Finale und Extras:** Saison 3 (Züge, Etagen, großes Roboterfeld), Saison 4 (Luftfracht-Packrätsel), geheime Saison Nordpol, „Zwischen den Jahren“ mit Retouren-Welle (Pakete fließen rückwärts zu den Kunden), Mini-Modus, Zeitraffer der Halle vom ersten Tag bis heute.

## Echte Vorbilder (für Zahlen und Ladebildschirm-Tipps)

Im Spiel ohne Firmennamen, zum Beispiel als Tipp beim Laden: „Wusstest du? Das größte Paketzentrum Deutschlands schafft 72.000 Pakete pro Stunde.“

| Was | Wert | Quelle |
|---|---|---|
| Größtes Paketzentrum Deutschlands (Aschheim bei München) | bis 72.000 Pakete pro Stunde | [Verkehrsrundschau](https://www.verkehrsrundschau.de/nachrichten/lager-umschlag/dhl-nimmt-groessten-paket-standort-deutschlands-in-betrieb-3349812) |
| Typisches Großpaketzentrum (z. B. Köln, Bochum) | rund 50.000 Pakete pro Stunde | [transport-online](https://transport-online.de/news/dhl-erweiterungsbau-koeln-fuer-rund-50-000-pakete-pro-stunde-192942) |
| Normaler Tag beim größten deutschen Paketdienst | 7,5 Mio. Pakete | [Verkehrsrundschau](https://www.verkehrsrundschau.de/nachrichten/transport-logistik/dhl-hat-so-viele-pakete-wie-noch-nie-befoerdert-3944454) |
| Rekordtag Anfang Dezember 2026 | rund 13 Mio. Pakete an einem Tag | wie oben |
| Welche Sorter wofür | bis 5.000 Stück pro Stunde vor allem Pusher und Umsetzer, darüber Kippschalen-, Quergurt- und Schiebeschuh-Sorter | [Logistics Journal](https://logistics-journal.de/archive/archiv/2012/3359/sadowsky) |
| Tüten und Pop-up-Rollen | Pop-up-Sorter brauchen feste, flache Böden, Tüten besser auf Schiebeschuh-Sortern | [MMH: Sortation equipment](https://www.mmh.com/article/equipment_101_sortation_equipment/) |
| Ehrenrunden | Ring-Sorter lassen Pakete mit vollem oder unbekanntem Ziel weiterkreisen; zu viele Rundläufer verstopfen die Anlage, Abhilfe ist eine eigene Rutsche | [Wikipedia: Cross belt sorter](https://en.wikipedia.org/wiki/Cross_belt_sorter), [Beumer: Reducing excessive recirculation](https://beumergroup.com/utilising-sortation-system-capacity) |
| Roboter-Sortierung | Raster mit Abwurflöchern in Container darunter, Einbahn-Felder, Staus und Laden sind die Hauptprobleme | [arXiv 2303.04070](https://arxiv.org/pdf/2303.04070) |

**Ladetipps („Wusstest du?“):**

- Das größte Paketzentrum Deutschlands schafft bis zu 72.000 Pakete pro Stunde.
- Große Paketzentren sortieren rund 50.000 Pakete pro Stunde.
- An einem Rekordtag im Dezember 2026 hat ein einziger Paketdienst rund 13 Millionen Pakete befördert – fast doppelt so viele wie an einem normalen Tag.
- Echte Ring-Sorter schicken Pakete, deren Ziel gerade voll ist, auf eine Ehrenrunde.
- Tüten mögen keine Rollen-Ausschleuser: Die brauchen einen festen, flachen Boden.
- Zu viele Ehrenrunden können eine Anlage verstopfen. Manche Anlagen bekommen deshalb eine eigene Rutsche nur für Rundläufer.
- In manchen Hallen kippen kleine Roboter die Pakete einfach in Löcher im Boden – darunter warten die Container.
- Die erste Ziffer der Postleitzahl ist die Leitzone. Davon gibt es zehn, von 0 bis 9.

## Offene Fragen

- Touch-Bedienung später nachrüsten?
- Echte Dezember-Türchen: ein kleiner Bonus nur, wenn man zwischen 1. und 24. Dezember spielt?
- Spätere Saisons auch mit anderen Anlässen (Ostern, Schnäppchenwoche)?
- Mini-Modus: Reicht das schwebende Browser-Fenster, oder später ein eigenes Programm am Bildschirmrand?

## Stand

- 14.12.2026: Bauplan erstellt und geprüft (Tagessoll, Aufkommen, Preise und Einnahmen nachgerechnet), noch kein Code.
