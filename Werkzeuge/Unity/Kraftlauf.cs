using System.Linq; using UnityEngine; using UnityEditor; using Nachtjahre;
/// Wie weit sinkt die Kraft wirklich? Wirkt acht Sekunden lang jede teure Fähigkeit, sobald sie bereit ist, und schreibt den Verlauf nach /tmp/kraft.txt. Kraftlauf.Los(imKampf)
public static class Kraftlauf { static float t, naechst; static string aus; static bool kampf;
  public static string Los(bool k) { kampf = k; t = naechst = 0; aus = ""; var sp = Spiel.I.spieler; sp.kraft = sp.maxKraft; System.IO.File.Delete("/tmp/kraft.txt"); EditorApplication.update -= Tick; EditorApplication.update += Tick; return "los " + sp.maxKraft; }
  static void Tick() { if (!Application.isPlaying) { EditorApplication.update -= Tick; return; } var s = Spiel.I; var sp = s.spieler; float dt = Time.deltaTime; if (dt <= 0) return; t += dt; sp.leben = sp.maxLeben; if (kampf) typeof(Spiel).GetField("kampfT", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.Instance).SetValue(s, 3f);
    if (t < 8) for (int i = 1; i < 5; i++) { var f = s.held.Auf(i); if (f != null && sp.Kann(f)) { sp.Wirke(f, sp.transform.position + sp.blick * 4); break; } }
    if (t >= naechst) { naechst += 1; aus += $"{t:0}s:{100 * sp.kraft / sp.maxKraft:0}% "; } if (t > 16) { EditorApplication.update -= Tick; System.IO.File.WriteAllText("/tmp/kraft.txt", aus); } } }
