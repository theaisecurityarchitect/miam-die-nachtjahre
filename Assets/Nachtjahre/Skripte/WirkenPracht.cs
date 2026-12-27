using System.Collections.Generic;
using Unity.Scripting.LifecycleManagement;
using UnityEngine;

namespace Nachtjahre
{
    /// Bild der Zauber je Stoff in drei Schritten: Ansatz (Kraft sammelt sich), Wucht (Einschlag mit Front, Kuppel, Licht, Teilchen), Rest (was am Boden bleibt).
    /// Die Formen rechnet Shader/WirkungFormen.hlsl. Alles kommt aus Vorräten.
    [NoAutoStaticsCleanup]
    public class Pracht : MonoBehaviour
    {
        public enum Stoff { Feuer, Eis, Erde, Sturm, Licht, Dunkel, Gewebe, Blut, Gift, Schwarzfeuer, Nebel, Laub } enum Bild { Boden, Front, Schlag, Ansatz, Saeule, Schnitt, Huelle }
        const int Hoechstens = 110, Reste = 24; static Pracht _i; static Pracht I => _i ? _i : Spiel.I ? _i = Spiel.I.gameObject.AddComponent<Pracht>() : null;
        class Stueck { public GameObject g; public MeshFilter netz; public MeshRenderer r; public Bild art; public Stoff stoff; public Color c; public float t, dauer, saat, winkel, kraft, r0, r1; public Transform an; public bool haelt; public int nr; }
        readonly List<Stueck> da = new(); readonly Stack<Stueck> frei = new(); Material stoff; MaterialPropertyBlock mpb; Mesh flach, hoch, bildschirm, kugel; int reste, zaehler; readonly ParticleSystem[] teile = new ParticleSystem[8];
        static readonly int FarbeP = Shader.PropertyToID("_Farbe"), ArtP = Shader.PropertyToID("_Art"), StoffP = Shader.PropertyToID("_Stoff"), LaufP = Shader.PropertyToID("_Lauf"), WinkelP = Shader.PropertyToID("_Winkel"), SaatP = Shader.PropertyToID("_Saat"), KraftP = Shader.PropertyToID("_Kraft");

        public static Stoff Von(string element) => element switch { "feuer" => Stoff.Feuer, "eis" => Stoff.Eis, "erde" => Stoff.Erde, "sturm" => Stoff.Sturm, "licht" => Stoff.Licht, "gewebe" => Stoff.Gewebe, _ => Stoff.Dunkel };
        /// Blut, Gift, Schwarzes Feuer, Nebel und Laub sind eigene Stoffe, auch wenn sie zu einem Element zählen.
        public static Stoff Von(Faehigkeit f) { var o = f.stamm ?? f.form; if (Formstoff.Von(o, f.element) is { } e) return e; if (!string.IsNullOrEmpty(o)) { if (o.StartsWith("blut")) return Stoff.Blut; if (o is "giftpfeil" or "giftdorn" or "pilze" or "samen" or "beet") return Stoff.Gift; if (o is "russklinge" or "asche" or "russ") return Stoff.Dunkel; } return Von(f.element); }

