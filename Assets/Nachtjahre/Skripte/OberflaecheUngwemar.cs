using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Nachtjahre
{
    /// Ungwemar: Augen über den Wachen, drei Laternen statt Flammen, und im Schlafsaal ein Streifen, der zeigt, wie müde das Lied macht.
    public partial class Oberflaeche
    {
        const string AugeP = "M 6 50 C 26 20 74 20 94 50 C 74 80 26 80 6 50 Z O 50 50 13", LaterneP = "M 34 34 L 66 34 L 74 76 L 26 76 Z M 38 34 C 38 18 62 18 62 34 M 50 22 L 50 8 M 32 84 L 68 84", MondP = "M 64 12 C 34 16 24 52 44 74 C 56 88 76 88 88 78 C 54 78 42 38 64 12 Z";
        class Augenbild { public VisualElement r, f; public Zeichnung z; } readonly List<Augenbild> augen = new(); VisualElement lied, liedFuell; readonly VisualElement[] liedUhr = new VisualElement[4]; int stadtFlammen = -1; bool stadtAn;
        static readonly Color Mild = new(.74f, .70f, 1f), Heiss = new(1f, .32f, .24f);

        void Stadtzeichen()
        {
            var w = NachtUngwemar.I; if (!w) { if (!stadtAn) return; stadtAn = false; stadtFlammen = -1; flammenIst = -1; foreach (var a in augen) a.r.style.display = DisplayStyle.None; if (lied != null) lied.style.display = DisplayStyle.None; return; }
            stadtAn = true; int fl = Spiel.I.Flammen; if (fl != stadtFlammen) { stadtFlammen = fl; for (int i = 0; i < 3; i++) ((Zeichnung)ziele[i]).Setze(LaterneP, i < fl ? Aus : Mild); gegnerZeile.text = fl < 3 ? $"{fl} von 3 gelöscht" : "Der Weg ist dunkel"; }
            int n = 0; foreach (var b in w.Blicke)
            {
                if (b.zeigt < .03f || !b.g || !b.g.Sichtbar) continue; var p = Schirm(b.g.transform.position + Vector3.up * (2.35f * b.g.transform.localScale.y), out bool da); if (!da) continue; if (n == augen.Count) augen.Add(NeuesAuge()); var a = augen[n++]; a.r.style.display = DisplayStyle.Flex; Stelle(a.r, p + new Vector2(-21, -21)); var c = Color.Lerp(Mild, Heiss, Mathf.SmoothStep(0, 1, b.zeigt)); a.z.Setze(AugeP, Rund(c)); a.f.style.height = Length.Percent(Mathf.Clamp01(b.zeigt) * 100); a.f.style.backgroundColor = new Color(c.r, c.g, c.b, .55f); a.r.style.opacity = Mathf.Clamp01(.35f + b.zeigt * 1.2f);
            }
            for (; n < augen.Count; n++) augen[n].r.style.display = DisplayStyle.None; Liedstreifen(w);
        }
        /// Farbe in groben Stufen, sonst zeichnet sich das Auge jedes Bild neu.
        static Color Rund(Color c) => new(Mathf.Round(c.r * 12) / 12, Mathf.Round(c.g * 12) / 12, Mathf.Round(c.b * 12) / 12, 1);
        Augenbild NeuesAuge()
        {
            var f = new VisualElement(); f.style.position = Position.Absolute; f.style.left = f.style.right = f.style.bottom = 0; var dose = new VisualElement(); dose.style.position = Position.Absolute; dose.style.left = 3; dose.style.right = 3; dose.style.top = 11; dose.style.height = 20; dose.style.overflow = Overflow.Hidden; var rund = new Length(50, LengthUnit.Percent); dose.style.borderTopLeftRadius = dose.style.borderTopRightRadius = dose.style.borderBottomLeftRadius = dose.style.borderBottomRightRadius = rund; dose.style.backgroundColor = new Color(.03f, .02f, .05f, .6f); dose.Add(f);
            var z = new Zeichnung(AugeP, Mild, 6); z.style.position = Position.Absolute; z.style.left = z.style.top = 0; z.style.width = z.style.height = 42; var r = new VisualElement(); r.style.position = Position.Absolute; r.style.left = r.style.top = 0; r.style.width = r.style.height = 42; r.Add(dose); r.Add(z); Still(r); welt.Add(r); return new Augenbild { r = r, f = f, z = z };
        }
        void Liedstreifen(NachtUngwemar w)
        {
            bool an = w.Singt || w.Muede > .02f; if (lied == null) { if (!an) return; BaueLied(); } lied.style.display = an ? DisplayStyle.Flex : DisplayStyle.None; if (!an) return; float m = w.Muede; liedFuell.style.height = Length.Percent(m * 100); liedFuell.style.backgroundColor = Color.Lerp(new Color(.62f, .58f, .95f, .9f), new Color(1f, .82f, .62f, 1f), Mathf.InverseLerp(.5f, 1, m)); lied.style.opacity = m > .7f ? .7f + .3f * Mathf.Sin(Time.unscaledTime * 8) : .92f;
            for (int i = 0; i < 4; i++) { bool l = i < w.Uhren.Count && w.Uhren[i].An; liedUhr[i].style.backgroundColor = l ? new Color(1f, .80f, .52f) : new Color(.20f, .18f, .28f, .8f); }
        }
        void BaueLied()
        {
            lied = new VisualElement(); lied.style.position = Position.Absolute; lied.style.right = 34; lied.style.top = Length.Percent(38); lied.style.width = 40; lied.style.height = 250; lied.style.alignItems = Align.Center; var mond = new Zeichnung(MondP, Mild, 6); mond.style.width = mond.style.height = 34; lied.Add(mond);
            var rohr = new VisualElement(); rohr.style.width = 12; rohr.style.height = 150; rohr.style.marginTop = 6; rohr.style.backgroundColor = new Color(.04f, .03f, .07f, .75f); rohr.style.overflow = Overflow.Hidden; rohr.style.borderTopLeftRadius = rohr.style.borderTopRightRadius = rohr.style.borderBottomLeftRadius = rohr.style.borderBottomRightRadius = 6; liedFuell = new VisualElement(); liedFuell.style.position = Position.Absolute; liedFuell.style.left = liedFuell.style.right = liedFuell.style.bottom = 0; rohr.Add(liedFuell); lied.Add(rohr);
            var reihe = new VisualElement(); reihe.style.flexDirection = FlexDirection.Row; reihe.style.marginTop = 8; for (int i = 0; i < 4; i++) { var p = new VisualElement(); p.style.width = p.style.height = 8; p.style.marginLeft = p.style.marginRight = 1.5f; p.style.borderTopLeftRadius = p.style.borderTopRightRadius = p.style.borderBottomLeftRadius = p.style.borderBottomRightRadius = 4; liedUhr[i] = p; reihe.Add(p); } lied.Add(reihe); Still(lied); hud.Add(lied);
        }
    }
}
