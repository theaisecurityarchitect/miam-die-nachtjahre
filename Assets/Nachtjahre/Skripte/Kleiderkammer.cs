using System;
using System.Collections.Generic;
using UnityEngine;

namespace Nachtjahre
{
    /// Gestalten der Akte V bis VII. Hat Figurenbau eine eigene Figur dieses Namens, wird sie genommen, sonst eine vorhandene in anderer Farbe.
    [Unity.Scripting.LifecycleManagement.NoAutoStaticsCleanup] public static class Gestalten
    {
        static readonly Dictionary<string, (string figur, string farbe)> ersatz = new()
        {
            ["Hausloser"] = ("Klinge", "#6A563C"), ["Dachschuetze"] = ("Bogenschütze", "#262C40"), ["Blutschwur"] = ("Wache", "#9A1C14"), ["Blutklinge"] = ("Klinge", "#B4180E"), ["Schattenklinge"] = ("Klinge", "#16131F"), ["Bannertraegerin"] = ("Priesterin", "#9A1C14"),
            ["Stiller"] = ("Heilerin", "#57524A"), ["Messertaenzerin"] = ("Klinge", "#74407C"), ["Hofwache"] = ("Wache", "#D0C090"), ["Duellant"] = ("Klinge", "#3A4C9A"), ["Giftmischerin"] = ("Heilerin", "#41602A"),
            ["Sercandur"] = ("Taurklinge", ""), ["Lomacil"] = ("Narion", "#3C4488"), ["Ambarwen"] = ("Priesterin", "#D8B65C"), ["Trauernde"] = ("Heilerin", "#DAD6CE"), ["Bote"] = ("Klinge", "#16131F"), ["Sohn"] = ("Klinge", "#DAD6CE"),
            ["Pechwerfer"] = ("Klinge", "#3A2A20"), ["Schwarzwacht"] = ("Wache", "#1C1A24"), ["Gestrichener"] = ("Taurklinge", "#4A1410"), ["Kettenwerfer"] = ("Schwurhüter", "#3C3834"), ["Mauervoegtin"] = ("Grubenvoegtin", "#2A2038"),
            ["Ausgehungerter"] = ("Klinge", "#4C463C"), ["Stollenschuetze"] = ("Bogenschütze", "#38362E"), ["Lauscher"] = ("Türschatten", "#1A2030"), ["Tiefenklinge"] = ("Klinge", "#241A3C"), ["Stuetzenbrecher"] = ("Breschenschmied", "#4A4038"), ["Schwurbruder"] = ("Wache", "#6A1A14"), ["Schwursprecherin"] = ("Priesterin", "#5A1612"),
            ["Zweiundvierzigster"] = ("Türschatten", "#6A6660"), ["Neunzehnter"] = ("Klinge", "#6E6250"), ["Marschierer"] = ("Wache", "#14161E"), ["Hinabgehender"] = ("Heilerin", "#3A3630"),
            ["Kohlenschwenker"] = ("Heilerin", "#C8702C"), ["Flammentaenzerin"] = ("Fackelklinge", "#D8501C"), ["Vorbeterin"] = ("Priesterin", "#E0B048"), ["Hausklinge"] = ("Klinge", "#8A92A0"), ["Antreiber"] = ("Schwurhüter", "#5A5048"), ["Schuldschreiberin"] = ("Heilerin", "#5C5870"),
            ["ErsterGlutwahrer"] = ("Glutwahrerin", "#D8A038"), ["Zaehlmeister"] = ("Magier", "#8A8478"), ["Almaron"] = ("Magier", "#EDE6D2"), ["Schuerer"] = ("Goblin", "#3A3634"), ["Diener"] = ("Goblin", "#8A8272"), ["Alte"] = ("Goblin", "#8E7F92"), ["Lehrling"] = ("Klinge", "#8A92A0"), ["Orkdiener"] = ("Ork", "#6E6658"),
            ["Nachtschuetze"] = ("Nachtelbschuetze", ""), ["Nachtreiter"] = ("Nachtelbschuetze", "#3A2C5C"), ["Dunkelweberin"] = ("Nachtelbweberin", ""), ["VersunkenerSornion"] = ("Versunkener", "#5B4A2E"),
            ["Scherbenwerfer"] = ("Nachtelbklinge", "#3E5A7C"), ["Fadenruferin"] = ("Nachtelbweberin", "#4C6CB0"), ["HeerNarendur"] = ("Wache", "#A3261C"), ["HeerSornion"] = ("Klinge", "#5B4A2E"),
        };
        public static bool Kennt(string n) => ersatz.ContainsKey(n);
        public static GameObject Vorlage(string n, out string farbe) { farbe = ""; var f = Array.Find(Bestand.I.figuren, x => x && x.name == n); if (f || !ersatz.TryGetValue(n, out var e)) return f ? f : Bestand.I.Figur(n); farbe = e.farbe; return Bestand.I.Figur(e.figur); }
    }

    /// Umgefärbte Stoffe einer Halle. Zwanzig Hauslose tragen denselben Stoff, statt jeder seine eigene Textur.
    public class Kleiderkammer : MonoBehaviour
    {
        readonly Dictionary<string, Material> stoffe = new();
        public static Figur Zieh(string n, Transform eltern, bool gefaerbt = true)
        {
            var v = Gestalten.Vorlage(n, out var farbe); var f = Instantiate(v, eltern).GetComponent<Figur>(); f.Kammer = n; if (n is "Hausklinge" or "Lehrling") farbe = Spiel.Klingenfarbe; if (!gefaerbt || farbe == "") return f;
            var h = Spiel.I.hallen.gameObject; if (!h.TryGetComponent<Kleiderkammer>(out var k)) k = h.AddComponent<Kleiderkammer>();
            if (!k.stoffe.TryGetValue(n, out var m)) { var puppe = Instantiate(v, h.transform).GetComponent<Figur>(); puppe.name = "Schnittpuppe " + n; puppe.Hausfarbe(Daten.Farbe(farbe)); foreach (var r in puppe.GetComponentsInChildren<Renderer>()) if (r.name == "Kleidung") m = r.sharedMaterial; puppe.gameObject.SetActive(false); k.stoffe[n] = m; }
            if (m) foreach (var r in f.GetComponentsInChildren<Renderer>()) if (r.name == "Kleidung") r.sharedMaterial = m; return f;
        }
    }
}
