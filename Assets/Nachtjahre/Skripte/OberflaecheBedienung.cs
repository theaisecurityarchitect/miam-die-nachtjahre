using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UIElements;

namespace Nachtjahre
{
    /// Teil 3: Alles, was ohne Maus gehen muss. Fokus, Zurück, Bildschirmtastatur, Maßstab der Schrift, Bildeinstellungen.
    public partial class Oberflaeche
    {
        int zuBild = -9, aufBild = -9, platzNr = -1; string platzArt; Vector2 platzOrt; Button nameKnopf; readonly Dictionary<VisualElement, Action<bool>> tat = new(); readonly Dictionary<VisualElement, Action> dritt = new(); string wunsch;
        /// Der Druck, der eine Tafel schließt, soll nicht noch im selben Bild den Helden rollen lassen
        public bool EbenZu => Time.frameCount <= zuBild + 1;
        VisualElement Gewaehlt => w?.focusController?.focusedElement as VisualElement;

        // ------------------------------------------------------------ Fokus
        void Geraetewechsel() { w.EnableInClassList("pad", Geraet.Pad); w.Query<Griff>().ForEach(g => g.Neu()); if (nameFeld != null && nameKnopf != null) { nameFeld.style.display = Geraet.Pad ? DisplayStyle.None : DisplayStyle.Flex; nameKnopf.style.display = Geraet.Pad ? DisplayStyle.Flex : DisplayStyle.None; } if (!Geraet.Pad) Gewaehlt?.Blur(); if (offen == "Einstellungen" && faengt == null) w.schedule.Execute(() => { if (offen == "Einstellungen" && faengt == null) Oeffne(offen); }); }
        List<VisualElement> Ziele() => (Offen ? tafel : schirm).Query<VisualElement>().Where(e => e.canGrabFocus && e is not TextElement { parent: TextField } && (e is Button or Slider || tat.ContainsKey(e) || merk.ContainsKey(e))).ToList();
        void Tatbar(VisualElement e, Action<bool> tu, bool zeiger = true) { tat[e] = tu; e.focusable = true; var fr = E("fokusrand"); fr.pickingMode = PickingMode.Ignore; e.Add(fr); if (zeiger) e.RegisterCallback<PointerDownEvent>(v => tu(v.button == 1)); e.RegisterCallback<NavigationSubmitEvent>(_ => tu(false)); }
        /// Mit der Maus ziehen, mit dem Controller drücken. klick(true) = zweite Taste.
        void Ziehbar(VisualElement e, Func<VisualElement> bild, Action<bool> klick, Action<Vector2> ablage)
        {
            Tatbar(e, klick, false); Vector2 von = default; bool haelt = false; void Los() { if (geist != null) { geist.RemoveFromHierarchy(); geist = null; } tafel.RemoveFromClassList("zieht"); haelt = false; }
            e.RegisterCallback<PointerDownEvent>(v => { if (v.button == 1) { klick(true); return; } if (v.button != 0) return; von = v.position; haelt = true; e.CapturePointer(v.pointerId); });
            e.RegisterCallback<PointerMoveEvent>(v => { if (!haelt) return; Vector2 p = v.position; if (geist == null) { if ((p - von).sqrMagnitude < 120) return; geist = E("geist", bild()); Still(geist); w.Add(geist); tafel.AddToClassList("zieht"); } Stelle(geist, w.WorldToLocal(p)); });
            e.RegisterCallback<PointerUpEvent>(v => { if (!haelt || v.button != 0) return; bool zog = geist != null; Vector2 p = v.position; Los(); e.ReleasePointer(v.pointerId); if (zog) ablage(p); else klick(false); });
            e.RegisterCallback<PointerCaptureOutEvent>(_ => Los());
        }
        VisualElement geist; static T Unter<T>(VisualElement in_, Vector2 p, string klasse) where T : VisualElement => in_.Query<T>(className: klasse).Where(e => e.worldBound.Contains(p)).First();
        /// Mit Controller ist immer etwas gewählt. Baut sich eine Tafel neu auf, bleibt die Wahl auf demselben Platz.
        /// Gleichartige Plätze erkennt man an der ersten Klasse. Verschwindet ein Stück aus dem Rucksack, bleibt die Wahl so im Rucksack und springt nicht zum Sortieren.
        static string Art(VisualElement e) => e is Button ? "knopf" : e.ClassListContains("getragen") ? "getragen" : e.GetClasses().FirstOrDefault() ?? "";
        void Fuehre()
        {
            if (Faengt || !Geraet.Pad || !Offen && Spiel.I.InHalle) return; var g = Gewaehlt; var z = Ziele(); int nr = g == null ? -1 : z.IndexOf(g); if (nr >= 0) { platzNr = nr; platzArt = Art(g); if (g.worldBound.width > 0) platzOrt = g.worldBound.center; if (ein["Zweit"].WasPressedThisFrame() && tat.TryGetValue(g, out var t)) t(true); return; }
            if (z.Count == 0 || Time.frameCount <= aufBild + 1) return; if (wunsch != null) { var wu = z.FirstOrDefault(e => e.name == wunsch); wunsch = null; if (wu != null) { wu.Focus(); return; } } var n = platzNr >= 0 ? z.Where(e => Art(e) == platzArt && e.worldBound.width > 0).OrderBy(e => (e.worldBound.center - platzOrt).sqrMagnitude).FirstOrDefault() ?? z[Mathf.Min(platzNr, z.Count - 1)] : z.FirstOrDefault(e => e.ClassListContains("kann")) ?? z.FirstOrDefault(e => e.ClassListContains("vorwahl")) ?? z.FirstOrDefault(e => e.ClassListContains("gross")) ?? z[0]; n.Focus();
        }
        /// Steuerkreuz in den großen Tafeln: Es zählt, was in der gedrückten Richtung am nächsten liegt, auch schräg. So ist jeder Stern und jeder Knoten erreichbar.
        void Fuehrung(VisualElement t) => t.RegisterCallback<NavigationMoveEvent>(e =>
        {
            Vector2 d = e.direction switch { NavigationMoveEvent.Direction.Up => Vector2.down, NavigationMoveEvent.Direction.Down => Vector2.up, NavigationMoveEvent.Direction.Left => Vector2.left, NavigationMoveEvent.Direction.Right => Vector2.right, _ => default };
            if (d == default || Gewaehlt is not { } g || (g is Slider || g.ClassListContains("wahl")) && d.x != 0) return; var n = Nachbar(g, d); e.StopPropagation(); w.focusController.IgnoreEvent(e); n?.Focus();
        }, TrickleDown.TrickleDown);
        VisualElement Nachbar(VisualElement g, Vector2 d)
        {
            var s = g.worldBound; bool stern = g.ClassListContains("stern"), quer = d.x != 0; VisualElement best = null, notfalls = null; float b = float.MaxValue, bn = float.MaxValue; var feld = sternfeld != null && sternfeld.panel != null ? sternfeld.worldBound : default;
            foreach (var z in Ziele())
            {
                if (z == g) continue; var c = z.worldBound; bool zs = z.ClassListContains("stern"); if (zs && !stern && !feld.Contains(c.center)) continue; var v = c.center - s.center; float vor = Vector2.Dot(v, d); if (vor < 3) continue;
                float seit = Mathf.Abs(quer ? v.y : v.x), luecke = quer ? Mathf.Max(0, Mathf.Max(c.yMin - s.yMax, s.yMin - c.yMax)) : Mathf.Max(0, Mathf.Max(c.xMin - s.xMax, s.xMin - c.xMax)), weit = Mathf.Max(0, quer ? d.x > 0 ? c.xMin - s.xMax : s.xMin - c.xMax : d.y > 0 ? c.yMin - s.yMax : s.yMin - c.yMax);
                float kosten = stern && zs ? vor + 2.2f * seit : weit + 3 * luecke + .12f * seit; if (stern && !zs) kosten += 100000; if (luecke > 0 && seit > vor * 2) { if (kosten < bn) { bn = kosten; notfalls = z; } } else if (kosten < b) { b = kosten; best = z; }
            }
            return best != null && (b < 100000 || notfalls == null || bn >= 100000) ? best : notfalls ?? best;
        }

