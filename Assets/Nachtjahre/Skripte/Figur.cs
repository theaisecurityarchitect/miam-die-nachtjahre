using System;
using System.Collections.Generic;
using UnityEngine;

namespace Nachtjahre
{
    /// Körper einer Figur: Bewegungen nach Namen, Farbe des Hauses, Aufblitzen, Bogenhaltung.
    public class Figur : MonoBehaviour
    {
        public Animator animator; public string form; public bool stab, schild, bogen, arm, paar; public string[] namen; public float[] laengen; public GameObject waffe;
        /// Die Waffe schwebt neben der Figur (Schuldbuch), die Hände sind leer
        public bool Schwebt => waffe && waffe.transform.parent == transform;
        [NonSerialized] public float zielen; float zielIst, zielSagt; string jetzt; public string Jetzt => jetzt; Renderer[] rs; MaterialPropertyBlock mpb; float blitz, blitzIst = -1; Color tonung = Color.white; RenderTexture haus;
        static readonly int Grund = Shader.PropertyToID("_BaseColor");
        readonly List<Color> grund = new();

        void Awake()
        {
            mpb = new MaterialPropertyBlock(); Sammle();
            if (stab) animator.SetLayerWeight(1, 1); if (schild) animator.SetLayerWeight(2, .85f); if (paar && animator.layerCount > 3) animator.SetLayerWeight(3, 1); // die linke Hand bleibt um die zweite Klinge geschlossen, auch beim Zaubern
        }
        /// Teile neu einlesen, wenn sich die Kleidung geändert hat, damit Blitz, Tönung und Verstecken alle treffen
        public void Sammle()
        {
            rs = GetComponentsInChildren<Renderer>(); grund.Clear(); foreach (var r in rs) { grund.Add(r.sharedMaterial && r.sharedMaterial.HasProperty(Grund) ? r.sharedMaterial.GetColor(Grund) : Color.white); r.forceRenderingOff = !Zu_sehen; } blitzIst = -1;
        }
        /// Körper samt Kleidung und Waffe ausblenden, etwa solange eine Tiergestalt ihn ersetzt. Gilt auch für Teile, die inzwischen angelegt werden.
        public void Sichtbar(bool an) { Zu_sehen = an; if (rs != null) foreach (var r in rs) if (r) r.forceRenderingOff = !an; }
        [field: NonSerialized] public bool Zu_sehen { get; private set; } = true;
        public float Laenge(string n) { int k = Array.IndexOf(namen, n); return k < 0 ? 1 : laengen[k]; }
        /// Schleifen: nur wechseln, wenn nötig
        /// Woraus sie gemacht ist, damit Mitspieler dieselbe sehen
        [NonSerialized] public string Kammer; public string Vorlage => Kammer ?? name.Replace("(Clone)", ""); public Color Ton => tonung; [field: NonSerialized] public Color Haus { get; private set; } = Color.clear;
        [NonSerialized] public bool Schattenhaft, Schwarz; [NonSerialized] public Color Schein; [NonSerialized] public float Kraft;
        /// Unter dieser Nummer sehen die Mitspieler, was dieser Körper tut. Eigen = der eigene Held, 0 = niemand sieht zu.
        [NonSerialized] public ushort kennung; public const ushort Eigen = 65535; float gesagt; bool Zusehen => kennung != 0 && Netz.Zuhoerer; int Kenn => kennung == Eigen ? Netz.Nr + 1 : kennung;
        void Sage(Post a, string n, float zahl, float ueber) { int k = Array.IndexOf(namen, n); if (k >= 0) Netz.Neu(a).U(Kenn).B(k).F(zahl).F(ueber).Fest(); }
        public void Hoere(Post a, Puffer p) { int k = p.B(); float z = p.F(), u = p.F(); if (k >= namen.Length) return; if (a == Post.Lauf) Lauf(namen[k], z, u); else Tat(namen[k], z, u); }
        public void Lauf(string n, float tempo = 1, float ueber = .16f) { animator.speed = tempo; if (Zusehen && (jetzt != n || Netz.Takt && Mathf.Abs(tempo - gesagt) > .25f)) { gesagt = tempo; Sage(Post.Lauf, n, tempo, ueber); } if (!animator.isActiveAndEnabled) { jetzt = null; return; } if (jetzt == n) return; jetzt = n; animator.CrossFadeInFixedTime(n, ueber, 0); }
        /// Einmalige Handlung, auf eine gewünschte Dauer gestreckt
        public void Tat(string n, float dauer, float ueber = .06f) { if (Zusehen) Sage(Post.Tat, n, dauer, ueber); if (!animator.isActiveAndEnabled) { jetzt = null; return; } jetzt = n; animator.speed = Laenge(n) / Mathf.Max(.05f, dauer); animator.CrossFadeInFixedTime(n, ueber * animator.speed, 0, 0); }
        /// frei: der Körper braucht beide Arme. arm: der linke hält auch dann fest, was in ihm lehnt (Harfe)
        public void Arme(bool frei) { if (Zusehen) Netz.Neu(Post.Arme).U(Kenn).J(frei).Fest(); if (stab) animator.SetLayerWeight(1, frei ? 0 : 1); if (schild) animator.SetLayerWeight(2, frei && !arm ? 0 : .85f); }
        public void Blitz(float s = 1) => blitz = Mathf.Max(blitz, s);
        public void Tonung(Color c) { tonung = c; blitzIst = -1; }

