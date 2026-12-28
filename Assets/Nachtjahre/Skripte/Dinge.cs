using System.Collections.Generic;
using UnityEngine;

namespace Nachtjahre
{
    /// Alles, was man benutzen kann.
    [Unity.Scripting.LifecycleManagement.AutoStaticsCleanup] public abstract partial class Ding : MonoBehaviour
    {
        public static readonly List<Ding> Alle = new(); public float griff = .8f; public virtual bool Nutzbar => true; public abstract string Text { get; } public abstract void Nutze(Spieler s);
        protected virtual void OnEnable() => Alle.Add(this); protected virtual void OnDisable() => Alle.Remove(this);
    }

    /// Glutschrein: entzünden, rasten, härten. Drei Flammen öffnen das Siegel.
    public partial class Schrein : Ding
    {
        public bool brennt; Light licht; readonly List<GameObject> flammen = new(); float hell; float laedt; Hallen h;
        Gebiet Ge => Spiel.I.held.Gebiet; bool Lampe => Ge.id == "kueste"; Color Schein => Lampe ? new Color(.62f, .84f, 1f) : laterne ? Hallen.Nachtlicht : new Color(1f, .72f, .44f); bool Feuer => Ge.id is "fluss" or "feste" or "heer" or "berg" or "taurosto"; bool Maschine => Ge.id is "heer" or "taurosto"; float Hoch => Lampe ? 2.0f : 1.6f;
        public override string Text => brennt ? Ge.rasten : Ge.entzuenden; public override bool Nutzbar => laedt <= 0;
        public void Richte(Hallen ha, bool an) { h = ha; if (Laterne(an)) return; griff = Maschine ? 2.2f : 1.4f; Kristall(.05f); if (an) Brenne(true); }
        /// Der Kristall der Lampe ist dunkel, bis man ihn entzündet.
        void Kristall(float k) { var r = GetComponentInChildren<MeshRenderer>(); var l = r.sharedMaterials; for (int i = 0; i < l.Length; i++) if (l[i].name == "Kristall" || (Feuer || Ge.id is "fron" or "tempel" or "nandemar" or "spiegel") && l[i].name == "Glut") { var m = new MaterialPropertyBlock(); m.SetColor("_EmissionColor", l[i].GetColor("_EmissionColor") * k); r.SetPropertyBlock(m, i); } }
        void Leuchte() { Wirkung.Flamme(transform, Vector3.up * 2.14f, .24f, new Color(.40f, .72f, 1f)); Wirkung.Zeichne(Zeichen.Schein, transform.position, 3.6f, Schein * .22f, 1, 0, 0, 0, null, true); }
        static readonly (Vector3, float)[] Brandstellen = { (new Vector3(0, .75f, 0), 1.5f), (new Vector3(.75f, 1.3f, .4f), .9f), (new Vector3(-.75f, 1.3f, -.3f), .9f), (new Vector3(0, 2.1f, -.5f), .8f) };
        static readonly (Vector3, float)[] Laempchen = { (new Vector3(0, .64f, -.42f), .30f), (new Vector3(-.40f, .64f, -.38f), .24f), (new Vector3(.40f, .64f, -.38f), .24f), (new Vector3(-.69f, .28f, -.87f), .24f), (new Vector3(.74f, .28f, -.80f), .24f) };
        /// Kerzen, die jemand vor das Banner gestellt hat
        static readonly (Vector3, float)[] Kerzen = { (new Vector3(0, .62f, -.52f), .30f), (new Vector3(-.36f, .58f, -.40f), .24f), (new Vector3(.36f, .58f, -.40f), .24f), (new Vector3(-.70f, .46f, -.34f), .20f), (new Vector3(.70f, .46f, -.34f), .20f) };
        void Brenne(bool sofort)
        {
            if (laterne) { Loesche(sofort); return; } brennt = true; Kristall(1); int vorher = transform.childCount; if (Lampe) Leuchte(); else if (Maschine) { foreach (var (o, g) in Brandstellen) Wirkung.Flamme(transform, o, g); } else if (Ge.id == "spiegel") { foreach (var (o, g) in Kerzen) Wirkung.Flamme(transform, o, g); }
            else if (Ge.id == "fron") foreach (var (o, g) in Laempchen) Wirkung.Flamme(transform, o, g); else Wirkung.Flamme(transform, Vector3.up * (Feuer ? 1.62f : Ge.id == "tempel" ? .50f : Ge.id == "nandemar" ? .95f : 1.92f), Feuer ? 1.35f : Ge.id == "tempel" ? .9f : Ge.id == "nandemar" ? 1.15f : 1.0f); licht = h.Licht(transform.localPosition + Vector3.up * 3.2f, Schein, hell = Lampe ? 95 : 80, Lampe ? 20 : 18); for (int i = vorher; i < transform.childCount; i++) flammen.Add(transform.GetChild(i).gameObject); Grafik.Nebenschatten(licht); licht.shadowStrength = .8f;
            if (sofort) return; Spieler.Welle(transform.position, 9, Lampe ? Schein : new Color(1, .7f, .35f), Lampe ? "licht" : "feuer"); Spiel.I.Wackle(.4f); Ton.Spiele(Lampe ? "Lampe" : "Glimmen", transform.position); if (!Netz.Gast) foreach (var g in Gegner.In(transform.position, 9)) g.Treffe(new Schlag { schaden = Spiel.I.spieler.Grundschaden * 2.5f, element = "licht", von = Spiel.I.spieler, stoss = (g.transform.position - transform.position).normalized * 10, zustand = 1 });
            Spiel.I.Entzuendet(this);
        }
        public override void Nutze(Spieler s)
        {
            if (brennt) { s.Ruhe(); if (Spiel.I.quest) Spiel.I.quest.Rast(); Ton.Spiele("Segen", transform.position); Wirkung.Glut(s.Brust, Schein, 14, .5f, .7f, .8f, 2); Spiel.I.Sichern(); Spiel.I.ui.Oeffne("Schmiede"); return; }
            if (Netz.Gast) Netz.Neu(Post.Bitte).B((int)Wunsch.Schrein).B(h.schreine.IndexOf(this)).Fest(); else Beginne();
        }
        public bool Laedt => laedt > 0; public void Entfache() { if (!brennt) Brenne(true); }
        /// Die Nachtjahre: Ein Feuer kann kleiner werden und ausgehen.
        public void Staerke(float k) { k = Mathf.Lerp(.35f, 1, Mathf.Clamp01(k)); foreach (var f in flammen) if (f) f.transform.localScale = Vector3.one * k; var l = h.lichter.Find(q => q.licht == licht); if (l != null) l.grund = hell * k * k; }
        public void Erlischt() { if (!brennt) return; brennt = false; laedt = 0; Kristall(.05f); foreach (var f in flammen) if (f) Destroy(f); flammen.Clear(); h.lichter.RemoveAll(q => q.licht == licht); if (licht) Destroy(licht.gameObject); Wirkung.Rauch(transform.position + Vector3.up * 1.4f, new Color(.14f, .14f, .18f, .8f), 18, .6f, 2.4f, 1.8f); }
        /// Ab hier füllt sich der Schrein, bei allen zugleich. Die Feinde kommen von selbst.
        public void Beginne()
        {
            if (brennt || laedt > 0) return; int nr = h.schreine.IndexOf(this); Spiel.I.Melde(Anlass.Schrein, q => q.B(nr)); laedt = 3.2f; Spiel.I.ui.Hinweis(Ge.halten); Wirkung.Zeichne(Zeichen.Siegel, transform.position, 3, Schein * 1.6f, 3.4f); Ton.Spiele("Segen", transform.position); if (!Netz.Gast && !laterne) Spiel.I.Hinterhalt(transform.position);
        }
        void Update() { if (laedt <= 0) return; laedt -= Time.deltaTime; if (Random.value < Time.deltaTime * 26) Wirkung.Glut(transform.position + Vector3.up * Hoch, Lampe || laterne ? Schein : new Color(1, .6f, .25f), 1, .3f, .6f, .6f, 1.5f); if (laedt <= 0) Brenne(false); }
        public bool Schuetzt(Vector3 p) { p -= transform.position; p.y = 0; return brennt && !geloescht && p.sqrMagnitude < 81; }
    }

