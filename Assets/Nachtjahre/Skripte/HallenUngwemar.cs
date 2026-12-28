using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using UnityEngine;

namespace Nachtjahre
{
    /// Ungwemar, die Stadt im Netz: Zwischen den Vierteln hängen Brücken über dem Nichts, an den Wegen stehen Pilzlaternen, zuletzt kommt der Schlafsaal mit leeren Wiegen.
    public partial class Hallen
    {
        bool Netzstadt => plan == "ungwemar"; public static readonly Color Pilz = new(.42f, 1f, .60f), Nachtlicht = new(.62f, .42f, 1f);
        /// Eine Straßenlaterne gibt es zweimal, brennend und gelöscht. Sichtbar ist immer nur eine.
        public class Strassenlaterne { public Vector3 p; public GameObject an, aus; }
        public class Netzglocke { public Vector3 p; public Raum raum; public Transform bild; public bool gelaeutet; }
        public readonly List<Strassenlaterne> laternen = new(); public readonly List<Netzglocke> glocken = new(); public readonly List<(Vector3 p, Quaternion q)> uhren = new(); public readonly List<Transform> wiegen = new(); public Transform wappentuer;

        // ------------------------------------------------------------ Viertel
        /// Zu welcher der drei Laternen ein Ort gehört: 0 bis 2. Zuflucht und Schlafsaal gehören zu keiner.
        public int Viertel(Raum r) { if (r == null || r.art is Raumart.Zuflucht or Raumart.Mutter) return -1; int b = -1; float best = float.MaxValue; for (int i = 1; i < schreine.Count; i++) { float ab = (schreine[i].transform.position - r.Mitte).sqrMagnitude; if (ab < best) { best = ab; b = i - 1; } } return b; }
        /// Der Raum an dieser Stelle, auf einer Brücke der nächste.
        public Raum RaumNahe(Vector3 p) { if (RaumBei(p) is { } da) return da; Raum n = null; float best = float.MaxValue; foreach (var r in raeume) { float x = Mathf.Max(r.r.xMin * 2 - p.x, 0, p.x - r.r.xMax * 2), y = Mathf.Max(r.r.yMin * 2 - p.z, 0, p.z - r.r.yMax * 2), ab = x * x + y * y; if (ab < best) { best = ab; n = r; } } return n; }

        // ------------------------------------------------------------ Brücken
        /// Ein Feld im Gang. Statt Boden und Wänden hängt dort eine Brücke, vier Meter breit, aus Stücken von zwei Metern.
        bool Steg(int x, int y)
        {
            var c = new Vector2Int(x, y); foreach (var r in raeume) if (r.r.Contains(c)) return false; foreach (var s in schwellen) { if (!s.Contains(c)) continue; if (s.width == 2) { if (x == s.x) Teil("Bruecke", new Vector3(x * 2 + 2, 0, y * 2 + 1), 0); } else if (y == s.y) Teil("Bruecke", new Vector3(x * 2 + 1, 0, y * 2 + 2), 90); return true; } return false;
        }
        /// Alle Brücken: Mitte, Laufrichtung, und welche beiden Räume sie verbinden. Der Gang zu raeume[i + 1] steht in schwellen[i].
        public IEnumerable<(Vector3 m, Vector3 r, Raum von, Raum nach)> Bruecken() { for (int i = 0; i + 1 < raeume.Count; i++) { var s = schwellen[i]; yield return (new Vector3(s.center.x * 2, 0, s.center.y * 2), s.width == 2 ? Vector3.forward : Vector3.right, raeume[i + 1].von, raeume[i + 1]); } }
        /// Wo man in diesen Raum hineinkommt, zwei Schritt hinter jeder Brücke.
        public List<Vector3> Eingaenge(Raum r)
        {
            var l = new List<Vector3>(); for (int i = 0; i + 1 < raeume.Count; i++) { if (raeume[i + 1] != r && raeume[i + 1].von != r) continue; var s = schwellen[i]; var m = new Vector3(s.center.x * 2, 0, s.center.y * 2); var d = (s.width == 2 ? Vector3.forward * s.height : Vector3.right * s.width) - (s.width == 2 ? Vector3.forward : Vector3.right) * 1.6f; foreach (var p in new[] { m + d, m - d }) if (RaumBei(p) == r) l.Add(p); } return l;
        }
        /// Weit und breit kein Boden.
        public bool Nichts(Vector3 p, int zellen) { int cx = Mathf.FloorToInt(p.x / 2), cy = Mathf.FloorToInt(p.z / 2); for (int x = -zellen; x <= zellen; x++) for (int y = -zellen; y <= zellen; y++) if (B(cx + x, cy + y)) return false; return true; }

