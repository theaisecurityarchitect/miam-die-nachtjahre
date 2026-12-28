using System.Collections.Generic;
using UnityEngine;

namespace Nachtjahre
{
    /// Die Kämpfer der Blutnacht und des Hofes: von hinten, vom Dach, aus dem Schatten, hinter dem Schild, mit Gift und mit Messern, die zurückkommen.
    public partial class Gegner
    {
        static readonly Color Rotwarn = new(1f, .22f, .18f), Offenfarbe = new(1f, .85f, .5f);
        bool dach, stuerzt, getarnt; Vector3 unten; protected float offenT;
        /// Auf dem Dach zählt für die Sichtlinie der Fleck darunter.
        Vector3 Auge => dach ? unten : transform.position; bool Heimlich => getarnt; float Wachsicht => getarnt ? 8 : dach ? 14 : 11.5f;
        /// Wer auf das Banner oder den Vetter geschworen hat, gibt nicht auf. Seit dem Jahr 800 dürfen Elben fallen, und jeder davon wird gezählt.
        protected virtual bool Schwoert => d.id is "blutklinge" or "schattenklinge" or "duellant" or "gestrichener" or "tiefenklinge" or "lauscher";

        void RichteMesser() { getarnt = d.verhalten == "schatten"; if (d.verhalten == "dach" && raum != null) Steige(); }
        bool Handelt => this && !tot && !friedlich; bool Kann => Handelt && !Handlungsunfaehig;
        void Umsehen(Vector3 v) { v.y = 0; if (v.sqrMagnitude > .01f) blick = v.normalized; }

        // ------------------------------------------------------------ Von hinten
        /// Hauslose und stille Diener laufen am Helden vorbei und suchen den Rücken.
        Vector3 Ruecken(Vector3 p, Vector3 r, bool sicht, float ab)
        {
            if (!sicht || ab > 6) return Weg(p, r, sicht, ab); var ziel = Sp.transform.position - Sp.blick * 1.5f; var z = ziel - p; z.y = 0; if (z.sqrMagnitude < .2f || !G.Frei(ziel)) return r; float quer = Vector3.Dot(Vector3.Cross(Vector3.up, r), z) >= 0 ? 1 : -1;
            return Vector3.Angle(z, r) < 25 && ab < 2.4f ? (z.normalized + Vector3.Cross(Vector3.up, r) * quer * 1.2f).normalized : z.normalized;
        }
        bool ImRuecken => Vector3.Angle(Sp.blick, Sp.transform.position - transform.position) < 65;
        float Hiebmal() { if (d.verhalten != "ruecken" || !ImRuecken) return 1; Spiel.I.ui.Zahl(Sp.Brust + Vector3.up * .8f, "von hinten", new Color(1f, .5f, .4f), false); return 1.6f; }

