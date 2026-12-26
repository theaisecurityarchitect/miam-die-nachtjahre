using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UIElements;

namespace Nachtjahre
{
    /// Rucksack: links die Werte, in der Mitte der Held mit elf Plätzen, rechts die Fächer. Dazu Fach und Stückkarte, die auch die Schmiede benutzt.
    public partial class Oberflaeche
    {
        Puppe puppe; static readonly string[] Ordnungen = { "Seltenheit", "Platz", "Stufe" }; int ordnung;

        // ------------------------------------------------------------ Fach und Karte
        /// Ein Fach mit Bild, Rahmen in der Farbe der Seltenheit und Marken. Ohne Stück zeigt es den leeren Platz.
        VisualElement Fach(Stueck s, string platz, bool getragen)
        {
            var f = E(getragen ? "fach getragen" : "fach"); f.name = platz ?? "";
            if (s == null) { if (platz != null) { f.AddToClassList("leer"); f.Add(Bild("Zeichen/leer_" + Daten.Kurz(platz).Replace(" 2", ""), PlatzZeichen(platz), new Color(.36f, .37f, .44f), "stueckbild")); Merk(f, () => $"<b>{platz}</b>\n<size=90%>Nichts angelegt</size>"); f.focusable = true; } return f; }
            var c = s.Farbe; f.AddToClassList("s" + s.seltenheit); f.style.borderTopColor = f.style.borderBottomColor = f.style.borderLeftColor = f.style.borderRightColor = c * (s.seltenheit > 1 ? 1 : .72f); f.Add(new Fachgrund(c, s.seltenheit));
            if (s.seltenheit >= 3) { var g = new Schimmer(Zier.A(s.Schein, .42f), "puls"); f.Add(g); float t = UnityEngine.Random.value * 6; g.schedule.Execute(() => { t += .06f; g.style.opacity = .55f + .45f * Mathf.Sin(t * 1.9f); }).Every(60); }
            f.Add(StueckBild(s, "stueckbild")); if (s.haertung > 0) f.Add(L("+" + s.haertung, "haertung")); if (s.fassungen > 0) { var r = E("fachsteine"); for (int i = 0; i < s.fassungen; i++) { var st = i < s.steine.Count ? SteinVon(s.steine[i]) : null; var p = E("fachstein"); if (i < s.steine.Count) p.style.backgroundColor = st != null ? Daten.I.ElementFarbe(st.element) : Color.white; r.Add(p); } f.Add(r); }
            if (s.gesperrt) f.Add(Bild("Zeichen/schloss", SchlossP, Zier.Gold, "fachschloss")); if (s.neu && !getragen) f.Add(E("neumarke")); return f;
        }
        static string Zeilenart(string art) => art switch { "vorn" => "z_vorn", "hinten" => "z_hinten", "macht" => "z_macht", "satz" => "z_satz", "stein" => "z_stein", "inschrift" => "z_inschrift", _ => "z_grund" };
        /// Karte eines Stücks mit allen Zeilen. titel steht klein darüber („Getragen“), fuss sind Tastenhinweise.
        VisualElement Stueckkarte(Stueck s, string titel = null, IEnumerable<Wert> gegen = null, string fuss = null)
        {
            var se = Daten.I.seltenheiten[s.seltenheit]; var c = s.Farbe; var k = E("stueckkarte"); k.style.borderTopColor = c; if (titel != null) k.Add(L(titel, "kartentitel")); var bild = E("kartenbild_", new Fachgrund(c, s.seltenheit), StueckBild(s, "stueckbild")); var name = L(s.name + (s.haertung > 0 ? $" +{s.haertung}" : ""), "kartenname"); name.style.color = Color.Lerp(c, Color.white, .15f); k.Add(E("kartenkopf", bild, E("kartenkopftext", name, L($"{se.name} · {s.platz} · Stufe {s.stufe}", "kartenart"))));
            string vor = null; foreach (var z in Zeilen_(s))
            {
                string gruppe = z.art is "vorn" or "hinten" ? "zusatz" : z.art; if (vor != null && gruppe != vor) k.Add(new Trennblatt()); vor = gruppe; VisualElement marke = z.art == "stein" ? z.aktiv && z.nr >= 0 && z.nr < s.steine.Count ? Steinbild(s.steine[z.nr], "zeilenstein") : E("zeilenstein leer") : z.art == "inschrift" ? null : E("zeilenmarke"); var e = E("kartenzeile " + Zeilenart(z.art), marke, L(z.text.Trim(), "zeilentext")); e.EnableInClassList("ruht", !z.aktiv);
                if (z.art == "vorn" || z.art == "hinten") { var zu = s.zusaetze[z.nr]; e.Add(L(Roemisch(zu.stufe), "zeilenstufe")); } k.Add(e);
            }
            if (gegen != null) { var v = E("vergleich"); foreach (var x in gegen) { if (Mathf.Abs(x.zahl) < .0005f) continue; v.Add(L(Wertzeile(x), x.zahl > 0 ? "besser" : "schlechter")); } if (v.childCount > 0) { k.Add(new Trennblatt()); k.Add(L("Wenn du es anlegst", "kartentitel")); k.Add(v); } }
            if (fuss != null) k.Add(new Griffzeile(fuss, "kartenfuss")); return k;
        }
        static List<Zeile> Zeilen_(Stueck s) => s.Zeilen(); static string Roemisch(int n) => n switch { 1 => "I", 2 => "II", 3 => "III", 4 => "IV", 5 => "V", _ => "" };
        const string SteinP = "M 50 6 L 86 38 L 50 94 L 14 38 Z M 14 38 L 86 38 M 36 38 L 50 94 L 64 38 L 50 6 Z";
        /// Getragenes, mit dem ein Fundstück verglichen wird. Bei Ringen das schwächere oder der freie Platz.
        Stueck Gegenstueck(Stueck s) => H.An(H.PlatzFuer(s));
        VisualElement Fundkarten(Stueck s)
        {
            s.neu = false; var g = Gegenstueck(s); string f = s.gesperrt ? "{Waehlen} anlegen {Dritt} entsperren" : $"{{Waehlen}} anlegen {{Zweit}} schmelzen ({s.Glutwert}) {{Dritt}} sperren"; var r = E("kartenpaar", Stueckkarte(s, g != null ? "Im Rucksack" : null, H.Vergleich(s), f)); if (g != null) { var k = Stueckkarte(g, "Getragen"); k.AddToClassList("zurueckhaltend"); r.Add(k); } return r;
        }

