using UnityEngine;

namespace Nachtjahre
{
    /// Gleitet zwischen den Meldungen, die alle paar Zehntel ankommen.
    public struct Gleiter
    {
        Vector3 von, nach; float vonW, nachW, t, dauer, zuletzt; bool da;
        public void Neu(Vector3 ist, float istW, Vector3 p, float w)
        {
            float jetzt = Time.unscaledTime; dauer = Mathf.Clamp((jetzt - zuletzt) * 1.2f, .05f, .25f); zuletzt = jetzt; bool weit = !da || (p - ist).sqrMagnitude > 30; von = weit ? p : ist; vonW = weit ? w : istW; nach = p; nachW = w; t = 0; da = true;
        }
        public bool Takt(float dt, out Vector3 p, out float w) { if (!da) { p = default; w = 0; return false; } t = Mathf.Min(1.4f, t + dt / dauer); p = Vector3.LerpUnclamped(von, nach, t < 1 ? t : 1); w = Mathf.LerpAngle(vonW, nachW, Mathf.Min(1, t)); return true; }
    }

    /// Der Held eines anderen in dieser Halle. Er wird bei ihm gerechnet, hier steht sein Körper. Schläge auf ihn gehen an ihn zurück.
    public class Mitspieler : Kaempe
    {
        public Netz.Mitglied wer; Gleiter gleiter; bool fest, verborgen, lautlos; Wildtier tier; string tierArt = ""; Light licht; float hoch;
        public override bool Verborgen => verborgen; public override bool Lautlos => lautlos; public override bool Unverwundbar => fest;

        public void Richte(Netz.Mitglied m)
        {
            wer = m; held = m.held; radius = .42f; schwere = 3; leben = maxLeben = 1; transform.SetParent(Spiel.I.hallen.transform, false); var start = Spiel.I.spieler.transform.position; transform.position = Spiel.I.hallen.gitter.Schiebe(start + Quaternion.Euler(0, m.nr * 97, 0) * Vector3.forward * 1.6f, .4f);
            figur = Instantiate(Bestand.I.Figur(held.Klasse.figur), transform).GetComponent<Figur>(); figur.Hausfarbe(Daten.Farbe(held.Haus.farbe)); Kleider.Ziehe(figur, held); figur.Lauf("Stehen");
            var g = new GameObject("Schein"); g.transform.SetParent(transform, false); g.transform.localPosition = new Vector3(-.5f, 3.4f, -.6f); licht = g.AddComponent<Light>(); licht.type = LightType.Point; licht.color = new Color(1f, .82f, .62f); licht.range = 9; licht.intensity = 14; licht.shadows = LightShadows.None;
        }
        public void Kleide(Held h) { bool neu = held == null || h.klasse != held.klasse; held = h; if (neu) { if (figur) DestroyImmediate(figur.gameObject); figur = Instantiate(Bestand.I.Figur(h.Klasse.figur), transform).GetComponent<Figur>(); figur.Lauf("Stehen"); } figur.Hausfarbe(Daten.Farbe(h.Haus.farbe)); Kleider.Ziehe(figur, h); }

