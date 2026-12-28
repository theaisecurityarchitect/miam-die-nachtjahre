using UnityEngine;
using UnityEngine.UIElements;

namespace Nachtjahre
{
    /// Der Vorrat der drei Feuer steht als Strich unter ihrer Flamme. Darunter, was man auf der Schulter trägt.
    public partial class Oberflaeche
    {
        readonly VisualElement[] vorrat = new VisualElement[3]; Label holzZeile; bool vorratAn = true;
        void BaueVorrat() { for (int i = 0; i < 3; i++) { vorrat[i] = E("vorratfuell"); ziele[i].Add(E("vorrat", vorrat[i])); } holzZeile = L("Holz auf der Schulter", "holzzeile"); }
        void Vorrat()
        {
            Stadtzeichen(); var w = NachtNandemar.I; bool an = w && !w.Brennend; if (an != vorratAn) { vorratAn = an; for (int i = 0; i < 3; i++) { vorrat[i].parent.style.display = an ? DisplayStyle.Flex : DisplayStyle.None; ziele[i].style.opacity = 1; } if (!an) holzZeile.style.display = DisplayStyle.None; } if (!an) return;
            holzZeile.style.display = w.IchTrage ? DisplayStyle.Flex : DisplayStyle.None; for (int i = 0; i < 3 && i < w.feuer.Count; i++) { var f = w.feuer[i]; if (!f.s) continue; bool b = f.Brennt; ((Zeichnung)ziele[i]).Setze(FlammeP, b ? An : Aus); vorrat[i].style.width = Length.Percent(b ? f.vorrat : 0); vorrat[i].EnableInClassList("knapp", f.vorrat < 35); ziele[i].style.opacity = b && (f.vorrat < 35 || w.Angegriffen == i) ? .55f + .45f * Mathf.Sin(Time.unscaledTime * 9) : 1; }
        }
    }
}
