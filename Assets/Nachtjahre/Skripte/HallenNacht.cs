using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Nachtjahre
{
    /// Was die Räume von Akt IX zusätzlich haben. In Nandemar: Holzstöße in den Höfen, ein leeres Becken mit vier Feuerkörben, draußen der Ring.
    /// Bis der eigene Bausatz (E_) da ist, stehen hier die Teile des Tempels. Welcher Grundriss gilt, sagt darum der Plan und nicht die Vorsilbe.
    public partial class Hallen
    {
        string plan = ""; bool Nandemar => plan == "nandemar"; bool Dorf => Tempel || Nandemar || Netzstadt; public readonly List<Vector3> holz = new(), koerbe = new(), ring = new(); public Vector3 becken;

        void Nachtjahre_()
        {
            if (Pforte) { Schnee(); return; }
            if (Spiegel) { Spiegelhalle(); return; }
            if (Netzstadt) { Stadtteile(); return; } if (!Nandemar) return; var m = raeume.First(r => r.art == Raumart.Mutter); var hoefe = raeume.Where(r => r.art is Raumart.Kampf or Raumart.Schatz).OrderBy(r => r.tiefe).Concat(raeume.Where(r => r.art == Raumart.Schrein)).ToList();
            foreach (var r in hoefe) { if (holz.Count >= 6 || r.art == Raumart.Schrein && holz.Count >= 4) break; if (!Fleck(r, 3, 1.1f, p => (p - r.Mitte).magnitude > 3.2f || r.art != Raumart.Schrein, out var o)) continue; holz.Add(o); Sperre(o, .7f); }
            Ringplaetze();
        }
        // ------------------------------------------------------------ Die Halle der Spiegel
        bool Spiegel => plan == "spiegel"; public class Kristallort { public Vector3 p; public float gier; public Raum raum; public bool arena; }
        /// Erst die in den Räumen, zuletzt die acht am See. public, weil NachtSpiegel sie lebendig macht.
        public readonly List<Kristallort> kristalle = new();
        /// Vor dem Tor, noch im Gang. Hier wartet, wer nicht mit hineingeht.
        public Vector3 Vortor { get { var (p, d) = tueren[raeume.First(r => r.art == Raumart.Mutter)]; return (d.x == 0 ? new Vector3(p.x * 2 + 2, 0, p.y * 2) : new Vector3(p.x * 2, 0, p.y * 2 + 2)) - new Vector3(d.x, 0, d.y) * 3.4f; } }
        public Vector3 Torseite { get { var d = tueren[raeume.First(r => r.art == Raumart.Mutter)].d; return new Vector3(Mathf.Abs(d.y), 0, Mathf.Abs(d.x)); } }
        void Spiegelhalle()
        {
            // Der Weg ist mit den Bannern beider Häuser gesteckt. Je tiefer, desto öfter liegt eines im Wasser.
            int nr = 0; foreach (var (r, (p, d)) in tueren)
            {
                var q = d.x == 0 ? new Vector3(p.x * 2 + 2, 0, p.y * 2) : new Vector3(p.x * 2, 0, p.y * 2 + 2); var hin = new Vector3(d.x, 0, d.y); var quer = Vector3.Cross(Vector3.up, hin); bool nass = z.NextDouble() < (r.tiefe - 1) * .22; string haus = nr++ % 2 == 0 ? "BannerNarendur" : "BannerSornion"; float s = z.Next(2) == 0 ? 1 : -1;
                if (nass) { Teil(haus + "Wasser", q - hin * 2.6f + quer * s * 2.4f + Vector3.up * .035f, z.Next(360)); continue; } foreach (float k in new[] { s, -s }) { var o = q - hin * .75f + quer * k * 3.1f; if (!Leer(o, .4f)) continue; Teil(haus, o, d.x == 0 ? 0 : 90); Sperre(o, .3f); break; }
            }
            var orte = new List<Kristallort>(); foreach (var r in raeume.Where(r => r.art is Raumart.Kampf or Raumart.Schatz).OrderBy(r => r.art == Raumart.Schatz ? 0 : 1).ThenByDescending(r => r.r.width * r.r.height).Take(4)) { int n = r.r.width * r.r.height > 60 ? 3 : 2; for (int i = 0; i < n; i++) { if (!Fleck(r, 2.6f, 1.3f, p => orte.All(o => (o.p - p).sqrMagnitude > 20), out var o)) continue; orte.Add(new Kristallort { p = o, gier = 45 + z.Next(-25, 26), raum = r }); Sperre(o, 1); } }
            // Ein kühler Schein je Raum, von irgendwo oben. Er liegt als Lichtpunkt im Wasser und zeichnet die Kanten nach.
            foreach (var r in raeume.Where(r => r.art != Raumart.Mutter)) { var o = r.Mitte + new Vector3(r.r.width * .35f, 5.2f, -r.r.height * .30f); Licht(o, new Color(.50f, .72f, 1f), 26, 15); }
            orte.AddRange(kristalle); kristalle.Clear(); kristalle.AddRange(orte);
        }
        /// Ein runder See, acht stehende Kristalle am Rand, alle sehen zur Mitte.
        void Spiegelsee(Raum r, Vector3 m)
        {
            foreach (float w in new[] { 38f, 75f, 112f, 150f, -38f, -75f, -112f, -150f }) { var v = Quaternion.Euler(0, w, 0) * ringSeite; var p = m + v * 11.2f; kristalle.Add(new Kristallort { p = p, gier = Quaternion.LookRotation(v).eulerAngles.y, raum = r, arena = true }); Sperre(p, 1); schwellen.Add(new RectInt((int)(p.x / 2) - 1, (int)(p.z / 2) - 1, 2, 2)); }
        }
        void Seelicht(Vector3 m) { var quer = Vector3.Cross(Vector3.up, ringSeite); Licht(m + Vector3.up * 6.5f, new Color(.56f, .76f, 1f), 24, 18); foreach (int s in new[] { -1, 1 }) Licht(m + quer * s * 7.5f + Vector3.up * 3.6f, new Color(.42f, .66f, 1f), 18, 14); Licht(m + ringSeite * 9 + Vector3.up * 3.4f, new Color(.66f, .84f, 1f), 20, 13); }
        /// Eine Lampe, die das Heer stehen ließ. Sie brennt noch, aber nicht mehr lange.
        void Lichtstuetze(Vector3 p) { Teil("Lichtstuetze", p, z.Next(360)); Sperre(p, .3f); Licht(p + Vector3.up * 1.9f, new Color(1f, .74f, .46f), 20, 9); }

        // ------------------------------------------------------------ Nandemar
        /// Eine Schale, an der seit zwölf Jahren niemand mehr war. Über den meisten hängt ein Netz.
        void Kalt(Vector3 p) { bool eigen = Hat("SchaleKalt"); int g = z.Next(360); Teil(eigen ? "SchaleKalt" : "Feuerbecken", p, g); if (eigen && z.Next(4) > 0) Teil("Schalennetz", p, g); Sperre(p, .4f); }
        /// Vier Körbe über Kreuz, das Becken in der Mitte ist kalt.
        void Tempelhof(Raum r, Vector3 m)
        {
            becken = m; if (Hat("BeckenLeer")) Teil("BeckenLeer", m, 0); else if (Hat("Becken")) Teil("Becken", m, 0); Sperre(m, 2.3f); if (Hat("Rinne")) for (int k = 0; k < 8; k++) for (int i = 0; i < 5; i++) Teil("Rinne", m + Quaternion.Euler(0, k * 45, 0) * Vector3.forward * (3.3f + i * 2) + Vector3.up * .012f, k * 45); for (int k = 0; k < 4; k++) { var p = m + Quaternion.Euler(0, 45 + k * 90, 0) * Vector3.forward * 8.2f; koerbe.Add(p); Teil(Hat("Feuerkorb") ? "Feuerkorb" : "Feuerbecken", p, k * 90); Sperre(p, .5f); schwellen.Add(new RectInt((int)(p.x / 2) - 1, (int)(p.z / 2) - 1, 2, 2)); }
        }
        /// Rund um das Dorf, dort wo man über die Mauern sieht, nie im Weg eines Raumes.
        void Ringplaetze()
        {
            var ab = new int[N, N]; var q = new Queue<Vector2Int>(); for (int x = 0; x < N; x++) for (int y = 0; y < N; y++) { ab[x, y] = boden[x, y] ? 0 : 99; if (boden[x, y]) q.Enqueue(new Vector2Int(x, y)); }
            while (q.Count > 0) { var c = q.Dequeue(); int d = ab[c.x, c.y] + 1; if (d > 5) continue; foreach (var s in new[] { Vector2Int.up, Vector2Int.down, Vector2Int.left, Vector2Int.right }) { var n = c + s; if (n.x < 0 || n.y < 0 || n.x >= N || n.y >= N || ab[n.x, n.y] <= d) continue; ab[n.x, n.y] = d; q.Enqueue(n); } }
            for (int x = 0; x < N; x++) for (int y = 0; y < N; y++) if (ab[x, y] is 4 or 5 && (x + y * 2) % 3 == 0) { var p = Zelle(x, y) + new Vector3((float)z.NextDouble() - .5f, 0, (float)z.NextDouble() - .5f); if (haeuser.Exists(o => (o - p).sqrMagnitude < 16)) continue; ring.Add(p); if (Hat("Feuerstoss") && ring.Count % 2 == 0) Teil("Feuerstoss", p + Vector3.down * .6f, z.Next(360)); }
        }
    }
}
