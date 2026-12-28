using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

namespace Nachtjahre
{
    /// Alles auf dem Schirm. Teil 1: Gerüst, Kampfanzeige, Schrift in der Welt. Teil 2 (OberflaecheTafeln.cs): Titel, Wahl, Tafeln. Teil 3 (OberflaecheBedienung.cs): alles ohne Maus. Je Tafel eine eigene Datei: Rucksack, Schmiede, Koennen, Sterne, Weg.
    [RequireComponent(typeof(UIDocument))]
    public partial class Oberflaeche : MonoBehaviour
    {
        VisualElement w, hud, welt, tafel, schirm, blutrand, karte, karteBild, karteHeld, ziele, bossTafel, bossFuell, toast, sprechTafel; VisualElement hitzeBox, hitzeFuell; Label hitzeText; float hitzeIst = -1; Label sternZahl, koennenZahl, zielKopf, titelGross, hinweis, spruch, bossName, bossArt, gegnerZeile, glutZeile, lebenZahl, kraftZahl, waageText, erbeText, flaschenZahl, stufenZahl; Griffzeile titelKlein, nutzZeile; VisualElement sternRuf, koennenRuf; VisualElement titelBox, epFuell;
        Blatt leben, kraft; Waagebogen waage; readonly List<(VisualElement slot, Uhr uhr, Label zeit)> tasten = new(); Uhr rollUhr; float titelT, hinweisT, spruchT, blut, bossT; Gegner anfuehrer; bool gross; string offen; Held H => Spiel.I.held; Spieler S => Spiel.I.spieler;
        public bool Offen => offen != null; public bool UeberFlaeche { get; private set; } InputActionMap ein; IPanel panel;

        static VisualElement E(string klasse = null, params VisualElement[] kinder) { var e = new VisualElement(); if (!string.IsNullOrEmpty(klasse)) foreach (var k in klasse.Split(' ')) e.AddToClassList(k); foreach (var k in kinder) if (k != null) e.Add(k); return e; }
        static Label L(string text, string klasse = null) { var l = new Label(text) { pickingMode = PickingMode.Ignore }; if (klasse != null) foreach (var k in klasse.Split(' ')) l.AddToClassList(k); return l; }
        static Button K(string text, Action tu, string klasse = null) { var b = new Button(() => { Ton.Klick(); tu(); }) { text = text }; b.AddToClassList("knopf"); if (klasse != null) foreach (var k in klasse.Split(' ')) b.AddToClassList(k); return b; }
        static void Still(VisualElement e) { e.pickingMode = PickingMode.Ignore; foreach (var k in e.Children()) if (!k.ClassListContains("greifbar")) Still(k); }

        void Awake()
        {
            w = GetComponent<UIDocument>().rootVisualElement; w.AddToClassList("wurzel"); w.pickingMode = PickingMode.Ignore; welt = E("voll"); hud = E("voll hud"); blutrand = E("voll blutrand"); schirm = E("voll"); tafel = E("voll tafelgrund"); blutrand.style.backgroundImage = Vignette(); foreach (var e in new[] { welt, blutrand, hud, schirm, tafel }) { w.Add(e); e.pickingMode = PickingMode.Ignore; }
            BaueHud(); Still(hud); Still(welt); Still(blutrand); tafel.style.display = DisplayStyle.None; hud.style.display = DisplayStyle.None; titelBox.style.opacity = 0;
        }
        void Start() { Geraet.Gewechselt += Geraetewechsel; Geraetewechsel(); Masstab(); ein = Spiel.I.eingabe.FindActionMap("Spiel"); panel = w.panel; }
        static Texture2D Vignette() { const int n = 96; var t = new Texture2D(n, n, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp }; for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) { float dx = (x + .5f) / n * 2 - 1, dy = (y + .5f) / n * 2 - 1, d = Mathf.Sqrt(dx * dx + dy * dy) / 1.414f; t.SetPixel(x, y, new Color(.42f, .012f, .016f, Mathf.Pow(Mathf.InverseLerp(.70f, 1.08f, d), 1.8f))); } t.Apply(); return t; }

