using System.Collections.Generic;
using UnityEngine;

namespace Nachtjahre
{
    /// Weitere Körper der Zauber: Schmiede, Glut, Schiff und Grund. Werkzeug und Gerät in echter Größe, ein Meter ist ein Meter. Wo nichts anderes steht: z ist oben, -y ist vorn.
    public partial class Koerper
    {
        /// Diese Formen nehmen eine eigene matte Farbe an, wenn deren Deckung knapp unter eins liegt (siehe Matte).
        static bool Faerbbar(string form) => form == "polster" || Glatt(form) || form is "klotz" or "pfahl" or "torfluegel" or "basalt" or "fels0" or "fels1" or "fels2" or "hammer" or "fass" or "geselltopf" or "huegel" or "trommel";
        /// Glatter Stoff ohne Maserung: Eisen, Leinwand, Fell
        static bool Glatt(string form) => form is "segel" or "segelschlaff" or "segelzeug" or "schlaffzeug" or "trommelfell" or "tau" or "taustueck" or "amboss" or "kessel" or "glied" or "reif" or "torband" or "kelle" or "nagel" or "haken" or "lanze" or "kettenglied" or "winde" or "schlegel";
        public static Color Matte(float r, float g, float b) => new(r, g, b, .99f);
        static readonly Color Eisen = new(.26f, .27f, .30f), Seil = new(.50f, .40f, .27f);
        static Color? Mehrton(string form) => form switch
        {
            "amboss" or "torband" or "nagel" or "haken" => Eisen, "hammer" => new Color(.34f, .33f, .34f), "kelle" or "glied" or "reif" or "kettenglied" => new Color(.33f, .31f, .30f), "kessel" => new Color(.38f, .27f, .20f), "klotz" or "fass" or "mast" => new Color(.40f, .28f, .19f), "torfluegel" => new Color(.36f, .25f, .17f), "ofen" => new Color(.42f, .31f, .26f), "winde" => new Color(.34f, .27f, .22f),
            "lanze" => new Color(.40f, .38f, .38f), "basalt" or "fels0" or "fels1" or "fels2" => new Color(.40f, .37f, .34f), "geselltopf" or "stange" => new Color(.34f, .34f, .36f), "gesellkupfer" or "gelenk" or "fuss" => new Color(.56f, .27f, .12f), "segel" or "segelschlaff" => new Color(.72f, .66f, .54f), "tau" or "taustueck" or "segelzeug" or "schlaffzeug" => Seil, "insel" => new Color(.40f, .41f, .36f), "trommel" => new Color(.45f, .24f, .15f), "trommelfell" => new Color(.78f, .68f, .52f), "schlegel" => new Color(.55f, .42f, .28f), "pfahl" => new Color(.44f, .33f, .23f), "huegel" => new Color(.33f, .32f, .25f), _ => null
        };
        static Mesh Mehr(string form)
        {
            switch (form)
            {
                case "amboss": return Amboss(); case "torfluegel": return Torfluegel(false); case "torband": return Torfluegel(true); case "hammer": return Hammer(); case "ofen": return Ofen(); case "punze": return Punze(); case "glied": return Glied(); case "nagel": return Nagel();
                case "klotz": return Rund((0, 0), (.27f, 0), (.30f, .03f), (.27f, .16f), (.27f, .36f), (.25f, .38f), (0, .38f)); case "kelle": return Kelle();
                case "kessel": return Rund((0, -.34f), (.16f, -.33f), (.30f, -.22f), (.37f, -.04f), (.36f, .12f), (.28f, .25f), (.25f, .29f), (.30f, .31f), (.30f, .345f), (.22f, .37f), (.10f, .42f), (.035f, .43f), (.05f, .47f), (.03f, .50f), (0, .50f));
                case "reif": return Netzwerk((v, d) => Rohr(v, d, 8, true, Kreislinie(20, .30f, 0), _ => .022f));
                case "schwinge": return Schwinge(); case "drachenkopf": return Drachenkopf(); case "drachenschatten": return Drachenschatten(); case "schuppe": return Schuppe(); case "winde": return Winde();
                case "basalt": case "fels0": return Felsen(11); case "fels1": return Felsen(28); case "fels2": return Felsen(47); case "geselltopf": return Geselltopf(); case "gesellkupfer": return Gesellkupfer(); case "stange": return Stange(); case "gelenk": return Rund((0, -1), (.38f, -.92f), (.71f, -.71f), (.92f, -.38f), (1.04f, -.10f), (1.04f, .10f), (.92f, .38f), (.71f, .71f), (.38f, .92f), (0, 1)); case "auge": return Rund((0, -1), (.38f, -.92f), (.71f, -.71f), (.92f, -.38f), (1, 0), (.92f, .38f), (.71f, .71f), (.38f, .92f), (0, 1)); case "gesellglut": return Rund((.31f, .195f), (.318f, .21f), (.31f, .235f)); case "fuss": return Fuss(); case "glut": return Fels(5, .5f, .5f, 14); case "glutbett": return Glutbett();
                case "rinne0": return Bahn(0, false); case "rinne1": return Bahn(1, false); case "rinne2": return Bahn(2, false); case "ader0": return Bahn(3, true); case "ader1": return Bahn(4, true);
                case "lanze": return Rund((0, -1.35f), (.018f, -1.34f), (.026f, -1.2f), (.027f, .55f), (.042f, .60f), (.042f, .66f), (.030f, .70f), (.062f, .88f), (.050f, 1.08f), (0, 1.42f));
                case "kettenglied": return Netzwerk((v, d) => { var l = new Vector3[16]; for (int i = 0; i < 16; i++) { float a = i * .3927f; l[i] = new Vector3(Mathf.Cos(a) * .15f, 0, Mathf.Sin(a) * .15f + Mathf.Sign(Mathf.Sin(a)) * .10f); } Rohr(v, d, 8, true, l, _ => .045f); });
                case "segel": return Segel(false); case "segelschlaff": return Segel(true); case "segelzeug": return Segelzeug(false); case "schlaffzeug": return Segelzeug(true); case "tau": return Tau(); case "taustueck": return Netzwerk((v, d) => { for (int k = 0; k < 3; k++) { var l = new Vector3[17]; for (int i = 0; i < 17; i++) { float a = i * .75f + k * 2.0944f; l[i] = new Vector3(Mathf.Cos(a) * .020f, Mathf.Sin(a) * .020f, i / 16f - .5f); } Rohr(v, d, 5, false, l, _ => .022f); } });
                case "mast": return Rund((0, 0), (.055f, 0), (.050f, .5f), (.036f, 1), (0, 1.01f)); case "fass": return Fass(); case "haken": return Haken(); case "woge": return Woge(); case "insel": return Drehe(11, .20f, (0, -.12f), (1.02f, -.10f), (.96f, .06f), (.70f, .14f), (.52f, .30f), (.30f, .38f), (.20f, .56f), (0, .62f));
                case "trommel": return Rund((0, -.26f), (.25f, -.26f), (.27f, -.22f), (.21f, 0), (.29f, .20f), (.31f, .22f), (.31f, .26f), (0, .26f)); case "trommelfell": return Netzwerk((v, d) => { var m = Rund((.30f, .20f), (.325f, .20f), (.325f, .275f), (.29f, .285f), (0, .287f)); v.AddRange(m.vertices); d.AddRange(m.triangles); for (int i = 0; i < 12; i++) { float a = i * .5236f, b = a + .2618f; Leiste(v, d, new Vector3(Mathf.Cos(a) * .315f, Mathf.Sin(a) * .315f, .21f), new Vector3(Mathf.Cos(b) * .27f, Mathf.Sin(b) * .27f, -.22f), .008f); Leiste(v, d, new Vector3(Mathf.Cos(b) * .27f, Mathf.Sin(b) * .27f, -.22f), new Vector3(Mathf.Cos(b + .2618f) * .315f, Mathf.Sin(b + .2618f) * .315f, .21f), .008f); } });
                case "schlegel": return Rund((0, -.36f), (.016f, -.35f), (.013f, .18f), (.03f, .20f), (.062f, .26f), (.062f, .32f), (.03f, .38f), (0, .39f)); case "pfahl": return Pfahl(); case "huegel": return Huegel(); case "spalt": return Spalt();
            }
            return null;
        }

