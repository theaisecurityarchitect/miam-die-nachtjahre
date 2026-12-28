using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.InputSystem;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Ablauf: Titel, Heldenwahl, Halle, Mutter, nächste Halle. Dazu Kamera, Zeit und verzögerte Handlungen.
    [Unity.Scripting.LifecycleManagement.AutoStaticsCleanup] public partial class Spiel : MonoBehaviour
    {
        public static Spiel I; public Camera kamera; public InputActionAsset eingabe; public Oberflaeche ui; public Hallen hallen; public Spieler spieler; public Held held; public Buehne buehne; public Light mond;
        public static readonly Color Warm = new(1f, .80f, .58f); /// Farbe des Lichts, das der Held trägt. Nur in der Halle der Spiegel ist es kühl.
        public static Color Klingenlicht = Warm; public static float LichtFaktor = 1; public float Schwaechung = 1; float wackeln, halt, schauT; Vector3 fokus, schau; float weite = 12.8f, weiteSoll = 12.8f; Vector3 drift; float stroemT; int feld = -1; readonly List<(float t, Action a, Funk.Kreis k)> spaeter = new(); readonly List<(float bis, Action<float> a, Funk.Kreis k)> jeden = new(); Endgegner mutter; bool mutterDa, sieg; float kampfT;
        public Gebiet Ge => held.Gebiet; public bool ImKampf => kampfT > 0; public int Gefahr => 1 + (held.Staerke - 1) * 3 + Mathf.Min(2, hallen ? hallen.schreine.Count(s => s.brennt) - 1 : 0); /// Allein wartet die Welt, solange ein Menü offen ist. Gemeinsam läuft sie weiter.
        public bool Pausiert => ui.Offen && !Netz.An; public int Flammen => hallen ? hallen.schreine.Count(s => s.brennt) - 1 : 0; public int Gegnerzahl, Erschlagen; public float laufzeit; public bool InHalle => hallen && spieler;

        void Awake() { I = this; Geraet.Beginne(); Grafik.Beginne(); Geschoss.Leeren(); Belegung.Lade(eingabe); eingabe.Enable(); gameObject.AddComponent<Wirkung>(); gameObject.AddComponent<Ton>(); LichtFaktor = 1; Klingenlicht = Warm; }
        void Start() { Titel(); }
        void OnDestroy() { if (I == this) { I = null; Grafik.Ende(); Cursor.visible = true; Cursor.lockState = CursorLockMode.None; } Time.timeScale = 1; }
        /// Deck geht schlafen, Steam-Overlay geht auf: Das Spiel wartet im Menü, statt den Helden stehen zu lassen
        void OnApplicationFocus(bool da) { if (!da && !Application.isEditor && !Application.runInBackground && InHalle && !spieler.tot && !ui.Offen) { Sichern(); ui.Oeffne("Menü"); } }

        public void Spaeter(float t, Action a) => spaeter.Add((Time.time + t, a, Funk.Jetzt)); public void Jeden(float dauer, Action<float> a) => jeden.Add((Time.time + dauer, a, Funk.Jetzt));
        public void Wackle(float s) { if (Funk.Allen) Netz.Neu(Post.Wackle).F(s).Lose(); wackeln = Mathf.Min(1.1f, Mathf.Max(wackeln, s)); } public void Halt(float s) { if (!Netz.An) halt = Mathf.Max(halt, s); } public void Zeige(Faehigkeit f) { kampfT = 4; if (f?.element == "eis") Hitze = Mathf.Max(0, Hitze - 8); if (f != null && spieler) Nachtwerk.Reisse(spieler.transform.position, f.element);
            if (f != null && spieler && hallen && hallen.nacht) hallen.nacht.Gewirkt(f);
        }

        // ------------------------------------------------------------ Bildschirme
        public void Titel() { bool gast = held != null && held.ZuGast; if (gast) { Sichern(); held.Heim(); } Aufraeumen(); if (Netz.An) Netz.Verlasse(); held = Held.Zuletzt(); Stimmung("kueste"); buehne.Titel(); ui.Zeige("Titel"); Ton.Musik("Musik Nachtwache"); Ton.Umgebung("Meer"); }
        public void NeuerHeld(string name, string haus, string klasse, int nacht = Nacht.Normal) { held = new Held { name = name, haus = haus, klasse = klasse, platz = Held.Platz, nacht = Mathf.Clamp(nacht, 0, Nacht.Offen) }; held.Anfangsausruestung(); held.Speichern(); Betrete(); }
        public void Spiele(Held h) { held = h; Held.Platz = h.platz; Betrete(); }
        void Aufraeumen() { raeumt = true; Funk.NeueHalle(); spaeter.Clear(); jeden.Clear(); Wirkung.Leere(); if (spieler) DestroyImmediate(spieler.gameObject); if (hallen) DestroyImmediate(hallen.gameObject); foreach (var z in FindObjectsByType<Zone>()) Destroy(z.gameObject); foreach (var g in GetComponentsInChildren<Geschoss>()) g.gameObject.SetActive(false); mutter = null; bresche = null; brescheHaelt = false; wurfT = 6; mutterDa = sieg = false; mondT = 0; Time.timeScale = 1; Schwaechung = 1; raeumt = false; Halle(); }

        public void Betrete(int saat = 0)
        {
            Aufraeumen(); buehne.gameObject.SetActive(false); kamera.fieldOfView = 39; Ton.Schweig(); held.SucheSzene(); if (saat == 0) saat = Random.Range(1, 999999); saatJetzt = saat; hallen = new GameObject("Hallen").AddComponent<Hallen>(); hallen.Baue(saat, held.InSzene ? 1 : 9 + Mathf.Min(4, held.Strecke + 1), Ge.vorsilbe, Ge.id == "fluss" && held.Strecke == 1, Ge.id); if (Akt7) Glutwerk.Beginne(hallen); if (Akt9) Nachtwerk.Beginne(hallen); Handwand(); if (!Netz.Gast && held.KannZurueck) Rueckweg.Setze(hallen); Stimmung(Ge.id, held.Strecke);
            spieler = new GameObject("Held").AddComponent<Spieler>(); spieler.transform.position = hallen.start; spieler.Richte(held); fokus = hallen.start; Gegnerzahl = 0; if (!Netz.Gast && !held.InSzene) Bevoelkere(); laufzeit = 0; Erschlagen = 0; ui.Zeige("Halle"); Ton.Musik(Klangname(Ge.musik)); Ton.Umgebung(Klangname(Ge.klang)); feld = -1; if (held.InSzene) { SagHalle(); Zwischenspiel(); return; } if (!Netz.Gast) { Klassenquest.Setze(); Stillenbeginn(); Glutbeginn(); SagHalle(); }
            int st = held.Strecke; bool neu = held.erzaehlt < held.halle; held.erzaehlt = Mathf.Max(held.erzaehlt, held.halle); if (st == 0 && neu) { ui.Titelkarte(Ge.akt, $"{Ge.jahr} · {held.Ort}"); Spaeter(4.6f, () => ui.Hinweis(Ge.ziel)); } else ui.Titelkarte(held.Ort, Ge.ziel); if (!neu || st >= Ge.stimmeAnfang.Length) return;
            float warte = 1.2f; foreach (var vs in Vorspann()) { Spaeter(warte, () => ui.Lies(vs.ton, vs.text)); warte += Oberflaeche.Lesezeit(vs.ton, vs.text) + 1.5f; } if (Ge.id == "hallen") foreach (var vs in Dreitausend()) { Spaeter(warte, () => ui.Lies(vs.ton, vs.text)); warte += Oberflaeche.Lesezeit(vs.ton, vs.text) + 1.5f; } Spaeter(warte, () => ui.Lies(Ge.stimmeAnfang[st], Ge.textAnfang[st]));
        }
        public void Zurueck() { if (Netz.Gast || !held.KannZurueck) return; held.Zurueck(); Sichern(); Betrete(); }
        public void Tiefer() { if (Netz.Gast) { Netz.Neu(Post.Bitte).B((int)Wunsch.Weiter).Fest(); ui.Hinweis("Gleich geht es gemeinsam weiter"); return; } if (held.InSzene) { Sichern(); Betrete(); return; } held.halle = held.Naechste(held.halle); held.tiefste = Mathf.Max(held.tiefste, held.halle); Sichern(); Betrete(); }
        public void Sichern() { if (held != null) { held.spielzeit += laufzeit; laufzeit = 0; held.Speichern(); } }

        // ------------------------------------------------------------ Licht des Ortes
        float mondT; Quaternion mondAn; static readonly Color Nebel = new(.026f, .044f, .062f);
        public void Stimmung(string ort, int strecke = 0) { Grundlicht(ort, strecke); Lichtbild.Setze(ort, strecke, mond); }
        void Grundlicht(string ort, int strecke)
        {
            LichtFaktor = ort == "fluss" ? .32f : 1; Klingenlicht = Warm; if (ort == "pforte") { mondT = 0; Pfortenlicht(); return; } if (ort == "fluss") { Tag(strecke); return; } if (ort is "feste" or "heer") { Kriegsnacht(ort == "feste"); return; } if (ort is "berg" or "taurosto") { Frevel(ort == "berg"); return; } if (ort is "messer" or "hof") { Messernacht(ort == "messer"); return; } if (ort is "mornosto" or "schlund") { Stillennacht(ort == "mornosto"); return; } if (ort is "tempel" or "fron") { Glutnacht(ort == "tempel"); return; } if (Nachtwerk.Ort(ort)) { mondT = 0; if (Nachtwerk.Grundlicht(ort)) return; }
            bool k = ort == "kueste"; mondT = 0; RenderSettings.ambientSkyColor = k ? new Color(.15f, .22f, .32f) : new Color(.17f, .20f, .30f); RenderSettings.ambientEquatorColor = k ? new Color(.10f, .145f, .20f) : new Color(.115f, .125f, .18f); RenderSettings.ambientGroundColor = k ? new Color(.055f, .070f, .085f) : new Color(.08f, .07f, .068f);
            RenderSettings.fogColor = k ? Nebel : new Color(.012f, .014f, .026f); RenderSettings.fogStartDistance = k ? 13 : 15; RenderSettings.fogEndDistance = k ? 36 : 38; kamera.backgroundColor = k ? Nebel : new Color(.006f, .007f, .014f); mond.color = k ? new Color(.52f, .72f, 1f) : new Color(.50f, .62f, 1f); mond.intensity = k ? .62f : .75f; mond.transform.rotation = Quaternion.Euler(58, 12, 0); if (Bestand.I.meer) Bestand.I.meer.SetFloat("_Mond", 0);
        }
        /// Jahr 72: über dem Torviertel steht roter Rauch, im Lager dahinter ist die Nacht klar und kalt.
        void Kriegsnacht(bool stadt)
        {
            mondT = 0; RenderSettings.ambientSkyColor = stadt ? new Color(.17f, .17f, .25f) : new Color(.18f, .24f, .35f); RenderSettings.ambientEquatorColor = stadt ? new Color(.21f, .125f, .085f) : new Color(.14f, .155f, .20f); RenderSettings.ambientGroundColor = stadt ? new Color(.12f, .062f, .036f) : new Color(.075f, .062f, .05f);
            RenderSettings.fogColor = kamera.backgroundColor = stadt ? new Color(.105f, .046f, .026f) : new Color(.030f, .044f, .062f); RenderSettings.fogStartDistance = stadt ? 15 : 17; RenderSettings.fogEndDistance = stadt ? 44 : 48; mond.color = stadt ? new Color(.62f, .70f, 1f) : new Color(.66f, .80f, 1f); mond.intensity = stadt ? 1.0f : 1.35f; mond.transform.rotation = Quaternion.Euler(stadt ? 52 : 42, stadt ? -24 : 128, 0);
        }
        /// Jahr 98: Im Berg gibt es nur Lampen und das Gold. Jahr 100: klarer Mond über Taurosto, dazu Fackeln.
        void Frevel(bool berg)
        {
            mondT = 0; luftT = berg ? 5 : 9; RenderSettings.ambientSkyColor = berg ? new Color(.165f, .150f, .150f) : new Color(.17f, .235f, .33f); RenderSettings.ambientEquatorColor = berg ? new Color(.165f, .115f, .070f) : new Color(.13f, .16f, .185f); RenderSettings.ambientGroundColor = berg ? new Color(.085f, .052f, .028f) : new Color(.05f, .06f, .042f);
            RenderSettings.fogColor = kamera.backgroundColor = berg ? new Color(.036f, .024f, .015f) : new Color(.020f, .036f, .048f); RenderSettings.fogStartDistance = berg ? 14 : 17; RenderSettings.fogEndDistance = berg ? 37 : 46; mond.color = berg ? new Color(1f, .80f, .58f) : new Color(.62f, .78f, 1f); mond.intensity = berg ? .55f : 1.45f; mond.transform.rotation = Quaternion.Euler(berg ? 66 : 50, berg ? 18 : 122, 0);
        }
        float luftT;
        /// Der Berg atmet, und manchmal gibt der Stollen nach. Über Taurosto sucht jemand mit großen Flügeln.
        void Luft(float dt, Vector3 p)
        {
            bool berg = Ge.id == "berg"; if (!berg && Ge.id != "taurosto") return; var q = Random.insideUnitCircle * 8; if (Random.value < dt * (berg ? 5 : 3)) Wirkung.Glut(p + new Vector3(q.x, Random.Range(.4f, 3f), q.y), berg ? new Color(1f, .74f, .30f) : new Color(.62f, 1f, .42f), 1, .1f, berg ? .07f : .11f, berg ? 2.6f : 2.0f, berg ? -.1f : .3f);
            if (berg) { float a = Mathf.Sin(Time.time * .7f); LichtFaktor = 1 + .16f * a; } luftT -= dt; if (luftT > 0 || spieler.tot) return;
            if (!berg) { luftT = Random.Range(24f, 38f); if (!mutterDa && !sieg) Drache.Schattenflug(p, Quaternion.Euler(0, Random.value * 360, 0) * Vector3.forward, 2.3f, 3.4f); return; }
            luftT = Random.Range(8f, 11f); Ton.Spiele("Bergatem", p + new Vector3(0, 0, 9), .8f); Wackle(.24f); for (int i = 0; i < 7; i++) { q = Random.insideUnitCircle * 9; var o = p + new Vector3(q.x, Random.Range(2.5f, 4.5f), q.y); Wirkung.Rauch(o, new Color(.36f, .30f, .23f, .32f), 1, .3f, 1.5f, 1.6f); Wirkung.Splitter(o, new Color(.34f, .28f, .22f), 3, .6f); }
            if (mutterDa || sieg || Random.value < .45f || hallen.raeume[0].r.Contains(new Vector2Int((int)(p.x / 2), (int)(p.z / 2)))) return; int n = Random.Range(1, 4); for (int i = 0; i < n; i++) { q = Random.insideUnitCircle * (i == 0 ? 1.8f : 6); var o = p + new Vector3(q.x, 0, q.y); if (hallen.gitter.Frei(o)) Spaeter(.5f + i * .4f, () => Beschuss.Wurf(o, 2.0f, 1.5f, 16 * (1 + .13f * (Gefahr - 1)), null, false)); }
        }
        float wurfT = 6; bool brescheHaelt; Bresche bresche;
        /// Solange das Torviertel fällt, fallen Steine. Nur in der Zuflucht nicht, und nicht, wenn die Bresche gehalten wird.
        void Steine(float dt, Vector3 p)
        {
            if (Ge.id != "feste") return; if (Random.value < dt * 9) { var q = Random.insideUnitCircle * 9; Wirkung.Glut(p + new Vector3(q.x, Random.Range(.5f, 4f), q.y), new Color(1f, .45f, .14f), 1, .1f, .13f, 2.2f, .7f); } wurfT -= dt; if (wurfT > 0 || mutterDa || sieg || spieler.tot) return; wurfT = Random.Range(3.2f, 6.5f); if (hallen.raeume[0].r.Contains(new Vector2Int((int)(p.x / 2), (int)(p.z / 2)))) return;
            int n = Random.Range(1, 4); for (int i = 0; i < n; i++) { var q = Random.insideUnitCircle * (i == 0 ? 2.2f : 7); var o = p + spieler.blick * (i == 0 ? 1.5f : 0) + new Vector3(q.x, 0, q.y); if (hallen.gitter.Frei(o)) Spaeter(i * .35f, () => Beschuss.Wurf(o, 2.3f, 1.6f, 17 * (1 + .13f * (Gefahr - 1)))); }
        }
        /// Am Fluss gibt es zum ersten Mal Sonne: goldener Abend im Jahr 12, fahler Morgen über der Furt im Jahr 30.
        void Tag(int strecke)
        {
            bool abend = strecke == 0; mondT = 0; RenderSettings.ambientSkyColor = abend ? new Color(.30f, .36f, .46f) : new Color(.38f, .44f, .52f); RenderSettings.ambientEquatorColor = abend ? new Color(.24f, .235f, .22f) : new Color(.28f, .30f, .32f); RenderSettings.ambientGroundColor = abend ? new Color(.11f, .10f, .055f) : new Color(.12f, .13f, .10f);
            RenderSettings.fogColor = kamera.backgroundColor = abend ? new Color(.30f, .25f, .175f) : new Color(.40f, .44f, .46f); RenderSettings.fogStartDistance = abend ? 17 : 15; RenderSettings.fogEndDistance = abend ? 58 : 46; mond.color = abend ? new Color(1f, .82f, .62f) : new Color(1f, .90f, .78f); mond.intensity = abend ? 3.4f : 2.7f; mond.transform.rotation = Quaternion.Euler(abend ? 38 : 34, abend ? 112 : -38, 0);
        }
        /// Der erste Mond der Welt: Das Licht wächst, der Nebel weicht, das Meer glänzt.
        void Mondaufgang() { mondT = .001f; Ton.Spiele("Mond", spieler.transform.position); }
        void Mond(float dt)
        {
            if (mondT <= 0 || mondT >= 1) return; mondT = Mathf.Min(1, mondT + dt / 9); float k = Mathf.SmoothStep(0, 1, mondT); mond.color = Color.Lerp(new Color(.52f, .72f, 1f), new Color(.86f, .92f, 1f), k); mond.intensity = Mathf.Lerp(.62f, 2.5f, k); mond.transform.rotation = Quaternion.Euler(Mathf.Lerp(12, 48, k), Mathf.Lerp(-8, 24, k), 0); RenderSettings.fogStartDistance = Mathf.Lerp(13, 24, k); RenderSettings.fogEndDistance = Mathf.Lerp(36, 62, k); RenderSettings.ambientSkyColor = Color.Lerp(new Color(.15f, .22f, .32f), new Color(.26f, .33f, .44f), k); Bestand.I.meer.SetFloat("_Mond", k);
        }

        // ------------------------------------------------------------ Bevölkerung
        void Bevoelkere()
        {
            Gegnerzahl = 0; var arten = Arten(); GegnerD Wahl() { int s = arten.Sum(a => a.gewicht), r = Random.Range(0, s); foreach (var a in arten) { r -= a.gewicht; if (r < 0) return a; } return arten[0]; }
            foreach (var r in hallen.raeume)
            {
                if (r.art is Raumart.Zuflucht or Raumart.Mutter) continue; int rudel = Mathf.Clamp(r.r.width * r.r.height / 24, 2, 4) + (held.Strecke > 1 ? 1 : 0); bool elite = r.art == Raumart.Schatz || Random.value < .22f + held.Staerke * .04f + N.elite;
                for (int k = 0; k < rudel; k++) { var o = hallen.FreierOrt(r, 2.5f); var a = Wahl(); Rudel(a, o, r, elite && k == 0); }
            }
            // Vor dem Endgegner wartet ein Anführer mit Namen: ein Toter vom Kai, ein Ork mit Beinamen oder ein Nachtelb aus dem Haus des Helden, wenn es Verwandte unten hat
            var vor = hallen.raeume.First(r => r.art == Raumart.Mutter).von; bool tief = Ge.feinde == "hallen"; var (art, namen) = Ge.feinde == "hallen" ? ("klinge", new[] { "Nulwë", "Fuindil", "Huinar", "Morhir" }) : Ge.id switch { "feste" => ("brecher", new[] { "Der Erste durchs Tor", "Mauerfresser", "Der den Balken trug", "Dreimal erschlagen" }), "heer" => ("brecher", new[] { "Bannerträger der Aschhäute", "Der die Bögen spannte", "Hüter der neun Pfähle", "Urgashs Bruder" }), "berg" => ("hortklinge", new[] { "Der die Schwelle hält", "Erster nach dem Hüter", "Zähler der Atemzüge", "Der nie geblinzelt hat" }), "messer" => ("blutklinge", new[] { "Die an die Türen klopfte", "Der die Laternen löschte", "Schwester von Taurosto", "Die elfte Klinge" }), "hof" => ("hofwache", new[] { "Hauptfrau der Türwache", "Der alle Schlüssel hat", "Die niemand gefragt hat", "Der zuerst weggesehen hat" }), "mornosto" => ("gestrichener", new[] { "Der dreißigste Name", "Hauptmann der Dunkelfeste", "Die das Tor nie sah", "Der noch auf Post wartet" }), "tempel" => ("flammentaenzerin", new[] { "Die auf der Glut geboren ist", "Vierte Schwester der Flamme", "Die nie Schuhe trug", "Die das Tor zuhält" }), "fron" => ("hausklinge", new[] { "Der den Schlüssel nicht kennt", "Die nur Wache steht", "Hauptmann der Lieferung", "Der noch nie gefragt hat" }), "ungwemar" => ("hausdolch", new[] { "Erste Tochter des Dritten Hauses", "Die zuletzt lachte", "Hält den Faden kurz" }), "nandemar" => ("tuerklopfer", new[] { "Zählt die Türen", "Mutters Stimme", "Der ohne Fackel kam" }),
                "spiegel" => ("versunkener", new[] { "Der das Banner nicht losließ", "Sornions Echo", "Zweimal gesehen" }),
                "schlund" => ("tiefenklinge", new[] { "Der die Tage zählt", "Die das Licht ausbläst", "Hüter der letzten Stufe", "Der nicht mehr träumt" }), "taurosto" => ("bannerklinge", new[] { "Hauptmann der Nachtwache", "Der das Tor abschließt", "Älteste der Wache", "Der zuerst Ja gesagt hat" }), "fluss" => ("schlaechter", new[] { "Der Zahnsammler", "Zweifinger", "Schorfrücken", "Der die Felder brannte" }), _ => ("ertrunkener", new[] { "Der das Tor hielt", "Der die Lampe trug", "Der nicht losließ", "Der den Namen rief" }) };
            var v = Gegner.Setze(Daten.I.Gegner(art), hallen.FreierOrt(vor, 3), vor, Daten.I.elite[Random.Range(0, 4)]); string n = namen[Random.Range(0, namen.Length)];
            v.eigenname = !tief ? n : held.Haus.verwandteUnten ? $"{n} van {held.Haus.name}, der Stille" : $"{n} vom Blutbanner"; v.maxLeben = v.leben *= 1.7f; if (tief && held.Haus.verwandteUnten) v.figur.Hausfarbe(Daten.Farbe(held.Haus.farbe) * .55f); Gegnerzahl++; Antreiber_dazu();
        }
        GegnerD[] Arten() => Daten.I.gegner.Where(g => g.gebiet == Ge.feinde && g.abHalle <= held.Strecke + 1 + Ge.vorlauf && !(g.id == "dachschuetze" && DaecherLeer) && g.verhalten is not ("kristall" or "spiegel")).ToArray();
        void Rudel(GegnerD a, Vector3 o, Raum r, bool elite)
        {
            int n = a.rudel + (a.rudel > 1 ? Random.Range(-1, 2) : 0); Gegner herrin = null; if (!string.IsNullOrEmpty(a.herrin)) { herrin = Gegner.Setze(Daten.I.Gegner(a.herrin), Nah(o, 2), r); Gegnerzahl++; }
            for (int i = 0; i < n; i++) { var g = Gegner.Setze(a, Nah(o, 1 + n * .35f), r, elite && i == 0 ? Daten.I.elite[Random.Range(0, Daten.I.elite.Length)] : null); g.herrin = herrin; Gegnerzahl++; }
        }
        Vector3 Nah(Vector3 o, float w) { for (int i = 0; i < 20; i++) { var q = Random.insideUnitCircle * w; var p = o + new Vector3(q.x, 0, q.y); if (hallen.gitter.Frei(p) && hallen.gitter.Sicht(o, p)) return hallen.gitter.Schiebe(p, .4f); } return o; }
        public void Hinterhalt(Vector3 p) { var arten = Arten(); var springer = arten.FirstOrDefault(a => a.verhalten is "sprung" or "tanz") ?? arten[^1]; for (int i = 0; i < 8 + Mathf.Min(6, held.Strecke); i++) { float a = i * 2.4f; var o = p + new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)) * Random.Range(5.5f, 7.5f); int k = i; Spaeter(.4f + i * .22f, () => { if (!hallen || !hallen.gitter.Frei(o)) return; Wirkung.Rauch(o + Vector3.up * .5f, Ge.id != "kueste" && Ge.feinde != "hallen" ? new Color(.30f, .26f, .20f, .6f) : new Color(.25f, .12f, .4f, .7f), 7, .5f, 1.5f); var g = Gegner.Setze(k % 5 == 4 ? springer : arten[0], hallen.gitter.Schiebe(o, .5f), null); g.Wecke(); Gegnerzahl++; }); } }

        // ------------------------------------------------------------ Ereignisse
        public void Besiegt(Gegner g)
        {
            if (Funk.Dran) Melde(Anlass.Besiegt, q => q.U(g.nr)); using var _kreis = Funk.In(Funk.Kreis.Aus); Erschlagen++; held.besiegt++; spieler.Besiegt(g); if (quest) quest.Besiegt(g); float mal = g.elite != null ? 5 : 1; Ep((g.Bezahlt ? 0 : g.d.ep) * mal * N.ep * (1 + .17f * (Gefahr - 1))); if (g is Endgegner) return; float gl = Fundglueck; if (Random.value < .32f || g.anfuehrer) Fund.WirfGlut(Mathf.RoundToInt((Random.Range(1, 4) + Gefahr * .5f) * mal * N.glut), g.transform.position);
            if (Random.value < .085f * (1 + gl) || g.anfuehrer) Fund.Wirf(Beute.Wuerfle(Beutestufe, gl + (g.anfuehrer ? 1 : 0), g.anfuehrer ? 1 : 0), g.transform.position); if (g.eigenname != null) { Fund.Wirf(Beute.Wuerfle(Beutestufe + 1, gl + 1, 2), g.transform.position); Wackle(.4f); Halt(.12f); }
        }
        public void Befreit(Gegner g) { Ep(g.d.ep * 1.5f * N.ep * (1 + .17f * (Gefahr - 1))); Gegnerzahl--; if (quest) quest.Befreit(g); }
        void Ep(float e) { int n = held.Erfahrung(e); if (n <= 0) return; held.QueststueckWaechst(); spieler.Neu(true); Ton.Spiele("Stufe", spieler.transform.position); Spieler.Welle(spieler.transform.position, 5, new Color(1, .85f, .5f), "licht"); Wirkung.Zeichne(Zeichen.Strahl, spieler.transform.position, 1.2f, new Color(1, .8f, .4f) * 2, 1.4f, 0, 0, 7); ui.Titelkarte($"Stufe {held.stufe}", "Ein neuer Stern {Sterne} und ein Punkt für dein Können {Koennen}"); }
        public void Entzuendet(Schrein s) { spieler.Ruhe(); int f = Flammen; bool erneut = hallen.nacht && hallen.nacht.War(s); if (!erneut) Fund.Wirf(Beute.Wuerfle(Beutestufe, Fundglueck + 1, 1), s.transform.position + new Vector3(-1.6f, 0, -1.6f)); if (hallen.nacht) hallen.nacht.Brennt(s); if (!Netz.Gast) Laternenlicht(s, f); Sichern(); if (f >= 3) { if (hallen.nacht) hallen.nacht.Vollbracht(); hallen.tor.Oeffne(); ui.Titelkarte(Ge.torOffen, Gebiet.W(Ge.torText, held.Strecke)); } else ui.Titelkarte(Ge.zweig[f - 1], Ge.rest[f - 1]); }
        public bool ImSchreinlicht(Vector3 p) { foreach (var s in hallen.schreine) if (s.Schuetzt(p)) return true; return false; }
        public void MutterBesiegt(Vector3 p) { if (Funk.Dran) Melde(Anlass.Mutter, q => q.V(p)); using var _kreis = Funk.In(Funk.Kreis.Aus); held.GastSieg(); sieg = true; mutterDa = false; NeueNacht(); if (quest) quest.Sieg(); foreach (var z in FindObjectsByType<Zone>()) if (z.Feindlich) Destroy(z.gameObject); Halt(.35f); Wackle(1); Ton.Musik("Musik Nachtwache"); if (Ge.id == "kueste" && held.Strecke == 1) Mondaufgang(); Spaeter(1.2f, () => { for (int i = 0; i < 4; i++) Fund.Wirf(Beute.Wuerfle(Beutestufe + 1, 2.5f + Fundglueck, i == 0 ? 2 : 1), p); Fund.WirfGlut(Mathf.RoundToInt((40 + Gefahr * 10) * N.glut), p); SetzeAbgang(); }); Spaeter(2.5f, () => { var aus = Ausgang(); ui.Titelkarte(aus.gross, aus.klein); ui.Lies(aus.ton, aus.text); Nachtmorgen(p, Oberflaeche.Lesezeit(aus.ton, aus.text) + 1.2f); Sichern(); }); }
        public void Gefallen() { Ton.Sprich("Stimme Tod"); Wackle(.6f); Spaeter(2.2f, () => { if (spieler && spieler.tot) ui.Zeige("Gefallen"); }); }
        /// Die Kamera schaut für eine Weile auf einen anderen Ort als den Helden.
        public void Schau(Vector3 ort, float dauer) { if (Funk.Allen) Netz.Neu(Post.Schau).V(ort).F(dauer).Fest(); schau = ort; schauT = dauer; }
        public void Weiter() => Weiter(false);
        void Weiter(bool alle) { if (MussWarten && !alle) return; bool lag = spieler.tot; if (lag) held.glut = Mathf.RoundToInt(held.glut * .8f); var s = hallen.schreine.Where(x => x.brennt).OrderBy(x => (x.transform.position - spieler.transform.position).sqrMagnitude).First(); spieler.Aufstehen(hallen.gitter.Schiebe(s.transform.position + new Vector3(0, 0, -2.4f), .5f)); fokus = spieler.transform.position; if (mutterDa && !sieg) { if (mutter && !Netz.Gast) Destroy(mutter.gameObject); mutter = null; mutterDa = false; if (bresche) { Destroy(bresche.gameObject); foreach (var g in Gefaehrte.Alle.ToArray()) Destroy(g.gameObject); } hallen.tor.Oeffne(); ui.Anfuehrer(null); if (!Netz.Gast) foreach (var g in Gegner.Alle.ToArray()) if (g.wach && g.raum == null) Destroy(g.gameObject); Ton.Musik(Klangname(Ge.musik)); } if (quest) quest.Gefallen(); ui.Zeige("Halle"); Sichern(); }

        // ------------------------------------------------------------ Takt
        void Update()
        {
            Geraet.Takt(); Grafik.Pruefe(); bool aus = Pausiert; Geraet.Halte(InHalle && !ui.Offen); if (halt > 0) halt -= Time.unscaledDeltaTime; Time.timeScale = aus ? 0 : halt > 0 ? .06f : 1; if (!InHalle) return;
            for (int k = 0; k < spaeter.Count; k++) if (Time.time >= spaeter[k].t) { var a = spaeter[k].a; var kr = spaeter[k].k; spaeter.RemoveAt(k--); using (Funk.In(kr)) a(); if (!InHalle) return; }
            for (int k = jeden.Count - 1; k >= 0; k--) { var j = jeden[k]; if (Time.time >= j.bis) jeden.RemoveAt(k); else using (Funk.In(j.k)) j.a(Time.deltaTime); if (k > jeden.Count) k = jeden.Count; }
            if (aus) return; laufzeit += Time.deltaTime; kampfT -= Time.deltaTime; var p = spieler.transform.position; Steine(Time.deltaTime, p); Luft(Time.deltaTime, p); Messerluft(Time.deltaTime, p); Stillenluft(Time.deltaTime, p); Glutluft(Time.deltaTime, p); Nachtluft(Time.deltaTime, p); if (!InHalle) return; Beistand(Time.deltaTime); if (!InHalle) return; stroemT -= Time.deltaTime; int z = Felder(p); if (stroemT <= 0 && z != feld) { stroemT = .12f; feld = z; Stroeme(p); hallen.Decke(p); }
            float dunkel = 1; foreach (var g in Gegner.Alle) if (g.wach && !g.tot && g.elite?.id == "loescher" && (g.transform.position - p).sqrMagnitude < 100) dunkel = .4f; Schwaechung = Mathf.MoveTowards(Schwaechung, dunkel, Time.deltaTime);
            if (held.InSzene) { Flocken(Time.deltaTime, p); return; }
            if (!Netz.Gast && !mutterDa && !sieg && hallen.tor && hallen.tor.Offen && AmTor() is { } wer) { var o = wer.transform.position; Melde(Anlass.Endkampf, q => q.V(o)); Herein(o); if (Ge.id == "feste") Halte(Mutterraum); else RufeAnfuehrer(Mutterraum); }
        }
        void RufeAnfuehrer(Raum r) { mutter = Endgegner.Rufe(r); mutter.Wecke(); Vorstellen(); }
        public void Vorstellen() { Ton.Musik(Klangname(Ge.musikBoss)); Ton.Spiele(mutter.Ruf, mutter.transform.position); Wackle(.6f); ui.Anfuehrer(mutter); ui.Titelkarte(mutter.eigenname, mutter.Titel); if (held.Strecke < Ge.stimmeBoss.Length) ui.Lies(Ge.stimmeBoss[held.Strecke], Ge.textBoss[held.Strecke]); }
        /// Erst die Bresche, dann der Torbrecher. Wer die drei Wellen überstanden hat, muss sie nach einem Tod nicht noch einmal halten.
        void Halte(Raum r)
        {
            if (!brescheHaelt) { Melde(Anlass.Bresche); BrescheAnsagen(); }
            bresche = Bresche.Beginne(r, brescheHaelt, () => { brescheHaelt = true; Ton.Spiele("Ramme", r.Mitte + hallen.ringSeite * 9); Wackle(.9f); Spaeter(.9f, () => { if (mutterDa && !Kaempe.AlleTot) RufeAnfuehrer(r); }); });
        }
        static readonly int HeldOrt = Shader.PropertyToID("_HeldOrt"), Bildnr = Shader.PropertyToID("_Bildnr");
        void LateUpdate()
        {
            if (!InHalle) return; { Vector4 o = spieler.transform.position; o.w = 1; Shader.SetGlobalVector(HeldOrt, o); Shader.SetGlobalFloat(Bildnr, Time.frameCount % 16); }
            float dt = Time.unscaledDeltaTime; Mond(Time.deltaTime); float rad = eingabe["Spiel/Zoom"].ReadValue<float>(); if (!Pausiert && rad != 0) weiteSoll = Mathf.Clamp(weiteSoll - Mathf.Sign(rad) * 1.1f, 8.5f, 17); if (!Pausiert && eingabe["Spiel/Weite"].WasPressedThisFrame()) weiteSoll = weiteSoll > 15 ? 9.5f : weiteSoll > 11 ? 17 : 12.8f; weite = Mathf.Lerp(weite, weiteSoll + (mutterDa ? 2.5f : 0), dt * 6); var zentrum = spieler.transform.position + spieler.blick * .9f; if (mutter && mutterDa) zentrum += Vector3.ClampMagnitude((mutter.transform.position - zentrum) * .38f, 3.6f); if (schauT > 0) { schauT -= dt; var tief = kamera.transform.forward; tief.y = 0; zentrum = Vector3.Lerp(zentrum, schau - tief.normalized * 1.5f, .85f); } fokus = Vector3.Lerp(fokus, zentrum, 1 - Mathf.Exp(-dt * 7)); wackeln = Mathf.Max(0, wackeln - dt * 1.9f); float s = wackeln * wackeln, z = Time.unscaledTime * 27;
            var rot = Quaternion.Euler(51 + (Mathf.PerlinNoise(z, 3) - .5f) * s * 3, 45, (Mathf.PerlinNoise(3, z) - .5f) * s * 4); kamera.transform.rotation = rot; kamera.transform.position = fokus + Vector3.up * .9f - rot * Vector3.forward * weite + kamera.transform.right * ((Mathf.PerlinNoise(z, 9) - .5f) * s * 1.1f) + kamera.transform.up * ((Mathf.PerlinNoise(9, z) - .5f) * s * 1.1f);
        }
        void OnApplicationQuit() { if (InHalle) Sichern(); }
    }
}
