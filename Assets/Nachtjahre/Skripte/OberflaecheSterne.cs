using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UIElements;

namespace Nachtjahre
{
    /// Sternenkarte: ein Himmel, den man verschiebt und vergrößert. Filter heben Sterne hervor, ein ferner Stern lässt sich als Ziel planen.
    public partial class Oberflaeche
    {
        VisualElement sternfeld, himmel, wegkasten; Sternlinien linien; VisualElement[] sternE = Array.Empty<VisualElement>(); float einheit = 620, halb = 800, zoom = .8f, zoomIst = .8f; Vector2 mitte, mitteIst; bool sternkarteNeu = true; int wegZiel = -1; readonly List<int> weg = new(); string filterElement, filterWert; Label gefunden, sterneFrei;
        static readonly (string name, string[] ids)[] Wertfilter = { ("Leben", new[] { "leben", "lebenP" }), ("Rüstung", new[] { "ruestung" }), ("Schaden", new[] { "schaden" }), ("Tempo", new[] { "tempo", "lauf" }), ("Volltreffer", new[] { "krit", "kritSchaden" }), ("Kraft", new[] { "kraft", "kraftRegen" }), ("Heilung", new[] { "regen", "raub", "heilung" }), ("Fläche", new[] { "flaeche" }), ("Abklingen", new[] { "abkling" }), ("Attribute", new[] { "staerke", "geschick", "geist", "wille" }), ("Fundglück", new[] { "fund" }) };
        static bool Endstern(Stern s) => !string.IsNullOrEmpty(s.regel); Vector2 Sternort(Stern s) => new(halb + s.x * einheit, halb - s.y * einheit);
        static float Sterngroesse(Stern s) => Endstern(s) ? 92 : s.id == 0 ? 84 : s.gross ? 66 : 44;

