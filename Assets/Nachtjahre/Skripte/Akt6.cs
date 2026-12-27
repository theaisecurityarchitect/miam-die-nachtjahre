using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Akt VI, die Stillen: Mornosto brennt, und danach acht Jahre ohne Himmel. Licht, Drachenflug, Tiefenwind, Begegnungen und ihre Folgen.
    public partial class Spiel
    {
        bool Akt6 => Ge.id is "mornosto" or "schlund"; float strichT, windT, windRest; bool abgedreht, gehorcht;
        static readonly (string ton, string text) Tagdernamen = ("Stimme Zeit5", "Lókendil legt die Krone ab, und Ambarwen setzt sie auf. Sie vergisst nichts. Eines Morgens liegt eine Liste auf ihrem Thron, einundvierzig Namen aus sechs Häusern. Sie liest sie alle vor, in der Halle der Kiele, bei geschlossenen Türen. Wer fliehen kann, flieht nach Osten. Dort hat Morcáno gewartet.");
        static readonly (string ton, string text) Hinab = ("Stimme Zeit6", "Acht Jahre dauert der Krieg unter dem Berg. Drachen passen nicht in die Gänge. Dort unten gibt es keine Farben und keine Häuser, nur Schritte. Elben töten Elben, und niemand sieht, wen.");

        // ------------------------------------------------------------ Licht und Luft
        /// Jahr 2152: Der Himmel ist dunkelrot, das Licht kommt von unten. Jahr 2160: kein Himmel, nur Lampen und kalter Stein.
        void Stillennacht(bool feste)
        {
            mondT = 0; strichT = 12; windT = 14; windRest = 0; abgedreht = gehorcht = false; RenderSettings.ambientSkyColor = feste ? new Color(.205f, .215f, .305f) : new Color(.105f, .135f, .185f); RenderSettings.ambientEquatorColor = feste ? new Color(.175f, .150f, .180f) : new Color(.080f, .098f, .130f); RenderSettings.ambientGroundColor = feste ? new Color(.150f, .070f, .042f) : new Color(.045f, .050f, .062f);
            RenderSettings.fogColor = kamera.backgroundColor = feste ? new Color(.070f, .040f, .044f) : new Color(.012f, .017f, .026f); RenderSettings.fogStartDistance = feste ? 18 : 12; RenderSettings.fogEndDistance = feste ? 50 : 33; mond.color = feste ? new Color(.74f, .78f, 1f) : new Color(.56f, .70f, 1f); mond.intensity = feste ? 1.25f : .62f; mond.transform.rotation = Quaternion.Euler(feste ? 38 : 68, feste ? 132 : 16, 0);
        }
        bool InZuflucht(Vector3 p) => hallen.raeume[0].r.Contains(new Vector2Int((int)(p.x / 2), (int)(p.z / 2)));
        void Stillenluft(float dt, Vector3 p)
        {
            if (!Akt6) return; var q = Random.insideUnitCircle * 9; if (Ge.id == "mornosto")
            {
                if (Random.value < dt * 11) Wirkung.Glut(p + new Vector3(q.x, Random.Range(.4f, 4f), q.y), new Color(1f, .42f, .13f), 1, .1f, .13f, 2.3f, .7f); if (Random.value < dt * 2.5f) Wirkung.Rauch(p + new Vector3(q.x, 4.2f, q.y), new Color(.10f, .06f, .05f, .30f), 1, .4f, 2.6f, 2.4f);
                strichT -= dt; if (strichT > 0 || spieler.tot || mutterDa || sieg) return; strichT = Random.Range(13f, 20f); if (InZuflucht(p)) return; var r = Quaternion.Euler(0, Random.Range(0, 8) * 45, 0) * Vector3.forward;
                if (ImSchreinlicht(p)) { Drache.Schattenflug(p, r, 2.7f, 3.0f); if (!abgedreht) { abgedreht = true; ui.Hinweis("Sie sieht das Signalfeuer und dreht ab"); } return; }
                Drachenstrich(p + spieler.blick * 1.2f, r, 1.7f, 10, 1.75f, 3.0f, 26 * (1 + .13f * (Gefahr - 1)) * N.schaden); return;
            }
            if (Random.value < dt * 2) Wirkung.Glut(p + new Vector3(q.x, Random.Range(1f, 4f), q.y), new Color(.55f, .70f, .95f), 1, .1f, .06f, 2.4f, -.5f); if (windRest > 0) { windRest -= dt; if (Random.value < dt * 26) Wirkung.Rauch(p + new Vector3(q.x, Random.Range(.4f, 2f), q.y), new Color(.30f, .36f, .44f, .16f), 1, .3f, 1.6f, .7f); } LichtFaktor = Mathf.MoveTowards(LichtFaktor, windRest > 0 ? .30f : 1, dt * (windRest > 0 ? 1.6f : .8f));
            windT -= dt; if (windT > 0 || spieler.tot || mutterDa || sieg) return; windT = Random.Range(17f, 26f); if (InZuflucht(p)) return; Ton.Spiele("Kluftsog", p + new Vector3(0, 0, 8), .8f); windRest = 4.6f; if (held.Tat("knechte_befreit") || ImSchreinlicht(p)) return;
            for (int i = 0; i < 2; i++) { q = Random.insideUnitCircle * (i == 0 ? 1.6f : 5); var o = p + new Vector3(q.x, 0, q.y); if (hallen.gitter.Frei(o)) Spaeter(1.1f + i * .5f, () => Beschuss.Wurf(o, 1.9f, 1.4f, 17 * (1 + .13f * (Gefahr - 1)) * N.schaden, null, false)); }
        }
        public void LauscherErklaert() { if (gehorcht) return; gehorcht = true; ui.Hinweis("Er sieht nichts. Steh still, und er verliert dich"); }
        /// Maltaruin legt eine Bahn aus Feuer. Erst die Warnung, dann der Schatten, dann sie. Was darunter steht, brennt, gleich auf welcher Seite es kämpft.
        public void Drachenstrich(Vector3 m, Vector3 r, float halb, float lang, float vor, float brennt, float schaden, Action dann = null, float gross = 1.7f)
        {
            var quer = Vector3.Cross(Vector3.up, r); var h = hallen; Wirkung.Zeichne(Zeichen.Warnbahn, m, halb, new Color(1f, .24f, .10f), vor, Quaternion.LookRotation(r).eulerAngles.y, 0, lang); Ton.Spiele("DracheRuf", m + Vector3.up * 6, .55f); Spaeter(Mathf.Max(0, vor - .55f), () => { if (hallen == h && h) Drache.Vorbeiflug(m, r, gross, 1.5f, 6.5f); }); bool alle = Funk.Jetzt == Funk.Kreis.Welt; var traf = new HashSet<Kaempe>();
            Spaeter(vor, () =>
            {
                if (hallen != h || !h || Gegner.Alle.Exists(g => g is Stillenherr && g.friedlich)) return; Ton.Spiele("DracheFeuer", m); Wackle(.55f); const float Lauf = .42f; int n = Mathf.CeilToInt(lang * 2 / 1.7f); for (int i = 0; i < n; i++)
                {
                    float s = ((i + .5f) / n * 2 - 1) * lang; Spaeter(Lauf * i / n, () =>
                    {
                        if (hallen != h || !h) return; var o = m + r * s; for (float b = -halb + .6f; b < halb; b += 1.3f) { var f = o + quer * b; if (!h.gitter.Frei(f)) continue; Wirkung.Glut(f + Vector3.up * .5f, new Color(1f, .48f, .14f), 3, .5f, 1.7f, .6f, 3); if (Random.value < .4f) Wirkung.Rauch(f + Vector3.up, new Color(.10f, .07f, .06f, .5f), 1, .4f, 2, 1.4f); }
                        bool Da(Vector3 p) { p -= o; p.y = 0; return Mathf.Abs(Vector3.Dot(p, r)) < 1.1f && Mathf.Abs(Vector3.Dot(p, quer)) < halb + .15f; }
                        foreach (var k in Kaempe.Alle.ToArray()) if ((alle || k == spieler) && !k.tot && !(k == spieler && spieler.Unverwundbar) && Da(k.transform.position) && traf.Add(k)) k.Treffe(new Schlag { schaden = schaden, element = "feuer", zustand = .8f, stoss = r * 5 }); foreach (var g in Gegner.Alle.ToArray()) if (g.wach && !g.tot && !g.friedlich && g is not Endgegner && Da(g.transform.position)) g.Treffe(new Schlag { schaden = spieler.Grundschaden * 3, element = "feuer", zustand = 1, stoss = r * 6 });
                    });
                }
                dann?.Invoke();
            });
            Spaeter(vor + .2f, () => { if (hallen == h && h && !sieg) Brandstreifen.Lege(m, r, halb, lang, brennt, schaden * .22f); });
        }

        // ------------------------------------------------------------ Begegnungen
        static readonly string[] Listenhaeuser = { "laurisse", "tarion", "ondion", "taurendil", "narendur", "falmandil" };
        /// Wer das Papier verbrannt hat, findet unten ein Bündel ohne Absender.
        void Stillenbeginn()
        {
            if (Ge.id != "schlund" || !held.Tat("liste_verbrannt") || held.Tat("dank_geholt")) return; held.Merke("dank_geholt"); var h = hallen; Spaeter(5.5f, () => { if (hallen != h) return; ui.Hinweis("Ein Bündel liegt da. „Für den, der nicht gelesen hat“"); Fund.Wirf(Beute.Wuerfle(Beutestufe + 1, 2 + Fundglueck, 2), hallen.start + new Vector3(1.8f, 0, .6f)); });
        }
        void Stillenlicht(Schrein s, int flammen)
        {
            if (Ge.id == "mornosto") { if (flammen == 1 && !held.Entschieden("name")) Neunzehnter(s); else if (flammen == 2 && !held.Entschieden("knechte")) Mauerkette(s); return; }
            if (flammen == 1 && !held.Entschieden("neunzehn")) { if (held.Tat("name_gebracht")) Verratener(s); else Zwoelf(s); } else if (flammen == 2 && !held.Entschieden("angebot")) Angebot(s); else if (flammen == 3 && held.Tat("liste_verlesen")) DritterName(s);
        }
        void Neunzehnter(Schrein s) => Rufe("Neunzehnter", "Lauern", s, "Jemand sitzt an der warmen Mauer", "Mit dem Verwundeten sprechen", "Der neunzehnte Name",
            $"Er hält sich die Seite und steht nicht auf. {(Listenhaeuser.Contains(held.haus) ? $"Am Kragen trägt er noch das Zeichen deines Hauses, {held.Haus.name}. " : "")}„Ich war der neunzehnte“, sagt er. „Sie hat ihn ganz ruhig vorgelesen, wie alle anderen auch. Ich habe niemanden getötet. Das sagen hier alle.“",
            new[] { "Ihn durch die Linien lassen", "Ihn zu Ambarwen bringen" }, (b, n) =>
            {
                if (n == 0) { held.Merke("name_gelassen"); ui.Lies("Stimme Name1", "Du siehst zur anderen Seite, so lange, wie einer mit einer Wunde braucht. Er geht nicht nach Westen. Er geht hinunter, dorthin, wo die anderen sind."); b.Geh(-spieler.blick); }
                else { held.Merke("name_gebracht"); ui.Lies("Stimme Name2", "Zwei Wachen nehmen ihn mit. Ambarwen fragt ihn nach den dreien, die er kennt, und er nennt sie. Danach schickt sie auch ihn nach Osten, zu denen, die er verraten hat."); Fund.WirfGlut(60 + Gefahr * 6, b.transform.position); Ep(50 * (1 + .17f * (Gefahr - 1))); b.Geh(spieler.blick); }
            });
        /// Vierzig hängen an einer Kette. Wer sie löst, hat die ganze Mauer am Hals und später Freunde unter dem Berg.
        void Mauerkette(Schrein s) => Rufe("Goblin", "Stehen", s, "An der Mauer klirrt eine Kette", "Mit der Goblinfrau sprechen", "Vierzig an einer Kette",
            "Sie steht zwischen vierzig anderen, und alle hängen an derselben Kette. „Du hast das Feuer angezündet“, sagt sie. „Hier fliegt sie jetzt nicht mehr. Aber dort drüben fliegt sie, und da sind unsere Kinder.“ Der Schlüssel hängt am Gürtel einer toten Vögtin. Wenn die Kette fällt, hört es die ganze Mauer.",
            new[] { "Die Kette lösen", "Erst die Feste nehmen" }, (b, n) =>
            {
                if (n == 0) { held.Merke("knechte_befreit"); ui.Lies("Stimme Knechte1", "Die Kette fällt, und es klingt wie eine Glocke. Vierzig laufen los, und jeder trägt jemanden. „Unter dem Berg kennen wir jeden Balken“, sagt die Frau. „Falls du einmal dorthin musst.“"); Ton.Spiele("Kettenzug", b.transform.position); foreach (var g in Gegner.Alle.ToArray()) if (g.d.id == "mauerknecht" && !g.anfuehrer) g.LassLos(); var o = b.transform.position; b.Geh(-spieler.blick, true); Spaeter(1.6f, () => { if (InHalle && !Kaempe.AlleTot) Hinterhalt(o); }); }
                else { held.Merke("knechte_gelassen"); ui.Lies("Stimme Knechte2", "Sie nickt, als hätte sie nichts anderes erwartet. Als du später zurücksiehst, ist die Kette leer und die Mauer schwarz. Vielleicht hat ein anderer den Schlüssel gefunden."); Fund.Wirf(Beute.Wuerfle(Beutestufe + 1, 1.5f + Fundglueck, 2), b.transform.position); b.Verschwinde(); }
            });
        void Zwoelf(Schrein s) => Rufe("Neunzehnter", "Stehen", s, "Jemand hat die Lampe gesehen", "Mit dem Neunzehnten sprechen", "Zwölf im Dunkeln",
            "Du hast ihn vor acht Jahren gehen lassen. Er ist dünn geworden, und hinter ihm im Stollen atmen noch andere. „Wir sind zwölf“, sagt er. „Ich habe ihnen gesagt, dass da oben jemand ist, der wegsehen kann.“ Er kennt den Weg zur Schlundpforte. Die anderen kennen nur ihn.",
            new[] { "Alle zwölf hinaufbringen", "Ihn bitten, dich zu führen" }, (b, n) =>
            {
                if (n == 0) { held.Merke("neunzehn_oben"); ui.Lies("Stimme Neunzehn1", "Zwölf gehen an dir vorbei, einer hinter dem anderen, jeder mit der Hand auf der Schulter des Nächsten. Keiner sagt seinen Namen. Oben wird man sie danach fragen."); Ep(140 * (1 + .17f * (Gefahr - 1))); }
                else { held.Merke("neunzehn_fuehrt"); ui.Lies("Stimme Neunzehn2", "Er dreht sich zu den anderen um und sagt etwas Leises. Dann nimmt er die Lampe und geht vor dir her. Elf Paar Schritte entfernen sich, nach unten."); }
                b.Geh(n == 0 ? -spieler.blick : spieler.blick);
            });
        void Verratener(Schrein s) => Rufe("Neunzehnter", "Stehen", s, "Jemand erkennt dich an den Schritten", "Mit dem Neunzehnten sprechen", "Der neunzehnte Name",
            "„Du hast mich an der Mauer aufgehoben und zu ihr gebracht. Drei Namen habe ich ihr gegeben. Die drei sind jetzt auch hier unten. Rate, wie sie mich nennen.“ Er hat ein Messer, aber er hält es am falschen Ende.",
            new[] { "„Komm mit hinauf.“", "„Geh mir aus dem Weg.“" }, (b, n) =>
            {
                if (n == 0) { held.Merke("neunzehn_oben"); ui.Lies("Stimme Neunzehn3", "Er lacht, und dann merkt er, dass du es ernst meinst. Er gibt dir das Messer. Oben fragt ihn die Wache nach seinem Namen, und er muss lange nachdenken."); Fund.Wirf(Beute.Wuerfle(Beutestufe + 1, 1 + Fundglueck, 2), b.transform.position); b.Geh(-spieler.blick); return; }
                held.Merke("neunzehn_kampf"); ui.Hinweis("Er dreht das Messer um"); var o = b.transform.position; b.Verschwinde(); Einzelner("tiefenklinge", "rasch", "Der Neunzehnte", o, .8f);
            });
        void Einzelner(string art, string elite, string name, Vector3 o, float warte) { var h = hallen; Spaeter(warte, () => { if (hallen != h || !InHalle) return; var g = Gegner.Setze(Daten.I.Gegner(art), h.gitter.Schiebe(o, .5f), null, Daten.I.elite.First(e => e.id == elite)); g.eigenname = name; Gegnerzahl++; g.Wecke(); }); }
        /// Einer von dreien ist damals sitzen geblieben. Er hat gewartet, bis alle Lampen brennen.
        void DritterName(Schrein s) { ui.Hinweis("Hinter dir sagt jemand deinen Namen"); Einzelner("tiefenklinge", "zaeh", "Der dritte Name", Neben(s), 3.2f); }
        /// Ambarwen hat dem Rat das Leben der Verbannten abgerungen, mehr nicht. Was noch dazukommt, entscheidet der Held.
        void Angebot(Schrein s) => Rufe("Ambarwen", "Stehen", s, "Ambarwen steht im Stollen, ohne Krone", "Mit Ambarwen sprechen", "Das Angebot",
            (held.Tat("brief_verschwiegen") ? "„Du hast einmal einen Brief behalten“, sagt sie zur Begrüßung. „Ich weiß es seit sechshundert Jahren. Ich wollte sehen, ob du es sagst.“ Sie wartet nicht auf eine Antwort. " : held.Tat("brief_gezeigt") ? "„Du hast mir einmal einen Brief gezeigt“, sagt sie. „Deshalb frage ich dich und nicht den Rat.“ " : "") + "„Ich biete ihnen das Leben an. Mehr habe ich dem Rat nicht abgerungen. Aber unten hört man besser zu, wenn es von jemandem kommt, der hier geblutet hat. Was soll ich ihnen noch versprechen?“",
            new[] { "Ihre Namen. Man soll sie wieder sagen dürfen", "Nichts. Das Leben ist genug" }, (b, n) =>
            {
                if (n == 0) { held.Merke("angebot_namen"); ui.Lies("Stimme Angebot1", "Sie sieht dich lange an. Dann spricht sie es in den Stollen hinein, und der Stollen trägt es weiter, Gang um Gang. Nach einer Weile hörst du, wie unten jemand etwas fallen lässt, das aus Eisen ist."); int k = 0; foreach (var g in Gegner.Alle.ToArray()) if (g.d.id is "schwurbruder" or "ausgehungerter" && !g.anfuehrer && k++ % 2 == 0) g.LassLos(); }
                else { held.Merke("angebot_leben"); ui.Lies("Stimme Angebot2", "„Gut“, sagt sie, und es klingt nicht gut. Sie lässt dir zwei Wachen da und eine Rüstung, die jemandem gehört hat. Das Angebot geht hinunter, so kurz, wie es ist."); for (int i = 0; i < 2; i++) Fund.Wirf(Beute.Wuerfle(Beutestufe + 1, 2 + Fundglueck, 2), b.transform.position); }
                b.Geh(-spieler.blick);
            });

        // ------------------------------------------------------------ Folgen
        void Mitstreiter(Raum r)
        {
            if (Ge.id != "schlund" || Gefaehrte.Alle.Count > 0) return; var seite = hallen.ringSeite; var quer = Vector3.Cross(Vector3.up, seite); var blau = Daten.Farbe(Daten.I.HausVon("valunas").farbe); int n = held.Tat("angebot_leben") ? 2 : 0; for (int i = 0; i < n; i++) Gefaehrte.Stelle("Wache", hallen.gitter.Schiebe(r.Mitte - seite * 5 + quer * (i * 6 - 3), .5f), seite, blau);
            if (held.Tat("neunzehn_fuehrt")) Gefaehrte.Stelle("Klinge", hallen.gitter.Schiebe(r.Mitte - seite * 6, .5f), seite, new Color(.42f, .38f, .31f)); if (n > 0) ui.Hinweis("Zwei Wachen Ambarwens stehen neben dir"); else if (held.Tat("neunzehn_fuehrt")) ui.Hinweis("Der Neunzehnte stellt die Lampe ab und zieht");
        }
        (string gross, string klein, string ton, string text) Stillenende()
        {
            string klein = Ge.siegText[0]; if (Ge.id == "schlund") klein = held.elbenblut == 0 ? "Du hast in all den Jahren keinen Elben getötet." : held.elbenblut == 1 ? "Ein Elb ist durch deine Hand gefallen. Du kennst seinen Namen nicht." : $"{held.elbenblut} Elben sind durch deine Hand gefallen. Du kennst keinen Namen."; return (Ge.sieg[0], klein, Ge.stimmeSieg[0], Ge.textSieg[0]);
        }
        (string ton, string text) Letzterstein() => held.Tat("mauer_spalt") ? ("Stimme Nachhall5", "Fünfzig Jahre lang lag Brot vor dem Spalt, den du offen gelassen hast, und am Morgen war es fort. Dann hat ihn jemand zugemauert. Von innen.") : ("Stimme Nachhall4", "Achthundert Jahre hält die Mauer. Einmal im Jahr legt jemand aus dem Haus Ondion das Ohr daran und schreibt auf, was er hört. Es steht immer dasselbe Wort da: nichts. Im letzten Buch ist die Schrift zittrig.");
    }
}
