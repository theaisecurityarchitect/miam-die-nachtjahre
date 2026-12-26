using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Nachtjahre
{
    /// Kleine Helfer, mit denen die Oberfläche Zahlen, Fähigkeiten und Stücke liest.
    public partial class Oberflaeche
    {
        /// Reihenfolge der Plätze um die Figur: fünf links, fünf rechts, die Waffe unten
        public static readonly string[] Plaetze = { "Helm", "Schultern", "Umhang", "Rüstung", "Handschuhe", "Amulett", "Ring", "Ring 2", "Gürtel", "Stiefel", "Waffe" };

        // ------------------------------------------------------------ Werte lesbar machen, auch wenn eine Kennung unbekannt ist
        static readonly System.Globalization.CultureInfo Deutsch = new("de-DE");
        static WertArt Art(string id) => Array.Find(Daten.I.werte, x => x.id == id);
        static string Zahl(string id, float z, bool vorzeichen) { var a = Art(id); return ((vorzeichen && z >= 0 ? "+" : "") + (a is { prozent: true } ? (z * 100).ToString("0.#", Deutsch) + " %" : z.ToString("0.#", Deutsch))).Replace("-", "−"); }
        static string Wertname(string id)
        {
            var a = Art(id); if (a != null) return a.name; if (id == "rangAlle") return "auf alle Ränge";
            if (id.StartsWith("rang:")) { string f = id[5..]; foreach (var k in Daten.I.klassen) foreach (var x in AlleFaehigkeiten(k)) if (x.id == f) return "Rang " + x.name; return "Rang"; }
            return id switch { "staerke" => "Stärke", "geschick" => "Geschick", "geist" => "Geist", "wille" => "Wille", _ => id };
        }
        static string Wertzeile(Wert w) => $"{Zahl(w.wert, w.zahl, true)} {Wertname(w.wert)}";
        static string Werttext(IEnumerable<Wert> l, float mal = 1) => l == null ? "" : string.Join("\n", l.Select(x => Wertzeile(new Wert { wert = x.wert, zahl = x.zahl * mal })));
        static IEnumerable<Faehigkeit> AlleFaehigkeiten(KlasseD k) => k.weitere == null ? k.faehigkeiten : k.faehigkeiten.Concat(k.weitere);
        static Stein SteinVon(string id) => Daten.I.SteinVon(id);
        static string Guete(int g) => g switch { 1 => "Splitter", 2 => "Stein", _ => "Stern" };
    }
}
