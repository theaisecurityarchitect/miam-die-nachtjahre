using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using System.Text;
using Unity.Scripting.LifecycleManagement;
using UnityEngine;

namespace Nachtjahre
{
    [Serializable] public partial class Faehigkeit { public string id, name, art, anim, text, element, wert, zeichen; public float schaden, radius, winkel, reichweite, dauer, takt, kosten, abkling, waage, streuung, tempo, zahl, heilung, schild; public int anzahl, durch, taste; }
    [Serializable] public partial class KlasseD { public string id, name, element, figur, rolle, text, waffe; public Wert[] werte; public Faehigkeit[] faehigkeiten; public bool frei; }
    [Serializable] public partial class Stern { public int id; public string name, element; public bool gross; public float x, y; public Wert[] werte; public int[] nachbarn; }

    /// Was der Held gelernt hat: Rang und Prägung einer Fähigkeit oder Gabe.
    [Serializable] public class Gelernt { public string id; public int rang, praegung; }

    // Erweiterungen der Daten (siehe docs/17). Leere Felder heißen: gibt es nicht.
    [Serializable] public class Praegung { public string id, name, text, regel; public int uebung; public Wert[] werte; }
    /// Bewährung, ohne die man eine Fähigkeit nicht lernen kann. dazu: verlangt noch etwas Zweites (in der letzten Reihe einen Endgegner).
    [Serializable] public class Tat { public string art, was, text, dazu; public int zahl, dazuZahl; public float mass; }
    /// Was der Held für eine Fähigkeit schon geleistet hat. Bleibt für immer.
    [Serializable] public class Fortschritt { public string id; public int stand, dazu, uebung; }
    [Serializable] public class Gabe { public string id, name, text, regel, pfad, zeichen; public int reihe, hoechst; public string[] voraus; public Wert[] werte; }
    [Serializable] public class Pfadkraft { public string name, text, regel; public Wert[] werte; }
    [Serializable] public class Pfad { public string id, name, rolle, text, farbe, element; public Pfadkraft gabe, meister; }
    [Serializable] public class Mischpfad { public string id, name, text, a, b; public Pfadkraft stufe1, stufe2; }
    public partial class Faehigkeit { public int reihe, hoechst, grund; public string[] voraus; public Praegung[] praegungen; public string regel, pfad, form; public Tat tat; }
    public partial class KlasseD { public Faehigkeit[] weitere; public Gabe[] gaben; public Pfad[] pfade; public Mischpfad[] mischpfade; public string haupt; }
    public partial class Stern { public string regel, text; }

    /// Regeln aus den Daten: "sprengung:0.4 blind:1 wandel:eis". Gleiche Namen zählen zusammen, ohne Zahl gilt 1.
    public class Regeln
    {
        readonly List<string> namen = new(); readonly List<float> zahlen = new(); readonly List<string> worte = new(); public bool Leer => namen.Count == 0;
        public float this[string n] { get { for (int i = 0; i < namen.Count; i++) if (namen[i] == n) return zahlen[i]; return 0; } }
        public string Wort(string n) { for (int i = 0; i < namen.Count; i++) if (namen[i] == n) return worte[i]; return null; }
        public Regeln Plus(string text, float mal = 1)
        {
            if (string.IsNullOrEmpty(text)) return this;
            foreach (var s in text.Split(' ', StringSplitOptions.RemoveEmptyEntries))
            {
                int d = s.IndexOf(':'); string n = d < 0 ? s : s.Substring(0, d), w = d < 0 ? "" : s.Substring(d + 1); if (!float.TryParse(w, NumberStyles.Float, CultureInfo.InvariantCulture, out float z)) z = 1;
                int i = namen.IndexOf(n); if (i < 0) { namen.Add(n); zahlen.Add(z * mal); worte.Add(w); } else { zahlen[i] += z * mal; worte[i] = w; }
            }
            return this;
        }
        public Regeln Ohne(string n) { int i = namen.IndexOf(n); if (i >= 0) { namen.RemoveAt(i); zahlen.RemoveAt(i); worte.RemoveAt(i); } return this; }
        public Regeln Kopie() { var r = new Regeln(); r.namen.AddRange(namen); r.zahlen.AddRange(zahlen); r.worte.AddRange(worte); return r; }
    }

