using System.Collections.Generic;
using Unity.Scripting.LifecycleManagement;
using UnityEngine;

namespace Nachtjahre
{
    /// Feste Körper der Zauber: Kristalle, Felsen, Speere, Klingen. Netze werden einmal gerechnet, die Stücke kommen aus einem Vorrat.
    [NoAutoStaticsCleanup]
    public partial class Koerper : MonoBehaviour
    {
        const int Hoechstens = 150; static Koerper _i; static Koerper I => _i ? _i : Spiel.I ? _i = Spiel.I.gameObject.AddComponent<Koerper>() : null;
        enum Weise { Fliegt, Waechst, Faellt, Kreist }
        class Teil { public GameObject g; public MeshFilter f; public MeshRenderer r; public Weise weise; public Vector3 von, nach, v, achse; public float t, dauer, gross, fall, dreh; public Quaternion lage; public Transform um; }
        readonly List<Teil> da = new(); readonly Stack<Teil> frei = new(); static readonly Dictionary<string, Mesh> netze = new(); static Material hell, matt; static MaterialPropertyBlock mpb;
        static readonly int Grund = Shader.PropertyToID("_BaseColor"), Glut = Shader.PropertyToID("_EmissionColor");

        // ------------------------------------------------------------ Aussehen
        /// Leuchtender Stoff: Abzug eines vorhandenen Stoffs mit Glut, damit die Shadervariante im Build sicher enthalten ist.
        static Material Hell { get { if (!hell) hell = Abzug(true); return hell; } }
        static Material wasser; static readonly int Wasserfarbe = Shader.PropertyToID("_Farbe"); static Material Wasser { get { if (!wasser) wasser = new Material(Resources.Load<Shader>("Wasser")) { name = "Wasser", hideFlags = HideFlags.DontSave }; return wasser; } }
        static Material leinen;
        /// Stoff ohne Maserung: für Kissen und Decken.
        static Material Leinen { get { if (!leinen) { leinen = new Material(Matt) { name = "Leinen", hideFlags = HideFlags.DontSave }; /* Schlüsselwörter bleiben, sonst fehlt die Variante im Bau */ foreach (var n in new[] { "_BaseMap", "_MainTex", "_OcclusionMap", "_MetallicGlossMap" }) if (leinen.HasProperty(n) && leinen.GetTexture(n)) leinen.SetTexture(n, Texture2D.whiteTexture); if (leinen.HasProperty("_BumpMap") && leinen.GetTexture("_BumpMap")) leinen.SetTexture("_BumpMap", Texture2D.normalTexture); leinen.SetFloat("_Smoothness", .12f); leinen.SetFloat("_Metallic", 0); } return leinen; } }
        static Material Matt { get { if (!matt) matt = Abzug(false); return matt; } }
        static Material Abzug(bool glut)
        {
            foreach (var t in Bestand.I.teile) foreach (var m in t.stoffe) if (m && m.shader.name == "Universal Render Pipeline/Lit" && m.IsKeywordEnabled("_EMISSION") == glut) { var k = new Material(m) { name = glut ? "Zauberhell" : "Zauberstein" }; if (glut) { k.SetTexture("_BaseMap", null); k.SetTexture("_EmissionMap", null); k.SetFloat("_Smoothness", .72f); k.SetFloat("_Metallic", 0); } return k; } return Bestand.I.geist;
        }
        /// Farbe setzen; Steine bleiben matt, alles andere leuchtet in der Farbe des Elements.
        public static void Faerbe(MeshRenderer r, string form, Color c)
        {
            var art = Art(form); mpb ??= new MaterialPropertyBlock(); if (form == "woge") { r.sharedMaterial = Wasser; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.receiveShadows = false; mpb.Clear(); mpb.SetColor(Wasserfarbe, c); r.SetPropertyBlock(mpb); return; } if (art is Stoffart.Glut or Stoffart.Rinne or Stoffart.Schuppe) { r.sharedMaterial = Glutdrache.Stoff; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.receiveShadows = false; Glutdrache.Setze(r, mpb, art == Stoffart.Schuppe || c.a < .999f && art == Stoffart.Glut ? new Color(1f, .40f, .11f) : new Color(c.r, c.g, c.b), art switch { Stoffart.Schuppe => 3, Stoffart.Rinne => 4, _ => form is "auge" or "gesellglut" ? 5 : 0 }, 1, 1, 1.4f); return; }
            var ton = Ton(form); bool fest = ton.HasValue; var matt = c.a < .999f && Faerbbar(form) ? new Color(c.r, c.g, c.b) : ton ?? Color.white; r.sharedMaterial = !fest ? Hell : art switch { Stoffart.Stein => Stein, Stoffart.Erz => Erz, Stoffart.Leinen => Leinen, _ => Matt }; r.shadowCastingMode = fest ? UnityEngine.Rendering.ShadowCastingMode.On : UnityEngine.Rendering.ShadowCastingMode.Off; r.receiveShadows = fest; mpb.Clear(); mpb.SetColor(Grund, fest ? matt : Color.Lerp(c, Color.white, .25f) * .7f); mpb.SetColor(Glut, fest ? Color.black : c * (form is "kristall" or "kugel" or "stern" ? 1.3f : .5f)); r.SetPropertyBlock(mpb);
        }
        /// Was matt bleibt: Holz, Stein, Rinde, Leinen. Alles andere glimmt in seiner Farbe.
        static Color? Ton(string form) => form switch { "planke" or "spante" or "boot" or "tuer" or "bett" => new Color(.46f, .33f, .22f), "stein" => new Color(.50f, .47f, .43f), "tanne" => new Color(.05f, .15f, .115f), "holz" => new Color(.62f, .55f, .48f), "stamm" => new Color(.36f, .29f, .23f), "kissen" or "polster" => new Color(.74f, .70f, .62f), "axt" => new Color(.50f, .55f, .60f), "becher" => new Color(.52f, .44f, .34f), "eimer" => new Color(.44f, .34f, .25f), "schwan" => new Color(.78f, .77f, .72f), "harfe" => new Color(.58f, .42f, .26f), _ => Mehrton(form) };
        /// Tanne, einen Meter hoch (z oben): Stamm und zwölf Kränze hängender Zweige, jeder Zweig ein gefiedertes Dach aus zwei Seiten.
        static Mesh Tanne()
        {
            var v = new List<Vector3>(); var tri = new List<int>(); var zufall = new System.Random(7); float Z(float a, float b) => a + (b - a) * (float)zufall.NextDouble();
            void Drei(Vector3 a, Vector3 b, Vector3 c) { int n = v.Count; v.Add(a); v.Add(b); v.Add(c); v.Add(a); v.Add(c); v.Add(b); for (int i = 0; i < 6; i++) tri.Add(n + i); }
            for (int i = 0; i < 6; i++) { float a = i * Mathf.PI / 3, b = a + Mathf.PI / 3; Drei(new Vector3(Mathf.Cos(a) * .028f, Mathf.Sin(a) * .028f, 0), new Vector3(Mathf.Cos(b) * .028f, Mathf.Sin(b) * .028f, 0), new Vector3(0, 0, .95f)); }
            for (int k = 0; k < 12; k++)
            {
                float h = k / 11f, z = Mathf.Lerp(.20f, .97f, Mathf.Pow(h, .92f)), lang = Mathf.Lerp(.29f, .045f, h); int zahl = Mathf.RoundToInt(Mathf.Lerp(12, 6, h));
                for (int i = 0; i < zahl; i++)
                {
                    float w = (i + (k % 2) * .5f + Z(-.18f, .18f)) / zahl * Mathf.PI * 2, l = lang * Z(.80f, 1.12f); var aus = new Vector3(Mathf.Cos(w), Mathf.Sin(w), 0); var quer = new Vector3(-aus.y, aus.x, 0);
                    Vector3 Rippe(float u) => aus * (l * u) + Vector3.forward * (z + .02f * Mathf.Sin(u * 3) - l * .52f * u * u);
                    for (int s = 0; s < 4; s++) { float u0 = s / 4f, u1 = (s + 1) / 4f, breit = l * .30f * (1.15f - u0 * .85f); var r0 = Rippe(u0); var r1 = Rippe(u1); for (int seite = -1; seite <= 1; seite += 2) Drei(r0, r1, Rippe(Mathf.Min(1.05f, u1 + .10f)) + quer * (seite * breit) - Vector3.forward * (breit * .40f)); }
                }
            }
            var m = new Mesh { name = "Tanne" }; m.SetVertices(v); m.SetTriangles(tri, 0); m.RecalculateNormals(); m.RecalculateBounds(); return m;
        }
        public static Mesh Netz(string form)
        {
            if (netze.TryGetValue(form, out var m) && m) return m;
            m = form switch
            {
                "kristall" => Drehe(6, 0, (0, -.5f), (.17f, -.22f), (.20f, .1f), (0, .5f)), "eisspeer" => Drehe(5, 0, (0, -1f), (.09f, -.5f), (.15f, .35f), (0, 1f)), "tanne" => Tanne(), "stein" => Fels(3, .50f, .46f),
                "speer" => Rund((0, -1.1f), (.025f, -1.1f), (.025f, .72f), (.095f, .78f), (0, 1.15f)), "pfeil" => Drehe(4, 0, (0, -.55f), (.045f, -.55f), (.012f, -.35f), (.012f, .32f), (.05f, .34f), (0, .55f)), "nadel" => Drehe(4, 0, (0, -.6f), (.03f, -.45f), (.02f, .1f), (0, .6f)),
                "dorn" => Drehe(5, .08f, (0, 0), (.13f, .02f), (.085f, .4f), (.03f, .8f), (0, 1f)), "fackel" => Drehe(6, .05f, (0, -.5f), (.035f, -.5f), (.045f, .18f), (.12f, .22f), (.14f, .38f), (0, .6f)), "kugel" => Rund((0, -.5f), (.30f, -.38f), (.48f, -.1f), (.48f, .1f), (.30f, .38f), (0, .5f)),
                "spindel" => Rund((0, -.7f), (.02f, -.65f), (.05f, -.3f), (.20f, -.02f), (.05f, .28f), (.02f, .6f), (0, .7f)), "laterne" => Rund((0, -.42f), (.20f, -.40f), (.24f, -.32f), (.17f, -.28f), (.19f, .16f), (.27f, .20f), (.10f, .34f), (.03f, .46f), (0, .47f)), "stab" => Rund((0, 0), (.045f, 0), (.04f, 2.7f), (.09f, 2.74f), (0, 3.0f)), "schaedel" => Drehe(8, .05f, (0, -.3f), (.14f, -.28f), (.20f, -.05f), (.26f, .12f), (.16f, .32f), (0, .38f)), "pilz" => Drehe(9, .05f, (0, 0), (.09f, 0), (.07f, .34f), (.32f, .32f), (.26f, .5f), (0, .60f)),
                "planke" => Drehe(4, .16f, (0, -.62f), (.10f, -.50f), (.12f, .05f), (.05f, .46f), (0, .66f)), "flasche" => Rund((0, -.30f), (.13f, -.30f), (.15f, -.22f), (.15f, .10f), (.05f, .24f), (.05f, .38f), (.065f, .40f), (0, .41f)), "glocke" => Rund((0, -.30f), (.34f, -.42f), (.47f, -.50f), (.44f, -.40f), (.31f, -.12f), (.25f, .20f), (.15f, .40f), (.05f, .46f), (.05f, .58f), (0, .60f)), "kolben" => Rund((0, -.9f), (.045f, -.9f), (.04f, .15f), (.10f, .20f), (.24f, .26f), (.27f, .45f), (.24f, .66f), (.10f, .72f), (0, .78f)), "spante" => Spante(), "boot" => Boot(), "schwan" => Schwan(), "harfe" => Harfe(), "tuer" => Tuer(), "messer" => Messer(), "axt" => Axt(), "stamm" => Stamm(),
                "becher" => Rund((0, 0), (.15f, 0), (.16f, .03f), (.045f, .07f), (.04f, .20f), (.15f, .28f), (.19f, .50f), (.16f, .50f), (.12f, .30f), (0, .27f)), "eimer" => Rund((0, -.25f), (.20f, -.25f), (.28f, .22f), (.30f, .22f), (.30f, .26f), (.25f, .26f), (.17f, -.20f), (0, -.20f)), "kissen" => Kissen(), "polster" => Polster(), "bett" => Bett(), "rad" => Rad(), "stern" => Flach(8, k => k % 2 == 0 ? k % 4 == 0 ? .62f : .42f : .13f), "klinge" => Sichel(), "fluegel" => Fluegel(), "tuch" => Tuch(), "holz" => Drehe(6, .1f, (0, 0), (.05f, 0), (.045f, 1), (0, 1.02f)), _ => Mehr(form) ?? Drehe(6, 0, (0, -.5f), (.25f, 0), (0, .5f))
            }; if (Art(form) is Stoffart.Stein or Stoffart.Erz) Lege_auf(m); m.name = "Zauber " + form; netze[form] = m; return m;
        }
        /// Gedrechseltes: rundum glatt, an den Kanten des Umrisses scharf
        static Mesh Rund(params (float r, float z)[] p)
        {
            const int n = 24; var v = new List<Vector3>(); var nor = new List<Vector3>(); var uv = new List<Vector2>(); var d = new List<int>(); for (int i = 0; i < p.Length - 1; i++)
            {
                float dr = p[i + 1].r - p[i].r, dz = p[i + 1].z - p[i].z; int a = v.Count; for (int k = 0; k <= n; k++) { float w = k * 6.2832f / n, c = Mathf.Cos(w), s = Mathf.Sin(w); var q = new Vector3(c * dz, s * dz, -dr).normalized; foreach (var e in new[] { p[i], p[i + 1] }) { v.Add(new Vector3(c * e.r, s * e.r, e.z)); nor.Add(q); uv.Add(new Vector2(k / (float)n * 2, e.z)); } }
                for (int k = 0; k < n; k++) { int b = a + k * 2; d.Add(b); d.Add(b + 2); d.Add(b + 3); d.Add(b); d.Add(b + 3); d.Add(b + 1); }
            }
            var m = new Mesh(); m.SetVertices(v); m.SetNormals(nor); m.SetUVs(0, uv); m.SetTriangles(d, 0); m.RecalculateTangents(); m.RecalculateBounds(); return m;
        }
        /// Drehkörper entlang z mit flachen Seiten
        static Mesh Drehe(int n, float unruhe, params (float r, float z)[] p)
        {
            var v = new List<Vector3>(); var d = new List<int>(); Vector3 O(int i, int k) { k %= n; float a = k * 6.2832f / n, u = 1 + unruhe * Mathf.Sin(i * 7.3f + k * 12.9f); return new Vector3(Mathf.Cos(a) * p[i].r * u, Mathf.Sin(a) * p[i].r * u, p[i].z * (1 + unruhe * .4f * Mathf.Sin(k * 5.1f + i))); }
            for (int i = 0; i < p.Length - 1; i++) for (int k = 0; k < n; k++) { Vector3 a = O(i, k), b = O(i, k + 1), c = O(i + 1, k + 1), e = O(i + 1, k); if (p[i].r > 0) { Dreieck(v, d, a, b, c); if (p[i + 1].r > 0) Dreieck(v, d, a, c, e); } else Dreieck(v, d, a, c, e); } return Fertig(v, d);
        }
        static void Dreieck(List<Vector3> v, List<int> d, Vector3 a, Vector3 b, Vector3 c) { int n = v.Count; v.Add(a); v.Add(b); v.Add(c); d.Add(n); d.Add(n + 1); d.Add(n + 2); }
        static void Beide(List<Vector3> v, List<int> d, Vector3 a, Vector3 b, Vector3 c) { Dreieck(v, d, a, b, c); Dreieck(v, d, a, c, b); }
        static Mesh Fertig(List<Vector3> v, List<int> d) { var m = new Mesh(); m.SetVertices(v); m.SetTriangles(d, 0); var uv = new Vector2[v.Count]; for (int i = 0; i < uv.Length; i++) uv[i] = new Vector2(v[i].x + v[i].y * .5f, v[i].z); m.uv = uv; m.RecalculateNormals(); m.RecalculateTangents(); m.RecalculateBounds(); return m; }
        /// Kasten, beide Seiten sichtbar. d: Achsen des Kastens, halbe Länge schon darin
        static void Kasten(List<Vector3> v, List<int> d, Vector3 m, Vector3 x, Vector3 y, Vector3 z) { foreach (var (a, b, c) in new[] { (x, y, z), (y, z, x), (z, x, y) }) foreach (float s in new[] { -1f, 1f }) { Beide(v, d, m + c * s - a - b, m + c * s + a - b, m + c * s + a + b); Beide(v, d, m + c * s - a - b, m + c * s + a + b, m + c * s - a + b); } }
        static void Kasten(List<Vector3> v, List<int> d, float mx, float my, float mz, float x, float y, float z) => Kasten(v, d, new Vector3(mx, my, mz), new Vector3(x, 0, 0), new Vector3(0, y, 0), new Vector3(0, 0, z));
        /// Leiste von a nach b, für Rahmen, Hälse und Saiten
        static void Leiste(List<Vector3> v, List<int> d, Vector3 a, Vector3 b, float dick) { var r = (b - a) * .5f; var q = Vector3.Cross(r, Mathf.Abs(r.normalized.x) < .9f ? Vector3.right : Vector3.up).normalized * dick; Kasten(v, d, (a + b) * .5f, r, q, Vector3.Cross(r.normalized, q)); }
        /// Tür im Rahmen, steht einen Spalt offen. z ist oben, y die Tiefe.
        /// Weicher Quader, ein Meter Kantenlänge: Matratze, Decke. y ist oben.
        static Mesh Polster()
        {
            const int B = 14, L = 32; var v = new List<Vector3>(); var d = new List<int>(); float Q(float x) => Mathf.Sign(x) * Mathf.Pow(Mathf.Abs(x), .32f);
            for (int i = 0; i <= B; i++) for (int k = 0; k < L; k++) { float a = Mathf.PI * (i / (float)B - .5f), b = Mathf.PI * 2 * k / L; v.Add(new Vector3(Q(Mathf.Cos(a)) * Q(Mathf.Cos(b)), Q(Mathf.Sin(a)), Q(Mathf.Cos(a)) * Q(Mathf.Sin(b))) * .5f); }
            for (int i = 0; i < B; i++) for (int k = 0; k < L; k++) { int a = i * L + k, b = i * L + (k + 1) % L; d.AddRange(new[] { a, a + L, b, b, a + L, b + L }); }
            return Fertig(v, d);
        }
        /// Bettgestell: vier Pfosten, Wangen, hohes Kopfteil mit Bogen. z ist das Kopfende, y oben.
        static Mesh Bett()
        {
            var v = new List<Vector3>(); var d = new List<int>(); foreach (float s in new[] { -1f, 1f }) { Kasten(v, d, s * .60f, .52f, 1.08f, .05f, .52f, .05f); Kasten(v, d, s * .60f, 1.07f, 1.08f, .07f, .035f, .07f); Kasten(v, d, s * .60f, .30f, -1.08f, .05f, .30f, .05f); Kasten(v, d, s * .60f, .625f, -1.08f, .07f, .03f, .07f); Kasten(v, d, s * .60f, .27f, 0, .03f, .09f, 1.05f); }
            Kasten(v, d, 0, .27f, 0, .58f, .02f, 1.05f); Kasten(v, d, 0, .36f, -1.08f, .56f, .14f, .025f);
            for (int i = 0; i < 7; i++) { float x = (i - 3) * .158f, h = .44f + .16f * Mathf.Cos(x * 2.4f); Kasten(v, d, x, .22f + h, 1.08f, .073f, h, .022f + .006f * (i % 2)); }
            return Fertig(v, d);
        }
        static Mesh Tuer() { var v = new List<Vector3>(); var d = new List<int>(); foreach (float s in new[] { -1f, 1f }) Kasten(v, d, s * .27f, 0, .5f, .035f, .05f, .5f); Kasten(v, d, 0, 0, .98f, .32f, .055f, .035f); Kasten(v, d, 0, 0, .012f, .28f, .06f, .012f); var h = Quaternion.Euler(0, 0, 24); for (int i = 0; i < 4; i++) Kasten(v, d, h * new Vector3(.06f + i * .117f, 0, .48f) + Vector3.left * .235f, h * new Vector3(.054f, 0, 0), h * new Vector3(0, .016f + .004f * (i % 2), 0), new Vector3(0, 0, .455f)); foreach (float z in new[] { .24f, .74f }) Kasten(v, d, h * new Vector3(.235f, -.028f, z) + Vector3.left * .235f, h * new Vector3(.22f, 0, 0), h * new Vector3(0, .012f, 0), new Vector3(0, 0, .03f)); Kasten(v, d, h * new Vector3(.41f, -.045f, .5f) + Vector3.left * .235f, h * new Vector3(.018f, 0, 0), h * new Vector3(0, .03f, 0), new Vector3(0, 0, .045f)); return Fertig(v, d); }
        /// Tischmesser: schmale Schneide nach vorn, kurzer Griff. z ist vorn.
        static Mesh Messer() { var v = new List<Vector3>(); var d = new List<int>(); Vector3[] q = { new(-.045f, 0, 0), new(0, .014f, 0), new(.045f, 0, 0), new(0, -.014f, 0) }; var spitze = new Vector3(.02f, 0, .62f); for (int i = 0; i < 4; i++) { int j = (i + 1) % 4; var a = q[i] * .9f + Vector3.forward * .40f; var b = q[j] * .9f + Vector3.forward * .40f; Beide(v, d, q[i], q[j], b); Beide(v, d, q[i], b, a); Beide(v, d, a, b, spitze); } Kasten(v, d, 0, 0, -.015f, .055f, .022f, .018f); Kasten(v, d, 0, 0, -.18f, .026f, .020f, .15f); Kasten(v, d, 0, 0, -.345f, .034f, .026f, .018f); return Fertig(v, d); }
        /// Große Axt: Stiel entlang z, ein Blatt nach x mit gebogener Schneide.
        static Mesh Axt()
        {
            var v = new List<Vector3>(); var d = new List<int>(); Kasten(v, d, 0, 0, -.22f, .028f, .024f, .74f); Kasten(v, d, -.03f, 0, .40f, .075f, .05f, .10f); Vector3 K(int k) { float t = k / 7f * 2 - 1; return new Vector3(.42f - .10f * t * t, 0, .40f + .34f * t); } Vector3 N(int k, float s) { float t = k / 7f * 2 - 1; return new Vector3(.04f, .04f * s, .40f + .10f * t); }
            for (int k = 0; k < 7; k++) foreach (float s in new[] { -1f, 1f }) { Beide(v, d, N(k, s), N(k + 1, s), K(k + 1)); Beide(v, d, N(k, s), K(k + 1), K(k)); } return Fertig(v, d);
        }
        /// Gefällter Baum: liegt entlang z, unten die Kerbe, oben ein paar Aststümpfe.
        static Mesh Stamm() { var v = new List<Vector3>(); var d = new List<int>(); const int n = 9; Vector3 O(int i, int k) { k %= n; float a = k * 6.2832f / n, z = i / 6f, r = Mathf.Lerp(.115f, .055f, z) * (1 + .10f * Mathf.Sin(k * 4.7f + i * 1.9f)); return new Vector3(Mathf.Cos(a) * r, Mathf.Sin(a) * r, z + (i == 0 ? .05f * Mathf.Sin(a) : 0)); } for (int i = 0; i < 6; i++) for (int k = 0; k < n; k++) { Dreieck(v, d, O(i, k), O(i, k + 1), O(i + 1, k + 1)); Dreieck(v, d, O(i, k), O(i + 1, k + 1), O(i + 1, k)); } for (int k = 0; k < n; k++) { Dreieck(v, d, O(0, k + 1), O(0, k), new Vector3(0, 0, .03f)); Dreieck(v, d, O(6, k), O(6, k + 1), Vector3.forward); } for (int i = 0; i < 7; i++) { float z = .42f + i * .075f; var r = Quaternion.Euler(0, 0, i * 137) * Vector3.right; Leiste(v, d, new Vector3(0, 0, z) + r * .05f, new Vector3(0, 0, z + .10f) + r * (.26f - .02f * i), .012f); } return Fertig(v, d); }
        static Mesh Kissen() { var m = Rund((0, -.13f), (.16f, -.12f), (.27f, -.07f), (.32f, 0), (.27f, .07f), (.16f, .12f), (0, .13f)); var v = m.vertices; for (int i = 0; i < v.Length; i++) { float a = Mathf.Atan2(v[i].y, v[i].x), e = 1 + .22f * Mathf.Pow(Mathf.Sin(a * 2), 2); v[i] = new Vector3(v[i].x * e * 1.35f, v[i].y * e, v[i].z); } m.vertices = v; m.RecalculateNormals(); m.RecalculateBounds(); return m; }
        /// Boot mit Hals und Flügeln. z ist vorn, y oben.
        static Mesh Schwan() { var b = Boot(); var v = new List<Vector3>(b.vertices); var d = new List<int>(b.triangles); Vector3[] h = { new(0, .14f, .44f), new(0, .30f, .53f), new(0, .46f, .50f), new(0, .58f, .43f), new(0, .64f, .47f), new(0, .61f, .56f) }; for (int i = 0; i < h.Length - 1; i++) Leiste(v, d, h[i], h[i + 1], .032f - .003f * i); Leiste(v, d, h[5], new Vector3(0, .57f, .64f), .010f); foreach (float s in new[] { -1f, 1f }) for (int i = 0; i < 4; i++) { var a = new Vector3(s * .14f, .16f, .22f - i * .13f); var e = new Vector3(s * (.30f - .03f * i), .42f - .05f * i, .02f - i * .13f); Beide(v, d, a, e, a + new Vector3(0, .01f, -.17f)); } return Fertig(v, d); }
        /// Kleine Harfe. z ist oben, x vorn.
        static Mesh Harfe() { var v = new List<Vector3>(); var d = new List<int>(); Vector3 fuss = new(-.18f, 0, 0), knie = new(-.34f, 0, .74f), kopf = new(.30f, 0, .98f), bauch = new(.05f, 0, .80f); Leiste(v, d, fuss, knie, .055f); Leiste(v, d, knie, bauch, .035f); Leiste(v, d, bauch, kopf, .035f); Leiste(v, d, fuss + Vector3.right * .04f, new Vector3(.34f, 0, .55f), .030f); Leiste(v, d, new Vector3(.34f, 0, .55f), kopf, .030f); for (int i = 0; i < 7; i++) { float t = (i + 1) / 8f; Leiste(v, d, Vector3.Lerp(knie, fuss, t * .85f), Vector3.Lerp(new Vector3(-.25f, 0, .76f), new Vector3(.31f, 0, .90f), t), .005f); } return Fertig(v, d); }
        static Mesh Rad()
        {
            var v = new List<Vector3>(); var d = new List<int>(); for (int k = 0; k < 24; k++) { float a = k * .2618f, b = a + .2618f; Vector3 P(float w, float r, float y) => new(Mathf.Cos(w) * r, y, Mathf.Sin(w) * r); foreach (var (r1, y1, r2, y2) in new[] { (.40f, 0f, .47f, .05f), (.47f, .05f, .54f, 0f), (.54f, 0f, .47f, -.05f), (.47f, -.05f, .40f, 0f) }) { Beide(v, d, P(a, r1, y1), P(b, r1, y1), P(b, r2, y2)); Beide(v, d, P(a, r1, y1), P(b, r2, y2), P(a, r2, y2)); } if (k % 3 == 0) { Beide(v, d, P(a - .05f, .1f, 0), P(a + .05f, .1f, 0), P(a, .42f, 0)); Beide(v, d, P(a - .09f, .53f, 0), P(a + .09f, .53f, 0), P(a, .78f, 0)); } } return Fertig(v, d);
        }
        /// Rippe eines Schiffs: vom Kiel (Ursprung) nach außen und hoch, oben leicht nach innen. z ist oben.
        static Mesh Spante()
        {
            var v = new List<Vector3>(); var d = new List<int>(); Vector3 M(float t) => new(.52f * Mathf.Sin(t * 2.05f), 0, Mathf.Pow(t, 1.35f)); Vector3[] Q(float t) { var m = M(t); var h = (M(Mathf.Min(1, t + .02f)) - M(Mathf.Max(0, t - .02f))).normalized; var n = new Vector3(h.z, 0, -h.x) * Mathf.Lerp(.065f, .035f, t); var y = new Vector3(0, .045f, 0); return new[] { m + n + y, m - n + y, m - n - y, m + n - y }; }
            for (int k = 0; k < 9; k++) { var a = Q(k / 9f); var b = Q((k + 1) / 9f); for (int i = 0; i < 4; i++) { int j = (i + 1) % 4; Beide(v, d, a[i], a[j], b[j]); Beide(v, d, a[i], b[j], b[i]); } if (k == 8) { Beide(v, d, b[0], b[1], b[2]); Beide(v, d, b[0], b[2], b[3]); } } return Fertig(v, d);
        }
        /// Kleiner Rumpf mit einer Kerze darin. z ist vorn, y oben.
        static Mesh Boot()
        {
            var v = new List<Vector3>(); var d = new List<int>(); const int n = 10; float B(float t) => .17f * Mathf.Pow(Mathf.Max(0, Mathf.Sin(t * Mathf.PI)), .6f); Vector3 R(int k, float s) { float t = k / (float)n; return new Vector3(B(t) * s, .13f + .10f * Mathf.Pow(Mathf.Abs(t * 2 - 1), 2.4f), t - .5f); } Vector3 U(int k, float s) { float t = k / (float)n; return new Vector3(B(t) * s * .7f, .02f + .05f * Mathf.Pow(Mathf.Abs(t * 2 - 1), 3), (t - .5f) * .94f); } Vector3 K(int k) { float t = k / (float)n; return new Vector3(0, -.05f + .10f * Mathf.Pow(Mathf.Abs(t * 2 - 1), 3), (t - .5f) * .9f); }
            for (int k = 0; k < n; k++) foreach (float s in new[] { -1f, 1f }) { Beide(v, d, R(k, s), R(k + 1, s), U(k + 1, s)); Beide(v, d, R(k, s), U(k + 1, s), U(k, s)); Beide(v, d, U(k, s), U(k + 1, s), K(k + 1)); Beide(v, d, U(k, s), K(k + 1), K(k)); }
            for (int k = 0; k < 6; k++) { float a = k * 1.0472f, b = a + 1.0472f; Vector3 P(float w, float y, float r) => new(Mathf.Cos(w) * r, y, Mathf.Sin(w) * r); Beide(v, d, P(a, .0f, .035f), P(b, .0f, .035f), P(b, .22f, .035f)); Beide(v, d, P(a, .0f, .035f), P(b, .22f, .035f), P(a, .22f, .035f)); Beide(v, d, P(a, .22f, .035f), P(b, .22f, .035f), new Vector3(0, .32f, 0)); } return Fertig(v, d);
        }
        static Mesh Flach(int zacken, System.Func<int, float> r) { var v = new List<Vector3>(); var d = new List<int>(); int n = zacken * 2; for (int k = 0; k < n; k++) { Vector3 P(int q) { float a = q * 6.2832f / n; float x = r(q % n); return new Vector3(Mathf.Cos(a) * x, 0, Mathf.Sin(a) * x); } foreach (float y in new[] { .07f, -.07f }) Beide(v, d, new Vector3(0, y, 0), P(k), P(k + 1)); } return Fertig(v, d); }
        static Mesh Sichel() { var v = new List<Vector3>(); var d = new List<int>(); for (int k = 0; k < 14; k++) { Vector3 P(int q, bool aussen) { float t = q / 14f, a = Mathf.Lerp(-1.25f, 1.25f, t), b = Mathf.Sin(t * Mathf.PI) * .24f; float x = aussen ? 1 : 1 - b; return new Vector3(Mathf.Sin(a) * x, 0, Mathf.Cos(a) * x - .8f); } Beide(v, d, P(k, false), P(k, true), P(k + 1, true)); Beide(v, d, P(k, false), P(k + 1, true), P(k + 1, false)); } return Fertig(v, d); }
        static Mesh Fluegel() { var v = new List<Vector3>(); var d = new List<int>(); Vector3 a = new(0, 0, .16f), b = new(.55f, .05f, .22f), c = new(1.15f, 0, -.05f); for (int k = 0; k < 5; k++) { float t = k / 5f, u = (k + 1) / 5f; Vector3 O(float q) => q < .5f ? Vector3.Lerp(a, b, q * 2) : Vector3.Lerp(b, c, q * 2 - 1); Vector3 U(float q) => new(q * 1.02f, -.02f, -.34f + q * .12f); Beide(v, d, O(t), O(u), U((t + u) * .5f)); Beide(v, d, O(t), U((t + u) * .5f), U(Mathf.Max(0, t - .1f)) + new Vector3(0, 0, .07f)); } return Fertig(v, d); }
        static Mesh Tuch() { var v = new List<Vector3>(); var d = new List<int>(); Vector3 P(int x, int y) { float f = x / 6f; float zip = x == 6 && y % 2 == 1 ? -.16f : 0; return new Vector3(f * 1.25f + zip, -y * .24f - f * f * .10f, Mathf.Sin(f * 5.5f) * .10f * f); } for (int x = 0; x < 6; x++) for (int y = 0; y < 4; y++) { Beide(v, d, P(x, y), P(x + 1, y), P(x + 1, y + 1)); Beide(v, d, P(x, y), P(x + 1, y + 1), P(x, y + 1)); } return Fertig(v, d); }

