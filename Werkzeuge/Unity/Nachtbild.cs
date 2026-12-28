using System.Linq; using System.Reflection; using UnityEngine; using Nachtjahre;
/// Stellt Nandemar für Bilder hin: Nachtbild.Hin '["feuer"]'  feuer, trupp, holz, zone, stoss, ring, boss, ende, mauer
public static class Nachtbild {
  const BindingFlags A = BindingFlags.NonPublic | BindingFlags.Public | BindingFlags.Instance; static Spiel S => Spiel.I; static NachtNandemar W => NachtNandemar.I;
  static void Leer() { foreach (var g in Gegner.Alle.ToArray()) if (g is not Endgegner) Object.DestroyImmediate(g.gameObject); }
  static void Brenne(int i) => typeof(Schrein).GetMethod("Brenne", A).Invoke(W.feuer[i].s, new object[] { false });
  static Gegner Setz(string id, Vector3 p, bool wach = false) { var g = Gegner.Setze(Daten.I.Gegner(id), S.hallen.gitter.Schiebe(p, 1), null); if (wach) g.Wecke(); return g; }
  /// Ohne die Meldungen in der Bildmitte
  public static string Ruhe() { ((UnityEngine.UIElements.VisualElement)typeof(Oberflaeche).GetField("tatMeldung", A).GetValue(S.ui)).style.opacity = 0; return "ok"; }
  public static string Foto(string name) { ScreenCapture.CaptureScreenshot($"/tmp/{name}.png"); return Screen.width + "x" + Screen.height; }
  /// Stellt einen einzelnen Gegner vor den Helden, der Blick geht zur Kamera, er tut nichts.
  public static string Steh(string id) { Leer(); foreach (var x in Object.FindObjectsByType<Gegner>()) Object.DestroyImmediate(x.gameObject); foreach (var b in Object.FindObjectsByType<Begegnung>()) b.gameObject.SetActive(false); var p = W.feuer[0].p + new Vector3(0, 0, -5); S.Versetze(p); var g = Setz(id, p + new Vector3(-1.6f, 0, 1.4f)); g.enabled = false; g.transform.rotation = Quaternion.Euler(0, 150, 0); typeof(Gegner).GetMethod("Zeige", A).Invoke(g, new object[] { true }); return "ok"; }
  public static string Hin(string was) { if (S.ui.Offen) S.ui.Schliesse(); var a = W.feuer[0]; switch (was) {
    case "feuer": Leer(); S.Versetze(a.p + new Vector3(1.5f, 0, -2.6f)); Brenne(0); return "ok";
    case "trupp": Leer(); S.Versetze(a.p + new Vector3(-1, 0, -4)); int i = 0; foreach (var id in new[] { "netzreiter", "nachtschuetze", "schattenweberin_n", "tuerklopfer", "dochtspinne", "dochtspinne", "reitspinne" }) { var g = Setz(id, a.p + Quaternion.Euler(0, -70 + i++ * 26, 0) * Vector3.forward * 4.5f); g.enabled = true; } return "ok";
    case "holz": Leer(); var q = Object.FindObjectsByType<Holzstoss>().OrderBy(x => (x.transform.position - a.p).sqrMagnitude).First(); S.Versetze(q.transform.position + Vector3.back * 1.3f); q.Nutze(S.spieler); return "ok " + W.IchTrage;
    case "zone": Leer(); S.Versetze(a.p + new Vector3(3, 0, -3)); W.Webe(a.p, Vector3.right); return "ok";
    case "ring": Leer(); for (int k = 0; k < 3; k++) if (!W.feuer[k].Brennt) Brenne(k); return "ok";
    case "ringort": Leer(); S.Versetze(S.hallen.raeume.First(r => r.art == Raumart.Mutter).Mitte - S.hallen.ringSeite * 9); return "ok";
  } return "?"; }
}
