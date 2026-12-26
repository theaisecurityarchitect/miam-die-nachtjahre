using System.Collections.Generic; using System.Linq; using UnityEditor; using UnityEngine; using UnityEngine.Rendering;

namespace Nachtjahre.Bau
{
    /// Macht aus groben Blattzacken dichte Kronen: Jedes große Blatt wird durch mehrere kleine ersetzt, deren Lichtseite nach außen zeigt, damit die Krone rund wirkt.
    public static class Laubwerk
    {
        const string Ort = "Assets/Nachtjahre/Erzeugt/Laubwerk.asset"; const int Je = 4;
        public static string Baue(List<Bestand.Teil> teile)
        {
            var sammel = AssetDatabase.LoadAssetAtPath<Mesh>(Ort); if (!sammel) { sammel = new Mesh { name = "Laubwerk" }; AssetDatabase.CreateAsset(sammel, Ort); } var alt = AssetDatabase.LoadAllAssetsAtPath(Ort).OfType<Mesh>().Where(m => m != sammel).ToDictionary(m => m.name); int zahl = 0;
            foreach (var t in teile.Where(t => t.name.StartsWith("U_")))
            {
                int s = System.Array.FindIndex(t.stoffe, m => m && m.name == "Laub"); if (s < 0) continue; var neu = Dichter(t.mesh, s, t.name.Aggregate(7, (a, c) => a * 31 + c)); neu.name = "L " + t.name; if (alt.Remove(neu.name, out var da)) { EditorUtility.CopySerialized(neu, da); Object.DestroyImmediate(neu); neu = da; } else AssetDatabase.AddObjectToAsset(neu, Ort); t.mesh = neu; zahl += (int)neu.GetIndexCount(s) / 3;
            }
            foreach (var m in alt.Values) Object.DestroyImmediate(m, true); EditorUtility.SetDirty(sammel); return $"Laubwerk: {zahl} Dreiecke";
        }
        static Mesh Dichter(Mesh q, int s, int saat)
        {
            var z = new System.Random(saat); float R() => (float)z.NextDouble() * 2 - 1; Vector3 K() { Vector3 k; do k = new Vector3(R(), R(), R()); while (k.sqrMagnitude > 1); return k; }
            var v = q.vertices.ToList(); var n = q.normals.ToList(); var tg = q.tangents.ToList(); var uv = q.uv.ToList(); var tr = q.GetTriangles(s); var d = new List<int>(); int alt = v.Count; bool hatT = tg.Count == alt, hatU = uv.Count == alt;
            // Ballen: Blätter in 1,6-m-Zellen gehören zusammen, ihre Mitte bestimmt, wo außen ist
            var mitte = new Dictionary<Vector3Int, (Vector3 p, int n)>(); Vector3Int Z(Vector3 p) => Vector3Int.FloorToInt(p / 1.6f); for (int i = 0; i < tr.Length; i += 3) { var p = v[tr[i]]; var k = Z(p); mitte.TryGetValue(k, out var m); mitte[k] = (m.p + p, m.n + 1); }
            for (int i = 0; i + 5 < tr.Length; i += 6)
            {
                Vector3 a = Vector3.positiveInfinity, b = Vector3.negativeInfinity, c = Vector3.zero; for (int k = 0; k < 6; k++) { var p = v[tr[i + k]]; a = Vector3.Min(a, p); b = Vector3.Max(b, p); c += p / 6; } float gross = (b - a).magnitude; if (gross > 1.2f) { for (int k = 0; k < 6; k++) d.Add(tr[i + k]); continue; } // gehört nicht zu einem einzelnen Blatt
                var me = mitte[Z(v[tr[i]])]; var aus = (c - me.p / me.n + Vector3.up * .35f).normalized;
                for (int j = 0; j < Je; j++)
                {
                    var p = c + K() * gross * .75f; float l = gross * (.30f + .12f * R()); var r = (aus * .5f + K() + Vector3.down * .25f).normalized; var quer = Vector3.Cross(r, (aus + K() * .7f).normalized).normalized * l * .36f; var fl = (aus * 1.5f + K() * .6f).normalized; int o = v.Count;
                    v.Add(p - r * l * .5f); v.Add(p + quer - r * l * .05f); v.Add(p + r * l * .6f); v.Add(p - quer - r * l * .05f); for (int k = 0; k < 4; k++) { n.Add(fl); if (hatT) tg.Add(new Vector4(1, 0, 0, 1)); if (hatU) uv.Add(Vector2.zero); } d.Add(o); d.Add(o + 1); d.Add(o + 2); d.Add(o); d.Add(o + 2); d.Add(o + 3);
                }
            }
            var teil = Enumerable.Range(0, q.subMeshCount).Select(k => k == s ? d.ToArray() : q.GetTriangles(k)).ToArray();
            // unbenutzte alte Blattecken fallen weg
            var weg = new int[v.Count]; System.Array.Fill(weg, -1); var v2 = new List<Vector3>(); var n2 = new List<Vector3>(); var t2 = new List<Vector4>(); var u2 = new List<Vector2>(); foreach (var l in teil) for (int k = 0; k < l.Length; k++) { int o = l[k]; if (weg[o] < 0) { weg[o] = v2.Count; v2.Add(v[o]); n2.Add(n[o]); if (hatT) t2.Add(tg[o]); if (hatU) u2.Add(uv[o]); } l[k] = weg[o]; }
            var m2 = new Mesh { indexFormat = v2.Count > 65000 ? IndexFormat.UInt32 : IndexFormat.UInt16 }; m2.SetVertices(v2); m2.SetNormals(n2); if (hatT) m2.SetTangents(t2); if (hatU) m2.SetUVs(0, u2); m2.subMeshCount = teil.Length; for (int k = 0; k < teil.Length; k++) m2.SetTriangles(teil[k], k); m2.RecalculateBounds(); return m2;
        }
    }
}
