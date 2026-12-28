using System.Collections.Generic;

namespace Nachtjahre
{
    /// Was der Held entschieden hat. Kennungen wie „sercandur_gnade“: vor dem Strich steht die Frage, dahinter die Antwort.
    /// trauernde_: verschont, ausgeliefert · brief_: gezeigt, verschwiegen · sercandur_: gnade, tot · sohn_: frieden, kampf · fackel_: valunas, uvanwe, laurisse · lomacil_: geredet oder gekaempft, dazu urteil_: gericht, gehen
    /// Akt VI: name_: gelassen, gebracht · knechte_: befreit, gelassen · liste_: verlesen, verbrannt · neunzehn_: oben, fuehrt, kampf · angebot_: namen, leben · mauer_: stein, spalt
    /// Akt VII: schuerer_: portal, gang · rat_: rede, still · flamme_: klein, aus · hand_: dazu, gelassen · stelle_: gezeigt, heim · seite_: gelesen, zerrissen (jeder für sein eigenes Haus)
    /// Akt IX: wissen_: gesagt, still · klopfen_: auf, zu · banner_: getragen, gewartet · gerettet_: 0 bis 12 · mantel_: gegeben, waffe
    public partial class Held
    {
        public List<string> taten = new(); public int elbenblut;
        public bool Tat(string k) => taten.Contains(k);
        public bool Entschieden(string frage) => taten.Exists(t => t.StartsWith(frage + "_", System.StringComparison.Ordinal));
        /// Jede Frage hat nur eine Antwort. Die letzte gilt.
        public void Merke(string k) { string frage = k[..(k.IndexOf('_') + 1)]; taten.RemoveAll(t => t.StartsWith(frage, System.StringComparison.Ordinal)); taten.Add(k); }
        /// Wie viel dein Wort vor Lómacil wiegt: jede Gnade, von der er gehört hat.
        public int Fuersprache => (Tat("trauernde_verschont") || Tat("sohn_frieden") ? 1 : 0) + (Tat("sercandur_gnade") ? 1 : 0) + (Tat("fackel_uvanwe") ? 1 : 0);
    }
}