        // ------------------------------------------------------------ Kampfanzeige
        static Griff G(string handlung) { var g = new Griff(handlung); g.AddToClassList("tastengriff"); return g; }
        void BaueHud()
        {
            leben = new Blatt(new Color(.92f, .20f, .14f), new Color(.34f, .03f, .04f)); kraft = new Blatt(new Color(.30f, .62f, .98f), new Color(.05f, .12f, .36f)); waage = new Waagebogen(); var reihe = E("tastenreihe"); epFuell = E("epfuell");
            for (int i = 0; i < 5; i++) { var u = new Uhr(); var z = L("", "tastenzeit"); var s = E("taste greifbar", E("tastenbild"), E("tastenglanz"), u, z, G("Faehigkeit" + (i + 1))); int n = i; Merk(s, () => LeistenText(n)); s.focusable = false; tasten.Add((s, u, z)); reihe.Add(s); }
            rollUhr = new Uhr(); reihe.Add(E("taste klein", new Zeichnung("M 20 64 C 14 34 46 14 66 32 C 82 48 68 74 48 70 M 66 12 L 68 34 L 46 36", new Color(.85f, .82f, .72f), 6), rollUhr, G("Ausweichen"))); flaschenZahl = L("3", "flaschenzahl"); reihe.Add(E("taste klein flasche", new Zeichnung("M 40 10 L 60 10 M 44 10 L 44 32 C 26 42 20 58 24 74 C 28 90 72 90 76 74 C 80 58 74 42 56 32 L 56 10 M 26 62 C 40 54 58 70 74 60", new Color(1, .55f, .30f), 6), flaschenZahl, G("Flasche")));
            lebenZahl = L("", "blattzahl"); kraftZahl = L("", "blattzahl"); waageText = L("", "waagetext"); erbeText = L("", "erbetext"); stufenZahl = L("1", "stufe"); hud.Add(E("leiste", E("blattbox", leben, lebenZahl), E("mitte", new Sockel(), erbeText, E("waagebox", waage, waageText, hitzeBox = E("hitzebox", hitzeText = L("Hitze", "hitzetext"), E("hitze", hitzeFuell = E("hitzefuell"), E("hitzemarke")))), reihe, E("ep", epFuell, new Epstriche()), stufenZahl), E("blattbox", kraft, kraftZahl)));
            karteBild = E("kartenbild"); karteHeld = E("kartenheld", new Zeichnung("M 50 8 L 82 88 L 50 70 L 18 88 Z", Color.white, 16)); karte = E("karte", E("kartenloch", karteBild, new Kartentiefe()), karteHeld, new Kartenring()); hud.Add(karte); koennenRuf = Rufmarke("Können", "Koennen", out koennenZahl); sternRuf = Rufmarke("Sterne", "Sterne", out sternZahl); hud.Add(E("rufe", koennenRuf, sternRuf)); ziele = E("schreinzeichen"); for (int i = 0; i < 3; i++) ziele.Add(new Zeichnung(FlammeP, Aus, 6)); BaueVorrat(); gegnerZeile = L("", "zielzeile"); glutZeile = L("", "glutzeile"); hud.Add(E("ziele", zielKopf = L("", "zielkopf"), ziele, gegnerZeile, holzZeile, glutZeile, wegZeile = E("wegzeile", wegTitel = L("", "wegtitel"), wegText = L("", "wegtext")), BaueTaten())); hud.Add(tatMeldung = E("tatmeldung weg"));
            bossName = L("", "bossname"); bossArt = L("", "bossart"); bossFuell = E("bossfuell"); bossTafel = E("boss", bossName, E("bossbalken", bossFuell, new Balkenzier()), bossArt); hud.Add(bossTafel); titelGross = L("", "titelgross"); titelKlein = new Griffzeile("", "titelklein"); titelBox = E("titelbox", titelGross, E("zierlinie"), titelKlein); hud.Add(titelBox); hinweis = L("", "hinweis"); hud.Add(hinweis); spruch = L("", "spruch"); sprechTafel = E("spruchbox", spruch); hud.Add(sprechTafel); toast = E("toast"); hud.Add(toast); nutzZeile = new Griffzeile("", "nutzzeile"); welt.Add(nutzZeile);
        }
        const string FlammeP = "M 50 10 C 72 34 76 52 66 68 C 58 78 42 78 34 68 C 26 54 38 46 42 30 C 50 40 52 48 50 58 C 58 48 58 30 50 10 Z"; static readonly Color Aus = new(.36f, .36f, .42f), An = new(1f, .66f, .28f);

