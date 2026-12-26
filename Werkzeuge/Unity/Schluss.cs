using System.Linq; using UnityEngine; using Nachtjahre;
/// Springt an das Ende eines Bosskampfs: Schluss.Los(haus, klasse, stufe, halle) stellt die Kammer her, Schluss.Schlage() bringt den Endgegner auf null.
public static class Schluss {
  public static string Schlage() { var e = Object.FindAnyObjectByType<Endgegner>(); if (!e) return "kein Endgegner"; Spiel.I.spieler.leben = Spiel.I.spieler.maxLeben; e.Treffe(new Schlag { schaden = 99999, von = Spiel.I.spieler }); return e.leben + ""; }
  public static string Lage() { var s = Spiel.I; var e = Object.FindAnyObjectByType<Endgegner>(); return $"Endgegner {(e ? e.leben.ToString("0") : "weg")} Leben {s.spieler.leben:0} Halle {s.held.halle} Gegner {Gegner.Alle.Count} Zeit {s.laufzeit:0}"; }
}
