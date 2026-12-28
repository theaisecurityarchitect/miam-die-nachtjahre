using System;
using System.Linq;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Akt V, die Jahre der Messer: Licht, Begegnungen an den Laternen und das, was aus den Antworten wird.
    public partial class Spiel
    {
        bool Akt5 => Ge.id is "messer" or "hof";
        /// Wer die Trauernde gehen ließ, hat keine Schützen mehr über sich.
        public bool DaecherLeer => held.Tat("trauernde_verschont");

        // ------------------------------------------------------------ Licht und Luft
        /// Jahr 1500: Neumond. Licht kommt nur vom Hafen, und der brennt. Jahr 1598: Kerzen, hohe Fenster, Sternlicht.
        void Messernacht(bool stadt)
        {
            mondT = 0; luftT = stadt ? 7 : 12; RenderSettings.ambientSkyColor = stadt ? new Color(.15f, .19f, .31f) : new Color(.19f, .18f, .25f); RenderSettings.ambientEquatorColor = stadt ? new Color(.135f, .125f, .175f) : new Color(.18f, .135f, .11f); RenderSettings.ambientGroundColor = stadt ? new Color(.085f, .055f, .05f) : new Color(.10f, .07f, .05f);
            RenderSettings.fogColor = kamera.backgroundColor = stadt ? new Color(.032f, .030f, .054f) : new Color(.024f, .018f, .024f); RenderSettings.fogStartDistance = stadt ? 16 : 17; RenderSettings.fogEndDistance = stadt ? 45 : 42; mond.color = stadt ? new Color(1f, .56f, .36f) : new Color(.60f, .70f, 1f); mond.intensity = stadt ? 1.05f : 1.0f; mond.transform.rotation = Quaternion.Euler(stadt ? 40 : 56, stadt ? 128 : -32, 0);
        }
        /// Über der Stadt kreist die Brut und wartet. Vom Hafen treibt Glut herüber. Im Hof fallen nur Blüten.
        void Messerluft(float dt, Vector3 p)
        {
            if (!Akt5) return; bool stadt = Ge.id == "messer"; var q = Random.insideUnitCircle * 9; if (Random.value < dt * (stadt ? 6 : 2.5f)) Wirkung.Glut(p + new Vector3(q.x, Random.Range(.6f, 4f), q.y), stadt ? new Color(1f, .48f, .18f) : new Color(1f, .86f, .66f), 1, .1f, stadt ? .11f : .08f, 2.4f, stadt ? .6f : -.35f);
            luftT -= dt; if (!stadt || luftT > 0 || spieler.tot || mutterDa || sieg) return; luftT = Random.Range(20f, 32f); Drache.Schattenflug(p, Quaternion.Euler(0, Random.value * 360, 0) * Vector3.forward, 2.5f, 3.2f);
        }

        // ------------------------------------------------------------ Klang: bis die neuen Stücke da sind, spielen verwandte
        public static string Klangname(string n) => Array.Exists(Bestand.I.klaenge, k => k.name == n) ? n : n switch { "Musik Messer" => "Musik Neunstamm", "Musik Blutnacht" => "Musik Urgash", "Musik Hof" => "Musik Nachtwache", "Musik Vetter" => "Musik Kettendrache", "Blutnacht" => "Belagerung", "Hofnacht" => "Meer", "Musik Mornosto" => "Musik Messer", "Musik Zweiundvierzig" => "Musik Blutnacht", "Musik Stollenkrieg" => "Musik Lornoron", "Musik Schlundpforte" => "Musik Vetter", "Feuersturm" => "Belagerung", "Tiefenwind" => "Stollen", "Marschtritt" => "Schritt", "Bannerschlag" => "Fluegel", "Kluftsog" => "Bergatem", "Kettenwurf" => "Kettenzug", "Balkenbruch" => "Einsturz", "Lauschen" => "Schleier", "Klopfen" => "Hammer", "Musik Tempel" => "Musik Hof", "Musik Große Flamme" => "Musik Zweiundvierzig", "Musik Fron" => "Musik Stollenkrieg", "Musik Zählmeister" => "Musik Vetter", "Tempelglut" => "Glut", "Grabung" => "Stollen", _ => n };

        // ------------------------------------------------------------ Begegnungen
        Vector3 Neben(Schrein s) { foreach (var o in new[] { new Vector3(2.9f, 0, -1.6f), new Vector3(-2.9f, 0, -1.6f), new Vector3(2.9f, 0, 1.6f), new Vector3(-2.9f, 0, 1.6f) }) if (hallen.gitter.Frei(s.transform.position + o)) return s.transform.position + o; return s.transform.position + new Vector3(0, 0, -2.8f); }
        void Rufe(string gestalt, string haltung, Schrein s, string hinweis, string ruf, string titel, string text, string[] antworten, Action<Begegnung, int> wahl) => Spaeter(3.4f, () => { if (!s) return; Begegnung b = null; b = Begegnung.Stelle(gestalt, haltung, Neben(s), ruf, titel, text, antworten, n => wahl(b, n)); ui.Hinweis(hinweis); });
        void Laternenlicht(Schrein s, int flammen)
        {
            if (Ge.id == "messer") { if (flammen == 1 && !held.Entschieden("trauernde")) Trauernde(s); else if (flammen == 2 && !held.Entschieden("brief")) Bote(s); }
            else if (Akt6) Stillenlicht(s, flammen); else if (Akt7) Glutlicht(s, flammen); else if (Akt9) Nachtlicht(s, flammen);
            else if (Ge.id == "hof") { if (flammen == 1 && held.Tat("trauernde_ausgeliefert") && !held.Entschieden("sohn")) Sohn(s); else if (flammen == 1 && held.Tat("trauernde_verschont")) Wiedersehen(s); else if (flammen == 2 && !held.Entschieden("fackel")) Fackel(s); }
        }
        /// Vierzig Jahre vorher wollten die Trauernden Ambarwen entführen. Lókendil hat niemanden bestraft.
        void Trauernde(Schrein s) => Rufe("Trauernde", "Stehen", s, "Jemand steht im Licht", "Mit der Trauernden sprechen", "Die Trauernde",
            "Sie trägt Weiß, wie alle, die im Krieg ein Kind verloren haben. In ihrem Ärmel steckt der Schlüssel zum Wassertor. „Ich habe ihnen aufgemacht“, sagt sie. „Sie wollten nur ihn. Dann haben sie angefangen, an Türen zu klopfen.“ Auf den Dächern über euch hört man Schritte. Sie kennt das Zeichen, mit dem man die Schützen heimruft.",
            new[] { "Sie gehen lassen", "Sie der Seetorwache übergeben" }, (b, n) =>
            {
                if (n == 0) { held.Merke("trauernde_verschont"); ui.Lies("Stimme Trauernde1", "Sie pfeift, zweimal lang, einmal kurz. Auf den Dächern wird es still. Dann geht sie, und niemand hält sie auf. Du hast nicht gefragt, wie ihr Kind hieß."); Ton.Spiele("Elbenruf", b.transform.position, .5f); b.Geh(-spieler.blick + spieler.transform.right * .4f); foreach (var g in Gegner.Alle.ToArray()) if (!g.tot && g.d.id == "dachschuetze" && !g.anfuehrer) { Wirkung.Rauch(g.Brust, new Color(.08f, .08f, .12f, .6f), 5, .4f, 1.2f); Gegnerzahl--; Destroy(g.gameObject); } }
                else { held.Merke("trauernde_ausgeliefert"); ui.Lies("Stimme Trauernde2", "Zwei von der Seetorwache nehmen sie mit. Sie nicken dir zu. Am Seetor werden sie neben dir stehen. Die Trauernde sieht zurück, aber nicht zu dir."); Fund.WirfGlut(30 + Gefahr * 4, b.transform.position); b.Geh(spieler.blick); }
            });
        /// Ein Brief ohne Siegel. Von wem er stammt, weiß hier noch niemand, und über Ruinions Sturz steht nichts darin.
        void Bote(Schrein s) => Rufe("Bote", "Lauern", s, "Im Schatten kniet jemand", "Den Boten ansprechen", "Der Brief",
            "Er ist verwundet und hat genug. Er hält dir einen Brief hin, ohne Siegel, ohne Namen. Darin steht, in welchem Zimmer Lókendil schläft, wann die Wache wechselt und welche Diele knarrt. So etwas weiß niemand aus Taurosto. So etwas weiß nur jemand aus dem Haus Valunas.",
            new[] { "Den Brief Ambarwen zeigen", "Den Brief behalten und schweigen" }, (b, n) =>
            {
                if (n == 0) { held.Merke("brief_gezeigt"); ui.Lies("Stimme Brief1", "Ambarwen liest ihn zweimal. Dann verbrennt sie ihn nicht, sie faltet ihn. Von diesem Tag an steht vor jeder Tür des Hauses Valunas eine Wache, die nicht aus dem Haus Valunas ist."); Ep(60 * (1 + .17f * (Gefahr - 1))); }
                else { held.Merke("brief_verschwiegen"); ui.Lies("Stimme Brief2", "Du steckst ihn ein. Vielleicht irrst du dich. Vielleicht wartet jemand sein Leben lang darauf, dass du dich nicht irrst."); }
                b.Geh(-spieler.blick, true);
            });
        /// Hat der Held die Mutter ausgeliefert, wartet achtundneunzig Jahre später der Sohn.
        void Sohn(Schrein s) => Rufe("Sohn", "Stehen", s, "Jemand hat auf dich gewartet", "Mit dem Elben in Weiß sprechen", "Der Sohn",
            "„Du hast in der Blutnacht eine Frau am Seetor abgegeben.“ Er ist jung für einen, der Weiß trägt. „Sie haben ihr nichts getan. Der Drachenfreund tut ja keinem etwas. Sie hat nur nie wieder jemanden angesehen.“ Seine Hand liegt am Messer.",
            new[] { "„Es tut mir leid. Wie hieß sie?“", "„Sie hat das Tor geöffnet.“" }, (b, n) =>
            {
                if (n == 0) { held.Merke("sohn_frieden"); ui.Lies("Stimme Sohn1", "Er sagt es dir. Du sprichst es ihm nach, damit er hört, dass du es behalten hast. Er lässt das Messer stecken. „Der Vetter hört auf Namen“, sagt er im Gehen. „Falls du mit ihm reden musst.“"); b.Geh(-spieler.blick); return; }
                held.Merke("sohn_kampf"); ui.Hinweis("„Ja“, sagt er. „Das hat sie.“"); var o = b.transform.position; b.Verschwinde(); Spaeter(.8f, () => { if (!InHalle) return; var g = Gegner.Setze(Daten.I.Gegner("schattenklinge"), hallen.gitter.Schiebe(o, .5f), null, Daten.I.elite.First(e => e.id == "rasch")); g.eigenname = "Der Sohn der Trauernden"; Gegnerzahl++; g.Wecke(); });
            });
        void Wiedersehen(Schrein s) => Rufe("Trauernde", "Stehen", s, "Jemand, den du kennst", "Mit der Trauernden sprechen", "Die Trauernde",
            "Sie trägt noch immer Weiß. „Du hast damals nicht nach dem Namen gefragt“, sagt sie. „Das war richtig. Ich hätte ihn dir nicht gesagt.“ Sie drückt dir etwas in die Hand. „Der Vetter schläft nicht mehr. Wenn du mit ihm redest, sag ihm, dass du jemanden hast gehen lassen. Er kennt das nicht.“",
            new[] { "Ihr danken" }, (b, _) => { Fund.Wirf(Beute.Wuerfle(Beutestufe + 1, 1.5f + Fundglueck, 2), b.transform.position); b.Geh(-spieler.blick); });
        /// Der Rat wacht die Nacht über an einem Feuer. Wessen Hand die Fackel trägt, das ist vor der Abstimmung keine kleine Frage.
        void Fackel(Schrein s) => Rufe("Ambarwen", "Stehen", s, "Ambarwen wartet am Feuer", "Mit Ambarwen sprechen", "Wem gehört die Fackel?",
            "Ambarwen hat goldene Augen und seit drei Nächten nicht geschlafen. „Ein Haus trägt heute die Fackel in die Halle der Kiele. Mein eigenes will es, weil es das eigene ist. Laurissë will es und zahlt dafür. Úvanwë will es nicht, deshalb frage ich dich.“ Sie hält sie dir hin.",
            new[] { "Valunas. Sie halten die Wache", "Úvanwë. Sie stehen dazwischen", "Laurissë. Sie zahlen gut" }, (b, n) =>
            {
                if (n == 0) { held.Merke("fackel_valunas"); ui.Lies("Stimme Fackel1", "Zwei von der Passwache nehmen die Fackel, ohne ein Wort. In der Halle der Kiele werden sie neben dir stehen. Einer von ihnen fragt leise, wo der Vetter heute Nacht ist."); }
                else if (n == 1) { held.Merke("fackel_uvanwe"); ui.Lies("Stimme Fackel2", "Úvanwë schickt eine Heilerin. Sie trägt die Fackel, als wäre sie ein krankes Kind. „Wir kämpfen nicht für dich“, sagt sie. „Wir stehen nur da, wo du sonst fallen würdest.“"); }
                else { held.Merke("fackel_laurisse"); ui.Lies("Stimme Fackel3", "Laurissë zahlt sofort und in Glut. Ein Diener zählt sie dir vor. Du siehst, wie er danach auch einem anderen etwas gibt, und der trägt eine Klinge unter dem Mantel."); Fund.WirfGlut(110 + Gefahr * 12, b.transform.position); for (int i = 0; i < 2; i++) Fund.Wirf(Beute.Wuerfle(Beutestufe + 1, 2 + Fundglueck, 2), b.transform.position); }
                b.Geh(-spieler.blick);
            });

        // ------------------------------------------------------------ Folgen im Endkampf
        /// Wer dem Helden etwas schuldet, steht am Ende neben ihm.
        public void Verbuendete(Raum r)
        {
            if (Ge.id == "ungwemar") return; if (Akt6) { Mitstreiter(r); return; } if (Akt7) { Zeugin(r); return; } if (Gefaehrte.Alle.Count > 0 || hallen.GetComponentInChildren<Fuersprecherin>()) return; var seite = hallen.ringSeite; var quer = Vector3.Cross(Vector3.up, seite); var blau = Daten.Farbe(Daten.I.HausVon("valunas").farbe); bool stadt = Ge.id == "messer"; int n = stadt ? held.Tat("trauernde_ausgeliefert") ? 2 : 0 : (held.Tat("fackel_valunas") ? 2 : 0) + (held.Tat("brief_gezeigt") ? 1 : 0);
            for (int i = 0; i < n; i++) Gefaehrte.Stelle("Wache", hallen.gitter.Schiebe(r.Mitte - seite * 5 + quer * ((i - (n - 1) / 2f) * 5), .5f), seite, blau); if (!stadt && held.Tat("fackel_uvanwe")) Fuersprecherin.Stelle(hallen.gitter.Schiebe(r.Mitte - seite * 7.5f + quer * 3, .5f), seite);
            if (n > 0) ui.Hinweis(n == 1 ? "Eine Wache steht neben dir" : "Die Wache des Hauses Valunas steht neben dir");
        }
        /// Text nach dem Sieg, je nachdem, wie es ausging.
        (string gross, string klein, string ton, string text) Ausgang()
        {
            if (Akt6) return Stillenende();
            if (Ge.id == "spiegel") return Spiegelende();
            int s = held.Strecke; var g = (Gebiet.W(Ge.sieg, s), Gebiet.W(Ge.siegText, s), Gebiet.W(Ge.stimmeSieg, s), Gebiet.W(Ge.textSieg, s)); if (Ge.id == "messer") return held.Tat("sercandur_gnade") ? (g.Item1, "Einer mehr, der den Morgen sieht.", "Stimme Seetor3", "Sie führen Sercandur ab, und er geht aufrecht. Draußen auf der Felszunge ruft Ruinel einen Drachen beim Namen, und der ganze Himmel hört es. Elben haben in dieser Nacht Elben getötet. Es ist das zweite Mal. Aber nicht an diesem Tor.") : g;
            if (Ge.id != "hof") return g; bool rede = held.Tat("lomacil_geredet"); if (held.Tat("urteil_gehen")) return (g.Item1, rede ? "Es ist kein Blut geflossen." : "Die Tür stand offen.", "Stimme Vetter3", "Als die Wache kommt, ist der Platz unter dem Schwanenbug leer. Der Rat verbannt einen, der schon gegangen ist. Lókendil fragt dich nicht. Er sieht dich nur lange an und bittet uns dann, den Namen nicht mehr zu sagen.");
            return (g.Item1, rede ? "Es ist kein Blut geflossen." : g.Item2, g.Item3, g.Item4);
        }
        /// Vierzehnhundert Jahre in vier Sätzen, und am Ende des Aktes ein Satz über das, was der Held getan hat. Akt VI erzählt hier weiter.
        (string ton, string text)[] Vorspann() => Ge.id switch
        {
            "messer" => new[] { ("Stimme Zeit4", "Tausend Jahre Krieg. Um das Jahr 800 tötet zum ersten Mal ein Elb in Miam einen anderen. Dann findet einer aus dem Haus Valunas ein sterbendes Drachenkind und lässt es leben. Sie nennen ihn Lókendil, den Drachenfreund. Er bringt den Frieden, und zehnmal hat man versucht, ihn dafür zu töten.") },
            "mornosto" => held.Entschieden("lomacil") || held.Entschieden("sercandur") ? new[] { Kettenkrone(), Tagdernamen } : new[] { Tagdernamen }, "schlund" => new[] { Hinab }, "tempel" => new[] { Vierhundert }, "fron" => new[] { Lehrjahre }, "nandemar" => new[] { Nachtkrone },
            "spiegel" => new[] { Verrat },
            "kueste" when held.klasse == Held.VonUnten && held.Strecke == 0 => new[] { Haftchronik },
            "hallen" when held.Entschieden("mauer") => new[] { Letzterstein() },
            "hallen" when held.Entschieden("lomacil") || held.Entschieden("sercandur") => new[] { Kettenkrone() }, _ => Array.Empty<(string, string)>()
        };
        (string ton, string text) Kettenkrone() => held.Tat("lomacil_geredet") ? ("Stimme Nachhall1", "Zwei Jahre später trägt Lókendil eine Krone aus Kettengliedern. Irgendwo im Osten lebt einer, der sein Messer weggelegt hat, weil du ihn darum gebeten hast. Er wird es wieder aufheben. Aber nicht in dieser Nacht.") : held.Tat("sercandur_tot") ? ("Stimme Nachhall2", "Zwei Jahre später trägt Lókendil eine Krone aus Kettengliedern. Im Gedenken der Tausend Jahre verliest er selbst die Namen der Toten. Bei einigen davon siehst du auf deine Hände.") : ("Stimme Nachhall3", "Zwei Jahre später trägt Lókendil eine Krone aus Kettengliedern. Lómacil geht nach Osten, dorthin, wo Morcáno eine dunkle Feste baut. Man sagt den Namen nicht mehr. Deshalb fragt auch niemand, was aus ihm wird.");
    }

    /// Eine aus dem Haus Úvanwë. Sie schlägt niemanden, sie steht dazwischen: Alle neun Sekunden fängt sie auf, was den Helden sonst gekostet hätte.
    public class Fuersprecherin : MonoBehaviour
    {
        Figur figur; float takt = 5;
        public static void Stelle(Vector3 p, Vector3 blick, string gestalt = "Heilerin") { var o = new GameObject("Fürsprecherin"); o.transform.SetParent(Spiel.I.hallen.transform, false); o.transform.SetPositionAndRotation(p, Quaternion.LookRotation(blick)); var f = o.AddComponent<Fuersprecherin>(); if (gestalt == "Heilerin") { f.figur = Instantiate(Bestand.I.Figur("Heilerin"), o.transform).GetComponent<Figur>(); f.figur.Hausfarbe(Daten.Farbe(Daten.I.HausVon("uvanwe").farbe)); } else { f.figur = Kleiderkammer.Zieh(gestalt, o.transform); if (f.figur.waffe) f.figur.waffe.SetActive(false); } f.figur.Lauf("Stehen"); Leib.An(o); }
        void Update()
        {
            using var _kreis = Funk.In(Funk.Kreis.Welt); var s = Spiel.I.spieler; if (Spiel.I.Pausiert || !s || s.tot) return; var z = s.transform.position - transform.position; z.y = 0; if (z.sqrMagnitude > .1f) transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(z), Time.deltaTime * 4); takt -= Time.deltaTime; if (takt > 0 || s.leben > s.maxLeben * .8f) return;
            takt = 9; figur.Tat("Zauber", .9f); var c = new Color(.70f, 1f, .78f); Ton.Spiele("Segen", transform.position, .7f); Wirkung.Zeichne(Zeichen.Siegel, s.transform.position, 1.8f, c, 1.2f, 0, 0, 0, s.transform); s.Heile(s.maxLeben * .14f); Spiel.I.Spaeter(1, () => { if (this) figur.Lauf("Stehen"); });
        }
    }
}
