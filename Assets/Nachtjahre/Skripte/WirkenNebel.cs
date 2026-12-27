using System.Collections.Generic;
using Unity.Scripting.LifecycleManagement;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Leute aus dem Nebel: Sie steigen auf, tun eine Sache und sinken wieder zurück. Reine Bilder, sie kämpfen nicht. Was kämpft, ist ein Diener.
    [NoAutoStaticsCleanup]
    public class Nebelleute : MonoBehaviour
    {
        const int Hoechstens = 9; static Nebelleute _i; static Nebelleute I => _i ? _i : Spiel.I ? _i = Spiel.I.gameObject.AddComponent<Nebelleute>() : null;
        class Einer { public Figur f; public bool frau; public Vector3 von, nach, blick; public Transform um; public float t, dauer, weit, winkel, schnell, tatBei; public string tat; }
        readonly List<Einer> da = new(); readonly Stack<Einer> maenner = new(), frauen = new(); int nr;
        Einer Neu(Vector3 p, Vector3 blick, float dauer)
        {
            if (da.Count >= Hoechstens) return null; bool frau = nr++ % 2 == 1; var st = frau ? frauen : maenner; Einer e = null; while (st.Count > 0 && (e == null || !e.f)) e = st.Pop(); if (e == null || !e.f) e = new Einer { frau = frau, f = Schatten.Zieh(frau ? "Klagende" : "Schemen", transform, new Color(.55f, .80f, .95f), false, false, 1.9f) };
            e.f.animator.enabled = true; e.f.Sichtbar(true); p.y = 0; e.von = e.nach = p; blick.y = 0; e.blick = blick.sqrMagnitude > .01f ? blick.normalized : Vector3.forward; e.um = null; e.t = 0; e.dauer = Mathf.Max(.5f, dauer); e.tat = null; e.tatBei = 0; da.Add(e); e.f.Lauf("Stehen"); return e;
        }
        /// Steht da und sieht jemanden an. tat: eine Bewegung der Figur, nach bei Sekunden
        public static void Steht(Vector3 p, Vector3 blick, float dauer, string tat = null, float bei = .2f) { if (Funk.Dran) Netz.Neu(Post.NebelSteht).V(p).V(blick).F(dauer).S(tat).F(bei).Lose(); using var _still = Funk.Still(); var e = I ? I.Neu(p, blick, dauer) : null; if (e == null) return; e.tat = tat; e.tatBei = bei; I.Stell(e); }
        public static void Geht(Vector3 von, Vector3 nach, float dauer) { if (Funk.Dran) Netz.Neu(Post.NebelGeht).V(von).V(nach).F(dauer).Lose(); using var _still = Funk.Still(); var e = I ? I.Neu(von, nach - von, dauer) : null; if (e == null) return; nach.y = 0; e.nach = nach; e.f.Lauf("Laufen", Mathf.Clamp(Vector3.Distance(e.von, nach) / e.dauer / 5.2f, .4f, 1.4f)); I.Stell(e); }
        public static void Umringt(Transform um, float weit, int n, float dauer, float schnell) { if (Funk.Dran) Netz.Neu(Post.NebelUm).U(Funk.Nr(um)).F(weit).U(n).F(dauer).F(schnell).Lose(); using var _still = Funk.Still(); for (int i = 0; i < n; i++) { var e = I ? I.Neu(um.position, Vector3.forward, dauer) : null; if (e == null) return; e.um = um; e.weit = weit; e.winkel = i * 6.2832f / n; e.schnell = schnell; e.f.Lauf("Laufen", Mathf.Clamp(weit * schnell / 5.2f, .5f, 1.5f)); I.Stell(e); } }
        void Stell(Einer e)
        {
            float auf = Mathf.Min(1, Mathf.Min(e.t * 3.2f, (e.dauer - e.t) * 2.6f)); auf = Mathf.SmoothStep(0, 1, auf); var t = e.f.transform; Vector3 p = e.von, b = e.blick; if (e.um) { float a = e.winkel + e.t * e.schnell; var r = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)); p = e.um.position + r * e.weit; b = new Vector3(-r.z, 0, r.x) * Mathf.Sign(e.schnell); } else if (e.nach != e.von) p = Vector3.Lerp(e.von, e.nach, e.t / e.dauer); p.y = -1.9f * (1 - auf); t.SetPositionAndRotation(p, Quaternion.LookRotation(b));
        }
        void Update()
        {
            float dt = Time.deltaTime; if (dt <= 0) return; for (int i = da.Count - 1; i >= 0; i--) { var e = da[i]; if (!e.f) { da.RemoveAt(i); continue; } float vor = e.t; e.t += dt; if (e.t >= e.dauer) { Weg(i); continue; } if (e.tat != null && vor <= e.tatBei && e.t > e.tatBei) { e.f.Tat(e.tat, Mathf.Max(.4f, Mathf.Min(1.2f, e.dauer - e.tatBei))); e.tat = null; } Stell(e); if (Random.value < dt * 5) Pracht.Teile(3, e.f.transform.position * 1 + Vector3.up * .3f, new Color(.62f, .78f, .88f, .3f), 1, .35f, 1.2f, 1.1f, Vector3.up * .2f, .3f); }
        }
        void Weg(int i) { var e = da[i]; da.RemoveAt(i); if (!e.f) return; e.um = null; e.f.Sichtbar(false); e.f.animator.enabled = false; (e.frau ? frauen : maenner).Push(e); }
        public static void Leere() { if (!_i) return; for (int i = _i.da.Count - 1; i >= 0; i--) _i.Weg(i); }
    }

    /// Nebel, Schiffsholz und Namen: was die Gaben daraus machen und wie es aussieht.
    public partial class Spieler
    {
        float kojeT, werdaT, splitterT; static readonly Color Seeluft = new(.62f, .78f, .88f, .45f), Lampenblau = new(.62f, .84f, 1f);
        bool Geleitet => wirbelT > 0 && wirbel != null && wirbel.form == "geleit";

        // ------------------------------------------------------------ Gehen lassen
        /// Ein Schemen geht. Wer im Guten geht, lässt etwas da.
        public void Gegangen(Vector3 p)
        {
            if (tot) return; float z; if ((z = R("dank")) > 0) { kraft = Mathf.Min(maxKraft, kraft + z); Wirkung.Band(p + Vector3.up, Brust, .08f, Lampenblau * 1.4f, .5f); } if ((z = R("m_faehrdienst")) <= 0) return;
            Heile(maxLeben * z * .06f, true); var g = Naechster(p, 9); if (!g) return; var f = letzte ?? held.Klasse.faehigkeiten[0]; var k = f.Neben.Kopie(); k.element = "licht"; Wirkung.Band(p + Vector3.up * 1.3f, g.Brust, .22f, new Color(1f, .94f, .74f) * 1.8f, .4f); Triff(g, k, z / Mathf.Max(.25f, k.schaden), Vector3.zero, 1);
        }
        /// Alle auf einmal, mit Dank. Je mehr gehen, desto heller wird es.
        Faehigkeit Entlasse(Faehigkeit f, float z) { int n = Diener.AlleGehen(this); if (n == 0) return f; Heile(maxLeben * z * n); f = f.Kopie(); f.schaden *= 1 + .25f * n; return f; }

        // ------------------------------------------------------------ Schilde aus Holz
        void HolzBricht()
        {
            if (tot) return; float z; var p = transform.position; var f = letzte ?? held.Klasse.faehigkeiten[0]; if ((z = R("schildsplitter")) > 0 && splitterT <= 0) { splitterT = 1; for (int i = 0; i < 12; i++) Koerper.Wirf("planke", Brust, Quaternion.Euler(0, i * 30, 0) * Vector3.forward * 10 + Vector3.up * 1.5f, f.Farbe, .55f, .5f); var k = f.Neben.Kopie(); k.element = "erde"; Rundum(p, 4.2f, k, .7f, z / Mathf.Max(.25f, k.schaden)); Pracht.Wucht(p, 4.2f, Pracht.Stoff.Erde, new Color(.78f, .60f, .40f)); Ton.Spiele("Einschlag_erde", p, .7f); }
            if ((z = R("m_leerekojen")) <= 0 || kojeT > 0 || Handlungsunfaehig) return; kojeT = 9; var n = f.Neben.Kopie(); n.art = "zone"; n.form = "nebelbank"; n.element = "eis"; n.schaden = .3f; n.takt = .5f; n.dauer = 4; n.stamm = "nebelbank"; Zone.Lege(this, p, 2.8f, n, new Color(.55f, .80f, .95f)); Wirkung.Rauch(p + Vector3.up, Seeluft, 14, .8f, 2, 1.4f); weg = null; transform.position = G.Bewege(p, -blick * 4.5f, radius); Verbirg(z);
        }
        /// Neue Namen auf der Liste sind Holz am Rumpf.
        void NeuVerflucht(Gegner g) { float z = R("m_ladeliste"); if (z <= 0) return; SchildPlus(maxLeben * z, maxLeben * .3f); Wirkung.Band(g.Brust, Brust, .06f, new Color(.78f, .60f, .40f) * 1.4f, .35f); }
        void NebelUhren(float dt)
        {
            kojeT -= dt; splitterT -= dt; if ((werdaT -= dt) > 0) return; werdaT = .9f; float z = R("m_werda"); if (z <= 0) return;
            for (int i = male.Liste.Count - 1; i >= 0; i--) { if (i >= male.Liste.Count) continue; var m = male.Liste[i]; var g = m.g; if (!m.Verflucht || m.f == null || !g || g.tot || g.friedlich || g.frostT <= 0 && g.blendT <= 0) continue; var n = Anderer(g.transform.position, 2.8f + g.radius, g); if (!n) continue; Pracht.Schnitt(m.f, g.transform.position, 1.7f, new Color(.7f, .9f, 1f) * 1.6f, .22f, Quaternion.LookRotation(Weg(g.transform.position, n)).eulerAngles.y, 110); Triff(n, m.f.Neben, z / Mathf.Max(.25f, m.f.schaden), Weg(g.transform.position, n) * 2, 0); }
        }
        float NebelSchutz(Gegner g) { float w = 1; if (inFlaeche > 0) w *= 1 - Mathf.Min(.5f, R("nebelschutz")); if (g && Abst(g.transform.position, transform.position) > 7) w *= 1 - Mathf.Min(.5f, R("fernschutz")); return w; }
        void NebelSieg(Vector3 p) { float z = R("totenwache"); if (z <= 0 || Abst(p, transform.position) > 9) return; Heile(maxLeben * z, true); Wirkung.Glut(p + Vector3.up * .5f, new Color(1f, .94f, .74f), 4, .3f, .4f, 1.2f, 1.6f); }

        // ------------------------------------------------------------ Bilder
        /// Vier ziehen an einem Tau, und in der Mitte wird es eng.
        void Tauziehen(Faehigkeit f, Vector3 m, float r) { for (int i = 0; i < 4; i++) { var q = m + Quaternion.Euler(0, i * 90 + 45, 0) * Vector3.forward * (r + .6f); if (G.Frei(q)) Nebelleute.Steht(q, m - q, f.dauer + .7f, "Rufen", .15f); Wirkung.Band(q + Vector3.up * 1.1f, m + Vector3.up * .5f, .11f, new Color(.80f, .70f, .52f) * 1.2f, f.dauer + .2f); } Wirkung.Rauch(m + Vector3.up * .3f, Seeluft, 10, r * .5f, 2.2f, 1.4f); }
        /// Jeder sieht jemanden vor sich, an den er nicht denken wollte.
        void Gesichter(Vector3 p, float R) { int n = 0; var l = Hol(p, R); foreach (var g in l) { if (n++ >= 6) break; var r = Weg(p, g); Nebelleute.Steht(g.transform.position - r * (g.radius + .9f), r, 1.5f); Wirkung.Rauch(g.Brust - r * .7f, Seeluft, 3, .3f, 1.4f, 1.2f); } Gib(l); if (n == 0) for (int i = 0; i < 4; i++) { var r = Quaternion.Euler(0, i * 90, 0) * blick; Nebelleute.Steht(p + r * R * .6f, r, 1.4f); } }
        /// Ein Rumpf hebt sich um den Helden aus dem Boden: Kiel, Spanten, ein Mast mit dem Rest eines Segels.
        void Schiffsrumpf(Vector3 p, float R, Color c)
        {
            var r = blick; var quer = Vector3.Cross(Vector3.up, r); var holz = new Color(.55f, .42f, .30f); for (int i = -4; i <= 4; i++) { float s = i / 4.6f, breit = R * .42f * Mathf.Sqrt(1 - s * s), hoch = 2.5f + 1.1f * s * s; var q = p + r * (s * R * .95f); int k = i; Spiel.I.Spaeter((i + 4) * .03f, () => { foreach (int seite in new[] { -1, 1 }) Koerper.Steige("spante", q + quer * seite * breit * .35f, Quaternion.LookRotation(r * seite) * Quaternion.Euler(-90, 0, 0), holz, hoch, 1.9f); Pracht.Teile(5, q + Vector3.up * .4f, new Color(.65f, .86f, 1f), 7, breit, .17f, .8f, Vector3.up * 5, 2); }); }
            Koerper.Steige("stab", p + r * .4f, Quaternion.Euler(-90 + 7, 0, 0), holz, 1.9f, 1.9f); Koerper.Falle("tuch", p + r * .4f + Vector3.up * 5.2f, p + r * .4f + Vector3.up * 5, new Color(.62f, .72f, .78f), 2.3f, 1.7f); Wirkung.Rauch(p + Vector3.up * .4f, Seeluft, 18, R * .5f, 2.8f, 2); Wirkung.Zeichne(Zeichen.Welle, p, R * 1.1f, new Color(.55f, .80f, .95f) * 1.4f, .8f); Spiel.I.Halt(.07f); Spiel.I.Wackle(.7f);
        }
        /// Sie gehen, und es wird warm.
        void Abschied(Faehigkeit f, Vector3 p, float R) { var c = f.Farbe; Pracht.Wucht(p, R, Pracht.Stoff.Licht, new Color(1f, .93f, .74f)); Wirkung.Zeichne(Zeichen.Schein, p, R * 1.2f, new Color(1f, .93f, .74f), 1); for (int i = 0; i < 9; i++) { var q = p + Quaternion.Euler(0, i * 137.5f, 0) * Vector3.forward * R * Mathf.Sqrt((i + 1) / 10f); Koerper.Falle("laterne", q + Vector3.up * .6f, q + Vector3.up * (4.5f + i % 3), i % 3 == 0 ? new Color(1f, .9f, .62f) : c, .5f, 1.9f); Wirkung.Glut(q + Vector3.up * .4f, c, 3, .2f, .4f, 1.6f, 2); } Wirkung.Licht(p + Vector3.up * 3, new Color(1f, .93f, .78f), 70, 16, 1); }
        /// Eine Straße aus Licht, und einige gehen sie gleich.
        void Lichtweg(Faehigkeit f, Vector3 von, Vector3 r, float weit) { var quer = Vector3.Cross(Vector3.up, r); for (int i = 0; i < 4; i++) { int k = i; Spiel.I.Spaeter(.15f + i * .16f, () => { if (this) Nebelleute.Geht(von + r * (1 + k) + quer * (k % 2 == 0 ? .7f : -.7f), von + r * weit * .95f + quer * (k % 2 == 0 ? .5f : -.5f), 2.6f); }); } for (int i = -1; i <= 1; i += 2) Wirkung.Band(von + quer * i * f.radius + Vector3.up * .1f, von + r * weit + quer * i * f.radius * .7f + Vector3.up * .1f, .16f, f.Farbe * 1.8f, 2.4f); }
        /// Drei kurze Striche in der Luft, wie Schrift, die man nicht lesen kann
        public static void Schriftzug(Vector3 p, Color c, float dauer) { if (Funk.Dran) Netz.Neu(Post.Schrift).V(p).C(c).F(dauer).Lose(); using var _still = Funk.Still(); for (int i = 0; i < 5; i++) { float x = (i - 2) * .17f; Wirkung.Band(p + new Vector3(x, Random.Range(0, .08f), 0), p + new Vector3(x + Random.Range(-.08f, .12f), Random.Range(.18f, .34f), 0), .045f, c, dauer); } }
    }
}
