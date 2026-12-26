using System;
using System.Linq;
using UnityEngine;
using UnityEngine.UIElements;

namespace Nachtjahre
{
    /// Der Weg: die Geschichte der Klasse in Schritten. Links die Ränge, in der Mitte die Aufgabe, rechts das bisher Erzählte.
    /// Die Tafel kennt nur Wegschritt. Er entsteht allein in WegVon aus den Klassenquests (Klassenquest.cs, Daten aus Werkzeuge/daten_quests.py).
    public partial class Oberflaeche
    {
        /// titel = Rang, den der Schritt verleiht. text = was sprecher dazu sagt. stufe = ab wann er beginnt. ist/soll = Fortschritt, soll 0 oder 1 zeigt keinen Balken. erzaehlt = Zusammenfassung danach, mit der getroffenen Wahl.
        class Wegschritt { public string titel, name, sprecher, text, aufgabe, ort, belohnung, erzaehlt, id; public int stufe, ist, soll; public bool fertig; }
        int wegWahl = -1, wegNr = -1; ScrollView wegrolle; VisualElement wegZeile, wegMitte; Label wegTitel, wegText;

        static int Laufend(Wegschritt[] l) { for (int i = 0; i < l.Length; i++) if (!l[i].fertig) return i; return -1; }
        // Die Liste wird nur neu gebaut, wenn ein anderer Held gezeigt wird oder ein Schritt dazukam.
        Wegschritt[] wegListe; Held wegHeld; int wegStand = -1;
        static string Wegwarum(Held h) => h.Quest?.warum ?? "";
        Wegschritt[] WegVon(Held h)
        {
            if (wegListe == null || wegHeld != h || wegStand != h.questSchritt) { wegHeld = h; wegStand = h.questSchritt; var k = h.Quest; wegListe = k == null ? Array.Empty<Wegschritt>() : Array.ConvertAll(k.schritte, s => Wegbau(h, s)); }
            var lauf = Spiel.I.quest && Spiel.I.held == h && Spiel.I.quest.lage == Klassenquest.Lage.Laeuft ? Spiel.I.quest.Aufgabe : null; for (int i = 0; i < wegListe.Length; i++) { var w = wegListe[i]; w.fertig = i < h.questSchritt; if (i != h.questSchritt) continue; w.ist = h.questStand; if (lauf != null) w.soll = lauf.Von; } return wegListe;
        }
        static Wegschritt Wegbau(Held h, QuestschrittD s)
        {
            var lohn = new System.Collections.Generic.List<string>(); if (s.ersetzt != "" && h.Klasse.Koennen(s.ersetzt) is { } f) lohn.Add($"Bewährung für {f.name} gilt als bestanden"); if (s.lehre > 0) lohn.Add(s.lehre == 1 ? "Ein Punkt für dein Können" : $"{s.lehre} Punkte für dein Können"); if (s.stueck.name != "") lohn.Add($"{s.stueck.name} ({s.stueck.platz})");
            if (s.oeffnet > 0) lohn.Add(s.oeffnet == 1 ? "Ein Pfad öffnet seine letzte Fähigkeit" : "Die übrigen Pfade öffnen ihre letzte Fähigkeit"); if (s.aussehen != "") lohn.Add(s.aussehen); if (s.wahl.moeglichkeiten.Length > 0) lohn.Add("Eine Entscheidung, die bleibt");
            string t = s.text; foreach (var n in s.nachklang) if (h.Tat(n.wahl)) t += "\n\n" + n.text; string danach = t + "\n\n" + s.schluss; foreach (var m in s.wahl.moeglichkeiten) if (h.Tat(m.id)) danach += $"\n\n{s.wahl.frage} {m.name}. {m.folge}";
            var a = s.aufgabe; return new Wegschritt { id = s.id, titel = s.rang, name = s.name, sprecher = s.sprecher, text = t, aufgabe = s.ziel, ort = $"{s.ort} · Jahr {s.jahr}{(s.gebiet == "" && Array.Find(Daten.I.gebiete, g => g.id == s.ersatzort) is { } e ? $"\nErzählt wird es hier: {e.orte[0]}" : "")}", belohnung = string.Join("\n", lohn), erzaehlt = danach, stufe = s.stufe, soll = a.art == "halte" ? Mathf.RoundToInt(a.sekunden) : a.umfang == "strecke" ? 1 : a.zahl };
        }

        /// Kampfanzeige: zeigt nur den Schritt, der gerade ansteht, und schreibt nur, wenn sich etwas ändert. Auf der Karte steht ein Stern, wo es weitergeht.
        void Wegzeile()
        {
            var q = Spiel.I.quest; int nr = q ? q.Version : -2; if (nr != wegNr) { wegNr = nr; string t = q ? q.Zeile : ""; wegZeile.style.display = t == "" ? DisplayStyle.None : DisplayStyle.Flex; if (t != "") { wegTitel.text = q.Schritt.name; wegText.text = t; } }
            var z = q ? q.Ziel : null; if (wegMarke == null || wegMarke.parent != karteBild) { if (z == null) return; wegMarke ??= new Zeichnung(SternP, Zier.Gold, 9); wegMarke.AddToClassList("kartenmarke"); wegMarke.style.rotate = new Rotate(45); karteBild.Add(wegMarke); } wegMarke.style.display = z == null ? DisplayStyle.None : DisplayStyle.Flex; if (z == null || z.Value == wegOrt) return; wegOrt = z.Value; wegMarke.style.left = Length.Percent(wegOrt.x / 1.28f); wegMarke.style.top = Length.Percent(100 - wegOrt.z / 1.28f);
        }
        Zeichnung wegMarke; Vector3 wegOrt;

