using System.Collections.Generic;
using UnityEngine;

namespace Nachtjahre
{
    /// Fliegende Geschosse beider Seiten, aus einem Vorrat. Was ein Geschoss des Helden kann, steht in den Regeln seiner Fähigkeit.
    [Unity.Scripting.LifecycleManagement.AutoStaticsCleanup] public partial class Geschoss : MonoBehaviour, IFunk
    {
        /// Eigene Nummer für die Mitspieler, bei fremden Geschossen deren Nummer. Fremde sind nur Bild: Sie treffen nichts.
        public ushort Funk { get; set; } Kaempe fern; bool geplatzt; Vector3 gesagt;
        static readonly Stack<Geschoss> frei = new(); static readonly List<Geschoss> da = new(); static Mesh kugel; static MaterialPropertyBlock mpb; static int lichter;
        static Material schweif; static Material Schweif { get { if (!schweif) { var sh = Resources.Load<Shader>("Spur"); schweif = sh ? new Material(sh) { name = "Schweif" } : Bestand.I.geist; } return schweif; } }
        Wesen von; Faehigkeit f; Vector3 r; float weit, tempo, radius, schaden; int durch; bool sucht, feind; Color c; readonly HashSet<Wesen> traf = new(); Wildtier tier; TrailRenderer spur; MeshRenderer bild; MeshFilter netz; Light licht; string element, form; GameObject speer;
        bool kehrt, zurueck, legt, leuchtet; float kreisT, winkel, takt, entlaedt, seitLache, dreh; int springt, gabel, abprall; bool nachsprung; Gegner naechstes; Vector3 anfang;
        static readonly int Grund = Shader.PropertyToID("_BaseColor");

        static Geschoss Hole()
        {
            while (frei.Count > 0) { var a = frei.Pop(); if (a) { da.Add(a); return a; } }
            var g = new GameObject("Geschoss"); g.transform.SetParent(Spiel.I.transform, false); var s = g.AddComponent<Geschoss>(); if (!kugel) { var q = GameObject.CreatePrimitive(PrimitiveType.Sphere); kugel = q.GetComponent<MeshFilter>().sharedMesh; Destroy(q); }
            var b = new GameObject("Kern"); b.transform.SetParent(g.transform, false); s.netz = b.AddComponent<MeshFilter>(); s.bild = b.AddComponent<MeshRenderer>(); s.bild.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            s.spur = g.AddComponent<TrailRenderer>(); s.spur.sharedMaterial = Schweif; s.spur.time = .16f; s.spur.widthCurve = AnimationCurve.Linear(0, 1, 1, 0); s.spur.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; s.spur.minVertexDistance = .1f;
            s.licht = g.AddComponent<Light>(); s.licht.type = LightType.Point; s.licht.range = 4.5f; da.Add(s); return s;
        }
        /// winkel: Platz auf der Kreisbahn, wenn mehrere zugleich kreisen
        public static Geschoss Wirf(Spieler von, Vector3 p, Vector3 r, Faehigkeit f, Color c, float winkel = 0)
        {
            var g = Hole(); g.Los(von, p, r, f.reichweite, f.tempo, f.radius, c, f.element); g.f = f; g.durch = f.durch; g.feind = false; g.sucht = f.R("sucht") > 0; g.kehrt = f.R("kehrt") > 0; g.kreisT = f.R("kreist"); g.springt = Mathf.RoundToInt(f.R("springt")); g.gabel = Mathf.RoundToInt(f.R("gabel")); g.abprall = Mathf.RoundToInt(f.R("abprall")); g.entlaedt = f.R("entlaedt"); g.nachsprung = !f.nebenbei && von.held.Regel("springer") > 0; g.legt = f.durch >= 50 && f.R("lache") > 0;
            g.winkel = Mathf.Atan2(g.r.z, g.r.x) + winkel * Mathf.Deg2Rad; g.Gestalt(f);
            if (Nachtjahre.Funk.Dran) { g.Funk = Nachtjahre.Funk.Griff(); g.gesagt = g.r; Netz.Neu(Post.Geschoss).U(g.Funk).V(p).V(g.r * 100).C(c).S(f.form).S(f.stamm).S(f.element).J(f.nebenbei).U(f.anzahl).U(f.grund).F(f.tempo).F(f.radius).F(g.kehrt ? 60 : f.reichweite).F(g.kreisT).G(g.winkel).J(f.art == "wurf").Fest(); } return g;
        }
        /// Das Geschoss eines Mitspielers, nur zum Ansehen
        public static Geschoss Zeige(Kaempe von, Puffer p)
        {
            var ort = p.V(); var ri = p.V(); var c = p.C(); var f = new Faehigkeit { form = p.S(), stamm = p.S(), element = p.S(), nebenbei = p.J(), anzahl = p.U(), grund = p.U(), tempo = p.F(), radius = p.F(), reichweite = p.F() }; float kreis = p.F(), w = p.G(); f.art = p.J() ? "wurf" : "geschoss"; if (!von) return null;
            var g = Hole(); g.Los(von, ort, ri, f.reichweite + 2, f.tempo, f.radius, c, f.element); g.f = f; g.feind = false; g.fern = von; g.kreisT = kreis; g.winkel = w; g.Gestalt(f); return g;
        }
        public void Drehe(Puffer p) { transform.position = p.V(); r = p.V().normalized; if (r.sqrMagnitude > .1f) transform.rotation = Quaternion.LookRotation(r); }
        public void Beende(Puffer p) { transform.position = p.V(); if (p.J()) Platz(); Weg(); }
        public void Fort() => Weg();
        void Fernflug(float dt)
        {
            if (!fern) { Weg(); return; } Zier(dt); if (kreisT > 0) { kreisT -= dt; bool wurf = f.art == "wurf"; winkel += dt * (wurf ? 3.6f : 4.6f); var soll = fern.Brust + new Vector3(Mathf.Cos(winkel), 0, Mathf.Sin(winkel)) * (wurf ? 2.7f : 1.9f); r = new Vector3(-Mathf.Sin(winkel), 0, Mathf.Cos(winkel)); transform.SetPositionAndRotation(Vector3.Lerp(transform.position, soll, dt * 14), Quaternion.LookRotation(r)); return; }
            float s = tempo * dt; transform.position += r * s; if ((weit -= s) < 0) Weg();
        }
        public static void WirfFeind(Wesen von, Vector3 p, Vector3 r, float schaden, float tempo, Color c, string element, float gross = .4f, bool speer = false) { if (Nachtjahre.Funk.Dran) Netz.Neu(Post.Feindwurf).U(Nachtjahre.Funk.Nr(von)).V(p).V(r).F(schaden).F(tempo).C(c).S(element).F(gross).J(speer).Fest(); var g = Hole(); g.Los(von, p, r, 18, tempo, gross, c, element); if (speer) { if (!g.speer) g.speer = Instantiate(Bestand.I.speer, g.transform); g.speer.SetActive(true); g.speer.transform.localScale = Vector3.one * (gross < .35f ? .5f : 1); g.bild.enabled = false; g.spur.startWidth = .07f; g.spur.startColor = new Color(c.r, c.g, c.b, .5f) * .45f; g.licht.intensity = 1.5f; } g.schaden = schaden; g.feind = true; g.durch = 0; g.f = null; }
        void Los(Wesen v, Vector3 p, Vector3 ri, float w, float t, float rad, Color farbe, string el)
        {
            Funk = 0; fern = null; geplatzt = false; von = v; r = ri; r.y = 0; r.Normalize(); weit = w; tempo = t; radius = rad; c = farbe; element = el; form = null; traf.Clear(); sucht = kehrt = zurueck = legt = nachsprung = false; kreisT = takt = entlaedt = seitLache = dreh = 0; springt = gabel = abprall = 0; naechstes = null; anfang = p; transform.SetPositionAndRotation(p, Quaternion.LookRotation(r)); gameObject.SetActive(true); spur.time = .16f; spur.Clear(); bild.enabled = true; if (speer) speer.SetActive(false); spur.startWidth = rad * .75f; spur.startColor = c * 1.5f; spur.endColor = new Color(c.r, c.g, c.b, 0);
            leuchtet = lichter < 7; licht.enabled = leuchtet; if (leuchtet) lichter++; licht.color = c; licht.intensity = 7; Kern(new Vector3(rad * .32f, rad * .32f, rad * (t > 24 ? 2.6f : 1f)));
        }
        void Kern(Vector3 gross) { netz.sharedMesh = kugel; bild.sharedMaterial = Bestand.I.geist; mpb ??= new MaterialPropertyBlock(); mpb.Clear(); mpb.SetColor(Grund, c * 1.7f); bild.SetPropertyBlock(mpb); var t = bild.transform; t.localPosition = Vector3.zero; t.localRotation = Quaternion.identity; t.localScale = gross; }
        /// Körper nach der Form der Fähigkeit. Was keine eigene hat, bleibt ein Lichtkern.
        void Gestalt(Faehigkeit f)
        {
            form = f.nebenbei && f.form is not ("messer" or "kelle") ? "scherbe" : f.form; string k; float g = 1; if (form == "eule") { tier = Wildtier.Baue("Eule", transform, f.anzahl > 1 ? .9f : 1.35f, c); if (tier) { bild.enabled = false; spur.startWidth = .22f; spur.time = .35f; return; } } switch (form)
            {
                case "enterhaken": k = "haken"; g = 1.25f; spur.startWidth = .10f; spur.time = .55f; spur.startColor = new Color(.46f, .37f, .26f, .9f); spur.endColor = new Color(.46f, .37f, .26f, .6f); break; case "warmerriss": k = "glut"; g = .34f; dreh = 500; spur.startWidth = .05f; spur.time = .1f; break; case "gischt": k = "kugel"; g = .30f; spur.startWidth = .26f; spur.time = .22f; break;
                case "glutlanze": k = "lanze"; g = .85f; spur.startWidth = .42f; spur.time = .26f; break; case "kettenglied": k = "kettenglied"; g = 1.5f; dreh = 620; spur.startWidth = .14f; spur.time = .18f; break;
                case "kelle": k = "kugel"; g = f.nebenbei ? .28f : .38f; spur.startWidth = .30f; spur.time = .20f; break; case "schiffsnagel": k = "nagel"; g = .95f; spur.startWidth = .07f; spur.time = .16f; break;
                case "ton": k = "kugel"; g = .20f; spur.startWidth = .16f; spur.time = .28f; break; case "summen": k = "kugel"; g = .16f; spur.startWidth = .24f; spur.time = .5f; break; case "baumeister": k = "stein"; g = .75f; dreh = 340; spur.startWidth = .14f; break;
                case "wurfaxt": k = "axt"; g = 1.15f; dreh = 1100; spur.startWidth = .34f; spur.time = .20f; break;
                case "messer": case "gedeck": k = "messer"; g = form == "gedeck" ? .85f : .95f; dreh = 1300; spur.startWidth = .09f; spur.time = .16f; break;
                case "kiesel": k = "stein"; g = .42f; dreh = 700; spur.startWidth = .30f; spur.time = .22f; break;
                case "wortbruch": k = "rad"; g = .85f; dreh = 900; spur.startWidth = .55f; spur.time = .3f; break;
                case "planke": k = "planke"; g = f.anzahl == 1 ? 1.5f : .85f; dreh = 700; spur.startWidth = .10f; break; case "blaulampe": k = "laterne"; g = .85f; spur.startWidth = .34f; spur.time = .3f; break; case "schwimmlicht": k = "boot"; g = .95f; spur.startWidth = .3f; spur.time = .6f; break;
                case "wurzel": k = "dorn"; g = 1.5f; spur.startWidth = .22f; spur.time = .4f; break;
                case "speer": k = "speer"; g = 1.1f; spur.time = .2f; break; case "lanze": k = "speer"; g = 1.7f; spur.time = .34f; spur.startWidth = .8f; break; case "fackel": k = "fackel"; g = 1.1f; dreh = 900; spur.time = .3f; break; case "pfeil": k = "pfeil"; g = 1.2f; spur.startWidth = .12f; break; case "feder": k = "pfeil"; g = 1; spur.startWidth = .28f; spur.time = .30f; break; case "splitterpfeil": k = "nadel"; g = 1.5f; dreh = 0; spur.startWidth = .16f; break; case "blitzpfeil": k = "pfeil"; g = 2.1f; spur.startWidth = .5f; spur.time = .26f; break; case "reifpfeil": case "giftpfeil": k = "pfeil"; g = 1.35f; spur.startWidth = .2f; break;
                case "schwarzdocht": k = "kugel"; g = .3f; spur.startWidth = .34f; spur.time = .24f; break; case "salz": k = "kristall"; g = .55f; dreh = 420; spur.startWidth = .12f; spur.time = .2f; break;
                case "kristall": k = "kristall"; g = .8f; dreh = 300; break; case "eisspeer": k = "eisspeer"; g = 1.15f; spur.startWidth = .55f; spur.time = .24f; break; case "glutball": k = "kugel"; g = .5f; spur.startWidth = .5f; spur.time = .26f; break; case "kugelblitz": k = "kugel"; g = .85f; dreh = 200; spur.startWidth = .3f; break; case "stein": k = "stein"; g = radius * 1.6f; dreh = 500; spur.startWidth = .2f; break; case "prisma": k = "kristall"; g = 1.15f; dreh = 240; break;
                case "funke": k = "stern"; g = .55f; dreh = 500; spur.time = .24f; break; case "rad": k = "rad"; g = 1.35f; dreh = 700; spur.startWidth = .5f; break; case "mondsplitter": k = "klinge"; g = .62f; dreh = 620; spur.time = .24f; break; case "faden": k = "spindel"; g = .42f; spur.startWidth = .10f; spur.time = .45f; break; case "nadel": k = "nadel"; g = 1.25f; spur.startWidth = .07f; spur.time = .3f; break; case "samen": k = "dorn"; g = .5f; spur.startWidth = .10f; dreh = 700; break; case "splitter": k = "klinge"; g = .5f; dreh = 900; break; case "scherbe": k = "kristall"; g = .42f; spur.startWidth = .14f; break; default: return;
            }
            netz.sharedMesh = Koerper.Netz(k); Koerper.Faerbe(bild, k, c); bild.transform.localScale = Vector3.one * g; if (form == "warmerriss") bild.transform.localPosition = Vector3.down * 1.08f; else if (form == "schwimmlicht") bild.transform.localPosition = Vector3.down * 1.05f; else if (form == "schiffsnagel") bild.transform.localRotation = Quaternion.Euler(0, 180, 0); else if (form == "blaulampe") bild.transform.localRotation = Quaternion.Euler(-90, 0, 0);
        }
        bool Wand(Vector3 p) => !Spiel.I.hallen.gitter.Frei(p) && (feind || !Wall.An(p));
        void Update()
        {
            float dt = Time.deltaTime; if (dt <= 0) return; var sp = Spiel.I.spieler; if (!sp || !Spiel.I.hallen) { Weg(); return; } if (fern is not null) { Fernflug(dt); return; } using var _kreis = Nachtjahre.Funk.In(feind ? Nachtjahre.Funk.Kreis.Aus : Nachtjahre.Funk.Kreis.Held); if (Funk != 0 && Netz.Takt && Vector3.Angle(r, gesagt) > 4) { gesagt = r; Netz.Neu(Post.GeschossDreh).U(Funk).V(transform.position).V(r * 100).Lose(); } if (feind) { Feindflug(sp, dt); return; } if (sp.tot) { Weg(); return; }
            Zier(dt); if (entlaedt > 0) Entlade(sp, dt); if (kreisT > 0) { Kreise(sp, dt); return; }
            float s = tempo * dt; weit -= s; if (zurueck) { var zu = sp.Brust - transform.position; zu.y = 0; if (zu.magnitude < .9f + s) { float heim = f.R("heimbringt"); if (heim > 0 && traf.Count > 0) sp.Heile(sp.maxLeben * heim, true); Weg(); return; } r = Vector3.RotateTowards(r, zu.normalized, dt * 14, 0); if (zu.magnitude < 3) r = zu.normalized; s *= 1.25f; }
            else if (naechstes) { if (naechstes.tot) naechstes = null; else Lenke(naechstes, dt * 30); } else if (sucht) { var n = Suche(sp); if (n) Lenke(n, dt * 5); }
            var vor = transform.position; transform.SetPositionAndRotation(vor + r * s, Quaternion.LookRotation(r)); var p = transform.position;
            if (!zurueck && Wand(p)) { if (abprall > 0) { Pralle(vor, s); return; } if (kehrt) { Wende(sp); return; } Ende(sp, vor); return; } if (weit <= 0) { if (zurueck) Weg(); else if (kehrt) Wende(sp); else if (springt > 0 || f.IstGrund || f.nebenbei) Ende(sp, p, f.R("sprengung") <= 0 && f.R("lache") <= 0); else Ende(sp, p); return; }
            if (legt && (seitLache += s) > 2.6f) { seitLache = 0; Zone.Lege(sp, p, 1.4f, f.Lache(f.R("lache") * (1 + sp.held.Regel("docht"))), c, true); }
            if (f.art == "geschoss" && !zurueck) sp.Fadenspiel(p, radius);
            Triff(sp, p); foreach (var u in Spiel.I.hallen.urnen) if (u) { var d = u.transform.position - p; d.y = 0; if (d.sqrMagnitude < (radius + .4f) * (radius + .4f)) u.Zerbrich(); }
        }
        /// Treffer im Flug. Gibt der Reihe nach Sprung, Gabel, Durchschlag und Ende.
        void Triff(Spieler sp, Vector3 p)
        {
            var l = sp.Hol(p, radius + .1f); for (int i = 0; i < l.Count; i++)
            {
                var g = l[i]; if (!traf.Add(g)) continue; var ort = g.transform.position; sp.Triff(g, f, 1, r * 3, f.nebenbei ? .3f : .6f); if (!gameObject.activeSelf) break; if (gabel > 0) { Gable(sp, p, g); }
                if (kreisT > 0 || zurueck) continue; if (springt > 0) { springt--; naechstes = NaechsteBeute(sp, ort); if (naechstes) { Lenke(naechstes, 9); weit = 11; Pracht.Treffer(p, Pracht.Von(f), c, .9f); break; } springt = 0; }
                if (durch-- <= 0) { if (nachsprung) { nachsprung = false; naechstes = NaechsteBeute(sp, ort); if (naechstes) { Lenke(naechstes, 9); weit = 9; durch = 0; break; } } if (kehrt) Wende(sp); else Ende(sp, p); break; }
            }
            sp.Gib(l);
        }
        Gegner NaechsteBeute(Spieler sp, Vector3 p) => sp.Naechster(p, 7.5f, traf2(sp), true); static readonly List<Gegner> schon = new(); List<Gegner> traf2(Spieler sp) { schon.Clear(); foreach (var w in traf) if (w is Gegner g && g) schon.Add(g); return schon; }
        void Gable(Spieler sp, Vector3 p, Gegner g)
        {
            int n = gabel; gabel = 0; bool rund = n >= 4; for (int i = 0; i < n; i++) { float a = rund ? i * 360f / n + 18 : (i - (n - 1) / 2f) * (n == 2 ? 46 : 32); var k = Wirf(sp, p, Quaternion.Euler(0, a, 0) * r, f.Splitter, form == "prisma" ? Color.HSVToRGB(i / (float)n, .55f, 1) : c); k.traf.Add(g); if (form == "stein") { k.form = "stein"; k.netz.sharedMesh = Koerper.Netz("stein"); Koerper.Faerbe(k.bild, "stein", c); } }
        }
        Gegner Suche(Spieler sp) { Gegner n = null; float b = 7; var alle = Gegner.Alle; for (int i = 0; i < alle.Count; i++) { var g = alle[i]; if (g.tot || g.friedlich || !g.wach || traf.Contains(g)) continue; var d = g.transform.position - transform.position; d.y = 0; float m = d.magnitude; if (m < b && Vector3.Angle(r, d) < 60) { b = m; n = g; } } return n; }
        void Lenke(Gegner n, float bogen) { var d = n.transform.position - transform.position; d.y = 0; if (d.sqrMagnitude > .01f) r = Vector3.RotateTowards(r, d.normalized, bogen, 0); }
        void Wende(Spieler sp) { if (f.R("sprengung") > 0) { Ende(sp, transform.position); return; } zurueck = true; kehrt = false; weit = 45; traf.Clear(); r = -r; if (f.R("wendet") > 0) { f = f.Kopie(); f.element = f.element == "licht" ? "dunkel" : "licht"; c = f.Farbe; spur.startColor = c * 1.5f; if (tier) tier.Schein(c); } Wirkung.Zeichne(Zeichen.Welle, transform.position, .8f, c * 1.4f, .25f); }
        void Pralle(Vector3 vor, float s) { abprall--; traf.Clear(); bool x = Wand(vor + new Vector3(r.x * (s + .1f), 0, 0)), z = Wand(vor + new Vector3(0, 0, r.z * (s + .1f))); if (x == z) r = -r; else if (x) r.x = -r.x; else r.z = -r.z; transform.SetPositionAndRotation(vor, Quaternion.LookRotation(r)); weit = Mathf.Max(weit, 7); Wirkung.Funken(vor, c * 1.5f, 8, 5); Ton.Spiele("Einschlag_erde", vor, .3f); }
        void Kreise(Spieler sp, float dt)
        {
            float vorT = kreisT; kreisT -= dt; float weite = f.art == "wurf" ? 2.7f : 1.9f; winkel += dt * (f.art == "wurf" ? 3.6f : 4.6f); var soll = sp.Brust + new Vector3(Mathf.Cos(winkel), 0, Mathf.Sin(winkel)) * weite; r = new Vector3(-Mathf.Sin(winkel), 0, Mathf.Cos(winkel)); transform.SetPositionAndRotation(Vector3.Lerp(transform.position, soll, dt * 14), Quaternion.LookRotation(r));
            if ((takt -= dt) <= 0) { takt = .55f; traf.Clear(); } kreisT = Mathf.Max(kreisT, .0001f); Triff(sp, transform.position); if (!gameObject.activeSelf) return; kreisT = vorT - dt; if (kreisT > 0) return; if (f.art == "wurf") { Platz(); Weg(); return; } traf.Clear(); weit = f.reichweite; var n = sp.Naechster(transform.position, 9, null, true); if (n) { Lenke(n, 9); sucht = true; }
        }
        void Entlade(Spieler sp, float dt) { if ((seitEntladen -= dt) > 0) return; seitEntladen = .38f; var n = sp.Naechster(transform.position, 4.6f); if (!n) return; Wirkung.Zickzack(transform.position, n.Brust, .2f, c * 1.7f, .2f); sp.Triff(n, f.Neben, entlaedt, Vector3.zero, .4f); }
        float seitEntladen;
        void Zier(float dt)
        {
            using var _still = Nachtjahre.Funk.Still(); var p = transform.position; if (dreh > 0) { var t = bild.transform; if (form is "rad" or "mondsplitter" or "splitter" or "funke") t.localRotation = Quaternion.Euler(form == "rad" ? 18 : 0, Time.time * dreh, 0); else if (form is "fackel" or "messer" or "gedeck" or "wurfaxt") t.localRotation = Quaternion.Euler(Time.time * dreh, 0, 0); else t.localRotation = Quaternion.Euler(Time.time * dreh * .7f, Time.time * dreh * .4f, 0); }
            float w = Random.value; switch (form)
            {
                case "warmerriss": { var u = p; u.y = 0; if (w < dt * 17) Koerper.Steige("spalt", u, Quaternion.LookRotation(r) * Quaternion.Euler(0, Random.Range(-14, 14), 0), new Color(1f, .42f, .11f), 1.15f, .75f); if (w < dt * 26) Pracht.Teile(3, u + Vector3.up * .1f, new Color(.34f, .28f, .22f, .5f), 1, .15f, .7f, .6f, Vector3.up * .8f, .5f); if (w < dt * 16) Pracht.Teile(0, u + Vector3.up * .15f, new Color(.85f, .34f, .09f), 1, .1f, .5f, .4f, Vector3.up * 1.3f, .2f); break; }
                case "gischt": if (w < dt * 50) Pracht.Teile(5, p, new Color(.62f, .82f, .90f), 1, .12f, .13f, .5f, -r * 2 + Vector3.up * .6f, .6f); if (w < dt * 16) Pracht.Teile(3, p, new Color(.80f, .88f, .90f, .4f), 1, .1f, .7f, .4f, -r, .2f); break;
                case "glutlanze": if (w < dt * 60) Pracht.Teile(0, p + r * Random.Range(-.6f, .9f), c, 1, .06f, .7f, .35f, -r * 2 + Vector3.up * .4f, .3f); if (w < dt * 24) Wirkung.Funken(p + r * .9f, c * 1.3f, 1, 2); break; case "kettenglied": if (w < dt * 14) Pracht.Teile(2, p, c, 1, .1f, .22f, .5f, -r, .3f); break;
                case "kelle": if (w < dt * 44) Pracht.Teile(5, p, c, 1, .10f, .14f, .5f, -r * 1.5f, .5f); if (w < dt * 20) Pracht.Teile(0, p, c * .9f, 1, .08f, .5f, .3f, -r + Vector3.up * .5f, .3f); break; case "schiffsnagel": if (w < dt * 10) Wirkung.Funken(p, new Color(1f, .62f, .26f), 1, 1.5f); break;
                case "ton": if (w < dt * 16) Wirkung.Zeichne(Zeichen.Welle, new Vector3(p.x, .02f, p.z), .45f, c * .7f, .28f); if (w > 1 - dt * 14) Pracht.Teile(4, p, c, 1, .06f, .4f, .4f, Vector3.zero, .4f); break; case "summen": if (w < dt * 24) Pracht.Teile(2, p, c, 1, .08f, .28f, .7f, Vector3.up * .3f, .3f); break; case "baumeister": if (w < dt * 14) Wirkung.Splitter(p, new Color(.52f, .47f, .40f, 1), 1, 1.4f); break;
                case "wurfaxt": if (w < dt * 26) Pracht.Teile(0, p, c, 1, .15f, .5f, .35f, -r * 1.5f, .4f); if (w < dt * 20) Wirkung.Funken(p, new Color(1f, .62f, .26f), 1, 2); break;
                case "fackel": case "glutball": if (w < dt * 60) Pracht.Teile(0, p, c, 1, .12f, .8f, .4f, Vector3.up * .8f - r * 1.5f, .4f); if (w < dt * 12) Wirkung.Rauch(p, new Color(.14f, .11f, .10f, .35f), 1, .1f, .7f, .6f); break; case "kugelblitz": if (w < dt * 26) Wirkung.Zickzack(p, p + Random.onUnitSphere * 1.1f, .10f, c * 1.6f, .12f); if (w < dt * 18) Wirkung.Glut(p, c, 1, .4f, .9f, .25f); break; case "blitzpfeil": if (w < dt * 40) Wirkung.Zickzack(p, p - r * 1.6f + Random.insideUnitSphere * .8f, .12f, c * 1.7f, .16f); break;
                case "blaulampe": if (w < dt * 40) Pracht.Teile(2, p, c, 1, .12f, .45f, .5f, Vector3.zero, .3f); break; case "schwimmlicht": if (w < dt * 34) Pracht.Teile(5, p + Vector3.down * 1.05f, new Color(.70f, .88f, 1f), 1, .3f, .14f, .6f, -r * 1.5f + Vector3.up * .8f, .5f); if (w < dt * 30) Wirkung.Glut(p + Vector3.down * .5f, new Color(1f, .85f, .5f), 1, .05f, .5f, .4f, .6f); break; case "eule": if (w < dt * 26) Pracht.Teile(2, p, c, 1, .2f, .35f, .8f, Vector3.zero, .3f); break; case "wurzel": if (w < dt * 60) Koerper.Wachse("dorn", p, new Color(.40f, .32f, .19f), Random.Range(.5f, .9f), .7f, 55); if (w < dt * 16) Pracht.Teile(6, p, new Color(.55f, .85f, .32f), 1, .2f, .22f, .8f, Vector3.up, .6f); break; case "schwarzdocht": if (w < dt * 70) Pracht.Teile(7, p, c, 1, .10f, .95f, .4f, Vector3.up * .9f - r * 1.5f, .3f); if (w < dt * 20) Pracht.Teile(3, p, new Color(.04f, .03f, .05f, .6f), 1, .1f, .7f, .6f, Vector3.up * .5f, .2f); break; case "salz": if (w < dt * 30) Wirkung.Splitter(p, new Color(.93f, .91f, .84f, 1), 1, 1.2f); if (w < dt * 9) Pracht.Teile(3, p, new Color(.9f, .88f, .8f, .3f), 1, .1f, .5f, .5f, Vector3.zero, .2f); break;
                case "eisspeer": case "kristall": case "reifpfeil": if (w < dt * 40) Pracht.Teile(1, p, new Color(.72f, .92f, 1f, 1), 1, .1f, .16f, .6f, Vector3.zero, 1.2f); if (w < dt * 14) Wirkung.Rauch(p, new Color(.75f, .9f, 1f, .22f), 1, .1f, .7f, .6f); break; case "giftpfeil": case "samen": if (w < dt * 26) Wirkung.Rauch(p, new Color(.40f, .65f, .22f, .3f), 1, .1f, .5f, .6f); break; case "splitterpfeil": if (w < dt * 26) Wirkung.Splitter(p, new Color(.55f, .48f, .38f, 1), 1, 1.8f); break; case "feder": if (w < dt * 22) Pracht.Teile(4, p, c, 1, .1f, .35f, .4f, -r * 2, .5f); break; case "stein": if (w < dt * 20) Wirkung.Splitter(p, new Color(.45f, .4f, .34f, 1), 1, 1.5f); break;
                case "rad": case "lanze": if (w < dt * 45) Pracht.Teile(2, p, c, 1, radius * .6f, .6f, .6f, Vector3.zero, .5f); break; case "mondsplitter": case "splitter": if (w < dt * 24) Wirkung.Rauch(p, new Color(.10f, .06f, .16f, .5f), 1, .1f, .6f, .5f); break; case "prisma": if (w < dt * 30) Wirkung.Glut(p, Color.HSVToRGB(Random.value, .5f, 1), 1, .2f, .5f, .5f, .2f); break; case "faden": case "nadel": if (w < dt * 22) Pracht.Teile(4, p, c, 1, .08f, .5f, .6f, Vector3.zero, .5f); break; case "funke": if (w < dt * 24) Pracht.Teile(2, p, c, 1, .1f, .45f, .5f, Vector3.zero, .4f); break;
                default: if (w < dt * 14) Wirkung.Glut(p, c, 1, .08f, .38f, .35f, .2f); break;
            }
        }
        void Feindflug(Spieler sp, float dt)
        {
            float s = tempo * dt; weit -= s; transform.position += r * s; var p = transform.position; if (Random.value < dt * 22) Wirkung.Glut(p, c, 1, .08f, .38f, .35f, .2f); if (Wand(p) || weit <= 0) { if (weit > 0) Platz(); Weg(); return; }
            var d = sp.transform.position - p; d.y = 0; if (!sp.tot && d.magnitude < radius + sp.radius) { if (sp.Unverwundbar) { sp.Entgangen(von); return; } sp.Treffe(new Schlag { schaden = schaden, element = element, von = von, stoss = r * 2, zustand = .4f }); Platz(); Weg(); }
        }
        void Ende(Spieler sp, Vector3 p, bool leise = false) { var fa = f; bool ohne = legt || leise; if (!leise) Platz(); Weg(); if (!ohne) sp.Einmal(fa, new Vector3(p.x, 0, p.z), Mathf.Max(2, fa.radius * 2.4f)); }
        void Platz()
        {
            geplatzt = true; using var _still = Nachtjahre.Funk.Still(); var p = transform.position; if (feind || f == null) { Wirkung.Funken(p, c * 1.4f, 7, 4); Pracht.Treffer(p, Pracht.Von(element), c, .7f); return; } var st = Pracht.Von(f); Pracht.Treffer(p, st, c, f.nebenbei ? .55f : .6f + radius * 1.1f, r * 2); Wirkung.Licht(p, c, f.nebenbei ? 8 : 20, 5, .2f); if (!f.nebenbei) Pracht.Rest(p, f.grund > 0 ? .35f + radius * .6f : .7f + radius, st, c, f.grund > 0 ? 1.8f : 3.5f); switch (form)
            {
                case "warmerriss": { var u = p; u.y = 0; Koerper.Steige("spalt", u, Quaternion.Euler(0, Random.value * 360, 0), new Color(1f, .42f, .11f), 1.7f, 1); Pracht.Teile(0, u + Vector3.up * .2f, new Color(.95f, .38f, .10f), 6, .3f, .8f, .5f, Vector3.up * 2.2f, .7f); for (int i = 0; i < 3; i++) Koerper.Wirf("stein", u + Vector3.up * .1f, Random.onUnitSphere * 1.5f + Vector3.up * 3, Color.white, .14f, .7f, 10); break; }
                case "gischt": Pracht.Teile(5, p, new Color(.66f, .84f, .90f), 9, .15f, .14f, .6f, r + Vector3.up * 2.4f, 2); Pracht.Teile(3, p, new Color(.80f, .88f, .90f, .45f), 2, .2f, 1, .6f, Vector3.up * .6f, .6f); break; case "enterhaken": Wirkung.Funken(p, new Color(.8f, .72f, .6f), 6, 4); Koerper.Wirf("taustueck", p, -r * 5 + Vector3.up * 2, Color.white, 1, .6f, 8, 300); break;
                case "glutlanze": Pracht.Teile(0, p, c, 7, .2f, 1, .5f, r * 3 + Vector3.up, 1.6f); Wirkung.Funken(p, c * 1.4f, 9, 6); break; case "kettenglied": Koerper.Wirf("kettenglied", p, -r * 2 + Vector3.up * 3, Color.white, .9f, .8f, 11, 600); Wirkung.Funken(p, c * 1.2f, 6, 4); break;
                case "kelle": Pracht.Teile(5, p, c, 6, .15f, .17f, .6f, r + Vector3.up * 2.2f, 1.6f); Wirkung.Rauch(p, new Color(.18f, .15f, .14f, .35f), 1, .1f, .8f, .7f); break; case "schiffsnagel": Wirkung.Funken(p, new Color(1f, .66f, .30f), 5, 4); Koerper.Wirf("nagel", p, -r * 1.5f + Vector3.up * 2, Color.white, .7f, .7f, 10); break;
                case "salz": Pracht.Teile(3, p, new Color(.92f, .90f, .82f, .55f), 3, .2f, .9f, .7f, r, .8f); for (int i = 0; i < 2; i++) Koerper.Wirf("kristall", p, Random.onUnitSphere * 3 + Vector3.up * 2, c, .16f, .5f); break; case "kristall": case "eisspeer": case "prisma": case "reifpfeil": for (int i = 0; i < 3; i++) Koerper.Wirf("kristall", p, Random.onUnitSphere * 4 + Vector3.up * 2, c, .28f, .5f); break; case "stein": for (int i = 0; i < 4; i++) Koerper.Wirf("stein", p, Random.onUnitSphere * 4 + Vector3.up * 2, c, .3f, .6f); Ton.Spiele("Einschlag_erde", p, .5f); break; case "baumeister": for (int i = 0; i < 4; i++) Koerper.Wirf("stein", p, Random.onUnitSphere * 3.5f + Vector3.up * 2.4f, c, .26f, .7f); Pracht.Teile(3, p, new Color(.56f, .50f, .42f, .5f), 3, .3f, 1, .8f, Vector3.up * .5f, .7f); Ton.Spiele("Einschlag_erde", p, .5f); break; case "samen": Koerper.Wachse("dorn", new Vector3(p.x, 0, p.z), c, .7f, .9f, 25); break; case "lanze": case "blitzpfeil": Pracht.Saeule(f, new Vector3(p.x, 0, p.z), .5f, c * 2, .3f, 0, 0, 5); break;
            }
        }
        void Weg() { if (!gameObject.activeSelf) return; if (Funk != 0 && fern is null && Netz.Zuhoerer) Netz.Neu(Post.GeschossEnde).U(Funk).V(transform.position).J(geplatzt).Fest(); Funk = 0; fern = null; if (tier) { Wildtier.Gib(tier); tier = null; } if (leuchtet) { leuchtet = false; lichter--; } gameObject.SetActive(false); int i = da.IndexOf(this); if (i >= 0) { da[i] = da[^1]; da.RemoveAt(da.Count - 1); } frei.Push(this); }
        public static void AlleWeg() { for (int i = da.Count - 1; i >= 0; i--) { if (i >= da.Count) continue; if (da[i]) da[i].Weg(); else da.RemoveAt(i); } }
        public static void Leeren() { frei.Clear(); da.Clear(); lichter = 0; Zone.Leeren(); }
    }