        // ------------------------------------------------------------ Aufbau
        void Awake()
        {
            mpb = new MaterialPropertyBlock(); var s = Resources.Load<Shader>("WirkungKraft"); if (!s || !s.isSupported) { Debug.LogWarning("WirkungKraft fehlt, Zauber bleiben schlicht"); return; } stoff = new Material(s) { name = "Zauberkraft" };
            flach = Viereck(new(-1, 0, -1), new(1, 0, -1), new(1, 0, 1), new(-1, 0, 1)); hoch = Viereck(new(-1, 0, 0), new(1, 0, 0), new(1, 1, 0), new(-1, 1, 0)); bildschirm = Viereck(new(-1, -1, 0), new(1, -1, 0), new(1, 1, 0), new(-1, 1, 0)); var q = GameObject.CreatePrimitive(PrimitiveType.Sphere); kugel = q.GetComponent<MeshFilter>().sharedMesh; Destroy(q);
            var ts = Resources.Load<Shader>("WirkungTeilchen"); if (!ts || !ts.isSupported) return; for (int k = 0; k < 8; k++) teile[k] = System(k, ts);
        }
        static Mesh Viereck(Vector3 a, Vector3 b, Vector3 c, Vector3 d) { var m = new Mesh { name = "Zauberfläche", vertices = new[] { a, b, c, d }, uv = new Vector2[] { new(0, 0), new(1, 0), new(1, 1), new(0, 1) }, triangles = new[] { 0, 2, 1, 0, 3, 2 } }; m.RecalculateNormals(); m.RecalculateBounds(); return m; }
        ParticleSystem System(int form, Shader s)
        {
            var g = new GameObject("Zauberteilchen " + form); g.transform.SetParent(transform, false); var p = g.AddComponent<ParticleSystem>(); p.Stop(); var m = p.main; m.simulationSpace = ParticleSystemSimulationSpace.World; m.maxParticles = 420; m.playOnAwake = false; m.startSpeed = 0; m.gravityModifier = form switch { 0 => -.12f, 1 => .9f, 3 => -.02f, 5 => 1.7f, 6 => .10f, 7 => -.12f, _ => 0 }; var e = p.emission; e.enabled = false; var sh = p.shape; sh.enabled = false;
            var gr = p.sizeOverLifetime; gr.enabled = true; gr.size = new ParticleSystem.MinMaxCurve(1, form == 3 ? AnimationCurve.EaseInOut(0, .45f, 1, 1.6f) : form is 0 or 7 ? new AnimationCurve(new Keyframe(0, .5f), new Keyframe(.3f, 1), new Keyframe(1, .55f)) : AnimationCurve.Linear(0, 1, 1, .5f)); var l = p.limitVelocityOverLifetime; l.enabled = form != 5; l.dampen = .09f; l.limit = form is 0 or 7 ? 2.2f : form == 6 ? 1.6f : 1; if (form is 1 or 4 or 6) { var d = p.rotationOverLifetime; d.enabled = true; d.z = new ParticleSystem.MinMaxCurve(-3, 3); }
            var r = g.GetComponent<ParticleSystemRenderer>(); r.sharedMaterial = new Material(s) { name = "Zauberteilchen " + form }; r.sharedMaterial.SetFloat("_Form", form); r.sharedMaterial.SetFloat("_Kraft", form is 3 or 5 or 6 or 7 ? 1 : 1.7f); r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.SetActiveVertexStreams(new List<ParticleSystemVertexStream> { ParticleSystemVertexStream.Position, ParticleSystemVertexStream.Color, ParticleSystemVertexStream.UV, ParticleSystemVertexStream.AgePercent, ParticleSystemVertexStream.StableRandomX }); return p;
        }