    /// Siegeltür zur Mutterhalle.
    public class Siegeltor : MonoBehaviour
    {
        Hallen h; Vector3 ort; Vector2Int d; float auf = -1; public bool Offen => auf >= 0;
        public void Richte(Hallen ha, Vector2Int di, Vector3 o) { h = ha; d = di; ort = o; Sperre(false); }
        void Sperre(bool frei) { for (int a = -2; a < 2; a++) for (int b = -1; b < 1; b++) h.gitter.Setze(Mathf.RoundToInt(ort.x) + (d.x == 0 ? a : b), Mathf.RoundToInt(ort.z) + (d.x == 0 ? b : a), frei); }
        public void Oeffne() { if (auf >= 0) return; auf = 0; Ton.Spiele("Tor", ort); Spiel.I.Wackle(.6f); }
        public void Schliesse() { auf = -1; transform.localPosition = ort; Sperre(false); }
        void Update() { if (auf < 0 || auf > 3) return; auf += Time.deltaTime; transform.localPosition = ort + Vector3.down * Mathf.SmoothStep(0, 5, auf / 3); if (Random.value < Time.deltaTime * 30) Wirkung.Rauch(ort + new Vector3(Random.Range(-1.8f, 1.8f) * (d.x == 0 ? 1 : 0), .2f, Random.Range(-1.8f, 1.8f) * (d.x == 0 ? 0 : 1)), new Color(.4f, .37f, .34f, .5f), 1); if (auf >= 1.6f) Sperre(true); }
    }