        /// Die Wahl hat drei Spalten: Haus, Mitte, Klasse. Links und rechts führt immer in die Nachbarspalte, egal wie breit der Schirm ist.
        void Spalten(VisualElement li, VisualElement mi, VisualElement re, Func<VisualElement> links = null, Func<VisualElement> rechts_ = null, Func<VisualElement> sonst = null)
        {
            void Rand(VisualElement spalte, NavigationMoveEvent.Direction d, Func<VisualElement> wohin) => spalte.RegisterCallback<NavigationMoveEvent>(e =>
            {
                if (e.direction != d || Gewaehlt is not { } g) return; var b = g.worldBound; bool rechts = d == NavigationMoveEvent.Direction.Right; if (Ziele().Any(z => z != g && spalte.Contains(z) && Mathf.Abs(z.worldBound.center.y - b.center.y) < b.height * .5f && (rechts ? z.worldBound.center.x > b.center.x + 4 : z.worldBound.center.x < b.center.x - 4))) return;
                e.StopImmediatePropagation(); w.focusController.IgnoreEvent(e); wohin()?.Focus();
            }, TrickleDown.TrickleDown);
            VisualElement Mitte() => los.enabledSelf ? los : sonst != null ? sonst() : nameKnopf; VisualElement H() => hausKn.FirstOrDefault(x => x.h == haus).e ?? hausKn[0].e; VisualElement C() => klasseKn.FirstOrDefault(x => x.k == klasse).e ?? klasseKn[0].e;
            Rand(li, NavigationMoveEvent.Direction.Right, Mitte); Rand(li, NavigationMoveEvent.Direction.Left, () => null); Rand(mi, NavigationMoveEvent.Direction.Left, links ?? H); Rand(mi, NavigationMoveEvent.Direction.Right, rechts_ ?? C); Rand(re, NavigationMoveEvent.Direction.Left, Mitte); Rand(re, NavigationMoveEvent.Direction.Right, () => null);
        }
        bool Zurueck()
        {
            if (faengt != null) Einstellungstakt(); if (Faengt) return true;
            bool b = ein["Zurueck"].WasPressedThisFrame(), aussen = !Spiel.I.InHalle && ein["Menue"].WasPressedThisFrame(); if (!b && !aussen || Time.frameCount <= aufBild) return false;
            if (Offen) { if (offen is "Gefallen" or "Frage") return false; if (offen == "Nacht") { NachtZurueck(); return true; } if (Tippt) { if (Netz.Beschaeftigt) Netz.Verlasse(); GemeinsamZurueck(); return true; } if (offen == "Einstellungen") PlayerPrefs.Save(); if (offen == "Einstellungen" && Spiel.I.InHalle) Oeffne("Menü"); else if (b && Abbruch()) { } else Schliesse(); return true; }
            if (!Spiel.I.InHalle && schirm.Q(className: "wahltafel") != null) { if (aussen && Geraet.Pad) { if (los.enabledSelf) losTu(); return true; } Spiel.I.Titel(); return true; } return false;
        }

