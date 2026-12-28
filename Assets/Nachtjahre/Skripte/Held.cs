using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{

    /// Der gespeicherte Held: Haus, Klasse, Stufe, Sterne, Ausrüstung.
    [Serializable] public partial class Held
    {
        public string name = "", haus = "valunas", klasse = "schildwacht";
        public int stufe = 1, glut, halle = 1, tiefste = 1, besiegt; public float ep, spielzeit; public int erzaehlt; public string ort; public int ortStrecke, rueck;
        public List<int> sterne = new() { 0 };
        public List<Stueck> an = new(), rucksack = new();

        public Haus Haus => Daten.I.HausVon(haus);
        public KlasseD Klasse => Daten.I.KlasseVon(klasse);
        public float EpNoetig => Mathf.Round(60 * Mathf.Pow(stufe, 1.55f) + 40);
        public Gebiet Gebiet => szene ?? Daten.I.GebietVon(halle); /// Der Abstieg zählt ab der zweiten Halle weiter (ab = 1) und ist so stark, als lägen keine Akte dazwischen (abzug).
        public int Strecke => halle - Gebiet.von + Gebiet.ab; public int Staerke => halle - Gebiet.abzug; public string Ort => Gebiet.Ort(Strecke);
        public int Punkte => stufe - 1 - (sterne.Count - 1);
        public const int Hoechststufe = 40, RucksackPlatz = 40;


        /// Gibt die Zahl neuer Stufen zurück.
        public int Erfahrung(float e)
        {
            int neu = 0; ep += e;
            while (stufe < Hoechststufe && ep >= EpNoetig) { ep -= EpNoetig; stufe++; neu++; }
            if (stufe >= Hoechststufe) ep = 0;
            return neu;
        }


        // ------------------------------------------------------------ Speichern
        /// Zehn Helden, zehn Plätze. Platz 1 heißt held.json wie früher, dann held-2.json bis held-10.json. Daneben liegt je ein älterer Stand (.alt) und, nach dem Löschen, der letzte Held (.weg).
        public const int Heldenzahl = 10; public static int Platz = 1; [NonSerialized] public int platz;
        static string Pfad(int p) => Path.Combine(Application.persistentDataPath, (Messlauf.An ? "held-messlauf" : Application.isEditor ? "held-editor" : "held") + (p > 1 ? "-" + p : "") + ".json");
        public static bool Belegt(int p) => File.Exists(Pfad(p)) || File.Exists(Pfad(p) + ".alt");
        /// Der erste leere Platz, 0 wenn alle zehn belegt sind.
        public static int Frei() { for (int p = 1; p <= Heldenzahl; p++) if (!Belegt(p)) return p; return 0; }
        public static DateTime Gespielt(int p) { var f = File.Exists(Pfad(p)) ? Pfad(p) : Pfad(p) + ".alt"; return File.Exists(f) ? File.GetLastWriteTime(f) : DateTime.MinValue; }
        /// Datum zurücksetzen, wenn nur eine Einstellung gespeichert wurde und niemand gespielt hat.
        public static void Stelle(int p, DateTime t) { if (t != DateTime.MinValue && File.Exists(Pfad(p))) File.SetLastWriteTime(Pfad(p), t); }
        /// Der zuletzt gespielte lesbare Held. Sein Platz gilt ab jetzt.
        public static Held Zuletzt() { foreach (int p in Enumerable.Range(1, Heldenzahl).Where(Belegt).OrderByDescending(Gespielt)) if (Laden(p) is { } h) { Platz = p; return h; } Platz = Mathf.Max(1, Frei()); return null; }
        public static void Loesche(int p)
        {
            var f = Pfad(p); var q = File.Exists(f) ? f : f + ".alt"; if (File.Exists(q)) { if (File.Exists(f + ".weg")) File.Delete(f + ".weg"); File.Move(q, f + ".weg"); } if (File.Exists(f + ".alt")) File.Delete(f + ".alt");
        }
        public void Speichern()
        {
            if (platz == 0) platz = Platz; var f = Pfad(platz); var tmp = f + ".neu"; MitEigenem(() => { var g = Daten.I.GebietVon(halle); ort = g.id; ortStrecke = halle - g.von + g.ab; File.WriteAllText(tmp, JsonUtility.ToJson(this, true)); });
            // Unter Windows hält ein Virenscanner die Datei manchmal kurz fest. Dann noch zweimal versuchen und zuletzt kopieren: erst die Sicherung, dann der neue Stand.
            for (int i = 0; ; i++)
                try { if (File.Exists(f)) File.Replace(tmp, f, f + ".alt"); else File.Move(tmp, f); return; }
                catch (Exception e) when (e is IOException or UnauthorizedAccessException && File.Exists(tmp)) { if (i < 2) { System.Threading.Thread.Sleep(30); continue; } if (File.Exists(f)) File.Copy(f, f + ".alt", true); File.Copy(tmp, f, true); File.Delete(tmp); return; }
        }
        /// Wer von unten kommt, trägt noch kein Haus im Namen, nur eines, das bürgt. Nach dem fünften Schritt ihres Weges ändert sich das.
        public const string VonUnten = "schattenweberin"; public bool NurVerbuergt => klasse == VonUnten && questSchritt < 5;
        public string Hauszeile(string wer) => NurVerbuergt ? $"{wer}, verbürgt von {Haus.name}" : $"{wer} van {Haus.name}";
        /// Neue Akte verschieben die Hallennummern. Der Ort bleibt, die Nummer zieht nach.
        public void Verschoben()
        {
            // Bis 0.5 waren die Tiefen Hallen endlos. Wer schon tiefer stand, behält seine Halle und findet dort den Weg zurück zu Akt IX.
            if (ort == "hallen" && ortStrecke > 0) { ort = "abstieg"; Merke("akt9_offen"); }
            var g = Daten.I.Ort(ort); if (g == null) return; int um = g.von + ortStrecke - g.ab - halle; if (um == 0) return; halle += um; tiefste = Mathf.Max(tiefste + um, halle); erzaehlt = Mathf.Min(erzaehlt + um, halle);
        }
        /// Die Halle nach dieser. Wer aus dem Abstieg in Akt IX zurückgekehrt ist, kommt danach wieder dort an, wo er war.
        public int Naechste(int h) { var a = Daten.I.Ort("abstieg"); if (rueck <= 0 || h + 1 != a.von) return h + 1; int n = a.von + rueck - a.ab; rueck = 0; return n; }
        public bool KannZurueck => Gebiet.id == "abstieg" && Tat("akt9_offen") && Daten.I.Ort("nandemar") != null;
        public void Zurueck() { rueck = Strecke; halle = Daten.I.Ort("nandemar").von; erzaehlt = halle - 1; taten.Remove("akt9_offen"); }
        public static Held Laden() => Laden(Platz);
        public static Held Laden(int platz)
        {
            foreach (var p in new[] { Pfad(platz), Pfad(platz) + ".alt" })
                try { if (File.Exists(p)) { var h = JsonUtility.FromJson<Held>(File.ReadAllText(p)); if (h != null && h.sterne.Count > 0) { h.platz = platz; h.Verschoben(); h.NachladenKoennen(); h.NachladenAusruestung(); h.NachladenQuest(); h.NachladenNacht(); return h; } } }
                catch (Exception e) { Debug.LogWarning("Spielstand nicht lesbar: " + e.Message); }
            return null;
        }
    }

}
