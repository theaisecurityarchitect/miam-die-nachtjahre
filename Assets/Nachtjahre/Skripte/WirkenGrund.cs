using System.Collections.Generic;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Was unter dem Boden liegt: warme Risse, Quellen, die Trommel, stehende Pfähle und ein Schlaf, der nicht von einem selbst kommt.
    public partial class Spieler
    {
        int aderNr, taktTreffer, schlummerNr; float taktFreiT, wetterT, dampfT, eisgangT, sohleT, klopfT, trommelT, fellT, brunnenT; bool taktfrei; Faehigkeit klopfF; static readonly Color Aderrot = new(1f, .42f, .11f), Quellblau = new(.17f, .46f, .56f), Erdstaub = new(.34f, .28f, .22f, .5f), Schlafdunst = new(.17f, .15f, .25f, .42f), Moosgruen = new(.27f, .31f, .19f, .99f);
        static bool Schlaeft(Mal m) => m != null && m.schlafT > Time.time;

        // ------------------------------------------------------------ Kräfte
        /// Wer schläft, tut nichts, bis ihn ein Schlag weckt. Danach bleibt er eine Weile wach. Große schlafen kürzer.
        void Einschlaefern(Gegner g, Faehigkeit f, float z)
        {
            if (!g || g.tot) return; var m = male.Fuer(g); if (m.schlafT > Time.time || m.wachT > Time.time) return; float t = z / Mathf.Max(1, Mathf.Sqrt(g.schwere)) * (g is Endgegner ? .5f : 1); m.schlafT = Time.time + t; m.wachT = m.schlafT + 3.5f; g.wankT = Mathf.Max(g.wankT, t); g.fesselT = Mathf.Max(g.fesselT, t); Wirkung.Rauch(g.Brust + Vector3.up * .5f, Schlafdunst, 3, .2f, .9f, 1.4f); Wirkung.Zeichne(Zeichen.Welle, g.transform.position, .8f + g.radius, new Color(.40f, .34f, .56f), 1); float b = R("m_fieber"); if (b > 0) { g.brandT = Mathf.Max(g.brandT, t + 1); g.brandS = Mathf.Max(g.brandS, Grundschaden * b); }
        }
        float GrundBonus(Gegner g, Faehigkeit f, Mal m, bool diener) => !diener && !f.nebenbei && f.R("schlaf") <= 0 && Schlaeft(m) ? .3f : 0;
        void GrundFolgen(Gegner g, Faehigkeit f, bool diener, bool grund)
        {
            float z, je = 1 / Mathf.Max(.25f, f.schaden); var p = g.transform.position; var m = male.Von(g);
            if (Schlaeft(m) && f.R("schlaf") <= 0 && !diener && !f.nebenbei && !(f.element == "feuer" && R("m_fieber") > 0)) { m.schlafT = 0; g.wankT = Mathf.Min(g.wankT, .3f); g.fesselT = Mathf.Min(g.fesselT, .3f); } if ((z = f.R("schlaf")) > 0) Einschlaefern(g, f, z);
            if ((z = R("moor")) > 0 && g.frostT > 0 && !g.tot) g.langsamT = Mathf.Max(g.langsamT, z);
            if ((z = R("gespanntesfell")) > 0 && fellT <= 0 && !f.nebenbei && g.schockT > 0 && Random.value < z) { fellT = .25f; var l = Hol(p, 5); foreach (var x in l) if (x != g && x.schockT <= 0) { x.Zustand("sturm", 1, Grundschaden * .5f); Wirkung.Zickzack(g.Brust, x.Brust, .10f, new Color(.62f, .58f, .86f), .2f); break; } Gib(l); }
            if (diener || f.nebenbei) return; bool dampf = f.element == "feuer" && frostVorher || f.element == "eis" && brandVorher;
            if (dampf && dampfT <= 0 && (z = R("m_heissequelle")) > 0) { dampfT = .8f; Heile(maxLeben * z); Dampf(p, 2.4f, 9); var l = Hol(p, 3); foreach (var x in l) x.blendT = Mathf.Max(x.blendT, 1.6f / Mathf.Max(1, Mathf.Sqrt(x.schwere))); Gib(l); }
            if (f.element == "sturm") { if (brandVorher && wetterT <= 0 && (z = R("m_schlagwetter")) > 0) { wetterT = .45f; Glutbahn.Lege("ader" + Random.Range(0, 2), p, Random.insideUnitSphere, 2.6f, .6f, Aderrot, .12f, 1.3f); var k = f.Neben.Kopie(); k.element = "feuer"; Sprenge(p, 2.4f, k, z * je); } if (frostVorher && eisgangT <= 0 && (z = R("m_eisgang")) > 0) { eisgangT = .45f; g.frostT = 0; for (int i = 0; i < 6; i++) Koerper.Wirf("kristall", g.Brust, Random.onUnitSphere * 4 + Vector3.up * 2, new Color(.40f, .64f, .74f), .34f, .7f); var k = f.Neben.Kopie(); k.element = "eis"; Sprenge(p, 2.4f, k, z * je); } if (trommelT <= 0 && (z = R("m_neunstimmig")) > 0) { trommelT = .8f; Diener.Trommle(this, f, z * je); } }
            if (!grund) return; if (Time.time - taktFreiT > 1.6f) taktTreffer = 0; if (Time.time - taktFreiT > .1f) { taktFreiT = Time.time; if ((z = R("fremdertakt")) > 0 && ++taktTreffer >= 10 - 2 * Mathf.RoundToInt(z)) { taktTreffer = 0; taktfrei = true; Wirkung.Zeichne(Zeichen.Welle, transform.position, 1.6f, new Color(.55f, .50f, .74f), .4f, 0, 0, 0, transform); } if ((z = R("m_herzschlag")) > 0 && ++schlummerNr % 3 == 0) Einschlaefern(g, f, z); }
        }
        Faehigkeit GrundEinsatz(Faehigkeit f, Vector3 ort, bool grund)
        {
            if (grund) return f; taktfrei = false; float z = R("dritteader"); if (z > 0 && f.element == "feuer" && ++aderNr % 3 == 0) { if (Wiederholbar(f)) Wiederhole(f, ort, z, .6f); else { var q = Reichweite(ort, Mathf.Max(4, f.reichweite)); Spiel.I.Spaeter(.6f, () => { if (this && !tot) Sprenge(q, 3, f, z / Mathf.Max(.25f, f.schaden)); }); } } return f;
        }
        float GrundSchutz(Gegner g) { float w = 1, z; if (g && (z = R("leichterschlaf")) > 0 && Vector3.Angle(blick, Zu(g.transform.position)) > 110) w *= 1 - Mathf.Min(.6f, z); if ((z = R("m_waechter")) > 0 && Diener.Pfaehle(this) > 0) w *= 1 - Mathf.Min(.5f, stehT > .3f ? z * 2 : z); return w; }
        float Brunnen() => 1 + R("tieferbrunnen") * (1 - leben / Mathf.Max(1, maxLeben));
        float Sohlen => sohleT > 0 ? R("heissesohlen") : 0;
        void GrundUhren(float dt)
        {
            wetterT -= dt; dampfT -= dt; eisgangT -= dt; sohleT -= dt; trommelT -= dt; fellT -= dt; float z; if ((z = R("m_uferpfahl")) > 0 && leben < maxLeben && Diener.Pfaehle(this) > 0) { leben = Mathf.Min(maxLeben, leben + maxLeben * z * dt); if (Random.value < dt * 5) Pracht.Teile(5, transform.position + Vector3.up * .2f, new Color(.46f, .68f, .74f), 1, .5f, .11f, .8f, Vector3.up * 1.6f, .2f); }
            if ((z = R("m_brunnenschacht")) > 0 && (brunnenT -= dt) <= 0) { brunnenT = 1; int n = 0; for (int i = 0; i < male.Liste.Count && n < 4; i++) { var m = male.Liste[i]; if (!Schlaeft(m) || !m.g || m.g.frostT <= 0) continue; n++; Wirkung.Band(m.g.Brust, Brust, .07f, new Color(.32f, .55f, .66f), .4f); } if (n > 0) Heile(maxLeben * z * n, true); }
            z = Mathf.Max(SegenRegel("horcht"), R("klopfen") > 0 ? 6 + R("klopfen") : 0); if (z <= 0 || (klopfT -= dt) > 0) return; klopfT = 2.4f; var p = transform.position; int zahl = 0; Wirkung.Zeichne(Zeichen.Welle, p, 2.2f, new Color(.42f, .37f, .52f), .9f); var alle = Gegner.Alle; for (int i = 0; i < alle.Count && zahl < 14; i++) { var g = alle[i]; if (g.tot || g.friedlich) continue; float d = Abst(g.transform.position, p); if (d > z || d < 4) continue; zahl++; Spiel.I.Spaeter(d * .03f, () => { if (!g || g.tot) return; var o = g.transform.position; for (int k = 0; k < 2; k++) Wirkung.Zeichne(Zeichen.Welle, o, .6f + g.radius + .5f * k, new Color(.70f, .50f, .30f), 1 + .3f * k); Wirkung.Band(o + Vector3.up * 2.1f, o + Vector3.up * 2.7f, .16f, new Color(.80f, .55f, .28f), 1.1f); }); }
        }
        /// Ein Pfahl öffnet den Boden unter dem, der ihm zu nahe kommt.
        public void Feuerstelle(Vector3 p) { float z = R("m_feuerstelle"); if (z <= 0) return; var l = Hol(p, 3); if (l.Count > 0) { var k = held.Klasse.faehigkeiten[0].Neben.Kopie(); k.element = "feuer"; float je = z / Mathf.Max(.25f, k.schaden); for (int i = 0; i < l.Count; i++) { var o = l[i].transform.position; if (i < 3) Glutbahn.Lege("ader" + i % 2, p + Weg(p, l[i]) * .3f, o - p, Mathf.Max(1.4f, Abst(o, p) + .6f), .5f, Aderrot, .15f, 1.1f); Triff(l[i], k, je, Vector3.zero, .8f); } } Gib(l); }

        // ------------------------------------------------------------ Bilder
        static void Dampf(Vector3 p, float r, int n) { for (int i = 0; i < n; i++) Wirkung.Rauch(Rund(p, i, n, r * Random.Range(.2f, .8f)) + Vector3.up * .3f, new Color(.56f, .60f, .62f, .30f), 1, .3f, 1.9f, 1.6f); Pracht.Teile(5, p + Vector3.up * .2f, new Color(.50f, .66f, .72f), n, r * .4f, .13f, .7f, Vector3.up * 2.6f, 1.2f); }
        static void Staub(Vector3 p, float r, int n, float hoch = .8f) => Pracht.Teile(3, p + Vector3.up * .15f, Erdstaub, n, r * .5f, 1.3f, 1, Vector3.up * hoch, 1.3f);
        /// Steinchen hüpfen, wenn die Trommel geht.
        static void Huepfe(Vector3 p, float r, int n) { for (int i = 0; i < n; i++) Koerper.Wirf("stein", Rund(p, i, n, r * Random.Range(.4f, 1), Random.value * 40) + Vector3.up * .08f, Vector3.up * Random.Range(1.8f, 3.2f), Color.white, Random.Range(.08f, .17f), .7f, 10, 300); }
        static void Trommel(Vector3 p, Vector3 schau, float gross, float dauer) { var q = Steht(schau) * Quaternion.Euler(-12, 0, 0); Koerper.Steige("trommel", p, q, Color.white, gross, dauer, .26f); Koerper.Steige("trommelfell", p, q, Color.white, gross, dauer, .26f); }
        static void Schlegel(Vector3 p, float gross, float t = .12f) => Koerper.Falle("schlegel", p + new Vector3(.3f, 1.3f, .2f) * gross, p, Color.white, gross, t);
        void Felskranz(Vector3 p, float r, int n, float gross, float dauer, float kipp) { for (int i = 0; i < n; i++) { float a = i * 360f / n + Random.Range(-10f, 10f); Koerper.Steige(Fels(), Rund(p, 0, 1, r, a), Quaternion.Euler(0, a, 0) * Quaternion.Euler(-90 + kipp, 0, 0) * Quaternion.Euler(0, 0, Random.value * 360), new Color(.33f, .28f, .25f, .99f), gross * Random.Range(.75f, 1.25f), dauer); } }

        bool GrundHieb(Faehigkeit f, Vector3 r, Vector3 p, Vector3 vorn, float w, float gier)
        {
            if (f.form != "trommelschlag") return false; var c = f.Farbe; Pracht.Schnitt(f, p, w, c * .75f, .24f, gier, f.winkel); Schwinge("schlegel", r, w, .22f, 1.9f, Color.white); for (int i = 0; i < 2; i++) { int k = i; Spiel.I.Spaeter(.05f + .07f * i, () => Wirkung.Zeichne(Zeichen.Welle, vorn, .7f + .5f * k, c * (.65f - .2f * k), .32f)); } Huepfe(vorn, .6f, 3); Pracht.Teile(3, vorn + Vector3.up * .1f, Erdstaub, 2, .3f, .8f, .6f, Vector3.up * .5f, .6f); return true;
        }
        bool GrundNova(Faehigkeit f, Vector3 p, float R)
        {
            var c = f.Farbe; switch (f.form)
            {
                case "kruste": for (int i = 0; i < 6; i++) { float a = i * 60 + Random.Range(-14f, 14f); Glutbahn.Lege("ader" + i % 2, Rund(p, 0, 1, .4f, a), Rund(Vector3.zero, 0, 1, 1, a), R * Random.Range(.85f, 1.05f), 1.05f, Aderrot, .22f, 2.4f, .03f * (i % 3)); } Felskranz(p, R * .78f, 9, .75f, 1.7f, 24); Staub(p, R, 12); Pracht.Teile(0, p + Vector3.up * .2f, Aderrot * .8f, 9, R * .5f, .8f, .7f, Vector3.up * 1.6f, 1); Wirkung.Licht(p + Vector3.up, Aderrot, 20, 9, .6f); Ton.Spiele("Einschlag_erde", p); return true;
                case "hochwasser": Wirkung.Zeichne(Zeichen.Welle, p, R, Quellblau, .6f); for (int i = 0; i < 12; i++) { var d = Rund(Vector3.zero, i, 12, 1); Koerper.Wirf("woge", p + d * 1.2f, d * R * 1.45f, i % 3 == 0 ? new Color(.30f, .36f, .33f) : Quellblau, .8f, .62f, 0, 0); if (i % 3 == 0) Koerper.Wirf("planke", p + d * 1.5f + Vector3.up * .3f, d * R + Vector3.up * 1.5f, Color.white, .55f, .8f, 5, 200); if (i % 2 == 0) Gischt(p + d * R * .65f, 1, 4); } for (int i = 0; i < 4; i++) Glutbahn.Lege("ader" + i % 2, p, Rund(Vector3.zero, i, 4, 1, 25), R * .9f, 1, Quellblau, .25f, 2.6f); Spiel.I.Wackle(.3f); return true;
                case "grollen": { var o = Platzneben(p + blick * 1.3f, 1.25f); Trommel(o, -blick, 1.45f, 1.5f); for (int i = 0; i < 3; i++) { int k = i; Schlegel(o + Vector3.up * .75f, 1.5f, .10f + .16f * i); Spiel.I.Spaeter(.10f + .16f * i, () => { if (!this || tot) return; Wirkung.Zeichne(Zeichen.Welle, p, R * (.6f + .2f * k), c * (.8f - .12f * k), .55f); Huepfe(p, R * (.4f + .25f * k), 7); Ton.Spiele("Einschlag_erde", p, .5f); Spiel.I.Wackle(.18f); }); } for (int i = 0; i < 12; i++) { var d = Rund(Vector3.zero, i, 12, 1); Pracht.Teile(3, p + d * R * .35f + Vector3.up * .15f, Erdstaub, 1, .2f, 1.4f, .9f, d * R * .9f, .4f); } return true; }
            }
            return false;
        }
        bool GrundSegen(Faehigkeit f, Vector3 p, float d, float weit)
        {
            switch (f.form)
            {
                case "sickerwasser": for (int i = 0; i < 5; i++) Glutbahn.Lege("ader" + i % 2, Rund(p, i, 5, 2.1f), -Rund(Vector3.zero, i, 5, 1), 1.9f, .5f, Quellblau, .4f, 2.4f); Spiel.I.Jeden(1.2f, dt => { if (!this || tot) return; for (float n = dt * 34; n > Random.value; n--) Pracht.Teile(5, transform.position + new Vector3(Random.Range(-.5f, .5f), .1f, Random.Range(-.5f, .5f)), new Color(.42f, .66f, .74f), 1, .1f, .12f, .8f, Vector3.up * 2.3f, .15f); }); return true;
                case "ohramboden": klopfT = .35f; for (int i = 0; i < 4; i++) { int k = i; Spiel.I.Spaeter(.16f * i, () => { if (this && !tot) Wirkung.Zeichne(Zeichen.Welle, transform.position, 1.2f + 1.5f * k, new Color(.46f, .38f, .54f) * (1 - .15f * k), .9f); }); } Staub(p, 1, 5, .3f); return true;
                case "pfahlkreis": Pfahlkreis(weit * .82f, d); return true;
            }
            return false;
        }
        /// Vier Pfähle gehen mit, aber nie, solange man hinsieht: Wer zu weit zurückbleibt, versinkt und steht dort wieder auf, wo er hingehört.
        void Pfahlkreis(float r, float dauer)
        {
            var o = new GameObject("Pfahlkreis").transform; o.SetParent(Spiel.I.hallen.transform, false); var pf = new Transform[4]; var hier = new Vector3[4]; var hoch = new float[4]; var weg = new bool[4]; Vector3 Soll(int i) => Rund(transform.position, i, 4, r, 45); for (int i = 0; i < 4; i++) { hier[i] = Soll(i); pf[i] = Koerper.Stelle(o, "pfahl", hier[i] + Vector3.down * 2.5f, Quaternion.LookRotation(transform.position - hier[i]) * Quaternion.Euler(-90, 0, 0), .84f, Koerper.Matte(.42f - .04f * i, .31f - .02f * i, .22f)); } float t = 0;
            Spiel.I.Jeden(dauer, dt => { t += dt; if (!this || !o) return; for (int i = 0; i < 4; i++) { var s = Soll(i); if (!weg[i] && Abst(hier[i], s) > 1.5f) weg[i] = true; hoch[i] = Mathf.MoveTowards(hoch[i], weg[i] || dauer - t < .4f || tot ? 0 : 1, dt * 5); if (weg[i] && hoch[i] <= 0) { weg[i] = false; hier[i] = s; pf[i].rotation = Quaternion.LookRotation(transform.position - s) * Quaternion.Euler(-90, 0, 0); Staub(s, .6f, 2, .4f); } pf[i].position = hier[i] + Vector3.down * 1.9f * (1 - hoch[i]); } }); Spiel.I.Spaeter(dauer + .02f, () => { if (o) Destroy(o.gameObject); });
        }
        bool GrundAura(Faehigkeit f, Vector3 p, float r) { if (f.form != "pfahlkreis") return false; var c = f.Farbe; Wirkung.Zeichne(Zeichen.Welle, p, r, c * .55f, .5f); for (int i = 0; i < 4; i++) { var a = Rund(p, i, 4, r * .82f, 45); Wirkung.Band(a + Vector3.up * .15f, Rund(p, i + 1, 4, r * .82f, 45) + Vector3.up * .15f, .07f, new Color(.62f, .40f, .20f), .35f); Huepfe(a, .5f, 1); } return true; }
        void GrundRegen(Faehigkeit f, Vector3 m, float weit) { if (f.form != "geliehenergrund") return; for (int i = 0; i < 6; i++) Glutbahn.Lege("ader" + i % 2, m, Rund(Vector3.zero, i, 6, 1, 15), weit + 1.5f, 1, new Color(.62f, .46f, .24f), f.dauer * .6f, f.dauer + 1.2f); Staub(m, weit, 14, .4f); }
        bool GrundFall(Faehigkeit f, Vector3 p, float t) { if (f.form != "geliehenergrund") return false; Pracht.Teile(3, p + Vector3.up * .1f, Erdstaub, 3, .7f, .9f, t + .3f, Vector3.up * .3f, .3f); Huepfe(p, .8f, 3); return true; }
        bool GrundEinschlag(Faehigkeit f, Vector3 p, float R)
        {
            if (f.form != "geliehenergrund") return false; Koerper.Steige("huegel", p, Quaternion.Euler(0, Random.value * 360, 0) * Quaternion.Euler(-90, 0, 0), Moosgruen, R * .9f, 1.3f, .05f); for (int i = 0; i < 3; i++) Koerper.Steige(Fels(), Rund(p, i, 3, R * .62f, Random.value * 60), Quaternion.Euler(-90 + Random.Range(-24, 24), Random.value * 360, 0), new Color(.36f, .31f, .26f, .99f), R * Random.Range(.40f, .62f), 1.25f); Koerper.Wachse("dorn", p, new Color(.34f, .30f, .18f), R * .8f, 1.2f, 30); Staub(p, R, 5); Huepfe(p, R, 5); Pracht.Teile(4, p + Vector3.up * .5f, f.Farbe * .8f, 4, R * .4f, .7f, 1, Vector3.up * 1.2f, .7f); Rundum(p, R, f, 1.2f); Spiel.I.Wackle(.22f); Ton.Spiele("Einschlag_erde", p, .55f); return true;
        }
        void GrundLinie(Faehigkeit f, Vector3 von, Vector3 r, float weit, float schnell)
        {
            float t = weit / schnell, b = Weite(f); switch (f.form)
            {
                case "glutader": Glutbahn.Lege("ader" + Random.Range(0, 2), von + r * .5f, r, weit, b * 1.35f, Aderrot, t, 3.2f); Schlegel(von + r * .8f + Vector3.up * .1f, 1.6f, .10f); break;
                case "flussbett": Glutbahn.Lege("rinne" + Random.Range(0, 3), von + r * .4f, r, weit, b * 2.1f, Quellblau, t, 5.2f); for (int i = -1; i <= 1; i++) Koerper.Wirf("woge", von + r * (.6f - .5f * Mathf.Abs(i)) + Vector3.Cross(Vector3.up, r) * i * b * .75f, r * schnell, i == 0 ? Quellblau : new Color(.24f, .42f, .44f), b * (i == 0 ? .55f : .40f), t + .1f, 0, 0); break;
            }
        }
        bool GrundStrecke(Faehigkeit f, Vector3 p, Vector3 r, Vector3 quer, float b, int nr)
        {
            switch (f.form)
            {
                case "glutader": Pracht.Teile(0, p + quer * Random.Range(-.4f, .4f) * b, Aderrot * .85f, 2, .25f, .75f, .55f, Vector3.up * 2.4f, .5f); if (nr % 2 == 0) { Pracht.Teile(3, p + quer * Random.Range(-1f, 1f) * b, Erdstaub, 1, .3f, 1.1f, .9f, Vector3.up, .8f); int k = nr % 4 == 0 ? 1 : -1; Koerper.Steige(Fels(), p + quer * k * b * .95f, Quaternion.LookRotation(quer * k) * Quaternion.Euler(-62, 0, 0), new Color(.31f, .26f, .23f, .99f), Random.Range(.35f, .6f), 1.6f); } if (nr % 4 == 0) { Wirkung.Licht(p + Vector3.up * .7f, Aderrot, 12, 6, .5f); Ton.Spiele("Einschlag_feuer", p, .3f); } return true;
                case "flussbett": foreach (int k in new[] { -1, 1 }) { Pracht.Teile(5, p + quer * k * b * .7f + Vector3.up * .2f, new Color(.46f, .66f, .72f), 2, .3f, .15f, .7f, r * 2 + Vector3.up * 2.6f, 1.1f); Pracht.Teile(3, p + quer * k * b + Vector3.up * .1f, Erdstaub, 1, .3f, 1.2f, .9f, quer * k, .5f); if (nr % 2 == 0) Koerper.Steige(Fels(), p + quer * k * b * 1.1f, Quaternion.LookRotation(quer * k) * Quaternion.Euler(-70, 0, 0), new Color(.31f, .30f, .28f, .99f), Random.Range(.5f, .9f), 3); } if (nr % 3 == 0) { Spiel.I.Wackle(.12f); Ton.Spiele("Einschlag_eis", p, .35f); } return true;
            }
            return false;
        }
        bool GrundGlied(Faehigkeit f, Vector3 von, Vector3 p, Gegner g, int nr)
        {
            if (f.form != "neunstimmen") return false; if (nr == 1) for (int i = 0; i < 9; i++) { var o = transform.position + Quaternion.Euler(0, (i - 4) * 24, 0) * -blick * 2.4f; Trommel(o, transform.position - o, .75f + .07f * i, 2.4f); } var c = Color.HSVToRGB((.56f + nr * .061f) % 1, .42f, .72f); Wirkung.Zickzack(von, p, .15f, c, .35f); var b = g.transform.position; for (int i = 0; i < 2; i++) Wirkung.Zeichne(Zeichen.Welle, b, 1 + g.radius + .5f * i, c * (.9f - .25f * i), .45f); Schlegel(p + Vector3.up * .3f, 2.1f, .09f); Huepfe(b, 1.1f, 4); Pracht.Treffer(p, Pracht.Stoff.Sturm, c, .8f); Spiel.I.Wackle(.12f); Ton.Spiele("Einschlag_erde", b, .5f); return true;
        }
        bool GrundWirbel(Faehigkeit f, Vector3 p, float R, float dt, bool takt)
        {
            if (f.form != "trommelwirbel") return false; if (f.dauer - wirbelT < dt * 1.5f) for (int i = 0; i < 5; i++) { var o = Rund(p, i, 5, Mathf.Max(1.5f, R * .5f)); Trommel(o, p - o, .95f, f.dauer + .3f); } if (Random.value < dt * 30) { float a = Random.value * 6.283f; var o = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)); Pracht.Teile(3, p + o * R * Random.Range(.5f, 1) + Vector3.up * .1f, Erdstaub, 1, .2f, 1.1f, .7f, new Vector3(-o.z, .3f, o.x) * 2, .4f); } if (!takt) return true; Wirkung.Zeichne(Zeichen.Welle, p, R, f.Farbe * .5f, .34f); Schlegel(Rund(p, Random.Range(0, 5), 5, Mathf.Max(1.5f, R * .5f)) + Vector3.up * .5f, 1.3f, .08f); Huepfe(p, R * .8f, 4); return true;
        }
        bool GrundFluch(Faehigkeit f, Vector3 p, float R)
        {
            switch (f.form)
            {
                case "versiegt": for (int i = 0; i < 7; i++) Koerper.Steige("spalt", Rund(p, i, 7, R * (i % 2 == 0 ? .35f : .7f)), Quaternion.Euler(0, Random.value * 360, 0), new Color(.17f, .11f, .06f), R * .75f, 2.2f); Staub(p, R, 12, .4f); for (int i = 0; i < 16; i++) { var q = Rund(p, i, 16, R * Random.Range(.4f, 1)) + Vector3.up * Random.Range(.7f, 1.7f); Pracht.Teile(5, q, new Color(.38f, .60f, .68f), 1, .1f, .14f, .7f, (p - q) * .7f + Vector3.down * 1.5f, .2f); } return true;
                case "gaehnen": for (int i = 0; i < 3; i++) { int k = i; Spiel.I.Spaeter(.2f * i, () => Wirkung.Zeichne(Zeichen.Welle, p, R * (1 - .27f * k), new Color(.33f, .27f, .46f), 1)); } for (int i = 0; i < 9; i++) Wirkung.Rauch(Rund(p, i, 9, R * Random.Range(.3f, .9f)) + Vector3.up * .5f, Schlafdunst, 1, .3f, 2, 2.2f); return true;
            }
            return false;
        }
        void GrundZone(Faehigkeit f, Vector3 p, float r, float dauer)
        {
            switch (f.form)
            {
                case "glutkessel":
                    {
                        var o = Platzneben(p, 2.6f); float w = 1.55f; Felskranz(o, w, 11, .95f, dauer, 20); Koerper.Steige("glutbett", o, Quaternion.Euler(-90, Random.value * 360, 0), Aderrot, w * 3.7f, dauer, .02f); for (int i = 0; i < 6; i++) { var d = Rund(Vector3.zero, i, 6, 1, 20); Glutbahn.Lege("ader" + i % 2, o + d * w * .9f, d, Mathf.Max(1.5f, r * 1.05f - w), 1.05f, Aderrot, .7f, dauer + .4f, .15f); } float t = .3f; Wirkung.Licht(o + Vector3.up * 1.5f, Aderrot, 24, 11, Mathf.Min(4, dauer)); Spiel.I.Wackle(.6f); Ton.Spiele("Einschlag_erde", o);
                        Spiel.I.Jeden(dauer, dt => { if (Random.value < dt * 12) Pracht.Teile(0, o + Vector3.up * .3f, Aderrot * .8f, 1, w * .5f, .9f, .7f, Vector3.up * 1.7f, .5f); if (Random.value < dt * 6) Wirkung.Rauch(o + Vector3.up * 1.2f, new Color(.12f, .10f, .10f, .5f), 1, .5f, 2.1f, 2.1f); if ((t -= dt) > 0) return; t = .75f; var q = Random.insideUnitCircle.normalized * r * Random.Range(.5f, .95f); Koerper.Wirf("glut", o + Vector3.up * .8f, new Vector3(q.x, 7.4f, q.y) * .8f, Aderrot, .30f, 1.25f, 9.8f, 300); Pracht.Teile(5, o + Vector3.up * .6f, Aderrot, 6, .4f, .15f, .8f, Vector3.up * 4, 1.6f); }); break;
                    }
                case "schwererschlaf":
                    {
                        var o = Platzneben(p + Hinten * r * .5f, 2.4f); var b = Koerper.Stelle(Spiel.I.hallen.transform, "huegel", o, Quaternion.LookRotation(Hinten) * Quaternion.Euler(-90, 0, 0), .01f, Moosgruen); var stein = new Transform[4]; for (int i = 0; i < 4; i++) stein[i] = Koerper.Stelle(b, Fels(), new Vector3(-.55f + .36f * i, .08f * (i % 2 == 0 ? 1 : -1), .26f - .05f * Mathf.Abs(i - 1.5f)), Quaternion.Euler(10 - 8 * i, 14 * (i - 1.5f), i * 80), .22f + .04f * (i % 2), new Color(.38f, .36f, .33f, .99f)); float t = 0;
                        Spiel.I.Jeden(dauer, dt => { t += dt; if (!b) return; float a = Mathf.Sin(t * 1.9f), g = r * .62f * Mathf.Max(.01f, Mathf.Min(1, Mathf.Min(t * 2.5f, (dauer - t) * 2.5f))); b.localScale = new Vector3(g * (1 + .02f * a), g * (1 + .03f * a), g * (1.25f + .16f * a)); if (Random.value < dt * 9) { var q = Rund(p, 0, 1, r * Random.Range(.4f, 1), Random.value * 360); Wirkung.Rauch(q + Vector3.up * .3f, Schlafdunst, 1, .3f, 2.1f, 2); if (a > 0) Pracht.Teile(3, q + Vector3.up * .3f, new Color(.30f, .27f, .38f, .35f), 1, .1f, 1.1f, .9f, (o - q) * .5f, .1f); } }); Spiel.I.Spaeter(dauer + .02f, () => { if (b) Destroy(b.gameObject); }); break;
                    }
            }
        }
    }
}
