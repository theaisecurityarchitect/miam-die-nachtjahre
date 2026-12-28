using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Nachtjahre
{
    /// Was ein Ort über Mond und Umgebungslicht hinaus braucht: Dunst, Spiegelung und Farbgebung. Wird nach jeder Stimmung aufgerufen.
    [Unity.Scripting.LifecycleManagement.AutoStaticsCleanup] public static partial class Lichtbild
    {
        static Cubemap himmel; static VolumeProfile eigen;
        public static void Setze(string ort, int strecke, Light mond)
        {
            bool tag = ort == "fluss"; var nebel = RenderSettings.fogColor;
            // Dunst: Farbe des Nebels, Dichte am Boden; Höhe, Himmelslicht, Punktlichter, Grunddichte
            (float boden, float hoch, float strahl, float hof, float grund, float hell) = ort switch
            {
                "kueste" => (.10f, 1.3f, .55f, .30f, .010f, 1.6f), "fluss" => strecke == 0 ? (.045f, 1.5f, .16f, .25f, .006f, .55f) : (.085f, 1.7f, .16f, .25f, .009f, .60f), "feste" => (.085f, 1.6f, .55f, .26f, .014f, 1.2f), "heer" => (.075f, 1.2f, .42f, .30f, .009f, 1.4f),
                "berg" => (.060f, 1.0f, .45f, .34f, .013f, 1.5f), "taurosto" => (.095f, 1.3f, .50f, .28f, .010f, 1.5f), "messer" => (.055f, 1.1f, .40f, .26f, .011f, 1.4f), "hof" => (.045f, .8f, .55f, .26f, .009f, 1.5f), "mornosto" => (.060f, 1.4f, .50f, .26f, .014f, 1.2f), "schlund" => (.080f, .9f, .55f, .34f, .012f, 1.7f), "nandemar" => (.055f, 1.1f, .55f, .34f, .009f, 1.5f),
                "spiegel" => (.075f, .7f, .60f, .34f, .009f, 1.7f),
                "ungwemar" => (.060f, 1.2f, .50f, .34f, .010f, 1.5f), "tempel" => (.060f, 1.3f, .45f, .28f, .011f, 1.4f), "fron" => (.070f, 1.0f, .60f, .32f, .011f, 1.6f), _ => (.070f, .9f, .60f, .30f, .010f, 2.0f)
            };
            var f = nebel * hell; f.a = boden; Dunst.Farbe = f; Dunst.Mass = new Vector4(hoch, strahl, hof * .45f, grund * .6f); Spiegel(mond, tag); Farben(ort, strecke);
        }

        /// Ein kleiner Himmel nur für Spiegelungen: ohne ihn bleiben Rüstung, Marmor und nasser Stein stumpf. Der helle Saum gegenüber der Kamera zeichnet Kanten nach.
        static void Spiegel(Light mond, bool tag)
        {
            const int N = 32; if (!himmel) himmel = new Cubemap(N, TextureFormat.RGBAHalf, true) { name = "Spiegelhimmel", hideFlags = HideFlags.DontSave, filterMode = FilterMode.Trilinear }; Color o = RenderSettings.ambientSkyColor, h = RenderSettings.ambientEquatorColor, u = RenderSettings.ambientGroundColor; var ml = -mond.transform.forward; var mf = mond.color * Mathf.Min(mond.intensity, 2.2f); var kam = Spiel.I && Spiel.I.kamera ? Vector3.ProjectOnPlane(Spiel.I.kamera.transform.forward, Vector3.up).normalized : Vector3.forward; var px = new Color[N * N];
            for (int s = 0; s < 6; s++)
            {
                for (int y = 0; y < N; y++) for (int x = 0; x < N; x++)
                {
                    float a = (x + .5f) / N * 2 - 1, b = (y + .5f) / N * 2 - 1; var d = (s switch { 0 => new Vector3(1, -b, -a), 1 => new Vector3(-1, -b, a), 2 => new Vector3(a, 1, b), 3 => new Vector3(a, -1, -b), 4 => new Vector3(a, -b, 1), _ => new Vector3(-a, -b, -1) }).normalized;
                    var c = d.y > 0 ? Color.Lerp(h, o, Mathf.Sqrt(d.y)) : Color.Lerp(h, u, Mathf.Sqrt(-d.y)); c *= tag ? 1.2f : 1.5f; float saum = Mathf.Pow(Mathf.Clamp01(Vector3.Dot(new Vector3(d.x, 0, d.z).normalized, kam)), 2) * Mathf.Exp(-Mathf.Pow((d.y - .12f) / .22f, 2)); c += (o + mf * .22f) * (saum * (tag ? .8f : 1.6f)); float m = Mathf.Clamp01(Vector3.Dot(d, ml)); c += mf * (Mathf.Pow(m, 60) * 2.2f + Mathf.Pow(m, 6) * .22f); c.a = 1; px[y * N + x] = c;
                }
                himmel.SetPixels(px, (CubemapFace)s);
            }
            himmel.Apply(true); RenderSettings.defaultReflectionMode = DefaultReflectionMode.Custom; RenderSettings.customReflectionTexture = himmel; RenderSettings.reflectionIntensity = 1;
        }

        /// Jeder Ort bekommt seine eigene Farbgebung; die Datei im Projekt bleibt unberührt.
        static void Farben(string ort, int strecke)
        {
            if (!eigen) { var v = Object.FindAnyObjectByType<Volume>(); if (!v) return; eigen = v.profile; }
            Vector4 T(float r, float g, float b, float w = 0) => new(r, g, b, w); var (tief, licht, saett, hell) = ort switch
            {
                "kueste" => (T(.84f, .97f, 1.16f), T(1.06f, 1.0f, .90f), 10f, .50f), "fluss" => strecke == 0 ? (T(.92f, .98f, 1.10f), T(1.10f, 1.0f, .84f), 14f, .95f) : (T(.94f, 1.0f, 1.08f), T(1.05f, 1.0f, .92f), 8f, .85f), "feste" => (T(.90f, .92f, 1.14f), T(1.10f, .98f, .84f), 10f, .45f), "heer" => (T(.86f, .95f, 1.16f), T(1.08f, 1.0f, .88f), 10f, .50f),
                "berg" => (T(1.0f, .94f, 1.02f), T(1.10f, 1.0f, .82f), 8f, .50f), "taurosto" => (T(.86f, 1.0f, 1.08f), T(1.05f, 1.02f, .88f), 12f, .50f), "messer" => (T(.88f, .90f, 1.18f), T(1.08f, .98f, .86f), 8f, .50f), "hof" => (T(.94f, .92f, 1.12f), T(1.07f, 1.0f, .88f), 10f, .45f), "mornosto" => (T(.90f, .92f, 1.14f), T(1.10f, .99f, .84f), 9f, .50f), "schlund" => (T(.84f, .94f, 1.18f), T(1.02f, 1.0f, .94f), 6f, .55f), "nandemar" => (T(.86f, .92f, 1.18f), T(1.10f, 1.0f, .84f), 9f, .50f),
                "spiegel" => (T(.88f, .98f, 1.16f), T(1.06f, 1.0f, .90f), 4f, .85f),
                "tempel" => (T(.90f, .92f, 1.14f), T(1.08f, 1.0f, .88f), 3f, .50f), "fron" => (T(.90f, .97f, 1.12f), T(1.04f, 1.0f, .94f), 2f, .55f), _ => (T(.88f, .92f, 1.16f), T(1.07f, 1.0f, .88f), 10f, .55f)
            };
            if (eigen.TryGet<ShadowsMidtonesHighlights>(out var s)) { s.shadows.Override(tief); s.highlights.Override(licht); } if (eigen.TryGet<ColorAdjustments>(out var c)) { c.saturation.Override(saett); c.postExposure.Override(hell + (Grafik.Aufhellen && Nachtwerk.Ort(ort) ? .45f : 0)); }
        }
    }
}