        // ------------------------------------------------------------ Stücke
        static Stueck Neu(Bild art, Stoff s, Vector3 p, Quaternion lage, Vector3 gross, Color c, float dauer, float kraft = 1)
        {
            var i = I; if (!i || !i.stoff || i.da.Count >= Hoechstens) return null; Stueck b; if (i.frei.Count > 0) b = i.frei.Pop(); else { b = new Stueck { g = new GameObject("Zauberbild") }; b.g.transform.SetParent(i.transform, false); b.netz = b.g.AddComponent<MeshFilter>(); b.r = b.g.AddComponent<MeshRenderer>(); b.r.sharedMaterial = i.stoff; b.r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; b.r.receiveShadows = false; }
            b.netz.sharedMesh = art switch { Bild.Schlag => i.bildschirm, Bild.Saeule => i.hoch, Bild.Huelle => i.kugel, _ => i.flach }; b.art = art; b.stoff = s; b.c = c; b.t = 0; b.dauer = Mathf.Max(.05f, dauer); b.saat = Random.value * 5; b.winkel = 2; b.kraft = kraft; b.an = null; b.haelt = false; b.r0 = b.r1 = 0; b.nr = ++i.zaehler; var t = b.g.transform; t.SetPositionAndRotation(p, lage); t.localScale = gross; b.g.SetActive(true); i.da.Add(b); if (art == Bild.Boden) i.reste++; i.Setze(b); return b;
        }
        void Setze(Stueck b)
        {
            float l = b.t / b.dauer; if (b.haelt) { float rest = b.dauer - b.t; l = rest < .7f ? 1 - rest / .7f * .62f : Mathf.Min(.38f, b.t * .3f); } if (b.art == Bild.Huelle) { float k = 1 - Mathf.Pow(1 - l, 3); b.g.transform.localScale = Vector3.one * Mathf.Lerp(b.r0, b.r1, k) * 2; }
            mpb.SetColor(FarbeP, b.c); mpb.SetFloat(ArtP, (int)b.art); mpb.SetFloat(StoffP, (int)b.stoff); mpb.SetFloat(LaufP, l); mpb.SetFloat(WinkelP, b.winkel); mpb.SetFloat(SaatP, b.saat); mpb.SetFloat(KraftP, b.kraft); b.r.SetPropertyBlock(mpb);
        }
        void Update()
        {
            float dt = Time.deltaTime; if (dt <= 0) return; for (int k = da.Count - 1; k >= 0; k--) { var b = da[k]; b.t += dt; if (b.an) { var p = b.an.position; b.g.transform.position = new Vector3(p.x, b.g.transform.position.y, p.z); } if (b.t >= b.dauer) Weg(k); else Setze(b); }
        }
        void Weg(int k) { var b = da[k]; if (b.art == Bild.Boden) reste--; b.g.SetActive(false); b.an = null; frei.Push(b); da[k] = da[^1]; da.RemoveAt(da.Count - 1); }
        public static void Leere() { if (!_i) return; for (int k = _i.da.Count - 1; k >= 0; k--) _i.Weg(k); foreach (var p in _i.teile) if (p) p.Clear(); }
        static Quaternion ZurKamera(float dreh = 0) => Spiel.I.kamera ? Spiel.I.kamera.transform.rotation * Quaternion.Euler(0, 0, dreh) : Quaternion.identity;
        static Quaternion Aufrecht() { if (!Spiel.I.kamera) return Quaternion.identity; var v = Vector3.ProjectOnPlane(Spiel.I.kamera.transform.forward, Vector3.up); return v.sqrMagnitude > .01f ? Quaternion.LookRotation(v) : Quaternion.identity; }

