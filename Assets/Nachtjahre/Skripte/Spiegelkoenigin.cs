using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Die Spiegelkönigin. Zuerst trägt sie den Umriss eines Helden, später sieht man, was darunter ist. Sie kämpft mit dem Element dessen, dessen Gesicht sie trägt.
    /// Acht Kristalle am Rand sind ihre Türen. Wer sie zerschlägt, nimmt ihr den Weg.
    [Unity.Scripting.LifecycleManagement.AutoStaticsCleanup] public class Spiegelkoenigin : Nachtherr
    {
        public static Spiegelkoenigin Da { get; private set; } static readonly Color Glas_ = new(.62f, .82f, 1f); const float Still = 3, Ansage = 1.2f, Dreizeit = 1.8f;
        bool leib, gestalt, erklaertDrei, erklaertStill, erklaertGlas; float stillT, spurT, gesichtT = 20, bester; Kaempe bestes; readonly Dictionary<Kaempe, List<Vector3>> spur = new(); NachtSpiegel Werk => NachtSpiegel.I; protected override string El5 => d.element; protected override string Wellenart => d.element;

        public static new Spiegelkoenigin Stelle(Raum r)
        {
            var w = Baue<Spiegelkoenigin>(r, "Die Spiegelkönigin", "Spiegelkoenigin", "Wer zu ihr kam, brachte ein Gesicht mit.", 9400, 48, 3.6f, 1.1f, 640, 1.6f, "KristallWach", Glas_, new Color(.70f, .84f, 1f)); w.transform.localScale = Vector3.one; w.radius = .95f; Da = w; w.Trage(w.Werk && w.Werk.Gesicht >= 0 ? w.Werk.Gesicht : Netz.Nr); return w;
        }
        protected override void Beginnt() => Dann(3.4f, () => { if (Geht) Spiel.I.ui.Hinweis("Sie hebt die Hand im selben Augenblick wie du"); });
        protected override string Wechsel(int t) { leib = true; gestalt = false; return t == 2 ? "Dein Gesicht fällt ins Wasser. Darunter ist keines" : "Das Wasser hört auf, sich zu bewegen"; }

        // ------------------------------------------------------------ Das Gesicht
        readonly List<Figur> trug = new(); Figur liegt; Transform flach; Material wasser;
        /// Trägt den Umriss dieses Helden, samt Element. Läuft bei jedem.
        public void Trage(int wer)
        {
            var k = Nachtwerk.Wer(wer); if (!k) k = Spiel.I.spieler; if (figur) { figur.kennung = 0; Destroy(figur.gameObject); } TrugEnde(false); foreach (var f in trug) if (f) Destroy(f.transform.parent.gameObject); trug.Clear(); if (flach) Destroy(flach.gameObject); d.element = k.held.Klasse.element; var c = Daten.I.ElementFarbe(d.element); zauber = geschoss = Color.Lerp(c, Color.white, .12f);
            figur = Umriss.Zieh(k, transform, c, 2.2f); figur.transform.localScale = Vector3.one * 1.18f; figur.kennung = nr; figur.Lauf("Bereit"); for (int i = 0; i < 2; i++) { var o = new GameObject("Umriss"); o.transform.SetParent(Spiel.I.hallen.transform, false); var f = Umriss.Zieh(k, o.transform, c, 2.2f); f.transform.localScale = Vector3.one * 1.18f; f.Lauf("Lauern"); f.Sichtbar(false); trug.Add(f); }
            // Das Bild im Wasser: dieselbe Gestalt, flach auf den Grund gelegt, mit dem Kopf zur Kamera
            flach = new GameObject("Bild im Wasser").transform; flach.SetParent(Spiel.I.hallen.transform, false); flach.localScale = new Vector3(1, .012f, 1); liegt = Umriss.Zieh(k, flach, c, 1.5f); liegt.transform.localScale = Vector3.one * 1.18f; liegt.transform.localRotation = Quaternion.LookRotation(Vector3.up, new Vector3(-1, 0, -1).normalized); liegt.Lauf("Lauern"); liegt.Sichtbar(false); if (!wasser) wasser = new Material(Bestand.I.geist) { name = "Bild im Wasser" }; wasser.SetColor("_BaseColor", Color.Lerp(c, Color.white, .25f) * .7f); foreach (var r in liegt.GetComponentsInChildren<Renderer>(true)) { var l = r.sharedMaterials; for (int i = 0; i < l.Length; i++) l[i] = wasser; r.sharedMaterials = l; } liegt.Sammle();
        }
        /// Wer sie zuletzt am stärksten getroffen hat, dessen Gesicht trägt sie als Nächstes.
        protected override float VorTreffer(float m, Schlag s) { if (!Netz.Gast && s.von is Kaempe k && m > bester) { bester = m; bestes = k; } return m; }
        void LateUpdate()
        {
            if (!figur || !spinne) return; bool fort = weg > 0; if (!Netz.Gast) { bool an = leib && !gestalt && !fort; if (spinne.gameObject.activeSelf != an) spinne.gameObject.SetActive(an); } bool zu = !spinne.gameObject.activeSelf && !fort; if (figur.Zu_sehen != zu) figur.Sichtbar(zu);
            if (flach && liegt.Zu_sehen) flach.position = transform.position + Vector3.up * .2f;
        }

        // ------------------------------------------------------------ Kampf
        protected override void Eigen(float dt, int t)
        {
            base.Eigen(dt, t); stillT -= dt; if ((spurT -= dt) <= 0) { spurT = .5f; foreach (var k in Kaempe.Alle) { if (!spur.TryGetValue(k, out var l)) spur[k] = l = new(); l.Add(k.transform.position); if (l.Count > 8) l.RemoveAt(0); } }
            if ((gesichtT -= dt) <= 0 && tatT <= 0) { gesichtT = 20; int n = bestes && !bestes.tot ? Nachtwerk.Nr(bestes) : -1; bester = 0; bestes = null; if (n >= 0 && Werk && n != Werk.Gesicht) { Werk.Sage(NachtSpiegel.Was.Gesicht, n); Spiel.I.ui.Hinweis("Sie sieht einen anderen von euch an und trägt jetzt sein Gesicht"); } }
        }
        protected override void Waehle(Vector3 r, float ab, int t)
        {
            if (!Werk) return; int n; do n = Random.Range(0, 5); while (n == vorher || n == 3 && t < 2 || n == 4 && (t < 3 || Wache() > 2)); vorher = n; pause = d.takt; if (n != 4) Nachsetzen();
            switch (n) { case 1: DurchsGlas(t); break; case 2: Widerhall(t); break; case 3: Drei(); break; case 4: StillesWasser(); break; default: DeinSchlag(t); break; } Verschnaufe(ab, t);
        }
        void Hebe(float vor) { if (leib && !gestalt) spinne.Ducke(vor); else figur.Lauf("Lauern"); }
        void Schlage(string tat, float dauer) { if (leib && !gestalt) spinne.Biss(dauer); else figur.Tat(tat, dauer); }
        /// Sie holt aus, wie der Held ausholt. Neun Meter weit, in seinem Element.
        void DeinSchlag(int t)
        {
            const float Lang = 9; float ab0 = 0; for (int i = 0; i < t; i++)
            {
                float vor = i == 0 ? .8f : .62f; Spiel.I.Spaeter(ab0, () => { if (!Geht) return; Zu(); transform.rotation = Quaternion.LookRotation(blick); Hebe(vor); var r = blick; var m = transform.position; Schneise(m + r * (Lang / 2), r, .95f, Lang / 2, vor, 1.3f, () => { Schlage("Schnitt3", .5f); Ton.Spiele("Zauber_" + d.element, m); Spiel.I.Wackle(.25f); for (float s = .8f; s < Lang; s += .8f) Wirkung.Glut(m + r * s + Vector3.up * .5f, zauber, 3, .35f, 1.1f, .5f, 2); Wirkung.Zeichne(Zeichen.Hieb, m + r, 3.2f, zauber * 2, .3f, Quaternion.LookRotation(r).eulerAngles.y, 120); }); }); ab0 += vor + .28f;
            }
            tatT = ab0 + .4f;
        }
        /// Ein Kristall glüht, dann springt sie heraus. Bricht er vorher, steht sie offen da.
        void DurchsGlas(int t)
        {
            const float Vor = 1.1f, R = 4.4f; var ziel = Reihum().transform.position; var l = Werk.kristalle.Where(k => k.o.arena && k.heil && (k.o.p - transform.position).sqrMagnitude > 16).OrderBy(k => (k.o.p - ziel).sqrMagnitude).Take(3).ToList(); if (l.Count == 0) { DeinSchlag(t); return; }
            var kr = l[Random.Range(0, l.Count)]; tatT = Vor + 1.2f; weg = 1; Wirkung.Rauch(Brust, new Color(.30f, .42f, .56f, .6f), 14, .8f, 2); Ton.Spiele("Schleier", transform.position); Werk.Sage(NachtSpiegel.Was.Glueht, kr.nr, default, NachtSpiegel.Nummer(d.element)); var m = G.Schiebe(kr.o.p + kr.Vorn * 3, .8f); Wirkung.Zeichne(Zeichen.Warnkreis, m, R, Rot, Vor); if (!erklaertGlas) { erklaertGlas = true; Spiel.I.ui.Hinweis("Die Kristalle sind ihre Türen. Man kann sie zerschlagen"); }
            Spiel.I.Spaeter(Vor, () =>
            {
                if (!this || aus) return; weg = 0; if (!kr.heil) { transform.position = heim; Gegner.Scherben(Brust, 20); tatT = 0; Offen(2.4f); pause = .4f; return; } transform.position = m; Zu(); transform.rotation = Quaternion.LookRotation(blick); Schlage("Sprung", .5f); Ton.Spiele("Einschlag_eis", m); Spiel.I.Wackle(.5f); Wirkung.Zeichne(Zeichen.Welle, m, R * 1.1f, zauber * 2, .5f); Gegner.Scherben(m + Vector3.up * .6f, 18); Jeder(() => { var z = Sp.transform.position - m; z.y = 0; if (z.magnitude < R + .2f && !Sp.Unverwundbar) Verletze(1.4f, z.normalized * 9); });
            });
        }
        /// Kreise dort, wo die Helden in den letzten vier Sekunden standen. Wer zurückläuft, läuft hinein.
        void Widerhall(int t)
        {
            tatT = 1.5f; Schlage("Rufen", 1.1f); Ton.Spiele("Zauber_" + d.element, transform.position, .7f); foreach (var (k, l) in spur) { if (!k || k.tot) continue; var orte = new List<Vector3>(); for (int i = l.Count - 1; i >= 0; i--) if (!orte.Exists(o => (o - l[i]).sqrMagnitude < 2.6f)) orte.Add(l[i]); for (int i = 0; i < Mathf.Min(orte.Count, 3 + t); i++) { var p = orte[i]; Spiel.I.Spaeter(i * .16f, () => { if (Geht) Kreis(p, 2, 1, .9f, false); }); } }
        }

        // ------------------------------------------------------------ Drei von dir
        Vector3 Platz(int i, Vector3 m, float w) => G.Schiebe(m + Quaternion.Euler(0, w + i * 120, 0) * Vector3.forward * 5.2f, .6f);
        void Drei()
        {
            var m = Reihum().transform.position; float w = Random.value * 360, rest = leben; int echt = Random.Range(0, 3); bool vorbei = false; gestalt = true; transform.position = Platz(echt, m, w); blick = (m - transform.position).normalized; transform.rotation = Quaternion.LookRotation(blick); tatT = Dreizeit + .9f; figur.Lauf("Lauern"); Ton.Spiele("Schleier", m); Werk.Sage(NachtSpiegel.Was.Drei, echt, m, w); if (!erklaertDrei) { erklaertDrei = true; Spiel.I.ui.Hinweis("Nur eine von ihnen liegt auch im Wasser. Triff sie"); }
            Spiel.I.Jeden(Dreizeit, _ => { if (vorbei || !Geht) return; if (rest - leben < maxLeben * .006f) return; vorbei = true; gestalt = false; Werk.Sage(NachtSpiegel.Was.DreiEnde); tatT = 0; Offen(1.8f); pause = .3f; });
            Spiel.I.Spaeter(Dreizeit - .85f, () => { if (vorbei || !Geht) return; for (int i = 0; i < 3; i++) { var p = Platz(i, m, w); var r = m - p; r.y = 0; r.Normalize(); Wirkung.Zeichne(Zeichen.Warnbahn, p + r * 4.5f, .95f, Rot, .85f, Quaternion.LookRotation(r).eulerAngles.y, 0, 4.5f); } });
            Spiel.I.Spaeter(Dreizeit, () => { if (vorbei || !Geht) return; vorbei = true; var p = transform.position; var r = blick; figur.Tat("Stoss", .4f); Ton.Spiele("Hieb", p); Ton.Spiele("Zauber_" + d.element, p); for (float s = .8f; s < 9; s += .8f) Wirkung.Glut(p + r * s + Vector3.up * .6f, zauber, 3, .35f, 1.1f, .5f, 2); var quer = Vector3.Cross(Vector3.up, r); Jeder(() => { var z = Sp.transform.position - p; z.y = 0; float l = Vector3.Dot(z, r); if (l > -.5f && l < 9.2f && Mathf.Abs(Vector3.Dot(z, quer)) < 1.2f && !Sp.Unverwundbar) Verletze(1.5f, r * 9); }); Spiel.I.Spaeter(.5f, () => { gestalt = false; if (Werk) Werk.Sage(NachtSpiegel.Was.DreiEnde); }); });
        }
        /// Die beiden anderen Umrisse und das Bild im Wasser. Läuft bei jedem.
        public void Truge(int echt, Vector3 m, float w)
        {
            int k = 0; for (int i = 0; i < 3; i++) { if (i == echt) continue; var f = trug[k++]; var o = f.transform.parent; o.position = Platz(i, m, w); var r = m - o.position; r.y = 0; o.rotation = Quaternion.LookRotation(r.sqrMagnitude > .01f ? r : Vector3.back); f.Lauf("Lauern"); f.Sichtbar(true); } liegt.Sichtbar(true); flach.position = Platz(echt, m, w) + Vector3.up * .2f;
        }
        public void TrugEnde(bool zeigt) { foreach (var f in trug) if (f && f.Zu_sehen) { f.Sichtbar(false); if (zeigt) Gegner.Scherben(f.transform.position + Vector3.up, 12); } if (liegt && liegt.Zu_sehen) liegt.Sichtbar(false); }

        // ------------------------------------------------------------ Stilles Wasser
        /// Drei Sekunden lang schneidet jede Welle den, der sie zieht. Es ist das Einzige, bei dem man stehen bleiben muss.
        void StillesWasser()
        {
            tatT = Ansage + Still + .5f; stillT = Ansage + Still; Hebe(Ansage); Ton.Spiele("Kluftsog", heim, .6f); Wirkung.Zeichne(Zeichen.Siegel, heim, 13.4f, Glas_ * 1.3f, Ansage + Still); Wirkung.Zeichne(Zeichen.Schein, heim, 13.4f, Glas_ * .16f, Ansage + Still); Spiel.I.ui.Hinweis(erklaertStill ? "Steh still" : "Steh still. Jede Welle schneidet den, der sie zieht"); erklaertStill = true; var war = new Dictionary<Kaempe, Vector3>(); float t = 0, takt = .5f;
            Spiel.I.Jeden(Ansage + Still, dt =>
            {
                if (!Geht) return; t += dt; if (t < Ansage + .1f) { foreach (var k in Kaempe.Alle) war[k] = k.transform.position; return; } if ((takt -= dt) > 0) return; takt = .5f;
                foreach (var k in Kaempe.Alle.ToArray()) { var p = k.transform.position; bool lief = war.TryGetValue(k, out var v) && (p - v).sqrMagnitude > .2f; war[k] = p; if (!lief || k.tot) continue; Wirkung.Zeichne(Zeichen.Welle, p, 2.4f, zauber * 2, .5f); Wirkung.Zeichne(Zeichen.Hieb, p, 1.8f, Glas_ * 2, .3f, Random.value * 360, 300); Ton.Spiele("Hieb", p, .6f); Fuer(k, () => { if (!Sp.Unverwundbar) Verletze(.5f, Vector3.zero); }); }
            });
            Spiel.I.Spaeter(Ansage + Still, () => { if (Geht) { tatT = 0; Offen(1.4f); } });
        }
        public override bool Botziel(Vector3 p, out Vector3 ort) { ort = p; return stillT > 0 && stillT < Still + .35f; }
        /// Aus den Kristallen kommen ihre Kinder, solange es Kristalle gibt.
        protected override void Hole(int n)
        {
            n = Mathf.Min(n, 6 - Wache()); var l = Werk ? Werk.kristalle.Where(k => k.o.arena && k.heil).ToList() : null; if (l == null || l.Count == 0) return; for (int i = 0; i < n; i++) { var k = l[Random.Range(0, l.Count)]; var p = G.Schiebe(k.o.p + k.Vorn * 2.2f, .5f); Spiel.I.Spaeter(.3f + i * .25f, () => { if (!Geht) return; Wirkung.Rauch(p + Vector3.up * .4f, new Color(.30f, .42f, .56f, .6f), 6, .4f, 1.2f); Setze(Daten.I.Gegner("spiegelspinne"), p, null).Wecke(); }); }
        }

        // ------------------------------------------------------------ Ende
        protected override void Ende()
        {
            leib = true; gestalt = false; stillT = 0; Werk.Sage(NachtSpiegel.Was.DreiEnde); spinne.Ducke(9); Spiel.I.Schau(transform.position, 7); Dann(.8f, () => { Werk.Sage(NachtSpiegel.Was.Matt); Spiel.I.ui.Hinweis("Sie wird matt. Du siehst dich nicht mehr in ihr"); });
            Dann(4.2f, () => Spiel.I.ui.Hinweis("Zuletzt zeigt sie nichts mehr, und das scheint sie zu überraschen")); Dann(7.6f, () => Spiel.I.MutterBesiegt(Beuteort));
        }
        readonly List<Material> stumpf = new(); float mattT = -1;
        /// Der blanke Leib wird stumpf wie Asche. Läuft bei jedem.
        public void Ermatte(bool sofort) { if (mattT >= 0 || !spinne) return; mattT = 0; foreach (var r in spinne.GetComponentsInChildren<MeshRenderer>(true)) { r.SetPropertyBlock(null); for (int i = 0; i < r.sharedMaterials.Length; i++) r.SetPropertyBlock(null, i); var l = r.materials; stumpf.AddRange(l); } var alt = stumpf.Select(m => (m.GetColor("_BaseColor"), m.GetFloat("_Smoothness"), m.GetColor("_EmissionColor"))).ToArray(); void Male(float k) { for (int i = 0; i < stumpf.Count; i++) { var m = stumpf[i]; if (!m) continue; m.SetColor("_BaseColor", Color.Lerp(alt[i].Item1, new Color(.085f, .088f, .095f), k)); m.SetFloat("_Smoothness", Mathf.Lerp(alt[i].Item2, .04f, k)); m.SetFloat("_Metallic", 0); m.SetColor("_EmissionColor", alt[i].Item3 * (1 - k)); } } if (sofort) { Male(1); return; } Spiel.I.Jeden(3.6f, dt => { if (!this) return; mattT += dt / 3.2f; Male(Mathf.SmoothStep(0, 1, Mathf.Clamp01(mattT))); }); }
        protected override void OnDestroy() { base.OnDestroy(); if (Da == this) Da = null; foreach (var f in trug) if (f) Destroy(f.transform.parent.gameObject); if (flach) Destroy(flach.gameObject); foreach (var m in stumpf) if (m) Destroy(m); if (wasser) Destroy(wasser); }
    }
}
