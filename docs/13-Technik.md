# 13. Technik

| Skript | Aufgabe |
|---|---|
| `Spiel` | Ablauf, Kamera, Zeit, Bevölkerung der Hallen, Ereignisse |
| `Spieler` | Steuerung, Fähigkeiten, Waage, Erbe |
| `Gegner`, `Endgegner` | Verhalten, Endkämpfe |
| `Tier`, `Spinne`, `Reisser`, `Troll`, `Echse`, `Drache` | Wesen ohne gebackene Bewegung: Einzelteile aus Blender, Beine und Arme gerechnet (`Glied`, `Paar`, `Gelenk`). `Kette` spannt Glieder zwischen Halsfessel und Anker |
| `Wesen` | Leben, Treffer, Zustände |
| `Hallen` | Würfelt und baut eine Halle, Karte, Lichter |
| `Gitter` | Begehbares Raster, Kollision, Sicht, Wegsuche, Strömungsfeld |
| `Geschoss`, `Zone` | Fliegendes und Flächen |
| `Dinge` | Schrein, Siegeltür, Truhe, Urne, Fund, Abgang |
| `Wirkung`, `Ton` | Sichtbares und Hörbares, alles aus Vorräten |
| `Figur` | Bewegungen nach Namen, Hausfarbe, Bogenhaltung |
| `Klassenquest`, `KlassenquestAufgaben` | Klassenreihen: Daten, Fälligkeit, Gespräch, zehn Aufgabenarten, Rangtitel (docs/19) |
| `Nachtwerk`, `NachtNandemar`, `NachtSpiegel` | Akt IX: was ein Gebiet Eigenes kann, samt Ansagen übers Netz, Stand für Spätkommende und Zonen ohne Licht. Neues Gebiet: ableiten, in `Nachtwerk.Beginne` und `Ort` eintragen |
| `Zwischenspiel` | Szene ohne eigene Hallennummer: `Held.SucheSzene` legt beim Betreten ein Gebiet vor die Halle, gespeichert wird weiter der Ort der Halle. Dazu die Freischaltung der Schattenweberin (PlayerPrefs `vonunten`, für Editor und Messlauf getrennt) |
| `Spiegelvolk`, `Umriss` | Umrissgestalten nach dem Bild eines Helden, die vier Grundformen aller Fähigkeiten (`Umriss.Form`, neue Fähigkeitsarten hier eintragen) |
| `Nachtherr`, `Loescherin`, `Spiegelkoenigin` | Grundlage der Endgegner in Akt IX: Reihenfolge der Schläge, Pausen, Hilfe, Rettung statt Tod |
| `Held`, `Daten` | Spielstand, Beute, Spieldaten |
| `Oberflaeche`, `OberflaecheTafeln`, `Zeichnung` | UI Toolkit, alle Zeichen als Strichzeichnung |
| `OberflaecheBedienung` | Fokus, Zurück, Bildschirmtastatur, Schriftgröße |
| `Geraet` | Maus oder Controller, Tastenzeichen, Steam Deck erkennen |
| `Grafik` | Grafikstufen, Bildrate, Feinheit nach Last |
| `Buehne` | Kulisse für Titel und Wahl |

## Entscheidungen

- **Keine Physik, kein NavMesh.** Hallen entstehen zur Laufzeit. Ein Raster von einem Meter reicht für Wände, Sicht und Wege, und ein einziges Strömungsfeld führt alle Feinde zum Spieler.
- **Schlafende Feinde** sind abgeschaltet, bis man näher als 24 m ist.
- **Daten aus einer Quelle.** Spiel, Tabellen und Wappen kommen aus `daten.py` und können nicht auseinanderlaufen.
- **Alles baubar.** Szene, Stoffe und Figuren entstehen auf Knopfdruck neu.

- **Gebiete sind Daten.** `GEBIETE` in `daten.py` legt fest, welche Halle zu welchem Akt gehört: Feinde, Endgegner, Texte, Musik, Licht. Bauteile holt `Bestand.Name(vor, teil)`: erst mit Vorsilbe (`S_` für die Küste), sonst das gemeinsame Teil.

## Speichern

`held.json` im Datenordner des Spiels, erst neu geschrieben, dann getauscht, die vorige Fassung bleibt als `held.json.alt`. Gespeichert wird an Schreinen, nach dem Sieg, beim Schließen von Tafeln und beim Beenden. Es gibt einen Platz.
- **Schattenfassung:** `Editor/Schatten.cs` rechnet beim Bauen des Bestands zu jedem Bauteil ein grobes Netz. `Hallen.Zusammenfassen` trennt sichtbare Netze (20 m) und Schattennetze (8 m).
- **Messlauf:** Start mit `-messlauf` misst die schwersten Kämpfe und beendet sich, `-messlauf teile` schaltet Bausteine einzeln ab.