        // ------------------------------------------------------------ Teilchen
        /// form: 0 Flammenzunge, 1 Eissplitter, 2 Glanzstern, 3 Staubballen, 4 Faden, 5 Tropfen, 6 Blatt, 7 schwarze Flammenzunge
        public static void Teile(int form, Vector3 p, Color c, int n, float weit, float gross, float dauer, Vector3 v, float streu)
        { if (Funk.Fein) Netz.Neu(Post.Teile).U(form).V(p).C(c).U(n).F(weit).F(gross).F(dauer).V(v).F(streu).Lose(); using var _still = Funk.Still();
            var i = I; var s = i ? i.teile[form] : null; if (!s) return; var e = new ParticleSystem.EmitParams(); for (int k = 0; k < n; k++) { e.position = p + Random.insideUnitSphere * weit; var w = Random.insideUnitSphere * streu; if (form is 1 or 5) w.y = Mathf.Abs(w.y) * 1.3f; e.velocity = v * Random.Range(.6f, 1.2f) + w; e.startLifetime = dauer * Random.Range(.65f, 1.3f); e.startSize = gross * Random.Range(.6f, 1.35f); e.startColor = c; e.rotation = form is 0 or 2 or 5 or 7 ? 0 : Random.value * 360; s.Emit(e, 1); }
        }
        /// Teilchen, die zum Stoff passen. stark 1 = gewöhnlicher Einschlag
        public static void Spritze(Stoff s, Vector3 p, Color c, float weit, float stark, Vector3 hin = default)
        { if (Funk.Fein) Netz.Neu(Post.Spritze).B((int)s).V(p).C(c).F(weit).F(stark).V(hin).Lose(); using var _still = Funk.Still();
            int n = Mathf.Clamp(Mathf.RoundToInt(6 * stark), 2, 26); float g = .7f + .3f * Mathf.Min(stark, 3); switch (s)
            {
                case Stoff.Feuer: Teile(0, p, c, n, weit, g, .6f, hin + Vector3.up * 1.8f, 1.6f); Teile(3, p + Vector3.up * .5f, new Color(.13f, .11f, .10f, .7f), n / 2, weit, g * 1.5f, 1.4f, hin * .5f + Vector3.up * 1.4f, .8f); Wirkung.Funken(p, new Color(1f, .62f, .22f) * 2, n, 5 + 2 * stark); break;
                case Stoff.Eis: Teile(1, p, new Color(.72f, .92f, 1f, 1), n + 4, weit * .6f, .26f * g, .8f, hin + Vector3.up * 1.5f, 5 + stark); Teile(3, p, new Color(.72f, .86f, .96f, .34f), n / 2, weit, g * 1.6f, 1.5f, hin * .3f, 1); break; case Stoff.Erde: Teile(3, p, new Color(.46f, .39f, .30f, .85f), n, weit, g * 1.6f, 1.2f, hin * .4f + Vector3.up * .8f, 1.8f); Wirkung.Splitter(p, new Color(.40f, .34f, .27f, 1), n * 2, 5 + stark); break;
                case Stoff.Sturm: Wirkung.Funken(p, Color.Lerp(c, Color.white, .5f) * 2.2f, n * 2, 8 + 2 * stark, .07f); Teile(2, p, c, n / 2 + 1, weit, .7f * g, .3f, Vector3.zero, 2); for (int k = 0; k < Mathf.Min(4, n / 3); k++) Wirkung.Zickzack(p, p + Vector3.Scale(Random.onUnitSphere, new Vector3(1, .5f, 1)) * (weit + 1.2f), .13f, c * 1.6f, .16f); break; case Stoff.Licht: Teile(2, p, c, n, weit, .75f * g, .9f, hin * .4f + Vector3.up * 1.1f, 1.1f); break;
                case Stoff.Dunkel: Teile(3, p, new Color(.07f, .045f, .12f, .9f), n, weit, g * 1.4f, 1.1f, hin * .3f + Vector3.up * .5f, 1.4f); Teile(2, p, c, n / 2, weit, .4f * g, .8f, Vector3.up * .5f, 1); break; case Stoff.Gewebe: Teile(4, p, c, n + 2, weit, .9f * g, .9f, hin * .4f + Vector3.up * .5f, 2.4f); break;
                case Stoff.Schwarzfeuer: Teile(7, p, c, n + 2, weit, 1.1f * g, .75f, hin + Vector3.up * 1.7f, 1.4f); Teile(3, p + Vector3.up * .5f, new Color(.05f, .04f, .06f, .75f), n / 2, weit, g * 1.5f, 1.5f, hin * .4f + Vector3.up * 1.2f, .8f); Teile(2, p, c, n / 3 + 1, weit, .35f * g, .7f, Vector3.up, 1.6f); break;
                case Stoff.Nebel: Teile(3, p, new Color(.70f, .82f, .92f, .30f), n + 3, weit, g * 2.1f, 2, hin * .35f + Vector3.up * .25f, 1.1f); Teile(2, p + Vector3.up * .3f, c, n / 3 + 1, weit, .35f * g, 1.3f, Vector3.up * .5f, .6f); break;
                case Stoff.Laub: Teile(6, p, c, n + 4, weit, .34f * g, 1.5f, hin * .5f + Vector3.up * 2.2f, 2.8f); Teile(3, p, new Color(.34f, .36f, .22f, .5f), n / 2, weit, g * 1.4f, 1.1f, hin * .3f + Vector3.up * .5f, 1.2f); break;
                case Stoff.Blut: Teile(5, p, new Color(.62f, .04f, .06f, 1), n + 5, weit * .5f, .17f * g, .7f, hin + Vector3.up * 1.5f, 3.6f); break; case Stoff.Gift: Teile(3, p, new Color(.36f, .58f, .20f, .55f), n, weit, g * 1.4f, 1.5f, Vector3.up * .5f, .9f); Teile(5, p, new Color(.45f, .85f, .25f, 1), n, weit * .6f, .15f * g, .6f, hin + Vector3.up * 1.6f, 2.6f); break;
            }
        }