        // ------------------------------------------------------------ Gerüst der großen Tafeln
        Label meldung, glutLabel, freiLabel; Griffzeile fussHilfe; float meldeT;
        static bool Haupt(string was) => was is "Rucksack" or "Schmiede" or "Können" or "Sterne" or "Weg";
        string[] Tafeln() => amSchrein ? new[] { "Schmiede", "Rucksack", "Können", "Sterne", "Weg" } : new[] { "Rucksack", "Können", "Sterne", "Weg" };
        static (string bild, string strich) Tafelzeichen(string t) => t switch
        {
            "Rucksack" => ("Zeichen/rucksack", "M 24 40 C 24 18 76 18 76 40 L 82 86 L 18 86 Z M 38 26 C 38 8 62 8 62 26 M 22 54 L 78 54 M 44 54 L 44 66 L 56 66 L 56 54"), "Können" => ("Zeichen/koennen", "M 50 92 L 50 40 M 50 66 C 34 62 24 52 22 36 C 38 38 48 48 50 62 M 50 56 C 66 52 76 42 78 26 C 62 28 52 38 50 52 M 50 40 C 42 30 42 18 50 8 C 58 18 58 30 50 40 Z"),
            "Sterne" => ("Zeichen/sterne", "M 50 8 L 58 42 L 92 50 L 58 58 L 50 92 L 42 58 L 8 50 L 42 42 Z O 50 50 6"), "Weg" => ("Zeichen/weg", "M 22 92 C 22 70 66 74 66 56 C 66 42 34 46 34 32 M 34 32 L 34 6 M 34 8 C 48 2 58 16 76 9 L 76 27 C 58 34 48 20 34 26"), _ => ("Zeichen/schmiede", "M 12 38 L 70 38 C 76 38 84 34 90 30 C 88 46 76 54 64 56 L 62 70 L 72 82 L 28 82 L 38 70 L 36 56 C 24 54 14 48 12 38 Z M 34 8 L 58 8 L 58 22 L 34 22 Z M 46 22 L 46 34")
        };
        /// Kopf mit Reitern, Leib, Fuß mit Hilfe und Meldung. Reiter wechselt man mit den Auslösern, darum nehmen sie keinen Fokus.
        VisualElement Haupttafel(string was, string hilfe, params VisualElement[] knoepfe)
        {
            var t = E("tafel haupt", new Rahmen()); var kopf = E("kopf", E("nurpad", new Griff("TafelLinks"))); foreach (var n in Tafeln()) { var z = Tafelzeichen(n); string nn = n; var b = new Button(() => { if (offen == nn) return; Ton.Klick(); Oeffne(nn); }) { focusable = false }; b.AddToClassList("reiter"); b.EnableInClassList("an", n == was); b.Add(Bild(z.bild, z.strich, n == was ? Zier.Gold : new Color(.70f, .68f, .62f), "reiterbild")); b.Add(L(n, "reitername")); int frei = n == "Können" ? H.KoennenPunkte : n == "Sterne" ? H.Punkte : 0; if (frei > 0) b.Add(L(frei.ToString(), "reiterzahl")); kopf.Add(b); }
            kopf.Add(E("nurpad", new Griff("TafelRechts"))); kopf.Add(E("dehner")); kopf.Add(E("glutstand", Bild("Zeichen/glut", FlammeP, An, "glutbild"), glutLabel = L(H.glut.ToString(), "glutzahl"))); t.Add(kopf);
            var leib = E("leib"); t.Add(leib); var fuss = E("fuss", fussHilfe = new Griffzeile(hilfe, "fusshilfe"), meldung = L("", "meldung"), E("dehner")); foreach (var k in knoepfe) fuss.Add(k); fuss.Add(K("Schließen", Schliesse, "klein schliessen")); t.Add(fuss); Fuehrung(t); tafel.Add(t); return leib;
        }
        bool Melde(string t) { if (!Haupt(offen) || meldung == null || meldung.panel == null) return false; meldung.text = t; meldeT = 2.8f; meldung.style.opacity = 1; return true; }
        void Tafeltakt(float dt, VisualElement ueber)
        {
            if (offen == "Einstellungen") { Einstellungstakt(); return; } if (!Haupt(offen)) return; if (meldeT > 0 && (meldeT -= dt) < .4f) meldung.style.opacity = Mathf.Clamp01(meldeT * 2.5f); if (Time.frameCount <= aufBild) return;
            int bl = (ein["TafelRechts"].WasPressedThisFrame() ? 1 : 0) - (ein["TafelLinks"].WasPressedThisFrame() ? 1 : 0); if (bl != 0) { var l = Tafeln(); Ton.Klick(); Oeffne(l[(Array.IndexOf(l, offen) + bl + l.Length) % l.Length]); return; }
            if (ein["Dritt"].WasPressedThisFrame()) for (var e = Geraet.Pad ? Gewaehlt : ueber; e != null; e = e.parent) if (dritt.TryGetValue(e, out var tu)) { tu(); return; }
            int re = (ein["ReiterRechts"].WasPressedThisFrame() ? 1 : 0) - (ein["ReiterLinks"].WasPressedThisFrame() ? 1 : 0); var st = ein["Zielen"].ReadValue<Vector2>();
            switch (offen)
            {
                case "Rucksack": if (st.sqrMagnitude > .04f && puppe) { puppe.Drehe(-st.x * dt * 200); puppe.Naeher(st.y * dt * 1.4f); } int ro = (ein["ReiterRechts"].IsPressed() ? 1 : 0) - (ein["ReiterLinks"].IsPressed() ? 1 : 0); if (ro != 0 && werterolle != null) werterolle.scrollOffset += new Vector2(0, ro * dt * 700); break; case "Weg": if (Mathf.Abs(st.y) > .2f && wegrolle != null) wegrolle.scrollOffset -= new Vector2(0, st.y * dt * 800); int wr = (ein["ReiterRechts"].IsPressed() ? 1 : 0) - (ein["ReiterLinks"].IsPressed() ? 1 : 0); if (wr != 0 && wegMitte is ScrollView wm) wm.scrollOffset += new Vector2(0, wr * dt * 700); break; case "Können": if (re != 0) Pfadwechsel(re); break; case "Schmiede": if (re != 0) Arbeitswechsel(re); break;
                case "Sterne": Himmelstakt(dt, st, (ein["ReiterRechts"].IsPressed() ? 1 : 0) - (ein["ReiterLinks"].IsPressed() ? 1 : 0)); break;
            }
        }
        /// B bricht zuerst ab, was gerade läuft, und schließt erst dann die Tafel
        bool Abbruch() { if (legt != null) { legt = null; Oeffne(offen); return true; } if (offen == "Können" && pfadbild) { pfadbild = false; platzNr = -1; Oeffne(offen); return true; } if (offen == "Sterne" && wegZiel >= 0) { Plane(-1); return true; } return false; }

