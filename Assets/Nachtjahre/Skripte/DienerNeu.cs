using UnityEngine;

namespace Nachtjahre
{
    /// Helfer mit eigenem Körper: Amboss, Geselle, Glutbild, Pfähle. Verwaltung und Schaden wie bei allen anderen in Diener.cs.
    public partial class Diener
    {
        Geselle blech; float neben = 3; Glutdrache drache; Vector3 fahrt, tauchZu; bool taucht, tauchFrei; float tauchT, tauchZ;
        static bool Aufgestellt(string form) => form is "kissen" or "feldamboss" || IstPfahl(form);
        /// Steht oder geht in der Nähe einer mit dieser Form?
        public static bool Steht(Spieler s, string form, Vector3 p, float r, out Vector3 ort) { ort = p; for (int i = 0; i < da.Count; i++) if (da[i] && da[i].sp == s && da[i].f.form == form && Flach(da[i].transform.position, p) < r) { ort = da[i].transform.position; return true; } return false; }
        /// Schickt einen mit dieser Form weg und sagt, wo er stand.
        public static bool Schluss(Spieler s, string form, out Vector3 ort) { ort = default; for (int i = 0; i < da.Count; i++) if (da[i] && da[i].sp == s && da[i].f.form == form) { ort = da[i].transform.position; ort.y = 0; da[i].Ende(false); return true; } return false; }
        static int Zusatz(Spieler sp, string form) => IstPfahl(form) ? Mathf.RoundToInt(sp.held.Regel("vierterpfahl")) : form == "feldamboss" ? Mathf.RoundToInt(sp.held.Regel("zweitamboss")) : 0;
        static bool Zweibeinig(string form) => form is "geselle" or "nachtschicht";
        void Koerpertat(string tat, float d) { if (figur) figur.Tat(tat, d); else if (blech) blech.Schlag(d); }
        void Koerperlauf(bool laeuft, float tempo) { if (figur) { if (laeuft) figur.Lauf("Laufen", tempo); else figur.Lauf("Bereit"); } else if (blech) blech.Lauf(laeuft, tempo); }