    /// Bodenflächen, die eine Weile wirken. Aus einem Vorrat, höchstens 26 zugleich.
    [Unity.Scripting.LifecycleManagement.AutoStaticsCleanup] public partial class Zone : MonoBehaviour, IFunk
    {
        public ushort Funk { get; set; } Kaempe fern; string element; Pracht.Stoff stoff;
        static readonly Stack<Zone> frei = new(); static readonly List<Zone> da = new(); const int Hoechstens = 26;
        Spieler von; Faehigkeit f; float r, t, takt, sog, schaden; Color c; bool feind, netz, folgt, leise; float jagt, stoerT; int teilt; ParticleSystem flamme; Light licht; string form; object bild, bild2; public bool Feindlich => feind;
        /// leise: ohne eigenes Licht und Zeichenwelle, für Spuren aus vielen kleinen Flächen
        public static void Lege(Spieler von, Vector3 p, float r, Faehigkeit f, Color c, bool leise = false)
        {
            float dauer = f.dauer * (f.nebenbei ? 1 : 1 + von.held.Regel("docht")); var z = Neu(p, r, dauer, c); z.von = von; z.f = f; z.leise = leise; z.form = f.form; z.folgt = f.R("folgt") > 0; z.sog = f.R("sog") + von.held.Regel("flaechensog"); z.takt = leise ? .1f + Random.value * .3f : 0; z.jagt = f.R("verfolgt"); z.teilt = Mathf.RoundToInt(f.R("teilt")); z.element = f.element; z.stoff = Pracht.Von(f);
            if (Nachtjahre.Funk.Dran) { z.Funk = Nachtjahre.Funk.Griff(); Netz.Neu(Post.Zone).U(z.Funk).V(p).F(r).F(dauer).C(c).B((int)z.stoff).S(f.form).S(f.element).J(leise).J(f.nebenbei).J(z.folgt); Netz.Lege(!leise); }
            using (Nachtjahre.Funk.Still()) z.Male(p, dauer, f.nebenbei); if (!f.nebenbei) { von.Bewohne(f, p, r, dauer); von.Bestelle(f, p, r, dauer); }
        }
        /// Die Fläche eines Mitspielers: gleiches Bild, aber sie trifft nichts.
        public static Zone Zeige(Kaempe von, Puffer pu)
        {
            var p = pu.V(); float r = pu.F(), dauer = pu.F(); var c = pu.C(); var st = (Pracht.Stoff)pu.B(); string form = pu.S(), el = pu.S(); bool leise = pu.J(), neben = pu.J(), folgt = pu.J(); if (!von) return null; var z = Neu(p, r, dauer, c); z.fern = von; z.stoff = st; z.form = form; z.element = el; z.leise = leise; z.folgt = folgt; z.Male(p, dauer, neben); return z;
        }
        public void Rueck(Vector3 p) => transform.position = p; public void Fort() => Weg();
        void Male(Vector3 p, float dauer, bool nebenbei)
        {
            var z = this; var tr = transform; var st = stoff;
            if (!leise) { z.licht.enabled = true; z.licht.color = c; z.licht.range = r * 2.4f; z.licht.intensity = form is "finsternis" or "neumond" or "langenacht" ? 9 : 22; } if (form == "langenacht" && !leise) Nacht(p, r, dauer);
            z.bild = Pracht.Flaeche(p, r * 1.08f, st, c, dauer, tr); if (!leise && !nebenbei) { Pracht.Wucht(p, r, st, c, true); z.bild2 = Wirkung.Zeichne(Zeichen.Siegel, p, r, c * .45f, dauer, 0, 0, 0, tr); }
            if (element == "feuer" && !leise && form != "lache" && st == Pracht.Stoff.Feuer) { if (!z.flamme) z.flamme = Wirkung.Flamme(tr, Vector3.up * .3f, 1.7f); z.flamme.transform.parent.gameObject.SetActive(true); }
            if (form == "beet") for (int i = 0; i < 10; i++) { var q = Random.insideUnitCircle * r * .9f; Koerper.Wachse(i % 3 == 0 ? "stern" : "dorn", p + new Vector3(q.x, 0, q.y), i % 3 == 0 ? new Color(1f, .85f, .35f) : new Color(.4f, .75f, .3f), i % 3 == 0 ? .4f : .8f, Mathf.Min(4, dauer), 14); }
        }
        /// Löscht fremdes Feuer im Umkreis. Gibt zurück, wie viele Flächen es waren.
        public static int Loesche(Vector3 p, float r) { int n = 0; for (int i = da.Count - 1; i >= 0; i--) { var z = da[i]; if (!z || !z.feind || z.netz) continue; var d = z.transform.position - p; d.y = 0; if (d.magnitude > r + z.r * .5f) continue; Wirkung.Rauch(z.transform.position + Vector3.up * .3f, new Color(.05f, .04f, .06f, .7f), 6, z.r * .5f, 1.4f, 1); z.Weg(); n++; } return n; }
        /// Ein Himmel aus der Zeit vor den Monden: dunkle Kuppel, still stehende Sterne
        static void Nacht(Vector3 p, float r, float dauer) { for (int i = 0; i < 9; i++) { var q = Quaternion.Euler(0, i * 137.5f, 0) * Vector3.forward * r * Mathf.Sqrt((i + 1) / 10f); Pracht.Teile(2, p + q + Vector3.up * Random.Range(3.2f, 4.6f), new Color(.85f, .88f, 1f), 1, .1f, Random.Range(.5f, .9f), dauer * .9f, Vector3.zero, 0); } Wirkung.Rauch(p + Vector3.up * .6f, new Color(.03f, .02f, .07f, .8f), 22, r * .6f, 3.4f, 2.4f); }
        public static void LegeFeind(Vector3 p, float r, float dauer, float schaden, Color c, bool netz) { if (Nachtjahre.Funk.Dran) Netz.Neu(Post.Feindzone).V(p).F(r).F(dauer).F(schaden).C(c).J(netz).Fest(); using var _still = Nachtjahre.Funk.Still(); var z = Neu(p, r, dauer, c); z.feind = true; z.schaden = schaden; z.bild = Wirkung.Zeichne(netz ? Zeichen.Netz : Zeichen.Siegel, p, r, c, dauer, 0, 0, 0, z.transform); z.netz = netz; }
        static Zone Neu(Vector3 p, float r, float dauer, Color c)
        {
            Zone z = null; while (frei.Count > 0 && !z) z = frei.Pop(); if (!z) { var g = new GameObject("Zone"); g.transform.SetParent(Spiel.I.transform, false); z = g.AddComponent<Zone>(); z.licht = g.AddComponent<Light>(); z.licht.type = LightType.Point; }
            for (int i = da.Count - 1; i >= 0; i--) if (!da[i]) da.RemoveAt(i); if (da.Count >= Hoechstens) foreach (var a in da) if (!a.feind) { a.Weg(); break; }
            z.Funk = 0; z.fern = null; z.element = null; z.stoff = default; z.gameObject.SetActive(true); z.transform.position = p + Vector3.up * .01f; z.r = r; z.t = dauer; z.c = c; z.takt = z.sog = z.jagt = z.stoerT = 0; z.teilt = 0; z.feind = z.netz = z.folgt = z.leise = false; z.f = null; z.von = null; z.form = null; z.licht.enabled = false; da.Add(z); return z;
        }
        void Weg() { if (!gameObject.activeSelf) return; if (Funk != 0 && fern is null && t > .1f && Netz.Zuhoerer) Netz.Neu(Post.ZoneEnde).U(Funk).Fest(); Funk = 0; fern = null; using var _still = Nachtjahre.Funk.Still(); Pracht.Loese(bild, transform); Wirkung.Loese(bild, transform); Wirkung.Loese(bild2, transform); bild = bild2 = null; if (flamme) flamme.transform.parent.gameObject.SetActive(false); gameObject.SetActive(false); da.Remove(this); frei.Push(this); }
        public static void AlleWeg() { for (int i = da.Count - 1; i >= 0; i--) if (da[i]) da[i].Weg(); da.Clear(); }
        public static void Leeren() { frei.Clear(); da.Clear(); }
        void Update()
        {
            float dt = Time.deltaTime; if (dt <= 0) return; var sp = Spiel.I.spieler; if (!sp) { Weg(); return; } t -= dt; takt -= dt; if (fern is not null) { if (t <= 0 || !fern) { Weg(); return; } if (folgt) transform.position = new Vector3(fern.transform.position.x, .01f, fern.transform.position.z); Zier(dt, transform.position); return; } using var _kreis = Nachtjahre.Funk.In(feind ? Nachtjahre.Funk.Kreis.Aus : Nachtjahre.Funk.Kreis.Held); if (t <= 0) { var fa = f; var p = transform.position; p.y = 0; float w = r; bool letzt = !feind && !sp.tot; Weg(); if (letzt) sp.Einmal(fa, p, w, true); return; }
            if (folgt) transform.position = new Vector3(sp.transform.position.x, .01f, sp.transform.position.z); var hier = transform.position; Zier(dt, hier); float x = sp.transform.position.x - hier.x, y = sp.transform.position.z - hier.z; bool drin = x * x + y * y < r * r;
            if (feind) { if (takt > 0) return; takt = .5f; if (drin && !sp.tot) sp.Treffe(new Schlag { schaden = schaden, element = netz ? "gewebe" : "dunkel", von = null, zustand = netz ? .5f : 0 }); return; }
            if (drin) { sp.InFlaeche(f); if (f.R("spurlauf") > 0) sp.Eile(f.R("spurlauf")); } if (jagt > 0) { var n = sp.Naechster(hier, 9); if (n) { var d = n.transform.position - hier; d.y = 0; if (d.magnitude > .4f) { transform.position += Vector3.ClampMagnitude(d, 1) * jagt * dt; hier = transform.position; if (Funk != 0 && Netz.Takt && Netz.Zuhoerer) Netz.Neu(Post.ZoneOrt).U(Funk).V(hier).Lose(); } } } if (sog > 0) sp.Zug(hier, r * 1.1f, sog * 1.3f, dt); if (takt > 0) return; takt = Mathf.Max(.15f, f.takt); stoerT -= takt; bool stoert = f.R("stoert") > 0 && stoerT <= 0; if (stoert) stoerT = 1.8f; var l = sp.Hol(hier, r); for (int i = 0; i < l.Count; i++) { var g = l[i]; var q = g.transform.position; if (stoert && g.d != null && (g.d.schirm || g.d.verhalten is "fern" or "zauber" or "gift" or "dach")) g.wankT = Mathf.Max(g.wankT, f.R("stoert") / Mathf.Max(1, Mathf.Sqrt(g.schwere))); sp.Triff(g, f, 1, Vector3.zero, f.nebenbei ? .25f : f.element == "gewebe" ? 1.2f : .5f); if (!gameObject.activeSelf) break; if (g.tot && teilt > 0) { teilt--; var k = f.Kopie(); k.regeln = f.regeln.Kopie().Ohne("teilt"); k.dauer = 4; Lege(sp, q, r * .7f, k, c, true); } } sp.Gib(l); if (!gameObject.activeSelf) return; if (f.heilung > 0 && drin) sp.Heile(sp.maxLeben * f.heilung);
        }
        void Zier(float dt, Vector3 p)
        {
            if (Random.value > dt * (leise ? 7 : 14)) return; using var _still = Nachtjahre.Funk.Still(); var q = Random.insideUnitCircle * r; var o = p + new Vector3(q.x, .3f, q.y); switch (form)
            {
                case "schneelied": Pracht.Teile(2, p + new Vector3(q.x, Random.Range(1.6f, 3.4f), q.y), new Color(.86f, .93f, 1f), 1, .1f, .15f, 1.8f, new Vector3(.4f, -1.3f, .2f), .2f); if (Random.value < .35f) Pracht.Teile(3, o, new Color(.80f, .88f, .95f, .28f), 1, .4f, 1.3f, 1.5f, Vector3.up * .1f, .2f); if (Random.value < .12f) Wirkung.Zeichne(Zeichen.Welle, p, r * Random.Range(.4f, .95f), c * .55f, 1.1f); break;
                case "falschlicht": Pracht.Teile(2, p + Vector3.up * 1.5f, new Color(1f, .82f, .48f), 1, .15f, .4f, .9f, Vector3.up * .4f, .3f); if (Random.value < .5f) Pracht.Teile(3, o, new Color(.55f, .50f, .42f, .22f), 1, .3f, .9f, 1.4f, (p - o) * .3f, .1f); break; case "blutspur": Pracht.Teile(5, o, new Color(.46f, .05f, .08f, 1), 1, .3f, .12f, .6f, Vector3.up * 1.1f, .4f); if (Random.value < .3f) Pracht.Teile(3, o, new Color(.24f, .06f, .09f, .35f), 1, .4f, 1.1f, 1.3f, Vector3.up * .25f, .2f); break; case "becherrest": if (Random.value < .5f) Pracht.Teile(3, o, new Color(.40f, .44f, .20f, .35f), 1, .3f, 1, 1.5f, Vector3.up * .35f, .2f); else Pracht.Teile(5, o, new Color(.50f, .56f, .22f, 1), 1, .2f, .10f, .5f, Vector3.up * 1.4f, .4f); break;
                case "ranken": Koerper.Wachse("dorn", o, new Color(.36f, .60f, .26f), Random.Range(.6f, 1.2f), 1, 45); break; case "knoten": { var a = Random.insideUnitCircle.normalized * r; Wirkung.Band(p + new Vector3(a.x, .15f, a.y), p + Vector3.up * 1.1f, .09f, c * 1.5f, .6f); if (Random.value < .3f) Koerper.Wirf("spindel", p + Vector3.up * 1.1f, Vector3.zero, c, .7f, .7f, 0, 900); break; } case "dachsbau": if (Random.value < .6f) Koerper.Wachse(Random.value < .25f ? "pilz" : "dorn", o, new Color(.36f, .60f, .24f), Random.Range(.2f, .4f), 2.2f, 30); Wirkung.Glut(o, new Color(1f, .9f, .55f), 1, .2f, .3f, 1.2f, 1); break; case "nattern": Wirkung.Glut(o, new Color(.7f, 1f, .4f), 1, .2f, .25f, .8f, .6f); break; case "lagerkreis": Pracht.Teile(3, o, new Color(.62f, .50f, .36f, .5f), 1, .3f, .9f, 1.2f, Vector3.up * .3f, .3f); if (Random.value < .4f) Wirkung.Glut(o, new Color(1f, .8f, .5f), 1, .1f, .3f, 1.2f, 1); break; case "siebenfeuer": Wirkung.Glut(o, c, 1, .2f, .35f, 1.4f, 1.5f); break; case "nebelbank": Wirkung.Rauch(o + Vector3.up * .3f, new Color(.68f, .82f, .90f, .42f), 2, .6f, 3, 2.4f); if (Random.value < .12f) Pracht.Teile(2, o + Vector3.up * 1.2f, c, 1, .1f, .7f, 1.4f, Vector3.up * .2f, .1f); break; case "wald": Pracht.Teile(6, o + Vector3.up * 2, new Color(.55f, .85f, .32f), 1, .5f, .3f, 1.8f, Vector3.down * .6f, .5f); if (Random.value < .5f) Koerper.Wachse("dorn", o, new Color(.40f, .32f, .20f), Random.Range(.6f, 1.1f), 1.2f, 50); break; case "aufgang": Wirkung.Band(p + new Vector3(q.x, 6.2f, q.y) * .25f + Vector3.up * 4.6f, o, .12f, c * 1.2f, .5f); Pracht.Teile(2, o + Vector3.up * .5f, c, 1, .3f, .5f, 1.2f, Vector3.up * .8f, .2f); break; case "neumond": Koerper.Wirf("kugel", p + Vector3.up * 3.6f, Vector3.zero, new Color(.10f, .06f, .2f), 1.5f, .5f, 0, 0); Wirkung.Rauch(o, new Color(.04f, .03f, .09f, .6f), 1, .5f, 2.2f, 1.8f); Pracht.Teile(2, p + new Vector3(q.x, 2.5f, q.y), new Color(.8f, .82f, 1f), 1, .5f, .35f, 1.4f, Vector3.down * .6f, .2f); break; case "langenacht": Wirkung.Rauch(o, new Color(.03f, .02f, .08f, .75f), 2, .6f, 2.6f, 2); if (Random.value < .5f) Pracht.Teile(2, p + new Vector3(q.x, Random.Range(2.4f, 4.4f), q.y), new Color(.85f, .88f, 1f), 1, .2f, .5f, 1.8f, Vector3.zero, 0); break; case "wurm": { var a = Quaternion.Euler(0, Time.time * 70 + Random.Range(-20, 20), 0) * Vector3.forward * r * Random.Range(.25f, .85f); Koerper.Wachse("dorn", p + a, new Color(.62f, .48f, .34f), Random.Range(.7f, 1.3f), .7f, 60); Wirkung.Splitter(p + a, new Color(.50f, .38f, .26f, 1), 5, 3); if (Random.value < .4f) Pracht.Teile(3, p + a, new Color(.58f, .46f, .32f, .6f), 2, .3f, 1, .9f, Vector3.up * .6f, .6f); break; }
                case "netz": { var a = Random.insideUnitCircle.normalized * r; Wirkung.Band(p + new Vector3(a.x, .25f, a.y), p + new Vector3(-a.y, .25f, a.x), .06f, c * 1.3f, .5f); break; } case "finsternis": Wirkung.Rauch(o, new Color(.05f, .03f, .10f, .7f), 2, .5f, 2, 1.6f); if (Random.value < .3f) Wirkung.Glut(o, c, 1, .2f, .3f, 1, 1.2f); break; case "beet": if (Random.value < .5f) Koerper.Wachse(Random.value < .4f ? "stern" : "dorn", o, Random.value < .4f ? new Color(1f, .85f, .35f) : new Color(.4f, .75f, .3f), .5f, 1.6f, 14); Wirkung.Glut(o, new Color(.6f, 1f, .5f), 1, .2f, .35f, 1.1f, 1); break;
                case "flamme": case "lache" when !feind: Pracht.Spritze(stoff, o, c, .3f, .35f); break;
                default: if (element == "eis") { if (Random.value < .5f) Koerper.Wachse("kristall", o, c, .45f, .9f, 30); else Wirkung.Rauch(o, new Color(.75f, .9f, 1f, .2f), 1, .3f, 1.2f, 1); } else if (element == "sturm") Wirkung.Zickzack(o, o + new Vector3(Random.Range(-1f, 1f), .2f, Random.Range(-1f, 1f)), .09f, c * 1.5f, .15f); else if (element == "erde") Wirkung.Splitter(o, new Color(.42f, .36f, .3f, 1), 2, 2); else Wirkung.Glut(o, c, 1, .2f, .7f, .7f, 1); break;
            }
        }
    }
}
