using System.Collections.Generic;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Wachen in Ungwemar: Sie sind da und sichtbar, wissen aber von niemandem, bis sich das Auge über ihnen gefüllt hat. Gerechnet wird das beim Wirt.
    /// Solange posten gesetzt ist, läuft Wachgang statt Denke. NachtUngwemar entscheidet, wann ein Raum es weiß.
    public partial class Gegner
    {
        class Posten { public float fuell, gesagt = -1, sagT, warte, hoert, leiche; public List<Vector3> weg; public Vector3 heim, letzte, blick; public bool geht, stutzt, sucht, kuendig; public Kaempe wen; }
        Posten posten; float laeutT;
        /// Bei den Gästen weiß es nur die Ansage des Wirts.
        [System.NonSerialized] public bool ahnungslosFern; public bool Ahnungslos => posten != null || ahnungslosFern;
        /// Für diese Wache gab es die Erfahrung schon, weil man an ihr vorbeigekommen ist.
        [System.NonSerialized] public bool Bezahlt; public bool HatAuge => figur && d.verhalten != "end"; public int Auge_ = -1;
        public const float Halbwinkel = 38, Sichtgrund = 9.5f; public float Sichtweite => (anfuehrer ? 10.5f : Sichtgrund) * (NachtUngwemar.I is { } w && w.Dunkel(raum) ? .5f : 1);

        void RichteWache()
        {
            if (Spiel.I.Ge.id != "ungwemar" || Netz.Gast || raum == null || d.verhalten == "end") return; wach = true; posten = new Posten { heim = transform.position, blick = blick, geht = figur && d.id != "glockenmagd" && Random.value < .62f, warte = Random.Range(.5f, 3f) };
        }
        /// Ab jetzt wird gekämpft.
        public void Weiss(Vector3? wohin = null) { if (posten == null) return; posten = null; pause = Random.Range(.25f, .8f); if (wohin is { } o) { var z = o - transform.position; z.y = 0; if (z.sqrMagnitude > .01f) blick = z.normalized; } NachtUngwemar.I?.Auge(this, -1); }
        /// Etwas hat sie gestört: ein Treffer, ein Ruf, ein Gast. true: Es war eine Wache, die noch nichts wusste.
        bool Gestoert_() { if (posten == null) return false; if (NachtUngwemar.I is { } w && raum != null) w.Alarm(raum, transform.position); Weiss(); return true; }

        // ------------------------------------------------------------ Treffer
        /// Der erste Treffer von hinten zählt dreifach. Von vorn hätte sie dich gesehen.
        float Hinterruecks(float m, Schlag s)
        {
            if (!Ahnungslos || !s.von) return m; var zu = s.von.transform.position - transform.position; zu.y = 0; if (Vector3.Angle(transform.forward, zu) < 100) return m; Spiel.I.ui.Zahl(Brust + Vector3.up * .9f, "von hinten", new Color(.82f, .70f, 1f), true); return m * 3;
        }
        /// Überlebt sie, kämpft sie sofort. Der Raum weiß es erst einen Augenblick später, und nur, wenn sie dann noch steht.
        void NachWache()
        {
            laeutT = Mathf.Max(0, laeutT - .7f); if (posten == null) return; Weiss(); if (leben <= 0) return; var r = raum; var p = transform.position; Spiel.I.Spaeter(.85f, () => { if (this && !tot && !friedlich && NachtUngwemar.I is { } w && r != null) w.Alarm(r, p); });
        }

        // ------------------------------------------------------------ Wachgang
        void Wachgang(float dt, float ab)
        {
            Zeige(ab < 27 && !Heimlich); var o = posten; var w = NachtUngwemar.I; if (!w) { posten = null; return; } var p = transform.position; tatT -= dt; if (Handlungsunfaehig || fesselT > 0) { transform.position = G.Bewege(p, Rueckstoss(dt), Breite); return; }
            float neu = Wahrnehmen(dt, p, w, out var wen); if (neu > 0) { o.wen = wen; o.letzte = wen ? wen.transform.position : o.letzte; o.fuell += neu * dt; } else o.fuell = Mathf.Max(0, o.fuell - .35f * dt);
            if (o.fuell >= 1) { Spiel.I.ui.Zahl(Brust + Vector3.up * .9f, "!", new Color(1f, .42f, .38f), true); w.Alarm(raum, p); return; }
            o.sagT -= dt; if (o.sagT <= 0 && (Mathf.Abs(o.fuell - o.gesagt) > .04f || o.fuell == 0 && o.gesagt != 0 || o.kuendig)) { o.sagT = .2f; o.gesagt = o.fuell; o.kuendig = false; w.Auge(this, o.fuell); }
            Vector3 v = Vector3.zero; if (spinne) { if (o.fuell > .3f) { var z = o.letzte - p; z.y = 0; if (z.sqrMagnitude > .01f) blick = Vector3.Slerp(blick, z.normalized, dt * 4); } }
            else if (o.fuell >= .35f || o.stutzt && o.fuell > .08f)
            {
                if (!o.stutzt) { o.stutzt = true; o.sucht = false; o.weg = null; Ton.Spiele("WacheHorcht", p, .7f); w.Erklaere(); } var z = o.letzte - p; z.y = 0; float weit = z.magnitude; if (weit > .1f) blick = Vector3.Slerp(blick, z / weit, dt * 5); if (o.fuell >= .6f) o.sucht = true;
                if (o.sucht && weit > 1.3f) { if (G.Bahn(p, o.letzte, .4f)) v = z / weit * 1.7f; else { o.weg ??= G.Weg(p, o.letzte, .4f); v = Folge(o, p) * 1.7f; } }
            }
            else
            {
                if (o.stutzt) { o.stutzt = false; o.weg = null; o.warte = 1.2f; } o.warte -= dt;
                if (o.weg != null) { v = Folge(o, p) * 1.3f; if (o.weg != null && o.weg.Count == 0) { o.weg = null; o.warte = Random.Range(1.4f, 4f); Umblick(o); } }
                else if (o.warte <= 0) { var z = o.heim - p; z.y = 0; if (o.geht && raum != null) o.weg = G.Weg(p, Spiel.I.hallen.FreierOrt(raum, 1.6f), .4f); else if (z.sqrMagnitude > 1.5f) o.weg = G.Weg(p, o.heim, .4f); else { o.warte = Random.Range(2.4f, 5f); Umblick(o); } }
                if (v == Vector3.zero) blick = Vector3.Slerp(blick, o.blick, dt * 2.2f); else { o.blick = v.normalized; blick = Vector3.Slerp(blick, o.blick, dt * 5); }
            }
            v *= TempoFaktor; transform.position = G.Bewege(p, v * dt + Rueckstoss(dt), Breite); transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(blick), dt * 7); if (figur) { if (v.sqrMagnitude > .1f) figur.Lauf("Gehen", v.magnitude / 1.75f); else Ruh(); }
        }
        /// In eine Richtung sehen, in der nicht gleich eine Wand steht.
        void Umblick(Posten o) { var p = transform.position; for (int i = 0; i < 6; i++) { var r = Quaternion.Euler(0, Random.value * 360, 0) * Vector3.forward; o.blick = r; if (G.Sicht(p, p + r * 3.5f)) return; } }
        static Vector3 Folge(Posten o, Vector3 p) { while (o.weg != null && o.weg.Count > 0) { var z = o.weg[0] - p; z.y = 0; if (z.sqrMagnitude < .12f) { o.weg.RemoveAt(0); continue; } return z.normalized; } return Vector3.zero; }

        /// Wie schnell sich das Auge gerade füllt, je Sekunde. 0: Sie merkt nichts.
        float Wahrnehmen(float dt, Vector3 p, NachtUngwemar w, out Kaempe wen)
        {
            wen = null; float best = 0; var o = posten; bool dunkel = w.Dunkel(raum), horcht = false; float weit = Sichtweite;
            foreach (var k in Kaempe.Alle)
            {
                if (k.tot) continue; var z = k.transform.position - p; z.y = 0; float l = z.magnitude; if (l > 12) continue; if (spinne) { if (l < 2.6f && !k.Lautlos && !k.Verborgen && best < 1.6f) { best = 1.6f; wen = k; } continue; }
                if (d.verhalten == "lausch" && l < 5 && !k.Lautlos && G.Sicht(p, k.transform.position)) { horcht = true; if (o.hoert > .8f) { o.letzte = k.transform.position; if (o.fuell < .36f) o.fuell = .36f; } }
                if (k.Verborgen || l > weit || !G.Sicht(p, k.transform.position)) continue; bool beruehrt = l < 1.25f && !k.Lautlos; if (!beruehrt && Vector3.Angle(transform.forward, z) > Halbwinkel) continue;
                float s = 1 / (.7f + .09f * l); if (dunkel) s /= 2.2f; else if (w.ImLaternenlicht(k.transform.position)) s *= 1.3f; if (k.Lautlos) s *= .6f; if (s > best) { best = s; wen = k; }
            }
            o.hoert = horcht ? o.hoert + dt : 0; if (best > 0 || spinne) return best;
            // Wer eine von den Ihren fallen sieht, geht nachsehen
            o.leiche -= dt; if (o.leiche > 0 || o.fuell > .7f) return 0; foreach (var g in Alle) { if (g == this || !g.tot || g.raum != raum) continue; var z = g.transform.position - p; z.y = 0; if (z.magnitude > weit || Vector3.Angle(transform.forward, z) > Halbwinkel || !G.Sicht(p, g.transform.position)) continue; o.letzte = g.transform.position; o.fuell = Mathf.Max(o.fuell, .72f); o.leiche = 9; break; } return 0;
        }

        // ------------------------------------------------------------ Die Glockenmagd
        /// Läuft zur Glocke und läutet. true mit v = 0: Sie steht davor und zieht.
        bool Laeutet(float dt, Vector3 p, out Vector3 v)
        {
            v = Vector3.zero; var w = NachtUngwemar.I; var g = w ? w.Glocke(raum) : null; if (g == null || g.gelaeutet) return false; var z = g.p - p; z.y = 0; float weit = z.magnitude;
            if (weit < 2.7f || weit < 3.6f && feuerweg is { Count: 0 }) { blick = z / Mathf.Max(.01f, weit); if (laeutT <= 0) { figur.Tat("Rufen", 1.7f); w.Laeutet(g); } laeutT += dt; if (laeutT >= 1.6f) { laeutT = 0; w.Laeute(g); } return true; }
            laeutT = 0; if (G.Bahn(p, g.p - z / weit * 1.6f, .35f)) { v = z / weit; return true; } feuerT -= dt; if (feuerweg == null || feuerweg.Count == 0 || feuerT <= 0) { feuerT = 1.5f; feuerweg = G.Weg(p, G.Schiebe(g.p - z / weit * 1.5f, .4f), .35f); }
            while (feuerweg != null && feuerweg.Count > 0) { var q = feuerweg[0] - p; q.y = 0; if (q.sqrMagnitude < .16f) { feuerweg.RemoveAt(0); continue; } v = q.normalized; return true; } return false;
        }
    }

    /// Was eine Wache sieht, als Fächer auf dem Boden. Wände schneiden ihn ab.
    public class Sichtkegel : MonoBehaviour
    {
        const int Strahlen = 18; Gegner g; Mesh m; MeshRenderer r; MaterialPropertyBlock b; readonly Vector3[] v = new Vector3[Strahlen + 2]; readonly Vector2[] uv = new Vector2[Strahlen + 2]; float takt, zeigt, weite; public float fuell; static readonly int Farbe = Shader.PropertyToID("_Farbe"), Art = Shader.PropertyToID("_Art"), Lauf = Shader.PropertyToID("_Lauf"), Deckung = Shader.PropertyToID("_Deckung");
        public static Sichtkegel An(Gegner g)
        {
            var o = new GameObject("Sichtkegel"); o.transform.SetParent(Spiel.I.hallen.transform, false); var s = o.AddComponent<Sichtkegel>(); s.g = g; s.m = new Mesh { name = "Sichtkegel" }; s.m.MarkDynamic(); var d = new int[Strahlen * 3]; for (int i = 0; i < Strahlen; i++) { d[i * 3] = 0; d[i * 3 + 1] = i + 1; d[i * 3 + 2] = i + 2; } s.m.vertices = s.v; s.m.triangles = d; s.m.bounds = new Bounds(Vector3.zero, new Vector3(24, 1, 24));
            o.AddComponent<MeshFilter>().sharedMesh = s.m; s.r = o.AddComponent<MeshRenderer>(); s.r.sharedMaterial = Bestand.I.leuchten; s.r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; s.r.receiveShadows = false; s.b = new MaterialPropertyBlock(); s.takt = Random.value * .08f; s.r.enabled = false; return s;
        }
        /// weit: wie weit sie gerade sieht. an: Der Held ist nah genug, dass es ihn angeht.
        public void Zeige(float dt, float weit, bool an)
        {
            zeigt = Mathf.MoveTowards(zeigt, an ? 1 : 0, dt * 3); bool da = zeigt > 0 && g; if (r.enabled != da) r.enabled = da; if (!da) return; weite = weite <= 0 ? weit : Mathf.MoveTowards(weite, weit, dt * 6); var t = g.transform; transform.SetPositionAndRotation(new Vector3(t.position.x, .07f, t.position.z), Quaternion.Euler(0, t.eulerAngles.y, 0));
            var f = Color.Lerp(new Color(.60f, .52f, 1f) * .55f, new Color(1f, .20f, .14f) * 1.25f, Mathf.SmoothStep(0, 1, fuell)); f.a = zeigt; b.SetColor(Farbe, f); b.SetFloat(Art, 0); b.SetFloat(Lauf, 0); b.SetFloat(Deckung, 1); r.SetPropertyBlock(b);
            takt -= dt; if (takt > 0) return; takt = .08f; var G = Spiel.I.hallen.gitter; var p = transform.position; float w0 = t.eulerAngles.y; v[0] = Vector3.zero; uv[0] = new Vector2(.5f, .56f);
            for (int i = 0; i <= Strahlen; i++) { float w = Mathf.Lerp(-Gegner.Halbwinkel, Gegner.Halbwinkel, i / (float)Strahlen); var d = Quaternion.Euler(0, w0 + w, 0) * Vector3.forward; float s = .4f; while (s < weite && G.Frei(p + d * s)) s += .4f; s = Mathf.Min(s, weite); v[i + 1] = Quaternion.Euler(0, w, 0) * Vector3.forward * s; uv[i + 1] = new Vector2(.5f, .5f + .5f * Mathf.Lerp(.12f, .58f, s / weite)); }
            m.vertices = v; m.uv = uv;
        }
        void OnDestroy() { if (m) Destroy(m); }
    }
}
