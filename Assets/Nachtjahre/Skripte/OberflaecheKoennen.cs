using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UIElements;

namespace Nachtjahre
{
    /// Können: je Pfad eine Spalte mit fünf Reihen, rechts die Einzelheiten, unten die Leiste und die geltende Mischkraft. Zweites Bild: das Vieleck der Pfade.
    /// Anzahl der Pfade, Fähigkeiten und Gaben kommt aus den Daten. Bei kleinem Schirm oder großer Schrift ist nur der gewählte Pfad breit.
    public partial class Oberflaeche
    {
        class Knoten { public string id, name, pfad; public int reihe, hoechst; public string[] voraus; public Faehigkeit f; public Gabe g; public VisualElement e; }
        static readonly string[] Reihen = { "Grund", "Kern", "Weg", "Schutz", "Letztes" }; static readonly int[] Schwellen = { 0, 1, 4, 8, 14 }; const int RechtEins = 12, RechtZwei = 20, MischEins = 8, MischZwei = 14;
        List<Knoten> knoten = new(); Pfad[] pfade; string gewaehlt, legt, pfadWahl; int pfadNr; bool pfadbild, vergiss; VisualElement einzel;

        static Pfad[] PfadeVon(KlasseD k) => k.pfade is { Length: > 0 } ? k.pfade : new[] { new Pfad { id = "", name = k.name, rolle = k.rolle, text = k.text, element = k.element, farbe = Daten.I.ElementVon(k.element).farbe } };
        static Mischpfad[] MischungenVon(KlasseD k) => k.mischpfade ?? Array.Empty<Mischpfad>();
        static Color Hell(Pfad p) => Color.Lerp(Daten.Farbe(p.farbe), Color.white, .25f);
        static Symbol Pfadbild(KlasseD k, Pfad p, string klasse) { string b = $"Koennen/{k.id}_p_{p.id}"; string strich = AlleFaehigkeiten(k).Where(f => f.pfad == p.id).OrderBy(f => f.reihe).Select(f => f.zeichen).FirstOrDefault(z => !string.IsNullOrEmpty(z)) ?? SternP; var s = Bild(b, strich, Hell(p), klasse); s.AddToClassList("rund_"); if (!Symbol.Da(b)) s.AddToClassList("ersatz"); s.style.borderTopColor = s.style.borderBottomColor = s.style.borderLeftColor = s.style.borderRightColor = Daten.Farbe(p.farbe); s.style.backgroundColor = Color.Lerp(Daten.Farbe(p.farbe), new Color(.02f, .02f, .035f), .84f); return s; }
        const string SternP = "M 50 10 L 58 42 L 90 50 L 58 58 L 50 90 L 42 58 L 10 50 L 42 42 Z";
        static string PfadVon(Gabe g) => g.pfad;

        static List<Knoten> Sammle(KlasseD k)
        {
            bool einer = k.pfade is not { Length: > 0 }; var l = new List<Knoten>(); int R(int r) => Mathf.Clamp(r, 0, Reihen.Length - 1); foreach (var f in AlleFaehigkeiten(k)) l.Add(new Knoten { id = f.id, name = f.name, pfad = einer ? "" : f.pfad ?? "", reihe = R(f.reihe), hoechst = f.hoechst > 0 ? f.hoechst : 5, voraus = f.voraus ?? Array.Empty<string>(), f = f });
            if (k.gaben != null) foreach (var g in k.gaben) l.Add(new Knoten { id = g.id, name = g.name, pfad = einer ? "" : PfadVon(g) ?? "", reihe = R(g.reihe), hoechst = g.hoechst > 0 ? g.hoechst : 3, voraus = g.voraus ?? Array.Empty<string>(), g = g }); return l;
        }
        Knoten KnotenVon(string id) => knoten.Find(x => x.id == id);
        /// Warum sich etwas gerade nicht lernen lässt. Leer = es geht.
        string Sperrgrund(Knoten k)
        {
            if (H.RangGelernt(k.id) >= k.hoechst) return "Höchster Rang"; if (!H.ReiheOffen(k.pfad, k.reihe)) { int n = Mathf.Max(1, Schwellen[k.reihe] - H.PunkteIn(k.pfad)); return $"Noch {n} {(n == 1 ? "Punkt" : "Punkte")} in {Pfadname(k.pfad)}"; }
            foreach (var v in k.voraus) if (H.RangGelernt(v) < 1) return $"Braucht zuerst {KnotenVon(v)?.name ?? v}"; if (k.f != null && H.RangGelernt(k.id) < 1 && HatTat(k.id) && !H.TatVollbracht(k.id)) return $"Erst die Bewährung: {H.TatText(k.id)}"; return H.KoennenPunkte < 1 ? "Kein freier Punkt. Jede Stufe bringt einen" : H.Lernbar(k.id) ? "" : "Noch nicht möglich";
        }
        string Pfadname(string id) => pfade.FirstOrDefault(p => p.id == id)?.name ?? "diesem Pfad";
        void Waehle(string id) { gewaehlt = id; pfadWahl = null; foreach (var k in knoten) k.e?.EnableInClassList("erwaehlt", k.id == id); Einzelheiten(); }
        void Pfadwechsel(int d) { if (pfadbild) return; Ton.Klick(); pfadNr = (pfadNr + d + pfade.Length) % pfade.Length; Springe(); }
        void Springe() { var k = knoten.Where(x => x.pfad == pfade[pfadNr].id).OrderBy(x => H.Lernbar(x.id) ? 0 : 1).ThenBy(x => x.reihe).FirstOrDefault(); pfadWahl = null; if (k != null) gewaehlt = wunsch = k.id; platzNr = -1; Oeffne(offen); }

