// Prüft Beute, Schmiede, alte Stände und alle Mächte im Lauf. Start: Werkzeuge/beuteprobe/lauf.sh
using System;
using System.Collections.Generic;
using System.Linq;
using Nachtjahre;
using UnityEngine;

static class Probe
{
    static int fehler; static void Ja(bool b, string t) { if (b) return; fehler++; if (fehler < 40) Console.WriteLine("FEHLER " + t); }
    static Held Neu(string klasse, string haus, int stufe, int halle = 9) { var h = new Held { klasse = klasse, haus = haus, stufe = stufe, halle = halle }; h.Anfangsausruestung(); Spiel.I.held = h; return h; }
    static int Main(string[] a)
    {
        var D = Daten.I; Fall("Beute", () => BeuteProbe(D)); Fall("Schmiede", () => Schmiede(D)); Fall("Alte Stände", Alt); Fall("Mächte", () => Maechteprobe(D, a.Contains("tabelle"))); Console.WriteLine(fehler == 0 ? "alles gut" : fehler + " Fehler"); return fehler == 0 ? 0 : 1;
    }
    static void Fall(string n, Action a) { try { a(); } catch (Exception e) { fehler++; Console.WriteLine($"FEHLER {n}: {e}"); } }

    static void BeuteProbe(Daten D)
    {
        var gesehen = new HashSet<string>(); var symbole = new HashSet<string>(); var selten = new int[5]; int n = 0, eigen = 0, koerper = 0, haus = 0;
        foreach (var k in D.klassen) foreach (var hs in new[] { "valunas", "ondion" }) foreach (var (stufe, halle) in new[] { (1, 1), (7, 3), (13, 5), (19, 7), (22, 8), (40, 12) })
        {
            var h = Neu(k.id, hs, Math.Min(40, stufe), halle); for (int i = 0; i < 900; i++)
            {
                int min = i % 300 == 0 ? 3 : i % 50 == 0 ? 2 : i % 7 == 0 ? 1 : 0; var s = Beute.Wuerfle(stufe, .3f, min); n++; selten[s.seltenheit]++; Ja(s.seltenheit >= min, "Mindestseltenheit"); Ja(Array.IndexOf(Daten.Plaetze, s.platz) >= 0 && s.platz != "Ring 2", "Platz " + s.platz); Ja(!string.IsNullOrEmpty(s.aussehen) && !string.IsNullOrEmpty(s.grund), "Form fehlt " + s.name);
                if (s.platz == "Waffe") Ja(s.aussehen == h.Waffenform, "fremde Waffe"); if (s.aussehen is "platte" or "leder" or "tuch") { koerper++; if (s.aussehen == h.Ruestungsart) eigen++; } if (s.seltenheit < 3 || s.seltenheit == 4) Ja(s.zusaetze.Count == D.seltenheiten[s.seltenheit].zusaetze, $"Zusatzzahl {s.name} {s.zusaetze.Count}"); if (s.seltenheit == 4 && D.SatzVon(s.satz).haus == hs) haus++;
                Ja(s.zusaetze.Select(z => z.id).Distinct().Count() == s.zusaetze.Count, "doppelter Zusatz"); foreach (var z in s.zusaetze) { gesehen.Add(z.id); Ja(z.zahl > 0, "Zusatz ohne Zahl " + z.wert); Ja(!z.wert.StartsWith("rang:") || h.KlassenKoennen.Any(f => "rang:" + f.id == z.wert), "fremder Rang"); Ja(!D.elemente.Any(e => e.id == z.wert) || h.Nutzt(z.wert), "fremdes Element"); }
                if (s.macht != "") { gesehen.Add("m:" + s.macht); Ja(s.Kraft != null && s.machtZahl != 0, "Macht " + s.macht); } var l = s.Zeilen(); Ja(l.Count > 0 && l.All(z => !string.IsNullOrEmpty(z.text) && !z.text.Contains("{")), "Zeilen " + s.name); symbole.Add(s.Symbol); _ = s.Schein; _ = s.Farbe; if (i % 5 == 0) h.Vergleich(s);
                if (h.Aufheben(s)) { if (i % 3 == 0) h.Anlegen(s); else h.Einschmelzen(s); } if (h.rucksack.Count > 20) h.rucksack.Clear();
            }
            Ja(h.an.Count <= 11 && h.an.GroupBy(x => (x.platz, x.zweit)).All(g => g.Count() == 1), "Platz doppelt"); Ja(h.An("Ring 2") != null, "zweiter Ring leer");
            for (int i = 0; i < 300; i++) Ja(D.SteinVon(Beute.Stein(h, stufe, .3f)) != null, "Stein");
        }
        foreach (var z in D.zusaetze) Ja(gesehen.Contains(z.id), "nie gefallen: " + z.id); foreach (var m in D.maechte) if (!gesehen.Contains("m:" + m.id)) Console.WriteLine("  selten: Macht nie gesehen " + m.id);
        Console.WriteLine($"{n} Funde, je Seltenheit {string.Join("/", selten.Select(x => (100f * x / n).ToString("0.0")))} %, eigene Rüstungsart {100 * eigen / koerper} %, eigenes Haus {100 * haus / Math.Max(1, selten[4])} %, {symbole.Count} Symbole");
    }

