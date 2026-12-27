using System.Collections.Generic;
using UnityEngine;

namespace Nachtjahre
{
    /// Begehbares Raster (1 m), Kollision, Sichtlinie, Wegsuche und ein Strömungsfeld zum Spieler.
    /// Ersetzt Physik und NavMesh: jede Halle entsteht erst zur Laufzeit.
    public class Gitter
    {
        public readonly int B, H; public readonly bool[] frei; readonly int[] feld, weg; readonly int[] schlange; int stempel; readonly int[] marke;
        public Gitter(int b, int h) { B = b; H = h; frei = new bool[b * h]; feld = new int[b * h]; weg = new int[b * h]; schlange = new int[b * h]; marke = new int[b * h]; }

        public bool Frei(int x, int y) => x >= 0 && y >= 0 && x < B && y < H && frei[y * B + x];
        public bool Frei(Vector3 p) => Frei(Mathf.FloorToInt(p.x), Mathf.FloorToInt(p.z));
        public void Setze(int x, int y, bool f) { if (x >= 0 && y >= 0 && x < B && y < H) frei[y * B + x] = f; }
        public int Index(Vector3 p) => Mathf.Clamp(Mathf.FloorToInt(p.z), 0, H - 1) * B + Mathf.Clamp(Mathf.FloorToInt(p.x), 0, B - 1);
        public Vector3 Mitte(int i) => new(i % B + .5f, 0, i / B + .5f);

        /// Schiebt einen Kreis aus gesperrten Zellen heraus.
        public Vector3 Schiebe(Vector3 p, float r)
        {
            for (int lauf = 0; lauf < 2; lauf++)
            {
                int x0 = Mathf.FloorToInt(p.x - r), x1 = Mathf.FloorToInt(p.x + r), y0 = Mathf.FloorToInt(p.z - r), y1 = Mathf.FloorToInt(p.z + r);
                for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++)
                {
                    if (Frei(x, y)) continue;
                    float nx = Mathf.Clamp(p.x, x, x + 1), ny = Mathf.Clamp(p.z, y, y + 1), dx = p.x - nx, dy = p.z - ny, d2 = dx * dx + dy * dy;
                    if (d2 >= r * r) continue;
                    if (d2 > 1e-6f) { float d = Mathf.Sqrt(d2), k = (r - d) / d; p.x += dx * k; p.z += dy * k; }
                    else
                    {   // Mittelpunkt steckt in der Zelle: kürzester Weg hinaus in eine freie Nachbarzelle
                        float l = p.x - x, re = x + 1 - p.x, u = p.z - y, o = y + 1 - p.z, best = 9; Vector3 q = p;
                        if (Frei(x - 1, y) && l < best) { best = l; q = new(x - r, 0, p.z); }
                        if (Frei(x + 1, y) && re < best) { best = re; q = new(x + 1 + r, 0, p.z); }
                        if (Frei(x, y - 1) && u < best) { best = u; q = new(p.x, 0, y - r); }
                        if (Frei(x, y + 1) && o < best) q = new(p.x, 0, y + 1 + r);
                        p.x = q.x; p.z = q.z;
                    }
                }
            }
            return p;
        }

        /// Bewegt in kleinen Schritten, damit schnelle Sprünge nicht durch Wände gehen.
        public Vector3 Bewege(Vector3 p, Vector3 d, float r)
        {
            int n = Mathf.Max(1, Mathf.CeilToInt(d.magnitude / .3f));
            for (int i = 0; i < n; i++) p = Schiebe(p + d / n, r);
            return p;
        }

        public bool Sicht(Vector3 a, Vector3 b)
        {
            float l = Vector2.Distance(new(a.x, a.z), new(b.x, b.z)); int n = Mathf.CeilToInt(l / .4f);
            for (int i = 1; i < n; i++) if (!Frei(Vector3.Lerp(a, b, i / (float)n))) return false;
            return true;
        }
        /// Sichtlinie mit Körperbreite
        public bool Bahn(Vector3 a, Vector3 b, float r)
        {
            var d = b - a; d.y = 0; if (d.sqrMagnitude < .01f) return true; var s = new Vector3(-d.z, 0, d.x).normalized * r;
            return Sicht(a, b) && Sicht(a + s, b + s) && Sicht(a - s, b - s);
        }

