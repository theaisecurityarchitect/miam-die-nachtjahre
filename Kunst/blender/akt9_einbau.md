# Akt IX: Einbau der Figuren

Stand des Vergleichs: Zweig `akt9`, Commit `3246451`. Alle Zeilenangaben meinen die Dateien dort. Die Dateien des Zweigs `figur9` (FBX, Texturen, `Bewegung3.fbx`) liegen fertig an ihrem Platz, die Einträge unten fehlen noch. In Unity ist nichts davon geprüft, `.meta`-Dateien gibt es noch nicht.

Achtung Namen: Dein Zweig hat die Werkstoffe `Spiegelkristall` und `Spiegelkante`. Meine Kristallstoffe heißen deshalb `Koenigin…`. Auf dem Mac unterscheidet das Dateisystem Groß- und Kleinschreibung nicht, sonst hätten sich die Dateien überschrieben.

## 1. Editor/Figurenbau.cs

**Zeile 43/44**, vor `};` am Ende von `Alle`:

```csharp
            // Akt IX
            new() { name = "Nachtelbklinge", form = "Nachtelbklinge", gesicht = "NachtelbF", koerper = "Elf_Female", hand = "nachtsichel", haar = C(.93f, .93f, 1f) },
            new() { name = "Nachtelbschuetze", form = "Nachtelbschuetze", gesicht = "NachtelbM", koerper = "Elf_Male", links = "dornbogen", haar = C(.93f, .93f, 1f) },
            new() { name = "Nachtelbweberin", form = "Nachtelbweberin", gesicht = "NachtelbF", koerper = "Elf_Female", hand = "spindelstab", haar = C(.93f, .93f, 1f) },
            new() { name = "Nachtelbwache", form = "Nachtelbwache", gesicht = "NachtelbM", koerper = "Elf_Male", hand = "glefe", links = "panzerschild", haar = C(.93f, .93f, 1f) },
            new() { name = "Loescherin", form = "Loescherin", gesicht = "NachtelbF", koerper = "Elf_Female", haar = C(.93f, .93f, 1f) },
            new() { name = "Amme", form = "Amme", gesicht = "NachtelbF", koerper = "Elf_Female", haar = C(.93f, .93f, 1f), groesse = 1.45f },
            new() { name = "Morniel", form = "Morniel", gesicht = "NachtelbF", koerper = "Elf_Female", haar = C(.93f, .93f, 1f) },
            new() { name = "Achte", form = "Achte", gesicht = "NachtelbF", koerper = "Elf_Female", haar = C(.93f, .93f, 1f), groesse = .74f },
            new() { name = "Versunkener", form = "Versunkener", gesicht = "Versunkener", koerper = "Elf_Male", hand = "schwert", haar = C(.40f, .44f, .42f) },
```

Die Löscherin steht ohne `groesse`, weil `Loescherin.cs` Zeile 15 schon `1.24f` übergibt. Gibst du der Amme in ihrem Endgegner ebenfalls eine Größe mit, dann nimm sie nur an einer der beiden Stellen.

**Zeile 45**, `Zustaende`, ganz ans Ende (die Reihenfolge geht als Nummer übers Netz, deshalb nichts dazwischenschieben):

```csharp
("Schleichen", "Crouch_Fwd_Loop"), ("Reiten", "Reiten_Loop"), ("StehenOffen", "Idle_Offen_Loop") };
```

**Zeile 54:**

```csharp
var clips = new[] { "Bewegung1", "Bewegung2", "Bewegung3" }
```

**Zeile 83**, in `Halte`, vor dem letzten `: Stoff("Waffen", …)`:

```csharp
: w is "nachtsichel" or "dornbogen" or "spindelstab" or "glefe" or "panzerschild" ? Stoff("Waffen Akt9", "T_Waffen_Akt9_farbe", "T_Waffen_Akt9_normal", "T_Waffen_Akt9_maske", Color.white, 1, "T_Waffen_Akt9_licht", true)
```