        void Sterne()
        {
            var d = Daten.I.sterne; var leib = Haupttafel("Sterne", Geraet.Pad ? "{Waehlen} entzünden oder Ziel setzen {Zielen} schieben {ReiterLinks} {ReiterRechts} Größe" : "Ziehen verschiebt, das Rad vergrößert. Ein ferner Stern wird zum Ziel");
            // Abstand der Sterne bestimmt den Maßstab: Auch 150 Sterne dürfen sich nicht berühren
            float eng = 9; for (int i = 0; i < d.Length; i++) for (int k = i + 1; k < d.Length; k++) { float q = (d[i].x - d[k].x) * (d[i].x - d[k].x) + (d[i].y - d[k].y) * (d[i].y - d[k].y); if (q > .0001f && q < eng) eng = q; } einheit = Mathf.Clamp(76 / Mathf.Sqrt(eng), 620, 2200); halb = d.Max(s => Mathf.Max(Mathf.Abs(s.x), Mathf.Abs(s.y))) * einheit + 160;
            var seite = E("sternseite"); leib.Add(seite); seite.Add(sterneFrei = L("", "sternfrei")); seite.Add(L("Älter als Mond und Sonne. Jede Stufe entzündet einen Stern neben einem, der schon brennt.", "infotext"));
            seite.Add(E("wertekopf", L("Suche", "gruppe"), new Trennblatt())); var fe = E("filterreihe"); foreach (var el in Daten.I.elemente) { if (d.All(s => s.element != el.id)) continue; string id = el.id; var b = Filterknopf(() => filterElement == id, () => filterElement = filterElement == id ? null : id); b.AddToClassList("bild"); b.Add(Bild("Sterne/" + id, SternP, Daten.I.ElementFarbe(id), "filterbild")); Merk(b, () => $"Sterne: {el.name}"); fe.Add(b); }
            if (d.Any(Endstern)) { var b = Filterknopf(() => filterElement == "ende", () => filterElement = filterElement == "ende" ? null : "ende"); b.AddToClassList("bild"); b.Add(Bild("Sterne/ende", SternP, Zier.Gold, "filterbild")); Merk(b, () => "Endsterne: Sie ändern eine Regel und haben einen Preis"); fe.Add(b); } seite.Add(fe);
            var fw = E("filterreihe"); foreach (var (name, ids) in Wertfilter) { if (!d.Any(s => s.werte.Any(x => ids.Contains(x.wert)))) continue; string n = name; var b = Filterknopf(() => filterWert == n, () => filterWert = filterWert == n ? null : n); b.text = n; fw.Add(b); } seite.Add(fw); seite.Add(gefunden = L("", "infountertitel"));
            seite.Add(wegkasten = E("wegkasten")); seite.Add(E("dehner")); seite.Add(K($"Sterne lösen ({20 * H.stufe} Glut)", () => { if (H.glut < 20 * H.stufe) { Hinweis("Zu wenig Glut"); return; } H.glut -= 20 * H.stufe; H.SterneLoesen(); if (S) S.Neu(); glutLabel.text = H.glut.ToString(); weg.Clear(); wegZiel = -1; Sternstand(); }, "klein"));
            // Himmel
            sternfeld = E("sternfeld"); himmel = E("himmel"); himmel.style.width = himmel.style.height = halb * 2; himmel.style.transformOrigin = new TransformOrigin(0, 0); linien = new Sternlinien { held = H, ort = Sternort, ring = einheit * .33f }; himmel.Add(linien); sternE = new VisualElement[d.Length];
            for (int i = 0; i < d.Length; i++)
            {
                var s = d[i]; bool ende = Endstern(s); var c = ende ? Zier.Gold : s.element == "" ? new Color(.92f, .86f, .7f) : Daten.I.ElementFarbe(s.element); float g = Sterngroesse(s); var e = E("stern" + (ende ? " endstern" : s.gross ? " grossstern" : "")); var o = Sternort(s); e.style.width = e.style.height = g; e.style.left = o.x - g / 2; e.style.top = o.y - g / 2; e.name = "stern" + s.id;
                if (s.gross || ende) e.Add(new Schimmer(Zier.A(c, .8f), "sternschein")); string bild = "Sterne/" + (ende ? "ende" : s.element == "" ? "mitte" : s.gross ? s.element + "_gross" : s.element); var sy = Bild(bild, ende ? "M 50 4 L 60 34 L 92 22 L 70 48 L 96 66 L 64 64 L 62 96 L 46 68 L 20 88 L 34 58 L 4 48 L 34 40 L 22 10 L 44 32 Z" : SternP, Color.Lerp(c, Color.white, .3f), "sternbild"); sy.style.backgroundColor = Color.Lerp(c, new Color(.02f, .025f, .05f), .82f); sy.style.borderTopColor = sy.style.borderBottomColor = sy.style.borderLeftColor = sy.style.borderRightColor = c; if (!Symbol.Da(bild)) sy.AddToClassList("ersatz"); e.Add(sy); sternE[i] = e;
                int nr = i; Merk(e, () => Sterntext(d[nr])); Tatbar(e, zwei => Stern_(nr, zwei)); e.RegisterCallback<FocusInEvent>(_ => { if (Geraet.Pad) Zeigstern(nr); }); himmel.Add(e);
            }
            sternfeld.Add(himmel); leib.Add(sternfeld); Himmelsgriff(); if (sternkarteNeu) { sternkarteNeu = false; var br = H.sterne.Where(i => i < d.Length).Select(i => new Vector2(d[i].x, -d[i].y)).ToArray(); mitte = br.Length > 0 ? new Vector2(br.Average(v => v.x), br.Average(v => v.y)) : Vector2.zero; } mitteIst = mitte; zoomIst = zoom; Sternstand(); Himmelstakt(0, default, 0); sternfeld.RegisterCallback<GeometryChangedEvent>(_ => Himmelstakt(0, default, 0));
        }
        Button Filterknopf(Func<bool> an, Action tu) { Button b = null; b = new Button(() => { Ton.Klick(); tu(); foreach (var x in b.parent.parent.Query<Button>(className: "filter").ToList()) x.EnableInClassList("an", ((Func<bool>)x.userData)()); Filtere(); }) { userData = an }; b.AddToClassList("filter"); b.EnableInClassList("an", an()); return b; }
        string Sterntext(Stern s)
        {
            bool hat = H.sterne.Contains(s.id), kann = H.SternWaehlbar(s.id); string t = $"<b>{s.name}</b>{(Endstern(s) ? "\n<size=90%><color=#FFD27A>Endstern</color></size>" : "")}\n{Werttext(s.werte)}"; if (!string.IsNullOrEmpty(s.text)) t += $"\n\n{s.text}"; if (hat) return t + "\n\n<size=90%>Entzündet</size>"; if (kann) return t + "\f{Waehlen} entzünden"; if (wegZiel == s.id) return t + $"\n\n<size=90%>Ziel: noch {weg.Count} {(weg.Count == 1 ? "Stern" : "Sterne")}</size>\f{{Waehlen}} Weg entzünden {{Zweit}} verwerfen"; return t + "\f{Waehlen} als Ziel setzen";
        }