        // ------------------------------------------------------------ Vom Dach
        /// Sucht eine Mauer im Norden oder Osten des Raumes, dort sieht man ihn. Findet er keine, kämpft er unten.
        void Steige()
        {
            var r = raum.r; for (int i = 0; i < 14; i++)
            {
                bool nord = Random.value < .5f; int a = nord ? Random.Range(r.xMin * 2 + 2, r.xMax * 2 - 2) : Random.Range(r.yMin * 2 + 2, r.yMax * 2 - 2), rand = nord ? r.yMax * 2 : r.xMax * 2; bool F(int laengs, int tief) => nord ? G.Frei(laengs, rand + tief) : G.Frei(rand + tief, laengs);
                if (F(a, 0) || F(a - 1, 0) || F(a + 1, 0) || !F(a, -1)) continue; bool besetzt = false; foreach (var g in Alle) if (g != this && g.dach && (g.unten - (nord ? new Vector3(a, 0, rand) : new Vector3(rand, 0, a))).sqrMagnitude < 9) besetzt = true; if (besetzt) continue;
                unten = nord ? new Vector3(a + .5f, 0, rand - .7f) : new Vector3(rand - .7f, 0, a + .5f); transform.position = (nord ? new Vector3(a + .5f, 0, rand + .3f) : new Vector3(rand + .3f, 0, a + .5f)) + Vector3.up * 4.5f; blick = nord ? Vector3.back : Vector3.left; transform.rotation = Quaternion.LookRotation(blick); dach = true; return;
            }
        }
        void VomDach(float dt)
        {
            tatT -= dt; pause -= dt; if (Sp.tot) { if (figur) figur.zielen = 0; return; } var zu = Sp.transform.position - unten; zu.y = 0; float ab = zu.magnitude; bool sicht = ab < 15 && G.Sicht(unten, Sp.transform.position); figur.zielen = sicht ? 1 : 0; if (tatT > 0) return; Umsehen(zu); Dreh(dt); figur.Lauf("Bereit"); if (!sicht || pause > 0) return;
            pause = d.takt * Random.Range(.9f, 1.3f); tatT = 1.0f; var r = zu.normalized; const float Lang = 8.5f, Vor = .8f; bool fehl = Fehlt(); if (fehl) r = Quaternion.Euler(0, Random.Range(-25, 25), 0) * r; Wirkung.Zeichne(Zeichen.Warnbahn, unten + r * Lang, .38f, Rotwarn, Vor, Quaternion.LookRotation(r).eulerAngles.y, 0, Lang);
            Spiel.I.Spaeter(Vor, () => { if (!Handelt || !dach) return; Ton.Spiele("Bogen", transform.position, .7f); Wirkung.Funken(Brust + r * .6f, Farbe, 4, 5); Geschoss.WirfFeind(this, unten + Vector3.up * 1.4f, r, schaden, 24, Farbe, null, .3f, true); });
        }
        /// Jeder Treffer holt ihn herunter, und unten liegt er erst einmal.
        void Stuerze()
        {
            dach = false; stuerzt = true; offenT = 1.8f; var von = transform.position; float s = 0; if (figur) { figur.zielen = 0; figur.Tat("Umgeworfen", .9f); } if (!tot) Spiel.I.ui.Zahl(Brust, "vom Dach geholt", Offenfarbe, false);
            Spiel.I.Jeden(.6f, dt => { if (!this || !stuerzt) return; s = Mathf.Min(1, s + dt / .42f); transform.position = Vector3.Lerp(von, unten, s) + Vector3.up * Mathf.Sin(s * Mathf.PI) * .7f; if (s < 1) return; stuerzt = false; transform.position = unten; stoss = Vector3.zero; wankT = Mathf.Max(wankT, 1.1f); tatT = 1.1f; pause = 1; Ton.Spiele("Einschlag_erde", unten, .5f); Wirkung.Rauch(unten + Vector3.up * .2f, new Color(.40f, .38f, .36f, .5f), 6, .5f, 1.3f); });
        }

        // ------------------------------------------------------------ Aus dem Schatten
        void Tarne(bool an)
        {
            if (getarnt == an) return; getarnt = an; Wirkung.Rauch(transform.position + Vector3.up, new Color(.05f, .04f, .08f, .8f), 9, .5f, 1.5f); Zeige(!an); if (!an) offenT = 2.6f;
        }
        /// Unsichtbar bis zum Kreis. Danach steht sie da, und das ist der Augenblick.
        bool Schatten(float dt, Vector3 r, float ab, bool sicht)
        {
            if (!getarnt) { if (offenT > 0 || pause > 0 || ab < 1.6f) return false; Tarne(true); Ton.Spiele("Schleier", transform.position, .4f); pause = d.takt * Random.Range(.5f, .8f); return true; }
            var p = transform.position; if (Random.value < dt * 5) Wirkung.Rauch(p + Vector3.up * .15f, new Color(.06f, .05f, .10f, .55f), 1, .2f, .8f, .8f); if (ab > 4.5f) transform.position = G.Bewege(p, Weg(p, r, sicht, ab) * d.tempo * 1.25f * dt, radius * .8f);
            if (pause > 0 || !sicht || ab > 9) return true; pause = d.takt; tatT = 1.1f + Schattenwarnung; float Vor = Schattenwarnung; if (d.id == "tuerklopfer") Ton.Spiele("Klopfen", Sp.transform.position, .8f); var hin = Sp.transform.position - Sp.blick * 1.6f; if (!G.Frei(hin)) hin = Sp.transform.position - r * 1.6f; hin = G.Schiebe(hin, .45f); Wirkung.Zeichne(Zeichen.Warnkreis, hin, 1.9f, Rotwarn, Vor); Wirkung.Rauch(hin + Vector3.up * .5f, new Color(.05f, .04f, .08f, .7f), 6, .5f, 1.2f); Ton.Spiele("Schleier", hin, .5f);
            Spiel.I.Spaeter(Vor, () => { if (!Handelt || Sp.tot || !getarnt) return; transform.position = hin; Umsehen(Sp.transform.position - hin); transform.rotation = Quaternion.LookRotation(blick); Tarne(false); figur.Tat("Stoss", .5f); Ton.Spiele("Sprung", hin, .6f); Wirkung.Zeichne(Zeichen.Hieb, hin, 2.2f, Farbe * 1.5f, .25f, transform.eulerAngles.y, 120); Jeder(() => { var z = Sp.transform.position - hin; z.y = 0; if (z.magnitude < 2.3f && !Sp.Unverwundbar) Verletze(1.5f, blick * 4); }); }); return true;
        }

