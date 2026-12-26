using System.Globalization;
using UnityEngine;
using UnityEngine.UIElements;

namespace Nachtjahre
{
    /// Strichzeichnung aus einem Pfad (M L C Z O, Feld 100 × 100): Fähigkeiten, Stücke, Siegel.
    public class Zeichnung : VisualElement
    {
        string pfad; Color farbe = Color.white; float dicke = 5; public Zeichnung(string p, Color f, float d = 5) { pfad = p; farbe = f; dicke = d; pickingMode = PickingMode.Ignore; AddToClassList("zeichnung"); generateVisualContent += Male; }
        public void Setze(string p, Color f) { if (pfad == p && farbe == f) return; pfad = p; farbe = f; MarkDirtyRepaint(); }
        void Male(MeshGenerationContext c) { var r = contentRect; if (string.IsNullOrEmpty(pfad) || r.width < 2) return; float s = Mathf.Min(r.width, r.height) / 100; var m = new Vector2(r.center.x - 50 * s, r.center.y - 50 * s); var p = c.painter2D; Strich(p, pfad, m, s, new Color(0, 0, 0, .55f * farbe.a), dicke * s + 3); Strich(p, pfad, m, s, farbe, dicke * s); }
        public static void Strich(Painter2D p, string pfad, Vector2 m, float s, Color f, float dicke)
        {
            p.strokeColor = f; p.lineWidth = Mathf.Max(1, dicke); p.lineCap = LineCap.Round; p.lineJoin = LineJoin.Round; var k = pfad.Split(' ', System.StringSplitOptions.RemoveEmptyEntries); int i = 0; bool offen = false; float Z() => float.Parse(k[i++], CultureInfo.InvariantCulture); Vector2 P() { float x = Z(), y = Z(); return m + new Vector2(x, y) * s; }
            while (i < k.Length) switch (k[i++])
            {
                case "M": if (offen) p.Stroke(); p.BeginPath(); offen = true; p.MoveTo(P()); break; case "L": p.LineTo(P()); break; case "C": { var a = P(); var b = P(); p.BezierCurveTo(a, b, P()); break; } case "Z": p.ClosePath(); break;
                case "O": { if (offen) p.Stroke(); offen = false; var o = P(); float r = Z() * s; p.BeginPath(); p.Arc(o, r, 0, 360); p.ClosePath(); p.Stroke(); break; }
            }
            if (offen) p.Stroke();
        }
    }

    /// Hauswappen: blattförmiger Schild in Hausfarbe, Zeichen in der zweiten Farbe.
    public class Wappen : VisualElement
    {
        Haus h; public Wappen(Haus haus) { h = haus; pickingMode = PickingMode.Ignore; AddToClassList("wappen"); generateVisualContent += Male; }
        public void Setze(Haus haus) { h = haus; MarkDirtyRepaint(); }
        void Male(MeshGenerationContext c)
        {
            if (h == null) return; var r = contentRect; float s = Mathf.Min(r.width, r.height * .86f) / 100; if (s <= 0) return; var m = new Vector2(r.center.x - 50 * s, r.center.y - 58 * s); var p = c.painter2D; var f = Daten.Farbe(h.farbe); Vector2 P(float x, float y) => m + new Vector2(x, y) * s;
            void Schild(float e) { p.BeginPath(); p.MoveTo(P(50, 0 + e)); p.BezierCurveTo(P(66, 8 + e), P(84, 10 + e), P(98 - e, 6 + e)); p.BezierCurveTo(P(102 - e, 60), P(84 - e * .6f, 96 - e), P(50, 116 - e * 1.4f)); p.BezierCurveTo(P(16 + e * .6f, 96 - e), P(-2 + e, 60), P(2 + e, 6 + e)); p.BezierCurveTo(P(16, 10 + e), P(34, 8 + e), P(50, 0 + e)); p.ClosePath(); }
            Schild(0); p.fillColor = new Color(.05f, .045f, .04f); p.Fill(); Schild(3); p.fillColor = Color.Lerp(f, Color.black, .45f); p.Fill(); Schild(9); p.fillColor = Color.Lerp(f, Color.black, .18f); p.Fill(); Schild(3); p.strokeColor = new Color(.80f, .66f, .40f); p.lineWidth = Mathf.Max(1, 2.4f * s); p.Stroke();
            var hell = Daten.Farbe(h.farbe2); Zeichnung.Strich(p, h.wappen, m + new Vector2(22, 24) * s, s * .56f, new Color(0, 0, 0, .5f), 7.5f * s); Zeichnung.Strich(p, h.wappen, m + new Vector2(22, 24) * s, s * .56f, hell, 3.8f * s);
        }
    }