    /// Laufzeitteil einer Fähigkeit: gerechnet aus Grunddaten, Rang und Prägung.
    [NoAutoStaticsCleanup]
    public partial class Faehigkeit
    {
        [NonSerialized] public int platz1, rang; [NonSerialized] public Regeln regeln; [NonSerialized] public Praegung gepraegt;
        /// Folge einer anderen Fähigkeit (Funke, Welle, Fläche). Löst selbst keine weiteren Folgen aus.
        [NonSerialized] public bool nebenbei; Faehigkeit neben, splitter, lache, echo; float lacheT;
        /// Platz in der Leiste, −1 = liegt nicht auf der Leiste
        public int platz => platz1 - 1;
        public float R(string regel) => regeln == null ? 0 : regeln[regel];
        public bool IstGrund => grund == 1 || (taste == 0 && string.IsNullOrEmpty(pfad));
        public Faehigkeit Kopie() { var k = (Faehigkeit)MemberwiseClone(); k.neben = k.splitter = k.lache = k.echo = null; k.farbeDa = false; return k; }
        [NonSerialized] bool farbeDa; [NonSerialized] Color farbe;
        /// Farbe der Wirkung: das Element, außer die Form verlangt etwas anderes (Blut ist rot, Gift ist grün).
        public Color Farbe { get { if (!farbeDa) { farbeDa = true; farbe = Eigenfarbe(stamm ?? form, element) is { } e ? e : form != null && form.StartsWith("blut") ? new Color(.95f, .16f, .20f) : form is "giftpfeil" or "giftdorn" or "pilze" or "samen" or "beet" ? new Color(.52f, .92f, .34f) : form is "russklinge" or "asche" or "russ" ? new Color(.55f, .40f, .72f) : form == "geist" ? new Color(.62f, .86f, 1f) : Daten.I.ElementFarbe(element); } return farbe; } }
        /// Form, aus der eine Folge entstanden ist. Hält Stoff und Farbe, wenn die Form selbst wechselt.
        [NonSerialized] public string stamm;
        static Color? Eigenfarbe(string form, string element) => Formstoff.Von(form, element) switch
        {
            Pracht.Stoff.Blut => new Color(.78f, .20f, .24f), Pracht.Stoff.Schwarzfeuer => new Color(.92f, .30f, .15f), Pracht.Stoff.Nebel => new Color(.55f, .80f, .95f), Pracht.Stoff.Laub => new Color(.55f, .85f, .32f), Pracht.Stoff.Gift => new Color(.34f, .58f, .16f), Pracht.Stoff.Erde when form is "salz" or "salzstrudel" => new Color(.86f, .84f, .74f), Pracht.Stoff.Erde when form == "wurm" => new Color(.70f, .56f, .38f), _ when form is "blaulampe" or "schwimmlicht" or "loslassen" or "heimweg" => new Color(.62f, .84f, 1f), _ when form is "luftholen" or "boe" or "meersturm" or "vollzeug" or "allehaende" => new Color(.36f, .74f, .68f), _ when form is "flaute" or "finte" or "leeressegel" or "glattesee" => new Color(.24f, .52f, .54f), _ when form == "quellstrahl" => new Color(.38f, .66f, .62f), _ => null
        };
        Faehigkeit Folge() { var k = Kopie(); k.nebenbei = true; k.regeln = null; k.grund = 0; k.taste = 1; k.heilung = k.schild = 0; return k; }
        /// Für Funken, Sprengungen, Wellen: gleiche Stärke, gleiche Farbe, keine Regeln.
        public Faehigkeit Neben => nebenbei ? this : neben ??= Folge();
        /// Kleine Geschosse, die aus einem Treffer entstehen.
        public Faehigkeit Splitter { get { if (splitter != null) return splitter; var k = Folge(); k.schaden *= .35f; k.reichweite = 8; k.tempo = 19; k.radius = .32f; k.durch = 0; k.anzahl = 1; k.art = "geschoss"; if (R("sucht") > 0) k.regeln = new Regeln().Plus("sucht"); if (R("gift") > 0) { k.regeln ??= new Regeln(); k.regeln.Plus("gift:" + (R("gift") * .4f).ToString(CultureInfo.InvariantCulture)); } return splitter = k; } }
        /// Fläche, die nach einem Einschlag liegen bleibt.
        public Faehigkeit Lache(float dauer) { if (lache != null && lacheT == dauer) return lache; var k = Folge(); k.art = "zone"; if (Formstoff.Von(form, element) != null) k.stamm = form; k.form = "lache"; k.schaden = Mathf.Clamp(schaden * .16f, .15f, .6f); k.takt = .5f; k.dauer = dauer; lacheT = dauer; return lache = k; }
        public Faehigkeit Echo(float mal) { if (echo != null) return echo; var k = Kopie(); k.schaden *= mal; k.waage = 0; k.regeln = (regeln ?? new Regeln()).Kopie().Ohne("echo").Ohne("opferung").Ohne("deckung").Ohne("glutnest").Ohne("ruft").Ohne("kommt").Ohne("winterschlaf"); return echo = k; }

