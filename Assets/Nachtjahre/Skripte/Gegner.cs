using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Nachtjahre
{
    /// Ein Feind: wartet, bis man nah ist, sucht über das Strömungsfeld, warnt vor schweren Schlägen.
    [Unity.Scripting.LifecycleManagement.AutoStaticsCleanup] public partial class Gegner : Wesen
    {
        public static readonly List<Gegner> Alle = new(); static readonly List<Gegner> treffer = new();
        public GegnerD d; public Figur figur; public Tier spinne; public bool wach, friedlich, anfuehrer; public EliteD elite; public string eigenname; public Gegner herrin; public Raum raum; protected float schaden, tatT, pause; float leer, seite, wegsein = -1; protected Vector3 blick = Vector3.back; bool sprung;
        protected Gitter G => Spiel.I.hallen.gitter; public override Vector3 Brust => transform.position + Vector3.up * (spinne ? spinne.Hoehe * .8f : 1.15f * transform.localScale.y);
        public string Name => eigenname ?? (elite != null ? $"{d.name} · {elite.name}" : d.name);

        public static IEnumerable<Gegner> In(Vector3 p, float r) { treffer.Clear(); foreach (var g in Alle) { if (g.tot || g.friedlich || !g.wach) continue; float x = g.transform.position.x - p.x, z = g.transform.position.z - p.z, q = r + g.radius; if (x * x + z * z < q * q) treffer.Add(g); } return treffer.ToArray(); }

        public static Gegner Setze(GegnerD d, Vector3 p, Raum r, EliteD elite = null)
        {
            var o = new GameObject(d.name); o.transform.SetParent(Spiel.I.hallen.transform, false); o.transform.position = p; var g = o.AddComponent<Gegner>(); g.Richte(d, r, elite); return g;
        }
        /// Grundhärte der Nachtwache, gemessen mit Bossprobe.cs. Alles Weitere kommt aus Nacht.cs.
        const float Endleben = 1.45f, Endschaden = 1.55f, Feindschaden = 1.2f;
        /// Feinabstimmung je Halle (1 bis 19): Leben und Schaden des Endgegners, damit keiner aus der Reihe fällt
        static readonly float[] Gangleben = { 1, 1, 1, 1, .85f, 1, .97f, 1, 1.5f, 1, 1, 1, 1, .78f, 1, 1.35f, 1, 1.15f, 1, 1.35f }, Gangschaden = { 1, 1, 1, 1.1f, .64f, 1.12f, .94f, 1, 1.2f, 1, 1, 1, 1, 1, 1, 1.3f, .9f, 1.2f, 1, 1.3f }; static float Gang(float[] g) => g[Mathf.Clamp(Spiel.I.held.halle, 0, g.Length - 1)];
        public void Umrechnen(float l, float s) { maxLeben *= l; leben *= l; schaden *= s; }
        protected void Richte(GegnerD da, Raum r, EliteD e)
        {
            d = da; raum = r; elite = e; int st = Spiel.I.Gefahr; maxLeben = d.leben * (1 + .23f * (st - 1)) * (elite != null ? 3.2f : 1); schaden = d.schaden * 1.25f * (1 + .13f * (st - 1)) * (elite != null ? 1.35f : 1); var nacht = Spiel.I.N; maxLeben *= nacht.leben * (d.verhalten == "end" ? Endleben * Gang(Gangleben) : 1); schaden *= nacht.schaden * (d.verhalten == "end" ? Endschaden * Gang(Gangschaden) : Feindschaden); ruestung = 4 * st * (elite?.id == "zaeh" ? 5 : 1); seite = Random.value < .5f ? -1 : 1;
            if (RichteGlas()) { }
            else if (d.figur is "Spinne" or "Krebs" or "Reisser" or "Troll" or "Echse" or "Drache" || Reittier) { float gr = d.groesse * (elite != null ? 1.3f : 1); var gf = elite != null ? Daten.Farbe(elite.farbe) : Farbe; bool reisser = d.figur == "Reisser"; spinne = reisser ? Reisser.Baue(transform, gr, gf) : Schuppig ? Echse.Baue(transform, gr, gf, d.id == "end") : d.figur == "Drache" ? Drache.Baue(transform, gr, gf, true) : d.figur == "Troll" ? Troll.Baue(transform, gr, gf) : Spinne.Baue(transform, gr, gf, d.figur == "Krebs", Reittier ? d.figur : null); radius = Mathf.Max(.42f, d.groesse * (reisser ? .72f : Schuppig ? .5f : 1.5f)); schwere = d.groesse * (Schuppig ? 1.4f : 3); }
            else { figur = Kleiderkammer.Zieh(d.figur, transform, elite == null); transform.localScale = Vector3.one * (elite != null ? 1.14f : 1); if (elite != null) figur.Hausfarbe(Daten.Farbe(elite.farbe)); radius = .45f; if (d.figur == "Orkin") Trommel(); if (d.figur == "OrkRednerin") Standarte(0, 1); if (d.figur == "Bannertraegerin") Standarte(0, 1.05f); if (d.figur == "Urgash") for (int i = -1; i < 2; i++) Standarte(i * 22, .92f); }
            if (elite != null) { anfuehrer = true; schwere *= 2; } leben = maxLeben; blick = Quaternion.Euler(0, Random.value * 360, 0) * Vector3.forward; pause = Random.Range(.2f, 1); RichteNetz(); RichteNacht(); Zeige(false); RichteMesser(); RichteWache();
        }
        protected Color Farbe => Daten.Farbe(d.farbe); public bool Ork => d.figur.StartsWith("Ork") || d.figur is "Skarg" or "Urgash" or "Goblin"; public bool Schuppig => d.figur == "Echse"; /// So viel Platz braucht der Leib zwischen Wänden. Reittiere ziehen die Beine ein, sonst klemmen sie zwischen Wagen und Tür.
        float Breite => Reittier ? Mathf.Min(radius * .8f, .7f) : radius * .8f;
        /// Spinnen mit eigenem Leib auf denselben acht Beinen
        bool Reittier => d.figur is "Reitspinne" or "Spiegelspinne" or "Spiegelkoenigin"; public bool Spinnentier => d.figur == "Spinne" || Reittier; /* Versunkene sind schon tot: sie ergeben sich nicht und zählen nicht als Elbenblut */ public bool Elb => !d.figur.StartsWith("Versunken") && ( d.figur.StartsWith("Taur") || d.figur == "Grubenvoegtin" || Gestalten.Kennt(d.figur) && !Nachtvolk); public bool Geist => d.figur is "Schemen" or "Klagende" or "Ertrunkener";
        /// Die Trommel hängt an der Hüfte und geht mit.
        void Trommel() { foreach (var t in figur.GetComponentsInChildren<Transform>()) if (t.name == "pelvis") { var o = Bestand.Stelle("U_Trommel", Vector3.zero, 0, figur.transform); o.transform.localPosition = new Vector3(-.24f, .98f, .30f); o.transform.localRotation = Quaternion.Euler(16, 0, 14); o.transform.SetParent(t, true); break; } }
        /// Stammeszeichen auf dem Rücken. Sie überragen jeden Haufen, damit man weiß, wen man zuerst zum Schweigen bringt.
        void Standarte(float neigung, float g) { foreach (var t in figur.GetComponentsInChildren<Transform>()) if (t.name == "spine_03") { var o = Bestand.Stelle("L_Standarte", Vector3.zero, 0, figur.transform, g); o.transform.localPosition = new Vector3(0, .95f, -.24f); o.transform.localRotation = Quaternion.Euler(-9, 0, neigung); o.transform.SetParent(t, true); break; } }
        void Verwehe() { Wirkung.Rauch(Brust, new Color(.55f, .72f, .82f, .5f), 9, .5f, 1.5f, 1.6f); Wirkung.Glut(Brust, new Color(.45f, .75f, 1f), 14, .5f, .35f, 1.4f, 2.2f); }
        void OnEnable() => Alle.Add(this); void OnDisable() { Alle.Remove(this); Verschwinde(); }
        bool sichtbar = true; void Zeige(bool an) { if (sichtbar == an) return; sichtbar = an; if (figur) figur.gameObject.SetActive(an); if (spinne) spinne.gameObject.SetActive(an); if (an && figur) figur.Lauf("Stehen"); }
        public void Wecke() { if (Gestoert_() || wach) return; if (fern) { if (Funk.Jetzt == Funk.Kreis.Held) Netz.Neu(Post.Bitte).B((int)Wunsch.Wecken).U(nr).Fest(); return; } wach = true; Zeige(!Heimlich); if (raum != null) foreach (var g in Alle) if (!g.wach && g.raum == raum && (g.transform.position - transform.position).sqrMagnitude < 90) g.Wecke(); }

        void Update()
        {
            float dt = Time.deltaTime; if (Spiel.I.Pausiert || dt <= 0 || !Sp) return; var p = transform.position; var zu = Sp.transform.position - p; zu.y = 0; float ab = zu.magnitude; if (fern && !tot && wegsein <= 0) { Fernschritt(dt, ab); return; } using var _kreis = Funk.In(tot || wegsein > 0 ? Funk.Kreis.Aus : Funk.Kreis.Welt);
            if (tot || friedlich) { if (wegsein > 0) { wegsein -= dt; if (gibtAuf > 0) { gibtAuf -= dt; if (gibtAuf <= 0) flieht = true; } else if (flieht) { Renne(dt, zu); if (wegsein <= .1f) Wirkung.Rauch(Brust, new Color(.34f, .30f, .22f, .5f), 5, .4f, 1.1f, .8f); } else if (wegsein < 1) transform.position += Vector3.down * dt * 1.1f; if (wegsein <= 0) Destroy(gameObject); } return; }
            if (Nebensache) { transform.position = stelle; return; }
            if (!wach) { Zeige(ab < 24 && !Heimlich); if (ab < Wachsicht && !Sp.tot && G.Sicht(Auge, Sp.transform.position)) Wecke(); return; }
            if (ab > 34 && d.verhalten is not ("docht" or "glocke")) { return; }
            Zustaende(dt); if (tot || stuerzt) return; if (dach) { VomDach(dt); return; } if (posten != null) { Wachgang(dt, ab); return; } Denke(dt, zu, ab);
        }

        protected virtual void Denke(float dt, Vector3 zu, float ab)
        {
            tatT -= dt; offenT -= dt; pause -= dt * (elite?.id == "rasch" ? 1.8f : 1); var p = transform.position; Vector3 v = Vector3.zero; if (tatT > 0 || Handlungsunfaehig || Sp.tot) { if (tatT <= 0) Ruh(); transform.position = G.Bewege(p, Rueckstoss(dt), Breite); Dreh(dt); return; }
            bool sicht = ab < 16 && G.Sicht(p, Sp.transform.position); float reich = d.reichweite * (elite != null ? 1.1f : 1) + Sp.radius; var r = ab > .01f ? zu / ab : blick; float licht = Spiel.I.ImSchreinlicht(p) ? .6f : 1; float tempo = d.tempo * licht * TempoFaktor * (elite?.id == "rasch" ? 1.25f : 1) * (blendT > 0 ? .5f : 1);
            if (Sp.Verborgen && ab > 2) { transform.position = G.Bewege(p, Rueckstoss(dt), Breite); Ruh(); return; } // wer verborgen ist, wird nicht verfolgt
            switch (d.verhalten)
            {
                case "weberin": if (Webt(dt, ab, sicht)) return; goto case "zauber";
                case "spiegel": Spiegelt(dt, p, r, ab, sicht, out v); break;
                case "glocke": if (Laeutet(dt, p, out v)) { if (v != Vector3.zero) break; Dreh(dt); return; } goto default;
                case "docht": if (ZumFeuer(dt, p, r, ab, reich, sicht, out v)) break; goto default;
                case "fern": case "zauber":
                    if (figur && figur.bogen) figur.zielen = sicht && ab < Fernsicht ? 1 : 0;
                    if (sicht && ab < Fernsicht) { blick = r; if (pause <= 0) Schuss(r, ab); else if (ab < 4.5f) v = -r; else v = Vector3.Cross(Vector3.up, r) * seite * .35f; if (Random.value < dt * .4f) seite = -seite; } else v = Weg(p, r, sicht, ab); break;
                case "sprung": if (sicht && pause <= 0 && ab < 7.5f && ab > 2.8f) { Sprung(r, ab); return; } goto default;
                case "tanz": if (Rinnentanz(dt, ab, sicht)) return; goto case "sprung";
                case "antreiber": if (Treibt(dt, r, ab, out v)) break; goto default;
                case "zaehl": if (TraegtEin(dt, ab, sicht)) { blick = r; return; } goto case "zauber";
                case "ruecken": if (ab <= reich && (ImRuecken || pause < -.7f)) { blick = r; if (pause <= 0) Hieb(r); } else v = Ruecken(p, r, sicht, ab); break;
                case "schatten": if (Schatten(dt, r, ab, sicht)) { Dreh(dt); return; } goto default;
                case "schild": if (Schildwache(dt, r, ab, sicht)) return; goto default;
                case "kette": if (Kettenwurf(r, ab, sicht)) { blick = r; return; } if (sicht && ab < 6) { blick = r; v = ab < 3.5f ? -r * .6f : Vector3.Cross(Vector3.up, r) * seite * .5f; if (Random.value < dt * .4f) seite = -seite; } else v = Weg(p, r, sicht, ab); break;
                case "stuetze": if (Balkenschlag(r, ab, sicht)) return; if (sicht && ab < 5) { blick = r; v = -r; } else v = sicht && ab < d.reichweite ? Vector3.Cross(Vector3.up, r) * seite * .4f : Weg(p, r, sicht, ab); break;
                case "lausch": if (Lauscht(dt, r, ab)) { Dreh(dt); return; } goto default;
                case "gift": if (Mischerin(r, ab, sicht)) return; if (sicht && ab < d.reichweite) { blick = r; v = ab < 5 ? -r : Vector3.Cross(Vector3.up, r) * seite * .5f; if (Random.value < dt * .4f) seite = -seite; } else v = Weg(p, r, sicht, ab); break;
                case "reigen": if (Reigenwurf(r, ab, sicht)) { blick = r; return; } if (sicht && ab < 7) { blick = r; v = (Vector3.Cross(Vector3.up, r) * seite + r * Mathf.Clamp(ab - 5, -1, 1) * .8f).normalized; if (Random.value < dt * .5f) seite = -seite; } else v = Weg(p, r, sicht, ab); break;
                case "dach": if (sicht && ab < 11) { blick = r; if (figur) figur.zielen = 1; if (pause <= 0) Schuss(r, ab); else v = ab < 4.5f ? -r : Vector3.Cross(Vector3.up, r) * seite * .35f; } else v = Weg(p, r, sicht, ab); break;
                default: if (ab <= reich) { blick = r; if (pause <= 0) Hieb(r); } else v = Weg(p, r, sicht, ab); break;
            }
            if (v.sqrMagnitude > .01f) { v = (v + Abstand(p) * 1.1f); v = v.normalized * Mathf.Min(1, v.magnitude) * tempo; if (d.verhalten is not ("fern" or "zauber" or "gift" or "reigen" or "dach" or "kette" or "stuetze" or "zaehl" or "weberin") || !sicht) blick = Vector3.Slerp(blick, v.normalized, dt * 9); } else v = Abstand(p) * tempo * .5f;
            transform.position = G.Bewege(p, v * dt + Rueckstoss(dt), Breite); Dreh(dt); if (figur) { if (v.magnitude > .7f) figur.Lauf(d.gang, Mathf.Clamp(v.magnitude / d.gangTempo, .5f, 1.9f)); else Ruh(); }
        }
        /// Ohne Trommel hält sie nichts: weg vom Helden, an den Böschungen entlang.
        bool flieht; float gibtAuf; void Renne(float dt, Vector3 zu) { var r = zu.sqrMagnitude > .1f ? -zu.normalized : blick; var p = transform.position; var n = G.Bewege(p, r * 6.6f * dt, radius); if ((n - p).magnitude < 2.5f * dt) n = G.Bewege(p, Vector3.Cross(Vector3.up, r) * seite * 6.6f * dt, radius); var b = n - p; if (b.sqrMagnitude > 1e-6f) blick = Vector3.Slerp(blick, b.normalized, dt * 9); transform.position = n; Dreh(dt); if (figur) figur.Lauf("Rennen", 1.1f); }
        void Ruh() { if (figur) figur.Lauf(d.ruhe); }
        protected void Dreh(float dt) { if (blick.sqrMagnitude < .01f) return; transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(blick), dt * 11); }
        Vector3 Weg(Vector3 p, Vector3 r, bool sicht, float ab) { if (sicht && G.Bahn(p, Sp.transform.position, .4f)) return r; var w = G.Richtung(p); return w; }
        Vector3 Abstand(Vector3 p) { Vector3 s = Vector3.zero; foreach (var g in Alle) { if (g == this || !g.wach || g.tot) continue; float x = p.x - g.transform.position.x, z = p.z - g.transform.position.z, q = radius + g.radius + .15f, l = x * x + z * z; if (l < q * q && l > 1e-5f) { l = Mathf.Sqrt(l); s += new Vector3(x, 0, z) / l * (q - l) / q * 1.6f; } } return s; }
        public void Schiebe(Vector3 v) => transform.position = G.Bewege(transform.position, v, Breite);

        bool Fehlt() => blendT > 0 && Random.value < .5f;
        void Hieb(Vector3 r)
        {
            pause = d.takt * Random.Range(.85f, 1.25f); tatT = .62f; if (figur) figur.Tat(Random.value < .5f ? "Schnitt" : "Schnitt2", .75f); if (spinne) spinne.Biss(.55f); float reich = d.reichweite + Sp.radius + .5f; bool fehl = Fehlt();
            Spiel.I.Spaeter(.32f, () => { if (!this || tot || friedlich || Handlungsunfaehig) return; Ton.Spiele(d.laut, transform.position, .5f); if (figur) Wirkung.Zeichne(Zeichen.Hieb, transform.position, d.reichweite + .6f, new Color(.9f, .35f, .4f) * 1.2f, .22f, transform.eulerAngles.y, 110); Jeder(() => { var zu = Sp.transform.position - transform.position; zu.y = 0; if (!fehl && zu.magnitude < reich && Vector3.Angle(blick, zu) < 70) Verletze(Hiebmal(), blick * 2); }); });
        }
        protected void Verletze(float mal, Vector3 stoss) { Sp.Treffe(new Schlag { schaden = schaden * mal * Random.Range(.9f, 1.1f) * (Spiel.I.ImSchreinlicht(Sp.transform.position) ? .75f : Heimgeher.ImSchein(Sp.transform.position) ? .9f : 1), element = d.element, von = this, stoss = stoss, zustand = .2f }); if (elite?.id == "netz" && Random.value < .5f) Zone.LegeFeind(Sp.transform.position, 1.8f, 3, schaden * .1f, new Color(.7f, .9f, .85f), true); }
        void Schuss(Vector3 r, float ab)
        {
            if (d.verhalten == "fern" && d.schuss == "feuer") { Brandtopf(); return; } pause = d.takt * Random.Range(.9f, 1.3f); tatT = .7f; bool web = d.verhalten is "zauber" or "zaehl" or "weberin"; bool bogen = figur && figur.bogen; if (figur && !bogen) figur.Tat(d.verhalten == "fern" ? "Stoss" : "Zauber", .7f); if (spinne) spinne.Biss(.6f); bool fehl = Fehlt(); var c = Farbe;
            if (d.schirm && Random.value < .3f) { Schirm(); return; }
            Spiel.I.Spaeter(.35f, () => { if (!this || tot || friedlich) return; var z = Sp.transform.position - transform.position; z.y = 0; z = Quaternion.Euler(0, fehl ? Random.Range(-35, 35) : 0, 0) * z.normalized; int n = web && elite != null ? 3 : 1; bool speer = (!spinne || Schuppig) && !web; if (spinne is Echse e) e.Wirf(); for (int i = 0; i < n; i++) Geschoss.WirfFeind(this, transform.position + Vector3.up * (spinne ? spinne.Hoehe : 1.4f) + z * .6f, Quaternion.Euler(0, (i - (n - 1) / 2f) * 16, 0) * z, schaden, web ? 9.5f : speer ? 14 : 8, c, string.IsNullOrEmpty(d.schuss) ? null : d.schuss, bogen ? .3f : .4f, speer); Ton.Spiele(web ? "Zauber_" + d.schuss : bogen ? "Bogen" : speer ? "Wurfspeer" : "Speien", transform.position, .6f); });
        }
        /// Ein Topf voll brennendem Fett, im hohen Bogen. Wo er zerspringt, brennt es weiter.
        void Brandtopf()
        {
            pause = d.takt * Random.Range(1f, 1.4f); tatT = .8f; if (figur) figur.Tat("Stoss", .75f); var q = Random.insideUnitCircle * (Fehlt() ? 3.5f : 1.1f); var ziel = Sp.transform.position + new Vector3(q.x, 0, q.y); if (!G.Frei(ziel)) ziel = Sp.transform.position; const float Flug = .8f; Wirkung.Zeichne(Zeichen.Warnkreis, ziel, 1.9f, new Color(1f, .34f, .14f), .35f + Flug);
            Spiel.I.Spaeter(.35f, () => { if (!this || tot || friedlich) return; var von = transform.position + Vector3.up * 1.7f; float s = 0; Ton.Spiele(d.id == "kohlenschwenker" ? "Rauchfass" : "Wurfspeer", von, .5f); Spiel.I.Jeden(Flug, dt => { s = Mathf.Min(1, s + dt / Flug); Wirkung.Glut(Vector3.Lerp(von, ziel, s) + Vector3.up * Mathf.Sin(s * Mathf.PI) * 2.6f, new Color(1f, .55f, .2f), 2, .07f, .55f, .3f, .3f); });
                Spiel.I.Spaeter(Flug, () => { if (!Spiel.I.InHalle) return; Ton.Spiele("Brandsatz", ziel, .7f); Wirkung.Glut(ziel + Vector3.up * .3f, new Color(1f, .5f, .16f), 16, .8f, .9f, .7f, 2); Wirkung.Splitter(ziel, new Color(.40f, .22f, .14f), 8, 4); Zone.LegeFeind(ziel, 1.9f, 3.2f, schaden * .28f, new Color(1f, .42f, .12f), false); Jeder(() => { var z = Sp.transform.position - ziel; z.y = 0; if (this && z.magnitude < 2) Verletze(.8f, z.normalized * 3); }); }); });
        }
        /// Priesterinnen heilen und schützen die Ihren
        void Schirm() { Ton.Spiele(Ork ? "Trommel" : d.id == "vorbeterin" ? "Vorgesang" : "Schirm", transform.position, .7f); Wirkung.Zeichne(Zeichen.Siegel, transform.position, 6, Farbe * 1.2f, 1); foreach (var g in Alle) if (g != this && !g.tot && g.wach && !g.friedlich && (g.transform.position - transform.position).magnitude < 6) { g.leben = Mathf.Min(g.maxLeben, g.leben + g.maxLeben * .25f); Wirkung.Glut(g.Brust, Farbe, 6, .4f, .7f, .6f); } }
        void Sprung(Vector3 r, float ab)
        {
            pause = d.takt * 1.8f; float warte = .5f; tatT = warte + .55f; blick = r; float weit = Mathf.Min(ab + .6f, 8); var von = transform.position; Wirkung.Zeichne(Zeichen.Warnbahn, von + r * weit / 2, .75f, new Color(1f, .22f, .18f), warte, Quaternion.LookRotation(r).eulerAngles.y, 0, weit / 2); if (figur) figur.Lauf("Lauern"); if (spinne) spinne.Ducke(warte); var traf = new HashSet<Kaempe>();
            Spiel.I.Spaeter(warte, () => { if (!this || tot || friedlich || Handlungsunfaehig) return; if (figur) figur.Tat("Sprung", .5f); if (spinne) spinne.Biss(.35f); Ton.Spiele("Sprung", transform.position, .7f); Spiel.I.Jeden(.32f, dt => { if (!this || tot) return; transform.position = G.Bewege(transform.position, r * weit / .32f * dt, Breite); Jeder(() => { if (!traf.Contains(Sp) && (Sp.transform.position - transform.position).magnitude < radius + 1.1f) { if (Sp.Unverwundbar) { Sp.Entgangen(this); return; } traf.Add(Sp); Verletze(1.35f, r * 5); } }); }); });
        }

        // ------------------------------------------------------------ Treffer und Ende
        protected override void NachTreffer(float s, Schlag q)
        {
            if (GlasGetroffen()) return;
            Nachtwerk.Reisse(transform.position, q.element); if (fern) { if (figur) figur.Blitz(); if (spinne) spinne.Blitz(); if (anfuehrer) Spiel.I.ui.Anfuehrer(this); return; } if (!wach) Wecke(); NachWache(); if (dach) Stuerze(); if (getarnt) Tarne(false); AusDemTakt(s); if (figur) { figur.Blitz(); if (tatT <= 0 && s > maxLeben * .12f && elite == null) { figur.Tat("Getroffen", .35f); tatT = .25f; } } if (spinne) spinne.Blitz(); if (anfuehrer) Spiel.I.ui.Anfuehrer(this); if (gibtNach > 0 && leben > 0 && leben < maxLeben * gibtNach) LassLos();
        }
        protected override void Sterbe(Schlag s)
        {
            if (GlasStirbt()) return;
            Spiel.I.Besiegt(this); wegsein = figur ? 4.5f : 3; if (Elb && !Schwoert) { GibAuf(); return; } if (Elb) Spiel.I.held.elbenblut++; bool nebel = Geist || d.figur == "Kobold"; if (nebel) Verwehe(); else Wirkung.Splitter(Brust, d.figur == "Krebs" ? new Color(.20f, .42f, .50f) : Schuppig ? new Color(.12f, .16f, .05f) : d.figur == "Reisser" || Ork ? new Color(.26f, .045f, .03f) : spinne ? new Color(.45f, .8f, .3f) : new Color(.45f, .06f, .08f), 12, 5); if (nebel) wegsein = 1.3f; if (figur) { figur.Tat("Tod", 1.1f); figur.animator.cullingMode = AnimatorCullingMode.AlwaysAnimate; } if (spinne) spinne.Stirb(); Ton.Spiele(d.tod, transform.position, .8f);
            if (elite?.id == "gift") Zone.LegeFeind(transform.position, 2.8f, 4, schaden * .4f, new Color(.5f, 1f, .25f), false); Herrenlos();
        }
        void Herrenlos() { Austragen(); ReissAlles(); Falle(); if (d.schirm) foreach (var g in Alle.ToArray()) if (g.herrin == this && !g.tot) g.Ergib(); }
        /// Elben töten in diesem Jahrhundert keine Elben. Wer geschlagen ist, lässt die Waffe fallen, geht in die Knie und läuft davon.
        void GibAuf()
        {
            Ton.Spiele(d.tod, transform.position, .8f); wegsein = 4.6f; gibtAuf = 1.4f; seite = Random.value < .5f ? -1 : 1; figur.zielen = 0; figur.Tat("Getroffen", .4f); Spiel.I.Spaeter(.35f, () => { if (this) figur.Lauf("Lauern", 1, .25f); }); if (figur.waffe) figur.waffe.SetActive(false); Wirkung.Funken(Brust, new Color(1, .85f, .6f), 8, 4); Spiel.I.ui.Zahl(Brust + Vector3.up, "gibt auf", new Color(1, .92f, .72f), false); Herrenlos();
        }
        /// Verschleppte legen die Waffen nieder, sobald ihre Herrin fällt.
        void Ergib() { if (friedlich) return; if (fern && Funk.Jetzt != Funk.Kreis.Aus) return; if (Funk.Dran) Netz.Neu(Post.GegnerFrei).U(nr).Fest(); using var _kreis = Funk.In(Funk.Kreis.Aus); Stumm(); friedlich = true; if (Ork || Elb) { if (Elb && figur.waffe) figur.waffe.SetActive(false); flieht = true; wegsein = 3.4f; seite = Random.value < .5f ? -1 : 1; Spiel.I.ui.Zahl(Brust + Vector3.up, Elb ? "legt die Waffe nieder" : "flieht", new Color(1, .80f, .55f), false); Spiel.I.Befreit(this); return; } wegsein = Geist ? 1.6f : 5; if (Geist) { Verwehe(); Ton.Spiele(d.tod, transform.position, .6f); } if (figur) { figur.Lauf(Geist ? "Stehen" : "Lauern"); if (figur.waffe) figur.waffe.SetActive(false); } Spiel.I.ui.Zahl(Brust + Vector3.up, "frei", new Color(1, .95f, .75f), false); Spiel.I.Befreit(this); }
        protected override void Brannte(float s) { if (Random.value < .5f) Spiel.I.ui.Zahl(Brust + Vector3.up * .5f, Mathf.Max(1, Mathf.RoundToInt(s)).ToString(), new Color(1, .55f, .2f), false); }
    }

    /// Spinnenleib mit acht einzeln schreitenden Beinen (Fußpunkte bleiben stehen, bis sie zu weit weg sind).
    [Unity.Scripting.LifecycleManagement.NoAutoStaticsCleanup] public class Spinne : Tier
    {
        class Bein { public Transform a, b, c; public Vector3 huefte, ruhe, fuss, von, nach; public float t = 1; public int gruppe; }
        readonly Bein[] beine = new Bein[8]; Transform leib, hinter; public override float Hoehe => (krebs ? 1.05f : 1.15f) * g; const float GrossSeite = 1; static readonly Vector3[] KHuefte = { new(.95f, -.10f, .20f), new(1.0f, -.11f, -.04f), new(.84f, -.11f, -.26f), new(.60f, -.12f, -.44f) }, KFuss = { new(2.35f, 0, 1.25f), new(2.95f, 0, .20f), new(2.85f, 0, -.95f), new(2.05f, 0, -1.95f) }; static readonly float LA = .35f, LB = 1.5f, LC = 2.1f; float vz;
        bool krebs; Transform schereL, schereR; Quaternion ruheL, ruheR;
        /// Krebse gehen auf denselben Beinen, tragen aber Scheren statt eines Hinterleibs.
        public static Spinne Baue(Transform e, float g, Color glut, bool krebs = false, string form = null)
        {
            var o = new GameObject("Spinne"); o.transform.SetParent(e, false); var s = o.AddComponent<Spinne>(); s.g = g; s.glut = glut; s.krebs = krebs; var b = Bestand.I; bool neu = form != null; Bestand.Teil F(string n) => b.Tierteil(form + n); s.vz = (krebs ? b.krebsB : neu ? F("LegFemur") : b.beinB).mesh.bounds.center.x >= 0 ? 1 : -1;
            s.leib = T("Leib", krebs ? b.krebsLeib : neu ? F("Body") : b.spinneLeib, o.transform); s.leib.localScale = Vector3.one * g; s.leib.localPosition = Vector3.up * s.Hoehe; if (krebs) { s.schereR = T("Knackschere", b.krebsGross, s.leib); s.schereR.localScale = Vector3.one * 1.2f; s.schereR.localPosition = new Vector3(.80f * GrossSeite, -.10f, .50f); s.ruheR = Quaternion.Euler(2, 6 * GrossSeite, 0); s.schereL = T("Greifschere", b.krebsKlein, s.leib); s.schereL.localPosition = new Vector3(-.74f * GrossSeite, -.10f, .50f); s.ruheL = Quaternion.Euler(-4, -12 * GrossSeite, 0); } else { s.hinter = T("Hinterleib", neu ? F("Abdomen") : b.spinneHinter, s.leib); s.hinter.localPosition = new Vector3(0, .05f, -.62f); }
            for (int i = 0; i < 8; i++)
            {
                int se = i < 4 ? 1 : -1, k = i % 4; float w = new[] { 38f, 72f, 106f, 142f }[k]; var r = Quaternion.Euler(0, w * se, 0) * Vector3.forward; var q = new Bein { huefte = (krebs ? Vector3.Scale(KHuefte[k], new Vector3(se, 1, 1)) : new Vector3(r.x * .42f, .02f, r.z * .55f)) * g, ruhe = (krebs ? Vector3.Scale(KFuss[k], new Vector3(se, 1, 1)) : new Vector3(r.x * 2.35f, 0, r.z * 2.45f)) * g, gruppe = (k + (se > 0 ? 0 : 1)) % 2 };
                q.a = T("Hüfte", krebs ? b.krebsA : neu ? F("LegCoxa") : b.beinA, o.transform); q.b = T("Schenkel", krebs ? b.krebsB : neu ? F("LegFemur") : b.beinB, o.transform); q.c = T("Schiene", krebs ? b.krebsC : neu ? F("LegTibia") : b.beinC, o.transform); foreach (var t in new[] { q.a, q.b, q.c }) t.localScale = Vector3.one * g; s.beine[i] = q; q.fuss = q.von = q.nach = o.transform.TransformPoint(q.ruhe);
            }
            s.rs = o.GetComponentsInChildren<MeshRenderer>(); s.Faerbe(0); return s;
        }
        void OnEnable() { for (int i = 0; i < 8; i++) if (beine[i] != null) { beine[i].fuss = beine[i].nach = transform.TransformPoint(beine[i].ruhe); beine[i].t = 1; } }

        void LateUpdate()
        {
            float dt = Time.deltaTime; Takt(dt, out float bk, out float dk);
            float h = Hoehe * (1 + .04f * Mathf.Sin(atem * 2.4f)) * (1 - dk * .45f) * (1 - todT * .78f); leib.localPosition = new Vector3(0, h, bk * .55f * g - dk * .3f * g); leib.localRotation = Quaternion.Euler(-bk * 24 + dk * 10, 0, todT * 160); if (krebs) { float wi = Mathf.Sin(atem * 1.6f) * 5, au = dk * 26; schereR.localRotation = ruheR * Quaternion.Euler(-au - bk * 34 + wi, bk * 26 * GrossSeite, bk * 14 * GrossSeite); schereL.localRotation = ruheL * Quaternion.Euler(-au - Mathf.Sin(Mathf.Clamp01(bk * 1.4f) * Mathf.PI) * 30 - wi, -bk * 16 * GrossSeite, 0); } else hinter.localRotation = Quaternion.Euler(8 + 4 * Mathf.Sin(atem * 1.9f) + bk * 22, 5 * Mathf.Sin(atem * 1.3f), 0);
            bool g0 = false, g1 = false; foreach (var b in beine) if (b.t < 1) { if (b.gruppe == 0) g0 = true; else g1 = true; }
            foreach (var b in beine)
            {
                var soll = transform.TransformPoint(b.ruhe); if (tot) { b.fuss = Vector3.Lerp(b.fuss, transform.TransformPoint(b.ruhe * .38f + Vector3.up * .9f * g), todT * .4f); }
                else if (b.t >= 1) { if ((soll - b.fuss).sqrMagnitude > .30f * g * g * 2 && !(b.gruppe == 0 ? g1 : g0)) { b.von = b.fuss; b.nach = soll + (soll - b.fuss) * .7f; b.nach.y = 0; b.t = 0; if (b.gruppe == 0) g0 = true; else g1 = true; } }
                else { b.t += dt / (.10f + .05f * g); float k = Mathf.Clamp01(b.t); b.fuss = Vector3.Lerp(b.von, b.nach, k) + Vector3.up * Mathf.Sin(k * Mathf.PI) * .5f * g; if ((b.fuss - soll).sqrMagnitude > 16 * g * g) b.fuss = b.nach = soll; }
                Gelenke(b);
            }
        }
        void Gelenke(Bein b)
        {
            var h = transform.TransformPoint(b.huefte + new Vector3(0, leib.localPosition.y, 0) + (leib.localPosition.z * Vector3.forward)); var zu = b.fuss - h; var flach = new Vector3(zu.x, 0, zu.z).normalized; float s = g * transform.lossyScale.x; var a1 = h + (flach + Vector3.up * .35f).normalized * LA * s; Richte(b.a, h, a1); var d = b.fuss - a1; float l = Mathf.Clamp(d.magnitude, .7f * s, (LB + LC) * s * .995f), A = LB * s, C = LC * s; float cos = Mathf.Clamp((A * A + l * l - C * C) / (2 * A * l), -1, 1); var n = Vector3.Cross(d, Vector3.up).normalized; if (n.sqrMagnitude < .5f) n = transform.right;
            var knie = a1 + Quaternion.AngleAxis(Mathf.Acos(cos) * Mathf.Rad2Deg, n) * d.normalized * A; Richte(b.b, a1, knie); Richte(b.c, knie, a1 + d.normalized * l);
        }
        void Richte(Transform t, Vector3 von, Vector3 nach) { var d = nach - von; if (d.sqrMagnitude < 1e-6f) return; var x = d.normalized * vz; var o = Vector3.ProjectOnPlane(Vector3.up, x); if (o.sqrMagnitude < .001f) o = transform.forward; var z = Vector3.Cross(x, o).normalized; t.SetPositionAndRotation(von, Quaternion.LookRotation(z, Vector3.Cross(z, x))); }
    }
}
