using System.Collections.Generic; using System.Linq; using System.Reflection; using UnityEngine; using Nachtjahre;
/// Nandemar zu zweit: D=Nachtnetz Werkzeuge/netz.sh w|g Nachtnetz.Tu '["holz"]' und Nachtnetz.Lage '[]' (muss auf beiden Seiten gleich lauten)
public static class Nachtnetz {
  const BindingFlags A = BindingFlags.NonPublic | BindingFlags.Public | BindingFlags.Instance; static Spiel S => Spiel.I; static NachtNandemar W => NachtNandemar.I;
  static T F<T>(string n) => (T)typeof(NachtNandemar).GetField(n, A).GetValue(W);
  public static string Lage() { var b = Gegner.Alle.OfType<Endgegner>().FirstOrDefault(x => !x.tot);
    return "=> Feuer " + string.Join(" ", W.feuer.Select(f => (f.Brennt ? "an" : "aus") + (f.s && f.Brennt ? ((int)Mathf.Round(f.vorrat / 10) * 10).ToString() : ""))) + $" | trägt {string.Join(",", F<HashSet<int>>("traegt").OrderBy(x => x))} Bündel {F<Dictionary<int, GameObject>>("buendel").Count(x => x.Value)} | Stöße {string.Join("", Object.FindObjectsByType<Holzstoss>().OrderBy(x => x.Nr).Select(x => x.Zahl))} | Zonen {W.Zonenzahl} | Ring {W.Brennend} vorbei {W.Vorbei} Tor {S.hallen.tor.Offen} | Reiter {Gegner.Alle.Count(x => x.d.id == "netzreiter" && !x.tot)} Reitspinnen {Gegner.Alle.Count(x => x.d.id == "reitspinne" && !x.tot)} | {(b ? $"{b.Name} {b.leben / b.maxLeben * 100:0}% friedlich {b.friedlich}" : "kein Endgegner")} | Lómacil {GameObject.Find("Lómacil auf der Mauer") != null} | H{S.held.halle} Taten {string.Join(",", new[] { "wissen_gesagt", "wissen_still", "klopfen_auf", "klopfen_zu" }.Where(S.held.Tat))} frage {S.ui.Fragt}"; }
  static void Hin(Vector3 p) { S.spieler.transform.position = S.hallen.gitter.Schiebe(p, .5f); S.spieler.maxLeben = S.spieler.leben = 1e6f; }
  public static string Tu(string was) { if (S.ui.Offen && !S.ui.Fragt) S.ui.Schliesse(); int z = was[^1] - '0'; string w = z is >= 0 and <= 9 ? was[..^1] : was; switch (w) {
    case "zuende": Hin(W.feuer[z].p + Vector3.back * 2); W.feuer[z].s.Nutze(S.spieler); break;
    case "holz": { var q = Object.FindObjectsByType<Holzstoss>().First(x => x.Nr == z); Hin(q.transform.position + Vector3.back); q.Nutze(S.spieler); break; }
    case "feuer": Hin(W.feuer[z].p + Vector3.back * 2); break;
    case "webe": W.Webe(W.feuer[z].p, Vector3.right); break;
    case "reisse": for (int k = 0; k < 5; k++) { int n = k; S.Spaeter(.6f * k, () => { var zo = ((System.Collections.IList)typeof(Nachtwerk).GetField("zonen", A).GetValue(W)); if (zo.Count == 0) return; var m = (Vector3)zo[0].GetType().GetProperty("Ort").GetValue(zo[0]); Nachtwerk.Reisse(m + (n == 4 ? Vector3.zero : Quaternion.Euler(0, n * 90, 0) * Vector3.forward * 3), "licht"); }); } break;
    case "zumtor": S.spieler.transform.position = S.hallen.raeume.First(r => r.art == Raumart.Mutter).Mitte - S.hallen.ringSeite * 5; S.spieler.maxLeben = S.spieler.leben = 1e6f; break;
    case "korbaus": W.Setze(W.Koerbe.ElementAt(z), false); break;
    case "korb": Hin(W.Koerbe.ElementAt(z).p + Vector3.back * 1.3f); break;
    case "reiter": { var g = Gegner.Setze(Daten.I.Gegner("netzreiter"), S.hallen.gitter.Schiebe(S.spieler.transform.position + Vector3.right * 4, 1), null); g.Wecke(); break; }
    case "faelle": foreach (var g in Gegner.Alle.ToArray()) if (g is not Endgegner && (g.transform.position - S.spieler.transform.position).magnitude < 9) g.Treffe(new Schlag { schaden = 1e7f, von = S.spieler }); break;
    case "frage": { var b = Object.FindObjectsByType<Begegnung>().FirstOrDefault(x => x.Nutzbar); if (!b) return "keine"; Hin(b.transform.position + Vector3.back); b.Nutze(S.spieler); break; }
    case "antwort": if (!S.ui.Fragt) return "fragt nicht"; S.ui.Antworte(z); break;
    case "schlag": { var b = Gegner.Alle.OfType<Endgegner>().FirstOrDefault(); if (!b) return "keiner"; b.Treffe(new Schlag { schaden = b.maxLeben * 2, element = "licht", von = S.spieler }); break; }
    case "leer": foreach (var g in Gegner.Alle.ToArray()) if (g is not Endgegner) g.Treffe(new Schlag { schaden = 1e7f, von = S.spieler }); break;
    default: return "?"; }
    return "gut"; }
}
