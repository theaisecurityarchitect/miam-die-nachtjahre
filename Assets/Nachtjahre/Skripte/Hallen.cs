using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;
using Random = System.Random;

namespace Nachtjahre
{
    public enum Raumart { Zuflucht, Kampf, Schrein, Schatz, Mutter }
    public class Raum { public RectInt r; public Raumart art; public int tiefe; public Raum von; public Vector3 Mitte => new(r.center.x * 2, 0, r.center.y * 2); public bool geweckt; }

    /// Würfelt eine Halle aus Räumen und Gängen (Zelle 2 m) und setzt sie aus dem Bausatz zusammen.
    /// Die Kamera schaut nach Nordosten: ferne Wände sind hoch, nahe bleiben niedrig.
    public partial class Hallen : MonoBehaviour
    {
        public const int N = 64;
        public readonly List<Raum> raeume = new(); [System.NonSerialized] public Gitter gitter; public Vector3 start; public readonly List<Schrein> schreine = new();
        public Vector3 ringSeite = Vector3.forward; public Siegeltor tor; bool[,] boden; Random z; readonly List<(string teil, Matrix4x4 m)> bau = new();
        public readonly List<Lichtquelle> lichter = new(); public readonly List<Truhe> truhen = new(); public readonly List<Urne> urnen = new();
        public Texture2D karte; public bool[,] Boden => boden;

        string vor = ""; bool Kueste => vor != ""; bool Fluss => vor == "U_"; bool Feste => vor == "H_"; bool Heer => vor == "L_"; bool Berg => vor == "B_"; bool Wald => vor == "T_"; bool Stadt => vor == "M_"; bool Hof => vor == "K_"; bool Mauern => vor == "N_"; bool Schlund => vor == "O_"; bool Akt5 => Stadt || Hof || Mauern || Schlund || Tempel || Fron || Nandemar || Spiegel || Netzstadt; bool Warm => Fluss || Feste || Heer || Berg || Wald || Akt5; [System.NonSerialized] public Drache schlaefer; public readonly List<Vector3> anker = new(); bool furt; readonly List<(Vector2 m, Vector2 d, float b, RectInt r)> wasser = new(); string N_(string t) => Bestand.I.Name(vor, t);
        public class Lichtquelle { public Light licht; public float grund, phase; public Vector3 p; }

        public void Baue(int saat, int raumzahl, string vorsilbe = "", bool steinfurt = false, string ort = "")
        {
            vor = vorsilbe; furt = steinfurt; plan = ort;
            for (int versuch = 0; versuch < 40; versuch++) { z = new Random(saat + versuch * 7919); if (Wuerfle(raumzahl)) break; }
            gitter = new Gitter(N * 2, N * 2);
            for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) if (boden[x, y]) for (int k = 0; k < 4; k++) gitter.Setze(x * 2 + k % 2, y * 2 + k / 2, true);
            if (Fluss) Baeche(); Flaechen(); Einrichten(); Zusammenfassen(); Karte(); if (Kueste && !Netzstadt) Meer(); if (Fluss || Wald) Wiese();
        }

        bool Wuerfle(int zahl)
        {
            boden = new bool[N, N]; haeuser.Clear(); raeume.Clear(); tueren.Clear(); schwellen.Clear();
            var s = new Raum { r = new RectInt(N / 2 - 4, N / 2 - 4, 8, 8), art = Raumart.Zuflucht }; raeume.Add(s); Grabe(s.r);
            int fehl = 0;
            while (raeume.Count < zahl && fehl++ < 400) Anbau(z.NextDouble() < .6 ? raeume[^1] : raeume[z.Next(raeume.Count)], z.Next(6, 11), z.Next(6, 11), Raumart.Kampf);
            if (raeume.Count < zahl) return false;
            // Die Mutterhalle liegt am tiefsten Raum, der noch Platz hat
            foreach (var r in raeume.OrderByDescending(r => r.tiefe).ToList()) for (int i = 0; i < 12; i++) if (Anbau(r, 14, 14, Raumart.Mutter)) goto da;
            return false;
            da:
            var m = raeume[^1]; var kampf = raeume.Where(r => r.art == Raumart.Kampf).ToList();
            var blatt = kampf.Where(r => r != m.von && raeume.All(q => q.von != r)).OrderByDescending(r => r.tiefe).ToList();
            foreach (var r in blatt.Concat(kampf.Except(blatt).Where(r => r != m.von).OrderBy(_ => z.Next())).Take(3)) r.art = Raumart.Schrein;
            var rest = kampf.Where(r => r.art == Raumart.Kampf && r != m.von).OrderBy(_ => z.Next()).FirstOrDefault(); if (rest != null) rest.art = Raumart.Schatz;
            return Pforte || raeume.Count(r => r.art == Raumart.Schrein) == 3;
        }

