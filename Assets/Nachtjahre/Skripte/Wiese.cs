using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Nachtjahre
{
    /// Dichtes Gras auf allem, was der Boden-Shader grün malt. Ein Netz je 16 m, damit nur gezeichnet wird, was im Bild ist.
    public partial class Hallen
    {
        const int Beet = 8;
        // dieselben Rauschwerte wie in Flur.shader, sonst stünde das Gras auf dem Kies
        static float Bruch(float v) => v - Mathf.Floor(v);
        static float Korn(float x, float y) { x = Bruch(x * .1031f); y = Bruch(y * .1030f); float d = x * (y + 33.33f) + y * (x + 33.33f); x += d; y += d; return Bruch((x + y) * x * 7.13f); }
        static float Rausch(float x, float y) { float i = Mathf.Floor(x), j = Mathf.Floor(y), f = x - i, g = y - j; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g); return Mathf.Lerp(Mathf.Lerp(Korn(i, j), Korn(i + 1, j), f), Mathf.Lerp(Korn(i, j + 1), Korn(i + 1, j + 1), f), g); }

        void Wiese()
        {
            var grund = System.Array.Find(Bestand.I.T(N_("BodenA")).stoffe, m => m && m.HasProperty("_GrasTon")); if (!Bestand.I.halme || !grund) return; halm = new Material(Bestand.I.halme); var stoff = halm; stoff.SetTexture("_GrasMap", grund.GetTexture("_GrasMap")); stoff.SetColor("_GrasTon", grund.GetColor("_GrasTon")); float kies = 1 - (1 - grund.GetFloat("_Kies") * .62f) + .10f; int dichte = Grafik.Stufe switch { 0 => 40, 1 => 110, _ => 260 }; float breit = Grafik.Stufe == 2 ? 1 : 1.5f;
            var w = new System.Random(N * 31 + raeume.Count); float R() => (float)w.NextDouble(); var p = new List<Vector3>(); var n = new List<Vector3>(); var q = new List<Vector2>(); var d = new List<int>();
            for (int by = 0; by < N; by += Beet) for (int bx = 0; bx < N; bx += Beet)
            {
                p.Clear(); n.Clear(); q.Clear(); d.Clear();
                for (int y = by; y < Mathf.Min(N, by + Beet); y++) for (int x = bx; x < Mathf.Min(N, bx + Beet); x++)
                {
                    if (!boden[x, y]) continue;
                    for (int k = 0; k < dichte; k++)
                    {
                        float px = (x + R()) * 2, pz = (y + R()) * 2, gross = Rausch(px * .16f, pz * .16f) * .65f + Rausch(px * .47f + 9, pz * .47f + 9) * .35f; float voll = Mathf.Clamp01((.575f - gross) * 9) * Mathf.Clamp01((gross - kies + .07f) * 12); if (R() > voll) continue; var o = new Vector3(px, 0, pz); if (Fluss && ImWasser(o)) continue;
                        float h = Mathf.Lerp(.08f, .30f, voll * (.35f + .65f * Rausch(px * .8f + 3, pz * .8f + 5))) * (.65f + R() * .7f), b = (.014f + R() * .012f) * breit, a = R() * 6.283f, z = R(); var seit = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)) * b; var neig = new Vector3(R() - .5f, 0, R() - .5f) * h * .9f; int i = p.Count;
                        p.Add(o - seit); p.Add(o + seit); p.Add(o - seit * .7f + neig * .35f + Vector3.up * h * .55f); p.Add(o + seit * .7f + neig * .35f + Vector3.up * h * .55f); p.Add(o + neig + Vector3.up * h);
                        var no = (Vector3.up * 1.6f + new Vector3(-seit.z, 0, seit.x) / b * .5f + neig).normalized; for (int m = 0; m < 5; m++) n.Add(no); q.Add(new(0, z)); q.Add(new(0, z)); q.Add(new(.55f, z)); q.Add(new(.55f, z)); q.Add(new(1, z)); d.Add(i); d.Add(i + 2); d.Add(i + 1); d.Add(i + 1); d.Add(i + 2); d.Add(i + 3); d.Add(i + 2); d.Add(i + 4); d.Add(i + 3);
                    }
                }
                if (p.Count == 0) continue; var netz = new Mesh { name = "Wiese", indexFormat = p.Count > 65000 ? IndexFormat.UInt32 : IndexFormat.UInt16 }; netz.SetVertices(p); netz.SetNormals(n); netz.SetUVs(0, q); netz.SetTriangles(d, 0); netz.RecalculateBounds(); netz.UploadMeshData(true); eigen.Add(netz);
                var g = new GameObject("Wiese"); g.transform.SetParent(transform, false); g.AddComponent<MeshFilter>().sharedMesh = netz; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = stoff; r.shadowCastingMode = ShadowCastingMode.Off;
            }
        }
        readonly List<Mesh> eigen = new(); Material halm;
        void WieseWeg() { foreach (var m in eigen) if (m) Destroy(m); eigen.Clear(); if (halm) Destroy(halm); }
    }
}
