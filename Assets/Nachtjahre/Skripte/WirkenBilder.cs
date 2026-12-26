using UnityEngine;

namespace Nachtjahre
{
    /// Verteiler für die Bilder neuerer Formen. Jede Gruppe hat eine eigene Datei (WirkenSchmied …) und sagt mit wahr, dass sie das Bild übernommen hat.
    public partial class Spieler
    {
        bool BildHieb(Faehigkeit f, Vector3 r, Vector3 p, Vector3 vorn, float w, float gier) => SchmiedHieb(f, r, p, vorn, w, gier) || GlutHieb(f, r, p, vorn, w, gier) || SegelHieb(f, r, p, vorn, w, gier) || GrundHieb(f, r, p, vorn, w, gier);
        bool BildNova(Faehigkeit f, Vector3 p, float R) => SchmiedNova(f, p, R) || GlutNova(f, p, R) || SegelNova(f, p, R) || GrundNova(f, p, R);
        void BildSegen(Faehigkeit f, Vector3 p, float d, float weit) { if (!SchmiedSegen(f, p, d) && !SegelSegen(f, p, d) && !GrundSegen(f, p, d, weit)) GlutSegen(f, p, d, weit); }
        bool BildAura(Faehigkeit f, Vector3 p, float r) => GlutAura(f, p, r) || GrundAura(f, p, r);
        void BildRegen(Faehigkeit f, Vector3 m, float weit) { GlutRegen(f, m, weit); SegelRegen(f, m, weit); GrundRegen(f, m, weit); }
        /// Formen, deren Einschläge einer Bahn folgen, setzen den Ort selbst.
        static void BildOrt(Faehigkeit f, int nr, Vector3 m, float weit, ref Vector3 p) { GlutOrt(f, nr, m, weit, ref p); }
        bool BildFall(Faehigkeit f, Vector3 p, float R, float t) => SchmiedFall(f, p, t) || GlutFall(f, p, t) || SegelFall(f) || GrundFall(f, p, t);
        /// Einschlag mit eigenem Bild. Muss den Schaden selbst auslösen.
        bool BildEinschlag(Faehigkeit f, Vector3 p, float R) => SchmiedEinschlag(f, p, R) || GlutEinschlag(f, p, R) || SegelEinschlag(f, p, R) || GrundEinschlag(f, p, R);
        void BildSog(Faehigkeit f, Vector3 m, float R) { SchmiedSog(f, m, R); SegelSog(f, m, R); }
        void BildLinie(Faehigkeit f, Vector3 von, Vector3 r, float weit, float schnell) { SchmiedLinie(f, von, r); SegelLinie(f, von, r, weit, schnell); GrundLinie(f, von, r, weit, schnell); }
        bool BildStrecke(Faehigkeit f, Vector3 p, Vector3 r, Vector3 quer, float b, int nr) => SchmiedStrecke(f, p, r, quer, b, nr) || SegelStrecke(f, p, r, quer, b, nr) || GrundStrecke(f, p, r, quer, b, nr);
        bool BildGlied(Faehigkeit f, Vector3 von, Vector3 p, Gegner g, int nr) => SchmiedGlied(f, von, p, g) || GrundGlied(f, von, p, g, nr);
        static bool StrahlEigen(Faehigkeit f) => f.form is "blasebalg" or "glutstoss" or "boe";
        void BildStrahl(Faehigkeit f, Vector3 hand, float weit, float dt, bool takt) { SchmiedStrahl(f, hand, weit, dt, takt); GlutStrahl(f, hand, weit, dt, takt); SegelStrahl(f, hand, weit, dt, takt); }
        bool BildWirbel(Faehigkeit f, Vector3 p, float R, float dt, bool takt) => GlutWirbel(f, p, R, dt, takt) || SegelWirbel(f, p, R, dt, takt) || GrundWirbel(f, p, R, dt, takt);
        bool BildSprung(Faehigkeit f, Vector3 r, float dt) => GlutSprung(f, r, dt) || SegelSprung(f, r, dt);
        void BildLandung(Faehigkeit f, Vector3 p, Vector3 r, float R) { GlutLandebild(f, p, r, R); }
        bool BildFluch(Faehigkeit f, Vector3 p, float R) => GrundFluch(f, p, R);
        void BildZone(Faehigkeit f, Vector3 p, float r, float dauer) { SchmiedZone(f, p, r, dauer); GlutZone(f, p, r, dauer); SegelZone(f, p, r, dauer); GrundZone(f, p, r, dauer); }
        public bool BildFalle(Faehigkeit f, Vector3 p, float r) => SchmiedFalle(f, p, r);
        static float LinienTempo(string form) => form switch { "gussrinne" => 16, "brecher" => 17, "vollzeug" => 13, "glutader" => 19, "flussbett" => 15, _ => 24 };

        // ------------------------------------------------------------ Gemeinsames
        /// Ein Werkzeug schwingt im Bogen vor dem Helden vorbei.
        void Schwinge(string form, Vector3 r, float w, float t, float gross, Color c) { var a = Quaternion.Euler(0, -58, 0) * r; Koerper.Wirf(form, Brust + a * w * .4f, (Quaternion.Euler(0, 58, 0) * r - a) * w * .5f / t, c, gross, t, 0, 0); }
        static Quaternion Steht(Vector3 schau) { schau.y = 0; return Quaternion.LookRotation(schau.sqrMagnitude > .01f ? schau : Vector3.forward) * Quaternion.Euler(-90, 0, 0); }
        static Vector3 Rund(Vector3 p, int i, int von, float weit, float dreh = 0) => p + Quaternion.Euler(0, dreh + i * 360f / von, 0) * Vector3.forward * weit;
        /// Großes steht nie auf dem Helden: die nächste freie Stelle in gehörigem Abstand.
        public Vector3 Platzneben(Vector3 p, float abstand)
        {
            var h = transform.position; h.y = p.y = 0; if (Abst(p, h) >= abstand) return p; for (int k = 0; k < 8; k++) { var q = h + Quaternion.Euler(0, (k + 1) / 2 * 45 * (k % 2 == 0 ? 1 : -1), 0) * blick * abstand; if (G.Frei(q) && G.Sicht(h, q)) return q; } return h + blick * abstand;
        }
        /// Wer sich gerade nicht blicken lässt: hinter dem Helden, von der Kamera aus gesehen
        static Vector3 Hinten => Spiel.I.kamera ? Vector3.ProjectOnPlane(Spiel.I.kamera.transform.forward, Vector3.up).normalized : Vector3.forward;
    }
}
