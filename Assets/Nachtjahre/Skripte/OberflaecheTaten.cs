using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UIElements;

namespace Nachtjahre
{
    /// Bis zu drei Bewährungen, die der Spieler in der Kampfanzeige sehen will. Gehört zum Spielstand.
    public partial class Held { public List<string> angeheftet = new(); }

    /// Bewährungen: was man tun muss, bevor man eine Fähigkeit lernen darf. Angeheftete stehen klein in der Kampfanzeige, vollbrachte werden gefeiert.
    public partial class Oberflaeche
    {
        const int MaxHefte = 3; class Tatzeile { public VisualElement e, bild; public Label name, zahl; public Tatring ring; public string id; public int ist = -1; public bool doppelt; }
        readonly Tatzeile[] tatzeilen = new Tatzeile[MaxHefte]; VisualElement tatMeldung; readonly Queue<(string id, int nr)> vollbracht = new(); float tatT; Held gehoert;

        /// Gaben und alles ohne Bewährung haben das Ziel 0
        bool HatTat(string id) => H.TatZiel(id) > 0;
        static string Tattext(Faehigkeit f) => string.IsNullOrEmpty(f.tat?.text) ? "Bewähre dich im Kampf." : f.tat.text;

        VisualElement BaueTaten()
        {
            var l = E("tatenliste"); for (int i = 0; i < MaxHefte; i++) { var z = tatzeilen[i] = new Tatzeile { bild = E("tatbild"), name = L("", "tatname"), zahl = L("", "tatzahl") }; z.e = E("tatzeile", z.bild, E("tatzeilentext", z.name, z.zahl)); z.e.style.display = DisplayStyle.None; l.Add(z.e); } return l;
        }
        /// Viermal in der Sekunde. Schreibt nur, was sich geändert hat.
        void Tatenliste()
        {
            for (int i = 0; i < MaxHefte; i++)
            {
                var z = tatzeilen[i]; string id = i < H.angeheftet.Count ? H.angeheftet[i] : null; if (z.id != id) { z.id = id; z.ist = -1; z.bild.Clear(); z.e.style.display = id == null ? DisplayStyle.None : DisplayStyle.Flex; if (id != null) { var f = AlleFaehigkeiten(H.Klasse).FirstOrDefault(x => x.id == id); if (f == null) { H.angeheftet.RemoveAt(i); return; } z.name.text = f.name; z.doppelt = f.tat != null && f.tat.dazuZahl > 0; z.bild.Add(FaehigkeitBild(f)); z.bild.Add(z.ring = new Tatring(0, Daten.I.ElementFarbe(f.element))); } }
                if (id == null) continue; int n = H.TatStand(id); if (n == z.ist && !z.doppelt) continue; z.ist = n; int ziel = H.TatZiel(id); z.ring.Setze(n / (float)Mathf.Max(1, ziel)); Text(z.zahl, H.TatText(id));
            }
        }
        void Hefte(Knoten k)
        {
            if (k.f == null || H.RangGelernt(k.id) > 0 || !HatTat(k.id) || H.TatVollbracht(k.id)) { Hinweis("Hier gibt es keine offene Bewährung"); return; } if (H.angeheftet.Remove(k.id)) { Ton.Klick(); Oeffne(offen); Hinweis("Nicht mehr angeheftet"); return; }
            if (H.angeheftet.Count >= MaxHefte) { Hinweis("Mehr als drei Bewährungen lassen sich nicht anheften"); return; } H.angeheftet.Add(k.id); Ton.Klick(); Oeffne(offen); Hinweis("Angeheftet: Du siehst den Fortschritt im Kampf");
        }

        // ------------------------------------------------------------ Meldung
        /// Beim Betreten jeder Halle: hört dem Helden zu, der gerade spielt
        void Hoere() { if (gehoert == H) return; if (gehoert != null) { gehoert.Vollbracht -= Vollbracht; gehoert.Geuebt -= Geuebt; } gehoert = H; vollbracht.Clear(); tatT = 0; tatMeldung.AddToClassList("weg"); H.Vollbracht += Vollbracht; H.Geuebt += Geuebt; }
        void Vollbracht(string id) { H.angeheftet.Remove(id); vollbracht.Enqueue((id, 0)); }
        void Geuebt(string id, int nr) => vollbracht.Enqueue((id, nr));
        void Meldetakt()
        {
            if (Offen) return; if (tatT > 0) { tatT -= Time.unscaledDeltaTime; if (tatT < .5f) tatMeldung.AddToClassList("weg"); return; } if (vollbracht.Count == 0 || titelT > .2f) return; var (id, nr) = vollbracht.Dequeue(); var f = AlleFaehigkeiten(H.Klasse).FirstOrDefault(x => x.id == id); if (f == null) return;
            tatT = 5.2f; tatMeldung.Clear(); var c = Daten.I.ElementFarbe(f.element); tatMeldung.Add(E("tatsiegel", new Schimmer(Zier.A(Color.Lerp(c, Zier.Gold, .4f), .9f), "tatschein"), FaehigkeitBild(f, "tatsiegelbild"), new Tatring(1, c))); tatMeldung.Add(E("tatworte", L(nr == 0 ? "Bewährung bestanden" : $"{f.name}: Prägung frei", "tatkopf"), L(nr == 0 ? f.name : f.praegungen[nr - 1].name, "tatgross"), new Trennblatt(), new Griffzeile(nr > 0 ? "Durch Übung gemeistert {Koennen}" : H.KoennenPunkte > 0 ? "Jetzt darfst du sie lernen {Koennen}" : "Lerne sie mit dem nächsten Punkt {Koennen}", "tatfuss"))); Still(tatMeldung); tatMeldung.RemoveFromClassList("weg"); Ton.Spiele("Segen", S.transform.position); Wirkung.Funken(S.Brust, Color.Lerp(c, Color.white, .4f) * 2, 18, 5);
        }
    }
}
