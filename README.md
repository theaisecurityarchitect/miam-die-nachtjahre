# Miam – Die Nachtjahre

Ein Action-Rollenspiel in der Welt von Miam, von **Stefanski Production**.

**Kostenlos. Der Programmcode ist Open Source ([MIT](LICENSE)).** Keine Werbung, keine Käufe. Was für Figuren, Musik und Geschichte gilt, steht in [LIZENZEN.md](LIZENZEN.md).

Sieben Schiffe liegen zerschlagen an einer fremden Küste. Es gibt noch keinen Mond, und der Nebel trägt die Gesichter der Toten. Du wählst **ein Haus und eine Klasse** und gehst an Land.

![Der Glutdrache, Bild aus dem Trailer](Bilder/kino-glut.jpg)

## Herunterladen

**[Zur neuesten Fassung](../../releases/latest)**

| System | Datei | So geht es |
|---|---|---|
| **Windows** 10 und 11, 64 Bit | `Nachtjahre-Windows-Setup.exe` | Doppelklick und dem Installer folgen |
| Windows ohne Installation | `Nachtjahre-Windows.zip` | Ganz entpacken, dann `Nachtjahre.exe` starten |
| **Mac** mit Apple-Chip (M1 oder neuer) | `Nachtjahre-Mac.dmg` | Öffnen und das Spiel in „Programme“ ziehen |
| **Steam Deck** und Linux | `Nachtjahre-Linux.tar.gz` | Entpacken und `installieren.sh` ausführen |
| Trailer | `Die-Chroniken-von-Miam-Trailer.mp4` | 1:29 Minuten, vorgerendert, keine Spielgrafik |

### Beim ersten Start warnt das System

Das Spiel hat keine gekaufte Signatur. Deshalb fragen Windows und macOS einmal nach.

- **Windows:** „Weitere Informationen“, dann „Trotzdem ausführen“.
- **Mac:** Einmal öffnen und die Meldung schließen. Dann *Systemeinstellungen → Datenschutz & Sicherheit → Dennoch öffnen*.
- **Steam Deck:** Im Desktop-Modus installieren, dann in Steam *Spiel hinzufügen → Steam-fremdes Spiel* und „Nachtjahre“ wählen. Nur über Steam gestartet erkennt das Spiel den Controller.

### Neue Fassungen

Ab 0.3 holt sich das Spiel neue Fassungen selbst: Auf dem Titelbild erscheint oben rechts ein Knopf. Wer 0.1 oder 0.2 hat, installiert einmal von Hand. Helden bleiben erhalten.

## Gemeinsam spielen

Ab 0.4 spielt ihr **zu zweit bis zu viert**. Mit einem Helden im Menü *Gemeinsam spielen* wählen:

- **Über das Internet:** Eine Person öffnet ihre Halle und schickt den anderen den sechsstelligen Code.
- **Im Heimnetz:** Halle öffnen, die anderen drücken *Im Heimnetz suchen*. Das geht ganz ohne Internet.

Windows, Mac und Steam Deck spielen zusammen, wenn alle dieselbe Fassung haben. Gäste behalten Erfahrung und Beute und kehren danach an ihre eigene Stelle der Geschichte zurück. Fragt Windows oder macOS nach dem Netzwerk, bitte erlauben.

**Datenschutz:** Nur wenn du über das Internet spielst, meldet sich das Spiel bei Unity mit einer zufälligen Kennung an, ohne Namen und ohne Konto. Unity vermittelt dann die Verbindung und sieht dabei wie jeder Server deine IP-Adresse. Die Mitspieler sehen den Namen deines Helden, nicht deine Adresse. Außerdem fragt das Spiel beim Start bei GitHub nach einer neuen Fassung, das lässt sich in den Einstellungen abschalten.

## Steuerung

| Maus und Tastatur | Controller | Wirkung |
|---|---|---|
| Linke Maustaste oder WASD | Linker Stick | Laufen, angreifen |
| Rechte Maustaste, Q, E, R | X, Y, Schultertasten | Fähigkeiten |
| Leertaste | B | Ausweichen |
| 1 | Steuerkreuz hoch | Glutflasche |
| F | A | Benutzen |
| I, K, Tab, Esc | Steuerkreuz, Ansicht, Menü | Rucksack, Sternenkarte, Karte, Menü |

Alle Tasten lassen sich in den Einstellungen ändern.

## Bilder aus dem Spiel

| | |
|---|---|
| ![Webmutter](Bilder/spiel-webmutter.jpg) | ![Feuerklinge](Bilder/spiel-klinge.jpg) |
| ![Die Toten im Nebel](Bilder/spiel-nebel.jpg) | ![Schattenweberin](Bilder/spiel-schatten.jpg) |

## Was in diesem Repository liegt

Skripte, Shader, Spieldaten, Oberfläche, Symbole, Weltbauteile, Wappen, Tabellen und Werkzeuge. **Figuren, Rüstungen, Bewegungen und Töne fehlen**, weil sie nur im fertigen Spiel weitergegeben werden dürfen. Das Projekt lässt sich darum aus diesem Repository allein nicht vollständig bauen. Zum Spielen sind die Dateien oben da.

- [Technik](docs/13-Technik.md), [Grafik](docs/11-Grafik.md), [Kampf und Waage](docs/05-Kampf-und-Waage.md)
- [Tabellen](docs/tabellen): Fähigkeiten, Beute, Gegner, Häuser. **Achtung, sie verraten Inhalte des Spiels.**

Gebaut mit Unity 6000.7.1f1. Rechte und Quellen: [LIZENZEN.md](LIZENZEN.md)

## Stand

Frühe Fassung 0.4. Allein oder gemeinsam bis zu viert, deutsch. Spielbar sind Akt I bis VI (Jahr 0 bis 2160) und Akt VIII (Jahr 3000), mit 18 Klassen. Akt VII, IX und X fehlen noch. Fehler bitte als [Issue](../../issues) melden, unter Windows am besten mit der Datei `%USERPROFILE%\AppData\LocalLow\Miam\Miam – Die Nachtjahre\Player.log`.
