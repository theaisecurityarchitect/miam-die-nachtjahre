using System.Collections.Generic;
using System.IO;
using System.Text;
using Unity.Scripting.LifecycleManagement;
using UnityEngine;

namespace Nachtjahre
{
    /// Tiere des Waldes als ganze Körper mit Knochen: Gestalten des Helden, Begleiter und Geistbilder. Die Netze baut Werkzeuge/tiere_bauen.py (Resources/Tiere).
    /// Bewegt wird gerechnet, nicht abgespielt: Beine mit zwei Gelenken und Fuß, Trab und Galopp, Flügelschlag, Schlängeln.
    [NoAutoStaticsCleanup]
    public class Wildtier : MonoBehaviour
    {
        class Vorlage { public Mesh netz; public string[] namen; public int[] eltern; public Vector3[] gelenk, ende; public Material stoff; public Texture2D farbe; public float hoehe, bein; public bool vogel, natter; public float haar; public readonly Material[][] felle = new Material[3][]; }
        class Bein { public Transform a, b, c; public Vector3 s, e, w, p; public float la, lb, knick, trab, lauf; public bool vorn, rechts; }
        static readonly Dictionary<string, Vorlage> vorlagen = new(); static readonly Dictionary<string, Stack<Wildtier>> frei = new(); static readonly Dictionary<(string, Color), Material> geister = new(); static MaterialPropertyBlock mpb;
        static readonly int Grund = Shader.PropertyToID("_BaseColor"), Glut = Shader.PropertyToID("_EmissionColor"), Zug = Shader.PropertyToID("_Zug"); static readonly int[] Schichten = { 6, 9, 16 };

        Vorlage v; string art; Transform[] k; Transform becken, brust, hals, kopf, kiefer, schwanz, schwanz2, fr1, fr2, fl1, fl2; Bein[] beine; SkinnedMeshRenderer r; Vector3 vorher, lauf, beckenOrt; Vector3 zugJetzt; float phase, atem, schlagT, schlagD = 1, rufT, rufD = 1, duckT, duckD = 1, blitz, fluegel; bool geist; Color ton = Color.white;
        /// Wer den Körper dreht, wenn es nicht der Elternteil ist (die Figur des Helden dreht sich in ihm)
        [System.NonSerialized] public Transform folgt;
        public float Hoehe => v.hoehe * transform.localScale.y; public string Art => art; public Color? Geistschein { get; private set; }