        /// Breitensuche vom Ziel aus; danach kennt jede Zelle in der Nähe ihren Abstand.
        readonly List<Vector3> eins = new(1) { default }; public void Stroeme(Vector3 ziel, int weite) { eins[0] = ziel; Stroeme(eins, weite); }
        /// Von mehreren Zielen zugleich: jede Zelle kennt den Weg zum nächsten.
        public void Stroeme(List<Vector3> ziele, int weite)
        {
            stempel++; int kopf = 0, ende = 0; foreach (var ziel in ziele) { int s = Index(ziel); if (!frei[s] || marke[s] == stempel) continue; schlange[ende++] = s; marke[s] = stempel; feld[s] = 0; }
            while (kopf < ende)
            {
                int i = schlange[kopf++], d = feld[i] + 1; if (d > weite) break; int x = i % B, y = i / B;
                for (int k = 0; k < 4; k++)
                {
                    int nx = x + (k == 0 ? 1 : k == 1 ? -1 : 0), ny = y + (k == 2 ? 1 : k == 3 ? -1 : 0); if (!Frei(nx, ny)) continue;
                    int j = ny * B + nx; if (marke[j] == stempel) continue; marke[j] = stempel; feld[j] = d; schlange[ende++] = j;
                }
            }
        }
        public int Abstand(Vector3 p) { int i = Index(p); return marke[i] == stempel ? feld[i] : 9999; }
        public Vector3 Richtung(Vector3 p)
        {
            int i = Index(p), x = i % B, y = i / B, best = marke[i] == stempel ? feld[i] : 9999; Vector3 r = Vector3.zero;
            for (int dx = -1; dx <= 1; dx++) for (int dy = -1; dy <= 1; dy++)
            {
                if ((dx | dy) == 0 || !Frei(x + dx, y + dy) || (dx != 0 && dy != 0 && (!Frei(x + dx, y) || !Frei(x, y + dy)))) continue;
                int j = (y + dy) * B + x + dx; if (marke[j] == stempel && feld[j] < best) { best = feld[j]; r = Mitte(j) - p; }
            }
            r.y = 0; return r.sqrMagnitude > 0 ? r.normalized : r;
        }

        /// Weg für Klicks des Spielers: A*, dann gestrafft.
        readonly Dictionary<int, float> g = new(); readonly PriorityQueue offen = new();
        public List<Vector3> Weg(Vector3 von, Vector3 nach, float r)
        {
            var aus = new List<Vector3>(); int s = Index(von), z = NaechsteFreie(nach); if (z < 0) return aus;
            if (Bahn(von, nach, r) && Frei(nach)) { aus.Add(nach); return aus; }
            if (s == z) { if (Frei(nach)) aus.Add(nach); return aus; } // dicht an einer Säule: dasselbe Feld, aber keine freie Bahn
            g.Clear(); offen.Clear(); g[s] = 0; weg[s] = s; offen.Push(s, 0); bool da = false; int schritte = 0;
            while (offen.Count > 0 && schritte++ < 60000)
            {
                int i = offen.Pop(); if (i == z) { da = true; break; } int x = i % B, y = i / B;
                for (int dx = -1; dx <= 1; dx++) for (int dy = -1; dy <= 1; dy++)
                {
                    if ((dx | dy) == 0 || !Frei(x + dx, y + dy) || (dx != 0 && dy != 0 && (!Frei(x + dx, y) || !Frei(x, y + dy)))) continue;
                    int j = (y + dy) * B + x + dx; float c = g[i] + (dx != 0 && dy != 0 ? 1.414f : 1); if (g.TryGetValue(j, out var alt) && alt <= c) continue;
                    g[j] = c; weg[j] = i; offen.Push(j, c + Vector2.Distance(new(j % B, j / B), new(z % B, z / B)));
                }
            }
            if (!da) return aus;
            var roh = new List<Vector3>(); for (int i = z; i != s; i = weg[i]) roh.Add(Mitte(i)); roh.Reverse();
            if (Frei(nach)) roh[^1] = nach;
            var hier = von; int k = 0;
            while (k < roh.Count) { int w = k; for (int m = Mathf.Min(roh.Count - 1, k + 14); m > k; m--) if (Bahn(hier, roh[m], r)) { w = m; break; } aus.Add(roh[w]); hier = roh[w]; k = w + 1; }
            return aus;
        }
        int NaechsteFreie(Vector3 p)
        {
            int i = Index(p); if (frei[i]) return i; int x = i % B, y = i / B;
            for (int r = 1; r < 6; r++) for (int dx = -r; dx <= r; dx++) for (int dy = -r; dy <= r; dy++) if (Frei(x + dx, y + dy)) return (y + dy) * B + x + dx;
            return -1;
        }

        class PriorityQueue
        {
            readonly List<(int i, float p)> h = new(); public int Count => h.Count; public void Clear() => h.Clear();
            public void Push(int i, float p) { h.Add((i, p)); int c = h.Count - 1; while (c > 0) { int e = (c - 1) / 2; if (h[e].p <= h[c].p) break; (h[e], h[c]) = (h[c], h[e]); c = e; } }
            public int Pop()
            {
                int r = h[0].i; h[0] = h[^1]; h.RemoveAt(h.Count - 1); int c = 0;
                while (true) { int l = 2 * c + 1; if (l >= h.Count) break; if (l + 1 < h.Count && h[l + 1].p < h[l].p) l++; if (h[c].p <= h[l].p) break; (h[c], h[l]) = (h[l], h[c]); c = l; }
                return r;
            }
        }
    }
}