        // ------------------------------------------------------------ Bausteine
        delegate float Dicke(float t); static Mesh Netzwerk(System.Action<List<Vector3>, List<int>> bau) { var v = new List<Vector3>(); var d = new List<int>(); bau(v, d); return Fertig(v, d); }
        static Vector3[] Kreislinie(int n, float r, float z) { var l = new Vector3[n]; for (int i = 0; i < n; i++) { float a = i * 6.2832f / n; l[i] = new Vector3(Mathf.Cos(a) * r, Mathf.Sin(a) * r, z); } return l; }
        /// Rundes Rohr entlang einer Linie, glatt schattiert. zu: Anfang und Ende treffen sich.
        static void Rohr(List<Vector3> v, List<int> d, int n, bool zu, Vector3[] l, Dicke dick)
        {
            int a = v.Count, m = l.Length; Vector3 seit = Vector3.zero; for (int i = 0; i < m; i++)
            {
                var r = zu ? l[(i + 1) % m] - l[(i + m - 1) % m] : l[Mathf.Min(m - 1, i + 1)] - l[Mathf.Max(0, i - 1)]; r = r.normalized; if (i == 0) seit = Vector3.Cross(r, Mathf.Abs(r.x) < .8f ? Vector3.right : Vector3.up).normalized; else seit = (seit - r * Vector3.Dot(seit, r)).normalized; var hoch = Vector3.Cross(r, seit); float q = dick(i / (float)(zu ? m : m - 1)); for (int k = 0; k < n; k++) { float w = k * 6.2832f / n; v.Add(l[i] + (seit * Mathf.Cos(w) + hoch * Mathf.Sin(w)) * q); }
            }
            for (int i = 0; i < (zu ? m : m - 1); i++) for (int k = 0; k < n; k++) { int p = a + i * n + k, q = a + i * n + (k + 1) % n, s = a + (i + 1) % m * n + k, t = a + (i + 1) % m * n + (k + 1) % n; d.Add(p); d.Add(q); d.Add(t); d.Add(p); d.Add(t); d.Add(s); }
            if (zu) return; foreach (int e in new[] { 0, m - 1 }) for (int k = 0; k < n; k++) { var p = v[a + e * n + k]; var q = v[a + e * n + (k + 1) % n]; if (e == 0) Dreieck(v, d, l[0], q, p); else Dreieck(v, d, l[m - 1], p, q); }
        }
        static void Rohr(List<Vector3> v, List<int> d, int n, Vector3 a, Vector3 b, float ra, float rb) => Rohr(v, d, n, false, new[] { a, b }, t => Mathf.Lerp(ra, rb, t));
        /// Körper aus Achtecken übereinander: Mitte, halbe Breite, halbe Tiefe, Kante gebrochen
        static void Stufen(List<Vector3> v, List<int> d, params (float z, float x, float y, float mx)[] s)
        {
            Vector3 O(int i, int k) { k &= 7; var q = s[i]; float f = .22f * Mathf.Min(q.x, q.y), x = q.x, y = q.y; var (a, b) = k switch { 0 => (x, -y + f), 1 => (x, y - f), 2 => (x - f, y), 3 => (-x + f, y), 4 => (-x, y - f), 5 => (-x, -y + f), 6 => (-x + f, -y), _ => (x - f, -y) }; return new Vector3(q.mx + a, b, q.z); }
            for (int i = 0; i < s.Length - 1; i++) for (int k = 0; k < 8; k++) { Dreieck(v, d, O(i, k), O(i, k + 1), O(i + 1, k + 1)); Dreieck(v, d, O(i, k), O(i + 1, k + 1), O(i + 1, k)); }
            for (int k = 1; k < 7; k++) { Dreieck(v, d, O(0, 0), O(0, k + 1), O(0, k)); Dreieck(v, d, O(s.Length - 1, 0), O(s.Length - 1, k), O(s.Length - 1, k + 1)); }
        }

