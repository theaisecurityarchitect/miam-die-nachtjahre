using System;
using Unity.Scripting.LifecycleManagement;
using UnityEngine;
using UnityEngine.Rendering;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Glutbild in Drachengestalt: Kopf, Schwingen und ein Leib, der der Bahn des Kopfes folgt. Keine Füße, der Schweif zerfällt in Funken.
    /// Es ist kein Drache. Es sieht nur so aus, wie sich jemand an einen erinnert.
    [NoAutoStaticsCleanup] public class Glutdrache : MonoBehaviour
    {
        const int Glieder = 16, Seiten = 8; static Material stoff; static readonly int FarbeId = Shader.PropertyToID("_Farbe"), ArtId = Shader.PropertyToID("_Art"), DaId = Shader.PropertyToID("_Da"), GlutId = Shader.PropertyToID("_Glut"), LangId = Shader.PropertyToID("_Lang");
        public static Material Stoff { get { if (!stoff) { var s = Resources.Load<Shader>("WirkungGlut"); stoff = s && s.isSupported ? new Material(s) { name = "Drachenglut", hideFlags = HideFlags.DontSave } : Bestand.I.geist; } return stoff; } }
        static Material dunst; /// Derselbe Stoff ohne Tiefe, damit der Schatten nichts anderes vom Boden verdrängt
        static Material Dunst { get { if (!dunst) { dunst = new Material(Stoff) { name = "Drachenschatten", hideFlags = HideFlags.DontSave, renderQueue = 3002 }; dunst.SetFloat("_Tiefe", 0); } return dunst; } }
        readonly Vector3[] p = new Vector3[Glieder], v = new Vector3[Glieder * (Seiten + 1)], n = new Vector3[Glieder * (Seiten + 1)]; Mesh leib; MeshRenderer haut; readonly MeshRenderer[] teile = new MeshRenderer[3]; Transform kopf, links, rechts; MeshRenderer schatten; MaterialPropertyBlock mpb;
        float alter, da, soll = 1, dauer, phase, glut = 1, fahrt; Color c; Action<Glutdrache, float> bahn; Vector3 vor;
        /// Wohin der Kopf will, wie groß er ist, wie weit die Schwingen angelegt sind
        public Vector3 Ort; public float Gross, Falten, Schlag = 1; public Vector3 Maul => p[0] + vor * .55f * Gross; public Vector3 Vorn => vor; public Color Farbe => c;

        // ------------------------------------------------------------ Bauen
        public static MeshRenderer Teil(Transform an, string form, Vector3 ort, Quaternion lage, Vector3 gross, Material m) { var o = new GameObject(form); o.transform.SetParent(an, false); o.transform.localPosition = ort; o.transform.localRotation = lage; o.transform.localScale = gross; o.AddComponent<MeshFilter>().sharedMesh = Koerper.Netz(form); var r = o.AddComponent<MeshRenderer>(); r.sharedMaterial = m; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; return r; }
        public static void Setze(Renderer r, MaterialPropertyBlock b, Color c, float art, float da, float glut, float lang = 1) { b.Clear(); b.SetFloat(LangId, lang); b.SetColor(FarbeId, c); b.SetFloat(ArtId, art); b.SetFloat(DaId, da); b.SetFloat(GlutId, glut); r.SetPropertyBlock(b); }
        public static Glutdrache Baue(Vector3 ort, Vector3 richtung, float gross, Color c, float dauer = float.PositiveInfinity)
        {
            var o = new GameObject("Glutbild"); o.transform.SetParent(Spiel.I.hallen.transform, false); o.transform.SetPositionAndRotation(Vector3.zero, Quaternion.identity); var d = o.AddComponent<Glutdrache>(); d.Gross = gross; d.c = c; d.dauer = dauer; d.Ort = ort; d.vor = richtung.sqrMagnitude > .01f ? richtung.normalized : Vector3.forward; d.mpb = new MaterialPropertyBlock(); for (int i = 0; i < Glieder; i++) d.p[i] = ort - d.vor * (i * .24f * gross);
            var uv = new Vector2[Glieder * (Seiten + 1)]; var idx = new int[(Glieder - 1) * Seiten * 6]; int q = 0; for (int i = 0; i < Glieder; i++) for (int k = 0; k <= Seiten; k++) { uv[i * (Seiten + 1) + k] = new Vector2(k / (float)Seiten, i * .24f); if (i == Glieder - 1 || k == Seiten) continue; int a = i * (Seiten + 1) + k, b = a + Seiten + 1; idx[q++] = a; idx[q++] = a + 1; idx[q++] = b + 1; idx[q++] = a; idx[q++] = b + 1; idx[q++] = b; }
            d.leib = new Mesh { name = "Glutleib" }; d.leib.MarkDynamic(); d.leib.SetVertices(d.v); d.leib.SetNormals(d.n); d.leib.SetUVs(0, uv); d.leib.SetTriangles(idx, 0, false); o.AddComponent<MeshFilter>().sharedMesh = d.leib; d.haut = o.AddComponent<MeshRenderer>(); d.haut.sharedMaterial = Stoff; d.haut.shadowCastingMode = ShadowCastingMode.Off;
            d.teile[0] = Teil(o.transform, "drachenkopf", ort, Quaternion.identity, Vector3.one * gross * 1.15f, Stoff); d.teile[1] = Teil(o.transform, "schwinge", ort, Quaternion.identity, Vector3.one * gross * 1.3f, Stoff); d.teile[2] = Teil(o.transform, "schwinge", ort, Quaternion.identity, new Vector3(-1, 1, 1) * gross * 1.3f, Stoff); d.kopf = d.teile[0].transform; d.rechts = d.teile[1].transform; d.links = d.teile[2].transform;
            d.schatten = Teil(o.transform, "drachenschatten", ort, Quaternion.identity, Vector3.one * gross * 2, Dunst); d.phase = Random.value * 6; d.Forme(0); return d;
        }
        void OnDestroy() { if (leib) Destroy(leib); }
        public void Geh() { soll = 0; dauer = Mathf.Min(dauer, alter + .9f); }

        // ------------------------------------------------------------ Fertige Flüge
        /// Kommt, fliegt über alles hinweg, ist fort. frueh: Anteil der Strecke, der schon hinter ihm liegt.
        public static Glutdrache Fliege(Vector3 a, Vector3 b, float hoch, float dauer, float gross, Color c, float frueh = 0, float glueht = 0)
        { if (Funk.Dran) Netz.Neu(Post.Glutflug).V(a).V(b).F(hoch).F(dauer).F(gross).C(c).F(frueh).F(glueht).Lose(); using var _still = Funk.Still();
            if (!Spiel.I.hallen) return null; var d = Baue(Vector3.Lerp(a, b, frueh) + Vector3.up * (hoch + 2), b - a, gross, c, dauer * (1 - frueh)); d.da = .5f; d.bahn = (x, t) => { float u = Mathf.Clamp01(frueh + t / dauer), k = 2 * u - 1; x.Ort = Vector3.Lerp(a, b, u) + Vector3.up * (hoch + 2.4f * k * k); x.Schlag = 1 - .6f * Mathf.Clamp01(1.4f - 3 * Mathf.Abs(k)); if (glueht > 0 && Mathf.Abs(k) < glueht && Random.value < Time.deltaTime * 70) Pracht.Teile(0, x.Maul, x.c, 2, .2f, 1.1f, .55f, x.vor * 5 + Vector3.down * 9, .8f); }; return d;
        }
        public static Glutdrache Kreise(Transform um, float weit, float hoch, float tempo, float anfang, float dauer, float gross, Color c)
        { if (Funk.Dran) Netz.Neu(Post.Glutkreis).U(Funk.Nr(um)).F(weit).F(hoch).F(tempo).F(anfang).F(dauer).F(gross).C(c).Lose(); using var _still = Funk.Still();
            Vector3 Bei(float a) => new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)) * weit; if (!Spiel.I.hallen) return null; var m = um.position; var d = Baue(m + Bei(anfang) + Vector3.up * (hoch + 1.5f), Bei(anfang + 1.57f * Mathf.Sign(tempo)), gross, c, dauer); d.bahn = (x, t) => { if (um) m = um.position; x.Ort = m + Bei(anfang + tempo * t) + Vector3.up * (hoch + 1.5f * Mathf.Max(0, 1 - t * 3) + .25f * Mathf.Sin(t * 5 + anfang)); }; return d;
        }

        // ------------------------------------------------------------ Bewegung
        void Update()
        {
            float dt = Time.deltaTime; if (dt <= 0) return; alter += dt; if (alter > dauer) { Destroy(gameObject); return; } bahn?.Invoke(this, alter); if (dauer - alter < .45f) soll = 0; da = Mathf.MoveTowards(da, soll, dt * (soll > da ? 2.4f : 2.2f)); glut = Mathf.MoveTowards(glut, 1, dt * 3); Forme(dt); if (da < .3f) return;
            int end = Random.Range(Glieder - 5, Glieder); if (Random.value < dt * 22) Pracht.Teile(0, p[end], c, 1, .06f * Gross, .45f * Gross, .5f, Vector3.up * .5f, .5f); if (Random.value < dt * 16) Wirkung.Glut((Random.value < .5f ? links : rechts).TransformPoint(new Vector3(Random.Range(.5f, 1.4f), 0, Random.Range(-.7f, -.2f))), c, 1, .1f, .45f, .8f, -.3f);
        }
        public void Flamme() => glut = 2.2f;
        static float Dicke(float t) => t < .12f ? Mathf.Lerp(.105f, .115f, t / .12f) : t < .32f ? Mathf.Lerp(.115f, .27f, Mathf.SmoothStep(0, 1, (t - .12f) / .2f)) : t < .5f ? Mathf.Lerp(.27f, .19f, (t - .32f) / .18f) : Mathf.Lerp(.19f, .012f, Mathf.Pow((t - .5f) * 2, .8f));
        void Forme(float dt)
        {
            float l = .24f * Gross; if (dt > 0) { var weg = Ort - p[0]; float tempo = weg.magnitude / dt; fahrt = Mathf.Lerp(fahrt, Mathf.Clamp01(tempo / 6), dt * 5); if (tempo > .4f) vor = Vector3.Slerp(vor, weg.normalized, Mathf.Min(1, dt * 11)); phase += dt * (4.5f + 4.5f * Schlag); }
            p[0] = Ort; for (int i = 1; i < Glieder; i++) { var d = p[i] - p[i - 1]; float m = d.magnitude; p[i] = m > .001f ? p[i - 1] + d * (l / m) : p[i - 1] - vor * l; }
            Vector3 lo = p[0], hi = lo, brust = lo, brustR = vor, brustO = Vector3.up; float still = 1 - fahrt; for (int i = 0; i < Glieder; i++)
            {
                float t = i / (Glieder - 1f); var r = i == 0 ? vor : (p[i - 1] - p[Mathf.Min(Glieder - 1, i + 1)]).normalized; if (r.sqrMagnitude < .5f) r = vor; var seite = Vector3.Cross(Vector3.up, r); seite = seite.sqrMagnitude < .01f ? Vector3.right : seite.normalized; var hoch = Vector3.Cross(r, seite); var m = p[i] + seite * (Mathf.Sin(phase * .42f - i * .5f) * .16f * t * Gross) + Vector3.up * ((Mathf.Sin(phase * .7f - i * .35f) * .05f - still * .55f * t * t) * Gross); if (i == 5) { brust = m; brustR = r; brustO = hoch; }
                float w = Dicke(t) * Gross; for (int k = 0; k <= Seiten; k++) { float a = k * 6.2832f / Seiten; var q = seite * Mathf.Cos(a) + hoch * (Mathf.Sin(a) * (k == 2 ? 1.28f : .92f)); int o = i * (Seiten + 1) + k; v[o] = m + q * w; n[o] = q; } lo = Vector3.Min(lo, m); hi = Vector3.Max(hi, m);
            }
            leib.SetVertices(v); leib.SetNormals(n); var kiste = new Bounds((lo + hi) * .5f, hi - lo); kiste.Expand(Gross); leib.bounds = kiste;
            kopf.SetPositionAndRotation(p[0], Quaternion.LookRotation(vor + Vector3.down * .12f)); var lage = Quaternion.LookRotation(brustR, brustO); float f = Mathf.Sin(phase) * Mathf.Lerp(8, 34, Schlag) + 10; rechts.SetPositionAndRotation(brust + brustO * .1f * Gross, lage * Quaternion.Euler(0, Falten * 58, f)); links.SetPositionAndRotation(brust + brustO * .1f * Gross, lage * Quaternion.Euler(0, -Falten * 58, -f));
            var boden = brust; boden.y = .05f; var flach = brustR; flach.y = 0; schatten.transform.SetPositionAndRotation(boden, Quaternion.LookRotation(flach.sqrMagnitude > .01f ? flach : Vector3.forward)); schatten.transform.localScale = new Vector3(1 - .4f * Falten, 1, 1) * Gross * (2 + .10f * Mathf.Clamp(brust.y - 1, 0, 5));
            Setze(haut, mpb, c, .4f, da, glut); Setze(teile[0], mpb, c, 0, da, glut * 1.15f); Setze(teile[1], mpb, c, 1, da, glut); Setze(teile[2], mpb, c, 1, da, glut); var dunkel = c; dunkel.a = .46f / (1 + .10f * Mathf.Max(0, brust.y - 1)); Setze(schatten, mpb, dunkel, 2, da, 1);
        }
    }

    /// Nur die Schwingen: am Rücken des Helden, als ein einziger Schlag oder als Dach.
    [NoAutoStaticsCleanup] public class Glutschwingen : MonoBehaviour
    {
        public enum Haltung { Ruecken, Schlag, Dach } Haltung wie; Transform links, rechts; MeshRenderer l, r; MaterialPropertyBlock mpb; float alter, dauer, da, gross; Color c; bool geht; public float Weit;
        public static Glutschwingen Baue(Transform an, Vector3 ort, Quaternion lage, float gross, Color c, float dauer, Haltung wie)
        {
            var o = new GameObject("Glutschwingen"); o.transform.SetParent(an, false); o.transform.localPosition = ort; o.transform.localRotation = lage; var s = o.AddComponent<Glutschwingen>(); s.wie = wie; s.dauer = dauer; s.gross = gross; s.c = c; s.mpb = new MaterialPropertyBlock(); s.r = Glutdrache.Teil(o.transform, "schwinge", new Vector3(.06f, 0, 0), Quaternion.identity, Vector3.one * gross, Glutdrache.Stoff); s.l = Glutdrache.Teil(o.transform, "schwinge", new Vector3(-.06f, 0, 0), Quaternion.identity, new Vector3(-1, 1, 1) * gross, Glutdrache.Stoff); s.rechts = s.r.transform; s.links = s.l.transform; s.Update(); return s;
        }
        public void Geh() { geht = true; dauer = Mathf.Min(dauer, alter + .5f); }
        void Update()
        {
            float dt = Time.deltaTime; alter += dt; if (alter > dauer) { Destroy(gameObject); return; } da = Mathf.MoveTowards(da, geht || dauer - alter < .4f ? 0 : 1, dt * (wie == Haltung.Schlag ? 7 : 3)); float hoch, zurueck, neigt = 0; switch (wie)
            {
                case Haltung.Schlag: { float u = Mathf.Clamp01(alter / Mathf.Max(.1f, dauer * .6f)); hoch = Mathf.Lerp(68, -14, u * u * (3 - 2 * u)); zurueck = Mathf.Lerp(30, -30, u); break; }
                case Haltung.Dach: hoch = 34 + 3 * Mathf.Sin(alter * 1.4f); zurueck = -38; neigt = -28; break;
                default: Weit = Mathf.Clamp01(Weit); hoch = Mathf.Lerp(46, 26, Weit) + Mathf.Sin(alter * Mathf.Lerp(2.2f, 7, Weit)) * Mathf.Lerp(4, 14, Weit); zurueck = Mathf.Lerp(52, 22, Weit); neigt = -34; break;
            }
            rechts.localRotation = Quaternion.Euler(neigt, 0, 0) * Quaternion.Euler(0, zurueck, hoch); links.localRotation = Quaternion.Euler(neigt, 0, 0) * Quaternion.Euler(0, -zurueck, -hoch); Glutdrache.Setze(r, mpb, c, 1, da, 1); Glutdrache.Setze(l, mpb, c, 1, da, 1); if (da > .5f && Random.value < dt * 14) Wirkung.Glut((Random.value < .5f ? links : rechts).TransformPoint(new Vector3(Random.Range(.4f, 1.5f), 0, Random.Range(-.7f, -.1f))), c, 1, .08f, .4f, .8f, .4f);
        }
    }
}