        /// Fertig gerechnet: je Rang mehr Schaden, Heilung und Dauer, dazu die Prägung.
        public Faehigkeit Gerechnet(int r, Praegung p, int platz)
        {
            var k = Kopie(); int m = Mathf.Max(0, r - 1); k.rang = r; k.platz1 = platz + 1; k.gepraegt = p; k.regeln = new Regeln().Plus(regel); k.schaden *= 1 + .14f * m; k.heilung *= 1 + .08f * m; k.schild *= 1 + .08f * m; k.zahl *= 1 + .07f * m; if (art is "diener" or "gestalt") k.dauer *= 1 + .06f * m; k.abkling *= Mathf.Max(.6f, 1 - .04f * m);
            if (p != null) { k.regeln.Plus(p.regel); foreach (var w in p.werte ?? Array.Empty<Wert>()) k.Aendere(w.wert, w.zahl); }
            var el = k.regeln.Wort("wandel"); if (!string.IsNullOrEmpty(el)) k.element = el; if (k.R("gnade") > 0) k.regeln.Ohne("opferung"); if (k.R("bleibt") > 0) k.regeln.Ohne("folgt"); if (k.R("kreist") > 0) k.regeln.Ohne("kehrt"); return k;
        }
        void Aendere(string was, float z)
        {
            switch (was)
            {
                case "f_schaden": schaden *= 1 + z; break; case "f_radius": radius *= 1 + z; break; case "f_reichweite": reichweite *= 1 + z; break; case "f_abkling": abkling *= 1 + z; break; case "f_kosten": kosten *= 1 + z; break; case "f_dauer": dauer *= 1 + z; break; case "f_tempo": tempo *= 1 + z; break; case "f_takt": takt *= 1 + z; break;
                case "f_zahl": zahl *= 1 + z; break; case "f_heilung": heilung *= 1 + z; break; case "f_schild": schild *= 1 + z; break; case "f_waage": waage *= 1 + z; break; case "f_anzahl": anzahl = Mathf.Max(1, anzahl + Mathf.RoundToInt(z)); break; case "f_durch": durch += Mathf.RoundToInt(z); break; case "f_winkel": winkel = Mathf.Clamp(winkel + z, 10, 360); break; case "f_streuung": streuung = Mathf.Max(0, streuung + z); break;
            }
        }
    }
    public partial class KlasseD
    {
        [NonSerialized] Faehigkeit[] alle;
        /// Alte und neue Fähigkeiten zusammen
        public Faehigkeit[] Alle => alle ??= faehigkeiten.Concat(weitere ?? Array.Empty<Faehigkeit>()).ToArray();
        public Faehigkeit Koennen(string id) { foreach (var f in Alle) if (f.id == id) return f; return null; }
        public Gabe Gabe(string id) => gaben == null ? null : Array.Find(gaben, g => g.id == id);
        public Pfad Pfad(string id) => pfade == null ? null : Array.Find(pfade, p => p.id == id);
    }

    /// Können des Helden: Fähigkeiten lernen, prägen, auf die Leiste legen; Gaben; Pfade; Sterne.
    [NoAutoStaticsCleanup]
    public partial class Held
    {
        public const int Plaetze = 5; static readonly int[] Schwellen = { 0, 1, 4, 8, 14 }; const int PfadGabe = 12, PfadMeister = 20, Misch1 = 8, Misch2 = 14, GuterRang = 3;
        /// Punkte im Pfad, ab denen sich eine Reihe öffnet: Grund, Kern, Weg, Schutz, Letztes
        public static int Schwelle(int reihe) => Schwellen[Mathf.Clamp(reihe, 0, 4)];
        public List<Gelernt> koennen = new(); public string[] leiste; public int lehren; public List<string> geschenkt = new(); public List<Fortschritt> fortschritt = new();

        readonly Faehigkeit[] fertig = new Faehigkeit[Plaetze]; bool fertigDa; [NonSerialized] Dictionary<string, float> regeln; [NonSerialized] Werte zuletzt;
        /// Ändert sich bei jedem Lernen, Prägen und Umlegen. Wer etwas zwischenspeichert, vergleicht diese Zahl.
        [NonSerialized] public int Stand;
        void Frisch() { fertigDa = false; regeln = null; Stand++; }

        // ------------------------------------------------------------ Anfang und alte Spielstände
        /// Neuer Held oder Klasse gewechselt (Klassenwahl): nur der erste Grundangriff, sonst nichts.
        void Sicher()
        {
            if (leiste != null && leiste.Length == Plaetze && koennen.Count > 0 && Klasse.Koennen(leiste[0]) != null) return;
            koennen.Clear(); geschenkt.Clear(); leiste = new[] { "", "", "", "", "" }; var f = Klasse.faehigkeiten[0]; koennen.Add(new Gelernt { id = f.id, rang = 1 }); geschenkt.Add(f.id); leiste[0] = f.id; Frisch();
        }
        /// Alte Spielstände kennen kein Können. Sie bekommen ihre fünf Fähigkeiten auf Rang 1 geschenkt, alle Punkte sind frei.
        void NachladenKoennen()
        {
            koennen ??= new(); geschenkt ??= new(); fortschritt ??= new(); if (leiste == null || leiste.Length != Plaetze || koennen.Count == 0)
            {
                if (stufe <= 1 && besiegt == 0 && ep <= 0) { leiste = null; Sicher(); return; }
                koennen.Clear(); geschenkt.Clear(); leiste = new string[Plaetze]; for (int i = 0; i < Plaetze; i++) { var f = Klasse.faehigkeiten[i]; koennen.Add(new Gelernt { id = f.id, rang = 1 }); geschenkt.Add(f.id); leiste[i] = f.id; }
            }
            koennen.RemoveAll(g => Klasse.Koennen(g.id) == null && Klasse.Gabe(g.id) == null); for (int i = 0; i < Plaetze; i++) if (leiste[i] == null || (leiste[i] != "" && Gelernt(leiste[i]) == null)) leiste[i] = ""; sterne.RemoveAll(s => s < 0 || s >= Daten.I.sterne.Length); if (!sterne.Contains(0)) sterne.Insert(0, 0); Sicher(); Frisch();
        }

