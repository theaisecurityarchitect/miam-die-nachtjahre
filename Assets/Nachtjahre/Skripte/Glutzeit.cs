using System;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Die Kämpfer der Glutzeit: eine, die durch das Feuer geht, einer, der den Takt schlägt, und eine, die mitschreibt.
    public partial class Gegner
    {
        bool fort, taktet; float rinneT = 4, taktT = 2.5f, buchT = 4; public override bool Unverwundbar => fort; protected virtual void Fest(bool an) => fort = an;
        /// Bei diesem Anteil seines Lebens gibt er auf. 0 = nie.
        [NonSerialized] public float gibtNach; static Kaempe gemerkt; static float gemerktBis; static readonly Color Goldfaden = new(1f, .82f, .42f);
        static Kaempe Ziel(Vector3 p) => gemerkt && !gemerkt.tot && Time.time < gemerktBis && (gemerkt.transform.position - p).sqrMagnitude < 200 ? gemerkt : Kaempe.Naechster(p);

        // ------------------------------------------------------------ Durch das Feuer
        /// Hinein in eine glühende Rinne und aus einer anderen heraus. Ist alles kalt, bleibt ihr nur der Sprung.
        bool Rinnentanz(float dt, float ab, bool sicht)
        {
            rinneT -= dt; if (rinneT > 0 || !sicht || ab < 3) return false; var w = Spiel.I.hallen.werk; if (!w || !w.Rinnenpaar(transform.position, Sp.transform.position, out var ein, out var aus)) { rinneT = 1; return false; }
            const float Lauf = .4f, Vor = .8f; rinneT = Random.Range(7f, 9f); pause = 1; tatT = Lauf + Vor + 1.6f; fort = true; brandT = 0; var von = transform.position; Umsehen(ein - von); if (figur) figur.Lauf("Rennen", 1.4f); float s = 0; Spiel.I.Jeden(Lauf, d => { if (!Handelt || !fort) return; s = Mathf.Min(1, s + d / Lauf); transform.position = Vector3.Lerp(von, ein, s); });
            Spiel.I.Spaeter(Lauf, () => { if (!Handelt) { Auftauchen(); return; } Ton.Spiele("Rinnensprung", ein, .8f); Flammensaeule(ein); Zeige(false); transform.position = aus; Wirkung.Zeichne(Zeichen.Warnkreis, aus, 1.8f, new Color(1f, .30f, .10f), Vor); });
            Spiel.I.Spaeter(Lauf + Vor, () => { if (!this) return; Auftauchen(); if (!Handelt) return; Umsehen(Sp.transform.position - aus); transform.rotation = Quaternion.LookRotation(blick); Flammensaeule(aus); if (figur) figur.Tat("Schnitt3", .5f); offenT = 1.6f; Jeder(() => { var z = Sp.transform.position - aus; z.y = 0; if (z.magnitude < 2 && !Sp.Unverwundbar) Verletze(1.35f, z.normalized * 5); }); }); return true;
        }
        void Auftauchen() { fort = false; if (this) Zeige(true); }
        static void Flammensaeule(Vector3 p) { for (int i = 0; i < 5; i++) Wirkung.Glut(p + Vector3.up * (.3f + i * .5f), new Color(1f, .5f, .15f), 4, .4f, 1.5f, .6f, 3); Wirkung.Licht(p + Vector3.up, new Color(1f, .55f, .22f), 50, 9, .5f); Ton.Spiele("Zauber_feuer", p, .5f); }

        // ------------------------------------------------------------ Der Takt
        /// Er steht hinter der Kette und schlägt den Takt. Drei ungestörte Schläge, und die Reihe wird weggebracht.
        bool Treibt(float dt, Vector3 r, float ab, out Vector3 v)
        {
            v = Vector3.zero; var w = Spiel.I.hallen.werk; int i = w && raum != null ? w.Reihe_in(raum) : -1; if (i < 0 || ab <= d.reichweite + Sp.radius) return false; var z = w.Zeile(i); var p = transform.position; var quer = Vector3.Cross(Vector3.up, z.r); float s = Vector3.Dot(Sp.transform.position - z.m, quer) >= 0 ? -1 : 1; var ziel = z.m + quer * s * 4; if (!G.Frei(ziel)) ziel = z.m + quer * s * 2.4f; if (!G.Frei(ziel)) ziel = p; var hin = ziel - p; hin.y = 0;
            taktT -= dt; if (taktT <= 0 && (p - z.m).sqrMagnitude < 90)
            {
                const float Pose = .9f; taktT = Kaempe.Alle.Count > 1 ? 4 : 5; tatT = Pose + .15f; taktet = true; Umsehen(z.m - p); figur.Tat("Schnitt3", Pose + .1f); Wirkung.Zeichne(Zeichen.Siegel, p, 1.6f, new Color(1f, .62f, .30f) * 1.4f, Pose);
                Spiel.I.Spaeter(Pose, () =>
                {
                    if (!Kann || !taktet) return; taktet = false; if (w.Reihe_in(raum) != i) return; Ton.Spiele("Taktschlag", p); Spiel.I.Wackle(.25f); Wirkung.Zeichne(Zeichen.Welle, p, 3, new Color(1f, .7f, .4f), .4f); if (!w.Takt(i, 1)) return;
                    for (int k = 0; k < 2; k++) { var q = Random.insideUnitCircle * (k == 0 ? .4f : 3); var o = Sp.transform.position + new Vector3(q.x, 0, q.y); if (G.Frei(o)) Beschuss.Wurf(o, 1.9f, 1.1f, schaden, this, false); }
                }); return true;
            }
            blick = r; if (hin.magnitude > .8f) v = G.Bahn(p, ziel, .4f) ? hin.normalized : G.Bahn(p, z.m, .4f) ? (z.m - p).normalized : Vector3.zero; return true;
        }
        /// Wer ihn beim Ausholen richtig trifft, nimmt der Reihe eine Marke ab.
        void AusDemTakt(float s) { if (!taktet || s < maxLeben * .05f && wankT <= 0 && fesselT <= 0) return; taktet = false; var w = Spiel.I.hallen.werk; int i = w && raum != null ? w.Reihe_in(raum) : -1; if (i >= 0) w.Takt(i, -1); if (figur) figur.Tat("Getroffen", .4f); tatT = .6f; taktT = 4; Spiel.I.ui.Zahl(Brust + Vector3.up * .8f, "aus dem Takt", Offenfarbe, true); }

        // ------------------------------------------------------------ Das Buch
        /// Ein Faden läuft zu dem, den sie ansieht. Bleibt die Sicht zwei Sekunden bestehen, steht er im Buch, und alle gehen auf ihn los.
        bool TraegtEin(float dt, float ab, bool sicht)
        {
            buchT -= dt; if (buchT > 0 || !sicht || ab > 12) return false; buchT = 9; pause = .8f; tatT = 2.1f; var wen = Sp; figur.Tat("Rufen", 1); Ton.Spiele("Federkratzen", transform.position); const float Lang = 2, Rot = 1.4f; float t = 0, breit = .05f; bool aus = false; object faden = Wirkung.Band(Brust, wen.Brust, breit, Goldfaden, Lang + .2f, true);
            void Reisst(string wort) { aus = true; Wirkung.Ende(faden); faden = null; if (this && Handelt) { tatT = Mathf.Min(tatT, .3f); if (wen) Spiel.I.ui.Zahl(wen.Brust + Vector3.up * .8f, wort, new Color(1f, .9f, .7f), false); } }
            Spiel.I.Jeden(Lang + .3f, d =>
            {
                if (aus) return; if (!Kann || !wen || wen.tot) { Reisst("abgesetzt"); return; } float vor = t; t += d; if (vor < Rot && t >= Rot) { Wirkung.Ende(faden); breit = .11f; faden = Wirkung.Band(Brust, wen.Brust, breit, new Color(1f, .22f, .16f) * 1.6f, 1, true); }
                if (!G.Sicht(transform.position, wen.transform.position) || t > Rot && wen.Unverwundbar) { Reisst("nicht erfasst"); return; } Umsehen(wen.transform.position - transform.position); Wirkung.Fuehre(faden, Brust, wen.Brust, breit); if (t < Lang) return;
                aus = true; Wirkung.Ende(faden); Ton.Spiele("Stempel", wen.transform.position, .8f); gemerkt = wen; gemerktBis = Time.time + 6; Fuer(wen, () => Sp.Treffe(new Schlag { schaden = schaden * .3f, element = "dunkel", zustand = 4, von = this })); Wirkung.Zeichne(Zeichen.Siegel, wen.transform.position, 1.3f, new Color(.75f, .5f, 1f), 6, 0, 0, 0, wen.transform); Spiel.I.ui.Zahl(wen.Brust + Vector3.up, "eingetragen", new Color(.85f, .65f, 1f), true);
            }); return true;
        }
        /// Fällt die, die geschrieben hat, gilt kein Eintrag mehr.
        void Austragen() { if (d.verhalten != "zaehl" || fern) return; gemerkt = null; gemerktBis = 0; if (Spiel.I.hallen.werk) Spiel.I.hallen.werk.Sage(Was.Austrag); }
    }
}
