using System.Collections.Generic;
using UnityEngine;

namespace Nachtjahre
{
    /// Bewährungen: beobachtet den Kampf und zählt, was der Held vollbringt. Welche Tat eine Fähigkeit verlangt, steht in den Daten.
    public partial class Spieler
    {
        const float NahBis = 3.4f, FernAb = 7; float tatHeil, tatWund, tatRolle = 9; int ohneTreffer, siegNr, kampfErst, eRuecken, eWunden; bool angeschlagen, eTief, kampfStand; int eWeich; readonly float[] siege = new float[24];
        readonly List<Gegner>[] getroffen = { new(), new(), new(), new(), new() }; readonly bool[] geuebt = new bool[Held.Plaetze];
        // Was in diesem Kampf, an diesem Endgegner und bei dieser Rolle schon war
        bool imKampf, imLicht, warNot, rolleZaehlt, eGekippt, eTrank, eLicht, eStand; int kampfTote, kampfUm, trocken, eSchatten, eHiebe, eFrost, flammen = -1, seite; float pruefT, warMitte, notT; Gegner eGegner;

        /// Eine Fähigkeit wird gewirkt. Segen, Wände und Rufe üben schon durch den Einsatz im Kampf, alles andere erst durch einen Treffer.
        void TatEinsatz(Faehigkeit f) { int p = Platz(f); getroffen[p].Clear(); geuebt[p] = false; if (Spiel.I.ImKampf && f.art is "segen" or "unsichtbar" or "wand" or "trugbild" or "gestalt") { geuebt[p] = true; Uebe(f.id); } }
        void Uebe(string id) { int vor = held.Uebung(id); held.Uebe(id); for (int nr = 1; nr <= 3; nr++) if (held.UebungZiel(id, nr) == vor + 1 && !held.Zuhoerer) { var f = held.Klasse.Koennen(id); Spiel.I.ui.Hinweis($"{f.name}: Prägung „{f.praegungen[nr - 1].name}“ ist frei"); } }
        void Zaehle(Faehigkeit f, int n, bool best = false, bool dazu = false) { bool still = held.Zuhoerer; held.TatZaehle(f, n, best, dazu); if (!still && held.TatVollbracht(f.id)) { Spiel.I.ui.Hinweis($"Bewährt: {f.name}. Du kannst es jetzt lernen."); Ton.Spiele("Segen", transform.position, .6f); } }
        /// Zählt alle offenen Taten einer Art weiter. was leer: jede.
        void Tut(string art, string was = null, int n = 1, bool best = false) { var b = held.Bewaehrungen; for (int i = 0; i < b.Count; i++) { var t = b[i].tat; if (t.art == art && (was == null || t.was == was) && held.TatOffen(b[i].id)) Zaehle(b[i], n, best); } }

        void TatTreffer(Gegner g, Faehigkeit f, bool voll)
        {
            if (kampfErst == 0) kampfErst = 1; if (g is Endgegner && !f.nebenbei && f.art != "diener" && ImRuecken(g)) eRuecken++;
            if (g is Endgegner && !f.nebenbei) { if (eGegner != g) NeuerEndgegner(g); if (f.element == "dunkel") eSchatten++; if (f.element == "licht") eLicht = true; if (f.art == "hieb") eHiebe++; if (f.element == "eis") eFrost++; }
            int p = f.platz; if (p >= 0 && p < getroffen.Length && !getroffen[p].Contains(g))
            {
                var l = getroffen[p]; l.Add(g); if (!geuebt[p]) { geuebt[p] = true; Uebe(f.id); } if (l.Count > 1) { var o = held.Bewaehrungen; for (int i = 0; i < o.Count; i++) { var t = o[i].tat; if (t.art != "zugleich" || !held.TatOffen(o[i].id)) continue; if (t.mass <= 0) Zaehle(o[i], l.Count, true); else if (l.Count == Mathf.RoundToInt(t.mass)) Zaehle(o[i], 1); } }
            }
            if (voll) Tut("voll");
        }
        void NeuerEndgegner(Gegner g) { eGegner = g; eSchatten = eHiebe = eFrost = eRuecken = eWunden = eWeich = 0; eGekippt = eTrank = eLicht = eStand = eTief = false; }
        void TatWunde(float d) { ohneTreffer = 0; tatWundeSeit = 0; eWunden++; if (kampfErst == 0) kampfErst = 2; if (Spiel.I.ImKampf) tatWund += d / maxLeben * 100; if (d > maxLeben * .12f) Tut("schwer"); if (leben < maxLeben * .25f) { notT = 20; eTief = true; } }
        /// Ein Schlag ging während der Rolle ins Leere. Zählt je Rolle einmal.
        void TatEntgangen(Wesen von) { if (rolleT <= 0 || !rolleZaehlt || von is not Gegner) return; rolleZaehlt = false; eWeich++; Tut("weiche", ""); if (ohneTreffer >= 0 && tatWundeSeit > 6) Tut("weiche", "ohne"); }
        void TatTrank() { trocken = 0; eTrank = true; }
        void TatRast() { trocken = 0; int f = Spiel.I.Flammen; if (flammen >= 0 && f > flammen) Tut("licht"); flammen = f; }
        void TatWaage(bool hell) { if (!hell) eGekippt = true; }