        // ------------------------------------------------------------ Abfragen
        Gelernt Gelernt(string id) { foreach (var g in koennen) if (g.id == id) return g; return null; }
        /// Freie Punkte. Geschenkte Ränge kosten nichts.
        public int KoennenPunkte => stufe + lehren - Ausgegeben;
        public int Ausgegeben { get { Sicher(); int n = -geschenkt.Count; foreach (var g in koennen) n += g.rang; return n; } }
        /// Gelernter Rang ohne Ausrüstung
        public int RangGelernt(string id) { Sicher(); return Gelernt(id)?.rang ?? 0; }
        /// Rang mit Ausrüstung. Was nicht gelernt ist, hebt auch die Ausrüstung nicht.
        public int RangVon(string id) { int r = RangGelernt(id); if (r == 0 || Klasse.Koennen(id) == null) return r; zuletzt ??= Rechne(); return r + Mathf.FloorToInt(zuletzt["rang:" + id] + zuletzt["rangAlle"] + .001f); }
        public int PraegungVon(string id) => Gelernt(id)?.praegung ?? 0;
        string PfadVon(string id) => Klasse.Koennen(id)?.pfad ?? Klasse.Gabe(id)?.pfad;
        /// Punkte in einem Pfad. Geschenkte Ränge zählen mit.
        public int PunkteIn(string pfad) { Sicher(); int n = 0; foreach (var g in koennen) if (PfadVon(g.id) == pfad) n += g.rang; return n; }
        public bool ReiheOffen(string pfad, int reihe) => PunkteIn(pfad) >= Schwelle(reihe);
        /// 0 nichts, 1 Pfadgabe, 2 Meisterschaft
        public int Pfadstufe(string pfad) { int n = PunkteIn(pfad); return n >= PfadMeister ? 2 : n >= PfadGabe ? 1 : 0; }
        int MischRoh(Mischpfad m) { int k = Mathf.Min(PunkteIn(m.a), PunkteIn(m.b)); return k >= Misch2 ? 2 : k >= Misch1 ? 1 : 0; }
        /// Der eine Mischpfad, der gilt: höchste Stufe, dann die meisten Punkte. Null, wenn keiner reicht.
        public Mischpfad Mischung { get { Mischpfad best = null; int wert = 0; foreach (var m in Klasse.mischpfade ?? Array.Empty<Mischpfad>()) { int s = MischRoh(m); if (s == 0) continue; int w = s * 1000 + PunkteIn(m.a) + PunkteIn(m.b); if (w > wert) { wert = w; best = m; } } return best; } }
        public int Mischstufe(string mischId) { var m = Mischung; return m != null && m.id == mischId ? MischRoh(m) : 0; }
        /// Titel des Helden: Mischpfad, sonst der stärkste Pfad, sonst die Klasse
        public string Pfadtitel { get { var m = Mischung; if (m != null) return m.name; Pfad best = null; int n = 3; foreach (var p in Klasse.pfade ?? Array.Empty<Pfad>()) { int q = PunkteIn(p.id); if (q > n) { n = q; best = p; } } return best?.name ?? Klasse.name; } }

        // ------------------------------------------------------------ Bewährung und Übung
        /// Eine Tat ist vollbracht: die Fähigkeit lässt sich jetzt lernen. Übergibt die Kennung der Fähigkeit.
        public event Action<string> Vollbracht;
        /// Genug geübt: Prägung nr (1–3) ist frei.
        public event Action<string, int> Geuebt;
        public bool Zuhoerer => Vollbracht != null;
        Fortschritt Stand_(string id, bool neu = false) { foreach (var f in fortschritt) if (f.id == id) return f; if (!neu) return null; var n = new Fortschritt { id = id }; fortschritt.Add(n); return n; }
        static bool HatTat(Faehigkeit f) => f?.tat != null && !string.IsNullOrEmpty(f.tat.art);
        static bool Fertig(Tat t, Fortschritt s) => s != null && s.stand >= t.zahl && s.dazu >= t.dazuZahl;
        /// Wahr auch für alles, was keine Tat braucht, geschenkt oder schon gelernt ist.
        public bool TatVollbracht(string id) { var f = Klasse.Koennen(id); return !HatTat(f) || geschenkt.Contains(id) || Gelernt(id) != null || Fertig(f.tat, Stand_(id)); }
        public int TatZiel(string id) { var f = Klasse.Koennen(id); return HatTat(f) ? f.tat.zahl : 0; }
        public int TatStand(string id) => TatVollbracht(id) ? TatZiel(id) : Mathf.Min(Stand_(id)?.stand ?? 0, TatZiel(id));
        /// Zählt die Tat gerade? Grund und Kern immer, spätere Reihen, sobald ihre Reihe offen ist.
        public bool TatOffen(string id) { var f = Klasse.Koennen(id); return HatTat(f) && !TatVollbracht(id) && (f.reihe <= 1 || ReiheOffen(f.pfad, f.reihe)); }
        /// Stand in Worten: "43 / 80, Endgegner 0 / 1"
        public string TatText(string id)
        {
            var f = Klasse.Koennen(id); if (!HatTat(f)) return ""; if (TatVollbracht(id)) return "Vollbracht"; var t = f.tat; var s = Stand_(id); string e = t.art is "heile" or "einsteck" ? " %" : "", z = $"{Mathf.Min(s?.stand ?? 0, t.zahl)} / {t.zahl}{e}"; return t.dazuZahl > 0 ? z + $", Endgegner {Mathf.Min(s?.dazu ?? 0, t.dazuZahl)} / {t.dazuZahl}" : z;
        }
        [NonSerialized] List<Faehigkeit> offen; [NonSerialized] int offenStand = -1;
        /// Alles, was noch zu vollbringen ist, auch in Reihen, die noch zu sind. Nicht verändern.
        public List<Faehigkeit> Bewaehrungen { get { if (offen == null || offenStand != Stand) { offenStand = Stand; offen ??= new(); offen.Clear(); foreach (var f in Klasse.Alle) if (!TatVollbracht(f.id)) offen.Add(f); } return offen; } }
        /// Zählt weiter. best: nur der beste Versuch gilt. dazu: der zweite Teil der Tat.
        public void TatZaehle(Faehigkeit f, int n, bool best = false, bool dazu = false)
        {
            if (n <= 0 || TatVollbracht(f.id)) return; var s = Stand_(f.id, true); if (dazu) s.dazu += n; else s.stand = best ? Mathf.Max(s.stand, n) : s.stand + n; if (!Fertig(f.tat, s)) return; Stand++; Vollbracht?.Invoke(f.id);
        }
        /// Für Klassenquests und Meister: die Tat gilt als vollbracht.
        public void Vollbringe(string id) { var f = Klasse.Koennen(id); if (f == null || TatVollbracht(id)) return; var s = Stand_(id, true); s.dazu = Mathf.Max(s.dazu, f.tat.dazuZahl); s.stand = Mathf.Max(s.stand, f.tat.zahl); Stand++; Vollbracht?.Invoke(id); }