        /// Ein bleibendes Stück für Diener, Fallen und Geschosse. Gehört dem Aufrufer.
        /// Welche Farbe ein gestelltes Stück hat, damit Mitspieler es genauso sehen
        static readonly System.Runtime.CompilerServices.ConditionalWeakTable<MeshRenderer, object> farben = new(); public static bool Kennt(MeshRenderer r) => farben.TryGetValue(r, out _); public static Color FarbeVon(MeshRenderer r) => farben.TryGetValue(r, out var c) ? (Color)c : Color.white;
        public static bool Gibt(string form) { try { return !string.IsNullOrEmpty(form) && Netz(form); } catch (System.Exception) { return false; } }
        public static Transform Stelle(Transform eltern, string form, Vector3 p, Quaternion lage, float gross, Color c)
        {
            var o = new GameObject(form); o.transform.SetParent(eltern, false); o.transform.localPosition = p; o.transform.localRotation = lage; o.transform.localScale = Vector3.one * gross; o.AddComponent<MeshFilter>().sharedMesh = Netz(form); var r = o.AddComponent<MeshRenderer>(); r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; Faerbe(r, form, c); farben.Add(r, c); return o.transform;
        }

        // ------------------------------------------------------------ Bewegte Stücke
        Teil Neu(string form, Color c, float gross, float dauer)
        {
            if (da.Count >= Hoechstens) return null; Teil b; if (frei.Count > 0) b = frei.Pop(); else { b = new Teil { g = new GameObject("Zauberstück") }; b.g.transform.SetParent(transform, false); b.f = b.g.AddComponent<MeshFilter>(); b.r = b.g.AddComponent<MeshRenderer>(); b.r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; }
            b.f.sharedMesh = Netz(form); Faerbe(b.r, form, c); b.t = 0; b.dauer = dauer; b.gross = gross; b.um = null; b.dreh = 0; b.fall = 0; b.g.SetActive(true); da.Add(b); return b;
        }
        /// Fliegt weg, fällt, wird kleiner.
        public static void Wirf(string form, Vector3 p, Vector3 v, Color c, float gross, float dauer, float fall = 9, float dreh = 400) { if (Funk.Fein) Nachtjahre.Netz.Neu(Post.Wirf).S(form).V(p).V(v).C(c).F(gross).F(dauer).F(fall).F(dreh).Lose(); using var _still = Funk.Still(); var b = I ? I.Neu(form, c, gross, dauer) : null; if (b == null) return; b.weise = Weise.Fliegt; b.von = p; b.v = v; b.fall = fall; b.dreh = dreh; b.achse = Random.onUnitSphere; b.lage = v.sqrMagnitude > .01f ? Quaternion.LookRotation(v) : Random.rotation; I.Stell(b); }
        /// Bricht aus dem Boden, steht, versinkt.
        public static void Wachse(string form, Vector3 p, Color c, float gross, float dauer, float neigung = 18) { if (Funk.Fein) Nachtjahre.Netz.Neu(Post.Wachse).S(form).V(p).C(c).F(gross).F(dauer).F(neigung).Lose(); using var _still = Funk.Still(); var b = I ? I.Neu(form, c, gross, dauer) : null; if (b == null) return; b.weise = Weise.Waechst; p.y = 0; b.von = p; b.lage = Quaternion.Euler(-90 + Random.Range(-neigung, neigung), Random.value * 360, 0); I.Stell(b); }
        /// Wie Wachse, aber genau in der gegebenen Lage. z des Netzes zeigt bei Euler(-90,0,0) nach oben.
        public static void Steige(string form, Vector3 p, Quaternion lage, Color c, float gross, float dauer, float hoch = 0) { if (Funk.Fein) Nachtjahre.Netz.Neu(Post.Steige).S(form).V(p).Q(lage).C(c).F(gross).F(dauer).F(hoch).Lose(); using var _still = Funk.Still(); var b = I ? I.Neu(form, c, gross, dauer) : null; if (b == null) return; b.weise = Weise.Waechst; p.y = -gross * .28f + hoch * gross; b.von = p; b.lage = lage; I.Stell(b); }
        /// Fällt auf eine Stelle und verschwindet beim Aufkommen.
        public static void Falle(string form, Vector3 von, Vector3 nach, Color c, float gross, float dauer, float dreh = 0) { if (Funk.Dran) Nachtjahre.Netz.Neu(Post.Falle).S(form).V(von).V(nach).C(c).F(gross).F(dauer).F(dreh).Lose(); using var _still = Funk.Still(); var b = I ? I.Neu(form, c, gross, dauer) : null; if (b == null) return; b.weise = Weise.Faellt; b.von = von; b.nach = nach; b.dreh = dreh; b.achse = Random.onUnitSphere; b.lage = Quaternion.LookRotation(nach - von); I.Stell(b); }
        /// Läuft auf einer Bahn um jemanden. v.x = Abstand, v.y = Höhe, v.z = Winkelgeschwindigkeit
        public static void Kreise(string form, Transform um, float abstand, float hoehe, float schnell, float anfang, Color c, float gross, float dauer) { if (Funk.Dran) Nachtjahre.Netz.Neu(Post.Kreise).S(form).U(Funk.Nr(um)).F(abstand).F(hoehe).F(schnell).F(anfang).C(c).F(gross).F(dauer).Lose(); using var _still = Funk.Still(); var b = I ? I.Neu(form, c, gross, dauer) : null; if (b == null) return; b.weise = Weise.Kreist; b.um = um; b.v = new Vector3(abstand, hoehe, schnell); b.fall = anfang; b.lage = Quaternion.identity; I.Stell(b); }
        public static void Leere() { if (!_i) return; foreach (var b in _i.da) { b.g.SetActive(false); _i.frei.Push(b); } _i.da.Clear(); }
        void Stell(Teil b)
        {
            float k = Mathf.Clamp01(b.t / b.dauer); var t = b.g.transform; float g = b.gross;
            switch (b.weise)
            {
                case Weise.Fliegt: { var p = b.von + b.v * b.t + Vector3.down * (b.fall * b.t * b.t * .5f); if (b.fall > 0 && p.y < .08f) p.y = .08f; t.SetPositionAndRotation(p, Quaternion.AngleAxis(b.dreh * Mathf.Min(b.t, .8f), b.achse) * b.lage); g *= k > .6f ? (1 - k) / .4f : 1; break; }
                case Weise.Waechst: { float h = b.t < .12f ? Mathf.Lerp(-.9f, .12f, b.t / .12f) : b.t < .2f ? Mathf.Lerp(.12f, 0, (b.t - .12f) / .08f) : k > .75f ? -(k - .75f) * 4 : 0; t.SetPositionAndRotation(b.von + Vector3.up * (h * b.gross + b.gross * .28f), b.lage); break; }
                case Weise.Faellt: t.SetPositionAndRotation(Vector3.Lerp(b.von, b.nach, k * k), Quaternion.AngleAxis(b.dreh * b.t, b.achse) * b.lage); break;
                case Weise.Kreist: { if (!b.um) { b.t = b.dauer; break; } float a = b.fall + b.v.z * b.t; var r = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)); t.SetPositionAndRotation(b.um.position + r * (b.v.x * Mathf.Min(1, b.t * 3)) + Vector3.up * (b.v.y + .15f * Mathf.Sin(a * 2)), Quaternion.LookRotation(new Vector3(-r.z, 0, r.x) * Mathf.Sign(b.v.z)) * Quaternion.Euler(0, 0, b.t * 160)); g *= Mathf.Min(1, (b.dauer - b.t) * 4); break; }
            }
            t.localScale = Vector3.one * Mathf.Max(.001f, g);
        }
        void Update() { float dt = Time.deltaTime; if (dt <= 0) return; for (int i = da.Count - 1; i >= 0; i--) { var b = da[i]; b.t += dt; if (b.t >= b.dauer) { b.g.SetActive(false); b.um = null; frei.Push(b); da[i] = da[^1]; da.RemoveAt(da.Count - 1); } else Stell(b); } }
    }
}