        // ------------------------------------------------------------ Laden
        /// Gibt es zu diesem Namen ein Tier? Namen beginnen groß: Baer, Wolf, Eule.
        public static bool Gibt(string n) => !string.IsNullOrEmpty(n) && char.IsUpper(n[0]) && Lade(n) != null;
        public static bool IstVogel(string n) => Gibt(n) && vorlagen[n].vogel;
        static Vorlage Lade(string n)
        {
            if (vorlagen.TryGetValue(n, out var v) && (v == null || v.netz)) return v; var t = Resources.Load<TextAsset>("Tiere/" + n); if (!t) { Debug.LogWarning("Tier fehlt: " + n); return vorlagen[n] = null; }
            v = new Vorlage(); using var b = new BinaryReader(new MemoryStream(t.bytes)); b.ReadInt32(); int nk = b.ReadInt32(), np = b.ReadInt32(), nd = b.ReadInt32(); string Wort() => Encoding.UTF8.GetString(b.ReadBytes(b.ReadByte())); Vector3 V3() => new(b.ReadSingle(), b.ReadSingle(), b.ReadSingle());
            v.namen = new string[nk]; v.eltern = new int[nk]; v.gelenk = new Vector3[nk]; v.ende = new Vector3[nk]; for (int i = 0; i < nk; i++) { v.namen[i] = Wort(); var e = Wort(); v.eltern[i] = e == "" ? -1 : System.Array.IndexOf(v.namen, e); v.gelenk[i] = V3(); v.ende[i] = V3(); }
            for (int i = 0; i < nk; i++) { var m = v.namen[i]; if (m.Length != 3 || m[0] is not ('V' or 'H')) continue; v.eltern[i] = System.Array.IndexOf(v.namen, m[2] == '1' ? m[0] == 'V' ? "Brust" : "Becken" : m.Substring(0, 2) + (char)(m[2] - 1)); }
            v.vogel = System.Array.IndexOf(v.namen, "FR1") >= 0; v.natter = System.Array.IndexOf(v.namen, "G0") >= 0; int vr = System.Array.IndexOf(v.namen, "VR1"); v.bein = vr >= 0 ? v.gelenk[vr].y : .2f;
            var ort = new Vector3[np]; var nor = new Vector3[np]; var uv = new Vector2[np]; var gew = new BoneWeight[np]; for (int i = 0; i < np; i++) { ort[i] = V3(); nor[i] = V3(); uv[i] = new Vector2(b.ReadSingle(), b.ReadSingle()); v.hoehe = Mathf.Max(v.hoehe, ort[i].y); gew[i] = new BoneWeight { boneIndex0 = b.ReadByte(), boneIndex1 = b.ReadByte(), boneIndex2 = b.ReadByte(), boneIndex3 = b.ReadByte(), weight0 = b.ReadSingle(), weight1 = b.ReadSingle(), weight2 = b.ReadSingle(), weight3 = b.ReadSingle() }; }
            var d = new int[nd]; for (int i = 0; i < nd; i++) d[i] = b.ReadUInt16(); var bind = new Matrix4x4[nk]; for (int i = 0; i < nk; i++) bind[i] = Matrix4x4.Translate(-v.gelenk[i]);
            v.netz = new Mesh { name = "Tier " + n, vertices = ort, normals = nor, uv = uv, triangles = d, boneWeights = gew, bindposes = bind }; if (b.BaseStream.Position < b.BaseStream.Length)
            {
                var kamm = new Vector4[np]; for (int i = 0; i < np; i++) { kamm[i] = new Vector4(b.ReadSByte() / 127f, b.ReadSByte() / 127f, b.ReadSByte() / 127f, b.ReadSingle()); v.haar = Mathf.Max(v.haar, kamm[i].w); } if (v.haar > 0) { v.netz.SetUVs(1, ort); v.netz.SetUVs(2, kamm); v.netz.SetUVs(3, nor); }
            }
            v.netz.RecalculateTangents(); v.netz.RecalculateBounds(); v.netz.UploadMeshData(true);
            v.farbe = Bild(n + "_farbe", false); v.stoff = Stoff(n, v.farbe, Bild(n + "_normal", true), Bild(n + "_licht", false)); return vorlagen[n] = v;
        }
        static Texture2D Bild(string n, bool linear) { var t = Resources.Load<TextAsset>("Tiere/" + n); var b = new Texture2D(2, 2, TextureFormat.RGB24, true, linear) { name = n, anisoLevel = 4 }; if (t) b.LoadImage(t.bytes); if (!linear) b.Compress(true); b.Apply(false, true); return b; }
        /// Abzug des Reißerfells: Dessen Shadervariante (Normalen, Verdeckung, Glut) ist im Build sicher enthalten.
        static Material Stoff(string n, Texture farbe, Texture normal, Texture licht)
        {
            Material q = null; foreach (var m in Bestand.I.Tierteil("ReisserKoerper").stoffe) if (m && (!q || m.name.Contains("Fell"))) q = m; var s = new Material(q) { name = "Tier " + n };
            void Setz(string p, Texture t) { if (!s.HasProperty(p)) return; s.SetTexture(p, t); s.SetTextureScale(p, Vector2.one); s.SetTextureOffset(p, Vector2.zero); } Setz("_BaseMap", farbe); Setz("_BumpMap", normal); Setz("_OcclusionMap", Texture2D.whiteTexture); Setz("_EmissionMap", licht); s.SetColor(Grund, Color.white); s.SetColor(Glut, Color.white * 1.7f); s.SetFloat("_BumpScale", 1); s.SetFloat("_Smoothness", .16f); s.SetFloat("_Metallic", 0); return s;
        }
        /// Haut und darüber das Fell in Schichten, die äußerste zuerst: Was sie verdeckt, muss darunter nicht mehr beleuchtet werden.
        static Material[] Felle(Vorlage v)
        {
            int st = Grafik.Stufe; if (v.felle[st] != null && v.felle[st][^1]) return v.felle[st]; var s = Resources.Load<Shader>("Fell"); if (v.haar <= 0 || !s) return v.felle[st] = new[] { v.stoff }; int n = v.haar < .05f ? Mathf.Max(4, Schichten[st] / 2) : Schichten[st]; var l = new Material[n + 1]; l[0] = v.stoff;
            for (int i = 1; i <= n; i++) { var m = l[i] = new Material(s) { name = v.stoff.name + " Haar " + i, renderQueue = 2450 + n - i }; m.SetTexture("_BaseMap", v.farbe); m.SetTexture("_EmissionMap", v.stoff.GetTexture("_EmissionMap")); m.SetFloat("_Schicht", (float)i / (n + 1)); m.SetFloat("_Zelle", Mathf.Clamp(v.haar * .12f, .006f, .0145f)); } return v.felle[st] = l;
        }
        /// Vorab laden, damit die erste Verwandlung nicht stockt
        public static void Bereite(string n) { if (Gibt(n)) Gib(Hole(n, null)); }

