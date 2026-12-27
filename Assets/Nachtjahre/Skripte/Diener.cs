using System.Collections.Generic;
using Unity.Scripting.LifecycleManagement;
using UnityEngine;

namespace Nachtjahre
{
    /// Diener des Helden. Die Form bestimmt, wie sie sich bewegen: Banner und Kristall stehen, die Laterne folgt, Falke und Geist stoßen zu, die Spindel kreist, Spinnen laufen.
    /// Schaden geht immer über Spieler.Triff, damit alle Gaben, Male und Mächte gelten. Feinde greifen Diener nicht an.
    [NoAutoStaticsCleanup] public partial class Diener : MonoBehaviour
    {
        static readonly List<Diener> da = new(); const int Hoechstens = 8;
        Spieler sp; Faehigkeit f; float t, takt, alter, saat, stoss, suche, ganz; bool nochmal; int schlagNr; float singT = 2; Figur figur; int nr, von; Gegner ziel; Vector3 ab; Transform leib, links, rechts, kopf; Spinne spinne; Wildtier tier; bool vogel; Light licht; Color c;
        static Gitter G => Spiel.I.hallen.gitter; float R(string n) => sp.held.Regel(n);

        // ------------------------------------------------------------ Verwaltung
        public static int Nahe(Spieler s, float weit) { int n = 0; for (int i = 0; i < da.Count; i++) if (da[i] && da[i].sp == s && Flach(da[i].transform.position, s.transform.position) < weit) n++; return n; }
        public static void AlleWeg(Spieler s) { for (int i = da.Count - 1; i >= 0; i--) if (!da[i]) da.RemoveAt(i); else if (da[i].sp == s) da[i].Ende(false); }
        public static int Zahl(string id) { int n = 0; for (int i = 0; i < da.Count; i++) if (da[i] && da[i].f.id == id) n++; return n; }
        /// Diener im Umkreis bleiben länger.
        public static void Verlaengere(Spieler s, float t, Vector3 p, float r) { for (int i = 0; i < da.Count; i++) if (da[i] && da[i].sp == s && Flach(da[i].transform.position, p) < r) { da[i].t += t; Wirkung.Glut(da[i].transform.position + Vector3.up, da[i].c, 6, .4f, .5f, .8f, 1.4f); } }
        /// Begleiter einer Gestalt gehen, wenn sie endet. bleiben: sie laufen weiter mit, bis sie genug haben.
        public static void Entlasse(string id, bool bleiben) { for (int i = da.Count - 1; i >= 0; i--) if (da[i] && da[i].f.id == id) { if (bleiben) da[i].t = Mathf.Max(da[i].t, 25); else da[i].Ende(false); } }
        /// Der nächste Helfer an einer Stelle
        public static bool Bei(Spieler s, Vector3 p, float r, out Vector3 ort) { ort = p; float b = r; bool ja = false; for (int i = 0; i < da.Count; i++) if (da[i] && da[i].sp == s) { float w = Flach(da[i].transform.position, p); if (w < b) { b = w; ort = da[i].transform.position; ja = true; } } return ja; }
        /// Alle gehen, mit Dank. Gibt zurück, wie viele es waren.
        public static int AlleGehen(Spieler s) { int n = 0; for (int i = da.Count - 1; i >= 0; i--) if (da[i] && da[i].sp == s && !da[i].tier) { var p = da[i].transform.position; p.y = 0; Pracht.Teile(2, p + Vector3.up, new Color(1f, .94f, .74f), 14, .4f, .4f, 1.6f, Vector3.up * 2.2f, .4f); Wirkung.Band(p + Vector3.up * .3f, p + Vector3.up * 5, .3f, new Color(1f, .94f, .74f) * 1.4f, .8f); da[i].Ende(false); s.Gegangen(p); n++; } return n; }
        static bool Zweibein(string form) => Zweibeinig(form) || form is "nachtgast" or "seemann" or "mannschaft" or "tuer" or "namenlos";
        /// Einer geht an Stelle des Helden. Falsch, wenn keiner da ist.
        public static bool Nimm(Spieler s) { for (int i = 0; i < da.Count; i++) if (da[i] && da[i].sp == s) { Wirkung.Band(da[i].transform.position + Vector3.up * 1.4f, s.Brust, .4f, da[i].c, .4f); da[i].Ende(false); return true; } return false; }
        static float Flach(Vector3 a, Vector3 b) { float x = a.x - b.x, z = a.z - b.z; return Mathf.Sqrt(x * x + z * z); }
        /// Ein neuer Ruf löst die alten Diener derselben Fähigkeit ab.
        public static void Rufe(Spieler sp, Faehigkeit f, Vector3 p, bool zusatz = false, float dauer = 0)
        {
            for (int i = da.Count - 1; i >= 0; i--) if (!da[i]) da.RemoveAt(i); else if (!zusatz && da[i].f.id == f.id) da[i].Ende(false); int n = zusatz ? 1 : Mathf.Min(Hoechstens, f.anzahl + Zusatz(sp, f.form) + Mathf.RoundToInt(sp.held.Regel("zweiterdiener"))); while (da.Count + n > Hoechstens && da.Count > 0) da[0].Ende(false); bool beiMir = f.form is "falke" or "laterne" or "geist" or "spindel" || Wildtier.IstVogel(f.form);
            for (int i = 0; i < n; i++)
            {
                var ort = beiMir ? sp.transform.position : p;  if (n > 1 || beiMir) ort += Quaternion.Euler(0, i * 360f / n + 40, 0) * sp.blick * (beiMir ? 1.4f : f.form == "spinne" ? 1 : 2.2f); ort.y = 0; ort = G.Schiebe(ort, .4f); if (!G.Sicht(sp.transform.position, ort)) ort = G.Schiebe(sp.transform.position, .4f); var o = new GameObject("Diener " + f.form); o.transform.SetParent(Spiel.I.hallen.transform, false); if (Aufgestellt(f.form)) ort = Bettplatz(sp, ort); o.transform.position = ort; var d = o.AddComponent<Diener>(); d.sp = sp; d.f = f; d.nr = i; d.von = n; d.c = f.Farbe; d.saat = Random.value * 6; d.t = (dauer > 0 ? dauer : f.dauer) * (1 + sp.held.Regel("tross") * .83f + sp.held.Regel("docht") + sp.held.Regel("langdiener") + sp.held.Regel("nagelfest") + (f.form is "kissen" or "tuer" ? sp.held.Regel("trugdauer") : 0)); d.takt = .35f + i * .2f; if (sp.held.Regel("falsch") > 0) d.Ueberliefert(sp.held.Regel("falsch")); d.ganz = d.t; d.Bau(); da.Add(d); Leib.An(o, d.leib, null, d.drache);
                Pracht.Wucht(ort, 1.5f, Pracht.Von(f), d.c);
            }
        }
        /// Das Bett steht nie auf dem Helden: sonst reihum die nächste freie Stelle neben ihm.
        static Vector3 Bettplatz(Spieler sp, Vector3 ort)
        {
            var h = sp.transform.position; h.y = 0; if (Flach(ort, h) >= 1.8f) return ort;
            for (int k = 0; k < 8; k++) { var w = G.Schiebe(h + Quaternion.Euler(0, (k + 1) / 2 * 45 * (k % 2 == 0 ? 1 : -1), 0) * sp.blick * 2.1f, .4f); w.y = 0; if (Flach(w, h) >= 1.7f && G.Sicht(h, w)) return w; }
            return ort;
        }
        Transform Teil(string form, Vector3 p, Vector3 dreh, float gross, Color? farbe = null, Transform an = null) => Koerper.Stelle(an ? an : leib, form, p, Quaternion.Euler(dreh), gross, farbe ?? c);
        void Bau()
        {
            leib = new GameObject("Leib").transform; leib.SetParent(transform, false); if (!BauNeu()) switch (f.form)
            {
                case "baumeister": figur = Schatten.Zieh("Wache", leib, c * .8f, false, false, 1.4f); for (int i = 0; i < 4; i++) Koerper.Steige("stein", transform.position + Quaternion.Euler(0, i * 90 + 30, 0) * Vector3.forward * .9f, Quaternion.Euler(-90, i * 70, 0), c, .5f, 1.4f); break;
                case "namenlos": figur = Schatten.Zieh(sp.held.Klasse.figur, leib, c * .8f, false, true, 1.4f); figur.transform.localScale = Vector3.one * 1.12f; break;
                case "kissen":
                    Teil("bett", Vector3.zero, Vector3.zero, 1); Teil("polster", new Vector3(0, .39f, 0), Vector3.zero, 1).localScale = new Vector3(1.12f, .24f, 2.06f); Teil("kissen", new Vector3(0, .58f, .74f), new(-72, 0, 0), 1.05f);
                    links = Teil("polster", new Vector3(0, .50f, -.32f), Vector3.zero, 1, new Color(.34f, .16f, .20f, .99f)); links.localScale = new Vector3(1.26f, .24f, 1.44f); rechts = Teil("polster", new Vector3(0, .60f, .34f), Vector3.zero, 1, new Color(.70f, .64f, .52f, .99f)); rechts.localScale = new Vector3(1.28f, .10f, .24f);
                    transform.rotation = Quaternion.LookRotation(sp.blick); break;
                case "tuer": figur = Schatten.Zieh(sp.held.Klasse.figur, leib, c * .8f, false, true, 1.5f); Koerper.Steige("tuer", transform.position - sp.blick * .4f, Quaternion.LookRotation(sp.blick) * Quaternion.Euler(-90, 0, 0), c, 2.3f, 2.4f); break;
                case "seemann": case "mannschaft": figur = nr % 3 == 1 ? Schatten.Zieh("Klagende", leib, c, false, false, 1.9f) : nr % 3 == 2 ? Schatten.Zieh("Ertrunkener", leib, c, false, true, 1.9f) : Schatten.Zieh("Schemen", leib, c, false, false, 1.9f); break;
                case "nachtgast": figur = Schatten.Zieh("Schemen", leib, c, true, false, 2.0f); if (f.R("gross") > 0) figur.transform.localScale = Vector3.one * 1.75f; break; case "banner": Teil("holz", Vector3.zero, new(-90, 0, 0), 3.1f); Teil("speer", Vector3.up * 3.1f, new(-90, 0, 0), .35f); links = Teil("tuch", new Vector3(.05f, 3, 0), Vector3.zero, 1.25f); break; case "kristall": Teil("kristall", Vector3.up * 1.15f, new(-90, 0, 0), 2.3f); for (int i = 0; i < 4; i++) Teil("kristall", Quaternion.Euler(0, i * 90, 0) * new Vector3(0, .4f, .45f), new(-68, i * 90, 0), 1); break;
                case "laterne": Teil("laterne", Vector3.zero, new(-90, 0, 0), .95f); Teil("kugel", new Vector3(0, -.05f, 0), Vector3.zero, .2f, new Color(1, .9f, .6f)); Wirkung.Flamme(leib, new Vector3(0, -.12f, 0), .45f); break; case "falke": Teil("spindel", Vector3.zero, Vector3.zero, .75f, new Color(.55f, .5f, .8f)); links = Teil("fluegel", new Vector3(-.08f, .04f, .05f), Vector3.zero, .85f); links.localScale = new Vector3(-.85f, .85f, .85f); rechts = Teil("fluegel", new Vector3(.08f, .04f, .05f), Vector3.zero, .85f); break;
                case "geist": Teil("dorn", new Vector3(0, 1.5f, 0), new(90, 0, 0), 1.5f).localScale = new Vector3(3, 3, 1.4f); kopf = Teil("kugel", new Vector3(0, 1.68f, 0), Vector3.zero, .34f, Color.Lerp(c, Color.white, .5f)); rechts = Teil(nr % 3 == 0 ? "nadel" : nr % 3 == 1 ? "laterne" : "stab", new Vector3(.42f, nr % 3 == 2 ? .1f : 1.1f, .3f), new(nr % 3 == 0 ? -20 : -90, 0, 0), nr % 3 == 0 ? 1 : nr % 3 == 1 ? .5f : .65f, new Color(1f, .9f, .6f)); break;
                case "spindel": Teil("spindel", Vector3.zero, new(-90, 0, 0), 1); Teil("klinge", new Vector3(0, .1f, 0), Vector3.zero, .7f); Teil("klinge", new Vector3(0, .1f, 0), new(0, 180, 0), .7f); break; case "spinne": case "grossspinne": spinne = Spinne.Baue(leib, f.form == "spinne" ? .38f : .95f, c); if (f.form == "grossspinne") Teil("stern", new Vector3(0, 1.75f, 0), new(-10, 0, 0), .5f, new Color(.9f, .7f, 1f)); break; default: tier = Wildtier.Gibt(f.form) ? Wildtier.Baue(f.form, leib, f.form switch { "Wolf" => .92f, "Dachs" => 1.7f, "Kraehe" => 1.5f, _ => 1.2f }, f.form == "Wolf" ? null : Color.Lerp(c, Color.white, .3f)) : null; vogel = tier && Wildtier.IstVogel(f.form); if (!tier) Teil("kugel", Vector3.up, Vector3.zero, .5f); break;
            }
            if (f.form is "laterne" or "kristall" or "grossspinne") { licht = gameObject.AddComponent<Light>(); licht.type = LightType.Point; licht.color = c; licht.range = 7; licht.intensity = 16; } if (vogel || f.form is "laterne" or "falke" or "spindel") leib.localPosition = Vector3.up * 1.6f;
        }
        void Ende(bool wirkt) { da.Remove(this); var p = transform.position; p.y = 0; if (wirkt && f.form is "kissen" or "tuer") sp.Zerfallen(f, p); EndeNeu(p); Wirkung.Rauch(p + Vector3.up, new Color(c.r, c.g, c.b, .35f) * .7f, 6, .4f, 1.3f, .9f); if (wirkt) { sp.Einmal(f, p, Mathf.Max(2.4f, f.radius)); } if (tier) { Pracht.Spritze(Pracht.Stoff.Laub, p + Vector3.up * .6f, new Color(.55f, .85f, .32f), .4f, 1); Wildtier.Gib(tier); tier = null; } Destroy(gameObject); }

        // ------------------------------------------------------------ Schritt
        void Update()
        {
            float dt = Time.deltaTime; if (dt <= 0 || Spiel.I.Pausiert) return; if (!sp || sp.tot) { Ende(false); return; } if ((t -= dt) <= 0) { if (R("wiederkehr") > 0 && !nochmal) { nochmal = true; t = ganz * R("wiederkehr"); alter = 0; Wirkung.Rauch(transform.position + Vector3.up, new Color(.07f, .04f, .12f, .7f), 10, .5f, 1.5f, 1); } else { float h = R("abschied"); if (h > 0) { sp.Heile(sp.maxLeben * h, true); Wirkung.Band(transform.position + Vector3.up, sp.Brust, .12f, c * 1.3f, .5f); } if (figur || blech) sp.Gegangen(transform.position); Ende(true); return; } } alter += dt; takt -= dt * ((sp.Gesegnet ? 1 + R("m_dienersegen") : 1) + sp.Werkstatt(f.form, transform.position)); leib.localScale = Vector3.one * Mathf.Min(1, Mathf.Min(alter * 3, t * 3)); if ((suche -= dt) <= 0) { suche = .25f; Ziele(); }
            if (!SchrittNeu(dt)) switch (f.form) { case "banner": if (links) links.localRotation = Quaternion.Euler(0, 12 * Mathf.Sin(alter * 2.3f), 4 * Mathf.Sin(alter * 3.1f)); Puls(); break; case "kristall": leib.localRotation = Quaternion.Euler(0, alter * 14, 0); Puls(); break; case "laterne": Folge(dt); Puls(); break; case "falke": Fliege(dt); break; case "geist": Geiste(dt); break; case "spindel": Tanze(dt); break; case "seemann": Gehe(dt, 5.2f, 1.1f); break; case "kissen": Schlafe(dt); break; case "baumeister": Baue(dt); break; case "namenlos": Gehe(dt, 5.8f, 1.5f); if ((singT -= dt) <= 0 && ziel) { singT = 5; if (sp.Nachgesungen(ziel, f.R("mitsaenger"))) { figur.Tat("Zauber", .8f); stoss = .6f; } } break; case "tuer": Gehe(dt, 6.2f, 1.2f); break; case "mannschaft": Gehe(dt, 6, 1.1f); break; case "nachtgast": Gehe(dt, f.R("gross") > 0 ? 4.2f : 5.2f, 1.1f + (f.R("gross") > 0 ? .7f : 0)); break; case "spinne": case "grossspinne": Krabble(dt); break; default: if (vogel) Fliege(dt); else if (tier) Krabble(dt); else Puls(); break; }
        }
        void Ziele() { if (ziel && !ziel.tot && !ziel.friedlich && Flach(ziel.transform.position, sp.transform.position) < f.reichweite + 3) return; var p = tier || Zweibein(f.form) || f.form is "falke" or "geist" ? sp.transform.position : transform.position; ziel = f.form is "spinne" or "geist" && von > 1 && sp.unterMaus ? sp.unterMaus : (R("m_jagdmal") > 0 ? sp.NaechsterVerfluchter(p, f.reichweite) : null) ?? sp.Naechster(p, f.reichweite, null, true); }
        void Labe() { float z = f.R("labt"); if (z > 0) { sp.Heile(sp.maxLeben * z, true); Wirkung.Band(transform.position + Vector3.up * 1.6f, sp.Brust, .08f, new Color(.7f, 1f, .7f), .35f); } }
        /// Schlag im Umkreis, für alles, was steht oder leuchtet
        void Puls()
        {
            if (takt > 0) return; takt = f.takt; float r = f.radius * (1 + sp.w["flaeche"]); var p = transform.position; p.y = 0; var l = sp.Hol(p, r); bool nah = Flach(p, sp.transform.position) < r; if (nah && sp.leben < sp.maxLeben) Labe(); if (l.Count > 0) { Wirkung.Zeichne(Zeichen.Welle, p, r, c * 1.4f, .5f); Wirkung.Licht(p + Vector3.up * 2, c, 18, r * 1.6f, .35f); if (f.form == "kristall") { Wirkung.Zeichne(Zeichen.Welle, p, r * .6f, Color.white, .35f); Ton.Spiele("Glimmen", p, .5f); } for (int i = 0; i < l.Count; i++) { var g = l[i]; if (f.form == "laterne") Wirkung.Glut(g.Brust, c, 4, .3f, .7f, .4f); else if (f.form == "banner" && i < 5) Wirkung.Zickzack(p + Vector3.up * 3, g.Brust, .12f, c * 1.5f); sp.Triff(g, f, 1, Vector3.zero, .4f); } } sp.Gib(l);
        }
        /// Jedes Mal wird es etwas anders erzählt: stärker, schneller oder ausdauernder.
        void Ueberliefert(float z) { f = f.Kopie(); switch (Random.Range(0, 3)) { case 0: f.schaden *= 1 + 2 * z; break; case 1: f.takt *= 1 - Mathf.Min(.5f, z * 1.3f); break; default: t *= 1 + 2 * z; break; } }
        /// Bleibt stehen und wirft. Die Steine kommen von selbst in die Hand, so steht es im Lied.
        void Baue(float dt)
        {
            stoss -= dt; var p = transform.position; bool da_ = ziel && !ziel.tot; var schau = da_ ? ziel.transform.position - p : sp.blick; schau.y = 0; if (schau.sqrMagnitude > .01f) transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(schau), dt * 6); if (stoss <= 0) figur.Lauf("Bereit"); if (!da_ || takt > 0) return; takt = f.takt; stoss = .7f; figur.Tat("Stoss", .7f); var g = ziel; for (int k = 0; k < 2; k++) Koerper.Falle("stein", p + Quaternion.Euler(0, k * 180 + 90, 0) * transform.forward * 1.3f + Vector3.up * .1f, p + Vector3.up * 1.9f, c, .34f, .26f, 300);
            Spiel.I.Spaeter(.28f, () => { if (!this || !sp || sp.tot || !g || g.tot) return; var o = transform.position; var r = g.transform.position - o; r.y = 0; Geschoss.Wirf(sp, o + Vector3.up * 1.6f + r.normalized * .5f, r.normalized, f, c); Ton.Spiele("Wurfspeer", o, .4f); });
        }
        /// Liegt da und atmet. Wer nahe genug ist, will nachsehen.
        void Schlafe(float dt)
        {
            var p = transform.position; float r = f.radius * (1 + sp.w["flaeche"]), a = 1 + .035f * Mathf.Sin(alter * 2.2f); if (links) links.localScale = new Vector3(1.26f, .24f * (1 + (a - 1) * 5), 1.44f); sp.Lockt(p, r, 2.6f, dt); if (takt > 0) return; takt = f.takt; var l = sp.Hol(p, r); if (l.Count > 0) Pracht.Teile(6, p + Vector3.up * .6f, new Color(.80f, .77f, .70f), 3, .4f, .16f, 1.3f, Vector3.up * 1.1f, .9f); for (int i = 0; i < l.Count; i++) { var g = l[i]; sp.Getaeuscht(g); if (Flach(g.transform.position, p) < 1.9f + g.radius) sp.Triff(g, f, 1, Vector3.zero, .4f); } sp.Gib(l);
        }
        void Folge(float dt) { var soll = sp.transform.position - Quaternion.Euler(0, (nr - (von - 1) / 2f) * 60, 0) * sp.blick * 1.5f; transform.position = Vector3.Lerp(transform.position, soll, dt * 3); leib.localPosition = Vector3.up * (1.7f + .14f * Mathf.Sin(alter * 2.1f + saat)); leib.localRotation = Quaternion.Euler(8 * Mathf.Sin(alter * 1.7f), alter * 25, 0); if (Random.value < dt * 6) Wirkung.Glut(transform.position + Vector3.up * 1.7f, c, 1, .2f, .35f, .9f, .8f); }
        /// Der Falke kreist oben und stößt herab.
        void Fliege(float dt)
        {
            float a = alter * 1.9f + nr * 6.2832f / von; var oben = sp.transform.position + new Vector3(Mathf.Cos(a) * 2.6f, 4 + .3f * Mathf.Sin(alter * 2), Mathf.Sin(a) * 2.6f); var p = leib.position; float schlag = Mathf.Sin(alter * 13) * 34; if (stoss > 0) { stoss -= dt; schlag = -40; if (!ziel || ziel.tot) stoss = 0; else { p = Vector3.MoveTowards(p, ziel.Brust, dt * 24); if (Vector3.Distance(p, ziel.Brust) < .9f + ziel.radius) { stoss = 0; var g = ziel; Pracht.Schnitt(f, g.transform.position, 1.5f, c * 2, .22f, Random.value * 360, 160); Ton.Spiele("Fluegel", p, .5f); sp.Triff(g, f, 1, (g.transform.position - sp.transform.position).normalized * 2, .5f); } } }
            else { p = Vector3.Lerp(p, oben, dt * 4); if (takt <= 0 && ziel) { takt = f.takt; stoss = 1.1f; } }
            var v = p - leib.position; leib.position = p; var am = p; am.y = 0; transform.position = am; leib.position = p; if (v.sqrMagnitude > 1e-6f) leib.rotation = Quaternion.Slerp(leib.rotation, Quaternion.LookRotation(v), dt * 10); if (links) { links.localRotation = Quaternion.Euler(0, 0, -schlag); rechts.localRotation = Quaternion.Euler(0, 0, schlag); }
        }
        void Geiste(float dt)
        {
            float a = nr * 6.2832f / von + alter * .35f; var soll = sp.transform.position + new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)) * 2; if (ziel && !ziel.tot) { var d = ziel.transform.position - transform.position; d.y = 0; soll = ziel.transform.position - d.normalized * (1.1f + ziel.radius); if (d.magnitude < 1.8f + ziel.radius && takt <= 0) { takt = f.takt; stoss = .3f; Wirkung.Band(transform.position + Vector3.up * 1.3f, ziel.Brust, .16f, c * 1.8f, .3f); Wirkung.Glut(ziel.Brust, c, 5, .3f, .5f, .5f); sp.Triff(ziel, f, 1, d.normalized, .4f); if (sp.leben < sp.maxLeben) Labe(); } }
            var weg = soll - transform.position; weg.y = 0; transform.position += Vector3.ClampMagnitude(weg * 3, 8) * dt; var schau = ziel && !ziel.tot ? ziel.transform.position - transform.position : sp.blick; schau.y = 0; if (schau.sqrMagnitude > .01f) transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(schau), dt * 6); stoss -= dt; leib.localPosition = new Vector3(0, .15f + .1f * Mathf.Sin(alter * 1.8f + saat), stoss > 0 ? stoss : 0); if (Random.value < dt * 9) Wirkung.Glut(transform.position + Vector3.up * .4f, c, 1, .3f, .4f, 1, -.2f);
        }
        /// Auf zwei Beinen: hingehen, zuschlagen, sonst beim Helden bleiben.
        void Gehe(float dt, float tempo, float weitarm)
        {
            var p = transform.position; Vector3 v = Vector3.zero; bool traegt = f.R("schuetzt") > 0; stoss -= dt; if (!traegt && ziel && !ziel.tot) { var d = ziel.transform.position - p; d.y = 0; float weit = d.magnitude; ab = d; if (weit > weitarm + ziel.radius) v = G.Sicht(p, ziel.transform.position) ? d / weit : Vector3.zero; else if (takt <= 0) { takt = f.takt; stoss = .55f; Koerpertat(schlagNr++ % 2 == 0 ? "Schnitt" : "Schnitt2", .6f); var g = ziel; Spiel.I.Spaeter(.24f, () => { if (!this || !sp || sp.tot || !g || g.tot) return; Pracht.Schnitt(f, transform.position, weitarm + .6f, c * 1.8f, .24f, transform.eulerAngles.y, 120); if (f.R("gross") > 0) { var l = sp.Hol(g.transform.position, 1.6f); for (int i = 0; i < l.Count; i++) sp.Triff(l[i], f, 1, ab.normalized * 5, .9f); sp.Gib(l); } else sp.Triff(g, f, 1, ab.normalized * 2, .4f); Ton.Spiele("Hieb", g.transform.position, .4f); }); } }
            else { var soll = sp.transform.position - Quaternion.Euler(0, (nr - (von - 1) / 2f) * 50, 0) * sp.blick * 1.7f; var d = soll - p; d.y = 0; ab = sp.blick; float weit = d.magnitude; if (weit > 16) { transform.position = G.Schiebe(soll, .4f); return; } if (weit > .8f) { v = G.Sicht(p, soll) ? d / Mathf.Max(1, weit) : G.Richtung(p); ab = d; } if (traegt && takt <= 0) { takt = f.takt * 2.5f; sp.Traegt_mit(f.R("schuetzt")); Koerpertat("Zauber", .7f); stoss = .6f; Wirkung.Band(p + Vector3.up * 1.3f, sp.Brust, .14f, c * 1.4f, .4f); } }
            for (int i = 0; i < da.Count; i++) { var o = da[i]; if (o == this || !o || !o.figur && !o.blech) continue; var q = p - o.transform.position; q.y = 0; float m = q.magnitude; if (m is < 1 and > .01f) v += q / m * (1 - m); }
            if (stoss > 0) v *= .15f; if (v.sqrMagnitude > .001f) transform.position = G.Bewege(p, Vector3.ClampMagnitude(v, 1) * tempo * dt, .4f); if (ab.sqrMagnitude > .01f) transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(ab), dt * 9); if (stoss <= 0) { Koerperlauf(v.sqrMagnitude > .08f, tempo / 5.2f); } if (!blech && Random.value < dt * 5) Pracht.Teile(3, transform.position + Vector3.up * .3f, f.form == "nachtgast" ? new Color(.05f, .03f, .09f, .55f) : new Color(.62f, .78f, .88f, .35f), 1, .3f, 1.1f, 1, Vector3.up * .2f, .3f);
        }
        void Tanze(float dt)
        {
            float a = alter * 3.4f + nr * 6.2832f / von, w = f.radius * .75f; transform.position = sp.transform.position + new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)) * w; leib.localPosition = Vector3.up * (1 + .15f * Mathf.Sin(alter * 4)); leib.localRotation = Quaternion.Euler(0, alter * 1100, 0); if (takt > 0) return; takt = f.takt; var l = sp.Hol(transform.position, 1.5f * (1 + sp.w["flaeche"])); if (l.Count > 0) { Pracht.Schnitt(f, transform.position, 1.5f, c * 2, .25f, Random.value * 360, 300); for (int i = 0; i < l.Count; i++) { Wirkung.Band(leib.position, l[i].Brust, .06f, c * 1.6f, .3f); sp.Triff(l[i], f, 1, Vector3.zero, .3f); } } sp.Gib(l);
        }
        void Krabble(float dt)
        {
            bool gross = f.form == "grossspinne"; var p = transform.position; Vector3 v = Vector3.zero; float tempo = tier ? f.form == "Wolf" ? 8.6f : 5 : gross ? 6 : 7.5f; bool wacht = f.R("rudelschutz") > 0; stoss -= dt; if (ziel && !ziel.tot && (!wacht || Flach(ziel.transform.position, sp.transform.position) < 3.2f)) { var d = ziel.transform.position - p; d.y = 0; float weit = d.magnitude, reich = (tier ? 1.25f : gross ? 1.6f : .8f) + ziel.radius; ab = d; if (weit > reich) v = d / weit; else if (takt <= 0) { takt = f.takt; if (tier) { tier.Schlag(.45f); stoss = .4f; } else spinne.Biss(.35f); var g = ziel; Spiel.I.Spaeter(tier ? .2f : .15f, () => { if (!this || !sp || sp.tot || !g || g.tot) return; Wirkung.Funken(g.Brust, c * 1.4f, 5, 3); sp.Triff(g, f, 1, ab.normalized * (gross ? 4 : 1), gross ? .7f : .3f); }); } }
            else { var d = sp.transform.position - p; d.y = 0; ab = d; float weit = d.magnitude; if (weit > 15) { transform.position = G.Schiebe(sp.transform.position - sp.blick * 1.5f, .4f); return; } if (weit > 2 + nr * .6f) v = G.Sicht(p, sp.transform.position) ? d / weit : G.Richtung(p); }
            for (int i = 0; i < da.Count; i++) { var o = da[i]; if (o == this || !o || !(o.spinne || o.tier && !o.vogel)) continue; var q = p - o.transform.position; q.y = 0; float m = q.magnitude; if (m is < .9f and > .01f) v += q / m * (.9f - m); } if (stoss > 0 && tier) v *= .2f; if (v.sqrMagnitude > .001f) transform.position = G.Bewege(p, Vector3.ClampMagnitude(v, 1) * tempo * dt, gross ? .5f : .25f); if (ab.sqrMagnitude > .01f) transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(ab), dt * 8);
        }
    }
}