        // ------------------------------------------------------------ Schriftgröße
        PanelSettings grundTafel, eigeneTafel;
        void Masstab()
        {
            var d = GetComponent<UIDocument>(); if (!eigeneTafel) { grundTafel = d.panelSettings; eigeneTafel = Instantiate(grundTafel); d.panelSettings = eigeneTafel; w.UnregisterCallback<GeometryChangedEvent>(Passe); w.RegisterCallback<GeometryChangedEvent>(Passe); tafel.RegisterCallback<GeometryChangedEvent>(Passe); }
            eigeneTafel.referenceResolution = Vector2Int.RoundToInt((Vector2)grundTafel.referenceResolution / Grafik.Mal);
        }
        void OnDestroy() { Geraet.Gewechselt -= Geraetewechsel; if (eigeneTafel) Destroy(eigeneTafel); }
        /// Was bei großer Schrift nicht mehr auf den Schirm passt, wird als Ganzes eingepasst statt abgeschnitten.
        void Passe(GeometryChangedEvent _) { float hoch = w.contentRect.height; bool war = Eng; w.EnableInClassList("eng", hoch < 1040); w.EnableInClassList("knapp", hoch < 910); if (war != Eng && offen == "Können") w.schedule.Execute(() => { if (offen == "Können") Oeffne(offen); }); foreach (var t in tafel.Children()) Passe(t); }
        bool Eng => w.ClassListContains("eng");
        /// Die großen Tafeln nutzen den Schirm aus, bis sie an ihre kleinste Größe kommen. Erst dann wird verkleinert.
        void Passe(VisualElement t) { var r = w.contentRect; if (t.ClassListContains("haupt")) { if (r.height < 10) return; float b = Mathf.Clamp(r.width - 16, 1380, 1640), h = Mathf.Clamp(r.height - 16, 840, 920), g = Mathf.Min(1, (r.width - 12) / b, (r.height - 12) / h); t.style.width = b; t.style.height = h; t.style.scale = new Scale(new Vector2(g, g)); return; } if (r.height < 10 || t.layout.height < 10) return; float s = Mathf.Min(1, (r.height - 16) / t.layout.height, (r.width - 16) / t.layout.width); t.style.scale = new Scale(new Vector2(s, s)); }