        void Koennen()
        {
            if (!pfadbild) pfadWahl = null; pfade = PfadeVon(H.Klasse); knoten = Sammle(H.Klasse); pfadNr = Mathf.Clamp(pfadNr, 0, pfade.Length - 1); if (KnotenVon(gewaehlt) == null) { gewaehlt = (knoten.FirstOrDefault(k => H.Lernbar(k.id)) ?? knoten[0]).id; pfadWahl = null; pfadNr = Mathf.Max(0, Array.FindIndex(pfade, p => p.id == KnotenVon(gewaehlt).pfad)); }
            string hilfe = legt != null ? "{Waehlen} hierher legen {Zurueck} abbrechen" : pfadbild ? "{Waehlen} Pfad öffnen {Zurueck} zurück zum Baum" : "{Waehlen} lernen {Zweit} auf die Leiste {Dritt} anheften {ReiterLinks} {ReiterRechts} Pfad";
            var kn = new List<VisualElement> { K(pfadbild ? "Zum Baum" : "Pfade und Mischungen", () => { pfadbild = !pfadbild; platzNr = -1; Oeffne(offen); }, "klein") }; if (amSchrein) { Button v = null; v = K($"Alles vergessen ({H.Vergesskosten} Glut)", () => { if (!vergiss) { vergiss = true; v.text = "Wirklich vergessen?"; v.AddToClassList("warnung"); return; } if (H.glut < H.Vergesskosten) { Hinweis($"Dir fehlen {H.Vergesskosten - H.glut} Glut"); return; } H.Vergessen(); Ton.Spiele("Segen", S.transform.position); Neu(); }, "klein"); kn.Add(v); } vergiss = false;
            var leib = Haupttafel("Können", hilfe, kn.ToArray()); var li = E("baumseite"); leib.Add(li); if (pfadbild) Vieleck(li); else Baum(li); leib.Add(einzel = E("einzelheiten")); Einzelheiten();
        }

