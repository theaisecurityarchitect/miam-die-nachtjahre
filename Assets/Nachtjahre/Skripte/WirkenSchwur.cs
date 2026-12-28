using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Schwur, Lager und Bann: was Schilde auffangen, was am Feuer geschieht und wer sich merkt, wer zuerst zugeschlagen hat.
    public partial class Spieler
    {
        Gegner ersterFeind; float fangZ, lagerT, glockeT; int blindNr; static readonly Color Schwurgold = new(1f, .88f, .58f), Leinen = new(.93f, .90f, .82f);
        /// Steht der Held an einem eigenen Feuer: in einer Fläche oder unter einer Aura?
        bool AmLager { get { if (inFlaeche > 0) return true; for (int i = 0; i < segen.Count; i++) if (segen[i].f != null && segen[i].f.art == "aura") return true; return false; } }

        // ------------------------------------------------------------ Kräfte
        float SchwurBonus(Gegner g, Faehigkeit f, bool diener)
        {
            float b = 0; if (g == ersterFeind) b += R("erinnern"); if (g.schwere >= 3 || g.anfuehrer || g.d != null && g.d.verhalten == "schild") b += R("wuchtig"); if (fangZ > 0 && !diener && !f.nebenbei) { b += fangZ; fangZ = 0; Wirkung.Funken(g.Brust, Schwurgold * 2, 12, 7); } return b;
        }
        /// Ein Schild hat etwas aufgehalten.
        void Aufgefangen() { float z = R("m_abgefangen"); if (z > 0) fangZ = Mathf.Min(z * 3, fangZ + z); }
        void SchwurFolgen(Gegner g, Faehigkeit f, float ist, bool grund)
        {
            float z; bool schlag = f.art is "hieb" or "nova" or "regen"; var p = g.transform.position; if (grund && (z = R("dritterblind")) > 0 && ++blindNr % 3 == 0 && !g.tot) { g.blendT = Mathf.Max(g.blendT, z / Mathf.Max(1, Mathf.Sqrt(g.schwere))); Wirkung.Zeichne(Zeichen.Schein, p, 1.2f, Schwurgold, .3f); }
            if (schlag && (z = R("m_schwerehand")) > 0) Heile(Mathf.Min(maxLeben * .03f, ist * z), true); if (schlag && (z = R("m_glockenfeuer")) > 0 && glockeT <= 0 && AmLager) { glockeT = .8f; var k = f.Neben.Kopie(); k.element = "feuer"; Sprenge(p, 3, k, z / Mathf.Max(.25f, k.schaden), .8f); }
            if ((z = R("m_bannmeile")) > 0 && f.art is "aura" or "zone" && !g.tot) Verfluche(g, f, z, 0, 4);
        }
        void SchwurSieg(Mal m, Vector3 p) { float z = R("m_gelegenheit"); if (z <= 0 || m == null || !m.Verflucht) return; Heile(maxLeben * z, true); kraft = Mathf.Min(maxKraft, kraft + 100 * z); Wirkung.Band(p + Vector3.up, Brust, .12f, Leinen * 1.4f, .5f); }
        /// Wer trotz Schwur zuschlägt, trägt es ab jetzt.
        void Bezeugt(Gegner g) { float z = R("m_zeuge"); if (z <= 0 || g.tot) return; Verfluche(g, held.Klasse.faehigkeiten[0], z, 0, 5); Schwaeche(g, held.Klasse.faehigkeiten[0], z * .7f, 5); }
        void SchwurUhren(float dt)
        {
            glockeT -= dt; if (!Spiel.I.ImKampf) { ersterFeind = null; fangZ = 0; } if ((lagerT -= dt) > 0) return; lagerT = .5f; float z = R("m_auraheil"); if (z > 0 && leben < maxLeben && AmLager) Heile(maxLeben * z * .5f, true);
            if ((z = SegenRegel("jeder")) > 0 && leben < maxLeben) { var l = Hol(transform.position, 9); int n = Mathf.Min(8, l.Count) + Diener.Nahe(this, 9); Gib(l); if (n > 0) Heile(maxLeben * z * n * .5f, true); }
        }
        float Verbunden(float m) { if (lastTat > 1.5f) m *= 1 + R("ruhigeheilung"); float z = R("reinigt"); if (z > 0 && m >= maxLeben * .03f && (fesselT > 0 || frostT > 0 || brandT > 0 || langsamT > 0) && Random.value < z) { fesselT = frostT = brandT = langsamT = 0; Pracht.Teile(5, Brust, new Color(.75f, .92f, 1f), 10, .4f, .14f, .7f, Vector3.up * 1.5f, 1.4f); } return m; }
        /// Schweigen: Wer gebannt wird und andere ruft oder zaubert, bricht ab.
        void Verstummt(Gegner g) { float z = R("schweigen"); if (z > 0 && g.d != null && (g.d.schirm || g.d.verhalten is "fern" or "zauber" or "weberin" or "gift" or "dach")) g.wankT = Mathf.Max(g.wankT, z / Mathf.Max(1, Mathf.Sqrt(g.schwere))); }

        // ------------------------------------------------------------ Bilder
        void Glocke(Vector3 p, float R, Color c)
        {
            Koerper.Falle("glocke", p + Vector3.up * 5.4f, p + Vector3.up * 4.6f, c, 2.6f, .9f); for (int i = 0; i < 4; i++) { int k = i; Spiel.I.Spaeter(i * .13f, () => { Wirkung.Zeichne(Zeichen.Welle, p, R * (.45f + .2f * k), c * (1.8f - .3f * k), .6f); if (k % 2 == 0) Ton.Spiele("Glimmen", p, .9f - .2f * k); }); } for (int i = 0; i < 10; i++) { var d = Quaternion.Euler(0, i * 36, 0) * Vector3.forward; Wirkung.Band(p + d * .8f + Vector3.up * 2.4f, p + d * R + Vector3.up * .3f, .10f, c * 1.5f, .45f); } Wirkung.Licht(p + Vector3.up * 4, c, 70, R * 2.4f, .7f); Spiel.I.Halt(.05f);
        }
        /// Keiner bleibt liegen: Tücher, Hände, ein heller Boden.
        void Heimtragen(Faehigkeit f, Vector3 p, float R)
        {
            var c = f.Farbe; Pracht.Wucht(p, R, Pracht.Stoff.Gewebe, c); Wirkung.Zeichne(Zeichen.Schein, p, R * 1.3f, Leinen, 1.1f); for (int i = 0; i < 14; i++) { var q = p + Quaternion.Euler(0, i * 137.5f, 0) * Vector3.forward * R * Mathf.Sqrt((i + 1) / 15f); float t = Abst(p, q) * .05f; Spiel.I.Spaeter(t, () => { Koerper.Falle("tuch", q + Vector3.up * .5f, q + Vector3.up * 2.6f, Leinen, .7f, 1.1f, 40); Wirkung.Glut(q, c, 3, .3f, .4f, 1.1f, 1.8f); }); } var l = Hol(p, R); foreach (var g in l) { Wirkung.Band(g.Brust, Brust, .13f, Leinen * 1.5f, .8f); Wirkung.Band(g.transform.position + new Vector3(-.6f, .2f, 0), g.transform.position + new Vector3(.6f, .2f, 0), .16f, c * 1.4f, 1); } Gib(l); Pracht.Saeule(f, p, 1.3f, Leinen * 2, .9f, 0, 0, 9); Spiel.I.Halt(.06f);
        }
        void Steinkreis(Vector3 p, float r, float dauer) { int n = Mathf.RoundToInt(r * 3.4f); for (int i = 0; i < n; i++) { float a = i * 6.2832f / n; Koerper.Wachse("stein", p + new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)) * r * .97f, new Color(.6f, .55f, .48f), Random.Range(.55f, .85f), dauer, 25); } }
        /// Sieben Feuer, wie am ersten Strand. Jedes hat sein eigenes Holz.
        void SiebenFeuer(Faehigkeit f, Vector3 p, float r, float dauer)
        {
            for (int i = 0; i < 7; i++) { var q = p + (i == 0 ? Vector3.zero : Quaternion.Euler(0, i * 60, 0) * Vector3.forward * r * .68f); int k = i; Spiel.I.Spaeter(i * .09f, () => { for (int j = 0; j < 3; j++) Koerper.Steige("planke", q, Quaternion.Euler(-58, j * 120 + k * 17, 0), Color.white, .8f, dauer - k * .09f); Pracht.Spritze(Pracht.Stoff.Feuer, q + Vector3.up * .3f, f.Farbe, .4f, 1.2f); Wirkung.Licht(q + Vector3.up, f.Farbe, 26, 7, .8f); Ton.Spiele("Zauber_feuer", q, .35f); float t = 0; Spiel.I.Jeden(dauer - .8f, dt => { if (!this) return; t += dt; if (Random.value < dt * 20) Pracht.Teile(7, q + Vector3.up * .35f, f.Farbe, 1, .16f, .9f, .6f, Vector3.up * 1.7f, .25f); if (Random.value < dt * 5) Wirkung.Glut(q + Vector3.up * .6f, f.Farbe, 1, .2f, .3f, 1.3f, 1.8f); }); }); }
        }
        /// Der Holzstoß des Strandfeuers, solange die Aura hält: um den Helden, klein, aus Treibholz
        void Treibholz(Color c) { var p = transform.position; for (int j = 0; j < 4; j++) Koerper.Steige("planke", p + Quaternion.Euler(0, j * 90, 0) * blick * 1.1f, Quaternion.Euler(-55, j * 90 + 20, 0), Color.white, .8f, 1.4f); Pracht.Spritze(Pracht.Stoff.Feuer, p + Vector3.up * .3f, c, .9f, 1.3f); }
        void Handauflegen(Color c) { var p = transform.position + blick * .9f; Koerper.Wachse("stein", p, new Color(.7f, .6f, .5f), 1.7f, 1.6f, 6); Wirkung.Zeichne(Zeichen.Schein, p, 1.5f, new Color(1f, .62f, .30f), 1.4f); for (int i = 0; i < 5; i++) Wirkung.Band(p + Vector3.up * 1.15f, p + Vector3.up * 1.2f + Quaternion.Euler(0, (i - 2) * 24, 0) * blick * (.42f - .05f * Mathf.Abs(i - 1.5f)), .08f, new Color(1f, .75f, .42f) * 1.9f, 1.3f); Wirkung.Glut(p + Vector3.up, new Color(1f, .7f, .4f), 8, .4f, .4f, 1.4f, 1); }
        /// Alle Blicke auf einen: helle Linien aus dem Kreis zur Mitte, dann ein dunkler Schlag.
        void Urteil(Faehigkeit f, Vector3 m, float r) { var c = f.Farbe; for (int i = 0; i < 12; i++) { var d = Quaternion.Euler(0, i * 30, 0) * Vector3.forward; Koerper.Steige("stab", m + d * r, Quaternion.Euler(-90, 0, 0), new Color(.36f, .26f, .52f), .62f, f.dauer + .5f); Wirkung.Band(m + d * r + Vector3.up * 1.7f, m + Vector3.up * .4f, .06f, c * 1.3f, f.dauer); } Wirkung.Rauch(m + Vector3.up * .4f, new Color(.07f, .04f, .12f, .7f), 14, r * .5f, 2.6f, 1.6f); Spiel.I.Spaeter(f.dauer, () => { if (!this || tot) return; Koerper.Falle("kolben", m + Vector3.up * 9, m + Vector3.up * .8f, c, 3.4f, .12f); Pracht.Saeule(f, m, 1.6f, c * 2.2f, .7f, 0, 0, 11); Spiel.I.Halt(.09f); }); }
    }
}