        /// Kurztext einer Fähigkeit. taste ≥ 0 hängt das Tastenzeichen an.
        string FaehigkeitText(Faehigkeit f, int taste = -1)
        {
            if (f == null) return ""; var e = Daten.I.ElementVon(f.element); var t = $"<b><color={e.farbe}>{f.name}</color></b>\n<size=90%>{e.name}</size>\n\n{f.text}\n"; if (f.kosten > 0) t += $"\nKraft {f.kosten:0}"; if (f.abkling > 0) t += $"\nAbkühlzeit {f.abkling.ToString("0.#", Deutsch)} s"; if (f.waage != 0) t += $"\nWaage {(f.waage > 0 ? "+" : "−")}{Mathf.Abs(f.waage):0} zum {(f.waage > 0 ? "Licht" : "Dunkel")}"; return taste < 0 ? t : t + "\f{Faehigkeit" + (taste + 1) + "}";
        }
        string LeistenText(int n) { var f = H.Auf(n); return f != null ? FaehigkeitText(f, n) : "<b>Freier Platz</b>\n\nLerne eine Fähigkeit und lege sie hierher.\f{Koennen} Können"; }
        static Symbol Bild(string pfad, string strich, Color f, string klasse = null) { var s = new Symbol(pfad, strich, f); if (klasse != null) foreach (var k in klasse.Split(' ')) s.AddToClassList(k); return s; }
        static Symbol FaehigkeitBild(Faehigkeit f, string klasse = null) { var c = Daten.I.ElementFarbe(f.element); var s = Bild("Koennen/" + f.id, f.zeichen, Color.Lerp(c, Color.white, .35f), klasse); s.style.backgroundColor = Color.Lerp(c, new Color(.02f, .02f, .035f), .82f); if (!Symbol.Da("Koennen/" + f.id)) s.AddToClassList("ersatz"); return s; }
        static Symbol StueckBild(Stueck t, string klasse = null) { string b = Symbol.Da(t.Symbol) || t.platz == "Stein" ? t.Symbol : t.SymbolForm; var s = Bild(b, t.platz == "Stein" ? SteinP : PlatzZeichen(t.platz), t.Farbe, klasse); if (!Symbol.Da(b)) s.AddToClassList("ersatz"); return s; }

        public void Zeige(string was)
        {
            schirm.Clear(); Schliesse(); TipWeg(); bool halle = was is "Halle" or "Gefallen"; hud.style.display = welt.style.display = halle ? DisplayStyle.Flex : DisplayStyle.None; if (!halle) { blut = 0; blutrand.style.opacity = 0; anfuehrer = null; foreach (var z in zahlen) z.l.style.display = DisplayStyle.None; foreach (var s in schilder) s.style.display = DisplayStyle.None; foreach (var b in balken) b.r.style.display = DisplayStyle.None; }
            switch (was) { case "Titel": BaueTitel(); break; case "Wahl": BaueWahl(); break; case "Helden": BaueHelden(); break; case "Halle": NeueHalle(); break; case "Gefallen": Oeffne("Gefallen"); break; }
        }
        void NeueHalle()
        {
            Array.Clear(aufId, 0, 5); LeereMerker(); Leiste(); Hoere();
            zielKopf.text = Spiel.I.Ge.zielkopf; karteBild.Clear(); karteBild.style.backgroundImage = Spiel.I.hallen.karte; anfuehrer = null; foreach (var s in Spiel.I.hallen.schreine) { var m = new Zeichnung(FlammeP, Aus, 9) { userData = s }; m.AddToClassList("kartenmarke"); karteBild.Add(m); }
            var tm = E("kartenmarke tor"); tm.userData = Spiel.I.hallen.tor; karteBild.Add(tm); foreach (var e in karteBild.Children()) { var p = ((MonoBehaviour)e.userData).transform.position; e.style.left = Length.Percent(p.x / 1.28f); e.style.top = Length.Percent(100 - p.z / 1.28f); }
        }

        public void Titelkarte(string g, string k) { if (Funk.Allen) Netz.Neu(Post.Titelkarte).S(g).S(k).Fest(); titelGross.text = g; titelKlein.Setze(k); titelT = 4.2f; } public void Hinweis(string t) { if (Funk.Allen) Netz.Neu(Post.Hinweis).S(t).Fest(); if (Offen && Melde(t)) return; hinweis.text = t; hinweisT = 2.4f; } public void Getroffen(float a) => blut = Mathf.Min(1, blut + .25f + a * 2.2f); public void Erzaehle(string ton, string text) { spruch.text = text; spruchT = Mathf.Max(3, Ton.Sprich(ton)) + .8f; } public void Anfuehrer(Gegner g) { anfuehrer = g; bossT = 8; }
        public void Gefunden(Stueck s) { var z = E("toastzeile", E("toastbild", new Fachgrund(s.Farbe, s.seltenheit), StueckBild(s)), E("", L(s.name, "toastname"), L(s.platz == "Stein" ? $"{Guete(s.seltenheit)} zum Fassen" : $"{Daten.I.seltenheiten[s.seltenheit].name} · {s.platz}", "toastart"))); z.Q<Label>(className: "toastname").style.color = s.Farbe; z.style.borderLeftColor = s.Farbe; Still(z); z.AddToClassList("weg"); toast.Add(z); if (toast.childCount > 5) toast.RemoveAt(0); z.schedule.Execute(() => z.RemoveFromClassList("weg")).StartingIn(20); z.schedule.Execute(() => z.AddToClassList("weg")).StartingIn(3900); z.schedule.Execute(() => z.RemoveFromHierarchy()).StartingIn(4200); }