        // ------------------------------------------------------------ Vorrat
        static Wildtier Hole(string n, Transform eltern)
        {
            Wildtier w = null; if (frei.TryGetValue(n, out var st)) while (st.Count > 0 && !w) w = st.Pop(); if (!w) w = Neu(n); w.transform.SetParent(eltern ? eltern : Spiel.I.transform, false); w.gameObject.SetActive(true); return w;
        }
        /// schein: gesetzt = Geistbild aus Licht in dieser Farbe, sonst ein Körper aus Fleisch, Rinde und Laub
        public static Wildtier Baue(string n, Transform eltern, float gross, Color? schein = null)
        {
            if (!Gibt(n)) return null; var w = Hole(n, eltern); var t = w.transform; t.localPosition = Vector3.zero; t.localRotation = Quaternion.identity; t.localScale = Vector3.one * gross; w.folgt = null; w.ton = Color.white; w.schlagT = w.rufT = w.duckT = w.blitz = 0; w.phase = Random.value; w.atem = Random.value * 9; w.lauf = Vector3.zero; w.vorher = t.position; w.Schein(schein); w.Faerbe(); return w;
        }
        public static void Gib(Wildtier w) { if (!w) return; if (!frei.TryGetValue(w.art, out var st)) frei[w.art] = st = new(); w.folgt = null; w.gameObject.SetActive(false); w.transform.SetParent(Spiel.I.transform, false); st.Push(w); }
        public void Schein(Color? c)
        {
            Geistschein = c; geist = c.HasValue; r.shadowCastingMode = geist ? UnityEngine.Rendering.ShadowCastingMode.Off : UnityEngine.Rendering.ShadowCastingMode.On; if (!geist) { r.sharedMaterials = Felle(v); return; } if (!geister.TryGetValue((art, c.Value), out var m) || !m) geister[(art, c.Value)] = m = Schatten.Geist(v.farbe, c.Value, 1.7f, .02f); r.sharedMaterials = new[] { m };
        }
        static Wildtier Neu(string n)
        {
            var v = Lade(n); var o = new GameObject("Tier " + n); var w = o.AddComponent<Wildtier>(); w.v = v; w.art = n; int nk = v.namen.Length; w.k = new Transform[nk]; for (int i = 0; i < nk; i++) w.k[i] = new GameObject(v.namen[i]).transform; for (int i = 0; i < nk; i++) { int e = v.eltern[i]; w.k[i].SetParent(e < 0 ? o.transform : w.k[e], false); w.k[i].localPosition = v.gelenk[i] - (e < 0 ? Vector3.zero : v.gelenk[e]); }
            var b = new GameObject("Haut"); b.transform.SetParent(o.transform, false); w.r = b.AddComponent<SkinnedMeshRenderer>(); w.r.sharedMesh = v.netz; w.r.bones = w.k; w.r.rootBone = o.transform; var g = v.netz.bounds; g.Expand(g.size.magnitude * .6f); w.r.localBounds = g; w.r.quality = SkinQuality.Bone4;
            Transform K(string m) { int i = System.Array.IndexOf(v.namen, m); return i < 0 ? null : w.k[i]; } w.becken = K("Becken"); w.brust = K("Brust"); w.hals = K("Hals"); w.kopf = K("Kopf"); w.kiefer = K("Kiefer"); w.schwanz = K("Schwanz"); w.schwanz2 = K("Schwanz2"); w.fr1 = K("FR1"); w.fr2 = K("FR2"); w.fl1 = K("FL1"); w.fl2 = K("FL2"); if (w.becken) w.beckenOrt = w.becken.localPosition;
            var l = new List<Bein>(); foreach (var m in new[] { "VR", "VL", "HR", "HL" }) { int i = System.Array.IndexOf(v.namen, m + "1"); if (i < 0) continue; bool vorn = m[0] == 'V', re = m[1] == 'R'; var q = new Bein { a = w.k[i], b = w.k[i + 1], c = w.k[i + 2], s = v.gelenk[i], e = v.gelenk[i + 1], w = v.gelenk[i + 2], p = v.ende[i + 2], vorn = vorn, rechts = re, trab = (vorn ? 0 : .5f) + (re ? 0 : .5f), lauf = (vorn ? 0 : .5f) + (re ? 0 : .13f) }; q.la = (q.e - q.s).magnitude; q.lb = (q.w - q.e).magnitude; q.knick = Mathf.Sign(Vector3.Cross(q.w - q.s, q.e - q.s).x); l.Add(q); } w.beine = l.ToArray(); return w;
        }
        void Faerbe() { if (geist && blitz <= 0) { r.SetPropertyBlock(null); return; } mpb ??= new MaterialPropertyBlock(); mpb.Clear(); mpb.SetColor(Grund, ton * (1 + blitz * .7f) + new Color(.20f, .12f, .08f) * blitz); if (!geist) mpb.SetColor(Glut, Color.white * (1.1f + blitz * 1.2f)); if (!geist) mpb.SetVector(Zug, zugJetzt); r.SetPropertyBlock(mpb); }