        void Grabe(RectInt r) { for (int x = r.xMin; x < r.xMax; x++) for (int y = r.yMin; y < r.yMax; y++) boden[x, y] = true; }
        readonly Dictionary<Raum, (Vector2Int p, Vector2Int d)> tueren = new(); readonly List<RectInt> schwellen = new();
        /// Gänge und die zwei Felder davor bleiben immer frei
        bool Platz(Vector3 p, float r) { foreach (var s in schwellen) if (p.x + r > s.xMin * 2 && p.x - r < s.xMax * 2 && p.z + r > s.yMin * 2 && p.z - r < s.yMax * 2) return false; return true; }

        bool Anbau(Raum v, int b, int h, Raumart art)
        {
            var d = new[] { Vector2Int.up, Vector2Int.down, Vector2Int.left, Vector2Int.right }[z.Next(4)]; int l = z.Next(3, 6);
            var quer = new Vector2Int(Mathf.Abs(d.y), Mathf.Abs(d.x)); RectInt gang, r;
            int o = d.x == 0 ? z.Next(v.r.xMin + 1, v.r.xMax - 2) : z.Next(v.r.yMin + 1, v.r.yMax - 2);
            if (d.x == 0) gang = new RectInt(o, d.y > 0 ? v.r.yMax : v.r.yMin - l, 2, l); else gang = new RectInt(d.x > 0 ? v.r.xMax : v.r.xMin - l, o, l, 2);
            int v2 = (d.x == 0 ? b : h); int s = o - (art == Raumart.Mutter ? v2 / 2 - 1 : z.Next(1, v2 - 2));
            r = d.x == 0 ? new RectInt(s, d.y > 0 ? gang.yMax : gang.yMin - h, b, h) : new RectInt(d.x > 0 ? gang.xMax : gang.xMin - b, s, b, h);
            bool Passt(RectInt q, int rand, RectInt ausser)
            {
                for (int x = q.xMin - rand; x < q.xMax + rand; x++) for (int y = q.yMin - rand; y < q.yMax + rand; y++)
                { if (x < 2 || y < 2 || x >= N - 2 || y >= N - 2) return false; if (boden[x, y] && !ausser.Contains(new Vector2Int(x, y))) return false; }
                return true;
            }
            if (!Passt(r, 3, new RectInt()) || !Passt(gang, 1, v.r)) return false;
            Grabe(r); Grabe(gang); schwellen.Add(d.x == 0 ? new RectInt(gang.x, gang.y - 2, gang.width, gang.height + 4) : new RectInt(gang.x - 2, gang.y, gang.width + 4, gang.height)); var neu = new Raum { r = r, art = art, von = v, tiefe = v.tiefe + 1 }; raeume.Add(neu);
            tueren[neu] = (d.x == 0 ? new Vector2Int(o, d.y > 0 ? gang.yMin : gang.yMax) : new Vector2Int(d.x > 0 ? gang.xMin : gang.xMax, o), d);
            return true;
        }