        // ------------------------------------------------------------ Schmiede
        /// Amboss ohne Klotz: Fuß, Hals, Bahn, Horn nach +x
        static Mesh Amboss() => Netzwerk((v, d) =>
        {
            Stufen(v, d, (0, .27f, .16f, 0), (.06f, .27f, .16f, 0), (.11f, .17f, .11f, 0), (.20f, .12f, .085f, 0), (.27f, .16f, .10f, 0), (.31f, .30f, .125f, -.04f), (.45f, .30f, .125f, -.04f), (.465f, .285f, .11f, -.04f)); foreach (float s in new[] { -1f, 1f }) Kasten(v, d, s * .19f, 0, .03f, .05f, .19f, .03f);
            Rohr(v, d, 14, false, new[] { new Vector3(.22f, 0, .365f), new Vector3(.34f, 0, .372f), new Vector3(.46f, 0, .390f), new Vector3(.57f, 0, .415f), new Vector3(.64f, 0, .432f) }, t => Mathf.Lerp(.088f, .012f, t * t * .55f + t * .45f)); Kasten(v, d, -.27f, .04f, .468f, .018f, .018f, .004f);
        });
        static Mesh Hammer() => Netzwerk((v, d) => { Rohr(v, d, 10, false, new[] { new Vector3(0, 0, -.62f), new Vector3(0, 0, -.55f), new Vector3(0, 0, -.1f), new Vector3(0, 0, .46f) }, t => t < .1f ? .032f : t < .5f ? .026f : .021f); Rohr(v, d, 8, false, new[] { new Vector3(0, -.26f, .36f), new Vector3(0, -.23f, .36f), new Vector3(0, -.10f, .36f), new Vector3(0, -.05f, .36f), new Vector3(0, .05f, .36f), new Vector3(0, .10f, .36f), new Vector3(0, .24f, .36f) }, t => t < .08f ? .095f : t < .4f ? .115f : t < .75f ? .085f : t < .9f ? .10f : .035f); });
        /// Flügel eines Tors: ein Meter breit und hoch, oben im Bogen. eisen: nur die Bänder, Nägel und der Riegel
        static Mesh Torfluegel(bool eisen) => Netzwerk((v, d) =>
        {
            float H(float x) => .86f + .14f * Mathf.Cos(x * 2.6f); if (!eisen) { for (int i = 0; i < 6; i++) { float x = (i - 2.5f) * .158f, h = H(x) * .5f; Kasten(v, d, x, 0, h, .076f, .034f + .005f * (i % 2), h); } Kasten(v, d, -.49f, .01f, .46f, .035f, .05f, .46f); Kasten(v, d, .49f, .01f, .46f, .035f, .05f, .46f); Kasten(v, d, new Vector3(0, .055f, .46f), new Vector3(.44f, 0, .30f), new Vector3(0, .02f, 0), new Vector3(-.028f, 0, .042f)); return; }
            foreach (float z in new[] { .20f, .70f }) { foreach (float s in new[] { -1f, 1f }) Kasten(v, d, 0, s * .046f, z, .50f, .008f, .042f); for (int i = 0; i < 6; i++) foreach (float s in new[] { -1f, 1f }) Kasten(v, d, new Vector3((i - 2.5f) * .158f, s * .058f, z), new Vector3(.016f, 0, .016f), new Vector3(0, .010f, 0), new Vector3(-.016f, 0, .016f)); }
            Kasten(v, d, 0, -.085f, .46f, .56f, .030f, .050f); foreach (float s in new[] { -1f, 1f }) Kasten(v, d, s * .30f, -.075f, .46f, .030f, .050f, .075f);
        });
        static Mesh Kelle() => Netzwerk((v, d) => { var m = Rund((0, -.13f), (.09f, -.12f), (.155f, -.05f), (.175f, .03f), (.150f, .03f), (.13f, -.04f), (0, -.09f)); v.AddRange(m.vertices); d.AddRange(m.triangles); Rohr(v, d, 8, false, new[] { new Vector3(0, .16f, .02f), new Vector3(0, .24f, .06f), new Vector3(0, .55f, .14f), new Vector3(0, .95f, .22f) }, _ => .018f); Rohr(v, d, 8, new Vector3(0, .95f, .22f), new Vector3(0, 1.08f, .25f), .026f, .024f); });
        static Mesh Nagel() => Netzwerk((v, d) => { Stufen(v, d, (-.42f, .004f, .004f, 0), (-.20f, .022f, .022f, 0), (.34f, .030f, .030f, 0)); Stufen(v, d, (.34f, .055f, .055f, 0), (.365f, .075f, .070f, 0), (.40f, .040f, .040f, 0)); });
        /// Torangel als Knochen: ein Gelenk oben am Ursprung, das Band hängt nach -z, ein Meter lang
        static Mesh Glied() => Netzwerk((v, d) => { Rohr(v, d, 10, new Vector3(-.13f, 0, 0), new Vector3(.13f, 0, 0), .085f, .085f); Stufen(v, d, (-.98f, .055f, .040f, 0), (-.90f, .085f, .050f, 0), (-.52f, .060f, .040f, 0), (-.10f, .095f, .050f, 0), (-.02f, .080f, .050f, 0)); foreach (float z in new[] { -.22f, -.5f, -.78f }) Rohr(v, d, 6, new Vector3(0, -.065f, z), new Vector3(0, .065f, z), .024f, .024f); });
        static Mesh Ofen() => Netzwerk((v, d) =>
        {
            var m = Drehe(9, .06f, (0, 0), (.62f, 0), (.60f, .30f), (.50f, .36f), (.54f, .70f), (.44f, .76f), (.40f, 1.12f), (.30f, 1.18f), (.27f, 1.55f), (.33f, 1.60f), (.31f, 1.70f), (.20f, 1.70f), (.18f, 1.45f), (0, 1.45f)); v.AddRange(m.vertices); d.AddRange(m.triangles); foreach (float s in new[] { -1f, 1f }) Kasten(v, d, s * .27f, -.58f, .20f, .07f, .16f, .20f); Kasten(v, d, 0, -.58f, .45f, .36f, .17f, .06f); Kasten(v, d, 0, -.80f, .035f, .20f, .22f, .035f);
        });
        /// Eingeschlagenes Zeichen: ein Ring, darin Hammer und Winkel. Liegt flach, y ist oben.
        static Mesh Punze() => Netzwerk((v, d) =>
        {
            for (int k = 0; k < 28; k++) { float a = k * .2244f, b = a + .2244f; Vector3 P(float w, float r, float y) => new(Mathf.Cos(w) * r, y, Mathf.Sin(w) * r); foreach (var (r1, r2) in new[] { (.88f, 1f), (.74f, .78f) }) { Beide(v, d, P(a, r1, .03f), P(b, r1, .03f), P(b, r2, .03f)); Beide(v, d, P(a, r1, .03f), P(b, r2, .03f), P(a, r2, .03f)); } if (k % 4 == 0) Kasten(v, d, P(a, .83f, .02f), P(a, .05f, 0), new Vector3(0, .015f, 0), P(a + 1.5708f, .022f, 0)); }
            Kasten(v, d, 0, .02f, -.10f, .045f, .018f, .42f); Kasten(v, d, 0, .02f, .34f, .30f, .018f, .10f); foreach (float s in new[] { -1f, 1f }) Kasten(v, d, new Vector3(s * .25f, .02f, -.30f), new Vector3(s * .22f, 0, .16f), new Vector3(0, .016f, 0), new Vector3(-.022f, 0, s * .03f));
        });