        void TatTakt(float dt)
        {
            if (tatRolle == 0) rolleZaehlt = true; tatRolle += dt; notT -= dt; int h = (int)tatHeil, w = (int)tatWund; if (h > 0) { tatHeil -= h; Tut("heile", null, h); } if (w > 0) { tatWund -= w; Tut("einsteck", null, w); } if (notT > 0 && leben > maxLeben * .5f) { notT = 0; Tut("zurueck"); }
            bool ange = brandT > 0 || frostT > 0 || fesselT > 0 || schockT > 0 || blendT > 0 || langsamT > 0; if (angeschlagen && !ange) Tut("ueberstehen"); angeschlagen = ange;
            // Waage: aus der Tiefe zurück in die Mitte, oder ganz auf die andere Seite
            if (Mathf.Abs(waage) > 32) warMitte = Mathf.Sign(waage); else if (warMitte != 0 && Mathf.Abs(waage) < 12) { Tut("mitte", warMitte > 0 ? "licht" : "dunkel"); warMitte = 0; } if (Mathf.Abs(waage) > 14) { int s = waage > 0 ? 1 : -1; if (seite != 0 && s != seite) Tut("wechsel"); seite = s; }
            if ((pruefT -= dt) > 0) return; pruefT = .25f; int fl = Spiel.I.Flammen; if (flammen < 0 || fl < flammen) flammen = fl; bool jetzt = Spiel.I.ImKampf; if (jetzt && !imKampf) { imKampf = true; imLicht = warNot = kampfStand = false; kampfTote = kampfUm = 0; }
            if (jetzt) { if (Spiel.I.ImSchreinlicht(transform.position)) imLicht = true; if (leben < maxLeben * .33f) warNot = true; if (stehT > 1.2f) { kampfStand = true; if (eGegner) eStand = true; } var l = Hol(transform.position, 7); kampfUm = Mathf.Max(kampfUm, l.Count); Gib(l); } else if (imKampf) { imKampf = false; if (kampfTote >= 3) KampfGewonnen(); kampfErst = 0; } else kampfErst = 0;
        }
        void KampfGewonnen() { trocken++; var b = held.Bewaehrungen; for (int i = 0; i < b.Count; i++) { var t = b[i].tat; if (t.art != "kampf" || !held.TatOffen(b[i].id)) continue; if (t.was == "trocken") Zaehle(b[i], trocken, true); else if (t.was switch { "dunkel" => !imLicht, "not" => warNot, "zuerst" => kampfErst == 1, "lang" => kampfT >= t.mass, "bewegt" => !kampfStand, "umringt" => kampfUm >= t.mass, _ => true }) Zaehle(b[i], 1); } }
        /// Wie lange ein Feind mit einem Zustand in der Nähe ist
        void Halte(Mal m, float dt) { if (m.gehalten || !m.g || Abst(m.g.transform.position, transform.position) > 9 || !Traegt(m.g)) return; m.haltT += dt; if (m.haltT < 5) return; m.gehalten = true; Tut("halten"); }
        bool Hat(Gegner g, Mal m, string was) => was switch { "feuer" => g.brandT > 0, "eis" => g.frostT > 0, "sturm" or "dunkel" => g.schockT > 0, "licht" => g.blendT > 0, "gewebe" => g.fesselT > 0, "erde" => g.wankT > 0, "gift" => m != null && m.Vergiftet, "fluch" => m != null && m.Verflucht, "wunde" => m != null && m.Blutet, _ => false };

