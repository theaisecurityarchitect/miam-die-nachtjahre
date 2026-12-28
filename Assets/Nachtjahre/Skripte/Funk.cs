using System;
using System.Collections.Generic;
using UnityEngine;

namespace Nachtjahre
{
    /// Was zwischen den Mitspielern unterwegs sein kann. Alles unter Grenze geht nur an die Halle, die eröffnet hat, oder von ihr aus. Der Rest wird an alle weitergereicht.
    public enum Post : byte
    {
        Hallo, Willkommen, Bereit, Held, HeldWeg, Schluss,
        Wunde, Entgangen, Treffer, Schub, Bitte, Gegner, GegnerStand, GegnerTod, GegnerFrei, GegnerWeg, Zustand, Ereignis, Halle, Strom,
        Grenze, Stand, LeibStand, Lauf, Tat, Arme, Zielen, TierTat, Leib, LeibWeg,
        Funken, Glut, Rauch, Splitter, Zeichne, Band, Fuehre, Zickzack, Ende, Licht,
        Teile, Spritze, Ansatz, Wucht, Rest, Schlag, Schnitt, Saeule,
        Wirf, Wachse, Steige, Falle, Kreise, Glutbahn, NebelSteht, NebelGeht, NebelUm, Schrift, Geselle, TierLauf, TierKreis, TierSteht, Glutflug, Glutkreis, Ton,
        Geschoss, GeschossDreh, GeschossEnde, Feindwurf, Zone, ZoneOrt, ZoneEnde, Feindzone, Beschuss, Brand, Schattenflug, Vorbeiflug,
        Hinweis, Titelkarte, Lies, Zahl, Wackle, Schau
    }

    /// Worum ein Gast die Halle bittet
    public enum Wunsch : byte { Wecken, Schrein, Hinterhalt, Helfen, Weiter, Nachtwerk, Loch }
    public enum Anlass : byte { Besiegt, Mutter, Schrein, Endkampf, Bresche, Tiefer, Neubeginn, Aufgeholfen, Glutwerk, Nachtwerk, Szene }

    /// Ein Bild, das länger steht und über seine Nummer wiedergefunden wird. 0 = nur hier.
    public interface IFunk { ushort Funk { get; set; } }
    public class Funkbar : IFunk { public ushort Funk { get; set; } }

