using System.Collections.Generic;
using System.IO;
using System.Linq;
using Unity.Collections;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

namespace Nachtjahre.Bau
{
    /// Baut aus Kunst/ruestung und Ruestung/Modelle alles, was Garderobe.cs lädt: den gemeinsamen Stoff, je Teil ein Kleidstueck und das Verzeichnis.
    public class Ruestungsbau : AssetPostprocessor
    {
        const string Dir = "Assets/Nachtjahre/Ruestung/", Modelle = Dir + "Modelle/", Aus = Dir + "Resources/Ruestung/", Stoffe = Dir + "Stoffe/", Kunst = "Kunst/ruestung/"; const int Feld = 512;
        public override uint GetVersion() => 1;
        void OnPreprocessModel()
        {
            if (!assetPath.StartsWith(Modelle)) return; var m = (ModelImporter)assetImporter; m.importCameras = m.importLights = m.importVisibility = m.importBlendShapes = m.importAnimation = false; m.materialImportMode = ModelImporterMaterialImportMode.None; m.animationType = Path.GetFileName(assetPath).StartsWith("W_") ? ModelImporterAnimationType.None : ModelImporterAnimationType.Generic; m.avatarSetup = ModelImporterAvatarSetup.NoAvatar; // ohne „Generic“ wirft Unity Knochen und Gewichte weg
            m.importNormals = ModelImporterNormals.Import; m.importTangents = ModelImporterTangents.CalculateMikk; m.meshCompression = ModelImporterMeshCompression.Off; m.isReadable = false; m.generateMeshLods = true; m.maxBonesPerVertex = 4; m.swapUVChannels = m.generateSecondaryUV = false;
        }

        [MenuItem("Miam/Ausrüstung bauen")] static void Menue() { var log = new List<string>(); Bauen(log); Debug.Log(string.Join("\n", log)); }
        public static void Bauen(List<string> log)
        {
            Directory.CreateDirectory(Aus); Directory.CreateDirectory(Stoffe); AssetDatabase.Refresh(); var v = Verzeichnis(log); if (!v) return; var stoff = Stoff(log); var da = new HashSet<string> { "Verzeichnis" }; var drei = new Dictionary<string, long>(); int neu = 0;
            AssetDatabase.StartAssetEditing();
            try
            {
                foreach (var pfad in Directory.GetFiles(Modelle, "*.fbx").Select(p => p.Replace('\\', '/')).OrderBy(p => p))
                {
                    var q = AssetDatabase.LoadAssetAtPath<GameObject>(pfad); if (!q) { log.Add("Ausrüstung fehlt: " + pfad); continue; } string datei = Path.GetFileNameWithoutExtension(pfad), vor = datei.StartsWith("W_") ? null : datei.StartsWith("K_") ? datei[2..] + "_" : datei.Substring(2, 1) + "_";
                    if (vor == null) { var f = q.GetComponentInChildren<MeshFilter>(); if (f) Lege("waffe_" + datei[2..], f.sharedMesh, null, null, default); else log.Add("Waffe ohne Netz: " + pfad); continue; }
                    foreach (var r in q.GetComponentsInChildren<SkinnedMeshRenderer>(true)) Lege(vor + r.name, r.sharedMesh, r.bones.Select(b => b.name).ToArray(), r.rootBone ? r.rootBone.name : "pelvis", r.localBounds);
                }
                foreach (var alt in Directory.GetFiles(Aus, "*.asset").Select(p => p.Replace('\\', '/'))) if (!da.Contains(Path.GetFileNameWithoutExtension(alt))) AssetDatabase.DeleteAsset(alt);
            }
            finally { AssetDatabase.StopAssetEditing(); }
            v.stoff = stoff; EditorUtility.SetDirty(v); AssetDatabase.SaveAssets(); Pruefe(v, da, drei, log); log.Add($"Ausrüstung: {da.Count - 1} Teile, davon {neu} neu, {v.klassen.Length} Klassen, {v.familien.Length} Waffen");

            void Lege(string name, Mesh netz, string[] knochen, string wurzel, Bounds grenzen)
            {
                if (!netz) { log.Add("Netz fehlt: " + name); return; } string p = Aus + name + ".asset"; var k = AssetDatabase.LoadAssetAtPath<Kleidstueck>(p); if (!k) { k = ScriptableObject.CreateInstance<Kleidstueck>(); AssetDatabase.CreateAsset(k, p); neu++; }
                bool weht = Weht(netz); if (weht) grenzen.Expand(.5f); k.netz = netz; k.knochen = knochen; k.wurzel = wurzel; k.grenzen = grenzen; k.weht = weht; EditorUtility.SetDirty(k); da.Add(name); drei[name] = netz.GetIndexCount(0) / 3;
            }
        }
        /// Trägt eine Ecke Wind (Alpha der Eckenfarbe)?
        static bool Weht(Mesh m)
        {
            using var d = MeshUtility.AcquireReadOnlyMeshData(m); if (!d[0].HasVertexAttribute(VertexAttribute.Color)) return false;
            using var c = new NativeArray<Color32>(d[0].vertexCount, Allocator.Temp); d[0].GetColors(c); foreach (var x in c) if (x.a > 5) return true; return false;
        }
        static Kleiderverzeichnis Verzeichnis(List<string> log)
        {
            if (!File.Exists(Kunst + "verzeichnis.json")) { log.Add("Ausrüstung: Kunst/ruestung/verzeichnis.json fehlt"); return null; } const string p = Aus + "Verzeichnis.asset"; var v = AssetDatabase.LoadAssetAtPath<Kleiderverzeichnis>(p); if (!v) { v = ScriptableObject.CreateInstance<Kleiderverzeichnis>(); AssetDatabase.CreateAsset(v, p); }
            var alt = v.stoff; JsonUtility.FromJsonOverwrite(File.ReadAllText(Kunst + "verzeichnis.json"), v); v.name = "Verzeichnis"; v.stoff = alt; EditorUtility.SetDirty(v); return v;
        }
        /// Trägt diese Waffenfamilie die Beigabe? Für Figurenbau.
        public static bool Paar(string waffe) => Familie(waffe)?.beigabe == "paar";
        /// Haltung einer Waffenfamilie (stab, hand, links, arm, haende, schwebt) oder null. Für Figurenbau.
        public static string Haltung(string waffe) => Familie(waffe)?.haltung;
        static Kleiderverzeichnis.Familie Familie(string waffe) { if (waffe == null || !File.Exists(Kunst + "verzeichnis.json")) return null; var v = ScriptableObject.CreateInstance<Kleiderverzeichnis>(); JsonUtility.FromJsonOverwrite(File.ReadAllText(Kunst + "verzeichnis.json"), v); var f = v.F(waffe); Object.DestroyImmediate(v); return f; }
        public static GameObject Waffe(string name) => AssetDatabase.LoadAssetAtPath<GameObject>($"{Modelle}W_{name}_1.fbx");

