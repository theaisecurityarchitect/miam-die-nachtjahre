using System.Linq;
using UnityEditor;
using UnityEngine;

namespace Nachtjahre.Bau
{
    /// Importeinstellungen für Figuren, Bewegungen, Bausatz, Poly Haven und Ton.
    public class Einlesen : AssetPostprocessor
    {
        public const string Fig = "Assets/Nachtjahre/Figuren/", Anim = "Assets/Fremd/Quaternius/", Kit = "Assets/Nachtjahre/Bausatz/", Haven = "Assets/Fremd/PolyHaven/", Klang = "Assets/Nachtjahre/Ton/";
        public override uint GetVersion() => 3;
        void OnPreprocessModel()
        {
            var m = (ModelImporter)assetImporter; bool figur = assetPath.StartsWith(Fig + "F_"), waffe = assetPath.StartsWith(Fig + "W_"), anim = assetPath.StartsWith(Anim), kit = assetPath.StartsWith(Kit), haven = assetPath.StartsWith(Haven); if (!figur && !waffe && !anim && !kit && !haven) return;
            m.importCameras = m.importLights = m.importVisibility = m.importBlendShapes = false; m.importAnimation = anim; m.importNormals = ModelImporterNormals.Import; m.importTangents = ModelImporterTangents.CalculateMikk; m.meshCompression = ModelImporterMeshCompression.Off;
            if (assetPath.StartsWith(Kit + "U_") || assetPath.StartsWith(Kit + "T_")) { m.importNormals = ModelImporterNormals.Calculate; m.normalCalculationMode = ModelImporterNormalCalculationMode.AreaAndAngleWeighted; m.normalSmoothingAngle = 78; } // Findlinge am Fluss und im Wald: rund statt geschliffen
            m.materialImportMode = kit || haven ? ModelImporterMaterialImportMode.ImportViaMaterialDescription : ModelImporterMaterialImportMode.None; if (kit || haven) m.materialLocation = ModelImporterMaterialLocation.InPrefab; m.isReadable = kit; m.generateMeshLods = figur || waffe || haven || assetPath.StartsWith(Kit + "Spinne") || assetPath.StartsWith(Kit + "Krebs") || assetPath.StartsWith(Kit + "Reisser") || assetPath.StartsWith(Kit + "Drache") || assetPath.StartsWith(Kit + "Echse") || assetPath.StartsWith(Kit + "Reitspinne") || assetPath.StartsWith(Kit + "Spiegelspinne") || assetPath.StartsWith(Kit + "Spiegelkoenigin") || assetPath.StartsWith(Kit + "Amme");
            m.animationType = figur || anim ? ModelImporterAnimationType.Human : ModelImporterAnimationType.None; if (figur) m.avatarSetup = ModelImporterAvatarSetup.CreateFromThisModel;
            if (anim) { const string v = Fig + "F_Krieger.fbx"; context.DependsOnArtifact(v); m.animationCompression = ModelImporterAnimationCompression.Optimal; m.avatarSetup = ModelImporterAvatarSetup.CopyFromOther; m.sourceAvatar = AssetDatabase.LoadAllAssetsAtPath(v).OfType<Avatar>().FirstOrDefault(); }
        }
        void OnPreprocessAnimation()
        {
            if (!assetPath.StartsWith(Anim)) return; var m = (ModelImporter)assetImporter; var l = m.defaultClipAnimations; foreach (var c in l) { c.name = c.name[(c.name.LastIndexOf('|') + 1)..]; c.loopTime = c.name.Contains("Loop") || c.name == "Sword_Idle"; c.lockRootRotation = c.lockRootHeightY = c.lockRootPositionXZ = true; c.keepOriginalOrientation = c.keepOriginalPositionY = c.keepOriginalPositionXZ = true; } m.clipAnimations = l;
        }
        void OnPreprocessTexture()
        {
            var t = (TextureImporter)assetImporter; string n = assetPath.ToLowerInvariant(); if (assetPath.StartsWith(Fig)) { bool no = n.EndsWith("_normal.png"); t.textureType = no ? TextureImporterType.NormalMap : TextureImporterType.Default; t.sRGBTexture = !no && !n.EndsWith("_maske.png"); t.maxTextureSize = 1024; }
            else if (assetPath.StartsWith("Assets/Nachtjahre/Stoffe/")) { bool no = n.EndsWith("_normal.png"); t.textureType = no ? TextureImporterType.NormalMap : TextureImporterType.Default; t.sRGBTexture = n.EndsWith("_farbe.png"); t.maxTextureSize = 1024; }
            else if (assetPath.StartsWith(Haven)) { bool no = n.Contains("_nor_gl"); t.textureType = no ? TextureImporterType.NormalMap : TextureImporterType.Default; t.sRGBTexture = n.Contains("_diff"); t.maxTextureSize = n.Contains("/stoffe/") ? 2048 : 512; } else return; t.anisoLevel = 6; t.streamingMipmaps = true; t.textureCompression = TextureImporterCompression.CompressedHQ;
        }
        void OnPreprocessAudio()
        {
            if (!assetPath.StartsWith(Klang)) return; var a = (AudioImporter)assetImporter; bool lang = !assetPath.Contains("/Klang/"); a.forceToMono = !lang; var s = a.defaultSampleSettings; s.loadType = lang ? AudioClipLoadType.Streaming : AudioClipLoadType.DecompressOnLoad; s.compressionFormat = lang ? AudioCompressionFormat.Vorbis : AudioCompressionFormat.ADPCM; s.quality = .72f; a.defaultSampleSettings = s;
        }
    }
}
