using System.Linq; using System.Reflection; using UnityEngine; using Nachtjahre;
/// Schlussfrage beim Zählmeister zu zweit: Lage() zeigt, was jeder gerade gefragt wird, Antworte(n) wählt.
public static class Seitenprobe {
  public static string Lage() { var s = Spiel.I; var b = Gegner.Alle.OfType<Endgegner>().FirstOrDefault(); var t = s.ui.GetType().GetFields(BindingFlags.NonPublic | BindingFlags.Instance).Where(f => f.FieldType.Name == "Label" && f.Name.ToLower().Contains("frag")).Select(f => f.Name + "=" + (f.GetValue(s.ui) as UnityEngine.UIElements.Label)?.text); return $"Haus {s.held.haus} fragt {s.ui.Fragt} offen {s.ui.Offen} [{string.Join("|", t)}] Boss {(b ? b.leben + " friedlich " + b.friedlich : "-")} sieg {s.Gesiegt} Taten {string.Join(",", s.held.taten.TakeLast(6))}"; }
  public static string Antworte(int n) { if (!Spiel.I.ui.Fragt) return "nichts gefragt"; Spiel.I.ui.Antworte(n); return "gewählt " + n; } }
