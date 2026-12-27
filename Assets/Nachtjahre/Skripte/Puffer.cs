using System;
using System.Text;
using UnityEngine;

namespace Nachtjahre
{
    /// Bytes schreiben und lesen, für die Post zwischen den Mitspielern. Orte auf 1/64 m, Farben und kleine Zahlen gekürzt.
    public class Puffer
    {
        public byte[] b = new byte[256]; public int n, p; public bool Leer => n == 0;
        public Puffer Neu() { n = p = 0; return this; }
        public void Liest(byte[] von, int ab, int lang) { b = von; p = ab; n = ab + lang; }
        void Platz(int k) { if (n + k > b.Length) Array.Resize(ref b, Mathf.Max(b.Length * 2, n + k)); }
        void Da(int k) { if (p + k > n) throw new IndexOutOfRangeException("Nachricht zu kurz"); }

        public Puffer B(int v) { Platz(1); b[n++] = (byte)v; return this; }
        public Puffer J(bool v) => B(v ? 1 : 0);
        public Puffer U(int v) { Platz(2); b[n++] = (byte)v; b[n++] = (byte)(v >> 8); return this; }
        public Puffer I(int v) { U(v); return U(v >> 16); }
        public Puffer F(float v) => U(Mathf.FloatToHalf(v));
        public Puffer G(float v) => I(BitConverter.SingleToInt32Bits(v));
        /// Ort in der Halle
        public Puffer V(Vector3 v) { U(Fest(v.x)); U(Fest(v.y)); return U(Fest(v.z)); }
        static int Fest(float f) => Mathf.Clamp(Mathf.RoundToInt(f * 64), short.MinValue, short.MaxValue);
        /// Drehung um die Hochachse
        public Puffer W(float grad) => B(Mathf.RoundToInt(Mathf.Repeat(grad, 360) * 256 / 360));
        public Puffer Q(Quaternion q) { if (q.w < 0) q = new Quaternion(-q.x, -q.y, -q.z, -q.w); U((short)(q.x * 32767)); U((short)(q.y * 32767)); return U((short)(q.z * 32767)); }
        /// Anteil von 0 bis 1
        public Puffer A(float v) => B(Mathf.CeilToInt(Mathf.Clamp01(v) * 255));
        /// Farbe, auch heller als eins
        public Puffer C(Color c) { B(Hell(c.r)); B(Hell(c.g)); B(Hell(c.b)); return A(c.a); }
        static int Hell(float f) => Mathf.RoundToInt(Mathf.Sqrt(Mathf.Clamp(f, 0, 16) / 16) * 255);
        public Puffer S(string s) { if (s == null) return U(0); int l = Encoding.UTF8.GetByteCount(s); U(l + 1); Platz(l); Encoding.UTF8.GetBytes(s, 0, s.Length, b, n); n += l; return this; }
        public Puffer Roh(byte[] von, int ab, int lang) { Platz(lang); Buffer.BlockCopy(von, ab, b, n, lang); n += lang; return this; }
        /// Länge: ein Byte, ab 255 drei
        public Puffer L(int l) => l < 255 ? B(l) : B(255).U(l);

        public byte B() { Da(1); return b[p++]; }
        public bool J() => B() != 0;
        public ushort U() { Da(2); int v = b[p] | b[p + 1] << 8; p += 2; return (ushort)v; }
        public int I() { int a = U(); return a | U() << 16; }
        public float F() => Mathf.HalfToFloat(U());
        public float G() => BitConverter.Int32BitsToSingle(I());
        public Vector3 V() { float x = (short)U() / 64f, y = (short)U() / 64f, z = (short)U() / 64f; return new Vector3(x, y, z); }
        public float W() => B() * 360f / 256;
        public Quaternion Q() { float x = (short)U() / 32767f, y = (short)U() / 32767f, z = (short)U() / 32767f; return new Quaternion(x, y, z, Mathf.Sqrt(Mathf.Max(0, 1 - x * x - y * y - z * z))); }
        public float A() => B() / 255f;
        public Color C() { float H() { float f = B() / 255f; return f * f * 16; } float r = H(), g = H(), bl = H(); return new Color(r, g, bl, A()); }
        public string S() { int l = U(); if (l-- == 0) return null; Da(l); var s = Encoding.UTF8.GetString(b, p, l); p += l; return s; }
        public int L() { int l = B(); return l < 255 ? l : U(); }
    }
}
