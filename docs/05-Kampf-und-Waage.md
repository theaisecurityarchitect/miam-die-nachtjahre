# 5. Kampf und Waage

## Die Waage

Ein Zeiger zwischen −100 (Dunkel) und +100 (Licht). Fähigkeiten schieben ihn, in Ruhe wandert er zur Mitte.

| Bereich | Wirkung |
|---|---|
| **Mitte** (±22, mit Sternen mehr) | Kraft kehrt 60 % schneller zurück |
| **Licht über 60** | 30 % mehr Schaden |
| **Dunkel unter −60** | 25 % mehr Volltreffer, Heilung wirkt schlechter |
| **±100** | Die Waage kippt: Druckwelle mit dreifachem Schaden, du verlierst 15 % Leben und stehst kurz still |

Es gibt also drei Spielweisen: in der Mitte bleiben und oft zaubern, am Rand laufen und hart treffen, oder mit Absicht kippen, wenn man umzingelt ist.

## Elemente und Zustände

| Element | Zustand | Wirkung |
|---|---|---|
| Erde | Wanken | Feind steht still |
| Feuer | Brand | Schaden über Zeit |
| Eis | Frost | Halbes Tempo, starke Treffer frieren fest |
| Sturm | Schock | Erleidet 25 % mehr Schaden |
| Licht | Blendung | Jeder zweite Angriff geht fehl |
| Gewebe | Fessel | Kann sich nicht bewegen |
| Dunkelheit | Schwächung | Kurzer Schock |

## Schreine

Ein Glutschrein muss entzündet und einige Sekunden gehalten werden, während die Brut kommt. Danach gilt in seinem Licht (9 m): Feinde sind langsamer und treffen schwächer. Rasten füllt alles auf, speichert und öffnet die Schmiede. Wer fällt, erwacht am nächsten brennenden Schrein und verliert ein Fünftel seiner Glut.

## Fairness

- Schwere Angriffe zeigen eine rote Fläche oder Bahn, bevor sie treffen.
- Das Ausweichen macht unverwundbar, solange die Rolle dauert (0,42 s), und bricht jede Handlung ab.
- Eingaben werden 0,35 s vorgemerkt.
- Feinde bemerken dich gruppenweise und nur mit Sichtlinie.
- Drei Flaschen, eine neue nach je 14 gefallenen Feinden.

## Treffergefühl

Kurzer Stillstand (35 bis 50 ms), Funken in der Farbe des Elements, Rückstoß nach Gewicht, Aufblitzen, Zahl, eigener Klang für Volltreffer, leichtes Rütteln. Alles liegt in `Spieler.Triff` und `Wirkung`.

## Kraft

Bis Fassung 0.2 floss Kraft so schnell nach, dass die blaue Anzeige voll blieb. Seit 0.3 gilt:

- **Nachfluss:** 2,2 je Sekunde, dazu 0,04 je Stufe und die Werte der Ausrüstung. Im Gleichgewicht ein Viertel mehr, außerhalb des Kampfes das Vierfache.
- **Grundangriff:** Trifft er, gibt er einmal 1,5 Kraft zurück. Wer leer ist, schlägt sich wieder frei.
- **Kosten:** Je Klasse ein Faktor `KRAFTMAL` in `Werkzeuge/daten.py`, damit alle Klassen ähnlich haushalten müssen.
- **Ziel:** Im Endkampf im Schnitt 40 bis 70 % Kraft, zwischendurch fast leer. `boss.sh` misst es in den Spalten Kraft, tiefst und zu wenig. Gemessen (18 Klassen, Hallen 2 und 12): Ø 61 %, tiefst 33 %, 29 von 36 Kämpfen gewonnen.
- Manche Gaben zahlen mit Leben statt Kraft (`blutpreis`). Dann bleibt die Anzeige mit Absicht voll.
