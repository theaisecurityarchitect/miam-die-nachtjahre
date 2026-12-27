using System; using System.Collections.Generic; using System.IO; using System.Linq; using UnityEngine; using Nachtjahre;
/// Spielt die Klassenreihen im laufenden Editor durch (Play-Modus, unity command script run), ohne auf Bilder zu warten: Der Quest-Takt wird von Hand gedreht, Feinde fallen durch Spieler.Triff, also über dieselben Haken wie im Spiel.
/// Questprobe.Los("schildwacht") eine Klasse, Questprobe.Los() alle spielbaren (nur mit viel Speicher: je Klasse bis zu 7 GB, weil kein Bild dazwischenliegt; besser einzeln aufrufen). Gibt Zeilen mit OK oder FEHLER zurück. Der Editor-Spielstand wird vorher gesichert und danach zurückgelegt.
public static class Questprobe
{
    static readonly List<string> aus = new(); static Spiel S => Spiel.I; static Held H => Spiel.I.held; static Spieler Sp => Spiel.I.spieler; static Klassenquest Q => Spiel.I.quest; static string wo;
    static bool Ja(bool b, string was) { if (!b) aus.Add($"FEHLER {wo}: {was}"); return b; }

    public static string Los(string klasse = "")
    {
        aus.Clear(); if (!Application.isEditor || !Application.isPlaying || S == null) return "FEHLER nur im Editor und im Play-Modus"; if (Daten.I.klassenquests == null) return "FEHLER keine Klassenquests in Spieldaten.json";
        var dateien = new[] { "held-editor.json", "held-editor.json.alt" }.Select(n => Path.Combine(Application.persistentDataPath, n)).ToArray(); var alt = dateien.Select(p => File.Exists(p) ? File.ReadAllBytes(p) : null).ToArray();
        try
        {
            foreach (var k in Daten.I.klassen) if (klasse == "" || k.id == klasse) { wo = k.id; if (!Ja(Daten.I.QuestVon(k.id) != null, "keine Reihe")) continue; try { Reihe(k.id); } catch (Exception e) { Ja(false, "Ausnahme " + e); } try { Rueckblick(k.id); } catch (Exception e) { Ja(false, "Ausnahme im Rückblick " + e); } }
            wo = "Daten"; Figuren();
        }
        finally { for (int i = 0; i < dateien.Length; i++) if (alt[i] != null) File.WriteAllBytes(dateien[i], alt[i]); else if (File.Exists(dateien[i])) File.Delete(dateien[i]); S.Titel(); }
        aus.Add($"{(aus.Any(x => x.StartsWith("FEHLER")) ? "FEHLER" : "OK")} gesamt: {aus.Count(x => x.StartsWith("OK"))} gut, {aus.Count(x => x.StartsWith("FEHLER"))} Fehler"); return string.Join("\n", aus);
    }

