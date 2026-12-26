using System.Collections.Generic;
using UnityEngine;

namespace Nachtjahre
{
    /// Was an einem Feind haftet und nicht zu den Grundzuständen gehört: Fluch, Gift, Zeichen, das letzte Element.
    public class Mal
    {
        public Gegner g; public Faehigkeit f; public float t, mehr, schwach, scharf, verbunden, bruch, vollstreckt, vollstreckT; public bool springt; public string farbe;
        /// Gift: Schaden je Sekunde als Anteil des Grundschadens, Restdauer, Takt
        public float gift, giftT, giftTakt;
        /// Frist: wiederholt am Ende, was der Feind in dieser Zeit verloren hat. rost: Anteil der Rüstung, der fehlt.
        public float frist, fristT, fristLeben, fristSumme, rost; public Faehigkeit fristF; public bool fristErbt; public object fristBild;
        /// striche: Zählwerk mehrfacher Treffer. haltT: wie lange der Feind mit einem Zustand in der Nähe ist. treffT: letzter eigener Schlag.
        /// Offene Wunde: Schaden je Sekunde und Kerbe, wie viele Kerben, Restdauer, Takt
        public float wunde, wundeT, wundeTakt; public int kerben; public bool Blutet => wundeT > 0;
        public int striche, stempel; public float haltT, treffT, gesellT, schlafT, glutT, still, stillT, wachT; public bool gehalten;
        /// Letztes eigenes Element, das den Feind getroffen hat, für Reaktionen
        public string element; public float elementT, reaktT; public object bild;
        public void Leere() { g = null; f = null; t = mehr = schwach = scharf = verbunden = bruch = vollstreckt = vollstreckT = gift = giftT = giftTakt = elementT = reaktT = frist = fristT = fristSumme = rost = haltT = treffT = gesellT = schlafT = glutT = still = stillT = wachT = wunde = wundeT = wundeTakt = 0; striche = stempel = kerben = 0; springt = fristErbt = gehalten = false; fristF = null; if (fristBild != null) { Wirkung.Ende(fristBild); fristBild = null; } element = null; if (bild != null) { Wirkung.Ende(bild); bild = null; } }
        public bool Verflucht => t > 0; public bool Vergiftet => giftT > 0; public bool Befristet => fristT > 0;
    }

    /// Alle Male eines Helden. Einträge kommen aus einem Vorrat.
    public class Male
    {
        readonly Dictionary<Gegner, Mal> nach = new(); readonly List<Mal> liste = new(); readonly Stack<Mal> frei = new(); public List<Mal> Liste => liste;
        public Mal Von(Gegner g) => g && nach.TryGetValue(g, out var m) ? m : null;
        public Mal Fuer(Gegner g) { if (nach.TryGetValue(g, out var m)) return m; m = frei.Count > 0 ? frei.Pop() : new Mal(); m.g = g; nach[g] = m; liste.Add(m); return m; }
        public void Weg(Mal m) { if (!ReferenceEquals(m.g, null)) nach.Remove(m.g); liste.Remove(m); m.Leere(); frei.Push(m); }
        public void Alle_Weg() { for (int i = liste.Count - 1; i >= 0; i--) Weg(liste[i]); }
    }
}
