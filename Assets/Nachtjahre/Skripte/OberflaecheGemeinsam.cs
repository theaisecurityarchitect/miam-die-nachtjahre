using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UIElements;

namespace Nachtjahre
{
    /// Gemeinsam spielen: Tafel zum Öffnen und Beitreten, Code-Tastatur, die Gefährten am Rand, über den Köpfen und auf der Karte.
    public partial class Oberflaeche
    {
        string rundenCode = ""; bool sucht, erbaut; List<Heimnetz.Runde> hallenDa; TextField codeFeld; string gemeinsamIst = ""; float fehlerT;
        static readonly Color[] Farben = { new(1f, .80f, .42f), new(.52f, .84f, 1f), new(.62f, .94f, .60f), new(.94f, .62f, .92f) }; static Color Farbe(int nr) => Farben[nr & 3];
        /// Tafeln, in denen getippt wird: Buchstaben öffnen dort keine anderen Tafeln.
        bool Tippt => offen is "Gemeinsam" or "Code";
        Button Gemeinsamknopf() { int n = Netz.An ? Netz.Runde.Count : 0; return Rueck("Gemeinsam", K(n > 0 ? $"Gemeinsam · {n} von {Netz.Hoechstens}" : "Gemeinsam spielen", () => Oeffne("Gemeinsam"))); }
        void GemeinsamZurueck() { if (offen == "Code") { Oeffne("Gemeinsam"); return; } if (Spiel.I.InHalle) Oeffne("Menü"); else Schliesse(); }

        // ------------------------------------------------------------ Tafel
        string Gemeinsamstand() => $"{Netz.An}{Netz.Beschaeftigt}{Netz.Code}{Netz.Fehler}{sucht}{hallenDa?.Count}{string.Join(",", Netz.Runde.Values.Select(m => m.nr + m.name))}";
        void Gemeinsam()
        {
            gemeinsamIst = Gemeinsamstand(); codeFeld = null; var t = E("tafel gemeinsam", L("Gemeinsam spielen", "tafelkopf")); if (Netz.Beschaeftigt) Warte(t); else if (Netz.An) Dabei(t); else Eingang(t); tafel.Add(t); platzNr = -1; if (erbaut) return; erbaut = true;
            tafel.schedule.Execute(() => { if (offen == "Gemeinsam" && gemeinsamIst != Gemeinsamstand()) Oeffne("Gemeinsam"); }).Every(200);
        }
        void Warte(VisualElement t) { t.Add(L(Netz.Lage + " …", "infospruch")); t.Add(L("Das dauert meist nur ein paar Sekunden.", "infotext")); t.Add(K("Abbrechen", Netz.Verlasse, "gross")); }
        void Dabei(VisualElement t)
        {
            bool heim = Netz.Code.Contains('.'); if (!Netz.Gast) { t.Add(L(heim ? "Deine Halle steht im Heimnetz offen. Die anderen finden sie von selbst oder geben diese Adresse ein:" : "Deine Halle steht offen. Wer diesen Code eingibt, kommt dazu:", "infotext")); t.Add(L(Netz.Code, "rundencode")); if (!heim) t.Add(K("Code kopieren", () => { GUIUtility.systemCopyBuffer = Netz.Code; Hinweis("Code kopiert"); }, "leise")); } else t.Add(L($"Du bist zu Gast bei {Netz.Runde.Values.FirstOrDefault(m => m.nr == 0)?.name}. Was du findest und lernst, behältst du.", "infotext"));
            t.Add(L($"{Netz.Runde.Count} von {Netz.Hoechstens} Helden", "gruppe")); foreach (var m in Netz.Runde.Values) { var h = m.nr == Netz.Nr ? H : m.held; if (h == null) continue; var n = L(m.name + (m.nr == Netz.Nr ? " (du)" : m.nr == 0 ? " · Halle" : ""), "rundenname"); n.style.color = Farbe(m.nr); t.Add(E("rundenzeile", new Wappen(h.Haus), E("", n, L($"{h.Klasse.name} · Stufe {h.stufe}", "zeilenmehr")))); }
            if (!Netz.Gast) t.Add(L("Deine Halle, deine Nacht und deine Geschichte gelten für alle. Mit jedem Helden halten die Feinde mehr aus.", "infountertitel")); t.Add(E("knopfreihe", K(Netz.Gast ? "Runde verlassen" : "Halle schließen", Netz.Verlasse, "warnung"), K("Weiterspielen", Schliesse, "gross")));
        }
        void Eingang(VisualElement t)
        {
            if (!string.IsNullOrEmpty(Netz.Fehler)) t.Add(L(Netz.Fehler + ".", "rundenfehler")); t.Add(L("Deine Halle öffnen", "gruppe")); t.Add(L($"Bis zu vier Helden. Es spielt sich {(H.Ort is { Length: > 0 } o ? "dort weiter, wo du stehst: " + o : "dein Weg weiter")}.", "infotext")); t.Add(E("knopfreihe", K("Über das Internet", () => Oeffnen(true), "gross"), K("Im Heimnetz", () => Oeffnen(false), "gross")));
            t.Add(L("Zu jemandem dazukommen", "gruppe")); codeFeld = new TextField { value = rundenCode, maxLength = 21 }; codeFeld.AddToClassList("namefeld"); codeFeld.AddToClassList("codefeld"); codeFeld.RegisterValueChangedCallback(e => rundenCode = e.newValue.Trim().ToUpperInvariant()); codeFeld.RegisterCallback<KeyDownEvent>(e => { if (e.keyCode is KeyCode.Return or KeyCode.KeypadEnter) Beitreten(rundenCode); }, TrickleDown.TrickleDown); codeFeld.style.display = Geraet.Pad ? DisplayStyle.None : DisplayStyle.Flex;
            t.Add(E("knopfreihe", codeFeld, Geraet.Pad ? Rueck("Code", K(rundenCode == "" ? "Code eingeben" : rundenCode, () => Oeffne("Code"), "namenknopf")) : null, K("Beitreten", () => Beitreten(rundenCode))));
            var liste = E("rundenliste"); t.Add(liste); if (hallenDa != null) foreach (var r in hallenDa) { bool passt = r.fassung == Application.version, voll = r.zahl >= Netz.Hoechstens; var b = K($"{r.name} · {(passt ? voll ? "voll" : $"{r.zahl} von {Netz.Hoechstens}" : "Fassung " + r.fassung)}", () => Beitreten(r.adresse), "antwort"); b.SetEnabled(passt && !voll); liste.Add(b); }
            if (hallenDa is { Count: 0 } && !sucht) liste.Add(L("Im Heimnetz ist gerade keine Halle offen.", "zeilenmehr")); var s = K(sucht ? "Suche im Heimnetz …" : hallenDa == null ? "Im Heimnetz suchen" : "Noch einmal suchen", Suche, "leise"); s.SetEnabled(!sucht); t.Add(s);
            t.Add(L("Über das Internet vermittelt Unity die Verbindung. Dafür meldet sich das Spiel mit einer zufälligen Kennung an, ohne Namen und ohne Konto. Beide brauchen dieselbe Fassung.", "infountertitel")); t.Add(K("Zurück", GemeinsamZurueck, "leise"));
        }
        void Oeffnen(bool internet) { Netz.Fehler = ""; Spiel.I.OeffneHalle(internet); Oeffne("Gemeinsam"); }
        void Beitreten(string code) { if (string.IsNullOrWhiteSpace(code) || H == null) return; Netz.Fehler = ""; Netz.TrittBei(code); Oeffne("Gemeinsam"); }
        async void Suche() { if (sucht) return; sucht = true; Netz.Fehler = ""; Oeffne("Gemeinsam"); try { hallenDa = await Heimnetz.Suche(); } catch (Exception) { hallenDa = new(); } sucht = false; }

