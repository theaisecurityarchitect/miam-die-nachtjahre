using System.Collections; using System.Collections.Generic; using System.IO; using System.Linq; using UnityEngine;

namespace Nachtjahre
{
    /// Start mit „-messlauf“: Das Spiel stellt sich selbst in die schwersten Kämpfe, misst die Bildzeiten, schreibt messlauf.txt neben den Spielstand und beendet sich.
    /// Der Held des Spielers bleibt unberührt, gemessen wird mit einem eigenen Spielstand.
    public class Messlauf : MonoBehaviour
    {
        public static readonly bool An = !Application.isEditor && System.Environment.GetCommandLineArgs().Contains("-messlauf");
        readonly List<float> bild = new(), karte = new(), cpu = new(); readonly FrameTiming[] zeit = new FrameTiming[1]; readonly List<string> bericht = new();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)] static void Beginne() { if (An) new GameObject("Messlauf").AddComponent<Messlauf>(); }

        void Update()
        {
            bild.Add(Time.unscaledDeltaTime * 1000); FrameTimingManager.CaptureFrameTimings(); if (FrameTimingManager.GetLatestTimings(1, zeit) > 0 && zeit[0].gpuFrameTime > 0) { karte.Add((float)zeit[0].gpuFrameTime); cpu.Add((float)zeit[0].cpuMainThreadFrameTime); }
            var s = Spiel.I; if (s && s.InHalle && s.spieler) s.spieler.leben = s.spieler.maxLeben;
        }
        /// „-messlauf teile“: Was kostet welcher Baustein? Jeder wird für sich abgeschaltet, gemessen in Halle 4 und 8.
        IEnumerator Teile()
        {
            var s = Spiel.I; foreach (var halle in new[] { 4, 8 })
            {
                if (halle > 1) { s.held.halle = halle; s.Betrete(4711); } Grafik.Setze(1, 0, 1, false, false); QualitySettings.vSyncCount = 0; yield return new WaitForSecondsRealtime(4); var rp = QualitySettings.renderPipeline as UnityEngine.Rendering.Universal.UniversalRenderPipelineAsset; var kd = s.kamera.GetComponent<UnityEngine.Rendering.Universal.UniversalAdditionalCameraData>(); var lichter = FindObjectsByType<Light>().Where(l => l.type != LightType.Directional && l.shadows != LightShadows.None).ToArray(); var mond = s.mond.shadows; var filter = rp.upscalingFilter;
                IEnumerator Miss(string was) { yield return new WaitForSecondsRealtime(.7f); karte.Clear(); yield return new WaitForSecondsRealtime(2.5f); var k = karte.OrderBy(x => x).ToArray(); bericht.Add($"Halle {halle} {was,-28} {(k.Length > 0 ? k[k.Length / 2] : 0):0.0} ms"); File.WriteAllLines(Path.Combine(Application.persistentDataPath, "messlauf.txt"), bericht); }
                yield return Miss("alles an"); Dunst.An = false; yield return Miss("ohne Dunst"); Dunst.An = true; var wiese = FindObjectsByType<MeshRenderer>().Where(m => m.name == "Wiese").ToArray(); foreach (var m in wiese) m.enabled = false; yield return Miss($"ohne {wiese.Length} Wiesen"); foreach (var m in wiese) if (m) m.enabled = true; foreach (var l in lichter) l.shadows = LightShadows.None; yield return Miss($"ohne {lichter.Length} Fackelschatten"); foreach (var l in lichter) l.shadows = LightShadows.Soft; s.mond.shadows = LightShadows.None; yield return Miss("ohne Mondschatten"); s.mond.shadows = mond; kd.renderPostProcessing = false; yield return Miss("ohne Nachbearbeitung"); kd.renderPostProcessing = true;
                rp.upscalingFilter = UnityEngine.Rendering.Universal.UpscalingFilterSelection.FSR; yield return Miss("FSR 1 statt STP"); rp.upscalingFilter = filter; var licht = FindObjectsByType<Light>().Where(l => l.type != LightType.Directional && l.enabled).ToArray(); foreach (var l in licht) l.enabled = false; yield return Miss($"ohne alle {licht.Length} Lichter"); foreach (var l in licht) if (l) l.enabled = true;
                var netze = FindObjectsByType<ParticleSystemRenderer>(); foreach (var n in netze) n.enabled = false; yield return Miss("ohne Teilchen"); foreach (var n in netze) if (n) n.enabled = true; var fig = FindObjectsByType<SkinnedMeshRenderer>(); foreach (var n in fig) n.enabled = false; yield return Miss($"ohne {fig.Length} Figuren"); foreach (var n in fig) if (n) n.enabled = true;
            }
        }
        /// „-messlauf tiere“: Was kostet das Fell? Bär und drei Wölfe um den Helden, in jeder Grafikstufe, mit und ohne.
        IEnumerator Tiere()
        {
            var s = Spiel.I; foreach (var g in Gegner.Alle.ToArray()) Destroy(g.gameObject); foreach (int stufe in new[] { 0, 1, 2 })
            {
                Grafik.Setze(stufe, 0, 1, false, false); QualitySettings.vSyncCount = 0; Application.targetFrameRate = -1; foreach (bool mit in new[] { false, true })
                {
                    var da = new List<Wildtier>(); if (mit) for (int i = 0; i < 4; i++) { var w = Wildtier.Baue(i == 0 ? "Baer" : "Wolf", s.hallen.transform, 1); w.transform.SetPositionAndRotation(s.spieler.transform.position + Quaternion.Euler(0, i * 90, 0) * new Vector3(0, 0, 1.9f), Quaternion.Euler(0, i * 90 + 70, 0)); da.Add(w); }
                    yield return new WaitForSecondsRealtime(3); bild.Clear(); karte.Clear(); yield return new WaitForSecondsRealtime(4); var b = bild.OrderBy(x => x).ToArray(); var k = karte.OrderBy(x => x).ToArray(); bericht.Add($"{Grafik.Stufen[stufe],-10} {(mit ? "mit Tieren " : "ohne Tiere ")} {1000 * b.Length / b.Sum():0} Bilder/s, Grafikkarte {(k.Length > 0 ? k[k.Length / 2] : 0):0.0} ms, 99 % unter {b[(int)(b.Length * .99f)]:0.0} ms"); File.WriteAllLines(Path.Combine(Application.persistentDataPath, "messlauf.txt"), bericht);
                    if (mit) { ScreenCapture.CaptureScreenshot(Path.Combine(Application.persistentDataPath, $"messbild{stufe}.png")); yield return new WaitForSecondsRealtime(1); } foreach (var w in da) Wildtier.Gib(w);
                }
            }
        }
        /// „-messlauf kurz [Hallen]“: Startet der fertige Bau? Vier Hallen oder die genannten, je ein Bild und die Bildrate, unter einer Minute.
        IEnumerator Kurz()
        {
            var s = Spiel.I; var wahl = System.Environment.GetCommandLineArgs().SkipWhile(a => a != "kurz").Skip(1).TakeWhile(a => int.TryParse(a, out _)).Select(int.Parse).ToArray(); foreach (int halle in wahl.Length > 0 ? wahl : new[] { 1, 13, 14, 15 })
            {
                if (s.held.halle != halle) { if (halle > 17 && !s.held.Entschieden("mantel")) s.held.Merke("mantel_gegeben"); s.held.halle = halle; s.Betrete(4711); } Grafik.Setze(1, 0, 1, true, false); yield return new WaitForSecondsRealtime(5); bild.Clear(); karte.Clear(); cpu.Clear(); yield return new WaitForSecondsRealtime(3);
                float M(List<float> l) => l.Count > 0 ? l.OrderBy(x => x).ElementAt(l.Count / 2) : 0;
                bericht.Add($"Halle {halle} {1000 * bild.Count / bild.Sum():0} Bilder/s, Mitte {M(bild):0.0} ms, Prozessor {M(cpu):0.0} ms, Grafikkarte {M(karte):0.0} ms, Feinheit {Grafik.Feinheit:0.00}, Feinde {Gegner.Alle.Count}, Fassung {Application.version}"); File.WriteAllLines(Path.Combine(Application.persistentDataPath, "messlauf.txt"), bericht); ScreenCapture.CaptureScreenshot(Path.Combine(Application.persistentDataPath, $"messhalle{halle}.png")); yield return new WaitForSecondsRealtime(1);
            }
        }
        /// „-messlauf hallen“: Fingerabdruck jeder Halle aus einer festen Zahl, in netz-hallen.txt. Muss auf Mac, Windows und Linux gleich sein, sonst stehen im gemeinsamen Spiel die Wände verschieden.
        IEnumerator Fingerabdruck()
        {
            var s = Spiel.I; bericht.Clear(); for (int h = 1; h <= 19; h++) for (int n = 0; n < 3; n++)
            {
                if (h == 18) s.held.Merke("mantel_gegeben"); s.held.halle = h; s.Betrete(4711 + n * 977); yield return null; var g = s.hallen.gitter; uint f = 2166136261; int frei = 0; for (int y = 0; y < 400; y++) for (int x = 0; x < 400; x++) { bool da = g.Frei(x, y); if (da) frei++; f = (f ^ (da ? 1u : 2u)) * 16777619; }
                uint d = 2166136261; foreach (var c in s.hallen.schreine) { d = (d ^ (uint)Mathf.RoundToInt(c.transform.position.x * 4)) * 16777619; d = (d ^ (uint)Mathf.RoundToInt(c.transform.position.z * 4)) * 16777619; } bericht.Add($"{h}/{n} frei {frei} Boden {f:x8} Lichter {d:x8}");
            }
            File.WriteAllLines(Path.Combine(Application.persistentDataPath, "netz-hallen.txt"), bericht);
        }
        /// „-messlauf wirt [Halle]“ öffnet eine Halle über das Internet, „-messlauf gast CODE“ tritt bei. Beide schreiben auf, was sie sehen, in netz-wirt.txt und netz-gast.txt. Die letzte Zeile ist „ok“ oder „FEHLER“.
        IEnumerator Gemeinsam(string code)
        {
            bool wirt = code == null; var datei = Path.Combine(Application.persistentDataPath, wirt ? "netz-wirt.txt" : "netz-gast.txt"); bericht.Clear(); void Sag(string t) { bericht.Add(t); File.WriteAllLines(datei, bericht); } var s = Spiel.I; Grafik.Setze(0, 0, 1, true, false); if (wirt) { if (int.TryParse(System.Environment.GetCommandLineArgs().SkipWhile(a => a != "wirt").Skip(1).FirstOrDefault(), out int h)) { if (h == 18) s.held.Merke("mantel_gegeben"); s.held.halle = h; s.Betrete(4711); } s.OeffneHalle(true); } else Netz.TrittBei(code);
            float t = 0; while (!(Netz.An && Netz.Code != "") && t < 45) { t += Time.unscaledDeltaTime; yield return null; } Sag($"Code {Netz.Code}"); if (!Netz.An) { Sag("FEHLER " + Netz.Fehler + Netz.Lage); yield break; } while (Kaempe.Alle.Count < 2 && t < 150) { t += Time.unscaledDeltaTime; yield return null; }
            bool da = Kaempe.Alle.Count > 1, tot = false; for (int i = 0; da && i < 5; i++) { yield return new WaitForSecondsRealtime(2); if (!Netz.An) { tot = true; break; } var m = Kaempe.Alle.OfType<Mitspieler>().FirstOrDefault(); if (wirt && i == 2) foreach (var g in Gegner.Alle.Take(5).ToArray()) g.Treffe(new Schlag { schaden = 1e7f, von = s.spieler }); Sag($"{i} Halle {s.held.halle}, Feinde {Gegner.Alle.Count(g => !g.tot)}, ich {s.spieler.transform.position}, dort {(m ? m.transform.position.ToString() : "niemand")}, gesendet {Netz.Gesendet / 1024} KB, empfangen {Netz.Empfangen / 1024} KB"); }
            if (da && !Application.isBatchMode) { ScreenCapture.CaptureScreenshot(Path.ChangeExtension(datei, ".png")); yield return new WaitForSecondsRealtime(1); }
            Sag(da && !tot ? "ok" : "FEHLER " + (da ? "abgerissen" : "niemand kam")); if (wirt) yield return new WaitForSecondsRealtime(4); Netz.Verlasse(); yield return new WaitForSecondsRealtime(2);
        }
        IEnumerator Start()
        {
            Application.runInBackground = true; yield return new WaitForSecondsRealtime(2); var s = Spiel.I; bericht.Add($"{SystemInfo.graphicsDeviceName}, {SystemInfo.graphicsDeviceType}, {Screen.width}x{Screen.height}, {Screen.currentResolution.refreshRateRatio.value:0} Hz"); s.NeuerHeld("Messlauf", "ondion", "schildwacht"); s.held.erzaehlt = 99; while (s.held.stufe < Held.Hoechststufe) s.held.Erfahrung(s.held.EpNoetig); // stark genug, um jeden Treffer zu überstehen
            var worte = System.Environment.GetCommandLineArgs(); if (worte.Contains("hallen")) { yield return Fingerabdruck(); Application.Quit(); yield break; } if (worte.Contains("wirt") || worte.Contains("gast")) { yield return Gemeinsam(worte.Contains("wirt") ? null : worte.SkipWhile(a => a != "gast").Skip(1).FirstOrDefault() ?? ""); Application.Quit(); yield break; }
            if (System.Environment.GetCommandLineArgs().Contains("teile")) { yield return Teile(); Application.Quit(); yield break; }
            if (System.Environment.GetCommandLineArgs().Contains("tiere")) { yield return Tiere(); Application.Quit(); yield break; }
            if (System.Environment.GetCommandLineArgs().Contains("kurz")) { yield return Kurz(); Application.Quit(); yield break; }
            // Der Alltag: Bildschirmtakt, die Automatik darf die Feinheit senken
            Grafik.Setze(1, 0, 1, true, false); if (!worte.Contains("schwer")) for (int i = 0; i < 5; i++) { bild.Clear(); karte.Clear(); yield return new WaitForSecondsRealtime(3); var b = bild.OrderBy(x => x).ToArray(); var k = karte.OrderBy(x => x).ToArray(); bericht.Add($"Halle 1 im Takt {QualitySettings.vSyncCount}, nach {3 * i + 3,2} s: {1000 * b.Length / b.Sum():0} Bilder/s, 99 % unter {b[(int)(b.Length * .99f)]:0.0} ms, Grafikkarte {(k.Length > 0 ? k[k.Length / 2] : 0):0.0} ms, Feinheit {Grafik.Feinheit:0.00}"); }
            /* „-messlauf schwer 13 16“: nur die Endkämpfe dieser Hallen */ var nur = worte.SkipWhile(x => x != "schwer").Skip(1).TakeWhile(x => int.TryParse(x, out _)).Select(x => (int.Parse(x), 1)).ToArray();
            foreach (var (halle, stufe) in nur.Length > 0 ? nur : new[] { (1, 0), (1, 1), (2, 1), (5, 1), (7, 1), (8, 0), (8, 1), (8, 2), (9, 1), (10, 1), (11, 1), (12, 1), (16, 1) })
            {
                if (halle > 1 && s.held.halle != halle) { s.held.halle = halle; s.Betrete(4711); var h = s.hallen; foreach (var c in h.schreine) c.brennt = true; h.tor.Oeffne(); s.spieler.transform.position = h.gitter.Schiebe(h.raeume[^1].Mitte + new Vector3(0, 0, -6), .5f); }
                Grafik.Setze(stufe, 0, 1, false, false); QualitySettings.vSyncCount = 0; Application.targetFrameRate = -1; yield return new WaitForSecondsRealtime(5); bild.Clear(); karte.Clear(); yield return new WaitForSecondsRealtime(8);
                var b = bild.OrderBy(x => x).ToArray(); var k = karte.OrderBy(x => x).ToArray(); bericht.Add($"Halle {halle} {Grafik.Stufen[stufe],-10} {1000 * b.Length / b.Sum():0} Bilder/s, Mitte {b[b.Length / 2]:0.0} ms, 99 % unter {b[(int)(b.Length * .99f)]:0.0} ms, Grafikkarte {(k.Length > 0 ? k[k.Length / 2] : 0):0.0} ms, Feinde {Gegner.Alle.Count}{(s.spieler.tot ? ", HELD TOT" : "")}"); File.WriteAllLines(Path.Combine(Application.persistentDataPath, "messlauf.txt"), bericht);
            }
            Application.Quit();
        }
    }
}