        // ------------------------------------------------------------ Glut und Schuppen
        static readonly Vector3[] finger = { new(.52f, .10f, .34f), new(1.62f, .02f, .10f), new(1.50f, -.02f, -.52f), new(1.12f, -.04f, -.86f), new(.58f, -.05f, -.98f), new(.06f, -.04f, -.80f) };
        /// Rechte Schwinge, Gelenk im Ursprung: ein Arm, vier Finger, dazwischen Haut mit ausgefranstem Saum. x nach außen, z vorn, y oben. uv.y: 0 am Saum, 1 innen.
        static Mesh Schwinge()
        {
            var v = new List<Vector3>(); var d = new List<int>(); var uv = new List<Vector2>(); var hand = finger[0]; const int n = 7; for (int f = 1; f < finger.Length - 1; f++)
            {
                int a = v.Count; for (int i = 0; i <= n; i++) for (int k = 0; k <= n; k++) { float t = i / (float)n, q = k / (float)n, bucht = 4 * q * (1 - q); var fuss = f < 4 ? hand : Vector3.Lerp(hand, Vector3.zero, q); var rand = Vector3.Lerp(finger[f], finger[f + 1], q); rand = Vector3.Lerp(rand, fuss, bucht * .22f); var p = Vector3.Lerp(fuss, rand, t); p.y -= bucht * .10f * Mathf.Sin(t * Mathf.PI); v.Add(p); uv.Add(new Vector2(f + q, 1 - t)); }
                for (int i = 0; i < n; i++) for (int k = 0; k < n; k++) { int o = a + i * (n + 1) + k; foreach (var x in new[] { o, o + n + 1, o + n + 2, o, o + n + 2, o + 1 }) d.Add(x); }
            }
            void Knochen(Vector3 a, Vector3 b, float ra, float rb) { int o = v.Count; var m = (a + b) * .5f + Vector3.up * .04f; Rohr(v, d, 6, false, new[] { a, m, b }, t => Mathf.Lerp(ra, rb, t)); for (int i = o; i < v.Count; i++) uv.Add(new Vector2(9 + i * .01f, 1)); }
            Knochen(Vector3.zero, hand, .060f, .045f); for (int f = 1; f < 5; f++) Knochen(hand, finger[f], .038f, .008f); var e = new Mesh(); e.SetVertices(v); e.SetUVs(0, uv); e.SetTriangles(d, 0); e.RecalculateNormals(); e.RecalculateBounds(); return e;
        }
        /// Langer flacher Schädel, eher Reiher als Echse. z ist vorn, y oben, Nacken im Ursprung.
        static Mesh Drachenkopf()
        {
            var v = new List<Vector3>(); var d = new List<int>(); (float z, float x, float y, float h)[] s = { (-.05f, .10f, .10f, 0), (.06f, .135f, .125f, .02f), (.17f, .13f, .115f, .02f), (.27f, .09f, .075f, -.005f), (.42f, .060f, .050f, -.03f), (.56f, .038f, .034f, -.05f), (.62f, .012f, .014f, -.055f) }; const int n = 10; for (int i = 0; i < s.Length; i++) for (int k = 0; k < n; k++) { float w = k * 6.2832f / n; v.Add(new Vector3(Mathf.Cos(w) * s[i].x, s[i].h + Mathf.Sin(w) * s[i].y, s[i].z)); }
            for (int i = 0; i < s.Length - 1; i++) for (int k = 0; k < n; k++) { int p = i * n + k, q = i * n + (k + 1) % n; d.AddRange(new[] { p, q, q + n, p, q + n, p + n }); } foreach (float e in new[] { -1f, 1f }) for (int i = 0; i < 3; i++) Rohr(v, d, 5, false, new[] { new Vector3(e * (.10f - .02f * i), .08f + .03f * i, .04f - .05f * i), new Vector3(e * (.18f - .03f * i), .15f + .06f * i, -.14f - .05f * i), new Vector3(e * (.20f - .05f * i), .16f + .10f * i, -.32f - .06f * i) }, t => .026f * (1 - t) + .004f);
            return Fertig(v, d);
        }
        /// Viereck für den Schatten; die Form rechnet der Shader, weich nach allen Seiten. z ist vorn, Spannweite zwei Meter.
        static Mesh Drachenschatten() { var m = new Mesh(); m.SetVertices(new List<Vector3> { new(-1, 0, -1), new(1, 0, -1), new(1, 0, 1), new(-1, 0, 1) }); m.SetUVs(0, new List<Vector2> { new(-1, -1), new(1, -1), new(1, 1), new(-1, 1) }); m.SetTriangles(new List<int> { 0, 2, 1, 0, 3, 2 }, 0); m.RecalculateNormals(); m.RecalculateBounds(); return m; }
        /// Eine Schuppe wie ein kleiner Schild, gewölbt, mit Grat. z ist oben, -y außen.
        /// uv.y: 0 am Rand, 1 in der Mitte; dort glimmt sie nicht.
        static Mesh Schuppe()
        {
            const int n = 12, m = 8; var v = new List<Vector3>(); var uv = new List<Vector2>(); var d = new List<int>(); for (int i = 0; i <= n; i++) for (int k = 0; k <= m; k++) { float t = i / (float)n, s = k / (float)m * 2 - 1, b = .30f * Mathf.Pow(Mathf.Max(0, Mathf.Sin(Mathf.Clamp01(t * .92f + .06f) * Mathf.PI)), .60f); v.Add(new Vector3(s * b, (-.13f * (1 - s * s) - .03f * Mathf.Exp(-s * s * 60)) * Mathf.Sqrt(Mathf.Max(0, Mathf.Sin(t * Mathf.PI))), t * .95f - .47f)); uv.Add(new Vector2(s, Mathf.Clamp01(Mathf.Min(1 - Mathf.Abs(s), Mathf.Min(t, 1 - t) * 2.2f) * 1.6f))); }
            for (int i = 0; i < n; i++) for (int k = 0; k < m; k++) { int a = i * (m + 1) + k; d.AddRange(new[] { a, a + 1, a + m + 2, a, a + m + 2, a + m + 1 }); } var e = new Mesh(); e.SetVertices(v); e.SetUVs(0, uv); e.SetTriangles(d, 0); e.RecalculateNormals(); e.RecalculateBounds(); return e;
        }
        /// Seilwinde: Trommel zwischen zwei Böcken, vier Speichen an jedem Ende
        static Mesh Winde() => Netzwerk((v, d) => { Rohr(v, d, 14, false, new[] { new Vector3(-.46f, 0, .62f), new Vector3(-.44f, 0, .62f), new Vector3(-.40f, 0, .62f), new Vector3(.40f, 0, .62f), new Vector3(.44f, 0, .62f), new Vector3(.46f, 0, .62f) }, t => t is > .25f and < .75f ? .15f : .22f); foreach (float s in new[] { -1f, 1f }) { Rohr(v, d, 8, new Vector3(s * .44f, 0, .62f), new Vector3(s * .78f, 0, .62f), .05f, .05f); foreach (float y in new[] { -1f, 1f }) Leiste(v, d, new Vector3(s * .58f, y * .34f, 0), new Vector3(s * .58f, -y * .05f, .76f), .040f); Kasten(v, d, s * .58f, 0, .04f, .05f, .44f, .04f); for (int i = 0; i < 4; i++) { float a = i * 1.5708f + .4f; Rohr(v, d, 6, new Vector3(s * .74f, 0, .62f), new Vector3(s * .74f, Mathf.Cos(a) * .42f, .62f + Mathf.Sin(a) * .42f), .024f, .020f); } } for (int i = 0; i < 9; i++) Rohr(v, d, 6, true, Umlauf(-.32f + i * .08f, .62f, .185f), _ => .038f); });
        static Vector3[] Umlauf(float x, float z, float r) { var l = new Vector3[14]; for (int i = 0; i < 14; i++) { float a = i * .4488f; l[i] = new Vector3(x, Mathf.Cos(a) * r, z + Mathf.Sin(a) * r); } return l; }