        // ------------------------------------------------------------ Schrift in der Welt
        class Zahlbild { public Label l; public Vector3 p; public float t, x; public bool voll; } readonly List<Zahlbild> zahlen = new(); int zahlNr; readonly List<Label> schilder = new(); class Balken { public VisualElement r, f; } readonly List<Balken> balken = new();
        public void Zahl(Vector3 p, string t, Color f, bool voll)
        {
            if (Funk.Allen) Netz.Neu(Post.Zahl).V(p).S(t).C(f).J(voll).Lose(); Zahlbild z; if (zahlen.Count < 70) { z = new Zahlbild { l = L("", "zahl") }; welt.Add(z.l); zahlen.Add(z); } else z = zahlen[zahlNr++ % zahlen.Count]; z.p = p + UnityEngine.Random.insideUnitSphere * .25f; z.t = 0; z.x = UnityEngine.Random.Range(-26, 26f); z.voll = voll; z.l.text = t; z.l.style.color = f; z.l.EnableInClassList("vollzahl", voll); z.l.style.display = DisplayStyle.Flex;
        }
        Vector2 Schirm(Vector3 p, out bool da) { var c = Spiel.I.kamera; var v = c.WorldToViewportPoint(p); da = v.z > 0 && v.x > -.05f && v.x < 1.05f && v.y > -.05f && v.y < 1.05f; var r = w.contentRect; return new Vector2(v.x * r.width, (1 - v.y) * r.height); }
        static void Stelle(VisualElement e, Vector2 p) => e.style.translate = new Translate(p.x, p.y);
        void Welt()
        {
            float dt = Time.deltaTime; foreach (var z in zahlen) { if (z.t > .95f) continue; z.t += dt; if (z.t > .95f) { z.l.style.display = DisplayStyle.None; continue; } var p = Schirm(z.p, out _); float k = z.t / .95f; Stelle(z.l, p + new Vector2(z.x * k, -70 * (1 - (1 - k) * (1 - k)))); float g = z.voll ? Mathf.Lerp(1.7f, 1, Mathf.Clamp01(k * 5)) : 1; z.l.style.scale = new Scale(new Vector2(g, g)); z.l.style.opacity = Mathf.Clamp01((1 - k) * 2.5f); }
            int n = 0; var sp = S.transform.position; belegt.Clear(); foreach (var d in Ding.Alle)
            {
                if (d is not Fund { stueck: not null } f || !f.Nutzbar || (f.transform.position - sp).sqrMagnitude > 260) continue; var p = Schirm(f.transform.position + Vector3.up * .5f, out bool da); if (!da) continue; if (n == schilder.Count) { var l = L("", "schild"); welt.Add(l); schilder.Add(l); } var s = schilder[n++];
                if (s.text != f.stueck.name) { s.text = f.stueck.name; s.style.color = f.stueck.Farbe; s.style.borderTopColor = s.style.borderBottomColor = s.style.borderLeftColor = s.style.borderRightColor = f.stueck.Farbe * new Color(1, 1, 1, .55f); }
                float b = 14 + f.stueck.name.Length * 9; var r = new Rect(p.x - b / 2, p.y - 14, b, 28); while (Belegt(r)) r.y -= 30; belegt.Add(r); Stelle(s, new Vector2(p.x, r.y + 14)); s.EnableInClassList("gewaehlt", S.dingUnterMaus == d); s.style.display = DisplayStyle.Flex;
            }
            for (; n < schilder.Count; n++) schilder[n].style.display = DisplayStyle.None;
            n = 0; foreach (var g in Gegner.Alle) { if (g.tot || !g.wach || g.friedlich || g.anfuehrer || (g.leben >= g.maxLeben && g != S.unterMaus)) continue; var p = Schirm(g.Brust + Vector3.up * (g.figur ? 1.05f : .45f), out bool da); if (!da) continue; if (n == balken.Count) { var ff = E("wesenfuell"); var rr = E("wesenbalken", ff); Still(rr); welt.Add(rr); balken.Add(new Balken { r = rr, f = ff }); } var b = balken[n++]; b.r.style.display = DisplayStyle.Flex; Stelle(b.r, p); b.f.style.width = Length.Percent(100 * g.leben / g.maxLeben); } for (; n < balken.Count; n++) balken[n].r.style.display = DisplayStyle.None;
            Ding nah = S.dingUnterMaus; if (!nah) { float best = 2.4f; foreach (var d in Ding.Alle) { if (!d.Nutzbar || d is Fund) continue; var v = d.transform.position - sp; v.y = 0; float q = v.magnitude - d.griff; if (q < best) { best = q; nah = d; } } } if (nah && (nah is not Fund || Geraet.Pad) && titelT < .6f) { var p = Schirm(nah.transform.position + Vector3.up * 2.4f, out _); if (nah != nutzDing || traege) { nutzDing = nah; nutzZeile.Setze($"{(nah is Fund ? "Aufheben" : nah.Text)} {{Nutzen}}"); } Stelle(nutzZeile, UeberSpruch(p)); nutzZeile.style.display = DisplayStyle.Flex; } else nutzZeile.style.display = DisplayStyle.None;
        }
        bool nutzHoch;
        /// Solange erzählt wird, rückt die Zeile zum Ansprechen über den Text, statt darunter zu verschwinden.
        Vector2 UeberSpruch(Vector2 p)
        {
            nutzHoch = false; var k = sprechTafel.layout; if (spruchT <= 0 || !(k.height > 0) || p.y < k.yMin - 42 || p.y > k.yMax) return p;
            if (Mathf.Abs(p.x - k.center.x) > spruch.layout.width / 2 + 200) return p; nutzHoch = true; return new Vector2(p.x, k.yMin - 42);
        }
        readonly List<Rect> belegt = new(); Ding nutzDing; bool Belegt(Rect r) { foreach (var q in belegt) if (q.Overlaps(r)) return true; return false; }

