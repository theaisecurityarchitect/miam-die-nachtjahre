using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Der Held in der Halle: Steuerung, Fähigkeiten, Waage, Erbe des Hauses.
    public partial class Spieler : Kaempe
    {
        static readonly Vector3 LichtOrt = new(-.7f, 5.4f, -.8f); [NonSerialized] public Werte w; public float kraft, maxKraft, waage, schild, schildT; public int flaschen = 3; float flaschenFort;
        public readonly float[] abkling = new float[Held.Plaetze], abklingMax = new float[Held.Plaetze]; public float ausweichT; public const float AusweichPause = .9f;
        class Segen { public string wert; public float zahl, t, dauer, takt; public string name; public Faehigkeit f; } readonly List<Segen> segen = new(); public string SegenText => segen.Count > 0 ? segen[^1].name : "";
        List<Vector3> weg; Gegner ziel; Ding dingZiel; float tatT, rolleT, eileT, wirbelT, wirbelTakt, lastTat, stehT; Vector3 rolle; Faehigkeit wirbel; int schnittNr, trefferNr, todNr; float wucht, rausch, rauschT, nebelAus; bool letzteFackel, ueberlebt; Light licht; Gitter G => Spiel.I.hallen.gitter;
        InputAction bewegen, zeigen, stehen, ausweichen, flasche, nutzen, zielen; readonly InputAction[] tasten = new InputAction[5]; Faehigkeit gemerkt; float gemerktT; bool klickLauf;
        public Gegner unterMaus; public Ding dingUnterMaus;

        public override bool Unverwundbar => rolleT > 0 || festT > 0 || Spiel.I.Pausiert || Netz.An && Spiel.I.ui.Fragt;

        public void Richte(Held h)
        {
            held = h; figur = Instantiate(Bestand.I.Figur(h.Klasse.figur), transform).GetComponent<Figur>(); figur.Hausfarbe(Daten.Farbe(h.Haus.farbe)); figur.kennung = Figur.Eigen; radius = .42f; schwere = 3;
            Neu(true); TiereBereit();
            var g = new GameObject("Fackelschein"); g.transform.SetParent(transform, false); g.transform.localPosition = LichtOrt; licht = g.AddComponent<Light>(); licht.type = LightType.Point; licht.color = new Color(1f, .80f, .58f); licht.range = 17; licht.intensity = 90; licht.shadows = LightShadows.Soft; licht.shadowStrength = .75f; licht.shadowNearPlane = .5f; Dunst.Held = licht;
            var a = Spiel.I.eingabe.FindActionMap("Spiel"); bewegen = a["Bewegen"]; zeigen = a["Zeigen"]; stehen = a["Stehenbleiben"]; ausweichen = a["Ausweichen"]; flasche = a["Flasche"]; nutzen = a["Nutzen"]; zielen = a["Zielen"]; for (int i = 0; i < 5; i++) tasten[i] = a["Faehigkeit" + (i + 1)];
        }
        /// Werte neu berechnen (Stufe, Ausrüstung, Sterne)
        public void Neu(bool voll = false)
        {
            float an = maxLeben > 0 ? leben / maxLeben : 1, ak = maxKraft > 0 ? kraft / maxKraft : 1; w = held.Rechne(); if (held.Regel("halberuestung") > 0) w["ruestung"] *= .5f; Umgelegt(); maxLeben = w["leben"]; maxKraft = w["kraft"]; ruestung = w["ruestung"];
            leben = voll ? maxLeben : Mathf.Min(maxLeben, an * maxLeben); kraft = voll ? maxKraft : ak * maxKraft; if (figur) Kleider.Ziehe(figur, held); Umgezogen = true;
        }
        float S(string k) { float v = w[k]; for (int i = 0; i < segen.Count; i++) if (segen[i].wert == k) v += segen[i].zahl; return v; }
        public float Mitte => 22 + w["schwelle"]; public bool ImGleichgewicht => Mathf.Abs(waage) <= Mitte; public bool Ueberstrahlt => waage > 60; public bool Verdunkelt => waage < (held.Regel("nachtkind") > 0 ? -20 : -60);
        /// Wer still steht und nichts tut, ist im Dunkeln nicht zu hören.
        public override bool Lautlos => stehT > .35f && lastTat > .6f && tatT <= 0;
        public float Grundschaden => 11 + 2.7f * (held.stufe - 1);
        float Tempo => (1 + S("tempo") + rausch + TaktTempo + (leben < maxLeben * .5f ? R("erfroren") : 0)) * (frostT > 0 ? .8f : 1); float LaufTempo => 6.1f * (1 + S("lauf") + rausch * .6f + jagd + GestaltTempo + (Verborgen ? R("barfuss") : 0) + (segen.Count > 0 ? R("sohlen") : 0) + (eileT > 0 ? .35f : 0) + Sohlen) * TempoFaktor * (Nachtwerk.I is { } last ? last.Last : 1);

        // ------------------------------------------------------------ Schritt
        void Update()
        {
            float dt = Time.deltaTime; if (Spiel.I.Pausiert || Spiel.I.ui.EbenZu && !Netz.An || dt <= 0) return;
            if (tot) return; using var _kreis = Funk.In(Funk.Kreis.Held); Zustaende(dt); Maechte.Takt(this, dt); Uhren(dt); if (Gesperrt) { unterMaus = null; dingUnterMaus = null; ziel = null; dingZiel = null; weg = null; } else { Maus(); Eingabe(); } if (!this) return; /* die Taste hat aus der Halle geführt */ Bewege(dt); ruestung = S("ruestung");
        }
        void Uhren(float dt)
        {
            Leben(dt); float ab = (1 + S("abkling")) * (laeuft ? 1 + held.Regel("rastlos") : 1); Abkuehlen(dt * ab); ausweichT = Mathf.Max(0, ausweichT - dt * (1 + held.Regel("rueckenwind")));
            tatT -= dt; eileT -= dt; gemerktT -= dt; festT -= dt; rauschT -= dt; if (rauschT <= 0) rausch = 0; if (schild > 0 && (schildT -= dt) <= 0) SchildWeg();
            for (int i = segen.Count - 1; i >= 0; i--) { var s = segen[i]; s.t -= laeuft && s.f != null ? dt * (1 - R("m_hafenfest")) : dt; if (s.f != null) Haelt(s, dt); if (s.t <= 0) { segen.RemoveAt(i); if (s.f != null) Endet(s.f); } }
            lastTat += dt; if (lastTat > 1.2f) waage = Mathf.MoveTowards(waage, 0, dt * 7); stehT = laeuft || rolleT > 0 ? 0 : stehT + dt; laufT = laeuft ? laufT + dt : Mathf.Max(0, laufT - dt * 3); Nebenher(dt);
            var lp = transform.position + LichtOrt; lp = Spiel.I.hallen.gitter.Schiebe(lp, 1.9f); lp.y = transform.position.y + LichtOrt.y; licht.transform.position = Vector3.Lerp(licht.transform.position, lp, 1 - Mathf.Exp(-9 * dt)); // weicht Wänden aus, sonst brennen sie weiß aus
            figur.zielen = figur.bogen && tatT > 0 ? 1 : 0; licht.color = Color.Lerp(licht.color, Spiel.Klingenlicht, dt * 3); licht.intensity = Mathf.Lerp(licht.intensity, (78 + waage * .35f) * Spiel.LichtFaktor * Spiel.I.Schwaechung * (Verborgen ? .45f : 1), dt * 3);
        }
        void Maus()
        {
            var k = Spiel.I.kamera; unterMaus = null; dingUnterMaus = null; if (Geraet.Pad) { mausOrt = transform.position + blick * 4; if (tatT <= 0) dingUnterMaus = Nahes(); return; } if (Spiel.I.ui.UeberFlaeche) return;
            var s = zeigen.ReadValue<Vector2>(); Boden(k, s, 1.0f, out var brust); Boden(k, s, 0, out var boden); float best = 1.5f;
            foreach (var g in Gegner.Alle) { if (g.tot || g.friedlich || !g.wach) continue; float d = Mathf.Min(Abst(g.transform.position, brust), Abst(g.transform.position, boden)) - g.radius * .8f; if (d < best) { best = d; unterMaus = g; } }
            best = 1.3f; if (!unterMaus) foreach (var d in Ding.Alle) { if (!d.Nutzbar) continue; float q = Mathf.Min(Abst(d.transform.position, boden), Abst(d.transform.position, brust)) - d.griff; if (q < best) { best = q; dingUnterMaus = d; } }
            mausOrt = unterMaus ? unterMaus.transform.position : boden;
        }
        Vector3 mausOrt; static float Abst(Vector3 a, Vector3 b) { a.y = b.y = 0; return Vector3.Distance(a, b); }
        static void Boden(Camera k, Vector2 s, float h, out Vector3 p) { var r = k.ScreenPointToRay(s); float t = (h - r.origin.y) / Mathf.Min(-.01f, r.direction.y); p = r.origin + r.direction * t; p.y = 0; }

        void Eingabe()
        {
            bool ueber = Spiel.I.ui.UeberFlaeche;
            if (flasche.WasPressedThisFrame()) Trinke();
            if (ausweichen.WasPressedThisFrame() && (gestaltF == null || gestaltF.R("ohnerolle") <= 0) && ausweichT <= 0 && rolleT <= 0 && fesselT <= 0) { var m = Kamerarichtung(bewegen.ReadValue<Vector2>()); Rolle(m.sqrMagnitude > .05f ? m : Zu(mausOrt)); return; }
            if (nutzen.WasPressedThisFrame()) { var n = Nahes(); if (n) { n.Nutze(this); return; } }
            var maus = tasten[0]; bool feld = !ueber && !Geraet.Pad;
            if (feld && maus.WasPressedThisFrame()) { ziel = unterMaus; dingZiel = ziel ? null : dingUnterMaus; klickLauf = !ziel && !dingZiel && !stehen.IsPressed(); }
            if (maus.IsPressed() && !ueber)
            {
                if (stehen.IsPressed() || Geraet.Pad) Wirke(Auf(0), ZielOrt());
                else if (ziel && !ziel.tot) Verfolge(ziel);
                else if (unterMaus && !klickLauf) ziel = unterMaus;
                else if (dingZiel) { }
                else if (klickLauf && Abst(mausOrt, transform.position) > .5f && Time.frameCount % 6 == 0) weg = G.Weg(transform.position, mausOrt, .4f);
            }
            else if (!maus.IsPressed()) { klickLauf = false; if (ziel && (ziel.tot || tatT <= 0)) ziel = null; }
            if (dingZiel) { if (Abst(dingZiel.transform.position, transform.position) < dingZiel.griff + 1.9f) { var d = dingZiel; dingZiel = null; weg = null; d.Nutze(this); } else if (weg == null || weg.Count == 0) weg = G.Weg(transform.position, dingZiel.transform.position, .4f); }
            for (int i = 1; i < 5; i++) if (tasten[i].WasPressedThisFrame() && !(i == 1 && ueber)) { gemerkt = Auf(i); gemerktT = gemerkt == null ? 0 : .35f; } else if (i == 1 && tasten[1].IsPressed() && !ueber && tatT <= 0 && gemerktT <= 0 && abkling[1] <= 0) { gemerkt = Auf(1); gemerktT = gemerkt == null ? 0 : .1f; }
            if (gemerktT > 0 && (wirbelT > 0 || strahlT > 0) && gemerkt.id != (wirbelT > 0 ? wirbel : strahl).id && Kann(gemerkt)) { if (wirbelT > 0) WirbelEnde(); if (strahlT > 0) StrahlEnde(); tatT = 0; }
            if (gemerktT > 0 && tatT <= 0 && rolleT <= 0 && Wirke(gemerkt, ZielOrt())) gemerktT = 0;
        }
        Ding Nahes() { Ding n = null; float b = 3.2f; foreach (var d in Ding.Alle) { float q = Abst(d.transform.position, transform.position) - d.griff; if (d.Nutzbar && q < b) { b = q; n = d; } } return n; }
        Vector3 ZielOrt()
        {
            if (!Geraet.Pad) return mausOrt; var st = Kamerarichtung(zielen.ReadValue<Vector2>()); bool frei = st.sqrMagnitude > .12f; var hin = frei ? st.normalized : blick; Gegner n = null; float b = 14; foreach (var g in Gegner.Alle) { if (g.tot || g.friedlich || !g.wach) continue; float d = Abst(g.transform.position, transform.position) + Vector3.Angle(hin, Zu(g.transform.position)) * (frei ? .22f : .06f) + (g.Nebensache ? 6 : 0); if (d < b) { b = d; n = g; } }
            return n ? n.transform.position : transform.position + hin * 5;
        }
        void Verfolge(Gegner g)
        {
            var f = Auf(0); if (f == null) return; float reich = (f.art == "hieb" ? f.reichweite * .85f : f.reichweite * .88f) + g.radius;
            if (Abst(g.transform.position, transform.position) <= reich && G.Sicht(transform.position, g.transform.position)) { weg = null; Wirke(f, g.transform.position); } else if (tatT <= 0 && (weg == null || Time.frameCount % 12 == 0)) weg = G.Weg(transform.position, g.transform.position, .4f);
        }
        public static Vector3 Kamerarichtung(Vector2 v) { var r = Quaternion.Euler(0, Spiel.I.kamera.transform.eulerAngles.y, 0) * new Vector3(v.x, 0, v.y); return r.magnitude > 1 ? r.normalized : r; }
        Vector3 Zu(Vector3 p) { var d = p - transform.position; d.y = 0; return d.sqrMagnitude > .001f ? d.normalized : blick; }

        void Rolle(Vector3 r) { rolle = r.normalized; rolleT = .42f; ausweichT = AusweichPause; tatT = 0; weg = null; if (wirbelT > 0) WirbelEnde(); if (strahlT > 0) StrahlEnde(); blick = rolle; NachRolle(); figur.Arme(true); figur.Tat("Rolle", .50f); if (tier) tier.Ducke(.40f); Ton.Spiele("Rolle", transform.position); Wirkung.Rauch(transform.position, new Color(.35f, .32f, .30f, .35f), 4, .3f, .9f, .6f); Erbe("ausweichen", transform.position); Maechte.Ausgewichen(this, transform.position); }

        void Bewege(float dt)
        {
            var p = transform.position; Vector3 v = Vector3.zero;
            if (rolleT > 0) { rolleT -= dt; v = rolle * 13.5f * (1 + R("leichtgepaeck")) * Mathf.Clamp01(rolleT * 4 + .35f); if (rolleT <= 0) figur.Arme(false); }
            else if (tatT <= 0 || wirbelT > 0 || strahlT > 0)
            {
                var m = Gesperrt ? Vector3.zero : Kamerarichtung(bewegen.ReadValue<Vector2>()); if (m.sqrMagnitude > .03f) { weg = null; dingZiel = null; if (!tasten[0].IsPressed()) ziel = null; v = m * LaufTempo; }
                else if (weg != null && weg.Count > 0) { var d = weg[0] - p; d.y = 0; if (d.magnitude < .2f) weg.RemoveAt(0); else v = d.normalized * Mathf.Min(LaufTempo, d.magnitude / dt); }
                if (wirbelT > 0) v *= Geleitet ? .9f : .7f; else if (strahlT > 0) v *= .5f;
            }
            laeuft = v.sqrMagnitude > 1; if (v.sqrMagnitude > .1f && rolleT <= 0 && (wirbelT <= 0 || Geleitet) && strahlT <= 0) blick = Vector3.Slerp(blick, v.normalized, dt * 16);
            transform.position = G.Bewege(p, v * dt + Rueckstoss(dt), radius); if (wirbelT <= 0 || Geleitet) figur.transform.rotation = Quaternion.Slerp(figur.transform.rotation, Quaternion.LookRotation(blick), dt * 18);
            if (rolleT <= 0 && (tatT <= 0 && wirbelT <= 0 || Geleitet)) { float t = v.magnitude; if (t > .6f) { figur.Lauf("Laufen", Mathf.Clamp(t / 5.2f, .7f, 1.6f)); schritt -= t * dt; if (schritt <= 0) { schritt = 2.3f; bool nass = Spiel.I.hallen.ImWasser(p); Ton.Spiele(nass ? "SchrittWasser" : held.Gebiet.schritt, p, .5f); if (nass) Wirkung.Splitter(p + Vector3.up * .12f, new Color(.75f, .85f, .88f), 5, 2.4f); } } else figur.Lauf(Spiel.I.ImKampf && !figur.Schwebt ? "Bereit" : "Stehen"); }
        }
        float schritt;

        // ------------------------------------------------------------ Waage
        void Waage(float d)
        {
            waage += d; if (R("umkehr") > 0 && Mathf.Abs(waage) >= 100) { waage = -Mathf.Sign(waage) * 55; TatWaage(waage > 0); Spiel.I.ui.Hinweis("Die Waage dreht sich um."); Pracht.Wucht(transform.position, 3, Pracht.Von(waage > 0 ? "licht" : "dunkel"), Daten.I.ElementFarbe(waage > 0 ? "licht" : "dunkel")); return; } if (SegenRegel("waagehalt") > 0 || held.Regel("ruht") > 0) waage = Mathf.Clamp(waage, -99, 99); if (Mathf.Abs(waage) < 100) return; bool hell = waage > 0; waage = 0; TatWaage(hell); var c = Daten.I.ElementFarbe(hell ? "licht" : "dunkel"); var p = transform.position; bool um = held.Haus.ausloeser == "kippen"; Welle(p, 7, c, hell ? "licht" : "dunkel"); Spiel.I.Wackle(.7f); Ton.Spiele("Kippen", p); Spiel.I.ui.Hinweis(um ? "Die Waage kippt. Úvanwë steht dazwischen." : hell ? "Zu viel Licht. Die Waage kippt." : "Zu viel Dunkelheit. Die Waage kippt.");
            var f = new Faehigkeit { element = hell ? "licht" : "dunkel", schaden = um ? held.Haus.zahl * 1.6f : 3, taste = 1, nebenbei = true }; foreach (var g in Gegner.In(p, 7)) Triff(g, f, 1, (g.transform.position - p).normalized * 8, 1.5f); if (!um) { leben = Mathf.Max(1, leben - maxLeben * .15f); figur.Blitz(1); wankT = .5f; tatT = .5f; figur.Tat("Getroffen", .5f); }
        }

        public override void Entgangen(Wesen von) { Einsatz(von); SegelEntgangen(von); TatEntgangen(von); }
        void Trinke() { if (flaschen <= 0 || leben >= maxLeben) { if (flaschen <= 0) Spiel.I.ui.Hinweis("Die Glutflasche ist leer"); return; } flaschen--; TatTrank(); Heile(maxLeben * (held.Regel("halbeflasche") > 0 ? .21f : .42f)); Ton.Spiele("Trinken", transform.position); }
        public void Ruhe() { leben = maxLeben; kraft = maxKraft; flaschen = 3; waage = 0; brandT = frostT = 0; nachT = 0; TatRast(); }

        // ------------------------------------------------------------ Schaden und Tod
        protected override void NachTreffer(float d, Schlag s)
        {
            TatWunde(d); GestaltWunde(); figur.Blitz(.22f); Spiel.I.ui.Getroffen(d / maxLeben); Ton.Spiele("Getroffen", transform.position, Mathf.Clamp(d / maxLeben * 5, .3f, 1)); Spiel.I.Wackle(Mathf.Clamp(d / maxLeben * 1.6f, .05f, .5f)); Wirkung.Funken(Brust, new Color(.8f, .1f, .08f), 6, 4);
            Maechte.Getroffen(this, d, s.von); if (d > maxLeben * .10f) Erbe("schwerGetroffen", transform.position); if (s.von) Erbe("getroffen", s.von.transform.position, s.von); if (leben < maxLeben / 3 && !letzteFackel) { letzteFackel = true; Erbe("wenigLeben", transform.position); } if (leben > maxLeben * .6f) letzteFackel = false;
        }
        protected override bool Rettung()
        {
            var h = held.Haus; if (SchuldRettung() || LetzterFaden()) return true; if (h.ausloeser != "toedlich" || ueberlebt) return false; ueberlebt = true; leben = maxLeben * h.zahl; Welle(transform.position, 6, new Color(1, .5f, .2f), "feuer"); Spiel.I.ui.Hinweis("Glutblut: Du stehst noch."); foreach (var g in Gegner.In(transform.position, 6)) g.Treffe(new Schlag { schaden = Grundschaden * 2, element = "feuer", von = this, stoss = (g.transform.position - transform.position).normalized * 9, zustand = 1 }); return true;
        }
        protected override void Sterbe(Schlag s) { weg = null; ziel = null; Aufhoeren(); figur.Arme(true); figur.Tat("Tod", 1.6f); Ton.Spiele("Heldentod", transform.position); Spiel.I.Gefallen(); }
        public void Aufstehen(Vector3 p) { tot = false; transform.position = p; Ruhe(); figur.Arme(false); figur.Lauf("Stehen"); brandT = brandS = wankT = fesselT = 0; stoss = Vector3.zero; tatT = rolleT = wirbelT = 0; segen.Clear(); Aufhoeren(); }
        protected override void Brannte(float d) => Spiel.I.ui.Getroffen(d / maxLeben);

        // ------------------------------------------------------------ Erbe des Hauses
        public void Erbe(string anlass, Vector3 ort, Wesen wer = null)
        {
            GlutErbe(anlass); var h = held.Haus; if (h.ausloeser != anlass) return; var c = Daten.I.ElementFarbe(h.element);
            switch (h.wirkung)
            {
                case "nova": { Welle(ort, 4.5f, c, h.element); var f = new Faehigkeit { element = h.element, schaden = h.zahl, taste = 1, nebenbei = true }; int n = trefferNr; foreach (var g in Gegner.In(ort, 4.5f)) Triff(g, f, 1, (g.transform.position - ort).normalized * 5, 1); trefferNr = n; break; }
                case "schild": if (schildT <= 0 || schild <= 0) { Schilde(maxLeben * h.zahl, 4); Wirkung.Zeichne(Zeichen.Siegel, transform.position, 1.6f, c * 1.4f, 1, 0, 0, 0, transform); } break;
                case "bereit": AllesBereit(); Spiel.I.ui.Hinweis("Blutrolle: Alles ist bereit"); break;
                case "eile": eileT = 2.2f; break;
                case "wucht": wucht = h.zahl; break;
                case "heilung": Heile(maxLeben * h.zahl, true); break;
                case "rausch": rausch = Mathf.Min(h.zahl * 5, rausch + h.zahl); rauschT = 4; break;
                case "frost": if (wer && Abst(wer.transform.position, transform.position) < 4) wer.Treffe(new Schlag { schaden = Grundschaden * h.zahl, element = "eis", von = this, zustand = 1.5f }); break;
            }
        }
        public void Besiegt(Gegner g)
        {
            todNr++; TatSieg(g); Gefallen(g); Maechte.Besiegt(this, g); Erbe("tod", transform.position); if (todNr % 10 == 0) Erbe("jederZehnte", transform.position); if (ImGleichgewicht) Erbe("todImGleichgewicht", transform.position);
            if (++flaschenFort >= 14 && flaschen < 3) { flaschen++; flaschenFort = 0; }
        }
    }
}