        // ------------------------------------------------------------ Stand, etwa zwanzigmal in der Sekunde
        public static void Sage(Spieler s)
        {
            var k = s.figur.transform; Netz.Neu(Post.Stand).V(s.transform.position).W(k.eulerAngles.y).W(Quaternion.LookRotation(s.blick).eulerAngles.y).F(k.localPosition.y).F(s.leben).F(s.maxLeben).F(s.schild)
                .B((s.tot ? 1 : 0) | (s.Unverwundbar ? 2 : 0) | (s.Verborgen ? 4 : 0) | (s.Lautlos ? 8 : 0) | (s.figur.Zu_sehen ? 16 : 0) | (s.TierFrisst ? 32 : 0)).S(s.TierArt).B(Mathf.RoundToInt(Spiel.I.Hitze)).Lose();
        }
        public float Schild { get; private set; } public float Hitze { get; private set; }
        public void Hoere(Puffer p)
        {
            var ort = p.V(); float w = p.W(); blick = Quaternion.Euler(0, p.W(), 0) * Vector3.forward; hoch = p.F(); leben = p.F(); maxLeben = Mathf.Max(1, p.F()); Schild = p.F(); int z = p.B(); var art = p.S() ?? ""; Hitze = p.B(); bool lag = tot; tot = (z & 1) != 0; fest = (z & 2) != 0; bool weg = (z & 4) != 0; lautlos = (z & 8) != 0;
            gleiter.Neu(transform.position, figur.transform.eulerAngles.y, ort, w); wer.liegt = tot; if (lag && !tot) figur.Arme(false);
            if (weg != verborgen) { verborgen = weg; figur.Tonung(weg ? new Color(.35f, .4f, .55f) : Color.white); }
            if (art != tierArt) { tierArt = art; if (tier) { Wildtier.Gib(tier); tier = null; } if (art != "") { tier = Wildtier.Baue(art, transform, 1); if (tier) tier.folgt = figur.transform; } } bool sehen = (z & 16) != 0; if (figur.Zu_sehen != sehen) figur.Sichtbar(sehen);
        }
        void Update()
        {
            float dt = Time.deltaTime; if (dt <= 0 || !figur) return; if (!gleiter.Takt(dt, out var p, out float w)) return; var f = figur.transform; var vor = transform.position; transform.position = p; f.rotation = Quaternion.Euler(0, w, 0); f.localPosition = new Vector3(0, Mathf.Lerp(f.localPosition.y, hoch, dt * 14), 0);
            licht.color = Color.Lerp(licht.color, Spiel.Klingenlicht, dt * 3); licht.intensity = Mathf.Lerp(licht.intensity, (verborgen ? 4 : 14) * Spiel.LichtFaktor, dt * 3); Vorwaerts = (p - vor).magnitude / dt;
        }
        public float Vorwaerts { get; private set; }

        // ------------------------------------------------------------ Was ihm geschieht, entscheidet sein eigenes Spiel
        public override float Treffe(Schlag s)
        {
            if (tot || Netz.Gast) return 0; if (fest) { Netz.Neu(Post.Entgangen).U(Funk.Nr(s.von)).Nur(wer.nr); return 0; }
            Netz.Neu(Post.Wunde).U(Funk.Nr(s.von)).G(s.schaden).S(s.element).J(s.voll).V(s.stoss).F(s.zustand).Nur(wer.nr); return s.schaden;
        }
        public override void Entgangen(Wesen von) { if (!Netz.Gast) Netz.Neu(Post.Entgangen).U(Funk.Nr(von)).Nur(wer.nr); }
        public override void Wehe(Vector3 v) { if (!Netz.Gast) Netz.Neu(Post.Schub).V(Vector3.zero).V(v).Nur(wer.nr); }
        Vector3 geschoben;
        public override void Schub(Vector3 v) => geschoben += v;
        void LateUpdate() { if (geschoben == Vector3.zero || !Netz.Takt) return; if (!Netz.Gast) Netz.Neu(Post.Schub).V(geschoben).V(Vector3.zero).Nur(wer.nr); geschoben = Vector3.zero; }
        protected override void Sterbe(Schlag s) { }
        void OnDestroy() { if (tier) Wildtier.Gib(tier); }
    }

    /// Was ein Held, der über das Netz spielt, vom eigenen Körper meldet und empfängt
    public partial class Spieler
    {
        /// Solange ein Menü offen ist, steht der Held in der gemeinsamen Halle da, aber die Welt wartet nicht.
        bool Gesperrt => Spiel.I.ui.Offen || Spiel.I.ui.EbenZu;
        public string TierArt => tier ? tier.Art : ""; public bool TierFrisst => false;
        public override float Treffe(Schlag s) { using var _ = Funk.In(Funk.Kreis.Held); return base.Treffe(s); }
        /// Ein Mitspieler hilft auf
        public void Aufgeholfen() { if (!tot) return; var p = transform.position; Aufstehen(p); leben = maxLeben * .4f; kraft = maxKraft * .4f; flaschen = 1; festT = 1.5f; Spiel.I.ui.Zeige("Halle"); Welle(p, 3, new Color(1f, .85f, .5f), "licht"); }
    }
}