        /// Der eine Stoff aller Teile, mit den 16 Werkstoffen als Bildfeldern
        public static Material Stoff(List<string> log)
        {
            Directory.CreateDirectory(Stoffe); var s = Shader.Find("Nachtjahre/Pracht"); if (!s) { log.Add("Shader fehlt: Nachtjahre/Pracht"); return null; } const string p = Stoffe + "Pracht.mat"; var m = AssetDatabase.LoadAssetAtPath<Material>(p); if (!m) { m = new Material(s); AssetDatabase.CreateAsset(m, p); } m.shader = s;
            m.SetTexture("_Farben", Bogen("farbe", false, log)); m.SetTexture("_Normalen", Bogen("normal", true, log)); m.SetTexture("_Masken", Bogen("maske", true, log)); m.SetTexture("_Ranke", Ranke(log)); m.enableInstancing = false; EditorUtility.SetDirty(m); return m;
        }
        static Texture2D Lies(string n, bool linear, List<string> log) { string q = Kunst + n + ".png"; if (!File.Exists(q)) { log.Add("Bild fehlt: " + q); return null; } var t = new Texture2D(2, 2, TextureFormat.RGBA32, false, linear); t.LoadImage(File.ReadAllBytes(q)); return t; }
        static bool Frisch(string ziel, string n) => File.Exists(ziel) && (!File.Exists(Kunst + n + ".png") || File.GetLastWriteTimeUtc(ziel) > File.GetLastWriteTimeUtc(Kunst + n + ".png"));
        static Texture2DArray Bogen(string n, bool linear, List<string> log)
        {
            string p = $"{Stoffe}{n}.asset"; if (Frisch(p, n) && AssetDatabase.LoadAssetAtPath<Texture2DArray>(p) is { } da && da) return da; var q = Lies(n, linear, log); if (!q) return null; if (q.width != Feld * 4 || q.height != Feld * 4) { log.Add($"Bild {n}: {q.width}×{q.height}, erwartet {Feld * 4}²"); return null; }
            var a = new Texture2DArray(Feld, Feld, 16, TextureFormat.BC7, true, linear) { name = n, wrapMode = TextureWrapMode.Repeat, filterMode = FilterMode.Bilinear, anisoLevel = 4 };
            for (int k = 0; k < 16; k++) { var t = new Texture2D(Feld, Feld, TextureFormat.RGBA32, true, linear); t.SetPixels(q.GetPixels(k % 4 * Feld, k / 4 * Feld, Feld, Feld)); t.Apply(true); EditorUtility.CompressTexture(t, TextureFormat.BC7, TextureCompressionQuality.Normal); for (int l = 0; l < t.mipmapCount; l++) a.SetPixelData(t.GetPixelData<byte>(l), l, k); Object.DestroyImmediate(t); }
            a.Apply(false, false); Object.DestroyImmediate(q); return Sichere(a, p);
        }
        static Texture2D Ranke(List<string> log)
        {
            const string p = Stoffe + "ranke.asset"; if (Frisch(p, "ranke") && AssetDatabase.LoadAssetAtPath<Texture2D>(p) is { } da && da) return da; var q = Lies("ranke", true, log); if (!q) return null;
            var t = new Texture2D(q.width, q.height, TextureFormat.RGBA32, true, true) { name = "ranke", wrapModeU = TextureWrapMode.Repeat, wrapModeV = TextureWrapMode.Clamp, anisoLevel = 4 }; t.SetPixels(q.GetPixels()); t.Apply(true); EditorUtility.CompressTexture(t, TextureFormat.BC7, TextureCompressionQuality.Normal); Object.DestroyImmediate(q); return Sichere(t, p);
        }
        static T Sichere<T>(T t, string p) where T : Texture
        {
            using (var so = new SerializedObject(t)) if (so.FindProperty("m_IsReadable") is { } l) { l.boolValue = false; so.ApplyModifiedPropertiesWithoutUndo(); }
            AssetDatabase.DeleteAsset(p); AssetDatabase.CreateAsset(t, p); AssetDatabase.SaveAssetIfDirty(t); return t;
        }

