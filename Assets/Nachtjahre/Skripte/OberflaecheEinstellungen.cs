using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

namespace Nachtjahre
{
    /// Einstellungen: Steuerung, Bild, Ton. Jede Zeile wird mit links und rechts verstellt, die Reiter wechseln mit den Schultertasten.
    public partial class Oberflaeche
    {
        static readonly string[] Seiten = { "Steuerung", "Bild", "Ton", "Spiel" }; int seite; string faengt; Griff faengtBild; Label faengtText, geraetZeile; float faengtT; bool faengtFrei; int faengtZu = -9;
        /// Es wird gerade auf eine neue Taste gewartet: Dann darf kein Druck etwas anderes auslösen.
        bool Faengt => faengt != null || Time.frameCount <= faengtZu + 1;

        public bool StelltEin => offen == "Einstellungen";

        void Einstellungen()
        {
            var t = E("tafel einstellung"); var kopf = E("einstellkopf", E("nurpad", new Griff("ReiterLinks"))); for (int i = 0; i < Seiten.Length; i++) { int n = i; var b = new Button(() => Seite(n)) { text = Seiten[i], focusable = false }; b.AddToClassList("einstellreiter"); b.EnableInClassList("an", i == seite); kopf.Add(b); } kopf.Add(E("nurpad", new Griff("ReiterRechts"))); t.Add(kopf);
            var leib = E("einstellleib"); t.Add(leib); if (seite == 0) Steuerseite(leib); else if (seite == 1) Bildseite(leib); else if (seite == 2) Tonseite(leib); else Spielseite(leib);
            t.Add(E("einstellfuss", new Griffzeile("{Zurueck} Zurück", "nurpad"), E("dehner"), seite == 0 ? K("Belegung zurücksetzen", () => { Belegung.Zuruecksetzen(); Oeffne("Einstellungen"); }, "klein") : null, K("Zurück", EinstellungenZu, "klein"))); Fuehrung(t); tafel.Add(t);
        }
        void EinstellungenZu() { PlayerPrefs.Save(); if (Spiel.I.InHalle) Oeffne("Menü"); else Schliesse(); }
        void Seite(int n) { if (faengt != null) return; Ton.Klick(); seite = (n + Seiten.Length) % Seiten.Length; platzNr = -1; Oeffne("Einstellungen"); }

        /// Zeile mit Namen links und Wert rechts. Links und rechts verstellen, A oder Klick geht einen Schritt weiter.
        void Wahl(VisualElement in_, string name, string[] werte, Func<int> ist, Action<int> setze, string mehr = null)
        {
            var wert = L("", "wahlwert"); void Zeig() => wert.text = werte[ist()]; void Geh(int d) { Ton.Klick(); setze((ist() + d + werte.Length) % werte.Length); Zeig(); } var b = new Button(() => Geh(1)) { name = "wahl" + name }; b.AddToClassList("einstellzeile"); b.AddToClassList("wahl"); b.Add(E("wahlname_", L(name, "zeilenname"), mehr != null ? L(mehr, "zeilenmehr") : null)); var l = L("‹", "wahlpfeil"); l.pickingMode = PickingMode.Position; l.RegisterCallback<PointerDownEvent>(e => { e.StopPropagation(); Geh(-1); }, TrickleDown.TrickleDown); b.Add(l); b.Add(wert); b.Add(L("›", "wahlpfeil"));
            b.RegisterCallback<NavigationMoveEvent>(e => { int d = e.direction == NavigationMoveEvent.Direction.Right ? 1 : e.direction == NavigationMoveEvent.Direction.Left ? -1 : 0; if (d == 0) return; Geh(d); e.StopPropagation(); w.focusController.IgnoreEvent(e); }); Zeig(); in_.Add(b);
        }
        void Bildseite(VisualElement l)
        {
            Wahl(l, "Grafik", Grafik.Stufen, () => Grafik.Stufe, v => Grafik.Setze(v, Grafik.Takt, Grafik.Schrift, Grafik.Halten), "Ausgewogen passt zum Steam Deck"); Wahl(l, "Bildrate", Grafik.Takte, () => Grafik.Takt, v => Grafik.Setze(Grafik.Stufe, v, Grafik.Schrift, Grafik.Halten), "Weniger Bilder sparen Akku");
            Wahl(l, "Bildrate halten", new[] { "Aus", "An" }, () => Grafik.Halten ? 1 : 0, v => Grafik.Setze(Grafik.Stufe, Grafik.Takt, Grafik.Schrift, v == 1), "Macht das Bild gröber, bevor es ruckelt"); Wahl(l, "Schrift", Grafik.Schriften, () => Grafik.Schrift, v => { Grafik.Setze(Grafik.Stufe, Grafik.Takt, v, Grafik.Halten); Masstab(); });
            Wahl(l, "Dunkelheit aufhellen", new[] { "Aus", "An" }, () => Grafik.Aufhellen ? 1 : 0, v => Grafik.Aufhellen = v == 1, "Für helle Zimmer und müde Augen. Wirkt in den Nachtjahren"); if (!Geraet.Deck) Wahl(l, "Fenster", new[] { "Im Fenster", "Vollbild" }, () => voll ? 1 : 0, v => { voll = v == 1; Screen.fullScreen = voll; }); voll = Screen.fullScreen;
        }
        bool voll;
        void Spielseite(VisualElement l)
        {
            Wahl(l, "Nach neuen Fassungen sehen", new[] { "Aus", "An" }, () => Aktualisierung.Suchen ? 1 : 0, v => Aktualisierung.Suchen = v == 1, "Fragt beim Start bei GitHub nach. Geladen wird erst, wenn du es willst");
            var z = L("", "infotext"); void Zeig() => Text(z, $"Du spielst Fassung {Application.version}. " + (Aktualisierung.Ist switch { Aktualisierung.Stand.Sucht => "Sehe nach …", Aktualisierung.Stand.Aktuell => "Das ist die neueste.", Aktualisierung.Stand.Nichts => Aktualisierung.Grund == "" ? "" : Aktualisierung.Grund + ".", _ => $"Fassung {Aktualisierung.Neu} ist da. Du findest sie auf dem Titelbild." })); Zeig(); z.schedule.Execute(Zeig).Every(300); l.Add(K("Jetzt nachsehen", Aktualisierung.SieheNach, "klein")); l.Add(z);
        }
        void Tonseite(VisualElement l) { void R(string n, string k, float v, Action<float> s) { var r = new Slider(n, 0, 1) { value = v, pageSize = .1f }; r.AddToClassList("regler"); var z = L("", "reglerzahl"); void Zeig(float x) => z.text = $"{Mathf.RoundToInt(x * 100)} %"; Zeig(v); r.Add(z); r.RegisterValueChangedCallback(e => { s(e.newValue); Zeig(e.newValue); PlayerPrefs.SetFloat(k, e.newValue); }); l.Add(r); } R("Musik", "musik", Ton.LautMusik, v => Ton.LautMusik = v); R("Klänge", "klang", Ton.LautKlang, v => Ton.LautKlang = v); R("Stimme", "stimme", Ton.LautStimme, v => Ton.LautStimme = v); }

