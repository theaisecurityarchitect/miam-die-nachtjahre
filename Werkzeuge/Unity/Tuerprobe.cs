using System.Collections.Generic; using System.Linq; using System.IO; using UnityEngine; using UnityEditor; using Nachtjahre;
/// Kommt ein breiter Gegner durch die Türen? Setzt ihn in einen Raum, den Helden in den Raum davor. Tuerprobe.Los '["netzreiter",16,24]' -> /tmp/tuer.txt
public static class Tuerprobe {
  static string id; static int halle, rest, gut, alle, n; static float seit; static Gegner g; static Vector3 von; static List<(Vector3 a, Vector3 b)> paare = new();
  static Spiel S => Spiel.I;
  public static string Los(string wer, int h, int zahl) { id = wer; halle = h; rest = zahl; gut = alle = n = 0; g = null; paare.Clear(); File.WriteAllText("/tmp/tuer.txt", ""); EditorApplication.update -= Tick; EditorApplication.update += Tick; return "läuft"; }
  static void Tick() {
    if (!Application.isPlaying) { EditorApplication.update -= Tick; return; } if (S.spieler) S.spieler.leben = S.spieler.maxLeben = 1e7f; if (S.ui.Offen) S.ui.Schliesse();
    if (g) { float ab = (g.transform.position - S.spieler.transform.position).magnitude; bool da = ab < 4.5f; if (!da && Time.time - seit < 14) return; alle++; if (da) gut++; File.AppendAllText("/tmp/tuer.txt", $"{(da ? "da" : "HÄNGT")} nach {Time.time - seit:0.0} s, Weg {(von - S.spieler.transform.position).magnitude:0} m, noch {ab:0.0} m, bei {g.transform.position}, Feld {S.hallen.gitter.Abstand(g.transform.position)}, Richtung {S.hallen.gitter.Richtung(g.transform.position)}, Held im Feld {S.hallen.gitter.Frei(S.spieler.transform.position)}, tut {(g.spinne ? g.spinne.gameObject.activeSelf : g.figur.gameObject.activeSelf)}\n"); Object.DestroyImmediate(g.gameObject); rest--; }
    if (rest <= 0) { EditorApplication.update -= Tick; File.AppendAllText("/tmp/tuer.txt", $"ende, {gut} von {alle}\n"); return; }
    if (paare.Count == 0) { if (n++ > 20) { rest = 0; return; } S.NeuerHeld("Probe", "valunas", "schildwacht"); S.held.erzaehlt = 99; S.held.halle = halle; S.Betrete(); S.ui.Schliesse(); foreach (var r in S.hallen.raeume) if (r.von != null && r.art != Raumart.Mutter && r.von.art != Raumart.Mutter && (r.Mitte - r.von.Mitte).magnitude < 30) paare.Add((r.Mitte, r.von.Mitte)); paare = paare.OrderBy(_ => Random.value).Take(6).ToList(); }
    foreach (var x in Gegner.Alle.ToArray()) Object.DestroyImmediate(x.gameObject); var p = paare[0]; paare.RemoveAt(0); S.Versetze(S.hallen.gitter.Schiebe(p.b, .5f)); g = Gegner.Setze(Daten.I.Gegner(id), S.hallen.gitter.Schiebe(p.a, 1.3f), null); g.Wecke(); von = g.transform.position; seit = Time.time;
  }
}
