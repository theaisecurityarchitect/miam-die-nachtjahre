using System.Collections; using System.Linq; using System.Reflection; using UnityEngine; using Nachtjahre;
/// Stellt den Helden an Luken und Pflöcke, wie ein Spieler es täte: Handprobe.An(nr) -> Lage; Handprobe.Lage()
public static class Handprobe {
  const BindingFlags F = BindingFlags.NonPublic | BindingFlags.Public | BindingFlags.Instance; static object L(object o, string n) => o.GetType().GetField(n, F).GetValue(o);
  static Glutwerk W => Spiel.I.hallen.werk;
  static System.Collections.Generic.List<Vector3> Orte() { var a = new System.Collections.Generic.List<Vector3>(); foreach (var l in (IEnumerable)L(W, "luken")) a.Add((Vector3)L(l, "p")); foreach (var r in (IEnumerable)L(W, "reihen")) foreach (var p in (IEnumerable)L(r, "pf")) a.Add((Vector3)L(p, "p")); return a; }
  public static string Leere() { foreach (var g in Gegner.Alle.ToArray()) if (!(g is Endgegner)) g.Treffe(new Schlag { schaden = 1e8f, von = Spiel.I.spieler }); return Lage(); }
  public static string An(int nr) { var o = Orte(); if (nr >= o.Count) return "nur " + o.Count; var p = Spiel.I.hallen.gitter.Schiebe(o[nr] + new Vector3(.9f, 0, 0), .4f); Spiel.I.spieler.transform.position = p; Spiel.I.spieler.Ruhe(); return $"{nr}/{o.Count} {o[nr]:0.0} {Lage()}"; }
  public static string Lage() { var s = Spiel.I; return $"offen {W.Offen} frei {W.Frei} Stufe {W.Stufe} Hitze {s.Hitze:0} Leben {s.spieler.leben:0} fragt {s.ui.Fragt}"; } }
