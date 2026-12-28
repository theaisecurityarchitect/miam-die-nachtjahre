using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Die Halle der Spiegel: Kristalle, die nachmachen, was man vor ihnen wirkt, drei Banner mit denen, die noch leben, und das Wasser, das jeden Schritt verrät.
    public class NachtSpiegel : Nachtwerk
    {
        public enum Was { Bruch, Erwacht, Heraus, Da, Gerettet, Traegt, Gesicht, Glueht, Drei, DreiEnde, Matt } public static new NachtSpiegel I => Nachtwerk.I as NachtSpiegel;
        public class Kristall { public int nr; public Hallen.Kristallort o; public bool heil = true; public GameObject bild; public Gegner leib; public float ruhe; public Vector3 Vorn => Quaternion.Euler(0, o.gier, 0) * Vector3.back; }
        public readonly List<Kristall> kristalle = new(); readonly Dictionary<int, (int wer, int el)> heraus = new(); readonly int[] da = { 4, 4, 4 }; readonly List<Ueberlebender>[] leute = { new(), new(), new() }; readonly float[] ziehT = { 18, 18, 18 }; readonly HashSet<int> traegt = new(); readonly Dictionary<int, GameObject> last = new();
        public const float Weite = 8, Ruhe = 6, Verzug = 1.2f; const int Hoechstens = 3; public int Gerettet { get; private set; } public int Gesicht { get; private set; } = -1; public Ueberlebender Halter { get; private set; } bool gezogen, geweckt, ruft; string hausGesagt; static readonly Color Eis = new(.55f, .78f, 1f);
        static string[] Els => _els ??= Daten.I.elemente.Select(e => e.id).ToArray(); static string[] _els; public static readonly string[] Zahl = { "Niemand", "Einer", "Zwei", "Drei", "Vier", "Fünf", "Sechs", "Sieben", "Acht", "Neun", "Zehn", "Elf", "Zwölf" };

        protected override void Baue()
        {
            Vergiss(); foreach (var o in h.kristalle) { var k = new Kristall { nr = kristalle.Count, o = o }; kristalle.Add(k); Bild(k); if (!Netz.Gast && !o.arena) k.leib = Gegner.SetzeKristall(o.p, o.raum, k.nr, 1); }
            if (Netz.Gast) return; for (int b = 0; b < 3 && b + 1 < h.schreine.Count; b++) for (int i = 0; i < 4; i++) { var s = h.schreine[b + 1].transform.position; var p = G.Schiebe(s + Quaternion.Euler(0, 50 + i * 80, 0) * Vector3.back * 2.7f, .5f); leute[b].Add(Ueberlebender.Stelle(this, h, p, s, (b + (i == 3 ? 1 : 0)) % 2 == 0 ? "HeerNarendur" : "HeerSornion")); }
        }
        protected override bool Bleibt(int was) => (Was)was is Was.Bruch or Was.Da or Was.Gerettet or Was.Traegt or Was.Gesicht or Was.Matt;
        public void Sage(Was w, int nr = 0, Vector3 p = default, float x = 0) => Sage((int)w, nr, p, x);
        void Bild(Kristall k) { if (k.bild) Destroy(k.bild); k.bild = Bestand.Stelle(h.Stueckname(k.heil ? "Spiegel" : "SpiegelBruch"), k.o.p, k.o.gier, h.transform); }
        public Vector3 OrtVon(int nr) => kristalle[nr].o.p; public int Naechster(Vector3 p, Func<Kristall, bool> ok) { int n = -1; float b = 9999; foreach (var k in kristalle) { if (!ok(k)) continue; float d = (k.o.p - p).sqrMagnitude; if (d < b) { b = d; n = k.nr; } } return n; }

        // ------------------------------------------------------------ Was geschieht
        protected override void Geschieht(int was, int nr, Vector3 p, float x, bool sofort)
        {
            switch ((Was)was)
            {
                case Was.Bruch: { if (nr >= kristalle.Count) break; var k = kristalle[nr]; bool heil = x > .5f; if (k.heil == heil) break; k.heil = heil; Bild(k); if (sofort || heil) break; Gegner.Scherben(k.o.p + Vector3.up * 1.4f, 26); Wirkung.Zeichne(Zeichen.Welle, k.o.p, 3, Eis, .6f); Ton.Spiele("KristallBruch", k.o.p); Spiel.I.Wackle(.25f); break; }
                case Was.Erwacht: { var k = kristalle[nr]; Ton.Spiele("KristallWach", k.o.p); Wirkung.Zeichne(Zeichen.Siegel, k.o.p + k.Vorn * 1.4f, 1.3f, Farbe((int)x) * 1.6f, Verzug); Wirkung.Licht(k.o.p + k.Vorn + Vector3.up * 1.5f, Farbe((int)x), 40, 8, Verzug + .3f); if (!geweckt) { geweckt = true; Spiel.I.ui.Hinweis("Der Kristall macht dir nach, was du wirkst. Zerschlag ihn, dann hört es auf"); } break; }
                case Was.Heraus: heraus[nr] = ((int)x / 16, (int)x % 16); Wirkung.Rauch(p + Vector3.up, new Color(.30f, .42f, .56f, .5f), 6, .4f, 1.3f, .8f); Wirkung.Zeichne(Zeichen.Welle, p, 1.8f, Eis * .9f, .7f); break;
                case Was.Da: { da[nr] = (int)x; if (sofort || p == default) break; Wirkung.Glut(p + Vector3.up * .9f, Eis, 26, .4f, .5f, .9f, 1.6f); Wirkung.Zeichne(Zeichen.Welle, p, 1.8f, Eis, .9f); Ton.Spiele("KristallWach", p, .8f); string wo = nr switch { 0 => "ersten", 1 => "zweiten", _ => "dritten" }; if (x < .5f) Spiel.I.ui.Hinweis($"Am {wo} Banner singt niemand mehr"); else { Spiel.I.ui.Hinweis(gezogen ? $"Am {wo} Banner fehlt wieder einer" : "Das Glas nimmt einen von ihnen. Stell das Licht ans Banner"); gezogen = true; } break; }
                case Was.Gerettet: { int neu = (int)x - Gerettet; Gerettet = (int)x; Spiel.I.held.Merke("gerettet_" + Gerettet); if (!sofort && neu > 0) Spiel.I.ui.Zahl(Spiel.I.spieler.Brust + Vector3.up, neu == 1 ? "einer geht mit" : Zahl[neu].ToLower() + " gehen mit", new Color(1f, .90f, .62f), true); break; }
                case Was.Traegt: if (x > .5f) { traegt.Add(nr); Aufladen(nr); } else { traegt.Remove(nr); if (last.Remove(nr, out var l) && l) Destroy(l); } break;
                case Was.Gesicht: Gesicht = nr; if (Spiegelkoenigin.Da) Spiegelkoenigin.Da.Trage(nr); break;
                case Was.Glueht: { var k = kristalle[nr]; Ton.Spiele("KristallWach", k.o.p); Wirkung.Licht(k.o.p + k.Vorn * 1.2f + Vector3.up * 1.6f, Farbe((int)x) * 1.2f, 95, 12, 1.4f); Wirkung.Zeichne(Zeichen.Strahl, k.o.p, 1.1f, Farbe((int)x) * 1.6f, 1.2f, 0, 0, 4); break; }
                case Was.Drei: if (Spiegelkoenigin.Da) Spiegelkoenigin.Da.Truge(nr, p, x); break; case Was.DreiEnde: if (Spiegelkoenigin.Da) Spiegelkoenigin.Da.TrugEnde(true); break; case Was.Matt: if (Spiegelkoenigin.Da) Spiegelkoenigin.Da.Ermatte(sofort); break;
            }
        }
        static Color Farbe(int el) => Daten.I.ElementFarbe(Els[Mathf.Clamp(el, 0, Els.Length - 1)]); public static int Nummer(string el) => Mathf.Max(0, Array.IndexOf(Els, el));
        /// Wer da eben aus dem nächsten Kristall tritt: Vorbild und Element.
        public (Kaempe, string) WerTritt(Vector3 p) { int n = Naechster(p, k => heraus.ContainsKey(k.nr)); if (n < 0) return (Kaempe.Naechster(p), null); var (w, e) = heraus[n]; var wer = Wer(w); return (wer ? wer : Spiel.I.spieler, Els[Mathf.Clamp(e, 0, Els.Length - 1)]); }

        // ------------------------------------------------------------ Das Spiegelbild
        float gesagtT;
        public override void Gewirkt(Faehigkeit f)
        {
            if (f.nebenbei || f.IstGrund || Time.time < gesagtT) return; var p = Spiel.I.spieler.transform.position; int n = Naechster(p, k => k.heil && !k.o.arena); if (n < 0 || (OrtVon(n) - p).sqrMagnitude > Weite * Weite) return; gesagtT = Time.time + .25f; int form = Mathf.Max(0, Umriss.Form(f.art)); Wuensche((int)Was.Heraus, form + 4 * Nummer(string.IsNullOrEmpty(f.element) ? Spiel.I.held.Klasse.element : f.element));
        }
        public override void Bitte(byte von, int was, int nr)
        {
            if ((Was)was != Was.Heraus) return; var wer = Wer(von); if (!wer || wer.tot) return; using var _ = Funk.In(Funk.Kreis.Welt); int form = nr % 4, el = nr / 4; var p = wer.transform.position; foreach (var g in Gegner.Alle) if (!g.tot && g.d.verhalten == "spiegel" && g.vorbild == wer && (OrtVon(g.kristall) - p).sqrMagnitude < Weite * Weite) g.form = form;
            int n = Naechster(p, k => k.heil && !k.o.arena); if (n < 0 || (OrtVon(n) - p).sqrMagnitude > Weite * Weite) return; var kr = kristalle[n]; if (Time.time < kr.ruhe || Bilder(null) >= Hoechstens || Bilder(kr.o.raum) >= Kaempe.Alle.Count + 1) return; kr.ruhe = Time.time + Ruhe; Sage(Was.Erwacht, n, default, el);
            Spiel.I.Spaeter(Verzug, () =>
            {
                if (!this || !kr.heil || Kaempe.AlleTot) return; var o = G.Schiebe(kr.o.p + kr.Vorn * 1.8f, .5f); Sage(Was.Heraus, kr.nr, o, von * 16 + el); var g = Gegner.Setze(Daten.I.Gegner("spiegelbild"), o, kr.o.raum); g.kristall = kr.nr; g.form = form; g.vorbild = wer; g.Wecke(); Spiel.I.Gegnerzahl++;
            });
        }
        static int Bilder(Raum r) { int n = 0; foreach (var g in Gegner.Alle) if (!g.tot && g.d.verhalten == "spiegel" && (r == null || g.raum == r)) n++; return n; }
        /// Ein Kristall bricht. Was aus ihm kam, hört auf. Nur beim Wirt.
        public void Zerbrich(int nr) { if (nr < 0) return; using var _ = Funk.In(Funk.Kreis.Welt); Sage(Was.Bruch, nr); foreach (var g in Gegner.Alle.ToArray()) if (!g.tot && g.d.verhalten == "spiegel" && g.kristall == nr) g.Treffe(new Schlag { schaden = 1e7f, von = Kaempe.Naechster(g.transform.position) }); }

        // ------------------------------------------------------------ Die Banner
        public override void Brennt(Schrein s)
        {
            int b = h.schreine.IndexOf(s) - 1; if (b is < 0 or > 2) return; if (hausGesagt == null && da[b] > 0 && Spiel.I.held.haus is "narendur" or "sornion" && hausGesagt == null) { hausGesagt = Spiel.I.held.haus; Spiel.I.Spaeter(8.5f, () => { using var _aus = Funk.In(Funk.Kreis.Aus); if (this) Hausgruss(); }); }
            if (Netz.Gast) return; var l = leute[b]; if (l.Count == 0) return; if (Spiel.I.Flammen >= 2 && !Spiel.I.held.Entschieden("banner") && !Halter) { Halter = l[^1]; l.RemoveAt(l.Count - 1); } foreach (var u in l) u.Folge(); if (l.Count > 0) Sage(Was.Gerettet, 0, default, Gerettet + l.Count); l.Clear();
        }
        void Hausgruss()
        {
            if (Spiel.I.held.haus == "narendur") Spiel.I.ui.Lies("Stimme Banner1", "„Nárendur“, sagt einer und zeigt auf dein Zeichen, als müsste er es den anderen beweisen. „Wir dachten, oben ist keiner mehr von uns. Wir waren ein ganzes Heer. Wir haben so laut gesungen, dass wir nicht gehört haben, wer mitsingt.“");
            else Spiel.I.ui.Lies("Stimme Banner2", "„Sornion“, sagt eine, bevor du den Mund aufmachst. Sie kennt das Zeichen. „Dann bist du echt“, sagt sie. „Die anderen, die so aussahen wie wir, haben unser Haus nie richtig ausgesprochen.“");
        }
        public void NimmHalter() { if (Halter) Destroy(Halter.gameObject); Halter = null; }
        /// Der mit dem Banner kommt doch noch mit.
        public void Folgt(Vector3 p, string gestalt) { Ueberlebender.Stelle(this, h, p, p + Vector3.back, gestalt).Folge(); Sage(Was.Gerettet, 0, default, Gerettet + 1); }
        public void Trage() => Sage(Was.Traegt, Netz.Nr, default, 1); public override float Last => traegt.Contains(Netz.Nr) ? .9f : 1;
        void Aufladen(int nr) { var k = Wer(nr); if (!k || !k.figur) { last[nr] = null; return; } var o = Bestand.Stelle(h.Stueckname("BannerNarendur"), Vector3.zero, 0, k.figur.transform, .82f); o.transform.localPosition = new Vector3(.10f, .35f, -.30f); o.transform.localRotation = Quaternion.Euler(-14, 180, 8); foreach (var t in k.figur.GetComponentsInChildren<Transform>()) if (t.name == "spine_03") { o.transform.SetParent(t, true); break; } last[nr] = o; }
        /// Solange der Raum wach ist und kein Licht am Banner steht, nimmt das Glas einen nach dem anderen.
        void Zieht(float dt)
        {
            for (int b = 0; b < 3 && b + 1 < h.schreine.Count; b++)
            {
                var s = h.schreine[b + 1]; if (s.brennt || s.Laedt || leute[b].Count == 0) continue; var r = h.RaumBei(s.transform.position); if (!Gegner.Alle.Exists(g => g.raum == r && g.wach && !g.tot && !g.Nebensache) && !Kaempe.Alle.Exists(k => !k.tot && h.RaumBei(k.transform.position) == r)) continue; if ((ziehT[b] -= dt) > 0) continue;
                ziehT[b] = 12; var u = leute[b][^1]; leute[b].RemoveAt(leute[b].Count - 1); Sage(Was.Da, b, u.transform.position, leute[b].Count); Destroy(u.gameObject);
            }
        }
        /// Wo der Held entlangging. Wer mitkommt, geht denselben Weg.
        public readonly List<Vector3> spur = new(); public int spurAb;

        // ------------------------------------------------------------ Endkampf
        public override void Kampfbeginn()
        {
            foreach (int nr in traegt.ToArray()) Sage(Was.Traegt, nr); Sage(Was.Gesicht, Netz.Nr); foreach (var k in kristalle) { if (!k.o.arena) continue; if (k.leib) Destroy(k.leib.gameObject); if (!k.heil) Sage(Was.Bruch, k.nr, default, 1); k.leib = Gegner.SetzeKristall(k.o.p, k.o.raum, k.nr, 2); }
        }

        // ------------------------------------------------------------ Takt
        readonly Dictionary<Component, Vector3> tritt = new(); Figur schau; Kristall schauIn; float schauT;
        void Welle(Component c, Vector3 p, float stueck, float r, float stark) { if (tritt.TryGetValue(c, out var v)) { var z = p - v; z.y = 0; if (z.sqrMagnitude < stueck * stueck) return; } tritt[c] = p; Wirkung.Zeichne(Zeichen.Welle, p, r, new Color(.42f, .60f, .78f) * stark, 1.2f); }
        public override void Takt(float dt, Vector3 held)
        {
            foreach (var k in Kaempe.Alle) Welle(k, k.transform.position, 1.05f, 1.5f, 1.1f); foreach (var g in Gegner.Alle) if (g.wach && !g.tot && !g.Nebensache && g.Sichtbar && (g.transform.position - held).sqrMagnitude < 170) { Welle(g, g.transform.position, 1.5f, .9f + g.radius * .6f, .7f); if (!ruft && g.d.id == "fadenruferin") { ruft = true; Spiel.I.ui.Hinweis("Jemand ruft dich, mit einer Stimme, die du suchst. Es ist niemand, den du kennst"); } }
            if (tritt.Count > 90) foreach (var c in tritt.Keys.Where(c => !c).ToArray()) tritt.Remove(c); foreach (int nr in traegt) if (!last.TryGetValue(nr, out var b) || !b) { Aufladen(nr); break; }
            Schaue(dt, held); if (Random.value < dt * 3) { var q = Random.insideUnitCircle * 9; Wirkung.Glut(held + new Vector3(q.x, Random.Range(.3f, 3f), q.y), new Color(.55f, .74f, 1f), 1, .1f, .05f, 2.6f, -.1f); }
            if (Netz.Gast) return; using var _ = Funk.In(Funk.Kreis.Welt); if (!Kaempe.AlleTot) Zieht(dt); if (spur.Count == 0 || (spur[^1] - held).sqrMagnitude > .8f) { spur.Add(held); if (spur.Count > 160) { spur.RemoveRange(0, 60); spurAb += 60; } }
        }
        /// Im nächsten heilen Kristall steht der eigene Umriss. Er macht nicht immer, was man selbst macht.
        void Schaue(float dt, Vector3 p)
        {
            int n = Naechster(p, k => k.heil); var k = n < 0 || (OrtVon(n) - p).sqrMagnitude > 90 ? null : kristalle[n]; if (k == null) { if (schau) schau.gameObject.SetActive(false); schauIn = null; return; }
            if (!schau) { schau = Umriss.Zieh(null, h.transform, Eis * .8f, 1.3f); schau.transform.localScale = Vector3.one * .92f; } if (schauIn != k) { schauIn = k; schau.gameObject.SetActive(true); schau.transform.position = k.o.p + k.Vorn * .05f + Vector3.up * .12f; schau.Lauf("Stehen"); schauT = 2; }
            var r = p - k.o.p; r.y = 0; float w = Mathf.Clamp(Vector3.SignedAngle(k.Vorn, r, Vector3.up), -50, 50); schau.transform.rotation = Quaternion.Slerp(schau.transform.rotation, Quaternion.LookRotation(Quaternion.Euler(0, w, 0) * k.Vorn), dt * 5); if ((schauT -= dt) > 0) return; bool eigen = Random.value < .4f; schauT = eigen ? Random.Range(1.6f, 2.6f) : .5f; schau.Lauf(eigen ? Random.value < .5f ? "Lauern" : "Bereit" : "Stehen", 1, .4f);
        }

        /// Mondkaltes Licht von oben, damit die Kanten der Kristalle stehen, dazu die Klinge und was das Wasser davon zurückgibt.
        public static void Licht()
        {
            float hell = Grafik.Aufhellen ? 1.6f : 1, weit = Grafik.Aufhellen ? 1.3f : 1; RenderSettings.ambientSkyColor = new Color(.065f, .11f, .19f) * hell; RenderSettings.ambientEquatorColor = new Color(.06f, .09f, .15f) * hell; RenderSettings.ambientGroundColor = new Color(.04f, .07f, .12f) * hell; RenderSettings.fogColor = Spiel.I.kamera.backgroundColor = new Color(.008f, .017f, .036f); RenderSettings.fogStartDistance = 13 * weit; RenderSettings.fogEndDistance = 36 * weit;
            var m = Spiel.I.mond; m.color = new Color(.46f, .68f, 1f); m.intensity = .9f * hell; m.transform.rotation = Quaternion.Euler(58, 20, 0); Spiel.Klingenlicht = new Color(.74f, .87f, 1f);
        }
    }

    /// Einer aus dem Heer, das hier hinabging. Niemand greift ihn an, aber das Glas nimmt ihn. Steht Licht am Banner, geht er mit. Gerechnet wird er beim Wirt.
    public class Ueberlebender : MonoBehaviour
    {
        NachtSpiegel w; Hallen h; Figur figur; public string Gestalt { get; private set; } bool folgt; int schritt; List<Vector3> weg; float suchT; static int reihe; int nr;
        public static Ueberlebender Stelle(NachtSpiegel w, Hallen h, Vector3 p, Vector3 hin, string gestalt)
        {
            var o = new GameObject("Überlebender"); o.transform.SetParent(h.transform, false); o.transform.position = p; hin -= p; hin.y = 0; o.transform.rotation = Quaternion.LookRotation(hin.sqrMagnitude > .01f ? -hin : Vector3.back); var u = o.AddComponent<Ueberlebender>(); u.w = w; u.h = h; u.Gestalt = gestalt; u.nr = reihe++; u.figur = Kleiderkammer.Zieh(gestalt, o.transform); if (u.figur.waffe) u.figur.waffe.SetActive(false); u.figur.Lauf(u.nr % 4 == 1 ? "Lauern" : "Stehen", .7f); Leib.An(o); return u;
        }
        public void Folge() { folgt = true; schritt = w.spurAb + w.spur.Count - 1; nr = zahl++; } static int zahl;
        void Update()
        {
            float dt = Time.deltaTime; if (!folgt || dt <= 0 || Spiel.I.Pausiert) return; using var _ = Funk.In(Funk.Kreis.Welt); var p = transform.position; bool kampf = Spiel.I.Endkampf; int ende = w.spurAb + w.spur.Count - 1, halt = ende - 3 - nr % 12 * 2; Vector3 ziel;
            if (kampf) ziel = h.Vortor + h.Torseite * ((nr % 4 - 1.5f) * 1.1f); else { schritt = Mathf.Max(schritt, w.spurAb); while (schritt < halt && (Punkt(schritt) - p).sqrMagnitude < .5f) schritt++; if (schritt >= halt && (Punkt(ende) - p).sqrMagnitude < 30) { figur.Lauf("Stehen"); return; } ziel = Punkt(Mathf.Min(schritt, ende)); }
            var z = ziel - p; z.y = 0; if (z.sqrMagnitude < .5f) { figur.Lauf("Stehen"); if (!kampf && schritt < ende) schritt++; return; }
            Vector3 r; if (h.gitter.Bahn(p, ziel, .3f)) { r = z.normalized; weg = null; } else { if (weg == null || weg.Count == 0 || (suchT -= dt) <= 0) { weg = h.gitter.Weg(p, h.gitter.Schiebe(ziel, .35f), .3f); suchT = 2; } while (weg != null && weg.Count > 0) { var q = weg[0] - p; q.y = 0; if (q.sqrMagnitude > .1f) break; weg.RemoveAt(0); } if (weg == null || weg.Count == 0) { figur.Lauf("Stehen"); return; } r = weg[0] - p; r.y = 0; r.Normalize(); }
            float tempo = ende - schritt > 24 || (Punkt(ende) - p).sqrMagnitude > 900 ? 8.5f : ende - schritt > 12 ? 6 : 3.6f; transform.position = h.gitter.Bewege(p, r * tempo * dt, .3f); transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(r), dt * 8); figur.Lauf(tempo > 5 ? "Rennen" : "Gehen", tempo > 5 ? tempo / 6f : 1.5f);
        }
        Vector3 Punkt(int i) => w.spur.Count == 0 ? transform.position : w.spur[Mathf.Clamp(i - w.spurAb, 0, w.spur.Count - 1)];
    }
}
