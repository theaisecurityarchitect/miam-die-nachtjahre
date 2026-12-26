using UnityEditor;
using UnityEngine;

namespace Nachtjahre.Bau
{
    /// Importeinstellungen für die gemalten Symbole (Kunst/blender/symbol.py). BC7 läuft auf Mac und Linux.
    public class Symbolbau : AssetPostprocessor
    {
        public const string Ordner = "Assets/Nachtjahre/Resources/Symbole/";
        public override uint GetVersion() => 1;
        void OnPreprocessTexture()
        {
            if (!assetPath.StartsWith(Ordner)) return; var t = (TextureImporter)assetImporter; t.textureType = TextureImporterType.Default; t.sRGBTexture = true; t.alphaSource = TextureImporterAlphaSource.FromInput; t.alphaIsTransparency = true;
            t.mipmapEnabled = true; t.streamingMipmaps = false; t.mipmapFilter = TextureImporterMipFilter.KaiserFilter; t.wrapMode = TextureWrapMode.Clamp; t.filterMode = FilterMode.Trilinear; t.anisoLevel = 1; t.npotScale = TextureImporterNPOTScale.None; t.isReadable = false; t.maxTextureSize = 256; t.textureCompression = TextureImporterCompression.CompressedHQ;
            t.SetPlatformTextureSettings(new TextureImporterPlatformSettings { name = "Standalone", overridden = true, maxTextureSize = 256, format = TextureImporterFormat.BC7, textureCompression = TextureImporterCompression.CompressedHQ });
        }
    }
}