        // ------------------------------------------------------------ Die drei Schritte
        /// Kraft strömt zusammen, bevor der Zauber losbricht. folgt dem Träger.
        public static void Ansatz(Transform um, Stoff s, Color c, float gross, float dauer)
        { if (Funk.Dran) Netz.Neu(Post.Ansatz).U(Funk.Nr(um)).B((int)s).C(c).F(gross).F(dauer).Lose(); using var _still = Funk.Still();
            var b = Neu(Bild.Ansatz, s, um.position + Vector3.up * .07f, Quaternion.Euler(0, Random.value * 360, 0), Vector3.one * gross, c, dauer, 1.5f); if (b != null) b.an = um; Wirkung.Licht(um.position + Vector3.up * 1.6f, c, 10 + 7 * gross, 4 + gross * 1.6f, dauer * 1.3f); int n = Mathf.RoundToInt(3 * gross); for (int k = 0; k < n; k++) { var a = Quaternion.Euler(0, Random.value * 360, 0) * Vector3.forward * gross; Teile(s switch { Stoff.Feuer => 0, Stoff.Eis => 1, Stoff.Erde => 3, Stoff.Gewebe => 4, Stoff.Blut => 5, Stoff.Schwarzfeuer => 7, Stoff.Laub => 6, Stoff.Nebel => 3, Stoff.Dunkel or Stoff.Gift => 3, _ => 2 }, um.position + a + Vector3.up * Random.Range(.2f, 1.2f), s is Stoff.Dunkel ? new Color(.10f, .06f, .17f, .8f) : s is Stoff.Erde ? new Color(.46f, .39f, .30f, .7f) : s is Stoff.Nebel ? new Color(.7f, .82f, .92f, .3f) : c, 1, .1f, s is Stoff.Eis or Stoff.Blut or Stoff.Laub ? .2f : .5f, dauer * 1.4f, -a / Mathf.Max(.2f, dauer) * .8f + Vector3.up, .3f); }
        }
        /// Einschlag am Boden. ohneRest für Wellen, die nichts hinterlassen.
        public static void Wucht(Vector3 p, float r, Stoff s, Color c, bool ohneRest = false)
        { if (Funk.Dran) Netz.Neu(Post.Wucht).V(p).F(r).B((int)s).C(c).J(ohneRest).Lose(); using var _still = Funk.Still();
            float stark = Mathf.Clamp(r * .5f, .5f, 4); p.y = 0; float d = .42f + .035f * r; Neu(Bild.Front, s, p + Vector3.up * .09f, Quaternion.Euler(0, Random.value * 360, 0), Vector3.one * r * 1.18f, c, d, 1.7f); float g = Mathf.Clamp(r * .55f, .9f, 3.2f); Neu(Bild.Schlag, s, p + Vector3.up * (.5f + g * .45f), ZurKamera(s == Stoff.Licht ? 0 : Random.value * 360), Vector3.one * g, c, d * .9f, 1.7f);
            if (r >= 2.8f) { var h = Neu(Bild.Huelle, s, p, Quaternion.Euler(0, Random.value * 360, 0), Vector3.one * .1f, c, d * .85f, 1.2f); if (h != null) { h.r0 = r * .25f; h.r1 = r * 1.02f; } } Spritze(s, p + Vector3.up * .5f, c, Mathf.Min(r * .45f, 2.6f), stark); if (r > 3) for (int k = 0; k < 6; k++) { var a = Quaternion.Euler(0, k * 60 + Random.value * 30, 0) * Vector3.forward; Spritze(s, p + a * r * .7f + Vector3.up * .3f, c, .5f, .5f, a * 2.5f); }
            Wirkung.Licht(p + Vector3.up * (1.2f + r * .25f), Color.Lerp(c, Color.white, .25f), 30 + 13 * r, 4 + r * 2, .24f); if (s is Stoff.Feuer or Stoff.Schwarzfeuer or Stoff.Licht or Stoff.Dunkel or Stoff.Eis) Wirkung.Licht(p + Vector3.up * .8f, c, 9 + 3 * r, 3 + r * 1.4f, 1.3f); if (!ohneRest) Rest(p, r * .85f, s, c, 4.5f + Mathf.Min(r, 5) * .5f);
        }
        /// Spur am Boden: Glutrisse, Reif, Spalten, Blitznarben, Ornament, Schatten, Netz, Lache.
        public static void Rest(Vector3 p, float r, Stoff s, Color c, float dauer)
        { if (Funk.Fein) Netz.Neu(Post.Rest).V(p).F(r).B((int)s).C(c).F(dauer).Lose(); using var _still = Funk.Still();
            if (r < .5f || !I) return; r = Mathf.Min(r, 7); var l = I.da; Stueck alt = null; for (int k = 0; k < l.Count; k++) { var b = l[k]; if (b.art != Bild.Boden || b.haelt) continue; var q = b.g.transform.position - p; q.y = 0; if (b.stoff == s && q.sqrMagnitude < r * r * .16f && b.g.transform.localScale.x > r * .7f && b.t < b.dauer * .5f) return; if (alt == null || b.nr < alt.nr) alt = b; } if (I.reste >= Reste) { if (alt == null) return; I.Weg(l.IndexOf(alt)); }
            Neu(Bild.Boden, s, new Vector3(p.x, .045f + Random.value * .012f, p.z), Quaternion.Euler(0, Random.value * 360, 0), Vector3.one * r, c, dauer);
        }
        /// Fläche, die gleich hell bleibt, bis sie endet. Rückgabe für Loese.
        public static object Flaeche(Vector3 p, float r, Stoff s, Color c, float dauer, Transform an) { var b = Neu(Bild.Boden, s, new Vector3(p.x, .05f + Random.value * .015f, p.z), Quaternion.Euler(0, Random.value * 360, 0), Vector3.one * r, c, dauer, 1.15f); if (b != null) { b.haelt = true; b.an = an; } return b; }
        public static void Loese(object o, Transform an) { if (o is Stueck b && b.haelt && ReferenceEquals(b.an, an)) { b.an = null; b.t = Mathf.Max(b.t, b.dauer - .5f); } }
        /// Kleiner Treffer in der Luft, an einem Körper oder einer Wand
        public static void Treffer(Vector3 p, Stoff s, Color c, float gross, Vector3 hin = default) { if (Funk.Fein) Netz.Neu(Post.Schlag).V(p).B((int)s).C(c).F(gross).V(hin).Lose(); using var _still = Funk.Still(); Neu(Bild.Schlag, s, p, ZurKamera(s == Stoff.Licht ? 0 : Random.value * 360), Vector3.one * gross, c, .26f, 1.6f); Spritze(s, p, c, .15f, .4f + gross * .4f, hin); }