    // ------------------------------------------------------------ Eine Klasse, sechs Schritte
    static void Reihe(string klasse)
    {
        S.NeuerHeld("Probe", "valunas", klasse); H.erzaehlt = 999; Ja(H.Rang == "", "Rang vor dem ersten Schritt");
        for (int i = 0; i < 6; i++)
        {
            int fehler = aus.Count; var s = H.Quest.schritte[i]; wo = $"{klasse} {i + 1} „{s.name}“ ({s.aufgabe.art})"; if (!Ja(H.questSchritt == i, $"Stand {H.questSchritt} statt {i}")) return;
            var g = Daten.I.gebiete.First(x => x.id == s.Platz); H.halle = g.zahl == 0 ? g.von + i : g.von + (s.gebiet != "" ? s.strecke : 0); H.tiefste = Mathf.Max(H.tiefste, H.halle); H.stufe = Mathf.Max(H.stufe, s.stufe); S.Betrete(4711 + i); if (!Annehmen(s)) return;
            if (i % 2 == 1) { S.Sichern(); S.held = Held.Laden(); S.Betrete(815 + i); Q.Takt(.6f); Ja(Q.lage == Klassenquest.Lage.Laeuft, "läuft nach dem Laden nicht weiter"); }
            Q.Gefallen(); Ja(Q.lage == Klassenquest.Lage.Laeuft && !Q.Aufgabe.Fertig, "nach einem Sturz nicht mehr offen");
            Ja(Q.Zeile.StartsWith(s.ziel), "Kampfanzeige: " + Q.Zeile); if (!Spiele(s) || !Ja(Q.lage == Klassenquest.Lage.Vollbracht && H.questErledigt, $"Aufgabe nicht erledigt, Stand {H.questStand} / {Q.Aufgabe?.Von}, „{Q.Aufgabe?.Hinweis}“, Ziel {Q.Aufgabe?.Ziel}, Held {Sp.transform.position}, Dinge {string.Join(", ", Dinge<Questding>().Select(x => x.name + x.transform.position))}")) return;
            Ja(H.questLeihe == "" && (Sp.gestaltGrund == null), "Geliehenes nicht zurückgegeben"); int lehren = H.lehren, offen = H.geoeffnet.Count, zu = H.Verschlossen.Count; Belohnung(i); if (!Ja(Q.lage == Klassenquest.Lage.Genug && H.questSchritt == i + 1, "Schritt nicht abgeschlossen")) return;
            Ja(H.Rang == s.rang && H.Titelzeile.StartsWith(s.rang), "Rangtitel " + H.Titelzeile); Ja(H.lehren == lehren + s.lehre, "Lehre"); Ja(s.ersetzt == "" || H.TatVollbracht(s.ersetzt), "Bewährung " + s.ersetzt); Ja(H.geoeffnet.Count == offen + Mathf.Min(s.oeffnet, zu), $"Pfade {offen} → {H.geoeffnet.Count}");
            Ja(s.stueck.name == "" || H.rucksack.Any(x => x.name == s.stueck.name && x.werte.Count == s.stueck.werte.Length && x.gesperrt), "Stück fehlt: " + s.stueck.name); Ja(s.aussehenId == "" || H.aussehenFrei.Contains(s.aussehenId), "Aussehen " + s.aussehenId); Ja(s.wahl.moeglichkeiten.Length == 0 || s.wahl.moeglichkeiten.Count(m => H.Tat(m.id)) == 1, "Entscheidung nicht gemerkt");
            Q.Takt(5); Ja(Q.lage == Klassenquest.Lage.Genug, "zweiter Schritt in derselben Halle"); S.Sichern(); var h = Held.Laden(); Ja(h.questSchritt == i + 1 && h.Rang == H.Rang && h.geoeffnet.Count == H.geoeffnet.Count && h.taten.Count == H.taten.Count, "Spielstand verliert etwas");
            if (aus.Count == fehler) aus.Add($"OK {wo}: {H.Titelzeile}");
        }
        Ja(H.Questschritt == null, "nach dem sechsten Schritt noch einer"); var erster = H.Quest.schritte[0]; Ja(H.Trage(erster.id) && H.Rang == erster.rang, "alter Rang nicht wählbar");
    }

    /// Löst den Auslöser aus, spricht mit der Person und nimmt an.
    static bool Annehmen(QuestschrittD s)
    {
        string a = s.ausloeser; if (a != "zuflucht") { Q.Takt(.6f); Ja(Q.lage == Klassenquest.Lage.Ruht, "steht schon vor dem Auslöser da"); }
        if (a.StartsWith("licht")) { int n = a[5] - '0'; foreach (var x in S.hallen.schreine) if (!x.brennt && n-- > 0) { x.brennt = true; Sp.transform.position = Frei(x.transform.position, 2); } }
        else if (a == "raum") foreach (var r in S.hallen.raeume) { if (r.art != Raumart.Kampf || Q.lage != Klassenquest.Lage.Ruht) continue; Sp.transform.position = Frei(r.Mitte, 0); Q.Takt(.6f); }
        else if (a == "anfuehrer") Toete(Gegner.Alle.First(g => g.eigenname != null)); else if (a == "sieg") { var m = S.hallen.raeume.First(r => r.art == Raumart.Mutter); Sp.transform.position = Frei(m.Mitte, 0); S.MutterBesiegt(m.Mitte); }
        Q.Takt(.6f); if (!Ja(Q.lage == Klassenquest.Lage.Steht && Q.Sprecher, "niemand spricht den Helden an")) return false; Ja(S.hallen.gitter.Frei(Q.Sprecher.transform.position), "Person steht in der Wand"); Sp.transform.position = Q.Sprecher.transform.position + Vector3.back; Raeume(); Q.Sprecher.Nutze(Sp); if (!Ja(S.ui.Fragt, "kein Gespräch")) return false; S.ui.Antworte(0); return Ja(Q.lage == Klassenquest.Lage.Laeuft && H.questAngenommen, "nicht angenommen");
    }
    static void Belohnung(int i) { for (int n = 0; n < 40 && Q.lage == Klassenquest.Lage.Vollbracht; n++) { Raeume(); Q.Takt(.6f); if (S.ui.Fragt) S.ui.Antworte(i % 2); } }

