// Vergleicht die tiefen Hallen vor und nach einem Umzug der Hallennummern. lauf.sh Umzugsprobe Umzugsprobe.Stand '["abstieg",1]'  ·  lauf.sh Umzugsprobe Umzugsprobe.Alt '[]'
using System; using System.IO; using System.Linq; using UnityEngine; using Nachtjahre;
public static class Umzugsprobe
{
    /// Alles, woran man einen Unterschied merken würde: Karte, Stärke, Gegnerarten, Name, Licht.
    public static string Stand(string ort, int strecke)
    {
        var s = Spiel.I; var g = Array.Find(Daten.I.gebiete, x => x.id == ort); var f = g.GetType().GetField("ab"); int ab = f == null ? 0 : (int)f.GetValue(g); s.held.halle = g.von + strecke - ab; UnityEngine.Random.InitState(5); s.Betrete(4711 + strecke);
        uint h = 2166136261; for (int y = 0; y < 400; y++) for (int x = 0; x < 400; x++) h = (h ^ (s.hallen.gitter.Frei(x, y) ? 1u : 2u)) * 16777619;
        var l = UnityEngine.Object.FindObjectsByType<Gegner>(); return $"{s.held.Ort} | Karte {h:x8} | Gefahr {s.Gefahr} | Zahl {s.Gegnerzahl} | Leben {l.Sum(x => x.maxLeben):0} | Arten {string.Join(",", l.Select(x => x.d.id).Distinct().OrderBy(x => x))} | Himmel {RenderSettings.ambientSkyColor} Nebel {RenderSettings.fogEndDistance}";
    }
    /// Alte Spielstände (0.5: ab 15 endlos) im Speicher umziehen, einmal durch Akt IX gehen, zurückkommen. Nichts wird geschrieben.
    public static string Alt()
    {
        var a = new System.Collections.Generic.List<string>(); void Ja(bool g, string t) { if (!g) a.Add("FALSCH " + t); }
        foreach (int alt in new[] { 14, 15, 16, 22, 40 })
        {
            var h = new Held { ort = alt == 14 ? "fron" : "hallen", ortStrecke = alt == 14 ? 0 : alt - 15, halle = alt, tiefste = alt + 1, erzaehlt = alt }; h.sterne = new() { 0 }; h.Verschoben(); bool tief = alt > 15;
            Ja(h.Staerke == alt, $"{alt}: Stärke {h.Staerke}"); Ja(h.halle == (tief ? alt + 3 : alt), $"{alt}: Halle {h.halle}"); Ja(h.tiefste >= h.halle, $"{alt}: tiefste {h.tiefste}"); Ja(h.KannZurueck == tief, $"{alt}: Rückweg {h.KannZurueck}");
            var gleich = JsonUtility.FromJson<Held>(JsonUtility.ToJson(h)); gleich.ort = h.Gebiet.id; gleich.ortStrecke = h.Strecke; gleich.Verschoben(); Ja(gleich.halle == h.halle && gleich.KannZurueck == h.KannZurueck, $"{alt}: zweites Laden {gleich.halle}");
            if (!tief) { int n = h.halle; while (h.Gebiet.id != "abstieg") h.halle = h.Naechste(h.halle); Ja(h.halle == 19 && !h.KannZurueck, $"{alt}: neuer Weg endet in {h.halle}"); continue; }
            int da = h.halle; string ort = h.Ort; h.Zurueck(); Ja(h.halle == 16 && h.erzaehlt == 15 && !h.KannZurueck, $"{alt}: Rückkehr nach {h.halle}"); h = JsonUtility.FromJson<Held>(JsonUtility.ToJson(h)); h.halle = h.Naechste(h.halle); h.halle = h.Naechste(h.halle); Ja(h.halle == 18, $"{alt}: Akt IX {h.halle}"); h.halle = h.Naechste(h.halle); Ja(h.halle == da && h.Ort == ort && h.rueck == 0, $"{alt}: wieder in {h.halle}, {h.Ort}"); Ja(h.Naechste(h.halle) == da + 1, $"{alt}: danach");
        }
        return a.Count == 0 ? "alles richtig" : string.Join(" | ", a);
    }
}
