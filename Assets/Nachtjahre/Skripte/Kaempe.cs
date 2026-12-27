using System;
using System.Collections.Generic;
using UnityEngine;

namespace Nachtjahre
{
    /// Wer auf der Seite der Helden steht: der eigene Held oder einer, der über das Netz mitspielt.
    [Unity.Scripting.LifecycleManagement.AutoStaticsCleanup] public abstract class Kaempe : Wesen
    {
        public static readonly List<Kaempe> Alle = new(); [NonSerialized] public Held held; [NonSerialized] public Figur figur; [NonSerialized] public Vector3 blick = Vector3.forward;
        public abstract bool Verborgen { get; } public abstract bool Lautlos { get; }
        protected virtual void OnEnable() => Alle.Add(this); protected virtual void OnDisable() => Alle.Remove(this);
        /// Wind: schiebt über den Rückstoß
        public abstract void Wehe(Vector3 v);
        /// Zieht oder schiebt sofort um ein Stück
        public virtual void Schub(Vector3 v) => transform.position = Spiel.I.hallen.gitter.Bewege(transform.position, v, radius);

        /// Der nächste Held, der noch steht. Liegen alle, der eigene.
        public static Kaempe Naechster(Vector3 p) { if (Alle.Count == 1) return Alle[0]; Kaempe n = null; float b = float.MaxValue; foreach (var k in Alle) { if (k.tot) continue; float d = (k.transform.position - p).sqrMagnitude; if (d < b) { b = d; n = k; } } return n ? n : Spiel.I.spieler; }
        public static bool Nah(Vector3 p, float r) { foreach (var k in Alle) { if (k.tot) continue; var z = k.transform.position - p; z.y = 0; if (z.sqrMagnitude < r * r) return true; } return false; }
        public static bool AlleTot { get { foreach (var k in Alle) if (!k.tot) return false; return true; } }
    }

    public partial class Gegner
    {
        static Kaempe dran; Kaempe gemeint; float gemeintT;
        /// Der Held, um den es gerade geht: in Jeder() und Fuer() der Reihe nach jeder, sonst der nächste.
        protected Kaempe Sp { get { if (dran) return dran; if (gemeint && !gemeint.tot && Time.time < gemeintT) return gemeint; gemeintT = Time.time + .5f; return gemeint = Kaempe.Naechster(transform.position); } }
        /// Prüft einen Treffer für jeden Helden, der steht. Innen meint Sp den, der gerade dran ist.
        protected static void Jeder(Action a) { for (int i = Kaempe.Alle.Count - 1; i >= 0; i--) if (i < Kaempe.Alle.Count && !Kaempe.Alle[i].tot) Fuer(Kaempe.Alle[i], a); }
        protected static void Fuer(Kaempe k, Action a) { var vor = dran; dran = k; try { a(); } finally { dran = vor; } }
    }
}
