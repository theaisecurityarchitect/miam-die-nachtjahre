// Nachgebaute Reste von Unity und Spiel, gerade genug, um Ausruestung.cs und Maechte.cs ohne Editor laufen zu lassen.
using System;
using System.Collections.Generic;
using System.Linq;
using System.Text.Json;
using System.Text.Json.Serialization.Metadata;

namespace Unity.Scripting.LifecycleManagement { [AttributeUsage(AttributeTargets.Class)] public class AutoStaticsCleanupAttribute : Attribute { } [AttributeUsage(AttributeTargets.Class)] public class NoAutoStaticsCleanupAttribute : Attribute { } }
namespace UnityEngine
{
    public static class Mathf
    {
        public const float PI = MathF.PI, Rad2Deg = 57.29578f; public static float Clamp(float a, float b, float c) => a < b ? b : a > c ? c : a; public static int Clamp(int a, int b, int c) => a < b ? b : a > c ? c : a; public static float Clamp01(float a) => Clamp(a, 0, 1);
        public static float Min(float a, float b) => a < b ? a : b; public static int Min(int a, int b) => a < b ? a : b; public static float Max(float a, float b) => a > b ? a : b; public static int Max(int a, int b) => a > b ? a : b; public static float Abs(float a) => MathF.Abs(a); public static float Pow(float a, float b) => MathF.Pow(a, b); public static float Sqrt(float a) => MathF.Sqrt(a);
        public static float Round(float a) => MathF.Round(a); public static int RoundToInt(float a) => (int)MathF.Round(a); public static float Floor(float a) => MathF.Floor(a); public static float Lerp(float a, float b, float t) => a + (b - a) * Clamp01(t); public static float MoveTowards(float a, float b, float d) => Abs(b - a) <= d ? b : a + MathF.Sign(b - a) * d; public static float Sin(float a) => MathF.Sin(a); public static float Cos(float a) => MathF.Cos(a);
    }
    public static class Random { public static System.Random r = new(7); public static float value => (float)r.NextDouble(); public static int Range(int a, int b) => r.Next(a, b); public static float Range(float a, float b) => a + (b - a) * value; public static Vector3 insideUnitSphere => new(value - .5f, value - .5f, value - .5f); }
    public struct Color { public float r, g, b, a; public Color(float r, float g, float b, float a = 1) { this.r = r; this.g = g; this.b = b; this.a = a; } public static Color white => new(1, 1, 1); public static Color operator *(Color c, float f) => new(c.r * f, c.g * f, c.b * f, c.a * f); }
    public static class ColorUtility { public static bool TryParseHtmlString(string s, out Color c) { c = Color.white; if (s == null || s.Length < 7) return false; int v = Convert.ToInt32(s[1..7], 16); c = new((v >> 16) / 255f, (v >> 8 & 255) / 255f, (v & 255) / 255f); return true; } }
    public struct Vector3
    {
        public float x, y, z; public Vector3(float x, float y, float z) { this.x = x; this.y = y; this.z = z; } public float sqrMagnitude => x * x + y * y + z * z; public float magnitude => MathF.Sqrt(sqrMagnitude); public Vector3 normalized => magnitude > 1e-5f ? this * (1 / magnitude) : default; public static Vector3 up => new(0, 1, 0); public static Vector3 forward => new(0, 0, 1); public static Vector3 zero => default;
        public static Vector3 operator +(Vector3 a, Vector3 b) => new(a.x + b.x, a.y + b.y, a.z + b.z); public static Vector3 operator -(Vector3 a, Vector3 b) => new(a.x - b.x, a.y - b.y, a.z - b.z); public static Vector3 operator *(Vector3 a, float f) => new(a.x * f, a.y * f, a.z * f); public static Vector3 operator /(Vector3 a, float f) => a * (1 / f); public static Vector3 Lerp(Vector3 a, Vector3 b, float t) => a + (b - a) * t;
    }
    public struct Quaternion { public float g; public static Quaternion Euler(float a, float b, float c) => new() { g = b }; public static Vector3 operator *(Quaternion q, Vector3 v) { float w = q.g / Mathf.Rad2Deg, c = MathF.Cos(w), s = MathF.Sin(w); return new(v.x * c + v.z * s, v.y, v.z * c - v.x * s); } }
    public class Object { public bool weg; public static implicit operator bool(Object o) => o is { weg: false }; }
    public class Transform : Object { public Vector3 position; }
    public class Component : Object { public Transform transform = new(); }
    public class MonoBehaviour : Component { }
    public class TextAsset : Object { public string text; }
    public static class Resources { public static T Load<T>(string p) where T : Object => (T)(object)new TextAsset { text = System.IO.File.ReadAllText("Assets/Nachtjahre/Resources/" + p + ".json") }; }
    public static class Application { public static string persistentDataPath => System.IO.Path.GetTempPath(); public static bool isEditor => true; }
    public static class Debug { public static void LogWarning(object o) => Console.WriteLine("WARNUNG " + o); }
    public static class Time { public static float time; }
    public static class JsonUtility
    {
        static readonly JsonSerializerOptions o = new() { IncludeFields = true, TypeInfoResolver = new DefaultJsonTypeInfoResolver { Modifiers = { t => { for (int i = t.Properties.Count - 1; i >= 0; i--) if (t.Properties[i].AttributeProvider is not System.Reflection.FieldInfo) t.Properties.RemoveAt(i); } } } };
        public static T FromJson<T>(string s) => JsonSerializer.Deserialize<T>(s, o); public static string ToJson(object x, bool schoen = false) => JsonSerializer.Serialize(x, x.GetType(), o);
    }
}
namespace Nachtjahre
{
    using UnityEngine;
    public enum Zeichen { Schein, Welle, Hieb, Warnkreis, Netz, Strahl, Warnbahn, Siegel }
    public static class Messlauf { public static bool An; }
    public static class Wirkung { public static void Funken(Vector3 p, Color f, int n, float t = 6, float g = .09f, Vector3 r = default) { } public static void Glut(Vector3 p, Color f, int n, float w = .5f, float g = .7f, float d = .5f, float s = 1) { } public static void Rauch(Vector3 p, Color f, int n, float w = .6f, float g = 1.4f, float d = 1.4f) { } public static void Splitter(Vector3 p, Color f, int n, float t = 5) { } public static object Zeichne(Zeichen a, Vector3 p, float r, Color f, float d, float g = 0, float w = 100, float l = 0, Transform an = null, bool h = false) => null; public static void Licht(Vector3 p, Color f, float s, float w, float d) { } }
    public static class Ton { public static void Spiele(string n, Vector3 p, float l = 1) { } }
    public class Oberflaeche { public void Zahl(Vector3 p, string t, Color c, bool g) { } public void Hinweis(string t) { } }
    public class Gitter { public bool Sicht(Vector3 a, Vector3 b) => true; }
    public class Hallen : Object { public Gitter gitter = new(); }
    public class Spiel : Object
    {
        public static Spiel I = new(); public Held held; public Spieler spieler; public Hallen hallen = new(); public Oberflaeche ui = new(); public int Gefahr = 10; public bool ImKampf = true;
        public List<(float t, Action a)> spaeter = new(); public List<(float t, Action<float> a)> jeden = new(); public int warteschlange; public void Spaeter(float t, Action a) { spaeter.Add((Time.time + t, a)); warteschlange++; } public void Jeden(float t, Action<float> a) => jeden.Add((Time.time + t, a)); public void Wackle(float f) { }
        public void Schritt(float dt) { Time.time += dt; for (int i = 0; i < spaeter.Count; i++) if (spaeter[i].t <= Time.time) { var a = spaeter[i].a; spaeter.RemoveAt(i--); a(); } for (int i = jeden.Count - 1; i >= 0; i--) { jeden[i].a(dt); if (jeden[i].t <= Time.time) jeden.RemoveAt(i); } }
    }
    public class Gegner : Wesen
    {
        public static List<Gegner> Alle = new(); public GegnerD d = new() { element = "erde" }; public bool wach = true, friedlich, anfuehrer; public static double schaden; public static int treffe; public override Vector3 Brust => transform.position;
        public static IEnumerable<Gegner> In(Vector3 p, float r) => Alle.Where(g => !g.tot && (g.transform.position - p).magnitude < r + g.radius).ToArray(); public void Schiebe(Vector3 v) => transform.position += v; public void Zeit(float dt) => Zustaende(dt);
        protected override void NachTreffer(float d, Schlag s) { schaden += Mathf.Min(d, leben + d); treffe++; } protected override void Brannte(float d) => schaden += d; protected override void Sterbe(Schlag s) { Spiel.I.spieler.Besiegt(this); }
    }
    public class Endgegner : Gegner { }
    public static class Geschoss { public static int zahl; public static void Wirf(Spieler von, Vector3 p, Vector3 r, Faehigkeit f, Color c, bool sucht) { zahl++; int n = 0; foreach (var g in Gegner.In(p, f.reichweite)) { if (!sucht) { var d = (g.transform.position - p).normalized; if (d.x * r.x + d.z * r.z < .95f) continue; } von.Triff(g, f, 1, r, .6f); if (++n > f.durch) break; } } }
    /// Der Held mit denselben Aufrufstellen wie in Spieler.cs
    public class Spieler : Wesen
    {
        public Held held; public Werte w; public float kraft, maxKraft, waage, schild, schildT, ausweichT; public int flaschen = 3; public readonly float[] abkling = new float[5]; public Vector3 blick = Vector3.forward; public double erlitten; public bool Verdunkelt => waage < -60; public bool ImGleichgewicht => Mathf.Abs(waage) <= 22 + w["schwelle"]; public float Grundschaden => 11 + 2.7f * (held.stufe - 1);
        public void Neu(bool voll) { w = held.Rechne(); maxLeben = w["leben"]; maxKraft = w["kraft"]; ruestung = w["ruestung"]; if (voll) { leben = maxLeben; kraft = maxKraft; } }
        public static void Welle(Vector3 p, float r, Color c, string el) { } public void Heile(float m, bool leise = false) { if (!tot) leben = Mathf.Min(maxLeben, leben + m * (1 + w["heilung"])); }
        public void Triff(Gegner g, Faehigkeit f, float mal, Vector3 stoss, float zustand)
        {
            if (g.tot) return; bool voll = Random.value < w["krit"] + (Verdunkelt ? .25f : 0); float d = Grundschaden * f.schaden * mal * (1 + w["schaden"] + w[f.element]); if (waage > 60) d *= 1.3f; if (voll) d *= 1 + w["kritSchaden"]; d *= Maechte.Vor(this, f, g, voll); float ist = g.Treffe(new Schlag { schaden = d, element = f.element, voll = voll, von = this, stoss = stoss, zustand = zustand }); if (ist <= 0) return; Maechte.Nach(this, f, g, ist, voll); if (w["raub"] > 0) Heile(w["raub"] * (f.taste == 0 ? 1 : .5f), true);
        }
        public void Besiegt(Gegner g) => Maechte.Besiegt(this, g); protected override float VorTreffer(float d, Schlag s) { if (schild > 0 && schildT > 0) { float a = Mathf.Min(schild, d); schild -= a; d -= a; } return d; }
        protected override void NachTreffer(float d, Schlag s) { float vor = leben; Maechte.Getroffen(this, d, s.von); erlitten += d - Mathf.Max(0, leben - vor); } protected override void Sterbe(Schlag s) { } public void Zeit(float dt) { Zustaende(dt); schildT -= dt; ausweichT -= dt; for (int i = 0; i < 5; i++) abkling[i] = Mathf.Max(0, abkling[i] - dt * (1 + w["abkling"])); leben = Mathf.Min(maxLeben, leben + w["regen"] * dt); kraft = Mathf.Min(maxKraft, kraft + w["kraftRegen"] * dt); Maechte.Takt(this, dt); }
    }
}
