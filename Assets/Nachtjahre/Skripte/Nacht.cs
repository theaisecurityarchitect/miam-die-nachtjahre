using UnityEngine;

namespace Nachtjahre
{
    /// Eine Nachtstufe: wie schwer die Nacht ist und was sie dafür hergibt. Alle Zahlen sind Faktoren, Elite, Fund und Stufe kommen dazu.
    public class Nachtstufe
    {
        public string name, text; public float leben = 1, schaden = 1, takt = 1, nachsatz, elite, ep = 1, glut = 1, fund; public int marken = 1, stufe;
    }

    /// Die Schwierigkeit heißt hier Nacht. Drei Stufen stehen von Anfang an offen, die Lange Nacht nach dem Hof der Vierzehn, die zehn Sternlosen Nächte nacheinander in den Tiefen Hallen.
    public static class Nacht
    {
        public const int Normal = 1, Offen = 2, Lang = 3, Sternlos = 4, Hoechste = 13;
        static readonly string[] Roemisch = { "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X" };
        static readonly Nachtstufe[] alle = Baue();
        static Nachtstufe[] Baue()
        {
            var l = new Nachtstufe[Hoechste + 1];
            l[0] = new() { name = "Abendwacht", text = "Für alle, die vor allem die Geschichte erleben wollen.", leben = .70f, schaden = .55f, takt = .85f };
            l[1] = new() { name = "Nachtwache", text = "So ist Miam gedacht. Wer stehen bleibt, fällt.", nachsatz = .15f };
            l[2] = new() { name = "Mitternacht", text = "Endgegner setzen nach. Mehr Anführer, bessere Funde.", leben = 1.30f, schaden = 1.28f, takt = 1.12f, nachsatz = .45f, elite = .06f, ep = 1.25f, glut = 1.35f, fund = .35f, stufe = 1 };
            l[3] = new() { name = "Lange Nacht", text = "Die Nacht vor dem ersten Mond. Kaum jemand hat sie überlebt.", leben = 1.75f, schaden = 1.55f, takt = 1.20f, nachsatz = .65f, marken = 2, elite = .12f, ep = 1.6f, glut = 1.8f, fund = .8f, stufe = 2 };
            for (int i = 0; i < 10; i++) l[Sternlos + i] = new() { name = "Sternlose Nacht " + Roemisch[i], text = "Kein Stern, kein Mond. Jede tiefer als die davor.", leben = 2.2f * Mathf.Pow(1.24f, i), schaden = 1.8f * Mathf.Pow(1.12f, i), takt = 1.25f + .02f * i, nachsatz = .8f, marken = 3, elite = .16f + .02f * i, ep = 2 + .3f * i, glut = 2.2f + .4f * i, fund = 1.2f + .35f * i, stufe = 3 + i };
            return l;
        }
        public static Nachtstufe Von(int n) => alle[Mathf.Clamp(n, 0, Hoechste)];
        public static string Schluessel(int n) => n <= Offen ? "" : n == Lang ? "Öffnet sich nach dem Hof der Vierzehn, am Ende von Akt V." : n == Sternlos ? "Öffnet sich, wenn du in der Langen Nacht eine Herrin der Tiefen Hallen besiegst." : $"Öffnet sich nach einem Sieg in den Tiefen Hallen in der Stufe {Von(n - 1).name}.";
        /// Was die Stufe ändert, in einer Zeile
        public static string Zeile(int n)
        {
            var s = Von(n); string P(float f) => (f >= 1 ? "+" : "−") + Mathf.RoundToInt(Mathf.Abs(f - 1) * 100) + " %"; if (n == Normal) return "Die Stufe, nach der alles bemessen ist.";
            var t = $"Feinde: {P(s.leben)} Leben, {P(s.schaden)} Schaden"; return n < Normal ? t : t + $"\nLohn: {P(s.ep)} Erfahrung, {P(s.glut)} Glut, Fundglück +{Mathf.RoundToInt(s.fund * 100)} %, Beute {s.stufe} {(s.stufe == 1 ? "Stufe" : "Stufen")} höher";
        }
    }

    public partial class Held
    {
        /// Gewählte Nachtstufe und die höchste, die offen steht. Alte Spielstände stehen in der Nachtwache.
        public int nacht = Nacht.Normal, nachtFrei = Nacht.Offen;
        void NachladenNacht() { nachtFrei = Mathf.Clamp(nachtFrei, Nacht.Offen, Nacht.Hoechste); if (tiefste >= Daten.I.Ort("hallen").von) nachtFrei = Mathf.Max(nachtFrei, Nacht.Lang); nacht = Mathf.Clamp(nacht, 0, nachtFrei); }
        /// Nach einem Sieg über den Endgegner. Gibt die neu geöffnete Stufe zurück, sonst -1.
        public int OeffneNacht() { int neu = Gebiet.id is "hof" or "schlund" or "fron" or "nandemar" or "spiegel" or "ungwemar" ? Nacht.Lang : Gebiet.feinde == "hallen" ? Mathf.Max(Nacht.Lang, nacht >= Nacht.Lang ? nacht + 1 : 0) : 0; neu = Mathf.Min(neu, Nacht.Hoechste); if (neu <= nachtFrei) return -1; return nachtFrei = neu; }
    }

    public partial class Spiel
    {
        public Nachtstufe N => Nacht.Von(held?.nacht ?? Nacht.Normal);
        /// Gegenstandsstufe und Fundglück, mit der Nacht verrechnet
        public int Beutestufe => Gefahr + N.stufe; public float Fundglueck => spieler.w["fund"] + N.fund;
        /// Solange ein Endgegner lebt, bleibt die Nacht, wie sie ist. Wer gefallen ist, darf wechseln: Der Endgegner beginnt dann ohnehin von vorn.
        public bool NachtFest => mutterDa && !sieg && spieler && !Kaempe.AlleTot;
        public void SetzeNacht(int n)
        {
            if (held == null || NachtFest) return; n = Mathf.Clamp(n, 0, held.nachtFrei); if (n == held.nacht) return; var alt = N; held.nacht = n; var neu = N;
            foreach (var g in Gegner.Alle) if (!g.tot) g.Umrechnen(neu.leben / alt.leben, neu.schaden / alt.schaden); Sichern();
        }
        void NeueNacht() { int n = held.OeffneNacht(); if (n > 0) Spaeter(9, () => { ui.Titelkarte(Nacht.Von(n).name, "Eine schwerere Nacht steht dir offen"); Sichern(); }); }
    }
}
