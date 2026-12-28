using System.Collections.Generic;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Die Amme. Sie glaubt, dass sie hilft. Vier Spieluhren spielen ihr Lied, und wer es zu lange hört, schläft ein. Acht Arme, sechs davon aus Seide.
    /// Am Ende setzt sie sich zu einer leeren Wiege, und man lässt sie sitzen.
    public class Amme : Nachtherr
    {
        static readonly Color Seide = new(.80f, .76f, 1f), Milch = new(1f, .90f, .74f); NachtUngwemar Werk => NachtUngwemar.I; Seidenarme arme; float strophenT = 8; bool erklaertRing;

        public static new Amme Stelle(Raum r) { var a = Baue<Amme>(r, "Die Amme", "Amme", "Sie hat noch jedes Kind zum Schlafen gebracht.", 9400, 42, 3.1f, 1.2f, 640, 1, "Schleier", Seide, new Color(.30f, .26f, .38f)); a.arme = Seidenarme.An(a.figur); return a; }
        protected override void Beginnt() => Dann(3.4f, () => { if (Geht) Spiel.I.ui.Hinweis("„Leise. Sie sind gerade erst eingeschlafen.“"); });
        protected override string Wechsel(int t) => t == 2 ? "Sie kennt noch eine zweite Strophe" : "Sie sieht in eine Wiege, und die Wiege ist leer";
        public override bool Botziel(Vector3 p, out Vector3 ort)
        {
            ort = p; if (!Werk || Werk.Laufend == 0 || Werk.Muede < .3f && Werk.Laufend < 3) return false; float best = 1e6f; foreach (var u in Werk.Uhren) { if (!u.An) continue; float ab = (u.transform.position - p).sqrMagnitude; if (ab < best) { best = ab; ort = u.transform.position; } } var z = p - ort; z.y = 0; ort += (z.sqrMagnitude > .01f ? z.normalized : Vector3.back) * 1.3f; return true;
        }

        // ------------------------------------------------------------ Kampf
        protected override void Eigen(float dt, int t) { base.Eigen(dt, t); strophenT -= dt; }
        protected override void Waehle(Vector3 r, float ab, int t)
        {
            int n; do n = Random.Range(0, 5); while (n == vorher || n == 3 && (t < 2 || strophenT > 0 || !Werk) || n == 4 && t < 3); vorher = n; pause = d.takt; Nachsetzen();
            switch (n) { case 0: Einwickeln(t); break; case 1: Wiegen(t); break; case 2: Zudecken(); break; case 3: ZweiteStrophe(); break; default: Aufwachen(); break; } Verschnaufe(ab, t);
        }
        /// Von links und von rechts greifen Arme quer durch den Saal. Man rollt nach vorn oder zurück, zur Seite hilft nicht.
        void Einwickeln(int t)
        {
            const float Vor = .9f; int mal = t; tatT = Vor + .5f + (mal - 1) * .95f; figur.Tat("Rufen", Vor); for (int i = 0; i < mal; i++) Spiel.I.Spaeter(i * .95f, () =>
            {
                if (!Geht) return; Zu(); var q = Vector3.Cross(Vector3.up, blick); var m = Reihum().transform.position; Ton.Spiele("Fadenton", m, .7f); if (arme) arme.Greife(m, Vor); for (int s = -1; s < 2; s += 2) { int k = s; Schneise(m + q * (k * 3.1f), q, 1.5f, 3.2f, Vor, 1.3f, () => { var a = Brust + q * (k * 1.6f); Wirkung.Band(a, m + q * (k * 6) + Vector3.up * .5f, .16f, Seide * 1.6f, .35f); Wirkung.Band(m + q * (k * 6) + Vector3.up * .5f, m + Vector3.up * .8f, .20f, Seide * 1.8f, .4f); if (k > 0) { figur.Tat("Zauber", .5f); Ton.Spiele("Schleier", m); Spiel.I.Wackle(.25f); } }); }
            });
        }
        /// Eine lange Bahn vor ihr, hin und dann zurück, wie eine Wiege.
        void Wiegen(int t)
        {
            const float Vor = 1.2f; tatT = Vor + .5f + (t > 1 ? .9f : 0); Zu(); var r = blick; var m = transform.position + r * 6.5f; figur.Tat("Rufen", Vor); if (Werk) Werk.Schaukle(3.2f); Ton.Spiele("Schleier", transform.position, .6f); void Schwung(float ab0, float vor) => Spiel.I.Spaeter(ab0, () => { if (Geht) Schneise(m, r, 1.9f, 7.5f, vor, 1.2f, () => { figur.Tat("Zauber", .6f); if (arme) arme.Schwinge(r); Ton.Spiele("Sprung", m); Spiel.I.Wackle(.35f); for (int i = -5; i <= 5; i++) Wirkung.Glut(m + r * (i * 1.3f) + Vector3.up * .5f, Seide, 3, .8f, .8f, .5f, .8f); }); }); Schwung(0, Vor); if (t > 1) Schwung(Vor + .05f, .8f);
        }
        /// Ein Tuch senkt sich. Es geht mit, bis es stehen bleibt, und dann ist wenig Zeit.
        void Zudecken()
        {
            const float Folgt = 1.6f, Steht = .7f, Rad = 3.4f; tatT = Folgt + .4f; var k = Reihum(); figur.Tat("Rufen", Folgt); Ton.Spiele("Fadenton", k.transform.position, .6f); Wirkung.Zeichne(Zeichen.Siegel, k.transform.position, Rad, Seide * 1.3f, Folgt, 0, 0, 0, k.transform); float s = 0; Spiel.I.Jeden(Folgt + Steht, dt => { if (!Geht || !k) return; s += dt; if (s < Folgt && Random.value < dt * 26) { var q = Random.insideUnitCircle * Rad; Wirkung.Rauch(k.transform.position + new Vector3(q.x, 4.4f - 2.2f * s / Folgt, q.y), new Color(.80f, .78f, .92f, .30f), 1, .3f, 1.5f, .7f); } });
            Spiel.I.Spaeter(Folgt, () => { if (!Geht || !k) return; var p = k.transform.position; Kreis(p, Rad, Steht, 1.5f); Spiel.I.Spaeter(Steht, () => { if (!this) return; Ton.Spiele("Schleier", p); Wirkung.Rauch(p + Vector3.up * .5f, new Color(.84f, .82f, .96f, .6f), 14, Rad * .6f, 2f, 1.3f); }); });
        }
        /// Kein Schaden, nur das Lied: doppelt so schnell, und zwei Uhren ziehen sich wieder auf.
        void ZweiteStrophe() { strophenT = 24; tatT = 2.2f; figur.Tat("Rufen", 2); Ton.Spiele("Vorgesang", transform.position); Wirkung.Zeichne(Zeichen.Siegel, transform.position, 5, Milch * 1.4f, 1.6f); Spiel.I.ui.Hinweis("Die zweite Strophe ist schneller"); Werk.Strophe(10); }
        /// Ringe laufen von den Wänden zur Mitte. Jeder hat eine Lücke.
        void Aufwachen()
        {
            const float Vor = .9f, Takt = .8f, Aussen = 13; const int Zahl = 4; tatT = Vor + Zahl * Takt + 1.4f; figur.Tat("Rufen", 1.6f); Ton.Spiele(ruf, transform.position); if (!erklaertRing) { erklaertRing = true; Spiel.I.ui.Hinweis("Jeder Ring hat eine Lücke"); } float w = Random.value * 360; Wirkung.Zeichne(Zeichen.Siegel, heim, Aussen, Seide * 1.4f, Vor);
            for (int i = 0; i < Zahl; i++) { float luecke = w + i * Random.Range(35f, 60f) * (i % 2 == 0 ? 1 : -1); Spiel.I.Spaeter(i * Takt, () => { if (Geht) Luecke(luecke, Aussen, Vor); }); Spiel.I.Spaeter(Vor + i * Takt, () => { if (Geht) Einwaerts(luecke, Aussen); }); } Spiel.I.Spaeter(Vor + Zahl * Takt + 1.2f, () => { if (Geht) Offen(1.6f); });
        }
        const float Halbluecke = 27; void Luecke(float w, float R, float dauer) { var r = Quaternion.Euler(0, w, 0) * Vector3.forward; Wirkung.Zeichne(Zeichen.Strahl, heim + r * (R - 1.2f), .9f, Milch * 1.3f, dauer + .6f, 0, 0, 3.4f); Wirkung.Zeichne(Zeichen.Schein, heim + r * (R - 1.2f), 3, Milch * .8f, dauer + .6f); }
        void Einwaerts(float w, float R)
        {
            const float Tempo = 6.6f; float bild = 0; var traf = new HashSet<Kaempe>(); Ton.Spiele("Schleier", heim, .7f); Spiel.I.Jeden((R - 1) / Tempo, dt =>
            {
                if (!Geht) return; R -= Tempo * dt; bild -= dt; if (bild <= 0) { bild = .07f; for (int i = 0; i < 24; i++) { float g = i * 15f; if (Mathf.Abs(Mathf.DeltaAngle(g, w)) < Halbluecke) continue; var o = heim + Quaternion.Euler(0, g, 0) * Vector3.forward * R; if (!G.Frei(o)) continue; Wirkung.Glut(o + Vector3.up * .35f, Seide * 1.3f, 1, .12f, 1.1f, .3f, .5f); } var c = Quaternion.Euler(0, w, 0) * Vector3.forward * R; Wirkung.Zeichne(Zeichen.Schein, heim + c, 1.7f, Milch * .7f, .2f); Wirkung.Zeichne(Zeichen.Siegel, heim, R, Seide * .9f, .16f); }
                Jeder(() => { if (traf.Contains(Sp)) return; var z = Sp.transform.position - heim; z.y = 0; if (Mathf.Abs(z.magnitude - R) > .5f) return; float g = Mathf.Atan2(z.x, z.z) * Mathf.Rad2Deg; traf.Add(Sp); if (Mathf.Abs(Mathf.DeltaAngle(g, w)) < Halbluecke) return; if (Sp.Unverwundbar) Sp.Entgangen(this); else Verletze(1, -z.normalized * 6); });
            });
        }
        /// Aus den Ecken kommen Gassenbruten. Nie etwas anderes.
        protected override void Hole(int n)
        {
            n = Mathf.Min(2 + n, 7 - Wache()); for (int i = 0; i < n; i++) { var p = G.Schiebe(heim + Quaternion.Euler(0, 45 + i * 90 + Random.Range(-14f, 14f), 0) * Vector3.forward * 11, .5f); Spiel.I.Spaeter(.3f + i * .2f, () => { if (!Geht) return; Wirkung.Rauch(p + Vector3.up * .3f, new Color(.10f, .08f, .18f, .8f), 6, .4f, 1.3f); Setze(Daten.I.Gegner("gassenbrut"), p, null).Wecke(); }); }
        }

        // ------------------------------------------------------------ Ende
        protected override void Ende()
        {
            if (Werk) Werk.Verstumme(); Spiel.I.Schau(transform.position, 7.5f); Dann(.5f, () => { figur.Lauf("Lauern", .45f, .6f); Spiel.I.ui.Hinweis("Ihre Stimme bricht, und der Saal ist still"); }); Dann(3.6f, () => { Spiel.I.ui.Hinweis("Sie summt ohne Ton weiter und schaukelt eine leere Wiege"); if (Werk) Werk.Schaukle(5); }); Dann(6.6f, () => Spiel.I.ui.Hinweis("Man lässt sie sitzen")); Dann(8.4f, () => Spiel.I.MutterBesiegt(Beuteort));
        }
    }

    /// Sechs Arme aus Seide an der Schulter, jeder aus Oberarm, Unterarm und Hand. Sie rechnen sich bei jedem selbst, auch bei Gästen, und richten sich nach dem, was der Körper gerade tut.
    [DefaultExecutionOrder(60)] public class Seidenarme : MonoBehaviour
    {
        class Arm { public Transform oben, unten, hand; public int seite, reihe; public Vector3 o, u, h; } readonly List<Arm> arme = new(); Figur figur; Transform sitz; float vz = 1, zeit, greifT, greifDauer, schwungT; Vector3 greifOrt, schwung; const float Oben = .62f, Unten = .70f;
        // Schultern und Ruhehaltung in Körperachsen: x zur Seite, y hoch, z nach vorn. Drei Paare von oben nach unten.
        static readonly Vector3[] Schulter = { new(.150f, 1.430f, -.150f), new(.185f, 1.290f, -.165f), new(.165f, 1.150f, -.175f) }, RuheO = { new(.95f, .62f, -.30f), new(1, .10f, -.34f), new(.80f, -.42f, -.40f) }, RuheU = { new(.12f, .42f, 1), new(.30f, .10f, 1), new(.30f, -.12f, 1) }, HebO = { new(.80f, 1.05f, -.20f), new(1, .62f, -.20f), new(1, .18f, -.25f) }, HebU = { new(-.10f, .95f, .55f), new(.10f, .75f, .75f), new(.20f, .45f, .90f) };
        public static Seidenarme An(Figur f)
        {
            Transform brust = null; foreach (var t in f.GetComponentsInChildren<Transform>()) if (t.name == "spine_03") brust = t; if (!brust || !System.Array.Exists(Bestand.I.tiere, t => t.name == "AmmeArmOben")) return null; var o = new GameObject("Seidenarme"); o.transform.SetParent(f.transform, false); var s = o.AddComponent<Seidenarme>(); s.figur = f; s.sitz = new GameObject("Schultern").transform; s.sitz.SetParent(f.transform, false); s.sitz.SetParent(brust, true); // in der Grundhaltung angesetzt, danach geht es mit
            s.vz = Bestand.I.Tierteil("AmmeArmOben").mesh.bounds.center.x >= 0 ? 1 : -1; for (int k = 0; k < 3; k++) for (int se = -1; se < 2; se += 2) s.arme.Add(new Arm { seite = se, reihe = k, oben = s.Teil("AmmeArmOben"), unten = s.Teil("AmmeArmUnten"), hand = s.Teil("AmmeHand") }); return s;
        }
        Transform Teil(string n) { var t = Bestand.I.Tierteil(n); var o = new GameObject(n); o.transform.SetParent(transform, false); o.AddComponent<MeshFilter>().sharedMesh = t.mesh; o.AddComponent<MeshRenderer>().sharedMaterials = t.stoffe; return o.transform; }
        /// Alle sechs greifen nach einem Ort. Nur beim Wirt, bei den Gästen heben sie sich mit dem Körper.
        public void Greife(Vector3 p, float dauer) { greifOrt = p; greifT = greifDauer = dauer + .3f; } public void Schwinge(Vector3 r) { schwung = r; schwungT = .6f; }
        void LateUpdate()
        {
            float dt = Time.deltaTime; if (!sitz || !figur) return; zeit += dt; greifT -= dt; schwungT -= dt; string was = figur.Jetzt; bool hebt = was is "Rufen" or "Zauber", sitzt = was == "Lauern"; float g = figur.transform.lossyScale.y; var R = sitz.rotation; float weich = 1 - Mathf.Exp(-dt * (hebt ? 5 : 3.2f));
            foreach (var a in arme)
            {
                int k = a.reihe; float w = zeit * (1.1f + .13f * k) + k * 1.9f + (a.seite > 0 ? 0 : 1.4f); Vector3 S(Vector3 v) => new(v.x * a.seite, v.y, v.z); var o = S(hebt ? HebO[k] : RuheO[k]) + new Vector3(0, Mathf.Sin(w) * .10f, Mathf.Cos(w * .8f) * .08f); var u = S(hebt ? HebU[k] : RuheU[k]) + new Vector3(Mathf.Sin(w * .9f) * .12f * a.seite, Mathf.Sin(w + .8f) * .16f, 0); if (sitzt) { o += new Vector3(-.25f * a.seite, -.75f, .35f); u += new Vector3(-.30f * a.seite, -.65f, 0); }
                var s = sitz.TransformPoint(Vector3.Scale(Schulter[k], new Vector3(a.seite, 1, 1))); if (greifT > 0) { var zu = Quaternion.Inverse(R) * (greifOrt + Vector3.up - s).normalized; float b = Mathf.Clamp01(1.5f - Mathf.Abs(greifT / greifDauer - .25f) * 3); u = Vector3.Lerp(u, zu * 1.2f, b); o = Vector3.Lerp(o, zu + new Vector3(a.seite * .7f, .4f - .3f * k, 0), b * .8f); } if (schwungT > 0) { var zu = Quaternion.Inverse(R) * schwung; float b = Mathf.Sin(schwungT / .6f * Mathf.PI); u += zu * b; o += (zu + Vector3.down * .4f) * b * .8f; }
                if (a.o == default) { a.o = o; a.u = u; } a.o = Vector3.Lerp(a.o, o, weich); a.u = Vector3.Lerp(a.u, u, weich); var elle = s + R * a.o.normalized * (Oben * g); var gelenk = elle + R * a.u.normalized * (Unten * g); var hand = R * (a.u.normalized + new Vector3(-.25f * a.seite, -.30f, .3f)).normalized; Richte(a.oben, s, elle - s); Richte(a.unten, elle, gelenk - elle); Richte(a.hand, gelenk, hand);
            }
        }
        /// Der Verlauf liegt auf der x-Achse des Netzes, oben bleibt oben, damit die Handfläche nach unten zeigt.
        void Richte(Transform t, Vector3 von, Vector3 d) { if (d.sqrMagnitude < 1e-6f) return; var x = d.normalized * vz; var o = Vector3.ProjectOnPlane(Vector3.up, x); if (o.sqrMagnitude < .001f) o = figur.transform.forward; var z = Vector3.Cross(x, o).normalized; t.SetPositionAndRotation(von, Quaternion.LookRotation(z, Vector3.Cross(z, x))); }
    }
}