        bool BauNeu()
        {
            switch (f.form)
            {
                case "feldamboss": { var lage = Quaternion.Euler(-90, Quaternion.LookRotation(sp.blick).eulerAngles.y + 90, 0); Koerper.Stelle(leib, "klotz", Vector3.zero, lage, 1.05f, Color.white); var reif = Koerper.Stelle(leib, "reif", new Vector3(0, .29f, 0), lage, .98f, Color.white); reif.localScale = new Vector3(.98f, .98f, 1.4f); Koerper.Stelle(leib, "amboss", new Vector3(0, .385f, 0), lage, 1, Color.white); links = Koerper.Stelle(leib, "kugel", new Vector3(0, .875f, 0), lage, .2f, new Color(1f, .42f, .10f)); links.localScale = new Vector3(.34f, .13f, .07f); rechts = new GameObject("Hammerarm").transform; rechts.SetParent(leib, false); rechts.localPosition = new Vector3(0, 1.05f, 0) - sp.blick * .75f; rechts.localRotation = Quaternion.LookRotation(sp.blick); Koerper.Stelle(rechts, "hammer", new Vector3(0, .05f, .42f), Quaternion.LookRotation(Vector3.forward, Vector3.up), 1.05f, Color.white); licht = Leuchte(new Color(1f, .48f, .16f), 5, 9); return true; }
                case "waermepfahl": case "taupfahl": case "altpfahl": Pfahlbau(); return true;
                case "geselle": blech = Geselle.Baue(leib, .92f, c); return true; case "nachtschicht": blech = Geselle.Baue(leib, .68f, c); return true;
                case "glutbild": case "altglut": { bool gross = f.form == "altglut"; var weg = Quaternion.Euler(0, nr * 90 + 30, 0) * -sp.blick; drache = Glutdrache.Baue(transform.position + weg * 5 + Vector3.up * (gross ? 6 : 4.5f), -weg + Vector3.down * .5f, gross ? 1.55f : .85f, new Color(1f, .43f, .13f)); fahrt = -weg * 7; return true; }
            }
            return false;
        }
        Light Leuchte(Color farbe, float weit, float stark) { var l = gameObject.AddComponent<Light>(); l.type = LightType.Point; l.color = farbe; l.range = weit; l.intensity = stark; return l; }
        bool SchrittNeu(float dt)
        {
            switch (f.form)
            {
                case "waermepfahl": case "taupfahl": case "altpfahl": Stehe(dt); return true;
                case "feldamboss": Schmiede(dt); return true; case "glutbild": case "altglut": Gleite(dt); return true;
                case "geselle": case "nachtschicht": Gehe(dt, f.form == "geselle" ? 5.2f : 6, 1.25f); if ((neben -= dt) <= 0) { neben = 7; sp.Lehrbrief(transform.position); } if (R("m_ofen") > 0) { if (Random.value < dt * 10) Pracht.Teile(0, transform.position + Vector3.up * Random.Range(.6f, 1.5f), new Color(1f, .46f, .14f), 1, .3f, .5f, .5f, Vector3.up * .8f, .3f); if ((singT -= dt) <= 0) { singT = .6f; sp.Ofenwarm(f, transform.position); } } return true;
            }
            return false;
        }
        /// Der Hammer hebt sich von allein und fällt, sobald jemand nahe genug steht.
        void Schmiede(float dt)
        {
            float hoch = Mathf.Clamp01(1 - Mathf.Max(0, takt) / Mathf.Max(.2f, f.takt)), w = stoss > 0 ? Mathf.Lerp(6, -14, stoss / .18f) : Mathf.Lerp(0, -62, hoch * hoch * (3 - 2 * hoch)); stoss -= dt; if (rechts) rechts.localRotation = Quaternion.LookRotation(-new Vector3(rechts.localPosition.x, 0, rechts.localPosition.z)) * Quaternion.Euler(w, 0, 0); if (licht) licht.intensity = 7 + 2 * Mathf.Sin(alter * 7) + Mathf.Max(0, stoss) * 90; if (takt > 0) return;
            var p = transform.position; p.y = 0; float r = f.radius * (1 + sp.w["flaeche"]); var l = sp.Hol(p, r); if (l.Count > 0 || R("m_feldesse") > 0 && ziel) { takt = f.takt; stoss = .18f; var o = p + Vector3.up * .9f; Wirkung.Funken(o, new Color(1f, .55f, .18f) * 1.6f, 18, 8, .10f); Wirkung.Zeichne(Zeichen.Welle, p, r, c * .9f, .4f); Ton.Spiele("Treffer", p, .7f); for (int i = 0; i < l.Count; i++) { if (i < 4) Wirkung.Band(o, l[i].Brust, .05f, new Color(1f, .55f, .18f) * 1.2f, .16f); sp.Triff(l[i], f, 1, Vector3.zero, .4f); } sp.Ambossschlag(f, p); } else takt = .15f; sp.Gib(l);
        }
        // ------------------------------------------------------------ Pfähle
        static bool IstPfahl(string form) => form is "waermepfahl" or "taupfahl" or "altpfahl"; float rissT = 1;
        public static int Pfaehle(Spieler s) { int n = 0; for (int i = 0; i < da.Count; i++) if (da[i] && da[i].sp == s && IstPfahl(da[i].f.form)) n++; return n; }
        /// Die Pfähle schlagen mit, jeder dort, wo er steht.
        public static void Trommle(Spieler s, Faehigkeit f, float mal) { for (int i = da.Count - 1; i >= 0; i--) { if (i >= da.Count) continue; var d = da[i]; if (!d || d.sp != s || !IstPfahl(d.f.form)) continue; d.stoss = .25f; var p = d.transform.position; p.y = 0; Wirkung.Zeichne(Zeichen.Welle, p, 2.8f, new Color(.50f, .46f, .70f), .4f); var l = s.Hol(p, 2.8f); for (int k = 0; k < l.Count; k++) s.Triff(l[k], f.Neben, mal, Vector3.zero, .5f); s.Gib(l); } }
        void Pfahlbau()
        {
            bool alt = f.form == "altpfahl", nass = f.form == "taupfahl"; float g = alt ? 1.5f : 1.02f; var schau = sp.transform.position - transform.position; schau.y = 0; var lage = Quaternion.LookRotation(schau.sqrMagnitude > .01f ? schau : -sp.blick) * Quaternion.Euler(-90, 0, 0); rechts = Koerper.Stelle(leib, "pfahl", Vector3.zero, lage, g, alt ? Koerper.Matte(.27f, .22f, .18f) : nass ? Koerper.Matte(.34f, .35f, .30f) : Koerper.Matte(.46f, .30f, .19f));
            for (int i = 0; i < (alt ? 6 : 3); i++) { var q = Quaternion.Euler(0, i * (alt ? 60 : 120) + 25, 0) * Vector3.forward * (alt ? .62f : .34f); Koerper.Stelle(leib, "fels" + i % 3, q, Quaternion.Euler(-90 + 14 * (i % 2 * 2 - 1), i * 77, 0), (alt ? .52f : .24f) * (1 + .2f * (i % 2)), Koerper.Matte(.36f, .33f, .30f)); }
            if (alt) { for (int i = 0; i < 2; i++) { var s = Koerper.Stelle(leib, "tau", Vector3.up * (.98f + .84f * i), Quaternion.Euler(-90, i * 90, 0), .82f - .08f * i, Color.white); s.localScale = new Vector3(s.localScale.x, s.localScale.y, .6f); } Koerper.Stelle(leib, "huegel", Vector3.zero, lage, 1.25f, Koerper.Matte(.25f, .28f, .18f)).localScale = new Vector3(1.25f, 1.7f, .55f); licht = Leuchte(new Color(.80f, .56f, .30f), 6, 7); }
            else if (nass) { Koerper.Stelle(leib, "huegel", Vector3.zero, lage, .6f, Koerper.Matte(.22f, .31f, .20f)).localScale = new Vector3(.6f, .85f, .4f); licht = Leuchte(new Color(.34f, .62f, .72f), 4.5f, 5); }
            else { Koerper.Stelle(leib, "glutbett", Vector3.up * 2.05f, Quaternion.Euler(-90, 0, 0), .85f, new Color(1f, .42f, .11f)); Koerper.Stelle(leib, "reif", Vector3.up * 2.05f, Quaternion.Euler(-90, 0, 0), .80f, Color.white); licht = Leuchte(new Color(1f, .46f, .16f), 5.5f, 8); }
        }
        void Stehe(float dt)
        {
            var p = transform.position; p.y = 0; bool nah = Flach(p, sp.transform.position) < 6; if (nah) t += dt * Mathf.Min(.7f, R("eigeneszeichen")); if (stoss > 0) stoss -= dt; if (rechts) rechts.localPosition = Vector3.up * (.09f * Mathf.Max(0, stoss) * Mathf.Sin(alter * 60)); if ((rissT -= dt) <= 0) { rissT = 1.5f; sp.Feuerstelle(p); }
            switch (f.form)
            {
                case "waermepfahl": if (Random.value < dt * 14) Pracht.Teile(0, p + Vector3.up * 2.2f, new Color(.95f, .38f, .10f), 1, .12f, .55f, .55f, Vector3.up * 1.1f, .2f); break;
                case "taupfahl": if (Random.value < dt * 11) Pracht.Teile(5, p + new Vector3(Random.Range(-.22f, .22f), Random.Range(.8f, 2), Random.Range(-.22f, .22f)), new Color(.44f, .66f, .74f), 1, .02f, .11f, .6f, Vector3.down * 1.3f, .05f); if (Random.value < dt * .9f) Wirkung.Zeichne(Zeichen.Welle, p, Random.Range(.7f, 1.3f), new Color(.18f, .40f, .48f), 1); break;
                default: if (Random.value < dt * 5) Pracht.Teile(2, p + Quaternion.Euler(0, Random.value * 360, 0) * Vector3.forward * 1.1f + Vector3.up * .1f, new Color(.62f, .44f, .22f), 1, .1f, .2f, 1.6f, Vector3.up * .9f, .1f); break;
            }
            if (takt > 0) return; stoss = .2f; if (f.form == "waermepfahl") { var l = sp.Hol(p, f.radius); for (int i = 0; i < l.Count && i < 4; i++) Wirkung.Band(p + Vector3.up * 2.1f, l[i].Brust, .08f, new Color(.95f, .40f, .12f), .22f); sp.Gib(l); } else if (f.form == "altpfahl") { var l = sp.Hol(p, f.radius); for (int i = 0; i < l.Count && i < 6; i++) { var q = l[i].transform.position; Koerper.Steige("fels" + i % 3, q, Quaternion.Euler(-90 + Random.Range(-18, 18), Random.value * 360, 0), Koerper.Matte(.34f, .30f, .26f), .7f, .9f); } if (l.Count > 0) { Ton.Spiele("Einschlag_erde", p, .5f); Spiel.I.Wackle(.15f); } sp.Gib(l); } Puls();
        }
        // ------------------------------------------------------------ Glutbilder
        public static bool IstGlutbild(string form) => form is "glutbild" or "altglut";
        static Diener Erstes(Spieler s) { for (int i = 0; i < da.Count; i++) if (da[i] && da[i].sp == s && da[i].drache) return da[i]; return null; }
        /// Es nimmt einen Teil des Schadens auf sich. Das kostet es Zeit.
        public static bool Teilt(Spieler s) { var d = Erstes(s); if (!d) return false; d.t -= .35f; d.drache.Flamme(); Wirkung.Band(d.drache.Ort, s.Brust, .10f, d.c, .25f); return true; }
        public static void Freut(Spieler s) { for (int i = 0; i < da.Count; i++) if (da[i] && da[i].sp == s && da[i].drache) { da[i].drache.Flamme(); Wirkung.Funken(da[i].drache.Ort, new Color(1f, .74f, .3f), 10, 3); } }
        /// Es speit, wohin die Lanze zeigt.
        public static bool Speit(Spieler s, Gegner g, float z) { var d = Erstes(s); if (!d || d.taucht || !g || g.tot) return false; var k = d.f.Neben.Kopie(); k.schaden = z; k.element = "feuer"; d.Speie(g, k); return true; }
        /// Es stürzt mit.
        public static void Stuerze(Spieler s, Vector3 ort, float z) { for (int i = 0; i < da.Count; i++) { var d = da[i]; if (!d || d.sp != s || !d.drache) continue; d.taucht = d.tauchFrei = true; d.tauchT = .8f; d.tauchZ = z; d.tauchZu = ort + Vector3.up * .8f; } }
        void Speie(Gegner g, Faehigkeit k)
        {
            var von_ = drache.Maul; var zu = g.Brust; var r = zu - von_; drache.Flamme(); Spiel.I.Jeden(.2f, dt => { if (drache) von_ = drache.Maul; for (float q = dt * 110; q > Random.value; q--) { float u = Random.value; Pracht.Teile(0, von_ + r * u * .6f, new Color(1f, .46f + .15f * (1 - u), .14f), 1, .05f + .2f * u, .45f + .7f * u, .32f, r * 1.6f, .35f); } }); Ton.Spiele("Einschlag_feuer", von_, .3f);
            Spiel.I.Spaeter(.17f, () => { if (!sp || sp.tot || !g) return; var o = g.transform.position; o.y = 0; Pracht.Teile(0, o + Vector3.up * .5f, c, 5, .35f, .9f, .5f, Vector3.up * 1.6f, .9f); var l = sp.Hol(o, Mathf.Max(.8f, k.radius)); for (int i = 0; i < l.Count; i++) sp.Triff(l[i], k, 1, Vector3.zero, .6f); sp.Gib(l); });
        }
        /// Zieht Kreise über dem Helden. Das kleine speit, das alte stürzt herab und steigt wieder auf.
        void Gleite(float dt)
        {
            if (!drache) return; bool gross = f.form == "altglut"; if (sp.Unversehrt > 3) t += dt * Mathf.Min(.9f, R("zutrauen")); if (R("m_fuenfzigjahre") > 0 && sp.InGlut) t += dt; tauchT -= dt; var h = sp.transform.position; var k = drache.Ort; Vector3 soll; if (taucht)
            {
                if (!tauchFrei && ziel && !ziel.tot) tauchZu = ziel.transform.position + Vector3.up * .9f; soll = tauchZu + (tauchZu - k).normalized * .6f; if (Vector3.Distance(k, tauchZu) < 1.3f || tauchT <= 0)
                {
                    var o = tauchZu; o.y = 0; taucht = false; if (tauchFrei) { tauchFrei = false; var n = f.Neben.Kopie(); n.schaden = tauchZ; n.element = "feuer"; sp.Sprenge(o, 2.4f, n, 1, .8f); } else { float r = f.radius * (1 + sp.w["flaeche"]); var l = sp.Hol(o, r); for (int i = 0; i < l.Count; i++) sp.Triff(l[i], f, 1, Vector3.zero, .8f); sp.Gib(l); Pracht.Wucht(o, r, Pracht.Stoff.Feuer, c * .85f); }
                    Pracht.Teile(0, o + Vector3.up * .3f, c, 10, 1, 1.2f, .7f, Vector3.up * 2.2f, 1.2f); Spiel.I.Wackle(.2f); Ton.Spiele("Einschlag_feuer", o, .5f); fahrt = new Vector3(fahrt.x, 5, fahrt.z);
                }
            }
            else
            {
                float a = alter * (gross ? 1.0f : 1.45f) + nr * 6.2832f / von, w = gross ? 3.6f : 2.5f; soll = h + new Vector3(Mathf.Cos(a) * w, (gross ? 3.5f : 2.7f) + .3f * Mathf.Sin(alter * 1.7f + saat), Mathf.Sin(a) * w); if ((k - h).sqrMagnitude > 500) { drache.Ort = k = soll; fahrt = Vector3.zero; }
                if (takt <= 0 && ziel && !ziel.tot) { takt = f.takt; if (gross) { taucht = true; tauchT = 1; Ton.Spiele("Fluegel", k, .6f); } else Speie(ziel, f); }
            }
            fahrt = Vector3.MoveTowards(fahrt, Vector3.ClampMagnitude((soll - k) * 3.2f, taucht ? 16 : 7.5f), dt * (taucht ? 70 : 24)); k += fahrt * dt; k.y = Mathf.Max(k.y, .8f); drache.Ort = k; drache.Falten = Mathf.MoveTowards(drache.Falten, taucht && k.y > 1.8f ? .8f : 0, dt * 5); drache.Schlag = taucht ? .2f : fahrt.y > 1 ? 1 : .55f; k.y = 0; transform.position = k;
        }
        /// Was beim Gehen von ihm bleibt. Wahr: kein Nebel nötig.
        void EndeNeu(Vector3 p) { if (drache) { drache.Falten = 0; drache.Geh(); } else if (blech) sp.Zerlegt(p); else if (IstPfahl(f.form)) { Koerper.Wirf("pfahl", p + Vector3.up * .1f, Vector3.down * 2.2f + Vector3.forward * .01f, Koerper.Matte(.36f, .28f, .20f), .01f, .1f, 0, 0); Pracht.Teile(3, p + Vector3.up * .2f, new Color(.34f, .28f, .22f, .5f), 5, .5f, 1.1f, 1, Vector3.up * .6f, .9f); } else if (f.form == "feldamboss") { Koerper.Wirf("amboss", p + Vector3.up * .5f, Vector3.up * 2 + Random.insideUnitSphere, Color.white, 1, 1, 10, 90); Koerper.Wirf("klotz", p + Vector3.up * .2f, Random.insideUnitSphere + Vector3.up, Color.white, 1, 1, 10, 60); } }
    }
}