        void LateUpdate()
        {
            if (kennung == Eigen && zielen != zielSagt && Netz.Zuhoerer) { zielSagt = zielen; Netz.Neu(Post.Zielen).U(Kenn).J(zielen > 0).Fest(); } zielIst = Mathf.MoveTowards(zielIst, zielen, Time.deltaTime * 9); blitz = Mathf.MoveTowards(blitz, 0, Time.deltaTime * 7);
            if (Mathf.Approximately(blitz, blitzIst)) return; blitzIst = blitz;
            for (int k = 0; k < rs.Length; k++) { if (!rs[k]) continue; rs[k].GetPropertyBlock(mpb); mpb.SetColor(Grund, grund[k] * tonung * (1 + blitz * 1.4f) + new Color(.34f, .20f, .13f) * blitz); rs[k].SetPropertyBlock(mpb); }
        }
        /// Bogen: linker Arm gestreckt nach vorn, rechte Hand zieht zur Wange
        void OnAnimatorIK(int ebene)
        {
            if (!bogen || ebene != 0 || zielIst <= 0) return; var t = transform; float g = t.localScale.y;
            var links = t.position + (t.forward * .62f + Vector3.up * 1.48f) * g; var rechts = t.position + (t.forward * Mathf.Lerp(.5f, .02f, zielIst) + t.right * .13f + Vector3.up * 1.50f) * g;
            animator.SetIKPositionWeight(AvatarIKGoal.LeftHand, zielIst); animator.SetIKPosition(AvatarIKGoal.LeftHand, links); animator.SetIKRotationWeight(AvatarIKGoal.LeftHand, zielIst * .9f); animator.SetIKRotation(AvatarIKGoal.LeftHand, Quaternion.LookRotation(t.forward, t.right * -1));
            animator.SetIKPositionWeight(AvatarIKGoal.RightHand, zielIst); animator.SetIKPosition(AvatarIKGoal.RightHand, rechts); animator.SetLookAtWeight(zielIst * .8f, .35f, .9f); animator.SetLookAtPosition(t.position + t.forward * 6 + Vector3.up * 1.4f);
        }

        // Stofffarbe jeder Form, wie sie in Kunst/blender/figuren.py gemalt ist (linear)
        static Color Stoff(string f, out float weite)
        {
            weite = .42f; switch (f)
            {
                case "Krieger": return new(.020f, .055f, .20f); case "Klinge": return new(.13f, .012f, .030f); case "Bogenschuetze": return new(.050f, .100f, .045f); case "Magier": return new(.020f, .020f, .085f);
                case "Priesterin": weite = .30f; return new(.60f, .52f, .36f); case "Heilerin": return new(.10f, .23f, .17f); case "Nachtelbkrieger": return new(.055f, .012f, .085f); case "Nachtelbpriesterin": return new(.10f, .010f, .035f);
                case "Nachtelbklinge": return new(.050f, .020f, .055f); case "Nachtelbschuetze": return new(.052f, .062f, .105f); case "Nachtelbweberin": return new(.085f, .018f, .150f); case "Nachtelbwache": return new(.028f, .032f, .046f); case "Versunkener": return new(.215f, .016f, .012f);
                case "Tuerklopfer": return new(.125f, .098f, .072f); case "Weisshaar": return new(.092f, .088f, .092f); case "Naglerin": return new(.070f, .105f, .135f); case "Dorffrau": return new(.205f, .078f, .045f); case "Dorfmann": return new(.150f, .140f, .058f);
            }
            return Color.clear;
        }
        /// Gedeckte Hausfarbe (linear) für den Stoff der Ausrüstung
        [field: NonSerialized] public Vector4 Haustuch { get; private set; } = new(.05f, .09f, .25f, 1);
        [field: NonSerialized] public bool Gefaerbt { get; private set; }
        /// Die gemalte Kleidung ist durch einzelne Teile ersetzt: ihre Hausfarbentextur wird nicht mehr gebraucht
        public void OhneKleidung() { if (haus) { if (RenderTexture.active == haus) RenderTexture.active = null; haus.Release(); Destroy(haus); haus = null; } }
        public void Hausfarbe(Color neu)
        { Haus = new Color(neu.r, neu.g, neu.b, 1);
            Haustuch = Gedeckt(neu); Gefaerbt = true; if (TryGetComponent<Garderobe>(out var ga)) { ga.Faerbe(); return; }
            var alt = Stoff(form, out float w); if (alt.a <= 0) return;
            foreach (var r in GetComponentsInChildren<Renderer>())
            {
                if (r.name != "Kleidung") continue; var m = r.material; var src = m.GetTexture("_BaseMap");
                if (!haus) { haus = new RenderTexture(src.width, src.height, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { useMipMap = true, autoGenerateMips = false, anisoLevel = 4 }; quelle = src; }
                var mal = new Material(Bestand.I.hausfarbe); mal.SetVector("_Alt", alt); mal.SetVector("_Neu", Gedeckt(neu)); mal.SetFloat("_Weite", w); Graphics.Blit(quelle, haus, mal); haus.GenerateMips(); Destroy(mal); m.SetTexture("_BaseMap", haus);
            }
        }
        Texture quelle;
        /// Stoffe leuchten nicht: Wappenfarbe auf Tuchhelligkeit bringen
        static Vector4 Gedeckt(Color c) { var l = c.linear; float m = l.maxColorComponent; float ziel = Mathf.Lerp(.10f, .36f, m); return new Vector4(l.r, l.g, l.b, 1) * (ziel / Mathf.Max(m, .01f)); }
        void OnDestroy() => OhneKleidung();
    }
}
