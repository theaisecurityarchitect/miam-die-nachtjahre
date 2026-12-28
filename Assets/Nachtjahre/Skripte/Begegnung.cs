using System;
using UnityEngine;

namespace Nachtjahre
{
    /// Jemand, der nicht kämpft, sondern etwas wissen will. Ansprechen, antworten, die Antwort bleibt.
    public class Begegnung : Ding
    {
        string ruf, titel, text; string[] antworten; Action<int> wahl; Figur figur; bool fertig; object kreis, strahl; Vector3 weg; float gehT;
        public override bool Nutzbar => !fertig; public override string Text => ruf;

        public static Begegnung Stelle(string gestalt, string haltung, Vector3 p, string ruf, string titel, string text, string[] antworten, Action<int> wahl)
        {
            var h = Spiel.I.hallen; var o = new GameObject(titel); o.transform.SetParent(h.transform, false); p = h.gitter.Schiebe(p, .5f); o.transform.position = p; var b = o.AddComponent<Begegnung>(); b.griff = 1.2f; b.ruf = ruf; b.titel = titel; b.text = text; b.antworten = antworten; b.wahl = wahl;
            b.figur = Kleiderkammer.Zieh(gestalt, o.transform); if (b.figur.waffe) b.figur.waffe.SetActive(false); b.figur.Lauf(haltung); b.Blicke(Spiel.I.spieler.transform.position); Leib.An(o);
            var c = new Color(1f, .86f, .58f); b.kreis = Wirkung.Zeichne(Zeichen.Siegel, p, 1.5f, c * .8f, 1, 0, 0, 0, null, true); b.strahl = Wirkung.Zeichne(Zeichen.Strahl, p, .45f, c * .7f, 1, 0, 0, 4.5f, null, true); Wirkung.Glut(p + Vector3.up, c, 14, .6f, .6f, .9f, 1.2f); return b;
        }
        void Blicke(Vector3 o) { var r = o - transform.position; r.y = 0; if (r.sqrMagnitude > .01f) transform.rotation = Quaternion.LookRotation(r); }
        public override void Nutze(Spieler s)
        {
            if (fertig) return; foreach (var g in Gegner.Alle) if (g.wach && !g.tot && !g.friedlich && !g.Nebensache && !g.Ahnungslos && (g.transform.position - transform.position).sqrMagnitude < 100) { Spiel.I.ui.Hinweis("Erst die Klingen, dann die Worte"); return; }
            Blicke(s.transform.position); Spiel.I.ui.Frage(titel, text, antworten, n => { fertig = true; Wirkung.Ende(kreis); Wirkung.Ende(strahl); Ton.Spiele("Segen", transform.position, .5f); wahl(n); Spiel.I.Sichern(); });
        }
        /// Geht davon, bis niemand mehr hinsieht.
        public void Geh(Vector3 richtung, bool rennt = false) { richtung.y = 0; weg = richtung.normalized * (rennt ? 5.4f : 1.7f); gehT = rennt ? 3 : 6; figur.Lauf(rennt ? "Rennen" : "Gehen", 1.05f); }
        /// Bleibt und setzt sich, mit dem Gesicht zum Feuer.
        public void Bleibe(Vector3 feuer) { Blicke(feuer); figur.Lauf("Lauern", .6f); }
        public void Verschwinde() { Wirkung.Rauch(transform.position + Vector3.up, new Color(.05f, .05f, .08f, .8f), 10, .5f, 1.5f); Destroy(gameObject); }
        void Update()
        {
            if (gehT <= 0) return; float dt = Time.deltaTime; gehT -= dt; var p = Spiel.I.hallen.gitter.Bewege(transform.position, weg * dt, .4f); if ((p - transform.position).sqrMagnitude > 1e-7f) transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(p - transform.position), dt * 8); transform.position = p; if (gehT <= 0) Verschwinde();
        }
        protected override void OnDisable() { base.OnDisable(); Wirkung.Ende(kreis); Wirkung.Ende(strahl); }
    }
}