    /// Lebens- und Kraftgefäß in Form eines Blattes.
    public class Blatt : VisualElement
    {
        readonly Color voll, tief; float wert = 1, spur = 1, schild; public Blatt(Color v, Color t) { voll = v; tief = t; pickingMode = PickingMode.Ignore; AddToClassList("blatt"); generateVisualContent += Male; }
        public void Setze(float w, float s = 0) { w = Mathf.Clamp01(w); float n = w > spur ? w : Mathf.MoveTowards(spur, w, Time.unscaledDeltaTime * .55f); if (Mathf.Abs(w - wert) < .002f && Mathf.Abs(n - spur) < .001f && Mathf.Abs(s - schild) < .01f) return; wert = w; spur = n; schild = s; MarkDirtyRepaint(); }
        static float Weite(float y) => Mathf.Pow(Mathf.Sin(Mathf.PI * Mathf.Pow(y, .82f)), .82f);
        // Fünf Streifen quer über das Blatt, vom dunklen Rand über den Glanz links zur Schattenseite: So wirkt es gewölbt wie Glas.
        static readonly float[] Quer = { -1, -.66f, -.30f, .15f, .62f, 1 }, Licht = { .26f, .80f, 1.30f, .96f, .58f, .20f };
        static void Fuell(MeshGenerationContext c, Rect r, float von, float bis, float e, Color unten, Color oben)
        {
            if (bis - von < .004f) return; const int N = 24, Q = 6; var m = c.Allocate((N + 1) * Q, N * (Q - 1) * 6);
            for (int k = 0; k <= N; k++) { float y = Mathf.Lerp(von, bis, k / (float)N), w = Weite(y) * (r.width / 2 - e), py = r.yMax - e - y * (r.height - 2 * e); var g = Color.Lerp(unten, oben, y); for (int q = 0; q < Q; q++) { float l = Licht[q]; m.SetNextVertex(new Vertex { position = new Vector3(r.center.x + Quer[q] * w, py, Vertex.nearZ), tint = new Color(Mathf.Min(1, g.r * l), Mathf.Min(1, g.g * l), Mathf.Min(1, g.b * l), g.a) }); } }
            for (int k = 0; k < N; k++) for (int q = 0; q < Q - 1; q++) { int a = k * Q + q, o = a + Q; m.SetNextIndex((ushort)o); m.SetNextIndex((ushort)(o + 1)); m.SetNextIndex((ushort)(a + 1)); m.SetNextIndex((ushort)o); m.SetNextIndex((ushort)(a + 1)); m.SetNextIndex((ushort)a); }
        }
        static void Umriss(Painter2D p, Rect r, float e, float dicke, Color f)
        {
            const int N = 28; p.strokeColor = f; p.lineWidth = dicke; p.BeginPath(); for (int k = 0; k <= 2 * N; k++) { float y = k <= N ? k / (float)N : 2 - k / (float)N; float w = Weite(Mathf.Clamp01(y)) * (r.width / 2 - e) * (k <= N ? 1 : -1); var q = new Vector2(r.center.x + w, r.yMax - e - y * (r.height - 2 * e)); if (k == 0) p.MoveTo(q); else p.LineTo(q); } p.ClosePath(); p.Stroke();
        }
        void Male(MeshGenerationContext c)
        {
            var r = contentRect; if (r.width < 4) return; const float e = 6; Fuell(c, r, 0, 1, e, new Color(.035f, .035f, .055f), new Color(.075f, .075f, .105f)); Fuell(c, r, wert, spur, e, new Color(.80f, .62f, .40f), new Color(1, .86f, .62f)); Fuell(c, r, 0, wert, e, Color.Lerp(tief, voll, .22f), voll);
            var p = c.painter2D; p.lineCap = LineCap.Round; p.lineJoin = LineJoin.Round; float hoch = r.height - 2 * e; float Y(float y) => r.yMax - e - y * hoch; float X(float y, float q) => r.center.x + Weite(y) * (r.width / 2 - e) * q;
            // Oberfläche mit Schein
            if (wert > .03f && wert < .985f) { var o = Color.Lerp(voll, Color.white, .6f); for (int i = 0; i < 2; i++) { p.strokeColor = Zier.A(o, i == 0 ? .28f : .95f); p.lineWidth = i == 0 ? 7 : 2; p.BeginPath(); p.MoveTo(new(X(wert, -.94f), Y(wert))); p.BezierCurveTo(new(X(wert, -.3f), Y(wert) + 4), new(X(wert, .3f), Y(wert) - 4), new(X(wert, .94f), Y(wert))); p.Stroke(); } }
            // Blattadern
            p.strokeColor = new Color(1, 1, 1, .11f); p.lineWidth = 1.4f; p.BeginPath(); p.MoveTo(new(r.center.x, Y(.03f))); p.LineTo(new(r.center.x, Y(.97f))); for (int k = 1; k < 6; k++) { float q = k / 6f; foreach (float v in new[] { -.62f, .62f }) { p.MoveTo(new(r.center.x, Y(q) + 8)); p.BezierCurveTo(new(X(q, v * .4f), Y(q) + 4), new(X(q, v * .8f), Y(q) - 2), new(X(q, v), Y(q) - 10)); } } p.Stroke();
            // Glanzstrich auf dem Glas
            p.strokeColor = new Color(1, 1, 1, .26f); p.lineWidth = 3.5f; p.BeginPath(); for (int k = 0; k <= 10; k++) { float q = .42f + k * .038f; var o = new Vector2(X(q, -.70f), Y(q)); if (k == 0) p.MoveTo(o); else p.LineTo(o); } p.Stroke();
            // Fassung: Schatten, Bronze, heller Grat, unten zwei Silberblätter, oben ein Stein
            Umriss(p, r, e, 8, new Color(0, 0, 0, .55f)); Umriss(p, r, e, 4.4f, new Color(.42f, .32f, .17f)); Umriss(p, r, e - .8f, 1.5f, new Color(.93f, .78f, .48f)); var fu = new Vector2(r.center.x, r.yMax - 4); foreach (var (g, l) in new[] { (-28f, 34f), (-152f, 34f), (-58f, 20f), (-122f, 20f) }) Zier.Blatt(p, fu, g, l, l * .2f, Zier.Silber); Zier.Raute(p, fu, 5, 7, Zier.Gold); var ko = new Vector2(r.center.x, r.yMin + 7); Zier.Raute(p, ko, 6, 9, new Color(.42f, .32f, .17f)); Zier.Raute(p, ko, 4, 6.5f, Color.Lerp(voll, Color.white, .45f));
            if (schild > 0) for (int i = 0; i < 2; i++) { p.strokeColor = new Color(1, .92f, .6f, i == 0 ? .3f : .95f); p.lineWidth = i == 0 ? 9 : 3; p.BeginPath(); for (int k = 0; k <= 28; k++) { float q = k / 28f * Mathf.Clamp01(schild); var v = new Vector2(X(q, 1) + 1, Y(q)); if (k == 0) p.MoveTo(v); else p.LineTo(v); } p.Stroke(); }
        }
    }