**Zeile 84:** Stäbe und Schild:

```csharp
bool stab = b.hand is "speer" or "kristallstab" or "sternstab" or "spinnenstab" or "glutstab" or "spindelstab" or "glefe" || Ruestungsbau.Haltung(b.hand) == "stab";
if (b.links is "schild" or "panzerschild") Halte(b.links, ul, Vector3.Lerp(ul.position, hl.position, .55f) + Vector3.up * .06f, vorn);
```

**Zeile 105:**

```csharp
f.schild = arm || pult || b.links is "schild" or "panzerschild";
f.bogen = b.links is "bogen" or "dornbogen";
```

## 2. Editor/Einlesen.cs

`Bewegung3.fbx` braucht keinen Eintrag: Der Ordner entscheidet, und „Loop“ im Namen schaltet die Schleife ein.

**Zeile 17**, `m.generateMeshLods`, anhängen:

```csharp
|| assetPath.StartsWith(Kit + "Reitspinne") || assetPath.StartsWith(Kit + "Spiegelspinne") || assetPath.StartsWith(Kit + "Spiegelkoenigin") || assetPath.StartsWith(Kit + "Amme")
```

## 3. Editor/HallenBauer.cs

**Nach Zeile 79** (`["Panzer"] …, ["Fleisch"] …,`), im Wörterbuch `st`:

```csharp
                ["KoeniginKristall"] = Glatt("KoeniginKristall", new Color(.010f, .011f, .020f), .25f, .95f, Color.black), ["KoeniginKante"] = Glatt("KoeniginKante", new Color(.115f, .135f, .210f), .40f, .84f, Color.black), ["KoeniginPanzer"] = Glatt("KoeniginPanzer", new Color(.012f, .013f, .022f), .35f, .93f, Color.black), ["KoeniginGlut"] = Glatt("KoeniginGlut", new Color(.10f, .14f, .24f), 0, .8f, new Color(.45f, .62f, 1f) * 3),
                ["Seide"] = Glatt("Seide", new Color(.62f, .61f, .68f), 0, .52f, Color.black), ["SattelTuch"] = Beidseitig(Stein("SattelTuch", "rough_linen", new Color(.17f, .045f, .22f), .16f)),
```

`Panzer`, `Fleisch`, `Glut`, `Leder` und `Silber` gibt es schon. `KoeniginGlut` endet auf „Glut“ und färbt sich deshalb wie bei den anderen Tieren mit der Gegnerfarbe.

**Zeile 89:**

```csharp
static bool Tier(string n) => n.StartsWith("Reisser") || n.StartsWith("Troll") || n.StartsWith("Drache") || n.StartsWith("Echse") || n.StartsWith("Reitspinne") || n.StartsWith("Spiegelspinne") || n.StartsWith("Spiegelkoenigin") || n.StartsWith("AmmeArm") || n.StartsWith("AmmeHand");
```

Bitte nicht kürzer auf „Spiegel“ prüfen, das träfe auch deine Bauteile. Damit stehen die Teile in `b.tiere` (Zeile 84) und fallen aus dem Schattenbau (Zeile 82) heraus.

## 4. Skripte/Figur.cs

**Nach Zeile 68**, in `Stoff(string f, out float weite)` (Grundfarbe des Stoffs, damit das Umfärben trifft):

```csharp
                case "Nachtelbklinge": return new(.050f, .020f, .055f); case "Nachtelbschuetze": return new(.052f, .062f, .105f); case "Nachtelbweberin": return new(.085f, .018f, .150f); case "Nachtelbwache": return new(.028f, .032f, .046f); case "Versunkener": return new(.215f, .016f, .012f);
```

## 5. Skripte/Kleiderkammer.cs

**Zeile 20**, `ersatz`. Eine leere Farbe lässt das Gewand, wie es gemalt ist:

```csharp
["Nachtschuetze"] = ("Nachtelbschuetze", ""), ["Nachtreiter"] = ("Nachtelbschuetze", "#3A2C5C"), ["Dunkelweberin"] = ("Nachtelbweberin", ""),
["VersunkenerSornion"] = ("Versunkener", "#5B4A2E"),
```

- `["Loescherin"]` streichen. `Vorlage` fände die echte Figur zwar zuerst, aber `Kennt("Loescherin")` bliebe wahr.
- `Gegner.Elb` (Gegner.cs Zeile 33) hält jeden Namen aus `ersatz` außerhalb von Nandemar für einen Elben, der aufgibt. `VersunkenerSornion` würde sich also ergeben, `Versunkener` nicht. Für gleiches Verhalten dort `&& !d.figur.StartsWith("Versunken")` ergänzen, sofern sie sterben sollen. Dasselbe gilt für `Dunkelweberin` und `Nachtschuetze`, falls sie außerhalb von `gebiet='nandemar'` auftreten.
- Wache und Klinge brauchen keinen Eintrag, sie sind mit `figur='Nachtelbwache'` und `figur='Nachtelbklinge'` erreichbar.

## 6. Skripte/Gegner.cs: neue Spinnen

**Zeile 29**, Bedingung und Aufruf:

```csharp
if (d.figur is "Spinne" or "Krebs" or "Reisser" or "Troll" or "Echse" or "Drache" or "Reitspinne" or "Spiegelspinne" or "Spiegelkoenigin") { …
… : Spinne.Baue(transform, gr, gf, d.figur == "Krebs", d.figur is "Reitspinne" or "Spiegelspinne" or "Spiegelkoenigin" ? d.figur : null);
```

**Zeile 143 bis 150**, `Spinne.Baue`. Ohne `form` bleibt alles wie bisher:

```csharp
public static Spinne Baue(Transform e, float g, Color glut, bool krebs = false, string form = null)
// Zeile 145, nach „var b = Bestand.I;“, das vz dahinter ersetzen:
Bestand.Teil F(string n) => b.Tierteil(form + n); bool neu = form != null;
s.vz = (krebs ? b.krebsB : neu ? F("LegFemur") : b.beinB).mesh.bounds.center.x >= 0 ? 1 : -1;
// Zeile 146:
s.leib = T("Leib", krebs ? b.krebsLeib : neu ? F("Body") : b.spinneLeib, o.transform);
s.hinter = T("Hinterleib", neu ? F("Abdomen") : b.spinneHinter, s.leib);
// Zeile 150:
q.a = T("Hüfte", krebs ? b.krebsA : neu ? F("LegCoxa") : b.beinA, o.transform); q.b = T("Schenkel", krebs ? b.krebsB : neu ? F("LegFemur") : b.beinB, o.transform); q.c = T("Schiene", krebs ? b.krebsC : neu ? F("LegTibia") : b.beinC, o.transform);
```

Maße, Hüftpunkte und Lage des Hinterleibs sind bei allen drei Formen dieselben wie bei der Spinne.

**Skripte/WirkenTreffer.cs Zeile 60** (`verrat`) prüft `g.d.figur == "Spinne"`. Dort die neuen Namen ergänzen, sonst verliert die Wirkung ihre Ziele: `g.d.figur is "Spinne" or "Reitspinne" or "Spiegelspinne" or "Spiegelkoenigin"`.

## 7. Skripte/Nachtgegner.cs: der Reiter

Der Reiter kniet im Sattel: Schienbeine auf den Kissen, Füße in Schlaufen über den Hüftgelenken. Die Sitzfläche liegt im Raum von „Leib“ bei `(0, .56, -.06)`, das Becken (Knochen `pelvis`) gehört nach `(0, .69, -.06)`. Statt einer festen Höhe wird das Becken dorthin gesetzt, dann stimmt es auch bei Biss, Ducken und anderen Körpermaßen.