        // ------------------------------------------------------------ Licht
        void Pilzlampe(Vector3 p, float stark)
        {
            int g = z.Next(4) * 90; var f = z.Next(2) == 0 ? Nachtlicht : Pilz; Sperre(p, .4f); if (!Hat("Laterne") || !Hat("LaterneAus")) { Teil("Feuerbecken", p, g); Licht(p + Vector3.up * 1.6f, f, 38 * stark, 12); return; }
            var l = new Strassenlaterne { p = p, an = Bestand.Stelle(N_("Laterne"), p, g, transform), aus = Bestand.Stelle(N_("LaterneAus"), p, g, transform) }; l.aus.SetActive(false); laternen.Add(l); Licht(p + Vector3.up * 2.13f + Quaternion.Euler(0, g, 0) * Vector3.back * .46f, f, 38 * stark, 12);
        }
        void Saallicht(Vector3 m, int x0, int x1, int y0, int y1)
        {
            foreach (var (a, b) in new[] { (x0 + 1, y1), (x1, y0 + 1), (x1, y1) }) { var p = Zelle(a, b); if (!Platz(p, .5f)) continue; Teil("Feuerbecken", p, z.Next(360)); Sperre(p, .4f); Licht(p + Vector3.up * 1.9f, a == x1 && b == y1 ? Nachtlicht : Pilz, 46, 13); }
            Licht(m + ringSeite * 9 + Vector3.up * 3.4f, new Color(.80f, .72f, 1f), 46, 14); Licht(m + Vector3.up * 5.5f, new Color(.56f, .50f, 1f), 48, 20);
        }

        // ------------------------------------------------------------ Der Schlafsaal
        /// Vier Spieluhren an den Seiten, dazwischen Wiegen an ihren Fäden. In keiner liegt jemand.
        void Schlafsaal(Raum r, Vector3 m)
        {
            var quer = Vector3.Cross(Vector3.up, ringSeite); for (int s = -1; s < 2; s += 2) for (int k = -1; k < 2; k += 2) { var p = m + quer * (s * 11.4f) + ringSeite * (k * 5); uhren.Add((p, Quaternion.LookRotation(quer * s))); schwellen.Add(new RectInt(Mathf.FloorToInt(p.x / 2) - 1, Mathf.FloorToInt(p.z / 2) - 1, 2, 2)); }
            foreach (float a in new[] { -9.6f, -7.6f, -2.1f, 0, 2.1f, 7.6f }) for (int s = -1; s < 2; s += 2) { var p = m + quer * (s * 12.3f) + ringSeite * a; if (!Leer(p, .6f)) continue; Sperre(p, .5f); wiegen.Add(Bestand.Stelle(N_("Wiege"), p, Quaternion.LookRotation(quer * -s).eulerAngles.y + z.Next(-9, 10), transform).transform); }
        }

        // ------------------------------------------------------------ Glocken und Tür
        void Stadtteile()
        {
            // je Viertel höchstens eine Glocke, zuerst in den tieferen Räumen
            var hat = new HashSet<int>(); foreach (var r in raeume.Where(r => r.art is Raumart.Kampf or Raumart.Schatz).OrderByDescending(r => r.tiefe)) { if (hat.Contains(Viertel(r)) || !Fleck(r, 3.2f, 1.6f, p => (p - r.Mitte).magnitude > 2.5f, out var o)) continue; hat.Add(Viertel(r)); Sperre(o, .9f); glocken.Add(new Netzglocke { p = o, raum = r, bild = Bestand.Stelle(N_("Glocke"), o, z.Next(2) * 90, transform).transform }); }
            // die Tür mit dem Wappen: eine Nische, die man früh sieht
            string nische = N_("WandNische"), glatt = N_("WandA"); var zuflucht = raeume[0].Mitte; float best = float.MaxValue; Matrix4x4 wo = default; foreach (var (teil, bild) in bau) { if (teil != nische && teil != glatt) continue; Vector3 p = bild.GetColumn(3); var r = RaumBei(p + bild.rotation * Vector3.back * .8f); if (r == null || r.art is Raumart.Zuflucht or Raumart.Mutter) continue; float ab = (p - zuflucht).sqrMagnitude + (teil == nische ? 0 : 1e5f); if (ab < best) { best = ab; wo = bild; } }
            if (best == float.MaxValue || !Hat("Tuerwappen")) return; var t = new GameObject("Tür mit Wappen").transform; t.SetParent(transform, false); t.localPosition = (Vector3)wo.GetColumn(3) + wo.rotation * new Vector3(0, 3.08f, -.17f); t.localRotation = wo.rotation; t.localScale = Vector3.one * 1.35f; Bestand.Stelle(N_("Tuerwappen"), Vector3.zero, 0, t); wappentuer = t;
        }
    }

