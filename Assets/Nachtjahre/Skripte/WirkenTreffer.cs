using System.Collections.Generic;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Treffer des Helden: Schaden, Folgen der Prägungen, Reaktionen der Elemente, Gaben, Pfade. Dazu alles, was ihn schützt.
    public partial class Spieler
    {
        public readonly Male male = new(); readonly Stack<List<Gegner>> listen = new();
        float zornZ, zornT, taktT, jagd, jagdT, fadenT, nachT, gegenT, hilfeT, traubT, sonneT, heilT, nachRolle = 9, laufT, beseeltT, schrittSchild; int taktNr, zweiNr; bool laeuft, hinterhalt;
        float R(string regel) => held.Regel(regel); float TaktTempo => taktNr >= 3 ? R("takt") : 0;

        // ------------------------------------------------------------ Umkreis ohne neuen Speicher
        /// Alle wachen Feinde im Umkreis. Liste danach mit Gib() zurückgeben.
        public List<Gegner> Hol(Vector3 p, float r)
        {
            var l = listen.Count > 0 ? listen.Pop() : new List<Gegner>(32); l.Clear(); var alle = Gegner.Alle; for (int i = 0; i < alle.Count; i++) { var g = alle[i]; if (g.tot || g.friedlich || !g.wach) continue; float x = g.transform.position.x - p.x, z = g.transform.position.z - p.z, q = r + g.radius; if (x * x + z * z < q * q) l.Add(g); } return l;
        }
        public void Gib(List<Gegner> l) => listen.Push(l);
        /// Nächster Feind, der noch nicht in der Liste steht
        public Gegner Naechster(Vector3 p, float r, ICollection<Gegner> ohne = null, bool sicht = false)
        {
            Gegner n = null; float b = r; var alle = Gegner.Alle; for (int i = 0; i < alle.Count; i++) { var g = alle[i]; if (g.tot || g.friedlich || !g.wach || (ohne != null && ohne.Contains(g))) continue; float d = Abst(g.transform.position, p) - g.radius + (g.Nebensache ? 5 : 0); if (d < b && (!sicht || G.Sicht(p, g.transform.position))) { b = d; n = g; } } return n;
        }
        int Rundum(Vector3 p, float r, Faehigkeit f, float zustand, float mal = 1)
        {
            var l = Hol(p, r); int n = l.Count; for (int i = 0; i < n; i++) Triff(l[i], f, mal, Weg(p, l[i]) * 5, zustand); Gib(l); foreach (var u in Spiel.I.hallen.urnen) if (u && Abst(u.transform.position, p) < r) u.Zerbrich(); return n;
        }
        static Vector3 Weg(Vector3 p, Gegner g) { var d = g.transform.position - p; d.y = 0; return d.sqrMagnitude > .001f ? d.normalized : Vector3.forward; }
        /// Kleine Explosion als Folge eines Treffers
        public void Sprenge(Vector3 p, float r, Faehigkeit f, float mal, float zustand = .5f) { r *= 1 + S("flaeche"); Pracht.Wucht(p, r, Pracht.Von(f), f.Farbe); Rundum(p, r, f.Neben, zustand, mal); Ton.Spiele("Einschlag_" + (f.element is "erde" or "eis" ? f.element : "feuer"), p, .5f); }
        /// Zieht alle im Umkreis zur Mitte
        void Ziehe(Vector3 p, float r, float weit, float dauer) { Wirkung.Zeichne(Zeichen.Netz, p, r, new Color(.5f, .6f, .75f) * .8f, dauer + .15f); Spiel.I.Jeden(dauer, dt => Zug(p, r, weit / dauer, dt)); }
        public void Zug(Vector3 p, float r, float schnell, float dt) { var l = Hol(p, r); foreach (var g in l) { var d = p - g.transform.position; d.y = 0; float m = d.magnitude; if (m > .7f + g.radius) g.Schiebe(d / m * Mathf.Min(schnell / Mathf.Max(1, Mathf.Sqrt(g.schwere)) * dt, m)); } Gib(l); }

        // ------------------------------------------------------------ Der Treffer
        /// Aller Schaden des Helden läuft hier durch, auch der von Dienern, Fallen, Ketten und Flächen. f.nebenbei = Folge eines anderen Treffers.
        public void Triff(Gegner g, Faehigkeit f, float mal, Vector3 stoss, float zustand)
        {
            if (!g || g.tot || g.friedlich) return; if (f.element == "feuer" && zustand > 0 && R("m_rostbrand") > 0) { var mr = male.Fuer(g); mr.rost = Mathf.Max(mr.rost, R("m_rostbrand")); } var m = male.Von(g); if (m != null && f.art != "diener" && !f.nebenbei) m.treffT = Time.time; bool diener = f.art == "diener", grund = f.IstGrund && !f.nebenbei, bild = m != null && (m.Verflucht || m.Vergiftet); bool halt = g.fesselT > 0 || g.wankT > 0, frost = g.frostT > 0;
            float kr = S("krit") + (Verdunkelt ? .25f : 0) + f.R("scharf") + (m != null && m.Verflucht ? m.scharf : 0) + (halt ? R("m_offeneflanke") : 0); bool voll = Random.value < kr; if (rollSchlag && !f.nebenbei && !diener && Random.value < R("frischespur")) voll = true; if (f.R("einzelbiss") > 0 && ImRuecken(g)) voll = true; if (frost && R("winterherz") > 0) voll = true; else if (!frost && R("nurfrost") > 0) voll = false;
            float d = Grundschaden * f.schaden * mal * (1 + S("schaden") + S(f.element)) * Random.Range(.9f, 1.1f); if (Ueberstrahlt) d *= 1.3f; if (voll) d *= 1 + S("kritSchaden"); if (wucht > 0) { d *= 1 + wucht; wucht = 0; } var h = held.Haus; if (h.ausloeser == "anfuehrer" && g.anfuehrer) d *= 1 + h.zahl;
            d *= 1 + Bonus(g, f, m, halt, frost, diener, grund); if (hinterhalt && !diener && !f.nebenbei) { hinterhalt = false; d *= 1 + hinterhaltZ + LauerBonus(); AusDemDunkel(g, f); Wirkung.Funken(g.Brust, f.Farbe * 2, 16, 8); }
            if (R("geteilt") > 0 && !diener) d *= 1 - R("geteilt"); if (R("nachtkind") > 0 && waage > 0) d *= .75f;
            string zweites = null; if (!f.nebenbei && (R("m_zweielement") > 0 && ++zweiNr % 3 == 0 || diener && R("m_dienermal") > 0)) { zweites = Anderes(f); d *= 1 + (diener ? 0 : R("m_zweielement")); }
            if (f.R("wucht") > 0 && f.R("kehrwind") <= 0 && stoss.sqrMagnitude > .01f) { stoss = stoss.normalized * f.R("wucht") * 1.4f; Aufprall(g, f, stoss.normalized); } else if (f.R("kehrwind") > 0) stoss = -stoss.normalized * 13;
            float v0 = g.frostT, f0 = g.fesselT, s0 = g.schockT; if (!f.nebenbei) { brandVorher = g.brandT > 0; frostVorher = v0 > 0; } if (zustand > 0 && !f.nebenbei) Reagiere(g, f, m);
            d *= Maechte.Vor(this, f, g, voll); float ru = g.ruestung; g.ruestung *= (1 - Rost(g, m)) * (1 - Mathf.Max(Dissonanz(f, m), diener ? 0 : Weissglut(f))); schlaege++; float ist = g.Treffe(new Schlag { schaden = d, element = f.element, voll = voll, von = this, stoss = stoss, zustand = zustand }); schlaege--; g.ruestung = ru; if (ist <= 0) return;
            if (g.frostT > v0) g.frostT = v0 + (g.frostT - v0) * (1 + R("tiefe")); if (g.schockT > s0) g.schockT = s0 + (g.schockT - s0) * (1 + R("saitenlang")); if (g.fesselT > f0) g.fesselT = f0 + (g.fesselT - f0) * (1 + R("knoten")); if (f.element == "feuer" && zustand > 0) g.brandS = Mathf.Max(g.brandS, ist * .16f * (1 + R("narbe"))); if (g.brandT > 0 && (f.element == "feuer" || f.R("brand") > 0) && R("brandblind") > 0) g.blendT = Mathf.Max(g.blendT, 1.8f / Mathf.Max(1, Mathf.Sqrt(g.schwere)));
            Spiel.I.ui.Zahl(g.Brust + Vector3.up * .8f, Mathf.RoundToInt(ist).ToString(), voll ? new Color(1f, .84f, .35f) : Color.Lerp(f.Farbe, Color.white, .45f), voll); Wirkung.Funken(g.Brust, f.Farbe * 1.4f, voll ? 14 : f.nebenbei ? 4 : 6, voll ? 8 : 5); Ton.Spiele(voll ? "Volltreffer" : "Treffer", g.transform.position, .8f); if (voll && !f.nebenbei) { Spiel.I.Halt(.05f); Spiel.I.Wackle(.16f); }
            TatTreffer(g, f, voll); if (zweites != null && !g.tot) g.Zustand(zweites, .8f, ist); if (!f.nebenbei) Folgen(g, f, ist, voll, zustand, diener, grund);
            Maechte.Nach(this, f, g, ist, voll); float raub = S("raub") * (grund ? 1 : f.nebenbei || diener ? .25f : .5f); if (raub > 0) Heile(raub, true); float ader = R("aderzug") + SegenRegel("saugt") * .15f; if (ader > 0) Heile(maxLeben * ader * (f.nebenbei ? .3f : 1), true); if (f.nebenbei) return; trefferNr++; if (voll) Erbe("volltreffer", g.transform.position); if (trefferNr % 5 == 0) Erbe("jederFuenfte", g.transform.position);
        }
        /// Alles, was je nach Lage mehr Schaden gibt. Zählt zusammen, nicht miteinander malgenommen.
        float Bonus(Gegner g, Faehigkeit f, Mal m, bool halt, bool frost, bool diener, bool grund)
        {
            float b = 0, voll = g.leben / Mathf.Max(1, g.maxLeben); if (m != null && m.Verflucht) b += m.mehr + f.R("wortbruch"); if (g.brandT > 0) b += R("zunder"); if (g.schockT > 0) b += R("geladen"); b += SchwurBonus(g, f, diener) + TuerBonus(g, f, diener) + WinterBonus(g, f, m, diener) + LiedBonus(g, f, diener) + SchmiedBonus(g, f, m, diener) + GlutBonus(g, f, m, diener) + SegelBonus(f, diener, grund) + GrundBonus(g, f, m, diener); if (R("liste") > 0) b += R("liste") * Mathf.Min(8, Verfluchte(14)); if (f.element == "feuer") b += R("m_kerze") * (1 - leben / maxLeben); if (m != null && m.Verflucht && m.Vergiftet) b += R("m_ewig"); if (g.blendT > 0) b += R("glanz"); if (halt) b += R("bruch");
            if (ImGleichgewicht) b += R("ruhig"); if (waage < -5) b += R("neumond"); if (schild > 0) b += R("eid"); b += zornZ + R("schuld") * (1 - leben / maxLeben); if (leben < maxLeben * .5f) b += R("keinmorgen"); if (voll > .995f) b += R("vorsturm"); if (voll < .34f) b += R("strenge") + f.R("henker"); if (sprungT > 0) b += R("spannung");
            if (diener) { b += R("tross") + R("m_dienermal") + (gastHart > 0 ? .4f : 0); if (m != null && m.Verflucht && R("m_jagdmal") > 0) { b += R("m_jagdmal"); m.t = Mathf.Max(m.t, 4); } return b; } if (Abst(g.transform.position, transform.position) > 7) b += R("fernblick"); if (g.d != null && (g.Spinnentier || g.d.figur.StartsWith("Nachtelb"))) b += R("verrat"); if (inFlaeche > 0) b += R("m_heimat");
            if (f.R("einzeln") > 0) { var l = Hol(g.transform.position, 3); if (l.Count <= 1) b += f.R("einzeln"); Gib(l); } if (R("m_menge") > 0) { var l = Hol(transform.position, 7); int n = 0; foreach (var x in l) if (Traegt(x)) n++; Gib(l); b += R("m_menge") * Mathf.Min(8, n); }
            if (f.R("ruecken") > 0 && ImRuecken(g)) b += f.R("ruecken"); if (f.nebenbei) return b; if (R("m_auflauf") > 0 && laufT > .4f) { b += R("m_auflauf") * Mathf.Clamp01(laufT / 2); laufT = 0; } if (rollSchlag) { b += R("nachtschritt"); rollSchlag = false; } if (ruheSchlag) { b += R("lautlos"); ruheSchlag = false; } return b;
        }
        bool ersterZauber = true; bool ImRuecken(Gegner g) => Vector3.Angle(g.transform.forward, transform.position - g.transform.position) > 105;
        public bool Traegt(Gegner g) { if (g.brandT > 0 || g.frostT > 0 || g.schockT > 0 || g.blendT > 0 || g.fesselT > 0 || g.wankT > 0) return true; var m = male.Von(g); return m != null && (m.Verflucht || m.Vergiftet || m.Blutet); }
        /// Das andere Element des Mischpfads
        string Anderes(Faehigkeit f) { var m = held.Mischung; if (m == null) return null; string a = held.Klasse.Pfad(m.a)?.element, b = held.Klasse.Pfad(m.b)?.element; return f.pfad == m.a ? b : f.pfad == m.b ? a : f.element == a ? b : a; }
        void Aufprall(Gegner g, Faehigkeit f, Vector3 r) => Spiel.I.Spaeter(.22f, () => { if (!g || g.tot || G.Frei(g.transform.position + r * (g.radius + .9f))) return; g.wankT = Mathf.Max(g.wankT, 1.1f / Mathf.Max(1, Mathf.Sqrt(g.schwere))); Wirkung.Splitter(g.Brust, new Color(.45f, .4f, .36f), 9, 5); Ton.Spiele("Einschlag_erde", g.transform.position, .6f); Triff(g, f.Neben, .5f, Vector3.zero, 0); });

        // ------------------------------------------------------------ Folgen
        /// Ein Grundangriff, der trifft, gibt einmal Kraft zurück. So kommt man auch leer wieder ins Spiel.
        const float Grundkraft = 1.5f; bool grundVoll;
        void Folgen(Gegner g, Faehigkeit f, float ist, bool voll, float zustand, bool diener, bool grund)
        {
            var p = g.transform.position; float schwer = Mathf.Max(1, Mathf.Sqrt(g.schwere)), z; float lang = 1 + R("knoten");
            if (!g.tot)
            {
                if ((z = f.R("fessel")) > 0) g.fesselT = Mathf.Max(g.fesselT, z * lang / schwer); if ((z = f.R("wanken")) > 0) g.wankT = Mathf.Max(g.wankT, z / schwer); if ((z = f.R("blind")) > 0) g.blendT = Mathf.Max(g.blendT, 1.6f * z / schwer);
                if ((z = f.R("mal")) > 0) { bool weiter = f.R("springtmal") > 0; Verfluche(g, f, z, 0, weiter && f.dauer > 5 ? f.dauer : 5); if (weiter) male.Fuer(g).springt = true; } if ((z = f.R("schwaecht")) > 0) Schwaeche(g, f, z, 5); if ((z = f.R("malbruch")) > 0) { var m = male.Fuer(g); m.f = f; m.bruch = z; m.t = Mathf.Max(m.t, 5); } if ((z = f.R("gift")) > 0) Vergifte(g, f, z);
            }
            if ((z = f.R("brand")) > 0 && !g.tot) { g.brandT = Mathf.Max(g.brandT, 3 + z); g.brandS = Mathf.Max(g.brandS, ist * .14f * z * (1 + R("narbe"))); }
            if ((z = f.R("entzuenden")) > 0 && brandVorher) Sprenge(p, 2.4f, f, z); if ((z = f.R("bersten")) > 0 && (g.frostT > 0 || g.fesselT > 0) && berstT <= 0) { berstT = .3f; g.fesselT = 0; for (int i = 0; i < 5; i++) Koerper.Wirf("kristall", g.Brust, Random.onUnitSphere * 5 + Vector3.up * 2, f.Farbe, .5f, .7f); Sprenge(p, 2.6f, f, z); }
            if ((z = f.R("sprengbiss")) > 0) Sprenge(p, 2.2f, f, z); if ((z = f.R("funken")) > 0) Springe(g, f, Mathf.RoundToInt(z), .45f); if ((z = f.R("zehrung")) > 0) { Heile(maxLeben * z, true); if (z >= .015f && Random.value < .5f) Wirkung.Glut(Brust, new Color(1f, .45f, .5f), 2, .3f, .4f, .5f, 1.4f); } if ((z = f.R("naehrt")) > 0) Heile(z, true); if ((z = f.R("kraftzurueck")) > 0) kraft = Mathf.Min(maxKraft, kraft + z);
            if (g.tot) { if ((z = f.R("nachlass")) > 0) Kuerze(z, f.platz); if ((z = f.R("erntet")) > 0) Heile(maxLeben * z); }
            SchuldFolgen(g, f, ist, voll); GestaltFolgen(g, f, ist); SchwurFolgen(g, f, ist, grund); TuerFolgen(g, f, ist, voll, diener); WinterFolgen(g, f, ist, diener); LiedFolgen(g, f, ist, diener, grund); SchmiedFolgen(g, f, ist, voll, diener, grund); GlutFolgen(g, f, diener, grund); SegelFolgen(g, f, ist, diener, grund); GrundFolgen(g, f, diener, grund);
            if (grund && !diener && grundVoll) { grundVoll = false; kraft = Mathf.Min(maxKraft, kraft + Grundkraft); }
            // Gaben, Pfade, Sterne
            if ((z = R("uebertragen")) > 0 && zustand > 0 && Random.value < z) { int n = 0; var l = Hol(p, 3.4f); foreach (var x in l) if (x != g && n++ < 3) { x.Zustand(f.element, .8f, ist * .5f); Wirkung.Band(g.Brust, x.Brust, .10f, f.Farbe * 1.4f, .25f); } Gib(l); }
            if ((z = R("funke")) > 0 && Random.value < z) Springe(g, f, 1, .6f); if (voll) { if ((z = R("vollzeit")) > 0) Kuerze(z); if ((z = R("sonne")) > 0 && sonneT <= 0) { sonneT = .5f; Pracht.Saeule(f, p, .7f, new Color(1, .86f, .5f) * 2, .35f, 0, 0, 5); Sprenge(p, 2.6f, f, z / Mathf.Max(.3f, f.schaden)); } }
            if (R("takt") > 0) { taktNr = taktT > 0 ? taktNr + 1 : 1; taktT = 1.6f; } if ((z = R("m_kraftfluss")) > 0 && Traegt(g)) kraft = Mathf.Min(maxKraft, kraft + z);
            if ((z = R("hinrichtung")) > 0 && !g.tot && g is not Endgegner && !g.anfuehrer && g.leben < g.maxLeben * z) { Pracht.Saeule(f, p, .4f, new Color(1, .9f, .7f) * 2, .3f, 0, 0, 5); g.Treffe(new Schlag { schaden = g.maxLeben * 5, element = f.element, von = this }); }
            var mm = male.Von(g); if (mm != null && mm.Verflucht && mm.verbunden > 0) { float teil = mm.verbunden * (1 + R("fluchkraft")); for (int i = male.Liste.Count - 1; i >= 0; i--) { if (i >= male.Liste.Count) continue; var o = male.Liste[i]; if (o != mm && o.Verflucht && o.verbunden > 0 && o.g && !o.g.tot && Abst(o.g.transform.position, p) < 9) { Wirkung.Band(g.Brust, o.g.Brust, .09f, o.f != null ? o.f.Farbe : f.Farbe, .2f); Triff(o.g, f.Neben, teil, Vector3.zero, 0); } } }
            if (grund) { if ((z = SegenRegel("beseelt")) > 0 && beseeltT <= 0) { beseeltT = .45f; var s = SegenMit("beseelt"); Sprenge(p, 2.2f, s, z / Mathf.Max(.2f, s.schaden)); } if (R("m_nachklang") > 0 && ++klangNr >= 6 && letzte != null) { klangNr = 0; var e = letzte.Echo(R("m_nachklang")); Spiel.I.ui.Zahl(Brust + Vector3.up, letzte.name, letzte.Farbe, false); Form(e, p, Zu(p), .12f, .3f); } }
        }
        bool brandVorher, rollSchlag, ruheSchlag; float berstT, sprungT, inFlaeche, hinterhaltZ; int klangNr; Faehigkeit letzte;
        /// Ein Funke springt auf die Nächsten über
        void Springe(Gegner g, Faehigkeit f, int n, float mal) { var l = Hol(g.transform.position, 5.5f); l.Remove(g); for (int k = 0; k < n && l.Count > 0; k++) { int i = Random.Range(0, l.Count); var x = l[i]; l.RemoveAt(i); Wirkung.Zickzack(g.Brust, x.Brust, .16f, f.Farbe * 1.5f); Triff(x, f.Neben, mal, Vector3.zero, .5f); } Gib(l); }

        // ------------------------------------------------------------ Male: Fluch, Gift, Schwäche
        void Verfluche(Gegner g, Faehigkeit f, float mehr, float scharf, float dauer) { if (!g || g.tot) return; if (tatWundeSeit > 3) dauer *= 1 + R("fluchlang"); var m = male.Fuer(g); float st = R("fluchstapel"); if (st > 0 && m.Verflucht && m.f != null && m.f.id != f.id && m.mehr > .001f) mehr = Mathf.Max(mehr, Mathf.Min(.6f, Mathf.Max(m.mehr, mehr) + Mathf.Min(m.mehr, mehr) * st) / (1 + R("fluchkraft"))); if (m.bild == null) m.bild = Wirkung.Zeichne(Zeichen.Siegel, g.transform.position, .75f + g.radius * .6f, f.Farbe * 1.3f, dauer, 0, 0, 0, g.transform, true); if (!m.Verflucht) { NeuVerflucht(g); Verstummt(g); } m.f = f; m.t = Mathf.Max(m.t, dauer * (1 + R("docht"))); m.mehr = Mathf.Max(m.mehr, mehr * (1 + R("fluchkraft"))); m.scharf = Mathf.Max(m.scharf, scharf); }
        void Schwaeche(Gegner g, Faehigkeit f, float z, float dauer) { if (!g || g.tot) return; if (leben < maxLeben * .5f) z *= 1 + R("heiser"); var m = male.Fuer(g); m.f ??= f; m.schwach = Mathf.Max(m.schwach, z); m.t = Mathf.Max(m.t, dauer); }
        /// z = Schaden über vier Sekunden als Anteil des Grundschadens. Neues Gift ersetzt schwächeres und stapelt sich halb.
        void Vergifte(Gegner g, Faehigkeit f, float z) { if (!g || g.tot) return; var m = male.Fuer(g); m.f ??= f; float neu = z / 4 * Mathf.Max(.6f, f.rang > 0 ? 1 + .1f * (f.rang - 1) : 1) * (1 + R("gift")); m.gift = m.giftT > 0 ? Mathf.Min(Mathf.Max(neu, m.gift) + Mathf.Min(neu, m.gift) * (.5f + R("dosis")), neu * (4 + 6 * R("dosis"))) : neu; m.giftT = 4.2f; }
        void MaleTakt(float dt)
        {
            for (int i = male.Liste.Count - 1; i >= 0; i--)
            {
                if (i >= male.Liste.Count) continue; var m = male.Liste[i]; if (!m.g || m.g.tot || m.g.friedlich) { male.Weg(m); continue; } m.elementT -= dt; m.reaktT -= dt; Halte(m, dt); if (m.fristT > 0) { FristTakt(m, dt); if (!m.g || m.g.tot) continue; } bool ewig = R("m_ewig") > 0 && m.Verflucht && m.Vergiftet; if (m.t > 0 && !ewig && (m.t -= dt) <= 0) { m.mehr = m.schwach = m.scharf = m.verbunden = m.bruch = 0; m.springt = false; if (m.bild != null) { Wirkung.Ende(m.bild); m.bild = null; } }
                if (m.vollstreckt > 0 && (m.vollstreckT -= dt) <= 0) { var g = m.g; float z = m.vollstreckt; m.vollstreckt = 0; var p = g.transform.position; Pracht.Saeule(m.f, p, .8f, m.f.Farbe * 2.4f, .5f, 0, 0, 8); Koerper.Falle(m.f.form == "glas" ? "becher" : m.f.form == "strophe" ? "harfe" : "speer", p + Vector3.up * 9, p, m.f.Farbe, 1.6f, .12f); Pracht.Wucht(p, 1.8f, Pracht.Von(m.f), m.f.Farbe); Ton.Spiele("Zauber_licht", p); Spiel.I.Wackle(.3f); Triff(g, m.f.Neben, z / Mathf.Max(.2f, m.f.schaden) * (1 + .14f * Mathf.Max(0, m.f.rang - 1)), Vector3.zero, 1); if (!g || g.tot) continue; }
                if (m.wundeT > 0) { WundeTakt(m, dt); if (!m.g || m.g.tot) continue; }
                if (m.giftT > 0) { if (!ewig && R("ewigesgift") <= 0) m.giftT -= dt; m.giftTakt -= dt; if (m.giftTakt <= 0) { m.giftTakt = .5f; var g = m.g; bool mehr = g.brandT > 0 || g.frostT > 0 || g.schockT > 0; float d = Grundschaden * (1 + S("schaden") + S("gewebe")) * m.gift * .5f * (1 + (mehr ? R("m_giftbrand") : 0)) * (1 + (m.Verflucht ? m.mehr : 0)) * (1 + R("geduld") * Mathf.Min(5, lastTat)); bool gv = R("giftkrit") > 0 && Random.value < S("krit") + (Verdunkelt ? .25f : 0); if (gv) d *= 1 + S("kritSchaden"); Wirkung.Glut(g.Brust, new Color(.45f, .95f, .25f), 2, .3f, .45f, .5f, .8f); float ru = g.ruestung; g.ruestung *= 1 - Rost(g, m); float ist = g.Treffe(new Schlag { schaden = d, von = this }); if (g) g.ruestung = ru; if (ist > 0 && R("m_geliehen") > 0) Heile(Mathf.Min(maxLeben * .02f, ist * R("m_geliehen")), true); if (ist > 0 && (gv || Random.value < .5f)) Spiel.I.ui.Zahl(g.Brust + Vector3.up * .4f, Mathf.Max(1, Mathf.RoundToInt(ist)).ToString(), new Color(.6f, 1f, .4f), gv); } }
            }
        }

        // ------------------------------------------------------------ Elemente reagieren
        /// Trägt ein Feind noch den Zustand eines anderen eigenen Elements, geschieht etwas. Höchstens alle anderthalb Sekunden je Feind.
        void Reagiere(Gegner g, Faehigkeit f, Mal m)
        {
            m ??= male.Fuer(g); string alt = m.elementT > 0 ? m.element : null; if (alt == null || alt == f.element) { m.element = f.element; m.elementT = 3; return; } if (m.reaktT > 0) return; m.reaktT = 1.5f; m.elementT = 0;
            float z = 1 + R("m_reaktion"), R0 = 2.6f * (1 + R("m_reaktion") * .25f); var p = g.transform.position; bool Paar(string a, string b) => alt == a && f.element == b || alt == b && f.element == a; string name; var n = f.Neben; float je = z / Mathf.Max(.25f, f.schaden);
            void Um(System.Action<Gegner> a) { var l = Hol(p, R0); foreach (var x in l) a(x); Gib(l); }
            if (Paar("feuer", "eis")) { name = "Dampf"; g.brandT = g.frostT = 0; Wirkung.Rauch(p + Vector3.up, new Color(.8f, .85f, .9f, .6f), 12, 1.2f, 2.2f, 1.6f); Um(x => { x.blendT = Mathf.Max(x.blendT, 2.5f * z); Triff(x, n, .5f * je, Vector3.zero, 0); }); }
            else if (Paar("feuer", "sturm")) { name = "Entladung"; Sprenge(p, R0, f, .9f * je); }
            else if (Paar("feuer", "erde")) { name = "Schlacke"; Zone.Lege(this, p, 1.8f, f.Lache(3), new Color(1f, .42f, .12f)); }
            else if (Paar("feuer", "licht")) { name = "Gleißen"; Wirkung.Licht(p + Vector3.up * 2, new Color(1, .9f, .7f), 60, 12, .4f); Um(x => { x.blendT = Mathf.Max(x.blendT, 2 * z); x.Zustand("feuer", 1, Grundschaden * z); }); }
            else if (Paar("feuer", "gewebe")) { name = "Zündschnur"; Um(x => { Wirkung.Band(g.Brust, x.Brust, .14f, new Color(1f, .5f, .15f) * 1.8f, .35f); x.brandT = 3.5f; x.brandS = Mathf.Max(x.brandS, Grundschaden * .4f * z); }); }
            else if (Paar("feuer", "dunkel")) { name = "Schwarzer Rauch"; Wirkung.Rauch(p + Vector3.up, new Color(.10f, .07f, .12f, .7f), 12, 1.2f, 2, 1.6f); Um(x => Schwaeche(x, f, .25f * z, 4)); }
            else if (Paar("eis", "sturm")) { name = "Splitterblitz"; Springe(g, f, 3, .55f * je); }
            else if (Paar("eis", "erde")) { name = "Bruch"; g.frostT = 0; for (int i = 0; i < 6; i++) Koerper.Wirf(i % 2 == 0 ? "stein" : "kristall", g.Brust, Random.onUnitSphere * 5 + Vector3.up * 3, new Color(.6f, .85f, 1f), .4f, .7f); Triff(g, n, 1.3f * je, Vector3.zero, 0); }
            else if (Paar("eis", "licht")) { name = "Regenbogen"; for (int i = 0; i < 6; i++) Geschoss.Wirf(this, p + Vector3.up * 1.2f, Quaternion.Euler(0, i * 60, 0) * Vector3.forward, f.Splitter, Color.HSVToRGB(i / 6f, .55f, 1f)); }
            else if (Paar("eis", "gewebe")) { name = "Reifnetz"; Wirkung.Zeichne(Zeichen.Netz, p, R0, new Color(.6f, .9f, 1f) * 1.4f, 1.4f); Um(x => { x.fesselT = Mathf.Max(x.fesselT, 1.3f * z / Mathf.Max(1, Mathf.Sqrt(x.schwere))); }); }
            else if (Paar("eis", "dunkel")) { name = "Totenstille"; Verfluche(g, f, .25f * z, 0, 5); g.frostT = Mathf.Max(g.frostT, 4); }
            else if (Paar("sturm", "erde")) { name = "Donnerschlag"; Welle(p, R0, new Color(.75f, .65f, 1f), "erde"); Um(x => x.wankT = Mathf.Max(x.wankT, .9f * z / Mathf.Max(1, Mathf.Sqrt(x.schwere)))); }
            else if (Paar("sturm", "licht")) { name = "Blendblitz"; Pracht.Saeule(f, p, .6f, Color.white * 2.4f, .3f, 0, 0, 7); Triff(g, n, .9f * je, Vector3.zero, 0); g.blendT = Mathf.Max(g.blendT, 3); }
            else if (Paar("sturm", "gewebe")) { name = "Leitfaden"; Springe(g, f, 4, .4f * je); }
            else if (Paar("sturm", "dunkel")) { name = "Schwarzer Blitz"; Pracht.Saeule(f, p, .7f, new Color(.6f, .3f, 1f) * 2.4f, .35f, 0, 0, 8); Triff(g, n, 1.2f * je, Vector3.zero, 0); }
            else if (Paar("erde", "licht")) { name = "Erste Blume"; Heile(maxLeben * .02f * z); Um(x => x.blendT = Mathf.Max(x.blendT, 2)); }
            else if (Paar("erde", "gewebe")) { name = "Wurzelwerk"; for (int i = 0; i < 5; i++) Koerper.Wachse("dorn", p + Quaternion.Euler(0, i * 72, 0) * Vector3.forward * 1.1f, new Color(.45f, .7f, .3f), .9f, 1.2f, 30); g.fesselT = Mathf.Max(g.fesselT, 1.5f * z / Mathf.Max(1, Mathf.Sqrt(g.schwere))); Vergifte(g, f, .6f * z); }
            else if (Paar("erde", "dunkel")) { name = "Grabkälte"; Um(x => Vergifte(x, f, .7f * z)); }
            else if (Paar("licht", "gewebe")) { name = "Goldfaden"; Heile(maxLeben * .025f * z); Wirkung.Band(g.Brust, Brust, .16f, new Color(1f, .9f, .55f) * 1.6f, .4f); }
            else if (Paar("licht", "dunkel")) { name = "Zwielicht"; Welle(p, 1.6f, new Color(1f, .9f, .6f), "licht"); Welle(p, 2.4f, new Color(.5f, .25f, .8f), "dunkel"); Triff(g, n, 1.4f * je, Vector3.zero, 0); }
            else { name = "Schattenfaden"; kraft = Mathf.Min(maxKraft, kraft + 4 * z); Verfluche(g, f, .15f * z, 0, 5); }
            Spiel.I.ui.Zahl(g.Brust + Vector3.up * 1.3f, name, new Color(1f, .95f, .8f), true);
        }

        // ------------------------------------------------------------ Ein Feind fällt
        void Gefallen(Gegner g)
        {
            var p = g.transform.position; var m = male.Von(g); float z; bool traegt = Traegt(g); var fk = m?.f ?? letzte ?? held.Klasse.faehigkeiten[0]; float je = 1 / Mathf.Max(.25f, fk.schaden);
            if (m != null)
            {
                if (m.Verflucht && m.bruch > 0) Knall(p, 2.8f, m.f, m.bruch * je); if (m.Verflucht && m.springt) { var n = Naechster(p, 9); if (n) { Wirkung.Band(p + Vector3.up, n.Brust, .12f, m.f.Farbe * 1.6f, .4f); Verfluche(n, m.f, m.mehr / (1 + R("fluchkraft")), m.scharf, m.f.dauer); male.Fuer(n).springt = true; } } if (m.Verflucht && m.f != null && !m.f.IstGrund && m.f.art is "fluch" or "kette" && m.f.R("erntet") > 0) Heile(maxLeben * m.f.R("erntet"));
                int erben = Mathf.RoundToInt(R("m_erbfluch")) + (m.Vergiftet && R("seuche") > 0 ? 6 : 0); if (erben > 0 && (m.Verflucht || m.Vergiftet)) { var l = Hol(p, 5); foreach (var x in l) { if (erben-- <= 0) break; if (m.Verflucht && R("m_erbfluch") > 0) Verfluche(x, m.f, m.mehr / (1 + R("fluchkraft")), m.scharf, Mathf.Max(3, m.t)); if (m.Vergiftet) { var o = male.Fuer(x); o.f ??= m.f; o.gift = Mathf.Max(o.gift, m.gift); o.giftT = 4.2f; } Wirkung.Band(p + Vector3.up, x.Brust, .10f, new Color(.5f, .95f, .3f), .35f); } Gib(l); }
            }
            SchuldTod(g, m, p); GestaltSieg(p); NebelSieg(p); SchwurSieg(m, p); if (g.brandT > 0) { if (R("m_erbfluch") > 0 && m != null && m.Verflucht) { var l = Hol(p, 5); int n = Mathf.RoundToInt(R("m_erbfluch")); foreach (var x in l) if (x != g && n-- > 0) { x.brandT = 3.5f; x.brandS = Mathf.Max(x.brandS, g.brandS); } Gib(l); } if (R("offenesfeuer") > 0) { var l = Hol(p, 4.2f); foreach (var x in l) if (x != g) { x.brandT = 3.5f; x.brandS = Mathf.Max(x.brandS, g.brandS); Wirkung.Band(p + Vector3.up, x.Brust, .16f, new Color(1f, .5f, .15f) * 1.6f, .35f); } Gib(l); } if ((z = R("warmasche")) > 0) kraft = Mathf.Min(maxKraft, kraft + z); }
            if (g.frostT > 0 && (z = R("scherben")) > 0) { for (int i = 0; i < 7; i++) Koerper.Wirf("kristall", g.Brust, Random.onUnitSphere * 6 + Vector3.up * 2, new Color(.6f, .88f, 1f), .5f, .8f); Knall(p, 3, fk, z * je); } if (traegt && (z = R("m_splittertod")) > 0) Knall(p, 3, fk, z * je);
            if ((z = R("gier")) > 0) { kraft = Mathf.Min(maxKraft, kraft + z); Heile(maxLeben * .003f * z, true); } if ((z = R("spinnrad")) > 0) Kuerze(z); if ((z = R("jagdfieber")) > 0) { jagd = Mathf.Min(z * 5, jagd + z); jagdT = 4; } if ((z = R("nachtraub")) > 0 && traubT <= 0) { traubT = 6; Verbirg(z); }
        }
        /// Explosion durch einen Tod. Kommt einen Augenblick später, damit Ketten sichtbar laufen und nicht alles in einem Bild geschieht.
        void Knall(Vector3 p, float r, Faehigkeit f, float mal) => Spiel.I.Spaeter(.09f, () => { if (this && !tot) Sprenge(p, r, f, mal); });

        // ------------------------------------------------------------ Schutz
        public override bool Verborgen => verborgenT > 0; float verborgenT, festT; Gegner antwort;
        public void Verbirg(float t) { if (!Verborgen) Verschwunden(); verborgenT = Mathf.Max(verborgenT, t); Wirkung.Rauch(transform.position + Vector3.up, new Color(.55f, .58f, .68f, .5f), 9, .7f, 1.8f, 1.2f); figur.Tonung(new Color(.35f, .4f, .55f)); if (tier) tier.Tonung(new Color(.35f, .4f, .55f)); }
        void Zeigen() { if (verborgenT <= -90) return; verborgenT = -99; figur.Tonung(Color.white); if (tier) tier.Tonung(Color.white); }
        /// Neuer Schild ersetzt einen schwächeren.
        void Schilde(float menge, float dauer) { dauer *= 1 + R("schildlang"); schild = Mathf.Max(schild, menge); schildT = Mathf.Max(schildT, dauer); }
        void SchildPlus(float menge, float hoechst, float dauer = 5) { if (schild >= hoechst) return; dauer *= 1 + R("schildlang"); schild = Mathf.Min(hoechst, schild + menge); schildT = Mathf.Max(schildT, dauer); }
        void SchildWeg() { schild = 0; HolzBricht(); float z = R("m_schildschlag"); if (z <= 0 || tot) return; var f = letzte ?? held.Klasse.faehigkeiten[0]; for (int i = 0; i < 10; i++) Koerper.Wirf("kristall", Brust, Quaternion.Euler(0, i * 36, 0) * Vector3.forward * 8 + Vector3.up, f.Farbe, .4f, .6f); Sprenge(transform.position, 4, f, z / Mathf.Max(.25f, f.schaden), 1); }

        protected override float VorTreffer(float d, Schlag s)
        {
            if (nachDirekt) return d; var g = s.von as Gegner; if (Verborgen && g) { Spiel.I.ui.Zahl(Brust, "ins Leere", new Color(.75f, .78f, .9f), false); return 0; }
            if (held.Haus.ausloeser == "gleichgewicht" && ImGleichgewicht && Random.value < held.Haus.zahl) { Spiel.I.ui.Zahl(Brust, "Nebel", new Color(.75f, .85f, .95f), false); Wirkung.Rauch(Brust, new Color(.6f, .7f, .8f, .4f), 4); return 0; }
            if (g && (Verpasst(g) || Daneben(g))) { Spiel.I.ui.Zahl(Brust, "zu spät", new Color(.80f, .76f, .92f), false); return 0; }
            if (Random.value < R("spiegeleis")) { Spiel.I.ui.Zahl(Brust, "gleitet ab", new Color(.7f, .92f, 1f), false); if (g) g.Zustand("eis", 1.6f, d); return 0; }
            if (s.element == "feuer") d *= 1 - Mathf.Min(.6f, R("lederschurz")); if (!g && !s.von) d *= 1 - Mathf.Min(.6f, R("zunge")); float w = 1 - Mathf.Min(.4f, R("schneestille") * Mathf.Min(5, Mathf.Floor(kampfT / 10))); if (g) { var m = male.Von(g); if (m != null && m.t > 0) w *= 1 - Mathf.Min(.6f, m.schwach); if (m != null && m.Verflucht) w *= 1 - Mathf.Min(.5f, R("fluchschutz")); if (g.brandT > 0) w *= 1 - Mathf.Min(.4f, R("brandschutz")); w *= Trugbild.Schutz(this) * GestaltSchutz(g, d) * NebelSchutz(g); } if (stehT > .4f) w *= 1 - Mathf.Min(.5f, R("standfest")); if (leben < maxLeben * .5f) w *= 1 - Mathf.Min(.5f, R("nachtwache")); if (R("m_dienerwacht") > 0) w *= 1 - R("m_dienerwacht") * Mathf.Min(3, Diener.Nahe(this, 6)); d = Deckel(d * w * GlutSchutz() * SegelSchutz(g) * GrundSchutz(g));
            if (g && !g.tot) { antwort = g; antwortD = d; if (!ersterFeind || ersterFeind.tot) ersterFeind = g; } if (R("zorn") > 0) { zornZ = Mathf.Min(R("zorn") * 5, zornZ + R("zorn")); zornT = 6; }
            if (schild > 0) { float a = Mathf.Min(schild, d); schild -= a; d -= a; Aufgefangen(); if (schild <= 0) SchildWeg(); if (d <= 0) { Wirkung.Funken(Brust, new Color(1, .9f, .6f), 5); return 0; } }
            Gutschrift(d); float spaeter = R("aufschub"); if (spaeter > 0) { nachT = Mathf.Max(nachT, 0) + d * spaeter; d *= 1 - spaeter; } if (R("m_blutpfand") > 0) SchildPlus(d * R("m_blutpfand"), maxLeben * .3f); return d;
        }
        float antwortD; bool nachDirekt;
        /// Antwort auf einen Treffer kommt im nächsten Bild, nie mitten im Schlag des Gegners.
        void Antworte()
        {
            var g = antwort; antwort = null; if (!g || g.tot || g.friedlich) return; bool nah = Abst(g.transform.position, transform.position) < 4 + g.radius; float sp = SegenRegel("spiegelt"), z = R("dornen"); var f = SegenMit("spiegelt") ?? held.Klasse.faehigkeiten[0];
            if (sp > 0) { Wirkung.Band(Brust, g.Brust, .16f, f.Farbe * 1.7f, .2f); Triff(g, f.Neben, sp / Mathf.Max(.2f, f.schaden), Weg(transform.position, g) * 6, .5f); if (f.R("gift") > 0) Vergifte(g, f, f.R("gift")); if (f.R("fessel") > 0 && !g.tot) g.fesselT = Mathf.Max(g.fesselT, f.R("fessel")); } if (z > 0 && nah && !g.tot) Triff(g, held.Klasse.faehigkeiten[0].Neben, z, Vector3.zero, 0);
            if (!g.tot) Bezeugt(g); if (z > 0 && nah) Igelbild(g); if (!g.tot) GestaltAntwort(g, nah); if (!g.tot) GlutAntwort(g, nah); if ((z = R("m_gegenschlag")) > 0 && gegenT <= 0) { gegenT = 1.5f; var k = letzte ?? held.Klasse.faehigkeiten[0]; Sprenge(transform.position, 3.4f, k, z / Mathf.Max(.25f, k.schaden), .8f); }
        }
        bool LetzterFaden() { float z = R("letzterfaden"); if (z <= 0 || fadenT > 0) return false; if (R("verblasst") > 0) { if (kraft < maxKraft * .1f) return false; kraft = 0; } fadenT = Mathf.Max(60, 220 - 40 * z); leben = maxLeben * .25f; Schilde(maxLeben * .3f, 4); nachT = 0; festT = .8f; Welle(transform.position, 5, new Color(.9f, .75f, 1f), "licht"); Spiel.I.ui.Hinweis("Ein letzter Faden hält dich."); return true; }

        public void Heile(float m, bool leise = false)
        {
            if (tot || m <= 0) return; m = Verbunden(m) * Mathf.Max(.1f, 1 + w["heilung"]) * Brunnen(); if (Verdunkelt && R("nachtkind") <= 0 && R("nachtsegen") <= 0) m *= .6f; float z = R("naht"); if (z > 0) m *= 1 + z; if (R("umsonstnot") > 0 && leben < maxLeben * R("umsonstnot")) m *= .5f; float grenze = R("keinmorgen") > 0 ? maxLeben * .7f : maxLeben, alt = leben; if (leben < grenze) leben = Mathf.Min(grenze, leben + m); if (leben > alt && Spiel.I.ImKampf) tatHeil += (leben - alt) / maxLeben * 100; float ueber = m - (leben - alt); if ((z = R("ueberheilung")) > 0 && ueber > 0) SchildPlus(ueber, maxLeben * z, 6);
            if (!leise) Mitsingen(); if (leben - alt > maxLeben * .02f) Salz();
            if (!leise && leben - alt > 1) { Spiel.I.ui.Zahl(Brust + Vector3.up, "+" + Mathf.RoundToInt(leben - alt), new Color(.55f, 1, .6f), false); Wirkung.Glut(Brust, new Color(.45f, 1, .55f), 5, .5f, .5f, .6f, 1.6f); }
            if ((z = R("m_heilschlag")) > 0) { heilSumme += m * z; }
        }
        float heilSumme;
        void Leben(float dt)
        {
            float g = R("keinmorgen") > 0 ? maxLeben * .7f : maxLeben, reg = S("regen"); if (inFlaeche > 0 && R("m_heimat") > 0) reg += maxLeben * .012f; if (leben < g) leben = Mathf.Min(g, leben + reg * dt); bool ruht = R("ohneruhe") > 0 && !laeuft; if (!ruht) kraft = Mathf.Min(maxKraft, kraft + (Spiel.I.Hitze >= 60 ? .5f : 1) * (w["kraftRegen"] * (Spiel.I.ImKampf ? 1 : 4) * (ImGleichgewicht ? 1.25f : 1) * (1 - Mathf.Min(.8f, R("zaeh"))) * (leben < maxLeben * .5f ? 1 + R("kraftnot") : 1) + SegenRegel("fluss")) * dt);
            if (R("ruht") > 0 && Mathf.Abs(waage) > 60) leben = Mathf.Max(1, leben - maxLeben * .02f * dt); if (nachT > 0) { float d = Mathf.Min(nachT, Mathf.Max(nachT * .35f, maxLeben * .02f) * dt); nachT -= d; if (leben - d > 1) leben -= d; else { nachDirekt = true; nachT = 0; Treffe(new Schlag { schaden = d + 5 }); nachDirekt = false; } }
        }
        /// Alle Uhren der Gaben, Pfade und Sterne
        void Nebenher(float dt)
        {
            if (tot) return; zornT -= dt; if (zornT <= 0) zornZ = 0; if (taktT > 0 && (taktT -= dt) <= 0) taktNr = 0; jagdT -= dt; if (jagdT <= 0) jagd = 0; fadenT -= dt; gegenT -= dt; hilfeT -= dt; traubT -= dt; sonneT -= dt; heilT -= dt; beseeltT -= dt; berstT -= dt; sprungT -= dt; inFlaeche -= dt; nachRolle += dt; verschwindT -= dt; SchuldUhren(dt); GestaltUhren(dt); NebelUhren(dt); SchwurUhren(dt); TuerUhren(dt); WinterUhren(dt); LiedUhren(dt); SchmiedUhren(dt); GlutUhren(dt); SegelUhren(dt); GrundUhren(dt); TatTakt(dt); if (!Spiel.I.ImKampf) ersterZauber = true;
            if (verborgenT > 0) { verborgenT -= dt; if (verborgenT <= 0) Zeigen(); else { blindT -= dt; if (blindT <= 0) { blindT = .2f; var l = Hol(transform.position, 14); foreach (var g in l) g.blendT = Mathf.Max(g.blendT, .3f); Gib(l); } } } if (lastTat > 2) ruheSchlag = R("lautlos") > 0;
            if (antwort) Antworte(); if (heilSumme > 0 && heilT <= 0 && heilSumme > maxLeben * .02f) { heilT = .6f; var f = letzte ?? held.Klasse.faehigkeiten[0]; float z = heilSumme / Grundschaden / Mathf.Max(.25f, f.schaden); heilSumme = 0; Wirkung.Zeichne(Zeichen.Welle, transform.position, 3.6f, new Color(.55f, 1f, .6f) * 1.6f, .4f); Rundum(transform.position, 3.6f, f.Neben, 0, Mathf.Min(z, 4 / Mathf.Max(.25f, f.schaden))); }
            if (R("schildruhe") > 0 && stehT > .5f && (schrittSchild -= dt) <= 0) { schrittSchild = 1; SchildPlus(maxLeben * R("schildruhe"), maxLeben * .33f, 4); } if (R("m_letztehilfe") > 0 && leben < maxLeben * .33f && hilfeT <= 0) { hilfeT = 45; AllesBereit(); Heile(maxLeben * R("m_letztehilfe")); Welle(transform.position, 4, new Color(1f, .9f, .7f), "licht"); Spiel.I.ui.Hinweis("Noch nicht. Alles ist wieder bereit."); }
            if (wirbelT > 0) WirbelTakt(dt); if (strahlT > 0) StrahlTakt(dt); MaleTakt(dt);
        }
        float blindT, verschwindT;
        /// Beginn der Rolle: was Ausweichen auslöst
        void NachRolle()
        {
            Reigen(); nachRolle = tatRolle = 0; sprungT = 1.6f; rollSchlag = true; float z; var f = letzte ?? held.Klasse.faehigkeiten[0]; if ((z = R("m_spurlos")) > 0) { var k = f.Lache(3).Kopie(); k.schaden = z * .5f; Zone.Lege(this, transform.position, 1.9f, k, f.Farbe); } if ((z = R("m_verschwinden")) > 0 && verschwindT <= 0) { verschwindT = 7; Verbirg(z); }
        }
        /// Für Flächen: der Held steht gerade in einer eigenen
        public void InFlaeche(Faehigkeit f) { inFlaeche = .7f; if (f.element == "feuer") sohleT = .7f; }
    }
}
