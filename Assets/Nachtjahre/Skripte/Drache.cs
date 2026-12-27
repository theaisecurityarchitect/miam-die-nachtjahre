using System;
using System.Collections.Generic;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Der junge Drache aus dem Lornoron: Hals und Schwanz aus Gliedern, vier Beine, zwei Flügel, die sich falten. Schläft, brüllt, speit, fliegt, legt den Kopf nieder.
    public partial class Drache : Tier
    {
        public enum Lage { Steht, Schlaeft, Liegt, Fliegt }
        class Fluegel { public Transform arm, hand; public int seite; public float aussen; }
        readonly Glied[] beine = new Glied[4]; readonly Fluegel[] fluegel = new Fluegel[2]; readonly Transform[] hals = new Transform[4], schwanz = new Transform[7]; Transform leib, kopf, kiefer; Vector3 vorher, lauf; float phase, ruhe, flug, bruell, speit, sturm, wedel, wedelD = 1, schnapp, spreiz = .1f, feuerT, sturmT; readonly List<Kette> ketten = new(); GameObject fessel;
        public Lage lage; public override float Hoehe => 1.25f * g; protected override float Rand => .012f; public Vector3 Maul => kopf.TransformPoint(new Vector3(0, -.06f, .86f)); public Vector3 Kopfort => kopf.position; public Vector3 Vorn => kopf.forward; public IReadOnlyList<Kette> Ketten => ketten;
        const float Stand = 1.07f, Halsglied = .44f, Schwanzglied = .52f; static readonly Vector3 Hals = new(0, .28f, 1.10f), Steiss = new(0, .12f, -1.18f), Fluegelort = new(.30f, .42f, .55f);
        // Neigung je Halsglied und Kopf (Grad, plus ist nach unten): stehen, brüllen, zubeißen, speien, liegen
        static readonly float[] HSteht = { -40, -22, 12, 24, 24 }, HBruellt = { -48, -26, -8, 2, 14 }, HBeisst = { -4, 4, 6, 2, -6 }, HSpeit = { -34, -8, 22, 26, 10 }, HLiegt = { 24, 8, -12, -16, -4 }, HFliegt = { -8, -2, 4, 4, 4 }, SSteht = { -20, -7, 4, 9, 8, 6, 2 }, SLiegt = { -13, -1, 6, 6, 2, 0, 0 };

        public static Drache Baue(Transform e, float g, Color glut, bool gefesselt = false)
        {
            var o = new GameObject("Drache"); o.transform.SetParent(e, false); o.transform.localScale = Vector3.one * g; var s = o.AddComponent<Drache>(); s.g = g; s.glut = glut; var b = Bestand.I;
            s.leib = T("Leib", b.Tierteil("DracheKoerper"), o.transform); var el = s.leib; for (int i = 0; i < 4; i++) { var t = s.hals[i] = T("Hals", b.Tierteil("DracheHals"), el); t.localPosition = i == 0 ? Hals : new Vector3(0, 0, Halsglied * .96f); t.localScale = Vector3.one * (i == 0 ? 1 : .92f); el = t; }
            s.kopf = T("Kopf", b.Tierteil("DracheKopf"), el); s.kopf.localPosition = new Vector3(0, 0, Halsglied * .94f); s.kopf.localScale = Vector3.one * (1.04f / Mathf.Pow(.92f, 3)); s.kiefer = T("Kiefer", b.Tierteil("DracheKiefer"), s.kopf); s.kiefer.localPosition = new Vector3(0, -.11f, .14f);
            el = s.leib; for (int i = 0; i < 7; i++) { var t = s.schwanz[i] = T("Schwanz", b.Tierteil(i == 6 ? "DracheSchwanzspitze" : "DracheSchwanz"), el); t.localPosition = i == 0 ? Steiss : new Vector3(0, 0, -Schwanzglied * .97f); t.localScale = Vector3.one * (i == 0 ? 1 : .87f); el = t; }
            for (int i = 0; i < 4; i++) { bool vorn = i < 2; int se = i % 2 == 0 ? 1 : -1; s.beine[i] = Paar(o.transform, "Drache", vorn ? "VornOben" : "HintenOben", vorn ? "VornUnten" : "HintenUnten", se, vorn ? new Vector3(.42f * se, -.05f, .75f) : new Vector3(.38f * se, -.05f, -.80f), vorn ? .55f : .58f, vorn ? .60f : .57f, vorn ? -1 : 1); }
            for (int i = 0; i < 2; i++) { var arm = b.Tierteil("DracheFluegelArm"); s.fluegel[i] = new Fluegel { seite = i == 0 ? 1 : -1, aussen = Mathf.Sign(arm.mesh.bounds.center.x), arm = T("Flügelarm", arm, s.leib), hand = T("Flügelhand", b.Tierteil("DracheFluegelHand"), s.leib) }; }
            if (gefesselt) { s.fessel = Bestand.Stelle("Halsfessel", new Vector3(0, 0, .26f), 0, s.hals[0]); }
            s.rs = o.GetComponentsInChildren<MeshRenderer>(); s.Faerbe(0); s.vorher = o.transform.position; s.atem = Random.value * 9; return s;
        }
        void OnEnable() => vorher = transform.position;
        void OnDestroy() { foreach (var k in ketten) if (k) Destroy(k.gameObject); }
        public void Lege(Lage l, bool sofort = false) { Sage(sofort ? 7 : 6, (int)l); lage = l; if (sofort) { ruhe = l is Lage.Schlaeft or Lage.Liegt ? 1 : 0; flug = l == Lage.Fliegt ? 1 : 0; } }
        public override void Hoere(int was, float t) { switch (was) { case 3: Speie(t); break; case 4: Schlage(t); break; case 5: Wedle(t); break; case 6: case 7: Lege((Lage)(int)t, was == 7); break; case >= 32: if (was - 32 < ketten.Count) ketten[was - 32].Zucke(t); break; case >= 16: if (was - 16 < ketten.Count) ketten[was - 16].Reisse(); break; default: base.Hoere(was, t); break; } }
        public void Speie(float t) { Sage(3, t); feuerT = t; } public void Schlage(float t) { Sage(4, t); sturmT = t; } public void Wedle(float t) { Sage(5, t); wedel = wedelD = t; }
        /// Augen und Kehle: heller, wenn er zornig ist, dunkel im Schlaf, schwarz im Tod.
        public void Schein(Color c) { glut = c; Faerbe(blitz); }
        public void NurSchatten() { foreach (var r in rs) { r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.ShadowsOnly; r.receiveShadows = false; } }
        public void Kette_(Vector3 anker, float laenge, int seite) { var k = Kette.Spanne(anker, () => hals[0].TransformPoint(new Vector3(.40f * seite, -.04f, .26f)), laenge); k.an = this; k.nr = ketten.Count; ketten.Add(k); }

        void LateUpdate()
        {
            float dt = Time.deltaTime; if (dt <= 0) return; Takt(dt, out _, out float dk); var p = transform.position; var v = transform.InverseTransformVector(p - vorher) / dt; vorher = p; v.y = 0; if (v.magnitude > 6) v = v.normalized * 6; lauf = Vector3.Lerp(lauf, lage == Lage.Fliegt ? Vector3.zero : v, dt * 6);
            float Zu(float a, float b, float s) => Mathf.Lerp(a, b, 1 - Mathf.Exp(-dt * s)); feuerT -= dt; sturmT -= dt; if (wedel > 0) wedel -= dt; bool unten = lage is Lage.Schlaeft or Lage.Liegt || tot; bool schlaf = lage == Lage.Schlaeft;
            ruhe = Mathf.MoveTowards(ruhe, unten ? 1 : 0, dt * .75f); flug = Mathf.MoveTowards(flug, lage == Lage.Fliegt ? 1 : 0, dt); bruell = Zu(bruell, dk, 6); speit = Zu(speit, feuerT > 0 ? 1 : 0, 5); sturm = Zu(sturm, sturmT > 0 ? 1 : 0, 6); float r = Mathf.SmoothStep(0, 1, ruhe);
            float q = biss > 0 ? 1 - biss / bissD : -1; schnapp = Zu(schnapp, q < 0 ? 0 : q < .5f ? -.55f : q < .86f ? 1.15f : 0, q > .5f ? 26 : 9); float vor = Mathf.Max(0, schnapp), aus = Mathf.Max(0, -schnapp);
            float t = lauf.magnitude, an = Mathf.Clamp01(t / .4f) * (1 - r), schritt = Mathf.Lerp(.9f, 1.7f, Mathf.Clamp01(t / 4)); phase += t / schritt * dt; float w = phase * 6.2832f, at = Mathf.Sin(atem * (schlaf ? .75f : 1.5f)), hebt = bruell * .10f + sturm * .16f;
            leib.localPosition = new Vector3(0, Mathf.Lerp(Stand + hebt + at * .015f + Mathf.Sin(w * 2) * .02f * an - vor * .10f - speit * .10f, .54f + at * .025f, r) + flug * Mathf.Sin(sturmTakt) * .25f, vor * .30f - aus * .16f - speit * .08f); leib.localRotation = Quaternion.Euler((-bruell * 13 - sturm * 17 + vor * 9 - aus * 6 + speit * 5) * (1 - r) + flug * 4, 0, Mathf.Sin(w) * 2 * an + (tot ? todT * 6 : 0)); leib.localScale = new Vector3(1 + at * .012f, 1 + at * .018f, 1);
            // Hals: jede Haltung ist eine Reihe von Winkeln, gemischt wird nach Gewicht
            for (int i = 0; i < 5; i++)
            {
                float a = HSteht[i]; a = Mathf.Lerp(a, HBruellt[i], Mathf.Max(bruell, aus * .6f)); a = Mathf.Lerp(a, HSpeit[i], speit); a = Mathf.LerpUnclamped(a, HBeisst[i], vor); a = Mathf.Lerp(a, HFliegt[i], flug); a = Mathf.Lerp(a, HLiegt[i], r); float gi = (Mathf.Sin(atem * .7f - i * .5f) * 4 * (1 - speit) + Mathf.Sin(w - i * .6f) * 3 * an) * (1 - r) + (schlaf ? 33 * r : 0); (i < 4 ? hals[i] : kopf).localRotation = Quaternion.Euler(a + Mathf.Sin(atem * 1.5f - i * .6f) * 1.6f * (1 - r), gi, 0);
            }
            kiefer.localRotation = Quaternion.Euler(Mathf.Max(3 + 2 * at * (1 - r), bruell * 34, speit * 30, aus * 40, Mathf.Clamp01(1 - Mathf.Abs(vor - .5f) * 2) * 30, tot ? 14 : 0), 0, 0);
            float wq = wedel > 0 ? 1 - wedel / wedelD : 0, peitsche = Mathf.Sin(wq * Mathf.PI); transform.localRotation = Quaternion.Euler(0, wedel > 0 ? 360 * Mathf.SmoothStep(0, 1, wq) : 0, 0);
            for (int i = 0; i < 7; i++) { float a = Mathf.Lerp(Mathf.Lerp(SSteht[i], -2, flug), SLiegt[i], r) + bruell * (i < 2 ? 5 : 0); float gi = (Mathf.Sin(atem * 1.1f - i * .55f) * 8 - Mathf.Sin(w - i * .5f) * 4 * an) * (1 - r) * (1 - peitsche) + (schlaf ? -25 * r : 5 * r) - peitsche * 13; schwanz[i].localRotation = Quaternion.Euler(a * (1 - peitsche * .5f), gi, 0); }
            sturmTakt += dt * (flug > .1f ? 3.4f : 9.5f); float schlag = Mathf.Sin(sturmTakt); spreiz = Zu(spreiz, Mathf.Max(flug, sturm, bruell * .82f, peitsche * .5f, .10f + .05f * at + speit * .16f) * (1 - r * .92f * (1 - flug)), 7); foreach (var f in fluegel) Schwinge(f, spreiz, schlag * Mathf.Max(sturm, flug * .8f));
            for (int i = 0; i < 4; i++) Fuss(beine[i], i, an, schritt, r);
        }
        float sturmTakt;
        static Quaternion Lage_(Vector3 knochen, Vector3 haut) { var x = knochen.normalized; var z = -Vector3.ProjectOnPlane(haut, x).normalized; return Quaternion.LookRotation(z, Vector3.Cross(z, x)); }
        /// Gefaltet liegt der Arm nach hinten oben und die Hand am Leib entlang, die Haut fällt zusammen. Alles für die rechte Seite gerechnet, links gespiegelt.
        void Schwinge(Fluegel f, float s, float schlag)
        {
            float k = Mathf.SmoothStep(0, 1, s); var arm = Quaternion.Slerp(Lage_(Vector3.Lerp(new Vector3(.30f, .47f, -.83f), new Vector3(.52f, .22f, -.82f), ruhe), new Vector3(.30f, -.85f, -.40f)), Lage_(new Vector3(.90f, .34f + schlag * .50f, .20f), new Vector3(0, -.10f, -1)), k); var hand = Quaternion.Slerp(Lage_(Vector3.Lerp(new Vector3(.04f, -.16f, -.98f), new Vector3(.10f, -.10f, -.98f), ruhe), new Vector3(.25f, -.92f, .20f)), Lage_(new Vector3(.95f, .06f + schlag * .66f - schlag * schlag * .1f, -.26f), new Vector3(-.10f, -.05f, -1)), k); float falte = Mathf.Lerp(.34f, 1, k); var ort = Fluegelort + arm * new Vector3(1.55f, 0, 0);
            Setze(f.arm, Fluegelort, arm, f, falte); Setze(f.hand, ort, hand, f, Mathf.Lerp(.24f, 1, k));
        }
        static void Setze(Transform t, Vector3 o, Quaternion q, Fluegel f, float falte) { if (f.seite < 0) { o.x = -o.x; q = new Quaternion(q.x, -q.y, -q.z, q.w); } t.localPosition = o; t.localRotation = q; t.localScale = new Vector3(f.aussen * f.seite, 1, falte); }
        void Fuss(Glied b, int i, float an, float schritt, float r)
        {
            bool vorn = i < 2; float f = Mathf.Repeat(phase + (vorn ? 0 : .5f) + (b.seite > 0 ? 0 : .5f), 1), s, h, weit = Mathf.Min(schritt * .31f, .5f); const float Auf = .62f; if (f < Auf) { s = 1 - 2 * f / Auf; h = 0; } else { float q = (f - Auf) / (1 - Auf); s = -1 + 2 * Mathf.SmoothStep(0, 1, q); h = Mathf.Sin(q * Mathf.PI) * .18f; }
            var j = leib.localPosition + leib.localRotation * b.gelenk; var ri = lauf.sqrMagnitude > .01f ? lauf.normalized : Vector3.forward; var fuss = new Vector3(b.gelenk.x * 1.22f, 0, b.gelenk.z + (vorn ? .06f + bruell * .05f : -.05f)) + (ri * (s * weit) + Vector3.up * h) * an; if (vorn && sturm > .05f) fuss += new Vector3(0, .45f, .20f) * sturm; // zum Sturm hebt er die Vorderbeine
            fuss = Vector3.Lerp(fuss, new Vector3(b.gelenk.x * 1.75f, .02f, b.gelenk.z + (vorn ? .62f : .34f)), r); fuss = Vector3.Lerp(fuss, j + new Vector3(0, -.42f, vorn ? -.55f : -.85f), flug); Gelenk(b, j, fuss, leib.localRotation * Vector3.right, Vector3.zero);
        }

        /// Ein Schatten zieht über den Boden, dahinter das Geräusch der Flügel. Den Drachen selbst sieht man nicht.
        public static void Schattenflug(Vector3 ueber, Vector3 richtung, float g, float dauer, float hoch = 13)
        { if (Funk.Dran) Netz.Neu(Post.Schattenflug).V(ueber).V(richtung).F(g).F(dauer).F(hoch).Fest(); using var _still = Funk.Still();
            var o = new GameObject("Schattenflug"); o.transform.SetParent(Spiel.I.hallen.transform, false); var d = Baue(o.transform, g, Color.black); d.Lege(Lage.Fliegt, true); d.NurSchatten(); d.spreiz = 1; richtung.y = 0; richtung.Normalize(); var licht = Spiel.I.mond.transform.forward; var zurueck = licht * (hoch / licht.y); float weit = 17, s = -weit; o.transform.rotation = Quaternion.LookRotation(richtung); o.transform.position = ueber + richtung * s + zurueck; bool ton = false;
            Spiel.I.Jeden(dauer, dt => { if (!o) return; s += dt * weit * 2 / dauer; o.transform.position = ueber + richtung * s + zurueck; if (!ton && s > -weit * .45f) { ton = true; Ton.Spiele("Fluegel", ueber + richtung * s * .3f + Vector3.up * 3); } }); Spiel.I.Spaeter(dauer + .1f, () => { if (o) Destroy(o); });
        }
    }

    /// Eine Kette aus Stahl zwischen Anker und Halsfessel. Sie hängt durch, strafft sich, peitscht und reißt.
    [DefaultExecutionOrder(20)]
    public class Kette : MonoBehaviour
    {
        Transform[] glieder; Vector3 anker, frei, tempo; Func<Vector3> ende; float laenge, zuck; const float Schritt = .47f, Gross = 1.5f; public bool Gerissen { get; private set; } public Vector3 Anker => anker;
        public static Kette Spanne(Vector3 anker, Func<Vector3> ende, float laenge)
        {
            var o = new GameObject("Kette"); o.transform.SetParent(Spiel.I.hallen.transform, false); var k = o.AddComponent<Kette>(); k.anker = anker + Vector3.up * .85f; k.ende = ende; k.laenge = laenge; k.glieder = new Transform[Mathf.CeilToInt(laenge / Schritt)]; for (int i = 0; i < k.glieder.Length; i++) k.glieder[i] = Bestand.Stelle("Kettenglied", Vector3.zero, 0, o.transform, Gross).transform; return k;
        }
        [NonSerialized] public Drache an; [NonSerialized] public int nr;
        public void Zucke(float t) { if (an) an.Sage(32 + nr, t); zuck = t; }
        public void Reisse() { if (Gerissen) return; if (an) an.Sage(16 + nr); using var _still = Funk.Still(); frei = ende(); Gerissen = true; var r = anker - frei; r.y = 0; tempo = r.normalized * 5 + Vector3.up * 4; Ton.Spiele("Kette", frei); Ton.Spiele("Kettenzug", frei); Wirkung.Funken(frei, new Color(1, .8f, .5f) * 2, 26, 8); Wirkung.Splitter(frei, new Color(.35f, .36f, .38f), 14, 6); Spiel.I.Wackle(.6f); Spiel.I.Halt(.08f); }
        void LateUpdate()
        {
            float dt = Time.deltaTime; if (zuck > 0) zuck -= dt; if (Gerissen) { if (tempo.sqrMagnitude < .0001f) return; frei += tempo * dt; tempo.y -= 18 * dt; if (frei.y < .08f) { frei.y = .08f; tempo = Vector3.zero; } } var e = Gerissen ? frei : ende(); var d = e - anker; float l = d.magnitude, lose = Mathf.Max(0, laenge - l), sack = Mathf.Sqrt(.375f * l * lose), peitsch = zuck > 0 ? Mathf.Min(1, zuck * 2) : 0; var quer = Vector3.Cross(Vector3.up, d).normalized; int n = glieder.Length;
            Vector3 P(float t) { var p = anker + d * t; p.y -= 4 * sack * t * (1 - t); if (peitsch > 0) { float h = Mathf.Sin(t * Mathf.PI); p += (quer * Mathf.Sin(t * 14 - Time.time * 26) * .55f + Vector3.up * Mathf.Abs(Mathf.Sin(t * 9 - Time.time * 19)) * .5f) * h * peitsch; } p.y = Mathf.Max(p.y, .07f); return p; }
            for (int i = 0; i < n; i++) { float t = (i + .5f) / n; var a = P(t - .45f / n); var b = P(t + .45f / n); var r = b - a; if (r.sqrMagnitude < 1e-6f) r = Vector3.forward; glieder[i].SetPositionAndRotation((a + b) / 2, Quaternion.LookRotation(r) * Quaternion.Euler(0, 0, i % 2 * 90 + 20)); }
        }
    }
}
