using System.Collections.Generic;
using Unity.Scripting.LifecycleManagement;
using UnityEngine;
using UnityEngine.Rendering;

namespace Nachtjahre
{
    /// Hängt an einer Figur und tauscht ihre Teile: Grundkleid, Rüstung, Haar, Waffe. Ein gemeinsamer Stoff, Töne je Stück über PropertyBlock.
    [NoAutoStaticsCleanup]
    public class Garderobe : MonoBehaviour
    {
        class Teil { public string ist = ""; public Renderer r; public bool weht, eigen; }
        struct Wahl { public string form; public int pracht; public Color schein; }
        static readonly string[] Plaetze = { "ruestung", "helm", "schultern", "handschuhe", "guertel", "stiefel", "umhang", "waffe" }, Namen = { "Rüstung", "Helm", "Schultern", "Handschuhe", "Gürtel", "Stiefel", "Umhang", "Waffe" };
        const int Ruestung = 0, Helm = 1, Schultern = 2, Handschuhe = 3, Stiefel = 5, Umhang = 6, Waffe = 7;
        // Töne je Pracht, wie in Kunst/blender/ruestung_schau.py (linear)
        static readonly Vector4[] Metall = { new(.34f, .35f, .38f), new(.62f, .66f, .72f), new(.80f, .84f, .90f), new(.46f, .52f, .66f) }, Zier = { new(.30f, .24f, .18f), new(.62f, .47f, .27f), new(1, .70f, .28f), new(1, .78f, .38f) }, Feder = { new(.30f, .25f, .20f), new(.55f, .51f, .46f), new(.76f, .76f, .74f), new(.72f, .78f, .92f) };
        static readonly float[] Glanz = { .72f, .92f, 1, 1 }, Glut = { 0, .5f, .9f, 1.6f };
        static readonly int IHaus = Shader.PropertyToID("_Haus"), IZweit = Shader.PropertyToID("_Zweit"), ILeder = Shader.PropertyToID("_Leder"), IMetall = Shader.PropertyToID("_Metall"), IZier = Shader.PropertyToID("_Zier"), IFeder = Shader.PropertyToID("_Feder"), ISchein = Shader.PropertyToID("_Schein"), IGlut = Shader.PropertyToID("_Glut"), IPuls = Shader.PropertyToID("_Puls"), IGlanz = Shader.PropertyToID("_Glanz"), IZug = Shader.PropertyToID("_Zug");

        Figur figur; Kleiderverzeichnis.Klasse klasse; Dictionary<string, Transform> knochen; readonly Dictionary<string, Teil> teile = new(); readonly Wahl[] wahl = new Wahl[8]; MaterialPropertyBlock mpb; Transform halter;
        bool neu; Vector4 haus; Vector3 ort, zug, gesetzt; readonly List<(Transform t, Vector3 p, Color c)> funken = new(); float funkeT;

        public static Garderobe Von(Figur f)
        {
            if (!f) return null; if (f.TryGetComponent<Garderobe>(out var g)) return g; var v = Kleiderverzeichnis.I; var k = v ? v.K(f.form) : null; if (k == null) return null;
            g = f.gameObject.AddComponent<Garderobe>(); g.figur = f; g.klasse = k; g.Anfang(); return g;
        }
        void Anfang()
        {
            mpb = new MaterialPropertyBlock(); knochen = new(); foreach (var t in GetComponentsInChildren<Transform>(true)) knochen.TryAdd(t.name, t);
            if (figur.waffe && Kleiderverzeichnis.I.F(klasse.waffe)?.haltung == "schwebt") { schwebt = figur.waffe.transform; platzS = schwebt.localPosition; drehS = schwebt.localRotation; huefte = K("pelvis"); hoheS = transform.InverseTransformPoint(huefte.position).y; }
            foreach (var r in GetComponentsInChildren<SkinnedMeshRenderer>(true)) { if (r.name is "Haut" or "Haar" or "Augen") teile[r.name] = new Teil { r = r }; else if (r.name == "Kleidung") r.gameObject.SetActive(false); }
            halter = new GameObject("Kleider").transform; halter.SetParent(transform, false); figur.OhneKleidung(); ort = transform.position; haus = figur.Haustuch;
        }

