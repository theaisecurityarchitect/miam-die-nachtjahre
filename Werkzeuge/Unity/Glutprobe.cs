using System.Collections.Generic; using System.Linq; using System.Reflection; using System.IO; using UnityEngine; using UnityEditor; using Nachtjahre;
/// Entzündet alle Lichter beider Orte von Akt VII, spricht jeden an, besiegt beide Endgegner und wählt nach Muster. Glutprobe.Los '["000000,111111"]' -> /tmp/glut.txt
/// Muster: Schürerin, Almaron, Flamme, Hände, Erste Stelle, Seite (0 = erste Antwort). Ein Buchstabe dahinter wählt das Haus: v = valunas, n = narendur.
public static class Glutprobe {
  static Queue<string> muster; static string m; static int k; static float t, seit; static bool boss, hieb; static List<string> titel = new(); const BindingFlags Alles = BindingFlags.NonPublic | BindingFlags.Public | BindingFlags.Instance;
  public static string Los(string alle) { muster = new(alle.Split(',')); m = null; t = 0; File.WriteAllText("/tmp/glut.txt", ""); EditorApplication.update -= Tick; EditorApplication.update += Tick; return "läuft"; }
  static void Raeume() { foreach (var g in Gegner.Alle.ToArray()) if (g is not Endgegner) Object.DestroyImmediate(g.gameObject); }
  static void Geh(Held h, int halle) { h.halle = halle; Spiel.I.Betrete(); Spiel.I.ui.Schliesse(); t = 12; boss = hieb = false; seit = 0; }
  static void Sag(string s) => File.AppendAllText("/tmp/glut.txt", s + "\n");
  static void Tick() {
    if (!Application.isPlaying) { EditorApplication.update -= Tick; return; } var s = Spiel.I; if (s.spieler && !s.spieler.tot) s.spieler.leben = s.spieler.maxLeben = 1e7f; seit += Time.unscaledDeltaTime; if ((t -= Time.unscaledDeltaTime * 4) > 0) { if (Time.timeScale > 0) Time.timeScale = 4; return; }
    if (m == null) { if (muster.Count == 0) { Sag("ende"); EditorApplication.update -= Tick; Time.timeScale = 1; return; } m = muster.Dequeue(); k = 0; titel.Clear(); s.NeuerHeld("Probe", m.EndsWith("n") ? "narendur" : "valunas", "schildwacht"); s.held.erzaehlt = 99; Geh(s.held, 13); return; }
    var h = s.held; if (seit > 60) { Sag($"{m}: HÄNGT in {h.halle} boss {boss} hieb {hieb} frage {s.ui.Fragt} sieg {s.Gesiegt}"); m = null; return; }
    if (s.ui.Fragt) { s.ui.Antworte(m[Mathf.Min(k++, 5)] - '0'); t = 6; return; } if (s.ui.Offen) s.ui.Schliesse();
    var b = Object.FindObjectsByType<Begegnung>().FirstOrDefault(x => x.Nutzbar); if (b && !boss) { Raeume(); s.spieler.transform.position = b.transform.position + Vector3.back * 1.2f; titel.Add(b.name); b.Nutze(s.spieler); t = 1; return; }
    var c = s.hallen.schreine.FirstOrDefault(x => !x.brennt); if (c) { Raeume(); s.spieler.transform.position = c.transform.position + Vector3.back * 2; typeof(Schrein).GetMethod("Brenne", Alles).Invoke(c, new object[] { false }); t = 16; return; }
    if (!boss) { boss = true; Sag($"  {m} Halle {h.halle}: Rinnen {s.hallen.rinnen.Count} Luken {s.hallen.luken.Count} Reihen {s.hallen.zeilen.Count} Stiege {s.hallen.stiege.Count} · offen {s.hallen.werk.Offen} frei {s.hallen.werk.Frei} · wach {Gegner.Alle.Count(g => g.wach && !g.tot)}"); Raeume(); s.hallen.tor.Oeffne(); s.spieler.transform.position = s.hallen.raeume.First(x => x.art == Raumart.Mutter).Mitte - s.hallen.ringSeite * 6; t = 14; return; }
    var e = Gegner.Alle.OfType<Endgegner>().FirstOrDefault(); if (e && !hieb) { hieb = true; Sag($"  {e.eigenname} dazu {Object.FindObjectsByType<Fuersprecherin>().Length} Zeugin"); Raeume(); e.Treffe(new Schlag { schaden = e.maxLeben * 3, element = "licht", von = s.spieler }); t = 8; return; }
    if (!s.Gesiegt) { t = 1; return; } Sag($"  Sieg in {h.halle}: Flamme {s.hallen.werk.Flammenstand} frei {s.hallen.werk.Frei} Funde {Object.FindObjectsByType<Fund>().Length}");
    if (h.halle == 13) { Geh(h, 14); return; }
    Sag($"{m}: {string.Join(",", h.taten)} | {string.Join(" / ", titel)}"); Sag("  " + string.Join(" | ", ((List<(string ton, string text)>)typeof(Spiel).GetMethod("Dreitausend", Alles).Invoke(s, null)).Select(x => x.ton))); m = null; }
}
