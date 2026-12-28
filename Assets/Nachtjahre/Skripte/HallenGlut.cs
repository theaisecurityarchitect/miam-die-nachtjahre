using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Nachtjahre
{
    /// Was die Räume der Glutzeit zusätzlich haben: Glutrinnen und Luken im Tempel, Kettenreihen und Durchstiege im unteren Grund, dazu die beiden Kampfplätze.
    /// Alles kommt aus derselben Zahl wie die Halle und steht deshalb bei jedem Mitspieler gleich. Was davon offen ist oder brennt, weiß das Glutwerk.
    public partial class Hallen
    {
        bool Tempel => vor == "G_" && !Nandemar; bool Fron => vor == "D_"; [NonSerialized] public Glutwerk werk;
        /// Eine gerade Rinne im Boden: Mitte, Richtung, halbe Breite, halbe Länge. nr: Die höchsten werden zuerst kalt.
        public class Rinne { public Vector3 m, r; public float halb = .72f, lang; public Raum raum; public int nr; public GameObject glut; public Vector3 Nah(Vector3 p) => m + r * Mathf.Clamp(Vector3.Dot(p - m, r), -lang + .6f, lang - .6f); }
        /// Eine Linie, an der eine Kettenreihe arbeitet.
        public class Zeile { public Vector3 m, r; public float halb; public Raum raum; }
        public readonly List<Rinne> rinnen = new(); public readonly List<(Vector3 p, Raum raum)> luken = new(); public readonly List<Vector3> stuetzen = new(), stiege = new(); public readonly List<Zeile> zeilen = new(), ersatz = new();
        public bool Hat(string t) => Array.Exists(Bestand.I.teile, x => x.name == vor + t); public string Stueckname(string t) => N_(t);

        bool Leer(Vector3 p, float r) { for (float x = -r; x <= r + .01f; x += .5f) for (float y = -r; y <= r + .01f; y += .5f) if (x * x + y * y <= r * r + .01f && !gitter.Frei(p + new Vector3(x, 0, y))) return false; return true; }
        bool Fleck(Raum r, float rand, float frei, Func<Vector3, bool> ok, out Vector3 p)
        {
            p = r.Mitte; for (int i = 0; i < 160; i++) { p = new Vector3(Mathf.Lerp(r.r.xMin * 2 + rand, r.r.xMax * 2 - rand, (float)z.NextDouble()), 0, Mathf.Lerp(r.r.yMin * 2 + rand, r.r.yMax * 2 - rand, (float)z.NextDouble())); p.x = Mathf.Round(p.x * 2) / 2; p.z = Mathf.Round(p.z * 2) / 2; if (Leer(p, frei) && Platz(p, .6f) && ok(p)) return true; }
            return false;
        }
        static float Abstand(Rinne r, Vector3 p) { var q = r.Nah(p) - p; q.y = 0; return q.magnitude; }

        void Glutzeit()
        {
            var m = raeume.First(r => r.art == Raumart.Mutter); var kampf = raeume.Where(r => r.art == Raumart.Kampf && r != m.von).OrderBy(r => r.tiefe).ToList(); var schatz = raeume.Find(r => r.art == Raumart.Schatz);
            if (Tempel)
            {
                foreach (var r in kampf.Append(schatz).Append(m.von)) if (r != null && r.art != Raumart.Schrein) Rinnen(r); foreach (var u in urnen.ToArray()) if (rinnen.Exists(q => Abstand(q, u.transform.position) < 1.1f)) { urnen.Remove(u); DestroyImmediate(u.gameObject); }
                foreach (var r in kampf.Append(schatz)) { if (r == null || luken.Count >= 6) break; if (Fleck(r, 3, 1.4f, p => rinnen.All(q => q.raum != r || Abstand(q, p) > 1.6f), out var o)) luken.Add((o, r)); }
                return;
            }
            foreach (var r in kampf.Append(schatz)) { if (r == null || zeilen.Count >= 4) break; if (Reihe(r, 0, out var x)) zeilen.Add(x); } for (int i = 0; i < 2; i++) if (Reihe(m.von, 3.2f, out var x)) ersatz.Add(x);
            foreach (var r in new[] { raeume[0], m.von }) for (int i = 0; i < 40; i++) { bool nord = z.Next(2) == 0; int a = nord ? z.Next(r.r.xMin + 1, r.r.xMax - 1) : z.Next(r.r.yMin + 1, r.r.yMax - 1); var p = nord ? Zelle(a, r.r.yMax - 1) + new Vector3(0, 0, .2f) : Zelle(r.r.xMax - 1, a) + new Vector3(.2f, 0, 0); if (!Platz(p, 1.6f) || !Leer(p - (nord ? Vector3.forward : Vector3.right) * .9f, .6f) || i < 39 && r != raeume[0] && zeilen.Concat(ersatz).Any(q => q.raum == r && (q.m - p).magnitude < q.halb + 1.5f)) continue; stiege.Add(p); drehung.Add(nord ? 0 : 90); break; }
        }
        [NonSerialized] public readonly List<float> drehung = new();

        void Rinnen(Raum r)
        {
            bool laengs = z.Next(2) == 0; int quer = laengs ? r.r.width : r.r.height, lang = laengs ? r.r.height : r.r.width, schritt = quer >= 9 ? 3 : 2, o = Mathf.Min(z.Next(1, Mathf.Max(2, quer - 2 * schritt - 1)), quer - 1 - 2 * schritt); var lagen = new List<float>(); var folge = new[] { 0, 1, 2 }.OrderBy(_ => z.Next()).ToArray();
            for (int k = 0; k < 3; k++) { float q = (laengs ? r.r.xMin : r.r.yMin) * 2 + (o + k * schritt) * 2 + 1; var mi = r.Mitte;
                // Truhen, Pfeiler und Gräber stehen schon: Die Rinne weicht ihnen um ein Feld aus, wenn dort weniger im Weg ist
                int Voll(float l) { if (l < (laengs ? r.r.xMin : r.r.yMin) * 2 + 1 || l > (laengs ? r.r.xMax : r.r.yMax) * 2 - 1 || lagen.Exists(x => Mathf.Abs(x - l) < 3.5f)) return 999; int n = 0; for (float a = 2 - lang; a <= lang - 2; a += .5f) for (int b = -1; b <= 1; b++) if (!gitter.Frei(laengs ? new Vector3(l + b * .6f, 0, r.Mitte.z + a) : new Vector3(r.Mitte.x + a, 0, l + b * .6f))) n++; return n; }
                q = new[] { q, q + 2, q - 2 }.OrderBy(Voll).First(); lagen.Add(q); if (laengs) mi.x = q; else mi.z = q; Rinne_(new Rinne { m = mi, r = laengs ? Vector3.forward : Vector3.right, lang = lang - 1, raum = r, nr = folge[k] }); }
        }
        void Rinne_(Rinne r)
        {
            rinnen.Add(r); if (!Hat("Rinne")) return; float gier = Quaternion.LookRotation(r.r).eulerAngles.y; int n = Mathf.RoundToInt(r.lang); var glut = new List<Matrix4x4>(); for (int k = 0; k < n; k++) { var p = r.m + r.r * (k * 2 + 1 - n); bau.Add((vor + "Rinne", Matrix4x4.TRS(p + Vector3.up * .012f, Quaternion.Euler(0, gier, 0), Vector3.one))); glut.Add(Matrix4x4.TRS(p + Vector3.up * .014f, Quaternion.Euler(0, gier, 0), Vector3.one)); }
            r.glut = Bund(vor + "Rinnenglut", glut);
        }
        /// Viele gleiche Teile in einem Netz, die später gemeinsam an- und ausgehen.
        public GameObject Bund(string teil, List<Matrix4x4> orte)
        {
            if (orte.Count == 0 || !Array.Exists(Bestand.I.teile, x => x.name == teil)) return null; var t = Bestand.I.T(teil); var o = new GameObject(teil); o.transform.SetParent(transform, false);
            for (int s = 0; s < t.mesh.subMeshCount; s++) { var l = new CombineInstance[orte.Count]; for (int i = 0; i < l.Length; i++) l[i] = new CombineInstance { mesh = t.mesh, subMeshIndex = s, transform = orte[i] }; var me = new Mesh { name = "Bund" }; me.CombineMeshes(l, true, true); me.UploadMeshData(true); netze.Add(me); var k = new GameObject(teil + s); k.transform.SetParent(o.transform, false); k.AddComponent<MeshFilter>().sharedMesh = me; k.AddComponent<MeshRenderer>().sharedMaterial = t.stoffe[s]; }
            return o;
        }
        bool Reihe(Raum r, float weg, out Zeile x)
        {
            for (int i = 0; i < 240; i++)
            {
                bool quer = z.Next(2) == 0; float halb = i < 160 ? 3.5f + (float)z.NextDouble() : 3; var d = quer ? Vector3.right : Vector3.forward; var p = new Vector3(Mathf.Lerp(r.r.xMin * 2 + 2, r.r.xMax * 2 - 2, (float)z.NextDouble()), 0, Mathf.Lerp(r.r.yMin * 2 + 2, r.r.yMax * 2 - 2, (float)z.NextDouble())); bool gut = !ersatz.Any(e => (e.m - p).magnitude < weg); for (float s = -halb; gut && s <= halb; s += .5f) { var q = p + d * s; if (!Leer(q, .8f) || !Platz(q, .4f)) gut = false; }
                if (!gut) continue; x = new Zeile { m = p, r = d, halb = halb, raum = r }; return true;
            }
            x = null; return false;
        }

        /// Die Mitte des letzten Raumes: im Tempel die Große Flamme mit acht Rinnen, vier Säulen und drei Luken, im Grund das Pult und der Kran.
        void Kampfplatz(Raum r, Vector3 m, bool nord)
        {
            void Halte(Vector3 p) => schwellen.Add(new RectInt((int)(p.x / 2) - 1, (int)(p.z / 2) - 1, 2, 2));
            if (Fron) { if (Hat("Kran")) { var mast = m + Quaternion.Euler(0, 45, 0) * Vector3.forward * 6.2f; Teil("Kran", mast, 45); Halte(mast); Sperre(mast, .9f); } var pult = m + ringSeite * 7.4f + (nord ? Vector3.left : Vector3.back) * 4.6f; Halte(pult); if (Hat("Pult")) { Teil("Pult", pult, nord ? 0 : 90); if (Hat("Buch")) bau.Add((N_("Buch"), Matrix4x4.TRS(pult + Quaternion.Euler(0, nord ? 0 : 90, 0) * new Vector3(0, 1.10f, .04f), Quaternion.Euler(0, nord ? 0 : 90, 0) * Quaternion.Euler(10, 0, 0), Vector3.one))); Sperre(pult, .9f); } Licht(pult + Vector3.up * 2.4f, new Color(1f, .80f, .54f), 46, 11); Licht(m + Vector3.up * 7, new Color(.74f, .84f, 1f), 260, 24); return; }
            if (Hat("Becken")) Teil("Becken", m, 0); Sperre(m, 2.3f);
            for (int k = 0; k < 8; k++) { var d = Quaternion.Euler(0, k * 45, 0) * Vector3.forward; Rinne_(new Rinne { m = m + d * 7.3f, r = d, lang = 5, raum = r, nr = k }); }
            for (int k = 0; k < 4; k++) { var p = m + Quaternion.Euler(0, 22.5f + k * 90, 0) * Vector3.forward * 7; stuetzen.Add(p); Sperre(p, .6f); Halte(p); }
            for (int k = 0; k < 3; k++) { var p = m + Quaternion.Euler(0, (nord ? 0 : 90) + 112.5f + k * 90 - (k == 2 ? 45 : 0), 0) * Vector3.forward * 9.6f; if (!Platz(p, 1)) p = m + (p - m).normalized * 8.4f; luken.Insert(k, (p, r)); Halte(p); }
        }
    }
}