        // ------------------------------------------------------------ Schiff und See
        /// Ein Punkt im Rahsegel. x von -1 bis 1, z von 0 bis 1. Gebläht steht der Bauch nach -y; schlaff hängt das Tuch in Falten von der Spiere und ist unten schmaler.
        static Vector3 Tuch(float x, float z, bool schlaff)
        {
            float o = 1 - z; if (schlaff) { float tief = .30f + .70f * Mathf.Sqrt(o), welle = Mathf.Sin(x * 10.5f + .8f * Mathf.Sin(z * 4)) * .080f + Mathf.Sin(x * 23 + 2 + z * 2) * .022f; return new Vector3(x * (.50f - .13f * o + .02f * Mathf.Sin(z * 9)) + .03f * o, welle * tief - .05f * Mathf.Sin(z * Mathf.PI), z - .055f * Mathf.Abs(Mathf.Sin(x * 6.2832f)) * Mathf.Clamp01(z * 4 - 3) + o * o * (.10f + .07f * Mathf.Sin(x * 5 + 1) + .05f * x)); }
            float bauch = Mathf.Pow(Mathf.Max(0, 1 - x * x), .75f) * Mathf.Sin(Mathf.Clamp01(z * .80f + .15f) * Mathf.PI), falte = .016f * Mathf.Sin(x * 13 + z * 2) * (.35f + o) + .014f * Mathf.Sin((x * 5 + z * 9) * 1.4f) * Mathf.Abs(x); return new Vector3(x * (.50f + .07f * o), -.44f * bauch + falte, z + (z < .35f ? .16f * (1 - x * x) * (1 - z / .35f) : 0) - .025f * Mathf.Abs(Mathf.Sin(x * 6.2832f)) * Mathf.Clamp01(z * 4 - 3));
        }
        /// Nur das Tuch, beide Seiten: Oberkante bei z=1, ein Meter breit
        static Mesh Segel(bool schlaff)
        {
            var v = new List<Vector3>(); var d = new List<int>(); const int n = 32, m = 14; foreach (int seite in new[] { 1, -1 }) { int a = v.Count; for (int i = 0; i <= m; i++) for (int k = 0; k <= n; k++) { var p = Tuch(k / (float)n * 2 - 1, i / (float)m, schlaff); p.y -= seite * .003f; v.Add(p); } for (int i = 0; i < m; i++) for (int k = 0; k < n; k++) { int o = a + i * (n + 1) + k; d.AddRange(seite > 0 ? new[] { o, o + n + 2, o + 1, o, o + n + 1, o + n + 2 } : new[] { o, o + 1, o + n + 2, o, o + n + 2, o + n + 1 }); } } return Fertig(v, d);
        }
        /// Was das Tuch hält: Spiere mit verjüngten Enden, Liektau rundherum, Nähte zwischen den Bahnen, Schlaufen um die Spiere
        static Mesh Segelzeug(bool schlaff) => Netzwerk((v, d) =>
        {
            var sp = new Vector3[7]; for (int i = 0; i < 7; i++) sp[i] = new Vector3((i - 3) * .20f, .035f, 1.035f); Rohr(v, d, 9, false, sp, t => .034f - .040f * Mathf.Abs(t - .5f)); var l = new Vector3[72]; for (int i = 0; i < 72; i++) { float t = i % 18 / 18f; l[i] = (i / 18) switch { 0 => Tuch(t * 2 - 1, 0, schlaff), 1 => Tuch(1, t, schlaff), 2 => Tuch(1 - t * 2, 1, schlaff), _ => Tuch(-1, 1 - t, schlaff) }; } Rohr(v, d, 6, true, l, _ => .013f);
            for (int k = 1; k < 5; k++) { float x = -1 + k * .4f; foreach (float s in new[] { -1f, 1f }) { var q = new Vector3[13]; for (int i = 0; i < 13; i++) q[i] = Tuch(x, i / 12f, schlaff) + Vector3.up * (s * .005f); Rohr(v, d, 4, false, q, _ => .0055f); } } for (int k = 0; k < 5; k++) { var q = new Vector3[9]; float x = (k - 2) * .245f; for (int i = 0; i < 9; i++) { float a = i * .6981f; q[i] = new Vector3(x, .025f + Mathf.Cos(a) * .046f, 1.02f + Mathf.Sin(a) * .050f); } Rohr(v, d, 5, true, q, _ => .009f); } foreach (float s in new[] { -1f, 1f }) { var e = Tuch(s, 0, schlaff); Rohr(v, d, 5, false, new[] { e, e + new Vector3(s * .02f, .05f, -.10f), e + new Vector3(s * .01f, .10f, -.24f) }, _ => .010f); }
        });
        /// Aufgeschossenes Tau: vier Buchten übereinander, ein loses Ende. Liegt, z ist oben.
        static Mesh Tau() => Netzwerk((v, d) => { for (int k = 0; k < 2; k++) { const int n = 84; var l = new Vector3[n]; for (int i = 0; i < n; i++) { float a = i * .3f, r = .34f + .05f * Mathf.Sin(a * .26f + k) + (i > n - 9 ? (i - n + 9) * .05f : 0), z = Mathf.Max(.04f, .04f + i * .0036f - (i > n - 9 ? (i - n + 9) * .045f : 0)), w = i * .9f + k * 3.1416f; l[i] = new Vector3(Mathf.Cos(a) * (r + Mathf.Cos(w) * .018f), Mathf.Sin(a) * (r + Mathf.Cos(w) * .018f), z + Mathf.Sin(w) * .018f); } Rohr(v, d, 5, false, l, _ => .028f); } });
        static Mesh Fass() => Netzwerk((v, d) =>
        {
            const int n = 14; Vector3 P(int k, float s, float t) { float a = (k + s) * 6.2832f / n, r = Mathf.Lerp(.29f, .37f, Mathf.Sin(t * Mathf.PI)) * (Mathf.Abs(s) > .4f ? .985f : 1); return new Vector3(Mathf.Cos(a) * r, Mathf.Sin(a) * r, t); } for (int k = 0; k < n; k++) for (int i = 0; i < 6; i++) { float a = i / 6f, b = (i + 1) / 6f; Dreieck(v, d, P(k, -.47f, a), P(k, .47f, a), P(k, .47f, b)); Dreieck(v, d, P(k, -.47f, a), P(k, .47f, b), P(k, -.47f, b)); }
            for (int k = 0; k < n; k++) { Vector3 I(int q, float z, float r) { float a = q * 6.2832f / n; return new Vector3(Mathf.Cos(a) * r, Mathf.Sin(a) * r, z); } Beide(v, d, I(k, 1, .295f), I(k + 1, 1, .295f), I(k + 1, 1, .26f)); Beide(v, d, I(k, 1, .295f), I(k + 1, 1, .26f), I(k, 1, .26f)); Beide(v, d, I(k, 1, .26f), I(k + 1, 1, .26f), I(k + 1, .90f, .26f)); Beide(v, d, I(k, 1, .26f), I(k + 1, .90f, .26f), I(k, .90f, .26f)); Dreieck(v, d, new Vector3(0, 0, .88f), I(k, .90f, .26f), I(k + 1, .90f, .26f)); Dreieck(v, d, Vector3.zero, I(k + 1, 0, .29f), I(k, 0, .29f)); }
        });
        /// Enterhaken: Schaft mit Ring, drei gebogene Arme. z ist vorn.
        static Mesh Haken() => Netzwerk((v, d) => { Rohr(v, d, 8, new Vector3(0, 0, -.30f), new Vector3(0, 0, .26f), .026f, .034f); var o = new Vector3[10]; for (int i = 0; i < 10; i++) { float a = i * .6283f; o[i] = new Vector3(Mathf.Cos(a) * .055f, 0, -.35f + Mathf.Sin(a) * .055f); } Rohr(v, d, 6, true, o, _ => .014f); for (int k = 0; k < 3; k++) { var r = Quaternion.Euler(0, 0, k * 120) * Vector3.right; Rohr(v, d, 7, false, new[] { new Vector3(0, 0, .24f), r * .08f + Vector3.forward * .31f, r * .18f + Vector3.forward * .29f, r * .25f + Vector3.forward * .20f, r * .275f + Vector3.forward * .08f, r * .265f - Vector3.forward * .02f }, t => Mathf.Lerp(.030f, .006f, t * t)); } });
        /// Brechende Woge, ein Meter hoch, zwei breit, Kamm nach vorn übergeschlagen. z ist vorn, y oben.
        static Mesh Woge()
        {
            Vector2[] q = { new(-1.10f, 0), new(-.72f, .10f), new(-.40f, .34f), new(-.16f, .66f), new(.06f, .90f), new(.30f, 1), new(.50f, .92f), new(.58f, .76f), new(.50f, .68f), new(.36f, .74f), new(.20f, .66f), new(.10f, .44f), new(.16f, .20f), new(.36f, 0) }; var v = new List<Vector3>(); var d = new List<int>(); const int n = 14; for (int k = 0; k <= n; k++) { float x = k / (float)n * 2 - 1, h = Mathf.Pow(Mathf.Max(0, 1 - x * x), .55f), zurueck = -.45f * x * x; foreach (var p in q) v.Add(new Vector3(x, p.y * h * (1 + .06f * Mathf.Sin(x * 9)), p.x * (.45f + .55f * h) + zurueck)); }
            for (int k = 0; k < n; k++) for (int i = 0; i < q.Length - 1; i++) { int a = k * q.Length + i, b = a + q.Length; d.AddRange(new[] { a, a + 1, b + 1, a, b + 1, b }); } return Fertig(v, d);
        }

