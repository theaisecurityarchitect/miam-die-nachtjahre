using System.Collections.Generic;
using UnityEngine;

namespace Nachtjahre
{
    /// Was die Endgegner von Akt IX gemeinsam haben. Jeder hat seine eigene Datei: Die Löscherin steht in Loescherin.cs.
    /// Ein neuer braucht: eine Zeile in Stelle, eine Klasse mit Wechsel, Waehle, Hole und Ende, und wenn ein Angriff einen sicheren Ort hat, Botziel für die Messung.
    public abstract class Nachtherr : Klingenherr
    {
        protected Vector3 Seite => Spiel.I.hallen.ringSeite; protected Vector3 Quer => Vector3.Cross(Vector3.up, Seite); protected Vector3 Beuteort => heim - Seite * 4.8f; int reihum; bool arme; protected override bool Schwoert => false; protected override string El5 => "dunkel"; protected override string Wellenart => "dunkel";
        public static new Nachtherr Stelle(Raum r) { Nachtherr w = Spiel.I.Ge.id switch
        {
            "spiegel" => Spiegelkoenigin.Stelle(r),
            "ungwemar" => Amme.Stelle(r), _ => Loescherin.Stelle(r)
        }; if (!Netz.Gast) { Nachtwerk.I?.Kampfbeginn(); Spiel.I.Verbuendete(r); w.Beginnt(); } return w; }
        protected static T Baue<T>(Raum r, string name, string figur, string titel, float leben, float schaden, float tempo, float takt, int ep, float groesse, string ruf, Color zauber, Color schein) where T : Nachtherr
        {
            var d = new GegnerD { id = "end", verhalten = "end", name = name, figur = figur, leben = leben, schaden = schaden, tempo = tempo, takt = takt, ep = ep, groesse = groesse, element = "dunkel", farbe = "#" + ColorUtility.ToHtmlStringRGB(zauber), reichweite = 3, laut = "Hieb", tod = "ElbAufgabe", schuss = "", ruhe = "Bereit", gang = "Gehen", gangTempo = 1.9f, gebiet = Spiel.I.Ge.feinde }; var h = Spiel.I.hallen;
            var o = new GameObject(name); o.transform.SetParent(h.transform, false); o.transform.position = r.Mitte + h.ringSeite * 5.5f; var w = o.AddComponent<T>(); w.Richte(d, null, null); w.anfuehrer = true; w.radius = .75f; w.schwere = 40; w.heim = r.Mitte; w.pause = 2; w.eigenname = name; w.titel = titel; w.zauber = w.geschoss = zauber; w.ruf = ruf; w.blick = -h.ringSeite; o.transform.rotation = Quaternion.LookRotation(w.blick); o.transform.localScale = Vector3.one * groesse;
            var l = new GameObject("Schein").AddComponent<Light>(); l.transform.SetParent(o.transform, false); l.transform.localPosition = new Vector3(0, 3.2f, 1.8f); l.type = LightType.Point; l.color = schein; l.intensity = 16; l.range = 8; return w;
        }
        /// Der erste Satz. Nur bei dem, der eröffnet hat.
        protected virtual void Beginnt() { }
        /// Reihum, damit sich niemand hinter den anderen ausruht.
        protected Kaempe Reihum() { var l = Kaempe.Alle; for (int i = 0; i < l.Count; i++) { var k = l[reihum++ % l.Count]; if (!k.tot) return k; } return Sp; }
        protected void Offen(float dauer) { schockT = Mathf.Max(schockT, dauer); tatT = Mathf.Max(tatT, dauer); figur.Lauf("Lauern"); Spiel.I.ui.Zahl(Brust + Vector3.up, "offen", new Color(1, .85f, .5f), true); }
        /// Nach jeder Tat aufrufen, sonst läuft die Pause schon während der Tat ab, und er kommt nie vom Fleck.
        protected void Verschnaufe(float ab, int t) => pause = tatT * Spiel.I.N.takt * (t == 3 ? 1.5f : t == 2 ? 1.2f : 1) + (ab > 4.5f ? .9f : .15f);
        protected override void Eigen(float dt, int t) { if (arme != tatT > .15f) figur.Arme(arme = !arme); }
        protected int Wache() { int n = 0; foreach (var g in Alle) if (g != this && !g.tot && !g.friedlich && g.wach && !g.Nebensache) n++; return n; }
        /// Wo man jetzt stehen sollte, wenn es einen solchen Ort gibt. Danach richtet sich nur die Messung.
        public virtual bool Botziel(Vector3 p, out Vector3 ort) { ort = p; return false; }

        /// Keiner von ihnen stirbt durch die Klinge. Was stattdessen geschieht, steht in Ende.
        protected override bool Rettung()
        {
            leben = 1; if (aus) return true; aus = true; friedlich = true; brandT = 0; tatT = 99; weg = 0; figur.gameObject.SetActive(true); foreach (var z in FindObjectsByType<Zone>()) if (z.Feindlich) Destroy(z.gameObject); foreach (var g in Alle.ToArray()) if (g != this && !g.tot && g.wach && !g.Nebensache) g.Treffe(new Schlag { schaden = 99999, von = Sp });
            figur.Arme(true); figur.Tat("Getroffen", .5f); Ton.Spiele("ElbAufgabe", transform.position); Spiel.I.Halt(.3f); Spiel.I.Wackle(.6f); Spiel.I.Besiegt(this); if (figur.waffe) figur.waffe.SetActive(false); Ende(); return true;
        }
        /// Muss am Schluss Spiel.I.MutterBesiegt(Beuteort) rufen.
        protected abstract void Ende();
        protected void Dann(float t, System.Action a) => Spiel.I.Spaeter(t, () => { if (this) a(); });
        /// Ein Ring, der von einem Ort nach außen läuft. Man rollt hindurch.
        protected void Ring(Vector3 m, float von, float tempo, float dauer, float mal, Color c)
        {
            float R = von, bild = 0; var traf = new HashSet<Kaempe>(); Spiel.I.Jeden(dauer, dt =>
            {
                if (!Geht) return; R += tempo * dt; bild -= dt; if (bild <= 0) { bild = .05f; Wirkung.Zeichne(Zeichen.Siegel, m, R, c * 1.3f, .22f); } for (int q = 0; q < 4; q++) { var o = m + Quaternion.Euler(0, Random.value * 360, 0) * Vector3.forward * R; if (G.Frei(o)) Wirkung.Glut(o + Vector3.up * .3f, c, 1, .15f, .7f, .4f, 1.4f); }
                Jeder(() => { if (traf.Contains(Sp)) return; var z = Sp.transform.position - m; z.y = 0; if (Mathf.Abs(z.magnitude - R) > .5f) return; traf.Add(Sp); if (Sp.Unverwundbar) Sp.Entgangen(this); else Verletze(mal, z.normalized * 7); });
            });
        }
    }
}
