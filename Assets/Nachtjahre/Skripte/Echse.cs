using UnityEngine;

namespace Nachtjahre
{
    /// Das Echsenvolk vom Lornoron: aufrecht, mit langem Schwanz und Speer. Der Hüter trägt dazu Kragen und Glefe.
    public class Echse : Tier
    {
        Glied armL, armR, beinL, beinR; Transform leib, kopf, kiefer, waffe; readonly Transform[] schwanz = new Transform[4]; Vector3 vorher, lauf; float phase, stich, ruf, leer; bool hueter;
        public override float Hoehe => 1.38f * g; protected override float Rand => .012f; const float Huefte = .90f;
        static readonly Vector3 Hals = new(0, .66f, .16f), Kieferort = new(0, .12f, .10f), Steiss = new(0, .02f, -.14f);

        public static Echse Baue(Transform e, float g, Color glut, bool hueter = false)
        {
            var o = new GameObject("Echse"); o.transform.SetParent(e, false); o.transform.localScale = Vector3.one * g; var s = o.AddComponent<Echse>(); s.g = g; s.glut = glut; s.hueter = hueter; var b = Bestand.I;
            s.leib = T("Leib", b.Tierteil("EchseKoerper"), o.transform); s.kopf = T("Kopf", b.Tierteil("EchseKopf"), s.leib); s.kopf.localPosition = Hals; s.kiefer = T("Kiefer", b.Tierteil("EchseKiefer"), s.kopf); s.kiefer.localPosition = Kieferort; if (hueter) T("Kragen", b.Tierteil("EchseKrone"), s.leib);
            s.waffe = T("Waffe", b.Tierteil(hueter ? "EchseGlaive" : "EchseSpeer"), o.transform); var eltern = s.leib; for (int i = 0; i < 4; i++) { var t = s.schwanz[i] = T("Schwanz", b.Tierteil("EchseSchwanz"), eltern); t.localPosition = i == 0 ? Steiss : new Vector3(0, 0, -.33f); t.localScale = Vector3.one * (i == 0 ? 1 : .82f); eltern = t; }
            Glied Neu(string oben, string unten, int seite, Vector3 gelenk, float la, float lb, float knick) => Paar(o.transform, "Echse", oben, unten, seite, gelenk, la, lb, knick);
            s.armR = Neu("Oberarm", "Unterarm", 1, new Vector3(.30f, .52f, .04f), .34f, .34f, -1); s.armL = Neu("Oberarm", "Unterarm", -1, new Vector3(-.30f, .52f, .04f), .34f, .34f, -1); s.beinR = Neu("Schenkel", "Wade", 1, new Vector3(.15f, -.02f, 0), .46f, .50f, 1); s.beinL = Neu("Schenkel", "Wade", -1, new Vector3(-.15f, -.02f, 0), .46f, .50f, 1);
            s.rs = o.GetComponentsInChildren<MeshRenderer>(); s.Faerbe(0); s.vorher = o.transform.position; s.atem = Random.value * 9; s.phase = Random.value; return s;
        }
        void OnEnable() => vorher = transform.position;
        /// Der Speer ist geworfen. Den nächsten zieht er vom Rücken.
        public void Wirf() { Sage(3); leer = 1.1f; } public override void Hoere(int was, float t) { if (was == 3) Wirf(); else base.Hoere(was, t); }