        /// Wirksame Einsätze einer Fähigkeit
        public int Uebung(string id) => Stand_(id)?.uebung ?? 0;
        public int UebungZiel(string id, int praegung) { var p = Klasse.Koennen(id)?.praegungen; return p == null || praegung < 1 || praegung > p.Length ? 0 : p[praegung - 1].uebung; }
        public bool PraegungFrei(string id, int nr) { int z = UebungZiel(id, nr); return z > 0 && Gelernt(id) != null && Uebung(id) >= z; }
        public void Uebe(string id) { if (Gelernt(id) == null) return; var s = Stand_(id, true); if (s.uebung >= 99999) return; s.uebung++; for (int nr = 1; nr <= 3; nr++) if (UebungZiel(id, nr) == s.uebung) { Stand++; Geuebt?.Invoke(id, nr); } }

        // ------------------------------------------------------------ Lernen
        bool ohneTaten;
        /// Punkt frei, Reihe offen, Vorgänger gelernt, Tat vollbracht
        public bool Lernbar(string id) => KoennenPunkte > 0 && Offen(id);
        /// Alles außer dem Punkt
        bool Offen(string id)
        {
            var f = Klasse.Koennen(id); var g = f == null ? Klasse.Gabe(id) : null; if (f == null && g == null) return false; var voraus = f != null ? f.voraus : g.voraus; if (RangGelernt(id) >= (f != null ? f.hoechst : g.hoechst) || !ReiheOffen(f != null ? f.pfad : g.pfad, f != null ? f.reihe : g.reihe)) return false; if (f != null && !ohneTaten && !TatVollbracht(id)) return false;
            if (voraus != null && RangGelernt(id) == 0) foreach (var v in voraus) if (RangGelernt(v) == 0) return false; return true;
        }

        // ------------------------------------------------------------ Ändern
        /// Ein Punkt in eine Fähigkeit oder Gabe. Neue Fähigkeiten legen sich von selbst auf einen leeren Platz.
        public bool Lerne(string id)
        {
            if (!Lernbar(id)) return false; var g = Gelernt(id); if (g != null) g.rang++; else { koennen.Add(new Gelernt { id = id, rang = 1 }); var f = Klasse.Koennen(id); if (f != null && f.grund == 0) for (int i = 1; i < Plaetze; i++) if (string.IsNullOrEmpty(leiste[i])) { leiste[i] = id; break; } }
            Frisch(); return true;
        }
        /// nr 1–3, 0 = keine. Nur was durch Übung frei ist.
        public bool Praege(string id, int nr)
        {
            var g = Gelernt(id); var f = Klasse.Koennen(id); if (g == null || f == null || nr < 0 || nr > (f.praegungen?.Length ?? 0)) return false; if (nr > 0 && !PraegungFrei(id, nr)) return false; g.praegung = nr; Frisch(); return true;
        }
        /// Auf Platz 0 nur Grundangriffe. Liegt die Fähigkeit schon woanders, tauschen beide. Leere Kennung räumt einen Platz (nicht Platz 0).
        public bool Lege(string id, int platz)
        {
            Sicher(); if (platz < 0 || platz >= Plaetze) return false; if (string.IsNullOrEmpty(id)) { if (platz == 0) return false; leiste[platz] = ""; Frisch(); return true; }
            var f = Klasse.Koennen(id); if (f == null || RangGelernt(id) == 0 || (platz == 0 && f.grund == 0)) return false; int alt = Array.IndexOf(leiste, id); if (alt == platz) return true; var da = leiste[platz]; if (alt == 0 && (string.IsNullOrEmpty(da) || Klasse.Koennen(da)?.grund != 1)) return false;
            leiste[platz] = id; if (alt >= 0) leiste[alt] = da ?? ""; Frisch(); return true;
        }
        public int Vergesskosten => 20 * stufe;
        /// Alles verlernen, gegen Glut. Geschenktes bleibt auf Rang 1.
        public bool Vergessen()
        {
            Sicher(); if (glut < Vergesskosten || Ausgegeben <= 0) return false; glut -= Vergesskosten; koennen.RemoveAll(g => !geschenkt.Contains(g.id)); foreach (var g in koennen) { g.rang = 1; g.praegung = 0; } for (int i = 0; i < Plaetze; i++) if (Gelernt(leiste[i]) == null) leiste[i] = "";
            if (leiste[0] == "") leiste[0] = koennen.First(g => Klasse.Koennen(g.id)?.grund == 1).id; foreach (var g in koennen) if (Klasse.Koennen(g.id)?.grund == 0 && Array.IndexOf(leiste, g.id) < 0) for (int i = 1; i < Plaetze; i++) if (leiste[i] == "") { leiste[i] = g.id; break; } Frisch(); return true;
        }