        // ------------------------------------------------------------ Einstellungen und Hilfe
        VisualElement Steuerung()
        {
            var e = E("steuerung"); void Z(string t) => e.Add(new Griffzeile(t)); if (Geraet.Pad) { Z("Linker Stick: laufen · Rechter Stick: zielen"); Z("{Faehigkeit1} {Faehigkeit2} {Faehigkeit3} {Faehigkeit4} {Faehigkeit5} Fähigkeiten"); Z("{Ausweichen} ausweichen {Flasche} Flasche {Nutzen} benutzen"); Z("{Rucksack} Rucksack {Koennen} Können {Sterne} Sterne"); Z("{Weg} Weg {Karte} Karte {Weite} Abstand"); }
            else { Z("Klick oder WASD: laufen {Stehenbleiben} stehen bleiben"); Z("{Faehigkeit2} {Faehigkeit3} {Faehigkeit4} {Faehigkeit5} Fähigkeiten {Ausweichen} ausweichen"); Z("{Flasche} Flasche {Nutzen} benutzen {Rucksack} Rucksack"); Z("{Koennen} Können {Sterne} Sterne {Weg} Weg {Karte} Karte"); } return e;
        }

        // ------------------------------------------------------------ Bildschirmtastatur
        bool klein;
        void Tastatur()
        {
            var t = E("tafel tastatur", L("Dein Name", "tafelkopf")); var zeile = L("", "namenszeile"); t.Add(zeile); klein = nameFeld.value.Length > 0; var knoepfe = new List<(Button b, string z)>();
            void Neu() { zeile.text = nameFeld.value + "_"; nameKnopf.text = nameFeld.value; foreach (var (b, z) in knoepfe) b.text = klein ? z.ToLowerInvariant() : z; }
            foreach (var reihe in new[] { "ABCDEFGHIJ", "KLMNOPQRST", "UVWXYZÄÖÜ-", "ÁÉÍÓÚËÂÊÔÛ" }) { var r = E("tastaturreihe"); foreach (char c in reihe) { string z = c.ToString(); var b = K(z, () => { if (nameFeld.value.Length < nameFeld.maxLength) nameFeld.value += klein ? z.ToLowerInvariant() : z; klein = true; Neu(); }, "buchstabe"); knoepfe.Add((b, z)); r.Add(b); } t.Add(r); }
            t.Add(E("knopfreihe", K("Groß/Klein", () => { klein = !klein; Neu(); }, "leise"), K("Leerzeichen", () => { if (nameFeld.value.Length < nameFeld.maxLength) nameFeld.value += " "; klein = false; Neu(); }, "leise"), K("Löschen", () => { if (nameFeld.value.Length > 0) nameFeld.value = nameFeld.value[..^1]; klein = nameFeld.value.Length > 0; Neu(); }, "leise"), K("Vorschlag", () => { nameFeld.value = Vorschlag[UnityEngine.Random.Range(0, Vorschlag.Length)]; klein = true; Neu(); }, "leise"), K("Fertig", Schliesse, "gross"))); tafel.Add(t); Neu();
        }
    }
}
