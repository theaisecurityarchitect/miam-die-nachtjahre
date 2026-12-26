using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.RenderGraphModule;
using UnityEngine.Rendering.Universal;

namespace Nachtjahre
{
    /// Lichtdunst über dem ganzen Bild (Dunst.shader). Farbe, Höhe und Stärke setzt Lichtbild je Ort, die Schrittzahl steht je Grafikstufe im Renderer.
    public class Dunst : ScriptableRendererFeature
    {
        public Shader shader; [Range(4, 32)] public int schritte = 16; [Range(1, 4)] public int teiler = 2;
        [Unity.Scripting.LifecycleManagement.AutoStaticsCleanup] public static Color Farbe = new(.02f, .03f, .05f, .05f); [Unity.Scripting.LifecycleManagement.AutoStaticsCleanup] public static Vector4 Mass = new(1.2f, .5f, .5f, .006f); [Unity.Scripting.LifecycleManagement.AutoStaticsCleanup] public static bool An = true; [Unity.Scripting.LifecycleManagement.AutoStaticsCleanup] public static Light Held; // die Fackel des Helden hängt vor der Kamera und bekommt nur einen Hauch von Hof
        Material stoff; Lauf lauf;
        public override void Create() { lauf = new Lauf { renderPassEvent = RenderPassEvent.BeforeRenderingTransparents }; }
        public override void AddRenderPasses(ScriptableRenderer r, ref RenderingData d)
        {
            if (!An || !shader || d.cameraData.cameraType != CameraType.Game || d.cameraData.camera.targetTexture) return; if (!stoff) stoff = CoreUtils.CreateEngineMaterial(shader);
            lauf.stoff = stoff; lauf.schritte = schritte; lauf.teiler = teiler; lauf.ConfigureInput(ScriptableRenderPassInput.Depth); r.EnqueuePass(lauf);
        }
        protected override void Dispose(bool b) { CoreUtils.Destroy(stoff); stoff = null; }

        class Lauf : ScriptableRenderPass
        {
            const int Viele = 24; public Material stoff; public int schritte, teiler; readonly Vector4[] ort = new Vector4[Viele], farbe = new Vector4[Viele];
            static readonly int Pos = Shader.PropertyToID("_DunstPos"), Farben = Shader.PropertyToID("_DunstFarben"), Zahl = Shader.PropertyToID("_DunstZahl"), Schr = Shader.PropertyToID("_DunstSchritte"), Bild = Shader.PropertyToID("_DunstBild"), Ton = Shader.PropertyToID("_DunstFarbe"), Ma = Shader.PropertyToID("_DunstMass"), Klein = Shader.PropertyToID("_DunstBildchen");
            class Daten { public Material m; public int pass; }
            public override void RecordRenderGraph(RenderGraph g, ContextContainer c)
            {
                var res = c.Get<UniversalResourceData>(); var kam = c.Get<UniversalCameraData>(); var li = c.Get<UniversalLightData>(); if (!res.cameraDepthTexture.IsValid()) return;
                int n = 0; for (int k = 0; k < li.visibleLights.Length && n < Viele; k++) { var v = li.visibleLights[k]; if (k == li.mainLightIndex || v.lightType == LightType.Directional) continue; var p = v.localToWorldMatrix.GetColumn(3); ort[n] = new Vector4(p.x, p.y, p.z, v.range); farbe[n++] = v.finalColor * (v.light && v.light == Held ? .05f : 1); }
                stoff.SetVectorArray(Pos, ort); stoff.SetVectorArray(Farben, farbe); stoff.SetInteger(Zahl, n); stoff.SetInteger(Schr, schritte); stoff.SetInteger(Bild, Time.frameCount % 64); stoff.SetVector(Ton, Farbe); stoff.SetVector(Ma, Mass);
                var de = kam.cameraTargetDescriptor; var td = new TextureDesc(Mathf.Max(1, de.width / teiler), Mathf.Max(1, de.height / teiler)) { name = "Dunst", colorFormat = UnityEngine.Experimental.Rendering.GraphicsFormat.R16G16B16A16_SFloat, filterMode = FilterMode.Bilinear, wrapMode = TextureWrapMode.Clamp, clearBuffer = false }; var klein = g.CreateTexture(td);
                using (var b = g.AddRasterRenderPass<Daten>("Dunst rechnen", out var d)) { d.m = stoff; d.pass = 0; b.SetRenderAttachment(klein, 0, AccessFlags.WriteAll); b.UseTexture(res.cameraDepthTexture); if (res.mainShadowsTexture.IsValid()) b.UseTexture(res.mainShadowsTexture); b.UseAllGlobalTextures(true); b.SetGlobalTextureAfterPass(klein, Klein); b.SetRenderFunc(static (Daten q, RasterGraphContext x) => x.cmd.DrawProcedural(Matrix4x4.identity, q.m, q.pass, MeshTopology.Triangles, 3)); }
                using (var b = g.AddRasterRenderPass<Daten>("Dunst auflegen", out var d)) { d.m = stoff; d.pass = 1; b.SetRenderAttachment(res.activeColorTexture, 0); b.UseTexture(klein); b.UseTexture(res.cameraDepthTexture); b.UseAllGlobalTextures(true); b.SetRenderFunc(static (Daten q, RasterGraphContext x) => x.cmd.DrawProcedural(Matrix4x4.identity, q.m, q.pass, MeshTopology.Triangles, 3)); }
            }
        }
    }
}
