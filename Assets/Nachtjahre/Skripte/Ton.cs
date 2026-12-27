using System.Collections.Generic;
using UnityEngine;

namespace Nachtjahre
{
    /// Klänge aus Vorrat, Musik mit Überblendung, eine Erzählerstimme.
    [Unity.Scripting.LifecycleManagement.AutoStaticsCleanup] public partial class Ton : MonoBehaviour
    {
        static Ton i; readonly List<AudioSource> quellen = new(); readonly Dictionary<string, (Bestand.Klang k, float zuletzt)> plan = new(); AudioSource a, b, stimme, umgebung; string ort; string stueck; int n; public static float LautMusik = .55f, LautKlang = .8f, LautStimme = 1;
        void Awake()
        {
            i = this; for (int k = 0; k < 28; k++) quellen.Add(Quelle(.75f)); a = Quelle(0); b = Quelle(0); a.loop = b.loop = true; stimme = Quelle(0); umgebung = Quelle(0); umgebung.loop = true; foreach (var k in Bestand.I.klaenge) plan[k.name] = (k, -1);
            LautMusik = PlayerPrefs.GetFloat("musik", .55f); LautKlang = PlayerPrefs.GetFloat("klang", .8f); LautStimme = PlayerPrefs.GetFloat("stimme", 1);
        }
        AudioSource Quelle(float raum) { var g = new GameObject("Quelle"); g.transform.SetParent(transform, false); var q = g.AddComponent<AudioSource>(); q.playOnAwake = false; q.spatialBlend = raum; q.minDistance = 9; q.maxDistance = 45; q.rolloffMode = AudioRolloffMode.Linear; q.dopplerLevel = 0; return q; }
        public static void Spiele(string name, Vector3 p, float laut = 1)
        { if (Funk.Fein) Netz.Neu(Post.Ton).S(name).V(p).F(laut).Lose(); using var _still = Funk.Still();
            if (!i || !i.plan.TryGetValue(name, out var e) || e.k.clips.Length == 0 || Time.unscaledTime - e.zuletzt < .045f) return; i.plan[name] = (e.k, Time.unscaledTime); AudioSource q = null; for (int k = 0; k < i.quellen.Count; k++) { var c = i.quellen[(i.n + k) % i.quellen.Count]; if (!c.isPlaying) { q = c; break; } } if (!q) return; i.n++;
            q.transform.position = p; q.clip = e.k.clips[Random.Range(0, e.k.clips.Length)]; q.pitch = Random.Range(.93f, 1.07f); q.volume = laut * e.k.laut * LautKlang; q.Play();
        }
        public static void Klick() { if (Camera.main) Spiele("Klick", Camera.main.transform.position + Camera.main.transform.forward * 3); }
        public static void Musik(string name) { if (!i || i.stueck == name) return; i.stueck = name; (i.a, i.b) = (i.b, i.a); if (i.plan.TryGetValue(name, out var e)) { i.a.clip = e.k.clips[0]; i.a.volume = 0; i.a.Play(); } }
        /// Dauerklang des Ortes: Brandung, Tropfen, Feuer
        public static void Umgebung(string name) { if (!i || i.ort == name) return; i.ort = name; if (name != null && i.plan.TryGetValue(name, out var e)) { i.umgebung.clip = e.k.clips[0]; i.umgebung.volume = 0; i.umgebung.Play(); } else i.umgebung.Stop(); }
        public static float Sprich(string name) { if (!i || !i.plan.TryGetValue(name, out var e)) return 0; i.stimme.clip = e.k.clips[0]; i.stimme.volume = LautStimme; i.stimme.Play(); return i.stimme.clip.length; }
        public static float Laenge(string name) => i && i.plan.TryGetValue(name, out var e) ? e.k.clips[0].length : 4;
        public static void Schweig() { if (i) i.stimme.Stop(); }
        void Update() { float dt = Time.unscaledDeltaTime * .6f, z = LautMusik * (stimme.isPlaying ? .45f : 1) * (plan.TryGetValue(stueck ?? "", out var e) ? e.k.laut : 1); a.volume = Mathf.MoveTowards(a.volume, z, dt); b.volume = Mathf.MoveTowards(b.volume, 0, dt); if (umgebung.isPlaying) umgebung.volume = Mathf.MoveTowards(umgebung.volume, .5f * LautKlang, dt); if (b.volume <= 0 && b.isPlaying) b.Stop(); }
    }
}
