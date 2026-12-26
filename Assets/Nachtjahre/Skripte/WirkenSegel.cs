using System.Collections.Generic;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Tau um die Hände: Schläge in Folge, Atem, Windstille, Süßwasser und Wellen.
    public partial class Spieler
    {
        int folge, siebteNr, briseNr; float folgeT, looseT, salzT, augeT, stelleT, gesammelt; Vector3 stelleAlt, stelleNeu; Faehigkeit brandungF, augeF; static readonly Color Seewasser = new(.14f, .43f, .47f), Seewind = new(.36f, .74f, .68f), Stillwasser = new(.12f, .30f, .34f), Schaum = new(.74f, .88f, .85f, .50f), Tuchfarbe = new(.70f, .64f, .52f, .99f), Wetterdunkel = new(.17f, .25f, .26f, .50f);
        static bool Welle(Faehigkeit f) => f.element == "eis" && (f.art is "linie" or "nova");
        float Wellenweite(Faehigkeit f) => Welle(f) ? 1 + R("m_hohesee") : 1;

        // ------------------------------------------------------------ Kräfte
        float SegelBonus(Faehigkeit f, bool diener, bool grund)
        {
            if (diener || f.nebenbei) return 0; float b = 0, z; if (grund && Time.time - folgeT < 2.2f) b += R("schwielen") * Mathf.Min(7, folge); if (grund && briseNr > 0) b += R("m_steifebrise"); if ((z = f.R("finte")) > 0 && (looseT > 0 || nachRolle < 2)) b += z; return b;
        }
        void SegelFolgen(Gegner g, Faehigkeit f, float ist, bool diener, bool grund)
        {
            float z; if (diener) return; if (SegenRegel("gesammelt") > 0 && !f.nebenbei) gesammelt = Mathf.Min(22, gesammelt + ist / Mathf.Max(1, Grundschaden)); if ((z = f.R("windstill")) > 0) { var m = male.Fuer(g); m.still = z; m.stillT = Time.time + 1; }
            if ((z = R("nassesdeck")) > 0 && g.frostT > 0 && g.wankT <= 0 && !g.tot && Random.value < z) { g.wankT = .7f / Mathf.Max(1, Mathf.Sqrt(g.schwere)); Pracht.Teile(5, g.transform.position + Vector3.up * .2f, new Color(.60f, .78f, .86f), 6, .3f, .13f, .5f, Vector3.up * 1.6f, 1.6f); }
            if (!grund || Time.time - folgeT < .1f) return; if (Time.time - folgeT > 2.2f) folge = 0; folge++; folgeT = Time.time; if (briseNr > 0) { briseNr--; Pracht.Teile(3, g.Brust, new Color(.75f, .80f, .88f, .4f), 5, .2f, .9f, .4f, blick * 5, .8f); } if (folge >= 3 && (z = R("m_rauertrost")) > 0) Heile(maxLeben * z, true);
            if (folge % 7 == 0 && (z = R("m_brandung")) > 0) { brandungF ??= new Faehigkeit { id = "brandung_", name = "Brandung", text = "", art = "linie", form = "brecher", element = "eis", wert = "", radius = 1.6f, reichweite = 7, anzahl = 1, taste = 1, nebenbei = true }; brandungF.schaden = z; Linie(brandungF, transform.position, blick); }
        }
        /// Was mit dem Wirken selbst geschieht: siebte Welle, Atemzüge, Wasser, das bleibt.
        Faehigkeit SegelEinsatz(Faehigkeit f, bool grund)
        {
            float z; if (grund) return f; if ((z = R("siebtewelle")) > 0 && ++siebteNr % 7 == 0) { f = f.Kopie(); f.radius *= 1 + z; if (f.art == "linie") f.reichweite *= 1 + z * .5f; Wirkung.Zeichne(Zeichen.Welle, transform.position, 3, f.Farbe * .9f, .5f); }
            if (f.element == "sturm") { if ((z = R("m_aufatmen")) > 0) Heile(maxLeben * z); if (R("m_steifebrise") > 0) briseNr = 3; } bool welle = Welle(f) || f.element == "eis" && f.art == "sog"; if (!welle) return f; var p = transform.position; var r = blick; var g = f; if ((z = R("m_gezeiten")) > 0) Spiel.I.Spaeter(.7f, () => { if (!this || tot) return; var k = g.Lache(5).Kopie(); k.heilung = z * .5f; k.schaden *= .5f; Zone.Lege(this, g.art == "linie" ? p + r * Mathf.Min(3, g.reichweite * .4f) : p, 2.2f, k, g.Farbe); });
            if ((z = R("m_unterstroemung")) > 0) { var alt = stelleAlt; if (Abst(alt, p) > 1.2f) Spiel.I.Spaeter(.55f, () => { if (!this || tot) return; for (int i = 0; i < 5; i++) Koerper.Wirf("woge", Rund(alt, i, 5, .4f), Rund(Vector3.zero, i, 5, 4), Seewasser, .55f, .45f, 0, 0); Sprenge(alt, 3, g, z / Mathf.Max(.25f, g.schaden), .8f); }); } return f;
        }
        void SegelEntgangen(Wesen von)
        {
            looseT = 2.5f; float z = R("m_losehand"); if (z <= 0 || losehandT > 0 || von is not Gegner g || g.tot || g.friedlich || Abst(g.transform.position, transform.position) > 4.5f + g.radius) return; losehandT = .5f; var o = held.Klasse.faehigkeiten[0]; Spiel.I.Spaeter(.12f, () => { if (!this || tot || !g || g.tot) return; Wirkung.Band(Brust, g.Brust, .12f, Tuchfarbe, .2f); Pracht.Treffer(g.Brust, Pracht.Stoff.Dunkel, new Color(.42f, .40f, .60f), 1); Triff(g, o.Neben, z / Mathf.Max(.25f, o.schaden), Weg(transform.position, g) * 7, .6f); });
        }
        float losehandT;
        bool Daneben(Gegner g) { var m = male.Von(g); float z = m != null && m.stillT > Time.time ? m.still : 0; if (inFlaeche > 0) z += R("m_stillerhafen"); return z > 0 && Random.value < Mathf.Min(.6f, z); }
        float SegelSchutz(Gegner g) { float z = R("gegenwind"); return z > 0 && g && Vector3.Angle(blick, Zu(g.transform.position)) < 65 ? 1 - Mathf.Min(.4f, z) : 1; }
        /// Süßwasser für einen selbst, Salz für alle anderen
        void Salz() { float z = R("salzwunde"); if (z <= 0 || salzT > 0 || !Spiel.I.ImKampf) return; salzT = 1; var p = transform.position; Pracht.Teile(5, p + Vector3.up * .7f, new Color(.78f, .84f, .84f), 14, .5f, .13f, .6f, Vector3.up * 1.4f, 3.4f); var k = held.Klasse.faehigkeiten[0].Neben; var l = Hol(p, 4); foreach (var g in l) Triff(g, k, z / Mathf.Max(.25f, k.schaden), Vector3.zero, 0); Gib(l); }
        void SegelUhren(float dt)
        {
            looseT -= dt; salzT -= dt; losehandT -= dt; float z; if ((stelleT -= dt) <= 0) { stelleT = .8f; stelleAlt = stelleNeu; stelleNeu = transform.position; } if ((z = R("seemannslunge")) > 0 && stehT > .5f) kraft = Mathf.Min(maxKraft, kraft + w["kraftRegen"] * z * dt); if (inFlaeche > 0 && R("m_stillerhafen") > 0 && leben < maxLeben) leben = Mathf.Min(maxLeben, leben + maxLeben * .01f * dt); if (SegenRegel("gesammelt") > 0) { stoss = Vector3.zero; wankT = 0; }
            if ((z = R("m_augedessturms")) <= 0 || stehT < .8f || !Spiel.I.ImKampf) return; var p = transform.position; for (int i = 0; i < 2; i++) if (Random.value < dt * 20) { float a = Time.time * 6 + i * 3.14f; var o = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)); Pracht.Teile(3, p + o * 2.7f + Vector3.up * Random.Range(.2f, 1.3f), new Color(.62f, .67f, .76f, .34f), 1, .15f, 1.1f, .6f, new Vector3(-o.z, .05f, o.x) * 9, .3f); }
            if ((augeT -= dt) > 0) return; augeT = .6f; augeF ??= new Faehigkeit { id = "auge_", name = "Auge des Sturms", text = "", art = "nova", form = "", element = "sturm", stamm = "boe", wert = "", radius = 3.2f, anzahl = 1, taste = 1, nebenbei = true }; augeF.schaden = z; var l = Hol(p, 3.2f); foreach (var g in l) { Triff(g, augeF, 1, Weg(p, g) * 3, .3f); Pracht.Treffer(g.Brust, Pracht.Stoff.Sturm, augeF.Farbe, .6f); } Gib(l);
        }
        void SegelEndet(Faehigkeit f) { float z = f.R("gesammelt"); if (z <= 0) return; float s = gesammelt * z; gesammelt = 0; if (s < .1f) return; var p = transform.position; for (int i = 0; i < 9; i++) Koerper.Wirf("woge", Rund(p, i, 9, .8f), Rund(Vector3.zero, i, 9, 9), new Color(.13f, .22f, .32f), 1.15f, .6f, 0, 0); Gischt(p, 5, 16); Spiel.I.Wackle(.6f); Spiel.I.Halt(.05f); Sprenge(p, 6.2f, f, s / Mathf.Max(.25f, f.schaden), 1.2f); }

        // ------------------------------------------------------------ Bilder
        static void Gischt(Vector3 p, float r, int n) { Pracht.Teile(5, p + Vector3.up * .3f, new Color(.66f, .82f, .88f), n, r * .4f, .16f, .7f, Vector3.up * 3, 2.2f); Pracht.Teile(3, p + Vector3.up * .3f, Schaum, n / 3 + 1, r * .4f, 1.3f, .8f, Vector3.up * .8f, 1.4f); }
        static void Mast(Vector3 p, Vector3 schau, float hoch, float dauer, bool schlaff = false) { var q = Steht(schau); var s = p + schau.normalized * (schlaff ? .19f : .10f); Koerper.Steige("mast", p, Quaternion.Euler(-90, 0, 0), Color.white, hoch, dauer); Koerper.Steige(schlaff ? "segelschlaff" : "segel", s, q, Tuchfarbe, hoch * .74f, dauer, .22f); Koerper.Steige(schlaff ? "schlaffzeug" : "segelzeug", s, q, Color.white, hoch * .74f, dauer, .22f); }
        bool SegelHieb(Faehigkeit f, Vector3 r, Vector3 p, Vector3 vorn, float w, float gier)
        {
            var c = f.Farbe; var hand = p + r * w * .72f + Vector3.up * 1.1f; switch (f.form)
            {
                case "tauschlag": { float s = schnittNr % 2 == 0 ? 1 : -1; var quer = Vector3.Cross(Vector3.up, r) * s; Koerper.Wirf("taustueck", Brust + quer * .35f + r * .3f, (r * w - quer * .35f) / .15f, Color.white, .9f, .17f, 0, 0); Pracht.Treffer(hand, Pracht.Von(f), c, .75f, r * 2); Pracht.Teile(3, hand, new Color(.60f, .52f, .42f, .45f), 3, .15f, .8f, .4f, r * 3, .7f); return true; }
                case "finte": Koerper.Steige("segelschlaff", p + Vector3.Cross(Vector3.up, r) * .75f - r * .25f, Steht(r), Tuchfarbe, 1.25f, .55f, .42f); Koerper.Steige("schlaffzeug", p + Vector3.Cross(Vector3.up, r) * .75f - r * .25f, Steht(r), Color.white, 1.25f, .55f, .42f); Pracht.Schnitt(f, p, w, c * .9f, .24f, gier, f.winkel); Pracht.Teile(3, hand, new Color(.40f, .56f, .55f, .4f), 6, .3f, 1.1f, .6f, r * 2, .6f); Wirkung.Band(Brust, hand + r * .4f, .13f, c, .16f); return true;
            }
            return false;
        }
        bool SegelNova(Faehigkeit f, Vector3 p, float R)
        {
            var c = f.Farbe; switch (f.form)
            {
                case "wundehaende": Pracht.Wucht(p, R, Pracht.Von(f), c * .2f); for (int i = 0; i < 9; i++) { var d = Rund(Vector3.zero, i, 9, 1); Koerper.Wirf("tuch", Brust + d * .4f, d * 5 + Vector3.up * 2.4f, new Color(.80f, .76f, .66f, .99f), .55f, .9f, 7, 200); Wirkung.Band(Brust, p + d * R * .85f + Vector3.up * .7f, .07f, c * .7f, .4f); } Pracht.Teile(5, Brust, new Color(.62f, .82f, .88f), 16, .5f, .14f, .7f, Vector3.up * 2, 2.4f); return true;
                case "quellstrahl": Gischt(p, R, 10); Wirkung.Zeichne(Zeichen.Welle, p, R, Seewind * .7f, .6f); for (int i = 0; i < 9; i++) { int k = i; var q = i == 0 ? p + blick * 1.4f : Rund(p, i, 8, R * .66f, 12); Spiel.I.Spaeter(.03f * i, () => { float hoch = k == 0 ? 7.5f : 5; Spiel.I.Jeden(.5f, dt => { for (float n = dt * 34; n > Random.value; n--) Pracht.Teile(5, q + Vector3.up * Random.Range(.1f, .6f), new Color(.26f, .54f, .56f), 1, .16f, .20f, .8f, Vector3.up * hoch, .9f); if (Random.value < dt * 9) Pracht.Teile(3, q + Vector3.up * Random.Range(.5f, 2.4f), new Color(.46f, .64f, .63f, .32f), 1, .25f, .9f, .7f, Vector3.up * 2.4f, .5f); }); if (k % 3 == 0) Wirkung.Zeichne(Zeichen.Welle, q, 1.3f, Seewind * .4f, .5f); Koerper.Steige("spalt", q, Quaternion.Euler(0, k * 77, 0), new Color(.12f, .30f, .33f), 1.6f, 1.6f); Wirkung.Splitter(q, new Color(.40f, .36f, .30f, 1), 4, 5); }); } Wirkung.Licht(p + Vector3.up * 2, Seewind, 9, 9, .6f); Spiel.I.Halt(.05f); Ton.Spiele("Einschlag_eis", p); return true;
                case "insel": { var o = Platzneben(p + blick * R * .5f, 3); Koerper.Steige("insel", o, Quaternion.Euler(-90, Random.value * 360, 0), Color.white, 2.0f, 2.4f); for (int i = 0; i < 4; i++) Koerper.Steige("tanne", Rund(o, i, 4, .45f + .2f * (i % 2), 40), Quaternion.Euler(-90 + Random.Range(-6, 6), i * 70, 0), new Color(.07f, .16f, .09f), 1.9f + .4f * (i % 3), 2.3f); for (int i = -1; i <= 1; i++) { var zieh = o + Vector3.Cross(Vector3.up, blick) * i * .8f; Wirkung.Band(zieh + Vector3.up * .5f, Brust, .09f, new Color(.50f, .40f, .28f), 1.1f); } for (int i = 0; i < 13; i++) { var d = Rund(Vector3.zero, i, 13, 1); Koerper.Wirf("woge", p + d * 1.4f, d * R * 1.5f, Seewasser, 1.25f, .62f, 0, 0); if (i % 2 == 0) Gischt(p + d * R * .7f, 1.2f, 5); } Pracht.Wucht(p, R, Pracht.Stoff.Nebel, Seewasser * .7f, true); Spiel.I.Halt(.06f); Spiel.I.Wackle(.7f); Ton.Spiele("Einschlag_erde", o); return true; }
            }
            return false;
        }
        bool SegelSegen(Faehigkeit f, Vector3 p, float d)
        {
            var c = f.Farbe; switch (f.form)
            {
                case "luftholen": for (int i = 0; i < 16; i++) { var o = Rund(Vector3.zero, i, 16, 1); Pracht.Teile(3, p + o * 2.6f + Vector3.up * Random.Range(.4f, 1.6f), new Color(.56f, .78f, .74f, .38f), 1, .1f, .9f, .45f, -o * 5, .2f); } Spiel.I.Spaeter(.4f, () => { if (this && !tot) { Wirkung.Zeichne(Zeichen.Welle, transform.position, 2.8f, c * .8f, .5f); Pracht.Teile(3, Brust + blick * .4f, Schaum, 6, .15f, .8f, .7f, blick * 3, .5f); } }); return true;
                case "glattesee": gesammelt = 0; for (int i = 0; i < 4; i++) { int k = i; Spiel.I.Spaeter(i * .35f, () => { if (this && !tot) Wirkung.Zeichne(Zeichen.Welle, transform.position, 2 + k * 1.1f, new Color(.22f, .48f, .50f), 1.3f); }); } Wirkung.Zeichne(Zeichen.Schein, p, 3.2f, Stillwasser, d, 0, 0, 0, transform); for (int i = 0; i < 3; i++) Koerper.Kreise("taustueck", transform, .8f, .7f + .4f * i, .8f, i * 2.094f, Color.white, .8f, d); return true;
                case "suesswasser": Koerper.Kreise("becher", transform, .75f, 1.25f, 1.3f, 0, c, .75f, Mathf.Min(d, 3)); Pracht.Teile(5, p + Vector3.up * 2, new Color(.60f, .82f, .90f), 14, .4f, .14f, .8f, Vector3.up * .5f, .9f); Wirkung.Zeichne(Zeichen.Welle, p, 1.8f, new Color(.42f, .66f, .74f), .8f); Wirkung.Zeichne(Zeichen.Welle, p, 1.1f, new Color(.42f, .66f, .74f), .6f); return true;
            }
            return false;
        }
        void SegelRegen(Faehigkeit f, Vector3 m, float weite)
        {
            if (f.form != "meersturm") return; for (int i = 0; i < 12; i++) Wirkung.Rauch(m + new Vector3(Random.Range(-weite, weite), 5.8f + Random.value, Random.Range(-weite, weite)), Wetterdunkel, 1, .8f, 4.5f, f.dauer + .8f); Spiel.I.Jeden(f.dauer + .4f, dt => { for (float n = dt * 85; n > Random.value; n--) { var q = Random.insideUnitCircle * (weite + 1); Pracht.Teile(5, m + new Vector3(q.x, 4.6f, q.y), new Color(.42f, .66f, .67f, .8f), 1, .1f, .11f, .42f, new Vector3(-1.5f, -11, 0), .2f); } });
        }
        bool SegelFall(Faehigkeit f) => f.form == "meersturm";
        bool SegelEinschlag(Faehigkeit f, Vector3 p, float R)
        {
            if (f.form != "meersturm") return false; var c = f.Farbe; Wirkung.Zickzack(p + new Vector3(Random.Range(-1.4f, 1.4f), 6.4f, Random.Range(-1f, 1f)), p, .20f, c * 1.4f, .2f); for (int i = 0; i < 4; i++) Koerper.Wirf("woge", Rund(p, i, 4, .3f, 45), Rund(Vector3.zero, i, 4, R * 1.6f, 45), Seewasser, .55f, .5f, 0, 0); Gischt(p, R, 10); Wirkung.Zeichne(Zeichen.Welle, p, R, c * .8f, .4f); Wirkung.Licht(p + Vector3.up * 1.5f, c, 22, 8, .15f); Rundum(p, R, f, 1); Ton.Spiele("Einschlag_eis", p, .5f); return true;
        }
        void SegelSog(Faehigkeit f, Vector3 m, float R)
        {
            switch (f.form)
            {
                case "ueberbord": for (int i = 0; i < 6; i++) { var q = Rund(m, i, 6, R); Koerper.Wirf("haken", q + Vector3.up * .8f, (m - q) / Mathf.Max(.2f, f.dauer) * .8f, Color.white, 1, f.dauer, 0, 0); Wirkung.Band(q + Vector3.up * .7f, m + Vector3.up * .8f, .07f, new Color(.46f, .37f, .26f), f.dauer); } Spiel.I.Spaeter(f.dauer, () => { if (!this || tot) return; for (int i = 0; i < 7; i++) Koerper.Wirf(i % 2 == 0 ? "planke" : "taustueck", m + Vector3.up * .4f, Rund(Vector3.zero, i, 7, 5) + Vector3.up * 4, Color.white, .9f, .9f, 12, 500); Pracht.Teile(3, m + Vector3.up * .2f, new Color(.52f, .46f, .38f, .5f), 9, R * .4f, 1.7f, 1, Vector3.up * .8f, 2); }); break;
                case "rueckstrom": for (int i = 0; i < 10; i++) { var q = Rund(m, i, 10, R * 1.05f); Koerper.Wirf("woge", q, (m - q) / Mathf.Max(.2f, f.dauer) * .85f, Seewasser, .85f, f.dauer, 0, 0); } Spiel.I.Jeden(f.dauer, dt => { for (float n = dt * 50; n > Random.value; n--) { var o = Rund(Vector3.zero, 0, 1, 1, Random.value * 360); float w = Random.Range(.3f, 1); Pracht.Teile(3, m + o * R * w + Vector3.up * .15f, Schaum, 1, .2f, 1, .5f, -o * 6, .3f); } }); Spiel.I.Spaeter(f.dauer, () => { if (this && !tot) { Gischt(m, R * .6f, 18); Wirkung.Zeichne(Zeichen.Welle, m, R * .7f, f.Farbe * .8f, .5f); } }); break;
            }
        }
        void SegelLinie(Faehigkeit f, Vector3 von, Vector3 r, float weit, float schnell)
        {
            float t = weit / schnell; switch (f.form)
            {
                case "brecher": { float g = Mathf.Clamp(Weite(f), .9f, 2.4f); Koerper.Wirf("woge", von + r * .8f, r * schnell, Seewasser, g, t + .12f, 0, 0); var quer = Vector3.Cross(Vector3.up, r); foreach (int k in new[] { -1, 1 }) Koerper.Wirf("woge", von + quer * k * g * .55f, r * schnell * .96f, new Color(.24f, .55f, .56f), g * .62f, t, 0, 0); break; }
                case "vollzeug": Segelschiff(von + r * .5f, r, weit, t); break;
            }
        }
        /// Ein Schiff, das nur aus Rumpf, Masten und Tuch besteht. Auf Deck steht niemand.
        void Segelschiff(Vector3 von, Vector3 r, float weit, float t)
        {
            var o = new GameObject("Vollzeug").transform; o.SetParent(Spiel.I.hallen.transform, false); o.SetPositionAndRotation(von, Quaternion.LookRotation(r)); var hoch = Quaternion.Euler(-90, 0, 0); var rumpf = Koerper.Stelle(o, "boot", new Vector3(0, .55f, 0), Quaternion.identity, 4.2f, Color.white); rumpf.localScale = new Vector3(4.6f, 4.6f, 4.2f); for (int i = 0; i < 3; i++) { float z = 1.35f - 1.3f * i, h = i == 1 ? 4.6f : 3.7f; Koerper.Stelle(o, "mast", new Vector3(0, .5f, z), hoch, h, Color.white); for (int k = 0; k < 2; k++) { foreach (var teil in new[] { "segel", "segelzeug" }) { var s = Koerper.Stelle(o, teil, new Vector3(0, .5f + h * (.18f + .42f * k), z + .10f), hoch, 1, teil == "segel" ? Tuchfarbe : Color.white); s.localScale = new Vector3(2.5f - .6f * k, 1.9f, h * .37f); } } }
            float a = 0, ganz = t + .35f; Spiel.I.Jeden(ganz, dt => { if (!o) return; a += dt; float g = Mathf.Min(1, Mathf.Min(a * 7, (ganz - a) * 4)); o.localScale = Vector3.one * Mathf.Max(.01f, g); o.position = von + r * Mathf.Min(weit, weit * a / t) + Vector3.up * .12f * Mathf.Sin(a * 9); o.rotation = Quaternion.LookRotation(r) * Quaternion.Euler(3 * Mathf.Sin(a * 8), 0, 4 * Mathf.Sin(a * 5)); if (Random.value < dt * 40) Gischt(o.position + r * 2, 1.6f, 4); }); Spiel.I.Spaeter(ganz + .02f, () => { if (o) Destroy(o.gameObject); });
        }
        bool SegelStrecke(Faehigkeit f, Vector3 p, Vector3 r, Vector3 quer, float b, int nr)
        {
            if (f.form is not ("brecher" or "vollzeug")) return false; foreach (int k in new[] { -1, 1 }) { Pracht.Teile(3, p + quer * k * b * .8f + Vector3.up * .15f, Schaum, 1, .3f, 1.2f, .8f, quer * k * 2 + Vector3.up * .5f, .5f); Pracht.Teile(5, p + quer * k * b * .6f + Vector3.up * .4f, new Color(.60f, .80f, .87f), 2, .3f, .14f, .6f, r * 2 + Vector3.up * 2.4f, 1.1f); } if (f.form == "vollzeug" && nr % 3 == 0) { Wirkung.Zickzack(p + Vector3.up * 4.5f, p + quer * Random.Range(-b, b), .12f, f.Farbe * 1.3f, .16f); Wirkung.Licht(p + Vector3.up * 2, f.Farbe, 14, 7, .2f); } if (nr % 4 == 0) { Wirkung.Zeichne(Zeichen.Welle, p, b, f.Farbe * .5f, .6f); Ton.Spiele("Einschlag_eis", p, .3f); } return true;
        }
        void SegelStrahl(Faehigkeit f, Vector3 hand, float weit, float dt, bool takt)
        {
            if (f.form != "boe") return; for (float q = dt * 60; q > Random.value; q--) { float t = Random.value; Pracht.Teile(3, hand + strahlR * weit * t * .5f, new Color(.54f, .76f, .72f, .36f), 1, .08f + f.radius * .45f * t, .6f + 1.4f * t, .45f, strahlR * weit * 1.6f, .5f); } if (Random.value < dt * 30) { var o = hand + strahlR * weit * Random.Range(.05f, .5f) + Random.insideUnitSphere * f.radius * .6f; Wirkung.Band(o, o + strahlR * weit * .3f, .045f, new Color(.55f, .84f, .78f), .16f); } if (Random.value < dt * 5) Koerper.Wirf("tuch", hand + strahlR, strahlR * 13 + Vector3.up * 2, Tuchfarbe, .35f, .7f, 2, 500); if (takt) Wirkung.Zeichne(Zeichen.Welle, hand + strahlR * weit * .55f, f.radius, f.Farbe * .5f, .3f);
        }
        bool SegelWirbel(Faehigkeit f, Vector3 p, float R, float dt, bool takt)
        {
            if (f.form != "allehaende") return false; for (float q = dt * 42; q > Random.value; q--) { float a = Random.value * 6.283f, w = Random.Range(.45f, 1); var o = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)); var quer = new Vector3(-o.z, .12f, o.x); Pracht.Teile(3, p + o * R * w + Vector3.up * Random.Range(.2f, 1.3f), new Color(.52f, .76f, .72f, .34f), 1, .12f, 1.1f, .5f, quer * 9 * w, .3f); if (Random.value < .35f) Wirkung.Band(p + o * R * w + Vector3.up * .9f, p + (o + quer * .45f).normalized * R * w + Vector3.up * 1, .05f, Seewind, .16f); } if (!takt) return true; for (int i = 0; i < 6; i++) { var d = Rund(Vector3.zero, i, 6, 1, Random.value * 60); var hand = p + d * R * Random.Range(.6f, .95f) + Vector3.up * Random.Range(.7f, 1.4f); Koerper.Wirf("taustueck", p + d * R * .35f + Vector3.up * 1.1f, d * R * 3.6f, Color.white, .8f, .16f, 0, 0); Pracht.Treffer(hand, Pracht.Von(f), f.Farbe, .7f, d * 2); } Pracht.Teile(3, p + Vector3.up * .2f, new Color(.58f, .51f, .42f, .42f), 5, R * .6f, 1.4f, .8f, Vector3.up * .6f, 1.4f); return true;
        }
        float segelSeit;
        bool SegelSprung(Faehigkeit f, Vector3 r, float dt) { if (f.form != "leeressegel") return false; if (Time.time - segelSeit > .6f) { Mast(transform.position, -r, 2.3f, 1.5f); Koerper.Steige("tau", transform.position + Vector3.Cross(Vector3.up, r) * .7f, Quaternion.Euler(-90, Random.value * 360, 0), Color.white, .8f, 1.5f); } segelSeit = Time.time; if (Random.value < dt * 40) Pracht.Teile(3, transform.position + Vector3.up * Random.Range(.3f, 1.5f), new Color(.42f, .60f, .58f, .35f), 1, .2f, 1.1f, .6f, -r * 2, .3f); return true; }
        void SegelZone(Faehigkeit f, Vector3 p, float r, float dauer)
        {
            switch (f.form)
            {
                case "flaute": Wirkung.Zeichne(Zeichen.Schein, p, r, Stillwasser * .8f, dauer); for (int i = -1; i <= 1; i += 2) Mast(p + Quaternion.Euler(0, i * 74, 0) * Hinten * r * .95f, Quaternion.Euler(0, i * 24, 0) * -Hinten, i < 0 ? 2.15f : 1.8f, dauer, true); Koerper.Steige("tau", p + Hinten * r * .85f, Quaternion.Euler(-90, 40, 0), Color.white, .95f, dauer); Spiel.I.Jeden(dauer, dt => { if (Random.value < dt * 1.3f) Wirkung.Zeichne(Zeichen.Welle, p + new Vector3(Random.Range(-r, r) * .6f, 0, Random.Range(-r, r) * .6f), Random.Range(.7f, 1.6f), new Color(.22f, .46f, .48f), 1.8f); }); break;
                case "regenfass": { var o = Platzneben(p, 1.4f); Koerper.Steige("fass", o, Quaternion.Euler(-90, Random.value * 360, 0), Color.white, 1.25f, dauer); Spiel.I.Jeden(dauer, dt => { for (float n = dt * 42; n > Random.value; n--) { var q = Random.insideUnitCircle * r; Pracht.Teile(5, p + new Vector3(q.x, 4.4f, q.y), new Color(.56f, .72f, .82f, .85f), 1, .08f, .10f, .46f, Vector3.down * 9.5f, .15f); } if (Random.value < dt * 9) { var q = Random.insideUnitCircle * r * .9f; Wirkung.Zeichne(Zeichen.Welle, p + new Vector3(q.x, 0, q.y), .35f, new Color(.42f, .62f, .72f), .5f); } if (Random.value < dt * 10) Pracht.Teile(5, o + Vector3.up * 1.25f, new Color(.62f, .82f, .90f), 1, .15f, .12f, .5f, Vector3.up * 1.5f, .6f); }); break; }
            }
        }
    }
}