    public class Truhe : Ding
    {
        public bool gross; bool offen; Transform deckel; float t; public override bool Nutzbar => !offen; public override string Text => gross ? "Truhe der Grenzwacht öffnen" : "Truhe öffnen";
        void Start() { deckel = Bestand.Stelle("TruheDeckel", new Vector3(0, .56f, 0), 0, transform).transform; var b = deckel.GetComponent<MeshFilter>().sharedMesh.bounds; float hz = Mathf.Abs(b.min.z) > Mathf.Abs(b.max.z) ? 1 : -1; deckel.localPosition = new Vector3(0, .56f, .33f * hz); vz = hz; }
        float vz = 1;
        public override void Nutze(Spieler s) { offen = true; Ton.Spiele("Truhe", transform.position); Wirkung.Glut(transform.position + Vector3.up * .7f, new Color(1, .8f, .4f), 16, .3f, .6f, .9f, 2); Wirkung.Licht(transform.position + Vector3.up, new Color(1, .8f, .4f), 30, 7, 1); var v = -transform.forward; Spiel.I.Spaeter(.35f, () => { for (int i = 0; i < (gross ? 3 : 1); i++) Fund.Wirf(Beute.Wuerfle(Spiel.I.Beutestufe, Spiel.I.Fundglueck + (gross ? 1.5f : .3f), gross ? 1 : 0), transform.position + v * 1.3f); Fund.WirfGlut(Random.Range(6, 12) * (gross ? 3 : 1) + Spiel.I.Gefahr * 2, transform.position + v * 1.4f); }); }
        void Update() { if (!offen || t >= 1) return; t += Time.deltaTime * 2.4f; deckel.localRotation = Quaternion.Euler(vz * -105 * Mathf.SmoothStep(0, 1, t), 0, 0); }
    }

    public class Urne : MonoBehaviour
    {
        public static Urne Setze(Transform e, Vector3 p, int nr) { var v = Bestand.I.deko; var g = Instantiate(v[nr % v.Length], e); g.transform.localPosition = p; g.transform.localRotation = Quaternion.Euler(0, nr * 37, 0) * g.transform.localRotation; return g.AddComponent<Urne>(); }
        bool weg; public void Zerbrich() { if (weg) return; weg = true; var p = transform.position; Ton.Spiele("Urne", p); Wirkung.Splitter(p + Vector3.up * .3f, new Color(.55f, .42f, .32f, 1), 16, 5); Wirkung.Rauch(p + Vector3.up * .3f, new Color(.4f, .36f, .32f, .4f), 3, .2f, .8f, .7f); float r = Random.value; if (r < .3f) Fund.WirfGlut(Random.Range(1, 4), p); else if (r < .34f) Fund.Wirf(Beute.Wuerfle(Spiel.I.Beutestufe, Spiel.I.spieler.w["fund"]), p); Destroy(gameObject); }
    }

