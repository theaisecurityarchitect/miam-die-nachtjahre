using UnityEngine;

namespace Nachtjahre
{
    /// Die Kämpfer von Mornosto und aus den Stollen: Ketten, die ziehen, Balken, die brechen, und einer, der nur hört.
    public partial class Gegner
    {
        Vector3 gehoert; bool ratlos;
        /// Zieht den Helden zu einem Punkt. Wer gerade rollt, ist nicht zu halten.
        protected void Zerre(Kaempe k, Vector3 ziel, float dauer) => Spiel.I.Jeden(dauer, dt => { if (!this || !k || k.tot || k.Unverwundbar) return; var z = ziel - k.transform.position; z.y = 0; if (z.magnitude > .3f) k.Schub(z.normalized * Mathf.Min(z.magnitude, 30 * dt)); });
        /// Eine gerade Bahn, an deren Ende ein Haken sitzt. Gibt zurück, wen sie gefasst hat.
        protected Kaempe Kette(Vector3 von, Vector3 r, float weit, float halb)
        {
            Ton.Spiele("Kettenwurf", von, .8f); Wirkung.Band(von + Vector3.up * 1.2f, von + r * weit + Vector3.up * .9f, .09f, new Color(.75f, .72f, .68f), .4f); for (float s = 1; s < weit; s += 1.1f) Wirkung.Funken(von + r * s + Vector3.up, new Color(1f, .82f, .6f), 1, 2);
            Kaempe wer = null; float vorn = weit + .4f; Jeder(() => { var z = Sp.transform.position - von; z.y = 0; float l = Vector3.Dot(z, r); if (l > 0 && l < vorn && Mathf.Abs(Vector3.Dot(z, Vector3.Cross(Vector3.up, r))) < halb + .3f && !Sp.Unverwundbar) { vorn = l; wer = Sp; } }); return wer;
        }
        protected float Freiweit(Vector3 von, Vector3 r, float weit) { float s = 1; while (s < weit && G.Frei(von + r * s)) s += .5f; return s; }

        bool Kettenwurf(Vector3 r, float ab, bool sicht)
        {
            if (!sicht || pause > 0 || ab > d.reichweite) return false; pause = d.takt * Random.Range(1f, 1.3f); tatT = 1.35f; const float Vor = .62f, Halb = .42f; if (Fehlt()) r = Quaternion.Euler(0, Random.Range(-25, 25), 0) * r; var von = transform.position; float weit = Freiweit(von, r, d.reichweite + 1); figur.Tat("Rufen", Vor + .2f); Wirkung.Zeichne(Zeichen.Warnbahn, von + r * weit / 2, Halb, Rotwarn, Vor, Quaternion.LookRotation(r).eulerAngles.y, 0, weit / 2);
            Spiel.I.Spaeter(Vor, () => { if (!Kann) return; figur.Tat("Stoss", .4f); var wer = Kette(von, r, weit, Halb); if (!wer) return; Spiel.I.ui.Zahl(wer.Brust + Vector3.up * .8f, "herangezogen", new Color(1f, .8f, .5f), false); Fuer(wer, () => Verletze(.6f, Vector3.zero)); Zerre(wer, von + r * 1.7f, .3f); Spiel.I.Spaeter(.5f, () => { if (Kann) Hieb(r); }); }); return true;
        }

        /// Drei Balken über dem Helden. Was herunterkommt, fragt nicht, zu wem man gehört.
        bool Balkenschlag(Vector3 r, float ab, bool sicht)
        {
            if (!sicht || pause > 0 || ab > d.reichweite) return false; pause = d.takt * Random.Range(1f, 1.3f); tatT = 1.3f; blick = r; figur.Tat("Schnitt3", .8f);
            Spiel.I.Spaeter(.4f, () => { if (!Kann) return; Ton.Spiele("Balkenbruch", transform.position, .8f); Spiel.I.Wackle(.25f); int n = elite != null ? 4 : 3; for (int i = 0; i < n; i++) { var q = Random.insideUnitCircle * (i == 0 ? .4f : 3.4f); var o = Sp.transform.position + (i == 1 ? Sp.blick * 2.2f : Vector3.zero) + new Vector3(q.x, 0, q.y); if (G.Frei(o)) Beschuss.Wurf(o, 1.9f, 1.05f + i * .28f, schaden, this, false); } }); return true;
        }

        /// Er trägt eine Binde. Wer still steht, ist für ihn nicht da, und er geht dorthin, wo er zuletzt etwas gehört hat.
        bool Lauscht(float dt, Vector3 r, float ab)
        {
            if (!Sp.Lautlos || ab < 1.5f) { if (ratlos) { ratlos = false; Spiel.I.ui.Zahl(Brust + Vector3.up * .8f, "!", new Color(1f, .5f, .4f), true); } gehoert = Sp.transform.position; return false; }
            if (!ratlos) { ratlos = true; Ton.Spiele("Lauschen", transform.position, .7f); Spiel.I.ui.Zahl(Brust + Vector3.up * .8f, "horcht", new Color(.7f, .8f, 1f), false); Spiel.I.LauscherErklaert(); var q = Random.insideUnitCircle * 3.2f; var o = gehoert + new Vector3(q.x, 0, q.y); if (G.Frei(o)) gehoert = o; }
            var z = gehoert - transform.position; z.y = 0; if (z.magnitude < .6f) { Ruh(); return true; } blick = Vector3.Slerp(blick, z.normalized, dt * 6); transform.position = G.Bewege(transform.position, z.normalized * d.tempo * .4f * dt, radius * .8f); figur.Lauf("Gehen", .9f); return true;
        }

