using UnityEngine;

namespace Nachtjahre
{
    /// Bergtroll auf zwei Beinen. Er trägt eine Ramme mit beiden Händen, bis die Kette springt. Arme und Beine haben je zwei Gelenke.
    public class Troll : Tier
    {
        Glied armL, armR, beinL, beinR; Transform leib, kopf, kiefer, ramme; Vector3 vorher, lauf; float phase, hebt, bruell; bool traegt = true;
        public override float Hoehe => 1.7f * g; protected override float Rand => .010f;
        static readonly Vector3 Hals = new(0, 1.12f, .62f), Kieferort = new(0, -.08f, .10f); const float Huefte = 1.03f;

        public static Troll Baue(Transform e, float g, Color glut)
        {
            var o = new GameObject("Troll"); o.transform.SetParent(e, false); o.transform.localScale = Vector3.one * g; var s = o.AddComponent<Troll>(); s.g = g; s.glut = glut; var b = Bestand.I;
            s.leib = T("Leib", b.Tierteil("TrollKoerper"), o.transform); s.kopf = T("Kopf", b.Tierteil("TrollKopf"), s.leib); s.kopf.localPosition = Hals; s.kopf.localScale = Vector3.one * 1.14f; s.kiefer = T("Kiefer", b.Tierteil("TrollKiefer"), s.kopf); s.kiefer.localPosition = Kieferort; s.ramme = T("Ramme", b.Tierteil("TrollRamme"), o.transform);
            Glied Neu(string oben, string unten, int seite, Vector3 gelenk, float la, float lb, float knick) => Paar(o.transform, "Troll", oben, unten, seite, gelenk, la, lb, knick);
            s.armR = Neu("Oberarm", "Unterarm", 1, new Vector3(.74f, 1.08f, .22f), .78f, .86f, -1); s.armL = Neu("Oberarm", "Unterarm", -1, new Vector3(-.74f, 1.08f, .22f), .78f, .86f, -1);
            s.beinR = Neu("Schenkel", "Wade", 1, new Vector3(.34f, -.02f, -.02f), .52f, .56f, 1); s.beinL = Neu("Schenkel", "Wade", -1, new Vector3(-.34f, -.02f, -.02f), .52f, .56f, 1);
            s.rs = o.GetComponentsInChildren<MeshRenderer>(); s.Faerbe(0); s.vorher = o.transform.position; s.atem = Random.value * 9; return s;
        }
        void OnEnable() => vorher = transform.position;

        /// Die Ramme fällt ihm aus den Händen und bleibt liegen.
        public override void Hoere(int was, float t) { if (was == 3) Lass(); else base.Hoere(was, t); }
        public void Lass()
        {
            if (!traegt) return; Sage(3); using var _still = Funk.Still(); traegt = false; var r = ramme; r.SetParent(Spiel.I.hallen.transform, true); var von = r.position; var rv = r.rotation; var nach = new Vector3(von.x, .30f * g, von.z); var rn = Quaternion.Euler(0, rv.eulerAngles.y + 14, 0); float t = 0;
            Spiel.I.Jeden(.6f, dt => { if (!r) return; t = Mathf.Min(1, t + dt / .5f); r.SetPositionAndRotation(Vector3.Lerp(von, nach, t * t), Quaternion.Slerp(rv, rn, t)); }); Spiel.I.Spaeter(.5f, () => { if (!r) return; Ton.Spiele("Ramme", nach); Spiel.I.Wackle(.7f); Wirkung.Rauch(nach, new Color(.40f, .36f, .33f, .5f), 9, 1.2f, 1.8f); });
        }

