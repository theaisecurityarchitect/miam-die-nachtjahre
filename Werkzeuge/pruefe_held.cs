// Prüft die Heldenlogik (Lernen, Bewährung, Übung, Vergessen, alte Stände, Verteilen) außerhalb von Unity. Aufruf über pruefe_held.sh.
using System; using System.IO; using System.Linq; using System.Reflection; using System.Text.Json; using System.Runtime.Loader; using Nachtjahre;
static class P
{
    static int schlecht; static void Soll(bool ok, string t) { if (!ok) { schlecht++; Console.WriteLine("SCHLECHT " + t); } }
    static int Main(string[] a) { var refs = File.ReadAllLines(a[2]); AssemblyLoadContext.Default.Resolving += (c, n) => { var p = refs.FirstOrDefault(r => Path.GetFileNameWithoutExtension(r) == n.Name); if (p == null) return null; if (!Path.IsPathRooted(p)) p = Path.Combine(a[1], p); return c.LoadFromAssemblyPath(p); }; return Lauf(a[0]); }
    static int Lauf(string json)
    {
        var d = JsonSerializer.Deserialize<Daten>(File.ReadAllText(json), new JsonSerializerOptions { IncludeFields = true }); typeof(Daten).GetField("_i", BindingFlags.NonPublic | BindingFlags.Static).SetValue(null, d); var nach = typeof(Held).GetMethod("NachladenKoennen", BindingFlags.NonPublic | BindingFlags.Instance);
        foreach (var k in d.klassen)
        {
            var h = new Held { klasse = k.id }; Soll(h.Auf(0) != null && h.Auf(1) == null && h.KoennenPunkte == 1, k.id + " Anfang"); int gemeldet = 0; h.Vollbracht += _ => gemeldet++;
            Soll(!k.Alle.Any(f => h.Lernbar(f.id) && f.id != k.faehigkeiten[0].id), k.id + " etwas ohne Tat lernbar"); Soll(h.Bewaehrungen.Count == k.Alle.Length - 1, k.id + " Bewährungen");
            var erste = h.Bewaehrungen.First(f => f.grund == 0 && f.tat.dazuZahl == 0 && (f.reihe == 0 || f.reihe == 1 && f.pfad == k.faehigkeiten[0].pfad)); h.TatZaehle(erste, erste.tat.zahl - 1); Soll(!h.TatVollbracht(erste.id) && h.TatStand(erste.id) == erste.tat.zahl - 1, "Stand"); h.TatZaehle(erste, 1); Soll(gemeldet == 1 && h.Lernbar(erste.id) && h.Lerne(erste.id) && h.Auf(1)?.id == erste.id, k.id + " lernen " + erste.id);
            int geuebt = 0; h.Geuebt += (_, n) => geuebt = n; for (int i = 0; i < 39; i++) h.Uebe(erste.id); Soll(!h.Praege(erste.id, 1), "Prägung zu früh"); h.Uebe(erste.id); Soll(geuebt == 1 && h.Praege(erste.id, 1) && !h.Praege(erste.id, 2) && h.Auf(1).gepraegt != null, "Prägung 1");
            h.glut = 99999; Soll(h.Vergessen() && h.TatVollbracht(erste.id) && h.Uebung(erste.id) == 40 && h.KoennenPunkte == 1, k.id + " vergessen");
            var alt = new Held { klasse = k.id, stufe = 25, besiegt = 900 }; alt.leiste = null; nach.Invoke(alt, null); Soll(Enumerable.Range(0, 5).All(i => alt.Auf(i)?.id == k.faehigkeiten[i].id) && alt.KoennenPunkte == 25, k.id + " alter Stand");
            alt.Verteile(""); Soll(alt.koennen.All(g => k.Koennen(g.id) == null || alt.geschenkt.Contains(g.id)), k.id + " Verteile ohne Taten"); foreach (var f in k.Alle) { Soll(f.tat.art == "" || !string.IsNullOrEmpty(h.TatText(f.id)), "Tattext"); foreach (var p in f.praegungen) for (int r = 1; r < 9; r += 7) { var g = f.Gerechnet(r, p, 1); Soll(g.radius > 0 && g.anzahl > 0 && g.takt > 0 && g.abkling >= 0 && (f.dauer <= 0 || g.dauer > 0) && !float.IsNaN(g.schaden), "Prägung rechnet falsch: " + p.id); Held.Beschreibe(g, r); } }
            for (int s = 0; s < 20; s++) foreach (int st in new[] { 5, 15, 40 })
            {
                var v = new Held { klasse = k.id, stufe = st }; v.Verteile(s.ToString(), true); Soll(v.KoennenPunkte == 0 && v.Auf(0) != null, $"{k.id} {s} {st}: Rest {v.KoennenPunkte}"); if (st >= 15) Soll(Enumerable.Range(0, 5).All(i => v.Auf(i) != null), $"{k.id} {s} {st}: Leiste");
                for (int i = 0; i < 5; i++) if (v.Auf(i) is { } f) { Held.Beschreibe(f, 1); foreach (var e in new[] { f.Neben, f.Splitter, f.Lache(3), f.Echo(.5f) }) Soll(e.schaden >= 0, "Folge"); }
                if (st == 40) { var m = v.Mischung; bool misch = s % 2 == 1; Soll(misch ? m != null && v.Mischstufe(m.id) == 2 : k.pfade.Any(p => v.Pfadstufe(p.id) == 2), $"{k.id} {s}: Stufe 40 {(misch ? "gemischt" : "rein")} {string.Join(' ', k.pfade.Select(p => p.id + v.PunkteIn(p.id)))}"); if (s < 2) Console.WriteLine($"{k.name} {s}: {v.Pfadtitel} | {string.Join(", ", Enumerable.Range(0, 5).Select(i => v.Auf(i).name + (v.Auf(i).gepraegt != null ? "/" + v.Auf(i).gepraegt.name : "")))}"); }
            }
        }
        Console.WriteLine(schlecht == 0 ? "Held-Logik stimmt" : schlecht + " Fehler"); return schlecht == 0 ? 0 : 1;
    }
}