        // ------------------------------------------------------------ Handlungen
        void Neu() { if (S) S.Neu(); Oeffne(offen); }
        void Anlegen(Stueck s, string platz = null) { H.Anlegen(s, platz); Ton.Spiele("Aufheben", S.transform.position); Neu(); }
        void Schmelze(Stueck s) { if (s.gesperrt) { Hinweis("Das Stück ist gesperrt"); return; } H.Einschmelzen(s); Ton.Spiele("Glut", S.transform.position); Neu(); }
        void Sperre(Stueck s) { s.gesperrt = !s.gesperrt; Ton.Klick(); Oeffne(offen); Hinweis(s.gesperrt ? "Gesperrt: wird nicht eingeschmolzen" : "Entsperrt"); }
        void Sortiere()
        {
            int P(Stueck s) => Array.IndexOf(Plaetze, s.platz); IEnumerable<Stueck> l = ordnung switch { 0 => H.rucksack.OrderByDescending(s => s.seltenheit).ThenByDescending(s => s.stufe).ThenBy(P), 1 => H.rucksack.OrderBy(P).ThenByDescending(s => s.seltenheit).ThenByDescending(s => s.stufe), _ => H.rucksack.OrderByDescending(s => s.stufe).ThenByDescending(s => s.seltenheit) }; var neu = l.ToList(); H.rucksack.Clear(); H.rucksack.AddRange(neu);
        }

