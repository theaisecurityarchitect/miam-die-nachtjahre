using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.Controls;
using UnityEngine.UIElements;

namespace Nachtjahre
{
    /// Womit gerade gespielt wird: Maus und Tastatur oder Controller. Gewechselt wird nur bei echtem Druck, nie durch bloßes Bewegen der Maus,
    /// damit Trackpad und Gyro auf dem Steam Deck die Zeichen nicht umspringen lassen (Empfehlung von Valve).
    [Unity.Scripting.LifecycleManagement.AutoStaticsCleanup] public static partial class Geraet
    {
        public static bool Pad { get; private set; } public static bool Deck { get; private set; } public static event Action Gewechselt; static bool playstation;

        /// Womit gespielt wird, wenn das Spiel es nicht selbst erkennen soll: 0 automatisch, 1 Controller, 2 Maus und Tastatur
        public static readonly string[] Arten = { "Automatisch", "Controller", "Maus und Tastatur" }; public static int Art { get; private set; } static float padZuletzt, haelt;
        public static void Beginne() { Deck = IstDeck(); Art = Mathf.Clamp(PlayerPrefs.GetInt("eingabeart", 0), 0, 2); Pad = Art == 1 || Art == 0 && Deck; padZuletzt = -99; Zeiger(); }
        public static void SetzeArt(int a) { Art = a; PlayerPrefs.SetInt("eingabeart", a); bool p = a == 1 || a == 0 && (Pad || Deck); if (p != Pad) { Pad = p; Gewechselt?.Invoke(); } Zeiger(); }
        /// Zeichen neu zeichnen, etwa nach einer neuen Belegung
        public static void Melde() => Gewechselt?.Invoke();
        /// Auf dem Deck ohne Controller: Dann wurde das Spiel an Steam vorbei gestartet, und die Tasten kommen nur als Maus und Tastatur an.
        public static bool OhneSteam => Deck && Gamepad.current == null;
        static bool IstDeck()
        {
            if (Environment.GetEnvironmentVariable("SteamDeck") == "1") return true;
            string g = SystemInfo.graphicsDeviceName.ToLowerInvariant(); return g.Contains("vangogh") || g.Contains("van gogh") || g.Contains("custom gpu 0405") || g.Contains("custom gpu 0932") || g.Contains("sephiroth");
        }
        public static void Takt()
        {
            bool p = Pad, ps = playstation; var g = Gamepad.current; bool gd = g != null && Gedrueckt(g); if (gd) { padZuletzt = Time.unscaledTime; ps = g is UnityEngine.InputSystem.DualShock.DualShockGamepad; }
            if (Art == 0 || Art == 2 && Spiel.I && Spiel.I.ui.StelltEin) // beim Einstellen gilt jedes Gerät, sonst sperrt man sich mit dem Controller aus
            {
                // Auf dem Deck ist ein Druck aufs Trackpad ein Mausklick. Solange mit Knöpfen gespielt wird, zählt er nicht als Wechsel.
                bool maus = Mouse.current != null && (Mouse.current.leftButton.wasPressedThisFrame || Mouse.current.rightButton.wasPressedThisFrame) && !(Deck && g != null && Time.unscaledTime - padZuletzt < 3);
                if (gd) p = true; else if (maus || Keyboard.current != null && Keyboard.current.anyKey.wasPressedThisFrame) p = false;
            }
            else
            {
                p = Art == 1; Zeiger(); if (Art == 2 && g != null && g.startButton.isPressed) { if ((haelt += Time.unscaledDeltaTime) > 1.5f) { haelt = 0; SetzeArt(0); return; } } else haelt = 0; // Ausweg, falls keine Maus da ist
            }
            if (p == Pad && ps == playstation) return; Pad = p; playstation = ps; Zeiger(); Gewechselt?.Invoke();
        }
        static bool Gedrueckt(Gamepad g) { if (g.leftStick.ReadValue().sqrMagnitude > .2f || g.rightStick.ReadValue().sqrMagnitude > .2f) return true; foreach (var c in g.allControls) if (c is ButtonControl { synthetic: false } b && b.wasPressedThisFrame) return true; return false; }
        /// Im Vollbild unter Windows bleibt die Maus beim Spielen auf dem Bildschirm des Spiels, sonst klickt man beim Laufen auf den zweiten. In Menüs ist sie frei.
        public static void Halte(bool spielt) { var z = spielt && !Pad && Screen.fullScreen && Application.platform == RuntimePlatform.WindowsPlayer ? CursorLockMode.Confined : CursorLockMode.None; if (UnityEngine.Cursor.lockState != z) UnityEngine.Cursor.lockState = z; }
        static void Zeiger() => UnityEngine.Cursor.visible = !Pad || Art == 1 && Gamepad.current == null;

        static readonly Dictionary<string, string> Tasten = new() { ["leftButton"] = "LMT", ["rightButton"] = "RMT", ["space"] = "Leer", ["tab"] = "Tab", ["escape"] = "Esc", ["leftShift"] = "Umschalt", ["middleButton"] = "MMT", ["forwardButton"] = "M5", ["backButton"] = "M4", ["leftCtrl"] = "Strg", ["leftAlt"] = "Alt", ["enter"] = "Enter", ["pageUp"] = "Bild auf", ["pageDown"] = "Bild ab" };
        /// Beschriftung einer Handlung, gelesen aus der Belegung selbst: Name der Taste oder Name des Controllerknopfs
        public static string Taste(string handlung)
        {
            if (!Spiel.I) return ""; string weg = null; var a = Spiel.I.eingabe.FindAction("Spiel/" + handlung); if (a != null) foreach (var b in a.bindings) if (b.effectivePath.StartsWith("<Gamepad>") == Pad && !b.isComposite) { weg = b.effectivePath; break; }
            if (weg == null) return handlung switch { "Waehlen" => "Klick", "Zweit" => "Rechtsklick", "Zurueck" => "Esc", "Zielen" => "Ziehen", _ => "" }; string k = weg[(weg.IndexOf('/') + 1)..];
            if (!Pad) return Tasten.TryGetValue(k, out var t) ? t : weg.StartsWith("<Keyboard>") && Keyboard.current?.TryGetChildControl(k) is KeyControl { displayName: { Length: > 0 } dn } ? dn.Length == 1 ? dn.ToUpperInvariant() : dn : k.ToUpperInvariant(); bool ps = playstation && !Deck, eins = ps || Deck;
            return k switch { "buttonSouth" => ps ? "×" : "A", "buttonEast" => ps ? "○" : "B", "buttonWest" => ps ? "□" : "X", "buttonNorth" => ps ? "△" : "Y", "leftShoulder" => eins ? "L1" : "LB", "rightShoulder" => eins ? "R1" : "RB", "leftTrigger" => eins ? "L2" : "LT", "rightTrigger" => eins ? "R2" : "RT", "rightStickPress" => "R3", "leftStickPress" => "L3", "rightStick" => "R", "leftStick" => "L", _ => k };
        }
    }