        /// Die Kette ist auf, oder oben hat jemand etwas Besseres versprochen als hier unten.
        public void LassLos() { if (!tot && !friedlich) Ergib(); }
    }

    public partial class Drache
    {
        /// Der Drache selbst, einmal quer über den Platz. frueh: wie weit vor der Mitte er zu speien beginnt.
        public static void Vorbeiflug(Vector3 ueber, Vector3 richtung, float g, float dauer, float hoch)
        { if (Funk.Dran) Netz.Neu(Post.Vorbeiflug).V(ueber).V(richtung).F(g).F(dauer).F(hoch).Fest(); using var _still = Funk.Still();
            var o = new GameObject("Vorbeiflug"); o.transform.SetParent(Spiel.I.hallen.transform, false); var d = Baue(o.transform, g, new Color(1f, .52f, .16f) * 2); d.Lege(Lage.Fliegt, true); d.spreiz = 1; d.Speie(dauer); richtung.y = 0; richtung.Normalize(); const float Weit = 24; float s = -Weit; o.transform.rotation = Quaternion.LookRotation(richtung); o.transform.position = ueber + richtung * s + Vector3.up * hoch; Ton.Spiele("Fluegel", ueber, .9f);
            Spiel.I.Jeden(dauer, dt => { if (!o) return; s += dt * Weit * 2 / dauer; float k = s / Weit; o.transform.position = ueber + richtung * s + Vector3.up * (hoch + 5 * k * k); }); Spiel.I.Spaeter(dauer + .1f, () => { if (o) Destroy(o); });
        }
    }

    /// Ein brennender Streifen, der liegen bleibt.
    public class Brandstreifen : MonoBehaviour
    {
        Vector3 r, quer; float halb, lang, t, takt, schaden; Hallen h;
        public static Brandstreifen Lege(Vector3 m, Vector3 r, float halb, float lang, float dauer, float schaden)
        { if (Funk.Dran) Netz.Neu(Post.Brand).V(m).V(r).F(halb).F(lang).F(dauer).F(schaden).Fest(); using var _still = Funk.Still();
            var o = new GameObject("Brandstreifen"); o.transform.SetParent(Spiel.I.hallen.transform, false); o.transform.position = m; var b = o.AddComponent<Brandstreifen>(); b.r = r; b.quer = Vector3.Cross(Vector3.up, r); b.halb = halb; b.lang = lang; b.t = dauer; b.schaden = schaden; b.h = Spiel.I.hallen; b.takt = .6f;
            Wirkung.Zeichne(Zeichen.Warnbahn, m, halb, new Color(1f, .34f, .08f), dauer, Quaternion.LookRotation(r).eulerAngles.y, 0, lang); int n = Mathf.Clamp(Mathf.RoundToInt(lang / 3), 1, 4); for (int i = 0; i < n; i++) { var p = m + r * ((i + .5f) / n * 2 - 1) * lang; if (!b.h.gitter.Frei(p)) continue; Wirkung.Flamme(o.transform, p - m + Vector3.up * .2f, 1.5f); var l = new GameObject("Schein").AddComponent<Light>(); l.transform.SetParent(o.transform, false); l.transform.localPosition = p - m + Vector3.up * 1.8f; l.type = LightType.Point; l.color = new Color(1f, .50f, .20f); l.intensity = 34; l.range = 9; } return b;
        }
        /// Die brennende Fläche: Mitte, Drehung, halbe Breite, halbe Länge.
        public (Vector3 m, Quaternion q, float b, float l) Flaeche => (transform.position, Quaternion.LookRotation(r), halb, lang);
        public bool Drin(Vector3 p, float luft = 0) { var z = p - transform.position; z.y = 0; return Mathf.Abs(Vector3.Dot(z, r)) < lang + luft && Mathf.Abs(Vector3.Dot(z, quer)) < halb + luft; }
        void Update()
        {
            float dt = Time.deltaTime; if (dt <= 0) return; t -= dt; if (t <= 0) { Destroy(gameObject); return; } for (int i = 0; i < 2; i++) { if (Random.value > dt * lang * halb * 1.1f) continue; var p = transform.position + r * Random.Range(-lang, lang) + quer * Random.Range(-halb, halb); if (h.gitter.Frei(p)) Wirkung.Glut(p + Vector3.up * .3f, new Color(1f, .46f, .13f), 2, .3f, .9f, .7f, 1.8f); }
            takt -= dt; if (takt > 0) return; takt = .5f; var sp = Spiel.I.spieler; if (sp && !sp.tot && Drin(sp.transform.position, .1f)) sp.Treffe(new Schlag { schaden = schaden, element = "feuer", zustand = .2f });
        }
    }
}
