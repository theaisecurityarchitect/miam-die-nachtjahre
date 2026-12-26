using System.Collections.Generic;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Türen, Messer, Becher und leere Betten: was geschieht, wenn jemand nicht dort ist, wo man ihn vermutet.
    public partial class Spieler
    {
        float lauerSeit, flurT, doppelT, schnurT; int mandelNr, fundNr; Faehigkeit doppelF; readonly Transform[] funde = new Transform[8]; readonly float[] fundT = new float[8];
        static readonly Color Stahl = new(.78f, .80f, .92f), Kerzengelb = new(1f, .82f, .48f), Nachtgrau = new(.07f, .05f, .11f, .6f);

        // ------------------------------------------------------------ Kräfte
        float TuerBonus(Gegner g, Faehigkeit f, bool diener)
        {
            float b = 0; if (diener) return 0; if (f.art == "falle") b += R("werkzeug") + R("m_gastzimmer") + (schnurT > 0 ? R("m_fadenspiel") : 0); if (ImRuecken(g)) b += R("hinterruecks"); if (Verborgen && f.art is "geschoss" or "kette") b += R("m_balken"); return b;
        }
        /// Aus dem Licht heraus: Wer wartet, trifft schwerer.
        void Verschwunden()
        {
            lauerSeit = 0; float z; if (R("lauer") > 0 || R("m_nachttrunk") > 0) { if (!hinterhalt) hinterhaltZ = 0; hinterhalt = true; } if ((z = R("m_doppelgaenger")) <= 0 || doppelT > 0) return;
            doppelT = 4; if (doppelF == null) { doppelF = held.Klasse.faehigkeiten[0].Kopie(); doppelF.element = "licht"; doppelF.form = "mantel"; doppelF.art = "trugbild"; doppelF.radius = 4; doppelF.regeln = null; doppelF.nebenbei = true; } Trugbild.Stelle(this, doppelF, transform.position, blick, z);
        }
        float LauerBonus() => R("lauer") * Mathf.Min(5, lauerSeit);
        void AusDemDunkel(Gegner g, Faehigkeit f) { float z = R("m_nachttrunk"); if (z <= 0) return; Vergifte(g, f, z); Pracht.Teile(5, g.Brust, new Color(.66f, .78f, .34f), 8, .2f, .14f, .6f, Vector3.up, 1.6f); }
        void TuerFolgen(Gegner g, Faehigkeit f, float ist, bool voll, bool diener)
        {
            if (diener) return; float z; bool wurf = f.art is "geschoss" or "kette"; var p = g.transform.position; if ((z = SegenRegel("giftig")) > 0) Vergifte(g, f, z);
            if ((z = R("m_mandeln")) > 0) { if (f.art == "hieb") mandelNr = 3; else if (wurf && mandelNr > 0) { mandelNr--; Vergifte(g, f, z); } }
            if (voll && f.art == "geschoss" && (z = R("handgelenk")) > 0 && Random.value < z) { var n = Naechster(p, 8, null, true); var r = n ? Zu(n.transform.position) : blick; Spiel.I.Spaeter(.12f, () => { if (this && !tot) Mitwurf(transform.position, r, f, 1); }); }
            if (g.tot && (wurf || f.art == "regen") && R("aufheben") > 0) Stecke(p);
        }
        /// Ein Wurf, den jemand anders macht oder der nichts kostet
        public void Mitwurf(Vector3 p, Vector3 r, Faehigkeit f, float mal) { var k = f.Neben; if (mal != 1) { k = k.Kopie(); k.schaden *= mal; } Geschoss.Wirf(this, p + Vector3.up * 1.25f + r * .6f, r, k, f.Farbe); }
        /// Eine Falle ist zugeschnappt.
        public void Zugeschnappt(List<Gegner> l, Faehigkeit f) { float z; if ((z = R("lesbar")) > 0) for (int i = 0; i < l.Count; i++) l[i].blendT = Mathf.Max(l[i].blendT, z / Mathf.Max(1, Mathf.Sqrt(l[i].schwere))); if ((z = R("knarren")) > 0 && l.Count > 0) { kraft = Mathf.Min(maxKraft, kraft + z); Wirkung.Glut(Brust, f.Farbe, 3, .3f, .4f, .5f, 1.3f); } if ((z = R("m_wein")) > 0) for (int i = 0; i < l.Count; i++) Vergifte(l[i], f, z); }
        public void Fadenspiel(Vector3 p, float r) { if (R("m_fadenspiel") <= 0 || !Falle.Beruehre(this, p, r)) return; schnurT = .3f; }
        /// Wer auf ein Trugbild hereinfällt
        public void Getaeuscht(Gegner g) => g.blendT = Mathf.Max(g.blendT, .6f + R("kerzenspiegel"));
        /// Zieht Neugierige heran, zur Stelle selbst oder in die nächste Falle.
        public void Lockt(Vector3 p, float r, float schnell, float dt)
        {
            var hin = p; if (R("m_gastzimmer") > 0 && Falle.Naechste(this, p, 8, out var q)) { hin = q; schnell *= 1.6f; } var l = Hol(p, r); for (int i = 0; i < l.Count; i++) { var g = l[i]; var d = hin - g.transform.position; d.y = 0; float m = d.magnitude; if (m > .8f + g.radius) g.Schiebe(d / m * Mathf.Min(m, schnell / Mathf.Max(1, Mathf.Sqrt(g.schwere)) * dt)); } Gib(l);
        }
        /// Ein Trugbild ist fort.
        public void Zerfallen(Faehigkeit f, Vector3 p) { float z = R("m_schlaefer"); if (z <= 0 || tot) return; Wirkung.Rauch(p + Vector3.up * .5f, new Color(.42f, .48f, .22f, .45f), 12, 1.6f, 2, 1.8f); var l = Hol(p, 3.8f); for (int i = 0; i < l.Count; i++) Vergifte(l[i], f, z); Gib(l); }

        // ------------------------------------------------------------ Messer, die stecken bleiben
        void Stecke(Vector3 p)
        {
            int i = fundNr++ % funde.Length; if (!funde[i]) funde[i] = Koerper.Stelle(Spiel.I.transform, "messer", Vector3.zero, Quaternion.identity, .95f, Stahl); funde[i].gameObject.SetActive(true); funde[i].SetPositionAndRotation(new Vector3(p.x, .32f, p.z), Quaternion.Euler(100, Random.value * 360, 0)); fundT[i] = 14;
        }
        void TuerUhren(float dt)
        {
            if (Verborgen) lauerSeit += dt; flurT -= dt; doppelT -= dt; schnurT -= dt; var p = transform.position; float z;
            for (int i = 0; i < fundT.Length; i++) { if (fundT[i] <= 0) continue; fundT[i] -= dt; bool nah = funde[i] && Abst(funde[i].position, p) < 1.7f; if (nah) { Heile(maxLeben * R("aufheben"), true); Wirkung.Band(funde[i].position, Brust, .08f, Stahl * 1.3f, .3f); Ton.Spiele("Glimmen", p, .3f); fundT[i] = 0; } if (fundT[i] <= 0 && funde[i]) funde[i].gameObject.SetActive(false); }
            if ((z = R("m_flur")) > 0 && flurT <= 0 && stehT > .5f && lastTat > .8f && Spiel.I.ImKampf && Falle.Naechste(this, p, 3.2f, out _)) { flurT = 8; Verbirg(3); hinterhaltZ = Mathf.Max(hinterhalt ? hinterhaltZ : 0, z); hinterhalt = true; }
        }
        void TuerLeer() { for (int i = 0; i < fundT.Length; i++) { fundT[i] = 0; if (funde[i]) funde[i].gameObject.SetActive(false); } }

        // ------------------------------------------------------------ Hinter dem Rücken
        /// Der Schritt endet hinter dem, auf den man zielt.
        void Dahinter(Faehigkeit f, Vector3 ort)
        {
            var g = Naechster(ort, 3.2f); if (!g || Abst(g.transform.position, transform.position) > f.reichweite + 2) return; var h = g.transform.position - g.transform.forward * (g.radius + .8f); if (!G.Frei(h)) return; transform.position = G.Schiebe(h, radius); blick = Zu(g.transform.position); figur.transform.rotation = Quaternion.LookRotation(blick); weg = null;
        }
        /// Viele Stiche nacheinander, jeder trifft einen anderen, solange es andere gibt.
        void Stiche(Faehigkeit f, Vector3 p, float r, int n)
        {
            for (int i = 0; i < n; i++) { int k = i; Spiel.I.Spaeter(.10f + i * .085f, () => { if (!this || tot) return; var l = Hol(p, r); if (l.Count > 0) { var g = l[k % l.Count]; var q = Quaternion.Euler(0, k * 137.5f, 0) * Vector3.forward; Wirkung.Band(g.Brust + q * 1.3f + Vector3.up * .3f, g.Brust - q * .7f, .10f, f.Farbe * 1.5f, .16f); Koerper.Wirf("messer", g.Brust + q * 1.1f, -q * 12, Stahl, .8f, .12f, 0, 0); if (k % 3 == 0) Ton.Spiele("Hieb", p, .5f); Triff(g, f.Neben, .3f, -q, .2f); } Gib(l); }); }
        }

        // ------------------------------------------------------------ Bilder
        void Schwelle(Faehigkeit f) { var p = transform.position; Koerper.Steige("tuer", p - blick * .5f, Quaternion.LookRotation(blick) * Quaternion.Euler(-90, 0, 0), f.Farbe, 2.3f, 1.5f); Wirkung.Rauch(p + Vector3.up * .3f, Nachtgrau, 12, .8f, 1.8f, 1.5f); }
        /// Zwölf Klingen, rings im Kreis, alle zeigen nach innen.
        void Zwoelf(Faehigkeit f, Vector3 p, float R)
        {
            for (int i = 0; i < 12; i++) { var d = Quaternion.Euler(0, i * 30, 0) * Vector3.forward; Spiel.I.Spaeter(i * .05f, () => { Koerper.Wirf("messer", p + d * R + Vector3.up * 1.3f, -d * R * 1.7f, Stahl, 1.25f, .42f, 0, 0); Pracht.Teile(3, p + d * R + Vector3.up * .8f, Nachtgrau, 3, .3f, 1.3f, .9f, -d * 1.4f, .3f); }); } Wirkung.Zeichne(Zeichen.Welle, p, R, f.Farbe * 1.1f, .9f); Spiel.I.Halt(.05f);
        }
        public void FallenBild(Faehigkeit f, Vector3 p, float r)
        {
            if (f.form == "diele") { for (int i = 0; i < 7; i++) Koerper.Wirf("planke", p + Vector3.up * .2f, Quaternion.Euler(0, i * 51, 0) * Vector3.forward * Random.Range(1.5f, 3.5f) + Vector3.up * Random.Range(4f, 6.5f), Color.white, Random.Range(.6f, 1.1f), 1, 12, 420); Wirkung.Rauch(p + Vector3.up * .3f, new Color(.45f, .38f, .30f, .5f), 10, r * .5f, 1.7f, 1.2f); return; }
            var l = Hol(p, r); for (int i = 0; i < l.Count && i < 6; i++) { var b = l[i].transform.position; for (int k = 0; k < 3; k++) { var q = Quaternion.Euler(0, k * 60 + i * 20, 0) * Vector3.forward * (l[i].radius + .4f); Wirkung.Band(b + q + Vector3.up * (.35f + .4f * k), b - q + Vector3.up * (.5f + .4f * k), .045f, f.Farbe * 1.5f, 1.1f); } } Gib(l); for (int i = 0; i < 6; i++) { var d = Quaternion.Euler(0, i * 60, 0) * Vector3.forward; Wirkung.Band(p + d * r + Vector3.up * .15f, p + Vector3.up * .5f, .05f, f.Farbe * 1.3f, .5f); }
        }
        void Eimer(Faehigkeit f, Vector3 p, float R)
        {
            var c = f.Farbe; Pracht.Wucht(p, R, Pracht.Stoff.Eis, c); Pracht.Teile(5, p + Vector3.up * 1.7f, new Color(.62f, .82f, .92f), 24, .5f, .20f, .9f, Vector3.down * 3, 3.4f); for (int i = 0; i < 10; i++) Pracht.Teile(5, p + Vector3.up * .2f, new Color(.62f, .82f, .92f), 2, .2f, .16f, .7f, Quaternion.Euler(0, i * 36, 0) * Vector3.forward * 4 + Vector3.up * 3, .8f); Koerper.Wirf("eimer", p + Vector3.up * 1.8f, blick * 2.5f + Vector3.up * 3, c, 1.6f, 1.3f, 11, 380); Rundum(p, R, f, 1.4f); Spiel.I.Wackle(.25f); Ton.Spiele("SchrittWasser", p); Ton.Spiele("Einschlag_erde", p, .6f);
        }
        void Fensterscheibe(Faehigkeit f, Vector3 von, Vector3 p, int nr)
        {
            var c = f.Farbe; var d = p - von; Wirkung.Band(von, p, .06f, Stahl * 1.6f, .22f); Koerper.Wirf("messer", Vector3.Lerp(von, p, .35f), d * 6, Stahl, 1, .12f, 0, 0); Pracht.Treffer(p, Pracht.Von(f), c, .7f); if (nr != 1) return;
            var m = Vector3.Lerp(von, p, .55f); for (int i = 0; i < 11; i++) Koerper.Wirf("kristall", m + Random.insideUnitSphere * .7f, d.normalized * Random.Range(3f, 7f) + Random.insideUnitSphere * 2.4f + Vector3.up * 1.5f, new Color(.70f, .84f, .90f), Random.Range(.16f, .34f), .8f, 10); Ton.Spiele("Glimmen", m);
        }
        /// Was auf dem Boden steht, solange eine Fläche wirkt
        public void Bestelle(Faehigkeit f, Vector3 p, float r, float dauer)
        {
            switch (f.form)
            {
                case "falschlicht": Koerper.Falle("laterne", p + Vector3.up * 1.5f, p + Vector3.up * 1.42f, Kerzengelb, .9f, dauer); break;
                case "becherrest": Koerper.Falle("becher", p + new Vector3(.2f, .62f, 0), p + new Vector3(0, .5f, .1f), f.Farbe, 1.1f, dauer); Pracht.Teile(5, p + Vector3.up * .8f, f.Farbe, 16, .3f, .17f, .8f, Vector3.up * 1.8f, 2.8f); break;
            }
        }
    }
}
