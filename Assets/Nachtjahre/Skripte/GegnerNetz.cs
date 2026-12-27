using System;
using UnityEngine;

namespace Nachtjahre
{
    /// Feinde in der gemeinsamen Halle. Gerechnet werden sie bei dem, der eröffnet hat. Bei den Gästen steht nur der Körper: Er folgt den Meldungen, und was ihn trifft, wird zurückgemeldet.
    public partial class Gegner
    {
        [NonSerialized] public bool fern; public override bool Fern => fern; bool gemeldet; Gleiter gleiter; Vector3 zuletzt; float lebenBis; readonly float[] uhrVor = new float[7]; Vector3 geschoben;
        /// Mehr Helden, zähere Feinde
        public static float Zaehigkeit(int helden) => 1 + .65f * (helden - 1); [NonSerialized] float zaeh = 1;
        void Haerte() { if (fern || tot) return; float soll = Zaehigkeit(Netz.An ? Netz.Runde.Count : 1); if (Mathf.Approximately(soll, zaeh)) return; float m = soll / zaeh; zaeh = soll; maxLeben *= m; leben *= m; }
        public static void AlleHaerten() { foreach (var g in Alle) g.Haerte(); }

        void RichteNetz() { fern = Netz.Gast; if (fern) return; nr = Funk.FeindNr(); Funk.feinde[nr] = this; if (figur) figur.kennung = nr; if (spinne) spinne.kennung = nr; Haerte(); }

        // ------------------------------------------------------------ Senden (wer eröffnet hat)
        void Stelle_vor(int nur = -1)
        {
            Netz.Neu(Post.Gegner).U(nr).J(this is Endgegner).S(d.id).V(transform.position).W(transform.eulerAngles.y).S(elite?.id).S(eigenname).G(maxLeben).G(leben).U(herrin ? herrin.nr : 0).J(friedlich).J(wach).S(figur ? figur.Jetzt : null).J(anfuehrer); Netz.Lege(true, nur);
        }
        static int reihe;
        public static void Netzschritt()
        {
            if (Netz.Gast) { foreach (var g in Alle) if (g.fern) g.Melde_zurueck(); return; }
            foreach (var g in Alle) if (!g.gemeldet && !g.tot) { g.gemeldet = true; g.Stelle_vor(); }
            Puffer p = null; int n = 0; reihe++; for (int i = 0; i < Alle.Count; i++)
            {
                var g = Alle[i]; if (!g.wach || g.tot || g.wegsein > 0 || (g.nr + reihe) % 2 != 0) continue; if (p == null) { p = Netz.Neu(Post.GegnerStand); n = 0; } g.Schreibe(p); if (++n >= 45) { p.Lose(); p = null; }
            }
            p?.Lose();
        }
        void Schreibe(Puffer p)
        {
            p.U(nr).V(transform.position).W(transform.eulerAngles.y).G(leben).G(maxLeben).B((friedlich ? 1 : 0) | (sichtbar ? 2 : 0) | (Unverwundbar ? 4 : 0) | (getarnt ? 8 : 0) | (offenT > 0 ? 16 : 0) | (this is Endgegner ? 32 : 0) | (figur && figur.zielen > 0 ? 64 : 0))
                .B((brandT > 0 ? 1 : 0) | (frostT > 0 ? 2 : 0) | (fesselT > 0 ? 4 : 0) | (schockT > 0 ? 8 : 0) | (blendT > 0 ? 16 : 0) | (wankT > 0 ? 32 : 0) | (langsamT > 0 ? 64 : 0));
            if (this is Endgegner) { var k = Leib; p.F(k.localPosition.y).J(k.gameObject.activeSelf); }
        }
        Transform Leib => spinne ? spinne.transform : figur.transform;
        public static void ZeigeAlle(byte wem) { foreach (var g in Alle) if (g.gemeldet && !g.tot && g.wegsein <= 0) g.Stelle_vor(wem); }

