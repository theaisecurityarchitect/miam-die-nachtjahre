using System;
using System.Linq;
using UnityEngine;
using UnityEngine.UIElements;

namespace Nachtjahre
{
    /// Schmiede am Schrein: links das Stück wählen, in der Mitte ansehen, rechts eine von vier Arbeiten. Preis und Ergebnis stehen immer vorher da.
    public partial class Oberflaeche
    {
        static readonly (string name, string bild, string strich)[] Arbeiten = { ("Härten", "Zeichen/haerten", "M 20 20 L 44 20 L 48 34 L 36 46 L 20 40 Z M 42 40 L 82 84 M 82 84 L 74 90 L 36 48"), ("Zusätze", "Zeichen/zusaetze", "M 50 10 C 78 10 92 36 82 58 M 82 58 L 90 46 M 82 58 L 70 50 M 50 90 C 22 90 8 64 18 42 M 18 42 L 10 54 M 18 42 L 30 50 O 50 50 10"), ("Fassungen", "Zeichen/fassungen", SteinP), ("Mächte", "Zeichen/maechte", "M 50 8 L 58 42 L 92 50 L 58 58 L 50 92 L 42 58 L 8 50 L 42 42 Z") };
        Stueck werkstueck; int arbeit;
        void Arbeitswechsel(int d) { Ton.Klick(); arbeit = (arbeit + d + Arbeiten.Length) % Arbeiten.Length; Oeffne(offen); }
        bool Werkbar(Stueck s) => arbeit != 3 || s.Kraft != null || s.seltenheit == 2;

