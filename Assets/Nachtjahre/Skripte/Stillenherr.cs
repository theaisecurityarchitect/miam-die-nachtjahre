using System;
using System.Collections.Generic;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Die beiden am Ende von Akt VI. Der Zweiundvierzigste stand auf keiner Liste und kämpft in einem Hof, den Maltaruin dreimal überfliegt.
    /// Morcáno steht vor dem Schlund, bis der Letzte durch ist. Er wird nicht besiegt, er geht.
    public class Stillenherr : Klingenherr
    {
        bool morcano, erklaert, flogen; float flugT = 4, fahnenRuhe = 9, fahnenT, sogT, sogTakt; int fluege; Zug zug; readonly List<Transform> reihe = new(); readonly List<Figur> reihenfiguren = new(); readonly bool[] vergeben = new bool[18];
        class Fahne { public Transform t; public object kreis; public float halt, puls; public bool faellt; } readonly List<Fahne> fahnen = new();
        static readonly Color Asche = new(.62f, .58f, .72f), Blut = new(1f, .24f, .12f); Vector3 Seite => Spiel.I.hallen.ringSeite; Vector3 Quer => Vector3.Cross(Vector3.up, Seite);
        protected override string El5 => morcano ? "feuer" : "dunkel"; protected override bool Schwoert => false; bool Steht => fahnen.Exists(f => !f.faellt);
        /// Wo die nächste Fahne steht, die noch gestürzt werden muss.
        public bool Fahnenort(Vector3 von, out Vector3 ort) { ort = von; float best = 99; foreach (var f in fahnen) if (!f.faellt && f.t && (f.t.position - von).magnitude < best) { best = (f.t.position - von).magnitude; ort = f.t.position; } return best < 99; }

        public static new Stillenherr Stelle(Raum r)
        {
            bool m = Spiel.I.Ge.id == "schlund"; var d = m ? new GegnerD { name = "Morcáno", figur = "Morcano", leben = 6900, schaden = 26, tempo = 3.5f, takt = 1.1f, ep = 520, groesse = 1.34f, element = "feuer", farbe = "#FF4A2C" } : new GegnerD { name = "Der Zweiundvierzigste", figur = "Zweiundvierzigster", leben = 7100, schaden = 29, tempo = 3.9f, takt = 1.1f, ep = 470, groesse = 1.22f, element = "dunkel", farbe = "#B8ACD8" };
            d.id = "end"; d.verhalten = "end"; d.reichweite = 3; d.laut = "Hieb"; d.tod = "ElbAufgabe"; d.schuss = ""; d.ruhe = "Bereit"; d.gang = "Gehen"; d.gangTempo = 1.9f; var h = Spiel.I.hallen;
            var o = new GameObject(d.name); o.transform.SetParent(h.transform, false); o.transform.position = r.Mitte + h.ringSeite * 5.5f; var w = o.AddComponent<Stillenherr>(); w.morcano = m; w.Richte(d, null, null); w.anfuehrer = true; w.radius = .75f; w.schwere = 40; w.heim = r.Mitte; w.pause = 1.8f; w.eigenname = d.name; w.titel = m ? "Kein Haupt über uns" : "Er steht auf keiner Liste"; w.zauber = m ? Blut : Asche; w.geschoss = w.zauber; w.ruf = m ? "Horn" : "Elbenruf"; w.blick = -h.ringSeite; o.transform.rotation = Quaternion.LookRotation(w.blick); o.transform.localScale = Vector3.one * d.groesse;
            var l = new GameObject("Schein").AddComponent<Light>(); l.transform.SetParent(o.transform, false); l.transform.localPosition = new Vector3(0, 3.2f, 1.8f); l.type = LightType.Point; l.color = m ? new Color(1f, .62f, .44f) : new Color(.82f, .80f, 1f); l.intensity = m ? 18 : 14; l.range = 8;
            if (m && !Netz.Gast) { w.zug = Zug.Beginne(r.Mitte, h.ringSeite, Spiel.I.held.Tat("angebot_namen") ? 4 : 7); if (Spiel.I.held.Entschieden("lomacil")) Spiel.I.Spaeter(6, () => { if (w && !w.aus) Spiel.I.ui.Hinweis(Spiel.I.held.Tat("lomacil_geredet") ? "Lómacil geht in der Reihe. Er nimmt eine der Fahnen mit hinab" : "Lómacil geht in der Reihe. Er sieht dich an und nickt nicht"); }); Spiel.I.Verbuendete(r); }
            else if (!m) for (int i = 0; i < 18; i++) { var b = new GameObject("Marschierer").transform; b.SetParent(h.transform, false); var f = Kleiderkammer.Zieh("Marschierer", b); f.Tonung(new Color(.10f, .11f, .20f)); w.reihe.Add(b); w.reihenfiguren.Add(f); if (!Netz.Gast) Leib.An(b.gameObject); b.gameObject.SetActive(false); }
            return w;
        }

        // ------------------------------------------------------------ Ende
        protected override bool Rettung()
        {
            leben = 1; if (aus) return true; aus = true; friedlich = true; brandT = 0; tatT = 99; weg = 0; figur.gameObject.SetActive(true); foreach (var b in reihe) if (b) b.gameObject.SetActive(false); foreach (var f in fahnen.ToArray()) Falle(f); foreach (var z in FindObjectsByType<Zone>()) if (z.Feindlich) Destroy(z.gameObject); foreach (var z in FindObjectsByType<Brandstreifen>()) Destroy(z.gameObject);
            foreach (var g in Alle.ToArray()) if (g != this && !g.tot && g.wach) g.LassLos(); figur.Tat("Getroffen", .5f); Ton.Spiele("ElbAufgabe", transform.position); Spiel.I.Halt(.3f); Spiel.I.Wackle(.6f); Spiel.I.Besiegt(this); if (morcano) Spiel.I.Spaeter(.9f, Hinab); else { if (figur.waffe) figur.waffe.SetActive(false); Spiel.I.Spaeter(.45f, () => { if (this) figur.Lauf("Lauern", .5f); }); Spiel.I.Spaeter(2, Papier); } return true;
        }
        /// Er hat drei Namen in der Tasche. Was mit ihnen geschieht, ist nicht mehr seine Sache.
        void Papier()
        {
            if (!this || Sp.tot) return; Spiel.I.ui.Frage("Der Zweiundvierzigste", "Er kniet in der Asche und zieht ein Stück Papier aus dem Handschuh. „Keiner von uns kennt mehr als drei andere“, sagt er. „Das hier sind meine drei. Heute Abend sitzen sie an Ambarwens Tisch. Mach damit, was du willst. Ich wüsste nur gern, ob du dann besser schläfst.“", new[] { "Die drei Namen Ambarwen geben", "Das Papier ins Feuer werfen" }, n =>
            {
                if (!this) return; var held = Spiel.I.held; if (n == 0) { held.Merke("liste_verlesen"); Spiel.I.ui.Lies("Stimme Liste1", "Ambarwen liest drei Namen, so ruhig wie die einundvierzig davor. Am Morgen sind zwei Stühle leer. Auf dem dritten sitzt jemand, der dich von nun an sehr genau ansieht."); Fund.WirfGlut(120 + Spiel.I.Gefahr * 14, transform.position); }
                else { held.Merke("liste_verbrannt"); Spiel.I.ui.Lies("Stimme Liste2", "Das Papier brennt schnell. Er sieht zu, bis nichts mehr übrig ist. Drei Stühle an Ambarwens Tisch bleiben besetzt. Du wirst nie wissen, welche."); Wirkung.Glut(transform.position + Vector3.up * .6f, new Color(1f, .6f, .2f), 14, .3f, .6f, .8f, 1.5f); }
                float warte = n == 0 ? Oberflaeche.Lesezeit("Stimme Liste1", new string('a', 170)) : Oberflaeche.Lesezeit("Stimme Liste2", new string('a', 150)); Spiel.I.Spaeter(warte + .4f, () => { if (!this) return; Ton.Spiele("DracheRuf", heim); Drache.Vorbeiflug(heim + Seite * 5, Quer, 2.4f, 2.2f, 7); Spiel.I.Spaeter(1, () => { if (!this) return; Wirkung.Rauch(Brust, new Color(.10f, .08f, .09f, .8f), 16, .8f, 2.2f); gameObject.SetActive(false); Spiel.I.MutterBesiegt(heim); }); });
            });
        }
        /// Er kniet nicht. Er sagt seinen Satz und geht die Stufen hinab, als Letzter.
        void Hinab()
        {
            if (!this || Sp.tot) return; if (zug) zug.Schluss(); Spiel.I.ui.Hinweis("„Kein Haupt über uns.“"); Ton.Spiele("Horn", transform.position, .7f); figur.Lauf("Stehen", 1, .4f); var tor = heim + Seite * 8.4f; Spiel.I.Schau(heim + Seite * 7, 7.5f); float t = 0; bool unten = false;
            Spiel.I.Spaeter(1.3f, () => { if (!this) return; figur.Lauf("Gehen", 1.05f); Spiel.I.Jeden(14, dt => { if (!this || unten) return; t += dt; bool vor = (transform.position - tor).sqrMagnitude > .1f && Vector3.Dot(transform.position - heim, Seite) < 8.3f; var ziel = vor ? tor : heim + Seite * 13.4f + Vector3.down * 3.2f; var z = ziel - transform.position; if (t > 11 || !vor && z.sqrMagnitude < .1f) { unten = true; Spiel.I.Spaeter(1, Letzterstein); figur.gameObject.SetActive(false); return; } transform.position += Vector3.ClampMagnitude(z, (vor ? 3.0f : 1.8f) * dt); z.y = 0; if (z.sqrMagnitude > .01f) { blick = z.normalized; Dreh(dt); } }); });
        }
        void Letzterstein()
        {
            if (!this || Sp.tot) return; Ton.Spiele("Klopfen", heim + Seite * 8); Spiel.I.ui.Frage("Der letzte Stein", "Niemand folgt ihnen. Die Maurer von Ondion arbeiten schnell. In der Wand ist noch ein Loch, so groß wie ein Kopf. Dahinter ist es still, und dann klopft es. Zweimal kurz, einmal lang. Der Maurer hält dir den letzten Stein hin.", new[] { "Den Stein setzen", "Eine Handbreit offen lassen" }, n =>
            {
                if (!this) return; Spiel.I.held.Merke(n == 0 ? "mauer_stein" : "mauer_spalt"); string ton = n == 0 ? "Stimme Mauer1" : "Stimme Mauer2", text = n == 0 ? "Der Stein passt genau. Das Klopfen wird leiser, und dann ist es nur noch in deinem Kopf." : "Der Maurer sieht auf deine Hand und dann auf dich. Er sagt nichts. In der Nacht legt jemand Brot vor den Spalt."; Spiel.I.ui.Lies(ton, text); if (n == 0) Ton.Spiele("Einschlag_erde", heim + Seite * 8); Spiel.I.Spaeter(Oberflaeche.Lesezeit(ton, text) - 1.5f, () => { if (this) Spiel.I.MutterBesiegt(heim); });
            });
        }

        // ------------------------------------------------------------ Kampf
        protected override string Wechsel(int t) => morcano ? t == 2 ? "Hinter ihm wird die Reihe kürzer" : "Er sieht sich nicht mehr um. Sie sind fast alle durch" : t == 2 ? "Sie kommt zum zweiten Mal" : "Sie kommt zum dritten Mal";
        protected override void Eigen(float dt, int t)
        {
            if (morcano) { if (zug) zug.Zahl = t == 1 ? 7 : t == 2 ? 4 : 1; Fahnentakt(dt, t); Sogtakt(dt, t); return; }
            flugT -= dt; if (t > fluege) flugT = Mathf.Min(flugT, .6f); if (flugT > 0 || Sp.tot) return; bool neu = t > fluege; fluege = Mathf.Max(fluege, t); flugT = t == 3 ? 17 : 24; float s = Mathf.Clamp(Mathf.Round(Vector3.Dot(Sp.transform.position - heim, Quer) / 8), -1, 1); if (!neu && Random.value < .5f) s = Random.Range(-1, 2); bool laengs = t != 2; var r = laengs ? Seite : Quer; if (!laengs) s = Vector3.Dot(Sp.transform.position - heim, Seite) > 2 ? .5f : -.8f;
            Spiel.I.Drachenstrich(heim + (laengs ? Quer : Seite) * (s * 8), r, 3.9f, 13, 2.1f, 11, schaden * 1.1f, null, 2.2f); if (!flogen) { flogen = true; Spiel.I.Spaeter(.6f, () => Spiel.I.ui.Hinweis("Maltaruin fragt nicht, wer darunter steht")); }
        }
        protected override void Waehle(Vector3 r, float ab, int t)
        {
            int n; do n = Random.Range(0, 6); while (n == vorher || n == 5 && t == 1 || morcano && (n == 3 && (Steht || fahnenRuhe > 0) || n == 2 && sogT > 0)); vorher = n; pause = d.takt; Nachsetzen();
            if (morcano) switch (n) { case 0: Halbmond(t); break; case 1: Ketten(t); break; case 2: Sog(t); break; case 3: Pflanze(); break; case 4: Ringe(t); break; default: Hole(t); Vorstoss(2, .62f); break; }
            else switch (n) { case 0: Vorstoss(t + 1, .55f); break; case 1: Marsch(t); break; case 2: Schattentritt(t); break; case 3: DreiAndere(t); break; case 4: Fussspur(t); break; default: Hole(t); Fussspur(1); break; }
        }
        protected override void Hole(int n)
        {
            int da = 0; foreach (var g in Alle) if (g != this && !g.tot && !g.friedlich && g.wach) da++; n = Mathf.Min(n - (morcano && Spiel.I.held.Tat("angebot_namen") ? 1 : 0), 7 - da); for (int i = 0; i < n; i++)
            {
                string id = morcano ? i == 0 ? "tiefenklinge" : i == 2 ? "stollenschuetze" : "schwurbruder" : i == 0 ? "gestrichener" : i == 2 ? "pechwerfer" : "mauerknecht"; float w = Random.value * 6.28f; var p = heim + new Vector3(Mathf.Cos(w), 0, Mathf.Sin(w)) * Random.Range(7f, 10f); if (!G.Frei(p)) continue; Wirkung.Rauch(p + Vector3.up * .6f, new Color(.06f, .05f, .09f, .8f), 7); Spiel.I.Spaeter(.35f + i * .1f, () => { if (!Geht) return; var g = Setze(Daten.I.Gegner(id), p, null); g.Wecke(); });
            }
        }

        // ------------------------------------------------------------ Der Zweiundvierzigste
        /// Das Flusstor geht noch einmal auf. Reihe um Reihe marschiert durch den Hof, und in jeder fehlt einer.
        void Marsch(int t)
        {
            int k = 1 + t; const float Takt = 1.5f, Tempo = 7.5f, Rand = 12.5f; tatT = .8f + k * .55f; figur.Tat("Rufen", 1.1f); Ton.Spiele("Horn", transform.position, .6f); bool laengs = Random.value < .5f; var vor = laengs ? -Seite : Quer * (Random.value < .5f ? 1 : -1); var quer = Vector3.Cross(Vector3.up, vor); float luecke = Random.Range(-6f, 6f);
            for (int i = 0; i < k; i++)
            {
                float l = luecke; luecke = Mathf.Clamp(luecke + Random.Range(3f, 6f) * (luecke > 0 ? -1 : 1), -8, 8); Spiel.I.Spaeter(.7f + i * Takt, () =>
                {
                    if (!Geht) return; Ton.Spiele("Marschtritt", heim, .8f); const float Halb = 1.9f; float s = -Rand; var traf = new HashSet<Kaempe>(); var meine = new List<int>(); for (int q = 0; q < 6; q++) { int nr = Array.FindIndex(vergeben, v => !v); if (nr < 0) break; vergeben[nr] = true; meine.Add(nr); reihe[nr].gameObject.SetActive(true); reihenfiguren[nr].Lauf("Laufen", 1.15f); }
                    float Platz(int q) { float x = -11 + q * (22f / 5); if (Mathf.Abs(x - l) < Halb + .4f) x = l + (x >= l ? Halb + .5f : -Halb - .5f); return x; }
                    foreach (int se in new[] { -1, 1 }) { float a = l + se * Halb, b = se * 12.5f, lang = Mathf.Abs(b - a) / 2; if (lang > .3f && b * se > a * se) Wirkung.Zeichne(Zeichen.Warnbahn, heim - vor * (Rand - 2.2f) + quer * (a + b) / 2, .5f, new Color(1f, .24f, .18f), .55f, Quaternion.LookRotation(quer).eulerAngles.y, 0, lang); }
                    void Weg() { foreach (int nr in meine) { if (reihe[nr]) { if (reihe[nr].gameObject.activeSelf) Wirkung.Rauch(reihe[nr].position + Vector3.up, new Color(.08f, .08f, .13f, .7f), 4, .4f, 1.3f); reihe[nr].gameObject.SetActive(false); } vergeben[nr] = false; } meine.Clear(); }
                    Spiel.I.Jeden(Rand * 2 / Tempo + .4f, dt =>
                    {
                        if (!this || meine.Count == 0) return; s += Tempo * dt; if (s > Rand || !Geht) { Weg(); return; } for (int q = 0; q < meine.Count; q++) { var p = heim + vor * s + quer * Platz(q); reihe[meine[q]].SetPositionAndRotation(p, Quaternion.LookRotation(vor)); } for (int q = 0; q < 3; q++) { float x = Random.Range(-12f, 12f); if (Mathf.Abs(x - l) > Halb) Wirkung.Rauch(heim + vor * s + quer * x + Vector3.up * Random.Range(.2f, 1.4f), new Color(.12f, .12f, .20f, .5f), 1, .3f, 1.5f, .6f); } foreach (int se in new[] { -1, 1 }) Wirkung.Funken(heim + vor * s + quer * (l + se * Halb) + Vector3.up * .3f, new Color(.7f, .8f, 1f), 1, 2);
                        Jeder(() => { if (traf.Contains(Sp) || Sp.Unverwundbar) return; var z = Sp.transform.position - heim; if (Mathf.Abs(Vector3.Dot(z, vor) - s) < .6f && Mathf.Abs(Vector3.Dot(z, quer) - l) > Halb) { traf.Add(Sp); Verletze(1f, vor * 11); Spiel.I.Wackle(.3f); } });
                    });
                });
            }
        }
        /// Keiner kennt mehr als drei andere: Der Stich wird weitergegeben, von einem zum nächsten, und der letzte kennt den Helden.
        void DreiAndere(int t)
        {
            int k = t >= 2 ? 2 : 1; tatT = .4f + k * 2.0f; Ton.Spiele("Schleier", transform.position); for (int w = 0; w < k; w++) Spiel.I.Spaeter(.1f + w * 1.9f, () =>
            {
                if (!Geht) return; var m = Sp.transform.position; var p = new Vector3[5]; p[0] = transform.position; float a = Random.value * 360; for (int i = 1; i < 4; i++) { var r = Quaternion.Euler(0, a + i * 140, 0) * Vector3.forward; p[i] = m + r * (Freiweit(m, r, 6.5f) - .5f); } var letzt = m - p[3]; letzt.y = 0; letzt.Normalize(); p[4] = m + letzt * Mathf.Max(0, Freiweit(m, letzt, 5) - .5f);
                for (int i = 0; i < 4; i++)
                {
                    var von = p[i]; var zu = p[i + 1] - von; zu.y = 0; float weit = zu.magnitude; if (weit < .5f) continue; var r = zu / weit; float ab0 = i * .16f, vor = .75f + i * .06f; int nr = i; Spiel.I.Spaeter(ab0, () => { if (Geht) { Schneise(von + r * weit / 2, r, .72f, weit / 2, vor, nr == 3 ? 1.3f : .9f, () => { Ton.Spiele("Sprung", von, .7f); Wirkung.Band(von + Vector3.up, von + r * weit + Vector3.up, .14f, zauber * 1.6f, .3f); for (float s = 0; s < weit; s += .8f) Wirkung.Rauch(von + r * s + Vector3.up * .9f, new Color(.10f, .09f, .16f, .6f), 1, .2f, 1.1f, .6f); if (nr == 3 && Geht) { transform.position = G.Schiebe(von + r * weit, .7f); blick = r; figur.Tat("Stoss", .4f); } }); if (nr > 0) Wirkung.Rauch(von + Vector3.up, new Color(.10f, .09f, .16f, .8f), 6, .4f, 1.4f); } });
                }
            });
        }
        /// Er folgt nicht dir, sondern deinen Spuren. Wer im Kreis läuft, läuft hinein.
        void Fussspur(int t) { int k = 3 + t * 2; const float Takt = .34f; tatT = .5f + k * Takt * .6f; figur.Tat("Rufen", .9f); Ton.Spiele("Lauschen", transform.position); for (int i = 0; i < k; i++) Spiel.I.Spaeter(i * Takt, () => { if (Geht) Kreis(Sp.transform.position, 1.75f, .85f, .95f, false); }); }

        // ------------------------------------------------------------ Morcáno
        void Ketten(int t)
        {
            int k = t >= 2 ? 2 : 1; const float Vor = .6f; tatT = k * 1.75f + .3f; for (int i = 0; i < k; i++) Spiel.I.Spaeter(i * 1.75f, () =>
            {
                if (!Geht) return; Zu(); var r = blick; var von = transform.position; float weit = Freiweit(von, r, 13); figur.Tat("Rufen", Vor + .2f); Wirkung.Zeichne(Zeichen.Warnbahn, von + r * weit / 2, .55f, Rot, Vor, Quaternion.LookRotation(r).eulerAngles.y, 0, weit / 2);
                Spiel.I.Spaeter(Vor, () => { if (!Geht) return; figur.Tat("Stoss", .35f); var wer = Kette(von, r, weit, .55f); if (!wer) return; Fuer(wer, () => Verletze(.55f, Vector3.zero)); Zerre(wer, von + r * 2.2f, .32f); Kreis(von + r * 1.6f, 3.3f, .95f, 1.6f); Spiel.I.Spaeter(.45f, () => { if (Geht) figur.Tat("Schnitt3", .6f); }); });
            });
        }
        /// Der Schlund zieht. An der Kante hört der Boden auf.
        void Sog(int t) { tatT = 1.2f; sogT = 3.6f; sogTakt = .5f; figur.Tat("Rufen", 1.1f); Ton.Spiele("Kluftsog", heim + Seite * 8); Wirkung.Zeichne(Zeichen.Warnbahn, heim + Seite * 10.6f, 3.2f, Rot, 3.6f, Quaternion.LookRotation(Quer).eulerAngles.y, 0, 13); if (t >= 2) for (int i = 0; i < t; i++) Spiel.I.Spaeter(.7f + i * .85f, () => { if (Geht) Kreis(Sp.transform.position - Seite * 1.5f, 2.1f, .8f, .9f, false); }); }
        void Sogtakt(float dt, int t)
        {
            if (sogT <= 0) return; sogT -= dt; if (Sp.tot) return; var p = Sp.transform.position; Jeder(() => { if (!Sp.Unverwundbar) Sp.Schub(Seite * (3.1f + t * .3f) * dt); }); for (int i = 0; i < 2; i++) { var q = p + Quer * Random.Range(-8f, 8f) + Seite * Random.Range(-7f, 5f) + Vector3.up * Random.Range(.2f, 1.8f); Wirkung.Band(q, q + Seite * Random.Range(1.2f, 2.6f), .025f, new Color(.55f, .62f, .75f) * .7f, .25f); }
            sogTakt -= dt; if (sogTakt > 0) return; sogTakt = .45f; Jeder(() => { if (Vector3.Dot(Sp.transform.position - heim, Seite) > 7.5f && !Sp.Unverwundbar) { Verletze(.5f, -Seite * 3); Spiel.I.ui.Zahl(Sp.Brust + Vector3.up * .8f, "der Schlund", new Color(.7f, .8f, 1f), false); } });
        }
        /// Das Blutbanner und seine Schwestern. Solange eines steht, fällt er nicht. Man reißt sie um, indem man bei ihnen steht.
        void Pflanze()
        {
            tatT = 1.3f; fahnenRuhe = 30; fahnenT = 24; figur.Tat("Schnitt3", .7f); Ton.Spiele("Bannerschlag", transform.position); int n = Spiel.I.held.Tat("lomacil_geredet") ? 2 : 3; float a = Random.value * 360; string teil = Array.Exists(Bestand.I.teile, x => x.name == "O_Banner") ? "O_Banner" : "M_Banner";
            for (int i = 0; i < n; i++) { var r = Quaternion.Euler(0, a + i * 360f / n, 0) * Vector3.forward; var p = G.Schiebe(heim - Seite * 1.5f + r * Mathf.Min(7.2f, Freiweit(heim, r, 8)), .8f); if (Vector3.Dot(p - heim, Seite) > 5.5f) p -= Seite * 3.5f; int k = i; Spiel.I.Spaeter(.4f + i * .18f, () => { if (!Geht) return; var g = Bestand.Stelle(teil, p, 45, Spiel.I.hallen.transform); Leib.An(g); Ton.Spiele("Einschlag_erde", p); Wirkung.Splitter(p, new Color(.36f, .38f, .42f), 12, 5); Spiel.I.Wackle(.3f); fahnen.Add(new Fahne { t = g.transform, kreis = Wirkung.Zeichne(Zeichen.Siegel, p, 2.3f, Blut * .9f, 1, 0, 0, 0, null, true), puls = 2.5f + k * 1.4f }); }); }
            if (!erklaert) { erklaert = true; Spiel.I.ui.Hinweis("Solange eine Fahne steht, fällt er nicht. Stell dich zu ihr, bis sie stürzt"); }
        }
        void Fahnentakt(float dt, int t)
        {
            fahnenRuhe -= dt; if (fahnen.Count == 0) return; fahnenT -= dt; if (Steht) leben = Mathf.Min(maxLeben * (t == 1 ? 1 : t == 2 ? .66f : .33f), leben + maxLeben * .002f * dt);
            foreach (var f in fahnen.ToArray())
            {
                if (f.faellt) continue; if (fahnenT <= 0) { Falle(f); continue; } var p = f.t.position; bool da = Kaempe.Nah(p, 2.3f); f.halt = Mathf.Max(0, f.halt + (da ? dt : -dt * .4f)); f.t.localRotation = Quaternion.Euler(da ? Mathf.Sin(Time.time * 38) * 3 * f.halt : 0, 45, f.halt * 7); if (da && Random.value < dt * 16) Wirkung.Funken(p + Vector3.up * .4f, new Color(1f, .6f, .4f), 1, 3); if (Random.value < dt * 5) Wirkung.Band(p + Vector3.up * 2, Brust, .05f, Blut, .2f);
                if (f.halt > 1.1f) { Falle(f); int noch = fahnen.FindAll(x => !x.faellt).Count; Spiel.I.ui.Hinweis(noch == 0 ? "Keine Fahne steht mehr" : noch == 1 ? "Eine Fahne steht noch" : "Zwei Fahnen stehen noch"); if (noch == 0) { schockT = 3; tatT = Mathf.Max(tatT, 2.4f); figur.Lauf("Lauern"); Spiel.I.ui.Zahl(Brust + Vector3.up, "offen", new Color(1, .85f, .5f), true); } continue; }
                f.puls -= dt; if (f.puls <= 0) { f.puls = 4.6f; Kreis(p, 2.7f, 1.0f, .7f, false); }
            }
        }
        void Falle(Fahne f)
        {
            if (f.faellt) return; f.faellt = true; Wirkung.Ende(f.kreis); var t = f.t; if (!t) { fahnen.Remove(f); return; } Ton.Spiele("Bannerschlag", t.position); float s = 0; var von = t.localRotation; Spiel.I.Jeden(.6f, dt => { if (!t) return; s = Mathf.Min(1, s + dt / .5f); t.localRotation = von * Quaternion.Euler(0, 0, 84 * s * s); }); Spiel.I.Spaeter(.55f, () => { if (t) { Wirkung.Glut(t.position + Vector3.up * .4f, Blut, 14, 1, .8f, .9f, 1.2f); Ton.Spiele("Einschlag_erde", t.position, .6f); Destroy(t.gameObject, .5f); } fahnen.Remove(f); });
        }
        protected override float VorTreffer(float m, Schlag s) { if (!Steht) return m; if (Random.value < .2f) Spiel.I.ui.Zahl(Brust + Vector3.up, "Banner", Blut, false); return m * .3f; }
        /// Ringe laufen von ihm fort. Man rollt hindurch oder nimmt sie mit.
        void Ringe(int t)
        {
            int k = 1 + t; const float Tempo = 8.5f; tatT = .7f + k * .5f; figur.Tat("Rufen", 1); Ton.Spiele("Bannerschlag", transform.position); Wirkung.Zeichne(Zeichen.Siegel, transform.position, 2.4f, Blut, .7f); for (int i = 0; i < k; i++) Spiel.I.Spaeter(.65f + i * .95f, () =>
            {
                if (!Geht) return; var m = transform.position; float R = 1.2f, bild = 0; var traf = new HashSet<Kaempe>(); Ton.Spiele("Bannerschlag", m, .7f); Spiel.I.Jeden(1.55f, dt => { if (!Geht) return; R += Tempo * dt; bild -= dt; if (bild <= 0) { bild = .05f; Wirkung.Zeichne(Zeichen.Siegel, m, R, new Color(1f, .30f, .16f) * 1.2f, .22f); } for (int q = 0; q < 3; q++) { float w = Random.value * 6.28f; var o = m + new Vector3(Mathf.Cos(w), 0, Mathf.Sin(w)) * R; if (G.Frei(o)) Wirkung.Glut(o + Vector3.up * .3f, Blut, 1, .15f, .7f, .35f, 1.4f); } Jeder(() => { if (traf.Contains(Sp)) return; var z = Sp.transform.position - m; z.y = 0; if (Mathf.Abs(z.magnitude - R) > .5f) return; traf.Add(Sp); if (Sp.Unverwundbar) Sp.Entgangen(this); else Verletze(.85f, z.normalized * 7); }); });
            });
        }
        protected override void OnDestroy() { base.OnDestroy(); foreach (var f in fahnen) { Wirkung.Ende(f.kreis); if (f.t) Destroy(f.t.gameObject); } foreach (var b in reihe) if (b) Destroy(b.gameObject); foreach (var z in FindObjectsByType<Brandstreifen>()) Destroy(z.gameObject); if (zug) Destroy(zug.gameObject); }
    }

    /// Die Verbannten gehen hinab, einer hinter dem anderen. Sie kämpfen nicht, und niemand hält sie auf.
    public class Zug : MonoBehaviour
    {
        class Geher { public Transform t; public float s; } readonly List<Geher> geher = new(); Vector3 a, b, c; float weg; bool ende; public int Zahl = 7;
        public static Zug Beginne(Vector3 mitte, Vector3 seite, int zahl)
        {
            var o = new GameObject("Zug der Verbannten"); o.transform.SetParent(Spiel.I.hallen.transform, false); var z = o.AddComponent<Zug>(); var quer = Vector3.Cross(Vector3.up, seite); z.a = mitte + quer * 12.6f + seite * 8.2f; z.b = mitte + quer * .4f + seite * 8.6f; z.c = mitte + seite * 13.4f + Vector3.down * 3.2f; z.weg = (z.b - z.a).magnitude + (z.c - z.b).magnitude;
            for (int i = 0; i < zahl; i++) { var g = new GameObject("Verbannter").transform; g.SetParent(o.transform, false); var f = Kleiderkammer.Zieh(i % 3 == 1 ? "Neunzehnter" : i % 3 == 2 ? "Ausgehungerter" : "Hinabgehender", g); if (f.waffe) f.waffe.SetActive(false); f.Lauf("Gehen", .62f); Leib.An(g.gameObject); z.geher.Add(new Geher { t = g, s = i * z.weg / zahl }); } return z;
        }
        /// Wer noch auf dem Weg ist, geht ihn zu Ende. Neue kommen nicht.
        public void Schluss() { ende = true; }
        void Update()
        {
            float dt = Time.deltaTime; if (dt <= 0) return; float l1 = (b - a).magnitude; int da = geher.FindAll(g => g.t.gameObject.activeSelf).Count;
            foreach (var g in geher) { if (!g.t.gameObject.activeSelf) continue; g.s += dt * (ende ? 2.4f : 1.05f); if (g.s >= weg) { g.s = 0; if (ende || da > Zahl) { g.t.gameObject.SetActive(false); da--; continue; } } var p = g.s < l1 ? Vector3.Lerp(a, b, g.s / l1) : Vector3.Lerp(b, c, (g.s - l1) / (weg - l1)); var r = g.s < l1 ? b - a : c - b; r.y = 0; g.t.SetPositionAndRotation(p, Quaternion.Slerp(g.t.rotation, Quaternion.LookRotation(r), dt * 5)); }
        }
    }
}