        void LateUpdate()
        {
            float dt = Time.deltaTime; if (dt <= 0) return; Takt(dt, out _, out float dk); var p = transform.position; var v = transform.InverseTransformVector(p - vorher) / dt; vorher = p; v.y = 0; if (v.magnitude > 9) v = v.normalized * 9; lauf = Vector3.Lerp(lauf, v, dt * 8);
            float t = lauf.magnitude, an = Mathf.Clamp01(t / .45f), rennt = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(2.2f, 4.5f, t)), schritt = Mathf.Lerp(1.15f, 2.3f, Mathf.Clamp01(t / 5)); phase += t / schritt * dt; float w = phase * 6.2832f;
            // Schlag: weit ausholen, dann auf den Punkt nieder. Der Aufschlag liegt kurz vor dem Ende der Bewegung.
            float q = biss > 0 ? 1 - biss / bissD : -1, soll = q < 0 ? 0 : q < .62f ? Mathf.SmoothStep(0, 1, q / .62f) : q < .93f ? Mathf.Lerp(1, -.62f, Mathf.Pow((q - .62f) / .31f, 2)) : -.62f; hebt = Mathf.Lerp(hebt, soll, 1 - Mathf.Exp(-dt * (q > .62f ? 40 : 9))); bruell = Mathf.Lerp(bruell, dk, dt * 7);
            float wiege = Mathf.Sin(w), auf = Mathf.Abs(Mathf.Sin(w)), at = Mathf.Sin(atem * 1.7f), fall = todT;
            leib.localPosition = new Vector3(wiege * .07f * an, Mathf.Lerp(Huefte - .07f + auf * .05f * an - bruell * .10f - Mathf.Max(0, -hebt) * .16f, .42f, fall), -hebt * .10f); leib.localRotation = Quaternion.Euler(9 + rennt * 14 + at * 1.6f - hebt * (hebt > 0 ? 17 : 30) - bruell * 13 + fall * 70, wiege * 7 * an, -wiege * 4 * an);
            kopf.localRotation = Quaternion.Euler(-19 - rennt * 12 + at * 2 + hebt * 9 - bruell * 22 + 3 * Mathf.Sin(atem * .9f), 10 * Mathf.Sin(atem * .6f) * (1 - an), 0); kiefer.localRotation = Quaternion.Euler(4 + 3 * Mathf.Sin(atem * 3.1f) + bruell * 30 + Mathf.Max(0, hebt) * 18, 0, 0);
            var lr = leib.localRotation; Vector3 L(Vector3 x) => leib.localPosition + lr * x;
            Vector3 handR, handL, griff;
            if (traegt)
            {
                float h = Mathf.Max(0, hebt), n = Mathf.Max(0, -hebt); var ort = L(new Vector3(.18f - h * .12f, .34f + h * 1.28f - n * .12f + bruell * .25f, .70f - h * .25f + n * .18f + Mathf.Sin(w * 2) * .02f * an)); var dr = Quaternion.Euler(6 - h * 62 + n * 34 - rennt * 4 - bruell * 16, -4 + wiege * 4 * an, 0); ramme.localPosition = ort; ramme.localRotation = dr; griff = dr * Vector3.forward; handR = ort; handL = ort + dr * new Vector3(0, 0, .56f);
            }
            else { griff = Vector3.zero; handR = L(new Vector3(.98f, -.34f + bruell * .5f, .26f + wiege * .38f * an)); handL = L(new Vector3(-.98f, -.34f + bruell * .5f, .26f - wiege * .38f * an)); }
            Gelenk(armR, L(armR.gelenk), handR, lr * new Vector3(.8f, 0, .6f), griff); Gelenk(armL, L(armL.gelenk), handL, lr * new Vector3(.8f, 0, -.6f), griff); Fuss(beinR, 0, an, schritt, rennt); Fuss(beinL, .5f, an, schritt, rennt);
        }
        void Fuss(Glied b, float versatz, float an, float schritt, float rennt)
        {
            float f = Mathf.Repeat(phase + versatz, 1), stand = Mathf.Lerp(.60f, .46f, rennt), s, h, weit = Mathf.Min(schritt * stand * .5f, .52f); if (f < stand) { s = 1 - 2 * f / stand; h = 0; } else { float q = (f - stand) / (1 - stand); s = -1 + 2 * Mathf.SmoothStep(0, 1, q); h = Mathf.Sin(q * Mathf.PI) * Mathf.Lerp(.16f, .30f, rennt); }
            var r = lauf.sqrMagnitude > .01f ? lauf.normalized : Vector3.forward; var j = leib.localPosition + leib.localRotation * b.gelenk; var fuss = new Vector3(b.gelenk.x * 1.35f, 0, .04f + b.seite * .05f * (1 - an)) + (r * (s * weit) + Vector3.up * h) * an; Gelenk(b, j, fuss, Vector3.right, Vector3.zero);
        }
    }
}