        bool B(int x, int y) => x >= 0 && y >= 0 && x < N && y < N && boden[x, y];
        void Meer() { var g = GameObject.CreatePrimitive(PrimitiveType.Plane); g.name = "Meer"; DestroyImmediate(g.GetComponent<Collider>()); g.transform.SetParent(transform, false); g.transform.localPosition = new Vector3(N, Fluss ? -.10f : -.62f, N); g.transform.localScale = new Vector3(26, 1, 26); var r = g.GetComponent<MeshRenderer>(); r.sharedMaterial = Fluss || Spiegel ? Bestand.I.T(N_("BodenA")).stoffe[0] : Mauern ? Bestand.I.aschegrund : Schlund ? Bestand.I.tiefenboden : Dorf && Bestand.I.tempelboden ? Bestand.I.tempelboden : Fron && Bestand.I.grundboden ? Bestand.I.grundboden : Feste || Akt5 ? Bestand.I.truemmer : Heer ? Bestand.I.lager : Berg ? Bestand.I.stollen : Wald ? Bestand.I.wald : Bestand.I.meer; r.shadowCastingMode = ShadowCastingMode.Off; }
        /// Bäche quer durch einzelne Lichtungen. Im Jahr 30 liegt der ganze Kampfplatz in der Steinfurt.
        void Baeche()
        {
            foreach (var r in raeume)
            {
                bool platz = r.art == Raumart.Mutter; if (platz ? !furt : r.art != Raumart.Kampf || z.NextDouble() > .5) continue; var m = r.Mitte; Vector2 d; float b; if (platz) { var ein = tueren[r].d; d = ein.x == 0 ? Vector2.right : Vector2.up; b = 8.2f; } else { d = z.Next(2) == 0 ? Vector2.right : Vector2.up; b = 1.5f + (float)z.NextDouble() * 1.3f; }
                wasser.Add((new Vector2(m.x, m.z), d, b, r.r)); var g = GameObject.CreatePrimitive(PrimitiveType.Plane); g.name = "Furt"; DestroyImmediate(g.GetComponent<Collider>()); g.transform.SetParent(transform, false); g.transform.localPosition = m + Vector3.up * .14f; g.transform.localScale = new Vector3(r.r.width * .2f + (d.x > 0 ? .2f : 0), 1, r.r.height * .2f + (d.y > 0 ? .2f : 0)); var q = g.GetComponent<MeshRenderer>(); q.sharedMaterial = Bestand.I.furt; q.shadowCastingMode = ShadowCastingMode.Off; var mp = new MaterialPropertyBlock(); mp.SetVector("_Band", new Vector4(m.x, m.z, d.x, d.y)); mp.SetFloat("_Breite", b); mp.SetFloat("_Halb", 5 * (d.x > 0 ? g.transform.localScale.x : g.transform.localScale.z)); q.SetPropertyBlock(mp);
            }
        }
        public bool ImWasser(Vector3 p)
        {
            if (Spiegel) return true;
            foreach (var (m, d, b, r) in wasser) if (r.Contains(new Vector2Int((int)(p.x / 2), (int)(p.z / 2))) && Mathf.Abs((p.x - m.x) * d.y - (p.z - m.y) * d.x) < b - .2f) return true; return false;
        }
        void Teil(string t, Vector3 p, float gier, float g = 1) => bau.Add((N_(t), Matrix4x4.TRS(p, Quaternion.Euler(0, gier, 0), Vector3.one * g)));
        void Sperre(Vector3 p, float r) { for (float x = -r; x <= r + .01f; x += .5f) for (float y = -r; y <= r + .01f; y += .5f) if (x * x + y * y <= r * r + .01f) gitter.Setze(Mathf.FloorToInt(p.x + x), Mathf.FloorToInt(p.z + y), false); }

        void Flaechen()
        {
            for (int y = 0; y < N; y++) for (int x = 0; x < N; x++)
            {
                if (!boden[x, y] || Netzstadt && Steg(x, y)) continue;
                var m = new Vector3(x * 2 + 1, 0, y * 2 + 1); double w = z.NextDouble();
                Teil(w < .42 ? "BodenA" : w < .68 ? "BodenB" : w < (Kueste ? .97 : .92) ? "BodenC" : (Kueste && !Feste && !Heer && !Berg && !Wald && !Akt5 ? "BodenB" : Dorf ? "BodenC" : "BodenD"), m, z.Next(4) * 90);
                if (Spiegel) Teil("Wasser", m + Vector3.up * .03f, 0);
                bool n = !B(x, y + 1), o = !B(x + 1, y), s = !B(x, y - 1), we = !B(x - 1, y);
                string Hoch() { double q = z.NextDouble(); return q < .40 ? "WandA" : q < .72 ? "WandB" : q < .88 ? "WandNische" : "WandBruch"; }
                // Bauteile zeigen mit der Schauseite nach −Z
                if (n) Teil(Hoch(), m + new Vector3(0, 0, 1), 0); if (Fluss) Bewuchs(m, n, o, s, we); else if (Feste || Heer || Wald || Stadt || Mauern || Dorf || Spiegel) Dahinter(x, y, m, n, o);
                if (o) Teil(Hoch(), m + new Vector3(1, 0, 0), 90);
                if (s) Teil("WandNiedrig", m + new Vector3(0, 0, -1), 180);
                if (we) Teil("WandNiedrig", m + new Vector3(-1, 0, 0), 270);
                // Pfeiler an den hohen Ecken, innen wie außen
                if (n && o) Teil("Pfeiler", m + new Vector3(1.05f, 0, 1.05f), z.Next(5) * 72);
                if (n && B(x - 1, y) && B(x - 1, y + 1)) Teil("Pfeiler", m + new Vector3(-1.1f, 0, 1.3f), z.Next(5) * 72);
                if (n && B(x + 1, y) && B(x + 1, y + 1)) Teil("Pfeiler", m + new Vector3(1.1f, 0, 1.3f), z.Next(5) * 72);
                if (o && B(x, y - 1) && B(x + 1, y - 1)) Teil("Pfeiler", m + new Vector3(1.3f, 0, -1.1f), z.Next(5) * 72);
                if (o && B(x, y + 1) && B(x + 1, y + 1)) Teil("Pfeiler", m + new Vector3(1.3f, 0, 1.1f), z.Next(5) * 72);
                if (n && we) Teil(Fluss || Heer || Berg || Wald || Akt5 ? "Saeule" : "Pfeiler", m + new Vector3(-1.05f, 0, 1.05f), z.Next(5) * 72);
                if (s && o) Teil(Fluss || Heer || Berg || Wald || Akt5 ? "PfeilerBruch" : "Pfeiler", m + new Vector3(1.05f, 0, -1.05f), z.Next(5) * 72);
            }
        }