        // ------------------------------------------------------------ Baum
        void Baum(VisualElement li)
        {
            bool alle = !Eng || pfade.Length < 3; int frei = H.KoennenPunkte; var spalten = E(alle ? "spalten alle" : "spalten"); li.Add(spalten); for (int i = 0; i < pfade.Length; i++) spalten.Add(Pfadspalte(i, alle || i == pfadNr, !alle));
            var leiste = E("leistenreihe"); for (int i = 0; i < Held.Plaetze; i++) leiste.Add(Platzfach(i)); li.Add(E("baumfuss", E("punktestand", L(frei.ToString(), frei > 0 ? "punktezahl" : "punktezahl keine"), L(frei == 1 ? "Punkt frei" : "Punkte frei", "stueckart")), leiste, Mischanzeige()));
        }
        VisualElement Pfadspalte(int nr, bool breit, bool mitNamen)
        {
            var p = pfade[nr]; var f = Daten.Farbe(p.farbe); int n = H.PunkteIn(p.id); var sp = E(breit ? "pfadspalte" : "pfadspalte schmal"); sp.style.borderTopColor = f; if (nr == pfadNr) sp.AddToClassList("vorn"); var kopf = E("pfadkopf", Pfadbild(H.Klasse, p, "pfadbild"), breit ? E("pfadtext", L(p.name, "pfadname"), L($"{n} {(n == 1 ? "Punkt" : "Punkte")}", "pfadpunkte")) : L(n.ToString(), "pfadpunkte")); if (breit) kopf.Q<Label>().style.color = Hell(p); sp.Add(kopf); sp.Add(new Fuellstand(n, RechtZwei, new[] { RechtEins, RechtZwei }, f)); Merk(kopf, () => Pfadkurz(p)); var linien = new Baumlinien(); sp.Add(linien);
            for (int r = 0; r < Reihen.Length; r++)
            {
                var kn = knoten.Where(k => k.pfad == p.id && k.reihe == r).OrderBy(k => k.f == null ? 1 : 0).ToArray(); bool auf = H.ReiheOffen(p.id, r); var re = E(auf ? "baumreihe" : "baumreihe zu"); if (breit && !auf && kn.Length > 0) { re.Add(E("reihensperre", Bild("Zeichen/schloss", SchlossP, new Color(.70f, .66f, .58f), "sperrbild"), L($"noch {Mathf.Max(1, Schwellen[r] - n)}", "sperrtext"))); } foreach (var k in kn) re.Add(Knotenbild(k, breit, mitNamen)); sp.Add(re);
            }
            foreach (var k in knoten.Where(k => k.pfad == p.id)) foreach (var v in k.voraus) if (KnotenVon(v) is { e: not null } q && k.e != null && q.pfad == p.id) linien.l.Add((q.e, k.e, H.RangGelernt(v) > 0, H.RangGelernt(k.id) > 0 ? Hell(p) : new Color(.86f, .78f, .56f, .8f))); sp.RegisterCallback<GeometryChangedEvent>(_ => linien.MarkDirtyRepaint());
            if (!breit) { sp.name = "pfad" + nr; Tatbar(sp, _ => { pfadNr = nr; Ton.Klick(); Springe(); }); } return sp;
        }
        VisualElement Knotenbild(Knoten k, bool breit, bool mitNamen)
        {
            int rang = H.RangGelernt(k.id), mit = H.RangVon(k.id); bool lernbar = H.Lernbar(k.id), offenR = H.ReiheOffen(k.pfad, k.reihe); var pf = pfade.FirstOrDefault(p => p.id == k.pfad); var farbe = pf != null ? Daten.Farbe(pf.farbe) : Zier.Bronze; var e = E(k.f != null ? "knoten" : "knoten gabe"); e.name = breit ? k.id : "";
            e.EnableInClassList("gelernt", rang > 0); e.EnableInClassList("sperre", !offenR && rang == 0); e.EnableInClassList("voll_", rang >= k.hoechst); var bild = k.f != null ? FaehigkeitBild(k.f, "knotenbild") : Gabenbild(k.g, farbe, "knotenbild"); if (lernbar && breit) e.Add(new Schimmer(Zier.A(Color.Lerp(farbe, Color.white, .2f), .75f), "knotenschein")); e.Add(bild); int ziel = k.f != null && rang == 0 ? H.TatZiel(k.id) : 0, stand = ziel > 0 ? Mathf.Min(H.TatStand(k.id), ziel) : 0; bool reif = ziel > 0 && H.TatVollbracht(k.id), laeuft = ziel > 0 && !reif && H.TatOffen(k.id); if (ziel > 0) { e.EnableInClassList("laeuft", laeuft); e.EnableInClassList("reif", reif); if (breit) { e.Add(new Tatring(reif ? 1 : stand / (float)ziel, farbe)); if (H.angeheftet.Contains(k.id)) e.Add(E("heftmarke")); dritt[e] = () => Hefte(k); } } if (lernbar && breit) { var sch = e.Q(className: "knotenschein"); float t = 0; sch.schedule.Execute(() => { t += .05f; sch.style.opacity = .72f + .28f * Mathf.Sin(t * 3.4f); }).Every(50); } if (rang > 0) bild.style.borderTopColor = bild.style.borderBottomColor = bild.style.borderLeftColor = bild.style.borderRightColor = Color.Lerp(farbe, Color.white, .3f);
            if (!breit) return e; k.e = e; if (laeuft || ziel > 0 && !reif && stand > 0) e.Add(L($"{stand}/{ziel}", "rangzahl tatstand")); else if (reif && !lernbar) e.Add(L("bereit", "rangzahl voll_")); else if (rang > 0 || offenR && ziel == 0 || lernbar) e.Add(L(mit > rang ? $"{rang}+{mit - rang}" : $"{rang}/{k.hoechst}", rang >= k.hoechst ? "rangzahl voll_" : "rangzahl")); if (mitNamen) e.Add(L(k.name, "knotenname")); if (lernbar) e.AddToClassList("kann"); e.EnableInClassList("erwaehlt", k.id == gewaehlt && pfadWahl == null); if (k.id == gewaehlt) e.AddToClassList("vorwahl");
            Merk(e, () => Geraet.Pad ? "" : $"<b>{k.name}</b>\n<size=90%>{Pfadname(k.pfad)} · {Reihen[k.reihe]} · {(k.f != null ? "Fähigkeit" : "Gabe")}</size>\n\n{(k.f != null ? k.f.text : k.g.text)}{(ziel > 0 && !reif ? $"\n\n<color=#FFD68C>Bewährung</color>\n{Tattext(k.f)}\n{H.TatText(k.id)}" : "")}" + (Sperrgrund(k) is { Length: > 0 } g ? $"\n\n<color=#E0A070>{g}</color>" : "\n\n<color=#7FD48A>Lernbar</color>"));
            void Tu(bool zwei) { if (zwei) { Nimm(k); return; } if (Geraet.Pad || gewaehlt == k.id && pfadWahl == null) Lerne(k); else { pfadNr = Mathf.Max(0, Array.FindIndex(pfade, p => p.id == k.pfad)); Waehle(k.id); } }
            if (k.f != null) Ziehbar(e, () => FaehigkeitBild(k.f, "geistbild"), Tu, p => Lege(k.id, Unter<VisualElement>(tafel, p, "platzfach"))); else Tatbar(e, Tu); e.RegisterCallback<FocusInEvent>(_ => { if (Geraet.Pad && gewaehlt != k.id || pfadWahl != null) { pfadNr = Mathf.Max(0, Array.FindIndex(pfade, p => p.id == k.pfad)); Waehle(k.id); } }); return e;
        }
        static Symbol Gabenbild(Gabe g, Color f, string klasse) { var s = Bild("Koennen/" + g.id, !string.IsNullOrEmpty(g.zeichen) ? g.zeichen : "M 50 12 C 74 30 80 58 50 88 C 20 58 26 30 50 12 Z M 50 30 L 50 88 M 50 52 L 62 42 M 50 62 L 38 52", Color.Lerp(f, Color.white, .3f), klasse); if (!Symbol.Da("Koennen/" + g.id)) s.AddToClassList("ersatz"); s.style.backgroundColor = Color.Lerp(f, new Color(.02f, .02f, .035f), .86f); return s; }
        void Lerne(Knoten k) { var g = Sperrgrund(k); if (g != "") { Hinweis(g); return; } if (!H.Lerne(k.id)) { Hinweis("Das geht noch nicht"); return; } gewaehlt = k.id; Ton.Spiele("Segen", S.transform.position); Neu(); Hinweis($"{k.name}: Rang {H.RangGelernt(k.id)}"); }

        // ------------------------------------------------------------ Leiste belegen
        void Nimm(Knoten k) { if (k.f == null) { Hinweis("Gaben wirken von selbst"); return; } if (H.RangVon(k.id) < 1) { Hinweis("Lerne die Fähigkeit zuerst"); return; } legt = k.id; wunsch = "platz" + (k.reihe == 0 ? 0 : 1); if (pfadbild) pfadbild = false; Oeffne(offen); }
        void Lege(string id, VisualElement platz) { if (platz == null) return; int n = int.Parse(platz.name[5..]); var k = KnotenVon(id); if (H.RangVon(id) < 1) { Hinweis("Lerne die Fähigkeit zuerst"); return; } legt = null; if (H.Lege(id, n)) { Ton.Spiele("Aufheben", S.transform.position); wunsch = id; Neu(); } else { Oeffne(offen); Hinweis(n == 0 ? "Auf den ersten Platz passen nur Grundangriffe" : $"{k?.name} passt dort nicht"); } }
        VisualElement Platzfach(int i)
        {
            var f = H.Auf(i); var e = E(legt != null ? "platzfach wartet" : "platzfach"); e.name = "platz" + i; if (f != null) e.Add(FaehigkeitBild(f, "platzbild")); else e.Add(new Zeichnung("M 50 30 L 50 70 M 30 50 L 70 50", new Color(.5f, .5f, .58f, .6f), 4)); e.Add(G("Faehigkeit" + (i + 1))); Merk(e, () => LeistenText(i));
            void Tu(bool zwei) { if (legt != null) { Lege(legt, e); return; } if (f == null) { Hinweis("Wähle oben eine Fähigkeit und lege sie hierher"); return; } if (zwei) { legt = f.id; wunsch = "platz" + i; Oeffne(offen); } else { pfadNr = Mathf.Max(0, Array.FindIndex(pfade, p => p.id == f.pfad)); gewaehlt = wunsch = f.id; pfadWahl = null; Oeffne(offen); } }
            if (f != null) Ziehbar(e, () => FaehigkeitBild(f, "geistbild"), Tu, p => { var z = Unter<VisualElement>(tafel, p, "platzfach"); if (z != null) Lege(f.id, z); else if (i > 0 && H.Lege("", i)) Neu(); }); else Tatbar(e, Tu); return e;
        }

        // ------------------------------------------------------------ Pfade und Mischungen
        string Pfadkurz(Pfad p) { int st = H.Pfadstufe(p.id); return $"<b><color={p.farbe}>{p.name}</color></b>\n<size=90%>{p.rolle}</size>\n\n{p.text}{Kraftzeile(p.gabe, RechtEins, st >= 1)}{Kraftzeile(p.meister, RechtZwei, st >= 2)}"; }
        static string Kraftzeile(Pfadkraft k, int ab, bool da) => k == null || string.IsNullOrEmpty(k.name) ? "" : $"\n\n<color={(da ? "#FFD27A" : "#A8A090")}>{ab} Punkte: {k.name}</color>\n{k.text}";
        Mischpfad Geltend() => MischungenVon(H.Klasse).FirstOrDefault(m => H.Mischstufe(m.id) > 0);
        /// Die Mischung, die gilt, sonst die, die am weitesten gewachsen ist
        Mischpfad Naechste() => Geltend() ?? MischungenVon(H.Klasse).Where(m => H.PunkteIn(m.a) > 0 && H.PunkteIn(m.b) > 0).OrderByDescending(m => Mathf.Min(H.PunkteIn(m.a), MischEins) + Mathf.Min(H.PunkteIn(m.b), MischEins)).FirstOrDefault();
        string Fortschritt(Mischpfad m) { int a = H.PunkteIn(m.a), b = H.PunkteIn(m.b), z = Mathf.Min(a, b) >= MischEins ? MischZwei : MischEins; return $"{Mathf.Min(a, z)} / {z} und {Mathf.Min(b, z)} / {z}"; }
        VisualElement Mischanzeige()
        {
            var m = Naechste(); bool gilt = m != null && H.Mischstufe(m.id) > 0; var st = Sternchen(20); var kl = E("ministern", st); for (int i = 0; i < pfade.Length; i++) { var o = Pfadstern.Ecke(i, pfade.Length, 20 / 104f); var d = E("minipunkt"); d.style.left = Length.Percent(o.x * 100); d.style.top = Length.Percent(o.y * 100); d.style.backgroundColor = Daten.Farbe(pfade[i].farbe); kl.Add(d); }
            var e = E(gilt ? "mischanzeige gilt" : "mischanzeige", kl, E("mischtext", L(gilt ? "Geltende Mischkraft" : m != null ? "Wächst heran" : "Mischkraft", "stueckart"), L(m?.name ?? "Noch keine", "mischname"), L(m != null ? $"{Pfadname(m.a)} und {Pfadname(m.b)}: {Fortschritt(m)}" : $"Je {MischEins} Punkte in zwei Pfaden", "mischstand"))); if (m != null) Merk(e, () => Mischkurz(m)); return e;
        }
        string Mischkurz(Mischpfad m) { int st = H.Mischstufe(m.id); return $"<b>{m.name}</b>\n<size=90%>{Pfadname(m.a)} und {Pfadname(m.b)}</size>\n\n{m.text}{Kraftzeile(m.stufe1, MischEins, st >= 1)}{Kraftzeile(m.stufe2, MischZwei, st >= 2)}"; }
        Pfadstern Sternchen(float rand)
        {
            var l = new List<Pfadstern.Kante>(); foreach (var m in MischungenVon(H.Klasse)) { int a = Array.FindIndex(pfade, p => p.id == m.a), b = Array.FindIndex(pfade, p => p.id == m.b); if (a < 0 || b < 0) continue; int pa = H.PunkteIn(m.a), pb = H.PunkteIn(m.b); bool eins = Mathf.Min(pa, pb) >= MischEins; float z = eins ? MischZwei : MischEins; bool beide = pa > 0 && pb > 0; l.Add(new Pfadstern.Kante { a = a, b = b, vonA = beide ? Mathf.Clamp01(pa / z) : 0, vonB = beide ? Mathf.Clamp01(pb / z) : 0, stufe = eins ? 1 : 0, gilt = H.Mischstufe(m.id) > 0, fa = Daten.Farbe(pfade[a].farbe), fb = Daten.Farbe(pfade[b].farbe) }); } return new Pfadstern { ecken = pfade.Length, rand = rand, kanten = l.ToArray() };
        }
        void Vieleck(VisualElement li)
        {
            var feld = E("vieleck", Sternchen(74)); const float G = 640; void Setze(VisualElement e, Vector2 o) { e.style.left = Length.Percent(o.x * 100); e.style.top = Length.Percent(o.y * 100); feld.Add(e); } pfadWahl ??= Geltend()?.id ?? pfade[pfadNr].id;
            foreach (var m in MischungenVon(H.Klasse)) { int a = Array.FindIndex(pfade, p => p.id == m.a), b = Array.FindIndex(pfade, p => p.id == m.b); if (a < 0 || b < 0) continue; string bild = $"Koennen/{H.Klasse.id}_m_{m.a}_{m.b}"; var s = Bild(bild, SternP, H.Mischstufe(m.id) > 0 ? Zier.Gold : new Color(.72f, .72f, .76f), "mischbild"); s.style.backgroundColor = new Color(.05f, .055f, .085f); if (!Symbol.Da(bild)) s.AddToClassList("ersatz"); var e = E("mischpunkt", s); e.EnableInClassList("gilt", H.Mischstufe(m.id) > 0); e.EnableInClassList("reif", Mathf.Min(H.PunkteIn(m.a), H.PunkteIn(m.b)) >= MischEins); Ecke(e, m.id, null); Setze(e, (Pfadstern.Ecke(a, pfade.Length, 74 / G) + Pfadstern.Ecke(b, pfade.Length, 74 / G)) / 2); }
            for (int i = 0; i < pfade.Length; i++) { var p = pfade[i]; int n = i; var e = E("pfadpunkt", Pfadbild(H.Klasse, p, "pfadbild gross_"), L(p.name, "pfadname"), L(H.PunkteIn(p.id).ToString(), "rangzahl")); e.Q<Label>().style.color = Hell(p); Ecke(e, p.id, () => { pfadNr = n; pfadbild = false; Springe(); }); Setze(e, Pfadstern.Ecke(i, pfade.Length, 74 / G)); }
            li.Add(feld); void Ecke(VisualElement e, string id, Action tu) { e.name = "wahl_" + id; e.EnableInClassList("erwaehlt", pfadWahl == id); if (pfadWahl == id) e.AddToClassList("vorwahl"); void W() { pfadWahl = id; feld.Query<VisualElement>(className: "erwaehlt").ForEach(x => x.RemoveFromClassList("erwaehlt")); e.AddToClassList("erwaehlt"); Einzelheiten(); } Tatbar(e, _ => { if (tu != null && (Geraet.Pad || pfadWahl == id)) tu(); else W(); }); e.RegisterCallback<FocusInEvent>(_ => { if (Geraet.Pad) W(); }); }
        }

        // ------------------------------------------------------------ Einzelheiten
        void Einzelheiten()
        {
            if (einzel == null) return; einzel.Clear(); var ro = Rolle("einzelrolle"); einzel.Add(ro); if (pfadbild && pfadWahl != null) { var p = pfade.FirstOrDefault(x => x.id == pfadWahl); var m = MischungenVon(H.Klasse).FirstOrDefault(x => x.id == pfadWahl); if (p != null) PfadEinzel(ro, p); else if (m != null) MischEinzel(ro, m); return; }
            var k = KnotenVon(gewaehlt); if (k == null) return; int rang = H.RangGelernt(k.id), mit = H.RangVon(k.id); var pf = pfade.FirstOrDefault(p => p.id == k.pfad); var farbe = pf != null ? Daten.Farbe(pf.farbe) : Zier.Bronze;
            var na = L(k.name, "einzelname"); na.style.color = Color.Lerp(farbe, Color.white, .45f); ro.Add(E("einzelkopf", k.f != null ? FaehigkeitBild(k.f, "einzelbild") : Gabenbild(k.g, farbe, "einzelbild rund_"), E("einzelkopftext", na, L($"{Pfadname(k.pfad)} · {Reihen[k.reihe]} · {(k.f != null ? Daten.I.ElementVon(k.f.element).name : "Gabe")}", "stueckart"), Rangblaetter(rang, k.hoechst, mit, farbe))));
            if (k.f != null && rang == 0 && HatTat(k.id)) ro.Add(Tatkasten(k, farbe));
            if (k.f != null)
            {
                string jetzt = Held.Beschreibe(k.f, Mathf.Max(1, mit)), dann = rang < k.hoechst && rang > 0 ? Held.Beschreibe(k.f, mit + 1) : null; ro.Add(L(jetzt, "infotext")); if (dann != null) { var neu = dann.Split('\n').Except(jetzt.Split('\n')).ToArray(); if (neu.Length > 0) ro.Add(E("rangkasten", L($"Mit Rang {mit + 1}", "kartentitel"), L(string.Join("\n", neu), "neuwert"))); }
                if (k.f.praegungen is { Length: > 0 }) { ro.Add(E("wertekopf", L("Prägungen", "gruppe"), new Trennblatt())); int an = H.koennen?.Find(x => x.id == k.id)?.praegung ?? 0; for (int i = 0; i < k.f.praegungen.Length; i++) ro.Add(Praegungszeile(k, i + 1, k.f.praegungen[i], an, rang)); }
            }
            else { ro.Add(L(k.g.text, "infotext")); if (k.g.werte is { Length: > 0 }) ro.Add(E("rangvergleich", E("rangkasten", L(rang > 0 ? $"Rang {mit}" : "Noch nicht gelernt", "kartentitel"), L(Werttext(k.g.werte, mit), "infowerte")), rang < k.hoechst ? E("rangkasten", L($"Rang {mit + 1}", "kartentitel"), L(Werttext(k.g.werte, mit + 1), "neuwert")) : null)); }
            var fuss = E("einzelfuss"); string g = Sperrgrund(k); if (g != "") fuss.Add(L(g, rang >= k.hoechst ? "sperrgrund fertig" : "sperrgrund")); var kn = E("tatreihe"); if (rang < k.hoechst) { var b = K(rang == 0 ? "Lernen" : $"Rang {rang + 1} lernen", () => Lerne(k), "klein"); b.EnableInClassList("gross", g == ""); b.EnableInClassList("aus", g != ""); kn.Add(b); } if (k.f != null && mit > 0) kn.Add(K("Auf die Leiste", () => Nimm(k), "klein")); fuss.Add(kn); einzel.Add(fuss);
        }
        VisualElement Tatkasten(Knoten k, Color farbe)
        {
            int ziel = H.TatZiel(k.id), n = Mathf.Min(H.TatStand(k.id), ziel); bool fertig = H.TatVollbracht(k.id); var e = E(fertig ? "tatkasten fertig" : "tatkasten", E("tatkopfzeile", L(fertig ? "Bewährung bestanden" : H.TatOffen(k.id) ? "Deine Bewährung" : "Bewährung, noch verschlossen", "kartentitel"), L(H.TatText(k.id), "tatzahl")), L(Tattext(k.f), "infotext")); var f = E("wegfuell"); f.style.width = Length.Percent(fertig ? 100 : 100f * n / ziel); f.style.backgroundColor = fertig ? Zier.Gold : Color.Lerp(farbe, Color.white, .15f); e.Add(E("wegbalken", f));
            if (!fertig) { var b = K(H.angeheftet.Contains(k.id) ? "Nicht mehr anheften" : "Im Kampf anzeigen", () => Hefte(k), "klein"); e.Add(b); } return e;
        }
        static VisualElement Rangblaetter(int rang, int hoechst, int mit, Color f) { var r = E("rangreihe"); for (int i = 0; i < Mathf.Max(hoechst, mit); i++) { var b = E(i < rang ? "rangblatt" : i < mit ? "rangblatt geliehen" : "rangblatt offen"); if (i < rang) b.style.backgroundColor = Color.Lerp(f, Color.white, .3f); r.Add(b); } r.Add(L(mit > rang ? $"Rang {rang}, mit Ausrüstung {mit}" : rang == 0 ? "nicht gelernt" : $"Rang {rang} von {hoechst}", "stueckart")); return r; }
        static VisualElement Uebungsbalken(int n, int ziel) { var f = E("uebungsfuell"); f.style.width = Length.Percent(100f * n / Mathf.Max(1, ziel)); return E("uebung", E("uebungsbalken", f), L($"Übung {n} / {ziel}", "sperrtext")); }
        VisualElement Praegungszeile(Knoten k, int nr, Praegung p, int an, int rang)
        {
            int ziel = H.UebungZiel(k.id, nr), ueb = Mathf.Min(H.Uebung(k.id), ziel); bool auf = H.PraegungFrei(k.id, nr), da = an == nr; var b = new Button(() =>
            {
                if (!auf) { Hinweis(rang < 1 ? "Lerne die Fähigkeit zuerst" : $"Noch {ziel - ueb} wirksame Einsätze"); return; } if (an != 0 && !amSchrein) { Hinweis("Wechseln kannst du sie nur an einer Lampe oder einem Schrein"); return; }
                if (H.Praege(k.id, da ? 0 : nr)) { Ton.Spiele("Segen", S.transform.position); Neu(); } else Hinweis("Das geht hier nicht");
            }); b.AddToClassList("praegung"); b.EnableInClassList("an", da); b.EnableInClassList("zu", !auf); b.Add(E(da ? "praegemarke an" : "praegemarke")); b.Add(E("praegetext", L(p.name, "praegename"), L(p.text, "praegeinhalt"), auf ? null : Uebungsbalken(ueb, ziel))); b.RegisterCallback<FocusInEvent>(_ => (b.GetFirstAncestorOfType<ScrollView>())?.ScrollTo(b)); return b;
        }
        VisualElement Kraftkasten(Pfadkraft k, string ab, bool da) { if (k == null || string.IsNullOrEmpty(k.name)) return null; var e = E(da ? "machtkasten da" : "machtkasten", L(ab, "kartentitel"), L(k.name, "machtname"), L(k.text, "infotext")); if (k.werte is { Length: > 0 }) e.Add(L(Werttext(k.werte), "infowerte")); return e; }
        void PfadEinzel(VisualElement ro, Pfad p) { int n = H.PunkteIn(p.id), st = H.Pfadstufe(p.id); var na = L(p.name, "einzelname"); na.style.color = Hell(p); ro.Add(E("einzelkopf", Pfadbild(H.Klasse, p, "einzelbild"), E("einzelkopftext", na, L(p.rolle, "stueckart"), L($"{n} {(n == 1 ? "Punkt" : "Punkte")}", "pfadpunkte")))); ro.Add(new Fuellstand(n, RechtZwei, new[] { RechtEins, RechtZwei }, Daten.Farbe(p.farbe))); ro.Add(L(p.text, "infotext")); ro.Add(E("", Kraftkasten(p.gabe, $"Pfadgabe · {Mathf.Min(n, RechtEins)} / {RechtEins}", st >= 1), Kraftkasten(p.meister, $"Meisterschaft · {Mathf.Min(n, RechtZwei)} / {RechtZwei}", st >= 2))); }
        void MischEinzel(VisualElement ro, Mischpfad m)
        {
            int st = H.Mischstufe(m.id); string bild = $"Koennen/{H.Klasse.id}_m_{m.a}_{m.b}"; ro.Add(E("einzelkopf", Bild(bild, SternP, Zier.Gold, "einzelbild rund_"), E("einzelkopftext", L(m.name, "einzelname"), L($"{Pfadname(m.a)} und {Pfadname(m.b)}", "stueckart"), L(Fortschritt(m), "pfadpunkte")))); var g = Geltend(); bool reif = Mathf.Min(H.PunkteIn(m.a), H.PunkteIn(m.b)) >= MischEins;
            ro.Add(L(st > 0 ? "Diese Mischkraft gilt" : reif && g != null ? $"Ruht: Es gilt nur eine Mischkraft, zurzeit {g.name}" : "Es gilt immer nur die Mischung mit den meisten Punkten", st > 0 ? "sperrgrund fertig" : "sperrgrund")); ro.Add(L(m.text, "infotext")); ro.Add(E("", Kraftkasten(m.stufe1, $"Erste Stufe · je {MischEins}", st >= 1), Kraftkasten(m.stufe2, $"Zweite Stufe · je {MischZwei}", st >= 2)));
        }
    }
}