        // ------------------------------------------------------------ Grund
        /// Geschnitzter Pfahl: drei Köpfe übereinander, jeder schaut woandershin. z ist oben, zwei Meter hoch.
        static Mesh Pfahl() => Netzwerk((v, d) =>
        {
            Stufen(v, d, (-.1f, .19f, .19f, 0), (.16f, .18f, .18f, 0), (.20f, .14f, .14f, 0)); for (int k = 0; k < 3; k++)
            {
                float z = .20f + k * .56f, g = 1 - k * .10f; var r = Quaternion.Euler(0, 0, k * 118 - 118); Vector3 L(float x, float y, float h) => r * new Vector3(x * g, y * g, 0) + new Vector3(0, 0, z + h); void Klotz(float x, float y, float h, float a, float b, float c, float schraeg = 0) => Kasten(v, d, L(x, y, h), r * new Vector3(a * g, 0, schraeg), r * new Vector3(0, b * g, 0), new Vector3(0, 0, c));
                Stufen(v, d, (z, .14f * g, .14f * g, 0), (z + .05f, .19f * g, .19f * g, 0), (z + .34f, .20f * g, .20f * g, 0), (z + .46f, .17f * g, .17f * g, 0), (z + .50f, .12f * g, .12f * g, 0), (z + .56f, .12f * g, .12f * g, 0));
                foreach (float s in new[] { -1f, 1f }) { Klotz(s * .095f, -.205f, .345f, .090f, .040f, .030f, s * .030f); Klotz(s * .095f, -.195f, .265f, .042f, .022f, .024f); Klotz(s * .225f, 0, .27f, .045f, .070f, .085f); } Klotz(0, -.235f, .225f, .032f, .055f, .080f); Klotz(0, -.200f, .095f, .110f, .030f, .018f); Klotz(0, -.200f, .045f, .090f, .030f, .012f);
            }
            Stufen(v, d, (1.86f, .10f, .10f, 0), (1.92f, .17f, .17f, 0), (1.97f, .15f, .15f, 0), (2.02f, .06f, .06f, 0));
        });
        /// Schlafender Rücken aus Gras und Stein, flach, mit einem Grat. z ist oben, Halbmesser ein Meter.
        static Mesh Huegel() { var v = new List<Vector3>(); var d = new List<int>(); const int n = 26, m = 9; for (int i = 0; i <= m; i++) for (int k = 0; k < n; k++) { float a = k * 6.2832f / n, r = i / (float)m, h = .42f * Mathf.Pow(Mathf.Max(0, Mathf.Cos(r * 1.5708f)), .8f), x = Mathf.Cos(a) * r, y = Mathf.Sin(a) * r * .66f; h *= 1 + .22f * Mathf.Exp(-y * y * 40) * Mathf.Abs(Mathf.Sin(x * 9)); v.Add(new Vector3(x, y, h - .04f)); } for (int i = 0; i < m; i++) for (int k = 0; k < n; k++) { int a = i * n + k, b = i * n + (k + 1) % n; d.AddRange(new[] { a, b + n, b, a, a + n, b + n }); } return Fertig(v, d); }
        /// Riss im Boden mit zwei Ästen, um den Ursprung, ein Meter lang. z ist vorn, y oben.
        static Mesh Spalt() { var v = new List<Vector3>(); var uv = new List<Vector2>(); var d = new List<int>(); Streifen(v, uv, d, 0, new Vector3(0, 0, -.5f), new Vector3(0, 0, .5f), .085f, .07f, .6f, false, true); Streifen(v, uv, d, .16f, new Vector3(-.03f, .004f, .10f), new Vector3(.24f, .002f, .34f), .044f, .05f, 1.7f, false, false); Streifen(v, uv, d, .16f, new Vector3(.03f, .004f, -.14f), new Vector3(-.26f, .002f, -.28f), .040f, .05f, 4.1f, false, false); return Mitbild(v, uv, d); }
        static Mesh Mitbild(List<Vector3> v, List<Vector2> uv, List<int> d) { var m = new Mesh(); m.SetVertices(v); m.SetUVs(0, uv); m.SetTriangles(d, 0); m.RecalculateNormals(); m.RecalculateBounds(); return m; }
        /// Geschwungener Streifen von a nach b. uv.x: -1 bis 1 quer, uv.y: wann er dran ist. wall: mit Erdwall zu beiden Seiten. mitte: an beiden Enden spitz, sonst nur vorn.
        static void Streifen(List<Vector3> v, List<Vector2> uv, List<int> d, float ab, Vector3 a, Vector3 b, float breit, float schwung, float saat, bool wall, bool mitte)
        {
            const int n = 34, m = 12; int o = v.Count; var r = b - a; float lang = r.magnitude; r = r.normalized; var q = new Vector3(r.z, 0, -r.x); Vector3 Weg(float t) => a + r * (t * lang) + q * (schwung * (Mathf.Sin(t * 7.1f + saat) - Mathf.Sin(saat) * (1 - t) - Mathf.Sin(7.1f + saat) * t + .45f * Mathf.Sin(t * 15.3f + saat * 2.3f) * Mathf.Sin(t * Mathf.PI)));
            for (int i = 0; i <= n; i++)
            {
                float t = i / (float)n, e = wall ? Mathf.Sqrt(Mathf.Clamp01(1 - Mathf.Pow(Mathf.Clamp01((t - .82f) / .18f), 2))) * Mathf.Sqrt(Mathf.Clamp01(t / .05f)) : mitte ? Mathf.Pow(Mathf.Max(0, Mathf.Sin(t * Mathf.PI)), .42f) : Mathf.Pow(1 - t, .8f); float w = breit * Mathf.Max(.02f, e) * (1 + .16f * Mathf.Sin(t * 23 + saat) + .10f * Mathf.Sin(t * 41 + saat * 3)); var p = Weg(t); var vor = (Weg(t + .01f) - Weg(t - .01f)).normalized; var seite = new Vector3(vor.z, 0, -vor.x);
                for (int k = 0; k <= m; k++) { float u = k / (float)m * 2 - 1, s = Mathf.Abs(u), h = wall ? .16f * Mathf.Exp(-Mathf.Pow((s - .76f) / .15f, 2)) * (1 + .25f * Mathf.Sin(t * 37 + u * 5)) * Mathf.Min(1, e * 1.6f) : .03f * Mathf.Exp(-Mathf.Pow((s - .72f) / .16f, 2)) * e; v.Add(p + seite * (u * w) + Vector3.up * h); uv.Add(new Vector2(wall || mitte ? u : u * Mathf.Lerp(.35f, 1, Mathf.Clamp01((t - .08f) * 5)), ab + t * (1 - ab))); }
            }
            for (int i = 0; i < n; i++) for (int k = 0; k < m; k++) { int c = o + i * (m + 1) + k; d.AddRange(new[] { c, c + m + 1, c + m + 2, c, c + m + 2, c + 1 }); }
        }
        /// Rinne oder Ader für Glutbahn: beginnt im Ursprung, einen Meter lang nach z, wird in der Länge gestreckt.
        static Mesh Bahn(int nr, bool ader)
        {
            Vector3 Bogen(float t) => new(.26f * (Mathf.Sin(t * 7.1f + nr * 1.9f + .4f) - Mathf.Sin(nr * 1.9f + .4f) * (1 - t) - Mathf.Sin(7.5f + nr * 1.9f) * t + .45f * Mathf.Sin(t * 15.3f + (nr * 1.9f + .4f) * 2.3f) * Mathf.Sin(t * Mathf.PI)), 0, t * 5);
            // Gebaut im Verhältnis fünf zu eins, damit Biegungen und Äste beim Strecken nicht verzerren.
            var v = new List<Vector3>(); var uv = new List<Vector2>(); var d = new List<int>(); float s = nr * 1.9f + .4f; if (!ader) Streifen(v, uv, d, 0, Vector3.zero, Vector3.forward * 5, .5f, .30f, s, true, false); else { Streifen(v, uv, d, 0, Vector3.zero, new Vector3(0, 0, 5), .17f, .30f, s, false, true); for (int i = 0; i < 5; i++) { float t = .14f + .16f * i, k = (i + nr) % 2 == 0 ? 1 : -1; Streifen(v, uv, d, t, Vector3.up * .012f + Bogen(t), new Vector3(k * (1.25f - .15f * i), .004f, t * 5 + .75f), .085f, .10f, s + i * 1.3f, false, false); } } for (int i = 0; i < v.Count; i++) v[i] = new Vector3(v[i].x, v[i].y, v[i].z * .2f); return Mitbild(v, uv, d);
        }
        /// Ein Bruchstück: ein Körper aus schiefen Ebenen. Jede Fläche ist die Ebene selbst, beschnitten von allen anderen. q: Drehung, g: Maße der Halbachsen
        static void Bruch(List<Vector3> v, List<int> d, int saat, int flaechen, Vector3 mitte, Vector3 g, Quaternion q)
        {
            float Z(int i) { float a = Mathf.Sin(saat * 12.9898f + i * 78.233f) * 43758.5453f; return a - Mathf.Floor(a); } var e = new Vector3[flaechen]; var w = new float[flaechen]; for (int i = 0; i < flaechen; i++) { float z = 1 - 2 * (i + .5f) / flaechen, a = i * 2.39996f + Z(i) * 1.3f, r = Mathf.Sqrt(1 - z * z); e[i] = new Vector3(Mathf.Cos(a) * r, Mathf.Sin(a) * r, z + (Z(i + 60) - .5f) * .55f).normalized; w[i] = .64f + .34f * Z(i + 30); }
            for (int i = 0; i < flaechen; i++)
            {
                var x = Vector3.Cross(e[i], Mathf.Abs(e[i].z) < .9f ? Vector3.forward : Vector3.right).normalized; var y = Vector3.Cross(e[i], x); var m = e[i] * w[i]; var l = new List<Vector3> { m - x * 3 - y * 3, m + x * 3 - y * 3, m + x * 3 + y * 3, m - x * 3 + y * 3 };
                for (int j = 0; j < flaechen && l.Count > 2; j++) { if (j == i) continue; var neu = new List<Vector3>(); for (int k = 0; k < l.Count; k++) { var a = l[k]; var b = l[(k + 1) % l.Count]; float da = Vector3.Dot(a, e[j]) - w[j], db = Vector3.Dot(b, e[j]) - w[j]; if (da <= 0) neu.Add(a); if (da < 0 && db > 0 || da > 0 && db < 0) neu.Add(a + (b - a) * (da / (da - db))); } l = neu; }
                for (int k = 1; k + 1 < l.Count; k++) { Vector3 P(Vector3 o) => mitte + q * new Vector3((o.x + .16f * o.z * o.z) * g.x, o.y * g.y, o.z * g.z); Dreieck(v, d, P(l[0]), P(l[k]), P(l[k + 1])); }
            }
        }
        /// Einzelner Brocken um den Ursprung
        static Mesh Fels(int saat, float b, float h, int flaechen = 17) => Netzwerk((v, d) => Bruch(v, d, saat, flaechen, Vector3.zero, new Vector3(b, b * .9f, h), Quaternion.Euler(0, 0, 0)));
        /// Stehender Fels, etwa einen Meter hoch: ein schräges Hauptstück, an dem zwei bis drei kürzere Splitter lehnen. z ist oben.
        static Mesh Felsen(int saat) => Netzwerk((v, d) => { float n = saat % 2 == 0 ? 1 : -1; Bruch(v, d, saat, 21, new Vector3(0, 0, .34f), new Vector3(.33f, .28f, .66f), Quaternion.Euler(9 * n, 12, 0)); Bruch(v, d, saat + 5, 18, new Vector3(.21f * n, -.08f, .18f), new Vector3(.25f, .22f, .40f), Quaternion.Euler(-9, 17 * n, 0)); Bruch(v, d, saat + 9, 17, new Vector3(-.20f * n, .07f, .10f), new Vector3(.24f, .25f, .29f), Quaternion.Euler(14, -20 * n, 0)); Bruch(v, d, saat + 13, 15, new Vector3(-.05f, -.25f * n, .03f), new Vector3(.17f, .15f, .16f), Quaternion.Euler(22, 5, 0)); });