        /// Fehlt etwas, das die Garderobe rufen könnte? Dazu die Dreiecke je Held bei voller Pracht.
        static void Pruefe(Kleiderverzeichnis v, HashSet<string> da, Dictionary<string, long> drei, List<string> log)
        {
            string[] teile = { "ruestung", "helm", "schultern", "handschuhe", "guertel", "stiefel" }, formen = { "platte", "leder", "tuch" }, umhang = { "segel", "feder", "pelz" }; void Soll(string n) { if (!da.Contains(n)) log.Add("Teil fehlt: " + n); }
            foreach (var k in v.klassen.Select(k => k.koerper).Distinct()) { foreach (var n in new[] { "leib", "schuh", "haut_voll", "haut_ohne" }) Soll($"{k}_{n}"); for (int p = 1; p <= 4; p++) { foreach (var t in teile) foreach (var f in formen) Soll($"{k}_{t}_{f}_{p}"); foreach (var u in umhang) Soll($"{k}_umhang_{u}_{p}"); foreach (var f in v.familien) { if (f.haltung == "haende") Soll($"{k}_waffe_{f.name}_{p}"); if (f.beigabe == "koecher") Soll($"{k}_waffe_koecher_{p}"); } } }
            for (int p = 1; p <= 4; p++) foreach (var f in v.familien) { if (f.haltung != "haende") Soll($"waffe_{f.name}_{p}"); if (f.beigabe == "schild") Soll($"waffe_schild_{p}"); }
            foreach (var k in v.klassen)
            {
                foreach (var n in new[] { "kleid", "haar_offen", "haar_offen_helm", "haar_umhang", "haar_umhang_helm" }) Soll($"{k.name}_{n}"); if (k.beiwerk) { Soll(k.name + "_beiwerk"); Soll(k.name + "_beiwerk_voll"); if (k.schulter) Soll(k.name + "_schulter"); if (k.kopf) Soll(k.name + "_kopf"); } if (k.gesicht) foreach (var n in new[] { "haut_voll", "haut_ohne", "augen" }) Soll($"{k.name}_{n}"); if (k.arme) foreach (var n in new[] { "leib", "haut_arme", "haut_arme_ohne" }) Soll($"{k.name}_{n}"); if (v.F(k.waffe) == null) log.Add($"{k.name}: Waffe {k.waffe} unbekannt");
                long D(string n) => drei.TryGetValue(n, out var x) ? x : 0; string q = k.koerper + "_"; long s = D(q + "leib") + D((k.gesicht ? k.name + "_" : q) + (k.stil == "tuch" ? "haut_voll" : "haut_ohne")) + D(k.name + "_augen") + D(k.name + (k.stil == "tuch" ? "_haar_umhang" : "_haar_umhang_helm")) + teile.Sum(t => D($"{q}{t}_{k.stil}_4")) + D($"{q}umhang_{k.umhang}_4") + D(k.name + "_beiwerk_voll") + (k.stil == "tuch" ? D(k.name + "_kopf") : 0), w = D($"waffe_{k.waffe}_4") + D($"{q}waffe_{k.waffe}_4"); log.Add($"{k.name}: {s} Dreiecke voll gerüstet, Waffe {w}");
            }
        }
    }
}