        // ------------------------------------------------------------ Takt
        static void Blende(VisualElement e, float t, float weich = 1.6f) => e.style.opacity = Mathf.Clamp01(t * weich);
        void Update()
        {
            float dt = Time.unscaledDeltaTime; if (panel == null) { panel = w.panel; if (panel == null) return; } var m = ein["Zeigen"].ReadValue<Vector2>(); var pm = RuntimePanelUtils.ScreenToPanel(panel, new Vector2(m.x, Screen.height - m.y)); var ueber = panel.Pick(pm); UeberFlaeche = ueber != null && !Geraet.Pad; Fuehre(); if (Geraet.Pad) { var fo = Gewaehlt; if (fo != null) { var wb = w.WorldToLocal(fo.worldBound); Tooltip(fo, fo.ClassListContains("filter") ? new Vector2(wb.xMin - 24, wb.yMax + 42) : new Vector2(wb.xMax - 10, wb.center.y)); } else Tooltip(null, pm); } else Tooltip(ueber, pm); traegT -= dt; traege = traegT <= 0; if (traege) traegT = .25f; if (Zurueck()) return; if (Offen) Tafeltakt(dt, ueber);
            if (!Spiel.I.InHalle) return; if (ein["Menue"].WasPressedThisFrame()) { if (Offen && offen is not ("Gefallen" or "Frage")) Schliesse(); else if (!Offen && !EbenZu) Oeffne("Menü"); } if (!Tippt && offen is not ("Gefallen" or "Frage") && !(Offen && Geraet.Pad)) { if (ein["Rucksack"].WasPressedThisFrame()) Wechsle("Rucksack"); if (ein["Koennen"].WasPressedThisFrame()) Wechsle("Können"); if (ein["Sterne"].WasPressedThisFrame()) Wechsle("Sterne"); if (ein["Weg"].WasPressedThisFrame()) Wechsle("Weg"); } if (!Tippt && ein["Karte"].WasPressedThisFrame()) { gross = !gross; karte.EnableInClassList("gross", gross); }
            titelT -= dt; titelBox.style.opacity = Mathf.Clamp01(titelT) * Mathf.Clamp01((4.2f - titelT) * 2.2f); hinweisT -= dt; Blende(hinweis, hinweisT); hinweis.style.bottom = spruchT > 0 && sprechTafel.layout.height > 0 ? Mathf.Max(330, hud.layout.height - sprechTafel.layout.yMin + (nutzHoch ? 54 : 12)) : 330; spruchT -= dt; Blende(sprechTafel, spruchT); blut = Mathf.MoveTowards(blut, 0, dt * 1.5f); float not = S.leben / S.maxLeben; blutrand.style.opacity = Mathf.Max(blut * .55f, not < .3f && !S.tot ? .28f + .14f * Mathf.Sin(Time.unscaledTime * 6) : 0); Kampf(); Welt(); Runde();
        }
        static void Text(TextElement l, string t) { if (l.text != t) l.text = t; }

