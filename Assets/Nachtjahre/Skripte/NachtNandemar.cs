using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Nandemar bei Nacht: drei Feuer mit einem Vorrat, Holz, das jemand tragen muss, und zuletzt der Ring aus tausend Feuern. Im alten Tempelhof vier Körbe.
    public class NachtNandemar : Nachtwerk
    {
        public enum Was { Vorrat, Aus, Korb, Holz, Traegt, Gabe, Angriff, Ring, Ende, Neumond, Lomacil } public static new NachtNandemar I => Nachtwerk.I as NachtNandemar;
        public class Feuer { public int nr; public Vector3 p; public Schrein s; public bool an, war; public float vorrat = 100, gesagt = 100, halt, zeigt = 1; public GameObject bild; public object kreis; public bool Brennt => s ? s.brennt : an; }
        /// 0 bis 2 die drei Feuer, 3 bis 6 die Körbe im Tempelhof
        public readonly List<Feuer> feuer = new(); readonly List<Holzstoss> stoesse = new(); readonly HashSet<int> traegt = new(); readonly Dictionary<int, GameObject> buendel = new(); readonly List<Holztraeger> leute = new();
        public bool Brennend { get; private set; } public bool Vorbei { get; private set; } public const float Lichtkreis = 5.6f, Schutzkreis = 3.2f; float wellenT = 38, gold, goldIst = -1, neumondT, neuIst, vollGesagt; int wellen; bool holzGesagt; readonly List<ParticleSystem> ringfeuer = new(); readonly HashSet<string> gerufen = new();
        static readonly Color Warm = new(1f, .66f, .36f);

        protected override void Baue()
        {
            Vergiss(); for (int i = 1; i < h.schreine.Count; i++) feuer.Add(new Feuer { nr = i - 1, s = h.schreine[i], p = h.schreine[i].transform.position }); foreach (var p in h.koerbe) feuer.Add(new Feuer { nr = feuer.Count, p = p }); for (int i = 0; i < h.holz.Count; i++) stoesse.Add(Holzstoss.Setze(h, h.holz[i], i));
        }
        protected override bool Bleibt(int was) => (Was)was is Was.Vorrat or Was.Korb or Was.Holz or Was.Traegt or Was.Ring or Was.Ende;
        void Sage(Was w, int nr = 0, float x = 0) => Sage((int)w, nr, default, x);
        /// Jede Begegnung nur einmal, auch wenn ein Feuer neu entzündet wird.
        public bool Einmal(string wer) => gerufen.Add(wer);

        // ------------------------------------------------------------ Was geschieht
        protected override void Geschieht(int was, int nr, Vector3 p, float x, bool sofort)
        {
            switch ((Was)was)
            {
                case Was.Vorrat: if (nr < feuer.Count) { feuer[nr].vorrat = feuer[nr].gesagt = x; feuer[nr].war = true; } break;
                case Was.Aus: Erlischt(feuer[nr]); break; case Was.Korb: Stelle_korb(feuer[nr], x > .5f, sofort); break;
                case Was.Holz: if (nr < stoesse.Count) stoesse[nr].Zeige((int)x); break; case Was.Traegt: Traegt_(nr, x > .5f, sofort); break;
                case Was.Gabe: { var f = feuer[nr]; Ton.Spiele("Glimmen", f.p); Wirkung.Glut(f.p + Vector3.up * .8f, Warm, 26, .7f, .9f, .9f, 2.6f); Spiel.I.ui.Zahl(f.p + Vector3.up * 2, "+" + Mathf.RoundToInt(x), new Color(1f, .82f, .5f), true); break; }
                case Was.Angriff: Ton.Spiele("Lauschen", feuer[nr].p); Angegriffen = nr; angriffT = 5; Spiel.I.ui.Hinweis(nr switch { 0 => "Etwas krabbelt auf das erste Feuer zu", 1 => "Etwas krabbelt auf das zweite Feuer zu", _ => "Etwas krabbelt auf das dritte Feuer zu" }); break;
                case Was.Ring: Ring(sofort); break; case Was.Ende: Vorbei = x > .5f; if (Vorbei && !sofort) { Ton.Spiele("DracheFeuer", h.becken); Spiel.I.Wackle(.6f); foreach (var f in feuer) if (!f.s) Wirkung.Glut(f.p + Vector3.up, Warm, 30, 1.2f, 1.6f, 1, 4); } break;
                case Was.Neumond: neumondT = x; break; case Was.Lomacil: Spiel.I.LomacilAufDerMauer(h.becken, x > .5f); break;
            }
        }
        public int Angegriffen { get; private set; } = -1; float angriffT, schwachT;
        public override void Brennt(Schrein s)
        {
            var f = feuer.Find(q => q.s == s); if (f == null) return; bool wieder = f.war; if (wieder) Ton.Spiele("FeuerEntfacht", f.p); f.war = true; f.vorrat = f.gesagt = 100; if (Netz.Gast) return; Sage(Was.Vorrat, f.nr, 100); wellenT = Mathf.Max(wellenT, 26); if (wieder) Spiel.I.Spaeter(5, () => { if (this && !Brennend && !Kaempe.AlleTot) Spiel.I.Hinterhalt(f.p); });
        }
        public override bool War(Schrein s) => feuer.Exists(f => f.s == s && f.war); public override void Vollbracht() { if (!Netz.Gast) Entfache(); }
        void Erlischt(Feuer f) { if (!f.s || !f.s.brennt) return; f.s.Erlischt(); f.vorrat = f.gesagt = 0; Ton.Spiele("FlammeAus", f.p); Spiel.I.ui.Titelkarte("Ein Feuer ist aus", "Die Nacht ist nicht verloren. Zünde es neu an"); }
        void Stelle_korb(Feuer f, bool an, bool sofort)
        {
            f.halt = 0; f.vorrat = 100; if (f.an == an) return; f.an = an; if (!an) { if (f.bild) Destroy(f.bild); Loesche(f); Ton.Spiele("FlammeAus", f.p, .8f); Wirkung.Rauch(f.p + Vector3.up * 1.2f, new Color(.12f, .12f, .16f, .7f), 12, .4f, 1.8f); Wirkung.Ende(f.kreis); f.kreis = null; return; }
            f.bild = new GameObject("Korbfeuer"); f.bild.transform.SetParent(transform, false); f.bild.transform.localPosition = f.p; Wirkung.Flamme(f.bild.transform, Vector3.up * (h.Hat("Feuerkorb") ? 1.62f : 1.15f), 1.25f); korblicht[f.nr] = h.Licht(f.p + Vector3.up * 2.5f, new Color(1f, .68f, .40f), 95, 12); f.kreis = Wirkung.Zeichne(Zeichen.Schein, f.p, Lichtkreis, Warm * .30f, 1, 0, 0, 0, null, true); if (!sofort) { Ton.Spiele("FeuerEntfacht", f.p); Wirkung.Glut(f.p + Vector3.up * 1.2f, Warm, 18, .5f, .8f, .7f, 2.4f); }
        }
        readonly Dictionary<int, Light> korblicht = new(); void Loesche(Feuer f) { if (!korblicht.Remove(f.nr, out var l) || !l) return; h.lichter.RemoveAll(q => q.licht == l); Destroy(l.gameObject); }

        // ------------------------------------------------------------ Für den Kampf im Tempelhof
        public int Korbzahl => feuer.Count(f => !f.s && f.an); public IEnumerable<Feuer> Koerbe => feuer.Where(f => !f.s); public void Setze(Feuer f, bool an) { if (!an && Korbzahl <= 1) return; if (f.an != an) Sage(Was.Korb, f.nr, an ? 1 : 0); }
        public bool ImKorblicht(Vector3 p, float r = Lichtkreis) { foreach (var f in feuer) { if (f.s || !f.an) continue; var z = f.p - p; z.y = 0; if (z.sqrMagnitude < r * r) return true; } return false; }
        public override void Kampfbeginn() { foreach (var f in Koerbe) Sage(Was.Korb, f.nr, 1); if (Vorbei) Sage(Was.Ende, 0, 0); }
        public void Neumond(float dauer) => Sage(Was.Neumond, 0, dauer); public void Springt() { Sage(Was.Ende, 0, 1); foreach (var f in Koerbe) Setze(f, true); } public void Lomacil(bool senkt) => Sage(Was.Lomacil, 0, senkt ? 1 : 0); public void Entfache() { if (!Brennend) Sage(Was.Ring); }

        // ------------------------------------------------------------ Holz
        public bool Traegt(Kaempe k) => k && traegt.Contains(Nr(k)); public bool IchTrage => traegt.Contains(Netz.Nr); public override float Last => IchTrage ? .85f : 1;
        public override void Bitte(byte von, int was, int nr)
        {
            if ((Was)was != Was.Holz || nr >= stoesse.Count || Brennend || traegt.Contains(von) || stoesse[nr].Zahl <= 0) return; Sage(Was.Holz, nr, stoesse[nr].Zahl - 1); Sage(Was.Traegt, von, 1);
        }
        public void Nimm(int stoss) => Wuensche((int)Was.Holz, stoss);
        void Traegt_(int nr, bool an, bool sofort)
        {
            if (!an) { traegt.Remove(nr); if (buendel.Remove(nr, out var b) && b) Destroy(b); return; } traegt.Add(nr); var k = Wer(nr); buendel[nr] = k && k.figur ? Holzstoss.Aufladen(h, k.figur) : null; if (sofort || nr != Netz.Nr) return; Ton.Spiele("Aufheben", k.transform.position); if (!holzGesagt) { holzGesagt = true; Spiel.I.ui.Hinweis("Bring das Holz an ein brennendes Feuer"); }
        }
        /// Vier aus dem Dorf tragen mit, wenn man es ihnen gesagt hat.
        public void Rufe_leute() { if (leute.Count > 0) return; for (int i = 0; i < 4; i++) { int k = i; Spiel.I.Spaeter(1 + i * 2.5f, () => { if (this && !Brennend) leute.Add(Holztraeger.Schicke(this, h, k)); }); } }
        /// Das brennende Feuer mit dem kleinsten Vorrat.
        public Feuer Schwaechstes() { Feuer b = null; foreach (var f in feuer) if (f.s && f.Brennt && (b == null || f.vorrat < b.vorrat)) b = f; return b; } public Vector3? Stoss(int i) => stoesse.Count == 0 ? null : stoesse[i % stoesse.Count].transform.position;
        public void Gib(Feuer f, float wie) { if (!f.Brennt || Brennend) return; f.vorrat = Mathf.Min(100, f.vorrat + wie); Sage(Was.Vorrat, f.nr, f.vorrat); Sage(Was.Gabe, f.nr, wie); }

        // ------------------------------------------------------------ Feinde am Feuer
        /// Wohin eine Dochtspinne läuft: zum nächsten Feuer, das noch brennt.
        public Feuer Ziel(Vector3 p, float weit) { Feuer b = null; float best = weit * weit; bool kampf = Spiel.I.Endkampf; foreach (var f in feuer) { if (!f.Brennt || (f.s ? Brennend || kampf : !kampf)) continue; var z = f.p - p; z.y = 0; if (z.sqrMagnitude < best) { best = z.sqrMagnitude; b = f; } } return b; }
        void Zehre(float dt)
        {
            bool kampf = Spiel.I.Endkampf; foreach (var f in feuer)
            {
                if (!f.Brennt || (f.s ? Brennend || kampf : !kampf)) continue; float weg = 0; foreach (var g in Gegner.Alle) { if (!g.wach || g.tot || g.friedlich || g is Endgegner) continue; var z = g.transform.position - f.p; z.y = 0; float r = f.s ? 2.7f : 2.1f; if (z.sqrMagnitude > r * r) continue; weg += g.d.verhalten == "docht" ? f.s ? 1.3f : 14 : f.s ? .5f : 0; }
                if (f.s && ImDunkel(f.p, 1)) weg += 4; if (weg <= 0) { if (!f.s) f.vorrat = Mathf.Min(100, f.vorrat + dt * 6); continue; } f.vorrat -= weg * dt; if (f.vorrat > 0) { if (f.gesagt - f.vorrat >= 2) Sage(Was.Vorrat, f.nr, f.vorrat); continue; } if (f.s) Sage(Was.Aus, f.nr); else { f.vorrat = 40; Setze(f, false); }
            }
        }
        /// Solange nicht alle drei brennen, kommen sie immer wieder, und immer nur auf ein Feuer.
        void Wellen(float dt)
        {
            int n = feuer.Count(f => f.s && f.Brennt); if (n == 0 || Spiel.I.Endkampf) return; wellenT -= dt; if (wellenT > 0) return; wellenT = Random.Range(40f, 52f) - 6 * n; if (Gegner.Alle.Count(g => g.wach && !g.tot && g.d.verhalten == "docht") > 6) return; var l = feuer.Where(f => f.s && f.Brennt).ToList(); var ziel = l[Random.Range(0, l.Count)]; var r = h.RaumBei(ziel.p); if (r == null) return; wellen++; Sage(Was.Angriff, ziel.nr);
            int k = Mathf.Min(6, 2 + Kaempe.Alle.Count + wellen / 4); for (int i = 0; i < k; i++) { var o = h.FreierOrt(r, 1.4f); for (int q = 0; q < 12 && (o - ziel.p).sqrMagnitude < 25; q++) o = h.FreierOrt(r, 1.4f); Spiel.I.Spaeter(1 + i * .4f, () => { if (!this || Brennend) return; Wirkung.Rauch(o + Vector3.up * .3f, new Color(.08f, .06f, .14f, .7f), 6, .4f, 1.2f); var g = Gegner.Setze(Daten.I.Gegner("dochtspinne"), G.Schiebe(o, .3f), null); g.Wecke(); Spiel.I.Gegnerzahl++; }); }
        }

        // ------------------------------------------------------------ Takt
        public override void Takt(float dt, Vector3 held)
        {
            schwachT -= dt; foreach (var f in feuer) if (f.s && f.s.brennt) { if (schwachT <= 0 && !Brennend && f.vorrat < 35 && (f.p - held).sqrMagnitude < 400) { schwachT = 4; Ton.Spiele("FeuerSchwach", f.p, .35f); } float soll = Brennend ? 1 : f.vorrat / 100; if (Mathf.Abs(soll - f.zeigt) > .004f) f.s.Staerke(f.zeigt = Mathf.MoveTowards(f.zeigt, soll, dt * .8f)); } if (angriffT > 0 && (angriffT -= dt) <= 0) Angegriffen = -1; neumondT -= dt; Koerbe_halten(dt); Lichtwechsel(dt); Luft(dt, held);
            foreach (var (nr, b) in buendel) if (!b) { var k = Wer(nr); if (k && k.figur) { buendel[nr] = Holzstoss.Aufladen(h, k.figur); break; } }
            if (Netz.Gast) return; using var _ = Funk.In(Funk.Kreis.Welt); if (!Kaempe.AlleTot) { Zehre(dt); if (!Brennend) Wellen(dt); } if (Brennend) { foreach (int nr in traegt.ToArray()) Sage(Was.Traegt, nr, 0); return; }
            foreach (var k in Kaempe.Alle.ToArray())
            {
                int nr = Nr(k); if (!traegt.Contains(nr)) continue; if (k.tot) { Sage(Was.Traegt, nr, 0); continue; } foreach (var f in feuer) { if (!f.s || !f.Brennt) continue; var z = f.p - k.transform.position; z.y = 0; if (z.sqrMagnitude > 3.1f * 3.1f) continue; if (f.vorrat > 92) { if (k is Spieler && Time.time > vollGesagt) { vollGesagt = Time.time + 12; using var _aus = Funk.In(Funk.Kreis.Aus); Spiel.I.ui.Hinweis("Dieses Feuer hat genug. Ein anderes vielleicht nicht"); } continue; } Sage(Was.Traegt, nr, 0); Gib(f, 35); break; }
            }
            foreach (var s in stoesse) if (s.Waechst(dt)) Sage(Was.Holz, s.Nr, s.Zahl + 1);
        }
        void Koerbe_halten(float dt)
        {
            if (!Spiel.I.Endkampf) return; foreach (var f in feuer)
            {
                if (f.s || f.an) continue; int da = Dabei(f.p, 2.1f); f.halt = Mathf.Max(0, f.halt + (da > 0 ? dt * (1 + .5f * (da - 1)) : -dt)); if (da > 0 && Random.value < dt * 18) { using var _ = Funk.In(Funk.Kreis.Aus); Wirkung.Zeichne(Zeichen.Siegel, f.p, 2.1f * Mathf.Clamp(f.halt, .1f, 1), Warm * 1.4f, .2f); Wirkung.Funken(f.p + Vector3.up * 1.1f, Warm * 1.5f, 1, 2); } if (f.halt >= 1 && !Netz.Gast) Setze(f, true);
            }
        }
        void Luft(float dt, Vector3 p)
        {
            var q = Random.insideUnitCircle * 9; if (Random.value < dt * (2 + 12 * gold)) Wirkung.Glut(p + new Vector3(q.x, Random.Range(.4f, 4f), q.y), gold > .2f ? new Color(1f, .60f, .22f) : new Color(.55f, .62f, .85f), 1, .1f, gold > .2f ? .10f : .05f, 2.4f, gold > .2f ? .8f : -.3f);
        }

        // ------------------------------------------------------------ Licht
        static Color M(float r, float g, float b, float r2, float g2, float b2, float k) => Color.Lerp(new Color(r, g, b), new Color(r2, g2, b2), k);
        /// k: 0 Nacht, 1 der Ring brennt. neu: 1, wenn die Löscherin den Mond zudeckt.
        public static void Licht(float k, float neu)
        {
            k = Mathf.SmoothStep(0, 1, k); float hell = (Grafik.Aufhellen ? 1.7f : 1) * (1 - .7f * neu), weit = Grafik.Aufhellen ? 1.3f : 1; RenderSettings.ambientSkyColor = M(.07f, .09f, .17f, .34f, .25f, .20f, k) * hell; RenderSettings.ambientEquatorColor = M(.06f, .06f, .10f, .34f, .20f, .11f, k) * hell; RenderSettings.ambientGroundColor = M(.03f, .03f, .04f, .16f, .09f, .045f, k) * hell;
            var f = M(.012f, .014f, .028f, .150f, .080f, .034f, k); RenderSettings.fogColor = Spiel.I.kamera.backgroundColor = f; RenderSettings.fogStartDistance = Mathf.Lerp(11, 17, k) * weit; RenderSettings.fogEndDistance = Mathf.Lerp(32, 58, k) * weit; var c = f * 1.5f; c.a = .055f; Dunst.Farbe = c; var mond = Spiel.I.mond; mond.color = M(.55f, .65f, 1f, 1f, .70f, .40f, k); mond.intensity = Mathf.Lerp(.45f, 2.1f, k) * hell; mond.transform.rotation = Quaternion.Slerp(Quaternion.Euler(56, 14, 0), Quaternion.Euler(36, -38, 0), k);
        }
        void Lichtwechsel(float dt)
        {
            bool an = Vorbei || Brennend && !Spiel.I.Endkampf; gold = Mathf.MoveTowards(gold, an ? 1 : 0, dt / (an ? Vorbei ? 3 : 9 : 2.5f)); neuIst = Mathf.MoveTowards(neuIst, neumondT > 0 ? 1 : 0, dt * 1.6f); float ist = gold + neuIst * 2 + (Grafik.Aufhellen ? 8 : 0); if (Mathf.Abs(ist - goldIst) < .0005f) return; goldIst = ist; Licht(gold, neuIst); if (gold is 0 or 1 && neuIst == 0) Lichtbild.Setze("nandemar", 0, Spiel.I.mond);
        }
        /// Tausend Feuer, eines nach dem anderen. Darüber fliegt Maltaruin.
        void Ring(bool sofort)
        {
            if (Brennend) return; Brennend = true; if (sofort) gold = Spiel.I.Endkampf ? 0 : 1; var m = Vector3.zero; foreach (var p in h.ring) m += p; if (h.ring.Count > 0) m /= h.ring.Count; const int Teile = 9; var stuecke = h.ring.GroupBy(p => Mathf.Clamp((int)((Mathf.Atan2(p.z - m.z, p.x - m.x) / (2 * Mathf.PI) + .5f) * Teile), 0, Teile - 1)).OrderBy(g => g.Key).ToList(); float mal = Grafik.Stufe switch { 0 => .45f, 1 => .7f, _ => 1 };
            for (int i = 0; i < stuecke.Count; i++) { var orte = stuecke[i].ToArray(); void Zuende() { if (!this) return; ringfeuer.Add(Brandherd(orte, mal)); for (int k = 0; k < orte.Length; k += 7) { var q = orte[k]; var l = h.Licht(q + Vector3.up * 2.6f, new Color(1f, .60f, .28f), 70, 15); l.transform.localPosition = q + Vector3.up * 2.6f; } if (!sofort) Ton.Spiele("Brandsatz", Vector3.Lerp(Spiel.I.spieler.transform.position, orte[0], .3f), .5f); } if (sofort) Zuende(); else Spiel.I.Spaeter(.4f + i * .75f, Zuende); }
            if (sofort) return; Ton.Spiele("RingBrennt", Spiel.I.spieler.transform.position); Spiel.I.Spaeter(3.2f, () => { if (!this) return; var p = Spiel.I.spieler.transform.position; Ton.Spiele("DracheRuf", p + new Vector3(8, 6, 8)); Drache.Vorbeiflug(p + new Vector3(5, 0, 5), new Vector3(1, 0, -.8f), 2.7f, 5.5f, 7.5f); Spiel.I.Wackle(.5f); }); Spiel.I.Spaeter(4.4f, () => { if (this) Spiel.I.ui.Hinweis("Maltaruin fliegt über das Feuer, und die Nacht wird zum Tag"); }); Spiel.I.Spaeter(7.5f, () => { if (this) Drache.Schattenflug(Spiel.I.spieler.transform.position, new Vector3(-1, 0, .6f), 4, 3); });
        }
        ParticleSystem Brandherd(Vector3[] orte, float mal)
        {
            var o = new GameObject("Ringfeuer"); o.SetActive(false); o.transform.SetParent(transform, false); var s = o.AddComponent<ParticleSystem>(); var me = new Mesh { name = "Ringorte" }; me.SetVertices(orte); me.SetNormals(orte.Select(_ => Vector3.up).ToArray()); me.SetTriangles(Enumerable.Range(0, orte.Length * 3).Select(i => i / 3).ToArray(), 0); /* Partikel nehmen nur Dreiecke an, auch wenn sie von den Ecken ausgehen */ netze.Add(me); float rate = orte.Length * 9 * mal;
            var m = s.main; m.startLifetime = new(.55f, 1.05f); m.startSize = new(1.0f, 2.1f); m.startSpeed = 0; m.startColor = new ParticleSystem.MinMaxGradient(new Color(1f, .50f, .14f), new Color(1f, .74f, .34f)); m.maxParticles = Mathf.CeilToInt(rate * 1.2f) + 10; m.simulationSpace = ParticleSystemSimulationSpace.World; m.startRotation = new(0, 6.28f); var e = s.emission; e.rateOverTime = rate; var sh = s.shape; sh.shapeType = ParticleSystemShapeType.Mesh; sh.meshShapeType = ParticleSystemMeshShapeType.Vertex; sh.mesh = me; sh.randomPositionAmount = .35f; sh.position = Vector3.up * .5f;
            var v = s.velocityOverLifetime; v.enabled = true; v.space = ParticleSystemSimulationSpace.World; v.y = new(1.4f, 2.8f); v.x = new(-.3f, .3f); v.z = new(-.3f, .3f); var sz = s.sizeOverLifetime; sz.enabled = true; sz.size = new(1, new AnimationCurve(new(0, .5f), new(.25f, 1), new(1, .05f))); var cl = s.colorOverLifetime; cl.enabled = true; var g = new Gradient(); g.SetKeys(new[] { new GradientColorKey(new Color(1, 1, .85f), 0), new GradientColorKey(Color.white, .3f), new GradientColorKey(new Color(1, .5f, .4f), 1) }, new[] { new GradientAlphaKey(0, 0), new GradientAlphaKey(.9f, .15f), new GradientAlphaKey(0, 1) }); cl.color = g;
            var r = o.GetComponent<ParticleSystemRenderer>(); r.sharedMaterial = Bestand.I.flamme; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; o.SetActive(true); s.Play(); return s;
        }
        readonly List<Mesh> netze = new();
        protected override void OnDestroy() { base.OnDestroy(); foreach (var f in feuer) Wirkung.Ende(f.kreis); foreach (var m in netze) Destroy(m); }
    }

    /// Ein Stoß Holz im Hof. Drei Armvoll, danach dauert es, bis wieder jemand etwas hinlegt.
    public class Holzstoss : Ding
    {
        public int Nr { get; private set; } public int Zahl { get; private set; } = 3; float neu; Transform bild; bool eigen; static Material holz;
        public override string Text => "Holz aufnehmen"; public override bool Nutzbar => Zahl > 0 && NachtNandemar.I is { } w && !w.Brennend && !w.IchTrage; public override void Nutze(Spieler s) => NachtNandemar.I.Nimm(Nr);
        public bool Waechst(float dt) { if (Zahl >= 3) { neu = 0; return false; } neu += dt; if (neu < 22) return false; neu = 0; return true; }
        public static Holzstoss Setze(Hallen h, Vector3 p, int nr) { var o = new GameObject("Holzstoss"); o.transform.SetParent(h.transform, false); o.transform.localPosition = p; o.transform.localRotation = Quaternion.Euler(0, nr * 53 % 180, 0); var s = o.AddComponent<Holzstoss>(); s.Nr = nr; s.griff = 1.5f; s.eigen = h.Hat("Holzstapel"); s.Zeige(3); return s; }
        public void Zeige(int n)
        {
            Zahl = n; if (bild) Destroy(bild.gameObject); bild = new GameObject("Holz").transform; bild.SetParent(transform, false); if (eigen) { var orte = new[] { (new Vector3(-.36f, 0, 0), 4f), (new Vector3(.36f, 0, .05f), -7f), (new Vector3(.02f, .30f, .02f), 12f) }; for (int i = 0; i < n; i++) Bestand.Stelle(Spiel.I.hallen.Stueckname("Holzstapel"), orte[i].Item1, orte[i].Item2, bild, 1.1f); return; }
            int k = 0; for (int y = 0; y < n + 1; y++) for (int x = 0; x < 5 - y; x++) Scheit(bild, new Vector3((x - (4 - y) / 2f) * .27f, .13f + y * .23f, (k++ % 3 - 1) * .05f), Quaternion.Euler(90 + k * 7 % 5, k * 11 % 7, 0), .13f, .62f);
        }
        static void Scheit(Transform an, Vector3 p, Quaternion q, float dick, float halb) { if (!holz) foreach (var t in Bestand.I.teile) foreach (var m in t.stoffe) if (m && m.name is "Rinde" or "Holz") { if (!holz || m.name == "Rinde") holz = m; } var o = GameObject.CreatePrimitive(PrimitiveType.Cylinder); DestroyImmediate(o.GetComponent<Collider>()); o.name = "Scheit"; o.transform.SetParent(an, false); o.transform.localPosition = p; o.transform.localRotation = q; o.transform.localScale = new Vector3(dick * 2, halb, dick * 2); if (holz) o.GetComponent<MeshRenderer>().sharedMaterial = holz; }
        /// Ein Bündel auf dem Rücken, das mitgeht.
        public static GameObject Aufladen(Hallen h, Figur f)
        {
            var o = new GameObject("Holzbund"); o.transform.SetParent(f.transform, false); o.transform.localPosition = new Vector3(0, 1.30f, -.30f); o.transform.localRotation = Quaternion.Euler(0, 0, 8); if (h.Hat("Holzstapel")) Bestand.Stelle(h.Stueckname("Holzstapel"), new Vector3(0, -.15f, -.05f), 0, o.transform, .85f); else for (int i = 0; i < 5; i++) Scheit(o.transform, new Vector3(0, (i % 3) * .12f, -(i / 3) * .12f), Quaternion.Euler(0, 0, 90 + i * 3), .06f, .42f);
            foreach (var t in f.GetComponentsInChildren<Transform>()) if (t.name == "spine_03") { o.transform.SetParent(t, true); break; } return o;
        }
    }

    /// Einer aus dem Dorf, der weiß, dass er der Köder ist, und trotzdem Holz trägt. Gerechnet wird er beim Wirt.
    public class Holztraeger : MonoBehaviour
    {
        NachtNandemar w; Hallen h; Figur figur; int nr, stoss, schritt; List<Vector3> weg; float warte, frist; NachtNandemar.Feuer ziel; GameObject last;
        public static Holztraeger Schicke(NachtNandemar w, Hallen h, int nr) { var o = new GameObject("Holzträger"); o.transform.SetParent(h.transform, false); o.transform.position = h.Rastplatz(nr); var t = o.AddComponent<Holztraeger>(); t.w = w; t.h = h; t.nr = nr; t.stoss = nr; t.figur = Kleiderkammer.Zieh(nr % 2 == 0 ? "Dorffrau" : "Dorfmann", o.transform); if (t.figur.waffe) t.figur.waffe.SetActive(false); t.figur.Lauf("Stehen"); Leib.An(o); return t; }
        void Geh_zu(Vector3 p) { var z = transform.position - p; z.y = 0; weg = h.gitter.Weg(transform.position, h.gitter.Schiebe(p + (z.sqrMagnitude > .01f ? z.normalized : Vector3.back) * 2.2f, .4f), .35f); frist = 40; figur.Lauf("Gehen", 1.4f); }
        void Update()
        {
            float dt = Time.deltaTime; if (dt <= 0 || Spiel.I.Pausiert) return; using var _ = Funk.In(Funk.Kreis.Welt); if (warte > 0) { warte -= dt; return; }
            if (weg != null && weg.Count > 0 && (frist -= dt) > 0) { var z = weg[0] - transform.position; z.y = 0; if (z.magnitude < .3f) { weg.RemoveAt(0); return; } var v = z.normalized; transform.position = h.gitter.Bewege(transform.position, v * (2.5f * dt), .3f); transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(v), dt * 7); return; }
            if (w.Brennend) { if (schritt != 9) { schritt = 9; if (last) Destroy(last); figur.Lauf("Stehen"); } return; }
            switch (schritt) { case 0: if (w.Stoss(stoss) is { } p) Geh_zu(p); stoss += 2; schritt = 1; break; case 1: figur.Lauf("Lauern", .8f); warte = 1.2f; schritt = 2; break; case 2: last = Holzstoss.Aufladen(h, figur); ziel = w.Schwaechstes(); if (ziel == null) { warte = 3; figur.Lauf("Stehen"); Destroy(last); break; } Geh_zu(ziel.p); schritt = 3; break; default: figur.Lauf("Stehen"); if (last) Destroy(last); if (ziel != null && ziel.Brennt && (ziel.p - transform.position).sqrMagnitude < 16 && ziel.vorrat < 99) w.Gib(ziel, 8); warte = 1.5f; schritt = 0; break; }
        }
    }
}
