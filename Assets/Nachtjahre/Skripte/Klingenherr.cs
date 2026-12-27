using System;
using System.Collections.Generic;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Die beiden Elben am Ende von Akt V. Sercandur trägt das Blutbanner und weicht nicht davon, Lómacil ist ein Fechter und lässt mit sich reden.
    /// Beide knien am Ende, und was dann geschieht, entscheidet der Held. Lómacil stirbt hier nie, er fällt erst 3066.
    public class Klingenherr : Endgegner
    {
        protected bool aus; protected int vorher = -1; bool vetter, erklaertBanner, erklaertParade; int abschnitt = 1; float bannerT, pariertT, bannerRuhe = 6; Vector3 bannerOrt; GameObject bannerBild; object bannerKreis; readonly List<Transform> bilder = new(); readonly List<Figur> bildfiguren = new();
        protected int Teil => leben > maxLeben * .66f ? 1 : leben > maxLeben * .33f ? 2 : 3; protected bool Geht => this && !tot && !friedlich && !aus; protected virtual string El5 => vetter ? "dunkel" : "feuer"; protected virtual string Wellenart => El5; protected override bool Schwoert => !vetter;
        static readonly Color Daemmer = new(.42f, .46f, 1f), Blut = new(1f, .26f, .14f);

        public static Klingenherr Stelle(Raum r)
        {
            bool v = Spiel.I.Ge.id == "hof"; var d = v ? new GegnerD { name = "Lómacil", figur = "Lomacil", leben = 6700, schaden = 31, tempo = 3.8f, takt = 1.05f, ep = 430, groesse = 1.22f, element = "dunkel", farbe = "#8E9BFF" } : new GegnerD { name = "Sercandur", figur = "Sercandur", leben = 6200, schaden = 30, tempo = 3.6f, takt = 1.15f, ep = 390, groesse = 1.24f, element = "feuer", farbe = "#FF4A2C" };
            d.id = "end"; d.verhalten = "end"; d.reichweite = 3; d.laut = "Hieb"; d.tod = "ElbAufgabe"; d.schuss = ""; d.ruhe = "Bereit"; d.gang = "Gehen"; d.gangTempo = 1.9f; var h = Spiel.I.hallen;
            var o = new GameObject(d.name); o.transform.SetParent(h.transform, false); o.transform.position = r.Mitte + h.ringSeite * 5.5f; var w = o.AddComponent<Klingenherr>(); w.vetter = v; w.Richte(d, null, null); w.anfuehrer = true; w.radius = .75f; w.schwere = 40; w.heim = r.Mitte; w.pause = 1.8f; w.eigenname = d.name; w.titel = v ? "Vetter des Drachenfreunds" : "Er trägt das Blutbanner"; w.zauber = v ? Daemmer : Blut; w.geschoss = w.zauber; w.ruf = "Elbenruf"; w.blick = -h.ringSeite; o.transform.rotation = Quaternion.LookRotation(w.blick); o.transform.localScale = Vector3.one * d.groesse;
            var l = new GameObject("Schein").AddComponent<Light>(); l.transform.SetParent(o.transform, false); l.transform.localPosition = new Vector3(0, 3.2f, 1.8f); l.type = LightType.Point; l.color = v ? new Color(.72f, .76f, 1f) : new Color(1f, .66f, .46f); l.intensity = 14; l.range = 8;
            if (v) for (int i = 0; i < 3; i++) { var b = new GameObject("Abbild").transform; b.SetParent(h.transform, false); b.localScale = o.transform.localScale; var f = Kleiderkammer.Zieh("Lomacil", b); f.Tonung(new Color(.25f, .28f, .6f)); w.bildfiguren.Add(f); w.bilder.Add(b); if (!Netz.Gast) Leib.An(b.gameObject); b.gameObject.SetActive(false); }
            if (Netz.Gast) return w; if (v && !Spiel.I.held.Tat("lomacil_gekaempft")) { w.friedlich = true; w.Warte(); } else Spiel.I.Verbuendete(r); return w;
        }

        // ------------------------------------------------------------ Worte
        /// Bevor eine Klinge fällt, fragt ihn der Held. Es zählt, was über den Helden erzählt wird.
        void Warte()
        {
            float seit = 0, lang = Oberflaeche.Lesezeit(Spiel.I.Ge.stimmeBoss[0], Spiel.I.Ge.textBoss[0]) + 1; bool los = false; // wer hingeht, muss nicht warten, bis die Stimme fertig ist
            Spiel.I.Jeden(lang + 5, dt => { if (!this || los || Sp.tot) return; seit += dt; if (seit < lang && (seit < 3.2f || (Sp.transform.position - transform.position).sqrMagnitude > 20)) return; los = true; Rede(); });
        }
        void Rede()
        {
            if (!this || Sp.tot) return; var held = Spiel.I.held; int f = held.Fuersprache; bool brief = held.Tat("brief_verschwiegen"); var a = new List<string> { "„Leg die Klinge weg, Lómacil.“" }; if (brief) a.Add("Ihm den Brief zeigen, den du behalten hast"); a.Add("„Zieh.“");
            string blut = held.Tat("sercandur_tot") ? "Du hast Sercandur auf den Knien erschlagen. Und du willst mir sagen, was ein Schwur ist?" : held.Tat("sercandur_gnade") ? "Man sagt, du hast in der Blutnacht einen verschont, der dich getötet hätte. Warum?" : "Ich habe von dir gehört. Alle haben das.";
            Spiel.I.ui.Frage("Lómacil", $"Er hält die Klinge tief, die Spitze zeigt auf den Boden. Er zittert nicht. „{blut} Mein Haus hat tausend Nächte an den Pässen gewacht. Und die Krone bekommt der, der bei den Drachen geschlafen hat.“", a.ToArray(), n =>
            {
                if (!this) return; if (n == a.Count - 1) { Kaempfe(1, "Er nickt, als hättest du ihm einen Gefallen getan"); return; }
                bool gezeigt = n == 1; if (f + (gezeigt ? 1 : 0) >= 2) { held.Merke("lomacil_geredet"); Senke(gezeigt); } else Kaempfe(gezeigt ? .72f : .86f, gezeigt ? "Er liest. Seine Hand wird unsicher. Dann hebt er sie doch" : "Er hört zu. Aber er glaubt dir nicht");
            });
        }
        void Kaempfe(float rest, string wort) { Spiel.I.held.Merke("lomacil_gekaempft"); friedlich = false; leben = maxLeben * rest; pause = 1.2f; Spiel.I.ui.Hinweis(wort); Spiel.I.ui.Anfuehrer(this); Ton.Spiele(ruf, transform.position); Spiel.I.Verbuendete(Spiel.I.hallen.raeume.Find(x => x.art == Raumart.Mutter)); }
        void Senke(bool brief)
        {
            Spiel.I.ui.Hinweis(brief ? "Er erkennt die Handschrift. Es ist seine eigene" : "Die Klinge fällt. Der Boden ist sehr laut"); aus = true; Ton.Spiele("ElbAufgabe", transform.position); if (figur.waffe) figur.waffe.SetActive(false); figur.Lauf("Lauern", .5f, .5f); Spiel.I.Besiegt(this); Spiel.I.Spaeter(2.8f, Urteil);
        }
        void Urteil()
        {
            if (!this) return; if (Sp.tot) return; var held = Spiel.I.held;
            Spiel.I.ui.Frage("Was wird aus ihm?", "Lómacil kniet unter dem Schwanenbug. Vom Gang her kommen Schritte. Lókendil wird ihn nicht töten, das weißt du. Aber es ist ein Unterschied, ob ein Name im Rat verlesen wird oder ob eine Tür offen steht.", new[] { "Ihn dem Rat übergeben", "Ihm die Tür zeigen, bevor die Wache kommt" }, n =>
            {
                held.Merke(n == 0 ? "urteil_gericht" : "urteil_gehen"); if (!this) return; var seite = Spiel.I.hallen.ringSeite;
                if (n == 0) for (int i = -1; i < 2; i += 2) { var q = Vector3.Cross(Vector3.up, seite) * i * 1.7f; var g = Gefaehrte.Stelle("Wache", G.Schiebe(transform.position - seite * 1.2f + q, .5f), seite, Daten.Farbe(Daten.I.HausVon("valunas").farbe)); g.figur.Lauf("Stehen"); }
                else { figur.Lauf("Stehen", 1, .5f); Spiel.I.Spaeter(1.4f, () => { if (!this) return; var raus = (-seite + Vector3.Cross(Vector3.up, seite) * .5f).normalized; figur.Lauf("Gehen"); Spiel.I.Jeden(6, dt => { if (!this) return; blick = Vector3.Slerp(blick, raus, dt * 3); transform.position = G.Bewege(transform.position, raus * 2 * dt, .5f); Dreh(dt); }); Spiel.I.Spaeter(6, () => { if (!this) return; Wirkung.Rauch(Brust, new Color(.10f, .10f, .18f, .7f), 12, .6f, 1.6f); gameObject.SetActive(false); }); }); }
                Spiel.I.MutterBesiegt(heim);
            });
        }
        /// Sercandur kniet. Er bittet um nichts.
        void Knie()
        {
            if (!this || Sp.tot) return; Spiel.I.ui.Frage("Sercandur kniet", "Das Banner liegt im Schmutz, und er sieht nicht hin. „Nie wieder ein solcher Hafen“, sagt er. „So heißt es doch. Nun?“ Er macht den Hals frei.", new[] { "Die Klinge senken", "Zuschlagen" }, n =>
            {
                if (!this) return; if (n == 0) { Spiel.I.held.Merke("sercandur_gnade"); Spiel.I.ui.Hinweis("Er lacht nicht. Er weint auch nicht. Er steht nur nicht auf"); Spiel.I.Besiegt(this); Spiel.I.Spaeter(.8f, () => { if (this) Spiel.I.MutterBesiegt(heim); }); return; }
                Spiel.I.held.Merke("sercandur_tot"); var p = Brust; Spiel.I.spieler.figur.Tat("Schnitt3", .6f); Spiel.I.Spaeter(.3f, () => { if (!this) return; Wirkung.Funken(p, new Color(1f, .5f, .35f) * 2, 22, 7); Ton.Spiele("Volltreffer", p); Spiel.I.Halt(.4f); Spiel.I.Wackle(.7f); friedlich = false; tot = true; leben = 0; Stirb(new Schlag()); Spiel.I.ui.Hinweis("Niemand jubelt"); });
            });
        }
        protected override bool Rettung()
        {
            leben = 1; if (aus) return true; aus = true; friedlich = true; brandT = 0; pariertT = 0; tatT = 99; weg = 0; figur.gameObject.SetActive(true); Rolle_(); foreach (var b in bilder) if (b) b.gameObject.SetActive(false); foreach (var z in FindObjectsByType<Zone>()) if (z.Feindlich) Destroy(z.gameObject);
            foreach (var g in Alle.ToArray()) if (g != this && !g.tot && g.wach) g.Treffe(new Schlag { schaden = 99999, von = Sp }); figur.Tat("Getroffen", .5f); if (figur.waffe) figur.waffe.SetActive(false); Ton.Spiele("ElbAufgabe", transform.position); Spiel.I.Halt(.3f); Spiel.I.Wackle(.6f); Spiel.I.Spaeter(.45f, () => { if (this) figur.Lauf("Lauern", .5f); });
            if (vetter) { Spiel.I.Besiegt(this); Spiel.I.ui.Hinweis("Lómacil lässt die Klinge fallen"); Spiel.I.Spaeter(2.2f, Urteil); } else Spiel.I.Spaeter(1.8f, Knie); return true;
        }

        // ------------------------------------------------------------ Kampf
        protected override void Denke(float dt, Vector3 zu, float ab)
        {
            if (weg > 0) return; int t = Teil; tatT -= dt; pause -= dt * Spiel.I.N.takt * (t == 3 ? 1.5f : t == 2 ? 1.2f : 1); fesselT = wankT = 0; var r = ab > .1f ? zu / ab : blick; Halten(dt); Eigen(dt, t); if (tot || aus) return;
            if (t > abschnitt) { abschnitt = t; pause = .4f; vorher = -1; Spiel.I.ui.Hinweis(Wechsel(t)); Spieler.Welle(transform.position, 8, zauber, Wellenart); Spiel.I.Wackle(.7f); Ton.Spiele(ruf, transform.position); Hole(t + 1); }
            if (pariertT > 0) { pariertT -= dt; blick = Vector3.Slerp(blick, r, dt * 8); Dreh(dt); if (pariertT <= 0) { schockT = 2.2f; tatT = 2.2f; figur.Lauf("Lauern"); Spiel.I.ui.Zahl(Brust + Vector3.up, "offen", new Color(1, .85f, .5f), true); } return; }
            if (tatT > 0 || Sp.tot) { Dreh(dt); return; } blick = Vector3.Slerp(blick, r, dt * 5); if (pause <= 0) { Waehle(r, ab, t); return; }
            if (ab > 3) { var v = (G.Bahn(transform.position, Sp.transform.position, .8f) ? r : G.Richtung(transform.position)) * d.tempo * (frostT > 0 ? .75f : 1) * (t == 3 ? 1.35f : 1); transform.position = G.Bewege(transform.position, v * dt, .7f); figur.Lauf("Gehen", Mathf.Clamp(v.magnitude / 2.2f, .7f, 1.8f)); } else figur.Lauf("Bereit"); Dreh(dt);
        }
        protected virtual string Wechsel(int t) => vetter ? t == 2 ? "Er wechselt die Hand" : "Er sagt einen Namen. Es ist der seines Hauses" : t == 2 ? "Er ruft das Banner, und das Banner antwortet" : "Er kämpft jetzt für niemanden mehr";
        /// Was ein Nachfolger in jedem Augenblick zusätzlich tut.
        protected virtual void Eigen(float dt, int t) { }
        protected virtual void Waehle(Vector3 r, float ab, int t)
        {
            int n; do n = Random.Range(0, 6); while (n == vorher || n == 5 && t == 1 || !vetter && (n == 3 && (bannerT > 0 || bannerRuhe > 0) || n == 4 && Spiel.I.DaecherLeer)); vorher = n; pause = d.takt; Nachsetzen();
            if (vetter) switch (n) { case 0: Vorstoss(t + 1, .55f); break; case 1: Halbmond(t); break; case 2: Daemmerung(t); break; case 3: Parade(); break; case 4: Klingenkranz(t); break; default: Abbilder(t); break; }
            else switch (n) { case 0: Vorstoss(t + 1, .62f); break; case 1: Messerstern(t); break; case 2: Schattentritt(t); break; case 3: Banner(); break; case 4: Dachsalve(t); break; default: Hole(t); Messerstern(1); break; }
        }
        protected void Zu() { var v = Sp.transform.position - transform.position; v.y = 0; if (v.sqrMagnitude > .1f) blick = v.normalized; }

        /// Vorstoß um Vorstoß, jeder etwas schneller als der letzte.
        protected void Vorstoss(int k, float vor)
        {
            float ab0 = 0; for (int i = 0; i < k; i++)
            {
                float v = Mathf.Max(.38f, vor - i * .07f); Spiel.I.Spaeter(ab0, () =>
                {
                    if (!Geht) return; Zu(); var r = blick; float weit = Mathf.Clamp((Sp.transform.position - transform.position).magnitude + 2, 4.5f, 10); Wirkung.Zeichne(Zeichen.Warnbahn, transform.position + r * weit / 2, .85f, Rot, v, Quaternion.LookRotation(r).eulerAngles.y, 0, weit / 2); figur.Lauf("Lauern"); var traf = new HashSet<Kaempe>();
                    Spiel.I.Spaeter(v, () => { if (!Geht) return; figur.Tat("Stoss", .4f); Ton.Spiele("Sprung", transform.position, .8f); Spiel.I.Jeden(.22f, dt => { if (!Geht) return; transform.position = G.Bewege(transform.position, r * weit / .22f * dt, .6f); Wirkung.Glut(Brust, zauber, 1, .3f, .8f, .3f, .2f); Jeder(() => { if (!traf.Contains(Sp) && (Sp.transform.position - transform.position).magnitude < 1.6f && !Sp.Unverwundbar) { traf.Add(Sp); Verletze(1.15f, r * 8); } }); }); });
                }); ab0 += v + .30f;
            }
            tatT = ab0 + .35f;
        }
        /// Vier Schnitte über Kreuz, nacheinander. Danach derselbe Stern noch einmal, gedreht, dort, wo der Held jetzt steht.
        void Messerstern(int t)
        {
            int k = t >= 2 ? 2 : 1; tatT = .5f + k * 1.35f; figur.Tat("Rufen", .8f); for (int s = 0; s < k; s++) { int q = s; Spiel.I.Spaeter(.15f + s * 1.3f, () => { if (!Geht) return; var m = Sp.transform.position; figur.Tat("Wirbel", .9f); for (int i = 0; i < 4; i++) { var r = Quaternion.Euler(0, i * 45 + q * 22.5f, 0) * Vector3.forward; Spiel.I.Spaeter(i * .16f, () => { if (Geht) Schneise(m, r, .62f, 7.5f, .8f, 1.0f, () => Schnitt(m, r, 7.5f)); }); } }); }
        }
        void Schnitt(Vector3 m, Vector3 r, float lang) { Ton.Spiele("Hieb", m); Spiel.I.Wackle(.18f); for (int i = -4; i <= 4; i++) Wirkung.Funken(m + r * (i * lang / 4.5f) + Vector3.up * .5f, zauber * 1.6f, 2, 5); }
        /// Er vergeht, und drei Kreise erscheinen. In jedem steht einmal jemand, im letzten er.
        protected void Schattentritt(int t)
        {
            tatT = 3.0f; Ton.Spiele("Schleier", transform.position); Wirkung.Rauch(Brust, new Color(.10f, .02f, .02f, .8f), 14, .7f, 1.8f); weg = 1; figur.gameObject.SetActive(false); Vector3 letzter = transform.position; int k = 2 + t;
            for (int i = 0; i < k; i++) { bool ende = i == k - 1; Spiel.I.Spaeter(.35f + i * .42f, () => { if (!Geht) return; var p = G.Schiebe(Sp.transform.position + (ende ? Vector3.zero : Sp.blick * Random.Range(-1f, 2.4f)), .7f); Kreis(p, 2.3f, .85f, ende ? 1.5f : 1.0f, ende); Spiel.I.Spaeter(.85f, () => { if (!this || aus && !ende) return; if (!ende) { Wirkung.Rauch(p + Vector3.up, new Color(.12f, .02f, .02f, .7f), 7, .4f, 1.5f); return; } weg = 0; figur.gameObject.SetActive(true); if (aus || tot) return; transform.position = p; Zu(); figur.Tat("Schnitt3", .6f); tatT = 1.1f; }); }); }
            tatT = .35f + k * .42f + 1.6f;
        }
        /// Unter dem Banner fällt er nicht: Er nimmt wenig Schaden und heilt. Man muss ihn herauslocken.
        void Banner()
        {
            tatT = 1.2f; figur.Tat("Schnitt3", .7f); bannerRuhe = 24; Spiel.I.Spaeter(.45f, () =>
            {
                if (!Geht) return; Rolle_(); bannerT = 11; bannerOrt = transform.position; Ton.Spiele("Einschlag_erde", bannerOrt); Spiel.I.Wackle(.4f); Wirkung.Splitter(bannerOrt, new Color(.4f, .38f, .36f), 14, 5); bannerBild = Bestand.Stelle(Array.Exists(Bestand.I.teile, x => x.name == "M_Banner") ? "M_Banner" : "L_Standarte", bannerOrt - blick * .8f, 45, Spiel.I.hallen.transform); bannerKreis = Wirkung.Zeichne(Zeichen.Siegel, bannerOrt, 4.2f, Blut * .9f, 1, 0, 0, 0, null, true);
                if (!erklaertBanner) { erklaertBanner = true; Spiel.I.ui.Hinweis("Unter dem Banner fällt er nicht. Lock ihn heraus"); }
            });
        }
        bool UnterBanner => bannerT > 0 && (transform.position - bannerOrt).sqrMagnitude < 4.2f * 4.2f;
        void Halten(float dt) { bannerRuhe -= dt; if (bannerT <= 0) return; bannerT -= dt; if (UnterBanner) { leben = Mathf.Min(maxLeben * (Teil == 1 ? 1 : Teil == 2 ? .66f : .33f), leben + maxLeben * .006f * dt); if (Random.value < dt * 9) Wirkung.Glut(Brust, Blut, 1, .5f, .6f, .7f, 1.2f); } if (bannerT <= 0) Rolle_(); }
        void Rolle_() { bannerT = 0; Wirkung.Ende(bannerKreis); bannerKreis = null; if (bannerBild) { Wirkung.Glut(bannerBild.transform.position + Vector3.up * 1.5f, Blut, 12, .6f, .7f, .7f, 1); Destroy(bannerBild); } }
        /// Die auf den Dächern schießen Reihe um Reihe. Eine Reihe bleibt immer frei. Wer die Trauernde gehen ließ, hat die Dächer für sich.
        void Dachsalve(int t)
        {
            tatT = 1.5f; figur.Tat("Rufen", 1); Ton.Spiele("Horn", transform.position, .7f); var vor = Spiel.I.hallen.ringSeite; var quer = new Vector3(Mathf.Abs(vor.z), 0, Mathf.Abs(vor.x)); const int N = 9; const float B = 2.9f; int frei = Random.Range(1, N - 1); bool herum = Random.value < .5f;
            for (int i = 0; i < N; i++) { if (i == frei || t == 1 && i == (frei + 4) % N) continue; var m = heim + quer * ((i - N / 2) * B); float ab0 = .2f + (herum ? N - 1 - i : i) * .14f; Spiel.I.Spaeter(ab0, () => { if (Geht) Schneise(m, vor, B * .46f, 13, 1.15f, 1.1f, () => { Ton.Spiele("Bogen", m, .7f); for (int q = 0; q < 9; q++) { var o = m + vor * Random.Range(-11f, 8f) + quer * Random.Range(-1.1f, 1.1f); Wirkung.Funken(o + Vector3.up * .1f, new Color(1f, .8f, .55f), 1, 4); Wirkung.Splitter(o, new Color(.35f, .33f, .32f), 2, 4); } }); }); }
        }
        protected virtual void Hole(int n)
        {
            int da = 0; foreach (var g in Alle) if (g != this && !g.tot && g.wach) da++; n = Mathf.Min(n + (vetter && Spiel.I.held.Tat("fackel_laurisse") ? 1 : 0), 8 - da); for (int i = 0; i < n; i++)
            {
                string id = vetter ? i == 0 ? Teil == 3 ? "duellant" : "messertaenzerin" : i == 1 && Spiel.I.held.Tat("fackel_laurisse") ? "duellant" : "stiller" : i == 0 ? "blutklinge" : i == 3 ? "schattenklinge" : "hausloser"; float w = Random.value * 6.28f; var p = heim + new Vector3(Mathf.Cos(w), 0, Mathf.Sin(w)) * Random.Range(7f, 10f); if (!G.Frei(p)) continue; Wirkung.Rauch(p + Vector3.up * .6f, new Color(.06f, .05f, .09f, .8f), 7); Spiel.I.Spaeter(.35f + i * .1f, () => { if (!Geht) return; var g = Setze(Daten.I.Gegner(id), p, null); g.Wecke(); });
            }
        }

        // ------------------------------------------------------------ Lómacils Fechtkunst
        /// Ein halber Kreis vor ihm. In den späteren Abschnitten folgt die andere Hälfte.
        protected void Halbmond(int t)
        {
            const float Vor = .85f, Weit = 7.2f; tatT = Vor + .5f + (t >= 2 ? .75f : 0); Zu(); figur.Lauf("Lauern"); Haelfte(blick, 0); if (t >= 2) Haelfte(-blick, .75f);
            void Haelfte(Vector3 r, float ab0) => Spiel.I.Spaeter(ab0, () =>
            {
                if (!Geht) return; var m = transform.position; for (int i = -3; i <= 3; i++) { var s = Quaternion.Euler(0, i * 26, 0) * r; Wirkung.Zeichne(Zeichen.Warnbahn, m + s * (Weit * .5f + .4f), .5f, Rot, Vor, Quaternion.LookRotation(s).eulerAngles.y, 0, Weit * .5f - .4f); }
                Spiel.I.Spaeter(Vor, () => { if (!Geht) return; blick = r; transform.rotation = Quaternion.LookRotation(r); figur.Tat("Schnitt3", .5f); Ton.Spiele("Hieb", m); Wirkung.Zeichne(Zeichen.Hieb, m, Weit, zauber * 2, .35f, Quaternion.LookRotation(r).eulerAngles.y, 180); Spiel.I.Wackle(.35f); Jeder(() => { var z = Sp.transform.position - m; z.y = 0; if (z.magnitude < Weit + .2f && Vector3.Angle(r, z) < 92 && !Sp.Unverwundbar) Verletze(1.4f, z.normalized * 9); }); });
            });
        }
        /// Sein Name: Eine Hälfte des Saals fällt in Dämmerung, dann die andere. Man geht durch die Mitte.
        void Daemmerung(int t)
        {
            int k = t == 3 ? 3 : 2; const float Vor = 1.35f, Takt = 1.25f; tatT = .5f + k * Takt; figur.Tat("Rufen", 1.1f); Ton.Spiele("Zauber_dunkel", transform.position); var r = Random.value < .5f ? Vector3.forward : Vector3.right; var quer = Vector3.Cross(Vector3.up, r); float s0 = Vector3.Dot(Sp.transform.position - heim, quer) >= 0 ? 1 : -1;
            for (int i = 0; i < k; i++) { float s = i % 2 == 0 ? s0 : -s0; Spiel.I.Spaeter(i * Takt, () => { if (!Geht) return; var m = heim + quer * s * 6.8f; for (int q = 0; q < 10; q++) Wirkung.Rauch(m + r * Random.Range(-11f, 11f) + quer * Random.Range(-5f, 5f) + Vector3.up * .3f, new Color(.08f, .08f, .20f, .5f), 1, .8f, 3.2f, Vor); Schneise(m, r, 6.5f, 13, Vor, 1.5f, () => { Ton.Spiele("Einschlag_erde", m); Spiel.I.Wackle(.5f); for (int q = 0; q < 22; q++) Wirkung.Glut(m + r * Random.Range(-12f, 12f) + quer * Random.Range(-6f, 6f) + Vector3.up * .2f, Daemmer, 2, .5f, 1.5f, .6f, 3); }); }); }
        }
        /// Er wartet auf deinen Hieb. Wer selbst wartet, bekommt ihn offen.
        void Parade()
        {
            pariertT = 1.6f; tatT = 0; figur.Lauf("Bereit"); figur.Blitz(.6f); Ton.Spiele("Schirm", transform.position); Wirkung.Zeichne(Zeichen.Siegel, transform.position, 2.0f, new Color(.95f, .95f, 1f) * 1.4f, 1.6f, 0, 0, 0, transform); Spiel.I.ui.Zahl(Brust + Vector3.up, "pariert", new Color(.85f, .9f, 1f), true); if (!erklaertParade) { erklaertParade = true; Spiel.I.ui.Hinweis("Er wartet auf deinen Hieb. Schlag nicht zu"); }
        }
        protected override float VorTreffer(float m, Schlag s)
        {
            if (UnterBanner) { if (Random.value < .2f) Spiel.I.ui.Zahl(Brust + Vector3.up, "Banner", Blut, false); return m * .35f; } if (pariertT <= 0) return m; if (pariertT > 1.3f || s.von is not Kaempe wer) return 0;
            pariertT = 0; tatT = 1.1f; Ton.Spiele("Hammer", transform.position); Wirkung.Funken(Brust, new Color(1f, 1f, .9f) * 2, 16, 7); Fuer(wer, Zu); var r = blick; var von = transform.position; float weit = Mathf.Clamp((wer.transform.position - von).magnitude + 2, 4, 11); Wirkung.Zeichne(Zeichen.Warnbahn, von + r * weit / 2, .9f, Rot, .38f, Quaternion.LookRotation(r).eulerAngles.y, 0, weit / 2); var traf = new HashSet<Kaempe>();
            Spiel.I.Spaeter(.38f, () => { if (!Geht) return; figur.Tat("Stoss", .35f); Ton.Spiele("Sprung", von); Spiel.I.Jeden(.18f, dt => { if (!Geht) return; transform.position = G.Bewege(transform.position, r * weit / .18f * dt, .6f); Jeder(() => { if (!traf.Contains(Sp) && (Sp.transform.position - transform.position).magnitude < 1.6f && !Sp.Unverwundbar) { traf.Add(Sp); Verletze(1.6f, r * 10); } }); }); }); return 0;
        }
        /// Zwölf Klingen im Kreis hinaus, mit einer Lücke. Von der Wand kommen sie zurück, die Lücke ist gewandert.
        void Klingenkranz(int t)
        {
            tatT = 2.4f; figur.Tat("Wirbel", .7f); Ton.Spiele("Wurfspeer", transform.position); var m = transform.position; int N = 12 + t * 2, l1 = Random.Range(0, N), l2 = (l1 + 3 + Random.Range(0, 4)) % N; float s = 360f / N; bool Frei_(int i, int l) => i == l || i == (l + 1) % N;
            Spiel.I.Spaeter(.45f, () => { if (!Geht) return; for (int i = 0; i < N; i++) if (!Frei_(i, l1)) { var r = Quaternion.Euler(0, i * s, 0) * Vector3.forward; Geschoss.WirfFeind(this, m + Vector3.up * 1.2f + r * .8f, r, schaden * .6f, 11, geschoss, null, .3f, true); } });
            Spiel.I.Spaeter(1.35f, () => { if (!Geht) return; for (int i = 0; i < N; i++) if (!Frei_(i, l2)) { var r = Quaternion.Euler(0, (i + .5f) * s, 0) * Vector3.forward; var von = m; for (float q = 1; q <= 9 && G.Frei(m + r * q); q += .5f) von = m + r * q; float lang = (von - m).magnitude; if (lang < 2) continue; Wirkung.Zeichne(Zeichen.Warnbahn, m + r * lang / 2, .22f, zauber, .7f, Quaternion.LookRotation(r).eulerAngles.y, 0, lang / 2); Spiel.I.Spaeter(.7f, () => { if (Geht) Geschoss.WirfFeind(this, von + Vector3.up * 1.2f, -r, schaden * .6f, 13, geschoss, null, .3f, true); }); } });
        }
        /// Vier Vettern um den Helden, einer davon ist er. Jeder sticht einmal durch die Mitte.
        void Abbilder(int t)
        {
            const float Rund = 6.2f, Vor = .8f, Takt = .5f; tatT = 4 * Takt + Vor + .8f; Ton.Spiele("Schleier", transform.position); Wirkung.Rauch(Brust, new Color(.12f, .13f, .30f, .8f), 14, .7f, 1.8f); var m = Sp.transform.position; float w0 = Random.value * 360; int echt = Random.Range(0, 4), nr = 0;
            for (int i = 0; i < 4; i++)
            {
                bool er = i == echt; var r = Quaternion.Euler(0, w0 + i * 90, 0) * Vector3.forward; var von = m; for (float q = 1; q <= Rund && G.Frei(m + r * q); q += .5f) von = m + r * q; var p = G.Schiebe(von, .6f); var k = er ? transform : bilder[nr]; var f = er ? figur : bildfiguren[nr]; if (!er) { nr++; k.gameObject.SetActive(true); } k.SetPositionAndRotation(p, Quaternion.LookRotation(-r)); if (er) blick = -r; f.Lauf("Lauern"); Wirkung.Rauch(p + Vector3.up, new Color(.12f, .13f, .30f, .7f), 7, .4f, 1.5f);
                Spiel.I.Spaeter(.25f + i * Takt, () =>
                {
                    if (!Geht || !k) return; var z = Sp.transform.position - k.position; z.y = 0; var s = z.sqrMagnitude > .1f ? z.normalized : k.forward; float weit = Mathf.Clamp(z.magnitude + 3, 5, 11); k.rotation = Quaternion.LookRotation(s); if (er) blick = s; Wirkung.Zeichne(Zeichen.Warnbahn, k.position + s * weit / 2, .8f, er ? Rot : zauber, Vor, Quaternion.LookRotation(s).eulerAngles.y, 0, weit / 2); var traf = new HashSet<Kaempe>();
                    Spiel.I.Spaeter(Vor, () => { if (!Geht || !k) return; f.Tat("Stoss", .4f); Ton.Spiele("Sprung", k.position, .8f); Spiel.I.Jeden(.24f, dt => { if (!Geht || !k) return; k.position = G.Bewege(k.position, s * weit / .24f * dt, .6f); Wirkung.Glut(k.position + Vector3.up, Daemmer, 1, .3f, .9f, .3f, .2f); Jeder(() => { if (!traf.Contains(Sp) && (Sp.transform.position - k.position).magnitude < 1.5f && !Sp.Unverwundbar) { traf.Add(Sp); Verletze(er ? 1.3f : .8f, s * 7); } }); }); });
                    if (!er) Spiel.I.Spaeter(Vor + .5f, () => { if (!k) return; Wirkung.Rauch(k.position + Vector3.up, new Color(.12f, .13f, .30f, .7f), 7, .4f, 1.4f); k.gameObject.SetActive(false); });
                });
            }
        }
        protected virtual void OnDestroy() { Wirkung.Ende(bannerKreis); if (bannerBild) Destroy(bannerBild); foreach (var b in bilder) if (b) Destroy(b.gameObject); }
    }
}
