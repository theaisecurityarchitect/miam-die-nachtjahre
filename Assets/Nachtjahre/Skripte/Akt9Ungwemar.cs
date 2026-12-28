using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Ungwemar: die Achte, die Schwester auf der Brücke und der Rat von 3065. Kinder kommen hier nur als Leute vor, die gehen oder stehen. Kein Feind sieht sie, und nichts trifft sie.
    public partial class Spiel
    {
        /// So viel, wie der Kampf in diesem Raum wert gewesen wäre.
        public void Stillelohn(float ep) { Ep(ep * N.ep * (1 + .17f * (Gefahr - 1))); ui.Zahl(spieler.Brust + Vector3.up * 1.2f, "ungesehen", new Color(.78f, .72f, 1f), true); }
        /// Einmal, wenn die Halle steht. Nur beim Wirt.
        public void StadtBeginnt()
        {
            if (!held.Tat("klopfen_auf")) return; var b = hallen.Bruecken().Where(b => b.nach.art != Raumart.Mutter).OrderBy(b => b.nach.tiefe).ThenBy(b => (b.m - hallen.start).sqrMagnitude).ToList(); if (b.Count == 0) return; var (m, r, _, _) = b[Mathf.Min(1, b.Count - 1)]; Schwester.Stelle(m + Vector3.Cross(Vector3.up, r) * 1.45f, r);
        }

        // ------------------------------------------------------------ Die Achte
        bool achteDa; void Stadtlicht(Schrein s, int flammen) { if (flammen == 2 && !held.Entschieden("achte") && !achteDa) { achteDa = true; var h = hallen; DieAchte(s); Spaeter(4, () => { if (hallen == h) achteDa = false; }); } else if (flammen == 3) Spaeter(2.5f, () => AmTorDieAchte()); }
        void DieAchte(Schrein s) => Rufe("Achte", "Stehen", s, "Jemand hat dir zugesehen", "Mit dem Mädchen sprechen", "Die Achte",
            "Ein Mädchen, das beim Lied immer wach geblieben ist. Sie sagt, sie heiße „Die Achte“. Einen Namen bekommt man hier erst, wenn man glaubt.",
            new[] { "Sie fragen, ob sie mitwill", "Ihr den Weg zeigen und vorausgehen" }, (b, n) =>
            {
                if (n == 0)
                {
                    held.Merke("achte_gefragt"); ui.Lies("Stimme Achte1", "Das hat sie noch niemand gefragt. Sie denkt nach. Sie denkt so lange nach, dass auf der Brücke Schritte zu hören sind."); var o = b.transform.position; var h = hallen; Gegner wache = null; bool genickt = false;
                    Spaeter(6, () => { if (hallen != h || Kaempe.AlleTot) return; var r = h.RaumBei(o); var tore = r == null ? null : h.Eingaenge(r); var p = tore == null || tore.Count == 0 ? h.gitter.Schiebe(o + Vector3.right * 6, .5f) : tore[Random.Range(0, tore.Count)]; wache = Gegner.Setze(Daten.I.Gegner("brueckenwache"), h.gitter.Schiebe(p, .5f), null); wache.Wecke(); Gegnerzahl++; ui.Hinweis("Eine Wache kommt über die Brücke"); });
                    Jeden(120, dt => { if (genickt || hallen != h || !b || wache is null || wache && !wache.tot && !wache.friedlich) return; genickt = true; Spaeter(1.2f, () => { if (hallen != h || !b) return; ui.Lies("Stimme Achte2", "Dann nickt sie. „Ja“, sagt sie, sehr deutlich, damit es zählt."); Ep(100 * (1 + .17f * (Gefahr - 1))); Kinderzug.Schicke(b.transform.position, 1); b.Verschwinde(); }); }); return;
                }
                held.Merke("achte_weg"); ui.Lies("Stimme Achte3", "Du gehst voraus und siehst dich nicht um. Erst hörst du ein Paar Füße hinter dir, dann sind es drei. Sie hat zwei andere geweckt."); Fund.WirfGlut(80 + Gefahr * 8, spieler.transform.position); Kinderzug.Schicke(b.transform.position, 3); b.Verschwinde();
            });
        /// Bevor jemand durch das letzte Tor geht, sagt sie, dass dort drinnen niemand mehr ist, den man verletzen könnte.
        void AmTorDieAchte()
        {
            if (!hallen || !hallen.tor || sieg || mutterDa) return; var r = Mutterraum; var tor = hallen.Eingaenge(r.von).OrderBy(p => (p - hallen.tor.transform.position).sqrMagnitude).FirstOrDefault(); if (tor == default) return; var zu = tor - hallen.tor.transform.position; zu.y = 0; zu.Normalize(); Torwacht.Stelle(hallen.gitter.Schiebe(tor + zu * 1.2f + Vector3.Cross(Vector3.up, zu) * 2.2f, .4f), held.Entschieden("achte"));
        }

        // ------------------------------------------------------------ Zehn Jahre danach
        /// Der Anschlag von 3058 in einem Satz, dann der Rat von 3065 als Tafel.
        void Rat3065(Vector3 p, float warte)
        {
            const string Gift = "Drei Jahre danach gibt jemand Morniel Gift. Sie trinkt aus und bittet um einen zweiten Becher, damit der Rat es versteht."; var h = hallen; Spaeter(warte, () => ui.Lies("Stimme Rat3058", Gift)); warte += Oberflaeche.Lesezeit("Stimme Rat3058", Gift) + 1.5f; bool gefragt = held.Tat("achte_gefragt");
            Spaeter(warte, () =>
            {
                if (hallen != h) return; ui.Frage("Vor dem Rat, im Jahr 3065", (gefragt ? "Sie ist inzwischen so groß wie du. Vierzehn Häuser sitzen im Halbkreis und haben Fragen vorbereitet. „Einer von euch hat mich einmal gefragt, ob ich will“, sagt sie. " : "Sie ist inzwischen so groß wie du. Hinter ihr stehen zwei, die sie damals geweckt hat. Vierzehn Häuser sitzen im Halbkreis und haben Fragen vorbereitet. ") + "Auf die Fragen antwortet sie nicht. Sie sagt nur, wie das Lied geht, Zeile für Zeile, ohne es zu singen. Danach wird abgestimmt.\n\nElf Hände dafür. Drei dagegen.", new[] { new Oberflaeche.Antwort("Zuhören, bis es still ist") }, _ => { held.Merke("rat3065_gehoert"); Sichern(); }, "Die Achte");
            });
        }
    }

    /// Die Schwester des Weißhaarigen aus Nandemar. Sie steht auf einer Brücke, und wenn man vorbeigeht, sieht sie weg. Mehr kann sie nicht tun, und es ist viel.
    public class Schwester : MonoBehaviour
    {
        Vector3 blick, aus; bool gesagt; Figur figur;
        public static void Stelle(Vector3 p, Vector3 laengs)
        {
            var o = new GameObject("Schwester"); o.transform.SetParent(Spiel.I.hallen.transform, false); o.transform.position = Spiel.I.hallen.gitter.Schiebe(p, .4f); var s = o.AddComponent<Schwester>(); s.aus = Vector3.Cross(Vector3.up, laengs); /* über das Geländer ins Nichts */ s.blick = -laengs; o.transform.rotation = Quaternion.LookRotation(s.blick); s.figur = Kleiderkammer.Zieh("Weisshaar", o.transform); if (s.figur.waffe) s.figur.waffe.SetActive(false); s.figur.Lauf("Stehen"); Leib.An(o);
        }
        void Update()
        {
            float dt = Time.deltaTime; if (dt <= 0 || Spiel.I.Pausiert) return; bool nah = Kaempe.Nah(transform.position, 5.2f); transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(nah ? aus : blick), dt * 3.5f); if (!nah || gesagt) return; gesagt = true; using var _ = Funk.In(Funk.Kreis.Welt); Spiel.I.ui.Lies("Stimme Schwester", "Auf der Brücke steht eine Frau mit weißem Haar. Sie sieht dich kommen, und dann sieht sie lange ins Nichts, bis du vorbei bist. Ihr Bruder hat einmal an deinem Feuer gesessen.");
        }
    }

    /// Kinder auf dem Weg zurück zur ersten Laterne. Sie gehen hintereinander, und dort bleiben sie stehen.
    public class Kinderzug : MonoBehaviour
    {
        List<Vector3> weg; float warte, frist = 90; Figur figur; bool da;
        public static void Schicke(Vector3 von, int zahl)
        {
            var h = Spiel.I.hallen; for (int i = 0; i < zahl; i++) { var o = new GameObject(i == 0 ? "Die Achte" : "Ein Kind"); o.transform.SetParent(h.transform, false); o.transform.position = h.gitter.Schiebe(von + Quaternion.Euler(0, i * 120, 0) * Vector3.forward * (i == 0 ? 0 : .9f), .3f); o.transform.localScale = Vector3.one * (1 - .08f * i); var k = o.AddComponent<Kinderzug>(); k.figur = Kleiderkammer.Zieh("Achte", o.transform); if (k.figur.waffe) k.figur.waffe.SetActive(false); k.figur.Lauf("Stehen"); k.warte = 1 + i * 1.1f; k.weg = h.gitter.Weg(o.transform.position, h.Rastplatz(5 + i), .3f); Leib.An(o); }
        }
        void Update()
        {
            float dt = Time.deltaTime; if (da || dt <= 0 || Spiel.I.Pausiert) return; if (warte > 0) { warte -= dt; return; } frist -= dt; while (weg.Count > 0) { var z = weg[0] - transform.position; z.y = 0; if (z.magnitude < .25f) { weg.RemoveAt(0); continue; } if (frist <= 0) break; var v = z.normalized; transform.position = Spiel.I.hallen.gitter.Bewege(transform.position, v * (2.6f * dt), .25f); transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(v), dt * 8); figur.Lauf("Gehen", 1.5f); return; } da = true; figur.Lauf("Stehen");
        }
    }

    /// Die Achte vor dem letzten Tor. Sie wartet, bis jemand kommt, sagt einen Satz und bleibt draußen.
    public class Torwacht : MonoBehaviour
    {
        bool gesagt, kennt; Figur figur;
        public static void Stelle(Vector3 p, bool kennt) { var h = Spiel.I.hallen; var o = new GameObject("Die Achte am Tor"); o.transform.SetParent(h.transform, false); o.transform.position = p; var z = h.tor.transform.position - p; z.y = 0; if (z.sqrMagnitude > .01f) o.transform.rotation = Quaternion.LookRotation(z); var t = o.AddComponent<Torwacht>(); t.kennt = kennt; t.figur = Kleiderkammer.Zieh("Achte", o.transform); if (t.figur.waffe) t.figur.waffe.SetActive(false); t.figur.Lauf("Stehen"); Leib.An(o); }
        void Update()
        {
            if (Spiel.I.Pausiert) return; var k = Kaempe.Naechster(transform.position); if (!k) return; var z = k.transform.position - transform.position; z.y = 0; if (z.magnitude > 5.5f) return; if (z.sqrMagnitude > .1f) transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(z), Time.deltaTime * 4); if (gesagt) return; gesagt = true; using var _ = Funk.In(Funk.Kreis.Welt); Spiel.I.ui.Lies(kennt ? "Stimme Achte4" : "Stimme Achte5", (kennt ? "" : "Vor dem Tor steht ein Mädchen. ") + "„Da drin ist keins mehr“, sagt sie. „Ich habe alle hinausgebracht, während sie gesungen hat. Sie hat nicht aufgehört.“");
        }
    }
}
