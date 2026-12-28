using System.Collections.Generic;
using Unity.Scripting.LifecycleManagement;
using UnityEngine;

namespace Nachtjahre
{
    /// Körper aus Schatten oder Nebel: eine vorhandene Figur, der nur der leuchtende Rand bleibt. Stoffe werden je Farbe einmal angelegt.
    [NoAutoStaticsCleanup]
    public static class Schatten
    {
        static readonly Dictionary<(Material, Color, bool), Material> stoffe = new(); static Shader shader; static readonly int Schein = Shader.PropertyToID("_Schein"), Kraft = Shader.PropertyToID("_Kraft"), Hoehe = Shader.PropertyToID("_Hoehe"), Bild = Shader.PropertyToID("_BaseMap");
        public static Shader Nebel { get { if (!shader) foreach (var r in Bestand.I.Figur("Schemen").GetComponentsInChildren<Renderer>()) if (r.sharedMaterial && r.sharedMaterial.HasProperty(Schein)) { shader = r.sharedMaterial.shader; break; } return shader; } }
        /// schwarz: innen ist nichts zu sehen, auch kein Gesicht. waffe: behält, was sie in der Hand hat.
        public static Figur Zieh(string vorlage, Transform eltern, Color schein, bool schwarz, bool waffe = false, float kraft = 1.5f)
        {
            var f = Object.Instantiate(Bestand.I.Figur(vorlage), eltern).GetComponent<Figur>(); if (!waffe && f.waffe) f.waffe.SetActive(false); foreach (var r in f.GetComponentsInChildren<Renderer>()) { r.sharedMaterial = Stoff(r.sharedMaterial, schein, schwarz, kraft); r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; } f.Sammle(); f.Kammer = vorlage; f.Schattenhaft = true; f.Schwarz = schwarz; f.Schein = schein; f.Kraft = kraft; return f;
        }
        /// Dasselbe für eine Figur, die schon angezogen ist: jedes Stück Rüstung wird zum Umriss.
        public static void Umhuelle(Figur f, Color schein, bool schwarz, float kraft)
        {
            if (f.TryGetComponent<Garderobe>(out var g)) g.enabled = false; // sie färbt jedes Stück einzeln, und ihr Schein heißt genauso wie der des Umrisses
            foreach (var r in f.GetComponentsInChildren<Renderer>(true)) { r.SetPropertyBlock(null); if (r is ParticleSystemRenderer) { r.enabled = false; continue; } var l = r.sharedMaterials; for (int i = 0; i < l.Length; i++) l[i] = Stoff(l[i], schein, schwarz, kraft); r.sharedMaterials = l; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; } f.Sammle(); f.Schattenhaft = true; f.Schwarz = schwarz; f.Schein = schein; f.Kraft = kraft;
        }
        /// Für Körper, die keine Figur sind: eigenes Bild, leuchtender Rand. hoehe: bis wohin sie unten im Nebel stehen
        public static Material Geist(Texture bild, Color schein, float kraft, float hoehe) { var m = new Material(Nebel ? Nebel : Bestand.I.geist.shader) { name = "Geistbild" }; if (!Nebel) return m; m.SetTexture(Bild, bild); m.SetColor(Schein, schein); m.SetFloat(Kraft, kraft); m.SetFloat(Hoehe, hoehe); return m; }
        static Material Stoff(Material q, Color schein, bool schwarz, float kraft)
        {
            if (!Nebel) return q; var k = (schwarz ? null : q, schein, schwarz); if (stoffe.TryGetValue(k, out var m) && m) return m; m = new Material(Nebel) { name = "Schatten" }; m.SetTexture(Bild, schwarz || !q || !q.HasProperty(Bild) ? Texture2D.blackTexture : q.GetTexture(Bild)); m.SetColor(Schein, schein); m.SetFloat(Kraft, kraft); m.SetFloat(Hoehe, schwarz ? .55f : .95f); return stoffe[k] = m;
        }
    }

