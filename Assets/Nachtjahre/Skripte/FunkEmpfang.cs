using UnityEngine;

namespace Nachtjahre
{
    /// Was ankommt und was daraus wird. Läuft im Kreis Aus: Nichts davon wird noch einmal gesendet.
    public static partial class Funk
    {
        /// Bilder für lange dauernde Feindangriffe gehören der Halle, alles andere dem, der es gesendet hat.
        public static void Nimm(byte von, Post a, Puffer p)
        {
            switch (a)
            {
                // ---------------- Halle und Feinde
                case Post.Halle: if (Netz.Gast) Spiel.I.BetreteGast(p); break;
                case Post.Gegner: if (Netz.Gast) Gegner.Baue(p); break;
                case Post.GegnerStand: if (Netz.Gast) Gegner.Hoere(p); break;
                case Post.GegnerTod: if (Netz.Gast && Feind(p, out var g1)) g1.StirbFern(p); break;
                case Post.GegnerFrei: if (Netz.Gast && Feind(p, out var g2)) g2.FreiFern(); break;
                case Post.GegnerWeg: if (Netz.Gast && Feind(p, out var g3)) Object.Destroy(g3.gameObject); break;
                case Post.Ereignis: if (Netz.Gast) Spiel.I.Ereignis((Anlass)p.B(), p); break;
                case Post.Bitte: if (!Netz.Gast) Spiel.I.Bitte(von, (Wunsch)p.B(), p); else if ((Wunsch)p.B() == Wunsch.Helfen) Spiel.I.spieler.Aufgeholfen(); break;
                case Post.Treffer: if (!Netz.Gast && Feind(p, out var g4) && Kaempe(von) is { } k4) g4.Getroffen(k4, p); break;
                case Post.Zustand: if (!Netz.Gast && Feind(p, out var g5)) g5.Gestoert(p); break;
                case Post.Schub: if (Netz.Gast) Spiel.I.spieler.Geschoben(p.V(), p.V()); else if (Feind(p, out var g6)) g6.Geschoben(p); break;
                case Post.Wunde: { var w = Wer(p.U()); Spiel.I.spieler.Treffe(new Schlag { von = w, schaden = p.G(), element = p.S(), voll = p.J(), stoss = p.V(), zustand = p.F() }); break; }
                case Post.Entgangen: { var w = Wer(p.U()); using var _ = In(Kreis.Held); Spiel.I.spieler.Entgangen(w); break; }

                // ---------------- Körper
                case Post.Stand: if (Kaempe(von) is Mitspieler m && m) m.Hoere(p); break;
                case Post.Lauf: case Post.Tat: Gestalt(p.U())?.Hoere(a, p); break;
                case Post.Arme: Gestalt(p.U())?.Arme(p.J()); break;
                case Post.Zielen: { var f = Gestalt(p.U()); if (f) f.zielen = p.J() ? 1 : 0; break; }
                case Post.TierTat: { var g = Wer(p.U()) as Gegner; if (g && g.spinne) g.spinne.Hoere(p.B(), p.F()); break; }
                case Post.Leib: HoereLeib(von, p); break;
                case Post.LeibStand: HoereLeibStand(von, p); break;
                case Post.LeibWeg: LeibFort(von, p.U()); break;

                // ---------------- Bilder mit Nummer
                case Post.Zeichne: { ushort id = p.U(); var art = (Zeichen)p.B(); var o = p.V(); float r = p.F(); var c = p.C(); float dauer = p.F(), gier = p.F(), winkel = p.F(), lang = p.F(); ushort an = p.U(); bool halten = p.J(); var t = Ort(an); if (an != 0 && !t) break; var b = Wirkung.Zeichne(art, o, r, c, dauer, gier, winkel, lang, t, halten); if (id != 0) Merke(von, id, b); break; }
                case Post.Band: { ushort id = p.U(); var b = Wirkung.Band(p.V(), p.V(), p.F(), p.C(), p.F(), p.J()); if (id != 0) Merke(von, id, b); break; }
                case Post.Fuehre: { if (Finde<object>(von, p.U(), out var b)) Wirkung.FuehreFern(b, p.V(), p.V(), p.F()); break; }
                case Post.Ende: { ushort id = p.U(); if (Finde<object>(von, id, out var b)) EndeFern(b); fern.Remove(von << 16 | id); break; }
                case Post.Geschoss: { ushort id = p.U(); if (Kaempe(von) is { } k) Merke(von, id, Geschoss.Zeige(k, p)); break; }
                case Post.GeschossDreh: { if (Finde<Geschoss>(von, p.U(), out var g)) g.Drehe(p); break; }
                case Post.GeschossEnde: { ushort id = p.U(); if (Finde<Geschoss>(von, id, out var g)) g.Beende(p); fern.Remove(von << 16 | id); break; }
                case Post.Feindwurf: Geschoss.WirfFeind(Wer(p.U()), p.V(), p.V(), p.F(), p.F(), p.C(), p.S(), p.F(), p.J()); break;
                case Post.Zone: { ushort id = p.U(); if (Kaempe(von) is { } k) Merke(von, id, Zone.Zeige(k, p)); break; }
                case Post.ZoneOrt: { if (Finde<Zone>(von, p.U(), out var z)) z.Rueck(p.V()); break; }
                case Post.ZoneEnde: { ushort id = p.U(); if (Finde<Zone>(von, id, out var z)) z.Fort(); fern.Remove(von << 16 | id); break; }
                case Post.Feindzone: Zone.LegeFeind(p.V(), p.F(), p.F(), p.F(), p.C(), p.J()); break;

                // ---------------- Bilder ohne Nummer
                case Post.Funken: Wirkung.Funken(p.V(), p.C(), p.U(), p.F(), p.F(), p.V()); break;
                case Post.Glut: Wirkung.Glut(p.V(), p.C(), p.U(), p.F(), p.F(), p.F(), p.F()); break;
                case Post.Rauch: Wirkung.Rauch(p.V(), p.C(), p.U(), p.F(), p.F(), p.F()); break;
                case Post.Splitter: Wirkung.Splitter(p.V(), p.C(), p.U(), p.F()); break;
                case Post.Zickzack: Wirkung.Zickzack(p.V(), p.V(), p.F(), p.C(), p.F()); break;
                case Post.Licht: Wirkung.Licht(p.V(), p.C(), p.F(), p.F(), p.F()); break;
                case Post.Teile: Pracht.Teile(p.U(), p.V(), p.C(), p.U(), p.F(), p.F(), p.F(), p.V(), p.F()); break;
                case Post.Spritze: Pracht.Spritze((Pracht.Stoff)p.B(), p.V(), p.C(), p.F(), p.F(), p.V()); break;
                case Post.Ansatz: { var a0 = T(p); var a1 = (Pracht.Stoff)p.B(); var a2 = p.C(); var a3 = p.F(); var a4 = p.F(); if (a0) Pracht.Ansatz(a0, a1, a2, a3, a4); break; }
                case Post.Wucht: Pracht.Wucht(p.V(), p.F(), (Pracht.Stoff)p.B(), p.C(), p.J()); break;
                case Post.Rest: Pracht.Rest(p.V(), p.F(), (Pracht.Stoff)p.B(), p.C(), p.F()); break;
                case Post.Schlag: Pracht.Treffer(p.V(), (Pracht.Stoff)p.B(), p.C(), p.F(), p.V()); break;
                case Post.Schnitt: Pracht.Schnitt((Pracht.Stoff)p.B(), p.V(), p.F(), p.C(), p.F(), p.F(), p.F()); break;
                case Post.Saeule: Pracht.Saeule((Pracht.Stoff)p.B(), p.V(), p.F(), p.C(), p.F(), p.F(), p.F(), p.F()); break;
                case Post.Wirf: Koerper.Wirf(p.S(), p.V(), p.V(), p.C(), p.F(), p.F(), p.F(), p.F()); break;
                case Post.Wachse: Koerper.Wachse(p.S(), p.V(), p.C(), p.F(), p.F(), p.F()); break;
                case Post.Steige: Koerper.Steige(p.S(), p.V(), p.Q(), p.C(), p.F(), p.F(), p.F()); break;
                case Post.Falle: Koerper.Falle(p.S(), p.V(), p.V(), p.C(), p.F(), p.F(), p.F()); break;
                case Post.Kreise: { var a0 = p.S(); var a1 = T(p); var a2 = p.F(); var a3 = p.F(); var a4 = p.F(); var a5 = p.F(); var a6 = p.C(); var a7 = p.F(); var a8 = p.F(); if (a1) Koerper.Kreise(a0, a1, a2, a3, a4, a5, a6, a7, a8); break; }
                case Post.Glutbahn: Glutbahn.Lege(p.S(), p.V(), p.V(), p.F(), p.F(), p.C(), p.F(), p.F(), p.F()); break;
                case Post.NebelSteht: Nebelleute.Steht(p.V(), p.V(), p.F(), p.S(), p.F()); break;
                case Post.NebelGeht: Nebelleute.Geht(p.V(), p.V(), p.F()); break;
                case Post.NebelUm: { var a0 = T(p); var a1 = p.F(); var a2 = p.U(); var a3 = p.F(); var a4 = p.F(); if (a0) Nebelleute.Umringt(a0, a1, a2, a3, a4); break; }
                case Post.Schrift: Spieler.Schriftzug(p.V(), p.C(), p.F()); break;
                case Post.Geselle: Geselle.Kurz(p.V(), p.V(), p.F(), p.F(), p.C()); break;
                case Post.TierLauf: Tiergeist.Laufe(p.S(), p.V(), p.V(), p.F(), p.F(), p.C(), p.F()); break;
                case Post.TierKreis: Tiergeist.Kreise(p.S(), p.V(), p.F(), p.F(), p.F(), p.F(), p.F(), p.F(), p.C()); break;
                case Post.TierSteht: Tiergeist.Steht(p.S(), p.V(), p.V(), p.F(), p.F(), p.C(), p.J()); break;
                case Post.Glutflug: Glutdrache.Fliege(p.V(), p.V(), p.F(), p.F(), p.F(), p.C(), p.F(), p.F()); break;
                case Post.Glutkreis: { var a0 = T(p); var a1 = p.F(); var a2 = p.F(); var a3 = p.F(); var a4 = p.F(); var a5 = p.F(); var a6 = p.F(); var a7 = p.C(); if (a0) Glutdrache.Kreise(a0, a1, a2, a3, a4, a5, a6, a7); break; }
                case Post.Ton: Ton.Spiele(p.S(), p.V(), p.F()); break;
                case Post.Beschuss: Beschuss.Wurf(p.V(), p.F(), p.F(), p.F(), Wer(p.U()), p.J()); break;
                case Post.Schattenflug: Drache.Schattenflug(p.V(), p.V(), p.F(), p.F(), p.F()); break;
                case Post.Vorbeiflug: Drache.Vorbeiflug(p.V(), p.V(), p.F(), p.F(), p.F()); break;
                case Post.Brand: Brandstreifen.Lege(p.V(), p.V(), p.F(), p.F(), p.F(), p.F()); break;

                // ---------------- Was die Halle allen sagt
                case Post.Hinweis: Spiel.I.ui.Hinweis(p.S()); break;
                case Post.Titelkarte: Spiel.I.ui.Titelkarte(p.S(), p.S()); break;
                case Post.Lies: Spiel.I.ui.Lies(p.S(), p.S()); break;
                case Post.Zahl: Spiel.I.ui.Zahl(p.V(), p.S(), p.C(), p.J()); break;
                case Post.Wackle: Spiel.I.Wackle(p.F()); break;
                case Post.Schau: Spiel.I.Schau(p.V(), p.F()); break;
            }
        }
        static bool Feind(Puffer p, out Gegner g) => feinde.TryGetValue(p.U(), out g) && g;
        static Figur Gestalt(ushort id) => id >= Leib.Erste ? Leib.Gestalt(id) : Wer(id) switch { Gegner g => g.figur, Mitspieler m => m.figur, _ => null };
    }
}