    /// Beute am Boden: Stück mit Lichtsäule, Stein oder Glut. Glut und Steine fliegen von selbst zum Helden.
    [Unity.Scripting.LifecycleManagement.AutoStaticsCleanup] public partial class Fund : Ding
    {
        public Stueck stueck; int glut; string stein; Color farbe; Vector3 ziel, von; float t, funkeln; Transform bild; bool zieht, da; readonly List<object> zeichen = new(); static Mesh kristall;
        public override bool Nutzbar => stueck != null && t > .5f; public override string Text => stueck?.name;
        static Fund Neu(Vector3 p) { var g = new GameObject("Fund"); g.transform.SetParent(Spiel.I.hallen.transform, false); var f = g.AddComponent<Fund>(); f.von = p; var G = Spiel.I.hallen.gitter; var q = Random.insideUnitCircle * 1.5f; f.ziel = G.Bewege(new Vector3(p.x, 0, p.z), new Vector3(q.x, 0, q.y), .4f); g.transform.position = p; f.griff = .5f; return f; }
        public static void Wirf(Stueck s, Vector3 p)
        {
            var f = Neu(p); f.stueck = s; f.farbe = s.Farbe; var b = f.bild = new GameObject("Bild").transform; b.SetParent(f.transform, false); var held = Bestand.I.Figur(Spiel.I.spieler.held.Klasse.figur).GetComponent<Figur>();
            if (s.platz == "Waffe" && held.waffe) { var i = Instantiate(held.waffe, b); i.transform.localPosition = Vector3.up * .1f; i.transform.localRotation = Quaternion.Euler(90, 40, 0); i.transform.localScale = Vector3.one; } else Bestand.Stelle("Truhe", Vector3.zero, 45, b, s.platz is "Amulett" or "Ring" ? .28f : s.platz == "Rüstung" ? .5f : .4f);
            if (Random.value < .16f + s.seltenheit * .06f) WirfStein(Beute.Stein(Spiel.I.held, s.stufe, Spiel.I.spieler.w["fund"]), p);
        }
        /// Ein geschliffener Stein in der Farbe seines Elements.
        public static void WirfStein(string id, Vector3 p)
        {
            var st = Daten.I.SteinVon(id); if (st == null) return; var f = Neu(p); f.stein = id; f.farbe = Daten.I.ElementFarbe(st.element); var b = f.bild = new GameObject("Stein").transform; b.SetParent(f.transform, false); b.localPosition = Vector3.up * .55f; b.localScale = Vector3.one * (.13f + st.guete * .045f);
            b.gameObject.AddComponent<MeshFilter>().sharedMesh = Kristall(); var r = b.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = Bestand.I.geist; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; var m = new MaterialPropertyBlock(); m.SetColor("_BaseColor", f.farbe * 1.5f); r.SetPropertyBlock(m);
        }
        /// Sechsseitig, oben kurz, unten lang, harte Kanten.
        static Mesh Kristall()
        {
            if (kristall) return kristall; var v = new List<Vector3>(); var d = new List<int>(); void Dreieck(Vector3 a, Vector3 b, Vector3 c) { d.Add(v.Count); d.Add(v.Count + 1); d.Add(v.Count + 2); v.Add(a); v.Add(b); v.Add(c); }
            for (int i = 0; i < 6; i++) { float a = i * Mathf.PI / 3, b = (i + 1) * Mathf.PI / 3; var p = new Vector3(Mathf.Cos(a), .25f, Mathf.Sin(a)); var q = new Vector3(Mathf.Cos(b), .25f, Mathf.Sin(b)); Dreieck(new Vector3(0, 1, 0), q, p); Dreieck(new Vector3(0, -1.7f, 0), p, q); }
            kristall = new Mesh { name = "Kristall" }; kristall.SetVertices(v); kristall.SetTriangles(d, 0); kristall.RecalculateNormals(); kristall.RecalculateBounds(); return kristall;
        }
        public static void WirfGlut(int n, Vector3 p) { while (n > 0) { int k = Mathf.Min(n, Mathf.Max(1, n / 3)); n -= k; var f = Neu(p); f.glut = Mathf.RoundToInt(k * (1 + Spiel.I.spieler.w["fund"])); } }

        /// Je seltener, desto höher, breiter und reicher: Schlicht nur ein Schein, Blau ein Faden, Gold eine Säule mit Ring,
        /// Überliefert eine Doppelsäule mit Siegel und Glut, Hausstück eine silbergrüne Säule im Netzkreis.
        void Leuchte()
        {
            void Z(Zeichen a, float r, float hell, float lang = 0, float gier = 0) => zeichen.Add(Wirkung.Zeichne(a, ziel, r, farbe * hell, 1, gier, 0, lang, null, true));
            if (stein != null) { Z(Zeichen.Schein, .7f, .6f); Z(Zeichen.Strahl, .12f, 1.1f, 1.8f); Ton.Spiele("Fund", ziel, .7f); return; }
            int s = stueck.seltenheit; Z(Zeichen.Schein, .7f + s * .3f, .25f + s * .2f);
            switch (s)
            {
                case 0: break;
                case 1: Z(Zeichen.Strahl, .22f, .9f, 2.6f); break;
                case 2: Z(Zeichen.Strahl, .42f, 1.5f, 4.6f); Z(Zeichen.Strahl, .14f, 2.4f, 5.4f); Z(Zeichen.Siegel, .8f, .8f); break;
                case 3: Z(Zeichen.Strahl, .75f, 1.4f, 7.5f); Z(Zeichen.Strahl, .22f, 3.2f, 9); Z(Zeichen.Siegel, 1.35f, 1.7f); Z(Zeichen.Siegel, .75f, 1.2f, 0, 30); break;
                default: Z(Zeichen.Strahl, .65f, 1.3f, 7); Z(Zeichen.Strahl, .2f, 2.8f, 8.4f); Z(Zeichen.Netz, 1.3f, 1.3f); Z(Zeichen.Siegel, .8f, 1.3f); break;
            }
            Wirkung.Funken(ziel + Vector3.up * .2f, farbe * 1.5f, 6 + s * 8); Ton.Spiele(s >= 2 ? "FundSelten" : "Fund", ziel); if (s >= 2) Wirkung.Licht(ziel + Vector3.up, farbe, s >= 3 ? 60 : 26, s >= 3 ? 12 : 7, s >= 3 ? 1.5f : .8f); if (s >= 3) { Wirkung.Zeichne(Zeichen.Welle, ziel, 3.2f, farbe * 2, .8f); Spiel.I.Wackle(.3f); }
        }
        void Update()
        {
            t += Time.deltaTime; var s = Spiel.I.spieler; if (!s) return; if (t < .5f) { float k = t / .5f; transform.position = Vector3.Lerp(von, ziel, k) + Vector3.up * Mathf.Sin(k * Mathf.PI) * 1.4f; if (glut > 0) Wirkung.Glut(transform.position, new Color(1, .55f, .15f), 1, .03f, .25f, .2f, 0); return; }
            if (!da) { da = true; if (!zieht) transform.position = ziel; if (glut == 0) Leuchte(); } var d = s.transform.position - transform.position; d.y = 0; float weit = d.magnitude;
            if (stueck != null) { if (stueck.seltenheit < 2 || weit > 22) return; funkeln -= Time.deltaTime; if (funkeln > 0) return; funkeln = stueck.seltenheit >= 3 ? .09f : .22f; var q = Random.insideUnitCircle * .5f; Wirkung.Glut(ziel + new Vector3(q.x, .2f, q.y), farbe * 1.2f, 1, .05f, .16f, 1.5f, 1.8f); return; }
            if (stein != null) bild.localRotation = Quaternion.Euler(0, t * 90, 0); if (weit < (stein != null ? 3.2f : 4.5f)) { if (!zieht) Loesche(); zieht = true; }
            if (zieht) { transform.position += d.normalized * Time.deltaTime * 13; if (weit < .6f) { if (stein != null) NimmStein(s); else NimmGlut(s); Destroy(gameObject); return; } }
            if (glut > 0 && Random.value < Time.deltaTime * 14) Wirkung.Glut(transform.position + Vector3.up * .25f, new Color(1, .55f, .15f), 1, .06f, .35f, .4f, .5f);
        }
        void NimmGlut(Spieler s) { s.held.glut += glut; Spiel.I.ui.Zahl(s.Brust + Vector3.up * .6f, $"+{glut} Glut", new Color(1, .65f, .25f), false); Ton.Spiele("Glut", transform.position, .6f); s.Erbe("glut", transform.position); }
        void NimmStein(Spieler s) { var st = Daten.I.SteinVon(stein); s.held.SteinDazu(stein); Spiel.I.ui.Gefunden(new Stueck { platz = "Stein", name = st.name, grund = stein, seltenheit = st.guete }); Ton.Spiele("Aufheben", transform.position); Wirkung.Funken(s.Brust, farbe * 1.5f, 8, 4); }
        public override void Nutze(Spieler s) { if (!s.held.Aufheben(stueck)) { if (stueck.seltenheit > 1) { Spiel.I.ui.Hinweis("Der Rucksack ist voll"); return; } s.held.glut += stueck.Glutwert; Spiel.I.ui.Hinweis($"Rucksack voll: {stueck.name} eingeschmolzen, {stueck.Glutwert} Glut"); Ton.Spiele("Glut", transform.position); Destroy(gameObject); return; } Spiel.I.ui.Gefunden(stueck); Ton.Spiele("Aufheben", transform.position); Destroy(gameObject); }
        void Loesche() { foreach (var z in zeichen) Wirkung.Ende(z); zeichen.Clear(); }
        protected override void OnDisable() { base.OnDisable(); Loesche(); }
    }