**Zeile 11**, `RichteNacht`:

```csharp
void RichteNacht()
{
    if (d.id != "netzreiter" || !spinne) return; Transform leib = null; foreach (var t in spinne.GetComponentsInChildren<Transform>()) if (t.name == "Leib") leib = t; if (!leib) return;
    var o = new GameObject("Reiter"); o.transform.SetParent(transform, false); o.transform.localScale = Vector3.one * (d.groesse * (elite != null ? 1.3f : 1) / .8f); // der Sattel passt bei .8 zu einem Reiter in Größe 1
    reiter = Kleiderkammer.Zieh("Nachtreiter", o.transform, elite == null); var s = o.AddComponent<Sitz>(); s.figur = reiter; s.leib = leib; o.transform.SetParent(leib, true);
}
```

**Zeile 13**, `Sitz`:

```csharp
[DefaultExecutionOrder(50)] class Sitz : MonoBehaviour
{
    public Figur figur; public Transform leib; Transform becken;
    void OnEnable() { if (figur) figur.Lauf("Reiten"); } void Start() { figur.Lauf("Reiten"); becken = figur.animator.GetBoneTransform(HumanBodyBones.Hips); }
    void LateUpdate() { if (becken && leib && figur.transform.parent == transform) transform.position += leib.TransformPoint(new Vector3(0, .69f, -.06f)) - becken.position; }
}
```

- `Falle()` (Zeile 18) löst nur `f.transform` aus „Reiter“, `Sitz` bleibt also an der Spinne zurück. Die Prüfung auf `parent` hält ihn dann still.
- Der Gefallene behält durch `SetParent(…, true)` seine Größe.
- `Reiten` ist ein ganzer Körper auf Ebene 0. Zielt der Reiter mit `figur.zielen`, bleiben die Beine sitzen. Spielt er dagegen `Tat("Schnitt")` oder `Tat("Zauber")`, steht er für diese Dauer auf.

## 8. Morniel und die Achte

Ruhehaltung mit offenen, vorgestreckten Händen: Zustand `StehenOffen`. Bei Begegnungen genügt der zweite Wert von `Rufe`:

```csharp
Rufe("Morniel", "StehenOffen", s, …);   Rufe("Achte", "StehenOffen", s, …);
```

Beim Gehen und Kämpfen gelten die gewohnten Zustände. Beide haben keine Waffe, `figur.waffe` ist also leer. Die Achte ist nur Nebenfigur und gehört in keine Gegnerliste.

## 9. Löscherin

Der Schleier ist ein eigenes Netz mit dem Namen `Schleier` neben `Kleidung` und benutzt denselben Stoff. Zum Ausblenden diesen Renderer nehmen. `Kleiderkammer` färbt nur `Kleidung`, die Löscherin sollte daher ungefärbt bleiben.

## 10. Die sechs Seidenarme der Amme

Teile `AmmeArmOben` (Länge .62), `AmmeArmUnten` (.70), `AmmeHand`. Gelenk im Ursprung, Verlauf entlang x wie bei den Beinen (Vorzeichen über `mesh.bounds.center.x`, wie `vz`), Handfläche nach unten. Ansatz am Knochen `spine_03`, gemessen in der T-Haltung im Raum der Figur vor `groesse`, je links und rechts:

| Paar | Unity-Ort (±x, y, z) |
|---|---|
| oben | ±.150, 1.430, -.150 |
| Mitte | ±.185, 1.290, -.165 |
| unten | ±.165, 1.150, -.175 |

Längen und Teile mit 1.45 malnehmen. Beispielhaltungen stehen in `akt9_spinnen_schau.py`, Funktion `amme`.

## 11. Werkzeuge/daten_akt9.py

