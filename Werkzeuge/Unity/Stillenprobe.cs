using System.Collections.Generic; using System.Linq; using System.Reflection; using System.IO; using UnityEngine; using UnityEditor; using Nachtjahre;
/// Entzündet alle Lichter beider Orte von Akt VI, spricht jeden an und wählt nach Muster. Stillenprobe.Los '["00000,11111"]' -> /tmp/stille.txt
/// Muster: Neunzehnter, Mauerkette, Liste, Zwölf oder Verratener, Angebot (0 = erste Antwort).
public static class Stillenprobe {
  static Queue<string> muster; static string m; static int k; static float t; static List<string> titel = new();
  public static string Los(string alle) { muster = new(alle.Split(',')); m = null; t = 0; File.WriteAllText("/tmp/stille.txt", ""); EditorApplication.update -= Tick; EditorApplication.update += Tick; return "läuft"; }
  static void Raeume() { foreach (var g in Gegner.Alle.ToArray()) Object.DestroyImmediate(g.gameObject); }
  static void Geh(Held h, int halle) { h.halle = halle; Spiel.I.Betrete(); Spiel.I.ui.Schliesse(); t = 8; }
  static void Tick() {
    if (!Application.isPlaying) { EditorApplication.update -= Tick; return; } var s = Spiel.I; if (s.spieler && !s.spieler.tot) s.spieler.leben = s.spieler.maxLeben; if ((t -= Time.unscaledDeltaTime * 4) > 0) { if (Time.timeScale > 0) Time.timeScale = 4; return; }
    if (m == null) { if (muster.Count == 0) { File.AppendAllText("/tmp/stille.txt", "ende\n"); EditorApplication.update -= Tick; Time.timeScale = 1; return; } m = muster.Dequeue(); k = 0; titel.Clear(); s.NeuerHeld("Probe", "valunas", "schildwacht"); s.held.erzaehlt = 99; Geh(s.held, 11); return; }
    var h = s.held; if (s.ui.Fragt) { s.ui.Antworte(m[Mathf.Min(k++, m.Length - 1)] - '0'); t = 6; return; } if (s.ui.Offen) s.ui.Schliesse();
    var b = Object.FindObjectsByType<Begegnung>().FirstOrDefault(x => x.Nutzbar); if (b) { Raeume(); s.spieler.transform.position = b.transform.position + Vector3.back * 1.2f; titel.Add(b.name); b.Nutze(s.spieler); t = 1; return; }
    var c = s.hallen.schreine.FirstOrDefault(x => !x.brennt); if (c) { Raeume(); s.spieler.transform.position = c.transform.position + Vector3.back * 2; typeof(Schrein).GetMethod("Brenne", BindingFlags.NonPublic | BindingFlags.Instance).Invoke(c, new object[] { false }); t = 6; return; }
    if (h.halle == 11) { k++; h.Merke(m[2] == '0' ? "liste_verlesen" : "liste_verbrannt"); File.AppendAllText("/tmp/stille.txt", "  nach 11 Gegner wach " + Gegner.Alle.Count(g => g.wach && !g.tot) + "\n"); Geh(h, 12); return; }
    File.AppendAllText("/tmp/stille.txt", $"{m}: {string.Join(",", h.taten)} | {string.Join(" / ", titel)} | wach: {string.Join(",", Gegner.Alle.Where(g => g.wach && !g.tot).Select(g => g.eigenname ?? g.d.name))} | Funde {Object.FindObjectsByType<Fund>().Length} Gefährten {Gefaehrte.Alle.Count}\n"); m = null; }
}
