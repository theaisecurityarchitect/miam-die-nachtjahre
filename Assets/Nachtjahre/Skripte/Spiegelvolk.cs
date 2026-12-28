using System;
using System.Linq;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Eine Gestalt mit dem Umriss und der Rüstung eines Helden. Innen ist nichts zu sehen, nur der Rand leuchtet.
    public static class Umriss
    {
        public static Figur Zieh(Kaempe k, Transform eltern, Color schein, float kraft = 1.9f)
        {
            var h = k ? k.held : Spiel.I.held; var f = UnityEngine.Object.Instantiate(Bestand.I.Figur(h.Klasse.figur), eltern).GetComponent<Figur>(); f.Hausfarbe(Daten.Farbe(h.Haus.farbe)); Kleider.Ziehe(f, h); Schatten.Umhuelle(f, schein, true, kraft); return f;
        }
        /// Jede Fähigkeit wird im Spiegel zu einer von vier Grundformen: 0 Schlag, 1 Geschoss, 2 Kreis, 3 Sprung. −1: unbekannt, das meldet die Probe.
        public static int Form(string art) => art switch
        {
            "hieb" or "wirbel" or "strahl" or "linie" or "segen" or "gestalt" or "faellig" => 0,
            "geschoss" or "wurf" or "kette" or "fluch" or "diener" or "ruf" => 1,
            "nova" or "regen" or "zone" or "sog" or "falle" or "wand" or "aura" => 2,
            "sprung" or "unsichtbar" or "trugbild" => 3,
            _ => -1
        };
    }

    /// Was in der Halle der Spiegel steht, ohne ein Feind wie die anderen zu sein: der Kristall, den man zerschlagen kann, und das Bild, das aus ihm tritt.
    public partial class Gegner
    {
        /// Ein Kristall lässt sich treffen, zählt aber nie als Feind: nicht beim Zielen, nicht beim Reden, nicht beim Rasten.
        public bool Nebensache => d.verhalten == "kristall"; [NonSerialized] public int kristall = -1; bool Glas => d.verhalten is "kristall" or "spiegel";
        [NonSerialized] public int form; [NonSerialized] public Kaempe vorbild; Vector3 stelle; float klang;

        public static Gegner SetzeKristall(Vector3 p, Raum r, int nr, float mal) { var g = Setze(Daten.I.Gegner("spiegelkristall"), p, r); g.kristall = nr; g.stelle = p; g.maxLeben *= mal; g.leben = g.maxLeben; g.wach = true; g.Zeige(true); return g; }
        /// Statt einer Figur aus dem Bestand. true: erledigt.
        bool RichteGlas()
        {
            if (d.verhalten == "kristall") { radius = .9f; schwere = 99; stelle = transform.position; return true; } if (d.verhalten != "spiegel") return false;
            var (k, el) = NachtSpiegel.I ? NachtSpiegel.I.WerTritt(transform.position) : (null, null); vorbild = k; var c = Daten.I.ElementFarbe(el ?? "eis"); d = JsonUtility.FromJson<GegnerD>(JsonUtility.ToJson(d)); d.element = el ?? "eis"; d.farbe = "#" + ColorUtility.ToHtmlStringRGB(c); figur = Umriss.Zieh(k, transform, c); radius = .45f; return true;
        }
        /// Kristalle schlagen nicht zurück, sie klingen nur.
        bool GlasGetroffen() { if (d.verhalten != "kristall") return false; if (Time.time < klang) return true; klang = Time.time + .12f; var p = transform.position + new Vector3(Random.Range(-.5f, .5f), Random.Range(.6f, 2f), Random.Range(-.5f, .5f)); Wirkung.Funken(p, new Color(.7f, .88f, 1f) * 1.6f, 4, 4); return true; }
        bool GlasStirbt()
        {
            if (!Glas) return false; if (d.verhalten == "kristall") { wegsein = .05f; if (!Netz.Gast && NachtSpiegel.I) NachtSpiegel.I.Zerbrich(kristall); return true; }
            Spiel.I.Besiegt(this); wegsein = .3f; figur.Sichtbar(false); Scherben(Brust, 14); Ton.Spiele("KristallBruch", transform.position, .5f); return true;
        }
        public static void Scherben(Vector3 p, int n) { Wirkung.Splitter(p, new Color(.40f, .50f, .62f), n, 5); Wirkung.Funken(p, new Color(.7f, .88f, 1f) * 1.8f, n / 2, 5); Wirkung.Rauch(p, new Color(.40f, .52f, .66f, .35f), 3, .4f, 1.1f, .8f); }

        /// Tut, was der Held zuletzt getan hat, in einer von vier Formen und in seinem Element. Bleibt in der Nähe des Kristalls.
        bool Spiegelt(float dt, Vector3 p, Vector3 r, float ab, bool sicht, out Vector3 v)
        {
            v = Vector3.zero; var m = kristall >= 0 && NachtSpiegel.I ? NachtSpiegel.I.OrtVon(kristall) : p; var heim = m - p; heim.y = 0; var weg = m - Sp.transform.position; weg.y = 0; if (weg.sqrMagnitude > 100) { v = heim.sqrMagnitude > 6 ? heim.normalized : Vector3.zero; return true; }
            if (sicht) blick = r; if (pause > 0 || !sicht) { if (!sicht) v = Weg(p, r, sicht, ab); else if (form == 0 ? ab > 2.4f : ab > 6) v = r; else if (form != 0 && ab < 3.4f) v = -r; else v = Vector3.Cross(Vector3.up, r) * seite * .35f; if (Random.value < dt * .4f) seite = -seite; return true; }
            if (form == 0 && ab > 3) { v = r; return true; } pause = d.takt * Random.Range(1.1f, 1.5f); switch (form) { case 0: Glashieb(r); break; case 1: Glaswurf(r); break; case 2: Glaskreis(); break; default: if (ab > 2.2f) Sprung(r, ab); else Glashieb(r); break; } return true;
        }
        void Glashieb(Vector3 r)
        {
            const float Vor = .55f; tatT = Vor + .4f; var von = transform.position; figur.Lauf("Lauern"); Wirkung.Zeichne(Zeichen.Warnbahn, von + r * 1.7f, 1.05f, new Color(1f, .22f, .18f), Vor, Quaternion.LookRotation(r).eulerAngles.y, 0, 1.7f);
            Spiel.I.Spaeter(Vor, () => { if (!Kann) return; figur.Tat("Schnitt2", .45f); Ton.Spiele("Zauber_" + d.element, von, .5f); Wirkung.Zeichne(Zeichen.Hieb, von, 3.4f, Farbe * 1.8f, .25f, Quaternion.LookRotation(r).eulerAngles.y, 110); Jeder(() => { var z = Sp.transform.position - von; z.y = 0; float l = Vector3.Dot(z, r); if (l > -.4f && l < 3.6f && Mathf.Abs(Vector3.Dot(z, Vector3.Cross(Vector3.up, r))) < 1.3f && !Sp.Unverwundbar) Verletze(1.1f, r * 5); }); });
        }
        void Glaswurf(Vector3 r) { tatT = .8f; figur.Tat("Zauber", .7f); Wirkung.Zeichne(Zeichen.Siegel, transform.position, 1.2f, Farbe * 1.3f, .45f); Spiel.I.Spaeter(.45f, () => { if (!Kann) return; Ton.Spiele("Zauber_" + d.element, transform.position, .5f); var z = Sp.transform.position - transform.position; z.y = 0; z.Normalize(); for (int i = -1; i < 2; i += 2) Geschoss.WirfFeind(this, transform.position + Vector3.up * 1.3f + z * .6f, Quaternion.Euler(0, i * 7, 0) * z, schaden * .7f, 10, Farbe, d.element, .4f, false); }); }
        void Glaskreis()
        {
            const float Vor = .95f, R = 2.4f; tatT = 1.1f; figur.Tat("Rufen", 1); var m = Sp.transform.position; if (!G.Frei(m)) return; Wirkung.Zeichne(Zeichen.Warnkreis, m, R, new Color(1f, .22f, .18f), Vor);
            Spiel.I.Spaeter(Vor, () => { if (!Kann) return; Ton.Spiele("Zauber_" + d.element, m, .6f); Wirkung.Zeichne(Zeichen.Welle, m, R * 1.1f, Farbe * 2, .4f); Wirkung.Glut(m + Vector3.up * .3f, Farbe, 14, R * .4f, .9f, .6f, 2); Jeder(() => { var z = Sp.transform.position - m; z.y = 0; if (z.magnitude < R + .2f && !Sp.Unverwundbar) Verletze(.95f, z.normalized * 5); }); });
        }
    }
}