    /// Dunkler Grund hinter der Leiste, zu den Seiten auslaufend, mit Silberlinie und Blättern.
    public class Sockel : VisualElement
    {
        public Sockel() { pickingMode = PickingMode.Ignore; AddToClassList("sockel"); generateVisualContent += Male; }
        static void Male(MeshGenerationContext c)
        {
            var r = c.visualElement.contentRect; if (r.width < 40) return; var m = c.Allocate(12, 36); float[] x = { 0, .14f, .86f, 1 }, y = { 0, .4f, 1 }, a = { 0, .80f, .92f }; for (int i = 0; i < 3; i++) for (int k = 0; k < 4; k++) m.SetNextVertex(new Vertex { position = new Vector3(r.xMin + r.width * x[k], r.yMin + r.height * y[i], Vertex.nearZ), tint = new Color(.024f, .028f, .046f, k is 0 or 3 ? 0 : a[i]) });
            for (int i = 0; i < 2; i++) for (int k = 0; k < 3; k++) { int o = i * 4 + k; foreach (int q in new[] { o, o + 1, o + 5, o, o + 5, o + 4 }) m.SetNextIndex((ushort)q); }
            var p = c.painter2D; p.lineCap = LineCap.Round; float u = r.yMax - 12; foreach (float v in new[] { -1f, 1f }) { float rand = r.center.x + v * (r.width / 2 - 8), innen = r.center.x + v * 30; Zier.Linie(p, new(innen, u), new(rand - v * 34, u), 1.2f, Zier.A(Zier.Bronze, .8f)); Zier.Blatt(p, new(rand - v * 34, u), v > 0 ? -14 : 194, 32, 6, Zier.A(Zier.Silber, .85f)); Zier.Blatt(p, new(rand - v * 44, u), v > 0 ? -58 : 238, 18, 4, Zier.A(Zier.Silber, .7f)); }
        }
    }

    /// Zehn Abschnitte auf der Erfahrungsleiste
    public class Epstriche : VisualElement
    {
        public Epstriche() { pickingMode = PickingMode.Ignore; AddToClassList("voll"); generateVisualContent += c => { var r = contentRect; var p = c.painter2D; for (int i = 1; i < 10; i++) { float x = r.xMin + r.width * i / 10; Zier.Linie(p, new(x, r.yMin), new(x, r.yMax), 1.5f, new Color(.02f, .02f, .04f, .85f)); } }; }
    }

    /// Blätter an den Enden eines Balkens
    public class Balkenzier : VisualElement
    {
        public Balkenzier() { pickingMode = PickingMode.Ignore; AddToClassList("balkenzier"); generateVisualContent += c => { var r = contentRect; if (r.width < 90) return; var p = c.painter2D; foreach (float v in new[] { -1f, 1f }) { var o = new Vector2(r.center.x + v * (r.width / 2 - 34), r.center.y); foreach (var (g, l) in new[] { (0f, 32f), (-38f, 22f), (38f, 22f) }) Zier.Blatt(p, o, v > 0 ? g : 180 - g, l, l * .2f, Zier.Silber); Zier.Raute(p, o, 6, 10, Zier.Gold); } }; }
    }

    /// Fassung der Karte: Bronzering mit hellem Grat, innen eine Silberlinie, an vier Seiten Blätter.
    public class Kartenring : VisualElement
    {
        public Kartenring() { pickingMode = PickingMode.Ignore; AddToClassList("voll"); generateVisualContent += Male; }
        void Male(MeshGenerationContext c)
        {
            var r = contentRect; if (r.width < 40) return; var p = c.painter2D; float R = Mathf.Min(r.width, r.height) / 2; void Kreis(float q, float d, Color f) { p.strokeColor = f; p.lineWidth = d; p.BeginPath(); p.Arc(r.center, q, 0, 360); p.ClosePath(); p.Stroke(); }
            Kreis(R - 1, 9, new Color(0, 0, 0, .5f)); Kreis(R - 2, 5, new Color(.42f, .32f, .17f)); Kreis(R - 1, 1.5f, new Color(.93f, .78f, .48f)); Kreis(R - 9, 1, Zier.A(Zier.Silber, .4f));
            for (int i = 0; i < 4; i++) { float g = i * 90 - 90, a = g * Mathf.Deg2Rad; var o = r.center + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * (R - 2); Zier.Blatt(p, o, g + 100, 26, 5, Zier.Silber); Zier.Blatt(p, o, g - 100, 26, 5, Zier.Silber); Zier.Raute(p, o, 6, 8, new Color(.30f, .22f, .11f)); Zier.Raute(p, o, 4, 6, i == 0 ? Zier.Gold : new Color(.80f, .66f, .42f)); }
        }
    }
    /// Abdunkelung zum Kartenrand
    public class Kartentiefe : VisualElement { public Kartentiefe() { pickingMode = PickingMode.Ignore; AddToClassList("voll"); style.backgroundImage = Weich.Kreis; style.unityBackgroundImageTintColor = new Color(.012f, .014f, .026f, .92f); } }