        /// Gras steht in Büscheln, dichter zu den Ufern hin, Schilf nur am Wasser, Bäume hinter den fernen Böschungen.
        void Bewuchs(Vector3 m, bool n, bool o, bool s, bool we)
        {
            Vector3 W() => m + new Vector3((float)z.NextDouble() * 2 - 1, 0, (float)z.NextDouble() * 2 - 1); float dicht = Mathf.PerlinNoise(m.x * .13f + 40, m.z * .13f + 7); int zahl = (n || o || s || we ? 2 : 0) + (dicht > .62f ? 3 : dicht > .48f ? 1 : 0);
            for (int k = 0; k < zahl; k++) { var p = W(); bool nass = ImWasser(p); if (nass && z.Next(3) > 0) continue; Teil(nass ? "Schilf" : "Gras", p, z.Next(360), nass ? .45f + (float)z.NextDouble() * .3f : .6f + (float)z.NextDouble() * .75f); }
            if (n && z.NextDouble() < .16) Teil(z.Next(3) == 0 ? "Pfeiler" : "Saeule", m + new Vector3((float)z.NextDouble() - .5f, .9f, 2.9f + (float)z.NextDouble()), z.Next(360), .85f + (float)z.NextDouble() * .4f); if (o && z.NextDouble() < .16) Teil(z.Next(3) == 0 ? "Pfeiler" : "Saeule", m + new Vector3(2.9f + (float)z.NextDouble(), .9f, (float)z.NextDouble() - .5f), z.Next(360), .85f + (float)z.NextDouble() * .4f);
        }
        /// Was hinter den fernen Mauern steht: Häuser, die noch leuchten, und solche, die brennen. Im Lager Zelte. Nie dort, wo sie einen Raum verdecken.
        void Dahinter(int x, int y, Vector3 m, bool n, bool o)
        {
            bool Leer(int x0, int y0, int b, int h) { for (int a = x0; a < x0 + b; a++) for (int c = y0; c < y0 + h; c++) if (B(a, c)) return false; return true; } bool Nah(Vector3 p) { foreach (var q in haeuser) if ((q - p).sqrMagnitude < (Feste ? 24 : Stadt || Mauern || Dorf || Spiegel ? 20 : 17)) return true; return false; } double w = z.NextDouble(); string t = Heer ? "Zelt" : Stadt || Mauern || Dorf || Spiegel ? w < .35 ? "HausB" : "Haus" : w < .22 && !Wald ? "HausBrand" : "Haus"; float tief = Heer ? 3.9f : Wald ? 3.0f : Stadt || Mauern || Dorf || Spiegel ? 1.5f : 2.3f;
            void Setze(Vector3 p, float gier) { if (Nah(p) || z.NextDouble() > .55) return; haeuser.Add(p); float g = .9f + (float)z.NextDouble() * .25f; Teil(t, p, gier + (Heer ? z.Next(360) : 0), g); if (t == "HausBrand") { Wirkung.Flamme(transform, p + Quaternion.Euler(0, gier, 0) * new Vector3(.3f, 2.9f, 1.2f), 2.4f); Licht(p + Quaternion.Euler(0, gier, 0) * new Vector3(0, 5.2f, -.6f), new Color(1f, .50f, .22f), 90, 16); } }
            if (Wald) { if (n && z.NextDouble() < .42) Baum(m + new Vector3((float)z.NextDouble() - .5f, 0, 3.2f + (float)z.NextDouble() * 4), x, y); if (o && z.NextDouble() < .42) Baum(m + new Vector3(3.2f + (float)z.NextDouble() * 4, 0, (float)z.NextDouble() - .5f), x, y); }
            if (n && Leer(x - 1, y + 1, 7, 6)) Setze(m + new Vector3(0, 0, tief), 0); if (o && Leer(x + 1, y - 1, 6, 7)) Setze(m + new Vector3(tief, 0, 0), 90);
        }
        void Baum(Vector3 p, int x, int y) { for (int a = -2; a <= 2; a++) for (int c = -2; c <= 2; c++) if (B((int)(p.x / 2) + a, (int)(p.z / 2) + c)) return; Teil(z.Next(3) == 0 ? "U_Pfeiler" : "U_Saeule", p, z.Next(360), 1.0f + (float)z.NextDouble() * .5f); }
        readonly List<Vector3> haeuser = new();
        Vector3 Zelle(int x, int y) => new(x * 2 + 1, 0, y * 2 + 1);
        void Feuer(Vector3 p, float stark = 1)
        {
            if (!Platz(p, .5f)) return;
            if (Spiegel && stark <= 1 && z.NextDouble() < .55) { Lichtstuetze(p); return; }
            if (Netzstadt) { Pilzlampe(p, stark); return; } if (Nandemar && stark == 1 && z.NextDouble() < .7) { Kalt(p); return; } Teil("Feuerbecken", p, z.Next(360)); Sperre(p, .4f); Wirkung.Flamme(transform, p + Vector3.up * (Berg ? .48f : Wald ? .40f : Akt5 ? 1.12f : Kueste ? .32f : 1.3f), Kueste ? 1f : .85f);
            Licht(p + Vector3.up * (Kueste && !Akt5 ? 1.5f : 2.1f), new Color(1f, .68f, .40f), 40 * stark, 13);
        }
        public Light Licht(Vector3 p, Color f, float stark, float weit)
        {
            var frei = gitter.Schiebe(p, 1.7f); frei.y = p.y; if ((frei - p).sqrMagnitude < 4) p = frei; // Abstand zur Wand, sonst brennt der Putz aus
            var g = new GameObject("Licht"); g.transform.SetParent(transform, false); g.transform.localPosition = p; var l = g.AddComponent<Light>();
            l.type = LightType.Point; l.color = f; l.intensity = stark; l.range = weit; l.shadows = LightShadows.None; lichter.Add(new Lichtquelle { licht = l, grund = stark, phase = (float)z.NextDouble() * 50, p = p }); return l;
        }

