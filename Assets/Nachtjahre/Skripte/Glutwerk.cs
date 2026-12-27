using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Was in den beiden Orten der Glutzeit geschehen ist. Die Zahl dahinter sagt, an welcher Luke, Säule oder Reihe. Neues immer ans Ende.
    public enum Was : byte { Luke, Flamme, Saeule, PflockAuf, PflockZu, Marke, ReiheFrei, ReiheUm, ReiheFort, Seite, Schalen, Austrag }

    /// Luken, Rinnen und Kettenreihen einer Halle. Gerechnet wird bei dem, der eröffnet hat. Er sagt, was geschieht, und jeder zeigt es für sich.
    public class Glutwerk : MonoBehaviour
    {
        Hallen h; bool tempel; readonly List<(byte was, byte nr)> verlauf = new(); static Color Glut => new(1f, .50f, .16f); static readonly Color Warm = new(1f, .82f, .52f);
        public int Offen { get; private set; } public int Frei { get; private set; } public int Stufe => Mathf.Max(0, 3 - Offen); public int Flammenstand { get; private set; }
        static bool Viele => Kaempe.Alle.Count > 1;

        class Luke { public Vector3 p; public Raum raum; public Transform deckel; public Quaternion zu; public float halt, stockt, auf = -1, bild; public object kreis; public Light licht; public Dictionary<Kaempe, float> leben = new(); }
        readonly List<Luke> luken = new(); class Saeule { public GameObject g; public int benutzt; public bool fort; } readonly List<Saeule> saeulen = new();
        class Pflock { public Transform zu, auf; public Vector3 p; public float halt, offen; } class Reihe { public Hallen.Zeile z; public Transform t; public readonly List<Figur> leute = new(); public readonly List<Pflock> pf = new(); public GameObject kette; public int marken; public bool frei, fort, um; public object[] bilder = new object[3]; public float hau; public int nr; }
        readonly List<Reihe> reihen = new();

        public static Glutwerk Beginne(Hallen h)
        {
            var w = h.gameObject.AddComponent<Glutwerk>(); w.h = h; h.werk = w; w.tempel = Spiel.I.Ge.id == "tempel"; if (w.tempel) w.BaueTempel(); else for (int i = 0; i < h.zeilen.Count; i++) w.Stelle(h.zeilen[i], i); return w;
        }

        // ------------------------------------------------------------ Ansagen
        /// Nur bei dem, der eröffnet hat.
        public void Sage(Was w, int nr = 0) { if (Netz.Gast) return; Spiel.I.Melde(Anlass.Glutwerk, q => q.B((int)w).B(nr)); Tu(w, nr, false); }
        public void Schreibe(Puffer p) { p.B(verlauf.Count); foreach (var (a, b) in verlauf) p.B(a).B(b); }
        public static void Lies(Puffer p, Glutwerk w) { for (int k = p.B(); k > 0; k--) { var a = (Was)p.B(); int n = p.B(); if (w) w.Tu(a, n, true); } }
        public void Tu(Was w, int nr, bool sofort)
        {
            using var _ = Funk.In(Funk.Kreis.Aus); if (w is Was.Luke or Was.Flamme or Was.Saeule or Was.ReiheFrei or Was.ReiheUm or Was.ReiheFort or Was.Schalen && verlauf.Count < 200) verlauf.Add(((byte)w, (byte)nr));
            switch (w)
            {
                case Was.Luke: if (nr < luken.Count) Oeffne(luken[nr], nr, sofort); break; case Was.Flamme: Flammengroesse(nr, sofort); break; case Was.Saeule: if (nr < saeulen.Count) Reisse(saeulen[nr], sofort); break; case Was.Schalen: Torschale(sofort); break;
                case Was.PflockAuf: { var q = Zapfen(nr); if (q != null) { q.offen = Frist; Zapfenbild(q, true); } break; } case Was.PflockZu: { var q = Zapfen(nr); if (q != null) { q.offen = q.halt = 0; Zapfenbild(q, false); } break; }
                case Was.Marke: { if (nr / 4 < reihen.Count) Marken(reihen[nr / 4], nr % 4); break; } case Was.ReiheFrei: if (nr < reihen.Count) Befreie(reihen[nr], sofort); break; case Was.ReiheUm: if (nr / 4 < reihen.Count) Ziehe_um(reihen[nr / 4], nr % 4, sofort); break; case Was.ReiheFort: if (nr < reihen.Count) Bringe_weg(reihen[nr], sofort); break;
                case Was.Seite: Spiel.I.Seitenfrage(); break; case Was.Austrag: Spiel.I.spieler.schockT = 0; break;
            }
        }

        // ============================================================ Der Tempel
        readonly List<ParticleSystem[]> flammen = new(); Light grossesLicht, zweitesLicht; float flammenlicht = 1; Vector3 mitte;
        void BaueTempel()
        {
            foreach (var (p, raum) in h.luken)
            {
                var l = new Luke { p = p, raum = raum }; if (h.Hat("Luke")) { Bestand.Stelle(h.Stueckname("Luke"), p, 0, transform); if (h.Hat("Lukendeckel")) { var d = Bestand.Stelle(h.Stueckname("Lukendeckel"), p, 0, transform).transform; l.deckel = d; l.zu = d.localRotation; } }
                l.licht = h.Licht(p + Vector3.up * .9f, Glut, 16, 5); luken.Add(l);
            }
            foreach (var p in h.stuetzen) saeulen.Add(new Saeule { g = Bestand.Stelle(h.Stueckname("Pfeiler"), p, 45, transform) }); mitte = h.raeume[^1].art == Raumart.Mutter ? h.raeume[^1].Mitte : h.raeume.First(r => r.art == Raumart.Mutter).Mitte;
            foreach (var (o, g) in new[] { (new Vector3(0, 1.0f, 0), 3.0f), (new Vector3(.1f, 2.0f, 0), 2.6f), (new Vector3(-.5f, .9f, .3f), 2.4f), (new Vector3(0, 3.1f, 0), 2.2f), (new Vector3(.8f, .9f, -.3f), 2.4f), (new Vector3(-.1f, 4.1f, 0), 1.5f), (new Vector3(-.9f, .8f, -.6f), 1.8f), (new Vector3(.3f, .9f, .9f), 1.8f) }) flammen.Add(Wirkung.Flamme(transform, mitte + o, g).transform.parent.GetComponentsInChildren<ParticleSystem>());
            grossesLicht = h.Licht(mitte + Vector3.up * 4.4f, new Color(1f, .66f, .38f), 105, 24); grossesLicht.transform.localPosition = mitte + Vector3.up * 4.4f; zweitesLicht = h.Licht(mitte + Vector3.up * 1.6f, new Color(1f, .58f, .28f), 20, 11); zweitesLicht.transform.localPosition = mitte + Vector3.up * 1.6f; Rinnenschein();
        }
        /// Welche Rinnen eines Raumes noch glühen.
        public bool Glueht(Hallen.Rinne r) => tempel && (r.raum.art == Raumart.Mutter ? Flammenstand < 3 : r.nr < Stufe);
        void Rinnenschein() { foreach (var r in h.rinnen) if (r.glut) r.glut.SetActive(Glueht(r)); }

        /// Läuft nur bei dem, der eröffnet hat, und nur im Tempel.
        void Halteluken(float dt)
        {
            for (int i = 0; i < luken.Count; i++)
            {
                var l = luken[i]; if (l.auf >= 0 || i < 3) continue; int da = 0; bool getroffen = false;
                foreach (var k in Kaempe.Alle) { if (k.tot) continue; var z = k.transform.position - l.p; z.y = 0; if (z.sqrMagnitude > 3.2f) { l.leben.Remove(k); continue; } da++; if (l.leben.TryGetValue(k, out float vor) && k.leben < vor - k.maxLeben * .015f) getroffen = true; l.leben[k] = k.leben; }
                if (getroffen && l.stockt <= 0 && l.halt > .2f) Spiel.I.ui.Zahl(l.p + Vector3.up, "unterbrochen", new Color(1f, .6f, .4f), false); if (getroffen) l.stockt = .9f; l.stockt -= dt; l.halt = Mathf.Max(0, l.halt + (da > 0 && l.stockt <= 0 ? dt * (1 + .6f * (da - 1)) : -dt * .5f)); if (da > 0) { l.bild -= dt; if (l.bild <= 0) { l.bild = .16f; Wirkung.Zeichne(Zeichen.Siegel, l.p, 1.7f * Mathf.Clamp(l.halt / 2, .08f, 1), Warm * 1.5f, .3f); Wirkung.Funken(l.p + Vector3.up * .2f, Glut * 1.5f, 1, 3); } }
                if (l.halt >= 2) Sage(Was.Luke, i);
            }
        }
        void Oeffne(Luke l, int nr, bool sofort)
        {
            if (l.auf >= 0) return; l.auf = sofort ? 1 : 0; Wirkung.Ende(l.kreis); l.kreis = null; bool kammer = nr >= 3; if (kammer) { Offen++; Rinnenschein(); } if (l.licht) Dimme(l.licht, .35f); if (sofort) { if (l.deckel) l.deckel.localRotation = l.zu * Quaternion.Euler(-104, 0, 0); return; }
            Ton.Spiele("Luke", l.p); Wirkung.Rauch(l.p + Vector3.up * .4f, new Color(.16f, .14f, .13f, .7f), 12, .7f, 2f, 1.6f); Spiel.I.Wackle(.3f); int n = kammer ? Random.Range(4, 7) : 4; for (int i = 0; i < n; i++) { int k = i; Spiel.I.Spaeter(.5f + i * .55f, () => { if (!this) return; Heimgeher.Schicke(kammer ? "Schuerer" : "Schuerer", l.p, kammer ? h.Heimweg(l.raum) : h.Hinaus(l.raum), k, false); if (k < 3) Ton.Spiele("Schaufel", l.p, .3f); }); }
            if (!kammer) return; Spiel.I.Kammer_offen(); Spiel.I.ui.Hinweis(Stufe == 2 ? "Sie klettern heraus. Zwei Kammern schaufeln noch" : Stufe == 1 ? "Es wird kühler. Eine Kammer schaufelt noch" : "Unter dem Boden ist es still");
        }
        void Dimme(Light l, float mal) { foreach (var q in h.lichter) if (q.licht == l) q.grund *= mal; }

        /// Glühende Rinnen in dem Raum, in dem einer der Helden steht.
        public void Atme(float schaden)
        {
            var wo = new List<Raum>(); foreach (var k in Kaempe.Alle.OrderBy(_ => Random.value)) { if (k.tot || wo.Count >= 2) continue; var r = h.RaumBei(k.transform.position); if (r != null && r.art != Raumart.Mutter && !wo.Contains(r) && h.rinnen.Exists(q => q.raum == r)) wo.Add(r); }
            foreach (var r in wo) foreach (var q in h.rinnen) if (q.raum == r && Glueht(q)) Feuer(q, 1.7f, 3, schaden, null);
        }
        /// Erst glimmt die Rinne, dann schlägt es heraus, gleich wen es trifft, und brennt noch eine Weile.
        public void Feuer(Hallen.Rinne q, float vor, float brennt, float schaden, Action<Kaempe> statt)
        {
            Wirkung.Zeichne(Zeichen.Warnbahn, q.m, q.halb + .15f, new Color(1f, .34f, .08f), vor, Quaternion.LookRotation(q.r).eulerAngles.y, 0, q.lang); Ton.Spiele("Glutatem", q.m, .8f); for (float s = -q.lang + 1; s < q.lang; s += 2.6f) { var o = q.m + q.r * s; Spiel.I.Spaeter(vor * .5f, () => { if (this) Wirkung.Glut(o + Vector3.up * .15f, Glut, 2, .3f, .5f, .8f, 1.2f); }); }
            if (q.glut) { var bild = q.glut.GetComponentInChildren<MeshRenderer>(); var ruhe = bild.sharedMaterial.GetColor("_EmissionColor"); var m = new MaterialPropertyBlock(); float s = 0, ganz = vor + brennt + .6f; Spiel.I.Jeden(ganz + .1f, dt => { if (!this || !bild) return; s += dt; float k = s < vor ? s / vor : Mathf.Clamp01((ganz - s) / .6f); m.SetColor("_EmissionColor", ruhe * (1 + 7 * k * k)); bild.SetPropertyBlock(s < ganz ? m : null); }); }
            Spiel.I.Spaeter(vor, () =>
            {
                if (!this) return; Ton.Spiele("DracheFeuer", q.m, .5f); Spiel.I.Wackle(.3f); for (float s = -q.lang + .5f; s < q.lang; s += 1.3f) { var o = q.m + q.r * s; if (h.gitter.Frei(o)) Wirkung.Glut(o + Vector3.up * .5f, new Color(1f, .5f, .15f), 4, .35f, 1.5f, .6f, 3.4f); } bool Da(Vector3 p) { p -= q.m; p.y = 0; return Mathf.Abs(Vector3.Dot(p, q.r)) < q.lang + .2f && Mathf.Abs(Vector3.Dot(p, Vector3.Cross(Vector3.up, q.r))) < q.halb + .3f; }
                foreach (var k in Kaempe.Alle.ToArray()) if (!k.tot && !k.Unverwundbar && Da(k.transform.position)) { if (statt != null) statt(k); else k.Treffe(new Schlag { schaden = schaden, element = "feuer", zustand = .6f }); }
                if (statt == null) foreach (var g in Gegner.Alle.ToArray()) if (g.wach && !g.tot && !g.friedlich && g is not Endgegner && Da(g.transform.position)) g.Treffe(new Schlag { schaden = Spiel.I.spieler.Grundschaden * 3, element = "feuer", zustand = 1 });
            });
            Spiel.I.Spaeter(vor + .15f, () => { if (this) Brandstreifen.Lege(q.m, q.r, q.halb, q.lang, brennt, schaden * .2f); });
        }
        /// Eine glühende Rinne dicht bei a und eine andere dicht bei b.
        public bool Rinnenpaar(Vector3 a, Vector3 b, out Vector3 ein, out Vector3 aus)
        {
            ein = a; aus = b; Hallen.Rinne bei = null; float best = 6; foreach (var r in h.rinnen) if (Glueht(r)) { var o = r.Nah(a); float d = (o - a).magnitude; if (d < best && h.gitter.Frei(o)) { best = d; bei = r; ein = o; } } if (bei == null) return false; best = 4; bool da = false; foreach (var r in h.rinnen) if (r != bei && Glueht(r)) { var o = r.Nah(b); float d = (o - b).magnitude; if (d < best && h.gitter.Frei(o)) { best = d; da = true; aus = o; } } return da;
        }

        // ------------------------------------------------------------ Die Große Flamme
        /// 0 groß, 1 halb, 2 klein, 3 aus. Null beginnt den Kampf von vorn.
        void Flammengroesse(int s, bool sofort)
        {
            Flammenstand = s; int n = s switch { 0 => flammen.Count, 1 => 3, 2 => 1, _ => 0 }; for (int i = 0; i < flammen.Count; i++) foreach (var q in flammen[i]) if (i < n) { if (!q.isPlaying) q.Play(); } else q.Stop(); if (s == 0) { foreach (var x in saeulen) { x.benutzt = 0; if (x.fort) { x.fort = false; Destroy(x.g); x.g = Bestand.Stelle(h.Stueckname("Pfeiler"), h.stuetzen[saeulen.IndexOf(x)], 45, transform); } } }
            float soll = s switch { 0 => 1, 1 => .55f, 2 => .28f, _ => .02f }; if (sofort) { flammenlicht = soll; Lichtstand(); } else if (soll < flammenlicht) { float von = flammenlicht, t = 0; Spiel.I.Jeden(1.6f, dt => { if (!this || Flammenstand != s) return; t = Mathf.Min(1, t + dt / 1.5f); flammenlicht = Mathf.Lerp(von, soll, t); Lichtstand(); }); } else { flammenlicht = soll; Lichtstand(); } Rinnenschein();
            if (sofort || s == 0) return; if (s == 3) { Ton.Spiele("FlammeAus", mitte); Wirkung.Rauch(mitte + Vector3.up * 1.4f, new Color(.20f, .19f, .20f, .7f), 26, 1.3f, 3.4f, 3); } else { Wirkung.Glut(mitte + Vector3.up, Glut, 30, 1.6f, 1.6f, 1, 3); } for (int i = 0; i < 3; i++) if (s == 1 ? i == 0 : s == 2 && i > 0) Oeffne(luken[i], i, false);
        }
        void Lichtstand() { foreach (var q in h.lichter) if (q.licht == grossesLicht) q.grund = 105 * flammenlicht; else if (q.licht == zweitesLicht) q.grund = 20 * flammenlicht; }
        /// Der kleine Herd am Tor, den jemand von unten anzündet.
        void Torschale(bool sofort) { var p = h.gitter.Schiebe(mitte - h.ringSeite * 9.4f + Vector3.Cross(Vector3.up, h.ringSeite) * 3, .8f); Bestand.Stelle(h.Stueckname("Feuerbecken"), p, 0, transform); Wirkung.Flamme(transform, p + Vector3.up * 1.12f, .8f); h.Licht(p + Vector3.up * 2.2f, new Color(1f, .70f, .42f), 60, 14); if (!sofort) Ton.Spiele("Glimmen", p); }
        /// Der Schatten hinter einer Säule: Wer darin steht, den blendet das Aufflammen nicht. -1, wenn da keiner ist.
        public int ImSchatten(Vector3 p) { var z = p - mitte; z.y = 0; for (int i = 0; i < saeulen.Count; i++) { if (saeulen[i].fort) continue; var r = h.stuetzen[i] - mitte; r.y = 0; r.Normalize(); if (Vector3.Dot(z, r) > 7.2f && Mathf.Abs(Vector3.Dot(z, Vector3.Cross(Vector3.up, r))) < 1.15f) return i; } return -1; }
        public IEnumerable<(Vector3 p, Vector3 r)> Schatten() { for (int i = 0; i < saeulen.Count; i++) if (!saeulen[i].fort) { var r = h.stuetzen[i] - mitte; r.y = 0; r.Normalize(); yield return (h.stuetzen[i] + r * 2.6f, r); } }
        public void Benutze(int i) { var s = saeulen[i]; if (++s.benutzt >= 2 && saeulen.Count(x => !x.fort) > 2) Sage(Was.Saeule, i); }
        void Reisse(Saeule s, bool sofort) { if (s.fort) return; s.fort = true; var p = s.g.transform.position; Destroy(s.g); s.g = Bestand.Stelle(h.Stueckname("PfeilerBruch"), p, 45, transform); if (sofort) return; Ton.Spiele("Einsturz", p); Spiel.I.Wackle(.6f); Wirkung.Splitter(p + Vector3.up * 2, new Color(.55f, .48f, .40f), 26, 7); Wirkung.Rauch(p + Vector3.up, new Color(.5f, .45f, .40f, .6f), 10, 1, 2.4f, 1.4f); }

        // ============================================================ Der untere Grund
        const float Haltezeit = 1.5f; static float Frist => Viele ? 6 : 12;
        Pflock Zapfen(int nr) => nr / 4 < reihen.Count && nr % 4 < reihen[nr / 4].pf.Count ? reihen[nr / 4].pf[nr % 4] : null;
        /// Zu dritt oder viert hängen zwei der Reihen an drei Pflöcken.
        static bool Zaehlt(Reihe r, int k) => k < 2 || r.nr < 2 && Kaempe.Alle.Count > 2;
        void Stelle(Hallen.Zeile z, int nr)
        {
            var r = new Reihe { z = z, nr = nr, t = new GameObject("Kettenreihe").transform }; r.t.SetParent(transform, false); reihen.Add(r); Aufbau(r, z);
            for (int i = 0; i < 4; i++) { var o = new GameObject("Diener").transform; o.SetParent(r.t, false); var f = Kleiderkammer.Zieh(nr == 2 && i % 2 == 1 ? "Orkdiener" : "Diener", o); if (f.waffe) f.waffe.SetActive(false); r.leute.Add(f); } Reihe_auf(r);
        }
        void Aufbau(Reihe r, Hallen.Zeile z)
        {
            foreach (var q in r.pf) { if (q.zu) Destroy(q.zu.gameObject); if (q.auf) Destroy(q.auf.gameObject); } r.pf.Clear(); if (r.kette) Destroy(r.kette); r.z = z; foreach (float s in new[] { -1f, 1f, 0f }) { var p = z.m + z.r * (s * z.halb); var q = new Pflock { p = p }; if (h.Hat("Pflock")) { q.zu = Bestand.Stelle(h.Stueckname("Pflock"), p, 0, r.t).transform; q.auf = Bestand.Stelle(h.Stueckname(h.Hat("PflockOffen") ? "PflockOffen" : "Pflock"), p, 0, r.t).transform; } r.pf.Add(q); Zapfenbild(q, false); }
            var orte = new List<Matrix4x4>(); int n = Mathf.RoundToInt(z.halb * 2 / .28f); for (int i = 0; i < n; i++) { float t = (i + .5f) / n, x = (t * 5) % 1; var p = z.m + z.r * ((t * 2 - 1) * z.halb) + Vector3.up * (.62f - .42f * 4 * x * (1 - x)); orte.Add(Matrix4x4.TRS(p, Quaternion.LookRotation(z.r) * Quaternion.Euler(-(1 - 2 * x) * -34, 0, i % 2 * 90), Vector3.one)); } r.kette = h.Bund(h.Stueckname("Kettenglied"), orte);
        }
        void Reihe_auf(Reihe r) { var quer = Vector3.Cross(Vector3.up, r.z.r); for (int i = 0; i < r.leute.Count; i++) { var o = r.leute[i].transform.parent; o.gameObject.SetActive(true); o.position = r.z.m + r.z.r * ((i - 1.5f) / 2 * r.z.halb) - quer * .55f; o.rotation = Quaternion.LookRotation(i % 2 == 0 ? quer : -quer); r.leute[i].Lauf("Lauern", .7f); } }
        static void Zapfenbild(Pflock q, bool offen) { if (q.zu) q.zu.gameObject.SetActive(!offen); if (q.auf) q.auf.gameObject.SetActive(offen); if (offen) { Ton.Spiele("Pflock", q.p); Wirkung.Funken(q.p + Vector3.up * .5f, new Color(1f, .8f, .5f) * 1.6f, 12, 5); } }
        void Marken(Reihe r, int n)
        {
            r.marken = n; for (int i = 0; i < 3; i++) { bool an = i < n; if (an == (r.bilder[i] != null)) continue; if (!an) { Wirkung.Ende(r.bilder[i]); r.bilder[i] = null; } else r.bilder[i] = Wirkung.Zeichne(Zeichen.Siegel, r.z.m + r.z.r * ((i - 1) * 1.7f) + Vector3.Cross(Vector3.up, r.z.r) * 1.5f, .75f, new Color(1f, .30f, .16f) * 1.4f, 1, 0, 0, 0, null, true); }
        }
        /// Die Reihe, die in diesem Raum noch hängt.
        public int Reihe_in(Raum r) => reihen.FindIndex(x => x.z.raum == r && !x.frei && !x.fort); public Hallen.Zeile Zeile(int i) => reihen[i].z; public int Marke(int i) => reihen[i].marken;
        /// Ein ungestörter Schlag des Antreibers. Beim dritten wird die Reihe weggebracht.
        public bool Takt(int i, int um)
        {
            var r = reihen[i]; int n = Mathf.Clamp(r.marken + um, 0, 3); if (n < 3) { if (n != r.marken) Sage(Was.Marke, i * 4 + n); return false; }
            int platz = r.um ? -1 : Enumerable.Range(0, h.ersatz.Count).Where(k => !reihen.Exists(x => x.z == h.ersatz[k])).DefaultIfEmpty(-1).First(); if (platz >= 0) Sage(Was.ReiheUm, i * 4 + platz); else Sage(Was.ReiheFort, i); return true;
        }
        void Ziehe_um(Reihe r, int platz, bool sofort)
        {
            Marken(r, 0); if (!sofort) { Gehen_ab(r); Spiel.I.ui.Hinweis("Die Reihe wird tiefer hineingebracht, vor die Zählhalle"); } r.um = true; Aufbau(r, h.ersatz[platz]); Reihe_auf(r); if (sofort || Netz.Gast) return;
            var p = h.gitter.Schiebe(r.z.m + Vector3.Cross(Vector3.up, r.z.r) * 1.8f, .5f); var g = Gegner.Setze(Daten.I.Gegner("schuldschreiberin"), p, r.z.raum); Spiel.I.Gegnerzahl++; if (r.z.raum.geweckt) g.Wecke();
        }
        void Bringe_weg(Reihe r, bool sofort) { r.fort = true; Marken(r, 0); if (!sofort) { Gehen_ab(r); Spiel.I.ui.Hinweis("Sie werden weggebracht. Hinter der Zählhalle ist noch eine Tür"); } r.t.gameObject.SetActive(false); }
        void Gehen_ab(Reihe r) { Ton.Spiele("Kettenzug", r.z.m); foreach (var f in r.leute) Wirkung.Rauch(f.transform.position + Vector3.up * .6f, new Color(.12f, .11f, .12f, .8f), 7, .5f, 1.6f); }
        void Befreie(Reihe r, bool sofort)
        {
            if (r.frei) return; r.frei = true; r.fort = false; Frei++; Marken(r, 0); foreach (var q in r.pf) Zapfenbild(q, true); if (r.kette) r.kette.SetActive(false); foreach (var f in r.leute) f.transform.parent.gameObject.SetActive(false); int k = 0;
            if (sofort) { foreach (var f in r.leute) Heimgeher.Sitze(f.Kammer, h.Rastplatz(r.nr * 4 + k++)); Durchstiege(true); return; }
            Ton.Spiele("KetteFaellt", r.z.m); Spiel.I.Wackle(.35f); Wirkung.Glut(r.z.m + Vector3.up * .4f, Warm, 20, 2, .5f, 1, 1.2f); if (!r.z.raum.geweckt) r.z.raum.geweckt = true; var weg = h.Heimweg(r.z.raum); foreach (var f in r.leute) { int nr = k++; var von = f.transform.position; string wer = f.Kammer; Spiel.I.Spaeter(.7f + nr * .5f, () => { if (this) Heimgeher.Schicke(wer, von, weg, nr, true, r.nr * 4 + nr); }); }
            Spiel.I.Reihe_frei(Frei); Durchstiege(false);
        }
        bool stiegeOffen; void Durchstiege(bool sofort)
        {
            if (stiegeOffen || Frei < 2 || h.stiege.Count < 2) return; stiegeOffen = true; for (int i = 0; i < 2; i++) { var g = h.Hat("Durchstieg") ? Bestand.Stelle(h.Stueckname("Durchstieg"), h.stiege[i], h.drehung[i], transform) : new GameObject("Durchstieg"); if (!h.Hat("Durchstieg")) { g.transform.SetParent(transform, false); g.transform.localPosition = h.stiege[i]; } var vor = Quaternion.Euler(0, h.drehung[i], 0) * Vector3.back; g.AddComponent<Durchstieg>().Richte(h.stiege[i] + vor * 1.5f, h.stiege[1 - i] + Quaternion.Euler(0, h.drehung[1 - i], 0) * Vector3.back * 1.9f); h.Licht(h.stiege[i] + vor * 1.2f + Vector3.up * 2, Warm, 30, 8); } if (!sofort) Spiel.I.Spaeter(3.4f, () => { if (this) Spiel.I.ui.Hinweis("„Hier haben wir gegraben. Hier kennen wir uns aus.“ Ein Durchstieg ist offen"); });
        }
        void Halteketten(float dt)
        {
            foreach (var r in reihen)
            {
                if (r.frei || r.fort) continue; bool alle = true; for (int k = 0; k < r.pf.Count; k++)
                {
                    var q = r.pf[k]; if (!Zaehlt(r, k)) continue; if (q.offen > 0) { if (!Netz.Gast) { q.offen -= dt; if (q.offen <= 0) { Sage(Was.PflockZu, r.nr * 4 + k); Ton.Spiele("Kettenzug", q.p, .6f); } } if (q.offen > 0) { if (Random.value < dt * (q.offen < 3 ? 14 : 5)) Wirkung.Funken(q.p + Vector3.up * .5f, new Color(1f, .7f, .4f), 1, 3); continue; } }
                    alle = false; int da = 0; foreach (var w in Kaempe.Alle) { if (w.tot) continue; var z = w.transform.position - q.p; z.y = 0; if (z.sqrMagnitude < 2.2f) da++; } q.halt = Mathf.Max(0, q.halt + (da > 0 ? dt : -dt * .6f)); if (da > 0 && Random.value < dt * 16) { Wirkung.Zeichne(Zeichen.Siegel, q.p, 1.3f * Mathf.Clamp(q.halt / Haltezeit, .1f, 1), Warm * 1.4f, .22f); Wirkung.Funken(q.p + Vector3.up * .4f, new Color(1f, .8f, .5f), 1, 2); } if (q.halt >= Haltezeit) { q.halt = 0; Sage(Was.PflockAuf, r.nr * 4 + k); if (!gesagt) { gesagt = true; Spiel.I.ui.Hinweis("Jetzt der andere Pflock, bevor die Kette zurückzieht"); } }
                }
                if (alle) Sage(Was.ReiheFrei, r.nr);
            }
        }
        bool gesagt, nahGesagt;
        void Arbeite(float dt, Vector3 held)
        {
            foreach (var r in reihen)
            {
                if (r.frei || r.fort) continue; bool nah = (r.z.m - held).sqrMagnitude < 28 * 28; if (r.t.gameObject.activeSelf != nah) { r.t.gameObject.SetActive(nah); if (nah) Reihe_auf(r); } if (!nah) continue; for (int k = 2; k < r.pf.Count; k++) { bool an = Zaehlt(r, k); var q = r.pf[k]; if (q.zu) q.zu.gameObject.SetActive(an && q.offen <= 0); if (q.auf) q.auf.gameObject.SetActive(an && q.offen > 0); }
                bool kampf = false; foreach (var g in Gegner.Alle) if (g.wach && !g.tot && !g.friedlich && (g.transform.position - r.z.m).sqrMagnitude < 120) { kampf = true; break; } r.hau -= dt; if (r.hau > 0) continue; r.hau = kampf ? .8f : Random.Range(.5f, .9f); if (kampf) { foreach (var f in r.leute) f.Lauf("Lauern", .8f, .3f); continue; }
                var wer = r.leute[Random.Range(0, r.leute.Count)]; wer.Tat("Schnitt3", 1.15f); var o = wer.transform.position + wer.transform.forward * .7f; Spiel.I.Spaeter(.55f, () => { if (!this || !wer || !wer.isActiveAndEnabled) return; Ton.Spiele("Hammer", o, .16f); Wirkung.Splitter(o + Vector3.up * .15f, new Color(.42f, .42f, .44f), 3, 2); }); Spiel.I.Spaeter(1.1f, () => { if (wer && wer.isActiveAndEnabled) wer.Lauf("Lauern", .7f, .25f); });
            }
            if (nahGesagt) return; foreach (var r in reihen) if (!r.frei && !r.fort && (r.z.m - held).sqrMagnitude < 60) { nahGesagt = true; Spiel.I.ui.Hinweis("Zwei Pflöcke halten die Kette. Stell dich zu ihnen, erst zum einen, dann zum anderen"); break; }
        }
        /// Nach dem Sieg geht jeder heim, gleich ob ihn jemand gelöst hat.
        public void AlleFrei() { for (int i = 0; i < reihen.Count; i++) if (!reihen[i].frei) Sage(Was.ReiheFrei, i); }

        void Update()
        {
            float dt = Time.deltaTime; if (dt <= 0 || Spiel.I.Pausiert || !Spiel.I.InHalle) return; var held = Spiel.I.spieler.transform.position; if (!tempel) Arbeite(dt, held);
            foreach (var l in luken) { if (l.auf >= 0) { if (l.auf < 1) { l.auf = Mathf.Min(1, l.auf + dt / .7f); if (l.deckel) l.deckel.localRotation = l.zu * Quaternion.Euler(-104 * l.auf * l.auf, 0, 0); } continue; } int nr = luken.IndexOf(l); if (nr < 3) continue; float ab = (l.p - held).sqrMagnitude; if (ab < 200 && l.kreis == null) l.kreis = Wirkung.Zeichne(Zeichen.Siegel, l.p, 1.75f, Warm * .55f, 1, 0, 0, 0, null, true); else if (ab > 260 && l.kreis != null) { Wirkung.Ende(l.kreis); l.kreis = null; } if (ab < 36 && !nahGesagt) { nahGesagt = true; Spiel.I.ui.Hinweis("Unter der Luke schaufelt jemand. Bleib darauf stehen, bis sie aufgeht"); } if (ab < 200 && Random.value < dt * .5f) Ton.Spiele("Schaufel", l.p, .28f); }
            if (Netz.Gast) return; using var _ = Funk.In(Funk.Kreis.Welt); if (tempel) Halteluken(dt); else Halteketten(dt);
        }
        void OnDestroy() { foreach (var l in luken) Wirkung.Ende(l.kreis); foreach (var r in reihen) foreach (var b in r.bilder) Wirkung.Ende(b); }
    }

    /// Einer, der heimgeht. Er kämpft nicht, und niemand hält ihn auf. Der Erste jeder Reihe trägt die Lampe.
    public class Heimgeher : MonoBehaviour
    {
        static readonly List<Heimgeher> alle = new(); Figur figur; List<Vector3> weg; int i; float tempo, steckt; bool sitzt, lampe; Vector3 platz; void OnEnable() => alle.Add(this); void OnDisable() => alle.Remove(this);
        /// Auf ihrem Weg bleibt es hell. Wer dort kämpft, erleidet weniger.
        public static bool ImSchein(Vector3 p) { foreach (var g in alle) if (g.lampe && (g.transform.position - p).sqrMagnitude < 25) return true; return false; }
        static Heimgeher Neu(string gestalt, Vector3 p) { var o = new GameObject(gestalt); o.transform.SetParent(Spiel.I.hallen.transform, false); o.transform.position = p; var g = o.AddComponent<Heimgeher>(); g.figur = Kleiderkammer.Zieh(gestalt, o.transform); if (g.figur.waffe) g.figur.waffe.SetActive(false); return g; }
        public static void Schicke(string gestalt, Vector3 p, List<Vector3> weg, int nr, bool lampe, int platz = -1)
        {
            var g = Neu(gestalt, p); g.weg = weg; g.tempo = 2.7f - nr * .06f; g.platz = platz >= 0 ? Spiel.I.hallen.Rastplatz(platz) : Vector3.zero; g.figur.Lauf("Gehen", 1.35f); Wirkung.Glut(p + Vector3.up * .5f, new Color(1f, .8f, .5f), 5, .3f, .4f, .8f, 1); if (!lampe || nr != 0) return;
            g.lampe = true; var l = new GameObject("Lampe").AddComponent<Light>(); l.transform.SetParent(g.transform, false); l.transform.localPosition = new Vector3(.4f, 1.9f, .5f); l.type = LightType.Point; l.color = new Color(1f, .80f, .50f); l.range = 8; l.intensity = 26; if (Spiel.I.hallen.Hat("Lampe")) Bestand.Stelle(Spiel.I.hallen.Stueckname("Lampe"), new Vector3(.32f, .75f, .28f), 0, g.transform);
        }
        public static void Sitze(string gestalt, Vector3 p) { var g = Neu(gestalt, p); g.Raste(); }
        void Raste() { sitzt = true; lampe = false; var z = Spiel.I.hallen.start + new Vector3(0, 0, 3) - transform.position; z.y = 0; if (z.sqrMagnitude > .1f) transform.rotation = Quaternion.LookRotation(z); figur.Lauf("Lauern", .5f, .5f); foreach (var l in GetComponentsInChildren<Light>()) l.enabled = false; }
        void Update()
        {
            if (sitzt) return; float dt = Time.deltaTime; if (dt <= 0) return; if (i >= weg.Count) { if (platz == Vector3.zero) { Fort(); return; } weg = new List<Vector3> { platz }; i = 0; platz = Vector3.zero; letzter = true; return; }
            var z = weg[i] - transform.position; z.y = 0; if (z.magnitude < .35f) { i++; if (i >= weg.Count && letzter) Raste(); return; } var v = z.normalized * tempo * dt; var p = Spiel.I.hallen.gitter.Bewege(transform.position, v, .3f); if ((p - transform.position).magnitude < v.magnitude * .4f) { steckt += dt; if (steckt > .3f) p = transform.position + v; } else steckt = 0; transform.position = p; transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(z), dt * 6);
            if (weit > 0 && (weit -= dt) <= 0) return; if (!letzter && platz == Vector3.zero && (p - Spiel.I.spieler.transform.position).sqrMagnitude > 800) Destroy(gameObject);
        }
        bool letzter; float weit; void Fort() { Wirkung.Rauch(transform.position + Vector3.up * .5f, new Color(.2f, .18f, .16f, .5f), 5, .4f, 1.3f); Destroy(gameObject); }
    }

    /// Der Gang, den nur kennt, wer ihn gegraben hat.
    public class Durchstieg : Ding
    {
        Vector3 hin; public override string Text => "Durch den Durchstieg gehen"; public void Richte(Vector3 vor, Vector3 nach) { hin = nach; griff = 1.6f; }
        public override bool Nutzbar => !Spiel.I.Endkampf || Spiel.I.Gesiegt; public override void Nutze(Spieler s) { Wirkung.Rauch(s.Brust, new Color(.2f, .19f, .2f, .7f), 10, .6f, 1.8f); Ton.Spiele("Tor", transform.position, .4f); Spiel.I.Versetze(hin); Wirkung.Rauch(s.Brust, new Color(.2f, .19f, .2f, .7f), 10, .6f, 1.8f); }
    }

    public partial class Hallen
    {
        /// Von einem Raum Tür um Tür bis zur Zuflucht.
        public List<Vector3> Heimweg(Raum r)
        {
            var l = new List<Vector3>(); while (r != null && r.von != null && tueren.TryGetValue(r, out var t)) { var q = t.d.x == 0 ? new Vector3(t.p.x * 2 + 2, 0, t.p.y * 2) : new Vector3(t.p.x * 2, 0, t.p.y * 2 + 2); var d = new Vector3(t.d.x, 0, t.d.y); float lang = 0; while (lang < 14 && RaumBei(q + d * (lang + .6f)) != r) lang += .5f; l.Add(q + d * (lang + 1)); l.Add(q - d * 1); r = r.von; if (r.art == Raumart.Schrein) { var a = r.Mitte; var seite = Vector3.Cross(Vector3.up, d) * 2.6f; l.Add(a + seite); } } l.Add(raeume[0].Mitte + new Vector3(0, 0, -2.6f)); return l;
        }
        /// Aus dem Kampfplatz führt der Weg der Schürer nur bis zum Tor. Dort verliert man sie aus den Augen.
        public List<Vector3> Hinaus(Raum r) { var m = r.Mitte - ringSeite * 12.6f; return new List<Vector3> { m }; }
        /// Plätze rund um das Feuer der Zuflucht.
        public Vector3 Rastplatz(int nr) { var m = raeume[0].Mitte; float w = nr * 137.5f * Mathf.Deg2Rad; return gitter.Schiebe(m + new Vector3(Mathf.Cos(w), 0, Mathf.Sin(w)) * (2.9f + nr % 3 * 1.1f), .4f); }
    }
}
