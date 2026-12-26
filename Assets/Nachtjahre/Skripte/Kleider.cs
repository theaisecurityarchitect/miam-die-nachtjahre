using UnityEngine;

namespace Nachtjahre
{
    /// Zeigt getragene Ausrüstung am Körper: Teile, Prachtstufe, Leuchten.
    public static class Kleider
    {
        /// Gleicht das Aussehen der Figur mit der Ausrüstung ab. Darf oft gerufen werden, ändert nur Neues.
        public static void Ziehe(Figur f, Held h) { if (h != null && Garderobe.Von(f) is { } g) g.Ziehe(h); }
        /// Volle Ausstattung ohne Helden, für Titel und Klassenwahl: alle Plätze im Stil der Klasse. pracht 0 zeigt das Grundkleid.
        public static void Zeige(Figur f, int pracht, Color schein) { if (Garderobe.Von(f) is { } g) g.Zeige(pracht, schein); }
        /// Leuchtfarbe eines Stücks
        public static Color Leuchtfarbe(Stueck s) => s.Schein;
    }
}
