using UnityEngine;

namespace Nachtjahre
{
    /// In Ungwemar entzündet man nichts. Die drei großen Laternen brennen schon, und man löscht sie. brennt heißt hier: erledigt.
    public partial class Schrein
    {
        bool laterne, geloescht; object laternenschein;
        /// true: Dieser Schrein ist eine Laterne und braucht nichts von dem, was sonst folgt. an: die in der Zuflucht, die nie ausgeht.
        bool Laterne(bool an)
        {
            if (Ge.id != "ungwemar") return false; laterne = true; griff = 1.4f; brennt = an; var c = an ? Hallen.Pilz : Hallen.Nachtlicht; licht = h.Licht(transform.localPosition + Vector3.up * 3.2f, c, hell = an ? 62 : 88, 19); Grafik.Nebenschatten(licht); licht.shadowStrength = .8f; if (!an) laternenschein = Wirkung.Zeichne(Zeichen.Schein, transform.position, 5.5f, c * .30f, 1, 0, 0, 0, null, true); return true;
        }
        /// Das Leuchten im Glas geht aus, ein Rest bleibt, damit man noch sieht, wo man ist.
        void Loesche(bool sofort)
        {
            if (geloescht) return; geloescht = brennt = true; laedt = 0; Wirkung.Ende(laternenschein); var r = GetComponentInChildren<MeshRenderer>(); var l = r.sharedMaterials; for (int i = 0; i < l.Length; i++) if (l[i].name is "Pilzlicht" or "Nachtlicht" or "Glut") { var m = new MaterialPropertyBlock(); m.SetColor("_EmissionColor", l[i].GetColor("_EmissionColor") * .04f); r.SetPropertyBlock(m, i); }
            var q = h.lichter.Find(x => x.licht == licht); if (q != null) q.grund = hell * .12f; if (sofort) return; Ton.Spiele("LaterneAus", transform.position); Wirkung.Rauch(transform.position + Vector3.up * 1.9f, new Color(.20f, .16f, .30f, .8f), 20, .6f, 2.4f, 1.9f); Wirkung.Glut(transform.position + Vector3.up * 1.9f, Hallen.Nachtlicht, 18, .5f, .5f, 1.4f, -.8f); Spiel.I.Entzuendet(this);
        }
    }
}