        public void Ziehe(Held h)
        {
            if (!figur.Gefaerbt) figur.Hausfarbe(Daten.Farbe(h.Haus.farbe));
            for (int i = 0; i < 8; i++)
            {
                var s = h.An(Namen[i]); if (s == null) { wahl[i] = default; continue; }
                wahl[i] = new Wahl { form = string.IsNullOrEmpty(s.aussehen) ? i == Umhang ? klasse.umhang : klasse.stil : s.aussehen, pracht = s.Pracht, schein = Kleider.Leuchtfarbe(s) };
            }
            Anlegen();
        }
        public void Zeige(int pracht, Color schein)
        {
            for (int i = 0; i < 8; i++) wahl[i] = pracht <= 0 ? default : new Wahl { form = i == Umhang ? klasse.umhang : klasse.stil, pracht = Mathf.Min(pracht, 4), schein = schein }; Anlegen();
        }

        /// Licht der Klasse, solange kein Fund ein anderes vorgibt
        Color Eigen => klasse.schein is { Length: 3 } s ? new Color(s[0], s[1], s[2]).gamma : Color.white;
        void Anlegen()
        {
            neu = false; funken.Clear(); string k = klasse.koerper + "_"; var leer = new Wahl { pracht = 1 };
            bool bloss = klasse.arme && wahl[Ruestung].form == null; Haenge("leib", bloss ? klasse.name + "_leib" : k + "leib", leer); Haenge("kleid", wahl[Ruestung].form == null ? klasse.name + "_kleid" : null, leer); Haenge("schuh", wahl[Stiefel].form == null ? k + "schuh" : null, leer);
            for (int i = 0; i < Waffe; i++) Haenge(Plaetze[i], wahl[i].form == null ? null : $"{k}{Plaetze[i]}_{wahl[i].form}_{wahl[i].pracht}", wahl[i]);
            if (klasse.beiwerk)
            {   // Zeichen der Klasse: über dem Grundkleid anders geschnitten als über der Rüstung
                var z = new Wahl { pracht = Mathf.Max(2, wahl[Ruestung].pracht), schein = Eigen }; bool frei = !(wahl[Helm].form is "platte" or "leder");
                Haenge("beiwerk", klasse.name + (wahl[Ruestung].form == null ? "_beiwerk" : "_beiwerk_voll"), z); Haenge("schulter", klasse.schulter && wahl[Schultern].form == null ? klasse.name + "_schulter" : null, z); Haenge("kopf", klasse.kopf && frei ? klasse.name + "_kopf" : null, z);
            }
            Haenge("Haut", (klasse.gesicht ? klasse.name + "_" : k) + (bloss ? "haut_arme" : "haut") + (wahl[Handschuhe].form is "platte" or "leder" ? "_ohne" : bloss ? "" : "_voll"), leer); if (klasse.gesicht && teile.ContainsKey("Augen")) Haenge("Augen", klasse.name + "_augen", leer);
            Haenge("Haar", $"{klasse.name}_haar_{(wahl[Umhang].form == null ? "offen" : "umhang")}{(wahl[Helm].form is "platte" or "leder" ? "_helm" : "")}", leer);
            Bewaffne(); if (neu) figur.Sammle();
        }
        void Bewaffne()
        {
            var v = Kleiderverzeichnis.I; var w = wahl[Waffe]; if (w.pracht == 0) w = new Wahl { pracht = 1, schein = Eigen }; if (w.form == null || v.F(w.form)?.haltung != v.F(klasse.waffe)?.haltung) w.form = klasse.waffe; // nur Waffen, die in diese Hand passen
            var f = v.F(w.form); bool haende = f.haltung == "haende"; Haenge("waffe", haende ? $"{klasse.koerper}_waffe_{w.form}_{w.pracht}" : null, w);
            if (!haende && figur.waffe) Tausche("hand", figur.waffe, $"waffe_{w.form}_{w.pracht}", w);
            Haenge("koecher", f.beigabe == "koecher" ? $"{klasse.koerper}_waffe_koecher_{w.pracht}" : null, w); if (f.beigabe == "schild" && knochen.TryGetValue("schild", out var sch)) Tausche("schild", sch.gameObject, $"waffe_schild_{w.pracht}", w);
            if (knochen.TryGetValue("zweite", out var zw))
            {   // die zweite Klinge fehlt, solange ein älterer Fund mit nur einer getragen wird
                bool paar = f.beigabe == "paar"; if (zw.gameObject.activeSelf != paar) { zw.gameObject.SetActive(paar); neu = true; } if (paar) Tausche("zweite", zw.gameObject, $"waffe_{w.form}_{w.pracht}", w);
            }
        }

