using System;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Gestaltwandel und was der Wald dazugibt. Welches Tier es wird, sagt die Form der Fähigkeit; was es kann, sagen ihre Regeln.
    /// fell: weniger Schaden, schritt: schneller oder langsamer, fest: nicht zu schieben, anlauf: jeder Angriff ist ein Lauf, rudel: Begleiter.
    public partial class Spieler
    {
        Wildtier tier; Faehigkeit gestaltF, umrissF; float gestaltT, gestaltSeit, gestaltSperre, haeherT, luchsT, waldT, trittT, geweihLauf; int wechselNr, wetterNr; bool schwarteFrei; string umschlagId;
        static readonly Color Laubgruen = new(.55f, .85f, .32f);
        /// Restzeit der Gestalt, 0 = Elb. Unendlich, wenn sie nicht von selbst endet.
        public float GestaltRest => gestaltF == null ? 0 : GestaltBleibt ? float.PositiveInfinity : gestaltT;
        bool GestaltBleibt => gestaltF != null && gestaltF.R("fell") > 0 && R("gestaltewig") > 0;
        float GestaltTempo => gestaltF == null ? 0 : gestaltF.R("schritt") + geweihLauf;
        static string Tierart(string form) => char.ToUpperInvariant(form[0]) + form.Substring(1);
        /// Lädt vorab, was die Fähigkeiten der Klasse an Tieren brauchen.
        void TiereBereit() { foreach (var f in held.Klasse.Alle) if (f.art == "gestalt" && !Glutform(f)) Wildtier.Bereite(Tierart(f.form)); }

        // ------------------------------------------------------------ Wechseln
        /// Dieselbe Gestalt noch einmal gerufen: zurück zum Elben
        bool LegtAb(Faehigkeit f) { if (f.art != "gestalt" || gestaltF == null || gestaltF.id != f.id) return false; if (gestaltSeit > .8f) Ablegen(true); return true; }
        void Gestalte(Faehigkeit f)
        {
            if (!this || tot) return; var c = f.Farbe; var p = transform.position; float z; bool war = gestaltF != null; if (war) Ablegen(false); gestaltF = f; gestaltT = f.dauer * (1 + R("docht")); gestaltSeit = 0; geweihLauf = 0; wechselNr++; gestaltGrund = Griff(f); schwarteFrei = true;
            if (Glutform(f)) GlutWandel(f, p); tier = Glutform(f) ? null : Wildtier.Baue(Tierart(f.form), transform, 1); if (tier) { figur.Sichtbar(false); tier.folgt = figur.transform; tier.transform.rotation = figur.transform.rotation; tier.Ruf(1.1f); tier.Blitz(.7f); }
            if (!Glutform(f)) { Pracht.Wucht(p, 3, Pracht.Stoff.Laub, Laubgruen); Pracht.Saeule(f, p, 1.1f, c * .7f, .6f, 0, 0, 6); Spiel.I.Jeden(.7f, dt => { for (int i = 0; i < 2; i++) { float a = Time.time * 13 + i * 3.14f; if (this && Random.value < dt * 60) Pracht.Teile(6, transform.position + new Vector3(Mathf.Cos(a) * 1.3f, Random.Range(.2f, 2), Mathf.Sin(a) * 1.3f), Laubgruen, 1, .1f, .34f, 1, new Vector3(-Mathf.Sin(a), .5f, Mathf.Cos(a)) * 4, .4f); } }); Ton.Spiele("Einschlag_erde", p, .7f); Ton.Spiele("Zauber_" + f.element, p, .6f); Spiel.I.Wackle(.3f); }
            if ((z = f.R("gebruell")) > 0) { var l = Hol(p, 6); foreach (var g in l) { g.blendT = Mathf.Max(g.blendT, 2.5f / Mathf.Max(1, Mathf.Sqrt(g.schwere))); Triff(g, f.Neben, z / Mathf.Max(.2f, f.schaden), Weg(p, g) * 14, 0); } Gib(l); for (int i = 0; i < 3; i++) { int k = i; Spiel.I.Spaeter(i * .1f, () => Wirkung.Zeichne(Zeichen.Welle, p, 6 - k * 1.4f, c * 1.5f, .5f)); } Spiel.I.Wackle(.5f); }
            if (war && (z = R("m_wildbahn")) > 0) Sprenge(p, 4.5f, f, z / Mathf.Max(.2f, f.schaden), 1); Rudel(f);
        }
        /// Der Grundangriff der Gestalt: dieselben Regeln, als Hieb oder als Anlauf.
        Faehigkeit Griff(Faehigkeit f)
        {
            var k = f.Kopie(); bool lauf = f.R("anlauf") > 0; k.id = f.id + "_schlag"; k.art = lauf ? "sprung" : "hieb"; k.anim = lauf ? "Rolle" : "Schnitt"; k.grund = 1; k.taste = 0; k.platz1 = 1; k.kosten = k.abkling = k.waage = k.dauer = 0; k.wert = ""; k.praegungen = Array.Empty<Praegung>(); k.gepraegt = null; k.regeln = f.regeln.Kopie().Ohne("rudel").Ohne("gebruell"); if (lauf) k.regeln.Plus("volleweite"); return k;
        }
        void Ablegen(bool ganz)
        {
            if (gestaltF == null) return; var f = gestaltF; gestaltF = null; gestaltGrund = null; geweihLauf = 0; if (tier) { Wildtier.Gib(tier); tier = null; } if (figur) figur.Sichtbar(true); var p = transform.position; Diener.Entlasse(f.id + "_rudel", R("leittier") > 0 && !tot); if (Glutform(f)) GlutEnde(ganz); if (tot) return;
            if (!Glutform(f)) { Pracht.Spritze(Pracht.Stoff.Laub, p + Vector3.up, Laubgruen, .8f, 2.4f); Pracht.Wucht(p, 1.6f, Pracht.Stoff.Laub, Laubgruen); } float z = R("umriss"); if (z > 0) { umrissF ??= new Faehigkeit { id = "umriss_", name = "Umriss", text = "", art = "trugbild", form = "umriss", element = "sturm", wert = "", schaden = .5f, radius = 5, anzahl = 1, taste = 1, nebenbei = true, regeln = new Regeln().Plus("wegsteck:.35") }; Trugbild.Stelle(this, umrissF, p, blick, z, Tierart(f.form)); }
            if (!ganz) return; gestaltSperre = R("m_wildbahn") > 0 ? 0 : 1 + wechselNr; Ton.Spiele("Zauber_gewebe", p, .5f); for (int i = 0; i < Held.Plaetze; i++) { var o = held.Auf(i); if (o != null && o.art == "gestalt" && abkling[i] < gestaltSperre) abkling[i] = abklingMax[i] = gestaltSperre; }
        }
        void Rudel(Faehigkeit f)
        {
            int n = Mathf.RoundToInt(f.R("rudel")); if (f.R("alleingang") > 0 || n < 1) return; var k = f.Neben.Kopie(); k.id = f.id + "_rudel"; k.art = "diener"; k.form = "Wolf"; k.anzahl = n; k.schaden = f.schaden * (n > 2 ? .34f : .5f); k.radius = 1; k.takt = 1.1f; k.reichweite = 10; k.dauer = 12; if (f.R("rudelschutz") > 0) k.regeln = new Regeln().Plus("rudelschutz"); Diener.Rufe(this, k, transform.position, false, f.dauer + 1);
        }
        /// Ein Tier kommt heraus und hilft eine Weile, gerufen von einer Prägung.
        void Helfer(string art, Vector3 p, Faehigkeit f) { bool vogel = Wildtier.IstVogel(art); var k = f.Neben.Kopie(); k.id = f.id + "_" + art; k.art = "diener"; k.form = art; k.anzahl = vogel ? 3 : 1; k.schaden = vogel ? .45f : 1.1f; k.radius = 1; k.takt = vogel ? 1.6f : 1; k.reichweite = 11; k.dauer = 8; Diener.Rufe(this, k, p, false, 8); }
        /// Der Körper der Gestalt macht mit, was der Held wirkt.
        void TierTat(Faehigkeit f, float dauer) { if (!tier) return; if (f.id == gestaltGrund?.id) { if (f.art == "hieb") tier.Schlag(dauer * 1.1f); else tier.Schlag(dauer * 1.5f); } else if (f.art != "gestalt") tier.Ruf(dauer * 1.5f); }

        // ------------------------------------------------------------ Jeder Augenblick
        void GestaltUhren(float dt)
        {
            haeherT -= dt; if (!Spiel.I.ImKampf) wechselNr = 0; float z; if (gestaltF != null)
            {
                gestaltSeit += dt; if (gestaltF.R("fest") > 0) { stoss = Vector3.zero; wankT = 0; } if (tier) { tier.transform.localPosition = Vector3.zero; if (Random.value < dt * (laeuft ? 7 : 1.2f)) Pracht.Teile(6, transform.position + Vector3.up * tier.Hoehe * .7f, Laubgruen, 1, .5f, .22f, 1.4f, -blick * (laeuft ? 1.5f : 0) + Vector3.up * .3f, .5f); } if (!GestaltBleibt && (gestaltT -= dt) <= 0 && rolleT <= 0 && tatT <= 0) { Ablegen(true); return; }
                if (R("tritt") > 0 && laeuft && (trittT -= dt) <= 0) { trittT = .45f; var l = Hol(transform.position, 1.5f); foreach (var g in l) { Triff(g, gestaltF.Neben, R("tritt") / Mathf.Max(.2f, gestaltF.schaden), Weg(transform.position, g) * 6, .3f); Wirkung.Splitter(g.Brust, Laubgruen, 3, 3); } Gib(l); }
            }
            if ((waldT -= dt) > 0) return; waldT = .5f; if (stehT > 1) { float h = R("stillheil") * Mathf.Min(3, stehT) / 3; if (gestaltF != null && gestaltF.R("fell") > 0) h += R("m_eichengrund"); if (h > 0) { if (leben < maxLeben) Heile(maxLeben * h * .5f, true); Moos(transform.position, 1.2f, 2); } }
            if ((z = R("ufer")) > 0) { var l = Hol(transform.position, 9); int n = 0; foreach (var g in l) if (g.fesselT > 0) { if (n++ < 4) { Moos(g.transform.position, .9f, 2); if (leben < maxLeben) Wirkung.Band(g.transform.position + Vector3.up * .2f, Brust, .05f, Laubgruen, .4f); } } Gib(l); if (n > 0) Heile(maxLeben * z * .5f * Mathf.Min(4, n), true); }
            if ((z = R("luchsohr")) > 0 && (luchsT -= .5f) <= 0) { luchsT = 5; var p = transform.position; var alle = Gegner.Alle; int n = 0; for (int i = 0; i < alle.Count && n < 10; i++) { var g = alle[i]; if (g.tot || g.friedlich || g.wach || Abst(g.transform.position, p) > 14 + 4 * z) continue; n++; Wirkung.Zeichne(Zeichen.Strahl, g.transform.position, .22f, new Color(.75f, 1f, .5f) * .9f, 1.8f, 0, 0, 2.6f); Wirkung.Zeichne(Zeichen.Siegel, g.transform.position, .8f, new Color(.75f, 1f, .5f) * .8f, 1.8f); } if (n > 0) Tiergeist.Steht("Luchs", G.Schiebe(p - blick * 1.8f + Vector3.Cross(Vector3.up, blick), .3f), blick, 1.4f, 1, new Color(.8f, 1f, .55f), false); }
        }
        static void Moos(Vector3 p, float weit, int n) { for (int i = 0; i < n; i++) { var q = Random.insideUnitCircle * weit; Koerper.Wachse(Random.value < .2f ? "pilz" : "dorn", p + new Vector3(q.x, 0, q.y), Random.value < .5f ? new Color(.30f, .52f, .18f) : new Color(.45f, .66f, .25f), Random.Range(.18f, .34f), 2.2f, 30); } Pracht.Teile(2, p + Vector3.up * .3f, Laubgruen, 1, weit * .6f, .2f, 1, Vector3.up * .7f, .2f); }

        // ------------------------------------------------------------ Getroffen werden
        /// Anteil des Schadens, der durchkommt
        float GestaltSchutz(Gegner g, float d)
        {
            float w = 1, z; if (d > maxLeben * .10f && haeherT <= 0 && (z = R("gewarnt")) > 0) { haeherT = 17 - 3 * z; w *= .35f; Tiergeist.Laufe("Haeher", Brust + new Vector3(-3, 2.4f, 2), Brust + new Vector3(4, 3.4f, -1), 1.1f, 1, new Color(.55f, .8f, 1f), -.8f); Spiel.I.ui.Zahl(Brust + Vector3.up, "gewarnt", new Color(.6f, .85f, 1f), false); }
            if (g != null && g.frostT > 0) w *= 1 - R("winterfell"); if (gestaltF == null) return w; w *= 1 - gestaltF.R("fell"); if (schwarteFrei && d > maxLeben * .08f && (z = R("schwarte")) > 0) { schwarteFrei = false; w *= 1 - Mathf.Min(.8f, z); Wirkung.Splitter(Brust, new Color(.35f, .26f, .16f, 1), 8, 3); } if ((z = gestaltF.R("rudelschutz")) > 0) w *= 1 - z * Mathf.Min(4, Diener.Zahl(gestaltF.id + "_rudel")); return w;
        }
        void GestaltWunde() { if (gestaltF == null) return; if (tier) tier.Blitz(.8f); float z = gestaltF.R("schwartenheil"); if (z > 0) Heile(maxLeben * z, true); }
        /// Wer eine Gestalt aus der Nähe schlägt, merkt, was er geschlagen hat.
        void GestaltAntwort(Gegner g, bool nah)
        {
            float z; if (gestaltF == null || !nah) return; var p = transform.position; if ((z = R("gestaltstoss")) > 0) { g.Wucht(Weg(p, g) * 11 * z); Wirkung.Zeichne(Zeichen.Welle, p, 2.2f, gestaltF.Farbe, .3f); }
            if ((z = R("m_winterborste")) > 0) { var c = new Color(.65f, .9f, 1f); for (int i = 0; i < 3; i++) Koerper.Wirf("kristall", Brust, Weg(p, g) * 6 + Random.onUnitSphere * 2, c, .3f, .5f); g.Zustand("eis", 1.5f, Grundschaden); if (!g.tot) Triff(g, gestaltF.Neben, z / Mathf.Max(.2f, gestaltF.schaden), Vector3.zero, 0); }
        }
        /// Stacheln in der Hand: ein Igel sitzt kurz dort, wo eben noch Laub lag.
        void Igelbild(Gegner g) { if (Random.value < .4f) Tiergeist.Steht("Igel", transform.position + Weg(transform.position, g) * .9f, Weg(transform.position, g), .9f, 1.7f, new Color(1f, .8f, .45f), false); }

        // ------------------------------------------------------------ Treffer, Siege, Waage
        void GestaltFolgen(Gegner g, Faehigkeit f, float ist)
        {
            float z; if (umschlagId == f.id && !g.tot) { g.Zustand("sturm", 1, ist); Wirkung.Zickzack(g.Brust + Vector3.up * 3, g.Brust, .16f, new Color(.75f, .65f, 1f) * 1.6f, .2f); } if ((z = f.R("harpune")) > 0 && !g.tot && Abst(g.transform.position, transform.position) > 3) { var hin = G.Schiebe(g.transform.position - Zu(g.transform.position) * (g.radius + 1.1f), radius); if (G.Sicht(transform.position, hin)) { var von = transform.position; float t = 0; weg = null; festT = Mathf.Max(festT, .2f); Wirkung.Band(Brust, g.Brust, .16f, f.Farbe * 1.4f, .3f); Spiel.I.Jeden(.22f, dt => { if (!this || tot) return; t += dt / .2f; transform.position = Vector3.Lerp(von, hin, Mathf.SmoothStep(0, 1, t)); }); } }
        }
        void GestaltSieg(Vector3 p)
        {
            float z; if (gestaltF != null && (z = gestaltF.R("jagdlust")) > 0) geweihLauf = Mathf.Min(z * 5, geweihLauf + z);
            if ((z = R("fuchs")) > 0 && Random.value < z) { var a = p + Vector3.up * .01f; Tiergeist.Laufe("Fuchs", G.Schiebe(p + Quaternion.Euler(0, Random.value * 360, 0) * Vector3.forward * 4, .3f), a, 1, 1.1f, new Color(1f, .7f, .35f)); Spiel.I.Spaeter(.9f, () => { if (this && !tot && Spiel.I.InHalle) Fund.WirfGlut(3 + held.stufe / 2, p); }); }
        }
        /// Mondzauber nehmen die Seite der Waage an, auf der der Held gerade steht.
        Faehigkeit Mondseite(Faehigkeit f) { if (f.R("mondseite") <= 0 || f.R("wandel") > 0) return f; string el = waage < 0 ? "dunkel" : "licht"; if (f.element == el) return f; f = f.Kopie(); f.element = el; return f; }
        /// Die Seite, die gerade fehlt. Prägung: was man verlässt, entlädt sich.
        void Wechselt(Faehigkeit f)
        {
            float z = f.R("seitenschlag"), alt = waage; waage = -Mathf.Sign(alt == 0 ? 1 : alt) * Mathf.Max(30, Mathf.Abs(alt)); waage = Mathf.Clamp(waage, -95, 95); TatWaage(waage > 0); bool hell = waage > 0; var c = Daten.I.ElementFarbe(hell ? "licht" : "dunkel"); var p = transform.position; Koerper.Kreise("kugel", transform, .9f, 2.2f, 5, 0, hell ? new Color(1f, .97f, .85f) : new Color(.30f, .22f, .55f), .7f, 1.6f); Pracht.Wucht(p, 3, Pracht.Von(hell ? "licht" : "dunkel"), c); Wirkung.Licht(p + Vector3.up * 3, c, 50, 14, .8f); Spiel.I.ui.Hinweis(hell ? "Es wird hell." : "Es wird dunkel.");
            if (z > 0) { var k = f.Neben.Kopie(); k.element = hell ? "dunkel" : "licht"; Sprenge(p, 5, k, z * (.5f + Mathf.Abs(alt) / 100) / Mathf.Max(.2f, f.schaden), 1); }
        }

        // ------------------------------------------------------------ Bilder des Waldes
        /// Ein Bär, größer als alle, die es gibt, richtet sich hinter dem Helden auf und kommt herunter.
        void AlterBaer(Faehigkeit f, float treff) { var c = f.Farbe; Tiergeist.Steht("Baer", transform.position - blick * .6f, blick, treff + 1.1f, 2.7f, Color.Lerp(c, Laubgruen, .4f)); Wirkung.Rauch(transform.position + Vector3.up, new Color(.30f, .34f, .20f, .5f), 14, 1.6f, 2.6f, 1.6f); }
        void Kraehenzug(Vector3 m, float weit, float dauer, Transform an) { for (int i = 0; i < 5; i++) Tiergeist.Kreise("Kraehe", m, weit * (.55f + .12f * i), 3.6f + .5f * (i % 3), (i % 2 == 0 ? 1 : -1) * (2.2f + .2f * i), i * 1.257f, dauer + .7f, 1.5f, new Color(.45f, .62f, .85f)); }
        void Otterzug(Faehigkeit f, Vector3 von, Vector3 r, float weit) { var quer = Vector3.Cross(Vector3.up, r); for (int i = 0; i < 3; i++) { int k = i; Spiel.I.Spaeter(i * .10f, () => { if (this) Tiergeist.Laufe("Otter", von + quer * (k - 1) * .8f, von + r * weit + quer * (k - 1) * .5f, .95f, 1.6f, f.Farbe, .25f); }); } }
        /// Dachs, Nattern, Mond, junge Bäume: was in den Flächen wohnt
        public void Bewohne(Faehigkeit f, Vector3 p, float r, float dauer)
        {
            BildZone(f, p, r, dauer); switch (f.form)
            {
                case "dachsbau": Tiergeist.Kreise("Dachs", p, r * .6f, 0, .9f, Random.value * 6, dauer, 1.15f, new Color(1f, .9f, .6f)); for (int i = 0; i < 12; i++) Moos(p, r * .9f, 1); break;
                case "lagerkreis": Steinkreis(p, r, dauer); break; case "siebenfeuer": SiebenFeuer(f, p, r, dauer); break;
                case "nattern": for (int i = 0; i < 2; i++) Tiergeist.Kreise("Natter", p, r * (.35f + .3f * i), 0, i == 0 ? .8f : -.65f, i * 2, dauer, 1.5f, new Color(.75f, 1f, .45f)); break;
                case "wald": for (int i = 0; i < 13; i++) { var q = p + Quaternion.Euler(0, i * 137.5f, 0) * Vector3.forward * r * Mathf.Sqrt((i + .6f) / 13.5f); float g = Random.Range(1.6f, 3.2f); Spiel.I.Spaeter(i * .07f, () => { Koerper.Wachse("tanne", q, new Color(.22f, .46f, .20f), g, dauer - .4f, 5); Pracht.Spritze(Pracht.Stoff.Laub, q + Vector3.up * .5f, Laubgruen, .4f, .5f); }); } break;
                case "aufgang": Koerper.Falle("kugel", p + Vector3.up * .4f, p + Vector3.up * 6.4f, new Color(1f, .97f, .88f), 2.3f, dauer); Wirkung.Licht(p + Vector3.up * 5, f.Farbe, 70, 22, Mathf.Min(3, dauer)); break;
            }
        }
        /// Mondlicht zieht wie Wasser: erst weg vom Rand, dann alles auf einmal zurück.
        void Springflut(Faehigkeit f, Vector3 m, float r) { float t = 0; var c = f.Farbe; Koerper.Falle("kugel", m + Vector3.up * 4.4f, m + Vector3.up * 5.4f, Color.Lerp(c, Color.white, .6f), 1.4f, f.dauer); Spiel.I.Jeden(f.dauer, dt => { t += dt; for (int i = 0; i < 4; i++) { if (Random.value > dt * 45) continue; float a = Random.value * 6.283f, w = r * (1.05f - .8f * Mathf.Clamp01(t / f.dauer)); var o = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)); Pracht.Teile(3, m + o * w + Vector3.up * .25f, new Color(.70f, .82f, .95f, .4f), 1, .2f, 1.1f, .7f, -o * 4, .3f); Pracht.Teile(2, m + o * w + Vector3.up * .4f, c, 1, .2f, .4f, .8f, -o * 5 + Vector3.up * .6f, .3f); } }); }
    }
}
