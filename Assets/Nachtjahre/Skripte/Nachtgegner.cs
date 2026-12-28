using System.Collections.Generic;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Die aus den Gärten: Sie laufen zum Feuer, weben Dunkelheit, reiten und klopfen höflich.
    public partial class Gegner
    {
        public bool Sichtbar => sichtbar; bool Nachtvolk => Nachtwerk.Ort(d.gebiet); Figur reiter; float webT = 4, feuerT, bissT; List<Vector3> feuerweg; readonly List<int> gewebt = new();
        void RichteNacht()
        {
            if (d.id != "netzreiter" || !spinne) return; Transform leib = null; foreach (var t in spinne.GetComponentsInChildren<Transform>()) if (t.name == "Leib") leib = t; if (!leib) return;
            var o = new GameObject("Reiter"); o.transform.SetParent(transform, false); o.transform.localScale = Vector3.one * (d.groesse * (elite != null ? 1.3f : 1) / .8f); // bei .8 passt der Sattel zu einem Reiter in Größe 1
            reiter = Kleiderkammer.Zieh("Nachtreiter", o.transform, elite == null); var s = o.AddComponent<Sitz>(); s.figur = reiter; s.leib = leib; o.transform.SetParent(leib, true);
        }
        /// Wer reitet, sitzt auch dann noch, wenn er zwischendurch nicht zu sehen war. Das Becken wird in den Sattel gesetzt, nicht die Füße auf eine Höhe.
        [DefaultExecutionOrder(50)] class Sitz : MonoBehaviour
        {
            public Figur figur; public Transform leib; Transform becken;
            void OnEnable() { if (figur) figur.Lauf("Reiten"); } void Start() { figur.Lauf("Reiten"); becken = figur.animator.GetBoneTransform(HumanBodyBones.Hips); }
            void LateUpdate() { if (becken && leib && figur && figur.transform.parent == transform) transform.position += leib.TransformPoint(new Vector3(0, .69f, -.06f)) - becken.position; }
        }

        /// Fällt der Reiter, kämpft die Spinne weiter.
        void Falle()
        {
            if (!reiter) return; var f = reiter; reiter = null; f.transform.SetParent(Spiel.I.hallen.transform, true); var p = transform.position + transform.right * .9f; f.transform.SetPositionAndRotation(new Vector3(p.x, 0, p.z), transform.rotation); f.Tat("Tod", 1.1f); Destroy(f.gameObject, 4); spinne.gameObject.SetActive(false); wegsein = .2f; if (fern || Netz.Gast) return; using var _ = Funk.In(Funk.Kreis.Welt); var g = Setze(Daten.I.Gegner("reitspinne"), transform.position, raum); g.transform.rotation = transform.rotation; g.blick = blick; g.Wecke(); Spiel.I.Gegnerzahl++;
        }

        /// Dochtspinnen wollen das Feuer. Den Helden beißen sie nur, wenn er im Weg steht.
        bool ZumFeuer(float dt, Vector3 p, Vector3 r, float ab, float reich, bool sicht, out Vector3 v)
        {
            v = Vector3.zero; var w = NachtNandemar.I; var f = w ? w.Ziel(p, 30) : null; if (f == null) { feuerweg = null; return false; } var z = f.p - p; z.y = 0; float weit = z.magnitude; if (sicht && ab <= reich && pause <= 0) { blick = r; Hieb(r); return true; }
            if (weit < (f.s ? 1.9f : 1.35f)) { blick = z / Mathf.Max(.01f, weit); feuerweg = null; bissT -= dt; if (bissT <= 0) { bissT = Random.Range(.7f, 1.1f); spinne.Biss(.45f); Wirkung.Rauch(f.p + Vector3.up * .9f, new Color(.08f, .07f, .12f, .7f), 2, .4f, 1.1f, 1.2f); } return true; }
            if (G.Bahn(p, f.p - z / weit * 1.6f, .35f)) { v = z / weit; return true; } feuerT -= dt; if (feuerweg == null || feuerweg.Count == 0 || feuerT <= 0) { feuerT = 2.5f; feuerweg = G.Weg(p, G.Schiebe(f.p - z / weit * 1.8f, .4f), .35f); } while (feuerweg != null && feuerweg.Count > 0) { var q = feuerweg[0] - p; q.y = 0; if (q.sqrMagnitude < .16f) { feuerweg.RemoveAt(0); continue; } v = q.normalized; return true; } return false;
        }
        /// Webt eine Zone ohne Licht: zuerst über das nächste Feuer, sonst dorthin, wo jemand steht.
        bool Webt(float dt, float ab, bool sicht)
        {
            webT -= dt; var w = Nachtwerk.I; if (!w || webT > 0 || w.Zonenzahl >= 3) return false; var p = transform.position; Vector3 ziel; var n = w as NachtNandemar; if (n && n.Ziel(p, 16) is { } f && f.s) ziel = f.p; else if (sicht && ab < 12) ziel = Sp.transform.position; else return false;
            webT = Random.Range(12f, 15f) * (elite != null ? .7f : 1); tatT = 1.2f; blick = (ziel - p).normalized; figur.Tat("Rufen", 1.1f); Ton.Spiele("Fadenton", p, .7f); Wirkung.Zeichne(Zeichen.Siegel, p, 1.8f, Farbe * 1.5f, 1); var quer = Quaternion.Euler(0, Random.value * 360, 0) * Vector3.forward; Wirkung.Zeichne(Zeichen.Warnkreis, ziel - quer * 2.5f, Nachtwerk.Zonenradius, Farbe, 1); Spiel.I.Spaeter(1, () => { if (Kann && w) gewebt.Add(w.Webe(ziel - quer * 2.5f, quer)); }); return true;
        }
        void ReissAlles() { if (gewebt.Count == 0 || !Nachtwerk.I) return; using var _ = Funk.In(Funk.Kreis.Welt); foreach (int n in gewebt) Nachtwerk.I.Zerreisse(n); gewebt.Clear(); }
        /// Der Nachtschütze zielt auf das, was leuchtet.
        float Fernsicht => d.id != "nachtschuetze" || !Nachtwerk.I ? d.reichweite : Nachtwerk.I.ImDunkel(Sp.transform.position) ? 4 : Spiel.I.ImSchreinlicht(Sp.transform.position) ? d.reichweite + 3 : d.reichweite;
        /// Wer in dieser Nacht einmal geöffnet hat, kennt das Klopfen und hört es früher.
        float Schattenwarnung => d.id == "tuerklopfer" && Spiel.I.held.Tat("klopfen_auf") ? 1 : .65f;
    }
}
