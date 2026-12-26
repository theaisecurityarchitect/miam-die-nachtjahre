# 11. Grafik

## Leitbild

**Die Küste (Akt I):** schwarzer Fels, dunkler Sand, Sternenhimmel, Treibholzfeuer gegen kaltes Kristalllicht. Es gibt noch keinen Mond. Er geht erst nach dem Sieg am Ende des Akts auf.

**Das Flusstal (Akt II):** Es gibt eine Sonne. Im Jahr 12 steht sie tief und golden, im Jahr 30 liegt ein fahler Morgen über der Furt. Grün, Kies und klares Wasser, damit man den Unterschied zu den Nächten davor und danach spürt.

**Das Torviertel und das Lager (Akt III):** Oben roter Rauch, unten kühler Marmor. Im Lager ist die Nacht klar und kalt, warm sind nur die Feuer. Erst sieht man, was die Elben gebaut haben, dann, wer davorsteht.

**Der Lornoron und Taurosto (Akt IV):** Im Berg gibt es nur Lampenlicht und Gold, und die Lampen werden mit dem Atem des Berges heller und dunkler. Taurosto liegt unter klarem Mond, dunkles Holz und rotes Tuch. Elbisch, aber härter als alles davor. Der Drache ist das Schönste an diesem Ort, und das soll man sehen.

**Die Hallen (Akt VIII):** Warme Glut gegen kaltes Blau. Heller Werkstein, dunkle Mauern, Silberranken. Der Boden bleibt ruhig, damit Figuren und Warnzeichen lesbar sind.

| Bedeutung | Farbe |
|---|---|
| Sicher, Weg, Beute | Glut und Gold |
| Gefahr | Rot, nur für Warnflächen |
| Nachtelben, Netz | Violett |
| Gift | Grün |

## Woher die Modelle kommen

| Was | Quelle |
|---|---|
| Strandbausatz (Teile mit `S_`) | Eigenes Skript `Kunst/blender/strand.py` |
| **Die Alte der Brandung** und alle Krebse | Entworfen mit claude.ai über BrowserOS, geprüft und eingebaut (`sturmkrebs.py`) |
| **Schwanenschiff, Kristalllampe, Boot, Treibgut, Plankentor** | Entworfen mit claude.ai über BrowserOS (`strandgut.py`) |
| Flussbausatz (Teile mit `U_`) | Eigenes Skript `Kunst/blender/ufer.py` |
| **Reißer** und der Knochenbeißer | Entworfen mit claude.ai über BrowserOS, geprüft und eingebaut (`reisser.py`) |
| **Knochenthron, Wachfeuer, Karren, Zaun, Palisade** | Entworfen mit claude.ai über BrowserOS (`ufergut.py`) |
| Torviertel und Lager (Teile mit `H_` und `L_`) | Eigenes Skript `Kunst/blender/feste.py` |
| **Der Torbrecher** mit seiner Ramme | Entworfen mit claude.ai über BrowserOS, geprüft und eingebaut (`troll.py`) |
| **Zerbrochenes Flusstor, Signalfeuer, Barrikade, Schmiedekarren** | Entworfen mit claude.ai über BrowserOS (`torgut.py`) |
| **Neunbanner, Wurfmaschine, Zelt, Pfahltor, Waffenstapel** | Entworfen mit claude.ai über BrowserOS (`lagergut.py`) |
| Lornoron und Taurosto (Teile mit `B_` und `T_`) | Eigenes Skript `Kunst/blender/frevel.py` |
| **Der junge Drache**, Kette, Halsfessel, Anker | Entworfen mit claude.ai über BrowserOS, geprüft und eingebaut (`drache.py`) |
| **Das Echsenvolk** und der Hüter | Entworfen mit claude.ai über BrowserOS, geprüft und eingebaut (`echse.py`) |
| **Goldhort, Grubenfeuer, Stollentor, Lore** | Entworfen mit claude.ai über BrowserOS (`berggut.py`) |
| **Kettenbühne, Kettenwinde, Waldtor, Waldhalle, Käfigwagen, Speerständer** | Entworfen mit claude.ai über BrowserOS (`taurostogut.py`) |
| Schuppen | Gerechnet von `Werkzeuge/schuppen.py` |
| Orks | Figuren aus dem ersten Spiel, neu bewaffnet. Die Haut der Aschhäute malt `asche.py` |
| Hallenbausatz, 24 Teile | Eigenes Skript `Kunst/blender/hallen.py` |
| **Webmutter** und alle Spinnen | Entworfen mit claude.ai über BrowserOS, geprüft und eingebaut (`webmutter.py`) |
| **Siegelring, Glutschrein, gewundene Säule** | Entworfen mit claude.ai über BrowserOS (`siegeltor.py`) |
| Rüstungen, Kleidung, Waffen | Eigene Schmiede aus dem ersten Spiel (`schmiede.py`, `figuren.py`, `malen.py`) |
| Körper, Haare, Bewegungen | Quaternius |
| Ertrunkene, Klagende | Figuren aus dem ersten Spiel mit eigenem Geistershader |
| Steinflächen, Sand, Klippen, Planken, Segeltuch, Gefäße | Poly Haven, CC0 |

Spinnen und Krebse haben acht einzeln schreitende Beine: Jeder Fuß bleibt stehen, bis der Körper zu weit weg ist. Die Bewegung wird gerechnet, nicht abgespielt. Reißer traben auf vier Beinen mit zwei Gelenken und gehen bei Tempo in den Galopp über. Der Torbrecher geht auf zwei Beinen und führt die Ramme mit beiden Händen, auch das ist gerechnet (`Troll.cs`).

## Technik

- URP Forward+, viele Punktlichter, Schatten nur von Held, Schreinen und Mond.
- Alle Wirkungen (Hiebspuren, Wellen, Siegel, Flammen) sind gerechnete Shader ohne Bilddateien.
- Meer, Sternenhimmel und Geister sind eigene Shader (`Meer`, `Sterne`, `Schemen`).
- `Flur` mischt drei Böden (im Flusstal Gras, Erde und Kies, im Torviertel Pflaster und Brandstellen) nach Weltkoordinaten, darum sieht man keine Kacheln. `Laub` bewegt sich im Wind und löst sich zwischen Kamera und Held auf. `Furt` ist fließendes Wasser mit Schaum an Ufern und Füßen.
- Leuchtende Stoffe brauchen in Unity 6000.7 das Merkmal `RealtimeDirectEmission`. Fehlt es, schaltet der Editor das Leuchten beim Spielstart ab.
- Der Kleiderstoff wird je Haus umgefärbt, Metall und Leder bleiben.
- Ferne Wände sind hoch, nahe niedrig, damit nichts den Blick verdeckt.
- Jede Halle wird in Blöcke von 20 m zusammengefasst.

## Als Nächstes

Sklavenzeichen und Reliefs, Staub im Licht, eigene Modelle je Waffenstufe, sichtbare Rüstung aus der Ausrüstung.