        // ------------------------------------------------------------ Ersatz für die alten einfachen Zeichen, gleiche Reihenfolge der Angaben
        public static void Schnitt(Faehigkeit f, Vector3 p, float r, Color c, float dauer, float gier = 0, float winkel = 100) => Schnitt(Von(f), p, r, c, dauer, gier, winkel);
        public static void Schnitt(Stoff s, Vector3 p, float r, Color c, float dauer, float gier = 0, float winkel = 100) { if (Funk.Dran) Netz.Neu(Post.Schnitt).B((int)s).V(p).F(r).C(c).F(dauer).F(gier).F(winkel).Lose(); using var _still = Funk.Still(); var b = Neu(Bild.Schnitt, s, p + Vector3.up * 1.05f, Quaternion.Euler(0, gier, 0), Vector3.one * r, c, dauer * 1.25f, 1.1f); if (b != null) { b.winkel = Mathf.Min(359, winkel) * Mathf.Deg2Rad; I.Setze(b); } }
        public static void Saeule(Faehigkeit f, Vector3 p, float breit, Color c, float dauer, float a = 0, float b = 0, float hoehe = 5) => Saeule(Von(f), p, breit, c, dauer, a, b, hoehe);
        public static void Saeule(Stoff s, Vector3 p, float breit, Color c, float dauer, float a = 0, float b = 0, float hoehe = 5) { if (Funk.Dran) Netz.Neu(Post.Saeule).B((int)s).V(p).F(breit).C(c).F(dauer).F(a).F(b).F(hoehe).Lose(); using var _still = Funk.Still(); p.y = 0; float hell = Mathf.Clamp(c.maxColorComponent, .6f, 2.2f); if (Neu(Bild.Saeule, s, p, Aufrecht(), new Vector3(breit * 1.5f, hoehe, 1), c / Mathf.Max(.01f, c.maxColorComponent), dauer * 1.2f, hell) == null) Wirkung.Zeichne(Zeichen.Strahl, p, breit, c, dauer, a, b, hoehe); }
    }