        // ------------------------------------------------------------ Empfangen (Gäste)
        public static void Baue(Puffer p)
        {
            ushort n = p.U(); bool end = p.J(); string id = p.S(); var ort = p.V(); float w = p.W(); var el = p.S(); var name = p.S(); float hoechst = p.G(), l = p.G(); ushort h = p.U(); bool ruhig = p.J(), wach = p.J(); var lauf = p.S(); bool vorn = p.J(); if (Funk.feinde.TryGetValue(n, out var alt) && alt) return;
            Gegner g; if (end) g = Spiel.I.RufeFern(); else { var d = Daten.I.Gegner(id); if (d == null) return; g = Setze(d, ort, null, el == null ? null : Array.Find(Daten.I.elite, x => x.id == el)); } if (!g) return;
            g.nr = n; Funk.feinde[n] = g; g.eigenname = name; g.maxLeben = hoechst; g.leben = l; g.friedlich = ruhig; g.anfuehrer = vorn; g.herrin = Funk.Wer(h) as Gegner; g.zuletzt = ort; g.transform.position = ort; g.transform.rotation = Quaternion.Euler(0, w, 0); g.gleiter.Neu(ort, w, ort, w); if (wach) { g.wach = true; g.Zeige(true); } if (g.figur && lauf != null) g.figur.Lauf(lauf); if (end) Spiel.I.Vorstellen();
        }
        public static void Hoere(Puffer p)
        {
            while (p.p < p.n)
            {
                ushort n = p.U(); var ort = p.V(); float w = p.W(), l = p.G(), hoechst = p.G(); int z = p.B(), u = p.B(); float hoch = 0; bool an = true; if ((z & 32) != 0) { hoch = p.F(); an = p.J(); } if (!Funk.feinde.TryGetValue(n, out var g) || !g || g.tot) continue;
                g.wach = true; g.friedlich = (z & 1) != 0; g.getarnt = (z & 8) != 0; g.Zeige((z & 2) != 0); g.Fest((z & 4) != 0); g.offenT = (z & 16) != 0 ? Mathf.Max(g.offenT, .3f) : 0; if (g.figur) g.figur.zielen = (z & 64) != 0 ? 1 : 0; g.maxLeben = hoechst; if (Time.time >= g.lebenBis || l < g.leben) { if (l < g.leben - hoechst * .004f) { if (g.figur) g.figur.Blitz(.8f); if (g.spinne) g.spinne.Blitz(); } g.leben = Mathf.Max(.5f, l); }
                for (int i = 0; i < 7; i++) { bool ja = (u >> i & 1) != 0; if (ja && g.Uhr(i) < .2f) { g.Uhr(i) = .35f; g.uhrVor[i] = .35f; } else if (!ja && g.Uhr(i) > 0 && Time.time >= g.lebenBis) g.Uhr(i) = g.uhrVor[i] = 0; }
                g.gleiter.Neu(g.zuletzt, g.transform.eulerAngles.y, ort, w); if ((z & 32) != 0) { var k = g.Leib; k.localPosition = new Vector3(k.localPosition.x, hoch, k.localPosition.z); if (k.gameObject.activeSelf != an) k.gameObject.SetActive(an); }
            }
        }
        protected virtual void Fest(bool an) { }
        ref float Uhr(int i) { switch (i) { case 0: return ref brandT; case 1: return ref frostT; case 2: return ref fesselT; case 3: return ref schockT; case 4: return ref blendT; case 5: return ref wankT; default: return ref langsamT; } }