        // ------------------------------------------------------------ Tafel
        void Rucksack()
        {
            var leib = Haupttafel("Rucksack", "{Zielen} drehen {ReiterLinks} {ReiterRechts} Werte rollen", K($"Sortieren: {Ordnungen[ordnung]}", () => { Sortiere(); int war = ordnung; ordnung = (ordnung + 1) % Ordnungen.Length; Oeffne(offen); Hinweis("Sortiert nach " + Ordnungen[war]); }, "klein"), K("Schlichtes schmelzen", () => { int n = 0, g = 0; foreach (var s in H.rucksack.Where(x => x.seltenheit <= 1 && !x.gesperrt).ToArray()) { n++; g += s.Glutwert; H.Einschmelzen(s); } Neu(); Hinweis(n == 0 ? "Nichts Schlichtes im Rucksack" : $"{n} Stücke eingeschmolzen, {g} Glut"); }, "klein"));
            leib.Add(Wertespalte());
            // Der Held und seine elf Plätze
            if (!puppe) puppe = Puppe.Neu(); puppe.Zeige(H); var bild = E("puppe"); bild.style.backgroundImage = Background.FromRenderTexture(puppe.Bild); bild.Add(new Randschatten(new Color(.031f, .037f, .063f))); float letzt = 0; bool dreht = false;
            bild.RegisterCallback<PointerDownEvent>(v => { if (v.button != 0) return; dreht = true; letzt = v.position.x; bild.CapturePointer(v.pointerId); }); bild.RegisterCallback<PointerMoveEvent>(v => { if (!dreht) return; puppe.Drehe((letzt - v.position.x) * .55f); letzt = v.position.x; }); bild.RegisterCallback<PointerUpEvent>(v => { dreht = false; bild.ReleasePointer(v.pointerId); }); bild.RegisterCallback<PointerCaptureOutEvent>(_ => dreht = false); bild.RegisterCallback<WheelEvent>(v => puppe.Naeher(-Mathf.Sign(v.delta.y) * .2f));
            var mi = E("heldenmitte", bild); VisualElement Saeule(string klasse, params string[] p) { var e = E("saeule " + klasse); foreach (var x in p) e.Add(Platz(x)); return e; }
            mi.Add(Saeule("links", Plaetze[..5])); mi.Add(Saeule("rechts", Plaetze[5..10])); mi.Add(E("waffenplatz", Platz("Waffe"), L(H.An("Waffe") is { } wa ? wa.name : "Keine Waffe", "waffenname"))); leib.Add(mi);
            // Fächer
            var ro = Rolle("faecher"); var g = E("gitter"); ro.Add(g); bool erstes = true; foreach (var s in H.rucksack)
            {
                var st = s; var f = Fach(s, null, false); f.AddToClassList("beute"); if (erstes) { f.AddToClassList("vorwahl"); erstes = false; } Merkkarte(f, () => Fundkarten(st)); dritt[f] = () => Sperre(st); f.RegisterCallback<FocusInEvent>(_ => ro.ScrollTo(f));
                Ziehbar(f, () => E("geistbild", new Fachgrund(st.Farbe, st.seltenheit), StueckBild(st, "stueckbild")), zwei => { if (zwei) Schmelze(st); else Anlegen(st); }, p => { var z = Unter<VisualElement>(tafel, p, "getragen"); if (z == null) return; if (z.name.Replace(" 2", "") == st.platz) Anlegen(st, z.name); else Hinweis($"{st.platz} passt dort nicht hin"); }); g.Add(f);
            }
            for (int i = H.rucksack.Count; i < Held.RucksackPlatz; i++) g.Add(Fach(null, null, false)); leib.Add(E("beutelspalte", E("kopfzeile", L("Fundstücke", "tafelkopf"), L($"{H.rucksack.Count} / {Held.RucksackPlatz}", "platzzahl")), ro));
        }
        VisualElement Platz(string p)
        {
            var s = H.An(p); var f = Fach(s, p, true); if (s == null) { Tatbar(f, _ => Hinweis($"{p}: Wähle rechts ein passendes Stück")); return f; } Merkkarte(f, () => Stueckkarte(s, "Getragen", null, amSchrein ? "{Waehlen} schmieden {Zweit} ablegen" : "{Zweit} ablegen")); Tatbar(f, zwei => { if (zwei) { if (H.Ablegen(s)) { Ton.Spiele("Aufheben", S.transform.position); Neu(); } else Hinweis("Der Rucksack ist voll"); } else if (amSchrein) { werkstueck = s; Oeffne("Schmiede"); } else Hinweis("Schmieden kannst du an jeder Lampe und jedem Schrein"); }); return f;
        }