        // ------------------------------------------------------------ Entzünden und planen
        void Stern_(int id, bool zwei)
        {
            if (zwei) { Plane(-1); return; } if (H.sterne.Contains(id)) return; if (H.SternWaehlbar(id)) { if (H.Nimm(id)) Brennt(); return; } if (wegZiel == id) { Entzuendeweg(); return; } Plane(id); if (weg.Count == 0) Hinweis("Zu diesem Stern führt kein Weg"); tipVon = null;
        }
        void Brennt() { Ton.Spiele("Segen", S.transform.position); S.Neu(); if (wegZiel >= 0) Plane(H.sterne.Contains(wegZiel) ? -1 : wegZiel); else Sternstand(); tipVon = null; }
        void Entzuendeweg() { int n = 0; foreach (int i in weg.ToArray()) { if (!H.Nimm(i)) break; n++; } if (n == 0) { Hinweis(H.Punkte > 0 ? "Der nächste Stern ist noch nicht frei" : "Kein freier Stern. Jede Stufe bringt einen"); return; } Brennt(); Hinweis(n == 1 ? "Ein Stern entzündet" : $"{n} Sterne entzündet"); }
        /// Kürzester Weg von allem, was brennt, zum Ziel. −1 löscht den Plan.
        void Plane(int ziel)
        {
            weg.Clear(); wegZiel = -1; var d = Daten.I.sterne; if (ziel >= 0)
            {
                var nb = new List<int>[d.Length]; for (int i = 0; i < d.Length; i++) nb[i] = new(); foreach (var s in d) foreach (int n in s.nachbarn) { nb[s.id].Add(n); nb[n].Add(s.id); }
                var von = new int[d.Length]; Array.Fill(von, -2); var q = new Queue<int>(); foreach (int i in H.sterne) if (i < d.Length) { von[i] = -1; q.Enqueue(i); } while (q.Count > 0 && von[ziel] == -2) { int i = q.Dequeue(); foreach (int n in nb[i]) if (von[n] == -2) { von[n] = i; q.Enqueue(n); } } if (von[ziel] != -2) { wegZiel = ziel; for (int i = ziel; von[i] != -1; i = von[i]) weg.Insert(0, i); }
            }
            Sternstand();
        }
        /// Zustand aller Sterne nachziehen, ohne die Karte neu zu bauen
        void Sternstand()
        {
            var d = Daten.I.sterne; for (int i = 0; i < d.Length; i++) { var e = sternE[i]; e.EnableInClassList("hat", H.sterne.Contains(i)); e.EnableInClassList("kann", H.SternWaehlbar(i)); e.EnableInClassList("geplant", weg.Contains(i)); e.EnableInClassList("ziel", i == wegZiel); } linien.weg.Clear(); foreach (int i in weg) linien.weg.Add(i); linien.MarkDirtyRepaint(); int p = H.Punkte; sterneFrei.text = p == 1 ? "1 Stern frei" : $"{p} Sterne frei"; sterneFrei.EnableInClassList("keine", p == 0); Filtere();
            wegkasten.Clear(); wegkasten.style.display = wegZiel < 0 ? DisplayStyle.None : DisplayStyle.Flex; if (wegZiel < 0) return; int kann = Mathf.Min(p, weg.Count); wegkasten.Add(L("Geplanter Weg", "kartentitel")); wegkasten.Add(L(d[wegZiel].name, "machtname")); wegkasten.Add(L($"{weg.Count} {(weg.Count == 1 ? "Stern" : "Sterne")} entfernt, {kann} jetzt möglich", "infountertitel")); wegkasten.Add(K(kann == 0 ? "Noch kein freier Stern" : kann == 1 ? "Nächsten Stern entzünden" : $"{kann} Sterne entzünden", Entzuendeweg, "klein")); wegkasten.Add(K("Verwerfen", () => Plane(-1), "klein"));
        }
        void Filtere()
        {
            var d = Daten.I.sterne; bool aktiv = filterElement != null || filterWert != null; var ids = Wertfilter.FirstOrDefault(x => x.name == filterWert).ids; int n = 0; for (int i = 0; i < d.Length; i++) { bool ja = (filterElement == null || (filterElement == "ende" ? Endstern(d[i]) : d[i].element == filterElement)) && (ids == null || d[i].werte.Any(x => ids.Contains(x.wert))); if (ja) n++; sternE[i].EnableInClassList("matt", aktiv && !ja); sternE[i].EnableInClassList("fund", aktiv && ja); } gefunden.text = !aktiv ? $"{H.sterne.Count} von {d.Length} brennen" : n == 1 ? "1 Stern passt" : $"{n} Sterne passen";
        }