- **Zeile 31**, `netzreiter`: `'Spinne'` → `'Reitspinne'`, Größe `.62` → `.8`
- **Zeile 34**, `reitspinne`: ebenso `'Reitspinne'` und `.8`
- **Zeile 29**, `dochtspinne`: bleibt `'Spinne'`. Der leichte Körper trägt einen Sattel und passt dort nicht.
- `nachtschuetze` und `schattenweberin_n` bleiben, wie sie sind, der Wechsel geschieht über `ersatz`.

`.8` ist die Größe, für die Sattel und Reiter gebaut sind („groß wie ein Pferd“). Der Trefferkreis wächst dabei nach Zeile 29 von Gegner.cs von .93 auf 1.2 m, das bitte an engen Türen prüfen. Bei `.62` wird der Reiter durch die Formel oben auf 78 % verkleinert.

Weitere Größen aus den Prüfbildern: `Spiegelspinne` .42, `Spiegelkoenigin` 1.6.

## 12. Bewegungen

`Assets/Fremd/Quaternius/Bewegung3.fbx` enthält `Reiten_Loop` (aus `Sitting_Idle_Loop`), `Idle_Offen_Loop` (aus dem aufgerichteten `Idle_Loop`) und wie die anderen `Ruhe`. Neu ausgeben:

```
blender -b --factory-startup -P Kunst/blender/bewegung.py -- 3
```

`Bewegung1.fbx` und `Bewegung2.fbx` sind Byte für Byte unverändert. `bewegung.py` schreibt jetzt in die Arbeitskopie, in der es liegt, statt fest in den Hauptordner. Ohne Zahl gibt es weiterhin alle Dateien aus.

## 13. Dreiecke

| Figur | Kleidung | Körper, Augen, Haar |
|---|---|---|
| Nachtelbklinge | 44.656 | 7.768 |
| Nachtelbschuetze | 39.916 | 9.228 |
| Nachtelbweberin | 41.340 | 9.716 |
| Nachtelbwache | 49.334 | 8.630 |
| Loescherin | 23.916 + Schleier 14.496 | 7.472 |
| Amme | 33.962 | 7.472 |
| Morniel | 19.822 | 8.594 |
| Achte | 16.698 | 7.944 |
| Versunkener | 41.799 | 8.452 |

| Waffe | Dreiecke |
|---|---|
| nachtsichel | 2.202 |
| dornbogen | 1.848 |
| spindelstab | 1.784 |
| glefe | 2.284 |
| panzerschild | 6.834 |

| Tier | Body | Abdomen | LegCoxa | LegFemur | LegTibia | mit acht Beinen |
|---|---|---|---|---|---|---|
| Reitspinne | 9.900 | 7.600 | 300 | 880 | 900 | 34.140 |
| Spiegelspinne | 1.076 | 632 | 64 | 176 | 80 | 4.268 |
| Spiegelkoenigin | 3.984 | 2.994 | 324 | 784 | 536 | 20.130 |

Seidenarme: AmmeArmOben 1.496, AmmeArmUnten 1.916, AmmeHand 842, alle sechs zusammen 25.524.

## 14. Die Leute von Nandemar

Fünf Figuren ersetzen die Platzhalter `Tuerklopfer`, `Weisshaar`, `Naglerin`, `Dorffrau` und `Dorfmann`. Die Namen im Code bleiben gleich. Zeilenangaben gelten für `figur9` nach dem Zusammenführen `bb6c7c2`; ist `akt9` weiter, bitte nach dem Wortlaut suchen.

Dateien in `Assets/Nachtjahre/Figuren/`: je `F_<Name>.fbx` und `T_<Name>_farbe`, `_maske`, `_normal`, `_licht`, dazu `T_Haut_Weisshaar_farbe.png` und `T_Auge_Weisshaar.png`. Die `.meta` entstehen beim ersten Öffnen im Editor.

**Editor/Figurenbau.cs, `Alle`**, hinter `Versunkener` (Zeile 53):