        void Schmiede()
        {
            var leib = Haupttafel("Schmiede", "{ReiterLinks} {ReiterRechts} Arbeit wechseln"); if (werkstueck == null || !H.an.Contains(werkstueck) && !H.rucksack.Contains(werkstueck)) werkstueck = H.an.OrderByDescending(s => s.seltenheit).FirstOrDefault() ?? H.rucksack.FirstOrDefault();
            // Auswahl
            var ro = Rolle("werkwahl"); VisualElement Reihe(string titel, System.Collections.Generic.IEnumerable<Stueck> l, bool an) { var g = E("gitter"); foreach (var s in l) { var st = s; var f = Fach(s, null, an); f.name = an ? s.platz : ""; f.EnableInClassList("matt", !Werkbar(s)); f.EnableInClassList("erwaehlt", s == werkstueck); if (s == werkstueck) f.AddToClassList("vorwahl"); f.RegisterCallback<FocusInEvent>(_ => ro.ScrollTo(f)); Tatbar(f, zwei => { bool schon = werkstueck == st; werkstueck = st; if (schon && Geraet.Pad) wunsch = "tat"; Oeffne(offen); }); if (s != werkstueck) Merkkarte(f, () => Stueckkarte(st)); g.Add(f); } return E("werkgruppe", E("wertekopf", L(titel, "gruppe"), new Trennblatt()), g); }
            ro.Add(Reihe("Getragen", Plaetze.Select(p => H.An(p)).Where(s => s != null), true)); if (H.rucksack.Count > 0) ro.Add(Reihe("Im Rucksack", H.rucksack, false)); leib.Add(E("werkspalte", ro));
            var amboss = E("amboss"); if (werkstueck != null) { var k = Stueckkarte(werkstueck); k.AddToClassList("gross_"); amboss.Add(new Schimmer(Zier.A(werkstueck.Schein, .26f), "ambossschein")); var r = Rolle("ambossrolle"); r.Add(k); amboss.Add(r); } leib.Add(amboss);
            var re = E("arbeitsspalte"); var reiter = E("arbeitsreiter"); for (int i = 0; i < Arbeiten.Length; i++) { int n = i; var b = new Button(() => Arbeitswechsel(n - arbeit)) { focusable = false }; b.AddToClassList("unterreiter"); b.EnableInClassList("an", i == arbeit); b.Add(Bild(Arbeiten[i].bild, Arbeiten[i].strich, i == arbeit ? Zier.Gold : new Color(.66f, .64f, .6f), "reiterbild")); b.Add(L(Arbeiten[i].name, "reitername")); reiter.Add(b); }
            re.Add(reiter); var ar = E("arbeit"); re.Add(ar); leib.Add(re); if (werkstueck == null) { ar.Add(L("Du trägst nichts, woran sich arbeiten ließe.", "infotext")); return; }
            switch (arbeit) { case 0: Haerten(ar, werkstueck); break; case 1: Zusaetze(ar, werkstueck); break; case 2: Fassungen(ar, werkstueck); break; default: Maechte_(ar, werkstueck); break; }
        }
        /// Knopf mit Preis. Reicht die Glut nicht, bleibt er wählbar und sagt warum. frage: Was nicht rückgängig zu machen ist, will ein zweites Mal gedrückt werden.
        Button Tat(string text, int kosten, Func<bool> tu, string ton = "Haerten", string grund = null, string frage = null)
        {
            Label l = null; bool sicher = false; Button b = null; b = K("", () =>
            {
                if (grund != null) { Hinweis(grund); return; } if (H.glut < kosten) { Hinweis($"Dir fehlen {kosten - H.glut} Glut"); return; } if (frage != null && !sicher) { sicher = true; l.text = frage; b.AddToClassList("warnung"); return; }
                if (tu()) { Ton.Spiele(ton, S.transform.position); Neu(); } else Hinweis("Das geht mit diesem Stück nicht");
            }, "tat"); b.Add(l = L(text, "tattext")); if (kosten > 0) b.Add(E("preis", Bild("Zeichen/glut", FlammeP, An, "glutbild"), L(kosten.ToString(), H.glut < kosten ? "preiszahl zuviel" : "preiszahl"))); b.EnableInClassList("aus", grund != null || H.glut < kosten); return b;
        }
        void Haerten(VisualElement e, Stueck s)
        {
            bool voll = s.haertung >= Stueck.MaxHaertung; e.Add(L("Glut und Hammer: Jede Härtung hebt Grundwerte und Zusätze um 8 %. Ränge, Steine und Mächte bleiben, wie sie sind.", "infotext")); var p = E("stufenreihe"); for (int i = 0; i < Stueck.MaxHaertung; i++) p.Add(E(i < s.haertung ? "stufenzeichen da" : i == s.haertung ? "stufenzeichen naechstes" : "stufenzeichen")); e.Add(p); if (voll) { e.Add(L("Mehr hält das Stück nicht aus.", "infospruch")); return; }
            var v = E("vorschau", E("vorschaukopf", L("Wert", "wertname"), L($"+{s.haertung}", "wertzahl"), L($"+{s.haertung + 1}", "wertzahl neu"))); foreach (var x in s.werte.Concat(s.zusaetze.Where(z => !z.wert.StartsWith("rang")).Select(z => new Wert { wert = z.wert, zahl = z.zahl })).GroupBy(x => x.wert).Select(g => new Wert { wert = g.Key, zahl = g.Sum(x => x.zahl) }).Take(9)) v.Add(E("wertzeile", L(Wertname(x.wert), "wertname"), L(Zahl(x.wert, x.zahl * (1 + s.haertung * .08f), true), "wertzahl"), L(Zahl(x.wert, x.zahl * (1 + (s.haertung + 1) * .08f), true), "wertzahl neu"))); e.Add(v);
            var b = Tat($"Auf +{s.haertung + 1} härten", s.Haertekosten, () => H.Haerten(s)); b.name = "tat"; b.AddToClassList("gross"); e.Add(b);
        }
        void Zusaetze(VisualElement e, Stueck s)
        {
            bool gebunden = s.zusaetze.Any(z => z.fest); e.Add(L("Ein Zusatz geht ins Feuer, ein anderer kommt heraus. Welcher, weiß vorher nur die Glut. Seine Stufe sinkt dabei nie.", "infotext")); if (s.zusaetze.Count == 0) { e.Add(L("Dieses Stück trägt keine Zusätze, die sich neu würfeln lassen.", "infospruch")); return; }
            if (s.zusaetze.Count > 1) e.Add(L(gebunden ? "Dieses Stück ist entschieden: Nur der offene Zusatz lässt sich weiter würfeln." : "Achtung: Mit dem ersten Wurf stehen alle anderen Zusätze dieses Stücks für immer fest. Nur der gewürfelte bleibt offen.", gebunden ? "infountertitel" : "warntext"));
            for (int i = 0; i < s.zusaetze.Count; i++)
            {
                int n = i; var z = s.zusaetze[i]; bool geht = H.NeuwurfMoeglich(s, i); var d = Daten.I.ZusatzVon(z.id); var b = geht ? Tat("Neu würfeln", s.Neuwurfkosten, () => H.Neuwurf(s, n), "Glut", null, gebunden || s.zusaetze.Count < 2 ? null : "Andere festlegen?") : null; if (b != null) { b.AddToClassList("schmaltat"); if (e.Q("tat") == null) b.name = "tat"; }
                e.Add(E("zusatzzeile" + (z.fest ? " fest" : ""), E("zusatztext", L(Wertzeile(new Wert { wert = z.wert, zahl = s.Wirkt(z) }), "zusatzwert"), L($"{(d is { hinten: true } ? "hinten" : "vorn")} · Stufe {Roemisch(z.stufe)} von {Roemisch(Daten.I.Hoechste(s.stufe) + 1)}", "stueckart")), b ?? (VisualElement)E("festmarke", Bild("Zeichen/schloss", SchlossP, new Color(.66f, .62f, .54f), "sperrbild"), L("steht fest", "stueckart"))));
            }
        }
        void Fassungen(VisualElement e, Stueck s)
        {
            e.Add(L("Steine wirken je nach Platz anders: an der Waffe, an der Rüstung, am Schmuck.", "infotext")); var r = E("fassungsreihe"); for (int i = 0; i < Mathf.Max(s.MaxFassungen, s.fassungen); i++) { bool da = i < s.fassungen; var f = E(da ? "fassung" : "fassung zu"); if (i < s.steine.Count) { string id = s.steine[i]; f.Add(Steinbild(id)); Merk(f, () => Steintext(id, s)); f.focusable = true; } else f.Add(da ? new Zeichnung(SteinP, new Color(.42f, .43f, .5f), 3) : (VisualElement)Bild("Zeichen/schloss", SchlossP, new Color(.42f, .4f, .38f))); r.Add(f); } e.Add(r);
            var kn = E("tatreihe"); if (s.fassungen < s.MaxFassungen) { var b = Tat("Fassung öffnen", s.Fassenkosten, () => H.Fassen(s)); b.name = "tat"; kn.Add(b); } if (s.steine.Count > 0) kn.Add(Tat("Steine lösen", s.SteineRauskosten, () => H.SteineRaus(s), "Glut")); e.Add(kn);
            e.Add(E("wertekopf", L("Deine Steine", "gruppe"), new Trennblatt())); var v = H.steine.Where(x => x.zahl > 0).OrderByDescending(x => SteinVon(x.id)?.guete ?? 0).ToArray(); if (v.Length == 0) { e.Add(L("Noch keine. Steine fallen von Anführern und liegen in Truhen.", "infountertitel")); return; }
            var ro = Rolle("steinrolle"); var g = E("gitter"); ro.Add(g); foreach (var vo in v) { string id = vo.id, sid = id; int zahl = vo.zahl; bool drei = zahl >= 3 && SteinVon(id) is { guete: < 3 }; var f = E("fach steinfach", Steinbild(id), L(zahl.ToString(), "haertung")); Merk(f, () => Steintext(sid, s) + (drei ? "\n\nDrei gleiche werden ein besserer." : "") + "\f{Waehlen} einsetzen" + (drei ? " {Zweit} drei vereinen" : "")); if (drei) f.Add(E("neumarke")); Tatbar(f, zwei => { if (zwei) { if (H.SteineLegen(sid)) { Ton.Spiele("Haerten", S.transform.position); Neu(); Hinweis("Aus dreien wurde ein besserer"); } else Hinweis("Dafür brauchst du drei gleiche, und Sterne lassen sich nicht weiter vereinen"); return; } if (s.steine.Count >= s.fassungen) { Hinweis("Keine freie Fassung"); return; } if (H.SteinEin(s, sid)) { Ton.Spiele("Aufheben", S.transform.position); Neu(); } }); f.RegisterCallback<FocusInEvent>(_ => ro.ScrollTo(f)); g.Add(f); } e.Add(ro);
        }
        static VisualElement Steinbild(string id, string klasse = "stueckbild") => Bild("Steine/" + id, SteinP, SteinVon(id) is { } st ? Daten.I.ElementFarbe(st.element) : Color.white, klasse);
        static string Steintext(string id, Stueck s) { var st = SteinVon(id); if (st == null) return id; return $"<b><color={Daten.I.ElementVon(st.element).farbe}>{st.name}</color></b>\n\n{Werttext(st.Auf(s.platz))}\n\n<size=90%>Wirkung in diesem Stück ({s.platz})</size>"; }
        void Maechte_(VisualElement e, Stueck s)
        {
            e.Add(L("Eine Macht lässt sich aus einem Stück lösen und bleibt dir für immer. Von da an legst du sie beliebig oft auf meisterliche Stücke am passenden Platz.", "infotext")); VisualElement Kasten(Macht m, float zahl) => E("machtkasten", L(m.name, "machtname"), L(m.Text(zahl), "infotext"), L(string.Join(", ", m.platz.Split(',')), "stueckart")); var eigen = s.Kraft;
            if (eigen != null) { bool an = H.an.Contains(s); e.Add(Kasten(eigen, s.machtZahl)); e.Add(L($"Achtung: {s.name} vergeht dabei{(an ? ", obwohl du es gerade trägst" : "")}. Steine bekommst du zurück.", "warntext")); var b = Tat("Macht lösen", s.MachtLoesenkosten, () => H.MachtLoesen(s), "Glut", s.gesperrt ? "Das Stück ist gesperrt" : null, "Stück wirklich zerstören?"); b.name = "tat"; e.Add(b); }
            e.Add(E("wertekopf", L("Gelöste Mächte", "gruppe"), new Trennblatt())); if (H.maechte.Count == 0) { e.Add(L("Noch keine gelöst.", "infountertitel")); return; } var ro = Rolle("machtrolle"); if (s.seltenheit != 2) e.Add(L("Nur meisterliche Stücke nehmen eine Macht auf. Wähle links eins.", "sperrgrund"));
            foreach (var f in H.maechte.OrderBy(x => H.MachtPasst(s, x.id) ? 0 : 1)) { var m = Daten.I.MachtVon(f.id); if (m == null) continue; bool passt = H.MachtPasst(s, f.id), schon = s.macht == f.id; string id = f.id; var k = Kasten(m, f.zahl); k.EnableInClassList("matt", !passt); if (passt) { var b = Tat(!schon ? "Auf dieses Stück legen" : Mathf.Approximately(s.machtZahl, f.zahl) ? "Trägt es schon" : "Mit deinem besten Fund erneuern", s.MachtAufkosten, () => H.MachtAuf(s, id), "Haerten", schon && Mathf.Approximately(s.machtZahl, f.zahl) ? "Diese Macht trägt es schon" : null, eigen != null && !schon ? $"{eigen.name} ersetzen?" : null); b.AddToClassList("schmaltat"); if (e.Q("tat") == null && ro.Q("tat") == null) b.name = "tat"; b.RegisterCallback<FocusInEvent>(_ => ro.ScrollTo(k)); k.Add(b); } ro.Add(k); } e.Add(ro);
        }
    }
}
