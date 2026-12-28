using System.Linq; using System.Reflection; using UnityEngine; using Nachtjahre;
/// Stellt Ungwemar für Bilder hin: Ungwemarfoto.Los '["schildwacht"]', dann Ungwemarfoto.Hin '["wachen"]'  start, wachen, auge, lampe, dunkel, wappen, bruecke, fern, glocke, wiegen, amme, zudecken, wiegt, einwickeln, still
public static class Ungwemarfoto {
  const BindingFlags A = BindingFlags.NonPublic | BindingFlags.Public | BindingFlags.Instance; static Spiel S => Spiel.I; static Hallen H => S.hallen; static NachtUngwemar W => NachtUngwemar.I;
  static void Leer() { foreach (var g in Gegner.Alle.ToArray()) if (g is not Endgegner) Object.DestroyImmediate(g.gameObject); }
  static void Loesche(int i) => typeof(Schrein).GetMethod("Brenne", A).Invoke(H.schreine[i], new object[] { false });
  static Gegner Wache(string id, Raum r, Vector3 p, Vector3 blick) { var g = Gegner.Setze(Daten.I.Gegner(id), H.gitter.Schiebe(p, .5f), r); g.transform.rotation = Quaternion.LookRotation(blick); var o = typeof(Gegner).GetField("posten", A).GetValue(g); if (o != null) { o.GetType().GetField("geht").SetValue(o, false); o.GetType().GetField("warte").SetValue(o, 999f); o.GetType().GetField("blick").SetValue(o, blick); } typeof(Gegner).GetField("blick", A)?.SetValue(g, blick); return g; }
  public static string Los(string klasse) { S.NeuerHeld("Probe", "valunas", klasse); S.held.erzaehlt = 99; S.held.Merke("mantel_gegeben"); S.held.Merke("klopfen_auf"); S.held.halle = 18; while (S.held.stufe < 36) S.held.Erfahrung(S.held.EpNoetig); S.Betrete(4711); if (S.ui.Offen) S.ui.Schliesse(); return S.Ge.id; }
  static Vector3 Stell(Vector3 p) { p = H.gitter.Schiebe(p, .5f); S.Versetze(p); return p; }
  public static string Hin(string was) { if (S.ui.Offen) S.ui.Schliesse(); S.spieler.maxLeben = S.spieler.leben = 1e7f; var m = H.raeume.First(r => r.art == Raumart.Mutter).Mitte; var R = H.raeume.Where(r => r.art == Raumart.Kampf).OrderByDescending(r => r.r.width * r.r.height).First(); var e = Gegner.Alle.OfType<Amme>().FirstOrDefault(); switch (was) {
    case "start": Leer(); Stell(H.start); break;
    case "wachen": { Leer(); var p = Stell(R.Mitte + new Vector3(-3, 0, -3.5f)); Wache("brueckenwache", R, R.Mitte + new Vector3(2.5f, 0, 1), new Vector3(1, 0, .3f)); Wache("hausdolch", R, R.Mitte + new Vector3(-2, 0, 3), Vector3.forward); Wache("betfrau", R, R.Mitte + new Vector3(4, 0, -3), Vector3.right); break; }
    case "auge": { Leer(); var p = Stell(R.Mitte + new Vector3(-1, 0, -2)); Wache("brueckenwache", R, p + new Vector3(2.5f, 0, 4.2f), new Vector3(-.5f, 0, -1)); break; }
    case "lampe": Leer(); Stell(H.schreine[1].transform.position + new Vector3(1, 0, -3)); break;
    case "dunkel": Leer(); Stell(H.schreine[1].transform.position + new Vector3(1, 0, -3)); if (H.schreine[1].Nutzbar) Loesche(1); break;
    case "wappen": { Leer(); var t = Object.FindObjectsByType<Wappentuer>().First().transform.position; Stell(t + (H.RaumBei(t)?.Mitte ?? t - t).normalized * .1f + Vector3.back * 1.5f); break; }
    case "bruecke": { Leer(); var s = Object.FindObjectsByType<Schwester>().FirstOrDefault(); Stell(s ? s.transform.position + new Vector3(-1.5f, 0, -2) : H.start); break; }
    case "glocke": { Leer(); var g = H.glocken[0]; Stell(g.p + (g.raum.Mitte - g.p).normalized * 4); break; }
    case "krippe": Stell(H.wiegen[2].position + (m - H.wiegen[2].position).normalized * 2); break;
    case "achte": Leer(); Stell(Object.FindObjectsByType<Begegnung>().First().transform.position + new Vector3(1, 0, -1.6f)); break;
    case "wiegen": Leer(); Stell(m + H.ringSeite * -5); break;
    case "fern": Leer(); Stell(H.schreine[2].transform.position + Vector3.back * 2); if (H.schreine[2].Nutzbar) Loesche(2); break;
    case "blick": return $"Tempel {(GameObject.Find("Tempel im Nichts") ? GameObject.Find("Tempel im Nichts").transform.position + "" : "fehlt")} Held {S.spieler.transform.position}"; case "tor": Leer(); if (H.schreine[3].Nutzbar) { Stell(H.schreine[3].transform.position + Vector3.back * 2); Loesche(3); } break;
    case "zudecken": case "wiegt": case "einwickeln": case "aufwachen": { typeof(Endgegner).GetField("pause", A).SetValue(e, 99f); Stell(e.transform.position - H.ringSeite * 3); var me = typeof(Amme).GetMethod(was switch { "zudecken" => "Zudecken", "wiegt" => "Wiegen", "aufwachen" => "Aufwachen", _ => "Einwickeln" }, A); me.Invoke(e, me.GetParameters().Length == 1 ? new object[] { 3 } : null); break; }
    case "still": typeof(Endgegner).GetField("pause", A)?.SetValue(e, 99f); Stell(e.transform.position - H.ringSeite * 2.4f); break;
    case "tot": e.Treffe(new Schlag { schaden = e.maxLeben * 3, von = S.spieler, roh = true }); break;
    default: return "?"; } return "ok " + S.spieler.transform.position; }
}