    /// Welche Formen einen eigenen Stoff tragen, unabhängig vom Element ihres Schadens. Eigene Klasse, damit die Heldenrechnung ohne Unity läuft.
    [NoAutoStaticsCleanup]
    public static class Formstoff
    {
        static readonly Dictionary<string, Pracht.Stoff> eigene = new()
        {
            ["schwarzdocht"] = Pracht.Stoff.Schwarzfeuer, ["gegenlampe"] = Pracht.Stoff.Schwarzfeuer, ["aschenschnee"] = Pracht.Stoff.Schwarzfeuer, ["kerzen"] = Pracht.Stoff.Schwarzfeuer, ["glutnest"] = Pracht.Stoff.Schwarzfeuer, ["salz"] = Pracht.Stoff.Erde, ["wurm"] = Pracht.Stoff.Erde, ["salzstrudel"] = Pracht.Stoff.Erde,
            ["nebelbank"] = Pracht.Stoff.Nebel, ["windstille"] = Pracht.Stoff.Nebel, ["atem"] = Pracht.Stoff.Nebel, ["verschluckt"] = Pracht.Stoff.Nebel, ["geleit"] = Pracht.Stoff.Nebel, ["seemann"] = Pracht.Stoff.Nebel, ["mannschaft"] = Pracht.Stoff.Nebel, ["gesicht"] = Pracht.Stoff.Nebel, ["tau"] = Pracht.Stoff.Nebel,
            ["kerbe"] = Pracht.Stoff.Blut, ["blutspur"] = Pracht.Stoff.Blut, ["kerbenzahl"] = Pracht.Stoff.Blut, ["letzterspan"] = Pracht.Stoff.Blut, ["nasseklinge"] = Pracht.Stoff.Gift, ["vorkosten"] = Pracht.Stoff.Gift, ["becherrest"] = Pracht.Stoff.Gift, ["glas"] = Pracht.Stoff.Gift,
            ["wurzel"] = Pracht.Stoff.Laub, ["dachsbau"] = Pracht.Stoff.Laub, ["wald"] = Pracht.Stoff.Laub, ["nattern"] = Pracht.Stoff.Laub, ["faehrte"] = Pracht.Stoff.Laub,
        };
        /// Stoff einer Form, wenn sie nicht einfach dem Element folgt.
        public static Pracht.Stoff? Von(string form, string element) { if (string.IsNullOrEmpty(form)) return null; if (form == "schattenhand" && element == "feuer") return Pracht.Stoff.Schwarzfeuer; return eigene.TryGetValue(form, out var s) ? s : null; }
    }
}