        // ------------------------------------------------------------ Rechnen
        /// Die wirksame Fähigkeit auf einem Platz (0 = links), schon mit Rang, Prägung und Ausrüstung gerechnet. Kann null sein.
        public Faehigkeit Auf(int platz)
        {
            if (platz < 0 || platz >= Plaetze) return null; Sicher();
            if (!fertigDa) { for (int i = 0; i < Plaetze; i++) { var f = string.IsNullOrEmpty(leiste[i]) ? null : Klasse.Koennen(leiste[i]); int r = f == null ? 0 : RangVon(f.id), p = r == 0 ? 0 : PraegungVon(f.id); fertig[i] = r == 0 ? null : f.Gerechnet(r, p > 0 && p <= f.praegungen.Length ? f.praegungen[p - 1] : null, i); } fertigDa = true; }
            return fertig[platz];
        }
        /// Nimmt eine Fähigkeit aus den Grunddaten entgegen und gibt die gerechnete zurück, wenn sie auf der Leiste liegt.
        public Faehigkeit Wirksam(Faehigkeit f) { if (f == null || f.rang > 0) return f; Sicher(); int i = Array.IndexOf(leiste, f.id); return i >= 0 ? Auf(i) ?? f : f.regeln != null ? f : f.Gerechnet(1, null, -1); }
        /// Zählt Endsterne, Gaben, Pfade und Prägungen auf der Leiste mit einer Regel zusammen. 0 = gilt nicht.
        public float Regel(string regel) { if (regeln == null) Sammle(); return regeln.TryGetValue(regel, out var z) ? z : 0; }
        void Sammle()
        {
            Sicher(); regeln = new(); void Nimm(string text, float mal = 1) { if (string.IsNullOrEmpty(text)) return; foreach (var s in text.Split(' ', StringSplitOptions.RemoveEmptyEntries)) { int d = s.IndexOf(':'); var n = d < 0 ? s : s.Substring(0, d); if (d < 0 || !float.TryParse(s.Substring(d + 1), NumberStyles.Float, CultureInfo.InvariantCulture, out float z)) z = 1; regeln[n] = regeln.GetValueOrDefault(n) + z * mal; } }
            foreach (var i in sterne) Nimm(Daten.I.sterne[i].regel); foreach (var g in koennen) { var ga = Klasse.Gabe(g.id); if (ga != null) Nimm(ga.regel, g.rang); }
            foreach (var p in Klasse.pfade ?? Array.Empty<Pfad>()) { int s = Pfadstufe(p.id); if (s >= 1) Nimm(p.gabe.regel); if (s >= 2) Nimm(p.meister.regel); } var m = Mischung; if (m != null) Nimm(MischRoh(m) == 2 ? m.stufe2.regel : m.stufe1.regel);
            // Prägungen stehen unter eigenem Vorsatz, damit "gift" einer Nadel nicht alles Gift stärkt
            for (int i = 0; i < Plaetze; i++) { var f = string.IsNullOrEmpty(leiste[i]) ? null : Klasse.Koennen(leiste[i]); int p = f == null ? 0 : PraegungVon(f.id); if (p > 0 && p <= f.praegungen.Length) foreach (var s in (f.praegungen[p - 1].regel ?? "").Split(' ', StringSplitOptions.RemoveEmptyEntries)) Nimm("p_" + s); }
        }
        void RechneKoennen(Werte w)
        {
            zuletzt = w; Frisch(); Sicher(); foreach (var i in sterne) w.Plus(Daten.I.sterne[i].werte); foreach (var g in koennen) { var ga = Klasse.Gabe(g.id); if (ga != null) foreach (var x in ga.werte) w[x.wert] += x.zahl * g.rang; }
            foreach (var p in Klasse.pfade ?? Array.Empty<Pfad>()) { int s = Pfadstufe(p.id); if (s >= 1) w.Plus(p.gabe.werte); if (s >= 2) w.Plus(p.meister.werte); } var m = Mischung; if (m != null) w.Plus((MischRoh(m) == 2 ? m.stufe2 : m.stufe1).werte);
        }