        /// Teil am Skelett anbringen oder (name = null) abnehmen
        void Haenge(string platz, string name, Wahl w)
        {
            if (!teile.TryGetValue(platz, out var t)) { if (name == null) return; teile[platz] = t = new Teil { eigen = true }; }
            var r = (SkinnedMeshRenderer)t.r;
            if (name == null) { if (t.ist != "" && r) { r.sharedMesh = null; r.gameObject.SetActive(false); neu = true; } t.ist = ""; return; }
            if (t.ist != name)
            {
                var s = Resources.Load<Kleidstueck>("Ruestung/" + name); if (!s) { Debug.LogWarning("Kleidstück fehlt: " + name); return; }
                if (!r)
                {
                    var g = new GameObject(platz) { layer = gameObject.layer }; g.transform.SetParent(halter, false); t.r = r = g.AddComponent<SkinnedMeshRenderer>(); r.sharedMaterial = Kleiderverzeichnis.I.stoff;
                    r.quality = SkinQuality.Bone4; r.skinnedMotionVectors = false; r.updateWhenOffscreen = false; r.shadowCastingMode = platz is "handschuhe" or "guertel" or "waffe" ? ShadowCastingMode.Off : ShadowCastingMode.On;
                }
                var b = new Transform[s.knochen.Length]; for (int i = 0; i < b.Length; i++) if (!knochen.TryGetValue(s.knochen[i], out b[i])) { Debug.LogWarning($"Knochen fehlt: {s.knochen[i]} ({name})"); b[i] = transform; }
                r.sharedMesh = s.netz; r.bones = b; r.rootBone = knochen.TryGetValue(s.wurzel, out var wu) ? wu : transform; r.localBounds = s.grenzen; r.gameObject.SetActive(true); t.ist = name; t.weht = s.weht; neu = true;
            }
            if (t.eigen) { r.gameObject.layer = gameObject.layer; Toene(t, w); if (w.pracht == 4 && platz is not ("beiwerk" or "schulter" or "kopf")) funken.Add((platz is "helm" ? K("Head") : platz is "handschuhe" ? K("lowerarm_l") : platz is "stiefel" ? K("calf_r") : platz is "guertel" ? K("pelvis") : platz is "schultern" ? K("upperarm_r") : platz is "waffe" ? K("hand_r") : K("spine_02"), Vector3.zero, w.schein)); }
        }
        Transform K(string n) => knochen.TryGetValue(n, out var t) ? t : transform;
        /// Netz einer Waffe in der Hand tauschen; Achsen und Griff sind dieselben
        void Tausche(string platz, GameObject was, string name, Wahl w)
        {
            if (!teile.TryGetValue(platz, out var t)) { var mf = was.GetComponentInChildren<MeshFilter>(true); if (!mf) return; teile[platz] = t = new Teil { r = mf.GetComponent<MeshRenderer>() }; }
            if (!t.r) { teile.Remove(platz); return; }
            if (t.ist != name) { var s = Resources.Load<Kleidstueck>("Ruestung/" + name); if (!s) { Debug.LogWarning("Waffe fehlt: " + name); return; } t.r.GetComponent<MeshFilter>().sharedMesh = s.netz; t.r.sharedMaterial = Kleiderverzeichnis.I.stoff; t.ist = name; t.weht = s.weht; neu = true; }
            Toene(t, w); if (w.pracht == 4) funken.Add((t.r.transform, t.r.localBounds.center + t.r.localBounds.extents.z * .8f * Vector3.forward, w.schein));
        }
        void Toene(Teil t, Wahl w)
        {
            int p = Mathf.Clamp(w.pracht, 1, 4) - 1; Vector4 V(float[] f) => new(f[0], f[1], f[2], 1); var c = w.schein.linear; float m = Mathf.Max(c.maxColorComponent, .01f), g = (c.r + c.g + c.b) / 3; Color s = new(Mathf.Max(0, c.r - g * .35f), Mathf.Max(0, c.g - g * .35f), Mathf.Max(0, c.b - g * .35f)); s *= 1 / Mathf.Max(s.maxColorComponent, m * .2f); // satter, volle Helle
            t.r.GetPropertyBlock(mpb); mpb.SetVector(IHaus, haus); mpb.SetVector(IZweit, V(klasse.zweit)); mpb.SetVector(ILeder, V(klasse.leder)); mpb.SetVector(IMetall, Metall[p]); mpb.SetVector(IZier, Zier[p]); mpb.SetVector(IFeder, Feder[p]); mpb.SetVector(ISchein, new Vector4(s.r, s.g, s.b, 1)); mpb.SetFloat(IGlut, Glut[p]); mpb.SetFloat(IPuls, p == 3 ? 1 : 0); mpb.SetFloat(IGlanz, Glanz[p]); mpb.SetVector(IZug, gesetzt); t.r.SetPropertyBlock(mpb);
        }
        /// Ruft Figur, wenn sich die Hausfarbe ändert
        public void Faerbe()
        {
            haus = figur.Haustuch; foreach (var t in teile.Values) if (t.r && (t.eigen || t.r is MeshRenderer) && t.ist != "") { t.r.GetPropertyBlock(mpb); mpb.SetVector(IHaus, haus); t.r.SetPropertyBlock(mpb); }
        }

