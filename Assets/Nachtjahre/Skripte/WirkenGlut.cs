using System.Collections.Generic;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Geliehene Glut: Lanze, Basalthaut, Sprünge im Aufwind, Glutbilder und die Gestalt aus Funken. Gebunden wird hier niemand.
    public partial class Spieler
    {
        Glutschwingen schwingen; float landeT, muenzeT, zweiT, hortT, losN, hebHoch, hebVon, hebBis; static readonly Color Basalt = new(.36f, .33f, .31f, .99f), Glutrot = new(1f, .40f, .11f);
        static string Fels() => Random.Range(0, 3) switch { 0 => "fels0", 1 => "fels1", _ => "fels2" };
        static bool Glutform(Faehigkeit f) => f != null && f.form == "glutgestalt";
        public float Unversehrt => tatWundeSeit; public bool InGlut => Glutform(gestaltF);

        // ------------------------------------------------------------ Kräfte
        float GlutBonus(Gegner g, Faehigkeit f, Mal m, bool diener)
        {
            float b = 0, z; if (diener) { if (Diener.IstGlutbild(f.form)) { if (muenzeT > 0) b += R("muenze"); if (gestaltF != null) b += R("m_fuenfzigjahre"); } return b; } if ((z = SegenRegel("loslassen")) > 0) b += z * losN;
            if (f.art == "hieb" && (z = R("lanzenspitze")) > 0 && Abst(g.transform.position, transform.position) - g.radius > f.reichweite * .55f) b += z; if (f.art == "sprung" && gestaltF != null) b += R("m_ersterflug"); return b;
        }
        float Weissglut(Faehigkeit f) => gestaltF != null && f.element == "feuer" ? Mathf.Min(.9f, R("m_weissglut")) : 0;
        void GlutFolgen(Gegner g, Faehigkeit f, bool diener, bool grund)
        {
            float z; if ((z = R("ruhendeglut")) > 0 && !diener) { var m = male.Fuer(g); if (!f.nebenbei && !brandVorher && m.glutT > Time.time) { m.glutT = 0; g.brandT = Mathf.Max(g.brandT, 3); g.brandS = Mathf.Max(g.brandS, Grundschaden * z); Pracht.Teile(0, g.Brust, Glutrot, 6, .3f, .9f, .5f, Vector3.up * 1.5f, 1); } else if (g.brandT > 0) m.glutT = Time.time + 9; }
            if (grund && !diener && !f.nebenbei && zweiT <= 0 && (z = R("m_zweifeuer")) > 0 && Diener.Speit(this, g, z)) zweiT = .7f;
        }
        float GlutSchutz() { float w = 1 - Mathf.Min(.5f, R("dickehaut") * (1 - leben / maxLeben)); if (landeT > 0) w *= 1 - Mathf.Min(.6f, R("schwindelfrei")); if (R("m_geschwister") > 0 && Diener.Teilt(this)) w *= 1 - R("m_geschwister"); return w; }
        /// Mehr als einen Teil des Lebens nimmt ein einzelner Schlag nicht, solange das Gesetz gilt.
        float Deckel(float d) { float z = SegenRegel("deckel"); if (z <= 0 || d <= maxLeben * z) return d; Spiel.I.ui.Zahl(Brust + Vector3.up * .5f, "gilt nicht", new Color(1f, .88f, .55f), false); return maxLeben * z; }
        void GlutAntwort(Gegner g, bool nah)
        {
            float z; if (nah && (z = R("glutriss")) > 0 && !g.tot) { g.brandT = Mathf.Max(g.brandT, 3); g.brandS = Mathf.Max(g.brandS, Grundschaden * z); Wirkung.Funken(Brust, Glutrot * 1.4f, 7, 4); }
            if (hortT > 0 || (z = R("m_hortwaechter")) <= 0) return; hortT = 1.3f; var p = transform.position; var r = Zu(g.transform.position); Flammenstoss(Brust, r, 6.5f, .22f); var k = held.Klasse.faehigkeiten[0].Neben.Kopie(); k.element = "feuer"; k.schaden = z; var l = Hol(p + r * 3.2f, 4.2f); foreach (var e in l) if (Abseits(e.transform.position, p, p + r * 6.5f) < 1.1f + e.radius) Triff(e, k, 1, r * 3, .7f); Gib(l);
        }
        void GlutUhren(float dt)
        {
            landeT -= dt; muenzeT -= dt; zweiT -= dt; hortT -= dt; float z = Mathf.Min(.6f, R("freiwillig")); if (z > 0) { float mehr = dt * z / (1 - z); fesselT -= mehr; frostT -= mehr; langsamT -= mehr; } if (SegenRegel("loslassen") > 0) fesselT = frostT = langsamT = wankT = 0;
            if (hebBis > 0) { float u = (Time.time - hebVon) / Mathf.Max(.05f, hebBis - hebVon); var k = figur.transform.localPosition; if (u >= 1) { hebBis = 0; k.y = 0; } else k.y = hebHoch * 4 * u * (1 - u); figur.transform.localPosition = k; }
            if (gestaltF == null || !Glutform(gestaltF)) return; if (schwingen) schwingen.Weit = Mathf.MoveTowards(schwingen.Weit, laeuft || tatT > 0 ? 1 : 0, dt * 4); if (Random.value < dt * 13) Pracht.Teile(0, transform.position + new Vector3(Random.Range(-.25f, .25f), Random.Range(.2f, 1.1f), Random.Range(-.25f, .25f)), gestaltF.Farbe, 1, .05f, .5f, .45f, Vector3.up * .9f - blick * (laeuft ? 1.6f : 0), .2f); if (R("m_zweitehaut") > 0 && schild > 0) gestaltT += dt;
        }
        /// Der Körper hebt wirklich ab. Setzt sich selbst zurück.
        void Hebe(float hoch, float dauer) { if (hebBis > 0 || Time.time < hebVon + dauer + .1f) return; hebHoch = hoch; hebVon = Time.time; hebBis = Time.time + dauer; }
        void GlutLandung(Faehigkeit f, Vector3 von, Vector3 hier)
        {
            float z; if (f.nebenbei || f.IstGrund) return; if (R("schwindelfrei") > 0) landeT = 2; if ((z = R("m_fallenderfels")) > 0) { SchildPlus(maxLeben * z, maxLeben * .35f, 5); for (int i = 0; i < 5; i++) Koerper.Kreise("schuppe", transform, .85f, 1, 1.6f, i * 1.2566f, Basalt, .28f, 1.4f); }
            if ((z = R("m_feuerschweif")) > 0) { var k = f.Lache(3).Kopie(); k.element = "feuer"; k.stamm = null; k.schaden = z; k.takt = .5f; int n = Mathf.Clamp(Mathf.RoundToInt(Abst(von, hier) / 2), 1, 5); for (int i = 0; i <= n; i++) Zone.Lege(this, Vector3.Lerp(von, hier, i / (float)n), 1.35f, k, Glutrot, i % 2 == 1); }
            if ((z = R("m_hinterherfliegen")) > 0) Diener.Stuerze(this, hier, z);
        }
        void GlutErbe(string anlass) { if (anlass == "glut" && R("muenze") > 0) { muenzeT = 8; Diener.Freut(this); } }
        /// Was dich hält, lässt los. Was du hältst, auch.
        void Loslassen(Faehigkeit f)
        {
            int n = 0; if (fesselT > 0 || frostT > 0 || langsamT > 0) n += 2; fesselT = frostT = langsamT = brandT = 0; var p = transform.position; var l = Hol(p, 9); foreach (var g in l) { var m = male.Von(g); bool fest = g.fesselT > 0 || g.frostT > 0 || g.langsamT > 0 || g.wankT > 0 || m != null && m.Verflucht; if (!fest) continue; n++; g.fesselT = g.frostT = g.langsamT = 0; Koerper.Wirf("kettenglied", g.Brust, Weg(p, g) * 4 + Vector3.up * 3, Color.white, .8f, 1, 11); } Gib(l); losN = Mathf.Min(8, n);
            for (int i = 0; i < 14; i++) { var d = Rund(Vector3.zero, i, 14, 1); Koerper.Wirf("kettenglied", Brust + d * .5f, d * Random.Range(5f, 8f) + Vector3.up * Random.Range(1f, 4f), Color.white, .95f, 1.1f, 11, 600); } Wirkung.Zeichne(Zeichen.Welle, p, 6, f.Farbe, .5f); Ton.Spiele("Einschlag_erde", p, .6f); Spiel.I.Wackle(.4f);
        }
        void GlutWandel(Faehigkeit f, Vector3 p)
        {
            var c = f.Farbe; if (schwingen) schwingen.Geh(); schwingen = Glutschwingen.Baue(figur.transform, new Vector3(0, 1.32f, -.16f), Quaternion.identity, .92f, c, 9999, Glutschwingen.Haltung.Ruecken); Pracht.Wucht(p, 3, Pracht.Stoff.Feuer, c * .85f); Pracht.Teile(0, p + Vector3.up * .5f, c, 14, .7f, 1.1f, .8f, Vector3.up * 2.4f, 1.4f); for (int i = 0; i < 8; i++) Koerper.Wirf("schuppe", Brust, Rund(Vector3.zero, i, 8, 3) + Vector3.up * 3, Basalt, .28f, .9f, 11); Ton.Spiele("Einschlag_feuer", p, .7f); Spiel.I.Wackle(.3f); float z = R("m_zweitehaut"); if (z > 0) Schilde(maxLeben * z, 10);
        }
        void GlutEnde(bool ganz) { if (schwingen) { schwingen.Geh(); schwingen = null; } if (tot) return; var p = transform.position; Pracht.Teile(0, p + Vector3.up, Glutrot, 10, .6f, .9f, .7f, Vector3.up * 1.8f, 1.2f); Wirkung.Rauch(p + Vector3.up, new Color(.12f, .10f, .10f, .5f), 6, .5f, 1.4f, 1.1f); float z = R("zweiteratem"); if (ganz && z > 0) Heile(maxLeben * z); }

        // ------------------------------------------------------------ Bilder
        /// Ein kurzer, gerader Stoß aus Glut
        public static void Flammenstoss(Vector3 von, Vector3 r, float weit, float dauer) { Spiel.I.Jeden(dauer, dt => { for (float q = dt * 150; q > Random.value; q--) { float t = Random.value; Pracht.Teile(0, von + r * weit * t * .6f, Color.Lerp(new Color(1f, .60f, .20f), Glutrot, t), 1, .08f + .35f * t, .6f + .9f * t, .38f, r * weit * 1.1f, .5f); } }); Wirkung.Licht(von + r * weit * .4f, Glutrot, 18, 8, dauer + .1f); }
        bool GlutHieb(Faehigkeit f, Vector3 r, Vector3 p, Vector3 vorn, float w, float gier)
        {
            var c = f.Farbe; switch (f.form)
            {
                case "glattelanze": { var spitze = p + r * w + Vector3.up * 1.05f; Wirkung.Band(Brust + r * .5f, spitze, .16f, c * 1.1f, .16f); Pracht.Teile(0, spitze - r * .4f, c, 4, .10f, .55f, .3f, r * 5, .5f); Wirkung.Funken(spitze, c * 1.4f, 6, 5, .07f, r); return true; }
                case "glutgestalt": Pracht.Schnitt(f, p, w * 1.05f, c * 1.1f, .28f, gier, f.winkel); for (int i = -2; i <= 2; i++) Pracht.Teile(0, p + Quaternion.Euler(0, i * 22, 0) * r * w * .75f + Vector3.up * .9f, c, 2, .12f, .75f, .4f, Quaternion.Euler(0, i * 22, 0) * r * 2.5f + Vector3.up * .5f, .5f); return true;
            }
            return false;
        }
        bool GlutNova(Faehigkeit f, Vector3 p, float R)
        {
            var c = f.Farbe; switch (f.form)
            {
                case "hoehle": Pracht.Wucht(p, R, Pracht.Von(f), c); for (int k = 0; k < 2; k++) { int n = k == 0 ? 7 : 12; for (int i = 0; i < n; i++) { float a = i * 360f / n + k * 17; var q = Rund(p, 0, 1, R * (k == 0 ? .52f : .88f) + Random.Range(-.25f, .25f), a); float h = Random.Range(1.3f, 2.3f) * (k == 0 ? .75f : 1); float spaeter = k * .10f; Spiel.I.Spaeter(spaeter, () => { Koerper.Steige(Fels(), q, Quaternion.Euler(-90 + 13, a, 0), Basalt, h, 2.2f); Pracht.Teile(3, q + Vector3.up * .3f, new Color(.30f, .27f, .25f, .6f), 2, .3f, 1.3f, 1, Vector3.up * .9f, .8f); }); } } for (int i = 0; i < 6; i++) { float a = i * 60 + 11; Koerper.Steige("spalt", Rund(p, 0, 1, R * .45f, a), Quaternion.Euler(0, a, 0), Glutrot, R * .8f, 1.9f); } Wirkung.Licht(p + Vector3.up, Glutrot, 30, 11, .7f); Spiel.I.Halt(.06f); Spiel.I.Wackle(.6f); Ton.Spiele("Einschlag_erde", p); return true;
                case "fluegelschlag": Glutschwingen.Baue(Spiel.I.hallen.transform, p + Vector3.up * 1.5f - blick * .5f, Quaternion.LookRotation(blick), R * .62f, Glutrot, .62f, Glutschwingen.Haltung.Schlag); Wirkung.Zeichne(Zeichen.Welle, p, R, c * .9f, .45f); for (int i = 0; i < 22; i++) { var d = Rund(Vector3.zero, i, 22, 1, Random.Range(-6, 6)); Pracht.Teile(3, p + d * R * .3f + Vector3.up * Random.Range(.2f, 1.2f), new Color(.55f, .52f, .56f, .42f), 1, .2f, 1.2f, .7f, d * R * 1.5f, .4f); if (i % 2 == 0) Wirkung.Band(p + d * R * .4f + Vector3.up * .7f, p + d * R + Vector3.up * .5f, .07f, new Color(.72f, .70f, .84f), .24f); } Pracht.Teile(0, p + Vector3.up, Glutrot, 10, R * .4f, .7f, .6f, Vector3.up * .6f, 3); return true;
                case "dreitage": { var hin = p + Hinten * 1.8f; var d = Glutdrache.Baue(hin + Vector3.up * .6f, Vector3.up, 1.5f, new Color(1f, .44f, .16f), 1.7f); d.Falten = .1f; float t = 0; Spiel.I.Jeden(1.6f, dt => { t += dt; if (!d) return; float u = Mathf.Min(1, t * 1.7f); d.Ort = hin + Vector3.up * Mathf.Lerp(.6f, 4.6f, u * (2 - u)) - Hinten * Mathf.Max(0, u - .6f) * 1.6f; }); for (int i = 0; i < 4; i++) { int k = i; Spiel.I.Spaeter(.12f * i, () => { Wirkung.Zeichne(Zeichen.Welle, p, R * (.55f + .15f * k), c * (1 - .15f * k), .55f); Wirkung.Zeichne(Zeichen.Welle, p, R * (.4f + .15f * k), Glutrot * .6f, .5f); }); } for (int i = 0; i < 10; i++) { var q = Rund(p, i, 10, R * .8f, 18); Pracht.Teile(3, q + Vector3.up * .3f, new Color(.36f, .33f, .40f, .5f), 2, .4f, 1.4f, .9f, (q - p).normalized * 4, .6f); } Spiel.I.Wackle(.6f); Ton.Spiele("Horn", p); return true; }
                case "winde": Wirkung.Zeichne(Zeichen.Welle, p, R, c * .9f, .45f); for (int i = 0; i < 3; i++) { float a = i * 120 + 60; var q = Rund(p, 0, 1, Mathf.Min(R * .62f, 2.6f), a); Koerper.Steige("winde", q, Quaternion.Euler(0, a, 0) * Quaternion.Euler(-90, 0, 0), Color.white, 1.15f, .7f); Wirkung.Band(q + Vector3.up * .7f, p + Vector3.up * .9f, .07f, new Color(.36f, .33f, .30f), .2f); Spiel.I.Spaeter(.16f, () => { for (int k = 0; k < 5; k++) Koerper.Wirf(k < 3 ? "kettenglied" : "holz", q + Vector3.up * .8f, (q - p).normalized * Random.Range(2f, 5f) + Random.onUnitSphere * 2.5f + Vector3.up * 3, Color.white, k < 3 ? .9f : .8f, 1, 11, 500); Wirkung.Funken(q + Vector3.up * .8f, c * 1.4f, 12, 7); }); } Spiel.I.Spaeter(.16f, () => { Pracht.Wucht(p, R, Pracht.Von(f), c * .8f); Ton.Spiele("Einschlag_erde", p, .7f); }); return true;
            }
            return false;
        }
        void GlutSegen(Faehigkeit f, Vector3 p, float d, float weit)
        {
            if (f.R("loslassen") > 0) Loslassen(f); var c = f.Farbe; switch (f.form)
            {
                case "basalthaut": for (int i = 0; i < 10; i++) Koerper.Kreise("schuppe", transform, .72f, .55f + .5f * (i % 3), i % 2 == 0 ? .9f : -.7f, i * .628f, Basalt, .28f, d); for (int i = 0; i < 6; i++) Koerper.Steige("spalt", Rund(p, i, 6, .7f), Quaternion.Euler(0, i * 60, 0), Glutrot, 1.2f, 1.3f); Wirkung.Rauch(p + Vector3.up * .4f, new Color(.13f, .11f, .11f, .45f), 7, .5f, 1.3f, 1.1f); break;
                case "breiterruecken": Glutschwingen.Baue(transform, Vector3.up * 1.2f, Quaternion.LookRotation(blick), 1.35f, c.r > .9f ? c : Glutrot, 1.3f, Glutschwingen.Haltung.Dach); for (int i = 0; i < 8; i++) Koerper.Kreise("schuppe", transform, weit * .55f, .5f, .5f, i * .7854f, Basalt, .46f, d); break;
                case "urgesetz": for (int i = 0; i < 3; i++) { float a = (i - 1) * 42; var q = p + Quaternion.Euler(0, a, 0) * Hinten * 2.1f; Koerper.Steige(Fels(), q, Quaternion.Euler(-90, a, 0), Basalt, 2.5f - .4f * Mathf.Abs(i - 1), 2.4f); Schriftzug(q + Vector3.up * (1.5f - .2f * Mathf.Abs(i - 1)) - Hinten * .7f, c * 1.2f, 2); } Wirkung.Zeichne(Zeichen.Schein, p, 2.6f, c * .7f, 1.2f); Koerper.Kreise("kristall", transform, .9f, 1.8f, 1.2f, 0, c * .8f, .2f, d); Koerper.Kreise("kristall", transform, .9f, 1.8f, 1.2f, 3.1416f, c * .8f, .2f, d); break;
                case "keinseil": Wirkung.Rauch(p + Vector3.up * .5f, new Color(.09f, .07f, .12f, .6f), 9, .8f, 1.8f, 1.4f); for (int i = 0; i < 4; i++) Koerper.Kreise("kettenglied", transform, 1.1f, .5f + .35f * i, -1.4f, i * 1.57f, Color.white, .55f, d); break;
            }
        }
        bool GlutAura(Faehigkeit f, Vector3 p, float r) { if (f.form != "breiterruecken") return false; Wirkung.Zeichne(Zeichen.Schein, p, r, Glutrot * .45f, .5f); for (int i = 0; i < 5; i++) Pracht.Teile(0, Rund(p, i, 5, r * Random.Range(.7f, .95f), Random.value * 70) + Vector3.up * .1f, Glutrot, 1, .15f, .7f, .6f, Vector3.up * 1.2f, .3f); return true; }
        /// Drei Überflüge aus drei Richtungen. Wo er gerade ist, fällt es.
        void GlutRegen(Faehigkeit f, Vector3 m, float weite) { if (f.form != "dreimal") return; float je = f.dauer / 3, lang = weite * 5; for (int i = 0; i < 3; i++) { var r = Quaternion.Euler(0, i * 60 + 20, 0) * Vector3.forward; float ganz = je * 2.5f, mitte = .25f + je * (i + .5f), los = mitte - ganz * .5f; float frueh = los < 0 ? -los / ganz : 0; Spiel.I.Spaeter(Mathf.Max(.01f, los), () => { if (this && !tot) { Glutdrache.Fliege(m - r * lang * .5f, m + r * lang * .5f, 4.6f, ganz, 1.75f, f.Farbe, frueh, .45f); Ton.Spiele("Fluegel", m); } }); } }
        static void GlutOrt(Faehigkeit f, int nr, Vector3 m, float weite, ref Vector3 p) { if (f.form != "dreimal") return; int je = Mathf.Max(1, Mathf.CeilToInt(f.anzahl / 3f)), i = Mathf.Min(2, nr / je); float u = je < 2 ? .5f : (nr - i * je) / (je - 1f); var r = Quaternion.Euler(0, i * 60 + 20, 0) * Vector3.forward; p = m + r * Mathf.Lerp(-weite, weite, u) + Vector3.Cross(Vector3.up, r) * Random.Range(-.8f, .8f); }
        bool GlutFall(Faehigkeit f, Vector3 p, float t) { if (f.form != "dreimal") return false; Pracht.Teile(0, p + Vector3.up * 4, f.Farbe, 4, .25f, 1.2f, t + .1f, Vector3.down * 4 / Mathf.Max(.1f, t), .3f); return true; }
        bool GlutEinschlag(Faehigkeit f, Vector3 p, float R) { if (f.form != "dreimal") return false; var c = f.Farbe; Pracht.Wucht(p, R, Pracht.Von(f), c * .85f); Pracht.Teile(0, p + Vector3.up * .2f, c, 7, R * .45f, 1.4f, .7f, Vector3.up * 2, .9f); Wirkung.Rauch(p + Vector3.up * .5f, new Color(.13f, .11f, .10f, .45f), 2, R * .3f, 1.8f, 1.3f); Rundum(p, R, f, 1); Wirkung.Licht(p + Vector3.up, c, 18, 7, .22f); Ton.Spiele("Einschlag_feuer", p, .5f); return true; }
        void GlutStrahl(Faehigkeit f, Vector3 hand, float weit, float dt, bool takt)
        {
            if (f.form != "glutstoss") return; for (float q = dt * 95; q > Random.value; q--) { float t = Random.value; Pracht.Teile(0, hand + strahlR * weit * t * .75f, Color.Lerp(new Color(1f, .58f, .20f), Glutrot * .9f, t), 1, .06f + f.radius * .34f * t, .55f + 1.0f * t, .34f, strahlR * weit * 1.3f, .35f); } for (int i = 0; i < 2; i++) if (Random.value < dt * 40) { float a = Time.time * 16 + i * 3.14f, t = Random.value; var quer = Vector3.Cross(Vector3.up, strahlR); Wirkung.Glut(hand + strahlR * weit * t + (quer * Mathf.Cos(a + t * 9) + Vector3.up * Mathf.Sin(a + t * 9)) * (.2f + f.radius * .5f * t), new Color(1f, .66f, .28f), 1, .02f, .4f, .4f, .2f); } if (Random.value < dt * 8) Wirkung.Rauch(hand + strahlR * weit * .9f, new Color(.13f, .11f, .10f, .4f), 1, .4f, 1.6f, 1.1f); if (takt) Wirkung.Licht(hand + strahlR * weit * .45f, f.Farbe, 20, 9, .2f);
        }
        bool GlutWirbel(Faehigkeit f, Vector3 p, float R, float dt, bool takt)
        {
            if (f.form != "dreischatten") return false; if (f.dauer - wirbelT < dt * 1.5f) for (int i = 0; i < 3; i++) Glutdrache.Kreise(transform, R * .72f, 2.5f + .5f * i, 4.2f, i * 2.094f, f.dauer + .5f, 1.05f, Glutrot); if (Random.value < dt * 40) { float a = Random.value * 6.283f; var o = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)); Pracht.Teile(3, p + o * R * Random.Range(.5f, 1) + Vector3.up * .3f, new Color(.42f, .39f, .45f, .4f), 1, .2f, 1.3f, .7f, new Vector3(-o.z, .12f, o.x) * 8, .3f); } if (takt) { for (int i = 0; i < 3; i++) { float a = Time.time * 4.2f + i * 2.094f; Pracht.Teile(0, p + new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)) * R * .8f + Vector3.up * .5f, Glutrot, 3, .35f, .9f, .5f, Vector3.up, .8f); } Wirkung.Zeichne(Zeichen.Welle, p, R, f.Farbe * .6f, .35f); } return true;
        }
        bool GlutSprung(Faehigkeit f, Vector3 r, float dt)
        {
            if (f.form is not ("aufwind" or "gratsturz")) return false; bool sturz = f.form == "gratsturz"; Hebe(sturz ? 3.4f : 2.1f, Tatdauer(f)); var p = figur.transform.position; if (Random.value < dt * 50) Pracht.Teile(sturz ? 0 : 3, p + Vector3.up * .6f, sturz ? Glutrot : new Color(.62f, .60f, .68f, .4f), 1, .25f, sturz ? .8f : 1.2f, .55f, -r * 2 + Vector3.down * (sturz ? 0 : 1.5f), .4f); if (!sturz && Random.value < dt * 30) { float a = Time.time * 20; var o = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)) * .8f; Wirkung.Band(p + o, p + Quaternion.Euler(0, 70, 0) * o + Vector3.up * .5f, .06f, f.Farbe, .22f); } return true;
        }
        void GlutLandebild(Faehigkeit f, Vector3 p, Vector3 r, float R)
        {
            switch (f.form)
            {
                case "aufwind": Pracht.Teile(3, p + Vector3.up * .2f, new Color(.52f, .49f, .50f, .5f), 8, R * .4f, 1.3f, .8f, Vector3.up * .5f, 2.4f); Pracht.Teile(0, p + Vector3.up * .3f, Glutrot, 4, .5f, .6f, .5f, Vector3.up, 1.4f); break;
                case "gratsturz": for (int i = 0; i < 6; i++) { float a = i * 60 + Random.Range(-12, 12); Koerper.Steige("spalt", Rund(p, 0, 1, R * .5f, a), Quaternion.Euler(0, a, 0), Glutrot, R * .9f, 1.8f); if (i % 2 == 0) Koerper.Steige(Fels(), Rund(p, 0, 1, R * .85f, a + 30), Quaternion.Euler(-90 + 26, a + 30, 0), Basalt, Random.Range(.7f, 1.1f), 1.7f); } Pracht.Teile(0, p + Vector3.up * .3f, f.Farbe, 12, R * .45f, 1.3f, .7f, Vector3.up * 2.4f, 1.4f); Spiel.I.Halt(.05f); Ton.Spiele("Einschlag_feuer", p, .7f); break;
            }
        }
        void GlutZone(Faehigkeit f, Vector3 p, float r, float dauer) { if (f.form != "unterfluegel") return; var o = p + Hinten * r * .78f; Glutschwingen.Baue(Spiel.I.hallen.transform, o + Vector3.up * .35f, Quaternion.LookRotation(-Hinten), r * .80f, Glutrot, dauer, Glutschwingen.Haltung.Dach); for (int i = 0; i < 5; i++) Koerper.Steige(Fels(), o + Quaternion.Euler(0, (i - 2) * 38, 0) * Hinten * .5f, Quaternion.Euler(-90 + Random.Range(-10, 10), i * 60, 0), Basalt, Random.Range(.5f, 1f), dauer); Wirkung.Licht(p + Vector3.up * 2, Glutrot, 22, r * 2.4f, Mathf.Min(3, dauer)); }
    }
}