    /// Fortschritt einer Bewährung rund um ein Zeichen, im Uhrzeigersinn von oben. eckig folgt dem Rand eines Fachs.
    public class Tatring : VisualElement
    {
        float wert; readonly Color f; readonly bool eckig; public Tatring(float w, Color farbe, bool eck = true) { wert = Mathf.Clamp01(w); f = farbe; eckig = eck; pickingMode = PickingMode.Ignore; AddToClassList("tatring"); generateVisualContent += Male; }
        public void Setze(float w) { w = Mathf.Clamp01(w); if (w == wert) return; wert = w; MarkDirtyRepaint(); }
        void Male(MeshGenerationContext c)
        {
            var r = contentRect; if (r.width < 8) return; var p = c.painter2D; p.lineCap = LineCap.Butt; p.lineJoin = LineJoin.Round; float R = Mathf.Min(r.width, r.height) / 2 - 3; var m = r.center;
            Vector2 P(float t) { float a = t * Mathf.PI * 2, x = Mathf.Sin(a), y = -Mathf.Cos(a); if (!eckig) return m + new Vector2(x, y) * R; float n = Mathf.Pow(Mathf.Pow(Mathf.Abs(x), 9) + Mathf.Pow(Mathf.Abs(y), 9), 1 / 9f); return m + new Vector2(x, y) / n * R; }
            void Bogen(float bis, float d, Color g) { p.strokeColor = g; p.lineWidth = d; p.BeginPath(); int n = Mathf.Max(2, Mathf.CeilToInt(72 * bis)); for (int i = 0; i <= n; i++) { var q = P(bis * i / n); if (i == 0) p.MoveTo(q); else p.LineTo(q); } if (bis >= 1) p.ClosePath(); p.Stroke(); }
            Bogen(1, 5, new Color(0, 0, 0, .6f)); Bogen(1, 3, new Color(.30f, .30f, .36f, .9f)); if (wert <= 0) return; bool ganz = wert >= 1; if (ganz) Bogen(1, 7, new Color(1, .82f, .46f, .28f)); Bogen(wert, 3.6f, ganz ? Zier.Gold : Color.Lerp(f, Color.white, .25f)); if (!ganz) Zier.Raute(p, P(wert), 4, 5, Color.white);
        }
    }

    /// Die Waage: Bogen von Dunkel nach Licht mit wanderndem Zeiger.
    public class Waagebogen : VisualElement
    {
        float w, mitte = 22; public Waagebogen() { pickingMode = PickingMode.Ignore; AddToClassList("waage"); generateVisualContent += Male; }
        public void Setze(float wert, float m) { if (Mathf.Abs(wert - w) < .25f && m == mitte) return; w = Mathf.Lerp(w, wert, Mathf.Clamp01(Time.unscaledDeltaTime * 14)); if (Mathf.Abs(wert - w) < .3f) w = wert; mitte = m; MarkDirtyRepaint(); }
        void Male(MeshGenerationContext c)
        {
            var r = contentRect; if (r.width < 10) return; var p = c.painter2D; float R = r.width * .95f; var m = new Vector2(r.center.x, r.yMin + 16 + R); const float H = 29; Vector2 P(float v, float rad) { float a = v / 100 * H * Mathf.Deg2Rad; return m + new Vector2(Mathf.Sin(a), -Mathf.Cos(a)) * rad; }
            void Bogen(float a, float b, Color f, float d) { p.strokeColor = f; p.lineWidth = d; p.lineCap = LineCap.Butt; p.BeginPath(); for (int k = 0; k <= 16; k++) { var q = P(Mathf.Lerp(a, b, k / 16f), R); if (k == 0) p.MoveTo(q); else p.LineTo(q); } p.Stroke(); }
            Bogen(-102, 102, new Color(.62f, .50f, .28f), 13); Bogen(-101, 101, new Color(.03f, .03f, .045f), 10); var du = new Color(.50f, .24f, .85f); var li = new Color(1, .80f, .36f); for (int k = 0; k < 10; k++) { float a = k * 10, b = a + 10; Bogen(-b, -a, Color.Lerp(new Color(.16f, .13f, .24f), du, b / 100), 6); Bogen(a, b, Color.Lerp(new Color(.24f, .19f, .11f), li, b / 100), 6); }
            bool gut = Mathf.Abs(w) <= mitte; Bogen(-mitte, mitte, gut ? new Color(.55f, .95f, .80f) : new Color(.28f, .42f, .38f), 6); foreach (float g in new[] { -60f, 60f }) { p.strokeColor = new Color(.9f, .8f, .55f); p.lineWidth = 2; p.BeginPath(); p.MoveTo(P(g, R - 7)); p.LineTo(P(g, R + 7)); p.Stroke(); }
            var z = Mathf.Clamp(w, -100, 100); var fz = gut ? new Color(.8f, 1, .92f) : z > 0 ? new Color(1, .9f, .6f) : new Color(.78f, .6f, 1); p.fillColor = new Color(0, 0, 0, .7f); Raute(9.5f); p.fillColor = fz; Raute(7); void Raute(float g) { p.BeginPath(); p.MoveTo(P(z, R + g * 1.7f)); p.LineTo(P(z + g * .32f, R)); p.LineTo(P(z, R - g * 1.7f)); p.LineTo(P(z - g * .32f, R)); p.ClosePath(); p.Fill(); }
        }
    }

