using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    [Serializable] public partial class Seltenheit { public string name, farbe; public int zusaetze, gewicht; }
    [Serializable] public partial class Grundstueck { public string id, platz, name, aussehen; public int ab; public Wert[] werte; }
    [Serializable] public partial class Zusatz { public string id, wert, name, plaetze; public float von, bis, wachstum; public bool hinten; public int gewicht; public bool Auf(string platz) => plaetze == "" || Array.IndexOf(plaetze.Split(','), platz) >= 0; }
    [Serializable] public partial class Ueberliefert { public string id, name, platz, aussehen, text, gebiet, macht; public Wert[] werte; }
    [Serializable] public class Zusatzstufe { public int ab, mitte; }
    /// Was eine Klasse trägt. Neue Klassen stehen nur in den Daten.
    [Serializable] public class Klassenkleid { public string klasse, form, haupt, art; }

    /// Ein gewürfelter Zusatz. wert ist die Kennung des Wertes (auch rang:<id>), id die des Zusatzes in den Daten. fest = lässt sich nicht mehr neu würfeln.
    [Serializable] public class Zusatzwert { public string id, wert; public float zahl; public int stufe; public bool fest; }
    [Serializable] public class Macht
    {
        public string id, name, text, platz, klasse, regel, braucht; public float von, bis; public bool frei;
        public bool Auf(string p) => Array.IndexOf(platz.Split(','), p) >= 0;
        public string Text(float z) => text.Replace("{p}", Daten.Zahl(z * 100) + " %").Replace("{z}", Daten.Zahl(z));
    }
    [Serializable] public class Satz { public string id, name, haus, text; public Satzstufe[] stufen; public Satzteil[] teile; }
    [Serializable] public class Satzteil { public string id, platz, name; }
    [Serializable] public class Satzstufe { public int teile; public string text, regel; public Wert[] werte; }
    [Serializable] public class Stein { public string id, name, element; public int guete; public Wert[] waffe, ruestung, schmuck; public Wert[] Auf(string platz) => platz == "Waffe" ? waffe : platz is "Amulett" or "Ring" ? schmuck : ruestung; }
    [Serializable] public class Steinvorrat { public string id; public int zahl; }
    [Serializable] public class Machtfund { public string id; public float zahl; }

    /// Eine Anzeigezeile eines Stücks. art: grund, vorn, hinten, macht, satz, stein, inschrift. nr: Nummer des Zusatzes oder der Fassung, sonst −1. aktiv: gilt gerade (bei Sätzen).
    public struct Zeile { public string art, text; public int nr; public bool aktiv; public Color farbe; }

    [Serializable] public partial class Stueck
    {
        public string platz, name, text; public int stufe, seltenheit, haertung; public List<Wert> werte = new();
        /// grund = Kennung des Grundstücks oder Überlieferten, aussehen = Form (docs/17)
        public string grund = "", aussehen = "", macht = "", satz = ""; public float machtZahl; public int fassungen, neuwuerfe; public bool neu, gesperrt, zweit;
        public List<Zusatzwert> zusaetze = new(); public List<string> steine = new();

        public const int MaxHaertung = 5;
        public Color Farbe => platz == "Stein" ? Daten.I.ElementFarbe(Daten.I.SteinVon(grund)?.element) : Daten.Farbe(Daten.I.seltenheiten[seltenheit].farbe);
        public int Pracht => Mathf.Clamp(seltenheit + 1, 1, 4);
        /// Pfad unter Resources/Symbole
        public string Symbol => platz == "Stein" ? "Steine/" + grund : seltenheit == 3 && !string.IsNullOrEmpty(grund) ? "Stuecke/u_" + grund : SymbolForm;
        /// Ersatz, solange ein überliefertes Stück kein eigenes Bild hat
        public string SymbolForm => $"Stuecke/{Daten.Kurz(platz)}_{aussehen}_{Pracht}";
        public float Hart => 1 + haertung * .08f;
        public Macht Kraft => string.IsNullOrEmpty(macht) ? null : Daten.I.MachtVon(macht);

        /// Leuchtfarbe: das stärkste Element aus Zusätzen, Steinen und Grundwerten, sonst die Farbe der Seltenheit.
        public Color Schein
        {
            get
            {
                string el = null; float best = 0; void P(string k, float z) { if (z > best && Array.Exists(Daten.I.elemente, e => e.id == k)) { best = z; el = k; } }
                foreach (var x in werte) P(x.wert, x.zahl); foreach (var x in zusaetze) P(x.wert, x.zahl); foreach (var s in steine) { var st = Daten.I.SteinVon(s); if (st != null) P(st.element, st.guete * .05f); }
                return el != null ? Daten.I.ElementFarbe(el) : Farbe;
            }
        }

        // ------------------------------------------------------------ Kosten in Glut
        public int Glutwert => Mathf.RoundToInt((3 + stufe * 2) * (1 + Mathf.Min(seltenheit, 3) * 1.8f));
        float Arbeit => (10 + stufe * 4) * (1 + Mathf.Min(seltenheit, 3) * .4f);
        public int Haertekosten => Mathf.RoundToInt(Arbeit * Mathf.Pow(1.6f, haertung));
        public int Neuwurfkosten => Mathf.RoundToInt(Arbeit * 1.2f * Mathf.Pow(1.35f, neuwuerfe));
        public int Fassenkosten => Mathf.RoundToInt(Arbeit * 2 * Mathf.Pow(2.2f, fassungen));
        public int SteinEinkosten => 0;
        public int SteineRauskosten => steine.Count * (5 + stufe);
        public int MachtLoesenkosten => Mathf.RoundToInt(Arbeit);
        public int MachtAufkosten => Mathf.RoundToInt(Arbeit * 2.5f);

        public int MaxFassungen => platz switch { "Rüstung" => 3, "Waffe" => 2, "Amulett" => 2, _ => 1 };
        public int Freie => fassungen - steine.Count;

        /// Alle Werte des Stücks zusammen: Grund und Zusätze gehärtet, Steine wie sie sind.
        public void Zaehle(Werte w)
        {
            foreach (var x in werte) w[x.wert] += x.zahl * Hart; foreach (var z in zusaetze) w[z.wert] += Wirkt(z);
            foreach (var s in steine) { var st = Daten.I.SteinVon(s); if (st != null) w.Plus(st.Auf(platz)); }
        }
        /// Ränge härten nicht mit, sie bleiben ganze Zahlen.
        public float Wirkt(Zusatzwert z) => z.wert.StartsWith("rang") ? z.zahl : z.zahl * Hart;

        /// Alle Anzeigezeilen in der Reihenfolge, in der man sie liest.
        public List<Zeile> Zeilen()
        {
            var d = Daten.I; var l = new List<Zeile>(); var c = Color.white; void Z(string art, string t, Color f, int nr = -1, bool aktiv = true) => l.Add(new Zeile { art = art, text = t, farbe = f, nr = nr, aktiv = aktiv });
            if (platz == "Stein") { var st = d.SteinVon(grund); if (st == null) return l; Z("stein", "Waffe: " + d.Text(st.waffe).Replace("\n", ", "), c); Z("stein", "Rüstung: " + d.Text(st.ruestung).Replace("\n", ", "), c); Z("stein", "Schmuck: " + d.Text(st.schmuck).Replace("\n", ", "), c); return l; }
            foreach (var x in werte) Z("grund", d.Text(new Wert { wert = x.wert, zahl = x.zahl * Hart }), c);
            for (int vh = 0; vh < 2; vh++) for (int i = 0; i < zusaetze.Count; i++) { var z = zusaetze[i]; bool h = d.ZusatzVon(z.id)?.hinten ?? false; if (h == (vh == 1)) Z(h ? "hinten" : "vorn", d.Text(new Wert { wert = z.wert, zahl = Wirkt(z) }), c, i); }
            var m = Kraft; if (m != null) Z("macht", m.name + ": " + m.Text(machtZahl), d.Farbig(3));
            for (int i = 0; i < fassungen; i++) { var st = i < steine.Count ? d.SteinVon(steine[i]) : null; if (st != null) Z("stein", st.name + ": " + d.Text(st.Auf(platz)).Replace("\n", ", "), d.ElementFarbe(st.element), i); else Z("stein", "Leere Fassung", new Color(.55f, .55f, .6f), i, false); }
            var sa = d.SatzVon(satz); if (sa != null)
            {
                var h = Spiel.I ? Spiel.I.held : null; int n = h?.Teile(satz) ?? 0; bool eigen = h != null && h.haus == sa.haus; var gruen = d.Farbig(4); Z("satz", $"{sa.name} · {d.HausVon(sa.haus).name} ({n}/{sa.teile.Length})", gruen);
                foreach (var t in sa.teile) Z("satz", "  " + t.name, gruen, -1, h != null && h.an.Exists(x => x.satz == satz && x.platz == t.platz));
                foreach (var s in sa.stufen) Z("satz", $"{s.teile} Teile: " + (s.werte.Length > 0 ? d.Text(s.werte).Replace("\n", ", ") : s.text + (eigen ? " Es ist dein Haus: um die Hälfte stärker." : "")), gruen, -1, n >= s.teile);
            }
            if (!string.IsNullOrEmpty(text)) Z("inschrift", text, new Color(.72f, .68f, .6f)); return l;
        }
    }

    public partial class Daten
    {
        public Macht[] maechte; public Satz[] saetze; public Stein[] steine; public Zusatzstufe[] stufen; public Klassenkleid[] kleid;
        /// Platz ohne Umlaute für Dateinamen
        public static string Kurz(string p) => p.ToLowerInvariant().Replace("ü", "ue").Replace("ö", "oe").Replace("ä", "ae");
        public static string Zahl(float z) => z.ToString("0.#", De);
        public Macht MachtVon(string id) => Array.Find(maechte, m => m.id == id); public Stein SteinVon(string id) => Array.Find(steine, s => s.id == id); public Zusatz ZusatzVon(string id) => Array.Find(zusaetze, z => z.id == id);
        public Satz SatzVon(string id) => string.IsNullOrEmpty(id) ? null : Array.Find(saetze, s => s.id == id); public Color Farbig(int seltenheit) => Farbe(seltenheiten[seltenheit].farbe);
        public Klassenkleid KleidVon(string klasse) => Array.Find(kleid, k => k.klasse == klasse) ?? kleid[0];
        /// Höchste Zusatzstufe (0..4) für eine Gegenstandsstufe
        public int Hoechste(int stufe) { int n = 0; for (int i = 0; i < stufen.Length; i++) if (stufe >= stufen[i].ab) n = i; return n; }
    }

    /// Ausrüstung des Helden: anlegen, rechnen, schmieden.
    public partial class Held
    {
        public List<Steinvorrat> steine = new(); public List<Machtfund> maechte = new();
        [NonSerialized] Dictionary<string, float> kraefte;

        public static bool IstRing(string platz) => platz is "Ring" or "Ring 2";
        static string Art(string platz) => IstRing(platz) ? "Ring" : platz;
        /// Das getragene Stück. "Ring" und "Ring 2" sind zwei Plätze, das Stück selbst hat immer platz = "Ring".
        public Stueck An(string platz) => an.Find(s => s.platz == Art(platz) && s.zweit == (platz == "Ring 2"));
        /// Wohin ein Stück käme: bei Ringen auf den freien Finger, sonst auf den mit dem schwächeren Ring.
        public string PlatzFuer(Stueck s, string wunsch = null)
        {
            if (!IstRing(s.platz)) return s.platz; if (IstRing(wunsch)) return wunsch; var a = An("Ring"); var b = An("Ring 2"); if (a == null) return "Ring"; if (b == null) return "Ring 2"; return Guete(b) < Guete(a) ? "Ring 2" : "Ring";
        }
        static float Guete(Stueck s) => s.stufe * (1 + s.seltenheit * .25f) + s.haertung * 2 + (s.seltenheit == 3 ? 6 : 0);
        public int Teile(string satz) { if (string.IsNullOrEmpty(satz)) return 0; int maske = 0, n = 0; var sa = Daten.I.SatzVon(satz); if (sa == null) return 0; foreach (var s in an) if (s.satz == satz) maske |= 1 << Array.FindIndex(sa.teile, t => t.platz == s.platz); for (; maske != 0; maske &= maske - 1) n++; return n; }

        // ------------------------------------------------------------ Klasse: alles aus den Daten
        public string Haupt => string.IsNullOrEmpty(Klasse.haupt) ? Daten.I.KleidVon(klasse).haupt : Klasse.haupt;
        public string Waffenform => Daten.I.KleidVon(klasse).form;
        public string Ruestungsart => Daten.I.KleidVon(klasse).art;
        public IEnumerable<Faehigkeit> KlassenKoennen => Klasse.weitere == null ? Klasse.faehigkeiten : Klasse.faehigkeiten.Concat(Klasse.weitere);
        /// Kann die Klasse etwas mit einer Fähigkeitsart oder einem Element anfangen? Leer = immer.
        public bool Nutzt(string was) => string.IsNullOrEmpty(was) || KlassenKoennen.Any(f => f.art == was || f.element == was);

        // ------------------------------------------------------------ Rechnen
        public Werte Rechne()
        {
            var w = new Werte(); kraefte = null;
            w.Plus(Klasse.werte); w.Plus(Haus.werte);
            w["leben"] += (stufe - 1) * 13; w["kraft"] += (stufe - 1) * 3; w["ruestung"] += (stufe - 1) * 1.5f;
            w["regen"] += 1.2f + stufe * .15f; w["kraftRegen"] += 2.2f + stufe * .04f; w["krit"] += .05f; w["kritSchaden"] += .5f;
            foreach (var s in an) s.Zaehle(w);
            foreach (var sa in Daten.I.saetze) { int n = Teile(sa.id); if (n >= 2) foreach (var st in sa.stufen) if (n >= st.teile) w.Plus(st.werte); }
            RechneQuest(w); RechneKoennen(w); Attribute(w);
            w["ruestung"] = Mathf.Round(w["ruestung"] * (1 + w["ruestungP"])); w["leben"] = Mathf.Round(w["leben"] * (1 + w["lebenP"]));
            return w;
        }
        public const float SchadenJeHaupt = .002f, RuestungJeStaerke = .4f, KritJeGeschick = .0004f, KraftJeGeist = .4f, HeilungJeWille = .002f, WiderstandJeWille = .0004f;
        /// Attribute wirken immer gleich, das Hauptattribut der Klasse gibt dazu Schaden.
        void Attribute(Werte w)
        {
            foreach (var a in Attributnamen) w[a] += w["attribute"]; w[Haupt] += stufe - 1;
            w["schaden"] += w[Haupt] * SchadenJeHaupt; w["ruestung"] += w["staerke"] * RuestungJeStaerke; w["krit"] += w["geschick"] * KritJeGeschick; w["kraft"] += w["geist"] * KraftJeGeist; w["heilung"] += w["wille"] * HeilungJeWille; w["widAlle"] += w["wille"] * WiderstandJeWille;
        }
        public static readonly string[] Attributnamen = { "staerke", "geschick", "geist", "wille" };
        /// Was ein Attribut tut, für Tafeln
        public string Attributtext(string a) => (a switch { "staerke" => "Je Punkt 0,4 Rüstung", "geschick" => "Je Punkt 0,04 % Volltreffer-Chance", "geist" => "Je Punkt 0,4 Kraft", _ => "Je Punkt 0,2 % Heilwirkung und 0,04 % Widerstand gegen alles" }) + (a == Haupt ? ", dazu 0,2 % Schaden (dein Hauptattribut)" : "");

        /// Stärke einer Macht oder Satz-Regel aus getragenen Stücken. 0 = nicht getragen. Gleiche Mächte zählen nicht doppelt, die stärkere gilt.
        public float Macht(string regel)
        {
            if (kraefte == null)
            {
                kraefte = new();
                foreach (var s in an) { var m = s.Kraft; if (m == null) continue; bool klein = m.bis < m.von; if (!kraefte.TryGetValue(m.regel, out var v) || (klein ? s.machtZahl < v : s.machtZahl > v)) kraefte[m.regel] = s.machtZahl; }
                foreach (var sa in Daten.I.saetze) { int n = Teile(sa.id); if (n < 2) continue; foreach (var st in sa.stufen) if (n >= st.teile && !string.IsNullOrEmpty(st.regel)) kraefte[st.regel] = sa.haus == haus ? 1.5f : 1; }
            }
            return kraefte.TryGetValue(regel, out var z) ? z : 0;
        }
        public bool HatMacht { get { Macht(""); return kraefte.Count > 0; } }

        /// Was sich am ganzen Helden ändert, wenn das Stück angelegt wird: mit Attributen, Steinen und Sätzen.
        public List<Wert> Vergleich(Stueck s, string platzwunsch = null)
        {
            var l = new List<Wert>(); if (an.Contains(s) || s.platz == "Stein") return l; var vor = Rechne(); var p = PlatzFuer(s, platzwunsch); var alt = An(p); bool z = s.zweit;
            if (alt != null) an.Remove(alt); s.zweit = p == "Ring 2"; an.Add(s); var nach = Rechne(); an.Remove(s); s.zweit = z; if (alt != null) an.Add(alt); Rechne();
            foreach (var a in Daten.I.werte) { float d = nach[a.id] - vor[a.id]; if (Mathf.Abs(d) >= (a.prozent ? .0005f : .05f)) l.Add(new Wert { wert = a.id, zahl = d }); } return l;
        }

        // ------------------------------------------------------------ Tragen
        public bool Aufheben(Stueck s) { if (rucksack.Count >= RucksackPlatz) return false; s.neu = true; rucksack.Add(s); return true; }
        public void Anlegen(Stueck s, string platzwunsch = null)
        {
            var p = PlatzFuer(s, platzwunsch); if (!rucksack.Remove(s)) return; var alt = An(p); if (alt != null) { an.Remove(alt); alt.zweit = false; rucksack.Add(alt); }
            s.zweit = p == "Ring 2"; s.neu = false; an.Add(s); kraefte = null;
        }
        public bool Ablegen(Stueck s) { if (rucksack.Count >= RucksackPlatz || !an.Remove(s)) return false; s.zweit = false; rucksack.Add(s); kraefte = null; return true; }
        /// Steine fallen beim Schmelzen in den Vorrat zurück.
        public void Einschmelzen(Stueck s) { if (s.gesperrt || !rucksack.Remove(s)) return; glut += s.Glutwert; foreach (var st in s.steine) SteinDazu(st); s.steine.Clear(); }

        // ------------------------------------------------------------ Schmiede
        bool Zahle(int k) { if (glut < k) return false; glut -= k; return true; }
        public bool Haerten(Stueck s) { if (s.haertung >= Stueck.MaxHaertung || !Zahle(s.Haertekosten)) return false; s.haertung++; return true; }
        public bool NeuwurfMoeglich(Stueck s, int nr) => nr >= 0 && nr < s.zusaetze.Count && !s.zusaetze[nr].fest;
        /// Würfelt einen Zusatz neu. Die anderen stehen danach für immer fest, dieser eine bleibt offen.
        public bool Neuwurf(Stueck s, int zusatzNr)
        {
            if (!NeuwurfMoeglich(s, zusatzNr) || glut < s.Neuwurfkosten) return false; var alt = s.zusaetze[zusatzNr]; var zu = Daten.I.ZusatzVon(alt.id); var z = Beute.Wuerfle(this, s, zu?.hinten ?? false, Mathf.Max(0, alt.stufe - 1), alt); if (z == null) return false;
            glut -= s.Neuwurfkosten; s.neuwuerfe++; s.zusaetze[zusatzNr] = z; for (int i = 0; i < s.zusaetze.Count; i++) s.zusaetze[i].fest = i != zusatzNr; kraefte = null; return true;
        }
        public bool Fassen(Stueck s) { if (s.fassungen >= s.MaxFassungen || !Zahle(s.Fassenkosten)) return false; s.fassungen++; return true; }
        public bool SteinEin(Stueck s, string steinId)
        {
            var v = steine.Find(x => x.id == steinId); if (v == null || v.zahl <= 0 || s.Freie <= 0 || Daten.I.SteinVon(steinId) == null) return false; if (--v.zahl <= 0) steine.Remove(v); s.steine.Add(steinId); return true;
        }
        public bool SteineRaus(Stueck s) { if (s.steine.Count == 0 || !Zahle(s.SteineRauskosten)) return false; foreach (var x in s.steine) SteinDazu(x); s.steine.Clear(); return true; }
        public void SteinDazu(string id, int zahl = 1) { var v = steine.Find(x => x.id == id); if (v == null) { steine.Add(new Steinvorrat { id = id, zahl = zahl }); steine.Sort((a, b) => string.CompareOrdinal(a.id, b.id)); } else v.zahl += zahl; }
        public int SteinZahl(string id) => steine.Find(x => x.id == id)?.zahl ?? 0;
        /// Drei gleiche werden ein besserer.
        public bool SteineLegen(string id)
        {
            var a = Daten.I.SteinVon(id); if (a == null || a.guete >= 3 || SteinZahl(id) < 3) return false; var v = steine.Find(x => x.id == id); v.zahl -= 3; if (v.zahl <= 0) steine.Remove(v); SteinDazu($"stein_{a.element}_{a.guete + 1}"); return true;
        }
        /// Löst die Macht heraus. Das Stück vergeht, die Macht bleibt für immer im Gedächtnis und lässt sich beliebig oft übertragen. Der beste Fund zählt.
        public bool MachtLoesen(Stueck s)
        {
            var m = s.Kraft; if (m == null || s.gesperrt || !Zahle(s.MachtLoesenkosten)) return false; var da = maechte.Find(x => x.id == m.id); if (da == null) maechte.Add(new Machtfund { id = m.id, zahl = s.machtZahl }); else if (m.bis < m.von ? s.machtZahl < da.zahl : s.machtZahl > da.zahl) da.zahl = s.machtZahl;
            foreach (var x in s.steine) SteinDazu(x); s.steine.Clear(); if (!rucksack.Remove(s)) an.Remove(s); kraefte = null; return true;
        }
        public bool MachtPasst(Stueck s, string machtId) { var m = Daten.I.MachtVon(machtId); return m != null && s.seltenheit == 2 && m.Auf(s.platz) && Nutzt(m.braucht); }
        public bool MachtAuf(Stueck s, string machtId) { var f = maechte.Find(x => x.id == machtId); if (f == null || !MachtPasst(s, machtId) || !Zahle(s.MachtAufkosten)) return false; s.macht = machtId; s.machtZahl = f.zahl; kraefte = null; return true; }

        // ------------------------------------------------------------ Anfang und alte Stände
        /// Was ein neuer Held am Leib trägt.
        public void Anfangsausruestung()
        {
            void An(string platz, string name, string form, params Wert[] w) => an.Add(new Stueck { platz = platz, name = name, aussehen = form, stufe = 1, werte = w.ToList() });
            var art = Ruestungsart; An("Waffe", Klasse.waffe + " aus der Heimat", Waffenform, new Wert { wert = "schaden", zahl = .05f });
            An("Rüstung", art switch { "platte" => "Harnisch der Überfahrt", "leder" => "Wams der Überfahrt", _ => "Kleid der Überfahrt" }, art, new Wert { wert = "ruestung", zahl = 3 }); An("Stiefel", "Nasse Stiefel", art, new Wert { wert = "ruestung", zahl = 1 }); kraefte = null;
        }
        /// Stücke aus alten Ständen haben nur Werte. Form, Kennung und Macht werden nach Namen und Platz ergänzt, die Werte bleiben.
        void NachladenAusruestung()
        {
            steine ??= new(); maechte ??= new(); kraefte = null; steine.RemoveAll(x => Daten.I.SteinVon(x.id) == null || x.zahl <= 0); maechte.RemoveAll(x => Daten.I.MachtVon(x.id) == null);
            foreach (var s in an) Ergaenze(s); foreach (var s in rucksack) Ergaenze(s);
            foreach (var s in rucksack) s.zweit = false; foreach (var s in an) if (s.platz != "Ring") s.zweit = false;
            foreach (var g in an.GroupBy(s => s.platz + s.zweit).Where(g => g.Count() > 1).ToArray()) foreach (var s in g.Skip(1)) { an.Remove(s); s.zweit = false; rucksack.Add(s); }
        }
        void Ergaenze(Stueck s)
        {
            var d = Daten.I; s.werte ??= new(); s.zusaetze ??= new(); s.steine ??= new(); s.grund ??= ""; s.macht ??= ""; s.satz ??= ""; s.seltenheit = Mathf.Clamp(s.seltenheit, 0, d.seltenheiten.Length - 1);
            s.werte.RemoveAll(x => !Array.Exists(d.werte, a => a.id == x.wert)); s.zusaetze.RemoveAll(x => !Array.Exists(d.werte, a => a.id == x.wert)); s.steine.RemoveAll(x => d.SteinVon(x) == null); s.fassungen = Mathf.Max(s.fassungen, s.steine.Count); if (s.macht != "" && d.MachtVon(s.macht) == null) s.macht = "";
            if (s.seltenheit == 3 && s.grund == "")
            {
                var u = Array.Find(d.ueberliefert, x => x.name == s.name); if (u != null) { s.grund = u.id; s.text = u.text; if (s.aussehen == "") s.aussehen = u.aussehen; if (s.macht == "") { var m = d.MachtVon(u.macht); s.macht = u.macht; s.machtZahl = Beute.Machtzahl(m, .5f); } }
            }
            if (!string.IsNullOrEmpty(s.aussehen)) return; if (s.platz == "Waffe") { s.aussehen = Waffenform; return; }
            var g = Array.Find(d.grund, x => x.platz == s.platz && s.name != null && s.name.StartsWith(x.name)) ?? Array.Find(d.grund, x => x.platz == s.platz && x.aussehen == Ruestungsart) ?? Array.Find(d.grund, x => x.platz == s.platz);
            if (g != null) { s.aussehen = g.aussehen; if (s.grund == "") s.grund = g.id; }
        }
    }

    /// Würfelt Fundstücke. Es gibt nur diesen einen Helden, also fällt fast nur, was seine Klasse brauchen kann.
    public static class Beute
    {
        /// Anteil der Rüstungsteile in der eigenen Art; der Rest macht Mischformen möglich
        public const float Eigen = .75f, Freimacht = .10f;

        public static Stueck Wuerfle(int stufe, float glueck, int mindestens = 0) => Wuerfle(Spiel.I.held, stufe, glueck, mindestens);
        public static Stueck Wuerfle(Held h, int stufe, float glueck, int mindestens = 0)
        {
            var d = Daten.I; int sel = Mathf.Clamp(mindestens, 0, d.seltenheiten.Length - 1); float G(int i) => d.seltenheiten[i].gewicht * (i == 0 ? 1 : 1 + glueck * i); float summe = 0; for (int i = sel; i < d.seltenheiten.Length; i++) summe += G(i);
            float r = Random.value * summe; for (int i = sel; i < d.seltenheiten.Length; i++) { r -= G(i); sel = i; if (r <= 0) break; }
            if (sel == 4 && stufe < 4) sel = mindestens >= 3 ? 3 : 2; return sel == 3 ? Ueberliefertes(h, stufe) : sel == 4 ? Hausstueck(h, stufe) : Gewoehnlich(h, stufe, sel);
        }

        static Stueck Ueberliefertes(Held h, int stufe)
        {
            var d = Daten.I; var ort = h.Gebiet.feinde; var u = Waehle(d.ueberliefert, x => { if (x.gebiet != "" && x.gebiet != ort) return 0; var m = d.MachtVon(x.macht); if (!h.Nutzt(m.braucht)) return .15f; float g = x.gebiet == "" ? .5f : 1; if (h.an.Exists(s => s.grund == x.id) || h.rucksack.Exists(s => s.grund == x.id)) g *= .4f; return g; });
            var mm = d.MachtVon(u.macht); var s2 = new Stueck { platz = u.platz, name = u.name, text = u.text, grund = u.id, aussehen = u.platz == "Waffe" ? h.Waffenform : u.aussehen, stufe = stufe, seltenheit = 3, macht = u.macht, machtZahl = Machtzahl(mm, Random.value) };
            foreach (var x in u.werte) s2.werte.Add(new Wert { wert = x.wert, zahl = Runde(x.wert, x.zahl * (1 + (stufe - 1) * .04f)) }); Fassungen(s2, .35f); return s2;
        }
        static Stueck Gewoehnlich(Held h, int stufe, int sel)
        {
            var platz = Platz(); var g = Grund(h, stufe, platz); var s = new Stueck { platz = platz, name = g.name, grund = g.id, aussehen = g.aussehen, stufe = stufe, seltenheit = sel }; Grundwerte(s, g, stufe); Zusaetze(h, s, Daten.I.seltenheiten[sel].zusaetze); Fassungen(s, .08f + sel * .10f);
            if (sel == 2 && Random.value < Freimacht) { var m = Waehle(Daten.I.maechte, x => x.frei && x.Auf(platz) && h.Nutzt(x.braucht) ? 1 : 0); if (m != null) { s.macht = m.id; s.machtZahl = Machtzahl(m, Random.value * .8f); } }
            var hinten = s.zusaetze.Select(z => Daten.I.ZusatzVon(z.id)).FirstOrDefault(z => z.hinten) ?? s.zusaetze.Select(z => Daten.I.ZusatzVon(z.id)).FirstOrDefault(); if (hinten != null) s.name += " " + hinten.name; return s;
        }
        /// Das eigene Haus fällt sechsmal so oft wie jedes andere, und begonnene Sätze füllen sich eher.
        static Stueck Hausstueck(Held h, int stufe)
        {
            var sa = Waehle(Daten.I.saetze, x => (x.haus == h.haus ? 6 : 1) + 3 * h.Teile(x.id)); var t = Waehle(sa.teile, x => h.an.Exists(s => s.satz == sa.id && s.platz == x.platz) || h.rucksack.Exists(s => s.satz == sa.id && s.platz == x.platz) ? .35f : 1); var g = Grund(h, stufe, t.platz);
            var s2 = new Stueck { platz = t.platz, name = t.name, text = sa.text, grund = t.id, aussehen = g.aussehen, satz = sa.id, stufe = stufe, seltenheit = 4 }; Grundwerte(s2, g, stufe); Zusaetze(h, s2, Daten.I.seltenheiten[4].zusaetze); Fassungen(s2, .4f); return s2;
        }

        static string Platz() { int i = Random.Range(0, 12); return i switch { 0 or 11 => "Waffe", 9 or 10 => "Ring", _ => Daten.Plaetze[i] }; }
        static Grundstueck Grund(Held h, int stufe, string platz)
        {
            bool waffe = platz == "Waffe", koerper = platz is "Helm" or "Schultern" or "Rüstung" or "Handschuhe" or "Gürtel" or "Stiefel"; bool eigen = Random.value < Eigen; string art = h.Ruestungsart, form = h.Waffenform;
            return Waehle(Daten.I.grund, x => x.platz != platz || x.ab > stufe ? 0 : waffe ? x.aussehen == form ? 1 : 0 : koerper ? (x.aussehen == art) == eigen ? 1 : 0 : 1);
        }
        static void Grundwerte(Stueck s, Grundstueck g, int stufe) { foreach (var x in g.werte) s.werte.Add(new Wert { wert = x.wert, zahl = Runde(x.wert, x.zahl * (1 + (stufe - 1) * .10f)) }); }
        static void Fassungen(Stueck s, float wahr) { while (s.fassungen < s.MaxFassungen && Random.value < wahr) s.fassungen++; }

        /// Vorn und hinten im Wechsel, höchstens zwei je Seite.
        static void Zusaetze(Held h, Stueck s, int n) { bool hinten = Random.value < .5f; for (int i = 0; i < n; i++, hinten = !hinten) { var z = Wuerfle(h, s, hinten, 0); if (z != null) s.zusaetze.Add(z); } }
        /// Ein Zusatz, der auf den Platz passt, noch fehlt und dieser Klasse nützt. statt = der Zusatz, der ersetzt wird: Er kommt nicht gleich wieder.
        public static Zusatzwert Wuerfle(Held h, Stueck s, bool hinten, int mindestStufe, Zusatzwert statt = null)
        {
            var d = Daten.I; var z = Waehle(d.zusaetze, x => x.hinten != hinten || !x.Auf(s.platz) || s.zusaetze.Exists(a => a.id == x.id) ? 0 : x.gewicht * Nutzen(h, x.wert)); if (z == null) return null;
            int hoch = d.Hoechste(s.stufe); float r = Random.value; int st = Mathf.Clamp(hoch - (r < .5f ? 0 : r < .82f ? 1 : 2), Mathf.Min(mindestStufe, hoch), hoch); string wert = z.wert; float v;
            if (z.wert == "rang") { var f = Waehle(h.KlassenKoennen.ToArray(), x => 1); wert = "rang:" + f.id; v = st >= 3 ? 2 : 1; }
            else v = z.wert == "rangAlle" ? 1 : Runde(z.wert, Random.Range(z.von, z.bis) * (1 + (d.stufen[st].mitte - 1) * z.wachstum));
            return new Zusatzwert { id = z.id, wert = wert, zahl = v, stufe = st + 1 };
        }
        /// 0 = für diesen Helden sinnlos, 1 = üblich, mehr = begehrt
        static float Nutzen(Held h, string wert)
        {
            if (wert == h.Haupt) return 2.2f; if (Array.IndexOf(Held.Attributnamen, wert) >= 0) return .35f;
            if (Array.Exists(Daten.I.elemente, e => e.id == wert)) { int n = 0, alle = 0; foreach (var f in h.KlassenKoennen) { alle++; if (f.element == wert) n++; } return n == 0 ? 0 : .6f + 2.4f * n / alle; }
            return wert switch { "brand" or "gegenBrand" => h.Nutzt("feuer") ? 1 : 0, "gegenFrost" => h.Nutzt("eis") ? 1 : 0, "gegenFessel" => h.Nutzt("gewebe") || h.Nutzt("eis") ? 1 : 0, _ => 1 };
        }

        // ------------------------------------------------------------ Steine
        /// Splitter überall, Steine ab Stufe 10, Sterne ab Stufe 25. Eigene Elemente doppelt.
        public static string Stein(Held h, int stufe, float glueck)
        {
            float r = Random.value / (1 + glueck * .3f); int g = stufe >= 25 && r < .07f ? 3 : stufe >= 10 && r < .30f ? 2 : 1; return Waehle(Daten.I.steine, x => x.guete != g ? 0 : h.Nutzt(x.element) ? 2 : 1).id;
        }

        // ------------------------------------------------------------ Helfer
        /// Zieht nach Gewicht. null, wenn nichts Gewicht hat.
        static T Waehle<T>(T[] l, Func<T, float> gewicht) where T : class { float summe = 0; foreach (var x in l) summe += gewicht(x); if (summe <= 0) return null; float r = Random.value * summe; T letzte = null; foreach (var x in l) { float g = gewicht(x); if (g <= 0) continue; letzte = x; r -= g; if (r <= 0) break; } return letzte; }
        public static float Machtzahl(Macht m, float t) { float v = Mathf.Lerp(m.von, m.bis, t); return m.text.Contains("{p}") ? Mathf.Max(.01f, Mathf.Abs(v) < .1f ? Mathf.Round(v * 1000) / 1000f : Mathf.Round(v * 100) / 100f) : Mathf.Round(v * 2) / 2f; }
        public static float Runde(string wert, float z) => Array.Find(Daten.I.werte, x => x.id == wert).prozent ? Mathf.Round(z * 1000) / 1000f : z < 0 ? Mathf.Round(z * 10) / 10f : Mathf.Max(.1f, z < 4 ? Mathf.Round(z * 10) / 10f : Mathf.Round(z * 2) / 2f);
    }
}