    static void Schmiede(Daten D)
    {
        var h = Neu("schildwacht", "ondion", 20); h.glut = 1000000; Stueck s; do s = Beute.Wuerfle(20, 0, 2); while (s.seltenheit != 2 || s.platz != "Waffe" || s.macht != ""); h.Aufheben(s); h.Anlegen(s);
        Ja(h.Haerten(s) && s.haertung == 1, "Härten"); var alt = s.zusaetze[1].id; Ja(h.Neuwurf(s, 1), "Neuwurf"); Ja(s.zusaetze[1].id != alt && s.zusaetze[0].fest && !s.zusaetze[1].fest && !h.Neuwurf(s, 0) && h.Neuwurf(s, 1), "Neuwurf bindet"); Ja(s.zusaetze.Select(z => z.id).Distinct().Count() == 4, "Neuwurf doppelt");
        while (h.Fassen(s)) { } Ja(s.fassungen == 2, "Fassen"); h.SteinDazu("stein_feuer_1", 5); var w0 = h.Rechne()["feuer"]; Ja(h.SteinEin(s, "stein_feuer_1") && h.SteinEin(s, "stein_feuer_1") && !h.SteinEin(s, "stein_feuer_1"), "SteinEin"); Ja(h.Rechne()["feuer"] > w0 + .05f, "Stein wirkt"); Ja(h.SteinZahl("stein_feuer_1") == 3 && h.SteineLegen("stein_feuer_1") && h.SteinZahl("stein_feuer_2") == 1, "Steine legen"); Ja(h.SteineRaus(s) && h.SteinZahl("stein_feuer_1") == 2 && s.steine.Count == 0, "SteineRaus");
        Stueck u; do u = Beute.Wuerfle(20, 0, 3); while (u.seltenheit != 3 || !D.MachtVon(u.macht).Auf("Waffe") || !h.Nutzt(D.MachtVon(u.macht).braucht)); h.Aufheben(u); Ja(h.MachtLoesen(u) && !h.rucksack.Contains(u) && h.maechte.Count == 1, "Macht lösen"); Ja(h.MachtAuf(s, u.macht) && h.Macht(u.macht) == u.machtZahl, "Macht auf"); Ja(!h.MachtAuf(u, u.macht), "Macht nur auf Meisterliches");
        // Satz: Teile zählen, Stufen gelten, eigenes Haus stärker
        foreach (var sa in D.saetze) { h.an.Clear(); h.haus = "ondion"; int n = 0; foreach (var t in sa.teile) { h.an.Add(new Stueck { platz = t.platz, name = t.name, satz = sa.id, seltenheit = 4, stufe = 10, aussehen = "platte" }); Ja(h.Teile(sa.id) == ++n, "Teile"); h.Rechne(); Ja((h.Macht(sa.id) != 0) == (n == 4), "Satzkraft " + sa.id); } Ja(h.Macht(sa.id) == (sa.haus == "ondion" ? 1.5f : 1), "eigenes Haus"); Ja(h.an[0].Zeilen().Count(z => z.art == "satz" && z.aktiv) == 8, "Satzzeilen"); }
        // Vergleich lässt den Helden unverändert und stimmt mit dem Anlegen überein
        h = Neu("frostsaenger", "valunas", 20); for (int i = 0; i < 200; i++) { var x = Beute.Wuerfle(20, .5f, 1); h.Aufheben(x); var vor = h.Rechne(); var d = h.Vergleich(x).ToDictionary(z => z.wert, z => z.zahl); var nach0 = h.Rechne(); h.Anlegen(x); var nach = h.Rechne(); foreach (var a in D.werte) { Ja(vor[a.id] == nach0[a.id] || Math.Abs(vor[a.id] - nach0[a.id]) < .01, "Vergleich verändert"); Ja(Math.Abs(nach[a.id] - vor[a.id] - d.GetValueOrDefault(a.id)) < .06, $"Vergleich {a.id}"); } if (h.rucksack.Count > 20) h.rucksack.Clear(); }
        // Speichern und Laden
        var j = JsonUtility.ToJson(h); var h2 = JsonUtility.FromJson<Held>(j); Ja(JsonUtility.ToJson(h2) == j, "Speichern verliert etwas"); Ja(Math.Abs(h2.Rechne()["leben"] - h.Rechne()["leben"]) < .1, "Werte nach Laden");
    }
    static void Alt()
    {
        var j = "{\"name\":\"Alt\",\"haus\":\"ondion\",\"klasse\":\"grenzlaeufer\",\"stufe\":14,\"glut\":50,\"halle\":4,\"tiefste\":4,\"ort\":\"fluss\",\"ortStrecke\":1,\"sterne\":[0,1],\"an\":[{\"platz\":\"Waffe\",\"name\":\"Mondgeschliffene Waffe des Adlers\",\"stufe\":9,\"seltenheit\":1,\"haertung\":2,\"werte\":[{\"wert\":\"schaden\",\"zahl\":0.2}]},{\"platz\":\"Ring\",\"name\":\"Kielring\",\"stufe\":3,\"werte\":[{\"wert\":\"krit\",\"zahl\":0.02}]},{\"platz\":\"Helm\",\"name\":\"Sornions Adlerfeder\",\"text\":\"x\",\"stufe\":8,\"seltenheit\":3,\"werte\":[{\"wert\":\"krit\",\"zahl\":0.1}]}],\"rucksack\":[{\"platz\":\"Rüstung\",\"name\":\"Wächtermantel der Stille\",\"stufe\":5,\"seltenheit\":1,\"werte\":[{\"wert\":\"ruestung\",\"zahl\":15}]},{\"platz\":\"Handschuhe\",\"name\":\"Unbekanntes\",\"stufe\":5,\"seltenheit\":0,\"werte\":[]}]}";
        var h = JsonUtility.FromJson<Held>(j); typeof(Held).GetMethod("NachladenAusruestung", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance).Invoke(h, null); Spiel.I.held = h;
        Ja(h.an.Count == 3 && h.An("Waffe").aussehen == "bogen" && h.An("Waffe").werte[0].zahl == .2f, "alte Waffe"); Ja(h.An("Helm").macht == "fernblick" && h.An("Helm").grund == "sornions_adlerfeder" && h.Macht("fernblick") > .2f, "altes Überliefertes"); Ja(h.An("Ring") != null && h.An("Ring 2") == null && h.An("Ring").aussehen == "kiel", "alter Ring"); Ja(h.rucksack[0].aussehen == "leder" && h.rucksack[1].aussehen == "leder", "alter Rucksack"); foreach (var s in h.an.Concat(h.rucksack)) s.Zeilen(); h.Rechne();
    }