        // ------------------------------------------------------------ Steuerung
        void Steuerseite(VisualElement l)
        {
            Wahl(l, "Eingabe", Geraet.Arten, () => Geraet.Art, v => { wunsch = "wahlEingabe"; Geraet.SetzeArt(v); }, "Automatisch nimmt, was du zuletzt gedrückt hast"); l.Add(geraetZeile = L("", "geraetzeile")); if (Geraet.Pad) Wahl(l, "Sticks", new[] { "Links laufen, rechts zielen", "Rechts laufen, links zielen" }, () => Belegung.StickGetauscht ? 1 : 0, v => Belegung.StickGetauscht = v == 1);
            l.Add(faengtText = L(Belegruf, "belegruf")); var f = E("belegfeld"); foreach (var (id, name) in Belegung.Handlungen)
            {
                if (Belegung.Stelle(id, Geraet.Pad) < 0) continue; string h = id; var g = new Griff(id); Button b = null; b = new Button(() => { if (faengt != null) return; Ton.Klick(); faengt = h; faengtBild = g; faengtT = 6; faengtFrei = false; b.AddToClassList("faengt"); b.Blur(); faengtText.text = $"Drücke die neue Taste für „{name}“. {(Geraet.Pad ? "Menütaste" : "Esc")} bricht ab."; }) { name = "taste" + id }; b.AddToClassList("einstellzeile"); b.AddToClassList("belegzeile"); b.Add(L(name, "zeilenname")); b.Add(g); f.Add(b);
            }
            l.Add(f);
        }
        const string Belegruf = "Wähle eine Zeile und drücke die Taste, die du dafür willst.";
        void Einstellungstakt()
        {
            if (Time.frameCount <= aufBild) return; if (geraetZeile?.panel != null) Text(geraetZeile, Geraet.Art == 2 && Gamepad.current != null ? "Zurück zum Controller: im Spiel die Menütaste zwei Sekunden halten" : Gamepad.current is { } p ? "Erkannt: " + (Geraet.Deck ? "Tasten des Steam Decks" : p.displayName) : Geraet.Deck ? "Kein Controller erkannt. Starte das Spiel über Steam, nicht über die Datei." : "Kein Controller angeschlossen"); geraetZeile?.EnableInClassList("fehlt", Geraet.OhneSteam);
            if (faengt == null) { int d = (ein["ReiterRechts"].WasPressedThisFrame() || ein["TafelRechts"].WasPressedThisFrame() ? 1 : 0) - (ein["ReiterLinks"].WasPressedThisFrame() || ein["TafelLinks"].WasPressedThisFrame() ? 1 : 0); if (d != 0 && !Faengt) Seite(seite + d); return; }
            // Der Druck, der die Zeile gewählt hat, muss erst losgelassen sein
            bool pad = Geraet.Pad; if (!faengtFrei) { faengtFrei = !Belegung.Haelt(pad); return; } string wer = null; bool fertig = Belegung.Abbruch(pad) || (faengtT -= Time.unscaledDeltaTime) <= 0; if (!fertig && Belegung.Gedrueckt(pad) is { } c) { wer = Belegung.Setze(faengt, Belegung.Pfad(c)); fertig = true; Ton.Klick(); } if (!fertig) return;
            wunsch = "taste" + faengt; faengt = null; faengtZu = Time.frameCount; platzNr = -1; Oeffne("Einstellungen"); if (wer != null) faengtText.text = $"Getauscht mit „{wer}“.";
        }
    }
}