    // ------------------------------------------------------------ Aufgaben
    static bool Laeuft => Q.lage == Klassenquest.Lage.Laeuft;
    static bool Spiele(QuestschrittD s)
    {
        var a = Q.Aufgabe.a; for (int n = 0; n < 400 && Laeuft; n++) switch (a.art)
            {
                case "erschlage": { Q.Takt(1.6f); var g = Klassenquest.Naechster(Q.Rolle(a.rolle)); if (g) Falle(g, a); break; }
                case "verschone": { Q.Takt(1.6f); var d = Q.Rolle(a.rolle); if (a.weg == "leben") { var g = Klassenquest.Naechster(d); if (g) Toete(g); } else { var g = Gegner.Alle.FirstOrDefault(x => Klassenquest.Lebt(x) && x.d == d && Klassenquest.Lebt(x.herrin)); if (g) Toete(g.herrin); } break; }
                case "halte": Hin(); Q.Takt(.5f); Raeume(); break;
                case "rede": Hin(); Dinge<Questfigur>().First(f => Weit(f, Q.Aufgabe.Ziel.Value) < .1f).Nutze(Sp); S.ui.Antworte(0); Q.Takt(.1f); break;
                case "finde": Sp.transform.position = Dinge<Questding>().First().transform.position; Q.Takt(.4f); break;
                case "wirke": { var d = Dinge<Questding>().First(); Sp.transform.position = Klassenquest.Stehplatz(d.transform.position, 1.2f); if (a.mit.StartsWith("element:")) { var f = Enumerable.Range(0, 5).Select(Sp.Auf).FirstOrDefault(x => x?.element == a.mit.Substring(8)); if (!Ja(f != null, "kein Zauber mit " + a.mit)) return false; Maechte.Gewirkt(Sp, f, d.transform.position); } else { d.Nutze(Sp); for (int k = 0; k < 5; k++) Q.Takt(.3f); } Q.Takt(.1f); break; }
                case "trage": Hin(); if (Dinge<Questding>().FirstOrDefault() is { } t) { t.Nutze(Sp); Q.Takt(.1f); if (n == 0 && a.last == "zerbrechlich") { for (int k = 0; k < 3; k++) Q.Getroffen(); Ja(Dinge<Questding>().Any(), "zerbricht nicht"); break; } Hin(); } Q.Takt(.1f); break;
                case "zweikampf": { Hin(); Q.Takt(.1f); var g = Gegner.Alle.FirstOrDefault(x => x.eigenname == a.gegner && Klassenquest.Lebt(x)); if (g) { Toete(g); Ja(a.ende == "faellt" || !g.tot, "Gegner stirbt, statt aufzugeben"); } Q.Takt(.1f); break; }
                case "geleite": Hin(); if (Dinge<Questding>().FirstOrDefault() is { } w) { w.Nutze(Sp); Q.Takt(.1f); } if (Q.Aufgabe.Ziel is { } z) Sp.transform.position = Frei(z, 2); for (int k = 0; k < 20 && Laeuft; k++) Q.Takt(.1f); break;
                case "bestehe": if (!Raum(a, n)) return false; break;
            }
        return true;
    }
    static bool Raum(AufgabeD a, int n)
    {
        Q.Takt(2.1f); if (Q.Aufgabe.Ziel == null) return n < 40 || Ja(false, "kein Raum mit Feinden"); Hin(); var r = S.hallen.RaumBei(Sp.transform.position); if (!Ja(r != null, "Ziel liegt in keinem Raum")) return false; if (a.ohne == "toeten") Sp.transform.position = Frei(new Vector3(r.r.xMin * 2 + 2, 0, r.r.yMin * 2 + 2), 0); foreach (var g in Gegner.Alle.ToArray()) if (g.raum == r) g.Wecke(); Q.Takt(.1f); int vor = H.questStand;
        if (n == 0) switch (a.ohne) { case "ausweichen": Q.Rolle(); break; case "treffer": Q.Getroffen(); break; case "rast": Q.Rast(); break; case "flasche": Sp.flaschen--; Q.Takt(.1f); break; case "grundangriff": Maechte.Gewirkt(Sp, Sp.Auf(0), r.Mitte); break; }
        if (a.ohne == "toeten") { if (n == 0) Toete(Gegner.Alle.First(g => g.raum == r && Klassenquest.Lebt(g))); Sp.transform.position = S.hallen.start; Q.Takt(.1f); } else { foreach (var g in Gegner.Alle.ToArray()) if (g.raum == r) Toete(g); Q.Takt(.1f); }
        if (n == 0) Ja(H.questStand <= vor && Laeuft, "gebrochener Raum zählt trotzdem"); Raeume(); return true;
    }
    static void Falle(Gegner g, AufgabeD a)
    {
        g.Wecke(); var p = g.transform.position; switch (a.wie)
        {
            case "ruecken": Sp.transform.position = p - g.transform.forward * 2; break; case "anlauf": for (int i = 12; i > 1; i--) { Sp.transform.position = p + Vector3.back * i * .6f; Q.Takt(.1f); } break;
            case "gestalt": Sp.transform.position = p + Vector3.back; if (!Q.InGestalt) { Sp.gestaltGrund = Sp.Auf(0).Kopie(); Toete(g); Sp.gestaltGrund = null; return; } break; case "diener": Q.Treffer(new Faehigkeit { art = "diener", element = "", id = "probe" }, g); break; default: Sp.transform.position = p + Vector3.back; break;
        }
        if (a.wie == "konter") Q.Rolle(); Toete(g);
    }