    // Ein Gefecht von zwei Minuten: Wellen aus acht Feinden und einem Anführer, der Held drückt alle Fähigkeiten, weicht aus, trinkt, sammelt Glut.
    static (double schaden, double erlitten, int tode, float leben) Kampf(string klasse, Action<Held> kleide, string haus = "taurendil")
    {
        UnityEngine.Random.r = new System.Random(11); Time.time += 100; Spiel.I = new Spiel(); var h = Neu(klasse, haus, 10, 4); h.glut = 400; kleide(h); var s = new Spieler { held = h, radius = .42f, schwere = 3 }; Spiel.I.spieler = s; s.Neu(true); Gegner.Alle.Clear(); Gegner.schaden = 0; Gegner.treffe = 0; int tode = 0, bild = 0, gefallen = 0; const float dt = 1 / 30f; var f = h.Klasse.faehigkeiten; float leben = 0;
        for (float t = 0; t < 120; t += dt, bild++)
        {
            foreach (var g in Gegner.Alle.Where(g => g.tot).ToArray()) { Gegner.Alle.Remove(g); tode++; if (tode % 3 == 0) h.glut += 5; }
            while (Gegner.Alle.Count < 9) { bool an = Gegner.Alle.All(x => !x.anfuehrer); float w = UnityEngine.Random.value * 6.28f, r = 2 + UnityEngine.Random.value * 7; var g = new Gegner { anfuehrer = an, maxLeben = an ? 1200 : 260, ruestung = 40 }; g.leben = g.maxLeben; g.transform.position = s.transform.position + new Vector3(MathF.Cos(w) * r, 0, MathF.Sin(w) * r); Gegner.Alle.Add(g); }
            s.Zeit(dt); foreach (var g in Gegner.Alle.ToArray()) if (!g.tot) { g.Zeit(dt); var zu = s.transform.position - g.transform.position; if (zu.magnitude > 2.2f && !g.Handlungsunfaehig) g.transform.position += zu.normalized * 4.2f * dt * g.TempoFaktor; } Spiel.I.Schritt(dt); if (bild % 200 > 120) s.transform.position += new Vector3(6 * dt, 0, 0); s.waage = Mathf.MoveTowards(s.waage, 0, dt * 3);
            if (bild % 14 == 0) { int i = 4; while (i > 0 && (s.abkling[i] > 0 || s.kraft < f[i].kosten)) i--; var q = f[i]; s.kraft -= q.kosten; s.abkling[i] = q.abkling; s.waage += q.waage * (i == 0 ? 1 : 1.6f); if (Mathf.Abs(s.waage) >= 100) s.waage = 0; var ziel = Gegner.Alle.Where(g => !g.tot).OrderBy(g => (g.transform.position - s.transform.position).magnitude).First(); Maechte.Gewirkt(s, q, ziel.transform.position); foreach (var g in Gegner.In(ziel.transform.position, i == 0 ? .5f : 3)) s.Triff(g, q, 1, default, .7f); }
            if (bild % 90 == 0) { s.ausweichT = .9f; Maechte.Ausgewichen(s, s.transform.position); } if (bild % 600 == 599 && s.flaschen > 0) { s.flaschen--; s.Heile(s.maxLeben * .42f); }
            if (bild % 12 == 0) { var g = Gegner.Alle.FirstOrDefault(g => !g.tot && g.wankT <= 0 && g.fesselT <= 0 && (g.transform.position - s.transform.position).magnitude < 4.5f); if (g != null) s.Treffe(new Schlag { schaden = 30, element = "erde", von = g }); if (bild % 60 == 0) s.Treffe(new Schlag { schaden = 12, element = "gewebe", zustand = .5f }); }
            if (s.tot) { gefallen++; s.tot = false; s.leben = s.maxLeben; } leben += s.leben / s.maxLeben; Ja(!float.IsNaN(s.leben) && !float.IsInfinity(s.leben), "Leben ungültig"); Ja(Spiel.I.spaeter.Count < 500, "Schlange läuft voll"); if (fehler > 20) break;
        }
        return (Gegner.schaden, s.erlitten, gefallen, leben / bild);
    }
    static void Maechteprobe(Daten D, bool tabelle)
    {
        var leer = D.klassen.ToDictionary(k => k.id, k => Kampf(k.id, h => { })); var zeilen = new List<(double, string)>();
        foreach (var m in D.maechte)
        {
            var mit = new List<double>(); var tank = new List<double>(); foreach (var k in D.klassen) { var h0 = Neu(k.id, "taurendil", 10); if (!h0.Nutzt(m.braucht)) continue; var r = Kampf(k.id, h => h.an.Add(new Stueck { platz = m.platz.Split(',')[0], name = "x", macht = m.id, machtZahl = Beute.Machtzahl(m, .5f), stufe = 10, seltenheit = 3 })); mit.Add(r.schaden / leer[k.id].schaden - 1); tank.Add(r.erlitten / leer[k.id].erlitten - 1); if (Math.Abs(r.schaden - leer[k.id].schaden) < 1 && Math.Abs(r.erlitten - leer[k.id].erlitten) < 1 && Math.Abs(r.leben - leer[k.id].leben) < .001f) Console.WriteLine($"  ohne Wirkung im Gefecht: {m.id} bei {k.id}"); }
            zeilen.Add((mit.Average(), $"  {m.id,-16} Schaden {mit.Average() * 100,6:0.0} % (höchstens {mit.Max() * 100:0}) · erlitten {tank.Average() * 100,6:0.0} %"));
        }
        foreach (var sa in D.saetze) { var mit = new List<double>(); var tank = new List<double>(); foreach (var k in D.klassen) { var r = Kampf(k.id, h => { foreach (var t in sa.teile) h.an.Add(new Stueck { platz = t.platz, satz = sa.id, seltenheit = 4, stufe = 10 }); }); mit.Add(r.schaden / leer[k.id].schaden - 1); tank.Add(r.erlitten / leer[k.id].erlitten - 1); } zeilen.Add((mit.Average(), $"  {sa.id,-16} Schaden {mit.Average() * 100,6:0.0} % (höchstens {mit.Max() * 100:0}) · erlitten {tank.Average() * 100,6:0.0} %")); }
        // Alles auf einmal: darf nicht hängen und nicht ins Unendliche wachsen
        var alles = Kampf("fackelklinge", h => { foreach (var m in D.maechte) h.an.Add(new Stueck { platz = "Alles", name = "x", macht = m.id, machtZahl = m.bis, stufe = 10, seltenheit = 3 }); foreach (var sa in D.saetze) foreach (var t in sa.teile) h.an.Add(new Stueck { platz = t.platz, satz = sa.id, seltenheit = 4, stufe = 10 }); });
        Console.WriteLine($"{D.maechte.Length} Mächte und {D.saetze.Length} Sätze im Gefecht. Alles zugleich: {alles.schaden / leer["fackelklinge"].schaden:0.0}-facher Schaden, {Gegner.treffe} Treffer"); if (tabelle) foreach (var z in zeilen.OrderByDescending(z => z.Item1)) Console.WriteLine(z.Item2);
    }
}