        void Weg()
        {
            var l = WegVon(H); int lauf = Laufend(l); if (wegWahl < 0 || wegWahl >= l.Length) wegWahl = lauf < 0 ? l.Length - 1 : lauf; var leib = Haupttafel("Weg", "{Waehlen} Schritt ansehen {ReiterLinks} {ReiterRechts} Aufgabe rollen" + (Geraet.Pad ? " {Zielen} Erzähltes rollen" : "")); if (l.Length == 0) { leib.Add(L("Die Geschichte dieser Klasse ist noch nicht geschrieben.", "infospruch")); return; }
            var ro = Rolle("wegliste"); for (int i = 0; i < l.Length; i++)
            {
                int n = i; var s = l[i]; bool jetzt = i == lauf, zu = !s.fertig && !jetzt; var e = E("wegschritt", E("wegfaden"), E("wegsiegel", s.fertig || jetzt ? new Zeichnung(SternP, s.fertig ? Zier.Gold : An, 5) : Bild("Zeichen/schloss", SchlossP, new Color(.60f, .58f, .54f), "sperrbild")), E("wegschritttext", L(zu ? "Noch verborgen" : s.titel, "wegrang"), L(s.fertig ? s.titel == H.Rang ? s.name + " · getragen" : s.name : jetzt ? H.stufe < s.stufe ? $"Ab Stufe {s.stufe}" : "Hier stehst du" : $"{i + 1}. Schritt", "stueckart")));
                e.name = "weg" + i; e.EnableInClassList("fertig", s.fertig); e.EnableInClassList("jetzt", jetzt); e.EnableInClassList("zu", zu); e.EnableInClassList("anfang", i == 0); e.EnableInClassList("erwaehlt", i == wegWahl); if (i == wegWahl) e.AddToClassList("vorwahl"); void W() { if (wegWahl == n) return; wegWahl = n; ro.Query(className: "erwaehlt").ForEach(x => x.RemoveFromClassList("erwaehlt")); e.AddToClassList("erwaehlt"); Wegeinzel(l, lauf); }
                Tatbar(e, _ => { Ton.Klick(); if (wegWahl == n && s.fertig && s.titel != H.Rang && H.Trage(s.id)) { Oeffne("Weg"); return; } W(); }); e.RegisterCallback<FocusInEvent>(_ => { if (Geraet.Pad) W(); ro.ScrollTo(e); }); ro.Add(e);
            }
            string rang = H.Titelzeile; leib.Add(E("wegseite", E("wegkopf", L(rang == "" ? H.name : rang, "tafelkopf"), L(rang == "" ? H.Klasse.name : $"{H.name}, {H.Klasse.name}", "stueckart")), ro)); leib.Add(wegMitte = Rolle("wegmitte")); Wegeinzel(l, lauf);
            wegrolle = Rolle("wegrolle"); if (Wegwarum(H) is { Length: > 0 } wr) wegrolle.Add(L(wr, "infospruch")); var da = l.Where(s => s.fertig && !string.IsNullOrEmpty(s.erzaehlt)).ToArray(); if (da.Length == 0) wegrolle.Add(L("Noch ist nichts erzählt. Der erste Schritt schreibt die erste Seite.", "infountertitel")); foreach (var s in da) { wegrolle.Add(L(s.name, "machtname")); wegrolle.Add(L(s.erzaehlt, "wegerzaehlt")); } leib.Add(E("wegbuch", E("wertekopf", L("Was bisher geschah", "gruppe"), new Trennblatt()), wegrolle));
        }
        /// Verborgene Schritte verraten weder Rang noch Aufgabe
        void Wegeinzel(Wegschritt[] l, int lauf)
        {
            wegMitte.Clear(); var s = l[wegWahl]; bool jetzt = wegWahl == lauf; if (!s.fertig && !jetzt) { wegMitte.Add(L($"{wegWahl + 1}. Schritt", "stueckart")); wegMitte.Add(L("Noch verborgen", "wegname")); wegMitte.Add(L("Erst wenn der Schritt davor getan ist, zeigt sich dieser.", "infotext")); return; }
            wegMitte.Add(L($"{wegWahl + 1}. Schritt · {(s.fertig ? "vollbracht" : "deine Aufgabe")}", "stueckart")); wegMitte.Add(L(s.name, "wegname")); if (!string.IsNullOrEmpty(s.ort)) wegMitte.Add(L(s.ort, "infountertitel")); wegMitte.Add(new Trennblatt()); if (!string.IsNullOrEmpty(s.sprecher)) wegMitte.Add(L(s.sprecher, "gruppe")); if (!string.IsNullOrEmpty(s.text)) wegMitte.Add(L(s.text, "infotext"));
            bool frueh = !s.fertig && H.stufe < s.stufe; wegMitte.Add(L(s.aufgabe, "wegaufgabe")); if (frueh) wegMitte.Add(L($"Dieser Schritt beginnt mit Stufe {s.stufe}.", "sperrgrund"));
            if (s.soll > 1 && !frueh) { int ist = s.fertig ? s.soll : Mathf.Clamp(s.ist, 0, s.soll); var f = E("wegfuell"); f.style.width = Length.Percent(100f * ist / s.soll); wegMitte.Add(E("wegstand", E("wegbalken", f), L($"{ist} / {s.soll}", "wegzahl"))); }
            wegMitte.Add(E(s.fertig ? "machtkasten da" : "machtkasten", L(s.fertig ? s.titel == H.Rang ? "Diesen Rang trägst du" : "Verliehener Rang, noch einmal wählen trägt ihn wieder" : "Dieser Schritt verleiht den Rang", "kartentitel"), L(s.titel, "machtname"), string.IsNullOrEmpty(s.belohnung) ? null : L(s.belohnung, "infotext")));
        }
    }
}