        Transform schwebt, huefte; Vector3 platzS, nach; Quaternion drehS; float hoheS;
        /// Was schwebt, folgt mit etwas Verzug, hebt und senkt sich und sinkt mit der Hüfte, wenn der Held kniet oder fällt
        void Schwebe(Vector3 p, float dt)
        {
            float t = Time.time; if (nach == Vector3.zero || (nach - p).sqrMagnitude > 2.2f) nach = p; nach = Vector3.Lerp(nach, p, 1 - Mathf.Exp(-dt * 20)); var o = platzS; float h = transform.InverseTransformPoint(huefte.position).y - hoheS;
            o.y = Mathf.Max(.45f, o.y + h) + Mathf.Sin(t * 1.7f) * .022f; o += transform.InverseTransformVector(nach - p); schwebt.localPosition = o; schwebt.localRotation = drehS * Quaternion.Euler(Mathf.Sin(t * 1.1f) * 2.5f, 0, Mathf.Sin(t * .8f + 1) * 3);
        }

        void LateUpdate()
        {
            float dt = Time.deltaTime; if (dt <= 0) return; var p = transform.position; var v = (p - ort) / dt; ort = p; if (v.sqrMagnitude > 900) v = Vector3.zero; // Sprung an einen anderen Ort
            var l = transform.InverseTransformDirection(v) * -.045f; l.z = Mathf.Clamp(l.z, -.34f, .04f); l.x = Mathf.Clamp(l.x, -.12f, .12f); l.y = Mathf.Abs(l.z) * .22f; zug = Vector3.Lerp(zug, transform.TransformDirection(l), 1 - Mathf.Exp(-dt * 7));
            if ((zug - gesetzt).sqrMagnitude > 4e-6f) { gesetzt = zug; foreach (var t in teile.Values) if (t.weht && t.r && t.ist != "") { t.r.GetPropertyBlock(mpb); mpb.SetVector(IZug, zug); t.r.SetPropertyBlock(mpb); } }
            if (schwebt) Schwebe(p, dt);
            if (funken.Count == 0 || gameObject.layer != 0 || !figur.Zu_sehen) return; funkeT -= dt; if (funkeT > 0) return; funkeT = Mathf.Max(.16f, 1.1f / funken.Count) * Random.Range(.7f, 1.3f);
            var (tr, o, c) = funken[Random.Range(0, funken.Count)]; if (tr) Wirkung.Glut(tr.TransformPoint(o), c, 1, .22f, .16f, .9f, .7f);
        }
    }
}
