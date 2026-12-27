using System;
using System.Collections;
using System.Diagnostics;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using System.Threading.Tasks;
using UnityEngine;
using UnityEngine.Networking;

namespace Nachtjahre
{
    /// Neue Fassungen aus dem Spiel holen: bei GitHub nachsehen, laden, Prüfsumme vergleichen, austauschen, neu starten.
    /// Spielstände liegen woanders und bleiben unberührt. Klappt der Austausch hier nicht (Ordner gesperrt), öffnet sich die Seite im Browser.
    [Unity.Scripting.LifecycleManagement.AutoStaticsCleanup] public class Aktualisierung : MonoBehaviour
    {
        public enum Stand { Nichts, Sucht, Aktuell, Da, Laedt, Prueft, Bereit, Fehler }
        const string Ablage = "theaisecurityarchitect/miam-die-nachtjahre", Quelle = "https://api.github.com/repos/" + Ablage + "/releases/latest", Seite = "https://github.com/" + Ablage + "/releases/latest", Laden = "https://github.com/" + Ablage + "/releases/download/";
        [Serializable] class Datei { public string name, digest, browser_download_url; public long size; }
        [Serializable] class Ausgabe { public string tag_name; public Datei[] assets; }

        public static Stand Ist { get; private set; } public static string Neu { get; private set; } = ""; public static string Grund { get; private set; } = ""; public static float Anteil { get; private set; } public static int Groesse => datei == null ? 0 : (int)(datei.size / 1000000);
        /// Beim Start nachsehen? Steht in den Einstellungen.
        public static bool Suchen { get => PlayerPrefs.GetInt("updates", 1) == 1; set { PlayerPrefs.SetInt("updates", value ? 1 : 0); if (value) Beginne(); } }
        static Aktualisierung i; static Datei datei; static UnityWebRequest netz; static bool halt; static string bereitet;
        /// Nur zum Prüfen: „-updatequelle file:///…/ausgabe.json“ liest die Angaben aus einer Datei, „-updatejetzt“ läuft ohne Klick durch.
        static string Probe { get { var a = Environment.GetCommandLineArgs(); int n = Array.IndexOf(a, "-updatequelle"); return n >= 0 && n + 1 < a.Length && a[n + 1].StartsWith("file://") ? a[n + 1] : null; } }
        static bool Windows => Application.platform == RuntimePlatform.WindowsPlayer; static bool Mac => Application.platform == RuntimePlatform.OSXPlayer; static bool Linux => Application.platform == RuntimePlatform.LinuxPlayer;

        /// Der Ordner des Spiels, am Mac die App selbst
        static string Ort => Path.GetDirectoryName(Application.dataPath); static string Daneben => Path.GetDirectoryName(Ort); 
        /// Unter Windows nicht bei den Spielständen: Die liegen in LocalLow, und was von dort startet, darf nichts installieren.
        static string Werkstatt => Windows ? Path.Combine(Path.GetTempPath(), "Nachtjahre-Aktualisierung") : Path.Combine(Application.persistentDataPath, "Aktualisierung");
        /// Liegt neben dem Spiel, damit das Umbenennen sofort geht
        static string Neubau => Path.Combine(Mac ? Daneben : Ort, ".nachtjahre-neu"); static string Altbau => Path.Combine(Mac ? Daneben : Ort, ".nachtjahre-alt");
        static bool Installiert => Windows && File.Exists(Path.Combine(Ort, "unins000.exe")); static bool UnterSteam => !string.IsNullOrEmpty(Environment.GetEnvironmentVariable("SteamGameId"));
        static string Paket => Mac ? "Nachtjahre-Mac.dmg" : Linux ? "Nachtjahre-Linux.tar.gz" : Installiert ? "Nachtjahre-Windows-Setup.exe" : "Nachtjahre-Windows.zip";

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Start_() { if (Application.isEditor || Messlauf.An) return; Task.Run(Kehre(Neubau, Altbau, Werkstatt)); if (Suchen || Probe != null) Beginne(); }
        /// Reste der letzten Aktualisierung
        static Action Kehre(params string[] orte) => () => { foreach (var o in orte) try { if (Directory.Exists(o)) Directory.Delete(o, true); } catch (Exception) { } };

        static void Beginne() { if (Application.isEditor || Ist is Stand.Sucht or Stand.Da or Stand.Laedt or Stand.Prueft or Stand.Bereit) return; if (!i) { i = new GameObject("Aktualisierung").AddComponent<Aktualisierung>(); DontDestroyOnLoad(i.gameObject); } i.StartCoroutine(i.Suche()); }
        public static void SieheNach() => Beginne();

        IEnumerator Suche()
        {
            Ist = Stand.Sucht; Grund = ""; using var w = UnityWebRequest.Get(Probe ?? Quelle); w.timeout = 15; w.SetRequestHeader("User-Agent", "Nachtjahre"); if (Probe == null) w.SetRequestHeader("Accept", "application/vnd.github+json"); yield return w.SendWebRequest();
            if (w.result != UnityWebRequest.Result.Success) { Ist = Stand.Nichts; Grund = "GitHub ist gerade nicht erreichbar"; yield break; } // ohne Netz einfach weiterspielen
            Ausgabe a = null; try { a = JsonUtility.FromJson<Ausgabe>(w.downloadHandler.text); } catch (Exception) { }
            if (a?.assets == null || !Version.TryParse((a.tag_name ?? "").TrimStart('v'), out var da) || !Version.TryParse(Application.version, out var ist)) { Ist = Stand.Nichts; yield break; }
            datei = a.assets.FirstOrDefault(x => x.name == Paket); if (da <= ist || datei == null) { Ist = Stand.Aktuell; yield break; } Neu = da.ToString(); Ist = Stand.Da; if (Probe != null && Environment.GetCommandLineArgs().Contains("-updatejetzt")) Weiter();
        }

        /// Der Knopf im Titel: laden, abbrechen oder neu starten, je nach Stand
        public static void Weiter()
        {
            switch (Ist)
            {
                case Stand.Da: case Stand.Fehler: if (!Schreibbar()) { Application.OpenURL(Seite); return; } i.StartCoroutine(i.Lade()); break;
                case Stand.Laedt: halt = true; netz?.Abort(); break;
                case Stand.Bereit: Tausche(); break;
            }
        }
        /// macOS startet frisch geladene Apps aus einem schreibgeschützten Zwischenort, bis man sie nach „Programme“ zieht.
        static bool Schreibbar()
        {
            if (Ort.Contains("/AppTranslocation/") || Ort.StartsWith("/Volumes/")) return false; try { var p = Path.Combine(Mac ? Daneben : Ort, ".nachtjahre-probe"); File.WriteAllText(p, ""); File.Delete(p); return true; } catch (Exception) { return Installiert; }
        }

        IEnumerator Lade()
        {
            Ist = Stand.Laedt; Anteil = 0; halt = false; Grund = ""; var d = datei; string ziel = Path.Combine(Werkstatt, d.name); string sha = d.digest != null && d.digest.StartsWith("sha256:") ? d.digest.Substring(7) : null;
            if (sha == null || Probe == null && !d.browser_download_url.StartsWith(Laden)) { Schief("Die Angaben zur neuen Fassung sind unvollständig"); yield break; } try { Directory.CreateDirectory(Werkstatt); if (new DriveInfo(Werkstatt).AvailableFreeSpace < d.size * 4) { Schief("Zu wenig Platz auf der Platte"); yield break; } } catch (Exception) { }
            netz = new UnityWebRequest(d.browser_download_url, "GET", new DownloadHandlerFile(ziel) { removeFileOnAbort = true }, null); netz.SetRequestHeader("User-Agent", "Nachtjahre"); netz.SendWebRequest(); ulong zuletzt = 0; float still = 0;
            while (!netz.isDone) { Anteil = Mathf.Clamp01(netz.downloadedBytes / (float)d.size); if (netz.downloadedBytes != zuletzt) { zuletzt = netz.downloadedBytes; still = 0; } else if ((still += Time.unscaledDeltaTime) > 45) netz.Abort(); yield return null; }
            bool gut = netz.result == UnityWebRequest.Result.Success; netz.Dispose(); netz = null; if (halt) { Ist = Stand.Da; yield break; } if (!gut) { Schief("Die Verbindung ist abgerissen"); yield break; }
            Ist = Stand.Prueft; string ort = Ort, neubau = Neubau, werk = Werkstatt; bool mac = Mac, linux = Linux, inst = Installiert; var t = Task.Run(() => { if (Summe(ziel) != sha.ToLowerInvariant()) throw new Exception("Die Datei ist beschädigt angekommen"); if (!inst) Packe(ziel, neubau, werk, mac, linux); }); while (!t.IsCompleted) yield return null;
            if (t.IsFaulted) { UnityEngine.Debug.LogWarning("Aktualisierung: " + t.Exception); Schief(t.Exception?.InnerException?.Message is { Length: < 60 } m ? m : "Auspacken ging nicht"); yield break; }
            bereitet = ziel; Ist = Stand.Bereit; if (Probe != null && Environment.GetCommandLineArgs().Contains("-updatejetzt")) Tausche();
        }
        static void Schief(string warum) { Grund = warum; Ist = Stand.Fehler; }
        static string Summe(string p) { using var s = SHA256.Create(); using var f = File.OpenRead(p); return string.Concat(s.ComputeHash(f).Select(b => b.ToString("x2"))); }

        /// Legt die neue Fassung fertig ausgepackt neben die alte
        static void Packe(string paket, string neu, string werk, bool mac, bool linux)
        {
            if (Directory.Exists(neu)) Directory.Delete(neu, true); Directory.CreateDirectory(neu);
            if (linux) { Rufe("tar", 0, "-xzf", paket, "-C", neu, "--strip-components=1", "--no-same-owner"); if (!File.Exists(Path.Combine(neu, "Nachtjahre.spiel"))) throw new Exception("Das Paket ist unvollständig"); }
            else if (mac)
            {
                string bild = Path.Combine(werk, "bild"); Directory.CreateDirectory(bild); Rufe("/usr/bin/hdiutil", 0, "attach", "-nobrowse", "-readonly", "-noautoopen", "-mountpoint", bild, paket);
                try { Rufe("/usr/bin/ditto", 0, Path.Combine(bild, "Nachtjahre.app"), Path.Combine(neu, "Nachtjahre.app")); } finally { Rufe("/usr/bin/hdiutil", -1, "detach", "-force", bild); }
                Rufe("/usr/bin/codesign", 0, "--verify", "--deep", Path.Combine(neu, "Nachtjahre.app"));
            }
            else
            {
                string wurzel = Path.GetFullPath(neu) + Path.DirectorySeparatorChar; using var z = ZipFile.OpenRead(paket); foreach (var e in z.Entries) { int s = e.FullName.IndexOf('/'); var n = s < 0 ? "" : e.FullName.Substring(s + 1); if (n == "") continue; var p = Path.GetFullPath(Path.Combine(neu, n)); if (!p.StartsWith(wurzel)) throw new Exception("Das Paket ist fehlerhaft"); if (n.EndsWith("/")) { Directory.CreateDirectory(p); continue; } Directory.CreateDirectory(Path.GetDirectoryName(p)); e.ExtractToFile(p, true); }
                if (!File.Exists(Path.Combine(neu, "Nachtjahre.exe"))) throw new Exception("Das Paket ist unvollständig");
            }
        }
        static void Rufe(string was, int soll, params string[] args) { var i = new ProcessStartInfo(was) { UseShellExecute = false, CreateNoWindow = true }; foreach (var a in args) i.ArgumentList.Add(a); using var p = Process.Start(i); p.WaitForExit(); if (soll >= 0 && p.ExitCode != soll) throw new Exception($"{Path.GetFileName(was)} meldet {p.ExitCode}"); }

        /// Tauscht und startet neu. Mac und Linux benennen sofort um (offene Dateien stört das nicht), Windows wartet, bis das Spiel zu ist.
        static void Tausche()
        {
            try { if (Windows) FensterTausch(); else { Rueck(); } } catch (Exception e) { UnityEngine.Debug.LogWarning("Aktualisierung: " + e); Schief("Der Austausch ging nicht"); return; }
            Application.Quit();
        }
        static void Rueck()
        {
            // Nur was im Paket liegt, wird ersetzt. Fremde Dateien im Ordner bleiben. Geht etwas schief, kommt das Alte zurück.
            string neu = Neubau, alt = Altbau, hier = Mac ? Daneben : Ort; if (Directory.Exists(alt)) Directory.Delete(alt, true); Directory.CreateDirectory(alt); var getan = new System.Collections.Generic.List<(string ziel, string alt)>();
            try
            {
                foreach (var n in Directory.GetFileSystemEntries(neu)) { var name = Path.GetFileName(n); var ziel = Mac ? Ort : Path.Combine(hier, name); var weg = Path.Combine(alt, name); bool gab = Gibt(ziel); if (gab) Schiebe(ziel, weg); getan.Add((ziel, gab ? weg : null)); Schiebe(n, ziel); }
            }
            catch (Exception) { for (int k = getan.Count - 1; k >= 0; k--) { var (z, a) = getan[k]; if (Gibt(z)) Schiebe(z, Path.Combine(neu, "zurueck" + k)); if (a != null) Schiebe(a, z); } throw; }
            // Unter Steam nicht selbst neu starten: Ohne Steam sieht das Spiel den Controller nicht
            if (UnterSteam) return; string start = Mac ? "/usr/bin/open \"$O\"" : "\"$O/Nachtjahre.x86_64\""; var i = new ProcessStartInfo("/bin/sh") { UseShellExecute = false }; i.ArgumentList.Add("-c"); i.ArgumentList.Add($"while kill -0 $P 2>/dev/null; do sleep 0.3; done; {start} >/dev/null 2>&1 &"); i.Environment["P"] = Process.GetCurrentProcess().Id.ToString(); i.Environment["O"] = Ort; Process.Start(i);
        }
        static bool Gibt(string p) => File.Exists(p) || Directory.Exists(p); static void Schiebe(string a, string b) { if (Directory.Exists(a)) Directory.Move(a, b); else File.Move(a, b); }
        static void FensterTausch()
        {
            // Die Pfade stehen im Skript selbst: Als Umgebungswerte kommen Gedankenstrich und Umlaute drüben kaputt an.
            string P(string p) => p.Replace('/', '\\').Replace("%", "%%"); string ort = P(Ort), nr = Process.GetCurrentProcess().Id.ToString();
            string tu = Installiert ? $"\"{P(bereitet)}\" /SILENT /SUPPRESSMSGBOXES /NORESTART /LOG=\"%TEMP%\\nachtjahre-setup.log\"" : $"robocopy \"{P(Neubau)}\" \"{ort}\" /E /MOVE /R:30 /W:1 >nul";
            var text = $"@echo off\r\nchcp 65001 >nul\r\n:warte\r\ntasklist /FI \"PID eq {nr}\" 2>nul | find \"{nr}\" >nul && (ping -n 2 127.0.0.1 >nul & goto warte)\r\n{tu}\r\nstart \"\" \"{ort}\\Nachtjahre.exe\"\r\n";
            var skript = Path.Combine(Path.GetTempPath(), "nachtjahre-update.cmd"); File.WriteAllText(skript, text, new UTF8Encoding(false)); Process.Start(new ProcessStartInfo("cmd.exe") { UseShellExecute = false, CreateNoWindow = true, WorkingDirectory = Path.GetTempPath(), Arguments = "/c \"\"" + skript + "\"\"" });
        }

        /// Was auf dem Knopf steht. Leer = kein Knopf.
        public static string Text => Ist switch { Stand.Da => $"Fassung {Neu} laden · {Groesse} MB", Stand.Laedt => $"Lädt … {Anteil * 100:0} % · abbrechen", Stand.Prueft => "Wird geprüft und ausgepackt …", Stand.Bereit => UnterSteam ? "Einbauen und beenden" : "Einbauen und neu starten", Stand.Fehler => "Noch einmal versuchen", _ => "" };
        public static string Hinweis => Ist switch { Stand.Da => "Deine Helden bleiben erhalten.", Stand.Bereit when UnterSteam => "Starte das Spiel danach in Steam neu.", Stand.Fehler => Grund + ".", _ => "" };
    }
}
