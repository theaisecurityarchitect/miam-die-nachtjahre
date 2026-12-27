using UnityEditor; using UnityEditor.Build; using UnityEditor.Build.Reporting;
/// Baut die Mac-App. Läuft sie gerade, landet der Bau in Builds/macOS-neu.
public static class Bau {
  const string Fassung = "0.2.0";
  /// Prüfbau, der auch im Hintergrund weiterläuft, damit man ihn ansehen kann, ohne jemanden zu stören
  public static string Probe() { PlayerSettings.runInBackground = true; try { return Baue("Builds/Probe/Nachtjahre.app"); } finally { PlayerSettings.runInBackground = false; } }
  public static string Mac() {
    using var p = System.Diagnostics.Process.Start(new System.Diagnostics.ProcessStartInfo("/usr/bin/pgrep", "-f Builds/macOS/Nachtjahre.app") { UseShellExecute = false, RedirectStandardOutput = true });
    bool offen = p.StandardOutput.ReadToEnd().Trim() != ""; p.WaitForExit();
    PlayerSettings.SetApplicationIdentifier(NamedBuildTarget.Standalone, "miam.nachtjahre");
    PlayerSettings.fullScreenMode = UnityEngine.FullScreenMode.FullScreenWindow; PlayerSettings.resizableWindow = true; PlayerSettings.runInBackground = false;
    string ziel = offen ? "Builds/macOS-neu/Nachtjahre.app" : "Builds/macOS/Nachtjahre.app";
    return Baue(ziel);
  }
  /// Für Steam Deck und Linux. Braucht einmalig das Modul: unity install-modules -e 6000.7.1f1 -m linux-mono
  /// Vor das Spiel kommt ein kleiner Starter, sonst fehlt unter Steam der Controller (docs/16).
  public static string Linux() {
    const string start = "Builds/Linux/Nachtjahre.x86_64", spiel = "Builds/Linux/Nachtjahre.spiel"; System.IO.File.Delete(spiel); System.IO.File.Delete(start);
    string s = Baue(start, BuildTarget.StandaloneLinux64); if (s.StartsWith("FEHL") || s.StartsWith("Modul")) return s;
    System.IO.File.Move(start, spiel); System.IO.File.Copy("Werkzeuge/linux_starter.sh", start); return s;
  }
  /// Für Windows ab 10, 64 Bit. Braucht einmalig das Modul: unity install-modules --editor-version 6000.7.1f1 -m windows-mono
  /// Zuerst DirectX 12, auf älteren Grafikkarten nimmt Unity von selbst DirectX 11.
  public static string Windows() {
    PlayerSettings.SetUseDefaultGraphicsAPIs(BuildTarget.StandaloneWindows64, false); PlayerSettings.SetGraphicsAPIs(BuildTarget.StandaloneWindows64, new[] { UnityEngine.Rendering.GraphicsDeviceType.Direct3D12, UnityEngine.Rendering.GraphicsDeviceType.Direct3D11 });
    PlayerSettings.fullScreenMode = UnityEngine.FullScreenMode.FullScreenWindow; PlayerSettings.resizableWindow = true; PlayerSettings.runInBackground = false;
    return Baue("Builds/Windows/Nachtjahre.exe", BuildTarget.StandaloneWindows64);
  }
  /// Beim Spielen im Editor hängt an der Stufe eine Kopie der Bildeinstellungen. Ist sie zerstört, zeigt die Stufe ins Leere und der Bau meldet einen Fehler.
  static void Vorlagen() {
    int war = UnityEngine.QualitySettings.GetQualityLevel(); var namen = UnityEngine.QualitySettings.names;
    for (int i = 0; i < namen.Length; i++) { UnityEngine.QualitySettings.SetQualityLevel(i, false); if (AssetDatabase.Contains(UnityEngine.QualitySettings.renderPipeline)) continue; string datei = namen[i] == "Hoch" ? "PC" : namen[i]; UnityEngine.QualitySettings.renderPipeline = AssetDatabase.LoadAssetAtPath<UnityEngine.Rendering.RenderPipelineAsset>($"Assets/Settings/{datei}_RPAsset.asset"); }
    UnityEngine.QualitySettings.SetQualityLevel(war, false);
  }
  static string Baue(string ziel, BuildTarget fuer = BuildTarget.StandaloneOSX) {
    if (!BuildPipeline.IsBuildTargetSupported(BuildTargetGroup.Standalone, fuer)) return $"Modul für {fuer} fehlt, nichts gebaut";
    PlayerSettings.bundleVersion = Fassung; Vorlagen(); var s = BuildPipeline.BuildPlayer(new BuildPlayerOptions { scenes = new[] { "Assets/Nachtjahre/Szenen/Nachtjahre.unity" }, locationPathName = ziel, target = fuer }).summary;
    bool da = System.IO.File.Exists(ziel) || System.IO.Directory.Exists(ziel); if (!da || s.totalErrors > 0) return $"FEHLGESCHLAGEN: {ziel} {(da ? "geschrieben" : "fehlt")}, Unity meldet {s.result}, Fehler={s.totalErrors}. Modul erst nach dem Start des Editors installiert? Dann neu starten.";
    return $"{ziel} {s.result} {s.totalSize / (1024 * 1024)} MB {s.totalTime} Fehler={s.totalErrors} Warnungen={s.totalWarnings}";
  }
}
