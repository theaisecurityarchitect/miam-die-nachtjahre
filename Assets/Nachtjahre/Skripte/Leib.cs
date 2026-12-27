using System;
using System.Collections.Generic;
using UnityEngine;

namespace Nachtjahre
{
    /// Ein Körper, der weder Held noch Feind ist: Diener, Falle, Wand, Verbündeter. Gerechnet wird er bei dem, der ihn gerufen hat.
    /// Die anderen bekommen einmal gesagt, woraus er gebaut ist, und danach nur noch, wo er steht.
    [Unity.Scripting.LifecycleManagement.AutoStaticsCleanup] public class Leib : MonoBehaviour
    {
        const float Reife = .45f; const int Hoechstens = 90; enum Art : byte { Stueck, Bauteil, Figur, Tier, Spinne, Glutdrache, Licht }
        static readonly List<Leib> eigene = new(); static readonly Dictionary<ushort, Leib> fremde = new(); static ushort naechste;
        [NonSerialized] public ushort nr; Transform traeger; List<Vector2Int> zellen; Gitter gitter; float seit, wachs; bool gemeldet, warDa = true, fern; Vector3 ort; Quaternion lage; byte von; Figur figur; Glutdrache glut; Vector3 ist, soll; Quaternion lageIst, lageSoll; float t = 1; Glutdrache glutQuelle;

        /// Ab jetzt sehen ihn auch die anderen. traeger: der Knoten, der sich bewegt (sonst o selbst). zellen: was er im Gitter sperrt.
        public static Leib An(GameObject o, Transform traeger = null, List<Vector2Int> zellen = null, Glutdrache glut = null)
        {
            var l = o.AddComponent<Leib>(); l.traeger = traeger ? traeger : o.transform; l.zellen = zellen; l.glutQuelle = glut; l.seit = Time.time; if (++naechste >= 6000) naechste = 1; l.nr = (ushort)(Erste + Netz.Nr * 6000 + naechste); l.figur = o.GetComponentInChildren<Figur>(true); if (l.figur) l.figur.kennung = l.nr; eigene.Add(l); return l;
        }
        public const int Erste = 40000;
        public static void NeueHalle() { eigene.Clear(); fremde.Clear(); }
        public static void Unbekannt() { foreach (var l in eigene) l.gemeldet = false; }
        public static ushort Nr(Transform t) { var l = t.GetComponentInParent<Leib>(true); return l && (l.fern || l.gemeldet) ? l.nr : (ushort)0; }
        public static Leib Von(ushort id) => fremde.TryGetValue(id, out var l) && l ? l : null; public static Transform Ort(ushort id) { var l = Von(id); return l ? l.transform : null; }
        public static Figur Gestalt(ushort id) { var l = Von(id); return l ? l.figur : null; }
        public static void Vergiss(byte wer) { foreach (var l in new List<Leib>(fremde.Values)) if (l && l.von == wer) Destroy(l.gameObject); }

        // ------------------------------------------------------------ Senden
        static int reihe;
        public static void Netzschritt()
        {
            reihe++; for (int i = eigene.Count - 1; i >= 0; i--)
            {
                var l = eigene[i]; if (!l) { eigene.RemoveAt(i); continue; } if (Time.time - l.seit < Reife) continue; bool da = l.gameObject.activeInHierarchy; if (!l.gemeldet) { if (!da) continue; l.gemeldet = true; l.warDa = true; l.Merke(); l.Beschreibe(-1); continue; }
                if ((i + reihe) % 2 != 0) continue; var p = l.traeger.position; var q = l.traeger.rotation; if (l.glutQuelle) p = l.glutQuelle.Ort; if (da == l.warDa && (p - l.ort).sqrMagnitude < 1e-4f && Quaternion.Angle(q, l.lage) < 1) continue; bool um = da != l.warDa; l.warDa = da; l.Merke(); var b = Netz.Neu(Post.LeibStand).U(l.nr).J(da).V(p).Q(q); if (um) b.Fest(); else b.Lose();
            }
        }
        void Merke() { ort = glutQuelle ? glutQuelle.Ort : traeger.position; lage = traeger.rotation; }
        /// Wer dazukommt, erfährt auch, was schon steht.
        public static void ZeigeAlle(int wem) { foreach (var l in eigene) if (l && l.gemeldet && l.gameObject.activeInHierarchy) l.Beschreibe(wem); }
        void Beschreibe(int nur)
        {
            var teile = new List<(Art a, Component c)>(); void Geh(Transform k)
            {
                if (!k.gameObject.activeSelf || teile.Count >= Hoechstens) return; if (k.TryGetComponent<Figur>(out var f)) { teile.Add((Art.Figur, f)); return; } if (k.TryGetComponent<Wildtier>(out var w)) { teile.Add((Art.Tier, w)); return; } if (k.TryGetComponent<Spinne>(out var s)) { teile.Add((Art.Spinne, s)); return; } if (k.TryGetComponent<Light>(out var li)) teile.Add((Art.Licht, li));
                if (k.TryGetComponent<MeshRenderer>(out var r) && r.enabled) { if (Koerper.Kennt(r)) teile.Add((Art.Stueck, r)); else if (Array.Exists(Bestand.I.teile, x => x.name == k.name)) teile.Add((Art.Bauteil, r)); } foreach (Transform kind in k) Geh(kind);
            }
            if (glutQuelle) teile.Add((Art.Glutdrache, glutQuelle)); else Geh(transform); if (teile.Count == 0) return;
            var p = Netz.Neu(Post.Leib).U(nr).V(ort).Q(lage).F(transform.lossyScale.x).B(teile.Count); var inv = Matrix4x4.TRS(ort, lage, Vector3.one).inverse; foreach (var (a, c) in teile)
            {
                p.B((int)a); var k = c.transform; if (a != Art.Glutdrache) { var m = inv.MultiplyPoint3x4(k.position); p.F(m.x).F(m.y).F(m.z).Q(Quaternion.Inverse(lage) * k.rotation); } var g = k.lossyScale; if (a is Art.Stueck or Art.Bauteil) p.F(g.x).F(g.y).F(g.z);
                switch (a)
                {
                    case Art.Stueck: p.S(k.name).C(Koerper.FarbeVon((MeshRenderer)c)); break; case Art.Bauteil: p.S(k.name); break; case Art.Licht: { var l = (Light)c; p.C(l.color).F(l.range).F(l.intensity); break; }
                    case Art.Figur: { var f = (Figur)c; p.F(g.y).S(f.Vorlage).S(f.Jetzt).J(f.waffe && f.waffe.activeSelf).C(f.Ton).C(f.Haus).B((f.Schattenhaft ? 1 : 0) | (f.Schwarz ? 2 : 0)).C(f.Schein).F(f.Kraft); break; }
                    case Art.Tier: { var w = (Wildtier)c; p.F(g.y).S(w.Art).J(w.Geistschein.HasValue).C(w.Geistschein ?? Color.white); break; } case Art.Spinne: { var s = (Spinne)c; p.F(s.Gross).C(s.Glut); break; } case Art.Glutdrache: { var d = (Glutdrache)c; p.F(d.Gross).C(d.Farbe); break; }
                }
            }
            p.B(zellen == null ? 0 : Mathf.Min(255, zellen.Count)); if (zellen != null) for (int i = 0; i < Mathf.Min(255, zellen.Count); i++) p.U(zellen[i].x).U(zellen[i].y); Netz.Lege(true, nur);
        }
        void OnDestroy()
        {
            if (fern) { fremde.Remove(nr); if (zellen != null && gitter != null && Spiel.I && Spiel.I.hallen && Spiel.I.hallen.gitter == gitter) foreach (var z in zellen) gitter.Setze(z.x, z.y, true); foreach (var w in GetComponentsInChildren<Wildtier>(true)) if (Spiel.I) Wildtier.Gib(w); if (glut) glut.Geh(); return; }
            eigene.Remove(this); if (gemeldet && Netz.Zuhoerer && Spiel.I && !Spiel.I.Raeumt) Netz.Neu(Post.LeibWeg).U(nr).Fest();
        }

        // ------------------------------------------------------------ Empfangen
        public static void Baue(byte von, Puffer p)
        {
            ushort id = p.U(); if (Von(id)) return; var o = new GameObject("Leib " + id); o.transform.SetParent(Spiel.I.hallen.transform, false); var l = o.AddComponent<Leib>(); l.fern = true; l.nr = id; l.von = von; l.ist = l.soll = p.V(); l.lageIst = l.lageSoll = p.Q(); p.F(); o.transform.SetPositionAndRotation(l.soll, l.lageSoll); l.wachs = .15f; fremde[id] = l; string lauf = null;
            for (int n = p.B(); n > 0; n--)
            {
                var a = (Art)p.B(); Vector3 q = default; var d = Quaternion.identity; if (a != Art.Glutdrache) { q = new Vector3(p.F(), p.F(), p.F()); d = p.Q(); } var g = Vector3.one; if (a is Art.Stueck or Art.Bauteil) g = new Vector3(p.F(), p.F(), p.F()); switch (a)
                {
                    case Art.Stueck: { var form = p.S(); var c = p.C(); if (Koerper.Gibt(form)) Koerper.Stelle(o.transform, form, q, d, 1, c).localScale = g; break; }
                    case Art.Bauteil: { var teil = p.S(); if (!Array.Exists(Bestand.I.teile, x => x.name == teil)) break; var b = Bestand.Stelle(teil, q, 0, o.transform).transform; b.localRotation = d; b.localScale = g; break; }
                    case Art.Licht: { var k = new GameObject("Licht").transform; k.SetParent(o.transform, false); k.localPosition = q; var li = k.gameObject.AddComponent<Light>(); li.type = LightType.Point; li.shadows = LightShadows.None; li.color = p.C(); li.range = p.F(); li.intensity = p.F(); break; }
                    case Art.Figur:
                        {
                            float s = p.F(); var vorlage = p.S(); lauf = p.S(); bool waffe = p.J(); var ton = p.C(); var haus = p.C(); int z = p.B(); var schein = p.C(); float kraft = p.F(); if (!Gestalten.Kennt(vorlage) && !Array.Exists(Bestand.I.figuren, x => x && x.name == vorlage)) break; var f = (z & 1) != 0 ? Schatten.Zieh(vorlage, o.transform, schein, (z & 2) != 0, waffe, kraft) : Kleiderkammer.Zieh(vorlage, o.transform); f.transform.localPosition = q; f.transform.localRotation = d; f.transform.localScale = Vector3.one * s;
                            if ((z & 1) == 0 && haus.a > 0) f.Hausfarbe(haus); if (ton != Color.white) f.Tonung(ton); if (f.waffe) f.waffe.SetActive(waffe); if (!l.figur) l.figur = f; if (lauf != null && Array.IndexOf(f.namen, lauf) >= 0) f.Lauf(lauf); break;
                        }
                    case Art.Tier: { float s = p.F(); var art = p.S(); bool geist = p.J(); var c = p.C(); var w = Wildtier.Baue(art, o.transform, s, geist ? c : null); if (w) { w.transform.localPosition = q; w.transform.localRotation = d; } break; }
                    case Art.Spinne: { float s = p.F(); var c = p.C(); var sp = Spinne.Baue(o.transform, s, c); sp.transform.localPosition = q; break; }
                    case Art.Glutdrache: { float s = p.F(); var c = p.C(); l.glut = Glutdrache.Baue(l.soll, Vector3.forward, s, c); break; }
                }
            }
            int zahl = p.B(); if (zahl == 0) return; l.gitter = Spiel.I.hallen.gitter; l.zellen = new(); for (int i = 0; i < zahl; i++) { var z = new Vector2Int((short)p.U(), (short)p.U()); if (!l.gitter.Frei(z.x, z.y)) continue; l.gitter.Setze(z.x, z.y, false); l.zellen.Add(z); }
        }
        public static void Hoere(Puffer p) { var l = Von(p.U()); if (!l) return; bool da = p.J(); if (l.gameObject.activeSelf != da) { l.gameObject.SetActive(da); if (da && l.figur) l.figur.Lauf("Bereit"); } l.ist = l.transform.position; l.lageIst = l.transform.rotation; l.soll = p.V(); l.lageSoll = p.Q(); l.t = 0; if (l.glut) l.ist = l.glut.Ort; if ((l.soll - l.ist).sqrMagnitude > 40) l.ist = l.soll; }
        void Update()
        {
            if (!fern) return; float dt = Time.deltaTime; if (wachs < 1) { wachs = Mathf.Min(1, wachs + dt * 4); transform.localScale = Vector3.one * wachs; } if (t >= 1) return; t = Mathf.Min(1, t + dt / .13f); var p = Vector3.Lerp(ist, soll, t); if (glut) { glut.Ort = p; return; } transform.SetPositionAndRotation(p, Quaternion.Slerp(lageIst, lageSoll, t));
        }
    }

    public static partial class Funk
    {
        static void VergissLeiber(byte von) => Leib.Vergiss(von);
        static ushort LeibNr(Transform t) => Leib.Nr(t);
        static Transform LeibOrt(ushort id) => Leib.Ort(id);
        static void HoereLeib(byte von, Puffer p) => Leib.Baue(von, p);
        static void HoereLeibStand(byte von, Puffer p) => Leib.Hoere(p);
        static void LeibFort(byte von, ushort id) { var l = Leib.Von(id); if (l) UnityEngine.Object.Destroy(l.gameObject); }
    }
}