        void Einrichten()
        {
            start = raeume[0].Mitte + new Vector3(0, 0, -3f);
            foreach (var r in raeume)
            {
                var m = r.Mitte; int x0 = r.r.xMin, x1 = r.r.xMax - 1, y0 = r.r.yMin, y1 = r.r.yMax - 1;
                bool Rand(int x, int y) => tueren.Values.Any(t => Mathf.Abs(t.p.x - x) + Mathf.Abs(t.p.y - y) < 4);
                switch (r.art)
                {
                    case Raumart.Zuflucht:
                        SchreinBau(m, true); foreach (var (a, b) in new[] { (x0 + 1, y1 - 1), (x1 - 1, y1 - 1), (x1 - 1, y0 + 1), (x0 + 1, y0 + 1) }) Feuer(Zelle(a, b), .8f);
                        if (Platz(Zelle(x0 + 1, y1) + new Vector3(3.2f, 0, 0), 1.4f)) { Teil("Grab", Zelle(x0 + 1, y1) + new Vector3(3.2f, 0, .2f), 90); Sperre(Zelle(x0 + 1, y1) + new Vector3(3.2f, 0, .2f), .9f); } break;
                    case Raumart.Schrein: SchreinBau(m, false); Saeulen(r, .8); break;
                    case Raumart.Mutter:
                        var ein = tueren[r].d; bool nord = ein == Vector2Int.up || ein == Vector2Int.left; ringSeite = nord ? Vector3.forward : Vector3.right; Teil(Pforte ? "O_Siegelring" : "Siegelring", m + ringSeite * 11.2f, nord ? 0 : 90); for (int a = -4; a < 4; a++) for (int b = 9; b < 14; b++) gitter.Setze(Mathf.RoundToInt(m.x) + (nord ? a : b), Mathf.RoundToInt(m.z) + (nord ? b : a), false);
                        if (Tempel || Fron) Kampfplatz(r, m, nord); if (Nandemar) Tempelhof(r, m); if (Netzstadt) Schlafsaal(r, m);
                        if (Spiegel) Spiegelsee(r, m);
                        if (Berg) { var bett = new GameObject("Schläfer"); bett.transform.SetParent(transform, false); bett.transform.localPosition = m + ringSeite * 11.0f + Vector3.up * .78f; bett.transform.localRotation = Quaternion.Euler(0, nord ? 118 : 208, 0); schlaefer = Drache.Baue(bett.transform, .98f, new Color(.05f, .02f, .005f)); schlaefer.Lege(Drache.Lage.Schlaeft, true); Licht(m + ringSeite * 9.2f + Vector3.up * 4.6f, new Color(1f, .74f, .40f), 30, 12); }
                        if (Wald) for (int k = 0; k < 4; k++) { var p = m + Quaternion.Euler(0, 45 + k * 90, 0) * Vector3.forward * 9.6f; anker.Add(p); Teil("Kettenanker", p, 45 + k * 90); Sperre(p, .8f); schwellen.Add(new RectInt((int)(p.x / 2) - 1, (int)(p.z / 2) - 1, 2, 2)); }
                        for (int k = 0; k < (Spiegel ? 0 : 6); k++) { float a = k * Mathf.PI / 3 + .52f; var p = m + new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)) * 11.2f; if (Vector3.Dot(p - m, ringSeite) > 8 || !Platz(p, 1)) continue; Teil(k % 3 == 1 || Warm || (Kueste && p.x - m.x + p.z - m.z < 2) ? "PfeilerBruch" : "Pfeiler", p, k * 50, 1.15f); Sperre(p, .8f); }
                        if (Kueste) for (int k = 0; k < (Akt5 ? 20 : 40); k++) { float w = (float)z.NextDouble() * 6.28f, e = 8 + (float)z.NextDouble() * 5; var p = m + new Vector3(Mathf.Cos(w), 0, Mathf.Sin(w)) * e; if (!Platz(p, .8f)) continue; Teil(k % 8 == 0 ? "Schutt" : "Gras", p, z.Next(360), .6f + (float)z.NextDouble() * .7f); if (k % 8 == 0) Sperre(p, .5f); }
                        if (Spiegel) Seelicht(m);
                        else if (Nandemar) Licht(m + ringSeite * 9 + Vector3.up * 3.4f, new Color(.50f, .60f, 1f), 26, 13); else if (Netzstadt) Saallicht(m, x0, x1, y0, y1); else if (Warm) { if (Fluss) foreach (var f in new[] { new Vector3(1.90f, .42f, -1.22f), new Vector3(-1.72f, .46f, -1.30f) }) Wirkung.Flamme(transform, m + ringSeite * 11.2f + Quaternion.Euler(0, nord ? 0 : 90, 0) * f, .95f); foreach (var (a, b) in new[] { (x0 + 1, y1), (x1, y0 + 1), (x1, y1) }) Feuer(Zelle(a, b), 1.4f); Licht(m + ringSeite * 9 + Vector3.up * 3.4f, new Color(1f, .62f, .34f), 60, 13); } else { foreach (var (a, b) in new[] { (x0, y1), (x1, y0), (x1, y1) }) Licht(Zelle(a, b) + Vector3.up * 2.6f, Kueste ? new Color(.30f, .62f, .95f) : new Color(.58f, .34f, 1f), 60, 19); Licht(m + ringSeite * 6 + Vector3.up * 5.5f, Kueste ? new Color(.60f, .80f, 1f) : new Color(.62f, .66f, 1f), 85, 22); if (Kueste) Licht(m - ringSeite * 5 + Vector3.up * 6, new Color(.55f, .76f, 1f), 70, 22); Licht(m + ringSeite * 9 + Vector3.up * 3.4f, Kueste ? new Color(.70f, .86f, 1f) : new Color(1f, .62f, .34f), 40, 12); }
                        for (int k = 0; k < (Pforte ? 0 : Akt5 ? 6 : Feste || Heer || Berg || Wald ? 7 : 14); k++) { bool q = z.Next(2) == 0; var p = q ? Zelle(z.Next(x0, x1 + 1), y1) + new Vector3(0, 0, .3f) : Zelle(x1, z.Next(y0, y1 + 1)) + new Vector3(.3f, 0, 0); Teil("Kokon", p, z.Next(360), .8f + (float)z.NextDouble() * .5f); }
                        for (int k = 0; k < (Pforte ? 0 : Kueste ? 4 : 12); k++) Teil("Netz", (k % 2 == 0 ? Zelle(z.Next(x0, x1 + 1), y1) + new Vector3(0, 0, .55f) : Zelle(x1, z.Next(y0, y1 + 1)) + new Vector3(.55f, 0, 0)) + Vector3.up * (Akt5 ? 2.9f : Feste ? 2.3f : 1.6f + (float)z.NextDouble() * (Heer ? .8f : 2)), k % 2 == 0 ? 0 : 90, Akt5 ? 1 : Feste ? 1.1f : 1.3f);
                        break;
                    default:
                        Saeulen(r, .65); int feuer = r.art == Raumart.Schatz ? 2 : z.Next(1, 3);
                        foreach (var (a, b) in new[] { (x0 + 1, y1), (x1, y0 + 1), (x1 - 1, y1), (x0, y0 + 2) }.OrderBy(_ => z.Next()).Take(feuer)) if (!Rand(a, b)) Feuer(Zelle(a, b));
                        break;
                }
                if (r.art == Raumart.Schatz) TruheBau(m, true);
                else if (r.art == Raumart.Kampf && z.NextDouble() < .4) TruheBau(Zelle(x1 - 1, y1) + new Vector3(0, 0, .2f), false);
                if (r.art is Raumart.Kampf or Raumart.Schatz or Raumart.Schrein)
                {
                    for (int k = 0; k < (Kueste ? 1 : 3); k++) if (z.NextDouble() < (Kueste ? .4 : .7)) { bool q = z.Next(2) == 0; Teil("Netz", (q ? Zelle(z.Next(x0, x1 + 1), y1) + new Vector3(0, 0, .6f) : Zelle(x1, z.Next(y0, y1 + 1)) + new Vector3(.6f, 0, 0)) + Vector3.up * (Akt5 ? 2.9f : Feste ? 2.2f : 1.8f + (float)z.NextDouble() * (Heer ? .6f : 1.8f)), q ? 0 : 90, Akt5 || Feste ? 1 : .7f + (float)z.NextDouble() * .7f); }
                    if (z.NextDouble() < .5) { int a = z.Next(x0 + 1, x1); if (!Rand(a, y1) && Platz(Zelle(a, y1), .8f)) { var p = Zelle(a, y1) + new Vector3(0, 0, .3f); Teil("Kokon", p, z.Next(360)); Sperre(p, .3f); } }
                    if (z.NextDouble() < .5) { int b = z.Next(y0 + 1, y1); if (!Rand(x1, b) && Platz(Zelle(x1, b), .8f)) { var p = Zelle(x1, b); Teil("Schutt", p, z.Next(360)); Sperre(p, .5f); } }
                    if (z.NextDouble() < .35) { int a = z.Next(x0 + 2, x1 - 1); if (!Rand(a, y1) && Platz(Zelle(a, y1), 1.2f)) { var p = Zelle(a, y1) + new Vector3(0, 0, .2f); Teil("Grab", p, 90); Sperre(p, .9f); } }
                    if (Kueste && !Fluss) for (int k = 0; k < (Akt5 ? 5 : 9); k++) { var p = Zelle(z.Next(x0, x1 + 1), k % 2 == 0 ? y1 : z.Next(y0, y1 + 1)) + new Vector3((float)z.NextDouble() * 1.4f - .7f, 0, (float)z.NextDouble() * 1.4f - .7f); Teil("Gras", p, z.Next(360), .6f + (float)z.NextDouble() * .7f); }
                    int u = z.Next(1, 5);
                    for (int k = 0; k < u; k++) { int a = z.Next(x0, x1 + 1), b = z.Next(2) == 0 ? y1 : y0; if (Rand(a, b)) continue; var p = Zelle(a, b) + new Vector3((float)z.NextDouble() - .5f, 0, b == y1 ? .35f : -.35f); if (gitter.Frei(p)) urnen.Add(Urne.Setze(transform, p, z.Next(100))); }
                }
            }
            if (Tempel || Fron) Glutzeit(); Nachtjahre_();
            // Tore: jeder Raum bekommt einen Bogen an seinem Eingang, die Mutterhalle das Siegel
            foreach (var (r, (p, d)) in tueren)
            {
                var q = d.x == 0 ? new Vector3(p.x * 2 + 2, 0, p.y * 2) : new Vector3(p.x * 2, 0, p.y * 2 + 2); float gier = d.x == 0 ? 0 : 90;
                Teil("Bogentor", q, gier);
                if (r.art == Raumart.Mutter) { var g = Bestand.Stelle(N_("Siegeltuer"), q, gier, transform); tor = g.AddComponent<Siegeltor>(); tor.Richte(this, d, q); }
            }
        }

        void Saeulen(Raum r, double chance)
        {
            if (r.r.width < 8 || r.r.height < 8 || z.NextDouble() > chance) return;
            foreach (int a in new[] { r.r.xMin + 2, r.r.xMax - 2 }) foreach (int b in new[] { r.r.yMin + 2, r.r.yMax - 2 })
            { var p = new Vector3(a * 2, 0, b * 2); bool bruch = z.NextDouble() < .45; if (!Platz(p, 1)) continue; Teil(Fluss || Heer && z.Next(3) > 0 ? "PfeilerBruch" : r.art == Raumart.Schrein ? "Saeule" : bruch ? "PfeilerBruch" : "Pfeiler", p, z.Next(360)); Sperre(p, .5f); bruch &= r.art != Raumart.Schrein; if (bruch) Teil("Schutt", p + new Vector3(.6f, 0, -.6f), z.Next(360), .8f); }
        }
        void SchreinBau(Vector3 p, bool brennt)
        {
            Teil("BodenSiegel", p + Vector3.up * -.04f, 0); Sperre(p, Heer ? 1.5f : Wald ? 1.2f : Akt5 ? 1.1f : .9f);
            var g = Bestand.Stelle(N_("Glutschrein"), p, 0, transform); g.name = "Schrein"; var s = g.AddComponent<Schrein>(); s.Richte(this, brennt); schreine.Add(s);
        }
        void TruheBau(Vector3 p, bool gross) { if (!Platz(p, .6f)) return; var g = Bestand.Stelle("Truhe", p, 0, transform, gross ? 1.35f : 1.1f); var t = g.AddComponent<Truhe>(); t.gross = gross; truhen.Add(t); Sperre(p, .5f); }

        // ------------------------------------------------------------ Zusammenfassen: je 10x10 Zellen und Stoff ein Netz
        // Was Schatten wirft, bekommt ein eigenes, grobes Netz in kleineren Kacheln: Jede Fackel zeichnet ihre Umgebung sechsmal
        void Zusammenfassen()
        {
            var g = new Dictionary<(int, int, Material, bool), List<CombineInstance>>(); var wurf = new Dictionary<(int, int), List<CombineInstance>>(); var b = Bestand.I;
            foreach (var (n, m) in bau)
            {
                var t = b.T(n); int cx = (int)(m.m03 / 20), cz = (int)(m.m23 / 20); bool selbst = !t.schatten && n.Contains("Netz");
                for (int s = 0; s < t.mesh.subMeshCount; s++) { var k = (cx, cz, t.stoffe[s], selbst); if (!g.TryGetValue(k, out var l)) g[k] = l = new(); l.Add(new CombineInstance { mesh = t.mesh, subMeshIndex = s, transform = m }); }
                if (t.schatten) { var k = ((int)(m.m03 / 8), (int)(m.m23 / 8)); if (!wurf.TryGetValue(k, out var l)) wurf[k] = l = new(); l.Add(new CombineInstance { mesh = t.schatten, transform = m }); }
            }
            foreach (var (k, l) in g) Netz("Halle " + k.Item3.name, l, k.Item3, k.Item4 ? ShadowCastingMode.On : ShadowCastingMode.Off); foreach (var l in wurf.Values) Netz("Schattenwurf", l, b.truemmer, ShadowCastingMode.ShadowsOnly);
            void Netz(string name, List<CombineInstance> l, Material stoff, ShadowCastingMode wie)
            {
                var me = new Mesh { name = "Halle", indexFormat = IndexFormat.UInt32 }; me.CombineMeshes(l.ToArray(), true, true); me.UploadMeshData(true);
                var o = new GameObject(name); o.transform.SetParent(transform, false); o.AddComponent<MeshFilter>().sharedMesh = me; var r = o.AddComponent<MeshRenderer>(); r.sharedMaterial = stoff; r.shadowCastingMode = wie; netze.Add(me);
            }
            bau.Clear();
        }
        readonly List<Mesh> netze = new();
        void OnDestroy() { WieseWeg(); if (schnee) Destroy(schnee); foreach (var m in netze) Destroy(m); if (karte) Destroy(karte); }

        bool[] gesehen; Color32[] pixel;
        void Karte() { gesehen = new bool[N * N]; pixel = new Color32[N * N]; karte = new Texture2D(N, N, TextureFormat.RGBA32, false) { filterMode = FilterMode.Bilinear, wrapMode = TextureWrapMode.Clamp }; Decke(start); }
        public void Decke(Vector3 p)
        {
            int cx = (int)(p.x / 2), cy = (int)(p.z / 2); const int R = 8; bool neu = false;
            for (int y = Mathf.Max(0, cy - R); y <= Mathf.Min(N - 1, cy + R); y++) for (int x = Mathf.Max(0, cx - R); x <= Mathf.Min(N - 1, cx + R); x++)
                if (!gesehen[y * N + x] && boden[x, y] && (x - cx) * (x - cx) + (y - cy) * (y - cy) <= R * R) { gesehen[y * N + x] = neu = true; bool rand = !B(x + 1, y) || !B(x - 1, y) || !B(x, y + 1) || !B(x, y - 1); pixel[y * N + x] = rand ? new Color32(214, 196, 150, 235) : new Color32(120, 112, 98, 130); }
            if (neu) { karte.SetPixels32(pixel); karte.Apply(false); }
        }

        void Update()
        {
            float t = Time.time; var s = Spiel.I && Spiel.I.spieler ? Spiel.I.spieler.transform.position : start;
            foreach (var l in lichter)
            {
                bool nah = (l.p - s).sqrMagnitude < 34 * 34; if (l.licht.enabled != nah) l.licht.enabled = nah;
                if (nah) l.licht.intensity = l.grund * (1 + .16f * (Mathf.PerlinNoise(t * 5 + l.phase, l.phase) - .5f) * 2) * Spiel.LichtFaktor;
            }
        }
        public Raum RaumBei(Vector3 p) { var c = new Vector2Int((int)(p.x / 2), (int)(p.z / 2)); return raeume.Find(r => r.r.Contains(c)); }
        public Vector3 FreierOrt(Raum r, float rand = 1.5f)
        {
            for (int i = 0; i < 60; i++) { var p = new Vector3(UnityEngine.Random.Range(r.r.xMin * 2 + rand, r.r.xMax * 2 - rand), 0, UnityEngine.Random.Range(r.r.yMin * 2 + rand, r.r.yMax * 2 - rand)); if (gitter.Frei(p) && gitter.Schiebe(p, .5f) == p) return p; }
            return r.Mitte + Vector3.back * 2;
        }
    }
}