        // ------------------------------------------------------------ Texte
        static readonly CultureInfo Deu = new("de-DE"); static string Z(float z, string f = "0.#") => z.ToString(f, Deu).Replace("-", "−"); static string P(float z) => Z(z * 100, "0") + " %";
        /// Text mit den Zahlen eines Rangs. Grunddaten werden gerechnet, eine schon gerechnete Fähigkeit bleibt, wie sie ist.
        public static string Beschreibe(Faehigkeit f, int rang)
        {
            if (f == null) return ""; if (f.rang == 0) f = f.Gerechnet(Mathf.Max(1, rang), null, -1); var s = new StringBuilder(f.text); void Zeile(string t) => s.Append('\n').Append(t); s.Append('\n');
            bool trifft = f.art is not ("segen" or "unsichtbar") && f.schaden > 0; if (trifft) Zeile($"{(f.art == "gestalt" ? "Jeder Schlag " : "")}{P(f.schaden)} deines Grundschadens{(f.art is "wirbel" or "strahl" or "zone" or "aura" ? $", alle {Z(f.takt, "0.##")} s" : "")}");
            switch (f.art)
            {
                case "geschoss": case "wurf": if (f.anzahl > 1) Zeile($"{f.anzahl} Geschosse"); if (f.durch is > 0 and < 50) Zeile($"Durchbohrt {f.durch} Feinde"); break; case "kette": Zeile($"Bis zu {f.anzahl} Feinde"); break; case "regen": if (f.anzahl > 1) Zeile($"{f.anzahl} Einschläge"); break; case "diener": Zeile(f.anzahl > 1 ? $"{f.anzahl} Diener, {Z(f.dauer)} s" : $"Bleibt {Z(f.dauer)} s"); break; case "falle": Zeile(f.anzahl > 1 ? $"{f.anzahl} Fallen, {Z(f.dauer)} s bereit" : $"{Z(f.dauer)} s bereit"); break;
                case "gestalt": Zeile($"Hält {Z(f.dauer)} s, noch einmal gerufen kehrst du zurück"); if (f.R("fell") > 0) Zeile($"{P(f.R("fell"))} weniger Schaden"); if (f.R("schritt") != 0) Zeile($"{(f.R("schritt") > 0 ? "+" : "")}{P(f.R("schritt"))} Laufen"); if (f.R("rudel") > 0 && f.R("alleingang") <= 0) Zeile($"{Z(f.R("rudel"))} Wölfe laufen mit"); break;
                case "zone": case "segen": case "aura": case "unsichtbar": case "wand": case "fluch": case "strahl": case "wirbel": case "trugbild": if (f.dauer > 0) Zeile($"Hält {Z(f.dauer)} s"); break;
            }
            if (f.wert != "") { var a = Array.Find(Daten.I.werte, x => x.id == f.wert); if (a != null) Zeile($"+{(a.prozent ? P(f.zahl) : Z(f.zahl))} {a.name}{(f.art == "ruf" ? " je Feind" : "")}"); } if (f.schild > 0) Zeile($"Schild: {P(f.schild)} deines Lebens"); if (f.heilung > 0) Zeile($"Heilt {Z(f.heilung * 100)} % deines Lebens{(f.art == "zone" ? $" alle {Z(f.takt)} s" : f.art == "nova" ? " je Getroffenem" : "")}");
            if (f.kosten > 0) Zeile($"Kraft {Z(f.kosten, "0")}"); if (f.abkling > 0) Zeile($"Abklingzeit {Z(f.abkling)} s"); if (f.waage != 0) Zeile($"Waage {(f.waage > 0 ? "+" : "−")}{Z(Mathf.Abs(f.waage), "0")} zum {(f.waage > 0 ? "Licht" : "Dunkel")}"); if (f.gepraegt != null) Zeile($"Prägung: {f.gepraegt.name}. {f.gepraegt.text}"); return s.ToString();
        }

        // ------------------------------------------------------------ Sterne
        public bool SternWaehlbar(int id) => Punkte > 0 && !sterne.Contains(id) && Daten.I.sterne[id].nachbarn.Any(sterne.Contains);
        public bool Nimm(int id) { if (!SternWaehlbar(id)) return false; sterne.Add(id); Frisch(); return true; }
        public void SterneLoesen() { sterne.Clear(); sterne.Add(0); Frisch(); }

