using System.Collections.Generic;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Schmiede: Ambosse, eingeschlagene Zeichen, flüssiges Eisen, der Geselle und eine scharfe Schneide.
    public partial class Spieler
    {
        int schneideNr, hiebNr; float balance, zisch, stempelT; bool frostVorher; static readonly Color Gluteisen = new(1f, .46f, .12f), Zunder = new(.78f, .31f, .07f), Dampfweiss = new(.72f, .77f, .80f, .42f);
        bool AmAmboss => Diener.Steht(this, "feldamboss", transform.position, 4.5f, out _);

        // ------------------------------------------------------------ Kräfte
        float SchmiedBonus(Gegner g, Faehigkeit f, Mal m, bool diener)
        {
            float b = 0, z; if ((z = R("m_dreifach")) > 0 && m != null) { if (diener ? Time.time - m.treffT < 2 : Time.time - m.gesellT < 2) b += z; if (diener && f.form is "geselle" or "nachtschicht") m.gesellT = Time.time; } if (diener || f.nebenbei) return b;
            if (f.art == "hieb") { if ((z = SegenRegel("geschaerft")) > 0 && schneideNr < 10) b += z; if (AmAmboss) b += R("m_schleifstein"); } if (balance > 0) { b += balance; balance = 0; } if (brandVorher) b += f.R("zisch"); return b;
        }
        void SchmiedFolgen(Gegner g, Faehigkeit f, float ist, bool voll, bool diener, bool grund)
        {
            float z, je = 1 / Mathf.Max(.25f, f.schaden); var p = g.transform.position; if (diener) return;
            if (f.R("zisch") > 0 && brandVorher) { g.brandT = 0; Wirkung.Rauch(g.Brust, Dampfweiss, 5, .3f, 1.3f, 1); var m = male.Fuer(g); m.rost = Mathf.Max(m.rost, .2f); }
            if ((z = R("m_heisskalt")) > 0 && zisch <= 0 && (f.element == "eis" && brandVorher || f.element == "feuer" && frostVorher)) { zisch = .5f; var m = male.Fuer(g); m.rost = Mathf.Max(m.rost, .6f); for (int i = 0; i < 6; i++) Koerper.Wirf(i % 2 == 0 ? "glied" : "kristall", g.Brust, Random.onUnitSphere * 4 + Vector3.up * 2.5f, i % 2 == 0 ? Color.white : f.Farbe, .26f, .8f, 11); Sprenge(p, 2.2f, f, z * je); }
            if (voll) balance = Mathf.Max(balance, R("balance")); if (f.element == "feuer" && (z = R("schlacke")) > 0 && f.art is "zone" && !g.tot) g.langsamT = Mathf.Max(g.langsamT, z);
            if (f.element == "feuer" && (z = R("m_gussform")) > 0 && stempelT <= 0 && Falle.Beruehre(this, p, .6f)) { stempelT = .25f; Pracht.Teile(5, p + Vector3.up * .3f, Gluteisen, 8, .5f, .16f, .7f, Vector3.up * 3, 2.4f); Sprenge(p, 3, f, z * je); }
            if (f.art != "hieb") return; if (SegenRegel("geschaerft") > 0 && schneideNr < 10 && !(R("m_schleifstein") > 0 && AmAmboss)) { if (++schneideNr >= 10) Wirkung.Zeichne(Zeichen.Welle, transform.position, 1.2f, f.Farbe * .8f, .3f); }
            if (++hiebNr % 5 == 0 && (z = R("funkenflug")) > 0 && !g.tot) { g.brandT = Mathf.Max(g.brandT, 3.5f); g.brandS = Mathf.Max(g.brandS, Grundschaden * z); Wirkung.Funken(g.Brust, Gluteisen * 1.5f, 14, 7); }
            if ((z = R("m_blutrinne")) > 0) { var m = male.Fuer(g); if (++m.stempel >= 3) { m.stempel = 0; Punzbild(p, .9f, new Color(1f, .84f, .46f)); Triff(g, f.Neben, z * je, Vector3.zero, .6f); } }
        }
        void SchmiedUhren(float dt) { zisch -= dt; stempelT -= dt; }
        /// Der Amboss hat zugeschlagen. Was er sonst noch tut, sagen die Mischpfade.
        public void Ambossschlag(Faehigkeit f, Vector3 p)
        {
            float z = R("m_gezeichnet"); if (z > 0) { if (Falle.Naechste(this, p, 9, out var ort) && Falle.Beruehre(this, ort, .2f)) Wirkung.Band(p + Vector3.up, ort + Vector3.up * .1f, .10f, new Color(1f, .84f, .46f), .4f); var l = Hol(p, f.radius + 1); foreach (var g in l) Verfluche(g, f, z, 0, 3); Gib(l); }
            if ((z = R("m_feldesse")) > 0) { var n = Naechster(p, 11, null, true); if (n) { var r = n.transform.position - p; r.y = 0; var k = f.Neben.Kopie(); k.element = "feuer"; k.form = "kelle"; k.art = "geschoss"; k.schaden = z; k.radius = .5f; k.reichweite = 12; k.tempo = 15; k.durch = 0; Geschoss.Wirf(this, p + Vector3.up * 1.2f, r.normalized, k, Gluteisen); } }
        }
        /// Geselle und Amboss arbeiten schneller, wenn sie beieinander stehen.
        public float Werkstatt(string form, Vector3 p) { float z = 0; if (form is "geselle" or "nachtschicht") { z += R("oel"); if (Diener.Steht(this, "feldamboss", p, 6, out _)) z += R("m_werkstatt"); } else if (form == "feldamboss" && R("m_werkstatt") > 0 && (Diener.Steht(this, "geselle", p, 6, out _) || Diener.Steht(this, "nachtschicht", p, 6, out _))) z += R("m_werkstatt"); return z; }
        /// Ein Geselle fällt auseinander.
        public void Zerlegt(Vector3 p) { for (int i = 0; i < 6; i++) Koerper.Wirf(i == 0 ? "geselltopf" : i == 1 ? "gesellkupfer" : "stange", p + Vector3.up * (.5f + .15f * i), Random.onUnitSphere * 3 + Vector3.up * 3, Color.white, i < 2 ? .8f : .34f, 1.2f, 11, 260); float z = R("ersatzteile"); if (z > 0) { kraft = Mathf.Min(maxKraft, kraft + z); Wirkung.Glut(Brust, Gluteisen, 5, .3f, .5f, .7f, 1.4f); } Ton.Spiele("Einschlag_erde", p, .5f); }
        void Feierabend(Faehigkeit f, float z) { for (int i = 0; i < 3 && (Diener.Schluss(this, "geselle", out var p) || Diener.Schluss(this, "nachtschicht", out p)); i++) { SchmiedNova(f, p, 4); Sprenge(p, 4, f, z / Mathf.Max(.25f, f.schaden), 1); } }
        /// Der Geselle glüht: Wer neben ihm steht, brennt.
        public void Ofenwarm(Faehigkeit f, Vector3 p) { float z = R("m_ofen"); if (z <= 0) return; var l = Hol(p, 2.1f); foreach (var g in l) { g.brandT = Mathf.Max(g.brandT, 3); g.brandS = Mathf.Max(g.brandS, Grundschaden * z); } Gib(l); }
        /// Der Geselle hat zugesehen und schlägt selbst ein Zeichen.
        public void Lehrbrief(Vector3 p) { float z = R("m_lehrbrief"); if (z <= 0) return; Falle.Lege(this, p, Zeichenvorlage(z)); }
        Faehigkeit lehrzeichen; Faehigkeit Zeichenvorlage(float z) { lehrzeichen ??= new Faehigkeit { id = "lehrzeichen_", name = "Lehrlingszeichen", text = "", art = "falle", form = "punze", element = "licht", wert = "", radius = 2, anzahl = 1, dauer = 14, taste = 1, nebenbei = true }; lehrzeichen.schaden = z; return lehrzeichen; }

        // ------------------------------------------------------------ Bilder
        static void Punzbild(Vector3 p, float r, Color c, float dauer = 1.1f) { p.y = 0; Koerper.Steige("punze", p, Quaternion.Euler(0, Random.value * 360, 0), c * .8f, r, dauer); }
        bool SchmiedHieb(Faehigkeit f, Vector3 r, Vector3 p, Vector3 vorn, float w, float gier)
        {
            var c = f.Farbe; switch (f.form)
            {
                case "hammerhieb": Pracht.Schnitt(f, p, w * 1.02f, c * 1.05f, .26f, gier, f.winkel); Schwinge("hammer", r, w, .24f, 1.15f, Color.white); Wirkung.Funken(vorn + Vector3.up * .7f, Gluteisen * 1.3f, 7, 5); return true;
                case "meisterstueck": Pracht.Schnitt(f, p, w * 1.1f, c * 1.3f, .42f, gier, f.winkel); Koerper.Falle("hammer", p + r * w * .3f + Vector3.up * 4.2f, vorn + Vector3.up * 1.0f, Color.white, 2.7f, .13f); for (int i = 0; i < 5; i++) Koerper.Steige("eisspeer", p + Quaternion.Euler(0, (i - 2) * 24, 0) * r * w * 1.05f, Quaternion.Euler(-90 + 20 * (i % 2), (i - 2) * 24, 0), c, .8f + .2f * (2 - Mathf.Abs(i - 2)), 1.2f); Wirkung.Funken(vorn + Vector3.up * .5f, Gluteisen * 1.7f, 34, 11, .11f); Wirkung.Rauch(vorn + Vector3.up * .5f, Dampfweiss, 9, 1.2f, 1.9f, 1.3f); Pracht.Rest(vorn, 2.4f, Pracht.Von(f), c, 4); Wirkung.Licht(vorn + Vector3.up, Gluteisen, 34, 9, .3f); Spiel.I.Halt(.08f); Spiel.I.Wackle(.5f); Ton.Spiele("Einschlag_erde", vorn); return true;
            }
            return false;
        }
        bool SchmiedNova(Faehigkeit f, Vector3 p, float R)
        {
            var c = f.Farbe; switch (f.form)
            {
                case "probe": Wirkung.Zeichne(Zeichen.Welle, p, R, Zunder, .5f); Pracht.Rest(p, R * .8f, Pracht.Stoff.Feuer, Zunder * .8f, 3); Koerper.Steige("punze", p, Quaternion.LookRotation(blick), Zunder * .55f, 1.5f, 1.6f); for (int i = 0; i < 6; i++) { var q = Rund(p, i, 6, R * .72f, 30); Koerper.Falle("hammer", q + Vector3.up * 6.5f, q + Vector3.up * .95f, Color.white, 1.9f, .15f); Spiel.I.Spaeter(.15f, () => { Wirkung.Funken(q + Vector3.up * .3f, Gluteisen * .9f, 9, 8, .07f); Pracht.Teile(3, q + Vector3.up * .2f, new Color(.26f, .21f, .17f, .55f), 4, .5f, 1.3f, .9f, Vector3.up * .6f, 1.6f); Koerper.Steige("spalt", q, Quaternion.Euler(0, Random.value * 360, 0), Zunder, 1.9f, 1.5f); }); } Spiel.I.Spaeter(.15f, () => { Spiel.I.Wackle(.5f); Ton.Spiele("Einschlag_erde", p); }); Spiel.I.Halt(.05f); return true;
                case "feierabend": Pracht.Wucht(p, R * .7f, Pracht.Von(f), c * .16f); string[] zeug = { "hammer", "glied", "nagel", "kelle", "nagel", "glied", "reif", "nagel" }; for (int i = 0; i < 16; i++) { var d = Rund(Vector3.zero, i, 16, 1, Random.Range(-9, 9)); Koerper.Wirf(zeug[i % 8], p + Vector3.up * .8f + d * .4f, d * Random.Range(5f, 9f) + Vector3.up * Random.Range(2f, 5f), Color.white, i % 8 is 0 or 3 ? .85f : .6f, 1.2f, 12, 520); } Pracht.Teile(0, p + Vector3.up * .4f, c, 14, R * .3f, 1.3f, .8f, Vector3.up * 2, 2.6f); Wirkung.Rauch(p + Vector3.up * .5f, new Color(.16f, .14f, .13f, .5f), 10, R * .4f, 2.1f, 1.6f); Spiel.I.Halt(.05f); return true;
                case "abschrecken": Pracht.Wucht(p, R, Pracht.Von(f), c * .85f); for (int i = 0; i < 9; i++) { var q = Rund(p, i, 9, R * Random.Range(.55f, .9f)); Koerper.Steige("eisspeer", q, Quaternion.Euler(-90 + Random.Range(-20, 20), i * 40, 0), c, Random.Range(.4f, .75f), 1); Pracht.Teile(5, q + Vector3.up * .3f, new Color(.55f, .74f, .84f), 4, .4f, .15f, .7f, (q - p).normalized * 2 + Vector3.up * 2.4f, 1.3f); } for (int i = 0; i < 3; i++) { int k = i; Spiel.I.Spaeter(i * .12f, () => { for (int j = 0; j < 6; j++) Wirkung.Rauch(Rund(p, j, 6, R * (.35f + .25f * k), k * 20) + Vector3.up * .4f, Dampfweiss, 1, .4f, 2.4f, 1.5f); }); } Ton.Spiele("Einschlag_feuer", p, .5f); return true;
            }
            return false;
        }
        bool SchmiedSegen(Faehigkeit f, Vector3 p, float d)
        {
            var c = f.Farbe; if (f.R("geschaerft") > 0) schneideNr = 0; switch (f.form)
            {
                case "meisterzeichen": Punzbild(p, 1.5f, c, 1.6f); for (int i = 0; i < 3; i++) Koerper.Kreise("punze", transform, .95f, .8f + .45f * i, 1.5f, i * 2.094f, c * .8f, .24f, d); Koerper.Falle("hammer", p + blick * .9f + Vector3.up * 3.2f, p + blick * .9f + Vector3.up * .95f, Color.white, 1.4f, .16f); Wirkung.Funken(p + blick * .9f + Vector3.up * .3f, Gluteisen * 1.4f, 14, 6); return true;
                case "schneide": Koerper.Kreise("klinge", transform, .8f, 1.2f, 3.2f, 0, c * .85f, .55f, d); Koerper.Kreise("klinge", transform, .8f, 1.2f, 3.2f, 3.1416f, c * .85f, .55f, d); for (int i = 0; i < 4; i++) { int k = i; Spiel.I.Spaeter(i * .1f, () => { if (this) Wirkung.Funken(Brust + blick * .7f, new Color(.75f, .88f, 1f) * 1.4f, 7, 5, .07f, blick + Vector3.up * .5f); }); } Wirkung.Rauch(p + Vector3.up * .5f, Dampfweiss, 5, .5f, 1.3f, 1.1f); return true;
            }
            return false;
        }
        bool SchmiedFall(Faehigkeit f, Vector3 p, float t)
        {
            if (f.form != "vierzehn") return false; var q = Quaternion.Euler(-90, Random.value * 360, 0); Koerper.Steige("klotz", p, q, Color.white, 1, 1.7f); Koerper.Steige("amboss", p + Vector3.zero, q, Color.white, 1.25f, 1.7f); Koerper.Falle("hammer", p + Vector3.up * 6, p + Vector3.up * 1.35f, Color.white, 1.9f, t); return true;
        }
        bool SchmiedEinschlag(Faehigkeit f, Vector3 p, float R)
        {
            if (f.form != "vierzehn") return false; Wirkung.Funken(p + Vector3.up * .75f, Gluteisen * 1.6f, 20, 9, .10f); Pracht.Wucht(p, R, Pracht.Von(f), f.Farbe * .9f); Pracht.Teile(3, p + Vector3.up * .2f, new Color(.42f, .36f, .30f, .5f), 4, R * .4f, 1.4f, 1, Vector3.up * .5f, 1.6f); Rundum(p, R, f, .8f); Wirkung.Licht(p + Vector3.up, Gluteisen, 16, 6, .2f); Spiel.I.Wackle(.2f); Ton.Spiele("Einschlag_erde", p, .6f); return true;
        }
        void SchmiedSog(Faehigkeit f, Vector3 m, float R) { if (f.form != "haltmal") return; m = Platzneben(m, 1.3f); Geselle.Kurz(m, blick, f.dauer + .9f, 1.15f, f.Farbe); for (int i = 0; i < 6; i++) { var q = Rund(m, i, 6, R * .9f); Wirkung.Band(q + Vector3.up * .5f, m + Vector3.up * 1.1f, .06f, new Color(.45f, .40f, .36f), f.dauer + .2f); } }
        void SchmiedLinie(Faehigkeit f, Vector3 von, Vector3 r) { if (f.form != "gussrinne") return; float weit = f.reichweite * (1 + S("flaeche") * .5f); int nr = Random.Range(0, 3); Glutbahn.Lege("rinne" + nr, von + r * .7f, r, weit - .6f, Weite(f) * 1.25f, Gluteisen, weit / LinienTempo(f.form), 3.4f); Koerper.Wirf("kelle", von + r * 1.1f + Vector3.up * 1.0f, r * .8f + Vector3.up * .4f, Color.white, 1.5f, .8f, 1, 50); Pracht.Teile(5, von + r * 1.2f + Vector3.up * .8f, Gluteisen, 12, .2f, .20f, .7f, r * 3 + Vector3.up, 1.2f); }
        bool SchmiedStrecke(Faehigkeit f, Vector3 p, Vector3 r, Vector3 quer, float b, int nr)
        {
            if (f.form != "gussrinne") return false; Pracht.Teile(5, p + Vector3.up * .15f, Gluteisen, 3, b * .5f, .17f, .7f, r * 3 + Vector3.up * 2.2f, 1.1f); if (nr % 2 == 0) Pracht.Teile(3, p + quer * b * Random.Range(-.8f, .8f) + Vector3.up * .1f, new Color(.24f, .19f, .15f, .5f), 2, .3f, .8f, .8f, Vector3.up * .8f, .7f); if (nr % 3 == 0) { Wirkung.Licht(p + Vector3.up * .8f, Gluteisen, 18, 7, .5f); Wirkung.Rauch(p + Vector3.up * .4f, new Color(.18f, .15f, .14f, .35f), 1, .3f, 1.2f, 1); } if (nr % 5 == 0) Ton.Spiele("Einschlag_feuer", p, .35f); return true;
        }
        bool SchmiedGlied(Faehigkeit f, Vector3 von, Vector3 p, Gegner g) { if (f.form != "zeichenkette") return false; var c = f.Farbe; Wirkung.Band(von, p, .10f, c * 1.2f, .7f); Punzbild(g.transform.position, .95f + g.radius * .4f, c); Koerper.Falle("hammer", p + Vector3.up * 2.6f, p + Vector3.up * .5f, Color.white, 1.1f, .10f); Wirkung.Funken(p, new Color(1f, .82f, .44f) * 1.3f, 9, 6); return true; }
        void SchmiedStrahl(Faehigkeit f, Vector3 hand, float weit, float dt, bool takt)
        {
            if (f.form != "blasebalg") return; float zug = .55f + .45f * Mathf.Sin(Time.time * 9); for (float q = dt * 30 * (.4f + zug); q > Random.value; q--) { float t = .12f + .88f * Random.value; Pracht.Teile(0, hand + strahlR * weit * t * .75f, Color.Lerp(new Color(.72f, .30f, .07f), new Color(.46f, .12f, .03f), t), 1, .10f + f.radius * .5f * t, .32f + .62f * t, .36f, strahlR * weit * 1.2f, .7f); } if (Random.value < dt * 18) Wirkung.Funken(hand + strahlR * weit * Random.value * .6f, Gluteisen * .85f, 2, 7, .055f, strahlR); if (Random.value < dt * 12) Koerper.Wirf("stein", hand + strahlR * .5f, strahlR * Random.Range(7f, 11f) + Vector3.up * 2, Color.white, .13f, .7f, 10); if (Random.value < dt * 13) Wirkung.Rauch(hand + strahlR * weit * Random.Range(.5f, .9f), new Color(.13f, .11f, .10f, .42f), 1, .4f, 1.4f, 1); if (takt) Wirkung.Licht(hand + strahlR * weit * .5f, Zunder, 7 + 4 * zug, 7, .2f);
        }
        void SchmiedZone(Faehigkeit f, Vector3 p, float r, float dauer)
        {
            if (f.form != "abstich") return; var o = Platzneben(p + Hinten * r * .72f, 2.2f); var v = p - o; Koerper.Steige("ofen", o, Steht(v), Color.white, 1.75f, dauer); v.y = 0; v = v.sqrMagnitude > .01f ? v.normalized : -Hinten; var mund = o + v * 1.35f; for (int i = 0; i < 6; i++) { var d = Quaternion.Euler(0, (i - 2.5f) * 24, 0) * v; float l = r * (1.25f - .12f * Mathf.Abs(i - 2.5f)); Glutbahn.Lege("rinne" + i % 3, mund - d * .1f, d, l, 1.05f + .15f * (i % 2), Gluteisen, 1.1f + .15f * Mathf.Abs(i - 2.5f), dauer + .5f, .06f * Mathf.Abs(i - 2.5f)); }
            float t = 0; Spiel.I.Jeden(dauer, dt => { t += dt; if (Random.value < dt * 16) Pracht.Teile(5, mund + Vector3.up * .5f, Gluteisen, 2, .25f, .22f, .8f, v * 3.4f + Vector3.up * 1.4f, 1.2f); if (Random.value < dt * 7) Wirkung.Rauch(o + Vector3.up * 3.1f, new Color(.13f, .11f, .11f, .5f), 1, .3f, 1.9f, 2); if (Random.value < dt * 5) Wirkung.Funken(o + Vector3.up * 3, Gluteisen * 1.3f, 5, 4); }); Wirkung.Licht(mund + Vector3.up, Gluteisen, 26, 12, Mathf.Min(3, dauer)); Ton.Spiele("Einschlag_erde", o); Spiel.I.Wackle(.5f);
        }
        bool SchmiedFalle(Faehigkeit f, Vector3 p, float r) { if (f.form != "punze") return false; var c = f.Farbe; Punzbild(p, r * .85f, c, 1.2f); Koerper.Falle("hammer", p + Vector3.up * 5, p + Vector3.up * .95f, Color.white, 2, .10f); Wirkung.Funken(p + Vector3.up * .3f, new Color(1f, .80f, .40f) * 1.5f, 18, 8); Pracht.Teile(2, p + Vector3.up * .3f, c, 6, r * .4f, .35f, .9f, Vector3.up * 1.8f, .8f); return true; }
    }

    /// Der Geselle: ein verbeulter Kessel voller Glut, Arme und Beine aus Torangeln. Bewegt sich selbst, denken muss ein anderer.
    public class Geselle : MonoBehaviour
    {
        Transform rumpf, beinL, beinR, knieL, knieR, armL, armR, elleL, elleR; float phase, tempo, schlagT, schlagD = 1; bool laeuft, streckt; const float Huefte = 1.04f;
        public static Geselle Baue(Transform eltern, float gross, Color c)
        {
            var o = new GameObject("Geselle"); o.transform.SetParent(eltern, false); o.transform.localScale = Vector3.one * gross; var g = o.AddComponent<Geselle>(); g.phase = Random.value * 6; var rot = Quaternion.Euler(-90, 0, 0); var glut = new Color(1f, .42f, .12f); Transform An(Transform an, string form, Vector3 p, Quaternion l, float s, Color? f = null) => Koerper.Stelle(an, form, p, l, s, f ?? Color.white);
            g.rumpf = new GameObject("Rumpf").transform; g.rumpf.SetParent(o.transform, false); g.rumpf.localPosition = Vector3.up * Huefte; foreach (var teil in new[] { "geselltopf", "gesellkupfer" }) An(g.rumpf, teil, Vector3.zero, rot, 1); An(g.rumpf, "gesellglut", Vector3.zero, rot, 1, glut); foreach (int k in new[] { -1, 1 }) An(g.rumpf, "auge", new Vector3(k * .095f, .120f, .268f), Quaternion.identity, .058f, new Color(1f, .62f, .20f));
            Transform Stab(Transform an, Vector3 p, Quaternion l, float s) { var t = An(an, "stange", p, l, s); An(t, "gelenk", Vector3.zero, Quaternion.identity, .27f); return t; } Transform Glied(Transform an, float x, float y, float s) => Stab(an, new Vector3(x, y, 0), rot, s); g.beinL = Glied(o.transform, -.17f, Huefte - .34f, .35f); g.beinR = Glied(o.transform, .17f, Huefte - .34f, .35f); g.armL = Glied(g.rumpf, -.45f, 0, .34f); g.armR = Glied(g.rumpf, .45f, 0, .34f); Transform Unten(Transform an) => Stab(an, new Vector3(0, 0, -1.02f), Quaternion.identity, .90f); g.knieL = Unten(g.beinL); g.knieR = Unten(g.beinR); g.elleL = Unten(g.armL); g.elleR = Unten(g.armR);
            foreach (var k in new[] { g.knieL, g.knieR }) An(k, "fuss", new Vector3(0, -.10f, -1.13f), Quaternion.identity, 2.5f); An(g.elleR, "hammer", new Vector3(0, -1.0f, -1.04f), Quaternion.LookRotation(Vector3.down, Vector3.right), 2.4f); foreach (var e in new[] { g.elleL, g.elleR }) An(e, "gelenk", new Vector3(0, 0, -1.04f), Quaternion.identity, .25f); return g;
        }
        /// Kommt, streckt die Arme aus, geht wieder.
        public static void Kurz(Vector3 p, Vector3 schau, float dauer, float gross, Color c) { if (Funk.Dran) Netz.Neu(Post.Geselle).V(p).V(schau).F(dauer).F(gross).C(c).Lose(); using var _still = Funk.Still(); if (!Spiel.I.hallen) return; var g = Baue(Spiel.I.hallen.transform, .01f, c); g.streckt = true; schau.y = 0; g.transform.SetPositionAndRotation(p, Quaternion.LookRotation(schau.sqrMagnitude > .01f ? schau : Vector3.forward)); float t = 0; Spiel.I.Jeden(dauer, dt => { t += dt; if (!g) return; g.transform.localScale = Vector3.one * gross * Mathf.Max(.01f, Mathf.Min(1, Mathf.Min(t * 6, (dauer - t) * 5))); g.transform.Rotate(0, dt * 70, 0); }); Spiel.I.Spaeter(dauer + .02f, () => { if (g) Destroy(g.gameObject); }); }
        public void Lauf(bool ja, float schnell = 1) { laeuft = ja; tempo = schnell; }
        public void Schlag(float dauer) { schlagD = Mathf.Max(.1f, dauer); schlagT = schlagD; }
        static void Beuge(Transform t, float x, float z = 0) => t.localRotation = Quaternion.Euler(x, 0, z);
        void Update()
        {
            float dt = Time.deltaTime; if (dt <= 0) return; phase += dt * (laeuft ? 9.5f * tempo : 1.6f); schlagT -= dt; float s = Mathf.Sin(phase), k = Mathf.Cos(phase), a = laeuft ? 32 * s : 0; Beuge(beinL, -90 + a - (laeuft ? 8 : 5)); Beuge(beinR, -90 - a - (laeuft ? 8 : 5)); Beuge(knieL, 9 + (laeuft ? 42 * Mathf.Max(0, k) : 0)); Beuge(knieR, 9 + (laeuft ? 42 * Mathf.Max(0, -k) : 0)); rumpf.localPosition = Vector3.up * (Huefte - .01f + (laeuft ? .045f * Mathf.Abs(k) : .012f * s)); rumpf.localRotation = Quaternion.Euler(laeuft ? 8 : 1.5f * s, 0, laeuft ? 5 * s : 0);
            float r = laeuft ? 22 * s : 4 * s, e = -38; if (schlagT > 0) { float u = 1 - schlagT / schlagD; r = u < .35f ? Mathf.Lerp(0, -160, u / .35f) : u < .5f ? Mathf.Lerp(-160, -25, (u - .35f) / .15f) : Mathf.Lerp(-25, 0, (u - .5f) * 2); e = u < .35f ? -70 : u < .6f ? -8 : -30; rumpf.localRotation = Quaternion.Euler(u is > .35f and < .7f ? 18 : -6, 0, 0); }
            if (streckt) { armL.localRotation = Quaternion.Euler(-90, 0, 0) * Quaternion.Euler(0, 82 + 8 * s, 0); armR.localRotation = Quaternion.Euler(-90, 0, 0) * Quaternion.Euler(0, -82 - 8 * s, 0); Beuge(elleL, 0); Beuge(elleR, 0); } else { armR.localRotation = Quaternion.Euler(-90 + r, 0, -5); armL.localRotation = Quaternion.Euler(-90 - (laeuft ? 22 * s : 3 * s), 0, 5); Beuge(elleR, e); Beuge(elleL, -34); }
            if (Random.value < dt * 5) Pracht.Teile(0, transform.position + Vector3.up * 1.36f * transform.lossyScale.y, new Color(.80f, .30f, .08f), 1, .08f, .34f, .5f, Vector3.up * .7f, .15f); if (Random.value < dt * 2.5f) Wirkung.Rauch(transform.position + Vector3.up * 1.6f * transform.lossyScale.y, new Color(.20f, .18f, .17f, .28f), 1, .08f, .55f, 1);
        }
    }
}