        // ------------------------------------------------------------ Verschieben und vergrößern. mitte ist in Sterneinheiten, y nach unten.
        float KleinsterZoom() { var r = sternfeld.contentRect; return r.width < 10 ? .3f : Mathf.Min(1, Mathf.Min(r.width, r.height) / (2 * halb)); }
        void Himmelsgriff()
        {
            bool zieht = false; Vector2 letzt = default; sternfeld.RegisterCallback<PointerDownEvent>(v => { if (v.button == 1) { if (wegZiel >= 0 && (v.target == sternfeld || v.target == himmel)) Plane(-1); return; } if (v.target != sternfeld && v.target != himmel) return; zieht = true; letzt = v.position; sternfeld.CapturePointer(v.pointerId); });
            sternfeld.RegisterCallback<PointerMoveEvent>(v => { if (!zieht) return; Vector2 p = v.position; var s = tafel.childCount > 0 ? tafel[0].resolvedStyle.scale.value.x : 1; mitte -= (p - letzt) / (zoomIst * einheit * Mathf.Max(.1f, s)); mitteIst = mitte; letzt = p; }); sternfeld.RegisterCallback<PointerUpEvent>(v => { zieht = false; sternfeld.ReleasePointer(v.pointerId); }); sternfeld.RegisterCallback<PointerCaptureOutEvent>(_ => zieht = false);
            sternfeld.RegisterCallback<WheelEvent>(v => { float alt = zoom; zoom = Mathf.Clamp(zoom * (v.delta.y > 0 ? .86f : 1.16f), KleinsterZoom(), 1.7f); var o = (v.localMousePosition - sternfeld.contentRect.center) / einheit; mitte += o / alt - o / zoom; v.StopPropagation(); });
        }
        /// Mit dem Controller wandert der Himmel mit, sobald der gewählte Stern aus der Mitte läuft
        void Zeigstern(int i) { var s = Daten.I.sterne[i]; var r = sternfeld.contentRect; if (r.width < 10) return; var o = new Vector2(s.x, -s.y); var f = new Vector2(r.width, r.height) * .28f / (zoom * einheit); mitte = new Vector2(Mathf.Clamp(mitte.x, o.x - f.x, o.x + f.x), Mathf.Clamp(mitte.y, o.y - f.y, o.y + f.y)); }
        void Himmelstakt(float dt, Vector2 stick, int groesser)
        {
            var r = sternfeld.contentRect; if (float.IsNaN(r.width) || r.width < 10) return; if (groesser != 0) zoom *= Mathf.Exp(groesser * dt * 1.5f); zoom = Mathf.Clamp(zoom, KleinsterZoom(), 1.7f); if (stick.sqrMagnitude > .04f) mitte += new Vector2(stick.x, -stick.y) * (dt * 900 / (zoom * einheit)); float rand = halb / einheit; mitte = new Vector2(Mathf.Clamp(mitte.x, -rand, rand), Mathf.Clamp(mitte.y, -rand, rand));
            float k = dt <= 0 ? 1 : 1 - Mathf.Exp(-dt * 16); zoomIst = Mathf.Lerp(zoomIst, zoom, k); mitteIst = Vector2.Lerp(mitteIst, mitte, k); var t = r.center - (new Vector2(halb, halb) + mitteIst * einheit) * zoomIst; himmel.style.translate = new Translate(t.x, t.y); himmel.style.scale = new Scale(new Vector2(zoomIst, zoomIst));
        }
    }
}
