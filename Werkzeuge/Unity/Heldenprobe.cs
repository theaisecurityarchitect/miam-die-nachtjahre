using System.Collections.Generic; using System.IO; using System.Linq; using UnityEngine; using Nachtjahre;
/// Zehn Helden: anlegen, laden, löschen, alter Stand, beschädigter Stand. Heldenprobe.Los() im Play-Modus. Heldenprobe.Fuelle() legt sechs verschiedene für Bilder an. Alle Editor-Stände werden vorher gesichert und danach zurückgelegt.
public static class Heldenprobe
{
    static readonly List<string> aus = new(); static void P(string was, bool gut, string mehr = "") => aus.Add((gut ? "ok     " : "FEHLER ") + was + " " + mehr);
    static string Ordner => Application.persistentDataPath; static string Datei(int p) => Path.Combine(Ordner, "held-editor" + (p > 1 ? "-" + p : "") + ".json"); static string Halde => Path.Combine(Path.GetTempPath(), "heldenprobe");
    static void Weg() { foreach (var f in Directory.GetFiles(Ordner, "held-editor*")) File.Delete(f); }
    static void Merke() { if (Directory.Exists(Halde)) Directory.Delete(Halde, true); Directory.CreateDirectory(Halde); foreach (var f in Directory.GetFiles(Ordner, "held-editor*")) File.Copy(f, Path.Combine(Halde, Path.GetFileName(f))); }
    public static string Zurueck() { if (!Directory.Exists(Halde)) return "nichts gesichert"; Weg(); foreach (var f in Directory.GetFiles(Halde)) File.Copy(f, Path.Combine(Ordner, Path.GetFileName(f))); Directory.Delete(Halde, true); Spiel.I.Titel(); return "zurückgelegt"; }
    public static string Fuelle(int zahl)
    {
        Merke(); Weg(); var na = new[] { "Selivar", "Torvaen", "Lisavel", "Miravel", "Kaldrin", "Nimvara", "Elvarra", "Vorimel", "Hisel", "Orondil" }; var kl = Daten.I.klassen.Where(k => k.frei).ToArray();
        for (int i = 0; i < zahl; i++) { Held.Platz = i + 1; var h = new Held { name = na[i], haus = Daten.I.haeuser[(i * 5 + 3) % 14].id, klasse = kl[i % kl.Length].id, platz = i + 1, stufe = 4 + i * 4, halle = 1 + i, tiefste = 1 + i, spielzeit = 900 + i * i * 2400, questSchritt = Mathf.Min(6, i) }; h.Anfangsausruestung(); foreach (var o in new[] { "Rüstung", "Helm", "Schultern", "Handschuhe", "Stiefel", "Umhang", "Waffe" }) for (int n = 0; n < 200; n++) { var s = Beute.Wuerfle(h.stufe, 1, Mathf.Min(3, 1 + i / 2)); if (s.platz != o) continue; h.an.RemoveAll(x => x.platz == o); h.an.Add(s); break; } h.Speichern(); File.SetLastWriteTime(Datei(i + 1), System.DateTime.Now.AddHours(-i * 17)); }
        Spiel.I.Titel(); return $"{zahl} Helden";
    }
    public static string Los()
    {
        aus.Clear(); var S = Spiel.I; if (!Application.isEditor || S == null) return "FEHLER nur im Play-Modus"; S.Titel(); Merke();
        try
        {
            Weg(); S.Titel(); P("Ohne Helden: kein Weiterspielen", S.held == null && Held.Platz == 1 && Held.Frei() == 1);
            for (int i = 1; i <= 10; i++) { Held.Platz = Held.Frei(); S.NeuerHeld("H" + i, Daten.I.haeuser[i % 14].id, Daten.I.klassen.First(k => k.frei).id); S.held.glut = i * 11; S.Sichern(); File.SetLastWriteTime(Datei(i), System.DateTime.Now.AddMinutes(-20 + i)); S.Titel(); }
            P("Zehn Plätze belegt", Held.Frei() == 0 && Enumerable.Range(1, 10).All(Held.Belegt)); P("Jeder behält seinen Stand", Enumerable.Range(1, 10).All(p => Held.Laden(p) is { } h && h.name == "H" + p && h.glut == p * 11 && h.platz == p)); P("Der letzte steht vorn", S.held.name == "H10", S.held.name);
            var drei = Held.Laden(3); S.Spiele(drei); S.held.glut = 777; S.Sichern(); P("Spielen ändert nur diesen Platz", Held.Laden(3).glut == 777 && Held.Laden(10).glut == 110 && Held.Laden(1).glut == 11); S.Titel(); P("Zuletzt gespielt: Platz 3", S.held.name == "H3" && Held.Platz == 3);
            Held.Loesche(3); P("Gelöscht, auch der ältere Stand", !Held.Belegt(3) && Held.Laden(3) == null && File.Exists(Datei(3) + ".weg")); P("Platz 3 ist der freie", Held.Frei() == 3); S.held = null; S.Titel(); P("Danach steht der nächste vorn", S.held.name == "H10");
            File.WriteAllText(Datei(5), "{kaputt"); File.Delete(Datei(5) + ".alt"); P("Beschädigter Platz gilt nicht als frei", Held.Belegt(5) && Held.Frei() == 3 && Held.Laden(5) == null); S.ui.Zeige("Helden"); S.Titel();
            Weg(); File.WriteAllText(Datei(1), "{\"name\":\"Alt\",\"haus\":\"ondion\",\"klasse\":\"schildwacht\",\"stufe\":7,\"sterne\":[0]}"); S.Titel(); P("Alter Spielstand ist Held 1", S.held?.name == "Alt" && S.held.platz == 1 && Held.Frei() == 2);
            var d = new Held { name = "Probe", klasse = Held.VonUnten, haus = "valunas" }; P("Schattenweberin ist erst verbürgt, dann van Valunas", d.Hauszeile("X") == "X, verbürgt von Valunas" && new Held { klasse = Held.VonUnten, haus = "valunas", questSchritt = 5 }.Hauszeile("X") == "X van Valunas");
        }
        catch (System.Exception e) { P("Ausnahme", false, e.ToString()); }
        finally { Zurueck(); }
        return string.Join("\n", aus);
    }
}