    /// Dunkler Verlauf von links, damit Text vor hellem Stein lesbar bleibt.
    public class Schleier : VisualElement
    {
        public Schleier() { pickingMode = PickingMode.Ignore; AddToClassList("schleier"); generateVisualContent += c => { var r = contentRect; var m = c.Allocate(8, 18); float[] x = { 0, .45f, .75f, 1 }, a = { .88f, .72f, .30f, 0 }; for (int i = 0; i < 4; i++) for (int k = 0; k < 2; k++) m.SetNextVertex(new Vertex { position = new Vector3(r.width * x[i], r.height * k, Vertex.nearZ), tint = new Color(.015f, .015f, .03f, a[i]) }); for (int i = 0; i < 3; i++) foreach (int n in new[] { 0, 2, 1, 1, 2, 3 }) m.SetNextIndex((ushort)(i * 2 + n)); }; }
    }

    /// Abkühlzeit als ablaufende Scheibe über einem Zeichen.
    public class Uhr : VisualElement
    {
        float k; public Uhr() { pickingMode = PickingMode.Ignore; AddToClassList("uhr"); generateVisualContent += c => { if (k <= 0) return; var r = contentRect; var p = c.painter2D; p.fillColor = new Color(.01f, .01f, .03f, .74f); p.BeginPath(); p.MoveTo(r.center); p.Arc(r.center, r.width * .72f, -90, -90 + 360 * k); p.ClosePath(); p.Fill(); }; }
        public void Setze(float w) { w = Mathf.Ceil(Mathf.Clamp01(w) * 120) / 120; if (w == k) return; k = w; MarkDirtyRepaint(); }
    }

    /// Pinselstriche, die alle Tafeln teilen: Blatt, Ranke, Raute.
    public static class Zier
    {
        public static readonly Color Silber = new(.74f, .78f, .84f), Bronze = new(.62f, .50f, .28f), Gold = new(1f, .82f, .46f);
        public static void Blatt(Painter2D p, Vector2 o, float grad, float lang, float breit, Color f)
        {
            float a = grad * Mathf.Deg2Rad; var d = new Vector2(Mathf.Cos(a), Mathf.Sin(a)); var q = new Vector2(-d.y, d.x) * breit; var e = o + d * lang; p.fillColor = f; p.BeginPath(); p.MoveTo(o); p.BezierCurveTo(o + d * lang * .25f + q, o + d * lang * .7f + q * .9f, e); p.BezierCurveTo(o + d * lang * .7f - q * .9f, o + d * lang * .25f - q, o); p.ClosePath(); p.Fill();
        }
        public static void Raute(Painter2D p, Vector2 m, float b, float h, Color f) { p.fillColor = f; p.BeginPath(); p.MoveTo(m + new Vector2(0, -h)); p.LineTo(m + new Vector2(b, 0)); p.LineTo(m + new Vector2(0, h)); p.LineTo(m + new Vector2(-b, 0)); p.ClosePath(); p.Fill(); }
        public static void Linie(Painter2D p, Vector2 a, Vector2 b, float d, Color f) { p.strokeColor = f; p.lineWidth = d; p.BeginPath(); p.MoveTo(a); p.LineTo(b); p.Stroke(); }
        public static Color A(Color c, float a) { c.a = a; return c; }
    }