        // Zahlen werden nur dann neu geschrieben, wenn sie sich ändern: Im Kampf fordert die Anzeige keinen Speicher an.
        static readonly string[] ziffern = new string[2048], zehntel = { "0,0", "0,1", "0,2", "0,3", "0,4", "0,5", "0,6", "0,7", "0,8", "0,9", "1,0" }; static string Ziffer(int n) => n < 0 ? "0" : n >= ziffern.Length ? n.ToString() : ziffern[n] ??= n.ToString();
        int lebenIst, kraftIst, flammenIst, glutIst, sterneIst, koennenIst, stufeIst; float epIst, bossIst, traegT; bool traege; readonly Faehigkeit[] auf = new Faehigkeit[5]; readonly string[] aufId = new string[5]; readonly float[] blitz = new float[5];
        /// Kleine Marke unter der Karte: Zeichen, Zahl, Taste
        static VisualElement Rufmarke(string tafel, string handlung, out Label zahl) { var z = Tafelzeichen(tafel); var e = E("rufmarke", Bild(z.bild, z.strich, Zier.Gold, "rufbild"), zahl = L("", "rufzahl"), L("frei", "ruftext"), new Griff(handlung)); e.style.display = DisplayStyle.None; return e; }
        void LeereMerker() { lebenIst = kraftIst = flammenIst = glutIst = wegNr = sterneIst = koennenIst = stufeIst = -1; epIst = bossIst = -1; traegT = 0; traege = true; nutzDing = null; }
        /// Gleicht die fünf Plätze mit der Leiste des Helden ab. Ein Platz darf leer sein.
        void Leiste()
        {
            for (int i = 0; i < 5; i++)
            {
                var f = auf[i] = H.Auf(i); string id = f?.id ?? "leer"; if (aufId[i] == id) continue; aufId[i] = id; var b = tasten[i].slot.Q(className: "tastenbild"); b.Clear(); tasten[i].slot.EnableInClassList("frei", f == null); b.Add(f != null ? FaehigkeitBild(f) : new Zeichnung("M 50 26 L 50 74 M 26 50 L 74 50", new Color(.5f, .5f, .56f, .5f), 3));
            }
        }
        /// Nur dort sichtbar, wo der Boden glüht, und nur solange man selbst noch warm ist.
        void Hitzeband(float h)
        {
            h = Mathf.Round(h); if (h == hitzeIst) return; hitzeIst = h; hitzeBox.EnableInClassList("an", h > 0); hitzeBox.EnableInClassList("heiss", h >= 60); hitzeFuell.style.width = Length.Percent(h); Text(hitzeText, h >= 60 ? "Du glühst" : "Hitze");
        }
        void Kampf()
        {
            if (traege) Leiste(); leben.Setze(S.leben / S.maxLeben, S.schild / S.maxLeben); kraft.Setze(S.kraft / S.maxKraft); waage.Setze(S.waage, S.Mitte); Hitzeband(Spiel.I.Hitze); int z = Mathf.CeilToInt(S.leben); if (z != lebenIst) { lebenIst = z; lebenZahl.text = Ziffer(z); } z = Mathf.FloorToInt(S.kraft); if (z != kraftIst) { kraftIst = z; kraftZahl.text = Ziffer(z); } Text(waageText, S.ImGleichgewicht ? "Gleichgewicht" : S.Ueberstrahlt ? "Überstrahlt" : S.Verdunkelt ? "Verdunkelt" : S.waage > 0 ? "zum Licht" : "zum Dunkel"); Text(erbeText, S.SegenText);
            for (int i = 0; i < 5; i++) { var f = auf[i]; float a = f == null ? 0 : S.abkling[i]; if (a > 0) blitz[i] = 1; else if (blitz[i] > 0) { if (blitz[i] == 1) tasten[i].slot.AddToClassList("bereit"); blitz[i] -= Time.unscaledDeltaTime * 4; if (blitz[i] <= 0) tasten[i].slot.RemoveFromClassList("bereit"); } tasten[i].uhr.Setze(a > 0 ? a / Mathf.Max(.01f, S.abklingMax[i]) : 0); Text(tasten[i].zeit, a > 1 ? Ziffer(Mathf.CeilToInt(a)) : a > 0 ? zehntel[Mathf.CeilToInt(a * 10)] : ""); tasten[i].slot.EnableInClassList("leer", f != null && S.kraft < f.kosten); } rollUhr.Setze(S.ausweichT / Spieler.AusweichPause); Text(flaschenZahl, Ziffer(S.flaschen)); float ep = 100 * H.ep / H.EpNoetig; if (Mathf.Abs(ep - epIst) > .05f) { epIst = ep; epFuell.style.width = Length.Percent(ep); } if (stufeIst != H.stufe) { stufeIst = H.stufe; stufenZahl.text = Ziffer(stufeIst); }
            if (traege) { Wegzeile(); Tatenliste(); } Meldetakt(); if (traege) { z = H.Punkte; if (z != sterneIst) { sterneIst = z; sternRuf.style.display = z > 0 ? DisplayStyle.Flex : DisplayStyle.None; sternZahl.text = Ziffer(z); } z = H.KoennenPunkte; if (z != koennenIst) { koennenIst = z; koennenRuf.style.display = z > 0 ? DisplayStyle.Flex : DisplayStyle.None; koennenZahl.text = Ziffer(z); } }
            var schreine = Spiel.I.hallen.schreine; int fl = -1; for (int i = 0; i < schreine.Count; i++) if (schreine[i].brennt) fl++; fl = Mathf.Max(0, fl); if (fl != flammenIst) { flammenIst = fl; for (int i = 0; i < 3; i++) ((Zeichnung)ziele[i]).Setze(FlammeP, i < fl ? An : Aus); ziele.style.display = H.InSzene ? DisplayStyle.None : DisplayStyle.Flex; gegnerZeile.text = H.InSzene ? Spiel.I.Ge.ziel : fl < 3 ? $"{fl} von 3 entzündet" : "Der Weg ist offen"; } Vorrat(); if (H.glut != glutIst) { glutIst = H.glut; glutZeile.text = $"{glutIst} Glut"; }
            if (bossT > 0 && anfuehrer) { if (anfuehrer is not Endgegner) bossT -= Time.deltaTime; if (anfuehrer.tot) bossT = Mathf.Min(bossT, 1.2f) - Time.deltaTime; bossTafel.style.display = DisplayStyle.Flex; Blende(bossTafel, bossT); if (traege) { Text(bossName, anfuehrer.Name); Text(bossArt, anfuehrer is Endgegner m ? m.Titel : anfuehrer.elite?.text ?? ""); bossTafel.EnableInClassList("mutter", anfuehrer is Endgegner); } float bl = 100 * Mathf.Max(0, anfuehrer.leben) / anfuehrer.maxLeben; if (Mathf.Abs(bl - bossIst) > .05f) { bossIst = bl; bossFuell.style.width = Length.Percent(bl); } } else bossTafel.style.display = DisplayStyle.None;
            var p = S.transform.position; float gr = gross ? 1500 : 760; float ux = p.x / 128 * gr, uy = (1 - p.z / 128) * gr; float halb = karte.contentRect.width / 2; karteBild.style.width = karteBild.style.height = gr; karteBild.style.transformOrigin = new TransformOrigin(ux, uy); karteBild.style.rotate = new Rotate(-45); karteBild.style.translate = new Translate(halb - ux, halb - uy); karteHeld.style.rotate = new Rotate(Mathf.Atan2(S.blick.x, S.blick.z) * Mathf.Rad2Deg - 45);
            for (int i = 0; i < karteBild.childCount; i++) if (karteBild[i] is var e && e.userData is Schrein s && s) { ((Zeichnung)e).Setze(FlammeP, s.brennt ? An : new Color(.6f, .62f, .72f)); e.style.rotate = new Rotate(45); }
        }

