using System.Collections.Generic; using System.Linq; using UnityEditor; using UnityEngine;

namespace Nachtjahre.Bau
{
    /// Vereinfachte Schattenfassung je Bauteil: nur Orte, ein Netz, etwa ein Achtel der Dreiecke. Auf dem Steam Deck kosteten die vollen Netze die halbe Bildzeit, weil jede Fackel sie sechsmal zeichnet.
    public static class Schatten
    {
        const string Ort = "Assets/Nachtjahre/Erzeugt/Schatten.asset";
        public static bool Flach(string n) => n.Contains("Boden") || n.Contains("Gras");

        public static string Baue(List<Bestand.Teil> teile)
        {
            var sammel = AssetDatabase.LoadAssetAtPath<Mesh>(Ort); if (!sammel) { sammel = new Mesh { name = "Schatten" }; AssetDatabase.CreateAsset(sammel, Ort); }
            var alt = AssetDatabase.LoadAllAssetsAtPath(Ort).OfType<Mesh>().Where(m => m != sammel).ToDictionary(m => m.name); long voll = 0, klein = 0;
            foreach (var t in teile.Where(t => !Flach(t.name) && !t.name.Contains("Netz")))
            {
                var neu = Einfach(t.mesh); neu.name = "S " + t.name; if (alt.Remove(neu.name, out var da)) { EditorUtility.CopySerialized(neu, da); Object.DestroyImmediate(neu); neu = da; } else AssetDatabase.AddObjectToAsset(neu, Ort);
                t.schatten = neu; voll += t.mesh.triangles.Length / 3; klein += neu.triangles.Length / 3;
            }
            foreach (var m in alt.Values) Object.DestroyImmediate(m, true); EditorUtility.SetDirty(sammel); return $"Schatten: {voll} auf {klein} Dreiecke";
        }
        static Mesh Einfach(Mesh q)
        {
            // Erst verschweißen: Harte Kanten trennen die Ecken, und getrennte Ecken lassen sich nicht vereinfachen
            var orte = new List<Vector3>(); var nr = new Dictionary<Vector3Int, int>(); var v = q.vertices; var zu = new int[v.Length]; for (int i = 0; i < v.Length; i++) { var k = Vector3Int.RoundToInt(v[i] * 500); if (!nr.TryGetValue(k, out int n)) { nr[k] = n = orte.Count; orte.Add(v[i]); } zu[i] = n; }
            var d = q.triangles; var e = new List<int>(); for (int i = 0; i < d.Length; i += 3) { int a = zu[d[i]], b = zu[d[i + 1]], c = zu[d[i + 2]]; if (a != b && b != c && a != c) { e.Add(a); e.Add(b); e.Add(c); } }
            var m = new Mesh(); m.SetVertices(orte); m.SetTriangles(e, 0); m.RecalculateNormals(); int ziel = Mathf.Max(140, e.Count / 3 / 8); if (e.Count / 3 <= ziel) { m.RecalculateBounds(); return m; }
            MeshLodUtility.GenerateMeshLods(m, 8); int stufe = 0; while (stufe + 1 < m.lodCount && m.GetIndices(0, stufe, true).Length / 3 > ziel) stufe++; var idx = m.GetIndices(0, stufe, true);
            var weg = new Dictionary<int, int>(); var o2 = new List<Vector3>(); var i2 = new int[idx.Length]; for (int i = 0; i < idx.Length; i++) { if (!weg.TryGetValue(idx[i], out int n)) { weg[idx[i]] = n = o2.Count; o2.Add(orte[idx[i]]); } i2[i] = n; }
            Object.DestroyImmediate(m); var r = new Mesh(); r.SetVertices(o2); r.SetTriangles(i2, 0); r.RecalculateNormals(); r.RecalculateBounds(); return r;
        }
    }
}
