using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Nachtjahre
{
    /// Entscheidungen: eine Tafel, die nur mit einer Antwort verschwindet. Wer sie wegdrückt, bekommt sie wieder.
    public partial class Oberflaeche
    {
        /// Eine Antwort. andeutung steht klein darunter und sagt, was ungefähr folgt. folge wird nach der Wahl gezeigt, bevor es weitergeht. Beides darf fehlen.
        public sealed class Antwort { public string text, andeutung, folge; public Antwort(string t, string a = null, string f = null) { text = t; andeutung = a; folge = f; } }
        sealed class Offene { public Funk.Kreis kreis; public string titel, text, sprecher, bild; public Antwort[] antworten; public Action<int> wahl; public int gewaehlt = -1; }
        Offene frage; IVisualElementScheduledItem waechter;
        public bool Fragt => frage != null;
        const string GestaltP = "M 18 94 C 18 72 30 64 40 60 M 82 94 C 82 72 70 64 60 60 M 28 42 C 26 12 74 12 72 42 C 72 58 62 68 50 72 C 38 68 28 58 28 42 Z M 37 44 C 38 28 62 28 63 44 C 63 55 57 61 50 64 C 43 61 37 55 37 44 Z M 50 72 L 50 94";

        public void Frage(string titel, string text, string[] antworten, Action<int> wahl) => Frage(titel, text, Array.ConvertAll(antworten, a => new Antwort(a)), wahl);
        /// bild: „haus:valunas“ zeigt das Wappen, sonst ein Pfad unter Resources/Symbole. Fehlt es, sucht die Tafel ein Haus im Namen und zeichnet sonst eine Gestalt.
        public void Frage(string titel, string text, Antwort[] antworten, Action<int> wahl, string sprecher = null, string bild = null)
        {
            if (Messlauf.An) { wahl(antworten.Length - 1); return; } // der Messlauf hat niemanden, der antwortet
            frage = new Offene { titel = titel, text = text, antworten = antworten, wahl = wahl, sprecher = sprecher, bild = bild, kreis = Funk.Jetzt }; StelleFrage();
            waechter ??= w.schedule.Execute(() => { if (frage == null) return; if (!Spiel.I || !Spiel.I.InHalle) frage = null; else if (!Offen) StelleFrage(); }).Every(80);
        }
        /// Die Wahl einer Klassenquest: Was sie dem Helden bringt, wird angedeutet, die Folge erzählt.
        public void Klassenwahl(string titel, string frageText, (string name, string folge, Wert[] werte)[] moeglichkeiten, Action<int> wahl, string sprecher = null, string bild = null) => Frage(titel, frageText, Array.ConvertAll(moeglichkeiten, m => new Antwort(m.name, m.werte is { Length: > 0 } ? string.Join(", ", Array.ConvertAll(m.werte, Wertzeile)) : null, m.folge)), wahl, sprecher, bild);

        static VisualElement Sprecherbild(Offene f)
        {
            string b = f.bild, wer = (f.sprecher ?? "") + " " + f.titel; var h = b != null && b.StartsWith("haus:") ? Daten.I.HausVon(b[5..]) : b == null ? Array.Find(Daten.I.haeuser, x => wer.Contains(x.name)) : null; if (h != null) return new Wappen(h); return Bild(b, GestaltP, new Color(.80f, .76f, .66f), "gestalt");
        }
        void StelleFrage()
        {
            var f = frage; Oeffne("Frage"); var t = E("tafel fragetafel", new Rahmen()); bool danach = f.gewaehlt >= 0; var a = danach ? f.antworten[f.gewaehlt] : null; var knoepfe = new List<Button>();
            t.Add(E("frageleib", E("sprecher", E("sprecherbild", new Schimmer(new Color(1f, .72f, .38f, .34f), "sprecherschein"), Sprecherbild(f)), string.IsNullOrEmpty(f.sprecher) ? null : L(f.sprecher, "sprechername")), E("frageworte", L(f.titel, "fragetitel"), new Trennblatt(), L(danach ? a.folge : f.text, "fragetext"))));
            var l = E("antworten"); t.Add(l); if (danach) { var b = Antwortknopf("Weiter", null, () => Antworte(f.gewaehlt)); b.AddToClassList("vorwahl"); knoepfe.Add(b); l.Add(b); }
            else for (int i = 0; i < f.antworten.Length; i++) { int n = i; var b = Antwortknopf(f.antworten[i].text, f.antworten[i].andeutung, () => { if (string.IsNullOrEmpty(f.antworten[n].folge)) Antworte(n); else { f.gewaehlt = n; StelleFrage(); } }); if (i == 0) b.AddToClassList("vorwahl"); knoepfe.Add(b); l.Add(b); }
            foreach (var b in knoepfe) b.SetEnabled(false); tafel.Add(t); Passe(t); t.RegisterCallback<GeometryChangedEvent>(_ => Passe(t)); t.schedule.Execute(() => { foreach (var b in knoepfe) b.SetEnabled(true); }).StartingIn(350); // der Druck, der die Tafel geöffnet hat, soll nicht schon antworten
        }
        static Button Antwortknopf(string text, string andeutung, Action tu) { var b = K("", tu, "antwort"); b.Add(E("antwortmarke")); b.Add(E("antworttext", L(text, "antwortsatz"), string.IsNullOrEmpty(andeutung) ? null : L(andeutung, "andeutung"))); Still(b); b.pickingMode = PickingMode.Position; return b; }
        /// Entscheidet sofort, auch ohne die Folge zu zeigen. Der Klick kommt von der Oberfläche und hat keinen Kreis, darum gilt der, in dem gefragt wurde: Sonst erfährt kein Gast, was daraus wird.
        public void Antworte(int n) { var f = frage; if (f == null) return; frage = null; if (offen == "Frage") Schliesse(); using var _ = Funk.In(f.kreis); f.wahl(Mathf.Clamp(n, 0, f.antworten.Length - 1)); }

        /// Wie Erzaehle. Fehlt die Aufnahme, bleibt der Text so lange stehen, wie man zum Lesen braucht.
        public void Lies(string ton, string text) { if (Funk.Allen) Netz.Neu(Post.Lies).S(ton).S(text).Fest(); Erzaehle(ton, text); if (spruchT < 3.9f) spruchT = Lesezeit(ton, text); }
        public static float Lesezeit(string ton, string text) => Mathf.Max(Ton.Laenge(ton), text.Length / 15f);
    }
}
