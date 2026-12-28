using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Eine laufende Aufgabe. Zehn Arten (docs/19, Abschnitt 6), jede einmal gebaut und nur über Daten gefüllt. Der Stand steht im Held und überlebt die Halle, wo das Sinn hat.
    public abstract class Questaufgabe
    {
        protected Klassenquest q; public AufgabeD a { get; private set; } public bool Fertig { get; protected set; } public Vector3? Ziel { get; protected set; } string hinweis = ""; float sagT;
        readonly List<GameObject> dinge = new(); readonly List<object> zeichen = new();
        protected static Spiel S => Spiel.I; protected static Held H => Spiel.I.held; protected static Spieler Sp => Spiel.I.spieler; protected static Hallen Ha => Spiel.I.hallen; protected static Vector3 Hier => Spiel.I.spieler.transform.position;
        protected static float Weit(Vector3 a, Vector3 b) => Klassenquest.Flach(a, b);

        public static Questaufgabe Neu(Klassenquest q, AufgabeD a)
        {
            Questaufgabe n = a.art switch { "erschlage" => new Erschlage(), "trage" => new Trage(), "halte" => new Halte(), "rede" => new Rede(), "finde" => new Finde(), "bestehe" => new Bestehe(), "zweikampf" => new Zweikampf(), "geleite" => new Geleite(), "wirke" => new Wirke(), "verschone" => new Verschone(), _ => throw new Exception("Aufgabenart unbekannt: " + a.art) };
            n.q = q; n.a = a; return n;
        }
        /// Zahl für die Anzeige und wie viel verlangt ist
        public virtual int Zeigt => H.questStand; public virtual int Von => a.zahl; public virtual string Einheit => "";
        /// Zweite Zeile unter dem Ziel: was jetzt gerade zu tun ist
        public string Hinweis { get => hinweis; protected set { if (hinweis == value) return; hinweis = value; q.Neu(); } }
        protected int Da { get => H.questStand; set { if (H.questStand == value) return; H.questStand = value; q.Neu(); } }
        /// Einer mehr. Merkt sich den Stand und beendet die Aufgabe, wenn es genug sind.
        protected void Mehr(Vector3 wo) { if (Fertig) return; Da++; S.ui.Zahl(wo + Vector3.up * 1.6f, $"{Da} / {Von}", Klassenquest.Farbe, false); if (Da >= Von) Fertig = true; }
        /// Sagt etwas, aber nicht ununterbrochen
        protected void Sag(string t) { if (q.Uhr < sagT) return; sagT = q.Uhr + 4; S.ui.Hinweis(t); }
        protected void Behalte(GameObject g) => dinge.Remove(g);
        protected GameObject Merk(GameObject g) { dinge.Add(g); return g; } protected object Zeichne(Zeichen z, Vector3 p, float r, float hell, float lang = 0) { var o = Wirkung.Zeichne(z, p, r, Klassenquest.Farbe * hell, 1, 0, 0, lang, null, true); zeichen.Add(o); return o; }
        protected void Raeume() { foreach (var g in dinge) if (g) { g.SetActive(false); UnityEngine.Object.Destroy(g); } dinge.Clear(); foreach (var z in zeichen) Wirkung.Ende(z); zeichen.Clear(); }

        public abstract void Beginne(); public virtual void Takt(float dt) { } public virtual void Ende() => Raeume();
        public virtual void Besiegt(Gegner g) { } public virtual void Befreit(Gegner g) { } public virtual bool Rettung(Gegner g) => false; public virtual void Treffer(Faehigkeit f, Gegner g, bool tot) { } public virtual void Gewirkt(Faehigkeit f, Vector3 ort) { } public virtual void Getroffen() { }
        /// Etwas ist geschehen, das „bestehe“ verbieten kann: flasche, ausweichen, treffer, rast, toeten, grundangriff
        public virtual void Bruch(string was) { }
        /// Der Held ist gefallen und steht wieder · der Endkampf beginnt · der Endgegner fiel
        public virtual void Gefallen() { } public virtual void Pause() { } public virtual void Sieg() { }

        /// Baut hin, woran man arbeitet: ein Zauberstück, ein Bauteil der Halle oder jemanden, der dort kniet.
        protected static GameObject Baue(string form, Vector3 p, float gross = 1)
        {
            var o = new GameObject(form); o.transform.SetParent(Ha.transform, false); o.transform.position = p; string t = form == "feuer" ? "Feuerbecken" : form == "netz" ? "Netz" : form.StartsWith("teil:") ? form.Substring(5) : ""; if (t != "") { t = Bestand.I.Name(S.Ge.vorsilbe, t); if (!Array.Exists(Bestand.I.teile, x => x.name == t)) t = ""; }
            if (t != "") Bestand.Stelle(t, Vector3.zero, Random.value * 360, o.transform, form == "teil:Grab" ? .8f : 1); else if (form.StartsWith("figur:")) Questfigur.Zieh(form.Substring(6), o.transform, true); else { if (form is "feuer" or "netz") form = "kristall"; if (form.StartsWith("teil:") || form == "") form = "stein"; float g = form is "stein" or "holz" ? .55f : .7f; Koerper.Stelle(o.transform, form, Vector3.up * (form is "stein" or "holz" ? .25f : .6f), Quaternion.Euler(form == "fackel" ? -90 : 0, Random.value * 360, 0), g * gross, Klassenquest.Farbe); }
            return o;
        }
        /// Verteilt n Stellen auf die Räume, die nahen zuerst, jede in einem anderen Raum, solange es genug gibt
        protected List<Vector3> Verteilt(int n)
        {
            var l = new List<Vector3>(); var r = q.Raeume(); int schritt = Mathf.Max(1, r.Count / Mathf.Max(1, n)); for (int i = 0; i < n; i++) { var raum = r[i * schritt % r.Count]; var p = Ha.FreierOrt(raum, 3); for (int k = 0; k < 20 && (l.Any(x => Weit(x, p) < 3.5f) || Ding.Alle.Any(d => Weit(d.transform.position, p) < 2)); k++) p = Ha.FreierOrt(raum, 2.5f); l.Add(p); } return l;
        }
    }

    /// Ein Ding, das zu einer Aufgabe gehört.
    public class Questding : Ding
    {
        public string text; public Action<Questding> tu; public bool zu; public override string Text => text; public override bool Nutzbar => !zu; public override void Nutze(Spieler s) => tu?.Invoke(this);
        public static Questding An(GameObject o, string text, Action<Questding> tu, float griff = 1) { var d = o.AddComponent<Questding>(); d.text = text; d.tu = tu; d.griff = griff; return d; }
    }

    // ================================================================ erschlage
    class Erschlage : Questaufgabe
    {
        const float NahBis = 3.4f; GegnerD d; float takt; Gegner offen; readonly Dictionary<Gegner, float> mit = new(); string element;
        public override void Beginne() { d = q.Rolle(a.rolle); element = a.wie == "zustand" ? Array.Find(Daten.I.elemente, e => e.zustand == a.womit)?.id : null; Hinweis = a.wie switch { "nah" => "Nur aus der Nähe", "ruecken" => "Nur von hinten", "anlauf" => "Nur mit Anlauf", "konter" => "Gleich nach dem Ausweichen", "diener" => "Ein Helfer muss mitgetroffen haben", "gestalt" => "Nur in der Gestalt", "zustand" => $"Nur mit {a.womit}", _ => "" }; if (Da >= Von) Fertig = true; }
        public override void Takt(float dt) { if ((takt -= dt) > 0) return; takt = 1.5f; q.Nachschub(d, Von - Da); var g = Klassenquest.Naechster(d); Ziel = g ? g.transform.position : null; if (mit.Count > 40) mit.Clear(); }
        bool Zaehlt(Gegner g) => a.wie switch
        {
            "nah" => Weit(g.transform.position, Hier) - g.radius < NahBis, "ruecken" => Vector3.Angle(g.transform.forward, Hier - g.transform.position) > 100, "anlauf" => q.Anlauf >= 4, "konter" => q.Uhr - q.Ausgewichen <= 2,
            "diener" => mit.TryGetValue(g, out float t) && q.Uhr - t < 6, "gestalt" => q.InGestalt, "zustand" => mit.ContainsKey(g) && q.Uhr - mit[g] < 3 || Traegt(g), _ => true
        };
        bool Traegt(Gegner g) => element switch { "feuer" => g.brandT > 0, "eis" => g.frostT > 0, "sturm" or "dunkel" => g.schockT > 0, "licht" => g.blendT > 0, "gewebe" => g.fesselT > 0, "erde" => g.wankT > 0, _ => false };
        public override void Treffer(Faehigkeit f, Gegner g, bool tot) { if (g.d != d || !(a.wie == "diener" ? f.art == "diener" : element != null && f.element == element)) return; mit[g] = q.Uhr; if (tot && offen == g) { offen = null; Mehr(g.transform.position); } }
        // Der Treffer, der tötet, meldet sich erst nach dem Tod. Bis dahin bleibt der Fall offen.
        public override void Besiegt(Gegner g) { if (g.d != d) return; offen = null; if (Zaehlt(g)) Mehr(g.transform.position); else offen = g; }
        public override void Befreit(Gegner g) { if (g.d == d && a.wie == "") Mehr(g.transform.position); }
    }

    // ================================================================ verschone
    class Verschone : Questaufgabe
    {
        GegnerD d, herrin; float takt; bool Leben => a.weg == "leben";
        public override void Beginne() { d = q.Rolle(a.rolle); if (!Leben) herrin = Daten.I.Gegner(d.herrin) ?? q.Rolle("herrin"); Hinweis = Leben ? "Unter einem Viertel ihres Lebens lassen sie los" : $"Zuerst: {herrin.name}"; if (Da >= Von) Fertig = true; }
        public override void Takt(float dt)
        {
            if ((takt -= dt) > 0) return; takt = 1.5f; q.Nachschub(d, Von - Da, herrin); if (Leben) { var g = Klassenquest.Naechster(d); Ziel = g ? g.transform.position : null; return; }
            Gegner b = null; float best = float.MaxValue; foreach (var g in Gegner.Alle) { if (!Klassenquest.Lebt(g) || g.d != d || !Klassenquest.Lebt(g.herrin)) continue; float w = Weit(g.herrin.transform.position, Hier); if (w < best) { best = w; b = g.herrin; } } Ziel = b ? b.transform.position : null;
        }
        /// Manche Herrinnen halten die Ihren nicht von selbst. Hier zählt ihr Fall trotzdem.
        public override void Besiegt(Gegner g) { if (Leben || g.d.schirm) return; foreach (var x in Gegner.Alle.ToArray()) if (x.herrin == g && Klassenquest.Lebt(x)) x.Lass(); }
        public override void Befreit(Gegner g) { if (g.d == d) Mehr(g.transform.position); }
        public override bool Rettung(Gegner g) { if (!Leben || g.d != d || g.friedlich) return false; g.leben = 1; g.Lass(); return true; }
        public override void Treffer(Faehigkeit f, Gegner g, bool tot) { if (Leben && !tot && g.d == d && Klassenquest.Lebt(g) && g.leben <= g.maxLeben * .25f) g.Lass(); }
    }

    // ================================================================ halte
    class Halte : Questaufgabe
    {
        Vector3 mitte; string gefahr; float zeit, wacht = 1; int welle; bool begonnen; Transform wer; Figur figur; readonly List<Gegner> da = new();
        public override int Von => Mathf.RoundToInt(a.sekunden); public override string Einheit => " s";
        public override void Beginne()
        {
            var r = q.Kampfplatz(); mitte = Klassenquest.Stehplatz(r.Mitte, 0); Ziel = mitte; Da = 0; Zeichne(Zeichen.Siegel, mitte, a.radius, .9f); Zeichne(Zeichen.Strahl, mitte, .5f, .7f, 5);
            var o = Merk(a.figur != "" ? new GameObject(a.schutz) : Baue(a.schutz.Contains("Feuer") ? "feuer" : a.schutz.Contains("Lampe") ? "laterne" : a.schutz.Contains("Trommel") ? "holz" : "stein", mitte)); o.transform.SetParent(Ha.transform, false); o.transform.position = mitte; wer = o.transform; if (a.figur != "") figur = Questfigur.Zieh(a.figur, wer, true); if (a.schutz.Contains("Feuer")) Wirkung.Flamme(wer, Vector3.up * .5f, .8f); Hinweis = "Geh in den Kreis";
        }
        public override void Takt(float dt)
        {
            bool drin = Weit(Hier, mitte) <= a.radius; if (!begonnen) { if (!drin) return; begonnen = true; Ton.Spiele("Horn", mitte, .6f); S.ui.Hinweis("Sie kommen"); }
            if (welle < a.wellen && zeit >= a.sekunden * welle / a.wellen) Welle(); for (int i = da.Count - 1; i >= 0; i--) if (!Klassenquest.Lebt(da[i])) da.RemoveAt(i);
            int nah = 0; foreach (var g in Gegner.Alle) if (g && g.wach && Klassenquest.Lebt(g) && Weit(g.transform.position, mitte) < 2.2f) nah++; wacht = nah > 0 ? wacht - Mathf.Min(nah, 3) * .05f * dt : Mathf.Min(1, wacht + .02f * dt);
            if (wacht <= 0) { S.ui.Hinweis("Zu spät. Noch einmal von vorn."); Ton.Spiele("Getroffen", mitte); Zurueck(); return; } if (drin) { zeit += dt; Da = Mathf.Min((int)zeit, Von); } Hinweis = !drin ? "Zurück in den Kreis, sonst steht die Zeit" : wacht < .5f ? gefahr ??= $"In Gefahr: {a.schutz}" : ""; if (zeit >= a.sekunden) Fertig = true;
        }
        void Welle()
        {
            int n = 4 + Mathf.Min(welle, 3); welle++; if (welle > 1) S.ui.Hinweis(welle == a.wellen ? "Die letzte Welle" : $"Die {welle}. Welle"); Ton.Spiele("Trommel", mitte, .5f); var d = S.Questfeind(); for (int i = 0; i < n; i++) { if (da.Count >= 12) return; da.Add(Klassenquest.Stelle(i == n - 1 ? q.Rolle(welle % 2 == 0 ? "springer" : "fern") : d, Klassenquest.Ringplatz(mitte, a.radius + 4.5f), null)); }
        }
        void Zurueck() { foreach (var g in da) if (g) { g.gameObject.SetActive(false); UnityEngine.Object.Destroy(g.gameObject); S.Gegnerzahl--; } da.Clear(); zeit = 0; welle = 0; wacht = 1; begonnen = false; Da = 0; Hinweis = "Geh in den Kreis"; }
        public override void Gefallen() => Zurueck(); public override void Pause() => Zurueck();
    }

    // ================================================================ rede
    class Rede : Questaufgabe
    {
        readonly List<Questfigur> leute = new(); bool geschwiegen;
        public override void Beginne()
        {
            Da = 0; for (int i = 0; i < a.leute.Length; i++) { int n = i; leute.Add(Questfigur.Stelle(a.leute[i].figur, a.leute[i].name.Contains("friert"), Klassenquest.Stehplatz(Ha.start, 3.4f + i * .4f), $"Ansprechen: {a.leute[i].name}", () => Hoere(n))); Merk(leute[i].gameObject); } Zeige();
        }
        void Zeige() { Ziel = null; for (int i = 0; i < leute.Count; i++) if (leute[i] && leute[i].Nutzbar) { Ziel = leute[i].transform.position; return; } }
        void Hoere(int n)
        {
            var p = a.leute[n]; if (n == a.leute.Length - 1 && Da < n) { S.ui.Hinweis("Zuerst die anderen"); return; } var l = new List<Oberflaeche.Antwort> { new(p.antwort) }; if (p.schweigen && !geschwiegen) l.Add(new("Die Antwort verweigern"));
            S.ui.Frage(p.name, p.worte, l.ToArray(), k => { if (!leute[n]) return; if (k == 1) geschwiegen = true; leute[n].Verstumme(); Mehr(leute[n].transform.position); Zeige(); }, p.name);
        }
        /// Wer gesprochen hat, bleibt noch stehen.
        public override void Ende() { }
    }

    // ================================================================ finde und wirke
    abstract class Stellen : Questaufgabe
    {
        protected readonly List<Questding> stellen = new(); float takt;
        protected void Verteile(string form, string text, Action<Questding> tu) { if (Da >= Von) { Fertig = true; return; } foreach (var p in Verteilt(Von - Da)) { var o = Merk(Baue(form, p)); stellen.Add(Questding.An(o, text, tu)); } }
        protected void Erledige(Questding d) { d.zu = true; stellen.Remove(d); Mehr(d.transform.position); Ton.Spiele("Segen", d.transform.position, .5f); Wirkung.Glut(d.transform.position + Vector3.up * .5f, Klassenquest.Farbe, 14, .4f, .5f, .8f, 2); }
        protected Questding Nah { get; private set; }
        public override void Takt(float dt) { if ((takt -= dt) > 0) return; takt = .3f; Nah = null; float best = float.MaxValue; foreach (var s in stellen) { float w = Weit(s.transform.position, Hier); if (w < best) { best = w; Nah = s; } } Ziel = Nah && Zeigbar(best) ? Nah.transform.position : null; }
        protected virtual bool Zeigbar(float weit) => true;
    }
    class Finde : Stellen
    {
        float ruf; readonly Dictionary<Questding, List<object>> glanz = new();
        public override void Beginne()
        {
            Verteile(string.IsNullOrEmpty(a.form) ? "stein" : a.form, "Ansehen", Nimm); foreach (var s in stellen) { var p = s.transform.position; var l = glanz[s] = new List<object>(); l.Add(Zeichne(Zeichen.Schein, p, 1.1f, a.hinweis == "licht" ? .8f : .35f)); if (a.hinweis == "licht") l.Add(Zeichne(Zeichen.Strahl, p, .3f, .9f, 3.5f)); if (a.hinweis == "spur") Spur(s); }
            Hinweis = a.hinweis switch { "klang" => "Hör hin. Es klopft, wo du suchen musst.", "spur" => "Folge den Zeichen am Boden", _ => "Achte auf den Schimmer" };
        }
        /// Abdrücke auf den letzten zwanzig Metern des Weges
        void Spur(Questding s) { var w = Ha.gitter.Weg(Hier, s.transform.position, .4f); if (w == null) return; float weit = 0; var vor = s.transform.position; for (int i = w.Count - 1; i >= 0 && weit < 20; i--) { var hin = w[i] - vor; hin.y = 0; float l = hin.magnitude; for (float t = 1.5f; t < l && weit < 20; t += 1.5f, weit += 1.5f) Koerper.Stelle(s.transform, "stein", s.transform.InverseTransformPoint(vor + hin / l * t + Quaternion.Euler(0, 90, 0) * hin / l * (((int)(weit / 1.5f) & 1) == 0 ? .16f : -.16f) + Vector3.up * .03f), Quaternion.LookRotation(hin), .13f, Klassenquest.Farbe); vor = w[i]; } }
        protected override bool Zeigbar(float weit) => a.hinweis != "klang" || weit < 14;
        public override void Takt(float dt)
        {
            base.Takt(dt); if (!Nah) return; float w = Weit(Nah.transform.position, Hier); if (w < 1.4f && !Klassenquest.Bedraengt(Hier, 7)) { Nimm(Nah); return; }
            if (a.hinweis != "klang" || (ruf -= dt) > 0) return; ruf = 1.8f; if (w < 32) { Ton.Spiele("Hammer", Nah.transform.position, Mathf.Lerp(.9f, .12f, w / 32)); if (w < 16) Wirkung.Zeichne(Zeichen.Welle, Nah.transform.position, 1.8f, Klassenquest.Farbe * .8f, .7f); }
        }
        void Nimm(Questding d) { if (!stellen.Contains(d)) return; if (glanz.TryGetValue(d, out var l)) foreach (var z in l) Wirkung.Ende(z); Erledige(d); if (a.form == "tuch" || a.form == "holz") d.gameObject.SetActive(false); }
    }
    class Wirke : Stellen
    {
        const float Dauer = 1.2f; string element = ""; Questding haelt; float t;
        public override void Beginne() { if (a.mit.StartsWith("element:")) element = a.mit.Substring(8); Verteile(a.form, element == "" ? "Hand anlegen" : $"{Daten.I.ElementVon(element).name} darauf richten", Greife); foreach (var s in stellen) Zeichne(Zeichen.Schein, s.transform.position, 1.2f, .5f); Hinweis = element == "" ? "Berühre es und bleib stehen" : $"Triff es mit {Daten.I.ElementVon(element).name}"; }
        void Greife(Questding d) { if (element != "") { S.ui.Hinweis(Hinweis); return; } if (Klassenquest.Bedraengt(Hier, 6)) { S.ui.Hinweis("Nicht, solange sie so nah sind"); return; } haelt = d; t = 0; Wirkung.Zeichne(Zeichen.Siegel, d.transform.position, 1.5f, Klassenquest.Farbe * 1.3f, Dauer); }
        public override void Takt(float dt) { base.Takt(dt); if (!haelt) return; if (Weit(haelt.transform.position, Hier) > 3.6f) { haelt = null; S.ui.Hinweis("Du hast zu früh losgelassen"); return; } if ((t += dt) < Dauer) return; var d = haelt; haelt = null; Vollende(d); }
        public override void Getroffen() { if (haelt) t = 0; }
        void Vollende(Questding d) { Erledige(d); if (a.form == "feuer") Wirkung.Flamme(d.transform, Vector3.up * .9f, .9f); else if (a.form is "netz" or "teil:Kokon") d.gameObject.SetActive(false); }
        /// Trifft der Zauber die Stelle? Gerechnet nach Reichweite, Richtung und Sicht, denn eine Feuerstelle ist kein Feind.
        public override void Gewirkt(Faehigkeit f, Vector3 ort)
        {
            if (element == "" || f.element != element) return; var r = ort - Hier; r.y = 0; if (r.sqrMagnitude < .01f) r = Sp.blick; float weit = Mathf.Max(4, f.reichweite + 1.5f);
            for (int i = stellen.Count - 1; i >= 0; i--) { var d = stellen[i]; var hin = d.transform.position - Hier; hin.y = 0; bool dort = Weit(ort, d.transform.position) < 2.2f + f.radius; if (hin.magnitude > weit && !dort || !Ha.gitter.Sicht(Hier, d.transform.position)) continue; if (dort || hin.magnitude < 1.6f || Vector3.Angle(r, hin) < Mathf.Max(16, f.winkel * .5f)) { Vollende(d); return; } }
        }
    }

    // ================================================================ trage
    class Trage : Questaufgabe
    {
        const int Haelt = 3; Questding stueck; Transform getragen; Vector3 quelle, ziel; int treffer; Werte gebremst; float weck; bool Traegt => getragen; string Ort => a.nach == "schrein" ? "zum nächsten Licht" : a.nach == "tor" ? "zum Tor" : "in die Zuflucht";
        public override void Beginne()
        {
            if (Da >= Von) { Fertig = true; return; } Raum r = null; float best = float.MaxValue; var zuflucht = Ha.start; foreach (var x in q.Raeume()) { float w = Weit(x.Mitte, Hier) + (Weit(x.Mitte, a.nach == "tor" ? Ha.tor.transform.position : zuflucht) < 18 ? 60 : 0) + (x.art == Raumart.Kampf ? 0 : 25); if (w < best) { best = w; r = x; } }
            quelle = Ha.FreierOrt(r, 3); if (a.nach == "schrein") { ziel = zuflucht; best = float.MaxValue; foreach (var s in Ha.schreine) { float w = Weit(s.transform.position, quelle); if (w > 12 && w < best) { best = w; ziel = s.transform.position; } } } else ziel = a.nach == "tor" ? Ha.tor.transform.position : zuflucht; Lege();
        }
        void Lege() { Raeume(); getragen = null; Bremse(false); treffer = 0; var o = Merk(Baue(a.form, quelle, 1.2f)); stueck = Questding.An(o, $"Aufheben: {a.was}", _ => Nimm()); Zeichne(Zeichen.Siegel, quelle, 1.3f, .9f); Zeichne(Zeichen.Strahl, quelle, .4f, .8f, 4); Ziel = quelle; Hinweis = $"Heb es auf: {a.was}"; }
        void Nimm()
        {
            if (Traegt) return; if (Klassenquest.Bedraengt(Hier, 6)) { S.ui.Hinweis("Nicht, solange sie so nah sind"); return; } Raeume(); var o = Merk(Baue(a.form, Hier)); getragen = o.transform; getragen.SetParent(Sp.transform, false); getragen.localPosition = Vector3.zero; Zeichne(Zeichen.Siegel, ziel, 3, 1); Zeichne(Zeichen.Strahl, ziel, .6f, .9f, 6); Ton.Spiele("Aufheben", Hier); Ziel = ziel; Zeigen();
        }
        void Zeigen() => Hinweis = $"Bring es {Ort}" + a.last switch { "langsam" => ". Es ist schwer.", "ohne_ausweichen" => ". Ausweichen geht nicht.", "lockt" => ". Sie sehen es von weitem.", "zerbrechlich" => $". Hält noch {Haelt - treffer} Treffer aus.", _ => "" };
        /// Schwere Last. Wird der Held neu gerechnet, gilt sie auch für die neuen Werte.
        void Bremse(bool an) { if (an) { if (ReferenceEquals(gebremst, Sp.w)) return; gebremst = Sp.w; Sp.w["lauf"] -= .3f; } else { if (gebremst != null && Sp && ReferenceEquals(gebremst, Sp.w)) Sp.w["lauf"] += .3f; gebremst = null; } }
        public override void Takt(float dt)
        {
            if (!Traegt) return; var rueck = Sp.figur.transform; getragen.position = Hier + rueck.forward * .42f + Vector3.up * .55f; getragen.rotation = rueck.rotation;
            if (a.last == "langsam") Bremse(true); else if (a.last == "ohne_ausweichen") Sp.ausweichT = Mathf.Max(Sp.ausweichT, .2f); else if (a.last == "lockt" && (weck -= dt) <= 0) { weck = 1; for (int i = 0; i < Gegner.Alle.Count; i++) { var g = Gegner.Alle[i]; if ((!g.wach || g.Ahnungslos) && !g.tot && Weit(g.transform.position, Hier) < 20) g.Wecke(); } }
            if (Weit(Hier, ziel) > 3.6f) return; getragen = null; Bremse(false); Ton.Spiele("Segen", ziel, .6f); Mehr(Hier); if (!Fertig) Lege();
        }
        public override void Getroffen() { if (!Traegt || a.last != "zerbrechlich") return; if (++treffer < Haelt) { Zeigen(); return; } Ton.Spiele("Urne", Hier); Wirkung.Splitter(Hier + Vector3.up, Klassenquest.Farbe, 14, 5); S.ui.Hinweis("Zerbrochen. Dort, wo du es gefunden hast, ist noch eines."); Lege(); }
        public override void Gefallen() { if (Traegt) Lege(); } public override void Pause() { if (Traegt) Lege(); } public override void Ende() { Bremse(false); base.Ende(); }
    }

    // ================================================================ bestehe
    class Bestehe : Questaufgabe
    {
        const int Streckenraeume = 4; Raum raum; bool verdorben; Vector3 herein; float takt; readonly HashSet<Raum> gewesen = new(); bool Strecke => a.umfang == "strecke"; bool Durch => a.ohne == "toeten"; public override int Von => Strecke ? Streckenraeume : a.zahl;
        static string Wort(string o) => o switch { "flasche" => "aus der Flasche zu trinken", "ausweichen" => "auszuweichen", "treffer" => "getroffen zu werden", "rast" => "zu rasten", "toeten" => "jemanden zu töten", _ => "den Grundangriff zu benutzen" };
        public override void Beginne() { if (Strecke) Da = 0; if (Da >= Von) Fertig = true; Ruhig(); }
        void Ruhig() => Hinweis = $"{(Strecke ? "Vier Räume hintereinander" : Durch ? "Durchquere einen Raum" : "Räume einen Raum")}, ohne {Wort(a.ohne)}";
        /// Sind in diesem Raum noch Feinde?
        static bool Voll(Raum r, bool wach = false) { foreach (var g in Gegner.Alle) if (Klassenquest.Lebt(g) && g.raum == r && (g.wach || !wach)) return true; return false; }
        public override void Takt(float dt)
        {
            var hier = Klassenquest.RaumBei(Hier);
            if (raum == null) { if (hier != null && !gewesen.Contains(hier) && Voll(hier, true)) { raum = hier; verdorben = false; herein = Hier; Hinweis = $"Jetzt gilt es: ohne {Wort(a.ohne)}"; } }
            else if (Durch) { if (hier != raum) { bool gut = !verdorben && Weit(Hier, herein) >= 8; if (verdorben || gut) gewesen.Add(raum); raum = null; Ruhig(); if (gut) Mehr(Hier); } }
            else if (!Voll(raum)) { gewesen.Add(raum); raum = null; Ruhig(); if (!verdorben) Mehr(Hier); }
            if ((takt -= dt) > 0) return; takt = 2; Raum b = null; float best = float.MaxValue; var alle = Ha.raeume; foreach (var r in alle) { if (r.art is Raumart.Zuflucht or Raumart.Mutter || gewesen.Contains(r) || !Voll(r)) continue; float w = Weit(r.Mitte, Hier); if (w < best) { best = w; b = r; } } Ziel = b?.Mitte;
            if (b != null || raum != null || S.Gesiegt) return; Raum fern = null; best = -1; foreach (var r in alle) { if (r.art is Raumart.Zuflucht or Raumart.Mutter || r == hier) continue; float w = Weit(r.Mitte, Hier); if (w > best) { best = w; fern = r; } } gewesen.Remove(fern); S.Questrudel(fern); S.Questrudel(fern);
        }
        public override void Bruch(string was)
        {
            if (was != a.ohne || Fertig) return; if (Strecke) { if (Da > 0 || raum != null) S.ui.Hinweis("Die Strecke beginnt von vorn"); Da = 0; } if (raum == null || verdorben) return; verdorben = true; Hinweis = "Dieser Raum zählt nicht mehr. Der nächste schon."; if (!Strecke) Sag(Hinweis);
        }
        /// Wer den Endgegner ohne Bruch schafft, hat die Strecke bestanden.
        public override void Sieg() { if (Strecke && Da > 0 && !verdorben) { Da = Von; Fertig = true; } }
        public override void Gefallen() { if (Strecke) Da = 0; if (raum != null) verdorben = true; }
    }

    // ================================================================ zweikampf
    class Zweikampf : Questaufgabe
    {
        const float Radius = 9; Vector3 mitte; Gegner er; bool begonnen; public override int Von => 1;
        public override void Beginne() { Da = 0; mitte = Klassenquest.Stehplatz(q.Kampfplatz().Mitte, 0); Bereit(); }
        void Bereit() { Raeume(); er = null; begonnen = false; Ziel = mitte; Zeichne(Zeichen.Siegel, mitte, 3, 1); Zeichne(Zeichen.Strahl, mitte, .5f, .9f, 5); Hinweis = $"Stell dich: {a.gegner}"; }
        public override void Takt(float dt)
        {
            if (!begonnen) { if (Weit(Hier, mitte) > 4) return; begonnen = true; Raeume(); Zeichne(Zeichen.Siegel, mitte, Radius, 1); er = Klassenquest.Stelle(q.Rolle(a.rolle), Klassenquest.Ringplatz(mitte, 5), null, new EliteD { id = "quest", name = "", text = "Nur ihr beide", farbe = "#5A5262" }); er.eigenname = a.gegner; S.ui.Anfuehrer(er); S.ui.Titelkarte(a.gegner, "Keiner von euch verlässt den Kreis"); Ton.Spiele("Horn", mitte, .7f); Hinweis = "Ihr seid allein im Kreis"; return; }
            Halt(Sp.transform); if (er && !er.tot && !er.friedlich) { Halt(er.transform); Ziel = er.transform.position; return; } if (!Fertig && !er) Bereit();
        }
        void Halt(Transform t) { var v = t.position - mitte; v.y = 0; if (v.magnitude > Radius) { var p = mitte + v.normalized * Radius; if (Ha.gitter.Frei(p)) t.position = p; } }
        void Gewonnen() { Da = 1; Fertig = true; }
        public override bool Rettung(Gegner g) { if (g != er || a.ende == "faellt" || g.friedlich) return false; Gewonnen(); g.Unterliegt(a.ende); return true; }
        public override void Besiegt(Gegner g) { if (g == er) Gewonnen(); }
        void Weg() { if (er) { er.gameObject.SetActive(false); UnityEngine.Object.Destroy(er.gameObject); S.Gegnerzahl--; } S.ui.Anfuehrer(null); Bereit(); }
        public override void Gefallen() { if (begonnen) Weg(); } public override void Pause() { if (begonnen) Weg(); }
    }

    // ================================================================ geleite
    class Geleite : Questaufgabe
    {
        Transform wer; Figur figur; Questding griff; Vector3 ziel; float leben, voll, takt; int gesagt = -9; bool sitzt = true, dabei; List<Vector3> weg; public override int Von => 1;
        public override void Beginne()
        {
            Da = 0; var r = q.Kampfplatz(16); var p = Klassenquest.Stehplatz(r.Mitte, 0); ziel = Ha.start; if (a.nach == "tor") ziel = Ha.tor.transform.position; else if (a.nach == "schrein") { float best = float.MaxValue; foreach (var s in Ha.schreine) { float w = Weit(s.transform.position, p); if (w > 12 && w < best) { best = w; ziel = s.transform.position; } } }
            var o = Merk(new GameObject(a.wen)); o.transform.SetParent(Ha.transform, false); o.transform.position = p; wer = o.transform; figur = Questfigur.Zieh(a.figur == "" ? "Bote" : a.figur, wer, true); griff = Questding.An(o, $"Mitnehmen: {a.wen}", _ => Auf()); voll = leben = a.leben; Ziel = p; Hinweis = $"Geh hin: {a.wen}"; Zeichne(Zeichen.Strahl, p, .5f, .9f, 5);
        }
        void Auf() { if (!sitzt) return; if (Klassenquest.Bedraengt(wer.position, 6)) { S.ui.Hinweis("Nicht, solange sie so nah sind"); return; } if (dabei) leben = voll * .5f; else { Zeichne(Zeichen.Strahl, ziel, .6f, .9f, 6); Zeichne(Zeichen.Siegel, ziel, 3, 1); } dabei = true; sitzt = false; griff.zu = true; figur.Lauf("Stehen"); Ton.Spiele("Segen", wer.position, .4f); }
        void Setz() { sitzt = true; leben = 0; griff.zu = false; griff.text = $"Aufhelfen: {a.wen}"; figur.Lauf("Lauern"); weg = null; gesagt = -9; Hinweis = $"Hilf auf: {a.wen}"; S.ui.Hinweis($"{a.wen} setzt sich"); }
        public override void Takt(float dt)
        {
            if (sitzt) { Ziel = wer.position; return; } Ziel = ziel; int nah = 0; bool angst = false; var p = wer.position; foreach (var g in Gegner.Alle) { if (!Klassenquest.Lebt(g) || !g.wach) continue; float w = Weit(g.transform.position, p); if (w < 7) angst = true; if (w < 2.6f + g.radius) nah++; }
            // leben ist in Prozent eines Helden gleicher Stufe: ein Feind nimmt sechs Prozent in der Sekunde, mehr als drei zugleich kommen nicht heran
            if (nah > 0) { leben -= Mathf.Min(nah, 3) * 6 * dt; if (leben <= 0) { Setz(); return; } } float ab = Weit(p, Hier); int stand = angst ? -1 : ab > 14 ? -2 : Mathf.CeilToInt(leben / voll * 10); if (stand != gesagt) { gesagt = stand; Hinweis = stand == -1 ? $"{a.wen} wartet, bis der Weg frei ist" : stand == -2 ? "Du bist zu weit voraus" : $"Leben {stand * 10} %"; }
            if (Weit(p, ziel) < 6 && ab < 9) { Da = 1; Fertig = true; return; } if (angst || ab < 2.4f) { figur.Lauf(angst ? "Lauern" : "Stehen"); weg = null; return; }
            if ((takt -= dt) <= 0) { takt = .5f; weg = Ha.gitter.Bahn(p, Hier, .4f) ? null : Ha.gitter.Weg(p, Hier, .4f); } var nach = Hier; if (weg != null) { while (weg.Count > 0 && Weit(weg[0], p) < .4f) weg.RemoveAt(0); if (weg.Count > 0) nach = weg[0]; }
            var r = nach - p; r.y = 0; if (r.sqrMagnitude < .01f) return; r.Normalize(); wer.position = Ha.gitter.Bewege(p, r * Mathf.Min(5.4f * dt, ab), .4f); wer.rotation = Quaternion.Slerp(wer.rotation, Quaternion.LookRotation(r), dt * 9); figur.Lauf("Laufen", 1.05f);
        }
        public override void Gefallen() { if (dabei && !sitzt) Setz(); } public override void Pause() { if (dabei && !sitzt) Setz(); }
        /// Am Ziel setzt er sich ans Licht und bleibt.
        public override void Ende() { if (!wer) { base.Ende(); return; } figur.Lauf("Lauern"); griff.zu = true; wer.name += " (angekommen)"; var o = wer; wer = null; Behalte(o.gameObject); base.Ende(); }
    }
}