        /// Ein Feind fällt oder gibt auf. Seine Zustände gelten noch.
        void TatSieg(Gegner g)
        {
            ohneTreffer++; kampfTote++; float vor = siegNr > 0 ? siege[(siegNr - 1) % siege.Length] : -99; siege[siegNr++ % siege.Length] = Time.time; var b = held.Bewaehrungen; if (b.Count == 0) return; float ab = Abst(g.transform.position, transform.position) - g.radius; int um = 1; var l = Hol(transform.position, 6); foreach (var x in l) if (x != g) um++; Gib(l); var m = male.Von(g); bool end = g is Endgegner; if (end && eGegner != g) NeuerEndgegner(g); string wie = g.d?.verhalten ?? "";
            for (int i = 0; i < b.Count; i++)
            {
                var f = b[i]; var t = f.tat; if (end && t.dazu == "endgegner") Zaehle(f, 1, false, true); if (t.art == "endgegner") { if (end) Zaehle(f, string.IsNullOrEmpty(t.was) || Bedingung(g, m, t) ? Mathf.Max(1, string.IsNullOrEmpty(t.was) ? 1 : 2) : 1); continue; } if (!held.TatOffen(f.id)) continue;
                switch (t.art)
                {
                    case "besiege": Zaehle(f, 1); break; case "nah": if (ab < NahBis) Zaehle(f, 1); break; case "fern": if (ab > FernAb) Zaehle(f, 1); break; case "wenig": if (leben < maxLeben * .5f) Zaehle(f, 1); break; case "umringt": if (um >= t.mass) Zaehle(f, 1); break; case "rolle": if (tatRolle < 2) Zaehle(f, 1); break; case "anfuehrer": if (g.anfuehrer || end) Zaehle(f, 1); break;
                    case "unberuehrt": Zaehle(f, ohneTreffer, true); break; case "waage": if (t.was == "licht" ? waage > 5 : waage < -5) Zaehle(f, 1); break; case "schar": { int n = 0; for (int k = 0; k < siege.Length && k < siegNr; k++) if (Time.time - siege[k] <= t.mass) n++; Zaehle(f, n, true); break; }
                    case "zustand": if (Hat(g, m, t.was)) Zaehle(f, 1); break; case "folge": if (Time.time - vor <= t.mass) Zaehle(f, 1); break; case "schleichend": if (schlaege == 0 && (g.brandT > 0 || m != null && m.Vergiftet)) Zaehle(f, 1); break;
                    case "geduld": if ((g.anfuehrer || end) && (m == null || Time.time - m.treffT > t.mass)) Zaehle(f, 1); break; case "herrin": if (g.d != null && g.d.schirm) Zaehle(f, 1); break; case "schuetze": if (wie is "fern" or "zauber" or "weberin" or "gift" or "dach") Zaehle(f, 1); break; case "springer": if (wie is "sprung" or "schatten") Zaehle(f, 1); break;
                    case "ruecken": if (Vector3.Angle(g.transform.forward, transform.position - g.transform.position) > 105) Zaehle(f, 1); break; case "verschont": if (g.Elb || g.friedlich) Zaehle(f, 1); break; case "konter": if (tatWundeSeit < 2) Zaehle(f, 1); break;
                }
            }
        }
        /// Womit ein Sieg über einen Endgegner doppelt zählt
        bool Bedingung(Gegner g, Mal m, Tat t) => t.was switch { "gekippt" => eGekippt, "schatten" => eSchatten >= t.mass, "hiebe" => eHiebe >= t.mass, "frost" => eFrost >= t.mass, "ruecken" => eRuecken >= t.mass, "tief" => eTief, "weiche" => eWeich >= t.mass, "heil" => eWunden <= t.mass, "brennt" => g.brandT > 0, "trocken" => !eTrank, "bewegt" => !eStand, "licht" => eLicht, "mitte" => ImGleichgewicht, "helfer" => Diener.Nahe(this, 30) >= Mathf.Max(1, t.mass), "gestalt" => InGestalt, "unberuehrt" => tatWundeSeit > t.mass, _ => false };
    }
}
