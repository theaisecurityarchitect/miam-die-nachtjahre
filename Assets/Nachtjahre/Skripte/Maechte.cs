using System.Collections.Generic;
using UnityEngine;

namespace Nachtjahre
{
    /// Besondere Kräfte aus Ausrüstung. Spieler.cs ruft diese Stellen auf, hier steht, was geschieht.
    ///
    /// Gegen Endlosschleifen gilt: Schaden aus Mächten geht über Schlage() direkt an den Feind und nie durch Spieler.Triff,
    /// löst also Vor() und Nach() nicht aus. Geschosse aus Mächten tragen eine Kennung mit "macht_" und werden in Vor() und Nach() übergangen.
    /// Nur der Tod eines Feindes darf neue Wirkung auslösen, und jeder Feind stirbt einmal.
    ///
    /// Jede Regel steht als Aufruf von Hat mit ihrem Namen genau hier; daten_beute.py prüft, dass Daten und Code dieselben Regeln kennen.
    [Unity.Scripting.LifecycleManagement.AutoStaticsCleanup] public static partial class Maechte
    {
        /// Zeitweiliger Zuschlag auf einen Wert des Helden, mit Stapeln.
        class Zuschlag { public string id, wert; public float zahl, t; public int stapel; }
        /// Was sich die Mächte über den laufenden Helden merken.
        class Stand
        {
            public Spieler s; public Werte w; public readonly List<Zuschlag> zu = new();
            public int treffer, faust, hieb, zauber, blitz, hammer, erlitten, schnitt, esse, knoten, sehne, glas, letzteGlut, letzteFlaschen; public string letzte = "";
            public float bereit, ladung, ladungT, laufweg, gestaut, still, takt, tuchT, tuch, tuchPause, schuppe, kette, entfesselt, woge, spur, flut, nebelpause, letzteWaage; public Vector3 ort;
            public readonly float[] elemente = new float[8]; public readonly Dictionary<Gegner, int> dornen = new(), jagd = new(); public Gegner geschnitten;
        }
        static Stand stand;
        static Stand Von(Spieler s) { if (stand == null || stand.s != s) { stand = new Stand { s = s, w = s.w, letzteGlut = s.held.glut, letzteFlaschen = s.flaschen, letzteWaage = s.waage, ort = s.transform.position, takt = .5f }; for (int i = 0; i < stand.elemente.Length; i++) stand.elemente[i] = -99; } return stand; }

        static bool Hat(Spieler s, string regel, out float z) { z = s.held.Macht(regel); return z != 0; }
        /// Treffer aus Mächten und aus dem Erbe des Hauses lösen nichts aus.
        static bool Eigen(Faehigkeit f) => f == null || f.nebenbei || string.IsNullOrEmpty(f.id) || f.id.StartsWith("macht_");
        static Color Farbe(string el) => Daten.I.ElementFarbe(el);
        static float Abstand(Component a, Component b) { var d = a.transform.position - b.transform.position; d.y = 0; return d.magnitude; }
        static bool Gross(Gegner g) => g.anfuehrer || g is Endgegner;
        static bool Handelnd(Faehigkeit f) => !f.IstGrund;

        // ------------------------------------------------------------ Bausteine
        static void Schlage(Spieler s, Gegner g, float mal, string el, float zustand, Vector3 stoss = default)
        {
            if (!g || g.tot || g.friedlich) return; float ist = g.Treffe(new Schlag { schaden = s.Grundschaden * mal * (1 + s.w["schaden"] + s.w[el]), element = el, von = s, stoss = stoss, zustand = zustand }); if (ist <= 0) return;
            Spiel.I.ui.Zahl(g.Brust + Vector3.up * .5f, Mathf.RoundToInt(ist).ToString(), Farbe(el), false); Wirkung.Funken(g.Brust, Farbe(el) * 1.3f, 4, 4);
        }
        static void Umkreis(Spieler s, Vector3 p, float r, float mal, string el, float zustand, float stoss = 4)
        {
            r *= 1 + s.w["flaeche"]; Spieler.Welle(p, r, Farbe(el), el); foreach (var g in Gegner.In(p, r)) Schlage(s, g, mal, el, zustand, (g.transform.position - p).normalized * stoss);
        }
        // Verzögertes steht in eigenen Methoden, damit jede Verzögerung ihre eigenen Zahlen behält und die Aufrufer nichts anlegen.
        static void NachherUmkreis(Spieler s, float t, Vector3 p, float r, float mal, string el, float zustand) => Spiel.I.Spaeter(t, () => { if (s && !s.tot) Umkreis(s, p, r, mal, el, zustand); });
        static void NachherSchlag(Spieler s, float t, Gegner g, float mal, string el) => Spiel.I.Spaeter(t, () => { if (s && !s.tot) Schlage(s, g, mal, el, .3f); });
        static void NachherTrommel(Spieler s, float mal) => Spiel.I.Spaeter(.3f, () => { if (!s || s.tot) return; Umkreis(s, s.transform.position, 5, mal, "erde", 1.1f, 6); Ton.Spiele("Trommel", s.transform.position); Spiel.I.Wackle(.3f); });
        static void NachherWind(Spieler s, Vector3 r, float mal) => Spiel.I.Spaeter(.18f, () => { if (s && !s.tot) Geschoss.Wirf(s, s.transform.position + Vector3.up * 1.2f + r * .8f, r, Pfeil("wind", "sturm", mal, 99), Farbe("sturm")); });
        static void Zuschlagen(Stand z, string id, string wert, float zahl, float dauer, int hoechst = 1)
        {
            foreach (var x in z.zu) if (x.id == id) { x.t = dauer; if (x.stapel < hoechst) { x.stapel++; z.w[wert] += x.zahl; } return; }
            z.zu.Add(new Zuschlag { id = id, wert = wert, zahl = zahl, t = dauer, stapel = 1 }); z.w[wert] += zahl;
        }
        static void Loesche(Stand z, string id) { for (int i = z.zu.Count - 1; i >= 0; i--) if (z.zu[i].id == id) { z.w[z.zu[i].wert] -= z.zu[i].zahl * z.zu[i].stapel; z.zu.RemoveAt(i); } }
        /// Legt Schild auf, höchstens bis zu diesem Anteil des Lebens.
        static void Schild(Spieler s, float anteil, float dauer, float hoechst) { if (s.schildT <= 0) s.schild = 0; s.schild = Mathf.Max(s.schild, Mathf.Min(s.maxLeben * hoechst, s.schild + s.maxLeben * anteil)); s.schildT = Mathf.Max(s.schildT, dauer); }
        static void Siegel(Spieler s, Color c, float r = 1.6f) => Wirkung.Zeichne(Zeichen.Siegel, s.transform.position, r, c * 1.4f, .9f, 0, 0, 0, s.transform);
        static Faehigkeit Pfeil(string id, string el, float schaden, int durch, bool sucht = false) => new() { nebenbei = true, regeln = sucht ? new Regeln().Plus("sucht") : null, id = "macht_" + id, name = "", art = "geschoss", anim = "", text = "", element = el, wert = "", schaden = schaden, radius = .35f, reichweite = 13, tempo = 20, anzahl = 1, durch = durch, taste = 1 };

        // ------------------------------------------------------------ Vor dem Schaden: Faktor auf den Schaden. Alle Zuschläge zählen zusammen, nicht malgenommen.
        public static float Vor(Spieler s, Faehigkeit f, Gegner g, bool voll)
        {
            if (Eigen(f)) return 1; var z = Von(s); var w = s.w; float b = 0;
            if (g.brandT > 0) b += w["gegenBrand"]; if (g.frostT > 0) b += w["gegenFrost"]; if (g.fesselT > 0) b += w["gegenFessel"]; if (Gross(g)) b += w["gegenAnf"];
            if (z.ladungT > 0) b += z.ladung; if (!s.held.HatMacht) return 1 + b; float m;
            if (Hat(s, "lichtseite", out m) && s.waage > 0) b += m * Mathf.Clamp01(s.waage / 80);
            z.geschnitten = null; if (Hat(s, "schnittfaden", out m) && g.fesselT > 0) { b += m; z.geschnitten = g; }
            if (Hat(s, "fernblick", out m)) b += m * Mathf.Clamp01((Abstand(g, s) - 3) / 9);
            if (Hat(s, "rudel", out m)) { int n = 0; foreach (var x in Gegner.Alle) if (!x.tot && x.wach && !x.friedlich && Abstand(x, s) < 5) n++; b += m * Mathf.Min(n, 6); }
            if (Hat(s, "bresche", out m) && g.leben >= g.maxLeben) b += m;
            if (Hat(s, "neun_banner", out m)) { int n = 0; foreach (var t in z.elemente) if (Time.time - t < 6) n++; b += m * n; }
            if (Hat(s, "zins", out m)) b += m * Mathf.Min(s.held.glut / 100, 10);
            if (Hat(s, "nach_oben", out m)) b += m * (1 - Mathf.Clamp01(s.leben / s.maxLeben));
            if (Hat(s, "milchzahn", out m) && Gross(g)) { z.jagd.TryGetValue(g, out int n); b += m * Mathf.Min(n, 12) / 12f; }
            if (Hat(s, "erzader", out m)) b += m * Mathf.Min(Mathf.Floor(s.ruestung / 25), 12);
            if (Hat(s, "stilles_wasser", out m) && z.still >= 1) b += m;
            if (Hat(s, "satz_tarion", out m) && Gross(g)) b += .15f * m;
            if (Hat(s, "satz_valunas", out m) && s.leben < s.maxLeben * .4f) b += .15f * m;
            return 1 + b;
        }

        // ------------------------------------------------------------ Nach einem Treffer, der ankam
        public static void Nach(Spieler s, Faehigkeit f, Gegner g, float schaden, bool voll)
        {
            if (Spiel.I.quest) Spiel.I.quest.Treffer(f, g);
            if (Eigen(f)) return; var z = Von(s); if (f.element == "feuer" && s.w["brand"] > 0 && g.brandT > 0) g.brandS = Mathf.Max(g.brandS, schaden * .16f * (1 + s.w["brand"]));
            if (!s.held.HatMacht) return; float m; bool grund = f.taste == 0; var p = g.transform.position;
            for (int i = 0; i < Daten.I.elemente.Length && i < z.elemente.Length; i++) if (Daten.I.elemente[i].id == f.element) z.elemente[i] = Time.time;
            if (z.geschnitten == g) { g.fesselT = 0; z.geschnitten = null; Wirkung.Funken(g.Brust, Farbe("gewebe") * 2, 10, 6); }
            if (Hat(s, "schnittfaden", out m) && ++z.schnitt % 6 == 0) Binde(g);
            if (Hat(s, "schmiedefeuer", out m) && ++z.esse % 5 == 0) { g.brandT = Mathf.Max(g.brandT, 3); g.brandS = Mathf.Max(g.brandS, schaden * .16f * (1 + s.w["brand"])); }
            if (Hat(s, "schalensplitter", out m) && ++z.treffer % 6 == 0) { Umkreis(s, p, 3.2f, m, "eis", .6f); Wirkung.Splitter(p + Vector3.up, new Color(.5f, .75f, .85f), 14, 7); }
            if (Hat(s, "kettenglied", out m) && ++z.blitz % 5 == 0) Kettenblitz(s, g, m);
            if (Hat(s, "blutbanner", out m) && voll) { g.brandT = Mathf.Max(g.brandT, 3); g.brandS = Mathf.Max(g.brandS, schaden * m / 3); }
            if (Hat(s, "dornensaat", out m)) { z.dornen.TryGetValue(g, out int n); if (++n >= 5) { n = 0; Umkreis(s, p, 3, m, "dunkel", 1); } z.dornen[g] = n; }
            if (Hat(s, "milchzahn", out m) && Gross(g)) { z.jagd.TryGetValue(g, out int n); z.jagd[g] = n + 1; }
            if (Hat(s, "fausthieb", out m) && grund && ++z.faust % 3 == 0) { Umkreis(s, p, 2.8f, m, "erde", 1.1f); Spiel.I.Wackle(.18f); }
            if (Hat(s, "knoten", out m) && ++z.knoten % 6 == 0) { Binde(g); int n = 0; foreach (var x in Gegner.In(p, 5)) if (x != g && n++ < 2) Binde(x); }
            if (m != 0 && g.fesselT > 0) { float mal = schaden * m / Mathf.Max(1, s.Grundschaden * (1 + s.w["schaden"] + s.w["gewebe"])); foreach (var x in Gegner.In(p, 8)) if (x != g && x.fesselT > 0) Schlage(s, x, mal, "gewebe", 0); }
            if (Hat(s, "leere_hand", out m) && s.waage < -30) s.Heile(Mathf.Min(schaden * m, s.maxLeben * .04f), true);
            if (Hat(s, "echo", out m) && grund && Random.value < m) NachherSchlag(s, .14f, g, f.schaden, f.element);
            if (Hat(s, "frostbruch", out m) && voll && g.frostT > 0) { Umkreis(s, p, 3, m, "eis", .8f); Wirkung.Splitter(p + Vector3.up, new Color(.7f, .92f, 1), 18, 8); }
            if (Hat(s, "satz_sornion", out m) && voll) Zuschlagen(z, "sornion", "kritSchaden", .05f * m, 5, 8);
            if (Hat(s, "satz_tinwen", out m) && ++z.hammer % 7 == 0) { Umkreis(s, p, 3.6f, .9f * m, "licht", 1); Wirkung.Funken(p + Vector3.up, new Color(1, .85f, .5f) * 2, 24, 9); }
            if (Hat(s, "lichtklinge", out m) && grund) { Nachtwerk.Reisse(p, "licht"); Schlage(s, g, m, "licht", 0); }
            if (Hat(s, "faden_behalten", out m) && f.art == "geschoss" && !g.tot) Einholen(s, g, m);
            if (Hat(s, "letzter_name", out m) && !g.tot && !Gross(g) && g.leben < g.maxLeben * m) { Wirkung.Glut(g.Brust, new Color(.85f, .9f, 1), 12, .4f, .6f, .8f, 2.4f); g.Treffe(new Schlag { schaden = g.maxLeben * 40, element = "dunkel", von = s }); }
        }
        static void Binde(Gegner g) { g.fesselT = Mathf.Max(g.fesselT, Gross(g) ? .6f : 1.8f); Wirkung.Zeichne(Zeichen.Netz, g.transform.position, .9f + g.radius, Farbe("gewebe") * 1.2f, 1); }
        static void Kettenblitz(Spieler s, Gegner von, float mal)
        {
            int n = 0; var p = von.Brust; foreach (var g in Gegner.In(von.transform.position, 7)) { if (g == von || n >= 3) continue; n++; var q = g.Brust; for (int i = 1; i < 8; i++) Wirkung.Funken(Vector3.Lerp(p, q, i / 8f), Farbe("sturm") * 2, 1, .6f, .12f); Schlage(s, g, mal, "sturm", .8f); p = q; }
            if (n > 0) Wirkung.Licht(p, Farbe("sturm"), 20, 7, .2f);
        }

        // ------------------------------------------------------------ Eine Fähigkeit wurde gewirkt
        public static void Gewirkt(Spieler s, Faehigkeit f, Vector3 ort)
        {
            if (Spiel.I.quest && !Eigen(f)) Spiel.I.quest.Gewirkt(f, ort);
            if (Eigen(f)) return; var z = Von(s); if (Handelnd(f) && f.kosten > 0) s.kraft = Mathf.Min(s.maxKraft, s.kraft + f.kosten * Mathf.Min(.6f, s.w["sparsam"]));
            if (!s.held.HatMacht) return; float m;
            // Was sich vorher aufgeladen hat, gilt für diesen Angriff, solange er fliegt.
            if (Hat(s, "anlauf", out m) && z.laufweg > 1) { z.bereit += m * Mathf.Clamp01(z.laufweg / 12); z.laufweg = 0; } if (Hat(s, "aufgestaut", out m) && z.gestaut > 0) { z.bereit += Mathf.Min(m, z.gestaut * 3); z.gestaut = 0; }
            if (z.bereit > 0) { z.ladung = z.bereit; z.ladungT = .9f; z.bereit = 0; Wirkung.Funken(s.Brust, new Color(1, .85f, .5f) * 1.6f, 10, 5); }
            var blick = ort - s.transform.position; blick.y = 0; blick = blick.sqrMagnitude > .01f ? blick.normalized : s.blick;
            if (Hat(s, "windklinge", out m) && f.art == "hieb" && ++z.hieb % 3 == 0) NachherWind(s, blick, m);
            if (Hat(s, "beipfeil", out m) && f.art == "geschoss" && (Handelnd(f) || ++z.sehne % 3 == 0)) for (int i = -1; i < 2; i += 2) Geschoss.Wirf(s, s.transform.position + Vector3.up * 1.25f, Quaternion.Euler(0, 24 * i, 0) * blick, Pfeil("bei", f.element, m, 1, true), Farbe(f.element));
            if (!Handelnd(f)) return;
            if (Hat(s, "blutzoll", out m) && f.kosten > 0) { s.kraft = Mathf.Min(s.maxKraft, s.kraft + f.kosten); s.leben = Mathf.Max(1, s.leben - f.kosten * m); }
            if (Hat(s, "nachhall", out m) && f.taste < s.abkling.Length && f.abkling > 0 && Random.value < m) { s.abkling[f.taste] = 0; Siegel(s, Farbe("licht")); Spiel.I.ui.Zahl(s.Brust + Vector3.up, "Nachhall", Farbe("licht"), false); }
            if (Hat(s, "trommelschlag", out m) && ++z.zauber % 4 == 0) NachherTrommel(s, m);
            if (Hat(s, "drei_schatten", out m)) for (int i = -1; i < 2; i++) Geschoss.Wirf(s, s.transform.position + Vector3.up * 1.3f, Quaternion.Euler(0, 50 * i, 0) * blick, Pfeil("schatten", "dunkel", m, 0, true), Farbe("dunkel"));
            if (Hat(s, "tausendundeins", out m) && f.element == "feuer") Bodenbrand(s, s.transform.position + blick * Mathf.Min(Mathf.Max(2, f.reichweite), (ort - s.transform.position).magnitude), m);
            if (Hat(s, "blindes_glas", out m) && Spieler.Wiederholbar(f) && ++z.glas % 8 == 0) { Siegel(s, new Color(.75f, .85f, 1), 1.4f); Ton.Spiele("Schleier", s.transform.position, .5f); s.Wiederhole(f, ort, m, .35f); }
            if (Hat(s, "wechselspiel", out m)) { if (z.letzte == f.id) Loesche(z, "wechsel"); else Zuschlagen(z, "wechsel", "schaden", m, 6, 4); z.letzte = f.id; }
        }

        // ------------------------------------------------------------ Ein Feind fiel
        public static void Besiegt(Spieler s, Gegner g)
        {
            var z = Von(s); if (s.tot) return; float lt = s.w["lebenTod"]; if (lt > 0) s.Heile(lt, true); s.kraft = Mathf.Min(s.maxKraft, s.kraft + s.w["kraftTod"]); z.dornen.Remove(g); z.jagd.Remove(g); if (!s.held.HatMacht) return; float m; var p = g.transform.position;
            if (Hat(s, "schmiedefeuer", out m) && g.brandT > 0) NachherUmkreis(s, .12f, p, 3.4f, m, "feuer", 1);
            if (Hat(s, "geleit", out m)) { s.ausweichT = 0; Zuschlagen(z, "geleit", "lauf", m, 2); }
            if (Hat(s, "nachtgewebe", out m)) Schild(s, m, 8, m * 5);
            if (Hat(s, "satz_nolwen", out m)) for (int i = 0; i < s.abkling.Length; i++) s.abkling[i] = Mathf.Max(0, s.abkling[i] - .6f * m);
            if (Hat(s, "satz_almaron", out m) && s.ImGleichgewicht) { s.Heile(s.maxLeben * .03f * m, true); NachherUmkreis(s, .1f, p, 3, .6f * m, "licht", .8f); }
            if (Hat(s, "satz_taurendil", out m)) Zuschlagen(z, "vorhut", "schaden", .04f * m, 6, 6);
            if (Hat(s, "satz_tarion", out m) && Gross(g)) s.Heile(s.maxLeben * .25f * m);
        }

        // ------------------------------------------------------------ Der Held wurde getroffen. Das Leben ist schon abgezogen; was Widerstand, Block und Mächte abhalten, kommt hier zurück, bevor geprüft wird, ob er fällt.
        public const float HoechstWiderstand = .6f, HoechstBlock = .5f;
        public static string Widerstand(string el) => string.IsNullOrEmpty(el) ? "" : "wid" + char.ToUpperInvariant(el[0]) + el[1..];
        static float Abwehr(Spieler s, Stand z, string el)
        {
            var w = s.w; float m; if (Hat(s, "hueterschuppe", out m) && z.schuppe <= 0) { z.schuppe = m; Siegel(s, new Color(1, .75f, .35f)); Spiel.I.ui.Zahl(s.Brust, "Schuppe", new Color(1, .8f, .45f), false); return 0; }
            if (Hat(s, "satz_hisiel", out m) && s.ImGleichgewicht && Random.value < .12f * m) { Wirkung.Rauch(s.Brust, new Color(.6f, .7f, .8f, .4f), 5); Spiel.I.ui.Zahl(s.Brust, "Nebel", new Color(.75f, .85f, .95f), false); return 0; }
            float d = 1 - Mathf.Clamp((el == "" ? 0 : w[Widerstand(el)]) + w["widAlle"], -.5f, HoechstWiderstand);
            if (Random.value < Mathf.Min(HoechstBlock, w["block"])) { d *= .5f; Wirkung.Funken(s.Brust, new Color(1, .95f, .8f) * 1.6f, 8, 5); Spiel.I.ui.Zahl(s.Brust + Vector3.up * .3f, "Block", new Color(.9f, .92f, 1), false); }
            if (Hat(s, "stillstand", out m) && z.still >= 1) d *= 1 - m; if (Hat(s, "mitte", out m) && s.ImGleichgewicht) d *= 1 - m; if (z.flut > 0) d *= 1 - .2f; if (Hat(s, "satz_valunas", out m) && s.leben < s.maxLeben * .4f) d *= 1 - .25f * m; if (Hat(s, "letzte_tuer", out m) && s.leben < s.maxLeben * .35f) d *= 1 - m; return d;
        }
        public static void Getroffen(Spieler s, float schaden, Wesen von)
        {
            if (Spiel.I.quest) Spiel.I.quest.Getroffen();
            var z = Von(s); var g = von as Gegner; string el = g ? string.IsNullOrEmpty(g.d.element) ? "" : g.d.element : s.fesselT > 0 ? "gewebe" : "dunkel"; float ab = Abwehr(s, z, el), rest = schaden * ab; s.leben = Mathf.Min(s.maxLeben, s.leben + schaden - rest); if (s.leben <= 0) return;
            bool nah = g && !g.tot && Abstand(g, s) < g.radius + 4; float dorn = s.w["dornen"]; if (nah && dorn > 0) { float ist = g.Treffe(new Schlag { schaden = dorn * (1 + s.w["schaden"]), von = s }); if (ist > 0) Spiel.I.ui.Zahl(g.Brust + Vector3.up * .4f, Mathf.RoundToInt(ist).ToString(), new Color(.75f, .85f, .6f), false); }
            if (!s.held.HatMacht) return; float m;
            if (Hat(s, "aufgestaut", out m)) z.gestaut = Mathf.Min(1, z.gestaut + rest / s.maxLeben);
            if (Hat(s, "gebunden", out m) && nah && Random.value < m) { Wirkung.Zeichne(Zeichen.Netz, g.transform.position, 1.2f, Farbe("erde") * 1.4f, 1.2f); g.fesselT = Mathf.Max(g.fesselT, Gross(g) ? .5f : 1.6f); Schlage(s, g, .6f, "erde", .5f); }
            if (Hat(s, "satz_serewen", out m) && nah) { g.frostT = Mathf.Max(g.frostT, 3); g.fesselT = Mathf.Max(g.fesselT, Gross(g) ? .3f : 1); Schlage(s, g, .6f * m, "eis", .5f); }
            if (Hat(s, "satz_ondion", out m) && ++z.erlitten % 5 == 0) { Schild(s, .15f * m, 6, .3f); Siegel(s, Farbe("erde"), 2); }
        }

        // ------------------------------------------------------------ Ausgewichen
        public static void Ausgewichen(Spieler s, Vector3 ort)
        {
            if (Spiel.I.quest) Spiel.I.quest.Rolle();
            var z = Von(s); s.ausweichT /= 1 + s.w["ausweich"]; if (!s.held.HatMacht) return; float m;
            if (Hat(s, "verhangen", out m)) s.Verbirg(m);
            if (Hat(s, "wachwechsel", out m)) z.bereit = Mathf.Max(z.bereit, m);
            if (Hat(s, "gischt", out m)) Umkreis(s, ort, 3.2f, m, "eis", 1.5f);
            if (Hat(s, "satz_falmandil", out m)) { Umkreis(s, ort, 3.6f, 1.2f * m, "eis", .8f, 7); z.flut = 3; }
        }

        // ------------------------------------------------------------ Jeden Augenblick. Ohne Speicheranforderung, außer wenn wirklich etwas ausgelöst wird.
        public static void Takt(Spieler s, float dt)
        {
            var z = Von(s);
            // Neue Werte (Stufe, anderes Stück): laufende Zuschläge auf die frische Summe übertragen
            if (!ReferenceEquals(z.w, s.w)) { z.w = s.w; foreach (var x in z.zu) z.w[x.wert] += x.zahl * x.stapel; }
            for (int i = z.zu.Count - 1; i >= 0; i--) { var x = z.zu[i]; if ((x.t -= dt) <= 0) { z.w[x.wert] -= x.zahl * x.stapel; z.zu.RemoveAt(i); } }
            z.ladungT -= dt; z.flut -= dt; int glut = s.held.glut, flaschen = s.flaschen; float waage = s.waage; var p = s.transform.position; var weg = p - z.ort; weg.y = 0; z.ort = p;
            if (s.held.HatMacht) Kraefte(s, z, dt, glut > z.letzteGlut, flaschen < z.letzteFlaschen, Mathf.Abs(z.letzteWaage) > 40 && Mathf.Abs(waage) < .01f, z.letzteWaage * waage < 0, weg.magnitude);
            z.letzteGlut = glut; z.letzteFlaschen = flaschen; if (Mathf.Abs(waage) > .01f || Mathf.Abs(z.letzteWaage) > 40) z.letzteWaage = waage;
        }
        static void Kraefte(Spieler s, Stand z, float dt, bool glut, bool getrunken, bool gekippt, bool umgeschlagen, float weg)
        {
            float m; var p = s.transform.position; z.tuchPause -= dt; z.schuppe -= dt; z.kette -= dt; z.entfesselt -= dt; z.woge -= dt; z.takt -= dt; float anteil = s.leben / Mathf.Max(1, s.maxLeben);
            z.still = weg < .02f ? z.still + dt : 0; if (weg < 3) z.laufweg = Mathf.Min(12, z.laufweg + weg);
            if (Hat(s, "segeltuch", out m)) { if (anteil < .35f && z.tuchPause <= 0) { z.tuchPause = 45; z.tuchT = 5; z.tuch = s.maxLeben * m / 5; Siegel(s, new Color(1, 1, .95f), 2.2f); Ton.Spiele("Segen", p); } if (z.tuchT > 0) { z.tuchT -= dt; s.leben = Mathf.Min(s.maxLeben, s.leben + z.tuch * dt); } }
            if (Hat(s, "giftphiole", out m) && getrunken) { Umkreis(s, p, 5, m, "dunkel", 3); Wirkung.Rauch(p + Vector3.up * .6f, new Color(.4f, .15f, .55f, .5f), 12, 2.5f, 2, 1.6f); }
            if (Hat(s, "waage_drehen", out m) && umgeschlagen) { z.bereit = Mathf.Max(z.bereit, m); Siegel(s, Farbe(s.waage > 0 ? "licht" : "dunkel"), 1.2f); }
            if (Hat(s, "gluthunger", out m) && glut) Zuschlagen(z, "gluthunger", "schaden", m, 5);
            if (Hat(s, "satz_laurisse", out m) && glut) Schild(s, .04f * m, 8, .24f * m);
            if (gekippt && Spiel.I.ImKampf)
            {
                if (Hat(s, "kippkraft", out m)) { System.Array.Clear(s.abkling, 0, s.abkling.Length); Zuschlagen(z, "kippkraft", "schaden", m, 6); }
                if (Hat(s, "satz_uvanwe", out m)) { s.Heile(s.maxLeben * .2f * m); Schild(s, .2f * m, 5, .2f * m); }
            }
            if (Hat(s, "entfesselt", out m) && z.entfesselt <= 0 && (s.fesselT > .1f || s.frostT > .1f || s.wankT > .1f)) { z.entfesselt = 6; s.fesselT = s.frostT = s.wankT = 0; Umkreis(s, p, 3.6f, m, "sturm", 1, 7); }
            if (Hat(s, "satz_narendur", out m) && anteil < .5f && z.woge <= 0 && Spiel.I.ImKampf) { z.woge = 3; Umkreis(s, p, 5, 1.5f * m, "feuer", 1); }
            if (Hat(s, "dritte_kette", out m) && z.kette <= 0 && Spiel.I.ImKampf) { z.kette = Heran(s, m) ? 4 : .5f; }
            if (Hat(s, "glutspur", out m)) { z.spur += weg < 3 ? weg : 0; if (z.spur > 3) { z.spur = 0; Wirkung.Zeichne(Zeichen.Siegel, p, 1.8f, Farbe("feuer") * 1.2f, 1.2f); Wirkung.Glut(p + Vector3.up * .2f, Farbe("feuer"), 8, 1.2f, .7f, .8f, 1.2f); foreach (var g in Gegner.In(p, 2.2f)) Schlage(s, g, m, "feuer", 1); } }
            if (z.takt > 0) return; z.takt = .5f;
            if (Hat(s, "freier_blick", out m)) { bool frei = true; foreach (var g in Gegner.Alle) if (!g.tot && g.wach && !g.friedlich && Abstand(g, s) < 5) { frei = false; break; } if (frei) Zuschlagen(z, "freier_blick", "krit", m, .7f); else Loesche(z, "freier_blick"); }
            if (Hat(s, "grubenlicht", out m)) foreach (var g in Gegner.In(p, 4.5f)) Schlage(s, g, m * .5f, "feuer", .34f);
        }
        /// Zwei Sekunden Feuer am Boden, viermal Schaden.
        static void Bodenbrand(Spieler s, Vector3 p, float mal)
        {
            const float Rad = 2.4f; p.y = 0; Wirkung.Zeichne(Zeichen.Siegel, p, Rad, Farbe("feuer") * 1.3f, 2); for (int i = 1; i <= 4; i++) Spiel.I.Spaeter(i * .5f - .1f, () => { if (!s || s.tot) return; Wirkung.Glut(p + Vector3.up * .2f, Farbe("feuer"), 7, Rad * .7f, .6f, .8f, 1.4f); foreach (var g in Gegner.In(p, Rad)) Schlage(s, g, mal, "feuer", .3f); });
        }
        /// Zieht einen Getroffenen ein Stück heran, nie näher als drei Schritt.
        static void Einholen(Spieler s, Gegner g, float weit)
        {
            if (Gross(g) || g.schwere > 3 || Abstand(g, s) < 3.2f) return; Spiel.I.Jeden(.2f, dt => { if (!g || g.tot || !s) return; var d = s.transform.position - g.transform.position; d.y = 0; float v = Mathf.Min(weit / .2f * dt, d.magnitude - 3); if (v > 0) g.Schiebe(d.normalized * v); }); Wirkung.Band(s.Brust, g.Brust, .03f, Farbe("gewebe") * 1.4f, .18f);
        }
        /// Zieht den fernsten sichtbaren Feind heran. Große bleiben stehen.
        static bool Heran(Spieler s, float mal)
        {
            Gegner ziel = null; float weit = 3; var p = s.transform.position; foreach (var g in Gegner.Alle) { if (g.tot || g.friedlich || !g.wach || Gross(g) || g.schwere > 3) continue; float a = Abstand(g, s); if (a > weit && a < 10 && Spiel.I.hallen.gitter.Sicht(p, g.transform.position)) { weit = a; ziel = g; } }
            if (!ziel) return false; float rest = weit - 1.8f; Wirkung.Zeichne(Zeichen.Netz, ziel.transform.position, 1, Farbe("erde") * 1.4f, .5f);
            Spiel.I.Jeden(.25f, dt => { if (!ziel || ziel.tot || !s) return; var d = s.transform.position - ziel.transform.position; d.y = 0; float v = Mathf.Min(rest / .25f * dt, d.magnitude - 1.5f); if (v > 0) ziel.Schiebe(d.normalized * v); }); Schlage(s, ziel, mal, "erde", 1); return true;
        }
    }
}
