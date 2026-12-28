using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Nachtjahre
{
    /// Eine Halle, mehrere Helden: Wer eröffnet hat, sagt an, welche Halle steht und was in ihr geschieht.
    public partial class Spiel
    {
        int saatJetzt; bool raeumt; public bool Raeumt => raeumt; float alleTotT, hilfT; string passGesagt; Mitspieler hilft; public float HilfeFuer(Mitspieler m) => hilft && hilft == m ? Mathf.Clamp01(hilfT / Hilfszeit) : 0; const float Hilfszeit = 2.6f; float gastSuche;

        // ------------------------------------------------------------ Öffnen und schließen
        /// Aus dem Menü oder vom Titel aus: Die eigene Halle steht den anderen offen.
        public void OeffneHalle(bool internet) { if (held == null) return; if (!InHalle) { Held.Platz = held.platz; Betrete(); } Netz.Eroeffne(internet); }
        public void NetzOffen() { foreach (var g in Gegner.Alle) g.Unbekannt(); Leib.Unbekannt(); passGesagt = held.Reisepass(); Gegner.AlleHaerten(); }
        public void NetzZuEnde(bool gast)
        {
            Halle(); if (!InHalle) { held?.Heim(); return; } if (gast) { Sichern(); held.Heim(); Titel(); return; } Gegner.AlleHaerten(); if (spieler.tot && ui.Offen == false) ui.Zeige("Gefallen");
        }
        void Halle() { hilft = null; hilfT = alleTotT = 0; }

        // ------------------------------------------------------------ Welche Halle steht
        public void SchreibeHalle(Puffer p)
        {
            p.I(saatJetzt).B(held.halle).B(held.nacht).B(held.TatenFuerGast.Count); foreach (var t in held.TatenFuerGast) p.S(t); int m = 0; for (int i = 0; i < hallen.schreine.Count; i++) if (hallen.schreine[i].brennt || hallen.schreine[i].Laedt) m |= 1 << i; p.B(m).J(hallen.tor && hallen.tor.Offen).J(mutterDa).J(sieg).V(spieler.transform.position); if (hallen.werk) hallen.werk.Schreibe(p); if (hallen.nacht) hallen.nacht.Schreibe(p);
        }
        public void BetreteGast(Puffer p)
        {
            int saat = p.I(), halle = p.B(), nacht = p.B(); var taten = new List<string>(); for (int k = p.B(); k > 0; k--) taten.Add(p.S()); int brennt = p.B(); bool offen = p.J(), kampf = p.J(), vorbei = p.J(); var ort = p.V(); if (InHalle) Sichern(); held.WerdeGast(halle, nacht, taten); Betrete(saat);
            for (int i = 1; i < hallen.schreine.Count; i++) if ((brennt >> i & 1) != 0) hallen.schreine[i].Entfache(); if (offen) hallen.tor.Oeffne(); if (hallen.werk) Glutwerk.Lies(p, hallen.werk); if (hallen.nacht) Nachtwerk.Lies(p, hallen.nacht); mutterDa = kampf; sieg = vorbei; if (vorbei) SetzeAbgang(); spieler.transform.position = Neben(ort); fokus = spieler.transform.position; passGesagt = held.Reisepass(); Netz.StelleAlle(); Leib.ZeigeAlle(-1); Netz.Neu(Post.Bereit).Fest();
        }
        Vector3 Neben(Vector3 o) => hallen.gitter.Schiebe(o + Quaternion.Euler(0, 40 + Netz.Nr * 110, 0) * Vector3.forward * 1.7f, .45f);
        void SagHalle() { if (!Netz.An || Netz.Gast) return; Netz.StelleAlle(); if (!Netz.Zuhoerer) return; SchreibeHalle(Netz.Neu(Post.Halle)); Netz.Lege(true); }
        public void ZeigeAlles(byte wem) { Gegner.ZeigeAlle(wem); Leib.ZeigeAlle(wem); Gegner.AlleHaerten(); }

        /// Zwanzigmal in der Sekunde
        public void Netzschritt()
        {
            Funk.Fuelle(1 / 20f); Mitspieler.Sage(spieler); Gegner.Netzschritt(); Leib.Netzschritt(); if (spieler.Umgezogen) { spieler.Umgezogen = false; var s = held.Reisepass(); if (s != passGesagt) { passGesagt = s; Netz.Neu(Post.Held).B(Netz.Nr).S(s).Fest(); } }
        }

        // ------------------------------------------------------------ Was in der Halle geschieht
        public void Melde(Anlass a, Action<Puffer> mehr = null) { if (Netz.Gast || !Netz.Zuhoerer) return; var p = Netz.Neu(Post.Ereignis).B((int)a); mehr?.Invoke(p); p.Fest(); }
        public void Ereignis(Anlass a, Puffer p)
        {
            switch (a)
            {
                case Anlass.Schrein: { int i = p.B(); if (i < hallen.schreine.Count) hallen.schreine[i].Beginne(); break; }
                case Anlass.Besiegt: if (Funk.Wer(p.U()) is Gegner g) Besiegt(g); break;
                case Anlass.Mutter: MutterBesiegt(p.V()); break;
                case Anlass.Endkampf: Herein(p.V()); break;
                case Anlass.Bresche: BrescheAnsagen(); break;
                case Anlass.Neubeginn: Weiter(true); break;
                case Anlass.Glutwerk: if (hallen.werk) hallen.werk.Tu((Was)p.B(), p.B(), false); break;
                case Anlass.Nachtwerk: if (hallen.nacht) hallen.nacht.Hoere(p); break;
                case Anlass.Szene: Szenenende(); break;
            }
        }
        /// Worum ein Gast bittet
        public void Bitte(byte von, Wunsch w, Puffer p)
        {
            switch (w)
            {
                case Wunsch.Wecken: if (Funk.Wer(p.U()) is Gegner g && !g.tot) g.Wecke(); break;
                case Wunsch.Schrein: { int i = p.B(); if (i < hallen.schreine.Count) hallen.schreine[i].Beginne(); break; }
                case Wunsch.Helfen: { byte n = p.B(); if (n == Netz.Nr) spieler.Aufgeholfen(); else Netz.Neu(Post.Bitte).B((int)Wunsch.Helfen).Nur(n); break; }
                case Wunsch.Weiter: if (sieg && !ui.Fragt) Tiefer(); break;
                case Wunsch.Nachtwerk: if (hallen.nacht) hallen.nacht.Bitte(von, p.B(), p.B()); break;
                case Wunsch.Loch: if (hallen.nacht) hallen.nacht.Reisse_(p.V()); break;
            }
        }

        /// Alle stehen im Raum, bevor sich das Tor schließt. Wer noch draußen ist, wird hereingeholt.
        void Herein(Vector3 p)
        {
            var r = Mutterraum; if (quest) quest.Endkampf(); mutterDa = true; hallen.tor.Schliesse(); var c = spieler.transform.position / 2; if (spieler.tot || c.x <= r.r.xMin + 1 || c.x >= r.r.xMax - 1 || c.z <= r.r.yMin + 1 || c.z >= r.r.yMax - 1) { spieler.transform.position = Neben(p); fokus = spieler.transform.position; spieler.Aufgeholfen(); Spieler.Welle(spieler.transform.position, 2.5f, new Color(.6f, .85f, 1f), "licht"); }
        }
        Raum Mutterraum => hallen.raeume.First(r => r.art == Raumart.Mutter);
        Kaempe AmTor() { var r = Mutterraum; foreach (var k in Kaempe.Alle) { if (k.tot) continue; var c = k.transform.position / 2; if (c.x > r.r.xMin + 2 && c.x < r.r.xMax - 2 && c.z > r.r.yMin + 2 && c.z < r.r.yMax - 2) return k; } return null; }
        /// Der Endgegner bei den Gästen: gleicher Körper, gleiche Musik, gerechnet wird anderswo.
        public Endgegner RufeFern() { mutterDa = true; mutter = Endgegner.Rufe(Mutterraum); return mutter; }
        void SetzeAbgang() => Abgang.Setze(Mutterraum.Mitte + hallen.ringSeite * 7.4f);
        void BrescheAnsagen() { ui.Titelkarte("Die Bresche", "Halte sie, bis das Tor verkeilt ist"); ui.Lies("Stimme Bresche", "Vierzehn Schmiede sind in diese Bresche gegangen. Fünf stehen noch. Die mit dem Hammer heißt Tinwen, und niemand hat ihr befohlen, hier zu sein."); Ton.Musik(Klangname(Ge.musikBoss)); }

        // ------------------------------------------------------------ Fallen und aufhelfen
        float draussenT;
        /// Im Endkampf ist das Tor zu. Wen ein Stoß trotzdem hinausträgt, der stünde sonst für immer davor.
        void Zurueckholen(float dt)
        {
            if (!mutterDa || sieg || spieler.tot) { draussenT = 0; return; } var r = Mutterraum; var c = spieler.transform.position / 2; bool drin = c.x > r.r.xMin && c.x < r.r.xMax && c.z > r.r.yMin && c.z < r.r.yMax && hallen.gitter.Frei(spieler.transform.position); draussenT = drin ? 0 : draussenT + dt; if (draussenT < 2) return;
            draussenT = 0; spieler.transform.position = Neben(r.Mitte); fokus = spieler.transform.position; Spieler.Welle(spieler.transform.position, 2.5f, new Color(.6f, .85f, 1f), "licht");
        }
        /// Im Endkampf bleibt liegen, wer fällt, bis ihm jemand aufhilft. Liegen alle, beginnt der Kampf von vorn.
        public bool MussWarten => Netz.An && mutterDa && !sieg && !Kaempe.AlleTot;
        void Beistand(float dt)
        {
            Zurueckholen(dt); if (!Netz.An) return; if (!Netz.Gast && mutterDa && !sieg && Kaempe.AlleTot) { alleTotT += dt; if (alleTotT > 3) { alleTotT = 0; Melde(Anlass.Neubeginn); Weiter(true); return; } } else alleTotT = 0;
            Mitspieler n = null; if (!spieler.tot) foreach (var k in Kaempe.Alle) if (k is Mitspieler m && m.tot && (m.transform.position - spieler.transform.position).sqrMagnitude < 5.3f) { n = m; break; }
            if (n != hilft) { hilft = n; hilfT = 0; if (n) ui.Hinweis("Bleib bei " + n.held.name + ", dann hilfst du auf"); } if (!n) return; hilfT += dt; if (UnityEngine.Random.value < dt * 20) Wirkung.Glut(n.transform.position + Vector3.up * .3f, new Color(1f, .8f, .45f), 1, .5f, .35f, .8f, 1.2f);
            if (hilfT < Hilfszeit) return; hilfT = -3; if (Netz.Gast) Netz.Neu(Post.Bitte).B((int)Wunsch.Helfen).B(n.wer.nr).Fest(); else Netz.Neu(Post.Bitte).B((int)Wunsch.Helfen).Nur(n.wer.nr);
        }
        readonly List<Vector3> stehen = new(); int stroemWar;
        /// Bei dem, der eröffnet hat, führen die Wege der Feinde zum jeweils nächsten Helden.
        void Stroeme(Vector3 p)
        {
            if (Kaempe.Alle.Count < 2) { hallen.gitter.Stroeme(p, 42); return; } stehen.Clear(); foreach (var k in Kaempe.Alle) if (!k.tot) stehen.Add(k.transform.position); if (stehen.Count == 0) stehen.Add(p); hallen.gitter.Stroeme(stehen, 42);
        }
        int Felder(Vector3 p) { int z = hallen.gitter.Index(p); if (Kaempe.Alle.Count > 1) foreach (var k in Kaempe.Alle) z = z * 397 ^ hallen.gitter.Index(k.transform.position); return z; }
    }

    public partial class Gegner { public void Unbekannt() => gemeldet = false; }
    public partial class Spieler
    {
        /// Kleidung oder Waffen haben sich geändert
        [NonSerialized] public bool Umgezogen;
        public void Geschoben(Vector3 sofort, Vector3 wind) { if (tot || Unverwundbar) return; if (sofort != Vector3.zero) Schub(Vector3.ClampMagnitude(sofort, 4)); if (wind != Vector3.zero) Wehe(wind); }
    }

    public partial class Held
    {
        /// Was die anderen über diesen Helden wissen müssen: Name, Haus, Klasse, Stufe, was er trägt.
        public string Reisepass()
        {
            var h = JsonUtility.FromJson<Held>(JsonUtility.ToJson(this)); h.rucksack.Clear(); h.koennen.Clear(); h.fortschritt.Clear(); h.geschenkt.Clear(); h.taten.Clear(); h.steine.Clear(); h.maechte.Clear(); h.angeheftet.Clear(); h.geoeffnet.Clear(); h.leiste = null; h.sterne = new() { 0 }; h.spielzeit = h.ep = 0; h.glut = h.besiegt = h.elbenblut = 0; return JsonUtility.ToJson(h);
        }
        public static Held AusPass(string s) { try { var h = string.IsNullOrEmpty(s) || s.Length > 40000 ? null : JsonUtility.FromJson<Held>(s); if (h == null) return null; h.name = (h.name ?? "").Trim(); if (h.name.Length > 24) h.name = h.name[..24]; if (h.name == "") h.name = "Ohne Namen"; h.haus ??= "valunas"; h.klasse ??= "schildwacht"; h.an ??= new(); return h; } catch (Exception e) { Debug.LogWarning("Netz: Held nicht lesbar: " + e.Message); return null; } }

        /// Zu Gast in einer fremden Halle gelten deren Ort, Nacht und Entscheidungen. Der eigene Weg wartet solange und wird allein gespeichert.
        class Eigenes { public int halle, tiefste, erzaehlt, nacht, nachtFrei; public List<string> taten; } [NonSerialized] Eigenes eigen; public bool ZuGast => eigen != null;
        Eigenes Stelle() => new() { halle = halle, tiefste = tiefste, erzaehlt = erzaehlt, nacht = nacht, nachtFrei = nachtFrei, taten = taten }; void Nimm(Eigenes e) { halle = e.halle; tiefste = e.tiefste; erzaehlt = e.erzaehlt; nacht = e.nacht; nachtFrei = e.nachtFrei; taten = e.taten; }
        public void WerdeGast(int h, int n, List<string> t) { eigen ??= Stelle(); halle = h; nacht = n; taten = t; }
        public void Heim() { if (eigen == null) return; Nimm(eigen); eigen = null; }
        /// Wer im eigenen Weg an derselben Stelle steht, kommt auch zu Hause weiter.
        public void GastSieg() { if (eigen == null || eigen.halle != halle) return; eigen.halle = Naechste(eigen.halle); eigen.tiefste = Mathf.Max(eigen.tiefste, eigen.halle); eigen.erzaehlt = Mathf.Max(eigen.erzaehlt, halle); eigen.nachtFrei = Mathf.Max(eigen.nachtFrei, nachtFrei); }
        /// Führt etwas mit dem eigenen Stand aus, auch zu Gast
        public void MitEigenem(Action a) { if (eigen == null) { a(); return; } var gast = Stelle(); Nimm(eigen); try { a(); } finally { Nimm(gast); } }
    }
}
