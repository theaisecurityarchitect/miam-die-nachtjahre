using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Nachtjahre
{
    /// Der Held im Rucksack: echte Figur in echter Ausrüstung, weit unter den Hallen, mit eigener Kamera und eigenem Licht.
    /// Läuft nur, solange die Tafel offen ist, und zeichnet höchstens 30-mal in der Sekunde.
    public class Puppe : MonoBehaviour
    {
        const int Ebene = 30; const float Takt = 1f / 30; static readonly Vector3 Ort = new(0, -400, 0);
        public RenderTexture Bild { get; private set; }
        Camera auge; Figur figur; string wer; float dreh, drehIst, naechstes, nah, nahIst; bool mondAn; Light schein;

        public static Puppe Neu() { var p = new GameObject("Puppe").AddComponent<Puppe>(); p.transform.position = Ort; p.Baue(); return p; }
        void Baue()
        {
            Bild = new RenderTexture(1000, 930, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { name = "Puppe", antiAliasing = 1 }; Bild.Create();
            var g = new GameObject("Auge"); g.transform.SetParent(transform, false); auge = g.AddComponent<Camera>(); auge.enabled = false; auge.targetTexture = Bild; auge.cullingMask = 1 << Ebene; auge.clearFlags = CameraClearFlags.SolidColor; auge.backgroundColor = new Color(.012f, .015f, .027f); auge.fieldOfView = 24; auge.nearClipPlane = .5f; auge.farClipPlane = 14; auge.depth = -10;
            var d = auge.GetUniversalAdditionalCameraData(); d.renderPostProcessing = true; d.renderShadows = false; d.requiresDepthOption = CameraOverrideOption.Off; d.requiresColorOption = CameraOverrideOption.Off; if (Spiel.I.kamera) Spiel.I.kamera.cullingMask &= ~(1 << Ebene);
            Podest(Bestand.I.T(Bestand.I.Name("S_", "BodenA")).stoffe[0]);
            Licht(new Vector3(-1.7f, 2.9f, -2.5f), new Color(1f, .86f, .70f), 9, 8); Licht(new Vector3(2.2f, 1.6f, -1.7f), new Color(.50f, .66f, 1f), 4.5f, 7); Licht(new Vector3(1.3f, 2.7f, 1.9f), new Color(.60f, .80f, 1f), 13, 7); schein = Licht(new Vector3(-1.3f, 1.2f, 1.6f), new Color(1f, .7f, .4f), 7, 6);
        }
        /// Rundes Podest aus zwei Stufen. Es liegt ganz im Bild, darum gibt es keinen Boden, der irgendwo abbricht.
        void Podest(Material stoff)
        {
            const int N = 64; var profil = new[] { new Vector2(0, 0), new Vector2(.60f, 0), new Vector2(.60f, 0), new Vector2(.625f, -.02f), new Vector2(.625f, -.02f), new Vector2(.625f, -.09f), new Vector2(.625f, -.09f), new Vector2(.75f, -.09f), new Vector2(.75f, -.09f), new Vector2(.775f, -.11f), new Vector2(.775f, -.11f), new Vector2(.775f, -.22f) }; int R = N + 1; var v = new Vector3[profil.Length * R]; var uv = new Vector2[v.Length]; var d = new System.Collections.Generic.List<int>();
            for (int i = 0; i < profil.Length; i++) for (int k = 0; k < R; k++) { float a = k * Mathf.PI * 2 / N; v[i * R + k] = new Vector3(Mathf.Cos(a) * profil[i].x, profil[i].y, Mathf.Sin(a) * profil[i].x); uv[i * R + k] = i is 5 or 11 || i is 4 or 10 ? new Vector2(k * 2f / N, profil[i].y * .5f) : new Vector2(v[i * R + k].x, v[i * R + k].z) * .5f; }
            for (int i = 0; i + 1 < profil.Length; i++) { if (profil[i] == profil[i + 1]) continue; for (int k = 0; k < N; k++) { int a = i * R + k, b = a + 1, c = a + R, e = c + 1; if (i > 0) { d.Add(a); d.Add(b); d.Add(c); } d.Add(b); d.Add(e); d.Add(c); } }
            podest = new Mesh { name = "Podest", vertices = v, uv = uv }; podest.SetTriangles(d, 0); podest.RecalculateNormals(); podest.RecalculateTangents(); podest.RecalculateBounds(); var g = new GameObject("Podest"); g.transform.SetParent(transform, false); g.AddComponent<MeshFilter>().sharedMesh = podest; g.AddComponent<MeshRenderer>().sharedMaterial = stoff;
        }
        Mesh podest; Light Licht(Vector3 p, Color f, float s, float w) { var l = new GameObject("Licht").AddComponent<Light>(); l.transform.SetParent(transform, false); l.transform.localPosition = p; l.type = LightType.Point; l.color = f; l.intensity = s; l.range = w; l.shadows = LightShadows.None; return l; }

        /// Zeigt den Helden, wie er jetzt angezogen ist. Darf nach jeder Änderung gerufen werden.
        public void Zeige(Held h)
        {
            string s = h.name + h.haus + h.klasse; gameObject.SetActive(true); if (s != wer || !figur)
            {
                wer = s; if (figur) DestroyImmediate(figur.gameObject); figur = Instantiate(Bestand.I.Figur(h.Klasse.figur), transform).GetComponent<Figur>(); figur.transform.localPosition = Vector3.zero; figur.Hausfarbe(Daten.Farbe(h.Haus.farbe));
                figur.animator.updateMode = AnimatorUpdateMode.UnscaledTime; figur.animator.cullingMode = AnimatorCullingMode.AlwaysAnimate; dreh = drehIst = 0;
            }
            figur.Lauf("Stehen"); Kleider.Ziehe(figur, h); schein.color = Color.Lerp(Daten.I.ElementFarbe(h.Klasse.element), Color.white, .2f); SetzeEbene(transform); naechstes = 0;
        }
        static void SetzeEbene(Transform t) { t.gameObject.layer = Ebene; for (int i = 0; i < t.childCount; i++) SetzeEbene(t.GetChild(i)); }
        public void Weg() { if (auge) auge.enabled = false; gameObject.SetActive(false); }
        public void Drehe(float grad) => dreh += grad;
        public void Naeher(float d) => nah = Mathf.Clamp01(nah + d);

        void OnEnable() { RenderPipelineManager.beginCameraRendering += Vorher; RenderPipelineManager.endCameraRendering += Nachher; }
        void OnDisable() { RenderPipelineManager.beginCameraRendering -= Vorher; RenderPipelineManager.endCameraRendering -= Nachher; }
        /// Mond und Sonne der Halle sollen die Puppe nicht mitfärben
        void Vorher(ScriptableRenderContext _, Camera c) { if (c != auge || !Spiel.I || !Spiel.I.mond) return; mondAn = Spiel.I.mond.enabled; Spiel.I.mond.enabled = false; }
        void Nachher(ScriptableRenderContext _, Camera c) { if (c == auge && Spiel.I && Spiel.I.mond) Spiel.I.mond.enabled = mondAn; }

        void LateUpdate()
        {
            if (!figur) return; float dt = Time.unscaledDeltaTime, k = 1 - Mathf.Exp(-dt * 10); drehIst = Mathf.Lerp(drehIst, dreh, k); nahIst = Mathf.Lerp(nahIst, nah, k); figur.transform.localRotation = Quaternion.Euler(0, 180 + drehIst + Mathf.Sin(Time.unscaledTime * .5f) * 5, 0);
            var ziel = new Vector3(0, Mathf.Lerp(.96f, 1.42f, nahIst), 0); auge.transform.localPosition = ziel + new Vector3(0, .28f, -Mathf.Lerp(5.4f, 2.9f, nahIst)); auge.transform.LookAt(transform.position + ziel); naechstes -= dt; auge.enabled = naechstes <= 0; if (auge.enabled) naechstes = Mathf.Max(0, naechstes + Takt);
        }
        void OnDestroy() { if (podest) Destroy(podest); if (!Bild) return; Bild.Release(); Destroy(Bild); }
    }
}
