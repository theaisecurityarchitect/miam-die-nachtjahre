using System;
using System.Collections.Generic;
using System.Linq;
using Unity.Scripting.LifecycleManagement;
using UnityEngine;

namespace Nachtjahre
{
    [Serializable] public class Wert { public string wert; public float zahl; }
    [Serializable] public class WertArt { public string id, name; public bool prozent; }
    [Serializable] public class Element { public string id, name, farbe, zustand; public int seite; }
    [Serializable] public class BuergeD { public string valunas, verwandt, fremd; }
    [Serializable] public class Haus { public string id, name, art, bedeutung, spruch, steht, lage, farbe, farbe2, erbe, erbeText, ausloeser, wirkung, element, wappen, anfang; public float zahl; public bool verwandteUnten; public Wert[] werte; }
    [Serializable] public class GegnerD { public string id, name, figur, verhalten, text, element; public float leben, schaden, tempo, reichweite, takt, ep, groesse; public int abHalle, gewicht, rudel; public string gebiet, herrin, gang, ruhe, farbe, schuss, laut, tod; public float gangTempo; public bool schirm; }
    /// Ein spielbarer Ort: Texte, Bausatz, Klang. Listen gelten je Strecke, das letzte Wort bleibt.
    [Serializable] public class Gebiet { public string id, akt, jahr, vorsilbe, ziel, zielkopf, entzuenden, rasten, erwachen, halten, torOffen, musik, musikBoss, klang, schritt, feinde; public int von, zahl, vorlauf, ab, abzug; public string[] orte, torText, zweig, rest, sieg, siegText, weiter, stimmeAnfang, textAnfang, stimmeBoss, textBoss, stimmeSieg, textSieg; public static string W(string[] l, int strecke) => l[Mathf.Min(strecke, l.Length - 1)]; public string Ort(int strecke) => strecke < orte.Length ? orte[strecke] : $"{orte[^1]} · {strecke + 1}. Halle"; }
    [Serializable] public class EliteD { public string id, name, text, farbe; }

    /// Alle Spieldaten. Quelle ist Werkzeuge/daten.py, hier wird nur gelesen.
    [Serializable, NoAutoStaticsCleanup]
    public partial class Daten
    {
        public WertArt[] werte; public Element[] elemente; public Haus[] haeuser; public KlasseD[] klassen; public GegnerD[] gegner; public EliteD[] elite; public Gebiet[] gebiete;
        public Stern[] sterne; public Seltenheit[] seltenheiten; public Grundstueck[] grund; public Zusatz[] zusaetze; public Ueberliefert[] ueberliefert;

        static Daten _i;
        public static Daten I => _i ??= JsonUtility.FromJson<Daten>(Resources.Load<TextAsset>("Daten/Spieldaten").text);

        public static readonly string[] Plaetze = { "Waffe", "Helm", "Schultern", "Rüstung", "Handschuhe", "Gürtel", "Stiefel", "Umhang", "Amulett", "Ring", "Ring 2" };
        public BuergeD buergen;
        /// Warum ein Haus für eine bürgt, die unten geboren ist
        public string Buergschaft(Haus h) => h.id == "valunas" ? buergen.valunas : h.verwandteUnten ? buergen.verwandt : buergen.fremd;
        public Haus HausVon(string id) => Array.Find(haeuser, h => h.id == id) ?? haeuser[^1];
        public KlasseD KlasseVon(string id) => Array.Find(klassen, k => k.id == id) ?? klassen[0];
        public Gebiet Ort(string id) => Array.Find(gebiete, g => g.id == id); public Gebiet GebietVon(int halle) => gebiete.Last(g => g.von <= halle); public GegnerD Gegner(string id) => Array.Find(gegner, g => g.id == id);
        public Element ElementVon(string id) => Array.Find(elemente, e => e.id == id) ?? elemente[0];
        public static Color Farbe(string hex) => ColorUtility.TryParseHtmlString(hex, out var c) ? c : Color.white;
        public Color ElementFarbe(string id) => Farbe(ElementVon(id).farbe);

        static readonly System.Globalization.CultureInfo De = new("de-DE");
        public string Text(Wert w)
        {
            var a = Array.Find(werte, x => x.id == w.wert); if (a == null) return $"{(w.zahl >= 0 ? "+" : "")}{w.zahl.ToString("0.#", De)} {w.wert}";
            string z = a.prozent ? $"{(w.zahl * 100).ToString("0.#", De)} %" : w.zahl.ToString("0.#", De);
            return (w.zahl >= 0 ? "+" : "") + z.Replace("-", "−") + " " + a.name;
        }
        public string Text(IEnumerable<Wert> l) => string.Join("\n", l.Select(Text));
    }

    /// Summe aller Werte eines Wesens.
    public class Werte
    {
        readonly Dictionary<string, float> w = new();
        public float this[string k] { get => w.TryGetValue(k, out var v) ? v : 0; set => w[k] = value; }
        public void Plus(IEnumerable<Wert> l) { foreach (var x in l) this[x.wert] += x.zahl; }
    }
}
