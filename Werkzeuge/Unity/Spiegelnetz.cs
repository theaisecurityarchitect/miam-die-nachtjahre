using System.Collections.Generic; using System.Linq; using System.Reflection; using UnityEngine; using Nachtjahre;
/// Die Halle der Spiegel und die Schlundpforte zu zweit: D=Spiegelnetz Werkzeuge/netz.sh w|g Spiegelnetz.Tu '["kristall"]' und Spiegelnetz.Lage '[]' (muss auf beiden Seiten gleich lauten)
public static class Spiegelnetz {
  const BindingFlags A = BindingFlags.NonPublic | BindingFlags.Public | BindingFlags.Instance; static Spiel S => Spiel.I; static NachtSpiegel W => NachtSpiegel.I; static Spiegelkoenigin K => Spiegelkoenigin.Da;
  static T F<T>(object o, string n) { var t = o.GetType(); FieldInfo f = null; while (t != null && (f = t.GetField(n, A)) == null) t = t.BaseType; return (T)f.GetValue(o); }
  public static string Lage() { var tat = string.Join(",", S.held.taten.Where(t => t.StartsWith("gerettet_"))); if (!W) return $"=> {S.Ge.id} H{S.held.halle} Szene {S.held.InSzene} Morniel {GameObject.FindObjectsByType<Figur>().Count(f => f.Kammer == "Morniel")} Abgang {Object.FindAnyObjectByType<Abgang>() != null} frei {PlayerPrefs.GetInt("vonunten-editor", 0)}";
    return $"=> heil {string.Join("", W.kristalle.Select(k => k.heil ? "1" : "0"))} | da {string.Join("", F<int[]>(W, "da"))} | mit {W.Gerettet} {tat} | tragen {string.Join(",", F<HashSet<int>>(W, "traegt").OrderBy(x => x))} Tuch {F<Dictionary<int, GameObject>>(W, "last").Count(x => x.Value)} | Bilder {string.Join(",", Gegner.Alle.Where(g => !g.tot && g.d.verhalten == "spiegel").Select(g => $"{g.d.element}:{(g.vorbild ? g.vorbild.held.klasse : "?")}").OrderBy(x => x))} | Kristallziele {Gegner.Alle.Count(g => g.Nebensache && !g.tot)} | Brennt {S.hallen.schreine.Count(x => x.brennt)} Tor {S.hallen.tor.Offen} | " + (K ? $"Königin {K.leben / K.maxLeben * 100:0}% Gesicht {W.Gesicht} {K.d.element} Gestalt {K.figur.Zu_sehen} Trug {F<List<Figur>>(K, "trug").Count(f => f && f.Zu_sehen)} liegt {F<Figur>(K, "liegt").Zu_sehen}" : "keine Königin") + $" | Leute {GameObject.FindObjectsByType<Figur>().Count(f => f.Kammer is "HeerNarendur" or "HeerSornion" && f.gameObject.activeInHierarchy && !f.name.StartsWith("Schnittpuppe"))}"; }
  static void Hin(Vector3 p) { S.spieler.transform.position = S.hallen.gitter.Schiebe(p, .5f); S.spieler.maxLeben = S.spieler.leben = 1e6f; }
  static NachtSpiegel.Kristall Kr => W.kristalle.First(k => !k.o.arena && S.hallen.gitter.Frei(k.o.p + k.Vorn * 5) && S.hallen.gitter.Sicht(k.o.p + k.Vorn * 1.8f, k.o.p + k.Vorn * 5));
  static void Ruf(string was, params object[] a) => typeof(Spiegelkoenigin).GetMethod(was, A).Invoke(K, a);
  public static string Tu(string was) { using var _ = Funk.In(Funk.Kreis.Held); if (S.ui.Offen && !S.ui.Fragt) S.ui.Schliesse(); int z = was[^1] - '0'; string w = z is >= 0 and <= 9 ? was[..^1] : was; switch (w) {
    case "banner": Hin(S.hallen.schreine[z].transform.position + Vector3.back * 2.2f); break;
    case "zuende": Hin(S.hallen.schreine[z].transform.position + Vector3.back * 2.2f); S.hallen.schreine[z].Nutze(S.spieler); break;
    case "kristall": Hin(Kr.o.p + Kr.Vorn * 5); break;
    case "wirke": { S.spieler.maxKraft = S.spieler.kraft = 999; var f = S.held.Klasse.Alle.First(x => !x.IstGrund && !x.nebenbei && Umriss.Form(x.art) is 0 or 1 or 2 && S.spieler.Kann(x)); return $"{f.id} {S.spieler.Wirke(f, Kr.o.p)} Form {Umriss.Form(f.art)}"; }
    case "brich": { var g = Gegner.Alle.Where(x => x.Nebensache && !x.tot && (x.transform.position - S.spieler.transform.position).sqrMagnitude < 90).OrderBy(x => (x.transform.position - S.spieler.transform.position).sqrMagnitude).FirstOrDefault(); if (!g) return "kein Kristall"; g.Treffe(new Schlag { schaden = 1e7f, von = S.spieler }); break; }
    case "zumtor": S.spieler.transform.position = S.hallen.raeume.First(r => r.art == Raumart.Mutter).Mitte - S.hallen.ringSeite * 5; S.spieler.maxLeben = S.spieler.leben = 1e6f; break;
    case "ruhe": typeof(Gegner).GetField("pause", A).SetValue(K, 99f); break;
    case "drei": Ruf("Drei"); break; case "still": Ruf("StillesWasser"); break;
    case "gesicht": W.Sage(NachtSpiegel.Was.Gesicht, z); break;
    case "frage": { var b = Object.FindObjectsByType<Begegnung>().FirstOrDefault(x => x.Nutzbar); if (!b) return "keine"; Hin(b.transform.position + Vector3.back); b.Nutze(S.spieler); break; }
    case "antwort": if (!S.ui.Fragt) return "fragt nicht"; S.ui.Antworte(z); break;
    case "schlag": K.Treffe(new Schlag { schaden = K.maxLeben * 2, element = "licht", von = S.spieler }); break;
    case "leer": foreach (var g in Gegner.Alle.ToArray()) if (g is not Endgegner && !g.Nebensache) g.Treffe(new Schlag { schaden = 1e7f, von = S.spieler }); break;
    case "weiter": { var a = Object.FindAnyObjectByType<Abgang>(); if (!a) return "kein Abgang"; a.Nutze(S.spieler); break; }
    default: return "?"; }
    return "gut"; }
}