        // ------------------------------------------------------------ Hinter dem Schild
        /// Dreht sich langsam, stößt weit, steht danach offen.
        bool Schildwache(float dt, Vector3 r, float ab, bool sicht)
        {
            if (sicht && pause <= 0 && ab < 5.2f && Vector3.Angle(blick, r) < 30)
            {
                pause = d.takt * Random.Range(1f, 1.3f); const float Vor = .6f, Weit = 5; tatT = Vor + .3f + 1.5f; var s = blick; var von = transform.position; figur.Lauf("Schild"); Wirkung.Zeichne(Zeichen.Warnbahn, von + s * Weit / 2, 1.0f, Rotwarn, Vor, Quaternion.LookRotation(s).eulerAngles.y, 0, Weit / 2); var traf = new HashSet<Kaempe>();
                Spiel.I.Spaeter(Vor, () => { if (!Kann) return; figur.Tat("Schildsturm", .5f); Ton.Spiele("Sprung", transform.position, .7f); Spiel.I.Jeden(.28f, q => { if (!Kann) return; transform.position = G.Bewege(transform.position, s * Weit / .28f * q, radius * .8f); Jeder(() => { if (!traf.Contains(Sp) && (Sp.transform.position - transform.position).magnitude < 1.6f && !Sp.Unverwundbar) { traf.Add(Sp); Verletze(1.25f, s * 11); Spiel.I.Wackle(.3f); } }); }); });
                Spiel.I.Spaeter(Vor + .32f, () => { if (!Handelt) return; offenT = 1.6f; figur.Lauf("Lauern"); Spiel.I.ui.Zahl(Brust + Vector3.up * .7f, "offen", Offenfarbe, false); }); return true;
            }
            var p = transform.position; blick = Vector3.Slerp(blick, sicht ? r : Weg(p, r, sicht, ab), dt * 2.4f); if (blick.sqrMagnitude < .01f) blick = r; var v = ab > 2.2f ? Weg(p, r, sicht, ab) : Vector3.zero; v = (v + Abstand(p)) * d.tempo * TempoFaktor * (blendT > 0 ? .5f : 1); transform.position = G.Bewege(p, v * dt + Rueckstoss(dt), radius * .8f); Dreh(dt); if (v.magnitude > .7f) figur.Lauf("Gehen", Mathf.Clamp(v.magnitude / 1.9f, .6f, 1.7f)); else figur.Lauf("Schild"); return true;
        }
        /// Von vorn kommt wenig durch, solange der Schild steht.
        protected override float VorTreffer(float m, Schlag s)
        {
            m = Hinterruecks(m, s); if (d == null || d.verhalten != "schild" || offenT > 0 || !wach || Handlungsunfaehig || !s.von) return m; var zu = s.von.transform.position - transform.position; zu.y = 0; if (Vector3.Angle(transform.forward, zu) > 65) return m;
            Wirkung.Funken(Brust + transform.forward * .6f, new Color(1f, .92f, .7f) * 1.6f, 5, 5); Ton.Spiele("Hammer", transform.position, .35f); if (Random.value < .3f) Spiel.I.ui.Zahl(Brust + Vector3.up * .7f, "Schild", new Color(.8f, .85f, .95f), false); return m * .18f;
        }