        void Codetastatur()
        {
            var t = E("tafel tastatur", L("Code oder Adresse", "tafelkopf")); var zeile = L(rundenCode + "_", "namenszeile"); t.Add(zeile); void Neu() => zeile.text = rundenCode + "_";
            foreach (var reihe in new[] { "1234567890", "ABCDEFGHIJ", "KLMNOPQRST", "UVWXYZ." }) { var r = E("tastaturreihe"); foreach (char c in reihe) { string z = c.ToString(); r.Add(K(z, () => { if (rundenCode.Length < 21) rundenCode += z; Neu(); }, "buchstabe")); } t.Add(r); }
            t.Add(E("knopfreihe", K("Einfügen", () => { rundenCode = new string((GUIUtility.systemCopyBuffer ?? "").Trim().ToUpperInvariant().Where(c => char.IsLetterOrDigit(c) || c == '.').Take(21).ToArray()); Neu(); }, "leise"), K("Löschen", () => { if (rundenCode.Length > 0) rundenCode = rundenCode[..^1]; Neu(); }, "leise"), K("Zurück", GemeinsamZurueck, "leise"), K("Beitreten", () => Beitreten(rundenCode), "gross"))); tafel.Add(t);
        }

        // ------------------------------------------------------------ Gefallen, aber nicht allein
        void Gefallentafel()
        {
            var t = E("tafel schmal gefallen", L("Du bist gefallen", "tafelkopf")); bool wartet = Spiel.I.MussWarten; if (wartet) { t.Add(L("Deine Gefährten kämpfen weiter.", "infospruch")); t.Add(L("Bleibt jemand kurz bei dir stehen, kommst du wieder auf die Beine. Fallen alle, beginnt der Kampf von vorn.", "infotext")); t.Add(K("Zum Titel", () => { Spiel.I.Sichern(); Spiel.I.Titel(); })); }
            else { t.Add(L("Aber Miam hat dich noch nicht vergessen.", "infospruch")); t.Add(L($"Du verlierst {Mathf.RoundToInt(H.glut * .2f)} Glut.", "infotext")); t.Add(K(Spiel.I.held.Gebiet.erwachen, () => Spiel.I.Weiter(), "gross")); if (!Netz.An) t.Add(Nachtknopf()); t.Add(K("Zum Titel", () => { Spiel.I.Sichern(); Spiel.I.Titel(); })); }
            if (Netz.An) t.schedule.Execute(() => { if (offen == "Gefallen" && Spiel.I.MussWarten != wartet) Oeffne("Gefallen"); }).Every(200); tafel.Add(t);
        }

