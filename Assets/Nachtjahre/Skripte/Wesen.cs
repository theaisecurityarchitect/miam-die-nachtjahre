using UnityEngine;

namespace Nachtjahre
{
    public struct Schlag { public float schaden; public string element; public bool voll; public Wesen von; public Vector3 stoss; public float zustand; public bool roh; }

    /// Alles, was Leben hat: Treffer, Zustände, Rückstoß.
    public abstract class Wesen : MonoBehaviour
    {
        public float leben, maxLeben, ruestung, radius = .45f, schwere = 1; public bool tot; protected Vector3 stoss; [System.NonSerialized] public ushort nr;
        [System.NonSerialized] public float brandT, brandS, frostT, fesselT, schockT, blendT, wankT, langsamT; float brandTakt;
        public virtual Vector3 Brust => transform.position + Vector3.up * 1.1f;
        public bool Handlungsunfaehig => wankT > 0; public float TempoFaktor => (frostT > 0 || langsamT > 0 ? .5f : 1) * (fesselT > 0 ? 0 : 1);
        public virtual bool Unverwundbar => false;

        /// Wird anderswo gerechnet, hier steht nur der Körper. Melde sagt dort Bescheid.
        public virtual bool Fern => false; protected virtual void Melde(float roh, Schlag s) { }
        public virtual float Treffe(Schlag s)
        {
            if (tot) return 0; if (Unverwundbar) { Entgangen(s.von); return 0; }
            float d = s.schaden; if (!s.roh) { d *= schockT > 0 ? 1.25f : 1; d *= 1 - ruestung / (ruestung + 90 + 12 * Spiel.I.Gefahr); d = Mathf.Max(1, d); }
            float roh = d; d = VorTreffer(d, s); if (Fern) Melde(roh, s); if (d <= 0) return 0; if (Fern) { leben = Mathf.Max(1, leben - d); if (s.element != null) Zustand(s.element, s.zustand, d); NachTreffer(d, s); return d; }
            leben -= d; stoss += s.stoss / schwere; if (s.element != null) Zustand(s.element, s.zustand, d); NachTreffer(d, s);
            if (leben <= 0 && !tot) { if (Rettung()) return d; tot = true; leben = 0; Stirb(s); }
            return d;
        }
        protected virtual void Stirb(Schlag s) => Sterbe(s);
        /// Zustand eines Elements setzen, ohne Schaden (d = Schaden, nach dem sich der Brand richtet)
        public void Zustand(string el, float stark, float d)
        {
            if (stark <= 0) return; float t = stark / Mathf.Sqrt(schwere);
            switch (el)
            {
                case "feuer": brandT = 3 * stark; brandS = Mathf.Max(brandS, d * .16f); break;
                case "eis": frostT = Mathf.Max(frostT, 2.5f * t); if (stark >= 1.5f) fesselT = Mathf.Max(fesselT, 1.4f * t); break;
                case "sturm": schockT = Mathf.Max(schockT, 3.5f * stark); break;
                case "licht": blendT = Mathf.Max(blendT, 2.2f * t); break;
                case "erde": if (stark >= 1) wankT = Mathf.Max(wankT, .7f * t); break;
                case "gewebe": fesselT = Mathf.Max(fesselT, .8f * t); break;
                case "dunkel": schockT = Mathf.Max(schockT, 1.5f * stark); break;
            }
        }
        protected void Zustaende(float dt)
        {
            frostT -= dt; fesselT -= dt; schockT -= dt; blendT -= dt; wankT -= dt; langsamT -= dt;
            if (brandT > 0 && Fern) { brandT -= dt; if (Random.value < dt * 4) Wirkung.Glut(Brust, new Color(1, .4f, .1f), 1, .3f, .5f, .4f); } else if (brandT > 0) { brandT -= dt; brandTakt -= dt; if (brandTakt <= 0) { brandTakt = .5f; Wirkung.Glut(Brust, new Color(1, .4f, .1f), 2, .3f, .5f, .4f); leben -= brandS * .5f; Brannte(brandS * .5f); if (leben <= 0 && !tot && !Rettung()) { tot = true; leben = 0; Stirb(new Schlag { element = "feuer", von = Spiel.I.spieler }); } } } else brandS = 0;
            if (frostT > 0 && Random.value < dt * 5) Wirkung.Funken(Brust, new Color(.6f, .9f, 1), 1, .8f, .06f);
        }
        /// Schiebt fort, ohne zu verletzen
        public void Wucht(Vector3 v) => stoss += v / schwere;
        protected Vector3 Rueckstoss(float dt) { var v = stoss * dt; stoss = Vector3.Lerp(stoss, Vector3.zero, dt * 8); return v; }
        protected virtual float VorTreffer(float d, Schlag s) => d;
        protected virtual void NachTreffer(float d, Schlag s) { }
        protected virtual void Brannte(float d) { }
        protected virtual bool Rettung() => false;
        /// Ein Schlag kam, während nichts treffen konnte
        public virtual void Entgangen(Wesen von) { }
        protected abstract void Sterbe(Schlag s);
    }
}