        // ------------------------------------------------------------ Werte
        ScrollView werterolle;
        VisualElement Wertespalte()
        {
            var w = H.Rechne(); var ganz = E("wertespalte"); string rt = H.Titelzeile; ganz.Add(E("infokopf", new Wappen(H.Haus), E("infokopftext", L(H.name, "infoname"), rt != "" ? L(rt, "rangtitel") : null, L(H.Hauszeile(H.Klasse.name), "infountertitel"), L($"Stufe {H.stufe}", "pfadtitel")))); float war = werterolle?.scrollOffset.y ?? 0; var e = werterolle = Rolle("werterolle"); if (war > 0) { void Hin(GeometryChangedEvent _) { e.contentContainer.UnregisterCallback<GeometryChangedEvent>(Hin); e.scrollOffset = new Vector2(0, war); } e.contentContainer.RegisterCallback<GeometryChangedEvent>(Hin); } var gezeigt = new HashSet<string>();
            void Kopf(string t) => e.Add(E("wertekopf", L(t, "gruppe"), new Trennblatt())); void Z(string id, string farbe = null) { gezeigt.Add(id); var n = L(Wertname(id), "wertname"); var v = L(Zahl(id, w[id], false), "wertzahl"); if (farbe != null) n.style.color = v.style.color = Daten.Farbe(farbe); e.Add(E("wertzeile", n, v)); }
            var attr = new[] { "staerke", "geschick", "geist", "wille" }; if (attr.Any(a => Art(a) != null)) { var r = E("attribute"); foreach (var a in attr) { gezeigt.Add(a); var ab = a; var at = (E(H.Haupt == a ? "attribut leit" : "attribut", L(Zahl(a, w[a], false), "attributzahl"), L(Wertname(a), "attributname"))); Merk(at, () => $"<b>{Wertname(ab)}</b>\n\n{H.Attributtext(ab)}"); r.Add(at); } ganz.Add(r); } ganz.Add(e);
            Kopf("Angriff"); foreach (var x in new[] { "schaden", "tempo", "krit", "kritSchaden" }) Z(x); foreach (var x in new[] { "flaeche", "abkling" }) if (w[x] != 0) Z(x); Kopf("Schutz"); foreach (var x in new[] { "leben", "ruestung", "regen", "kraft", "kraftRegen", "lauf" }) Z(x); foreach (var x in new[] { "raub", "heilung" }) if (w[x] != 0) Z(x);
            gezeigt.UnionWith(new[] { "raub", "heilung", "flaeche", "abkling", "lebenP" }); var el = Daten.I.elemente.Where(x => w[x.id] != 0).ToArray(); var rest = Daten.I.werte.Where(x => !gezeigt.Contains(x.id) && w[x.id] != 0 && el.All(y => y.id != x.id)).ToArray(); if (el.Length + rest.Length > 0) Kopf("Besonderes"); foreach (var x in el) Z(x.id, x.farbe); foreach (var x in rest) Z(x.id); return ganz;
        }
    }
}
