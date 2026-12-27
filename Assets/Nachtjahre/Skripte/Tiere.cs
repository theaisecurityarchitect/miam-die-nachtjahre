using UnityEngine;

namespace Nachtjahre
{
    /// Alles, was nicht auf zwei Beinen geht und von Hand bewegt wird: Spinnen, Krebse, Reißer.
    public abstract class Tier : MonoBehaviour
    {
        protected float g, atem, biss, bissD = 1, duck, duckD = 1, blitz, todT; protected bool tot; protected MeshRenderer[] rs; MaterialPropertyBlock mpb; protected Color glut;
        public abstract float Hoehe { get; } public float Gross => g; public Color Glut => glut;
        static readonly int Em = Shader.PropertyToID("_EmissionColor"), Gr = Shader.PropertyToID("_BaseColor");
        protected virtual float Rand => g < .6f ? .055f : .02f;
        protected void Faerbe(float b) { mpb ??= new MaterialPropertyBlock(); foreach (var r in rs) for (int k = 0; k < r.sharedMaterials.Length; k++) { var m = r.sharedMaterials[k]; r.GetPropertyBlock(mpb, k); mpb.SetColor(Em, (m.name.EndsWith("Glut") ? glut * 3.4f : glut * Rand) + Color.white * b * .9f); mpb.SetColor(Gr, m.GetColor(Gr) + Color.white * b * .5f); r.SetPropertyBlock(mpb, k); } }
        /// Unter dieser Nummer sehen die Mitspieler, was das Tier tut. 0 = niemand sieht zu.
        [System.NonSerialized] public ushort kennung; internal void Sage(int was, float t = 0) { if (kennung != 0 && Netz.Zuhoerer) Netz.Neu(Post.TierTat).U(kennung).B(was).F(t).Fest(); }
        public virtual void Hoere(int was, float t) { if (was == 1) Biss(t); else if (was == 2) Ducke(t); }
        public void Blitz() => blitz = 1; public void Biss(float t) { Sage(1, t); biss = bissD = t; } public void Ducke(float t) { Sage(2, t); duck = duckD = t; } public void Stirb() { tot = true; todT = 0; }
        protected static Transform T(string n, Bestand.Teil m, Transform p) { var q = new GameObject(n); q.transform.SetParent(p, false); q.AddComponent<MeshFilter>().sharedMesh = m.mesh; q.AddComponent<MeshRenderer>().sharedMaterials = m.stoffe; return q.transform; }
        /// Zählt die Uhren weiter. bk: Bisskurve 0..1..0, dk: wie tief es sich duckt.
        protected void Takt(float dt, out float bk, out float dk) { atem += dt; if (blitz > 0) { blitz = Mathf.Max(0, blitz - dt * 7); Faerbe(blitz); } if (biss > 0) biss -= dt; if (duck > 0) duck -= dt; bk = biss > 0 ? Mathf.Sin((1 - biss / bissD) * Mathf.PI) : 0; dk = duck > 0 ? Mathf.Clamp01((duckD - duck) * 5) : 0; if (tot) todT = Mathf.Min(1, todT + dt * 2.5f); }
        /// Arm oder Bein aus zwei Knochen. Der Entwurf ist eine Seite, die andere wird gespiegelt.
        protected class Glied { public Transform a, b; public Vector3 gelenk; public float la, lb, knick; public int seite; }
        protected static Glied Paar(Transform e, string art, string oben, string unten, int seite, Vector3 gelenk, float la, float lb, float knick)
        {
            var b = Bestand.I; var o = b.Tierteil(art + oben); var q = new Glied { a = T(oben, o, e), b = T(unten, b.Tierteil(art + unten), e), gelenk = gelenk, la = la, lb = lb, knick = knick, seite = seite }; float m = o.mesh.bounds.center.x, aussen = Mathf.Abs(m) < .004f ? 1 : Mathf.Sign(m); q.a.localScale = q.b.localScale = new Vector3(aussen * seite, 1, 1); return q;
        }
        protected static void Gelenk(Glied b, Vector3 j, Vector3 f, Vector3 quer, Vector3 griff)
        {
            var d = f - j; float l = Mathf.Clamp(d.magnitude, (b.la + b.lb) * .22f, (b.la + b.lb) * .998f); d = d.normalized; quer = Vector3.ProjectOnPlane(quer, d).normalized; float c = Mathf.Clamp((b.la * b.la + l * l - b.lb * b.lb) / (2 * b.la * l), -1, 1); var mitte = j + Quaternion.AngleAxis(-Mathf.Acos(c) * Mathf.Rad2Deg * b.knick, quer) * d * b.la; Stelle(b.a, j, mitte, quer); Stelle(b.b, mitte, j + d * l, griff == Vector3.zero ? quer : Vector3.Cross((mitte - j - d * l).normalized, griff).normalized); // die Faust schließt sich um den Schaft
        }
        protected static void Stelle(Transform t, Vector3 von, Vector3 nach, Vector3 quer) { var hoch = (von - nach).normalized; t.localPosition = von; t.localRotation = Quaternion.LookRotation(Vector3.Cross(quer, hoch), hoch); }
    }

