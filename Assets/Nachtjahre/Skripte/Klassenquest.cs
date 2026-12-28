using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    // ================================================================ Daten (Quelle: Werkzeuge/daten_quests.py, Erklärung: docs/19). Leere Felder heißen: gibt es nicht.
    /// Die Reihe einer Klasse: sechs Schritte, die erzählen, warum jemand wird, was er ist.
    [Serializable] public class KlassenquestD { public string klasse, name, warum; public LehrerD lehrer; public QuestschrittD[] schritte; }
    [Serializable] public class LehrerD { public string name, art, text; }
    [Serializable] public class QuestschrittD
    {
        public string id, name, rang, ort, gebiet, akt, ausloeser, sprecher, figur, text, ziel, schluss, ersatz, ersatzort, leihe, ersetzt, aussehen, aussehenId; public int nr, stufe, strecke, jahr, lehre, oeffnet; public bool kniet;
        public AufgabeD aufgabe; public QueststueckD stueck; public QuestwahlD wahl; public NachklangD[] nachklang;
        /// Wo der Schritt heute gespielt wird
        public string Platz => gebiet != "" ? gebiet : ersatzort;
    }
    /// Alle Felder aller zehn Arten. Welche gelten, sagt art.
    [Serializable] public class AufgabeD
    {
        public string art, rolle, wie, womit, was, nach, last, schutz, hinweis, ohne, umfang, gegner, ende, wen, an, mit, weg, form, figur; public int zahl, wellen, helfer; public float sekunden, radius, leben; public QuestpersonD[] leute;
        /// Kopie mit dem, was die Entscheidung aus Schritt 4 daran geändert hat
        public AufgabeD Mit(IEnumerable<AenderungD> l) { var k = (AufgabeD)MemberwiseClone(); foreach (var x in l) switch (x.feld) { case "zahl": k.zahl = (int)x.zahl; break; case "wellen": k.wellen = (int)x.zahl; break; case "helfer": k.helfer = (int)x.zahl; break; case "sekunden": k.sekunden = x.zahl; break; case "radius": k.radius = x.zahl; break; case "leben": k.leben = x.zahl; break; } return k; }
    }
    [Serializable] public class QuestpersonD { public string name, figur, worte, antwort; public bool schweigen; }
    [Serializable] public class QueststueckD { public string name, platz, text, bild; public Wert[] werte; }
    [Serializable] public class QuestwahlD { public string id, frage; public MoeglichkeitD[] moeglichkeiten; }
    [Serializable] public class MoeglichkeitD { public string id, name, folge; public Wert[] werte; }
    [Serializable] public class NachklangD { public string wahl, text; public AenderungD[] aendert; }
    [Serializable] public class AenderungD { public string feld; public float zahl; }
    [Serializable] public class QuestrolleD { public string rolle, gebiet, gegner; }

    public partial class Daten
    {
        public KlassenquestD[] klassenquests; public QuestrolleD[] questrollen;
        /// Null, solange die Reihe der Klasse nicht geschrieben ist
        public KlassenquestD QuestVon(string klasse) => klassenquests == null ? null : Array.Find(klassenquests, k => k.klasse == klasse);
        /// Welcher Gegner im Gebiet die Rolle spielt. Fehlt er, gilt der Springer.
        public GegnerD Rolle(string rolle, string feinde) => Gegner((Array.Find(questrollen, x => x.rolle == rolle && x.gebiet == feinde) ?? Array.Find(questrollen, x => x.rolle == "springer" && x.gebiet == feinde))?.gegner);
    }

    // ================================================================ Spielstand
    public partial class Held
    {
        /// questSchritt = erledigte Schritte (0 bis 6). questErledigt = Aufgabe getan, Belohnung steht noch aus. rangtitel leer = der neueste Rang gilt.
        public int questSchritt, questStand, questLeihePlatz; public bool questAngenommen, questErledigt; public string rangtitel = "", questLeihe = "", questLeiheAlt = ""; public List<string> geoeffnet = new(), aussehenFrei = new();

        public KlassenquestD Quest => Daten.I.QuestVon(klasse);
        /// Der Schritt, der als Nächstes kommt oder gerade läuft. Null, wenn die Reihe zu Ende ist.
        public QuestschrittD Questschritt { get { var k = Quest; return k == null || questSchritt >= k.schritte.Length ? null : k.schritte[questSchritt]; } }
        /// Rangtitel, leer vor dem ersten Schritt
        public string Rang { get { var k = Quest; int n = k == null ? 0 : Mathf.Min(questSchritt, k.schritte.Length); if (n == 0) return ""; if (!string.IsNullOrEmpty(rangtitel)) for (int i = 0; i < n; i++) if (k.schritte[i].id == rangtitel) return k.schritte[i].rang; return k.schritte[n - 1].rang; } }
        /// „Rangtitel · Pfadtitel“. Was es noch nicht gibt, fehlt.
        public string Titelzeile { get { string r = Rang, p = Pfadtitel; if (string.IsNullOrEmpty(p) || p == Klasse.name) return r; return r == "" ? p : r + " · " + p; } }
        /// Einen verdienten Rang wieder tragen
        public bool Trage(string schrittId) { var k = Quest; for (int i = 0; k != null && i < questSchritt && i < k.schritte.Length; i++) if (k.schritte[i].id == schrittId) { rangtitel = i == questSchritt - 1 ? "" : schrittId; return true; } return false; }

        void NachladenQuest() { rangtitel ??= ""; questLeihe ??= ""; questLeiheAlt ??= ""; geoeffnet ??= new(); aussehenFrei ??= new(); questSchritt = Mathf.Clamp(questSchritt, 0, Quest?.schritte.Length ?? 0); questStand = Mathf.Max(0, questStand); QuestRueckgabe(); }
        /// Was die Entscheidungen der Klassenreihe dem Helden dauerhaft geben
        void RechneQuest(Werte w) { var k = Quest; if (k == null) return; foreach (var s in k.schritte) foreach (var m in s.wahl.moeglichkeiten) if (Tat(m.id)) w.Plus(m.werte); }

        // ------------------------------------------------------------ Geliehene Fähigkeit: liegt auf einem freien Platz, sonst auf dem letzten, und geht nach der Aufgabe zurück
        public bool QuestLeihe(string id)
        {
            Sicher(); if (questLeihe != "" || Klasse.Koennen(id) == null || Gelernt(id) != null) return false; int p = 0; for (int i = Plaetze - 1; i > 0; i--) if (string.IsNullOrEmpty(leiste[i])) p = i; if (p == 0) p = Plaetze - 1;
            koennen.Add(new Gelernt { id = id, rang = 1 }); geschenkt.Add(id); questLeihe = id; questLeihePlatz = p; questLeiheAlt = leiste[p] ?? ""; leiste[p] = id; Frisch(); return true;
        }
        public void QuestRueckgabe()
        {
            if (string.IsNullOrEmpty(questLeihe)) return; string id = questLeihe, alt = questLeiheAlt; questLeihe = questLeiheAlt = ""; geschenkt.Remove(id); var g = Gelernt(id); if (g != null && --g.rang <= 0) koennen.Remove(g);
            if (Gelernt(id) == null) { int i = Array.IndexOf(leiste, id); if (i > 0) leiste[i] = alt != "" && Gelernt(alt) != null && Array.IndexOf(leiste, alt) < 0 ? alt : ""; } Frisch();
        }

        // ------------------------------------------------------------ Belohnungen
        /// Pfade, deren letzte Fähigkeit noch zu ist
        public List<Pfad> Verschlossen { get { var l = new List<Pfad>(); foreach (var p in Klasse.pfade ?? Array.Empty<Pfad>()) { var f = Letzte(p.id); if (f != null && !geoeffnet.Contains(p.id) && !TatVollbracht(f.id)) l.Add(p); } return l; } }
        /// Die Fähigkeit in der letzten Reihe eines Pfads
        public Faehigkeit Letzte(string pfad) { Faehigkeit b = null; foreach (var f in Klasse.Alle) if (f.pfad == pfad && f.grund == 0 && (b == null || f.reihe > b.reihe)) b = f; return b; }
        string QuestGrund => "quest_" + klasse;
        /// Das Stück der Klassenreihe wird mit dem Helden stärker.
        public void QueststueckWaechst() { var s = an.Find(x => x.grund == QuestGrund) ?? rucksack.Find(x => x.grund == QuestGrund); var d = Quest == null ? null : Array.Find(Quest.schritte, x => x.stueck.name != "")?.stueck; if (s == null || d == null || s.stufe == stufe) return; Queststueck(s, d); }
        void Queststueck(Stueck s, QueststueckD d) { s.stufe = stufe; s.werte.Clear(); foreach (var x in d.werte) s.werte.Add(new Wert { wert = x.wert, zahl = Beute.Runde(x.wert, x.zahl * (1 + (stufe - 1) * .04f)) }); }
        /// Schließt den laufenden Schritt ab, in einem Zug, damit kein Spielstand dazwischen liegt. Gibt das Stück zurück, wenn es eines gab.
        public Stueck QuestVerleihe(string wahl, List<string> pfade)
        {
            var s = Questschritt; if (s == null) return null; if (!string.IsNullOrEmpty(wahl)) Merke(wahl); if (s.ersetzt != "") Vollbringe(s.ersetzt); lehren += s.lehre; foreach (var p in pfade) { geoeffnet.Add(p); var f = Letzte(p); if (f != null) Vollbringe(f.id); }
            Stueck neu = null; if (s.stueck.name != "") { neu = new Stueck { platz = s.stueck.platz, name = s.stueck.name, text = s.stueck.text, grund = QuestGrund, seltenheit = 3, gesperrt = true }; Queststueck(neu, s.stueck); Ergaenze(neu); }
            if (s.aussehenId != "" && !aussehenFrei.Contains(s.aussehenId)) aussehenFrei.Add(s.aussehenId); questSchritt++; questStand = 0; questAngenommen = questErledigt = false; rangtitel = ""; return neu;
        }
    }

    // ================================================================ Haken in Spiel und Gegner
    public partial class Spiel
    {
        [NonSerialized] public Klassenquest quest; public bool Endkampf => mutterDa; public bool Gesiegt => sieg;
        /// Ein gewöhnliches Rudel dieser Halle
        public void Questrudel(Raum r) { var arten = Arten(); int su = 0; foreach (var a in arten) su += a.gewicht; int w = Random.Range(0, su); foreach (var a in arten) if ((w -= a.gewicht) < 0) { Rudel(a, hallen.FreierOrt(r, 2.5f), r, false); return; } }
        /// Einer aus dem, was hier lebt, nie eine Herrin und nie ein Großer
        public GegnerD Questfeind() { var arten = Arten(); for (int i = 0; i < 12; i++) { var a = arten[Random.Range(0, arten.Length)]; if (!a.schirm && a.rudel > 1) return a; } return arten[0]; }
        public Vector3 Beisammen(Vector3 o, float w) => Nah(o, w);
    }
    public partial class Gegner
    {
        protected override bool Rettung() => Spiel.I.quest && Spiel.I.quest.Rettung(this);
        /// Lässt von selbst los, als wäre die Herrin gefallen
        public void Lass() => Ergib();
        /// Verlorener Zweikampf: kniet und bleibt, oder geht seiner Wege
        public void Unterliegt(string ende)
        {
            friedlich = true; leben = 1; brandT = 0; bool geht = ende == "geht"; wegsein = geht ? 4.6f : 9; gibtAuf = 0; if (geht) flieht = true; if (figur) { figur.zielen = 0; figur.Lauf("Lauern", 1, .25f); if (figur.waffe) figur.waffe.SetActive(false); }
            Ton.Spiele(d.tod, transform.position, .6f); Wirkung.Funken(Brust, new Color(1, .85f, .6f), 10, 4); Spiel.I.ui.Zahl(Brust + Vector3.up, geht ? "geht" : "gibt auf", new Color(1, .92f, .72f), false); Spiel.I.Befreit(this);
        }
    }

    // ================================================================ Wer einen anspricht
    /// Eine Figur oder nur ein Zeichen am Boden, mit dem man reden kann. Bleibt stehen, bis jemand sie wegschickt.
    public class Questfigur : Ding
    {
        string ruf; Action tu; Figur figur; bool stumm; object kreis, strahl; float gehT; Vector3 weg;
        public override string Text => ruf; public override bool Nutzbar => !stumm && gehT <= 0;
        public static Questfigur Stelle(string gestalt, bool kniet, Vector3 p, string ruf, Action tu)
        {
            var o = new GameObject("Quest " + ruf); o.transform.SetParent(Spiel.I.hallen.transform, false); o.transform.position = p; var f = o.AddComponent<Questfigur>(); f.griff = 1.2f; f.ruf = ruf; f.tu = tu; f.figur = Zieh(gestalt, o.transform, kniet); f.Blicke(Spiel.I.spieler.transform.position); if (f.figur) Leib.An(o);
            var c = Klassenquest.Farbe; f.kreis = Wirkung.Zeichne(Zeichen.Siegel, p, 1.5f, c * .8f, 1, 0, 0, 0, null, true); f.strahl = Wirkung.Zeichne(Zeichen.Strahl, p, .45f, c * .7f, 1, 0, 0, 4.5f, null, true); Wirkung.Glut(p + Vector3.up, c, 14, .6f, .6f, .9f, 1.2f); return f;
        }
        /// Ein Kind ist eine kleine Figur, solange es keine eigene gibt.
        public static Figur Zieh(string gestalt, Transform an, bool kniet) { if (string.IsNullOrEmpty(gestalt)) return null; bool kind = gestalt == "Ein Kind"; var f = Kleiderkammer.Zieh(kind ? "Heilerin" : gestalt, an); if (kind) f.transform.localScale *= .66f; if (f.waffe) f.waffe.SetActive(false); f.Lauf(kniet ? "Lauern" : "Stehen"); return f; }
        void Blicke(Vector3 o) { var r = o - transform.position; r.y = 0; if (figur && r.sqrMagnitude > .01f) transform.rotation = Quaternion.LookRotation(r); }
        public override void Nutze(Spieler s) { if (stumm) return; if (Klassenquest.Bedraengt(transform.position, 10)) { Spiel.I.ui.Hinweis("Erst die Klingen, dann die Worte"); return; } Blicke(s.transform.position); tu(); }
        /// Hat gesagt, was zu sagen war
        public void Verstumme() { stumm = true; Wirkung.Ende(kreis); Wirkung.Ende(strahl); Ton.Spiele("Segen", transform.position, .5f); }
        public void Verschwinde() { Verstumme(); Wirkung.Rauch(transform.position + Vector3.up, new Color(.05f, .05f, .08f, .8f), 8, .5f, 1.4f); Destroy(gameObject); }
        protected override void OnDisable() { base.OnDisable(); Wirkung.Ende(kreis); Wirkung.Ende(strahl); }
    }

    // ================================================================ Ablauf
    /// Die Klassenreihe in dieser Halle: Ist ein Schritt fällig, spricht jemand den Helden an, die Aufgabe läuft neben dem Kampf her, danach kommen Entscheidung und Rang.
    /// Lebt an der Halle und verschwindet mit ihr. Was bleiben muss, steht in Held. Alles läuft über Takt und eine eigene Uhr, damit das Prüfskript es ohne Warten durchspielen kann.
    public partial class Klassenquest : MonoBehaviour
    {
        public enum Lage { Ruht, Steht, Laeuft, Vollbracht, Genug }
        public static Color Farbe => new(1f, .80f, .45f); static Spiel S => Spiel.I; static Held H => Spiel.I.held; static Spieler Sp => Spiel.I.spieler; static Hallen Ha => Spiel.I.hallen;
        public Lage lage { get; private set; } public QuestschrittD Schritt { get; private set; } public Questaufgabe Aufgabe { get; private set; } public Questfigur Sprecher { get; private set; } public bool Erinnerung { get; private set; }
        /// Läuft nur, wenn das Spiel läuft. Version zählt hoch, wenn sich die Zeile in der Kampfanzeige ändert.
        public float Uhr { get; private set; } public int Version { get; private set; } public Raum Redraum { get; private set; }
        float pruefT, ruheT, rufT = -1; bool anfuehrerTot, fragt; string ruf; readonly List<Gefaehrte> helfer = new(); string leihElement = ""; Faehigkeit leihGrund; int leihStand = -1;

        public static void Setze() { if (Messlauf.An || H.Quest == null) { S.quest = null; return; } S.quest = Ha.gameObject.AddComponent<Klassenquest>(); S.quest.ort = Sp.transform.position; S.quest.flaschen = Sp.flaschen; }
        void Update() { if (S.Pausiert || !Sp || Sp.tot) return; Takt(Time.deltaTime); }
        void OnDestroy() { if (Spiel.I && Sp && leihGrund != null && Sp.gestaltGrund == leihGrund) Sp.gestaltGrund = null; }

        public void Takt(float dt)
        {
            Uhr += dt; Beobachte(dt); if (rufT >= 0 && Uhr >= rufT) { rufT = -1; S.ui.Hinweis(ruf); } if (S.Endkampf) return; LeiheTakt(); foreach (var h in helfer) if (h) h.Folge(Sp.transform.position, Sp.blick);
            switch (lage)
            {
                case Lage.Ruht: if ((pruefT -= dt) <= 0) { pruefT = .5f; Pruefe(); } break;
                case Lage.Laeuft: if (!Aufgabe.Fertig) Aufgabe.Takt(dt); if (Aufgabe.Fertig) Erledigt(); break;
                case Lage.Vollbracht: if (Bedraengt(Sp.transform.position, 12)) ruheT = 1; else if ((ruheT -= dt) <= 0 && !fragt && !S.ui.Offen) Belohne(); break;
            }
        }
        void Wechsle(Lage l) { lage = l; Version++; } public void Neu() => Version++;
        void Rufe(string t, float spaeter = 0) { ruf = t; rufT = Uhr + spaeter; }

        // ------------------------------------------------------------ Wann und wo
        static int Letzte(Gebiet g) => g.zahl == 0 ? int.MaxValue : g.von + g.zahl - 1;
        /// Hier: der Held ist am Ort, bis zu zwei Stufen dürfen fehlen. erinnerung: der Ort liegt hinter ihm.
        public static bool Faellig(Held h, QuestschrittD s, out bool erinnerung)
        {
            erinnerung = false; var g = Array.Find(Daten.I.gebiete, x => x.id == s.Platz); if (g == null) return false; int von = g.von, bis = Letzte(g); if (g.id == "hallen" && h.Gebiet.feinde == "hallen") return h.stufe >= s.stufe - 2; if (s.gebiet != "" && g.zahl > 0) von = bis = Mathf.Min(g.von + s.strecke, bis);
            if (h.halle >= von && h.halle <= bis) return h.stufe >= s.stufe - 2; erinnerung = h.halle > bis; return erinnerung && h.stufe >= s.stufe;
        }
        void Pruefe()
        {
            Schritt = H.Questschritt; if (Schritt == null) { Wechsle(Lage.Genug); return; } if (H.questErledigt) { ruheT = 2; Wechsle(Lage.Vollbracht); return; } if (H.questAngenommen) { Starte(); return; }
            if (!Faellig(H, Schritt, out bool war)) return; Erinnerung = war; string a = war ? "zuflucht" : Schritt.ausloeser; if (S.Gesiegt != (a == "sieg")) return; Vector3 o;
            switch (a)
            {
                case "licht1": case "licht2": case "licht3": { if (S.Flammen < a[5] - '0') return; Schrein n = null; float b = float.MaxValue; foreach (var x in Ha.schreine) { float d = Flach(x.transform.position, Sp.transform.position); if (x.brennt && d < b) { b = d; n = x; } } o = Stehplatz(n.transform.position, 3.6f); break; }
                case "raum": { var r = GroessterRaum(); if (r == null || RaumBei(Sp.transform.position) != r) return; Redraum = r; o = Stehplatz(r.Mitte, 0); break; }
                case "anfuehrer": if (!anfuehrerTot) return; o = Stehplatz(Sp.transform.position, 3); break;
                case "sieg": o = Stehplatz(Ha.raeume.First(x => x.art == Raumart.Mutter).Mitte - Ha.ringSeite * 3, 0); break;
                default: o = Stehplatz(Ha.start, 3.4f); break;
            }
            Sprecher = Questfigur.Stelle(Schritt.figur, Schritt.kniet, o, Schritt.figur == "" ? $"Bleib stehen: {Schritt.sprecher}" : $"Ansprechen: {Schritt.sprecher}", Sprich); Rufe(Schritt.figur == "" ? "Etwas hier meint dich" : "Jemand will mit dir reden", Mathf.Max(0, 6 - Uhr)); Wechsle(Lage.Steht);
        }
        /// Erinnerung, Überleitung zum Ersatzort, Nachklang der Entscheidung, dann die Erzählung
        string Erzaehlung()
        {
            var s = Schritt; string t = ""; if (Erinnerung) t = $"{s.ort}. Das war damals. Es ist noch nicht fertig.\n\n"; else if (s.ersatz != "") t = s.ersatz + "\n\n"; t += s.text; foreach (var n in s.nachklang) if (H.Tat(n.wahl)) t += "\n\n" + n.text; return t;
        }
        void Sprich()
        {
            if (lage != Lage.Steht || fragt) return; fragt = true; S.ui.Frage(Schritt.name, Erzaehlung(), new[] { new Oberflaeche.Antwort("Ich übernehme das", Schritt.ziel), new Oberflaeche.Antwort("Noch nicht") }, n =>
            {
                fragt = false; if (!this || n != 0) return; H.questAngenommen = true; H.questStand = 0; if (Schritt.aufgabe.art == "zweikampf") Sprecher.Verschwinde(); else Sprecher.Verstumme(); Starte(); S.Sichern();
            }, Schritt.sprecher);
        }

        // ------------------------------------------------------------ Aufgabe
        void Starte()
        {
            var a = Schritt.aufgabe; foreach (var n in Schritt.nachklang) if (H.Tat(n.wahl)) a = a.Mit(n.aendert); Leihe(a); Aufgabe = Questaufgabe.Neu(this, a); if (a.helfer > 0) Rufe($"{(a.helfer == 1 ? "Jemand steht" : "Sie stehen")} neben dir", 1);
            for (int i = 0; i < a.helfer; i++) helfer.Add(Gefaehrte.Stelle("Wache", Stehplatz(Sp.transform.position, 2.2f + i * .5f), Sp.blick, Daten.Farbe(H.Haus.farbe))); Wechsle(Lage.Laeuft); Aufgabe.Beginne(); Sp.Neu();
        }
        void Erledigt()
        {
            Aufgabe.Ende(); Rueckgabe(); H.questErledigt = true; H.questAngenommen = false; ruheT = 1; var p = Sp.transform.position; Ton.Spiele("Segen", p, .8f); Wirkung.Zeichne(Zeichen.Siegel, p, 2.4f, Farbe * 1.4f, 1.4f); Wirkung.Glut(p + Vector3.up, Farbe, 18, .6f, .6f, 1, 2); Wechsle(Lage.Vollbracht); S.Sichern();
        }

        /// Welches Element die Aufgabe verlangt, leer = keines
        static string Verlangt(AufgabeD a) => a.art == "wirke" && a.mit.StartsWith("element:") ? a.mit.Substring(8) : a.wie == "zustand" ? Array.Find(Daten.I.elemente, e => e.zustand == a.womit)?.id ?? "" : "";
        void Leihe(AufgabeD a)
        {
            string l = Schritt.leihe, el = Array.Exists(Daten.I.elemente, e => e.id == l) ? l : ""; if (l != "" && el == "") { if (H.QuestLeihe(l)) Rufe($"Geliehen: {H.Klasse.Koennen(l).name}", 1.5f); return; }
            if (el == "") { el = Verlangt(a); if (el == "") return; for (int i = 0; i < Held.Plaetze; i++) if (H.Auf(i)?.element == el) return; } if (H.Auf(0).element == el) return; leihElement = el; Rufe($"Geliehen: Dein Grundangriff trägt jetzt {Daten.I.ElementVon(el).name}", 1.5f); LeiheTakt();
        }
        void LeiheTakt() { if (leihElement == "") return; var alt = leihGrund; if (leihGrund == null || leihStand != H.Stand) { leihStand = H.Stand; leihGrund = H.Auf(0).Kopie(); leihGrund.element = leihElement; } if (Sp.gestaltGrund == null || Sp.gestaltGrund == alt) Sp.gestaltGrund = leihGrund; }
        void Rueckgabe() { if (leihGrund != null && Sp.gestaltGrund == leihGrund) Sp.gestaltGrund = null; leihGrund = null; leihElement = ""; if (H.questLeihe != "") { H.QuestRueckgabe(); Sp.Neu(); } }
        /// Trägt der Held gerade eine Gestalt, die nicht nur geliehenes Element ist?
        public bool InGestalt => Sp.gestaltGrund != null && Sp.gestaltGrund != leihGrund;

        // ------------------------------------------------------------ Entscheidung, Pfade, Rang
        void Belohne() { fragt = true; var w = Schritt.wahl; if (w.moeglichkeiten.Length == 0) { Pfadwahl("", new List<string>()); return; } S.ui.Klassenwahl(Schritt.name, w.frage, Array.ConvertAll(w.moeglichkeiten, m => (m.name, m.folge, m.werte)), n => Pfadwahl(w.moeglichkeiten[n].id, new List<string>()), Schritt.sprecher); }
        void Pfadwahl(string wahl, List<string> pfade)
        {
            if (!this) return; var l = H.Verschlossen; l.RemoveAll(p => pfade.Contains(p.id)); int noch = Schritt.oeffnet - pfade.Count; if (noch <= 0 || l.Count == 0) { Verleihe(wahl, pfade); return; } if (l.Count <= noch) { foreach (var p in l) pfade.Add(p.id); Verleihe(wahl, pfade); return; }
            S.ui.Frage("Welcher Weg öffnet sich?", "Einer deiner Pfade zeigt dir seine letzte Kunst. Lernen musst du sie noch selbst, aber beweisen musst du nichts mehr.", l.ConvertAll(p => new Oberflaeche.Antwort(p.name, H.Letzte(p.id).name)).ToArray(), n => { pfade.Add(l[n].id); Pfadwahl(wahl, pfade); }, H.Klasse.name);
        }
        void Verleihe(string wahl, List<string> pfade)
        {
            var s = Schritt; var neu = H.QuestVerleihe(wahl, pfade); fragt = false; if (neu != null) { if (H.Aufheben(neu)) S.ui.Gefunden(neu); else Fund.Wirf(neu, Sp.transform.position); } Sp.Neu(); var p = Sp.transform.position;
            S.ui.Titelkarte(s.rang, "Man nennt dich jetzt: " + H.Titelzeile); S.ui.Lies("", s.schluss); Ton.Spiele("Stufe", p); Spieler.Welle(p, 5, Farbe, "licht"); Wirkung.Zeichne(Zeichen.Strahl, p, 1.2f, Farbe * 2, 1.6f, 0, 0, 7); Wechsle(Lage.Genug); S.Sichern();
        }

        // ------------------------------------------------------------ Anzeige
        /// Nur was gerade ansteht. Leer heißt: nichts zeigen.
        public string Zeile => lage == Lage.Steht ? (Schritt.figur == "" ? "Geh zu: " : "Sprich mit: ") + Schritt.sprecher : lage == Lage.Laeuft ? Schritt.ziel + (Aufgabe.Von > 1 ? $"  {Mathf.Min(Aufgabe.Zeigt, Aufgabe.Von)} / {Aufgabe.Von}{Aufgabe.Einheit}" : "") + (Aufgabe.Hinweis == "" ? "" : "\n" + Aufgabe.Hinweis) : "";
        public Vector3? Ziel => S.Endkampf ? null : lage == Lage.Steht && Sprecher ? Sprecher.transform.position : lage == Lage.Laeuft ? Aufgabe.Ziel : null;

        // ------------------------------------------------------------ Was im Kampf geschieht
        /// Zurückgelegter Weg im Lauf, für Schläge aus dem Anlauf. Zeit des letzten Ausweichens, für Gegenschläge.
        public float Anlauf { get; private set; } public float Ausgewichen { get; private set; } = -9; Vector3 ort; int flaschen; Gegner toter; float toterT;
        void Beobachte(float dt)
        {
            var p = Sp.transform.position; float w = Flach(p, ort); ort = p; Anlauf = w > dt * 2 && w < 3 ? Mathf.Min(10, Anlauf + w) : Mathf.Max(0, Anlauf - dt * 9); if (Sp.flaschen < flaschen && lage == Lage.Laeuft) Aufgabe.Bruch("flasche"); flaschen = Sp.flaschen;
        }
        public void Besiegt(Gegner g) { if (g.eigenname != null && g is not Endgegner) anfuehrerTot = true; toter = g; toterT = Uhr; if (lage != Lage.Laeuft || g is Endgegner) return; Aufgabe.Bruch("toeten"); Aufgabe.Besiegt(g); }
        public void Befreit(Gegner g) { if (lage == Lage.Laeuft) Aufgabe.Befreit(g); }
        public bool Rettung(Gegner g) => lage == Lage.Laeuft && Aufgabe.Rettung(g);
        public void Treffer(Faehigkeit f, Gegner g) { if (lage == Lage.Laeuft && f != null) Aufgabe.Treffer(f, g, g.tot && g == toter && Uhr - toterT < .1f); }
        public void Gewirkt(Faehigkeit f, Vector3 o) { if (lage != Lage.Laeuft || f == null) return; if (f.IstGrund) Aufgabe.Bruch("grundangriff"); Aufgabe.Gewirkt(f, o); }
        public void Getroffen() { if (lage != Lage.Laeuft) return; Aufgabe.Bruch("treffer"); Aufgabe.Getroffen(); }
        public void Rolle() { Ausgewichen = Uhr; if (lage == Lage.Laeuft) Aufgabe.Bruch("ausweichen"); }
        public void Rast() { if (lage == Lage.Laeuft) Aufgabe.Bruch("rast"); }
        /// Der Endkampf beginnt: Die Helfer bleiben zurück, dort stehen andere.
        public void Endkampf() { foreach (var h in helfer) if (h) DestroyImmediate(h.gameObject); helfer.Clear(); if (lage == Lage.Laeuft) Aufgabe.Pause(); }
        public void Sieg() { if (lage == Lage.Laeuft) Aufgabe.Sieg(); }
        /// Der Held steht nach einem Sturz wieder auf. Nur die Aufgabe beginnt neu. Nach dem Sieg muss der Weg zum Abgang offen sein.
        public void Gefallen() { if (S.Gesiegt) Ha.tor.Oeffne(); ort = Sp.transform.position; if (lage == Lage.Laeuft && !Aufgabe.Fertig) Aufgabe.Gefallen(); Version++; }

        // ------------------------------------------------------------ Orte und Feinde
        public static float Flach(Vector3 a, Vector3 b) { float x = a.x - b.x, z = a.z - b.z; return Mathf.Sqrt(x * x + z * z); }
        public static bool Bedraengt(Vector3 p, float r) { foreach (var g in Gegner.Alle) if (g && g.wach && !g.tot && !g.friedlich && !g.Ahnungslos && Flach(g.transform.position, p) < r) return true; return false; }
        static bool Steht(Vector3 p) => Ha.gitter.Frei(p) && Flach(Ha.gitter.Schiebe(p, .5f), p) < .05f;
        /// Ein freier Platz im Abstand r um einen Punkt, nicht auf etwas anderem
        public static Vector3 Stehplatz(Vector3 um, float r)
        {
            for (int k = 0; k < 6; k++) for (int i = 0; i < 12; i++) { float a = (270 + i * 150) * Mathf.Deg2Rad, w = r + k * .9f; if (r == 0 && k == 0 && i > 0) break; var p = um + new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)) * w; p.y = 0; if (!Steht(p)) continue; bool eng = false; foreach (var d in Ding.Alle) if (d is not Fund && Flach(d.transform.position, p) < 1.9f) { eng = true; break; } if (!eng) return p; }
            return Ha.gitter.Schiebe(um, .5f);
        }
        /// Wie Hallen.RaumBei, aber ohne Speicher anzufordern: Aufgaben fragen in jedem Bild
        public static Raum RaumBei(Vector3 p) { var c = new Vector2Int((int)(p.x / 2), (int)(p.z / 2)); foreach (var r in Ha.raeume) if (r.r.Contains(c)) return r; return null; }
        static bool Offen(Raum r) => r.art is not (Raumart.Zuflucht or Raumart.Mutter);
        static Raum GroessterRaum() { Raum b = null; foreach (var r in Ha.raeume) if (r.art == Raumart.Kampf && (b == null || r.r.width * r.r.height > b.r.width * b.r.height)) b = r; return b; }
        /// Der Kampfplatz einer Aufgabe: nach dem Sieg der leere Platz des Endgegners, sonst der Raum, in dem man angesprochen wurde, sonst der nächste
        public Raum Kampfplatz(float mindestens = 0)
        {
            if (S.Gesiegt) return Ha.raeume.First(r => r.art == Raumart.Mutter); if (Redraum != null) return Redraum; Raum b = null; float best = float.MaxValue; for (int k = 0; k < 2 && b == null; k++, mindestens = 0) foreach (var r in Ha.raeume) { if (r.art != Raumart.Kampf) continue; float d = Flach(r.Mitte, Sp.transform.position); if (d >= mindestens && d < best) { best = d; b = r; } } return b ?? Ha.raeume.First(Offen);
        }
        /// Räume zum Verteilen, die nahen zuerst. Nach dem Sieg nur noch der Kampfplatz.
        public List<Raum> Raeume() { if (S.Gesiegt) return new List<Raum> { Ha.raeume.First(r => r.art == Raumart.Mutter) }; var p = Sp.transform.position; return Ha.raeume.Where(Offen).OrderBy(r => Flach(r.Mitte, p)).ToList(); }
        /// Der nächste Raum, der weit genug weg ist, dass niemand vor den Augen des Helden erscheint
        static Raum FernerRaum() { Raum b = null, weit = null; float best = float.MaxValue, w = -1; foreach (var r in Ha.raeume) { if (!Offen(r)) continue; float d = Flach(r.Mitte, Sp.transform.position); if (d > w) { w = d; weit = r; } if (d > 30 && d < best) { best = d; b = r; } } return b ?? weit; }

        public GegnerD Rolle(string rolle) { var d = Daten.I.Rolle(rolle, S.Ge.feinde); return d == null || d.id == "dachschuetze" && S.DaecherLeer ? Daten.I.Rolle("springer", S.Ge.feinde) : d; }
        public static bool Lebt(Gegner g) => g && !g.tot && !g.friedlich;
        public static int Lebende(GegnerD d) { int n = 0; foreach (var g in Gegner.Alle) if (Lebt(g) && g.d == d) n++; return n; }
        public static Gegner Naechster(GegnerD d) { Gegner b = null; float best = float.MaxValue; foreach (var g in Gegner.Alle) { if (!Lebt(g) || g.d != d) continue; float w = Flach(g.transform.position, Sp.transform.position); if (w < best) { best = w; b = g; } } return b; }
        /// Sorgt dafür, dass immer genug von einer Rolle da sind. Nach dem Sieg kommen sie als Nachhut, wenige zugleich.
        public void Nachschub(GegnerD d, int noch, GegnerD herrin = null)
        {
            if (noch <= 0 || S.Endkampf) return; int da = 0; foreach (var g in Gegner.Alle) if (Lebt(g) && g.d == d && (herrin == null || Lebt(g.herrin))) da++; bool nachhut = S.Gesiegt; if (da >= Mathf.Min(noch, nachhut ? 4 : 8)) return; int n = Mathf.Clamp(noch - da, 1, herrin != null ? 5 : 4); if (d.rudel <= 1) n = Mathf.Min(n, 2);
            var r = nachhut ? null : FernerRaum(); var o = nachhut ? Ringplatz(Sp.transform.position, 9) : Ha.FreierOrt(r, 2.5f); Gegner fuehrt = null; if (herrin != null) fuehrt = Stelle(herrin, o, r); for (int i = 0; i < n; i++) { var g = Stelle(d, S.Beisammen(o, 1 + n * .35f), r); g.herrin = fuehrt; }
        }
        /// r = null: kommt sofort auf den Helden zu
        public static Gegner Stelle(GegnerD d, Vector3 p, Raum r, EliteD e = null) { var g = Gegner.Setze(d, p, r, e); S.Gegnerzahl++; if (r == null) { Wirkung.Rauch(p + Vector3.up * .5f, new Color(.30f, .26f, .24f, .6f), 6, .5f, 1.5f); g.Wecke(); } return g; }
        public static Vector3 Ringplatz(Vector3 um, float r) { for (int i = 0; i < 24; i++) { float a = Random.value * 6.283f, w = r * Random.Range(.8f, 1.1f) * (i < 14 ? 1 : .6f); var p = um + new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)) * w; if (Steht(p) && Ha.gitter.Sicht(um, p)) return p; } return Stehplatz(um, r * .5f); }
    }
}