        // ------------------------------------------------------------ Gefährten in der Anzeige
        class Gefaehrtenbild { public Netz.Mitglied wer; public VisualElement zeile, fuell, marke, schild, schildfuell, hilfe, hilffuell; public Label name, stand; public string nameIst, standIst; public int zuletzt; } readonly Dictionary<byte, Gefaehrtenbild> runde = new(); VisualElement rundenTafel; readonly List<byte> fort = new();
        Gefaehrtenbild Bild(Netz.Mitglied m)
        {
            if (runde.TryGetValue(m.nr, out var g) && g.wer == m && g.marke.parent == karteBild) return g; if (g != null) Entferne(g); if (rundenTafel == null) { rundenTafel = E("rundentafel"); hud.Add(rundenTafel); Still(rundenTafel); } var f = Farbe(m.nr);
            g = new Gefaehrtenbild { wer = m, name = L("", "gefaehrtenname"), stand = L("", "gefaehrtenstand"), fuell = E("wesenfuell gefaehrtenfuell"), schildfuell = E("wesenfuell gefaehrtenfuell"), hilffuell = E("hilffuell") }; g.zeile = E("gefaehrtenzeile", E("gefaehrtenkopf", g.name, g.stand), E("gefaehrtenbalken", g.fuell)); g.zeile.style.borderLeftColor = f; g.name.style.color = f; rundenTafel.Add(g.zeile);
            var n = L(m.name, "gefaehrtenschild"); n.style.color = f; g.hilfe = E("hilfebalken", g.hilffuell); g.schild = E("gefaehrtenkopfschild", n, E("wesenbalken gefaehrtenlebensbalken", g.schildfuell), g.hilfe); Still(g.schild); welt.Add(g.schild); g.marke = new Zeichnung("M 50 8 L 82 88 L 50 70 L 18 88 Z", f, 18); g.marke.AddToClassList("kartenmarke"); karteBild.Add(g.marke); Still(g.zeile); return runde[m.nr] = g;
        }
        void Entferne(Gefaehrtenbild g) { g.zeile.RemoveFromHierarchy(); g.schild.RemoveFromHierarchy(); g.marke.RemoveFromHierarchy(); }
        void Runde()
        {
            foreach (var (nr, g) in runde) if (!Netz.An || !Netz.Runde.TryGetValue(nr, out var m) || m != g.wer) fort.Add(nr); foreach (var nr in fort) { Entferne(runde[nr]); runde.Remove(nr); } fort.Clear(); if (!Netz.An) { Netzfehler(); return; }
            foreach (var m in Netz.Runde.Values)
            {
                if (m.nr == Netz.Nr || m.held == null) continue; var g = Bild(m); var l = m.leib; bool da = l; float an = da && !l.tot ? Mathf.Clamp01(l.leben / Mathf.Max(1, l.maxLeben)) : 0; g.fuell.style.width = Length.Percent(an * 100); g.schildfuell.style.width = Length.Percent(an * 100); if (traege) { Text(g.name, m.name); Text(g.stand, !da ? "kommt" : l.tot ? "gefallen" : "Stufe " + m.held.stufe); g.zeile.EnableInClassList("liegt", da && l.tot); }
                if (!da) { g.schild.style.display = g.marke.style.display = DisplayStyle.None; continue; } var p = l.transform.position; g.marke.style.display = DisplayStyle.Flex; g.marke.style.left = Length.Percent(p.x / 1.28f); g.marke.style.top = Length.Percent(100 - p.z / 1.28f); g.marke.style.rotate = new Rotate(l.transform.eulerAngles.y);
                var o = Schirm(p + Vector3.up * (l.tot ? .9f : 2.25f), out bool sicht); g.schild.style.display = sicht ? DisplayStyle.Flex : DisplayStyle.None; if (sicht) Stelle(g.schild, o); float h = Spiel.I.HilfeFuer(l); g.hilfe.style.display = h > 0 ? DisplayStyle.Flex : DisplayStyle.None; if (h > 0) g.hilffuell.style.width = Length.Percent(h * 100);
            }
        }
        /// Reißt die Runde ab, während die Halle weitersteht, sagt es eine Zeile. Am Titel steht es länger da.
        void Netzfehler() { if (string.IsNullOrEmpty(Netz.Fehler) || Offen) return; Hinweis(Netz.Fehler); Netz.Fehler = ""; }
        static Label Netzmeldung() { var l = L("", "ohnesteam"); void Zeig() { Text(l, Netz.Beschaeftigt || string.IsNullOrEmpty(Netz.Fehler) ? "" : Netz.Fehler + "."); l.style.display = l.text == "" ? DisplayStyle.None : DisplayStyle.Flex; } Zeig(); l.schedule.Execute(Zeig).Every(300); return l; }
    }
}
