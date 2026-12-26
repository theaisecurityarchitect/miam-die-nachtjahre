using System.Collections.Generic;
using Unity.Scripting.LifecycleManagement;
using UnityEngine;
using UnityEngine.UIElements;

namespace Nachtjahre
{
    /// Gemalte Symbole aus Resources/Symbole. Fehlt eins, zeichnet Zeichnung den alten Strich.
    [NoAutoStaticsCleanup]
    public class Symbol : VisualElement
    {
        static readonly Dictionary<string, Texture2D> da = new();
        public static Texture2D Bild(string pfad) { if (string.IsNullOrEmpty(pfad)) return null; if (!da.TryGetValue(pfad, out var t)) da[pfad] = t = Resources.Load<Texture2D>("Symbole/" + pfad); return t; }
        public static bool Da(string pfad) => Bild(pfad);
        /// strich, farbe: Ersatz, solange das Bild fehlt
        public Symbol(string pfad, string strich, Color farbe)
        {
            pickingMode = PickingMode.Ignore; AddToClassList("symbol"); var t = Bild(pfad); if (t) style.backgroundImage = t; else { var z = new Zeichnung(strich, farbe); Add(z); }
        }
    }
}