    /// Ein Schatten, der stehen bleibt, während der Held schon weg ist. Feinde in seiner Nähe schlagen auf ihn ein und treffen den Helden schlechter.
    [NoAutoStaticsCleanup]
    public class Trugbild : MonoBehaviour
    {
        static readonly List<Trugbild> da = new(); Spieler sp; Faehigkeit f; Figur figur; Wildtier tier; float t, takt, weit;
        public static void Stelle(Spieler sp, Faehigkeit f, Vector3 p, Vector3 r, float dauer, string art = null)
        {
            for (int i = da.Count - 1; i >= 0; i--) if (!da[i]) da.RemoveAt(i); while (da.Count >= 5) da[0].Ende(false); p.y = 0; var o = new GameObject("Trugbild"); o.transform.SetParent(Spiel.I.hallen.transform, false); o.transform.SetPositionAndRotation(p, Quaternion.LookRotation(r)); var b = o.AddComponent<Trugbild>(); b.sp = sp; b.f = f; b.t = dauer * (1 + sp.held.Regel("trugdauer")); b.weit = Mathf.Max(3.5f, f.radius); if (art != null) b.tier = Wildtier.Baue(art, o.transform, 1, f.Farbe); if (!b.tier) { b.figur = Schatten.Zieh(sp.held.Klasse.figur, o.transform, f.Farbe, f.element == "dunkel", true, 2.1f); b.figur.Lauf("Bereit"); } da.Add(b); Leib.An(o); Wirkung.Zeichne(Zeichen.Siegel, p, f.radius, f.Farbe * .8f, dauer);
        }
        /// Jedes Trugbild wirft mit, dorthin, wohin der Held wirft.
        public static void Werfen(Spieler s, Faehigkeit f, Vector3 ort, float mal) { for (int i = 0; i < da.Count; i++) { var b = da[i]; if (!b || b.sp != s) continue; var p = b.transform.position; var r = ort - p; r.y = 0; if (r.sqrMagnitude < .1f) r = b.transform.forward; b.transform.rotation = Quaternion.LookRotation(r); if (b.figur) b.figur.Tat("Schnitt", .4f); s.Mitwurf(p, r.normalized, f, mal); } }
        /// Anteil des Schadens, der noch durchkommt, solange ein Schatten in der Nähe steht
        public static float Schutz(Spieler s) { float z = 0; for (int i = 0; i < da.Count; i++) if (da[i] && da[i].sp == s && (da[i].transform.position - s.transform.position).sqrMagnitude < 196) z = Mathf.Max(z, da[i].f.R("wegsteck")); return 1 - z; }
        void Update()
        {
            float dt = Time.deltaTime; if (dt <= 0 || Spiel.I.Pausiert) return; if (!sp || sp.tot) { Ende(false); return; } if ((t -= dt) <= 0) { Ende(true); return; } if (sp.held.Regel("m_gastzimmer") > 0) sp.Lockt(transform.position, weit, 3, dt); if ((takt -= dt) > 0) return; takt = .4f; var p = transform.position; var l = sp.Hol(p, weit); for (int i = 0; i < l.Count; i++) sp.Getaeuscht(l[i]); if (l.Count > 0) { if (figur) figur.Blitz(.8f); else if (tier) tier.Schlag(.35f); transform.rotation = Quaternion.LookRotation(Vector3.ProjectOnPlane(l[0].transform.position - p, Vector3.up) + Vector3.forward * .001f); Wirkung.Rauch(p + Vector3.up, new Color(.07f, .04f, .12f, .6f), 2, .4f, 1.1f, .8f); } sp.Gib(l);
        }
        void Ende(bool wirkt) { da.Remove(this); var p = transform.position; Wirkung.Rauch(p + Vector3.up, new Color(.07f, .04f, .12f, .8f), 12, .5f, 1.6f, 1.1f); if (wirkt) { float z = f.R("sprengung"); if (z > 0) sp.Sprenge(p, weit, f, z, 1); z = f.R("heimkehr"); if (z > 0) sp.Heimkehr(p, z, f); sp.Zerfallen(f, p); } if (tier) Wildtier.Gib(tier); Destroy(gameObject); }
        public static void AlleWeg() { for (int i = da.Count - 1; i >= 0; i--) if (da[i]) { if (da[i].tier) Wildtier.Gib(da[i].tier); Destroy(da[i].gameObject); } da.Clear(); }
    }
}