        // ------------------------------------------------------------ Von selbst verteilen (Prüfspieler, Vorschlag für neue Spieler)
        /// Gibt alle freien Punkte und Sterne aus, prägt und belegt die Leiste.
        /// art: "" = der Pfad mit den meisten Punkten, sonst "rein:wall", "misch:wall+furt" oder eine Zahl als Saat (gerade = rein, ungerade = gemischt).
        /// ohneTaten: für Prüfspieler. Bewährungen und Übung gelten als erledigt.
        public void Verteile(string art = "", bool ohneTaten = false)
        {
            Sicher(); this.ohneTaten = ohneTaten; var pf = Klasse.pfade.Select(p => p.id).ToArray(); string a, b = null; int saat = 0; art ??= "";
            if (art.StartsWith("rein:")) a = art.Substring(5); else if (art.StartsWith("misch:")) { var t = art.Substring(6).Split('+'); a = t[0]; b = t.Length > 1 ? t[1] : null; }
            else if (int.TryParse(art, out saat)) { saat = Mathf.Abs(saat); a = pf[saat / 2 % pf.Length]; if (saat % 2 == 1) b = pf[(saat / 2 + 1 + saat / 2 / pf.Length % (pf.Length - 1)) % pf.Length]; } else a = pf.OrderByDescending(PunkteIn).First();
            if (Array.IndexOf(pf, a) < 0) a = pf[0]; if (b == a || Array.IndexOf(pf, b) < 0) b = null;
            for (int wache = 0; KoennenPunkte > 0 && wache < 200; wache++) { string pfad = b == null ? a : PunkteIn(a) <= PunkteIn(b) ? a : b; if (Fuellt(pfad)) continue; if (!Punkt(pfad) && !(b != null && Punkt(pfad == a ? b : a)) && !pf.OrderByDescending(PunkteIn).Any(Punkt)) break; }
            foreach (var g in koennen) { var f = Klasse.Koennen(g.id); if (f != null && g.praegung == 0 && f.praegungen.Length > 0) { if (ohneTaten) { var s = Stand_(g.id, true); s.stand = Mathf.Max(s.stand, TatZiel(g.id)); s.dazu = Mathf.Max(s.dazu, f.tat?.dazuZahl ?? 0); s.uebung = Mathf.Max(s.uebung, UebungZiel(g.id, f.praegungen.Length)); } int nr = 1 + (saat + f.id.Length) % f.praegungen.Length; while (nr > 0 && !PraegungFrei(g.id, nr)) nr--; g.praegung = nr; } }
            this.ohneTaten = false;
            Belege(a, b); while (Punkte > 0) { var s = NaechsterStern(Klasse.Pfad(a)?.element ?? Klasse.element); if (s < 0 || !Nimm(s)) break; } Frisch();
        }
        /// Ist die Leiste noch nicht voll und im Pfad gerade nichts Neues zu lernen, kommt etwas Einfaches aus einem anderen Pfad dazu.
        bool Fuellt(string pfad)
        {
            int n = 0; foreach (var f in Klasse.Alle) if (RangGelernt(f.id) > 0) n++; else if (f.pfad == pfad && Offen(f.id)) return false; if (n >= Mathf.Min(Plaetze, 1 + Ausgegeben / 3)) return false;
            foreach (int grund in new[] { 0, 1 }) foreach (var f in Klasse.Alle) if (f.reihe <= 1 && f.grund == grund && RangGelernt(f.id) == 0 && Offen(f.id)) return Lerne(f.id); return false;
        }
        /// Ein Punkt im Pfad: erst Neues, dann Fähigkeiten auf Rang 3, dann Gaben, dann der Rest.
        bool Punkt(string pfad)
        {
            string best = null; float wert = -1; foreach (var f in Klasse.Alle) if (f.pfad == pfad && Offen(f.id)) { int r = RangGelernt(f.id); float w = r == 0 ? 100 + f.reihe : r < GuterRang ? 60 + f.reihe : 30 + f.reihe; if (w > wert) { wert = w; best = f.id; } }
            foreach (var g in Klasse.gaben) if (g.pfad == pfad && Offen(g.id)) { float w = 45 - RangGelernt(g.id) + g.reihe; if (w > wert) { wert = w; best = g.id; } } return best != null && Lerne(best);
        }
        void Belege(string a, string b)
        {
            var al = koennen.Select(g => Klasse.Koennen(g.id)).Where(f => f != null).OrderBy(f => f.pfad == a ? 0 : f.pfad == b ? 1 : 2).ThenByDescending(f => RangGelernt(f.id)).ToList(); var grund = al.FirstOrDefault(f => f.grund == 1 && f.pfad == a) ?? al.FirstOrDefault(f => f.grund == 1 && f.pfad == b) ?? al.First(f => f.grund == 1);
            for (int i = 0; i < Plaetze; i++) leiste[i] = ""; leiste[0] = grund.id; int n = 1; foreach (var f in al.Where(f => f.grund == 0).Concat(al.Where(f => f.grund == 1 && f != grund))) if (n < Plaetze) leiste[n++] = f.id; Frisch();
        }
        /// Kürzester Weg zum nächsten noch dunklen großen Stern des Elements
        int NaechsterStern(string element)
        {
            var d = Daten.I.sterne; var vor = new Dictionary<int, int>(); var q = new Queue<int>(); foreach (var s in sterne) { vor[s] = -1; q.Enqueue(s); } int ersatz = -1;
            while (q.Count > 0) { int s = q.Dequeue(); if (!sterne.Contains(s)) { int e = s; while (!sterne.Contains(vor[e])) e = vor[e]; if (ersatz < 0) ersatz = e; if (d[s].gross && d[s].element == element) return e; } foreach (int n in d[s].nachbarn) if (!vor.ContainsKey(n)) { vor[n] = s; q.Enqueue(n); } } return ersatz;
        }
    }
}
