using System.Collections.Generic;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Was sich in einem Ort von Akt IX außer Feinden verändert. Jeder Ort hat sein eigenes Werk und erbt davon: Nandemar steht in NachtNandemar.cs.
    /// Gerechnet wird bei dem, der eröffnet hat. Sage() teilt es allen mit, Geschieht() zeigt es, und was bleibt (Bleibt), bekommt auch, wer später dazukommt.
    /// Ein neuer Ort braucht: eine Zeile in Beginne, eine Klasse mit Baue, Geschieht und Takt, seinen Endgegner in Nachtherr.Stelle und sein Licht in Licht().
    [Unity.Scripting.LifecycleManagement.AutoStaticsCleanup] public abstract class Nachtwerk : MonoBehaviour
    {
        protected Hallen h; protected Gitter G => h.gitter; public static Nachtwerk I => Spiel.I && Spiel.I.hallen ? Spiel.I.hallen.nacht : null; public static bool Ort(string id) => id is "nandemar" or "spiegel" or "ungwemar";
        public static void Beginne(Hallen h)
        {
            Nachtwerk w = Spiel.I.Ge.id switch { "nandemar" => h.gameObject.AddComponent<NachtNandemar>(),
                "spiegel" => h.gameObject.AddComponent<NachtSpiegel>(),
                "ungwemar" => h.gameObject.AddComponent<NachtUngwemar>(), _ => null }; if (!w) return; w.h = h; h.nacht = w; using var _ = Funk.In(Funk.Kreis.Aus); w.Baue();
        }
        /// Das Licht eines Ortes, bevor etwas geschehen ist. false: Der Ort hat noch keines.
        public static bool Grundlicht(string ort)
        {
            if (ort == "spiegel") { NachtSpiegel.Licht(); return true; }
            if (ort == "ungwemar") { NachtUngwemar.Licht(); return true; } if (ort != "nandemar") return false; NachtNandemar.Licht(0, 0); return true;
        }

        // ------------------------------------------------------------ Was ein Ort selbst festlegt
        protected abstract void Baue(); protected abstract void Geschieht(int was, int nr, Vector3 p, float x, bool sofort);
        /// Läuft bei jedem, einmal je Bild, solange die Halle steht.
        public abstract void Takt(float dt, Vector3 held);
        /// Behält den letzten Stand je Nummer für alle, die später dazukommen.
        protected abstract bool Bleibt(int was);
        /// Ein Schrein ist angegangen. Läuft bei jedem.
        public virtual void Brennt(Schrein s) { }
        /// Hat dieser Schrein schon einmal gebrannt? Dann gibt es keine Beute mehr.
        public virtual bool War(Schrein s) => false;
        /// Alle drei brennen, das Tor geht auf. Läuft bei jedem.
        public virtual void Vollbracht() { }
        /// Der Endgegner tritt auf. Nur bei dem, der eröffnet hat.
        public virtual void Kampfbeginn() { }
        /// Ein Gast bittet um etwas. was und nr legt der Ort fest.
        public virtual void Bitte(byte von, int was, int nr) { }

        /// Der eigene Held hat eine Fähigkeit gewirkt.
        public virtual void Gewirkt(Faehigkeit f) { }
        /// Wer etwas Schweres trägt, ist langsamer.
        public virtual float Last => 1;

        // ------------------------------------------------------------ Ansagen
        readonly List<(int was, int nr, Vector3 p, float x)> stand = new(); const int ZoneAuf = 200, ZoneZu = 201, Loch = 202;
        public void Sage(int was, int nr = 0, Vector3 p = default, float x = 0) { if (Netz.Gast) return; Spiel.I.Melde(Anlass.Nachtwerk, q => q.B(was).B(nr).V(p).F(x)); Tu(was, nr, p, x, false); }
        public void Hoere(Puffer q) => Tu(q.B(), q.B(), q.V(), q.F(), false);
        void Tu(int was, int nr, Vector3 p, float x, bool sofort)
        {
            using var _ = Funk.In(Funk.Kreis.Aus); if (was < 200 && Bleibt(was)) { stand.RemoveAll(s => s.was == was && s.nr == nr); stand.Add((was, nr, p, x)); }
            switch (was) { case ZoneAuf: Webe_(nr, p, x); break; case ZoneZu: Reisst(nr); break; case Loch: Loch_(p); break; default: Geschieht(was, nr, p, x, sofort); break; }
        }
        public void Schreibe(Puffer q) { q.B(stand.Count); foreach (var (was, nr, p, x) in stand) q.B(was).B(nr).V(p).F(x); q.B(zonen.Count); foreach (var z in zonen) q.B(z.nr).V(z.p).F(Quaternion.LookRotation(z.r).eulerAngles.y).F(z.t); }
        public static void Lies(Puffer q, Nachtwerk w) { for (int k = q.B(); k > 0; k--) { int was = q.B(), nr = q.B(); var p = q.V(); float x = q.F(); if (w) w.Tu(was, nr, p, x, true); } for (int k = q.B(); k > 0; k--) { int nr = q.B(); var p = q.V(); float gier = q.F(), t = q.F(); if (w) { w.Webe_(nr, p, gier); w.zonen[^1].t = t; } } }
        /// Bittet den Wirt oder tut es gleich, wenn man selbst der Wirt ist.
        public void Wuensche(int was, int nr) { if (Netz.Gast) Netz.Neu(Post.Bitte).B((int)Wunsch.Nachtwerk).B(was).B(nr).Fest(); else Bitte(Netz.Nr, was, nr); }
        public static byte Nr(Kaempe k) => k is Mitspieler m ? m.wer.nr : Netz.Nr; public static Kaempe Wer(int nr) { foreach (var k in Kaempe.Alle) if (Nr(k) == nr) return k; return null; }
        /// Wie viele stehen dort und leben.
        protected static int Dabei(Vector3 p, float r) { int n = 0; foreach (var k in Kaempe.Alle) { if (k.tot) continue; var z = k.transform.position - p; z.y = 0; if (z.sqrMagnitude < r * r) n++; } return n; }

        // ------------------------------------------------------------ Zonen ohne Licht
        class Zone_ { public int nr; public Vector3 p, r; public float t, dauer; public int loecher; public float Da => Mathf.Clamp01(t * 1.4f) * Mathf.Clamp01((dauer - t) * 1.4f); public Vector3 Ort => p + r * (t * Wandert); }
        public const float Zonenradius = 5, Zonendauer = 12, Wandert = .55f; const int Hoechstens = 6, Loecher = 12; readonly List<Zone_> zonen = new(); readonly List<(Vector3 p, float t)> loecher = new(); byte zonenNr; float lochRuhe; readonly Vector4[] zv = new Vector4[Hoechstens], lv = new Vector4[Loecher];
        static readonly int Ort_ = Shader.PropertyToID("_DunkelOrt"), Loch__ = Shader.PropertyToID("_DunkelLoch"), Zahl = Shader.PropertyToID("_DunkelZahl"), Lochzahl = Shader.PropertyToID("_DunkelLochzahl"), Tief = Shader.PropertyToID("_DunkelTief"); public int Zonenzahl => zonen.Count;
        /// Webt eine Zone, die langsam in die Richtung wandert. Gibt ihre Nummer zurück.
        public int Webe(Vector3 p, Vector3 richtung) { zonenNr = (byte)(zonenNr % 250 + 1); Sage(ZoneAuf, zonenNr, p, richtung.sqrMagnitude > .01f ? Quaternion.LookRotation(richtung).eulerAngles.y : Random.value * 360); return zonenNr; }
        public void Zerreisse(int nr) { if (zonen.Exists(z => z.nr == nr)) Sage(ZoneZu, nr); }
        void Webe_(int nr, Vector3 p, float gier) { if (zonen.Count >= Hoechstens) zonen.RemoveAt(0); zonen.Add(new Zone_ { nr = nr, p = p, r = Quaternion.Euler(0, gier, 0) * Vector3.forward, dauer = Zonendauer }); Ton.Spiele("Zauber_dunkel", p, .7f); if (!zoneGesagt) { zoneGesagt = true; Spiel.I.ui.Hinweis("Eine Zone ohne Licht. Feuer und Licht reißen Löcher hinein"); } }
        void Reisst(int nr) { var z = zonen.Find(x => x.nr == nr); if (z == null) return; z.t = Mathf.Max(z.t, z.dauer - .7f); Ton.Spiele("Schleier", z.Ort, .6f); }
        void Loch_(Vector3 p) { if (loecher.Count >= Loecher) loecher.RemoveAt(0); loecher.Add((p, 5)); Wirkung.Glut(p + Vector3.up * .6f, new Color(1f, .82f, .5f), 8, .9f, .6f, .6f, 1.4f); }
        [System.NonSerialized] static bool zoneGesagt; protected static void Vergiss() => zoneGesagt = false;
        public bool ImDunkel(Vector3 p, float luft = 0) { foreach (var z in zonen) { var d = z.Ort - p; d.y = 0; if (z.Da > .5f && d.sqrMagnitude < (Zonenradius + luft) * (Zonenradius + luft)) { bool offen = false; foreach (var (q, _) in loecher) { var e = q - p; e.y = 0; if (e.sqrMagnitude < 4) { offen = true; break; } } if (!offen) return true; } } return false; }
        /// Licht oder Feuer an dieser Stelle. Wo keine Zone liegt, geschieht nichts.
        public static void Reisse(Vector3 p, string element) { if (element is not ("licht" or "feuer")) return; var w = I; if (!w || w.zonen.Count == 0 || Time.time < w.lochRuhe || !w.ImDunkel(p)) return; w.lochRuhe = Time.time + .3f; if (Netz.Gast) { Netz.Neu(Post.Bitte).B((int)Wunsch.Loch).V(p).Fest(); return; } w.Reisse_(p); }
        public void Reisse_(Vector3 p) { foreach (var z in zonen) { var d = z.Ort - p; d.y = 0; if (d.magnitude < Zonenradius + .5f && ++z.loecher == 5) { Sage(ZoneZu, z.nr); break; } } Sage(Loch, 0, new Vector3(p.x, 0, p.z)); }

        protected virtual void Update()
        {
            float dt = Time.deltaTime; if (dt <= 0 || !Spiel.I.InHalle || Spiel.I.Pausiert) return; for (int i = zonen.Count - 1; i >= 0; i--) { var z = zonen[i]; z.t += dt; if (z.t >= z.dauer) { zonen.RemoveAt(i); continue; } if (Random.value < dt * 14) { var q = Random.insideUnitCircle * Zonenradius; Wirkung.Rauch(z.Ort + new Vector3(q.x, .3f, q.y), new Color(.05f, .04f, .10f, .5f), 1, .3f, 2.2f, 1.3f); } }
            for (int i = loecher.Count - 1; i >= 0; i--) { var l = loecher[i]; l.t -= dt; if (l.t <= 0) loecher.RemoveAt(i); else loecher[i] = l; } if (zonen.Count > 0) Augen();
        }
        /// Im Dunkeln sieht man von ihnen nur die Augen.
        void Augen()
        {
            using var _ = Funk.In(Funk.Kreis.Aus); var c = new Color(1f, .10f, .06f) * 2.4f; foreach (var g in Gegner.Alle) { if (g.tot || g.friedlich || !g.wach || !g.Sichtbar || !ImDunkel(g.transform.position, .3f)) continue; var t = g.transform; bool s = g.spinne; float w = s ? .10f * g.d.groesse * 2 : .045f; var o = s ? t.position + Vector3.up * g.spinne.Hoehe * 1.02f + t.forward * g.d.groesse * .55f : t.position + t.up * (1.66f * t.localScale.y) + t.forward * .14f; for (int k = -1; k < 2; k += 2) Wirkung.Glut(o + t.right * (k * w), c, 1, 0, s ? .16f : .11f, .08f, 0); }
        }
        protected virtual void LateUpdate()
        {
            for (int i = 0; i < zonen.Count; i++) { var z = zonen[i]; var o = z.Ort; zv[i] = new Vector4(o.x, o.z, Zonenradius, z.Da); } for (int i = 0; i < loecher.Count; i++) { var (p, t) = loecher[i]; lv[i] = new Vector4(p.x, p.z, 2.3f, Mathf.Clamp01(t)); }
            Shader.SetGlobalInteger(Zahl, zonen.Count); Shader.SetGlobalInteger(Lochzahl, loecher.Count); if (zonen.Count == 0) return; Shader.SetGlobalVectorArray(Ort_, zv); Shader.SetGlobalVectorArray(Loch__, lv); Shader.SetGlobalFloat(Tief, Grafik.Aufhellen ? .62f : .94f);
        }
        protected virtual void OnDestroy() => Shader.SetGlobalInteger(Zahl, 0);
    }

    public partial class Hallen { [System.NonSerialized] public Nachtwerk nacht; }
}