    /// Abgang zur nächsten Halle, erscheint nach dem Sieg.
    public class Abgang : Ding
    {
        public static void Setze(Vector3 p) { var g = new GameObject("Abgang"); g.transform.SetParent(Spiel.I.hallen.transform, false); g.transform.position = p; g.AddComponent<Abgang>(); }
        public override string Text => Gebiet.W(Spiel.I.held.Gebiet.weiter, Spiel.I.held.Strecke); void Start() { griff = 1.8f; Wirkung.Zeichne(Zeichen.Siegel, transform.position, 2.4f, new Color(.6f, 1.2f, 1.6f), 1, 0, 0, 0, null, true); Wirkung.Zeichne(Zeichen.Strahl, transform.position, 1.6f, new Color(.35f, .7f, 1f), 1, 0, 0, 7, null, true); var l = gameObject.AddComponent<Light>(); l.type = LightType.Point; l.color = new Color(.5f, .8f, 1); l.range = 12; l.intensity = 35; }
        public override void Nutze(Spieler s) => Spiel.I.Tiefer();
    }

    /// In der Zuflucht des Abstiegs: führt Helden, die schon vor Akt IX hier unten standen, einmal zurück ins Jahr 3012. Danach kommen sie wieder hier an.
    public class Rueckweg : Ding
    {
        public static void Setze(Hallen h) { var g = new GameObject("Rueckweg"); g.transform.SetParent(h.transform, false); g.transform.position = h.gitter.Schiebe(h.start + new Vector3(3.6f, 0, 2.2f), .6f); g.AddComponent<Rueckweg>(); }
        public override string Text => "Zurück in das Jahr 3012 (Akt IX)"; void Start() { griff = 1.8f; Wirkung.Zeichne(Zeichen.Siegel, transform.position, 2f, new Color(1.6f, .9f, .4f), 1, 0, 0, 0, null, true); var l = gameObject.AddComponent<Light>(); l.type = LightType.Point; l.color = new Color(1, .7f, .4f); l.range = 9; l.intensity = 25; }
        public override void Nutze(Spieler s) => Spiel.I.Zurueck();
    }
}