    /// Rahmen der großen Tafeln: doppelte Linie, in den Ecken Silberranken mit Blättern, oben und unten eine Mitte.
    public class Rahmen : VisualElement
    {
        public Rahmen() { pickingMode = PickingMode.Ignore; AddToClassList("rahmen"); generateVisualContent += Male; }
        void Male(MeshGenerationContext c)
        {
            var r = contentRect; if (r.width < 200) return; var p = c.painter2D; p.lineCap = LineCap.Round; p.lineJoin = LineJoin.Round; const float e = 9; float x0 = r.xMin + e, x1 = r.xMax - e, y0 = r.yMin + e, y1 = r.yMax - e; var li = Zier.A(Zier.Silber, .30f);
            Zier.Linie(p, new(x0 + 130, y0), new(r.center.x - 84, y0), 1, li); Zier.Linie(p, new(r.center.x + 84, y0), new(x1 - 130, y0), 1, li); Zier.Linie(p, new(x0 + 130, y1), new(r.center.x - 54, y1), 1, li); Zier.Linie(p, new(r.center.x + 54, y1), new(x1 - 130, y1), 1, li); Zier.Linie(p, new(x0, y0 + 130), new(x0, y1 - 130), 1, li); Zier.Linie(p, new(x1, y0 + 130), new(x1, y1 - 130), 1, li);
            Ecke(p, new(x0, y0), 1, 1); Ecke(p, new(x1, y0), -1, 1); Ecke(p, new(x0, y1), 1, -1); Ecke(p, new(x1, y1), -1, -1); Mitte(p, new(r.center.x, y0), 1, 1); Mitte(p, new(r.center.x, y1), -1, .62f);
        }
        static void Ecke(Painter2D p, Vector2 o, float sx, float sy)
        {
            Vector2 P(float x, float y) => o + new Vector2(x * sx, y * sy); float W(float g) { float a = g * Mathf.Deg2Rad; return Mathf.Atan2(Mathf.Sin(a) * sy, Mathf.Cos(a) * sx) * Mathf.Rad2Deg; } var s = Zier.A(Zier.Silber, .85f);
            p.strokeColor = s; p.lineWidth = 1.8f; p.BeginPath(); p.MoveTo(P(0, 130)); p.BezierCurveTo(P(0, 74), P(2, 34), P(20, 20)); p.BezierCurveTo(P(34, 2), P(74, 0), P(130, 0)); p.Stroke();
            p.strokeColor = Zier.A(Zier.Bronze, .9f); p.lineWidth = 1.4f; p.BeginPath(); p.MoveTo(P(20, 20)); p.BezierCurveTo(P(40, 26), P(50, 40), P(42, 50)); p.BezierCurveTo(P(35, 57), P(25, 49), P(31, 41)); p.Stroke();
            p.BeginPath(); p.MoveTo(P(6, 56)); p.BezierCurveTo(P(16, 60), P(24, 74), P(16, 84)); p.Stroke(); p.BeginPath(); p.MoveTo(P(56, 6)); p.BezierCurveTo(P(60, 16), P(74, 24), P(84, 16)); p.Stroke();
            foreach (var (x, y, g, l) in new[] { (17f, 23f, 45f, -20f), (10f, 38f, 108f, 24f), (38f, 10f, -18f, 24f), (3f, 74f, 62f, 20f), (74f, 3f, 28f, 20f), (1f, 104f, 74f, 17f), (104f, 1f, 16f, 17f), (16f, 84f, 100f, 13f), (84f, 16f, -10f, 13f) }) Zier.Blatt(p, P(x, y), l < 0 ? W(g + 180) : W(g), Mathf.Abs(l), Mathf.Abs(l) * .24f, s);
            Zier.Raute(p, P(20, 20), 4, 5.5f, Zier.Gold);
        }
        static void Mitte(Painter2D p, Vector2 o, float sy, float g)
        {
            var s = Zier.A(Zier.Silber, .85f); foreach (float v in new[] { -1f, 1f }) { Vector2 P(float x, float y) => o + new Vector2(x * v, y * sy) * g; p.strokeColor = s; p.lineWidth = 1.6f; p.BeginPath(); p.MoveTo(P(84, 0)); p.BezierCurveTo(P(60, 0), P(44, 9), P(26, 7)); p.BezierCurveTo(P(16, 6), P(12, 1), P(13, -2)); p.Stroke(); float W(float a) { float b = a * Mathf.Deg2Rad; return Mathf.Atan2(Mathf.Sin(b) * sy, Mathf.Cos(b) * v) * Mathf.Rad2Deg; } Zier.Blatt(p, P(58, 3), W(38), 17 * g, 4.4f * g, s); Zier.Blatt(p, P(40, 7), W(-34), 15 * g, 4 * g, s); }
            Zier.Raute(p, o + new Vector2(0, 2 * sy), 7 * g, 11 * g, Zier.Gold); Zier.Raute(p, o + new Vector2(0, 2 * sy), 3.4f * g, 6 * g, new Color(.35f, .18f, .06f));
        }
    }

    /// Überschrift mit auslaufender Linie und Blatt.
    public class Trennblatt : VisualElement
    {
        public Trennblatt() { pickingMode = PickingMode.Ignore; AddToClassList("trennblatt"); generateVisualContent += c => { var r = contentRect; if (r.width < 20) return; var p = c.painter2D; float y = r.center.y; Zier.Linie(p, new(r.xMin, y), new(r.xMax - 26, y), 1, Zier.A(Zier.Bronze, .55f)); Zier.Blatt(p, new(r.xMax - 24, y), 0, 22, 4.5f, Zier.A(Zier.Silber, .8f)); }; }
    }

    /// Grund eines Fachs: tiefer Verlauf in der Farbe der Seltenheit, ab „Meisterlich“ Blätter in den Ecken.
    public class Fachgrund : VisualElement
    {
        readonly Color f; readonly int rang; public Fachgrund(Color farbe, int seltenheit) { f = farbe; rang = seltenheit; pickingMode = PickingMode.Ignore; AddToClassList("fachgrund"); generateVisualContent += Male; }
        void Male(MeshGenerationContext c)
        {
            var r = contentRect; if (r.width < 8) return; var p = c.painter2D; var tief = new Color(.022f, .025f, .042f); float k = rang <= 0 ? .10f : rang == 1 ? .26f : rang == 2 ? .36f : .46f;
var g = c.Allocate(9, 24); void V(float x, float y, Color t) => g.SetNextVertex(new Vertex { position = new Vector3(r.xMin + r.width * x, r.yMin + r.height * y, Vertex.nearZ), tint = t }); var rand = Color.Lerp(tief, f, k * .22f); V(.5f, .72f, Color.Lerp(tief, f, k)); V(0, 0, tief); V(.5f, 0, tief); V(1, 0, tief); V(1, .5f, rand); V(1, 1, rand); V(.5f, 1, Color.Lerp(tief, f, k * .7f)); V(0, 1, rand); V(0, .5f, rand); for (int i = 0; i < 8; i++) { g.SetNextIndex(0); g.SetNextIndex((ushort)(1 + i)); g.SetNextIndex((ushort)(1 + (i + 1) % 8)); } if (rang < 1) return;
            p.strokeColor = Zier.A(f, rang > 1 ? .55f : .28f); p.lineWidth = 1; const float e = 4; p.BeginPath(); p.MoveTo(new(r.xMin + e, r.yMin + e)); p.LineTo(new(r.xMax - e, r.yMin + e)); p.LineTo(new(r.xMax - e, r.yMax - e)); p.LineTo(new(r.xMin + e, r.yMax - e)); p.ClosePath(); p.Stroke(); if (rang < 2) return;
            float l = r.width * (rang > 2 ? .24f : .17f); var h = Color.Lerp(f, Color.white, .25f); Zier.Blatt(p, new(r.xMin + 1, r.yMin + 1), 45, l, l * .22f, h); Zier.Blatt(p, new(r.xMax - 1, r.yMin + 1), 135, l, l * .22f, h); Zier.Blatt(p, new(r.xMin + 1, r.yMax - 1), -45, l, l * .22f, h); Zier.Blatt(p, new(r.xMax - 1, r.yMax - 1), -135, l, l * .22f, h);
        }
    }

