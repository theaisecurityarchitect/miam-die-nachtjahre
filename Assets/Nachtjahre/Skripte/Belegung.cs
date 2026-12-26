using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Nachtjahre
{
    /// Eigene Tastenbelegung. Gespeichert wird nur, was vom Mitgelieferten abweicht, und zwar auf dem Gerät und nie im Spielstand.
    /// Umlegen lassen sich die Handlungen im Kampf und die Schnellwege. Die Tasten in den Tafeln (A, B, Schultern) bleiben fest, damit niemand sich aussperrt.
    public static class Belegung
    {
        public static readonly (string id, string name)[] Handlungen =
        {
            ("Faehigkeit1", "Angriff"), ("Faehigkeit2", "Fähigkeit 2"), ("Faehigkeit3", "Fähigkeit 3"), ("Faehigkeit4", "Fähigkeit 4"), ("Faehigkeit5", "Fähigkeit 5"), ("Ausweichen", "Ausweichen"), ("Flasche", "Flasche"), ("Nutzen", "Benutzen"),
            ("Rucksack", "Rucksack"), ("Koennen", "Können"), ("Sterne", "Sternenkarte"), ("Weg", "Dein Weg"), ("Karte", "Karte"), ("Weite", "Abstand der Kamera"), ("Stehenbleiben", "Stehen bleiben")
        };
        const string Platz = "belegung"; static InputActionAsset E => Spiel.I.eingabe;
        public static void Lade(InputActionAsset e) { e.RemoveAllBindingOverrides(); var j = PlayerPrefs.GetString(Platz, ""); if (j != "") try { e.LoadBindingOverridesFromJson(j); } catch (Exception) { PlayerPrefs.DeleteKey(Platz); } }
        static void Sichere() { PlayerPrefs.SetString(Platz, E.SaveBindingOverridesAsJson()); PlayerPrefs.Save(); Geraet.Melde(); }
        public static void Zuruecksetzen() { E.RemoveAllBindingOverrides(); PlayerPrefs.DeleteKey(Platz); PlayerPrefs.Save(); Geraet.Melde(); }
        public static bool Eigene => E.actionMaps.SelectMany(m => m.bindings).Any(b => !string.IsNullOrEmpty(b.overridePath));
        /// Stelle der Belegung für das Gerät, mit dem gerade gespielt wird, oder -1
        public static int Stelle(string id, bool pad) { var b = E["Spiel/" + id].bindings; for (int i = 0; i < b.Count; i++) if (!b[i].isComposite && !b[i].isPartOfComposite && b[i].path.StartsWith("<Gamepad>") == pad) return i; return -1; }

        public static bool StickGetauscht { get => E["Spiel/Zielen"].bindings[0].effectivePath == "<Gamepad>/leftStick"; set { Lege("Zielen", value ? "<Gamepad>/leftStick" : "<Gamepad>/rightStick"); Lege("Bewegen", value ? "<Gamepad>/rightStick" : "<Gamepad>/leftStick"); Sichere(); } }
        static void Lege(string id, string pfad) { var a = E["Spiel/" + id]; int i = Stelle(id, pfad.StartsWith("<Gamepad>")); if (a.bindings[i].path == pfad) a.RemoveBindingOverride(i); else a.ApplyBindingOverride(i, pfad); }

        /// Legt eine Taste fest. Wer sie vorher hatte, bekommt im Tausch die alte. Gibt den Namen dieser Handlung zurück.
        public static string Setze(string id, string pfad)
        {
            bool pad = pfad.StartsWith("<Gamepad>"); string alt = E["Spiel/" + id].bindings[Stelle(id, pad)].effectivePath, wer = null; if (alt == pfad) return null;
            foreach (var (h, n) in Handlungen) { int i = h == id ? -1 : Stelle(h, pad); if (i < 0 || E["Spiel/" + h].bindings[i].effectivePath != pfad) continue; Lege(h, alt); wer = n; }
            Lege(id, pfad); Sichere(); return wer;
        }
        public static string Pfad(InputControl c) { string p = c.path; return (c.device is Gamepad ? "<Gamepad>/" : c.device is Keyboard ? "<Keyboard>/" : "<Mouse>/") + p[(p.IndexOf('/', 1) + 1)..]; }

        /// Knöpfe, die auf dem gewählten Gerät belegt werden dürfen
        static IEnumerable<UnityEngine.InputSystem.Controls.ButtonControl> Knoepfe(bool pad)
        {
            if (pad) { if (Gamepad.current is not { } g) yield break; foreach (var c in new[] { g.buttonSouth, g.buttonEast, g.buttonWest, g.buttonNorth, g.leftShoulder, g.rightShoulder, g.leftTrigger, g.rightTrigger, g.leftStickButton, g.rightStickButton, g.selectButton, g.dpad.up, g.dpad.down, g.dpad.left, g.dpad.right }) yield return c; yield break; }
            if (Mouse.current is { } m) foreach (var c in new[] { m.leftButton, m.rightButton, m.middleButton, m.forwardButton, m.backButton }) yield return c;
            // W, A, S und D laufen, Esc bricht ab: Die bleiben frei
            if (Keyboard.current is { } k) foreach (var c in k.allKeys) if (c != null && c.keyCode is not (Key.Escape or Key.W or Key.A or Key.S or Key.D or Key.LeftMeta or Key.RightMeta)) yield return c;
        }
        public static bool Haelt(bool pad) => Knoepfe(pad).Any(c => c.isPressed);
        public static InputControl Gedrueckt(bool pad) => Knoepfe(pad).FirstOrDefault(c => c.wasPressedThisFrame);
        public static bool Abbruch(bool pad) => Keyboard.current is { } k && k.escapeKey.wasPressedThisFrame || pad && Gamepad.current is { } g && g.startButton.wasPressedThisFrame;
    }
}