        // ------------------------------------------------------------ Gift
        /// Zwei Fläschchen: eins für dich, eins für den Ort, an den du laufen willst. Kommt man ihr nah, lässt sie eine Wolke zurück.
        bool Mischerin(Vector3 r, float ab, bool sicht)
        {
            if (!sicht || pause > 0) return false; var gruen = new Color(.55f, 1f, .28f);
            if (ab < 3.2f) { pause = d.takt * .8f; tatT = .55f; Zone.LegeFeind(transform.position, 2.0f, 3.2f, schaden * .3f, gruen, false); Wirkung.Rauch(transform.position + Vector3.up * .6f, new Color(.25f, .40f, .12f, .6f), 10, .8f, 1.7f); figur.Tat("Rolle", .5f); Ton.Spiele("Schleier", transform.position, .5f); Spiel.I.Jeden(.4f, q => { if (Kann) transform.position = G.Bewege(transform.position, -r * 11 * q, radius * .8f); }); return true; }
            if (ab > d.reichweite) return false; pause = d.takt * Random.Range(1f, 1.4f); tatT = .85f; figur.Tat("Stoss", .75f); bool fehl = Fehlt();
            for (int i = 0; i < 2; i++)
            {
                var q = Random.insideUnitCircle * (fehl ? 3.2f : .5f); var ziel = Sp.transform.position + (i == 0 ? Vector3.zero : Sp.blick * 3.2f) + new Vector3(q.x, 0, q.y); if (!G.Frei(ziel)) { if (i == 1) continue; ziel = Sp.transform.position; } float ab0 = .3f + i * .18f; const float Flug = .75f; Wirkung.Zeichne(Zeichen.Warnkreis, ziel, 1.8f, gruen, ab0 + Flug);
                Spiel.I.Spaeter(ab0, () => { if (!Handelt) return; var von = transform.position + Vector3.up * 1.6f; float s = 0; Ton.Spiele("Wurfspeer", von, .35f); Spiel.I.Jeden(Flug, dt => { s = Mathf.Min(1, s + dt / Flug); Wirkung.Glut(Vector3.Lerp(von, ziel, s) + Vector3.up * Mathf.Sin(s * Mathf.PI) * 2.3f, gruen, 1, .04f, .4f, .25f, 0); }); Spiel.I.Spaeter(Flug, () => { if (!Spiel.I.InHalle) return; Ton.Spiele("Urne", ziel, .6f); Wirkung.Splitter(ziel + Vector3.up * .1f, new Color(.5f, .7f, .5f), 7, 3); Wirkung.Rauch(ziel + Vector3.up * .3f, new Color(.25f, .40f, .12f, .55f), 5, .6f, 1.6f); if (this) Zone.LegeFeind(ziel, 1.8f, 3.4f, schaden * .3f, gruen, false); }); });
            }
            return true;
        }

        // ------------------------------------------------------------ Messer, die zurückkommen
        /// Fünf Messer im Fächer. Wo sie enden, zeigt eine Bahn, auf welchem Weg sie heimkehren.
        bool Reigenwurf(Vector3 r, float ab, bool sicht)
        {
            if (!sicht || pause > 0 || ab > d.reichweite) return false; pause = d.takt * Random.Range(1f, 1.3f); tatT = .5f; figur.Tat("Wirbel", .5f); bool fehl = Fehlt(); if (fehl) r = Quaternion.Euler(0, Random.Range(-30, 30), 0) * r; int n = elite != null ? 7 : 5; const float Fern = 8.5f; Ton.Spiele("Wurfspeer", transform.position, .5f);
            Spiel.I.Spaeter(.28f, () =>
            {
                if (!Kann) return; var m = transform.position; for (int i = 0; i < n; i++)
                {
                    var z = Quaternion.Euler(0, (i - (n - 1) / 2f) * 15, 0) * r; Geschoss.WirfFeind(this, m + Vector3.up * 1.2f + z * .6f, z, schaden * .6f, 12, Farbe, null, .28f, true); var ende = m; for (float s = 1; s <= Fern && G.Frei(m + z * s); s += .5f) ende = m + z * s; if ((ende - m).sqrMagnitude < 9) continue;
                    Spiel.I.Spaeter(.95f, () => { if (!Handelt) return; var heim = transform.position - ende; heim.y = 0; float l = heim.magnitude; if (l < 2) return; heim /= l; Wirkung.Zeichne(Zeichen.Warnbahn, ende + heim * l / 2, .26f, Farbe, .55f, Quaternion.LookRotation(heim).eulerAngles.y, 0, l / 2); Spiel.I.Spaeter(.55f, () => { if (Handelt) Geschoss.WirfFeind(this, ende + Vector3.up * 1.2f, heim, schaden * .6f, 15, Farbe, null, .28f, true); }); });
                }
            }); return true;
        }
    }
}
