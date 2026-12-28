using System.Collections.Generic; using System.Linq; using System.Reflection; using UnityEngine; using Nachtjahre;
/// Ungwemar zu zweit: D=Ungwemarnetz Werkzeuge/netz.sh w|g Ungwemarnetz.Tu '["loesche1"]' und Ungwemarnetz.Lage '[]' (muss auf beiden Seiten gleich lauten)
public static class Ungwemarnetz {
  const BindingFlags A = BindingFlags.NonPublic | BindingFlags.Public | BindingFlags.Instance; static Spiel S => Spiel.I; static NachtUngwemar W => NachtUngwemar.I; static Hallen H => S.hallen;
  public static string Lage() { var b = Gegner.Alle.OfType<Endgegner>().FirstOrDefault(x => !x.tot);
    return "=> Laternen " + string.Join("", H.schreine.Skip(1).Select(x => x.brennt ? "aus " : "an ")) + $"Straße {H.laternen.Count(x => x.aus.activeSelf)}/{H.laternen.Count} dunkel | Augen {W.Blicke.Count()} davon gefunden {W.Blicke.Count(x => x.g && x.g.Ahnungslos)} | Glocken {string.Join("", H.glocken.Select(x => x.gelaeutet ? 1 : 0))} | Tor {H.tor.Offen} | Uhren {string.Join("", W.Uhren.Select(x => x.An ? 1 : 0))} Tempo {W.Tempo:0} singt {W.Singt} | Tempel {GameObject.Find("Tempel im Nichts") != null} | {(b ? $"{b.Name} {b.leben / b.maxLeben * 100:0}% friedlich {b.friedlich} Arme {b.GetComponentsInChildren<Seidenarme>().Length}" : "kein Endgegner")} | H{S.held.halle} Taten {string.Join(",", new[] { "achte_gefragt", "achte_weg", "rat3065_gehoert" }.Where(S.held.Tat))}"; }
  /// Was nur diese Seite angeht: wie müde der eigene Held ist und ob er schläft.
  public static string Ich() => $"müde {W.Muede:0.00} wankt {S.spieler.wankT:0.0} ep {S.held.ep}";
  static void Hin(Vector3 p) { S.spieler.transform.position = H.gitter.Schiebe(p, .5f); S.spieler.maxLeben = S.spieler.leben = 1e6f; }
  public static string Tu(string was) { if (S.ui.Offen && !S.ui.Fragt) S.ui.Schliesse(); int z = was[^1] - '0'; string w = z is >= 0 and <= 9 ? was[..^1] : was; switch (w) {
    case "loesche": Hin(H.schreine[z].transform.position + Vector3.back * 2); H.schreine[z].Nutze(S.spieler); break;
    case "raum": Hin(H.raeume[z].Mitte); break;
    case "start": Hin(H.start); break;
    case "alarm": W.Alarm(H.raeume[z], H.raeume[z].Mitte); break; // nur beim Wirt
    case "laeute": W.Laeute(H.glocken[z]); break; // nur beim Wirt
    case "zumtor": S.spieler.transform.position = H.raeume.First(r => r.art == Raumart.Mutter).Mitte - H.ringSeite * 5; S.spieler.maxLeben = S.spieler.leben = 1e6f; break;
    case "uhr": Hin(W.Uhren[z].transform.position + (H.becken - W.Uhren[z].transform.position).normalized * 1.3f); break;
    case "muede": typeof(NachtUngwemar).GetProperty("Muede").SetValue(W, .999f); break;
    case "strophe": W.Strophe(8); break; // nur beim Wirt
    case "zuihm": { var k = Kaempe.Alle.FirstOrDefault(x => x != S.spieler); if (!k) return "allein"; Hin(k.transform.position + Vector3.right * 1.4f); break; }
    case "frage": { var b = Object.FindObjectsByType<Begegnung>().FirstOrDefault(x => x.Nutzbar); if (!b) return "keine"; Hin(b.transform.position + Vector3.back); b.Nutze(S.spieler); break; }
    case "antwort": if (!S.ui.Fragt) return "fragt nicht"; S.ui.Antworte(z); break;
    case "schlag": { var b = Gegner.Alle.OfType<Endgegner>().FirstOrDefault(); if (!b) return "keiner"; using var _k = Funk.In(Funk.Kreis.Held); b.Treffe(new Schlag { schaden = b.maxLeben * 2, element = "licht", von = S.spieler }); break; }
    case "leer": foreach (var g in Gegner.Alle.ToArray()) if (g is not Endgegner) g.Treffe(new Schlag { schaden = 1e7f, von = S.spieler }); break;
    default: return "?"; }
    return "gut"; }
}
