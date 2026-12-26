using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Kerben, Rufe und lange Kämpfe: was offen bleibt, was ein Schrei bewegt und was geschieht, wenn jemand einfach nicht aufhört.
    public partial class Spieler
    {
        int wutNr, rufWut; float rufWutT, sprungWeit, haltlosT, kampfT, eichT, lederT; bool rufFrei, kampfAn; static readonly Color Wundrot = new(.52f, .06f, .09f, 1), Schnee = new(.80f, .87f, .94f, .5f);
        /// Alles, was man schreit. Darauf hören die Gaben für Rufe.
        static bool IstRuf(Faehigkeit f) => f.art == "ruf" || f.form is "hierher" or "dorfruf" or "bergecho" or "lawine";

        // ------------------------------------------------------------ Kräfte
        float WinterBonus(Gegner g, Faehigkeit f, Mal m, bool diener)
        {
            if (diener) return 0; float b = 0; if (wutNr > 0) b += SegenRegel("kaltewut") * Mathf.Min(10, wutNr); if (rufWut > 0) b += R("m_nachtwaechter") * rufWut; if (f.art == "sprung") b += R("zweischritte") * Mathf.Clamp01(sprungWeit / 8);
            if (g.wankT > 0) { b += R("jahresring"); if (m != null && m.Blutet) b += R("m_spaltaxt"); } return b;
        }
        void WinterFolgen(Gegner g, Faehigkeit f, float ist, bool diener)
        {
            if (diener) return; float z; var p = g.transform.position; if (SegenRegel("kaltewut") > 0) wutNr++; if ((z = f.R("aufreissen")) > 0) Aufreissen(g, f, z); if ((z = f.R("wunde")) > 0) Reisse(g, f, z); if ((z = f.R("nachher")) > 0) Keilt(g, f, z);
            if (IstRuf(f)) Angerufen(g, f); if (f.element == "feuer" && g.brandT > 0 && (z = R("m_heisseklinge")) > 0 && male.Von(g) is { Blutet: true }) g.brandS = Mathf.Max(g.brandS, ist * .16f * (1 + z) * (1 + R("narbe"))); if (f.art != "sprung") return;
            if ((z = R("m_schneepflug")) > 0 && g.frostT > 0) { g.frostT = 0; for (int i = 0; i < 6; i++) Koerper.Wirf("kristall", g.Brust, Random.onUnitSphere * 5 + Vector3.up * 2, new Color(.62f, .84f, .96f), .4f, .7f); Sprenge(p, 2.6f, f, z / Mathf.Max(.25f, f.schaden)); }
            if ((z = R("m_trollfaeller")) > 0 && g.schwere >= 3 && !g.tot) { g.wankT = Mathf.Max(g.wankT, g is Endgegner ? z * .4f : z); Wirkung.Rauch(p + Vector3.up * .2f, new Color(.70f, .72f, .74f, .5f), 9, g.radius + .6f, 1.9f, 1.2f); Ton.Spiele("Einschlag_erde", p, .8f); }
        }
        /// Wer den Ruf hört
        void Angerufen(Gegner g, Faehigkeit f)
        {
            float z; if ((z = R("antwort")) > 0) kraft = Mathf.Min(maxKraft, kraft + z); if (R("m_nachtwaechter") > 0) { rufWut = Mathf.Min(6, rufWut + 1); rufWutT = 8; } if (g.tot) return; if ((z = R("m_holzfaeller")) > 0) g.wankT = Mathf.Max(g.wankT, z / Mathf.Max(1, Mathf.Sqrt(g.schwere))); if ((z = R("m_hetzruf")) > 0) Aufreissen(g, f, z);
        }
        void Gerufen(Faehigkeit f) { if (R("m_allemann") > 0) rufFrei = true; if (f.form != "dorfruf") return; var l = Hol(transform.position, 8 * (1 + R("lunge"))); foreach (var g in l) Angerufen(g, f); Gib(l); }
        public void Eile(float t) => eileT = Mathf.Max(eileT, t);

        // ------------------------------------------------------------ Wunden
        /// Eine Kerbe mehr. z: Schaden einer Kerbe über sechs Sekunden als Anteil des Grundschadens, höchstens fünf Kerben zugleich.
        void Reisse(Gegner g, Faehigkeit f, float z)
        {
            if (g.tot) return; var m = male.Fuer(g); m.f ??= f; m.kerben = Mathf.Min(5, m.wundeT > 0 ? m.kerben + 1 : 1); m.wunde = Mathf.Max(m.wundeT > 0 ? m.wunde : 0, z / 6 * (1 + .1f * Mathf.Max(0, f.rang - 1)) * (1 + R("wundtief"))); m.wundeT = 6 * (1 + R("schartig")); float e = R("m_roterschnee"); if (e > 0) g.frostT = Mathf.Max(g.frostT, e / Mathf.Max(1, Mathf.Sqrt(g.schwere)));
        }
        void WundeTakt(Mal m, float dt)
        {
            if ((m.wundeT -= dt) <= 0) { m.kerben = 0; m.wunde = 0; return; } if ((m.wundeTakt -= dt) > 0) return; m.wundeTakt = .5f; var g = m.g; float d = Grundschaden * (1 + S("schaden") + S("dunkel")) * m.wunde * m.kerben * .5f * (1 + (m.Verflucht ? m.mehr : 0)); var p = g.Brust; Pracht.Teile(5, p, Wundrot, 1 + m.kerben / 2, .22f, .12f, .6f, Vector3.up * .5f, 1); float ist = g.Treffe(new Schlag { schaden = d, von = this }); if (ist > 0 && Random.value < .5f) Spiel.I.ui.Zahl(p + Vector3.up * .3f, Mathf.Max(1, Mathf.RoundToInt(ist)).ToString(), new Color(.90f, .36f, .36f), false);
        }
        /// Reißt jede offene Kerbe noch einmal auf.
        void Aufreissen(Gegner g, Faehigkeit f, float z)
        {
            var m = male.Von(g); if (m == null || !m.Blutet || g.tot) return; int n = m.kerben; var p = g.Brust; Pracht.Teile(5, p, Wundrot, 5 + 2 * n, .25f, .17f, .7f, Vector3.up, 2.4f); for (int i = 0; i < n; i++) Wirkung.Band(p + new Vector3((i - (n - 1) / 2f) * .17f - .08f, .32f, 0), p + new Vector3((i - (n - 1) / 2f) * .17f + .08f, -.32f, 0), .05f, new Color(.86f, .24f, .26f), .45f); Triff(g, f.Neben, z * n / Mathf.Max(.25f, f.schaden), Vector3.zero, 0);
        }
        /// Der Keil steckt. Das Holz arbeitet allein weiter.
        void Keilt(Gegner g, Faehigkeit f, float z) { var p = g.transform.position; Spiel.I.Spaeter(1.1f, () => { if (!this || tot) return; if (g) p = g.transform.position; for (int i = 0; i < 6; i++) Koerper.Wirf("planke", p + Vector3.up * .7f, Random.onUnitSphere * 4 + Vector3.up * 3.5f, f.Farbe, Random.Range(.35f, .7f), .9f, 11); Sprenge(p, 2.5f, f, z / Mathf.Max(.25f, f.schaden), 1); }); }
        void WinterUhren(float dt)
        {
            bool ja = Spiel.I.ImKampf; if (ja) { if (!kampfAn) kampfT = 0; kampfT += dt; } kampfAn = ja; if (wutNr > 0 && SegenRegel("kaltewut") <= 0) wutNr = 0; if (rufWut > 0 && (rufWutT -= dt) <= 0) rufWut = 0; eichT -= dt; if (haltlosT > 0) { haltlosT -= dt; fesselT = frostT = langsamT = 0; } var p = transform.position; float z;
            if (ja && kampfT > 10 && eichT <= 0 && (z = R("m_wintereiche")) > 0) { eichT = 6; var k = held.Klasse.faehigkeiten[0].Neben.Kopie(); k.element = "erde"; k.form = "beben"; Pracht.Wucht(p, 4.6f, Pracht.Stoff.Erde, k.Farbe); for (int i = 0; i < 8; i++) Koerper.Wachse("dorn", p + Quaternion.Euler(0, i * 45 + 10, 0) * Vector3.forward * 3.4f, new Color(.46f, .36f, .26f), Random.Range(.8f, 1.4f), 1.1f, 40); Rundum(p, 4.6f, k, 1, z / Mathf.Max(.25f, k.schaden)); Ton.Spiele("Einschlag_erde", p); Spiel.I.Wackle(.25f); }
            if ((lederT -= dt) > 0) return; lederT = .5f; if ((z = R("altesleder")) <= 0 || leben >= maxLeben) return; for (int i = 0; i < male.Liste.Count; i++) { var m = male.Liste[i]; if (m.Blutet && m.g && !m.g.tot && Abst(m.g.transform.position, p) < 6) { Heile(maxLeben * z * .5f, true); break; } }
        }

        // ------------------------------------------------------------ Bilder
        void Axthieb(Vector3 r, float w, float t, float gross) { var a = Quaternion.Euler(0, -62, 0) * r; Koerper.Wirf("axt", Brust + a * w * .45f, (Quaternion.Euler(0, 62, 0) * r - a) * w * .5f / t, Color.white, gross, t, 0, 0); }
        /// Ein Ruf, den man sieht: Schnee, der vom Mund weg aufstiebt.
        void Rufwellen(Faehigkeit f, Vector3 p, float R) { for (int i = 0; i < 3; i++) { int k = i; Spiel.I.Spaeter(i * .13f, () => { Wirkung.Zeichne(Zeichen.Welle, p, R * (.5f + .25f * k), f.Farbe * (1.1f - .2f * k), .55f); for (int j = 0; j < 8; j++) { var d = Quaternion.Euler(0, j * 45 + k * 15, 0) * Vector3.forward; Pracht.Teile(3, p + d * R * (.25f + .22f * k) + Vector3.up * .2f, new Color(.80f, .87f, .94f, .32f), 1, .3f, 1.2f, .8f, d * 5, .4f); } }); } Ton.Spiele("Horn", p, .7f); }
        void Schneise(Faehigkeit f, Vector3 r, float dt)
        {
            var p = transform.position; var q = Vector3.Cross(Vector3.up, r); foreach (int k in new[] { -1, 1 }) if (Random.value < dt * 34) Pracht.Teile(3, p + q * k * .5f, Schnee, 2, .25f, 1.3f, .9f, q * k * 3.4f + Vector3.up * 1.5f, .6f); if (Random.value < dt * 40) Pracht.Teile(0, p + Vector3.up * .3f - r * .4f, f.Farbe, 1, .3f, .7f, .5f, -r * 1.5f + Vector3.up, .5f); if (Random.value < dt * 26) Wirkung.Funken(p + Vector3.up * .8f, new Color(1f, .62f, .26f), 2, 3);
        }
        /// Die Wand war da. Jetzt liegt sie vor ihm.
        void Einbruch(Faehigkeit f, Vector3 p, Vector3 r, float R)
        {
            Koerper.Wirf("tuer", p + r * .8f + Vector3.up * .8f, r * 7 + Vector3.up * 3, f.Farbe, 2.2f, 1.1f, 10, 260); for (int i = 0; i < 14; i++) Koerper.Wirf(i % 3 == 0 ? "stein" : "planke", p + r * .7f + Vector3.up * Random.Range(.3f, 1.8f), Quaternion.Euler(0, Random.Range(-60, 60), 0) * r * Random.Range(4f, 9f) + Vector3.up * Random.Range(1f, 4.5f), f.Farbe, Random.Range(.4f, 1), 1, 11, 380);
            Pracht.Teile(3, p + r + Vector3.up * .6f, new Color(.44f, .40f, .36f, .6f), 14, 1.2f, 2.1f, 1.4f, r * 2.5f + Vector3.up * .5f, 1.4f); Pracht.Teile(0, p + r * 1.2f + Vector3.up * .3f, f.Farbe, 10, R * .4f, 1.2f, .8f, r * 2 + Vector3.up * 1.6f, 1.4f); Spiel.I.Halt(.07f); Spiel.I.Wackle(.6f); Ton.Spiele("Einschlag_erde", p);
        }
        void Spaene(Vector3 p, float R) { for (int i = 0; i < 5; i++) { var d = Quaternion.Euler(0, Random.value * 360, 0) * Vector3.forward; Wirkung.Funken(p + d * R * .75f + Vector3.up * .7f, new Color(1f, .60f, .24f) * 1.3f, 5, 7, .08f, d); if (i < 2) Koerper.Wirf("planke", p + d * R * .7f + Vector3.up * .7f, d * 4 + Vector3.up * 3, Color.white, .22f, .7f, 11); } }
        /// Ein Baum kippt aus dem Stand in eine Richtung und bleibt eine Weile liegen.
        void Faellt(Vector3 p, Vector3 r, float lang, float spaeter, float bleibt)
        {
            Spiel.I.Spaeter(spaeter, () =>
            {
                if (!this || !Spiel.I.hallen) return; var t = Koerper.Stelle(Spiel.I.hallen.transform, "stamm", p, Quaternion.LookRotation(Vector3.up, -r), 1, Color.white); t.localScale = new Vector3(lang * .5f, lang * .5f, lang); float w = 0; var steht = t.localRotation; var liegt = Quaternion.LookRotation(r); const float d = .24f;
                Spiel.I.Jeden(d, dt => { if (!t) return; w = Mathf.Min(1, w + dt / d); t.localRotation = Quaternion.Slerp(steht, liegt, w * w); t.localPosition = p + Vector3.up * lang * .05f * w; }); Spiel.I.Spaeter(d + .02f, () => { if (!t) return; t.localRotation = liegt; for (int i = 1; i <= 3; i++) Pracht.Teile(3, p + r * lang * i / 3.4f + Vector3.up * .2f, new Color(.74f, .78f, .82f, .5f), 4, .5f, 1.7f, 1.2f, Vector3.up * .8f, 1.6f); });
                Spiel.I.Jeden(d + bleibt, dt => { if (!t) return; w += dt; float rest = d + bleibt - w; if (w > 1.3f && rest < .5f) t.localPosition += Vector3.down * dt * lang * .18f; }); Spiel.I.Spaeter(d + bleibt + .3f, () => { if (t) Destroy(t.gameObject); });
            });
        }
        void Baumfall(Faehigkeit f, Vector3 von, Vector3 r, float weit) { Faellt(von + r * .9f, r, weit * .95f, 0, 1.7f); Spiel.I.Wackle(.35f); }
        void Kahlschlag(Faehigkeit f, Vector3 p, float R) { for (int i = 0; i < 8; i++) { var d = Quaternion.Euler(0, i * 45 + Random.Range(-9, 9), 0) * Vector3.forward; Faellt(p + d * 1.1f, d, R * Random.Range(.75f, .95f), i * .035f, 2.2f); } Wirkung.Rauch(p + Vector3.up * .3f, new Color(.62f, .60f, .56f, .45f), 14, R * .5f, 2.4f, 1.6f); Spiel.I.Halt(.07f); Spiel.I.Wackle(.7f); }
        /// Erst der Ruf, dann antwortet der Berg: Schnee kommt von allen Seiten zurück.
        void Bergecho(Faehigkeit f, Vector3 p, float R) { Pracht.Wucht(p, R, Pracht.Von(f), f.Farbe, true); Rufwellen(f, p, R); int n = Mathf.RoundToInt(R * 2); for (int i = 0; i < n; i++) { var d = Quaternion.Euler(0, i * 360f / n, 0) * Vector3.forward; Pracht.Teile(3, p + d * R + Vector3.up * .5f, Schnee, 2, .5f, 1.9f, 1.2f, -d * 3.5f, .8f); if (i % 3 == 0) Koerper.Wachse("stein", p + d * R * .95f, f.Farbe, Random.Range(.7f, 1.3f), 1.2f, 24); } }
        void Schneebrett(Faehigkeit f, Vector3 p, float R)
        {
            Pracht.Teile(3, p + Vector3.up * .5f, new Color(.84f, .90f, .95f, .6f), 12, R * .5f, 2.2f, 1.3f, Vector3.up * .8f, 2.8f); Pracht.Teile(1, p + Vector3.up * .5f, new Color(.74f, .88f, .96f), 8, R * .4f, .20f, .8f, Vector3.up * 2, 3.4f); for (int i = 0; i < 3; i++) Koerper.Wirf("stein", p + Vector3.up * .4f, Random.onUnitSphere * 3 + Vector3.up * 3, f.Farbe, Random.Range(.25f, .5f), .8f, 11); Pracht.Rest(p, R, Pracht.Stoff.Eis, f.Farbe, 4.5f); Wirkung.Zeichne(Zeichen.Welle, p, R, f.Farbe * .9f, .4f); Rundum(p, R, f, 1.2f); Spiel.I.Wackle(.2f); Ton.Spiele("Einschlag_eis", p, .6f);
        }
        /// Ein Haus aus Eis, das nicht fällt: Balken ringsum, Schnee darauf, und einer steht darin.
        void Bisfruehjahr(Faehigkeit f, Vector3 p, float d)
        {
            var c = f.Farbe; for (int i = 0; i < 6; i++) { var q = p + Quaternion.Euler(0, i * 60 + 30, 0) * Vector3.forward * 1.9f; Koerper.Steige("holz", q, Quaternion.Euler(-90, i * 60, 0), Color.white, 1.9f, Mathf.Min(d, 2.4f)); Koerper.Wachse("eisspeer", q, c, Random.Range(.6f, .9f), Mathf.Min(d, 2.2f), 12); } for (int i = 0; i < 5; i++) Koerper.Kreise("kristall", transform, 1.2f, .5f + .35f * i, .5f, i * 1.2566f, c, .24f, d); float s = 0; Spiel.I.Jeden(d, dt => { s += dt; if (this && !tot && Random.value < dt * 14) Pracht.Teile(3, transform.position + new Vector3(Random.Range(-1.6f, 1.6f), 2.8f, Random.Range(-1.6f, 1.6f)), new Color(.88f, .93f, .97f, .5f), 1, .1f, .2f, 1.6f, new Vector3(.5f, -1.6f, .2f), .2f); }); Wirkung.Rauch(p + Vector3.up * .4f, Schnee, 10, 1.6f, 2, 1.6f); Spiel.I.Halt(.05f);
        }
    }
}
