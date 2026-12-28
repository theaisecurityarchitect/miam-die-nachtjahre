using System.Linq; using System.Reflection; using UnityEngine; using Nachtjahre;
/// Stellt die Halle der Spiegel für Bilder hin: Spiegelfoto.Los '["schildwacht","valunas"]', dann Spiegelfoto.Hin '["banner"]'  banner, kristall, bild, trupp, see, drei, still, leib, ende, gang
public static class Spiegelfoto {
  const BindingFlags A = BindingFlags.NonPublic | BindingFlags.Public | BindingFlags.Instance; static Spiel S => Spiel.I; static NachtSpiegel W => NachtSpiegel.I;
  static void Leer() { foreach (var g in Gegner.Alle.ToArray()) if (g is not Endgegner && !g.Nebensache) Object.DestroyImmediate(g.gameObject); }
  static void Brenne(int i) => typeof(Schrein).GetMethod("Brenne", A).Invoke(S.hallen.schreine[i], new object[] { false });
  static Gegner Setz(string id, Vector3 p) => Gegner.Setze(Daten.I.Gegner(id), S.hallen.gitter.Schiebe(p, 1), null);
  static Spiegelkoenigin K => Spiegelkoenigin.Da; static void Ruf(string was, params object[] a) => typeof(Spiegelkoenigin).GetMethod(was, A).Invoke(K, a); static void Feld(string f, object w) => typeof(Spiegelkoenigin).GetField(f, A).SetValue(K, w);
  public static string Los(string klasse, string haus, int halle) { S.NeuerHeld("Probe", haus, klasse); S.held.erzaehlt = 99; S.held.Merke("mantel_gegeben"); S.held.halle = halle; while (S.held.stufe < 34) S.held.Erfahrung(S.held.EpNoetig); S.Betrete(); if (S.ui.Offen) S.ui.Schliesse(); return S.Ge.id; }
  public static string Hin(string was) { if (S.ui.Offen) S.ui.Schliesse(); var b = S.hallen.schreine[1].transform.position; var kr = W.kristalle.First(k => !k.o.arena); var m = S.hallen.raeume.First(r => r.art == Raumart.Mutter).Mitte; S.spieler.maxLeben = S.spieler.leben = 1e7f; switch (was) {
    case "banner": Leer(); S.Versetze(b + new Vector3(1.6f, 0, -3)); return "ok";
    case "brennt": Leer(); S.Versetze(b + new Vector3(1.6f, 0, -3)); Brenne(1); return "ok";
    case "kristall": Leer(); S.Versetze(kr.o.p + kr.Vorn * 3.2f); return "ok " + S.hallen.kristalle.Count;
    case "bild": Leer(); S.Versetze(kr.o.p + kr.Vorn * 4); W.Bitte(Netz.Nr, (int)NachtSpiegel.Was.Heraus, 1 + 4 * NachtSpiegel.Nummer("feuer")); return "ok";
    case "trupp": Leer(); S.Versetze(b + new Vector3(-1, 0, -4)); int i = 0; foreach (var id in new[] { "versunkener", "scherbenwerfer", "fadenruferin", "versunkener_s", "spiegelspinne", "spiegelspinne" }) Setz(id, b + Quaternion.Euler(0, -70 + i++ * 28, 0) * Vector3.forward * 4.2f); return "ok";
    case "gang": Leer(); S.Versetze(S.hallen.Vortor); return "ok";
    case "see": Leer(); for (int k = 1; k < 4; k++) if (!S.hallen.schreine[k].brennt) Brenne(k); S.Versetze(m - S.hallen.ringSeite * 4); return "ok";
    case "halt": Feld("pause", 999f); return "ok"; case "drei": Feld("pause", 99f); Ruf("Drei"); return "ok"; case "still": Feld("pause", 99f); Ruf("StillesWasser"); return "ok"; case "glas": Feld("pause", 99f); Ruf("DurchsGlas", 1); return "ok"; case "schlag": Feld("pause", 99f); Ruf("DeinSchlag", 1); return "ok";
    case "leib": K.leben = K.maxLeben * .6f; return "ok"; case "tot": K.Treffe(new Schlag { schaden = K.maxLeben * 3, von = S.spieler, roh = true }); return "ok"; } return "?"; }
}