    /// Tastenzeichen neben einem Text. Zeichnet sich neu, sobald das Gerät wechselt.
    public class Griff : VisualElement
    {
        readonly string handlung; readonly Label l; string k = "";
        public Griff(string h) { handlung = h; pickingMode = PickingMode.Ignore; AddToClassList("griff"); l = new Label { pickingMode = PickingMode.Ignore }; Add(l); generateVisualContent += Male; Neu(); }
        public void Neu()
        {
            k = Geraet.Taste(handlung); bool kreuz = k.StartsWith("dpad/"), bild = kreuz || k is "start" or "select" or "×" or "○" or "□" or "△"; l.text = bild ? "" : k; EnableInClassList("rund", Geraet.Pad && (k.Length == 1)); EnableInClassList("bild", bild); EnableInClassList("schulter", Geraet.Pad && k.Length == 2);
            l.style.color = !Geraet.Pad ? StyleKeyword.Null : k switch { "A" => new Color(.56f, .90f, .50f), "B" => new Color(1f, .52f, .46f), "X" => new Color(.52f, .76f, 1f), "Y" => new Color(1f, .86f, .40f), _ => StyleKeyword.Null }; style.display = k == "" ? DisplayStyle.None : DisplayStyle.Flex; MarkDirtyRepaint();
        }
        void Male(MeshGenerationContext c)
        {
            var r = contentRect; if (r.width < 2) return; var p = c.painter2D; var m = r.center; float s = Mathf.Min(r.width, r.height) / 2; p.lineWidth = Mathf.Max(1.5f, s * .16f); p.lineCap = LineCap.Round; p.lineJoin = LineJoin.Round; p.strokeColor = new Color(.95f, .90f, .78f);
            void Linie(params float[] z) { p.BeginPath(); p.MoveTo(m + new Vector2(z[0], z[1]) * s); for (int i = 2; i < z.Length; i += 2) p.LineTo(m + new Vector2(z[i], z[i + 1]) * s); p.Stroke(); }
            switch (k)
            {
                case "×": Linie(-.45f, -.45f, .45f, .45f); Linie(.45f, -.45f, -.45f, .45f); break; case "□": Linie(-.45f, -.45f, .45f, -.45f, .45f, .45f, -.45f, .45f, -.45f, -.45f); break; case "△": Linie(0, -.55f, .52f, .38f, -.52f, .38f, 0, -.55f); break;
                case "○": p.BeginPath(); p.Arc(m, s * .5f, 0, 360); p.ClosePath(); p.Stroke(); break;
                case "start": for (int i = -1; i < 2; i++) Linie(-.5f, i * .36f, .5f, i * .36f); break;
                case "select": Linie(-.62f, -.42f, .22f, -.42f, .22f, .22f, -.62f, .22f, -.62f, -.42f); Linie(.48f, -.12f, .62f, -.12f, .62f, .52f, -.22f, .52f, -.22f, .46f); break;
                default:
                    if (!k.StartsWith("dpad/")) return; const float a = .28f, b = .88f; Linie(-a, -b, a, -b, a, -a, b, -a, b, a, a, a, a, b, -a, b, -a, a, -b, a, -b, -a, -a, -a, -a, -b); var d = k[5..] switch { "up" => new Vector2(0, -1), "down" => new Vector2(0, 1), "left" => new Vector2(-1, 0), _ => new Vector2(1, 0) }; var q = new Vector2(-d.y, d.x);
                    p.fillColor = new Color(1f, .70f, .30f); p.BeginPath(); p.MoveTo(m + (d * b + q * a) * s); p.LineTo(m + (d * b - q * a) * s); p.LineTo(m - q * a * s); p.LineTo(m + q * a * s); p.ClosePath(); p.Fill(); break;
            }
        }
    }

    /// Text mit eingesetzten Tastenzeichen: "Lampe entzünden {Nutzen}"
    public class Griffzeile : VisualElement
    {
        string text; public Griffzeile(string t = "", string klasse = null) { pickingMode = PickingMode.Ignore; AddToClassList("griffzeile"); if (klasse != null) AddToClassList(klasse); Setze(t); }
        public void Setze(string t)
        {
            if (text == t) return; text = t; Clear(); int i = 0; while (i < t.Length) { int a = t.IndexOf('{', i); if (a < 0) a = t.Length; if (a > i) { var l = new Label(t[i..a].Trim()) { pickingMode = PickingMode.Ignore }; if (l.text != "") Add(l); } if (a >= t.Length) break; int b = t.IndexOf('}', a); Add(new Griff(t[(a + 1)..b])); i = b + 1; }
        }
    }
}
