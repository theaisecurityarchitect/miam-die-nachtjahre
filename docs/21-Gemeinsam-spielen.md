# Gemeinsam spielen

Zwei bis vier Helden in derselben Halle, über das Internet mit einem Code oder im Heimnetz ohne Code. Ab 0.4.

## Entscheidungen

| Frage | Entscheidung | Warum |
|---|---|---|
| Wer rechnet? | Wer die Halle öffnet, rechnet Feinde, Tore, Lichter und den Fortgang. Jeder rechnet seinen eigenen Helden | Eigene Bewegung ohne Verzögerung. Das Spiel ist freundschaftlich, ein Schutz gegen Schummeln ist nicht das Ziel |
| Netzpaket | Netcode for GameObjects mit eigenen Nachrichten (`Netz.cs`, `Funk.cs`), keine vernetzten Vorlagen | Alles im Spiel entsteht aus Code. Gesendet wird die Ursache, das Bild entsteht bei jedem selbst |
| Internet | Unity Sessions mit Relay, Beitritt mit sechsstelligem Code | Niemand muss am Router etwas einstellen, niemand sieht die Adresse der anderen |
| Heimnetz | Direkt über Anschluss 7787, Suche über 47787 (UDP) | Geht ohne Internet und ohne Anmeldung |
| Anmeldung | Zufällige Kennung, nur wenn jemand über das Internet spielt | Kein Konto, kein Name, sonst kein Kontakt zu einem Server |
| Fassungen | Nur gleiche Fassungen spielen zusammen | Hallen entstehen aus Zahlen, die sich je Fassung ändern |
| Geschichte | Entscheidungen, Nacht und Aufträge gehören dem, der geöffnet hat. Ausnahme: Beim Zählmeister sieht jeder die Seite seines eigenen Hauses und entscheidet nur über sie. Gäste behalten Erfahrung, Beute und Können und kehren an ihre eigene Stelle zurück | Sonst überspringt ein Gast seine eigene Geschichte |
| Gefallen | Bleibt jemand 2,6 s daneben stehen, steht der Held wieder auf. Liegen alle, beginnt der Kampf neu | Beim Endgegner kann niemand allein weglaufen |
| Schwere | Leben der Feinde × (1 + 0,65 je weiterem Helden) | Kämpfe dauern zu viert etwas kürzer als allein |

## Kosten

Relay ist bis im Mittel 50 gleichzeitige Spielerinnen und Spieler im Monat kostenlos. Danach verlangt Unity Geld, und nur mit hinterlegtem Zahlungsmittel. Die Heimnetz-Runde kostet nie etwas.

## Prüfen

Mit einem zweiten Editor („Player 2“, Szenario `Assets/Settings/PlayMode/Zwei.asset`):

| Befehl | Wirkung |
|---|---|
| `Werkzeuge/netz.sh an` | Beide starten |
| `Werkzeuge/netz.sh w Netzprobe.Wirt '["schildwacht",8,20,true]'` | Klasse, Halle, Stufe, Internet ja oder nein |
| `Werkzeuge/netz.sh g Netzprobe.Gast '["grenzlaeufer",20,"CODE"]'` | Beitreten. Im Heimnetz `127.0.0.1` statt Code |
| `Werkzeuge/netz.sh stand` | Was beide sehen: Orte, Leben, Feinde |
| `Werkzeuge/netz.sh frisch` | Nach jedem Übersetzen oder Anhalten nötig, der Klon verliert dabei seine Modelle |
| `Werkzeuge/netz.sh weg` | Klone beenden, Play startet wieder allein |

**Im fertigen Spiel:** `-messlauf wirt` öffnet eine Halle über das Internet, `-messlauf gast CODE` tritt bei, `-messlauf hallen` schreibt den Fingerabdruck aller Hallen. Beides läuft vor jeder Veröffentlichung auf Windows und Linux bei GitHub. Ändert sich der Bau der Hallen, gehört der neue Fingerabdruck vom Mac nach `Werkzeuge/hallen-fingerabdruck.txt`.

**Geprüft am 27.12.2026:** alle 13 Hallen mit Endgegner, alle 90 Fähigkeiten, drei Helden zugleich, Beitritt mitten im Endkampf, Code über das Internet, 300 ms Umlaufzeit mit 3 % Verlust. Verkehr etwa 10 KB/s je Gast. Zu viert ist noch nicht geprüft.

## Regeln für neuen Code

- Was die Halle allen zeigt, in `using var _ = Funk.In(Funk.Kreis.Welt);` setzen. Ohne Kreis bleibt es auf dem eigenen Bildschirm.
- Nach `Kaempe.AlleTot` fragen, nicht nach `spieler.tot`, wenn die Halle weiterlaufen soll.
- Treffer von Feinden mit `Jeder(…)` prüfen, das nächste Ziel ist `Sp`.
- Leben immer mit `Puffer.G` senden. `F` reicht nur bis etwa 65 000.
- Was länger steht und keine Figur ist, bekommt ein `Leib`.
