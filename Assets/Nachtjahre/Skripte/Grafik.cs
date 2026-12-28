using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace Nachtjahre
{
    /// Grafikstufe, Bildrate und Schriftgröße. Alles liegt in den PlayerPrefs dieses Geräts und nie im Spielstand,
    /// damit ein über die Cloud geteilter Held nicht die Einstellungen des großen Rechners aufs Steam Deck trägt.
    [Unity.Scripting.LifecycleManagement.AutoStaticsCleanup] public static partial class Grafik
    {
        public static readonly string[] Stufen = { "Sparsam", "Ausgewogen", "Hoch" }, Takte = { "Bildschirm", "60", "45", "40", "30" }, Schriften = { "Normal", "Groß", "Sehr groß" }; static readonly int[] TaktZahl = { 0, 60, 45, 40, 30 }; static readonly float[] SchriftMal = { 1, 1.15f, 1.3f };
        public static int Stufe { get; private set; } public static int Takt { get; private set; } public static int Schrift { get; private set; } public static bool Halten { get; private set; } public static float Mal => SchriftMal[Schrift]; public static float Feinheit => rp ? rp.renderScale : 1;
        static UniversalRenderPipelineAsset rp; static int anfang = -1; static float grund, summe, ruhe, sperre, versuch; static int bilder; static readonly FrameTiming[] zeit = new FrameTiming[1];

        /// Macht die Orte ohne Licht heller, ohne dass etwas leichter wird.
        public static bool Aufhellen { get => PlayerPrefs.GetInt("aufhellen", 0) == 1; set { PlayerPrefs.SetInt("aufhellen", value ? 1 : 0); PlayerPrefs.Save(); } }
        public static void Beginne()
        {
            anfang = QualitySettings.GetQualityLevel(); bool klein = Geraet.Deck || SystemInfo.deviceType == DeviceType.Handheld; int hz = Hz(); Setze(PlayerPrefs.GetInt("stufe", klein || Schwach() ? 1 : 2), PlayerPrefs.GetInt("takt", klein ? hz % 60 == 0 ? 1 : hz % 45 == 0 ? 0 : 1 : 0), PlayerPrefs.GetInt("schrift", klein || Screen.height <= 800 ? 1 : 0), PlayerPrefs.GetInt("halten", 1) == 1, false);
        }
        static bool Schwach() => SystemInfo.graphicsMemorySize < 3500 || SystemInfo.graphicsDeviceName.Contains("Intel") && !SystemInfo.graphicsDeviceName.Contains("Arc"); static int Hz() => Mathf.Max(30, Mathf.RoundToInt((float)Screen.currentResolution.refreshRateRatio.value));

        public static void Setze(int stufe, int takt, int schrift, bool halten, bool merken = true)
        {
            Stufe = Mathf.Clamp(stufe, 0, Stufen.Length - 1); Takt = Mathf.Clamp(takt, 0, Takte.Length - 1); Schrift = Mathf.Clamp(schrift, 0, Schriften.Length - 1); Halten = halten;
            // Kopie statt Original: Die Feinheit ändert sich beim Spielen, die Datei im Projekt darf das nicht
            int q = System.Array.IndexOf(QualitySettings.names, Stufen[Stufe]); if (q >= 0) { if (rp) { int alt = QualitySettings.GetQualityLevel(); if (Vorlagen[alt]) QualitySettings.renderPipeline = Vorlagen[alt]; Object.Destroy(rp); } QualitySettings.SetQualityLevel(q, true); if (Vorlagen[q] == null) Vorlagen[q] = QualitySettings.renderPipeline as UniversalRenderPipelineAsset; rp = Object.Instantiate(Vorlagen[q]); QualitySettings.renderPipeline = rp; grund = rp.renderScale; }
            int n = TaktZahl[Takt], hz = Hz(); if (n == 0) { QualitySettings.vSyncCount = 1; Application.targetFrameRate = -1; } else if (hz % n == 0 && hz / n <= 4) { QualitySettings.vSyncCount = hz / n; Application.targetFrameRate = -1; } else { QualitySettings.vSyncCount = 0; Application.targetFrameRate = n; }
            foreach (var l in neben) if (l) l.shadows = Stufe > 1 ? LightShadows.Soft : LightShadows.None; summe = ruhe = 0; bilder = 0; sperre = 3; versuch = 12; if (!merken) return; PlayerPrefs.SetInt("stufe", Stufe); PlayerPrefs.SetInt("takt", Takt); PlayerPrefs.SetInt("schrift", Schrift); PlayerPrefs.SetInt("halten", Halten ? 1 : 0); PlayerPrefs.Save();
        }
        /// Ein Punktlicht zeichnet die Umgebung sechsmal. Auf dem Steam Deck kostet das 4 ms, darum wirft unterhalb von „Hoch“ nur die Fackel des Helden Schatten.
        public static void Nebenschatten(Light l) { neben.RemoveAll(x => !x); neben.Add(l); l.shadows = Stufe > 1 ? LightShadows.Soft : LightShadows.None; }
        static readonly System.Collections.Generic.List<Light> neben = new();
        static readonly UniversalRenderPipelineAsset[] Vorlagen = new UniversalRenderPipelineAsset[8];
        /// Beim Verlassen gehört die Einstellung wieder dem Projekt
        public static void Ende() { if (!rp) return; int q = QualitySettings.GetQualityLevel(); if (Vorlagen[q]) QualitySettings.renderPipeline = Vorlagen[q]; Object.Destroy(rp); rp = null; if (anfang >= 0) QualitySettings.SetQualityLevel(anfang, true); }

        /// Hält die Bildrate: Schafft die Grafikkarte das Ziel nicht, wird das 3D-Bild in kleinen Schritten gröber, die Schrift bleibt immer scharf.
        public static void Pruefe()
        {
            float dt = Time.unscaledDeltaTime; if (!rp || dt > .25f) return; if (sperre > 0) { sperre -= dt; return; } summe += dt; bilder++; ruhe += dt; if (summe < 1) return;
            float ms = 1000 * summe / bilder, ziel = 1000f / (TaktZahl[Takt] == 0 ? Mathf.Min(Geraet.Deck ? 90 : 60, Hz()) : TaktZahl[Takt]); summe = 0; bilder = 0; if (!Halten) { if (rp.renderScale != grund) rp.renderScale = grund; return; }
            FrameTimingManager.CaptureFrameTimings(); float gpu = FrameTimingManager.GetLatestTimings(1, zeit) > 0 ? (float)zeit[0].gpuFrameTime : 0; Entscheide(ms, gpu, ziel);
        }
        static void Entscheide(float ms, float gpu, float ziel)
        {
            float f = rp.renderScale, min = Mathf.Min(grund, .5f);
            if (ms > ziel * (QualitySettings.vSyncCount > 0 ? 1.04f : 1.12f)) // im Bildschirmtakt ist jedes verpasste Bild ein sichtbarer Ruck
                { ruhe = 0; if (gpu > 0 && gpu < ziel * .8f || f <= min + .001f) return; rp.renderScale = Mathf.Max(min, f - .08f); sperre = 1; versuch = Mathf.Min(120, versuch * 1.5f); }
            else if (f < grund && ruhe > versuch && (gpu <= 0 || gpu < ziel * .72f)) { rp.renderScale = Mathf.Min(grund, f + .08f); sperre = 1; ruhe = 0; }
        }
    }
}
