using System.Linq;
using UnityEngine;

namespace Nachtjahre
{
    /// Kulisse für Titel und Heldenwahl: der Strand im Jahr 0, das gestrandete Schiff, das erste Feuer.
    public class Buehne : MonoBehaviour
    {
        Transform schar, einzeln; string gezeigt; Figur figur; bool gebaut, wahl; float weich; Vector3 ort; Quaternion dreh; float bild = 36; Light vorn; float drehung;
        void Baue()
        {
            if (gebaut) return; gebaut = true; var h = transform; void T(string n, float x, float z, float g = 0, float s = 1, float y = 0) => Bestand.Stelle(Bestand.I.Name("S_", n), new Vector3(x, y, z), g, h, s);
            for (int x = -9; x <= 9; x++) for (int z = -5; z <= 3; z++) T(new[] { "BodenA", "BodenB", "BodenC", "BodenB" }[(x * x * 3 + z * z * 7 + x + 40) % 4], x * 2, z * 2, (x + z & 3) * 90); var me = GameObject.CreatePrimitive(PrimitiveType.Plane); Destroy(me.GetComponent<Collider>()); me.name = "Meer"; me.transform.SetParent(h, false); me.transform.localPosition = new Vector3(0, -.45f, 40); me.transform.localScale = new Vector3(14, 1, 9); me.GetComponent<MeshRenderer>().sharedMaterial = Bestand.I.meer;
            var hi = GameObject.CreatePrimitive(PrimitiveType.Quad); Destroy(hi.GetComponent<Collider>()); hi.name = "Himmel"; hi.transform.SetParent(h, false); hi.transform.localPosition = new Vector3(0, 14, 56); hi.transform.localScale = new Vector3(110, 34, 1); hi.GetComponent<MeshRenderer>().sharedMaterial = Bestand.I.sterne;
            T("Siegelring", 1.2f, 6.4f, 0, 1); T("Glutschrein", 4.3f, 2.2f); Wirkung.Flamme(h, new Vector3(4.3f, 2.14f, 2.2f), .24f, new Color(.40f, .72f, 1f)); T("Feuerbecken", -4.2f, 2.0f); Wirkung.Flamme(h, new Vector3(-4.2f, .32f, 2.0f), 1.05f); Licht(new Vector3(-4.2f, 1.5f, 1.8f), new Color(1, .60f, .32f), 42, 12); foreach (var (x, z, g) in new[] { (-9.5f, 5.5f, 20f), (-12.5f, 3f, 80f), (11f, 6f, 140f), (13.5f, 2.5f, 200f) }) T("Pfeiler", x, z, g, 1.3f); T("PfeilerBruch", -7.4f, 3.6f, 33); T("Schutt", -6.4f, .6f, 60); T("Grab", 7.6f, 2.6f, 68); T("Kokon", 6.2f, .4f, 40); for (int i = 0; i < 16; i++) T("Gras", -9 + i * 1.27f, 2.6f + i * 37 % 11 * .3f, i * 70, .7f + i % 3 * .25f);
            var f = Licht(new Vector3(3.6f, 3.0f, 1.2f), new Color(.58f, .80f, 1f), 62, 15); f.shadows = LightShadows.Soft; vorn = Licht(new Vector3(-2.2f, 3.0f, -3.4f), new Color(1f, .80f, .60f), 32, 10); vorn.shadows = LightShadows.Soft; Licht(new Vector3(3.4f, 2.6f, -2.2f), new Color(.42f, .62f, 1f), 26, 9); Licht(new Vector3(1.4f, 5.5f, 3.2f), new Color(.55f, .76f, 1f), 46, 13);
            schar = new GameObject("Schar").transform; schar.SetParent(h, false); einzeln = new GameObject("Einzeln").transform; einzeln.SetParent(h, false);
            var kl = Daten.I.klassen.Where(k => k.frei).Take(6).ToArray(); var ha = new[] { "ondion", "narendur", "falmandil", "hisiel", "laurisse", "nolwen" }; float[] xs = { -.2f, 1.1f, 2.35f, -1.5f, 3.45f, -2.7f }, zs = { -.9f, -.35f, .35f, .0f, 1.1f, .85f };
            for (int i = 0; i < kl.Length; i++) { var g = Instantiate(Bestand.I.Figur(kl[i].figur), schar).GetComponent<Figur>(); g.transform.localPosition = new Vector3(xs[i], 0, zs[i]); g.transform.localRotation = Quaternion.Euler(0, 184 - xs[i] * 7, 0); g.Hausfarbe(Daten.Farbe(Daten.I.HausVon(ha[i]).farbe)); Kleider.Zeige(g, 3, Daten.Farbe(Daten.I.HausVon(ha[i]).farbe)); if (g.schild) g.Arme(true); g.Lauf("Stehen"); g.animator.Update(i * .37f); }
        }
        Light Licht(Vector3 p, Color c, float s, float w) { var g = new GameObject("Licht"); g.transform.SetParent(transform, false); g.transform.localPosition = p; var l = g.AddComponent<Light>(); l.type = LightType.Point; l.color = c; l.intensity = s; l.range = w; return l; }
        public void Titel() { gameObject.SetActive(true); Baue(); wahl = false; schar.gameObject.SetActive(true); einzeln.gameObject.SetActive(false); Stelle(true); }
        public void Wahl() { gameObject.SetActive(true); Baue(); wahl = true; schar.gameObject.SetActive(false); einzeln.gameObject.SetActive(true); }
        public void Zeige(KlasseD k, Haus h)
        {
            string s = $"{k?.id}/{h?.id}"; if (s == gezeigt) return; gezeigt = s; if (figur) DestroyImmediate(figur.gameObject); if (k == null) return; figur = Instantiate(Bestand.I.Figur(k.figur), einzeln).GetComponent<Figur>(); figur.transform.localRotation = Quaternion.Euler(0, 180, 0); if (h != null) figur.Hausfarbe(Daten.Farbe(h.farbe)); Kleider.Zeige(figur, 2, h != null ? Daten.Farbe(h.farbe) : Color.white); Haltung(); figur.Lauf("Stehen"); Wirkung.Glut(transform.position + Vector3.up, Daten.I.ElementFarbe(k.element), 24, .7f, .7f, .7f, 1.6f); Wirkung.Zeichne(Zeichen.Welle, transform.position + Vector3.up * .02f, 2.4f, Daten.I.ElementFarbe(k.element) * 2, .7f); drehung = 0;
        }
        /// Auf der Bühne steht jeder ruhig; der Schild hängt am Arm, sonst verdeckt er das Gesicht.
        void Haltung() { if (figur.schild) figur.Arme(true); }
        /// Ein gespeicherter Held, so gekleidet, wie er zuletzt vom Feld kam.
        public void Zeige(Held h)
        {
            string s = h == null ? "" : $"held {h.platz} {h.name}"; if (s == gezeigt) return; gezeigt = s; if (figur) DestroyImmediate(figur.gameObject); if (h == null) return;
            var k = h.Klasse; figur = Instantiate(Bestand.I.Figur(k.figur), einzeln).GetComponent<Figur>(); figur.transform.localRotation = Quaternion.Euler(0, 180, 0); figur.Hausfarbe(Daten.Farbe(h.Haus.farbe)); Kleider.Ziehe(figur, h); Haltung(); figur.Lauf("Stehen"); Wirkung.Glut(transform.position + Vector3.up, Daten.I.ElementFarbe(k.element), 18, .7f, .7f, .7f, 1.6f);
        }
        public void Drehe(float d) => drehung += d;
        void Stelle(bool sofort)
        {
            float t = Time.unscaledTime; var zo = wahl ? new Vector3(0, 1.42f, -4.7f) : new Vector3(-1.9f, 1.35f, -7.4f); zo += new Vector3(Mathf.Sin(t * .13f) * .10f, Mathf.Sin(t * .19f) * .04f, 0); var zd = Quaternion.LookRotation((wahl ? new Vector3(0, 1.0f, 0) : new Vector3(-1.55f, 1.3f, 0)) - zo); float k = sofort ? 1 : 1 - Mathf.Exp(-Time.unscaledDeltaTime * 3.5f); ort = Vector3.Lerp(ort, zo, k); dreh = Quaternion.Slerp(dreh, zd, k); bild = Mathf.Lerp(bild, wahl ? 34 : 40, k); var c = Spiel.I.kamera; c.transform.SetPositionAndRotation(transform.position + ort, transform.rotation * dreh); c.fieldOfView = bild;
        }
        void LateUpdate() { if (!gebaut) return; Stelle(false); if (figur) figur.transform.localRotation = Quaternion.Slerp(figur.transform.localRotation, Quaternion.Euler(0, 180 + Mathf.Sin(Time.unscaledTime * .4f) * 14 + drehung, 0), Time.unscaledDeltaTime * 8); }
    }
}
