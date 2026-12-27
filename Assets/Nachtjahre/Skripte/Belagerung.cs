using System;
using System.Collections.Generic;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Verbündeter, der einen Posten hält. Er kann nicht fallen: Wer fünf Schmiede zählt, zählt am Ende fünf.
    public class Gefaehrte : MonoBehaviour
    {
        public static readonly List<Gefaehrte> Alle = new(); public Figur figur; Vector3 posten, blick; float pause, such, tat; Gegner ziel; bool keilt; Gitter G => Spiel.I.hallen.gitter;
        void OnEnable() => Alle.Add(this); void OnDisable() => Alle.Remove(this);
        public static Gefaehrte Stelle(string figur, Vector3 p, Vector3 blick, Color farbe)
        {
            var o = new GameObject(figur); o.transform.SetParent(Spiel.I.hallen.transform, false); o.transform.SetPositionAndRotation(p, Quaternion.LookRotation(blick)); var g = o.AddComponent<Gefaehrte>(); g.posten = p; g.blick = blick; g.figur = Instantiate(Bestand.I.Figur(figur), o.transform).GetComponent<Figur>(); g.figur.Hausfarbe(farbe); g.figur.Lauf("Bereit"); g.pause = Random.value; Leib.An(o); return g;
        }
        /// Zum Tor: Jetzt werden Keile geschlagen, nicht mehr Orks.
        public void Verkeile(Vector3 p, Vector3 r) { posten = p; blick = r; keilt = true; ziel = null; }
        /// Geht mit dem Helden. Wer den Anschluss verliert, holt ihn ein, wenn niemand hinsieht.
        public void Folge(Vector3 p, Vector3 r) { posten = p - r * 1.8f + Quaternion.Euler(0, 90, 0) * r * (Alle.IndexOf(this) % 2 == 0 ? 1.5f : -1.5f); var ab = p - transform.position; ab.y = 0; if (ab.sqrMagnitude > 196) { transform.position = Klassenquest.Stehplatz(p, 2.4f); ziel = null; } }
        void Update()
        {
            using var _kreis = Funk.In(Funk.Kreis.Welt); float dt = Time.deltaTime; if (Spiel.I.Pausiert || dt <= 0) return; pause -= dt; such -= dt; tat -= dt; var p = transform.position; if (tat > 0) { Dreh(dt); return; }
            if (!keilt && such <= 0) { such = .4f; ziel = null; float best = 110; foreach (var g in Gegner.Alle) { if (g.tot || g.friedlich || !g.wach || g is Endgegner) continue; float d = (g.transform.position - posten).sqrMagnitude; if (d < best) { best = d; ziel = g; } } }
            var hin = (ziel && !ziel.tot ? ziel.transform.position : posten) - p; hin.y = 0; float weit = ziel ? 1.5f + ziel.radius : .25f;
            if (hin.magnitude > weit) { var n = G.Bewege(p, hin.normalized * 4.4f * dt, .4f); if (keilt && (n - p).sqrMagnitude < 1e-6f) n = p + hin.normalized * 4.4f * dt; transform.position = n; blick = Vector3.Slerp(blick, hin.normalized, dt * 9); figur.Lauf("Laufen", 1.05f); Dreh(dt); return; }
            if (ziel) { blick = hin.normalized; if (pause <= 0) Schlage(ziel); else figur.Lauf("Bereit"); }
            else if (keilt) { blick = Vector3.Slerp(blick, Torseite, dt * 6); if (pause <= 0) { pause = Random.Range(1.0f, 1.5f); tat = .8f; figur.Tat("Schnitt3", .8f); Spiel.I.Spaeter(.42f, () => { if (!this) return; var q = transform.position + transform.forward * .9f + Vector3.up * .7f; Ton.Spiele("Hammer", q, .55f); Wirkung.Funken(q, new Color(1, .75f, .4f) * 2, 7, 5); }); } }
            else figur.Lauf("Bereit"); Dreh(dt);
        }
        public Vector3 Torseite = Vector3.forward;
        void Schlage(Gegner g) { pause = Random.Range(1.0f, 1.5f); tat = .55f; figur.Tat(Random.value < .5f ? "Schnitt" : "Schnitt3", .7f); Spiel.I.Spaeter(.30f, () => { if (!this || !g || g.tot || g.friedlich) return; Ton.Spiele("Hammer", g.transform.position, .5f); Wirkung.Funken(g.Brust, new Color(1, .8f, .5f) * 1.6f, 5, 5); g.Treffe(new Schlag { schaden = Spiel.I.spieler.Grundschaden * 1.1f, element = "erde", stoss = blick * 5, zustand = .4f }); }); }
        void Dreh(float dt) { if (blick.sqrMagnitude > .01f) transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(blick), dt * 10); }
    }

    /// Das zerbrochene Flusstor. Drei Wellen lang steht der Held neben fünf Schmieden, dann kommt der, der es aufgebrochen hat.
    public class Bresche : MonoBehaviour
    {
        static readonly string[][] Wellen = { new[] { "grubenlaeufer", "grubenlaeufer", "grubenlaeufer", "grubenlaeufer", "grubenlaeufer", "grubenlaeufer", "brandwerfer" }, new[] { "aschhaut", "aschhaut", "rednerin", "grubenlaeufer", "grubenlaeufer", "grubenlaeufer", "brandwerfer" }, new[] { "brecher", "brecher", "aschhaut", "aschhaut", "rednerin", "brandwerfer" } };
        static readonly string[] Rufe = { "Sie kommen durch die Bresche", "Die zweite Welle", "Mauerbrecher! Die dritte Welle" };
        Raum r; Action danach; int welle; float warte = 4.2f, seit; readonly List<Gegner> da = new(); readonly List<Gefaehrte> schmiede = new(); Vector3 aus, quer;
        public static Bresche Beginne(Raum r, bool nurSchmiede, Action danach)
        {
            var b = new GameObject("Bresche").AddComponent<Bresche>(); b.transform.SetParent(Spiel.I.hallen.transform, false); b.r = r; b.danach = danach; b.aus = Spiel.I.hallen.ringSeite; b.quer = new Vector3(b.aus.z, 0, b.aus.x); Color leder = new(.36f, .24f, .15f);
            for (int i = 0; i < 5; i++) { var p = Spiel.I.hallen.gitter.Schiebe(r.Mitte + b.aus * (i == 2 ? 2.2f : 3.6f) + b.quer * ((i - 2) * 2.6f), .5f); var g = Gefaehrte.Stelle(i == 2 ? "Tinwen" : "Schmied", p, b.aus, i == 2 ? new Color(.71f, .34f, .16f) : leder); g.Torseite = b.aus; b.schmiede.Add(g); }
            if (nurSchmiede) { b.welle = 3; b.warte = .8f; } return b;
        }
        void Update()
        {
            if (Spiel.I.Pausiert || Kaempe.AlleTot || danach == null) return; using var _kreis = Funk.In(Funk.Kreis.Welt); warte -= Time.deltaTime; seit += Time.deltaTime; da.RemoveAll(g => !g || g.tot || g.friedlich); if (warte > 0) return;
            if (welle < 3) { if (welle == 0 || da.Count <= 1 || seit > 36) Welle(); return; }
            if (da.Count > 0 && seit < 45) return; for (int i = 0; i < 5; i++) schmiede[i].Verkeile(r.Mitte + aus * 8.4f + quer * new[] { -5.2f, -3.9f, 5.4f, 4.1f, -6.6f }[i], aus); var d = danach; danach = null; d();
        }
        void Welle()
        {
            var w = Wellen[welle]; Spiel.I.ui.Hinweis(Rufe[welle]); welle++; seit = 0; warte = 3; Ton.Spiele(welle == 1 ? "Trommel" : "OrkRuf", r.Mitte + aus * 9); Spiel.I.Wackle(.35f); int n = 0; Gegner herrin = null;
            foreach (var id in w)
            {
                int k = n++; Spiel.I.Spaeter(.15f + k * .28f, () =>
                {
                    if (!this || Kaempe.AlleTot) return; var p = Spiel.I.hallen.gitter.Schiebe(r.Mitte + aus * 7.6f + quer * Random.Range(-3f, 3f), .5f); Wirkung.Rauch(p + Vector3.up * .5f, new Color(.42f, .36f, .32f, .55f), 5, .6f, 1.6f); var g = Gegner.Setze(Daten.I.Gegner(id), p, null); if (id == "rednerin") { herrin = g; foreach (var x in da) if (x.d.herrin == "rednerin") x.herrin = g; } else if (g.d.herrin == "rednerin") g.herrin = herrin; g.Wecke(); da.Add(g); Spiel.I.Gegnerzahl++;
                });
            }
        }
    }

    /// Felsen aus der Dunkelheit. Der Kreis steht lange genug, um zu gehen, und trifft auch die Orks.
    public static class Beschuss
    {
        public static void Wurf(Vector3 p, float rad, float warte, float schaden, Wesen von = null, bool brennt = true)
        { if (Funk.Dran) Netz.Neu(Post.Beschuss).V(p).F(rad).F(warte).F(schaden).U(Funk.Nr(von)).J(brennt).Fest(); using var _still = Funk.Still();
            Wirkung.Zeichne(Zeichen.Warnkreis, p, rad, new Color(1f, .34f, .14f), warte); const float Flug = .62f; var her = p + (brennt ? new Vector3(9, 21, 9) : new Vector3(.4f, 15, .3f));
            Spiel.I.Spaeter(Mathf.Max(0, warte - Flug), () => { float s = 0; Spiel.I.Jeden(Flug, dt => { s = Mathf.Min(1, s + dt / Flug); var q = Vector3.Lerp(her, p, s); if (brennt) Wirkung.Glut(q, new Color(1f, .52f, .18f), 3, .18f, 1.0f, .45f, .2f); else Wirkung.Splitter(q, new Color(.24f, .20f, .16f), 3, 1.5f); if (Random.value < .5f) Wirkung.Rauch(q, new Color(.16f, .12f, .10f, .55f), 1, .2f, 1.3f, .8f); }); });
            Spiel.I.Spaeter(warte, () =>
            {
                if (!Spiel.I.InHalle) return; Ton.Spiele(brennt ? "Steinschlag" : "Einsturz", p); Spiel.I.Wackle(.5f); Wirkung.Zeichne(Zeichen.Welle, p, rad * 1.15f, new Color(1f, .5f, .2f) * 1.8f, .45f); Wirkung.Splitter(p + Vector3.up * .2f, new Color(.34f, .32f, .31f, 1), 22, 8); Wirkung.Rauch(p, new Color(.34f, .29f, .26f, .6f), 9, rad * .5f, 2f, 1.3f); if (brennt) { Wirkung.Glut(p + Vector3.up * .3f, new Color(1f, .45f, .14f), 16, rad * .5f, .8f, .8f, 2.4f); Wirkung.Licht(p + Vector3.up, new Color(1f, .55f, .24f), 60, 12, .7f); }
                if (!Netz.Gast) foreach (var g in Gegner.In(p, rad)) if (g != von) g.Treffe(new Schlag { schaden = Spiel.I.spieler.Grundschaden * 2.2f, element = "erde", stoss = (g.transform.position - p).normalized * 10, zustand = .6f }); var sp = Spiel.I.spieler; var z = sp.transform.position - p; z.y = 0; if (z.magnitude < rad + .2f) sp.Treffe(new Schlag { schaden = schaden, element = "erde", von = von, stoss = z.normalized * 9 });
            });
        }
    }
}