        // ------------------------------------------------------------ Was es tut
        /// Zuschlagen: Bär und Luchs mit der Pranke, Keiler und Hirsch mit dem Kopf, alle anderen beißen.
        public void Schlag(float dauer) { schlagT = schlagD = Mathf.Max(.1f, dauer); }
        /// Aufbäumen, Heulen, Röhren
        public void Ruf(float dauer) { rufT = rufD = Mathf.Max(.2f, dauer); }
        public void Ducke(float dauer) { duckT = duckD = Mathf.Max(.1f, dauer); }
        public void Blitz(float s = 1) => blitz = Mathf.Max(blitz, s);
        public void Tonung(Color c) { ton = c; Faerbe(); }

        void LateUpdate()
        {
            float dt = Time.deltaTime; if (dt <= 0) return; if (folgt) transform.rotation = folgt.rotation; atem += dt; if (blitz > 0) { blitz = Mathf.Max(0, blitz - dt * 7); if (v.haar <= 0 || geist) Faerbe(); } schlagT -= dt; rufT -= dt; duckT -= dt;
            var p = transform.position; var g = transform.InverseTransformVector(p - vorher) / dt; vorher = p; float hoch = g.y; g.y = 0; float hoechst = 14 / Mathf.Max(.1f, transform.localScale.x); if (g.sqrMagnitude > hoechst * hoechst) g = g.normalized * hoechst; lauf = Vector3.Lerp(lauf, g, Mathf.Min(1, dt * 10)); if (v.haar > 0 && !geist) { zugJetzt = Vector3.Lerp(zugJetzt, transform.TransformVector(lauf) * -.07f, Mathf.Min(1, dt * 6)); Faerbe(); } if (v.vogel) Fliege(dt, hoch); else if (v.natter) Schlaengle(dt); else Laufe(dt);
        }
        static float Bogen(float t, float d) => t <= 0 ? 0 : Mathf.Sin((1 - t / d) * Mathf.PI);
        void Laufe(float dt)
        {
            float h = v.bein, w1 = Mathf.Sqrt(h), t = lauf.magnitude, gal = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(2.9f * w1, 4.9f * w1, t)), an = Mathf.Clamp01(t / (.5f * w1)), schritt = Mathf.Lerp(.95f, 2.7f, Mathf.Clamp01(t / (6 * w1))) * h; phase += Mathf.Min(t / schritt, 5) * dt; float w = phase * 6.2832f;
            float bk = Bogen(schlagT, schlagD), u = schlagT > 0 ? 1 - schlagT / schlagD : 0, rk = rufT > 0 ? Mathf.Clamp01(Mathf.Min((rufD - rufT) * 5, rufT * 4)) : 0, dk = duckT > 0 ? Mathf.Clamp01((duckD - duckT) * 6) * Mathf.Clamp01(duckT * 6) : 0; bool stoss = art is "Keiler" or "Hirsch", pranke = art is "Baer" or "Luchs"; float wurf = stoss && schlagT > 0 ? u < .45f ? Mathf.Sin(u / .45f * Mathf.PI * .5f) : Mathf.Lerp(1, -.9f, Mathf.SmoothStep(0, 1, (u - .45f) / .25f)) * (1 - Mathf.Clamp01((u - .75f) * 4)) : 0;
            float baeumt = rk * (art switch { "Baer" => 40, "Hirsch" => 30, "Keiler" => 7, "Dachs" => 26, _ => 3 }), nick = gal * 6 * Mathf.Sin(w) - baeumt - (pranke ? bk * 15 : 0) + dk * 6, hub = (gal * .09f * Mathf.Sin(w + 1.2f) + (1 - gal) * .022f * an * Mathf.Sin(w * 2) + .010f * Mathf.Sin(atem * 2.4f)) * h;
            becken.localPosition = beckenOrt + new Vector3(0, hub - dk * .22f * h - gal * .05f * h - baeumt * .002f * h, (bk * (stoss ? .10f : .20f) - dk * .12f) * h); becken.localRotation = Quaternion.Euler(nick, 0, Mathf.Sin(w) * 2 * an * (1 - gal)); if (brust) brust.localRotation = Quaternion.Euler(-gal * 10 * Mathf.Sin(w + .7f), 3 * an * (1 - gal) * Mathf.Sin(w), 0);
            float ruhe = (1 - an) * (1 - rk), heul = art is "Wolf" or "Fuchs" ? -34 : art == "Hirsch" ? -10 : 0; if (hals) hals.localRotation = Quaternion.Euler(3 * Mathf.Sin(atem * 1.1f) - nick * .6f + gal * (art is "Wolf" or "Hirsch" or "Fuchs" ? 20 : 6) + wurf * 34 + (pranke || stoss ? 0 : bk * 12) + dk * 12 + rk * heul, 10 * Mathf.Sin(atem * .47f) * ruhe, 0); if (kopf) kopf.localRotation = Quaternion.Euler(4 * Mathf.Sin(atem * 1.3f + 1) - gal * 8 + wurf * 22 - bk * (stoss ? 0 : 10) + rk * (heul * 1.1f - 8), 7 * Mathf.Sin(atem * .61f + 2) * ruhe, bk * (pranke ? 14 : 5));
            if (kiefer) kiefer.localRotation = Quaternion.Euler(Mathf.Max(1.5f + 2 * Mathf.Sin(atem * 4.6f) * gal, stoss ? rk * 14 : Mathf.Max(Mathf.Sin(Mathf.Clamp01(bk * 1.4f) * Mathf.PI) * 32, rk * 28)), 0, 0); if (schwanz) schwanz.localRotation = Quaternion.Euler(-gal * 34 - rk * 10 + 4 * Mathf.Sin(w * 2) * an, 12 * Mathf.Sin(atem * 1.9f) + 7 * Mathf.Sin(w) * an, 0); if (schwanz2) schwanz2.localRotation = Quaternion.Euler(-gal * 12, 14 * Mathf.Sin(atem * 1.9f - .9f), 0);
            var ri = t > .05f ? lauf / t : Vector3.forward; for (int i = 0; i < beine.Length; i++)
            {
                var b = beine[i]; float f = Mathf.Repeat(phase + Mathf.Lerp(b.trab, b.lauf, gal), 1), auf = Mathf.Lerp(.60f, .40f, gal), weit = Mathf.Min(schritt * auf * .5f, .60f * h), s, hoch = 0, kipp = 0; if (f < auf) s = 1 - 2 * f / auf; else { float q = (f - auf) / (1 - auf); s = -1 + 2 * Mathf.SmoothStep(0, 1, q); hoch = Mathf.Sin(q * Mathf.PI) * Mathf.Lerp(.14f, .30f, gal) * h; kipp = Mathf.Sin(Mathf.Min(1, q * 1.25f) * Mathf.PI) * 58; }
                var fuss = b.p + (ri * (s * weit) + Vector3.up * hoch) * an; kipp *= an; var huefte = transform.InverseTransformPoint(b.a.position); if (b.vorn && baeumt > 12) { float z = rk; fuss = Vector3.Lerp(fuss, huefte + new Vector3(0, -.50f * h, (.34f + (b.rechts ? .10f : 0) * Mathf.Sin(atem * 7)) * h), z); kipp = Mathf.Lerp(kipp, 35, z); }
                if (pranke && b.vorn && b.rechts && schlagT > 0) { float x = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(.30f, .62f, u)), z = Mathf.Clamp01(Mathf.Min(u * 6, (1 - u) * 5)); fuss = Vector3.Lerp(fuss, Vector3.Lerp(new Vector3(b.p.x + .34f * h, .95f * h, b.p.z + .30f * h), new Vector3(b.p.x - .55f * h, .24f * h, b.p.z + .72f * h), x), z); kipp = Mathf.Lerp(kipp, -28 + 40 * x, z); }
                Gelenke(b, huefte, fuss, kipp);
            }
        }
        /// Oberschenkel, Unterschenkel, Fuß. Alles im Raum des Tiers, die Ruhelage hat keine Drehung.
        void Gelenke(Bein b, Vector3 s, Vector3 fuss, float kipp)
        {
            var dreh = Quaternion.AngleAxis(kipp, Vector3.right); var w = fuss - dreh * (b.p - b.w); var d = w - s; float l = Mathf.Clamp(d.magnitude, (b.la + b.lb) * .3f, (b.la + b.lb) * .998f); d = d.normalized; float c = Mathf.Clamp((b.la * b.la + l * l - b.lb * b.lb) / (2 * b.la * l), -1, 1); var knie = s + Quaternion.AngleAxis(Mathf.Acos(c) * Mathf.Rad2Deg * b.knick, Vector3.right) * d * b.la; w = s + d * l; var q = transform.rotation;
            b.a.rotation = q * Quaternion.FromToRotation(b.e - b.s, knie - s); b.b.rotation = q * Quaternion.FromToRotation(b.w - b.e, w - knie); b.c.rotation = q * dreh;
        }
        void Fliege(float dt, float hoch)
        {
            bool eule = art == "Eule"; float t = lauf.magnitude * transform.localScale.x, kraft = Mathf.Clamp01(.45f + hoch * .4f + (t < 3 ? .5f : 0)); fluegel += dt * (eule ? 7 : 13) * (.6f + .5f * kraft); float weit = (eule ? 30 : 38) * Mathf.Lerp(.35f, 1, kraft), a = Mathf.Sin(fluegel) * weit + 6, b = Mathf.Sin(fluegel - .9f) * weit * .8f - 4; fr1.localRotation = Quaternion.Euler(0, 0, a); fl1.localRotation = Quaternion.Euler(0, 0, -a); fr2.localRotation = Quaternion.Euler(0, 0, b); fl2.localRotation = Quaternion.Euler(0, 0, -b); becken.localPosition = beckenOrt - Vector3.up * Mathf.Sin(fluegel) * .03f; kopf.localRotation = Quaternion.Euler(0, 16 * Mathf.Sin(atem * 1.3f), 0); schwanz.localRotation = Quaternion.Euler(-6 + 8 * Mathf.Sin(atem * 2), 0, 0);
        }
        void Schlaengle(float dt) { float t = lauf.magnitude; phase += dt * (1.4f + t * 5); for (int i = 0; i < k.Length; i++) k[i].localRotation = Quaternion.Euler(0, i == 0 ? 14 * Mathf.Sin(phase) : 24 * Mathf.Sin(phase - i * .72f), 0); }
    }

    /// Geistbilder der Helfer: laufen, kreisen oder stehen, tun eine Sache und lösen sich auf. Sie kämpfen nicht, man sieht sie nur.
    [NoAutoStaticsCleanup]
    public class Tiergeist : MonoBehaviour
    {
        enum Weise { Lauf, Kreis, Steht } const int Hoechstens = 16; static Tiergeist _i; static Tiergeist I => _i ? _i : Spiel.I ? _i = Spiel.I.gameObject.AddComponent<Tiergeist>() : null;
        class Bild { public Wildtier w; public Weise weise; public Vector3 von, nach; public float t, dauer, g, hoch, schnell, anfang; public Color c; } readonly List<Bild> da = new(); readonly Stack<Bild> frei = new();
        static Bild Neu(string art, Vector3 p, float g, Color c, float dauer, Weise weise) { var i = I; if (!i || i.da.Count >= Hoechstens) return null; var w = Wildtier.Baue(art, i.transform, .01f, c); if (!w) return null; var b = i.frei.Count > 0 ? i.frei.Pop() : new Bild(); b.w = w; b.weise = weise; b.von = b.nach = p; b.t = 0; b.dauer = Mathf.Max(.2f, dauer); b.g = g; b.c = c; b.hoch = b.schnell = b.anfang = 0; i.da.Add(b); return b; }
        /// Läuft oder fliegt von hier nach dort. hoch = Höhe in der Mitte des Wegs
        public static void Laufe(string art, Vector3 von, Vector3 nach, float dauer, float g, Color c, float hoch = 0) { if (Funk.Dran) Netz.Neu(Post.TierLauf).S(art).V(von).V(nach).F(dauer).F(g).C(c).F(hoch).Lose(); using var _still = Funk.Still(); var b = Neu(art, von, g, c, dauer, Weise.Lauf); if (b == null) return; b.nach = nach; b.hoch = hoch; I.Stell(b); }
        /// Zieht Kreise um einen Punkt. nr verteilt mehrere auf der Bahn.
        public static void Kreise(string art, Vector3 m, float weit, float hoch, float schnell, float anfang, float dauer, float g, Color c) { if (Funk.Dran) Netz.Neu(Post.TierKreis).S(art).V(m).F(weit).F(hoch).F(schnell).F(anfang).F(dauer).F(g).C(c).Lose(); using var _still = Funk.Still(); var b = Neu(art, m, g, c, dauer, Weise.Kreis); if (b == null) return; b.nach = new Vector3(weit, 0, 0); b.hoch = hoch; b.schnell = schnell; b.anfang = anfang; I.Stell(b); }
        /// Steht da und ruft
        public static void Steht(string art, Vector3 p, Vector3 blick, float dauer, float g, Color c, bool ruft = true) { if (Funk.Dran) Netz.Neu(Post.TierSteht).S(art).V(p).V(blick).F(dauer).F(g).C(c).J(ruft).Lose(); using var _still = Funk.Still(); var b = Neu(art, p, g, c, dauer, Weise.Steht); if (b == null) return; b.nach = blick; I.Stell(b); if (ruft) b.w.Ruf(dauer * .85f); }
        void Stell(Bild b)
        {
            float l = Mathf.Clamp01(b.t / b.dauer); var t = b.w.transform; t.localScale = Vector3.one * Mathf.Max(.01f, b.g * Mathf.Min(1, Mathf.Min(b.t * 6, (b.dauer - b.t) * 5))); switch (b.weise)
            {
                case Weise.Lauf: { var r = b.nach - b.von; r.y = 0; t.position = Vector3.Lerp(b.von, b.nach, l) + Vector3.up * b.hoch * Mathf.Sin(l * Mathf.PI); if (r.sqrMagnitude > .01f) t.rotation = Quaternion.LookRotation(r); break; }
                case Weise.Kreis: { float a = b.anfang + b.t * b.schnell; var r = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)); t.position = b.von + r * b.nach.x * (1 + .15f * Mathf.Sin(a * 2.3f)) + Vector3.up * (b.hoch + (b.hoch > 0 ? .4f * Mathf.Sin(a * 1.7f) : 0)); t.rotation = Quaternion.LookRotation(new Vector3(-r.z, 0, r.x) * Mathf.Sign(b.schnell)) * Quaternion.Euler(0, 0, b.hoch > 0 ? 18 * Mathf.Sign(b.schnell) : 0); break; }
                default: t.position = b.von; t.rotation = Quaternion.LookRotation(b.nach); break;
            }
        }
        void Update() { float dt = Time.deltaTime; if (dt <= 0) return; for (int i = da.Count - 1; i >= 0; i--) { var b = da[i]; b.t += dt; if (b.t < b.dauer) { Stell(b); continue; } Pracht.Teile(2, b.w.transform.position + Vector3.up * .3f, b.c, 3, .2f, .3f, .6f, Vector3.up * .6f, .5f); Loese(i); } }
        void Loese(int i) { var b = da[i]; Wildtier.Gib(b.w); b.w = null; frei.Push(b); da[i] = da[^1]; da.RemoveAt(da.Count - 1); }
        public static void Leere() { if (!_i) return; for (int i = _i.da.Count - 1; i >= 0; i--) _i.Loese(i); }
    }
}