        /// Folgt den Meldungen. Hat ein Zauber hier etwas verschoben, wird das gemerkt und zurückgemeldet.
        void Fernschritt(float dt, float ab)
        {
            var p = transform.position; var weg = p - zuletzt; weg.y = 0; if (weg.sqrMagnitude > 1e-6f && weg.sqrMagnitude < 9) geschoben += weg; for (int i = 0; i < 7; i++) uhrVor[i] -= dt; Zustaende(dt); offenT -= dt; if (!wach) { Zeige(ab < 24 && !Heimlich); return; }
            if (!gleiter.Takt(dt, out var q, out float w)) return; transform.SetPositionAndRotation(q, Quaternion.Euler(0, w, 0)); zuletzt = q; blick = transform.forward;
        }
        /// Was der eigene Held an diesem Feind geändert hat, einmal je Netzschritt
        void Melde_zurueck()
        {
            if (tot) return; int neu = 0; for (int i = 0; i < 7; i++) if (Uhr(i) > Mathf.Max(0, uhrVor[i]) + .05f || uhrVor[i] > .1f && Uhr(i) < uhrVor[i] - .1f) neu |= 1 << i;
            if (neu != 0) { var p = Netz.Neu(Post.Zustand).U(nr).B(neu); for (int i = 0; i < 7; i++) { if ((neu >> i & 1) != 0) p.F(Mathf.Max(0, Uhr(i))); uhrVor[i] = Uhr(i); } p.F(brandS).Fest(); lebenBis = Time.time + .5f; }
            if (geschoben.sqrMagnitude > .0004f || stoss.sqrMagnitude > .01f) { Netz.Neu(Post.Schub).U(nr).V(geschoben).V(stoss * schwere).Fest(); geschoben = stoss = Vector3.zero; }
        }
        protected override void Melde(float roh, Schlag s) { lebenBis = Time.time + .4f; if (Funk.Jetzt == Funk.Kreis.Held) Netz.Neu(Post.Treffer).U(nr).G(roh).S(s.element).J(s.voll).V(s.stoss).Fest(); }

        // ------------------------------------------------------------ Zurückgemeldetes anwenden (wer eröffnet hat)
        public void Getroffen(Kaempe von, Puffer p) { float m = p.G(); var el = p.S(); bool voll = p.J(); var st = p.V(); if (tot || friedlich || m <= 0 || !(m < 1e9f)) return; if (!wach) Wecke(); Treffe(new Schlag { schaden = m, element = el, voll = voll, stoss = st, von = von, roh = true }); }
        public void Gestoert(Puffer p) { int neu = p.B(); for (int i = 0; i < 7; i++) if ((neu >> i & 1) != 0) { float v = Mathf.Min(20, p.F()); if (this is Endgegner && i is 2 or 5) v = Mathf.Min(v, 2); Uhr(i) = v; } brandS = Mathf.Max(brandS, p.F()); }
        public void Geschoben(Puffer p) { var v = p.V(); var st = p.V(); if (tot || dach) return; if (v != Vector3.zero) Schiebe(Vector3.ClampMagnitude(v, 6)); if (st != Vector3.zero) Wucht(st); }

        public override float Treffe(Schlag s) { if (fern) return base.Treffe(s); using var _ = Funk.In(Funk.Kreis.Welt); return base.Treffe(s); }
        /// Der Tod läuft bei jedem für sich ab: Beute, Erfahrung und Aufträge gehören dem eigenen Helden.
        protected override void Stirb(Schlag s) { if (!fern && Netz.Zuhoerer) { if (!gemeldet) { gemeldet = true; Stelle_vor(); } Netz.Neu(Post.GegnerTod).U(nr).U(Funk.Nr(s.von)).S(s.element).V(transform.position).Fest(); } Stumm(); using var _ = Funk.In(Funk.Kreis.Aus); Sterbe(s); }
        /// Ab jetzt spielt jeder das Ende selbst.
        void Stumm() { if (figur) figur.kennung = 0; if (spinne) spinne.kennung = 0; }
        public void StirbFern(Puffer p) { var von = Funk.Wer(p.U()); var el = p.S(); var ort = p.V(); if (tot) return; transform.position = ort; if (!wach) { wach = true; Zeige(true); } tot = true; leben = 0; Sterbe(new Schlag { von = von, element = el }); }
        public void FreiFern() { if (!tot) { if (!wach) { wach = true; Zeige(true); } friedlich = false; Ergib(); } }
        void Verschwinde() { if (gemeldet && !tot && wegsein <= 0 && !fern && Netz.Zuhoerer && Spiel.I && !Spiel.I.Raeumt) Netz.Neu(Post.GegnerWeg).U(nr).Fest(); }
    }

    public partial class Endgegner { protected override void Fest(bool an) => weg = an ? 1 : 0; }
}
