using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Nachtjahre
{
    /// Akt IX, die Nachtjahre: Überleitung, Begegnungen und ihre Folgen. Was sich im Ort verändert, rechnet Nachtwerk.cs, wie es aussieht, steht dort beim Licht.
    public partial class Spiel
    {
        bool Akt9 => Nachtwerk.Ort(Ge.id);
        static readonly (string ton, string text) Nachtkrone = ("Stimme Zeit10", "Die Königin ist tot, und ihr Sohn trägt die Krone, ohne dass ihn jemand gefragt hat. Am Tag bestellen wir die Felder. Am Abend nageln wir die Türen zu. Viele beten noch zu den Drachen. Immer mehr fragen sie etwas.");
        void Nachtluft(float dt, Vector3 p) { if (hallen.nacht) hallen.nacht.Takt(dt, p); }

        // ------------------------------------------------------------ Begegnungen in Nandemar
        void Nachtlicht(Schrein s, int flammen)
        {
            if (hallen.nacht is NachtSpiegel q) { if (q.Halter) Banner(s, q); return; }
            if (hallen.nacht is NachtUngwemar) { Stadtlicht(s, flammen); return; } if (hallen.nacht is not NachtNandemar w) return; if (flammen == 1 && !held.Entschieden("wissen") && w.Einmal("wissen")) Wissen(s, w); else if (flammen == 2 && !held.Entschieden("klopfen") && w.Einmal("klopfen")) Klopfen(s);
        }
        void Wissen(Schrein s, NachtNandemar w) => Rufe("Naglerin", "Stehen", s, "Jemand nagelt eine Tür zu", "Mit der Frau an der Tür sprechen", "Wissen sie es?",
            "Sie hat drei Nägel zwischen den Lippen und schlägt den vierten ein. „Gut, dass ihr Feuer macht“, sagt sie. „Letztes Jahr kam keiner.“ Sie weiß nicht, dass die Tore mit Absicht offen stehen. Sie weiß nicht, dass das Dorf der Köder ist.",
            new[] { "Es ihr sagen", "Schweigen" }, (b, n) =>
            {
                if (n == 0) { held.Merke("wissen_gesagt"); ui.Lies("Stimme Wissen1", "Sie nimmt die Nägel aus dem Mund, einen nach dem anderen. „Dann hole ich die anderen“, sagt sie. Kurz darauf tragen vier Leute Holz durch die Höfe. Keiner von ihnen sieht dich an."); w.Rufe_leute(); }
                else { held.Merke("wissen_still"); ui.Lies("Stimme Wissen2", "Sie bedankt sich, dass du da bist. Dann geht sie hinein. Du hörst, wie sie von innen weiternagelt."); Ep(60 * (1 + .17f * (Gefahr - 1))); }
                b.Geh(-spieler.blick);
            });
        void Klopfen(Schrein s)
        {
            Spaeter(1.6f, () => { if (s) Ton.Spiele("Klopfen", Neben(s)); }); Rufe("Weisshaar", "StehenMuede", s, "Es klopft", "Zur Tür gehen", "Es klopft",
                "Draußen steht jemand mit weißem Haar. Er nennt den Namen eines Hauses und sagt, seine Mutter habe dort gewohnt, bevor man sie holte. Er bittet um Einlass, nur bis es hell wird. Seine Hände sind leer. So fangen alle Geschichten an, vor denen man die Kinder hier warnt.",
                new[] { "Aufmachen", "Die Tür zulassen" }, (b, n) =>
                {
                    if (n == 0) { held.Merke("klopfen_auf"); ui.Lies("Stimme Klopfen1", "Er setzt sich ans Feuer, obwohl es ihm wehtut. Er hat die Wahrheit gesagt. „Sie klopfen anders als ich“, sagt er. „Zu langsam. Hör darauf.“"); b.Bleibe(s.transform.position); }
                    else { held.Merke("klopfen_zu"); ui.Lies("Stimme Klopfen2", "Du sagst nichts. Er wartet eine Weile. Dann sagt er, dass er es verstehen kann, und geht. Er hat die Wahrheit gesagt. Das erfährst du erst am Morgen."); b.Geh(-spieler.blick); }
                });
        }

        // ------------------------------------------------------------ Die Halle der Spiegel
        static readonly (string ton, string text) Verrat = ("Stimme Zeit11", "Woher wussten sie, wo die Drachen schlafen? Eine Gefangene sagt es, bevor sie stirbt: Der Sturm spricht mit dem Netz. Einer der Drachen hat die eigenen verraten. Sie halten ihn fest. Töten dürfen sie ihn nicht.");
        /// Die Schattenweberin erlebt die ersten acht Akte als das, was sie in der Haft liest.
        static readonly (string ton, string text) Haftchronik = ("Stimme Haft", "Man hat dir oben ein Zimmer gegeben, ein Bett und eine Chronik. Lies, hat Morniel gesagt. Du sollst wissen, wen man dich hassen gelehrt hat.");
        /// Einer hält das Banner und will nicht ohne die anderen gehen.
        void Banner(Schrein s, NachtSpiegel w) => Spaeter(3.4f, () =>
        {
            if (!s || !w || !w.Halter) return; var u = w.Halter; var p = u.transform.position; var gestalt = u.Gestalt; w.NimmHalter(); var stange = Bestand.Stelle(hallen.Stueckname(gestalt == "HeerSornion" ? "BannerSornion" : "BannerNarendur"), p + new Vector3(.55f, 0, .25f), 0, hallen.transform); Leib.An(stange); Begegnung b = null; void Kommt() { if (!w || !b) return; var o = b.transform.position; Destroy(b.gameObject); w.Folgt(o, gestalt); }
            ui.Hinweis("Einer lässt das Banner nicht los"); b = Begegnung.Stelle(gestalt, "Stehen", p, "Mit dem Bannerträger sprechen", "Das Banner",
                "Er hält die Stange mit beiden Händen, und das Wasser steht ihm bis an die Knöchel. „Ich gehe nicht ohne die anderen“, sagt er. Du siehst dich um. Die anderen liegen da, seit Stunden schon. Er weiß es. Er will nur nicht der sein, der es zuerst sagt.",
                new[] { "Das Banner mitnehmen", "Bei ihm bleiben, bis er loslässt" }, n =>
                {
                    if (n == 0) { held.Merke("banner_getragen"); ui.Lies("Stimme Banner3", "Du nimmst ihm die Stange ab, und er lässt sie los, weil er mit den Augen am Tuch hängt. Es ist schwerer, als es aussieht. Er geht hinter ihm her, und damit auch hinter dir."); if (stange) Destroy(stange); w.Trage(); Spaeter(.6f, Kommt); return; }
                    held.Merke("banner_gewartet"); ui.Lies("Stimme Banner4", "Du stellst dich neben ihn und sagst nichts. Eine Weile hört man nur Wasser. Dann hört man etwas anderes."); var h = hallen; Spaeter(3.2f, () => { if (hallen == h && !Kaempe.AlleTot) Hinterhalt(p); });
                    Spaeter(17, () => { if (hallen != h || !b) return; ui.Lies("Stimme Banner5", "Er hat dir die ganze Zeit zugesehen. „Ihr hättet gehen können“, sagt er. Dann nimmt er die Hände von der Stange, erst die eine, dann die andere. Das Banner fällt nicht um."); Kommt(); });
                });
        });
        /// Hinunter ist ein Heer gegangen. Was heraufkommt, hat der Held gezählt.
        (string gross, string klein, string ton, string text) Spiegelende()
        {
            int n = NachtSpiegel.I ? NachtSpiegel.I.Gerettet : 0; string wer = n switch { 0 => "Hinunter ist ein Heer gegangen. Hinauf gehst du.", 1 => "Einer geht mit dir hinauf. Hinunter ist ein Heer gegangen.", _ => $"{NachtSpiegel.Zahl[Mathf.Min(n, 12)]} gehen mit dir hinauf. Hinunter ist ein Heer gegangen." }; return (Gebiet.W(Ge.sieg, 0), wer, Ge.stimmeSieg[0], Ge.textSieg[0]);
        }

        // ------------------------------------------------------------ Der Morgen
        void Nachtmorgen(Vector3 p, float warte)
        {
            if (Ge.id == "ungwemar") { Rat3065(p, warte); return; } if (Ge.id != "nandemar") return; var l = new List<(string ton, string text)>(); if (held.Tat("wissen_still")) l.Add(("Stimme Morgen1", "Die Frau von gestern Abend zieht die Nägel aus der Tür. Sie sieht den Ring an, dann die offenen Tore, dann dich. Sie sagt nichts. Sie weiß es."));
            if (held.Tat("klopfen_zu")) l.Add(("Stimme Morgen2", "Vor der Tür liegt ein kleines Paket mit Brot. Es war für drinnen.")); foreach (var (ton, text) in l) { Spaeter(warte, () => ui.Lies(ton, text)); warte += Oberflaeche.Lesezeit(ton, text) + 1.2f; } if (held.Tat("klopfen_zu")) Spaeter(3, () => Fund.Wirf(Beute.Wuerfle(Beutestufe + 1, 2 + Fundglueck, 2), p));
        }

        // ------------------------------------------------------------ Lómacil
        /// Er steht auf der Mauer, mit dem Blutbanner, und sagt nichts. Hat der Held einmal mit ihm geredet, senkt er es kurz.
        public void LomacilAufDerMauer(Vector3 m, bool senkt)
        {
            var seite = hallen.ringSeite; var quer = new Vector3(seite.z, 0, -seite.x) * 6.6f; /* neben dem Bogen, der höher ist als die Mauer */ var o = new GameObject("Lómacil auf der Mauer"); o.transform.SetParent(hallen.transform, false); o.transform.SetPositionAndRotation(m + seite * 14.2f + quer + Vector3.up * Mauerhoehe, Quaternion.LookRotation(-seite)); var f = Kleiderkammer.Zieh("Lomacil", o.transform); if (f.waffe) f.waffe.SetActive(false); foreach (var x in f.GetComponentsInChildren<Transform>()) if (x.name == "schild") x.gameObject.SetActive(false); f.Lauf("Stehen");
            var stange = new GameObject("Banner").transform; stange.SetParent(o.transform, false); stange.localPosition = new Vector3(.55f, 0, .1f); if (Array.Exists(Bestand.I.teile, t => t.name == "M_Banner")) Bestand.Stelle("M_Banner", Vector3.zero, 0, stange, .9f); var l = new GameObject("Schein").AddComponent<Light>(); l.transform.SetParent(o.transform, false); l.transform.localPosition = new Vector3(0, 2.4f, 2); l.type = LightType.Point; l.color = new Color(1f, .62f, .34f); l.intensity = 26; l.range = 7;
            var kopf = o.transform.position + Vector3.up * .6f; var blick = kamera.transform.forward; var hin = kopf - blick * (kopf.y / Mathf.Min(-.2f, blick.y)); Schau(hin + (hin - spieler.transform.position) * .17f, 5.4f); /* die Kamera zielt auf den Boden, also dahinter, und bleibt ein Stück beim Helden */ Ton.Spiele("Bannerschlag", o.transform.position); ui.Hinweis("Auf der Mauer steht Lómacil mit dem Blutbanner"); if (senkt) { float t = 0; Spaeter(2, () => ui.Hinweis("Er senkt es, nur kurz")); Jeden(5, dt => { if (!stange) return; t += dt; float k = Mathf.SmoothStep(0, 1, (t - 1.8f) / .7f) * Mathf.SmoothStep(0, 1, (4.4f - t) / .7f); stange.localRotation = Quaternion.Euler(48 * k, 0, 0); }); } else Spaeter(2, () => ui.Hinweis("Er sieht nur her"));
            Spaeter(5, () => { if (!o) return; Wirkung.Rauch(o.transform.position + Vector3.up, new Color(.05f, .04f, .08f, .85f), 14, .6f, 1.8f); Destroy(o); });
        }
        const float Mauerhoehe = 4.74f; // Oberkante von E_WandA
    }
}
