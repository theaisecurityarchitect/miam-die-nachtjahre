using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UIElements;

namespace Nachtjahre
{
    public partial class Oberflaeche
    {
        // ------------------------------------------------------------ Titel
        void BaueTitel()
        {
            Vergiss(); wahlNacht = Nacht.Normal; heldInfo = null; platzNr = -1; if (puppe) { Destroy(puppe.gameObject); puppe = null; } var h = Spiel.I.held; var s = E("titelseite"); s.Add(L("Miam", "obertitel")); s.Add(L("Die Nachtjahre", "haupttitel")); s.Add(E("zierlinie links")); s.Add(L("Es beginnt im Jahr 0, vor dem ersten Mond. Sieben Schiffe, eine fremde Küste und die Gesichter derer, die ihr erschlagen habt.", "vorspann"));
            if (h != null) { s.Add(K("Weiterspielen", () => Spiel.I.Betrete(), "gross")); s.Add(E("heldzeile", new Wappen(h.Haus), L($"{h.Hauszeile(h.name)}{(h.Titelzeile is { Length: > 0 } rt ? $"\n<color=#FFD68C>{rt}</color>" : "")}\n<size=90%>{h.Klasse.name} · Stufe {h.stufe}\n{h.Ort}</size>", "heldname"))); }
            int da = Enumerable.Range(1, Held.Heldenzahl).Count(Held.Belegt); if (da > 0) s.Add(K($"Helden · {da} von {Held.Heldenzahl}", () => Zeige("Helden"), h == null ? "gross" : null)); s.Add(K("Neuer Held", () => NeuerPlatz(Held.Frei()), da == 0 ? "gross" : null)); s.Add(Rueck("Einstellungen", K("Einstellungen", () => Oeffne("Einstellungen")))); s.Add(K("Beenden", Application.Quit)); schirm.Add(new Schleier()); var ohne = L("Das Spiel sieht keinen Controller. Starte es über Steam, dann erkennt es die Tasten des Decks.", "ohnesteam"); ohne.style.display = DisplayStyle.None; ohne.schedule.Execute(() => ohne.style.display = Geraet.OhneSteam ? DisplayStyle.Flex : DisplayStyle.None).StartingIn(1500).Every(1000); s.Add(ohne); schirm.Add(s); var neu = Neufassung(); schirm.Add(neu);
            // Mit dem Steuerkreuz: rechts zur neuen Fassung, jede andere Richtung zurück
            void Geh(NavigationMoveEvent e, VisualElement hin) { if (hin == null) return; e.StopPropagation(); w.focusController.IgnoreEvent(e); hin.Focus(); }
            s.RegisterCallback<NavigationMoveEvent>(e => { if (e.direction == NavigationMoveEvent.Direction.Right && neu.resolvedStyle.display == DisplayStyle.Flex) Geh(e, neu.Q<Button>()); }); neu.RegisterCallback<NavigationMoveEvent>(e => Geh(e, s.Q<Button>()));
             schirm.Add(L("Fassung " + Application.version, "spielfassung")); schirm.Add(L("Musik, Stimme und Geräusche: ElevenLabs · Modelle und Stoffe: Quaternius, Poly Haven, eigene Schmiede", "fusszeile"));
        }


        /// Steht nur da, wenn es bei GitHub eine neuere Fassung gibt. Der Knopf lädt, bricht ab oder baut ein.
        static VisualElement Neufassung()
        {
            var zeile = L("", "neutext"); var knopf = K("", Aktualisierung.Weiter, "neuknopf"); knopf.name = "neufassung"; var balken = E("neubalken"); var voll = E("neuvoll"); balken.Add(voll); var e = E("neufassung", zeile, knopf, balken);
            void Zeig() { var t = Aktualisierung.Text; e.style.display = t == "" ? DisplayStyle.None : DisplayStyle.Flex; if (t == "") return; Text(knopf, t); knopf.SetEnabled(Aktualisierung.Ist != Aktualisierung.Stand.Prueft); var h = Aktualisierung.Hinweis; Text(zeile, h); zeile.style.display = h == "" ? DisplayStyle.None : DisplayStyle.Flex; balken.style.display = Aktualisierung.Ist == Aktualisierung.Stand.Laedt ? DisplayStyle.Flex : DisplayStyle.None; voll.style.width = Length.Percent(Aktualisierung.Anteil * 100); }
            Zeig(); e.schedule.Execute(Zeig).Every(250); return e;
        }

        // ------------------------------------------------------------ Haus und Klasse
        Haus haus; KlasseD klasse; VisualElement hausInfo, klasseInfo; Button los; TextField nameFeld; Label wahlName; readonly List<(Haus h, VisualElement e)> hausKn = new(); readonly List<(KlasseD k, VisualElement e)> klasseKn = new();
        static readonly string[] Vorschlag = { "Selivar", "Torvaen", "Lisavel", "Miravel", "Kaldrin", "Nimvara", "Elvarra", "Vorimel" };
        void BaueWahl()
        {
            losTu = AnLand; haus = null; klasse = null; hausKn.Clear(); klasseKn.Clear(); Spiel.I.buehne.Zeige(null, null); var li = E("wahltafel linkstafel", L("Dein Haus", "tafelkopf")); hausInfo = E("wahlinfo");
            foreach (var (art, titel) in new[] { ("alt", "Die sieben alten Häuser"), ("jung", "Die jungen Häuser"), ("Königshaus", "Das Königshaus") }) { li.Add(L(titel, "gruppe")); var r = E("hausreihe"); foreach (var h in Daten.I.haeuser.Where(x => x.art == art)) { var hh = h; var b = new Button(() => { Ton.Klick(); haus = hh; Waehle(); }); b.AddToClassList("hausknopf"); b.Add(new Wappen(h)); b.Add(L(h.name, "hausname")); r.Add(b); hausKn.Add((h, b)); } li.Add(r); } li.Add(hausInfo); schirm.Add(li);
            // Die Klassen stehen als Kacheln wie die Wappen: fünf in der Reihe, achtzehn ohne Rollen
            var re = E("wahltafel rechtstafel", L("Deine Klasse", "tafelkopf")); klasseInfo = E("wahlinfo"); var kr = Rolle("klassenrolle_"); foreach (var k in Daten.I.klassen)
            {
                var kk = k; var c = Daten.I.ElementFarbe(k.element); var b = new Button(() => { if (!kk.frei) { klasse = null; Waehle(); klasseInfo.Clear(); klasseInfo.Add(L(kk.name, "infoname")); klasseInfo.Add(L("Noch verschlossen", "infountertitel")); klasseInfo.Add(L(kk.id == "schattenweberin" ? "Ihre Geschichte beginnt erst im neunten Akt, wenn eine von unten die Seiten wechselt." : kk.text, "infotext")); return; } Ton.Klick(); klasse = kk; if (kk.id == Held.VonUnten) haus ??= Daten.I.HausVon("valunas"); Waehle(); });
                b.AddToClassList("klassenknopf"); var f = k.faehigkeiten is { Length: > 0 } l ? l[Mathf.Min(4, l.Length - 1)] : null; b.Add(k.frei && f != null ? FaehigkeitBild(f, "klassenbild") : Bild("Zeichen/schloss", SchlossP, new Color(.62f, .60f, .56f), "klassenbild")); b.EnableInClassList("zu", !k.frei); b.Add(L(k.name, "klassenname")); b.RegisterCallback<FocusInEvent>(_ => kr.ScrollTo(b)); kr.Add(b); klasseKn.Add((k, b));
            }
            re.Add(kr); re.Add(klasseInfo); schirm.Add(re);
            wahlName = L("Wähle dein Haus und deine Klasse", "wahlname"); nameFeld = new TextField { maxLength = 18, value = Vorschlag[UnityEngine.Random.Range(0, Vorschlag.Length)] }; nameFeld.AddToClassList("namefeld"); los = K("An Land gehen", AnLand, "gross"); var zu = K("Zurück", () => Spiel.I.Titel(), "leise"); nameKnopf = Rueck("Name", K(nameFeld.value, () => Oeffne("Name"), "namenknopf")); Geraetewechsel(); var mi = E("wahlmitte", wahlName, nameFeld, nameKnopf, Nachtknopf("leise"), E("knopfreihe", zu, los, new Griffzeile("{Menue}", "nurpad"))); schirm.Add(mi); Spalten(li, mi, re); Fuehrung(re); Waehle();
            Ton.Sprich("Stimme Anfang");
        }
        const string SchlossP = "M 26 46 L 74 46 L 70 88 L 30 88 Z M 34 46 C 34 14 66 14 66 46 M 50 60 L 50 74";
        /// Rollbare Fläche ohne eigene Fokusziele. Was gewählt wird, holt sich der Aufrufer mit ScrollTo in Sicht.
        static ScrollView Rolle(string klasse) { var r = new ScrollView(ScrollViewMode.Vertical) { horizontalScrollerVisibility = ScrollerVisibility.Hidden, mouseWheelScrollSize = 60, focusable = false }; r.AddToClassList("rolle"); foreach (var k in klasse.Split(' ')) r.AddToClassList(k); r.verticalScroller.Query<VisualElement>().ForEach(e => e.focusable = false); return r; }
        void AnLand() { if (Held.Belegt(Held.Platz)) { NeuerPlatz(Held.Frei()); return; } var n = nameFeld.value.Trim(); Spiel.I.NeuerHeld(n == "" ? "Namenlos" : n, haus.id, klasse.id, wahlNacht); }
        void Waehle()
        {
            foreach (var (h, e) in hausKn) e.EnableInClassList("gewaehlt", h == haus); foreach (var (k, e) in klasseKn) e.EnableInClassList("gewaehlt", k == klasse); Spiel.I.buehne.Zeige(klasse, haus); los.SetEnabled(haus != null && klasse != null); wahlName.text = haus != null && klasse != null ? klasse.id == Held.VonUnten ? $"{klasse.name}, verbürgt von {haus.name}" : $"{klasse.name} van {haus.name}" : haus == null && klasse == null ? "Wähle dein Haus und deine Klasse" : haus == null ? "Nun wähle dein Haus" : "Nun wähle deine Klasse"; hausInfo.Clear(); klasseInfo.Clear();
            if (haus != null) { hausInfo.Add(E("infokopf", new Wappen(haus), E("", L(haus.name, "infoname"), L(haus.bedeutung, "infountertitel")))); hausInfo.Add(L($"„{haus.spruch}“", "infospruch")); hausInfo.Add(L(klasse?.id == Held.VonUnten ? Daten.I.Buergschaft(haus) : haus.anfang, "infotext")); hausInfo.Add(L(string.Join("   ", haus.werte.Select(Daten.I.Text)), "infowerte")); hausInfo.Add(L($"<b>Erbe: {haus.erbe}</b>\n{haus.erbeText}", "infoerbe")); } else hausInfo.Add(L("Das Haus gibt dir Farben, Gaben und ein Erbe, das im Kampf von selbst erwacht.", "infotext"));
            if (klasse == null) { klasseInfo.Add(L("Die Klasse bestimmt, wie du kämpfst: ein Element, eine Waffe und mehrere Pfade, die du mischen darfst.", "infotext")); return; }
            klasseInfo.Add(E("infokopf klassenkopf", L(klasse.name, "infoname"), L(klasse.rolle.Split(" · ")[0], "infountertitel"))); klasseInfo.Add(L(klasse.text, "infotext")); var alle = AlleFaehigkeiten(klasse).ToArray(); var pf = PfadeVon(klasse); var pr = E("pfadliste"); foreach (var p in pf)
            {
                var z = E("pfadzeile", Pfadbild(klasse, p, "pfadbild"), E("pfadtext", L(p.name, "pfadname"), L(p.rolle, "pfadrolle"))); z.Q<Label>().style.color = Color.Lerp(Daten.Farbe(p.farbe), Color.white, .35f); var bilder = E("faehreihe"); foreach (var f in alle.Where(x => x.pfad == p.id || pf.Length == 1).OrderBy(x => x.reihe)) { var ff = f; var s = E("faehknopf", FaehigkeitBild(f)); Merk(s, () => FaehigkeitText(ff)); s.focusable = true; bilder.Add(s); } z.Add(bilder); pr.Add(z);
            }
            klasseInfo.Add(pr); klasseInfo.Add(L(string.Join("   ", klasse.werte.Select(Daten.I.Text)), "infowerte")); klasseInfo.Add(L($"Element: {Daten.I.ElementVon(klasse.element).name} · Waffe: {(klasse.waffe == "" ? "Hände" : klasse.waffe)}", "infountertitel elementzeile"));
        }

        // ------------------------------------------------------------ Tafeln
        bool amSchrein; void Wechsle(string was) { if (offen == was || (offen == "Schmiede" && was == "Rucksack")) Schliesse(); else Oeffne(was); }
        /// Knopf, auf dem die Auswahl nach dem Schließen dieser Tafel wieder steht
        static Button Rueck(string tafel, Button b) { b.name = "rueck" + tafel; return b; }
        public void Schliesse() { if (offen == null) return; if (!Spiel.I.InHalle) wunsch = "rueck" + offen; zuBild = Time.frameCount; schirm.style.visibility = StyleKeyword.Null; schirm.SetEnabled(true); bool sp = Haupt(offen); if (sp && H != null) foreach (var s in H.rucksack) s.neu = false; if (puppe) puppe.Weg(); legt = null; offen = null; tafel.Clear(); tafel.style.display = DisplayStyle.None; tafel.pickingMode = PickingMode.Ignore; Vergiss(); if (sp && S) { S.Neu(); Array.Clear(aufId, 0, 5); LeereMerker(); Spiel.I.Sichern(); } }
        public void Oeffne(string was)
        {
            bool erst = offen != was, kalt = !Haupt(offen); if ((was is "Menü" or "Gefallen") && (offen is "Einstellungen" or "Nacht")) wunsch = "rueck" + offen; if (erst) { platzNr = wegWahl = -1; legt = null; if (puppe && was != "Rucksack") puppe.Weg(); } amSchrein = was == "Schmiede" || amSchrein && Haupt(offen) && Haupt(was); offen = was; tipVon = null; aufBild = Time.frameCount; titelT = 0; tafel.Clear(); schirm.style.visibility = was == "Name" ? StyleKeyword.Null : Visibility.Hidden; schirm.SetEnabled(false); tafel.style.display = DisplayStyle.Flex; tafel.pickingMode = PickingMode.Position;
            switch (was)
            {
                case "Rucksack": Rucksack(); break; case "Schmiede": Schmiede(); break; case "Können": Koennen(); break; case "Sterne": Sterne(); break; case "Weg": Weg(); break; case "Name": Tastatur(); break; case "Nacht": Nachttafel(); break;
                case "Menü": tafel.Add(E("tafel schmal", L("Rast", "tafelkopf"), K("Weiter", Schliesse, "gross"), K("Rucksack", () => Oeffne("Rucksack")), K("Können", () => Oeffne("Können")), K("Sternenkarte", () => Oeffne("Sterne")), K("Dein Weg", () => Oeffne("Weg")), Nachtknopf(), Rueck("Einstellungen", K("Einstellungen", () => Oeffne("Einstellungen"))), K("Zum Titel", () => { Spiel.I.Sichern(); Schliesse(); Spiel.I.Titel(); }), Steuerung())); break;
                case "Einstellungen": Einstellungen(); break;
                case "Gefallen": tafel.Add(E("tafel schmal gefallen", L("Du bist gefallen", "tafelkopf"), L("Aber Miam hat dich noch nicht vergessen.", "infospruch"), L($"Du verlierst {Mathf.RoundToInt(H.glut * .2f)} Glut.", "infotext"), K(Spiel.I.held.Gebiet.erwachen, () => Spiel.I.Weiter(), "gross"), Nachtknopf(), K("Zum Titel", () => { Spiel.I.Sichern(); Spiel.I.Titel(); }))); break;
            }
            Vergiss(); foreach (var t in tafel.Children()) { Passe(t); t.RegisterCallback<GeometryChangedEvent>(e => { if (e.oldRect.size != e.newRect.size) Passe(e.currentTarget as VisualElement); }); if (!erst || !kalt) continue; t.AddToClassList("kommt"); t.schedule.Execute(() => t.RemoveFromClassList("kommt")).StartingIn(16); }
        }
    }
}