    // ------------------------------------------------------------ Alte Helden und fremde Klassen
    /// Ein weit gekommener Held ohne Queststand: Der erste Schritt kommt in der Zuflucht als Erinnerung.
    static void Rueckblick(string klasse)
    {
        wo = klasse + " Rückblick"; int fehler = aus.Count; S.NeuerHeld("Probe", "valunas", klasse); H.erzaehlt = 999; H.stufe = 40; H.halle = H.tiefste = 14; var h = JsonUtility.FromJson<Held>("{\"name\":\"Alt\",\"klasse\":\"" + klasse + "\",\"stufe\":40}"); Ja(h.questSchritt == 0 && h.geoeffnet != null && h.Rang == "" && h.Questschritt != null, "alter Spielstand"); S.Betrete(99); Q.Takt(.6f); var s = H.Quest.schritte[0];
        Ja(Q.lage == Klassenquest.Lage.Steht, "niemand in der Zuflucht"); Ja(Q.Erinnerung == (s.Platz != "hallen"), "nicht als Erinnerung erzählt"); Ja(Q.Sprecher && Weit(Q.Sprecher, S.hallen.start) < 9, "steht nicht in der Zuflucht"); if (aus.Count == fehler) aus.Add("OK " + wo);
    }
    /// Für alle Reihen, auch die noch nicht spielbaren: gibt es jede Figur, und lässt sich jede Aufgabe bauen?
    static void Figuren()
    {
        int fehler = aus.Count; S.NeuerHeld("Probe", "valunas", Daten.I.klassen[0].id); var namen = new HashSet<string>(); foreach (var k in Daten.I.klassenquests) foreach (var s in k.schritte) { namen.Add(s.figur); namen.Add(s.aufgabe.figur); foreach (var l in s.aufgabe.leute) namen.Add(l.figur); if (s.aufgabe.form.StartsWith("figur:")) namen.Add(s.aufgabe.form.Substring(6)); try { Questaufgabe.Neu(Q, s.aufgabe); } catch (Exception e) { Ja(false, s.id + " " + e.Message); } }
        foreach (var n in namen) if (n != "") try { Ja(Questfigur.Zieh(n, S.hallen.transform, false), "Figur " + n); } catch (Exception e) { Ja(false, $"Figur {n}: {e.Message}"); } if (aus.Count == fehler) aus.Add($"OK {Daten.I.klassenquests.Length} Reihen, {namen.Count - 1} Figuren");
    }

    // ------------------------------------------------------------ Kleinkram
    static float Weit(Component a, Vector3 b) => Klassenquest.Flach(a.transform.position, b);
    static List<T> Dinge<T>() where T : Ding => Ding.Alle.OfType<T>().Where(d => d.Nutzbar).ToList();
    static Vector3 Frei(Vector3 p, float r) => Klassenquest.Stehplatz(p, r);
    static void Hin() { if (Q.Aufgabe.Ziel is { } z) Sp.transform.position = z; }
    static void Toete(Gegner g) { g.Wecke(); for (int i = 0; i < 6 && Klassenquest.Lebt(g); i++) Sp.Triff(g, Sp.Auf(0), 1e6f, Vector3.zero, .45f); }
    /// Räumt weg, was wach ist, damit niemand mehr bedrängt
    static void Raeume() { foreach (var g in Gegner.Alle.ToArray()) if (g.wach && Klassenquest.Lebt(g) && g is not Endgegner) Toete(g); }
}