        // ------------------------------------------------------------ Erklärungen am Zeiger
        readonly Dictionary<VisualElement, Func<string>> merk = new(); readonly Dictionary<VisualElement, Func<VisualElement>> merkKarte = new(); VisualElement tip, karten, tipVon; Label tipText; Griffzeile tipFuss; string tipIst; float tipT;
        void Merk(VisualElement e, Func<string> t) { merk[e] = t; e.pickingMode = PickingMode.Position; }
        /// Statt Text eine ganze Karte: Stücke mit Bild und Vergleich
        void Merkkarte(VisualElement e, Func<VisualElement> t) { merkKarte[e] = t; e.pickingMode = PickingMode.Position; }
        /// Was nicht mehr auf dem Schirm ist, braucht keine Erklärung mehr
        void Vergiss() { foreach (var e in merk.Keys.Where(e => e.panel == null).ToArray()) merk.Remove(e); foreach (var e in merkKarte.Keys.Where(e => e.panel == null).ToArray()) merkKarte.Remove(e); foreach (var e in tat.Keys.Where(e => e.panel == null).ToArray()) tat.Remove(e); foreach (var e in dritt.Keys.Where(e => e.panel == null).ToArray()) dritt.Remove(e); TipWeg(); }
        /// Räumt jedes Hinweisfeld weg. Nötig bei jedem Schließen und Neuaufbau: Das Feld hängt an der Wurzel und verschwindet nicht mit seinem Element.
        void TipWeg() { tipVon = null; tipIst = null; if (!tipDa) return; tipDa = false; tip.style.display = karten.style.display = DisplayStyle.None; karten.Clear(); } bool tipDa;
        void Tooltip(VisualElement e, Vector2 p)
        {
            if (tip == null) { tipText = L("", "tiptext"); tipFuss = new Griffzeile("", "tipfuss"); tip = E("tip", tipText, tipFuss); karten = E("kartenreihe"); Still(tip); Still(karten); tip.style.display = karten.style.display = DisplayStyle.None; w.Add(tip); w.Add(karten); }
            if (e != null && e.panel == null) e = null; for (; e != null; e = e.parent) if (merk.ContainsKey(e) || merkKarte.ContainsKey(e)) break; bool neu = e != tipVon || (tipT -= Time.unscaledDeltaTime) <= 0 && e != null && merk.ContainsKey(e); if (geist != null) e = null;
            if (e == null) { TipWeg(); return; } tipDa = true;
            var r = w.contentRect; if (merkKarte.TryGetValue(e, out var bau))
            {
                if (neu) { tipVon = e; karten.Clear(); var k = bau(); tip.style.display = DisplayStyle.None; if (k != null) { Still(k); karten.Add(k); } karten.style.display = k == null ? DisplayStyle.None : DisplayStyle.Flex; karten.style.opacity = 0; karten.BringToFront(); return; }
                if (karten.childCount == 0) return; var wb = w.WorldToLocal(e.worldBound); float kb = karten.layout.width, kh = karten.layout.height; if (float.IsNaN(kb) || kb < 10) return; float g = Mathf.Min(1, (r.height - 20) / kh); karten.style.scale = new Scale(new Vector2(g, g)); kb *= g; kh *= g; float x = wb.center.x > r.width / 2 ? wb.xMin - kb - 16 : wb.xMax + 16; Stelle(karten, new Vector2(Mathf.Clamp(x, 10, Mathf.Max(10, r.width - kb - 10)), Mathf.Clamp(wb.center.y - kh * .35f, 10, Mathf.Max(10, r.height - kh - 10)))); karten.style.opacity = 1; return;
            }
            karten.style.display = DisplayStyle.None; if (neu) { tipVon = e; tipT = .3f; tipIst = merk[e](); tip.BringToFront(); int fu = string.IsNullOrEmpty(tipIst) ? -1 : tipIst.IndexOf('\f'); if (!string.IsNullOrEmpty(tipIst)) { Text(tipText, fu < 0 ? tipIst : tipIst[..fu]); tipFuss.Setze(fu < 0 ? "" : tipIst[(fu + 1)..]); tipFuss.style.display = fu < 0 ? DisplayStyle.None : DisplayStyle.Flex; } }
            if (string.IsNullOrEmpty(tipIst)) { tip.style.display = DisplayStyle.None; return; } tip.style.display = DisplayStyle.Flex; float b = tip.layout.width, h = tip.layout.height; if (float.IsNaN(b)) b = h = 300; Stelle(tip, new Vector2(p.x + 24 + b > r.width ? p.x - b - 14 : p.x + 24, Mathf.Clamp(p.y - h / 2, 10, Mathf.Max(10, r.height - h - 10))));
        }
        public static string PlatzZeichen(string p) => p switch
        {
            "Waffe" => "M 50 8 L 60 26 L 56 64 L 44 64 L 40 26 Z M 28 64 L 72 64 M 50 64 L 50 90 M 44 90 L 56 90", "Rüstung" => "M 32 12 L 16 26 L 24 44 L 30 40 L 30 86 L 70 86 L 70 40 L 76 44 L 84 26 L 68 12 C 60 24 40 24 32 12 Z M 50 30 L 50 84", "Helm" => "M 18 70 C 14 30 34 12 50 8 C 66 12 86 30 82 70 L 64 82 L 62 52 L 50 46 L 38 52 L 36 82 Z M 50 8 L 50 46",
            "Handschuhe" => "M 30 88 L 30 52 L 20 38 L 28 32 L 38 44 L 38 14 L 48 14 L 48 40 L 52 10 L 62 12 L 60 42 L 68 18 L 76 22 L 70 60 L 70 88 Z", "Amulett" => "M 16 10 C 20 44 40 52 50 54 C 60 52 80 44 84 10 M 50 54 L 66 70 L 50 92 L 34 70 Z", "Schultern" => "M 50 40 C 36 22 18 24 8 46 C 10 62 20 72 30 78 C 30 62 38 50 50 48 C 62 50 70 62 70 78 C 80 72 90 62 92 46 C 82 24 64 22 50 40 Z M 14 56 C 24 48 34 46 42 48 M 86 56 C 76 48 66 46 58 48", "Gürtel" => "M 6 40 C 30 52 70 52 94 40 L 94 60 C 70 72 30 72 6 60 Z M 38 42 L 62 42 L 62 76 L 38 76 Z M 50 50 L 50 66",
            "Stein" => SteinP, "Stiefel" => "M 34 8 L 60 8 L 58 54 C 70 62 84 66 88 80 L 88 88 L 32 88 L 32 52 Z M 32 74 L 86 78 M 34 22 L 60 22", "Umhang" => "M 38 12 C 46 18 54 18 62 12 C 72 34 82 62 88 88 C 76 82 70 92 60 84 C 52 92 46 92 40 84 C 30 92 24 82 12 88 C 18 62 28 34 38 12 Z M 40 34 L 34 74 M 60 34 L 66 74",
            _ => "O 50 60 28 M 36 34 L 50 10 L 64 34 L 50 44 Z"
        };
    }
}
