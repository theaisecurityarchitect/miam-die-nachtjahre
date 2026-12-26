using System.Collections.Generic;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Schuld und Frist: Zauber, die sich etwas merken und später abrechnen. Dazu Gäste aus dem Schatten und Schwarzes Feuer.
    public partial class Spieler
    {
        /// Trägt der Held gerade eine andere Gestalt?
        public bool InGestalt => gestaltGrund != null;
        int schlaege, stundeNr; float zinsSumme, tatWundeSeit = 9, strahlFrass, strahlDreh, rueckgeld, gastHart, opferT, gegenSumme, schattenPruefT; bool schattenlos; Faehigkeit gastF;

        // ------------------------------------------------------------ Zählen und Rüstung
        /// Wie viele Verfluchte es im Umkreis gibt
        int Verfluchte(float weit) { int n = 0; var l = male.Liste; var p = transform.position; for (int i = 0; i < l.Count; i++) if (l[i].Verflucht && l[i].g && !l[i].g.tot && !l[i].g.friedlich && Abst(l[i].g.transform.position, p) < weit) n++; return n; }
        float Rost(Gegner g, Mal m) { if (m == null) return 0; float z = m.rost; if (m.Vergiftet || m.Befristet) z += R("fristrost"); return Mathf.Min(.8f, z); }

        // ------------------------------------------------------------ Fällig und Frist
        void Faellig(Faehigkeit f)
        {
            if (!this || tot) return; var p = transform.position; var c = f.Farbe; bool bleibt = f.R("stundet") > 0; float sog = f.R("sog"); Wirkung.Zeichne(Zeichen.Welle, p, f.radius, c * 1.2f, .7f); Pracht.Saeule(f, p, 1, c * 2, .7f, 0, 0, 10); Spiel.I.Wackle(.5f); Ton.Spiele("Zauber_dunkel", p);
            if (sog > 0) { var hin = p; Spiel.I.Jeden(.35f, dt => { if (!this) return; for (int i = 0; i < male.Liste.Count; i++) { var m = male.Liste[i]; if (!m.Verflucht || !m.g || m.g.tot) continue; var d = hin - m.g.transform.position; d.y = 0; if (d.magnitude > 1.8f + m.g.radius) m.g.Schiebe(d.normalized * sog / .35f * dt / Mathf.Max(1, Mathf.Sqrt(m.g.schwere))); } }); }
            Spiel.I.Spaeter(sog > 0 ? .38f : .1f, () =>
            {
                if (!this || tot) return; int n = 0; float heilt = f.R("quittiert"); for (int i = male.Liste.Count - 1; i >= 0; i--)
                {
                    if (i >= male.Liste.Count) continue; var m = male.Liste[i]; var g = m.g; if (!m.Verflucht || !g || g.tot || g.friedlich || Abst(g.transform.position, transform.position) > f.radius) continue; var q = g.transform.position; float t = n++ * .05f; if (!bleibt) { m.t = .001f; if (m.fristT > 0) m.fristT = .001f; }
                    Spiel.I.Spaeter(t, () => { if (!this || tot || !g || g.tot) return; q = g.transform.position; Pracht.Saeule(f, q, .7f, c * 2.6f, .4f, 0, 0, 9); Pracht.Wucht(q, 1.6f, Pracht.Von(f), c); for (int k = 0; k < 4; k++) Wirkung.Band(q + new Vector3(-.45f + k * .3f, .4f, 0), q + new Vector3(-.45f + k * .3f, 1.9f, 0), .08f, new Color(1f, .85f, .95f) * 1.8f, .4f); Wirkung.Band(q + new Vector3(-.75f, .7f, 0), q + new Vector3(.75f, 1.6f, 0), .10f, c * 2.2f, .5f); Ton.Spiele("Hieb", q, .7f); Triff(g, f, 1, Vector3.zero, 1); });
                }
                if (n > 0) Spiel.I.Halt(.06f); if (heilt > 0) Heile(maxLeben * heilt * Mathf.Min(n, 6));
            });
        }
        void Befriste(Mal m, Faehigkeit f, float z, bool erbt = true)
        {
            m.frist = z * (1 + .06f * Mathf.Max(0, f.rang - 1)); m.fristT = f.dauer; m.fristSumme = 0; m.fristLeben = m.g.leben; m.fristF = f; m.fristErbt = erbt && f.R("fristerbe") > 0; if (m.fristBild != null) Wirkung.Ende(m.fristBild); m.fristBild = Wirkung.Zeichne(Zeichen.Schein, m.g.transform.position, 1 + m.g.radius, new Color(.75f, .68f, .45f), f.dauer, 0, 0, 0, m.g.transform, true);
        }
        void FristTakt(Mal m, float dt)
        {
            var g = m.g; if (g.leben < m.fristLeben) m.fristSumme += m.fristLeben - g.leben; m.fristLeben = g.leben; int vor = Mathf.CeilToInt(m.fristT); m.fristT -= dt; if (Mathf.CeilToInt(m.fristT) != vor && vor <= 3) Wirkung.Zeichne(Zeichen.Welle, g.transform.position, .6f + .5f * vor, new Color(.95f, .85f, .55f), .35f); if (m.fristT > 0) return;
            m.fristT = 0; if (m.fristBild != null) { Wirkung.Ende(m.fristBild); m.fristBild = null; } var f = m.fristF; float d = m.fristSumme * m.frist; m.fristSumme = 0; bool erbt = m.fristErbt; m.fristErbt = false; if (f == null) return; var p = g.transform.position; Pracht.Saeule(f, p, .8f, new Color(.95f, .82f, .5f) * 2, .5f, 0, 0, 8); Pracht.Wucht(p, 2, Pracht.Von(f), f.Farbe); Ton.Spiele("Kippen", p, .6f);
            if (d >= 1) { float ru = g.ruestung; g.ruestung = 0; float ist = g.Treffe(new Schlag { schaden = d, von = this }); if (g) g.ruestung = ru; if (ist > 0) { Spiel.I.ui.Zahl(p + Vector3.up * 2.4f, Mathf.RoundToInt(ist).ToString(), new Color(1f, .86f, .45f), true); Spiel.I.Wackle(.25f); } }
            if (!erbt) return; var n = Anderer(p, 8, g); if (!n) return; Wirkung.Band(p + Vector3.up, n.Brust, .14f, new Color(.95f, .82f, .5f) * 1.6f, .6f); Verfluche(n, f, .0001f, 0, f.dauer); Befriste(male.Fuer(n), f, f.R("frist"), false);
        }
        Gegner Anderer(Vector3 p, float weit, Gegner ohne) { var l = Hol(p, weit); Gegner n = null; float b = weit; foreach (var g in l) { if (g == ohne) continue; float d = Abst(g.transform.position, p); if (d < b) { b = d; n = g; } } Gib(l); return n; }

        // ------------------------------------------------------------ Folgen am Feind
        void SchuldFolgen(Gegner g, Faehigkeit f, float ist, bool voll)
        {
            float z; if ((z = f.R("rost")) > 0 && !g.tot) { var m = male.Fuer(g); m.rost = Mathf.Min(.6f, m.rost + z); Wirkung.Splitter(g.Brust, new Color(.55f, .30f, .16f, 1), 4, 2.5f); }
            if ((z = f.R("zaehlt")) > 0 && !g.tot) { var m = male.Fuer(g); if (++m.striche >= 5) { m.striche = 0; var p = g.transform.position; Wirkung.Band(g.Brust + new Vector3(-.8f, -.5f, 0), g.Brust + new Vector3(.8f, .5f, 0), .2f, new Color(1f, .97f, .9f) * 2, .35f); Pracht.Schnitt(f, p, 1.8f, f.Farbe * 2, .3f, Random.value * 360, 300); Triff(g, f.Neben, z, Vector3.zero, .6f); Ton.Spiele("Volltreffer", p, .6f); } else for (int i = 0; i < m.striche; i++) Wirkung.Band(g.Brust + new Vector3(-.3f + i * .2f, .9f, 0), g.Brust + new Vector3(-.3f + i * .2f, 1.35f, 0), .06f, new Color(.95f, .93f, .86f) * 1.5f, .8f); }
            if ((z = f.R("haftet")) > 0 && !g.tot) { var n = f.Neben; Spiel.I.Spaeter(.85f, () => { if (!this || tot || !g || g.tot) return; Pracht.Treffer(g.Brust, Pracht.Von(f), f.Farbe, 1.3f); Triff(g, n, z, Vector3.zero, 1); }); }
            if (g.tot && rueckgeld > 0 && f.R("erstattet") > 0) { Heile(maxLeben * rueckgeld); rueckgeld = 0; } if (voll && f.element == "feuer" && Random.value < R("vollfunke")) Springe(g, f, 1, .6f);
        }
        /// Am Ende einer Kette: Schuld, die gleich weiterspringt oder als Schild heimkommt
        void SchuldBand(Faehigkeit f, List<Gegner> traf)
        {
            float z; if ((z = f.R("heimschild")) > 0) { int n = 0; foreach (var g in traf) if (g) { Wirkung.Band(g.Brust, Brust, .10f, f.Farbe * 1.5f, .6f); n++; } SchildPlus(maxLeben * z * n, maxLeben * .3f, 6); }
            if ((z = f.R("steckt")) <= 0) return; var alle = new List<Gegner>(traf); for (int i = 0; i < z; i++) { var von = traf[Random.Range(0, traf.Count)]; if (!von) continue; var n = Naechster(von.transform.position, f.radius, alle); if (!n) continue; alle.Add(n); Wirkung.Band(von.Brust, n.Brust, .10f, f.Farbe * 1.4f, 1); Verfluche(n, f, f.R("mal"), 0, f.dauer); male.Fuer(n).springt = true; }
        }
        /// Ein Feind fällt: was die Schuld daraus macht
        void SchuldTod(Gegner g, Mal m, Vector3 p)
        {
            float z; if (m != null && m.Befristet && m.fristF != null && (z = m.fristF.R("erntetkraft")) > 0) { kraft = Mathf.Min(maxKraft, kraft + z); Wirkung.Band(p + Vector3.up, Brust, .1f, new Color(.95f, .85f, .5f), .5f); } if (m != null && (m.Vergiftet || m.Befristet) && (z = R("m_untermieter")) > 0 && Diener.Zahl("gast_") < 3) Gast(p, z);
            if ((z = SegenRegel("gibtzurueck")) > 0 && ++stundeNr == 3) { Heile(maxLeben * z); Wirkung.Zeichne(Zeichen.Welle, transform.position, 3, new Color(1f, .93f, .74f) * 1.6f, .7f); }
        }

        // ------------------------------------------------------------ Bezahlen und Gutschreiben
        void Gutschrift(float d) { if (d > 0 && SegenRegel("zins") > 0) zinsSumme += d; }
        void ZinsEnde(Faehigkeit f)
        {
            float z = f.R("zins"); if (z <= 0) return; float d = Mathf.Min(maxLeben * .7f, zinsSumme * z); zinsSumme = 0; var p = transform.position; float g; if ((g = f.R("zinsgaeste")) > 0) { Diener.Verlaengere(this, g, p, 40); gastHart = 8; } if (d < 1) return; for (int i = 0; i < 8; i++) Koerper.Wirf("rad", p + Quaternion.Euler(0, i * 45, 0) * Vector3.forward * 1.4f + Vector3.up, Vector3.up * 2.4f, new Color(.95f, .85f, .55f), .3f, .7f, 0, 300);
            if ((g = f.R("zinsnova")) > 0) { Spiel.I.Wackle(.5f); Sprenge(p, 6, f, Mathf.Min(9, d / Mathf.Max(1, Grundschaden) * g) / Mathf.Max(.2f, f.schaden), 1.2f); } else Heile(d);
        }
        /// Was der Held für Fähigkeiten zahlt, zahlen die Verfluchten mit.
        void Rechne_gegen(float d) { if (R("m_gegenrechnung") > 0) gegenSumme += d / maxLeben; }
        void SchuldUhren(float dt)
        {
            tatWundeSeit += dt; gastHart -= dt; opferT -= dt; if (gegenSumme > .015f)
            {
                float z = gegenSumme * 10 * R("m_gegenrechnung"); gegenSumme = 0; var f = letzte ?? held.Klasse.faehigkeiten[0]; float je = z / Mathf.Max(.25f, f.schaden); for (int i = male.Liste.Count - 1; i >= 0; i--) { if (i >= male.Liste.Count) continue; var m = male.Liste[i]; if (!m.Verflucht || !m.g || m.g.tot || Abst(m.g.transform.position, transform.position) > 12) continue; Wirkung.Band(Brust, m.g.Brust, .09f, new Color(.95f, .25f, .3f) * 1.5f, .35f); Triff(m.g, f.Neben, je, Vector3.zero, 0); }
            }
            if ((schattenPruefT -= dt) <= 0) { schattenPruefT = .5f; bool ohne = R("ohneschatten") > 0 && Diener.Nahe(this, 60) > 0; if (ohne != schattenlos) { schattenlos = ohne; foreach (var r in figur.GetComponentsInChildren<Renderer>()) r.shadowCastingMode = ohne ? UnityEngine.Rendering.ShadowCastingMode.Off : UnityEngine.Rendering.ShadowCastingMode.On; } }
        }
        /// Rettung vor dem Tod: durch einen laufenden Segen oder einen Gast
        bool SchuldRettung()
        {
            if (SegenRegel("unsterblich") > 0) { leben = Mathf.Max(1, maxLeben * .02f); Wirkung.Funken(Brust, new Color(.8f, .6f, 1f), 10, 4); return true; }
            if (R("opfergast") <= 0 || opferT > 0 || !Diener.Nimm(this)) return false; opferT = 20; leben = maxLeben * .15f; Schilde(maxLeben * .15f, 3); festT = .5f; Spiel.I.ui.Hinweis("Dein Gast geht an deiner Stelle."); return true;
        }

        // ------------------------------------------------------------ Gäste und Schatten
        public void Traegt_mit(float z) => SchildPlus(maxLeben * z, maxLeben * .25f, 6);
        public Gegner NaechsterVerfluchter(Vector3 p, float weit) { Gegner n = null; var l = male.Liste; for (int i = 0; i < l.Count; i++) { var g = l[i].g; if (!l[i].Verflucht || !g || g.tot || g.friedlich) continue; float d = Abst(g.transform.position, p); if (d < weit) { weit = d; n = g; } } return n; }
        /// Ein Gast, der ohne eigenen Zauber kommt, von einer Gabe oder einer Nacht
        public void Gast(Vector3 p, float dauer)
        {
            gastF ??= new Faehigkeit { id = "gast_", name = "Nachtgast", text = "", art = "diener", form = "nachtgast", element = "dunkel", wert = "", schaden = .8f, radius = 1.3f, takt = 1.2f, reichweite = 11, anzahl = 1, taste = 1, nebenbei = true, dauer = 6 }; Diener.Rufe(this, gastF, G.Schiebe(p, .4f), true, dauer);
        }
        void Zurueckbleiben(Faehigkeit f, Vector3 r, Vector3 ort)
        {
            if (!this || tot) return; var von = transform.position; float t = f.dauer * (1 + R("docht")); for (int i = 0; i < f.anzahl; i++) { var p = f.anzahl == 1 ? von : G.Schiebe(von + Quaternion.Euler(0, i * 360f / f.anzahl, 0) * r * 1.4f, .4f); Trugbild.Stelle(this, f, p, r, t); }
            var hin = Reichweite(ort, f.reichweite) - von; var a = Brust; festT = Mathf.Max(festT, .25f); transform.position = G.Bewege(von, Vector3.ClampMagnitude(hin.sqrMagnitude > 1 ? hin : -r * f.reichweite, f.reichweite), radius); Wirkung.Band(a, Brust, .5f, f.Farbe * .7f, .25f); Wirkung.Rauch(Brust, new Color(.07f, .04f, .12f, .8f), 10, .5f, 1.4f, .8f); weg = null;
        }
        public void Heimkehr(Vector3 p, float heilt, Faehigkeit f) { if (tot) return; var a = Brust; transform.position = G.Schiebe(p, radius); weg = null; Wirkung.Band(a, Brust, .5f, f.Farbe, .25f); Heile(maxLeben * heilt); }
        Gegner Tauschpartner(Vector3 ort, float weit) { var g = Naechster(ort, 2.6f); return g && g is not Endgegner && g.schwere < 7 && Abst(g.transform.position, transform.position) < weit + 1 && G.Sicht(transform.position, g.transform.position) ? g : null; }
        /// Der Schatten nimmt den alten Platz ein, bevor der Held geht.
        void Tausche(Faehigkeit f, Vector3 von)
        {
            float z; if ((z = f.R("knapp")) > 0 && Naechster(von, 3)) Heile(maxLeben * z); if ((z = f.R("nachbild")) > 0) { var bild = Schatten.Zieh(held.Klasse.figur, Spiel.I.hallen.transform, f.Farbe, true, true, 2.1f); bild.transform.SetPositionAndRotation(von, Quaternion.LookRotation(-blick)); bild.Lauf("Bereit"); Spiel.I.Spaeter(.35f, () => { if (bild) bild.Tat("Wirbel", .7f); }); Spiel.I.Spaeter(.65f, () => { if (!this || tot) return; Pracht.Schnitt(f, von, 3, f.Farbe * 2.2f, .35f, Random.value * 360, 340); Sprenge(von, 3, f, z, 1); }); Spiel.I.Spaeter(1.1f, () => { if (bild) { Wirkung.Rauch(von + Vector3.up, new Color(.07f, .04f, .12f, .8f), 10, .5f, 1.4f, .9f); Destroy(bild.gameObject); } }); }
        }

        // ------------------------------------------------------------ Licht und Schwarzes Feuer
        /// Für einen Augenblick ist es sehr hell.
        void Aufhellen(Faehigkeit f, float dauer) { var p = transform.position; Wirkung.Licht(p + Vector3.up * 4, new Color(1f, .95f, .82f), 150, 26, 1.1f); Wirkung.Zeichne(Zeichen.Welle, p, 8, new Color(1f, .95f, .8f) * 1.6f, .8f); var l = Hol(p, 8); foreach (var g in l) g.blendT = Mathf.Max(g.blendT, dauer / Mathf.Max(1, Mathf.Sqrt(g.schwere))); Gib(l); }
        void Mondaufgang(Vector3 p, float r, Faehigkeit f, float z)
        {
            var c = new Color(.92f, .94f, 1f); Koerper.Falle("kugel", p + Vector3.up * .5f, p + Vector3.up * 6.5f, c, 2.6f, 1.1f); Wirkung.Licht(p + Vector3.up * 6, c, 160, 28, 1.6f); Pracht.Wucht(p, r * 1.2f, Pracht.Stoff.Licht, c); Wirkung.Zeichne(Zeichen.Schein, p, r * 1.6f, c, 1.2f); Ton.Spiele("Zauber_licht", p); Spiel.I.Wackle(.4f); var l = Hol(p, r * 1.2f); foreach (var g in l) { g.blendT = Mathf.Max(g.blendT, 4 / Mathf.Max(1, Mathf.Sqrt(g.schwere))); Triff(g, f.Neben, z / Mathf.Max(.2f, f.schaden), Weg(p, g) * 3, 0); } Gib(l);
        }
        /// Kegel aus fehlendem Licht: Funken laufen auf den Helden zu, dahinter ist es schwarz.
        void Gegenlicht(Faehigkeit f, Vector3 hand, float weit, float dt, bool takt)
        {
            var c = f.Farbe; for (float q = dt * 80; q > Random.value; q--) { float t = Random.value; var o = hand + strahlR * weit * t + Random.insideUnitSphere * (.2f + f.radius * .7f * t); if (Random.value < .55f) Pracht.Teile(3, o, new Color(.02f, .015f, .03f, .9f), 1, .1f, .6f + 1.5f * t, .45f, -strahlR * 2, .4f); else if (Random.value < .5f) Pracht.Teile(7, o, c, 1, .1f, .5f + t, .4f, -strahlR * 3 + Vector3.up * .6f, .5f); else Pracht.Teile(2, o, new Color(1f, .95f, .8f), 1, .1f, .22f, .5f, -strahlR * 9, .3f); }
            Wirkung.Glut(hand, c, 1, .06f, .5f, .2f, 0); float z = f.R("frisst"); if (takt && z > 0) { int n = Zone.Loesche(transform.position + strahlR * weit * .55f, weit * .5f); if (n > 0) { strahlFrass = Mathf.Min(z * 4, strahlFrass + z * n); Spiel.I.ui.Zahl(Brust + Vector3.up, "gelöscht", c, false); } }
        }
        /// Asche fällt schon, bevor sie brennt. Prägungen: Haufen, die warten, und Gäste, die länger bleiben.
        void Schneefall(Faehigkeit f, Vector3 m)
        {
            float weit = Mathf.Max(f.streuung, 3); Spiel.I.Jeden(f.dauer + .8f, dt => { if (Random.value > dt * 60) return; var q = Random.insideUnitCircle * weit * 1.15f; Pracht.Teile(3, m + new Vector3(q.x, Random.Range(2f, 7f), q.y), new Color(.84f, .82f, .84f, .6f), 1, .3f, .22f, 1.6f, Vector3.down * 2.2f, .5f); }); float z = f.R("verlaengert"); if (z > 0) Diener.Verlaengere(this, z, m, weit + 1); int n = Mathf.RoundToInt(f.R("glutnest"));
            for (int i = 0; i < n; i++) { var k = f.Neben.Kopie(); k.art = "falle"; k.form = "glutnest"; k.anzahl = 1; k.dauer = 20; k.radius = 2.2f; k.schaden = f.schaden; k.id = f.id; var p = G.Schiebe(m + Quaternion.Euler(0, i * 360f / n, 0) * Vector3.forward * weit * .6f, .4f); Spiel.I.Spaeter(f.dauer + i * .1f, () => { if (this && !tot) Falle.Lege(this, p, k); }); }
        }
        void Strudel(Faehigkeit f, Vector3 m, float r)
        {
            float t = 0; Spiel.I.Jeden(f.dauer, dt => { t += dt; for (int i = 0; i < 3; i++) { float a = t * 5 + i * 2.094f, w = r * (1 - .75f * Mathf.Clamp01(t / f.dauer)); var q = m + new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)) * w; if (Random.value < dt * 40) { Pracht.Teile(3, q + Vector3.up * .3f, new Color(.80f, .84f, .80f, .6f), 1, .3f, 1.3f, .8f, new Vector3(-Mathf.Sin(a), .3f, Mathf.Cos(a)) * 5, .4f); Wirkung.Splitter(q, i == 0 ? new Color(.58f, .30f, .15f, 1) : f.Farbe, 2, 2.5f); } } });
            for (int i = 0; i < 7; i++) { var q = m + Quaternion.Euler(0, i * 51, 0) * Vector3.forward * r * Random.Range(.4f, .9f); Spiel.I.Spaeter(f.dauer * i / 7f, () => Koerper.Wachse("kristall", q, new Color(.92f, .90f, .82f), Random.Range(.7f, 1.4f), 1.4f, 34)); }
        }
        /// Am Ende der Linie greift eine Hand aus dem Boden zu.
        void Hand(Faehigkeit f, Vector3 p, Vector3 r, Vector3 quer, float b) { for (int i = 0; i < 5; i++) { float s = (i - 2) / 2f; var q = p + quer * s * b * .9f - r * Mathf.Abs(s) * .5f; Koerper.Wachse("dorn", q, new Color(.14f, .08f, .22f), i == 0 ? 1.3f : 2.4f - Mathf.Abs(s) * .5f, .9f, 9); } Pracht.Wucht(p, b * 1.4f, Pracht.Von(f), f.Farbe); }
    }
}