    /// Zwei weiße Verlaufsbilder, einmal gerechnet und überall nur getönt: ein Schein, der zum Rand auf null fällt, und ein Rand, der zur Mitte auf null fällt.
    [Unity.Scripting.LifecycleManagement.NoAutoStaticsCleanup]
    public static class Weich
    {
        static Texture2D schein, rand, kreis; public static Texture2D Kreis => kreis ? kreis : kreis = Baue((x, y) => Mathf.SmoothStep(0, 1, Mathf.InverseLerp(.55f, 1.02f, Mathf.Sqrt(x * x + y * y))));
        public static Texture2D Schein => schein ? schein : schein = Baue((x, y) => { float d = Mathf.Clamp01(1 - Mathf.Sqrt(x * x + y * y)); return d * d * (3 - 2 * d); }); public static Texture2D Rand => rand ? rand : rand = Baue((x, y) => Mathf.SmoothStep(0, 1, Mathf.InverseLerp(.58f, .97f, Mathf.Pow(Mathf.Abs(x * x * x) + Mathf.Abs(y * y * y), 1 / 3f))));
        static Texture2D Baue(System.Func<float, float, float> a) { const int n = 128; var t = new Texture2D(n, n, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear, hideFlags = HideFlags.HideAndDontSave }; var p = new Color32[n * n]; for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) p[y * n + x] = new Color32(255, 255, 255, (byte)Mathf.RoundToInt(255 * a(x / (n - 1f) * 2 - 1, y / (n - 1f) * 2 - 1))); t.SetPixels32(p); t.Apply(false, true); return t; }
    }

    /// Weicher Schein hinter einem Zeichen.
    public class Schimmer : VisualElement
    {
        public Schimmer(Color farbe, string klasse = null) { pickingMode = PickingMode.Ignore; AddToClassList("schimmer"); if (klasse != null) AddToClassList(klasse); style.backgroundImage = Weich.Schein; style.unityBackgroundImageTintColor = farbe; }
    }

    /// Dunkler Verlauf an den Rändern eines Bildes, damit es ohne Kante in die Tafel übergeht.
    public class Randschatten : VisualElement
    {
        public Randschatten(Color f) { pickingMode = PickingMode.Ignore; AddToClassList("voll"); style.backgroundImage = Weich.Rand; style.unityBackgroundImageTintColor = f; }
    }

    /// Füllstand eines Pfads mit Marken, zum Beispiel bei 12 und 20 Punkten.
    public class Fuellstand : VisualElement
    {
        readonly int wert, ende; readonly int[] marken; readonly Color f; public Fuellstand(int w, int voll, int[] m, Color farbe) { wert = w; ende = voll; marken = m; f = farbe; pickingMode = PickingMode.Ignore; AddToClassList("fuellstand"); generateVisualContent += Male; }
        void Male(MeshGenerationContext c)
        {
            var r = contentRect; if (r.width < 10) return; var p = c.painter2D; p.lineCap = LineCap.Round; float y = r.center.y, a = r.xMin + 5, b = r.xMax - 7; float X(float v) => Mathf.Lerp(a, b, Mathf.Clamp01(v / ende)); Zier.Linie(p, new(a, y), new(b, y), 7, Zier.A(Zier.Bronze, .5f)); Zier.Linie(p, new(a, y), new(b, y), 5, new Color(.03f, .03f, .05f)); if (wert > 0) Zier.Linie(p, new(a, y), new(X(wert), y), 5, f);
            foreach (int m in marken) { bool da = wert >= m; Zier.Raute(p, new(X(m), y), 6.5f, 9.5f, new Color(.03f, .03f, .05f)); Zier.Raute(p, new(X(m), y), 4.8f, 7.6f, da ? Color.Lerp(f, Color.white, .45f) : new Color(.38f, .37f, .36f)); }
        }
    }

    /// Verbindungen im Können-Baum: vom Vorgänger zur Fähigkeit, als Ranke mit Blatt.
    public class Baumlinien : VisualElement
    {
        public System.Collections.Generic.List<(VisualElement von, VisualElement nach, bool an, Color f)> l = new(); public Baumlinien() { pickingMode = PickingMode.Ignore; AddToClassList("voll"); generateVisualContent += Male; }
        void Male(MeshGenerationContext c)
        {
            if (contentRect.width < 4) return; var p = c.painter2D; p.lineCap = LineCap.Round; foreach (var (v, n, an, f) in l)
            {
                if (float.IsNaN(v.layout.width) || float.IsNaN(n.layout.width)) continue; var a = v.ChangeCoordinatesTo(this, new Vector2(v.layout.width / 2, v.layout.height)); var b = n.ChangeCoordinatesTo(this, new Vector2(n.layout.width / 2, 0)); float h = (b.y - a.y) * .5f; var o = an ? f : new Color(.42f, .43f, .50f, .55f);
                for (int k = 0; k < 2; k++) { p.strokeColor = k == 0 ? new Color(0, 0, 0, .5f) : o; p.lineWidth = k == 0 ? 6 : an ? 3 : 1.8f; p.BeginPath(); p.MoveTo(a); p.BezierCurveTo(a + new Vector2(0, h), b - new Vector2(0, h), b); p.Stroke(); } var m = (a + b) / 2; Zier.Blatt(p, m, b.x >= a.x ? 30 : 150, 13, 3.6f, o); Zier.Raute(p, b + new Vector2(0, -2), 4, 5, o);
            }
        }
    }

    /// Vieleck der Pfade. Jede Kante ist ein Mischpfad: Sie füllt sich von beiden Enden, ab der ersten Stufe leuchtet sie.
    public class Pfadstern : VisualElement
    {
        public struct Kante { public int a, b; public float vonA, vonB; public int stufe; public bool gilt; public Color fa, fb; } public Kante[] kanten; public int ecken; public float rand = 40;
        public Pfadstern() { pickingMode = PickingMode.Ignore; AddToClassList("voll"); generateVisualContent += Male; }
        /// Lage einer Ecke, 0–1 in einem Quadrat
        public static Vector2 Ecke(int i, int n, float rand) { float w = i * Mathf.PI * 2 / Mathf.Max(1, n); float r = .5f - rand; return new Vector2(.5f + Mathf.Sin(w) * r, .5f - Mathf.Cos(w) * r); }
        void Male(MeshGenerationContext c)
        {
            var r = contentRect; if (r.width < 20 || kanten == null) return; var p = c.painter2D; p.lineCap = LineCap.Round; float ra = rand / r.width; Vector2 O(int i) { var e = Ecke(i, ecken, ra); return new(r.xMin + e.x * r.width, r.yMin + e.y * r.height); } float d = Mathf.Max(1, r.width / 260);
            p.strokeColor = Zier.A(Zier.Bronze, .25f); p.lineWidth = 1; p.BeginPath(); p.Arc(r.center, r.width / 2 - rand, 0, 360); p.Stroke(); foreach (var k in kanten) if (!k.gilt) Zieh(k); foreach (var k in kanten) if (k.gilt) Zieh(k);
            void Zieh(Kante k)
            {
                var a = O(k.a); var b = O(k.b); var m = (a + b) / 2; Zier.Linie(p, a, b, 1.4f * d, new Color(.40f, .42f, .52f, .45f)); if (k.gilt) { Zier.Linie(p, a, b, 11 * d, new Color(1, .82f, .46f, .16f)); Zier.Linie(p, a, b, 6 * d, new Color(1, .82f, .46f, .34f)); }
                float w = (k.stufe > 0 ? 3.4f : 2.4f) * d; if (k.vonA > 0) Zier.Linie(p, a, Vector2.Lerp(a, m, k.vonA), w, k.stufe > 0 ? Color.Lerp(k.fa, Color.white, .3f) : k.fa); if (k.vonB > 0) Zier.Linie(p, b, Vector2.Lerp(b, m, k.vonB), w, k.stufe > 0 ? Color.Lerp(k.fb, Color.white, .3f) : k.fb);
            }
        }
    }

    /// Himmel der Sternenkarte: Staub, Ringe und Verbindungen. Geplante Wege glühen.
    public class Sternlinien : VisualElement
    {
        public Held held; public System.Func<Stern, Vector2> ort; public readonly System.Collections.Generic.HashSet<int> weg = new(); public float ring = 300; public Sternlinien() { pickingMode = PickingMode.Ignore; AddToClassList("voll"); generateVisualContent += Male; }
        void Male(MeshGenerationContext c)
        {
            if (held == null || contentRect.width < 10) return; var p = c.painter2D; p.lineCap = LineCap.Round; var d = Daten.I.sterne; var m = contentRect.center; float R = contentRect.width / 2;
            for (float q = ring; q < R; q += ring) { p.strokeColor = new Color(.62f, .68f, .82f, .09f); p.lineWidth = 1.5f; p.BeginPath(); p.Arc(m, q, 0, 360); p.Stroke(); }
            uint z = 7; float N() { z = z * 1664525 + 1013904223; return (z >> 8) / 16777216f; } for (int i = 0; i < 420; i++) { var o = new Vector2(N(), N()) * contentRect.width; float g = 1 + N() * N() * 3.4f; Zier.Raute(p, o, g * .7f, g, new Color(.72f + N() * .28f, .82f, 1, .10f + N() * .30f)); }
            foreach (var s in d) foreach (int n in s.nachbarn)
            {
                if (n < s.id && System.Array.IndexOf(d[n].nachbarn, s.id) >= 0) continue; bool a = held.sterne.Contains(s.id), b = held.sterne.Contains(n), w = (weg.Contains(s.id) || a) && (weg.Contains(n) || b) && !(a && b); var von = ort(s); var nach = ort(d[n]);
                if (w) { Zier.Linie(p, von, nach, 13, new Color(.45f, .85f, 1, .16f)); Zier.Linie(p, von, nach, 4.5f, new Color(.62f, .92f, 1, .95f)); } else if (a && b) { Zier.Linie(p, von, nach, 12, new Color(1, .80f, .42f, .16f)); Zier.Linie(p, von, nach, 4.5f, new Color(1, .86f, .54f, .98f)); } else Zier.Linie(p, von, nach, a || b ? 2.6f : 2, a || b ? new Color(.82f, .74f, .54f, .62f) : new Color(.50f, .55f, .70f, .36f));
            }
        }
    }
}