    /// Reißer: vier Beine mit zwei Gelenken, trabt langsam und springt im Galopp. Der Kopf schnappt, der Kiefer geht auf.
    public class Reisser : Tier
    {
        class Bein { public Transform a, b; public Vector3 gelenk; public float la, lb, knick, versatzTrab, versatzLauf; }
        readonly Bein[] beine = new Bein[4]; Transform leib, kopf, kiefer; Vector3 vorher; Vector3 lauf; float phase; public override float Hoehe => 1.02f * g; protected override float Rand => .012f;
        public static readonly Vector3 Hals = new(0, .22f, .85f);
        public static Reisser Baue(Transform e, float g, Color glut)
        {
            var o = new GameObject("Reisser"); o.transform.SetParent(e, false); var s = o.AddComponent<Reisser>(); s.g = g; s.glut = glut; var b = Bestand.I; o.transform.localScale = Vector3.one * g; s.leib = T("Leib", b.Tierteil("ReisserKoerper"), o.transform); s.kopf = T("Kopf", b.Tierteil("ReisserKopf"), s.leib); s.kopf.localPosition = Hals; s.kiefer = T("Kiefer", b.Tierteil("ReisserKiefer"), s.kopf); s.kiefer.localPosition = Kieferort;
            float aussen = Mathf.Sign(b.Tierteil("ReisserVornOben").mesh.bounds.center.x); // Entwurf ist die rechte Seite, die linke wird gespiegelt
            for (int i = 0; i < 4; i++)
            {
                bool vorn = i < 2; int se = i % 2 == 0 ? 1 : -1; string n = vorn ? "Vorn" : "Hinten"; var q = new Bein { gelenk = vorn ? new Vector3(.33f * se, .02f, .55f) : new Vector3(.27f * se, -.03f, -.70f), la = vorn ? .55f : .48f, lb = vorn ? .58f : .60f, knick = vorn ? -1 : 1, versatzTrab = (vorn ? 0 : .5f) + (se > 0 ? 0 : .5f), versatzLauf = (vorn ? 0 : .5f) + (se > 0 ? 0 : .12f) };
                q.a = T(n + "Oben", b.Tierteil($"Reisser{n}Oben"), o.transform); q.b = T(n + "Unten", b.Tierteil($"Reisser{n}Unten"), o.transform); float sp = aussen * se; q.a.localScale = q.b.localScale = new Vector3(sp, 1, 1); s.beine[i] = q;
            }
            s.rs = o.GetComponentsInChildren<MeshRenderer>(); s.Faerbe(0); s.vorher = o.transform.position; s.atem = Random.value * 9; s.phase = Random.value; return s;
        }
        public static readonly Vector3 Kieferort = new(0, -.06f, .14f);
        void OnEnable() => vorher = transform.position;
        void LateUpdate()
        {
            float dt = Time.deltaTime; if (dt <= 0) return; Takt(dt, out float bk, out float dk); var p = transform.position; var v = transform.InverseTransformVector(p - vorher) / dt; vorher = p; v.y = 0; if (v.magnitude > 14) v = v.normalized * 14; lauf = Vector3.Lerp(lauf, v, dt * 10); float t = lauf.magnitude, gal = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(2.6f, 4.6f, t)), an = Mathf.Clamp01(t / .5f), schritt = Mathf.Lerp(.9f, 2.5f, Mathf.Clamp01(t / 5.5f)); phase += t / schritt * dt; float w = phase * 6.2832f, leb = 1 - todT;
            float nick = gal * 7 * Mathf.Sin(w) * leb, hub = (gal * .10f * Mathf.Sin(w + 1.2f) + (1 - gal) * .025f * an * Mathf.Sin(w * 2) + .012f * Mathf.Sin(atem * 2.6f)) * leb;
            leib.localPosition = new Vector3(0, Mathf.Lerp(1.02f + hub - dk * .30f - gal * .06f, .34f, todT), bk * .32f - dk * .22f); leib.localRotation = Quaternion.Euler(nick + dk * 9 - bk * 5, 0, Mathf.Sin(w) * 2 * an * leb + todT * 82);
            kopf.localRotation = Quaternion.Euler(Mathf.Lerp(12 + 5 * Mathf.Sin(atem * 1.7f) - nick * .7f - dk * 26 + bk * 26, 34, todT), 9 * Mathf.Sin(atem * .8f) * (1 - an) * leb, bk * 12); kiefer.localRotation = Quaternion.Euler(Mathf.Max(4 + 5 * Mathf.Sin(atem * 5.2f) + dk * 24, Mathf.Sin(Mathf.Clamp01(bk * 1.5f) * Mathf.PI) * 40, todT * 22), 0, 0);
            var r = t > .05f ? lauf / t : Vector3.forward;
            foreach (var b in beine)
            {
                float f = Mathf.Repeat(phase + Mathf.Lerp(b.versatzTrab, b.versatzLauf, gal), 1), auf = Mathf.Lerp(.60f, .42f, gal), weit = Mathf.Min(schritt * auf * .5f, .62f), s, h; if (f < auf) { s = 1 - 2 * f / auf; h = 0; } else { float q = (f - auf) / (1 - auf); s = -1 + 2 * Mathf.SmoothStep(0, 1, q); h = Mathf.Sin(q * Mathf.PI) * Mathf.Lerp(.16f, .34f, gal); }
                var j = leib.localPosition + leib.localRotation * b.gelenk; var fuss = new Vector3(b.gelenk.x * 1.12f, 0, b.gelenk.z + (b.knick < 0 ? .04f : -.06f) + dk * (b.knick < 0 ? .16f : 0)) + (r * (s * weit) + Vector3.up * h) * an; if (todT > 0) fuss = Vector3.Lerp(fuss, leib.localPosition + leib.localRotation * (b.gelenk + new Vector3(0, -.92f, b.knick * -.22f)), todT); Gelenk(b, j, fuss);
            }
        }
        void Gelenk(Bein b, Vector3 j, Vector3 f)
        {
            var d = f - j; float l = Mathf.Clamp(d.magnitude, .3f, (b.la + b.lb) * .998f); d = d.normalized; float c = Mathf.Clamp((b.la * b.la + l * l - b.lb * b.lb) / (2 * b.la * l), -1, 1); var quer = leib.localRotation * Vector3.right; var knie = j + Quaternion.AngleAxis(-Mathf.Acos(c) * Mathf.Rad2Deg * b.knick, quer) * d * b.la; var ende = j + d * l; Stelle(b.a, j, knie, quer); Stelle(b.b, knie, ende, quer);
        }
    }
}