```csharp
new() { name = "Tuerklopfer", form = "Tuerklopfer", gesicht = "NachtelbM", koerper = "Elf_Male", haar = C(.93f, .93f, 1f) },
new() { name = "Weisshaar", form = "Weisshaar", gesicht = "Weisshaar", koerper = "Elf_Male", haar = C(.86f, .86f, .88f) },
new() { name = "Naglerin", form = "Naglerin", koerper = "Elf_Female", haar = C(.150f, .055f, .024f), haut = C(.94f, .82f, .74f) },
new() { name = "Dorffrau", form = "Dorffrau", koerper = "Elf_Female", haar = C(.085f, .045f, .026f), haut = C(.86f, .72f, .62f) },
new() { name = "Dorfmann", form = "Dorfmann", koerper = "Elf_Male", haar = C(.17f, .090f, .042f), haut = C(.90f, .76f, .66f) },
```

Keine Waffe eintragen: Der Dolch des Türklopfers gehört zur Kleidung und hängt an `hand_r`, der Hammer der Naglerin am Gürtel.

**Editor/Figurenbau.cs, `Zustaende`** (Zeile 55), ganz am Ende, hinter `("StehenOffen", "Idle_Offen_Loop")`:

```csharp
, ("StehenMuede", "Idle_Muede_Loop")
```

**Skripte/Akt9.cs, Zeile 32**: `Rufe("Weisshaar", "Stehen", s,` wird zu

```csharp
Rufe("Weisshaar", "StehenMuede", s,
```

Zeile 22 (`Rufe("Naglerin", "Stehen", …`) bleibt.

**Skripte/Kleiderkammer.cs, `ersatz`** (Zeile 20): die Einträge `Tuerklopfer`, `Naglerin`, `Weisshaar`, `Dorffrau` und `Dorfmann` streichen, sobald die Figuren gebaut sind. Die gebaute Figur geht dem Ersatz ohnehin vor.

**Skripte/Figur.cs, `Stoff`** (hinter Zeile 69), Grundfarben zum Umfärben:

```csharp
case "Tuerklopfer": return new(.125f, .098f, .072f); case "Weisshaar": return new(.092f, .088f, .092f); case "Naglerin": return new(.070f, .105f, .135f); case "Dorffrau": return new(.205f, .078f, .045f); case "Dorfmann": return new(.150f, .140f, .058f);
```

`Werkzeuge/daten_akt9.py` und `NachtNandemar.cs` brauchen keine Änderung. Das Lederpolster der Dorfleute sitzt dort, wo `Holzstoss.Aufladen` den Bund anhängt (0 / 1,30 / −0,30, getragen von `spine_03`).

**Bewegung3.fbx** enthält zusätzlich `Idle_Muede_Loop` (runder Rücken, gesenkter Kopf, hängende Arme). `Reiten_Loop`, `Idle_Offen_Loop` und `Ruhe` haben dieselben Werte wie vorher, `Bewegung1` und `Bewegung2` sind Byte für Byte unverändert.

| Figur | Kleidung | Körper, Augen, Haar |
|---|---|---|
| Tuerklopfer | 25.214 | 7.582 |
| Weisshaar | 22.244 | 16.738 |
| Naglerin | 23.550 | 9.056 |
| Dorffrau | 25.042 | 9.716 |
| Dorfmann | 21.856 | 7.758 |

Bekannt: In tiefer Hocke und im weiten Ausfallschritt sticht der Rock der beiden Frauen fleckig durch die Schürze. Im Stehen, Gehen und Laufen nicht. Beide kämpfen nicht.

Bilder: `Kunst/schau/akt9_<name>_ansicht|nah|posen|spiel.jpg`, dazu `akt9_dorffrau_holz.jpg`, `akt9_dorfmann_holz.jpg` (mit Ersatzscheiten) und `akt9_tuerklopfer_stoss.jpg`.
