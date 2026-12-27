using System;
using System.Linq;
using UnityEngine;
using UnityEngine.UIElements;

namespace Nachtjahre
{
    /// Tafel für die Schwierigkeit: vier Nächte untereinander, darunter die zehn Sternlosen. Erreichbar aus der Rast, nach einem Tod, in der Heldenwahl und beim neuen Helden.
    public partial class Oberflaeche
    {
        int wahlNacht = Nacht.Normal; Button nachtKnopf;
        /// Für wen gerade gewählt wird: den Helden im Spiel, den aus der Heldenwahl oder den, der erst entsteht.
        Held Nachtheld => Spiel.I.InHalle ? Spiel.I.held : heldInfo?.panel != null && heldPlatz > 0 ? helden[heldPlatz] : null;
        int NachtIst => Nachtheld?.nacht ?? wahlNacht; int NachtFrei => Nachtheld?.nachtFrei ?? Nacht.Offen;
        Button Nachtknopf(string klasse = null) => nachtKnopf = Rueck("Nacht", K("Nacht: " + Nacht.Von(NachtIst).name, () => Oeffne("Nacht"), klasse));
        void SetzeNacht(int n)
        {
            if (Spiel.I.InHalle) Spiel.I.SetzeNacht(n); else if (Nachtheld is { } h) { h.nacht = Mathf.Clamp(n, 0, h.nachtFrei); var t = Held.Gespielt(h.platz); h.Speichern(); Held.Stelle(h.platz, t); } else wahlNacht = Mathf.Clamp(n, 0, Nacht.Offen); if (nachtKnopf?.panel != null) nachtKnopf.text = "Nacht: " + Nacht.Von(NachtIst).name;
        }
        void NachtZurueck() { if (!Spiel.I.InHalle) Schliesse(); else Oeffne(Spiel.I.spieler.tot ? "Gefallen" : "Menü"); }

        void Nachttafel()
        {
            var t = E("tafel nachttafel", L("Wie schwer soll die Nacht sein?", "tafelkopf")); int ist = NachtIst, frei = NachtFrei; bool gast = Netz.Gast && Netz.An, fest = gast || Spiel.I.InHalle && Spiel.I.NachtFest;
            var name = L("", "nachtname"); var text = L("", "infotext"); var zahlen = L("", "infowerte"); void Zeig(int n) { var s = Nacht.Von(n); name.text = s.name; text.text = n > frei ? Nacht.Schluessel(n) : s.text; zahlen.text = Nacht.Zeile(n); }
            Button B(int n, string auf, string klasse)
            {
                var b = new Button(() => { if (n > frei || fest) { Ton.Spiele("Klick", Vector3.zero, .3f); Zeig(n); return; } Ton.Klick(); SetzeNacht(n); Oeffne("Nacht"); }) { name = "nacht" + n }; foreach (var k in klasse.Split(' ')) b.AddToClassList(k); b.EnableInClassList("gewaehlt", n == ist); b.EnableInClassList("zu", n > frei || fest && n != ist);
                if (n > frei) b.Add(Bild("Zeichen/schloss", SchlossP, new Color(.62f, .60f, .56f), "nachtschloss")); b.Add(L(auf, "nachtzeile")); b.RegisterCallback<PointerEnterEvent>(_ => Zeig(n)); b.RegisterCallback<PointerLeaveEvent>(_ => Zeig(ist)); b.RegisterCallback<FocusInEvent>(_ => { if (Geraet.Pad) Zeig(n); }); return b;
            }
            for (int n = 0; n < Nacht.Sternlos; n++) t.Add(B(n, Nacht.Von(n).name, "nachtknopf")); var r = E("sternlosreihe"); for (int n = Nacht.Sternlos; n <= Nacht.Hoechste; n++) r.Add(B(n, Nacht.Von(n).name.Split(' ').Last(), "nachtknopf rund")); t.Add(L("Sternlose Nächte", "gruppe")); t.Add(r);
            t.Add(E("nachtinfo", name, text, zahlen)); if (fest) t.Add(L(gast ? "Du bist zu Gast. Die Nacht bestimmt, wer die Halle geöffnet hat." : "Solange der Endgegner lebt, bleibt die Nacht, wie sie ist.", "infountertitel")); t.Add(K("Zurück", NachtZurueck, "gross")); Zeig(ist); wunsch = "nacht" + ist; platzNr = -1; tafel.Add(t);
        }
    }
}