    /// Macht aus dem Pfad eines Hauswappens (M L C Z O, Feld 100 × 100) ein flaches Netz aus Bändern, das man an eine Wand hängen kann. Schauseite −Z.
    public static class Wappennetz
    {
        const string Spinne = "O 50 -10 6 O 50 -25 9 M 45 -12 L 30 -22 L 22 -6 M 55 -12 L 70 -22 L 78 -6 M 44 -9 L 28 -12 L 24 2 M 56 -9 L 72 -12 L 76 2 M 45 -15 L 32 -32 L 22 -30 M 55 -15 L 68 -32 L 78 -30 M 46 -17 L 38 -38 L 28 -44 M 54 -17 L 62 -38 L 72 -44";
        /// Das Zeichen in der zweiten Farbe des Hauses, darüber die Spinne aus Seide. groesse: Kante des Feldes in Metern.
        public static void Haenge(Transform an, Haus h, float groesse) { Stelle(an, "Zeichen", Netz(h.wappen, groesse, 5.5f), Daten.Farbe(h.farbe2) * .55f); Stelle(an, "Spinne", Netz(Spinne, groesse, 3.4f), new Color(.72f, .70f, .84f)); }
        static void Stelle(Transform an, string name, Mesh m, Color f) { var o = new GameObject(name); o.transform.SetParent(an, false); o.transform.localPosition = new Vector3(0, 0, -.058f); o.AddComponent<MeshFilter>().sharedMesh = m; var r = o.AddComponent<MeshRenderer>(); r.sharedMaterial = Bestand.I.geist; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; var b = new MaterialPropertyBlock(); f.a = 1; b.SetColor("_BaseColor", f); r.SetPropertyBlock(b); o.AddComponent<Eigentum>().netz = m; }
        /// Gibt das Netz frei, wenn die Halle geht.
        class Eigentum : MonoBehaviour { public Mesh netz; void OnDestroy() => Destroy(netz); }
        public static List<List<Vector2>> Linien(string pfad)
        {
            var alle = new List<List<Vector2>>(); List<Vector2> l = null; var k = pfad.Split(' ', System.StringSplitOptions.RemoveEmptyEntries); int i = 0; float Z() => float.Parse(k[i++], CultureInfo.InvariantCulture); Vector2 P() { float x = Z(), y = Z(); return new Vector2(x, y); }
            while (i < k.Length) switch (k[i++])
            {
                case "M": l = new() { P() }; alle.Add(l); break; case "L": l.Add(P()); break;
                case "C": { var a = l[^1]; var b = P(); var c = P(); var d = P(); for (int q = 1; q <= 8; q++) { float t = q / 8f, u = 1 - t; l.Add(u * u * u * a + 3 * u * u * t * b + 3 * u * t * t * c + t * t * t * d); } break; }
                case "Z": l.Add(l[0]); break; case "O": { var o = P(); float r = Z(); l = new(); for (int q = 0; q <= 20; q++) l.Add(o + new Vector2(Mathf.Cos(q * Mathf.PI / 10), Mathf.Sin(q * Mathf.PI / 10)) * r); alle.Add(l); break; }
            }
            return alle;
        }
        static Mesh Netz(string pfad, float groesse, float dicke)
        {
            var v = new List<Vector3>(); var d = new List<int>(); float s = groesse / 100; Vector3 O(Vector2 p) => new((p.x - 50) * s, (50 - p.y) * s, 0); foreach (var l in Linien(pfad)) for (int i = 0; i + 1 < l.Count; i++) { var r = l[i + 1] - l[i]; if (r.sqrMagnitude < 1e-4f) continue; r.Normalize(); var q = new Vector2(-r.y, r.x) * dicke / 2; r *= dicke * .3f; int n = v.Count; v.Add(O(l[i] - r + q)); v.Add(O(l[i + 1] + r + q)); v.Add(O(l[i + 1] + r - q)); v.Add(O(l[i] - r - q)); d.AddRange(new[] { n, n + 1, n + 2, n, n + 2, n + 3, n, n + 2, n + 1, n, n + 3, n + 2 }); }
            var m = new Mesh { name = "Wappen" }; m.SetVertices(v); m.SetTriangles(d, 0); m.RecalculateBounds(); return m;
        }
    }
}
