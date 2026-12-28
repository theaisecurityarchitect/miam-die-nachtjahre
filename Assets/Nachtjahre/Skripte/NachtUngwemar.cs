using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Ungwemar: drei Laternen löschen, an Wachen vorbei, die einen erst sehen müssen, und an Glocken, die besser still bleiben. Zuletzt der Schlafsaal mit vier Spieluhren und einem Lied, bei dem man nicht einschlafen darf.
    /// Räume werden über ihren Platz in h.raeume angesprochen, Wachen über eine kleine Nummer, unter der auch die Gäste ihr Auge kennen.
    public class NachtUngwemar : Nachtwerk
    {
        public enum Was { Auge, Alarm, Still, Glocke, Laeutet, Uhr, Lied, Schlaf, Geweckt, Fern, Schaukel } public static new NachtUngwemar I => Nachtwerk.I as NachtUngwemar;
        void Sage(Was w, int nr = 0, float x = 0, Vector3 p = default) => Sage((int)w, nr, p, x);
        protected override bool Bleibt(int was) => (Was)was is Was.Auge or Was.Glocke or Was.Uhr or Was.Lied or Was.Fern;

        // ------------------------------------------------------------ Aufbau
        readonly bool[] dunkel = new bool[3]; readonly Dictionary<Raum, int> viertel = new(); readonly List<(Hallen.Lichtquelle l, int v, float grund)> lampen = new(); readonly List<(Vector3 p, Quaternion q)> wiegenRuhe = new(); bool bevoelkert;
        protected override void Baue()
        {
            Vergiss(); foreach (var r in h.raeume) viertel[r] = h.Viertel(r); foreach (var l in h.lichter) { int v = Viertel(l.p); if (v >= 0 && !Enumerable.Range(1, 3).Any(i => i < h.schreine.Count && (h.schreine[i].transform.position - new Vector3(l.p.x, 0, l.p.z)).sqrMagnitude < 9)) lampen.Add((l, v, l.grund)); }
            for (int i = 0; i < h.uhren.Count; i++) uhren.Add(Spieluhr.Stelle(h, i, h.uhren[i].p, h.uhren[i].q)); foreach (var w in h.wiegen) wiegenRuhe.Add((w.localPosition, w.localRotation)); if (h.wappentuer) Wappentuer.Setze(h, h.wappentuer);
        }
        int Viertel(Vector3 p) => h.RaumNahe(p) is { } r && viertel.TryGetValue(r, out int v) ? v : -1; public bool Dunkel(Raum r) => r != null && viertel.TryGetValue(r, out int v) && v >= 0 && dunkel[v]; public bool DunkelBei(Vector3 p) { int v = Viertel(p); return v >= 0 && dunkel[v]; }
        /// Steht dort noch eine brennende Laterne in der Nähe?
        public bool ImLaternenlicht(Vector3 p) { foreach (var l in h.laternen) { if (!l.an.activeSelf) continue; var z = l.p - p; z.y = 0; if (z.sqrMagnitude < 16) return true; } for (int i = 1; i < h.schreine.Count; i++) { if (h.schreine[i].brennt) continue; var z = h.schreine[i].transform.position - p; z.y = 0; if (z.sqrMagnitude < 36) return true; } return false; }

        // ------------------------------------------------------------ Was geschieht
        protected override void Geschieht(int was, int nr, Vector3 p, float x, bool sofort)
        {
            switch ((Was)was)
            {
                case Was.Auge: Auge_(nr, Mathf.RoundToInt(p.x) | Mathf.RoundToInt(p.z) << 8, x); break;
                case Was.Alarm: { Ton.Spiele("WacheHorcht", p); Spiel.I.Wackle(.2f); if (!alarmGesagt) { alarmGesagt = true; Spiel.I.ui.Hinweis("Man hat dich gesehen. Solange keine Glocke läutet, weiß es nur dieser Raum"); } break; }
                case Was.Still: Still_(nr, x); break;
                case Was.Laeutet: { Ton.Spiele("Netzglocke", p, .45f); Spiel.I.ui.Hinweis("Jemand greift nach der Glocke"); break; }
                case Was.Glocke: if (nr < h.glocken.Count) { h.glocken[nr].gelaeutet = true; if (sofort) break; schwingt = nr; schwingT = 6; var o = h.glocken[nr].p; Ton.Spiele("Netzglocke", o); for (int i = 1; i < 4; i++) Spiel.I.Spaeter(i * 1.1f, () => Ton.Spiele("Netzglocke", o, 1 - i * .12f)); Wirkung.Zeichne(Zeichen.Welle, o, 16, Hallen.Nachtlicht * 1.6f, 1.2f); Spiel.I.Wackle(.5f); Spiel.I.ui.Titelkarte("Die Glocke läutet", "Sie kommen über die Brücken"); } break;
                case Was.Uhr: if (nr < uhren.Count) uhren[nr].Stelle(x > .5f, sofort); break; case Was.Lied: tempo = x; if (x <= 0) Muede = 0; break;
                case Was.Schlaf: { schlafBis[nr] = Time.time + Schlafzeit; if (Wer(nr) is { } k) { Ton.Spiele("Schleier", k.transform.position, .5f); Spiel.I.ui.Zahl(k.Brust + Vector3.up, nr == Netz.Nr ? "eingeschlafen" : "schläft", Weiss, true); if (nr != Netz.Nr && !schlafGesagt) { schlafGesagt = true; Spiel.I.ui.Hinweis("Stell dich daneben, dann wacht er auf"); } } break; }
                case Was.Geweckt: schlafBis.Remove(nr); if (nr == Netz.Nr) Wach(); if (Wer(nr) is { } g) Spiel.I.ui.Zahl(g.Brust + Vector3.up, "wach", new Color(1f, .9f, .6f), false); break;
                case Was.Fern: Fern_(p, sofort); break; case Was.Schaukel: schaukelT = x; break;
            }
        }

        // ------------------------------------------------------------ Augen und Kegel
        public class Blick { public int nr; public ushort gegner; public float fuell, zeigt; public Gegner g; public Sichtkegel kegel; } readonly Dictionary<int, Blick> blicke = new(); public IEnumerable<Blick> Blicke => blicke.Values; int blickNr; bool erklaert, alarmGesagt, stillGesagt;
        /// Der Wirt sagt an, wie voll ein Auge ist. −1: Sie weiß es, oder sie ist nicht mehr.
        public void Auge(Gegner g, float fuell) { if (Netz.Gast || !g.HatAuge) return; if (g.Auge_ < 0) { if (fuell < 0 || blickNr >= 140) return; g.Auge_ = blickNr++; } using var _ = Funk.In(Funk.Kreis.Welt); Sage(Was.Auge, g.Auge_, fuell, new Vector3(g.nr & 255, 0, g.nr >> 8)); } // Orte reisen nur bis 511, darum die Nummer in zwei Teilen
        void Auge_(int nr, int gegner, float fuell)
        {
            if (!blicke.TryGetValue(nr, out var b)) { if (fuell < 0) return; blicke[nr] = b = new Blick { nr = nr }; } b.gegner = (ushort)gegner; b.fuell = fuell; if (fuell >= 0) return; if (Finde(b) is { } g) g.ahnungslosFern = false; if (b.kegel) Destroy(b.kegel.gameObject); blicke.Remove(nr);
        }
        static Gegner Finde(Blick b) => b.g ? b.g : b.g = Funk.Wer(b.gegner) as Gegner; public void Erklaere() { if (erklaert) return; erklaert = true; Spiel.I.ui.Hinweis("Etwas hat sie gehört. Aus dem Kegel, bevor sich das Auge füllt"); }
        readonly List<int> weg = new();
        void Kegel(float dt, Vector3 held)
        {
            weg.Clear(); foreach (var b in blicke.Values)
            {
                var g = Finde(b); if (!g) { if (!Netz.Gast) weg.Add(b.nr); continue; } if (g.tot || g.friedlich) { weg.Add(b.nr); continue; } if (Netz.Gast) g.ahnungslosFern = true; b.zeigt = Mathf.Lerp(b.zeigt, b.fuell, dt * 10); bool nah = (g.transform.position - held).sqrMagnitude < 24 * 24 && g.Sichtbar; if (nah && !b.kegel) b.kegel = Sichtkegel.An(g); if (!b.kegel) continue; b.kegel.fuell = b.zeigt; float weit = (g.anfuehrer ? 10.5f : Gegner.Sichtgrund) * (DunkelBei(g.transform.position) ? .5f : 1); b.kegel.Zeige(dt, weit, nah);
            }
            foreach (int n in weg) { var b = blicke[n]; if (b.kegel) Destroy(b.kegel.gameObject); blicke.Remove(n); }
        }

        // ------------------------------------------------------------ Alarm und Stille (rechnet der Wirt)
        readonly HashSet<Raum> laut = new(), betreten = new(), bezahlt = new(); public bool Laut(Raum r) => laut.Contains(r);
        /// Ein Raum weiß es. Alle darin kämpfen, die Glockenmagd läuft los.
        public void Alarm(Raum r, Vector3 p) { if (Netz.Gast) return; using var _ = Funk.In(Funk.Kreis.Welt); bool neu = laut.Add(r); var wo = Kaempe.Naechster(p).transform.position; foreach (var g in Gegner.Alle.ToArray()) if (g.raum == r && !g.tot) g.Weiss(wo); if (neu) Sage(Was.Alarm, h.raeume.IndexOf(r), 0, p); }
        /// Wer bis in die Mitte kommt und wieder geht, ohne dass ein Auge voll wird, bekommt, was der Kampf wert gewesen wäre.
        void Stille()
        {
            foreach (var r in h.raeume)
            {
                if (r.art is Raumart.Zuflucht or Raumart.Mutter || laut.Contains(r) || bezahlt.Contains(r)) continue; if (Dabei(r.Mitte, 3.6f) > 0) betreten.Add(r); if (!betreten.Contains(r)) continue; bool drin = false; foreach (var k in Kaempe.Alle) if (!k.tot && h.RaumBei(k.transform.position) == r) drin = true; if (drin) continue;
                bezahlt.Add(r); float wert = 0; foreach (var g in Gegner.Alle) if (g.raum == r && g.Ahnungslos && !g.tot && !g.friedlich) wert += g.d.ep * (g.elite != null ? 5 : 1); if (wert > 0) Sage(Was.Still, h.raeume.IndexOf(r), wert);
            }
        }
        void Still_(int raum, float wert) { if (raum >= h.raeume.Count) return; var r = h.raeume[raum]; foreach (var g in Gegner.Alle) if (!g.tot && (g.raum == r || g.raum == null && h.RaumBei(g.transform.position) == r)) g.Bezahlt = true; Spiel.I.Stillelohn(wert); if (!stillGesagt) { stillGesagt = true; Spiel.I.ui.Hinweis("Niemand hat dich gesehen. Das zählt so viel wie ein Sieg"); } }

        // ------------------------------------------------------------ Glocken
        int schwingt = -1; float schwingT; public Hallen.Netzglocke Glocke(Raum r) => h.glocken.Find(g => g.raum == r); public void Laeutet(Hallen.Netzglocke g) => Sage(Was.Laeutet, h.glocken.IndexOf(g), 0, g.p);
        /// Zwei Wellen über die Brücken. Verloren ist damit nichts, es wird nur lauter.
        public void Laeute(Hallen.Netzglocke g)
        {
            if (g.gelaeutet) return; laut.Add(g.raum); Sage(Was.Glocke, h.glocken.IndexOf(g)); for (int w = 0; w < 2; w++) { int k = w; Spiel.I.Spaeter(1.6f + w * 12.5f, () => { if (this && !Spiel.I.Endkampf && !Spiel.I.Gesiegt) Welle(g.raum, k); }); }
        }
        void Welle(Raum r, int nr)
        {
            var tore = h.Eingaenge(r); if (tore.Count == 0) return; int n = 4 + 2 * Kaempe.Alle.Count + nr; for (int i = 0; i < n; i++) { var p = tore[i % tore.Count] + new Vector3(Random.Range(-1.2f, 1.2f), 0, Random.Range(-1.2f, 1.2f)); string id = nr == 1 && i == 0 ? "betfrau" : i % 4 == 1 ? "brueckenwache" : i % 4 == 3 ? "hausdolch" : "gassenbrut"; Spiel.I.Spaeter(.25f * i, () => { if (!this || Spiel.I.Endkampf) return; Wirkung.Rauch(p + Vector3.up * .4f, new Color(.12f, .09f, .20f, .7f), 6, .5f, 1.4f); var g = Gegner.Setze(Daten.I.Gegner(id), G.Schiebe(p, .5f), null); g.Wecke(); Spiel.I.Gegnerzahl++; }); }
        }
        void Bevoelkere()
        {
            bevoelkert = true; var d = Daten.I.Gegner("glockenmagd"); foreach (var g in h.glocken) { var o = h.FreierOrt(g.raum, 2); for (int i = 0; i < 20 && (o - g.p).sqrMagnitude < 30; i++) o = h.FreierOrt(g.raum, 2); Gegner.Setze(d, o, g.raum); Spiel.I.Gegnerzahl++; } Spiel.I.StadtBeginnt();
        }

        // ------------------------------------------------------------ Laternen
        /// Ein Viertel wird dunkel. Aus dem Stand der Laternen abgelesen, darum stimmt es auch für Nachzügler.
        void Viertelwechsel()
        {
            for (int v = 0; v < 3 && v + 1 < h.schreine.Count; v++)
            {
                if (dunkel[v] || !h.schreine[v + 1].brennt) continue; dunkel[v] = true; var mitte = h.schreine[v + 1].transform.position; foreach (var (l, w, grund) in lampen) { if (w != v) continue; float t = Verzug(l.p, mitte); var q = l; if (t <= 0) q.grund = grund * .20f; else Spiel.I.Spaeter(t, () => q.grund = grund * .20f); }
                foreach (var l in h.laternen) { if (Viertel(l.p) != v) continue; var q = l; void Aus(bool laut) { if (!q.an) return; q.an.SetActive(false); q.aus.SetActive(true); if (laut) { Ton.Spiele("LaterneAus", q.p, .35f); Wirkung.Rauch(q.p + Vector3.up * 2.1f, new Color(.2f, .2f, .28f, .6f), 4, .2f, .9f); } } float t = Verzug(l.p, mitte); if (t <= 0) Aus(false); else Spiel.I.Spaeter(t, () => { if (this) Aus(true); }); }
            }
        }
        float seit; float Verzug(Vector3 p, Vector3 m) => seit < 1.5f ? 0 : .5f + (p - m).magnitude * .035f; float fernWarte = 6; bool fernGesagt;

        // ------------------------------------------------------------ Der Fernblick
        Transform tempel; Transform gestalt; float fernT = -1, nahSonst = .3f; const float Ferndauer = 7;
        void Ausschau(float dt, Vector3 held)
        {
            if (fernGesagt || Spiel.I.Flammen < 1 || Spiel.I.Endkampf || Kaempe.AlleTot) return; fernWarte -= dt; if (fernWarte > 0) return; if (Spiel.I.ui.Offen || Spiel.I.ui.Fragt || Gegner.Alle.Exists(g => g.wach && !g.tot && !g.friedlich && !g.Ahnungslos && (g.transform.position - held).sqrMagnitude < 256)) { fernWarte = 1.5f; return; }
            var no = new Vector3(1, 0, 1).normalized; foreach (float w in new[] { 0f, 25, -25, 50, -50, 80, -80, 105, -105 }) for (float s = 14; s < 38; s += 3) { var p = held + Quaternion.Euler(0, w, 0) * no * s; if (!h.Nichts(p, 4)) continue; fernGesagt = true; Sage(Was.Fern, 0, 0, p); return; } fernWarte = 3;
        }
        const float Tief = -5.5f; static Vector3 Blickpunkt(Vector3 p) { var ab = Spiel.I.kamera.transform.forward; ab.y = 0; return p - ab.normalized * (-Tief / 1.23f - 2); }
        /// Ein Tempel an Fäden, tief über dem Nichts. Einmal steht dort jemand und sieht herüber. Mehr sieht man von ihr nicht.
        void Fern_(Vector3 p, bool sofort)
        {
            fernGesagt = true; if (tempel) return; tempel = new GameObject("Tempel im Nichts").transform; tempel.SetParent(h.transform, false); tempel.localPosition = p + Vector3.up * Tief; var zu = -Spiel.I.kamera.transform.forward; zu.y = 0; tempel.localRotation = Quaternion.LookRotation(-zu.normalized);
            void Teil(string t, Vector3 o, float gier, float g) { if (h.Hat(t)) Bestand.Stelle(h.Stueckname(t), o, gier, tempel, g); } for (int x = -1; x < 2; x++) for (int y = -1; y < 2; y++) Teil("BodenA", new Vector3(x * 2, 0, y * 2), 0, 1); Teil("Seidenhaus", new Vector3(0, 0, 1.6f), 0, 1.25f); Teil("Saeule", new Vector3(-2.7f, 0, -1.8f), 0, 1); Teil("Saeule", new Vector3(2.7f, 0, -1.8f), 0, 1); Teil("Netz", new Vector3(-2.9f, 2.6f, .6f), 90, 1.2f); Teil("Netz", new Vector3(2.9f, 2.6f, .6f), 90, 1.2f);
            foreach (var (o, f) in new[] { (new Vector3(-2.2f, 3f, -2.6f), Hallen.Nachtlicht), (new Vector3(2.2f, 3f, -2.6f), Hallen.Pilz) }) { var l = new GameObject("Schein").AddComponent<Light>(); l.transform.SetParent(tempel, false); l.transform.localPosition = o; l.type = LightType.Point; l.color = f; l.intensity = 42; l.range = 11; } if (sofort) return;
            gestalt = new GameObject("Die Gestalt").transform; gestalt.SetParent(tempel, false); gestalt.localPosition = new Vector3(0, .02f, -2.1f); gestalt.localRotation = Quaternion.Euler(0, 180, 0); gestalt.localScale = Vector3.one * 1.25f; var figur = Kleiderkammer.Zieh("Nachtelbpriesterin", gestalt); if (figur.waffe) figur.waffe.SetActive(false); figur.Tonung(new Color(.34f, .30f, .44f)); figur.Lauf("Stehen");
            fernT = 0; nahSonst = Spiel.I.kamera.nearClipPlane; Spiel.I.Schau(Blickpunkt(p), Ferndauer - 1.6f); Ton.Spiele("Kluftsog", p, .6f); Spiel.I.ui.Hinweis("Drüben hängt ein Tempel an Fäden. Jemand steht dort und sieht herüber"); var ge = gestalt; Spiel.I.Spaeter(Ferndauer + 1, () => { if (ge) Destroy(ge.gameObject); });
        }

        // ------------------------------------------------------------ Der Schlafsaal: Spieluhren und Lied
        public const float Schlafzeit = 1.5f; static readonly Color Weiss = new(.90f, .88f, 1f); readonly List<Spieluhr> uhren = new(); public IReadOnlyList<Spieluhr> Uhren => uhren; public int Laufend => uhren.Count(u => u.An); float tempo, liedT, schaukelT, schaukel; public float Tempo => tempo; readonly Dictionary<int, float> schlafBis = new(); bool schlafGesagt, liedGesagt;
        /// Wie weit das Lied den eigenen Helden schon hat, 0 bis 1.
        public float Muede { get; private set; } public bool Singt => tempo > 0 && Spiel.I.Endkampf; bool Schlaeft(int nr) => schlafBis.TryGetValue(nr, out float t) && Time.time < t;
        public override void Kampfbeginn() { for (int i = 0; i < uhren.Count; i++) Sage(Was.Uhr, i, 1); Sage(Was.Lied, 0, 1); }
        /// Die zweite Strophe: doppelt so schnell, und zwei Uhren laufen wieder an.
        public void Strophe(float dauer) { liedT = dauer; Sage(Was.Lied, 0, 2); int n = 0; foreach (var u in uhren.Where(u => !u.An).OrderBy(_ => Random.value).ToList()) if (n++ < 2) Sage(Was.Uhr, u.Nr, 1); } public void Schaukle(float dauer) => Sage(Was.Schaukel, 0, dauer);
        public void Verstumme() { Sage(Was.Lied, 0, 0); foreach (var u in uhren) if (u.An) Sage(Was.Uhr, u.Nr, 0); }
        public override void Bitte(byte von, int was, int nr) { if ((Was)was == Was.Schlaf && Singt) { using var _ = Funk.In(Funk.Kreis.Welt); Sage(Was.Schlaf, von); } }
        void Wach() { var s = Spiel.I.spieler; s.wankT = s.fesselT = 0; Muede = Mathf.Min(Muede, .3f); }
        void Lied(float dt)
        {
            var s = Spiel.I.spieler; if (!Singt || s.tot) { Muede = Mathf.MoveTowards(Muede, 0, dt * .5f); return; } using var _ = Funk.In(Funk.Kreis.Held); int n = Laufend; Muede = Mathf.Clamp01(Muede + dt * (n > 0 ? tempo * n / 4f / 22 : -.05f)); if (Muede > .45f && !liedGesagt) { liedGesagt = true; using var _aus = Funk.In(Funk.Kreis.Aus); Spiel.I.ui.Hinweis("Das Lied macht müde. Halt die Spieluhren an den Wänden an"); }
            if (Muede >= .7f) s.langsamT = Mathf.Max(s.langsamT, .25f); if (Muede > .5f && Random.value < dt * 5 * Muede) { using var _aus = Funk.In(Funk.Kreis.Aus); Wirkung.Glut(s.Brust + Vector3.up * .8f, Weiss * .7f, 1, .4f, .16f, 1.4f, .5f); }
            if (Muede < 1 || Schlaeft(Netz.Nr)) return; Muede = .35f; s.wankT = Mathf.Max(s.wankT, Schlafzeit); s.fesselT = Mathf.Max(s.fesselT, Schlafzeit); s.langsamT = Mathf.Max(s.langsamT, 3); schlafBis[Netz.Nr] = Time.time + Schlafzeit; Wuensche((int)Was.Schlaf, Netz.Nr);
        }
        /// Nur beim Wirt: Uhren anhalten, wieder anlaufen lassen, Schlafende wecken, die neben einem Wachen liegen.
        void Saal(float dt)
        {
            if (tempo > 1 && (liedT -= dt) <= 0) Sage(Was.Lied, 0, 1); foreach (var u in uhren) if (u.Takt(dt, Singt ? Dabei(u.transform.position, 2f) : 0, Singt) is { } an) Sage(Was.Uhr, u.Nr, an ? 1 : 0);
            foreach (var k in Kaempe.Alle) { int nr = Nr(k); if (!Schlaeft(nr) || schlafBis[nr] - Time.time > Schlafzeit - .35f) continue; foreach (var x in Kaempe.Alle) { if (x == k || x.tot || Schlaeft(Nr(x))) continue; var z = x.transform.position - k.transform.position; z.y = 0; if (z.sqrMagnitude < 2.5f * 2.5f) { Sage(Was.Geweckt, nr); return; } } }
        }
        void Wiegen(float dt)
        {
            schaukelT -= dt; schaukel = Mathf.MoveTowards(schaukel, schaukelT > 0 ? 17 : Singt ? 5 + 3 * tempo : 1.4f, dt * 14); float t = Time.time * (1.5f + .4f * Mathf.Min(tempo, 2)); if (h.wiegen.Count == 0 || (h.wiegen[0].position - Spiel.I.spieler.transform.position).sqrMagnitude > 50 * 50) return;
            for (int i = 0; i < h.wiegen.Count; i++) { var w = h.wiegen[i]; if (!w) continue; var (p, q) = wiegenRuhe[i]; var d = q * Quaternion.Euler(0, 0, Mathf.Sin(t + i * 1.7f) * schaukel * .55f); const float Hoch = 4.3f; w.localRotation = d; w.localPosition = p + Vector3.up * Hoch - d * Vector3.up * Hoch; }
        }

        // ------------------------------------------------------------ Takt
        public override void Takt(float dt, Vector3 held)
        {
            Viertelwechsel(); seit += dt; Kegel(dt, held); Lied(dt); Wiegen(dt); foreach (var u in uhren) u.Zeige(dt); Luft(dt, held);
            if (schwingT > 0) { schwingT -= dt; if (schwingt >= 0) h.glocken[schwingt].bild.localEulerAngles = new Vector3(Mathf.Sin(schwingT * 5.7f) * 7 * Mathf.Clamp01(schwingT / 3), h.glocken[schwingt].bild.localEulerAngles.y, 0); }
            if (fernT >= 0) { fernT += dt; float k = Mathf.SmoothStep(0, 1, fernT / 1.2f) * Mathf.SmoothStep(0, 1, (Ferndauer - fernT) / 1.4f); float weit = Grafik.Aufhellen ? 1.3f : 1; RenderSettings.fogStartDistance = Mathf.Lerp(14, 26, k) * weit; RenderSettings.fogEndDistance = Mathf.Lerp(40, 80, k) * weit; 
                // Häuser und Mauern vor der Kamera werden weggeschnitten, sonst sieht man ein Dach statt des Tempels
                Spiel.I.kamera.nearClipPlane = Mathf.Lerp(nahSonst, 1.02f * Spiel.I.kamera.transform.position.y, k * 1.6f - .3f); if (fernT > Ferndauer) { fernT = -1; Spiel.I.kamera.nearClipPlane = nahSonst; } }
            if (Netz.Gast) return; using var _ = Funk.In(Funk.Kreis.Welt); if (!bevoelkert) Bevoelkere(); if (Kaempe.AlleTot) return; Stille(); Saal(dt); Ausschau(dt, held);
        }
        void Luft(float dt, Vector3 p) { if (Random.value > dt * 3.5f) return; var q = Random.insideUnitCircle * 10; Wirkung.Glut(p + new Vector3(q.x, Random.Range(-1f, 3.6f), q.y), (DunkelBei(p) ? new Color(.40f, .38f, .62f) : Random.value < .5f ? Hallen.Pilz : Hallen.Nachtlicht) * .8f, 1, .1f, .055f, 3f, .22f); }

        // ------------------------------------------------------------ Licht
        public static void Licht()
        {
            float hell = Grafik.Aufhellen ? 1.7f : 1, weit = Grafik.Aufhellen ? 1.3f : 1; RenderSettings.ambientSkyColor = new Color(.10f, .07f, .16f) * hell; RenderSettings.ambientEquatorColor = new Color(.08f, .07f, .11f) * hell; RenderSettings.ambientGroundColor = new Color(.03f, .03f, .06f) * hell; var f = new Color(.020f, .012f, .034f); RenderSettings.fogColor = Spiel.I.kamera.backgroundColor = f; RenderSettings.fogStartDistance = 14 * weit; RenderSettings.fogEndDistance = 40 * weit;
            var mond = Spiel.I.mond; mond.color = new Color(.60f, .52f, 1f); mond.intensity = .42f * hell; mond.transform.rotation = Quaternion.Euler(64, 20, 0);
        }
        protected override void OnDestroy() { base.OnDestroy(); if (fernT >= 0 && Spiel.I && Spiel.I.kamera) Spiel.I.kamera.nearClipPlane = nahSonst; foreach (var b in blicke.Values) if (b.kegel) Destroy(b.kegel.gameObject); }
    }

    /// Eine Spieluhr der Amme. Wer einen Augenblick danebensteht, hält sie an. Nach einer Weile zieht sie sich wieder auf.
    public class Spieluhr : MonoBehaviour
    {
        const float Halten = .8f, Ruhe = 27; public int Nr { get; private set; } public bool An { get; private set; } public float Halt { get; private set; } float ruhe; Transform bild; AudioSource ton; object kreis; float laut, dreh; static readonly Color Schein = new(1f, .80f, .52f);
        public static Spieluhr Stelle(Hallen h, int nr, Vector3 p, Quaternion q)
        {
            var o = new GameObject("Spieluhr"); o.transform.SetParent(h.transform, false); o.transform.SetLocalPositionAndRotation(p, q); var s = o.AddComponent<Spieluhr>(); s.Nr = nr; if (h.Hat("Spieluhr")) s.bild = Bestand.Stelle(h.Stueckname("Spieluhr"), Vector3.zero, 180, o.transform, 2.1f).transform; s.ton = o.AddComponent<AudioSource>(); s.ton.playOnAwake = false; s.ton.loop = true; s.ton.spatialBlend = .8f; s.ton.minDistance = 4; s.ton.maxDistance = 26; s.ton.rolloffMode = AudioRolloffMode.Linear; s.ton.dopplerLevel = 0; s.ton.volume = 0;
            var k = System.Array.Find(Bestand.I.klaenge, x => x.name == "Spieluhr"); if (k != null && k.clips.Length > 0) { s.ton.clip = k.clips[0]; s.laut = k.laut; } return s;
        }
        public void Stelle(bool an, bool sofort)
        {
            Halt = 0; if (An == an) return; An = an; ruhe = 0; var p = transform.position; if (an) { kreis = Wirkung.Zeichne(Zeichen.Siegel, p, 2f, Schein * .8f, 1, 0, 0, 0, null, true); if (ton.clip) { ton.time = Nr * 2.1f % ton.clip.length; ton.Play(); } return; }
            Wirkung.Ende(kreis); kreis = null; ton.Stop(); if (sofort) return; Ton.Spiele("SpieluhrAus", p); Wirkung.Funken(p + Vector3.up * .6f, Schein * 1.6f, 12, 4); Spiel.I.ui.Zahl(p + Vector3.up * 1.6f, "still", Schein, false);
        }
        /// Beim Wirt. null: Es bleibt, wie es ist.
        public bool? Takt(float dt, int da, bool singt)
        {
            if (!singt) return null; if (!An) { ruhe += da > 0 ? 0 : dt; return ruhe > Ruhe ? true : null; } Halt = Mathf.Max(0, Halt + (da > 0 ? dt * (1 + .5f * (da - 1)) : -dt)); return Halt >= Halten ? false : null;
        }
        public void Zeige(float dt)
        {
            if (!An) return; ton.volume = Mathf.MoveTowards(ton.volume, .55f * laut * Ton.LautKlang, dt); ton.pitch = Mathf.MoveTowards(ton.pitch, NachtUngwemar.I is { } w && w.Tempo > 1 ? 1.5f : 1, dt); dreh += dt; if (bild) bild.localRotation = Quaternion.Euler(0, 180 + Mathf.Sin(dreh * 2.4f) * 4, 0); if (Random.value < dt * 3) Wirkung.Glut(transform.position + Vector3.up * .9f, Schein, 1, .3f, .12f, 1.3f, .7f);
        }
        void OnDestroy() => Wirkung.Ende(kreis);
    }

    /// Die Tür mit dem Zeichen von oben. Jeder sieht dort sein eigenes Haus, wenn Verwandte unten geblieben sind.
    public class Wappentuer : Ding
    {
        static readonly string[] Unten = { "laurisse", "tarion", "ondion", "taurendil", "narendur", "falmandil" }; bool eigenes, gesehen; Haus haus; public override string Text => "Das Wappen ansehen"; public override bool Nutzbar => !gesehen;
        public static void Setze(Hallen h, Transform tuer)
        {
            var o = new GameObject("Wappentür"); o.transform.SetParent(h.transform, false); var p = tuer.localPosition + tuer.localRotation * Vector3.back * 1.5f; p.y = 0; o.transform.localPosition = p; var w = o.AddComponent<Wappentuer>(); w.griff = 1; string id = Spiel.I.held.haus; w.eigenes = System.Array.IndexOf(Unten, id) >= 0; w.haus = Daten.I.HausVon(w.eigenes ? id : "tarion"); Wappennetz.Haenge(tuer, w.haus, .30f);
        }
        public override void Nutze(Spieler s)
        {
            gesehen = true; Ton.Spiele("Segen", transform.position, .5f); Spiel.I.held.MitEigenem(() => Spiel.I.held.Merke("tuer_gesehen")); Spiel.I.ui.Lies(eigenes ? "Stimme Wappentür" : "Stimme Wappentür2", eigenes ? $"An der Tür hängt das Zeichen deines Hauses. Jemand hat es sauber nachgestickt und eine Spinne darübergesetzt. Drinnen lacht jemand, und du kennst das Lachen aus deiner Familie." : $"An der Tür hängt das Wappen von {haus.name}, sauber nachgestickt, mit einer Spinne darüber. Oben sagt man, von denen sei keiner mehr übrig."); Spiel.I.Sichern();
        }
    }
}