        // ------------------------------------------------------------ Der Geselle
        static void Niete(List<Vector3> v, List<int> d, Vector3 p, Vector3 aus, float r) { var a = Vector3.Cross(aus, Mathf.Abs(aus.z) < .9f ? Vector3.forward : Vector3.right).normalized; var b = Vector3.Cross(aus, a); Vector3 K(int k, float w, float h) { float g = k * 1.0472f; return p + (a * Mathf.Cos(g) + b * Mathf.Sin(g)) * (r * w) + aus * (r * h); } for (int k = 0; k < 6; k++) { Dreieck(v, d, K(k, 1, -.1f), K(k + 1, 1, -.1f), K(k + 1, .75f, .55f)); Dreieck(v, d, K(k, 1, -.1f), K(k + 1, .75f, .55f), K(k, .75f, .55f)); Dreieck(v, d, K(k, .75f, .55f), K(k + 1, .75f, .55f), p + aus * (r * .8f)); } }
        /// Offener Kessel, verbeult, mit einem aufgenieteten Flicken. z ist oben, -y vorn, Mitte im Ursprung.
        static Mesh Geselltopf() => Netzwerk((v, d) =>
        {
            (float r, float z)[] p = { (.02f, -.36f), (.15f, -.355f), (.20f, -.33f), (.27f, -.22f), (.325f, -.09f), (.335f, -.03f), (.315f, .02f), (.305f, .06f), (.305f, .19f), (.28f, .20f), (.02f, .20f) }; const int n = 30; int o = v.Count; for (int i = 0; i < p.Length; i++) for (int k = 0; k < n; k++) { float a = k * 6.2832f / n, r = p[i].r + (i is > 1 and < 6 ? .010f * Mathf.Sin(a * 3 + i * 1.3f) - .030f * Mathf.Exp(-Mathf.Pow((a - .9f) * 3, 2) - Mathf.Pow(i - 3.6f, 2)) : 0); v.Add(new Vector3(Mathf.Cos(a) * r, Mathf.Sin(a) * r, p[i].z)); }
            for (int i = 0; i < p.Length - 1; i++) for (int k = 0; k < n; k++) { int a = o + i * n + k, b = o + i * n + (k + 1) % n; d.AddRange(new[] { a, b, b + n, a, b + n, a + n }); }
            Vector3 F(float a, float z, float r) => new(Mathf.Cos(a) * r, Mathf.Sin(a) * r, z); for (int i = 0; i < 4; i++) { float a = 5.3f + i * .13f, b = a + .13f; Beide(v, d, F(a, -.20f, .298f), F(b, -.20f, .298f), F(b, -.07f, .347f)); Beide(v, d, F(a, -.20f, .298f), F(b, -.07f, .347f), F(a, -.07f, .347f)); } foreach (float a in new[] { 5.36f, 5.76f }) { Niete(v, d, F(a, -.18f, .306f), F(a, 0, 1), .015f); Niete(v, d, F(a, -.09f, .340f), F(a, 0, 1), .015f); }
        });
        /// Alles Kupfer am Rumpf: Deckel mit Knauf, genieteter Gürtel, Rahmen um die Augen, Schultern.
        static Mesh Gesellkupfer() => Netzwerk((v, d) =>
        {
            void Dreh(params (float r, float z)[] p) { var m = Rund(p); int o = v.Count; v.AddRange(m.vertices); foreach (int t in m.triangles) d.Add(o + t); }
            Dreh((.29f, .225f), (.335f, .225f), (.348f, .24f), (.348f, .262f), (.325f, .285f), (.285f, .335f), (.21f, .375f), (.10f, .395f), (.04f, .40f), (.035f, .425f), (.065f, .44f), (.075f, .465f), (.055f, .49f), (0, .50f)); Dreh((.32f, -.045f), (.352f, -.04f), (.358f, .005f), (.350f, .035f), (.30f, .04f)); for (int k = 0; k < 14; k++) { float a = k * .4488f + .22f; var q = new Vector3(Mathf.Cos(a), Mathf.Sin(a), 0); Niete(v, d, q * .354f + Vector3.forward * -.003f, q, .021f); }
            var l = new Vector3[28]; for (int i = 0; i < 28; i++) { float a = i * 6.2832f / 28, c = Mathf.Cos(a), s = Mathf.Sin(a), x = Mathf.Sign(c) * Mathf.Pow(Mathf.Abs(c), .55f) * .205f, z = .120f + Mathf.Sign(s) * Mathf.Pow(Mathf.Abs(s), .55f) * .072f; l[i] = new Vector3(x, -Mathf.Sqrt(.312f * .312f - x * x), z); } Rohr(v, d, 7, true, l, _ => .019f);
            foreach (float s in new[] { -1f, 1f }) Rohr(v, d, 10, new Vector3(s * .29f, 0, .0f), new Vector3(s * .40f, 0, .0f), .060f, .050f);
        });
        /// Glied des Gesellen: ein gebogener Eisenstab, einen Meter nach -z, oben und unten eine Hülse. Die Kugel sitzt extra im Gelenk.
        static Mesh Stange() => Netzwerk((v, d) => { var l = new Vector3[9]; for (int i = 0; i < 9; i++) { float t = i / 8f; l[i] = new Vector3(0, .07f * Mathf.Sin(t * Mathf.PI), -t); } Rohr(v, d, 12, false, l, t => t is < .2f or > .82f ? .170f : .135f); Niete(v, d, new Vector3(.165f, .02f, -.17f), Vector3.right, .05f); Niete(v, d, new Vector3(-.165f, .02f, -.17f), Vector3.left, .05f); });
        static Mesh Fuss() => Netzwerk((v, d) => { Stufen(v, d, (0, .095f, .16f, 0), (.035f, .095f, .16f, 0), (.06f, .06f, .10f, 0), (.11f, .045f, .05f, 0)); foreach (float s in new[] { -1f, 1f }) Niete(v, d, new Vector3(s * .055f, -.10f, .045f), Vector3.forward, .022f); });
        /// Glühende Kohlen in einer Schale, gewölbt. z ist oben, Halbmesser .24.
        static Mesh Glutbett() => Netzwerk((v, d) => { for (int i = 0; i < 19; i++) { float r = .062f * Mathf.Sqrt(i), a = i * 2.4f; var m = Fels(60 + i, .078f, .070f, 10); int o = v.Count; var q = m.vertices; foreach (var p in q) v.Add(p + new Vector3(Mathf.Cos(a) * r * .85f, Mathf.Sin(a) * r * .85f, .06f * (1 - r * r * 14))); foreach (int t in m.triangles) d.Add(o + t); } });
    }
}
