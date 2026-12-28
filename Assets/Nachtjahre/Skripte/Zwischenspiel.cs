using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Eine Tür von unten: die Schlundpforte im Jahr 3041, zwischen der Halle der Spiegel und Ungwemar. Kein Kampf, keine eigene Hallennummer.
    /// Die Szene gehört zur Halle nach den Spiegeln und steht so lange davor, bis der Held sich entschieden hat (mantel_).
    public partial class Held
    {
        [NonSerialized] Gebiet szene; public bool InSzene => szene != null;
        /// Steht als Nächstes eine Szene statt einer Halle? Jedes Mal beim Betreten gefragt, auch beim Gast, der die Entscheidungen des Wirts bekommt.
        public void SucheSzene()
        {
            szene = null; var v = Daten.I.Ort("spiegel"); if (Entschieden("mantel")) { Befreie(); return; } if (v == null || halle != v.von + 1) return; var g = Daten.I.GebietVon(halle);
            szene = new Gebiet { id = "pforte", akt = v.akt, jahr = "Im Jahr 3041", vorsilbe = "N_", feinde = "schlund", von = g.von, ab = g.ab, abzug = g.abzug, zahl = 1, orte = new[] { "Die Schlundpforte" }, ziel = "Vor der Mauer steht jemand.", zielkopf = "Die Pforte", entzuenden = "Das Wachfeuer entzünden", rasten = "Am Wachfeuer rasten", erwachen = "Am Wachfeuer erwachen", halten = "", torOffen = "", torText = new[] { "" }, zweig = new[] { "", "" }, rest = new[] { "", "" }, sieg = new[] { "" }, siegText = new[] { "" }, weiter = new[] { "Hinuntergehen" },
                musik = "Musik Nachtwache", musikBoss = "Musik Nachtwache", klang = "Tiefenwind", schritt = "Schritt", stimmeAnfang = new[] { "Stimme Pforte" }, textAnfang = new[] { "Seit die Mauer steht, hat die Wache an der Pforte nur den Wind gehört. In dieser Nacht hört sie Schritte, und die kommen von unten. Es ist eine Einzelne. Sie geht so, dass man sie hören muss." }, stimmeBoss = new[] { "" }, textBoss = new[] { "" }, stimmeSieg = new[] { "" }, textSieg = new[] { "" } };
        }
        /// Was ein Mitspieler zu hören bekommt, der erst nach der Entscheidung kommt: noch keine, sonst baut er schon die nächste Halle.
        public List<string> TatenFuerGast => InSzene ? taten.Where(t => !t.StartsWith("mantel_", StringComparison.Ordinal)).ToList() : taten;

        // ------------------------------------------------------------ Die Schattenweberin
        /// Frei für alle zehn Plätze, sobald ein Held auf diesem Gerät mit Morniel gesprochen hat. Editor und Messlauf merken es sich getrennt.
        static string Merker => "vonunten" + (Messlauf.An ? "-messlauf" : Application.isEditor ? "-editor" : ""); static bool gesucht;
        public static bool VonUntenFrei
        {
            get
            {
                if (PlayerPrefs.GetInt(Merker, 0) == 1) return true; if (gesucht) return false; gesucht = true;
                for (int p = 1; p <= Heldenzahl; p++) try { if (File.Exists(Pfad(p)) && File.ReadAllText(Pfad(p)).Contains("\"mantel_")) { Befreie(); return true; } } catch (Exception e) when (e is IOException or UnauthorizedAccessException) { }
                return false;
            }
        }
        /// true: Es ist neu.
        public static bool Befreie() { if (PlayerPrefs.GetInt(Merker, 0) == 1) return false; PlayerPrefs.SetInt(Merker, 1); PlayerPrefs.Save(); return true; }
        public static bool Waehlbar(KlasseD k) => k.frei || k.id == VonUnten && VonUntenFrei;
    }

    public partial class Spiel
    {
        // ------------------------------------------------------------ Schnee über der Pforte
        static void Pfortenlicht()
        {
            RenderSettings.ambientSkyColor = new Color(.24f, .30f, .42f); RenderSettings.ambientEquatorColor = new Color(.17f, .20f, .27f); RenderSettings.ambientGroundColor = new Color(.13f, .15f, .19f); RenderSettings.fogColor = I.kamera.backgroundColor = new Color(.075f, .095f, .130f); RenderSettings.fogStartDistance = 16; RenderSettings.fogEndDistance = 46;
            I.mond.color = new Color(.74f, .84f, 1f); I.mond.intensity = 1.05f; I.mond.transform.rotation = Quaternion.Euler(48, 128, 0);
        }
        void Flocken(float dt, Vector3 p)
        {
            for (float n = dt * 46; n > 0; n--) { if (Random.value > n) break; var q = Random.insideUnitCircle * 12; Wirkung.Glut(p + new Vector3(q.x, Random.Range(1f, 6.5f), q.y), new Color(.80f, .88f, 1f) * 1.3f, 1, .35f, .15f, 3.4f, -.75f); }
        }

        // ------------------------------------------------------------ Morniel
        Begegnung vorDerMauer;
        void Zwischenspiel()
        {
            hallen.tor.Oeffne(); ui.Titelkarte(Ge.akt, $"{Ge.jahr} · {held.Ort}"); if (Netz.Gast) return; Spaeter(4.6f, () => ui.Hinweis(Ge.ziel)); Spaeter(1.2f, () => ui.Lies(Ge.stimmeAnfang[0], Ge.textAnfang[0]));
            var m = Mutterraum.Mitte + hallen.ringSeite * 6.2f; vorDerMauer = Begegnung.Stelle("Morniel", "StehenOffen", m, "Mit der Frau vor der Mauer sprechen", "Die Frau vor der Mauer",
                "Sie hält dir die leeren Hände hin, damit du sie zählen kannst. Auf ihrem Haar liegt Schnee, und sie sieht immer wieder nach oben, um herauszufinden, wer ihn wirft. „Ich heiße Morniel“, sagt sie. „Du hast in der Nacht der Fäden etwas erschlagen und geglaubt, das wäre sie. Was du erschlagen hast, war eine Hand von ihr.“",
                new[] { "„Wie tötet man sie dann?“" }, _ => Binden());
            bool gesagt = false; Jeden(3600, _ => { if (gesagt || !vorDerMauer || !held.Tat("mauer_spalt")) return; if (!Kaempe.Alle.Exists(k => (k.transform.position - m).sqrMagnitude < 90)) return; gesagt = true; ui.Lies("Stimme Morniel1", "„Meine Mutter hat durch deinen Spalt den Himmel gesehen. Eine Handbreit. Sie hat mir nie gesagt, welche Farbe er hatte.“"); });
        }
        void Binden() => ui.Frage("Morniel", "„Gar nicht. Man kann sie nur binden“, sagt sie. „Das habt ihr einmal getan. Aber eure alten Siegel waren nur Feuer und Licht, und Dunkelheit frisst Licht. Sie hatte alle Zeit der Welt, und sie hatte Hunger.“ Sie sagt es ohne Vorwurf, wie jemand, der erklärt, warum ein Dach undicht ist.", new[] { "„Was hat gefehlt?“" }, _ => Bleiben());
        void Bleiben() => ui.Frage("Morniel", "„Eine von uns. Die Dunkelheit muss selbst im Siegel stecken, und jemand muss sie dort halten. Eine, die freiwillig bleibt.“ Sie wartet, ob du fragst, wer das sein soll. Du fragst nicht. Sie friert, und sie hat keine Ahnung, dass man das so nennt.", new[] { "Ihr den Mantel geben", "Die Waffe oben lassen" }, n =>
        {
            held.Merke(n == 0 ? "mantel_gegeben" : "mantel_waffe"); if (n == 0) ui.Lies("Stimme Morniel2", "„Der ist warm“, sagt sie, als wäre es eine Anklage."); else ui.Lies("Stimme Morniel3", "„Gut“, sagt sie. „Eine von uns sollte aufpassen.“"); Sichern(); Melde(Anlass.Szene); Szenenende();
        });
        /// Der Weg hinunter ist offen, und wer von unten kommt, darf jetzt mitspielen. Läuft bei jedem.
        void Szenenende() { sieg = true; bool neu = Held.Befreie(); Spaeter(4.5f, () => { SetzeAbgang(); if (neu) ui.Titelkarte("Die Schattenweberin", "Du kannst sie jetzt bei jedem neuen Helden wählen"); else ui.Hinweis("Der Weg nach unten ist offen"); }); }
    }

    public partial class Hallen
    {
        bool Pforte => plan == "pforte";
        /// Schnee auf allem, was flach ist. Er liegt auch vor den Mauern.
        void Schnee()
        {
            var g = GameObject.CreatePrimitive(PrimitiveType.Plane); g.name = "Schnee"; DestroyImmediate(g.GetComponent<Collider>()); g.transform.SetParent(transform, false); g.transform.localPosition = new Vector3(N, .035f, N); g.transform.localScale = new Vector3(26, 1, 26); var r = g.GetComponent<MeshRenderer>(); schnee = new Material(Bestand.I.aschegrund) { name = "Schnee" }; schnee.SetTexture("_GrasMap", Texture2D.whiteTexture); schnee.SetTexture("_ErdeMap", Texture2D.whiteTexture); schnee.SetColor("_GrasTon", new Color(.50f, .56f, .66f)); schnee.SetColor("_ErdeTon", new Color(.42f, .48f, .59f)); schnee.SetColor("_KiesTon", new Color(.95f, 1.02f, 1.2f)); schnee.SetFloat("_Kies", .25f); schnee.SetFloat("_Nass", 0); r.sharedMaterial = schnee; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        }
        Material schnee;
    }
}