        void LateUpdate()
        {
            float dt = Time.deltaTime; if (dt <= 0) return; Takt(dt, out _, out float dk); var p = transform.position; var v = transform.InverseTransformVector(p - vorher) / dt; vorher = p; v.y = 0; if (v.magnitude > 9) v = v.normalized * 9; lauf = Vector3.Lerp(lauf, v, dt * 9);
            float t = lauf.magnitude, an = Mathf.Clamp01(t / .5f) * (1 - todT), rennt = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(2.4f, 4.4f, t)), schritt = Mathf.Lerp(.95f, 2.1f, Mathf.Clamp01(t / 5)); phase += t / schritt * dt; float w = phase * 6.2832f, at = Mathf.Sin(atem * 1.9f), lebt = 1 - todT;
            // Stich: zurückziehen, dann mit dem ganzen Leib hinein
            float q = biss > 0 ? 1 - biss / bissD : -1, soll = q < 0 ? 0 : q < .5f ? -Mathf.SmoothStep(0, 1, q / .5f) : q < .85f ? 1 : 1 - (q - .85f) / .15f; stich = Mathf.Lerp(stich, soll * lebt, 1 - Mathf.Exp(-dt * (q > .5f ? 34 : 11))); ruf = Mathf.Lerp(ruf, dk * lebt, dt * 8); if (leer > 0) { leer -= dt; } if (waffe.gameObject.activeSelf != leer <= 0) waffe.gameObject.SetActive(leer <= 0);
            float vor = Mathf.Max(0, stich), aus = Mathf.Max(0, -stich), auf = Mathf.Abs(Mathf.Sin(w));
            leib.localPosition = new Vector3(Mathf.Sin(w) * .035f * an, Mathf.Lerp(Huefte + auf * .04f * an + at * .008f - rennt * .05f - vor * .16f - aus * .06f - ruf * .10f, .24f, todT), stich * .16f); leib.localRotation = Quaternion.Euler((7 + rennt * 13 + at + vor * 22 - aus * 6 - ruf * 12) * lebt, Mathf.Sin(w) * 7 * an - stich * 26, -Mathf.Sin(w) * 3 * an + todT * 78);
            kopf.localRotation = Quaternion.Euler((-5 - rennt * 9 - vor * 14 + aus * 5 - ruf * 20 + 2 * Mathf.Sin(atem * .8f)) * lebt, (9 * Mathf.Sin(atem * .55f) * (1 - an) + stich * 24) * lebt, 0); kiefer.localRotation = Quaternion.Euler(3 + 2 * at + ruf * 30 + vor * 22 + todT * 20, 0, 0);
            for (int i = 0; i < 4; i++) schwanz[i].localRotation = Quaternion.Euler((i == 0 ? -24 + rennt * 14 : 9 - i) * lebt, (Mathf.Sin(atem * 1.5f - i * .7f) * (4 + 4 * an) - Mathf.Sin(w - i * .6f) * 7 * an + stich * 10) * lebt + todT * 12, 0);
            var lr = leib.localRotation; Vector3 L(Vector3 x) => leib.localPosition + lr * x;
            // Der Schaft liegt schräg vor dem Leib, beim Stich steht er waagrecht nach vorn
            float weit = (hueter ? .50f : .42f) - vor * .24f; var ort = L(new Vector3(.27f - vor * .10f, .20f + aus * .16f + vor * .14f + ruf * .42f, .20f - aus * .20f + vor * .36f)); var dr = Quaternion.Euler(Mathf.Lerp(-24 + rennt * 10 - ruf * 44, 3, Mathf.Clamp01(vor + aus * .8f)), Mathf.Lerp(-24, -3, Mathf.Clamp01(vor + aus * .7f)) + Mathf.Sin(w) * 3 * an, 0);
            if (todT > 0) { ort = Vector3.Lerp(ort, new Vector3(.75f, .06f, .2f), todT); dr = Quaternion.Slerp(dr, Quaternion.Euler(0, -35, 0), todT); } waffe.localPosition = ort; waffe.localRotation = dr; var griff = dr * Vector3.forward; bool haelt = leer <= 0 && todT < .3f;
            Gelenk(armR, L(armR.gelenk), haelt ? ort : L(new Vector3(.42f, -.02f, .22f + stich * .3f)), lr * new Vector3(.85f, 0, .5f), haelt ? griff : Vector3.zero); Gelenk(armL, L(armL.gelenk), haelt ? ort + griff * weit : L(new Vector3(-.42f, -.04f, .18f - Mathf.Sin(w) * .2f * an)), lr * new Vector3(.85f, 0, -.5f), haelt ? griff : Vector3.zero);
            Fuss(beinR, 0, an, schritt, rennt, stich * .10f); Fuss(beinL, .5f, an, schritt, rennt, stich * -.16f);
        }
        void Fuss(Glied b, float versatz, float an, float schritt, float rennt, float ausfall)
        {
            float f = Mathf.Repeat(phase + versatz, 1), stand = Mathf.Lerp(.60f, .44f, rennt), s, h, weit = Mathf.Min(schritt * stand * .5f, .46f); if (f < stand) { s = 1 - 2 * f / stand; h = 0; } else { float q = (f - stand) / (1 - stand); s = -1 + 2 * Mathf.SmoothStep(0, 1, q); h = Mathf.Sin(q * Mathf.PI) * Mathf.Lerp(.13f, .28f, rennt); }
            var r = lauf.sqrMagnitude > .01f ? lauf.normalized : Vector3.forward; var j = leib.localPosition + leib.localRotation * b.gelenk; var fuss = new Vector3(b.gelenk.x * 1.35f, 0, .02f - b.seite * .10f * (1 - an) + ausfall * 2) + (r * (s * weit) + Vector3.up * h) * an; if (todT > 0) fuss = Vector3.Lerp(fuss, j + leib.localRotation * new Vector3(b.seite * .06f, -.78f, .16f * b.seite), todT); Gelenk(b, j, fuss, leib.localRotation * Vector3.right, Vector3.zero);
        }
    }
}
