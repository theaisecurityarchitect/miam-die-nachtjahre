using Unity.Scripting.LifecycleManagement;
using UnityEngine;

namespace Nachtjahre
{
    /// Stein, Erz und Glut für die Zauberkörper. Die Bilder werden einmal gerechnet; Holz behält seine Maserung, Stein und Eisen bekommen eine eigene.
    public partial class Koerper
    {
        enum Stoffart { Holz, Leinen, Stein, Erz, Glut, Rinne, Schuppe }
        static Material stein, erz; const int Kante = 128;
        static Material Stein { get { if (!stein) stein = Abgeleitet("Zauberfels", .16f, 0, 1.25f, (h, riss, fleck) => { float k = .55f + .45f * h - .38f * riss; return new Color(k, k * (.97f + .03f * fleck), k * (.92f + .06f * fleck)); }); return stein; } }
        static Material Erz { get { if (!erz) erz = Abgeleitet("Zaubererz", .42f, .35f, 1.6f, (h, riss, fleck) => { float k = .60f + .40f * h - .22f * riss, rost = Mathf.SmoothStep(0, 1, (fleck - .52f) * 4); return Color.Lerp(new Color(k, k, k), new Color(k * 1.05f, k * .68f, k * .46f), rost * .75f); }); return erz; } }
        static float Wuerfel(int x, int y, int n, int s) { x = (x % n + n) % n; y = (y % n + n) % n; float a = Mathf.Sin(x * 127.1f + y * 311.7f + s * 74.7f) * 43758.5453f; return a - Mathf.Floor(a); }
        /// Kachelbares Rauschen, n Felder je Bildkante
        static float Rauschen(float u, float v, int n, int s) { u *= n; v *= n; int x = Mathf.FloorToInt(u), y = Mathf.FloorToInt(v); u -= x; v -= y; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); return Mathf.Lerp(Mathf.Lerp(Wuerfel(x, y, n, s), Wuerfel(x + 1, y, n, s), u), Mathf.Lerp(Wuerfel(x, y + 1, n, s), Wuerfel(x + 1, y + 1, n, s), u), v); }
        delegate Color Malt(float hoehe, float riss, float fleck);
        static Material Abgeleitet(string name, float glatt, float metall, float kachel, Malt male)
        {
            var m = new Material(Matt) { name = name, hideFlags = HideFlags.DontSave }; if (!m.HasProperty("_BaseMap")) return m; var bild = new Color[Kante * Kante]; var hoch = new float[Kante * Kante]; for (int y = 0; y < Kante; y++) for (int x = 0; x < Kante; x++)
            {
                float u = x / (float)Kante, v = y / (float)Kante, h = .5f * Rauschen(u, v, 5, 1) + .3f * Rauschen(u, v, 13, 2) + .2f * Rauschen(u, v, 34, 3), k = Mathf.Abs(Rauschen(u + .06f * h, v, 4, 5) - .5f), riss = Mathf.Clamp01(1 - k / .035f) * Mathf.Clamp01(Rauschen(u, v, 6, 6) * 2 - .6f); hoch[y * Kante + x] = h - .45f * riss; bild[y * Kante + x] = male(h, riss, Rauschen(u, v, 6, 9) * .65f + Rauschen(u, v, 19, 11) * .35f);
            }
            var t = new Texture2D(Kante, Kante, TextureFormat.RGBA32, true) { name = name, hideFlags = HideFlags.DontSave, wrapMode = TextureWrapMode.Repeat }; t.SetPixels(bild); t.Apply(true, true); m.SetTexture("_BaseMap", t); m.SetTextureScale("_BaseMap", Vector2.one * kachel);
            // Nur ersetzen, was der Grundstoff schon benutzt: Die Schlüsselwörter bleiben, sonst fehlt die Variante im Bau.
            if (m.HasProperty("_BumpMap") && m.GetTexture("_BumpMap"))
            {
                for (int y = 0; y < Kante; y++) for (int x = 0; x < Kante; x++) { float dx = hoch[y * Kante + (x + 1) % Kante] - hoch[y * Kante + (x + Kante - 1) % Kante], dy = hoch[(y + 1) % Kante * Kante + x] - hoch[(y + Kante - 1) % Kante * Kante + x]; var n = new Vector3(-dx * 3.2f, -dy * 3.2f, 1).normalized; bild[y * Kante + x] = new Color(1, n.y * .5f + .5f, 1, n.x * .5f + .5f); }
                var b = new Texture2D(Kante, Kante, TextureFormat.RGBA32, true, true) { name = name + " Relief", hideFlags = HideFlags.DontSave, wrapMode = TextureWrapMode.Repeat }; b.SetPixels(bild); b.Apply(true, true); m.SetTexture("_BumpMap", b);
            }
            if (m.HasProperty("_OcclusionMap") && m.GetTexture("_OcclusionMap")) m.SetTexture("_OcclusionMap", Texture2D.whiteTexture); if (m.HasProperty("_MetallicGlossMap") && m.GetTexture("_MetallicGlossMap")) { var g = new Texture2D(1, 1, TextureFormat.RGBA32, false, true) { name = name + " Glanz", hideFlags = HideFlags.DontSave }; g.SetPixel(0, 0, new Color(metall, 1, 0, glatt)); g.Apply(false, true); m.SetTexture("_MetallicGlossMap", g); m.SetFloat("_Smoothness", 1); } else { m.SetFloat("_Smoothness", glatt); m.SetFloat("_Metallic", metall); } return m;
        }
        static Stoffart Art(string form) => form switch
        {
            "stein" or "basalt" or "fels0" or "fels1" or "fels2" or "ofen" or "insel" or "huegel" => Stoffart.Stein,
            "amboss" or "hammer" or "torband" or "nagel" or "haken" or "kelle" or "glied" or "reif" or "kettenglied" or "lanze" or "winde" or "axt" or "geselltopf" or "gesellkupfer" or "stange" or "gelenk" or "fuss" => Stoffart.Erz,
            "glut" or "glutbett" or "auge" or "gesellglut" => Stoffart.Glut, "spalt" or "rinne0" or "rinne1" or "rinne2" or "ader0" or "ader1" => Stoffart.Rinne, "schuppe" => Stoffart.Schuppe,
            "kissen" or "polster" or "segel" or "segelschlaff" or "segelzeug" or "schlaffzeug" or "trommelfell" or "tau" or "taustueck" or "schlegel" or "tanne" => Stoffart.Leinen, _ => Stoffart.Holz
        };
        /// Stein und Eisen: das Bild von der Seite aufgelegt, die der Fläche am nächsten ist. So zieht es nirgends Streifen.
        static void Lege_auf(Mesh m) { var v = m.vertices; var n = m.normals; if (n.Length != v.Length) return; var uv = new Vector2[v.Length]; for (int i = 0; i < v.Length; i++) { float x = Mathf.Abs(n[i].x), y = Mathf.Abs(n[i].y), z = Mathf.Abs(n[i].z); uv[i] = z >= x && z >= y ? new Vector2(v[i].x, v[i].y) : x >= y ? new Vector2(v[i].y, v[i].z) : new Vector2(v[i].x, v[i].z); } m.uv = uv; m.RecalculateTangents(); }
    }

    /// Eine Rinne aus Glut oder Wasser am Boden: läuft vor, fließt, kühlt ab. Netze rinne0–2 (Gussrinne mit Erdwall) und ader0–1 (Riss, spitz zulaufend), einen Meter lang.
    [NoAutoStaticsCleanup] public class Glutbahn : MonoBehaviour
    {
        MeshRenderer r; MaterialPropertyBlock mpb; float t, lauf, dauer, lang; Color c;
        /// lauf: wie lange sie braucht, bis sie ganz da ist. breit: Faktor auf die Breite
        public static void Lege(string form, Vector3 p, Vector3 richtung, float lang, float breit, Color c, float lauf, float dauer, float spaeter = 0)
        { if (Funk.Dran) Netz.Neu(Post.Glutbahn).S(form).V(p).V(richtung).F(lang).F(breit).C(c).F(lauf).F(dauer).F(spaeter).Lose(); using var _still = Funk.Still();
            if (!Spiel.I.hallen) return; richtung.y = 0; if (richtung.sqrMagnitude < .01f) richtung = Vector3.forward; p.y = .03f + Random.value * .012f; var o = new GameObject("Glutbahn"); o.transform.SetParent(Spiel.I.hallen.transform, false); o.transform.SetPositionAndRotation(p, Quaternion.LookRotation(richtung)); o.transform.localScale = new Vector3(breit, Mathf.Min(1.4f, breit), lang); var b = o.AddComponent<Glutbahn>(); o.AddComponent<MeshFilter>().sharedMesh = Koerper.Netz(form); b.r = o.AddComponent<MeshRenderer>(); b.r.sharedMaterial = Glutdrache.Stoff; b.r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; b.r.receiveShadows = false; b.mpb = new MaterialPropertyBlock(); b.lang = lang; b.lauf = Mathf.Max(.05f, lauf); b.dauer = dauer; b.c = c; b.t = -spaeter; b.Zeige();
        }
        void Zeige() { float rest = dauer - t; var f = c; f.a = Mathf.Clamp01(rest * 1.2f); Glutdrache.Setze(r, mpb, f, 4, Mathf.Clamp01(t / lauf), Mathf.Clamp01(rest / Mathf.Max(.6f, dauer * .35f)), lang); }
        void Update() { t += Time.deltaTime; if (t >= dauer) { Destroy(gameObject); return; } Zeige(); }
    }
}
