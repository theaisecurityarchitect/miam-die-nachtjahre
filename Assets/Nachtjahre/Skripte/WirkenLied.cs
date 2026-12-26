using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Lieder, Schritte und Saiten: was ein Lied bewirkt, solange es klingt, und wer daraus aufsteht.
    public partial class Spieler
    {
        int liedNr, tonNr; float mitT, liedT, schrittT, nagelT, klangT, lobT; bool klangFrei; static readonly Color Mondlicht = new(.92f, .93f, .86f), Notenlila = new(.74f, .70f, .92f);
        bool Singt { get { for (int i = 0; i < segen.Count; i++) if (segen[i].f != null && segen[i].f.art is "segen" or "aura") return true; return false; } }
        bool Leise(Gegner g) { var m = male.Von(g); return m != null && m.t > 0 && m.schwach > 0; }

        // ------------------------------------------------------------ Kräfte
        float LiedBonus(Gegner g, Faehigkeit f, bool diener)
        {
            float z = f.R("dritterschlag"); if (z <= 0 || diener || f.nebenbei) return 0; if (++tonNr % 3 != 0) return 0; g.schockT = Mathf.Max(g.schockT, 2.5f); Wirkung.Zeichne(Zeichen.Welle, g.transform.position, 1.5f, f.Farbe * 1.1f, .4f); Ton.Spiele("Glimmen", g.transform.position, .7f); return z;
        }
        /// Jedes dritte Lied hält länger.
        float Kehrreim(Faehigkeit f)
        {
            if (f.art is not ("segen" or "aura")) return 1; float z = R("m_beideufer"); if (z > 0) { var l = Hol(transform.position, 8); foreach (var g in l) { Schwaeche(g, f, z, 6); Pracht.Teile(3, g.Brust, new Color(.16f, .12f, .24f, .4f), 2, .3f, 1, 1.1f, Vector3.up * .3f, .2f); } Gib(l); } return R("kehrreim") > 0 && ++liedNr % 3 == 0 ? 1 + R("kehrreim") : 1;
        }
        /// Klang geht durch Rüstung, wenn der darin schon nicht mehr recht bei der Sache ist.
        float Dissonanz(Faehigkeit f, Mal m) => f.element == "sturm" && m != null && m.t > 0 && m.schwach > 0 ? Mathf.Min(.9f, R("m_dissonanz")) : 0;
        /// Geschwächte Feinde kommen aus dem Takt.
        bool Verpasst(Gegner g) { float z = R("langepause") + (nachRolle < 2.5f ? R("m_letztertanz") : 0); return z > 0 && Random.value < z && Leise(g); }
        /// Zur rechten Zeit ausgewichen: Der nächste Klang ist frei.
        void Einsatz(Wesen von) { float z = R("einsatz"); if (z <= 0 || rolleT <= 0 || klangFrei || klangT > 0 || von is not Gegner || Random.value >= z) return; klangFrei = true; klangT = 2; Wirkung.Zeichne(Zeichen.Welle, transform.position, 1.6f, Notenlila * .9f, .4f); Ton.Spiele("Glimmen", transform.position, .5f); }
        void Mitsingen() { float z = R("mitsingen"); if (z <= 0 || mitT > 0) return; mitT = 1.5f; Diener.Verlaengere(this, z, transform.position, 16); }
        void LiedFolgen(Gegner g, Faehigkeit f, float ist, bool diener, bool grund)
        {
            float z; var p = g.transform.position; if (diener) { if ((z = R("m_volkslied")) > 0) Heile(maxLeben * z, true); if ((z = R("m_entmutigt")) > 0) Schwaeche(g, f, z, 5); return; }
            if (grund && lobT <= 0 && !g.tot && (z = SegenRegel("lobt")) > 0) { lobT = .4f; var s = SegenMit("lobt"); Pracht.Schnitt(s, p, 2, s.Farbe * .9f, .28f, Random.value * 360, 170); Triff(g, s.Neben, z / Mathf.Max(.25f, s.schaden), blick * 3, .3f); }
            if (grund && f.art == "geschoss" && (z = R("m_signalglas")) > 0) for (int i = 0; i < Held.Plaetze; i++) if (abkling[i] > 0 && held.Auf(i) is { art: "segen" or "aura" }) Kuerze(z, i); if (f.element != "sturm") return;
            if ((z = R("halle")) > 0 && !g.tot && Random.value < z && AnWand(p, g.radius)) { Wirkung.Zeichne(Zeichen.Welle, p, 1.8f, f.Farbe * .9f, .35f); Triff(g, f.Neben, .6f, Vector3.zero, .2f); }
            if ((z = R("m_naegel")) > 0 && nagelT <= 0 && Diener.Bei(this, p, 14, out var ort)) { var n = Naechster(ort, 6); if (n) { nagelT = .5f; Wirkung.Zickzack(ort + Vector3.up * 1.3f, n.Brust, .10f, f.Farbe * 1.1f); Triff(n, f.Neben, z / Mathf.Max(.25f, f.schaden), Vector3.zero, .4f); } }
        }
        bool AnWand(Vector3 p, float r) { for (int i = 0; i < 8; i++) if (!G.Frei(p + Quaternion.Euler(0, i * 45, 0) * Vector3.forward * (r + 2.2f))) return true; return false; }
        void LiedUhren(float dt)
        {
            mitT -= dt; nagelT -= dt; klangT -= dt; lobT -= dt; float z; var p = transform.position; if (!Spiel.I.ImKampf) klangFrei = false;
            if (laeuft && Spiel.I.ImKampf && (z = R("m_gegentakt")) > 0 && (schrittT -= dt) <= 0) { schrittT = 1; var g = Naechster(p, 7); if (g) { var k = held.Klasse.faehigkeiten[0].Neben; Wirkung.Band(p + Vector3.up * .1f, g.transform.position + Vector3.up * .2f, .10f, Notenlila * 1.2f, .3f); Wirkung.Zeichne(Zeichen.Welle, p, .8f, Notenlila * .8f, .3f); Triff(g, k, z / Mathf.Max(.25f, k.schaden), Vector3.zero, .4f); } }
            if ((liedT -= dt) > 0) return; liedT = 1; if ((z = SegenRegel("beruhigt")) <= 0) return; var f = SegenMit("beruhigt"); var l = Hol(p, 7); foreach (var g in l) Schwaeche(g, f, z, 1.6f); Gib(l); Pracht.Teile(2, p + Vector3.up * 1.4f, f.Farbe, 2, .8f, .22f, 1.6f, Vector3.up * .5f, .4f);
        }
        /// Beim Ausweichen schlagen die Gestalten dorthin, wo der Held eben noch stand.
        void Reigen() { float z = R("m_reigen"); if (z <= 0) return; int n = Mathf.Min(3, Diener.Nahe(this, 14)); if (n == 0) return; var p = transform.position; var f = held.Klasse.faehigkeiten[0]; Spiel.I.Spaeter(.3f, () => { if (this && !tot) { for (int i = 0; i < 3; i++) Pracht.Schnitt(f, p, 1.6f + .5f * i, Notenlila * .9f, .3f, i * 120, 150); Sprenge(p, 2.8f, f, z * n / Mathf.Max(.25f, f.schaden), .6f); } }); }
        /// Eine Gestalt singt die letzte Fähigkeit nach. Falsch, wenn es nichts zum Nachsingen gibt.
        public bool Nachgesungen(Gegner g, float z) { if (z <= 0 || tot || !g || letzte == null || !Wiederholbar(letzte)) return false; var e = letzte.Echo(1).Kopie(); e.schaden *= z; e.nebenbei = true; Spiel.I.ui.Zahl(Brust + Vector3.up, letzte.name, letzte.Farbe, false); Form(e, g.transform.position, Zu(g.transform.position), .1f, .3f); return true; }
        /// Am Ende tanzen alle: im Kreis um den Helden, ob sie wollen oder nicht.
        void Tanzt(Faehigkeit f, Vector3 p, float r, float schnell, float dt)
        {
            var l = Hol(p, r); foreach (var g in l) { var d = g.transform.position - p; d.y = 0; float m = d.magnitude; if (m < .2f) continue; var q = new Vector3(d.z, 0, -d.x) / m; float s = schnell / Mathf.Max(1, Mathf.Sqrt(g.schwere)); g.Schiebe((q * s + d / m * (r * .62f - m)) * dt); g.transform.Rotate(0, 260 * dt / Mathf.Max(1, g.schwere), 0); } Gib(l);
            if (Random.value < dt * 16) { var a = Quaternion.Euler(0, Random.value * 360, 0) * Vector3.forward; Pracht.Teile(2, p + a * r * .8f + Vector3.up * Random.Range(.8f, 2.4f), Random.value < .5f ? Kerzengelb : f.Farbe, 1, .2f, .3f, 1.2f, Vector3.up * .6f + new Vector3(a.z, 0, -a.x) * 2, .3f); }
        }

        // ------------------------------------------------------------ Bilder
        /// Schwingende Saiten im Kreis, flach über dem Boden
        void Saitenklang(Vector3 p, float r, Color c, int n, float gier) { for (int i = 0; i < n; i++) { var a = Quaternion.Euler(0, gier + i * 360f / n, 0) * Vector3.forward; var b = Quaternion.Euler(0, gier + i * 360f / n + 74, 0) * Vector3.forward; Wirkung.Band(p + a * r + Vector3.up * .5f, p + b * r + Vector3.up * .5f, .045f, c, .55f + .04f * i); } }
        void Ruderschlag(Faehigkeit f, Vector3 p, float r)
        {
            for (int i = 0; i < 4; i++) { int k = i % 2 == 0 ? 1 : -1; var quer = Quaternion.Euler(0, 90, 0) * blick * k; var q = p + quer * r * .75f + blick * (i < 2 ? .9f : -.9f); Pracht.Teile(5, q, new Color(.66f, .82f, .92f), 3, .25f, .13f, .6f, -blick * 2.5f + Vector3.up * 1.8f, .7f); Wirkung.Band(p + quer * .6f + blick * (i < 2 ? .5f : -.3f) + Vector3.up * .6f, q + Vector3.up * .08f, .06f, new Color(.60f, .47f, .32f), .35f); } Wirkung.Zeichne(Zeichen.Welle, p, r, f.Farbe * .55f, .6f);
        }
        /// Der Mond geht auf, dort wo in jener Nacht keiner gesungen hat.
        void Mondlied(Faehigkeit f, Vector3 p, float R)
        {
            var hinten = Spiel.I.kamera ? Vector3.ProjectOnPlane(Spiel.I.kamera.transform.forward, Vector3.up).normalized : Vector3.forward; var o = p + hinten * R * .75f; Koerper.Falle("kugel", o + Vector3.up * .5f, o + Vector3.up * 6.2f, Mondlicht * .8f, 2.6f, 2.4f); Wirkung.Licht(o + Vector3.up * 4.5f, Mondlicht, 60, R * 2.2f, 2.2f); for (int i = 0; i < 9; i++) { var q = p + Quaternion.Euler(0, i * 137.5f, 0) * Vector3.forward * R * Mathf.Sqrt((i + 1) / 10f); Spiel.I.Spaeter(.15f + i * .06f, () => { Wirkung.Band(o + Vector3.up * 4.6f, q + Vector3.up * .1f, .09f, Mondlicht * .8f, .9f); Pracht.Teile(2, q + Vector3.up * .3f, Mondlicht, 3, .4f, .3f, 1.5f, Vector3.up * .8f, .3f); }); } Spiel.I.Halt(.05f);
        }
        void Saitenriss(Faehigkeit f, Vector3 p, float R) { for (int i = 0; i < 7; i++) { var d = Quaternion.Euler(0, i * 51.4f + Random.Range(-12, 12), 0) * Vector3.forward; Wirkung.Zickzack(p + Vector3.up * 1.2f, p + d * R + Vector3.up * .3f, .09f, f.Farbe * 1.1f, .3f); Pracht.Teile(4, p + d * R * .5f + Vector3.up, f.Farbe, 3, .3f, .8f, .8f, d * 4, 1.8f); } Spiel.I.Halt(.05f); Spiel.I.Wackle(.3f); }
        /// Nach dem Lied: Alles sinkt, nichts klingt nach.
        void Verklungen(Faehigkeit f, Vector3 p, float R)
        {
            for (int i = 0; i < 4; i++) { int k = i; Spiel.I.Spaeter(i * .14f, () => Wirkung.Zeichne(Zeichen.Welle, p, R * (1 - .22f * k), f.Farbe * (.9f - .18f * k), .8f)); } for (int i = 0; i < 24; i++) { var q = p + Quaternion.Euler(0, i * 137.5f, 0) * Vector3.forward * R * Mathf.Sqrt((i + 1) / 25f); Pracht.Teile(2, q + Vector3.up * Random.Range(1.4f, 2.8f), new Color(.66f, .56f, .84f), 1, .1f, .24f, 1.8f, Vector3.down * 1.1f, .1f); } Wirkung.Rauch(p + Vector3.up * .3f, new Color(.08f, .06f, .13f, .6f), 14, R * .5f, 2.4f, 2); Spiel.I.Halt(.09f);
        }
        void Handanhand(Faehigkeit f, Vector3 von, Vector3 p, Gegner g) { var c = f.Farbe; var m = (von + p) * .5f + Vector3.down * .25f; Wirkung.Band(von, m, .12f, Kerzengelb * .9f, 1.1f); Wirkung.Band(m, p, .12f, c * 1.1f, 1.1f); Pracht.Schnitt(f, g.transform.position, 1.2f, c * .8f, .4f, Random.value * 360, 300); Pracht.Teile(4, p, c, 3, .2f, .5f, .7f, Vector3.up, .8f); }
        /// Drei Schwäne aus Holz und Licht, hintereinander, dann sind sie vorbei.
        void Schwanenzug(Faehigkeit f, Vector3 von, Vector3 r, float weit, float schnell) { var quer = Vector3.Cross(Vector3.up, r); for (int i = 0; i < 3; i++) { int k = i; Spiel.I.Spaeter(i * .13f, () => { var o = von + r * (1 - k * .3f) + quer * (k == 0 ? 0 : k == 1 ? 1.5f : -1.5f) + Vector3.up * .35f; Koerper.Wirf("schwan", o, r * schnell * .9f, f.Farbe, k == 0 ? 3.4f : 2.1f, weit / schnell, 0, 0); Wirkung.Licht(o + r * 3 + Vector3.up, f.Farbe, 16, 7, .7f); }); } }
        /// Hinter dem Helden steht der aus dem Lied: größer, gerader, etwas durchsichtig.
        void Lobstrophe(Faehigkeit f, Vector3 p, float d)
        {
            if (!Spiel.I.hallen) return; var fig = Schatten.Zieh(held.Klasse.figur, Spiel.I.hallen.transform, f.Farbe * .8f, false, true, 1.2f); fig.transform.localScale = Vector3.one * 1.65f; fig.Lauf("Bereit"); float t = 0; void Stell() { if (!fig) return; var hin = Spiel.I.kamera ? Vector3.ProjectOnPlane(Spiel.I.kamera.transform.forward, Vector3.up).normalized : -blick; float auf = Mathf.SmoothStep(0, 1, Mathf.Min(t * 2, (d - t) * 1.6f)); fig.transform.SetPositionAndRotation(transform.position + hin * 1.5f + Vector3.up * (-3.2f * (1 - auf)), Quaternion.LookRotation(blick)); }
            Stell(); Spiel.I.Jeden(d, dt => { t += dt; if (!this || tot || SegenMit("lobt") == null) t = Mathf.Max(t, d - .5f); Stell(); }); Spiel.I.Spaeter(d + .1f, () => { if (fig) Destroy(fig.gameObject); }); Saitenklang(p, 2.2f, f.Farbe * .8f, 6, 0);
        }
    }
}
