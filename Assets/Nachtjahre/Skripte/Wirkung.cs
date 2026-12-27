using System.Collections.Generic;
using UnityEngine;

namespace Nachtjahre
{
    public enum Zeichen { Schein, Welle, Hieb, Warnkreis, Netz, Strahl, Warnbahn, Siegel }

    /// Alle sichtbaren Wirkungen: Funken, Wellen, Hiebspuren, Warnzeichen, kurze Lichter. Alles aus Vorräten, nichts wird im Kampf neu angelegt.
    [Unity.Scripting.LifecycleManagement.AutoStaticsCleanup] public partial class Wirkung : MonoBehaviour
    {
        static Wirkung i; ParticleSystem funken, glut, rauch, splitter; Mesh flach, hoch, bahn;
        class Bild : Funkbar { public GameObject g; public MeshFilter netz; public MeshRenderer r; public float t, dauer, wachs, deckung; public Vector3 gr; public Zeichen art; public Color f; public float winkel; public Transform an; public bool halten, band; }
        public static void Leere() { if (Spiel.I && Spiel.I.spieler) Spiel.I.spieler.Aufhoeren(); Geschoss.AlleWeg(); Zone.AlleWeg(); Koerper.Leere(); Pracht.Leere(); foreach (var b in i.bilder) { b.halten = false; b.t = 1; b.dauer = .5f; } foreach (var b in i.blitze) { b.t = 1; b.dauer = .5f; } foreach (var p in new[] { i.funken, i.glut, i.rauch, i.splitter }) p.Clear(); }
        class Blitz { public Light l; public float t, dauer, stark; }
        readonly List<Bild> bilder = new(); readonly Stack<Bild> frei = new(); readonly List<Blitz> blitze = new(); readonly Stack<Blitz> freiB = new(); MaterialPropertyBlock mpb;
        static readonly int Farbe = Shader.PropertyToID("_Farbe"), Art = Shader.PropertyToID("_Art"), Lauf = Shader.PropertyToID("_Lauf"), Winkel = Shader.PropertyToID("_Winkel"), Deckung = Shader.PropertyToID("_Deckung"), Saat = Shader.PropertyToID("_Saat");

        void Awake()
        {
            i = this; mpb = new MaterialPropertyBlock();
            flach = Viereck(true); hoch = Viereck(false); bahn = Viereck(true); bahn.uv = new Vector2[] { new(0, .02f), new(1, .02f), new(1, .22f), new(0, .22f) };
            funken = System("Funken", Bestand.I.leuchten ? Bestand.I.flamme : null, true); glut = System("Glut", Bestand.I.flamme, false); rauch = System("Rauch", Bestand.I.rauch, false); splitter = System("Splitter", Bestand.I.rauch, true);
            var m = funken.main; m.gravityModifier = .7f; m = splitter.main; m.gravityModifier = 1.6f; m = glut.main; m.gravityModifier = -.04f;
        }
        static Mesh Viereck(bool boden)
        {
            var m = new Mesh { name = boden ? "Boden" : "Hoch" };
            m.vertices = boden ? new Vector3[] { new(-1, 0, -1), new(1, 0, -1), new(1, 0, 1), new(-1, 0, 1) } : new Vector3[] { new(-1, 0, 0), new(1, 0, 0), new(1, 2, 0), new(-1, 2, 0) };
            m.uv = new Vector2[] { new(0, 0), new(1, 0), new(1, 1), new(0, 1) }; m.triangles = new[] { 0, 2, 1, 0, 3, 2 }; m.RecalculateBounds(); return m;
        }
        ParticleSystem System(string n, Material mat, bool gestreckt)
        {
            var g = new GameObject(n); g.transform.SetParent(transform, false); var p = g.AddComponent<ParticleSystem>(); p.Stop();
            var m = p.main; m.simulationSpace = ParticleSystemSimulationSpace.World; m.maxParticles = 3000; m.playOnAwake = false; m.startSpeed = 0;
            var e = p.emission; e.enabled = false; var sh = p.shape; sh.enabled = false;
            var c = p.colorOverLifetime; c.enabled = true; var gr = new Gradient(); gr.SetKeys(new[] { new GradientColorKey(Color.white, 0), new GradientColorKey(Color.white, 1) }, new[] { new GradientAlphaKey(0, 0), new GradientAlphaKey(1, .12f), new GradientAlphaKey(.8f, .5f), new GradientAlphaKey(0, 1) }); c.color = gr;
            var s = p.sizeOverLifetime; s.enabled = true; s.size = new ParticleSystem.MinMaxCurve(1, gestreckt ? AnimationCurve.Linear(0, 1, 1, .2f) : AnimationCurve.Linear(0, .5f, 1, 1.5f));
            var l = p.limitVelocityOverLifetime; l.enabled = true; l.dampen = .08f; l.limit = 1.5f;
            var r = g.GetComponent<ParticleSystemRenderer>(); r.sharedMaterial = mat; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; if (gestreckt) { r.renderMode = ParticleSystemRenderMode.Stretch; r.velocityScale = .045f; r.lengthScale = 1.4f; } return p;
        }

        public static void Funken(Vector3 p, Color f, int n, float tempo = 6, float gross = .09f, Vector3 richtung = default)
        { if (Funk.Fein) Netz.Neu(Post.Funken).V(p).C(f).U(n).F(tempo).F(gross).V(richtung).Lose(); using var _still = Funk.Still();
            if (!i) return; var e = new ParticleSystem.EmitParams { startColor = f };
            for (int k = 0; k < n; k++) { e.position = p + Random.insideUnitSphere * .15f; var v = Random.onUnitSphere; v.y = Mathf.Abs(v.y); e.velocity = (v + richtung) * tempo * Random.Range(.4f, 1.2f); e.startLifetime = Random.Range(.25f, .7f); e.startSize = gross * Random.Range(.6f, 1.4f); i.funken.Emit(e, 1); }
        }
        public static void Glut(Vector3 p, Color f, int n, float weit = .5f, float gross = .7f, float dauer = .5f, float steigt = 1)
        { if (Funk.Fein) Netz.Neu(Post.Glut).V(p).C(f).U(n).F(weit).F(gross).F(dauer).F(steigt).Lose(); using var _still = Funk.Still();
            if (!i) return; var e = new ParticleSystem.EmitParams { startColor = f };
            for (int k = 0; k < n; k++) { e.position = p + Random.insideUnitSphere * weit; e.velocity = Random.insideUnitSphere * .6f + Vector3.up * steigt * Random.Range(.5f, 1.4f); e.startLifetime = dauer * Random.Range(.6f, 1.3f); e.startSize = gross * Random.Range(.6f, 1.3f); e.rotation = Random.value * 360; i.glut.Emit(e, 1); }
        }
        public static void Rauch(Vector3 p, Color f, int n, float weit = .6f, float gross = 1.4f, float dauer = 1.4f)
        { if (Funk.Fein) Netz.Neu(Post.Rauch).V(p).C(f).U(n).F(weit).F(gross).F(dauer).Lose(); using var _still = Funk.Still();
            if (!i) return; var e = new ParticleSystem.EmitParams { startColor = f };
            for (int k = 0; k < n; k++) { e.position = p + Random.insideUnitSphere * weit; e.velocity = Random.insideUnitSphere * .9f + Vector3.up * .5f; e.startLifetime = dauer * Random.Range(.6f, 1.3f); e.startSize = gross * Random.Range(.6f, 1.3f); i.rauch.Emit(e, 1); }
        }
        public static void Splitter(Vector3 p, Color f, int n, float tempo = 5)
        { if (Funk.Fein) Netz.Neu(Post.Splitter).V(p).C(f).U(n).F(tempo).Lose(); using var _still = Funk.Still();
            if (!i) return; var e = new ParticleSystem.EmitParams { startColor = f };
            for (int k = 0; k < n; k++) { e.position = p + Random.insideUnitSphere * .2f; var v = Random.onUnitSphere; v.y = Mathf.Abs(v.y) * 1.2f; e.velocity = v * tempo * Random.Range(.4f, 1.1f); e.startLifetime = Random.Range(.4f, .9f); e.startSize = Random.Range(.06f, .16f); i.splitter.Emit(e, 1); }
        }

        /// Bodenzeichen oder Hiebspur. Rückgabe erlaubt vorzeitiges Ende über Ende().
        public static object Zeichne(Zeichen art, Vector3 p, float radius, Color f, float dauer, float gier = 0, float winkel = 100, float laenge = 0, Transform an = null, bool halten = false)
        {
            ushort id = 0; if (Funk.Dran) { if (halten || an) id = Funk.Griff(); Netz.Neu(Post.Zeichne).U(id).B((int)art).V(p).F(radius).C(f).F(dauer).F(gier).F(winkel).F(laenge).U(Funk.Nr(an)).J(halten); Netz.Lege(halten || dauer > 1.5f || art is Zeichen.Warnkreis or Zeichen.Warnbahn); }
            if (!i) return null; Bild b;
            if (i.frei.Count > 0) b = i.frei.Pop(); else { var g = new GameObject("Zeichen"); g.transform.SetParent(i.transform, false); b = new Bild { g = g, netz = g.AddComponent<MeshFilter>(), r = g.AddComponent<MeshRenderer>() }; b.r.sharedMaterial = Bestand.I.leuchten; b.r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; b.r.receiveShadows = false; }
            b.Funk = id; b.g.SetActive(true); b.netz.sharedMesh = art == Zeichen.Strahl ? i.hoch : i.flach; b.band = false; b.art = art; b.t = 0; b.dauer = dauer; b.f = f; b.winkel = winkel; b.an = an; b.halten = halten;
            b.g.transform.SetPositionAndRotation(p + Vector3.up * (art == Zeichen.Hieb ? 1.05f : art == Zeichen.Strahl ? 0 : .06f), Quaternion.Euler(0, art == Zeichen.Strahl ? 45 : gier, 0));
            b.g.transform.localScale = laenge > 0 ? new Vector3(radius, art == Zeichen.Strahl ? laenge : 1, art == Zeichen.Strahl ? 1 : laenge) : Vector3.one * radius; b.winkel = winkel; i.bilder.Add(b); i.Setze(b); return b;
        }
        /// Leuchtendes Band zwischen zwei Punkten im Raum: Strahl, Faden, Blitzast. Mit halten bleibt es, bis Ende() kommt, und folgt über Fuehre().
        public static object Band(Vector3 a, Vector3 b, float breite, Color f, float dauer, bool halten = false)
        {
            ushort id = 0; if (halten ? Funk.Dran : Funk.Fein) { if (halten) id = Funk.Griff(); Netz.Neu(Post.Band).U(id).V(a).V(b).F(breite).C(f).F(dauer).J(halten); Netz.Lege(halten); } using var _still = Funk.Still();
            if (Zeichne(Zeichen.Strahl, a, breite, f, dauer, 0, 100, 0, null, halten) is not Bild k) return null; k.Funk = id; k.netz.sharedMesh = i.bahn; k.band = true; Lege(k, a, b, breite); i.Setze(k); return k;
        }
        public static void Fuehre(object o, Vector3 a, Vector3 b, float breite) { if (o is not Bild k || !k.band) return; if (k.Funk != 0 && Netz.Takt && Netz.Zuhoerer) Netz.Neu(Post.Fuehre).U(k.Funk).V(a).V(b).F(breite).Lose(); Lege(k, a, b, breite); }
        /// Das Band dreht seine breite Seite zur Kamera, sonst wäre es von oben nur ein Strich.
        static void Lege(Bild k, Vector3 a, Vector3 b, float breite)
        {
            var d = b - a; float l = d.magnitude; if (l < .01f) { d = Vector3.forward; l = .01f; } var zur = Spiel.I.kamera ? -Spiel.I.kamera.transform.forward : Vector3.up; var oben = Vector3.ProjectOnPlane(zur, d); k.g.transform.SetPositionAndRotation((a + b) * .5f, Quaternion.LookRotation(d, oben.sqrMagnitude > .001f ? oben : Vector3.up)); k.g.transform.localScale = new Vector3(breite, 1, l * .5f);
        }
        /// Blitz mit Knicken und einem hellen Kern
        public static void Zickzack(Vector3 a, Vector3 b, float breite, Color f, float dauer = .22f)
        { if (Funk.Fein) Netz.Neu(Post.Zickzack).V(a).V(b).F(breite).C(f).F(dauer).Lose(); using var _still = Funk.Still();
            float l = Vector3.Distance(a, b); int n = Mathf.Clamp(Mathf.CeilToInt(l / 1.1f), 2, 9); var vor = a; for (int k = 1; k <= n; k++) { var q = Vector3.Lerp(a, b, k / (float)n); if (k < n) q += Random.insideUnitSphere * Mathf.Min(.45f, l * .12f); Band(vor, q, breite, f, dauer); Band(vor, q, breite * .35f, Color.Lerp(f, Color.white, .7f) * 1.6f, dauer * .7f); vor = q; }
        }
        /// Nimmt ein Zeichen vorzeitig weg, wenn es noch an diesem Träger hängt.
        public static void Loese(object o, Transform an) { if (o is Bild b && b.an == an) { Funk.Ende(b); b.an = null; b.halten = false; b.t = Mathf.Max(b.t, b.dauer - .25f); } }
        public static void Ende(object o) { if (o is Bild b && b.halten) { Funk.Ende(b); b.halten = false; b.t = Mathf.Max(b.t, b.dauer - .25f); } }
        /// Bild eines Mitspielers führen, ohne es weiterzusagen
        internal static void FuehreFern(object o, Vector3 a, Vector3 b, float breite) { if (o is Bild k && k.band) Lege(k, a, b, breite); }
        internal static void EndeFern(object o) { if (o is Bild b) { b.Funk = 0; b.an = null; b.halten = false; b.t = Mathf.Max(b.t, b.dauer - .25f); } }
        void Setze(Bild b)
        {
            float k = Mathf.Clamp01(b.t / b.dauer), d = b.art is Zeichen.Netz or Zeichen.Siegel or Zeichen.Strahl ? Mathf.Clamp01(b.t * 5) * Mathf.Clamp01((b.dauer - b.t) * 4) : 1; if (b.halten) d = Mathf.Clamp01(b.t * 4); if (b.band) d = b.halten ? .85f + .15f * Mathf.Sin(b.t * 37) : 1 - k * k;
            mpb.SetColor(Farbe, b.art == Zeichen.Strahl ? b.f * d : b.f); mpb.SetFloat(Art, (int)b.art); mpb.SetFloat(Lauf, b.halten ? 0 : k); mpb.SetFloat(Winkel, b.winkel); mpb.SetFloat(Deckung, d); mpb.SetFloat(Saat, b.g.GetHashCode() % 97 * .13f); b.r.SetPropertyBlock(mpb);
        }

        public static void Licht(Vector3 p, Color f, float stark, float weit, float dauer)
        { if (Funk.Fein) Netz.Neu(Post.Licht).V(p).C(f).F(stark).F(weit).F(dauer).Lose(); using var _still = Funk.Still();
            if (!i) return; Blitz b;
            if (i.freiB.Count > 0) b = i.freiB.Pop(); else { var g = new GameObject("Blitzlicht"); g.transform.SetParent(i.transform, false); b = new Blitz { l = g.AddComponent<Light>() }; b.l.type = LightType.Point; b.l.shadows = LightShadows.None; }
            b.l.transform.position = p; b.l.color = f; b.l.range = weit; b.stark = stark; b.dauer = dauer; b.t = 0; b.l.enabled = true; b.l.intensity = 0; i.blitze.Add(b);
        }

        void Update()
        {
            float dt = Time.deltaTime;
            for (int k = bilder.Count - 1; k >= 0; k--)
            {
                var b = bilder[k]; b.t += dt; if (b.an) b.g.transform.position = b.an.position + Vector3.up * .06f;
                if (b.t >= b.dauer && !b.halten) { b.g.SetActive(false); b.an = null; b.band = false; b.Funk = 0; frei.Push(b); bilder.RemoveAt(k); } else Setze(b);
            }
            // Viele helle Zauber zugleich dürfen den Helden nicht ausbrennen: Was bei ihm ankommt, hat eine Obergrenze.
            float an = 0; if (blitze.Count > 0 && Spiel.I && Spiel.I.spieler) { var h = Spiel.I.spieler.transform.position + Vector3.up; foreach (var b in blitze) { float q = Mathf.Max(0, 1 - b.t / b.dauer), w = (b.l.transform.position - h).sqrMagnitude; if (w < b.l.range * b.l.range) an += b.stark * q * q * b.l.color.grayscale / Mathf.Max(1, w); } } float mass = an > 5 ? 5 / an : 1;
            for (int k = blitze.Count - 1; k >= 0; k--)
            {
                var b = blitze[k]; b.t += dt; float q = 1 - b.t / b.dauer; if (q <= 0) { b.l.enabled = false; freiB.Push(b); blitze.RemoveAt(k); } else b.l.intensity = b.stark * q * q * mass;
            }
        }

        /// Dauerhafte Flamme aus Zungen und Funken.
        public static ParticleSystem Flamme(Transform eltern, Vector3 p, float g, Color? kern = null)
        {
            var o = new GameObject("Flamme"); o.transform.SetParent(eltern, false); o.transform.localPosition = p; var f = kern ?? new Color(1f, .46f, .13f);
            ParticleSystem Bau(string n, float rate, Vector2 leben, Vector2 gr, float steig, float weit, Color c, bool streck)
            {
                var q = new GameObject(n); q.transform.SetParent(o.transform, false); var s = q.AddComponent<ParticleSystem>(); s.Stop(); var m = s.main; m.startLifetime = new(leben.x, leben.y); m.startSize = new(gr.x * g, gr.y * g); m.startSpeed = 0; m.startColor = c; m.maxParticles = 60; m.simulationSpace = ParticleSystemSimulationSpace.World; m.startRotation = new(0, 6.28f); m.cullingMode = ParticleSystemCullingMode.PauseAndCatchup;
                var e = s.emission; e.rateOverTime = rate; var sh = s.shape; sh.shapeType = ParticleSystemShapeType.Sphere; sh.radius = weit * g; var v = s.velocityOverLifetime; v.enabled = true; v.space = ParticleSystemSimulationSpace.World; v.y = new(steig * g * .7f, steig * g * 1.2f); v.x = new(-.15f * g, .15f * g); v.z = new(-.15f * g, .15f * g);
                var sz = s.sizeOverLifetime; sz.enabled = true; sz.size = new(1, new AnimationCurve(new(0, .5f), new(.25f, 1), new(1, .05f))); var cl = s.colorOverLifetime; cl.enabled = true; var gr2 = new Gradient(); gr2.SetKeys(new[] { new GradientColorKey(new Color(1, 1, .85f), 0), new GradientColorKey(Color.white, .3f), new GradientColorKey(new Color(1, .5f, .4f), 1) }, new[] { new GradientAlphaKey(0, 0), new GradientAlphaKey(1, .15f), new GradientAlphaKey(0, 1) }); cl.color = gr2;
                var r = q.GetComponent<ParticleSystemRenderer>(); r.sharedMaterial = Bestand.I.flamme; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; if (streck) { r.renderMode = ParticleSystemRenderMode.Stretch; r.velocityScale = .06f; r.lengthScale = 1; } s.Play(); return s;
            }
            Bau("Zungen", 22, new(.45f, .85f), new(.42f, .75f), 1.5f, .16f, f, false); Bau("Kern", 12, new(.25f, .5f), new(.25f, .42f), 1.0f, .08f, Color.Lerp(f, new Color(1, .92f, .6f), .6f), false); return Bau("Funkenflug", 4, new(.8f, 1.8f), new(.03f, .06f), 2.0f, .2f, f * 1.4f, true);
        }
    }
}
