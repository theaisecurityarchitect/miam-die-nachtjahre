using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Nachtjahre
{
    /// Endgegner einer Strecke: drei Abschnitte, jeder schwere Angriff wird am Boden angekündigt. Neun Gestalten teilen sich den Vorrat an Angriffen, jede hat einen eigenen. Die beiden Elben von Akt V stehen in Klingenherr.cs.
    public partial class Endgegner : Gegner
    {
        enum Art { Mutter, Gesicht, Alte, Beisser, Skarg, Torbrecher, Urgash, Hueter, Drache }
        Art art; int letzte = -1; protected float weg; int Abschnitt => leben > maxLeben * .6f ? 1 : leben > maxLeben * .25f ? 2 : 3; int gesagt = 1; protected static readonly Color Rot = new(1f, .20f, .16f); protected Color zauber, geschoss; protected string ruf, titel; public string Titel => titel; protected Vector3 heim; float laufTakt; bool kniet; bool Eis => art == Art.Gesicht; string El => art switch { Art.Mutter => "dunkel", Art.Gesicht or Art.Alte => "eis", Art.Beisser or Art.Torbrecher => "erde", _ => "feuer" }; bool Haeuptling => art is Art.Skarg or Art.Urgash;
        static readonly string[] Tochter = { "Nulwen", "Huinë", "Lanya", "Morwilin", "Lianwë" };

        public static Endgegner Rufe(Raum r)
        {
            if (Spiel.I.Ge.id is "messer" or "hof") return Klingenherr.Stelle(r); if (Spiel.I.Ge.id is "mornosto" or "schlund") return Stillenherr.Stelle(r); if (Spiel.I.Ge.id is "tempel" or "fron") return Glutherr.Stelle(r); if (Nachtwerk.Ort(Spiel.I.Ge.id)) return Nachtherr.Stelle(r); int h = Spiel.I.held.Strecke; var a = Spiel.I.held.Gebiet.id switch { "kueste" => h == 0 ? Art.Gesicht : Art.Alte, "fluss" => h == 0 ? Art.Beisser : Art.Skarg, "feste" => Art.Torbrecher, "heer" => Art.Urgash, "berg" => Art.Hueter, "taurosto" => Art.Drache, _ => Art.Mutter };
            var d = a switch
            {
                Art.Gesicht => new GegnerD { name = "Das Gesicht vom Kai", figur = "Ertrunkener", leben = 3100, schaden = 21, tempo = 3.1f, takt = 1.35f, ep = 170, groesse = 1.55f, element = "eis", farbe = "#7FC4FF", tod = "SchemenTod", schuss = "eis" },
                Art.Alte => new GegnerD { name = "Die Alte der Brandung", figur = "Krebs", leben = 4300, schaden = 25, tempo = 2.4f, takt = 1.5f, ep = 240, groesse = 1.22f, element = "erde", farbe = "#4FC3FF", tod = "KrebsTod", schuss = "" },
                Art.Beisser => new GegnerD { name = "Der Knochenbeißer", figur = "Reisser", leben = 3900, schaden = 25, tempo = 3.7f, takt = 1.25f, ep = 210, groesse = 2.25f, element = "erde", farbe = "#FFA53C", tod = "ReisserTod", schuss = "" },
                Art.Skarg => new GegnerD { name = "Skarg", figur = "Skarg", leben = 4700, schaden = 26, tempo = 3.3f, takt = 1.25f, ep = 250, groesse = 1.62f, element = "erde", farbe = "#FF5A28", tod = "OrkTod", schuss = "feuer" },
                Art.Torbrecher => new GegnerD { name = "Der Torbrecher", figur = "Troll", leben = 4900, schaden = 27, tempo = 2.5f, takt = 1.45f, ep = 280, groesse = 1.62f, element = "erde", farbe = "#FF9A48", tod = "TrollTod", schuss = "" },
                Art.Urgash => new GegnerD { name = "Urgash Neunstamm", figur = "Urgash", leben = 5000, schaden = 27, tempo = 3.4f, takt = 1.2f, ep = 300, groesse = 1.68f, element = "feuer", farbe = "#FF7A3C", tod = "OrkTod", schuss = "feuer" },
                Art.Hueter => new GegnerD { name = "Der Hüter des Horts", figur = "Echse", leben = 5300, schaden = 28, tempo = 3.6f, takt = 1.2f, ep = 320, groesse = 1.72f, element = "feuer", farbe = "#FFB03C", tod = "EchseTod", schuss = "feuer" },
                Art.Drache => new GegnerD { name = "Das Kind der Maltaruin", figur = "Drache", leben = 5900, schaden = 29, tempo = 2.6f, takt = 1.35f, ep = 360, groesse = 1.5f, element = "feuer", farbe = "#FF9A3C", tod = "DracheTod", schuss = "feuer" },
                _ => new GegnerD { name = h == 0 ? "Die Webmutter" : "Tochter der Webmutter", figur = "Spinne", leben = 5200 * (1 + .12f * h), schaden = 29, tempo = 2.6f, takt = 1.5f, ep = 260, groesse = 1.12f, element = "dunkel", farbe = "#9E59FF", tod = "SpinneTod", schuss = "" }
            };
            d.id = "end"; d.verhalten = "end"; d.reichweite = 3.4f; d.laut = "Biss"; d.ruhe = "Bereit"; d.gang = "Gehen"; d.gangTempo = 1.9f;
            var o = new GameObject(d.name); o.transform.SetParent(Spiel.I.hallen.transform, false); o.transform.position = r.Mitte + (a == Art.Drache ? Vector3.zero : a is Art.Torbrecher or Art.Urgash or Art.Hueter ? Spiel.I.hallen.ringSeite * 5.5f : new Vector3(3, 0, 3)); var w = o.AddComponent<Endgegner>(); w.art = a; w.Richte(d, null, null); w.anfuehrer = true; w.radius = a is Art.Gesicht or Art.Skarg or Art.Urgash or Art.Hueter ? .9f : a == Art.Drache ? 2.1f : a == Art.Torbrecher ? 1.5f : 1.7f; w.schwere = 40; w.heim = r.Mitte; w.pause = 2.2f; if (w.figur) o.transform.localScale = Vector3.one * d.groesse;
            w.eigenname = a == Art.Mutter && h > 0 ? $"{Tochter[h % Tochter.Length]}, Tochter der Webmutter" : d.name; w.titel = a switch { Art.Gesicht => "Er hielt das Tau, bis zuletzt", Art.Alte => "Älter als der Mond", Art.Beisser => "Er bricht sie, um an das Mark zu kommen", Art.Skarg => "Häuptling der Rotfänge", Art.Torbrecher => "Ein Bergtroll an der Kette", Art.Urgash => "Häuptling der Aschhäute, Stimme der neun Stämme", Art.Hueter => "Er hat nie geschlafen", Art.Drache => "Seit einem Jahr an der Kette", _ => "Herrin dieser Halle" };
            if (a == Art.Drache) { w.blick = -Spiel.I.hallen.ringSeite; o.transform.rotation = Quaternion.LookRotation(w.blick); foreach (var (k, i) in Spiel.I.hallen.anker.Select((k, i) => (k, i))) ((Drache)w.spinne).Kette_(k, 9.6f, Vector3.Dot(k - r.Mitte, o.transform.right) > 0 ? 1 : -1); }
            w.zauber = a switch { Art.Gesicht => new Color(.35f, .75f, 1f), Art.Alte => new Color(.30f, .80f, .95f), Art.Beisser => new Color(1f, .58f, .22f), Art.Skarg or Art.Urgash => new Color(1f, .34f, .12f), Art.Torbrecher => new Color(1f, .62f, .30f), Art.Hueter => new Color(1f, .66f, .22f), Art.Drache => new Color(1f, .50f, .16f), _ => new Color(.62f, .30f, 1f) }; w.geschoss = a switch { Art.Gesicht => new Color(.45f, .80f, 1f), Art.Alte => new Color(.40f, .95f, .85f), Art.Beisser or Art.Skarg or Art.Torbrecher or Art.Urgash or Art.Hueter or Art.Drache => new Color(1f, .48f, .16f), _ => new Color(.55f, 1f, .25f) }; w.ruf = a switch { Art.Gesicht => "SchemenRuf", Art.Alte => "KrebsRuf", Art.Beisser => "ReisserRuf", Art.Skarg or Art.Urgash => "OrkRuf", Art.Torbrecher => "TrollRuf", Art.Hueter => "EchseRuf", Art.Drache => "DracheRuf", _ => "Kreischen" };
            void Schein(Vector3 p, Color c, float s) { var l = new GameObject("Schein").AddComponent<Light>(); l.transform.SetParent(o.transform, false); l.transform.localPosition = p; l.type = LightType.Point; l.color = c; l.intensity = s; l.range = 8; }
            if (a == Art.Mutter) { Schein(new Vector3(0, 4.2f, 2.6f), new Color(.72f, .55f, 1f), 26); Schein(new Vector3(-2.4f, 2.2f, -3f), new Color(1f, .62f, .40f), 16); } else if (a == Art.Alte) { Schein(new Vector3(0, 4.4f, 2.8f), new Color(.60f, .85f, 1f), 30); Schein(new Vector3(-2.4f, 2.4f, -3f), new Color(.55f, .75f, 1f), 14); } else if (a == Art.Gesicht) Schein(new Vector3(0, 2.6f, .8f), new Color(.50f, .80f, 1f), 18); else if (a == Art.Drache) { Schein(new Vector3(0, 4.6f, 4.2f), new Color(1f, .78f, .50f), 34); Schein(new Vector3(-2.6f, 3.0f, -3.4f), new Color(.60f, .76f, 1f), 18); } else if (a == Art.Torbrecher) Schein(new Vector3(0, 3.0f, 4.2f), new Color(1f, .80f, .62f), 9); else Schein(new Vector3(0, 3.4f, 2.2f), new Color(1f, .70f, .42f), 12);
            return w;
        }
        public string Ruf => ruf; public override bool Unverwundbar => weg > 0;

        void Pose(float t, bool hart = true) { if (spinne) spinne.Biss(t); if (figur) figur.Tat(hart ? "Wirbel" : "Rufen", t + .25f); }
        void Ducken(float t) { if (spinne) spinne.Ducke(t); if (figur) figur.Tat("Rufen", t + .3f); }

        protected override void Denke(float dt, Vector3 zu, float ab)
        {
            if (weg > 0) return; tatT -= dt; pause -= dt * Spiel.I.N.takt * (Abschnitt == 3 ? 1.55f : Abschnitt == 2 ? 1.2f : 1); var r = ab > .1f ? zu / ab : blick; fesselT = 0; wankT = 0;
            if (Abschnitt > gesagt) { gesagt = Abschnitt; pause = 0; letzte = -1; Spiel.I.ui.Hinweis(Worte(gesagt)); Spieler.Welle(transform.position, 9, zauber, El); Spiel.I.Wackle(.8f); Ton.Spiele(ruf, transform.position); if (Dr) { spinne.Ducke(1.3f); int los = 0; foreach (var k in Dr.Ketten) if (!k.Gerissen && los++ == 0) k.Reisse(); } Brut(gesagt * 2 + 2); }
            if (tatT > 0 || Sp.tot) { Dreh(dt); return; } blick = Vector3.Slerp(blick, r, dt * 4);
            if (pause <= 0) { Waehle(r, ab); return; } float nah = figur || art == Art.Hueter ? 3 : art == Art.Drache ? 4.6f : art is Art.Beisser or Art.Torbrecher ? 3.6f : 4.2f;
            if (ab > nah) { var v = (G.Bahn(transform.position, Sp.transform.position, 1) ? r : G.Richtung(transform.position)) * d.tempo * (frostT > 0 ? .75f : 1) * (Abschnitt == 3 ? 1.5f : 1); var nach = G.Bewege(transform.position, v * dt, 1.3f); if (art == Art.Drache) nach = heim + Vector3.ClampMagnitude(nach - heim, 1.9f + Abschnitt * .7f); transform.position = nach; if (figur) figur.Lauf("Gehen", Mathf.Clamp(v.magnitude / 2.6f, .6f, 1.6f)); } else if (figur) figur.Lauf("Bereit"); Dreh(dt);
        }
        Drache Dr => spinne as Drache;
        /// Durch den Leib des Drachen kommt niemand. Wer rollt, rutscht darunter durch.
        void LateUpdate()
        {
            var ich = Spiel.I.spieler; if (art != Art.Drache || !ich || ich.tot || ich.Unverwundbar) return; var p = ich.transform.position; var m = transform.position; var vorn = transform.forward; var a = m + vorn * Mathf.Clamp(Vector3.Dot(p - m, vorn), -2.6f, friedlich ? 3.4f : 1.3f); var weg = p - a; weg.y = 0; const float R = 1.45f; float ab = weg.magnitude; if (ab >= R) return;
            if (ab < .05f) weg = transform.right; ich.transform.position = G.Schiebe(p + weg.normalized * Mathf.Min(R - ab, 7 * Time.deltaTime), ich.radius);
        }
        string Worte(int a) => art switch { Art.Hueter => a == 2 ? "Er ruft die, die mit ihm gewacht haben" : "Er bittet nicht mehr um Stille", Art.Drache => a == 2 ? "Eine Kette springt" : "Er sieht den Himmel an. Zwei Ketten noch.", Art.Gesicht => a == 2 ? "Er fragt noch einmal, warum" : "Er fragt nicht mehr", Art.Alte => a == 2 ? "Unter dem Kies regt sich ihre Brut" : "Das Meer kommt mit ihr", Art.Beisser => a == 2 ? "Aus dem Farn antworten die Welpen" : "Er riecht Blut und fragt nicht mehr, wessen", Art.Torbrecher => a == 2 ? "Hinter ihm schwingen sie die Kette" : "Die Kette hat einen Riss", Art.Urgash => a == 2 ? "Urgash ruft neun Namen" : "Neun Stämme, und keiner kommt mehr", Art.Skarg => a == 2 ? "Skarg lacht und ruft seine Zähne" : "Skarg lacht nicht mehr", _ => a == 2 ? "Die Kokons reißen auf" : "Sie hört auf zu weben und beginnt zu hassen" };
        void Waehle(Vector3 r, float ab)
        {
            bool eigen = art != Art.Mutter; int n; do n = Random.Range(0, eigen ? 6 : Abschnitt == 1 ? 4 : 5); while (n == letzte || (n == 0 && ab > 7 && !figur && art != Art.Hueter) || (n == 4 && Abschnitt == 1)); letzte = n; pause = d.takt + (n == 4 ? 1.2f : .4f); Nachsetzen();
            switch (n) { case 0: if (figur || art == Art.Hueter) Stiche(); else Beine(); break; case 1: if (art == Art.Beisser) Stiche(); else if (art == Art.Torbrecher) Truemmer(); else if (Dr) Feuerstoss(); else Gift(r); break; case 2: if (Dr) Schwanzfeger(); else if (art is Art.Beisser or Art.Torbrecher or Art.Hueter) Beben(); else Netze(); break; case 3: Brut(Abschnitt + 2); break; case 4: if (Dr) Kettenriss(); else if (art == Art.Torbrecher) Hagel(); else Sturz(); break; default: switch (art) { case Art.Alte: Flut(); break; case Art.Beisser: Hatz(); break; case Art.Skarg: Wogen(); break; case Art.Torbrecher: Rammstoss(); break; case Art.Urgash: case Art.Hueter: Flut(); break; case Art.Drache: Fluegelsturm(); break; default: Reigen(); break; } break; }
        }
        /// In schweren Nächten bleibt es nicht bei einem Schlag: Kurz darauf trifft es die Stelle, auf die der Held gerade zuläuft.
        protected void Nachsetzen()
        {
            var n = Spiel.I.N; if (Random.value > n.nachsatz) return; for (int i = 0; i < n.marken; i++) { int k = i; Spiel.I.Spaeter(.75f + k * .38f, () => { if (!this || tot || friedlich || Sp.tot) return; var p = Sp.transform.position + Sp.blick * (k == 0 ? 1.8f : 0) + (k == 2 ? Quaternion.Euler(0, Random.value * 360, 0) * Vector3.forward * 2.6f : Vector3.zero); if (G.Frei(p)) Kreis(p, 2.1f, .85f, .8f, false); }); }
        }
        protected void Kreis(Vector3 p, float rad, float warte, float mal, bool wackeln = true)
        {
            Wirkung.Zeichne(Zeichen.Warnkreis, p, rad, Rot, warte); Spiel.I.Spaeter(warte, () => { if (!this || tot || friedlich) return; Wirkung.Zeichne(Zeichen.Welle, p, rad * 1.1f, zauber * 2, .4f); if (art != Art.Gesicht) Wirkung.Splitter(p, new Color(.42f, .38f, .34f, 1), 14, 6); Wirkung.Rauch(p, art == Art.Gesicht ? new Color(.5f, .7f, .85f, .5f) : new Color(.4f, .36f, .33f, .5f), 6, rad * .5f, 1.6f, .9f); Ton.Spiele(art == Art.Gesicht ? "Einschlag_eis" : "Einschlag_erde", p); if (wackeln) Spiel.I.Wackle(.35f); Jeder(() => { var z = Sp.transform.position - p; z.y = 0; if (z.magnitude < rad + .2f) Verletze(mal, z.normalized * 7); }); });
        }
        /// Schwere Schläge mit Beinen oder Schere, dem Helden nach.
        void Beine() { int k = Abschnitt + 1; tatT = .55f * k + .4f; for (int i = 0; i < k; i++) Spiel.I.Spaeter(i * .5f, () => { if (!this || tot || friedlich) return; Pose(.75f); if (art != Art.Mutter) Ton.Spiele(art == Art.Alte ? "KrebsAngriff" : art == Art.Torbrecher ? "TrollAngriff" : Dr ? "DracheAngriff" : "ReisserAngriff", transform.position); if (art == Art.Torbrecher) Spiel.I.Spaeter(.7f, () => { if (this && !tot && !friedlich) Ton.Spiele("Ramme", transform.position, .6f); }); var v = Sp.transform.position - transform.position; v.y = 0; blick = v.normalized; Kreis(transform.position + Vector3.ClampMagnitude(v, 6.5f), 2.5f, .72f, 1.25f); }); }
        /// Lange Vorstöße in Bahnen: Das Gesicht sticht durch den Nebel, der Knochenbeißer rennt, Skarg kommt mit der Axt.
        void Stiche()
        {
            int k = Abschnitt + 1; tatT = 1.0f * k + .2f; for (int i = 0; i < k; i++) Spiel.I.Spaeter(i, () =>
            {
                if (!this || tot || friedlich) return; var v = Sp.transform.position - transform.position; v.y = 0; blick = v.sqrMagnitude > .1f ? v.normalized : blick; float weit = Mathf.Clamp(v.magnitude + 2.5f, 5, 11); var r = blick; Wirkung.Zeichne(Zeichen.Warnbahn, transform.position + r * weit / 2, art == Art.Beisser ? 1.5f : 1.0f, Rot, .6f, Quaternion.LookRotation(r).eulerAngles.y, 0, weit / 2); if (figur) figur.Lauf("Lauern"); if (spinne) spinne.Ducke(.6f); var traf = new HashSet<Kaempe>();
                Spiel.I.Spaeter(.6f, () => { if (!this || tot || friedlich) return; if (figur) figur.Tat("Sprung", .4f); if (spinne) spinne.Biss(.45f); Ton.Spiele(art switch { Art.Beisser => "ReisserAngriff", Art.Skarg or Art.Urgash => "OrkAngriff", Art.Hueter => "EchseAngriff", _ => "Sprung" }, transform.position); Wirkung.Rauch(Brust, Eis ? new Color(.5f, .7f, .85f, .5f) : new Color(.42f, .36f, .24f, .5f), 6, .6f, 1.4f); Spiel.I.Jeden(.26f, dt => { if (!this || tot || friedlich) return; transform.position = G.Bewege(transform.position, r * weit / .26f * dt, .7f); Jeder(() => { if (!traf.Contains(Sp) && (Sp.transform.position - transform.position).magnitude < (art == Art.Beisser ? 2.3f : 1.7f) && !Sp.Unverwundbar) { traf.Add(Sp); Verletze(1.2f, r * 8); } }); }); });
            });
        }
        void Gift(Vector3 r)
        {
            tatT = 1.3f; Ducken(.6f); int w = Abschnitt; Ton.Spiele(Eis ? "Zauber_eis" : Haeuptling ? "OrkAngriff" : art == Art.Hueter ? "EchseRuf" : "Speien", transform.position); for (int s = 0; s < w; s++) { int q = s; Spiel.I.Spaeter(.6f + s * .35f, () => { if (!this || tot || friedlich) return; if (spinne) spinne.Biss(.3f); if (Haeuptling) figur.Tat(q % 2 == 0 ? "Schnitt" : "Schnitt2", .4f); int n = Abschnitt >= 2 ? 18 : 9; for (int i = 0; i < n; i++) { var z = Abschnitt >= 2 ? Quaternion.Euler(0, i * 360f / n + q * 10, 0) * r : Quaternion.Euler(0, (i - (n - 1) / 2f) * 11, 0) * blick; Geschoss.WirfFeind(this, transform.position + Vector3.up * 1.1f + z * 1.6f, z, schaden * .6f, 8.5f, geschoss, art == Art.Mutter ? null : Haeuptling || art == Art.Hueter ? "feuer" : "eis", .45f); } }); }
        }
        void Netze() { tatT = .9f; Pose(.7f, false); Ton.Spiele("Schirm", transform.position); int n = 2 + Abschnitt; for (int i = 0; i < n; i++) { var q = Random.insideUnitCircle * (i == 0 ? .5f : 5.5f); var p = Sp.transform.position + new Vector3(q.x, 0, q.y); if (!G.Frei(p)) continue; bool netz = art == Art.Mutter; Wirkung.Zeichne(Zeichen.Warnkreis, p, 2.3f, new Color(.7f, .9f, .85f), .9f); Spiel.I.Spaeter(.9f, () => { if (this && !tot) Zone.LegeFeind(p, 2.3f, 5, schaden * (netz ? .12f : .2f), netz ? new Color(.75f, .95f, .9f) : zauber * .8f, netz); }); } }
        void Brut(int n)
        {
            tatT = Mathf.Max(tatT, .8f); int da = 0; foreach (var g in Alle) if (g != this && !g.tot && g.wach) da++; n = Mathf.Min(n, 12 - da); if (figur) n = Mathf.CeilToInt(n * .6f); Ton.Spiele(ruf, transform.position, .6f); if (figur) figur.Tat("Rufen", .9f);
            for (int i = 0; i < n; i++) { float a = Random.value * 6.28f; string id = art switch { Art.Gesicht => "schemen", Art.Alte => i % 4 == 3 ? "salz" : "krabbe", Art.Beisser => "welpe", Art.Skarg => i % 3 == 2 ? "werfer" : "rotfang", Art.Torbrecher => i % 4 == 3 ? "brandwerfer" : "grubenlaeufer", Art.Urgash => i % 4 == 3 ? "brandwerfer" : i == 0 && Abschnitt == 2 ? "kampfreisser" : "aschhaut", Art.Hueter => i % 4 == 3 ? "hortklinge" : i % 4 == 2 ? "schuppenspeer" : "kobold", Art.Drache => i % 4 == 3 ? "taurwacht" : "kettenknecht", _ => i % 4 == 3 ? "speier" : "brut" }; var p = heim + new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)) * Random.Range(7, 10f); if (!G.Frei(p)) continue; Wirkung.Rauch(p + Vector3.up * .6f, new Color(.7f, .68f, .62f, .6f), 5); Spiel.I.Spaeter(.3f + i * .08f, () => { if (!this || tot || friedlich || kniet) return; var g = Setze(Daten.I.Gegner(id), p, null); g.Wecke(); }); }
        }
        /// Die Webmutter springt zur Decke, die Alte gräbt sich ein, das Gesicht vergeht im Nebel. Alle kommen dort wieder, wo der Kreis steht.
        void Sturz()
        {
            tatT = 3.2f; Ducken(.5f); var k = spinne ? spinne.transform : figur.transform; float hoch = art == Art.Alte ? -1 : 1; Spiel.I.Spaeter(.5f, () =>
            {
                if (!this || tot || friedlich) return; weg = 1; Ton.Spiele(art == Art.Gesicht ? "SchemenRuf" : "Sprung", transform.position); var von = transform.position; Wirkung.Rauch(von + Vector3.up * .8f, art == Art.Gesicht ? new Color(.55f, .75f, .9f, .6f) : new Color(.4f, .36f, .33f, .5f), 12, 1.5f, 2); if (art == Art.Gesicht) k.gameObject.SetActive(false); else Spiel.I.Jeden(.45f, dt => { if (this) k.localPosition += Vector3.up * dt * (hoch > 0 ? 34 : -9); });
                Spiel.I.Spaeter(.9f, () =>
                {
                    if (!this) return; var ziel = G.Schiebe(Sp.transform.position, 1.4f); Wirkung.Zeichne(Zeichen.Warnkreis, ziel, 4.6f, Rot, 1.25f); if (art == Art.Alte) Spiel.I.Jeden(1.2f, dt => { if (Random.value < dt * 26) { var q = Random.insideUnitCircle * 3; Wirkung.Splitter(ziel + new Vector3(q.x, .1f, q.y), new Color(.34f, .33f, .32f), 2, 4); } });
                    Spiel.I.Spaeter(.95f, () => { if (!this) return; transform.position = ziel; if (art == Art.Gesicht) return; k.localPosition = Vector3.up * (hoch > 0 ? 14 : -4); Spiel.I.Jeden(.3f, dt => { if (this) k.localPosition = Vector3.MoveTowards(k.localPosition, Vector3.zero, dt * (hoch > 0 ? 50 : 16)); }); });
                    Spiel.I.Spaeter(1.25f, () => { if (!this) return; weg = 0; k.gameObject.SetActive(true); k.localPosition = Vector3.zero; if (tot) return; if (figur) figur.Tat("Schnitt3", .6f); Spieler.Welle(ziel, 5, zauber, art == Art.Gesicht ? "eis" : "erde"); Spiel.I.Wackle(.9f); Ton.Spiele(art == Art.Gesicht ? "Einschlag_eis" : "Einschlag_erde", ziel); Jeder(() => { var z = Sp.transform.position - ziel; z.y = 0; if (z.magnitude < 4.8f) Verletze(1.7f, z.normalized * 12); }); });
                });
            });
        }
        /// Die Alte ruft die See: Wellen rollen in Bahnen über den Kampfplatz, zwei Bahnen bleiben frei. Hinter dem Hüter atmet der Hort, heiß und schwer. Urgash ruft neun Namen: Neun Bahnen brennen, eine nach der anderen, drei Stämme schweigen.
        void Flut()
        {
            tatT = 1.6f; Ducken(1.0f); Ton.Spiele(ruf, transform.position, .8f); var vor = -Spiel.I.hallen.ringSeite; var quer = new Vector3(Mathf.Abs(vor.z), 0, Mathf.Abs(vor.x)); bool brand = art == Art.Urgash, heiss = art == Art.Hueter; int N = brand ? 9 : 7, H = N / 2; float B = brand ? 3.05f : 3.9f; const float L = 14; float warte = brand ? 1.15f : 1.35f; bool herum = Random.value < .5f; if (brand) tatT = 2.6f; int held = Mathf.Clamp(Mathf.RoundToInt(Vector3.Dot(Sp.transform.position - heim, quer) / B) + H, 0, N - 1); int f1 = Mathf.Clamp(held + (Random.value < .5f ? -1 : 1), 0, N - 1), f2 = (f1 + Random.Range(2, 5)) % N; if (f1 == held) f1 = held == 0 ? 1 : N - 2; float gier = Quaternion.LookRotation(vor).eulerAngles.y;
            for (int i = 0; i < N; i++)
            {
                if (i == f1 || i == f2 || brand && i == (f2 + 3) % N) continue; float verzug = brand ? (herum ? N - 1 - i : i) * .13f : 0; var mitte = heim + quer * ((i - H) * B); Wirkung.Zeichne(Zeichen.Warnbahn, mitte, B * .47f, brand || heiss ? new Color(1f, heiss ? .52f : .36f, .12f) : new Color(.25f, .7f, 1f), warte + verzug, gier, 0, L); var traf = new HashSet<Kaempe>(); float s = -L;
                Spiel.I.Spaeter(warte + verzug, () => { if (!this || tot || kniet) return; Ton.Spiele(brand ? "Brandsatz" : heiss ? "DracheFeuer" : "Welle", mitte, brand ? .5f : heiss ? .35f : 1); Spiel.I.Jeden(1.0f, dt => { if (!this || tot || friedlich) return; s += dt * L * 2.1f; if (s > L) return; var p = mitte + vor * s; for (int q = 0; q < 2; q++) { var o = p + quer * Random.Range(-B * .5f, B * .5f); if (heiss) { Wirkung.Glut(o + Vector3.up * .8f, new Color(1f, .58f, .20f), 2, .6f, 1.3f, .5f, .7f); Wirkung.Rauch(o + Vector3.up * .7f, new Color(.50f, .38f, .22f, .42f), 1, .5f, 2.4f, .8f); continue; } if (brand) { Wirkung.Glut(o + Vector3.up * .5f, new Color(1f, .42f, .12f), 2, .4f, 1.0f, .42f, 2.4f); if (q == 0) Wirkung.Rauch(o + Vector3.up * .9f, new Color(.13f, .10f, .09f, .5f), 1, .4f, 1.8f, .9f); continue; } Wirkung.Rauch(o + Vector3.up * .7f, new Color(.62f, .80f, .88f, .75f), 1, .4f, 2.1f, .7f); Wirkung.Splitter(o, new Color(.65f, .85f, .95f), 1, 5); } Jeder(() => { var z = Sp.transform.position - p; if (!traf.Contains(Sp) && Mathf.Abs(Vector3.Dot(z, vor)) < 1.1f && Mathf.Abs(Vector3.Dot(z, quer)) < B * .48f && !Sp.Unverwundbar) { traf.Add(Sp); Verletze(1.4f, vor * 14); Spiel.I.Wackle(.4f); } }); }); });
            }
            Spiel.I.Spaeter(warte, () => Spiel.I.Wackle(.5f));
        }
        /// Das Gesicht zieht einen Ring aus Kälte um den Helden, der sich schließt. Er hat immer eine Lücke.
        void Reigen()
        {
            tatT = 2.1f; Ducken(1.2f); Ton.Spiele("SchemenRuf", transform.position); var m = Sp.transform.position; int luecke = Random.Range(0, 12); for (int ring = 0; ring < 3; ring++) { float rad = 6.4f - ring * 2.2f; int n = ring == 0 ? 12 : ring == 1 ? 8 : 4; float ab = ring * .8f; for (int i = 0; i < n; i++) { float w = i * 360f / n; if (Mathf.Abs(Mathf.DeltaAngle(w, luecke * 30)) < (ring == 2 ? 50 : 36)) continue; var p = m + Quaternion.Euler(0, w, 0) * Vector3.forward * rad; if (G.Frei(p)) Spiel.I.Spaeter(ab, () => { if (this && !tot) Kreis(p, 1.6f, 1.0f, .9f, false); }); } }
        }
        /// Der Knochenbeißer stampft, und der Boden bricht dort auf, wo man hinlaufen will.
        void Beben() { tatT = 1.4f; Ducken(.7f); Ton.Spiele(ruf, transform.position, .7f); int n = 4 + Abschnitt * 2; for (int i = 0; i < n; i++) { var q = Random.insideUnitCircle * (i == 0 ? .3f : 6.5f); var p = Sp.transform.position + new Vector3(q.x, 0, q.y); if (G.Frei(p)) Spiel.I.Spaeter(.2f + i * .13f, () => { if (this && !tot) Kreis(p, 1.9f, .95f, 1, false); }); } }
        /// Die Hatz: Er verschwindet im Farn und bricht quer über den ganzen Platz hervor, Bahn um Bahn.
        void Hatz()
        {
            int k = 2 + Abschnitt; const float Takt = 1.15f, Vor = .85f, Dauer = .42f; tatT = 1 + k * Takt; Ducken(.5f); Ton.Spiele(ruf, transform.position); var tier = spinne.transform; Spiel.I.Spaeter(.5f, () => { if (!this || tot || friedlich) return; weg = 1; Farn(transform.position); tier.gameObject.SetActive(false); });
            for (int i = 0; i < k; i++) { bool ende = i == k - 1; Spiel.I.Spaeter(.7f + i * Takt, () =>
            {
                if (!this || tot || friedlich) return; var m = Sp.transform.position + new Vector3(Random.Range(-.8f, .8f), 0, Random.Range(-.8f, .8f)); var r = Quaternion.Euler(0, Random.value * 360, 0) * Vector3.forward; var von = Kante(m, -r); var bis = Kante(m, r); r = (bis - von).normalized; float weit = (bis - von).magnitude; var traf = new HashSet<Kaempe>(); Wirkung.Zeichne(Zeichen.Warnbahn, (von + bis) / 2, 1.7f, Rot, Vor, Quaternion.LookRotation(r).eulerAngles.y, 0, weit / 2); Farn(von);
                Spiel.I.Spaeter(Vor, () => { if (!this || tot || friedlich) return; transform.position = von; blick = r; transform.rotation = Quaternion.LookRotation(r); tier.gameObject.SetActive(true); spinne.Biss(Dauer * 1.3f); Ton.Spiele("ReisserAngriff", von); float s = 0; Spiel.I.Jeden(Dauer, dt => { if (!this || tot || friedlich) return; s = Mathf.Min(1, s + dt / Dauer); transform.position = Vector3.Lerp(von, bis, s); Wirkung.Rauch(transform.position + Vector3.up * .3f, new Color(.40f, .34f, .22f, .5f), 1, .5f, 1.6f); Jeder(() => { if (!traf.Contains(Sp) && (Sp.transform.position - transform.position).magnitude < 2.2f && !Sp.Unverwundbar) { traf.Add(Sp); Verletze(1.45f, r * 13); Spiel.I.Wackle(.5f); } }); }); });
                Spiel.I.Spaeter(Vor + Dauer + .02f, () => { if (!this || tot || friedlich) return; if (ende) { weg = 0; transform.position = G.Schiebe(bis, 1.3f); Spiel.I.Wackle(.5f); pause = 1.4f; } else { Farn(bis); tier.gameObject.SetActive(false); } });
            }); }
        }
        static void Farn(Vector3 p) { Wirkung.Rauch(p + Vector3.up * .6f, new Color(.34f, .32f, .18f, .6f), 10, 1.1f, 1.8f); Wirkung.Splitter(p + Vector3.up * .5f, new Color(.16f, .24f, .07f), 18, 6); Ton.Spiele("SchrittGras", p); }
        /// Letzter Punkt auf dem Weg, der noch auf dem Kampfplatz liegt.
        protected Vector3 Kante(Vector3 m, Vector3 r) { var p = m; for (float s = 0; s < 26; s += .5f) { var q = m + r * s; if (Mathf.Abs(q.x - heim.x) > 12.2f || Mathf.Abs(q.z - heim.z) > 12.2f || Vector3.Dot(q - heim, Spiel.I.hallen.ringSeite) > 8) break; p = q; } return p; }
        /// Skarg schlägt die Axt in die Furt: Ringe aus Wasser laufen nach außen. Wer im richtigen Augenblick rollt, bleibt trocken.
        void Wogen()
        {
            int k = 1 + Abschnitt; tatT = 1.2f + k * .85f; if (figur) figur.Lauf("Lauern"); Ton.Spiele(ruf, transform.position); var m = transform.position; Wirkung.Zeichne(Zeichen.Warnkreis, m, 3, Rot, .95f);
            for (int i = 0; i < k; i++) Spiel.I.Spaeter(.95f + i * .85f, () =>
            {
                if (!this || tot || kniet) return; figur.Tat("Schnitt3", .6f); Ton.Spiele("Welle", m); Ton.Spiele("Einschlag_erde", m); Spiel.I.Wackle(.5f); Wirkung.Zeichne(Zeichen.Welle, m, 16, new Color(.55f, .80f, .92f) * .6f, 2.2f); float rad = 0, lauf = 0; // der Ring, der trifft, ist genau der Ring, den man sieht
                var traf = new HashSet<Kaempe>();
                Spiel.I.Jeden(1.8f, dt => { if (!this || tot || kniet) return; lauf += dt / 2.2f; rad = 14.4f * (1 - Mathf.Pow(1 - Mathf.Min(1, lauf), 2.5f)); for (int q = 0; q < 5; q++) { var p = m + Quaternion.Euler(0, Random.value * 360, 0) * Vector3.forward * rad; if (!G.Frei(p)) continue; Wirkung.Splitter(p + Vector3.up * .1f, new Color(.75f, .87f, .92f), 2, 4.5f); if (q == 0) Wirkung.Rauch(p + Vector3.up * .3f, new Color(.72f, .82f, .86f, .35f), 1, .2f, 1.1f, .4f); } Jeder(() => { var z = Sp.transform.position - m; z.y = 0; if (!traf.Contains(Sp) && Mathf.Abs(z.magnitude - rad) < .75f && !Sp.Unverwundbar) { traf.Add(Sp); Verletze(1.15f, z.normalized * 10); } }); });
            });
        }
        /// Der Torbrecher reißt Brocken aus dem Pflaster und wirft sie dorthin, wo man gleich steht.
        void Truemmer()
        {
            int k = 2 + Abschnitt; tatT = .5f + k * .42f; Pose(.7f, false); Ton.Spiele("TrollAngriff", transform.position); for (int i = 0; i < k; i++) { int j = i; Spiel.I.Spaeter(.35f + i * .42f, () => { if (!this || tot || friedlich) return; Pose(.5f); var p = Sp.transform.position + (j % 2 == 1 ? new Vector3(Random.Range(-3.4f, 3.4f), 0, Random.Range(-3.4f, 3.4f)) : Vector3.zero); if (!G.Frei(p)) p = Sp.transform.position; var von = transform.position + Vector3.up * 3.2f; float s = 0; Kreis(p, 2.1f, .95f, 1.05f, false); Spiel.I.Spaeter(.25f, () => Spiel.I.Jeden(.7f, dt => { s = Mathf.Min(1, s + dt / .7f); var o = Vector3.Lerp(von, p, s) + Vector3.up * Mathf.Sin(s * Mathf.PI) * 2.4f; Wirkung.Splitter(o, new Color(.38f, .36f, .35f), 2, 1.2f); Wirkung.Rauch(o, new Color(.36f, .33f, .31f, .55f), 1, .12f, .9f, .4f); })); }); }
        }
        /// Seine Herren schießen in den eigenen Mann hinein.
        void Hagel() { tatT = 1.1f; Ducken(1.0f); Ton.Spiele("Kette", transform.position, .8f); int n = 5 + Abschnitt * 2; for (int i = 0; i < n; i++) { var q = Random.insideUnitCircle * 9.5f; var p = i % 4 == 0 ? Sp.transform.position : heim + new Vector3(q.x, 0, q.y); if (!G.Frei(p)) continue; Spiel.I.Spaeter(.25f + i * .22f, () => { if (this && !tot && !friedlich) Beschuss.Wurf(p, 2.4f, 1.45f, schaden * 1.15f, this); }); } }
        /// Rammstoß: quer über den Platz, bis Stein kommt. Danach steht er benommen da, und das ist der Augenblick.
        void Rammstoss()
        {
            const float Vor = 1.0f; tatT = Vor + 3.6f; Ducken(Vor); Ton.Spiele(ruf, transform.position); var r = Sp.transform.position - transform.position; r.y = 0; r = r.sqrMagnitude > .1f ? r.normalized : blick; blick = r; var von = transform.position; var bis = Kante(von, r); float weit = Mathf.Max(3, (bis - von).magnitude), dauer = weit / 13; Wirkung.Zeichne(Zeichen.Warnbahn, (von + bis) / 2, 1.6f, Rot, Vor, Quaternion.LookRotation(r).eulerAngles.y, 0, weit / 2); var traf = new HashSet<Kaempe>(); float s = 0;
            Spiel.I.Spaeter(Vor, () =>
            {
                if (!this || tot || friedlich) return; Ton.Spiele("TrollAngriff", von); Spiel.I.Jeden(dauer, dt => { if (!this || tot || friedlich) return; s = Mathf.Min(1, s + dt / dauer); transform.position = Vector3.Lerp(von, bis, s); if (Random.value < dt * 30) Wirkung.Rauch(transform.position + Vector3.up * .3f, new Color(.40f, .36f, .33f, .5f), 1, .8f, 1.7f); Jeder(() => { if (!traf.Contains(Sp) && (Sp.transform.position - transform.position).magnitude < 2.3f && !Sp.Unverwundbar) { traf.Add(Sp); Verletze(1.5f, r * 14); Spiel.I.Wackle(.6f); } }); });
                Spiel.I.Spaeter(dauer + .02f, () => { if (!this || tot || friedlich) return; transform.position = G.Schiebe(bis, 1.2f); Ton.Spiele("Ramme", bis); Spiel.I.Wackle(1); Spiel.I.Halt(.06f); Wirkung.Splitter(bis + r + Vector3.up, new Color(.45f, .43f, .41f), 26, 8); Wirkung.Rauch(bis + r, new Color(.42f, .38f, .35f, .6f), 10, 1.2f, 2); schockT = 2.4f; tatT = 2.4f; pause = .4f; Spiel.I.ui.Zahl(Brust + Vector3.up * 1.4f, "benommen", new Color(1, .85f, .5f), true); });
            });
        }
        /// Eine Bahn durch den Punkt m, in beide Richtungen. Erst die Warnung, dann der Schlag.
        protected void Schneise(Vector3 m, Vector3 r, float halb, float lang, float warte, float mal, System.Action dann = null)
        {
            Wirkung.Zeichne(Zeichen.Warnbahn, m, halb, Rot, warte, Quaternion.LookRotation(r).eulerAngles.y, 0, lang); Spiel.I.Spaeter(warte, () => { if (!this || tot || friedlich) return; dann?.Invoke(); Jeder(() => { var z = Sp.transform.position - m; z.y = 0; var quer = Vector3.Cross(Vector3.up, r); float q = Vector3.Dot(z, quer); if (Mathf.Abs(q) < halb + .25f && Mathf.Abs(Vector3.Dot(z, r)) < lang && !Sp.Unverwundbar) Verletze(mal, quer * Mathf.Sign(q) * 9); }); });
        }
        /// Er holt Luft, dann schwenkt der Feuerstrahl von einer Seite zur anderen. Wer dem Kopf voraus ist, läuft hinein, wer hinter ihm bleibt, lebt.
        void Feuerstoss()
        {
            int mal = Abschnitt == 3 ? 2 : 1; const float Vor = 1.05f, Dauer = 1.5f, Weit = 12.5f, Halb = 48; float seite = Random.value < .5f ? -1 : 1; tatT = Vor + mal * (Dauer + .15f) + .3f; var zu = Sp.transform.position - transform.position; zu.y = 0; var mitte = zu.sqrMagnitude > .1f ? zu.normalized : blick; Vector3 Strahl(float w) => Quaternion.Euler(0, w * seite, 0) * mitte; blick = Strahl(-Halb); Dr.Ducke(.6f); Ton.Spiele("DracheAngriff", transform.position); Spiel.I.Spaeter(.55f, () => { if (this && !friedlich) Dr.Speie(tatT + .1f); });
            for (int i = 0; i < 5; i++) { var r = Strahl(-Halb + i * Halb / 2); Wirkung.Zeichne(Zeichen.Warnbahn, transform.position + r * (Weit * .5f + 1.5f), 1.5f, new Color(1f, .40f, .12f), Vor + i * Dauer / 5, Quaternion.LookRotation(r).eulerAngles.y, 0, Weit * .5f - 1); }
            for (int m = 0; m < mal; m++)
            {
                bool rueck = m == 1; float s = 0, ruhe = 0; Spiel.I.Spaeter(Vor + m * (Dauer + .15f), () => { if (!this || tot || friedlich) return; Ton.Spiele("DracheFeuer", Dr.Maul); Spiel.I.Jeden(Dauer, dt =>
                {
                    if (!this || tot || friedlich || Sp.tot) return; s += dt / Dauer; ruhe -= dt; bool bereit = ruhe <= 0; float k = rueck ? 1 - s : s; blick = Strahl(Mathf.Lerp(-Halb, Halb, k)); var maul = Dr.Maul; var r = transform.forward; Spiel.I.Wackle(.22f); for (int q = 0; q < 6; q++) { float l = Random.value * Random.value + .02f; l = Mathf.Sqrt(l) * Weit * .92f; var p = maul + r * l; p.y = Mathf.Lerp(maul.y, .35f, Mathf.Min(1, l / (Weit * .55f))); Wirkung.Glut(p, Color.Lerp(new Color(1f, .78f, .38f), new Color(1f, .34f, .08f), l / Weit), 2, .12f + l * .07f, .7f + l * .12f, .34f, 1.2f); if (q == 0) Wirkung.Rauch(p + Vector3.up * .8f, new Color(.12f, .09f, .08f, .4f), 1, .4f, 1.8f, .9f); }
                    if (Random.value < dt * 9) Wirkung.Licht(maul + r * 3, new Color(1f, .55f, .2f), 60, 13, .25f); Jeder(() => { var z = Sp.transform.position - transform.position; z.y = 0; if (bereit && z.magnitude < Weit + 1 && z.magnitude > 1 && Vector3.Angle(r, z) < 10 && !Sp.Unverwundbar) { ruhe = .4f; Verletze(.75f, r * 5); } });
                }); });
            }
        }
        /// Einmal um sich selbst. Nah dran ist das der falsche Ort.
        void Schwanzfeger()
        {
            const float Vor = .95f, Weit = 6.4f; tatT = Vor + 1; Ducken(.6f); Ton.Spiele("Kettenzug", transform.position); var m = transform.position; Wirkung.Zeichne(Zeichen.Warnkreis, m, Weit, Rot, Vor); Spiel.I.Spaeter(Vor - .22f, () => { if (this && !friedlich) Dr.Wedle(.75f); });
            Spiel.I.Spaeter(Vor, () => { if (!this || tot || friedlich) return; Ton.Spiele("Fluegel", m); Ton.Spiele("Einschlag_erde", m, .7f); Spiel.I.Wackle(.6f); Wirkung.Zeichne(Zeichen.Welle, m, Weit * 1.1f, zauber * 1.6f, .5f); for (int i = 0; i < 18; i++) { var p = m + Quaternion.Euler(0, i * 20, 0) * Vector3.forward * Weit * .8f; Wirkung.Rauch(p + Vector3.up * .3f, new Color(.30f, .29f, .20f, .5f), 1, .5f, 1.9f); Wirkung.Splitter(p, new Color(.20f, .18f, .09f), 2, 6); } Jeder(() => { var z = Sp.transform.position - m; z.y = 0; if (z.magnitude < Weit + .3f) Verletze(1.4f, z.normalized * 13); }); });
        }
        /// Er reißt an den Ketten, und sie peitschen quer über den Platz, erst dort, wo sie liegen, dann dazwischen.
        void Kettenriss()
        {
            int k = Abschnitt; const float Takt = 1.0f; tatT = .5f + k * Takt; Ducken(.9f); Ton.Spiele(ruf, transform.position, .8f); foreach (var c in Dr.Ketten) c.Zucke(k * Takt + .6f);
            for (int i = 0; i < k; i++) { int j = i; Spiel.I.Spaeter(.15f + i * Takt, () => { if (!this || tot || friedlich) return; for (int q = 0; q < 2; q++) { var r = Quaternion.Euler(0, 45 + q * 90 + (j % 2) * 45, 0) * Vector3.forward; Schneise(heim, r, 1.25f, 12.5f, .9f, 1.25f, () => { Ton.Spiele("Kettenzug", heim + r * 5); Spiel.I.Wackle(.4f); for (int s = -10; s <= 10; s++) { var p = heim + r * s * 1.2f; Wirkung.Funken(p + Vector3.up * .2f, new Color(1f, .82f, .5f) * 1.6f, 1, 5); if (s % 2 == 0) Wirkung.Splitter(p, new Color(.24f, .22f, .14f), 3, 5); } }); } }); }
        }
        /// Er schlägt mit den Flügeln, als könnte er fort. Der Wind schiebt, die Glut regnet.
        void Fluegelsturm()
        {
            const int K = 3; const float Takt = .72f; tatT = .5f + K * Takt + .4f; Dr.Schlage(K * Takt + .5f); Ton.Spiele(ruf, transform.position, .7f); for (int i = 0; i < K; i++) Spiel.I.Spaeter(.45f + i * Takt, () => { if (!this || tot || friedlich) return; Ton.Spiele("Fluegel", transform.position); Spiel.I.Wackle(.35f); var m = transform.position; Wirkung.Zeichne(Zeichen.Welle, m, 13, new Color(.75f, .72f, .60f) * .35f, .7f); for (int q = 0; q < 14; q++) { var r = Quaternion.Euler(0, Random.value * 360, 0) * Vector3.forward; Wirkung.Rauch(m + r * Random.Range(3f, 8f) + Vector3.up * .3f, new Color(.34f, .33f, .24f, .4f), 1, .4f, 1.7f, .7f); } Jeder(() => { var z = Sp.transform.position - m; z.y = 0; if (!Sp.Unverwundbar) Sp.Wehe(z.normalized * Mathf.Lerp(17, 8, z.magnitude / 13)); }); });
            int n = 4 + Abschnitt * 3; for (int i = 0; i < n; i++) { var q = Random.insideUnitCircle * 9.5f; var p = i % 3 == 0 ? Sp.transform.position : heim + new Vector3(q.x, 0, q.y); if (G.Frei(p)) Spiel.I.Spaeter(.5f + i * .17f, () => { if (this && !tot && !friedlich) { Kreis(p, 1.7f, 1.0f, .85f, false); Spiel.I.Spaeter(.55f, () => { float s = 0; Spiel.I.Jeden(.45f, dt => { s += dt / .45f; Wirkung.Glut(p + new Vector3(0, 9 * (1 - s), 0), new Color(1f, .50f, .16f), 2, .12f, .6f, .35f, .2f); }); }); } }); }
        }
        /// Der Drache legt den Kopf nieder. Drei Ketten sind gesprungen, die vierte hätte der Held noch gelöst. Morcáno ist schneller, und niemand hält ihn auf.
        void Blutbanner()
        {
            friedlich = true; leben = 1; brandT = 0; weg = 0; tatT = 99; var dr = Dr; foreach (var z in FindObjectsByType<Zone>()) if (z.Feindlich) Destroy(z.gameObject); foreach (var g in Alle.ToArray()) if (g != this && !g.tot && g.wach) g.Treffe(new Schlag { schaden = 99999, von = Sp }); int los = 0; foreach (var k in dr.Ketten) if (!k.Gerissen && los++ == 0) k.Reisse(); dr.Speie(0); dr.Schlage(0); dr.Lege(Drache.Lage.Liegt); Ton.Spiele("Kettenzug", transform.position); Spiel.I.ui.Hinweis("Er legt den Kopf auf den Boden und wartet. Eine Kette noch."); Spiel.I.Besiegt(this);
            var h = Spiel.I.hallen; const float An = 2.4f, Weg = 2.6f; Spiel.I.Spaeter(An, () =>
            {
                if (!this) return; var kopf = dr.Kopfort; kopf.y = 0; var vorn = transform.forward; var quer = Vector3.Cross(Vector3.up, vorn); if (Vector3.Dot(quer, h.ringSeite) < 0) quer = -quer; var ende = kopf + quer * 1.55f + vorn * .3f; Spiel.I.Schau(kopf + quer * .6f, Weg + 4.2f); var von = ende + quer * 6 + h.ringSeite * 9; var o = new GameObject("Morcáno"); o.transform.SetParent(h.transform, false); o.transform.SetPositionAndRotation(von, Quaternion.LookRotation(ende - von)); o.transform.localScale = Vector3.one * 1.06f; var f = Instantiate(Bestand.I.Figur("Morcano"), o.transform).GetComponent<Figur>(); f.Lauf("Rennen", 1.1f); Leib.An(o); float s = 0; Ton.Spiele("Elbenruf", von);
                Spiel.I.Jeden(Weg + .1f, dt => { if (!o) return; s = Mathf.Min(1, s + dt / Weg); o.transform.position = Vector3.Lerp(von, ende, s); if (s > .9f) o.transform.rotation = Quaternion.Slerp(o.transform.rotation, Quaternion.LookRotation(-quer), dt * 14); });
                Spiel.I.Spaeter(Weg - .05f, () => { if (f) { o.transform.rotation = Quaternion.LookRotation(-quer); f.Tat("Schnitt3", .8f); } });
                Spiel.I.Spaeter(Weg + .34f, () => { if (!this) return; var p = kopf + Vector3.up * .6f; Wirkung.Zeichne(Zeichen.Hieb, ende - quer * .2f, 2.6f, new Color(1f, .30f, .20f) * 2, .35f, Quaternion.LookRotation(-quer).eulerAngles.y, 130); Wirkung.Funken(p, new Color(1f, .70f, .35f) * 2, 26, 7); Ton.Spiele("Volltreffer", p); Ton.Spiele("DracheTod", p); Spiel.I.Halt(.45f); Spiel.I.Wackle(.9f); float g = 1; Spiel.I.Jeden(3, dt => { if (!this) return; g = Mathf.Max(0, g - dt / 2.4f); dr.Schein(Farbe * g * g); Wirkung.Glut(kopf + Vector3.up * .5f, new Color(1f, .52f, .18f) * g, 1, .8f, .35f, 1.6f, 1.6f); }); dr.Stirb(); });
                Spiel.I.Spaeter(Weg + 1.5f, () => { if (f) { f.Lauf("Lauern", 1, .4f); Wirkung.Zeichne(Zeichen.Schein, kopf, 2.2f, new Color(.42f, .02f, .01f), 9); } }); // das Banner in das Blut
                Spiel.I.Spaeter(Weg + 3.2f, () => { if (f) f.Lauf("Stehen", 1, .5f); }); for (int i = 0; i < 3; i++) { int j = i; Spiel.I.Spaeter(Weg + 3.0f + i * .8f, () => { if (this) Drache.Schattenflug(heim + new Vector3((j - 1) * 5, 0, (j - 1) * -3), new Vector3(.4f, 0, 1), 3.2f - j * .4f, 3.6f, 15); }); }
                Spiel.I.Spaeter(Weg + 4.4f, () => { if (this) Spiel.I.MutterBesiegt(heim); }); Spiel.I.Spaeter(Weg + 6.5f, () => { if (!o) return; f.Lauf("Gehen"); Spiel.I.Jeden(9, dt => { if (!o) return; var r = von - o.transform.position; r.y = 0; if (r.magnitude < .5f) { Destroy(o); return; } o.transform.rotation = Quaternion.Slerp(o.transform.rotation, Quaternion.LookRotation(r), dt * 5); o.transform.position += r.normalized * 1.8f * dt; }); });
            });
        }
        /// Die Kette springt. Niemand hat ihn je gefragt, und jetzt muss er nicht mehr. Er lässt die Ramme fallen und geht.
        void Losgelassen()
        {
            friedlich = true; leben = 1; brandT = 0; tatT = 99; foreach (var g in Alle.ToArray()) if (g != this && !g.tot && g.wach) g.Treffe(new Schlag { schaden = 99999, von = Sp }); var hals = transform.position + Vector3.up * 3; Ton.Spiele("Kette", hals); Spiel.I.Halt(.25f); Spiel.I.Wackle(.7f); Wirkung.Funken(hals, new Color(1, .75f, .4f) * 2, 30, 8); Wirkung.Splitter(hals, new Color(.30f, .27f, .25f), 18, 6); Spiel.I.ui.Hinweis("Die Kette springt"); spinne.Ducke(1.4f); var troll = (Troll)spinne;
            Spiel.I.Spaeter(.9f, () => { if (this) troll.Lass(); }); Spiel.I.Spaeter(1.3f, () => { if (this) Ton.Spiele("TrollTod", transform.position); }); Spiel.I.Besiegt(this); var ziel = heim + Spiel.I.hallen.ringSeite * 9.5f; Spiel.I.Spaeter(1.6f, () => { if (this) Spiel.I.MutterBesiegt(heim); });
            Spiel.I.Spaeter(2.3f, () => Spiel.I.Jeden(16, dt => { if (!this) return; var z = ziel - transform.position; z.y = 0; if (z.magnitude < .4f) ziel += Spiel.I.hallen.ringSeite * 20; blick = Vector3.Slerp(blick, z.normalized, dt * 2.2f); transform.position += transform.forward * 2.0f * dt; Dreh(dt); })); Spiel.I.Spaeter(18.4f, () => { if (this) Destroy(gameObject); });
        }
        /// Urgash gehört Nárion. Der Held hat ihn auf die Knie gebracht, das Schwert kommt aus der Nacht.
        void Narion()
        {
            var h = Spiel.I.hallen; var ziel = transform.position; var her = -blick; if (Vector3.Dot(her, h.ringSeite) > .2f) her = -her; her.y = 0; her.Normalize(); var quer = Vector3.Cross(Vector3.up, her); Ton.Spiele("Elbenruf", Sp.transform.position); var rot = Daten.Farbe(Daten.I.HausVon("narendur").farbe); const float Dauer = 2.5f;
            for (int i = 0; i < 5; i++)
            {
                bool er = i == 0; var ende = ziel + her * (er ? 1.75f : 4.2f + i % 2) + quer * (er ? 0 : (i - 2.5f) * 2.1f); var von = ende + her * 15; var o = new GameObject(er ? "Nárion" : "Krieger Nárendurs"); o.transform.SetParent(h.transform, false); o.transform.SetPositionAndRotation(von, Quaternion.LookRotation(-her)); var f = Instantiate(Bestand.I.Figur(er ? "Narion" : "Wache"), o.transform).GetComponent<Figur>(); f.Hausfarbe(rot); if (er) o.transform.localScale = Vector3.one * 1.06f; f.Lauf("Rennen", 1.15f); Leib.An(o); float s = 0, d = Dauer + (er ? 0 : .25f + i * .12f); Spiel.I.Jeden(d + .1f, dt => { if (!o) return; s = Mathf.Min(1, s + dt / d); o.transform.position = Vector3.Lerp(von, ende, s); if (s >= 1 && !er) f.Lauf("Bereit"); });
                if (!er) continue; Spiel.I.Spaeter(Dauer - .12f, () => { if (f) f.Tat("Schnitt3", .75f); }); Spiel.I.Spaeter(Dauer + 1.1f, () => { if (f) f.Lauf("Bereit", 1, .3f); });
            }
            Spiel.I.Spaeter(Dauer + .26f, () => { if (!this) return; var p = Brust; Wirkung.Zeichne(Zeichen.Hieb, ziel + her * 1.7f, 3.2f, new Color(1, .92f, .75f) * 2.2f, .35f, Quaternion.LookRotation(-her).eulerAngles.y, 130); Wirkung.Funken(p, new Color(1, .85f, .6f) * 2, 28, 8); Wirkung.Licht(p, new Color(1, .85f, .6f), 80, 14, 1.2f); Ton.Spiele("Volltreffer", p); Spiel.I.Wackle(1); Spiel.I.Halt(.35f); weg = 0; tot = true; leben = 0; Stirb(new Schlag()); });
        }
        /// Skarg gehört Tirissë. Der Held bricht ihn nur, der Speer kommt vom anderen Ufer.
        protected override bool Rettung()
        {
            if (art == Art.Torbrecher) { if (!friedlich) Losgelassen(); return true; } if (art == Art.Drache) { if (!friedlich) Blutbanner(); leben = 1; return true; } if (!Haeuptling) return false; if (kniet) { leben = 1; return true; } kniet = true; leben = 1; brandT = 0; weg = 1; figur.transform.localPosition = Vector3.zero; figur.Tat("Getroffen", .5f); foreach (var g in Alle.ToArray()) if (g != this && !g.tot && g.wach) g.Treffe(new Schlag { schaden = 99999, von = Sp }); Spiel.I.Halt(.2f); Spiel.I.Wackle(.6f); Spiel.I.ui.Hinweis(art == Art.Urgash ? "Urgash kniet. Um ihn herum weiß niemand mehr, zu wem er gehört." : "Skarg kniet im Wasser. Er lacht noch immer."); if (art == Art.Urgash) { Spiel.I.Spaeter(.45f, () => { if (this) figur.Lauf("Lauern", .5f); }); Spiel.I.Spaeter(1.3f, () => { if (this) Narion(); }); return true; }
            Spiel.I.Spaeter(.45f, () => { if (this) figur.Lauf("Lauern", .5f); }); Spiel.I.Spaeter(1.0f, () => { if (this) Ton.Spiele("Horn", Sp.transform.position); }); var her = Quaternion.Euler(0, 24, 0) * -blick; if (Vector3.Dot(her, new Vector3(1, 0, 1)) > .3f) her = -her;
            Spiel.I.Spaeter(3.1f, () =>
            {
                if (!this) return; var speer = Instantiate(Bestand.I.speer, Spiel.I.hallen.transform); speer.transform.localScale = Vector3.one * 1.35f; var von = transform.position + her * 17 + Vector3.up * 7; var nach = transform.position + Vector3.up * 1.35f; float s = 0; speer.transform.SetPositionAndRotation(von, Quaternion.LookRotation(nach - von)); Ton.Spiele("Wurfspeer", nach);
                Spiel.I.Jeden(.5f, dt => { if (!speer) return; s = Mathf.Min(1, s + dt / .42f); speer.transform.position = Vector3.Lerp(von, nach, s); Wirkung.Glut(speer.transform.position, new Color(.85f, .92f, 1f), 2, .06f, .35f, .4f, 0); });
                Spiel.I.Spaeter(.46f, () => { if (!this) return; if (speer) { speer.transform.position = nach; speer.transform.SetParent(figur.animator.GetBoneTransform(HumanBodyBones.Chest) ?? figur.transform, true); } Wirkung.Funken(nach, new Color(.9f, .95f, 1f) * 2, 26, 8); Wirkung.Licht(nach, new Color(.8f, .9f, 1f), 70, 14, 1.2f); Ton.Spiele("Einschlag_erde", nach); Spiel.I.Wackle(1); Spiel.I.Halt(.3f); weg = 0; tot = true; leben = 0; Stirb(new Schlag()); });
            }); return true;
        }
        protected override void Sterbe(Schlag s) { base.Sterbe(s); if (spinne) spinne.transform.localPosition = Vector3.zero; foreach (var g in Alle.ToArray()) if (g != this && !g.tot && g.wach) g.Treffe(new Schlag { schaden = 99999, von = Sp }); for (int i = 0; i < 6; i++) { int j = i; var p = transform.position + Random.insideUnitSphere * 2; Spiel.I.Spaeter(i * .16f, () => { Spieler.Welle(new Vector3(p.x, 0, p.z), 3 + j * .5f, Color.Lerp(zauber, new Color(1, .8f, .4f), j / 5f), "licht"); }); } Spiel.I.MutterBesiegt(transform.position); }
    }
}
