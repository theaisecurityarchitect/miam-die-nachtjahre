using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Akt VII, die Glutzeit: ein Tempel, den Leute unter dem Boden heizen, und ein Grund unter den Tiefen Hallen, in dem niemand Sklave heißt. Licht, Hitze, Begegnungen und ihre Folgen.
    public partial class Spiel
    {
        bool Akt7 => Ge.id is "tempel" or "fron"; bool ImTempel => Ge.id == "tempel"; float atemT, kuehl, hitzeTakt; bool geatmet, hitzeGesagt; public float Hitze { get; private set; }
        static readonly (string ton, string text) Vierhundert = ("Stimme Zeit7", "Die Siegel halten. Die Drachen lehren uns Recht, Feuer und Geduld, und sie verlangen nichts dafür. Erst danken wir ihnen. Dann verneigen wir uns. Nach vierhundert Jahren weiß keiner mehr, wann wir angefangen haben zu knien.");
        static readonly (string ton, string text) Lehrjahre = ("Stimme Zeit8", "Königin Tinwëril baut Hallen der Lehre, und jedes Haus schickt seine Kinder. In den Goblingruben weben Spinnen, die dort nicht hingehören. Die Zwerge räumen ihre tiefsten Stollen und sagen nicht, warum. Wir beten.");
        /// Vor der ersten Nacht des Jahres 3000: was zwischen den Akten geschah, und höchstens ein Satz über das, was der Held getan hat.
        List<(string ton, string text)> Dreitausend()
        {
            var l = new List<(string, string)> { ("Stimme Zeit9", "Hundertfünfzig Jahre lang steht der untere Grund leer. Einer der Drachen ruft die anderen zusammen, und uns sagt niemand, worüber sie reden. Der Rat lagert Wein in den Hallen. Dann kommt eine Nacht ohne Mond.") };
            if (held.Tat("seite_gelesen")) l.Add(("Stimme Nachhall6", "In deinem Haus hat man die Seite gerahmt und in einen Flur gehängt, in den nie jemand geht. Du gehst manchmal hin.")); else if (held.Tat("seite_zerrissen")) l.Add(("Stimme Nachhall7", "Die Seite trägst du immer noch bei dir. Sie ist an den Falten durchsichtig geworden. Die Zahl kann man noch lesen.")); else if (held.Tat("flamme_klein")) l.Add(("Stimme Nachhall8", "In Nandemar brennt am Tor noch immer das kleine Feuer. Keiner weiß mehr, wer es angezündet hat. Es ist das letzte, das in dieser Nacht ausgeht.")); return l;
        }

        // ------------------------------------------------------------ Licht und Luft
        static Color Misch(float r, float g, float b, float r2, float g2, float b2, float k) => Color.Lerp(new Color(r, g, b), new Color(r2, g2, b2), k);
        /// Jahr 2600: Das Licht kommt von unten, und mit jeder Kammer, in der niemand mehr schaufelt, wird es blauer. Jahr 2850: Tageslicht aus Schächten, das nicht bis unten reicht.
        void Glutnacht(bool tempel)
        {
            mondT = 0; Hitze = kuehl = 0; atemT = 14; geatmet = hitzeGesagt = false; if (tempel) { Kuehle(0); mond.transform.rotation = Quaternion.Euler(44, -28, 0); return; }
            RenderSettings.ambientSkyColor = new Color(.13f, .16f, .21f); RenderSettings.ambientEquatorColor = new Color(.11f, .12f, .14f); RenderSettings.ambientGroundColor = new Color(.06f, .06f, .065f); RenderSettings.fogColor = kamera.backgroundColor = new Color(.018f, .021f, .028f); RenderSettings.fogStartDistance = 13; RenderSettings.fogEndDistance = 36; mond.color = new Color(.70f, .80f, 1f); mond.intensity = .75f; mond.transform.rotation = Quaternion.Euler(74, 20, 0);
        }
        void Kuehle(float k)
        {
            RenderSettings.ambientSkyColor = Misch(.20f, .21f, .30f, .17f, .23f, .37f, k); RenderSettings.ambientEquatorColor = Misch(.22f, .18f, .16f, .14f, .16f, .21f, k); RenderSettings.ambientGroundColor = Misch(.17f, .09f, .05f, .07f, .065f, .07f, k); RenderSettings.fogColor = kamera.backgroundColor = Misch(.060f, .038f, .030f, .026f, .036f, .058f, k); RenderSettings.fogStartDistance = 18; RenderSettings.fogEndDistance = Mathf.Lerp(48, 56, k); mond.color = new Color(.72f, .78f, 1f); mond.intensity = Mathf.Lerp(1.0f, 1.45f, k);
        }
        void Glutluft(float dt, Vector3 p)
        {
            if (!Akt7) { Hitze = 0; return; } var w = hallen.werk; var q = Random.insideUnitCircle * 9; if (!ImTempel) { if (Random.value < dt * 3) Wirkung.Glut(p + new Vector3(q.x, Random.Range(.8f, 4f), q.y), new Color(.70f, .72f, .74f), 1, .1f, .05f, 2.6f, -.45f); return; }
            float soll = w.Offen * .2f + w.Flammenstand * .14f; if (Mathf.Abs(kuehl - soll) > .001f) Kuehle(kuehl = Mathf.MoveTowards(kuehl, soll, dt * .12f)); if (Random.value < dt * (9 - 7 * kuehl)) Wirkung.Glut(p + new Vector3(q.x, Random.Range(.1f, 1.4f), q.y), new Color(1f, .52f, .18f), 1, .1f, .10f, 2.4f, .8f);
            EigeneHitze(dt, p, w); if (Netz.Gast || w.Stufe == 0 || mutterDa || sieg) return; atemT -= dt; if (atemT > 0) return; atemT = w.Stufe switch { 3 => Random.Range(16f, 20f), 2 => Random.Range(20f, 25f), _ => Random.Range(26f, 32f) }; using var _ = Funk.In(Funk.Kreis.Welt);
            w.Atme(24 * (1 + .13f * (Gefahr - 1)) * N.schaden); if (!geatmet && hallen.rinnen.Exists(r => r.raum == hallen.RaumBei(p))) { geatmet = true; ui.Hinweis("Unter dem Boden schaufelt jemand. Such die Luke"); }
        }
        /// Jeder trägt seine eigene Hitze. Wer beisammensteht, teilt sie.
        void EigeneHitze(float dt, Vector3 p, Glutwerk w)
        {
            if (spieler.tot) { Hitze = 0; return; } var r = hallen.RaumBei(p); bool heiss = false; if (!mutterDa && !sieg && r != null && r.art is Raumart.Kampf or Raumart.Schatz) foreach (var g in Gegner.Alle) if (g.wach && !g.tot && !g.friedlich && (g.transform.position - p).sqrMagnitude < 260) { heiss = true; break; }
            float um = ImSchreinlicht(p) ? -30 : heiss ? 2 * w.Stufe : -10; Hitze = Mathf.Clamp(Hitze + um * dt, 0, 100); foreach (var k in Kaempe.Alle) if (k is Mitspieler m && !m.tot && (m.transform.position - p).sqrMagnitude < 9) Hitze = Mathf.MoveTowards(Hitze, (Hitze + m.Hitze) / 2, dt * 15);
            if (Hitze < 60) return; using var _ = Funk.In(Funk.Kreis.Held); if (Random.value < dt * (Hitze - 50) * .2f) Wirkung.Glut(spieler.Brust, new Color(1f, .5f, .2f), 1, .5f, .3f, .7f, 1.4f); if (!hitzeGesagt) { hitzeGesagt = true; ui.Hinweis("Du glühst. An einem brennenden Herd kühlst du ab"); }
            if (Hitze < 100) return; Hitze = 60; spieler.Zustand("feuer", 1, spieler.maxLeben * .28f); Wirkung.Glut(spieler.Brust, new Color(1f, .45f, .12f), 18, .6f, .9f, .7f, 2); Ton.Spiele("Zauber_feuer", p); ui.Zahl(spieler.Brust + Vector3.up, "zu heiß", new Color(1f, .6f, .3f), true);
        }
        /// Setzt den eigenen Helden sofort an einen anderen Ort derselben Halle.
        public void Versetze(Vector3 p) { spieler.transform.position = hallen.gitter.Schiebe(p, .5f); fokus = spieler.transform.position; feld = -1; hallen.Decke(p); }
        public void Kammer_offen() { if (!sieg) Ep(60 * (1 + .17f * (Gefahr - 1)) * N.ep); }
        public void Reihe_frei(int n) { if (sieg) return; Ep(90 * (1 + .17f * (Gefahr - 1)) * N.ep); ui.Hinweis(n == 1 ? "Die Kette fällt. Sie gehen heim, mit Lampen" : n == 2 ? "Zwei Reihen sind frei" : n == 3 ? "Drei Reihen sind frei" : "Alle vier Reihen sind frei"); }
        /// In den ersten beiden Räumen mit einer Reihe steht immer einer, der den Takt schlägt.
        void Antreiber_dazu()
        {
            if (Ge.id != "fron") return; for (int i = 0; i < Mathf.Min(2, hallen.zeilen.Count); i++) { var r = hallen.zeilen[i].raum; if (Gegner.Alle.Exists(g => g.raum == r && g.d.verhalten == "antreiber")) continue; Gegner.Setze(Daten.I.Gegner("antreiber"), hallen.FreierOrt(r, 2.5f), r); Gegnerzahl++; }
        }

        // ------------------------------------------------------------ Farben und Zeilen der Häuser
        static readonly string[] MitDienern = { "narendur", "ondion", "falmandil", "sornion", "laurisse", "taurendil", "tarion" }; public static bool HieltDiener(string haus) => Array.IndexOf(MitDienern, haus) >= 0;
        /// Hausklingen tragen die Farben dessen, der hinsieht. Häuser ohne eigene Diener haben auch keine Wachen hier, dann stehen da die von Ondion.
        public static string Klingenfarbe { get { var h = I && I.held != null ? I.held.haus : "ondion"; return Daten.I.HausVon(HieltDiener(h) ? h : "ondion").farbe; } }
        static string Hauszeile(string h) => h switch
        {
            "narendur" => "Nárendur: Träger für die Fackeln der ersten Reihe. Daneben steht in kleiner Schrift: gestellt, nicht gefragt.",
            "ondion" => "Ondion: alle Grabungen seit den Feuerjahren. Eine Seite reicht nicht. Er blättert dreimal um.",
            "nolwen" => "Nólwen: keine Diener. Nur ein Vermerk, wo diese Liste all die Jahre lag. Dein Haus hat den Schlüssel.",
            "falmandil" => "Falmandil: hat dagegen gestimmt. Darunter, in anderer Tinte: Ruderer, geliehen, nicht zurückgegeben.",
            "sornion" => "Sornion: Spurenleser aus dem Grubenvolk, immer zehn. In der Spalte für die Rückkehr steht nichts.",
            "laurisse" => "Laurissë: Dienerschaft, vierhundert, jedes Jahr pünktlich bezahlt. Bezahlt wurde nicht die Dienerschaft.",
            "almaron" => "Almaron: hat dagegen gestimmt. Hat danach die Verletzten geheilt, jedes Jahr, damit sie wieder graben konnten.",
            "taurendil" => "Taurendil: Träger für den Weg in den Wald hinein. Für den Weg hinaus gibt es keine Zeile.",
            "tinwen" => "Tinwen: keine Diener. Vierhundert Halsringe, saubere Arbeit. Es steht keine Unterschrift dabei, im Hammerhaus unterschreibt niemand.",
            "hisiel" => "Hísiel: keine Diener, niemals. Ein Vermerk: Hat bei der Krönung gefragt, ob es jetzt vorbei ist. Man hat Ja gesagt. Das hat genügt.",
            "tarion" => "Tárion: Träger für die Drachenjagd. Die Jagd ist seit dem Frieden vorbei. Die Träger stehen noch da.",
            "serewen" => "Sérewen: keine Diener. Ein Brief liegt bei. Dein Haus wusste davon und bat, nicht erwähnt zu werden. Er hat es erwähnt.",
            "uvanwe" => "Úvanwë: hat vermittelt, zwischen Ondion und den Dienern. Ergebnis: eine Stunde mehr Schlaf. Dein Haus nannte es einen Erfolg.",
            _ => "Valunas: keine Diener. Aber unter jeder der anderen Seiten steht das Siegel der Krone. Geprüft und gesehen."
        };
        /// Was nach der eigenen Antwort geschieht. Nur bei dem, der eröffnet hat.
        [NonSerialized] public Action<float> SeiteFertig;
        /// Jeder sieht die Seite seines eigenen Hauses und entscheidet über sie allein, auch zu Gast.
        public void Seitenfrage()
        {
            bool rede = false; held.MitEigenem(() => rede = held.Tat("rat_rede")); ui.Frage("Die Seite", (rede ? "„Du hast damals im Rat gesprochen“, sagt er. „Ich habe die Redezeit notiert.“ " : "") + $"Er dreht das Buch zu dir und legt den Finger auf eine Zeile.\n\n<i>{Hauszeile(held.haus)}</i>\n\n„Ich habe mir nichts ausgedacht“, sagt er. „Ich habe nur mitgeschrieben. Die Königin wird alles lesen. Nur bei dieser Seite könnte ich verstehen, wenn sie fehlt.“", new Oberflaeche.Antwort[] { new("Sie selbst vorlesen"), new("Sie herausreißen") }, n =>
            {
                held.MitEigenem(() => held.Merke(n == 0 ? "seite_gelesen" : "seite_zerrissen")); string ton = n == 0 ? "Stimme Seite1" : "Stimme Seite2", text = n == 0 ? "Du liest vor dem ganzen Rat, und du fängst mit deinem Haus an. Danach muss keiner mehr so tun, als ginge es um die anderen. Zu Hause ist an diesem Abend dein Stuhl der einzige leere." : "Dreizehn Häuser stehen im Buch, und in der Mitte ist ein Rand aus Papierfetzen. Tinwëril fährt mit dem Finger darüber. Sie fragt nicht, welche Seite fehlt. Sie kann bis vierzehn zählen."; ui.Lies(ton, text); Sichern(); var f = SeiteFertig; SeiteFertig = null; f?.Invoke(Oberflaeche.Lesezeit(ton, text));
            }, null, "haus:" + held.haus);
        }

        // ------------------------------------------------------------ Begegnungen
        /// Wer im Tempel leise war, wird unten schon erwartet.
        void Glutbeginn()
        {
            if (Ge.id != "fron" || !held.Tat("schuerer_gang")) return; var h = hallen; Spaeter(9, () => { if (hallen != h || !h.werk || h.zeilen.Count == 0) return; using var _ = Funk.In(Funk.Kreis.Welt); h.werk.Sage(Was.ReiheFrei, 0); ui.Hinweis("Eine Reihe ist schon gelöst. Jemand hat gesagt, dass du kommst"); });
        }
        void Glutlicht(Schrein s, int flammen)
        {
            if (ImTempel) { if (flammen == 1 && !held.Entschieden("schuerer")) Schuererin(s); else if (flammen == 2 && !held.Entschieden("rat")) Almaron(s); return; }
            if (flammen == 1 && !held.Entschieden("hand")) Haende(s); else if (flammen == 2 && !held.Entschieden("stelle")) ErsteStelle(s);
        }
        void Schuererin(Schrein s) => Rufe("Schuerer", "Stehen", s, "Eine Luke steht einen Spalt offen", "Mit der Schürerin sprechen", "Die Schürerin",
            "Eine Goblinfrau, grau vor Asche, hält die Hände über deinen Herd. „Das ist das erste Feuer hier, das keiner von uns füttern muss“, sagt sie. „Wir sind Diener. So heißt das. Mein Großvater hieß noch anders.“ Durch das Portal sehen euch alle. Durch den Aschegang sieht euch keiner.",
            new[] { "Durch das Portal", "Durch den Aschegang" }, (b, n) =>
            {
                if (n == 0) { held.Merke("schuerer_portal"); ui.Lies("Stimme Schürer1", "Sie gehen mitten durch die Betenden, schwarz bis zu den Augen. Der Gesang bricht ab. Eine Frau hebt ihr Kind hoch, damit es etwas sieht, und lässt es dann wieder herunter."); var o = b.transform.position; b.Geh(spieler.blick); Spaeter(2.2f, () => { if (InHalle && !Kaempe.AlleTot) Hinterhalt(o); }); return; }
                held.Merke("schuerer_gang"); ui.Lies("Stimme Schürer2", "Keiner merkt, dass sie fort sind. Erst am Morgen fragt jemand, warum es im Tempel so kühl ist. „Unter Hísilondë sind noch welche“, sagt die Frau. „Ich sage ihnen, dass du kommst.“"); b.Geh(-spieler.blick);
            });
        void Almaron(Schrein s) => Rufe("Almaron", "Stehen", s, "Almaron sitzt am Herd und friert", "Mit Almaron sprechen", "Almaron",
            "Er hat ein Licht in den Augen, das älter ist als dieser Tempel. „Wir haben schon einmal einem Herrn alles gegeben, weil er uns Licht versprach“, sagt er. „Ich war dabei, und du auch.“ Übermorgen stimmt der Rat ab. Er fragt, ob du mitkommst und etwas sagst.",
            new[] { "„Ich komme mit.“", "„Mir hört dort niemand zu.“" }, (b, n) =>
            {
                if (n == 0) { held.Merke("rat_rede"); ui.Lies("Stimme Rat1", "Du redest nicht lange. Nólwens Schreiber setzt an, deinen Namen aufzuschreiben, und lässt es dann. In der Chronik steht später: Jemand sprach dagegen."); Ep(80 * (1 + .17f * (Gefahr - 1))); }
                else { held.Merke("rat_still"); ui.Lies("Stimme Rat2", "„Mir auch nicht“, sagt Almaron. Er lässt dir seine Decke da und etwas, das ein Kranker ihm geschenkt hat. Dann geht er allein."); for (int i = 0; i < 2; i++) Fund.Wirf(Beute.Wuerfle(Beutestufe + 1, 2 + Fundglueck, 2), b.transform.position); }
                b.Geh(-spieler.blick);
            });
        void Haende(Schrein s) => Rufe("Alte", "Stehen", s, "Eine alte Frau misst etwas an der Wand", "Mit der Alten sprechen", "Die Hände",
            "Im Licht sieht man sie: Hände aus Ruß, Hunderte, die meisten auf Kniehöhe. „Die sind aus den Feuerjahren“, sagt die Alte. „Schreiben durften sie nicht.“ Sie legt ihre Hand auf eine, und sie passt. Dann sieht sie dich an und rückt ein Stück.",
            new[] { "Deine Hand danebenlegen", "Nur das Licht dalassen" }, (b, n) =>
            {
                if (n == 0) { held.Merke("hand_dazu"); ui.Lies("Stimme Hand1", "Der Ruß ist noch weich, nach all der Zeit. Deine Hand ist die einzige in deiner Größe. Die Alte betrachtet sie lange. „Na gut“, sagt sie."); Ep(100 * (1 + .17f * (Gefahr - 1))); }
                else { held.Merke("hand_gelassen"); ui.Lies("Stimme Hand2", "Du stellst das Licht so, dass es auf alle fällt. Sie nickt. „Das ist mehr, als die meisten machen.“ Aus einer Ritze gibt sie dir, was jemand vor langer Zeit dort versteckt hat."); Fund.WirfGlut(70 + Gefahr * 7, b.transform.position); }
                b.Geh(-spieler.blick);
            });
        void ErsteStelle(Schrein s)
        {
            bool eigen = HieltDiener(held.haus); Rufe("Lehrling", "Stehen", s, eigen ? "Jemand trägt die Farben deines Hauses" : "Jemand kennt dein Wappen", "Mit dem jungen Wächter sprechen", "Die erste Stelle",
                $"Er ist jung, und das ist seine erste Stelle. {(eigen ? "„Du bist doch auch von uns“, sagt er und freut sich." : "„Meine Mutter ist aus deinem Haus“, sagt er und freut sich.")} Er führt die Schlüssel für diesen Gang und hat noch nie eines der Schlösser gesehen. „Die Diener sind weiter hinten. Man hat mir gesagt, es geht ihnen gut.“",
                new[] { "Ihn mitnehmen und es ihm zeigen", "Ihn nach Hause schicken" }, (b, n) =>
                {
                    if (n == 0) { held.Merke("stelle_gezeigt"); ui.Lies("Stimme Stelle1", "Er sieht die Reihe, die Pflöcke, die Knöchel. Er sagt nichts. Dann geht er zu den Klingen am Tor und redet leise mit ihnen. Als er zurückkommt, sind es weniger."); int k = 0; foreach (var g in Gegner.Alle.ToArray()) if (g.d.id == "hausklinge" && !g.anfuehrer && k++ % 2 == 0) g.LassLos(); b.Geh(spieler.blick); }
                    else { held.Merke("stelle_heim"); ui.Lies("Stimme Stelle2", "Er gibt dir seine neue Rüstung, weil er sie nicht mehr anziehen will. Zu Hause wird man ihn fragen, warum er gekündigt hat. Er übt den Satz schon auf der Treppe."); Fund.Wirf(Beute.Wuerfle(Beutestufe + 1, 2.5f + Fundglueck, 2), b.transform.position); b.Geh(-spieler.blick); }
                });
        }

        // ------------------------------------------------------------ Folgen
        /// Wer durch das Portal ging, wurde gesehen. Eine von ihnen steht am Ende neben dem Helden und sagt, was sie weiß.
        void Zeugin(Raum r)
        {
            if (Ge.id != "fron" || !held.Tat("schuerer_portal") || hallen.GetComponentInChildren<Fuersprecherin>()) return; var seite = hallen.ringSeite; Fuersprecherin.Stelle(hallen.gitter.Schiebe(r.Mitte - seite * 7.5f + Vector3.Cross(Vector3.up, seite) * 3, .5f), seite, "Schuerer"); ui.Hinweis("Die Schürerin aus Nandemar steht neben dir. Diesmal sagt sie aus");
        }
        /// Im Jahr 3000 ist die Wand noch da: eine einzige große Hand zwischen den kleinen.
        void Handwand()
        {
            if (Ge.feinde != "hallen" || !held.Tat("hand_dazu") || !Array.Exists(Bestand.I.teile, t => t.name == "D_WandNische")) return; var r = hallen.raeume[0].r; for (int x = r.xMax - 2; x > r.xMin; x--) { bool frei = true; for (int k = -1; k <= 1; k++) if (hallen.Boden[x + k, r.yMax]) frei = false; if (!frei) continue; Bestand.Stelle("D_WandNische", new Vector3(x * 2 + 1, 0, r.yMax * 2 - .32f), 0, hallen.transform); hallen.Licht(new Vector3(x * 2 + 1, 1.6f, r.yMax * 2 - 1.6f), new Color(1f, .80f, .54f), 14, 5); return; }
        }
    }
}
