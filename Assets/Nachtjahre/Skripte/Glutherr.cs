using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Die beiden am Ende von Akt VII. Der Erste Glutwahrer hütet eine Flamme, die nur brennt, weil unten jemand schaufelt: Sein Hof wird mit jedem Abschnitt dunkler und kühler, nur er wird schlimmer.
    /// Der Zählmeister hat nie jemanden geschlagen. Er schreibt auf, und was er aufschreibt, kommt mit Zinsen zurück. Keiner der beiden stirbt.
    public class Glutherr : Klingenherr
    {
        bool tempel, erklaertSchatten, erklaertMal, hauptmann, arme; float schattenT; int reihum; Glutwerk Werk => Spiel.I.hallen.werk; Vector3 Seite => Spiel.I.hallen.ringSeite; Vector3 Quer => Vector3.Cross(Vector3.up, Seite); Vector3 Beuteort => heim - Seite * 4.8f;
        readonly List<(Vector3 p, object bild)> male = new(); GameObject quader; object kette;
        static readonly Color Gold = new(1f, .66f, .24f), Tinte = new(.62f, .50f, .95f), Mal = new(.80f, .66f, .34f), Hell = new(1f, .52f, .20f);
        protected override string El5 => tempel ? "feuer" : "dunkel"; protected override string Wellenart => tempel ? "feuer" : "erde"; protected override bool Schwoert => false;

        public static new Glutherr Stelle(Raum r)
        {
            bool m = Spiel.I.Ge.id == "tempel"; var d = m ? new GegnerD { name = "Der Erste Glutwahrer", figur = "ErsterGlutwahrer", leben = 9400, schaden = 56, tempo = 3.4f, takt = 1.15f, ep = 540, groesse = 1.26f, element = "feuer", farbe = "#FFB040" } : new GegnerD { name = "Der Zählmeister", figur = "Zaehlmeister", leben = 9200, schaden = 44, tempo = 3.6f, takt = 1.1f, ep = 580, groesse = 1.24f, element = "dunkel", farbe = "#C8B890" };
            d.id = "end"; d.verhalten = "end"; d.reichweite = 3; d.laut = "Hieb"; d.tod = "ElbAufgabe"; d.schuss = ""; d.ruhe = "Bereit"; d.gang = "Gehen"; d.gangTempo = 1.9f; var h = Spiel.I.hallen;
            var o = new GameObject(d.name); o.transform.SetParent(h.transform, false); o.transform.position = r.Mitte + h.ringSeite * 5.5f; var w = o.AddComponent<Glutherr>(); w.tempel = m; w.Richte(d, null, null); w.anfuehrer = true; w.radius = .75f; w.schwere = 40; w.heim = r.Mitte; w.pause = 2; w.eigenname = d.name; w.titel = m ? "Was man anbetet, kommt nicht zurück" : "Er schreibt nur auf"; w.zauber = m ? Hell : Tinte; w.geschoss = w.zauber; w.ruf = m ? "Elbenruf" : "Federkratzen"; w.blick = -h.ringSeite; o.transform.rotation = Quaternion.LookRotation(w.blick); o.transform.localScale = Vector3.one * d.groesse;
            var l = new GameObject("Schein").AddComponent<Light>(); l.transform.SetParent(o.transform, false); l.transform.localPosition = new Vector3(0, 3.2f, 1.8f); l.type = LightType.Point; l.color = m ? new Color(1f, .74f, .46f) : new Color(.92f, .90f, 1f); l.intensity = 16; l.range = 8; if (Netz.Gast) return w;
            if (m) h.werk.Sage(Was.Flamme, 0); else Spiel.I.Verbuendete(r); Spiel.I.Spaeter(3.2f, () => { if (w && w.Geht) Spiel.I.ui.Hinweis(m ? "„Leise. Es schläft nur, solange wir singen.“" : "„Einen Augenblick. Ich bin gleich bei dir.“"); }); return w;
        }
        /// Reihum, damit sich niemand hinter den anderen ausruht.
        Kaempe Reihum() { var l = Kaempe.Alle; for (int i = 0; i < l.Count; i++) { var k = l[reihum++ % l.Count]; if (!k.tot) return k; } return Sp; }

        // ------------------------------------------------------------ Ende
        protected override bool Rettung()
        {
            leben = 1; if (aus) return true; aus = true; friedlich = true; brandT = 0; tatT = 99; weg = 0; schattenT = 0; figur.gameObject.SetActive(true); Wirkung.Ende(kette); kette = null; if (quader) Destroy(quader); foreach (var (_, b) in male) Wirkung.Ende(b); male.Clear(); foreach (var z in FindObjectsByType<Zone>()) if (z.Feindlich) Destroy(z.gameObject); foreach (var z in FindObjectsByType<Brandstreifen>()) Destroy(z.gameObject);
            foreach (var g in Alle.ToArray()) if (g != this && !g.tot && g.wach) { if (g.Elb) g.LassLos(); else g.Treffe(new Schlag { schaden = 99999, von = Sp }); }
            figur.Arme(true); figur.Tat("Getroffen", .5f); Ton.Spiele("ElbAufgabe", transform.position); Spiel.I.Halt(.3f); Spiel.I.Wackle(.6f); Spiel.I.Besiegt(this); if (figur.waffe) figur.waffe.SetActive(false); if (tempel) Erlischt(); else Legt_hin(); return true;
        }
        /// Die Flamme geht aus, weil niemand mehr schaufelt. Er sieht nach oben, wie einer, der etwas erwartet.
        void Erlischt()
        {
            Spiel.I.Spaeter(.45f, () => { if (this) figur.Lauf("Lauern", .5f, .5f); }); Spiel.I.Schau(heim, 4.5f); Spiel.I.Spaeter(1.3f, () => { if (this) Werk.Sage(Was.Flamme, 3); }); Spiel.I.Spaeter(3.6f, () => { if (this) Spiel.I.ui.Hinweis("„Jetzt kommen sie wieder.“"); });
            Spiel.I.Spaeter(6.2f, () =>
            {
                if (!this || Sp.tot) return; Spiel.I.ui.Frage("Der Erste Glutwahrer", "Es ist dunkel im Hof, und nichts geschieht. Er wartet. Nach einer Weile sieht er dich an. „Zweitausendfünfhundert Jahre“, sagt er. „Und wenn sie kommen, weil es aus ist?“ Neben der Luke liegt noch eine Schaufel Glut.", new[] { "Ein kleines Feuer machen", "Es heute Nacht dunkel lassen" }, n =>
                {
                    if (!this) return; Spiel.I.held.Merke(n == 0 ? "flamme_klein" : "flamme_aus"); string ton = n == 0 ? "Stimme Flamme1" : "Stimme Flamme2", text = n == 0 ? "Du legst die Glut in die Schale am Tor. Sie reicht für zwei Hände. Er hält seine darüber, und eine Schürerin ihre daneben. Am Morgen legt jeder ein Scheit nach, der vorbeikommt." : "Ihr sitzt im Dunkeln, bis es hell wird. Kein Drache kommt. Gegen Morgen schläft er ein, zum ersten Mal ohne Wache. Am nächsten Abend zünden sie die Flamme wieder an. Sie ist kleiner.";
                    Spiel.I.ui.Lies(ton, text); if (n == 0) Werk.Sage(Was.Schalen); Spiel.I.Spaeter(Oberflaeche.Lesezeit(ton, text) + .4f, () => { if (this) Spiel.I.MutterBesiegt(Beuteort); });
                });
            });
        }
        /// Er legt den Stempel ab und dreht das Buch. Frei werden alle, gleich was der Held mit der Seite tut.
        void Legt_hin()
        {
            Spiel.I.Spaeter(.6f, () => { if (this) figur.Lauf("Stehen", 1, .5f); }); Spiel.I.Spaeter(1, () => { if (this) Werk.AlleFrei(); });
            Spiel.I.Spaeter(3, () =>
            {
                if (!this || Sp.tot) return; Spiel.I.SeiteFertig = lang => { using var _ = Funk.In(Funk.Kreis.Welt); Spiel.I.Spaeter(lang + .4f, () => { if (!this) return; Ton.Spiele("BuchZu", transform.position); Spiel.I.Spaeter(1.1f, () => Ton.Spiele("Fadenton", heim + Seite * 10)); Spiel.I.Spaeter(2.6f, () => { if (this) Spiel.I.ui.Hinweis("„Das steht nicht in den Unterlagen“, sagt er"); }); Spiel.I.Spaeter(5, () => { if (this) Spiel.I.MutterBesiegt(Beuteort); }); }); }; Werk.Sage(Was.Seite);
            });
        }

        // ------------------------------------------------------------ Kampf
        protected override string Wechsel(int t) => tempel ? t == 2 ? "Unter dem Boden hört das Schaufeln auf" : "Er wirft hinein, was er hat" : t == 2 ? "Er schlägt eine neue Seite auf" : "Er schlägt die Seite deines Hauses auf";
        protected override void Eigen(float dt, int t)
        {
            schattenT -= dt; if (arme != tatT > .15f) figur.Arme(arme = !arme); if (tempel) { if (Werk.Flammenstand < t - 1) Werk.Sage(Was.Flamme, t - 1); return; }
            if (t == 3 && !hauptmann) { hauptmann = true; Spiel.I.Spaeter(1.2f, Eigene); }
        }
        protected override void Waehle(Vector3 r, float ab, int t)
        {
            int n; do n = Random.Range(0, 7); while (n == vorher || (tempel ? n == 5 && t == 1 || n == 6 && t < 2 || n == 5 && t == 2 && Random.value < .4f : n is 3 or 4 && t == 1 || n == 3 && Schwuenge(t) == 0 || n >= 5 && t < 3 || n == 5 && male.Count < 3)); vorher = tempel && n == 6 ? 4 : n; pause = d.takt; Nachsetzen();
            if (tempel) switch (n) { case 0: Halbmond(t); break; case 1: Rinnen(t); break; case 2: Kohlenregen(t); break; case 3: Litanei(t); break; case 4: case 6: Aufflammen(); break; default: if (t == 3) EigenesHolz(); else { Hole(3); Halbmond(1); } break; }
            else switch (n) { case 0: Stempel(t); break; case 1: Kettenarm(t); break; case 2: Eintrag(t); break; case 3: Pendel(t); break; case 4: Haeuserruf(t); break; case 5: Zinsen(); break; default: Stempel(2); break; }
            pause = tatT * Spiel.I.N.takt * (t == 3 ? 1.5f : t == 2 ? 1.2f : 1) + (ab > 4.5f ? .9f : .15f); // sonst liefe die Pause schon während der Tat ab, und er käme nie vom Fleck
        }
        protected override void Hole(int n)
        {
            if (!tempel) return; int da = 0; foreach (var g in Alle) if (g != this && !g.tot && !g.friedlich && g.wach) da++; bool rede = Spiel.I.held.Tat("rat_rede"); n = Mathf.Min(rede ? 2 : 3, 5 - da); for (int i = 0; i < n; i++)
            {
                string id = i == 2 ? "kohlenschwenker" : "rauchkobold"; float w = Random.value * 6.28f; var p = heim + new Vector3(Mathf.Cos(w), 0, Mathf.Sin(w)) * Random.Range(7f, 10f); if (!G.Frei(p)) continue; Wirkung.Rauch(p + Vector3.up * .6f, new Color(.10f, .08f, .07f, .8f), 7); Spiel.I.Spaeter(.35f + i * .1f, () => { if (!Geht) return; var g = Setze(Daten.I.Gegner(id), p, null); g.Wecke(); });
            }
        }
        void Offen(float dauer) { schockT = Mathf.Max(schockT, dauer); tatT = Mathf.Max(tatT, dauer); figur.Lauf("Lauern"); Spiel.I.ui.Zahl(Brust + Vector3.up, "offen", new Color(1, .85f, .5f), true); }

        // ------------------------------------------------------------ Der Erste Glutwahrer
        /// Vier der acht Strahlen glimmen auf. Wer vorher Kammern geöffnet hat, sieht weniger davon.
        void Rinnen(int t)
        {
            const float Vor = 1.3f; tatT = Vor + .7f; figur.Tat("Rufen", 1.2f); var alle = Spiel.I.hallen.rinnen.Where(q => q.raum.art == Raumart.Mutter).OrderBy(_ => Random.value).ToList(); var p = Sp.transform.position; var nah = alle.OrderBy(q => (q.Nah(p) - p).sqrMagnitude).First(); alle.Remove(nah); alle.Insert(0, nah); int k = Mathf.Max(1, (t == 3 ? 2 : 4) - Werk.Offen);
            foreach (var q in alle.Take(k)) Werk.Feuer(q, Vor, 2.5f, schaden * 1.25f, wer => { if (Geht) Fuer(wer, () => Verletze(1.2f, Vector3.zero)); });
        }
        /// Jede Kohle fällt dorthin, wo der Held gerade steht. Wer in einer Linie weiterläuft, ist nie dort.
        void Kohlenregen(int t)
        {
            int k = 3 + 2 * t; tatT = .5f + k * .4f; figur.Tat("Rufen", 1); for (int i = 0; i < k; i++) Spiel.I.Spaeter(.2f + i * .4f, () => { if (!Geht) return; var p = Reihum().transform.position; if (!G.Frei(p)) return; Kreis(p, 1.9f, .95f, .9f, false); float s = 0; Spiel.I.Spaeter(.45f, () => Spiel.I.Jeden(.5f, dt => { s = Mathf.Min(1, s + dt / .5f); Wirkung.Glut(p + Vector3.up * (9 * (1 - s)), Hell, 2, .15f, .8f, .4f, .2f); })); });
        }
        static readonly (float a, float b)[] Zonen = { (2.2f, 5.2f), (5.2f, 8.6f), (8.6f, 13f) };
        /// Drei Ringe um die Flamme, einer nach dem anderen und wieder zurück. Sicher ist, was eben gebrannt hat.
        void Litanei(int t)
        {
            const float Vor = .9f; int[] folge = t >= 2 ? new[] { 0, 1, 2, 1 } : new[] { 0, 1, 2 }; if (Random.value < .5f) for (int i = 0; i < folge.Length; i++) folge[i] = 2 - folge[i]; tatT = folge.Length * Vor + .4f; figur.Tat("Rufen", 1.3f); Ton.Spiele("Vorgesang", transform.position);
            for (int i = 0; i < folge.Length; i++) { var (a, b) = Zonen[folge[i]]; bool innen = folge[i] == 0; Spiel.I.Spaeter(i * Vor + .1f, () => { if (!Geht) return; Zeichne_(a, b, innen, Vor); Spiel.I.Spaeter(Vor, () => { if (!Geht) return; Ton.Spiele("DracheFeuer", heim, .5f); Spiel.I.Wackle(.3f); for (int q = 0; q < 22; q++) { var o = heim + Quaternion.Euler(0, q * 16.4f, 0) * Vector3.forward * Random.Range(a + .4f, b - .4f); if (G.Frei(o)) Wirkung.Glut(o + Vector3.up * .4f, Hell, 3, .4f, 1.5f, .6f, 3); } Jeder(() => { var z = Sp.transform.position - heim; z.y = 0; if (z.magnitude > a && z.magnitude < b) Verletze(1, z.normalized * 3); }); }); }); }
        }
        void Zeichne_(float a, float b, bool innen, float dauer)
        {
            if (innen) { Wirkung.Zeichne(Zeichen.Warnkreis, heim, b, Rot, dauer); return; } float rm = (a + b) / 2, halb = (b - a) / 2; int n = Mathf.RoundToInt(rm * 1.55f); float lang = rm * Mathf.Tan(Mathf.PI / n) * 1.02f; for (int i = 0; i < n; i++) { float w = i * 360f / n; Wirkung.Zeichne(Zeichen.Warnbahn, heim + Quaternion.Euler(0, w, 0) * Vector3.forward * rm, halb, Rot, dauer, w + 90, 0, lang); }
        }
        /// Die Flamme holt Luft. Nur hinter einer Säule bleibt es dunkel, und keine Säule hält das oft aus.
        void Aufflammen()
        {
            const float Vor = 2.2f; tatT = Vor + .9f; schattenT = Vor + .05f; figur.Tat("Rufen", Vor); Ton.Spiele("Aufflammen", heim); Wirkung.Zeichne(Zeichen.Warnkreis, heim, 13.2f, new Color(1f, .50f, .16f), Vor); foreach (var (p, r) in Werk.Schatten()) Wirkung.Zeichne(Zeichen.Warnbahn, p, 1.15f, new Color(.30f, .50f, 1f) * 1.3f, Vor, Quaternion.LookRotation(r).eulerAngles.y, 0, 2.4f); if (!erklaertSchatten) { erklaertSchatten = true; Spiel.I.ui.Hinweis("Stell dich in den Schatten einer Säule"); }
            Spiel.I.Jeden(Vor, dt => { if (Geht && Random.value < dt * 40) { var q = Quaternion.Euler(0, Random.value * 360, 0) * Vector3.forward; Wirkung.Band(heim + q * Random.Range(3f, 7f) + Vector3.up * .6f, heim + Vector3.up * 1.2f, .05f, Hell, .22f); } });
            Spiel.I.Spaeter(Vor, () =>
            {
                if (!Geht) return; Ton.Spiele("DracheFeuer", heim); Spiel.I.Wackle(.8f); Wirkung.Licht(heim + Vector3.up * 3, new Color(1f, .72f, .40f), 420, 26, .7f); for (int i = 0; i < 26; i++) { var o = heim + Quaternion.Euler(0, i * 13.8f, 0) * Vector3.forward * Random.Range(3f, 12f); if (Werk.ImSchatten(o) < 0 && G.Frei(o)) Wirkung.Glut(o + Vector3.up * .6f, Hell, 3, .5f, 1.7f, .7f, 3); } var genutzt = new HashSet<int>();
                Jeder(() => { int s = Werk.ImSchatten(Sp.transform.position); if (s >= 0) { genutzt.Add(s); return; } if (Sp.Unverwundbar) { Sp.Entgangen(this); return; } var z = Sp.transform.position - heim; z.y = 0; Verletze(1.6f, z.normalized * 6); Sp.Treffe(new Schlag { schaden = 1, element = "licht", zustand = 1.2f, von = this }); }); foreach (int s in genutzt) Werk.Benutze(s);
            });
        }
        /// Wo der nächste Schatten ist, solange die Flamme Luft holt.
        public bool Schattenort(Vector3 von, out Vector3 ort) { ort = von; if (schattenT <= 0 || !tempel) return false; float best = 999; foreach (var (p, _) in Werk.Schatten()) { float ab = (p - von).sqrMagnitude; if (ab < best) { best = ab; ort = p; } } return best < 999; }
        /// Liedrolle, Maske, zuletzt der Mantel. Jeder Wurf schickt einen Ring aus Feuer nach außen.
        void EigenesHolz()
        {
            const int K = 3; const float Takt = .95f, Tempo = 8; tatT = .7f + K * Takt + 2.4f; Wirkung.Zeichne(Zeichen.Siegel, heim, 3, Gold * 1.4f, .7f); for (int i = 0; i < K; i++) Spiel.I.Spaeter(i * Takt, () =>
            {
                if (!Geht) return; var hin = heim - transform.position; hin.y = 0; if (hin.sqrMagnitude > .1f) blick = hin.normalized; figur.Tat("Stoss", .6f); var von = Brust; float s = 0; Spiel.I.Jeden(.6f, dt => { s = Mathf.Min(1, s + dt / .6f); Wirkung.Glut(Vector3.Lerp(von, heim + Vector3.up, s) + Vector3.up * Mathf.Sin(s * Mathf.PI) * 2, Gold, 2, .08f, .5f, .3f, .2f); });
                Spiel.I.Spaeter(.7f, () =>
                {
                    if (!Geht) return; float R = 2.4f, bild = 0; var traf = new HashSet<Kaempe>(); Ton.Spiele("DracheFeuer", heim, .7f); Spiel.I.Wackle(.4f); Wirkung.Glut(heim + Vector3.up * 1.5f, Hell, 24, 1.2f, 1.6f, .8f, 4);
                    Spiel.I.Jeden(1.4f, dt => { if (!Geht) return; R += Tempo * dt; bild -= dt; if (bild <= 0) { bild = .05f; Wirkung.Zeichne(Zeichen.Siegel, heim, R, new Color(1f, .30f, .12f) * 1.3f, .22f); } for (int q = 0; q < 4; q++) { var o = heim + Quaternion.Euler(0, Random.value * 360, 0) * Vector3.forward * R; if (G.Frei(o)) Wirkung.Glut(o + Vector3.up * .3f, Hell, 1, .15f, .9f, .4f, 1.8f); } Jeder(() => { if (traf.Contains(Sp)) return; var z = Sp.transform.position - heim; z.y = 0; if (Mathf.Abs(z.magnitude - R) > .5f) return; traf.Add(Sp); if (Sp.Unverwundbar) Sp.Entgangen(this); else Verletze(1.1f, z.normalized * 7); }); });
                });
            });
            Spiel.I.Spaeter(.7f + K * Takt, () => { if (Geht) Offen(2.2f); });
        }

        // ------------------------------------------------------------ Der Zählmeister
        /// Jeder Schlag lässt ein Mal zurück, dort, wo der Held stand. Es tut nichts. Noch nicht.
        void Stempel(int t)
        {
            int k = 2 + t; const float Takt = .62f, Vor = .9f; tatT = .3f + k * Takt + .3f; for (int i = 0; i < k; i++) Spiel.I.Spaeter(i * Takt, () => { if (!Geht) return; Zu(); figur.Tat("Schnitt3", .8f); var p = G.Schiebe(Reihum().transform.position, .3f); Kreis(p, 2.4f, Vor, 1.25f); Spiel.I.Spaeter(Vor, () => { if (Geht) { Ton.Spiele("Stempel", p); Schreibe_an(p); } }); });
            if (!erklaertMal) { erklaertMal = true; Spiel.I.Spaeter(1.2f, () => { if (Geht) Spiel.I.ui.Hinweis("Die Male bleiben, wo du gestanden hast"); }); }
        }
        void Schreibe_an(Vector3 p) { int hoechstens = Kaempe.Alle.Count > 1 ? 12 : 8; while (male.Count >= hoechstens) { Wirkung.Ende(male[0].bild); male.RemoveAt(0); } male.Add((p, Wirkung.Zeichne(Zeichen.Siegel, p, 1.7f, Mal * .8f, 1, 0, 0, 0, null, true))); }
        void Zinsen()
        {
            Spiel.I.ui.Hinweis("„Und jetzt die Zinsen.“"); Ton.Spiele("BuchZu", transform.position); figur.Tat("Rufen", 1.2f); int n = male.Count; for (int i = 0; i < n; i++) { var (p, b) = male[i]; float w = 1.2f + i * .25f; Kreis(p, 2.4f, w, .9f, false); Spiel.I.Spaeter(w, () => { Wirkung.Ende(b); Wirkung.Glut(p + Vector3.up * .3f, Mal, 10, .8f, .9f, .7f, 2.4f); }); } male.Clear(); float ende = 1.3f + n * .25f; tatT = ende + 2.2f; Spiel.I.Spaeter(ende, () => { if (Geht) Offen(2.2f); });
        }
        /// Eine Kette, einmal ganz herum. Später auch wieder zurück. Rote Striche laufen ihr voraus. Ganz nah bei ihm trifft sie nicht.
        void Kettenarm(int t)
        {
            const float Vor = 1, Weit = 9, Grad = 100; float richtung = Random.value < .5f ? 1 : -1; int runden = t >= 2 ? 2 : 1; float dreh = 360 / Grad; tatT = Vor + runden * dreh + .4f; Zu(); float w0 = Quaternion.LookRotation(blick).eulerAngles.y - richtung * 75, w = w0; var m = transform.position; figur.Tat("Rufen", Vor); Ton.Spiele("Kettenzug", m); Vector3 R(float g) => Quaternion.Euler(0, g, 0) * Vector3.forward; void Strich(float g, float dauer) => Wirkung.Zeichne(Zeichen.Warnbahn, m + R(g) * (Weit / 2 + .9f), .30f, Rot, dauer, g, 0, Weit / 2 - .9f); for (int i = 0; i < 3; i++) Strich(w0 + richtung * i * 22, Vor + i * .2f);
            Spiel.I.Spaeter(Vor, () =>
            {
                if (!Geht) return; Wirkung.Ende(kette); kette = Wirkung.Band(m + Vector3.up, m + R(w) * Weit + Vector3.up * .8f, .13f, new Color(.80f, .76f, .70f), runden * dreh + .3f, true); float t0 = 0, voraus = 0, klirr = 0; int runde = 0; var ruhe = new Dictionary<Kaempe, float>(); bool fertig = false; figur.Tat("Wirbel", .8f);
                Spiel.I.Jeden(runden * dreh + .3f, dt =>
                {
                    if (fertig) return; if (!Geht) { fertig = true; Wirkung.Ende(kette); kette = null; return; } t0 += dt; if (t0 >= dreh) { t0 -= dreh; runde++; richtung = -richtung; if (runde >= runden) { fertig = true; Wirkung.Ende(kette); kette = null; return; } figur.Tat("Wirbel", .8f); Ton.Spiele("Kettenzug", m); }
                    float alt = w; w += richtung * Grad * dt; blick = R(w); transform.rotation = Quaternion.LookRotation(blick); var spitze = m + R(w) * Weit; Wirkung.Fuehre(kette, m + Vector3.up, spitze + Vector3.up * .8f, .13f); klirr -= dt; if (klirr <= 0) { klirr = .5f; Ton.Spiele("Kettenwurf", m + R(w) * 5, .4f); } for (int q = 0; q < 2; q++) Wirkung.Funken(m + R(w) * Random.Range(2f, Weit) + Vector3.up * .3f, new Color(1f, .8f, .5f), 1, 2); voraus -= dt; if (voraus <= 0 && dreh - t0 > .55f) { voraus = .24f; Strich(w + richtung * 55, .55f); }
                    Jeder(() => { if (ruhe.TryGetValue(Sp, out float bis) && Time.time < bis) return; var z = Sp.transform.position - m; z.y = 0; float weit = z.magnitude; if (weit < 1.8f || weit > Weit + .3f) return; float g = Quaternion.LookRotation(z).eulerAngles.y, a = Mathf.DeltaAngle(alt, g) * richtung, b = Mathf.DeltaAngle(w, g) * richtung, breit = 25 / weit; if (a < -breit || a > 60 || b > breit) return; ruhe[Sp] = Time.time + .9f; if (Sp.Unverwundbar) Sp.Entgangen(this); else Verletze(1.2f, Vector3.Cross(Vector3.up, z.normalized) * richtung * 7); });
                });
            });
        }
        /// Der Kreis geht mit, und dann bleibt er stehen. Erst dann muss man heraus.
        void Eintrag(int t)
        {
            int k = t == 1 ? 1 : 2; const float Folgt = 1.9f, Steht = .7f; tatT = 1.2f; figur.Tat("Rufen", 1); Ton.Spiele("Federkratzen", transform.position); for (int i = 0; i < k; i++) Spiel.I.Spaeter(i * 1.5f, () =>
            {
                if (!Geht) return; var wen = Reihum(); var kreis = Wirkung.Zeichne(Zeichen.Warnkreis, wen.transform.position, 2.2f, new Color(1f, .62f, .30f), Folgt, 0, 0, 0, wen.transform); object faden = Wirkung.Band(Brust, wen.Brust, .05f, Tinte * 1.4f, Folgt, true); float s = 0; bool zu = false;
                Spiel.I.Jeden(Folgt + .2f, dt => { if (zu) return; s += dt; if (s >= Folgt || !Geht || !wen || wen.tot) { zu = true; Wirkung.Ende(faden); return; } Wirkung.Fuehre(faden, Brust, wen.Brust, .05f); }); Spiel.I.Spaeter(Folgt, () => { if (!Geht || !wen || wen.tot) return; var p = wen.transform.position; Ton.Spiele("Stempel", p, .7f); Kreis(p, 2.2f, Steht, 1.5f); });
            });
        }
        int Schwuenge(int t) => Werk.Frei >= 4 && t == 3 ? 0 : Mathf.Max(1, 3 - Werk.Frei / 2);
        /// Der Quader am Kran. Je mehr Reihen frei sind, desto weniger ziehen ihn hoch.
        void Pendel(int t)
        {
            int n = Schwuenge(t); const float Vor = 1.2f, Takt = 1.6f, Halb = 1.7f, Rand = 12; tatT = .9f; figur.Tat("Rufen", .9f); Ton.Spiele("Kettenzug", heim + Vector3.up * 4); var r = Random.value < .5f ? Seite : Quer; var quer = Vector3.Cross(Vector3.up, r); if (quader) Destroy(quader); bool teil = Spiel.I.hallen.Hat("Quader"); quader = Bestand.Stelle(teil ? "D_Quader" : "K_Grab", heim - r * Rand + Vector3.up * 8, 0, Spiel.I.hallen.transform); Leib.An(quader); var q0 = quader;
            for (int i = 0; i < n; i++)
            {
                int nr = i; Spiel.I.Spaeter(i * Takt, () =>
                {
                    if (!Geht || !q0) return; float ab = Mathf.Clamp(Vector3.Dot(Reihum().transform.position - heim, quer), -8, 8); var m = heim + quer * ab; float hin = nr % 2 == 0 ? 1 : -1; Wirkung.Zeichne(Zeichen.Warnbahn, m, Halb, Rot, Vor, Quaternion.LookRotation(r).eulerAngles.y, 0, 12.5f);
                    Spiel.I.Spaeter(Vor, () =>
                    {
                        if (!Geht || !q0) return; const float Lang = .85f; float s = 0, alt = -Rand * hin; var traf = new HashSet<Kaempe>(); Ton.Spiele("Pendel", m); Spiel.I.Jeden(Lang, dt =>
                        {
                            if (!Geht || !q0) return; s = Mathf.Min(1, s + dt / Lang); float x = -Mathf.Cos(s * Mathf.PI) * Rand * hin, k = x / Rand; q0.transform.SetPositionAndRotation(m + r * x + Vector3.up * ((teil ? 3.1f : .3f) + 4.5f * k * k * k * k), Quaternion.LookRotation(r) * Quaternion.Euler(-k * 38, 0, 0)); if (Random.value < .5f) Wirkung.Rauch(m + r * x + Vector3.up * .3f, new Color(.40f, .39f, .38f, .4f), 1, .5f, 1.4f, .7f);
                            Jeder(() => { if (traf.Contains(Sp)) return; var z = Sp.transform.position - m; float l = Vector3.Dot(z, r); if (Mathf.Abs(Vector3.Dot(z, quer)) > Halb + .1f || l < Mathf.Min(alt, x) - 1 || l > Mathf.Max(alt, x) + 1) return; traf.Add(Sp); if (Sp.Unverwundbar) Sp.Entgangen(this); else { Verletze(1.3f, r * hin * 9); Spiel.I.Wackle(.5f); } }); alt = x;
                        });
                    });
                });
            }
            Spiel.I.Spaeter((n - 1) * Takt + Vor + 1.2f, () => { if (q0) { Wirkung.Rauch(q0.transform.position, new Color(.4f, .39f, .38f, .5f), 6, .8f, 1.8f); Destroy(q0); } });
        }
        /// Zwei Siegel leuchten auf, und zwei Häuser schicken, wen sie immer schicken.
        void Haeuserruf(int t)
        {
            tatT = 1.4f; figur.Tat("Rufen", 1.2f); Ton.Spiele("Stempel", transform.position); int da = 0; foreach (var g in Alle) if (g != this && !g.tot && !g.friedlich && g.wach) da++; int n = Mathf.Min(Spiel.I.held.Tat("stelle_heim") ? 1 : 2, 4 - da); var alle = Daten.I.haeuser.Where(h => Spiel.HieltDiener(h.id)).OrderBy(_ => Random.value).ToList(); for (int i = 0; i < n; i++)
            {
                var haus = alle[i]; var c = Daten.Farbe(haus.farbe); var p = G.Schiebe(heim + Seite * 7.8f + Quer * (i == 0 ? -5 : 5), .6f); Wirkung.Zeichne(Zeichen.Strahl, p, .8f, c * 2, 1.5f, 0, 0, 6); Wirkung.Zeichne(Zeichen.Siegel, p, 1.8f, c * 1.6f, 1.5f); Spiel.I.Spaeter(1.5f, () => { if (!Geht) return; var g = Setze(Daten.I.Gegner("hausklinge"), p, null); if (g.figur) g.figur.Hausfarbe(c); g.Wecke(); if (Spiel.I.held.Tat("stelle_gezeigt") && Random.value < .5f) Spiel.I.Spaeter(3, () => { if (g) g.LassLos(); }); });
            }
        }
        /// Einer aus dem eigenen Haus. Er kommt, weil man ihn schickt, und bleibt nicht lange.
        void Eigene()
        {
            if (!Geht) return; var haus = Spiel.I.held.Haus; bool eigen = Spiel.HieltDiener(haus.id); var c = Daten.Farbe(haus.farbe); var p = G.Schiebe(heim + Seite * 8, .6f); Ton.Spiele("KetteFaellt", p); Wirkung.Zeichne(Zeichen.Strahl, p, 1.1f, c * 2.4f, 2, 0, 0, 8); var g = Setze(Daten.I.Gegner("hausklinge"), p, null); g.anfuehrer = true; g.eigenname = $"Aus dem Haus {haus.name}"; g.gibtNach = eigen ? .5f : .995f; if (g.figur) { g.figur.Hausfarbe(c); if (!eigen && g.figur.waffe) g.figur.waffe.SetActive(false); } g.Wecke();
        }
        protected override void OnDestroy() { base.OnDestroy(); Wirkung.Ende(kette); if (quader) Destroy(quader); foreach (var (_, b) in male) Wirkung.Ende(b); foreach (var z in FindObjectsByType<Brandstreifen>()) Destroy(z.gameObject); }
    }
}