    /// Spiegelt, was ein Held oder die Halle zeigt, zu den Mitspielern. Gesendet wird immer die Ursache, das Bild entsteht bei jedem selbst.
    /// Der Kreis sagt, wessen Handlung gerade läuft. Ohne Kreis bleibt alles hier. Was innerhalb eines gesendeten Bildes entsteht, wird nicht noch einmal gesendet (Still).
    [Unity.Scripting.LifecycleManagement.AutoStaticsCleanup] public static partial class Funk
    {
        public enum Kreis : byte { Aus, Held, Welt }
        static Kreis kreis; static int tief; static float vorrat = Fass; const float Fass = 9000, Zufluss = 22000;
        public static Kreis Jetzt => tief > 0 ? Kreis.Aus : kreis;
        public static bool Dran => kreis != Kreis.Aus && tief == 0 && Netz.Zuhoerer && (kreis == Kreis.Held || !Netz.Gast);
        /// Was die Halle allen sagt oder zeigt: Hinweise, Titel, Beben
        public static bool Allen => kreis == Kreis.Welt && Dran;
        /// Kleine Bilder, auf die man bei dichtem Verkehr verzichten kann
        public static bool Fein { get { if (!Dran || vorrat <= 0) return false; vorrat -= 30; return true; } }
        public readonly struct Zurueck : IDisposable { readonly Kreis k; readonly int t; public Zurueck(Kreis k, int t) { this.k = k; this.t = t; } public void Dispose() { kreis = k; tief = t; } }
        public static Zurueck In(Kreis k) { var z = new Zurueck(kreis, tief); kreis = k; tief = 0; return z; }
        public static Zurueck Still() { var z = new Zurueck(kreis, tief); tief++; return z; }
        public static void Fuelle(float dt) => vorrat = Mathf.Min(Fass, vorrat + Zufluss * dt);
        public static bool FuerAlle(Post a) => a > Post.Grenze;

        /// Beginn oder Ende einer Runde. Die Feinde der Halle, die schon steht, behalten ihre Nummern.
        public static void Leere() { foreach (var o in new List<object>(fern.Values)) EndeFern(o); fern.Clear(); vorrat = Fass; }
        /// Neue Halle: Alles davor ist weg.
        public static void NeueHalle() { fern.Clear(); feinde.Clear(); Leib.NeueHalle(); }
        /// Alles, was ein Mitspieler hinterlassen hat, der gegangen ist
        public static void Vergiss(byte von) { foreach (var k in new List<int>(fern.Keys)) if (k >> 16 == von) { EndeFern(fern[k]); fern.Remove(k); } VergissLeiber(von); }

        // ------------------------------------------------------------ Nummern
        static ushort naechste, feindNr = 100; public static ushort Griff() { if (++naechste == 0) naechste = 1; return naechste; } public static ushort FeindNr() { if (feindNr < 100) feindNr = 100; return feindNr++; }
        static readonly Dictionary<int, object> fern = new(); public static readonly Dictionary<ushort, Gegner> feinde = new();
        static void Merke(byte von, ushort id, object o) { if (o == null) return; if (o is IFunk b) b.Funk = id; fern[von << 16 | id] = o; if (fern.Count > 600) Putze(); }
        static bool Finde<T>(byte von, ushort id, out T o) where T : class { o = fern.TryGetValue(von << 16 | id, out var x) && (x is not IFunk b || b.Funk == id) && !(x is UnityEngine.Object u && !u) ? x as T : null; return o != null; }
        static void Putze() { foreach (var k in new List<int>(fern.Keys)) { var x = fern[k]; if (x is IFunk b && b.Funk != (ushort)k || x is UnityEngine.Object u && !u) fern.Remove(k); } }
        static void EndeFern(object o) { using var _ = In(Kreis.Aus); if (o is Geschoss g) { if (g) g.Fort(); } else if (o is Zone z) { if (z) z.Fort(); } else if (o is Funkbar b) { Wirkung.EndeFern(b); } }

        /// Die Nummer dessen, zu dem dieser Knoten gehört. 0 = niemand, den die anderen kennen.
        public static ushort Nr(Component t) { if (!t) return 0; var w = t.GetComponentInParent<Wesen>(true); if (w) return Nr(w); return LeibNr(t.transform); }
        public static ushort Nr(Wesen w) => !w ? (ushort)0 : w is Spieler ? (ushort)(Netz.Nr + 1) : w is Mitspieler m ? (ushort)(m.wer.nr + 1) : w.nr;
        public static Wesen Wer(ushort id)
        {
            if (id == 0) return null; if (id <= Netz.Hoechstens) { byte n = (byte)(id - 1); return n == Netz.Nr ? Spiel.I.spieler : Netz.Runde.TryGetValue(n, out var m) ? m.leib : null; } return feinde.TryGetValue(id, out var g) && g ? g : null;
        }
        public static Transform Ort(ushort id) { var w = Wer(id); return w ? w.transform : LeibOrt(id); }
        public static Kaempe Kaempe(byte von) => Wer((ushort)(von + 1)) as Kaempe;
        /// Knoten als Nummer
        static Puffer T(this Puffer p, Transform t) => p.U(Nr(t));
        static Transform T(this Puffer p) => Ort(p.U());

        // ------------------------------------------------------------ Bilder mit Dauer
        public static void Ende(Funkbar o) { if (o.Funk != 0 && Netz.Zuhoerer) Netz.Neu(Post.Ende).U(o.Funk).Fest(); o.Funk = 0; }
    }
}
