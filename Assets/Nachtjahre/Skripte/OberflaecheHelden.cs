using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UIElements;

namespace Nachtjahre
{
    /// Heldenwahl: zehn Plätze links, der Gewählte steht in seiner eigenen Rüstung am Feuer, rechts steht, wo er geblieben ist.
    public partial class Oberflaeche
    {
        Action losTu; int heldPlatz; bool heldWeg; VisualElement heldInfo; Button heldLoeschen; readonly Held[] helden = new Held[Held.Heldenzahl + 1]; readonly List<(int p, Button b)> heldKn = new();

        /// Ein neuer Held bekommt immer einen leeren Platz. Sind alle belegt, führt der Weg zur Heldenwahl.
        void NeuerPlatz(int p) { if (p == 0) { Zeige("Helden"); wahlName.text = "Alle zehn Plätze sind belegt"; return; } Held.Platz = p; Spiel.I.buehne.Wahl(); Zeige("Wahl"); }

        void BaueHelden()
        {
            Vergiss(); heldKn.Clear(); heldWeg = false; losTu = HeldLos; Spiel.I.buehne.Wahl(); var li = E("wahltafel linkstafel heldentafel", L("Deine Helden", "tafelkopf")); int zuletzt = Spiel.I.held?.platz ?? 0;
            for (int p = 1; p <= Held.Heldenzahl; p++)
            {
                int pp = p; var h = helden[p] = Held.Belegt(p) ? Held.Laden(p) : null; bool leer = !Held.Belegt(p); var b = new Button(() => { Ton.Klick(); if (leer) NeuerPlatz(pp); else if (heldPlatz == pp && h != null) HeldLos(); else WaehleHeld(pp); }) { name = "held" + p }; b.AddToClassList("heldplatz"); b.EnableInClassList("leer", leer);
                if (leer) b.Add(L("Freier Platz", "heldleer"));
                else if (h == null) b.Add(L("Dieser Stand lässt sich nicht lesen", "heldleer"));
                else { b.Add(new Wappen(h.Haus)); b.Add(E("heldtext", L(h.name, "heldrufname"), L($"{h.Klasse.name} · {h.Ort}", "heldort"))); b.Add(L(h.stufe.ToString(), "heldstufe")); }
                b.RegisterCallback<FocusInEvent>(_ => { if (Geraet.Pad && !leer) WaehleHeld(pp); }); li.Add(b); heldKn.Add((p, b));
            }
            schirm.Add(li); var re = E("wahltafel rechtstafel heldenblatt", heldInfo = E("heldinfo")); schirm.Add(re);
            los = K("Spielen", HeldLos, "gross"); heldLoeschen = K("Löschen", HeldWeg); var zu = K("Zurück", () => Spiel.I.Titel()); wahlName = L("", "wahlname"); var mi = E("wahlmitte heldenknoepfe", wahlName, Nachtknopf("leise"), E("knopfreihe", zu, los, heldLoeschen, new Griffzeile("{Menue}", "nurpad"))); schirm.Add(mi); Spalten(li, mi, re, () => heldKn[Mathf.Max(1, heldPlatz) - 1].b, () => null, () => heldLoeschen);
            if (zuletzt == 0 || !Held.Belegt(zuletzt)) zuletzt = Enumerable.Range(1, Held.Heldenzahl).FirstOrDefault(Held.Belegt); platzNr = -1; wunsch = "held" + Mathf.Max(1, zuletzt); heldPlatz = 0; WaehleHeld(zuletzt);
        }

        void WaehleHeld(int p)
        {
            if (p == heldPlatz && p != 0) return; heldPlatz = p; HeldSicher(false); foreach (var (q, b) in heldKn) b.EnableInClassList("gewaehlt", q == p); var h = helden[p]; Spiel.I.buehne.Zeige(h); los.SetEnabled(h != null); nachtKnopf.SetEnabled(h != null); nachtKnopf.text = "Nacht: " + Nacht.Von(h?.nacht ?? Nacht.Normal).name; heldLoeschen.SetEnabled(p > 0); heldInfo.Clear(); wahlName.text = "";
            if (h == null) { heldInfo.Add(L(p == 0 ? "Noch steht hier niemand." : "Die Datei dieses Helden ist beschädigt. Du kannst den Platz frei machen.", "infotext")); return; }
            heldInfo.Add(E("infokopf", new Wappen(h.Haus), E("", L(h.name, "infoname"), L(h.Hauszeile(h.Klasse.name), "infountertitel")))); if (h.Titelzeile is { Length: > 0 } t) heldInfo.Add(L(t, "rangtitel"));
            void Z(string was, string wert) => heldInfo.Add(E("heldwert", L(was, "heldwas"), L(wert, "heldwieviel")));
            Z("Stufe", h.stufe.ToString()); Z("Ort", h.Ort); Z("Zeit", h.Gebiet.jahr); if (h.Quest != null) Z("Weg der Klasse", h.questSchritt == 0 ? "noch nicht begonnen" : $"{h.questSchritt} von {h.Quest.schritte.Length} Schritten"); Z("Überlieferte Stücke", h.an.Concat(h.rucksack).Count(s => s.seltenheit == 3).ToString()); Z("Gespielt", Dauer(h.spielzeit)); Z("Zuletzt", Wann(Held.Gespielt(p)));
        }
        static string Dauer(float s) { int m = Mathf.FloorToInt(s / 60); return m < 1 ? "gerade erst an Land" : m < 60 ? $"{m} min" : $"{m / 60} h {m % 60:00} min"; }
        static string Wann(DateTime t) { int tage = (DateTime.Today - t.Date).Days; return (tage <= 0 ? "heute" : tage == 1 ? "gestern" : t.ToString("dd.MM.yyyy")) + t.ToString(", HH:mm"); }

        void HeldLos() { if (heldPlatz > 0 && helden[heldPlatz] is { } h) Spiel.I.Spiele(h); }
        void HeldSicher(bool an) { heldWeg = an; heldLoeschen.text = an ? "Wirklich löschen?" : "Löschen"; heldLoeschen.EnableInClassList("warnung", an); }
        /// Zweimal drücken. Der gelöschte Held bleibt als .weg liegen, bis auf demselben Platz der nächste geht.
        void HeldWeg()
        {
            if (heldPlatz == 0) return; if (!heldWeg) { HeldSicher(true); return; } int p = heldPlatz; Held.Loesche(p); if (Spiel.I.held?.platz == p) Spiel.I.held = null; Zeige("Helden"); wahlName.text = Enumerable.Range(1, Held.Heldenzahl).Any(Held.Belegt) ? wahlName.text : "Kein Held mehr an Land";
        }
    }
}
