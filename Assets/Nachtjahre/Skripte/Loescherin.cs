using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Die Löscherin. Vier Feuerkörbe stehen um ein leeres Becken: Wo Licht ist, trifft man sie voll, im Dunkeln nur halb. Sie löscht, der Held zündet an.
    /// Am Ende deckt sie sich selbst zu.
    public class Loescherin : Nachtherr
    {
        static readonly Color Grau = new(.60f, .60f, .86f), Nacht = new(.46f, .26f, 1f), Faden = new(.86f, .86f, 1f); const float Neu = 2.4f;
        float neumondT, dunkelGesagt; object faden, mond; bool erklaertMond, erklaertFaden; NachtNandemar Werk => NachtNandemar.I; bool ImLicht => !Werk || Werk.ImKorblicht(transform.position);

        public static new Loescherin Stelle(Raum r) => Baue<Loescherin>(r, "Die Löscherin", "Loescherin", "Sie hat nichts zerstört. Sie hat zugedeckt.", 9400, 48, 3.5f, 1.1f, 600, 1.24f, "Schleier", Grau, new Color(.80f, .82f, 1f));
        protected override void Beginnt() => Dann(3.4f, () => { if (Geht) Spiel.I.ui.Hinweis("„Schlaf. Ich mache nur das Licht aus.“"); });
        protected override string Wechsel(int t) => t == 2 ? "Sie hebt die Hände, und der Mond geht" : "Sie nennt alle, die sie zugedeckt hat";

        // ------------------------------------------------------------ Licht und Dunkel
        protected override float VorTreffer(float m, Schlag s)
        {
            if (ImLicht) return m; if (Random.value < .2f) Spiel.I.ui.Zahl(Brust + Vector3.up, "zugedeckt", Grau, false); if (!Netz.Gast && Time.time > dunkelGesagt) { dunkelGesagt = Time.time + 25; Spiel.I.ui.Hinweis("Im Dunkeln triffst du sie nur halb. Zünde die Körbe an"); } return m * .5f;
        }
        public override bool Botziel(Vector3 p, out Vector3 ort)
        {
            ort = p; if (!Werk) return false; float best = 999; bool mond = neumondT > 0; if (!mond && Werk.Korbzahl > 2) return false; foreach (var f in Werk.Koerbe) { if (f.an != mond) continue; float ab = (f.p - p).sqrMagnitude; if (ab < best) { best = ab; ort = f.p; } } if (best > 900) return false; var z = p - ort; z.y = 0; ort += (z.sqrMagnitude > .01f ? z.normalized : Vector3.back) * 1.3f; return true;
        }

        // ------------------------------------------------------------ Kampf
        protected override void Eigen(float dt, int t) { base.Eigen(dt, t); neumondT -= dt; }
        protected override void Waehle(Vector3 r, float ab, int t)
        {
            if (!Werk) return; int n; do n = Random.Range(0, 7); while (n == vorher || n == 1 && Werk.Korbzahl < 2 || n == 2 && (Werk.Korbzahl < 2 || Wache() > 4) || n == 3 && t < 2 || n == 4 && t < 3 || n == 6 && t > 1); vorher = n == 6 ? 0 : n; pause = d.takt; Nachsetzen();
            switch (n) { case 1: Zudecken(); break; case 2: Dochte(); break; case 3: Neumond(); break; case 4: TausendNamen(); break; case 5: Schalen(t); break; default: Halbmond(t); break; } Verschnaufe(ab, t);
        }
        /// Fünf aus der Wand, alle zu demselben Korb.
        void Dochte() { tatT = 1.5f; figur.Tat("Rufen", 1.3f); Hole(5); }
        protected override void Hole(int n)
        {
            n = Mathf.Min(5, 8 - Wache()); if (n <= 0 || !Werk) return; var l = Werk.Koerbe.Where(f => f.an).ToList(); if (l.Count == 0) return; var ziel = l[Random.Range(0, l.Count)]; Ton.Spiele("Lauschen", ziel.p); Wirkung.Zeichne(Zeichen.Siegel, ziel.p, 2.2f, Nacht * 1.6f, 1.5f); var aussen = (ziel.p - heim).normalized;
            for (int i = 0; i < n; i++) { var p = G.Schiebe(ziel.p + Quaternion.Euler(0, (i - 2) * 38, 0) * aussen * 5.5f, .5f); Wirkung.Rauch(p + Vector3.up * .3f, new Color(.06f, .05f, .12f, .8f), 6, .4f, 1.3f); Spiel.I.Spaeter(.5f + i * .12f, () => { if (!Geht) return; var g = Setze(Daten.I.Gegner("dochtspinne"), p, null); g.Wecke(); }); }
        }
        /// Ein Faden zu einem Korb. Nach drei Sekunden ist er aus, wenn niemand hindurchgeht.
        void Zudecken()
        {
            const float Dauer = 3; var l = Werk.Koerbe.Where(f => f.an).ToList(); if (l.Count < 2) return; var ziel = l[Random.Range(0, l.Count)]; var z = ziel.p - transform.position; z.y = 0; blick = z.normalized; transform.rotation = Quaternion.LookRotation(blick); tatT = Dauer + .3f; figur.Tat("Rufen", Dauer); Ton.Spiele("Fadenton", transform.position); Wirkung.Ende(faden); var oben = ziel.p + Vector3.up * 1.3f; faden = Wirkung.Band(Brust, oben, .07f, Faden * 1.8f, Dauer, true); var mein = faden; float s = 0; bool zu = false; if (!erklaertFaden) { erklaertFaden = true; Spiel.I.ui.Hinweis("Ein Faden zum Korb. Lauf hindurch, dann reißt er"); }
            Spiel.I.Jeden(Dauer + .2f, dt =>
            {
                if (zu) return; s += dt; if (!Geht) { zu = true; Wirkung.Ende(mein); return; } Wirkung.Fuehre(mein, Brust, oben, .07f + .02f * Mathf.Sin(s * 14)); if (Random.value < dt * 20) Wirkung.Glut(Vector3.Lerp(oben, Brust, Random.value), Grau, 1, .1f, .3f, .5f, .2f);
                bool gerissen = false; var a = transform.position; var b = ziel.p; if (s > .35f) foreach (var k in Kaempe.Alle) { if (k.tot) continue; var p = k.transform.position; var ab = b - a; ab.y = 0; float u = Vector3.Dot(p - a, ab) / Mathf.Max(.1f, ab.sqrMagnitude); if (u < 0 || u > 1 || u * ab.magnitude < 1.5f) continue; var q = a + ab * u - p; q.y = 0; if (q.sqrMagnitude < .45f) gerissen = true; }
                if (gerissen) { zu = true; Wirkung.Ende(mein); Ton.Spiele("Schleier", Brust); Wirkung.Funken(Brust + blick, Faden * 2, 14, 6); tatT = 0; Offen(1.6f); pause = .3f; return; }
                if (s < Dauer) return; zu = true; Wirkung.Ende(mein); Werk.Setze(ziel, false);
            });
        }
        /// Alles Licht zieht sich auf die Körbe zurück, die noch brennen. Einer brennt immer.
        void Neumond()
        {
            tatT = Neu + .8f; neumondT = Neu; figur.Tat("Rufen", Neu); Ton.Spiele("Zauber_dunkel", heim); Werk.Neumond(Neu + .4f); mond = Wirkung.Zeichne(Zeichen.Warnkreis, heim, 13.6f, Nacht * .22f, Neu); foreach (var f in Werk.Koerbe) if (f.an) Wirkung.Zeichne(Zeichen.Siegel, f.p, NachtNandemar.Schutzkreis, new Color(1f, .74f, .36f) * 1.8f, Neu); if (!erklaertMond) { erklaertMond = true; Spiel.I.ui.Hinweis("Stell dich an einen brennenden Korb"); }
            Spiel.I.Spaeter(Neu, () =>
            {
                if (!Geht) return; Ton.Spiele("FlammeAus", heim); Spiel.I.Wackle(.7f); for (int i = 0; i < 30; i++) { var o = heim + Quaternion.Euler(0, i * 12, 0) * Vector3.forward * Random.Range(2.6f, 13f); if (G.Frei(o) && !Werk.ImKorblicht(o, NachtNandemar.Schutzkreis)) Wirkung.Rauch(o + Vector3.up * .5f, new Color(.07f, .04f, .16f, .85f), 3, .6f, 2.2f); }
                Jeder(() => { if (Werk.ImKorblicht(Sp.transform.position, NachtNandemar.Schutzkreis)) return; if (Sp.Unverwundbar) { Sp.Entgangen(this); return; } var z = Sp.transform.position - heim; z.y = 0; Verletze(1.35f, z.normalized * 5); });
            });
        }
        /// Drei Ringe aus Schalen, für jede ein Name. Man rollt hindurch.
        void TausendNamen()
        {
            const float Takt = .95f, Vor = .7f; tatT = Vor + 3 * Takt + 1.8f; figur.Tat("Rufen", 1.4f); Ton.Spiele("Vorgesang", transform.position); var m = transform.position; Wirkung.Zeichne(Zeichen.Siegel, m, 2.4f, Grau * 1.6f, Vor); for (int i = 0; i < 3; i++) Spiel.I.Spaeter(Vor + i * Takt, () => { if (!Geht) return; figur.Tat("Zauber", .6f); Ton.Spiele("Urne", m, .6f); Ring(m, 1.2f, 7.5f, 1.8f, 1.1f, new Color(.72f, .52f, 1f)); }); Spiel.I.Spaeter(Vor + 3 * Takt, () => { if (Geht) Offen(1.8f); });
        }
        /// Erloschene Schalen fallen dorthin, wo jemand steht.
        void Schalen(int t)
        {
            int k = 2 + t; tatT = .5f + k * .45f; figur.Tat("Zauber", .9f); for (int i = 0; i < k; i++) Spiel.I.Spaeter(.2f + i * .45f, () => { if (!Geht) return; var p = Reihum().transform.position; if (!G.Frei(p)) return; Kreis(p, 2, .9f, 1, false); float s = 0; Spiel.I.Spaeter(.45f, () => Spiel.I.Jeden(.45f, dt => { s = Mathf.Min(1, s + dt / .45f); Wirkung.Glut(p + Vector3.up * (8 * (1 - s)), Grau, 2, .12f, .5f, .3f, .2f); })); Spiel.I.Spaeter(.9f, () => { if (this) { Ton.Spiele("Urne", p, .7f); Wirkung.Splitter(p + Vector3.up * .2f, new Color(.42f, .36f, .32f), 10, 4); } }); });
        }

        // ------------------------------------------------------------ Ende
        protected override void Ende()
        {
            Wirkung.Ende(faden); Wirkung.Ende(mond); neumondT = 0; Werk.Neumond(0); Dann(.45f, () => figur.Lauf("Lauern", .5f, .5f)); Spiel.I.Schau(transform.position, 6.5f); Dann(1.4f, () => { Werk.Springt(); Spiel.I.ui.Hinweis("Der Ring springt über die Mauer"); });
            Dann(3.8f, () => { Schleier(true); Wirkung.Glut(Brust, new Color(1f, .8f, .5f), 16, .5f, .28f, .9f, 1.8f); Spiel.I.ui.Hinweis("Das Licht geht durch ihren Schleier. Sie ist jünger, als du gedacht hast"); });
            Dann(6.4f, () => { Schleier(false); Ton.Spiele("Schleier", transform.position); Spiel.I.ui.Hinweis("Sie zieht den Schleier über sich und deckt sich zu"); figur.Tat("Tod", 1.6f); Wirkung.Rauch(Brust, new Color(.34f, .34f, .44f, .7f), 14, .7f, 2.2f, 1.6f); });
            Dann(8.6f, () => { figur.gameObject.SetActive(false); Wirkung.Rauch(transform.position + Vector3.up * .4f, new Color(.34f, .34f, .44f, .6f), 10, .7f, 1.8f); Werk.Lomacil(Spiel.I.held.Tat("lomacil_geredet")); }); Dann(15, () => Spiel.I.MutterBesiegt(Beuteort));
        }
        /// Der Schleier ist ein eigenes Netz. Fällt das Licht der tausend Feuer hindurch, sieht man das Gesicht dahinter.
        Material dicht, licht;
        void Schleier(bool durch)
        {
            foreach (var r in figur.GetComponentsInChildren<SkinnedMeshRenderer>()) if (r.name == "Schleier")
            {
                if (durch && !licht) { dicht = r.sharedMaterial; licht = new Material(Schatten.Nebel) { name = "Schleier im Licht" }; licht.SetTexture("_BaseMap", dicht.GetTexture("_BaseMap")); licht.SetColor("_Schein", new Color(1f, .72f, .40f)); licht.SetFloat("_Kraft", 1.1f); licht.SetFloat("_Hoehe", 2.6f); }
                if (dicht) r.sharedMaterial = durch ? licht : dicht;
            }
        }
        protected override void OnDestroy() { base.OnDestroy(); Wirkung.Ende(faden); if (licht) Destroy(licht); }
    }
}
